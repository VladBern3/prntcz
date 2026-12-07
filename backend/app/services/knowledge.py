"""Knowledge base editing (M13): documents live in Postgres, Qdrant indexes the published ones.

Lifecycle: draft (edited in the admin or imported from a file) -> preview (chunk diff + guard)
-> publish (new version, revision, reindex) -> optional archive (out of the index, history kept).
Reindexing is incremental (content hash), so publishing one edited answer embeds one chunk; the
embedding model runs locally, so it costs no API credits.

On the first start the table is seeded from knowledge/*.md (`import_directory`); from then on
the database is the source of truth and the files are only the initial seed.
"""

import logging
import re
import threading
from datetime import UTC, date, datetime
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.ai.guards import scan_document
from app.ai.rag.documents import (
    SKIP_SECTIONS,
    Chunk,
    DocumentError,
    parse_document,
    split_front_matter,
)
from app.ai.rag.embeddings import get_embedder
from app.ai.rag.ingest import sync
from app.ai.rag.store import get_store
from app.core.authz import Principal
from app.models import AuditEvent, KnowledgeDocument, KnowledgeRevision, KnowledgeStatus, User
from app.schemas.knowledge import (
    ChunkChange,
    IndexReport,
    KnowledgeContent,
    KnowledgeDetail,
    KnowledgeItem,
    KnowledgeMeta,
    KnowledgePreview,
    KnowledgeSection,
    KnowledgeSummary,
    PublishResult,
    RevisionOut,
)

log = logging.getLogger(__name__)

ID_PREFIX = "PRNT"
NOTES_TITLE = "Source and status notes"
_INDEX_LOCK = threading.Lock()  # one reindex at a time per process


class KnowledgeError(ValueError):
    """A request the document's state does not allow (-> 409/422)."""


# --- Markdown <-> structure ---


def to_markdown(doc_id: str, version: str, content: KnowledgeContent, updated: date) -> str:
    m = content.meta
    lines = [
        "---",
        f"id: {doc_id}",
        f"title: {m.title}",
        f"language: {m.language}",
        f"category: {m.category}",
        f"visibility: {m.visibility}",
        f'version: "{version}"',
        f"updated: {updated.isoformat()}",
    ]
    if m.source:
        lines.append(f"source: {m.source}")
    lines += ["---", "", f"# {m.title}", ""]
    for s in content.sections:
        lines += [f"## {s.title}", ""]
        if s.intro.strip():
            lines += [_paragraph(s.intro), ""]
        for item in s.items:
            lines += [f"### {item.question}", "", item.answer, ""]
    if content.notes.strip():
        lines += [f"## {NOTES_TITLE}", "", _paragraph(content.notes), ""]
    return "\n".join(lines)


def _paragraph(text: str) -> str:
    """Free text must not start a line with '#': it would become a heading."""
    return "\n".join(re.sub(r"^#+\s*", "", ln) for ln in text.strip().splitlines())


def to_content(text: str, defaults: KnowledgeMeta | None = None) -> tuple[KnowledgeContent, dict]:
    """Structure of a Markdown document (front matter optional) and its raw front matter."""
    split = split_front_matter(text)
    raw, body = split if split else ({}, text.replace("\r\n", "\n"))
    d = defaults or KnowledgeMeta(title="Untitled")
    meta = KnowledgeMeta(
        title=raw.get("title") or d.title,
        language=raw.get("language") if raw.get("language") in ("cs", "en") else d.language,
        category=raw.get("category")
        if re.fullmatch(r"[a-z][a-z0-9-]{0,39}", raw.get("category", ""))
        else d.category,
        visibility=raw.get("visibility")
        if raw.get("visibility") in ("public", "internal")
        else d.visibility,
        source=raw.get("source") or d.source,
    )
    sections: list[KnowledgeSection] = []
    notes: list[str] = []
    current: KnowledgeSection | None = None
    question: str | None = None
    answer: list[str] = []
    intro: list[str] = []

    def flush_item() -> None:
        nonlocal question, answer
        if current is not None and question is not None:
            current.items.append(KnowledgeItem(question=question, answer=" ".join(answer)))
        question, answer = None, []

    def flush_section() -> None:
        nonlocal current, intro
        flush_item()
        if current is not None:
            current.intro = "\n".join(intro).strip()
            sections.append(current)
        current, intro = None, []

    in_notes = False
    for line in body.splitlines():
        if line.startswith("### ") and not in_notes:
            flush_item()
            if current is None:
                current = KnowledgeSection(title=meta.title)
            question = line[4:].strip()
        elif line.startswith("## "):
            flush_section()
            title = line[3:].strip()
            in_notes = title.lower() in SKIP_SECTIONS
            if not in_notes:
                current = KnowledgeSection(title=title)
        elif line.startswith("# "):
            continue
        elif in_notes:
            notes.append(line)
        elif question is not None:
            answer.append(line.strip())
        elif current is not None:
            intro.append(line)
    flush_section()
    return KnowledgeContent(meta=meta, sections=sections, notes="\n".join(notes).strip()), raw


def _chunks(text: str | None, name: str) -> list[Chunk]:
    return parse_document(text, name) if text else []


