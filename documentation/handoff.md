# ProfitLens ? Data handoff to Shifa and Rim
**Validated data scope: Dominick's Oatmeal and Paper Towels, weeks 226?277.**

Every row is one store, product and week. Weekly dates run from Thursday 1994-01-06 to Thursday 1994-12-29; last week ends 1995-01-04. Final data: 294,847 rows, 14 columns, 136 products and 85 stores.

## Reproduce on your computer
1. Clone/pull the agreed private ProfitLens branch. Use the correct working branch for your part.
2. Download the four originals from https://www.chicagobooth.edu/research/kilts/research-data/dominicks and place them unchanged in data/raw. See data/README.md.
3. Create a Python virtual environment, then install requirements.txt. The reviewed environment uses Python 3.14.7.
4. Open preprocessing/data_cleaning.ipynb in VS Code, select the environment's Python kernel, and Run All. The notebook creates data/cleaned_data.csv and the audit tables locally.
5. Read the CSV with store_id and product_id as strings and parse week_start as datetime. Keep raw and cleaned data out of Git and public deployment; obey provider's academic research terms.

## Schema and financial definitions
See data_dictionary.csv for all 14 field definitions. Use product_id as the stable identity and product_name as a display label. Filter by week_start/week_id, category, store_id and promotion_type. Use preprocessing.financial_metrics.calculate_kpis(filtered_dataframe) when the app runs from project root. The revenue and profit figures are gross, not net. Overall margin is total gross profit / total revenue ? 100, never an average of row margins. The module returns None for zero revenue.

| KPI | Verified result |
|---|---:|
| Revenue (USD) | 11,831,550.97 |
| Estimated gross profit (USD) | 2,100,816.1732096765 |
| Implied COGS (USD) | 9,730,734.796790324 |
| Gross margin | 17.756050567981248% |
| Units sold | 10,178,553 |
| Products | 136 |
| Stores | 85 |

| Category | Rows | Revenue (USD) | Estimated gross profit (USD) | Units |
|---|---:|---:|---:|---:|
| Oatmeal | 165,234 | 3,957,461.29 | 896,928.32 | 1,768,757 |
| Paper Towels | 129,613 | 7,874,089.68 | 1,203,887.86 | 8,409,796 |

## Shifa (EDA)
Use product/category, weekly trends, profitability distribution, store and promotion comparisons. Store 97 coverage is incomplete (four weeks, 147 rows); do not rank it as directly comparable. High outliers and negative margins can be real. Product category Oatmeal covers hot cereals; missing promotion codes are Not recorded. Do not infer customer behaviour or discount percentages.

## Rim (dashboard)
Use the cleaned dataset and metric helper on the same filtered table for cards and charts. Provide date and category filters at minimum; store and promotion are additional options. Treat empty results gracefully (margin unavailable). Ensure totals above reconcile with filters cleared, and use USD. Keep restricted data private.

## Retention and ownership
Shifa owns EDA and chart explanations; Rim owns dashboard design and evaluation. Salma checks data/metrics against the source. Data provided by the Kilts Center for Marketing at the University of Chicago Booth School of Business. Academic use only. Review the source's terms before sharing any data, including with a private repository.
