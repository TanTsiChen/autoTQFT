#!/usr/bin/env python3
"""Cheap fake-runtime tests for the A1 levels5--13 resume successor."""

from __future__ import annotations

import ast
from contextlib import redirect_stderr
import io
from pathlib import Path
import tempfile

import canonical_identity as CI
import symmetry_a1_levels_5_13_family_same_campaign_resume as RESUME


def _runtime() -> dict:
    packages = {
        name: {"manifest": version, "runtime": version}
        for name, version in (
            ("Nemo", "0.52.4"), ("Hecke", "0.39.14"),
            ("JSON", "1.4.0"))
    }
    effective = {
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
    effective["effective_fingerprint_sha256"] = RESUME._sha256(
        CI.canonical_bytes(effective))
    dependency_rows = {
        distribution: {
            "distribution_name": distribution,
            "module_name": module,
            "version": version,
            "distribution_root_locator_sha256": "b" * 64,
            "module_origin_locator_sha256": "c" * 64,
            "module_origin_relative_path": module + ".py",
            "module_origin_byte_count": 1,
            "module_origin_sha256": "d" * 64,
            "module_origin_covered_by_content_tree": True,
            "content_file_count": 1,
            "content_byte_count": 1,
            "content_tree_sha256": "d" * 64,
        }
        for distribution, module, version in RESUME._PYTHON_DISTRIBUTIONS
    }
    dependency_body = {
        "executable_locator_sha256": "e" * 64,
        "import_search_path_sha256": "f" * 64,
        "distributions": dependency_rows,
    }
    python_dependencies = {
        **dependency_body,
        "effective_fingerprint_sha256": RESUME._sha256(
            CI.canonical_bytes(dependency_body)),
    }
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
        "_effective_julia": effective,
        "_python_dependencies": python_dependencies,
        "_julia_locator": "/synthetic/julia",
        "_scientific_environment": {
            "JULIA_DEPOT_PATH": "/synthetic/depot",
        },
    }


def _campaign(runtime: dict | None = None) -> dict:
    runtime = _runtime() if runtime is None else runtime
    source_bindings = [
        {
            "relative_path": relative,
            "byte_count": index + 1,
            "sha256": "%064x" % (index + 1),
        }
        for index, relative in enumerate(RESUME._SOURCE_FILES)
    ]
    public_runtime = RESUME._public_runtime(runtime)
    return RESUME._campaign_document(
        commit="1" * 40, source_bindings=source_bindings,
        public_runtime=public_runtime)


def _context(campaign: dict | None = None, runtime: dict | None = None) -> dict:
    runtime = _runtime() if runtime is None else runtime
    return {
        "campaign": _campaign(runtime) if campaign is None else campaign,
        "runtime": runtime,
    }


def _telemetry() -> dict:
    return {
        "wall_nanoseconds": 1,
        "user_cpu_microseconds": 2,
        "system_cpu_microseconds": 3,
        "max_rss_native_units_after": 4,
    }


class _FakeProduction:
    def __init__(self):
        self.calls: list[tuple[str, int]] = []
        self.canonicalize_count = 0
        self.primary_validate_count = 0
        self.replay_validate_count = 0
        self._originals = {}

    def __enter__(self):
        names = (
            "_PRODUCTION_RUN_JULIA",
            "_PRODUCTION_CANONICALIZE_PRIMARY",
            "_PRODUCTION_VALIDATE_PRIMARY",
            "_PRODUCTION_VALIDATE_REPLAY",
        )
        self._originals = {name: getattr(RESUME, name) for name in names}
        RESUME._PRODUCTION_RUN_JULIA = self.run_julia
        RESUME._PRODUCTION_CANONICALIZE_PRIMARY = self.canonicalize
        RESUME._PRODUCTION_VALIDATE_PRIMARY = self.validate_primary
        RESUME._PRODUCTION_VALIDATE_REPLAY = self.validate_replay
        return self

    def __exit__(self, *_exc):
        for name, value in self._originals.items():
            setattr(RESUME, name, value)

    def run_julia(self, command, stdout_path, stderr_path, _environment):
        level = next(
            int(argument) for argument in reversed(command)
            if str(argument).isdigit())
        replay = str(RESUME.REPLAY_ADAPTER) in [str(value) for value in command]
        stage = "replay" if replay else "primary"
        self.calls.append((stage, level))
        # This intentionally differs from the canonical key ordering.
        stdout_path.write_bytes(
            ('{"level":%d,"kind":"%s"}\n' % (level, stage)).encode("utf-8"))
        stderr_path.write_bytes(b"")
        return _telemetry()

    def canonicalize(self, document, level):
        self.canonicalize_count += 1
        assert document["level"] == level
        return document

    def validate_primary(self, document, level):
        self.primary_validate_count += 1
        assert document == {"kind": "primary", "level": level}
        return document

    def validate_replay(self, document, level):
        self.replay_validate_count += 1
        assert document == {"kind": "replay", "level": level}
        return document


