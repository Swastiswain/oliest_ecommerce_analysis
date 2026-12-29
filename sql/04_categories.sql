-- Q3. Which product categories bring the most revenue?
-- Item level: one order can hold items from several categories.
WITH items AS (
    SELECT p.category, oi.order_id, oi.price, oi.freight_value
    FROM order_items oi
    JOIN products p USING (product_id)
    JOIN delivered d USING (order_id)
)
SELECT category,
       COUNT(DISTINCT order_id)               AS orders,
       ROUND(SUM(price), 0)                   AS revenue_brl,
       ROUND(AVG(price), 2)                   AS avg_item_price_brl,
       ROUND(100.0 * SUM(price) / SUM(SUM(price)) OVER (), 1) AS revenue_share_pct
FROM items
GROUP BY category
ORDER BY revenue_brl DESC
LIMIT 15;
