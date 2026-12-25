# API examples

Base URL: `http://127.0.0.1:8000`. These examples use synthetic learners and the local illustrative curriculum.

## Health and curriculum

    curl http://127.0.0.1:8000/api/health
    curl http://127.0.0.1:8000/api/curriculum
    curl http://127.0.0.1:8000/api/curriculum/graph

## Start diagnostic assessment

    curl -X POST http://127.0.0.1:8000/api/learners/demo-alex/assessments ^
      -H "Content-Type: application/json" ^
      -d "{"kind":"diagnostic"}"

The response includes question prompts and options but deliberately omits answer keys and explanations.

## Submit answers

    curl -X POST http://127.0.0.1:8000/api/assessments/ASSESSMENT_ID/submit ^
      -H "Content-Type: application/json" ^
      -d "{"answers":[{"question_id":"alg-expr-01","answer":"5x - 4"}]}"

All unanswered assessment items are scored incorrect when the assessment is submitted. Duplicate question IDs, foreign IDs and invalid multiple-choice choices are rejected.

## Review the learning path

    curl http://127.0.0.1:8000/api/learners/demo-alex/path

    curl -X POST http://127.0.0.1:8000/api/learners/demo-alex/path/review ^
      -H "Content-Type: application/json" ^
      -d "{"decision":"accept","note":"Reviewed by demo tutor"}"

## Ask the tutor

    curl -X POST http://127.0.0.1:8000/api/tutor/answer ^
      -H "Content-Type: application/json" ^
      -d "{"learner_id":"demo-alex","concept_id":"algebraic-expressions","question":"How do I combine like terms in algebraic expressions?","mode":"explain"}"

The response contains source metadata. If no relevant approved source is found, the tutor abstains.

## Teacher dashboard and reset

    curl http://127.0.0.1:8000/api/learners/demo-alex/dashboard
    curl -X POST http://127.0.0.1:8000/api/demo/reset

The reset affects only the reserved synthetic demo learner.
