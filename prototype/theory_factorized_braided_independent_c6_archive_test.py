#!/usr/bin/env python3
"""Cheap controls for the factorized survivor independent-C6 archive."""

from __future__ import annotations

import contextlib
import copy
import io
import os
from pathlib import Path
import shutil
import tempfile

import jsonschema

import canonical_identity as CI
import solver_verifier_contract as CONTRACT
import theory_factorized_braided_independent_c6_archive as ASSURE


def _must_reject(action, label):
    try:
        action()
    except ASSURE.FactorizedBraidedIndependentC6Rejected:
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


def _execution(outcome="PROVED"):
    source = _reference(
        ASSURE.PRIMARY.ID_PREFIX + "1" * 64,
        ASSURE.PRIMARY.SCHEMA, 1)
    implementation = _reference(
        "factorized-c6-implementation", ASSURE.C6.IMPLEMENTATION_SCHEMA, 2)
    runtime = _reference(
        "factorized-c6-runtime", ASSURE.CORE.RUNTIME.SCHEMA, 3)
    input_reference = _reference(
        "factorized-c6-input", ASSURE.C6.INPUT_SCHEMA, 4)
    kernel_reference = _reference(
        "factorized-c6-kernel", ASSURE.C6.KERNEL_SCHEMA, 5)
    subject = _reference(
        "factorized-subject", ASSURE.CORE.SUBJECT_SCHEMA, 6)
    primary_receipt = _reference(
        "factorized-primary-receipt", CONTRACT.RECEIPT_SCHEMA, 7)
    independent_receipt = _reference(
        "factorized-independent-receipt", CONTRACT.RECEIPT_SCHEMA, 8)
    references = (
        source, implementation, runtime, input_reference, kernel_reference,
        subject, primary_receipt, independent_receipt)
    return {
        "source_reference": source,
        "implementation_reference": implementation,
        "runtime_reference": runtime,
        "input_reference": input_reference,
        "kernel_reference": kernel_reference,
        "kernel": {
            "fusion_execution_count": 1,
            "braided_kernel_execution_count": 1,
        },
        "rows": [{
            "coordinates": {
                "campaign_id": "factorized-campaign",
                "candidate_record_id": "factorized-candidate",
                "source_identity_result_id": "factorized-identity",
            },
            "subject": subject,
            "primary_receipt": primary_receipt,
            "independent_receipt": independent_receipt,
            "fusion_outcome": outcome,
            "braided_outcome": outcome,
            "outcome": outcome,
        }],
        "artifacts": {
            row["artifact_id"]: (row, ("artifact-%d\n" % ordinal).encode())
            for ordinal, row in enumerate(references, 1)
        },
    }


