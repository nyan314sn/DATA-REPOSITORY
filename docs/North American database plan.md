# North American database plan

Status: agreed design, not yet built. Written 2026-11-28.

## 1. Purpose

Build one North American company and security database from CRSP and Compustat that:

- covers the longest possible history: prices from 1925, fundamentals from 1950 (annual) and 1961 (quarterly);
- can be used for analysis without look-ahead or survivorship bias;
- keeps working if access to CRSP or Compustat is lost.

## 2. Scope

| In scope | Out of scope (for now) |
|---|---|
| Compustat North America fundamentals: `funda` (949 annual items), `fundq` (648 quarterly items) | Compustat Global (raw files keep downloading; a separate database later if needed) |
| CRSP stock data: `dsf_v2`, `security_info`, `delistings`, `ccm_link`, index files | Sharadar or other providers (examples of later sources only) |
| Compustat daily prices `secd`, for the period after CRSP's last update | Macro series (FRED, EIA, CFTC, free files): separate work |
| SEC filings (XBRL and text), only to fill Compustat items | Items that are not Compustat or CRSP columns |

**Column rule:** the database has exactly the Compustat North America and CRSP columns, with their names and definitions. No other items are added.

## 3. Principles

1. **Our own identifiers.** Every company and security gets our own ID (`firm_id`, `security_id`), linked over time to every source's identifiers. A change of provider never changes our keys.
2. **Sources plug in through adapters.** Each source has an adapter that turns its raw data into our tables. Replacing a provider means writing one new adapter; tables and analysis code stay the same.
3. **Every value records its source and its availability date**, i.e. the date it became public. Analysis can then ask "what was known on date T".
4. **Bias rules are built in**, not left to each study:
   - dead and delisted companies are kept;
   - CRSP delisting returns are included;
   - Compustat's backfilled early years are flagged (the two-year rule).
5. **Raw data is never changed.** Raw CRSP and Compustat files, including `_archive/`, stay as permanent frozen history. Everything in the database can be rebuilt from raw.
6. **Every build produces a check report**, so problems are visible before data is used.

## 4. Architecture

```
  Raw layer (as delivered)              Adapters              Database (read-only for other projects)
  ─────────────────────────             ────────              ───────────────────────────────────────
  CRSP ────────────────────┐
  Compustat North America ─┼──────────► per-source ─────────► • securities, firms (our IDs)
  SEC filings (XBRL, text) ┤            adapters              • links (dated, to all source IDs)
  future price vendor ─────┘                                  • daily prices and returns
                                                              • fundamentals (Compustat items)
                                                              • source + availability date per value
                                                              • check reports
```

## 5. Sources over time

```
Prices:        CRSP 1925 ─────────────────► end-2025 │ Compustat secd ─► │ future price vendor ─►
Fundamentals:  Compustat 1950 / 1961 ───────────────────────────────────► │ SEC XBRL (+ text) ───►
                                                       overlap years are used to check every switch
```

| Data | Primary source | After CRSP's last update | If WRDS access is lost |
|---|---|---|---|
| Daily prices, returns, shares | CRSP `dsf_v2` | Compustat `secd`, checked against CRSP on the overlap | Future price vendor, run in parallel first |
| Delisting returns | CRSP `delistings` | Approximated and flagged | Vendor data or approximation, flagged |
| Fundamentals | Compustat `funda`, `fundq` | Compustat (updated daily) | SEC XBRL and filing text, for items that pass the extraction tests |
| Identifiers and links | CRSP, Compustat, `ccm_link`, IBES link, EDGAR | Plus CUSIP matching for new listings | Plus CIK and the vendor's identifiers |

## 6. Main components

### 6.1 Identifier registry and link table

Tables:

