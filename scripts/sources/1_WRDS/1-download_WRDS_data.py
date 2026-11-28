# -*- coding: utf-8 -*-
"""
Pull research datasets from WRDS (Wharton Research Data Services) to Parquet.

Settings and datasets are defined in config/1_WRDS_config.yml (one section per
WRDS library); output_path comes from config/local_config.yml.
Files land in Output_Folder/1_WRDS/raw/<library>/.
Each dataset takes ONE of these forms:

  table: comp.funda            # whole table (SELECT * or `columns:`), optional `where:`
  partition_by_year: datadate  #   ...optionally split into one file per calendar year
                               #   of that date column -> <name>/<name>_YYYY.parquet
  table_pattern: comp.r_*      # every table matching the pattern -> <name>/<table>.parquet
  sql: SELECT ...              # custom query; %(start)s / %(end)s filled from config

Rows are streamed in chunks straight to Parquet, so wide/large tables never have
to fit in memory.

Updates are incremental. Every file is recorded in Output_Folder/1_WRDS/_manifest.json
with the WRDS table's "Updated" date and a server-side fingerprint (row count +
hash of all rows). On later runs a file is skipped if WRDS hasn't refreshed the
table, or if its fingerprint is unchanged; only new or changed files are pulled.
The previous version of a changed file is moved to raw/_archive/<its WRDS date>/ --
unless only identifier columns changed (current ticker/ISIN/name repeated on every
row; see `identifier_columns`), in which case the file is replaced without archiving.
Re-running after a failure resumes where it stopped. Pulls are logged in _pull_log.csv.

Every full run (not --check / --only) also saves WRDS's data dictionary, i.e. its own table
and column descriptions from the database catalog, to raw/_docs/<library>_tables.csv and
<library>_columns.csv (libraries: `dictionary_libraries` in the config, default = the
libraries pulled). A changed file's previous version is kept in raw/_docs/_archive/<date>/.

Credentials (never stored in the repo):
  - username: env var WRDS_USERNAME, e.g. in a .env file in this folder or a
    parent folder (or `wrds_username` in the YAML)
  - password: the `wrds` package reads ~/.pgpass (Linux/macOS; must be chmod 600)
    or %APPDATA%/postgresql/pgpass.conf (Windows). It is created the first time
    you run `wrds.Connection()` interactively and answer "y" to saving it.

Usage (from the repo root):
  python scripts/sources/1_WRDS/1-download_WRDS_data.py                          # all enabled datasets
  python scripts/sources/1_WRDS/1-download_WRDS_data.py --only comp              # one library
  python scripts/sources/1_WRDS/1-download_WRDS_data.py --only comp.funda --years 2024   # one test year
  python scripts/sources/1_WRDS/1-download_WRDS_data.py --check                  # what changed on WRDS, no download
  python scripts/sources/1_WRDS/1-download_WRDS_data.py --dry-run                # show the plan, no connection
  python scripts/sources/1_WRDS/1-download_WRDS_data.py --overwrite              # re-pull everything selected
  python scripts/sources/1_WRDS/1-download_WRDS_data.py --list-libraries         # explore what you can access
  python scripts/sources/1_WRDS/1-download_WRDS_data.py --list-tables comp
  python scripts/sources/1_WRDS/1-download_WRDS_data.py --dictionary-only        # only the data dictionary
"""
import argparse
import csv
import datetime as dt
import fnmatch
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import yaml
from dotenv import find_dotenv, load_dotenv

SCRIPT_DIR = Path(__file__).resolve().parent          # .../scripts/sources/1_WRDS
REPO_DIR = next(p for p in Path(__file__).resolve().parents
                if (p / "config" / "local_config.yml").exists())   # .../DATA-REPOSITORY

for _p in Path(__file__).resolve().parents:          # find scripts/ (it holds common/)
    if (_p / "common" / "repo.py").exists():
        sys.path.insert(0, str(_p))
        break
from common.repo import Manifest as DocsManifest, save_versioned  # noqa: E402

# Load the nearest .env searching upward from this script's folder, then the cwd.
load_dotenv(find_dotenv() or find_dotenv(usecwd=True))

