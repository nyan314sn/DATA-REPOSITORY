# -*- coding: utf-8 -*-
"""Step 4 of 4: download the filings in meta/filings_manifest.csv (resumable).

For each filing the primary document is fetched from
  https://www.sec.gov/Archives/edgar/data/<cik>/<accession without dashes>/<primary document>
and stored gzip-compressed (content unchanged) as
  raw/filings/<cik>/<accession>_<form>_<document>.gz
If SEC has no primary document (old filings) the complete submission text file is stored
instead as <accession>_<form>_full.txt.gz. If the primary document SEC names turns out to be
an exhibit or an empty file (a rare metadata quirk), the complete submission text is
fetched as well, so the report itself is never missing. Files already on disk are skipped: EDGAR filings
never change once filed (corrections are new filings, i.e. amendments), so a rerun only
fetches what is new. Every attempt is logged to meta/download_log.csv.

Usage (from the repo root):
  python scripts/sources/2_EDGAR/4-download_filings.py                 # everything not yet downloaded
  python scripts/sources/2_EDGAR/4-download_filings.py --dry-run       # how many / roughly how big
  python scripts/sources/2_EDGAR/4-download_filings.py --limit 50      # a small test batch
  python scripts/sources/2_EDGAR/4-download_filings.py --sample 300    # random test batch across all years
  python scripts/sources/2_EDGAR/4-download_filings.py --ciks 320193 789019
"""
import argparse
import csv
import datetime as dt
import gzip
import os
import sys
import threading
import time
import urllib.error
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from edgar_common import SEC, load_config, output_dirs, primary_doc_problem

ARCHIVE = "https://www.sec.gov/Archives/edgar/data"


def paths_for(filings_dir, r):
    form = str(r.form).replace("/", "-")
    base = filings_dir / str(r.cik) / f"{r.accession}_{form}"
    doc = str(r.primary_doc) if isinstance(r.primary_doc, str) and r.primary_doc else ""
    doc = doc.replace("/", "_").replace("\\", "_")
    main = base.with_name(base.name + f"_{doc}.gz") if doc else None
    full = base.with_name(base.name + "_full.txt.gz")
    return doc, main, full


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with gzip.open(tmp, "wb", compresslevel=6) as g:
        g.write(data)
    os.replace(tmp, path)


def main():
    p = argparse.ArgumentParser(description="Download SEC filings in the manifest.")
    p.add_argument("--dry-run", action="store_true", help="Only report what would be downloaded.")
    p.add_argument("--limit", type=int, help="Download at most this many filings.")
    p.add_argument("--sample", type=int, help="Download a random (reproducible) sample of this many.")
    p.add_argument("--ciks", nargs="*", type=int, help="Only these companies.")
    args = p.parse_args()

    shared, edgar = load_config()
    dirs = output_dirs(shared, edgar)
    man_path = dirs["meta"] / "filings_manifest.csv"
    if not man_path.exists():
        sys.exit("meta/filings_manifest.csv missing: run scripts/sources/2_EDGAR/3-build_manifest.py first.")
    m = pd.read_csv(man_path, dtype={"accession": str, "primary_doc": str, "form": str})
    if args.ciks:
        m = m[m.cik.isin(args.ciks)]

    jobs, held = [], 0
    for r in m.itertuples(index=False):
        doc, main_p, full_p = paths_for(dirs["filings"], r)
        if (main_p is not None and main_p.exists()) or full_p.exists():
            held += 1
            continue
        jobs.append((r, doc, main_p, full_p))
    print(f"manifest {len(m):,} filings: {held:,} already downloaded, {len(jobs):,} to download", flush=True)
    if args.dry_run:
        size = pd.to_numeric(pd.Series([j[0].size for j in jobs]), errors="coerce").sum()
        rate = float(edgar["settings"].get("max_requests_per_second", 8))
        print(f"SEC-reported size of those filings (all documents; we fetch only the main one): "
              f"{size / 1e9:,.1f} GB; at {rate:g} requests/s about {len(jobs) / rate / 3600:,.1f} hours")
        return
    if args.sample:
        import random
        jobs = random.Random(42).sample(jobs, min(args.sample, len(jobs)))
    if args.limit:
        jobs = jobs[:args.limit]
    if not jobs:
        return

    sec = SEC(edgar)
    lock = threading.Lock()
    counts = {"ok": 0, "ok+full": 0, "fallback_ok": 0, "fail": 0}
    log_path = dirs["meta"] / "download_log.csv"
    new_log = not log_path.exists()
    log = open(log_path, "a", newline="", encoding="utf-8")
    w = csv.writer(log)
    if new_log:
        w.writerow(["time", "cik", "accession", "form", "status", "bytes"])
    t0 = time.time()

    def work(job):
        r, doc, main_p, full_p = job
        folder = f"{ARCHIVE}/{r.cik}/{r.accession.replace('-', '')}"
        nbytes, status = 0, "ok"
        try:
            if not doc:
                raise FileNotFoundError
            data = sec.get(f"{folder}/{doc}")
            save(main_p, data)
            nbytes = len(data)
            if primary_doc_problem(data, doc):
                # SEC named an exhibit / empty file as primary: keep it, and also fetch the
                # complete submission text, which contains the report itself
                try:
                    full = sec.get(f"{folder}/{r.accession}.txt")
                    save(full_p, full)
                    nbytes, status = nbytes + len(full), "ok+full"
                except Exception:
                    status = "ok"   # primary kept; check_filings.py --repair retries the full text
        except (urllib.error.HTTPError, FileNotFoundError) as e:
            if isinstance(e, urllib.error.HTTPError) and e.code != 404:
                status = f"fail:HTTP{e.code}"
            else:
                try:
                    data = sec.get(f"{folder}/{r.accession}.txt")
                    save(full_p, data)
                    nbytes, status = len(data), "fallback_ok"
                except Exception as e2:
                    status = f"fail:{type(e2).__name__}"
        except Exception as e:
            status = f"fail:{type(e).__name__}"
        with lock:
            counts["fail" if status.startswith("fail") else status] += 1
            w.writerow([dt.datetime.now().isoformat(timespec="seconds"), r.cik, r.accession, r.form,
                        status, nbytes])
            n = sum(counts.values())
            if n % 500 == 0 or n == len(jobs):
                log.flush()
                el = time.time() - t0
                eta = (len(jobs) - n) * el / n / 3600
                print(f"progress {n:,}/{len(jobs):,} {counts} | {n / el:.1f}/s | ETA {eta:.1f} h", flush=True)

    with ThreadPoolExecutor(max_workers=int(edgar["settings"].get("threads", 6))) as ex:
        list(ex.map(work, jobs))
    log.close()
    print("DONE", counts, f"in {(time.time() - t0) / 60:.1f} min")
    if counts["fail"]:
        sys.exit(f"{counts['fail']} failed (see meta/download_log.csv); rerun to retry them.")


if __name__ == "__main__":
    main()
