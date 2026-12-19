"""Custom Stack, Queue, and HashTable data structures for the Paradox Lab solver."""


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

    def is_empty(self):
        return len(self._items) == 0

    def __len__(self):
        return len(self._items)

    def __repr__(self):
        return f"Stack({self._items!r})"


class Queue:
    """Simple FIFO (First-In, First-Out) queue implemented from scratch."""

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

    def is_empty(self):
        return len(self._items) == 0

    def __len__(self):
        return len(self._items)

    def __repr__(self):
        return f"Queue({self._items!r})"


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
