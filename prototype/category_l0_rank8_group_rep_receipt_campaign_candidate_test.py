#!/usr/bin/env python3
"""Cheap controls for the rank-eight group local-verification archive."""

from __future__ import annotations

import argparse
import contextlib
import copy
import io
from pathlib import Path
import tempfile

import canonical_identity as CI
import category_l0_exact_local_verification_archive_core_candidate as CORE
import category_l0_rank8_group_rep_proposals_candidate as GROUP
import category_l0_rank8_group_rep_receipt_campaign_candidate as VERIFY
import solver_verifier_contract as CONTRACT


def _must_reject(action, label):
    try:
        action()
    except VERIFY.Rank8GroupRepReceiptCampaignRejected:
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


def _fixture():
    implementation = VERIFY._implementation_reference()
    sources, items, _references, _resolver = VERIFY._source_state()
    rows = []
    for ordinal, item in enumerate(items, 1):
        rows.append({
            "coordinates": item["coordinates"],
            "subject": item["subject"],
            "receipt": _reference(
                "receipt-%d" % ordinal, CONTRACT.RECEIPT_SCHEMA, ordinal),
            "outcome": "PROVED",
            "contract_outcome": "PROVED",
            "fusion_outcome": "PROVED",
            "braided_outcome": "PROVED",
        })
    body = {
        "implementation": implementation,
        "source_proposals": list(sources),
        "verification_profile": VERIFY.PROFILE,
        "shared_batch": _reference(
            "shared-batch", "scientific-local-verification-batch-kernel@v1-candidate", 7),
        "rows": rows,
        "artifact_index": [
            _reference(
                "artifact-%02d" % ordinal,
                "python-source@v1",
                ordinal,
                media_type="text/plain")
            for ordinal in range(1, 34)
        ],
        "input_work_item_count": 45,
        "source_proposal_count": 3,
        "locally_verified_group_member_count": 3,
        "remaining_general_realization_work_item_count": 42,
        "one_shared_verifier_process": True,
        "every_member_contract_fusion_braided_proved": True,
        "solver_invoked": False,
        "category_identities_minted": False,
        "general_search_denominator_changed": False,
        **dict(VERIFY._FALSE_AUTHORITIES),
    }
    return VERIFY._root_document(body), items


