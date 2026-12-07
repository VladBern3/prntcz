"""Tool registry and the one place where tools are executed.

Every call goes through `Toolset.execute`: role check, strict input validation (Pydantic, extra
fields forbidden), a DB statement timeout, mapped errors and a bounded result. Identity comes
from `ToolContext.principal` (the verified session), never from tool arguments.
"""

import json
import logging
import time
import uuid
from collections.abc import Callable
from contextlib import AbstractContextManager
from dataclasses import dataclass, field

from fastapi import HTTPException
from pydantic import BaseModel, ValidationError
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.core.authz import Principal
from app.core.config import get_settings
from app.models import Role
from app.services.designs import DesignValidationError, RevisionConflictError

log = logging.getLogger(__name__)

EVERYONE = frozenset({Role.GUEST, Role.CUSTOMER, Role.ADMIN})


@dataclass(frozen=True)
class ToolContext:
    principal: Principal
    session_factory: Callable[[], AbstractContextManager[Session]]
    design_id: uuid.UUID | None = None  # design open in the designer, ownership already checked


class ToolError(Exception):
    """Expected failure; the message is shown to the model so it can explain or recover."""

    def __init__(self, code: str, message: str, details: list | None = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details or []


@dataclass
class ToolResult:
    data: dict
    event: tuple[str, dict] | None = None  # typed UI event, e.g. design_patch_proposed


Handler = Callable[[ToolContext, Session, BaseModel], ToolResult]


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    input_model: type[BaseModel]
    handler: Handler
    roles: frozenset[Role] = EVERYONE
    writes: bool = False  # commits its session; never retried automatically

    def definition(self) -> dict:
        schema = self.input_model.model_json_schema()
        schema.pop("title", None)
        # Streamed requests: inputs arrive unbuffered and are validated by us (see execute).
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": schema,
            "eager_input_streaming": True,
        }


@dataclass
class ToolOutcome:
    """What happened, for the model (`content`), the UI (`event`), traces and message meta."""

    tool_use_id: str
    name: str
    ok: bool
    content: str
    error: str | None = None
    authz: str = "allowed"  # allowed | denied
    latency_ms: int = 0
    event: tuple[str, dict] | None = None
    input: dict = field(default_factory=dict)

    def meta(self) -> dict:
        return {
            "name": self.name,
            "ok": self.ok,
            "error": self.error,
            "authz": self.authz,
            "latency_ms": self.latency_ms,
        }


def _error(code: str, message: str, details: list | None = None) -> str:
    return json.dumps({"error": code, "message": message, "details": details or []})


class Toolset:
    def __init__(self, tools: list[Tool]) -> None:
        self.tools = {t.name: t for t in tools}

    def for_principal(self, principal: Principal) -> "Toolset":
        """Role filter: the model is only told about tools the caller may use."""
        return Toolset([t for t in self.tools.values() if principal.role in t.roles])

    def definitions(self) -> list[dict]:
        return [t.definition() for t in self.tools.values()]

    def execute(self, tool_use_id: str, name: str, raw: object, ctx: ToolContext) -> ToolOutcome:
        started = time.perf_counter()
        out = self._run(tool_use_id, name, raw, ctx)
        out.latency_ms = int((time.perf_counter() - started) * 1000)
        out.input = raw if isinstance(raw, dict) else {}
        limit = get_settings().agent_tool_result_chars
        if len(out.content) > limit:  # bounded context; tools are designed to stay far below
            out.ok, out.error = False, "result_too_large"
            out.content = _error("result_too_large", "The result was too large to return.")
            out.event = None
        return out

    def _run(self, tool_use_id: str, name: str, raw: object, ctx: ToolContext) -> ToolOutcome:
        def fail(code: str, message: str, details: list | None = None, **kw) -> ToolOutcome:
            return ToolOutcome(
                tool_use_id, name, False, _error(code, message, details), error=code, **kw
            )

        tool = self.tools.get(name)
        if tool is None or ctx.principal.role not in tool.roles:
            return fail("not_allowed", "This tool is not available.", authz="denied")
        try:
            args = tool.input_model.model_validate(raw)
        except ValidationError as e:
            details = [
                {"field": ".".join(map(str, x["loc"])), "problem": x["msg"]}
                for x in e.errors()[:10]
            ]
            return fail("invalid_input", "Arguments do not match the schema.", details)

        s = get_settings()
        try:
            with ctx.session_factory() as db:
                timeout_ms = int(s.agent_tool_timeout_ms)
                db.execute(text(f"SET LOCAL statement_timeout = {timeout_ms}"))
                try:
                    result = tool.handler(ctx, db, args)
                    if tool.writes:
                        db.commit()  # ends the transaction, and with it the local timeout
                    else:
                        db.execute(text("SET LOCAL statement_timeout = DEFAULT"))
                except Exception:
                    db.rollback()  # never leave a failed transaction for the next user
                    raise
        except ToolError as e:
            return fail(e.code, e.message, e.details)
        except HTTPException as e:
            if e.status_code == 404:  # ensure_owner: missing and someone else's look the same
                return fail("not_found", "Not found.", authz="denied")
            raise
        except RevisionConflictError as e:
            return fail(
                "revision_conflict",
                f"The design changed meanwhile (now revision {e.current_revision}). Read it again.",
            )
        except DesignValidationError as e:
            details = [{"field": x.field, "problem": x.code} for x in e.errors]
            return fail("invalid", "The request breaks product rules.", details)
        except OperationalError:
            log.warning("tool %s timed out or lost the database", name, exc_info=True)
            return fail("unavailable", "The service is temporarily unavailable.")
        except Exception:
            log.exception("tool %s failed", name)
            return fail("internal_error", "The tool failed unexpectedly.")
        content = json.dumps(result.data, ensure_ascii=False, default=str)
        return ToolOutcome(tool_use_id, name, True, content, event=result.event)
