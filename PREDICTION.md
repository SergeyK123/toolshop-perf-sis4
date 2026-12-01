# Prediction (written BEFORE the first run)

Commit of this file: [[FILL: `git log -1 --format='%h %ci' -- PREDICTION.md` after the commit]]

Do the arithmetic by hand, write every step, commit this file, and only then run
`run_levels.py`. `predict.py` is for checking the arithmetic afterwards, not for producing
the numbers.

## Parameters

| Parameter | Value |
|---|---|
| WORKERS | [[FILL]] |
| FAST_SECONDS (GET /items, GET /items/[id]) | [[FILL]] |
| SLOW_SECONDS (GET /report) | [[FILL]] |
| Mix list : detail : report | 7 : 2 : 1 = 70% : 20% : 10% |
| Think time | between 0.5 and 1.5 s, mean Z = 1.0 s |

## 1. Capacity of the server

Mean service time `S = 0.7 x FAST + 0.2 x FAST + 0.1 x SLOW` = [[FILL, show the steps]]

Capacity `= WORKERS / S` = [[FILL]] req/s

## 2. One virtual user

Cycle `= Z + S` = [[FILL]] s, so one user generates `1 / (Z + S)` = [[FILL]] req/s

## 3. Users at the knee

`N* = capacity x (Z + S)` = [[FILL]] users

```
Server capacity:   [[FILL]] req/s
Per user:          [[FILL]] req/s
Users at the knee: [[FILL]]
```

## 4. What I expect at each level

| Users | Throughput (req/s) | Mean response time (ms) | Reasoning |
|---|---|---|---|
| 40 | [[FILL]] | [[FILL]] | below the knee |
| 100 | [[FILL]] | [[FILL]] | |
| 130 | [[FILL]] | [[FILL]] | |
| 170 | [[FILL]] | [[FILL]] | |
| 250 | [[FILL]] | [[FILL]] | |

## 5. What I expect from the percentiles

Little's Law gives means, not percentiles. In words: [[FILL: which operation will have the
highest p95 at low load and why; what will p95 of GET /items do near the knee]]

## 6. What I expect to come out lower or worse than the theory, and why

[[FILL: at least two reasons, for example HTTP overhead, thread scheduling, timer accuracy of
sleep, the load generator on the same machine]]
