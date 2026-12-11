# Food Delivery Analysis

Project 19 from the II Year Data Analyst project list (domain: Travel, transport and food).
Tools: Python, Oracle SQL, Power BI.

## What the project is about

A food delivery company wants to know which restaurants deliver fast and get good ratings, and what
usually causes late deliveries. The data is orders with delivery time, rating and delay cause.
I clean it in Python, store it in Oracle, answer the questions with SQL, and show it in Power BI
(plus a local web view on `localhost` so the charts and tables can be checked without opening Power BI Desktop).

## Rules I am using

1. Delivery time is in minutes, from order placed to order delivered.
2. A delivery time is valid only if it is between 1 and 180 minutes. Anything else (zero, negative, over 180)
   is flagged as an outlier. Outlier orders stay in the database but are left out of delivery-time averages.
3. A missing rating is NULL. It is not 0, and it is left out of the average rating.
4. An order is delayed if delivery time is more than the promised time. Delay minutes = delivery - promised.
5. If an order is not delayed its delay cause is "None". If it is delayed but no cause was written, the cause is "Not recorded".
6. Duplicate orders are rows with the same order_id. Keep the first one and drop the rest.
7. Top 10 restaurants = highest average rating first, and faster average delivery time wins a tie.
   A restaurant needs at least 30 valid orders to be in the list, otherwise one lucky 5-star order would put it on top.

## Folder structure

```
food-delivery-analysis/
├── README.md
├── config.py
├── app/
│   ├── server.py
│   └── index.html
├── data/
│   ├── raw/
│   └── clean/
├── python/
│   ├── generate_data.py
│   ├── clean_data.py
│   └── load_to_oracle.py
├── sql/
│   ├── 01_ddl.sql
│   └── 02_views.sql
├── verification/
│   ├── handcheck.py
│   └── reconcile.py
├── powerbi/
│   └── measures_and_pages.md
├── docs/
│   ├── data_quality_report.md
│   ├── er_diagram.md
│   ├── insights_summary.md
│   └── kpi_definitions.md
└── demo/
```

## How to run

```bash
python -m venv .venv
.venv\Scripts\activate
pip install pandas numpy python-oracledb

python python/generate_data.py
python python/clean_data.py
python verification/handcheck.py
```

If Oracle XE / PDB is running locally:

```bash
set ORA_USER=youruser
set ORA_PASSWORD=yourpassword
set ORA_DSN=localhost:1521/XEPDB1
# run sql/01_ddl.sql and sql/02_views.sql in SQL Developer / SQL*Plus
python python/load_to_oracle.py
python verification/reconcile.py
```

To open the local dashboard:

```bash
python app/server.py
```
Then open `http://localhost:8050` in your browser.

## Notes / limitations

- The data is synthetic, so the insights show how the method works and are not about real restaurants.
- The 180 minute limit and the 30 order minimum are my own choices. Change them in `config.py` if needed.
- If two restaurants have exactly the same rating and delivery time after rounding, they share a rank.
