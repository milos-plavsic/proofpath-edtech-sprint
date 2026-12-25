from app.main import _load_curriculum


def _submit_all(client, kind):
    assessment = client.post(
        "/api/learners/demo-alex/assessments", json={"kind": kind}
    ).json()
    answers = {q["id"]: q["answer"] for q in _load_curriculum()["questions"]}
    response = client.post(
        f"/api/assessments/{assessment['assessment_id']}/submit",
        json={"answers": [
            {"question_id": item["id"], "answer": answers[item["id"]]}
            for item in assessment["items"]
        ]},
    )
    return assessment, response


def test_health_and_static_ui(client):
    assert client.get("/api/health").json()["status"] == "ok"
    page = client.get("/")
    assert page.status_code == 200 and "ProofPath" in page.text
    assert client.get("/static/app.js").status_code == 200
    assert client.get("/static/styles.css").status_code == 200


def test_curriculum_and_assessment_never_leak_answers(client):
    payload = client.get("/api/curriculum").json()
    assert len(payload["concepts"]) == 4
    assert all("content" not in item for item in payload["resources"])
    assessment = client.post(
        "/api/learners/demo-alex/assessments", json={"kind": "diagnostic"}
    ).json()
    assert len(assessment["items"]) == 8
    assert all("answer" not in item and "explanation" not in item for item in assessment["items"])


def test_full_diagnostic_followup_journey(client):
    _, first = _submit_all(client, "diagnostic")
    _, second = _submit_all(client, "follow_up")
    assert first.status_code == second.status_code == 200
    dashboard = client.get("/api/learners/demo-alex/dashboard").json()
    assert dashboard["metrics"]["assessment_sessions"] == 2
    assert dashboard["metrics"]["observations"] == 16
    assert dashboard["metrics"]["demonstrated_concepts"] == 4
    assert all(item["status"] == "DEMONSTRATED" for item in dashboard["concept_evidence"])


def test_submission_validation_is_atomic_and_idempotent(client):
    assessment = client.post(
        "/api/learners/demo-alex/assessments", json={"kind": "diagnostic"}
    ).json()
    first = assessment["items"][0]
    bad = client.post(
        f"/api/assessments/{assessment['assessment_id']}/submit",
        json={"answers": [{"question_id": first["id"], "answer": "bad-option"}]},
    )
    assert bad.status_code == 400
    dashboard = client.get("/api/learners/demo-alex/dashboard").json()
    assert dashboard["metrics"]["observations"] == 0
    answers = {q["id"]: q["answer"] for q in _load_curriculum()["questions"]}
    payload = {"answers": [
        {"question_id": item["id"], "answer": answers[item["id"]]}
        for item in assessment["items"]
    ]}
    ok = client.post(f"/api/assessments/{assessment['assessment_id']}/submit", json=payload)
    repeat = client.post(f"/api/assessments/{assessment['assessment_id']}/submit", json=payload)
    assert ok.status_code == 200 and repeat.status_code == 409


def test_path_review_is_persisted_and_validated(client):
    result = client.get("/api/learners/demo-alex/path").json()
    first = result["activities"][0]
    edit = client.post(
        "/api/learners/demo-alex/path/review",
        json={"decision": "edit", "activity_overrides": [
            {"concept_id": first["concept_id"], "practice_question_ids": ["alg-expr-03"]}
        ]},
    )
    assert edit.status_code == 201
    current = client.get("/api/learners/demo-alex/path").json()
    assert current["teacher_review"]["decision"] == "edited"
    assert current["activities"][0]["practice_question_ids"] == ["alg-expr-03"]
    invalid = client.post(
        "/api/learners/demo-alex/path/review",
        json={"decision": "edit", "activity_overrides": [
            {"concept_id": first["concept_id"], "practice_question_ids": ["unknown"]}
        ]},
    )
    assert invalid.status_code == 400


def test_tutor_cites_supported_material_and_abstains_without_support(client):
    base = {"learner_id": "demo-alex", "concept_id": "algebraic-expressions"}
    supported = client.post("/api/tutor/answer", json={
        **base, "question": "How do I combine like terms in algebraic expressions?"
    }).json()
    assert supported["abstained"] is False
    assert supported["sources"][0]["id"] == "res-algebra"
    unsupported = client.post("/api/tutor/answer", json={
        **base, "question": "What is the capital of Vietnam?"
    }).json()
    assert unsupported["abstained"] is True and unsupported["sources"] == []


def test_intervention_review_and_demo_reset_are_scoped(client):
    created = client.post("/api/learners", json={
        "display_name": "Jamie (synthetic)", "is_synthetic": True,
        "target_concept_id": "functions"
    })
    assert created.status_code == 201
    accepted = client.post(
        "/api/learners/demo-alex/interventions/algebraic-expressions/review",
        json={"decision": "accept", "note": "Reviewed"},
    )
    assert accepted.status_code == 201
    reset = client.post("/api/demo/reset", json={})
    assert reset.status_code == 200
    assert reset.json()["learner"]["id"] == "demo-alex"
    assert client.get(f"/api/learners/{created.json()['id']}").status_code == 200