def _interrupted_prefix(root: Path, fake: _FakeProduction) -> Path:
    prior = (root / "prior").resolve()

    def stop_before_level_8(**arguments):
        if arguments["level"] == 8:
            raise RuntimeError("synthetic interruption")
        return RESUME._run_member(**arguments)

    try:
        RESUME._run_prepared(
            context=_context(), output=prior,
            member_runner=stop_before_level_8,
            finish_check=lambda _context: None)
    except RuntimeError as exc:
        assert str(exc) == "synthetic interruption"
    else:
        raise AssertionError("synthetic interruption did not stop the run")
    assert not (prior / RESUME.ROOT_COMPLETE_FILE).exists()
    assert {
        path.name for path in (prior / RESUME.MEMBERS_DIR).iterdir()
    } == {"level-0005", "level-0006", "level-0007"}
    for level in (5, 6, 7):
        assert (prior / RESUME.MEMBERS_DIR / ("level-%04d" % level) /
                RESUME.MEMBER_COMPLETE_FILE).is_file()
    return prior


def _static_contract() -> None:
    source = Path(RESUME.__file__).read_text(encoding="utf-8")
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
    assert "level14" not in source.lower()
    assert "qualification" not in source.lower()
    assert "class Capability" not in source
    assert "def require_capability" not in source
    assert RESUME.LEVELS == tuple(range(5, 14))
    assert RESUME.AGGREGATE_COUNTS == {
        "fusion_nonzero_row_count": 2310,
        "all_nonunit_F_key_count": 172017,
        "all_nonunit_R_key_count": 2139,
    }
    assert len(RESUME._SOURCE_FILES) == 21
    assert "requirements.txt" in RESUME._SOURCE_FILES
    assert "requirements.lock" not in RESUME._SOURCE_FILES
    assert RESUME._SOURCE_FILES[:2] == (
        "prototype/symmetry_a1_levels_5_13_family_same_campaign_resume.py",
        "prototype/schemas/"
        "symmetry_a1_levels_5_13_family_same_campaign_resume_v1_candidate."
        "schema.json",
    )
    live_dependencies = RESUME._python_dependencies_binding()
    pinned_requirements = tuple(
        tuple(line.split("==", 1))
        for line in (RESUME.REPO / "requirements.txt").read_text(
            encoding="utf-8").splitlines()
        if line and not line.startswith("#"))
    assert pinned_requirements == tuple(
        (distribution, version)
        for distribution, _module, version in RESUME._PYTHON_DISTRIBUTIONS)
    assert set(live_dependencies["distributions"]) == {
        "attrs", "jsonschema", "jsonschema-specifications", "mpmath",
        "numpy", "referencing", "rpds-py", "sympy", "typing_extensions"}
    assert all(
        row["content_file_count"] > 0 and
        row["content_byte_count"] > 0 and
        len(row["content_tree_sha256"]) == 64 and
        row["module_origin_covered_by_content_tree"] is True and
        row["module_origin_byte_count"] > 0 and
        len(row["module_origin_sha256"]) == 64
        for row in live_dependencies["distributions"].values())
    RESUME._schema_validator()


