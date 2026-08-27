#!/usr/bin/env python3
"""Focused fake-worker tests for the level-5 real differential successor."""

from __future__ import annotations

import ast
from contextlib import redirect_stderr
from copy import deepcopy
import io
from pathlib import Path
import tempfile

import jsonschema

import canonical_identity as CI
import symmetry_a1_level5_fusion_path_real_differential as DIFF


AUTHORITY_FIELDS = (
    "production_verifier_change_authority",
    "construction_execution_authority",
    "local_validity_authority",
    "category_identity_authority",
    "category_equivalence_authority",
    "external_database_comparison_authority",
    "novelty_authority",
    "admission_authority",
    "release_authority",
    "product_authority",
)


def _candidate(*, kind: str = "positive") -> dict:
    if kind not in {"positive", "mismatch", "input_invalid"}:
        raise AssertionError("unknown synthetic candidate kind")
    equal = kind != "mismatch"
    verdict = {"status": "PROVED", "message": "exact gate passed"}
    summary = {
        "scope": "single_exact_scalar_presentation",
        "fusion": verdict,
        "braided": verdict,
        "classification": {
            "status": "MTC_pseudounitary",
            "message": "exact classification",
        },
    }
    first_failure = None
    if kind == "input_invalid":
        summary = {
            "scope": "single_exact_scalar_presentation",
            "fusion": {
                "status": "INPUT_INVALID",
                "message": "synthetic invalid scalar input",
            },
            "braided": None,
            "classification": None,
        }
        first_failure = {
            "rung": "fusion",
            "status": "INPUT_INVALID",
            "message": "synthetic invalid scalar input",
        }
    return {
        "schema": (
            "symmetry-a1-fusion-path-verifier-differential@v1-candidate"),
        "level": 5,
        "candidate_activated": False,
        "verify_source_sha256": (
            "0c8ca8f3db469597bd052db2e7551423d2b2b6584628f867be17a8885d3856b4"),
        "scheduler_qualification_id": (
            "symmetry-a1-fusion-path-scheduler-qualification-sha256:"
            "ac0cd0fda3bfc772f72317c0b5929a65c30ebd8cfbaf28fa1a8b794e78b413de"),
        "scheduler_qualification_sha256": (
            "278cefb8de9fe629654b7fc062c68101cbb1234a22eee90f34bbad63ee99d275"),
        "dense_full_verifier_invocation_count": 1,
        "path_candidate_invocation_count": 1,
        "dense_and_path_verdicts_exactly_equal": equal,
        "first_failure_coordinate_and_message_equal": equal,
        "dense_first_equation_failure": first_failure,
        "path_first_equation_failure": (
            deepcopy(first_failure) if equal else {
                "rung": "fusion", "status": "REJECTED",
                "message": "synthetic path mismatch"}),
        "dense": summary,
        "path_candidate": deepcopy(summary),
        "full_pentagon_equation_set_semantics": True,
        "both_full_hexagon_equation_sets_semantics": True,
        "preserves_dense_label_traversal_order": True,
        "sample_or_cap_used": False,
        "timeout_used": False,
        "authority_boundaries": {
            field: False for field in AUTHORITY_FIELDS
        },
    }


def _runtime_profile() -> dict:
    return {
        "python": {
            "configured_locator_sha256": "1" * 64,
            "resolved_locator_sha256": "2" * 64,
            "executable_sha256": "3" * 64,
            "version": [3, 12, 13],
            "implementation": "cpython",
            "optimize": 0,
            "dependency_distribution_count": 9,
            "dependency_fingerprint_sha256": "4" * 64,
            "dependency_fingerprint_covers_complete_distribution_trees": True,
        },
        "julia": {
            "configured_locator_sha256": "5" * 64,
            "resolved_locator_sha256": "6" * 64,
            "executable_sha256": "7" * 64,
            "project_relative_path": "prototype/jl",
            "depot_locator_sha256": "8" * 64,
            "scientific_environment_sha256": "9" * 64,
            "version": "1.12.6",
            "kernel": "Synthetic",
            "architecture": "test",
            "thread_count": 1,
            "manifest_sha256": "a" * 64,
            "package_versions": {
                name: {"manifest": version, "runtime": version}
                for name, version in (
                    ("Nemo", "0.52.4"), ("Hecke", "0.39.14"),
                    ("JSON", "1.4.0"))
            },
            "effective_fingerprint_sha256": "b" * 64,
        },
        "complete_runtime_binding_sha256": "c" * 64,
        "complete_runtime_binding_observed_pre_and_post": True,
    }


