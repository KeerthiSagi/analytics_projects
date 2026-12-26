-- How long resolved tickets wait to be closed.
SELECT
    count(*)                                               AS incidents,
    median(hours_resolved_to_closed)                       AS median_wait_hours,
    avg(CAST(hours_resolved_to_closed BETWEEN 120 AND 121 AS INTEGER)) AS five_day_share
FROM scoped($priorities, $months, $groups)
WHERE resolved_at IS NOT NULL;
