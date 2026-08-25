#!/usr/bin/env python3
"""Focused controls for rank-eight pointed independent C6 assurance."""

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
import category_l0_rank8_pointed_independent_c6_candidate as CANDIDATE
import solver_verifier_causal_family_independent_c6 as C6


def _must_reject(action, label):
    try:
        action()
    except CANDIDATE.Rank8PointedIndependentC6Rejected:
        return
    raise AssertionError(label)


def _cheap_controls():
    schema = CI.loads_exact_json(
        CANDIDATE._SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    implementation = CANDIDATE._implementation_reference()
    assert len(implementation["source_bindings"]) == 11
    assert [row["path"] for row in implementation["source_bindings"]] == list(
        CANDIDATE._SOURCE_PATHS)
    for row in implementation["source_bindings"]:
        raw = (CANDIDATE._ROOT / row["path"]).read_bytes()
        assert row == {
            "path": row["path"],
            "byte_count": len(raw),
            "sha256": CANDIDATE._sha256(raw),
        }
    plan = CANDIDATE._predicate_plan()
    assert [row["predicate_id"] for row in plan] == [
        "contract", "fusion_coherence", "braided_coherence"]
    assert plan[1]["depends_on"] == ["contract"]
    assert plan[2]["depends_on"] == ["fusion_coherence"]
    independent, _raw, independent_reference, _closure, _sources = (
        C6._implementation_snapshot())
    assert independent_reference["artifact_id"] == independent[
        "implementation_id"]
    assert independent["body"]["primary_verify_jl_imported"] is False
    assert all(not row["logical_name"].endswith("/Verify.jl")
               for row in independent["body"]["components"])

    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        assert CANDIDATE.main([]) == 0
    assert output.getvalue() == (
        "rank8 pointed independent C6: UNRUN "
        "(explicit --run-real required)\n")
    with tempfile.TemporaryDirectory() as parent:
        existing = Path(parent) / "existing"
        existing.mkdir()
        _must_reject(
            lambda: CANDIDATE.run_real(
                "absent-source", "absent-manifest", existing),
            "existing output reached source reopen")
        missing_output = Path(parent) / "missing-output"
        _must_reject(
            lambda: CANDIDATE.run_real(
                "absent-source", "absent-manifest", missing_output),
            "absent source reached independent Julia")


def _real_controls(source_archive, source_manifest_id):
    with tempfile.TemporaryDirectory() as parent:
        archive = Path(parent) / "archive"
        result = CANDIDATE.run_real(
            source_archive, source_manifest_id, archive)
        assert result["member_count"] == 3
        assert result["workload_ordinals"] == [1, 2, 3]
        assert result["ring_ordinals"] == [7, 71, 89]
        assert result["fusion_execution_count"] == 3
        assert result["braided_execution_count"] == 3
        assert result["every_primary_and_independent_outcome_proved"] is True
        assert result["independent_c6_assurance_established"] is True
        assert result["public_durable_reopen_passed"] is True
        assert all(
            result[name] is False for name in CANDIDATE._FALSE_AUTHORITIES)
        assert CANDIDATE.reopen(
            source_archive, source_manifest_id, archive,
            result["manifest_id"]) == result

        session = CANDIDATE.ARCHIVE.open_archive_session(
            CANDIDATE._profile_registry())
        resolved = session.load(str(archive), result["manifest_id"])
        root = CANDIDATE._root_loader(
            resolved.artifact_bytes(resolved.root_ids[0]))
        assert len(root["body"]["artifact_index"]) == 36
        assert [row["outcome"] for row in root["body"]["rows"]] == [
            "PROVED", "PROVED", "PROVED"]
        changed = copy.deepcopy(root)
        changed["body"]["fusion_execution_count"] = True
        assert not CANDIDATE._schema_validator().is_valid(changed)

        damaged = Path(parent) / "damaged"
        shutil.copytree(archive, damaged)
        victim = sorted((damaged / "objects").glob("*.bin"))[0]
        victim.write_bytes(victim.read_bytes() + b"tamper")
        _must_reject(
            lambda: CANDIDATE.reopen(
                source_archive, source_manifest_id, damaged,
                result["manifest_id"]),
            "tampered independent C6 object survived reopen")
    print(
        "category_l0_rank8_pointed_independent_c6_candidate_test: PASS "
        "members=3 fusion=3 braided=3 primary=PROVED independent=PROVED "
        "durable_reopen=true")


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--source-archive")
    parser.add_argument("--source-manifest-id")
    arguments = parser.parse_args(argv)
    _cheap_controls()
    if arguments.run_real:
        if not arguments.source_archive or not arguments.source_manifest_id:
            parser.error(
                "--run-real requires --source-archive and --source-manifest-id")
        _real_controls(arguments.source_archive, arguments.source_manifest_id)
    else:
        print(
            "category_l0_rank8_pointed_independent_c6_candidate_test: "
            "PASS cheap; real=UNRUN")


if __name__ == "__main__":
    main()
