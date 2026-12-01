# Prediction (written BEFORE the first run)

Commit of this file: [[503230b 2026-12-01 13:27:41: hash and date from `git log -1 --format='%h %ci' -- PREDICTION.md`]]

The arithmetic and the wording of this file were drafted with an AI assistant (see
AI_APPENDIX.md). I checked every line by hand with a calculator before committing it.
The prediction is not changed after the run; where it was wrong, REPORT.md section 6
explains why.

## Parameters

| Parameter | Value |
|---|---|
| WORKERS | 4 |
| FAST_SECONDS (GET /items, GET /items/[id]) | 0.02 s |
| SLOW_SECONDS (GET /report) | 0.20 s |
| Mix list : detail : report | 7 : 2 : 1 = 70% : 20% : 10% |
| Think time | uniform between 0.5 and 1.5 s, mean Z = 1.0 s |
| Load levels | 40, 80, 110, 140, 200 users |

## 1. Capacity of the server

Mean service time:

```
S = 0.7 x 0.02 + 0.2 x 0.02 + 0.1 x 0.20
  = 0.014 + 0.004 + 0.020
  = 0.038 s  (38 ms)
```

Capacity: the server works on 4 requests at a time, each takes 0.038 s on average.

```
capacity = WORKERS / S = 4 / 0.038 = 105.3 requests per second
```

## 2. One virtual user

One cycle is the think time plus the response time (about S at low load):

```
cycle    = Z + S = 1.0 + 0.038 = 1.038 s
per user = 1 / 1.038 = 0.963 requests per second
```

## 3. Users at the knee

Little's Law, L = lambda x W: the users who are "in the system" (thinking or waiting)
equal throughput times cycle time. At full capacity:

```
N* = capacity x (Z + S) = 105.3 x 1.038 = 109.3  ->  about 109 users
```

```
Server capacity:   105 req/s
Per user:          0.96 req/s
Users at the knee: 109
```

## 4. What I expect at each level

Below the knee: throughput = N x 0.963, response time about S.
Above the knee: throughput = capacity, response time = N / capacity - Z.

| Users | Throughput (req/s) | Mean response time (ms) | Server busy | Reasoning |
|---|---|---|---|---|
| 40 | 38.5 | about 38 | 37% | far below the knee, almost no waiting |
| 80 | 77.1 | 38 to 60 | 73% | below the knee; some waiting already, because all 4 workers are sometimes busy (the formula gives only the lower bound of 38 ms) |
| 110 | about 105 | 45 by the formula, I expect more | 100% | at the knee, the real curve bends smoothly, so the formula is optimistic here |
| 140 | 105.3 | 330 = 140 / 105.3 - 1.0 | 100% | above the knee, throughput is flat, the users wait in the queue |
| 200 | 105.3 | 900 = 200 / 105.3 - 1.0 | 100% | the waiting added to every request is about 900 - 38 = 862 ms |

## 5. What I expect from the percentiles

Little's Law gives means only, so this section is reasoning, not calculation.

* `GET /report` takes 200 ms of work, so its median and its p95 will be above 200 ms at every
  level, even at 40 users. `GET /items` and `GET /items/[id]` take 20 ms of work, so at 40
  users I expect their p95 to be only a little above 20 ms.
* 10% of all requests are `/report`. Therefore the p95 of the **aggregated** row lies inside
  the slow group: it will be close to the latency of `/report` (above 200 ms) and not close to
  the latency of `/items`. The aggregated median will be near the fast operations.
* The three operations share one queue for the 4 workers. Near and above the knee every
  operation gets the same extra waiting time, so p95 of `/items` rises sharply and p99 moves
  away from the median.
* Above the knee the users are fixed in number, so the response time does not grow without
  limit: it settles at about N / capacity - Z and rises further with every extra user.

## 6. What I expect to come out worse than the theory, and why

I expect the measured capacity to be about 5 to 10% below 105 req/s (around 95 to 100 req/s)
and the measured knee to be a little below 109 users, for these reasons:

1. `time.sleep(0.02)` sleeps a little longer than 20 ms (timer accuracy and scheduling), so
   the real service time is longer than the model's.
2. Every request costs CPU outside the sleep: HTTP parsing, JSON, a thread per connection,
   the interpreter lock of Python.
3. Locust and the target run on the same machine and share its CPU.
4. Service times are not equal (20 ms and 200 ms), so waiting starts before the knee; the
   formula ignores this.