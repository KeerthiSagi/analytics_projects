-- Which states are furthest from expected? States with under 10 comparable
-- hospitals are left out because one hospital could move their average.
SELECT state_rank, state_name, region, hospitals, mean_ratio, pct_above_expected
FROM mart.state_summary
WHERE enough_hospitals
ORDER BY state_rank;
