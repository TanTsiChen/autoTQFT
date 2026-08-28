#!/usr/bin/env python3
"""Cheap controls for the single-candidate durable independent-C7 adapter."""

import contextlib
import io
import os
from pathlib import Path
import shutil
import tempfile

import jsonschema

import canonical_identity as CI
import theory_factorized_braided_independent_c7_archive as ARCHIVE_C7


_ZERO = "0" * 64
_ONE = "1" * 64
_TWO = "2" * 64


def _reference(artifact_id, schema, raw):
    return ARCHIVE_C7.CONTRACT.artifact_reference(artifact_id, schema, raw)


def _fixture():
    identity = {"schema": ARCHIVE_C7.IDENTITY.SCHEMA, "fixture": True}
    identity_raw = CI.canonical_bytes(identity)
    identity_reference = _reference(
        "causal-discovery-braided-identity-sha256-" + _ZERO,
        ARCHIVE_C7.IDENTITY.SCHEMA, identity_raw)

    subject = {"schema": ARCHIVE_C7.CORE.SUBJECT_SCHEMA, "fixture": True}
    subject_raw = CI.canonical_bytes(subject)
    subject_reference = _reference(
        "complete-exact-nfr-presentation-sha256-" + _ONE,
        ARCHIVE_C7.CORE.SUBJECT_SCHEMA, subject_raw)

    kernel = {"schema": ARCHIVE_C7.SURVIVOR.KERNEL_SCHEMA, "fixture": True}
    kernel_raw = CI.canonical_bytes(kernel)
    kernel_reference = _reference(
        ARCHIVE_C7.KERNEL_PREFIX + ARCHIVE_C7._sha256(kernel_raw),
        ARCHIVE_C7.SURVIVOR.KERNEL_SCHEMA, kernel_raw)

    math = {"schema": ARCHIVE_C7.CORE.C7.MATH_SCHEMA, "fixture": True}
    math_raw = CI.canonical_bytes(math)
    math_reference = _reference(
        ARCHIVE_C7.MATH_PREFIX + ARCHIVE_C7._sha256(math_raw),
        ARCHIVE_C7.CORE.C7.MATH_SCHEMA, math_raw)

    implementation = ARCHIVE_C7.CORE.C7_RECORD.implementation_document()
    implementation_reference = (
        ARCHIVE_C7.CORE.C7_RECORD.implementation_reference(implementation))
    implementation_assignments = list(
        ARCHIVE_C7.CORE.C7_RECORD.implementation_assignments(implementation))
    row = {
        "coordinates": {
            "campaign_id": "campaign-fixture",
            "candidate_record_id": "candidate-fixture",
            "source_identity_result_id": (
                "causal-discovery-braided-identity-sha256-" + _ZERO),
        },
        "occurrence_id": "structured-ansatz-survivor-000001",
        "subject": subject_reference,
        "sp2_kernel": kernel_reference,
        "joint_c7_math": math_reference,
        "fusion_category_identity_id": "SP2-sha256-" + _ONE,
        "braided_category_identity_id": "SP2-sha256-" + _TWO,
        "based_ring_automorphism_order": 6,
        "joint_candidate_count": 12,
        "fusion_outcome": "PROVED",
        "braided_outcome": "PROVED",
    }
    assignments = implementation_assignments + [
        (identity_reference, identity_raw),
        (subject_reference, subject_raw),
        (kernel_reference, kernel_raw),
        (math_reference, math_raw),
    ]
    artifact_index = sorted(
        [reference for reference, _raw in assignments],
        key=lambda value: value["artifact_id"])
    body = {
        "implementation": ARCHIVE_C7._implementation_reference(),
        "source_braided_identity": identity_reference,
        "independent_c7_implementation": implementation_reference,
        "row": row,
        "artifact_index": artifact_index,
        "member_count": 1,
        "joint_replay_count": 1,
        "evaluator_launch_count": 1,
        "based_ring_minimizer_count": 6,
        "invariant_candidate_count": 12,
        "source_identity_deep_reopened": True,
        "complete_minimizer_fibre_consumed": True,
        "independent_sp2_envelope_agreed": True,
        "complete_independent_implementation_closure_retained": True,
        "single_candidate_independent_c7_assurance_established": True,
        "solution_family_exhaustion_computed": False,
        "family_quotient_computed": False,
        "primary_c7_implementation_imported": False,
        "category_algebra_recomputed": False,
        "durable_reopen_reexecutes_c7": False,
        **dict(ARCHIVE_C7._FALSE_AUTHORITIES),
    }
    return body, assignments


