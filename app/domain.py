"""Deterministic curriculum graph, evidence and path-planning logic."""
from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Any, Iterable


class CurriculumError(ValueError):
    """Raised when the curriculum configuration is internally inconsistent."""


@dataclass(frozen=True)
class ConceptEvidence:
    concept_id: str
    status: str
    accuracy: float | None
    observations: int
    correct_observations: int
    assessment_sessions: int
    distinct_questions: int
    reason: str
    supporting_question_ids: tuple[str, ...]


def topological_order(concepts: list[dict[str, Any]]) -> list[str]:
    """Return stable prerequisite-first order; fail closed for unknown nodes/cycles."""
    ids = [item["id"] for item in concepts]
    if len(ids) != len(set(ids)):
        raise CurriculumError("Curriculum contains duplicate concept IDs")
    known = set(ids)
    indegree = {concept_id: 0 for concept_id in ids}
    outgoing: dict[str, list[str]] = defaultdict(list)
    for item in concepts:
        for prerequisite in item.get("prerequisites", []):
            if prerequisite not in known:
                raise CurriculumError(
                    f"Concept {item['id']} references unknown prerequisite {prerequisite}"
                )
            outgoing[prerequisite].append(item["id"])
            indegree[item["id"]] += 1
    queue = deque(concept_id for concept_id in ids if indegree[concept_id] == 0)
    order: list[str] = []
    while queue:
        current = queue.popleft()
        order.append(current)
        for dependent in outgoing[current]:
            indegree[dependent] -= 1
            if indegree[dependent] == 0:
                queue.append(dependent)
    if len(order) != len(ids):
        raise CurriculumError("Curriculum prerequisite graph contains a cycle")
    return order


def validate_curriculum(data: dict[str, Any]) -> None:
    concepts = data.get("concepts")
    resources = data.get("resources")
    questions = data.get("questions")
    if not isinstance(concepts, list) or not concepts:
        raise CurriculumError("Curriculum must contain at least one concept")
    if not isinstance(resources, list) or not isinstance(questions, list):
        raise CurriculumError("Curriculum resources and questions must be lists")
    order = topological_order(concepts)
    concept_ids = set(order)
    resource_ids = {resource["id"] for resource in resources}
    if len(resource_ids) != len(resources):
        raise CurriculumError("Curriculum contains duplicate resource IDs")
    for resource in resources:
        if resource.get("concept_id") not in concept_ids:
            raise CurriculumError(
                f"Resource {resource['id']} references unknown concept {resource.get('concept_id')}"
            )
        for required_field in ("title", "section", "content", "hint", "worked_example", "source_url", "licence"):
            if not isinstance(resource.get(required_field), str) or not resource[required_field].strip():
                raise CurriculumError(
                    f"Resource {resource['id']} is missing required field {required_field}"
                )
    for concept in concepts:
        for resource_id in concept.get("resources", []):
            if resource_id not in resource_ids:
                raise CurriculumError(
                    f"Concept {concept['id']} references unknown resource {resource_id}"
                )
    question_ids: set[str] = set()
    for question in questions:
        if question.get("kind") not in {"diagnostic", "follow_up"}:
            raise CurriculumError(f"Unsupported assessment kind: {question.get('kind')}")
        if question["id"] in question_ids:
            raise CurriculumError(f"Duplicate question ID: {question['id']}")
        question_ids.add(question["id"])
        if question["concept_id"] not in concept_ids:
            raise CurriculumError(
                f"Question {question['id']} references unknown concept {question['concept_id']}"
            )
        if question["resource_id"] not in resource_ids:
            raise CurriculumError(
                f"Question {question['id']} references unknown resource {question['resource_id']}"
            )
        if question["type"] not in {"multiple_choice", "short_text"}:
            raise CurriculumError(f"Unsupported question type: {question['type']}")
        if question["type"] == "multiple_choice" and question["answer"] not in question["options"]:
            raise CurriculumError(f"Question {question['id']} answer is not one of its options")


def prerequisite_closure(target_id: str, concepts: list[dict[str, Any]]) -> list[str]:
    by_id = {item["id"]: item for item in concepts}
    if target_id not in by_id:
        raise KeyError(target_id)
    required: set[str] = set()

    def visit(concept_id: str) -> None:
        if concept_id in required:
            return
        required.add(concept_id)
        for prerequisite in by_id[concept_id].get("prerequisites", []):
            visit(prerequisite)

    visit(target_id)
    return [concept_id for concept_id in topological_order(concepts) if concept_id in required]


def normalise_answer(value: str) -> str:
    """Normalise small algebra/numeric answers without attempting symbolic algebra."""
    cleaned = value.casefold().replace("×", "*").replace("−", "-").replace("²", "^2")
    return "".join(cleaned.split())


