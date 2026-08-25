#!/usr/bin/env python3
"""Cheap and optional real controls for rank-eight group SP2 partitioning."""

from __future__ import annotations

import argparse
import contextlib
import copy
import io
from pathlib import Path
import tempfile

import jsonschema

import canonical_identity as CI
import category_l0_exact_sp2_identity_archive_core_candidate as CORE
import category_l0_rank8_group_rep_category_identity_candidate as CANDIDATE
import category_l0_rank8_group_rep_independent_c6_candidate as C6
import category_l0_rank8_group_rep_receipt_campaign_candidate as PRIMARY
import solver_verifier_causal_survivor_identity as IDENTITY
import solver_verifier_contract as CONTRACT


def _must_reject(action, label):
    try:
        action()
    except CANDIDATE.Rank8GroupRepCategoryIdentityRejected:
        return
    raise AssertionError(label)


def _reference(identity, schema, ordinal):
    return {
        "schema": CONTRACT.ARTIFACT_REFERENCE_SCHEMA,
        "artifact_id": identity,
        "artifact_schema": schema,
        "media_type": "application/json",
        "byte_count": ordinal,
        "sha256": "%064x" % ordinal,
    }


def _fixture():
    proposal_rows, _items, _references, _resolver = PRIMARY._source_state()
    based_ids = ["1" * 64, "2" * 64, "1" * 64]
    braided_ids = ["3" * 64, "4" * 64, "5" * 64]
    artifacts = {}
    rows = []
    ordinal = 1
    primary_reference = _reference(
        PRIMARY.ID_PREFIX + "6" * 64, PRIMARY.SCHEMA, ordinal)
    artifacts[primary_reference["artifact_id"]] = (primary_reference, b"p")
    ordinal += 1
    c6_reference = _reference(
        C6.ID_PREFIX + "7" * 64, C6.SCHEMA, ordinal)
    artifacts[c6_reference["artifact_id"]] = (c6_reference, b"c")
    ordinal += 1
    runtime_reference = _reference("runtime", CORE.RUNTIME.SCHEMA, ordinal)
    artifacts[runtime_reference["artifact_id"]] = (runtime_reference, b"r")
    ordinal += 1
    for index, proposal in enumerate(proposal_rows):
        subject = _reference(
            "subject-%d" % index, PRIMARY.SUBJECT_SCHEMA, ordinal)
        ordinal += 1
        primary = _reference(
            "primary-receipt-%d" % index,
            CONTRACT.RECEIPT_SCHEMA, ordinal)
        ordinal += 1
        independent = _reference(
            "independent-receipt-%d" % index,
            CONTRACT.RECEIPT_SCHEMA, ordinal)
        ordinal += 1
        kernel = _reference(
            CANDIDATE.KERNEL_PREFIX + "%064x" % ordinal,
            IDENTITY.KERNEL_SCHEMA, ordinal)
        ordinal += 1
        for reference, raw in (
                (subject, b"s"), (primary, b"p"),
                (independent, b"i"), (kernel, b"k")):
            artifacts[reference["artifact_id"]] = (reference, raw)
        coordinates = copy.deepcopy(proposal["coordinates"])
        rows.append({
            "coordinates": coordinates,
            "occurrence_id": "rank8-group-rep-%06d" % coordinates[
                "workload_ordinal"],
            "subject": subject,
            "primary_receipt": primary,
            "independent_c6_receipt": independent,
            "sp2_kernel": kernel,
            "fusion_category_identity_id": "SP2-sha256-" + "%064x" % (
                20 + index),
            "braided_category_identity_id": "SP2-sha256-" + braided_ids[index],
            "based_ring_identity_id": "BR2-sha256-" + based_ids[index],
            "based_ring_automorphism_order": index + 1,
            "identity_outcome": "PROVED",
        })
    execution = {
        "primary_reference": primary_reference,
        "c6_reference": c6_reference,
        "runtime_reference": runtime_reference,
        "diagnostics": {
            "n_domain_count": 3,
            "orbit_context_construction_count": 3,
            "braided_identity_evaluation_count": 3,
            "one_process_for_complete_batch": True,
            "n_context_reused_within_group": True,
            "local_category_algebra_recomputed": False,
            "pairwise_comparison_computed": False,
            "catalogue_loaded": False,
        },
        "rows": rows,
        "artifacts": artifacts,
    }
    primary_manifest = "closed-artifact-closure-manifest-sha256-" + "8" * 64
    c6_manifest = "closed-artifact-closure-manifest-sha256-" + "9" * 64
    return CANDIDATE._root_document(
        CANDIDATE._body(primary_manifest, c6_manifest, execution))


