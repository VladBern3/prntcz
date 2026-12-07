# ADR 0004 — RAG over the owner's knowledge base

- Status: accepted
- Date: 2026-12-07

## Context

M3 grounds prnter's answers in the owner's documents: products, production guidelines, pricing,
ordering, delivery and customer policies. The owner supplied four PDFs (`CompanyDocumentsRAG/`,
English, 37 Q&A in total, approved for a public repository). Each answer carries a status label
(CONFIRMED, PROVISIONAL, PROPOSED, REQUIRES CONFIRMATION, LIVE DATA REQUIRED, GENERAL GUIDANCE).
Customers write in Czech, English and Russian.

## Decisions

**PDF → Markdown, Markdown is the source of truth.** `scripts/pdf_to_knowledge.py` (pypdf)
converts the PDFs once into `knowledge/PRNT-00N.md` with front matter (`id`, `title`,
`language`, `category`, `visibility`, `version`, `updated`, `source`). The Markdown is reviewed
in git and is what gets ingested, so a PDF parsing glitch is visible in a diff, not hidden in
vectors. Files without front matter are skipped.

**One chunk per question.** Every `### question` block becomes one chunk (title + question +
answer, ≤ 2000 chars). Chunk ids are stable slugs (`PRNT-004#can-i-cancel-my-order`), Qdrant
point ids are `uuid5(chunk id)`. The documents are already Q&A-shaped, so fixed-size windows
would only split answers from their questions. The "Source and status notes" section is not
ingested.

**Embedding model chosen by measurement.** `evals/cases/retrieval_m3.json` has 32 queries in
cs/en/ru with the expected chunk ids; `python -m app.ai.rag.evaluate` compares models.

| Model (fastembed, local) | hit@1 | hit@5 | Notes |
|---|---|---|---|
| hash bag-of-words (test stub) | 0.07 | 0.14 | baseline |
| paraphrase-multilingual-mpnet-base-v2 | 0.68 | 0.93 | |
| multilingual-e5-large | 0.93 | 1.00 | scores compressed (0.75–0.77): no usable threshold |
| **google/embeddinggemma-300m** | 0.89 | 1.00 | answerable ≥ 0.316, off-topic ≤ 0.261; 768-dim, ~1.2 GB, ~20 ms/query on CPU |

embeddinggemma is chosen: same recall as e5 at k=5, and its score gap makes a threshold
possible. Its task prefixes are applied (`task: search result | query: …`,
`title: none | text: …`). License: Gemma terms of use (model downloaded at runtime into the
`models` volume, not redistributed in this repo). Anthropic has no embedding endpoint, and a
local model keeps customer questions on our machine.

**Retrieval.** Cosine distance, collection `prnt_knowledge_v1`, top 5, `RAG_MIN_SCORE=0.29`
(between the two measured clusters). The `visibility = public` filter is applied inside the
store, not by the caller. Short follow-ups (< 80 chars, e.g. "and to Slovakia?") are searched
together with the previous customer message.

**Ingestion is a sync, not a rebuild.** `python -m app.ai.rag.ingest` compares content hashes
with what is in Qdrant and only adds, updates or deletes the difference (idempotent; `--dry-run`
prints the plan). A change of embedding model or dimension recreates the collection. Docker
Compose runs it on every backend start; a failure there does not stop the API.

**Prompt injection boundary.** Retrieved text is HTML-escaped and wrapped in a
`<knowledge_base>` block; the customer's text is escaped inside `<customer_message>`, so neither
can close its block or forge the other. Knowledge is attached only to the latest turn; earlier
turns stay plain text, so history does not grow with old context. Prompt `prnter@v2` treats
both as data: statuses decide wording (PROVISIONAL → "estimate", LIVE DATA REQUIRED → "the team
will check", no invented numbers), document ids are not shown to the customer.

**Graceful degradation.** Qdrant or the model failing → `status: unavailable`, the answer
still streams and the model tells the customer to contact the team for specifics. No hits above
the threshold → `no_match`: off-topic gets the standard reply with the Kontakt form and
`SUPPORT_EMAIL`.

**Citations and observability.** The API emits a `sources` SSE event (title + question per
chunk) and the widget shows them under the answer. Each stored assistant message and Langfuse
generation records retrieval status, best score, chunk ids with scores and latency.

## Consequences

- The corpus is small (37 chunks); at this size a long-context prompt with all documents would
  also work. RAG is used because the owner wants the pattern and the corpus will grow; the
  retrieval eval keeps the comparison honest.
- First Docker start downloads ~1.2 GB of model weights into the `models` volume.
- The threshold is calibrated on 32 queries; re-run `app.ai.rag.evaluate` after adding
  documents or changing the model.
- Business decisions applied with M3: embroidery on every t-shirt area (migration 0004);
  PNG/JPG/WebP in the designer, SVG/PDF via the Kontakt form or email; support contact is the
  Kontakt form + `info@prnt.cz` until a phone exists (`SUPPORT_PHONE`).
