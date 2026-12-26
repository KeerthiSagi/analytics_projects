-- Which clock does the SLA flag follow? For each priority, try every cut-off in
-- weekdays and measure how often "over the cut-off" agrees with the flag, once
-- timing to resolution and once timing to closure. Same tickets for both.
WITH timed AS (
    SELECT priority, missed_sla, weekdays_to_resolve, weekdays_to_close
    FROM scoped($priorities, $months, $groups)
    WHERE resolved_at IS NOT NULL
),
clocks AS (
    SELECT priority, missed_sla, 'Opened to resolved' AS clock, weekdays_to_resolve AS days FROM timed
    UNION ALL
    SELECT priority, missed_sla, 'Opened to closed', weekdays_to_close FROM timed
)
SELECT
    priority,
    clock,
    cutoff,
    count(*)                                               AS incidents,
    avg(CAST((days > cutoff) = missed_sla AS INTEGER))     AS agreement
FROM clocks CROSS JOIN generate_series(0, 30) AS g(cutoff)
GROUP BY ALL
ORDER BY priority, clock, cutoff;
