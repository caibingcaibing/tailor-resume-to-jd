#!/usr/bin/env python3
"""Render a frozen, selected resume JSON snapshot as deterministic ATS-friendly HTML."""

from __future__ import annotations

import argparse
import copy
import hashlib
import html
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from typing import Any


PLACEHOLDER_RE = re.compile(r"(?:TODO|TBD|待补充|待确认|请填写|\{\{.+?\}\}|\[.+?占位.+?\])", re.I)
URL_RE = re.compile(r"https?://", re.I)
PROHIBITED_HTML_RE = re.compile(
    r"<(?:script|iframe|object|embed|canvas|svg)\b|display\s*:\s*none|visibility\s*:\s*hidden|opacity\s*:\s*0(?:\D|$)",
    re.I,
)
SENSITIVE_RE = re.compile(
    r"(?:性别|民族|政治面貌|婚姻状况|身份证|详细地址|家庭住址|健康状况)\s*[：:]",
    re.I,
)
PRIVATE_FORBIDDEN_LABEL_RE = re.compile(
    r"(?:身份证|证件|密码|口令|政治面貌|民族|婚姻|健康|详细地址|家庭住址)", re.I
)
FIXED_TEMPLATE_VERSION = "ats-single-column-a4-v1"


class VisibleTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.skip_depth = 0
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"style", "script", "noscript"}:
            self.skip_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in {"style", "script", "noscript"} and self.skip_depth:
            self.skip_depth -= 1

    def handle_data(self, data: str) -> None:
        if not self.skip_depth and data.strip():
            self.parts.append(data.strip())


def fail(message: str) -> None:
    raise ValueError(message)


def require_string(value: Any, path: str, *, optional: bool = False) -> str:
    if value is None and optional:
        return ""
    if not isinstance(value, str) or not value.strip():
        fail(f"{path} must be a non-empty string")
    if PLACEHOLDER_RE.search(value):
        fail(f"placeholder detected in {path}")
    return value.strip()


def require_string_list(value: Any, path: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list):
        fail(f"{path} must be a list")
    return [require_string(item, f"{path}[{index}]") for index, item in enumerate(value)]


def load_private_contacts(path: Path | None) -> tuple[list[str], bool]:
    """Load local contact values without returning or logging individual values."""
    if path is None:
        return [], False
    resolved = path.expanduser()
    if not resolved.exists():
        return [], False
    try:
        payload = json.loads(resolved.read_text(encoding="utf-8-sig"))
    except OSError as exc:
        raise ValueError("unable to read private contact file") from exc
    except json.JSONDecodeError as exc:
        raise ValueError("private contact file is not valid JSON") from exc
    if not isinstance(payload, dict):
        fail("private contact file must contain a JSON object")
    raw_contacts = payload.get("contacts", [])
    if not isinstance(raw_contacts, list):
        fail("private contact file contacts must be a list")
    if len(raw_contacts) > 8:
        fail("private contact file may contain at most 8 contact items")

    contacts: list[str] = []
    for index, item in enumerate(raw_contacts):
        item_path = f"private contacts[{index}]"
        if not isinstance(item, dict):
            fail(f"{item_path} must be an object")
        label = item.get("label")
        value = item.get("value")
        if not isinstance(label, str) or not label.strip():
            fail(f"{item_path}.label must be a non-empty string")
        if value is None:
            value = ""
        if not isinstance(value, str):
            fail(f"{item_path}.value must be a string")
        value = value.strip()
        if not value:
            continue
        label = label.strip()
        if PLACEHOLDER_RE.search(label) or PLACEHOLDER_RE.search(value):
            fail(f"placeholder detected in {item_path}")
        if PRIVATE_FORBIDDEN_LABEL_RE.search(label):
            fail(f"prohibited sensitive field label in {item_path}")
        contact = f"{label}：{value}"
        if contact not in contacts:
            contacts.append(contact)
    return contacts, bool(contacts)


