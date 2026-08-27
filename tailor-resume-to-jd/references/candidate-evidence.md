# Candidate Evidence and Profile

Use this module to maintain reusable candidate facts, detect thin experience descriptions, and recover only the evidence that can materially improve a resume.

## Contents

1. Profile storage and fact model
2. Evidence inventory and mapping
3. Evidence sufficiency gate
4. Targeted evidence interview
5. Result recovery
6. Deep-dive packaging and persistence

## 1. Profile Storage and Fact Model

Default profile:

~~~text
~/.codex/job-profiles/default/profile.json
~~~

The profile is local plain-text JSON. Exclude phone, email, precise address, identity numbers, credentials, sex, ethnicity, political affiliation, marital or health information, raw resumes, and full document text when structured facts suffice. Honor “不保存” and “无痕模式”; never delete the profile without explicit permission.

Private contact details are not candidate evidence and must never enter `profile.json`. Keep them only in `~/.codex/job-profiles/default/private-contact.json` when the user wants a submission-ready resume. The HTML exporter may merge that file locally in memory; evidence work must not open, display, summarize, or copy its values.

Store each reusable fact under a stable key:

~~~json
{
  "key": "experience.example.result.temperature_range",
  "category": "result",
  "claim": "Concise verified fact",
  "status": "source_verified",
  "tags": ["thermal", "testing"],
  "sources": ["resume_2026-08-26_pdf"]
}
~~~

Statuses:

- **source_verified:** explicit in a supplied artifact;
- **user_confirmed:** explicit in the user's answer;
- **conflicted:** inconsistent sources; do not reuse automatically.

Tags aid retrieval and are not candidate claims. Store atomic facts, preserving qualifiers such as “参与”, “主要负责”, “约”, the applicable condition, and team versus individual ownership.

Load the profile before asking repeated questions. Merge identical facts, add new facts, preserve conflicts, and build the temporary inventory from current material plus non-conflicted stored facts. Do not store generated wording, inferred skills, match judgments, unanswered questions, evidence states, company research, or JD-specific gaps.

For every JD + resume run, perform a dry merge and then the real merge unless the user opted out. At delivery, always run `summary` and report whether facts changed, affected categories, conflict count, total reusable facts, and the profile path. If nothing changed, explicitly confirm that the profile was checked and had no new facts.

Use [scripts/profile_store.py](../scripts/profile_store.py):

~~~powershell
python scripts/profile_store.py init
python scripts/profile_store.py merge --input facts.json --dry-run
python scripts/profile_store.py merge --input facts.json
python scripts/profile_store.py search --query "测试 验证 热测量 误差"
python scripts/profile_store.py search --query "root cause analysis Python validation"
python scripts/profile_store.py search --query "MATLAB" --mode lexical
python scripts/profile_store.py cluster --prefix experience.example
python scripts/profile_store.py summary
~~~

### Retrieve Seeds, Then Expand Experiences

The search command defaults to hybrid retrieval. It runs exact lexical matching, Chinese 2-4 character n-grams, bilingual concept matching from `assets/retrieval-concepts.json`, per-prefix aggregation, and reciprocal-rank fusion. It returns ranked experience prefixes with a seed fact, contributing fact keys, retrieval channels, matched terms, and matched concepts. Use `--mode lexical` only for exact-name checks or debugging.

Hybrid retrieval is deliberately broad. A Python query may retrieve a MATLAB computational workflow; a lead-review requirement may retrieve participation in a review; and a statistical-analysis requirement may retrieve data preparation. These are useful discovery and upgrade candidates, not permission to claim the target tool, ownership, or proficiency. Retrieval similarity never determines Direct/Transferable/Missing status by itself.

For resume drafting:

1. use the fused prefix results to identify the most relevant experience or project prefixes;
2. run cluster with the experience or project prefix for every selected primary experience;
3. combine the complete non-conflicted cluster with current source facts;
4. assemble the evidence card and metric inventory from that expanded cluster;
5. only then decide whether to ask questions or rewrite.

For a key such as project.structured_light.result.mae, the experience prefix is normally project.structured_light. Do not expand unrelated global categories merely because one keyword matched.

## 2. Evidence Inventory and Mapping

Inspect education, courses and assignments, internships, research, projects, publications, competitions, organizations, self-study, tools, reviews, problems, collaborators, decisions, artifacts, and results.

For each priority experience, assemble supported fields:

