"""Sync the published knowledge documents into Qdrant (idempotent).

    uv run python -m app.ai.rag.ingest  # documents in the database
    uv run python -m app.ai.rag.ingest --import-files  # add new knowledge/*.md first
    uv run python -m app.ai.rag.ingest --dir ../knowledge --dry-run  # files only

Since M13 the documents live in Postgres and are edited in the admin; knowledge/*.md is the seed.

New and changed chunks are embedded and upserted, removed ones are deleted, unchanged ones are
skipped (content hash). Changing EMBED_MODEL rebuilds the collection. Chunks that contain
instructions aimed at the assistant (guards.scan_document) are rejected and reported, so a
poisoned document never reaches the prompt; if they were indexed before, they are deleted.
"""

import argparse
import sys
from dataclasses import dataclass, field
from pathlib import Path

from app.ai.guards import scan_document
from app.ai.rag.documents import Chunk, load_directory
from app.ai.rag.embeddings import Embedder, get_embedder
from app.ai.rag.store import KnowledgeStore, get_store


@dataclass
class SyncReport:
    added: int = 0
    updated: int = 0
    deleted: int = 0
    unchanged: int = 0
    recreated: bool = False
    rejected: dict[str, list[str]] = field(default_factory=dict)  # chunk id -> guard flags

    def __str__(self) -> str:
        r = " (collection rebuilt)" if self.recreated else ""
        x = f", REJECTED {len(self.rejected)}: {self.rejected}" if self.rejected else ""
        return (
            f"added {self.added}, updated {self.updated}, deleted {self.deleted}, "
            f"unchanged {self.unchanged}{r}{x}"
        )


def sync(
    chunks: list[Chunk], store: KnowledgeStore, embedder: Embedder, dry_run: bool = False
) -> SyncReport:
    report = SyncReport()
    for c in chunks:
        if flags := scan_document(f"{c.question}\n{c.answer}"):
            report.rejected[c.chunk_id] = flags
    chunks = [c for c in chunks if c.chunk_id not in report.rejected]
    if not dry_run:
        report.recreated = store.ensure(embedder.dim, embedder.name)
    existing = {} if report.recreated else _existing_or_empty(store)
    wanted = {c.chunk_id: c for c in chunks}

    changed = [c for c in chunks if existing.get(c.chunk_id) != c.content_hash]
    stale = [cid for cid in existing if cid not in wanted]
    report.added = sum(1 for c in changed if c.chunk_id not in existing)
    report.updated = len(changed) - report.added
    report.deleted = len(stale)
    report.unchanged = len(chunks) - len(changed)
    if dry_run:
        return report

    if changed:
        vectors = embedder.embed_documents([c.embed_text for c in changed])
        store.upsert(changed, vectors, embedder.name)
    store.delete(stale)
    return report


def _existing_or_empty(store: KnowledgeStore) -> dict[str, str]:
    try:
        return store.existing()
    except Exception:
        return {}  # dry run against a missing collection


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dir", help="sync these files instead of the database (no import)")
    parser.add_argument("--import-files", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    if not args.dir:
        from app.ai.rag.warmup import sync_from_db

        print(sync_from_db(import_files=args.import_files))
        return 0
    chunks = load_directory(Path(args.dir))
    if not chunks:
        print(f"no documents in {args.dir}")
        return 1
    docs = sorted({c.doc_id for c in chunks})
    print(f"{len(docs)} documents, {len(chunks)} chunks: {', '.join(docs)}")
    report = sync(chunks, get_store(), get_embedder(), dry_run=args.dry_run)
    print(("[dry run] " if args.dry_run else "") + str(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
