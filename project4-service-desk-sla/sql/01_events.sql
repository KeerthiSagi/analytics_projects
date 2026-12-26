-- One row per logged event, typed and cleaned.
-- The source writes unknown values as '?', and one state as '-100'.
CREATE OR REPLACE TABLE events AS
WITH raw AS (
    SELECT *, row_number() OVER () AS event_id
    FROM read_csv($source, header = true, all_varchar = true)
)
SELECT
    event_id,
    number AS incident_id,
    CASE incident_state WHEN '-100' THEN 'Unknown' ELSE incident_state END AS state,
    CAST(reassignment_count AS INTEGER) AS reassignments,
    CAST(reopen_count AS INTEGER)       AS reopens,
    CAST(sys_mod_count AS INTEGER)      AS update_no,
    CAST(made_sla AS BOOLEAN)           AS made_sla,
    strptime(opened_at, '%d/%m/%Y %H:%M')                AS opened_at,
    strptime(sys_updated_at, '%d/%m/%Y %H:%M')           AS updated_at,
    strptime(NULLIF(resolved_at, '?'), '%d/%m/%Y %H:%M') AS resolved_at,
    strptime(NULLIF(closed_at, '?'), '%d/%m/%Y %H:%M')   AS closed_at,
    contact_type,
    NULLIF(category, '?')         AS category,
    NULLIF(impact, '?')           AS impact,
    NULLIF(urgency, '?')          AS urgency,
    NULLIF(priority, '?')         AS priority,
    NULLIF(assignment_group, '?') AS assignment_group
FROM raw;
