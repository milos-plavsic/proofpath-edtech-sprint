# MVP scope and acceptance criteria

## Goal

Deliver one polished, end-to-end mathematics learning journey that judges can use without reading the source code or configuring external services.

## In scope

### 1. Learner workspace

- Select the Algebra → Functions → Quadratic Functions unit.
- Display diagnostic status, identified concepts to revisit and next recommended activity.
- Complete a short diagnostic quiz and a distinct follow-up quiz.

### 2. Diagnostic assessment

- Provide a small, curated question bank with stable item IDs.
- Map every question to at least one concept.
- Record the selected answer, correctness, concept mapping and assessment attempt.
- Provide clear feedback without exposing the answer key before submission.

### 3. Knowledge graph

- Represent concepts as nodes and prerequisite relationships as directed edges.
- Validate that the graph is acyclic for the MVP curriculum, or explicitly handle cycles if any are intentionally introduced.
- Display the target concept, prerequisite chain and assessed gaps.
- Explain why an upstream concept is recommended.

### 4. Learning path

- Produce a deterministic path that respects prerequisite order.
- Include concept objective, lesson reference, practice activity and completion status.
- Explain why each activity was selected.
- Allow a tutor to accept or edit the proposed path.

### 5. Grounded tutor

- Retrieve from a small, approved curriculum corpus.
- Provide short explanation, worked example and hint mode.
- Display source title/section for material used.
- Abstain or request teacher review if no adequate source is retrieved.
- If a hosted LLM is used, keep keys server-side and make a deterministic fallback available for the demo.

### 6. Evidence and mastery

- Store assessment observations separately from generated text.
- Update concept evidence only from submitted assessment results or a teacher-confirmed action.
- Display the basis of each progress state.
- Treat “not enough evidence” as a valid state; do not force every concept into mastered/not-mastered.
- Keep any numerical thresholds configurable and labelled as prototype heuristics, not validated psychometrics.

### 7. Teacher dashboard

- Show learner progress by concept.
- Show recent assessment evidence and remaining prerequisite gaps.
- Show suggested interventions and the reason for each suggestion.
- Allow teacher confirmation or dismissal of an intervention suggestion.

## Explicitly out of scope for the hackathon MVP

- Full LMS or school information system.
- Payments, billing and subscription enforcement.
- Production multi-tenant identity and enterprise SSO.
- Full curriculum ingestion for multiple countries or school systems.
- Production parent portal and notifications.
- High-stakes student-risk prediction or automated placement decisions.
- Mobile apps, offline sync and complex LMS integrations.
- Claims of independently validated learning efficacy.

## Suggested acceptance tests

1. A fresh synthetic learner can complete the diagnostic from the browser.
2. Every diagnostic item has a valid concept mapping.
3. A known weak algebra result leads to an explainable prerequisite gap, not an arbitrary LLM-generated label.
4. The generated learning path is topologically consistent with the prerequisite graph.
5. Tutor responses show the curriculum source used.
6. When retrieval finds no suitable support, the tutor abstains or asks for review.
7. Merely reading an explanation cannot mark a concept as mastered.
8. A follow-up assessment records distinct observations and changes the evidence summary according to deterministic rules.
9. Teacher dashboard can inspect why the recommendation was made.
10. The complete demo works with synthetic data and no private API key; hosted-model functionality is optional.
11. No real student personal information or credentials appear in fixtures, logs, screenshots or the demo video.
12. README setup instructions work from a clean environment.

## Demo fixture

Create a fully synthetic student profile and a deterministic assessment scenario. Label all profile details, scores and before/after data as synthetic. The chosen scenario should demonstrate:

- a downstream problem with quadratic functions;
- evidence of a gap in algebraic manipulation;
- a graph path connecting the concepts;
- targeted practice on the upstream gap;
- a follow-up assessment;
- a revised evidence summary.

Do not tune the demo to imply that a real learner's ability changed. It is a functional workflow illustration.
