#!/usr/bin/env python3
"""Cheap structural/adversarial controls for the unrun real scope freeze."""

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
import solver_verifier_three_database_reference_scope_test as SCOPE_TEST
import three_database_reference_scope_real_integration as REAL


def _must_fail(action, text=None):
    try:
        action()
    except (REAL.ThreeDatabaseReferenceScopeRealIntegrationRejected,
            RuntimeError, TypeError, ValueError) as exc:
        if text is not None:
            assert text in str(exc)
        return
    raise AssertionError("off-contract real reference-scope run was accepted")


def _fake_universe(source_id, source_registry):
    replay = source_registry["sources"][source_id]["source_universe_replay"]
    item_count = REAL.EXPECTED_SOURCE_ITEM_COUNTS[source_id]
    record_count = REAL.EXPECTED_SOURCE_RECORD_COUNTS[source_id]
    return {
        "schema": REAL.SOURCE.UNIVERSE_SCHEMA,
        "universe_id": replay["universe_id"],
        "body": {
            "authority": REAL.SOURCE.UNIVERSE_AUTHORITY,
            "source_id": source_id,
            "universe_role": "external_source",
            "universe_definition_id": replay["universe_definition_id"],
            "enumeration": {
                "entire_pinned_snapshot": True,
                "source_item_accounting_complete": True,
                "source_local_record_identity_preserved": True,
                "deduplicated_before_accounting": False,
                "source_item_count": item_count,
                "source_record_count": record_count,
            },
            "source_items": [None] * item_count,
            "records": [
                {"record_id": "%s:synthetic:%04d" % (source_id, ordinal)}
                for ordinal in range(record_count)],
        },
    }


class _Frozen:
    def __init__(self, document):
        self.document = copy.deepcopy(document)
        self.raw_bytes = CI.canonical_bytes(document)


def _synthetic_scope():
    projection = SCOPE_TEST._projection()
    document = REAL.SCOPE._nonproduction_document_from_projection(
        projection,
        _token=REAL.SCOPE._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN)
    return projection["selection"], document


def _lifecycle_control(source_registry, selection, scope_document):
    events = []
    scratch_roots = []

    def aw(_source, artifact_root, registry):
        events.append("anyonwiki_generate")
        assert registry is source_registry and os.path.isdir(artifact_root)
        scratch_roots.append(artifact_root)
        return _fake_universe("anyonwiki", source_registry)

    def ghy(_source, artifact_root, registry):
        events.append("ghy_generate")
        assert registry is source_registry and os.path.isdir(artifact_root)
        scratch_roots.append(artifact_root)
        return _fake_universe("gannon_hoehn", source_registry)

    def kac(_capture, _derived, artifact_root, registry):
        events.append("kac_generate")
        assert registry is source_registry and os.path.isdir(artifact_root)
        scratch_roots.append(artifact_root)
        return _fake_universe("kac", source_registry)

    def select(universes, *, source_registry, artifact_roots):
        events.append("initial_union_select")
        assert [row["body"]["source_id"] for row in universes] == list(
            REAL.UNION.MEMBERSHIP_SOURCES)
        assert source_registry is registry
        assert all(os.path.isdir(root) for root in artifact_roots.values())
        return copy.deepcopy(selection)

    def freeze(
            supplied_selection, universes, *, source_registry,
            artifact_roots, anyonwiki_root, output_path, repo):
        events.append("scope_freeze")
        assert supplied_selection == selection
        assert len(universes) == 3 and source_registry is registry
        assert anyonwiki_root == "/synthetic/anyonwiki"
        assert repo == os.path.realpath(REAL.IMPORTED_REPO)
        assert all(os.path.isdir(root) for root in artifact_roots.values())
        Path(output_path).write_bytes(CI.canonical_bytes(scope_document))
        return _Frozen(scope_document)

    def reopen(path, *, repo):
        events.append("post_scratch_scope_reopen")
        assert repo == os.path.realpath(REAL.IMPORTED_REPO)
        assert os.path.isfile(path)
        assert scratch_roots and not any(
            os.path.lexists(root) for root in scratch_roots)
        return _Frozen(scope_document)

    registry = source_registry
    binding = {
        "repo": os.path.realpath(REAL.IMPORTED_REPO),
        "anyonwiki_root": "/synthetic/anyonwiki",
        "ghy_capture_root": "/synthetic/ghy",
        "kac_source_capture": "/synthetic/kac-capture",
        "kac_validation_derived": "/synthetic/kac-derived",
    }
    with tempfile.TemporaryDirectory(
            prefix="autotqft-real-scope-lifecycle-control-") as parent:
        output_root = os.path.join(parent, "output")
        os.mkdir(output_root)
        document, telemetry, calls = REAL._pipeline_core(
            binding, output_root, source_registry,
            (aw, ghy, kac, select, freeze, reopen))
        assert document == scope_document
        assert os.path.isfile(os.path.join(output_root, REAL.SCOPE.SCOPE_FILE))
    assert events == [
        "anyonwiki_generate", "ghy_generate", "kac_generate",
        "initial_union_select", "scope_freeze",
        "post_scratch_scope_reopen",
    ]
    assert calls == {key: 1 for key in calls}
    assert [row["stage"] for row in telemetry] == events
    assert all(row["call_count"] == 1 and
               row["telemetry_verdict_authority"] is False
               for row in telemetry)


