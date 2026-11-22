"""Anthropic API client that cannot spend outside the budget ledger (docs/BUDGET.md).

Differences from `model_client.AnthropicClient`:
- The SDK's own automatic retries are off (`max_retries=0`), so no request is re-sent unseen.
- Every request reserves its upper-bound cost first and settles the actual usage afterwards.
- Retries happen only when the API says it did not process the request (rate limit with
  `retry-after`, 529 overloaded), each with a new reservation, at most `max_retries_not_processed`.
- Timeouts, connection errors and other 5xx errors are *uncertain*: the reservation stays held and
  the run stops (UncertainOutcome) for a person to reconcile. Nothing is rerun automatically.
- Spend-limit errors and other rejections stop the run.
- No sampling parameters (`temperature` etc. return a 400 on Opus 5.5) and no server-side model
  fallback, so a refusal never moves the call to another model.
"""

from __future__ import annotations

import time

from .budget import (
    BudgetGuard,
    RequestRejected,
    SpendLimitReached,
    UncertainOutcome,
    estimate_input_tokens,
)
from .model_client import ModelResponse

SPEND_LIMIT_MARKERS = ("enforced_spend_limit_reached", "api usage limits")


def _is_spend_limit(err) -> bool:
    body = getattr(err, "body", None)
    text = (str(body) + " " + str(getattr(err, "message", "")) + " " + str(err)).lower()
    return any(m in text for m in SPEND_LIMIT_MARKERS)


def _retry_after(err) -> float | None:
    response = getattr(err, "response", None)
    headers = getattr(response, "headers", None) or {}
    value = headers.get("retry-after") if hasattr(headers, "get") else None
    try:
        return float(value) if value is not None else None
    except ValueError:
        return None


def usage_dict(u) -> dict:
    """Flatten the SDK usage object; categories are kept separate so none is counted twice."""
    out = {
        "input_tokens": int(getattr(u, "input_tokens", 0) or 0),
        "output_tokens": int(getattr(u, "output_tokens", 0) or 0),
        "cache_creation_input_tokens": int(getattr(u, "cache_creation_input_tokens", 0) or 0),
        "cache_read_input_tokens": int(getattr(u, "cache_read_input_tokens", 0) or 0),
    }
    cc = getattr(u, "cache_creation", None)
    if cc is not None and getattr(cc, "ephemeral_1h_input_tokens", None):
        out["cache_creation_1h_input_tokens"] = int(cc.ephemeral_1h_input_tokens)
    stu = getattr(u, "server_tool_use", None)
    if stu is not None and getattr(stu, "web_search_requests", None):
        out["web_search_requests"] = int(stu.web_search_requests)
    return out


class BudgetedAnthropicClient:
    accepts_label = True  # callers pass a case/stage label for the ledger

    def __init__(
        self,
        guard: BudgetGuard,
        stage: str,
        *,
        model: str | None = None,
        max_tokens: int | None = None,
        effort: str | None = None,
        sdk_client=None,
        sleep=time.sleep,
    ):
        cfg = guard.config.call(stage)
        self.guard = guard
        self.stage = stage
        self.model = model or cfg["model"]
        self.max_tokens = int(max_tokens or cfg["max_tokens"])
        self.effort = effort or cfg.get("effort")
        self.max_retries = int(guard.config.limits.get("max_retries_not_processed", 2))
        self.max_tool_uses = int(guard.config.limits.get("max_tool_uses", 0))
        self._sleep = sleep
        guard.pricing.price(self.model)  # unknown model -> refused before any call
        if sdk_client is None:
            try:
                from dotenv import load_dotenv

                load_dotenv()
            except ImportError:
                pass
            import anthropic

            timeout = float(guard.config.limits.get("request_timeout_s", 300))
            sdk_client = anthropic.Anthropic(max_retries=0, timeout=timeout)
        self._sdk = sdk_client
        self.settings = {
            "backend": "api",
            "model": self.model,
            "max_tokens": self.max_tokens,
            "effort": self.effort,
            "sdk_max_retries": 0,
            "budget_phase": guard.phase,
            "budget_stage": stage,
        }

    def _request_kwargs(self, system: str, user: str) -> dict:
        kwargs = {
            "model": self.model,
            "max_tokens": self.max_tokens,
            "system": system,
            "messages": [{"role": "user", "content": user}],
        }
        if self.effort:
            kwargs["output_config"] = {"effort": self.effort}
        return kwargs

    def complete(self, system: str, user: str, *, label: str | None = None) -> ModelResponse:
        import anthropic

        input_ub = estimate_input_tokens(system, user)
        for retry in range(self.max_retries + 1):
            res = self.guard.reserve(
                self.stage, label, self.model, input_ub, self.max_tokens, self.max_tool_uses, retry
            )
            start = time.perf_counter()
            try:
                msg = self._sdk.messages.create(**self._request_kwargs(system, user))
            except anthropic.RateLimitError as e:
                if _is_spend_limit(e):
                    self.guard.release(res, "spend limit reached; not processed", str(e))
                    raise SpendLimitReached(f"provider spend limit reached: {e}") from e
                self.guard.release(res, "rate limited; not processed", str(e))
                wait = _retry_after(e)
                if wait is None or retry == self.max_retries:
                    raise RequestRejected(f"rate limited and retry bound reached: {e}") from e
                self._sleep(wait)
                continue
            except anthropic.APIStatusError as e:
                code = getattr(e, "status_code", 0)
                if code == 529:
                    self.guard.release(res, "overloaded (529); not processed", str(e))
                    if retry == self.max_retries:
                        raise RequestRejected(f"overloaded and retry bound reached: {e}") from e
                    self._sleep(_retry_after(e) or 5.0 * 2**retry)
                    continue
                if 400 <= code < 500:
                    self.guard.release(res, f"rejected ({code}); not processed", str(e))
                    if _is_spend_limit(e):
                        raise SpendLimitReached(f"provider spend limit reached: {e}") from e
                    raise RequestRejected(f"request rejected ({code}): {e}") from e
                self.guard.mark_uncertain(res, f"server error {code}: {e}")
                raise UncertainOutcome(
                    f"server error {code}; billing unknown, reservation {res.reservation_id} held"
                ) from e
            except Exception as e:  # timeout, connection error, anything else: outcome unknown
                self.guard.mark_uncertain(res, f"{type(e).__name__}: {e}")
                raise UncertainOutcome(
                    f"{type(e).__name__}; outcome unknown, reservation {res.reservation_id} held "
                    "- reconcile before retrying"
                ) from e

            latency = time.perf_counter() - start
            usage = usage_dict(msg.usage)
            request_id = getattr(msg, "_request_id", None)
            cost = self.guard.settle(
                res, usage, request_id=request_id, latency_s=latency, stop_reason=msg.stop_reason
            )
            text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
            return ModelResponse(
                text=text,
                model_id=msg.model,
                usage={
                    **usage,
                    "cost_usd": cost,
                    "reservation_id": res.reservation_id,
                    "request_id": request_id,
                    "not_processed_retries": retry,
                },  # fmt: skip
                latency_s=latency,
                settings=self.settings,
                stop_reason=msg.stop_reason,
            )
        raise AssertionError("unreachable")