def _default_unrun() -> None:
    with redirect_stderr(io.StringIO()):
        try:
            RESUME.main([
                "--expected-commit", "0" * 40,
                "--output-dir", "/does/not/run",
                "run",
            ])
        except SystemExit as exc:
            assert exc.code == 2
        else:
            raise AssertionError("resume successor ran without explicit opt-in")


def _public_guard_one_faults() -> None:
    for direct_owner, direct_name, alias_name in (
            (RESUME, "_run_member", "_PRODUCTION_RUN_MEMBER"),
            (RESUME, "_reopen_completed_family_prepared",
             "_PRODUCTION_REOPEN_COMPLETED_FAMILY_PREPARED"),
            (RESUME.BASE, "_run_julia", "_PRODUCTION_RUN_JULIA"),
            (RESUME.BASE, "_PRODUCTION_RUN_JULIA", "_PRODUCTION_RUN_JULIA"),
            (RESUME.BASE, "_validate_replay", "_PRODUCTION_VALIDATE_REPLAY"),
            (RESUME.BASE, "_PRODUCTION_VALIDATE_REPLAY",
             "_PRODUCTION_VALIDATE_REPLAY")):
        direct = getattr(direct_owner, direct_name)
        alias = getattr(RESUME, alias_name)
        for replace_direct, replace_alias in (
                (True, False), (False, True), (True, True)):
            entered = []

            def forged(*_arguments, **_keywords):
                entered.append(True)
                raise AssertionError("forged callpoint entered")

            try:
                if replace_direct:
                    setattr(direct_owner, direct_name, forged)
                if replace_alias:
                    setattr(RESUME, alias_name, forged)
                try:
                    RESUME.execute_real(
                        repo="", expected_commit="", output_dir="")
                except RESUME.A1Levels5Through13ResumeRejected as exc:
                    assert "production callpoint changed" in str(exc)
                else:
                    raise AssertionError("forged public callpoint was accepted")
                assert entered == []
            finally:
                setattr(direct_owner, direct_name, direct)
                setattr(RESUME, alias_name, alias)

    direct = RESUME.CAMPAIGN_SCHEMA
    alias = RESUME._PRODUCTION_CAMPAIGN_SCHEMA
    for names in (
            ("CAMPAIGN_SCHEMA",), ("_PRODUCTION_CAMPAIGN_SCHEMA",),
            ("CAMPAIGN_SCHEMA", "_PRODUCTION_CAMPAIGN_SCHEMA")):
        try:
            for name in names:
                setattr(RESUME, name, "forged")
            try:
                RESUME.resume_real(
                    repo="", expected_commit="", prior_output_dir="",
                    output_dir="")
            except RESUME.A1Levels5Through13ResumeRejected:
                pass
            else:
                raise AssertionError("forged protocol constant was accepted")
        finally:
            RESUME.CAMPAIGN_SCHEMA = direct
            RESUME._PRODUCTION_CAMPAIGN_SCHEMA = alias

    for direct_owner, direct_name, alias_name in (
            (RESUME.os, "open", "_PRODUCTION_OS_OPEN"),
            (RESUME.os, "fsync", "_PRODUCTION_OS_FSYNC"),
            (RESUME.os, "replace", "_PRODUCTION_OS_REPLACE"),
            (RESUME.os, "listdir", "_PRODUCTION_OS_LISTDIR"),
            (RESUME.Path, "mkdir", "_PRODUCTION_PATH_MKDIR"),
            (RESUME.Path, "unlink", "_PRODUCTION_PATH_UNLINK")):
        direct = getattr(direct_owner, direct_name)
        alias = getattr(RESUME, alias_name)
        for replace_direct, replace_alias in (
                (True, False), (False, True), (True, True)):
            entered = []

            def forged(*_arguments, **_keywords):
                entered.append(True)
                raise AssertionError("forged side-effect leaf entered")

            try:
                if replace_direct:
                    setattr(direct_owner, direct_name, forged)
                if replace_alias:
                    setattr(RESUME, alias_name, forged)
                try:
                    RESUME.resume_real(
                        repo="", expected_commit="",
                        prior_output_dir="", output_dir="")
                except RESUME.A1Levels5Through13ResumeRejected as exc:
                    assert "production callpoint changed" in str(exc)
                else:
                    raise AssertionError("forged side-effect leaf was accepted")
                assert entered == []
            finally:
                setattr(direct_owner, direct_name, direct)
                setattr(RESUME, alias_name, alias)


