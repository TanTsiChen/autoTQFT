"""Generation binds exact input bytes but never asserts an unexecuted Lean check."""
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from unittest import mock

import gen_lean_cert as G


def check_batch_lifecycle(fixtures):
    """Exercise the shell entry, not Lean's mathematical correctness."""
    with tempfile.TemporaryDirectory(prefix="lean-runner-test-") as temporary:
        root = Path(temporary)
        prototype, work, tools = root / "source" / "prototype", root / "work with spaces", root / "bin"
        lean = prototype / "lean"
        for path in (lean, prototype / "fixtures", work, tools):
            path.mkdir(parents=True)
        shutil.copyfile(fixtures.parent / "lean" / "check_certs.sh", lean / "check_certs.sh")
        shutil.copyfile(fixtures.parent / "gen_lean_cert.py", prototype / "gen_lean_cert.py")
        (prototype / "autotqft").symlink_to(fixtures.parent / "autotqft", target_is_directory=True)
        for name in ("fibonacci.json", "z3_assoc_broken.json", "incomplete_no_dual.json"):
            shutil.copyfile(fixtures / name, prototype / "fixtures" / name)
        (lean / "certs").mkdir()
        original = lean / "certs" / "original.lean"
        original.write_bytes(b"untouched retained input")
        calls = root / "calls"
        fake_lake = tools / "lake"
        fake_lake.write_text(
            '#!/bin/sh\n[ "$1" = build ] && exit 0\n'
            '[ "$1" = env ] && [ "$2" = lean ] && [ -f "$3" ] || exit 92\n'
            'printf "%s\\n" "$3" >> "$TEST_LEAN_CALLS"\n'
            'exit "${TEST_LEAN_EXIT:-0}"\n')
        fake_lake.chmod(0o755)
        # A different default Python must not supersede the configured one.
        (tools / "python3").write_text('#!/bin/sh\nexit 93\n')
        (tools / "python3").chmod(0o755)
        env = dict(os.environ, AUTOTQFT_PYTHON=sys.executable,
                   AUTOTQFT_WORK=str(work), TEST_LEAN_CALLS=str(calls),
                   PYTHONPATH="/unused/other-checkout", PATH=str(tools) + os.pathsep + os.environ["PATH"])

        def run(**changes):
            result = subprocess.run(["sh", str(lean / "check_certs.sh")],
                                    cwd=root, env=dict(env, **changes), text=True, capture_output=True)
            assert original.read_bytes() == b"untouched retained input"
            return result

        completed = run()
        assert completed.returncode == 0, completed.stderr
        checked = [Path(line) for line in calls.read_text().splitlines()]
        assert {path.name for path in checked} == {"fibonacci.lean", "z3_assoc_broken.lean"}
        assert "2 generated based-ring theorems checked" in completed.stdout
        assert not list(work.iterdir()) and not any(path.exists() for path in checked)

        failed = run(TEST_LEAN_EXIT="23")
        assert failed.returncode == 23, failed.stderr
        retained, = list(work.iterdir())
        assert str(retained) in failed.stderr
        assert {p.name for p in retained.iterdir()} == {"fibonacci.lean", "z3_assoc_broken.lean"}
        assert "generated based-ring theorems checked" not in failed.stdout
        assert run().returncode == 0
        assert list(work.iterdir()) == [retained]  # Later success preserves the failed run.
        shutil.rmtree(retained)  # This hermetic failure's inputs are disposable.

        for name in ("fibonacci.json", "z3_assoc_broken.json"):
            (prototype / "fixtures" / name).unlink()
        empty = run()
        assert empty.returncode != 0 and "No based-ring theorem" in empty.stderr
        assert "generated based-ring theorems checked" not in empty.stdout


def main():
    fixtures = Path(__file__).resolve().parent / "fixtures"
    generated = skipped = 0
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        for source in sorted(fixtures.glob("*.json")):
            spec = json.loads(source.read_text())
            if spec.get("schema_version") != "BasedRingPresentationSpec@v1":
                continue
            output, captured = root / source.stem, io.StringIO()
            with contextlib.redirect_stdout(captured), mock.patch(
                    "subprocess.run", side_effect=AssertionError("no Lean invocation")):
                assert G.main([str(source), str(output)]) == 0
            record = json.loads(captured.getvalue())
            digest = "sha256:" + hashlib.sha256(json.dumps(
                spec, sort_keys=True, separators=(",", ":"),
                ensure_ascii=False).encode("utf-8")).hexdigest()
            assert record["spec_ref"] == digest
            assert record["engine_outcome"] == G.V.check(spec)["outcome"]
            assert "epistemic_class" not in record
            if record["action"] == "SKIPPED":
                skipped += 1
                assert not output.exists()
                assert "assurance" not in record
                continue
            generated += 1
            assert record["action"] == "GENERATED"
            assert record["assurance"].startswith("NOT_CHECKED")
            certificate = Path(record["cert_file"])
            assert certificate == output.resolve() / (source.stem + ".lean")
            assert certificate.read_text() == G.cert_text(
                spec, G._ident(source.stem), record["engine_outcome"], digest)
    assert (generated, skipped) == (9, 2), (generated, skipped)
    check_batch_lifecycle(fixtures)
    print("gen_lean_cert_test: complete original generated/skipped controls PASS")


if __name__ == "__main__":
    main()
