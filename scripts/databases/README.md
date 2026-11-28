# databases

Each subfolder builds one finished database from cleaned source tables and writes it to
`Output_Folder/Processed/databases/<name>/`. Nothing is built yet.

- `north_america/` — the CRSP + Compustat company and security database
  (see `docs/North American database plan.md`)
- `macro/` — macro and market time series (FRED, EIA, NOAA, ...) in one standard shape
