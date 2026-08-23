#!/usr/bin/env python3
"""Cheap default-unrun controls for the real Kac v2 record harness."""

from __future__ import annotations

import ast
import contextlib
import copy
import inspect
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import canonical_identity as CI
import external_record_native_claim_profile_kac as SOURCE_PRIMARY
import external_record_native_claim_profile_kac_independent as SOURCE_INDEPENDENT
import kac_rank15_external_feedback as FEEDBACK
import kac_rank15_prepared_record_bundle_v2 as RECORD
import kac_rank15_prepared_record_bundle_v2_real_integration as HARNESS


def _must_reject(action, expected: str | None = None):
    try:
        action()
    except HARNESS.KacRank15PreparedRecordRealIntegrationRejected as exc:
        if expected is not None:
            assert expected in str(exc)
        return
    raise AssertionError("off-contract Kac prepared-record real route accepted")


def _synthetic_complete_bundle():
    manifest = FEEDBACK.load_manifest()
    ids = [
        row["record_id"]
        for row in manifest["body"]["cohort"]["records"]]
    rows = [
        {
            "record_ordinal": ordinal,
            "record_id": record_id,
            "canonical_blobs": {
                name: {} for name in RECORD.PHYSICAL_BLOB_NAMES},
        }
        for ordinal, record_id in enumerate(ids, start=1)
    ]
    body = {
        "authority": RECORD.SERIALIZED_AUTHORITY,
        "manifest": {},
        "source_registry": {},
        "record_count": 11,
        "ordered_record_ids": ids,
        "records": rows,
        "counters": {
            "source_profile_build_count": 11,
            "independent_source_replay_count": 11,
            "exact_n_derivation_count": 11,
            "n_validity_replay_count": 11,
            "canonical_proposal_count": 11,
            "canonical_validator_count": 11,
            "canonical_physical_blob_count": 44,
            "complete_fibre_call_count": 0,
        },
        "execution_scope": {
            "complete_frozen_eleven_record_denominator": True,
            "source_order_and_occurrence_retained": True,
            "cross_process_reopen_replays_source_n_and_canonical_validator":
                True,
            "cross_process_reopen_calls_canonical_proposer": False,
            "sealed_process_local_capability_required": True,
            "prepared_subject_cache_profile": "UNACTIVATED_INTERFACE_ONLY",
        },
        "authority_boundaries": {
            field: False for field in RECORD._FALSE_AUTHORITIES},
    }
    return {
        "schema": RECORD.SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "bundle_id": RECORD.BUNDLE_PREFIX + "0" * 64,
        "body": body,
    }


def _progress_events(stream: io.StringIO) -> list[dict]:
    events = []
    for line in stream.getvalue().splitlines():
        assert line.startswith(RECORD._PROGRESS_PREFIX)
        events.append(CI.loads_exact_json(
            line.removeprefix(RECORD._PROGRESS_PREFIX)))
    return events