# Postgres type -> Arrow type. Using the database's declared types (instead of
# inferring per chunk) keeps every chunk and every year file on one schema,
# even when a sparse column is entirely empty within a chunk.
# Raw layer = data as WRDS delivers it: dates/timestamps arrive as text
# ('2024-12-31') and are stored as text; parsing happens in the processing step.
# Any type not listed here (dates, timestamps, text) is stored as string.
PG_TO_ARROW = {
    "double precision": pa.float64(), "real": pa.float64(), "numeric": pa.float64(),
    "integer": pa.int64(), "bigint": pa.int64(), "smallint": pa.int64(),
    "boolean": pa.bool_(),
}


def resolve(path):
    """Resolve a config path; relative paths are anchored at the repo root."""
    p = Path(path)
    return (p if p.is_absolute() else REPO_DIR / p).resolve()


def parse_args():
    p = argparse.ArgumentParser(description="Download WRDS datasets to Parquet.")
    p.add_argument("--config", default=str(REPO_DIR / "config" / "local_config.yml"),
                   help="Shared settings (output_path).")
    p.add_argument("--wrds-config", default=str(REPO_DIR / "config" / "1_WRDS_config.yml"),
                   help="WRDS settings and datasets, one section per library.")
    p.add_argument("--only", nargs="*",
                   help="Libraries and/or datasets to run, e.g. `comp` or `comp.funda crsp.ccm_link`.")
    p.add_argument("--overwrite", action="store_true",
                   help="Re-pull selected files even if unchanged (old versions archived only if different).")
    p.add_argument("--years", nargs="*", type=int,
                   help="Only these years of partitioned datasets (e.g. --years 2024 2025).")
    p.add_argument("--check", action="store_true",
                   help="Connect and report which files are new/changed on WRDS; no download.")
    p.add_argument("--dry-run", action="store_true",
                   help="Print what would be pulled without connecting to WRDS.")
    p.add_argument("--list-libraries", action="store_true",
                   help="Print accessible WRDS libraries and exit.")
    p.add_argument("--list-tables", metavar="LIBRARY",
                   help="Print tables in a WRDS library (e.g. comp) and exit.")
    p.add_argument("--dictionary-only", action="store_true",
                   help="Only save the data dictionary (table/column descriptions) to raw/_docs/.")
    return p.parse_args()


# ---------------------------------------------------------------------------
# Planning: turn each dataset spec into a list of jobs (one job = one file)
# ---------------------------------------------------------------------------
def build_select(table, spec, extra_where=None):
    cols = spec.get("columns", "*")
    if isinstance(cols, list):
        cols = ", ".join(cols)
    where = [w for w in (spec.get("where"), extra_where) if w]
    sql = f"SELECT {cols} FROM {table}"
    return sql + (" WHERE " + " AND ".join(f"({w})" for w in where) if where else "")


