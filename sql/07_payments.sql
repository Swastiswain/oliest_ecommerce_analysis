-- Q6. How do people pay, and how many instalments do card users choose?
-- Payments are per order and can be split (e.g. a voucher plus a card).
SELECT p.payment_type,
       COUNT(DISTINCT p.order_id)                         AS orders,
       ROUND(100.0 * SUM(p.payment_value) / SUM(SUM(p.payment_value)) OVER (), 1) AS value_share_pct,
       ROUND(AVG(p.payment_value), 2)                     AS avg_payment_brl,
       ROUND(AVG(p.payment_installments), 2)              AS avg_installments
FROM payments p
JOIN delivered d USING (order_id)
GROUP BY p.payment_type
ORDER BY value_share_pct DESC;
