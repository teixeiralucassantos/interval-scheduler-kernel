"""An interval tree - built from scratch - is a binary search tree
of `[low, high]` intervals, ordered by each interval's low
endpoint and augmented so every node also tracks the maximum high
endpoint anywhere in its subtree, which lets an overlap query skip
entire subtrees that provably cannot contain anything overlapping
the query.

## Why every node stores the maximum high endpoint of its whole
subtree, not just its own interval's high endpoint

An overlap query needs to know, at each node, whether it's even
worth descending into a given subtree - and that depends on
whether *any* interval down there could reach far enough to overlap
the query, not just whether the one interval stored at this
particular node does. `max_high` answers exactly that: if the
query's low endpoint is past a subtree's `max_high`, not one
interval anywhere in that subtree can possibly overlap it, since
none of them extends that far - so the whole subtree is safe to
skip without inspecting it.

## Why search still checks the left subtree even when the current
node's interval doesn't overlap the query

The tree is ordered by low endpoint, so a node whose own interval
starts after the query's high endpoint tells us nothing about
whether intervals in its *left* subtree (which start even earlier)
might still overlap - they could have started early enough and
extend far enough to overlap even though this particular node
doesn't. `query_overlap` only prunes the left subtree using
`max_high`, the augmentation specifically designed to make that
pruning decision correctly, never by assuming the current node's
own non-overlap implies anything about what's further left.

## Why `max_high` must be updated at every ancestor after an
insertion, not just set once when a node is created

Inserting a new interval can extend the maximum reach of every
subtree the new node becomes part of, from its own parent all the
way up to the root - if an ancestor's `max_high` isn't updated to
reflect a newly-inserted descendant's high endpoint, the pruning
check in `query_overlap` could wrongly treat that ancestor's
subtree as incapable of reaching a query it actually can reach,
silently missing a real overlap.
"""

from __future__ import annotations

__all__ = ["IntervalTree"]


class _Node:
    __slots__ = ("low", "high", "data", "max_high", "left", "right")

    def __init__(self, low, high, data):
        self.low = low
        self.high = high
        self.data = data
        self.max_high = high
        self.left = None
        self.right = None


def _overlaps(a_low, a_high, b_low, b_high):
    return a_low <= b_high and b_low <= a_high


class IntervalTree:
    """A tree of `[low, high]` intervals supporting efficient
    overlap queries."""

    def __init__(self):
        self._root = None
        self._size = 0

    def __len__(self):
        return self._size

    def insert(self, low, high, data=None):
        self._size += 1
        if self._root is None:
            self._root = _Node(low, high, data)
            return

        node = self._root
        path = []
        while True:
            path.append(node)
            node.max_high = max(node.max_high, high)
            if low < node.low:
                if node.left is None:
                    node.left = _Node(low, high, data)
                    return
                node = node.left
            else:
                if node.right is None:
                    node.right = _Node(low, high, data)
                    return
                node = node.right

    def query_overlap(self, low, high):
        """Returns every `(low, high, data)` interval that overlaps
        `[low, high]`."""
        results = []

        def _search(node):
            if node is None or node.max_high < low:
                return

            if node.left is not None:
                _search(node.left)

            if _overlaps(node.low, node.high, low, high):
                results.append((node.low, node.high, node.data))

            if node.right is not None and node.low <= high:
                _search(node.right)

        _search(self._root)
        return results

    def all_intervals(self):
        """Returns every stored `(low, high, data)` interval."""
        result = []

        def _walk(node):
            if node is None:
                return
            _walk(node.left)
            result.append((node.low, node.high, node.data))
            _walk(node.right)

        _walk(self._root)
        return result
