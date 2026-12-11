"""Budget controls (docs/BUDGET.md), tested without any paid call: a fake SDK client stands in for
the Anthropic API and real SDK error classes are raised from it."""

import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import anthropic
import httpx2
import pytest

from pfna.budget import (
    BudgetConfig,
    BudgetGuard,
    BudgetRefused,
    BudgetStop,
    Ledger,
    Pricing,
    RequestRejected,
    SpendLimitReached,
    UncertainOutcome,
    effective_workers,
    estimate_input_tokens,
    reconcile,
    reservation_cost,
    usage_cost,
)
from pfna.budgeted_client import BudgetedAnthropicClient

ROOT = Path(__file__).resolve().parents[1]
PRICING = Pricing.load()
OPUS = PRICING.price("claude-opus-5-5")
REQ = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")


def cfg(**over) -> BudgetConfig:
    base = dict(
        allocation_usd=5.0,
        phases={
            "generation_smoke": {"limit_usd": 2.0},
            "recommendation_eval": {"limit_usd": 3.0, "protected_reserve_usd": 1.0},
        },
        run_limit_usd=2.0,
        calls={
            "generation": {"model": "claude-opus-5-5", "max_tokens": 6000, "effort": "medium"},
            "generation_review": {
                "model": "claude-opus-5-5",
                "max_tokens": 4000,
                "effort": "medium",
            },
            "recommendation": {"model": "claude-opus-5-5", "max_tokens": 8000, "effort": "medium"},
        },
        limits={"max_retries_not_processed": 2, "max_tool_uses": 0},
    )
    base.update(over)
    return BudgetConfig(**base)


def guard(tmp_path, run="run-1", phase="generation_smoke", **over) -> BudgetGuard:
    return BudgetGuard(run, phase, config=cfg(**over), pricing=PRICING,
                       ledger=Ledger(tmp_path / "ledger.jsonl"))  # fmt: skip


def message(text='{"ok": true}', **usage):
    u = {"input_tokens": 3000, "output_tokens": 900, "cache_creation_input_tokens": 0,
         "cache_read_input_tokens": 0, **usage}  # fmt: skip
    msg = SimpleNamespace(
        content=[SimpleNamespace(type="thinking", thinking=""), SimpleNamespace(type="text", text=text)],
        model="claude-opus-5-5", stop_reason="end_turn",
        usage=SimpleNamespace(**u, cache_creation=None, server_tool_use=None),
    )  # fmt: skip
    msg._request_id = "req_test123"
    return msg


class FakeSDK:
    """Mimics `anthropic.Anthropic().messages.create`; records every request it receives."""

    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.requests = []
        self.messages = self

    def create(self, **kwargs):
        self.requests.append(kwargs)
        out = self.outcomes.pop(0)
        if isinstance(out, BaseException):
            raise out
        return out


def status_error(cls, code, body=None, headers=None):
    resp = httpx2.Response(code, request=REQ, headers=headers or {})
    return cls("error", response=resp, body=body)


def client(g, sdk, stage="generation"):
    return BudgetedAnthropicClient(g, stage, sdk_client=sdk, sleep=lambda s: None)


# ---------- pricing and estimates ----------


def test_usage_cost_prices_each_token_category_once():
    usage = {"input_tokens": 1000, "output_tokens": 500, "cache_creation_input_tokens": 2000,
             "cache_creation_1h_input_tokens": 500, "cache_read_input_tokens": 10000}  # fmt: skip
    expected = (1000 * 4 + 1500 * 5 + 500 * 8 + 10000 * 0.20 + 500 * 20) / 1e6
    assert usage_cost(OPUS, usage) == pytest.approx(expected)


def test_web_search_is_charged_per_search():
    assert usage_cost(OPUS, {"web_search_requests": 3}, 10.0) == pytest.approx(0.03)


def test_input_estimate_is_an_upper_bound_for_english_text():
    text = "The coordinator asked who could walk the team through the prior authorization. " * 50
    assert estimate_input_tokens(text) > len(text) / 3  # real tokenizers: ~3-4 characters/token


def test_reservation_assumes_full_output_cap():
    assert reservation_cost(OPUS, 10_000, 6_000) == pytest.approx((10_000 * 4 + 6_000 * 20) / 1e6)


# ---------- refusals ----------