- `securities`: one row per security, with `security_id`.
- `firms`: one row per company, with `firm_id`.
- `links`: dated mappings to CRSP `permno`/`permco`, Compustat `gvkey`/`iid`, CUSIP, ticker, CIK and IBES ticker. Each link records how it was made (CCM link, CUSIP match, ...) and how reliable it is.
- `events`: dated corporate events linking old and new IDs (section 6.1.3).
- Built from CRSP `security_info`, `ccm_link`, `delistings` and `distributions`; Compustat `company`, `security`, `names`, `namesd`, `sec_history` and `co_hgic`; `ibes_crsp_link`; and the EDGAR universe.

#### 6.1.1 ID format

`<ticker at introduction>-<year of introduction>-<4-character code>`

| Security | ID |
|---|---|
| Old General Motors (from 1925) | `GM-1925-7Q3K` |
| New General Motors (from 2010) | `GM-2010-M4XD` |
| Facebook / Meta | `FB-2012-2HNC` (unchanged after the rename to META) |
| Security with no known ticker | `NONE-1931-R6FE` |

(The codes above are illustrations; real codes are calculated as described below.)

- **Ticker at introduction:** the first ticker known for the security, in one normalised format. `NONE` when no ticker is known (2.5% of CRSP securities, mostly before 1962). `NONE` has never been a real ticker in CRSP or Compustat.
- **Year of introduction:** the year of the security's first trading day, not the year its ticker first appears.
- **4-character code:** random-looking but reproducible. It is calculated (a hash) from the security's origin key, the first source key that introduced it (e.g. CRSP `permno`, or Compustat `gvkey` + `iid`). It uses a 32-character alphabet without look-alike letters (no I, L, O, U), giving about a million combinations per ticker-year; uniqueness is still checked when an ID is assigned. Because it is calculated, rebuilding the registry from raw data gives the same IDs, and the ID does not reveal which vendor it came from.
- **Separators** are hyphens, because some tickers contain dots (`BRK.B`).
- **Company IDs** use the same format: the first ticker of the company's primary security, the year the company first appears, and a code calculated from its origin key (e.g. Compustat `gvkey`).

#### 6.1.2 ID rules

1. **Assigned once, never changed, never reused.** The registry is kept data in `Input_Folder/` (tracked in git, backed up). It only grows. A ticker, name, CUSIP or exchange change, or a later correction of a source's data, never changes an ID.
2. **An ID never encodes anything that can change later.** Its parts are fixed at introduction.
3. **Security identity follows CRSP:** a new security ID whenever a new stock comes into existence (new listing, share class, spin-off, stock issued after bankruptcy, merger-of-equals successor). Renames, ticker or CUSIP changes, exchange moves and holding-company reorganisations keep the ID. After CRSP ends, a new security is recognised by its CUSIP or the vendor's permanent ID.
4. **Company identity follows Compustat:** the ID follows the accounting entity (`gvkey`), including through bankruptcy emergence and as the accounting acquirer in a merger of equals. A CRSP company (`permco`) with no `gvkey` gets its own company ID.
5. **Mistakes are fixed without breaking IDs.** If two IDs turn out to be the same entity, neither is deleted: one is marked "superseded by" the other and both still resolve. If one ID turns out to be two entities, the original keeps the longer-lived part and the other part gets a new ID, linked by an event.
6. **Every assignment records its origin key, its reason and its date**, so any ID can be traced back.

#### 6.1.3 Corporate events

Endings and transformations are dated event records, never ID changes. Each event links old and new IDs where there is a successor, and keeps the vendors' original codes. Rules follow CRSP for securities and Compustat for companies:

