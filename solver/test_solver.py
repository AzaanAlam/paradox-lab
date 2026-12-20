"""Tests for custom Stack/Queue structures and the DFS backtracking solver."""

import copy
import json
import sys
import unittest
from pathlib import Path

# Allow running directly as: python solver/test_solver.py
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from solver.benchmarks import run_all_benchmarks
from solver.graph import build_case_graph
from solver.rules import (
    AlibiConflictRule,
    PresenceRequiredRule,
    TimelineOverlapRule,
    alibi_conflict,
    presence_required,
    timeline_overlap,
)
from solver.solver import (
    compare_dfs_bfs,
    solve,
    solve_astar,
    solve_best_first,
    solve_bfs,
    what_if_disable_clue,
)
from solver.structures import HashTable, Queue, Stack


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

    def test_hash_table_put_get_update_delete_and_resize(self):
        ht = HashTable(initial_capacity=4)
        self.assertEqual(len(ht), 0)

        # Insert enough keys to trigger resizing
        for i in range(20):
            ht.put(f"k{i}", i * 10)

        self.assertEqual(len(ht), 20)
        self.assertTrue("k5" in ht)
        self.assertEqual(ht.get("k5"), 50)
        self.assertIsNone(ht.get("missing"))
        self.assertEqual(ht.get("missing", "fallback"), "fallback")

        # Update existing key
        ht.put("k5", 999)
        self.assertEqual(ht.get("k5"), 999)
        self.assertEqual(len(ht), 20)

        # Delete key
        ht.delete("k5")
        self.assertFalse("k5" in ht)
        self.assertEqual(len(ht), 19)

        with self.assertRaises(KeyError):
            ht.delete("k5")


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
        self.assertEqual(result["states_explored"], 7)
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
        self.assertEqual(result["states_explored"], 7)

    def _load_fixture(self):
        case_path = REPO_ROOT / "shared" / "example_case.json"
        with case_path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def test_ambiguous_case(self):
        # Edited copy of the fixture: remove Carol's alibi clue (c2)
        case = copy.deepcopy(self._load_fixture())
        case["clues"] = [c for c in case["clues"] if c["clue_id"] != "c2"]

        result = solve(case)

        self.assertEqual(result["status"], "ambiguous")
        self.assertEqual(result["candidate_solutions"], ["s2", "s3"])
        self.assertEqual(result["states_explored"], 7)

    def test_unsolvable_case(self):
        # Edited copy of the fixture: add a clue ruling out Bob (s2)
        case = copy.deepcopy(self._load_fixture())
        case["clues"].append(
            {
                "clue_id": "c4",
                "description": "Bob was not at the museum at 9pm",
                "linked_suspect_ids": ["s2"],
            }
        )

        result = solve(case)

        self.assertEqual(result["status"], "unsolvable")
        self.assertEqual(result["candidate_solutions"], [])
        self.assertEqual(result["states_explored"], 7)

    def test_trace_contains_consider_reject_backtrack_accept(self):
        case = self._load_fixture()
        result = solve(case)
        trace = result["trace"]

        actions = [entry["action"] for entry in trace]
        self.assertIn("consider", actions)
        self.assertIn("reject", actions)
        self.assertIn("backtrack", actions)
        self.assertIn("accept", actions)

        reject_steps = [entry for entry in trace if entry["action"] == "reject"]
        backtrack_steps = [entry for entry in trace if entry["action"] == "backtrack"]
        self.assertGreaterEqual(len(reject_steps), 1)
        self.assertGreaterEqual(len(backtrack_steps), 1)
        self.assertEqual([entry["candidate"] for entry in reject_steps], ["s1", "s3"])
        for entry in reject_steps:
            self.assertTrue(entry.get("reason"))
            self.assertTrue(entry.get("clue_id"))


class TestCaseGraph(unittest.TestCase):
    def test_fixture_graph_and_adjacency_list(self):
        case_path = REPO_ROOT / "shared" / "example_case.json"
        with case_path.open("r", encoding="utf-8") as f:
            case = json.load(f)

        graph = build_case_graph(case)

        node_types = {info["type"] for info in graph.nodes.values()}
        self.assertEqual(node_types, {"suspect", "clue", "place", "event"})

        self.assertIn(("s1", "contradicts"), graph.get_neighbors("c1"))
        self.assertIn(("s3", "contradicts"), graph.get_neighbors("c2"))
        self.assertIn(("s2", "points_to"), graph.get_neighbors("c3"))
        self.assertIn(("place:museum", "present_at"), graph.get_neighbors("e1"))
        self.assertIn(("place:cafe", "present_at"), graph.get_neighbors("s1"))
        self.assertIn(("place:museum", "present_at"), graph.get_neighbors("s2"))

        adj_text = graph.format_adjacency_list()
        self.assertIn("--points_to--> s2", adj_text)
        self.assertIn("--contradicts--> s1", adj_text)
        self.assertIn("--present_at--> place:museum", adj_text)


