# SIS 4: simple performance test

A small performance test of a target I own, run with Locust. Course: Software Testing and
Debugging, Week 12 brief (SIS 4). Report: [REPORT.md](REPORT.md).
Repository: https://github.com/SergeyK123/toolshop-perf-sis4

> **Safety.** The target listens on `127.0.0.1` only, and the load is generated on the same
> machine. Never point this load test at a system you do not own or have written
> permission to test.

## Files

| File | What it is |
|---|---|
| `target.py` | the target: course server with my changes (4 workers, three operations, one deliberately slow) |
| `workload.py` | the workload model: mix 7 : 2 : 1 and think time 0.5 to 1.5 s, in one place |
| `locustfile.py` | the virtual user (Locust) |
| `params.env` | the parameters of the target used in my run |
| `predict.py` | Little's Law calculator, used only to check my hand calculation |
| `PREDICTION.md` | my prediction, committed BEFORE the first run |
| `run_levels.py` | repeatable run: one fresh target per load level, CSV and logs, conditions |
| `analyze.py` | builds the result tables from the CSV files (percentiles per level and operation) |
| `results/` | raw output of my run: `users_NNN_stats.csv`, `..._stats_history.csv`, `.log`, `conditions.txt`, `summary.md` |
| `REPORT.md` | requirement, results, prediction gap, conclusion |
| `AI_APPENDIX.md` | AI disclosure (prompts, raw output, what I changed and why) |

## Reproduce

Python 3.10 or newer (I used 3.13.7 on macOS). The commands call the interpreter of the
virtual environment by its path, so they do not depend on `activate`.

```bash
git clone https://github.com/SergeyK123/toolshop-perf-sis4.git
cd toolshop-perf-sis4
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt

source params.env
.venv/bin/python predict.py 40 80 110 140 200
caffeinate -i .venv/bin/python run_levels.py --levels 40 80 110 140 200 --run-time 90
.venv/bin/python analyze.py
```

`params.env` sets `WORKERS=4`, `FAST_SECONDS=0.02`, `SLOW_SECONDS=0.20`; the same values
must be used for `predict.py` and `run_levels.py`. On Linux omit `caffeinate -i`. The run
takes about 9 minutes (5 levels of 90 s). Before it, check that port 8000 is free
(`lsof -i :8000` prints nothing) and that nothing else loads the CPU.

Interactive version with the Locust web UI (two terminals, `source params.env` in both):

```bash
.venv/bin/python target.py
.venv/bin/python -m locust -f locustfile.py --host http://127.0.0.1:8000    # http://localhost:8089
```

## Conditions of my run

The full record is `results/conditions.txt`. Short version:

* Date: 2026-12-01, started 13:40 (UTC+5)
* MacBook Air, Apple M1 (8 logical CPUs), macOS 15.5 (arm64)
* Python 3.13.7, Locust 2.47.0
* Target: 4 workers, 20 ms for `/items` and `/items/[id]`, 200 ms for `/report`, no data
* Load: 20 users start per second; 40, 80, 110, 140 and 200 users; 90 s per level
* Load generator and target on the same machine
* During the run: nothing else; browser, video calls and the GitHub runner closed; plugged
  in; VPN off

## How the run works

* One fresh target process for each level; 2 s pause between levels.
* `--reset-stats` clears the statistics when all users have started, so the numbers describe
  the steady state and not the ramp-up.
* The load generator and the target share the machine, which lowers the measured capacity.
* A request counts as good only if the status is 200 and the body says `"ok": true`.
* The tables report percentiles per level and per operation. Percentiles are never averaged
  across levels or runs.