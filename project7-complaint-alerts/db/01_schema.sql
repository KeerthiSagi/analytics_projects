-- Tables for the complaint alert workflow.
-- Postgres runs this file once, the first time the database starts.

CREATE TABLE complaints (
    complaint_id     bigint PRIMARY KEY,
    date_received    date NOT NULL,
    product          text NOT NULL,
    sub_product      text,
    issue            text NOT NULL,
    sub_issue        text,
    company          text NOT NULL,
    state            text,
    company_response text,
    timely           text,
    narrative        text,                 -- only in the archive: see README
    loaded_at        timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX complaints_group_idx ON complaints (company, issue, date_received);
CREATE INDEX complaints_date_idx  ON complaints (date_received);

-- Real complaints saved before the CFPB stopped publishing the text people wrote.
-- Replay mode reads from here instead of the live website.
CREATE TABLE archive (
    complaint_id     bigint PRIMARY KEY,
    date_received    date NOT NULL,
    product          text NOT NULL,
    sub_product      text,
    issue            text NOT NULL,
    sub_issue        text,
    company          text NOT NULL,
    state            text,
    company_response text,
    timely           text,
    narrative        text
);

-- One row per complaint the AI has read.
CREATE TABLE triage (
    complaint_id bigint PRIMARY KEY REFERENCES complaints,
    theme        text NOT NULL,
    urgency      text NOT NULL CHECK (urgency IN ('high', 'medium', 'low')),
    summary      text NOT NULL,
    model        text NOT NULL,
    triaged_at   timestamptz NOT NULL DEFAULT now()
);

-- One row per spike. sent_at stays empty until the email has gone out,
-- so a failed email is tried again on the next run.
CREATE TABLE alerts (
    alert_id     bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    company      text NOT NULL,
    issue        text NOT NULL,
    week_start   date NOT NULL,
    week_end     date NOT NULL,
    this_week    integer NOT NULL,
    usual_week   numeric(8,1) NOT NULL,
    score        numeric(8,1) NOT NULL,
    created_at   timestamptz NOT NULL DEFAULT now(),
    sent_at      timestamptz,
    UNIQUE (company, issue, week_end)
);
