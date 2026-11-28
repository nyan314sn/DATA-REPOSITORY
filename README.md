# DATA-REPOSITORY

Downloads raw data from each source, cleans it, and builds databases that other
projects consume.

## Layout

```
DATA-REPOSITORY/
  scripts/            all code (see scripts/README.md)
    sources/          one folder per data source: downloader, later its per-source cleaning
    databases/        builds finished databases (north_america/, macro/)
    warehouse/        builds warehouse.duckdb (SQL views over processed data)
    access/           read helpers for other projects
    common/           shared helpers
  config/             settings and series lists, one file per source
  docs/               plans and notes (North American database plan, cash-flow driver notes)
  Input_Folder/       data we keep and never regenerate (tracked parts only)
  Output_Folder/      data (not in git)
    <n>_<Source>/raw/ raw downloads, as delivered, with the source's documentation in raw/_docs/
    Processed/        processed data and warehouse.duckdb: what other projects read
  update_all.py       the one command that updates every source
```

## Sources

| Source | Code | Config | Raw output |
|---|---|---|---|
| Sharadar (Nasdaq Data Link) | `scripts/sources/0_Sharadar/` | `config/0_Sharadar_config.yml` | `Output_Folder/0_Sharadar/raw/` (+ summary .xlsx in `Output_Folder/0_Sharadar/`) |
| WRDS: Compustat, CRSP, IBES, Fama-French, and the WRDS data dictionary | `scripts/sources/1_WRDS/` | `config/1_WRDS_config.yml` | `Output_Folder/1_WRDS/raw/` (incl. `_docs/`, `_archive/`) |
| SEC EDGAR: bulk files, universe of US-listed companies incl. delisted, 10-K/10-Q/20-F/40-F filings | `scripts/sources/2_EDGAR/` | `config/2_EDGAR_config.yml` | `Output_Folder/2_EDGAR/raw/` (`bulk/`, `filings/`, `_docs/`), `meta/` |
| FRED: 208 series, ALFRED vintages for revised series | `scripts/sources/3_FRED/` | `config/3_FRED_config.yml`, `config/3_FRED_series.csv` | `Output_Folder/3_FRED/raw/` |
| EIA: energy series (API v2), every STEO release archived | `scripts/sources/4_EIA/` | `config/4_EIA_config.yml`, `config/4_EIA_series.csv` | `Output_Folder/4_EIA/raw/` |
| CFTC Commitments of Traders, all markets | `scripts/sources/5_CFTC/` | `config/5_CFTC_config.yml`, `config/5_CFTC_markets.csv` | `Output_Folder/5_CFTC/raw/` |
| Free files: NOAA degree days, FDA Orange Book, WSTS chip sales, Manheim index | `scripts/sources/6_Free_Files/` | `config/6_Free_Files_config.yml` | `Output_Folder/6_Free_Files/raw/` |

## Conventions

- Raw data is stored exactly as delivered (`raw/`). Processing writes to `Output_Folder/Processed/`
  (`config/local_config.yml`: `processed_path`). Other projects read `Processed/`, never `raw/`.
- Every downloader also saves the source's own documentation (data dictionaries, field
  definitions, methodology, API formats) as delivered to `raw/_docs/` on each run; a changed
  document's previous version is kept in `raw/_docs/_archive/<date>/`. FRED keeps it per
  series (`raw/series*/`); Sharadar's indicator descriptions come with its download.
- `config/local_config.yml` holds shared paths; each source has its own config file. Lists of
  series to pull (parameters) live in `config/`; data we keep lives in `Input_Folder/`.
- Scripts find the repository root by searching upward for `config/local_config.yml`, so they
  run from any folder.
- Credentials live in `.env` one directory above this repository (never committed):
  `WRDS_USERNAME`, `NASDAQ_API_KEY`, `SEC_USER_AGENT`, `FRED_API_KEY`, `EIA_API_KEY`.
- `Input_Folder/` holds data we keep and never regenerate from scratch, e.g.
  `Input_Folder/2_EDGAR/crsp_listed_ciks.csv` (CRSP listing history that keeps the EDGAR
  universe survivorship-free after WRDS access ends); tracked in git as a backup.
- Not rebuildable once WRDS access ends: `Output_Folder/1_WRDS/raw/` (incl. `_archive/`) and
  the `Input_Folder` copy above. Back these up to a second location. The same goes for
  `Output_Folder/4_EIA/raw/_archive/` (past STEO forecasts) and the dated FDA Orange Book
  snapshots in `Output_Folder/6_Free_Files/raw/`: the sources do not keep old editions.

## Running

Everything runs with plain Python in one conda environment, `data_repo_env`
(`conda env create -f environment.yml`, or `conda env update -f environment.yml` after changes):

```
python update_all.py                     # download / update the raw data of every source
python update_all.py --only fred eia
python update_all.py --skip sharadar edgar
python update_all.py --list
```

Each script also runs on its own with no arguments, e.g.
`python scripts/sources/3_FRED/1-download_FRED.py`. All downloads are incremental: a rerun
fetches only what changed and resumes after a failure. Steps by source:

- Sharadar: `scripts/sources/0_Sharadar/0-download_Sharadar_data_api.py`
  (`run_Program.bat` / `run_Program.sh` are the older wrappers for the same script).
- WRDS: `scripts/sources/1_WRDS/1-download_WRDS_data.py` (`--check` previews changes,
  `--dry-run` shows the plan, `--dictionary-only` refreshes just the data dictionary).
- EDGAR: `scripts/sources/2_EDGAR/1-download_bulk.py`, `2-build_universe.py`,
  `3-build_manifest.py`, `4-download_filings.py` (needs `SEC_USER_AGENT`).
- FRED, EIA, CFTC, free files: `1-download_*.py` in each folder.

## Plans

- `docs/North American database plan.md` — the CRSP + Compustat database (next work)
- `docs/Cash flow driver series.md`, `docs/Cash flow driver coverage.md` — macro and industry
  drivers, and what the downloads cover
