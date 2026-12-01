# SIS 4 report: simple performance test

Author: SergeyK123 · Repository: https://github.com/SergeyK123/toolshop-perf-sis4 · Run date: 2026-12-01

> Rule of the course: the target and the load generator ran on my own machine, on
> `127.0.0.1`. No public site and no system of another owner was tested.

## 1. The target

`target.py`, based on the course server. My changes:

| Change | Course version | Mine | Why |
|---|---|---|---|
| Workers | 5 | 4 | with 4 workers and shorter work the predicted knee (about 109 users) is a load that one laptop can generate and serve at the same time |
| Operations | one, 50 ms | `GET /items` and `GET /items/[id]` at 20 ms, `GET /report` at 200 ms | a deliberately slow operation, to see what it does to the fast ones |
| Listen backlog | 5 | 128 | a burst of new connections at the start must not be an artefact of the test |

The values are set in `params.env`. The target keeps no data (it sleeps for the time of the
operation), so the data volume is zero.

## 2. Workload model

| Operation | Share | Source of the mix |
|---|---|---|
| `GET /items` | 70% | assumed |
| `GET /items/[id]` | 20% | assumed |
| `GET /report` | 10% | assumed |

Think time: uniform between 0.5 and 1.5 s (mean 1.0 s). The mix is assumed, because a practice
server has no analytics: I took the common shape of a shop (most requests browse a list, some
open an item, few ask for a slow report). The measured mix matches the model: at 140 users
`/items` was 70.5%, `/items/[id]` 19.6% and `/report` 9.9% of the requests.

## 3. Performance requirement

1. With **80 concurrent users** on **`GET /items`** (70/20/10 mix): p95 under **150 ms**, p99
   under **300 ms**, error rate under **1%**, sustained for **at least 80 s of steady state**
   (86 s measured: 6431 requests / 74.6 req/s), on **my MacBook Air, Apple M1**
   (`results/conditions.txt`) with **no data** (the target keeps none).
2. With **80 concurrent users** on **`GET /report`**: p95 under **500 ms**, p99 under
   **800 ms**, error rate under **1%**, sustained for **at least 80 s**, same machine, no data.

Why these thresholds: there is no real SLA, they are my assumptions. 150 ms is about 7 times
the 20 ms of work of `/items`, which leaves room for waiting for a free worker at a predicted
server load of 73%. 500 ms for `/report` is 2.5 times its 200 ms of work. A system that fails
a requirement like this is a finding, not a mistake in the report.

The requirement names one operation on purpose. The aggregated row mixes fast and slow
operations, and 10% of all requests are the slow report, so the aggregated p95 follows the
report and says little about `/items`.

## 4. Load test

* Tool: Locust 2.47.0, headless, started by `run_levels.py`; Python 3.13.7.
* Levels: 40, 80, 110, 140 and 200 users; 20 users start per second; 90 s per level; the
  statistics are reset when all users have started, so the tables are the steady state
  (about 88 s at 40 users down to 80 s at 200 users).
* One fresh target process per level; Locust and the target on the same machine.
* Conditions: MacBook Air, Apple M1 (8 logical CPUs), macOS 15.5; nothing else running
  (browser, video calls and the GitHub runner closed); plugged in; VPN off. Full record:
  `results/conditions.txt`. Raw data: `results/`.

## 5. Results

Copied from `results/summary.md`, produced by `analyze.py`. Percentiles are per level and per
operation, never averaged. Locust rounds response times (to 10 ms from 100 ms, to 100 ms from
1000 ms), so values such as 1100 or 210 are rounded.

**GET /items** (the operation of requirement 1)

| Load level (users) | Requests | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Error rate |
|---|---|---|---|---|---|---|
| 40 | 2317 | 26.3 | 27 | 42 | 91 | 0.00% |
| 80 | 4499 | 52.2 | 31 | 140 | 230 | 0.00% |
| 110 | 5325 | 63.2 | 160 | 380 | 550 | 0.00% |
| 140 | 5636 | 67.7 | 440 | 680 | 850 | 0.00% |
| 200 | 5274 | 65.8 | 1100 | 1400 | 1600 | 0.00% |

**GET /report** (the operation of requirement 2)

