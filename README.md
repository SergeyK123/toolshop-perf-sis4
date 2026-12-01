# SIS 4: simple performance test

A small performance test of a target I own, run with Locust. Course: Software Testing and
Debugging, Week 12 brief (SIS 4).

> **Safety.** The target listens on `127.0.0.1` only, and the load is generated on the same
> machine. Never point this load test at a system you do not own or have written
> permission to test.

## Files

| File | What it is |
|---|---|
| `target.py` | the target: course server with my changes (8 workers, three operations, one deliberately slow) |
| `workload.py` | the workload model: mix 7 : 2 : 1 and think time 0.5 to 1.5 s, in one place |
| `locustfile.py` | the virtual user (Locust) |
| `predict.py` | Little's Law calculator, used only to check my hand calculation |
| `PREDICTION.md` | my prediction, committed BEFORE the first run |
| `run_levels.py` | repeatable run: one fresh target per load level, CSV and logs, conditions |
| `analyze.py` | builds the result tables from the CSV files (percentiles per level and operation) |
| `results/` | raw output of my run: `users_NNN_stats.csv`, `..._stats_history.csv`, `.log`, `conditions.txt`, `summary.md` |
| `REPORT.md` | requirement, results, prediction gap, conclusion |
| `AI_APPENDIX.md` | AI disclosure (prompts, raw output, what I changed and why) |

## Reproduce

Python 3.10 or newer.

```bash
git clone <repository-url> && cd <repository>
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python3 predict.py 40 100 130 170 250      # arithmetic check of PREDICTION.md
python3 run_levels.py                      # 5 levels x 90 s, about 9 minutes
python3 analyze.py                         # tables, also written to results/summary.md
```

Own parameters (the same values must be used for `predict.py` and `run_levels.py`):

```bash
WORKERS=8 FAST_SECONDS=0.04 SLOW_SECONDS=0.30 python3 run_levels.py --levels 40 100 130 170 250 --run-time 90
```

Interactive version with the Locust web UI (two terminals):

```bash
python3 target.py
locust -f locustfile.py --host http://127.0.0.1:8000     # then http://localhost:8089
```

## Conditions of my run

The full record is `results/conditions.txt` (machine, OS, Python and Locust versions,
parameters, levels, durations, what else was running). Short version: [[FILL]].

## How the run works

* One fresh target process for each level; 2 s pause between levels.
* Users start at 20 per second; `--reset-stats` clears the statistics when all users have
  started, so the numbers describe the steady state and not the ramp-up.
* The load generator and the target share the machine, which lowers the measured capacity.
* A request counts as good only if the status is 200 and the body says `"ok": true`.
