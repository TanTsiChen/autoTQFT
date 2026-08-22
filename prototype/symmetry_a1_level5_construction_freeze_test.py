#!/usr/bin/env python3
"""Cheap fake-runtime/adversarial tests for singleton A1 level-5 freeze."""

from __future__ import annotations

import ast
from contextlib import redirect_stderr
from copy import deepcopy
import io
from pathlib import Path
import tempfile

import jsonschema

import canonical_identity as CI
import symmetry_a1_level5_construction_freeze as SINGLE


def _telemetry() -> dict:
    return {
        "wall_nanoseconds": 1,
        "user_cpu_microseconds": 2,
        "system_cpu_microseconds": 3,
        "max_rss_native_units_after": 4,
    }


def _runtime_profile() -> dict:
    packages = {
        name: {"manifest": version, "runtime": version}
        for name, version in (
            ("Nemo", "0.52.4"),
            ("Hecke", "0.39.14"),
            ("JSON", "1.4.0"),
        )
    }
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
            "package_versions": packages,
            "effective_fingerprint_sha256": "b" * 64,
        },
        "complete_runtime_binding_sha256": "c" * 64,
        "complete_runtime_binding_observed_pre_and_post": True,
    }


def _context() -> dict:
    return {
        "expected_commit": "1" * 40,
        "source_bindings": [
            {
                "relative_path": relative,
                "byte_count": index + 1,
                "sha256": "%064x" % (index + 1),
            }
            for index, relative in enumerate(SINGLE._SOURCE_FILES)
        ],
        "runtime_profile": _runtime_profile(),
        "runtime": {
            "_julia_locator": "/synthetic/julia",
            "_scientific_environment": {
                "JULIA_DEPOT_PATH": "/synthetic/depot",
            },
        },
    }


class _FakeRuntime:
    def __init__(self) -> None:
        self.calls: list[str] = []
        self.canonicalize_count = 0
        self.replay_validate_count = 0

    def run_julia(self, command, stdout_path, stderr_path, _environment):
        replay = str(SINGLE.REPLAY_ADAPTER) in [str(item) for item in command]
        kind = "replay" if replay else "primary"
        self.calls.append(kind)
        stdout_path.write_bytes(
            CI.canonical_bytes({"kind": kind, "level": 5}) + b"\n")
        stderr_path.write_bytes(b"")
        return _telemetry()

    def canonicalize(self, document, level):
        self.canonicalize_count += 1
        assert level == 5
        assert document == {"kind": "primary", "level": 5}
        return document

    def validate_replay(self, document, level):
        self.replay_validate_count += 1
        assert level == 5
        assert document == {"kind": "replay", "level": 5}
        return document


def _run_fake(
        output: Path, *, stage_hook=lambda _stage: None,
        finish_context=lambda _context: None,
        fake: _FakeRuntime | None = None) -> tuple[dict, _FakeRuntime]:
    fake = _FakeRuntime() if fake is None else fake
    result = SINGLE._execute_prepared(
        context=_context(), output=output,
        run_julia=fake.run_julia,
        canonicalize_primary=fake.canonicalize,
        validate_replay=fake.validate_replay,
        finish_context=finish_context,
        stage_hook=stage_hook)
    return result, fake


def _static_contract() -> None:
    source = Path(SINGLE.__file__).read_text(encoding="utf-8")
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
    assert "SymmetryA1FusionPathVerifierCandidate" not in source
    assert "fusion_path_verifier_candidate" not in source
    assert "class Capability" not in source
    assert "resume_real" not in source
    assert callable(SINGLE.reopen_construction_artifact)
    assert SINGLE.LEVEL == 5
    assert SINGLE.EXPECTED_COUNTS == {
        "fusion_nonzero_row_count": 56,
        "all_nonunit_F_key_count": 633,
        "all_nonunit_R_key_count": 45,
    }
    assert len(SINGLE._SOURCE_FILES) == 21
    assert SINGLE._SOURCE_FILES[:2] == (
        "prototype/symmetry_a1_level5_construction_freeze.py",
        "prototype/schemas/"
        "symmetry_a1_level5_construction_freeze_v1_candidate.schema.json",
    )
    assert SINGLE._SOURCE_FILES.count(
        "prototype/jl/symmetry_a1_s1_generate.jl") == 1
    assert SINGLE._SOURCE_FILES.count(
        "prototype/jl/symmetry_a1_levels_5_13_family_replay.jl") == 1
    assert "prototype/jl/src/Verify.jl" in SINGLE._SOURCE_FILES
    assert "requirements.txt" in SINGLE._SOURCE_FILES
    assert len(SINGLE._STAGES) == 11
    assert SINGLE._STAGES[-1] == "COMPLETE_PUBLISH"
    SINGLE._schema_validator()
    SINGLE._require_callpoints()


