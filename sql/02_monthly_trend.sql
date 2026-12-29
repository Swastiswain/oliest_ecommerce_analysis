-- Q1. How did orders and revenue change by month?
-- Revenue = item prices + freight, delivered orders only, in Brazilian reais (BRL).
SELECT purchase_month,
       COUNT(*)                    AS orders,
       ROUND(SUM(order_value), 0)  AS revenue_brl,
       COUNT(DISTINCT customer_unique_id) AS customers
FROM delivered
GROUP BY purchase_month
ORDER BY purchase_month;
