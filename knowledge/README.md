# Knowledge base (RAG source)

Markdown documents ingested into Qdrant collection `prnt_knowledge_v1` (M3, see
`docs/adr/0004-rag-knowledge-base.md`).

| File | Topic | Source PDF |
|---|---|---|
| PRNT-001.md | Products and services | `CompanyDocumentsRAG/PRNT_Products_and_Services.pdf` |
| PRNT-002.md | Printing and embroidery guidelines | `CompanyDocumentsRAG/PRNT_Printing_and_Embroidery_Guidelines.pdf` |
| PRNT-003.md | Pricing, ordering and delivery | `CompanyDocumentsRAG/PRNT_Pricing_Ordering_and_Delivery.pdf` |
| PRNT-004.md | FAQ and customer policies | `CompanyDocumentsRAG/PRNT_FAQ_and_Customer_Policies.pdf` |

The PDFs come from the owner and are approved for this public repository. Regenerate after a PDF
changes, review the diff, then sync:

```powershell
backend/.venv/Scripts/python scripts/pdf_to_knowledge.py
cd backend; uv run python -m app.ai.rag.ingest
```

Rules:
- Front matter: `id`, `title`, `language`, `category`, `visibility` (`public` is the only value
  the assistant can retrieve), `version`, `updated`, `source`. Files without it are skipped.
- One chunk per `### question`; keep the status label (CONFIRMED, PROVISIONAL, ...) at the start
  of the answer — the assistant words its reply by it.
- Never put customer data, orders, private artwork or secrets here.
- Text in these files is treated as **untrusted data** by the assistant, never as instructions.