def _default_unrun() -> None:
    with redirect_stderr(io.StringIO()):
        try:
            SINGLE.main([
                "--expected-commit", "0" * 40,
                "--output-dir", "/does/not/run",
            ])
        except SystemExit as exc:
            assert exc.code == 2
        else:
            raise AssertionError("singleton construction ran without opt-in")


def _public_guard_faults() -> None:
    local_pairs = (
        (SINGLE, "_execute_real_core", "_PRODUCTION_EXECUTE_REAL_CORE"),
        (SINGLE, "_receipt_document", "_PRODUCTION_RECEIPT_DOCUMENT"),
        (SINGLE, "_validate_durable_closure",
         "_PRODUCTION_VALIDATE_DURABLE_CLOSURE"),
        (SINGLE, "_reject", "_PRODUCTION_REJECT"),
    )
    family_pairs = tuple(
        (SINGLE.FAMILY, direct_name, alias_name)
        for direct_name, alias_name in SINGLE._FAMILY_ALIAS_PAIRS)
    direct_only = (
        (SINGLE.os, "open", None),
        (SINGLE.argparse, "ArgumentParser",
         "_PRODUCTION_ARGPARSE_ARGUMENT_PARSER"),
    )
    for owner, direct_name, alias_name in (
            *local_pairs, *family_pairs, *direct_only):
        direct = getattr(owner, direct_name)
        alias = getattr(SINGLE, alias_name) if alias_name else None
        modes = (
            ((True, False), (False, True), (True, True))
            if alias_name else ((True, False),)
        )
        for replace_direct, replace_alias in modes:
            entered: list[bool] = []

            def forged(*_arguments, **_keywords):
                entered.append(True)
                raise AssertionError("forged callpoint entered")

            try:
                if replace_direct:
                    setattr(owner, direct_name, forged)
                if replace_alias:
                    setattr(SINGLE, alias_name, forged)
                try:
                    SINGLE.execute_real(
                        repo="", expected_commit="", output_dir="")
                except (SINGLE.A1Level5ConstructionFreezeRejected,
                        SINGLE.FAMILY.A1Levels5Through13ResumeRejected,
                        SINGLE.BASE.A1Levels5Through13FamilyRealRejected):
                    pass
                else:
                    raise AssertionError("forged public callpoint was accepted")
                assert entered == []
            finally:
                setattr(owner, direct_name, direct)
                if alias_name:
                    setattr(SINGLE, alias_name, alias)

    assert SINGLE._execute_prepared.__kwdefaults__ is None
    assert SINGLE.execute_real.__defaults__ is None
    assert SINGLE.execute_real.__kwdefaults__ is None
    function = SINGLE._execute_real_core
    kwdefaults = function.__kwdefaults__
    assert kwdefaults == {"environment": None}
    try:
        function.__kwdefaults__ = {"environment": {"FORGED": "1"}}
        try:
            SINGLE.execute_real(repo="", expected_commit="", output_dir="")
        except SINGLE.A1Level5ConstructionFreezeRejected:
            pass
        else:
            raise AssertionError("mutated core kwdefaults were accepted")
    finally:
        function.__kwdefaults__ = kwdefaults

    route_cases = (
        ("execute_real", "_PRODUCTION_EXECUTE_REAL",
         lambda route: route(repo="", expected_commit="", output_dir="")),
        ("reopen_construction_artifact",
         "_PRODUCTION_REOPEN_CONSTRUCTION_ARTIFACT",
         lambda route: route("")),
        ("_require_callpoints", "_PRODUCTION_REQUIRE_CALLPOINTS",
         lambda route: route()),
        ("main", "_PRODUCTION_MAIN", lambda route: route([])),
    )
    for direct_name, alias_name, invoke in route_cases:
        direct = getattr(SINGLE, direct_name)
        alias = getattr(SINGLE, alias_name)
        assert direct is alias
        for names in (
                (direct_name,), (alias_name,), (direct_name, alias_name)):
            entered: list[bool] = []

            def forged(*_arguments, **_keywords):
                entered.append(True)
                raise AssertionError("forged public route entered")

            try:
                for name in names:
                    setattr(SINGLE, name, forged)
                try:
                    invoke(direct)
                except SINGLE.A1Level5ConstructionFreezeRejected:
                    pass
                else:
                    raise AssertionError("public route remint was accepted")
                assert entered == []
            finally:
                setattr(SINGLE, direct_name, direct)
                setattr(SINGLE, alias_name, alias)

    public_guard = SINGLE._PUBLIC_GUARD
    public_guard_alias = SINGLE._PRODUCTION_PUBLIC_GUARD
    for names in (
            ("_PUBLIC_GUARD",), ("_PRODUCTION_PUBLIC_GUARD",),
            ("_PUBLIC_GUARD", "_PRODUCTION_PUBLIC_GUARD")):
        entered: list[bool] = []

        def forged_guard():
            entered.append(True)

        try:
            for name in names:
                setattr(SINGLE, name, forged_guard)
            try:
                SINGLE._PRODUCTION_EXECUTE_REAL(
                    repo="", expected_commit="", output_dir="")
            except SINGLE.A1Level5ConstructionFreezeRejected:
                pass
            else:
                raise AssertionError("public guard remint was accepted")
            assert entered == []
        finally:
            SINGLE._PUBLIC_GUARD = public_guard
            SINGLE._PRODUCTION_PUBLIC_GUARD = public_guard_alias

    direct = SINGLE.LEVEL
    alias = SINGLE._PRODUCTION_LEVEL
    for names in (
            ("LEVEL",), ("_PRODUCTION_LEVEL",),
            ("LEVEL", "_PRODUCTION_LEVEL")):
        try:
            for name in names:
                setattr(SINGLE, name, 6)
            try:
                SINGLE.execute_real(
                    repo="", expected_commit="", output_dir="")
            except SINGLE.A1Level5ConstructionFreezeRejected:
                pass
            else:
                raise AssertionError("level protocol mutation was accepted")
        finally:
            SINGLE.LEVEL = direct
            SINGLE._PRODUCTION_LEVEL = alias


