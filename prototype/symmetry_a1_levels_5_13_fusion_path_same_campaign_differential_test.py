#!/usr/bin/env python3
"""Cheap fake-runtime tests for the A1 5--13 path differential."""

from __future__ import annotations

from contextlib import redirect_stderr
import io
from pathlib import Path
import tempfile

import canonical_identity as CI
import symmetry_a1_levels_5_13_family_same_campaign_resume_test as FAMILY_TEST
import symmetry_a1_levels_5_13_fusion_path_same_campaign_differential as PATH


def _candidate(level: int, *, positive: bool = True) -> dict:
    if positive:
        fusion = {"status": "PROVED", "message": "all pentagon equations hold"}
        braided = {"status": "PROVED", "message": "both hexagons hold"}
        classification = {
            "status": "MTC_pseudounitary", "message": "modular"}
        failure = None
    else:
        fusion = {"status": "INPUT_INVALID", "message": "bad input"}
        braided = None
        classification = None
        failure = {
            "rung": "fusion", "status": "INPUT_INVALID",
            "message": "bad input"}
    summary = {
        "scope": "single_exact_scalar_presentation",
        "fusion": fusion,
        "braided": braided,
        "classification": classification,
    }
    return {
        "schema": "symmetry-a1-fusion-path-verifier-differential@v1-candidate",
        "level": level,
        "candidate_activated": False,
        "verify_source_sha256":
            "d6cc331b90a8495826a2568ace80f012166170a8109512ff299863b4a63a6be2",
        "scheduler_qualification_id":
            "symmetry-a1-fusion-path-scheduler-qualification-sha256:"
            "15a83b23400cc0800f9d013295188f9862effa9808fbe5dd52a958a971bacb0e",
        "scheduler_qualification_sha256":
            "14ab5aabef4b57f2b6d061ddd53f84b375d92e06aa32710222435dd827c47233",
        "dense_full_verifier_invocation_count": 1,
        "path_candidate_invocation_count": 1,
        "dense_and_path_verdicts_exactly_equal": True,
        "first_failure_coordinate_and_message_equal": True,
        "dense_first_equation_failure": failure,
        "path_first_equation_failure": failure,
        "dense": summary,
        "path_candidate": dict(summary),
        "full_pentagon_equation_set_semantics": True,
        "both_full_hexagon_equation_sets_semantics": True,
        "preserves_dense_label_traversal_order": True,
        "sample_or_cap_used": False,
        "timeout_used": False,
        "authority_boundaries": {
            "production_verifier_change_authority": False,
            "construction_execution_authority": False,
            "local_validity_authority": False,
            "category_identity_authority": False,
            "category_equivalence_authority": False,
            "external_database_comparison_authority": False,
            "novelty_authority": False,
            "admission_authority": False,
            "release_authority": False,
            "product_authority": False,
        },
    }


def _telemetry(returncode: int = 0) -> dict:
    return {
        "wall_nanoseconds": 1,
        "user_cpu_microseconds": 2,
        "system_cpu_microseconds": 3,
        "max_rss_native_units_after": 4,
        "returncode": returncode,
    }


def _upstream(root: Path, runtime: dict) -> dict:
    paths = {}
    for level in PATH.LEVELS:
        member = root / "upstream" / "members" / ("level-%04d" % level)
        member.mkdir(parents=True)
        primary = member / "primary-output.json"
        primary.write_bytes(
            CI.canonical_bytes({"level": level, "synthetic": True}) + b"\n")
        paths[level] = primary
    campaign = FAMILY_TEST._campaign(runtime)
    return {
        "campaign_id": campaign["campaign_id"],
        "complete_id": (
            "symmetry-a1-levels-5-13-resume-complete-sha256:" + "9" * 64),
        "campaign": campaign,
        "result": {},
        "canonical_primary_paths": paths,
        "public_durable_reopen_passed": True,
        "scientific_authority": False,
        "release_authority": False,
        "product_authority": False,
    }


