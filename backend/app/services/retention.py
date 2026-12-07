"""Data retention and erasure (M8).

`purge` deletes what is past its retention period: expired sessions, everything owned only by
an expired guest, inactive conversations, old quotes and contact requests. It runs from the CLI
(`python -m app.cli cleanup [--dry-run]`) and once a day inside the API.

`erase` is the customer's "delete my data": a guest removes everything their session owns; a
signed-in customer removes the account itself. Uploaded files are deleted from storage too.
Orders and the logo files they need are kept: they are contract and accounting records
(ADR 0010); they only lose the link to the session or account.
Audit events are kept, but no longer point to an erased user.

Both are idempotent, and both count what they remove.
"""

import logging
import threading
import time
import uuid
from collections import Counter
from datetime import UTC, datetime, timedelta

from sqlalchemy import ColumnElement, and_, delete, func, or_, select, update
from sqlalchemy.orm import Session

from app.core.authz import Principal
from app.core.config import get_settings
from app.core.permissions import is_staff
from app.db import get_session_factory
from app.models import (
    Asset,
    AuditEvent,
    AuthSession,
    ChatMessage,
    Conversation,
    Design,
    Feedback,
    OrderAsset,
    Quote,
    User,
)
from app.services.storage import Storage, get_storage

log = logging.getLogger(__name__)

# Children before parents: quotes point to designs, designs to assets (by document).
OWNED = (Quote, Conversation, Design, Asset)


def _now() -> datetime:
    return datetime.now(UTC)


def _delete_owned(db: Session, where, counts: Counter, dry_run: bool) -> list[str]:
    """Delete rows of every owned model matching `where(model)`; return asset storage keys."""

    def cond_for(model) -> ColumnElement[bool]:
        cond = where(model)
        if model is Asset:  # logos of orders are business records (ADR 0010)
            cond = and_(cond, Asset.id.not_in(select(OrderAsset.asset_id)))
        return cond

    keys = list(db.scalars(select(Asset.storage_key).where(cond_for(Asset))))
    for model in OWNED:
        cond = cond_for(model)
        n = db.scalar(select(func.count()).select_from(model).where(cond)) or 0
        if n:
            counts[model.__tablename__] += n
            if not dry_run:
                db.execute(delete(model).where(cond))
    return keys


def _remove_files(storage: Storage, keys: list[str]) -> None:
    for key in keys:
        try:
            storage.delete(key)
        except Exception:  # a stray file is not worth failing the cleanup for
            log.exception("could not delete stored file %s", key)


def purge(
    db: Session, now: datetime | None = None, dry_run: bool = False, storage: Storage | None = None
) -> Counter:
    s = get_settings()
    now = now or _now()
    counts: Counter = Counter()

    # 1. Guests whose session expired: their content has no owner left. Rows whose session is
    #    already gone (owner_session_id NULL, no user) are orphans of the same kind.
    expired_guests = select(AuthSession.id).where(
        AuthSession.user_id.is_(None), AuthSession.expires_at < now
    )
    keys = _delete_owned(
        db,
        lambda m: and_(
            m.owner_user_id.is_(None),
            or_(m.owner_session_id.is_(None), m.owner_session_id.in_(expired_guests)),
        ),
        counts,
        dry_run,
    )

    # 2. Inactive conversations (any owner): last message older than the retention period.
    last = (
        select(ChatMessage.conversation_id, func.max(ChatMessage.created_at).label("at"))
        .group_by(ChatMessage.conversation_id)
        .subquery()
    )
    chat_cutoff = now - timedelta(days=s.chat_retention_days)
    stale = (
        select(Conversation.id)
        .outerjoin(last, last.c.conversation_id == Conversation.id)
        .where(func.coalesce(last.c.at, Conversation.created_at) < chat_cutoff)
    )
    stale_ids = list(db.scalars(stale))
    if stale_ids:
        counts["conversations"] += len(stale_ids)
        if not dry_run:
            db.execute(delete(Conversation).where(Conversation.id.in_(stale_ids)))

    # 3. Old quotes and contact requests.
    for model, days in ((Quote, s.quote_retention_days), (Feedback, s.feedback_retention_days)):
        cond = model.created_at < now - timedelta(days=days)
        n = db.scalar(select(func.count()).select_from(model).where(cond)) or 0
        if n:
            counts[model.__tablename__] += n
            if not dry_run:
                db.execute(delete(model).where(cond))

    # 4. Expired sessions (guests and users); user content stays with the user.
    cond = AuthSession.expires_at < now
    n = db.scalar(select(func.count()).select_from(AuthSession).where(cond)) or 0
    if n:
        counts["auth_sessions"] += n
        if not dry_run:
            db.execute(delete(AuthSession).where(cond))

    if not dry_run:
        if counts:
            db.add(AuditEvent(action="retention.purge", target="all", data=dict(counts)))
        db.commit()
        _remove_files(storage or get_storage(), keys)
    return counts


class EraseRefused(Exception):
    """Staff accounts (worker and up) are removed with the CLI, never by self-service."""


def erase(db: Session, principal: Principal, storage: Storage | None = None) -> Counter:
    """Delete everything the caller owns. The caller must re-authenticate first (API layer)."""
    counts: Counter = Counter()
    if is_staff(principal.role):
        raise EraseRefused
    uid, sid = principal.user_id, principal.session_id
    if uid is None:
        owned = lambda m: and_(m.owner_user_id.is_(None), m.owner_session_id == sid)  # noqa: E731
        sessions: list[uuid.UUID] = [sid]
    else:
        owned = lambda m: m.owner_user_id == uid  # noqa: E731
        sessions = list(db.scalars(select(AuthSession.id).where(AuthSession.user_id == uid)))
    keys = _delete_owned(db, owned, counts, False)

    for stmt, key in (
        (delete(Feedback).where(Feedback.session_id.in_(sessions)), "feedback"),
        (delete(AuthSession).where(AuthSession.id.in_(sessions)), "auth_sessions"),
    ):
        if n := db.execute(stmt).rowcount:
            counts[key] += n
    if uid is not None:
        # Keep the security log, but it no longer points to a person.
        db.execute(
            update(AuditEvent).where(AuditEvent.actor_user_id == uid).values(actor_user_id=None)
        )
        # Logos of orders stay (RESTRICT) but must not cascade with the account: detach them.
        db.execute(
            update(Asset)
            .where(Asset.owner_user_id == uid, Asset.id.in_(select(OrderAsset.asset_id)))
            .values(owner_user_id=None, owner_session_id=None)
        )
        db.execute(delete(User).where(User.id == uid))  # orders keep their snapshot (SET NULL)
        counts["users"] += 1
    db.add(AuditEvent(action="data.erased", target=principal.role.value, data=dict(counts)))
    db.commit()
    _remove_files(storage or get_storage(), keys)
    return counts


def start_scheduler() -> threading.Thread | None:
    """Daily purge inside the API (single process). Errors are logged, the loop continues."""
    hours = get_settings().retention_interval_hours
    if hours <= 0:
        return None

    def loop() -> None:
        delay = 60.0  # first run shortly after start, then every `hours`
        while True:
            time.sleep(delay)
            delay = hours * 3600
            try:
                with get_session_factory()() as db:
                    counts = purge(db)
                log.info("retention purge: %s", dict(counts) or "nothing to delete")
            except Exception:
                log.exception("retention purge failed")

    thread = threading.Thread(target=loop, name="retention", daemon=True)
    thread.start()
    return thread