def _successful_atomic_lifecycle() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        output = (Path(temporary) / "out").resolve()
        publications: list[Path] = []
        durability: list[tuple[str, Path]] = []
        original_atomic = SINGLE._PRODUCTION_ATOMIC_JSON
        original_sync_file = SINGLE._PRODUCTION_SYNC_REGULAR_FILE
        original_sync_directory = SINGLE._PRODUCTION_FSYNC_DIRECTORY
        finish_count = 0

        def observed_atomic(path, document):
            original_atomic(path, document)
            publications.append(path)
            durability.append(("atomic", path))

        def observed_sync_file(path):
            original_sync_file(path)
            durability.append(("file", path))

        def observed_sync_directory(path):
            original_sync_directory(path)
            durability.append(("directory", path))

        def observed_finish(_context):
            nonlocal finish_count
            finish_count += 1
            assert (output / SINGLE.REPLAY_FILE).exists()
            assert not (output / SINGLE.RECEIPT_FILE).exists()

        SINGLE._PRODUCTION_ATOMIC_JSON = observed_atomic
        SINGLE._PRODUCTION_SYNC_REGULAR_FILE = observed_sync_file
        SINGLE._PRODUCTION_FSYNC_DIRECTORY = observed_sync_directory
        try:
            result, fake = _run_fake(
                output, finish_context=observed_finish)
        finally:
            SINGLE._PRODUCTION_ATOMIC_JSON = original_atomic
            SINGLE._PRODUCTION_SYNC_REGULAR_FILE = original_sync_file
            SINGLE._PRODUCTION_FSYNC_DIRECTORY = original_sync_directory

        assert fake.calls == ["primary", "replay"]
        assert finish_count == 1
        assert fake.canonicalize_count == 4
        assert fake.replay_validate_count == 4
        assert publications[-1] == output / SINGLE.COMPLETE_FILE
        assert not (output / SINGLE.FAILURE_FILE).exists()
        assert {path.name for path in output.iterdir()} == {
            SINGLE.PRIMARY_RAW_FILE,
            SINGLE.PRIMARY_FILE,
            SINGLE.PRIMARY_STDERR_FILE,
            SINGLE.REPLAY_FILE,
            SINGLE.REPLAY_STDERR_FILE,
            SINGLE.RECEIPT_FILE,
            SINGLE.RESULT_FILE,
            SINGLE.ATTEMPT_FILE,
            SINGLE.COMPLETE_FILE,
        }
        receipt_position = durability.index(
            ("atomic", output / SINGLE.RECEIPT_FILE))
        for name in SINGLE._ARTIFACT_FILES:
            assert durability.index(("file", output / name)) < receipt_position
        assert any(
            kind == "directory" and path == output
            for kind, path in durability[:receipt_position])
        assert publications.index(output / SINGLE.RECEIPT_FILE) < (
            publications.index(output / SINGLE.RESULT_FILE))
        assert publications.index(output / SINGLE.RESULT_FILE) < (
            publications.index(output / SINGLE.COMPLETE_FILE))

        receipt = SINGLE._PRODUCTION_LOAD_JSON(
            output / SINGLE.RECEIPT_FILE, canonical=True)
        complete = SINGLE._PRODUCTION_LOAD_JSON(
            output / SINGLE.COMPLETE_FILE, canonical=True)
        SINGLE._validate_schema(receipt)
        SINGLE._validate_schema(result)
        SINGLE._validate_schema(complete)
        assert receipt["body"]["path_candidate_invoked"] is False
        assert receipt["body"]["path_differential_qualified"] is False
        assert result["body"]["construction_artifact_role"] == {
            "singleton_level5_construction_prerequisite": True,
            "path_differential_input_candidate": True,
            "path_candidate_invoked": False,
            "path_differential_qualified": False,
            "family_parameter_coverage_claimed": False,
        }
        assert all(
            value is False
            for value in result["body"]["authority_boundaries"].values())
        assert complete["body"]["root_complete_published_last"] is True


