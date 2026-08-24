#!/usr/bin/env python3
"""Cheap/adversarial tests for the default-unrun A1 levels-5-13 harness."""

from __future__ import annotations

import ast
from contextlib import redirect_stderr
import copy
import io
from pathlib import Path
import tempfile

import canonical_identity as CI
import symmetry_a1_levels_5_13_family_real_integration as REAL


def _replay_document(level: int) -> dict:
    return {
        "schema": "symmetry-a1-levels-5-13-member-independent-replay@v1",
        "level": level,
        "categorical_rank": level + 1,
        **REAL.EXPECTED_COUNTS[level],
        "primary_full_table_compared": True,
        "independent_formula_reconstruction_passed": True,
        "general_closed_object_verifier_invocation_count": 1,
        "pentagon_passed": True,
        "both_hexagons_passed": True,
        "modular_class": "MTC_pseudounitary",
        "release_identity_consumed": False,
        "family_member_identity_constructed": False,
        "serialized_result_scientific_authority": False,
        "serialized_result_release_authority": False,
        "serialized_result_product_authority": False,
    }


def _source_bindings() -> list[dict]:
    return [
        {
            "relative_path": relative,
            "byte_count": index + 1,
            "sha256": "%064x" % (index + 1),
        }
        for index, relative in enumerate(REAL._SOURCE_FILES)
    ]


def _runtime() -> dict:
    return {
        "python": {
            "configured_locator_sha256": "1" * 64,
            "resolved_locator_sha256": "2" * 64,
            "executable_sha256": "3" * 64,
            "version": [3, 12, 13],
            "implementation": "cpython",
            "optimize": 0,
        },
        "julia": {
            "configured_locator_sha256": "4" * 64,
            "resolved_locator_sha256": "5" * 64,
            "executable_sha256": "6" * 64,
            "project_relative_path": "prototype/jl",
            "depot_locator_sha256": "7" * 64,
            "scientific_environment_sha256": "8" * 64,
        },
        "_julia_locator": "/synthetic/julia",
        "_scientific_environment": {
            "JULIA_DEPOT_PATH": "/synthetic/depot",
        },
    }


def _effective_runtime() -> dict:
    packages = {
        name: {"manifest": version, "runtime": version}
        for name, version in (
            ("Nemo", "0.52.4"), ("Hecke", "0.39.14"),
            ("JSON", "1.4.0"))
    }
    body = {
        "version": "1.12.5",
        "kernel": "Darwin",
        "architecture": "aarch64",
        "thread_count": 1,
        "configured_executable_selected": True,
        "pinned_project_selected": True,
        "single_configured_depot_selected": True,
        "executable_locator_sha256": "9" * 64,
        "depot_locator_sha256": "7" * 64,
        "manifest_sha256": "a" * 64,
        "package_versions": packages,
    }
    return {
        **body,
        "effective_fingerprint_sha256": REAL._sha256(
            CI.canonical_bytes(body)),
    }


def _static_contract() -> None:
    python_source = Path(REAL.__file__).read_text(encoding="utf-8")
    tree = ast.parse(python_source)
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
    assert REAL.LEVELS == tuple(range(5, 14))
    assert REAL.AGGREGATE_COUNTS == {
        "fusion_nonzero_row_count": 2310,
        "all_nonunit_F_key_count": 172017,
        "all_nonunit_R_key_count": 2139,
    }
    adapter = REAL.REPLAY_ADAPTER.read_text(encoding="utf-8")
    assert 'include(joinpath(@__DIR__, "symmetry_a1_s1_replay.jl"))' in adapter
    assert adapter.count("Verify.verify_closed_scalar_object(") == 1
    assert adapter.count("progress = verifier_progress_callback(") == 1
    assert "replay_artifact(" not in adapter
    assert '"FULL_CATEGORY_REPLAYED"' not in adapter
    assert "FAMILY_LEVELS = Set(5:13)" in adapter
    for level, counts in REAL.EXPECTED_COUNTS.items():
        assert ("%d => %d" % (
            level, counts["fusion_nonzero_row_count"])) in adapter
        assert ("%d => %d" % (
            level, counts["all_nonunit_F_key_count"])) in adapter
        assert ("%d => %d" % (
            level, counts["all_nonunit_R_key_count"])) in adapter
    assert "fusion_actual == expected.fusion" in adapter
    assert "f_actual == expected.f_values" in adapter
    assert "r_actual == expected.r_values" in adapter
    assert "family_member_identity_constructed" in adapter
    assert 'frozenset(spec["F"]) != expected_f' in python_source
    assert 'frozenset(spec["R"]) != expected_r' in python_source
    assert "for level in _PRODUCTION_LEVELS:" in python_source
    assert "PRIMARY_RAW_FILE" in python_source
    assert "timeout=" not in python_source


