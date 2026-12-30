import subprocess

import pytest
from generator.sandbox.sql import SqlSandbox


@pytest.fixture(scope="session")
def docker_ready():
    try:
        found = subprocess.run(["docker", "info"], capture_output=True, check=False)
    except FileNotFoundError:
        pytest.skip("Máy chưa cài Docker")
    if found.returncode != 0:
        pytest.skip("Docker chưa chạy")


@pytest.fixture(scope="session")
def database(docker_ready):
    with SqlSandbox() as sandbox:
        yield sandbox
