#!/usr/bin/env python3
"""Focused controls for the rank-eight pointed selected-scope partition."""

from __future__ import annotations

import contextlib
import copy
import io
from pathlib import Path
import tempfile

import canonical_identity as CI
import category_l0_rank8_pointed_selected_scope_candidate as SCOPE
import solver_verifier_contract as CONTRACT


def _must_reject(action, label):
    try:
        action()
    except SCOPE.Rank8PointedSelectedScopeRejected:
        return
    raise AssertionError(label)


def _math_reference(ordinal):
    raw = CI.canonical_bytes({"ordinal": ordinal})
    return CONTRACT.artifact_reference(
        SCOPE.C7_ASSURANCE.MATH_PREFIX + SCOPE._sha256(raw),
        SCOPE.C7_ASSURANCE.C7.MATH_SCHEMA, raw)


def _fake_c7():
    fusion = (
        "SP2-sha256-" + "1" * 64,
        "SP2-sha256-" + "2" * 64,
        "SP2-sha256-" + "3" * 64,
    )
    braided = (
        "SP2-sha256-" + "4" * 64,
        "SP2-sha256-" + "5" * 64,
        "SP2-sha256-" + "6" * 64,
    )
    rows = []
    for ordinal, ring in enumerate((7, 71, 89), 1):
        rows.append({
            "workload_ordinal": ordinal,
            "ring_ordinal": ring,
            "fusion_category_identity_id": fusion[ordinal - 1],
            "braided_category_identity_id": braided[ordinal - 1],
            "joint_c7_math": _math_reference(ordinal),
            "fusion_outcome": "PROVED",
            "braided_outcome": "PROVED",
        })
    root = {
        "assurance_id": SCOPE.C7_ASSURANCE.ID_PREFIX + "a" * 64,
        "body": {"rows": rows},
    }
    return root, CI.canonical_bytes(root)


def _cheap_controls():
    SCOPE._schema_validator()
    implementation = SCOPE._implementation_reference()
    assert implementation["complete_transitive_source_closure_claimed"] is False
    assert [row["path"] for row in implementation["source_bindings"]] == list(
        SCOPE._SOURCE_PATHS)
    for row in implementation["source_bindings"]:
        raw = (SCOPE._ROOT / row["path"]).read_bytes()
        assert row["byte_count"] == len(raw)
        assert row["sha256"] == SCOPE._sha256(raw)

    progress = io.StringIO()
    with contextlib.redirect_stderr(progress):
        SCOPE._emit_progress("SOURCE_C7_REOPEN", "STARTED")
    line = progress.getvalue()
    assert line.startswith(SCOPE._PROGRESS_PREFIX)
    event = CI.loads_exact_json(
        line[len(SCOPE._PROGRESS_PREFIX):].rstrip("\n"))
    assert event == {
        "schema": "scientific-operational-progress-event@v1-candidate",
        "lane": "rank8_pointed_selected_scope",
        "context": "SELECTED_SCOPE_PARTITION",
        "phase": "SOURCE_C7_REOPEN",
        "unit_kind": "SOURCE_C7_REOPEN",
        "unit_id": "rank8-pointed-selected-scope",
        "unit_ordinal": 1,
        "unit_count": 1,
        "state": "STARTED",
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
        "standalone_authority": False,
    }

    class BrokenStderr:
        def write(self, _value):
            raise OSError("synthetic selected-scope progress failure")

        def flush(self):
            raise OSError("synthetic selected-scope progress failure")

    with contextlib.redirect_stderr(BrokenStderr()):
        assert SCOPE._emit_progress("DURABLE_REOPEN", "RETURNED") is None

    construction, construction_raw = SCOPE._read_construction()
    c7_root, c7_raw = _fake_c7()
    root, artifacts = SCOPE._derive(
        "closed-artifact-closure-manifest-sha256-" + "b" * 64,
        c7_root, c7_raw, construction, construction_raw)
    assert SCOPE._root_loader(CI.canonical_bytes(root)) == root
    body = root["body"]
    assert body["input_realization_work_item_count"] == 45
    assert body["selected_construction_occurrence_count"] == 3
    assert body["selected_scope_class_count"] == 3
    assert body["remaining_general_realization_work_item_count"] == 42
    assert body["selected_scope_denominator_complete"] is True
    assert body["selected_scope_partition_established"] is True
    assert body["independent_c7_assurance_consumed"] is True
    assert body["external_database_lookup_performed"] is False
    assert len(body["rows"]) == 3
    assert len(body["pairwise_separations"]) == 3
    assert len(body["artifact_index"]) == 7
    assert len(artifacts) == 7
    assert [row["ring_ordinal"] for row in body["rows"]] == [7, 71, 89]
    assert [row["group_isomorphism_type"] for row in body["rows"]] == [
        "C2xC2xC2", "C4xC2", "C8"]
    assert all(row["exact_category_separation_established"] is True
               for row in body["pairwise_separations"])
    assert all(body[field] is False for field in SCOPE._FALSE_AUTHORITIES)

    for row in body["rows"]:
        raw = artifacts[row["selected_scope_class_id"]][1]
        member = SCOPE._member_loader(raw)
        assert member["member_id"] == row["selected_scope_class_id"]
        assert member["body"]["selected_scope_class_is_singleton"] is True
        assert member["body"][
            "exact_internal_construction_family_member"] is True
        assert all(member["body"][field] is False
                   for field in SCOPE._FALSE_AUTHORITIES)

    changed_count = copy.deepcopy(root)
    changed_count["body"]["selected_scope_class_count"] = True
    assert not SCOPE._schema_validator().is_valid(changed_count)

    changed_member = copy.deepcopy(c7_root)
    changed_member["body"]["rows"][0]["fusion_outcome"] = "DISPROVED"
    _must_reject(
        lambda: SCOPE._derive(
            "closed-artifact-closure-manifest-sha256-" + "b" * 64,
            changed_member, CI.canonical_bytes(changed_member),
            construction, construction_raw),
        "nonpositive C7 member entered selected scope")

    duplicate = copy.deepcopy(c7_root)
    duplicate["body"]["rows"][1]["fusion_category_identity_id"] = (
        duplicate["body"]["rows"][0]["fusion_category_identity_id"])
    _must_reject(
        lambda: SCOPE._derive(
            "closed-artifact-closure-manifest-sha256-" + "b" * 64,
            duplicate, CI.canonical_bytes(duplicate),
            construction, construction_raw),
        "duplicate fusion identity entered singleton partition")

    tampered = copy.deepcopy(root)
    tampered["body"]["rows"][0]["group_isomorphism_type"] = "C8"
    _must_reject(
        lambda: SCOPE._root_loader(CI.canonical_bytes(tampered)),
        "remint-free selected-scope tamper survived")

    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        assert SCOPE.main([]) == 0
    assert output.getvalue() == (
        "rank8 pointed selected scope: UNRUN "
        "(explicit --run-real required)\n")
    with tempfile.TemporaryDirectory() as parent:
        existing = Path(parent) / "existing"
        existing.mkdir()
        _must_reject(
            lambda: SCOPE.run_real(
                "absent", "absent", "absent", "absent",
                "absent", "absent", "absent", "absent", existing),
            "existing output reached selected-scope inputs")


def main():
    _cheap_controls()
    print(
        "category_l0_rank8_pointed_selected_scope_candidate_test: PASS "
        "selected=3 classes=3 outside=42 external=UNRUN")


if __name__ == "__main__":
    main()
