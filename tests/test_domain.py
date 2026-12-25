from copy import deepcopy

import pytest

from app.domain import (
    CurriculumError,
    build_gap_report,
    build_learning_path,
    evidence_for_concept,
    normalise_answer,
    prerequisite_closure,
    topological_order,
    validate_curriculum,
)


def observation(assessment_id, question_id, concept_id, is_correct):
    return {
        "assessment_id": assessment_id,
        "question_id": question_id,
        "concept_id": concept_id,
        "is_correct": is_correct,
    }


def test_curriculum_is_valid(curriculum):
    validate_curriculum(curriculum)


def test_topological_order_places_prerequisites_first(curriculum):
    order = topological_order(curriculum["concepts"])
    positions = {item: index for index, item in enumerate(order)}
    for concept in curriculum["concepts"]:
        for prerequisite in concept["prerequisites"]:
            assert positions[prerequisite] < positions[concept["id"]]


def test_cycle_fails_closed(curriculum):
    broken = deepcopy(curriculum)
    broken["concepts"][0]["prerequisites"] = ["quadratic-functions"]
    with pytest.raises(CurriculumError, match="cycle"):
        validate_curriculum(broken)


def test_unknown_prerequisite_fails_closed(curriculum):
    broken = deepcopy(curriculum)
    broken["concepts"][0]["prerequisites"] = ["missing-concept"]
    with pytest.raises(CurriculumError, match="unknown prerequisite"):
        validate_curriculum(broken)


def test_duplicate_concept_id_is_rejected(curriculum):
    broken = deepcopy(curriculum)
    broken["concepts"].append(deepcopy(broken["concepts"][0]))
    with pytest.raises(CurriculumError, match="duplicate concept"):
        validate_curriculum(broken)


def test_prerequisite_closure_is_stable(curriculum):
    assert prerequisite_closure("quadratic-functions", curriculum["concepts"]) == [
        "algebraic-expressions", "linear-equations", "functions", "quadratic-functions"
    ]


def test_unknown_target_rejected(curriculum):
    with pytest.raises(KeyError):
        prerequisite_closure("unknown", curriculum["concepts"])


def test_normalise_answers_handles_whitespace_and_superscript():
    assert normalise_answer(" 5x - 4 ") == "5x-4"
    assert normalise_answer("x² + 5x + 4") == "x^2+5x+4"


def test_no_evidence_is_not_assessed():
    evidence = evidence_for_concept("functions", [])
    assert evidence.status == "NOT_ASSESSED"
    assert evidence.accuracy is None


def test_low_accuracy_is_needs_support():
    evidence = evidence_for_concept(
        "functions", [observation("a1", "f1", "functions", False), observation("a1", "f2", "functions", False)]
    )
    assert evidence.status == "NEEDS_SUPPORT"
    assert evidence.accuracy == 0


def test_one_session_cannot_demonstrate_even_with_full_accuracy():
    evidence = evidence_for_concept(
        "functions", [observation("a1", "f1", "functions", True), observation("a1", "f2", "functions", True)]
    )
    assert evidence.status == "DEVELOPING"


def test_two_sessions_but_too_few_observations_cannot_demonstrate():
    evidence = evidence_for_concept(
        "functions", [observation("a1", "f1", "functions", True), observation("a2", "f2", "functions", True)]
    )
    assert evidence.status == "DEVELOPING"


def test_evidence_threshold_requires_two_sessions_three_answers_two_questions_and_80_percent():
    evidence = evidence_for_concept(
        "functions",
        [
            observation("a1", "f1", "functions", True),
            observation("a1", "f2", "functions", True),
            observation("a2", "f1", "functions", True),
        ],
    )
    assert evidence.status == "DEMONSTRATED"
    assert evidence.accuracy == 1.0


def test_three_of_four_observations_does_not_meet_80_percent_threshold():
    evidence = evidence_for_concept(
        "functions",
        [
            observation("a1", "f1", "functions", True),
            observation("a1", "f2", "functions", True),
            observation("a2", "f1", "functions", True),
            observation("a2", "f2", "functions", False),
        ],
    )
    assert evidence.status == "DEVELOPING"
