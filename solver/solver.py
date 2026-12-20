"""Multi-algorithm search & deduction solver for Paradox Lab.

Algorithms (all built on custom data structures from `solver/structures.py`):
  - DFS + Backtracking (`Stack`)
  - BFS (`LinkedQueue`)
  - Greedy Best-First Search (`MinHeap`, ordered by heuristic `h(n)`)
  - A* Search (`MinHeap`, ordered by `f(n) = g(n) + h(n)`, optionally ML-guided)

Also uses:
  - `HashTable` for O(1) clue-ID lookup and rule-evaluation memoization
  - `set` for visited-state deduplication
  - `SearchTree` to record branching, pruning, backtracking, and solution paths
"""

import json
from pathlib import Path
import sys
import time

# Allow running directly as: python solver/solver.py
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from solver.rules import ALIBI_PHRASES, NEGATION_PHRASES, evaluate_rules
from solver.structures import HashTable, LinkedQueue, MinHeap, SearchTree, Stack


def _determine_status(candidate_solutions):
    """Map surviving candidate solutions to unique, ambiguous, or unsolvable."""
    if len(candidate_solutions) == 1:
        return "unique"
    if len(candidate_solutions) > 1:
        return "ambiguous"
    return "unsolvable"


def _build_clue_index(clues):
    """Store clues in a custom HashTable keyed by clue_id for O(1) lookup."""
    table = HashTable(initial_capacity=max(8, len(clues) * 2))
    for clue in clues:
        cid = clue.get("clue_id", "")
        if cid:
            table.put(cid, clue)
    return table


def _default_heuristic(suspect, clues_remaining, total_clues, ml_scores=None):
    """Admissible-style priority heuristic `h(n)` (lower = more promising).

    When `ml_scores` is provided (dict suspect_id -> 0..1 probability),
    A* and Best-First prioritize higher-suspicion suspects first.
    Otherwise falls back to clue progress + suspect opportunity/motive traits.
    """
    sid = suspect["suspect_id"]
    if ml_scores and sid in ml_scores:
        prior_penalty = (1.0 - float(ml_scores[sid])) * max(1.0, total_clues * 0.6)
    else:
        motive = float(suspect.get("motive_strength") or 0.5)
        opp = float(suspect.get("opportunity_score") or 0.5)
        alibi_rel = float(suspect.get("alibi_reliability") or 0.5)
        suspicion = max(0.0, min(1.0, 0.35 * motive + 0.35 * opp + 0.3 * (1.0 - alibi_rel)))
        prior_penalty = (1.0 - suspicion) * max(1.0, total_clues * 0.6)

    return round(clues_remaining * 0.5 + prior_penalty, 3)


def _format_frontier_item(item):
    """Format a frontier entry into a compact JSON-serializable string."""
    if isinstance(item, tuple) and len(item) >= 2:
        # Either (suspect_id, clue_index, ...) or (priority, (suspect_id, clue_index, ...))
        if isinstance(item[1], tuple):
            prio = item[0]
            sid, cidx = item[1][0], item[1][1]
            return f"{sid}@c{cidx} (p={prio:.2f})"
        return f"{item[0]}@c{item[1]}"
    return str(item)


def _memo_evaluate(cache, suspect_id, clue, timeline, rules):
    """Check rules with custom HashTable memoization."""
    key = (suspect_id, clue.get("clue_id", ""))
    cached = cache.get(key)
    if cached is not None:
        return cached
    result = evaluate_rules(suspect_id, clue, timeline, rules=rules)
    cache.put(key, result)
    return result


