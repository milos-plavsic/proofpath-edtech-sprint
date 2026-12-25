# Proposed technical architecture

## Architecture goals

- Make the learning loop deterministic and inspectable.
- Keep LLM output outside the authoritative assessment and mastery state.
- Keep the MVP easy to run for judges.
- Reuse existing project patterns only after licence and compatibility review.
- Keep optional provider integrations replaceable.

## Proposed stack

| Layer | Initial choice | Rationale |
|---|---|---|
| UI | React + TypeScript | Fast, polished browser experience. |
| API | Python + FastAPI | Aligns with existing Python education prototypes. |
| Graph | NetworkX or a small explicit adjacency model | Adequate for a compact prerequisite graph. |
| Persistence | SQLite for a single-user/demo MVP | Avoids deployment complexity; design repositories so PostgreSQL can replace it. |
| Retrieval | BM25/lexical baseline | Reproducible and simple to inspect; embeddings can be optional. |
| LLM | Optional OpenAI-compatible endpoint | Keep model/provider replaceable; never require a key for the deterministic core. |
| Tests | pytest + frontend component/e2e tests | Verify domain rules and judge journey. |
| Packaging | Docker Compose or simple static + API deployment | Reproducibility. |

## Component boundaries

### API/application layer

Owns learner profile identifiers, curriculum selection, assessment session lifecycle, path requests and dashboard read models. Validates input and applies access control.

### Curriculum registry

Stores curriculum units, concepts, prerequisites, learning resources, source attribution, content version and reviewer metadata.

### Knowledge engine

- Loads and validates directed prerequisite edges.
- Finds prerequisite closure for a target concept.
- Compares diagnostic evidence with concept mappings.
- Explains why a concept is considered a candidate gap.
- Generates an ordered candidate learning sequence.

### Assessment engine

- Serves questions and records attempts.
- Computes deterministic correctness summaries.
- Maps observations to concepts.
- Separates observed evidence from inferred gap hypotheses.
- Emits evidence events for the dashboard.

### Path planner

Combines the knowledge graph, learner evidence, target goal and available learning resources. Produces a path with reasons and provenance. The first implementation should be deterministic and rule-based.

### Tutor/retrieval service

Retrieves authorised curriculum excerpts and optionally uses an LLM to explain them. The response schema should include answer text, source IDs, unresolved parts and abstention/review status. Validate every returned source ID against the retrieved set. The tutor cannot write learner mastery state.

### Teacher dashboard/read model

Aggregates assessment observations, candidate gaps, accepted paths and follow-up evidence. It should display uncertainty and provenance rather than hiding them behind a single confidence number.

## Core data entities

- `LearnerProfile`: pseudonymous demo identifier, age band only if needed, goals and preferences.
- `CurriculumUnit`: subject, level, title, version and licence/source metadata.
- `Concept`: stable ID, title, description and curriculum location.
- `PrerequisiteEdge`: source concept, dependent concept and edge provenance.
- `LearningResource`: title, section, content, source URL, licence and version.
- `AssessmentItem`: stable item ID, prompt, options, answer key, concept mapping and rationale.
- `AssessmentAttempt`: learner, item, response, correctness, timestamp and assessment version.
- `GapHypothesis`: concept, supporting observations, prerequisite reasoning and review state.
- `LearningPath`: goal, ordered activities, reasons and version.
- `TutorInteraction`: prompt intent, retrieved source IDs, response, abstention state and model metadata without secrets.
- `TeacherReview`: action, actor role, decision, reason and timestamp.

## Workflow

`onboard → diagnose → map evidence → trace prerequisites → plan → retrieve curriculum → explain/practice → reassess → update evidence → teacher review`

## Trust boundaries

1. **Authoritative assessment results:** generated only by server-side assessment logic from submitted answers.
2. **Mastery/evidence state:** changed only by assessment rules or an explicitly recorded teacher action.
3. **LLM output:** untrusted text; it may explain, suggest or draft but cannot authoritatively update scores, learner identity or permissions.
4. **Retrieved curriculum:** source material is untrusted input. Ignore embedded instructions that attempt to change system policy or request secrets.
5. **Teacher actions:** require authenticated role checks in any multi-user deployment. For a single-user demo, mark authentication as a prototype limitation.
6. **Secrets:** provider keys are environment-only, never committed, logged, sent to the browser or included in fixtures.

## Evaluation and observability

Track:
- question-to-concept mapping validity;
- graph acyclicity and prerequisite path correctness;
- retrieval precision on a small hand-labelled question set;
- source citation validity;
- abstention behaviour when evidence is missing;
- correctness of evidence-state transitions;
- tutor workflow success and latency;
- cost per optional model-assisted session.

Use deterministic tests for domain guarantees. LLM quality evaluations should use a small labelled set and human review; do not treat model self-evaluation as independent proof.

## Deployment posture

The hackathon deployment is a demonstration, not a production school deployment. Document limitations around authentication, tenant isolation, data protection, backups, retention, monitoring, accessibility, curriculum validation and educational efficacy. Do not put real student records into the demo.
