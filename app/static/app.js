const DEMO_LEARNER_ID = "demo-alex";
let learner = null;
let curriculum = null;
let curriculumGraph = null;
let activeAssessment = null;

const $ = (selector) => document.querySelector(selector);

function showNotice(message, kind = "success") {
  const notice = $("#notice");
  notice.textContent = message;
  notice.className = `notice show ${kind}`;
  window.clearTimeout(showNotice.timer);
  showNotice.timer = window.setTimeout(() => { notice.className = "notice"; }, 6000);
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
  });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = typeof payload.detail === "string" ? payload.detail : `Request failed (${response.status})`;
    throw new Error(detail);
  }
  return payload;
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[char]);
}

function statusLabel(status) {
  return ({
    NOT_ASSESSED: "NOT ASSESSED",
    NEEDS_SUPPORT: "NEEDS SUPPORT",
    DEVELOPING: "DEVELOPING",
    DEMONSTRATED: "DEMONSTRATED",
  })[status] || status;
}

async function loadCurriculum() {
  [curriculum, curriculumGraph] = await Promise.all([
    api("/api/curriculum"),
    api("/api/curriculum/graph"),
  ]);
  $("#tutor-concept").innerHTML = curriculum.concepts.map((concept) =>
    `<option value="${escapeHtml(concept.id)}">${escapeHtml(concept.title)}</option>`
  ).join("");
}

async function loadDashboard() {
  const dashboard = await api(`/api/learners/${encodeURIComponent(learner.id)}/dashboard`);
  $("#learner-name").textContent = dashboard.learner.display_name;
  $("#goal-title").textContent = dashboard.target_title;
  $("#metric-sessions").textContent = dashboard.metrics.assessment_sessions;
  $("#metric-observations").textContent = dashboard.metrics.observations;
  $("#metric-accuracy").textContent = dashboard.metrics.overall_accuracy === null
    ? "—" : `${Math.round(dashboard.metrics.overall_accuracy * 100)}%`;
  $("#metric-demonstrated").textContent = `${dashboard.metrics.demonstrated_concepts}/${dashboard.metrics.concepts_in_scope}`;
  renderGraph(dashboard.concept_evidence);
  renderGaps(dashboard.concept_evidence);
  renderPath(dashboard.learning_path, dashboard.path_review);
  renderInterventions(dashboard.interventions);
  renderHistory(dashboard.assessment_history);
}

function renderGraph(evidence) {
  const evidenceById = new Map(evidence.map((item) => [item.concept_id, item]));
  const positions = {
    "algebraic-expressions": { x: 20, y: 112 },
    "linear-equations": { x: 240, y: 24 },
    "functions": { x: 460, y: 112 },
    "quadratic-functions": { x: 680, y: 24 },
  };
  const nodeWidth = 160;
  const nodeHeight = 78;
  const nodes = curriculumGraph.nodes;
  const knownPositions = new Map(nodes.map((node, index) => [
    node.id,
    positions[node.id] || { x: 20 + index * 210, y: 112 },
  ]));

  const edges = curriculumGraph.edges.map((edge) => {
    const source = knownPositions.get(edge.source);
    const target = knownPositions.get(edge.target);
    if (!source || !target) return "";
    const startX = source.x + nodeWidth;
    const startY = source.y + nodeHeight / 2;
    const endX = target.x;
    const endY = target.y + nodeHeight / 2;
    const span = nodes.findIndex((node) => node.id === edge.target)
      - nodes.findIndex((node) => node.id === edge.source);
    const controlOffset = Math.max(30, (endX - startX) * 0.35);
    const curveY = span > 2 ? 232 : null;
    const path = curveY === null
      ? `M ${startX} ${startY} C ${startX + controlOffset} ${startY}, ${endX - controlOffset} ${endY}, ${endX} ${endY}`
      : `M ${startX} ${startY} C ${startX + 90} ${curveY}, ${endX - 90} ${curveY}, ${endX} ${endY}`;
    const sourceTitle = nodes.find((node) => node.id === edge.source)?.title || edge.source;
    const targetTitle = nodes.find((node) => node.id === edge.target)?.title || edge.target;
    return `<path class="graph-edge" d="${path}"><title>${escapeHtml(sourceTitle)} is a prerequisite for ${escapeHtml(targetTitle)}</title></path>`;
  }).join("");

  const nodeMarkup = nodes.map((node) => {
    const item = evidenceById.get(node.id);
    if (!item) return "";
    const position = knownPositions.get(node.id);
    const accuracy = item.accuracy === null
      ? "No observations"
      : `${Math.round(item.accuracy * 100)}% observed accuracy`;
    return `<g class="graph-node-group" transform="translate(${position.x} ${position.y})">
      <rect class="graph-node status-${escapeHtml(item.status.toLowerCase())}" width="${nodeWidth}" height="${nodeHeight}" rx="11"></rect>
      <text class="graph-title" x="12" y="23">${escapeHtml(node.title)}</text>
      <text class="graph-status" x="12" y="45">${escapeHtml(statusLabel(item.status))}</text>
      <text class="graph-accuracy" x="12" y="63">${escapeHtml(accuracy)}</text>
    </g>`;
  }).join("");

  $("#graph").innerHTML = `<svg class="graph-svg" viewBox="0 0 860 270" role="img" aria-label="Curriculum prerequisite graph with evidence status">
    <defs><marker id="graph-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#8b9cac"></path></marker></defs>
    <g aria-label="Direct prerequisite relationships">${edges}</g>
    <g aria-label="Concept evidence status">${nodeMarkup}</g>
  </svg>`;
}

