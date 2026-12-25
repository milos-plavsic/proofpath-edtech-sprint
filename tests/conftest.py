import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app(db_path=tmp_path / "test-proofpath.sqlite3")
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def curriculum():
    from app.main import _load_curriculum
    return _load_curriculum()