def _synthetic_scalar_spec() -> dict:
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "multiplicity_free": True,
        "cat": "synthetic-level-5-test-only",
        "unit": "0",
        "labels": [str(index) for index in range(6)],
        "N": [["n%d" % index, "1"] for index in range(56)],
        "F": {"f%d" % index: "1" for index in range(633)},
        "R": {"r%d" % index: "1" for index in range(45)},
        "ring": {},
        "unrecognised": [],
    }


def _context(construction_primary: Path) -> dict:
    scalar_spec = _synthetic_scalar_spec()
    payload = CI.canonical_bytes(scalar_spec) + b"\n"
    construction_input = deepcopy(DIFF._CONSTRUCTION_INPUT)
    construction_input["canonical_scalar_spec"] = {
        "relative_name": DIFF.SCALAR_SPEC_FILE,
        "byte_count": len(payload),
        "sha256": DIFF.SINGLE.FAMILY._PRODUCTION_SHA256(payload),
    }
    return {
        "expected_commit": "1" * 40,
        "source_bindings": [
            {
                "relative_path": relative,
                "byte_count": index + 1,
                "sha256": "%064x" % (index + 1),
            }
            for index, relative in enumerate(DIFF._SOURCE_FILES)
        ],
        "runtime_profile": _runtime_profile(),
        "runtime": {
            "_julia_locator": "/synthetic/julia",
            "_scientific_environment": {
                "JULIA_DEPOT_PATH": "/synthetic/depot",
            },
        },
        "construction_primary": construction_primary,
        "construction_input": construction_input,
        "construction_scalar_spec": scalar_spec,
    }


class _FakeWorker:
    def __init__(
            self, *, kind: str = "positive", tamper_scalar: bool = False
            ) -> None:
        self.kind = kind
        self.tamper_scalar = tamper_scalar
        self.calls: list[list[str]] = []

    def run(self, command, stdout_path, stderr_path, _environment):
        self.calls.append([str(item) for item in command])
        stdout_path.write_bytes(CI.canonical_bytes(
            _candidate(kind=self.kind)) + b"\n")
        stderr_path.write_bytes(b"synthetic retained stderr\n")
        if self.tamper_scalar:
            Path(command[-1]).write_bytes(b"{}\n")
        return {
            "wall_nanoseconds": 1,
            "user_cpu_microseconds": 2,
            "system_cpu_microseconds": 3,
            "max_rss_native_units_after": 4,
            "returncode": 0 if self.kind == "positive" else 2,
        }


def _run_fake(
        root: Path, *, kind: str = "positive", tamper_scalar: bool = False,
        stage_hook=lambda _stage: None,
        finish_context=lambda _context: None) -> tuple[dict | None, Path, _FakeWorker]:
    root = root.resolve()
    construction = root / "construction"
    construction.mkdir()
    primary = construction / "primary-output.json"
    primary.write_bytes(b"synthetic exact input")
    output = root / "output"
    worker = _FakeWorker(kind=kind, tamper_scalar=tamper_scalar)
    context = _context(primary)
    original_construction_input = DIFF._PRODUCTION_CONSTRUCTION_INPUT
    DIFF._PRODUCTION_CONSTRUCTION_INPUT = context["construction_input"]
    try:
        try:
            result = DIFF._execute_prepared(
                context=context, output=output,
                run_worker=worker.run, finish_context=finish_context,
                stage_hook=stage_hook)
        except DIFF.A1Level5FusionPathDifferentialMismatch:
            if kind == "positive":
                raise
            result = None
    finally:
        DIFF._PRODUCTION_CONSTRUCTION_INPUT = original_construction_input
    return result, output, worker


