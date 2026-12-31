import pytest
from generator.sandbox.docker import docker


@pytest.mark.docker
def test_a_docker_error_is_not_blamed_on_the_code(docker_ready):
    with pytest.raises(RuntimeError, match="no-such-flag"):
        docker("run", "--no-such-flag")