def normalize_text(value: str) -> str:
    return re.sub(r"\s+", "", value)


def canonical_hash(data: dict[str, Any]) -> str:
    payload = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def validate_and_render(
    data: dict[str, Any],
    privacy_mode: str,
    expected_selection: str,
    *,
    source_hash: str | None = None,
    private_contact_file_used: bool = False,
    private_contacts_added: int = 0,
) -> tuple[str, dict[str, Any]]:
    title = require_string(data.get("document_title"), "document_title")
    language = require_string(data.get("language", "zh-CN"), "language")
    provenance = data.get("provenance")
    if not isinstance(provenance, dict):
        fail("provenance must be an object")
    target_role = require_string(provenance.get("target_role"), "provenance.target_role")
    selection = require_string(provenance.get("selection"), "provenance.selection")
    if selection != expected_selection:
        fail(
            f"frozen resume selection is {selection}, expected {expected_selection}; "
            "the skill exports only the job-task-mapped B application version"
        )
    selection_reason = require_string(
        provenance.get("selection_reason"), "provenance.selection_reason"
    )

    candidate = data.get("candidate")
    if not isinstance(candidate, dict):
        fail("candidate must be an object")
    name = require_string(candidate.get("name"), "candidate.name")
    identity = require_string(candidate.get("identity"), "candidate.identity")
    focus = require_string(candidate.get("focus"), "candidate.focus", optional=True)
    contacts = require_string_list(candidate.get("contacts", []), "candidate.contacts")
    if privacy_mode == "privacy-minimized":
        contacts = []

    sections = data.get("sections")
    if not isinstance(sections, list) or not sections:
        fail("sections must be a non-empty list")

    visible_source = [name, identity]
    if focus:
        visible_source.append(focus)
    visible_source.extend(contacts)
    rendered_sections: list[str] = []
    bullet_count = 0

    for section_index, section in enumerate(sections):
        if not isinstance(section, dict):
            fail(f"sections[{section_index}] must be an object")
        section_title = require_string(section.get("title"), f"sections[{section_index}].title")
        kind = require_string(section.get("kind"), f"sections[{section_index}].kind")
        items = section.get("items")
        if kind not in {"entries", "highlights", "bullets"}:
            fail(f"unsupported section kind: {kind}")
        if not isinstance(items, list) or not items:
            fail(f"sections[{section_index}].items must be a non-empty list")
        visible_source.append(section_title)
        section_id = f"section-{section_index + 1}"
        body: list[str] = []

        if kind == "entries":
            for item_index, item in enumerate(items):
                if not isinstance(item, dict):
                    fail(f"sections[{section_index}].items[{item_index}] must be an object")
                item_path = f"sections[{section_index}].items[{item_index}]"
                item_title = require_string(item.get("title"), f"{item_path}.title")
                meta = require_string(item.get("meta"), f"{item_path}.meta", optional=True)
                subtitle = require_string(item.get("subtitle"), f"{item_path}.subtitle", optional=True)
                lines = require_string_list(item.get("lines", []), f"{item_path}.lines")
                bullets = require_string_list(item.get("bullets", []), f"{item_path}.bullets")
                source_version = require_string(
                    item.get("source_version", selection), f"{item_path}.source_version"
                )
                if source_version not in {"B", "unchanged"}:
                    fail(f"{item_path}.source_version must be B or unchanged")
                visible_source.append(item_title)
                if meta:
                    visible_source.append(meta)
                if subtitle:
                    visible_source.append(subtitle)
                visible_source.extend(lines)
                visible_source.extend(bullets)
                bullet_count += len(bullets)
                body.append('<article class="entry">')
                body.append('<div class="entry-head">')
                body.append(f"<h3>{esc(item_title)}</h3>")
                if meta:
                    body.append(f'<span class="entry-meta">{esc(meta)}</span>')
                body.append("</div>")
                if subtitle:
                    body.append(f'<p class="subline">{esc(subtitle)}</p>')
                body.extend(f'<p class="detail-line">{esc(line)}</p>' for line in lines)
                if bullets:
                    body.append("<ul>")
                    body.extend(f"<li>{esc(bullet)}</li>" for bullet in bullets)
                    body.append("</ul>")
                body.append("</article>")
        elif kind == "highlights":
            body.append('<div class="highlight-grid">')
            for item_index, item in enumerate(items):
                if not isinstance(item, dict):
                    fail(f"sections[{section_index}].items[{item_index}] must be an object")
                label = require_string(item.get("label"), f"sections[{section_index}].items[{item_index}].label")
                text = require_string(item.get("text"), f"sections[{section_index}].items[{item_index}].text")
                visible_source.extend([label, text])
                body.append(f'<p class="highlight"><strong>{esc(label)}：</strong>{esc(text)}</p>')
            body.append("</div>")
        else:
            bullets = [require_string(item, f"sections[{section_index}].items[{item_index}]") for item_index, item in enumerate(items)]
            visible_source.extend(bullets)
            bullet_count += len(bullets)
            body.append('<ul class="plain-list">')
            body.extend(f"<li>{esc(bullet)}</li>" for bullet in bullets)
            body.append("</ul>")

        rendered_sections.append(
            f'<section aria-labelledby="{section_id}"><h2 id="{section_id}">{esc(section_title)}</h2>'
            + "".join(body)
            + "</section>"
        )

    source_hash = source_hash or canonical_hash(data)
    contact_html = "" if not contacts else '<p class="contacts">' + " ｜ ".join(esc(item) for item in contacts) + "</p>"
    focus_html = "" if not focus else f'<p class="focus">{esc(focus)}</p>'
    css = """
:root{--ink:#172033;--muted:#5a6678;--accent:#0f6b6d;--soft:#e9f4f3;--line:#d8dee8;--paper:#fff;--canvas:#edf1f6}*{box-sizing:border-box}html,body{margin:0;background:var(--canvas);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Microsoft YaHei","PingFang SC",Arial,sans-serif;font-size:14px;line-height:1.62}main{width:min(900px,calc(100% - 32px));margin:28px auto;padding:42px 52px 48px;background:var(--paper);border:1px solid var(--line);border-radius:14px;box-shadow:0 18px 48px rgba(23,32,51,.1)}header{padding-bottom:20px;border-bottom:3px solid var(--accent)}h1{margin:0;font-size:32px;line-height:1.2;letter-spacing:.08em}.identity{margin:8px 0 0;color:var(--accent);font-size:15px;font-weight:650}.focus,.contacts,.subline{margin:6px 0 0;color:var(--muted)}section{margin-top:24px}h2{display:flex;align-items:center;gap:10px;margin:0 0 13px;color:var(--accent);font-size:18px;line-height:1.35;letter-spacing:.05em;break-after:avoid-page}h2:after{content:"";flex:1;height:1px;background:var(--line)}h3{margin:0;font-size:15px;line-height:1.4}.entry{margin-top:17px}.entry:first-of-type{margin-top:0}.entry-head{display:flex;align-items:baseline;justify-content:space-between;gap:18px;break-after:avoid-page}.entry-meta{flex:0 0 auto;color:var(--muted);font-size:13px;white-space:nowrap}.subline,.detail-line{font-size:13px}.detail-line{margin:5px 0}ul{margin:8px 0 0;padding-left:1.25em}li{margin:5px 0;padding-left:.15em}li::marker{color:var(--accent)}.highlight-grid{display:grid;gap:9px}.highlight{margin:0;padding:10px 12px;background:var(--soft);border-left:3px solid var(--accent);border-radius:5px}.highlight strong{color:var(--accent)}@page{size:A4;margin:12mm 13mm}@media print{html,body{background:#fff;font-size:11.2pt;line-height:1.5}main{width:auto;margin:0;padding:0;border:0;border-radius:0;box-shadow:none}header{padding-bottom:12px}section{margin-top:16px}.entry{margin-top:12px}.entry-head,h2,h3{break-after:avoid-page}ul{break-before:avoid-page}}@media(max-width:640px){main{width:100%;margin:0;padding:28px 22px 36px;border:0;border-radius:0}.entry-head{display:block}.entry-meta{display:block;margin-top:3px;white-space:normal}}
""".strip()
    document = f"""<!doctype html>
<html lang="{esc(language)}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex,nofollow">
  <meta name="resume-source-sha256" content="{source_hash}">
  <meta name="resume-selected-version" content="{esc(selection)}">
  <meta name="resume-template-version" content="{FIXED_TEMPLATE_VERSION}">
  <title>{esc(title)}</title>
  <style>{css}</style>
</head>
<body>
  <main aria-label="{esc(name)} resume">
    <header><h1>{esc(name)}</h1><p class="identity">{esc(identity)}</p>{focus_html}{contact_html}</header>
    {''.join(rendered_sections)}
  </main>
</body>
</html>
"""

    if PROHIBITED_HTML_RE.search(document):
        fail("prohibited HTML or hidden-content pattern detected")
    if URL_RE.search(document):
        fail("external URL detected")
    parser = VisibleTextParser()
    parser.feed(document)
    visible = normalize_text(" ".join(parser.parts))
    missing = [text for text in visible_source if normalize_text(text) not in visible]
    if missing:
        fail(f"rendered HTML is missing {len(missing)} frozen visible strings")
    if privacy_mode == "privacy-minimized" and SENSITIVE_RE.search(" ".join(parser.parts)):
        fail("excluded sensitive field detected in privacy-minimized output")

    audit = {
        "status": "ok",
        "source_sha256": source_hash,
        "selection": selection,
        "template_version": FIXED_TEMPLATE_VERSION,
        "privacy_mode": privacy_mode,
        "sections": len(sections),
        "bullets": bullet_count,
        "contacts_included": len(contacts),
        "private_contact_file_used": private_contact_file_used,
        "private_contacts_added": private_contacts_added,
        "visible_strings_verified": len(visible_source),
    }
    return document, audit


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="Frozen resume JSON")
    parser.add_argument("--output", required=True, type=Path, help="Destination HTML")
    parser.add_argument(
        "--privacy-mode",
        choices=("privacy-minimized", "application-contact"),
        default="privacy-minimized",
    )
    parser.add_argument(
        "--expected-selection",
        choices=("B",),
        default="B",
        help="Expected frozen rewrite version; only job-task-mapping Version B is supported",
    )
    parser.add_argument(
        "--private-contact-file",
        type=Path,
        default=Path.home() / ".codex" / "job-profiles" / "default" / "private-contact.json",
        help=(
            "Local JSON used only for in-memory contact merge in application-contact mode; "
            "missing or empty files are ignored"
        ),
    )
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict):
            fail("top-level JSON value must be an object")
        frozen_source_hash = canonical_hash(data)
        render_data = copy.deepcopy(data)
        private_contacts: list[str] = []
        private_contact_file_used = False
        if args.privacy_mode == "application-contact":
            private_contacts, private_contact_file_used = load_private_contacts(
                args.private_contact_file
            )
            if private_contacts:
                candidate = render_data.get("candidate")
                if not isinstance(candidate, dict):
                    fail("candidate must be an object")
                existing = candidate.get("contacts", [])
                if existing is None:
                    existing = []
                if not isinstance(existing, list):
                    fail("candidate.contacts must be a list")
                candidate["contacts"] = list(dict.fromkeys([*existing, *private_contacts]))
        document, audit = validate_and_render(
            render_data,
            args.privacy_mode,
            args.expected_selection,
            source_hash=frozen_source_hash,
            private_contact_file_used=private_contact_file_used,
            private_contacts_added=len(private_contacts),
        )
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(document, encoding="utf-8", newline="\n")
        print(json.dumps(audit, ensure_ascii=False, indent=2))
        return 0
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
