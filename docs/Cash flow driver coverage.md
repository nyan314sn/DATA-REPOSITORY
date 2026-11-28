# Cash flow driver coverage

What the repository downloads (raw layer) for each series in "Cash flow driver series.md", and what is missing. Written 2026-11-28 against the downloaders in `scripts/sources/` (FRED, EIA, CFTC, free files, plus the existing WRDS, EDGAR and Sharadar).

**Status**

| Status | Meaning |
|---|---|
| **Have** | The series itself is downloaded |
| **Compute** | Every input is downloaded; it needs a formula (crack spread, profit share, ...) |
| **Proxy** | A free stand-in is downloaded (a PPI for a paid price, a regional survey for the ISM, ...) |
| **Filings** | Company-level data already in raw Compustat (`Output_Folder/1_WRDS/raw/comp/`) or EDGAR (`Output_Folder/2_EDGAR/raw/`). It needs extraction or aggregation, which is not built yet. Text-only metrics such as same-store sales are in the 10-K text, not in Compustat. |
| **Partial** | Part of it is downloaded (see the note) |
| **Missing** | Not downloaded. The note says why: paid, blocked, discontinued, or a free candidate not added yet |

**Where the IDs come from**

| Source | IDs listed in | Raw output |
|---|---|---|
| FRED | `config/3_FRED_series.csv` | `Output_Folder/3_FRED/raw/` (current values; also every vintage for revised series) |
| EIA | `config/4_EIA_series.csv` | `Output_Folder/4_EIA/raw/` |
| CFTC | `config/5_CFTC_markets.csv` | `Output_Folder/5_CFTC/raw/` (all markets are downloaded; the list names the ones of interest) |
| Free files | `config/6_Free_Files_config.yml` | `Output_Folder/6_Free_Files/raw/` |
| WRDS | `config/1_WRDS_config.yml` | `Output_Folder/1_WRDS/raw/` (Compustat, CRSP, IBES, Fama-French) |

---

## Summary

Counted from the tables below: one row per series line in the doc. Rows marked "—" have no series (a rule or the document route).

| Section | Have | Compute | Proxy | Filings | Partial | Missing | — |
|---|---|---|---|---|---|---|---|
| 1. Economy | 17 | 3 | 1 | 0 | 4 | 0 | 0 |
| 2. Energy | 4 | 1 | 3 | 3 | 3 | 0 | 0 |
| 3. Materials | 3 | 0 | 7 | 2 | 5 | 5 | 0 |
| 4. Industrials and transportation | 8 | 0 | 14 | 9 | 2 | 3 | 0 |
| 5. Consumer | 16 | 2 | 5 | 12 | 5 | 4 | 1 |
| 6. Health care | 2 | 0 | 5 | 2 | 0 | 3 | 2 |
| 7. Financials | 8 | 0 | 2 | 3 | 2 | 2 | 0 |
| 8. Tech, comms, utilities, real estate | 7 | 0 | 10 | 16 | 0 | 7 | 2 |
| **Total (215 rows)** | **65** | **6** | **47** | **47** | **21** | **24** | **5** |

About 55% of rows are Have, Compute or Proxy from downloaded series. Another 22% are Filings: the data is in Compustat or EDGAR but still needs extracting. 11% are Missing.

The main gaps fall into four groups:

| Gap | Examples |
|---|---|
| Paid industry data | Shipping rates and orderbooks, hotel RevPAR, CRE vacancy and rents, memory prices, LME stocks and TC/RC, reinsurance rates, incentives, private label |
| Sites that block scripts | Baker Hughes weekly rig count, ICI fund flows, DoD Green Book (not downloaded; free stand-ins are) |
| Discontinued at the source | NYMEX futures on EIA (to 2024-04-05), China IP on FRED (to 2023), bank net interest margin USNIM (to 2020Q3) |
| Free but not added yet | See "Free candidates" at the end |

---

## 1. Economy as a whole

