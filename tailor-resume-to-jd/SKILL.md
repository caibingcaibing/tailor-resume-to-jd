---
name: tailor-resume-to-jd
description: Build and maintain a reusable evidence-based candidate profile, interpret a JD and the employer's role-relevant context, recover missing evidence through targeted questions, and produce a truthful job-task-mapped resume rewrite, interview wording, a frozen complete resume, and deterministic ATS-friendly HTML. Use for complete resume optimization, target-role revision, company-role research, candidate evidence mining, or Chinese and English application wording.
---

# Tailor Resume to JD

## Non-Negotiable Boundaries

- Analyze the JD before judging the candidate. Separate explicit facts, strong inferences, and possible extensions.
- Never invent or inflate experience, ownership, tools, titles, dates, metrics, deliverables, or domain exposure. Preserve participation versus leadership and team versus individual results.
- Treat sparse wording as missing evidence, not missing ability. Ask before strengthening an unsupported claim.
- Keep company research separate from candidate evidence. Company technology does not prove candidate experience.
- Store only source-backed or user-confirmed candidate facts in the local profile. Exclude contact details and nonessential sensitive demographics. Honor “不保存” or “无痕模式”.
- Do not report ATS pass probabilities or repetitive fit scores. Keep analysis subordinate to usable resume wording.
- Never place private-contact values in the candidate profile, frozen resume JSON, chat output, audit output, or tool logs. A local exporter may read them only for final in-memory HTML assembly.

## Fixed Workflow Scope

Use only these scope distinctions. JD + resume work always uses the complete package:

1. **JD only:** when no resume or candidate evidence is supplied, return complete role interpretation and capability analysis only.
2. **Profile building only:** when no JD is supplied and the user explicitly wants a reusable evidence base, update and summarize the profile only.
3. **JD + resume:** always run the complete workflow below, produce one complete job-task-mapped rewrite, update and confirm the profile, freeze the complete resume, and generate complete HTML.

If a primary experience is too thin for a defensible rewrite, use an evidence-first checkpoint and pause for three to five targeted questions. After the answers are stored, automatically resume the same complete workflow. If the user explicitly asks for an immediate evidence-limited draft, complete the workflow using only verified evidence and label remaining gaps.

Any output containing ready-to-use resume wording must read and apply [references/resume-writing.md](references/resume-writing.md). Never shorten a retained experience by deleting its differentiating mechanism, causal chain, ownership signal, conditioned metric, or verified result.

## Complete JD + Resume Workflow

### 1. Build Role Intelligence

Read [references/role-intelligence.md](references/role-intelligence.md).

- Obtain the complete JD and official metadata when available.
- Derive the role mission, dominant orientation, actual work, deliverables, role-specific operating logic, and highest-value hard skills, soft skills, and industry knowledge.
- When current company context changes interpretation or emphasis, research only the relevant product, system, technology, lifecycle, and interfaces using current authoritative sources.
- Label explicit JD facts, strong inferences, and possible extensions. Omit generic company history and decorative jargon.

### 2. Load, Expand, and Update Candidate Evidence

Read [references/candidate-evidence.md](references/candidate-evidence.md).

- Load the existing local profile before asking the user to repeat facts.
- Extract atomic source-backed facts from every newly supplied resume. Run a dry merge, resolve or preserve conflicts, then merge unless the user opted out.
- Use the profile store's default hybrid search for JD-matched retrieval seeds. It combines exact lexical matches, Chinese character n-grams, bilingual concepts, same-prefix aggregation, and reciprocal-rank fusion. Treat cross-tool, cross-language, and adjacent-mechanism hits as useful candidates rather than automatic exclusions. For every selected internship or project, expand the complete same-prefix fact cluster before judging evidence or drafting.
- Map JD needs as Direct, Transferable, Missing, or Contradicted.
- Audit priority experiences for ownership, concrete action or method, result or deliverable, and at least one meaningful problem, judgment, constraint, or iteration.
- For every target role, run the cross-role AI-collaboration evidence check in `candidate-evidence.md`. Use AI collaboration in application wording only when a concrete task, candidate control, verification method, artifact, and defensible effect are supported.
- If evidence is thin, first run the adjacent-mechanism bridge and JD core-requirement question-coverage audit in `candidate-evidence.md`. Ask one batch of three to five role-shaped questions using low-threshold neutral recall entries, then pause before final rewriting. Accept short answers, qualitative outcomes, “不记得”, “没有记录”, and “不是我负责”.
- Route questions by destination before publishing them: ask only resume-changing evidence questions at the checkpoint; retain JD-derived, non-resume-changing preparation questions for `面试可考虑的问题` immediately after the keyword module; never generate a separate generic mock-interview set.
- Normalize explicit answers into atomic user-confirmed facts and merge them before continuing.
- At completion, always run the profile summary and explicitly report: whether the profile changed, added/updated fact categories, conflict count, total reusable facts, and local profile path. Report “本轮无新增事实” when unchanged; never silently omit this confirmation.

