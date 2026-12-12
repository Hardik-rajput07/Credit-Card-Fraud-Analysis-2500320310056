# Credit Card Transaction and Fraud Pattern Analysis

## Problem
Credit card fraud is rare but costly. This project finds patterns in card
payments (when, where, how much) and tests simple rules that flag payments
which need a check. A flag means "check this payment", not "this is fraud".

## Key results
- 60,438 payments after cleaning, 667 of them fraud (1.10%)
- Fraud is 8.97% of all money paid
- Average fraud payment: Rs 19,680. Average normal payment: Rs 2,229
- Fraud rate is 16.22% from 12 AM to 5:59 AM, against 0.84% at other times
- Electronics has the highest fraud rate (6.62%)
- 17 of 17 tests pass

| Rule | Flags a payment when | Precision | Recall |
|---|---|---|---|
| High amount | it is over 3 times the card's average | 6.2% | 38.4% |
| Odd hour | the hour is 0 to 5 | 16.2% | 25.2% |
| Velocity | 3rd or later payment on a card within 10 minutes | 91.8% | 6.7% |
| Any one rule | at least one rule matches | 7.5% | 56.7% |
| Two or more | at least two rules match | 60.8% | 13.0% |

Precision: of the payments flagged, how many were really fraud.
Recall: of all the fraud, how much was flagged.

## Folder structure
    app/            Streamlit dashboard
    data/           raw (not uploaded), clean data and the SQLite database
    docs/           synopsis, SRS, dataset notes, data dictionary, data model, ER diagram
    excel/          Excel workbook (Power Query and pivot tables)
    notebooks/      Jupyter notebook with the analysis
    powerbi/        Power BI report and page screenshots
    reports/        KPIs, charts, data quality log, rule results, test results
    sql/            table design (SQLite and Oracle) and 7 queries
    src/            Python scripts
    tests/          test_pipeline.py

## How to run (5 steps)
You need Python 3.10 or newer. Run from the project folder.

1. Install: `pip install -r requirements.txt`
2. Make and clean the data: `python src/generate_data.py` then `python src/clean_data.py`
3. Add fraud rules and build the database: `python src/fraud_rules.py` then `python src/load_and_query.py`
4. Make KPIs and charts, then test: `python src/analysis.py` then `python tests/test_pipeline.py`
5. Open the dashboard: `python -m streamlit run app/streamlit_app.py`

## Data source
Synthetic (made-up) data created by src/generate_data.py with a fixed seed (42),
so it is the same every time. It has no real customer information.
Details are in docs/dataset.md and docs/data_dictionary.md.

## Assumptions
- is_fraud = 1 in the data is the correct label for a fraud payment
- All amounts are in rupees
- "Night" means hour 0 to 5, the same as the odd-hour rule
- "Region" means the city where the payment happened
- Rows removed in cleaning are saved in data/clean/rejected_rows.csv
- Results come from synthetic data, so they may not be true for real banks

## Demo link
Demo video: demo/Demo_video.mp4 (dashboard walkthrough). Screenshots: reports/dashboard.png and the powerbi folder.
