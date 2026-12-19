# ProfitLens findings

The analysis uses historical oatmeal and paper towel scanner data from the Dominick’s Finer Foods dataset. Source credit goes to the [Kilts Center for Marketing at the University of Chicago Booth School of Business](https://www.chicagobooth.edu/research/kilts/research-data/dominicks). Values are estimated from the published prices, units, bundle sizes, and gross margin percentages.

| Category | Reporting weeks | Records used | Estimated sales | Estimated gross profit | Gross margin |
| --- | --- | ---: | ---: | ---: | ---: |
| Oatmeal | 91–399 | 981,037 | $23.68M | $5.29M | 22.34% |
| Paper towels | 1–399 | 940,757 | $64.01M | $10.68M | 16.69% |
| Combined | 1–399 | 1,921,794 | $87.69M | $15.97M | 18.22% |

## 1. Category profit

Paper towels contributed more estimated gross profit, while oatmeal earned more gross profit per dollar sold. The categories have different coverage, so check the result over the shared period before comparing them. In weeks 91–399, paper towels still led gross profit at **$8.27M** vs. **$5.29M**, and oatmeal still led gross margin at **22.34%** vs. **16.92%**.

![Horizontal bars comparing gross profit by category](charts/01-category-profit.png)

## 2. Product contribution

Dominick’s paper towels, UPC 3828111185, had the highest total estimated gross profit at **$888,926**. Mardi Gras paper towels, UPC 7331027069, recorded a **$14,524 gross loss** despite sales of $167,397. Review the loss-making UPC’s pricing and reported cost before making an assortment decision. Some products at the low end have only one or a few observations, so use sales and observation counts alongside the ranking.

![Highest and lowest product gross profit by UPC](charts/02-product-contribution.png)

## 3. Weekly trends

Oatmeal’s highest-sales week, week 227, generated **$260,046 in sales** and an estimated **$76,182 gross loss**. Paper towels peaked in sales in week 363 and in gross profit in week 388. A weekly review should track both measures and flag the weeks where they diverge.

![Weekly sales and gross profit for each category](charts/03-weekly-trends.png)

## 4. Reported promotions

Paper towel records coded as price reductions had a **12.01%** gross margin, versus **17.81%** on records with no promotion code. For oatmeal, those margins were **21.32%** and **23.52%**. The codebook notes that blank codes can include promotions. The files do not measure discount depth, and product and store mix can affect margins. Use these comparisons to choose promotions for a controlled test that measures both units and gross profit.

![Sales-weighted gross margin by promotion code and category](charts/04-promotion-margin.png)

## 5. Profit distribution

Negative gross profit appeared in **8,017 oatmeal records (0.82%)** and **11,035 paper towel records (1.17%)**. The chart shows the central 99% of observations to keep the distribution readable. The reported counts and summary statistics retain the full cleaned dataset. Investigate extreme observations before making rule changes based on the tails.

![Distribution of gross profit for a store, UPC, and week](charts/05-profit-distribution.png)

## 6. Store performance

Sales-weighted margins across the 93 stores ranged from **13.80% to 23.18%**. The correlation between total store sales and gross margin was **−0.11**, a weak linear relationship in this sample. Compare category mix and promotion activity when reviewing stores with similar sales and different margins.

![Scatter plot of estimated store sales and weighted gross margin](charts/06-store-performance.png)

## Data checks

Both source ZIPs passed CRC validation. The pipeline started with 3,180,482 rows, excluded 33,362 rows flagged by the source, and excluded 1,225,326 additional zero-unit observations with nonpositive prices. No retained category–UPC–store–week keys were duplicated, and every retained record matched a product description. The notebook independently recomputed sales and gross profit, checked that grouped totals reconcile, and executed all six chart sections. Raw archives and the cleaned CSV are stored locally.

## Additional review evidence
The shared nominal range 91-399 differs from the actual intersection of 297 observed reporting weeks. See the additional [box plot](charts/07-profit-boxplot.png) and [common-week sales composition](charts/08-common-week-sales-share.png) in the executed notebook. Review and explain any additional findings in your own words; no new interpretation is asserted here.
