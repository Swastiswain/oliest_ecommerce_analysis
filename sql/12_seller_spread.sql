-- Q9b. How much of the late problem sits with a few sellers?
WITH seller_orders AS (
    SELECT DISTINCT oi.seller_id, d.order_id, d.is_late
    FROM order_items oi
    JOIN delivered d USING (order_id)
),
per_seller AS (
    SELECT seller_id, SUM(CAST(is_late AS INT)) AS late_orders
    FROM seller_orders GROUP BY seller_id
),
ranked AS (
    SELECT late_orders,
           ROW_NUMBER() OVER (ORDER BY late_orders DESC) AS rnk,
           COUNT(*) OVER ()                               AS n_sellers,
           SUM(late_orders) OVER ()                       AS all_late
    FROM per_seller
)
SELECT MAX(n_sellers)                                              AS sellers,
       ROUND(100.0 * SUM(CASE WHEN rnk <= 0.05 * n_sellers THEN late_orders END) / MAX(all_late), 1)
                                                                   AS top5pct_sellers_share_of_late_orders
FROM ranked;
