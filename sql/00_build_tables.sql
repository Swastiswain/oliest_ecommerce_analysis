-- Build clean tables from the raw CSV files.
-- Run order: this file first. Every later query reads these tables, never the CSVs.
-- {raw} is replaced by the data folder path when run_analysis.py runs this file.

CREATE OR REPLACE TABLE orders AS
SELECT * FROM read_csv_auto('{raw}/olist_orders_dataset.csv');

CREATE OR REPLACE TABLE customers AS
SELECT * FROM read_csv_auto('{raw}/olist_customers_dataset.csv');

CREATE OR REPLACE TABLE order_items AS
SELECT * FROM read_csv_auto('{raw}/olist_order_items_dataset.csv');

CREATE OR REPLACE TABLE payments AS
SELECT * FROM read_csv_auto('{raw}/olist_order_payments_dataset.csv');

CREATE OR REPLACE TABLE reviews AS
SELECT * FROM read_csv_auto('{raw}/olist_order_reviews_dataset.csv');

CREATE OR REPLACE TABLE sellers AS
SELECT * FROM read_csv_auto('{raw}/olist_sellers_dataset.csv');

-- Product categories are in Portuguese; add the English name, and 'unknown' when missing.
CREATE OR REPLACE TABLE products AS
SELECT p.product_id,
       COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS category
FROM read_csv_auto('{raw}/olist_products_dataset.csv') p
LEFT JOIN read_csv_auto('{raw}/product_category_name_translation.csv') t
       ON p.product_category_name = t.product_category_name;

-- ONE ROW PER ORDER. This is the table most questions use.
-- Items and payments are totalled per order FIRST, then joined.
-- Joining the raw items and payments tables directly would multiply rows
-- (an order with 2 items and 2 payments would appear 4 times).
CREATE OR REPLACE TABLE order_summary AS
WITH item_totals AS (
    SELECT order_id,
           COUNT(*)           AS n_items,
           SUM(price)         AS items_value,
           SUM(freight_value) AS freight_value
    FROM order_items
    GROUP BY order_id
),
review_per_order AS (          -- a few orders have more than one review: average them
    SELECT order_id, AVG(review_score) AS review_score
    FROM reviews
    GROUP BY order_id
)
SELECT o.order_id,
       c.customer_unique_id,                       -- the real person (customer_id changes every order)
       c.customer_state,
       o.order_status,
       o.order_purchase_timestamp                         AS purchased_at,
       DATE_TRUNC('month', o.order_purchase_timestamp)   AS purchase_month,
       o.order_delivered_customer_date                    AS delivered_at,
       o.order_estimated_delivery_date                    AS estimated_at,
       i.n_items,
       i.items_value,
       i.freight_value,
       i.items_value + i.freight_value                    AS order_value,
       DATE_DIFF('day', o.order_purchase_timestamp, o.order_delivered_customer_date) AS delivery_days,
       -- late = arrived on a later calendar day than promised
       CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE) AS is_late,
       r.review_score
FROM orders o
JOIN customers c          ON o.customer_id = c.customer_id
LEFT JOIN item_totals i   ON o.order_id = i.order_id
LEFT JOIN review_per_order r ON o.order_id = r.order_id;

-- Delivered orders inside the analysis window.
-- Sep-Dec 2016 and Sep-Oct 2018 have almost no orders, so they are left out
-- of trends; otherwise charts would show a false collapse at the end.
CREATE OR REPLACE VIEW delivered AS
SELECT *
FROM order_summary
WHERE order_status = 'delivered'
  AND delivered_at IS NOT NULL
  AND purchase_month BETWEEN DATE '2017-01-01' AND DATE '2018-08-01';
