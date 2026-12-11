# Power BI Setup Notes

Get Data -> Oracle database (or CSVs from `data/clean/` if Oracle is not running), and import:
- `v_restaurant_summary`
- `v_top10_restaurants`
- `v_delay_causes`
- `v_monthly_summary`
- `orders`
- `restaurant`

Relationship:
- `restaurant[restaurant_id]` (1) -> `orders[restaurant_id]` (*)

## DAX Measures

```DAX
Total Orders = COUNTROWS(orders)
Valid Orders = CALCULATE(COUNTROWS(orders), orders[IS_OUTLIER] = "N")
Avg Delivery Min = CALCULATE(AVERAGE(orders[DELIVERY_MIN]), orders[IS_OUTLIER] = "N")
Avg Rating = AVERAGE(orders[RATING])
Delayed % = DIVIDE(CALCULATE(COUNTROWS(orders), orders[IS_OUTLIER] = "N", orders[IS_DELAYED] = "Y"), [Valid Orders])
Unrated Orders = CALCULATE(COUNTROWS(orders), ISBLANK(orders[RATING]))
```

## Report Pages

1. **Overview**: cards for Total Orders, Avg Delivery Min, Avg Rating, Delayed %. Slicers for city, cuisine and month. Monthly line chart.
2. **Restaurant ranking**: top 10 table from `v_top10_restaurants` with a bar chart of avg rating. Scatter of avg delivery time against avg rating for all restaurants.
3. **Delay causes**: bar chart of delayed orders by cause, plus avg delay minutes. Drill down from cause to restaurant.
4. **Data quality**: numbers from `docs/data_quality_report.md` (duplicates removed, outliers, missing ratings).

Save final workbook as `powerbi/food_delivery.pbix`.