| Series (doc) | Status | What we download | Note |
|---|---|---|---|
| Yield-curve slope (10-year vs 3-month) | Have | FRED T10Y3M, T10Y2Y, DGS10, DGS2, DGS3MO | Daily |
| Credit spreads (Baa–Aaa, high yield) | Partial | FRED AAA, BAA, BAA10Y; BAMLH0A0HYM2, BAMLC0A0CM | FRED keeps only the last 3 years of the ICE high-yield and corporate spreads. Long high-yield history: **missing** (ICE licence). |
| Bank lending standards; bank capital | Partial | FRED DRTSCILM, SUBLPDRCSC (2013+), DRTSCREL (1990–2013) | Aggregate bank capital: **missing** (FFIEC call reports, free; not added) |
| Policy rate and real rate (Taylor rule) | Have | FRED DFF, SOFR, DFII10; Taylor rule inputs CPIAUCSL, PCEPILFE, GDPC1, GDPPOT | Taylor rule itself is Compute |
| 10-year government yield | Have | FRED DGS10 | |
| Inflation and inflation expectations | Have | FRED CPIAUCSL, CPILFESL, PCEPI, PCEPILFE, PPIACO, T10YIE, T5YIFR | CPI for October 2025 was never published (government shutdown) |
| GDP growth | Have | FRED GDPC1, GDP, GDPNOW (all with vintages) | |
| Output gap, trend growth | Compute | FRED GDPC1 ÷ GDPPOT − 1 | First-release values before about 1990 are unreliable (CBO and BEA vintages use different base years) |
| Corporate profits | Have | FRED CP, CPATAX, A053RC1Q027SBEA (with vintages) | |
| Profit share of GDP | Compute | CPATAX ÷ GDP | |
| Investment, deficit, trade balance (Kalecki–Minsky) | Compute | FRED GPDI, AD01RC1Q027SBEA, FGDEF, MTSDS133FMS, NETEXP; PSAVERT for household saving | |
| Investment share of GDP; industry capex | Have | FRED A006RE1Q156NBEA, PNFI, Y033RC1Q027SBEA, B985RC1Q027SBEA | Capex by industry: Filings (Compustat `capxy`) |
| Inventory investment | Have | FRED CBI, CBIC1 | |
| Employment, hours, productivity, real pay | Partial | FRED PAYEMS, UNRATE, ICSA, CES0500000003, OPHNFB, ULCNFB, JTSJOL | Average weekly hours not pulled (FRED AWHNONAG; easy to add) |
| Labour vs capital share | Have | FRED PRS85006173 | |
| Industrial production; PMIs; durable goods orders | Have | FRED INDPRO, TCU, IPMAN, DGORDER, NEWORDER, AMTMNO, ANDENO | |
| PMIs | Proxy | FRED GACDFSA066MSFRBPHI (Philadelphia Fed), GACDISA066MSFRBNY (Empire State) | ISM is not on FRED and not free in bulk |
| Composite leading indexes; financial conditions | Have | FRED USALOLITOAASTSAM (OECD leading index, with vintages), NFCI | Conference Board LEI: paid |
| Consumer spending, saving, income, confidence | Have | FRED PCE, PSAVERT, DSPIC96, DPI, UMCSENT | |
| Household debt growth (debt ÷ income) | Have | FRED CMDEBT, HHMSDODNS, TDSP, HDTGPDUSQ163N, TOTALSL; DPI | The ratio itself is Compute |
| Housing and consumer durables | Have | FRED HOUST, PERMIT, CSUSHPINSA, MORTGAGE30US | PCE durables not pulled (easy to add) |
| Dollar exchange rate | Have | FRED DTWEXBGS (2006+); Compustat `g_exrt_dly` (daily FX, all currencies, WRDS) | |
| Oil and energy prices | Have | EIA WTI, Brent, Henry Hub, products (section 2) | |
| Metal and mineral prices | Have | FRED IMF prices (section 3); CFTC metals positions | |
| Money supply and velocity | Partial | FRED M2SL, WALCL | Velocity is not pulled (FRED M2V; easy to add) |

## 2. Energy: oil and gas