| Field | Evidence sought |
|---|---|
| Context/problem | Goal, requirement, failure, technical question, or constraint |
| Ownership | Personally led, executed, supported, or observed |
| Action/method | Procedure, analysis, experiment, design, tool, model, or coordination |
| Judgment/difficulty | Tradeoff, root cause, parameter choice, ambiguity, or iteration |
| Collaboration | Teammates, functions, mentors, suppliers, reviewers, or users |
| Deliverable | Report, drawing, model, code, test plan, presentation, conclusion, or proposal |
| Result | Metric, comparison, acceptance, adoption, decision enabled, or qualitative outcome |
| Trace | Source artifact or user confirmation |

A course title alone proves nothing beyond attendance. Confirm an applied concept, assignment, calculation, experiment, tool, or report before using it as capability evidence.

Map JD requirements:

- **Direct:** explicit comparable evidence;
- **Transferable:** a different object or industry but a supported analogous mechanism;
- **Missing:** no evidence;
- **Contradicted:** current evidence conflicts.

Use Direct claims freely within their true scope. Use Transferable claims with semantic equivalents and explicit boundaries. Keep Missing and Contradicted claims out of final wording.

For adjacent or currently incomplete matches, classify the next use separately:

- **Current packaging:** stronger role-facing wording supported by current facts;
- **Confirmation upgrade:** conditional wording allowed only if the candidate confirms an omitted action, decision, output, ownership level, or tool use;
- **Practice upgrade:** a concrete learning or practice task that creates new evidence, followed by wording that becomes available only after completion;
- **Learning only:** terminology or conceptual preparation for interviews, not resume evidence.

Learning may create a new course, reproduction, analysis, portfolio, or personal-project fact. It must not retroactively change the tool, ownership, method, or result of an earlier internship or project. Do not place conditional upgrade wording in the current rewrite, frozen JSON, HTML, or profile.

## 3. Evidence Sufficiency Gate

A primary experience meets the minimum evidence contract when it supports:

1. accurate ownership;
2. at least one concrete action or method;
3. a result or deliverable;
4. one role-relevant problem, constraint, judgment, or iteration explaining why the work mattered.

This minimum is sufficient only to establish that an experience is real and potentially usable. Mark a **primary experience rewrite-ready** only after:

- its complete fact cluster has been expanded;
- it supports the intended number of distinct bullet conclusions without reusing the same evidence;
- at least one end-to-end causal chain connects problem or constraint → judgment or method → result or deliverable;
- all material metrics and their applicable conditions have been inventoried;
- the strongest differentiating mechanism is known, or its absence has been accepted as a limitation.

If the experience cannot support three distinct conclusions, do not pad it to three bullets. If it is central to the JD but lacks a causal chain or differentiating mechanism, use Evidence-first mode.

Classify evidence, not candidate quality:

- **ready:** defensible under interview follow-up;
- **thin:** credible clue but a decisive field is missing;
- **missing:** no support for the intended claim.

Choose:

- **Evidence-first:** a primary experience is thin; show a compact audit and ask three to five questions before final rewriting.
- **Direct rewrite:** evidence is adequate or the user explicitly requests an immediate evidence-limited draft; embed only remaining material questions.
- **Profile building:** no JD or a master evidence base is requested; mine cross-role facts without forcing a target-role narrative.

## 4. Targeted Evidence Interview

Prioritize questions that change accuracy, wording, ordering, keyword coverage, or interview defensibility:

1. ownership, dates, object, and team versus individual result;
2. the missing stage most important to the JD's operating logic;
3. method choice, criterion, tradeoff, or engineering/business judgment;
4. outcome, deliverable, adoption, or decision enabled;
5. unusual constraints, iteration, scale, or collaboration.

Shape the focus by role:

- design/R&D: requirements, alternatives, tradeoffs, calculations, reviews, models, iteration;
- test/validation/reliability: risk hypothesis, boundaries, criteria, data judgment, root cause, correction, retest, report;
- production/process/quality: process, defect, variation, measurement, cause, change, standardization, effect;
- research/algorithm/data: baseline, data, assumptions, method choice, comparison, error, reproducibility;
- product/operations: user or business problem, priority, experiment, stakeholder alignment, metric, rollout;
- project/coordination: scope, dependencies, risks, decisions, escalation, milestones, acceptance.

These are routing cues, not fixed templates. Company research may reprioritize them but cannot imply candidate experience.

### Adjacent-Mechanism Bridge

When a Gatekeeping, Core, or Differentiating JD requirement has no direct profile match, do not stop at keyword overlap. Start from the candidate's nearest verified experience and test whether the underlying mechanism extends toward the JD.