def _exercise_record_progress() -> None:
    assert RECORD._PROGRESS_PREFIX == "AUTOTQFT_PROGRESS "
    assert RECORD._PROGRESS_SCHEMA == (
        "scientific-operational-progress-event@v1-candidate")
    subject = {
        "labels": ["1"],
        "unit": "1",
        "N": [["1", "1", "1", 1]],
    }
    certificate = {"canonical_payload": {"automorphism_order": 1}}
    blobs = {name: (name + "\n").encode("ascii")
             for name in RECORD.PHYSICAL_BLOB_NAMES}
    proposal_calls = []
    validator_calls = []
    records = [
        {
            "record_id": "synthetic-kac-record-%02d" % ordinal,
            "source_record_sha256": "%064x" % ordinal,
            "source_fusion_field_sha256": "%064x" % (ordinal + 20),
            "exact_subject_sha256": RECORD._sha256(
                RECORD._canonical_bytes(subject)),
        }
        for ordinal in range(1, RECORD.RECORD_COUNT + 1)
    ]
    stored = {
        "canonical_certificate": {},
        "canonical_blobs": {
            name: {} for name in RECORD.PHYSICAL_BLOB_NAMES},
    }

    def propose(*_arguments):
        proposal_calls.append("propose")
        return copy.deepcopy(certificate), copy.deepcopy(blobs)

    def validate(value, _blobs):
        validator_calls.append("validate")
        return copy.deepcopy(value)

    aliases = {
        "_PRODUCTION_PRIMARY_BUILD": lambda _session, _record_id: object(),
        "_PRODUCTION_VALIDATE_INDEPENDENT_REPLAY": (
            lambda _candidate, _session, record_id: {
                "source_record_id": record_id}),
        "_PRODUCTION_SOURCE_SUBJECT": (
            lambda _candidate, _record: copy.deepcopy(subject)),
        "_PRODUCTION_N_VALIDITY": (
            lambda _subject: {
                "n_validity_outcome": "PROVED_VALID",
                "logical_n_id": "synthetic-logical-n"}),
        "_PRODUCTION_LOGICAL_N": (
            lambda _subject: {"id": "synthetic-logical-n"}),
        "_PRODUCTION_CANONICAL_PROPOSE": propose,
        "_PRODUCTION_CANONICAL_VALIDATE": validate,
        "_PRODUCTION_ARTIFACT_DOCUMENT": (
            lambda _root, _reference: copy.deepcopy(certificate)),
        "_PRODUCTION_LOAD_ARTIFACT": (
            lambda _root, _reference: b"synthetic-blob\n"),
    }
    originals = {name: getattr(RECORD, name) for name in aliases}
    for name, value in aliases.items():
        setattr(RECORD, name, value)
    try:
        progress = io.StringIO()
        build_rows = []
        reopen_rows = []
        with contextlib.redirect_stderr(progress):
            for ordinal, record in enumerate(records, start=1):
                _evidence, prepared = RECORD._record_evidence(
                    record, None, None, propose=True,
                    record_ordinal=ordinal)
                build_rows.append(prepared)
            for ordinal, record in enumerate(records, start=1):
                _evidence, prepared = RECORD._record_evidence(
                    record, None, None, propose=False,
                    record_ordinal=ordinal, stored=stored,
                    artifact_root="/synthetic-artifact-root")
                reopen_rows.append(prepared)

        events = _progress_events(progress)
        assert len(proposal_calls) == RECORD.RECORD_COUNT
        assert len(validator_calls) == RECORD.RECORD_COUNT * 2
        assert RECORD._canonical_bytes(build_rows) == RECORD._canonical_bytes(
            reopen_rows)
        assert len(events) == RECORD.RECORD_COUNT * (6 + 4)
        assert all(set(event) == {
            "schema", "lane", "context", "phase", "unit_kind",
            "unit_id", "unit_ordinal", "unit_count", "state",
            "scientific_authority", "execution_authority",
            "resume_authority", "standalone_authority",
        } for event in events)
        assert all(
            event["schema"] == RECORD._PROGRESS_SCHEMA and
            event["lane"] == RECORD._PROGRESS_LANE and
            event["unit_kind"] == "KAC_RECORD" and
            event["unit_count"] == RECORD.RECORD_COUNT and
            event["state"] in {"STARTED", "RETURNED"} and
            all(event[field] is False for field in (
                "scientific_authority", "execution_authority",
                "resume_authority", "standalone_authority"))
            for event in events)
        for context in ("BUILD", "REOPEN"):
            record_events = [
                event for event in events
                if event["context"] == context and
                event["phase"] == "RECORD_EVIDENCE"]
            assert [(event["unit_ordinal"], event["state"])
                    for event in record_events] == [
                (ordinal, state)
                for ordinal in range(1, RECORD.RECORD_COUNT + 1)
                for state in ("STARTED", "RETURNED")]
        assert not any(
            event["context"] == "REOPEN" and
            event["phase"] == "CANONICAL_PROPOSER"
            for event in events)
        assert sum(
            event["context"] == "BUILD" and
            event["phase"] == "CANONICAL_PROPOSER" and
            event["state"] == "STARTED"
            for event in events) == RECORD.RECORD_COUNT
        assert sum(
            event["phase"] == "CANONICAL_VALIDATOR" and
            event["state"] == "STARTED"
            for event in events) == RECORD.RECORD_COUNT * 2
        assert all(word not in progress.getvalue()
                   for word in ("PASS", "COMPLETE", "ETA", "%"))

        class BrokenStderr:
            def write(self, _value):
                raise OSError("synthetic stderr failure")

            def flush(self):
                raise OSError("synthetic stderr failure")

        original_stderr = RECORD.sys.stderr
        try:
            RECORD.sys.stderr = BrokenStderr()
            _evidence, fail_open_prepared = RECORD._record_evidence(
                records[0], None, None, propose=True, record_ordinal=1)
        finally:
            RECORD.sys.stderr = original_stderr
        assert RECORD._canonical_bytes(fail_open_prepared) == (
            RECORD._canonical_bytes(build_rows[0]))

        def interrupted_proposer(*_arguments):
            raise RuntimeError("synthetic proposer interruption")

        RECORD._PRODUCTION_CANONICAL_PROPOSE = interrupted_proposer
        interrupted = io.StringIO()
        with contextlib.redirect_stderr(interrupted):
            try:
                RECORD._record_evidence(
                    records[0], None, None, propose=True,
                    record_ordinal=1)
            except RuntimeError as exc:
                assert "synthetic proposer interruption" in str(exc)
            else:
                raise AssertionError("interrupted proposer returned")
        interrupted_events = _progress_events(interrupted)
        assert [(event["phase"], event["state"])
                for event in interrupted_events] == [
            ("RECORD_EVIDENCE", "STARTED"),
            ("CANONICAL_PROPOSER", "STARTED"),
        ]
    finally:
        for name, value in originals.items():
            setattr(RECORD, name, value)
    RECORD._require_production_callpoints()

    original_definition = RECORD._emit_operational_progress
    original_alias = RECORD._PRODUCTION_EMIT_PROGRESS
    for mode in ("definition", "alias", "dual"):
        entered = []

        def forged_progress(**_kwargs):
            entered.append(mode)

        try:
            if mode in {"definition", "dual"}:
                RECORD._emit_operational_progress = forged_progress
            if mode in {"alias", "dual"}:
                RECORD._PRODUCTION_EMIT_PROGRESS = forged_progress
            try:
                RECORD._require_production_callpoints()
            except RECORD.KacRank15PreparedRecordRejected:
                pass
            else:
                raise AssertionError("progress callpoint replacement accepted")
            assert entered == []
        finally:
            RECORD._emit_operational_progress = original_definition
            RECORD._PRODUCTION_EMIT_PROGRESS = original_alias
    RECORD._require_production_callpoints()


