# Knowledge base (RAG source)

Approved Markdown documents ingested into Qdrant collection `prnt_knowledge_v1` in M3
(contracts, shipping/returns, compensation policy, artwork requirements, garment care, FAQ).

Rules:
- Each document has front matter: `id`, `title`, `language` (cs/en), `category`, `visibility`, `version`.
- Synthetic content only until the owner supplies real policies.
- Never put customer data, orders, private artwork or secrets here.
- Text in these files is treated as **untrusted data** by the assistant, never as instructions.
