#!/usr/bin/env python3
"""Cheap controls for rank-eight A1 level-7 SP2 identity."""

from __future__ import annotations

import contextlib
import copy
import io
from pathlib import Path
import tempfile

import canonical_identity as CI
import category_l0_exact_sp2_identity_archive_core_candidate as CORE
import category_l0_rank8_a1_level7_category_identity_candidate as IDENTITY
import category_l0_rank8_a1_level7_independent_c6_candidate as C6
import category_l0_rank8_a1_level7_local_verification_candidate as PRIMARY
import solver_verifier_causal_survivor_identity as SP2
import solver_verifier_contract as CONTRACT


def _must_reject(action, label):
    try:
        action()
    except IDENTITY.Rank8A1Level7CategoryIdentityRejected:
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


def _coordinates():
    return {
        "source": "A1_LEVEL_7",
        "level": 7,
        "workload_ordinal": 31,
        "ring_ordinal": 14,
        "route_id": (
            "category-l0-rank8-a1-level7-route-sha256-"
            "64fd56d9521fcf196508eed7227344f603bc890951d348a47aec19832243ea95"),
    }


def _fixture():
    artifacts = {}
    ordinal = 1
    primary = _reference(PRIMARY.ID_PREFIX + "1" * 64, PRIMARY.SCHEMA, ordinal)
    artifacts[primary["artifact_id"]] = (primary, b"p")
    ordinal += 1
    c6 = _reference(C6.ID_PREFIX + "2" * 64, C6.SCHEMA, ordinal)
    artifacts[c6["artifact_id"]] = (c6, b"c")
    ordinal += 1
    runtime = _reference("runtime", CORE.RUNTIME.SCHEMA, ordinal)
    artifacts[runtime["artifact_id"]] = (runtime, b"r")
    ordinal += 1
    subject = _reference("subject", PRIMARY.SUBJECT_SCHEMA, ordinal)
    artifacts[subject["artifact_id"]] = (subject, b"s")
    ordinal += 1
    primary_receipt = _reference(
        "primary-receipt", CONTRACT.RECEIPT_SCHEMA, ordinal)
    artifacts[primary_receipt["artifact_id"]] = (primary_receipt, b"p1")
    ordinal += 1
    independent_receipt = _reference(
        "independent-receipt", CONTRACT.RECEIPT_SCHEMA, ordinal)
    artifacts[independent_receipt["artifact_id"]] = (
        independent_receipt, b"i")
    ordinal += 1
    kernel = _reference(
        IDENTITY.KERNEL_PREFIX + "%064x" % ordinal,
        SP2.KERNEL_SCHEMA, ordinal)
    artifacts[kernel["artifact_id"]] = (kernel, b"k")
    row = {
        "coordinates": _coordinates(),
        "occurrence_id": "rank8-a1-level7-000031",
        "subject": subject,
        "primary_receipt": primary_receipt,
        "independent_c6_receipt": independent_receipt,
        "sp2_kernel": kernel,
        "fusion_category_identity_id": "SP2-sha256-" + "3" * 64,
        "braided_category_identity_id": "SP2-sha256-" + "4" * 64,
        "based_ring_identity_id": "BR2-sha256-" + "5" * 64,
        "based_ring_automorphism_order": 1,
        "identity_outcome": "PROVED",
    }
    execution = {
        "primary_reference": primary,
        "c6_reference": c6,
        "runtime_reference": runtime,
        "rows": [row],
        "artifacts": artifacts,
        "diagnostics": {
            "n_domain_count": 1,
            "braided_identity_evaluation_count": 1,
        },
    }
    primary_manifest = "closed-artifact-closure-manifest-sha256-" + "6" * 64
    c6_manifest = "closed-artifact-closure-manifest-sha256-" + "7" * 64
    return IDENTITY._root_document(
        IDENTITY._body(primary_manifest, c6_manifest, execution))