| Series (doc) | Status | What we download | Note |
|---|---|---|---|
| WTI and Brent price vs breakeven cost | Partial | EIA PET.RWTC.D, PET.RBRTE.D; STEO WTI and Brent forecasts (every release archived) | Breakeven costs: Filings / document route |
| Henry Hub gas price | Have | EIA NG.RNGWHHD.D; CFTC 023651 | |
| Finding, development and lifting cost | Filings | EDGAR 10-K (ASC 932 tables; partly in XBRL `companyfacts`) | Not in Compustat's standard items |
| Rig count and day rates | Proxy | EIA STEO.RIGSPM/RIGSBK/RIGSEF/RIGSHA/RIGSAP/RIGSR48 (monthly, 2013+, Lower 48 by basin) | Baker Hughes weekly: site blocks scripts, not downloaded. Day rates: **missing** (paid). |
| Crude stocks | Have | EIA PET.WCESTUS1.W, WGTSTUS1, WDISTUS1, NG storage NW2_EPG0_SWO_R48_BCF | |
| Futures curve shape | Partial | EIA NYMEX contracts 1–4 for WTI and Henry Hub, RBOB and heating oil contract 1 | **EIA stopped publishing futures after 2024-04-05.** No free bulk source after that found yet. |
| Crack spread (3-2-1 US) | Compute | EIA Gulf Coast gasoline, ULSD and jet; New York Harbor gasoline, ULSD and heating oil; WTI, Brent | 6-2-3-1 NW Europe: **missing** (Rotterdam product prices not pulled) |
| Refinery utilization | Have | EIA PET.WPULEUS3.W | |
| Product demand (miles driven, diesel vs gasoline mix) | Partial | EIA PET.WRPUPUS2.W (total products supplied); FRED TRFVOLUSM227NFWA (miles driven) | Gasoline and distillate supplied separately not pulled (EIA, easy to add) |
| Light-heavy, sweet-sour price gaps; Nelson complexity | Proxy | EIA landed Maya (heavy sour), Bow River (heavy), Saudi Light; FOB cost by API gravity (≤20° and 40–45°); refiner acquisition costs | Nelson complexity: **missing** (Oil & Gas Journal, paid) |
| Refining capacity additions | Have | EIA PET.MOCLEUS2.M (monthly), PET.8_NA_8D0_NUS_5.A (annual) | |
| Pipeline throughput; FERC tariffs | Filings | Compustat midstream revenue; EDGAR 10-K text | FERC tariff filings not pulled |
| Tanker rates (Worldscale); bunker fuel | Proxy | FRED PCU483111483111 (PPI deep-sea freight); Brent for bunker fuel | Worldscale and Baltic indices: **missing** (paid) |
| Upstream and midstream company data | Filings | Compustat `fundq` / `funda`; EDGAR filings | |

## 3. Materials

### Mining and metals

| Series (doc) | Status | What we download | Note |
|---|---|---|---|
| Metal price × volume | Have | FRED PCOPPUSDM, PALUMUSDM, PNICKUSDM, PIORECRUSDM, PZINCUSDM, PLEADUSDM, PTINUSDM, PURANUSDM, PCOALAUUSDM; CFTC copper, gold, silver, platinum, palladium, aluminium premium, lithium | Volumes: Filings |
| US$ vs producer currency | Have | Compustat `g_exrt_dly` (WRDS, daily, every currency); FRED DTWEXBGS | |
| Industrial production; GDP growth; China metal intensity | Partial | FRED INDPRO, IPG331S, IPG212S, CAPUTLG331S, OECDPRINTO01GYSAM; CHNPRINTO01IXPYM | China IP on FRED ends 2023. China metal use per unit of GDP: **missing**. |
| Exchange inventories (LME stocks) | Missing | (CFTC copper positioning is only a weak stand-in) | LME data is paid. COMEX warehouse stocks (CME daily reports, free) are a candidate. |
| Capacity additions; investment lag | Filings | Compustat capex (`capxy`), PP&E | |
| Industry cash-cost curve | Missing | | Paid (Wood Mackenzie, CRU) |
| Treatment and refining charges (TC/RC) | Missing | | Paid |
| Electricity, caustic soda, diesel; strip ratio; ore grade | Partial | EIA ELEC.PRICE.US-IND.M (industrial power), PET.EMD_EPD2D (diesel); FRED WPU0613 (PPI basic inorganic chemicals, caustic soda proxy) | Strip ratio and ore grade are in 10-K text (Filings) |
| Steel (barely covered in the doc) | Proxy | FRED WPU1017 (PPI steel), WPU1012 (scrap); CFTC hot-rolled coil 192651 | |

### Chemicals