class TestBFSAndComparison(unittest.TestCase):
    def _load_fixture(self):
        case_path = REPO_ROOT / "shared" / "example_case.json"
        with case_path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def test_bfs_matches_dfs_on_fixture(self):
        case = self._load_fixture()
        dfs_res = solve(case)
        bfs_res = solve_bfs(case)

        self.assertEqual(bfs_res["status"], "unique")
        self.assertEqual(bfs_res["candidate_solutions"], ["s2"])
        self.assertEqual(bfs_res["status"], dfs_res["status"])
        self.assertEqual(bfs_res["candidate_solutions"], dfs_res["candidate_solutions"])
        self.assertEqual(bfs_res["states_explored"], dfs_res["states_explored"])

    def test_compare_dfs_bfs_table(self):
        case = self._load_fixture()
        comparison = compare_dfs_bfs(case, runs=10)

        self.assertEqual(len(comparison["rows"]), 2)
        self.assertIn("DFS (Stack)", comparison["table"])
        self.assertIn("BFS (Queue)", comparison["table"])
        self.assertIn("States Explored", comparison["table"])

    def test_minheap_clue_pruning_reduces_states_vs_dfs_and_bfs(self):
        # Circumstantial clues appear first; forensic & alibi exclusions appear last.
        case = {
            "case_id": "heap_pruning_test",
            "title": "Late Exclusions Case",
            "suspects": [
                {"suspect_id": "s1", "name": "Alice", "motive_strength": 0.9, "opportunity_score": 0.9, "alibi_reliability": 0.4},
                {"suspect_id": "s2", "name": "Bob", "motive_strength": 0.7, "opportunity_score": 0.75, "alibi_reliability": 0.45},
                {"suspect_id": "s3", "name": "Carol", "motive_strength": 0.3, "opportunity_score": 0.3, "alibi_reliability": 0.85},
            ],
            "clues": [
                {"clue_id": "c1", "description": "Alice argued near vault", "linked_suspect_ids": ["s1"], "type": "motive", "reliability": "verified"},
                {"clue_id": "c2", "description": "Alice seen near vault at 8pm", "linked_suspect_ids": ["s1"], "type": "incriminating", "reliability": "verified"},
                {"clue_id": "c3", "description": "Bob badge logged at vault", "linked_suspect_ids": ["s2"], "type": "incriminating", "reliability": "verified"},
                {"clue_id": "c4", "description": "Unverified tip about Carol", "linked_suspect_ids": ["s3"], "type": "statement", "reliability": "unverified"},
                {"clue_id": "c5", "description": "Forensics cleared Alice from vault", "linked_suspect_ids": ["s1"], "type": "exclusion", "reliability": "verified"},
                {"clue_id": "c6", "description": "Carol was at the cafe at 9pm", "linked_suspect_ids": ["s3"], "type": "alibi", "reliability": "verified", "time": "21:00", "location": "cafe"},
            ],
            "timeline": [{"event_id": "e1", "time": "21:00", "description": "Theft", "location": "vault"}],
        }
        dfs_res = solve(case)
        bfs_res = solve_bfs(case)
        best_res = solve_best_first(case)
        astar_res = solve_astar(case)

        self.assertEqual(dfs_res["candidate_solutions"], ["s2"])
        self.assertEqual(bfs_res["candidate_solutions"], ["s2"])
        self.assertEqual(best_res["candidate_solutions"], ["s2"])
        self.assertEqual(astar_res["candidate_solutions"], ["s2"])
        self.assertLess(best_res["states_explored"], dfs_res["states_explored"])
        self.assertLess(astar_res["states_explored"], bfs_res["states_explored"])


class TestWhatIf(unittest.TestCase):
    def _load_fixture(self):
        case_path = REPO_ROOT / "shared" / "example_case.json"
        with case_path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def test_disabling_key_clue_changes_status(self):
        case = self._load_fixture()
        report = what_if_disable_clue(case, "c1")

        self.assertTrue(report["clue_found"])
        self.assertEqual(report["original_status"], "unique")
        self.assertEqual(report["new_status"], "ambiguous")
        self.assertEqual(report["original_solutions"], ["s2"])
        self.assertEqual(report["new_solutions"], ["s1", "s2"])
        self.assertTrue(report["status_changed"])
        self.assertTrue(report["answer_changed"])

    def test_disabling_non_eliminating_clue_keeps_answer(self):
        case = self._load_fixture()
        report = what_if_disable_clue(case, "c3")

        self.assertTrue(report["clue_found"])
        self.assertEqual(report["original_status"], "unique")
        self.assertEqual(report["new_status"], "unique")
        self.assertFalse(report["status_changed"])
        self.assertFalse(report["answer_changed"])


class TestBenchmarks(unittest.TestCase):
    def test_benchmarks_run_and_docs_exist(self):
        rows, table = run_all_benchmarks(n=200)
        self.assertEqual(len(rows), 5)
        self.assertIn("Stack vs list", table)
        self.assertIn("Queue (list) vs collections.deque", table)
        self.assertIn("LinkedQueue (O(1)) vs deque", table)
        self.assertIn("HashTable vs dict", table)
        self.assertIn("MinHeap vs heapq", table)

        docs_file = REPO_ROOT / "docs" / "benchmarks.md"
        self.assertTrue(docs_file.exists())


if __name__ == "__main__":
    unittest.main()