def _public_preoutput_reject(
        *, binding, output_dir, tmpdir, fake_bin, expected_text):
    commit = "b" * 40
    fake_git = os.path.join(fake_bin, "git")
    Path(fake_git).write_text(
        "#!/bin/sh\n"
        "case \"$1\" in\n"
        "  status)\n"
        "    echo '# branch.oid %s'\n"
        "    echo '# branch.head (detached)'\n"
        "    ;;\n"
        "  rev-parse) echo '%s' ;;\n"
        "  *) exit 2 ;;\n"
        "esac\n" % (commit, commit),
        encoding="utf-8")
    os.chmod(fake_git, 0o700)
    previous_environment = dict(os.environ)
    previous_profile = sys.getprofile()
    generator_entered = []

    def observe(frame, event, _argument):
        if event == "call" and frame.f_code is REAL.ANYONWIKI.generate.__code__:
            generator_entered.append(True)
        return observe

    environment = dict(binding["environment"])
    environment["PATH"] = fake_bin + os.pathsep + environment.get("PATH", "")
    environment["TMPDIR"] = tmpdir
    try:
        os.environ.clear()
        os.environ.update(environment)
        sys.setprofile(observe)
        _must_fail(lambda: REAL.main([
            "--repo", str(REAL.IMPORTED_REPO),
            "--anyonwiki-root", binding["anyonwiki_root"],
            "--ghy-capture-root", binding["ghy_capture_root"],
            "--kac-source-capture", binding["kac_source_capture"],
            "--kac-validation-derived", binding["kac_validation_derived"],
            "--output-dir", output_dir,
            "--run-real-freeze",
        ]), expected_text)
    finally:
        sys.setprofile(previous_profile)
        os.environ.clear()
        os.environ.update(previous_environment)
    assert generator_entered == []
    assert not os.path.lexists(output_dir)


