import time
from types import TracebackType
from typing import Self
from uuid import uuid4

from generator.sandbox.constants import (
    COLUMN_SEPARATOR,
    CONTAINER_NAME,
    CONTAINER_SUFFIX_LENGTH,
    DATABASE_FLAGS,
    DATABASE_POLL_SECONDS,
    DATABASE_READY_SECONDS,
    DATABASE_ROLE,
    NULL_TEXT,
    PLANNER_SETTINGS,
    POSTGRES_IMAGE,
    SESSION_LIMIT_SECONDS,
    TIME_LIMIT_SECONDS,
    UNPRIVILEGED_USER,
)
from generator.sandbox.docker import RunResult, docker, limited_shell, to_result
from generator.sandbox.enums import RunStatus
from generator.sandbox.sql_order import (
    has_row_limit,
    is_ordered,
    is_single_statement,
    with_tie_breaks,
)


class SqlSandbox:
    def __init__(self) -> None:
        self.container = CONTAINER_NAME.format(suffix=uuid4().hex[:CONTAINER_SUFFIX_LENGTH])

    def __enter__(self) -> Self:
        docker(
            "run", "--detach", "--rm", f"--name={self.container}", *DATABASE_FLAGS, POSTGRES_IMAGE
        )
        try:
            self._wait_until_ready()
        except BaseException:
            self._remove()
            raise
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        self._remove()

    def run(self, code: str) -> RunResult:
        if not is_single_statement(code):
            return RunResult(RunStatus.FAILED)
        first = self._run_once(code, PLANNER_SETTINGS[0])
        if first.status is not RunStatus.OK:
            return first
        if is_ordered(code):
            again = [self._run_once(query, "") for query in with_tie_breaks(code)]
            if any(result != first for result in again):
                return RunResult(RunStatus.UNORDERED)
        elif "\n" in first.output or has_row_limit(code):
            return RunResult(RunStatus.UNORDERED)
        second = self._run_once(code, PLANNER_SETTINGS[1])
        return first if first == second else RunResult(RunStatus.UNSTABLE)

    def _run_once(self, query: str, planner_settings: str) -> RunResult:
        options = f"-c statement_timeout={TIME_LIMIT_SECONDS}s {planner_settings}".strip()
        # Code trong DO có thể bắt lỗi hết giờ rồi chạy tiếp, nên cần thêm giới hạn bên ngoài.
        command = limited_shell(f'timeout -s KILL {SESSION_LIMIT_SECONDS} psql "$@"')
        return to_result(
            docker(
                "exec",
                f"--user={UNPRIVILEGED_USER}",
                f"--env=PGOPTIONS={options}",
                self.container,
                *command,
                "psql",
                f"--username={DATABASE_ROLE}",
                "--dbname=postgres",
                "--no-psqlrc",
                "--no-align",
                "--tuples-only",
                f"--field-separator={COLUMN_SEPARATOR}",
                f"--pset=null={NULL_TEXT}",
                # Khoảng trắng đầu dòng khiến psql không hiểu `\!` là lệnh của nó.
                f"--command= {query}",
            )
        )

    def _wait_until_ready(self) -> None:
        deadline = time.monotonic() + DATABASE_READY_SECONDS
        while time.monotonic() < deadline:
            # Image khởi động database hai lần. Chỉ lần sau mới nghe TCP, nên phải chờ qua TCP.
            ready = docker(
                "exec",
                self.container,
                "psql",
                "--host=127.0.0.1",
                "--username=postgres",
                f"--command=CREATE ROLE {DATABASE_ROLE} LOGIN",
            )
            if ready.returncode == 0:
                return
            time.sleep(DATABASE_POLL_SECONDS)
        raise TimeoutError(self.container)

    def _remove(self) -> None:
        docker("rm", "--force", self.container)
