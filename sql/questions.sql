-- Q1
SELECT count(*) AS delivered_orders FROM orders;
-- Q2
SELECT city, round(sum(gmv-refund),2) AS net_gmv FROM orders WHERE since_launch GROUP BY 1 ORDER BY 2 DESC;
-- Q3
SELECT round(100.0*avg((period='night')::INT),2) AS night_share_pct FROM orders WHERE since_launch;
-- Q4
SELECT period, count(*) AS orders, round(avg(gmv),2) AS aov FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
-- Q5
SELECT period, round(100.0*avg((delivered_minutes<=promised_minutes)::INT),2) AS on_time_pct FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
-- Q6
WITH a AS (SELECT period, count(*) n, sum(revenue-rider_cost-packaging) m FROM econ WHERE since_launch GROUP BY 1)
SELECT period, round((m - CASE WHEN period='night' THEN (SELECT sum(cost) FROM night_store_cost) ELSE 0 END)/n,2) AS cm_per_order FROM a ORDER BY 1 DESC;
-- Q7
WITH a AS (SELECT city, count(*) n, sum(revenue-rider_cost-packaging) m FROM econ WHERE since_launch AND period='night' GROUP BY 1)
SELECT city, n AS night_orders, round((m-cost)/n,2) AS cm_per_night_order FROM a JOIN night_store_cost USING(city) ORDER BY 3;
-- Q8
WITH c AS (SELECT customer_id, count(*) n FROM orders WHERE since_launch AND period='night' GROUP BY 1)
SELECT count(*) AS night_customers, count(*) FILTER (n>=2) AS repeaters, round(100.0*avg((n>=2)::INT),2) AS repeat_pct FROM c;
-- Q9
SELECT period, round(100.0*sum(refund)/sum(gmv),2) AS refund_rate_pct FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
-- Q10
SELECT (SELECT count(*) FROM raw) - (SELECT count(*) FROM dedup) AS duplicate_rows_removed;
-- Q11
SELECT count(*) AS utc_rows FROM raw WHERE created_at LIKE '%Z';
-- Q12
WITH n AS (SELECT customer_id, count(*) k FROM orders WHERE since_launch AND period='night' GROUP BY 1),
g AS (SELECT experiment_group grp, count(*) users, sum(coalesce(k,0)) night_orders, sum(coalesce(k,0))*1.0/count(*) per_user
      FROM experiment LEFT JOIN n USING(customer_id) GROUP BY 1)
SELECT grp, users, night_orders, round(per_user,4) AS per_user,
  round(100*(per_user/(SELECT per_user FROM g WHERE grp='control')-1),2) AS lift_pct FROM g ORDER BY grp;