def _fresh_and_resume() -> None:
    with tempfile.TemporaryDirectory() as temporary, _FakeProduction() as fake:
        root = Path(temporary).resolve()
        prior = _interrupted_prefix(root, fake)
        fake.calls.clear()
        fake.canonicalize_count = 0
        fake.primary_validate_count = 0
        fake.replay_validate_count = 0
        output = (root / "resumed").resolve()
        publications: list[Path] = []
        durability_events: list[tuple[str, Path]] = []
        original_atomic = RESUME._PRODUCTION_ATOMIC_JSON
        original_sync_file = RESUME._PRODUCTION_SYNC_REGULAR_FILE
        original_sync_directory = RESUME._PRODUCTION_FSYNC_DIRECTORY

        def observed_atomic(path, document):
            original_atomic(path, document)
            publications.append(path)
            durability_events.append(("atomic", path))

        def observed_sync_file(path):
            original_sync_file(path)
            durability_events.append(("file", path))

        def observed_sync_directory(path):
            original_sync_directory(path)
            durability_events.append(("directory", path))

        RESUME._PRODUCTION_ATOMIC_JSON = observed_atomic
        RESUME._PRODUCTION_SYNC_REGULAR_FILE = observed_sync_file
        RESUME._PRODUCTION_FSYNC_DIRECTORY = observed_sync_directory
        try:
            result = RESUME._run_prepared(
                context=_context(), output=output, prior=prior,
                finish_check=lambda _context: None)
        finally:
            RESUME._PRODUCTION_ATOMIC_JSON = original_atomic
            RESUME._PRODUCTION_SYNC_REGULAR_FILE = original_sync_file
            RESUME._PRODUCTION_FSYNC_DIRECTORY = original_sync_directory

        assert fake.calls == [
            (stage, level)
            for level in range(8, 14)
            for stage in ("primary", "replay")
        ]
        # Three prior raw/canonical relations are checked once; the other six
        # calls canonicalize the newly executed primaries.
        assert fake.canonicalize_count == 9
        assert fake.primary_validate_count == 3
        assert fake.replay_validate_count == 9
        assert result["mode"] == RESUME.RESUME_MODE
        assert result["execution"]["reused_complete_member_count"] == 3
        assert result["execution"][
            "current_invocation_primary_full_materialization_count"] == 6
        assert [member["origin"] for member in result["members"]] == (
            ["REUSED_COMPLETE"] * 3 + ["EXECUTED_CURRENT"] * 6)
        assert [member["level"] for member in result["members"]] == list(
            range(5, 14))
        assert publications[-1] == output / RESUME.ROOT_COMPLETE_FILE
        for level in range(8, 14):
            member = output / RESUME.MEMBERS_DIR / ("level-%04d" % level)
            assert publications.index(member / RESUME.PRIMARY_FILE) < (
                publications.index(member / RESUME.REPLAY_FILE))
            assert publications.index(member / RESUME.REPLAY_FILE) < (
                publications.index(member / RESUME.MEMBER_COMPLETE_FILE))
            complete_event = durability_events.index(
                ("atomic", member / RESUME.MEMBER_COMPLETE_FILE))
            file_events = [
                durability_events.index(("file", member / name))
                for name in (
                    *RESUME._SCIENTIFIC_ARTIFACTS,
                    *RESUME._OPERATIONAL_ARTIFACTS)
            ]
            assert max(file_events) < complete_event
            assert any(
                kind == "directory" and path == member
                for kind, path in durability_events[
                    max(file_events) + 1:complete_event])
        assert set(path.name for path in output.iterdir()) == {
            RESUME.CAMPAIGN_FILE, RESUME.MEMBERS_DIR, RESUME.ATTEMPT_FILE,
            RESUME.RESULT_FILE, RESUME.ROOT_COMPLETE_FILE,
        }
        complete = RESUME._load_json(
            output / RESUME.ROOT_COMPLETE_FILE, canonical=True)
        assert complete["body"]["complete_member_count"] == 9
        assert complete["body"]["scientific_authority"] is False
        assert result["execution"][
            "process_local_validity_capability_emitted"] is False
        RESUME._validate_result(result)