def main():
    root = _fixture()
    body = root["body"]
    assert IDENTITY._validate_root(copy.deepcopy(root)) == root
    assert body["member_count"] == 1
    assert body["exact_n_domain_count"] == 1
    assert body["kernel_process_launch_count"] == 1
    assert body["braided_identity_evaluation_count"] == 1
    assert body["rows"][0]["coordinates"] == _coordinates()
    assert body["based_ring_identity_id"] == body["rows"][0][
        "based_ring_identity_id"]
    assert body["braided_category_identity_id"] == body["rows"][0][
        "braided_category_identity_id"]
    assert len(body["artifact_index"]) == 7
    assert all(body[name] is False for name in IDENTITY._FALSE_AUTHORITIES)
    assert len(body["implementation"]["source_bindings"]) == 17
    for binding in body["implementation"]["source_bindings"]:
        raw = (IDENTITY._ROOT / binding["path"]).read_bytes()
        assert binding == {
            "path": binding["path"],
            "byte_count": len(raw),
            "sha256": IDENTITY._sha256(raw),
        }
    assert {
        row["artifact_schema"]
        for row in IDENTITY._profile_registry().document["body"]["profiles"]
    } == {IDENTITY.SCHEMA, *IDENTITY._CHILD_SCHEMAS}

    changed = copy.deepcopy(root)
    changed["body"]["exact_n_domain_count"] = True
    _must_reject(
        lambda: IDENTITY._validate_root(changed),
        "bool-as-int exact-N count survived")
    changed = copy.deepcopy(root)
    changed["body"]["category_identity_authority"] = True
    _must_reject(
        lambda: IDENTITY._validate_root(changed),
        "category identity authority survived")
    changed = copy.deepcopy(root)
    changed["body"]["artifact_index"].reverse()
    _must_reject(
        lambda: IDENTITY._validate_root(changed),
        "noncanonical artifact index survived")

    progress = io.StringIO()
    with contextlib.redirect_stderr(progress):
        for phase in IDENTITY._PROGRESS_PHASES:
            IDENTITY._emit_progress(phase, "STARTED")
            IDENTITY._emit_progress(phase, "RETURNED")
    events = [
        CI.loads_exact_json(line.removeprefix(IDENTITY._PROGRESS_PREFIX))
        for line in progress.getvalue().splitlines()]
    assert len(events) == 6
    assert [event["unit_ordinal"] for event in events] == [1, 1, 2, 2, 3, 3]
    assert all(event["unit_count"] == 3 for event in events)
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
        IDENTITY._emit_progress("SP2_BATCH", "STARTED")
    assert CI.canonical_bytes(root) == before

    repo_output = IDENTITY._ROOT / ".focused-rank8-a1-identity-must-not-exist"
    assert not repo_output.exists()
    _must_reject(
        lambda: IDENTITY.run_real(
            "absent", "absent", "absent", "absent", repo_output),
        "output inside repository reached input reopen")
    with tempfile.TemporaryDirectory() as parent:
        primary = Path(parent) / "primary"
        c6 = Path(parent) / "c6"
        primary.mkdir()
        c6.mkdir()
        _must_reject(
            lambda: IDENTITY._require_output(
                primary / "output", primary, c6, {}),
            "output inside primary archive survived")
        _must_reject(
            lambda: IDENTITY._require_output(
                Path(parent) / "output", primary,
                Path(parent) / "output" / "future-c6", {}),
            "output containing future C6 archive survived")

    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        assert IDENTITY.main([]) == 0
    assert stdout.getvalue() == (
        "rank8 A1 level7 category identity: UNRUN "
        "(explicit --run-real required)\n")
    print(
        "category_l0_rank8_a1_level7_category_identity_candidate_test: "
        "PASS members=1 exact_n=1 sp2=1 artifact_index=7 "
        "default_unrun=true authority=false")


if __name__ == "__main__":
    main()