def _default_unrun() -> None:
    with redirect_stderr(io.StringIO()):
        try:
            REAL.main([
                "--expected-commit", "0" * 40,
                "--output-dir", "/does/not/run",
                "run",
            ])
        except SystemExit as exc:
            assert exc.code == 2
        else:
            raise AssertionError("family harness ran without explicit opt-in")


def _callpoint_one_faults() -> None:
    pairs = (
        ("_sha256", "_PRODUCTION_SHA256"),
        ("_file_digest", "_PRODUCTION_FILE_DIGEST"),
        ("_fsync_directory", "_PRODUCTION_FSYNC_DIRECTORY"),
        ("_require_contained_directory",
         "_PRODUCTION_REQUIRE_CONTAINED_DIRECTORY"),
        ("_require_contained_regular_file",
         "_PRODUCTION_REQUIRE_CONTAINED_REGULAR_FILE"),
        ("_copy_exact", "_PRODUCTION_COPY_EXACT"),
        ("_write_new", "_PRODUCTION_WRITE_NEW"),
        ("_atomic_json", "_PRODUCTION_ATOMIC_JSON"),
        ("_publish_existing_file", "_PRODUCTION_PUBLISH_EXISTING_FILE"),
        ("_load_json", "_PRODUCTION_LOAD_JSON"),
        ("_git", "_PRODUCTION_GIT"),
        ("_file_binding", "_PRODUCTION_FILE_BINDING"),
        ("_require_clean_detached_commit", "_PRODUCTION_REQUIRE_COMMIT"),
        ("_path_identity", "_PRODUCTION_PATH_IDENTITY"),
        ("_runtime_binding", "_PRODUCTION_RUNTIME_BINDING"),
        ("_public_runtime", "_PRODUCTION_PUBLIC_RUNTIME"),
        ("_manifest_package_version", "_PRODUCTION_MANIFEST_PACKAGE_VERSION"),
        ("_observe_live_julia", "_PRODUCTION_OBSERVE_LIVE_JULIA"),
        ("_require_same_runtime", "_PRODUCTION_REQUIRE_SAME_RUNTIME"),
        ("_require_fresh_external_output", "_PRODUCTION_REQUIRE_FRESH_OUTPUT"),
        ("_require_existing_external_output", "_PRODUCTION_REQUIRE_EXISTING_OUTPUT"),
        ("_require_output_disjoint", "_PRODUCTION_REQUIRE_OUTPUT_DISJOINT"),
        ("_run_julia", "_PRODUCTION_RUN_JULIA"),
        ("_expected_key_universes", "_PRODUCTION_EXPECTED_KEY_UNIVERSES"),
        ("_validate_primary", "_PRODUCTION_VALIDATE_PRIMARY"),
        ("_canonicalize_primary", "_PRODUCTION_CANONICALIZE_PRIMARY"),
        ("_validate_replay", "_PRODUCTION_VALIDATE_REPLAY"),
        ("_schema_validator", "_PRODUCTION_SCHEMA_VALIDATOR"),
        ("_validate_result_core", "_PRODUCTION_VALIDATE_RESULT_CORE"),
        ("_attempt_document", "_PRODUCTION_ATTEMPT_DOCUMENT"),
        ("_validate_attempt", "_PRODUCTION_VALIDATE_ATTEMPT"),
        ("_publish_attempt", "_PRODUCTION_PUBLISH_ATTEMPT"),
        ("_failure", "_PRODUCTION_FAILURE"),
        ("_result_body", "_PRODUCTION_RESULT_BODY"),
        ("_replay_command", "_PRODUCTION_REPLAY_COMMAND"),
        ("_execute_real_core", "_PRODUCTION_EXECUTE_REAL_CORE"),
        ("_reopen_full_core", "_PRODUCTION_REOPEN_FULL_CORE"),
        ("_argument_parser", "_PRODUCTION_ARGUMENT_PARSER"),
        ("A0.load_manifest", "_PRODUCTION_A0_LOAD"),
        ("A0._fusion_outputs", "_PRODUCTION_A0_FUSION_OUTPUTS"),
        ("A1.validate_primary_output", "_PRODUCTION_A1_VALIDATE_PRIMARY"),
        ("CI.canonical_bytes", "_PRODUCTION_CI_CANONICAL_BYTES"),
        ("CI.canonical_json", "_PRODUCTION_CI_CANONICAL_JSON"),
        ("CI.loads_exact_json", "_PRODUCTION_CI_LOADS_EXACT_JSON"),
        ("jsonschema.Draft202012Validator", "_PRODUCTION_JSONSCHEMA_VALIDATOR"),
        ("hashlib.sha256", "_PRODUCTION_HASHLIB_SHA256"),
        ("subprocess.run", "_PRODUCTION_SUBPROCESS_RUN"),
        ("os.getpid", "_PRODUCTION_GETPID"),
        ("tomllib.loads", "_PRODUCTION_TOML_LOADS"),
        ("copy.copy", "_PRODUCTION_COPY_COPY"),
        ("copy.deepcopy", "_PRODUCTION_COPY_DEEPCOPY"),
        ("pickle.dumps", "_PRODUCTION_PICKLE_DUMPS"),
        ("os.fork", "_PRODUCTION_FORK"),
        ("os.waitpid", "_PRODUCTION_WAITPID"),
        ("os._exit", "_PRODUCTION_PROCESS_EXIT"),
        ("os.WIFEXITED", "_PRODUCTION_WIFEXITED"),
        ("os.WEXITSTATUS", "_PRODUCTION_WEXITSTATUS"),
    )

    def owner_and_name(qualified: str):
        if "." not in qualified:
            return REAL, qualified
        owner_name, name = qualified.split(".", 1)
        return getattr(REAL, owner_name), name

    for direct_qualified, alias_name in pairs:
        owner, direct_name = owner_and_name(direct_qualified)
        direct = getattr(owner, direct_name)
        alias = getattr(REAL, alias_name)
        for replace_direct, replace_alias in (
                (True, False), (False, True), (True, True)):
            entered = []

            def forged(*_args, **_kwargs):
                entered.append(True)
                raise AssertionError("forged family callpoint entered")

            try:
                if replace_direct:
                    setattr(owner, direct_name, forged)
                if replace_alias:
                    setattr(REAL, alias_name, forged)
                try:
                    REAL.validate_result({})
                except REAL.A1Levels5Through13FamilyRealRejected:
                    pass
                else:
                    raise AssertionError(
                        direct_qualified + "/" + alias_name +
                        " replacement was accepted")
                assert entered == []
            finally:
                setattr(owner, direct_name, direct)
                setattr(REAL, alias_name, alias)

    guard = REAL._PUBLIC_GUARD
    production_guard = REAL._PRODUCTION_PUBLIC_GUARD
    entered = []

    def forged_guard(*_args, **_kwargs):
        entered.append(True)

    try:
        REAL._PUBLIC_GUARD = forged_guard
        REAL._PRODUCTION_PUBLIC_GUARD = forged_guard
        try:
            REAL.validate_result({})
        except REAL.A1Levels5Through13FamilyRealRejected:
            pass
        else:
            raise AssertionError("dual forged family guard was accepted")
        assert entered == []
    finally:
        REAL._PUBLIC_GUARD = guard
        REAL._PRODUCTION_PUBLIC_GUARD = production_guard

    for direct_name, alias_name in (
            ("REPO", "_PRODUCTION_REPOSITORY"),
            ("SCHEMA_PATH", "_PRODUCTION_SCHEMA_PATH"),
            ("PRIMARY_SCRIPT", "_PRODUCTION_PRIMARY_SCRIPT"),
            ("REPLAY_ADAPTER", "_PRODUCTION_REPLAY_ADAPTER"),
            ("PROJECT", "_PRODUCTION_PROJECT")):
        direct = getattr(REAL, direct_name)
        alias = getattr(REAL, alias_name)
        forged = REAL.REPO / "forged"
        for names in ((direct_name,), (alias_name,), (direct_name, alias_name)):
            try:
                for name in names:
                    setattr(REAL, name, forged)
                try:
                    REAL.validate_result({})
                except REAL.A1Levels5Through13FamilyRealRejected:
                    pass
                else:
                    raise AssertionError("forged frozen path was accepted")
            finally:
                setattr(REAL, direct_name, direct)
                setattr(REAL, alias_name, alias)

    constant_pairs = (
        ("LEVELS", "_PRODUCTION_LEVELS", (5,)),
        ("EXPECTED_COUNTS", "_PRODUCTION_EXPECTED_COUNTS", {5: {}}),
        ("AGGREGATE_COUNTS", "_PRODUCTION_AGGREGATE_COUNTS", {}),
        ("MEMBERS_DIR", "_PRODUCTION_MEMBERS_DIR", "forged"),
        ("RESULT_SCHEMA", "_PRODUCTION_RESULT_SCHEMA", "forged"),
        ("FAILURE_SCHEMA", "_PRODUCTION_FAILURE_SCHEMA", "forged"),
        ("REPLAY_SCHEMA", "_PRODUCTION_REPLAY_SCHEMA", "forged"),
        ("ATTEMPT_SCHEMA", "_PRODUCTION_ATTEMPT_SCHEMA", "forged"),
        ("CAPABILITY_SCHEMA", "_PRODUCTION_CAPABILITY_SCHEMA", "forged"),
        ("CAPABILITY_CONTROLS_SCHEMA",
         "_PRODUCTION_CAPABILITY_CONTROLS_SCHEMA", "forged"),
        ("RUN_MODE", "_PRODUCTION_RUN_MODE", "forged"),
        ("REOPEN_MODE", "_PRODUCTION_REOPEN_MODE", "forged"),
        ("PRIMARY_FILE", "_PRODUCTION_PRIMARY_FILE", "forged"),
        ("PRIMARY_RAW_FILE", "_PRODUCTION_PRIMARY_RAW_FILE", "forged"),
        ("PRIMARY_STDERR_FILE", "_PRODUCTION_PRIMARY_STDERR_FILE", "forged"),
        ("REPLAY_FILE", "_PRODUCTION_REPLAY_FILE", "forged"),
        ("REPLAY_STDERR_FILE", "_PRODUCTION_REPLAY_STDERR_FILE", "forged"),
        ("RESULT_FILE", "_PRODUCTION_RESULT_FILE", "forged"),
        ("ATTEMPT_FILE", "_PRODUCTION_ATTEMPT_FILE", "forged"),
        ("FAILURE_FILE", "_PRODUCTION_FAILURE_FILE", "forged"),
        ("_SOURCE_FILES", "_PRODUCTION_SOURCE_FILES", ("forged",)),
        ("_FORBIDDEN_SOURCE_ENVIRONMENT",
         "_PRODUCTION_FORBIDDEN_SOURCE_ENVIRONMENT", frozenset({"forged"})),
        ("_FALSE_AUTHORITIES", "_PRODUCTION_FALSE_AUTHORITIES", ("forged",)),
        ("_HEX40", "_PRODUCTION_HEX40", REAL.re.compile(r"^forged$")),
    )
    for direct_name, alias_name, forged in constant_pairs:
        direct = getattr(REAL, direct_name)
        alias = getattr(REAL, alias_name)
        for names in ((direct_name,), (alias_name,), (direct_name, alias_name)):
            try:
                for name in names:
                    setattr(REAL, name, forged)
                try:
                    REAL.validate_result({})
                except REAL.A1Levels5Through13FamilyRealRejected:
                    pass
                else:
                    raise AssertionError("forged frozen constant was accepted")
            finally:
                setattr(REAL, direct_name, direct)
                setattr(REAL, alias_name, alias)

    direct_core = REAL._execute_real_core
    alias_core = REAL._PRODUCTION_EXECUTE_REAL_CORE
    entered = []

    def forged_core(**_kwargs):
        entered.append(True)
        return {}

    try:
        REAL._execute_real_core = forged_core
        REAL._PRODUCTION_EXECUTE_REAL_CORE = forged_core
        try:
            REAL.execute_real(
                repo="", expected_commit="", output_dir="", environment={})
        except REAL.A1Levels5Through13FamilyRealRejected:
            pass
        else:
            raise AssertionError("patched private core minted a capability")
        assert entered == []
    finally:
        REAL._execute_real_core = direct_core
        REAL._PRODUCTION_EXECUTE_REAL_CORE = alias_core


