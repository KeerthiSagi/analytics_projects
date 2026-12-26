-- Checks find_spikes() on made-up numbers with known answers.
-- Everything happens inside a transaction that is undone at the end,
-- so your saved complaints and alerts are not touched.
\set ON_ERROR_STOP on
BEGIN;
DELETE FROM triage; DELETE FROM alerts; DELETE FROM complaints;

-- With a run date of 2030-03-26 the week checked is March 5 to 11,
-- and the 8 weeks before it are January 8 to March 4.
CREATE FUNCTION pg_temp.add(bank text, n integer, first_day date, last_day date) RETURNS void
LANGUAGE sql AS $$
    INSERT INTO complaints (complaint_id, date_received, product, issue, company)
    SELECT coalesce((SELECT max(complaint_id) FROM complaints), 0) + i,
           first_day + (i % (last_day - first_day + 1)), 'Credit card', 'Fees', bank
    FROM generate_series(1, n) i
$$;
SELECT pg_temp.add('Clear spike', 80, '2030-01-08', '2030-03-04'),   -- usual week 10
       pg_temp.add('Clear spike', 30, '2030-03-05', '2030-03-11'),
       pg_temp.add('Steady', 160, '2030-01-08', '2030-03-04'),       -- usual week 20
       pg_temp.add('Steady', 24, '2030-03-05', '2030-03-11'),
       pg_temp.add('Too few', 14, '2030-03-05', '2030-03-11'),       -- below 15
       pg_temp.add('Brand new', 15, '2030-03-05', '2030-03-11'),     -- no history at all
       pg_temp.add('Big but under double', 800, '2030-01-08', '2030-03-04'),
       pg_temp.add('Big but under double', 190, '2030-03-05', '2030-03-11'),
       pg_temp.add('Too recent', 50, '2030-03-12', '2030-03-26') \g /dev/null

DO $$
DECLARE found text;
BEGIN
    SELECT string_agg(company, ', ' ORDER BY company) INTO found FROM find_spikes('2030-03-26');
    ASSERT found = 'Brand new, Clear spike', 'Unexpected spikes: ' || coalesce(found, 'none');

    ASSERT (SELECT (this_week, usual_week, score, week_start, week_end)
                 = (30, 10.0, 6.3, '2030-03-05'::date, '2030-03-11'::date)
            FROM find_spikes('2030-03-26') WHERE company = 'Clear spike'),
           'Clear spike has the wrong numbers';

    ASSERT (SELECT count(*) FROM find_spikes('2030-01-01')) = 0, 'No data should give no spikes';
END $$;
ROLLBACK;
\echo 'All spike checks passed.'
