# Cash flow driver series

Which data series drive companies' cash flows, by industry and for the economy as a whole, **according to the library only**. Compiled 2026-11-28 from keyword searches of the passage index (`python -m atlas.knowledge.passages search ... --mode keyword`).

How to read it:

- **Source** cites a work ID and page. "p.N" is the page the search tool reports: the printed page where the work has labels, otherwise the PDF page. EPUB works have no pages and are cited by section ("s.N"). Citations were gathered by research agents and only spot-checked; check the passage before quoting it in a case file.
- **In repo?** shows whether the series is already listed in `Input_Folder/Data_Sources/` (`fred_series.csv`, `eia_series.csv`, `cftc_markets.csv`). "Filings" means it comes from 10-K/10-Q text or XBRL, not from a series connector.
- Only series the library actually discusses are listed. Where the library is thin, the section says so. These gaps are reading-list gaps, not proof the series doesn't matter.

Sections:

1. Economy as a whole
2. Energy: oil and gas
3. Materials: mining and metals; chemicals; construction materials, paper and packaging
4. Industrials and transportation
5. Consumer
6. Health care: pharma and biotech; devices and tools; providers and payers
7. Financials: banks; insurance; asset managers, brokers and exchanges
8. Technology, communication, utilities and real estate
9. Gaps for the data repo

---

## 1. Economy as a whole

Coverage: **strong**. Main sources:

- W0166/W0167 *Portfolio Management in Practice* ch.3 (the two volumes repeat the same text)
- W0343 Ilmanen *Expected Returns*
- W0058 Mishkin
- W0201 Minsky
- W0299 Koller *Valuation*
- W0122 Damodaran
- W0010 Romer
- W0035 *Capital Returns*

"pdf N" is a PDF page; "sec.N" is an EPUB section.

| Series | What it moves in cash flow | Leads, coincides or lags; how to read it | Source | In repo? |
|---|---|---|---|---|
| Yield-curve slope (10-year vs 3-month) | Financing, discount rate; revenue outlook | **Leads.** "Since 1960 an inversion has preceded each recession." | W0343 p.336; W0058 p.136; W0166 p.63, 76–77 | Yes: T10Y3M, T10Y2Y |
| Credit spreads (Baa–Aaa, high yield) | Financing cost, refinancing risk | **Coincident.** They "track business cycles… in a more contemporaneous fashion". | W0343 p.191–195, 336; W0166 p.63–64 | Yes: AAA, BAA, BAA10Y |
| Bank lending standards (senior loan officer survey); bank capital | Access to financing | **Leads.** Tighter credit "magnifies downward pressure". | W0343 p.147; W0058 p.228–229; W0166 p.64 | Yes: DRTSCILM |
| Policy rate and real rate (Taylor rule) | Interest expense; the "cash flow channel" | Acts with "long and variable lags". The real rate is the true cost of borrowing. | W0058 p.403, 614–617; W0166 p.69–70 | Yes: DFF, DFII10 |
| 10-year government yield | Risk-free rate; caps terminal growth | A valuation input. In policy-distorted regimes, use a synthetic rate. | W0299 pdf 471–472; W0122 pdf 433 | Yes: DGS10 |
| Inflation and inflation expectations | Margins (pass-through is partial); capex above depreciation; working capital; smaller tax shields | Procyclical, late cycle. Judge it against the expected range, not the level. | W0299 pdf 711–716, 731; W0166 p.66–68; W0343 p.196 | Yes: CPI, PCE, T10YIE, T5YIFR |
| GDP growth, output gap, trend growth | Revenue; long-run earnings growth is tied to GDP | Coincident. The output gap shows the phase of the cycle. | W0166 p.54–55, 62, 82, 110; W0122 pdf 398 | Yes: GDPC1, GDP, GDPNOW |
| Corporate profits; profit share of GDP | Aggregate earnings; advertising budgets | Profits are part of the OECD leading index. The profit share swung from 3% (early 1980s) to 10% (late 1990s). | W0343 p.321; W0035 sec.4; W0141 p.142 | **No** (FRED CP, A053RC1Q027SBEA) |
| Investment, government deficit, trade balance (Kalecki–Minsky profits identity) | Aggregate profits | **Investment leads the contraction.** | W0201 p.165–166, 184, 191; W0166 p.64 | **No** (national accounts) |
| Investment share of GDP; industry capex (capital cycle) | Future overcapacity and margins | **Leads profitability inversely:** "a significant negative predictor of aggregate profitability". | W0035 sec.3; W0028 sec.19 | **No** |
| Inventory investment | Working capital, production | Swings at turning points. Only 0.7% of GDP, but about 41% of the shortfall in recessions. | W0010 p.170 | **No** (change in private inventories) |
| Employment, hours, productivity, real pay | Household income; labour cost | Coincident. Wages rise late in the cycle. Productivity fell in 8 of 9 recessions. | W0010 p.172; W0166 p.62–64 | Yes: PAYEMS, UNRATE, CES0500000003 |
| Labour vs capital share of income | Margins | Long-run and mean-reverting: capital's share "cannot continually increase". | W0166 p.55; W0343 p.139 | **No** |
| Industrial production; PMIs; durable goods orders | Volumes, revenue | IP is coincident. Orders lead (the OECD leading index leads IP by about 6 months). | W0166 p.62; W0141 p.142; W0028 sec.25 | Yes: INDPRO, DGORDER, NEWORDER, regional Fed surveys |
| Composite leading indexes; financial conditions indexes | Turning points in demand | **Leads by 6–9 months.** Read as a diffusion index ("7 out of 10 pointing upward"). | W0166 p.58; W0343 p.194–195, 336–337 | Partly: NFCI |
| Consumer spending, saving rate, disposable income, confidence | Revenue | Coincident. Outlays stay at 91–95% of disposable income. Confidence is a weak predictor. | W0201 p.34–35; W0343 p.147 | Yes: PCE, PSAVERT, DSPIC96, UMCSENT |
| Household debt growth (debt ÷ income) | Future consumer demand | **Leads.** "One of the best predictors of the decline in household spending." | W0108 sec.7, sec.13 | Partly: TOTALSL (no mortgages, no ratio) |
| Housing and consumer durables | Cyclical-sector revenue | **Leads the recovery.** A disproportionate share of cycle swings. | W0166 p.63; W0010 p.170 | Yes: HOUST, PERMIT |
| Dollar exchange rate | Translation; margin where costs and revenue are in different currencies | Example: Heineken's US profit falls 10% for a 1% fall in the dollar. | W0299 pdf 131, 384; W0058 p.610; W0166 p.78–80 | Yes: DTWEXBGS |
| Oil and energy prices | Costs across the economy | Supply shocks: higher costs and inflation, lower output. | W0058 p.534–548; W0173 pdf 703, 751 | Yes: EIA |
| Metal and mineral prices | Producer revenue; user costs | Procyclical; prices move together. | W0147 p.99, 103 | Yes: FRED IMF prices, CFTC |
| Money supply and velocity | Weak signal | Money demand has been unstable since 1973. | W0058 p.493–495 | Yes: M2SL |

