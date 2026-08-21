#!/usr/bin/env python3
"""Cheap structural/adversarial controls for the unrun invariant-root bundle."""

from __future__ import annotations

import ast
import copy
from contextlib import redirect_stderr
import inspect
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import canonical_identity as CI
import three_database_current_invariant_root_bundle as BUNDLE
import three_database_reference_scope_real_integration_test as SCOPE_TEST


def _must_fail(action, text=None):
    try:
        action()
    except (
            BUNDLE.CurrentInvariantRootBundleRejected,
            BUNDLE.CurrentInvariantRootBundleUnavailable,
            BUNDLE.REAL_SCOPE.ThreeDatabaseReferenceScopeRealIntegrationRejected,
            RuntimeError, TypeError, ValueError) as exc:
        if text is not None:
            assert text in str(exc)
        return
    raise AssertionError("off-contract invariant-root bundle was accepted")


def _fake_universe(source_id, source_registry):
    universe = SCOPE_TEST._fake_universe(source_id, source_registry)
    available = BUNDLE.EXPECTED_INVARIANT_ARTIFACT_COUNTS[source_id]
    for ordinal, record in enumerate(universe["body"]["records"]):
        if ordinal < available:
            mapping = {
                "mapping_kind": "exact_necessary_invariants",
                "state": "AVAILABLE",
            }
        else:
            mapping = {
                "mapping_kind": "exact_necessary_invariants",
                "state": "UNAVAILABLE",
            }
        record["comparison_mappings"] = [mapping]
    return universe