def _static_contract() -> None:
    source = Path(DIFF.__file__).read_text(encoding="utf-8")
    tree = ast.parse(source)
    imports = {
        alias.name.split(".")[0]
        for node in ast.walk(tree)
        if isinstance(node, ast.Import)
        for alias in node.names
    } | {
        (node.module or "").split(".")[0]
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom)
    }
    assert not imports.intersection({
        "source_universe_anyonwiki", "source_universe_ghy",
        "source_universe_kac", "external_record_union_selector", "kb_ingest",
    })
    assert "class Capability" not in source
    assert "supervisor" not in source.lower()
    assert "resume_real" not in source.lower()
    assert "same_campaign_resume" not in source.lower()
    assert callable(DIFF.reopen_differential_artifact)
    complete_source = source[
        source.index("def _complete_document("):
        source.index("def _failure_document(")]
    reopen_source = source[
        source.index("def _reopen_differential_artifact_core("):
        source.index("def _argument_parser(")]
    assert "public_durable_reopen_passed" not in complete_source
    assert '"public_durable_reopen_required": True' in complete_source
    assert '"public_durable_reopen_passed": True' in reopen_source
    assert DIFF.LEVEL == 5
    assert DIFF.CONSTRUCTION_COMMIT == (
        "00d0d3d90246af90f6fbd45610300705391f018f")
    assert DIFF._CONSTRUCTION_INPUT["canonical_primary"]["sha256"] == (
        "93fe6b7662eb496e8a8c65b7c15083cb518528eadb1a4bab49253e66a524a46d")
    assert DIFF._CONSTRUCTION_INPUT["canonical_scalar_spec"] == {
        "relative_name": "exact-scalar-spec.json",
        "byte_count": 50685,
        "sha256": (
            "657adc8bf372b6b9dbb05c958e838463ec8fc3a6e895f89eec5c4136f22302e7"),
    }
    assert DIFF._CONSTRUCTION_INPUT["upstream_modular_class"] == (
        "MTC_pseudounitary")
    assert DIFF._SOURCE_FILES[:3] == (
        "prototype/symmetry_a1_level5_fusion_path_real_differential.py",
        "prototype/schemas/"
        "symmetry_a1_level5_fusion_path_real_differential_v1_candidate.schema.json",
        "prototype/schemas/"
        "symmetry_a1_fusion_path_verifier_differential_v1_candidate.schema.json",
    )
    assert "prototype/campaigns/symmetry_a1_fusion_path_scheduler_qualification_v1.json" in DIFF._SOURCE_FILES
    assert "prototype/jl/src/Verify.jl" in DIFF._SOURCE_FILES
    driver_source = DIFF.DRIVER.read_text(encoding="utf-8")
    assert 'result["dense_first_equation_failure"] === nothing' in driver_source
    assert 'dense["fusion"]["status"] == "PROVED"' in driver_source
    assert 'dense["braided"]["status"] == "PROVED"' in driver_source
    assert 'dense["classification"]["status"] == "MTC_pseudounitary"' in (
        driver_source)
    candidate_source = (
        DIFF.REPO / "prototype" / "jl" / "src" /
        "SymmetryA1FusionPathVerifierCandidate.jl").read_text(
            encoding="utf-8")
    assert "dense_started_ns = time_ns()" in candidate_source
    assert "candidate_started_ns = time_ns()" in candidate_source
    assert (
        "AUTOTQFT_ORDERED_NONISOLATED_DENSE_ELAPSED_NS" in
        candidate_source)
    assert (
        "AUTOTQFT_ORDERED_NONISOLATED_PATH_ELAPSED_NS" in
        candidate_source)
    assert '"dense_elapsed_ns"' not in candidate_source
    assert '"path_elapsed_ns"' not in candidate_source
    assert "positive || exit(2)" in driver_source
    assert len(DIFF._STAGES) == 10
    assert DIFF._STAGES[-1] == "COMPLETE_PUBLISH"
    assert DIFF._PRODUCTION_RUNTIME_PROFILE is (
        DIFF.SINGLE._PRODUCTION_RUNTIME_PROFILE)
    assert DIFF._PRODUCTION_REQUIRE_EXACT_TOPOLOGY is (
        DIFF.SINGLE._PRODUCTION_REQUIRE_EXACT_TOPOLOGY)
    DIFF._validators()
    DIFF._require_callpoints()


