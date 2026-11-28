# CLAUDE.md

Guidance for Claude Code sessions in this repository. Read `README.md` for the layout and
`docs/North American database plan.md` for the database design and its decision log.

## Working preferences

- **Ask before running WRDS queries.** Answer questions and plans from what is already known.
  Run WRDS pulls or large analysis scripts only when asked, or after proposing them and getting
  a yes. Use the smallest evidence that answers the question.
- **When getting oriented, read scripts, configs and folder listings, not data.** Don't open data
  files or size-scan `Output_Folder/` (tens of GB) unless asked. WRDS's data dictionary in
  `Output_Folder/1_WRDS/raw/_docs/` is documentation and fine to read.
- **Raw data is stored exactly as delivered.** Download scripts only fetch, verify and store (e.g.
  WRDS dates stay text). Parsing, typing, cleaning and merging belong in processing scripts.
- **Every downloader also saves the source's own documentation** (data dictionary, field
  definitions, methodology, API format pages) to `raw/_docs/`, versioned, as part of the download
  run. Use `fetch_docs` / `save_versioned` in `scripts/common/repo.py`; list doc URLs under `docs:`
  in the source's config. Any new source must do the same.
- **Daily over monthly.** If the daily version of a dataset is pulled, don't also pull the monthly
  one; monthly is derived in processing. Flag genuine exceptions (monthly history starting earlier,
  or monthly values not derivable from daily, e.g. Fama-French monthly factors).
- **WRDS licences are not a concern** for deciding what goes in git; judge by size and usefulness.
- **Scripts must run as plain Python** (`python <script>.py`, no required arguments);
  `python update_all.py` runs every raw download.
- **Don't build processing or cross-source work ahead of the agreed plan.** Raw downloads are in
  place; the North American database is designed but not built. Build its steps (plan section 8)
  in order and only when asked.

## North American database (agreed design, not yet built)

- Columns are exactly Compustat North America (`funda`, `fundq`) and CRSP; no other items.
  Compustat Global and Sharadar are out of scope for it.
- Provider-neutral: our own IDs, sources plug in through adapters (plan section 6.7), and every
  value records `source` and `available_date`.
- ID format: `<ticker at introduction>-<year of first trading>-<4-character code>`, the code
  calculated from the origin key (reproducible), `NONE` when no ticker is known. Securities follow
  CRSP identity, companies follow Compustat (`gvkey`); corporate events are dated records, never ID
  changes (plan section 6.1).
- If WRDS access ends: a replacement price vendor (run in parallel first) replaces CRSP/`secd`
  prices, and SEC filings keep Compustat items filled where the extraction loop proves it (plan
  sections 6.5, 6.6, 8.1).
- Code goes in `scripts/databases/north_america/`; output in
  `Output_Folder/Processed/databases/north_america/`; SQL views in `scripts/warehouse/`.

## Environment

- One conda environment for everything: `data_repo_env` (`environment.yml`; create with
  `conda env create -f environment.yml`, refresh with `conda env update -f environment.yml`).
  `run_Program.*` use it too. The Sharadar browser fallback also needs Google Chrome installed.
- Credentials live in `.env` one folder above the repository (never committed): `WRDS_USERNAME`,
  `NASDAQ_API_KEY`, `SEC_USER_AGENT`, `FRED_API_KEY`, `EIA_API_KEY`. The WRDS password is in the
  PostgreSQL password file (`~/.pgpass` on Linux, chmod 600).
- `Output_Folder/` is not in git. `Output_Folder/1_WRDS/raw/` (incl. `_archive/`) cannot be rebuilt
  once WRDS access ends; back it up.
- Commit on `main` when asked; end commit messages with the attribution lines the session provides.