def _context(root: Path) -> dict:
    runtime = FAMILY_TEST._runtime()
    upstream = _upstream(root, runtime)
    bindings = [{
        "relative_path": relative,
        "byte_count": index + 1,
        "sha256": "%064x" % (index + 1),
    } for index, relative in enumerate(PATH._SOURCE_FILES)]
    original_extract = PATH._PRODUCTION_EXTRACT_SCALAR_SPEC
    try:
        PATH._PRODUCTION_EXTRACT_SCALAR_SPEC = (
            lambda _path, level: {"schema": "spec@v3", "level": level})
        campaign = PATH._campaign_document(
            commit="1" * 40, source_bindings=bindings,
            public_runtime=PATH.FAMILY._public_runtime(runtime),
            upstream=upstream)
    finally:
        PATH._PRODUCTION_EXTRACT_SCALAR_SPEC = original_extract
    return {
        "campaign": campaign,
        "runtime": runtime,
        "upstream": upstream,
    }


def _fake_member_runner(calls: list[int]):
    def run(*, members_root, campaign, level, upstream_primary, runtime):
        del upstream_primary, runtime
        calls.append(level)
        member = members_root / ("level-%04d" % level)
        member.mkdir(mode=0o700)
        PATH._PRODUCTION_FSYNC_DIRECTORY(member.parent)
        documents = {
            PATH.SCALAR_SPEC_FILE: {
                "schema": "spec@v3", "level": level},
            PATH.RAW_STDOUT_FILE: _candidate(level),
            PATH.DIFFERENTIAL_FILE: _candidate(level),
        }
        for name, document in documents.items():
            PATH._PRODUCTION_ATOMIC_JSON(member / name, document)
        (member / PATH.STDERR_FILE).write_bytes(b"")
        upstream_reference = PATH._artifact_reference(
            PATH_CONTEXT["upstream"]["canonical_primary_paths"][level])
        receipt = PATH._receipt_document(
            campaign_id=campaign["campaign_id"], level=level, member=member,
            upstream_reference=upstream_reference, telemetry=_telemetry())
        PATH._PRODUCTION_ATOMIC_JSON(
            member / PATH.MEMBER_COMPLETE_FILE, receipt)
        return receipt
    return run


PATH_CONTEXT: dict = {}


