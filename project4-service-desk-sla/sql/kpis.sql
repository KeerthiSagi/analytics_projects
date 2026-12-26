-- Headline numbers. Medians and P90, because a few very long tickets pull the mean up.
SELECT
    count(*)                                               AS incidents,
    count(*) FILTER (missed_sla)                           AS missed,
    avg(CAST(missed_sla AS INTEGER))                       AS miss_rate,
    median(hours_to_resolve)                               AS median_hours,
    quantile_cont(hours_to_resolve, 0.9)                   AS p90_hours,
    avg(hours_to_resolve)                                  AS mean_hours,
    count(*) FILTER (hours_to_resolve IS NULL)             AS no_resolved_time,
    avg(CAST(reassignments > 0 AS INTEGER))                AS reassigned_rate,
    count(*) FILTER (reopens > 0)                          AS reopened
FROM scoped($priorities, $months, $groups);
