def _start_assessment(client, kind="diagnostic"):
    response = client.post("/api/learners/demo-alex/assessments", json={"kind": kind})
    assert response.status_code == 201
    return response.json()


def _all_correct_answers(assessment):
    from app.main import _load_curriculum
    key = {item["id"]: item["answer"] for item in _load_curriculum()["questions"]}
    return [{"question_id": item["id"], "answer": key[item["id"]]} for item in assessment["items"]]


def test_teacher_can_edit_and_accept_learning_path(client):
    path = client.get("/api/learners/demo-alex/path").json()
    first = path["activities"][0]
    edited = client.post("/api/learners/demo-alex/path/review", json={
        "decision": "edit",
        "note": "Select another approved exercise.",
        "activity_overrides": [{
            "concept_id": first["concept_id"],
            "practice_question_ids": ["alg-expr-03"],
        }],
    })
    assert edited.status_code == 201
    refreshed = client.get("/api/learners/demo-alex/path").json()
    assert refreshed["teacher_review"]["decision"] == "edited"
    assert refreshed["activities"][0]["practice_question_ids"] == ["alg-expr-03"]
    accepted = client.post("/api/learners/demo-alex/path/review", json={"decision": "accept"})
    assert accepted.status_code == 201


def test_path_edit_rejects_unknown_question_and_concept(client):
    bad_question = client.post("/api/learners/demo-alex/path/review", json={
        "decision": "edit",
        "activity_overrides": [{"concept_id": "algebraic-expressions", "practice_question_ids": ["missing"]}],
    })
    assert bad_question.status_code == 400
    bad_concept = client.post("/api/learners/demo-alex/path/review", json={
        "decision": "edit",
        "activity_overrides": [{"concept_id": "not-in-path", "practice_question_ids": []}],
    })
    assert bad_concept.status_code == 400


def test_teacher_can_accept_and_dismiss_intervention(client):
    accepted = client.post(
        "/api/learners/demo-alex/interventions/algebraic-expressions/review",
        json={"decision": "accept", "note": "Tutor-led review"},
    )
    dismissed = client.post(
        "/api/learners/demo-alex/interventions/linear-equations/review",
        json={"decision": "dismiss"},
    )
    assert accepted.status_code == dismissed.status_code == 201
    dashboard = client.get("/api/learners/demo-alex/dashboard").json()
    assert len(dashboard["teacher_review_history"]) == 2


def test_intervention_cannot_be_reviewed_after_evidence_is_demonstrated(client):
    for kind in ("diagnostic", "follow_up"):
        assessment = _start_assessment(client, kind)
        result = client.post(
            f"/api/assessments/{assessment['assessment_id']}/submit",
            json={"answers": _all_correct_answers(assessment)},
        )
        assert result.status_code == 200
    review = client.post(
        "/api/learners/demo-alex/interventions/algebraic-expressions/review",
        json={"decision": "accept"},
    )
    assert review.status_code == 409


def test_tutor_supports_documented_function_evaluation_example(client):
    result = client.post("/api/tutor/answer", json={
        "learner_id": "demo-alex", "concept_id": "functions",
        "question": "How do I evaluate f(3) when f(x) = 2x + 1?",
    })
    assert result.status_code == 200
    assert result.json()["abstained"] is False
    assert result.json()["sources"][0]["id"] == "res-functions"


def test_tutor_unknown_concept_and_learner_are_rejected(client):
    base = {"learner_id": "demo-alex", "concept_id": "missing", "question": "functions"}
    assert client.post("/api/tutor/answer", json=base).status_code == 404
    base["concept_id"] = "functions"
    base["learner_id"] = "missing"
    assert client.post("/api/tutor/answer", json=base).status_code == 404


def test_tutor_hint_mode_returns_hint_not_full_example(client):
    result = client.post("/api/tutor/answer", json={
        "learner_id": "demo-alex", "concept_id": "functions",
        "question": "How do I evaluate a function input?", "mode": "hint",
    })
    assert result.status_code == 200
    assert result.json()["tutor_mode"] == "hint"
    assert "replace each x" in result.json()["answer"].lower()
    assert "f(3) = 2(3) + 1 = 7" not in result.json()["answer"]


