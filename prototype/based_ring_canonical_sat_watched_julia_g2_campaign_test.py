#!/usr/bin/env python3
"""Cheap 115-unit resume, topology, schema, and default-UNRUN controls."""

from __future__ import annotations

import contextlib
import copy
import io
import json
from pathlib import Path
import subprocess
import tempfile

import jsonschema

import based_ring_canonical_sat_watched_julia_g2_campaign as CAMPAIGN


def _expect_rejected(operation, label: str) -> None:
    try:
        operation()
    except (CAMPAIGN.WatchedJuliaG2Rejected,
            CAMPAIGN.WatchedJuliaG2Unavailable) as exc:
        return exc
    raise AssertionError(label + " was accepted")


def _corpus():
    members = []
    global_ordinal = 0
    for rank, count in enumerate(CAMPAIGN.GATE.EXPECTED_RANK_COUNTS, start=1):
        rings = []
        for _ordinal in range(1, count + 1):
            global_ordinal += 1
            rings.append({
                "N": [["1", "1", "1", global_ordinal]],
                "aut_order": global_ordinal,
            })
        members.append({"rank": rank, "rings": rings})
    assert global_ordinal == CAMPAIGN.RECORD_COUNT
    return {"rank_files": tuple(members)}


def _payload(rank, ring):
    ordinal = ring["N"][0][3]
    return {
        "labels": ["R%d_%03d" % (rank, ordinal)],
        "unit": "1",
        "N": ring["N"],
        "automorphism_order": ring["aut_order"],
    }


def _propose(labels, unit, fusion_tensor):
    payload = {
        "labels": list(labels),
        "unit": unit,
        "N": fusion_tensor,
        "automorphism_order": fusion_tensor[0][3],
    }
    certificate = {
        "canonical_payload": payload,
        "canonical_payload_sha256": CAMPAIGN._sha256(
            CAMPAIGN._canonical_bytes(payload)),
    }
    blobs = {
        name: (name + "\n").encode("ascii")
        for name in CAMPAIGN.GATE.EXPECTED_BLOB_NAMES
    }
    return certificate, blobs


def _runtime():
    row = {"path": "synthetic.py", "byte_count": 1, "sha256": "a" * 64}
    distributions = [
        {
            "distribution": distribution,
            "module": module,
            "version": version,
            "module_origin_relative_path": module + ".py",
            "module_origin_byte_count": 1,
            "module_origin_sha256": ("%x" % (index + 1)) * 64,
            "content_file_count": 1,
            "content_byte_count": 1,
            "content_tree_sha256": ("%x" % (index + 2)) * 64,
        }
        for index, (distribution, module, version) in enumerate(
            CAMPAIGN.PYTHON_DISTRIBUTIONS)
    ]
    return {
        "python": {
            "repository_root": "/synthetic/repository",
            "commit": "b" * 40,
            "runtime_fingerprint_sha256": "c" * 64,
            "module_files": [
                {**row, "path": "synthetic%d.py" % index}
                for index in range(4)
            ],
            "module_files_sha256": "d" * 64,
        },
        "python_dependencies": {
            "requirements_sha256": "1" * 64,
            "distributions": distributions,
            "content_fingerprint_sha256": "2" * 64,
        },
        "julia": {
            "version": "1.12.6",
            "executable_sha256": "e" * 64,
            "project": "prototype/jl",
            "project_sha256": "f" * 64,
            "manifest_sha256": "0" * 64,
            "single_depot": True,
            "threads": 1,
        },
    }


def _sources():
    return [
        {
            "path": relative,
            "byte_count": index + 1,
            "sha256": ("%x" % ((index % 15) + 1)) * 64,
        }
        for index, relative in enumerate(CAMPAIGN.SOURCE_RELATIVES)
    ]