def _fresh_resume_and_reopen() -> None:
    global PATH_CONTEXT
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary).resolve()
        PATH_CONTEXT = _context(root)
        prior = root / "prior"
        initial_calls = []
        normal = _fake_member_runner(initial_calls)

        def interrupted(**arguments):
            if arguments["level"] == 8:
                raise RuntimeError("synthetic interruption")
            return normal(**arguments)

        try:
            PATH._run_prepared(
                context=PATH_CONTEXT, output=prior,
                member_runner=interrupted,
                finish_check=lambda _context: None)
        except RuntimeError as exc:
            assert str(exc) == "synthetic interruption"
        else:
            raise AssertionError("family differential did not interrupt")
        assert initial_calls == [5, 6, 7]
        assert not (prior / PATH.ROOT_COMPLETE_FILE).exists()

        drift_campaign = PATH._copy_exact(PATH_CONTEXT["campaign"])
        drift_campaign["body"]["execution_binding"][
            "source_files"][-1]["sha256"] = "f" * 64
        drift_campaign["campaign_id"] = PATH._document_id(
            "symmetry-a1-levels-5-13-path-differential-campaign-sha256:",
            b"autoTQFT\0symmetry-a1-levels-5-13-path-differential-campaign@v1\0",
            drift_campaign["body"])
        drift_context = dict(PATH_CONTEXT)
        drift_context["campaign"] = drift_campaign
        drift_output = root / "drift-must-not-create"
        try:
            PATH._run_prepared(
                context=drift_context, output=drift_output, prior=prior,
                member_runner=_fake_member_runner([]),
                finish_check=lambda _context: None)
        except PATH.A1Levels5Through13PathDifferentialIncompatible:
            pass
        else:
            raise AssertionError("cross-source campaign resume was accepted")
        assert not drift_output.exists()

        resumed = root / "resumed"
        resumed_calls = []
        result = PATH._run_prepared(
            context=PATH_CONTEXT, output=resumed, prior=prior,
            member_runner=_fake_member_runner(resumed_calls),
            finish_check=lambda _context: None)
        assert resumed_calls == list(range(8, 14))
        assert result["execution"]["reused_complete_level_count"] == 3
        assert result["execution"]["current_differential_worker_count"] == 6
        assert result["mode"] == PATH.RESUME_MODE
        assert [row["origin"] for row in result["members"]] == (
            ["REUSED_COMPLETE"] * 3 + ["EXECUTED_CURRENT"] * 6)
        reopened = PATH._reopen_completed_prepared(
            context=PATH_CONTEXT, output=resumed,
            finish_check=lambda _context: None)
        assert reopened["result"] == result
        assert reopened["public_durable_reopen_passed"] is True
        assert reopened["candidate_activated"] is False
        assert reopened["scientific_authority"] is False
        assert reopened["release_authority"] is False

        attempt_path = resumed / PATH.ATTEMPT_FILE
        attempt = PATH._PRODUCTION_LOAD_JSON(attempt_path, canonical=True)
        attempt["mode"] = PATH.FRESH_MODE
        PATH._PRODUCTION_ATOMIC_JSON(attempt_path, attempt)
        try:
            PATH._reopen_completed_prepared(
                context=PATH_CONTEXT, output=resumed,
                finish_check=lambda _context: None)
        except PATH.A1Levels5Through13PathDifferentialRejected as exc:
            assert "final attempt changed" in str(exc)
        else:
            raise AssertionError("reminted terminal resume mode was accepted")
        PATH._PRODUCTION_ATOMIC_JSON(
            attempt_path,
            PATH._attempt_document(
                campaign_id=PATH_CONTEXT["campaign"]["campaign_id"],
                mode=PATH.RESUME_MODE, stage="FINALIZING_EXACT_9_OF_9"))

        empty_prior = root / "empty-prior"
        PATH._initialize_output(
            empty_prior, PATH_CONTEXT["campaign"], PATH.FRESH_MODE)
        zero_reuse_calls = []
        zero_reuse_result = PATH._run_prepared(
            context=PATH_CONTEXT, output=root / "zero-reuse-resume",
            prior=empty_prior,
            member_runner=_fake_member_runner(zero_reuse_calls),
            finish_check=lambda _context: None)
        assert zero_reuse_calls == list(PATH.LEVELS)
        assert zero_reuse_result["mode"] == PATH.FRESH_MODE
        assert zero_reuse_result["execution"][
            "reused_complete_level_count"] == 0

        try:
            PATH._run_prepared(
                context=PATH_CONTEXT, output=root / "must-not-resume",
                prior=resumed,
                member_runner=_fake_member_runner([]),
                finish_check=lambda _context: None)
        except PATH.A1Levels5Through13PathDifferentialIncompatible:
            pass
        else:
            raise AssertionError("completed differential was resumable")

        member = resumed / PATH.MEMBERS_DIR / "level-0005"
        scalar_path = member / PATH.SCALAR_SPEC_FILE
        PATH._PRODUCTION_ATOMIC_JSON(
            scalar_path, {"schema": "spec@v3", "level": 5,
                          "coherent_remint": True})
        receipt_path = member / PATH.MEMBER_COMPLETE_FILE
        receipt = PATH._PRODUCTION_LOAD_JSON(receipt_path, canonical=True)
        receipt["body"]["artifacts"][PATH.SCALAR_SPEC_FILE] = (
            PATH._artifact_reference(scalar_path))
        receipt["receipt_id"] = PATH._document_id(
            "symmetry-a1-levels-5-13-path-differential-member-sha256:",
            b"autoTQFT\0symmetry-a1-levels-5-13-path-differential-member@v1\0",
            receipt["body"])
        PATH._PRODUCTION_ATOMIC_JSON(receipt_path, receipt)
        try:
            PATH._validate_receipt(
                member=member, campaign=PATH_CONTEXT["campaign"], level=5)
        except PATH.A1Levels5Through13PathDifferentialRejected as exc:
            assert "scalar transport changed" in str(exc)
        else:
            raise AssertionError("coherently reminted scalar transport reopened")


