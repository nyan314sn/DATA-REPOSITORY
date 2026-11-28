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
shows on a US exchange is added:
  * 1_WRDS files present: the CRSP history is read from them and used, and the kept copy
    Input_Folder/2_EDGAR/crsp_listed_ciks.csv is updated if anything changed. The copy
    only grows: a company already in it is never dropped.
  * 1_WRDS files missing (e.g. after WRDS access ends): the kept copy is used.
That gap is fixed history and everything from now on (new listings, delistings) is
visible in SEC data, so either way the universe has no gap and the filings are
survivorship-free. With neither the files nor the copy, the script runs on the SEC rule
alone and warns. When CRSP data is available it also reports how much of CRSP's listed
set the SEC rule covers on its own.

Usage (from the repo root):
  python scripts/sources/2_EDGAR/2-build_universe.py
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


COPY_COLUMNS = ["cik", "crsp_first_listed", "crsp_last_listed", "gvkeys"]


def copy_path(shared):
    """Input_Folder/2_EDGAR/crsp_listed_ciks.csv: kept data, not regenerated output."""
    inp = shared.get("input_path", "Input_Folder/")
    return (REPO_DIR / inp).resolve() / "2_EDGAR" / "crsp_listed_ciks.csv"


def load_copy(path):
    """{cik: (first, last, gvkeys)} from the kept copy, or None."""
    if not path.exists():
        return None
    df = pd.read_csv(path, dtype={"gvkeys": str, "crsp_first_listed": str, "crsp_last_listed": str})
    df = df.astype(object).where(df.notna(), None)
    return {int(r.cik): (r.crsp_first_listed, r.crsp_last_listed, r.gvkeys or "")
            for r in df.itertuples(index=False)}


def update_copy(crsp, path):
    """Merge fresh CRSP history into the kept copy: refresh known CIKs, add new ones, never
    drop one. Writes only if something changed. Returns a short description."""
    old = load_copy(path) or {}
    merged = dict(old)
    merged.update(crsp)
    if merged == old:
        return "kept copy already up to date"
    path.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame([(c, *v) for c, v in sorted(merged.items())], columns=COPY_COLUMNS)
    tmp = path.with_name(path.name + ".tmp")
    df.to_csv(tmp, index=False)
    tmp.replace(path)
    added = len(set(merged) - set(old))
    kept_only = len(set(old) - set(crsp))
    info = {"updated_at": time.strftime("%Y-%m-%dT%H:%M:%S"), "ciks": len(df),
            "source": "1_WRDS raw files: crsp/security_info, crsp/ccm_link, comp/company",
            "note": "Kept data (tracked in git): grows only, never regenerate from scratch."}
    path.with_name(path.name + ".info.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    return (f"kept copy updated: {added:,} CIKs added, {len(df):,} in total"
            + (f" ({kept_only:,} kept from earlier pulls)" if kept_only else ""))


def crsp_history(shared, uni):
    """CRSP listing history: from the 1_WRDS files (updating the kept copy), else from the
    kept copy, else None. Returns (dict or None, description of the source)."""
    path = copy_path(shared)
    crsp = crsp_listed_ciks(shared, uni)
    if crsp is not None:
        note = update_copy(crsp, path)
        # use the merged copy, so a CIK never drops out of the universe
        return load_copy(path), f"1_WRDS files; {note} ({path})"
    copy = load_copy(path)
    if copy is not None:
        info = path.with_name(path.name + ".info.json")
        when = json.loads(info.read_text(encoding="utf-8")).get("updated_at") if info.exists() else "?"
        return copy, f"kept copy {path} (last updated {when}; 1_WRDS files not found)"
    return None, None


def main():
    shared, edgar = load_config()
    dirs = output_dirs(shared, edgar)
    uni = edgar["universe"]
    listed_set = set(uni["sec_listed_exchanges"])
    evidence_forms = set(uni.get("listing_evidence_forms") or [])
    exclude_sic = {str(s) for s in (uni.get("exclude_sic") or [])}

    sub_path = dirs["bulk"] / "submissions.zip"
    if not sub_path.exists():
        sys.exit("submissions.zip missing: run scripts/sources/2_EDGAR/1-download_bulk.py first.")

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

        crsp, crsp_source = crsp_history(shared, uni)
        use_crsp = bool(uni.get("use_crsp_history")) and crsp is not None
        if use_crsp:
            print(f"CRSP listing history: {len(crsp):,} CIKs from {crsp_source}")
        elif uni.get("use_crsp_history"):
            print("[warn] use_crsp_history is on but neither the 1_WRDS files nor the kept copy "
                  f"({copy_path(shared)}) exist: using the SEC rule alone, which misses most "
                  "companies delisted before ~2005. Run 1_WRDS once, then rerun this step.")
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
        print(f"\ncheck against CRSP listing history: CRSP-listed CIKs"
              + (" with 10-K/10-Q filings on EDGAR" if filers is not None else "")
              + f": {len(crsp_on_edgar):,}; SEC rule finds {len(got):,} "
              f"({100 * len(got) / max(len(crsp_on_edgar), 1):.1f}%)")


if __name__ == "__main__":
    main()
