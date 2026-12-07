"""Turn an uploaded file into a knowledge-base draft (M13).

- `.md` in the knowledge format (front matter or `##`/`###` headings): parsed directly, free.
- `.pdf` / `.txt` / other Markdown: the text is extracted locally (pypdf) and Claude rewrites it
  into sections of question/answer pairs (structured output, so the result always parses).

The result is only a draft: the owner reviews it in the admin and publishes it. The document text
is untrusted: the prompt treats it as data, and publishing runs the injection guard on every
chunk. One conversion costs cents; the cost is shown to the owner and audit-logged.
"""

import io
import json
from dataclasses import dataclass, field
from typing import Protocol

import anthropic
from pydantic import BaseModel

from app.ai import prompts
from app.ai.llm import Completion, LLMError, _map_error, estimate_cost_usd
from app.ai.observability import start_generation
from app.core.config import get_settings
from app.schemas.knowledge import KnowledgeContent, KnowledgeItem, KnowledgeMeta, KnowledgeSection
from app.services.knowledge import to_content

MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_PAGES = 80
MAX_CHARS = 150_000  # ~40k tokens: far above the owner's documents, bounds the cost
EXTENSIONS = (".pdf", ".md", ".txt")


class ConvertError(ValueError):
    """The file cannot be turned into a draft; `code` is shown to the admin (translated)."""

    def __init__(self, code: str, detail: str = "") -> None:
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code = code


# Structured output: plain models (no validators), checked and clipped afterwards.
class _Item(BaseModel):
    question: str
    answer: str


class _Section(BaseModel):
    title: str
    intro: str
    items: list[_Item]


class ConvertedDoc(BaseModel):
    title: str
    sections: list[_Section]
    notes: str
    warnings: list[str]


class Converter(Protocol):
    model: str

    def __call__(self, text: str, usage: Completion) -> ConvertedDoc: ...


class ClaudeConverter:
    def __init__(self, client: anthropic.Anthropic | None = None) -> None:
        s = get_settings()
        self.model = s.knowledge_import_model
        self.max_tokens = s.knowledge_import_max_tokens
        self._client = client or anthropic.Anthropic(
            api_key=s.anthropic_api_key.get_secret_value() if s.anthropic_api_key else None,
            timeout=s.knowledge_import_timeout_s,
            max_retries=1,
        )

    def __call__(self, text: str, usage: Completion) -> ConvertedDoc:
        prompt = prompts.load("knowledge_import")
        try:
            response = self._client.messages.parse(
                model=self.model,
                max_tokens=self.max_tokens,
                system=prompt.text,
                messages=[{"role": "user", "content": f"<document>\n{text}\n</document>"}],
                output_config={"effort": "medium"},
                output_format=ConvertedDoc,
            )
        except anthropic.APIError as exc:
            raise _map_error(exc) from exc
        except TypeError as exc:  # no credentials
            if "authentication" in str(exc):
                raise LLMError("not_configured", retryable=False) from exc
            raise
        u = response.usage
        usage.model = response.model
        usage.stop_reason = response.stop_reason
        usage.input_tokens = u.input_tokens or 0
        usage.output_tokens = u.output_tokens or 0
        if response.parsed_output is None:
            raise ConvertError("too_long" if response.stop_reason == "max_tokens" else "no_result")
        return response.parsed_output


@dataclass
class Conversion:
    content: KnowledgeContent
    method: str  # "markdown" | "claude"
    warnings: list[str] = field(default_factory=list)
    model: str | None = None
    cost_usd: float | None = None
    pages: int | None = None
    chars: int = 0


def extract_text(name: str, data: bytes) -> tuple[str, int | None]:
    """Plain text of the file and its page count (PDF)."""
    if len(data) > MAX_FILE_BYTES:
        raise ConvertError("too_large")
    lower = name.lower()
    if not lower.endswith(EXTENSIONS):
        raise ConvertError("unsupported_type")
    pages = None
    if lower.endswith(".pdf"):
        from pypdf import PdfReader
        from pypdf.errors import PdfReadError

        try:
            reader = PdfReader(io.BytesIO(data))
            if reader.is_encrypted:
                raise ConvertError("encrypted")
            pages = len(reader.pages)
            if pages > MAX_PAGES:
                raise ConvertError("too_many_pages")
            text = "\n\n".join(p.extract_text() or "" for p in reader.pages)
        except PdfReadError as exc:
            raise ConvertError("unreadable") from exc
    else:
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise ConvertError("unreadable", "not UTF-8 text") from exc
    text = text.replace("\r\n", "\n").replace("\x00", "").strip()
    if len(text) < 40:
        raise ConvertError("no_text")  # e.g. a scanned PDF without a text layer
    if len(text) > MAX_CHARS:
        raise ConvertError("too_long")
    return text, pages


