"""Knowledge base documents (M13): the owner edits them in the admin, Qdrant is an index of the
published versions. Markdown with front matter stays the canonical format (same as knowledge/*.md).
"""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class KnowledgeStatus:
    DRAFT = "draft"  # never published (e.g. a fresh PDF import)
    PUBLISHED = "published"
    ARCHIVED = "archived"  # removed from the index, kept with its history


class KnowledgeDocument(Base):
    __tablename__ = "knowledge_documents"

    id: Mapped[str] = mapped_column(String(16), primary_key=True)  # "PRNT-005"
    title: Mapped[str] = mapped_column(String(200))
    status: Mapped[str] = mapped_column(String(16), default=KnowledgeStatus.DRAFT, index=True)
    body: Mapped[str | None] = mapped_column(Text)  # published Markdown (front matter included)
    draft: Mapped[str | None] = mapped_column(Text)  # pending edit, not yet live
    version: Mapped[str] = mapped_column(String(16), default="1.0")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class KnowledgeRevision(Base):
    """Every published version, for history and rollback."""

    __tablename__ = "knowledge_revisions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    doc_id: Mapped[str] = mapped_column(
        ForeignKey("knowledge_documents.id", ondelete="CASCADE"), index=True
    )
    version: Mapped[str] = mapped_column(String(16))
    body: Mapped[str] = mapped_column(Text)
    note: Mapped[str] = mapped_column(String(200), default="")
    created_by: Mapped[str | None] = mapped_column(
        String(320)
    )  # admin email (survives user deletion)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