def _with_fake_real_calls(action):
    names = (
        "_PRODUCTION_REQUIRE_COMMIT",
        "_PRODUCTION_RUNTIME_BINDING",
        "_PRODUCTION_REQUIRE_SAME_RUNTIME",
        "_PRODUCTION_OBSERVE_LIVE_JULIA",
        "_PRODUCTION_RUN_JULIA",
        "_PRODUCTION_VALIDATE_PRIMARY",
        "_PRODUCTION_CANONICALIZE_PRIMARY",
        "_PRODUCTION_FSYNC_DIRECTORY",
    )
    saved = {name: getattr(REAL, name) for name in names}
    calls = {
        "commit": 0, "runtime": 0, "primary": 0, "replay": 0,
        "primary_levels": [], "replay_levels": [], "fsync": [],
    }

    def require_commit(_repo, _commit):
        calls["commit"] += 1
        return REAL.REPO.resolve(), _source_bindings()

    def runtime_binding(_environment, _repo):
        return _runtime()

    def same_runtime(_runtime_value, _environment, _repo):
        return None

    def observe_runtime(_runtime_value, _repo):
        calls["runtime"] += 1
        return _effective_runtime()

    def run_julia(command, stdout, stderr, _environment):
        Path(stderr).write_bytes(b"")
        if str(REAL.PRIMARY_SCRIPT) in command:
            level = int(command[-1])
            calls["primary"] += 1
            calls["primary_levels"].append(level)
            document = {"synthetic_complete_primary": level}
        else:
            assert str(REAL.REPLAY_ADAPTER) in command
            level = int(command[-2])
            calls["replay"] += 1
            calls["replay_levels"].append(level)
            document = _replay_document(level)
        Path(stdout).write_bytes(CI.canonical_bytes(document) + b"\n")
        return {
            "wall_nanoseconds": 1,
            "user_cpu_microseconds": 2,
            "system_cpu_microseconds": 3,
            "max_rss_native_units_after": 4,
        }

    def validate_primary(document, level):
        assert document == {"synthetic_complete_primary": level}
        return document

    def fsync_directory(path):
        calls["fsync"].append(Path(path).resolve())

    REAL._PRODUCTION_REQUIRE_COMMIT = require_commit
    REAL._PRODUCTION_RUNTIME_BINDING = runtime_binding
    REAL._PRODUCTION_REQUIRE_SAME_RUNTIME = same_runtime
    REAL._PRODUCTION_OBSERVE_LIVE_JULIA = observe_runtime
    REAL._PRODUCTION_RUN_JULIA = run_julia
    REAL._PRODUCTION_VALIDATE_PRIMARY = validate_primary
    REAL._PRODUCTION_CANONICALIZE_PRIMARY = validate_primary
    REAL._PRODUCTION_FSYNC_DIRECTORY = fsync_directory
    try:
        return action(calls)
    finally:
        for name, value in saved.items():
            setattr(REAL, name, value)


