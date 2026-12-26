-- How concentrated are the readmissions above expected? Hospitals are ranked by
-- their total, split into ten equal groups, and the share is accumulated.
WITH per_hospital AS (
    SELECT facility_id, sum(excess_readmissions) AS above_expected
    FROM mart.hospital_condition
    WHERE excess_readmissions > 0
    GROUP BY facility_id
), ranked AS (
    SELECT above_expected, ntile(10) OVER (ORDER BY above_expected DESC) AS decile
    FROM per_hospital
)
SELECT decile,
       count(*)                    AS hospitals,
       round(sum(above_expected))  AS readmissions_above_expected,
       round(100 * sum(sum(above_expected)) OVER (ORDER BY decile)
             / sum(sum(above_expected)) OVER (), 1) AS cumulative_pct
FROM ranked
GROUP BY decile
ORDER BY decile;