def evidence_for_concept(
    concept_id: str, observations: Iterable[dict[str, Any]]
) -> ConceptEvidence:
    relevant = [item for item in observations if item["concept_id"] == concept_id]
    if not relevant:
        return ConceptEvidence(
            concept_id=concept_id,
            status="NOT_ASSESSED",
            accuracy=None,
            observations=0,
            correct_observations=0,
            assessment_sessions=0,
            distinct_questions=0,
            reason="No submitted assessment evidence exists for this concept yet.",
            supporting_question_ids=(),
        )
    correct = sum(1 for item in relevant if item["is_correct"])
    total = len(relevant)
    accuracy = correct / total
    sessions = len({item["assessment_id"] for item in relevant})
    questions = tuple(sorted({item["question_id"] for item in relevant}))
    if accuracy < 0.5:
        status = "NEEDS_SUPPORT"
        reason = (
            f"Observed accuracy is {accuracy:.0%} across {total} submitted answers "
            f"in {sessions} assessment session(s). This is a provisional support signal."
        )
    elif sessions >= 2 and total >= 3 and len(questions) >= 2 and accuracy >= 0.8:
        status = "DEMONSTRATED"
        reason = (
            f"Observed accuracy is {accuracy:.0%} across {total} answers and "
            f"{sessions} separate assessment sessions. The prototype evidence rule is met."
        )
    else:
        status = "DEVELOPING"
        reason = (
            f"Observed accuracy is {accuracy:.0%}, but the prototype requires at least "
            "two sessions, three answers, two distinct questions and 80% accuracy "
            "before marking evidence as demonstrated."
        )
    return ConceptEvidence(
        concept_id=concept_id,
        status=status,
        accuracy=accuracy,
        observations=total,
        correct_observations=correct,
        assessment_sessions=sessions,
        distinct_questions=len(questions),
        reason=reason,
        supporting_question_ids=questions,
    )


def build_gap_report(
    target_id: str,
    concepts: list[dict[str, Any]],
    observations: list[dict[str, Any]],
) -> dict[str, Any]:
    closure = prerequisite_closure(target_id, concepts)
    by_id = {item["id"]: item for item in concepts}
    evidence = [evidence_for_concept(concept_id, observations) for concept_id in closure]
    gaps = []
    for item in evidence:
        concept = by_id[item.concept_id]
        gaps.append(
            {
                **item.__dict__,
                "title": concept["title"],
                "prerequisites": concept.get("prerequisites", []),
                "prerequisite_path": closure[: closure.index(item.concept_id) + 1],
            }
        )
    return {
        "target_concept_id": target_id,
        "target_title": by_id[target_id]["title"],
        "concepts": gaps,
        "limitation": (
            "Evidence states use transparent prototype thresholds. They are not validated "
            "psychometric mastery scores or diagnoses."
        ),
    }


def build_learning_path(
    target_id: str,
    concepts: list[dict[str, Any]],
    resources: list[dict[str, Any]],
    questions: list[dict[str, Any]],
    observations: list[dict[str, Any]],
) -> dict[str, Any]:
    closure = prerequisite_closure(target_id, concepts)
    by_id = {item["id"]: item for item in concepts}
    resource_by_id = {item["id"]: item for item in resources}
    questions_by_concept: dict[str, list[str]] = defaultdict(list)
    for question in questions:
        if question["kind"] == "follow_up":
            questions_by_concept[question["concept_id"]].append(question["id"])
    activities = []
    for concept_id in closure:
        concept = by_id[concept_id]
        evidence = evidence_for_concept(concept_id, observations)
        resource_id = concept["resources"][0]
        resource = resource_by_id[resource_id]
        if evidence.status == "DEMONSTRATED":
            reason = "Evidence meets the prototype demonstration rule; review or continue to the next concept."
        elif evidence.status == "NEEDS_SUPPORT":
            reason = "Prioritise this concept because submitted answers show a provisional support need."
        elif evidence.status == "DEVELOPING":
            reason = "Assign targeted practice and collect another assessment observation."
        else:
            reason = "Collect evidence here first; the learner has not yet been assessed on this prerequisite."
        activities.append(
            {
                "concept_id": concept_id,
                "title": concept["title"],
                "objective": concept["description"],
                "reason": reason,
                "resource_id": resource_id,
                "resource_title": resource["title"],
                "practice_question_ids": questions_by_concept[concept_id],
                "status": evidence.status,
                "accuracy": evidence.accuracy,
                "is_recommended": evidence.status != "DEMONSTRATED",
            }
        )
    return {
        "target_concept_id": target_id,
        "target_title": by_id[target_id]["title"],
        "activities": activities,
        "limitation": "Path ordering follows the illustrative prerequisite graph; educator review is required before instructional use.",
    }
