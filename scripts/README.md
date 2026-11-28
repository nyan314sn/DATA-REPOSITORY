# scripts

All code. Data lives in `Output_Folder/` (raw downloads and `Processed/`), settings in `config/`.

| Folder | What | Writes to |
|---|---|---|
| `sources/<n>_<Source>/` | One folder per data source: the downloader (raw data and the source's own documentation), later its per-source cleaning | `Output_Folder/<n>_<Source>/raw/`; later `Output_Folder/Processed/sources/<n>_<Source>/` |
| `databases/<name>/` | Builds a finished database from cleaned sources (`north_america/`, `macro/`) | `Output_Folder/Processed/databases/<name>/` |
| `warehouse/` | Builds `warehouse.duckdb`: SQL views over the processed Parquet files | `Output_Folder/Processed/warehouse.duckdb` |
| `access/` | Read helpers for other projects (read-only) | nothing |
| `common/` | Shared helpers: paths, config, HTTP client, manifests, documentation downloads | |

Rules: per-source cleaning never mixes sources; databases read cleaned tables, never `raw/`.
Every script finds the repository root (the folder holding `config/local_config.yml`) by
searching upward, so it runs from any folder: `python scripts/sources/3_FRED/1-download_FRED.py`.