def _run_and_reopen_exact_counts() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        parent = Path(temporary).resolve()
        primary_output = parent / "primary"
        reopen_output = parent / "reopen"
        retained_result = []

        def exercise(calls):
            run_result = REAL._execute_real_core(
                repo=REAL.REPO, expected_commit="a" * 40,
                output_dir=primary_output, environment={})
            assert calls["commit"] == 2
            assert calls["runtime"] == 2
            assert calls["primary"] == 9
            assert calls["replay"] == 9
            assert calls["primary_levels"] == list(REAL.LEVELS)
            assert calls["replay_levels"] == list(REAL.LEVELS)
            assert calls["fsync"] == [
                primary_output.parent,
                primary_output,
                *([primary_output / REAL.MEMBERS_DIR] * len(REAL.LEVELS)),
            ]
            assert run_result["execution"][
                "primary_full_materialization_count"] == 9
            assert run_result["execution"][
                "independent_full_formula_reconstruction_count"] == 9
            assert run_result["execution"][
                "general_closed_object_verifier_invocation_count"] == 9
            assert all(
                value is False
                for value in run_result["authority_boundaries"].values())
            assert [row["level"] for row in run_result["members"]] == (
                list(REAL.LEVELS))
            for level in REAL.LEVELS:
                member = primary_output / REAL.MEMBERS_DIR / (
                    "level-%04d" % level)
                assert (member / REAL.PRIMARY_RAW_FILE).is_file()
                assert (member / REAL.PRIMARY_FILE).is_file()
                assert (member / REAL.REPLAY_FILE).is_file()
            assert type(run_result) is dict

            calls.update(
                commit=0, runtime=0, primary=0, replay=0,
                primary_levels=[], replay_levels=[], fsync=[])
            reopen_result = REAL._reopen_full_core(
                repo=REAL.REPO, expected_commit="a" * 40,
                prior_output_dir=primary_output,
                output_dir=reopen_output, environment={})
            assert calls["commit"] == 2
            assert calls["runtime"] == 2
            assert calls["primary"] == 0
            assert calls["replay"] == 9
            assert calls["primary_levels"] == []
            assert calls["replay_levels"] == list(REAL.LEVELS)
            assert calls["fsync"] == [
                reopen_output.parent,
                reopen_output,
                *([reopen_output / REAL.MEMBERS_DIR] * len(REAL.LEVELS)),
            ]
            assert reopen_result["mode"] == "DURABLE_FULL_REOPEN"
            assert reopen_result["execution"][
                "primary_full_materialization_count"] == 0
            assert reopen_result["prior_result_sha256"] == REAL._sha256(
                (primary_output / REAL.RESULT_FILE).read_bytes())
            for level in REAL.LEVELS:
                member = reopen_output / REAL.MEMBERS_DIR / (
                    "level-%04d" % level)
                assert (member / REAL.REPLAY_FILE).is_file()
                assert not (member / REAL.PRIMARY_FILE).exists()
            assert not (primary_output / REAL.FAILURE_FILE).exists()
            assert not (reopen_output / REAL.FAILURE_FILE).exists()
            retained_result.append(run_result)

            retained = {
                "attempt": (primary_output / REAL.ATTEMPT_FILE).read_bytes(),
                "result": (primary_output / REAL.RESULT_FILE).read_bytes(),
            }
            member = primary_output / REAL.MEMBERS_DIR / "level-0009"
            for filename in (
                    REAL.PRIMARY_RAW_FILE, REAL.PRIMARY_FILE,
                    REAL.REPLAY_FILE):
                retained[filename] = (member / filename).read_bytes()

            def durable_reject(label, mutate, restore):
                candidate = parent / ("reject-" + label)
                mutate()
                try:
                    try:
                        REAL._reopen_full_core(
                            repo=REAL.REPO, expected_commit="a" * 40,
                            prior_output_dir=primary_output,
                            output_dir=candidate, environment={})
                    except REAL.A1Levels5Through13FamilyRealRejected:
                        pass
                    else:
                        raise AssertionError("durable reopen accepted " + label)
                finally:
                    restore()
                assert not candidate.exists()

            attempt = REAL._load_json(
                primary_output / REAL.ATTEMPT_FILE, canonical=True)
            wrong_attempt = copy.deepcopy(attempt)
            wrong_attempt["stage"] = "ALL_MEMBERS_INDEPENDENTLY_REPLAYED"
            wrong_attempt["final_result_published"] = False
            wrong_attempt["failure_or_resource_stop_disposition"] = (
                "INCOMPLETE_OPERATIONAL")
            durable_reject(
                "attempt",
                lambda: REAL._atomic_json(
                    primary_output / REAL.ATTEMPT_FILE, wrong_attempt),
                lambda: (primary_output / REAL.ATTEMPT_FILE).write_bytes(
                    retained["attempt"]))
            for label, filename in (
                    ("raw-primary", REAL.PRIMARY_RAW_FILE),
                    ("canonical-primary", REAL.PRIMARY_FILE),
                    ("prior-replay", REAL.REPLAY_FILE)):
                durable_reject(
                    label,
                    lambda filename=filename: (member / filename).write_bytes(
                        b"tampered\n"),
                    lambda filename=filename: (member / filename).write_bytes(
                        retained[filename]))
            wrong_result = copy.deepcopy(run_result)
            wrong_result["members"][4]["artifacts"][
                "independent_replay_byte_count"] += 1
            durable_reject(
                "member-result-reference",
                lambda: REAL._atomic_json(
                    primary_output / REAL.RESULT_FILE, wrong_result),
                lambda: (primary_output / REAL.RESULT_FILE).write_bytes(
                    retained["result"]))

            member_parked = parent / "parked-level-0009"
            member_external = parent / "external-level-0009"

            def externalize_member_directory():
                member.rename(member_parked)
                member_external.mkdir()
                for component in member_parked.iterdir():
                    (member_external / component.name).write_bytes(
                        component.read_bytes())
                member.symlink_to(member_external, target_is_directory=True)

            def restore_member_directory():
                member.unlink()
                member_parked.rename(member)

            durable_reject(
                "member-directory-symlink",
                externalize_member_directory,
                restore_member_directory)

        _with_fake_real_calls(exercise)
        result = retained_result[0]
        controls = REAL._capability_adversarial_controls(result)
        assert controls["rejected_control_count"] == 8
        assert controls["capability_escaped"] is False
        assert controls["fork_rejected"] is True
        assert controls["full_causal_result_rechecked"] is True
        try:
            REAL.execute_real(
                repo="", expected_commit="", output_dir="", environment={},
                _adversarial_token=object(), _adversarial_result=result)
        except REAL.A1Levels5Through13FamilyRealRejected:
            pass
        else:
            raise AssertionError("forged adversarial route minted a capability")
        assert not hasattr(REAL, "_CAPABILITY_SEAL")
        assert not hasattr(REAL, "_ValidatedLevel14Capability")
        assert not hasattr(REAL, "_ValidatedLevels5Through13Capability")
        assert not hasattr(REAL, "_mint_capability")
        assert not hasattr(REAL, "_bind_public_routes")


