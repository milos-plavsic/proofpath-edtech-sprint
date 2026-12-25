# GitHub portfolio audit and reuse map

## Scope and method

A connected GitHub account inventory returned 33 public repositories under `milos-plavsic`. README files were inspected for the most relevant education, ML, agentic and infrastructure projects. This is a portfolio-level review, **not** a complete source-code, dependency, licence or security audit of all 33 repositories.

The repository visibility and README descriptions were obtained from the connected GitHub integration. Before copying or vendoring any code, inspect the exact repository state, commit, `LICENSE`, dependency licences, upstream provenance, contribution history and compatibility. A repository appearing under the account does not, by itself, establish authorship or ownership of all its content.

## High-relevance foundations

### 1. knowledge-graph-tutor

https://github.com/milos-plavsic/knowledge-graph-tutor

README describes an interactive tutor combining a STEM prerequisite graph with LLM guidance. Features include query-to-subgraph retrieval, path scoring, stepwise explanations, contradiction detection, learner-state-aware hints and a vis-network graph UI. The bundled graph is described as a simplified illustrative secondary STEM progression, not a validated full curriculum.

**Reuse candidate:** concept/edge representation, subgraph retrieval, path ranking, tutor explanation flow and graph UI patterns.  
**Check before reuse:** current implementation completeness, API contracts, question-to-concept evidence mapping, licence, tests and graph data provenance.

### 2. personalized-learning-path-agent

https://github.com/milos-plavsic/personalized-learning-path-agent

README describes goal intake, prerequisite mapping, gap analysis, weekly learning-roadmap generation, progress-aware updates and time-to-mastery estimates. Its cohort-risk summary uses the UCI Student Performance dataset and a Random Forest; its README states G1/G2 are not used in that risk model.

**Reuse candidate:** learner goals, roadmap generation, feedback loop and API structure.  
**Check before reuse:** whether the current demo path is deterministic, how risk and mastery are defined, dataset licence/attribution and whether the model is appropriate for the new use. Do not turn a cohort model into high-stakes individual student profiling.

### 3. eii-open-learning-observatory

https://github.com/milos-plavsic/eii-open-learning-observatory

README describes an education-content evidence and quality layer with curriculum coverage, multilingual alignment, tutor safety evidence, privacy-preserving aggregate signals and offline/private deployment concepts. Its README identifies the public release as alpha, states that semantic judgments need an operator-supplied model and qualified human review, and says independent validation on a genuine Petlja export and production certification remain outstanding.

**Reuse candidate:** deterministic extraction, provenance, curriculum coverage, report/evidence packaging and content-quality review workflow.  
**Check before reuse:** release/branch choice, supported importers, licence, semantic evaluator setup, limitations and current validation evidence. Avoid production-certification claims.

### 4. agentic-sota-examples

https://github.com/milos-plavsic/agentic-sota-examples

README describes eight LangGraph examples: eval-gated retry, multi-agent debate/judge, human-in-the-loop review, adaptive RAG depth, observability, guardrail policy, prompt-policy tuning and cost-quality model routing. It includes common orchestration/evaluation/trace patterns.

**Reuse candidate:** structured workflow, human review, run traces, eval gating and budget-aware model routing.  
**Check before reuse:** select one or two patterns only; avoid an unnecessarily large multi-agent system. Validate current CI and runtime dependencies.

### 5. ai-basics-glassbox

https://github.com/milos-plavsic/ai-basics-glassbox

README describes a deterministic, client-side RAG teaching simulation. It intentionally does not call an LLM, use embeddings or verify semantic entailment. It demonstrates chunking, lexical retrieval, prompt assembly, source inspection and abstention concepts.

**Reuse candidate:** evidence-inspection UX, retrieval diagnostics and user education about the limits of citations.  
**Check before reuse:** do not present the current lexical simulation as production semantic RAG or a hallucination detector.

## Other relevant projects

