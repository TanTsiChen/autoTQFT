"""Browser-driver controls with no repository packages in its interpreter."""

import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest


DRIVER = Path(__file__).with_name("dsh_e2e.py")
PYTHON = os.environ.get("AUTOTQFT_PYTHON", sys.executable)


def create_category(driver, root):
    """One original compact-archive fixture for the browser's read-only path."""
    code = """
from pathlib import Path
import sys
from autotqft.evidence import exact_json
from autotqft.evidence.finite_symmetry_test import write_archive
from autotqft.search import candidate
from autotqft.search.pointed_quadratic import BICHARACTER
root=Path(sys.argv[1]); source=root/'input'; source.mkdir(parents=True)
parameter=BICHARACTER.all_parameters()[0]
(source/'parameter.json').write_bytes(exact_json.canonical_bytes(parameter))
proposal=candidate.build_parameter_candidate(str(source),'parameter.json',
    BICHARACTER.PARAMETER_SCHEMA,'symmetry_coordinate','deterministic_enumerator',
    'browser-complete-reader-control@v1')
(source/'candidate.json').write_bytes(exact_json.canonical_bytes(proposal))
write_archive('candidate.json',source_root=source,output_directory=root/'result')
"""
    result = driver["repository_python"](PYTHON, code, str(root))
    if result.returncode:
        raise RuntimeError(result.stderr)


def isolated_driver(code, *arguments, document=None):
    environment = dict(os.environ)
    environment.pop("PYTHONPATH", None)
    return subprocess.run(
        [sys.executable, "-B", "-S", "-c", code, str(DRIVER), *arguments],
        input=json.dumps(document), capture_output=True, text=True,
        env=environment, check=False)