def _cheap_controls():
    root, items = _fixture()
    assert root["body"]["input_work_item_count"] == 45
    assert root["body"]["locally_verified_group_member_count"] == 3
    assert root["body"]["remaining_general_realization_work_item_count"] == 42
    assert root["body"]["one_shared_verifier_process"] is True
    assert root["body"]["category_identities_minted"] is False
    assert root["body"]["general_search_denominator_changed"] is False
    assert all(root["body"][name] is False for name in VERIFY._FALSE_AUTHORITIES)
    assert [row["coordinates"]["category_family"] for row in root[
        "body"]["source_proposals"]] == list(GROUP._EXPECTED_ORDER)
    assert [row["coordinates"]["workload_ordinal"] for row in root[
        "body"]["source_proposals"]] == [11, 17, 12]
    assert [row["coordinates"]["ring_ordinal"] for row in root[
        "body"]["source_proposals"]] == [1, 34, 56]
    assert [(len(CORE._subject_loader(item["raw"])["N"]),
             len(CORE._subject_loader(item["raw"])["F"]),
             len(CORE._subject_loader(item["raw"])["R"]))
            for item in items] == [(88, 991, 73), (106, 1399, 91), (88, 991, 73)]

    implementation = root["body"]["implementation"]
    assert len(implementation["source_bindings"]) == 14
    for row in implementation["source_bindings"]:
        raw = (VERIFY._ROOT / row["path"]).read_bytes()
        assert row == {
            "path": row["path"],
            "byte_count": len(raw),
            "sha256": VERIFY._sha256(raw),
        }
    registry = VERIFY._profile_registry()
    assert GROUP.SCHEMA in registry._profiles
    assert VERIFY.SCHEMA in registry._profiles

    changed = copy.deepcopy(root)
    changed["body"]["locally_verified_group_member_count"] = True
    _must_reject(
        lambda: VERIFY._validate_root(changed),
        "bool-as-int local-verification count survived")
    changed = copy.deepcopy(root)
    changed["body"]["category_identity_authority"] = True
    _must_reject(
        lambda: VERIFY._validate_root(changed),
        "category identity authority mutation survived")
    changed = copy.deepcopy(root)
    changed["body"]["artifact_index"].reverse()
    _must_reject(
        lambda: VERIFY._validate_root(changed),
        "noncanonical artifact index survived")
    changed = copy.deepcopy(root)
    changed["verification_id"] = VERIFY.ID_PREFIX + "0" * 64
    _must_reject(
        lambda: VERIFY._validate_root(changed),
        "stale verification identity survived")

    progress = io.StringIO()
    with contextlib.redirect_stderr(progress):
        VERIFY._emit_progress("SHARED_C4_C5_BATCH", "STARTED")
        VERIFY._emit_progress("SHARED_C4_C5_BATCH", "RETURNED")
    events = [
        CI.loads_exact_json(line.removeprefix(
            VERIFY._PROGRESS_PREFIX).rstrip("\n"))
        for line in progress.getvalue().splitlines(keepends=True)
    ]
    assert [event["state"] for event in events] == ["STARTED", "RETURNED"]
    assert all(event["unit_count"] == 2 for event in events)
    assert all(not any(event[name] for name in (
        "scientific_authority", "execution_authority",
        "resume_authority", "standalone_authority")) for event in events)

    class BrokenStderr:
        def write(self, _value):
            raise OSError("focused broken stderr")

        def flush(self):
            raise OSError("focused broken stderr")

    before = CI.canonical_bytes(root)
    with contextlib.redirect_stderr(BrokenStderr()):
        VERIFY._emit_progress("PHYSICAL_ARCHIVE", "STARTED")
    assert CI.canonical_bytes(root) == before

    with tempfile.TemporaryDirectory() as parent:
        existing = Path(parent) / "existing"
        existing.mkdir()
        _must_reject(
            lambda: VERIFY.run_real(existing),
            "existing output reached the verifier")
        target = Path(parent) / "target"
        target.mkdir()
        link = Path(parent) / "link"
        link.symlink_to(target, target_is_directory=True)
        _must_reject(
            lambda: VERIFY.run_real(link),
            "symlink output reached the verifier")
        depot = Path(parent) / "depot"
        depot.mkdir()
        _must_reject(
            lambda: VERIFY.run_real(
                depot / "output", environment={"JULIA_DEPOT_PATH": str(depot)}),
            "output inside the Julia depot reached the verifier")
    repo_output = VERIFY._ROOT / ".focused-rank8-group-output-must-not-exist"
    assert not repo_output.exists()
    _must_reject(
        lambda: VERIFY.run_real(repo_output),
        "output inside the repository reached the verifier")

    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        assert VERIFY.main([]) == 0
    assert output.getvalue() == (
        "rank8 group local verification: UNRUN "
        "(explicit --run-real required)\n")
    print(
        "category_l0_rank8_group_rep_receipt_campaign_candidate_test: PASS "
        "proposals=3 shared_batch=1 C4_C5=3 denominator=45 remaining=42 "
        "default_unrun=true authority=false")


def _real_controls():
    with tempfile.TemporaryDirectory() as parent:
        output = Path(parent) / "archive"
        result = VERIFY.run_real(output)
        assert result["proved_member_count"] == 3
        assert result["category_families"] == list(GROUP._EXPECTED_ORDER)
        assert result["workload_ordinals"] == [11, 17, 12]
        assert result["ring_ordinals"] == [1, 34, 56]
        assert result["all_contract_fusion_braided_outcomes_proved"] is True
        assert result["public_durable_reopen_passed"] is True
        assert all(result[name] is False for name in VERIFY._FALSE_AUTHORITIES)
        assert VERIFY.reopen(output, result["manifest_id"]) == result
        resolved = VERIFY.ARCHIVE.open_archive_session(
            VERIFY._profile_registry()).load(
                str(output), result["manifest_id"])
        root = VERIFY._root_loader(
            resolved.artifact_bytes(result["verification_id"]))
        assert len(root["body"]["artifact_index"]) == 33
        assert root["body"]["one_shared_verifier_process"] is True
        assert len(result["receipt_ids"]) == 3
    print(
        "category_l0_rank8_group_rep_receipt_campaign_candidate_test: PASS "
        "real=true proposals=3 shared_batch=1 C4_C5=3 durable_reopen=true")


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    arguments = parser.parse_args(argv)
    _cheap_controls()
    if arguments.run_real:
        _real_controls()


if __name__ == "__main__":
    main()
