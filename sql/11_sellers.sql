-- Q9. Which sellers have many late orders or poor reviews?
-- Only sellers with at least 50 delivered orders, so one bad week does not label a seller.
WITH seller_orders AS (
    SELECT DISTINCT oi.seller_id, d.order_id, d.is_late, d.review_score
    FROM order_items oi
    JOIN delivered d USING (order_id)
),
stats AS (
    SELECT seller_id,
           COUNT(*)                                     AS orders,
           ROUND(100.0 * AVG(CAST(is_late AS INT)), 1)  AS late_pct,
           ROUND(AVG(review_score), 2)                  AS avg_review
    FROM seller_orders
    GROUP BY seller_id
    HAVING COUNT(*) >= 50
)
SELECT s.seller_id, se.seller_state, s.orders, s.late_pct, s.avg_review,
       NTILE(10) OVER (ORDER BY s.avg_review) AS review_decile   -- 1 = worst 10%
FROM stats s
JOIN sellers se USING (seller_id)
ORDER BY s.avg_review
LIMIT 20;
