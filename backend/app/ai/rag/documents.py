"""Knowledge documents (Markdown with front matter) and their chunks.

One chunk per `### question` block: the owner's documents are FAQ-shaped, so a Q&A pair is the
natural unit of retrieval and citation. Text before the first question in a section and the
"Source and status notes" section are not ingested.
"""

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

REQUIRED = ("id", "title", "language", "category", "visibility", "version")
SKIP_SECTIONS = {"source and status notes"}
_FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)
_ID = re.compile(r"^[A-Z]+-\d{3}$")
MAX_CHUNK_CHARS = 2000


@dataclass(frozen=True)
class Chunk:
    chunk_id: str  # "<doc id>#<question slug>", stable across reordering
    doc_id: str
    title: str
    section: str
    question: str
    answer: str
    language: str
    category: str
    visibility: str
    version: str
    source: str

    @property
    def status(self) -> str:
        """Leading status label of the answer, e.g. CONFIRMED, PROVISIONAL."""
        m = re.match(r"([A-Z][A-Z ]+)[.:]", self.answer)
        return m.group(1).strip() if m else ""

    @property
    def embed_text(self) -> str:
        return f"{self.title} / {self.section}\n{self.question}\n{self.answer}"

    @property
    def content_hash(self) -> str:
        payload = "|".join([self.embed_text, self.language, self.category, self.visibility])
        return hashlib.sha256(payload.encode()).hexdigest()[:16]


class DocumentError(ValueError):
    pass


def split_front_matter(text: str) -> tuple[dict[str, str], str] | None:
    """(meta, body) without validation, or None when there is no front matter."""
    text = text.replace("\r\n", "\n")
    m = _FRONT.match(text)
    if not m:
        return None
    meta: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"')
    return meta, text[m.end() :]


def parse_front_matter(text: str, name: str) -> tuple[dict[str, str], str]:
    split = split_front_matter(text)
    if split is None:
        raise DocumentError(f"{name}: missing front matter")
    meta, body = split
    missing = [k for k in REQUIRED if not meta.get(k)]
    if missing:
        raise DocumentError(f"{name}: missing {', '.join(missing)}")
    if not _ID.match(meta["id"]):
        raise DocumentError(f"{name}: bad id {meta['id']!r}")
    return meta, body


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60].rstrip("-") or "q"


def _unique(slug: str, used: set[str]) -> str:
    n, candidate = 2, slug
    while candidate in used:
        candidate, n = f"{slug}-{n}", n + 1
    used.add(candidate)
    return candidate


def parse_document(text: str, name: str = "<doc>") -> list[Chunk]:
    meta, body = parse_front_matter(text, name)
    chunks: list[Chunk] = []
    section = ""
    question: str | None = None
    answer: list[str] = []
    used: set[str] = set()

    def flush() -> None:
        nonlocal question, answer
        content = " ".join(" ".join(answer).split())
        if question and content and section.lower() not in SKIP_SECTIONS:
            if len(content) > MAX_CHUNK_CHARS:
                raise DocumentError(f"{name}: answer to {question!r} is too long")
            chunks.append(
                Chunk(
                    chunk_id=f"{meta['id']}#{_unique(slugify(question), used)}",
                    doc_id=meta["id"],
                    title=meta["title"],
                    section=section,
                    question=question,
                    answer=content,
                    language=meta["language"],
                    category=meta["category"],
                    visibility=meta["visibility"],
                    version=meta["version"],
                    source=meta.get("source", name),
                )
            )
        question, answer = None, []

    for line in body.splitlines():
        if line.startswith("### "):
            flush()
            question = line[4:].strip()
        elif line.startswith("## "):
            flush()
            section = line[3:].strip()
        elif line.startswith("# "):
            continue
        elif question is not None:
            answer.append(line)
    flush()
    return chunks


def load_directory(path: Path) -> list[Chunk]:
    """All chunks from `*.md` files with front matter (README and other files are skipped)."""
    chunks: list[Chunk] = []
    seen: set[str] = set()
    for file in sorted(path.glob("*.md")):
        text = file.read_text(encoding="utf-8")
        if not text.startswith("---"):
            continue
        doc_chunks = parse_document(text, file.name)
        if doc_chunks and doc_chunks[0].doc_id in seen:
            raise DocumentError(f"{file.name}: duplicate document id {doc_chunks[0].doc_id}")
        seen.update(c.doc_id for c in doc_chunks)
        chunks.extend(doc_chunks)
    return chunks
