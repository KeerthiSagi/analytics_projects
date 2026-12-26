-- Do for-profit hospitals still score worse once location is taken out?
-- raw_gap compares each group with non-profits across the country;
-- within_state_gap compares hospitals with others in the same state first.
WITH base AS (
    SELECT group_name, hospitals, mean_ratio, ci_low, ci_high, mean_ratio_vs_state
    FROM mart.group_summary
    WHERE grouping = 'Ownership'
), reference AS (
    SELECT mean_ratio, mean_ratio_vs_state FROM base WHERE group_name = 'Non-profit'
)
SELECT b.group_name, b.hospitals, b.mean_ratio, b.ci_low, b.ci_high,
       b.mean_ratio - r.mean_ratio                   AS raw_gap,
       b.mean_ratio_vs_state - r.mean_ratio_vs_state AS within_state_gap
FROM base b CROSS JOIN reference r
ORDER BY b.mean_ratio DESC;
