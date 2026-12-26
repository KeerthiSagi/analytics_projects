-- Where open time goes, before resolution.
SELECT
    t.state,
    sum(t.hours)                                           AS hours,
    count(DISTINCT t.incident_id)                          AS incidents,
    sum(t.hours) / sum(sum(t.hours)) OVER ()               AS share,
    median(t.hours)                                        AS median_hours
FROM state_time t
JOIN scoped($priorities, $months, $groups) USING (incident_id)
WHERE t.state NOT IN ('Resolved', 'Closed')
GROUP BY t.state
ORDER BY hours DESC;