| Series (doc) | Status | What we download | Note |
|---|---|---|---|
| Ethylene operating rate | Proxy | FRED CAPUTLG325S (all chemicals utilization) | Ethylene-specific rate: paid |
| Feedstock prices: naphtha, ethane, propane, natural gas | Partial | EIA Mont Belvieu propane, Henry Hub, Brent | Naphtha and ethane: **missing** |
| Coproduct prices (propylene, butadiene) | Proxy | FRED PCU325110325110 (PPI petrochemicals), WPU0711 (PPI synthetic rubber), PCU325211325211 (PPI resins) | Actual coproduct prices: paid |
| GDP; end markets | Have | FRED GDPC1, INDPRO, IPG325S | |
| Capacity announcements | Filings | Compustat capex / sales | Announcements themselves: press and document route |
| Oil-price shocks; inventory revaluation | Proxy | EIA oil prices; inventory changes in Compustat (Filings) | |

### Construction materials, paper and packaging

| Series (doc) | Status | What we download | Note |
|---|---|---|---|
| Cement use per head | Missing | Price only: FRED PCU327310327310 (PPI cement) | USGS cement statistics (free) are a candidate |
| Kiln fuel; electricity | Proxy | FRED WPU051 (PPI coal), PCOALAUUSDM; EIA industrial electricity | Petcoke: missing |
| Aggregate haul distance; diesel | Partial | EIA diesel retail price; FRED PCU212321212321 (PPI sand and gravel) | Haul distance: missing |
| Highway and public construction spending | Partial | FRED TTLCONS (total) | Highway and public construction series (FRED TLHWYCONS, TLPBLCONS) not pulled; easy to add |
| Wood, chips, steam, chemicals, labour, transport | Missing | | Several PPIs exist on FRED; not added |
| Recovered paper prices | Proxy | FRED WPU0912 (PPI recyclable paper) | |
| Mill operating rate; pulp inventory | Proxy | FRED IPG322S (paper IP), PCU322130322130, WPU0914 (paperboard prices) | Operating rates and pulp inventories: paid (AF&PA, PPPC) |

## 4. Industrials and transportation

### Aerospace and defense

| Series (doc) | Status | What we download | Note |
|---|---|---|---|
| Airline profits and traffic growth | Partial | FRED AIRRPMTSID11 (revenue passenger miles), LOADFACTOR | Airline profits: Filings |
| Orders vs deliveries | Proxy | FRED ANAPNO (nondefense aircraft orders) | Boeing and Airbus monthly deliveries are free on their websites; not pulled |
| Units built on a programme (learning curve) | Filings | EDGAR 10-K text | |
| Programme cash flow | Filings | Compustat / EDGAR | |
| DoD procurement budget authority; supplementals; RDT&E | Proxy | FRED FDEFX (defense consumption and investment), ADEFNO, ADAPNO (defense orders) | DoD Green Book: site blocks scripts, not downloaded |
| Contract type (cost-plus vs fixed-price) | Filings | EDGAR 10-K text | |
| Defense return on sales vs ROE | Filings | Compustat | |
| Backlog | Filings | Compustat `ob` (annual) | |

### Machinery, capital goods and electrical equipment

| Series (doc) | Status | What we download | Note |
|---|---|---|---|
| Machine tool orders vs GDP and auto output | Proxy | FRED NEWORDER, DGORDER, ANDENO, IPG3361T3S | USMTO machine-tool orders: paid |
| Backlog; book-to-bill | Have | FRED ANXAUO, AMTMUO (unfilled orders); Compustat `ob` | Company book-to-bill: Filings |
| Inventory vs end demand | Have | FRED MNFCTRIRSA, ISRATIO | Company level: Filings |
| Changes in service-contract estimates | Filings | EDGAR 10-K text | |
| Input costs on fixed-price contracts (steel) | Proxy | FRED WPU1017; CFTC hot-rolled coil | |
| Stage payments | Filings | EDGAR / Compustat (customer advances) | |

### Transportation

