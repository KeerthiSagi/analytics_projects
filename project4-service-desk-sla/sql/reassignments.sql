-- Miss rate and resolution time by number of reassignments.
SELECT
    CASE WHEN reassignments >= 5 THEN '5+' ELSE CAST(reassignments AS VARCHAR) END AS reassignments,
    count(*)                                               AS incidents,
    avg(CAST(missed_sla AS INTEGER))                       AS miss_rate,
    median(hours_to_resolve)                               AS median_hours
FROM scoped($priorities, $months, $groups)
GROUP BY 1
ORDER BY 1;
