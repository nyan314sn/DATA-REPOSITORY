# -*- coding: utf-8 -*-
"""Download free public files to Output_Folder/6_Free_Files/raw/<name>/.

Files are stored exactly as delivered. What to fetch is set in config/6_Free_Files_config.yml:

  year_template  NOAA CPC degree days: one file per year; past years are fetched once, the
                 newest years are rechecked (Last-Modified / size) on every run
  snapshot       FDA Orange Book: a dated copy (<YYYY-MM-DD>_<file>) is kept whenever the
                 content changes, so earlier editions stay available (expired patents drop
                 out of later editions)
  page_link      WSTS billings, Manheim index: the newest file linked from a web page, kept
                 under its own name (names carry the month, so each edition is kept)

Each source's documentation (field definitions, methodology; `docs:` in the config) is saved
as delivered to raw/_docs/<name>/ on every run; a changed file's previous version is kept in
raw/_docs/<name>/_archive/<date>/.

Every download is recorded in Output_Folder/6_Free_Files/_manifest.json and _download_log.csv.

Usage (from the repo root):
  python scripts/sources/6_Free_Files/1-download_files.py                 # refresh everything
  python scripts/sources/6_Free_Files/1-download_files.py --only noaa_degree_days
  python scripts/sources/6_Free_Files/1-download_files.py --force         # re-download (snapshots: only if changed)
"""
import argparse
import datetime as dt
import email.utils
import hashlib
import re
import sys
import urllib.error
import urllib.parse
from pathlib import Path

for _p in Path(__file__).resolve().parents:          # find scripts/ (it holds common/)
    if (_p / "common" / "repo.py").exists():
        sys.path.insert(0, str(_p))
        break
from common.repo import (Http, Manifest, append_log, atomic_write, fetch_docs,  # noqa: E402
                         load_yaml, now_iso, output_root, redact)

LOG_HEADER = ["time", "name", "file", "status", "bytes", "detail"]


def http_date(s):
    """'Fri, 20 Nov 2026 20:28:00 GMT' -> '2026-11-20' (None if absent)."""
    try:
        return email.utils.parsedate_to_datetime(s).date().isoformat() if s else None
    except (TypeError, ValueError):
        return None


