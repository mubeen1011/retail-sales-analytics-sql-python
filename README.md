# Retail Sales Performance Analytics
Portfolio project 01 | SQL, Python, SQLite, data quality and business intelligence

## Question
How are sales, gross profit and returns distributed across products, months, regions and sales channels?

**Data:** deterministic synthetic retail data (1,200 unique transactions plus 18 deliberately dirty records). No real clients, customer information or employer results. This is an AI-assisted portfolio demonstration intended for Mubeen Akhter to run, review and explain.

![Dashboard](outputs/dashboard.png)

## Findings (simulated)
- 1,218 raw records reconciled to 1,200 valid unique transactions; removed 15 exact duplicates, rejected 3 invalid records.
- 1,123 completed transactions generated €137,363.05 in net revenue and €68,410.05 gross profit (49.80% gross margin). 77 returns = 6.42% of valid transactions. Returns are excluded from net revenue rather than treating them as actual refund events.
- Electronics has the highest revenue (€69,120.55, about 50.3% of recognized sales), but its gross margin (~43.0%) is lower than Home (~55.5%) and Sports (~58.6%). In a real business, evaluate category mix before chasing revenue alone.
- April generated the highest monthly net sales (€12,931.55), February the lowest (€9,146.05). Online revenue (€71,732.65) exceeded Store (€65,630.40).
- These patterns are illustrative because prices, quantities, returns and timing were simulated. No causal inference or forecasting is justified.

## Reproduce
Python 3.11+:
```
python -m pip install -r requirements.txt
python generate_data.py
python analyze.py
python tests/test_analysis.py
```
Open outputs/dashboard.html in a browser. The PNG, CSV tables, KPI JSON and SQLite database are included for direct review. SQL views are in sql/analysis.sql. Currency is stored in integer cents; returned orders excluded; gross profit subtracts unit cost, not shipping, labor or overhead.

## Suggested interview walkthrough
1. Inspect data/sales_raw.csv and identify invalid records and duplicated order IDs.
2. Explain cleaning rules, uniqueness and the difference between revenue and gross profit.
3. In SQLite, run SELECT * FROM category_performance; then verify the revenue sum.
4. Explain the dashboard insights, why they cannot be generalized to a real retailer, and how you would validate them with real data.
5. Change the data generation seed or add a new SQL query, rerun and explain changed results.

## Tests
Four automated tests check record counts, reconciliation across four business dimensions, exclusion of returns, and dashboard existence/content. These ran successfully in the development environment. The notebook-free project has no account, credentials or external data dependency.