def _failure_is_retained_without_result() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        output = Path(temporary).resolve() / "failed"

        def exercise(_calls):
            original = REAL._PRODUCTION_RUN_JULIA

            def fail(_command, stdout, stderr, _environment):
                Path(stdout).write_bytes(b"partial")
                Path(stderr).write_bytes(b"diagnostic")
                raise REAL.A1Levels5Through13FamilyRealRejected("forced stop")

            REAL._PRODUCTION_RUN_JULIA = fail
            try:
                try:
                    REAL._execute_real_core(
                        repo=REAL.REPO, expected_commit="a" * 40,
                        output_dir=output, environment={})
                except REAL.A1Levels5Through13FamilyRealRejected:
                    pass
                else:
                    raise AssertionError("forced stop became a success")
            finally:
                REAL._PRODUCTION_RUN_JULIA = original

        _with_fake_real_calls(exercise)
        incomplete = (
            output / REAL.MEMBERS_DIR / "level-0005" /
            ("." + REAL.PRIMARY_RAW_FILE + ".incomplete"))
        assert incomplete.read_bytes() == b"partial"
        failure = REAL._load_json(output / REAL.FAILURE_FILE, canonical=True)
        assert failure["disposition"] == "INCOMPLETE_OPERATIONAL"
        assert failure["partial_files_retained"] is True
        assert failure["final_result_published"] is False
        assert failure["scientific_authority"] is False
        assert not (output / REAL.RESULT_FILE).exists()

    with tempfile.TemporaryDirectory() as temporary:
        output = Path(temporary).resolve()
        try:
            REAL._publish_attempt(
                output, mode="PRIMARY_AND_INDEPENDENT_REPLAY",
                commit="a" * 40, stage="COMPLETE",
                final_result_published=True)
        except REAL.A1Levels5Through13FamilyRealRejected:
            pass
        else:
            raise AssertionError("completion flag ignored absent result")
        (output / REAL.RESULT_FILE).write_bytes(b"result\n")
        REAL._failure(
            output, mode="PRIMARY_AND_INDEPENDENT_REPLAY",
            stage="POST_RESULT_FAILURE", error=RuntimeError("forced"))
        failure = REAL._load_json(output / REAL.FAILURE_FILE, canonical=True)
        assert failure["final_result_published"] is True