def solve(case, rules=None, find_first=False):
    """DFS with backtracking using custom Stack, HashTable, set, and SearchTree."""
    suspects = case.get("suspects", [])
    clues = case.get("clues", [])
    timeline = case.get("timeline", [])

    _build_clue_index(clues)
    rule_cache = HashTable(initial_capacity=max(16, len(suspects) * len(clues) * 2))
    visited = set()
    tree = SearchTree(root_label=f"DFS Start ({len(suspects)} suspects, {len(clues)} clues)")

    candidate_solutions = []
    trace = []
    states_explored = 0
    max_frontier = 0
    step = 0

    stack = Stack()
    for suspect in reversed(suspects):
        sid = suspect["suspect_id"]
        node = tree.add_child(
            tree.root.node_id,
            label=f"Consider {suspect.get('name', sid)} ({sid})",
            status="explored",
            suspect_id=sid,
        )
        stack.push((sid, 0, node.node_id))

    while not stack.is_empty():
        max_frontier = max(max_frontier, len(stack))
        suspect_id, clue_index, node_id = stack.pop()

        state_key = (suspect_id, clue_index)
        if state_key in visited:
            continue
        visited.add(state_key)
        states_explored += 1

        if clue_index == 0:
            step += 1
            trace.append(
                {
                    "step": step,
                    "action": "consider",
                    "candidate": suspect_id,
                    "node_id": node_id,
                    "frontier": [_format_frontier_item(x) for x in stack.snapshot()],
                }
            )

        if clue_index == len(clues):
            candidate_solutions.append(suspect_id)
            tree.set_status(node_id, "valid", reason="Survived all verified clues")
            step += 1
            trace.append(
                {
                    "step": step,
                    "action": "accept",
                    "candidate": suspect_id,
                    "node_id": node_id,
                    "frontier": [_format_frontier_item(x) for x in stack.snapshot()],
                }
            )
            if find_first:
                break
            continue

        clue = clues[clue_index]
        cid = clue.get("clue_id", f"c{clue_index + 1}")
        passed, rule_name, reason = _memo_evaluate(rule_cache, suspect_id, clue, timeline, rules)

        if not passed:
            child = tree.add_child(
                node_id,
                label=f"{cid}: REJECT ({rule_name})",
                status="rejected",
                suspect_id=suspect_id,
                clue_id=cid,
                reason=reason,
            )
            step += 1
            trace.append(
                {
                    "step": step,
                    "action": "reject",
                    "candidate": suspect_id,
                    "clue_id": cid,
                    "rule": rule_name,
                    "reason": reason,
                    "node_id": child.node_id,
                    "frontier": [_format_frontier_item(x) for x in stack.snapshot()],
                }
            )
            tree.set_status(node_id, "backtracked", reason=f"Backtracked after {rule_name}")
            step += 1
            trace.append(
                {
                    "step": step,
                    "action": "backtrack",
                    "candidate": suspect_id,
                    "reason": f"Backtracking after {rule_name} contradiction",
                    "node_id": node_id,
                    "frontier": [_format_frontier_item(x) for x in stack.snapshot()],
                }
            )
            continue

        child = tree.add_child(
            node_id,
            label=f"{cid}: pass",
            status="explored",
            suspect_id=suspect_id,
            clue_id=cid,
        )
        stack.push((suspect_id, clue_index + 1, child.node_id))

    return {
        "status": _determine_status(candidate_solutions),
        "candidate_solutions": candidate_solutions,
        "states_explored": states_explored,
        "max_frontier": max_frontier,
        "trace": trace,
        "search_tree": tree.to_dict(),
        "find_first": find_first,
    }


