# Initial decision log

## D-001 — Product working name: ProofPath

**Date:** 25 December 2026  
**Decision:** Use ProofPath as the working product name and `proofpath-edtech-sprint` as the proposed repository slug.  
**Reason:** Communicates a learning pathway with evidence of progression.  
**Caveat:** This is not a trademark, domain or global GitHub-name clearance. Check before public launch.

## D-002 — Focus on secondary mathematics

**Date:** 25 December 2026  
**Decision:** Restrict MVP to Algebra → Functions → Quadratic Functions.  
**Reason:** Makes the diagnostic and prerequisite reasoning demonstrable within the hackathon timeframe.  
**Trade-off:** Less breadth; greater depth and more reliable demo.

## D-003 — B2B tutoring-centre beachhead

**Date:** 25 December 2026  
**Decision:** Position independent tutoring centres as the first target customer.  
**Reason:** Clear buyer and operator, tightly scoped workflow and alignment with existing education-sector experience.  
**Caveat:** Willingness to pay remains unvalidated.

## D-004 — Deterministic mastery/evidence boundary

**Date:** 25 December 2026  
**Decision:** The LLM may explain, hint and suggest; only assessment logic or an explicitly recorded teacher action may update authoritative evidence state.  
**Reason:** Prevents generated prose from being mistaken for demonstrated learning.

## D-005 — Synthetic demo data

**Date:** 25 December 2026  
**Decision:** Use synthetic student profiles and clearly labelled sample results in the hackathon demo.  
**Reason:** Avoids unnecessary student privacy risk and avoids presenting illustrative outcomes as validated evidence.

## D-006 — Small, explicit architecture

**Date:** 25 December 2026  
**Decision:** Start with React/TypeScript, FastAPI, a small graph engine and SQLite; use LLM calls as optional adapters.  
**Reason:** Minimises deployment and integration risk.  
**Revisit:** If implementation evidence shows a simpler or more suitable stack is already present in a selected source repository.

## D-007 — Reuse via provenance, not wholesale merge

**Date:** 25 December 2026  
**Decision:** Keep original portfolio repositories intact and integrate selected modules/patterns with explicit attribution.  
**Reason:** Preserves provenance and reduces rushed dependency/licensing mistakes.