### How the library says to use them

- **Diffusion, not single signals.** Count how many indicators point up. The OECD leading index turns 6–9 months before GDP (W0166 p.58).
- **Map indicators to five phases.** The phases are initial recovery, early expansion, late expansion, slowdown and contraction. Each has typical profit, inflation, curve and spread behaviour (W0166 p.63–64).
- **Use a 1–3 year horizon.** Shorter is noise, and longer averages out (W0166 p.64).
- **Keep forecasts consistent with GDP.** Equity value = GDP × profit share × P/E. Terminal growth must not exceed the economy's growth or the risk-free rate (W0166 p.55, 110; W0122 pdf 433).
- **Normalise cyclical companies over a full cycle.** Collect at least two cycles of capacity and demand data, then find the lead or lag between sector fundamentals and share prices (W0122 pdf 355, 816; W0299 pdf 1170; W0028 sec.19).
- **Check for autocorrelation** when regressing company revenue on a macro series (W0028 sec.25).
- **Under inflation, run three checks.** EBITDA must grow at least with inflation, capex must exceed depreciation, and working capital will rise (W0299 pdf 716).

### Warnings in the library

- **Leading indexes are revised and overfitted.** Use the as-first-published values, which matches the repo's point-in-time rule (W0166 p.58–60).
- **The yield curve has caveats.** The lead before 2007 was abnormally long, the signal is weaker at the zero bound, and since the 1980s stocks have predicted GDP better than the curve (W0343 p.336–337).
- **Cycle indicators work less well in financial "de-risking" recessions.** Very loose credit is as bearish as recent tightening (W0343 p.147–148).
- **Nominal rates can mislead.** Japan's low rates hid tight policy (W0058 p.617–619).
- **The link between inflation and the cycle can flip** under supply shocks (W0166 p.68). Deflation and high inflation both hurt profits (W0343 p.196).
- **EPS growth has lagged GDP** (W0343 p.138–139). Analysts' forecasts for cyclicals "ignore cyclicality entirely" (W0299 pdf 1166–1167).
- **Turning points can't be timed precisely** (W0141 p.142).

---

## 2. Energy: oil and gas

Coverage: **strong**. Main sources: W0240 *The Global Oil & Gas Industry*, W0153, W0162, W0152, W0062.

### Upstream (exploration and production)

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| WTI and Brent price vs breakeven cost | Revenue, margin | Moves with profits: "Profitability is largely a function of costs and commodity prices." Breakevens range from about $10/bbl (Saudi) to at least $50/bbl (new oil sands). | W0240 p.23 | Yes: EIA RWTC, RBRTE; CFTC 067651 |
| Henry Hub gas price | Gas producer revenue | US benchmark; some LNG contracts are priced off it. Fuel switching ties gas to oil. | W0240 p.323–327; W0062 p.675 | Yes: EIA RNGWHHD; CFTC 023651 |
| Finding, development and lifting cost ($/boe) | Capex, operating cost | **Lags price.** In booms, shortages of rigs, materials and staff push costs up and absorb the windfall. | W0240 p.172, 184–190 | Filings |
| Rig count and day rates | Service company revenue, producer capex | Follows price with a lag. Drilling is "highly cyclical": long lean periods, then a few years of high rates until new rigs arrive. | W0062 p.181–186; W0153 p.73; W0152 p.249 | **No** (Baker Hughes) |
| Crude stocks; futures curve shape | Price direction, working capital | High stocks push prices down. Contango means "too much oil around today". | W0240 p.387–388; W0153 p.326–328 | Stocks yes (WCESTUS1); curve **no** |

### Refining

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Crack spread (3-2-1 in the US, 6-2-3-1 in NW Europe) | Refining margin | "Refiners' profits are tied directly to the spread." Refiners can make or lose money at the same crude price. 3-2-1 is a poor gauge outside the US. | W0240 p.459–461, 469; W0153 p.330 | Can be computed from EIA gasoline, diesel and WTI spot prices |
| Refinery utilization | Unit cost, margin | 90–95% is optimal. Below 90% means maintenance or weak margins; above 95%, bottlenecks raise costs. 2007 ran at 90% with strong margins, 2009 at about 85% with weak ones. | W0240 p.28, 463 (checked) | Yes: WPULEUS3 |
| Product demand (miles driven, diesel vs gasoline mix) | Revenue | "Has a huge impact on refinery profitability." High crude prices with weak demand mean weak margins. | W0240 p.28, 455–456 | Partly: WRPUPUS2 |
| Price gaps between light and heavy, sweet and sour crude; Nelson complexity | Feedstock cost | Discounts on hard-to-refine crudes widen when inventories are high. Complex refineries gain the most from them. | W0240 p.386, 454, 472; W0162 p.202 | **No** |
| Refining capacity additions | Future margin (negative) | **Leads.** Capacity arrives 5–6 years after margins justified it and then compresses them. | W0162 p.202–203 | Document route |

### Midstream and shipping

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Pipeline throughput; FERC tariffs | Revenue | Fee-based "toll roads". Rates "do not fluctuate with the price of crude or natural gas", so volume is what matters. | W0240 p.403 | Filings |
| Tanker rates (Worldscale); bunker fuel | Shipping revenue and cost | Bunker fuel follows crude. Worldscale rates rose 35% for 2009 when bunker fuel went from $329 to $554/t. | W0240 p.423–425 | **No** (likely paid) |

### How the library says the cycle works

1. **Costs follow price, then squeeze margins.** Firms that overpay at the top must sell at the bottom, so the majors plan on bottom-of-cycle prices (W0240 p.184).
2. **Refining is a spread business, not a price business** (W0240 p.469).
3. **Margins attract capacity, which arrives late and depresses margins** (W0162 p.202–203).
4. **Integration protects cash flow.** Independents lack the downstream cash flow that lets the majors keep investing in down cycles (W0240 p.295).

---

## 3. Materials

### Mining and metals