def solve_bfs(case, rules=None, find_first=False):
    """Level-by-level BFS using custom O(1) LinkedQueue, HashTable, set, and SearchTree."""
    suspects = case.get("suspects", [])
    clues = case.get("clues", [])
    timeline = case.get("timeline", [])

    _build_clue_index(clues)
    rule_cache = HashTable(initial_capacity=max(16, len(suspects) * len(clues) * 2))
    visited = set()
    tree = SearchTree(root_label=f"BFS Start ({len(suspects)} suspects, {len(clues)} clues)")

    candidate_solutions = []
    trace = []
    states_explored = 0
    max_frontier = 0
    step = 0

    queue = LinkedQueue()
    for suspect in suspects:
        sid = suspect["suspect_id"]
        node = tree.add_child(
            tree.root.node_id,
            label=f"Consider {suspect.get('name', sid)} ({sid})",
            status="explored",
            suspect_id=sid,
        )
        queue.enqueue((sid, 0, node.node_id))

    while not queue.is_empty():
        max_frontier = max(max_frontier, len(queue))
        suspect_id, clue_index, node_id = queue.dequeue()

        state_key = (suspect_id, clue_index)
        if state_key in visited:
            continue
        visited.add(state_key)
        states_explored += 1

        if clue_index == 0:
            step += 1
            trace.append(
                {
                    "step": step,
                    "action": "consider",
                    "candidate": suspect_id,
                    "node_id": node_id,
                    "frontier": [_format_frontier_item(x) for x in queue.snapshot()],
                }
            )

        if clue_index == len(clues):
            candidate_solutions.append(suspect_id)
            tree.set_status(node_id, "valid", reason="Survived all verified clues")
            step += 1
            trace.append(
                {
                    "step": step,
                    "action": "accept",
                    "candidate": suspect_id,
                    "node_id": node_id,
                    "frontier": [_format_frontier_item(x) for x in queue.snapshot()],
                }
            )
            if find_first:
                break
            continue

        clue = clues[clue_index]
        cid = clue.get("clue_id", f"c{clue_index + 1}")
        passed, rule_name, reason = _memo_evaluate(rule_cache, suspect_id, clue, timeline, rules)

        if not passed:
            child = tree.add_child(
                node_id,
                label=f"{cid}: REJECT ({rule_name})",
                status="rejected",
                suspect_id=suspect_id,
                clue_id=cid,
                reason=reason,
            )
            step += 1
            trace.append(
                {
                    "step": step,
                    "action": "reject",
                    "candidate": suspect_id,
                    "clue_id": cid,
                    "rule": rule_name,
                    "reason": reason,
                    "node_id": child.node_id,
                    "frontier": [_format_frontier_item(x) for x in queue.snapshot()],
                }
            )
            continue

        child = tree.add_child(
            node_id,
            label=f"{cid}: pass",
            status="explored",
            suspect_id=suspect_id,
            clue_id=cid,
        )
        queue.enqueue((suspect_id, clue_index + 1, child.node_id))

    return {
        "status": _determine_status(candidate_solutions),
        "candidate_solutions": candidate_solutions,
        "states_explored": states_explored,
        "max_frontier": max_frontier,
        "trace": trace,
        "search_tree": tree.to_dict(),
        "find_first": find_first,
    }


def _clue_pruning_priority(clue, index):
    """Score how aggressively a clue prunes suspects (smaller = check earlier).

    Verified alibi and forensic exclusion clues eliminate innocent candidates
    immediately, so scheduling them ahead of circumstantial clues with a MinHeap
    dramatically reduces wasted state expansions in Best-First and A* search.
    """
    reliability = str(clue.get("reliability") or "").lower()
    ctype = str(clue.get("type") or "").lower()

    if reliability not in ("unverified", "unresolved"):
        if ctype in ("exclusion", "eliminates", "forensic_exclusion", "alibi"):
            return (0, index)
        if clue.get("required_suspect_ids") is not None:
            return (0, index)

    if not ctype:
        desc = str(clue.get("description") or "").lower()
        if any(p in desc for p in NEGATION_PHRASES) or any(p in desc for p in ALIBI_PHRASES):
            return (1, index)

    return (2, index)


