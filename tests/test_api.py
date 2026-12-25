from app.main import _load_curriculum


def _all_correct_answers(client, assessment):
    curriculum = client.get("/api/curriculum").json()
    from app.main import _load_curriculum as load
    questions = {item["id"]: item for item in load()["questions"]}
    return [
        {"question_id": item["id"], "answer": questions[item["id"]]["answer"]}
        for item in assessment["items"]
    ]


def _start_assessment(client, kind="diagnostic", learner_id="demo-alex"):
    response = client.post(
        f"/api/learners/{learner_id}/assessments", json={"kind": kind}
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_health_and_static_ui(client):
    assert client.get("/api/health").json()["status"] == "ok"
    page = client.get("/")
    assert page.status_code == 200 and "ProofPath" in page.text
    assert client.get("/static/app.js").status_code == 200
    assert client.get("/static/styles.css").status_code == 200


def test_curriculum_and_assessment_never_leak_answers(client):
    payload = client.get("/api/curriculum").json()
    assert len(payload["concepts"]) == 4
    assert all("answer" not in item for item in payload["concepts"])
    assert all("content" not in item for item in payload["resources"])
    assessment = _start_assessment(client)
    assert len(assessment["items"]) == 8
    assert all("answer" not in item and "explanation" not in item for item in assessment["items"])


def test_full_diagnostic_followup_journey(client):
    first = _start_assessment(client, "diagnostic")
    result1 = client.post(
        f"/api/assessments/{first['assessment_id']}/submit",
        json={"answers": _all_correct_answers(client, first)},
    )
    second = _start_assessment(client, "follow_up")
    result2 = client.post(
        f"/api/assessments/{second['assessment_id']}/submit",
        json={"answers": _all_correct_answers(client, second)},
    )
    assert result1.status_code == result2.status_code == 200
    dashboard = client.get("/api/learners/demo-alex/dashboard").json()
    assert dashboard["metrics"]["assessment_sessions"] == 2
    assert dashboard["metrics"]["observations"] == 16
    assert dashboard["metrics"]["demonstrated_concepts"] == 4
    assert all(item["status"] == "DEMONSTRATED" for item in dashboard["concept_evidence"])


def test_submission_validation_is_atomic_and_idempotent(client):
    assessment = _start_assessment(client)
    choice = next(item for item in assessment["items"] if item["type"] == "multiple_choice")
    bad = client.post(
        f"/api/assessments/{assessment['assessment_id']}/submit",
        json={"answers": [{"question_id": choice["id"], "answer": "bad-option"}]},
    )
    assert bad.status_code == 400
    dashboard = client.get("/api/learners/demo-alex/dashboard").json()
    assert dashboard["metrics"]["observations"] == 0

    valid = {"answers": _all_correct_answers(client, assessment)}
    accepted = client.post(
        f"/api/assessments/{assessment['assessment_id']}/submit", json=valid
    )
    repeated = client.post(
        f"/api/assessments/{assessment['assessment_id']}/submit", json=valid
    )
    assert accepted.status_code == 200
    assert repeated.status_code == 409


def test_path_review_is_persisted_and_validated(client):
    path = client.get("/api/learners/demo-alex/path").json()
    first = path["activities"][0]
    edited = client.post("/api/learners/demo-alex/path/review", json={
        "decision": "edit",
        "activity_overrides": [{
            "concept_id": first["concept_id"],
            "practice_question_ids": ["alg-expr-03"],
        }],
    })
    assert edited.status_code == 201
    refreshed = client.get("/api/learners/demo-alex/path").json()
    assert refreshed["teacher_review"]["decision"] == "edited"
    assert refreshed["activities"][0]["practice_question_ids"] == ["alg-expr-03"]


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
    assert reset.status_code == 200 and reset.json()["learner"]["id"] == "demo-alex"
    assert client.get(f"/api/learners/{created.json()['id']}").status_code == 200