| Repository | README-level relevance | Proposed use |
|---|---|---|
| [education-nn-predictor](https://github.com/milos-plavsic/education-nn-predictor) | PyTorch MLP predicting UCI mathematics final grade (G3) from earlier/survey attributes. | Optional offline analytics experiment; not core mastery logic. |
| [agentic-ml-pipeline](https://github.com/milos-plavsic/agentic-ml-pipeline) | Dataset profiling, model routing, training, evaluation, SHAP and model cards; default UCI student-math data. | Reproducible analytics/evaluation patterns. |
| [tabular-ensemble-arena](https://github.com/milos-plavsic/tabular-ensemble-arena) | Random Forest, XGBoost and CatBoost comparison. | Optional model-comparison baseline. |
| [categorical-boost-lab](https://github.com/milos-plavsic/categorical-boost-lab) | Mixed categorical/numeric model experiments. | Optional analytics experimentation. |
| [langgraph-research-analyst](https://github.com/milos-plavsic/langgraph-research-analyst) | Research decomposition, corpus/web evidence merge, critic and review loop. | Curriculum research/content sourcing helper, not learner-facing runtime. |
| [enterprise-rag-system](https://github.com/milos-plavsic/enterprise-rag-system) | Permission-aware retrieval prototype, auth, bounded uploads, evidence responses and optional LLM synthesis. README says experimental and not production-certified. | Security/retrieval patterns only after review; do not import prototype claims wholesale. |
| [exelearning](https://github.com/milos-plavsic/exelearning) | eXeLearning open-source educational content authoring project. README identifies upstream project and AGPL licensing. | Potential content interoperability; verify fork/upstream status and comply with AGPL before code reuse or distribution. |
| [h5p-audio](https://github.com/milos-plavsic/h5p-audio) | H5P audio player library; README states MIT license. | Possible audio lesson integration; check H5P runtime compatibility and copyright notices. |
| [h5p-php-library](https://github.com/milos-plavsic/h5p-php-library) | H5P library ecosystem. | Integration research only; inspect exact licence and upstream provenance. |
| [EuroEval](https://github.com/milos-plavsic/EuroEval) | European language-model benchmark project. | Potential evaluation inspiration for multilingual output; verify actual fork/contribution status and benchmark licence. |
| [recallops](https://github.com/milos-plavsic/recallops) | Human authority, reviewable evidence and policy-bounded agent workflow. | Borrow human-approval and evidence lifecycle patterns selectively. |
| [continuum](https://github.com/milos-plavsic/continuum) | Governed continuity and agent succession. | Not needed for MVP; potential future agent governance pattern. |
| [lineage-guard](https://github.com/milos-plavsic/lineage-guard) | Data lineage, evidence chain and governed approvals. | Provenance and review ideas for curriculum content. |
| [paid-call-ledger](https://github.com/milos-plavsic/paid-call-ledger) | Accountable paid-model calls, reservation/settlement and tamper-evident log. | Later cost accounting; probably too much for hackathon MVP. |
| [aiconnect](https://github.com/milos-plavsic/aiconnect) | Website AI integration SDK. README describes TensorPass/AI Connect product. | Potential distribution/integration experiment only; verify project ownership, API terms and dependencies. |
| [ml-core](https://github.com/milos-plavsic/ml-core) | Shared ML utilities (README not fully audited in this pass). | Inspect only if needed. |
| [agent-core](https://github.com/milos-plavsic/agent-core) | Shared agent utilities (README not fully audited in this pass). | Inspect only if needed. |
| [datahub](https://github.com/milos-plavsic/datahub) | DataHub repository present in account inventory. | Not an MVP dependency; confirm upstream/fork status before any use. |

## Full public repository inventory

All 33 public repositories returned by the connected GitHub account inventory at research time:

1. [langgraph-research-analyst](https://github.com/milos-plavsic/langgraph-research-analyst)
2. [agentic-ml-pipeline](https://github.com/milos-plavsic/agentic-ml-pipeline)
3. [knowledge-graph-tutor](https://github.com/milos-plavsic/knowledge-graph-tutor)
4. [autonomous-refactor-agent](https://github.com/milos-plavsic/autonomous-refactor-agent)
5. [ai-incident-response-copilot](https://github.com/milos-plavsic/ai-incident-response-copilot)
6. [market-intel-multi-agent-terminal](https://github.com/milos-plavsic/market-intel-multi-agent-terminal)
7. [personalized-learning-path-agent](https://github.com/milos-plavsic/personalized-learning-path-agent)
8. [tabular-ensemble-arena](https://github.com/milos-plavsic/tabular-ensemble-arena)
9. [categorical-boost-lab](https://github.com/milos-plavsic/categorical-boost-lab)
10. [education-nn-predictor](https://github.com/milos-plavsic/education-nn-predictor)
11. [agentic-sota-examples](https://github.com/milos-plavsic/agentic-sota-examples)
12. [enterprise-rag-system](https://github.com/milos-plavsic/enterprise-rag-system)
13. [ml-core](https://github.com/milos-plavsic/ml-core)
14. [agent-core](https://github.com/milos-plavsic/agent-core)
15. [Django-Api-for-Fuel-Optimization](https://github.com/milos-plavsic/Django-Api-for-Fuel-Optimization)
16. [recallops](https://github.com/milos-plavsic/recallops)
17. [lineage-guard](https://github.com/milos-plavsic/lineage-guard)
18. [datahub](https://github.com/milos-plavsic/datahub)
19. [cockroachdb-skills](https://github.com/milos-plavsic/cockroachdb-skills)
20. [exelearning](https://github.com/milos-plavsic/exelearning)
21. [continuum](https://github.com/milos-plavsic/continuum)
22. [security-insights](https://github.com/milos-plavsic/security-insights)
23. [eii-open-learning-observatory](https://github.com/milos-plavsic/eii-open-learning-observatory)
24. [EuroEval](https://github.com/milos-plavsic/EuroEval)
25. [h5p-php-library](https://github.com/milos-plavsic/h5p-php-library)
26. [archify](https://github.com/milos-plavsic/archify)
27. [h5p-audio](https://github.com/milos-plavsic/h5p-audio)
28. [rest-api-profil-lint-processor](https://github.com/milos-plavsic/rest-api-profil-lint-processor)
29. [ai-basics-glassbox](https://github.com/milos-plavsic/ai-basics-glassbox)
30. [agent-continuity-conformance](https://github.com/milos-plavsic/agent-continuity-conformance)
31. [sdk-python](https://github.com/milos-plavsic/sdk-python)
32. [paid-call-ledger](https://github.com/milos-plavsic/paid-call-ledger)
33. [aiconnect](https://github.com/milos-plavsic/aiconnect)

## Reuse rules for this project

- Prefer dependency reuse or well-documented integration over copying entire repositories.
- Record source repository URL, exact commit SHA, licence, files copied/modified and required notices for every imported component.
- Never assume the GitHub account owner owns upstream code in a fork or mirror.
- Review AGPL/GPL and other reciprocal licences with care before combining, linking or distributing code.
- Preserve copyright, licence and attribution notices.
- Keep new hackathon-specific work visibly distinct from pre-existing foundations.
- Do not copy secrets, real learner records, private source, proprietary materials or unlicensed curriculum content.
