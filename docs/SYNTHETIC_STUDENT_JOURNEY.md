# Synthetic student journey: Alex

> **Disclosure:** Alex is fictional. Every response in this guided walkthrough is scripted synthetic data. It is a product demonstration, not a student case study, pilot result, learning-outcome evaluation or evidence of educational efficacy.

## The learner story

Alex is a fictional secondary-school learner whose goal is to understand quadratic functions. The product does not assume that a weak answer on quadratics is an isolated problem. It checks four connected concepts in the prototype curriculum:

1. Algebraic expressions
2. Linear equations
3. Functions
4. Quadratic functions

The prerequisite graph connects earlier concepts to later ones. The sequence and all thresholds are prototype rules, not a validated curriculum map or psychometric instrument.

## Guided walkthrough

Use **Play Alex's story** on the ProofPath landing page. The button runs a repeatable scenario through the same APIs used by the interactive workspace.

| Stage | What the application does | Scripted evidence |
|---|---|---|
| Baseline | Starts an eight-question diagnostic, two questions per concept | 2/8 correct |
| Explain | Requests a hint for why 3x and 4 cannot be combined | Tutor returns an approved algebra resource reference |
| Plan | Records educator acceptance of the prerequisite-ordered learning path | Review decision: accepted |
| Follow-up | Starts a separate eight-question follow-up assessment | 8/8 correct |
| Inspect | Reloads the dashboard from the stored observations | 2 sessions, 16 observations, 10/16 correct overall, 63% rounded observed accuracy |

The follow-up questions are a different set of items. They are not a validated equivalent test form, so the before/after figures must not be presented as measured learning gain.

## What the dashboard shows

Under the current illustrative prototype evidence rule:
- Algebraic expressions: developing
- Linear equations: developing
- Functions: demonstrated
- Quadratic functions: developing

One of four concepts meets the prototype's demonstration rule in this scripted run. This is a classification emitted by the current heuristic, not proof of durable mastery.

## Reproducibility

The scenario can be reproduced in an isolated test client:

    python -m pytest -q tests/test_guided_story.py

The real-browser CI run clicks the in-app button, waits for the live workflow to finish, verifies the metrics, checks that a tutor source card and educator review are visible, captures a full-page screenshot, and confirms that the demo reset clears only the demo learner.

## Presenter guidance

Narrate the evidence chain, not an AI miracle:
- The first diagnostic tells us where the current answers are weak.
- The prerequisite graph makes the proposed next step explainable.
- The tutor references approved material and can abstain when support is missing.
- An educator reviews the recommended path.
- A distinct follow-up assessment creates new observations.
- The dashboard refreshes from recorded answers.

Avoid claiming improved grades, increased retention, validated mastery, causal impact, school readiness, or customer traction. Those require real-world research and validation.
