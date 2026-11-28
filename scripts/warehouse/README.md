# warehouse

Builds `Output_Folder/Processed/warehouse.duckdb`: a DuckDB file that holds only views over the
processed Parquet files, so other projects can query everything with SQL (opened read-only).

- `views/*.sql` — one file per view (tracked in git, reviewed like code)
- `build_warehouse.py` — (later) recreates the DuckDB file from `views/` and writes the table
  catalog `Output_Folder/Processed/README.md`

Nothing is built yet.