def test_tutor_worked_example_mode_returns_curated_example(client):
    result = client.post("/api/tutor/answer", json={
        "learner_id": "demo-alex", "concept_id": "linear-equations",
        "question": "Show me how to solve a linear equation.", "mode": "example",
    })
    assert result.status_code == 200
    assert result.json()["tutor_mode"] == "example"
    assert "5x + 2 = 17" in result.json()["answer"]


def test_tutor_default_mode_is_explain(client):
    result = client.post("/api/tutor/answer", json={
        "learner_id": "demo-alex", "concept_id": "algebraic-expressions",
        "question": "How do I combine like terms?",
    })
    assert result.status_code == 200
    assert result.json()["tutor_mode"] == "explain"


def test_optional_llm_success_validates_source_and_hides_secret(monkeypatch, curriculum):
    import asyncio
    import httpx
    from app import tutor

    monkeypatch.setenv("PROOFPATH_LLM_BASE_URL", "https://llm.example/v1")
    monkeypatch.setenv("PROOFPATH_LLM_MODEL", "demo-model")
    monkeypatch.setenv("PROOFPATH_LLM_API_KEY", "test-secret-not-for-output")
    resource = curriculum["resources"][0]
    original_client = httpx.AsyncClient

    def handler(request):
        assert request.headers["Authorization"] == "Bearer test-secret-not-for-output"
        return httpx.Response(200, json={"choices": [{"message": {"content":
            '{"answer":"Combine only like terms.","source_ids":["res-algebra"],"abstain":false}'
        }}]})

    monkeypatch.setattr(tutor.httpx, "AsyncClient", lambda *args, **kwargs:
        original_client(transport=httpx.MockTransport(handler), *args, **kwargs))
    result = asyncio.run(tutor.answer_from_curriculum(
        "How do I combine like terms?", curriculum["concepts"][0], curriculum["resources"], "hint"
    ))
    assert result["mode"] == "llm_grounded"
    assert result["sources"][0]["id"] == resource["id"]
    assert "test-secret-not-for-output" not in str(result)


def test_optional_llm_invalid_citation_falls_back_to_deterministic(monkeypatch, curriculum):
    import asyncio
    import httpx
    from app import tutor

    monkeypatch.setenv("PROOFPATH_LLM_BASE_URL", "https://llm.example/v1")
    monkeypatch.setenv("PROOFPATH_LLM_MODEL", "demo-model")
    monkeypatch.setenv("PROOFPATH_LLM_API_KEY", "test-secret")
    original_client = httpx.AsyncClient

    def handler(_request):
        return httpx.Response(200, json={"choices": [{"message": {"content":
            '{"answer":"Unsupported claim","source_ids":["fake-source"],"abstain":false}'
        }}]})

    monkeypatch.setattr(tutor.httpx, "AsyncClient", lambda *args, **kwargs:
        original_client(transport=httpx.MockTransport(handler), *args, **kwargs))
    result = asyncio.run(tutor.answer_from_curriculum(
        "How do I combine like terms?", curriculum["concepts"][0], curriculum["resources"], "explain"
    ))
    assert result["mode"] == "deterministic_grounded"
    assert "deterministic curriculum-based response" in result["notice"]
    assert result["sources"][0]["id"] == "res-algebra"


def test_invalid_tutor_mode_is_rejected(client):
    response = client.post("/api/tutor/answer", json={
        "learner_id": "demo-alex", "concept_id": "functions",
        "question": "Explain functions.", "mode": "diagnose",
    })
    assert response.status_code == 422


def test_demo_reset_does_not_delete_other_synthetic_learners(client):
    created = client.post("/api/learners", json={
        "display_name": "Taylor (synthetic)", "is_synthetic": True, "target_concept_id": "functions"
    }).json()
    reset = client.post("/api/demo/reset", json={})
    assert reset.status_code == 200
    assert reset.json()["learner"]["id"] == "demo-alex"
    assert client.get(f"/api/learners/{created['id']}").status_code == 200


def test_ui_primary_workflows_are_present(client):
    page = client.get("/").text
    script = client.get("/static/app.js")
    styles = client.get("/static/styles.css")
    assert script.status_code == styles.status_code == 200
    for marker in ("start-diagnostic", "start-followup", "tutor-form", "interventions"):
        assert marker in page
    assert "curriculumGraph.edges.map" in script.text
    assert "graph-edge" in script.text
