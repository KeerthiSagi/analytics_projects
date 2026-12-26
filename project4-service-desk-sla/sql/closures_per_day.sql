-- Tickets closed per day in March and April 2016, with idle days kept as zero.
WITH closed AS (
    SELECT CAST(closed_at AS DATE) AS day, count(*) AS incidents,
           median(hours_resolved_to_closed) / 24 AS median_wait_days
    FROM scoped($priorities, $months, $groups)
    GROUP BY ALL
)
SELECT CAST(d.day AS DATE) AS day, coalesce(c.incidents, 0) AS incidents, c.median_wait_days
FROM generate_series(DATE '2016-03-01', DATE '2016-04-30', INTERVAL 1 DAY) AS d(day)
LEFT JOIN closed c ON c.day = CAST(d.day AS DATE)
ORDER BY 1;