def plan_jobs(name, spec, cfg, out_dir, db=None):
    """Return a list of dicts: {file, sql, params, table, year}."""
    if "sql" in spec:
        params = {"start": spec.get("start", cfg.get("start_date", "1900-01-01")),
                  "end": spec.get("end", cfg.get("end_date", "2099-12-31"))}
        return [dict(file=out_dir / f"{name}.parquet", sql=spec["sql"], params=params,
                     table=None, year=None)]

    if "table_pattern" in spec:
        lib, pat = spec["table_pattern"].split(".", 1)
        if db is None:  # dry run: can't expand without a connection
            return [dict(file=out_dir / name / "<each matching table>.parquet",
                         sql=f"SELECT * FROM {lib}.<{pat}>", params=None, table=None, year=None)]
        tables = sorted(t for t in db.list_tables(library=lib) if fnmatch.fnmatch(t, pat))
        return [dict(file=out_dir / name / f"{t}.parquet", sql=build_select(f"{lib}.{t}", spec),
                     params=None, table=f"{lib}.{t}", year=None) for t in tables]

    table = spec["table"]
    date_col = spec.get("partition_by_year")
    if not date_col:
        return [dict(file=out_dir / f"{name}.parquet", sql=build_select(table, spec),
                     params=None, table=table, year=None)]

    start, end = spec.get("start_year"), spec.get("end_year")
    if start is None or end is None:
        # Year range not fixed in the config: ask WRDS for the earliest/latest date
        # (with the dataset's own filter, so the range matches what gets pulled).
        if db is None:  # dry run: can't look it up without a connection
            return [dict(file=out_dir / name / f"{name}_<each year in WRDS>.parquet",
                         sql=build_select(table, spec, f"{date_col} in <year>"),
                         params=None, table=table, year="auto")]
        r = db.raw_sql(f"SELECT extract(year FROM min({date_col}))::int AS lo, "
                       f"extract(year FROM max({date_col}))::int AS hi "
                       f"FROM ({build_select(table, spec)}) t", return_iter=False).iloc[0]
        if str(r.lo) in ("None", "nan", "<NA>") or str(r.hi) in ("None", "nan", "<NA>"):
            return []  # empty table
        start = int(start if start is not None else r.lo)
        end = int(end if end is not None else r.hi)
    start, end = int(start), int(end)
    jobs = []
    for y in range(start, end + 1):
        cond = f"{date_col} >= '{y}-01-01' AND {date_col} < '{y + 1}-01-01'"
        jobs.append(dict(file=out_dir / name / f"{name}_{y}.parquet",
                         sql=build_select(table, spec, cond), params=None, table=table, year=y))
    if db is not None:
        # Rows with an empty date belong to no year: keep them in <name>_nodate.parquet
        # (only written if any exist), so splitting by year never drops data.
        jobs.append(dict(file=out_dir / name / f"{name}_nodate.parquet",
                         sql=build_select(table, spec, f"{date_col} IS NULL"),
                         params=None, table=table, year=None))
    return jobs


def selected(job, years=None):
    return not (years and job["year"] is not None and job["year"] not in years)


# ---------------------------------------------------------------------------
# Change detection
#   1. WRDS stamps each table description with "(Updated YYYY-MM-DD)". If that
#      date equals the one recorded at our last pull, the file is unchanged.
#   2. Otherwise compare a server-side fingerprint of the file's query
#      (row count + sum of per-row hashes) with the one recorded at our last
#      pull. Only two numbers cross the network; rows are pulled only if it
#      differs (new data, restatements, deletions).
# ---------------------------------------------------------------------------
UPDATED_RE = re.compile(r"Updated (\d{4}-\d{2}-\d{2})")


class Manifest:
    """What we hold locally: {relative file path: entry}, saved after every change."""

    def __init__(self, path):
        self.path = path
        self.data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

    def get(self, key):
        return self.data.get(key)

    def set(self, key, entry):
        self.data[key] = entry
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_name(self.path.name + ".tmp")
        tmp.write_text(json.dumps(self.data, indent=1, sort_keys=True), encoding="utf-8")
        os.replace(tmp, self.path)


def wrds_updated(db, table, cache):
    """The 'Updated YYYY-MM-DD' stamp in the WRDS table description (None if absent)."""
    if table is None:
        return None
    if table not in cache:
        d = db.raw_sql("SELECT obj_description(%(t)s::regclass, 'pg_class') AS d",
                       params={"t": table}, return_iter=False).d.iloc[0]
        m = UPDATED_RE.search(d if isinstance(d, str) else "")
        cache[table] = m.group(1) if m else None
    return cache[table]


_COLUMNS = {}


def query_columns(db, sql):
    """Column names a query returns (cached per table/column selection)."""
    key = sql.split(" WHERE ")[0]
    if key not in _COLUMNS:
        _COLUMNS[key] = list(db.raw_sql(f"SELECT * FROM ({sql}) q LIMIT 0",
                                        return_iter=False).columns)
    return _COLUMNS[key]


