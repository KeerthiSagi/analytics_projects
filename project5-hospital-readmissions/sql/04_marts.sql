-- Views the dashboard and the analysis queries read. One definition of each
-- metric lives here, so the app and the SQL cannot disagree.

-- One row per hospital and condition that has a score.
CREATE VIEW mart.hospital_condition AS
SELECT f.facility_id, h.hospital_name, h.city, h.state_code, s.state_name, s.region,
       h.ownership_group, h.star_rating,
       c.condition_id, c.condition_name, c.care_type,
       f.discharges, f.readmissions, f.count_suppressed,
       f.predicted_rate, f.expected_rate, f.excess_ratio,
       -- Readmissions above (+) or below (-) what CMS expects for the same patients.
       -- NULL where CMS hides the discharge count.
       round(f.discharges * (f.predicted_rate - f.expected_rate) / 100, 2) AS excess_readmissions,
       round((percent_rank() OVER (PARTITION BY f.condition_id
                                   ORDER BY f.excess_ratio) * 100)::numeric, 1) AS worse_than_pct
FROM core.fact_readmission f
JOIN core.dim_hospital  h USING (facility_id)
JOIN core.dim_state     s USING (state_code)
JOIN core.dim_condition c USING (condition_id)
WHERE f.excess_ratio IS NOT NULL;

-- One row per hospital. avg_ratio is the plain mean of its condition ratios.
-- is_comparable (3+ scored conditions) guards group averages against hospitals
-- judged on one or two conditions.
CREATE VIEW mart.hospital_summary AS
WITH per_hospital AS (
    SELECT facility_id,
           count(*)                                   AS conditions_scored,
           count(*) FILTER (WHERE excess_ratio > 1)   AS conditions_above_expected,
           avg(excess_ratio)                          AS avg_ratio,
           sum(discharges)                            AS reported_discharges,
           sum(excess_readmissions)                   AS net_excess_readmissions
    FROM mart.hospital_condition
    GROUP BY facility_id
), flagged AS (
    SELECT *, conditions_scored >= 3 AS is_comparable FROM per_hospital
)
SELECT h.facility_id, h.hospital_name, h.city, h.state_code, s.state_name, s.region,
       h.ownership_group, h.star_rating,
       p.conditions_scored, p.conditions_above_expected, p.is_comparable,
       round(p.avg_ratio, 6) AS avg_ratio,
       p.reported_discharges,
       round(p.net_excess_readmissions, 1) AS net_excess_readmissions,
       -- How the hospital compares with others in its own state.
       CASE WHEN p.is_comparable THEN
           round(p.avg_ratio - avg(p.avg_ratio) FILTER (WHERE p.is_comparable)
                               OVER (PARTITION BY h.state_code), 6) END AS ratio_vs_state,
       CASE WHEN p.is_comparable THEN
           rank() OVER (PARTITION BY p.is_comparable ORDER BY p.avg_ratio DESC) END AS national_rank
FROM flagged p
JOIN core.dim_hospital h USING (facility_id)
JOIN core.dim_state    s USING (state_code);

CREATE VIEW mart.condition_summary AS
SELECT condition_id, condition_name, care_type,
       count(*)                                                        AS hospitals_scored,
       round(avg(predicted_rate), 2)                                   AS avg_predicted_rate,
       round(100.0 * count(*) FILTER (WHERE excess_ratio > 1) / count(*), 1) AS pct_above_expected,
       round(percentile_cont(0.10) WITHIN GROUP (ORDER BY excess_ratio)::numeric, 4) AS ratio_p10,
       round(percentile_cont(0.50) WITHIN GROUP (ORDER BY excess_ratio)::numeric, 4) AS ratio_median,
       round(percentile_cont(0.90) WITHIN GROUP (ORDER BY excess_ratio)::numeric, 4) AS ratio_p90,
       sum(discharges)                                                 AS reported_discharges,
       sum(readmissions)                                               AS reported_readmissions,
       sum(excess_readmissions) FILTER (WHERE excess_readmissions > 0) AS readmissions_above_expected,
       round(100.0 * count(*) FILTER (WHERE count_suppressed) / count(*), 1) AS pct_counts_hidden
FROM mart.hospital_condition
GROUP BY condition_id, condition_name, care_type;

-- Mean ratio with a 95% confidence interval for each hospital group. The state
-- adjusted mean removes differences that come only from where hospitals are.
CREATE VIEW mart.group_summary AS
WITH long AS (
    SELECT 'Ownership' AS grouping, ownership_group AS group_name, avg_ratio, ratio_vs_state
    FROM mart.hospital_summary WHERE is_comparable AND ownership_group <> 'Unknown'
    UNION ALL
    SELECT 'Region', region, avg_ratio, ratio_vs_state
    FROM mart.hospital_summary WHERE is_comparable
    UNION ALL
    SELECT 'CMS star rating', star_rating || CASE star_rating WHEN 1 THEN ' star' ELSE ' stars' END,
           avg_ratio, ratio_vs_state
    FROM mart.hospital_summary WHERE is_comparable AND star_rating IS NOT NULL
)
SELECT grouping, group_name,
       count(*)                                                     AS hospitals,
       round(avg(avg_ratio), 6)                                     AS mean_ratio,
       round(avg(avg_ratio) - 1.96 * stddev_samp(avg_ratio) / sqrt(count(*))::numeric, 4) AS ci_low,
       round(avg(avg_ratio) + 1.96 * stddev_samp(avg_ratio) / sqrt(count(*))::numeric, 4) AS ci_high,
       round(100.0 * count(*) FILTER (WHERE avg_ratio > 1) / count(*), 1) AS pct_above_expected,
       round(avg(ratio_vs_state), 6)                                AS mean_ratio_vs_state
FROM long
GROUP BY grouping, group_name;

CREATE VIEW mart.state_summary AS
SELECT state_code, state_name, region,
       count(*)                                                     AS hospitals,
       round(avg(avg_ratio), 4)                                     AS mean_ratio,
       round(100.0 * count(*) FILTER (WHERE avg_ratio > 1) / count(*), 1) AS pct_above_expected,
       round(sum(net_excess_readmissions), 0)                       AS net_excess_readmissions,
       count(*) >= 10                                               AS enough_hospitals,
       CASE WHEN count(*) >= 10 THEN
           rank() OVER (PARTITION BY count(*) >= 10 ORDER BY avg(avg_ratio) DESC) END AS state_rank
FROM mart.hospital_summary
WHERE is_comparable
GROUP BY state_code, state_name, region;

-- Does a hospital that struggles with one condition struggle with the others?
CREATE VIEW mart.condition_correlation AS
SELECT a.condition_name AS condition_a, b.condition_name AS condition_b,
       a.condition_id AS id_a, b.condition_id AS id_b,
       count(*) AS hospitals_with_both,
       round(corr(a.excess_ratio, b.excess_ratio)::numeric, 3) AS correlation
FROM mart.hospital_condition a
JOIN mart.hospital_condition b USING (facility_id)
WHERE a.condition_id < b.condition_id
GROUP BY 1, 2, 3, 4;