def _resume_with_zero_complete_members() -> None:
    with tempfile.TemporaryDirectory() as temporary, _FakeProduction() as fake:
        root = Path(temporary).resolve()
        prior = (root / "empty-prefix").resolve()

        def stop_immediately(**_arguments):
            raise RuntimeError("stop before the first level")

        try:
            RESUME._run_prepared(
                context=_context(), output=prior,
                member_runner=stop_immediately,
                finish_check=lambda _context: None)
        except RuntimeError:
            pass
        else:
            raise AssertionError("zero-member interruption was not retained")
        fake.calls.clear()
        output = (root / "resumed-all").resolve()
        result = RESUME._run_prepared(
            context=_context(), output=output, prior=prior,
            finish_check=lambda _context: None)
        assert result["mode"] == RESUME.RESUME_MODE
        assert result["execution"]["reused_complete_member_count"] == 0
        assert result["execution"][
            "current_invocation_primary_full_materialization_count"] == 9
        assert len(fake.calls) == 18


def _terminal_publication_is_not_resumable() -> None:
    with tempfile.TemporaryDirectory() as temporary, _FakeProduction() as fake:
        root = Path(temporary).resolve()
        prior = (root / "complete-run").resolve()
        RESUME._run_prepared(
            context=_context(), output=prior,
            finish_check=lambda _context: None)
        _expect_incompatible(
            _context(), prior, root / "complete-must-not-resume")

    with tempfile.TemporaryDirectory() as temporary, _FakeProduction() as fake:
        root = Path(temporary).resolve()
        prior = (root / "orphan-result").resolve()
        RESUME._run_prepared(
            context=_context(), output=prior,
            finish_check=lambda _context: None)
        (prior / RESUME.ROOT_COMPLETE_FILE).unlink()
        _expect_incompatible(
            _context(), prior, root / "orphan-result-must-not-resume")

    with tempfile.TemporaryDirectory() as temporary, _FakeProduction() as fake:
        root = Path(temporary).resolve()
        prior = (root / "orphan-root-complete").resolve()
        RESUME._run_prepared(
            context=_context(), output=prior,
            finish_check=lambda _context: None)
        (prior / RESUME.RESULT_FILE).unlink()
        _expect_incompatible(
            _context(), prior, root / "orphan-root-must-not-resume")


def _completed_family_public_reopen_boundary() -> None:
    with tempfile.TemporaryDirectory() as temporary, _FakeProduction() as fake:
        root = Path(temporary).resolve()
        output = (root / "complete-family").resolve()
        context = _context()
        result = RESUME._run_prepared(
            context=context, output=output,
            finish_check=lambda _context: None)
        reopened = RESUME._reopen_completed_family_prepared(
            context=context, output=output,
            finish_check=lambda _context: None)
        assert reopened["campaign_id"] == result["campaign_id"]
        assert reopened["campaign"] == context["campaign"]
        assert reopened["result"] == result
        assert reopened["public_durable_reopen_passed"] is True
        assert reopened["scientific_authority"] is False
        assert reopened["release_authority"] is False
        assert reopened["product_authority"] is False
        assert sorted(reopened["canonical_primary_paths"]) == list(
            range(5, 14))
        assert all(
            path == output / RESUME.MEMBERS_DIR /
                ("level-%04d" % level) / RESUME.PRIMARY_FILE
            for level, path in reopened["canonical_primary_paths"].items())

        complete_path = output / RESUME.ROOT_COMPLETE_FILE
        complete = RESUME._load_json(complete_path, canonical=True)
        complete["body"]["ordered_member_receipt_ids"][0] = (
            "symmetry-a1-levels-5-13-resume-member-sha256:" + "0" * 64)
        RESUME._atomic_json(complete_path, complete)
        try:
            RESUME._reopen_completed_family_prepared(
                context=context, output=output,
                finish_check=lambda _context: None)
        except RESUME.A1Levels5Through13ResumeRejected as exc:
            assert "COMPLETE join changed" in str(exc)
        else:
            raise AssertionError("tampered completed family root reopened")