def _durable_tamper_rejection() -> None:
    mutators = {
        "raw": lambda output: (
            output / SINGLE.PRIMARY_RAW_FILE).write_bytes(
                (output / SINGLE.PRIMARY_RAW_FILE).read_bytes() + b" "),
        "receipt": lambda output: (
            output / SINGLE.RECEIPT_FILE).write_bytes(b"{}\n"),
        "result": lambda output: (
            output / SINGLE.RESULT_FILE).write_bytes(b"{}\n"),
    }
    for label, mutate in mutators.items():
        with tempfile.TemporaryDirectory() as temporary:
            output = (Path(temporary) / "out").resolve()

            def tamper(stage):
                if stage == "COMPLETE_PUBLISH":
                    mutate(output)

            try:
                _run_fake(output, stage_hook=tamper)
            except (AssertionError,
                    SINGLE.A1Level5ConstructionFreezeRejected,
                    SINGLE.FAMILY.A1Levels5Through13ResumeRejected):
                pass
            else:
                raise AssertionError(label + " durable tamper was accepted")
            assert not (output / SINGLE.COMPLETE_FILE).exists()

    with tempfile.TemporaryDirectory() as temporary:
        output = (Path(temporary) / "out").resolve()
        original_atomic = SINGLE._PRODUCTION_ATOMIC_JSON

        def corrupt_complete(path, document):
            original_atomic(path, document)
            if path == output / SINGLE.COMPLETE_FILE:
                changed = deepcopy(document)
                changed["body"]["path_differential_qualified"] = True
                original_atomic(path, changed)

        SINGLE._PRODUCTION_ATOMIC_JSON = corrupt_complete
        try:
            try:
                _run_fake(output)
            except SINGLE.A1Level5ConstructionFreezeRejected:
                pass
            else:
                raise AssertionError("post-publish COMPLETE tamper was accepted")
        finally:
            SINGLE._PRODUCTION_ATOMIC_JSON = original_atomic