def fingerprint(db, job):
    """(rows, full fingerprint, core fingerprint), computed on the server in one query.

    The core fingerprint leaves out the job's identifier columns (current ticker,
    ISIN, name, ...), which Compustat repeats on every historical row. A change
    there alone re-pulls the file but does not archive the old copy."""
    ids = set(job.get("id_cols") or [])
    core = None
    if ids:
        cols = query_columns(db, job["sql"])
        kept = [c for c in cols if c not in ids]
        if len(kept) < len(cols):
            core = kept
    core_sql = ""
    if core:
        core_sql = (", sum(hashtext(row(" + ", ".join(f't."{c}"' for c in core)
                    + ")::text)::bigint)::text AS hc")
    r = db.raw_sql(f"SELECT count(*) AS n, sum(hashtext(t::text)::bigint)::text AS h{core_sql} "
                   f"FROM ({job['sql']}) t", params=job["params"], return_iter=False).iloc[0]
    h = r.h if isinstance(r.h, str) else ""
    hc = (r.hc if isinstance(r.hc, str) else "") if core else h
    return int(r.n), h, hc


def decide(db, job, entry, updated, overwrite):
    """Return (action, fp). action: new | forced | unchanged | same | changed."""
    have = entry is not None and (job["file"].exists() or entry.get("rows") == 0)
    if overwrite:
        return "forced", None
    if not have:
        return "new", None
    if updated and entry.get("wrds_updated") == updated:
        return "unchanged", None          # WRDS has not refreshed the table since our pull
    fp = fingerprint(db, job)
    if fp[:2] == (entry.get("rows"), entry.get("fingerprint")):
        return "same", fp                 # refreshed, but this file's rows are identical
    return "changed", fp


# ---------------------------------------------------------------------------
# Being a good citizen on a shared server: one connection, a short pause
# between files, and retry-with-backoff (plus reconnect) on transient errors.
# ---------------------------------------------------------------------------
class TransientError(RuntimeError):
    """A failure worth retrying, e.g. a row-count mismatch while WRDS is mid-update."""


def is_transient(e):
    """Connection drops / server hiccups: retry. SQL mistakes (bad column etc.): don't."""
    try:
        import sqlalchemy.exc as sa
        if isinstance(e, (sa.OperationalError, sa.InterfaceError)):
            return True
        if isinstance(e, sa.DBAPIError) and getattr(e, "connection_invalidated", False):
            return True
    except ImportError:
        pass
    try:
        import psycopg2
        if isinstance(e, (psycopg2.OperationalError, psycopg2.InterfaceError)):
            return True
    except ImportError:
        pass
    return isinstance(e, (TransientError, ConnectionError, TimeoutError))


class Session:
    """Holds the WRDS connection; runs work with retries, reconnecting after a failure."""

    def __init__(self, connect, retry_waits):
        self.connect, self.waits, self.db = connect, list(retry_waits), None

    def run(self, fn, label):
        for attempt in range(len(self.waits) + 1):
            try:
                if self.db is None:
                    self.db = self.connect()
                return fn(self.db)
            except Exception as e:
                if not is_transient(e) or attempt == len(self.waits):
                    raise
                wait = self.waits[attempt]
                print(f"\n[retry] {label}: {str(e).splitlines()[0][:120]}\n"
                      f"        waiting {wait}s, then reconnecting "
                      f"(attempt {attempt + 2} of {len(self.waits) + 1})")
                self.close()
                time.sleep(wait)

    def close(self):
        if self.db is not None:
            try:
                self.db.close()
            except Exception:
                pass
            self.db = None


# ---------------------------------------------------------------------------
# Execution
# ---------------------------------------------------------------------------
def arrow_schema(db, table, select_sql):
    """Build an Arrow schema from the database's column types (None if unknown)."""
    if table is None:
        return None
    lib, tbl = table.split(".", 1)
    info = db.raw_sql(
        "SELECT column_name, data_type FROM information_schema.columns "
        "WHERE table_schema = %(lib)s AND table_name = %(tbl)s ORDER BY ordinal_position",
        params={"lib": lib, "tbl": tbl}, return_iter=False)
    types = dict(zip(info.column_name, info.data_type))
    # Column order/subset of the actual query: run it with LIMIT 0.
    cols = list(db.raw_sql(f"SELECT * FROM ({select_sql}) q LIMIT 0", return_iter=False).columns)
    return pa.schema([(c, PG_TO_ARROW.get(types.get(c), pa.string())) for c in cols])


