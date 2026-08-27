# Frozen Complete Resume and HTML Export

Use for every JD + resume task. HTML is a deterministic rendering of the selected, audited, complete resume—not another writing pass.

## Sequence

1. Use the 岗位任务映射版 as the sole application wording.
2. Confirm it passed the experience-anchor, non-abstraction, conditioned-metric, ownership, and proficiency gates in `resume-writing.md`.
3. Combine rewritten sections with all unchanged verified resume content.
4. Remove analysis-only material and freeze the complete resume as UTF-8 JSON.
5. Keep the frozen JSON privacy-minimized: never write local private-contact values into it.
6. Run `scripts/export_html_resume.py` in `application-contact` mode. The exporter checks the default local private-contact file and merges non-empty values in memory only.
7. Check the source hash and visible-string audit.
8. Use the certified fixed layout without redesign. Repeat desktop/print rendering only when the template changes, the user requests a layout change, or overflow/structure risk is detected. Change claims only in JSON and regenerate.

Do not include questions, evidence tables, match analysis, quick-learn terms, interview wording, or unsupported terminology in the JSON or HTML. Generated wording and company research stay outside the candidate profile.

## Frozen JSON

~~~json
{
  "document_title": "Candidate | Targeted resume",
  "language": "zh-CN",
  "provenance": {
    "target_role": "Role title",
    "selection": "B",
    "selection_reason": "Why selected",
    "role_operating_logic": ["Stage 1", "Stage 2"]
  },
  "candidate": {
    "name": "Candidate name",
    "identity": "Verified identity",
    "focus": "Optional verified focus",
    "contacts": []
  },
  "sections": [
    {
      "title": "实习经历",
      "kind": "entries",
      "items": [
        {
          "title": "Employer | Role",
          "meta": "Dates",
          "subtitle": "Optional verified subtitle",
          "lines": [],
          "bullets": ["Selected finalized bullet"],
          "source_version": "B"
        }
      ]
    }
  ]
}
~~~

Supported section kinds are `entries`, `highlights`, and `bullets`. A highlight item uses `label` and `text`. Preserve finalized punctuation and metrics exactly.

## Local Private-Contact Blind Merge

Default local file:

~~~text
~/.codex/job-profiles/default/private-contact.json
~~~

The user fills this file manually on the local machine. Never ask them to paste these values into chat. Never open, print, summarize, search, profile, or copy the file during the skill workflow. Only the local export script may parse it for final in-memory assembly.

Schema:

~~~json
{
  "contacts": [
    {"label": "电话", "value": ""},
    {"label": "邮箱", "value": ""},
    {"label": "所在地", "value": ""}
  ]
}
~~~

Rules:

- leave unwanted fields empty; the exporter ignores them;
- use city-level location only, not a precise residential address;
- do not store identity numbers, credentials, health data, or other sensitive demographics here;
- the exporter never writes values back to the frozen JSON;
- audit output may report only whether the file was used and how many items were merged—never the values;
- if the file is absent or empty, export still succeeds without contact details.

This is a local blind merge in the skill workflow: the script process necessarily reads the file, but its values do not enter the model/chat context unless another tool or person explicitly opens or prints the file.

## Export

~~~powershell
python scripts/export_html_resume.py --input <frozen-resume.json> --output <resume.html> --privacy-mode application-contact
~~~

The exporter automatically checks the default local file. A different local file can be supplied without revealing its contents:

~~~powershell
python scripts/export_html_resume.py --input <frozen-resume.json> --output <resume.html> --privacy-mode application-contact --private-contact-file <local-private-contact.json>
~~~

Use `--privacy-mode privacy-minimized` when contact details must be excluded even if the local file exists.

## ATS and Layout

Fixed template: `ats-single-column-a4-v1`.

This template is the default for every export. Its HTML hierarchy, CSS, typography, spacing, colors, mobile behavior, and A4 print rules are owned by the exporter and must not be regenerated or adjusted per JD. Different resumes change only frozen content. This keeps export deterministic and avoids a repeated layout-design and visual-QA pass.

- Use UTF-8, viewport metadata, a descriptive title, semantic headings and lists, selectable text, and one-column reading order.
- Use no JavaScript, external fonts/styles/images, trackers, canvas, SVG text, hidden keywords, or skill bars.
- Keep CSS in one style block with system fonts, strong contrast, A4 print rules, and sensible page-break control.
- Do not use tables for the main resume layout or add an objective, standalone summary, photo, or decorative sidebar unless explicitly requested.

Recommended order: identity, education, relevant technical capabilities, internship, project, publications/achievements, and role-relevant leadership.

## Validation

Before delivery:

1. confirm one H1, meaningful section headings, and no empty required sections;
2. reject placeholders, hidden elements, external scripts/resources, and excluded sensitive fields;
3. verify every non-contact visible claim against frozen JSON and current candidate facts;
4. confirm every Core anchor and material retained metric appears with its original condition;
5. confirm the fixed template version in the exporter audit; visually inspect desktop and print output only when the template version changes, the user requests a layout change, or content/automated checks indicate overflow or structural risk;
6. confirm the HTML `resume-source-sha256` matches the frozen JSON canonical hash;
7. confirm audit output exposes only `private_contact_file_used` and `private_contacts_added`, not values.
