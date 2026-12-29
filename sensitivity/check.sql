-- An alternative calculation in SQLite 3. Read the CSV into an empty table
-- with the four column names in its header (instructions in README.md).
-- Join the full archive first, so that each area's first retained hour
-- still has a predecessor. The preceding row must be exactly an hour earlier.
WITH matched AS (
  SELECT x.region, x.hour_ending_utc,
         CAST(x.actual_mw AS INTEGER) AS demand,
         abs(x.actual_mw - x.forecast_mw) AS base,
         abs(x.actual_mw - y.forecast_mw) AS shifted
  FROM energy AS x JOIN energy AS y
    ON y.region = x.region
   AND y.hour_ending_utc = strftime('%Y-%m-%dT%H:%M:%SZ', x.hour_ending_utc, '-1 hour')
  WHERE x.hour_ending_utc >= '2025-08-02T00:00:00Z'
    AND x.hour_ending_utc < '2025-09-30T00:00:00Z'
), totals AS (
  SELECT region, COUNT(*) AS n, sum(demand) AS load_sum,
         sum(base) AS gap, sum(shifted) AS moved,
         sum(shifted < base) AS improved,
         sum(shifted = base) AS tied,
         sum(shifted > base) AS worsened
  FROM matched GROUP BY region
)
SELECT COUNT(*) AS regions, SUM(n) AS pairs,
       round(1.0*sum(gap)/sum(n),4) AS original_mae,
       round(1.0*sum(moved)/sum(n),4) AS prior_hour_mae,
       round(100.0*sum(gap)/sum(load_sum),4) AS original_pooled_wape,
       round(100.0*sum(moved)/sum(load_sum),4) AS prior_hour_pooled_wape,
       round(avg(100.0*gap/load_sum),4) AS original_mean_wape,
       round(avg(100.0*moved/load_sum),4) AS prior_hour_mean_wape,
       sum(improved) AS improved, sum(tied) AS tied, sum(worsened) AS worsened
FROM totals;