def _expect_incompatible(context: dict, prior: Path, output: Path) -> None:
    try:
        RESUME._run_prepared(
            context=context, output=output, prior=prior,
            finish_check=lambda _context: None)
    except RESUME.A1Levels5Through13ResumeIncompatible as exc:
        assert str(exc).startswith("RESUME_INCOMPATIBLE:")
        assert str(exc).endswith("start a new run")
    else:
        raise AssertionError("incompatible prior output was accepted")
    assert not output.exists()


def _corruption_and_drift_reject() -> None:
    with tempfile.TemporaryDirectory() as temporary, _FakeProduction() as fake:
        root = Path(temporary).resolve()
        prior = _interrupted_prefix(root, fake)
        member = prior / RESUME.MEMBERS_DIR / "level-0005"
        receipt_path = member / RESUME.MEMBER_COMPLETE_FILE
        receipt = RESUME._load_json(receipt_path, canonical=True)
        receipt["body"]["artifacts"][RESUME.PRIMARY_FILE]["sha256"] = "f" * 64
        RESUME._atomic_json(receipt_path, receipt)
        _expect_incompatible(_context(), prior, root / "corrupt-out")

    with tempfile.TemporaryDirectory() as temporary, _FakeProduction() as fake:
        root = Path(temporary).resolve()
        prior = _interrupted_prefix(root, fake)
        raw = (prior / RESUME.MEMBERS_DIR / "level-0005" /
               RESUME.PRIMARY_RAW_FILE)
        raw.write_bytes(raw.read_bytes() + b" ")
        _expect_incompatible(_context(), prior, root / "artifact-out")

    with tempfile.TemporaryDirectory() as temporary, _FakeProduction() as fake:
        root = Path(temporary).resolve()
        prior = _interrupted_prefix(root, fake)
        drifted_runtime = _runtime()
        drifted_runtime["julia"]["executable_sha256"] = "d" * 64
        _expect_incompatible(
            _context(runtime=drifted_runtime), prior, root / "drift-out")

    with tempfile.TemporaryDirectory() as temporary, _FakeProduction() as fake:
        root = Path(temporary).resolve()
        prior = _interrupted_prefix(root, fake)
        drifted_runtime = _runtime()
        drifted_runtime["_python_dependencies"]["distributions"][
            "jsonschema"]["content_tree_sha256"] = "0" * 64
        _expect_incompatible(
            _context(runtime=drifted_runtime), prior,
            root / "python-dependency-drift-out")

    with tempfile.TemporaryDirectory() as temporary, _FakeProduction() as fake:
        root = Path(temporary).resolve()
        prior = _interrupted_prefix(root, fake)
        extra = prior / RESUME.MEMBERS_DIR / "level-0014"
        extra.mkdir()
        _expect_incompatible(_context(), prior, root / "extra-out")

    with tempfile.TemporaryDirectory() as temporary, _FakeProduction() as fake:
        root = Path(temporary).resolve()
        prior = _interrupted_prefix(root, fake)
        member = prior / RESUME.MEMBERS_DIR / "level-0005"
        (member / "duplicate-COMPLETE.json").write_bytes(b"{}\n")
        _expect_incompatible(_context(), prior, root / "duplicate-out")


def main() -> int:
    _static_contract()
    _default_unrun()
    _public_guard_one_faults()
    _fresh_and_resume()
    _resume_with_zero_complete_members()
    _terminal_publication_is_not_resumable()
    _completed_family_public_reopen_boundary()
    _corruption_and_drift_reject()
    print(
        "symmetry_a1_levels_5_13_family_same_campaign_resume_test=PASS "
        "family_only=true levels=9 same_campaign_only=true "
        "per_level_complete_atomic=true resume_incompatible_fail_closed=true "
        "terminal_public_reopen=true level14_resume=false capability=false")
    return 0


if __name__ == "__main__":
    main()
