import re

PYTHON_IMAGE = "python:3.13-slim"
POSTGRES_IMAGE = "postgres:17-alpine"

TIME_LIMIT_SECONDS = 2
SESSION_LIMIT_SECONDS = 5
# Tính cả thời gian Docker khởi động container.
HOST_TIME_LIMIT_SECONDS = 30
MAX_OUTPUT_BYTES = 10_000

UNPRIVILEGED_USER = "65534"
PYTHON_FLAGS = (
    "--network=none",
    "--read-only",
    f"--user={UNPRIVILEGED_USER}",
    "--cap-drop=ALL",
    "--security-opt=no-new-privileges",
    "--memory=128m",
    "--memory-swap=128m",
    "--cpus=1",
    "--pids-limit=64",
)
DATABASE_FLAGS = (
    "--network=none",
    "--security-opt=no-new-privileges",
    "--memory=256m",
    "--memory-swap=256m",
    "--cpus=1",
    "--pids-limit=128",
    "--env=POSTGRES_HOST_AUTH_METHOD=trust",
)

EXIT_DOCKER_ERROR = 125
EXIT_KILLED = 137
EXIT_OUTPUT_CUT = 141

HASH_SEEDS = ("1", "2")
PLANNER_SETTINGS = (
    "",
    "-c enable_hashagg=off -c enable_hashjoin=off -c enable_seqscan=off",
)

CONTAINER_NAME = "codekingdom-sandbox-{suffix}"
CONTAINER_SUFFIX_LENGTH = 12
DATABASE_ROLE = "player"
DATABASE_READY_SECONDS = 30
DATABASE_POLL_SECONDS = 0.3
COLUMN_SEPARATOR = " | "
NULL_TEXT = "NULL"

SQL_HIDDEN_TEXT = re.compile(
    r"""'(?:[^']|'')*' | "[^"]*" | --[^\n]* | /\*.*?\*/ | \$(\w*)\$.*?\$\1\$""",
    re.DOTALL | re.VERBOSE,
)
SQL_ORDER_BY = re.compile(r"\bORDER\s+BY\b", re.IGNORECASE)
SQL_ROW_LIMIT = re.compile(r"\b(?:LIMIT|OFFSET|FETCH)\b", re.IGNORECASE)
SQL_TIE_BREAKS = (", row_number() OVER () ASC ", ", row_number() OVER () DESC ")