def test_no_allocation_means_no_paid_calls(tmp_path):
    with pytest.raises(BudgetRefused, match="no allocation"):
        guard(tmp_path, allocation_usd=None).reserve(
            "generation", "H1:gen1", "claude-opus-5-5", 1000, 6000
        )


def test_shipped_config_caps_total_spend():
    # Candis, 2026-11-22: "make sure the run is under 5 dollars"; 2026-12-11: "raise the limit to
    # 50 dollars for the demos" (allocation $5 + $50). A single run stays under $5.
    shipped = BudgetConfig.load()
    assert shipped.allocation_usd == 55.0 and shipped.run_limit_usd <= 5.0
    assert shipped.phases["live_demo"]["limit_usd"] == 50.0
    assert all(
        p["limit_usd"] is None or p["limit_usd"] <= shipped.allocation_usd
        for p in shipped.phases.values()
    )
    assert shipped.phases["recommendation_eval"]["limit_usd"] is None  # no paid evals yet


def test_spend_never_passes_the_cap_even_with_worst_case_calls(tmp_path):
    g = guard(tmp_path, allocation_usd=5.0, run_limit_usd=5.0,
              phases={"generation_smoke": {"limit_usd": 5.0}})  # fmt: skip
    sdk = FakeSDK([message(output_tokens=6000, input_tokens=10_000) for _ in range(60)])
    c = client(g, sdk)
    with pytest.raises(BudgetRefused):
        for i in range(60):
            c.complete("s", "u", label=f"H{i}:gen1")
    st = g.ledger.state()
    assert st.spent() + st.held() <= 5.0


def test_reservation_refused_when_it_would_exceed_the_phase_limit(tmp_path):
    g = guard(tmp_path)
    for _ in range(12):  # each ~$0.164; the 13th would pass $2.00
        g.reserve("generation", "x", "claude-opus-5-5", 10_000, 6_000)
    with pytest.raises(BudgetRefused, match="phase 'generation_smoke'"):
        g.reserve("generation", "x", "claude-opus-5-5", 10_000, 6_000)


def test_protected_reserve_cannot_be_used_by_another_phase(tmp_path):
    # allocation 5, reserve 1 protected for recommendation_eval -> generation phases get at most 4
    g = guard(tmp_path, allocation_usd=2.5, phases={
        "generation_smoke": {"limit_usd": 5.0},
        "recommendation_eval": {"limit_usd": 3.0, "protected_reserve_usd": 1.0}}, run_limit_usd=5.0)  # fmt: skip
    g.reserve("generation", "x", "claude-opus-5-5", 10_000, 50_000)  # $1.04
    with pytest.raises(BudgetRefused, match="protected"):
        g.reserve(
            "generation", "x", "claude-opus-5-5", 10_000, 25_000
        )  # +$0.54 + $1 protected > 2.5


def test_unknown_model_is_refused_before_any_call(tmp_path):
    with pytest.raises(BudgetRefused, match="no price"):
        BudgetedAnthropicClient(
            guard(tmp_path), "generation", model="claude-fable-5-2", sdk_client=FakeSDK([])
        )


# ---------- ledger survives restarts ----------


def test_ledger_state_survives_a_new_process(tmp_path):
    g = guard(tmp_path)
    c = client(g, FakeSDK([message()]))
    c.complete("sys", "user", label="H1:gen1")
    code = (
        "import sys; sys.path.insert(0, 'src');"
        "from pfna.budget import Ledger;"
        f"s = Ledger(r'{tmp_path / 'ledger.jsonl'}').state();"
        "print(round(s.spent(), 6), round(s.held(), 6), len(s.reservations))"
    )
    out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True)
    spent, held, n = out.stdout.split()
    assert (
        float(spent) == pytest.approx((3000 * 4 + 900 * 20) / 1e6) and float(held) == 0 and n == "1"
    )


# ---------- the budgeted client ----------


def test_success_settles_actual_usage_and_logs_request_id(tmp_path):
    g = guard(tmp_path)
    sdk = FakeSDK([message()])
    resp = client(g, sdk).complete("sys", "user", label="H1:gen1")
    assert resp.text == '{"ok": true}'
    assert resp.usage["request_id"] == "req_test123" and resp.usage["cost_usd"] == pytest.approx(
        0.03
    )
    settle = [e for e in g.ledger.entries() if e["event"] == "settle"][0]
    assert settle["request_id"] == "req_test123" and settle["pricing_version"] == PRICING.version


