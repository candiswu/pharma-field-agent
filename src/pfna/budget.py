"""Budget controls for paid Claude API calls (docs/BUDGET.md).

Every paid call goes through a `BudgetGuard`:

1. `reserve()` before the request: a conservative upper-bound cost (input upper bound x input price
   + max_tokens x output price + enabled tool charges). Refused if it would exceed the run, phase,
   or total allocation, if a protected reserve would be eaten into, or if any earlier reservation is
   still unresolved. Fail-closed: no allocation configured means no paid calls.
2. `settle()` after a response, with the actual usage (each token category priced once).
3. `release()` when the API definitely did not process the request (nothing billed).
4. `mark_uncertain()` when completion or billing is unknown (timeout, connection error, 5xx): the
   reservation stays held and every later reservation is refused until a person reconciles it
   (`python scripts/budget.py reconcile ...`). Nothing is rerun automatically.

The ledger is an append-only JSONL file (`runs/budget/ledger.jsonl`) that survives restarts. Writes
take an exclusive file lock, so the check-and-reserve step is atomic across threads and processes on
this machine. It only sees calls made through this app (not teammates' keys, the Console playground
or Claude Code); provider-side workspace spend limits are the second layer.
"""

from __future__ import annotations

import fcntl
import json
import math
import os
import threading
import uuid
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PRICING_PATH = ROOT / "config/pricing.yaml"
BUDGET_PATH = ROOT / "config/budget.yaml"
LEDGER_PATH = ROOT / "runs/budget/ledger.jsonl"


# ---------- errors ----------


class BudgetStop(RuntimeError):
    """Stop the whole run. Never retried and never turned into an ordinary 'incomplete' result."""


class BudgetRefused(BudgetStop):
    """The reservation would exceed a limit, no allocation is set, or a reservation is unresolved."""


class UncertainOutcome(BudgetStop):
    """The request may or may not have been processed/billed. The reservation stays held."""


class SpendLimitReached(BudgetStop):
    """The provider reported a spend limit (organization, workspace or tier cap)."""


class RequestRejected(BudgetStop):
    """The API rejected the request (4xx). Not billed, but it would fail again for every call."""


# ---------- pricing ----------


@dataclass(frozen=True)
class Price:
    input: float
    output: float
    cache_write_5m: float
    cache_write_1h: float
    cache_read: float
    max_input_tokens: int | None = None


@dataclass(frozen=True)
class Pricing:
    version: str
    source: str
    web_search_per_1000: float
    models: dict[str, Price]

    @classmethod
    def load(cls, path: Path = PRICING_PATH) -> Pricing:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        version = raw["current"]
        v = raw["versions"][version]
        models = {
            name: Price(
                input=m["input"],
                output=m["output"],
                cache_write_5m=m["cache_write_5m"],
                cache_write_1h=m["cache_write_1h"],
                cache_read=m["cache_read"],
                max_input_tokens=m.get("max_input_tokens_at_this_price"),
            )
            for name, m in v["models"].items()
        }
        return cls(version, v["source"], float(v["web_search_per_1000"]), models)

    def price(self, model: str) -> Price:
        if model not in self.models:
            raise BudgetRefused(
                f"no price for model {model!r} in config/pricing.yaml (version {self.version}); "
                "add it from the official pricing page before calling it"
            )
        return self.models[model]


def usage_cost(price: Price, usage: dict, web_search_per_1000: float = 0.0) -> float:
    """USD at list price. Each token category is counted once.

    `input_tokens` is only the uncached input after the last cache breakpoint; cache writes and
    cache reads are separate fields and are priced separately (never added to input_tokens).
    """
    cache_write = int(usage.get("cache_creation_input_tokens") or 0)
    cache_write_1h = min(int(usage.get("cache_creation_1h_input_tokens") or 0), cache_write)
    cache_write_5m = cache_write - cache_write_1h
    usd = (
        int(usage.get("input_tokens") or 0) * price.input
        + cache_write_5m * price.cache_write_5m
        + cache_write_1h * price.cache_write_1h
        + int(usage.get("cache_read_input_tokens") or 0) * price.cache_read
        + int(usage.get("output_tokens") or 0) * price.output
    ) / 1e6
    usd += int(usage.get("web_search_requests") or 0) * web_search_per_1000 / 1000
    return round(usd, 6)


def estimate_input_tokens(*texts: str) -> int:
    """Upper bound on input tokens without calling the API.

    English is about 3-4 characters per token on current tokenizers; counting 2 bytes per token plus
    fixed overhead deliberately overestimates, so the reservation errs high.
    """
    total = sum(len(t.encode("utf-8")) for t in texts if t)
    return math.ceil(total / 2) + 64 * len(texts) + 256


