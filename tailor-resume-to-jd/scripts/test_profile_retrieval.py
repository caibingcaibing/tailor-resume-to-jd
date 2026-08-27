#!/usr/bin/env python3
"""Regression tests for hybrid candidate-profile retrieval."""

from __future__ import annotations

import unittest

import profile_store


def fact(key: str, claim: str, *tags: str) -> dict[str, object]:
    return {
        "key": key,
        "category": "experience",
        "claim": claim,
        "status": "source_verified",
        "tags": list(tags),
        "sources": ["fixture"],
    }


class HybridRetrievalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.concepts = profile_store.load_concepts()

    def make_profile(self) -> dict[str, object]:
        profile = profile_store.blank_profile()
        profile["facts"] = {
            "project.thermal.problem.error_source": fact(
                "project.thermal.problem.error_source",
                "定位高温条件下的测量误差来源，并比较不同参数的影响。",
                "误差分析",
            ),
            "project.thermal.action.retest": fact(
                "project.thermal.action.retest",
                "调整标定流程后完成复测并形成分析报告。",
                "复测",
            ),
            "project.control.method.matlab": fact(
                "project.control.method.matlab",
                "使用 MATLAB 编写脚本完成实验数据处理与自动化分析。",
                "MATLAB",
                "数据处理",
            ),
            "experience.review.action": fact(
                "experience.review.action",
                "参与设计评审，整理评审意见并跟踪问题项。",
                "方案评审",
            ),
            "project.optimization.action": fact(
                "project.optimization.action",
                "完成参数优化与验证，记录不同工况下的结果。",
                "参数优化",
            ),
        }
        return profile

    def test_cross_language_concept_retrieval(self) -> None:
        results = profile_store.hybrid_search(
            self.make_profile(), "root cause analysis", 5, self.concepts
        )
        self.assertEqual(results[0]["prefix"], "project.thermal")
        self.assertIn("problem.root_cause", results[0]["matched_concepts"])

    def test_adjacent_tool_retrieval_is_allowed(self) -> None:
        results = profile_store.hybrid_search(
            self.make_profile(), "Python 数据分析", 5, self.concepts
        )
        control = next(item for item in results if item["prefix"] == "project.control")
        self.assertIn("tool.computational_workflow", control["matched_concepts"])
        self.assertIn("concept", control["matched_by"])

    def test_chinese_ngram_retrieval(self) -> None:
        results = profile_store.hybrid_search(
            self.make_profile(), "参数优化验证", 5, self.concepts
        )
        optimization = next(
            item for item in results if item["prefix"] == "project.optimization"
        )
        self.assertIn("ngram", optimization["matched_by"])

    def test_prefix_aggregation_returns_one_experience(self) -> None:
        results = profile_store.hybrid_search(
            self.make_profile(), "误差来源 复测 分析报告", 10, self.concepts
        )
        thermal = [item for item in results if item["prefix"] == "project.thermal"]
        self.assertEqual(len(thermal), 1)
        self.assertEqual(len(thermal[0]["fact_keys"]), 2)

    def test_legacy_lexical_search_remains_available(self) -> None:
        results = profile_store.search(self.make_profile(), "MATLAB", 3)
        self.assertEqual(results[0]["key"], "project.control.method.matlab")
        self.assertGreater(results[0]["score"], 0)


if __name__ == "__main__":
    unittest.main()
