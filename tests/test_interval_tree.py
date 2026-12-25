import random

from interval_scheduler_kernel import IntervalTree


def _overlaps(a_low, a_high, b_low, b_high):
    return a_low <= b_high and b_low <= a_high


def _brute_force_overlap(intervals, low, high):
    return [(l, h, d) for l, h, d in intervals if _overlaps(l, h, low, high)]


class TestIntervalTree:
    def test_matches_a_hand_computed_overlap_set_for_a_meeting_schedule(self):
        tree = IntervalTree()
        meetings = [(1, 5), (3, 7), (10, 15), (6, 9), (2, 4), (12, 20)]
        for i, (low, high) in enumerate(meetings):
            tree.insert(low, high, f"m{i}")

        overlapping = tree.query_overlap(5, 8)
        names = {d for _, _, d in overlapping}
        assert names == {"m0", "m1", "m3"}

    def test_all_intervals_returns_every_inserted_interval_with_no_loss_or_duplication(self):
        tree = IntervalTree()
        for i in range(50):
            tree.insert(i, i + 1, i)
        assert sorted(d for _, _, d in tree.all_intervals()) == list(range(50))

    def test_query_overlap_matches_an_independent_brute_force_scan_over_many_random_sets(self):
        """The strongest available correctness check: overlap
        query results are compared against an independent
        brute-force scan over every inserted interval, across many
        random interval sets and query ranges - this is exactly
        where a bug in the max_high pruning logic would surface as
        a missed (not merely extra) result."""
        rng = random.Random(55)
        for _ in range(30):
            tree = IntervalTree()
            intervals = []
            n = rng.randint(1, 150)
            for i in range(n):
                low = rng.randint(0, 1000)
                high = low + rng.randint(0, 100)
                tree.insert(low, high, i)
                intervals.append((low, high, i))

            assert sorted(d for _, _, d in tree.all_intervals()) == sorted(d for _, _, d in intervals)

            for _ in range(15):
                qlow = rng.randint(0, 1000)
                qhigh = qlow + rng.randint(0, 100)
                expected = {d for _, _, d in _brute_force_overlap(intervals, qlow, qhigh)}
                actual = {d for _, _, d in tree.query_overlap(qlow, qhigh)}
                assert expected == actual

    def test_a_query_range_overlapping_nothing_returns_an_empty_list(self):
        tree = IntervalTree()
        tree.insert(1, 5, "a")
        assert tree.query_overlap(100, 200) == []
