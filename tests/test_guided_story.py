"""Regression coverage for the reproducible, clearly synthetic learner story."""


def test_scripted_learner_story_uses_real_assessment_and_review_apis(client):
    learner_id = "demo-alex"
    diagnostic_answers = {
        "alg-expr-01": "3x-4",
        "alg-expr-02": "2a + 3",
        "linear-eq-01": "3",
        "linear-eq-02": "3",
        "functions-01": "7",
        "functions-02": "5",
        "quadratic-01": "(x + 1)(x + 6)",
        "quadratic-02": "1 and 6",
    }
    follow_up_answers = {
        "alg-expr-03": "7y+1",
        "alg-expr-04": "3x + 6",
        "linear-eq-03": "3",
        "linear-eq-04": "4",
        "functions-03": "8",
        "functions-04": "7",
        "quadratic-03": "x^2+5x+4",
        "quadratic-04": "1 and 3",
    }

    def submit(kind, answer_map):
        created = client.post(f"/api/learners/{learner_id}/assessments", json={"kind": kind})
        assert created.status_code == 201
        assessment = created.json()
        answers = [
            {"question_id": item["id"], "answer": answer_map[item["id"]]}
            for item in assessment["items"]
        ]
        result = client.post(
            f"/api/assessments/{assessment['assessment_id']}/submit",
            json={"answers": answers},
        )
        assert result.status_code == 200
        return result.json()

    diagnostic = submit("diagnostic", diagnostic_answers)
    assert (diagnostic["correct"], diagnostic["total"]) == (2, 8)

    tutor = client.post("/api/tutor/answer", json={
        "learner_id": learner_id,
        "concept_id": "algebraic-expressions",
        "question": "Why can't I combine 3x and 4?",
        "mode": "hint",
    })
    assert tutor.status_code == 200
    assert tutor.json()["abstained"] is False
    assert tutor.json()["sources"][0]["id"] == "res-algebra"

    path_review = client.post(
        f"/api/learners/{learner_id}/path/review",
        json={"decision": "accept", "note": "Accepted in the synthetic walkthrough."},
    )
    assert path_review.status_code == 201
    assert path_review.json()["review"]["decision"] == "accepted"

    follow_up = submit("follow_up", follow_up_answers)
    assert (follow_up["correct"], follow_up["total"]) == (8, 8)

    dashboard = client.get(f"/api/learners/{learner_id}/dashboard").json()
    assert dashboard["metrics"]["assessment_sessions"] == 2
    assert dashboard["metrics"]["observations"] == 16
    assert dashboard["metrics"]["overall_accuracy"] == 0.625
    assert dashboard["metrics"]["demonstrated_concepts"] == 1
    states = {item["concept_id"]: item["status"] for item in dashboard["concept_evidence"]}
    assert states == {
        "algebraic-expressions": "DEVELOPING",
        "linear-equations": "DEVELOPING",
        "functions": "DEMONSTRATED",
        "quadratic-functions": "DEVELOPING",
    }
    assert dashboard["path_review"]["decision"] == "accepted"


def test_ui_explains_that_guided_story_is_synthetic(client):
    page = client.get("/").text
    script = client.get("/static/app.js")
    assert script.status_code == 200
    assert 'id="run-story"' in page
    assert 'id="story-console"' in page
    assert 'id="notice"' in page
    assert "Fictional learner" in page
    assert "Scripted responses" in page
    assert "submitScriptedAssessment" in script.text
    assert "not evidence of real learning gain" in script.text
