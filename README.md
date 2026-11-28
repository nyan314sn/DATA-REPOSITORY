# DATA-REPOSITORY

Downloads raw data from each source, cleans it, and builds datasets that other
projects consume.

## Layout

| Folder | What it holds | Config | Output |
|---|---|---|---|
| `0_Sharadar/` | Sharadar (Nasdaq Data Link) download | `config/0_Sharadar_config.yml` | `Output_Folder/0_Sharadar/raw/` (+ summary .xlsx in `Output_Folder/0_Sharadar/`) |
| `1_WRDS/` | WRDS download (Compustat, CRSP, IBES, Fama-French, ...) and, later, WRDS-specific cleaning | `config/1_WRDS_config.yml` | `Output_Folder/1_WRDS/raw/`, `staged/` |
| `9_Integrate/` | Cross-source links and research panels | | `Output_Folder/9_Integrate/` |
| `common/` | Shared helpers | | |

- One folder per data source, numbered in run order; cross-source work in `9_Integrate/`.
- `config/local_config.yml` holds shared paths; each source has its own config file.
- Raw data is stored exactly as delivered; cleaning happens in separate scripts.
- Credentials live in `.env` one directory above this repository (never committed).

## Running

- `run_Program.bat` (Windows) / `run_Program.sh` (Linux; `.run_wrapper.sh` adds a log file) — Sharadar download.
- WRDS: `python 1_WRDS/1-download_WRDS_data.py` in the `wrds_env` conda environment
  (`environment-wrds.yml`); `--check` previews changes, `--dry-run` shows the plan.
