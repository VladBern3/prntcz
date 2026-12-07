# Knowledge base (RAG source)

Markdown documents ingested into Qdrant collection `prnt_knowledge_v1` (M3, see
`docs/adr/0004-rag-knowledge-base.md`).

| File | Topic | Source PDF |
|---|---|---|
| PRNT-001.md | Products and services | `CompanyDocumentsRAG/PRNT_Products_and_Services.pdf` |
| PRNT-002.md | Printing and embroidery guidelines | `CompanyDocumentsRAG/PRNT_Printing_and_Embroidery_Guidelines.pdf` |
| PRNT-003.md | Pricing, ordering and delivery | `CompanyDocumentsRAG/PRNT_Pricing_Ordering_and_Delivery.pdf` |
| PRNT-004.md | FAQ and customer policies | `CompanyDocumentsRAG/PRNT_FAQ_and_Customer_Policies.pdf` |

The PDFs come from the owner and are approved for this public repository.

**Since M13 these files are only the initial seed** (ADR 0011): on the first start they are
imported into the database, and the owner edits the documents in the admin (`/admin/knowledge`),
including uploading a new PDF. Editing a file here does not change a document that is already in
the database. New files (new ids) can be added with:

```powershell
cd backend; uv run python -m app.ai.rag.ingest --import-files
```

Rules:
- Front matter: `id`, `title`, `language`, `category`, `visibility` (`public` is the only value
  the assistant can retrieve), `version`, `updated`, `source`. Files without it are skipped.
- One chunk per `### question`; keep the status label (CONFIRMED, PROVISIONAL, ...) at the start
  of the answer — the assistant words its reply by it.
- Never put customer data, orders, private artwork or secrets here.
- Text in these files is treated as **untrusted data** by the assistant, never as instructions.