| Series (doc) | Status | What we download | Note |
|---|---|---|---|
| Airlines: yield, load factor, unit cost | Proxy | FRED LOADFACTOR, PCU481111481111 (PPI passenger air), CUSR0000SETG01 (CPI airfares) | Unit cost: Filings. BTS Form 41 airline financials (free) are a candidate. |
| Jet fuel | Have | EIA PET.EER_EPJK_PF4_RGC_DPG.D | |
| Airline labour | Proxy | FRED CES4348100001 (air transport employment) | Pay rates: Filings |
| Income and fares | Have | FRED DSPIC96, CUSR0000SETG01 | |
| Traffic → seat-miles → fleet | Partial | FRED AIRRPMTSID11 | Available seat-miles: BTS (free), not pulled. Fleet: Filings. |
| Shipping: freight rates, time-charter earnings | Proxy | FRED PCU483111483111 (PPI deep-sea freight) | Baltic and Clarksons indices: paid |
| World industrial production; sea trade | Proxy | FRED OECDPRINTO01GYSAM | Sea-trade volumes: missing |
| Orderbook vs fleet; deliveries | Missing | | Paid (Clarksons) |
| Second-hand vs newbuild ship prices | Missing | | Paid |
| Scrapping, lay-up, steaming speed | Missing | | Paid |
| Bunker fuel | Proxy | EIA Brent | |
| Rail: operating ratio, cars and locomotives, dwell | Filings | Compustat rail; EDGAR | AAR weekly traffic and STB service metrics: free documents, not pulled |
| Rail capex ÷ revenue; revenue per ton-mile | Proxy | FRED PCU482111482111 (PPI rail), RAILFRTCARLOADSD11 | Capex ÷ revenue: Filings |
| Trucking: volumes, capacity, rates | Have | FRED TRUCKD11, FRGSHPUSM649NCIS, FRGEXPUSM649NCIS, PCU484121484121 | |
| Diesel; fuel surcharge lag | Have | EIA diesel retail price | Surcharge: Filings |
| Driver pay and turnover | Proxy | FRED CES4300000008 (transport hourly earnings) | Turnover: missing (ATA, paid) |

### Business and professional services

| Series (doc) | Status | What we download | Note |
|---|---|---|---|
| Use of temporary workers | Have | FRED TEMPHELPS | |
| Agency markup over temp wages | Proxy | FRED WPU4631 (PPI temp help) vs CES0500000003 | |
| Recovery shape ("jobless recovery") | Have | FRED PAYEMS, GDPC1 | |
| Landfill disposal prices; regulation | Proxy | FRED PCU562111562111 (PPI solid waste collection) | Landfill tipping fees: missing (industry reports) |
| Recycled commodity prices | Proxy | FRED WPU0912, WPU1012 | |
| Client price pressure vs vendor wages and FX | Filings | EDGAR | |

## 5. Consumer

### Retail and e-commerce

| Series (doc) | Status | What we download | Note |
|---|---|---|---|
| Inventory growth vs sales growth | Filings | Compustat `fundq` (`invtq`, `saleq`); FRED RETAILIRSA (Census aggregate) | The doc's leading indicator |
| Same-store sales | Filings | EDGAR 10-K/10-Q text | Not a Compustat item |
| Inventory turns | Filings | Compustat | |
| Stock market returns (wealth effect) | Have | CRSP `dsf_v2`, `index_daily` (WRDS); Sharadar SEP | |
| Saving rate, home-equity borrowing | Partial | FRED PSAVERT, CMDEBT, HHMSDODNS | Home-equity lines: missing (Z.1 / FRED, easy to add) |
| Unemployment; gasoline price | Have | FRED UNRATE; EIA PET.EMM_EPMR_PTE_NUS_DPG.W | |
| Census monthly retail trade | Have | FRED RSAFS, RSXFS, RSFSDP, ECOMPCTSA | |
| Weather | Partial | NOAA heating and cooling degree days, daily, national and 9 divisions (1981+) | Temperature only; no precipitation or snow |
| Occupancy; sales per square foot | Filings | EDGAR text | |
| Fulfilment cost | Filings | EDGAR text | |

### Autos and auto parts

| Series (doc) | Status | What we download | Note |
|---|---|---|---|
| Interest rates, bank lending, stock prices | Have | FRED rates, TOTALSL, TOTLL; CRSP | |
| Auto credit and securitization | Partial | FRED TOTALSL; MVLOAS | MVLOAS was discontinued in 2024 |
| Gasoline price | Have | EIA retail gasoline | |
| Total vehicle sales | Have | FRED TOTALSA, TOTALNSA | |
| Light-truck share | Compute | FRED LTRUCKSA ÷ (LTRUCKSA + LAUTOSA) | |
| Incentives and rebates | Missing | | Paid (J.D. Power, Cox) |
| Used-vehicle and lease residual values | Have | Manheim used vehicle value index (1997+); FRED CUSR0000SETA02 (CPI used cars) | Manheim's page currently links the Nov-2025 file |
| Retiree health and pension costs | Filings | Compustat / EDGAR | |
| Automaker production | Have | FRED DAUPSA, IPG3361T3S, AISRSA | |