Coverage: **moderate**. Main sources: W0261, W0006, W0043. Steel is barely covered.

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Metal price (LME or COMEX) × volume | Revenue | Moves with revenue. Miners are price takers: revenue is "realised price times the volume". | W0261 s.13, s.5 | Partly: FRED copper, aluminum, iron ore, nickel; CFTC copper, gold and others |
| US$ exchange rate vs producer currency | Revenue in local currency | Commodities sell in dollars. Forward cover delays the effect. | W0261 s.13 | Partly: DTWEXBGS (broad index only) |
| Industrial production; GDP growth; China's metal use per unit of GDP | Demand, price | **Leads.** Every commodity boom began with very high growth in GDP and industrial production. Metal demand per head follows an S-curve. | W0006 p.39–42, 67; W0261 s.8 | Partly: INDPRO (US only) |
| Exchange inventories (LME stocks) | Price | Tight stocks are a precondition for booms. Destocking ended past booms. | W0261 s.8; W0006 p.71, 105; W0043 p.187 | **No** |
| Capacity additions; investment lag | Future price, capex | **Lags by about 5+ years.** High prices draw investment, and the new capacity then pulls prices back. | W0006 p.59, 72 | Document route |
| Industry cash-cost curve | Margin, price floor | Booms push costs up: real cash costs of the least efficient producers rose 28% for aluminium and 25% for copper, 2002–05. | W0006 p.59, 119; W0261 s.12 | Document route |
| Treatment and refining charges (TC/RC) | Net revenue | Deducted from concentrate sales. Price-participation clauses raise them when metal prices are high. | W0261 s.11, s.24 | **No** |
| Electricity, caustic soda, diesel; strip ratio; ore grade | Operating cost | Electricity is the main smelting cost (about 16 kWh per kg of aluminium). Falling grades raise unit cost. | W0261 s.7, s.12, s.24 | Partly: diesel (EMD_EPD2D) |

Mechanisms:

- **Short-run supply is inelastic.** Small shifts in demand swing prices until capacity responds years later (W0006 p.66).
- **Booms need slack removed first.** Long weak-price periods cut investment and inventories, and a demand surge then produces the boom (W0006 p.71).
- **Share prices respond to spot commodity prices day to day**, but long-run value follows long-term prices and reserves (W0261 s.19).

### Chemicals

Coverage: **moderate**, mostly petrochemicals and ethylene. Main sources: W0112, W0160, W0161, W0039, W0007.

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Ethylene operating rate (production ÷ capacity) | Price, margin | Moves with margins or slightly ahead. 94% (1989) fell to 83% (1993) and prices stayed low. A "shortage" is only a 2–3% shortfall. | W0112 p.50–52, 101 | Partly: FRED CAPUTLG325S (all chemicals) |
| Feedstock prices: naphtha, ethane, propane, natural gas | Variable cost, about half of cracker cost | Moves with margins. Variable cost is raw materials plus utilities minus coproduct credits. Expensive US gas in 2001 cut profits. | W0112 p.52, 98–102 | Partly: Henry Hub, Brent |
| Coproduct prices (propylene, butadiene) | Margin offset | Flexible crackers switch feedstocks daily on these prices. | W0112 p.98–102; W0161 p.68 | **No** |
| GDP; end markets (autos, consumer goods) | Volume | GDP growth leads chemical growth (Granger tests). | W0039 p.84, 303; W0160 p.467 | Yes: GDPC1, INDPRO, IPG325S |
| Capacity announcements | Future margin (negative), capex | **Leads.** "Facilities built at the top of the cycle will come onstream during its decline." The cycle runs 4–5 years. | W0112 p.50–52; W0160 p.496 | Document route |
| Oil-price shocks; inventory revaluation | Margin, working capital | 1974 and 1979 were good years partly because inventories were revalued upward. Later, overcapacity stopped cost pass-through. | W0160 p.525; W0039 p.128, 261 | Yes: oil prices |

Mechanisms:

- **High fixed cost and low variable cost cause chronic overcapacity.** Plants run full and cut prices (W0112 p.50).
- **Booms fund capacity that arrives in the bust**, the "old paradigm" (W0112 p.50–52; W0160 p.544).
- **Feedstock sets the cost position.** Ethane-based and Middle East producers beat naphtha-based Europe and Japan (W0112 p.101–102).

### Construction materials, paper and packaging

Coverage: **thin**. The library has no economics book on cement, aggregates or packaging, and nothing on cement or containerboard prices, shipments or operating rates. W0090 (packaging) is technical only.

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Cement use per head | Demand | A warning sign: every country above about 1 t per head per year later saw its construction bubble burst. Spain was at 1,300 kg in 2007. | W0143 p.287 | **No** |
| Kiln fuel (coal, petcoke); electricity (70–130 kWh/t) | Cement cost | Energy-intensive. Grinding and the kiln use more than 80% of the electricity. | W0143 p.168–169 | **No** |
| Aggregate haul distance; diesel | Delivered cost | About 80% moves by truck. Longer hauls raise diesel cost sharply. | W0285 s.18 | Partly: diesel |
| Highway and public construction spending | Aggregates demand | Descriptive only. | W0285 s.9; W0143 p.278 | Yes: TTLCONS |
| Wood and chips, steam, chemicals, labour, transport | Pulp and paper cost | These "mainly determine" production cost. | W0096 p.182, 189 | **No** |
| Recovered paper prices (old corrugated containers, old newspapers) | Recycled-mill feedstock | "Mainly determined by demand." Collection is uneconomic beyond about 50 miles. | W0096 p.205–206 | **No** |
| Mill operating rate vs break-even; pulp inventory | Margin, working capital | Fixed costs are high, so operating rate drives profit. When demand is soft, inventory ties up working capital. | W0096 p.187 | Partly: IPG322S |

---

## 4. Industrials and transportation

"s.N" is an EPUB section (W0032, W0041, W0081, W0136, W0182, W0209, W0283). The OCR text of W0015 is garbled, so its points are paraphrased cautiously.

### Aerospace and defense

Coverage: **moderate**. Main sources: W0052 *Democracy's Arsenal*, W0278 *The Sporty Game*, W0032 *Boeing Versus Airbus*, W0081.

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Airline profits and traffic growth | Commercial aircraft orders | **Leads orders.** Profit and traffic booms set off order waves. | W0081 s.15–16, s.181 | Partly: LOADFACTOR |
| Orders vs deliveries | Revenue; cash on delivery | Deliveries come 2–3 years after orders, often into the next downturn, which brings deferrals and cancellations. | W0081 s.15–16; W0032 s.14 | Filings |
| Units built on a programme (learning curve) | Unit cost, margin | Price is set off the cost of unit 300–400, so early units lose money. | W0278 p.35, 41; W0032 s.7 | Filings |
| Programme cash flow | Capex, working capital | Cash is deepest 4–5 years after launch. Break-even takes 12–14 years, or never if the programme slips. | W0278 p.36–37 | Filings |
| DoD procurement budget authority; war supplementals; RDT&E | Defense revenue | Booms in wars, then a "procurement holiday": $108.8bn (1989) to $50.6bn (1996) in FY07 dollars. Supplementals reached $189bn (FY08). | W0052 p.42–43, 48, 63 | **No** (DoD Green Book) |
| Contract type (cost-plus vs fixed-price) | Margin, risk | Cost-based contracts earn a low, regulated-like fee. Fixed-price development work has seen very large overruns. | W0052 p.195, 198 | Filings |
| Defense return on sales vs ROE | Returns | Return on sales is only about 1–2% plus award fee, but ROE is high because the government funds the capital. | W0052 p.229–230 | Computed |

### Machinery, capital goods and electrical equipment

