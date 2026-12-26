-- 1. raw: all columns as text
CREATE OR REPLACE TABLE raw AS SELECT * FROM read_csv('data/orders.csv.gz', header=true, all_varchar=true);

-- 2. standardise city, convert UTC ('...Z', legacy_pos) to IST (+5:30)
CREATE OR REPLACE TABLE std AS
SELECT order_id, regexp_replace(order_id,'-R$','') AS base_id, customer_id, store_id, rider_id,
  CASE lower(trim(city))
    WHEN 'bengaluru' THEN 'Bengaluru' WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru'
    WHEN 'mumbai' THEN 'Mumbai' WHEN 'bombay' THEN 'Mumbai'
    WHEN 'gurugram' THEN 'Gurugram' WHEN 'gurgaon' THEN 'Gurugram'
    WHEN 'hyderabad' THEN 'Hyderabad' WHEN 'hyd' THEN 'Hyderabad' END AS city,
  CASE WHEN created_at LIKE '%Z'
       THEN strptime(created_at,'%Y-%m-%dT%H:%M:%SZ') + INTERVAL '330 minutes'
       ELSE strptime(created_at,'%Y-%m-%d %H:%M:%S') END AS created_ist,
  status, gmv::DOUBLE AS gmv, discount::DOUBLE AS discount, delivery_fee::DOUBLE AS delivery_fee, promo_code,
  promised_minutes::DOUBLE AS promised_minutes, TRY_CAST(delivered_minutes AS DOUBLE) AS delivered_minutes,
  is_test='True' OR customer_id='C_TEST_QA' AS is_test
FROM raw;

-- 3. one row per order_id (refunds have their own '-R' id), then drop test orders
CREATE OR REPLACE TABLE dedup AS
SELECT * FROM std QUALIFY row_number() OVER (PARTITION BY order_id ORDER BY created_ist) = 1;

CREATE OR REPLACE TABLE refunds AS
SELECT base_id, -sum(gmv) AS refund FROM dedup WHERE status='REFUNDED' AND NOT is_test GROUP BY 1;

-- 4. clean delivered orders; refund is attributed to the original order's city and time
CREATE OR REPLACE TABLE orders AS
SELECT d.*, coalesce(r.refund,0) AS refund,
  CASE WHEN hour(created_ist) < 4 THEN 'night' ELSE 'day' END AS period,
  created_ist >= TIMESTAMP '2026-09-28 00:00:00' AS since_launch
FROM dedup d LEFT JOIN refunds r USING (base_id)
WHERE d.status='DELIVERED' AND NOT d.is_test;

CREATE OR REPLACE TABLE stores AS SELECT * FROM read_csv('data/stores.csv');
CREATE OR REPLACE TABLE rider_cost AS SELECT * FROM read_csv('data/cost_rider_by_hour.csv');
CREATE OR REPLACE TABLE experiment AS SELECT * FROM read_csv('data/experiment_assignment.csv');

-- 5. unit economics (cost_sheet.json)
CREATE OR REPLACE VIEW econ AS
SELECT o.*, 0.22*(gmv-discount)+delivery_fee AS revenue, c.rider_cost_per_order AS rider_cost, 7.0 AS packaging
FROM orders o JOIN rider_cost c ON c.hour = hour(o.created_ist);

CREATE OR REPLACE VIEW night_store_cost AS
SELECT city, count(*) * 2300.0 *
  (SELECT date_diff('day', DATE '2026-09-28', max(created_ist)::DATE)+1 FROM orders) AS cost
FROM stores WHERE night_enabled GROUP BY city;
