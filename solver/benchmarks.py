"""Benchmarks comparing custom DSA structures vs Python built-ins.

Also includes a 4-algorithm comparison table (DFS, BFS, Best-First, A*) on
shared/example_case.json. Run directly with:
    python solver/benchmarks.py
"""

from collections import deque
import heapq
import json
import random
import sys
import time
from pathlib import Path

# Allow running directly as: python solver/benchmarks.py
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from solver.solver import compare_algorithms
from solver.structures import HashTable, LinkedQueue, MinHeap, Queue, Stack


def _time_ms(fn):
    """Run fn() once and return elapsed time in milliseconds."""
    start = time.perf_counter()
    fn()
    return (time.perf_counter() - start) * 1000


def benchmark_stack(n):
    def custom_run():
        s = Stack()
        for i in range(n):
            s.push(i)
        for _ in range(n):
            s.pop()

    def builtin_run():
        s = []
        for i in range(n):
            s.append(i)
        for _ in range(n):
            s.pop()

    return {
        "structure": "Stack vs list",
        "operations": f"{n:,} push + {n:,} pop",
        "custom_ms": round(_time_ms(custom_run), 3),
        "builtin_ms": round(_time_ms(builtin_run), 3),
    }


def benchmark_queue(n):
    def custom_run():
        q = Queue()
        for i in range(n):
            q.enqueue(i)
        for _ in range(n):
            q.dequeue()

    def builtin_run():
        q = deque()
        for i in range(n):
            q.append(i)
        for _ in range(n):
            q.popleft()

    return {
        "structure": "Queue (list) vs collections.deque",
        "operations": f"{n:,} enqueue + {n:,} dequeue",
        "custom_ms": round(_time_ms(custom_run), 3),
        "builtin_ms": round(_time_ms(builtin_run), 3),
    }


def benchmark_linked_queue(n):
    def custom_run():
        q = LinkedQueue()
        for i in range(n):
            q.enqueue(i)
        for _ in range(n):
            q.dequeue()

    def builtin_run():
        q = deque()
        for i in range(n):
            q.append(i)
        for _ in range(n):
            q.popleft()

    return {
        "structure": "LinkedQueue (O(1)) vs deque",
        "operations": f"{n:,} enqueue + {n:,} dequeue",
        "custom_ms": round(_time_ms(custom_run), 3),
        "builtin_ms": round(_time_ms(builtin_run), 3),
    }


def benchmark_hash_table(n):
    keys = [f"key_{i}" for i in range(n)]

    def custom_run():
        ht = HashTable()
        for i, key in enumerate(keys):
            ht.put(key, i)
        for key in keys:
            ht.get(key)
        for key in keys:
            ht.delete(key)

    def builtin_run():
        d = {}
        for i, key in enumerate(keys):
            d[key] = i
        for key in keys:
            d.get(key)
        for key in keys:
            del d[key]

    return {
        "structure": "HashTable vs dict",
        "operations": f"{n:,} put + {n:,} get + {n:,} delete",
        "custom_ms": round(_time_ms(custom_run), 3),
        "builtin_ms": round(_time_ms(builtin_run), 3),
    }


def benchmark_min_heap(n):
    rng = random.Random(42)
    values = [rng.random() for _ in range(n)]

    def custom_run():
        h = MinHeap()
        for i, val in enumerate(values):
            h.push(val, i)
        while not h.is_empty():
            h.pop()

    def builtin_run():
        h = []
        for i, val in enumerate(values):
            heapq.heappush(h, (val, i))
        while h:
            heapq.heappop(h)

    return {
        "structure": "MinHeap vs heapq",
        "operations": f"{n:,} push + {n:,} pop",
        "custom_ms": round(_time_ms(custom_run), 3),
        "builtin_ms": round(_time_ms(builtin_run), 3),
    }


def run_all_benchmarks(n=10000):
    """Run all data structure benchmarks and return rows + Markdown table."""
    rows = [
        benchmark_stack(n),
        benchmark_queue(n),
        benchmark_linked_queue(n),
        benchmark_hash_table(n),
        benchmark_min_heap(n),
    ]

    lines = [
        "| Comparison | Operations | Custom (ms) | Built-in (ms) | Ratio (Custom / Built-in) |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for row in rows:
        ratio = row["custom_ms"] / row["builtin_ms"] if row["builtin_ms"] > 0 else 0.0
        lines.append(
            f"| {row['structure']} | {row['operations']} | {row['custom_ms']:.3f} | {row['builtin_ms']:.3f} | {ratio:.2f}x |"
        )

    return rows, "\n".join(lines)


def build_docs_report(n=10000):
    """Generate the full Markdown report for docs/benchmarks.md."""
    _, ds_table = run_all_benchmarks(n=n)

    fixture_path = REPO_ROOT / "shared" / "example_case.json"
    with fixture_path.open("r", encoding="utf-8") as f:
        example_case = json.load(f)

    comp_first = compare_algorithms(example_case, runs=200, find_first=True)
    comp_all = compare_algorithms(example_case, runs=200, find_first=False)

    report = f"""# Solver Benchmarks & Search Comparison

Generated by running `python solver/benchmarks.py`.

## 1. Custom Data Structures vs Python Built-ins (N = {n:,})

{ds_table}

### Takeaways
- **Stack vs `list`**: Both push and pop in $O(1)$ amortized time.
- **Queue (list) vs `collections.deque`**: Using `list.pop(0)` shifts all remaining elements in $O(n)$, showing real overhead as $N$ grows.
- **LinkedQueue vs `collections.deque`**: Using head/tail pointers gives true $O(1)$ enqueue and dequeue.
- **HashTable vs `dict`**: Pure-Python separate chaining averages $O(1)$, vs C-optimized built-in `dict`.
- **MinHeap vs `heapq`**: Both push and pop in $O(\\log n)$ time; powers Best-First and A* search.

## 2. 4-Algorithm Comparison (`find_first=True`) on `shared/example_case.json`

{comp_first["table"]}

## 3. 4-Algorithm Comparison (Exhaustive) on `shared/example_case.json`

{comp_all["table"]}
"""
    return report


if __name__ == "__main__":
    markdown = build_docs_report(n=10000)
    print(markdown)
    docs_path = REPO_ROOT / "docs" / "benchmarks.md"
    docs_path.write_text(markdown, encoding="utf-8")
    print(f"Saved benchmark report to {docs_path}")