def _synthetic_pipeline(source_registry):
    events = []

    def aw(_source, artifact_root, registry):
        events.append("anyonwiki")
        assert registry is source_registry and os.path.isdir(artifact_root)
        return _fake_universe("anyonwiki", registry)

    def ghy(_source, artifact_root, registry):
        events.append("gannon_hoehn")
        assert registry is source_registry and os.path.isdir(artifact_root)
        return _fake_universe("gannon_hoehn", registry)

    def kac(_capture, _derived, artifact_root, registry):
        events.append("kac")
        assert registry is source_registry and os.path.isdir(artifact_root)
        return _fake_universe("kac", registry)

    def reopen(path, *, source_registry):
        events.append("durable_bundle_reopen")
        raw = Path(path).read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
        BUNDLE._validate_envelope(document)
        root = os.path.realpath(os.path.dirname(path))
        artifact_roots = {
            source_id: os.path.realpath(os.path.join(root, source_id))
            for source_id in BUNDLE.SOURCE_ORDER}
        assert source_registry is registry
        assert all(os.path.isdir(value) for value in artifact_roots.values())
        assert all(os.path.isfile(os.path.join(
            value, BUNDLE.UNIVERSE_FILE)) for value in artifact_roots.values())
        return BUNDLE.FrozenCurrentInvariantRootBundle(
            document, raw, artifact_roots)

    registry = source_registry
    binding = {
        "repo": os.path.realpath(BUNDLE.REAL_SCOPE.IMPORTED_REPO),
        "anyonwiki_root": "/synthetic/anyonwiki",
        "ghy_capture_root": "/synthetic/ghy",
        "kac_source_capture": "/synthetic/kac-capture",
        "kac_validation_derived": "/synthetic/kac-derived",
        "runtime_fingerprint_sha256": "c" * 64,
    }
    commit = "d" * 40
    with tempfile.TemporaryDirectory(
            prefix="autotqft-invariant-root-bundle-control-") as parent:
        output_root = os.path.join(parent, "bundle")
        os.mkdir(output_root)
        output_root = os.path.realpath(output_root)
        frozen, calls = BUNDLE._pipeline_core(
            binding, output_root, source_registry, commit,
            (aw, ghy, kac, reopen))
        assert os.path.isfile(os.path.join(output_root, BUNDLE.BUNDLE_FILE))
        for source_id in BUNDLE.SOURCE_ORDER:
            assert os.path.isfile(os.path.join(
                output_root, source_id, BUNDLE.UNIVERSE_FILE))
        assert frozen.raw_bytes == CI.canonical_bytes(frozen.document)
        assert frozen.document["body"]["repository_commit"] == commit
        assert frozen.document["body"][
            "available_exact_invariant_artifact_count"] == 3826
        assert frozen.document["body"]["execution_topology"] == {
            "source_generator_call_counts": {
                "anyonwiki": 1, "gannon_hoehn": 1, "kac": 1},
            "persistent_artifact_root_count": 3,
            "sealed_source_universe_document_count": 3,
            "durable_bundle_reopen_count": 1,
            "union_selection_execution_count": 0,
            "reference_scope_build_count": 0,
            "independent_source_replay_count": 0,
            "full_native_composition_count": 0,
            "candidate_comparison_count": 0,
            "candidate_c4_execution_count": 0,
            "candidate_c5_execution_count": 0,
            "candidate_julia_sp2_execution_count": 0,
        }
        assert all(
            frozen.document["body"][field] is False
            for field in BUNDLE._FALSE_AUTHORITIES)
        control_document = copy.deepcopy(frozen.document)
        control_root = output_root
    assert events == [
        "anyonwiki", "gannon_hoehn", "kac", "durable_bundle_reopen"]
    assert calls == {
        "anyonwiki": 1, "gannon_hoehn": 1, "kac": 1,
        "durable_bundle_reopen": 1}

    forged = copy.deepcopy(control_document)
    forged["body"]["product_authority"] = True
    _must_fail(lambda: BUNDLE._validate_envelope(forged))
    forged = copy.deepcopy(control_document)
    forged["body"]["sources"][0]["artifact_root_relative"] = "../escape"
    forged["bundle_id"] = BUNDLE._bundle_id(forged["body"])
    _must_fail(lambda: BUNDLE._validate_envelope(forged))
    forged = copy.deepcopy(control_document)
    forged["body"]["sources"][1][
        "available_exact_invariant_artifact_count"] -= 1
    forged["bundle_id"] = BUNDLE._bundle_id(forged["body"])
    _must_fail(lambda: BUNDLE._validate_envelope(forged))
    forged = copy.deepcopy(control_document)
    forged["body"]["execution_topology"][
        "union_selection_execution_count"] = False
    forged["bundle_id"] = BUNDLE._bundle_id(forged["body"])
    _must_fail(lambda: BUNDLE._validate_envelope(forged))
    forged = copy.deepcopy(control_document)
    forged["body"]["execution_topology"]["source_generator_call_counts"][
        "anyonwiki"] = True
    forged["bundle_id"] = BUNDLE._bundle_id(forged["body"])
    _must_fail(lambda: BUNDLE._validate_envelope(forged))
    forged = copy.deepcopy(control_document)
    forged["body"]["sources"][2]["source_item_count"] = True
    forged["bundle_id"] = BUNDLE._bundle_id(forged["body"])
    _must_fail(lambda: BUNDLE._validate_envelope(forged))
    assert not os.path.exists(control_root)


