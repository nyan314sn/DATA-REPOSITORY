# -*- coding: utf-8 -*-
"""Step 1 of 4: download SEC's nightly bulk files to Output_Folder/2_EDGAR/raw/bulk/.

  submissions.zip                 every company's metadata and full filing history
  companyfacts.zip                every XBRL fact every company has reported
  company_tickers_exchange.json   current ticker and exchange per CIK

A file is downloaded only if SEC's copy is newer than ours (Last-Modified / size are kept
in meta/bulk_manifest.json). It is streamed to a .part file, checked (size; zip files must
open), and only then replaces the previous copy, so a failed download never leaves a broken
file. Bulk files are not archived: each fact and filing inside carries its own filing date.

SEC's documentation (API formats, EDGAR archive layout, XBRL taxonomies, form instructions;
`docs:` in config/2_EDGAR_config.yml) is saved as delivered to raw/_docs/ on every full run;
a changed file's previous version is kept in raw/_docs/_archive/<date>/.

Usage (from the repo root):
  python scripts/sources/2_EDGAR/1-download_bulk.py              # refresh whatever SEC has updated
  python scripts/sources/2_EDGAR/1-download_bulk.py --force      # re-download everything
  python scripts/sources/2_EDGAR/1-download_bulk.py --only submissions
"""
import argparse
import datetime as dt
import json
import os
import sys
import time
import zipfile

from pathlib import Path

from edgar_common import SEC, load_config, output_dirs

for _p in Path(__file__).resolve().parents:          # find scripts/ (it holds common/)
    if (_p / "common" / "repo.py").exists():
        sys.path.insert(0, str(_p))
        break
from common.repo import Manifest, fetch_docs  # noqa: E402


def main():
    p = argparse.ArgumentParser(description="Download SEC EDGAR bulk files.")
    p.add_argument("--force", action="store_true", help="Download even if unchanged.")
    p.add_argument("--only", nargs="*", help="Names from bulk_files in the config.")
    args = p.parse_args()

    shared, edgar = load_config()
    dirs = output_dirs(shared, edgar)
    sec = SEC(edgar)
    man_path = dirs["meta"] / "bulk_manifest.json"
    manifest = json.loads(man_path.read_text(encoding="utf-8")) if man_path.exists() else {}

    items = edgar["bulk_files"]
    names = args.only or list(items)
    failed = []
    for name in names:
        spec = items[name]
        dest = dirs["bulk"] / spec["file"]
        try:
            with sec.open(spec["url"], method="HEAD", timeout=60) as r:
                remote = {"last_modified": r.headers.get("Last-Modified"),
                          "size": int(r.headers.get("Content-Length") or 0) or None}
            held = manifest.get(name, {})
            if (not args.force and dest.exists()
                    and held.get("last_modified") == remote["last_modified"]
                    and held.get("size") == remote["size"]):
                print(f"[unchanged] {name}: SEC copy from {remote['last_modified']}")
                continue

            print(f"[download] {name}: {remote['size'] / 1e6:,.0f} MB, SEC copy from "
                  f"{remote['last_modified']}" if remote["size"] else f"[download] {name}", flush=True)
            tmp = dest.with_name(dest.name + ".part")
            t0, got, last_print = time.time(), 0, 0.0
            with sec.open(spec["url"], timeout=600) as r, open(tmp, "wb") as f:
                while True:
                    block = r.read(8 * 1024 * 1024)
                    if not block:
                        break
                    f.write(block)
                    got += len(block)
                    if time.time() - last_print > 15:
                        print(f"   {name}: {got / 1e6:,.0f} MB", flush=True)
                        last_print = time.time()

            if remote["size"] and got != remote["size"]:
                tmp.unlink(missing_ok=True)
                raise RuntimeError(f"incomplete: got {got} of {remote['size']} bytes")
            if dest.suffix == ".zip":
                with zipfile.ZipFile(tmp) as z:   # must open and list its members
                    n_members = len(z.namelist())
            else:
                json.loads(tmp.read_text(encoding="utf-8"))
                n_members = None
            os.replace(tmp, dest)

            manifest[name] = dict(remote, file=spec["file"], members=n_members,
                                  downloaded_at=dt.datetime.now().isoformat(timespec="seconds"))
            tmp_man = man_path.with_name(man_path.name + ".tmp")
            tmp_man.write_text(json.dumps(manifest, indent=1), encoding="utf-8")
            os.replace(tmp_man, man_path)
            print(f"[ok] {name}: {got / 1e6:,.0f} MB in {time.time() - t0:.0f}s"
                  + (f", {n_members:,} files inside" if n_members else ""))
        except Exception as e:
            print(f"[FAIL] {name}: {str(e).splitlines()[0]}")
            failed.append(name)
    if not args.only:   # source documentation (`docs:` in the config) -> raw/_docs/
        failed += fetch_docs(sec, dirs["root"] / "raw" / "_docs", edgar.get("docs") or [],
                             Manifest(dirs["meta"] / "docs_manifest.json"))
    if failed:
        sys.exit(f"Failed: {failed}. Rerun to retry.")


if __name__ == "__main__":
    main()
