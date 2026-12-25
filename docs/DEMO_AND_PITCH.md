# Demo and pitch plan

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
