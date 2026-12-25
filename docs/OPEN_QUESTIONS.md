# Open questions, assumptions and risks

## Questions for the organiser

### 1. Remote participation and physical attendance — high priority

Event metadata reports Ho Chi Minh City, Vietnam and `online: false`. The formal rules retrieved do not expressly say that every participant must attend physically.

Ask: **Can an eligible international participant based in Serbia submit and be judged remotely, or is physical attendance in Ho Chi Minh City mandatory for submission, judging or prize eligibility?**

### 2. Actual judging rubric — high priority

Formal rules list Innovation and originality, Technical implementation, Market potential and scalability, Business model and revenue potential, and Product demonstration and pitch quality. The structured judging configuration returned only Entertainment (scale 1–5).

Ask: **Which rubric will judges actually use, and are numerical weights or track criteria available?**

### 3. Pre-existing code and prototypes — high priority

The rules require attribution of third-party tools/resources/libraries and prohibit plagiarism, but do not clearly explain treatment of pre-existing personal open-source work.

Ask: **May participants build a new hackathon-specific product using their own pre-existing public open-source foundations, provided new work is clearly identified and all upstream/third-party sources are attributed?**

### 4. Pitch deck upload

Formal rules require a pitch deck, but the structured submission endpoint returned no custom fields and no separate deck upload configuration.

Ask: **Should the deck be attached as a project gallery/document link, included in the project description, or submitted through another channel?**

### 5. Demo video format

The structured submission configuration says video is required, but the retrieved event-specific data does not establish the accepted platform, visibility or duration.

Ask: **Which video platforms, visibility settings and duration limits are accepted?**

## Product assumptions to validate

- Independent tutoring centres are the best first buyer.
- Tutors value concept-level diagnosis and intervention suggestions enough to pay.
- A small prerequisite graph improves the usefulness and explainability of learning recommendations.
- Teachers want evidence and human review rather than an opaque mastery score.
- Institutions will consider a recurring subscription if the product reduces tutor planning effort or improves service differentiation.

These are hypotheses, not research findings.

## Technical risks

| Risk | Mitigation |
|---|---|
| Curriculum graph is incomplete or wrong | Curate a deliberately small graph; human review and source/version metadata. |
| LLM produces unsupported explanations | Retrieve only approved resources, validate citations, abstain when unsupported. |
| LLM fabricates mastery | LLM cannot write authoritative assessment/evidence state. |
| Synthetic demo implies real outcomes | Label all demo data synthetic; do not claim learning efficacy. |
| API/model unavailable during demo | Deterministic no-key core and fallback response path. |
| Scope exceeds deadline | Freeze domain and screens; prioritise end-to-end path. |
| Licensing or upstream attribution error | Review each source before copying; track exact commit and notices. |
| Student privacy risk | No real student records in demo, fixtures, logs or public repo. |
| Attendance makes participation impractical | Obtain organiser answer before investing further. |

## Assumption register

| ID | Statement | Status | Evidence needed |
|---|---|---|---|
| A-01 | ProofPath is an appropriate product direction for the event. | Working hypothesis | Organiser clarification and user/customer feedback. |
| A-02 | Serbia is not in the event's excluded country list. | Confirmed in structured eligibility snapshot | Re-check live rules at submission. |
| A-03 | Remote submission from Serbia is permitted. | Unresolved | Written organiser confirmation. |
| A-04 | The five formal criteria are the judging rubric. | Unresolved due endpoint mismatch | Written organiser confirmation. |
| A-05 | Prior personal open-source code may be reused. | Not expressly prohibited in retrieved text; clarification needed | Written organiser confirmation and licence review. |
| A-06 | Tutoring centres will pay for the proposed workflow. | Commercial hypothesis | Interviews and pricing tests. |
| A-07 | ProofPath improves learning outcomes. | Not established | Proper supervised evaluation/study. |
