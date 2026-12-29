-- Q0. Data quality checks. Run before trusting any other result.
SELECT 'orders'                                  AS check_name, COUNT(*)                         AS value FROM orders
UNION ALL SELECT 'distinct order ids',             COUNT(DISTINCT order_id)                      FROM orders
UNION ALL SELECT 'customer ids (one per order)',   COUNT(DISTINCT customer_id)                   FROM customers
UNION ALL SELECT 'real customers (unique ids)',    COUNT(DISTINCT customer_unique_id)            FROM customers
UNION ALL SELECT 'orders with no items',           COUNT(*) FROM order_summary WHERE n_items IS NULL
UNION ALL SELECT 'delivered orders with no delivery date',
                 COUNT(*) FROM orders WHERE order_status = 'delivered' AND order_delivered_customer_date IS NULL
UNION ALL SELECT 'orders with more than one review',
                 COUNT(*) FROM (SELECT order_id FROM reviews GROUP BY order_id HAVING COUNT(*) > 1)
UNION ALL SELECT 'products with no category',      COUNT(*) FROM products WHERE category = 'unknown'
UNION ALL SELECT 'delivered orders in analysis window', COUNT(*) FROM delivered;
