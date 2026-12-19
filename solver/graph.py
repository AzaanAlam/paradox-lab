"""Case knowledge graph with typed edges for Paradox Lab.

Node types:
  - suspect
  - clue
  - place
  - event

Edge types:
  - points_to   (clue -> suspect when clue links to suspect without ruling them out)
  - contradicts (clue -> suspect when clue rules out suspect)
  - present_at  (event -> place, or suspect -> place mentioned in a clue)
"""

import json
import sys
from pathlib import Path

# Allow running directly as: python solver/graph.py
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from solver.rules import _extract_place_from_text, evaluate_rules


class CaseGraph:
    """Directed graph stored as an adjacency list with typed nodes and edges."""

    def __init__(self):
        self.nodes = {}
        self.adj = {}

    def add_node(self, node_id, node_type, label=""):
        """Add a node if it does not already exist."""
        if node_id not in self.nodes:
            self.nodes[node_id] = {
                "type": node_type,
                "label": label or node_id,
            }
            self.adj[node_id] = []

    def add_edge(self, src, dst, edge_type):
        """Add a directed typed edge from src to dst (avoiding duplicates)."""
        if src not in self.adj:
            self.add_node(src, "unknown", src)
        if dst not in self.adj:
            self.add_node(dst, "unknown", dst)

        edge = (dst, edge_type)
        if edge not in self.adj[src]:
            self.adj[src].append(edge)

    def get_neighbors(self, node_id):
        """Return list of (neighbor_id, edge_type) pairs for a node."""
        return list(self.adj.get(node_id, []))

    def format_adjacency_list(self):
        """Return a clean, readable string of the graph's adjacency list."""
        lines = []
        for node_id, info in self.nodes.items():
            header = f"{node_id} [{info['type']}] ({info['label']})"
            edges = self.adj.get(node_id, [])
            if not edges:
                lines.append(f"{header} -> (no outgoing edges)")
            else:
                formatted_edges = [f"--{edge_type}--> {dst}" for dst, edge_type in edges]
                lines.append(f"{header} -> " + ", ".join(formatted_edges))
        return "\n".join(lines)

    def print_adjacency_list(self):
        """Print the adjacency list to stdout."""
        print(self.format_adjacency_list())


def build_case_graph(case):
    """Build a CaseGraph from a Paradox Lab case dictionary."""
    graph = CaseGraph()
    suspects = case.get("suspects", [])
    clues = case.get("clues", [])
    timeline = case.get("timeline", [])

    # 1. Add suspect nodes
    for suspect in suspects:
        graph.add_node(suspect["suspect_id"], "suspect", suspect.get("name", ""))

    # 2. Add timeline event nodes and place nodes
    known_places = set()
    for event in timeline:
        event_id = event["event_id"]
        graph.add_node(event_id, "event", event.get("description", ""))

        location = event.get("location", "").strip().lower()
        if location:
            place_id = f"place:{location}"
            known_places.add(location)
            graph.add_node(place_id, "place", location)
            graph.add_edge(event_id, place_id, "present_at")

    # 3. Add clue nodes and connect clues, suspects, and places
    for clue in clues:
        clue_id = clue["clue_id"]
        description = clue.get("description", "")
        graph.add_node(clue_id, "clue", description)

        # Find any place mentioned in the clue (either explicit field or text)
        clue_place = clue.get("location", "").strip().lower()
        if not clue_place:
            clue_place = _extract_place_from_text(description) or ""
        if not clue_place:
            text_lower = description.lower()
            for place in known_places:
                if place in text_lower:
                    clue_place = place
                    break

        place_id = None
        if clue_place:
            place_id = f"place:{clue_place}"
            known_places.add(clue_place)
            graph.add_node(place_id, "place", clue_place)

        # Connect clue to each linked suspect using our solver rules
        for suspect_id in clue.get("linked_suspect_ids", []):
            passed, _, _ = evaluate_rules(suspect_id, clue, timeline)
            if passed:
                graph.add_edge(clue_id, suspect_id, "points_to")
            else:
                graph.add_edge(clue_id, suspect_id, "contradicts")

            # If the clue places this suspect at a location (without negation),
            # record suspect --present_at--> place
            if place_id and "not at" not in description.lower() and "wasn't at" not in description.lower():
                graph.add_edge(suspect_id, place_id, "present_at")

    return graph


if __name__ == "__main__":
    fixture_path = REPO_ROOT / "shared" / "example_case.json"
    with fixture_path.open("r", encoding="utf-8") as f:
        example_case = json.load(f)

    case_graph = build_case_graph(example_case)
    print("Adjacency list for shared/example_case.json:\n")
    case_graph.print_adjacency_list()
