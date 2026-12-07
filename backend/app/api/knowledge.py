"""Admin: the assistant's knowledge base (M13). Edit, import, preview, publish, roll back."""

from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, UploadFile, status
from pydantic import ValidationError

from app.ai.knowledge_convert import (
    MAX_FILE_BYTES,
    Converter,
    ConvertError,
    convert,
    get_converter,
)
from app.ai.llm import LLMError
from app.api.deps import DB, KnowledgeManager
from app.models import KnowledgeDocument
from app.schemas.knowledge import (
    ImportResult,
    IndexReport,
    KnowledgeContent,
    KnowledgeDetail,
    KnowledgeMeta,
    KnowledgePreview,
    KnowledgeSummary,
    NewDocument,
    PublishRequest,
    PublishResult,
)
from app.services import knowledge

router = APIRouter(prefix="/admin/knowledge", tags=["admin"])
ConverterDep = Annotated[Converter, Depends(get_converter)]


def _doc(db: DB, doc_id: str) -> KnowledgeDocument:
    doc = knowledge.get_document(db, doc_id)
    if doc is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not found")
    return doc


def _conflict(exc: Exception) -> HTTPException:
    return HTTPException(status.HTTP_409_CONFLICT, str(exc))


@router.get("", response_model=list[KnowledgeSummary])
def list_documents(db: DB, _: KnowledgeManager) -> list[KnowledgeSummary]:
    return knowledge.list_documents(db)


@router.post("", response_model=KnowledgeDetail, status_code=status.HTTP_201_CREATED)
def create_document(body: NewDocument, db: DB, admin: KnowledgeManager) -> KnowledgeDetail:
    """An empty draft document to fill in the editor."""
    doc = knowledge.create(db, admin, KnowledgeContent(meta=body.meta))
    return knowledge.detail(db, doc)


@router.post("/import", response_model=ImportResult, status_code=status.HTTP_201_CREATED)
def import_file(
    file: UploadFile,
    db: DB,
    admin: KnowledgeManager,
    converter: ConverterDep,
    doc_id: Annotated[str | None, Form(max_length=16)] = None,
    title: Annotated[str | None, Form(max_length=200)] = None,
    language: Annotated[str, Form()] = "en",
    category: Annotated[str, Form()] = "general",
) -> ImportResult:
    """PDF/TXT/MD -> draft. `doc_id` = new version of that document, otherwise a new document.
    Nothing goes live until the draft is published."""
    target = _doc(db, doc_id) if doc_id else None
    data = file.file.read(MAX_FILE_BYTES + 1)
    name = file.filename or "upload"
    try:
        if target is not None:
            meta = knowledge.detail(db, target).content.meta
        else:
            meta = KnowledgeMeta(
                title=title or "Untitled", language=language, category=category, source=name
            )
        conv = convert(name, data, meta, converter, str(admin.user_id), doc_id or "new")
    except ValidationError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "invalid") from exc
    except ConvertError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, exc.code) from exc
    except LLMError as exc:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, f"llm_{exc.code}") from exc

    audit = {
        "method": conv.method,
        "model": conv.model,
        "cost_usd": conv.cost_usd,
        "pages": conv.pages,
        "chars": conv.chars,
    }
    if target is None:
        doc = knowledge.create(db, admin, conv.content, **audit)
    else:
        doc = knowledge.save_draft(db, admin, target, conv.content, **audit)
    return ImportResult(
        id=doc.id,
        method=conv.method,  # type: ignore[arg-type]
        questions=sum(len(s.items) for s in conv.content.sections),
        cost_usd=conv.cost_usd,
        model=conv.model,
        warnings=conv.warnings,
    )


@router.post("/reindex", response_model=IndexReport)
def reindex(db: DB, _: KnowledgeManager) -> IndexReport:
    """Re-sync Qdrant with the published documents (e.g. after Qdrant was down at publish)."""
    return knowledge.reindex(db)


@router.get("/{doc_id}", response_model=KnowledgeDetail)
def get_document(doc_id: str, db: DB, _: KnowledgeManager) -> KnowledgeDetail:
    return knowledge.detail(db, _doc(db, doc_id))


@router.patch("/{doc_id}/draft", response_model=KnowledgeDetail)
def save_draft(
    doc_id: str, body: KnowledgeContent, db: DB, admin: KnowledgeManager
) -> KnowledgeDetail:
    doc = knowledge.save_draft(db, admin, _doc(db, doc_id), body)
    return knowledge.detail(db, doc)


@router.delete("/{doc_id}/draft", status_code=status.HTTP_204_NO_CONTENT)
def discard_draft(doc_id: str, db: DB, admin: KnowledgeManager) -> None:
    try:
        knowledge.discard_draft(db, admin, _doc(db, doc_id))
    except knowledge.KnowledgeError as exc:
        raise _conflict(exc) from exc


@router.post("/{doc_id}/preview", response_model=KnowledgePreview)
def preview(doc_id: str, db: DB, _: KnowledgeManager) -> KnowledgePreview:
    return knowledge.preview(_doc(db, doc_id))


@router.post("/{doc_id}/publish", response_model=PublishResult)
def publish(doc_id: str, body: PublishRequest, db: DB, admin: KnowledgeManager) -> PublishResult:
    try:
        return knowledge.publish(db, admin, _doc(db, doc_id), body.note)
    except knowledge.KnowledgeError as exc:
        raise _conflict(exc) from exc


@router.post("/{doc_id}/revisions/{revision_id}/restore", response_model=KnowledgeDetail)
def restore_revision(
    doc_id: str, revision_id: int, db: DB, admin: KnowledgeManager
) -> KnowledgeDetail:
    doc = _doc(db, doc_id)
    try:
        knowledge.restore_revision(db, admin, doc, revision_id)
    except LookupError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not found") from exc
    return knowledge.detail(db, doc)


@router.post("/{doc_id}/archive", response_model=IndexReport)
def archive(doc_id: str, db: DB, admin: KnowledgeManager) -> IndexReport:
    try:
        return knowledge.archive(db, admin, _doc(db, doc_id))
    except knowledge.KnowledgeError as exc:
        raise _conflict(exc) from exc
