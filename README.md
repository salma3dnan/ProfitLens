# ProfitLens

Business Profitability and Product Performance Dashboard. CCS3133 Information Visualisation group project (Salma, Shifa, Rim).

Data: Dominick's Finer Foods scanner data (oatmeal and paper towels), Kilts Center for Marketing, University of Chicago Booth School of Business. Academic research use only. See `data/README.md` on the preprocessing branch for download instructions.

## Run the dashboard

```bash
pip install -r requirements.txt
python preprocessing/prepare_dominicks.py   # creates data/cleaned_data.csv from data/raw/
streamlit run app.py
```

If `data/cleaned_data.csv` is missing, the app shows these instructions and lets you upload the file instead.

## Columns the dashboard uses

From `data/cleaned_data.csv` (written by `prepare_dominicks.py`): `upc`, `store`, `week`, `move` (units), `product`, `size`, `category`, `promotion`, `sales`, `gross_profit`. If the preprocessing script renames any of these, update `USECOLS` at the top of `app.py`.

## Repository layout

```
app.py                          Streamlit dashboard (Rim)
requirements.txt
preprocessing/                  data cleaning (Salma)
analysis/                       EDA notebook, charts and findings (Shifa)
documentation/                  data dictionary and data quality log
docs/testing_and_evaluation.md  dashboard testing, evaluation, tech justification (Rim)
screenshots/                    dashboard screenshots
tests/make_test_data.py         synthetic data for testing the app only - not the project dataset
data/                           raw and cleaned data (not committed)
```
