"""Convert the owner's knowledge-base PDFs into Markdown for RAG ingestion.

    backend/.venv/Scripts/python scripts/pdf_to_knowledge.py

Source PDFs: CompanyDocumentsRAG/*.pdf (ReportLab layout: footer, "PRNT.CZ / PRNT-00N", title,
"Version x | date | language | note", sections "01 / ...", one-line questions followed by an
answer that starts with a status label such as "CONFIRMED."). Output: knowledge/<id>.md with
front matter. Review the diff after re-running; the Markdown is what gets ingested.
"""

import re
import sys
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "CompanyDocumentsRAG"
OUT = ROOT / "knowledge"

CATEGORIES = {
    "PRNT-001": "products",
    "PRNT-002": "production",
    "PRNT-003": "ordering",
    "PRNT-004": "policies",
}
LANGS = {"English": "en", "Czech": "cs", "Russian": "ru"}

FOOTER = re.compile(r"^PRNT\.CZ\s+/\s+Knowledge base\s+/")
DOC_ID = re.compile(r"^PRNT\.CZ / (PRNT-\d{3})$")
META = re.compile(r"^Version ([\d.]+) \| (\d{4}-\d{2}-\d{2}) \| (\w+) \|")
SECTION = re.compile(r"^\d{2} / (.+)$")
STATUS = re.compile(r"^[A-Z][A-Z ]+[.:] ")
NOTES = "Source and status notes"


def convert(pdf: Path) -> tuple[str, str]:
    reader = PdfReader(pdf)
    doc_id = title = version = updated = language = None
    body: list[str] = []
    pending_q: str | None = None
    answer: list[str] = []
    notes: list[str] = []
    in_notes = False

    def flush() -> None:
        nonlocal pending_q, answer
        if pending_q:
            body.extend([f"### {pending_q}", "", " ".join(answer).strip(), ""])
        pending_q, answer = None, []

    for page in reader.pages:
        lines = [ln.strip() for ln in page.extract_text().splitlines() if ln.strip()]
        header_done = 0
        for i, line in enumerate(lines):
            if FOOTER.match(line):
                continue
            if m := DOC_ID.match(line):
                doc_id, header_done = m.group(1), i
                continue
            if doc_id and title is None and header_done and i == header_done + 1:
                title = line
                continue
            if line == title:
                continue  # repeated page header
            if m := META.match(line):
                version, updated, language = m.group(1), m.group(2), LANGS[m.group(3)]
                continue
            if line == NOTES:
                flush()
                in_notes = True
                continue
            if in_notes:
                notes.append(line)
                continue
            if m := SECTION.match(line):
                flush()
                body.extend([f"## {m.group(1)}", ""])
                continue
            nxt = lines[i + 1] if i + 1 < len(lines) else ""
            if line.endswith("?") and STATUS.match(nxt):
                flush()
                pending_q = line
                continue
            answer.append(line)
    flush()

    if not (doc_id and title and version and language):
        raise ValueError(f"{pdf.name}: unexpected layout")
    front = [
        "---",
        f"id: {doc_id}",
        f"title: {title}",
        f"language: {language}",
        f"category: {CATEGORIES.get(doc_id, 'general')}",
        "visibility: public",
        f'version: "{version}"',
        f"updated: {updated}",
        f"source: CompanyDocumentsRAG/{pdf.name}",
        "---",
        "",
        f"# {title}",
        "",
    ]
    tail = ["## Source and status notes", "", " ".join(notes).strip(), ""] if notes else []
    return doc_id, "\n".join(front + body + tail)


def main() -> int:
    pdfs = sorted(SRC.glob("*.pdf"))
    if not pdfs:
        print(f"no PDFs in {SRC}")
        return 1
    for pdf in pdfs:
        doc_id, text = convert(pdf)
        target = OUT / f"{doc_id}.md"
        target.write_text(text, encoding="utf-8", newline="\n")
        print(f"{pdf.name} -> {target.relative_to(ROOT)} ({text.count('### ')} Q&A)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
