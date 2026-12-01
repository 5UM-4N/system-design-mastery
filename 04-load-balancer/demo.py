"""Demo: three load-balancing questions, answered by running them.

SIMULATION: backends are objects in memory and time is a tick counter we advance ourselves.
"Slow" and "dead" servers are simulated by how long a request takes and whether it succeeds.
Output is the same on every run.
"""

from __future__ import annotations

import heapq
from itertools import groupby

from load_balancer import (Backend, LeastConnections, LoadBalancer, RoundRobin,
                           SmoothWeightedRoundRobin)


def part_weighted() -> None:
    lb = LoadBalancer([Backend("a", weight=5), Backend("b"), Backend("c")],
                      SmoothWeightedRoundRobin())
    picks = [lb.acquire().name for _ in range(70)]
    longest = max(len(list(run)) for _, run in groupby(picks))
    print("[1/3] Weights a=5, b=1, c=1 with smooth weighted round robin")
    print(f"      first 7 picks: {' '.join(picks[:7])}")
    print(f"      after 70 picks: a={picks.count('a')} b={picks.count('b')} "
          f"c={picks.count('c')}; longest run of one server: {longest}")
    print()


SLOW_TICKS = 150
SERVICE_TICKS = {"a": 2, "b": 2, "c": 10}


def run_slow_server(strategy_name: str) -> tuple[float, int, float]:
    """3 requests per tick. a and b take 2 ticks per request; c takes 10."""
    service_ticks = SERVICE_TICKS
    strategy = RoundRobin() if strategy_name == "round robin" else LeastConnections()
    lb = LoadBalancer([Backend("a"), Backend("b"), Backend("c")], strategy)
    in_flight: list[tuple[int, int, Backend]] = []  # (finish tick, request id, backend)
    sent_to_c, peak_c, total_ticks, request_id = 0, 0, 0, 0
    for tick in range(SLOW_TICKS):
        while in_flight and in_flight[0][0] <= tick:
            lb.release(heapq.heappop(in_flight)[2])
        for _ in range(3):
            backend = lb.acquire()
            duration = service_ticks[backend.name]
            heapq.heappush(in_flight, (tick + duration, request_id, backend))
            request_id += 1
            total_ticks += duration
            sent_to_c += backend.name == "c"
        peak_c = max(peak_c, lb.backends[2].active)
    return sent_to_c / request_id, peak_c, total_ticks / request_id


def part_slow_server() -> dict[str, float]:
    slower = SERVICE_TICKS["c"] // SERVICE_TICKS["a"]
    print(f"[2/3] Server c is {slower}x slower than a and b. {SLOW_TICKS * 3} requests:")
    print(f"      {'strategy':<20}{'sent to c':>10}{'peak in flight on c':>21}"
          f"{'avg time':>10}")
    averages = {}
    for name in ("round robin", "least connections"):
        share, peak, average = run_slow_server(name)
        averages[name] = average
        print(f"      {name:<20}{share:>10.0%}{peak:>21}{average:>8.2f} t")
    print()
    return averages


def part_failure() -> tuple[int, int, int]:
    """c dies at tick 4 and comes back at tick 12. Health checks run every 2 ticks."""
    backends = [Backend("a"), Backend("b"), Backend("c")]
    lb = LoadBalancer(backends, RoundRobin(), unhealthy_after=2, healthy_after=2)
    rows = {backend.name: "" for backend in backends}
    failed, marked_down, marked_up = 0, -1, -1
    for tick in range(20):
        c_alive = not 4 <= tick < 12
        if tick % 2 == 0:
            for backend in backends:
                was_healthy = backend.healthy
                lb.report_health_check(backend, passed=backend.name != "c" or c_alive)
                if backend.name == "c" and was_healthy != backend.healthy:
                    marked_down, marked_up = ((tick, marked_up) if not backend.healthy
                                              else (marked_down, tick))
        served = {backend.name: 0 for backend in backends}
        lost = {backend.name: 0 for backend in backends}
        for _ in range(3):
            backend = lb.acquire()
            if backend.name == "c" and not c_alive:
                lost["c"] += 1
            else:
                served[backend.name] += 1
            lb.release(backend)
        failed += lost["c"]
        for name in rows:
            rows[name] += "x" if lost[name] else (str(served[name]) if served[name] else ".")
    print("[3/3] 3 requests per tick. c dies at tick 4, recovers at tick 12.")
    print("      Health checks every 2 ticks; 2 failures to mark down, 2 passes to mark up.")
    print(f"      {'tick':<6}{''.join(str(t % 10) for t in range(20))}")
    for name, row in rows.items():
        print(f"      {name:<6}{row}")
    print("      (digit = requests served, x = sent to a dead server, . = none)")
    print()
    return failed, marked_down, marked_up


def main() -> None:
    print("SIMULATION: 3 backends behind one load balancer, time in ticks")
    print()
    part_weighted()
    averages = part_slow_server()
    failed, down, up = part_failure()
    print(f"RESULT: least connections cut average request time from "
          f"{averages['round robin']:.2f} to {averages['least connections']:.2f} ticks,")
    print("        by sending less work to the slow server.")
    print(f"        c died at tick 4 but was marked down at tick {down}: "
          f"{failed} requests hit it in between.")
    print(f"        It recovered at tick 12 and got traffic again from tick {up}.")


if __name__ == "__main__":
    main()
