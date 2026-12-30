from concurrent.futures import ThreadPoolExecutor

import pytest
from generator.sandbox.python import PythonSandbox

pytestmark = pytest.mark.docker

COUNT_FORKS = """
import os, time
count = 0
try:
    while count < 200:
        if os.fork() == 0:
            time.sleep(1)
            os._exit(0)
        count += 1
except OSError:
    pass
print(count < 64)
"""

CASES = {
    "prints": ('print("chào")\nprint(1 / 2)', "ok", "chào\n0.5"),
    "raises": ("1 / 0", "failed", ""),
    "loops forever": ("while True: pass", "killed", ""),
    "prints forever": ("while True: print('x' * 1000)", "too_long", ""),
    "eats memory": ("x = 'a' * (10 ** 9)\nprint(len(x))", "killed", ""),
    "opens a connection": (
        "import socket\nsocket.create_connection(('1.1.1.1', 53), timeout=1)",
        "failed",
        "",
    ),
    "writes a file": ("open('/tmp/x', 'w')", "failed", ""),
    "is not root": ("import os\nprint(os.getuid())", "ok", "65534"),
    "forks many times": (COUNT_FORKS, "ok", "True"),
    "depends on the hash seed": ("print(list({'a', 'b', 'c', 'd', 'e'}))", "unstable", ""),
}


@pytest.fixture(scope="module")
def results(docker_ready):
    with ThreadPoolExecutor(4) as pool:
        runs = pool.map(PythonSandbox().run, [code for code, _, _ in CASES.values()])
        return dict(zip(CASES, runs, strict=True))


@pytest.mark.parametrize("name", CASES)
def test_python_sandbox(results, name):
    _, status, output = CASES[name]
    assert (results[name].status, results[name].output) == (status, output)