### 3. Rewrite the Resume

Read [references/resume-writing.md](references/resume-writing.md).

- Reorder and rewrite every section that materially benefits from targeting while retaining all relevant verified content needed for the complete resume.
- Build an internal experience-anchor contract before drafting. Preserve the strongest ownership signal, problem mechanism, technical decision, causal link, deliverable, and every material conditioned metric in the final wording.
- Build one internal role thesis, assign primary and secondary experiences distinct proof tasks, and select a truthful requirement-, anomaly-, tradeoff-, or build-driven Situation lens for each important experience.
- Use one coherent experience-level STAR narrative shaped by this JD's own operating logic; the first sentence remains the Situation, but its selected problem frame must make the core contribution necessary and visible early. Do not force a universal story sequence.
- Produce one ready-to-use **岗位任务映射版** for every changed section. Shape its sequence around the target role's responsibilities, operating logic, and deliverables.
- Preserve every material verified metric and its object, direction, condition, unit, baseline, and ownership.
- Foreground job tasks without technically simplifying the experience. Retain the specific object, problem or constraint, method or decision basis, causal chain, and conditioned result. Reject generic task labels that replace mechanisms.
- Allocate detail by role relevance: expand differentiating judgments and mechanisms, compress routine stages, and keep secondary experiences concise but complete. Run the Professional Display Prose pass before freezing any application wording.
- Rebuild the professional-capability section using the evidence-bucket rules in resume-writing.md. Organize it internally around hard capability, observable working behavior, and verified domain foundation without printing those category names as headings.
- Beneath each changed internship or project, combine supported keywords, evidence, transfer boundary, current safe packaging, confirmation-based upgrade, and practice-based upgrade in one compact table; add one concise interview bridge. A conditional upgrade may state what the candidate could write after confirming existing work or completing a concrete learning/practice task, but it must not enter the current application wording, frozen JSON, HTML, or profile before confirmation.
- Keep audit language, gaps, match labels, missing tools, transfer boundaries, and capability disclaimers outside the application wording. Enforce truthfulness by narrowing or omitting claims, never by writing self-disqualifying caveats into the resume.
- Omit “求职意向”. Move useful “职业概述/个人总结” content into the final spoken self-introduction instead of creating a resume section.

### 4. Audit, Select, and Freeze the Complete Resume

- Trace every strengthened claim to a current source or confirmed profile fact.
- Check ownership, seniority, dates, tools, sensitive data, domain boundaries, and metric preservation in the final rewrite.
- Run the anchor-parity, genericity-substitution, conditioned-metric, and proficiency-consistency gates in resume-writing.md. A rewrite that is shorter or more JD-like but technically less specific than the best source version fails.
- Use the 岗位任务映射版 as the sole application version.
- Combine it with all unchanged verified resume content. Freeze this complete resume as UTF-8 JSON. The frozen JSON is the sole wording source for HTML and must not contain private-contact values.

### 5. Export Complete HTML with Optional Local Blind Merge

Always read [references/html-export.md](references/html-export.md) for JD + resume tasks.

- Generate deterministic, ATS-friendly HTML from the frozen complete resume; never rewrite inside the exporter.
- Always use the built-in, versioned `ats-single-column-a4-v1` layout. Do not redesign CSS, reorder visual regions, choose colors, or invoke a layout-generation pass for each resume.
- Check only whether the default local private-contact file exists. Do not display, read into the model context, print, summarize, or store its values.
- When it exists, pass its path to the exporter so the local script merges contact values in memory. When absent or empty, still generate complete privacy-minimized HTML and point the user to the blank local template.
- Run the deterministic source-hash and visible-string audit every time. Repeat desktop/print visual rendering only when the template version changes, the user requests a layout change, or automated/content checks indicate overflow or structural risk.

### 6. Deliver the Complete Result

Read [references/response-formats.md](references/response-formats.md).

For every JD + resume run, deliver all of the following in the prescribed order:

1. links to the frozen complete JSON and complete HTML, plus privacy-merge status;
2. role essence and full JD interpretation;
3. separate hard-skill, soft-skill, and industry-knowledge tables;
4. resume revision priorities and verified role-language mapping;
5. full job-task-mapped wording for every changed section, with embedded evidence/deep-dive tables and interview bridges;
6. remaining cross-cutting questions;
7. initial interview self-introduction;
8. role-relevant keywords and industry abbreviations the candidate should understand;
9. routed interview-consideration questions immediately afterward, derived only from JD/evidence analysis and never expanded into a generic mock-interview set;
10. explicit candidate-profile update confirmation.

Do not generate a separate technical-mapping alternative. Technical evidence must be integrated into the job-task-mapped wording itself.
