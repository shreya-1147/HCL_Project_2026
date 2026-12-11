-- one row per restaurant
CREATE OR REPLACE VIEW v_restaurant_summary AS
SELECT r.restaurant_id,
       r.restaurant_name,
       r.cuisine,
       r.city,
       COUNT(o.order_id)                                              AS total_orders,
       NVL(SUM(CASE WHEN o.is_outlier = 'N' THEN 1 END), 0)           AS valid_orders,
       ROUND(AVG(CASE WHEN o.is_outlier = 'N' THEN o.delivery_min END), 2) AS avg_delivery_min,
       COUNT(o.rating)                                                AS rated_orders,
       ROUND(AVG(o.rating), 2)                                        AS avg_rating,
       NVL(ROUND(100 * SUM(CASE WHEN o.is_outlier = 'N' AND o.is_delayed = 'Y' THEN 1 END)
             / NULLIF(SUM(CASE WHEN o.is_outlier = 'N' THEN 1 END), 0), 2), 0) AS delayed_pct
FROM   restaurant r
LEFT   JOIN orders o ON o.restaurant_id = r.restaurant_id
GROUP  BY r.restaurant_id, r.restaurant_name, r.cuisine, r.city;

-- top 10 (min 30 valid orders, best rating first, faster delivery wins a tie)
CREATE OR REPLACE VIEW v_top10_restaurants AS
SELECT * FROM (
  SELECT s.*,
         RANK() OVER (ORDER BY avg_rating DESC, avg_delivery_min ASC) AS rank_top
  FROM   v_restaurant_summary s
  WHERE  valid_orders >= 30 AND avg_rating IS NOT NULL
)
WHERE rank_top <= 10
ORDER BY rank_top;

-- why orders are late
CREATE OR REPLACE VIEW v_delay_causes AS
SELECT delay_cause,
       COUNT(*)                                                  AS delayed_orders,
       ROUND(AVG(delivery_min - promised_min), 2)                AS avg_delay_min,
       ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 2)          AS share_pct
FROM   orders
WHERE  is_delayed = 'Y' AND is_outlier = 'N'
GROUP  BY delay_cause;

-- extra: delay by month, for the trend chart
CREATE OR REPLACE VIEW v_monthly_summary AS
SELECT TO_CHAR(order_date, 'YYYY-MM')                               AS month,
       COUNT(*)                                                     AS orders,
       ROUND(AVG(CASE WHEN is_outlier = 'N' THEN delivery_min END), 2) AS avg_delivery_min,
       ROUND(AVG(rating), 2)                                        AS avg_rating
FROM   orders
GROUP  BY TO_CHAR(order_date, 'YYYY-MM')
ORDER  BY 1;
