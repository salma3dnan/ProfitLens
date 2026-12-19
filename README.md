# ProfitLens

Business Profitability and Product Performance Dashboard. CCS3133 Information Visualisation group project (Salma, Shifa, Rim).

## Run the dashboard

```bash
pip install -r requirements.txt
streamlit run app.py
```

The app reads `data/cleaned_data.csv` (produced by `preprocessing.ipynb`). If that file is not there, the sidebar lets you upload it.

## Column names

The dashboard expects these columns by default (Superstore-style). If the cleaned dataset uses different names, edit the `COLUMNS` dictionary at the top of `app.py`. Nothing else needs to change.

| Key | Default column | Required |
|---|---|---|
| date | Order Date | yes |
| product | Product Name | yes |
| category | Category | yes |
| sales | Sales | yes |
| profit | Profit | yes |
| order_id | Order ID | optional |
| sub_category | Sub-Category | optional |
| region | Region | optional |
| segment | Segment | optional |
| discount | Discount | optional |
| quantity | Quantity | optional |

Pages that depend on an optional column (Discounts, Regions & segments) are hidden behind a clear message when the column is missing.

## Repository layout

```
app.py                         Streamlit dashboard (Rim)
requirements.txt
data/cleaned_data.csv          cleaned dataset (Salma)
preprocessing.ipynb            data cleaning (Salma)
eda.ipynb                      exploratory analysis (Shifa)
docs/testing_and_evaluation.md dashboard testing, evaluation, tech justification (Rim)
screenshots/                   dashboard screenshots
tests/make_test_data.py        synthetic data for testing the app only - not the project dataset
```
