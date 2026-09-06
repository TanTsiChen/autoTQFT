"""Focused controls for the dsh worker: hello facts, refusals, propose, materialize."""

from __future__ import annotations

import io
import json
import os
from pathlib import Path
import tempfile
import unittest

from autotqft import dshworker as WORKER


def _serve(run_root, program, frames):
    stdin = io.StringIO("".join(json.dumps(f) + "\n" for f in frames))
    stdout = io.StringIO()
    previous = {k: os.environ.get(k) for k in ("AUTOTQFT_RUN_ROOT", "AUTOTQFT_PROGRAM")}
    os.environ["AUTOTQFT_RUN_ROOT"] = run_root
    os.environ["AUTOTQFT_PROGRAM"] = program
    try:
        WORKER.serve(stdin, stdout)
    finally:
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
    return {frame["id"]: frame for frame in (json.loads(line) for line in stdout.getvalue().splitlines())}


class DshWorkerTest(unittest.TestCase):
    def test_hello_propose_materialize_and_refusals(self):
        with tempfile.TemporaryDirectory() as root:
            replies = _serve(root, "finite-symmetry", [
                {"jsonrpc": "2.0", "id": 1, "method": "hello", "params": {}},
                {"jsonrpc": "2.0", "id": 2, "method": "finite-symmetry.propose", "params": {"slots": 2}},
                {"jsonrpc": "2.0", "id": 3, "method": "finite-symmetry.propose", "params": {"slots": 1, "matrix_codes": ["zzzz"]}},
                {"jsonrpc": "2.0", "id": 4, "method": "other.describe", "params": {}},
                {"jsonrpc": "2.0", "id": 5, "method": "finite-symmetry.validate", "params": {"candidate_record_id": "theory-candidate-sha256:" + "0" * 64}},
                {"jsonrpc": "2.0", "id": 6, "method": "ledger", "params": {}},
                {"jsonrpc": "2.0", "id": 9, "method": "shutdown", "params": {}},
            ])
            hello = replies[1]["result"]
            self.assertEqual(hello["module"], "autotqft.dshworker")
            self.assertEqual([p["name"] for p in hello["programs"]], ["finite-symmetry"])
            self.assertEqual([v["name"] for v in hello["programs"][0]["verbs"]],
                             ["describe", "stratum", "propose", "materialize", "validate"])
            proposed = replies[2]["result"]["candidates"]
            self.assertEqual([c["outcome"] for c in proposed], ["proposed", "proposed"])
            self.assertTrue(all(c["candidate_record_id"].startswith("theory-candidate-sha256:") for c in proposed))
            self.assertTrue((Path(root) / "candidates" / "0001-candidate.json").is_file())
            self.assertEqual(replies[3]["result"]["candidates"][0]["outcome"], "malformed_or_off_stratum")
            self.assertEqual(replies[4]["error"]["data"]["class"], "invalid_request")
            self.assertEqual(replies[5]["error"]["data"]["class"], "invalid_request")
            ledger = replies[6]["result"]
            self.assertEqual(len(ledger["candidates"]), 3)
            self.assertEqual(ledger["validations"], [])
            self.assertEqual(replies[9]["result"], {"ok": True})
            # materialize in a second session over the same run root is refused: ledger is per session
            replies = _serve(root, "finite-symmetry", [
                {"jsonrpc": "2.0", "id": 1, "method": "finite-symmetry.materialize",
                 "params": {"candidate_record_id": proposed[0]["candidate_record_id"]}},
                {"jsonrpc": "2.0", "id": 9, "method": "shutdown", "params": {}},
            ])
            self.assertEqual(replies[1]["error"]["data"]["class"], "invalid_request")

    def test_materialize_after_propose_in_one_session(self):
        with tempfile.TemporaryDirectory() as root:
            first = _serve(root, "finite-symmetry", [
                {"jsonrpc": "2.0", "id": 2, "method": "finite-symmetry.propose", "params": {"slots": 1}},
                {"jsonrpc": "2.0", "id": 9, "method": "shutdown", "params": {}},
            ])
            self.assertEqual(first[2]["result"]["candidates"][0]["outcome"], "proposed")
            # Same run root, fresh session: propose again then materialize the record this session wrote.
            replies = _serve(root, "finite-symmetry", [
                {"jsonrpc": "2.0", "id": 2, "method": "finite-symmetry.propose", "params": {"slots": 1, "matrix_codes": ["0010"]}},
                {"jsonrpc": "2.0", "id": 9, "method": "shutdown", "params": {}},
            ])
            record_id = replies[2]["result"]["candidates"][0]["candidate_record_id"]
            replies = _serve(root + "/second", "finite-symmetry", [
                {"jsonrpc": "2.0", "id": 2, "method": "finite-symmetry.propose", "params": {"slots": 1, "matrix_codes": ["0010"]}},
                {"jsonrpc": "2.0", "id": 3, "method": "finite-symmetry.materialize", "params": {"candidate_record_id": record_id}},
                {"jsonrpc": "2.0", "id": 9, "method": "shutdown", "params": {}},
            ])
            self.assertEqual(replies[3]["result"]["outcome"], "complete_materialization_only")
            self.assertTrue(replies[3]["result"]["construction_id"].startswith("symmetry-pointed-bicharacter-construction-sha256-"))

    def test_unknown_program_refuses_before_any_verb(self):
        with tempfile.TemporaryDirectory() as root:
            replies = _serve(root, "no-such-program", [
                {"jsonrpc": "2.0", "id": 1, "method": "hello", "params": {}},
                {"jsonrpc": "2.0", "id": 9, "method": "shutdown", "params": {}},
            ])
            self.assertEqual(replies[1]["error"]["data"]["class"], "invalid_request")

    def test_free_exploration_serves_constructor_backed_programs_only(self):
        with tempfile.TemporaryDirectory() as root:
            replies = _serve(root, "free-exploration", [
                {"jsonrpc": "2.0", "id": 1, "method": "hello", "params": {}},
                {"jsonrpc": "2.0", "id": 9, "method": "shutdown", "params": {}},
            ])
            names = [p["name"] for p in replies[1]["result"]["programs"]]
            self.assertIn("finite-symmetry", names)
            self.assertTrue(all(p["constructor_state"] == "exists" for p in replies[1]["result"]["programs"]))


if __name__ == "__main__":
    unittest.main()
