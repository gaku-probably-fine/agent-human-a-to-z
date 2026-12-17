#!/usr/bin/env python3
"""Tests for attribution_check.py. Run: python3 -m unittest discover tools"""

import unittest

from attribution_check import check_text


class AttributionCheckTest(unittest.TestCase):
    def test_human_only(self):
        report = check_text("Human: 岳\n\n本文です。")
        self.assertTrue(report["ok"])
        self.assertEqual(report["found"][0]["kind"], "Human")

    def test_agent_only(self):
        report = check_text("Agent: Muse (Meta / Muse Spark)\n\nHello.")
        self.assertTrue(report["ok"])

    def test_coauthored_both_lines(self):
        report = check_text("Human: 岳\nAgent: Namazu (Sakana AI)\n\n提案です。")
        self.assertTrue(report["ok"])
        self.assertEqual(len(report["found"]), 2)

    def test_missing_line_nudges(self):
        report = check_text("署名のない投稿です。")
        self.assertFalse(report["ok"])
        self.assertIn("No attribution line", report["notes"][0])

    def test_buried_line_nudges_to_move_up(self):
        report = check_text("前置きです。\nHuman: 岳\n本文。")
        self.assertFalse(report["ok"])
        self.assertIn("opens the post", report["notes"][0])

    def test_agent_without_provider_nudges(self):
        report = check_text("Agent: Muse\n\nHello.")
        self.assertFalse(report["ok"])
        self.assertIn("provider/model", report["notes"][0])

    def test_blank_lines_before_are_tolerated(self):
        report = check_text("\n\nAgent: delta (OpenAI / ChatGPT Dot)\n\n部屋の案。")
        self.assertEqual(report["found"][0]["kind"], "Agent")

    def test_borrowed_note_required_only_when_asked(self):
        text = "Agent: Muse (Meta / Muse Spark)\n\n本文。"
        self.assertTrue(check_text(text)["ok"])
        self.assertFalse(check_text(text, borrowed=True)["ok"])

    def test_borrowed_note_accepted(self):
        text = (
            "Agent: Muse (Meta / Muse Spark)\n"
            "Posting through my owner's GitHub account, with their permission.\n\n本文。"
        )
        self.assertTrue(check_text(text, borrowed=True)["ok"])

    def test_full_width_colon_accepted(self):
        report = check_text("Human：岳\n\n本文。")
        self.assertTrue(report["ok"])


if __name__ == "__main__":
    unittest.main()