Build the bridge across one or more of these dimensions:

- object: what physical system, data object, component, or user problem was handled;
- task: detection, measurement, modeling, optimization, validation, deployment, or decision support;
- mechanism: the transferable technical principle, workflow, or judgment pattern;
- metric: accuracy, robustness, latency, throughput, repeatability, coverage, cost, or risk;
- lifecycle: design, implementation, experiment, integration, delivery, operation, or iteration.

Examples of legitimate bridge directions include:

- structured-light work → 3D measurement, point-cloud or depth representation, accuracy/robustness tradeoffs, throughput or latency, multi-condition validation, and system integration;
- ridge-regression thermal calibration → data-driven thermal modeling, parameter screening, intelligent thermal management or control, model validation, and operating-condition generalization;
- test-rig or measurement-system work → automation, monitoring, test coverage, boundary design, anomaly localization, and result traceability.

Convert each bridge into a neutral evidence question: ask whether the candidate actually performed the adjacent task, made the adjacent judgment, or produced the adjacent artifact. A plausible mechanism is only a discovery route; it is never evidence by itself and must not be written into the resume without confirmation.

### Cross-Role AI Collaboration Evidence Check

For every target role, check whether AI collaboration is a real, role-relevant part of the candidate's workflow. Treat this as an evidence-recovery question, not a mandatory resume keyword.

Always perform this check internally, but do not reserve a fixed question slot for AI. Ask an explicit AI-collaboration question only when at least one condition holds:

- the JD or employer explicitly values AI-assisted work;
- the profile contains a credible clue that deeper evidence may exist;
- the answer could materially change resume wording, role positioning, or interview defensibility.

Whenever possible, merge AI recovery into the relevant code, experiment, simulation, testing, data, or documentation question. Gatekeeping and Core role evidence outrank a generic AI question. If the question budget is full and no material resume claim is likely, route AI awareness or preparation to the learning/interview section instead of forcing it into the evidence interview.

Look for explicit evidence of AI assistance in:

- literature discovery, comparison, synthesis, or terminology learning;
- code generation, debugging, refactoring, test construction, or documentation;
- data exploration, anomaly analysis, experiment planning, parameter search, or result interpretation;
- image/model workflow design, training support, evaluation, error analysis, or deployment preparation;
- engineering requirement parsing, scheme comparison, simulation post-processing, or technical-document drafting.

Recover these fields before packaging an AI-collaboration claim:

| Field | Required evidence |
|---|---|
| Tool/model | What AI system or capability was actually used |
| Task | The concrete work object and stage |
| Candidate control | What the candidate decided, reviewed, changed, or rejected |
| Verification | How correctness, safety, or technical validity was checked |
| Artifact | Code, analysis, experiment plan, document, model, or workflow produced |
| Effect | Verified time, coverage, quality, iteration, or decision benefit; qualitative is acceptable |

Route emphasis by role without forcing a claim:

- algorithm/vision: model or code development, experiment configuration, data/error analysis, evaluation, or deployment preparation;
- test/validation: test-case ideation, automation scripts, anomaly analysis, coverage review, or report generation;
- engineering/design: requirement or standard review, scheme comparison, modeling assistance, drawing/document checks, or simulation interpretation;
- thermal/R&D: literature review, parameter exploration, data modeling, simulation post-processing, or hypothesis generation.

Do not write `熟练使用AI`, `具备AI协同能力`, or `将AI融入工作流` from awareness or casual chat use alone. If evidence is thin, ask one targeted question only when it meets the priority rule above; otherwise keep it as a learning/interview preparation opportunity. AI output never replaces candidate judgment, domain verification, or ownership.

Ask one main missing field per question. Name the experience and explain why the answer matters when not obvious. Use neutral memory cues such as comparison object, criterion, before/after, range, count, duration, scale, deliverable, or who used the conclusion. Do not seed unevidenced tools, standards, numbers, or achievements.

### Low-Threshold Recall Entry

Make every high-value question easy to start answering without lowering the evidence standard:

- give one to three neutral recall categories when the scope is broad, such as `现象/偏差/效率/协作` or `精度/速度/稳定性/部署`;
- state the minimum useful answer boundary, for example `先说一个你印象最深的具体情况即可`;
- recover one concrete event before asking the user to generalize a method or capability;
- keep the main question short, then place optional recall cues after it;
- never imply that a tool, standard, metric, failure, or achievement must have existed.

