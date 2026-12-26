-- Where would a quality team start? The three largest hospital-condition gaps
-- in each state, for states with enough hospitals to compare.
SELECT state_code, place, hospital_name, condition_name,
       discharges, predicted_rate, expected_rate, excess_ratio, excess_readmissions
FROM (
    SELECT hc.*,
           row_number() OVER (PARTITION BY state_code
                              ORDER BY excess_readmissions DESC, facility_id) AS place
    FROM mart.hospital_condition hc
    JOIN mart.state_summary s USING (state_code)
    WHERE hc.excess_readmissions > 0 AND s.enough_hospitals
) ranked
WHERE place <= 3
ORDER BY state_code, place;