### Restaurants, hotels and leisure

| Series (doc) | Status | What we download | Note |
|---|---|---|---|
| Discretionary income | Have | FRED DSPIC96, DPI | |
| Food cost; prime cost | Partial | FRED CUSR0000SAF11 (food at home), CUSR0000SEFV (food away) | Prime cost: Filings |
| Minimum wage | Have | FRED FEDMINNFRWG (federal) | State minimums: missing (DOL, free) |
| Beef, cattle, seafood | Have | FRED APU0000703112, PBEEFUSDM; CFTC live cattle, lean hogs | Seafood: missing |
| Occupancy, utilities | Filings | EDGAR | |
| Real GDP → hotel room demand | Have | FRED GDPC1 | |
| CPI → hotel ADR | Have | FRED CPIAUCSL, CUSR0000SEHB | |
| RevPAR (occupancy × ADR) | Proxy | FRED PCU721110721110 (PPI hotels), CUSR0000SEHB | STR: paid |
| Hotel supply pipeline; mortgage availability | Proxy | FRED TLLODGCONS (lodging construction spending), CREACBW027SBOG | |
| Recreation spending ÷ disposable income | Compute | FRED DRCARC1Q027SBEA ÷ DPI | |
| Casino visitors × spending | Missing | | State gaming commissions publish monthly revenue (free); not pulled |

### Food, beverage and tobacco

| Series (doc) | Status | What we download | Note |
|---|---|---|---|
| Food demand | — | | Structural point, no series |
| Agricultural commodity prices | Have | FRED IMF sugar, coffee, cocoa, wheat, corn, soybeans; CFTC corn, soybeans, wheat, sugar, coffee, cotton | |
| Sugar and corn syrup (HFCS) | Partial | Sugar and corn prices | HFCS price: USDA ERS (free), not pulled |
| Retail soft-drink price; weather | Proxy | FRED CUSR0000SAF114 (CPI nonalcoholic beverages); NOAA degree days | |
| Cigarette price and excise tax | Proxy | FRED CUSR0000SEGA (CPI tobacco) | Excise tax history: missing (free reports) |
| Alcohol prices | Proxy | FRED CUSR0000SAF116 | |
| Depth of price promotions | Missing | | Scanner data, paid |

### Household products, grocery and warehouse clubs

| Series (doc) | Status | What we download | Note |
|---|---|---|---|
| Food price inflation or deflation | Have | FRED CUSR0000SAF11 | |
| Tonnage per store | Filings | EDGAR text | |
| Inventory in weeks of sales | Filings | Compustat | |
| Membership fees | Filings | EDGAR / XBRL | |
| Accounts payable ÷ inventory | Filings | Compustat (`apq`, `invtq`) | |
| Labour share of sales | Filings | EDGAR | |
| Private-label share | Missing | | Paid (Circana, PLMA) |
| Raw materials (fats, oils) | Have | FRED PSOILUSDM, PPOILUSDM; CFTC soybeans | |

## 6. Health care

| Series (doc) | Status | What we download | Note |
|---|---|---|---|
| Patent expiries; generic entrants | Have | FDA Orange Book (patents, exclusivities, products); a dated copy is kept whenever it changes | History starts now: expired patents drop out of later editions, so past editions are not recoverable. Biologics (Purple Book) not pulled. |
| Effective patent life; exclusivities | Have | Orange Book exclusivity file | |
| List vs net price | Proxy | FRED PCU325412325412 (PPI pharma: list-side) | Net prices: paid (SSR Health) |
| Drug spending growth | Proxy | FRED CPIMEDSL | CPI prescription drugs not found on FRED; BLS has it |
| Phase success; approvals | Missing | | Drugs@FDA bulk file (free) is a candidate for approvals |
| Hospital payment regime | — | | Document route |
| GPO contracts; hospital consolidation | Missing | | |
| Procedure volumes | Proxy | Compustat device revenue (Filings) | Volumes themselves: missing |
| Admissions, visits, occupancy | Proxy | FRED CES6562000001 (health employment), PCU622110622110 (PPI hospitals) | |
| Payer mix | Filings | EDGAR | |
| Medicare and Medicaid payment-to-cost | Missing | | MedPAC reports (document route) |
| Medical cost trend | Proxy | FRED CPIMEDSL | |
| MLR floors | — | | A rule, not a series |
| IBNR; actual vs expected claims | Filings | EDGAR | |

