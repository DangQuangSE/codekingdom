import subprocess

import pytest

@pytest.fixture(scope="session")
def docker_ready():
    try:
        found = subprocess.run(["docker", "info"], capture_output=True, check=False)
    except FileNotFoundError:
        pytest.skip("Máy chưa cài Docker")
    if found.returncode != 0:
        pytest.skip("Docker chưa chạy")
