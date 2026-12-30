import subprocess

import pytest
from generator.sandbox.sql import SqlSandbox

pytestmark = pytest.mark.docker

PAIRS = "WITH t(name, score) AS (VALUES ('a', 1), ('b', 1), ('c', 2)) SELECT name FROM t"
IGNORES_TIMEOUT = """DO $$ BEGIN
  PERFORM pg_sleep(60);
EXCEPTION WHEN query_canceled THEN
  PERFORM pg_sleep(60);
END $$"""


@pytest.mark.parametrize(
    ("query", "status", "output"),
    [
        (f"{PAIRS} ORDER BY score DESC, name;", "ok", "c\na\nb"),
        ("SELECT 1, NULL", "ok", "1 | NULL"),
        (f"{PAIRS} ORDER BY score", "unordered", ""),
        (f"{PAIRS} ORDER BY score LIMIT 1", "unordered", ""),
        (f"{PAIRS} ORDER BY score DESC LIMIT 1", "ok", "c"),
        (f"{PAIRS} LIMIT 1", "unordered", ""),
        (PAIRS, "unordered", ""),
        ("SELECT nope", "failed", ""),
        ("SELECT 1; SELECT 2", "failed", ""),
        ("SELECT pg_sleep(5)", "failed", ""),
        (IGNORES_TIMEOUT, "killed", ""),
        ("CREATE TABLE stolen (x int)", "failed", ""),
        ("COPY (SELECT 1) TO PROGRAM 'id'", "failed", ""),
        (r"\! id", "failed", ""),
        ("SELECT repeat('x', 20000)", "too_long", ""),
        ("SELECT random()", "unstable", ""),
        ("SELECT rolsuper FROM pg_roles WHERE rolname = current_user", "ok", "f"),
    ],
)
def test_sql_sandbox(database, query, status, output):
    result = database.run(query)
    assert (result.status, result.output) == (status, output)


def test_the_container_is_removed_afterwards(docker_ready):
    with SqlSandbox() as sandbox:
        name = sandbox.container
    listed = subprocess.run(
        ["docker", "ps", "--all", "--quiet", f"--filter=name={name}"], capture_output=True
    )
    assert listed.stdout == b""