def _binding_and_isolation_control():
    with tempfile.TemporaryDirectory(
            prefix="autotqft-invariant-root-input-control-") as input_parent:
        anyonwiki = os.path.join(input_parent, "anyonwiki")
        ghy = os.path.join(input_parent, "ghy")
        os.mkdir(anyonwiki)
        os.mkdir(ghy)
        capture = os.path.join(input_parent, "capture.json")
        derived = os.path.join(input_parent, "derived.json")
        Path(capture).write_text("{}\n", encoding="utf-8")
        Path(derived).write_text("{}\n", encoding="utf-8")
        environment = dict(os.environ)
        environment.update({
            BUNDLE.REAL_SCOPE.RUNTIME_ENVIRONMENT_KEY: sys.executable,
            BUNDLE.REAL_SCOPE.SOURCE_ENVIRONMENT_KEYS[0]: anyonwiki,
            BUNDLE.REAL_SCOPE.SOURCE_ENVIRONMENT_KEYS[1]: ghy,
            BUNDLE.REAL_SCOPE.SOURCE_ENVIRONMENT_KEYS[2]: capture,
            BUNDLE.REAL_SCOPE.SOURCE_ENVIRONMENT_KEYS[3]: derived,
        })
        binding = BUNDLE._PRODUCTION_REQUIRE_BINDING(
            repo=str(BUNDLE.REAL_SCOPE.IMPORTED_REPO),
            anyonwiki_root=anyonwiki, ghy_capture_root=ghy,
            kac_source_capture=capture, kac_validation_derived=derived,
            environment=environment)
        with tempfile.TemporaryDirectory(
                prefix="autotqft-invariant-root-output-control-"
                ) as output_parent:
            safe_environment = dict(environment)
            safe_environment["TMPDIR"] = output_parent
            output = os.path.join(output_parent, "bundle")
            assert BUNDLE._PRODUCTION_FRESH_OUTPUT(
                output, binding, safe_environment) == os.path.realpath(output)
            _must_fail(lambda: BUNDLE._PRODUCTION_FRESH_OUTPUT(
                output, binding, safe_environment), "fresh")

            inside_source = os.path.join(anyonwiki, "must-not-create")
            _must_fail(lambda: BUNDLE._PRODUCTION_FRESH_OUTPUT(
                inside_source, binding, safe_environment), "overlaps")
            assert not os.path.lexists(inside_source)

            unsafe_environment = dict(environment)
            unsafe_environment["TMPDIR"] = anyonwiki
            unsafe_output = os.path.join(output_parent, "unsafe-tmp")
            _must_fail(lambda: BUNDLE._PRODUCTION_FRESH_OUTPUT(
                unsafe_output, binding, unsafe_environment), "overlaps")
            assert not os.path.lexists(unsafe_output)


