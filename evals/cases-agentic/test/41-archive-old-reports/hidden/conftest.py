import pytest
from hidden_support import Studio


@pytest.fixture
def studio(tmp_path):
    return Studio(tmp_path / "studio")