| Event | Security IDs | Company IDs | Source of the event |
|---|---|---|---|
| Name or ticker change | Same | Same | CRSP `security_info`, Compustat archive |
| Holding-company reorganisation (Google → Alphabet) | Same | Same | CRSP, Compustat |
| Acquisition, acquirer survives | Target ends, merger event → acquirer | Target ends (Compustat reason 01) | CRSP `delistings` (`delpermno`), Compustat `dlrsn` |
| Merger of equals into a new company (Dow + DuPont) | New ID for the new stock; both old ones end with merger events | Follows the accounting acquirer's `gvkey`; the other company ends | CRSP `delistings`, CCM link, Compustat |
| Reverse acquisition | Listing continues | Follows Compustat (reason 04), with an event | Compustat `dlrsn`, CCM link |
| Spin-off (eBay → PayPal) | New ID, spin-off event from parent | New ID; backfilled years flagged | CRSP `distributions` (`dispermno`), Compustat |
| Bankruptcy, liquidated | Ends, bankruptcy event | Ends (reason 02 or 03) | CRSP `delistings`, Compustat `dlrsn` |
| Bankruptcy, new stock issued (GM 2009 → 2010) | New ID, event links old and new | **Same** (Compustat keeps the `gvkey`) | CRSP, Compustat `sec_history` (primary-issue switch) |
| Delisted to OTC but still filing | Same; listing status changes | Same | CRSP `delistings` ("dropped"), Compustat `secd` |
| Going private / leveraged buyout | Ends, going-private event | Ends (reason 09 or 06), unless it keeps filing | CRSP, Compustat `dlrsn` |
| New share class or tracking stock | New ID under the company | Same, or Compustat's own `gvkey` for tracking stocks | CRSP `permco`, Compustat `iid` |
| Exchanged for another security | Ends, exchange event → successor | Varies, follows Compustat | CRSP `delistings` ("exchange", `delpermno`) |

After CRSP and Compustat, the same events come from SEC filings (8-K Item 2.01 completed acquisitions, Form 25 delistings, Form 15 deregistrations, 8-K12B successor issuers) and from the replacement price vendor's corporate-action and delisting data.

### 6.2 Daily price panel

- CRSP up to its last date, including delisting returns.
- Compustat `secd` afterwards. Returns are computed from raw price × adjustment factors, and each security is spliced only after its overlap with CRSP passes the check.
- Every row records its source.

### 6.3 Item catalog

Every Compustat North America item, with:

- its name, definition and units (from the WRDS dictionary saved in `raw/_docs/`);
- how often it is filled, by decade;
- its mapping to SEC data;
- its continuation class:

| Class | Meaning |
|---|---|
| A. Direct | One standard XBRL tag with the same meaning |
| B. Derived | A formula over XBRL facts (e.g. 4th quarter = year − 9 months) |
| C. From filing text | In the 10-K/10-Q, but not as a standard XBRL tag |
| D. Not reproducible | Compustat's own adjustments, codes or ratings. History is kept; the item stops when access ends. |

### 6.4 Fundamentals

- Compustat values, annual and quarterly, for every catalog item.
- Availability date: Compustat's report date `rdq`, or the matching EDGAR filing time. Annual data, which has no report date, takes the 4th-quarter `rdq` or the filing date.
- Restated history is kept where versions exist (our Compustat archive, SEC amendments).

### 6.5 Extraction practice loop (ongoing)

Its purpose is to prove that our extraction from SEC filings reproduces Compustat, and to keep improving it.

```
 SEC filings ──► extraction rules (v1, v2, ...) ──► our values
                        ▲                               │
                        │                               ▼
              improve rules ◄── review mismatches ◄── compare with Compustat
                                                        │
                                                        ▼
                                              scorecard per item
```

- Extract every Compustat item we can: XBRL facts first, then filing text and tables.
- Compare with Compustat for the same company, period and item.
- Scorecard per item: how often a value is found, how often it matches within tolerance, and the typical size of a miss.
- Sort each mismatch into one of three causes:
  1. our rule is wrong (tag, sign, units, period);
  2. Compustat adjusts the figure on purpose;
  3. Compustat restated it later.
- Rule sets are versioned, and every run is scored, so improvements are measurable and regressions are caught.
- A hand-checked sample of companies and years across decades and industries serves as the answer key for text-based items.
- Items whose scores are good enough "graduate": they are trusted to continue alone if Compustat access ends.
- For a fair comparison, periods are lined up carefully (fiscal quarters, derived 4th quarters), and original filings are compared with archived Compustat snapshots where possible.

