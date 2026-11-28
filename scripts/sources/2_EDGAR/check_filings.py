# -*- coding: utf-8 -*-
"""Integrity check of the downloaded filings in Output_Folder/2_EDGAR/raw/filings/.

For every file:
  * decompress it completely (catches damaged gzip files)        -> "damaged gzip"
  * SEC error pages saved as if they were filings                 -> "SEC error page"
  * a primary document that is not the report: tiny/empty, or an
    exhibit (EX-21, EX-23, ...) that SEC's metadata named primary  -> "not the report"
    (paper-filing placeholders, *.paper, are genuine and not flagged)
and list files that are not in the current manifest (e.g. from an older universe).

Writes meta/integrity_report.csv (one row per problem file).
  --repair  for "not the report" files without a full-text companion: download the complete
            submission text (<accession>_<form>_full.txt.gz), which contains the report;
            the primary document is kept as delivered.
  --delete  remove damaged files and saved error pages, so 4-download_filings.py fetches
            them again. Files that are merely not in the manifest are never deleted.

Usage (from the repo root):
  python scripts/sources/2_EDGAR/check_filings.py                    # report only
  python scripts/sources/2_EDGAR/check_filings.py --repair --delete  # fix what can be fixed
"""
import argparse
import gzip
import os
import sys
import time
import zlib
from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from edgar_common import SEC, load_config, output_dirs, primary_doc_problem

ERROR_MARKERS = [b"request rate threshold exceeded", b"undeclared automated tool",
                 b"your request originates from", b"<title>sec.gov | request"]
def check(path):
    """(path, problem or '', uncompressed bytes)."""
    try:
        n, first = 0, b""
        with gzip.open(path, "rb") as g:
            while True:
                block = g.read(4 * 1024 * 1024)
                if not block:
                    break
                if not first:
                    first = block[:8192]
                n += len(block)
        low = first.lower()
        for m in ERROR_MARKERS:
            if m in low:
                return path, f"SEC error page ({m.decode()})", n
        if not path.endswith("_full.txt.gz"):
            doc = os.path.basename(path)[:-3].split("_", 2)[-1]
            why = primary_doc_problem(first if n >= 1024 else first[:n], doc)
            if why:
                return path, f"not the report: {why}", n
        return path, "", n
    except (OSError, EOFError, zlib.error) as e:
        return path, f"damaged gzip ({type(e).__name__})", 0


def main():
    p = argparse.ArgumentParser(description="Check downloaded EDGAR filings.")
    p.add_argument("--delete", action="store_true", help="Delete damaged files / error pages (re-downloaded later).")
    p.add_argument("--repair", action="store_true", help="Fetch the full submission text where the primary document is not the report.")
    p.add_argument("--workers", type=int, default=6)
    args = p.parse_args()

    shared, edgar = load_config()
    dirs = output_dirs(shared, edgar)
    root = dirs["filings"]

    # file names the current manifest expects (primary document or full-text fallback)
    m = pd.read_csv(dirs["meta"] / "filings_manifest.csv", dtype={"accession": str, "primary_doc": str, "form": str})
    expected = set()
    for r in m.itertuples(index=False):
        base = f"{r.cik}/{r.accession}_{str(r.form).replace('/', '-')}"
        if isinstance(r.primary_doc, str) and r.primary_doc:
            expected.add(f"{base}_{r.primary_doc.replace('/', '_').replace(chr(92), '_')}.gz")
        expected.add(f"{base}_full.txt.gz")

    files = []
    for d in os.scandir(root):
        if d.is_dir():
            files += [os.path.join(d.path, f.name) for f in os.scandir(d.path) if f.name.endswith(".gz")]
    print(f"checking {len(files):,} files with {args.workers} workers ...", flush=True)

    t0, problems, total = time.time(), [], 0
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for i, (path, problem, n) in enumerate(ex.map(check, files, chunksize=200), 1):
            total += n
            if problem:
                problems.append((path, problem))
            if i % 25_000 == 0:
                print(f"   {i:,} checked, {len(problems):,} problems, "
                      f"{(time.time() - t0) / 60:.0f} min", flush=True)

    rel = lambda path: os.path.relpath(path, root).replace(os.sep, "/")
    not_in_manifest = [f for f in files if rel(f) not in expected]
    rows = [(rel(f), why) for f, why in problems] + [(rel(f), "not in current manifest") for f in not_in_manifest]
    report = pd.DataFrame(rows, columns=["file", "problem"])
    report.to_csv(dirs["meta"] / "integrity_report.csv", index=False)

    print(f"\nchecked {len(files):,} files ({total / 1e9:,.1f} GB uncompressed) in "
          f"{(time.time() - t0) / 60:.1f} min -> meta/integrity_report.csv")
    if len(report):
        print(report.problem.str.replace(r" \(.*", "", regex=True).value_counts().to_string())
    else:
        print("no problems found")
    if args.repair:
        todo = []
        for f, why in problems:
            if why.startswith("not the report"):
                cik, name = rel(f).split("/")
                acc, form = name.split("_")[:2]
                full = os.path.join(root, cik, f"{acc}_{form}_full.txt.gz")
                if not os.path.exists(full):
                    todo.append((cik, acc, full))
        print(f"\nrepair: fetching the full submission text for {len(todo):,} filings")
        sec, fixed = SEC(edgar), 0
        sec.min_gap = max(sec.min_gap, 0.5)   # 2/s at most: may run alongside a download
        for cik, acc, full in todo:
            try:
                data = sec.get(f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{acc}.txt")
                tmp = full + ".tmp"
                with gzip.open(tmp, "wb", compresslevel=6) as g:
                    g.write(data)
                os.replace(tmp, full)
                fixed += 1
            except Exception as e:
                print(f"   could not fetch {acc}: {type(e).__name__}")
        print(f"repair: {fixed:,} of {len(todo):,} fetched")
    if args.delete:
        bad = [f for f, why in problems if why.startswith(("damaged", "SEC error page"))]
        for f in bad:
            os.remove(f)
        print(f"deleted {len(bad):,} damaged files / error pages"
              + ("; rerun scripts/sources/2_EDGAR/4-download_filings.py to fetch them again" if bad else ""))


if __name__ == "__main__":
    sys.exit(main())
