"""
run_levels.py - repeatable run: starts the target, runs Locust headless at several
load levels (one fresh target per level), writes CSV + logs + the conditions.

    python3 run_levels.py                       # default levels
    python3 run_levels.py --levels 40 100 130 170 250 --run-time 90

Everything runs on 127.0.0.1. Do not change HOST to another machine.
"""
import argparse
import datetime
import os
import pathlib
import platform
import subprocess
import sys
import time
import urllib.request

HOST = "http://127.0.0.1:8000"
OUT = pathlib.Path("results")


def sh(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        return "n/a"


def conditions(args):
    lines = [
        f"date (local)      : {datetime.datetime.now().astimezone().isoformat(timespec='seconds')}",
        f"os                : {platform.platform()}",
        f"machine           : {platform.machine()}",
        f"cpu               : {sh(['sysctl', '-n', 'machdep.cpu.brand_string']) or platform.processor()}",
        f"logical cpus      : {os.cpu_count()}",
        f"python            : {platform.python_version()}",
        f"locust            : {(sh([sys.executable, '-m', 'locust', '--version']).splitlines() or ['n/a'])[0]}",
        f"git commit        : {sh(['git', 'rev-parse', '--short', 'HEAD'])}",
        f"WORKERS           : {os.getenv('WORKERS', '8')}",
        f"FAST_SECONDS      : {os.getenv('FAST_SECONDS', '0.04')}",
        f"SLOW_SECONDS      : {os.getenv('SLOW_SECONDS', '0.30')}",
        f"levels (users)    : {args.levels}",
        f"spawn rate        : {args.spawn_rate} users/s",
        f"run time per level: {args.run_time} s (stats reset when spawning is complete)",
        "data volume       : none (the target keeps no data)",
        "load generator    : Locust on the SAME machine as the target",
        "other load        : [[FILL: what else was running? browser, video call, ...]]",
        "power / network   : [[FILL: on battery or plugged in; VPN off?]]",
    ]
    OUT.mkdir(exist_ok=True)
    (OUT / "conditions.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def wait_ready(timeout=10):
    end = time.time() + timeout
    while time.time() < end:
        try:
            urllib.request.urlopen(HOST + "/health", timeout=1).read()
            return
        except Exception:
            time.sleep(0.2)
    raise SystemExit("target did not start")


def run_level(users, args):
    target = subprocess.Popen([sys.executable, "target.py"], stdout=subprocess.DEVNULL)
    try:
        wait_ready()
        prefix = OUT / f"users_{users:03d}"
        cmd = [sys.executable, "-m", "locust", "-f", "locustfile.py", "--host", HOST,
               "--headless", "--users", str(users), "--spawn-rate", str(args.spawn_rate),
               "--run-time", f"{args.run_time}s", "--reset-stats",
               "--csv", str(prefix)]
        print(f"\n=== {users} users, {args.run_time} s ===", flush=True)
        with open(f"{prefix}.log", "w") as log:
            subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=False)
    finally:
        target.terminate()
        target.wait()
        time.sleep(2)          # let the port and the CPU settle between levels


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--levels", type=int, nargs="+", default=[40, 100, 130, 170, 250])
    ap.add_argument("--run-time", type=int, default=90)
    ap.add_argument("--spawn-rate", type=int, default=20)
    args = ap.parse_args()
    conditions(args)
    for u in args.levels:
        run_level(u, args)
    print("\ndone: python3 analyze.py")
