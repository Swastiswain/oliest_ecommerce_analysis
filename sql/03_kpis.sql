-- Q2. Headline numbers, including average order value (AOV).
SELECT COUNT(*)                                   AS orders,
       COUNT(DISTINCT customer_unique_id)         AS customers,
       ROUND(SUM(order_value), 0)                 AS revenue_brl,
       ROUND(AVG(order_value), 2)                 AS avg_order_value_brl,
       ROUND(MEDIAN(order_value), 2)              AS median_order_value_brl,
       ROUND(AVG(n_items), 2)                     AS avg_items_per_order,
       ROUND(100.0 * AVG(CAST(is_late AS INT)), 1) AS late_pct,
       ROUND(AVG(review_score), 2)                AS avg_review
FROM delivered;