def _questions(text: str | None) -> int:
    try:
        return len(_chunks(text, "doc"))
    except DocumentError:
        return 0


def bump(version: str) -> str:
    m = re.fullmatch(r"(\d+)\.(\d+)", version)
    return f"{m.group(1)}.{int(m.group(2)) + 1}" if m else f"{version}.1"


def _today() -> date:
    return datetime.now(UTC).date()


# --- Index ---


def published_chunks(db: Session) -> list[Chunk]:
    docs = db.scalars(
        select(KnowledgeDocument)
        .where(KnowledgeDocument.status == KnowledgeStatus.PUBLISHED)
        .order_by(KnowledgeDocument.id)
    )
    out: list[Chunk] = []
    for d in docs:
        try:
            out.extend(_chunks(d.body, d.id))
        except DocumentError:
            log.exception("published knowledge document %s does not parse; skipped", d.id)
    return out


def sync_index(db: Session) -> IndexReport:
    """Make Qdrant match the published documents. Raises on infrastructure errors."""
    with _INDEX_LOCK:
        r = sync(published_chunks(db), get_store(), get_embedder())
    return IndexReport(
        indexed=True, added=r.added, updated=r.updated, deleted=r.deleted, unchanged=r.unchanged
    )


def reindex(db: Session) -> IndexReport:
    """Like `sync_index`, but a failure is reported instead of raised: the database change is
    already committed, and the admin can retry with "Reindex"."""
    try:
        return sync_index(db)
    except Exception as exc:
        log.exception("knowledge reindex failed")
        return IndexReport(indexed=False, error=type(exc).__name__)


# --- Seeding from knowledge/*.md ---


def import_directory(db: Session, path: Path, actor: str = "knowledge/") -> list[str]:
    """Import `*.md` documents whose id is not in the database yet (never overwrites edits)."""
    known = set(db.scalars(select(KnowledgeDocument.id)))
    added = []
    for file in sorted(path.glob("*.md")):
        text = file.read_text(encoding="utf-8").replace("\r\n", "\n")
        if not text.startswith("---"):
            continue
        chunks = parse_document(text, file.name)  # invalid seed files fail loudly
        split = split_front_matter(text)
        assert split is not None
        meta = split[0]
        if meta["id"] in known:
            continue
        doc = KnowledgeDocument(
            id=meta["id"],
            title=meta["title"],
            status=KnowledgeStatus.PUBLISHED,
            body=text,
            version=meta["version"],
            published_at=datetime.now(UTC),
        )
        db.add(doc)
        db.flush()
        db.add(
            KnowledgeRevision(
                doc_id=doc.id,
                version=doc.version,
                body=text,
                note=f"imported from {file.name}",
                created_by=actor,
            )
        )
        known.add(doc.id)
        added.append(doc.id)
        log.info("knowledge: imported %s (%d questions)", doc.id, len(chunks))
    db.commit()
    return added


# --- Admin operations ---


def _actor_email(db: Session, actor: Principal) -> str | None:
    return db.scalar(select(User.email).where(User.id == actor.user_id)) if actor.user_id else None


def _audit(db: Session, actor: Principal, action: str, doc_id: str, **data) -> None:
    db.add(
        AuditEvent(
            actor_user_id=actor.user_id,
            action=f"knowledge.{action}",
            target=f"knowledge:{doc_id}",
            data=data,
        )
    )


def _summary(d: KnowledgeDocument) -> KnowledgeSummary:
    return KnowledgeSummary(
        id=d.id,
        title=d.title,
        status=d.status,  # type: ignore[arg-type]
        version=d.version,
        has_draft=d.draft is not None,
        questions=_questions(d.body),
        updated_at=d.updated_at,
        published_at=d.published_at,
    )


def list_documents(db: Session) -> list[KnowledgeSummary]:
    return [
        _summary(d) for d in db.scalars(select(KnowledgeDocument).order_by(KnowledgeDocument.id))
    ]


def get_document(db: Session, doc_id: str) -> KnowledgeDocument | None:
    return db.get(KnowledgeDocument, doc_id)


def detail(db: Session, doc: KnowledgeDocument) -> KnowledgeDetail:
    text = doc.draft if doc.draft is not None else doc.body or ""
    content, raw = to_content(text, KnowledgeMeta(title=doc.title))
    try:
        updated = date.fromisoformat(raw.get("updated", ""))
    except ValueError:
        updated = None
    revisions = db.scalars(
        select(KnowledgeRevision)
        .where(KnowledgeRevision.doc_id == doc.id)
        .order_by(KnowledgeRevision.id.desc())
    )
    return KnowledgeDetail(
        summary=_summary(doc),
        content=content,
        is_draft=doc.draft is not None,
        updated=updated,
        revisions=[
            RevisionOut(
                id=r.id,
                version=r.version,
                note=r.note,
                created_by=r.created_by,
                created_at=r.created_at,
            )
            for r in revisions
        ],
    )