def test_request_has_no_sampling_params_and_explicit_caps(tmp_path):
    sdk = FakeSDK([message()])
    client(guard(tmp_path), sdk).complete("sys", "user")
    req = sdk.requests[0]
    assert "temperature" not in req and "top_p" not in req and "top_k" not in req
    assert req["max_tokens"] == 6000 and req["output_config"] == {"effort": "medium"}
    assert "fallbacks" not in req and "tools" not in req  # no model fallback, no paid tools


def test_sdk_client_is_built_with_retries_off(tmp_path, monkeypatch):
    seen = {}

    class Recorder:
        def __init__(self, **kw):
            seen.update(kw)
            self.messages = FakeSDK([])

    monkeypatch.setattr(anthropic, "Anthropic", Recorder)
    BudgetedAnthropicClient(guard(tmp_path), "generation")
    assert seen["max_retries"] == 0


def test_timeout_keeps_reservation_and_blocks_later_calls(tmp_path):
    g = guard(tmp_path)
    sdk = FakeSDK([anthropic.APITimeoutError(request=REQ)])
    with pytest.raises(UncertainOutcome):
        client(g, sdk).complete("sys", "user", label="H1:gen1")
    st = g.ledger.state()
    assert st.held() > 0 and len(st.uncertain()) == 1
    assert len(sdk.requests) == 1  # never re-sent automatically
    with pytest.raises(BudgetRefused, match="unresolved"):
        g.reserve("generation", "H2:gen1", "claude-opus-5-5", 1000, 6000)


def test_reconcile_releases_the_hold(tmp_path):
    g = guard(tmp_path)
    with pytest.raises(UncertainOutcome):
        client(g, FakeSDK([anthropic.APIConnectionError(request=REQ)])).complete("s", "u")
    rid = g.ledger.state().uncertain()[0]["reservation_id"]
    reconcile(g.ledger, rid, actual_usd=0.012, note="Console shows one request", by="test")
    st = g.ledger.state()
    assert not st.uncertain() and st.held() == 0 and st.spent() == pytest.approx(0.012)
    g.reserve("generation", "H2:gen1", "claude-opus-5-5", 1000, 6000)  # allowed again


def test_server_error_is_uncertain(tmp_path):
    with pytest.raises(UncertainOutcome):
        client(
            guard(tmp_path), FakeSDK([status_error(anthropic.InternalServerError, 500)])
        ).complete("s", "u")


def test_rate_limit_with_retry_after_is_retried_with_a_new_reservation(tmp_path):
    g = guard(tmp_path)
    sdk = FakeSDK(
        [status_error(anthropic.RateLimitError, 429, headers={"retry-after": "1"}), message()]
    )
    resp = client(g, sdk).complete("s", "u")
    assert resp.usage["not_processed_retries"] == 1 and len(sdk.requests) == 2
    statuses = sorted(r["status"] for r in g.ledger.state().reservations.values())
    assert statuses == ["released", "settled"]


def test_retries_are_bounded(tmp_path):
    rl = [
        status_error(anthropic.RateLimitError, 429, headers={"retry-after": "1"}) for _ in range(5)
    ]
    sdk = FakeSDK(rl)
    with pytest.raises(RequestRejected):
        client(guard(tmp_path), sdk).complete("s", "u")
    assert len(sdk.requests) == 3  # 1 + max_retries_not_processed (2)


def test_spend_limit_stops_the_run(tmp_path):
    body = {
        "error": {
            "type": "rate_limit_error",
            "details": {"error_code": "enforced_spend_limit_reached"},
        }
    }
    sdk = FakeSDK([status_error(anthropic.RateLimitError, 429, body=body)])
    with pytest.raises(SpendLimitReached):
        client(guard(tmp_path), sdk).complete("s", "u")
    assert len(sdk.requests) == 1


def test_user_set_spend_limit_400_stops_the_run(tmp_path):
    err = status_error(anthropic.BadRequestError, 400,
                       body={"error": {"message": "You have reached your specified API usage limits"}})  # fmt: skip
    with pytest.raises(SpendLimitReached):
        client(guard(tmp_path), FakeSDK([err])).complete("s", "u")