function renderGaps(evidence) {
  $("#gap-list").innerHTML = evidence.map((item) => `
    <article class="gap-item">
      <strong>${escapeHtml(item.title)}</strong>
      <span class="status-pill ${escapeHtml(item.status)}">${escapeHtml(statusLabel(item.status))}</span>
      <p>${escapeHtml(item.reason)}</p>
      ${item.supporting_question_ids.length ? `<p>Evidence: ${item.supporting_question_ids.map(escapeHtml).join(", ")}</p>` : ""}
    </article>`).join("");
}

function renderPath(activities, review) {
  const decision = review ? review.decision.toUpperCase() : "AWAITING REVIEW";
  const optionsByConcept = new Map();
  for (const question of curriculum.practice_questions) {
    if (!optionsByConcept.has(question.concept_id)) optionsByConcept.set(question.concept_id, []);
    optionsByConcept.get(question.concept_id).push(question);
  }
  const cards = activities.map((item, index) => {
    const options = optionsByConcept.get(item.concept_id) || [];
    return `<article class="path-card" data-path-concept="${escapeHtml(item.concept_id)}">
      <span class="step">STEP 0${index + 1}</span>
      <strong>${escapeHtml(item.title)}</strong>
      <p>${escapeHtml(item.objective)}</p>
      <p><b>Why this step:</b> ${escapeHtml(item.reason)}</p>
      <span class="status-pill ${escapeHtml(item.status)}">${escapeHtml(statusLabel(item.status))}</span>
      <details class="practice-editor"><summary>Customise practice activities</summary>
        <div class="practice-options">${options.map((question) => `
          <label><input class="practice-option" type="checkbox" value="${escapeHtml(question.id)}" ${item.practice_question_ids.includes(question.id) ? "checked" : ""}> ${escapeHtml(question.prompt)}</label>`).join("")}</div>
      </details>
    </article>`;
  }).join("");
  $("#learning-path").innerHTML = `
    <div class="path-review-toolbar">
      <span class="review-state">Tutor review: <b>${escapeHtml(decision)}</b></span>
      <div class="action-row">
        <button id="path-accept" class="button button-secondary" type="button">Accept path</button>
        <button id="path-save-edit" class="button button-primary" type="button">Save practice edits</button>
        <button id="path-dismiss" class="button button-quiet" type="button">Dismiss path</button>
      </div>
    </div>
    <div class="path-cards">${cards}</div>`;
  $("#path-accept").addEventListener("click", () => reviewPath("accept"));
  $("#path-save-edit").addEventListener("click", () => reviewPath("edit"));
  $("#path-dismiss").addEventListener("click", () => reviewPath("dismiss"));
}

