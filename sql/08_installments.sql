-- Q6b. Do bigger orders use more credit-card instalments?
WITH card AS (
    SELECT p.order_id, MAX(p.payment_installments) AS installments, d.order_value
    FROM payments p
    JOIN delivered d USING (order_id)
    WHERE p.payment_type = 'credit_card'
    GROUP BY p.order_id, d.order_value
)
SELECT CASE WHEN installments <= 1 THEN '1 (pay in full)'
            WHEN installments <= 3 THEN '2-3'
            WHEN installments <= 6 THEN '4-6'
            ELSE '7 or more' END              AS installments,
       COUNT(*)                                AS orders,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_pct,
       ROUND(MEDIAN(order_value), 2)           AS median_order_value_brl
FROM card
GROUP BY 1
ORDER BY MIN(installments);
