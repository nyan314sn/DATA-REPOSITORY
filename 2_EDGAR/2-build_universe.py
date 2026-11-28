# -*- coding: utf-8 -*-
"""Step 2 of 4: decide which companies' filings to download -> meta/universe.csv.

Standalone (SEC data only). A company (CIK) is in the universe if it is
  * listed now:     its SEC "exchanges" include one of `sec_listed_exchanges`, or
  * ever listed:    it has filed a form that only exchange-listed companies file
                    (`listing_evidence_forms`: registration on an exchange, 8-A12B;
                    removal from an exchange, 25 / 25-NSE; successor listing, 8-K12B).
SEC records only a company's *current* exchange; the listing/delisting forms are what
keep delisted companies in the universe (no survivorship bias).

SEC data cannot see listings that ended before ~2005 (they predate electronic exchange
registrations and delisting notices), so with `use_crsp_history: true` every CIK CRSP
shows on a US exchange is added, via the 1_WRDS files. Without those files the script
still runs on the SEC rule alone and warns. When they exist it also reports how much of
CRSP's listed set the SEC rule covers on its own.

Usage (from the repo root):
  python 2_EDGAR/2-build_universe.py
"""
import json
import sys
import time
import zipfile

import pandas as pd

from edgar_common import REPO_DIR, load_config, output_dirs


def crsp_listed_ciks(shared, uni):
    """{cik: (first_listed, last_listed, gvkeys)} from CRSP listing history, or None."""
    raw = (REPO_DIR / shared["output_path"]).resolve() / "1_WRDS" / "raw"
    files = {"si": raw / "crsp" / "security_info.parquet", "link": raw / "crsp" / "ccm_link.parquet",
             "co": raw / "comp" / "company.parquet"}
    if not all(f.exists() for f in files.values()):
        return None
    si = pd.read_parquet(files["si"], columns=["permno", "primaryexch", "secinfostartdt", "secinfoenddt"])
    si = si[si.primaryexch.isin(uni.get("crsp_listed_exchanges", ["N", "A", "Q", "R", "B", "I"]))]
    spells = si.groupby("permno").agg(first=("secinfostartdt", "min"), last=("secinfoenddt", "max"))
    link = pd.read_parquet(files["link"], columns=["gvkey", "lpermno"]).dropna().drop_duplicates()
    link["lpermno"] = link.lpermno.astype("int64")
    co = pd.read_parquet(files["co"], columns=["gvkey", "cik"]).dropna()
    co["cik"] = pd.to_numeric(co.cik, errors="coerce").astype("Int64")
    m = spells.reset_index().merge(link, left_on="permno", right_on="lpermno").merge(co.dropna(), on="gvkey")
    g = m.groupby("cik").agg(first=("first", "min"), last=("last", "max"),
                             gvkeys=("gvkey", lambda s: "|".join(sorted(set(s)))))
    return {int(c): (r["first"], r["last"], r["gvkeys"]) for c, r in g.iterrows()}


