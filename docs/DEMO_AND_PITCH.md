# Demo and pitch plan

## Primary guided demonstration: Alex

The landing page includes **Play Alex's story**. This is the recommended judge-facing demonstration. It resets the synthetic demo learner, submits a fixed eight-question baseline diagnostic, calls the curriculum-grounded tutor, records an educator's acceptance of the recommended path, submits a distinct eight-question follow-up assessment, then refreshes the dashboard from stored API records.

**Disclose the scenario:** Alex and every response are fictional and scripted. The run produces 2/8 on the baseline, 8/8 on the follow-up, 16 answer observations and 63% rounded aggregate observed accuracy. These figures demonstrate application behaviour only. The question sets are not a validated equivalent-form instrument, and the results are not evidence of learning gain, durable mastery or educational efficacy. The concept demonstration statuses use illustrative prototype thresholds.

See [the full synthetic journey and reproduction notes](SYNTHETIC_STUDENT_JOURNEY.md) and [the three-minute narration](PITCH_NARRATIVE.md).


## Demo objective

Show judges one complete, understandable learning journey in about three minutes. The application, not the slide deck, should carry the demonstration.

## Three-minute demo script

| Time | What to show | Narration objective |
|---|---|---|
| 0:00–0:20 | Student dashboard and target: quadratic functions | Introduce a learner who is struggling with a specific topic. |
| 0:20–0:50 | Diagnostic assessment and submitted answers | Show that the system collects actual evidence, not just a chat prompt. |
| 0:50–1:15 | Knowledge graph and prerequisite gap | Explain that algebraic manipulation is an upstream concept connected to the target. |
| 1:15–1:45 | Personalised path and grounded tutor | Show why the next activity was selected and the curriculum source behind the explanation. |
| 1:45–2:15 | Practice and follow-up assessment | Demonstrate a second measurement, not merely another generated explanation. |
| 2:15–2:40 | Teacher dashboard | Show evidence, uncertainty and suggested intervention. |
| 2:40–3:00 | Business slide | State who pays, what is sold and why this workflow can scale. |

Use only synthetic learner data in the recorded demo. Label the profile and results as synthetic.

## Pitch deck outline (8–10 slides)

1. **Title:** ProofPath — Evidence-backed adaptive learning.
2. **Problem:** gap between answering questions and diagnosing prerequisite learning needs.
3. **User and customer:** tutoring-centre buyer, tutor operator, student end user.
4. **Product:** end-to-end workflow with one screenshot per stage.
5. **Live proof:** diagnostic → gap → path → tutor → reassessment → teacher evidence.
6. **Technology and trust:** knowledge graph, deterministic assessment, grounded retrieval, human review.
7. **Market and competition:** initial beachhead and category positioning; distinguish researched facts from hypotheses.
8. **Business model:** institutional subscription logic and optional curriculum intelligence.
9. **Validation and roadmap:** tests completed, limitations, customer discovery plan and next milestones.
10. **Team/why us and ask:** education-sector experience and relevant engineering foundations; specify what support would accelerate the product.

## Demo reliability checklist

- Rehearse from a clean browser session.
- Seed synthetic data deterministically.
- Ensure all core screens work without an external model key.
- Have a deterministic tutor fallback if provider access or rate limits fail.
- Keep the demo URL and a local Docker fallback ready.
- Remove all secrets and private account identifiers from logs and screenshots.
- Record a separate screen capture; do not rely on a live video call.
- Make sure every source citation shown in the tutor exists in the bundled curriculum corpus.
- Keep the video public and use a platform accepted by the event submission form; confirm accepted platform if unclear.
