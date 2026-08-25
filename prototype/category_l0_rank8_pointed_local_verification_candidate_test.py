#!/usr/bin/env python3
"""Focused controls for the rank-eight pointed verification closure."""

from __future__ import annotations

import argparse
import contextlib
import copy
import io
from pathlib import Path
import shutil
import tempfile

import jsonschema

import canonical_identity as CI
import category_l0_rank8_pointed_construction_candidate as CONSTRUCTION
import category_l0_rank8_pointed_local_verification_candidate as VERIFY


def _must_reject(action, label):
    try:
        action()
    except VERIFY.Rank8PointedLocalVerificationRejected:
        return
    raise AssertionError(label)


def _schema_validator():
    schema = CI.loads_exact_json(
        VERIFY._SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _cheap_controls():
    validator = _schema_validator()
    construction = CONSTRUCTION.build_construction()
    assert [row["workload_ordinal"] for row in construction["body"]["rows"]] == [
        1, 2, 3]
    assert [row["ring_ordinal"] for row in construction["body"]["rows"]] == [
        7, 71, 89]

    implementation = VERIFY._implementation_reference()
    assert len(implementation["source_bindings"]) == 14
    assert [row["path"] for row in implementation["source_bindings"]] == list(
        VERIFY._SOURCE_PATHS)
    for row in implementation["source_bindings"]:
        raw = (VERIFY._ROOT / row["path"]).read_bytes()
        assert row == {
            "path": row["path"],
            "byte_count": len(raw),
            "sha256": VERIFY._sha256(raw),
        }

    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        assert VERIFY.main([]) == 0
    assert output.getvalue() == (
        "rank8 pointed local verification: UNRUN "
        "(explicit --run-real required)\n")

    _must_reject(
        lambda: VERIFY._parse_json(b'{"b":2,"a":1}\n', "fixture"),
        "noncanonical JSON survived exact parser")
    _must_reject(
        lambda: VERIFY._subject_loader(CI.canonical_bytes(construction)),
        "construction wrapper survived scalar subject loader")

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

    fixture = {
        "schema": VERIFY.SCHEMA,
        "verification_id": VERIFY.ID_PREFIX + "0" * 64,
        "body": {
            "implementation": implementation,
            "construction": {
                "schema": "scientific-artifact-reference@v1",
                "artifact_id": "construction",
                "artifact_schema": CONSTRUCTION.SCHEMA,
                "media_type": "application/json",
                "byte_count": 0,
                "sha256": "0" * 64,
            },
            "verification_profile": VERIFY.PROFILE,
            "shared_batch": {
                "schema": "scientific-artifact-reference@v1",
                "artifact_id": "batch",
                "artifact_schema": "scientific-local-verification-batch-kernel@v1-candidate",
                "media_type": "application/json",
                "byte_count": 0,
                "sha256": "0" * 64,
            },
            "rows": [
                {
                    "workload_ordinal": ordinal,
                    "ring_ordinal": ring,
                    "subject": {
                        "schema": "scientific-artifact-reference@v1",
                        "artifact_id": "subject-%d" % ordinal,
                        "artifact_schema": VERIFY.SUBJECT_SCHEMA,
                        "media_type": "application/json",
                        "byte_count": 0,
                        "sha256": "0" * 64,
                    },
                    "receipt": {
                        "schema": "scientific-artifact-reference@v1",
                        "artifact_id": "receipt-%d" % ordinal,
                        "artifact_schema": "scientific-verification-receipt@v1-candidate",
                        "media_type": "application/json",
                        "byte_count": 0,
                        "sha256": "0" * 64,
                    },
                    "outcome": "PROVED",
                    "contract_outcome": "PROVED",
                    "fusion_outcome": "PROVED",
                    "braided_outcome": "PROVED",
                }
                for ordinal, ring in ((1, 7), (2, 71), (3, 89))
            ],
            "artifact_index": [
                {
                    "schema": "scientific-artifact-reference@v1",
                    "artifact_id": "artifact-%02d" % ordinal,
                    "artifact_schema": "python-source@v1",
                    "media_type": "text/plain",
                    "byte_count": 0,
                    "sha256": "0" * 64,
                }
                for ordinal in range(31)
            ],
            "input_work_item_count": 45,
            "constructed_member_count": 3,
            "proved_member_count": 3,
            "remaining_general_realization_work_item_count": 42,
            "one_shared_verifier_process": True,
            "every_constructed_member_contract_fusion_braided_proved": True,
            "solver_invoked": False,
            "independent_c6_executed": False,
            "independent_c7_executed": False,
            **dict(VERIFY._FALSE_AUTHORITIES),
        },
    }
    assert validator.is_valid(fixture)
    changed = copy.deepcopy(fixture)
    changed["body"]["proved_member_count"] = True
    assert not validator.is_valid(changed)


def _real_controls():
    with tempfile.TemporaryDirectory() as parent:
        archive = Path(parent) / "archive"
        result = VERIFY.run_real(archive)
        assert result["proved_member_count"] == 3
        assert result["workload_ordinals"] == [1, 2, 3]
        assert result["ring_ordinals"] == [7, 71, 89]
        assert result["all_contract_fusion_braided_outcomes_proved"] is True
        assert result["public_durable_reopen_passed"] is True
        assert all(result[name] is False for name in VERIFY._FALSE_AUTHORITIES)
        assert VERIFY.reopen(archive, result["manifest_id"]) == result

        regular_files = [
            path for path in archive.rglob("*") if path.is_file()]
        assert regular_files
        assert all(not path.is_symlink() for path in regular_files)
        damaged = Path(parent) / "damaged"
        shutil.copytree(archive, damaged)
        victim = sorted((damaged / "objects").glob("*.bin"))[0]
        victim.write_bytes(victim.read_bytes() + b"tamper")
        _must_reject(
            lambda: VERIFY.reopen(damaged, result["manifest_id"]),
            "tampered durable object survived public reopen")
    print(
        "category_l0_rank8_pointed_local_verification_candidate_test: PASS "
        "input=45 constructed=3 proved=3 remaining=42 shared_batch=1 "
        "contract=fusion=braided=PROVED durable_reopen=true")


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    arguments = parser.parse_args(argv)
    _cheap_controls()
    if arguments.run_real:
        _real_controls()
    else:
        print(
            "category_l0_rank8_pointed_local_verification_candidate_test: "
            "PASS cheap; real=UNRUN")


if __name__ == "__main__":
    main()