def archive(out_file, key, old, raw_dir):
    """Move the previous version to raw/_archive/<its WRDS vintage>/... before replacing it."""
    old = old or {}
    vintage = old.get("wrds_updated") or old.get("pulled_at", "")[:10] or "pre-manifest"
    dest = raw_dir / "_archive" / vintage / Path(key).relative_to("raw")
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(out_file), str(dest))
    return dest


def pull(db, job, key, label, chunksize, ctx):
    """Download one file, verify it against WRDS, archive the old version, record it."""
    out_file = job["file"]
    out_file.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_file.with_name(out_file.name + ".part")
    schema = arrow_schema(db, job["table"], job["sql"])
    t0, rows, writer = time.time(), 0, None
    try:
        for chunk in db.raw_sql(job["sql"], params=job["params"], chunksize=chunksize,
                                return_iter=True):
            if chunk.empty:
                continue
            if schema is not None:
                table = pa.Table.from_pandas(chunk, schema=schema, preserve_index=False)
            else:
                table = pa.Table.from_pandas(chunk, preserve_index=False)
            if writer is None:
                writer = pq.ParquetWriter(tmp, table.schema, compression="zstd")
            elif table.schema != writer.schema:
                table = table.cast(writer.schema, safe=False)
            writer.write_table(table)
            rows += len(chunk)
            print(f"  {label}: {rows:,} rows", end="\r", flush=True)
    finally:
        if writer is not None:
            writer.close()

    n, h, hc = fingerprint(db, job)       # also serves as the completeness check
    if ctx["verify"] and n != rows:
        tmp.unlink(missing_ok=True)
        raise TransientError(f"downloaded {rows} rows but WRDS reports {n}; nothing replaced")

    old = ctx["manifest"].get(key)
    archived = ""
    action = ctx["action"]
    existed = out_file.exists()
    full_changed = old is None or (old.get("rows"), old.get("fingerprint")) != (n, h)
    # Archive only if the data itself changed; old entries without a core
    # fingerprint are archived to be safe.
    core_changed = (old is None or old.get("core_fingerprint") is None
                    or (old.get("rows"), old.get("core_fingerprint")) != (n, hc))
    if existed and full_changed and core_changed:
        archived = archive(out_file, key, old, ctx["raw_dir"])
    elif existed and full_changed:
        action = "changed-ids"            # only identifier columns differ: no archive copy
    if writer is None:
        out_file.unlink(missing_ok=True)  # partition is (now) empty
    else:
        os.replace(tmp, out_file)

    now = dt.datetime.now().isoformat(timespec="seconds")
    ctx["manifest"].set(key, dict(rows=rows, fingerprint=h, core_fingerprint=hc,
                                  wrds_updated=ctx["updated"], pulled_at=now, checked_at=now))
    if rows == 0 and not archived and (old is None or old.get("rows") == 0):
        return                            # nothing there now or before (e.g. no undated rows)
    secs = time.time() - t0
    print(f"[{action}] {label}: {rows:,} rows ({secs:.0f}s)"
          + ("  (old version archived)" if archived else "") + " " * 10)
    log = ctx["log_path"]
    new_log = not log.exists()
    with open(log, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new_log:
            w.writerow(["pulled_at", "file", "action", "rows", "fingerprint", "wrds_updated",
                        "seconds", "archived_to"])
        w.writerow([now, key, action, rows, h, ctx["updated"] or "", f"{secs:.1f}",
                    str(archived)])


def load_datasets(wrds_config):
    """Every top-level key except `settings` is a library -> {"lib.name": spec}."""
    datasets = {}
    for lib, entries in wrds_config.items():
        if lib == "settings":
            continue
        for name, spec in (entries or {}).items():
            spec = dict(spec or {})
            spec["_lib"] = lib
            datasets[f"{lib}.{name}"] = spec
    return datasets


def select(datasets, only):
    if not only:
        return [k for k, s in datasets.items() if s.get("enabled", True)]
    keys = []
    for token in only:
        if token in datasets:                      # exact dataset: run even if disabled
            keys.append(token)
        else:                                      # library: its enabled datasets
            lib = [k for k, s in datasets.items()
                   if s["_lib"] == token and s.get("enabled", True)]
            if not lib:
                sys.exit(f"Unknown library/dataset: {token}. Defined: {list(datasets)}")
            keys += lib
    return list(dict.fromkeys(keys))


def source_library(spec):
    src = spec.get("table") or spec.get("table_pattern")
    return src.split(".", 1)[0] if src else None


# ---------------------------------------------------------------------------
# Data dictionary: WRDS's own table and column descriptions, read from the database
# catalog (two small queries per library) and saved as raw/_docs/<library>_tables.csv and
# <library>_columns.csv. A file is rewritten only when it changed; the previous version is
# kept in raw/_docs/_archive/<date>/. Table descriptions carry WRDS's "(Updated ...)" stamp,
# so the tables file changes whenever WRDS refreshes a table: that history is kept on purpose.
# ---------------------------------------------------------------------------
DICT_TABLES_SQL = """
SELECT c.relname AS table_name,
       CASE c.relkind WHEN 'v' THEN 'view' WHEN 'm' THEN 'materialized view' ELSE 'table' END AS kind,
       obj_description(c.oid, 'pg_class') AS description
FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = %(lib)s AND c.relkind IN ('r', 'v', 'm', 'f', 'p')
ORDER BY 1"""

DICT_COLUMNS_SQL = """
SELECT c.relname AS table_name, a.attnum AS pos, a.attname AS column_name,
       format_type(a.atttypid, a.atttypmod) AS dtype,
       col_description(c.oid, a.attnum) AS description
FROM pg_attribute a
JOIN pg_class c ON c.oid = a.attrelid
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = %(lib)s AND a.attnum > 0 AND NOT a.attisdropped
  AND c.relkind IN ('r', 'v', 'm', 'f', 'p')
ORDER BY 1, 2"""


def save_dictionary(db, libs, docs_dir, docs_manifest):
    counts = {}
    for lib in libs:
        for kind, sql in (("tables", DICT_TABLES_SQL), ("columns", DICT_COLUMNS_SQL)):
            df = db.raw_sql(sql, params={"lib": lib}, return_iter=False)
            if df.empty:
                print(f"   [dictionary] {lib}: no {kind} visible (no access, or not a schema)")
                continue
            name = f"{lib}_{kind}.csv"
            status = save_versioned(docs_dir / name, df.to_csv(index=False).encode("utf-8"),
                                    docs_manifest, f"_docs/{name}", meta={"rows": len(df)})
            counts[status] = counts.get(status, 0) + 1
            if status != "unchanged":
                print(f"[dictionary {status}] {name}: {len(df):,} rows")
    print("[dictionary] " + ", ".join(f"{v} {k}" for k, v in sorted(counts.items())))


def main():
    args = parse_args()
    with open(args.config, "r") as f:
        config = yaml.safe_load(f)
    with open(args.wrds_config, "r") as f:
        wrds_config = yaml.safe_load(f) or {}
    cfg = wrds_config.get("settings", {})
    out_root = resolve(config["output_path"]) / cfg.get("output_folder", "1_WRDS")
    raw_dir = out_root / "raw"

    datasets = load_datasets(wrds_config)
    keys = select(datasets, args.only)

    manifest = Manifest(out_root / "_manifest.json")

    def rel(job):  # manifest key: path relative to the 1_WRDS output folder, OS-independent
        return job["file"].relative_to(out_root).as_posix()

    def jobs_for(key, db=None):
        spec = datasets[key]
        jobs = plan_jobs(key.split(".", 1)[1], spec, cfg, raw_dir / spec["_lib"], db)
        # Identifier columns (excluded from the archive decision): per dataset, else the
        # settings default for year-split datasets, where they repeat on every row.
        default = cfg.get("identifier_columns", []) if spec.get("partition_by_year") else []
        for j in jobs:
            j["id_cols"] = spec.get("identifier_columns", default)
        return jobs

    if args.dry_run:
        for key in keys:
            jobs = jobs_for(key)
            todo = [j for j in jobs if selected(j, args.years)]
            have = sum(1 for j in todo if manifest.get(rel(j)) is not None)
            print(f"\n{key}: {len(todo)} file(s) selected; {len(todo) - have} new, "
                  f"{have} already held (checked against WRDS on a real run)")
            for j in todo[:2] + (todo[-1:] if len(todo) > 2 else []):
                print(f"  {j['file'].relative_to(out_root)}\n    {j['sql']}")
        return

    username = os.environ.get("WRDS_USERNAME") or cfg.get("wrds_username")
    if not username:
        sys.exit("Set WRDS_USERNAME env var (or wrds_username in the YAML).")

    import wrds  # imported here so --dry-run works without the package/connection
    pause = float(cfg.get("pause_seconds", 1))
    session = Session(lambda: wrds.Connection(wrds_username=username),
                      cfg.get("retry_waits", [30, 120, 300]))
    try:
        if args.list_libraries:
            print("\n".join(sorted(session.run(lambda db: db.list_libraries(), "list"))))
            return
        if args.list_tables:
            print("\n".join(session.run(lambda db: db.list_tables(library=args.list_tables), "list")))
            return

        libs = cfg.get("dictionary_libraries") or sorted(
            {source_library(s) for s in datasets.values() if source_library(s)})
        if args.dictionary_only:
            session.run(lambda db: save_dictionary(db, libs, raw_dir / "_docs",
                                                   DocsManifest(out_root / "_docs_manifest.json")),
                        "data dictionary")
            return

        out_root.mkdir(parents=True, exist_ok=True)
        log_path = out_root / "_pull_log.csv"
        verify = cfg.get("verify_counts", True)
        accessible = set(session.run(lambda db: db.list_libraries(), "list libraries"))
        updated_cache = {}
        failed, skipped = [], []
        for key in keys:
            spec = datasets[key]
            lib = source_library(spec)
            if lib and lib not in accessible:
                print(f"\n[no access] {key}: library '{lib}' is not in your WRDS subscription")
                skipped.append(key)
                continue
            chunksize = int(spec.get("chunksize", cfg.get("chunksize", 100_000)))
            try:
                jobs = session.run(lambda db: jobs_for(key, db), f"{key} (planning)")
            except Exception as e:
                print(f"[FAIL] {key}: could not plan: {e}")
                failed.append(key)
                continue
            todo = [j for j in jobs if selected(j, args.years)]
            print(f"\n== {key}: {len(todo)} file(s)")
            counts = {}
            for job in todo:
                label = f"{key} {job['year'] or job['file'].stem}"
                k = rel(job)
                def work(db, job=job, k=k, label=label):
                    updated = wrds_updated(db, job["table"], updated_cache)
                    action, fp = decide(db, job, manifest.get(k), updated, args.overwrite)
                    if action == "same" and not args.check:   # remember the newer stamp
                        e = dict(manifest.get(k))
                        e.update(wrds_updated=updated, core_fingerprint=fp[2],
                                 checked_at=dt.datetime.now().isoformat(timespec="seconds"))
                        manifest.set(k, e)
                    elif action not in ("unchanged", "same"):
                        if args.check:
                            print(f"  [{action}] {label}")
                        else:
                            pull(db, job, k, label, chunksize,
                                 dict(verify=verify, manifest=manifest, raw_dir=raw_dir,
                                      log_path=log_path, updated=updated, action=action))
                    return action

                try:
                    action = session.run(work, label)
                    counts[action] = counts.get(action, 0) + 1
                    if action != "unchanged" and pause:   # it queried WRDS: breathe
                        time.sleep(pause)
                except Exception as e:  # keep going; re-run later to resume
                    print(f"[FAIL] {label}: {str(e).splitlines()[0]}")
                    failed.append(label)
            print(f"   {key}: " + ", ".join(f"{v} {a}" for a, v in sorted(counts.items())))
        if not args.check and not args.only:
            try:
                session.run(lambda db: save_dictionary(db, libs, raw_dir / "_docs",
                                                       DocsManifest(out_root / "_docs_manifest.json")),
                            "data dictionary")
            except Exception as e:
                print(f"[FAIL] data dictionary: {str(e).splitlines()[0]}")
                failed.append("data dictionary")
        if skipped:
            print(f"\nSkipped (no access): {skipped}")
        if failed:
            sys.exit(f"\nFailed ({len(failed)}): {failed}\nRe-run the same command to retry.")
    finally:
        session.close()


if __name__ == "__main__":
    main()
