from app.main import _load_curriculum


def start_assessment(client, kind="diagnostic", learner_id="demo-alex"):
    response = client.post(f"/api/learners/{learner_id}/assessments", json={"kind": kind})
    assert response.status_code == 201
    return response.json()


def correct_answers(assessment):
    key = {item["id"]: item["answer"] for item in _load_curriculum()["questions"]}
    return [{"question_id": item["id"], "answer": key[item["id"]]} for item in assessment["items"]]


def test_unanswered_items_are_saved_as_incorrect(client):
    assessment = start_assessment(client)
    result = client.post(f"/api/assessments/{assessment['assessment_id']}/submit", json={"answers": []})
    assert result.status_code == 200
    assert result.json()["correct"] == 0 and result.json()["total"] == 8
    gaps = client.get("/api/learners/demo-alex/gaps").json()
    assert all(item["status"] == "NEEDS_SUPPORT" for item in gaps["concepts"])


def test_duplicate_question_ids_are_rejected(client):
    assessment = start_assessment(client)
    question = assessment["items"][0]["id"]
    result = client.post(f"/api/assessments/{assessment['assessment_id']}/submit", json={
        "answers": [{"question_id": question, "answer": "a"}, {"question_id": question, "answer": "b"}]
    })
    assert result.status_code == 400


def test_foreign_question_id_is_rejected(client):
    assessment = start_assessment(client)
    result = client.post(f"/api/assessments/{assessment['assessment_id']}/submit", json={
        "answers": [{"question_id": "another-assessment-question", "answer": "x"}]
    })
    assert result.status_code == 400


def test_invalid_multiple_choice_option_is_rejected(client):
    assessment = start_assessment(client)
    item = next(value for value in assessment["items"] if value["type"] == "multiple_choice")
    result = client.post(f"/api/assessments/{assessment['assessment_id']}/submit", json={
        "answers": [{"question_id": item["id"], "answer": "not an option"}]
    })
    assert result.status_code == 400


def test_assessment_cannot_be_submitted_twice(client):
    assessment = start_assessment(client)
    payload = {"answers": correct_answers(assessment)}
    first = client.post(f"/api/assessments/{assessment['assessment_id']}/submit", json=payload)
    second = client.post(f"/api/assessments/{assessment['assessment_id']}/submit", json=payload)
    assert first.status_code == 200
    assert second.status_code == 409


def test_unknown_learner_and_target_return_404(client):
    assert client.get("/api/learners/missing").status_code == 404
    assert client.get("/api/learners/missing/dashboard").status_code == 404
    assert client.get("/api/learners/demo-alex/path?target_concept_id=missing").status_code == 404


def test_non_synthetic_profile_is_rejected(client):
    result = client.post("/api/learners", json={
        "display_name": "Real student", "is_synthetic": False, "target_concept_id": "functions"
    })
    assert result.status_code == 422


def test_invalid_target_for_new_learner_is_rejected(client):
    result = client.post("/api/learners", json={
        "display_name": "Jamie (synthetic)", "is_synthetic": True, "target_concept_id": "missing"
    })
    assert result.status_code == 404


def test_blank_display_name_is_rejected(client):
    result = client.post("/api/learners", json={
        "display_name": "   ", "is_synthetic": True, "target_concept_id": "functions"
    })
    assert result.status_code == 400


def test_answer_over_limit_is_rejected(client):
    assessment = start_assessment(client)
    question = assessment["items"][0]
    result = client.post(f"/api/assessments/{assessment['assessment_id']}/submit", json={
        "answers": [{"question_id": question["id"], "answer": "x" * 501}]
    })
    assert result.status_code == 422


def test_invalid_assessment_payload_is_rejected(client):
    assert client.post("/api/learners/demo-alex/assessments", json={"kind": "exam"}).status_code == 422
    assert client.post("/api/learners/demo-alex/assessments", json={"kind": "diagnostic", "extra": True}).status_code == 422


def test_late_validation_failure_rolls_back_all_answers(client):
    assessment = start_assessment(client)
    short_text = next(item for item in assessment["items"] if item["type"] == "short_text")
    choice = next(item for item in assessment["items"] if item["type"] == "multiple_choice")
    result = client.post(f"/api/assessments/{assessment['assessment_id']}/submit", json={
        "answers": [
            {"question_id": short_text["id"], "answer": "some answer"},
            {"question_id": choice["id"], "answer": "invalid"},
        ]
    })
    assert result.status_code == 400
    dashboard = client.get("/api/learners/demo-alex/dashboard").json()
    assert dashboard["metrics"]["observations"] == 0
    assert dashboard["assessment_history"][0]["status"] == "IN_PROGRESS"


def test_practice_question_metadata_does_not_leak_answers(client):
    result = client.get("/api/curriculum")
    assert result.status_code == 200
    for question in result.json()["practice_questions"]:
        assert "answer" not in question and "explanation" not in question


def test_new_synthetic_learner_persists_across_app_instances(tmp_path):
    from fastapi.testclient import TestClient
    from app.main import create_app

    path = tmp_path / "persistence.sqlite3"
    with TestClient(create_app(db_path=path)) as client:
        created = client.post("/api/learners", json={
            "display_name": "Persisted (synthetic)", "is_synthetic": True, "target_concept_id": "functions"
        }).json()
    with TestClient(create_app(db_path=path)) as client:
        fetched = client.get(f"/api/learners/{created['id']}")
        assert fetched.status_code == 200
        assert fetched.json()["display_name"] == "Persisted (synthetic)"
