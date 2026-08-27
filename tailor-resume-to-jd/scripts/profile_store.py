#!/usr/bin/env python3
"""Deterministic local evidence-profile storage for resume tailoring."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SCHEMA_VERSION = 1
ALLOWED_STATUS = {"source_verified", "user_confirmed"}
BLOCKED_CATEGORIES = {"contact", "credential", "sensitive_demographic"}
DEFAULT_CONCEPTS = Path(__file__).resolve().parent.parent / "assets" / "retrieval-concepts.json"
RRF_K = 60


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def default_root() -> Path:
    return Path.home() / ".codex" / "job-profiles" / "default"


def blank_profile() -> dict[str, Any]:
    timestamp = now_iso()
    return {
        "schema_version": SCHEMA_VERSION,
        "profile_id": "default",
        "created_at": timestamp,
        "updated_at": timestamp,
        "privacy": {
            "store_job_relevant_facts_only": True,
            "exclude_contact_and_sensitive_demographics": True,
        },
        "facts": {},
        "conflicts": [],
    }


def profile_path(root: Path) -> Path:
    return root / "profile.json"


def load_profile(root: Path) -> dict[str, Any]:
    path = profile_path(root)
    if not path.exists():
        return blank_profile()
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema_version") != SCHEMA_VERSION:
        raise ValueError(f"Unsupported schema_version: {data.get('schema_version')}")
    data.setdefault("facts", {})
    data.setdefault("conflicts", [])
    return data


def save_profile(root: Path, profile: dict[str, Any]) -> None:
    root.mkdir(parents=True, exist_ok=True)
    profile["updated_at"] = now_iso()
    profile_path(root).write_text(
        json.dumps(profile, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKC", value)
    value = value.replace("‐", "-").replace("‑", "-").replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", " ", value.strip()).casefold()


def validate_fact(raw: dict[str, Any]) -> dict[str, Any]:
    required = ("key", "category", "claim", "status")
    missing = [name for name in required if not str(raw.get(name, "")).strip()]
    if missing:
        raise ValueError(f"Fact missing fields {missing}: {raw}")
    status = str(raw["status"])
    category = str(raw["category"])
    if status not in ALLOWED_STATUS:
        raise ValueError(f"Unsupported fact status: {status}")
    if category in BLOCKED_CATEGORIES or raw.get("sensitive") is True:
        raise ValueError(f"Blocked sensitive fact category: {category}")
    return {
        "key": str(raw["key"]).strip(),
        "category": category.strip(),
        "claim": str(raw["claim"]).strip(),
        "status": status,
        "tags": sorted({str(tag).strip() for tag in raw.get("tags", []) if str(tag).strip()}),
        "sources": sorted({str(src).strip() for src in raw.get("sources", []) if str(src).strip()}),
        "updated_at": now_iso(),
    }


def read_payload(input_name: str) -> list[dict[str, Any]]:
    text = sys.stdin.read() if input_name == "-" else Path(input_name).read_text(encoding="utf-8")
    text = text.lstrip("\ufeff")
    payload = json.loads(text)
    facts = payload.get("facts", payload) if isinstance(payload, dict) else payload
    if not isinstance(facts, list):
        raise ValueError("Input must be a JSON list or an object with a facts list")
    return [validate_fact(item) for item in facts]


def merge_facts(profile: dict[str, Any], incoming: list[dict[str, Any]]) -> dict[str, int]:
    stats = Counter(added=0, merged=0, conflicted=0)
    facts = profile["facts"]
    for fact in incoming:
        key = fact["key"]
        existing = facts.get(key)
        if existing is None:
            facts[key] = fact
            stats["added"] += 1
            continue
        if normalize(existing["claim"]) == normalize(fact["claim"]):
            existing["tags"] = sorted(set(existing.get("tags", [])) | set(fact["tags"]))
            existing["sources"] = sorted(set(existing.get("sources", [])) | set(fact["sources"]))
            if fact["status"] == "user_confirmed":
                existing["status"] = "user_confirmed"
            existing["updated_at"] = now_iso()
            stats["merged"] += 1
            continue
        conflict = {
            "key": key,
            "existing_claim": existing["claim"],
            "incoming_claim": fact["claim"],
            "incoming_status": fact["status"],
            "incoming_sources": fact["sources"],
            "detected_at": now_iso(),
            "resolution": None,
        }
        duplicate = any(
            item.get("key") == key
            and normalize(item.get("incoming_claim", "")) == normalize(fact["claim"])
            and item.get("resolution") is None
            for item in profile["conflicts"]
        )
        if not duplicate:
            profile["conflicts"].append(conflict)
        stats["conflicted"] += 1
    return dict(stats)


def query_terms(text: str) -> list[str]:
    normalized = normalize(text)
    return re.findall(r"[a-z0-9][a-z0-9+#.\-]*|[\u3400-\u4dbf\u4e00-\u9fff]+", normalized)


def chinese_ngrams(text: str, minimum: int = 2, maximum: int = 4) -> set[str]:
    grams: set[str] = set()
    for run in re.findall(r"[\u3400-\u4dbf\u4e00-\u9fff]+", normalize(text)):
        for size in range(minimum, maximum + 1):
            if len(run) < size:
                continue
            grams.update(run[index : index + size] for index in range(len(run) - size + 1))
    return grams


def load_concepts(path: Path = DEFAULT_CONCEPTS) -> dict[str, tuple[str, ...]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    concepts = payload.get("concepts", [])
    if not isinstance(concepts, list):
        raise ValueError("retrieval concept table must contain a concepts list")
    output: dict[str, tuple[str, ...]] = {}
    for item in concepts:
        concept_id = str(item.get("id", "")).strip()
        terms = tuple(
            dict.fromkeys(
                normalize(str(term))
                for term in item.get("terms", [])
                if str(term).strip()
            )
        )
        if not concept_id or not terms:
            raise ValueError(f"invalid retrieval concept entry: {item}")
        if concept_id in output:
            raise ValueError(f"duplicate retrieval concept id: {concept_id}")
        output[concept_id] = terms
    return output


def concept_matches(text: str, concepts: dict[str, tuple[str, ...]]) -> dict[str, list[str]]:
    normalized = normalize(text)
    matches: dict[str, list[str]] = {}
    for concept_id, terms in concepts.items():
        hits = [term for term in terms if term in normalized]
        if hits:
            matches[concept_id] = hits
    return matches


def fact_text(key: str, fact: dict[str, Any]) -> str:
    return " ".join(
        [
            key,
            str(fact.get("category", "")),
            str(fact.get("claim", "")),
            *[str(tag) for tag in fact.get("tags", [])],
        ]
    )


def experience_prefix(key: str) -> str:
    parts = [part for part in key.strip().strip(".").split(".") if part]
    if len(parts) >= 2:
        return ".".join(parts[:2])
    return parts[0] if parts else key


def _lexical_rank(profile: dict[str, Any], query: str) -> list[dict[str, Any]]:
    terms = query_terms(query)
    ranked = []
    for key, fact in profile["facts"].items():
        hay_claim = normalize(str(fact.get("claim", "")))
        hay_tags = normalize(" ".join(fact.get("tags", [])))
        hay_meta = normalize(f"{key} {fact.get('category', '')}")
        matched = sorted(
            {
                term
                for term in terms
                if term in hay_tags or term in hay_claim or term in hay_meta
            }
        )
        score = sum(4 for term in terms if term in hay_tags)
        score += sum(2 for term in terms if term in hay_claim)
        score += sum(1 for term in terms if term in hay_meta)
        if score:
            ranked.append(
                {"key": key, "fact": fact, "raw_score": float(score), "matched_terms": matched}
            )
    return sorted(ranked, key=lambda item: (-item["raw_score"], item["key"]))


def _ngram_rank(profile: dict[str, Any], query: str) -> list[dict[str, Any]]:
    query_grams = chinese_ngrams(query)
    if not query_grams:
        return []
    ranked = []
    for key, fact in profile["facts"].items():
        candidate_grams = chinese_ngrams(fact_text(key, fact))
        overlap = query_grams & candidate_grams
        if not overlap:
            continue
        score = len(overlap) / math.sqrt(len(query_grams) * len(candidate_grams))
        ranked.append(
            {
                "key": key,
                "fact": fact,
                "raw_score": score,
                "matched_terms": sorted(overlap),
            }
        )
    return sorted(ranked, key=lambda item: (-item["raw_score"], item["key"]))


def _concept_rank(
    profile: dict[str, Any], query: str, concepts: dict[str, tuple[str, ...]]
) -> list[dict[str, Any]]:
    query_matches = concept_matches(query, concepts)
    if not query_matches:
        return []
    ranked = []
    for key, fact in profile["facts"].items():
        candidate_matches = concept_matches(fact_text(key, fact), concepts)
        overlap = sorted(set(query_matches) & set(candidate_matches))
        if not overlap:
            continue
        candidate_hits = sorted(
            {term for concept_id in overlap for term in candidate_matches[concept_id]}
        )
        ranked.append(
            {
                "key": key,
                "fact": fact,
                "raw_score": float(len(overlap)),
                "matched_terms": candidate_hits,
                "matched_concepts": overlap,
            }
        )
    return sorted(ranked, key=lambda item: (-item["raw_score"], item["key"]))


def _aggregate_channel(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    prefixes: dict[str, dict[str, Any]] = {}
    for item in items:
        prefix = experience_prefix(item["key"])
        current = prefixes.get(prefix)
        if current is None:
            prefixes[prefix] = {
                "prefix": prefix,
                "raw_score": item["raw_score"],
                "seed": item,
                "fact_keys": [item["key"]],
                "matched_terms": set(item.get("matched_terms", [])),
                "matched_concepts": set(item.get("matched_concepts", [])),
            }
            continue
        current["fact_keys"].append(item["key"])
        current["matched_terms"].update(item.get("matched_terms", []))
        current["matched_concepts"].update(item.get("matched_concepts", []))
        if item["raw_score"] > current["raw_score"]:
            current["raw_score"] = item["raw_score"]
            current["seed"] = item
    return sorted(prefixes.values(), key=lambda item: (-item["raw_score"], item["prefix"]))


def hybrid_search(
    profile: dict[str, Any],
    query: str,
    limit: int,
    concepts: dict[str, tuple[str, ...]],
    rrf_k: int = RRF_K,
) -> list[dict[str, Any]]:
    channels = {
        "lexical": _aggregate_channel(_lexical_rank(profile, query)),
        "ngram": _aggregate_channel(_ngram_rank(profile, query)),
        "concept": _aggregate_channel(_concept_rank(profile, query, concepts)),
    }
    fused: dict[str, dict[str, Any]] = {}
    for channel_name, ranked in channels.items():
        for rank, candidate in enumerate(ranked, start=1):
            prefix = candidate["prefix"]
            output = fused.setdefault(
                prefix,
                {
                    "prefix": prefix,
                    "rrf_score": 0.0,
                    "matched_by": [],
                    "matched_terms": set(),
                    "matched_concepts": set(),
                    "fact_keys": set(),
                    "seed": candidate["seed"],
                    "best_channel_rank": rank,
                },
            )
            output["rrf_score"] += 1.0 / (rrf_k + rank)
            output["matched_by"].append(channel_name)
            output["matched_terms"].update(candidate["matched_terms"])
            output["matched_concepts"].update(candidate["matched_concepts"])
            output["fact_keys"].update(candidate["fact_keys"])
            if rank < output["best_channel_rank"]:
                output["best_channel_rank"] = rank
                output["seed"] = candidate["seed"]
    results = []
    for item in fused.values():
        seed = item["seed"]
        results.append(
            {
                "prefix": item["prefix"],
                "rrf_score": round(item["rrf_score"], 8),
                "matched_by": sorted(item["matched_by"]),
                "matched_terms": sorted(item["matched_terms"]),
                "matched_concepts": sorted(item["matched_concepts"]),
                "fact_keys": sorted(item["fact_keys"]),
                "seed_fact": {"key": seed["key"], **seed["fact"]},
            }
        )
    return sorted(results, key=lambda item: (-item["rrf_score"], item["prefix"]))[:limit]


def search(profile: dict[str, Any], query: str, limit: int) -> list[dict[str, Any]]:
    return [
        {"score": item["raw_score"], **item["fact"]}
        for item in _lexical_rank(profile, query)[:limit]
    ]


def cluster(profile: dict[str, Any], prefix: str) -> list[dict[str, Any]]:
    normalized_prefix = prefix.strip().rstrip(".")
    if not normalized_prefix:
        raise ValueError("Cluster prefix must not be empty")
    exact = normalized_prefix
    nested = normalized_prefix + "."
    results = [
        fact
        for key, fact in profile["facts"].items()
        if key == exact or key.startswith(nested)
    ]
    return sorted(results, key=lambda item: item["key"])


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=default_root())
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init")
    merge = sub.add_parser("merge")
    merge.add_argument("--input", required=True, help="JSON file or - for stdin")
    merge.add_argument("--dry-run", action="store_true")
    search_parser = sub.add_parser("search")
    search_parser.add_argument("--query", required=True)
    search_parser.add_argument("--limit", type=int, default=12)
    search_parser.add_argument("--mode", choices=("hybrid", "lexical"), default="hybrid")
    search_parser.add_argument("--concepts", type=Path, default=DEFAULT_CONCEPTS)
    cluster_parser = sub.add_parser("cluster")
    cluster_parser.add_argument("--prefix", required=True)
    sub.add_parser("summary")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    profile = load_profile(args.root)
    if args.command == "init":
        existed = profile_path(args.root).exists()
        if not existed:
            save_profile(args.root, profile)
        print(json.dumps({"profile": str(profile_path(args.root)), "created": not existed}, ensure_ascii=False))
        return 0
    if args.command == "merge":
        stats = merge_facts(profile, read_payload(args.input))
        if not args.dry_run:
            save_profile(args.root, profile)
        print(json.dumps({**stats, "dry_run": args.dry_run}, ensure_ascii=False))
        return 0
    if args.command == "search":
        if args.mode == "lexical":
            results = search(profile, args.query, args.limit)
        else:
            results = hybrid_search(
                profile,
                args.query,
                args.limit,
                load_concepts(args.concepts),
            )
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return 0
    if args.command == "cluster":
        print(json.dumps(cluster(profile, args.prefix), ensure_ascii=False, indent=2))
        return 0
    if args.command == "summary":
        categories = Counter(fact.get("category", "unknown") for fact in profile["facts"].values())
        output = {
            "profile": str(profile_path(args.root)),
            "fact_count": len(profile["facts"]),
            "categories": dict(sorted(categories.items())),
            "unresolved_conflicts": sum(1 for item in profile["conflicts"] if item.get("resolution") is None),
            "updated_at": profile.get("updated_at"),
        }
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
