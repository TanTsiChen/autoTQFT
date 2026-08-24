#!/usr/bin/env python3
"""Cheap default-unrun checks for the real Kac 121-pair harness."""

from __future__ import annotations

import ast
import contextlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import kac_rank15_prepared_record_bundle_v2 as RECORD
import kac_rank15_prepared_record_fibre_only_v2 as FIBRE_ONLY
import kac_rank15_prepared_record_fibre_only_v2_real_integration as HARNESS


def _rejects(call, text: str = "") -> None:
    try:
        call()
    except Exception as exc:
        if text:
            assert text in str(exc), str(exc)
        return
    raise AssertionError("accepted rejected Kac fibre real operation")


def _public_arguments(output: str) -> list[str]:
    return [
        "--run-real-prepared-fibres",
        "--repo", HARNESS.IMPORTED_REPO,
        "--expected-commit", "a" * 40,
        "--source-capture", "/not/read/capture",
        "--validation-derived", "/not/read/derived",
        "--prepared-output-root", "/not/read/prepared",
        "--output-root", output,
    ]


def _assert_definition_alias_closed(
        owner, definition_name: str, alias_name: str,
        arguments: list[str], output: str) -> None:
    public = HARNESS.main
    original_definition = getattr(owner, definition_name)
    original_alias = getattr(HARNESS, alias_name)
    for mode in ("definition", "alias", "dual"):
        entered = []

        def forged(*_args, **_kwargs):
            entered.append(mode)
            raise AssertionError("forged route entered")

        try:
            if mode in {"definition", "dual"}:
                setattr(owner, definition_name, forged)
            if mode in {"alias", "dual"}:
                setattr(HARNESS, alias_name, forged)
            _rejects(lambda: public(arguments), "production callpoint")
        finally:
            setattr(owner, definition_name, original_definition)
            setattr(HARNESS, alias_name, original_alias)
        assert entered == []
        assert not os.path.lexists(output)
        HARNESS._require_callpoints()


def _assert_output_topology(parent: str) -> None:
    output = os.path.join(parent, "topology")
    os.mkdir(output)
    os.mkdir(os.path.join(output, "pairs"))
    for relative in HARNESS._FROZEN_EXPECTED_OUTPUT_FILES:
        path = os.path.join(output, *relative.split("/"))
        Path(path).write_bytes(b"{}\n")
    HARNESS._require_exact_output_topology(output)
    Path(output, "extra.json").write_bytes(b"{}\n")
    _rejects(
        lambda: HARNESS._require_exact_output_topology(output), "topology")


def _assert_path_boundaries(parent: str) -> None:
    source_root = os.path.join(parent, "source")
    prepared = os.path.join(parent, "prepared")
    os.mkdir(source_root)
    os.mkdir(prepared)
    capture = os.path.join(source_root, "capture.json")
    derived = os.path.join(source_root, "derived.json")
    Path(capture).write_bytes(b"{}\n")
    Path(derived).write_bytes(b"{}\n")
    Path(prepared, RECORD.BUNDLE_FILE).write_bytes(b"{}\n")
    binding = {
        "repo": HARNESS.IMPORTED_REPO,
        "source_capture": capture,
        "validation_derived": derived,
    }
    observed, bundle = HARNESS._require_prepared_root(prepared, binding)
    assert observed == os.path.realpath(prepared)
    assert bundle == os.path.join(observed, RECORD.BUNDLE_FILE)
    output = os.path.join(parent, "output")
    assert HARNESS._require_fresh_output(output, binding, observed) == (
        os.path.realpath(output))
    _rejects(
        lambda: HARNESS._require_fresh_output(
            os.path.join(prepared, "nested"), binding, observed),
        "disjoint")