def main():
    shared, edgar = load_config()
    dirs = output_dirs(shared, edgar)
    uni = edgar["universe"]
    listed_set = set(uni["sec_listed_exchanges"])
    evidence_forms = set(uni.get("listing_evidence_forms") or [])
    exclude_sic = {str(s) for s in (uni.get("exclude_sic") or [])}

    sub_path = dirs["bulk"] / "submissions.zip"
    if not sub_path.exists():
        sys.exit("submissions.zip missing: run 2_EDGAR/1-download_bulk.py first.")

    # Pass 1: every submission file -> listed now? / first listing-evidence filing
    t0 = time.time()
    listed_now, evidence = set(), {}           # evidence: cik -> (first date, forms seen)
    with zipfile.ZipFile(sub_path) as z:
        names = [n for n in z.namelist() if n.startswith("CIK") and n.endswith(".json")]
        print(f"pass 1: scanning {len(names):,} submission files for listing evidence ...", flush=True)
        for i, n in enumerate(names, 1):
            if i % 250_000 == 0:
                print(f"   {i:,} read", flush=True)
            d = json.loads(z.read(n))
            cik = int(n[3:13])
            if "-submissions-" in n:
                block = d
            else:
                block = d.get("filings", {}).get("recent", {})
                if any(e in listed_set for e in (d.get("exchanges") or []) if e):
                    listed_now.add(cik)
            for f, date in zip(block.get("form", []), block.get("filingDate", [])):
                if f in evidence_forms:
                    first, seen = evidence.get(cik, (date, set()))
                    seen.add(f)
                    evidence[cik] = (min(first, date), seen)

        crsp = crsp_listed_ciks(shared, uni)
        use_crsp = bool(uni.get("use_crsp_history")) and crsp is not None
        if uni.get("use_crsp_history") and crsp is None:
            print("[warn] use_crsp_history is on but the 1_WRDS files are missing: using the SEC rule "
                  "alone, which misses most companies delisted before ~2005. Run 1_WRDS, then rerun "
                  "this step to fill the gap.")
        selected = listed_now | set(evidence) | (set(crsp) if use_crsp else set())

        # Pass 2: company details for the selected CIKs
        rows = []
        for n in names:
            if "-submissions-" in n or int(n[3:13]) not in selected:
                continue
            d = json.loads(z.read(n))
            cik = int(n[3:13])
            ev = evidence.get(cik)
            c = crsp.get(cik) if crsp else None
            rows.append({
                "cik": cik, "name": d.get("name", ""), "entity_type": d.get("entityType", ""),
                "sic": str(d.get("sic") or ""), "sic_description": d.get("sicDescription", ""),
                "tickers": "|".join(str(t) for t in (d.get("tickers") or []) if t),
                "exchanges": "|".join(e for e in (d.get("exchanges") or []) if e),
                "category": d.get("category", ""),
                "state_of_incorporation": d.get("stateOfIncorporation", ""),
                "fiscal_year_end": d.get("fiscalYearEnd", ""),
                "listed_now": cik in listed_now,
                "listing_evidence": "|".join(sorted(ev[1])) if ev else "",
                "first_listing_evidence": ev[0] if ev else None,
                "listed_crsp": c is not None,
                "crsp_first_listed": c[0] if c else None, "crsp_last_listed": c[1] if c else None,
                "gvkeys": c[2] if c else "",
            })

    u = pd.DataFrame(rows)
    if exclude_sic:
        u = u[~u.sic.isin(exclude_sic)]
    u = u.sort_values("cik")
    out = dirs["meta"] / "universe.csv"
    u.to_csv(out, index=False)
    has_ev = u.listing_evidence.ne("")
    print(f"\nuniverse: {len(u):,} companies ({time.time() - t0:.0f}s) -> {out}")
    print(f"  listed now (SEC exchanges):           {int(u.listed_now.sum()):,}")
    print(f"  with listing/delisting filings:       {int(has_ev.sum()):,}")
    print(f"  only via those filings (not listed now): {int((has_ev & ~u.listed_now).sum()):,}")
    if use_crsp:
        print(f"  added only by CRSP history:           "
              f"{int((u.listed_crsp & ~u.listed_now & ~has_ev).sum()):,}")

    if crsp is not None:  # report coverage against CRSP's listing history (information only)
        filers = set(pd.read_csv(dirs["meta"] / "filings_manifest.csv", usecols=["cik"]).cik) \
            if (dirs["meta"] / "filings_manifest.csv").exists() else None
        sec_rule = listed_now | set(evidence)
        crsp_on_edgar = {c for c in crsp if filers is None or c in filers}
        got = crsp_on_edgar & sec_rule
        print(f"\ncheck against CRSP (1_WRDS files): CRSP-listed CIKs"
              + (" with 10-K/10-Q filings on EDGAR" if filers is not None else "")
              + f": {len(crsp_on_edgar):,}; SEC rule finds {len(got):,} "
              f"({100 * len(got) / max(len(crsp_on_edgar), 1):.1f}%)")


if __name__ == "__main__":
    main()
