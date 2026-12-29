-- Q5. Do late deliveries get worse reviews?
-- Days late are grouped so the effect of a small vs a big delay can be compared.
WITH d AS (
    SELECT review_score,
           DATE_DIFF('day', CAST(estimated_at AS DATE), CAST(delivered_at AS DATE)) AS days_late
    FROM delivered
    WHERE review_score IS NOT NULL
)
SELECT CASE WHEN days_late <= 0  THEN '1. on time'
            WHEN days_late <= 3  THEN '2. 1-3 days late'
            WHEN days_late <= 7  THEN '3. 4-7 days late'
            ELSE                      '4. over 7 days late' END AS delivery,
       COUNT(*)                                             AS orders,
       ROUND(AVG(review_score), 2)                          AS avg_review,
       ROUND(100.0 * AVG(CAST(review_score <= 2 AS INT)), 1) AS bad_review_pct
FROM d
GROUP BY delivery
ORDER BY delivery;
