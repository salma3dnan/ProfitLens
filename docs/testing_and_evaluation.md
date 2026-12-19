# ProfitLens Dashboard: Testing and Evaluation Notes

Workstream: Dashboard & evaluation (Rim)

> **Status:** The tests below were run on a **synthetic test file** (`tests/make_test_data.py`) because the final cleaned dataset was not yet available. Re-run every test on `data/cleaned_data.csv` and replace the figures in the "Result" columns before submitting.

## 1. Dashboard structure

| Page | Business question | Visualizations |
|---|---|---|
| Overview | Which areas drive profit, and how is performance trending? | KPI cards; profit by category (bar); monthly sales and profit (bar + line, dual axis); sub-category treemap (size = sales, colour = margin) |
| Products | Which products and sub-categories generate the most profit, and which make losses? | Top-N products (bar); bottom-N products (bar); profit by sub-category (diverging bar); loss summary |
| Sales trends | How do sales and profit change over time? | Monthly line chart (by category or total); month × year seasonality heatmap |
| Discounts | How are discounts associated with profitability? | Margin by discount band (bar); discount vs profit (scatter); correlation coefficient |
| Regions & segments | How does performance differ across regions and customer segments? | Profit by region (bar); sales and profit by segment (grouped bar); region × category margin heatmap |
| Data | What records sit behind the charts? | Filtered table with CSV download |

**Requirement check**
- At least 5 visualizations: met (13 charts in total)
- At least 2 interactive filters: met (date range, category, region, customer segment, discount range, plus a page-level Top-N slider and measure toggle)
- Clear navigation: met (sidebar page menu)
- Titles, axis labels and legends: present on every chart
- KPI cards: total sales, total profit, profit margin, orders, average discount

## 2. Functional tests

| # | Test | Expected | Result (synthetic data) |
|---|---|---|---|
| T1 | Every page loads | No errors | Pass: all 6 pages load without errors |
| T2 | KPI totals match an independent pandas calculation | Sales, profit and margin equal | Pass: $1,210,280 / $9,445 / 0.8% on both |
| T3 | Category filter = Furniture | KPIs recalculate for Furniture only | Pass: $415,690 / $6,473, matches pandas; record count updates (1,692 of 5,000) |
| T4 | All categories deselected | Friendly warning, no crash | Pass: "No records match the current filters…" |
| T5 | Reset filters button | All filters return to defaults | Pass: KPIs return to the full totals |
| T6 | Date range: only the start date picked | App keeps the full range until the end date is picked | Pass |
| T7 | Missing cleaned_data.csv | Sidebar uploader shown | Pass |
| T8 | Missing required column | Clear error naming the column | Pass |
| T9 | Discount stored as 0–100 instead of 0–1 | Automatically scaled | Pass |
| T10 | Download filtered data | CSV contains only filtered rows | To check manually |

## 3. Usability checks (to do manually with the real data)

- [ ] Each chart can be read without explanation: title, units and legend are clear
- [ ] Loss values stand out (red) against profit values (blue) on every profit chart
- [ ] Hover tooltips show sales, profit and margin with correct formatting
- [ ] Long product names are readable (shortened to 45 characters; full name shown on hover)
- [ ] The dashboard works at laptop width (1366 px) and on a projector
- [ ] Ask one person outside the team to answer the 5 business questions using only the dashboard, and record how long each one takes

## 4. Evaluation of effectiveness

**Strengths**
- Each page matches one business question from the brief, so users can go straight to the answer they need.
- One colour rule applies to every chart: blue = profit, red = loss, grey = sales. Loss-making areas stand out at a glance.
- The sidebar filters apply to every page, so a single selection (for example, one region) updates the whole analysis.
- The KPI cards give a summary first, and the charts then explain the numbers behind it.
- Margin is shown next to absolute profit, so high-sales but low-margin areas are not hidden.

**Limitations**
- The discount analysis shows association only. Higher discounts are linked to lower profit, but that does not prove the discounts caused it.
- On large datasets the scatter plot draws a random sample of 3,000 records for readability.
- The dual-axis chart on the Overview page needs care when reading, because sales and profit use different scales.
- The dashboard runs locally with `streamlit run`. Sharing it with managers would need a deployment, for example Streamlit Community Cloud.

**Possible improvements:** profit forecasting, drill-down from category to product, comparison with the previous period on the KPI cards, and saved filter views.

## 5. Technology justification

| Choice | Reason |
|---|---|
| **Streamlit** | Builds an interactive web dashboard in pure Python with no HTML or JavaScript. Filters and pages need very little code, and `st.cache_data` keeps it fast. It uses the same language as the team's preprocessing and EDA notebooks. |
| **Plotly** | Interactive charts (hover, zoom, legend toggling) out of the box, which suits a manager exploring the data. The same chart code can be reused from Shifa's EDA notebook. |
| **Pandas** | Filtering and group-by aggregations for KPIs and charts. It is the same library used to clean the data, so data types and columns stay consistent. |
| **GitHub** | One shared repository for all three workstreams, with version history of each member's contributions. |

Alternatives considered: Power BI and Tableau are strong drag-and-drop BI tools. However, they are separate from the team's Python workflow, harder to version-control, and offer less control over calculations. Dash offers more layout control than Streamlit but needs much more code for the same result.

## 6. Screenshots

Add to `screenshots/` after loading the final dataset: one screenshot per page, plus one showing a filter applied (e.g. a single region) to demonstrate interactivity.
