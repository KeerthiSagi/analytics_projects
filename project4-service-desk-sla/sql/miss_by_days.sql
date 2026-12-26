-- Miss rate against weekdays to resolution and weekdays to closure.
WITH clocks AS (
    SELECT missed_sla, 'Opened to resolved' AS clock, weekdays_to_resolve AS days
    FROM scoped($priorities, $months, $groups) WHERE resolved_at IS NOT NULL
    UNION ALL
    SELECT missed_sla, 'Opened to closed', weekdays_to_close
    FROM scoped($priorities, $months, $groups) WHERE resolved_at IS NOT NULL
)
SELECT clock, least(days, 20) AS days, count(*) AS incidents,
       avg(CAST(missed_sla AS INTEGER)) AS miss_rate
FROM clocks
GROUP BY ALL
ORDER BY clock, days;
