#!/usr/bin/env python3
"""Cheap controls for the A1 level-7 rank-eight verification wrapper."""

from __future__ import annotations

import contextlib
import copy
import io
from pathlib import Path
import tempfile

import canonical_identity as CI
import category_l0_rank8_a1_level7_local_verification_candidate as VERIFY
import solver_verifier_contract as CONTRACT
import symmetry_a1_s1 as A1


def _must_reject(action, label):
    try:
        action()
    except VERIFY.Rank8A1Level7LocalVerificationRejected:
        return
    raise AssertionError(label)


def _reference(identity, schema, ordinal, media_type="application/json"):
    return {
        "schema": CONTRACT.ARTIFACT_REFERENCE_SCHEMA,
        "artifact_id": identity,
        "artifact_schema": schema,
        "media_type": media_type,
        "byte_count": ordinal,
        "sha256": "%064x" % ordinal,
    }


def _positive_differential():
    summary = {
        "scope": "single_exact_scalar_presentation",
        "fusion": {
            "status": "PROVED",
            "message": "all pentagon equations hold",
        },
        "braided": {
            "status": "PROVED",
            "message": "both hexagon equations hold",
        },
        "classification": {
            "status": "MTC_pseudounitary",
            "message": (
                "rank=8 e^{2πic/8}={a8: -0.258819 + 0.965926*im} "
                "pseudo_unitary=true; full unitarizability unresolved"),
        },
    }
    return {
        "schema": VERIFY.DIFFERENTIAL_SCHEMA,
        "level": 7,
        "candidate_activated": False,
        "verify_source_sha256": (
            "d6cc331b90a8495826a2568ace80f012166170a8109512ff299863b4a63a6be2"),
        "scheduler_qualification_id": (
            "symmetry-a1-fusion-path-scheduler-qualification-sha256:"
            "15a83b23400cc0800f9d013295188f9862effa9808fbe5dd52a958a971bacb0e"),
        "scheduler_qualification_sha256": (
            "14ab5aabef4b57f2b6d061ddd53f84b375d92e06aa32710222435dd827c47233"),
        "dense_full_verifier_invocation_count": 1,
        "path_candidate_invocation_count": 1,
        "dense_and_path_verdicts_exactly_equal": True,
        "first_failure_coordinate_and_message_equal": True,
        "dense_first_equation_failure": None,
        "path_first_equation_failure": None,
        "dense": copy.deepcopy(summary),
        "path_candidate": copy.deepcopy(summary),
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


def _source_fixture():
    primary = A1.generate_primary(7)
    primary_raw = CI.canonical_bytes(primary) + b"\n"
    scalar_raw = CI.canonical_bytes(primary["spec"]) + b"\n"
    differential_raw = CI.canonical_bytes(_positive_differential()) + b"\n"
    return (
        VERIFY._source_state_from_bytes(
            primary_raw, scalar_raw, differential_raw),
        primary_raw, scalar_raw, differential_raw)


def _root_fixture(source):
    coordinates = source["coordinates"]
    row = {
        "coordinates": coordinates,
        "subject": source["item"]["subject"],
        "receipt": _reference(
            "receipt-1", CONTRACT.RECEIPT_SCHEMA, 1),
        "outcome": "PROVED",
        "contract_outcome": "PROVED",
        "fusion_outcome": "PROVED",
        "braided_outcome": "PROVED",
    }
    body = {
        "implementation": VERIFY._implementation_reference(),
        "upstream": {
            "family_campaign_id": (
                "symmetry-a1-levels-5-13-resume-campaign-sha256:" + "1" * 64),
            "family_complete_id": (
                "symmetry-a1-levels-5-13-resume-complete-sha256:" + "2" * 64),
            "family_level7_receipt_id": (
                "symmetry-a1-levels-5-13-resume-member-sha256:" + "3" * 64),
            "differential_campaign_id": (
                "symmetry-a1-levels-5-13-path-differential-campaign-sha256:" +
                "4" * 64),
            "differential_complete_id": (
                "symmetry-a1-levels-5-13-path-differential-complete-sha256:" +
                "5" * 64),
            "differential_level7_receipt_id": (
                "symmetry-a1-levels-5-13-path-differential-member-sha256:" +
                "6" * 64),
            "both_public_durable_reopens_passed": True,
        },
        "source_artifacts": source["source_artifacts"],
        "coordinates": coordinates,
        "verification_profile": VERIFY.PROFILE,
        "shared_batch": _reference(
            "shared-batch",
            "scientific-local-verification-batch-kernel@v1-candidate", 7),
        "rows": [row],
        "artifact_index": [
            _reference(
                "artifact-%02d" % ordinal,
                "python-source@v1", ordinal, media_type="text/plain")
            for ordinal in range(1, 31)],
        "input_work_item_count": 45,
        "locally_verified_a1_member_count": 1,
        "remaining_general_realization_work_item_count": 44,
        "one_shared_verifier_process": True,
        "full_category_contract_fusion_braided_proved": True,
        "solver_invoked": False,
        "category_identity_minted": False,
        "general_search_denominator_changed": False,
        **dict(VERIFY._FALSE_AUTHORITIES),
    }
    return VERIFY._root_document(body)


def main():
    source, primary_raw, scalar_raw, differential_raw = _source_fixture()
    assert len(primary_raw) == 250613
    assert len(scalar_raw) == 249949
    assert source["coordinates"] == {
        "source": "A1_LEVEL_7",
        "level": 7,
        "workload_ordinal": 31,
        "ring_ordinal": 14,
        "route_id": (
            "category-l0-rank8-a1-level7-route-sha256-"
            "64fd56d9521fcf196508eed7227344f603bc890951d348a47aec19832243ea95"),
    }
    assert len(source["item"]["raw"]) == 249906
    assert source["item"]["subject"]["sha256"] == (
        "71c52a3adb03a63b22ff63b8a5c054ca767ce5008a90266c12c75972a537962d")
    assert set(source["source_artifacts"]) == {
        "family_primary", "differential_scalar",
        "differential_observation", "coordinate_transport"}
    assert set(source["resolver"]) == {
        row["artifact_id"] for row in source["source_artifacts"].values()}

    root = _root_fixture(source)
    assert VERIFY._validate_root(copy.deepcopy(root)) == root
    assert len(root["body"]["implementation"]["source_bindings"]) == 28
    assert len(root["body"]["artifact_index"]) == 30
    assert root["body"]["locally_verified_a1_member_count"] == 1
    assert root["body"]["remaining_general_realization_work_item_count"] == 44
    assert root["body"]["general_search_denominator_changed"] is False
    assert all(root["body"][name] is False for name in VERIFY._FALSE_AUTHORITIES)
    for binding in root["body"]["implementation"]["source_bindings"]:
        raw = (VERIFY._ROOT / binding["path"]).read_bytes()
        assert binding == {
            "path": binding["path"],
            "byte_count": len(raw),
            "sha256": VERIFY._sha256(raw),
        }

    changed_scalar = copy.deepcopy(A1.generate_primary(7)["spec"])
    changed_scalar["F"].pop(next(iter(changed_scalar["F"])))
    _must_reject(
        lambda: VERIFY._source_state_from_bytes(
            primary_raw, CI.canonical_bytes(changed_scalar) + b"\n",
            differential_raw),
        "changed differential scalar survived")
    invalid = _positive_differential()
    invalid["dense"]["fusion"] = {
        "status": "INPUT_INVALID", "message": "synthetic invalid"}
    invalid["path_candidate"] = copy.deepcopy(invalid["dense"])
    _must_reject(
        lambda: VERIFY._source_state_from_bytes(
            primary_raw, scalar_raw, CI.canonical_bytes(invalid) + b"\n"),
        "equal invalid dense/path observation survived")

    changed = copy.deepcopy(root)
    changed["body"]["remaining_general_realization_work_item_count"] = True
    _must_reject(
        lambda: VERIFY._validate_root(changed),
        "bool-as-int remaining denominator survived")
    changed = copy.deepcopy(root)
    changed["body"]["general_solver_skip_authority"] = True
    _must_reject(
        lambda: VERIFY._validate_root(changed),
        "solver-skip authority mutation survived")
    changed = copy.deepcopy(root)
    changed["body"]["artifact_index"].reverse()
    _must_reject(
        lambda: VERIFY._validate_root(changed),
        "noncanonical artifact index survived")

    progress = io.StringIO()
    with contextlib.redirect_stderr(progress):
        VERIFY._emit_progress("C4_C5_BATCH", "STARTED")
        VERIFY._emit_progress("C4_C5_BATCH", "RETURNED")
    events = [
        CI.loads_exact_json(line.removeprefix(
            VERIFY._PROGRESS_PREFIX).rstrip("\n"))
        for line in progress.getvalue().splitlines(keepends=True)]
    assert [event["state"] for event in events] == ["STARTED", "RETURNED"]
    assert all(event["unit_count"] == 3 for event in events)
    assert all(not any(event[name] for name in (
        "scientific_authority", "execution_authority",
        "resume_authority", "standalone_authority")) for event in events)

    with tempfile.TemporaryDirectory() as parent:
        existing = Path(parent) / "existing"
        existing.mkdir()
        _must_reject(
            lambda: VERIFY._require_fresh_output(existing, {}),
            "existing output survived")
        target = Path(parent) / "target"
        target.mkdir()
        link = Path(parent) / "link"
        link.symlink_to(target, target_is_directory=True)
        _must_reject(
            lambda: VERIFY._require_fresh_output(link, {}),
            "symlink output survived")

    assert A1.PRIMARY_SCHEMA in VERIFY._profile_registry()._profiles
    assert VERIFY.DIFFERENTIAL_SCHEMA in VERIFY._profile_registry()._profiles
    assert VERIFY.TRANSPORT.SCHEMA in VERIFY._profile_registry()._profiles
    print(
        "category_l0_rank8_a1_level7_local_verification_candidate_test: "
        "PASS level=7 workload=31 ring=14 local=1 remaining=44 authority=false")


if __name__ == "__main__":
    main()
