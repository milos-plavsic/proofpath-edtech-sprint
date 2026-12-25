# Repository publishing and contribution workflow

The public GitHub repository has been created at:

- https://github.com/milos-plavsic/proofpath-edtech-sprint

The initial strategy/research pack is being published to the `main` branch. The local package remains available as `proofpath-edtech-sprint.zip`.

## Repository conventions

- Keep this repository focused on the ProofPath product and the Agora EdTech Sprint submission.
- Preserve upstream repositories as separate projects; integrate components through documented dependencies or reviewed copies, not indiscriminate code duplication.
- Before copying or modifying third-party or existing project code, record its source, licence, attribution obligations, compatibility, and any local modifications.
- Keep synthetic demo learner data clearly labelled. Never commit real student records, credentials, API keys, or private operational data.
- Separate confirmed hackathon facts from assumptions and recommendations. Update `docs/HACKATHON_RULES.md`, `docs/OPEN_QUESTIONS.md`, and `research/SOURCES.md` when organisers provide clarification.
- Record meaningful architectural and scope changes in `docs/DECISIONS.md`.

## First implementation milestone

Implement the smallest vertical slice that proves the product thesis: diagnostic assessment → concept/prerequisite gap explanation → learning path → grounded tutor → follow-up assessment → teacher evidence view.

## Local development

Clone the repository and use the setup instructions added alongside the first application implementation. This research-only baseline intentionally does not prescribe an application command before the framework and project structure are committed.
