Demo walkthrough checklist (2-3 minutes):

1. Show raw vs cleaned row counts (`data/raw/orders.csv` 3,006 rows -> `data/clean/orders.csv` 3,000 rows).
2. Walk through `docs/data_quality_report.md` (6 duplicates dropped, 3 messy IDs fixed, 10 outliers flagged, 360 missing ratings kept as NULL, R040 excluded).
3. Show `sql/01_ddl.sql` and `sql/02_views.sql` (`v_restaurant_summary`, `v_top10_restaurants`, `v_delay_causes`, `v_monthly_summary`).
4. Show `verification/handcheck_5_restaurants.csv` confirming manual calculations match Python output.
5. Open the dashboard (`http://localhost:8050` or `powerbi/food_delivery.pbix`) and walk through Overview slicers, Restaurant Ranking (Top 10 + scatter), Delay Causes drill-down, and Data Quality.
