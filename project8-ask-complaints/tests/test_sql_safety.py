import pytest

from proof import data


@pytest.mark.parametrize("sql", [
    "DROP TABLE complaints",
    "DELETE FROM complaints",
    "UPDATE complaints SET bank = 'x'",
    "SELECT 1; DROP TABLE complaints",
    "COPY complaints TO 'out.csv'",
    "ATTACH 'other.db'",
    "SET threads = 1",
    "PRAGMA version",
    "INSTALL httpfs",
])
def test_only_one_select_is_allowed(engine, sql):
    with pytest.raises(data.UnsafeSQL):
        data.run_sql(engine.con, sql)
    assert data.run_sql(engine.con, "SELECT count(*) FROM complaints").iat[0, 0] == 46230


@pytest.mark.parametrize("sql", [
    "SELECT * FROM read_csv('/etc/passwd')",
    "SELECT * FROM read_text('/etc/passwd')",
    "SELECT * FROM '/etc/passwd'",
    "SELECT * FROM read_parquet('https://example.com/x.parquet')",
    "SELECT getenv('LLM_API_KEY')",
])
def test_files_internet_and_key_are_out_of_reach(engine, sql):
    with pytest.raises(data.SQLFailed):
        data.run_sql(engine.con, sql)


def test_slow_query_is_stopped(engine, monkeypatch):
    monkeypatch.setattr(data, "MAX_SECONDS", 0.5)
    with pytest.raises(data.SQLFailed, match="longer"):
        data.run_sql(engine.con, "SELECT count(*) FROM range(100000000000)")


def test_long_results_are_cut(engine):
    assert len(data.run_sql(engine.con, "SELECT * FROM complaints -- all of them")) == data.MAX_ROWS


def test_names_that_are_not_in_the_data_are_found(engine):
    sql = "SELECT 1 FROM complaints WHERE bank = 'Goldman' OR bank IN ('Chase', 'Foo') OR state <> 'CA'"
    assert data.unknown_values(sql, engine.known) == ["bank = 'Goldman'", "bank = 'Foo'"]
    assert not data.unknown_values(
        "SELECT 1 FROM complaints WHERE sub_issue = 'Can''t close your account'", engine.known)