def _assert_fake_production_flow(parent: str) -> None:
    output = os.path.join(parent, "fake-flow-output")
    prepared_root = os.path.join(parent, "fake-prepared")
    bundle_path = os.path.join(prepared_root, RECORD.BUNDLE_FILE)
    commit = "b" * 40
    prepared_document = {
        "bundle_id": "prepared-bundle-for-fake-flow",
        "body": {"records": []},
    }
    prepared_raw = b"prepared-bundle-for-fake-flow\n"
    result = {"run_id": "fibre-run-for-fake-flow"}
    capability = object()
    calls = []

    @contextlib.contextmanager
    def sessions(_binding):
        calls.append("sessions-enter")
        yield object(), object()
        calls.append("sessions-exit")

    def run(*, capability: object, output_root: str, repo: str):
        assert output_root == output
        assert repo == HARNESS.IMPORTED_REPO
        calls.append("run-121")
        os.mkdir(output)
        os.mkdir(os.path.join(output, "pairs"))
        for relative in HARNESS._FROZEN_EXPECTED_OUTPUT_FILES:
            Path(output, *relative.split("/")).write_bytes(b"{}\n")
        return result

    monotonic_values = iter((10.0, 12.5))
    replacements = {
        "_PRODUCTION_REQUIRE_EXECUTION_BINDING": lambda **_kwargs: {
            "repo": HARNESS.IMPORTED_REPO,
            "source_capture": "/external/capture",
            "validation_derived": "/external/derived",
        },
        "_PRODUCTION_REQUIRE_CLEAN_DETACHED_COMMIT": (
            lambda _repo, _commit: (HARNESS.IMPORTED_REPO, commit)),
        "_PRODUCTION_REQUIRE_PREPARED_ROOT": (
            lambda _path, _binding: (prepared_root, bundle_path)),
        "_PRODUCTION_REQUIRE_FRESH_OUTPUT": (
            lambda _path, _binding, _prepared: output),
        "_PRODUCTION_LOAD_CANONICAL_BUNDLE": (
            lambda _path: (prepared_document, prepared_raw)),
        "_PRODUCTION_ASSERT_COMPLETE_BUNDLE": (
            lambda document: calls.append("prepared-validated") or document),
        "_PRODUCTION_LIVE_SESSIONS": sessions,
        "_PRODUCTION_RECORD_REOPEN": (
            lambda **_kwargs: calls.append("prepared-reopened") or capability),
        "_PRODUCTION_REQUIRE_PREPARED": (
            lambda observed: {
                "bundle_id": prepared_document["bundle_id"],
                "records": [{} for _ in range(11)],
            } if observed is capability else None),
        "_PRODUCTION_FIBRE_RUN": run,
        "_PRODUCTION_FIBRE_VALIDATE": (
            lambda document, **_kwargs:
                calls.append("durable-validated") or document),
        "_PRODUCTION_REQUIRE_SAME_EXECUTION_FILES": (
            lambda _binding: calls.append("source-runtime-rechecked")),
        "_PRODUCTION_REQUIRE_SAME_CLEAN_DETACHED_COMMIT": (
            lambda _repo, _commit: calls.append("commit-rechecked")),
        "_PRODUCTION_MONOTONIC": lambda: next(monotonic_values),
    }
    originals = {name: getattr(HARNESS, name) for name in replacements}
    arguments = _public_arguments(output)
    capture = io.StringIO()
    try:
        for name, value in replacements.items():
            setattr(HARNESS, name, value)
        with contextlib.redirect_stdout(capture):
            assert HARNESS._main_core(arguments) == 0
    finally:
        for name, value in originals.items():
            setattr(HARNESS, name, value)
    assert calls == [
        "prepared-validated", "sessions-enter", "prepared-reopened",
        "sessions-exit", "run-121", "durable-validated",
        "source-runtime-rechecked", "commit-rechecked",
    ]
    assert "ordered_pairs=121" in capture.getvalue()
    assert "serialized_scientific_authority=false" in capture.getvalue()
    HARNESS._require_callpoints()


def main() -> None:
    source = Path(HARNESS.__file__).read_text(encoding="utf-8")
    tree = ast.parse(source)
    assert source.count("_PRODUCTION_RECORD_REOPEN(") == 1
    assert source.count("_PRODUCTION_FIBRE_RUN(") == 1
    assert source.count("_PRODUCTION_FIBRE_VALIDATE(") == 1
    assert "_PRODUCTION_BUILD(" not in source
    assert "run_full_cohort" not in source
    assert "subset" in source and "no migration" in source
    assert "ordered_pairs=121" in source
    calls = {
        node.func.attr if isinstance(node.func, ast.Attribute) else
        node.func.id if isinstance(node.func, ast.Name) else None
        for node in ast.walk(tree) if isinstance(node, ast.Call)
    }
    assert "build_prepared_record_bundle" not in calls

    completed = subprocess.run(
        [sys.executable, "-B", HARNESS.__file__, "--help"],
        cwd=HARNESS.IMPORTED_REPO, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        check=False,
        env={**os.environ, "PYTHONPATH": str(Path(__file__).parent)})
    assert completed.returncode == 0, completed.stderr
    assert "--run-real-prepared-fibres" in completed.stdout
    assert "--prepared-output-root" in completed.stdout
    assert "--output-root" in completed.stdout
    assert "--subset" not in completed.stdout
    assert "--timeout" not in completed.stdout
    assert "--pair-cap" not in completed.stdout

    with tempfile.TemporaryDirectory(
            prefix="autotqft-kac-fibre-real-cheap-") as temporary:
        temporary = os.path.realpath(temporary)
        output = os.path.join(temporary, "default-output")
        arguments = _public_arguments(output)
        arguments.remove("--run-real-prepared-fibres")
        with contextlib.redirect_stderr(io.StringIO()):
            try:
                HARNESS.main(arguments)
            except SystemExit as exc:
                assert exc.code == 2
            else:
                raise AssertionError("real fibres ran without opt-in")
        assert not os.path.lexists(output)

        _assert_output_topology(temporary)
        _assert_path_boundaries(temporary)
        _assert_fake_production_flow(temporary)

        guarded_output = os.path.join(temporary, "guarded-output")
        guarded_arguments = _public_arguments(guarded_output)
        _assert_definition_alias_closed(
            RECORD, "reopen_prepared_record_bundle",
            "_PRODUCTION_RECORD_REOPEN", guarded_arguments, guarded_output)
        _assert_definition_alias_closed(
            FIBRE_ONLY, "run_fibre_only", "_PRODUCTION_FIBRE_RUN",
            guarded_arguments, guarded_output)
        _assert_definition_alias_closed(
            FIBRE_ONLY, "validate_run_result",
            "_PRODUCTION_FIBRE_VALIDATE", guarded_arguments,
            guarded_output)

    assert RECORD.RECORD_COUNT == 11
    assert FIBRE_ONLY.PAIR_COUNT == 121
    assert HARNESS._expected_output_files() == tuple(
        "pairs/pair_%03d.json" % ordinal for ordinal in range(1, 122)
    ) + (FIBRE_ONLY.RUN_FILE,)
    HARNESS._require_callpoints()
    print(
        "kac_rank15_prepared_record_fibre_only_v2_real_integration_test: "
        "default-unrun + existing prepared root + fresh disjoint output + "
        "public reopen/run/durable-validate + exact 121-pair topology PASS")


if __name__ == "__main__":
    main()