function renderInterventions(items) {
  $("#interventions").innerHTML = items.length ? items.map((item) => {
    const reviewed = item.review ? item.review.decision.toUpperCase() : "NOT REVIEWED";
    return `<article class="intervention" data-intervention-concept="${escapeHtml(item.concept_id)}">
      <div class="intervention-head"><strong>${escapeHtml(item.title)}</strong><span class="priority ${escapeHtml(item.priority)}">${escapeHtml(item.priority)}</span></div>
      <p>${escapeHtml(item.action)}</p><p><b>Basis:</b> ${escapeHtml(item.basis)}</p>
      <p class="review-label">Tutor decision: <b>${escapeHtml(reviewed)}</b></p>
      ${item.review ? `<details class="review-controls"><summary>Change review decision</summary>` : ""}
      <div class="action-row intervention-actions">
        <button class="button button-secondary intervention-accept" type="button">Accept</button>
        <button class="button button-quiet intervention-dismiss" type="button">Dismiss</button>
      </div>
      ${item.review ? `</details>` : ""}
    </article>`;
  }).join("") : `<div class="empty-state">No open intervention suggestions. Evidence states are derived from submitted assessments.</div>`;
  document.querySelectorAll(".intervention-accept").forEach((button) => button.addEventListener("click", (event) => {
    const card = event.currentTarget.closest("[data-intervention-concept]");
    reviewIntervention(card.dataset.interventionConcept, "accept");
  }));
  document.querySelectorAll(".intervention-dismiss").forEach((button) => button.addEventListener("click", (event) => {
    const card = event.currentTarget.closest("[data-intervention-concept]");
    reviewIntervention(card.dataset.interventionConcept, "dismiss");
  }));
}

function renderHistory(items) {
  if (!items.length) {
    $("#history").innerHTML = `<p class="muted">No assessment sessions yet.</p>`;
    return;
  }
  $("#history").innerHTML = `<table><thead><tr><th>TYPE</th><th>STATUS</th><th>RESULT</th><th>CREATED</th></tr></thead><tbody>${items.map((item) => `
    <tr><td>${escapeHtml(item.kind.replace("_", " "))}</td><td>${escapeHtml(item.status)}</td>
    <td>${item.status === "SUBMITTED" ? `${item.correct}/${item.items_scored}` : "—"}</td>
    <td>${escapeHtml(new Date(item.created_at).toLocaleString())}</td></tr>`).join("")}</tbody></table>`;
}

function renderAssessment(assessment) {
  activeAssessment = assessment;
  const questions = assessment.items.map((item, index) => {
    const concept = curriculum.concepts.find((value) => value.id === item.concept_id);
    const answerInput = item.type === "multiple_choice"
      ? `<div class="choice-list">${item.options.map((option, choiceIndex) => `
          <label class="choice"><input type="radio" name="${escapeHtml(item.id)}" value="${escapeHtml(option)}" ${choiceIndex === 0 ? "" : ""}> ${escapeHtml(option)}</label>`).join("")}</div>`
      : `<input class="answer-field" type="text" name="${escapeHtml(item.id)}" maxlength="500" placeholder="Enter your answer" autocomplete="off">`;
    return `<div class="assessment-question"><div class="question-index">QUESTION ${String(index + 1).padStart(2, "0")} · ${escapeHtml(concept?.title || item.concept_id)}</div><p>${escapeHtml(item.prompt)}</p>${answerInput}</div>`;
  }).join("");
  $("#assessment-result").innerHTML = "";
  $("#assessment-area").innerHTML = `<form id="assessment-form">${questions}<div class="submit-row"><button class="button button-primary" type="submit">Submit answers</button></div></form>`;
  $("#assessment-form").addEventListener("submit", submitAssessment);
}

