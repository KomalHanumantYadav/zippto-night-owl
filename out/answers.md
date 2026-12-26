# Answer table

## Q1

```sql
SELECT count(*) AS delivered_orders FROM orders;
```

```
 delivered_orders
           316981
```

## Q2

```sql
SELECT city, round(sum(gmv-refund),2) AS net_gmv FROM orders WHERE since_launch GROUP BY 1 ORDER BY 2 DESC;
```

```
     city     net_gmv
Bengaluru 32123771.74
   Mumbai 29164027.49
 Gurugram 17017372.66
Hyderabad 16815852.52
```

## Q3

```sql
SELECT round(100.0*avg((period='night')::INT),2) AS night_share_pct FROM orders WHERE since_launch;
```

```
 night_share_pct
           16.89
```

## Q4

```sql
SELECT period, count(*) AS orders, round(avg(gmv),2) AS aov FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
```

```
period  orders    aov
 night   29343 475.08
   day  144383 575.30
```

## Q5

```sql
SELECT period, round(100.0*avg((delivered_minutes<=promised_minutes)::INT),2) AS on_time_pct FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
```

```
period  on_time_pct
 night        80.31
   day        66.58
```

## Q6

```sql
WITH a AS (SELECT period, count(*) n, sum(revenue-rider_cost-packaging) m FROM econ WHERE since_launch GROUP BY 1)
SELECT period, round((m - CASE WHEN period='night' THEN (SELECT sum(cost) FROM night_store_cost) ELSE 0 END)/n,2) AS cm_per_order FROM a ORDER BY 1 DESC;
```

```
period  cm_per_order
 night        -21.52
   day         97.17
```

## Q7

```sql
WITH a AS (SELECT city, count(*) n, sum(revenue-rider_cost-packaging) m FROM econ WHERE since_launch AND period='night' GROUP BY 1)
SELECT city, n AS night_orders, round((m-cost)/n,2) AS cm_per_night_order FROM a JOIN night_store_cost USING(city) ORDER BY 3;
```

```
     city  night_orders  cm_per_night_order
Hyderabad          5061              -52.14
 Gurugram          5239              -50.65
   Mumbai          8973               -9.41
Bengaluru         10070               -1.77
```

## Q8

```sql
WITH c AS (SELECT customer_id, count(*) n FROM orders WHERE since_launch AND period='night' GROUP BY 1)
SELECT count(*) AS night_customers, count(*) FILTER (n>=2) AS repeaters, round(100.0*avg((n>=2)::INT),2) AS repeat_pct FROM c;
```

```
 night_customers  repeaters  repeat_pct
            8968       7687       85.72
```

## Q9

```sql
SELECT period, round(100.0*sum(refund)/sum(gmv),2) AS refund_rate_pct FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
```

```
period  refund_rate_pct
 night             2.72
   day             1.81
```

## Q10

```sql
SELECT (SELECT count(*) FROM raw) - (SELECT count(*) FROM dedup) AS duplicate_rows_removed;
```

```
 duplicate_rows_removed
                   3702
```

## Q11

```sql
SELECT count(*) AS utc_rows FROM raw WHERE created_at LIKE '%Z';
```

```
 utc_rows
   102224
```

## Q12

```sql
WITH n AS (SELECT customer_id, count(*) k FROM orders WHERE since_launch AND period='night' GROUP BY 1),
g AS (SELECT experiment_group grp, count(*) users, sum(coalesce(k,0)) night_orders, sum(coalesce(k,0))*1.0/count(*) per_user
      FROM experiment LEFT JOIN n USING(customer_id) GROUP BY 1)
SELECT grp, users, night_orders, round(per_user,4) AS per_user,
  round(100*(per_user/(SELECT per_user FROM g WHERE grp='control')-1),2) AS lift_pct FROM g ORDER BY grp;
```

```
          grp  users  night_orders  per_user  lift_pct
      control  20902       13589.0    0.6501      0.00
free_delivery  21098       15754.0    0.7467     14.85
```
