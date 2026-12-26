-- Misses that would pass if the clock stopped when the ticket was resolved.
-- The cut-offs are inferred from the data (see sla_clock.sql), not documented by
-- the source. Critical and High have none: nearly every ticket is a miss.
WITH cutoffs(priority, cutoff) AS (
    VALUES ('3 - Moderate', 6), ('4 - Low', 14)
)
SELECT
    priority,
    any_value(cutoff)                                                  AS cutoff_weekdays,
    count(*)                                                           AS incidents,
    count(*) FILTER (missed_sla)                                       AS missed,
    count(*) FILTER (missed_sla AND weekdays_to_resolve <= cutoff)     AS missed_but_resolved_in_time
FROM scoped($priorities, $months, $groups)
JOIN cutoffs USING (priority)
WHERE resolved_at IS NOT NULL
GROUP BY priority
ORDER BY priority;