def main():
    source = inspect.getsource(BUNDLE)
    tree = ast.parse(source)
    imported = {
        node.names[0].name
        for node in ast.walk(tree) if isinstance(node, ast.Import)
    }
    assert not imported.intersection({
        "external_record_union_selector",
        "solver_verifier_three_database_reference_scope",
        "external_record_native_claim_composition",
        "solver_verifier_rank2_three_database_action_executor",
        "causal_discovery_bounded_rank2_pilot",
        "solver_verifier_causal_survivor_identity",
    })
    pipeline_source = inspect.getsource(BUNDLE._pipeline_core)
    for forbidden in (
            "TemporaryDirectory", "select_external_record_union",
            "freeze_reference_scope", "independent", "native", "comparison",
            "C4", "C5", "SP2"):
        assert forbidden not in pipeline_source
    main_source = inspect.getsource(BUNDLE.main)
    assert main_source.index("_PRODUCTION_FRESH_OUTPUT") < main_source.index(
        "_PRODUCTION_EXECUTE_PIPELINE")
    assert BUNDLE._PRODUCTION_REQUIRE_BINDING is (
        BUNDLE.REAL_SCOPE._PRODUCTION_REQUIRE_BINDING)
    assert BUNDLE._PRODUCTION_FRESH_OUTPUT is (
        BUNDLE.REAL_SCOPE._PRODUCTION_FRESH_OUTPUT)
    assert BUNDLE._PRODUCTION_LOAD_REGISTRY is (
        BUNDLE.REAL_SCOPE._PRODUCTION_LOAD_REGISTRY)
    assert BUNDLE._PRODUCTION_ANYONWIKI_GENERATE is (
        BUNDLE.REAL_SCOPE._PRODUCTION_ANYONWIKI_GENERATE)
    assert BUNDLE._PRODUCTION_GHY_GENERATE is (
        BUNDLE.REAL_SCOPE._PRODUCTION_GHY_GENERATE)
    assert BUNDLE._PRODUCTION_KAC_GENERATE is (
        BUNDLE.REAL_SCOPE._PRODUCTION_KAC_GENERATE)
    BUNDLE._require_production_callpoints()

    completed = subprocess.run(
        [sys.executable, "-B", os.path.abspath(BUNDLE.__file__), "--help"],
        cwd=BUNDLE.REAL_SCOPE.IMPORTED_REPO, check=False,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    assert completed.returncode == 0
    assert "--run-real-bundle" in completed.stdout
    for name in (
            "--anyonwiki-root", "--ghy-capture-root",
            "--kac-source-capture", "--kac-validation-derived",
            "--output-dir"):
        assert name in completed.stdout

    binding_entered = []
    original_binding_alias = BUNDLE._PRODUCTION_REQUIRE_BINDING

    def forbidden_binding(**_keywords):
        binding_entered.append(True)
        raise AssertionError("default CLI entered real binding")

    BUNDLE._PRODUCTION_REQUIRE_BINDING = forbidden_binding
    try:
        with redirect_stderr(io.StringIO()):
            try:
                BUNDLE.main([
                    "--repo", str(BUNDLE.REAL_SCOPE.IMPORTED_REPO),
                    "--anyonwiki-root", "/not/read/anyonwiki",
                    "--ghy-capture-root", "/not/read/ghy",
                    "--kac-source-capture", "/not/read/capture",
                    "--kac-validation-derived", "/not/read/derived",
                    "--output-dir", "/not/create/output",
                ])
            except SystemExit as exc:
                assert exc.code == 2
            else:
                raise AssertionError("default CLI executed without opt-in")
    finally:
        BUNDLE._PRODUCTION_REQUIRE_BINDING = original_binding_alias
    assert binding_entered == []
    BUNDLE._require_production_callpoints()

    source_registry = BUNDLE._PRODUCTION_LOAD_REGISTRY()
    _synthetic_pipeline(source_registry)
    _binding_and_isolation_control()

    public_faults = (
        (BUNDLE.REAL_SCOPE, "_require_production_callpoints"),
        (BUNDLE.REAL_SCOPE, "_PRODUCTION_REQUIRE_BINDING"),
        (BUNDLE.REAL_SCOPE, "_PRODUCTION_FRESH_OUTPUT"),
        (BUNDLE.REAL_SCOPE, "_PRODUCTION_ANYONWIKI_GENERATE"),
        (BUNDLE.REAL_SCOPE, "_PRODUCTION_GHY_GENERATE"),
        (BUNDLE.REAL_SCOPE, "_PRODUCTION_KAC_GENERATE"),
        (BUNDLE.SOURCE, "load_source_universe"),
        (BUNDLE.CI, "canonical_bytes"),
        (BUNDLE, "_document"),
        (BUNDLE, "_validate_envelope"),
        (BUNDLE, "reopen_current_invariant_root_bundle"),
        (BUNDLE, "_write_new"),
        (BUNDLE, "_pipeline_core"),
        (BUNDLE, "_execute_pipeline"),
    )
    with tempfile.TemporaryDirectory(
            prefix="autotqft-invariant-root-callpoint-control-") as parent:
        for ordinal, (owner, name) in enumerate(public_faults):
            entered = []
            output = os.path.join(parent, "must-not-create-%02d" % ordinal)

            def injected(*_arguments, **_keywords):
                entered.append(True)
                raise AssertionError("injected bundle callpoint entered")

            original = getattr(owner, name)
            setattr(owner, name, injected)
            try:
                _must_fail(lambda: BUNDLE.main([
                    "--repo", str(BUNDLE.REAL_SCOPE.IMPORTED_REPO),
                    "--anyonwiki-root", "/not/read/anyonwiki",
                    "--ghy-capture-root", "/not/read/ghy",
                    "--kac-source-capture", "/not/read/capture",
                    "--kac-validation-derived", "/not/read/derived",
                    "--output-dir", output,
                    "--run-real-bundle",
                ]), "callpoint binding")
                assert entered == [] and not os.path.lexists(output)
            finally:
                setattr(owner, name, original)
            BUNDLE._require_production_callpoints()

    with tempfile.TemporaryDirectory(
            prefix="autotqft-invariant-root-write-control-") as parent:
        path = os.path.join(parent, "create-new.json")
        BUNDLE._write_new(path, b"first")
        _must_fail(lambda: BUNDLE._write_new(path, b"second"), "created")
        traversal = os.path.join(parent, "missing")
        _must_fail(lambda: BUNDLE._safe_relative(
            parent, "../escape", directory=False), "locator")
        assert not os.path.exists(traversal)

    print(
        "three_database_current_invariant_root_bundle "
        "structural/once-only/persistence/isolation/adversarial controls: PASS "
        "real_bundle=not_run")


if __name__ == "__main__":
    main()
