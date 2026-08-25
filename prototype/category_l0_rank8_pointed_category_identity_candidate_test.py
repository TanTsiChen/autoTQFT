#!/usr/bin/env python3
"""Focused controls for durable rank-eight pointed SP2 identities."""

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
import category_l0_rank8_pointed_category_identity_candidate as CANDIDATE


def _must_reject(action, label):
    try:
        action()
    except CANDIDATE.Rank8PointedCategoryIdentityRejected:
        return
    raise AssertionError(label)


def _cheap_controls():
    schema = CI.loads_exact_json(
        CANDIDATE._SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    implementation = CANDIDATE._implementation_reference()
    assert implementation["complete_transitive_source_closure_claimed"] is False
    assert [row["path"] for row in implementation["source_bindings"]] == list(
        CANDIDATE._SOURCE_PATHS)
    assert len(implementation["source_bindings"]) == 15
    for row in implementation["source_bindings"]:
        raw = (CANDIDATE._ROOT / row["path"]).read_bytes()
        assert row == {
            "path": row["path"],
            "byte_count": len(raw),
            "sha256": CANDIDATE._sha256(raw),
        }
    registry = CANDIDATE._profile_registry()
    assert {
        row["artifact_schema"]
        for row in registry.document["body"]["profiles"]
    } == {CANDIDATE.SCHEMA, *CANDIDATE._CHILD_SCHEMAS}
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        assert CANDIDATE.main([]) == 0
    assert output.getvalue() == (
        "rank8 pointed category identity: UNRUN "
        "(explicit --run-real required)\n")
    with tempfile.TemporaryDirectory() as parent:
        existing = Path(parent) / "existing"
        existing.mkdir()
        _must_reject(
            lambda: CANDIDATE.run_real(
                "absent", "absent", "absent", "absent", existing),
            "existing output reached input reopen")
        _must_reject(
            lambda: CANDIDATE.run_real(
                "absent", "absent", "absent", "absent",
                Path(parent) / "fresh"),
            "absent inputs reached SP2")


def _archive_controls(primary_archive, primary_manifest,
                      c6_archive, c6_manifest, archive, manifest):
    result = CANDIDATE.reopen(
        primary_archive, primary_manifest, c6_archive, c6_manifest,
        archive, manifest)
    assert result["member_count"] == 3
    assert result["workload_ordinals"] == [1, 2, 3]
    assert result["ring_ordinals"] == [7, 71, 89]
    assert result["based_ring_automorphism_orders"] == [168, 8, 4]
    assert result["braided_category_identity_ids"] == [
        "SP2-sha256-06c2a08c5b9df9bc2c88875f7f0638a25de6caa839bee2f3060bed3d3e0c221d",
        "SP2-sha256-715079437439f4a7deefbfc810343d9e86155589790d6257b90458baac83ae1a",
        "SP2-sha256-45b99160c0a6b4a9094d586c85db571bfe0c67df2b93d1d933dcd6ec7bab0b5d",
    ]
    assert result["pairwise_distinct_braided_category_identities"] is True
    assert result["public_durable_reopen_passed"] is True
    assert all(result[field] is False for field in CANDIDATE._FALSE_AUTHORITIES)

    session = CANDIDATE.ARCHIVE.open_archive_session(
        CANDIDATE._profile_registry())
    resolved = session.load(str(Path(archive).absolute()), manifest)
    root = CANDIDATE._root_loader(
        resolved.artifact_bytes(resolved.root_ids[0]))
    assert len(root["body"]["artifact_index"]) == 15
    assert [row["identity_outcome"] for row in root["body"]["rows"]] == [
        "PROVED", "PROVED", "PROVED"]
    assert [row["fusion_category_identity_id"]
            for row in root["body"]["rows"]] == [
        "SP2-sha256-c7f5e1a2d7b76180fd1d158706d008c3ac35d72c64884d9d387cac5d3dda809b",
        "SP2-sha256-5c1804a18d1e620a290e70e273578f386bf90731c28c2d335914fe6e73763e57",
        "SP2-sha256-63aba8d5567180b47518121bd88fbdf23f3b7a5df5e6f79ce2ae4e6c89a6c408",
    ]
    changed = copy.deepcopy(root)
    changed["body"]["kernel_process_launch_count"] = True
    assert not CANDIDATE._schema_validator().is_valid(changed)

    with tempfile.TemporaryDirectory() as parent:
        damaged = Path(parent) / "damaged"
        shutil.copytree(archive, damaged)
        victim = sorted((damaged / "objects").glob("*.bin"))[0]
        victim.write_bytes(victim.read_bytes() + b"tamper")
        _must_reject(
            lambda: CANDIDATE.reopen(
                primary_archive, primary_manifest, c6_archive, c6_manifest,
                damaged, manifest),
            "tampered pointed identity object survived reopen")
    print(
        "category_l0_rank8_pointed_category_identity_candidate_test: PASS "
        "members=3 exact_n_domains=3 sp2_batch=1 pairwise_distinct=true "
        "durable_reopen=true")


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
            "category_l0_rank8_pointed_category_identity_candidate_test: "
            "PASS cheap; real=UNRUN")


if __name__ == "__main__":
    main()
