from generator.sandbox.constants import (
    HASH_SEEDS,
    PYTHON_FLAGS,
    PYTHON_IMAGE,
    TIME_LIMIT_SECONDS,
)
from generator.sandbox.docker import RunResult, docker, limited_shell, to_result
from generator.sandbox.enums import RunStatus


class PythonSandbox:
    def run(self, code: str) -> RunResult:
        first, second = (self._run_once(code, seed) for seed in HASH_SEEDS)
        return first if first == second else RunResult(RunStatus.UNSTABLE)

    def _run_once(self, code: str, hash_seed: str) -> RunResult:
        # Không dùng `python -I` vì nó bỏ qua PYTHONHASHSEED.
        command = limited_shell(f"timeout --signal=KILL {TIME_LIMIT_SECONDS} python -s -P -")
        return to_result(
            docker(
                "run",
                "--rm",
                "--interactive",
                *PYTHON_FLAGS,
                f"--env=PYTHONHASHSEED={hash_seed}",
                PYTHON_IMAGE,
                *command,
                stdin=code,
            )
        )