### 6.6 Continuity plan

- **Price vendor requirements**, from the CRSP fields we keep:

| Requirement | CRSP equivalent |
|---|---|
| Permanent security ID, CUSIP and ticker history | `permno`, `security_info` |
| Daily raw close price | `dlyprc` |
| Total return, or dividends and split factors | `dlyret`, `dlycumfacpr` / `dlycumfacshr` |
| Shares outstanding | `dlyshrout` |
| Volume | `dlyvol` |
| Delisted securities with date, reason and final return | `delistings` |
| Exchange and share type over time | `security_info` |

- **Switch steps:** choose a vendor, run it in parallel with CRSP and `secd`, map its identifiers into the link table, check the overlap, then switch the adapter.
- **Fundamentals:** graduated items continue from SEC filings. Items that are not reproducible stop at the access end date, and this is documented per item.

## 7. Storage and code layout

```
scripts/databases/north_america/   build code for this database
scripts/warehouse/                 builds warehouse.duckdb (views/*.sql)
scripts/access/                    read helpers for other projects
Output_Folder/Processed/databases/north_america/   the database (Parquet)
Output_Folder/Processed/warehouse.duckdb           SQL views over it
```

- Processed data lives in `Output_Folder/Processed/` (`processed_path` in `config/local_config.yml`). Other projects read it and never write to it.
- Parquet files, sorted by key. Large tables are split into one folder per year; small tables are single files.
- A `warehouse.duckdb` file holds views over the Parquet files for SQL access.
- `Processed/README.md` documents every table: columns, keys, date conventions and availability columns.

## 8. Build steps

| Step | Delivers | Check before moving on |
|---|---|---|
| 0. Commit raw-download work | Clean starting point | All downloaders run from `update_all.py` |
| 1. Identifier and link table | `securities`, `firms`, `links` | Link coverage by method; unlinked securities; conflicting links |
| 2. Daily price panel | CRSP + delisting returns, `secd` extension | `secd` vs CRSP returns on the overlap, per security |
| 3. Item catalog | Every Compustat item with definition, fill rate, mapping, class | Every item classified |
| 4. Fundamentals | Compustat values with availability dates | Availability date present; inactive firms kept |
| 5. Extraction practice loop | Versioned rules, scorecard per item | Starts after steps 1 and 3; runs continuously |
| 6. Continuity checklist | Vendor requirements, switch steps, graduated items | Reviewed before any loss of access |

Step 5 needs only steps 1 and 3, so it can run alongside steps 2 and 4.

## 9. Open decisions

1. Default research universe filter (e.g. US common stocks on major exchanges). Storage keeps everything either way.
2. Match tolerances for the extraction scorecard, and the score at which an item graduates.

## 10. Decisions made

| Date | Decision |
|---|---|
| 2026-11-28 | Columns are exactly Compustat North America and CRSP; no other items |
| 2026-11-28 | Compustat Global is out of scope for this database |
| 2026-11-28 | Sharadar is not added now; it was only an example of a later source |
| 2026-11-28 | Provider-neutral design: our own IDs, adapters, source and availability date on every value |
| 2026-11-28 | If access is lost, a future price vendor replaces CRSP prices, and SEC filings fill Compustat items where possible |
| 2026-11-28 | Extraction from SEC filings is tested against Compustat continuously, with versioned rules |
| 2026-11-28 | ID format: `<ticker at introduction>-<year of introduction>-<4-character code>`; code calculated from the origin key (reproducible); `NONE` when no ticker is known |
| 2026-11-28 | Event rules: securities follow CRSP, companies follow Compustat; events are dated records linking old and new IDs |
| 2026-11-28 | Code layout: `scripts/sources/`, `scripts/databases/north_america/`, `scripts/warehouse/`, `scripts/access/`; processed data in `Output_Folder/Processed/` |
