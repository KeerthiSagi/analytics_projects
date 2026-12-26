-- Facts about the data that the analysis relies on.
SELECT 'Events in the log' AS check_name, count(*) AS value FROM events
UNION ALL SELECT 'Incidents in the log', count(DISTINCT incident_id) FROM events
UNION ALL SELECT 'Incidents analysed (opened 29 Feb to 31 May 2016)', count(*) FROM incidents
UNION ALL SELECT 'Incidents left out (opened later)',
    (SELECT count(DISTINCT incident_id) FROM events) - (SELECT count(*) FROM incidents)
UNION ALL SELECT 'Analysed incidents with no resolved time', count(*) FROM incidents WHERE resolved_at IS NULL
UNION ALL SELECT 'Analysed incidents with no support group', count(*) FROM incidents WHERE assignment_group = 'Not recorded'
UNION ALL SELECT 'Resolved before opened', count(*) FROM incidents WHERE resolved_at < opened_at
UNION ALL SELECT 'Closed before resolved', count(*) FROM incidents WHERE closed_at < resolved_at
UNION ALL SELECT 'Events flagged as missed before the ticket was closed',
    count(*) FROM events WHERE NOT made_sla AND state <> 'Closed';
