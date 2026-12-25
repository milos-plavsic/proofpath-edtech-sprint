# Product strategy: ProofPath

## One-sentence proposition

**ProofPath helps tutoring centres and schools identify why learners are stuck, prescribe a personalised sequence of prerequisite learning, and show teachers what evidence supports each progress decision.**

## Problem statement

An AI chatbot can generate an explanation without knowing whether the learner has the prerequisite knowledge to understand it. A conventional content platform can distribute lessons without diagnosing the conceptual reason a student is struggling. Educators need a way to connect diagnosis, targeted instruction, reassessment and intervention.

ProofPath focuses on this connected learning loop rather than treating chat as the product.

## Initial users and buyer

- **Primary buyer:** owner or academic director of an independent tutoring centre.
- **Daily operator:** tutor/teacher who needs to diagnose learning gaps and plan interventions.
- **End user:** secondary-school student.
- **Secondary stakeholder:** parent/guardian who needs a clear, non-technical progress summary.
- **Later market:** private schools and education providers with existing learning-management systems.

Start with tutoring centres because the workflow is focused, the buyer is identifiable, and an education-service context can support practical product discovery. Do not claim customer adoption or signed pilots until they exist.

## Initial learning domain

Secondary-school mathematics, restricted for the MVP to:

`Algebraic manipulation → Functions → Quadratic functions`

The concept graph should be small, curated and reviewable. It should not claim to represent a complete national curriculum. Curriculum source, version, author/reviewer and licence should be recorded for every imported content unit.

## Core user journey

1. Tutor creates a synthetic or consented learner profile and selects a mathematics unit.
2. Learner completes a short diagnostic assessment.
3. Each question maps to one or more concepts and, where useful, a misconception tag.
4. A deterministic diagnostic service summarises observed responses and identifies candidate gaps.
5. A prerequisite graph traces which concepts may block the target concept.
6. The path planner proposes a sequence of lessons and practice items.
7. The tutor explains concepts with source-grounded AI assistance and targeted hints.
8. Learner completes a follow-up assessment using different but comparable items.
9. A deterministic rule records new evidence; the LLM cannot directly mark mastery.
10. Teacher dashboard displays evidence, uncertainty and suggested interventions.

## Differentiation

- **Prerequisite reasoning:** identifies upstream concepts that could explain a failure on a downstream concept.
- **Evidence-based progress:** progress is tied to assessment observations, not conversational confidence or time spent.
- **Grounded tutoring:** explanations cite approved learning resources and can abstain when the curriculum evidence is insufficient.
- **Teacher-in-the-loop:** teachers can inspect, accept or override recommendations with a recorded reason.
- **Curriculum quality layer:** later versions can include coverage, version drift, terminology and content-quality evidence.

This is a product hypothesis and must be tested against educators and existing alternatives. Do not claim that the combination is unique in the global market without competitor research.

## Value proposition by stakeholder

| Stakeholder | Proposed value |
|---|---|
| Student | A clearer next step and practice focused on a diagnosed gap. |
| Tutor | Less manual diagnosis and a more structured intervention plan. |
| Centre owner | A consistent learning workflow and a possible way to differentiate tutoring services. |
| Parent | An understandable explanation of progress and remaining gaps, with evidence. |

## Success measures for an MVP evaluation

Measure product behaviour before claiming educational impact:

- Diagnostic completion rate.
- Percentage of diagnostic questions mapped to concepts.
- Whether generated paths respect prerequisite dependencies.
- Tutor acceptance/edit/rejection rate for suggested paths.
- Citation coverage and unsupported-answer/abstention rate.
- Follow-up assessment completion rate.
- Change in performance on comparable pre/post concept items (reported descriptively, with sample size and limitations).
- Time required by a tutor to produce an intervention plan, compared with their own baseline if measured.

A small hackathon demo is not a statistically valid efficacy study. Avoid causal claims such as “improves grades by X%” unless a suitable study supports them.

## Product principles

1. **Assessment is not diagnosis by itself:** interpret responses in relation to concept mappings and prerequisites.
2. **AI proposes; deterministic services record:** an LLM may explain or suggest but cannot silently alter the authoritative learner mastery state.
3. **Evidence before confidence:** show source passages and assessment observations; abstain when evidence is inadequate.
4. **Teacher remains accountable:** the system provides support, not consequential automated decisions.
5. **Privacy by design:** synthetic records for the hackathon; minimal personal data; no sensitive learner data in logs or public fixtures.
6. **Honest claims:** clearly distinguish prototype capabilities, assumptions, benchmark results and externally validated outcomes.