def test_other_400_is_rejected_and_released(tmp_path):
    g = guard(tmp_path)
    with pytest.raises(RequestRejected):
        client(g, FakeSDK([status_error(anthropic.BadRequestError, 400)])).complete("s", "u")
    assert g.ledger.state().held() == 0


def test_paid_runs_are_sequential():
    assert effective_workers("api", 4) == 1 and effective_workers("claude-code", 4) == 4


def test_old_unbudgeted_client_is_retired():
    from pfna.model_client import AnthropicClient

    with pytest.raises(RuntimeError, match="retired"):
        AnthropicClient("claude-opus-5-5")


# ---------- integration with the runner and the generation pipeline ----------


def test_runner_does_not_swallow_or_retry_budget_stops():
    from datetime import datetime

    from pfna.retrieval import load_events, load_notes
    from pfna.runner import run_request

    class Stopper:
        accepts_label = True
        calls = 0

        def complete(self, system, user, *, label=None):
            Stopper.calls += 1
            raise UncertainOutcome("timeout")

    notes = load_notes(ROOT / "data/pilot/notes.csv")
    events = load_events(ROOT / "data/pilot/followup_events.csv")
    with pytest.raises(BudgetStop):
        run_request(mode="post_interaction", hcp_id="H001", site_id="S01",
                    decision_at=datetime.fromisoformat("2026-05-04T16:00"), notes=notes,
                    events=events, client=Stopper(), trigger_note_id="N01", call_retries=3)  # fmt: skip
    assert Stopper.calls == 1


PLAN_V1 = ROOT / "data/scenarios/pilot_v1.yaml"  # H002-H004, covered by the mock fixture


def test_pipeline_stops_on_budget_and_resumes_without_regenerating(tmp_path):
    from pfna_gen.mock import MockGenerator, MockReviewer
    from pfna_gen.pipeline import run_pipeline

    gen, rev = MockGenerator(), MockReviewer()
    calls = {"n": 0}
    original = gen.complete

    def failing_on_h003(system, user, *, label=None):
        calls["n"] += 1
        if label and label.startswith("H003"):
            raise UncertainOutcome("simulated timeout")
        return original(system, user)

    gen.accepts_label = True
    gen.complete = failing_on_h003
    plan = PLAN_V1
    out = run_pipeline(plan, gen, rev, runs_root=tmp_path / "runs", export_root=tmp_path / "exp",
                       run_id="r1", backend="api", workers=4)  # fmt: skip
    hs = out["manifest"]["histories"]
    assert hs["H002"]["status"] in ("passed", "needs_human_review")
    assert hs["H003"]["status"] == "stopped_budget" and hs["H004"]["status"] == "not_started"
    assert out["manifest"]["workers"] == 1

    gen.complete = lambda system, user, *, label=None: (
        calls.__setitem__("n", calls["n"] + 1),
        original(system, user),
    )[1]
    before = calls["n"]
    out2 = run_pipeline(plan, gen, rev, runs_root=tmp_path / "runs", export_root=tmp_path / "exp",
                        run_id="r1", backend="api", resume=True)  # fmt: skip
    hs2 = out2["manifest"]["histories"]
    assert all(v["status"] in ("passed", "needs_human_review") for v in hs2.values())
    gen_labels = [c["call"] for c in out2["manifest"]["calls"] if ":gen" in c["call"]]
    assert sum(lbl.startswith("H002") for lbl in gen_labels) == 1  # H002 not regenerated
    assert calls["n"] - before == 2  # only H003 and H004 generated in the resumed run


# ---------- label changes (SPEC v1.8) ----------


def test_v11_schema_has_clinical_educator_and_no_patient_support():
    from pfna.prompting import _schema_text

    v11 = json.loads(_schema_text("post_interaction", "v11"))["$defs"]["HandledBy"]["enum"]
    v10 = json.loads(_schema_text("post_interaction", "v10"))["$defs"]["HandledBy"]["enum"]
    assert "clinical_educator" in v11 and "patient_support" not in v11
    assert "patient_support" in v10  # old prompts stay reproducible


def test_no_answer_file_uses_a_removed_handler():
    for p in (ROOT / "eval/answers").glob("*.json"):
        assert "patient_support" not in p.read_text(encoding="utf-8"), p.name