Coverage: **thin**. There is no dedicated book, and nothing on electrical equipment demand.

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Machine tool orders vs GDP and auto output | Revenue | **Bullwhip effect.** In 1961–91, GDP moved ±2–3%, autos ±20% and machine tool orders ±60–80%. | W0041 s.13 | Partly: NEWORDER, DGORDER |
| Backlog; book-to-bill | Revenue visibility | A falling backlog is a red flag. Backlog can be gamed or cancelled if customers' economics turn: $4bn of GE oil and gas backlog unravelled after oil fell. | W0041 s.13; W0072 s.26; W0073 p.572; W0136 s.40 | Filings |
| Inventory vs end demand | Working capital | GE Power kept building turbines into a slowing market, which tied up cash. | W0136 s.5, s.53 | Filings |
| Changes in service-contract estimates | Earnings vs cash | They produced paper profits worth over a quarter of GE Power's 2016 profit. | W0136 s.48, s.63 | Filings |
| Input costs on fixed-price, long-lead contracts (steel) | Margin | Shipyards that sold VLCCs in 2003 lost money on the 2006 deliveries. | W0141 p.655 | Partly: CFTC hot-rolled coil |
| Stage payments | Working capital | Terms improve in strong markets. | W0141 p.233 | Filings |

### Transportation

Coverage: **strong**. Main sources: W0141 *Maritime Economics*, W0081 and W0239 (airlines), W0182 and W0015 (rail), W0216 (trucking).

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| **Airlines:** yield, load factor, unit cost (break-even load factor) | Revenue, margin | Profit comes from unit revenue against unit cost; no single measure is enough. Yields collapse in downturns. | W0239 p.71; W0081 s.16–17, s.112–113, s.151–152 | Partly: LOADFACTOR |
| Jet fuel | Cost | 11% of costs (1994) up to 20–30% (2008). Peaked near $4/gal in mid-2008. | W0081 s.58, s.66–67; W0239 p.484 | Yes: EIA jet fuel |
| Airline labour | Cost | The largest cost item, about 20–25% of costs. Cut in downturns and through Chapter 11. | W0081 s.69, s.97 | **No** |
| Income and fares | Traffic | Example elasticities are price −1.4 and income +1.4. Air freight fell 22.6% year on year in December 2008. | W0081 s.120, s.136, s.180 | Yes: DSPIC96 |
| Traffic forecast → seat-miles (ASMs) → fleet | Capex | The planning chain from traffic to fleet to cash flow. | W0239 p.178 | Filings |
| **Shipping:** freight rates, time-charter earnings | Revenue | Very volatile near full capacity. VLCCs went from $80k/day (December 2000) to $10k/day (2002). | W0141 p.154, 198–199 | **No** (Baltic indices, partly paid) |
| World industrial production; sea trade | Demand | The single biggest influence. Sea trade recessions coincided with world recessions. | W0141 p.165–166 | Partly: INDPRO (US only) |
| Orderbook vs fleet; deliveries | Future capacity | The orderbook shows the fleet 12–18 months ahead. Order-to-delivery takes 1–4 years. | W0141 p.164, 182, 198 | **No** |
| Second-hand vs newbuild ship prices | Capex cycle | High rates lift second-hand prices, then newbuild orders follow, and the fleet grows 2–3 years later. | W0141 p.191, 237, 656 | **No** |
| Scrapping, lay-up, steaming speed | Effective supply | Owners respond to rates. | W0141 p.186–187 | **No** |
| Bunker fuel | Voyage cost | About 47% of voyage costs. | W0141 p.258, 269 | Partly: Brent |
| **Rail:** operating ratio, car and locomotive counts, dwell | Margin, capex | Margins come from asset use: Harrison cut CSX's locomotives by 30% to lower the operating ratio from 69.4 to 65–66. | W0182 s.14, s.20 | Filings |
| Rail capex ÷ revenue; revenue per ton-mile; traffic mix | Capex, revenue | About 18% of revenue is reinvested each year. Real rates fell after deregulation. | W0015 p.129, 183, 222 | Partly: RAILFRTCARLOADSD11 |
| **Trucking:** volumes, capacity, rates | Revenue | In 1981, volumes fell into deregulation overcapacity and discounts reached 70%. | W0216 p.38 | Yes: TRUCKD11, Cass indices |
| Diesel; fuel surcharge lag | Margin | Surcharges lag rising fuel prices. | W0216 p.173, 210 | Yes: EIA diesel |
| Driver pay and turnover | Cost | Turnover costs the industry billions of dollars a year. | W0216 p.25, 57, 191, 211 | **No** |

Mechanisms:

1. **The shipping cycle runs from rates to orders to late deliveries to a collapse in rates** (W0141 p.164–198).
2. **Airlines over-order at the top**, and the capacity lands in the downturn (W0081 s.15–17).
3. **Fuel is the swing cost in every mode** and is passed through late (W0081 s.58; W0141 p.258; W0216 p.210).
4. **Rail margins come from asset use**, set against heavy fixed reinvestment (W0182 s.14; W0015 p.183).

### Business and professional services, including staffing and waste

Coverage: **thin**. Main sources: W0209 (staffing), W0283 (Waste Management), W0158 (outsourcing). The library has almost no quantitative series here.

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Use of temporary workers | Staffing revenue | Temps are employers' first adjustment margin in slowdowns. | W0209 p.240, 254–255 | Yes: TEMPHELPS |
| Agency markup over temp wages | Gross margin | An average 34% markup, against a 42% loaded cost for permanent staff. | W0209 p.254 | **No** |
| Recovery shape ("jobless recovery") | Demand mix | After 1991, GDP rose but few permanent jobs followed. | W0209 p.271 | Yes: PAYEMS, GDPC1 |
| Landfill disposal prices; airspace; regulation (RCRA) | Revenue, cost, capex | Landfills fell from about 20,000 to under 3,000 as rules tightened, and prices rose to about $100/t in Philadelphia. | W0283 s.17, s.26 | **No** |
| Recycled commodity prices | Margin | Squeezed margins in the early-1990s downturn. | W0283 s.27 | **No** |
| Client price pressure vs vendor wages and FX | Outsourcing margin | Seen in the 2008–09 crisis. | W0158 p.225 | **No** |

---

## 5. Consumer

"s.N" is an EPUB section. Coverage:

- **Strongest:** retail (W0265, W0190) and hotels (W0107, W0293).
- **Moderate:** restaurants, leisure, grocery and clubs.
- **Thin:** autos (mostly narrative), tobacco and beverages (company histories), household products (W0191 only) and e-commerce economics.

No book discusses consumer sentiment or housing wealth as a driver for a particular sector.