| Load level (users) | Requests | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Error rate |
|---|---|---|---|---|---|---|
| 40 | 363 | 4.1 | 210 | 220 | 280 | 0.00% |
| 80 | 633 | 7.3 | 210 | 330 | 390 | 0.00% |
| 110 | 807 | 9.6 | 340 | 550 | 740 | 0.00% |
| 140 | 795 | 9.6 | 620 | 850 | 1000 | 0.00% |
| 200 | 787 | 9.8 | 1300 | 1600 | 1700 | 0.00% |

**All operations together** (used for the knee)

| Load level (users) | Requests | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Mean (ms) | Error rate |
|---|---|---|---|---|---|---|---|
| 40 | 3358 | 38.1 | 28 | 210 | 210 | 49 | 0.00% |
| 80 | 6431 | 74.6 | 34 | 220 | 300 | 70 | 0.00% |
| 110 | 7708 | 91.5 | 180 | 430 | 590 | 197 | 0.00% |
| 140 | 7999 | 96.1 | 450 | 720 | 880 | 458 | 0.00% |
| 200 | 7538 | 94.1 | 1100 | 1500 | 1600 | 1129 | 0.00% |

(`GET /items/[id]` behaves like `GET /items`; its table is in `results/summary.md`.)

**Requirements checked against the tables** (80 users)

| Requirement | Measured | Limit | Result |
|---|---|---|---|
| `GET /items` p95 | 140 ms | 150 ms | met, with a margin of only 7% |
| `GET /items` p99 | 230 ms | 300 ms | met |
| `GET /items` error rate | 0.00% | 1% | met |
| `GET /report` p95 | 330 ms | 500 ms | met |
| `GET /report` p99 | 390 ms | 800 ms | met |
| `GET /report` error rate | 0.00% | 1% | met |

At 110 users the `/items` requirement would be violated: p95 380 ms against 150 ms and p99
550 ms against 300 ms. The requirement holds at 80 users and is already lost at 110.

How I read the numbers:

* Throughput is what the server completed. The nominal demand is users times the per-user
  rate (0.963 req/s per user from the prediction): at 200 users that is 192.6 req/s, the
  server completed 94.1 req/s. The difference is the users who are waiting in the queue
  instead of sending the next request.
* The aggregated p95 is not the p95 of `GET /items`. At 40 users the aggregated p95 is 210 ms,
  the p95 of `/items` is 42 ms and the p95 of `/report` is 220 ms: the slowest 10% of the
  requests are the report, so the aggregated p95 sits inside that group.
* Sample sizes: `/report` has 363 to 807 requests per level, so its p99 rests on the slowest
  4 to 8 requests, and its p95 on 18 to 40. `/items` has 2317 to 5636 requests. The p99 of
  `/report` is therefore the least reliable number in the tables, and the request counts
  differ between levels, so I compare levels by trend, not by single digits.

## 6. Prediction and the gap

The prediction is in `PREDICTION.md`, committed before the run ([[503230b 2026-12-01 13:27:41: hash and date from
`git log --format='%h %ci' -- PREDICTION.md`; it must be earlier than 2026-12-01 13:40]]).
It was not changed after the run.

| Quantity | Predicted | Measured | Difference |
|---|---|---|---|
| Server capacity (req/s) | 105.3 (I expected 95 to 100 after the overheads) | 96.1 (highest throughput, at 140 users) | -8.7% against the formula; inside my own 95 to 100 range |
| Users at the knee | 109 | about 100 (see below); the plateau is reached between 110 and 140 | about -7% |
| Throughput at 80 users (req/s) | 77.1 | 74.6 | -3.2% |
| Throughput at 110 users (req/s) | about 105 | 91.5 | -13% |
| Mean response time at 80 users (ms) | 38 to 60 | 70 | above my range |
| Mean response time at 140 users (ms) | 330 | 458 | +39% |
| Mean response time at 200 users (ms) | 900 | 1129 | +25% |

**The knee from the data.** Throughput: 74.6 (80 users), 91.5 (110), 96.1 (140), 94.1 (200).
From 110 to 140 users (+27%) the throughput rose by 5%, and from 140 to 200 it did not rise.
The curve bends smoothly: at 110 users the server already completed 14% less than the
nominal demand (91.5 against 105.9 req/s). An estimate from the two asymptotes, using Little's
Law with the measured maximum and the response time at low load, gives
`96.1 x (1.0 + 0.049) = 101` users. I report the knee as **about 100 users**, with the
plateau fully visible from 140 users.

