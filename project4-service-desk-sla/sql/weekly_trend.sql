-- Volume, resolution time and miss rate by week opened (weeks start Monday).
SELECT
    CAST(date_trunc('week', opened_at) AS DATE)            AS week,
    count(*)                                               AS incidents,
    avg(CAST(missed_sla AS INTEGER))                       AS miss_rate,
    median(hours_to_resolve)                               AS median_hours,
    -- the last week stops on 31 May, a Tuesday
    date_trunc('week', opened_at) >= DATE '2016-05-30'     AS partial_week
FROM scoped($priorities, $months, $groups)
GROUP BY ALL
ORDER BY week;
