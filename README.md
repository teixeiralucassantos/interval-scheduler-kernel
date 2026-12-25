# interval-scheduler-kernel

An interval tree - built entirely from scratch - is a binary
search tree of `[low, high]` intervals, ordered by each interval's
low endpoint and augmented so every node also tracks the maximum
high endpoint anywhere in its subtree, which lets an overlap query
skip entire subtrees that provably cannot contain anything
overlapping the query.

## Decisions worth knowing

- **Every node stores the maximum high endpoint of its whole
  subtree, not just its own interval's high endpoint**: a query
  needs to know whether *anything* in a subtree could reach far
  enough to overlap it, not just the one interval stored at that
  node - `max_high` is exactly that answer, and lets the whole
  subtree be skipped safely when it's too small.
- **Search still checks the left subtree even when the current
  node's own interval doesn't overlap the query**: a node whose
  interval starts after the query's high endpoint tells us nothing
  about intervals further left, which started even earlier and
  could still reach far enough - pruning only ever uses `max_high`,
  never the current node's own non-overlap.
- **`max_high` is updated at every ancestor after an insertion, not
  just set once at creation**: a new interval can extend the
  maximum reach of every subtree it joins, up to the root - a stale
  `max_high` anywhere on that path could make `query_overlap`
  wrongly skip a subtree that actually reaches the query.

## Usage

```python
from interval_scheduler_kernel import IntervalTree

tree = IntervalTree()
tree.insert(low, high, data)
conflicts = tree.query_overlap(query_low, query_high)
```

## Tests

`pytest` (4 tests, including 30 random interval sets with up to
150 intervals each) plus an end-to-end demo: 3000 conference-room
bookings with a double-booking conflict check against a proposed
meeting.

- `test_query_overlap_matches_an_independent_brute_force_scan_over_many_random_sets`
  is the strongest available correctness check - overlap results
  are compared against an independent brute-force scan over every
  interval, across many random sets and query ranges, which is
  exactly where a bug in the `max_high` pruning would surface as a
  missed result.

## Known limitations

- The tree is an unbalanced BST ordered by insertion order of low
  endpoints; a pathological insertion order (already-sorted data)
  can degrade it toward O(n) per operation instead of O(log n + k).
- There is no deletion operation; removing an interval requires
  rebuilding the tree from the remaining ones.
