#!/usr/bin/env python3
"""Focused controls for pointed rank-eight independent C7 assurance."""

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
import category_l0_rank8_pointed_independent_c7_candidate as CANDIDATE


def _must_reject(action, label):
    try:
        action()
    except CANDIDATE.Rank8PointedIndependentC7Rejected:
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
    assert len(implementation["source_bindings"]) == 10
    for row in implementation["source_bindings"]:
        raw = (CANDIDATE._ROOT / row["path"]).read_bytes()
        assert row == {
            "path": row["path"],
            "byte_count": len(raw),
            "sha256": CANDIDATE._sha256(raw),
        }
    independent = CANDIDATE.C7_RECORD.implementation_document()
    assignments = CANDIDATE.C7_RECORD.implementation_assignments(independent)
    assert len(independent["body"]["components"]) == 43
    assert len(assignments) == 44
    assert len({row[0]["artifact_id"] for row in assignments}) == 44
    assert set(CANDIDATE._profile_registry()._profiles) == {
        CANDIDATE.SCHEMA, *CANDIDATE._CHILD_PROFILES}

    progress = io.StringIO()
    with contextlib.redirect_stderr(progress):
        CANDIDATE._emit_progress(
            "JOINT_C7", "STARTED", unit_id="rank8-pointed-ring-000007",
            unit_ordinal=1, unit_count=3)
    line = progress.getvalue()
    assert line.startswith(CANDIDATE._PROGRESS_PREFIX)
    event = CI.loads_exact_json(
        line[len(CANDIDATE._PROGRESS_PREFIX):].rstrip("\n"))
    assert event == {
        "schema": "scientific-operational-progress-event@v1-candidate",
        "lane": "rank8_pointed_independent_c7",
        "context": "CATEGORY_IDENTITY_ASSURANCE",
        "phase": "JOINT_C7",
        "unit_kind": "JOINT_F_R_REPLAY",
        "unit_id": "rank8-pointed-ring-000007",
        "unit_ordinal": 1,
        "unit_count": 3,
        "state": "STARTED",
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
        "standalone_authority": False,
    }

    class BrokenStderr:
        def write(self, _value):
            raise OSError("synthetic progress sink failure")

        def flush(self):
            raise OSError("synthetic progress sink failure")

    with contextlib.redirect_stderr(BrokenStderr()):
        assert CANDIDATE._emit_progress(
            "DURABLE_REOPEN", "RETURNED",
            unit_id="rank8-pointed-c7-archive",
            unit_ordinal=1, unit_count=1) is None

    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        assert CANDIDATE.main([]) == 0
    assert output.getvalue() == (
        "rank8 pointed independent C7: UNRUN "
        "(explicit --run-real required)\n")
    with tempfile.TemporaryDirectory() as parent:
        existing = Path(parent) / "existing"
        existing.mkdir()
        _must_reject(
            lambda: CANDIDATE.run_real(
                "absent", "absent", "absent", "absent",
                "absent", "absent", existing),
            "existing output reached source reopen")
        _must_reject(
            lambda: CANDIDATE.run_real(
                "absent", "absent", "absent", "absent",
                "absent", "absent", Path(parent) / "fresh"),
            "absent identity input reached C7")


def _archive_controls(primary_archive, primary_manifest,
                      c6_archive, c6_manifest,
                      identity_archive, identity_manifest,
                      archive, manifest):
    result = CANDIDATE.reopen(
        primary_archive, primary_manifest, c6_archive, c6_manifest,
        identity_archive, identity_manifest, archive, manifest)
    assert result["member_count"] == 3
    assert result["ring_ordinals"] == [7, 71, 89]
    assert result["based_ring_automorphism_orders"] == [168, 8, 4]
    assert result["joint_replay_count"] == 3
    assert result["invariant_candidate_count"] == 360
    assert result["all_independent_sp2_envelopes_agreed"] is True
    assert result["public_durable_reopen_passed"] is True
    assert all(result[field] is False for field in CANDIDATE._FALSE_AUTHORITIES)

    session = CANDIDATE.ARCHIVE.open_archive_session(
        CANDIDATE._profile_registry())
    resolved = session.load(str(Path(archive).absolute()), manifest)
    root = CANDIDATE._root_loader(
        resolved.artifact_bytes(resolved.root_ids[0]))
    assert len(root["body"]["artifact_index"]) == 54
    assert root["body"][
        "complete_independent_implementation_closure_retained"] is True
    assert root["body"]["independent_c7_assurance_established"] is True
    assert [row["fusion_category_identity_id"]
            for row in root["body"]["rows"]] == [
        "SP2-sha256-c7f5e1a2d7b76180fd1d158706d008c3ac35d72c64884d9d387cac5d3dda809b",
        "SP2-sha256-5c1804a18d1e620a290e70e273578f386bf90731c28c2d335914fe6e73763e57",
        "SP2-sha256-63aba8d5567180b47518121bd88fbdf23f3b7a5df5e6f79ce2ae4e6c89a6c408",
    ]
    changed = copy.deepcopy(root)
    changed["body"]["invariant_candidate_count"] = True
    assert not CANDIDATE._schema_validator().is_valid(changed)

    with tempfile.TemporaryDirectory() as parent:
        damaged = Path(parent) / "damaged"
        shutil.copytree(archive, damaged)
        victim = sorted((damaged / "objects").glob("*.bin"))[0]
        victim.write_bytes(victim.read_bytes() + b"tamper")
        _must_reject(
            lambda: CANDIDATE.reopen(
                primary_archive, primary_manifest, c6_archive, c6_manifest,
                identity_archive, identity_manifest, damaged, manifest),
            "tampered pointed C7 object survived reopen")
    print(
        "category_l0_rank8_pointed_independent_c7_candidate_test: PASS "
        "members=3 joint_F_R=3 candidates=360 durable_reopen=true")


def _real_controls(primary_archive, primary_manifest,
                   c6_archive, c6_manifest,
                   identity_archive, identity_manifest):
    with tempfile.TemporaryDirectory() as parent:
        archive = Path(parent) / "archive"
        result = CANDIDATE.run_real(
            primary_archive, primary_manifest, c6_archive, c6_manifest,
            identity_archive, identity_manifest, archive)
        _archive_controls(
            primary_archive, primary_manifest, c6_archive, c6_manifest,
            identity_archive, identity_manifest,
            archive, result["manifest_id"])


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--primary-archive")
    parser.add_argument("--primary-manifest")
    parser.add_argument("--c6-archive")
    parser.add_argument("--c6-manifest")
    parser.add_argument("--identity-archive")
    parser.add_argument("--identity-manifest")
    parser.add_argument("--archive")
    parser.add_argument("--manifest")
    args = parser.parse_args(argv)
    _cheap_controls()
    required = (
        args.primary_archive, args.primary_manifest,
        args.c6_archive, args.c6_manifest,
        args.identity_archive, args.identity_manifest)
    if args.run_real:
        if not all(required):
            parser.error("--run-real requires all input archives/manifests")
        _real_controls(*required)
    elif args.archive or args.manifest:
        if not all(required) or not args.archive or not args.manifest:
            parser.error("archive reopen requires all input and result paths")
        _archive_controls(*required, args.archive, args.manifest)
    else:
        print(
            "category_l0_rank8_pointed_independent_c7_candidate_test: "
            "PASS cheap; real=UNRUN")


if __name__ == "__main__":
    main()