def main():
    source = inspect.getsource(REAL)
    tree = ast.parse(source)
    imported = {
        node.names[0].name
        for node in ast.walk(tree) if isinstance(node, ast.Import)
    }
    assert not imported.intersection({
        "source_universe_anyonwiki_independent",
        "source_universe_ghy_independent",
        "source_universe_kac_independent",
        "external_record_native_claim_composition",
        "solver_verifier_rank2_three_database_action_executor",
        "causal_discovery_bounded_rank2_pilot",
        "solver_verifier_causal_survivor_identity",
    })
    pipeline_source = inspect.getsource(REAL._pipeline_core)
    assert pipeline_source.count("_PRODUCTION_OBSERVE(") == 6
    assert "INDEPENDENT" not in pipeline_source
    assert "C4" not in pipeline_source and "C5" not in pipeline_source
    assert "SP2" not in pipeline_source and "comparison" not in pipeline_source
    assert REAL._PRODUCTION_OPERATIONS == (
        REAL.ANYONWIKI.generate,
        REAL.GHY.generate,
        REAL.KAC.generate,
        REAL.UNION.select_external_record_union,
        REAL.SCOPE.freeze_reference_scope,
        REAL.SCOPE.reopen_reference_scope,
    )
    REAL._require_production_callpoints()

    completed = subprocess.run(
        [sys.executable, "-B", os.path.abspath(REAL.__file__), "--help"],
        cwd=REAL.IMPORTED_REPO, check=False, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True)
    assert completed.returncode == 0
    assert "--run-real-freeze" in completed.stdout
    for name in (
            "--anyonwiki-root", "--ghy-capture-root",
            "--kac-source-capture", "--kac-validation-derived",
            "--output-dir"):
        assert name in completed.stdout

    binding_entered = []
    original_binding_alias = REAL._PRODUCTION_REQUIRE_BINDING

    def forbidden_binding(**_keywords):
        binding_entered.append(True)
        raise AssertionError("default CLI entered real preflight")

    REAL._PRODUCTION_REQUIRE_BINDING = forbidden_binding
    try:
        with redirect_stderr(io.StringIO()):
            try:
                REAL.main([
                    "--repo", str(REAL.IMPORTED_REPO),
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
        REAL._PRODUCTION_REQUIRE_BINDING = original_binding_alias
    assert binding_entered == []
    REAL._require_production_callpoints()

    with tempfile.TemporaryDirectory(
            prefix="autotqft-real-scope-binding-control-") as temporary:
        anyonwiki = os.path.join(temporary, "anyonwiki")
        ghy = os.path.join(temporary, "ghy")
        os.mkdir(anyonwiki)
        os.mkdir(ghy)
        capture = os.path.join(temporary, "capture.json")
        derived = os.path.join(temporary, "derived.json")
        Path(capture).write_text("{}\n", encoding="utf-8")
        Path(derived).write_text("{}\n", encoding="utf-8")
        environment = dict(os.environ)
        environment.update({
            REAL.RUNTIME_ENVIRONMENT_KEY: sys.executable,
            REAL.SOURCE_ENVIRONMENT_KEYS[0]: anyonwiki,
            REAL.SOURCE_ENVIRONMENT_KEYS[1]: ghy,
            REAL.SOURCE_ENVIRONMENT_KEYS[2]: capture,
            REAL.SOURCE_ENVIRONMENT_KEYS[3]: derived,
        })
        binding = REAL._require_execution_binding(
            repo=str(REAL.IMPORTED_REPO), anyonwiki_root=anyonwiki,
            ghy_capture_root=ghy, kac_source_capture=capture,
            kac_validation_derived=derived, environment=environment)
        assert binding["repo"] == os.path.realpath(REAL.IMPORTED_REPO)
        assert binding["anyonwiki_root"] == os.path.realpath(anyonwiki)
        assert binding["ghy_capture_root"] == os.path.realpath(ghy)
        assert binding["kac_source_capture"] == os.path.realpath(capture)
        assert binding["kac_validation_derived"] == os.path.realpath(derived)
        assert len(binding["runtime_fingerprint_sha256"]) == 64

        changed = dict(environment)
        changed[REAL.SOURCE_ENVIRONMENT_KEYS[0]] = ghy
        _must_fail(lambda: REAL._require_execution_binding(
            repo=str(REAL.IMPORTED_REPO), anyonwiki_root=anyonwiki,
            ghy_capture_root=ghy, kac_source_capture=capture,
            kac_validation_derived=derived, environment=changed), "input")
        changed = dict(environment)
        changed[REAL.RUNTIME_ENVIRONMENT_KEY] = capture
        _must_fail(lambda: REAL._require_execution_binding(
            repo=str(REAL.IMPORTED_REPO), anyonwiki_root=anyonwiki,
            ghy_capture_root=ghy, kac_source_capture=capture,
            kac_validation_derived=derived, environment=changed), "runtime")
        _must_fail(lambda: REAL._require_execution_binding(
            repo=temporary, anyonwiki_root=anyonwiki,
            ghy_capture_root=ghy, kac_source_capture=capture,
            kac_validation_derived=derived, environment=environment),
            "repository roots")

        with tempfile.TemporaryDirectory(
                prefix="autotqft-real-scope-output-control-") as output_parent:
            safe_environment = dict(environment)
            safe_environment["TMPDIR"] = output_parent
            fresh = os.path.join(output_parent, "fresh-output")
            assert REAL._fresh_output_root(
                fresh, binding, safe_environment) == os.path.realpath(fresh)
            _must_fail(lambda: REAL._fresh_output_root(
                fresh, binding, safe_environment), "fresh")

            inside_source = os.path.join(
                anyonwiki, "real-scope-integration-must-not-create")
            assert not os.path.lexists(inside_source)
            _must_fail(lambda: REAL._fresh_output_root(
                inside_source, binding, safe_environment), "overlaps")
            assert not os.path.lexists(inside_source)

            inside_repo = os.path.join(
                os.path.realpath(REAL.IMPORTED_REPO), ".autotqft",
                "real-scope-integration-must-not-create")
            assert not os.path.lexists(inside_repo)
            _must_fail(lambda: REAL._fresh_output_root(
                inside_repo, binding, safe_environment), "overlaps")
            assert not os.path.lexists(inside_repo)

            unsafe_tmp_environment = dict(environment)
            unsafe_tmp_environment["TMPDIR"] = anyonwiki
            unsafe_tmp_output = os.path.join(
                output_parent, "unsafe-tmp-output")
            _must_fail(lambda: REAL._fresh_output_root(
                unsafe_tmp_output, binding, unsafe_tmp_environment),
                "overlaps")
            assert not os.path.lexists(unsafe_tmp_output)

            fake_bin = os.path.join(output_parent, "fake-bin")
            os.mkdir(fake_bin)
            public_binding = dict(binding)
            public_binding["environment"] = environment
            _public_preoutput_reject(
                binding=public_binding, output_dir=inside_source,
                tmpdir=output_parent, fake_bin=fake_bin,
                expected_text="overlaps")
            _public_preoutput_reject(
                binding=public_binding, output_dir=os.path.join(
                    output_parent, "public-unsafe-tmp-output"),
                tmpdir=anyonwiki, fake_bin=fake_bin,
                expected_text="overlaps")

    source_registry = REAL._load_source_registry()
    selection, scope_document = _synthetic_scope()
    for source_id in REAL.UNION.MEMBERSHIP_SOURCES:
        universe = _fake_universe(source_id, source_registry)
        REAL._strict_universe(universe, source_id, source_registry)
        duplicate = copy.deepcopy(universe)
        duplicate["body"]["records"][-1]["record_id"] = duplicate[
            "body"]["records"][0]["record_id"]
        _must_fail(lambda: REAL._strict_universe(
            duplicate, source_id, source_registry))
    REAL._strict_selection(selection)
    forged_selection = copy.deepcopy(selection)
    first_boundary = next(iter(forged_selection["body"]["claim_boundaries"]))
    forged_selection["body"]["claim_boundaries"][first_boundary] = True
    _must_fail(lambda: REAL._strict_selection(forged_selection))
    REAL._strict_scope(scope_document)
    forged_scope = copy.deepcopy(scope_document)
    forged_scope["body"]["summary"]["reference_role_counts"][
        "CATEGORY_REFERENCE_OCCURRENCE"] -= 1
    _must_fail(lambda: REAL._strict_scope(forged_scope))
    _lifecycle_control(source_registry, selection, scope_document)

    public_faults = (
        (REAL.ANYONWIKI, "generate"),
        (REAL.GHY, "generate"),
        (REAL.KAC, "generate"),
        (REAL.UNION, "select_external_record_union"),
        (REAL.SCOPE, "freeze_reference_scope"),
        (REAL.SCOPE, "reopen_reference_scope"),
        (REAL.SCOPE, "_require_production_callpoints"),
        (REAL.SCOPE, "validate_reference_scope"),
        (REAL.SOURCE, "source_snapshot_from_registry"),
        (REAL.SOURCE, "seal_exact_reference_invariants"),
        (REAL.SOURCE, "seal_source_universe"),
        (REAL.SOURCE, "validate_source_universe"),
        (REAL.ANYONWIKI.ANYONWIKI, "iter_corpus"),
        (REAL.ANYONWIKI.SOURCE_MANIFEST, "portable_tree_identity"),
        (REAL.ANYONWIKI.CANDIDATE, "_load_json_bytes"),
        (REAL.GHY.CAPTURE, "validate_capture"),
        (REAL.KAC.KAC_REFERENCE, "_validate_source_capture"),
        (REAL.KAC.KAC_REFERENCE, "_validate_validation_derived"),
        (REAL.UNION, "validate_selection_envelope"),
    )
    with tempfile.TemporaryDirectory(
            prefix="autotqft-real-scope-callpoint-control-") as fault_parent:
        for ordinal, (owner, name) in enumerate(public_faults):
            entered = []
            output = os.path.join(fault_parent, "must-not-create-%02d" % ordinal)

            def injected(*_arguments, **_keywords):
                entered.append(True)
                raise AssertionError("injected real callpoint entered")

            original = getattr(owner, name)
            setattr(owner, name, injected)
            try:
                _must_fail(lambda: REAL.main([
                    "--repo", str(REAL.IMPORTED_REPO),
                    "--anyonwiki-root", "/not/read/anyonwiki",
                    "--ghy-capture-root", "/not/read/ghy",
                    "--kac-source-capture", "/not/read/capture",
                    "--kac-validation-derived", "/not/read/derived",
                    "--output-dir", output,
                    "--run-real-freeze",
                ]), "callpoint binding")
                assert entered == [] and not os.path.lexists(output)
            finally:
                setattr(owner, name, original)
            REAL._require_production_callpoints()

    commit = "a" * 40
    git_calls = []
    original_git = REAL._git

    def clean_git(arguments, repo):
        git_calls.append((tuple(arguments), repo))
        if arguments[0] == "status":
            return "# branch.oid %s\n# branch.head (detached)" % commit
        if arguments[:2] == ["rev-parse", "HEAD"]:
            return commit
        raise AssertionError("unexpected Git query")

    REAL._git = clean_git
    try:
        assert REAL._require_clean_exact_commit(
            str(REAL.IMPORTED_REPO)) == commit
        assert REAL._require_same_clean_commit(
            str(REAL.IMPORTED_REPO), commit) == commit
    finally:
        REAL._git = original_git
    assert [row[0][0] for row in git_calls] == [
        "status", "rev-parse", "status", "rev-parse"]

    print(
        "three_database_reference_scope_real_integration "
        "structural/CLI/once-only/post-scratch/adversarial controls: PASS "
        "real_freeze=not_run")


if __name__ == "__main__":
    main()