## 7. Financials

| Series (doc) | Status | What we download | Note |
|---|---|---|---|
| Banks: yield-curve slope | Have | FRED T10Y2Y, T10Y3M | Bank net interest margin (USNIM) ended 2020Q3 |
| Rate direction vs repricing gap | Filings | EDGAR | |
| Deposit cost; core-deposit share | Partial | FRED SNDR (2021+), DPSACBW027SBOG (deposit volumes), DPRIME | Bank interest expense: FFIEC call reports (free), not pulled |
| Loan growth vs nominal GDP | Have | FRED TOTLL, BUSLOANS, CREACBW027SBOG, GDP | |
| NPLs, charge-offs, provisions | Have | FRED DRALACBS, CORALACBN, DRCCLACBS, DRCRELEXFACBS | Provisions and allowance: Filings |
| CET1 and capital ratios | Filings | EDGAR / call reports | |
| Insurance: combined ratio | Filings | EDGAR text | NAIC statutory data: paid |
| Industry capital and surplus | Missing | | NAIC / AM Best: paid. Fed Z.1 insurer balance sheets on FRED are a free partial candidate. |
| Catastrophe losses; reinsurance rate-on-line | Missing | | Reinsurance rates: paid. NOAA billion-dollar disasters list (free) is a candidate for catastrophe losses. |
| Interest rates; investment yield | Have | FRED Treasury yields, BAA | |
| Claims inflation | Proxy | FRED CPIMEDSL; PCU524126524126 (PPI P&C insurers, premium side) | |
| Life insurers: spread; lapses | Proxy | FRED rates; PCU524113524113 | Lapses: Filings |
| Market level → AUM | Have | CRSP and Sharadar prices; CRSP mutual fund TNA (`mf_monthly_tna_ret_nav`) | |
| Net flows | Have | CRSP `mf_flows`, monthly TNA (WRDS) | ICI flows: site blocks scripts, not downloaded |
| Fee rate; active vs passive mix | Partial | CRSP `mf_fees`, `mf_style`; FRED WPU4021 (PPI portfolio management) | |
| Short rates vs client cash; margin loans | Have | FRED DFF, SOFR, SNDR | Margin debt (FINRA, free): not pulled |
| Trading volume | Have | CRSP daily volume (`dsf_v2`); Sharadar; FRED VIXCLS | Exchange-level volumes: Filings |

## 8. Technology, communication, utilities and real estate

