-- Is a high ratio a hospital-wide problem or specific to one condition?
-- Near 1: the same hospitals struggle everywhere. Near 0: unrelated.
SELECT condition_a, condition_b, hospitals_with_both, correlation
FROM mart.condition_correlation
ORDER BY correlation DESC;
