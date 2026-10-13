"""Selected research proofs: real Lean when configured, transport otherwise.

Set AUTOTQFT_TEST_LAKE to a qualified Lake executable to exercise actual proofs.
The optional toolchain is not required for category verification or common tests.
"""

from contextlib import redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from autotqft.backends import lean


class SelectedProofTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="selected-lean-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        (self.root / "lakefile.toml").write_text('name = "proof-controls"\n', encoding="utf-8")

    def target(self, axioms=(), **values):
        return {"name": "Research.result", "is_proposition": True,
                "statement": "P → Q", "type_expression": "formal type",
                "axioms": list(axioms), **values}

    def test_classification_is_not_prose_or_native_name_authority(self):
        result = lean.classify(self.target(lean.STANDARD_AXIOMS))
        self.assertEqual(result["status"], "checked")
        self.assertEqual(result["statement"], "P → Q")
        self.assertNotIn("unconditional", result)
        self.assertEqual(lean.classify(self.target(["sorryAx"]))["status"], "incomplete")
        for name in ("unprovedBridge", "result._native.native_decide.ax_1"):
            result = lean.classify(self.target([name]))
            self.assertEqual(result["status"], "needs_axiom_review")
            self.assertEqual(result["extra_axioms"], [name])
        self.assertEqual(lean.classify(self.target(is_proposition=False))["status"], "invalid_target")

    def invoke(self, responder):
        with patch.object(lean.subprocess, "run", side_effect=responder), redirect_stderr(io.StringIO()):
            return lean.check(self.root, "Research", ["Research.result"], self.root / "evidence")

    def responder(self, target=None):
        def respond(command, **kwargs):
            if "--version" in command:
                text = "Lean (control runtime)\n"
            elif "--run" in command:
                text = json.dumps([self.target() if target is None else target])
            else:
                text = "step completed\n"
            kwargs["stdout"].write(text.encode())
            return subprocess.CompletedProcess(command, 0)
        return respond

    def test_complete_path_and_retained_logs(self):
        with patch.dict(os.environ, {"PROVIDER_API_KEY": "not-a-real-secret"}):
            def respond(command, **kwargs):
                self.assertNotIn("PROVIDER_API_KEY", kwargs["env"])
                return self.responder()(command, **kwargs)
            result = self.invoke(respond)
        self.assertEqual(result["status"], "checked")
        self.assertEqual([s["stage"] for s in result["steps"]],
                         ["runtime", "build", "kernel-replay", "declarations"])
        self.assertIn("--fresh", result["steps"][2]["command"])
        self.assertEqual(json.loads((self.root / "evidence/check.json").read_text()), result)
        self.assertTrue(all((self.root / "evidence" / s["log"]).is_file() for s in result["steps"]))

    def test_unavailable_runtime_is_unresolved(self):
        result = self.invoke(FileNotFoundError("selected tool unavailable"))
        self.assertEqual(result["status"], "unresolved")
        self.assertEqual(len(result["steps"]), 1)

    def test_successful_build_does_not_replace_kernel_replay(self):
        def respond(command, **kwargs):
            if "leanchecker" in command:
                return subprocess.CompletedProcess(command, 1)
            return self.responder()(command, **kwargs)
        result = self.invoke(respond)
        self.assertEqual(result["status"], "unresolved")
        self.assertEqual(result["theorems"], [])
        self.assertEqual(result["steps"][-1]["stage"], "kernel-replay")

    def test_wrong_target_is_not_accepted(self):
        result = self.invoke(self.responder(self.target(name="Another.result")))
        self.assertEqual(result["status"], "unresolved")

    def test_malformed_inspection_is_not_accepted(self):
        result = self.invoke(self.responder(self.target(is_proposition="false", axioms="")))
        self.assertEqual(result["status"], "unresolved")

    def test_admission_is_retained_but_not_accepted(self):
        result = self.invoke(self.responder(self.target(["sorryAx"])))
        self.assertEqual(result["status"], "not_accepted")
        self.assertEqual(result["theorems"][0]["status"], "incomplete")

    def test_existing_evidence_is_not_overwritten(self):
        output = self.root / "evidence"
        output.mkdir()
        (output / "check.json").write_text("original proof", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            lean.check(self.root, "Research", ["Research.result"], output)
        self.assertEqual((output / "check.json").read_text(), "original proof")

    def test_cli_reports_scope_without_dumping_formal_expressions(self):
        for status, exit_code in (("checked", 0), ("not_accepted", 1), ("unresolved", 2)):
            with self.subTest(status=status):
                result = {"status": status, "theorems": [{**self.target(), "status": "checked"}]}
                if status == "unresolved":
                    result.update(theorems=[], reason="selected runtime unavailable")
                captured = io.StringIO()
                with patch.object(lean, "check", return_value=result), redirect_stdout(captured):
                    self.assertEqual(lean.main([str(self.root), "Research", "Research.result",
                                               "--output", str(self.root / "evidence")]), exit_code)
                summary = json.loads(captured.getvalue())
                self.assertEqual(summary["status"], status)
                self.assertEqual(summary["check"], str((self.root / "evidence/check.json").resolve()))
                self.assertNotIn("type_expression", captured.getvalue())
                if status == "unresolved":
                    self.assertEqual(summary["reason"], result["reason"])


@unittest.skipUnless(os.environ.get("AUTOTQFT_TEST_LAKE"), "optional selected Lean toolchain")
class NativeSelectedProofTest(unittest.TestCase):
    def test_kernel_replay_rejects_unchecked_declaration(self):
        with tempfile.TemporaryDirectory(prefix="unchecked-lean-proof-") as temporary:
            root = Path(temporary)
            (root / "lakefile.toml").write_text(
                'name = "proof-controls"\n[[lean_lib]]\nname = "Unchecked"\n', encoding="utf-8")
            (root / "Unchecked.lean").write_text(
                'import Lean\nopen Lean\nset_option debug.skipKernelTC true\n'
                'run_elab addDecl (.thmDecl { name := `bad, levelParams := [], '
                'type := mkConst ``False, value := mkConst ``True.intro })\n', encoding="utf-8")
            result = lean.check(root, "Unchecked", ["bad"], root / "check",
                                lake=os.environ["AUTOTQFT_TEST_LAKE"])
            self.assertEqual(result["status"], "unresolved", result)
            self.assertEqual(result["steps"][1]["returncode"], 0, result)
            self.assertEqual(result["steps"][-1]["stage"], "kernel-replay", result)
            self.assertNotEqual(result["steps"][-1]["returncode"], 0)

    def test_actual_proofs_and_adverse_targets(self):
        with tempfile.TemporaryDirectory(prefix="native-lean-proof-") as temporary:
            root = Path(temporary)
            (root / "lakefile.toml").write_text(
                'name = "proof-controls"\n[[lean_lib]]\nname = "Research"\n', encoding="utf-8")
            (root / "Research.lean").write_text(
                'namespace Research\n'
                'theorem identity (P : Prop) (h : P) : P := h\n'
                'theorem finite : ∀ n : Nat, n < 3 → n + 0 = n := by simp\n'
                'theorem admitted : False := by sorry\n'
                'theorem indirect : 1 = 2 := False.elim admitted\n'
                'axiom missingBridge : False\n'
                'theorem bridgeResult : 1 = 2 := False.elim missingBridge\n'
                'theorem native : (List.range 20).length = 20 := by native_decide\n'
                'def number : Nat := 7\n'
                'end Research\n', encoding="utf-8")
            names = ["identity", "finite", "indirect", "bridgeResult", "native", "number"]
            result = lean.check(root, "Research", ["Research." + n for n in names], root / "check",
                                lake=os.environ["AUTOTQFT_TEST_LAKE"])
            self.assertEqual(result["status"], "not_accepted", result)
            targets = dict(zip(names, result["theorems"]))
            self.assertEqual(targets["identity"]["status"], "checked")
            self.assertIn("Prop", targets["identity"]["statement"])
            self.assertEqual(targets["finite"]["status"], "checked")
            self.assertIn("3", targets["finite"]["statement"])
            self.assertEqual(targets["indirect"]["status"], "incomplete")
            self.assertIn("sorryAx", targets["indirect"]["axioms"])
            self.assertEqual(targets["bridgeResult"]["status"], "needs_axiom_review")
            self.assertEqual(targets["native"]["status"], "needs_axiom_review")
            self.assertTrue(targets["native"]["extra_axioms"])
            self.assertEqual(targets["number"]["status"], "invalid_target")
            missing = lean.check(root, "Research", ["Research.missing"], root / "missing",
                                 lake=os.environ["AUTOTQFT_TEST_LAKE"])
            self.assertEqual(missing["status"], "unresolved")
            self.assertEqual(missing["steps"][-1]["stage"], "declarations")


if __name__ == "__main__":
    unittest.main()
