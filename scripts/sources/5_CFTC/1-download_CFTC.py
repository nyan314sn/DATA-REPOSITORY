# -*- coding: utf-8 -*-
"""Download CFTC Commitments of Traders zip files to Output_Folder/5_CFTC/raw/.

  raw/<report>/<file>.zip      exactly as CFTC delivers it (all markets in one file)

Reports and file names are in config/5_CFTC_config.yml. A file is downloaded when it is
missing or its Last-Modified / size changed; once held, only the latest `recheck_years`
yearly files and nothing older are checked again (CFTC rewrites the current year weekly).
Each download must open as a zip before it replaces the old copy. Logged to _download_log.csv.

Documentation (explanatory notes, variable definitions; listed under `docs:` in the config) is
saved as delivered to raw/_docs/ on every full run; a changed file's previous version is kept
in raw/_docs/_archive/<date>/.

Usage (from the repo root):
  python scripts/sources/5_CFTC/1-download_CFTC.py                  # what changed
  python scripts/sources/5_CFTC/1-download_CFTC.py --only legacy
  python scripts/sources/5_CFTC/1-download_CFTC.py --force          # re-download everything
"""
import argparse
import datetime as dt
import sys
import time
import urllib.error
import zipfile
from pathlib import Path

for _p in Path(__file__).resolve().parents:          # find scripts/ (it holds common/)
    if (_p / "common" / "repo.py").exists():
        sys.path.insert(0, str(_p))
        break
from common.repo import (Http, Manifest, append_log, fetch_docs, load_yaml,  # noqa: E402
                         now_iso, output_root)


def main():
    p = argparse.ArgumentParser(description="Download CFTC COT files.")
    p.add_argument("--only", nargs="*", help="Report names from the config.")
    p.add_argument("--force", action="store_true", help="Download even if unchanged.")
    args = p.parse_args()

    cfg = load_yaml("5_CFTC_config.yml")
    s = cfg["settings"]
    root = output_root(s.get("output_folder", "5_CFTC"))
    manifest = Manifest(root / "_manifest.json")
    log = root / "_download_log.csv"
    http = Http(s.get("requests_per_second", 1), s.get("retry_waits", [10, 30, 60, 120]))
    this_year = dt.date.today().year
    recheck_from = this_year - int(s.get("recheck_years", 2)) + 1

    counts, failed, t0 = {}, [], time.time()
    for name, rep in cfg["reports"].items():
        if args.only and name not in args.only:
            continue
        files = [(rep["history"], False)] + [
            (rep["yearly"].format(year=y), y >= recheck_from)
            for y in range(int(rep["first_year"]), this_year + 1)]
        for fname, recheck in files:
            key = f"{name}/{fname}"
            dest = root / "raw" / name / fname
            held = manifest.get(key)
            if dest.exists() and held and not recheck and not args.force:
                counts["held"] = counts.get("held", 0) + 1
                continue
            url = f"{s['base_url']}/{fname}"
            try:
                remote = http.head(url)
                if (dest.exists() and held and not args.force
                        and held.get("last_modified") == remote["last_modified"]
                        and held.get("size") == remote["size"]):
                    counts["unchanged"] = counts.get("unchanged", 0) + 1
                    continue
                tmp = dest.with_name(dest.name + ".new")
                got = http.download(url, tmp)
                with zipfile.ZipFile(tmp) as z:
                    members = z.namelist()
                tmp.replace(dest)
                action = "new" if not held else "updated"
                counts[action] = counts.get(action, 0) + 1
                manifest.set(key, dict(remote, members=members, downloaded_at=now_iso()))
                append_log(log, ["time", "file", "action", "bytes", "last_modified"],
                           [now_iso(), key, action, got, remote["last_modified"]])
                print(f"[{action}] {key}: {got / 1e6:.1f} MB", flush=True)
            except urllib.error.HTTPError as e:
                if e.code == 404 and fname != rep["history"] and int(fname[-8:-4]) == this_year:
                    print(f"[not yet] {key}: CFTC has not published it yet")
                    continue
                print(f"[FAIL] {key}: HTTP {e.code}")
                failed.append(key)
            except (ConnectionError, zipfile.BadZipFile, OSError) as e:
                print(f"[FAIL] {key}: {type(e).__name__} {e}")
                failed.append(key)

    print(f"\nCFTC done in {(time.time() - t0) / 60:.1f} min: "
          + ", ".join(f"{v} {k}" for k, v in sorted(counts.items())))
    if not args.only:
        failed += fetch_docs(http, root / "raw" / "_docs", cfg.get("docs") or [], manifest)
    if failed:
        sys.exit(f"Failed ({len(failed)}): {failed}. Rerun to retry.")


if __name__ == "__main__":
    main()
