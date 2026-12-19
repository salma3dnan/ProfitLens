# ProfitLens EDA

Team review draft. This scaffold was prepared with AI assistance. The team should review the preprocessing choices and reproduce the results before using it for coursework.

The executed [notebook](eda.ipynb) contains the tables and eight figures. See [findings and chart previews](findings.md) for the results, data checks, and interpretation.

This analysis uses Dominick’s oatmeal and paper towel scanner data from the [Kilts Center for Marketing at the University of Chicago Booth School of Business](https://www.chicagobooth.edu/research/kilts/research-data/dominicks). One observation is a product UPC at one store in one reporting week. Dollar sales and gross profit are estimates derived from the published prices and margins, which have limited precision. The analysis covers these two categories, not the entire chain.

## Run locally

Place the four official files from [the team’s data instructions](../data/README.md) in `data/raw`. The movement files may remain zipped. From the repository root, install `pandas`, `matplotlib`, and `jupyterlab`, run `python preprocessing/prepare_dominicks.py`, and open `analysis/eda.ipynb`. Run all cells in order. The preparation step writes the cleaned CSV and reconciliation locally. The notebook exports aggregate charts to `analysis/charts`.

## Measures

- Sales = retail bundle price ÷ items per bundle × units sold.
- Gross profit = sales × published gross margin percentage ÷ 100.
- Group gross margin = total gross profit ÷ total sales. A group with no sales has no defined margin.
- The promotion field records bonus buys, coupons, and price reductions. The [source manual](https://kiltsdata.chicagobooth.edu/docs/datasets/dominicks-scanner/data-manual/) documents these codes. The full codebook explains that promotions can still occur when a code is missing. The files provide no percentage discount or complete regular-price history. Comparisons show association and may reflect which products, stores, and weeks received promotions.
- The four files do not identify customer segments. Store comparisons use store IDs.

## Integration review
The original six charts and findings remain Shifa's workstream. The two additional technical review charts show category gross-profit box plots and sales share over the 297 common observed reporting weeks. The team should interpret these and review the chart choices in their own words. The final dashboard also supports this matched-week restriction.
