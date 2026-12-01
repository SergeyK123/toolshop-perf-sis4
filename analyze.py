"""
analyze.py - turns results/users_*_stats.csv into the tables of the report.

Rules this script follows (and you must follow when you write about the numbers):
  * percentiles are read per level and per operation, NEVER averaged across rows or runs;
  * the Aggregated row mixes fast and slow operations: its percentiles describe the
    mix, not any single operation. Judge requirements on the operation they name;
  * throughput is what the server completed (Requests/s), not the load you offered.
"""
import csv
import glob
import pathlib
import re

rows = {}
for f in sorted(glob.glob("results/users_*_stats.csv")):
    users = int(re.search(r"users_(\d+)_stats", f).group(1))
    with open(f, newline="") as fh:
        rows[users] = {r["Name"]: r for r in csv.DictReader(fh)}

out = []


def table(title, name):
    out.append(f"### {title}\n")
    out.append("| Users | Requests | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Mean (ms) | Error rate |")
    out.append("|---|---|---|---|---|---|---|---|")
    for users in sorted(rows):
        r = rows[users].get(name)
        if not r:
            continue
        n, fail = int(r["Request Count"]), int(r["Failure Count"])
        err = f"{100 * fail / n:.2f}%" if n else "n/a"
        out.append(f"| {users} | {n} | {float(r['Requests/s']):.1f} | {r['50%']} | {r['95%']} | "
                   f"{r['99%']} | {float(r['Average Response Time']):.0f} | {err} |")
    out.append("")


table("All operations together (Aggregated)", "Aggregated")
names = sorted({n for r in rows.values() for n in r if n != "Aggregated"})
for name in names:
    table(name, name)

text = "\n".join(out)
pathlib.Path("results/summary.md").write_text(text)
print(text)
