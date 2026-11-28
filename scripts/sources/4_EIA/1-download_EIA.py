# -*- coding: utf-8 -*-
"""Download EIA series to Output_Folder/4_EIA/raw/<series id>.json.

Each file holds the API v2 responses exactly as delivered: {"pages": [<response>, ...]}
(EIA returns at most 5,000 rows per request). EIA has no per-series "last updated" stamp,
so every series is fetched; a file is rewritten only when its data changed. For series
flagged `archive: yes` in config/4_EIA_series.csv (STEO) the previous file is first moved to
raw/_archive/<date it was downloaded>/, keeping every monthly forecast release.
The API key is blanked out of the request echo EIA includes in each response.

Documentation, in raw/_docs/ (a changed file's previous version goes to _docs/_archive/):
  series_requests.json        each series' API route and facets (EIA's request echo)
  routes/<route>.json         each route's metadata: description, frequencies, facets,
                              data columns and their units
Downloads are logged to _download_log.csv; a failed series is reported and the run continues.

Usage (from the repo root):
  python scripts/sources/4_EIA/1-download_EIA.py                      # all series
  python scripts/sources/4_EIA/1-download_EIA.py --only PET.RWTC.D    # some series
"""
import argparse
import hashlib
import json
import shutil
import sys
import time
import urllib.error
from pathlib import Path

for _p in Path(__file__).resolve().parents:          # find scripts/ (it holds common/)
    if (_p / "common" / "repo.py").exists():
        sys.path.insert(0, str(_p))
        break
from common.repo import (Http, Manifest, append_log, atomic_write, config_path, env,  # noqa: E402
                         fetch_docs, load_yaml, now_iso, output_root, read_list, redact,
                         save_versioned)


def data_hash(pages):
    rows = sorted(json.dumps(r, sort_keys=True) for pg in pages for r in pg["response"]["data"])
    return hashlib.sha256("\n".join(rows).encode()).hexdigest()


def main():
    p = argparse.ArgumentParser(description="Download EIA series.")
    p.add_argument("--only", nargs="*", help="Series IDs (default: the whole list).")
    args = p.parse_args()

    cfg = load_yaml("4_EIA_config.yml")["settings"]
    key = env(cfg.get("api_key_env", "EIA_API_KEY"),
              hint="Free key: https://www.eia.gov/opendata/register.php")
    rows = read_list(config_path(cfg["series_list"]))
    if args.only:
        rows = [r for r in rows if r["series_id"] in set(args.only)]
        if not rows:
            sys.exit(f"None of {args.only} is in {cfg['series_list']}")

    root = output_root(cfg.get("output_folder", "4_EIA"))
    raw = root / "raw"
    manifest = Manifest(root / "_manifest.json")
    log = root / "_download_log.csv"
    http = Http(cfg.get("requests_per_second", 2), cfg.get("retry_waits", [10, 30, 60, 120]))
    base, length = cfg["api_base"], int(cfg.get("page_length", 5000))

    counts, failed, t0 = {}, [], time.time()
    routes, requests_seen = set(), {}
    print(f"EIA: {len(rows)} series", flush=True)
    for i, r in enumerate(rows, 1):
        sid = r["series_id"].strip()
        try:
            pages, offset = [], 0
            while True:
                pg = http.get_json(f"{base}/seriesid/{sid}",
                                   {"api_key": key, "offset": offset, "length": length})
                pages.append(pg)
                n = len(pg["response"]["data"])
                offset += n
                if n == 0 or offset >= int(pg["response"].get("total") or 0):
                    break
            # keep EIA's request echo (it names the route and facets) but blank the API key
            pages = json.loads(json.dumps(pages).replace(key, "***"))
            req = pages[0].get("request") or {}
            requests_seen[sid] = req
            if req.get("route"):
                routes.add(req["route"])
            h = data_hash(pages)
            held = manifest.get(sid, {})
            dest = raw / f"{sid}.json"
            if dest.exists() and held.get("hash") == h:
                counts["unchanged"] = counts.get("unchanged", 0) + 1
                continue
            archived = ""
            if dest.exists() and r.get("archive", "").strip().lower() == "yes":
                vintage = (held.get("downloaded_at") or now_iso())[:10]
                arch = raw / "_archive" / vintage / dest.name
                arch.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(dest), str(arch))
                archived = str(arch.relative_to(root))
            atomic_write(dest, json.dumps({"pages": pages}))
            rows_n = sum(len(pg["response"]["data"]) for pg in pages)
            action = "new" if not held else "updated"
            counts[action] = counts.get(action, 0) + 1
            manifest.set(sid, {"hash": h, "rows": rows_n, "downloaded_at": now_iso()})
            append_log(log, ["time", "series_id", "action", "rows", "archived_to"],
                       [now_iso(), sid, action, rows_n, archived])
            print(f"[{action}] {sid}: {rows_n:,} rows" + ("  (old version archived)" if archived else "")
                  + f"  ({i}/{len(rows)})", flush=True)
        except (urllib.error.HTTPError, ConnectionError, KeyError, ValueError) as e:
            print(f"[FAIL] {sid}: {redact(e)}", flush=True)
            failed.append(sid)

    print(f"\nEIA done in {(time.time() - t0) / 60:.1f} min: "
          + ", ".join(f"{v} {k}" for k, v in sorted(counts.items())))

    # Documentation: which API route and facets each series comes from, each route's own
    # metadata (description, frequencies, facets, data columns with units), and any pages
    # listed under `docs:` in the config.
    docs_dir = raw / "_docs"
    if requests_seen and not args.only:
        save_versioned(docs_dir / "series_requests.json",
                       json.dumps(requests_seen, indent=1, sort_keys=True).encode(),
                       manifest, "_docs/series_requests.json")
    docs = [{"name": f"route {rt}", "url": f"{base}/{rt}?api_key={key}",
             "file": f"routes/{rt.replace('/', '__')}.json"} for rt in sorted(routes)]
    docs += load_yaml("4_EIA_config.yml").get("docs") or []
    failed += fetch_docs(http, docs_dir, docs, manifest, secrets=[key])
    if failed:
        sys.exit(f"Failed ({len(failed)}): {failed}. Rerun to retry.")


if __name__ == "__main__":
    main()
