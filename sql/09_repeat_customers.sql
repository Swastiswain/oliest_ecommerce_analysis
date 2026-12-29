-- Q7. What share of customers ever buy a second time?
-- Uses customer_unique_id: customer_id would make everyone look like a one-time buyer.
WITH per_customer AS (
    SELECT customer_unique_id,
           COUNT(*)          AS orders,
           SUM(order_value)  AS spend
    FROM delivered
    GROUP BY customer_unique_id
)
SELECT COUNT(*)                                          AS customers,
       SUM(CAST(orders > 1 AS INT))                      AS repeat_customers,
       ROUND(100.0 * AVG(CAST(orders > 1 AS INT)), 2)    AS repeat_pct,
       ROUND(100.0 * SUM(CASE WHEN orders > 1 THEN spend END) / SUM(spend), 1) AS repeat_revenue_pct
FROM per_customer;