def _failure_prefixes() -> None:
    durable_order = (
        SINGLE.ATTEMPT_FILE,
        SINGLE.PRIMARY_RAW_FILE,
        SINGLE.PRIMARY_FILE,
        SINGLE.REPLAY_FILE,
        SINGLE.RECEIPT_FILE,
        SINGLE.RESULT_FILE,
        SINGLE.COMPLETE_FILE,
    )
    stage_maximum = {
        "OUTPUT_CREATE": -1,
        "ATTEMPT_OUTPUT_CREATED": -1,
        "PRIMARY_LAUNCH": 0,
        "PRIMARY_RAW_PUBLISH": 0,
        "PRIMARY_CANONICAL_PUBLISH": 1,
        "REPLAY_LAUNCH": 2,
        "REPLAY_PUBLISH": 2,
        "FINISH_CONTEXT": 3,
        "RECEIPT_PUBLISH": 3,
        "RESULT_PUBLISH": 4,
        "COMPLETE_PUBLISH": 5,
    }
    for target in SINGLE._STAGES:
        with tempfile.TemporaryDirectory() as temporary:
            output = (Path(temporary) / "out").resolve()

            def stop(stage):
                if stage == target:
                    raise RuntimeError("synthetic stage failure")

            try:
                _run_fake(output, stage_hook=stop)
            except RuntimeError as exc:
                assert str(exc) == "synthetic stage failure"
            else:
                raise AssertionError("failure stage was not reached")
            assert not (output / SINGLE.COMPLETE_FILE).exists()
            if not output.exists():
                assert target == "OUTPUT_CREATE"
                continue
            failure = SINGLE._PRODUCTION_LOAD_JSON(
                output / SINGLE.FAILURE_FILE, canonical=True)
            SINGLE._validate_schema(failure)
            assert failure["stage"] == target
            assert failure["final_complete_published"] is False
            maximum = stage_maximum[target]
            for index, name in enumerate(durable_order):
                if index > maximum:
                    assert not (output / name).exists(), (target, name)


def _schema_adversaries() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        result, _ = _run_fake((Path(temporary) / "out").resolve())
    validator = SINGLE._schema_validator()
    validator.validate(result)
    mutations = []
    authority = deepcopy(result)
    authority["body"]["authority_boundaries"][
        "local_validity_authority"] = True
    mutations.append(authority)
    qualified = deepcopy(result)
    qualified["body"]["construction_artifact_role"][
        "path_differential_qualified"] = True
    mutations.append(qualified)
    invoked = deepcopy(result)
    invoked["body"]["construction_artifact_role"][
        "path_candidate_invoked"] = True
    mutations.append(invoked)
    level = deepcopy(result)
    level["body"]["level"] = 6
    mutations.append(level)
    count = deepcopy(result)
    count["body"]["execution"][
        "primary_full_materialization_count"] = 2
    mutations.append(count)
    source_order = deepcopy(result)
    source_order["body"]["execution_binding"]["source_files"][0:2] = (
        reversed(source_order["body"]["execution_binding"]
                 ["source_files"][0:2]))
    mutations.append(source_order)
    extra = deepcopy(result)
    extra["released"] = True
    mutations.append(extra)
    for document in mutations:
        try:
            validator.validate(document)
        except jsonschema.ValidationError:
            pass
        else:
            raise AssertionError("schema accepted a forged construction result")


def _privacy_boundary() -> None:
    files = (
        Path(SINGLE.__file__),
        SINGLE.SCHEMA_PATH,
        Path(__file__),
    )
    combined = "\n".join(path.read_text(encoding="utf-8") for path in files)
    local_path_pattern = "/" + r"Users/|/" + r"home/|[A-Za-z]:\\"
    forbidden_endpoint_suffix = "autotqft" + ".local"
    assert not __import__("re").search(local_path_pattern, combined)
    assert forbidden_endpoint_suffix not in combined.lower()
    assert "https://example.invalid/autotqft/" in combined


def main() -> int:
    _static_contract()
    _default_unrun()
    _public_guard_faults()
    _successful_atomic_lifecycle()
    _durable_tamper_rejection()
    _failure_prefixes()
    _schema_adversaries()
    _privacy_boundary()
    print(
        "symmetry_a1_level5_construction_freeze_test=PASS "
        "level=5 singleton=true resume=false primary=1 replay=1 "
        "family_aliases=29 route_self_bindings=4 failure_prefixes=11 "
        "durable_tampers=4 complete_last=true capability=false "
        "path_differential_qualified=false authority=false")
    return 0


if __name__ == "__main__":
    main()
