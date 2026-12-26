-- Support groups compared with what their mix of work would predict.
-- expected = the desk-wide miss rate for the same priority and month opened, so
-- a group is not blamed for getting harder tickets or for the slow first weeks.
-- 29 February is a single day, so it is grouped with March.
WITH baseline AS (
    SELECT priority, greatest(date_trunc('month', opened_at), DATE '2016-03-01') AS month,
           avg(CAST(missed_sla AS INTEGER)) AS expected_rate
    FROM incidents
    GROUP BY ALL
)
SELECT
    s.assignment_group,
    count(*)                                               AS incidents,
    count(*) FILTER (s.missed_sla)                         AS missed,
    avg(CAST(s.missed_sla AS INTEGER))                     AS miss_rate,
    avg(b.expected_rate)                                   AS expected_rate,
    count(*) FILTER (s.missed_sla) - sum(b.expected_rate)  AS extra_misses,
    median(s.hours_to_resolve)                             AS median_hours,
    avg(s.reassignments)                                   AS avg_reassignments
FROM scoped($priorities, $months, $groups) s
JOIN baseline b
  ON b.priority = s.priority
 AND b.month = greatest(date_trunc('month', s.opened_at), DATE '2016-03-01')
GROUP BY s.assignment_group
HAVING count(*) >= $min_incidents
ORDER BY extra_misses DESC;
