"""Knowledge base editing in the admin (M13).

The editor works with a structure (sections -> question/answer pairs) instead of raw Markdown, so
the owner cannot break the format the chunker relies on. The server renders it to the canonical
Markdown with front matter (same as knowledge/*.md).
"""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

KnowledgeStatusName = Literal["draft", "published", "archived"]


def _one_line(v: str) -> str:
    return " ".join(v.split())


class KnowledgeItem(BaseModel):
    question: str = Field(max_length=300)
    answer: str = Field(max_length=2000)

    _q = field_validator("question")(_one_line)
    _a = field_validator("answer")(_one_line)


class KnowledgeSection(BaseModel):
    title: str = Field(max_length=200)
    intro: str = Field(default="", max_length=2000)  # text before the first question: not indexed
    items: list[KnowledgeItem] = Field(default_factory=list, max_length=100)

    _t = field_validator("title")(_one_line)


class KnowledgeMeta(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    language: Literal["cs", "en"] = "en"
    category: str = Field(default="general", pattern=r"^[a-z][a-z0-9-]{0,39}$")
    visibility: Literal["public", "internal"] = "public"
    source: str = Field(default="", max_length=300)

    _t = field_validator("title", "source")(_one_line)


class KnowledgeContent(BaseModel):
    """What the editor shows and saves. `notes` = the "Source and status notes" section."""

    meta: KnowledgeMeta
    sections: list[KnowledgeSection] = Field(default_factory=list, max_length=50)
    notes: str = Field(default="", max_length=4000)


class RevisionOut(BaseModel):
    id: int
    version: str
    note: str
    created_by: str | None
    created_at: datetime


class KnowledgeSummary(BaseModel):
    id: str
    title: str
    status: KnowledgeStatusName
    version: str
    has_draft: bool
    questions: int  # in the published version
    updated_at: datetime
    published_at: datetime | None


class KnowledgeDetail(BaseModel):
    summary: KnowledgeSummary
    content: KnowledgeContent  # the draft if there is one, else the published version
    is_draft: bool
    updated: date | None
    revisions: list[RevisionOut]


class ChunkChange(BaseModel):
    chunk_id: str
    question: str
    change: Literal["added", "changed", "removed", "unchanged"]


class KnowledgePreview(BaseModel):
    """Draft vs. published, chunk by chunk. Embedding runs locally: no API cost."""

    changes: list[ChunkChange]
    rejected: dict[str, list[str]]  # chunk id -> prompt-injection guard flags: blocks publishing
    errors: list[str]  # format problems: block publishing
    to_embed: int

    @property
    def publishable(self) -> bool:
        return not self.rejected and not self.errors


class IndexReport(BaseModel):
    indexed: bool
    added: int = 0
    updated: int = 0
    deleted: int = 0
    unchanged: int = 0
    error: str | None = None


class PublishResult(BaseModel):
    version: str
    index: IndexReport


class ImportResult(BaseModel):
    id: str
    method: Literal["markdown", "claude"]
    questions: int
    cost_usd: float | None
    model: str | None
    warnings: list[str]


class NewDocument(BaseModel):
    meta: KnowledgeMeta


class PublishRequest(BaseModel):
    note: str = Field(default="", max_length=200)