def _core_exception_controls():
    original_validate = CORE.validate_source_rows
    original_observe = CORE.RUNTIME.observe
    original_batch = CORE.IDENTITY._run_kernel_batch
    source = ({
        "occurrence_id": "focused-occurrence",
        "subject_raw": b"{}\n",
        "logical": {"R": {}},
    },)
    try:
        CORE.validate_source_rows = lambda _rows: source
        CORE.RUNTIME.observe = lambda *_args, **_kwargs: {}
        CORE.IDENTITY._run_kernel_batch = lambda *_args, **_kwargs: (
            (_ for _ in ()).throw(
                IDENTITY.CausalSurvivorIdentityDisagreement("focused")))
        try:
            CORE.execute((), {}, kernel_prefix="focused-")
        except CORE.ExactSP2IdentityArchiveCoreRejected:
            pass
        else:
            raise AssertionError("SP2 disagreement was classified unavailable")
        CORE.IDENTITY._run_kernel_batch = lambda *_args, **_kwargs: (
            (_ for _ in ()).throw(
                IDENTITY.CausalSurvivorIdentityUnavailable("focused")))
        try:
            CORE.execute((), {}, kernel_prefix="focused-")
        except CORE.ExactSP2IdentityArchiveCoreUnavailable:
            pass
        else:
            raise AssertionError("SP2 unavailable was classified rejected")
    finally:
        CORE.validate_source_rows = original_validate
        CORE.RUNTIME.observe = original_observe
        CORE.IDENTITY._run_kernel_batch = original_batch


