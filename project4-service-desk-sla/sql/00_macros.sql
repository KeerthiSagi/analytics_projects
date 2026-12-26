-- Weekdays (Mon to Fri) from the start date up to, not including, the end date.
CREATE OR REPLACE MACRO weekdays_between(a, b) AS
    CASE WHEN a IS NULL OR b IS NULL THEN NULL
         ELSE len(list_filter(
             generate_series(CAST(a AS DATE), CAST(b AS DATE) - 1, INTERVAL 1 DAY),
             lambda d: isodow(d) <= 5))
    END;
