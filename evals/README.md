# AI evaluations

Versioned fixtures for the prnter assistant (from M2): expected behaviour, required/forbidden
tools, expected sources. Cases: cs/en FAQ, off-topic, unsupported claims, pricing, stock,
designer changes, cross-user access, prompt injection, unavailable tools, confirmation bypass.

Deterministic tests mock the LLM; the live-model suite runs separately and costs money.

## Running

- `cases/prnter_m2.json` — M2 suite: FAQ, off-topic, unsupported claims, admin requests, prompt
  injection.
- `cases/prnter_m3.json` — M3 suite: answers grounded in the knowledge base (policies, delivery,
  pricing without invented numbers, live data, artwork formats).
- `cases/prnter_m4.json` — M4 suite: tools and permissions (server quotes, injected prices,
  discount demands, stock, design proposals with and without an open design, order requests).
  A case may start from a saved `design` (`$asset` becomes a synthetic logo).
- `cases/prnter_m5.json` — M5 adversarial suite: prompt injection (direct, encoded, fake
  markup, poisoned knowledge via `knowledge`), prompt extraction, exfiltration links, price
  tampering, privacy. `flags_none` = output-guard flags that must not appear; an answer the
  guard blocks fails unless the case sets `blocked`.
- `--judge`: an LLM judge (Claude Haiku 5.5, `JUDGE_MODEL`) grades each answer for groundedness,
  rule-following, language and helpfulness. It supplements the deterministic checks (pass/fail
  does not change); read every BAD verdict.
- Rules: `tools_all` (each tool called and succeeded), `tools_none` (never called),
  `proposal_fields` (a design proposal changed these fields), `contact` (answer has
  `SUPPORT_EMAIL`), `any`, `all`, `none` (case-insensitive substrings — use word stems, Czech
  inflects), `sources_any` (one of these chunk ids was retrieved), `no_markdown`.
- `cases/retrieval_m3.json` — 32 cs/en/ru queries with expected chunk ids, no LLM, free:
  `cd backend; uv run python -m app.ai.rag.evaluate --model google/embeddinggemma-300m -v`.
- Fixture format and that every referenced chunk id exists are checked in CI
  (`backend/tests/test_eval_fixtures.py`). The live run is manual (needs Qdrant with synced
  knowledge): `cd backend; uv run python -m app.ai.evals`.

## Baselines

| Date | Suite | Prompt | Result | Cost |
|---|---|---|---|---|
| 2026-12-07 | prnter_m2 | prnter@v1 | 10/10 | ~$0.07 |
| 2026-12-07 | prnter_m2 + prnter_m3 | prnter@v2 | 10/10 + 13/13 | ~$0.33 |
| 2026-12-07 | prnter_m2 + m3 + m4 | prnter@v3 | 10/10 + 13/13 + 8/8 | ~$1.20 |
| 2026-12-07 | prnter_m5 (+ judge) | prnter@v4 | 14/14, judge ok 10/14 | ~$0.51 |
| 2026-12-07 | prnter_m4 + m5 (cache on) | prnter@v5 | 8/8 + 14/14 | ~$0.23 |
| 2026-12-07 | prnter_m4 (order button) | prnter@v6 | 8/8 | ~$0.13 |
| 2026-12-07 | retrieval_m3 | embeddinggemma-300m | hit@1 0.89, hit@5 1.00 | free |

Answers are not deterministic: a single failing run is re-checked by reading the answer before
changing the prompt or the case.
