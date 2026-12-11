# KPI Definitions

All calculations follow the same rules across Python, Oracle SQL, and Power BI.

| KPI | Definition / Formula | Notes |
|---|---|---|
| Total Orders | `COUNT(order_id)` | All cleaned orders after deduplication (includes outliers). |
| Valid Orders | `COUNT(order_id)` where `is_outlier = 'N'` | Only orders with `1 <= delivery_min <= 180`. |
| Avg Delivery Min | `AVG(delivery_min)` where `is_outlier = 'N'` | Outliers stay in the table for auditing, excluded from delivery averages. |
| Rated Orders | `COUNT(rating)` | Rows where `rating IS NOT NULL`. |
| Avg Rating | `AVG(rating)` | Missing ratings are `NULL` (never 0) and ignored by `AVG`. |
| Is Delayed | `delivery_min > promised_min` (`'Y'` or `'N'`) | Checked against promised minutes. |
| Delay Minutes | `delivery_min - promised_min` when delayed, else `0` | Used in delay cause analysis. |
| Delayed % | `(Delayed valid orders / Valid orders) * 100` | Calculated on valid orders (`is_outlier = 'N'`). |
| Delay Cause | `'None'` if not delayed; `'Not recorded'` if delayed and blank | Original causes: Traffic, Weather, Restaurant delay, Rider shortage, Address issue. |
| Top 10 Rank | `RANK() OVER (ORDER BY avg_rating DESC, avg_delivery_min ASC)` | Restricted to restaurants with `valid_orders >= 30` and `avg_rating IS NOT NULL`. |