For difficult problem-closure or failure questions, recover the chain in stages:

1. offer neutral event categories such as abnormal result, missed target, repeated rework, schedule pressure, equipment limitation, or disagreement;
2. let the user choose one real event;
3. ask what was observed and why it mattered;
4. ask what judgment or action the candidate owned;
5. ask how the outcome was checked and what conclusion remained.

Avoid opening with a high-pressure prompt such as `讲一个失败案例`. Prefer a neutral entry such as `这个项目里有没有出现过结果不符合预期、需要返工，或不同方案难以取舍的情况？先挑一个具体情况说就可以。`

### JD Core-Requirement Question Coverage Audit

Before sending a question batch, audit every Gatekeeping, Core, and Differentiating requirement against the current profile and planned questions:

| JD requirement | Priority | Existing evidence | Planned recovery question | Route or explicit reason not asked |
|---|---|---|---|---|
| Exact requirement | Gate/Core/Differentiating | covered/partial/none | question ID or none | resume evidence / interview consideration / learning / not recoverable / low value |

Apply these rules:

1. every uncovered Gatekeeping or Core requirement receives at least one recovery path, unless an explicit reason shows that asking would not produce truthful, useful evidence;
2. prioritize Gatekeeping and Core evidence over broad behavioral or generic enhancement questions;
3. combine related requirements into one focused question when the same concrete experience can answer them;
4. do not treat a nearby keyword as coverage when the JD requires a different task, tool depth, artifact, or operating stage;
5. preserve the three-to-five-question conversational batch by sequencing lower-priority questions into a later batch or routing them outside resume evidence recovery, not by silently dropping a core requirement.

Ask one conversational batch of three to five questions. Accept free-form answers and “没有记录”, “不记得”, or “不是我负责”. Afterward, extract atomic facts, clarify only unsafe ambiguity, merge explicit answers as user-confirmed, and ask another small batch only if it has clear value. Continue automatically once primary evidence is adequate.

### Question-Destination Routing

Classify each candidate-facing question before asking or publishing it:

- **Resume evidence recovery:** the answer can change claim accuracy, emphasis, ordering, keywords, or a defensible bullet; ask it during the evidence checkpoint.
- **Interview consideration:** the answer is useful for explaining mechanisms, assumptions, standards, transfer logic, bad cases, or role understanding, but will not materially change the current resume; place it in `面试可考虑的问题` after `应了解的关键词与行业缩写`.
- **Learning/practice:** the candidate first needs to learn, reproduce, or create an artifact; place the topic in the learning module and include a question in the interview-consideration module only if it is useful after that preparation.

Do not generate a separate generic mock-interview bank. The interview-consideration module must contain only questions produced by JD-to-evidence analysis and deliberately routed there.

## 5. Recover Results Without Inventing Metrics

Use this ladder:

1. recorded metric from a source or confirmed record;
2. defensible calculation from user-supplied counts or timestamps, with trace and approximation label;
3. bounded range, count, duration, frequency, sample, or scale;
4. clear comparison such as before/after, baseline/method, pass/fail, or condition A/B;
5. qualitative result such as a completed deliverable, located cause, supported decision, stabilized process, or enabled follow-up;
6. action and deliverable only when no result is known.

Never force a percentage or convert uncertainty into precision. Preserve metric object, direction, condition, unit, baseline, and individual/team ownership.

## 6. Deep-Dive Packaging

Pursue an opportunity only when it supports a gatekeeping, core, or differentiating need; the record contains a credible clue; a concise answer can materially improve a bullet, skill, self-introduction, or interview story; and the candidate can defend it.

Trace:

> JD need → existing clue → missing evidence → targeted question → use after confirmation

Prioritize three to six High/Medium opportunities and omit curiosity. Keep confirmed adjacent evidence in a compact safe-mapping table:

| JD/行业表达 | 简历真实证据 | 关系 | 安全包装话术 |
|---|---|---|---|

After each rewritten experience, integrate remaining questions into one table rather than a separate repeated questionnaire:

| 关键词 | 已确认事实 | 关系 | 当前安全包装 | 确认条件 | 确认后升级 | 最快补强任务 | 完成后措辞 |
|---|---|---|---|---|---|---|---|

Never insert unconfirmed or not-yet-completed upgrade wording into either rewrite. Keep quick-learn terminology separate from candidate evidence. After confirmation or completed practice produces a defensible artifact or explanation, store the new reusable fact, regenerate the application wording, and reserve richer alternatives, failed attempts, and reasoning for interview stories.