def main() -> int:
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        assert CAMPAIGN.main([]) == 0
    assert output.getvalue().startswith("UNRUN:")

    dependencies = CAMPAIGN._python_dependencies_binding(CAMPAIGN.REPO)
    assert len(dependencies["distributions"]) == 9
    assert [
        row["distribution"] for row in dependencies["distributions"]
    ] == [row[0] for row in CAMPAIGN.PYTHON_DISTRIBUTIONS]
    assert dependencies == CAMPAIGN._python_dependencies_binding(CAMPAIGN.REPO)

    strict_julia = {"a": 1, "b": "x"}
    assert CAMPAIGN._parse_julia_output(
        CAMPAIGN._canonical_bytes(strict_julia) + b"\n") == strict_julia
    for hostile in (
            b'{"a":1,"a":1}\n', b'{"a":NaN}\n',
            b'{"a":1}\n{"b":2}\n', b'{"a":1}'):
        _expect_rejected(
            lambda raw=hostile: CAMPAIGN._parse_julia_output(raw),
            "hostile Julia JSON framing")

    public_arguments = {
        "repo": "/private/tmp/not-the-imported-repository",
        "expected_commit": "0" * 40,
        "output_dir": "/private/tmp/not-created-g2-campaign",
        "environment": {},
    }
    assert CAMPAIGN._require_callpoints_core.__defaults__ is None
    assert CAMPAIGN._require_callpoints_core.__kwdefaults__ is None
    for name, original, _code, _defaults, _kwdefaults in \
            CAMPAIGN._FROZEN_LOCAL_CALLPOINTS:
        entered = []
        setattr(
            CAMPAIGN, name,
            lambda *_args, marker=entered, **_kwargs: marker.append(True))
        try:
            _expect_rejected(
                lambda: CAMPAIGN.run_real(**public_arguments),
                "a replaced local callpoint " + name)
            assert entered == []
        finally:
            setattr(CAMPAIGN, name, original)
    original_keywords = dict(CAMPAIGN._run_real_impl.__kwdefaults__)
    CAMPAIGN._run_real_impl.__kwdefaults__["environment"] = {}
    try:
        _expect_rejected(
            lambda: CAMPAIGN.run_real(**public_arguments),
            "mutated public implementation defaults")
    finally:
        CAMPAIGN._run_real_impl.__kwdefaults__.clear()
        CAMPAIGN._run_real_impl.__kwdefaults__.update(original_keywords)
    for owner, name, original in CAMPAIGN._FROZEN_EXTERNAL_CALLPOINTS:
        entered = []
        setattr(
            owner, name,
            lambda *_args, marker=entered, **_kwargs: marker.append(True))
        try:
            _expect_rejected(
                lambda: CAMPAIGN.run_real(**public_arguments),
                "a replaced external callpoint " + name)
            assert entered == []
        finally:
            setattr(owner, name, original)
    original_count = CAMPAIGN.RECORD_COUNT
    CAMPAIGN.RECORD_COUNT = 114
    try:
        _expect_rejected(
            lambda: CAMPAIGN.run_real(**public_arguments),
            "a replaced protocol constant")
    finally:
        CAMPAIGN.RECORD_COUNT = original_count
    forged_guard_entered = []
    original_guard = CAMPAIGN._require_callpoints_core
    CAMPAIGN._require_callpoints_core = lambda: forged_guard_entered.append(True)
    try:
        _expect_rejected(
            lambda: CAMPAIGN.run_real(**public_arguments),
            "a replaced public guard binding")
        assert forged_guard_entered == []
    finally:
        CAMPAIGN._require_callpoints_core = original_guard

    with tempfile.TemporaryDirectory(
            prefix="autotqft-watched-g2-git-test-",
            dir="/private/tmp") as temporary:
        repository = Path(temporary) / "repo"
        repository.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=repository, check=True)
        (repository / "tracked.txt").write_text("tracked\n", encoding="utf-8")
        subprocess.run(["git", "add", "tracked.txt"], cwd=repository,
                       check=True)
        subprocess.run(
            ["git", "-c", "user.name=Test", "-c",
             "user.email=test@example.invalid", "commit", "-qm", "base"],
            cwd=repository, check=True)
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=repository, check=True,
            stdout=subprocess.PIPE, text=True).stdout.strip()
        _expect_rejected(
            lambda: CAMPAIGN._require_clean_commit(repository, commit),
            "an attached clean branch")
        subprocess.run(
            ["git", "checkout", "--detach", "-q", commit],
            cwd=repository, check=True)
        CAMPAIGN._require_clean_commit(repository, commit)

    corpus = _corpus()
    original_payload = CAMPAIGN.GATE._PRODUCTION_RELEASED_PAYLOAD
    original_propose = CAMPAIGN.GATE._PRODUCTION_PROPOSE
    original_compatibility = CAMPAIGN.GATE._PRODUCTION_COMPATIBILITY_VALIDATE
    original_watched = CAMPAIGN.GATE._PRODUCTION_WATCHED_VALIDATE
    CAMPAIGN.GATE._PRODUCTION_RELEASED_PAYLOAD = _payload
    CAMPAIGN.GATE._PRODUCTION_PROPOSE = _propose
    CAMPAIGN.GATE._PRODUCTION_COMPATIBILITY_VALIDATE = (
        lambda certificate, _blobs: copy.deepcopy(certificate))
    CAMPAIGN.GATE._PRODUCTION_WATCHED_VALIDATE = (
        lambda certificate, _blobs: copy.deepcopy(certificate))
    try:
        plan = CAMPAIGN._plan(
            "b" * 40, _sources(), _runtime(), corpus, "SYNTHETIC")
        CAMPAIGN._validate_schema(plan)
        assert len(plan["body"]["ring_units"]) == 115
        assert [
            row["global_ordinal"]
            for row in plan["body"]["ring_units"]
        ] == list(range(1, 116))
        assert [
            row["record_locator"]
            for row in plan["body"]["ring_units"]
        ][:4] == ["R1_001", "R2_001", "R2_002", "R3_001"]
        assert plan["body"]["resume_policy"] == {
            "unit": "one_complete_released_ring",
            "same_campaign_only": True,
            "incomplete_ring_recomputed_from_start": True,
            "result_only_finalization_reopened_without_ring_execution": True,
            "cross_version_reuse": False,
            "completed_campaign_is_resume_root": False,
        }
        assert not any(plan["body"]["authorities"].values())

        calls = {"julia": [], "failure_ordinal": 4}

        def fake_julia(_repo, _environment, certificate_path, _blob_directory):
            certificate = CAMPAIGN._loads(certificate_path.read_bytes())
            ordinal = certificate["canonical_payload"]["N"][0][3]
            calls["julia"].append(ordinal)
            if ordinal == calls["failure_ordinal"]:
                raise CAMPAIGN.WatchedJuliaG2Unavailable(
                    "synthetic interrupted ring")
            return ({
                "schema":
                    "based-ring-canonicalization-certificate-replay@proposal-v1",
                "certificate_replayed": True,
                "canonical_payload_sha256":
                    certificate["canonical_payload_sha256"],
                "lex_minimality_drup_replayed": True,
                "minimizer_completeness_drup_replayed": True,
                "automorphism_order": ordinal,
            }, b"")

        with tempfile.TemporaryDirectory(
                prefix="autotqft-watched-julia-g2-test-",
                dir="/private/tmp") as temporary:
            root = CAMPAIGN._prepare_root(Path(temporary) / "campaign", plan)
            progress = io.StringIO()
            with contextlib.redirect_stderr(progress):
                interrupted_error = _expect_rejected(
                    lambda: CAMPAIGN._execute_units(
                        root, Path(temporary), {}, plan, corpus, fake_julia),
                    "an interrupted synthetic ring")
            assert not (root / CAMPAIGN.RESULT_FILE).exists()
            assert not (root / CAMPAIGN.COMPLETE_FILE).exists()
            completed_names = sorted([
                path.name for path in (root / CAMPAIGN.RINGS_DIRECTORY).iterdir()
                if (path / CAMPAIGN.RING_COMPLETE_FILE).is_file()
            ])
            assert completed_names == [
                "R1_001", "R2_001", "R2_002"], (
                    completed_names, calls["julia"], interrupted_error)
            incomplete = root / CAMPAIGN.RINGS_DIRECTORY / "R3_001"
            assert incomplete.is_dir()
            assert not (incomplete / CAMPAIGN.RING_COMPLETE_FILE).exists()
            assert calls["julia"] == [1, 2, 3, 4]

            extra = root / CAMPAIGN.RINGS_DIRECTORY / "R9_999"
            extra.mkdir()
            _expect_rejected(
                lambda: CAMPAIGN._prepare_root(root, plan),
                "an unexpected resume ring directory")
            extra.rmdir()

            before_resume = len(calls["julia"])
            calls["failure_ordinal"] = None
            with contextlib.redirect_stderr(progress):
                rows = CAMPAIGN._execute_units(
                    root, Path(temporary), {}, plan, corpus, fake_julia)
            assert len(calls["julia"]) - before_resume == 112
            assert calls["julia"][before_resume:] == list(range(4, 116))
            assert len(rows) == 115
            assert len({row["ring_result_id"] for row in rows}) == 115
            result_path = root / CAMPAIGN.RESULT_FILE
            incomplete_result = result_path.with_name(
                "." + CAMPAIGN.RESULT_FILE + ".incomplete")
            CAMPAIGN._write_new(incomplete_result, b"partial")
            assert CAMPAIGN._prepare_root(root, plan) == root
            assert not incomplete_result.exists()
            prepublished_result = CAMPAIGN._result(plan, rows)
            CAMPAIGN._write_json_atomic_new(
                result_path, prepublished_result)
            assert not (root / CAMPAIGN.COMPLETE_FILE).exists()
            assert CAMPAIGN._prepare_root(root, plan) == root
            CAMPAIGN._publish_final(root, plan, rows)
            result, result_raw = CAMPAIGN._load_json(
                root / CAMPAIGN.RESULT_FILE)
            complete, _complete_raw = CAMPAIGN._load_json(
                root / CAMPAIGN.COMPLETE_FILE)
            assert result == CAMPAIGN._result(plan, rows)
            assert complete == CAMPAIGN._complete(result, result_raw)
            assert not any(result["body"]["authorities"].values())
            assert result["body"]["production_switch_performed"] is False
            assert progress.getvalue().count('"state":"STARTED"') == 116
            assert progress.getvalue().count('"state":"RETURNED"') == 115
            _expect_rejected(
                lambda: CAMPAIGN._prepare_root(root, plan),
                "a completed campaign resume")

            extra = root / CAMPAIGN.RINGS_DIRECTORY / "R9_999"
            extra.mkdir()
            _expect_rejected(
                lambda: CAMPAIGN._require_ring_directory_topology(
                    root, plan, complete=True),
                "an unexpected completed ring directory")
            extra.rmdir()

            ring = root / CAMPAIGN.RINGS_DIRECTORY / "R1_001"
            blob = ring / CAMPAIGN.BLOBS_DIRECTORY / \
                CAMPAIGN.GATE.EXPECTED_BLOB_NAMES[0]
            original_blob = blob.read_bytes()
            blob.write_bytes(original_blob + b"tamper")
            _expect_rejected(
                lambda: CAMPAIGN._reopen_ring(
                    root, plan, plan["body"]["ring_units"][0]),
                "a tampered completed proof blob")
            blob.write_bytes(original_blob)

        boolean_plan = copy.deepcopy(plan)
        boolean_plan["body"]["ring_units"][0]["global_ordinal"] = True
        try:
            CAMPAIGN._validate_schema(boolean_plan)
        except CAMPAIGN.WatchedJuliaG2Rejected:
            pass
        else:
            raise AssertionError("strict schema accepted bool as integer")

        duplicate_schema = json.loads(
            CAMPAIGN._SCHEMA_RAW.decode("utf-8"),
            object_pairs_hook=lambda pairs: pairs)
        assert duplicate_schema
        jsonschema.Draft202012Validator.check_schema(
            CAMPAIGN._SCHEMA_DOCUMENT)
    finally:
        CAMPAIGN.GATE._PRODUCTION_RELEASED_PAYLOAD = original_payload
        CAMPAIGN.GATE._PRODUCTION_PROPOSE = original_propose
        CAMPAIGN.GATE._PRODUCTION_COMPATIBILITY_VALIDATE = original_compatibility
        CAMPAIGN.GATE._PRODUCTION_WATCHED_VALIDATE = original_watched

    print(
        "based_ring_canonical_sat_watched_julia_g2_campaign_test=PASS "
        "rings=115 reused=3 recomputed=112 incomplete_unit=1 "
        "julia_real=0 production_switch=false authorities=false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
