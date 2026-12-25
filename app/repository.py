"""SQLite persistence for learners and immutable assessment attempts."""
from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from app.domain import normalise_answer

DEMO_LEARNER_ID = "demo-alex"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class AssessmentConflict(Exception):
    pass


class RepositoryError(Exception):
    pass


class Database:
    def __init__(self, path: str | Path):
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 10000")
        return connection

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        """Commit/rollback a unit of work and always close its SQLite handle."""
        connection = self.connect()
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def initialize(self) -> None:
        with self.connection() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS learners (
                    id TEXT PRIMARY KEY,
                    display_name TEXT NOT NULL,
                    is_synthetic INTEGER NOT NULL CHECK (is_synthetic = 1),
                    target_concept_id TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS assessments (
                    id TEXT PRIMARY KEY,
                    learner_id TEXT NOT NULL REFERENCES learners(id) ON DELETE CASCADE,
                    kind TEXT NOT NULL CHECK (kind IN ('diagnostic', 'follow_up')),
                    question_ids_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    submitted_at TEXT
                );
                CREATE INDEX IF NOT EXISTS idx_assessments_learner
                    ON assessments(learner_id, created_at);
                CREATE TABLE IF NOT EXISTS assessment_answers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    assessment_id TEXT NOT NULL REFERENCES assessments(id) ON DELETE CASCADE,
                    question_id TEXT NOT NULL,
                    concept_id TEXT NOT NULL,
                    submitted_answer TEXT NOT NULL,
                    is_correct INTEGER NOT NULL CHECK (is_correct IN (0, 1)),
                    feedback TEXT NOT NULL,
                    source_id TEXT NOT NULL,
                    UNIQUE (assessment_id, question_id)
                );
                CREATE INDEX IF NOT EXISTS idx_answers_question
                    ON assessment_answers(question_id);
                CREATE TABLE IF NOT EXISTS teacher_reviews (
                    id TEXT PRIMARY KEY,
                    learner_id TEXT NOT NULL REFERENCES learners(id) ON DELETE CASCADE,
                    review_type TEXT NOT NULL CHECK (review_type IN ('learning_path', 'intervention')),
                    subject_id TEXT NOT NULL,
                    decision TEXT NOT NULL CHECK (decision IN ('accepted', 'edited', 'dismissed')),
                    note TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    actor_label TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_teacher_reviews_latest
                    ON teacher_reviews(learner_id, review_type, subject_id, created_at);
                """
            )

    def ensure_demo_learner(self, target_concept_id: str) -> dict[str, Any]:
        with self.connection() as connection:
            connection.execute(
                """INSERT OR IGNORE INTO learners
                   (id, display_name, is_synthetic, target_concept_id, created_at)
                   VALUES (?, ?, 1, ?, ?)""",
                (DEMO_LEARNER_ID, "Alex (synthetic demo learner)", target_concept_id, utc_now()),
            )
        return self.get_learner(DEMO_LEARNER_ID)  # type: ignore[return-value]

    def create_learner(self, display_name: str, target_concept_id: str) -> dict[str, Any]:
        learner_id = uuid.uuid4().hex
        created_at = utc_now()
        with self.connection() as connection:
            connection.execute(
                """INSERT INTO learners
                   (id, display_name, is_synthetic, target_concept_id, created_at)
                   VALUES (?, ?, 1, ?, ?)""",
                (learner_id, display_name, target_concept_id, created_at),
            )
        return {
            "id": learner_id,
            "display_name": display_name,
            "is_synthetic": True,
            "target_concept_id": target_concept_id,
            "created_at": created_at,
        }

    def get_learner(self, learner_id: str) -> dict[str, Any] | None:
        with self.connection() as connection:
            row = connection.execute(
                "SELECT * FROM learners WHERE id = ?", (learner_id,)
            ).fetchone()
        if row is None:
            return None
        return {
            "id": row["id"],
            "display_name": row["display_name"],
            "is_synthetic": bool(row["is_synthetic"]),
            "target_concept_id": row["target_concept_id"],
            "created_at": row["created_at"],
        }

    def reset_demo_learner(self, target_concept_id: str) -> dict[str, Any]:
        with self.connection() as connection:
            connection.execute("DELETE FROM learners WHERE id = ?", (DEMO_LEARNER_ID,))
            connection.execute(
                """INSERT INTO learners
                   (id, display_name, is_synthetic, target_concept_id, created_at)
                   VALUES (?, ?, 1, ?, ?)""",
                (DEMO_LEARNER_ID, "Alex (synthetic demo learner)", target_concept_id, utc_now()),
            )
        return self.get_learner(DEMO_LEARNER_ID)  # type: ignore[return-value]

    def create_assessment(
        self, learner_id: str, kind: str, questions: list[dict[str, Any]]
    ) -> dict[str, Any]:
        assessment_id = uuid.uuid4().hex
        created_at = utc_now()
        question_ids = [question["id"] for question in questions]
        with self.connection() as connection:
            connection.execute(
                """INSERT INTO assessments
                   (id, learner_id, kind, question_ids_json, created_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (assessment_id, learner_id, kind, json.dumps(question_ids), created_at),
            )
        safe_items = [
            {
                "id": item["id"],
                "concept_id": item["concept_id"],
                "prompt": item["prompt"],
                "type": item["type"],
                "options": item["options"],
            }
            for item in questions
        ]
        return {
            "assessment_id": assessment_id,
            "learner_id": learner_id,
            "kind": kind,
            "created_at": created_at,
            "items": safe_items,
        }

    def submit_assessment(
        self,
        assessment_id: str,
        submitted_answers: list[dict[str, str]],
        curriculum_questions: list[dict[str, Any]],
    ) -> dict[str, Any]:
        question_by_id = {question["id"]: question for question in curriculum_questions}
        supplied_ids = [answer["question_id"] for answer in submitted_answers]
        if len(supplied_ids) != len(set(supplied_ids)):
            raise RepositoryError("Duplicate question IDs are not allowed")
        answer_map = {item["question_id"]: item["answer"].strip() for item in submitted_answers}
        if any(len(value) > 500 for value in answer_map.values()):
            raise RepositoryError("An answer exceeds the 500-character limit")

        connection = self.connect()
        try:
            connection.execute("BEGIN IMMEDIATE")
            assessment = connection.execute(
                "SELECT * FROM assessments WHERE id = ?", (assessment_id,)
            ).fetchone()
            if assessment is None:
                raise KeyError(assessment_id)
            if assessment["submitted_at"] is not None:
                raise AssessmentConflict("This assessment has already been submitted")
            expected_ids = json.loads(assessment["question_ids_json"])
            unexpected = sorted(set(supplied_ids) - set(expected_ids))
            if unexpected:
                raise RepositoryError(
                    "One or more submitted question IDs do not belong to this assessment"
                )

            results = []
            for question_id in expected_ids:
                question = question_by_id.get(question_id)
                if question is None:
                    raise RepositoryError("Assessment contains a question missing from the curriculum")
                answer = answer_map.get(question_id, "")
                if question["type"] == "multiple_choice" and answer and answer not in question["options"]:
                    raise RepositoryError(f"Answer for {question_id} is not a valid option")
                correct = bool(answer) and (
                    normalise_answer(answer) == normalise_answer(question["answer"])
                )
                result = {
                    "question_id": question_id,
                    "concept_id": question["concept_id"],
                    "submitted_answer": answer,
                    "is_correct": correct,
                    "feedback": question["explanation"],
                    "source_id": question["resource_id"],
                }
                results.append(result)
                connection.execute(
                    """INSERT INTO assessment_answers
                       (assessment_id, question_id, concept_id, submitted_answer,
                        is_correct, feedback, source_id)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (
                        assessment_id,
                        question_id,
                        question["concept_id"],
                        answer,
                        int(correct),
                        question["explanation"],
                        question["resource_id"],
                    ),
                )
            submitted_at = utc_now()
            connection.execute(
                "UPDATE assessments SET submitted_at = ? WHERE id = ?",
                (submitted_at, assessment_id),
            )
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

        correct_count = sum(1 for result in results if result["is_correct"])
        return {
            "assessment_id": assessment_id,
            "learner_id": assessment["learner_id"],
            "kind": assessment["kind"],
            "submitted_at": submitted_at,
            "correct": correct_count,
            "total": len(results),
            "accuracy": correct_count / len(results) if results else 0.0,
            "results": results,
        }

    def observations_for_learner(self, learner_id: str) -> list[dict[str, Any]]:
        with self.connection() as connection:
            rows = connection.execute(
                """SELECT a.id AS assessment_id, a.kind, a.submitted_at,
                          aa.question_id, aa.concept_id, aa.is_correct,
                          aa.submitted_answer, aa.source_id
                   FROM assessment_answers aa
                   JOIN assessments a ON a.id = aa.assessment_id
                   WHERE a.learner_id = ? AND a.submitted_at IS NOT NULL
                   ORDER BY a.submitted_at, aa.id""",
                (learner_id,),
            ).fetchall()
        return [
            {
                "assessment_id": row["assessment_id"],
                "kind": row["kind"],
                "submitted_at": row["submitted_at"],
                "question_id": row["question_id"],
                "concept_id": row["concept_id"],
                "is_correct": bool(row["is_correct"]),
                "submitted_answer": row["submitted_answer"],
                "source_id": row["source_id"],
            }
            for row in rows
        ]

    def record_teacher_review(
        self,
        learner_id: str,
        review_type: str,
        subject_id: str,
        decision: str,
        note: str,
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        review = {
            "id": uuid.uuid4().hex,
            "learner_id": learner_id,
            "review_type": review_type,
            "subject_id": subject_id,
            "decision": decision,
            "note": note.strip(),
            "payload": payload or {},
            "actor_label": "Demo tutor (prototype; not authenticated)",
            "created_at": utc_now(),
        }
        with self.connection() as connection:
            connection.execute(
                """INSERT INTO teacher_reviews
                   (id, learner_id, review_type, subject_id, decision, note,
                    payload_json, actor_label, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    review["id"], review["learner_id"], review["review_type"],
                    review["subject_id"], review["decision"], review["note"],
                    json.dumps(review["payload"], sort_keys=True), review["actor_label"],
                    review["created_at"],
                ),
            )
        return review

    def latest_teacher_review(
        self, learner_id: str, review_type: str, subject_id: str
    ) -> dict[str, Any] | None:
        with self.connection() as connection:
            row = connection.execute(
                """SELECT * FROM teacher_reviews
                   WHERE learner_id = ? AND review_type = ? AND subject_id = ?
                   ORDER BY created_at DESC, rowid DESC LIMIT 1""",
                (learner_id, review_type, subject_id),
            ).fetchone()
        if row is None:
            return None
        return {
            "id": row["id"],
            "learner_id": row["learner_id"],
            "review_type": row["review_type"],
            "subject_id": row["subject_id"],
            "decision": row["decision"],
            "note": row["note"],
            "payload": json.loads(row["payload_json"]),
            "actor_label": row["actor_label"],
            "created_at": row["created_at"],
        }

    def teacher_review_history(self, learner_id: str) -> list[dict[str, Any]]:
        with self.connection() as connection:
            rows = connection.execute(
                """SELECT * FROM teacher_reviews WHERE learner_id = ?
                   ORDER BY created_at DESC, rowid DESC""",
                (learner_id,),
            ).fetchall()
        return [
            {
                "id": row["id"],
                "review_type": row["review_type"],
                "subject_id": row["subject_id"],
                "decision": row["decision"],
                "note": row["note"],
                "payload": json.loads(row["payload_json"]),
                "actor_label": row["actor_label"],
                "created_at": row["created_at"],
            }
            for row in rows
        ]

    def assessment_history(self, learner_id: str) -> list[dict[str, Any]]:
        with self.connection() as connection:
            rows = connection.execute(
                """SELECT a.id, a.kind, a.created_at, a.submitted_at,
                          COUNT(aa.id) AS items_scored,
                          COALESCE(SUM(aa.is_correct), 0) AS correct
                   FROM assessments a
                   LEFT JOIN assessment_answers aa ON aa.assessment_id = a.id
                   WHERE a.learner_id = ?
                   GROUP BY a.id
                   ORDER BY a.created_at DESC""",
                (learner_id,),
            ).fetchall()
        return [
            {
                "assessment_id": row["id"],
                "kind": row["kind"],
                "created_at": row["created_at"],
                "submitted_at": row["submitted_at"],
                "items_scored": row["items_scored"],
                "correct": row["correct"],
                "status": "SUBMITTED" if row["submitted_at"] else "IN_PROGRESS",
            }
            for row in rows
        ]
