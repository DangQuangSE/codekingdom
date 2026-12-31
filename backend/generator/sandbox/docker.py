import subprocess
from dataclasses import dataclass

from generator.sandbox.constants import (
    EXIT_DOCKER_ERROR,
    EXIT_KILLED,
    EXIT_OUTPUT_CUT,
    HOST_TIME_LIMIT_SECONDS,
    MAX_OUTPUT_BYTES,
)
from generator.sandbox.enums import RunStatus


@dataclass(frozen=True)
class RunResult:
    status: RunStatus
    output: str = ""


def docker(*arguments: str, stdin: str = "") -> subprocess.CompletedProcess[bytes]:
    process = subprocess.run(
        ["docker", *arguments],
        input=stdin.encode(),
        capture_output=True,
        timeout=HOST_TIME_LIMIT_SECONDS,
        check=False,
    )
    # Lỗi của Docker không phải lỗi của đoạn code, nên không được tính là câu hỏi hỏng.
    if process.returncode == EXIT_DOCKER_ERROR:
        raise RuntimeError(process.stderr.decode())
    return process


def limited_shell(command: str) -> tuple[str, ...]:
    # Cắt output ngay trong container để không chiếm RAM của máy đang chạy.
    return (
        "bash",
        "-o",
        "pipefail",
        "-c",
        f"{command} 2>/dev/null | head -c {MAX_OUTPUT_BYTES}",
    )


def to_result(process: subprocess.CompletedProcess[bytes]) -> RunResult:
    if process.returncode == EXIT_KILLED:
        return RunResult(RunStatus.KILLED)
    if process.returncode == EXIT_OUTPUT_CUT or len(process.stdout) >= MAX_OUTPUT_BYTES:
        return RunResult(RunStatus.TOO_LONG)
    if process.returncode != 0:
        return RunResult(RunStatus.FAILED)
    return RunResult(RunStatus.OK, process.stdout.decode().rstrip("\n"))