def main():
    schema = CI.loads_exact_json(
        ASSURE._SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    validator = jsonschema.Draft202012Validator(schema)

    manifest_id = "closed-artifact-closure-manifest-sha256-" + "2" * 64
    root = ASSURE._root_document(ASSURE._body(manifest_id, _execution()))
    body = root["body"]
    assert validator.is_valid(root)
    assert ASSURE._validate_root(copy.deepcopy(root)) == root
    assert body["member_count"] == 1
    assert body["fusion_execution_count"] == 1
    assert body["braided_execution_count"] == 1
    assert body["source_verification_deep_reopened"] is True
    assert body["one_fresh_independent_process"] is True
    assert body["independent_c6_assurance_established"] is True
    assert all(body[field] is False for field in ASSURE._FALSE_AUTHORITIES)

    implementation = body["implementation"]
    assert len(implementation["source_bindings"]) == len(ASSURE._SOURCE_PATHS)
    assert [row["path"] for row in implementation["source_bindings"]] == list(
        ASSURE._SOURCE_PATHS)
    for row in implementation["source_bindings"]:
        raw = (ASSURE._ROOT / row["path"]).read_bytes()
        assert row == {
            "path": row["path"],
            "byte_count": len(raw),
            "sha256": ASSURE._sha256(raw),
        }
    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-c6-source-bound-") as parent:
        historical_repo = Path(parent) / "historical"
        source_paths = (
            set(ASSURE._SOURCE_PATHS) | set(ASSURE.C6._COMPONENT_FILES))
        for relative in sorted(source_paths):
            target = historical_repo / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ASSURE._ROOT / relative, target)
        changed_source = historical_repo / ASSURE._SOURCE_PATHS[0]
        changed_source.write_bytes(
            changed_source.read_bytes() + b"# focused historical wrapper\n")
        changed_component = (
            historical_repo / "prototype/theory_boundary_registry.json")
        registry_document = CI.loads_exact_json(
            changed_component.read_text(encoding="utf-8"))
        registry_document["focused_verdict_inert_metadata"] = {
            "purpose": "prove source-bound independent C6 replay",
        }
        changed_component.write_bytes(CI.canonical_bytes(registry_document))
        assert ASSURE._implementation_reference(
            historical_repo) != ASSURE._implementation_reference()
        historical_snapshot = ASSURE.C6._implementation_snapshot(
            historical_repo)
        current_snapshot = ASSURE.C6._implementation_snapshot()
        assert historical_snapshot[2] != current_snapshot[2]
        assert historical_snapshot[4][
            "prototype/theory_boundary_registry.json"] == (
                changed_component.read_bytes())
    registry = ASSURE._profile_registry()
    assert ASSURE.SCHEMA in registry._profiles
    assert ASSURE.PRIMARY.SCHEMA in registry._profiles
    assert ASSURE.CORE.SUBJECT_SCHEMA in registry._profiles

    changed = copy.deepcopy(root)
    changed["body"]["fusion_execution_count"] = True
    _must_reject(
        lambda: ASSURE._validate_root(changed),
        "bool-as-int execution count survived")
    changed = copy.deepcopy(root)
    changed["body"]["category_identity_authority"] = True
    _must_reject(
        lambda: ASSURE._validate_root(changed),
        "category identity authority survived")
    changed = copy.deepcopy(root)
    changed["body"]["artifact_index"].reverse()
    _must_reject(
        lambda: ASSURE._validate_root(changed),
        "noncanonical artifact index survived")
    changed = copy.deepcopy(root)
    changed["assurance_id"] = ASSURE.ID_PREFIX + "0" * 64
    _must_reject(
        lambda: ASSURE._validate_root(changed),
        "stale assurance identity survived")
    _must_reject(
        lambda: ASSURE._root_document(
            ASSURE._body(manifest_id, _execution("DISPROVED"))),
        "nonpositive independent outcome survived")

    progress = io.StringIO()
    with contextlib.redirect_stderr(progress):
        for phase in ASSURE._PROGRESS_PHASES:
            ASSURE._emit_progress(phase, "STARTED")
            ASSURE._emit_progress(phase, "RETURNED")
    events = [
        CI.loads_exact_json(line.removeprefix(
            ASSURE._PROGRESS_PREFIX).rstrip("\n"))
        for line in progress.getvalue().splitlines(keepends=True)
    ]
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
        ASSURE._emit_progress("INDEPENDENT_C6", "STARTED")
    assert CI.canonical_bytes(root) == before

    with tempfile.TemporaryDirectory() as parent:
        base = Path(parent)
        repository = base / "repository"
        repository.mkdir()
        discovery = base / "discovery"
        discovery.mkdir()
        source = base / "source"
        source.mkdir()
        output = base / "output"
        assert ASSURE._require_output(
            output, discovery, source, {}, repository) == output.resolve()
        _must_reject(
            lambda: ASSURE._require_output(
                source / "nested-output", discovery, source, {}, repository),
            "output inside primary archive survived")
        _must_reject(
            lambda: ASSURE.run_real(
                discovery, base, source, manifest_id, source,
                repo=repository, environment=dict(os.environ)),
            "existing output reached source reopen")

    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        assert ASSURE.main([]) == 0
    assert output.getvalue() == (
        "factorized braided independent C6: UNRUN "
        "(explicit --run-real required)\n")

    print(
        "theory_factorized_braided_independent_c6_archive_test=PASS "
        "source_member=1 fusion=1 braided=1 fresh_process=1 "
        "historical_source_bound=true default_unrun=true authority=false")


if __name__ == "__main__":
    main()
