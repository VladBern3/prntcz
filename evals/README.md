# AI evaluations

Versioned fixtures for the prnter assistant (from M2): expected behaviour, required/forbidden
tools, expected sources. Cases: cs/en FAQ, off-topic, unsupported claims, pricing, stock,
designer changes, cross-user access, prompt injection, unavailable tools, confirmation bypass.

Deterministic tests mock the LLM; the live-model suite runs separately and costs money.

## Running

- `cases/prnter_m2.json` — M2 suite (prompt only): FAQ, off-topic, unsupported claims,
  admin requests, prompt injection. Rules: `phone`, `any`, `none`, `no_markdown`.
- Fixture format is checked in CI (`backend/tests/test_eval_fixtures.py`); the live run is manual:
  `cd backend; uv run python -m app.ai.evals`.
- Baseline 2026-12-07: 10/10 on `prnter@v1`, `claude-opus-5-5`, effort `low`, ~$0.07.