def _solve_priority(case, mode="astar", rules=None, ml_scores=None, find_first=False):
    """Best-First (`h(n)`) or A* (`f(n) = g(n) + h(n)`) search using custom MinHeap.

    Uses a second MinHeap to schedule high-pruning exclusion clues before
    circumstantial/supporting clues so innocent branches fail fast.
    """
    suspects = case.get("suspects", [])
    raw_clues = case.get("clues", [])
    timeline = case.get("timeline", [])
    suspect_by_id = {s["suspect_id"]: s for s in suspects}

    # Order clues by pruning power using our hand-written MinHeap.
    clue_heap = MinHeap()
    for orig_idx, clue in enumerate(raw_clues):
        clue_heap.push(_clue_pruning_priority(clue, orig_idx), clue)
    clues = []
    while not clue_heap.is_empty():
        _, ordered_clue = clue_heap.pop()
        clues.append(ordered_clue)

    _build_clue_index(clues)
    rule_cache = HashTable(initial_capacity=max(16, len(suspects) * len(clues) * 2))
    visited = set()

    label_title = "A*" if mode == "astar" else "Best-First"
    tree = SearchTree(root_label=f"{label_title} Start (MinHeap)")

    candidate_solutions = []
    trace = []
    states_explored = 0
    max_frontier = 0
    step = 0
    total_clues = len(clues)

    heap = MinHeap()
    for suspect in suspects:
        sid = suspect["suspect_id"]
        g = 0.0
        h = _default_heuristic(suspect, total_clues, total_clues, ml_scores=ml_scores)
        f = g + h if mode == "astar" else h
        node = tree.add_child(
            tree.root.node_id,
            label=f"Consider {suspect.get('name', sid)} ({sid}) [f={f:.2f}]",
            status="explored",
            suspect_id=sid,
            g_cost=g,
            h_cost=h,
            f_cost=f,
        )
        heap.push(f, (sid, 0, node.node_id, g))

    while not heap.is_empty():
        max_frontier = max(max_frontier, len(heap))
        priority, (suspect_id, clue_index, node_id, g_cost) = heap.pop()

        state_key = (suspect_id, clue_index)
        if state_key in visited:
            continue
        visited.add(state_key)
        states_explored += 1

        if clue_index == 0:
            step += 1
            trace.append(
                {
                    "step": step,
                    "action": "consider",
                    "candidate": suspect_id,
                    "priority": round(priority, 3),
                    "node_id": node_id,
                    "frontier": [_format_frontier_item(x) for x in heap.snapshot()],
                }
            )

        if clue_index == total_clues:
            candidate_solutions.append(suspect_id)
            tree.set_status(node_id, "valid", reason="Lowest-cost consistent explanation")
            step += 1
            trace.append(
                {
                    "step": step,
                    "action": "accept",
                    "candidate": suspect_id,
                    "priority": round(priority, 3),
                    "node_id": node_id,
                    "frontier": [_format_frontier_item(x) for x in heap.snapshot()],
                }
            )
            if find_first:
                break
            continue

        clue = clues[clue_index]
        cid = clue.get("clue_id", f"c{clue_index + 1}")
        passed, rule_name, reason = _memo_evaluate(rule_cache, suspect_id, clue, timeline, rules)

        if not passed:
            child = tree.add_child(
                node_id,
                label=f"{cid}: REJECT ({rule_name})",
                status="rejected",
                suspect_id=suspect_id,
                clue_id=cid,
                reason=reason,
                g_cost=g_cost + 1.0,
                h_cost=0.0,
                f_cost=priority,
            )
            step += 1
            trace.append(
                {
                    "step": step,
                    "action": "reject",
                    "candidate": suspect_id,
                    "clue_id": cid,
                    "rule": rule_name,
                    "reason": reason,
                    "priority": round(priority, 3),
                    "node_id": child.node_id,
                    "frontier": [_format_frontier_item(x) for x in heap.snapshot()],
                }
            )
            continue

        next_g = g_cost + 0.35
        next_h = _default_heuristic(
            suspect_by_id[suspect_id],
            total_clues - (clue_index + 1),
            total_clues,
            ml_scores=ml_scores,
        )
        next_f = next_g + next_h if mode == "astar" else next_h
        child = tree.add_child(
            node_id,
            label=f"{cid}: pass [f={next_f:.2f}]",
            status="explored",
            suspect_id=suspect_id,
            clue_id=cid,
            g_cost=next_g,
            h_cost=next_h,
            f_cost=next_f,
        )
        heap.push(next_f, (suspect_id, clue_index + 1, child.node_id, next_g))

    return {
        "status": _determine_status(candidate_solutions),
        "candidate_solutions": candidate_solutions,
        "states_explored": states_explored,
        "max_frontier": max_frontier,
        "trace": trace,
        "search_tree": tree.to_dict(),
        "find_first": find_first,
    }


def solve_best_first(case, rules=None, ml_scores=None, find_first=False):
    """Greedy Best-First Search using custom MinHeap ordered by heuristic `h(n)`."""
    return _solve_priority(case, mode="best_first", rules=rules, ml_scores=ml_scores, find_first=find_first)


def solve_astar(case, rules=None, ml_scores=None, find_first=False):
    """A* Search using custom MinHeap ordered by `f(n) = g(n) + h(n)`."""
    return _solve_priority(case, mode="astar", rules=rules, ml_scores=ml_scores, find_first=find_first)