def _member_positive_and_common_invalid() -> None:
    global PATH_CONTEXT
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary).resolve()
        PATH_CONTEXT = _context(root)
        members = root / "positive-members"
        members.mkdir()
        originals = (
            PATH._PRODUCTION_EXTRACT_SCALAR_SPEC,
            PATH._PRODUCTION_RUN_WORKER,
        )

        def extract(_path, level):
            return {"schema": "spec@v3", "level": level}

        def worker(command, stdout_path, stderr_path, _environment):
            level = int(command[-2])
            stdout_path.write_bytes(CI.canonical_bytes(_candidate(level)) + b"\n")
            stderr_path.write_bytes(b"")
            return _telemetry()

        try:
            PATH._PRODUCTION_EXTRACT_SCALAR_SPEC = extract
            PATH._PRODUCTION_RUN_WORKER = worker
            receipt = PATH._run_member(
                members_root=members, campaign=PATH_CONTEXT["campaign"],
                level=5,
                upstream_primary=PATH_CONTEXT["upstream"][
                    "canonical_primary_paths"][5],
                runtime=PATH_CONTEXT["runtime"])
            assert receipt["body"]["execution"][
                "positive_success_gate_passed"] is True
            PATH._validate_receipt(
                member=members / "level-0005",
                campaign=PATH_CONTEXT["campaign"], level=5)
        finally:
            (PATH._PRODUCTION_EXTRACT_SCALAR_SPEC,
             PATH._PRODUCTION_RUN_WORKER) = originals

    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary).resolve()
        PATH_CONTEXT = _context(root)
        members = root / "invalid-members"
        members.mkdir()

        def invalid_worker(command, stdout_path, stderr_path, _environment):
            level = int(command[-2])
            stdout_path.write_bytes(
                CI.canonical_bytes(_candidate(level, positive=False)) + b"\n")
            stderr_path.write_bytes(b"")
            return _telemetry(returncode=2)

        originals = (
            PATH._PRODUCTION_EXTRACT_SCALAR_SPEC,
            PATH._PRODUCTION_RUN_WORKER,
        )
        try:
            PATH._PRODUCTION_EXTRACT_SCALAR_SPEC = (
                lambda _path, level: {"schema": "spec@v3", "level": level})
            PATH._PRODUCTION_RUN_WORKER = invalid_worker
            try:
                PATH._run_member(
                    members_root=members, campaign=PATH_CONTEXT["campaign"],
                    level=5,
                    upstream_primary=PATH_CONTEXT["upstream"][
                        "canonical_primary_paths"][5],
                    runtime=PATH_CONTEXT["runtime"])
            except PATH.A1Levels5Through13PathDifferentialRejected as exc:
                assert "not exact full-positive" in str(exc)
            else:
                raise AssertionError("common INPUT_INVALID was accepted")
            assert not (members / "level-0005" /
                        PATH.MEMBER_COMPLETE_FILE).exists()
        finally:
            (PATH._PRODUCTION_EXTRACT_SCALAR_SPEC,
             PATH._PRODUCTION_RUN_WORKER) = originals


