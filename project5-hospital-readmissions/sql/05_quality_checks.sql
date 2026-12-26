-- Each row is one check. The build stops if any has failures > 0.
SELECT 'every source row reached the fact table' AS check_name,
       abs((SELECT count(*) FROM staging.hrrp) - (SELECT count(*) FROM core.fact_readmission)) AS failures
UNION ALL
SELECT 'every hospital has all six conditions',
       (SELECT count(*) FROM (SELECT facility_id FROM core.fact_readmission
                              GROUP BY facility_id HAVING count(*) <> 6) x)
UNION ALL
SELECT 'published ratio equals predicted / expected (to 0.0002)',
       (SELECT count(*) FROM core.fact_readmission
        WHERE abs(predicted_rate / expected_rate - excess_ratio) > 0.0002)
UNION ALL
SELECT 'counts are hidden only when flagged',
       (SELECT count(*) FROM core.fact_readmission
        WHERE excess_ratio IS NOT NULL
          AND (readmissions IS NULL) <> count_suppressed)
UNION ALL
SELECT 'no published count is under the 11-case limit',
       (SELECT count(*) FROM core.fact_readmission
        WHERE excess_ratio IS NOT NULL AND readmissions < 11)
UNION ALL
SELECT 'one reporting period in the file',
       (SELECT count(DISTINCT (period_start, period_end)) - 1 FROM core.fact_readmission)
UNION ALL
SELECT 'every ownership value is mapped',
       (SELECT count(*) FROM core.dim_hospital WHERE in_directory AND ownership_group = 'Unknown')
UNION ALL
SELECT 'under 2% of hospitals are missing from the directory',
       (SELECT (count(*) FILTER (WHERE NOT in_directory) > 0.02 * count(*))::int FROM core.dim_hospital);
