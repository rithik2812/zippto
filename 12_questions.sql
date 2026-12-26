-- Zippto Night Owl v1.1 — answers to the 12 business questions
-- PostgreSQL-style SQL. Load raw_orders, stores, experiment_assignment and clean_orders.
-- clean_orders is the output of analysis.py. dt_ist is normalized to Asia/Kolkata.
-- refund_gmv is a NEGATIVE adjustment (zero where no refund is linked).

-- Q1. Delivered orders after cleaning, all 16 weeks: 316,981
SELECT COUNT(*) AS delivered_orders
FROM clean_orders
WHERE status = 'DELIVERED';

-- Q2. Net GMV by city since launch (GMV + negative refund adjustment), ranked.
SELECT city, SUM(gmv + COALESCE(refund_gmv, 0)) AS net_gmv_inr
FROM clean_orders
WHERE dt_ist >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY city
ORDER BY net_gmv_inr DESC;

-- Q3. Night share since launch. Night = 00:00–03:59 IST.
SELECT 100.0 * AVG(CASE WHEN EXTRACT(HOUR FROM dt_ist) BETWEEN 0 AND 3 THEN 1.0 ELSE 0.0 END) AS night_order_share_pct
FROM clean_orders
WHERE dt_ist >= TIMESTAMP '2026-09-28 00:00:00';

-- Q4. AOV (GMV) for night and day since launch.
SELECT CASE WHEN EXTRACT(HOUR FROM dt_ist) BETWEEN 0 AND 3 THEN 'Night' ELSE 'Day' END AS period,
       AVG(gmv) AS aov_inr
FROM clean_orders
WHERE dt_ist >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY 1;

-- Q5. On-time percentage for night and day since launch.
SELECT CASE WHEN EXTRACT(HOUR FROM dt_ist) BETWEEN 0 AND 3 THEN 'Night' ELSE 'Day' END AS period,
       100.0 * AVG(CASE WHEN delivered_minutes <= promised_minutes THEN 1.0 ELSE 0.0 END) AS on_time_pct
FROM clean_orders
WHERE dt_ist >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY 1;

-- Q6. CM/order. Fixed store costs cover every night-enabled store-night, including zero-order nights.
WITH bounds AS (
  SELECT DATE '2026-09-28' AS launch_date, MAX(dt_ist::date) AS last_date FROM clean_orders
), eligible_store_nights AS (
  SELECT COUNT(*) AS n_store_nights
  FROM stores s CROSS JOIN bounds b
  CROSS JOIN LATERAL generate_series(b.launch_date, b.last_date, INTERVAL '1 day') d
  WHERE s.night_enabled = TRUE
), night AS (
  SELECT COUNT(*) AS n,
         SUM(net_revenue - rider_cost - packaging_cost) AS pre_store_cm
  FROM clean_orders
  WHERE dt_ist >= TIMESTAMP '2026-09-28 00:00:00'
    AND EXTRACT(HOUR FROM dt_ist) BETWEEN 0 AND 3
), day AS (
  SELECT AVG(net_revenue - rider_cost - packaging_cost) AS cm_per_order
  FROM clean_orders
  WHERE dt_ist >= TIMESTAMP '2026-09-28 00:00:00'
    AND EXTRACT(HOUR FROM dt_ist) NOT BETWEEN 0 AND 3
)
SELECT (night.pre_store_cm - eligible_store_nights.n_store_nights * 2300.0) / night.n AS night_cm_per_order,
       day.cm_per_order AS day_cm_per_order
FROM night CROSS JOIN eligible_store_nights CROSS JOIN day;

-- Q7. City with the most negative night contribution margin/order.
SELECT city, AVG(contribution_margin) AS night_cm_per_order
FROM clean_orders
WHERE dt_ist >= TIMESTAMP '2026-09-28 00:00:00'
  AND EXTRACT(HOUR FROM dt_ist) BETWEEN 0 AND 3
GROUP BY city
ORDER BY night_cm_per_order ASC
LIMIT 1;

-- Q8. Night repeat rate among customers with >=1 night order since launch.
WITH per_customer AS (
  SELECT customer_id, COUNT(*) AS night_orders
  FROM clean_orders
  WHERE dt_ist >= TIMESTAMP '2026-09-28 00:00:00'
    AND EXTRACT(HOUR FROM dt_ist) BETWEEN 0 AND 3
  GROUP BY customer_id
)
SELECT 100.0 * AVG(CASE WHEN night_orders >= 2 THEN 1.0 ELSE 0.0 END) AS repeat_rate_pct
FROM per_customer;

-- Q9. Refund rate = absolute refunded GMV / GMV. refund_gmv is negative.
SELECT CASE WHEN EXTRACT(HOUR FROM dt_ist) BETWEEN 0 AND 3 THEN 'Night' ELSE 'Day' END AS period,
       -100.0 * SUM(COALESCE(refund_gmv, 0)) / NULLIF(SUM(gmv), 0) AS refund_rate_pct
FROM clean_orders
WHERE dt_ist >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY 1;

-- Q10. Duplicate order rows removed: 3,702 extra rows (1,133 exact duplicate rows).
SELECT COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_order_rows_removed
FROM raw_orders;

-- Q11. Raw rows with UTC Z timestamps: 102,224.
SELECT COUNT(*) AS utc_timestamp_rows
FROM raw_orders
WHERE created_at LIKE '%Z';

-- Q12. Night orders per assigned user; denominator includes assigned users with zero night orders.
WITH assigned AS (
  SELECT customer_id, experiment_group, assigned_at FROM experiment_assignment
), per_customer_orders AS (
  SELECT a.customer_id, a.experiment_group,
         COUNT(c.order_id) FILTER (WHERE c.dt_ist >= TIMESTAMP '2026-09-28 00:00:00'
           AND EXTRACT(HOUR FROM c.dt_ist) BETWEEN 0 AND 3
           AND c.dt_ist >= a.assigned_at) AS night_orders
  FROM assigned a LEFT JOIN clean_orders c ON c.customer_id = a.customer_id
  GROUP BY a.customer_id, a.experiment_group
), rates AS (
  SELECT experiment_group, AVG(night_orders::numeric) AS night_orders_per_assigned_user
  FROM per_customer_orders GROUP BY experiment_group
)
SELECT experiment_group, night_orders_per_assigned_user,
       100.0 * (MAX(night_orders_per_assigned_user) FILTER (WHERE experiment_group = 'free_delivery') /
                MAX(night_orders_per_assigned_user) FILTER (WHERE experiment_group = 'control') - 1) AS lift_pct
FROM rates
GROUP BY experiment_group, night_orders_per_assigned_user;