def _expect_rejected(callback):
    try:
        callback()
    except (
            ARCHIVE_C7.FactorizedBraidedIndependentC7ArchiveRejected,
            jsonschema.ValidationError):
        return
    raise AssertionError("factorized C7 archive accepted a bad fixture")


def main():
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert ARCHIVE_C7.main([]) == 0
    assert stream.getvalue() == (
        "factorized braided independent C7 archive: UNRUN "
        "(explicit --run-real required)\n")

    body, assignments = _fixture()
    document = ARCHIVE_C7._root_document(body)
    raw = CI.canonical_bytes(document)
    assert ARCHIVE_C7._root_loader(raw) == document
    assert all(
        document["body"][field] is False
        for field in ARCHIVE_C7._FALSE_AUTHORITIES)
    assert document["body"]["member_count"] == 1
    assert document["body"]["solution_family_exhaustion_computed"] is False
    assert document["body"]["family_quotient_computed"] is False

    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-c7-source-bound-") as parent:
        historical_repo = Path(parent) / "historical"
        source_repo = Path(ARCHIVE_C7.CORE.C7_RECORD._REPO)
        source_paths = (
            set(ARCHIVE_C7.CORE.C7_RECORD._MATH_COMPONENT_FILES) |
            set(ARCHIVE_C7._SOURCE_PATHS))
        for relative in sorted(source_paths):
            source_path = source_repo / relative
            target_path = historical_repo / relative
            target_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source_path, target_path)
        math_path = historical_repo / "prototype/atlas_f_primary_artifact.py"
        math_path.write_bytes(
            math_path.read_bytes() + b"# focused historical source\n")
        wrapper_path = historical_repo / ARCHIVE_C7._SOURCE_PATHS[0]
        wrapper_path.write_bytes(
            wrapper_path.read_bytes() + b"# focused historical wrapper\n")
        historical_implementation = (
            ARCHIVE_C7.CORE.C7_RECORD.implementation_document(
                str(historical_repo)))
        assert historical_implementation != (
            ARCHIVE_C7.CORE.C7_RECORD.implementation_document())
        ARCHIVE_C7.CORE.C7_RECORD.implementation_assignments(
            historical_implementation, str(historical_repo))
        try:
            ARCHIVE_C7.CORE.C7_RECORD.implementation_assignments(
                historical_implementation, str(source_repo))
        except ARCHIVE_C7.CORE.C7_RECORD.IndependentC7RecordRejected:
            pass
        else:
            raise AssertionError(
                "historical C7 implementation accepted current source bytes")
        assert ARCHIVE_C7._implementation_reference(
            historical_repo) != ARCHIVE_C7._implementation_reference()
    ARCHIVE_C7.CORE.C7_RECORD.implementation_document.cache_clear()

    forged = CI.loads_exact_json(CI.canonical_json(document))
    forged["body"]["scientific_authority"] = True
    _expect_rejected(lambda: ARCHIVE_C7._validate_root(forged))
    forged = CI.loads_exact_json(CI.canonical_json(document))
    forged["body"]["member_count"] = True
    _expect_rejected(lambda: ARCHIVE_C7._validate_root(forged))
    forged = CI.loads_exact_json(CI.canonical_json(document))
    forged["body"]["artifact_index"].append(
        forged["body"]["artifact_index"][-1])
    _expect_rejected(lambda: ARCHIVE_C7._validate_root(forged))

    root_reference = ARCHIVE_C7._root_reference(document)
    complete_assignments = assignments + [(root_reference, raw)]
    registry = ARCHIVE_C7._profile_registry()
    resolved, _canonical = ARCHIVE_C7.CLOSURE.build_and_resolve_closure(
        [root_reference], complete_assignments, registry)
    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-c7-archive-") as parent:
        target = os.path.join(parent, "archive")
        session = ARCHIVE_C7.ARCHIVE.open_archive_session(registry)
        archived = session.archive(resolved, target)
        reopened = session.load(target, archived["manifest_id"])
        assert reopened.manifest_id == resolved.manifest_id
        assert reopened.root_ids == (document["assurance_id"],)
        assert ARCHIVE_C7._root_loader(reopened.artifact_bytes(
            document["assurance_id"])) == document

    source_subject = {
        "schema": ARCHIVE_C7.CORE.SUBJECT_SCHEMA,
        "fixture": "source-row",
    }
    source_subject_raw = CI.canonical_bytes(source_subject)
    source_subject_reference = _reference(
        "complete-exact-nfr-presentation-sha256-" + _ONE,
        ARCHIVE_C7.CORE.SUBJECT_SCHEMA, source_subject_raw)
    fake_identity = {
        "campaign_id": "campaign-fixture",
        "candidate_record_id": "candidate-fixture",
        "result_id": "causal-discovery-braided-identity-sha256-" + _ZERO,
        "body": {
            "survivor_identity_result": {
                "body": {
                    "logical_r": {"id": "logical-r", "fixture": True},
                    "braided_archive_binding": {
                        "presentation": source_subject_reference,
                    },
                    "kernel": {"schema": ARCHIVE_C7.SURVIVOR.KERNEL_SCHEMA},
                },
            },
        },
    }
    original_rows = ARCHIVE_C7.CORE.validate_source_rows
    observed = {}

    def accept_rows(rows):
        observed["rows"] = rows
        return rows

    ARCHIVE_C7.CORE.validate_source_rows = accept_rows
    try:
        source = ARCHIVE_C7._source_row({
            "identity": fake_identity,
            "subject": source_subject_reference,
            "subject_raw": source_subject_raw,
            "kernel": fake_identity["body"][
                "survivor_identity_result"]["body"]["kernel"],
            "kernel_raw": CI.canonical_bytes(fake_identity["body"][
                "survivor_identity_result"]["body"]["kernel"]),
        })
    finally:
        ARCHIVE_C7.CORE.validate_source_rows = original_rows
    assert source["occurrence_id"] == "structured-ansatz-survivor-000001"
    assert source["coordinates"] == {
        "campaign_id": "campaign-fixture",
        "candidate_record_id": "candidate-fixture",
        "source_identity_result_id": (
            "causal-discovery-braided-identity-sha256-" + _ZERO),
    }
    assert len(observed["rows"]) == 1
    assert source["subject"] == source_subject_reference
    assert source["subject_raw"] == source_subject_raw
    assert source["subject"]["artifact_schema"] == (
        "complete-exact-nfr-presentation@v1")

    original_execute = ARCHIVE_C7.CORE.execute
    captured = {}

    def fake_execute(rows, *, math_prefix, progress):
        captured["rows"] = rows
        captured["math_prefix"] = math_prefix
        progress("STARTED", rows[0]["occurrence_id"], 1, 1)
        progress("RETURNED", rows[0]["occurrence_id"], 1, 1)
        return {
            "implementation_reference": {"fixture": True},
            "rows": [{"fixture": True}],
            "artifacts": {},
        }

    ARCHIVE_C7.CORE.execute = fake_execute
    try:
        exact_identity = {
            "result_id": (
                "causal-discovery-braided-identity-sha256-" + _ZERO)}
        executed = ARCHIVE_C7._execute(
            exact_identity, CI.canonical_bytes(exact_identity),
            {**source, "logical": {"validated": True}})
    finally:
        ARCHIVE_C7.CORE.execute = original_execute
    assert set(captured["rows"][0]) == {
        "coordinates", "occurrence_id", "subject", "subject_raw",
        "sp2_kernel", "kernel_raw"}
    assert "logical" not in captured["rows"][0]
    assert captured["math_prefix"] == ARCHIVE_C7.MATH_PREFIX
    assert executed["source_identity"]["artifact_schema"] == (
        ARCHIVE_C7.IDENTITY.SCHEMA)

    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-c7-output-") as parent:
        fresh = os.path.join(parent, "fresh")
        assert ARCHIVE_C7._require_output(
            fresh, os.path.join(parent, "source"), {}) == Path(
                os.path.realpath(parent)) / "fresh"
        os.mkdir(fresh)
        _expect_rejected(lambda: ARCHIVE_C7._require_output(
            fresh, os.path.join(parent, "source"), {}))
    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-c7-overlap-") as parent:
        source = os.path.join(parent, "source")
        os.mkdir(source)
        nested = os.path.join(source, "nested")
        _expect_rejected(
            lambda: ARCHIVE_C7._require_output(nested, source, {}))

    source = Path(ARCHIVE_C7.__file__).read_text(encoding="utf-8")
    assert source.count("CORE.execute(") == 1
    for forbidden in (
            "supervise_scalar_fusion", "supervise_scalar_braiding",
            "verify_many", "resolve_braided_survivor_identity(",
            "solution_family_exhaustion_computed\": True",
            "family_quotient_computed\": True"):
        assert forbidden not in source
    print(
        "theory_factorized_braided_independent_c7_archive_test=PASS "
        "source_member=1 joint_c7=1 durable_roundtrip=true "
        "historical_source_bound=true authority=false")


if __name__ == "__main__":
    main()