def reservation_cost(
    price: Price,
    input_tokens_ub: int,
    max_tokens: int,
    max_tool_uses: int = 0,
    web_search_per_1000: float = 0.0,
) -> float:
    if price.max_input_tokens is not None and input_tokens_ub > price.max_input_tokens:
        raise BudgetRefused(
            f"input upper bound {input_tokens_ub} exceeds the {price.max_input_tokens}-token price band"
        )
    usd = (input_tokens_ub * price.input + max_tokens * price.output) / 1e6
    usd += max_tool_uses * web_search_per_1000 / 1000
    return round(usd, 6)


# ---------- configuration ----------


@dataclass
class BudgetConfig:
    allocation_usd: float | None
    phases: dict[str, dict]
    run_limit_usd: float | None
    calls: dict[str, dict]
    limits: dict = field(default_factory=dict)

    @classmethod
    def load(cls, path: Path = BUDGET_PATH) -> BudgetConfig:
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        return cls(
            allocation_usd=raw.get("allocation_usd"),
            phases=raw.get("phases") or {},
            run_limit_usd=raw.get("run_limit_usd"),
            calls=raw.get("calls") or {},
            limits=raw.get("limits") or {},
        )

    def call(self, stage: str) -> dict:
        if stage not in self.calls:
            raise BudgetRefused(f"no call settings for stage {stage!r} in config/budget.yaml")
        return self.calls[stage]


# ---------- ledger ----------


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


@dataclass
class LedgerState:
    reservations: dict[str, dict] = field(default_factory=dict)

    def _sum(self, key: str, **match) -> float:
        total = 0.0
        for r in self.reservations.values():
            if all(r.get(k) == v for k, v in match.items()):
                if key == "spent" and r["status"] in ("settled", "reconciled"):
                    total += r["actual_usd"]
                elif key == "held" and r["status"] in ("held", "uncertain"):
                    total += r["reserved_usd"]
        return round(total, 6)

    def spent(self, **match) -> float:
        return self._sum("spent", **match)

    def held(self, **match) -> float:
        return self._sum("held", **match)

    def uncertain(self) -> list[dict]:
        return [r for r in self.reservations.values() if r["status"] == "uncertain"]


class Ledger:
    """Append-only JSONL. Replaying it gives the state, so it survives restarts and crashes."""

    _thread_lock = threading.Lock()

    def __init__(self, path: Path = LEDGER_PATH):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.lock_path = self.path.with_suffix(self.path.suffix + ".lock")

    @contextmanager
    def locked(self):
        with self._thread_lock, open(self.lock_path, "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(lock, fcntl.LOCK_UN)

    def entries(self) -> list[dict]:
        if not self.path.exists():
            return []
        out = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                out.append(json.loads(line))
        return out

    def append(self, entry: dict) -> None:
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, sort_keys=True) + "\n")
            f.flush()
            os.fsync(f.fileno())

    def state(self) -> LedgerState:
        st = LedgerState()
        for e in self.entries():
            rid = e["reservation_id"]
            if e["event"] == "reserve":
                st.reservations[rid] = {**e, "status": "held", "actual_usd": 0.0}
                continue
            r = st.reservations.get(rid)
            if r is None:
                continue
            if e["event"] == "settle":
                r.update(status="settled", actual_usd=e["actual_usd"])
            elif e["event"] == "release":
                r.update(status="released", actual_usd=0.0)
            elif e["event"] == "uncertain":
                r.update(status="uncertain")
            elif e["event"] == "reconcile":
                r.update(status="reconciled", actual_usd=e["actual_usd"])
        return st


# ---------- guard ----------


@dataclass
class Reservation:
    reservation_id: str
    run_id: str
    phase: str
    stage: str
    case: str | None
    model: str
    reserved_usd: float


