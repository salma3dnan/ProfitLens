# ProfitLens ? Dataset and preprocessing
**CCS3133 | Salma's workstream | Technical review draft**

Review and adapt these factual audit notes in your own words before submission. This file is a review aid, not evidence that the lecturer approved AI-authored work.

## Source and scope
The dataset is historical retail scanner data from Dominick's Finer Foods, published by the Kilts Center for Marketing, University of Chicago Booth School of Business. It provides actual category, store, product, week, sales units, prices, estimated gross margins and promotion codes. It fits product performance and gross profitability analysis. Source: https://www.chicagobooth.edu/research/kilts/research-data/dominicks. The official manual explains bundle pricing, the gross margin percentage, the weekly calendar and validity flag. The academic-use-only terms are important: raw and cleaned data are local and are not tracked or distributed in a public dashboard.

**Credit:** Data provided by the Kilts Center for Marketing at the University of Chicago Booth School of Business.

| File | Downloaded rows | Variables | Raw period |
|---|---:|---:|---|
| woat.csv | 1,333,465 | 11 | Weeks 91?399 |
| upcoat.csv | 96 | 6 | Product reference |
| wptw.csv | 1,847,017 | 11 | Weeks 1?399 |
| upcptw.csv | 164 | 7 | Product reference |

The counts above describe the actual downloaded files, not estimates from other versions of the codebook. The movement files contain 3,180,482 rows; all match their category's unique UPC reference. See source_profile.csv, source_data_dictionary.csv (raw attributes) and data_dictionary.csv (16 shared output attributes). Each row represents one store-product-week, not an order or customer.

## Shared dataset reconciliation
Technical alignment: this branch now runs the exact preparation script used in Shifa's EDA (PR #1, commit df91a3a). The earlier verified 52-week version is preserved at commit c8b7fba. Both periods are defensible; the new common scope avoids conflicting dashboards and findings.

| Step | Oatmeal | Paper towels | Total |
|---|---:|---:|---:|
| Original movements | 1,333,465 | 1,847,017 | 3,180,482 |
| Valid keys and numeric values | 1,333,465 | 1,847,017 | 3,180,482 |
| OK=1 | 1,328,384 | 1,818,736 | 3,147,120 |
| Valid business values | 981,037 | 940,757 | 1,921,794 |
| Exact duplicates removed | 981,037 | 940,757 | 1,921,794 |
| Conflicting keys removed | 981,037 | 940,757 | 1,921,794 |
| Matched final records | 981,037 | 940,757 | 1,921,794 |

The six quality checks remain in data_quality_log.csv, with source counts and counts after the shared cleaning rules. Empty original SALE codes are retained in the raw-code field but classified as No code in promotion; this does not prove an absence of promotions. Source description markers are retained to match the EDA; product identity is UPC, not display name. The 131 blank WSTART reference values are not required. Valid outliers and negative or zero gross margins remain. All retained observations match the product reference; no repeated category-UPC-store-week keys were found.

## Verified output
| Category | Week range | Observed weeks | Records | Sales (USD) | Est. gross profit (USD) | Units |
|---|---|---:|---:|---:|---:|---:|
| Oatmeal | 91-399 | 305 | 981,037 | $23,677,411.37 | $5,289,641.31 | 10,173,965 |
| Paper towels | 1-399 | 388 | 940,757 | $64,007,626.45 | $10,682,446.34 | 62,739,877 |

Combined: 1,921,794 records, 16 variables, 259 products, 93 stores, 396 observed weeks, $87,685,037.82 sales, $15,972,087.64 estimated gross profit, 18.215294% sales-weighted gross margin and 72,913,842 units. The notebook independently matches every retained key and input to the original files, tests bundle pricing, and checks the output financial identities. Its CSV is byte-identical to the independently executed shared preparation script.

## Review issues for the team
- Oatmeal and paper towels have different week coverage. Their ranges overlap in weeks 91-399, but only 297 reporting weeks actually occur in both categories. Use common observed weeks when making like-for-like trend or performance comparisons.
- Store coverage differs; compare stores only when coverage and category mix are appropriately considered.
- The publisher's Oatmeal category includes other hot cereals and 241 retained records from three unrelated UPCs. The shared version retains them to match the EDA. Decide together whether to exclude them and rerun all outputs.
- Original SALE blanks and unknown codes are not proof of no promotion. Preserve source code and explain the category label.
- Zero-unit observations with nonpositive prices do not survive the shared cleaning rules. Do not interpret this output as a complete availability or no-sale panel.
- Source prices and gross margin percentages give estimated gross profit, not net earnings. No customer, order, or discount-depth data is available. The figures are historical nominal USD.
- The cleaned data remains local because of the source terms. The question paper prohibits copy-pasting AI-generated work; students must review, reproduce and write their own explanations.
