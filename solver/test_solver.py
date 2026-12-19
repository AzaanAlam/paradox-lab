"""Tests for custom Stack/Queue structures and the DFS backtracking solver."""

import json
import sys
import unittest
from pathlib import Path

# Allow running directly as: python solver/test_solver.py
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from solver.rules import (
    AlibiConflictRule,
    PresenceRequiredRule,
    TimelineOverlapRule,
    alibi_conflict,
    presence_required,
    timeline_overlap,
)
from solver.solver import solve
from solver.structures import Queue, Stack


class TestStructures(unittest.TestCase):
    def test_stack_lifo(self):
        stack = Stack()
        self.assertTrue(stack.is_empty())

        stack.push("a")
        stack.push("b")
        stack.push("c")

        self.assertEqual(len(stack), 3)
        self.assertEqual(stack.peek(), "c")
        self.assertEqual(stack.pop(), "c")
        self.assertEqual(stack.pop(), "b")
        self.assertEqual(stack.pop(), "a")
        self.assertTrue(stack.is_empty())

        with self.assertRaises(IndexError):
            stack.pop()

    def test_queue_fifo(self):
        queue = Queue()
        self.assertTrue(queue.is_empty())

        queue.enqueue("first")
        queue.enqueue("second")
        queue.enqueue("third")

        self.assertEqual(len(queue), 3)
        self.assertEqual(queue.peek(), "first")
        self.assertEqual(queue.dequeue(), "first")
        self.assertEqual(queue.dequeue(), "second")
        self.assertEqual(queue.dequeue(), "third")
        self.assertTrue(queue.is_empty())

        with self.assertRaises(IndexError):
            queue.dequeue()


class TestRules(unittest.TestCase):
    def setUp(self):
        self.timeline = [
            {
                "event_id": "e1",
                "time": "21:00",
                "description": "Diamond stolen",
                "location": "museum",
            }
        ]

    def test_alibi_conflict_rule(self):
        rule = AlibiConflictRule()
        alibi_clue = {
            "clue_id": "c2",
            "description": "Carol was on a video call at 9pm",
            "linked_suspect_ids": ["s3"],
        }
        incriminating_clue = {
            "clue_id": "c3",
            "description": "Bob's badge opened the museum door at 9pm",
            "linked_suspect_ids": ["s2"],
        }

        passed, reason = rule.check("s3", alibi_clue, self.timeline)
        self.assertFalse(passed)
        self.assertIn("alibi_conflict", reason)

        passed_bob, reason_bob = alibi_conflict.check("s2", incriminating_clue, self.timeline)
        self.assertTrue(passed_bob)
        self.assertEqual(reason_bob, "")

    def test_presence_required_rule(self):
        rule = PresenceRequiredRule()
        absent_clue = {
            "clue_id": "c4",
            "description": "Bob was not at the museum at 9pm",
            "linked_suspect_ids": ["s2"],
        }
        present_clue = {
            "clue_id": "c3",
            "description": "Bob's badge opened the museum door at 9pm",
            "linked_suspect_ids": ["s2"],
        }

        passed, reason = rule.check("s2", absent_clue, self.timeline)
        self.assertFalse(passed)
        self.assertIn("presence_required", reason)

        passed_ok, reason_ok = presence_required.check("s2", present_clue, self.timeline)
        self.assertTrue(passed_ok)
        self.assertEqual(reason_ok, "")

    def test_timeline_overlap_rule(self):
        rule = TimelineOverlapRule()
        overlap_clue = {
            "clue_id": "c1",
            "description": "Alice was at the cafe at 9pm",
            "linked_suspect_ids": ["s1"],
        }
        same_place_clue = {
            "clue_id": "c3",
            "description": "Bob was at the museum at 9pm",
            "linked_suspect_ids": ["s2"],
        }

        passed, reason = rule.check("s1", overlap_clue, self.timeline)
        self.assertFalse(passed)
        self.assertIn("timeline_overlap", reason)

        passed_ok, reason_ok = timeline_overlap.check("s2", same_place_clue, self.timeline)
        self.assertTrue(passed_ok)
        self.assertEqual(reason_ok, "")


class TestSolver(unittest.TestCase):
    def test_example_case_finds_s2(self):
        case_path = REPO_ROOT / "shared" / "example_case.json"
        with case_path.open("r", encoding="utf-8") as f:
            case = json.load(f)

        result = solve(case)

        self.assertEqual(result["status"], "unique")
        self.assertEqual(result["candidate_solutions"], ["s2"])
        self.assertEqual(result["states_explored"], 3)
        self.assertIsInstance(result["trace"], list)
        self.assertGreater(len(result["trace"]), 0)

        # Verify trace entries match docs/contract.md
        first_step = result["trace"][0]
        self.assertEqual(first_step["step"], 1)
        self.assertEqual(first_step["action"], "consider")
        self.assertEqual(first_step["candidate"], "s1")

        reject_steps = [t for t in result["trace"] if t["action"] == "reject"]
        rejected_ids = [t["candidate"] for t in reject_steps]
        self.assertEqual(rejected_ids, ["s1", "s3"])
        for step in reject_steps:
            self.assertIn("reason", step)

    def test_example_case_public_without_solution_field(self):
        case_path = REPO_ROOT / "shared" / "example_case_public.json"
        with case_path.open("r", encoding="utf-8") as f:
            case = json.load(f)

        result = solve(case)

        self.assertEqual(result["status"], "unique")
        self.assertEqual(result["candidate_solutions"], ["s2"])
        self.assertEqual(result["states_explored"], 3)

    def test_ambiguous_case(self):
        case = {
            "case_id": "case_ambiguous",
            "title": "Two Suspects Left",
            "suspects": [
                {"suspect_id": "s1", "name": "Alice"},
                {"suspect_id": "s2", "name": "Bob"},
                {"suspect_id": "s3", "name": "Carol"},
            ],
            "clues": [
                {
                    "clue_id": "c1",
                    "description": "Alice was at the cafe at 9pm",
                    "linked_suspect_ids": ["s1"],
                },
            ],
            "timeline": [
                {
                    "event_id": "e1",
                    "time": "21:00",
                    "description": "Diamond stolen",
                    "location": "museum",
                }
            ],
        }

        result = solve(case)

        self.assertEqual(result["status"], "ambiguous")
        self.assertEqual(result["candidate_solutions"], ["s2", "s3"])
        self.assertEqual(result["states_explored"], 3)

    def test_unsolvable_case(self):
        case = {
            "case_id": "case_unsolvable",
            "title": "Everyone Has an Alibi",
            "suspects": [
                {"suspect_id": "s1", "name": "Alice"},
                {"suspect_id": "s2", "name": "Bob"},
            ],
            "clues": [
                {
                    "clue_id": "c1",
                    "description": "Alice was at the cafe at 9pm",
                    "linked_suspect_ids": ["s1"],
                },
                {
                    "clue_id": "c2",
                    "description": "Bob was not at the museum at 9pm",
                    "linked_suspect_ids": ["s2"],
                },
            ],
            "timeline": [
                {
                    "event_id": "e1",
                    "time": "21:00",
                    "description": "Diamond stolen",
                    "location": "museum",
                }
            ],
        }

        result = solve(case)

        self.assertEqual(result["status"], "unsolvable")
        self.assertEqual(result["candidate_solutions"], [])
        self.assertEqual(result["states_explored"], 2)


if __name__ == "__main__":
    unittest.main()