def _public_arguments(output: str) -> list[str]:
    return [
        "--run-real-prepared-records",
        "--repo", HARNESS.IMPORTED_REPO,
        "--expected-commit", "a" * 40,
        "--source-capture", "/not/read/capture",
        "--validation-derived", "/not/read/derived",
        "--output-root", output,
    ]


def _assert_definition_alias_closed(
        owner, definition_name: str, alias_name: str,
        public, arguments: list[str], output: str,
        expected: str = "production callpoint changed") -> None:
    original_definition = getattr(owner, definition_name)
    original_alias = getattr(HARNESS, alias_name)
    for mode in ("definition", "alias", "dual"):
        entered = []

        def forged(*_args, **_kwargs):
            entered.append(mode)
            raise AssertionError("forged production route was entered")

        if mode in {"definition", "dual"}:
            setattr(owner, definition_name, forged)
        if mode in {"alias", "dual"}:
            setattr(HARNESS, alias_name, forged)
        try:
            _must_reject(
                lambda: public(arguments), expected)
        finally:
            setattr(owner, definition_name, original_definition)
            setattr(HARNESS, alias_name, original_alias)
        assert entered == []
        assert not os.path.lexists(output)
        HARNESS._require_callpoints()


def _assert_local_pair_closed(
        definition_name: str, alias_name: str, public,
        arguments: list[str], output: str) -> None:
    _assert_definition_alias_closed(
        HARNESS, definition_name, alias_name, public, arguments, output,
        "public main binding")


