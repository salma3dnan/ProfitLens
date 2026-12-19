# CCS3133 submission review checklist
Technical review aid, not a finished assessed report. The question paper specifies submission on 22 December 2026 at 11:59 pm and a group project worth 20% (100 marks). Course study guide and constructive alignment identify CLO3 (develop an appropriate visualization application). They do not provide a separate point-by-point grade allocation or submission file format.

| Question paper requirement | Existing project evidence | Team review |
|---|---|---|
| Real-world dataset and source | documentation/dataset_and_preprocessing.md; data/README.md | Confirm chosen scope, licensing, relevance |
| Record/variable counts, descriptions, types, measurement levels | documentation/source_profile.csv, source_data_dictionary.csv, data_dictionary.csv, shared_dataset_summary.csv | Check definitions and measurement levels |
| Six quality issues | preprocessing/data_cleaning.ipynb; documentation/data_quality_log.csv; cleaning_stage_counts.csv | Explain each decision and its consequence |
| EDA and discoveries | analysis/eda.ipynb and findings.md | Review descriptive summaries, distributions, frequency and associations |
| At least six meaningful visualizations and rationale | Eight static chart exports and their notebook sections | Explain why each chart is appropriate and what it reveals |
| Interactive dashboard, at least five charts and two filters | app.py; 12 interactive charts across pages; global filters for week, category, promotion and store, plus common-week filter and page controls | Demonstrate filters and reset, explain chart titles, units and layout |
| Tool justification | docs/testing_and_evaluation.md | Explain why Streamlit, Plotly and Python fit this large dataset |
| Evaluate effectiveness and interpret findings | docs/testing_and_evaluation.md; docs/verification_results.md; analysis/findings.md | Complete human usability evaluation and decision-making interpretation |

## Final student checks before submission
- [ ] Confirm all members' full names and student IDs on the required cover page and confirm Moodle submission format with lecturer.
- [ ] Run the dashboard locally and demonstrate the four global filters and matched-week comparison.
- [ ] Each person checks and can explain their own contribution; confirm the agreed broader scope (including publisher category membership and unequal coverage).
- [ ] Ask one actual user to use the dashboard: find the higher-profit category, identify a loss-making product, compare margins for promotion codes, and apply/reset a filter. Record their elapsed time, success, difficulties and improvement suggestions honestly.
- [ ] Rework the interpretation, chart-choice rationale and evaluation in your own words. The question paper prohibits copy-pasting AI-generated work.
- [ ] Ensure no restricted raw/cleaned data is included or uploaded; share only allowed materials and keep the repository private.
- [ ] Verify submission format and submit through the lecturer's required channel before the deadline.

## What the lecture material reinforces
Week 3 distinguishes static presentation from interactive exploration; the project provides both. Week 4 covers charts for comparison, distribution, relationships, and composition; the chart set contains bars, line trends, a histogram, scatter, a box plot and donut composition. The data-types material distinguishes categorical attributes and ordered/numerical values; the dictionary documents source and derived fields with measurement levels. Refer to the course slides directly when preparing your own explanation.
