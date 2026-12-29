-- Q8. Cohort retention: of the customers whose FIRST order was in a given month,
-- what share ordered again 1, 2, 3 ... months later?
WITH firsts AS (
    SELECT customer_unique_id, MIN(purchase_month) AS cohort
    FROM delivered
    GROUP BY customer_unique_id
),
activity AS (
    SELECT DISTINCT d.customer_unique_id, f.cohort,
           DATE_DIFF('month', f.cohort, d.purchase_month) AS months_later
    FROM delivered d
    JOIN firsts f USING (customer_unique_id)
),
sizes AS (
    SELECT cohort, COUNT(*) AS cohort_size FROM firsts GROUP BY cohort
)
SELECT a.cohort,
       s.cohort_size,
       a.months_later,
       COUNT(*)                                          AS active_customers,
       ROUND(100.0 * COUNT(*) / s.cohort_size, 2)        AS retention_pct
FROM activity a
JOIN sizes s USING (cohort)
WHERE a.months_later BETWEEN 1 AND 6
GROUP BY a.cohort, s.cohort_size, a.months_later
ORDER BY a.cohort, a.months_later;