def _assert_guard_closed(public, arguments: list[str], output: str) -> None:
    original_definition = HARNESS._require_callpoints
    original_alias = HARNESS._PRODUCTION_GUARD
    for mode in ("definition", "alias", "dual"):
        entered = []

        def forged():
            entered.append(mode)
            raise AssertionError("forged guard was entered")

        if mode in {"definition", "dual"}:
            HARNESS._require_callpoints = forged
        if mode in {"alias", "dual"}:
            HARNESS._PRODUCTION_GUARD = forged
        try:
            _must_reject(lambda: public(arguments), "public main binding")
        finally:
            HARNESS._require_callpoints = original_definition
            HARNESS._PRODUCTION_GUARD = original_alias
        assert entered == []
        assert not os.path.lexists(output)
        HARNESS._require_callpoints()


def _assert_public_closed(public, arguments: list[str], output: str) -> None:
    original_definition = HARNESS.main
    original_alias = HARNESS._PRODUCTION_PUBLIC_MAIN
    for mode in ("definition", "alias", "dual"):
        entered = []

        def forged(*_args, **_kwargs):
            entered.append(mode)
            raise AssertionError("forged public route was entered")

        if mode in {"definition", "dual"}:
            HARNESS.main = forged
        if mode in {"alias", "dual"}:
            HARNESS._PRODUCTION_PUBLIC_MAIN = forged
        try:
            _must_reject(lambda: public(arguments), "public main binding")
        finally:
            HARNESS.main = original_definition
            HARNESS._PRODUCTION_PUBLIC_MAIN = original_alias
        assert entered == []
        assert not os.path.lexists(output)
        HARNESS._require_callpoints()


