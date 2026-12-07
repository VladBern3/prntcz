"""Prompt-caching benchmark (M6): the same 3-turn Czech conversation under three configs.

    uv run python -m app.ai.cachebench          # live API, ~$0.5-1 per run

1. `v4-nocache`  prompt v4, no catalog block, caching off   (M5 baseline)
2. `v4-cache`    prompt v4, no catalog block, caching on
3. `v5-catalog`  prompt v5 + catalog block, caching on       (M6 default)

Per model call it prints input / cache read / cache write / output tokens, time to first token
and the estimated cost. Run it with a cold cache (nothing else for 5 minutes): configs do not
share a prefix with each other, but a second run within the TTL starts warm.
"""

import sys

from app.ai import prompts
from app.ai.agent import run_agent
from app.ai.evals import eval_guest
from app.ai.llm import AnthropicLLM, Completion, Turn, as_messages, estimate_cost_usd
from app.ai.rag.retrieval import retrieve
from app.ai.tools.base import ToolContext
from app.ai.tools.shop import SHOP_TOOLS, catalog_summary
from app.core.config import get_settings
from app.db import get_session_factory
from app.services.chat import retrieval_query, with_knowledge

TURNS = [
    "Kolik stojí 30 černých triček s výšivkou na hrudi, 10 M a 20 L?",
    "A kdyby to bylo 50 kusů?",
    "Jak dlouho trvá výroba?",
]
CONFIGS = [
    ("v4-nocache", "v4", False, False),
    ("v4-cache", "v4", False, True),
    ("v5-catalog", "v5", True, True),
]


def run_config(name: str, version: str, with_catalog: bool, cache: bool) -> dict:
    s = get_settings().model_copy(update={"llm_prompt_cache": cache})
    llm = AnthropicLLM(s)
    prompt = prompts.load("prnter", version)
    with get_session_factory()() as db:
        system = [prompt.text] + ([catalog_summary(db)] if with_catalog else [])
    history: list[Turn] = []
    sums = {"calls": 0, "input": 0, "cache_read": 0, "cache_write": 0, "output": 0, "cost": 0.0}
    print(f"\n== {name} ({prompt.id}, catalog={with_catalog}, cache={cache})")
    print("turn step tools                 input  c.read c.write output  ttft_ms")
    with eval_guest() as principal:
        ctx = ToolContext(principal, get_session_factory())
        for i, text in enumerate(TURNS, 1):
            history.append(Turn("user", text))
            retrieval = retrieve(retrieval_query(history))
            messages = as_messages(with_knowledge(history, retrieval))
            total = Completion()
            answer = "".join(
                ev.text
                for ev in run_agent(
                    llm, system, messages, SHOP_TOOLS.for_principal(principal), ctx, total
                )
                if ev.tool is None
            )
            history.append(Turn("assistant", answer))
            for n, st in enumerate(total.extra.get("step_usage", []), 1):
                print(
                    f"{i:>4} {n:>4} {','.join(st['tools']) or '-':<20} {st['input']:>6} "
                    f"{st['cache_read']:>7} {st['cache_write']:>7} {st['output']:>6} "
                    f"{st['first_token_ms'] or '-':>8}"
                )
                sums["calls"] += 1
            for key, attr in [
                ("input", "input_tokens"),
                ("cache_read", "cache_read_tokens"),
                ("cache_write", "cache_write_tokens"),
                ("output", "output_tokens"),
            ]:
                sums[key] += getattr(total, attr)
            sums["cost"] += estimate_cost_usd(total, s.llm_prices) or 0
            print(f"     -> {answer[:110]!r}")
    print(
        f"   total: {sums['calls']} calls, input {sums['input']}, cache read "
        f"{sums['cache_read']}, cache write {sums['cache_write']}, output {sums['output']}, "
        f"est. ${sums['cost']:.4f}"
    )
    return sums


def main(names: list[str]) -> int:
    results = {c[0]: run_config(*c) for c in CONFIGS if not names or c[0] in names}
    print("\nconfig        calls  input  c.read c.write output   cost")
    for name, r in results.items():
        print(
            f"{name:<12} {r['calls']:>6} {r['input']:>6} {r['cache_read']:>7} "
            f"{r['cache_write']:>7} {r['output']:>6} ${r['cost']:.4f}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
