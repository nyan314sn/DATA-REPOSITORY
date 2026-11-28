# -*- coding: utf-8 -*-
"""Download / update the raw data of every source (Output_Folder/<source>/raw/).

    python update_all.py                      # every source, in order
    python update_all.py --only fred eia
    python update_all.py --skip sharadar edgar
    python update_all.py --list               # show the steps

Each step runs as its own `python <script>` with this same interpreter, from the repository
root, so this works from any folder and any scheduler (Task Scheduler, cron) that can start
Python. A failed step is reported and the remaining steps still run; the exit code is non-zero
if anything failed. Output is also written to logs/update_<date>_<time>.log.

All downloads are incremental, so a routine run fetches only what changed. The first EDGAR
filings download takes many hours; skip it with --skip edgar until you want it.
"""
import argparse
import datetime as dt
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent

STEPS = [  # (group, script) in run order: raw downloads only
    ("sharadar", "scripts/sources/0_Sharadar/0-download_Sharadar_data_api.py"),
    ("wrds", "scripts/sources/1_WRDS/1-download_WRDS_data.py"),
    ("edgar", "scripts/sources/2_EDGAR/1-download_bulk.py"),
    ("edgar", "scripts/sources/2_EDGAR/2-build_universe.py"),     # decides which filings step 4 fetches
    ("edgar", "scripts/sources/2_EDGAR/3-build_manifest.py"),
    ("edgar", "scripts/sources/2_EDGAR/4-download_filings.py"),
    ("fred", "scripts/sources/3_FRED/1-download_FRED.py"),
    ("eia", "scripts/sources/4_EIA/1-download_EIA.py"),
    ("cftc", "scripts/sources/5_CFTC/1-download_CFTC.py"),
    ("free", "scripts/sources/6_Free_Files/1-download_files.py"),
]
# Processing (scripts/databases/, scripts/warehouse/) is not part of the update yet.
GROUPS = list(dict.fromkeys(g for g, _ in STEPS))


def main():
    p = argparse.ArgumentParser(description="Update all data sources.")
    p.add_argument("--only", nargs="*", choices=GROUPS, help="Run only these groups.")
    p.add_argument("--skip", nargs="*", choices=GROUPS, default=[], help="Skip these groups.")
    p.add_argument("--list", action="store_true", help="List the steps and exit.")
    args = p.parse_args()

    steps = [(g, s) for g, s in STEPS
             if (not args.only or g in args.only) and g not in args.skip]
    if args.list:
        for g, s in STEPS:
            print(f"{g:11s} {s}" + ("" if (g, s) in steps else "   (skipped)"))
        return

    (REPO / "logs").mkdir(exist_ok=True)
    log_path = REPO / "logs" / f"update_{dt.datetime.now():%Y%m%d_%H%M%S}.log"
    results = []
    with open(log_path, "w", encoding="utf-8") as log:
        def say(line):
            print(line, flush=True)
            log.write(line + "\n")
            log.flush()

        say(f"update_all started {dt.datetime.now():%Y-%m-%d %H:%M:%S} ({len(steps)} steps)")
        for g, script in steps:
            say(f"\n===== [{g}] {script}")
            t0 = time.time()
            proc = subprocess.Popen([sys.executable, "-u", script], cwd=REPO,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True, encoding="utf-8", errors="replace")
            for line in proc.stdout:
                say(line.rstrip("\n"))
            code = proc.wait()
            mins = (time.time() - t0) / 60
            results.append((g, script, code, mins))
            say(f"----- [{g}] {script}: {'ok' if code == 0 else f'FAILED (exit {code})'} in {mins:.1f} min")

        say("\n===== summary")
        for g, script, code, mins in results:
            say(f"  {'ok    ' if code == 0 else 'FAILED'}  {mins:6.1f} min  {script}")
        say(f"log: {log_path}")
    if any(code for *_, code, _ in results):
        sys.exit(1)


if __name__ == "__main__":
    main()
