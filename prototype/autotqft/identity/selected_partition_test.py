"""Complete finite-graph controls, independent of category proof execution."""

from itertools import combinations, product
import unittest

from autotqft.identity import selected_partition as PARTITION


def _closure_oracle(subjects, edges):
    """Independent Floyd--Warshall closure, not the production union/find."""
    connected = {(a, b): a == b for a in subjects for b in subjects}
    for a, b, outcome in edges:
        if outcome == "EQUIVALENT":
            connected[a, b] = connected[b, a] = True
    for middle in subjects:
        for a in subjects:
            for b in subjects:
                connected[a, b] |= connected[a, middle] and connected[middle, b]
    distinct = [(a, b) for a, b, outcome in edges if outcome == "DISTINCT"]
    if any(connected[a, b] for a, b in distinct):
        return None, False
    classes = sorted(set(tuple(b for b in subjects if connected[a, b]) for a in subjects))
    complete = all(any((a in left and b in right) or (a in right and b in left)
        for a, b in distinct) for left, right in combinations(classes, 2))
    return tuple(classes), complete


class PartitionTests(unittest.TestCase):
    def test_all_four_subject_graphs(self):
        subjects = ("a", "b", "c", "d")
        contradictions = complete = 0
        for states in product((None, "EQUIVALENT", "DISTINCT"), repeat=6):
            edges = [(*edge, state) for edge, state in zip(combinations(subjects, 2), states) if state]
            oracle, terminal = _closure_oracle(subjects, edges)
            if oracle is None:
                with self.assertRaises(ValueError):
                    PARTITION.plan(subjects, edges)
                contradictions += 1
                continue
            result = PARTITION.plan(subjects, edges)
            self.assertEqual(result, PARTITION.plan(reversed(subjects),
                [(b, a, outcome) for a, b, outcome in reversed(edges)]))
            self.assertEqual(result["status"] == "COMPLETE", terminal)
            self.assertEqual(result["selected_member_count"], 4)
            self.assertEqual(result["processed_member_count"], sum(map(len, result["classes"])))
            self.assertEqual(result["terminal_input_pair_count"], len(edges))
            supplied = {(a, b): outcome for a, b, outcome in edges}
            self.assertTrue(set(result["required_pairs"]) <= supplied.keys())
            if terminal:
                complete += 1
                self.assertEqual(result["classes"], oracle)
                selected = [(*edge, supplied[edge]) for edge in result["required_pairs"]]
                self.assertEqual(_closure_oracle(subjects, selected), (oracle, True))
                self.assertEqual(len(selected), 4-len(oracle)+len(oracle)*(len(oracle)-1)//2)
                self.assertEqual(PARTITION.check(subjects, edges, reversed(oracle)), result)
            else:
                a, b = result["next_pair"]
                left = next(group for group in oracle if a in group)
                right = next(group for group in oracle if b in group)
                self.assertNotEqual(left, right)
                self.assertFalse(any(outcome == "DISTINCT" and
                    ((x in left and y in right) or (y in left and x in right)) for x,y,outcome in edges))
                with self.assertRaises(ValueError):
                    PARTITION.check(subjects, edges, oracle)
        self.assertEqual((contradictions, complete), (259, 250))

    def test_transported_separation_and_missing_proof(self):
        subjects = ("a", "b", "c", "d")
        edges = [("a", "b", "EQUIVALENT"), ("c", "d", "EQUIVALENT"), ("b", "d", "DISTINCT")]
        result = PARTITION.check(subjects, edges, (("a", "b"), ("c", "d")))
        self.assertEqual(set(result["required_pairs"]), {("a", "b"), ("c", "d"), ("b", "d")})
        for index in range(3):
            self.assertEqual(PARTITION.plan(subjects, edges[:index]+edges[index+1:])["status"], "PAIR_REQUIRED")
        with self.assertRaises(ValueError):
            PARTITION.plan(subjects, [*edges, ("a", "c", "EQUIVALENT")])

    def test_future_vertex_paths_and_whole_components(self):
        result = PARTITION.plan("a b c".split(), [("a", "c", "EQUIVALENT"), ("b", "c", "EQUIVALENT")])
        self.assertEqual(result["classes"], (("a", "b", "c"),))
        self.assertIsNone(result["next_pair"])
        pending = PARTITION.plan("a b c d e".split(), [("a", "e", "EQUIVALENT"), ("c", "e", "EQUIVALENT")])
        self.assertEqual(pending["next_pair"], ("a", "b"))
        self.assertEqual(pending["processed_member_count"], 3)
        self.assertEqual(PARTITION.plan(["one"], [])["classes"], (("one",),))

    def test_malformed_denominators_and_nonterminal_pairs(self):
        for subjects, edges in (([], []), (["a", "a"], []), (["a", 1], []), ("ab", []),
                (["a", "b"], [("a", "a", "EQUIVALENT")]),
                (["a", "b"], [("a", "c", "DISTINCT")]),
                (["a", "b"], [("a", "b", "INDETERMINATE")]),
                (["a", "b"], [("a", "b", "DISTINCT"), ("b", "a", "DISTINCT")]),
                (["a", "b"], [("a", "b")])):
            with self.subTest(subjects=subjects, edges=edges), self.assertRaises(ValueError):
                PARTITION.plan(subjects, edges)
        edges = [("a", "b", "EQUIVALENT")]
        for classes in ([], [("a",)], [("a", "a", "b")], [("a", "b"), ("b",)],
                [("a",), ("b",)], [("a", "b", "c")], ["ab"]):
            with self.subTest(classes=classes), self.assertRaises(ValueError):
                PARTITION.check(["a", "b"], edges, classes)


if __name__ == "__main__":
    unittest.main()
