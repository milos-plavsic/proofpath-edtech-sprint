"""Exercise the real HTTP workflow against a separate Uvicorn process."""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parents[1]


def request(base, path, method="GET", payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = Request(base + path, data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=5) as response:
            raw = response.read().decode()
            return response.status, json.loads(raw) if raw else {}
    except HTTPError as exc:
        return exc.code, json.loads(exc.read().decode())


def main():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    with tempfile.TemporaryDirectory(prefix="proofpath-live-") as tmp:
        env = os.environ.copy()
        env["PROOFPATH_DB_PATH"] = str(Path(tmp) / "live.sqlite3")
        for key in ("PROOFPATH_LLM_BASE_URL", "PROOFPATH_LLM_MODEL", "PROOFPATH_LLM_API_KEY"):
            env.pop(key, None)
        process = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port)],
            cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
        )
        try:
            deadline = time.monotonic() + 20
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    raise RuntimeError(process.stdout.read() if process.stdout else "Uvicorn exited")
                try:
                    status, health = request(base, "/api/health")
                    if status == 200 and health.get("status") == "ok":
                        break
                except (URLError, TimeoutError, OSError):
                    time.sleep(.2)
            else:
                raise RuntimeError("Uvicorn failed its readiness check")

            curriculum = json.loads((ROOT / "data" / "curriculum.json").read_text())
            answer_key = {item["id"]: item["answer"] for item in curriculum["questions"]}
            status, learner = request(base, "/api/learners", "POST", {
                "display_name": "Live smoke learner (synthetic)",
                "is_synthetic": True,
                "target_concept_id": "quadratic-functions",
            })
            assert status == 201
            learner_id = learner["id"]
            for kind in ("diagnostic", "follow_up"):
                status, assessment = request(base, f"/api/learners/{learner_id}/assessments", "POST", {"kind": kind})
                assert status == 201 and len(assessment["items"]) == 8
                assert all("answer" not in item and "explanation" not in item for item in assessment["items"])
                answers = [{"question_id": item["id"], "answer": answer_key[item["id"]]} for item in assessment["items"]]
                status, result = request(base, f"/api/assessments/{assessment['assessment_id']}/submit", "POST", {"answers": answers})
                assert status == 200 and result["correct"] == 8

            status, dashboard = request(base, f"/api/learners/{learner_id}/dashboard")
            assert status == 200 and dashboard["metrics"]["demonstrated_concepts"] == 4
            status, path = request(base, f"/api/learners/{learner_id}/path")
            assert status == 200 and len(path["activities"]) == 4

            first = path["activities"][0]
            status, review = request(base, f"/api/learners/{learner_id}/path/review", "POST", {
                "decision": "edit",
                "activity_overrides": [{
                    "concept_id": first["concept_id"],
                    "practice_question_ids": [first["practice_question_ids"][0]],
                }],
            })
            assert status == 201 and review["review"]["decision"] == "edited"

            status, tutor = request(base, "/api/tutor/answer", "POST", {
                "learner_id": learner_id, "concept_id": "functions",
                "question": "How do I evaluate f(3) when f(x) = 2x + 1?", "mode": "hint",
            })
            assert status == 200 and tutor["abstained"] is False and tutor["sources"]
            status, abstain = request(base, "/api/tutor/answer", "POST", {
                "learner_id": learner_id, "concept_id": "functions",
                "question": "What is the capital of Vietnam?",
            })
            assert status == 200 and abstain["abstained"] is True and not abstain["sources"]

            status, reset = request(base, "/api/demo/reset", "POST", {})
            assert status == 200 and reset["learner"]["id"] == "demo-alex"
            print("ProofPath live HTTP workflow PASSED: startup, assessments, evidence, path review, grounded tutor, abstention and scoped reset.")
        finally:
            process.terminate()
            try:
                output, _ = process.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                output, _ = process.communicate(timeout=5)
            if process.returncode not in (0, -15, 143) and output:
                print(output, file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
