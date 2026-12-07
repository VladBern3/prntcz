import pytest

from app.ai import prompts
from app.ai.llm import Completion, estimate_cost_usd
from app.ai.observability import mask, pseudonym, redact
from app.ai.ratelimit import RateLimiter
from app.core.config import get_settings


def test_prompt_renders_contact_and_is_versioned():
    p = prompts.load("prnter")
    assert "{{" not in p.text
    assert get_settings().support_email in p.text
    assert p.id.startswith("prnter@v5#") and len(p.sha) == 12
    assert "Kontakt" in p.text


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("mail me at jan.novak@example.com", "mail me at [email]"),
        ("call +420 777 123 456 please", "call [phone] please"),
        ("card 4111 1111 1111 1111 ok", "card [card] ok"),
        ("size XL, 25 kusů, 300 mm", "size XL, 25 kusů, 300 mm"),
    ],
)
def test_redact(raw, expected):
    assert redact(raw) == expected


def test_mask_is_recursive():
    data = {"input": [{"role": "user", "content": "x@example.com"}], "n": 3}
    assert mask(data=data) == {"input": [{"role": "user", "content": "[email]"}], "n": 3}


def test_pseudonym_is_stable_and_opaque():
    assert pseudonym("abc") == pseudonym("abc") != pseudonym("abd")
    assert "abc" not in pseudonym("abc")


def test_cost_estimate():
    c = Completion(model="claude-opus-5-5", input_tokens=1_000_000, output_tokens=100_000)
    assert estimate_cost_usd(c, get_settings().llm_prices) == pytest.approx(4.0 + 2.0)
    assert estimate_cost_usd(Completion(model="unknown"), get_settings().llm_prices) is None


def test_rate_limiter_windows():
    now = [0.0]
    rl = RateLimiter(clock=lambda: now[0])
    rules = [("a", 2, 60), ("b", 3, 3600)]
    assert rl.check(rules) is None
    assert rl.check(rules) is None
    assert rl.check(rules) == pytest.approx(60)
    now[0] = 61
    assert rl.check(rules) is None  # minute window freed
    now[0] = 62
    assert rl.check(rules) == pytest.approx(3600 - 62)  # hourly window exhausted (3 hits)


def test_tracing_records_generation(monkeypatch):
    from app.ai import observability

    calls = {}

    class Obs:
        trace_id = "t1"

        def update(self, **kw):
            calls["update"] = kw

        def end(self):
            calls["ended"] = True

    class Client:
        def start_observation(self, **kw):
            calls["start"] = kw
            return Obs()

    monkeypatch.setattr(observability, "_client", lambda: Client())
    gen = observability.start_generation(
        name="prnter.chat",
        conversation_id="c1",
        owner="u1",
        prompt_id="prnter@v1#x",
        model="claude-opus-5-5",
        model_parameters={"effort": "low"},
        input=[{"role": "user", "content": "hi"}],
    )
    assert gen.trace_id == "t1" and calls["start"]["as_type"] == "generation"
    c = Completion(
        model="claude-opus-5-5", stop_reason="end_turn", input_tokens=10, output_tokens=5
    )
    gen.finish("hello", c)
    assert calls["ended"] and calls["update"]["usage_details"]["input"] == 10
    assert calls["update"]["cost_details"]["total"] > 0
    assert calls["update"]["metadata"]["prompt"] == "prnter@v1#x"


def test_tracing_disabled_is_noop():
    from app.ai import observability

    gen = observability.start_generation(
        name="x",
        conversation_id="c",
        owner="o",
        prompt_id="p",
        model="m",
        model_parameters={},
        input=[],
    )
    assert gen.trace_id is None
    gen.finish("", Completion())  # must not raise
