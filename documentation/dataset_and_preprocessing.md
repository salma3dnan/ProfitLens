# ProfitLens ? Dataset and preprocessing
**CCS3133 | Salma's workstream | Technical review draft**

Review and adapt these factual notes in your own words before submission. This file is a review aid, not evidence that the lecturer approved AI-authored work.

## Source and scope
The dataset is historical retail scanner data from Dominick's Finer Foods, published by the Kilts Center for Marketing, University of Chicago Booth School of Business. It provides actual category, store, product, week, sales units, prices, estimated gross margins and promotion codes. It fits product performance and gross profitability analysis. Source: https://www.chicagobooth.edu/research/kilts/research-data/dominicks. The official manual explains bundle pricing, the gross margin percentage, the weekly calendar and validity flag. The academic-use-only terms are important: raw and cleaned data are local and are not tracked or distributed in a public dashboard.

**Credit:** Data provided by the Kilts Center for Marketing at the University of Chicago Booth School of Business.

| File | Downloaded rows | Variables | Raw period |
|---|---:|---:|---|
| woat.csv | 1,333,465 | 11 | Weeks 91?399 |
| upcoat.csv | 96 | 6 | Product reference |
| wptw.csv | 1,847,017 | 11 | Weeks 1?399 |
| upcptw.csv | 164 | 7 | Product reference |

The counts above describe the actual downloaded files, not estimates from other versions of the codebook. The movement files contain 3,180,482 rows; all match their category's unique UPC reference. See source_profile.csv, source_data_dictionary.csv (raw attributes) and data_dictionary.csv (14 final attributes). Each row represents one store-product-week, not an order or customer.

## Quality assessment and method
The notebook inspects both original categories before exclusions. The detailed reproducible evidence is in data_quality_log.csv. The full-source counts and the scoped final counts are not directly comparable as cleaning alone: selecting the period and product scope also removes rows.

- Missing: 2,873,164 blank SALE codes; Paper Towels WSTART reference has 131 blanks. SALE blanks become Not recorded; WSTART is not used.
- Duplicates: no duplicate store-product-week keys or fully duplicated records detected.
- Incorrect: 210 positive-unit source rows have zero price; none remain in selected valid positive sales. Check negative units, negative price, and QTY below one.
- Inconsistent formats: 422,085 joined movement descriptions begin with ~ or $. Remove display prefixes, preserve original source and product identity. A 20-character description is only a possible source length limit, not proof of truncation.
- Outliers: full-source IQR threshold for valid positive units is 23 for oatmeal and 153 for paper towels; 72,752 and 75,531 above the thresholds. Valid unusually large sales are retained; 10,877 and 7,338 exceed those same thresholds after scope/cleaning.
- Invalid: 33,362 source records marked OK=0; only 2 within selected weeks. Exclude flags. The source has 1,250,138 zero-unit records, a legitimate no-sale state; exclude from positive-sales analysis, not because every no-sale observation is an error.

## Sequential selection
| Step | Oatmeal | Paper Towels | Total |
|---|---:|---:|---:|
| Matched original rows | 1,333,465 | 1,847,017 | 3,180,482 |
| Weeks 226?277 | 237,012 | 273,872 | 510,884 |
| OK=1 | 237,010 | 273,872 | 510,882 |
| Exclude unrelated UPCs from oatmeal | 235,006 | 273,872 | 508,878 |
| Positive sales | 165,234 | 129,613 | 294,847 |

The 52-week scope starts 6 January 1994; final week begins 29 December 1994 and ends 4 January 1995. Three unrelated UPCs (7235900007, 7235900070, 4641856835) are excluded from the Oatmeal source category. The remaining product names preserve its wider hot-cereal definition. Store 97 remains in totals, but only has four weeks. Positive valid sales with zero or negative margins are retained. The source promo code G is undocumented in the reviewed section, rather than guessed.

## Financial measures and validation
Revenue = bundle price ? units sold / bundle quantity. Estimated gross profit = revenue ? gross margin percent / 100. Implied COGS = revenue ? gross profit. Aggregate gross margin = 100 ? total gross profit / total revenue (undefined for zero revenue). These are gross estimates based on average stock acquisition cost, not net earnings. Source values are historical USD; no inflation adjustment.

Final output: 294,847 rows, 14 variables, 136 distinct products, 85 stores, 52 weeks. The original cleaned file was independently compared against the source sales keys and values. The revised notebook reproduced it in a clean Python process; bundle and empty-filter unit tests passed, dates and revenue/profit/cost reconcile, and no required missing values or duplicate keys remain.

## Limitations to explain in your presentation
- Historical data from two categories, not a modern comprehensive business or all stores/products.
- Weekly aggregates, not individual purchase, customer, or order records.
- Positive-sales-only scope omits no-sale rows, so it cannot assess zero-sales weeks.
- Store 97 has 147 rows and four weeks: keep totals but flag comparisons.
- 426 rows have 0% margin; 3,627 have negative margins. Both are retained as possible genuine outcomes.
- 252,530 promotions are Not recorded; no claim that these had no discount. G has 3,695 records with unknown exact meaning.
- Promotions are coded rather than quantified discounts; comparisons are associations, not causal effects.
- Verify lecturer acceptance of the weekly aggregation and explain the decisions in your own words.