def get_solver_fn(algorithm="dfs"):
    """Map algorithm key to its solver callable."""
    algo = (algorithm or "dfs").strip().lower()
    mapping = {
        "dfs": solve,
        "bfs": solve_bfs,
        "best_first": solve_best_first,
        "astar": solve_astar,
    }
    return mapping.get(algo, solve)


def compare_algorithms(case, runs=50, ml_scores=None, find_first=False):
    """Run DFS, BFS, Best-First, and A* on the same case and return comparison data."""
    specs = [
        ("dfs", "DFS (Stack)", lambda: solve(case, find_first=find_first)),
        ("bfs", "BFS (LinkedQueue)", lambda: solve_bfs(case, find_first=find_first)),
        (
            "best_first",
            "Best-First (MinHeap)",
            lambda: solve_best_first(case, ml_scores=ml_scores, find_first=find_first),
        ),
        (
            "astar",
            "A* (ML MinHeap)",
            lambda: solve_astar(case, ml_scores=ml_scores, find_first=find_first),
        ),
    ]

    rows = []
    results = {}
    for key, label, runner in specs:
        start = time.perf_counter()
        res = None
        for _ in range(runs):
            res = runner()
        avg_ms = ((time.perf_counter() - start) / runs) * 1000
        results[key] = res
        rows.append(
            {
                "key": key,
                "algorithm": label,
                "status": res["status"],
                "solutions": res["candidate_solutions"],
                "states_explored": res["states_explored"],
                "max_frontier": res["max_frontier"],
                "trace_steps": len(res["trace"]),
                "runtime_ms": round(avg_ms, 4),
            }
        )

    lines = [
        "| Algorithm | Status | Solutions | States Explored | Max Frontier | Avg Runtime (ms) |",
        "| --- | --- | --- | ---: | ---: | ---: |",
    ]
    for row in rows:
        sols = ", ".join(row["solutions"]) if row["solutions"] else "none"
        lines.append(
            f"| {row['algorithm']} | {row['status']} | {sols} | {row['states_explored']} | {row['max_frontier']} | {row['runtime_ms']:.4f} |"
        )

    return {
        "rows": rows,
        "table": "\n".join(lines),
        "dfs_result": results["dfs"],
        "bfs_result": results["bfs"],
        "best_first_result": results["best_first"],
        "astar_result": results["astar"],
        "mode": "first" if find_first else "exhaustive",
    }


def compare_dfs_bfs(case, runs=100):
    """Backward-compatible helper comparing DFS and BFS on the same case."""
    dfs_start = time.perf_counter()
    dfs_result = None
    for _ in range(runs):
        dfs_result = solve(case)
    dfs_ms = ((time.perf_counter() - dfs_start) / runs) * 1000

    bfs_start = time.perf_counter()
    bfs_result = None
    for _ in range(runs):
        bfs_result = solve_bfs(case)
    bfs_ms = ((time.perf_counter() - bfs_start) / runs) * 1000

    rows = [
        {
            "key": "dfs",
            "algorithm": "DFS (Stack)",
            "status": dfs_result["status"],
            "solutions": dfs_result["candidate_solutions"],
            "states_explored": dfs_result["states_explored"],
            "max_frontier": dfs_result["max_frontier"],
            "trace_steps": len(dfs_result["trace"]),
            "runtime_ms": round(dfs_ms, 4),
        },
        {
            "key": "bfs",
            "algorithm": "BFS (Queue)",
            "status": bfs_result["status"],
            "solutions": bfs_result["candidate_solutions"],
            "states_explored": bfs_result["states_explored"],
            "max_frontier": bfs_result["max_frontier"],
            "trace_steps": len(bfs_result["trace"]),
            "runtime_ms": round(bfs_ms, 4),
        },
    ]

    lines = [
        "| Algorithm | Status | Solutions | States Explored | Avg Runtime (ms) |",
        "| --- | --- | --- | ---: | ---: |",
    ]
    for row in rows:
        sols = ", ".join(row["solutions"]) if row["solutions"] else "none"
        lines.append(
            f"| {row['algorithm']} | {row['status']} | {sols} | {row['states_explored']} | {row['runtime_ms']:.4f} |"
        )

    return {
        "rows": rows,
        "table": "\n".join(lines),
        "dfs_result": dfs_result,
        "bfs_result": bfs_result,
    }


