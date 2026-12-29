-- Q4. How long does delivery take, and how often is it late, by customer state?
SELECT customer_state,
       COUNT(*)                                     AS orders,
       ROUND(MEDIAN(delivery_days), 1)              AS median_delivery_days,
       ROUND(100.0 * AVG(CAST(is_late AS INT)), 1)  AS late_pct,
       ROUND(100.0 * SUM(freight_value) / SUM(items_value), 1) AS freight_pct_of_price
FROM delivered
GROUP BY customer_state
HAVING COUNT(*) >= 300          -- small states give unreliable rates
ORDER BY late_pct DESC;