def _cheap_controls():
    schema = CI.loads_exact_json(
        CANDIDATE._SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    root = _fixture()
    body = root["body"]
    assert CANDIDATE._schema_validator().is_valid(root)
    assert body["member_count"] == 3
    assert body["exact_n_domain_count"] == 3
    assert body["distinct_based_ring_identity_count"] == 2
    assert body["distinct_braided_category_identity_count"] == 3
    assert sorted(
        len(row["category_families"])
        for row in body["based_ring_partition"]) == [1, 2]
    assert [row["coordinates"]["category_family"] for row in body["rows"]] == [
        "Rep(D20)", "Rep(D26)", "Rep(Dic5)"]
    assert all(body[field] is False for field in CANDIDATE._FALSE_AUTHORITIES)
    assert len(body["artifact_index"]) == 15
    implementation = body["implementation"]
    assert len(implementation["source_bindings"]) == 17
    assert [row["path"] for row in implementation["source_bindings"]] == list(
        CANDIDATE._SOURCE_PATHS)
    for row in implementation["source_bindings"]:
        raw = (CANDIDATE._ROOT / row["path"]).read_bytes()
        assert row == {
            "path": row["path"],
            "byte_count": len(raw),
            "sha256": CANDIDATE._sha256(raw),
        }
    assert {
        row["artifact_schema"]
        for row in CANDIDATE._profile_registry().document["body"]["profiles"]
    } == {CANDIDATE.SCHEMA, *CANDIDATE._CHILD_SCHEMAS}

    changed = copy.deepcopy(root)
    changed["body"]["exact_n_domain_count"] = True
    _must_reject(
        lambda: CANDIDATE._validate_root(changed),
        "bool-as-int N-domain count survived")
    changed = copy.deepcopy(root)
    changed["body"]["category_identity_authority"] = True
    _must_reject(
        lambda: CANDIDATE._validate_root(changed),
        "identity authority survived")
    changed = copy.deepcopy(root)
    changed["body"]["artifact_index"].reverse()
    _must_reject(
        lambda: CANDIDATE._validate_root(changed),
        "noncanonical artifact index survived")

    progress = io.StringIO()
    with contextlib.redirect_stderr(progress):
        for phase in CANDIDATE._PROGRESS_PHASES:
            CANDIDATE._emit_progress(phase, "STARTED")
            CANDIDATE._emit_progress(phase, "RETURNED")
    events = [CI.loads_exact_json(line.removeprefix(
        CANDIDATE._PROGRESS_PREFIX)) for line in progress.getvalue().splitlines()]
    assert len(events) == 6
    assert [event["unit_ordinal"] for event in events] == [1, 1, 2, 2, 3, 3]
    assert all(event["unit_count"] == 3 for event in events)
    assert all(not any(event[field] for field in (
        "scientific_authority", "execution_authority",
        "resume_authority", "standalone_authority")) for event in events)

    class BrokenStderr:
        def write(self, _value):
            raise OSError("focused broken stderr")

        def flush(self):
            raise OSError("focused broken stderr")

    before = CI.canonical_bytes(root)
    with contextlib.redirect_stderr(BrokenStderr()):
        CANDIDATE._emit_progress("SP2_BATCH", "STARTED")
    assert CI.canonical_bytes(root) == before
    _core_exception_controls()

    repo_output = CANDIDATE._ROOT / ".focused-group-identity-must-not-exist"
    assert not repo_output.exists()
    _must_reject(
        lambda: CANDIDATE.run_real(
            "absent", "absent", "absent", "absent", repo_output),
        "output inside repository reached input reopen")
    with tempfile.TemporaryDirectory() as parent:
        primary = Path(parent) / "primary"
        c6 = Path(parent) / "c6"
        primary.mkdir()
        c6.mkdir()
        _must_reject(
            lambda: CANDIDATE._require_output(
                primary / "output", primary, c6, {}),
            "output inside primary archive survived")
        _must_reject(
            lambda: CANDIDATE._require_output(
                Path(parent) / "output", primary,
                Path(parent) / "output" / "future-c6", {}),
            "output containing future C6 archive survived")
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        assert CANDIDATE.main([]) == 0
    assert output.getvalue() == (
        "rank8 group category identity: UNRUN (explicit --run-real required)\n")
    print(
        "category_l0_rank8_group_rep_category_identity_candidate_test: PASS "
        "members=3 exact_n_domains=3 based_partition=2 "
        "braided_partition=3 sp2_batch=1 "
        "default_unrun=true authority=false")


def _archive_controls(primary_archive, primary_manifest,
                      c6_archive, c6_manifest, archive, manifest):
    result = CANDIDATE.reopen(
        primary_archive, primary_manifest, c6_archive, c6_manifest,
        archive, manifest)
    assert result["member_count"] == 3
    assert result["category_families"] == [
        "Rep(D20)", "Rep(D26)", "Rep(Dic5)"]
    assert 1 <= result["exact_n_domain_count"] <= 3
    assert 1 <= result["distinct_based_ring_identity_count"] <= 3
    assert 1 <= result["distinct_braided_category_identity_count"] <= 3
    assert result["public_durable_reopen_passed"] is True
    assert all(result[field] is False for field in CANDIDATE._FALSE_AUTHORITIES)


def _real_controls(primary_archive, primary_manifest, c6_archive, c6_manifest):
    with tempfile.TemporaryDirectory() as parent:
        archive = Path(parent) / "archive"
        result = CANDIDATE.run_real(
            primary_archive, primary_manifest, c6_archive, c6_manifest,
            archive)
        _archive_controls(
            primary_archive, primary_manifest, c6_archive, c6_manifest,
            archive, result["manifest_id"])


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--primary-archive")
    parser.add_argument("--primary-manifest")
    parser.add_argument("--c6-archive")
    parser.add_argument("--c6-manifest")
    parser.add_argument("--archive")
    parser.add_argument("--manifest")
    args = parser.parse_args(argv)
    _cheap_controls()
    required = (
        args.primary_archive, args.primary_manifest,
        args.c6_archive, args.c6_manifest)
    if args.run_real:
        if not all(required):
            parser.error("--run-real requires both input archives/manifests")
        _real_controls(*required)
    elif args.archive or args.manifest:
        if not all(required) or not args.archive or not args.manifest:
            parser.error("archive reopen requires all input and result paths")
        _archive_controls(*required, args.archive, args.manifest)
    else:
        print(
            "category_l0_rank8_group_rep_category_identity_candidate_test: "
            "PASS cheap; real=UNRUN")


if __name__ == "__main__":
    main()