def next_id(db: Session) -> str:
    ids = db.scalars(
        select(KnowledgeDocument.id).where(KnowledgeDocument.id.like(f"{ID_PREFIX}-%"))
    )
    n = max((int(i.split("-")[1]) for i in ids if i.split("-")[1].isdigit()), default=0)
    return f"{ID_PREFIX}-{n + 1:03d}"


def create(db: Session, actor: Principal, content: KnowledgeContent, **audit) -> KnowledgeDocument:
    """A new, unpublished document with `content` as its draft."""
    doc = KnowledgeDocument(
        id=next_id(db), title=content.meta.title, status=KnowledgeStatus.DRAFT, version="1.0"
    )
    doc.draft = to_markdown(doc.id, doc.version, content, _today())
    db.add(doc)
    db.flush()
    _audit(db, actor, "created", doc.id, **audit)
    db.commit()
    return doc


def save_draft(
    db: Session, actor: Principal, doc: KnowledgeDocument, content: KnowledgeContent, **audit
) -> KnowledgeDocument:
    doc.draft = to_markdown(doc.id, doc.version, content, _today())
    if audit:  # imports are audited; plain saves would only add noise
        _audit(db, actor, "imported", doc.id, **audit)
    db.commit()
    return doc


def preview(doc: KnowledgeDocument) -> KnowledgePreview:
    errors: list[str] = []
    draft: list[Chunk] = []
    if doc.draft is None:
        errors.append("no draft")
    else:
        content, _ = to_content(doc.draft)
        for s in content.sections:
            if not s.title:
                errors.append("section without a title")
            for it in s.items:
                if not it.question or not it.answer:
                    errors.append(f"{s.title}: question without an answer: {it.question or '?'}")
        try:
            draft = _chunks(doc.draft, doc.id)
        except DocumentError as exc:
            errors.append(str(exc))
        if not draft and not errors:
            errors.append("the document has no questions")
    try:
        live = {c.chunk_id: c for c in _chunks(doc.body, doc.id)}
    except DocumentError:
        live = {}
    if doc.status != KnowledgeStatus.PUBLISHED:
        live = {}  # archived or never published: nothing of it is in the index

    changes: list[ChunkChange] = []
    wanted = {c.chunk_id for c in draft}
    for c in draft:
        old = live.get(c.chunk_id)
        kind = (
            "added"
            if old is None
            else ("unchanged" if old.content_hash == c.content_hash else "changed")
        )
        changes.append(ChunkChange(chunk_id=c.chunk_id, question=c.question, change=kind))
    changes += [
        ChunkChange(chunk_id=cid, question=c.question, change="removed")
        for cid, c in live.items()
        if cid not in wanted
    ]
    rejected = {
        c.chunk_id: flags for c in draft if (flags := scan_document(f"{c.question}\n{c.answer}"))
    }
    return KnowledgePreview(
        changes=changes,
        rejected=rejected,
        errors=errors,
        to_embed=sum(ch.change in ("added", "changed") for ch in changes),
    )


def publish(db: Session, actor: Principal, doc: KnowledgeDocument, note: str = "") -> PublishResult:
    check = preview(doc)
    if not check.publishable:
        raise KnowledgeError(
            "; ".join(check.errors) or "rejected by the guard: " + ", ".join(check.rejected)
        )
    assert doc.draft is not None
    content, _ = to_content(doc.draft)
    version = doc.version if doc.body is None else bump(doc.version)
    body = to_markdown(doc.id, version, content, _today())
    doc.body, doc.draft, doc.version = body, None, version
    doc.title = content.meta.title
    doc.status = KnowledgeStatus.PUBLISHED
    doc.published_at = datetime.now(UTC)
    db.add(
        KnowledgeRevision(
            doc_id=doc.id, version=version, body=body, note=note, created_by=_actor_email(db, actor)
        )
    )
    _audit(db, actor, "published", doc.id, version=version, to_embed=check.to_embed)
    db.commit()
    return PublishResult(version=version, index=reindex(db))


def discard_draft(db: Session, actor: Principal, doc: KnowledgeDocument) -> None:
    if doc.body is None:
        raise KnowledgeError("never published: archive the document instead")
    doc.draft = None
    _audit(db, actor, "draft_discarded", doc.id)
    db.commit()


def restore_revision(
    db: Session, actor: Principal, doc: KnowledgeDocument, revision_id: int
) -> KnowledgeDocument:
    rev = db.get(KnowledgeRevision, revision_id)
    if rev is None or rev.doc_id != doc.id:
        raise LookupError(revision_id)
    doc.draft = rev.body
    _audit(db, actor, "revision_restored", doc.id, version=rev.version)
    db.commit()
    return doc


def archive(db: Session, actor: Principal, doc: KnowledgeDocument) -> IndexReport:
    if doc.status == KnowledgeStatus.ARCHIVED:
        raise KnowledgeError("already archived")
    was_live = doc.status == KnowledgeStatus.PUBLISHED
    doc.status = KnowledgeStatus.ARCHIVED
    if doc.draft is None:
        doc.draft = doc.body  # publishing the draft brings the document back
    _audit(db, actor, "archived", doc.id)
    db.commit()
    return reindex(db) if was_live else IndexReport(indexed=True)


def count_documents(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(KnowledgeDocument)) or 0
