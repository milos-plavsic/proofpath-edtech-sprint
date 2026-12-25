"""Run an in-process HTTP smoke path against the application test client."""
from tempfile import TemporaryDirectory
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient
from app.main import create_app


with TemporaryDirectory(prefix="proofpath-smoke-") as tmpdir:
    app = create_app(db_path=Path(tmpdir) / "smoke.sqlite3")
    with TestClient(app) as client:
        health = client.get("/api/health")
        assert health.status_code == 200, health.text
        learner = client.get("/api/learners/demo-alex")
        assert learner.status_code == 200, learner.text
        assessment = client.post(
            "/api/learners/demo-alex/assessments", json={"kind": "diagnostic"}
        )
        assert assessment.status_code == 201, assessment.text
        assert len(assessment.json()["items"]) == 8
        assert all("answer" not in item for item in assessment.json()["items"])
        print("ProofPath HTTP smoke test passed.")