class BrowserDriverTest(unittest.TestCase):
    def test_new_category_record_reopens_without_a_legacy_receipt(self):
        result = isolated_driver(r'''
import json, runpy, sys, tempfile
driver = runpy.run_path(sys.argv[1])
with tempfile.TemporaryDirectory() as temporary:
    create = driver["repository_python"](sys.argv[2], """
import sys
from pathlib import Path
from autotqft.backends.category_execution import verify_record
from autotqft.evidence.category_record import FILE, retain
from autotqft.evidence.exact_json import canonical_bytes
from autotqft.verification.category_test import c2
root = Path(sys.argv[1]) / 'record'; root.mkdir()
proof = verify_record(canonical_bytes(c2()), braided=True)
assert proof.outcome == 'PROVED'
retain(proof, root / FILE)
assert not (root / 'RECEIPT.json').exists()
""", temporary)
    assert create.returncode == 0, create.stderr
    reopened = driver["reopen_retained"](sys.argv[2], temporary, "record")
    assert reopened["reopened"], reopened
    assert reopened["identity_id"] is None and reopened["completeness"] == "complete_N_F_R"
    assert "autotqft" not in sys.modules and "jsonschema" not in sys.modules
    print(json.dumps(reopened))
''', PYTHON)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout)["reopened"])

    def summarize(self, ledger, expect, *, python=PYTHON):
        result = isolated_driver(
            "import json,runpy,sys\n"
            "driver=runpy.run_path(sys.argv[1])\n"
            "state=driver['summarize'](json.load(sys.stdin),sys.argv[3],python=sys.argv[2])\n"
            "assert 'autotqft' not in sys.modules and 'jsonschema' not in sys.modules\n"
            "print(json.dumps(state))\n",
            python, expect, document=ledger)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    @staticmethod
    def ledger():
        return {
            "validations": [{"candidate_record_id": "candidate-1",
                             "outcome": "verifier_positive_identity_terminal"}],
            "method_development": {
                "experiments": [{"candidate_record_id": "candidate-1"}]}}

    def test_help_starts_without_repository_path_or_site_packages(self):
        result = isolated_driver(
            "import runpy,sys\n"
            "path=sys.argv[1]; sys.argv=[path,'--help']; runpy.run_path(path,run_name='__main__')\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--python", result.stdout)

    def test_identity_controls_request_the_separate_operation(self):
        import runpy
        driver = runpy.run_path(str(DRIVER))
        for entry in driver["PLAN"]:
            if entry["expect"] == "verifier" or entry["expect"].startswith("method_"):
                self.assertIn("identify(validation_ordinal)", entry["request"], entry["key"])
        self.assertTrue(any(word in "verifier_positive" for word in driver["OUTCOME_WORDS"]))

    def test_repository_classifier_preserves_counterexamples_over_later_success(self):
        ledger = self.ledger()
        self.assertTrue(self.summarize(ledger, "method_verified")["satisfied"])
        disproved = {
            "candidate_record_id": "candidate-1", "outcome": "verifier_rejection",
            "stage": "verification", "verification_outcome": "DISPROVED",
            "verification_receipt_id": "recorded-proof",
            "complete_verification_root": "verification/0001"}
        ledger["validations"].insert(0, disproved)
        self.assertFalse(self.summarize(ledger, "method_verified")["satisfied"])
        ledger["method_development"]["experiments"][0].update(
            reuse_of="prior-method", classification="candidate_written")
        ledger["method_development"]["reuses"] = [{"inputs": 1}]
        self.assertTrue(self.summarize(ledger, "method_reused")["satisfied"])
        del ledger["validations"][0]["verification_receipt_id"]
        self.assertFalse(self.summarize(ledger, "method_reused")["satisfied"])

    def test_revision_requires_diagnosis_and_a_later_verified_candidate(self):
        ledger = self.ledger()
        ledger["validations"].insert(0, {
            "candidate_record_id": "candidate-0", "outcome": "verifier_rejection",
            "stage": "verification", "verification_outcome": "DISPROVED",
            "verification_receipt_id": "recorded-proof",
            "complete_verification_root": "verification/0000"})
        method = ledger["method_development"]
        method["experiments"] = [
            {"name": "construction", "version": "v0001", "reference": "first",
             "candidate_record_id": "candidate-0"},
            {"name": "construction", "version": "v0002", "reference": "second",
             "candidate_record_id": "candidate-1"}]
        method["versions"] = [
            {"name": "construction", "version": "v0001", "predecessor": None},
            {"name": "construction", "version": "v0002", "predecessor": "v0001"}]
        method["diagnoses"] = [{"name": "construction", "reference": "first",
                                "status": "diagnosed", "outcome": "DISPROVED",
                                "first_failure": "exact equation"}]
        self.assertTrue(self.summarize(ledger, "method_revised_after_rejection")["satisfied"])
        incomplete = copy.deepcopy(ledger)
        incomplete["method_development"]["diagnoses"] = []
        self.assertFalse(self.summarize(incomplete, "method_revised_after_rejection")["satisfied"])

    def test_nonmethod_status_needs_no_repository_classifier(self):
        self.assertTrue(self.summarize(self.ledger(), "verifier",
                                      python="unavailable-repository-python")["satisfied"])

    def test_complete_proof_does_not_require_supported_identity(self):
        row = {"candidate_record_id": "matrix", "outcome": "unsupported", "stage": "identity",
               "verification_proved": True, "verification_outcome": "PROVED",
               "verification_receipt_id": "proof", "complete_verification_root": "verification/0001",
               "retained_root": "validations/0001", "seconds": 1}
        for outcome in ("verifier_positive", "unsupported", "unresolved"):
            row["outcome"] = outcome
            state = self.summarize({"validations": [row]}, "verifier_proved")
            self.assertTrue(state["satisfied"])
            self.assertEqual(state["complete_sources"], ["validations/0001"])
            self.assertIsNone(state["identity_id"])
        primary = dict(row)
        del primary["retained_root"]
        self.assertEqual(self.summarize({"validations": [primary]}, "verifier_proved")["complete_sources"],
                         ["verification/0001"])
        for changed in ({"verification_proved": False}, {"verification_outcome": "UNRESOLVED"},
                        {"verification_receipt_id": None}, {"seconds": 0}):
            with self.subTest(changed=changed):
                self.assertFalse(self.summarize({"validations": [dict(row, **changed)]},
                                                "verifier_proved")["satisfied"])
        # The shared classifier's rejection precedence also applies here.
        rejected = dict(row, outcome="verifier_rejection", verification_outcome="DISPROVED", stage="verification")
        self.assertFalse(self.summarize({"validations": [row, rejected]}, "verifier_proved")["satisfied"])

    def test_parent_consuming_run_reopens_complete_evidence_without_identity_budget(self):
        import runpy
        import tempfile
        from types import SimpleNamespace
        from unittest.mock import Mock, patch

        driver = runpy.run_path(str(DRIVER))
        run_program = driver["run_program"]
        entry = next(e for e in driver["PLAN"] if e["key"] == "gauging")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args = SimpleNamespace(work_root=str(root / "runs"), keep=True, port_base=3000,
                model="scripted", route="scripted", effort="max", headed=False, slow_ms=0,
                timeout=30, idle_grace=5, python=PYTHON)
            server = Mock(start=Mock(return_value="scripted-browser"))
            operator = Mock()
            operator.labels.return_value = {"workspace": True, "preset": True, "model_button": "scripted"}
            operator.transcript.return_value = "verification_proved; identity unsupported"
            for readable in (True, False):
                state = {"satisfied": True, "complete_sources": ["validations/0001"]}
                factory = Mock(return_value=server)
                reader = Mock(return_value={"reopened": readable, "identity_id": None})
                with patch.dict(run_program.__globals__, {
                        "Server": factory, "Operator": Mock(return_value=operator),
                        "wait_outcome": Mock(return_value=(state, 0, "satisfied")),
                        "reopen_retained": reader}):
                    result = run_program(entry, 0, args, root / "report", [str(root / "original")], [])
                self.assertEqual(result["status"], "passed" if readable else "failed", result)
                self.assertEqual(factory.call_args.args[7], str(root / "original"))
                self.assertIsNone(factory.call_args.args[8])
                reader.assert_called_once_with(PYTHON, Path(result["run_root"]), "validations/0001")

    def test_public_reader_keeps_a_computed_identity(self):
        import runpy
        import tempfile

        driver = runpy.run_path(str(DRIVER))
        with tempfile.TemporaryDirectory() as temporary:
            create_category(driver, temporary)
            reopened = driver["reopen_retained"](PYTHON, temporary, "result")
            self.assertTrue(reopened["reopened"], reopened)
            self.assertTrue(reopened["identity_id"], reopened)
            self.assertEqual(reopened["completeness"], "complete_N_F_R")

    def test_method_identity_is_read_from_its_explicit_run_validation(self):
        import runpy
        import tempfile

        driver = runpy.run_path(str(DRIVER))
        with tempfile.TemporaryDirectory() as temporary:
            result = driver["repository_python"](PYTHON, """
import sys
from autotqft.search.programs.method_development_test import WORKER, PROGRAM, SOURCE_OK, _propose, _run_and_validate
w=WORKER.Worker(sys.argv[1], PROGRAM)
_propose(w, SOURCE_OK)
_, validations=_run_and_validate(w, 'cyclic-pointed', [{'n':2}])
assert validations[0]['outcome']=='verifier_positive_identity_terminal', validations
w.checkpoint()
""", temporary)
            self.assertEqual(result.returncode, 0, result.stderr)
            bare = driver["reopen_retained"](PYTHON, temporary, "verification/0001")
            self.assertTrue(bare["reopened"], bare)
            self.assertIsNone(bare["identity_id"])
            received = driver["reopen_retained"](PYTHON, temporary, "verification/0001", validation=1)
            self.assertTrue(received["reopened"], received)
            self.assertTrue(received["identity_id"], received)

    def test_structured_verifier_case_reads_identity_from_its_selected_validation(self):
        import runpy
        import tempfile
        from types import SimpleNamespace
        from unittest.mock import Mock, patch

        driver = runpy.run_path(str(DRIVER))
        run_program = driver["run_program"]
        entry = next(e for e in driver["PLAN"] if e["key"] == "finite-symmetry")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            args = SimpleNamespace(keep=True, port_base=3000, model="scripted",
                route="scripted", effort="max", headed=False, slow_ms=0,
                timeout=30, idle_grace=5, python=PYTHON)

            def server(program, port, run_root, *arguments, **keywords):
                def start():
                    result = driver["repository_python"](PYTHON, """
import sys
from autotqft.dshworker import Worker
w=Worker(sys.argv[1], 'finite-symmetry')
candidate=w.dispatch('finite-symmetry.propose', {'slots':1,'matrix_codes':['0010']})['candidates'][0]
validated=w.dispatch('finite-symmetry.validate', {'candidate_record_id':candidate['candidate_record_id']})
assert validated['outcome']=='verifier_positive' and validated['identity']['status']=='not_computed'
w.dispatch('finite-symmetry.identify', {'validation_ordinal':validated['validation_ordinal']})
w.checkpoint(); w.close()
""", str(run_root))
                    self.assertEqual(result.returncode, 0, result.stderr)
                    return "scripted-browser"
                return Mock(session="scripted", start=start)

            def outcome(operator, run_root, expect, *arguments, **keywords):
                ledger = driver["read_json"](run_root / "worker/ledger.json")
                return driver["summarize"](ledger, expect, python=PYTHON), 0, "satisfied"

            operator = Mock()
            operator.labels.return_value = {"workspace": True, "preset": True, "model_button": "scripted"}
            operator.transcript.return_value = "verifier_positive_identity_terminal"
            retained = []
            with patch.dict(run_program.__globals__, {
                    "Server": server, "Operator": Mock(return_value=operator), "wait_outcome": outcome}):
                result = run_program(entry, 0, args, root / "report", retained, [])
            self.assertEqual(result["status"], "passed", result)
            self.assertTrue(result["reopen"]["identity_id"], result)
            self.assertEqual(result["reopen"]["completeness"], "complete_N_F_R")
            self.assertEqual(retained, [str(Path(result["run_root"]) / "verification")])

    def test_polling_and_timeout_use_the_selected_repository_interpreter(self):
        result = isolated_driver(
            "import json,runpy,sys,tempfile\n"
            "from pathlib import Path\n"
            "from unittest.mock import Mock,patch\n"
            "driver=runpy.run_path(sys.argv[1])\n"
            "operator=Mock(approve_if_asked=Mock(return_value=False),generating=Mock(return_value=False))\n"
            "with tempfile.TemporaryDirectory() as root, patch('time.sleep'):\n"
            " path=Path(root)/'worker'; path.mkdir()\n"
            " (path/'ledger.json').write_text(sys.stdin.read())\n"
            " for timeout,expected in [(30,'satisfied'),(0,'timeout')]:\n"
            "  state,approvals,reason=driver['wait_outcome'](operator,root,'method_verified',timeout,90,lambda line:None,python=sys.argv[2])\n"
            "  assert state['satisfied'] and approvals==0 and reason==expected\n"
            "assert 'autotqft' not in sys.modules and 'jsonschema' not in sys.modules\n",
            PYTHON, document=self.ledger())
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_unavailable_selected_interpreter_never_reports_method_success(self):
        result = isolated_driver(
            "import json,runpy,sys\n"
            "driver=runpy.run_path(sys.argv[1])\n"
            "try:\n"
            " driver['summarize'](json.load(sys.stdin),'method_verified',python=sys.argv[2])\n"
            "except FileNotFoundError:\n"
            " print('selected interpreter unavailable')\n"
            "else:\n"
            " raise AssertionError('ignored the selected repository interpreter')\n",
            "unavailable-repository-python", document=self.ledger())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "selected interpreter unavailable")

    def test_original_method_run_remains_readable_until_the_chain_ends(self):
        import runpy
        import tempfile
        from types import SimpleNamespace
        from unittest.mock import Mock, patch
        from autotqft import dshworker as WORKER
        from autotqft.search.programs.method_development_test import STATEMENT

        driver = runpy.run_path(str(DRIVER))
        run_program = driver["run_program"]
        entry = next(e for e in driver["PLAN"] if e["key"] == "method-development-natural")
        for keep in (True, False):
            with self.subTest(keep=keep), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                report = root / "report"
                report.mkdir()
                args = SimpleNamespace(work_root=str(root / "runs"), keep=keep,
                    port_base=3000, model="scripted", route="scripted", effort="max",
                    headed=False, slow_ms=0, timeout=30, idle_grace=5, python=PYTHON)
                original = {}

                def server(_program, _port, run_root, *_args, **_kwargs):
                    def start():
                        producer = WORKER.Worker(run_root, "method-development")
                        producer.dispatch("method-development.propose_method", {
                            "name": "example", "statement": STATEMENT,
                            "python_source": "def construct(p): return p",
                            "rationale": "Lifecycle control, not category evidence."})
                        producer.checkpoint()
                        original.update({p.relative_to(run_root): p.read_bytes()
                                         for p in run_root.rglob("*") if p.is_file()})
                        return "scripted-browser"
                    return Mock(session="scripted", start=Mock(side_effect=start))

                operator = Mock()
                operator.labels.return_value = {"workspace": True, "preset": True, "model_button": "scripted"}
                operator.transcript.return_value = "verifier_positive_identity_terminal"
                roots = []
                with patch.dict(run_program.__globals__, {
                        "Server": server, "Operator": Mock(return_value=operator),
                        "wait_outcome": Mock(return_value=({"satisfied": True, "method": {}}, 0, "satisfied"))}):
                    result = run_program(entry, 0, args, report, [], roots)
                self.assertEqual(result["status"], "passed", result)
                self.assertEqual(len(roots), 1)
                kept_root = Path(roots[0])
                original_root = Path(result["run_root"])
                self.assertTrue(original_root.exists())
                self.assertEqual(kept_root, original_root)
                self.assertEqual(original, {p.relative_to(kept_root): p.read_bytes()
                                            for p in kept_root.rglob("*") if p.is_file()})
                consumer = WORKER.Worker(root / "consumer", "method-development")
                with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(kept_root)}):
                    listing = consumer.dispatch("method-development.list_methods", {})
                    self.assertEqual(listing["methods"][0]["name"], "example")
                    selected = consumer.dispatch("method-development.read_method", {
                        "method_root": kept_root.name, "name": "example", "version": 1})
                    self.assertEqual(selected["source"], "def construct(p): return p")

    def test_main_rejects_reused_or_overlapping_reports_before_running(self):
        import contextlib
        import io
        import runpy
        import tempfile
        from unittest.mock import Mock, patch

        main = runpy.run_path(str(DRIVER))["main"]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            prior = root / "prior"
            original = prior / "retained" / "parent"
            original.mkdir(parents=True)
            sentinel = original / "proof"
            sentinel.write_bytes(b"original proof bytes")
            alias = root / "alias"
            alias.symlink_to(prior, target_is_directory=True)
            for report, inputs in ((prior, original), (original, original),
                                   (original / "new-report", original), (alias, original),
                                   (root / "alias" / "retained" / "new-report", prior / "retained"),
                                   (prior, root / "unrelated-input")):
                for keep in (False, True):
                    runner = Mock()
                    with self.subTest(report=report, keep=keep), patch.dict(os.environ, {
                            "AUTOTQFT_PYTHON": PYTHON, "AUTOTQFT_WORK": str(root), "AUTOTQFT_DSH_BIN": "scripted"}), \
                            patch.dict(main.__globals__, {"run_program": runner,
                                "resolve_model_options": lambda *a: dict(model="scripted", route="scripted", effort="max")}), \
                            patch("shutil.which", return_value="tmux"), contextlib.redirect_stderr(io.StringIO()):
                        with self.assertRaises(SystemExit) as refused:
                            main(["--programs", "gauging", "--report-root", str(report),
                                  "--retained-roots", str(inputs)] + (["--keep"] if keep else []))
                    self.assertEqual(refused.exception.code, 2)
                    runner.assert_not_called()
                    self.assertEqual(sentinel.read_bytes(), b"original proof bytes")
            self.assertEqual(list(original.iterdir()), [sentinel])

    def test_main_owns_only_fresh_runs_on_success_failure_and_interruption(self):
        import contextlib
        import io
        import runpy
        import tempfile
        from unittest.mock import patch

        for finish in ("passed", "failed", "interrupt"):
            for keep in (False, True):
                with self.subTest(finish=finish, keep=keep), tempfile.TemporaryDirectory() as temporary:
                    root = Path(temporary)
                    original = root / "original"
                    original.mkdir()
                    sentinel = original / "proof"
                    sentinel.write_bytes(b"original")
                    report = root / "report"
                    main = runpy.run_path(str(DRIVER))["main"]

                    def run(entry, index, args, destination, parents, methods):
                        self.assertEqual(parents, [str(original.resolve())])
                        self.assertTrue(sentinel.is_file())
                        (destination / "runs" / "owned-output").write_text("temporary")
                        if finish == "interrupt":
                            raise KeyboardInterrupt
                        return {"program": entry["program"], "status": finish, "seconds": 0}

                    with patch.dict(os.environ, {"AUTOTQFT_PYTHON": PYTHON, "AUTOTQFT_WORK": str(root),
                            "AUTOTQFT_DSH_BIN": "scripted"}), patch.dict(main.__globals__, {
                            "run_program": run, "resolve_model_options": lambda *a: dict(model="scripted", route="scripted", effort="max")}), \
                            patch("shutil.which", return_value="tmux"), contextlib.redirect_stdout(io.StringIO()):
                        argv = ["--programs", "gauging", "--report-root", str(report), "--retained-roots", str(original)]
                        if keep:
                            argv.append("--keep")
                        if finish == "interrupt":
                            with self.assertRaises(KeyboardInterrupt):
                                main(argv)
                        else:
                            self.assertEqual(main(argv), 0 if finish == "passed" else 1)
                            self.assertTrue((report / "e2e-report.json").is_file())
                    self.assertEqual((report / "runs").exists(), keep)
                    self.assertEqual(sentinel.read_bytes(), b"original")

    def test_chain_reuses_the_original_category_before_failure_cleanup(self):
        import contextlib
        import io
        import runpy
        import tempfile
        from unittest.mock import Mock, patch
        from autotqft import dshworker as WORKER

        driver = runpy.run_path(str(DRIVER))
        main = driver["main"]
        for keep in (False, True):
            with self.subTest(keep=keep), tempfile.TemporaryDirectory() as temporary:
                report = Path(temporary) / "report"
                observed = {}

                def server(program, port, run_root, log, model, route, effort, parents, identity, **kw):
                    def start():
                        if program == "finite-symmetry":
                            create_category(driver, run_root)
                            observed["root"] = run_root
                            observed["original"] = {p.relative_to(run_root): p.read_bytes()
                                                    for p in run_root.rglob("*") if p.is_file()}
                            return "scripted-browser"
                        # The next program reads the actual original proof via
                        # the existing worker, before any chain-owned cleanup.
                        self.assertEqual(parents, str(observed["root"]))
                        worker = WORKER.Worker(run_root, "stacking")
                        with patch.dict(os.environ, {"AUTOTQFT_RETAINED_ROOTS": parents}):
                            listing = worker.dispatch("stacking.list_retained", {})
                        self.assertEqual(len(listing["retained"]), 1)
                        observed["read"] = True
                        self.assertEqual(observed["original"], {p.relative_to(observed["root"]): p.read_bytes()
                                         for p in observed["root"].rglob("*") if p.is_file()})
                        raise RuntimeError("controlled consumer startup failure after reading its parent")
                    return Mock(session="scripted", start=Mock(side_effect=start))

                operator = Mock()
                operator.labels.return_value = {"workspace": True, "preset": True, "model_button": "scripted"}
                operator.transcript.return_value = "verifier_positive_identity_terminal"
                with patch.dict(os.environ, {"AUTOTQFT_PYTHON": PYTHON, "AUTOTQFT_WORK": temporary,
                        "AUTOTQFT_DSH_BIN": "scripted"}), patch.dict(main.__globals__, {
                        "Server": server, "Operator": Mock(return_value=operator),
                        "wait_outcome": Mock(return_value=({"satisfied": True, "retained_root": "result"}, 0, "satisfied")),
                        "resolve_model_options": lambda *a: dict(model="scripted", route="scripted", effort="max")}), \
                        patch("shutil.which", return_value="tmux"), contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(main(["--programs", "finite-symmetry,stacking", "--report-root", str(report)]
                                          + (["--keep"] if keep else [])), 1)
                    if keep:
                        # Reuse the previous kept report with a fresh output.
                        # Failure cleanup must preserve its original proof.
                        observed["read"] = False
                        self.assertEqual(main(["--programs", "stacking", "--report-root", str(report / "next-report"),
                                               "--retained-roots", str(observed["root"])]), 1)
                        self.assertFalse((report / "next-report" / "runs").exists())
                self.assertTrue(observed.get("read"), json.loads((report / "e2e-report.json").read_text()))
                self.assertEqual(observed["root"].exists(), keep)
                self.assertFalse((report / "retained").exists())
                self.assertFalse((report / "method-roots").exists())
                statuses = [row["status"] for row in json.loads((report / "e2e-report.json").read_text())["results"]]
                self.assertEqual(statuses, ["passed", "failed"])

    def test_default_reports_do_not_reuse_a_timestamp(self):
        import contextlib
        import io
        import runpy
        import tempfile
        from unittest.mock import Mock, patch

        main = runpy.run_path(str(DRIVER))["main"]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with patch.dict(os.environ, {"AUTOTQFT_PYTHON": PYTHON, "AUTOTQFT_WORK": str(root),
                    "AUTOTQFT_DSH_BIN": "scripted"}), patch.dict(main.__globals__, {
                    "run_program": Mock(return_value={"program": "gauging", "status": "failed", "seconds": 0}),
                    "resolve_model_options": lambda *a: dict(model="scripted", route="scripted", effort="max")}), \
                    patch("shutil.which", return_value="tmux"), patch("time.strftime", return_value="same-time"), \
                    contextlib.redirect_stdout(io.StringIO()):
                for _ in range(2):
                    self.assertEqual(main(["--programs", "gauging", "--work-root", str(root)]), 1)
            reports = list((root / "e2e-reports").iterdir())
            self.assertEqual(len(reports), 2)
            self.assertTrue(all((r / "e2e-report.json").is_file() and not (r / "runs").exists() for r in reports))

    def test_program_refuses_an_existing_run_without_stopping_or_removing_it(self):
        import runpy
        import tempfile
        from types import SimpleNamespace
        from unittest.mock import Mock, patch

        driver = runpy.run_path(str(DRIVER))
        run = driver["run_program"]
        entry = next(e for e in driver["PLAN"] if e["key"] == "gauging")
        with tempfile.TemporaryDirectory() as temporary:
            report = Path(temporary)
            prior = report / "runs" / "01-gauging"
            prior.mkdir(parents=True)
            (prior / "proof").write_bytes(b"retained bytes")
            server = Mock()
            with patch.dict(run.__globals__, {"Server": server}):
                result = run(entry, 0, SimpleNamespace(model="scripted", route="scripted", effort="max"),
                             report, [str(report / "inputs")], [])
            self.assertEqual(result["status"], "failed")
            self.assertEqual((prior / "proof").read_bytes(), b"retained bytes")
            server.assert_not_called()

    def test_server_does_not_claim_another_invocations_session(self):
        import runpy
        import tempfile
        from unittest.mock import Mock, patch

        server_type = runpy.run_path(str(DRIVER))["Server"]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            first = server_type("gauging", 3000, root / "one", root / "one.log", "scripted", "scripted", "max", "", None)
            second = server_type("gauging", 3001, root / "two", root / "two.log", "scripted", "scripted", "max", "", None)
            self.assertNotEqual(first.session, second.session)
            shell = Mock(return_value=Mock(returncode=1, stderr="controlled startup failure", stdout=""))
            with patch.dict(os.environ, {"AUTOTQFT_DSH_BIN": "scripted"}), \
                    patch.dict(first.start.__globals__, {"sh": shell}):
                with self.assertRaises(RuntimeError):
                    first.start()
                first.stop()
            self.assertEqual(len(shell.call_args_list), 1)
            self.assertEqual(shell.call_args.args[0][:2], ["tmux", "new-session"])


if __name__ == "__main__":
    unittest.main()
