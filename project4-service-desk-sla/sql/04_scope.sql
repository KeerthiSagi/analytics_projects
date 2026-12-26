-- The dashboard filters. Every analysis query reads from scoped(), so they
-- all apply the same filters in the same way. An empty list means "all".
CREATE OR REPLACE MACRO scoped(priorities, months, groups) AS TABLE
    SELECT *
    FROM incidents
    WHERE (len(priorities) = 0 OR list_contains(priorities, priority))
      AND (len(months) = 0 OR list_contains(months, strftime(opened_at, '%Y-%m')))
      AND (len(groups) = 0 OR list_contains(groups, assignment_group));
