# ProfitLens | Shared data handoff (technical review)

**Canonical preparation:** preprocessing/prepare_dominicks.py, copied unchanged from Shifa's reviewed branch. The preprocessing notebook uses the same function and independently audits the source. The old 1994-only version remains in commit c8b7fba and the local ignored cleaned_1994.csv on Salma's computer.

## Reproduce locally
1. Download unchanged official woat.csv, upcoat.csv, wptw.csv and upcptw.csv from https://www.chicagobooth.edu/research/kilts/research-data/dominicks into data/raw.
2. Install the needed dependencies. Run python preprocessing/prepare_dominicks.py from the repo root OR Run All in preprocessing/data_cleaning.ipynb. Both write the same data/cleaned_data.csv.
3. Shifa: run analysis/eda.ipynb. Rim: run streamlit run app.py from the integrated branch. Keep restricted source and generated datasets out of Git.

## Verified shared CSV
| Category | Week range | Observed weeks | Records | Sales (USD) | Est. gross profit (USD) | Units |
|---|---|---:|---:|---:|---:|---:|
| Oatmeal | 91-399 | 305 | 981,037 | $23,677,411.37 | $5,289,641.31 | 10,173,965 |
| Paper towels | 1-399 | 388 | 940,757 | $64,007,626.45 | $10,682,446.34 | 62,739,877 |

| KPI | Value |
|---|---:|
| Records | 1,921,794 |
| Variables | 16 |
| Sales | $87,685,037.82 |
| Estimated gross profit | $15,972,087.64 |
| Gross margin | 18.215294% |
| Units | 72,913,842 |
| Products | 259 |
| Stores | 93 |

Schema: upc, sale, store, week, move, qty, price, profit, ok, size, product, category, promotion, unit_price, sales, gross_profit. See data_dictionary.csv. Sale is the original code and can be blank; promotion is the usable label. Use sales = price / qty * move and gross_profit = sales * profit / 100. Aggregate margin is 100 * total gross profit / total sales, not an average of row margins.

## Team review
- Both EDA and dashboard must use this output. Oatmeal and Paper towels have differing week coverage; use the 297 common observed weeks for like-for-like comparisons. Flag uneven store coverage.
- Source Oatmeal includes three unrelated UPCs (241 retained observations). Source name markers remain, and unknown promotion codes are not guessed. Review the scope as a team.
- The CSV matches Shifa's script exactly. Rim's expected ten fields are present. The integrated release has verified dashboard page and filter tests; see docs/verification_results.md.
- This is factual audit evidence, not a ready-to-submit report. Review the lecturer's AI-use restriction.

Data provided by the Kilts Center for Marketing at the University of Chicago Booth School of Business. Academic research use only; no distribution of the raw or cleaned CSV.