### Retail and e-commerce

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Inventory growth vs sales growth | Working capital, then gross margin | **Leads.** Inventory growing faster than sales predicts markdowns and earnings misses, and analysts overestimate those retailers. | W0265 s.7 | Filings |
| Same-store sales | Revenue; incremental margin falls to cash | Coincident. Comps can be "bought" with inventory (Home Depot 2002–03), so read them against inventory. 1% more inventory brings about 0.22% more sales. | W0265 s.7; W0190 p.193 | Filings |
| Inventory turns adjusted for markup, capital intensity and sales surprise | Working capital | 10% more markup gives 2.3% fewer turns. Kroger turns about 14×, Gap about 7×. | W0265 s.7 | Computed |
| Stock market returns (wealth effect) | Discretionary revenue | Moves with sales, most strongly for high-margin retailers. Including index returns improves sales forecasts. | W0265 s.7 | Needs prices |
| Saving rate, home-equity borrowing, deleveraging | Revenue | Structural. Consumption rose from about 62% to 70% of GDP, funded by less saving and home-equity loans. | W0265 s.15 | Partly: PSAVERT |
| Unemployment; gasoline price | Discount-store revenue | Coincident. Gasoline above $2 squeezed Wal-Mart shoppers. | W0274 s.11, s.16 | Yes: UNRATE, EIA retail gasoline |
| Census monthly retail trade | Revenue benchmark | Named as the source for category sales. | W0190 p.86 | Yes: RSAFS, RSXFS |
| Weather | Revenue, inventory mix | Retailers subscribe to weather forecasts. | W0190 p.344 | **No** |
| Occupancy (percentage leases); sales per square foot | Cost, productivity | Rent rises with sales above a breakpoint. Sales per square foot is "the" store-strength metric. | W0190 p.246; W0264 s.19 | Filings |
| Fulfilment cost | E-commerce cost | Robots cut operating cost by 20%. | W0188 s.12 | Filings |

Mechanisms:

- **Inventory is the leading indicator.** Markdowns cut cash before reported earnings fall (W0265 s.7).
- **Operating leverage on comps is large** (W0265 s.7).
- **Income polarization helps luxury and discount formats** (W0264 s.14).

### Autos and auto parts

Coverage: **thin**.

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Interest rates, bank lending, stock prices | Durables spending | Easier money raises household wealth and cash flow. | W0058 p.652, 658–659 | Yes: rates, TOTALSL |
| Auto credit and loan securitization | Volume | About 85% of vehicles are financed. In 2008, credit froze and GM North America revenue fell 33%. | W0099 s.19; W0155 s.30 | Partly: TOTALSL |
| Gasoline price | Truck and SUV mix, and so margin | **Fast.** Above about $3/gal, SUV and pickup sales crash (GM −24% in September 2005). | W0155 s.10, s.28 | Yes: EIA retail gasoline |
| Total vehicle sales | Revenue; plant break-even | Chrysler said it would "crash" at 10 million US units. | W0155 s.33 | Yes: TOTALSA |
| Light-truck share | Mix, margin | Rose from 10% to about 50% by 2001. | W0037 p.167 | **No** |
| Incentives and rebates | Margin | Pull demand forward and erode margin. | W0155 s.8, s.10 | **No** |
| Used-vehicle and lease residual values | Captive finance write-downs | Ford took an $8bn charge on SUV leases. | W0155 s.30; W0148 p.541 | **No** (Manheim index) |
| Retiree health and pension costs | Fixed cost | GM spent $4.8bn a year on health care. | W0155 s.25 | Filings |
| Automaker production | Supplier revenue, working capital | Delphi's fortunes were tied to GM volumes. | W0155 s.10–11 | **No** |

Mechanisms:

- **Push production.** Dealer inventory and incentives absorb the gap between factory output and demand (W0259 s.20; W0275 s.27).
- **Credit is a demand channel** (W0155 s.30).

### Restaurants, hotels and leisure

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Discretionary income | Restaurant revenue, mix | In downturns, people eat out less and trade down. | W0273 p.33 | Yes: DSPIC96 |
| Food cost; prime cost (food + labour) | Margin | Prime cost should be 55–60% of sales. | W0273 p.139–140 | Partly: CPI food |
| Minimum wage | Labour cost | Fast food employs the most minimum-wage workers. The real minimum wage fell about 40% in 1968–90, when the chains grew fastest. | W0069 s.28 | **No** |
| Beef, cattle, seafood | Food cost | McDonald's is the largest US buyer of beef. | W0069 s.46; W0273 p.63 | Yes: CFTC live cattle |
| Occupancy, utilities | Fixed cost | Rules of thumb: occupancy at most 8% and utilities at most 4% of sales. | W0273 p.482 | Filings |
| Real GDP | Hotel room demand | Room demand grows at about 75% of the rate of real GNP. | W0107 p.73 | Yes: GDPC1 |
| CPI | Hotel average daily rate (ADR) | ADR tracks CPI and falls behind it when demand weakens. | W0107 p.73 | Yes: CPIAUCSL |
| Occupancy × ADR = RevPAR | Rooms revenue | Coincident. | W0107 p.118, 274; W0293 p.219 | **No** (STR, paid) |
| Hotel supply pipeline; mortgage availability | Occupancy, rate | **Lags.** Rooms take 2–3 years to build and open after the peak, so hotel recovery lags the economy. | W0107 p.73, 193 | **No** |
| Recreation spending ÷ disposable income | Leisure revenue | About 5–6.5% for decades. | W0064 p.48–49, 61 | Partly: PCE |
| Casino visitors × spending per visitor | Gaming revenue | Both fall in recessions, and operators are highly leveraged. | W0064 p.490–491 | **No** |

Mechanisms:

- **Hotel cycle.** A construction boom delivers rooms after the peak (W0107 p.73).
- **"Contracyclical" leisure is "largely erroneous".** Movie tickets hold up early in a recession and falter late (W0064 p.122).

### Food, beverage and tobacco

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Food demand (low income elasticity) | Revenue stability | Stable over the cycle. Coffee, chocolate and beef are the exceptions. | W0006 p.36 | — |
| Agricultural commodity prices | Cost of goods | Driven by supply and weather. Coffee and cocoa swing most. | W0006 p.36, 145 | Yes: CFTC corn, soybeans, wheat, sugar, coffee |
| Sugar and corn syrup (HFCS) | Beverage cost | HFCS saved 20% against protected sugar. Who carries the sugar risk depends on the syrup contracts. | W0084 s.23, s.26, s.38 | Yes: CFTC sugar, corn |
| Retail soft-drink price; weather | Volume | Price increases cut US volume 1% (1999). | W0084 s.44, s.46 | **No** |
| Cigarette price and excise tax | Volume vs price | Short-run elasticity is 0.3–0.5. The 1998 settlement price rise cut consumption 8.3%. | W0228 s.19 | **No** |
| Alcohol prices | Volume | Beer short-run elasticity is 0.2–0.4, and about 60% higher in the long run. | W0228 s.19 | **No** |
| Depth of price promotions | Margin | A 10% price cut needs 33–50% more volume to break even. | W0110 s.15 | **No** |

Mechanisms:

- **Tax rises gave cover for price rises** but invited discount brands (W0022 s.24).
- **Trade loading separates shipments from consumption** (W0022 s.24).