def main():
    build_signature = inspect.signature(RECORD.build_prepared_record_bundle)
    reopen_signature = inspect.signature(RECORD.reopen_prepared_record_bundle)
    assert set(build_signature.parameters) == {
        "primary_session", "independent_session", "output_root", "repo"}
    assert set(reopen_signature.parameters) == {
        "bundle_path", "artifact_root", "primary_session",
        "independent_session", "repo"}
    assert all(
        name not in build_signature.parameters and
        name not in reopen_signature.parameters
        for name in (
            "record_ids", "subset", "first_ordinal", "timeout", "ram_cap",
            "record_cap", "pair_cap", "fibre_worker"))
    _exercise_record_progress()

    source = inspect.getsource(HARNESS)
    tree = ast.parse(source)
    called_names = {
        node.func.attr if isinstance(node.func, ast.Attribute) else
        node.func.id if isinstance(node.func, ast.Name) else None
        for node in ast.walk(tree) if isinstance(node, ast.Call)
    }
    assert "kac_rank15_prepared_record_fibre_only_v2" not in source
    assert {
        "run_full_cohort", "_execute_fibre_core", "_run_fibre",
        "enumerate_complete_fibre", "run_fibre_only",
    }.isdisjoint(called_names)
    assert source.count("_PRODUCTION_BUILD(") == 1
    assert source.count("_PRODUCTION_REOPEN(") == 1
    assert source.count("with _PRODUCTION_LIVE_SESSIONS(binding)") == 2
    assert "serialized_bundle_authority=false" in source
    assert "capability_process_local_nonpersisted=true" in source
    assert "category_equivalence_authority=false" in source
    assert "full_benchmark_completion_authority=false" in source

    completed = subprocess.run(
        [sys.executable, "-B", HARNESS.__file__, "--help"],
        cwd=HARNESS.IMPORTED_REPO, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        check=False,
        env={**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parent)})
    assert completed.returncode == 0, completed.stderr
    assert "--run-real-prepared-records" in completed.stdout
    assert "--expected-commit" in completed.stdout
    assert "--source-capture" in completed.stdout
    assert "--validation-derived" in completed.stdout
    assert "--output-root" in completed.stdout
    assert "--subset" not in completed.stdout
    assert "--timeout" not in completed.stdout
    assert "--ram" not in completed.stdout

    with tempfile.TemporaryDirectory(
            prefix="autotqft-kac-prepared-v2-real-cheap-") as temporary:
        temporary = os.path.realpath(temporary)
        output = os.path.join(temporary, "output")
        default_arguments = _public_arguments(output)
        default_arguments.remove("--run-real-prepared-records")
        with contextlib.redirect_stderr(io.StringIO()):
            try:
                HARNESS.main(default_arguments)
            except SystemExit as exc:
                assert exc.code == 2
            else:
                raise AssertionError("Kac real harness ran without opt-in")
        assert not os.path.lexists(output)

        source_root = os.path.join(temporary, "sources")
        os.mkdir(source_root)
        capture = os.path.join(source_root, "capture.json")
        derived = os.path.join(source_root, "derived.json")
        Path(capture).write_text("{}\n", encoding="utf-8")
        Path(derived).write_text("{}\n", encoding="utf-8")
        external_output = os.path.join(temporary, "separate-output")
        assert (
            HARNESS._require_fresh_external_output(
                external_output, HARNESS.IMPORTED_REPO, capture, derived) ==
            os.path.realpath(external_output))
        _must_reject(lambda: HARNESS._require_fresh_external_output(
            os.path.join(source_root, "output"), HARNESS.IMPORTED_REPO,
            capture, derived), "outside repo/source roots")
        _must_reject(lambda: HARNESS._require_fresh_external_output(
            os.path.join(HARNESS.IMPORTED_REPO, "output"),
            HARNESS.IMPORTED_REPO, capture, derived),
            "outside repo/source roots")

        environment = dict(os.environ)
        environment.update({
            HARNESS.RUNTIME_ENVIRONMENT_KEY: sys.executable,
            HARNESS.SOURCE_ENVIRONMENT_KEYS[0]: capture,
            HARNESS.SOURCE_ENVIRONMENT_KEYS[1]: derived,
        })
        binding = HARNESS._require_execution_binding(
            repo=HARNESS.IMPORTED_REPO, source_capture=capture,
            validation_derived=derived, environment=environment)
        assert binding["repo"] == os.path.realpath(HARNESS.IMPORTED_REPO)
        assert binding["source_capture"] == os.path.realpath(capture)
        assert binding["validation_derived"] == os.path.realpath(derived)
        assert len(binding["runtime_fingerprint_sha256"]) == 64
        HARNESS._require_same_execution_files(binding)

        changed = dict(environment)
        changed[HARNESS.SOURCE_ENVIRONMENT_KEYS[0]] = derived
        _must_reject(lambda: HARNESS._require_execution_binding(
            repo=HARNESS.IMPORTED_REPO, source_capture=capture,
            validation_derived=derived, environment=changed),
            "source binding")

        public = HARNESS.main
        arguments = _public_arguments(output)
        _assert_definition_alias_closed(
            RECORD, "build_prepared_record_bundle", "_PRODUCTION_BUILD",
            public, arguments, output)
        _assert_definition_alias_closed(
            RECORD, "reopen_prepared_record_bundle", "_PRODUCTION_REOPEN",
            public, arguments, output)
        _assert_definition_alias_closed(
            RECORD, "_require_production_callpoints",
            "_PRODUCTION_RECORD_GUARD_DEFINITION", public, arguments, output)
        _assert_definition_alias_closed(
            RECORD, "_PRODUCTION_GUARD", "_PRODUCTION_RECORD_GUARD_ALIAS",
            public, arguments, output)
        _assert_definition_alias_closed(
            SOURCE_PRIMARY.KacNativeClaimSession, "__init__",
            "_PRODUCTION_PRIMARY_SESSION_INIT", public, arguments, output)
        _assert_definition_alias_closed(
            SOURCE_INDEPENDENT.KacNativeClaimReplaySession, "__init__",
            "_PRODUCTION_INDEPENDENT_SESSION_INIT", public, arguments, output)
        _assert_definition_alias_closed(
            HARNESS._ForbiddenFibreCallpoints, "__enter__",
            "_PRODUCTION_FIBRE_GUARD_ENTER", public, arguments, output)
        _assert_definition_alias_closed(
            HARNESS._ForbiddenFibreCallpoints, "_on_start",
            "_PRODUCTION_FIBRE_GUARD_ON_START", public, arguments, output)
        _assert_local_pair_closed(
            "_main_core", "_PRODUCTION_MAIN_CORE", public, arguments, output)
        _assert_guard_closed(public, arguments, output)
        _assert_public_closed(public, arguments, output)

    commit = "a" * 40
    calls = []
    original_git = HARNESS._PRODUCTION_GIT

    def detached_git(arguments, repo):
        calls.append((tuple(arguments), repo))
        if arguments == ["rev-parse", "--show-toplevel"]:
            return 0, (repo + "\n").encode("utf-8"), b""
        if arguments == ["rev-parse", "HEAD"]:
            return 0, (commit + "\n").encode("ascii"), b""
        if arguments == ["symbolic-ref", "--quiet", "HEAD"]:
            return 1, b"", b""
        if arguments[0] == "status":
            return 0, b"", b""
        raise AssertionError("unexpected Git query")

    HARNESS._PRODUCTION_GIT = detached_git
    try:
        assert HARNESS._require_clean_detached_exact_commit(
            HARNESS.IMPORTED_REPO, commit) == (
                os.path.realpath(HARNESS.IMPORTED_REPO), commit)
        HARNESS._require_same_clean_detached_commit(
            os.path.realpath(HARNESS.IMPORTED_REPO), commit)
    finally:
        HARNESS._PRODUCTION_GIT = original_git
    assert len(calls) == 8
    HARNESS._require_callpoints()

    complete = _synthetic_complete_bundle()
    assert HARNESS._assert_complete_bundle(copy.deepcopy(complete)) == complete
    bad_count = copy.deepcopy(complete)
    bad_count["body"]["counters"]["canonical_proposal_count"] = 10
    _must_reject(lambda: HARNESS._assert_complete_bundle(bad_count))
    bad_blob = copy.deepcopy(complete)
    bad_blob["body"]["records"][0]["canonical_blobs"].pop(
        RECORD.PHYSICAL_BLOB_NAMES[0])
    _must_reject(lambda: HARNESS._assert_complete_bundle(bad_blob))
    bad_fibre = copy.deepcopy(complete)
    bad_fibre["body"]["counters"]["complete_fibre_call_count"] = 1
    _must_reject(lambda: HARNESS._assert_complete_bundle(bad_fibre))
    bad_authority = copy.deepcopy(complete)
    bad_authority["body"]["authority_boundaries"][
        "category_equivalence_authority"] = True
    _must_reject(lambda: HARNESS._assert_complete_bundle(bad_authority))

    with tempfile.TemporaryDirectory(
            prefix="autotqft-kac-prepared-v2-canonical-") as temporary:
        temporary = os.path.realpath(temporary)
        path = os.path.join(temporary, RECORD.BUNDLE_FILE)
        Path(path).write_bytes(CI.canonical_bytes(complete))
        reopened, raw = HARNESS._load_canonical_bundle(path)
        assert reopened == complete
        assert raw == CI.canonical_bytes(complete)
        Path(path).write_bytes(b"{\"body\": {}}\n")
        _must_reject(lambda: HARNESS._load_canonical_bundle(path))

    assert RECORD.RECORD_COUNT == 11
    assert len(RECORD.PHYSICAL_BLOB_NAMES) == 4
    assert all(value is False for value in complete[
        "body"]["authority_boundaries"].values())
    HARNESS._require_callpoints()
    print(
        "kac_rank15_prepared_record_bundle_v2_real_integration_test: "
        "default-unrun + clean-detached binding + exact source/runtime/output "
        "+ public build/reopen/guard closure + 11/44/zero-fibre boundaries "
        "+ verdict-inert build/reopen progress PASS")


if __name__ == "__main__":
    main()
