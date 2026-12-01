"""Demo: a dependency goes down for 10 seconds. What do callers experience?

SIMULATION: no network. A request every 0.1 s for 30 s, and a pretend dependency that answers
in 0.05 s when healthy and times out after 2 s when down (t=5 to t=15). Calls overlap, as they
do in real servers: results arrive when their latency says so. Output is the same on every run.
"""

from __future__ import annotations

import heapq

from circuit_breaker import CircuitBreaker, CircuitOpenError, Permit, State

REQUESTS = 300
INTERVAL = 0.1
DOWN_FROM, DOWN_UNTIL = 5.0, 15.0
HEALTHY_SECONDS, TIMEOUT_SECONDS = 0.05, 2.0


class SimulatedClock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


Transition = tuple[float, State, State, str]


def run(use_breaker: bool) -> tuple[dict[str, float], list[Transition]]:
    clock = SimulatedClock()
    breaker = CircuitBreaker(window_size=10, minimum_calls=5, failure_rate_threshold=0.5,
                             open_seconds=3.0, half_open_trials=2, clock=clock)
    # Events: (time, order, kind, failed, permit). kind is "request" or "result".
    events: list[tuple[float, int, str, bool, Permit | None]] = []
    for n in range(REQUESTS):
        heapq.heappush(events, (round(n * INTERVAL, 3), n, "request", False, None))
    order = REQUESTS
    stats = {"timeouts": 0, "waiting": 0.0, "fast": 0, "ok": 0, "in_flight_at_trip": -1}
    in_flight = 0
    while events:
        clock.now, _, kind, failed, permit = heapq.heappop(events)
        if kind == "result":
            in_flight -= 1
            if use_breaker:
                was_closed = breaker.state is State.CLOSED
                breaker.release(permit, failed)
                if was_closed and breaker.state is State.OPEN and stats["in_flight_at_trip"] < 0:
                    stats["in_flight_at_trip"] = in_flight
            continue
        try:
            permit = breaker.acquire() if use_breaker else None
        except CircuitOpenError:
            stats["fast"] += 1  # failed in 0 s; the caller can show a fallback right away
            continue
        down = DOWN_FROM <= clock.now < DOWN_UNTIL
        latency = TIMEOUT_SECONDS if down else HEALTHY_SECONDS
        stats["timeouts" if down else "ok"] += 1
        stats["waiting"] += latency
        in_flight += 1
        heapq.heappush(events, (round(clock.now + latency, 3), order, "result", down, permit))
        order += 1
    return stats, breaker.transitions


def main() -> None:
    print(f"SIMULATION: {REQUESTS} requests, one every {INTERVAL} s; the dependency is down "
          f"from t={DOWN_FROM:g} to t={DOWN_UNTIL:g}")
    print()
    without, _ = run(use_breaker=False)
    with_breaker, transitions = run(use_breaker=True)
    print("[1/2] Breaker state changes (trip at >=50% failures over the last 10 calls,")
    print("      stay open 3 s, then allow 2 trial calls)")
    for at, old, new, reason in transitions:
        print(f"      t={at:>5.2f}  {old.value:>9} -> {new.value:<9}  {reason}")
    print(f"      When it first tripped, {with_breaker['in_flight_at_trip']} requests were "
          "already in flight to the dead service.")
    print()
    print("[2/2] What callers experienced")
    print(f"      {'':<34}{'no breaker':>11}{'breaker':>10}")
    rows = [("requests that waited for a timeout", "timeouts", "{:>11,}", "{:>10,}"),
            ("seconds spent waiting in total", "waiting", "{:>11,.1f}", "{:>10,.1f}"),
            ("failed fast, in 0 s", "fast", "{:>11,}", "{:>10,}"),
            ("succeeded", "ok", "{:>11,}", "{:>10,}")]
    for label, key, left, right in rows:
        print(f"      {label:<34}{left.format(without[key])}{right.format(with_breaker[key])}")
    lost = without["ok"] - with_breaker["ok"]
    recovered_at = transitions[-1][0]
    print(f"      The cost: {lost} requests that would have succeeded were refused between "
          f"t={DOWN_UNTIL:g}")
    print(f"      (dependency back) and t={recovered_at:.2f} (breaker closed).")
    print()
    saved = without["waiting"] - with_breaker["waiting"]
    print(f"RESULT: the breaker turned {without['timeouts'] - with_breaker['timeouts']:,} slow "
          f"timeouts into instant failures, saving {saved:,.1f} s of waiting,")
    print(f"        and sent {with_breaker['timeouts']} requests (not {without['timeouts']}) "
          "to a service that was down.")


if __name__ == "__main__":
    main()
