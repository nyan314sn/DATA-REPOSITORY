# -*- coding: utf-8 -*-
"""Download FRED series (and ALFRED vintages) to Output_Folder/3_FRED/raw/.

For each series in config/3_FRED_series.csv:
  raw/series/<ID>.json        series metadata (title, units, frequency, last_updated, ...)
  raw/observations/<ID>.json  current values, as delivered by the API
  raw/vintages/<ID>.json      every vintage (realtime_start / realtime_end per value) for series
                              flagged `vintages: yes`: {"pages": [<API response>, ...]}
Documentation, as delivered by the API:
  raw/series_release/<ID>.json     the release the series belongs to (name, publisher link, notes)
  raw/series_tags/<ID>.json        FRED tags (source agency, geography, frequency, concept, ...)
  raw/series_categories/<ID>.json  FRED categories
(The series notes and units are in raw/series/<ID>.json.)

A series is re-downloaded only when FRED's `last_updated` differs from the one kept in
_manifest.json (or with --force); its documentation is refreshed at the same time, and
fetched for any series that does not have it yet. Every download is logged to _download_log.csv. A failed
series is reported and the run continues; rerun to retry.

Usage (from the repo root):
  python scripts/sources/3_FRED/1-download_FRED.py                  # everything that changed
  python scripts/sources/3_FRED/1-download_FRED.py --only CP GDP    # some series
  python scripts/sources/3_FRED/1-download_FRED.py --force          # re-download all
  python scripts/sources/3_FRED/1-download_FRED.py --no-vintages    # skip the ALFRED vintage pulls
"""
import argparse
import json
import sys
import time
import urllib.error
from pathlib import Path

for _p in Path(__file__).resolve().parents:          # find scripts/ (it holds common/)
    if (_p / "common" / "repo.py").exists():
        sys.path.insert(0, str(_p))
        break
from common.repo import (Http, Manifest, append_log, atomic_write, config_path, env,  # noqa: E402
                         load_yaml, now_iso, output_root, read_list, redact)

DOCS = {  # raw folder -> FRED API endpoint, saved per series
    "series_release": "series/release",
    "series_tags": "series/tags",
    "series_categories": "series/categories",
}


def fetch_observations(http, base, key, sid, limit, vintages=False):
    """All pages of /series/observations as a list of API responses."""
    params = {"series_id": sid, "api_key": key, "file_type": "json", "limit": limit}
    if vintages:
        params.update(realtime_start="1776-07-04", realtime_end="9999-12-31")
    pages, offset = [], 0
    while True:
        r = http.get_json(f"{base}/series/observations", dict(params, offset=offset), timeout=300)
        pages.append(r)
        n = len(r.get("observations", []))
        offset += n
        if n < limit or offset >= int(r.get("count", 0)):
            return pages


def main():
    p = argparse.ArgumentParser(description="Download FRED / ALFRED series.")
    p.add_argument("--only", nargs="*", help="Series IDs (default: the whole list).")
    p.add_argument("--force", action="store_true", help="Download even if unchanged.")
    p.add_argument("--no-vintages", action="store_true", help="Skip ALFRED vintages.")
    args = p.parse_args()

    cfg = load_yaml("3_FRED_config.yml")["settings"]
    key = env(cfg.get("api_key_env", "FRED_API_KEY"),
              hint="Free key: https://fred.stlouisfed.org/docs/api/api_key.html")
    rows = read_list(config_path(cfg["series_list"]))
    if args.only:
        wanted = set(args.only)
        rows = [r for r in rows if r["series_id"] in wanted]
        missing = wanted - {r["series_id"] for r in rows}
        if missing:
            sys.exit(f"Not in {cfg['series_list']}: {sorted(missing)}")

    root = output_root(cfg.get("output_folder", "3_FRED"))
    raw = root / "raw"
    manifest = Manifest(root / "_manifest.json")
    log = root / "_download_log.csv"
    http = Http(cfg.get("requests_per_second", 1.5), cfg.get("retry_waits", [10, 30, 60, 120]))
    base, limit = cfg["api_base"], int(cfg.get("page_limit", 100000))

    counts, failed, t0 = {}, [], time.time()
    print(f"FRED: {len(rows)} series", flush=True)
    for i, r in enumerate(rows, 1):
        sid = r["series_id"].strip()
        want_vint = (r.get("vintages", "").strip().lower() == "yes") and not args.no_vintages
        try:
            meta = http.get_json(f"{base}/series", {"series_id": sid, "api_key": key,
                                                    "file_type": "json"})
            s = meta["seriess"][0]
            held = manifest.get(sid, {})
            have_files = (raw / "observations" / f"{sid}.json").exists() and \
                (not want_vint or (raw / "vintages" / f"{sid}.json").exists())
            unchanged = not args.force and have_files and held.get("last_updated") == s["last_updated"]
            docs_missing = [d for d in DOCS if not (raw / d / f"{sid}.json").exists()]
            if unchanged or docs_missing:
                for d in (DOCS if not unchanged else docs_missing):
                    doc = http.get_json(f"{base}/{DOCS[d]}", {"series_id": sid, "api_key": key,
                                                              "file_type": "json"})
                    atomic_write(raw / d / f"{sid}.json", json.dumps(doc))
            if unchanged:
                k = "unchanged (docs added)" if docs_missing else "unchanged"
                counts[k] = counts.get(k, 0) + 1
                continue

            obs = fetch_observations(http, base, key, sid, limit)
            if len(obs) > 1:      # very long daily series: keep one response-shaped file
                merged = dict(obs[0], observations=[o for pg in obs for o in pg["observations"]])
            else:
                merged = obs[0]
            atomic_write(raw / "series" / f"{sid}.json", json.dumps(meta))
            atomic_write(raw / "observations" / f"{sid}.json", json.dumps(merged))
            n_vint = None
            if want_vint:
                pages = fetch_observations(http, base, key, sid, limit, vintages=True)
                atomic_write(raw / "vintages" / f"{sid}.json", json.dumps({"pages": pages}))
                n_vint = sum(len(pg["observations"]) for pg in pages)

            action = "new" if not held else "updated"
            counts[action] = counts.get(action, 0) + 1
            n_obs = len(merged.get("observations", []))
            manifest.set(sid, {"last_updated": s["last_updated"], "observations": n_obs,
                               "vintage_rows": n_vint, "observation_end": s.get("observation_end"),
                               "downloaded_at": now_iso()})
            append_log(log, ["time", "series_id", "action", "observations", "vintage_rows",
                             "last_updated"],
                       [now_iso(), sid, action, n_obs, n_vint or "", s["last_updated"]])
            print(f"[{action}] {sid}: {n_obs:,} obs"
                  + (f", {n_vint:,} vintage rows" if n_vint is not None else "")
                  + f"  ({i}/{len(rows)})", flush=True)
        except (urllib.error.HTTPError, ConnectionError, KeyError, IndexError, ValueError) as e:
            print(f"[FAIL] {sid}: {redact(e)}", flush=True)
            failed.append(sid)

    print(f"\nFRED done in {(time.time() - t0) / 60:.1f} min: "
          + ", ".join(f"{v} {k}" for k, v in sorted(counts.items())))
    if failed:
        sys.exit(f"Failed ({len(failed)}): {failed}. Rerun to retry.")


if __name__ == "__main__":
    main()