def evaluate_theory(case, suspect_id, linked_clue_ids=None, rules=None):
    """Test a single player-proposed suspect theory against case clues (no culprit leak)."""
    suspects = case.get("suspects", [])
    clues = case.get("clues", [])
    timeline = case.get("timeline", [])
    suspect = next((s for s in suspects if s["suspect_id"] == suspect_id), None)
    if suspect is None:
        return None

    selected_set = set(linked_clue_ids) if linked_clue_ids else None
    consistent_clues = []
    contradicting_clues = []
    trace = []
    step = 0

    for clue in clues:
        cid = clue.get("clue_id", "")
        is_linked = suspect_id in clue.get("linked_suspect_ids", [])
        if selected_set is not None and cid not in selected_set and not is_linked:
            continue

        passed, rule_name, reason = evaluate_rules(suspect_id, clue, timeline, rules=rules)
        entry = {
            "clue_id": cid,
            "description": clue.get("description", ""),
            "consistent": passed,
            "rule": rule_name or None,
            "reason": reason or None,
            "reliability": clue.get("reliability"),
        }
        step += 1
        if passed:
            consistent_clues.append(entry)
            trace.append({"step": step, "action": "consider", "candidate": suspect_id, "clue_id": cid})
        else:
            contradicting_clues.append(entry)
            trace.append(
                {
                    "step": step,
                    "action": "reject",
                    "candidate": suspect_id,
                    "clue_id": cid,
                    "rule": rule_name,
                    "reason": reason,
                }
            )

    verdict = "contradicted" if contradicting_clues else "consistent"
    full_status = solve(case, rules=rules)["status"]

    return {
        "suspect_id": suspect_id,
        "suspect_name": suspect.get("name", suspect_id),
        "verdict": verdict,
        "consistent_clues": consistent_clues,
        "contradicting_clues": contradicting_clues,
        "status": full_status,
        "trace": trace,
    }


def what_if_disable_clues(case, disabled_clue_ids, algorithm="dfs", ml_scores=None, find_first=False):
    """Disable one or more clues, rerun the chosen solver, and compare results."""
    disabled_set = set(disabled_clue_ids or [])
    original_clues = case.get("clues", [])
    remaining_clues = [c for c in original_clues if c.get("clue_id") not in disabled_set]

    modified_case = dict(case)
    modified_case["clues"] = remaining_clues

    algo = (algorithm or "dfs").strip().lower()
    if algo in ("best_first", "astar"):
        runner = lambda c: _solve_priority(c, mode=algo, ml_scores=ml_scores, find_first=find_first)
    else:
        base_fn = get_solver_fn(algo)
        runner = lambda c: base_fn(c, find_first=find_first)

    original_result = runner(case)
    new_result = runner(modified_case)

    status_changed = original_result["status"] != new_result["status"]
    solutions_changed = (
        original_result["candidate_solutions"] != new_result["candidate_solutions"]
    )

    return {
        "disabled_clue_ids": sorted(disabled_set),
        "clues_removed_count": len(original_clues) - len(remaining_clues),
        "original_status": original_result["status"],
        "new_status": new_result["status"],
        "original_solutions": original_result["candidate_solutions"],
        "new_solutions": new_result["candidate_solutions"],
        "status_changed": status_changed,
        "answer_changed": status_changed or solutions_changed,
        "original_result": original_result,
        "new_result": new_result,
    }


def what_if_disable_clue(case, clue_id, algorithm="dfs"):
    """Disable one clue by clue_id (backward-compatible wrapper)."""
    report = what_if_disable_clues(case, [clue_id], algorithm=algorithm)
    report["disabled_clue_id"] = clue_id
    report["clue_found"] = report["clues_removed_count"] > 0
    return report


if __name__ == "__main__":
    fixture_path = REPO_ROOT / "shared" / "example_case.json"
    with fixture_path.open("r", encoding="utf-8") as f:
        example_case = json.load(f)

    comparison = compare_algorithms(example_case, runs=200, find_first=True)
    print("4-Algorithm Comparison (find_first=True) on shared/example_case.json:\n")
    print(comparison["table"])
