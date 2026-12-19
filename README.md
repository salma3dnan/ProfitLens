# ProfitLens - Retail in Motion
**Interactive business profitability and product performance dashboard** | CCS3133 Information Visualisation | Salma, Shifa and Rim

Explore historical retail sales, estimated gross profit and product performance using the Dominick's Finer Foods scanner dataset. The shared analysis uses 1,921,794 valid weekly store-product observations, 16 variables, 259 products and 93 stores from the publisher's oatmeal and paper towel categories. Reported weeks span 1-399, with different coverage by category.

## Explore Retail in Motion

Open the landing page for the project introduction, real licensed supermarket video, and analytics entry point. Analytics has six horizontal views and a collapsible filter toolbar above the charts. The About page credits media and explains the team and methodology.

[Landing](screenshots/00-landing.png) | [Analytics overview](screenshots/01-overview.png) | [About](screenshots/08-about.png) | [All desktop and mobile evidence](screenshots/) | [Media credits and licences](static/MEDIA_CREDITS.md).

## Run locally
Tested on Windows with Python 3.14.7. Install the dependency versions in requirements.txt. The data is not included in the repository. Download the four unchanged official CSVs into data/raw/ as described in [data/README.md](data/README.md).

From the repository root on Windows PowerShell:
```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe preprocessing/prepare_dominicks.py
.\.venv\Scripts\python.exe -m streamlit run app.py
```

On macOS/Linux use python3 -m venv .venv and .venv/bin/python in place of the Windows interpreter. Open the local dashboard at http://127.0.0.1:8501. Do not deploy or distribute the restricted dataset publicly.

## Reproduce analysis and verify
- Open preprocessing/data_cleaning.ipynb in Jupyter or VS Code and Run All. It runs the same shared preparation script, checks the source and regenerates the local CSV and audit tables.
- Open analysis/eda.ipynb and Run All. It reproduces descriptive statistics, frequency tables, associations, and the eight static chart exports.
- Run python tests/verify_dashboard.py with the project environment and the real local CSV. The tests check KPI calculations, all six dashboard pages, filters, and edge cases.
- Optional Windows browser QA: install requirements-dev.txt and run python tests/verify_browser.py (requires installed Microsoft Edge; uses an isolated local browser).
- [Recorded verification](docs/verification_results.md) and [team submission checklist](docs/submission_review.md).

## Workstreams
| Owner | Existing work |
|---|---|
| Salma | [Source, cleaning and audit](documentation/dataset_and_preprocessing.md), [dictionary](documentation/data_dictionary.csv), [quality log](documentation/data_quality_log.csv), [handoff](documentation/handoff.md) |
| Shifa | [EDA notebook](analysis/eda.ipynb), [findings](analysis/findings.md), [charts](analysis/charts/), [EDA instructions](analysis/README.md) |
| Rim | [Dashboard](app.py), [testing and evaluation](docs/testing_and_evaluation.md), [screenshots](screenshots/) |

## Measures
Sales = retail bundle price / items per bundle * units sold. Estimated gross profit = sales * source gross margin percentage / 100. Overall gross margin = total gross profit / total sales. Figures are estimates in historical USD, not net profit or current dollars. A source blank promotion code can still include a promotion.

The dashboard supports reporting-week, category, recorded promotion and store filters, and matched-week comparisons. The categories have 297 common observed weeks. Store coverage varies. See the limitations in the data notes and review the findings as a team.

Data provided by the Kilts Center for Marketing at the University of Chicago Booth School of Business. [Official Dominick's data](https://www.chicagobooth.edu/research/kilts/research-data/dominicks). Academic research use only: raw data and the generated cleaned CSV are ignored by Git.
