"""Custom Stack and Queue data structures for the Paradox Lab solver."""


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
