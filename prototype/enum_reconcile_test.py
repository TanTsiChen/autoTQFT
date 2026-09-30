"""Complete rank-window comparison with read-only originals and explicit output."""

import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import enum_reconcile as E


def ring(coefficient):
    return {(1, 1, 1): 1, (1, 2, 2): 1, (2, 1, 2): 1,
            (2, 2, 1): 1, **({(2, 2, 2): coefficient} if coefficient else {})}


class ReconciliationTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="enum-reconciliation-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.rings = self.root / "rings"
        self.rings.mkdir()
        self.original = self.rings / "original.json"
        self.original.write_bytes(b"unchanged canonical input")
        self.historical = self.root / "prototype/fixtures/enumerator_reconciliation.json"
        self.historical.parent.mkdir(parents=True)
        self.historical.write_bytes(b"unchanged historical comparison")
        self.documents = {2: {"replay": {"rings": [
            {"pair_count": 0, "canonical_cellvec": [0]},
            {"pair_count": 0, "canonical_cellvec": [1]}]}}}
        self.sources = {"z2": ring(0), "fib": ring(1)}
        self.enterContext(patch.object(E, "_REPO", str(self.root)))
        self.load = self.enterContext(patch.object(
            E.CANON, "load_canon", return_value=({}, self.documents)))
        self.corpus = self.enterContext(patch.object(E, "corpus_rings", return_value=self.sources))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))

    def tearDown(self):
        self.assertEqual(self.original.read_bytes(), b"unchanged canonical input")
        self.assertEqual(self.historical.read_bytes(), b"unchanged historical comparison")

    def test_complete_comparison_preserves_source_occurrences(self):
        self.sources["z2-copy"] = ring(0)
        report = E.reconcile(self.rings, 2, 2)
        self.assertEqual(report, {"schema": "enum-reconciliation@v1", "all_match": True,
            "ranks": {"2": {"our_count": 2, "corpus_count": 3, "corpus_distinct": 2,
                "corpus_internal_duplicates": [("z2", "z2-copy")],
                "only_ours": 0, "only_theirs": [], "match": True}}})
        self.load.assert_called_once_with(str(self.root))
        self.corpus.assert_called_once_with(2)

    def test_mismatch_is_a_retained_negative_comparison(self):
        self.documents[2]["replay"]["rings"].pop()
        del self.sources["z2"]
        output = self.root / "mismatch.json"
        self.assertEqual(E.main([str(self.rings), "2", "2", "--output", str(output)]), 1)
        report = json.loads(output.read_bytes())
        self.assertFalse(report["all_match"])
        self.assertEqual(report["ranks"]["2"]["only_ours"], 1)
        self.assertEqual(report["ranks"]["2"]["only_theirs"], ["fib"])

    def test_fresh_output_and_existing_output_refusal(self):
        output = self.root / "report.json"
        args = [str(self.rings), "2", "2", "--output", str(output)]
        self.assertEqual(E.main(args), 0)
        original = output.read_bytes()
        self.assertTrue(json.loads(original)["all_match"])
        with patch.object(E, "reconcile", side_effect=AssertionError("existing output computed")):
            with self.assertRaises(FileExistsError):
                E.main(args)
        self.assertEqual(output.read_bytes(), original)

    def test_invalid_or_uncovered_window_never_publishes(self):
        for lo, hi in ((2, 1), (0, 1), (-1, 2), (True, 2), (1, 2.0)):
            with self.subTest(window=(lo, hi)), self.assertRaises(ValueError):
                E.reconcile(self.rings, lo, hi)
        self.load.assert_not_called()
        output = self.root / "uncovered.json"
        for lo, hi in ((2, 1), (1, 3)):
            with self.assertRaises(ValueError):
                E.main([str(self.rings), str(lo), str(hi), "--output", str(output)])
            self.assertFalse(output.exists())
        self.corpus.assert_not_called()

    def test_missing_output_and_guarded_state_refuse(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            E.main([str(self.rings), "2", "2"])
        self.assertEqual(error.exception.code, 2)
        for output in (self.historical, self.historical.with_name("new.json"), self.rings / "new.json"):
            with self.subTest(output=output), self.assertRaises(ValueError):
                E.main([str(self.rings), "2", "2", "--output", str(output)])
        self.load.assert_not_called()

    def test_source_failure_never_publishes_a_comparison(self):
        output = self.root / "failed.json"
        self.corpus.side_effect = OSError("source unavailable")
        with self.assertRaises(OSError):
            E.main([str(self.rings), "2", "2", "--output", str(output)])
        self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
