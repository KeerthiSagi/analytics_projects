-- Which conditions produce the most readmissions above what CMS expects?
-- Uses only hospital-condition pairs whose counts CMS publishes.
SELECT condition_name,
       hospitals_scored,
       avg_predicted_rate,
       round(readmissions_above_expected) AS readmissions_above_expected,
       round(100 * readmissions_above_expected
             / sum(readmissions_above_expected) OVER (), 1) AS pct_of_total,
       pct_counts_hidden
FROM mart.condition_summary
ORDER BY readmissions_above_expected DESC;
