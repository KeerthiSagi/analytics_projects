-- When tickets arrive: count per weekday (1 = Monday) and hour opened.
SELECT isodow(opened_at) AS weekday, hour(opened_at) AS hour, count(*) AS incidents
FROM scoped($priorities, $months, $groups)
GROUP BY ALL
ORDER BY weekday, hour;
