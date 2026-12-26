-- Results by priority, including tickets resolved in a day that still missed.
SELECT
    priority,
    count(*)                                               AS incidents,
    count(*) FILTER (missed_sla)                           AS missed,
    avg(CAST(missed_sla AS INTEGER))                       AS miss_rate,
    median(hours_to_resolve)                               AS median_hours,
    quantile_cont(hours_to_resolve, 0.9)                   AS p90_hours,
    count(*) FILTER (hours_to_resolve <= 24)               AS resolved_in_day,
    count(*) FILTER (hours_to_resolve <= 24 AND missed_sla) AS resolved_in_day_missed
FROM scoped($priorities, $months, $groups)
GROUP BY priority
ORDER BY priority;
