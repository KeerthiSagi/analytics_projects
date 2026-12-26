-- Time each incident spent in each state: LEAD() finds when the next event
-- happened, and the gap belongs to the state the incident was in.
CREATE OR REPLACE TABLE state_time AS
WITH steps AS (
    SELECT
        incident_id,
        state,
        updated_at,
        lead(updated_at) OVER (
            PARTITION BY incident_id
            ORDER BY updated_at, update_no, event_id
        ) AS next_at
    FROM events
)
SELECT
    s.incident_id,
    s.state,
    sum(date_diff('minute', s.updated_at, s.next_at)) / 60.0 AS hours
FROM steps s
JOIN incidents USING (incident_id)
WHERE s.next_at IS NOT NULL
GROUP BY ALL;