### Household products, grocery and warehouse clubs

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Food price inflation or deflation | Grocer margin, expense ratio | In the 1920–21 food deflation, A&P's expense ratio rose from 15% to 18%. | W0244 s.12 | Yes: CUSR0000SAF11 |
| Tonnage per store | Revenue | Price cuts raised tonnage (1936). | W0244 s.17, s.25 | Filings |
| Inventory in weeks of sales | Working capital | A rise relative to sales signalled decline. | W0244 s.14, s.25 | Filings |
| Membership fees | Revenue, margin | A $25 fee was about 2.5% of purchases and funded lower prices. | W0200 p.142 | Filings |
| Accounts payable ÷ inventory | Working capital | Over 120% at Price Club: "suppliers were financing" growth. | W0200 p.162–163 | Computed |
| Labour share of sales | Cost | 12–16% at a typical supermarket, 6% at ALDI. | W0190 p.68 | Filings |
| Private-label share | Margin | 19% of grocery sales, and it grew in the recession. | W0264 s.14; W0190 p.379 | **No** |
| Raw materials (fats, oils) | Manufacturer cost | Price changes trigger stockpiling by wholesalers. | W0191 s.8 | Partly: CFTC soybeans |

Mechanisms:

- **Negative working capital turns growth into cash** (W0200 p.162–163).
- **Shipments are not consumption.** Wholesaler stockpiling causes "alternating slack and heavy demand" (W0191 s.8).
- **Retailer buying power squeezes vendors** (W0274 s.9, s.13).

---

## 6. Health care

### Pharma and biotech

Main sources: W0163 (Schweitzer), W0245, W0057, W0220, W0248.

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Patent expiries; number of generic entrants | Revenue (brand price and volume) | **Leads, and the timing is known in advance.** Generics are 80–85% cheaper. Real brand prices fell only after more than 15 generic entrants. | W0163 p.116–117; W0220 p.58 | **No** (FDA Orange Book) |
| Effective patent life; exclusivities (Hatch-Waxman, 7-year orphan, 6-month pediatric) | How long revenue lasts | Leads. Mean effective life is about 11.7 years after 1984. | W0163 p.334; W0245 s.29 | **No** |
| List vs net price (rebates) | Net revenue | Moves with revenue. Invoice prices rose 4.3–6.6% a year in 2018–21 while net prices ran −2.9% to +1.7%, so list price misleads. | W0248 p.399–400; W0245 s.17 | **No** |
| Drug spending growth by volume and unit cost | Industry revenue | Explained by Rx volume, generic share, expiries and launches. | W0248 p.561–562 | Partly: CPIMEDSL |
| Phase success rates; approvals | Future revenue, R&D cost | Leads by years. 11.8% of drugs reach approval from Phase I, at about $2.6bn per approval and about 97 months in clinical phases. | W0163 p.61, 327; W0220 p.151 | **No** |

Mechanisms: generic entry is a scheduled revenue cliff (W0220 p.58). Pricing power rests on patents, since marginal cost is far below price, with a Lerner index of at least 0.72 (W0163 p.237, 327). Rebates separate list from net price, so model net (W0248 p.399).

### Medical devices and life-science tools

Coverage: **thin**, and almost nothing on life-science tools. Main sources: W0247, W0248.

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Hospital payment regime (cost-based → prospective → capitation) | Margin | Structural. Pushes hospitals to contain costs, and the pressure passes to suppliers. | W0247 p.267 | Document route |
| Group purchasing organisation (GPO) contracts; hospital consolidation | Revenue, price | The top 125 systems control 54% of acute-care spend and use GPO prices as ceilings. Losing a contract can be "disastrous". | W0247 p.267, 278; W0248 p.102 | **No** |
| Procedure volumes; physician preference items | Volume, mix | Physician preference protects premium implant pricing. | W0247 p.267–271 | **No** |

### Providers, payers and services

Main sources: W0088, W0092, W0105, W0228, W0247.

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Admissions, visits, occupancy | Revenue against high fixed cost | Moves with revenue. Falling volume leads to cuts in labour and inventory first. Average occupancy is 49.5%. | W0092 p.224–225; W0088 p.243 | Partly: CES6562000001 (employment) |
| Payer mix (Medicare share) | Revenue per unit | Measures exposure to prices "set by political … processes". | W0092 p.226; W0088 p.245 | Filings |
| Medicare and Medicaid payment-to-cost ratios | Margin; cost shifted to private payers | Both fell to about 90% by 1993. | W0228 s.30 | **No** (MedPAC) |
| Medical cost trend | Payer cost (medical loss ratio) | **Payer margins lag cost trend by up to a year**: premiums are set ahead, and underpricing causes "unrecoverable losses for an entire year". | W0105 p.208–212 | Partly: CPIMEDSL |
| Medical loss ratio (MLR) floors (80% / 85%) | Payer margin cap | One-sided: rebates are paid above the cap, while losses below it are kept. | W0105 p.209–210 | Rule, not series |
| Claims incurred but not yet reported (IBNR); actual vs expected claims | Reserves | Tracked monthly. The first sign that cost trend is running above pricing. | W0105 p.229 | Filings |

---

## 7. Financials

### Banks

Main sources: W0025 (Rose), W0213 (Frost), W0117, W0111, W0192, W0058.

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Yield-curve slope | Net interest margin | Banks lend long and borrow short, so a flat or inverted curve squeezes margin. An inverted curve suggests recession ahead. | W0025 p.244–245; W0058 p.177–178 | Yes: T10Y2Y, T10Y3M |
| Rate direction vs repricing gap | Net interest margin | Asset-sensitive banks suffer when rates fall; liability-sensitive banks suffer when they rise. | W0025 p.251, 307 | Filings |
| Deposit cost; core-deposit share | Funding cost | When rates rise, new money costs more than the bank's historical cost of funds. | W0025 p.422, 429 | Partly: DPSACBW027SBOG (volume) |
| Loan growth vs nominal GDP | Interest-earning assets | **Lags.** Loans outgrow GDP in booms and take 12–18 months to recover after downturns. | W0213 p.470 | Yes: TOTLL, GDP |
| Nonperforming loans (NPLs), charge-offs, provisions, allowance ÷ loans | Credit cost | **Lags, and management controls the timing.** Provisions shift timing, not losses; banks tend to under-provide. | W0025 p.210; W0213 p.240–242; W0117 p.25 | Yes: DRALACBS, CORALACBN |
| Common equity tier 1 (CET1) and other capital ratios; 2.5% buffer | Payouts | Inside the buffer, dividends are restricted (100% retention at 4.5–5.75% CET1). | W0192 s.21; W0025 p.517 | Filings |

The bank-specific books say little about lending standards (W0025 p.549 is loan-policy text only). The macro books cover them: see section 1 (W0343 p.147; W0058 p.228–229).

### Insurance

