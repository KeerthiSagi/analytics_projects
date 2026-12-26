-- Which bank and issue pairs had far more complaints than usual?
--
-- The CFPB publishes a complaint once the company replies, or after 15 days.
-- The newest two weeks are therefore incomplete and always look quiet, so the
-- week being checked ends 15 days before the run date.
--
-- "Usual" is the average of the 8 weeks before that week. Weeks with no
-- complaints count as zero. A pair is a spike when all three are true:
--   * at least min_count complaints in the week
--   * at least min_ratio times the usual week
--   * score of at least min_score, where
--     score = (this week - usual) / sqrt(usual), with usual at least 1.
--     Counts vary by about their square root, so this asks how surprising
--     the jump is and stops small, noisy groups from raising alerts.
CREATE FUNCTION find_spikes(
    as_of     date,
    min_count integer DEFAULT 15,
    min_ratio numeric DEFAULT 2,
    min_score numeric DEFAULT 4
)
RETURNS TABLE (
    company text, issue text, week_start date, week_end date,
    this_week integer, usual_week numeric, score numeric
)
LANGUAGE sql STABLE AS $$
    WITH bounds AS (
        SELECT as_of - 15 AS last_day,          -- last day of the week checked
               as_of - 15 - 6 AS first_day,
               as_of - 15 - 6 - 56 AS base_day  -- 8 weeks before it
    ),
    counts AS (
        SELECT c.company, c.issue,
               count(*) FILTER (WHERE c.date_received >= b.first_day) AS this_week,
               count(*) FILTER (WHERE c.date_received <  b.first_day) / 8.0 AS usual_week
        FROM complaints c CROSS JOIN bounds b
        WHERE c.date_received BETWEEN b.base_day AND b.last_day
        GROUP BY c.company, c.issue
    ),
    scored AS (
        SELECT *, (this_week - usual_week) / sqrt(greatest(usual_week, 1)) AS score
        FROM counts
    )
    SELECT s.company, s.issue, b.first_day, b.last_day,
           s.this_week::integer, round(s.usual_week, 1), round(s.score, 1)
    FROM scored s CROSS JOIN bounds b
    WHERE s.this_week >= min_count
      AND s.this_week >= min_ratio * s.usual_week
      AND s.score >= min_score
    ORDER BY s.score DESC, s.company, s.issue
$$;
