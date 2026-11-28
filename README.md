# DATA-REPOSITORY

Downloads raw data from each source, cleans it, and builds datasets that other
projects consume.

## Layout

| Folder | What it holds | Config | Output |
|---|---|---|---|
| `0_Sharadar/` | Sharadar (Nasdaq Data Link) download | `config/0_Sharadar_config.yml` | `Output_Folder/0_Sharadar/raw/` (+ summary .xlsx in `Output_Folder/0_Sharadar/`) |
| `1_WRDS/` | WRDS download (Compustat, CRSP, IBES, Fama-French, ...) and, later, WRDS-specific cleaning | `config/1_WRDS_config.yml` | `Output_Folder/1_WRDS/raw/`, `staged/` |
| `2_EDGAR/` | SEC EDGAR: bulk files (submissions, XBRL company facts), universe of all US-listed companies incl. delisted, 10-K/10-Q/20-F/40-F filings | `config/2_EDGAR_config.yml` | `Output_Folder/2_EDGAR/raw/` (`bulk/`, `filings/`), `meta/` |
| `9_Integrate/` | Cross-source links and research panels | | `Output_Folder/9_Integrate/` |
| `common/` | Shared helpers | | |

- One folder per data source, numbered in run order; cross-source work in `9_Integrate/`.
- `config/local_config.yml` holds shared paths; each source has its own config file.
- Raw data is stored exactly as delivered; cleaning happens in separate scripts.
- Credentials live in `.env` one directory above this repository (never committed).
- `Input_Folder/` holds data we keep and never regenerate from scratch, e.g.
  `Input_Folder/2_EDGAR/crsp_listed_ciks.csv` (CRSP listing history that keeps the EDGAR
  universe survivorship-free after WRDS access ends); tracked in git as a backup.
- Not rebuildable once WRDS access ends: `Output_Folder/1_WRDS/raw/` (incl. `_archive/`) and
  the `Input_Folder` copy above. Back these up to a second location.

## Running

- `run_Program.bat` (Windows) / `run_Program.sh` (Linux; `.run_wrapper.sh` adds a log file) — Sharadar download.
- EDGAR: `python 2_EDGAR/1-download_bulk.py`, then `2-build_universe.py`, `3-build_manifest.py`, `4-download_filings.py` (needs `SEC_USER_AGENT` in `.env`).
- WRDS: `python 1_WRDS/1-download_WRDS_data.py` in the `data_repo_env` conda environment
  (`environment.yml`); `--check` previews changes, `--dry-run` shows the plan.
