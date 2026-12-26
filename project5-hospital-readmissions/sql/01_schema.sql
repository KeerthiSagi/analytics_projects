-- RETURN: schema. Three layers: staging (text, as published), core (typed star
-- schema) and mart (views the dashboard reads). Safe to re-run: it rebuilds all.
DROP SCHEMA IF EXISTS mart CASCADE;
DROP SCHEMA IF EXISTS core CASCADE;
DROP SCHEMA IF EXISTS staging CASCADE;
CREATE SCHEMA staging;
CREATE SCHEMA core;
CREATE SCHEMA mart;

-- Everything is text here, so a surprise in the source file fails in the
-- transform step, where it can be explained, and not in the load.
CREATE TABLE staging.hrrp (
    facility_name text, facility_id text, state text, measure_name text,
    number_of_discharges text, footnote text, excess_readmission_ratio text,
    predicted_readmission_rate text, expected_readmission_rate text,
    number_of_readmissions text, start_date text, end_date text
);
CREATE TABLE staging.hospital_info (
    facility_id text, facility_name text, city text, state text,
    hospital_type text, hospital_ownership text, emergency_services text,
    overall_rating text
);

CREATE TABLE core.dim_state (
    state_code char(2) PRIMARY KEY,
    state_name text NOT NULL UNIQUE,
    region     text NOT NULL CHECK (region IN ('Northeast', 'Midwest', 'South', 'West'))
);

CREATE TABLE core.dim_condition (
    condition_id   smallint PRIMARY KEY,
    measure_code   text NOT NULL UNIQUE,
    condition_name text NOT NULL,
    care_type      text NOT NULL CHECK (care_type IN ('Medical', 'Surgical'))
);

CREATE TABLE core.dim_hospital (
    facility_id     char(6) PRIMARY KEY,   -- CMS certification number; keeps leading zeros
    hospital_name   text NOT NULL,
    city            text,
    state_code      char(2) NOT NULL REFERENCES core.dim_state,
    ownership       text NOT NULL,         -- as published
    ownership_group text NOT NULL
        CHECK (ownership_group IN ('Non-profit', 'For-profit', 'Government', 'Unknown')),
    has_emergency   boolean,
    star_rating     smallint CHECK (star_rating BETWEEN 1 AND 5),
    in_directory    boolean NOT NULL       -- false: scored by the program, absent from the current directory
);

CREATE TABLE core.fact_readmission (
    facility_id     char(6)  NOT NULL REFERENCES core.dim_hospital,
    condition_id    smallint NOT NULL REFERENCES core.dim_condition,
    period_start    date NOT NULL,
    period_end      date NOT NULL,
    discharges      integer CHECK (discharges >= 0),
    readmissions    integer CHECK (readmissions >= 0),
    count_suppressed boolean NOT NULL,     -- "Too Few to Report": 10 or fewer readmissions
    predicted_rate  numeric(7,4) CHECK (predicted_rate BETWEEN 0 AND 100),
    expected_rate   numeric(7,4) CHECK (expected_rate BETWEEN 0 AND 100),
    excess_ratio    numeric(6,4) CHECK (excess_ratio > 0),
    footnote        smallint,
    PRIMARY KEY (facility_id, condition_id),
    CHECK (period_end > period_start),
    CHECK (readmissions IS NULL OR readmissions <= discharges),
    CHECK ((excess_ratio IS NULL) = (predicted_rate IS NULL)),
    CHECK ((excess_ratio IS NULL) = (expected_rate IS NULL))
);
CREATE INDEX ON core.fact_readmission (condition_id, excess_ratio);
CREATE INDEX ON core.dim_hospital (state_code);
