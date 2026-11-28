# -*- coding: utf-8 -*-
"""Step 3 of 4: list every filing to download -> meta/filings_manifest.csv.

Reads each universe company's complete filing history from submissions.zip (the main
CIK##########.json holds recent filings; CIK##########-submissions-NNN.json files hold
older ones) and keeps the forms listed under `filings.forms` in the config.

Usage (from the repo root):
  python scripts/sources/2_EDGAR/3-build_manifest.py
"""
import json
import sys
import time
import zipfile

import pandas as pd

from edgar_common import load_config, output_dirs

FIELDS = ["accessionNumber", "filingDate", "reportDate", "acceptanceDateTime", "form",
          "primaryDocument", "size", "isXBRL"]


def main():
    shared, edgar = load_config()
    dirs = output_dirs(shared, edgar)
    forms = set(edgar["filings"]["forms"])
    start = edgar["filings"].get("start_date") or ""

    uni_path = dirs["meta"] / "universe.csv"
    if not uni_path.exists():
        sys.exit("meta/universe.csv missing: run scripts/sources/2_EDGAR/2-build_universe.py first.")
    ciks = set(pd.read_csv(uni_path, usecols=["cik"]).cik.astype(int))

    t0 = time.time()
    rows = []
    with zipfile.ZipFile(dirs["bulk"] / "submissions.zip") as z:
        names = [n for n in z.namelist() if n.startswith("CIK") and n.endswith(".json")
                 and int(n[3:13]) in ciks]
        print(f"reading {len(names):,} submission files for {len(ciks):,} companies ...", flush=True)
        for n in names:
            cik = int(n[3:13])
            d = json.loads(z.read(n))
            block = d if "-submissions-" in n else d.get("filings", {}).get("recent", {})
            cols = {f: block.get(f, []) for f in FIELDS}
            for i, form in enumerate(cols["form"]):
                if form in forms and cols["filingDate"][i] >= start:
                    rows.append([cik] + [cols[f][i] if i < len(cols[f]) else None for f in FIELDS])

    m = pd.DataFrame(rows, columns=["cik"] + FIELDS).rename(columns={
        "accessionNumber": "accession", "filingDate": "filed", "reportDate": "report_date",
        "acceptanceDateTime": "accepted", "primaryDocument": "primary_doc", "isXBRL": "is_xbrl"})
    m = m.drop_duplicates(["cik", "accession"]).sort_values(["cik", "filed", "accession"])
    out = dirs["meta"] / "filings_manifest.csv"
    m.to_csv(out, index=False)

    print(f"\nmanifest: {len(m):,} filings from {m.cik.nunique():,} companies, "
          f"{m.filed.min()} -> {m.filed.max()} ({time.time() - t0:.0f}s) -> {out}")
    print("by form:", m.form.value_counts().to_dict())
    print("by decade:", (m.filed.str[:3] + "0s").value_counts().sort_index().to_dict())
    print(f"no primary document listed (full .txt will be fetched instead): "
          f"{int(m.primary_doc.fillna('').eq('').sum()):,}")


if __name__ == "__main__":
    main()