def _result_mutations_reject() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        telemetry = {}
        for level in REAL.LEVELS:
            member = root / REAL.MEMBERS_DIR / ("level-%04d" % level)
            member.mkdir(parents=True)
            (member / REAL.PRIMARY_RAW_FILE).write_bytes(
                ("raw-%d\n" % level).encode("ascii"))
            (member / REAL.PRIMARY_FILE).write_bytes(
                ("primary-%d\n" % level).encode("ascii"))
            (member / REAL.REPLAY_FILE).write_bytes(
                CI.canonical_bytes(_replay_document(level)) + b"\n")
            telemetry[level] = {
                "primary": {
                    "wall_nanoseconds": 1, "user_cpu_microseconds": 2,
                    "system_cpu_microseconds": 3,
                    "max_rss_native_units_after": 4,
                },
                "independent_replay": {
                    "wall_nanoseconds": 5, "user_cpu_microseconds": 6,
                    "system_cpu_microseconds": 7,
                    "max_rss_native_units_after": 8,
                },
            }
        runtime = _runtime()
        runtime["_effective_julia"] = _effective_runtime()
        document = REAL._result_body(
            mode="PRIMARY_AND_INDEPENDENT_REPLAY", commit="a" * 40,
            source_bindings=_source_bindings(), runtime=runtime,
            primary_root=root, replay_root=root, telemetry=telemetry,
            prior_result_sha256=None)
        REAL.validate_result(document)
        mutations = []
        wrong = copy.deepcopy(document)
        wrong["family_aggregate"]["all_nonunit_F_key_count"] -= 1
        mutations.append(wrong)
        wrong = copy.deepcopy(document)
        wrong["members"][3]["all_nonunit_R_key_count"] -= 1
        mutations.append(wrong)
        wrong = copy.deepcopy(document)
        wrong["members"][0]["level"] = 6
        mutations.append(wrong)
        wrong = copy.deepcopy(document)
        wrong["execution"]["primary_full_materialization_count"] = 8
        mutations.append(wrong)
        wrong = copy.deepcopy(document)
        wrong["execution"]["independent_full_formula_reconstruction_count"] = 8
        mutations.append(wrong)
        wrong = copy.deepcopy(document)
        wrong["execution"]["release_identity_consumed"] = True
        mutations.append(wrong)
        wrong = copy.deepcopy(document)
        wrong["execution"]["family_member_identity_constructed"] = True
        mutations.append(wrong)
        wrong = copy.deepcopy(document)
        wrong["execution"]["serialized_result_can_mint_capability"] = True
        mutations.append(wrong)
        wrong = copy.deepcopy(document)
        wrong["authority_boundaries"]["local_validity_authority"] = True
        mutations.append(wrong)
        wrong = copy.deepcopy(document)
        del wrong["members"][-1]
        mutations.append(wrong)
        for wrong in mutations:
            try:
                REAL.validate_result(wrong)
            except REAL.A1Levels5Through13FamilyRealRejected:
                pass
            else:
                raise AssertionError("mutated family result was accepted")