| Series (doc) | Status | What we download | Note |
|---|---|---|---|
| Software: new licence fees | Filings | EDGAR / XBRL | |
| Maintenance and services revenue | Filings | EDGAR / XBRL | |
| Bookings, backlog, book-to-bill | Filings | XBRL `RevenueRemainingPerformanceObligation` (EDGAR `companyfacts`); Compustat `ob` | |
| ARPU, retention, acquisition cost | Filings | EDGAR text | |
| IT and software budgets | Proxy | FRED B985RC1Q027SBEA (software investment), Y033RC1Q027SBEA (equipment) | |
| Semis: industry sales (SIA/WSTS) | Have | WSTS historical billings, monthly, worldwide and 4 regions (1986+) | |
| Memory prices | Proxy | FRED PCU334413334413 (PPI semiconductors) | DRAMeXchange: paid |
| R&D and capex | Filings | Compustat (`xrdq`, `capxy`) | |
| Fab utilization | Proxy | FRED CAPUTLG3344S | |
| Orders and lead times (bullwhip effect) | Proxy | FRED IPG3344S, A34SVS | Lead times: paid |
| Book-to-bill | Filings | Compustat / EDGAR | SEMI's equipment book-to-bill was discontinued |
| Hardware vs services mix | Filings | Compustat segments (`seg_*`, WRDS) | |
| Telecom: subscribers, churn, ARPU | Filings | EDGAR text | |
| Coverage × penetration | Filings | EDGAR text | |
| Network capex; spectrum auctions | Filings | Compustat capex | FCC auction results (free): not pulled |
| Price caps; access charges | — | | Document route |
| Advertising vs GDP, spending, profits | Proxy | FRED CP, GDP, PCE; PCU541810541810 (PPI advertising agencies) | Total ad spend: missing (paid; Census annual services survey is a free annual candidate) |
| Local vs national advertising; election years | Missing | | |
| CPM | Proxy | FRED PCU515120515120 (PPI TV broadcasting) | |
| Classified advertising | Missing | Only FRED PCU511110511110 (PPI newspapers, ends 2022) | |
| Box office; recreation spending | Proxy | FRED DRCARC1Q027SBEA | Box office: missing (websites; terms restrict scraping) |
| Cable EBITDA, subscribers, retransmission fees | Filings | EDGAR | |
| Film amortisation vs additions | Filings | EDGAR / XBRL | |
| Utilities: allowed vs earned ROE | Missing | | Rate-case data: paid (RRA) or state commission documents |
| Regulatory lag; test year | — | | Document route |
| Fuel adjustment clauses | Filings | EDGAR | |
| Rate base; CWIP; AFUDC | Filings | EDGAR / XBRL | FERC Form 1 (free bulk) is a candidate |
| Bond yields | Have | FRED DGS10, BAA | |
| Gas price (the marginal unit) | Have | EIA Henry Hub, NG.N3045US2.M (gas burned for power) | |
| Merit order; capacity prices | Missing | | ISO auction results (free documents); EIA wholesale power prices (free) not pulled |
| Heat rate × fuel cost | Missing | | EIA heat-rate tables (free) not pulled |
| Load: GDP elasticity; degree days | Have | NOAA degree days; EIA ELEC.GEN.ALL-US-99.M, ELEC.PRICE.US-ALL.M; FRED IPG2211S, CUSR0000SEHF01 | |
| Renewable forecast error | Missing | | ISO data |
| REITs: cap-rate components | Proxy | FRED DFII10, BAA | Transaction cap rates: paid |
| Flow of debt funds | Have | FRED CREACBW027SBOG, DRCRELEXFACBS, SUBLPDRCSC | CMBS issuance: missing |
| Vacancy, rent, absorption, starts, completions | Proxy | FRED RRVRUSQ156N, RHVRUSQ156N, CUSR0000SEHA, HOUST5F | Office, industrial and retail vacancy and rents: paid (CoStar) |
| Construction pipeline | Have | FRED TLOFCONS, TLCOMCONS, TLLODGCONS, TTLCONS, HOUST5F | |
| Metro employment growth | Missing | Only national PAYEMS | Metro payrolls (BLS, on FRED) are a free candidate |
| Lease expiries; rent reversion | Filings | EDGAR | |
| Same-store NOI; FFO and AFFO | Filings | EDGAR text (FFO is not a GAAP item) | |
| Interest rates | Have | FRED Treasury yields | |
| REIT index vs appraisal indices | Proxy | CRSP REIT returns (WRDS); FRED COMREPUSQ159N (BIS CRE prices) | NCREIF appraisal index: paid |

---

## Free candidates not added yet

These sources were found during the review. They look free but haven't been checked or added.

| Candidate | Fills | Effort |
|---|---|---|
| FRED: AWHNONAG (hours), M2V (velocity), TLHWYCONS / TLPBLCONS (public construction), PCE durables, home-equity lines, metro payrolls | Small gaps in sections 1, 3, 5, 8 | Add rows to `config/3_FRED_series.csv` |
| EIA: gasoline and distillate supplied separately; Rotterdam product prices; wholesale power prices; heat rates | Product mix, NW Europe crack, power markets | Add rows to `config/4_EIA_series.csv` (some need checking) |
| CME daily warehouse stock reports (copper, aluminium) | LME-stock substitute | New free-file entry |
| Drugs@FDA bulk file; FDA Purple Book | Approvals; biologic exclusivity | New free-file entries |
| BTS airline data (T-100 traffic, Form 41 financials) | Seat-miles, airline unit cost | New free-file entry |
| FFIEC call report bulk data | Bank deposit cost, capital, NIM after 2020 | New source; large |
| FERC Form 1 | Utility rate base, CWIP, AFUDC | New source |
| NOAA billion-dollar disasters | Catastrophe losses | New free-file entry |
| USGS cement statistics; USDA ERS sugar and HFCS | Cement use; HFCS price | New free-file entries |
| FCC auction results; state gaming revenue; FINRA margin debt | Spectrum, casinos, margin loans | New free-file entries |
| Boeing / Airbus monthly orders and deliveries | Aircraft deliveries | New free-file entry (check site terms) |