def _default_unrun() -> None:
    with redirect_stderr(io.StringIO()):
        try:
            DIFF.main([
                "--expected-commit", "0" * 40,
                "--construction-output-dir", "/does/not/run/input",
                "--output-dir", "/does/not/run/output",
            ])
        except SystemExit as exc:
            assert exc.code == 2
        else:
            raise AssertionError("differential ran without explicit opt-in")


def _positive_gate_semantics() -> None:
    positive = _candidate(kind="positive")
    assert DIFF._positive_success_gate(positive, "MTC_pseudounitary")
    assert not DIFF._positive_success_gate(positive, "MTC_nonunitary")
    wrong_classification = deepcopy(positive)
    for role in ("dense", "path_candidate"):
        wrong_classification[role]["classification"]["status"] = (
            "MTC_nonunitary")
    assert DIFF._exact_equality_observed(wrong_classification)
    assert not DIFF._positive_success_gate(
        wrong_classification, "MTC_pseudounitary")
    assert not DIFF._positive_success_gate(
        _candidate(kind="input_invalid"), "MTC_pseudounitary")


def _public_guard_direct_alias_dual() -> None:
    cases = tuple(
        (DIFF, direct_name, alias_name)
        for direct_name, alias_name in DIFF._LOCAL_CALLPOINT_PAIRS
    ) + tuple(
        (owner, direct_name, alias_name)
        for owner, direct_name, alias_name in DIFF._DEPENDENCY_PAIRS
    )
    for owner, direct_name, alias_name in cases:
        direct = getattr(owner, direct_name)
        alias = getattr(DIFF, alias_name)
        for direct_changed, alias_changed in (
                (True, False), (False, True), (True, True)):
            entered: list[bool] = []

            def forged(*_arguments, **_keywords):
                entered.append(True)
                raise AssertionError("forged callpoint entered")

            try:
                if direct_changed:
                    setattr(owner, direct_name, forged)
                if alias_changed:
                    setattr(DIFF, alias_name, forged)
                try:
                    DIFF.execute_real(
                        repo="", expected_commit="",
                        construction_output_dir="", output_dir="")
                except (DIFF.A1Level5FusionPathDifferentialRejected,
                        DIFF.SINGLE.A1Level5ConstructionFreezeRejected,
                        DIFF.SINGLE.FAMILY.A1Levels5Through13ResumeRejected):
                    pass
                else:
                    raise AssertionError("forged callpoint was accepted")
                assert entered == []
            finally:
                setattr(owner, direct_name, direct)
                setattr(DIFF, alias_name, alias)

    route_cases = (
        ("execute_real", "_PRODUCTION_EXECUTE_REAL",
         lambda route: route(repo="", expected_commit="",
                             construction_output_dir="", output_dir="")),
        ("reopen_differential_artifact",
         "_PRODUCTION_REOPEN_DIFFERENTIAL_ARTIFACT",
         lambda route: route("", "")),
        ("_require_callpoints", "_PRODUCTION_REQUIRE_CALLPOINTS",
         lambda route: route()),
        ("main", "_PRODUCTION_MAIN", lambda route: route([])),
    )
    for direct_name, alias_name, invoke in route_cases:
        route = getattr(DIFF, direct_name)
        alias = getattr(DIFF, alias_name)
        assert route is alias
        for names in ((direct_name,), (alias_name,),
                      (direct_name, alias_name)):
            try:
                for name in names:
                    setattr(DIFF, name, lambda *_a, **_k: None)
                try:
                    invoke(route)
                except DIFF.A1Level5FusionPathDifferentialRejected:
                    pass
                else:
                    raise AssertionError("public route remint was accepted")
            finally:
                setattr(DIFF, direct_name, route)
                setattr(DIFF, alias_name, alias)