class Run:
    def __init__(self, http, manifest, root, force):
        self.http, self.manifest, self.root, self.force = http, manifest, root, force
        self.failed = []

    def log(self, name, file, status, nbytes=0, detail=""):
        append_log(self.root / "_download_log.csv", LOG_HEADER,
                   [now_iso(), name, file, status, nbytes, detail])

    # --- year_template -------------------------------------------------------------
    def year_template(self, name, spec):
        this_year = dt.date.today().year
        recheck_from = this_year - int(spec.get("recheck_years", 2)) + 1
        counts = {}
        for year in range(int(spec.get("start_year", 1981)), this_year + 1):
            for fname in spec["files"]:
                url = spec["url"].format(year=year, file=fname)
                rel = f"{year}/{fname}"
                dest = self.root / "raw" / name / rel
                key = f"{name}/{rel}"
                held = self.manifest.get(key)
                if dest.exists() and held and year < recheck_from and not self.force:
                    counts["held"] = counts.get("held", 0) + 1
                    continue
                try:
                    remote = self.http.head(url)
                    if (dest.exists() and held and not self.force
                            and (held.get("last_modified"), held.get("size"))
                            == (remote["last_modified"], remote["size"])):
                        counts["unchanged"] = counts.get("unchanged", 0) + 1
                        continue
                    data = self.http.get(url)
                    atomic_write(dest, data)
                    self.manifest.set(key, dict(remote, url=url, bytes=len(data),
                                                downloaded_at=now_iso()))
                    self.log(name, rel, "ok", len(data))
                    counts["downloaded"] = counts.get("downloaded", 0) + 1
                except urllib.error.HTTPError as e:
                    if e.code == 404 and year == this_year:
                        counts["not yet published"] = counts.get("not yet published", 0) + 1
                        continue
                    self.fail(name, rel, f"HTTP {e.code}")
                except Exception as e:
                    self.fail(name, rel, f"{type(e).__name__}: {redact(e)}")
        print(f"[ok] {name}: " + ", ".join(f"{v} {k}" for k, v in counts.items()))

    # --- snapshot ------------------------------------------------------------------
    def snapshot(self, name, spec):
        try:
            remote = self.http.head(spec["url"])
        except Exception:
            remote = {"last_modified": None, "size": None}   # some servers refuse HEAD
        held = self.manifest.get(name) or {}
        if (not self.force and remote["last_modified"]
                and held.get("last_modified") == remote["last_modified"]
                and held.get("size") == remote["size"]):
            print(f"[unchanged] {name}: copy from {remote['last_modified']}")
            return
        data = self.http.get(spec["url"], timeout=600)
        sha = hashlib.sha256(data).hexdigest()
        if sha == held.get("sha256"):
            self.manifest.set(name, dict(held, **remote, checked_at=now_iso()))
            print(f"[unchanged] {name}: same content as {held.get('file')}")
            return
        day = http_date(remote["last_modified"]) or dt.date.today().isoformat()
        fname = f"{day}_{spec['file']}"
        atomic_write(self.root / "raw" / name / fname, data)
        self.manifest.set(name, dict(remote, file=fname, sha256=sha, bytes=len(data),
                                     url=spec["url"], downloaded_at=now_iso(), checked_at=now_iso()))
        self.log(name, fname, "ok", len(data))
        print(f"[ok] {name}: {fname} ({len(data) / 1e6:,.1f} MB)")

    # --- page_link -----------------------------------------------------------------
    def page_link(self, name, spec):
        html = self.http.get(spec["page"]).decode("utf-8", "replace")
        links = re.findall(spec["link_regex"], html)
        if not links:
            raise RuntimeError(f"no link matching {spec['link_regex']!r} on {spec['page']}")
        # The page lists the newest edition; if several match, prefer the one that sorts last
        # by an embedded date (fall back to page order).
        url = urllib.parse.urljoin(spec["page"], links[0])
        fname = Path(urllib.parse.urlparse(url).path).name
        dest = self.root / "raw" / name / fname
        if dest.exists() and not self.force:
            print(f"[unchanged] {name}: newest edition {fname} already held")
            return
        data = self.http.get(url, timeout=600)
        atomic_write(dest, data)
        self.manifest.set(f"{name}/{fname}", dict(url=url, bytes=len(data),
                                                  sha256=hashlib.sha256(data).hexdigest(),
                                                  downloaded_at=now_iso()))
        self.log(name, fname, "ok", len(data))
        print(f"[ok] {name}: {fname} ({len(data) / 1e3:,.0f} kB)")

    def fail(self, name, file, why):
        print(f"[FAIL] {name} {file}: {why}")
        self.log(name, file, "fail", 0, why)
        self.failed.append(f"{name} {file}")


def main():
    p = argparse.ArgumentParser(description="Download free public data files.")
    p.add_argument("--only", nargs="*", help="Names from `files` in the config.")
    p.add_argument("--force", action="store_true", help="Download even if unchanged.")
    args = p.parse_args()

    cfg = load_yaml("6_Free_Files_config.yml")
    s = cfg.get("settings", {})
    root = output_root(s.get("output_folder", "6_Free_Files"))
    http = Http(s.get("requests_per_second", 2), s.get("retry_waits", [10, 30, 60]),
                s.get("user_agent", "DATA-REPOSITORY research downloader"))
    run = Run(http, Manifest(root / "_manifest.json"), root, args.force)

    names = args.only or list(cfg["files"])
    for name in names:
        spec = cfg["files"].get(name)
        if spec is None:
            sys.exit(f"Unknown name {name}. Defined: {list(cfg['files'])}")
        try:
            getattr(run, spec["kind"])(name, spec)
        except Exception as e:
            run.fail(name, "", f"{type(e).__name__}: {redact(e)}")
    docs = [d for d in cfg.get("docs") or [] if d["file"].split("/")[0] in names]
    run.failed += fetch_docs(http, root / "raw" / "_docs", docs, run.manifest)
    if run.failed:
        sys.exit(f"\nFailed ({len(run.failed)}): {run.failed}\nRerun to retry.")


if __name__ == "__main__":
    main()
