-- One row per incident, taken from its last event.
-- Kept to incidents opened 29 Feb to 31 May 2016: later months hold only a
-- handful of tickets each, so they would distort every trend.
CREATE OR REPLACE TABLE incidents AS
WITH ranked AS (
    SELECT *,
           row_number() OVER (
               PARTITION BY incident_id
               ORDER BY updated_at DESC, update_no DESC, event_id DESC
           ) AS from_last
    FROM events
)
SELECT
    incident_id,
    priority,
    impact,
    urgency,
    contact_type,
    coalesce(category, 'Not recorded')         AS category,
    coalesce(assignment_group, 'Not recorded') AS assignment_group,
    reassignments,
    reopens,
    opened_at,
    resolved_at,
    closed_at,
    NOT made_sla                                      AS missed_sla,
    date_diff('minute', opened_at, resolved_at) / 60.0 AS hours_to_resolve,
    date_diff('minute', resolved_at, closed_at) / 60.0 AS hours_resolved_to_closed,
    weekdays_between(opened_at, resolved_at)          AS weekdays_to_resolve,
    weekdays_between(opened_at, closed_at)            AS weekdays_to_close
FROM ranked
WHERE from_last = 1
  AND opened_at >= TIMESTAMP '2016-02-29'
  AND opened_at <  TIMESTAMP '2016-06-01';