def _successful_lifecycle() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary).resolve()
        publications: list[Path] = []
        original = DIFF._PRODUCTION_ATOMIC_JSON

        def observed(path, document):
            original(path, document)
            publications.append(path)

        DIFF._PRODUCTION_ATOMIC_JSON = observed
        try:
            result, output, worker = _run_fake(root)
        finally:
            DIFF._PRODUCTION_ATOMIC_JSON = original
        assert result is not None
        assert len(worker.calls) == 1
        command = worker.calls[0]
        assert command.count(str(DIFF.DRIVER)) == 1
        assert command[-2:] == [
            "5", str(output / DIFF.SCALAR_SPEC_FILE)]
        assert publications[-1] == output / DIFF.COMPLETE_FILE
        assert {path.name for path in output.iterdir()} == DIFF._FINAL_FILES
        assert (output / DIFF.RAW_STDOUT_FILE).read_bytes() == (
            CI.canonical_bytes(_candidate(kind="positive")) + b"\n")
        assert (output / DIFF.STDERR_FILE).read_bytes() == (
            b"synthetic retained stderr\n")
        receipt = DIFF._PRODUCTION_LOAD_JSON(
            output / DIFF.RECEIPT_FILE, canonical=True)
        complete = DIFF._PRODUCTION_LOAD_JSON(
            output / DIFF.COMPLETE_FILE, canonical=True)
        assert receipt["body"]["execution"] == DIFF._execution()
        assert result["body"]["observed_differential"] == _candidate(
            kind="positive")
        assert result["body"]["positive_success_gate_passed"] is True
        assert result["body"]["scalar_spec_artifact"] == (
            receipt["body"]["artifacts"][DIFF.SCALAR_SPEC_FILE])
        assert result["body"]["candidate_activated"] is False
        assert result["body"]["path_differential_qualified"] is False
        assert all(value is False for value in
                   result["body"]["authority_boundaries"].values())
        assert complete["body"]["root_complete_published_last"] is True
        assert complete["body"]["public_durable_reopen_required"] is True
        assert "public_durable_reopen_passed" not in complete["body"]
        DIFF._validate_success_closure(
            output, expected_context=_context(
                root / "construction" / "primary-output.json"),
            expected_scalar_spec=_synthetic_scalar_spec(),
            include_complete=True)


def _mismatch_is_observation_only() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        finish_count = 0

        def observed_finish(_context):
            nonlocal finish_count
            finish_count += 1

        result, output, worker = _run_fake(
            Path(temporary), kind="mismatch",
            finish_context=observed_finish)
        assert result is None
        assert len(worker.calls) == 1
        assert finish_count == 1
        assert {path.name for path in output.iterdir()} == DIFF._MISMATCH_FILES
        assert not (output / DIFF.RECEIPT_FILE).exists()
        assert not (output / DIFF.RESULT_FILE).exists()
        assert not (output / DIFF.COMPLETE_FILE).exists()
        assert not (output / DIFF.FAILURE_FILE).exists()
        mismatch = DIFF._validate_envelope(DIFF._PRODUCTION_LOAD_JSON(
            output / DIFF.MISMATCH_FILE, canonical=True))
        assert mismatch["body"]["exact_equality_observed"] is False
        assert mismatch["body"]["positive_success_gate_passed"] is False
        assert mismatch["body"]["execution"] == DIFF._execution()
        assert mismatch["body"]["path_differential_qualified"] is False
        assert all(value is False for value in
                   mismatch["body"]["authority_boundaries"].values())


def _identical_input_invalid_is_observation_only() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        result, output, worker = _run_fake(
            Path(temporary), kind="input_invalid")
        assert result is None
        assert len(worker.calls) == 1
        assert {path.name for path in output.iterdir()} == DIFF._MISMATCH_FILES
        assert not (output / DIFF.RECEIPT_FILE).exists()
        assert not (output / DIFF.RESULT_FILE).exists()
        assert not (output / DIFF.COMPLETE_FILE).exists()
        mismatch = DIFF._validate_envelope(DIFF._PRODUCTION_LOAD_JSON(
            output / DIFF.MISMATCH_FILE, canonical=True))
        assert mismatch["body"]["exact_equality_observed"] is True
        assert mismatch["body"]["positive_success_gate_passed"] is False
        assert mismatch["body"]["observed_differential"]["dense"][
            "fusion"]["status"] == "INPUT_INVALID"


def _input_artifact_tamper_rejected() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary).resolve()
        try:
            _run_fake(root, tamper_scalar=True)
        except DIFF.A1Level5FusionPathDifferentialRejected:
            pass
        else:
            raise AssertionError("tampered scalar input artifact was accepted")
        output = root / "output"
        assert not (output / DIFF.RECEIPT_FILE).exists()
        assert not (output / DIFF.RESULT_FILE).exists()
        assert not (output / DIFF.COMPLETE_FILE).exists()
        failure = DIFF._validate_envelope(DIFF._PRODUCTION_LOAD_JSON(
            output / DIFF.FAILURE_FILE, canonical=True))
        assert failure["final_complete_published"] is False