def _default_unrun_and_guard() -> None:
    with redirect_stderr(io.StringIO()):
        try:
            PATH.main([
                "--expected-commit", "0" * 40,
                "--family-output-dir", "/does/not/run",
                "--output-dir", "/does/not/run-either", "run"])
        except SystemExit as exc:
            assert exc.code == 2
        else:
            raise AssertionError("family differential ran without opt-in")

    for direct_name, alias_name in PATH._LOCAL_CALLPOINT_PAIRS:
        direct = getattr(PATH, direct_name)
        alias = getattr(PATH, alias_name)
        for mutate_direct, mutate_alias in (
                (True, False), (False, True), (True, True)):
            entered = []

            def forged(*_arguments, **_keywords):
                entered.append(True)

            try:
                if mutate_direct:
                    setattr(PATH, direct_name, forged)
                if mutate_alias:
                    setattr(PATH, alias_name, forged)
                try:
                    PATH.execute_real(
                        repo="", expected_commit="",
                        family_output_dir="", output_dir="")
                except (
                        PATH.A1Levels5Through13PathDifferentialRejected,
                        PATH.FAMILY.A1Levels5Through13ResumeRejected,
                        PATH.DIFF.A1Level5FusionPathDifferentialRejected,
                        ) as exc:
                    assert "callpoint changed" in str(exc)
                else:
                    raise AssertionError("forged family path callpoint entered")
                assert entered == []
            finally:
                setattr(PATH, direct_name, direct)
                setattr(PATH, alias_name, alias)

    for owner, direct_name, alias_name in (
            (PATH.FAMILY, "reopen_completed_family",
             "_PRODUCTION_REOPEN_FAMILY"),
            (PATH.FAMILY, "_PRODUCTION_FILE_DIGEST",
             "_PRODUCTION_FILE_DIGEST"),
            (PATH.DIFF, "_PRODUCTION_RUN_WORKER",
             "_PRODUCTION_RUN_WORKER")):
        direct = getattr(owner, direct_name)
        alias = getattr(PATH, alias_name)
        for mutate_direct, mutate_alias in (
                (True, False), (False, True), (True, True)):
            entered = []

            def forged(*_arguments, **_keywords):
                entered.append(True)

            try:
                if mutate_direct:
                    setattr(owner, direct_name, forged)
                if mutate_alias:
                    setattr(PATH, alias_name, forged)
                try:
                    PATH.execute_real(
                        repo="", expected_commit="",
                        family_output_dir="", output_dir="")
                except (
                        PATH.A1Levels5Through13PathDifferentialRejected,
                        PATH.FAMILY.A1Levels5Through13ResumeRejected,
                        PATH.DIFF.A1Level5FusionPathDifferentialRejected,
                        ) as exc:
                    assert "callpoint changed" in str(exc) or (
                        "alias changed" in str(exc))
                else:
                    raise AssertionError("forged dependency callpoint entered")
                assert entered == []
            finally:
                setattr(owner, direct_name, direct)
                setattr(PATH, alias_name, alias)

    original = PATH._prepare_context.__kwdefaults__["environment"]
    try:
        PATH._prepare_context.__kwdefaults__["environment"] = {}
        try:
            PATH.execute_real(
                repo="", expected_commit="",
                family_output_dir="", output_dir="")
        except PATH.A1Levels5Through13PathDifferentialRejected as exc:
            assert "function contract changed" in str(exc)
        else:
            raise AssertionError("mutated function default was accepted")
    finally:
        PATH._prepare_context.__kwdefaults__["environment"] = original


def _schema_bool_boundary() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        global PATH_CONTEXT
        PATH_CONTEXT = _context(Path(temporary).resolve())
        campaign = PATH_CONTEXT["campaign"]
        forged = PATH._copy_exact(campaign)
        forged["body"]["resource_or_key_cap_applied"] = 0
        try:
            PATH._validate_schema(forged)
        except PATH.A1Levels5Through13PathDifferentialRejected:
            pass
        else:
            raise AssertionError("bool-as-int campaign mutation was accepted")


def main() -> int:
    PATH._schema_validator()
    _default_unrun_and_guard()
    _fresh_resume_and_reopen()
    _member_positive_and_common_invalid()
    _schema_bool_boundary()
    print(
        "symmetry_a1_levels_5_13_path_differential_test=PASS "
        "levels=9 complete_level_resume_only=true dense=9 path=9 "
        "common_invalid_rejected=true candidate_activated=false "
        "authority=false")
    return 0


if __name__ == "__main__":
    main()
