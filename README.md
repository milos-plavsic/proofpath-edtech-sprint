# ProofPath — Evidence-backed adaptive learning

> **Working title for the Agora EdTech Sprint (HCM).** An AI-native learning platform that diagnoses prerequisite gaps, builds personalised learning pathways, and tracks demonstrated concept mastery with reviewable evidence.

**Status:** strategy/research package; implementation has not started in this repository.  
**Hackathon:** [Agora EdTech Sprint (HCM)](https://agora-edtech-sprint-hcm.devpost.com/) · [Official rules](https://agora-edtech-sprint-hcm.devpost.com/rules)  
**Repository:** [milos-plavsic/proofpath-edtech-sprint](https://github.com/milos-plavsic/proofpath-edtech-sprint)  
**Research snapshot:** 25 December 2026 (official Devpost data retrieved 25 December 2026).

## The product thesis

Most AI tutors optimise for producing a plausible explanation. ProofPath is designed around a different outcome: **help a learner progress through prerequisite concepts, and show what evidence supports that progress.**

For a focused MVP, ProofPath will cover a single secondary-school mathematics journey:

`Algebra → Functions → Quadratic functions`

A learner completes a short diagnostic assessment; the system maps incorrect or uncertain responses to concepts and prerequisites; it proposes a learning path; a grounded tutor provides explanations and practice; a follow-up assessment records new evidence; and a teacher view summarises progress and suggested interventions.

## Why this project is credible

The project strategy is based on a synthesis of the creator's public GitHub portfolio and education-sector experience. The most relevant foundations are:

- [knowledge-graph-tutor](https://github.com/milos-plavsic/knowledge-graph-tutor) — prerequisite graph reasoning, stepwise explanations and adaptive hints.
- [personalized-learning-path-agent](https://github.com/milos-plavsic/personalized-learning-path-agent) — goal-based skill profiles, gap analysis and adaptive roadmaps.
- [eii-open-learning-observatory](https://github.com/milos-plavsic/eii-open-learning-observatory) — curriculum quality evidence, provenance and human-reviewed semantic evaluation.
- [agentic-sota-examples](https://github.com/milos-plavsic/agentic-sota-examples) — reusable agent orchestration, evaluation, human review and cost-quality routing patterns.
- [ai-basics-glassbox](https://github.com/milos-plavsic/ai-basics-glassbox) — transparent retrieval and abstention teaching patterns.

See [Portfolio and reuse map](docs/PORTFOLIO_REUSE_MAP.md). No code has been copied into this repository yet. Reuse decisions must follow an explicit source, licence, ownership and compatibility review.

## Initial MVP

1. Student onboarding for one mathematics unit.
2. Diagnostic quiz with every item mapped to one or more concepts.
3. Prerequisite knowledge graph and an explainable gap report.
4. Personalised sequence of learning activities.
5. Curriculum-grounded tutor with citations to approved lesson material.
6. Follow-up quiz and a transparent mastery-evidence update.
7. Teacher dashboard with progress, remaining gaps and intervention suggestions.

The live demo should use synthetic learner profiles and clearly labelled sample curriculum material. It must not imply that synthetic results prove real-world learning gains.

## Documentation map

| Document | Purpose |
|---|---|
| [Hackathon rules and facts](docs/HACKATHON_RULES.md) | Official eligibility, deadlines, prizes, requirements and discrepancies |
| [Product strategy](docs/PRODUCT_STRATEGY.md) | Problem, users, value proposition and differentiation |
| [MVP scope and acceptance criteria](docs/MVP_SCOPE.md) | Buildable scope, demo journey and completion conditions |
| [Technical architecture](docs/ARCHITECTURE.md) | Proposed components, data flow and trust boundaries |
| [Portfolio reuse map](docs/PORTFOLIO_REUSE_MAP.md) | Relevant public repositories and reuse cautions |
| [Business model](docs/BUSINESS_MODEL.md) | Customer, packaging, monetisation and validation hypotheses |
| [Demo and pitch plan](docs/DEMO_AND_PITCH.md) | Three-minute demo narrative and pitch-deck outline |
| [Execution plan](docs/EXECUTION_PLAN.md) | Deadline-driven build plan and checklist |
| [Open questions and risks](docs/OPEN_QUESTIONS.md) | Organiser clarifications and unresolved assumptions |
| [Decision log](docs/DECISIONS.md) | Initial architecture and product decisions |
| [Research sources](research/SOURCES.md) | Source register and evidence boundaries |

## Current status and important caveats

- This repository currently contains planning and research documents only.
- The official rules list five judging dimensions, but the structured Devpost judging endpoint returned only `Entertainment` on a 1–5 scale. Treat this as an unresolved configuration discrepancy, not as a confirmed replacement rubric.
- The event metadata identifies Ho Chi Minh City and `online: false`; physical attendance and remote-participation rules need organiser confirmation.
- The submission deadline is 28 December 2026 at 22:00 UTC, which is 23:00 in Serbia (CET).
- The configured submission requirements say a demo video is required; a project description and source/repository link are required by the formal rules. The pitch deck is required in the formal rules even though it is not represented as a separate configured upload field.
- No customer traction, validated learning improvements, production certification or formal competitor research is claimed.

## Next step

Resolve the questions in [Open questions and risks](docs/OPEN_QUESTIONS.md), then implement the thin end-to-end MVP before expanding scope.