def _looks_like_knowledge(name: str, text: str) -> bool:
    return name.lower().endswith(".md") and ("\n### " in f"\n{text}") and ("\n## " in f"\n{text}")


def _clip(converted: ConvertedDoc, meta: KnowledgeMeta) -> tuple[KnowledgeContent, list[str]]:
    warnings = list(converted.warnings)
    sections = []
    for s in converted.sections[:50]:
        items = []
        for it in s.items[:100]:
            answer = " ".join(it.answer.split())
            if len(answer) > 2000:
                warnings.append(f"Answer shortened, check it: {it.question[:80]}")
                answer = answer[:2000]
            items.append(KnowledgeItem(question=it.question[:300], answer=answer))
        sections.append(KnowledgeSection(title=s.title[:200], intro=s.intro[:2000], items=items))
    title = meta.title if meta.title != "Untitled" else (converted.title[:200] or "Untitled")
    content = KnowledgeContent(
        meta=meta.model_copy(update={"title": title}),
        sections=sections,
        notes=converted.notes[:4000],
    )
    return content, warnings


def convert(
    name: str,
    data: bytes,
    meta: KnowledgeMeta,
    converter: Converter,
    trace_owner: str,
    doc_ref: str,
) -> Conversion:
    """Draft content from an uploaded file. `meta` comes from the form or the target document."""
    text, pages = extract_text(name, data)
    if _looks_like_knowledge(name, text):
        content, _ = to_content(text, meta)
        if meta.title != "Untitled":
            content.meta.title = meta.title
        return Conversion(content=content, method="markdown", pages=pages, chars=len(text))

    usage = Completion()
    prompt = prompts.load("knowledge_import")
    gen = start_generation(
        name="knowledge.import",
        conversation_id=f"knowledge-import:{doc_ref}",
        owner=trace_owner,
        prompt_id=prompt.id,
        model=converter.model,
        model_parameters={"effort": "medium"},
        input=[{"role": "user", "content": f"<document> {len(text)} chars, {pages} pages"}],
        metadata={"file_type": name.rsplit(".", 1)[-1].lower()},
    )
    try:
        converted = converter(text, usage)
    except Exception as exc:
        gen.finish("", usage, error=getattr(exc, "code", type(exc).__name__))
        raise
    gen.finish(json.dumps(converted.model_dump(), ensure_ascii=False)[:20000], usage)
    content, warnings = _clip(converted, meta)
    return Conversion(
        content=content,
        method="claude",
        warnings=warnings,
        model=usage.model or converter.model,
        cost_usd=estimate_cost_usd(usage, get_settings().llm_prices),
        pages=pages,
        chars=len(text),
    )


class FakeConverter:
    """Deterministic converter for tests and for running without an API key."""

    model = "fake-llm"

    def __init__(self, result: ConvertedDoc | None = None, error: Exception | None = None):
        self.result = result
        self.error = error
        self.calls: list[str] = []

    def __call__(self, text: str, usage: Completion) -> ConvertedDoc:
        self.calls.append(text)
        if self.error:
            raise self.error
        usage.model = self.model
        usage.input_tokens, usage.output_tokens = len(text) // 4, 500
        first = next((ln for ln in text.splitlines() if ln.strip()), "Document")
        return self.result or ConvertedDoc(
            title=first[:80],
            sections=[
                _Section(
                    title="Imported",
                    intro="",
                    items=[
                        _Item(
                            question="What does the document say?",
                            answer="REQUIRES CONFIRMATION. " + " ".join(text.split())[:500],
                        )
                    ],
                )
            ],
            notes="",
            warnings=["[demo] converted without Claude"],
        )


def get_converter() -> Converter:
    """Overridden in tests. LLM_PROVIDER=fake (dev without a key) uses the fake converter."""
    s = get_settings()
    if s.llm_provider == "fake":
        if s.env == "production":
            raise RuntimeError("LLM_PROVIDER=fake is not allowed in production")
        return FakeConverter()
    return ClaudeConverter()