**How close it was.** The capacity was inside the range I wrote down (95 to 100 req/s), and
the direction of every error was the one predicted: capacity and knee below the formula.
The prediction was wrong in one respect: I underestimated how early the waiting starts. At
80 users I expected 38 to 60 ms of mean response time and measured 70 ms; I expected the p95
of `/items` at 40 users "a little above 20 ms" and measured 42 ms; at 110 users I expected
105 req/s and measured 91.5.

**What accounts for the difference.**

1. *A fixed cost per request that the model leaves out.* At 40 users, where there is almost
   no waiting, `/items` had a mean of 29 ms (20 ms of work) and `/report` 209 ms (200 ms of
   work): about 9 ms extra in both cases. The same absolute extra on a 20 ms and a 200 ms
   operation points to a per-request cost (HTTP handling, JSON, thread scheduling, the
   accuracy of `time.sleep`, Locust measuring on the same CPU), not to a percentage error of
   the work time. The measured mean service time at low load is about 47 ms
   (0.7 x 29 + 0.2 x 30 + 0.1 x 209), not 38 ms.
2. *The capacity.* If all 4 workers are busy at saturation, the mean time a worker is held is
   `4 / 96.1 = 41.6 ms`, against 38 ms in the model: 3.6 ms more, which is the 8.7% gap in
   capacity. So only part of the 9 ms per-request cost occupies a worker; the rest is outside
   the section that limits the throughput. I have not profiled the target, so I cannot say
   how the 3.6 ms splits between the `time.sleep` overshoot and the Python code around it.
3. *Unequal service times.* 10% of the requests hold a worker for 200 ms, ten times longer
   than the others. Requests then wait for a free worker even at 73% average utilisation,
   which the formula ignores. This explains why `/items` already has p95 140 ms and p99 230
   ms at 80 users, 7 and 11 times its work time. Above the knee every operation pays for the
   same queue: at 140 users the p50 of `/items` is 440 ms and the p50 of `/report` is 620
   ms, and the difference of 180 ms is the difference of the work (200 - 20 ms).
4. *Shared CPU.* Locust and the target run on one machine. I did not test this: a run with the
   load generator on another machine would show how much of the gap it explains.

**The closed model.** The number of users is fixed, so the response time above the knee does
not grow without limit; it follows `R = N / X - Z` with the measured throughput X and Z = 1.0 s:

| Users | N / X - Z (ms) | Measured mean (ms) |
|---|---|---|
| 40 | 50 | 49 |
| 80 | 72 | 70 |
| 110 | 202 | 197 |
| 140 | 457 | 458 |
| 200 | 1125 | 1129 |

The formula fits within 2% at every level. This mostly confirms that the test behaves as a
closed model with a think time of 1.0 s (it is Little's Law applied to the measured numbers,
not independent evidence about the server). It also shows why the prediction of the mean
response time was so far off above the knee: with the predicted capacity 105.3 the formula
gives 330 ms at 140 users and 900 ms at 200, but a capacity error of 9% shifts `N / X` by
about 9% of 1.46 s at 140 users (130 ms) and of 2.1 s at 200 users (200 ms). A small error
in the capacity becomes a large error in the response time near and above the knee.

## 7. Conclusion

* Where the knee is: about 100 users and about 96 req/s. At 80 users the throughput is 74.6
  req/s (3% below the nominal demand), at 110 users 91.5 req/s (14% below), at 140 users 96.1
  req/s, at 200 users 94.1 req/s. The `/items` requirement holds at 80 users and is violated
  at 110.
* What I would investigate next if this were a real system:
  1. the slow operation: profile `/report`, or give it its own pool of workers so that it
     cannot hold the workers of the fast pages (above the knee every operation pays for the
     queue, including `/items`);
  2. move the load generator to a second machine to separate its CPU use from the target's;
  3. repeat each level several times and report every run, to see the spread (the drop from
     96.1 to 94.1 req/s between 140 and 200 users may be noise);
  4. add a test with a fixed arrival rate (open model), where the queue can grow without limit.

## Limits of this test

* Load generator and target share one machine and one CPU budget.
* One run per level, 90 s per level; I cannot say how large the run-to-run spread is.
* The p99 of `GET /report` rests on 4 to 8 requests per level.
* The mix and the think time are assumptions, the target is an artificial server that sleeps,
  and its results say nothing about a real application.