def _fault_prefixes() -> None:
    for target in DIFF._STAGES:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()

            def stop(stage):
                if stage == target:
                    raise RuntimeError("synthetic stage failure")

            try:
                _run_fake(root, stage_hook=stop)
            except RuntimeError as exc:
                assert str(exc) == "synthetic stage failure"
            else:
                raise AssertionError("failure stage was not reached")
            output = root / "output"
            assert not (output / DIFF.COMPLETE_FILE).exists()
            if not output.exists():
                assert target == "OUTPUT_CREATE"
                continue
            failure = DIFF._validate_envelope(DIFF._PRODUCTION_LOAD_JSON(
                output / DIFF.FAILURE_FILE, canonical=True))
            assert failure["stage"] == target
            assert failure["final_complete_published"] is False


def _tamper_and_bool_as_int() -> None:
    mutators = []
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary).resolve()
        result, output, _ = _run_fake(root)
        assert result is not None
        context = _context(root / "construction" / "primary-output.json")
        baseline_result = DIFF._PRODUCTION_LOAD_JSON(
            output / DIFF.RESULT_FILE, canonical=True)
        baseline_complete = DIFF._PRODUCTION_LOAD_JSON(
            output / DIFF.COMPLETE_FILE, canonical=True)

        authority = deepcopy(baseline_result)
        authority["body"]["authority_boundaries"][
            "local_validity_authority"] = True
        mutators.append(authority)
        construction = deepcopy(baseline_result)
        construction["body"]["construction_input"]["complete"][
            "document_id"] += "-changed"
        mutators.append(construction)
        differential = deepcopy(baseline_result)
        differential["body"]["observed_differential"][
            "candidate_activated"] = True
        mutators.append(differential)
        boolean_count = deepcopy(baseline_result)
        boolean_count["body"]["execution"][
            "differential_worker_process_count"] = True
        mutators.append(boolean_count)
        for forged in mutators:
            try:
                DIFF._validate_envelope(forged)
            except DIFF.A1Level5FusionPathDifferentialRejected:
                pass
            else:
                raise AssertionError("strict schema accepted forged result")

        changed_complete = deepcopy(baseline_complete)
        changed_complete["body"]["path_differential_qualified"] = True
        DIFF._PRODUCTION_ATOMIC_JSON(
            output / DIFF.COMPLETE_FILE, changed_complete)
        try:
            DIFF._validate_success_closure(
                output, expected_context=context,
                expected_scalar_spec=_synthetic_scalar_spec(),
                include_complete=True)
        except DIFF.A1Level5FusionPathDifferentialRejected:
            pass
        else:
            raise AssertionError("tampered COMPLETE was accepted")

    bool_candidate = _candidate()
    bool_candidate["dense_full_verifier_invocation_count"] = True
    try:
        DIFF._validate_candidate(bool_candidate)
    except DIFF.A1Level5FusionPathDifferentialRejected:
        pass
    else:
        raise AssertionError("candidate bool-as-int was accepted")


def main() -> int:
    _static_contract()
    _default_unrun()
    _positive_gate_semantics()
    _public_guard_direct_alias_dual()
    _successful_lifecycle()
    _mismatch_is_observation_only()
    _identical_input_invalid_is_observation_only()
    _input_artifact_tamper_rejected()
    _fault_prefixes()
    _tamper_and_bool_as_int()
    print(
        "symmetry_a1_level5_fusion_path_real_differential_test=PASS "
        "worker=1 dense=1 path=1 direct_alias_dual=true "
        "local_callpoints=%d dependency_callpoints=%d forged_entered=0 "
        "fault_prefixes=10 mismatch_complete=false "
        "identical_input_invalid_complete=false input_tamper=true tamper=true "
        "bool_as_int=false candidate_activated=false "
        "path_differential_qualified=false authority=false" % (
            len(DIFF._LOCAL_CALLPOINT_PAIRS), len(DIFF._DEPENDENCY_PAIRS)))
    return 0


if __name__ == "__main__":
    main()