Main sources: W0345 and W0344 (Dionne), W0176, W0358, W0116, W0135, W0262.

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Combined ratio | Underwriting margin | Above 100 means an underwriting loss, which investment income may offset. | W0176 s.177, s.186 | Filings |
| Industry capital and surplus (lagged) | Premium rates | **Leads price.** Prices rise after capital falls, and negative shocks matter more than positive ones. | W0345 p.358, 680–682 | **No** |
| Catastrophe losses; reinsurance rate-on-line | Reinsurance price, capacity | Prices spike after big events (1992's Hurricane Andrew, the 2005 season) and then fade, even in regions the event didn't hit. | W0345 p.580, 681; W0358 p.149; W0116 p.292 | **No** |
| Interest rates; investment yield | Break-even premium | Higher yields allow "cash-flow underwriting" below cost. Premiums move together with rates over the long run (cointegrated). | W0176 s.102; W0345 p.675; W0344 p.41 | Yes: Treasury yields |
| Claims inflation (medical, social, fraud) | Loss cost | Liability losses kept rising after general inflation slowed (1980s). Fraud is 5–10% of claims. | W0344 p.675; W0176 s.63, s.617 | Partly: CPIMEDSL |
| Life insurers: earned minus credited spread; lapses | Spread income, outflows | Lapses jump when market rates exceed credited rates. | W0135 p.494, 695, 849; W0262 p.61 | Partly: rates |

Mechanism: a capital shock leads to a hard market, capital is rebuilt, and then prices are cut again. Capital is the leading variable (W0345 p.682).

### Asset managers, brokers and exchanges

Coverage: **thin**. One industry guide (W0038) and one market-microstructure book (W0290).

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Market level → assets under management (AUM) | Fee revenue | Moves with revenue. Margins are "most sensitive to levels of AUM" and fell 5–8 points from 35–40% peaks in 2008–09. | W0038 p.72, 80 | **No** (needs prices) |
| Net flows | AUM growth | The key input for a valuation model. Institutional money is stickier than retail. | W0038 p.77, 80 | **No** (ICI) |
| Fee rate; active vs passive mix | Revenue yield | The shift to passive cuts fee rates. | W0038 p.63, 80 | Filings |
| Short rates vs rate paid on client cash; margin loans | Broker interest revenue | Brokers earn the spread on client balances. | W0290 p.168 | Yes: DFF, SOFR |
| Trading volume | Exchange and dealer revenue | Not comparable across venues because dealer markets double-count. | W0290 p.61, 306 | **No** |

---

## 8. Technology, communication, utilities and real estate

"sec.N" is an EPUB section. Coverage:

- **Strong:** real estate, utilities, media (W0064).
- **Moderate:** semiconductors, telecom (mostly regulation).
- **Thin:** software. The one software book (W0222) is from 2004 and covers licences, not SaaS.
- **Nearly absent:** hardware, IT services and internet platforms.

No book uses the term "spark spread".

### Software and SaaS

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| New licence fees | Revenue; gross margin of about 97–99% | **Falls first** in a downturn, when customers "postpone purchasing decisions". | W0222 p.40, 50, 56–57 | Filings |
| Maintenance and services revenue (installed base) | Recurring revenue | **Lags licences.** It "will decline if product sales decline, but with a lag." Maintenance runs at about 15–20¢ a year per $1 of licences. | W0222 p.40–41, 77, 293 | Filings |
| Bookings, backlog, book-to-bill | Future revenue | Forward-looking, but can be manipulated, so check the definition. | W0072 sec.26; W0073 p.572 | Filings |
| Average revenue per user (ARPU), retention, customer acquisition cost | Customer-based DCF | Retention and acquisition cost drive the value of the customer base. | W0299 p.914–920 | Filings |

### Semiconductors and equipment

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Industry sales growth (SIA/WSTS) | Revenue | Boom and bust lasting years: +36.8% in 2000, −32% in 2001. | W0292 sec.11 | **No** (SIA monthly, free) |
| Memory prices | Revenue, margin | Behave like a commodity; the most volatile segment and the one that sets the cycle's size. | W0292 sec.11 | **No** |
| R&D (15–20% of sales) and capex (8–20%) | Cost, capex | Kept up in downturns, so margins swing with sales. | W0292 sec.11 | Filings |
| Fab utilization | Margin | High fixed cost keeps fabs running even below full cost. | W0292 sec.6, sec.11 | **No** |
| Orders and lead times along the chain (bullwhip effect) | Revenue for upstream tiers | Each tier amplifies the swing; equipment makers feel they are "careening off a cliff". Lead times reached a year in 2021. | W0041 sec.13; W0292 sec.11 | Partly: IPG3344S |
| Book-to-bill | Forward orders | "Closely watched … particularly in the semiconductor sector." | W0230 sec.179, sec.194 | Filings |

### Hardware and IT services

Coverage: **very thin**. The library has no series on IT spending and no data on PC unit cycles.

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Hardware vs services revenue mix | Margin | Both have lower gross margins than software; services give recurring growth. | W0222 p.119, 310–311 | Filings |
| IT budgets | Services demand | Put on hold in 2001–02, and sales cycles lengthened. | W0222 p.244, 253 | **No** |

### Telecom

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Subscriber additions; churn | Revenue | **Leads:** additions are "often a good leading indicator of upcoming revenue". | W0072 sec.26; W0230 sec.194 | Filings |
| ARPU | Revenue | Definitions differ between companies, so make them consistent first. | W0072 sec.26 | Filings |
| Coverage × penetration × revenue per customer | Revenue, operating leverage | Fixed-cost networks, so revenue is the key driver. | W0074 sec.13 | Filings |
| Network capex; spectrum auctions | Capex | Each generation needs new spectrum. The UK 3G auction cost about $34bn. | W0231 sec.16; W0101 p.267 | **No** (FCC auction data) |
| Price caps (inflation − X) vs rate-of-return rules | Revenue ceiling; incentive to invest | Rate-of-return rules encouraged heavy capex. | W0102 p.248; W0313 p.181 | Document route |
| Termination and access charges | Revenue being lost | US terminating access fees fell toward $0 by 2019. | W0231 sec.16; W0101 p.289 | Document route |
| Income per head; price elasticity | Penetration | Broadband price elasticity is −0.6 to −1.4 and falls as penetration rises. | W0101 p.187–191, 274 | — |

### Media, entertainment and internet platforms

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Total advertising vs GDP, consumer spending, corporate profits | Broadcast and print revenue | Moves "in tandem" with spending, and corporate profits are "perhaps the most important influence". Advertising holds at 1–2% of GDP. | W0064 p.50, 87, 367–369 | Partly: GDP, PCE (no profits series yet) |
| Local vs national advertising; election and Olympic years | Station revenue | Local ads are cut first in recessions. | W0064 p.369 | **No** |
| CPM | Ad price | Rising CPMs offset falling viewing. | W0064 p.356–358 | **No** |
| Classified advertising | Newspaper revenue | The category most tied to the economy, and moves inversely with interest rates. | W0064 p.438 | **No** |
| Box office; recreation spending ÷ disposable income | Film revenue | Holds up early in a recession and falters late. | W0064 p.61, 122–124 | Partly: PCE |
| Cable EBITDA margin, subscribers, retransmission fees | Cash flow, financing | Capitalised costs flatter EBITDA. Retransmission fees rose from about $0.74bn (2009) to about $5bn (2017). | W0064 p.381, 406–416 | Filings |
| Film cost amortisation vs additions | Earnings vs cash | Amortisation runs at 37–52% of revenue. | W0064 p.237 | Filings |

Mechanism: advertising follows corporate profits. The best entry point is when the economy is "emerging from recession" (W0064 p.367, 618).

### Utilities, power markets and renewables

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Allowed vs earned ROE vs cost of capital | Earnings, price to book | Allowed ROE above the cost of capital puts the stock above book value. | W0189 p.44; W0296 p.44, 259–263 | Document route (rate cases) |
| Regulatory lag; test-year type | Earnings erosion | With a historical test year, inflation erodes earnings. | W0189 p.24; W0296 p.27–28 | Document route |
| Fuel adjustment clauses | Fuel cost pass-through | Lower regulatory risk. | W0189 p.59, 533 | Filings |
| Rate base; construction work in progress (CWIP); AFUDC | Earnings quality, external financing | AFUDC is non-cash income. Big construction programmes need external funding and strain coverage. | W0189 p.63–64, 103, 260 | Filings |
| Bond yields | Utility share price | "Highly interest-sensitive". | W0189 p.308; W0296 p.210 | Yes: DGS10, BAA |
| Gas price (the marginal unit) | Wholesale power price | Gas plants set the power price. | W0059 sec.9 | Yes: Henry Hub |
| Merit order; inframarginal rent; capacity prices | Generator margin, investment | Price minus variable cost pays the fixed costs. High prices bring capacity, which then lowers prices. | W0171 p.80, 133–141, 200, 211 | **No** (ISO capacity auctions) |
| Heat rate × fuel cost; utilisation | Plant break-even | Break-even price at a target return. | W0091 p.268–287 | **No** |
| GDP elasticity; heating and cooling degree days | Load growth | Demand is inelastic to GDP in developed countries; weather enters demand models. | W0062 p.76, 130, 143 | Partly: IPG2211S (no degree days) |
| Renewable forecast error | Imbalance cost | Can be "quite significant". | W0091 p.137 | **No** |

### REITs and commercial real estate

Coverage: **strong**.

| Series | What it moves in cash flow | How the library says to read it | Source | In repo? |
|---|---|---|---|---|
| Cap rate = real risk-free rate + risk premium + liquidity premium − real growth | Asset value | Inflation cancels out. The premiums are countercyclical. | W0184 p.181–185 | Partly: DFII10 |
| Flow of debt funds | Pricing | "The flow of debt funds, more so than interest rates, is the dominant determinant of real estate pricing." | W0184 p.185, 375; W0121 p.146 | Partly: DRCRELEXFACBS, TOTLL (no commercial real estate lending flow) |
| Vacancy, rent, absorption, starts, completions | Net operating income (NOI) | The five core space-market variables. | W0042 p.138–140; W0020 p.25–29 | **No** (mostly paid: CoStar) |
| Construction pipeline | Future supply, rents | **Lags demand.** A 3-year construction lag produces about an 11-year cycle. | W0042 p.146–149; W0184 p.371–372 | Partly: TTLCONS |
| Metro employment growth | Office demand | Office vacancy went from about 8% to about 18% in 2001–03. | W0184 p.138, 368 | Partly: PAYEMS (national only) |
| Lease expiries; rent reversion | Revenue | Office cash flows lag the market. | W0042 p.855; W0020 p.31; W0121 p.106 | Filings |
| Same-store NOI; FFO and AFFO | Internal growth | FFO is levered and is not true cash flow. | W0121 p.165–172; W0042 p.626 | Filings |
| Interest rates | REIT prices, debt cost | Usually negative, but REITs' correlation with bonds is low (0.10). Triple-net REITs behave like bonds. | W0121 p.104, 333–336 | Yes: Treasuries |
| REIT index vs appraisal indices | Price discovery | **REITs lead.** The REIT index "moves first and fastest". | W0042 p.707–709 | Partly: COMREPUSQ159N |

Mechanisms:

- **Space markets drive NOI; capital flows drive cap rates.** These are two separate cycles (W0253 sec.13; W0042 p.56).
- **Supply lags cause overbuilding** (W0184 p.368–372).
- **External growth depends on the share price premium to NAV and the acquisition spread** (W0121 p.184; W0042 p.638).

---

## 9. Gaps for the data repo

Series the library treats as drivers but the repo doesn't list yet. The economy-wide and remaining industry sections may add more.

| Series | Industry | Likely source |
|---|---|---|
| Rig count | Oil and gas | Baker Hughes (free, weekly) |
| Crack spread | Oil and gas | **Computed** from EIA spot prices already in the repo |
| Futures curve shape (contango or backwardation) | Oil and gas, metals | Exchange settlement prices (CFTC data has positions, not prices) |
| Crude quality price gaps (heavy vs light, sour vs sweet) | Refining | EIA or paid |
| LME inventories; treatment and refining charges | Mining | LME (partly paid) |
| Petrochemical coproduct prices | Chemicals | Paid |
| Patent and exclusivity expiries | Pharma | FDA Orange Book and Purple Book (free) |
| Industry capital and surplus; catastrophe losses | Insurance | Document route or paid |
| Fund flows | Asset managers | ICI (free) |
| Corporate profits; profit share of GDP | Economy | FRED (free) |
| Investment share of GDP; change in private inventories | Economy | FRED / BEA (free) |
| Household debt ÷ income | Economy | FRED / Fed Z.1 (free) |
| DoD procurement budget authority | Aerospace and defense | DoD Green Book (free, annual document) |
| Ship freight rates; orderbook; second-hand prices | Shipping | Baltic Exchange, Clarksons (mostly paid) |
| Landfill disposal prices | Waste | Document route |
| Used-vehicle prices | Autos | Manheim index (free headline) |
| Hotel RevPAR, supply pipeline | Hotels | STR (paid) |
| Minimum wage | Restaurants | DOL / FRED (free) |
| Semiconductor industry sales | Semiconductors | SIA/WSTS (free monthly) |
| Memory prices | Semiconductors | Paid |
| Heating and cooling degree days | Utilities | NOAA (free) |
| ISO capacity auction prices | Utilities | ISO websites (free documents) |
| Vacancy, rent, absorption | REITs | CoStar and similar (paid); REIT filings |

Reading-list gaps (no library coverage): cement and containerboard economics, packaging demand, life-science tools, exchanges, electrical equipment demand, staffing bill rates, health care labour cost, SaaS metrics (net retention, ARR), hardware and IT spending cycles, internet platform metrics, spark spreads. The economy-wide books don't explicitly discuss jobless claims, building permits or unit labour costs, although the repo already holds the first two.
