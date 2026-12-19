# ProfitLens Dashboard: Testing and Evaluation Notes

Workstream: Dashboard & evaluation (Rim)

> **Original synthetic test record:** The tests below were run on **synthetic data in the same format as `data/cleaned_data.csv`** (`tests/make_test_data.py`, 1.9 million rows, the size of the real file). The integration QA now includes a separate actual-data run: see [verification results](verification_results.md). The synthetic figures below are retained as historical test evidence, not project findings.

## 1. Dashboard structure

Data: Dominick's Finer Foods scanner data for oatmeal and paper towels (Kilts Center for Marketing, Chicago Booth). One record = one product (UPC) at one store in one reporting week. Sales and gross profit are estimates derived from the published prices and margin percentages.

| Page | Business question | Visualizations |
|---|---|---|
| Overview | Which category drives profit, and how is performance trending? | KPI strip; gross profit and margin by category (bar); weekly sales and gross profit (bar + line, dual axis); category × promotion sunburst (size = sales, colour = margin) |
| Products | Which products generate the most profit, and which make losses? | Top-N products (bar); bottom-N products (bar, losses in red); product sales vs margin (bubble scatter); loss summary |
| Weekly trends | How do sales and gross profit change over time? | Weekly line chart by category with a rolling-average control; table of category-weeks that made a gross loss |
| Promotions | How are promotions associated with profitability? | Gross margin by promotion code and category (grouped bar); share of sales by promotion code (stacked bar) |
| Stores | How does performance differ across stores? | Store sales vs margin (scatter); top and bottom 10 stores by margin (bar); store × category margin heatmap |
| Data | What records sit behind the charts? | Filtered record table; weekly summary CSV download |

**How the brief's questions map to this dataset**
- *Discounts:* the files do not record discount depth, so the dashboard uses the source **promotion code** (bonus buy, coupon, price reduction, no code). This is explained on the Promotions page.
- *Regions / customer segments:* the files have neither, so the dashboard compares **stores** (identified by ID only). No customer or region analysis is claimed.
- *Time:* the data uses Dominick's reporting week numbers (1–399), not calendar dates.

**Requirement check**
- At least 5 visualizations: met (12 charts plus 5 KPI strip)
- At least 2 interactive filters: met (week range, category, promotion code, store, matched-week comparison, plus page-level controls: Top-N, minimum records, measure toggle, rolling average)
- Clear navigation: met (horizontal page navigation)
- Titles, axis labels, units and legends: present on every chart
- Consistent colour: steel blue = gross profit, rust red = loss, pale steel = sales, burnt orange/steel blue = oatmeal/paper towels. Store rankings use burnt orange/steel blue for lower/higher margin (not necessarily losses).

## 2. Functional tests

| # | Test | Expected | Result (synthetic data, 1.9M rows) |
|---|---|---|---|
| T1 | Every page loads | No errors | Pass: all 6 pages |
| T2 | Speed | Usable on the full-size file | Pass: first load 3.5 s (cached afterwards); page switches 0.3–0.6 s |
| T3 | KPI totals match an independent pandas calculation | Equal | Pass |
| T4 | Combined filters (Oatmeal + Price reduction + weeks 91–399 + stores 5 and 10) | KPIs recalculate correctly | Pass: $23,407 sales / $3,250 gross profit / 13.89% margin, identical to pandas |
| T5 | All pages under combined filters | No errors | Pass |
| T6 | All categories deselected | Friendly warning, no crash | Pass |
| T7 | Reset filters button | All filters return to defaults | Pass |
| T8 | Missing cleaned_data.csv | Instructions + upload option | Pass |
| T9 | Missing required column | Clear error naming the column | Pass |
| T10 | Minimum-records slider set too high on Products | Warning instead of empty charts | Pass |
| T11 | Cleaned CSV regenerated while the app is running | App reloads the new file, not stale cached data | Pass (fixed during testing: cache now keyed on file modification time) |
| T12 | Download weekly summary | CSV matches the filtered data | Verified on real data; see verification_results.md |

## 3. Usability checks (to do manually with the real data)

- [ ] Each chart can be read without explanation: title, units and legend are clear
- [ ] Losses stand out in rust on product charts; zero reference lines and numeric labels distinguish losses from lower positive margins.
- [ ] Hover tooltips show sales, gross profit, margin and record counts
- [ ] Product labels (description, size, UPC) are readable
- [ ] The dashboard works at laptop width (1366 px)
- [ ] Ask one person outside the team to answer the business questions using only the dashboard, and record how long each one takes

## 4. Evaluation of effectiveness

**Strengths**
- Each page answers one business question, so users go straight to what they need.
- The collapsible analytics filter toolbar applies to every analytics view, so one selection (for example, one store or one promotion type) updates the whole analysis.
- Margin is shown alongside absolute profit, so a high-sales, low-margin product or store is not hidden.
- The minimum-records control stops products with only a handful of observations from dominating the rankings (an issue raised in the EDA).
- The loss-week table points managers to the weeks where sales and profit diverge.
- The dashboard states its limitations (estimated values, promotion codes without discount depth, store IDs only) instead of over-claiming.

**Limitations**
- Sales and gross profit are estimates from published prices and margin percentages, and their precision is limited.
- Only two product categories are covered, not the whole chain.
- Promotion comparisons show association only: margins also depend on which products, stores and weeks were promoted, and a blank code can still include a promotion.
- Reporting-week charts retain the original week indices; the analytics context and filter toolbar display the corresponding calendar-date range. Missing weeks are gaps, not zero sales.
- The full cleaned file (about 1.9M rows) takes a few seconds to load the first time. The provider's terms restrict use to academic research; run locally and do not host the file on a public deployment.

**Possible improvements:** convert week numbers to calendar dates using the source manual's week table; store clustering; comparison with the previous period on the KPI strip; drill-down from category to product to store.

## 5. Technology justification

| Choice | Reason |
|---|---|
| **Streamlit** | Builds an interactive web dashboard in pure Python, the same language as the team's preprocessing and EDA. Filters, pages and KPI strip need very little code, and `st.cache_data` loads the 1.9M-row file once and keeps page switches under a second. |
| **Plotly** | Interactive charts (hover, zoom, legend toggling) out of the box, which suits a manager exploring the data. |
| **Pandas** | Filtering and group-by aggregations for every KPI and chart. It is the library already used to clean the data, so types and columns stay consistent. |
| **GitHub** | One shared repository for all three workstreams, with version history of each member's contribution. |

Alternatives considered: Power BI and Tableau are strong drag-and-drop BI tools, but they sit outside the team's Python workflow, are harder to version-control, and give less control over how the estimated measures are calculated. Dash offers more layout control but needs much more code for the same result.

## 6. Screenshots

See screenshots/ for local aggregate dashboard evidence. Do not share raw-record previews. Record actual manual usability feedback before submission.