async function submitAssessment(event) {
  event.preventDefault();
  if (!activeAssessment) return;
  const form = new FormData(event.currentTarget);
  const answers = activeAssessment.items.map((item) => ({
    question_id: item.id,
    answer: String(form.get(item.id) || "").trim(),
  }));
  const button = event.currentTarget.querySelector("button[type=submit]");
  button.disabled = true;
  try {
    const result = await api(`/api/assessments/${encodeURIComponent(activeAssessment.assessment_id)}/submit`, {
      method: "POST", body: JSON.stringify({ answers }),
    });
    const pct = Math.round(result.accuracy * 100);
    $("#assessment-result").innerHTML = `<div class="result-area"><strong>Assessment recorded: ${result.correct}/${result.total} correct (${pct}%).</strong><br>Each response is now available as evidence for concept-level progress. Check the feedback below before moving on.</div>`;
    $("#assessment-area").innerHTML = result.results.map((item, index) => `
      <div class="assessment-question"><div class="question-index">${escapeHtml(item.concept_id)} · ${item.is_correct ? "CORRECT" : "REVIEW"}</div>
      <p>${escapeHtml(item.submitted_answer || "No answer submitted")}</p><div class="muted">${escapeHtml(item.feedback)}</div></div>`).join("");
    activeAssessment = null;
    await loadDashboard();
    showNotice("Assessment submitted and evidence updated.");
  } catch (error) {
    button.disabled = false;
    showNotice(error.message, "error");
  }
}

async function startAssessment(kind) {
  try {
    const assessment = await api(`/api/learners/${encodeURIComponent(learner.id)}/assessments`, {
      method: "POST", body: JSON.stringify({ kind }),
    });
    renderAssessment(assessment);
    $("#assessment-area").scrollIntoView({ behavior: "smooth", block: "start" });
    showNotice(`${kind === "diagnostic" ? "Diagnostic" : "Follow-up"} assessment started.`);
  } catch (error) { showNotice(error.message, "error"); }
}


function setStoryStage(activeIndex, status, title, copy) {
  document.querySelectorAll(".journey-step").forEach((step, index) => {
    const complete = index < activeIndex || (status === "complete" && index <= activeIndex);
    step.classList.toggle("active", index === activeIndex);
    step.classList.toggle("done", complete);
    step.querySelector(".journey-check").textContent = complete ? "✓" : index === activeIndex ? "●" : "○";
  });
  const state = $(".story-run-state");
  state.classList.toggle("running", status === "running");
  state.classList.toggle("complete", status === "complete");
  $("#story-status").textContent = status === "complete" ? "Story complete · results are live" : status === "running" ? "Playing the synthetic journey…" : status;
  $("#story-insight-title").textContent = title;
  $("#story-insight-copy").textContent = copy;
}

