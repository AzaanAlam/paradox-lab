"""Custom DSA structures implemented from scratch for Paradox Lab.

Includes:
  - Stack (LIFO) for DFS + backtracking
  - Queue (naive list-based FIFO, O(n) dequeue) for educational benchmarking
  - LinkedQueue (O(1) singly-linked FIFO) for BFS & graph traversal
  - HashTable (separate chaining with auto-resize) for O(1) clue/state lookup
  - MinHeap (binary min-heap priority queue) for Best-First & A* search
  - SearchTree / SearchTreeNode for visualizing branching & backtracking
  - DoublyLinkedList for investigation Undo/Redo history navigation
"""


class Stack:
    """Simple LIFO (Last-In, First-Out) stack implemented from scratch."""

    def __init__(self):
        self._items = []

    def push(self, item):
        self._items.append(item)

    def pop(self):
        if self.is_empty():
            raise IndexError("Cannot pop from an empty Stack")
        return self._items.pop()

    def peek(self):
        if self.is_empty():
            raise IndexError("Cannot peek an empty Stack")
        return self._items[-1]

    def snapshot(self, limit=8):
        """Return a readable top-first preview without mutating the stack."""
        return list(reversed(self._items[-limit:]))

    def is_empty(self):
        return len(self._items) == 0

    def __len__(self):
        return len(self._items)

    def __repr__(self):
        return f"Stack({self._items!r})"


class Queue:
    """Simple FIFO (First-In, First-Out) queue using list.pop(0) (O(n) dequeue)."""

    def __init__(self):
        self._items = []

    def enqueue(self, item):
        self._items.append(item)

    def dequeue(self):
        if self.is_empty():
            raise IndexError("Cannot dequeue from an empty Queue")
        return self._items.pop(0)

    def peek(self):
        if self.is_empty():
            raise IndexError("Cannot peek an empty Queue")
        return self._items[0]

    def snapshot(self, limit=8):
        """Return a readable front-first preview without mutating the queue."""
        return list(self._items[:limit])

    def is_empty(self):
        return len(self._items) == 0

    def __len__(self):
        return len(self._items)

    def __repr__(self):
        return f"Queue({self._items!r})"


class _QueueNode:
    __slots__ = ("value", "next")

    def __init__(self, value):
        self.value = value
        self.next = None


class LinkedQueue:
    """O(1) FIFO queue backed by a singly-linked list with head/tail pointers."""

    def __init__(self):
        self._head = None
        self._tail = None
        self._size = 0

    def enqueue(self, item):
        node = _QueueNode(item)
        if self._tail is None:
            self._head = node
            self._tail = node
        else:
            self._tail.next = node
            self._tail = node
        self._size += 1

    def dequeue(self):
        if self._head is None:
            raise IndexError("Cannot dequeue from an empty LinkedQueue")
        value = self._head.value
        self._head = self._head.next
        if self._head is None:
            self._tail = None
        self._size -= 1
        return value

    def peek(self):
        if self._head is None:
            raise IndexError("Cannot peek an empty LinkedQueue")
        return self._head.value

    def snapshot(self, limit=8):
        out = []
        curr = self._head
        while curr is not None and len(out) < limit:
            out.append(curr.value)
            curr = curr.next
        return out

    def is_empty(self):
        return self._size == 0

    def __len__(self):
        return self._size


class HashTable:
    """Hash table implemented from scratch using separate chaining."""

    def __init__(self, initial_capacity=16):
        self._capacity = max(4, initial_capacity)
        self._buckets = [[] for _ in range(self._capacity)]
        self._size = 0

    def _hash(self, key):
        return hash(key) % self._capacity

    def _resize(self):
        old_buckets = self._buckets
        self._capacity *= 2
        self._buckets = [[] for _ in range(self._capacity)]
        self._size = 0

        for bucket in old_buckets:
            for key, value in bucket:
                self.put(key, value)

    def put(self, key, value):
        """Insert or update a key-value pair."""
        if (self._size + 1) / self._capacity > 0.75:
            self._resize()

        index = self._hash(key)
        bucket = self._buckets[index]

        for i, (existing_key, _) in enumerate(bucket):
            if existing_key == key:
                bucket[i] = (key, value)
                return

        bucket.append((key, value))
        self._size += 1

    def get(self, key, default=None):
        """Return the value for key, or default if not found."""
        index = self._hash(key)
        for existing_key, value in self._buckets[index]:
            if existing_key == key:
                return value
        return default

    def delete(self, key):
        """Remove a key from the hash table. Raises KeyError if missing."""
        index = self._hash(key)
        bucket = self._buckets[index]

        for i, (existing_key, _) in enumerate(bucket):
            if existing_key == key:
                bucket.pop(i)
                self._size -= 1
                return

        raise KeyError(f"Key not found: {key!r}")

    def __contains__(self, key):
        index = self._hash(key)
        for existing_key, _ in self._buckets[index]:
            if existing_key == key:
                return True
        return False

    def __len__(self):
        return self._size

    def __repr__(self):
        pairs = []
        for bucket in self._buckets:
            for key, value in bucket:
                pairs.append(f"{key!r}: {value!r}")
        return "HashTable({" + ", ".join(pairs) + "})"


