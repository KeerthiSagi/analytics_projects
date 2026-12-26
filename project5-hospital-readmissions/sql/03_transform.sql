-- Staging to core. "N/A", "Not Available" and "Too Few to Report" become NULL,
-- and the last one also sets a flag, because a hidden count is not a missing one.
INSERT INTO core.dim_hospital
SELECT h.facility_id,
       COALESCE(i.facility_name, h.facility_name),
       i.city,
       h.state,
       COALESCE(i.hospital_ownership, 'Unknown'),
       CASE
           WHEN i.hospital_ownership LIKE 'Voluntary non-profit%' THEN 'Non-profit'
           WHEN i.hospital_ownership IN ('Proprietary', 'Physician') THEN 'For-profit'
           WHEN i.hospital_ownership LIKE 'Government%'
             OR i.hospital_ownership IN ('Tribal', 'Department of Defense',
                                         'Veterans Health Administration') THEN 'Government'
           ELSE 'Unknown'
       END,
       CASE i.emergency_services WHEN 'Yes' THEN true WHEN 'No' THEN false END,
       NULLIF(i.overall_rating, 'Not Available')::smallint,
       i.facility_id IS NOT NULL
FROM (SELECT DISTINCT facility_id, facility_name, state FROM staging.hrrp) h
LEFT JOIN staging.hospital_info i USING (facility_id);

INSERT INTO core.fact_readmission
SELECT s.facility_id,
       c.condition_id,
       to_date(s.start_date, 'MM/DD/YYYY'),
       to_date(s.end_date, 'MM/DD/YYYY'),
       NULLIF(s.number_of_discharges, 'N/A')::integer,
       CASE WHEN s.number_of_readmissions NOT IN ('N/A', 'Too Few to Report')
            THEN s.number_of_readmissions::integer END,
       s.number_of_readmissions = 'Too Few to Report',
       NULLIF(s.predicted_readmission_rate, 'N/A')::numeric,
       NULLIF(s.expected_readmission_rate, 'N/A')::numeric,
       NULLIF(s.excess_readmission_ratio, 'N/A')::numeric,
       NULLIF(s.footnote, '')::smallint
FROM staging.hrrp s
JOIN core.dim_condition c ON c.measure_code = s.measure_name;

ANALYZE;