async function submitScriptedAssessment(kind, answerMap) {
  const assessment = await api(\`/api/learners/\${encodeURIComponent(learner.id)}/assessments\`, {
    method: "POST", body: JSON.stringify({ kind }),
  });
  const answers = assessment.items.map((item) => {
    if (!(item.id in answerMap)) throw new Error(\`The synthetic story is missing an answer for \${item.id}.\`);
    return { question_id: item.id, answer: answerMap[item.id] };
  });
  return api(\`/api/assessments/\${encodeURIComponent(assessment.assessment_id)}/submit\`, {
    method: "POST", body: JSON.stringify({ answers }),
  });
}

async function runGuidedStory() {
  const button = $("#run-story");
  if (!button || button.disabled) return;
  button.disabled = true;
  const original = button.innerHTML;
  button.innerHTML = "Playing story…";
  try {
    const reset = await api("/api/demo/reset", { method: "POST", body: "{}" });
    learner = reset.learner;
    activeAssessment = null;
    $("#assessment-area").innerHTML = \`<div class="empty-state">The scripted story is running. Its responses are being submitted through the live API.</div>\`;
    $("#assessment-result").innerHTML = "";
    $("#tutor-response").innerHTML = "";
    await loadDashboard();

    setStoryStage(0, "running", "First, listen to what the answers reveal.", "Alex wants to understand quadratic functions. The baseline check samples two questions per concept and records every response as an observation.");
    const diagnostic = await submitScriptedAssessment("diagnostic", {
      "alg-expr-01": "3x-4",
      "alg-expr-02": "2a + 3",
      "linear-eq-01": "3",
      "linear-eq-02": "3",
      "functions-01": "7",
      "functions-02": "5",
      "quadratic-01": "(x + 1)(x + 6)",
      "quadratic-02": "1 and 6",
    });
    await loadDashboard();
    setStoryStage(1, "running", "The gap is upstream, not just at the target.", \`Baseline check: \${diagnostic.correct}/\${diagnostic.total} correct. Function evaluation is a relative strength; the submitted answers flag algebraic expressions, linear equations and quadratics for support.\`);

    const tutor = await api("/api/tutor/answer", {
      method: "POST",
      body: JSON.stringify({
        learner_id: learner.id,
        concept_id: "algebraic-expressions",
        question: "Why can't I combine 3x and 4?",
        mode: "hint",
      }),
    });
    renderTutorResult(tutor);
    await api(\`/api/learners/\${encodeURIComponent(learner.id)}/path/review\`, {
      method: "POST", body: JSON.stringify({ decision: "accept", note: "Accepted the prerequisite-ordered route in the synthetic guided scenario." }),
    });
    await loadDashboard();
    setStoryStage(2, "running", "A tutor reviews the route; the learner gets a source-backed hint.", "The suggested sequence follows the prerequisite graph. The tutor cites approved algebra material; an educator accepts the proposed path rather than delegating that decision to the model.");

    const followup = await submitScriptedAssessment("follow_up", {
      "alg-expr-03": "7y+1",
      "alg-expr-04": "3x + 6",
      "linear-eq-03": "3",
      "linear-eq-04": "4",
      "functions-03": "8",
      "functions-04": "7",
      "quadratic-03": "x^2+5x+4",
      "quadratic-04": "1 and 3",
    });
    const finalDashboard = await loadDashboard();
    const stateByConcept = Object.fromEntries(finalDashboard.concept_evidence.map((item) => [item.concept_id, item.status]));
    const demonstrated = finalDashboard.metrics.demonstrated_concepts;
    const overall = finalDashboard.metrics.overall_accuracy === null ? "—" : \`\${Math.round(finalDashboard.metrics.overall_accuracy * 100)}%\`;
    setStoryStage(3, "complete", "A new check updates the evidence — not a promise of lasting mastery.", \`The scripted follow-up records \${followup.correct}/\${followup.total} correct. Across both sessions, \${finalDashboard.metrics.observations} answers are stored, overall observed accuracy is \${overall}, and \${demonstrated}/4 concepts meet the prototype demonstration rule. Current states: algebra \${stateByConcept["algebraic-expressions"]?.toLowerCase().replaceAll("_", " ")}, equations \${stateByConcept["linear-equations"]?.toLowerCase().replaceAll("_", " ")}, functions \${stateByConcept.functions?.toLowerCase().replaceAll("_", " ")}, quadratics \${stateByConcept["quadratic-functions"]?.toLowerCase().replaceAll("_", " ")}.\`);
    $("#assessment-area").innerHTML = \`<div class="story-result"><strong>Alex's synthetic journey is complete.</strong><p>Baseline: \${diagnostic.correct}/\${diagnostic.total} correct · Follow-up: \${followup.correct}/\${followup.total} correct · Total observations: \${finalDashboard.metrics.observations}.</p><p>These are scripted responses for a product demonstration, not evidence of real learning gain or educational efficacy.</p></div>\`;
    $("#assessment-result").innerHTML = "<strong>Evidence refreshed through the live API.</strong><br>Use the concept map, reviewed path, tutor source and history below to inspect the full journey.";
    showNotice("Synthetic journey complete. The dashboard reflects real API records for the scripted scenario.");
    $("#story-console").scrollIntoView({behavior:"smooth",block:"start"});
  } catch (error) {
    setStoryStage(0, "Ready to retry", "The guided story could not finish.", error.message);
    showNotice(\`Guided story failed: \${error.message}\`, "error");
  } finally {
    button.disabled = false;
    button.innerHTML = original;
  }
}

async function askTutor(event) {
  event.preventDefault();
  const button = event.currentTarget.querySelector("button[type=submit]");
  button.disabled = true;
  $("#tutor-response").innerHTML = "<div class=\"empty-state\">Looking for supporting curriculum material…</div>";
  try {
    const result = await api("/api/tutor/answer", {
      method: "POST",
      body: JSON.stringify({
        learner_id: learner.id,
        concept_id: $("#tutor-concept").value,
        question: $("#tutor-question").value,
        mode: $("#tutor-mode").value,
      }),
    });
    const sources = result.sources.map((source) => `<div class="source-card"><strong>${escapeHtml(source.title)} · ${escapeHtml(source.section)}</strong>${escapeHtml(source.licence)}<br><span class="muted">${escapeHtml(source.id)}</span></div>`).join("");
    $("#tutor-response").innerHTML = `<div class="tutor-answer">${escapeHtml(result.answer)}</div>${sources}<p class="muted">${escapeHtml(result.notice)}</p>`;
    if (result.abstained) showNotice("Tutor abstained because the approved material did not support the question.", "error");
  } catch (error) { showNotice(error.message, "error"); }
  finally { button.disabled = false; }
}

async function resetDemo() {
  const button = $("#reset-demo");
  button.disabled = true;
  try {
    const result = await api("/api/demo/reset", { method: "POST", body: "{}" });
    learner = result.learner;
    activeAssessment = null;
    $("#assessment-area").innerHTML = `<div class="empty-state">Demo learner reset. Start a diagnostic assessment to begin again.</div>`;
    $("#assessment-result").innerHTML = "";
    $("#tutor-response").innerHTML = "";
    await loadDashboard();
    showNotice(result.message);
  } catch (error) { showNotice(error.message, "error"); }
  finally { button.disabled = false; }
}

async function reviewPath(decision) {
  const payload = { decision, note: "Reviewed in the ProofPath demo interface." };
  if (decision === "edit") {
    payload.activity_overrides = [...document.querySelectorAll(".path-card")].map((card) => ({
      concept_id: card.dataset.pathConcept,
      practice_question_ids: [...card.querySelectorAll(".practice-option:checked")].map((input) => input.value),
    }));
  }
  try {
    await api(`/api/learners/${encodeURIComponent(learner.id)}/path/review`, {
      method: "POST", body: JSON.stringify(payload),
    });
    await loadDashboard();
    showNotice(decision === "edit" ? "Practice selections saved." : `Learning path ${decision === "accept" ? "accepted" : "dismissed"}.`);
  } catch (error) { showNotice(error.message, "error"); }
}

async function reviewIntervention(conceptId, decision) {
  try {
    await api(`/api/learners/${encodeURIComponent(learner.id)}/interventions/${encodeURIComponent(conceptId)}/review`, {
      method: "POST", body: JSON.stringify({ decision, note: "Reviewed in the ProofPath demo interface." }),
    });
    await loadDashboard();
    showNotice(`Intervention ${decision === "accept" ? "accepted" : "dismissed"}.`);
  } catch (error) { showNotice(error.message, "error"); }
}

async function initialise() {
  try {
    await loadCurriculum();
    learner = await api(`/api/learners/${DEMO_LEARNER_ID}`);
    await loadDashboard();
    $("#start-diagnostic").addEventListener("click", () => startAssessment("diagnostic"));
    $("#start-followup").addEventListener("click", () => startAssessment("follow_up"));
    $("#reset-demo").addEventListener("click", resetDemo);
    $("#run-story").addEventListener("click", runGuidedStory);
    $("#tutor-form").addEventListener("submit", askTutor);
  } catch (error) {
    showNotice(`Application could not initialise: ${error.message}. Check that the API server is running.`, "error");
  }
}

window.addEventListener("DOMContentLoaded", initialise);
