"""FastAPI application for the ProofPath offline-first hackathon MVP."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.domain import build_gap_report, build_learning_path, validate_curriculum
from app.repository import AssessmentConflict, Database, RepositoryError
from app.schemas import (
    CreateAssessmentRequest,
    CreateLearnerRequest,
    SubmitAssessmentRequest,
    PathReviewRequest,
    InterventionReviewRequest,
    TutorRequest,
)
from app.tutor import answer_from_curriculum

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CURRICULUM_PATH = ROOT / "data" / "curriculum.json"


def _default_db_path() -> Path:
    configured = os.getenv("PROOFPATH_DB_PATH")
    if configured:
        return Path(configured)
    local_data_dir = ROOT / "data"
    if local_data_dir.is_dir() and os.access(local_data_dir, os.W_OK):
        return local_data_dir / "proofpath.sqlite3"
    user_data_root = Path(
        os.getenv("XDG_DATA_HOME", str(Path.home() / ".local" / "share"))
    )
    return user_data_root / "proofpath" / "proofpath.sqlite3"


def _load_curriculum(path: Path = DEFAULT_CURRICULUM_PATH) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        curriculum = json.load(handle)
    validate_curriculum(curriculum)
    return curriculum


def create_app(
    db_path: str | Path | None = None,
    curriculum_path: str | Path = DEFAULT_CURRICULUM_PATH,
) -> FastAPI:
    curriculum = _load_curriculum(Path(curriculum_path))
    database = Database(db_path if db_path is not None else _default_db_path())
    database.initialize()
    concepts = curriculum["concepts"]
    target_id = "quadratic-functions"
    if target_id not in {concept["id"] for concept in concepts}:
        target_id = concepts[-1]["id"]
    database.ensure_demo_learner(target_id)

    application = FastAPI(
        title="ProofPath API",
        version="0.1.0",
        description=(
            "Offline-first prototype for diagnostic assessment, prerequisite-aware "
            "learning paths and curriculum-grounded tutor support."
        ),
    )
    application.state.database = database
    application.state.curriculum = curriculum
    application.mount("/static", StaticFiles(directory=str(ROOT / "app" / "static")), name="static")

    @application.exception_handler(RepositoryError)
    async def repository_error_handler(_request, exc: RepositoryError) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": str(exc)})

    @application.exception_handler(AssessmentConflict)
    async def assessment_conflict_handler(_request, exc: AssessmentConflict) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @application.get("/", include_in_schema=False)
    def index() -> FileResponse:
        return FileResponse(ROOT / "app" / "static" / "index.html")

    @application.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "proofpath-api", "version": application.version}

    @application.get("/api/curriculum")
    def get_curriculum() -> dict[str, Any]:
        return {
            "version": curriculum["version"],
            "title": curriculum["title"],
            "description": curriculum["description"],
            "concepts": curriculum["concepts"],
            "resources": [
                {key: value for key, value in item.items() if key != "content"}
                for item in curriculum["resources"]
            ],
            "target_concepts": [
                {"id": item["id"], "title": item["title"]} for item in concepts
            ],
            "practice_questions": [
                {
                    "id": item["id"],
                    "concept_id": item["concept_id"],
                    "prompt": item["prompt"],
                    "type": item["type"],
                    "options": item["options"],
                }
                for item in curriculum["questions"]
                if item["kind"] == "follow_up"
            ],
        }

    @application.get("/api/curriculum/graph")
    def get_curriculum_graph() -> dict[str, Any]:
        return {
            "nodes": [
                {"id": item["id"], "title": item["title"], "description": item["description"]}
                for item in concepts
            ],
            "edges": [
                {"source": prerequisite, "target": item["id"]}
                for item in concepts
                for prerequisite in item.get("prerequisites", [])
            ],
        }

    @application.post("/api/learners", status_code=201)
    def create_learner(request: CreateLearnerRequest) -> dict[str, Any]:
        if not request.display_name.strip():
            raise HTTPException(status_code=400, detail="Display name cannot be blank")
        if request.target_concept_id not in {item["id"] for item in concepts}:
            raise HTTPException(status_code=404, detail="Target concept was not found")
        return database.create_learner(request.display_name.strip(), request.target_concept_id)

    @application.get("/api/learners/{learner_id}")
    def get_learner(learner_id: str) -> dict[str, Any]:
        learner = database.get_learner(learner_id)
        if learner is None:
            raise HTTPException(status_code=404, detail="Learner was not found")
        return learner

    @application.post("/api/learners/{learner_id}/assessments", status_code=201)
    def create_assessment(learner_id: str, request: CreateAssessmentRequest) -> dict[str, Any]:
        if database.get_learner(learner_id) is None:
            raise HTTPException(status_code=404, detail="Learner was not found")
        questions = [item for item in curriculum["questions"] if item["kind"] == request.kind]
        if not questions:
            raise HTTPException(status_code=409, detail="No questions are configured for this assessment")
        return database.create_assessment(learner_id, request.kind, questions)

    @application.post("/api/assessments/{assessment_id}/submit")
    def submit_assessment(assessment_id: str, request: SubmitAssessmentRequest) -> dict[str, Any]:
        try:
            return database.submit_assessment(
                assessment_id,
                [item.model_dump() for item in request.answers],
                curriculum["questions"],
            )
        except KeyError:
            raise HTTPException(status_code=404, detail="Assessment was not found") from None

    def resolve_learner_and_target(learner_id: str, target_concept_id: str | None):
        learner = database.get_learner(learner_id)
        if learner is None:
            raise HTTPException(status_code=404, detail="Learner was not found")
        target = target_concept_id or learner["target_concept_id"]
        if target not in {item["id"] for item in concepts}:
            raise HTTPException(status_code=404, detail="Target concept was not found")
        observations = database.observations_for_learner(learner_id)
        return learner, target, observations

    def build_reviewed_path(learner_id: str, target: str, observations: list[dict[str, Any]]):
        path = build_learning_path(
            target,
            concepts,
            curriculum["resources"],
            curriculum["questions"],
            observations,
        )
        review = database.latest_teacher_review(learner_id, "learning_path", target)
        if review and review["decision"] == "edited":
            overrides = review["payload"].get("activity_overrides", {})
            for activity in path["activities"]:
                if activity["concept_id"] in overrides:
                    activity["practice_question_ids"] = overrides[activity["concept_id"]]
        path["teacher_review"] = review
        return path

    @application.get("/api/learners/{learner_id}/gaps")
    def get_gaps(
        learner_id: str,
        target_concept_id: str | None = Query(default=None, max_length=80),
    ) -> dict[str, Any]:
        _learner, target, observations = resolve_learner_and_target(learner_id, target_concept_id)
        return build_gap_report(target, concepts, observations)

    @application.get("/api/learners/{learner_id}/path")
    def get_learning_path(
        learner_id: str,
        target_concept_id: str | None = Query(default=None, max_length=80),
    ) -> dict[str, Any]:
        _learner, target, observations = resolve_learner_and_target(learner_id, target_concept_id)
        return build_reviewed_path(learner_id, target, observations)

    @application.post("/api/learners/{learner_id}/path/review", status_code=201)
    def review_learning_path(learner_id: str, request: PathReviewRequest) -> dict[str, Any]:
        learner = database.get_learner(learner_id)
        if learner is None:
            raise HTTPException(status_code=404, detail="Learner was not found")
        target = learner["target_concept_id"]
        observations = database.observations_for_learner(learner_id)
        canonical_path = build_learning_path(
            target, concepts, curriculum["resources"], curriculum["questions"], observations
        )
        allowed_concepts = {item["concept_id"] for item in canonical_path["activities"]}
        overrides: dict[str, list[str]] = {}
        if request.decision == "edit":
            if not request.activity_overrides:
                raise HTTPException(status_code=400, detail="Editing the path requires at least one practice selection")
            for override in request.activity_overrides:
                if override.concept_id not in allowed_concepts:
                    raise HTTPException(status_code=400, detail="Path edit references a concept outside this learning path")
                if override.concept_id in overrides:
                    raise HTTPException(status_code=400, detail="A concept may only be edited once per request")
                allowed_questions = {
                    item["id"] for item in curriculum["questions"]
                    if item["kind"] == "follow_up" and item["concept_id"] == override.concept_id
                }
                selected = override.practice_question_ids
                if len(selected) != len(set(selected)) or not set(selected).issubset(allowed_questions):
                    raise HTTPException(status_code=400, detail="Path edit contains an invalid practice question")
                overrides[override.concept_id] = selected
        elif request.activity_overrides:
            raise HTTPException(status_code=400, detail="Practice selections are only accepted with decision='edit'")

        decision_map = {"accept": "accepted", "edit": "edited", "dismiss": "dismissed"}
        review = database.record_teacher_review(
            learner_id,
            "learning_path",
            target,
            decision_map[request.decision],
            request.note,
            {"activity_overrides": overrides},
        )
        return {"review": review, "learning_path": build_reviewed_path(learner_id, target, observations)}

    @application.post("/api/learners/{learner_id}/interventions/{concept_id}/review", status_code=201)
    def review_intervention(
        learner_id: str, concept_id: str, request: InterventionReviewRequest
    ) -> dict[str, Any]:
        learner = database.get_learner(learner_id)
        if learner is None:
            raise HTTPException(status_code=404, detail="Learner was not found")
        report = build_gap_report(
            learner["target_concept_id"], concepts, database.observations_for_learner(learner_id)
        )
        item = next((entry for entry in report["concepts"] if entry["concept_id"] == concept_id), None)
        if item is None:
            raise HTTPException(status_code=404, detail="Concept is not part of this learning path")
        if item["status"] == "DEMONSTRATED":
            raise HTTPException(status_code=409, detail="There is no open intervention for a demonstrated concept")
        decision = "accepted" if request.decision == "accept" else "dismissed"
        review = database.record_teacher_review(
            learner_id, "intervention", concept_id, decision, request.note
        )
        return {"review": review}

    @application.post("/api/tutor/answer")
    async def tutor_answer(request: TutorRequest) -> dict[str, Any]:
        if database.get_learner(request.learner_id) is None:
            raise HTTPException(status_code=404, detail="Learner was not found")
        concept = next((item for item in concepts if item["id"] == request.concept_id), None)
        if concept is None:
            raise HTTPException(status_code=404, detail="Concept was not found")
        return await answer_from_curriculum(
            request.question, concept, curriculum["resources"], request.mode
        )

    @application.get("/api/learners/{learner_id}/dashboard")
    def get_dashboard(learner_id: str) -> dict[str, Any]:
        learner = database.get_learner(learner_id)
        if learner is None:
            raise HTTPException(status_code=404, detail="Learner was not found")
        observations = database.observations_for_learner(learner_id)
        gap_report = build_gap_report(learner["target_concept_id"], concepts, observations)
        path = build_reviewed_path(learner_id, learner["target_concept_id"], observations)
        interventions = []
        for item in gap_report["concepts"]:
            if item["status"] == "NEEDS_SUPPORT":
                priority = "HIGH"
                action = "Review this prerequisite with a tutor and assign targeted practice."
            elif item["status"] == "NOT_ASSESSED":
                priority = "MEASURE"
                action = "Collect diagnostic evidence before drawing conclusions."
            elif item["status"] == "DEVELOPING":
                priority = "MEDIUM"
                action = "Assign a short practice set and collect another assessment observation."
            else:
                continue
            interventions.append(
                {
                    "concept_id": item["concept_id"],
                    "title": item["title"],
                    "priority": priority,
                    "action": action,
                    "basis": item["reason"],
                    "supporting_question_ids": item["supporting_question_ids"],
                    "review": database.latest_teacher_review(learner_id, "intervention", item["concept_id"]),
                }
            )
        history = database.assessment_history(learner_id)
        submitted = [item for item in history if item["status"] == "SUBMITTED"]
        correct_total = sum(item["correct"] for item in submitted)
        items_scored_total = sum(item["items_scored"] for item in submitted)
        return {
            "learner": learner,
            "target_title": gap_report["target_title"],
            "concept_evidence": gap_report["concepts"],
            "learning_path": path["activities"],
            "path_review": path["teacher_review"],
            "assessment_history": history,
            "teacher_review_history": database.teacher_review_history(learner_id),
            "metrics": {
                "assessment_sessions": len(submitted),
                "observations": len(observations),
                "overall_accuracy": correct_total / items_scored_total if items_scored_total else None,
                "demonstrated_concepts": sum(
                    1 for item in gap_report["concepts"] if item["status"] == "DEMONSTRATED"
                ),
                "concepts_in_scope": len(gap_report["concepts"]),
            },
            "interventions": interventions,
            "limitation": gap_report["limitation"],
        }

    @application.post("/api/demo/reset")
    def reset_demo() -> dict[str, Any]:
        return {
            "learner": database.reset_demo_learner(target_id),
            "message": "Synthetic demo learner reset. No other learner records were changed.",
        }

    return application


app = create_app()