class MinHeap:
    """Binary Min-Heap priority queue implemented from scratch.

    Stores `(priority, tie_breaker, item)` tuples so items themselves never
    need to be comparable. Supports O(log n) push and pop.
    """

    def __init__(self):
        self._data = []
        self._counter = 0

    def push(self, priority, item):
        entry = (priority, self._counter, item)
        self._counter += 1
        self._data.append(entry)
        self._sift_up(len(self._data) - 1)

    def pop(self):
        if self.is_empty():
            raise IndexError("Cannot pop from an empty MinHeap")
        self._swap(0, len(self._data) - 1)
        priority, _seq, item = self._data.pop()
        if self._data:
            self._sift_down(0)
        return priority, item

    def peek(self):
        if self.is_empty():
            raise IndexError("Cannot peek an empty MinHeap")
        priority, _seq, item = self._data[0]
        return priority, item

    def _sift_up(self, index):
        while index > 0:
            parent = (index - 1) // 2
            if self._data[index] < self._data[parent]:
                self._swap(index, parent)
                index = parent
            else:
                break

    def _sift_down(self, index):
        size = len(self._data)
        while True:
            left = 2 * index + 1
            right = 2 * index + 2
            smallest = index

            if left < size and self._data[left] < self._data[smallest]:
                smallest = left
            if right < size and self._data[right] < self._data[smallest]:
                smallest = right

            if smallest == index:
                break
            self._swap(index, smallest)
            index = smallest

    def _swap(self, i, j):
        self._data[i], self._data[j] = self._data[j], self._data[i]

    def snapshot(self, limit=8):
        """Return a sorted preview of `(priority, item)` pairs without mutating."""
        ordered = sorted(self._data)[:limit]
        return [(round(p, 3), item) for p, _seq, item in ordered]

    def is_empty(self):
        return len(self._data) == 0

    def __len__(self):
        return len(self._data)

    def __repr__(self):
        return f"MinHeap(size={len(self._data)})"


class SearchTreeNode:
    """One node in the solver's branching search tree."""

    def __init__(
        self,
        node_id,
        label,
        depth=0,
        status="explored",
        suspect_id=None,
        clue_id=None,
        reason=None,
        g_cost=None,
        h_cost=None,
        f_cost=None,
    ):
        self.node_id = node_id
        self.label = label
        self.depth = depth
        self.status = status  # "root" | "explored" | "valid" | "rejected" | "backtracked"
        self.suspect_id = suspect_id
        self.clue_id = clue_id
        self.reason = reason
        self.g_cost = g_cost
        self.h_cost = h_cost
        self.f_cost = f_cost
        self.children = []

    def add_child(self, child):
        self.children.append(child)
        return child

    def to_dict(self):
        data = {
            "node_id": self.node_id,
            "label": self.label,
            "depth": self.depth,
            "status": self.status,
            "suspect_id": self.suspect_id,
            "clue_id": self.clue_id,
            "reason": self.reason,
            "children": [c.to_dict() for c in self.children],
        }
        if self.g_cost is not None:
            data["g"] = round(self.g_cost, 3)
        if self.h_cost is not None:
            data["h"] = round(self.h_cost, 3)
        if self.f_cost is not None:
            data["f"] = round(self.f_cost, 3)
        return data


class SearchTree:
    """Tracks every state node created by DFS, BFS, Best-First, or A*."""

    def __init__(self, root_label="Start Investigation"):
        self._counter = 0
        self.root = self._create_node(root_label, depth=0, status="root")
        self._nodes = {self.root.node_id: self.root}

    def _create_node(self, label, depth, status, **kwargs):
        self._counter += 1
        node_id = f"n{self._counter}"
        return SearchTreeNode(node_id=node_id, label=label, depth=depth, status=status, **kwargs)

    def add_child(self, parent_id, label, status="explored", **kwargs):
        parent = self._nodes[parent_id]
        node = self._create_node(label, depth=parent.depth + 1, status=status, **kwargs)
        parent.add_child(node)
        self._nodes[node.node_id] = node
        return node

    def set_status(self, node_id, status, reason=None):
        node = self._nodes.get(node_id)
        if node is None:
            return
        node.status = status
        if reason is not None:
            node.reason = reason

    def get(self, node_id):
        return self._nodes.get(node_id)

    def to_dict(self):
        return self.root.to_dict()

    def __len__(self):
        return len(self._nodes)


class _HistoryNode:
    __slots__ = ("state", "prev", "next")

    def __init__(self, state):
        self.state = state
        self.prev = None
        self.next = None


class DoublyLinkedList:
    """Doubly linked list powering Undo / Redo investigation history."""

    def __init__(self, initial_state=None):
        self._head = None
        self._current = None
        self._size = 0
        if initial_state is not None:
            self.push(initial_state)

    def push(self, state):
        """Append a new state after current, discarding any forward redo branch."""
        node = _HistoryNode(state)
        if self._current is None:
            self._head = node
            self._current = node
            self._size = 1
            return

        # Truncate redo tail
        self._current.next = node
        node.prev = self._current
        self._current = node
        # Recompute size accurately
        self._size = len(self.to_list())

    def undo(self):
        if self._current is None or self._current.prev is None:
            return self.current()
        self._current = self._current.prev
        return self._current.state

    def redo(self):
        if self._current is None or self._current.next is None:
            return self.current()
        self._current = self._current.next
        return self._current.state

    def current(self):
        return self._current.state if self._current is not None else None

    def can_undo(self):
        return self._current is not None and self._current.prev is not None

    def can_redo(self):
        return self._current is not None and self._current.next is not None

    def current_index(self):
        idx = -1
        node = self._head
        while node is not None:
            idx += 1
            if node is self._current:
                return idx
            node = node.next
        return -1

    def to_list(self):
        items = []
        node = self._head
        while node is not None:
            items.append(node.state)
            node = node.next
        return items

    def __len__(self):
        return self._size