class BudgetGuard:
    def __init__(
        self,
        run_id: str,
        phase: str,
        *,
        config: BudgetConfig | None = None,
        pricing: Pricing | None = None,
        ledger: Ledger | None = None,
    ):
        self.run_id = run_id
        self.phase = phase
        self.config = config or BudgetConfig.load()
        self.pricing = pricing or Pricing.load()
        self.ledger = ledger or Ledger()

    # -- limits --
    def _refusal(self, st: LedgerState, amount: float) -> str | None:
        cfg = self.config
        if cfg.allocation_usd is None:
            return (
                "no allocation set (config/budget.yaml allocation_usd is null). Paid calls stay off "
                "until the project owner confirms the remaining allocation and a cap (docs/BUDGET.md)"
            )
        phase = cfg.phases.get(self.phase)
        if not phase or phase.get("limit_usd") is None:
            return f"no limit set for phase {self.phase!r} in config/budget.yaml"
        if cfg.run_limit_usd is None:
            return "no run_limit_usd set in config/budget.yaml"
        if unresolved := st.uncertain():
            ids = ", ".join(r["reservation_id"] for r in unresolved)
            return (
                f"unresolved uncertain reservation(s) {ids}: check the Console, then "
                "`python scripts/budget.py reconcile` before any new paid call"
            )
        phase_used = st.spent(phase=self.phase) + st.held(phase=self.phase)
        if phase_used + amount > phase["limit_usd"] + 1e-9:
            return (
                f"phase {self.phase!r}: ${phase_used:.4f} used/held + ${amount:.4f} reservation "
                f"> limit ${phase['limit_usd']:.2f}"
            )
        run_used = st.spent(run_id=self.run_id) + st.held(run_id=self.run_id)
        if run_used + amount > cfg.run_limit_usd + 1e-9:
            return (
                f"run {self.run_id}: ${run_used:.4f} used/held + ${amount:.4f} reservation "
                f"> run limit ${cfg.run_limit_usd:.2f}"
            )
        protected = 0.0
        for name, p in cfg.phases.items():
            if name != self.phase and p.get("protected_reserve_usd"):
                left = p["protected_reserve_usd"] - st.spent(phase=name) - st.held(phase=name)
                protected += max(left, 0.0)
        total_used = st.spent() + st.held()
        if total_used + amount + protected > cfg.allocation_usd + 1e-9:
            return (
                f"allocation: ${total_used:.4f} used/held + ${amount:.4f} reservation + "
                f"${protected:.2f} protected for other phases > ${cfg.allocation_usd:.2f}"
            )
        return None

    def reserve(
        self,
        stage: str,
        case: str | None,
        model: str,
        input_tokens_ub: int,
        max_tokens: int,
        max_tool_uses: int = 0,
        attempt: int = 0,
    ) -> Reservation:
        price = self.pricing.price(model)
        amount = reservation_cost(
            price, input_tokens_ub, max_tokens, max_tool_uses, self.pricing.web_search_per_1000
        )
        with self.ledger.locked():
            st = self.ledger.state()
            if reason := self._refusal(st, amount):
                raise BudgetRefused(reason)
            res = Reservation(
                f"r-{uuid.uuid4().hex[:12]}", self.run_id, self.phase, stage, case, model, amount
            )
            self.ledger.append(
                {
                    "event": "reserve",
                    "reservation_id": res.reservation_id,
                    "run_id": self.run_id,
                    "phase": self.phase,
                    "stage": stage,
                    "case": case,
                    "model": model,
                    "reserved_usd": amount,
                    "input_tokens_ub": input_tokens_ub,
                    "max_tokens": max_tokens,
                    "max_tool_uses": max_tool_uses,
                    "attempt": attempt,
                    "pricing_version": self.pricing.version,
                    "at": _now(),
                }
            )
        return res

    def settle(
        self,
        res: Reservation,
        usage: dict,
        *,
        request_id: str | None,
        latency_s: float,
        stop_reason: str | None,
    ) -> float:
        actual = usage_cost(self.pricing.price(res.model), usage, self.pricing.web_search_per_1000)
        with self.ledger.locked():
            self.ledger.append(
                {
                    "event": "settle",
                    "reservation_id": res.reservation_id,
                    "actual_usd": actual,
                    "over_reservation": actual > res.reserved_usd + 1e-9,
                    "usage": usage,
                    "request_id": request_id,
                    "latency_s": round(latency_s, 3),
                    "stop_reason": stop_reason,
                    "pricing_version": self.pricing.version,
                    "at": _now(),
                }
            )
        return actual

    def release(self, res: Reservation, reason: str, error: str | None = None) -> None:
        with self.ledger.locked():
            self.ledger.append(
                {
                    "event": "release",
                    "reservation_id": res.reservation_id,
                    "reason": reason,
                    "error": (error or "")[:500],
                    "at": _now(),
                }
            )

    def mark_uncertain(self, res: Reservation, error: str) -> None:
        with self.ledger.locked():
            self.ledger.append(
                {
                    "event": "uncertain",
                    "reservation_id": res.reservation_id,
                    "error": error[:500],
                    "at": _now(),
                }
            )


def reconcile(
    ledger: Ledger, reservation_id: str, *, actual_usd: float | None, note: str, by: str
) -> None:
    """Resolve an uncertain reservation after checking the provider's usage records.

    actual_usd=None means "confirmed not billed" (released); a number records what was charged.
    """
    with ledger.locked():
        st = ledger.state()
        r = st.reservations.get(reservation_id)
        if r is None or r["status"] != "uncertain":
            raise ValueError(f"{reservation_id} is not an uncertain reservation")
        if actual_usd is None:
            ledger.append(
                {
                    "event": "release",
                    "reservation_id": reservation_id,
                    "reason": f"reconciled as not billed: {note}",
                    "by": by,
                    "at": _now(),
                }
            )
        else:
            ledger.append(
                {
                    "event": "reconcile",
                    "reservation_id": reservation_id,
                    "actual_usd": round(float(actual_usd), 6),
                    "note": note,
                    "by": by,
                    "at": _now(),
                }
            )


def effective_workers(backend: str, workers: int) -> int:
    """Paid API runs are always sequential, so every reservation is checked against settled spend."""
    return 1 if backend == "api" else max(1, workers)
