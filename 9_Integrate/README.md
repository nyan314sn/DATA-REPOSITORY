# 9_Integrate — cross-source steps

Runs after the source folders (`0_Sharadar/`, `1_WRDS/`, ...). Anything that combines
more than one data source lives here, for example:

- `1-build_links.py` — one dated identifier map: gvkey ↔ permno ↔ CUSIP ↔ CIK ↔ IBES ticker ↔ ticker
- `2-build_panels.py` — research-ready datasets (e.g. a firm-quarter valuation panel)

Output: `Output_Folder/9_Integrate/links/` and `Output_Folder/9_Integrate/panels/`.
Other projects should read from here (or from a source's `staged/` folder), never from `raw/`.
