"""
predict.py - Little's Law calculator for the practice target.

Do the calculation BY HAND in PREDICTION.md first, commit it, and only then use this
script to check your arithmetic. Reading the numbers off a script is not a prediction.

    L = lambda * W        concurrency = throughput * response time

Closed model (N users, each one thinks Z seconds, then waits for the answer):
    per-user rate     = 1 / (Z + S)                    (S = response time at low load)
    capacity          = WORKERS / S_avg                (requests per second)
    users at the knee = capacity * (Z + S_avg)
    below the knee    : X(N) = N / (Z + S)     , R = S
    above the knee    : X(N) = capacity        , R = N / capacity - Z
Only means can be predicted like this. Percentiles (p95, p99) cannot.
"""
import os
import sys

from workload import THINK_MAX, THINK_MIN, WEIGHTS

WORKERS = int(os.getenv("WORKERS", "8"))
FAST = float(os.getenv("FAST_SECONDS", "0.04"))
SLOW = float(os.getenv("SLOW_SECONDS", "0.30"))

COST = {"list": FAST, "detail": FAST, "report": SLOW}
total_w = sum(WEIGHTS.values())
share = {k: v / total_w for k, v in WEIGHTS.items()}

Z = (THINK_MIN + THINK_MAX) / 2
S = sum(share[k] * COST[k] for k in COST)
capacity = WORKERS / S
per_user = 1 / (Z + S)
knee = capacity * (Z + S)

print("Workload mix       :", {k: f"{v:.0%}" for k, v in share.items()})
print(f"Mean think time Z  : {Z:.3f} s")
print(f"Mean service time S: {S * 1000:.1f} ms  (sum of share x cost)")
print(f"Capacity           : {WORKERS} / {S:.4f} = {capacity:.1f} req/s")
print(f"Per user           : 1 / ({Z:.3f} + {S:.4f}) = {per_user:.3f} req/s")
print(f"Users at the knee  : {capacity:.1f} x ({Z:.3f} + {S:.4f}) = {knee:.0f}")

levels = [int(x) for x in sys.argv[1:]]
if levels:
    print("\nusers | predicted req/s | predicted mean response time")
    for n in levels:
        x = min(n * per_user, capacity)
        r = S if n <= knee else n / capacity - Z
        print(f"{n:5d} | {x:15.1f} | {r * 1000:8.0f} ms")