def _complete_key_sets_ignore_raw_dict_order() -> None:
    level = 13
    expected_n, expected_f, expected_r = REAL._expected_key_universes(level)
    counts = REAL.EXPECTED_COUNTS[level]
    document = {
        "coverage": {
            "fusion_nonzero_row_count": counts["fusion_nonzero_row_count"],
            "required_all_nonunit_F_key_count": counts["all_nonunit_F_key_count"],
            "emitted_all_nonunit_F_key_count": counts["all_nonunit_F_key_count"],
            "required_all_nonunit_R_key_count": counts["all_nonunit_R_key_count"],
            "emitted_all_nonunit_R_key_count": counts["all_nonunit_R_key_count"],
        },
        "spec": {
            "N": [list(row) for row in reversed(sorted(expected_n))],
            "F": {key: None for key in reversed(sorted(expected_f))},
            "R": {key: None for key in reversed(sorted(expected_r))},
        },
    }
    original = REAL._PRODUCTION_A1_VALIDATE_PRIMARY
    REAL._PRODUCTION_A1_VALIDATE_PRIMARY = lambda value, expected_level: value
    try:
        REAL._validate_primary(document, level)
        ordered = copy.deepcopy(document)
        ordered["spec"]["N"] = sorted(ordered["spec"]["N"])
        ordered["spec"]["F"] = {
            key: None for key in sorted(ordered["spec"]["F"])}
        ordered["spec"]["R"] = {
            key: None for key in sorted(ordered["spec"]["R"])}
        normalized_shuffled = REAL._canonicalize_primary(
            copy.deepcopy(document), level)
        normalized_ordered = REAL._canonicalize_primary(ordered, level)
        assert CI.canonical_bytes(normalized_shuffled) == (
            CI.canonical_bytes(normalized_ordered))
        missing_f = copy.deepcopy(document)
        missing_f["spec"]["F"].pop(next(iter(missing_f["spec"]["F"])))
        wrong_f = copy.deepcopy(document)
        wrong_f["spec"]["F"].pop(next(iter(wrong_f["spec"]["F"])))
        wrong_f["spec"]["F"]["forged|F|key"] = None
        missing_r = copy.deepcopy(document)
        missing_r["spec"]["R"].pop(next(iter(missing_r["spec"]["R"])))
        duplicate_n = copy.deepcopy(document)
        duplicate_n["spec"]["N"][0] = duplicate_n["spec"]["N"][1]
        for wrong in (missing_f, wrong_f, missing_r, duplicate_n):
            try:
                REAL._validate_primary(wrong, level)
            except REAL.A1Levels5Through13FamilyRealRejected:
                pass
            else:
                raise AssertionError("incomplete/wrong key universe was accepted")
    finally:
        REAL._PRODUCTION_A1_VALIDATE_PRIMARY = original

    with tempfile.TemporaryDirectory() as temporary:
        duplicate = Path(temporary) / "duplicate.json"
        duplicate.write_text('{"x":1,"x":2}\n', encoding="utf-8")
        try:
            REAL._load_json(duplicate, canonical=False)
        except REAL.A1Levels5Through13FamilyRealRejected:
            pass
        else:
            raise AssertionError("duplicate raw JSON key was accepted")


def main() -> None:
    _static_contract()
    _default_unrun()
    _callpoint_one_faults()
    _run_and_reopen_exact_counts()
    _failure_is_retained_without_result()
    _result_mutations_reject()
    _complete_key_sets_ignore_raw_dict_order()
    print(
        "symmetry_a1_levels_5_13_family_real_integration_test=PASS "
        "real_julia=not_run members=9 primary_count=9 replay_count=9 "
        "durable_reopen_primary_count=0 durable_reopen_replay_count=9 "
        "runtime_pre_post_observation_count=2 raw_plus_canonical_primary=true "
        "N=2310 F=172017 R=2139 source_blind=true caps=false "
        "synthetic_release_identity=false serialized_authority=false "
        "capability=process_local")


if __name__ == "__main__":
    main()
