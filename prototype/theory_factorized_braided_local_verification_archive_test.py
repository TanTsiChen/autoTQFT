#!/usr/bin/env python3
"""Cheap controls for the factorized survivor local-verification archive."""

from __future__ import annotations

import contextlib
import copy
import io
from pathlib import Path
import tempfile

import jsonschema

import canonical_identity as CI
import solver_verifier_contract as CONTRACT
import theory_factorized_braided_local_verification_archive as VERIFY


def _must_reject(action, label):
    try:
        action()
    except VERIFY.FactorizedBraidedLocalVerificationRejected:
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
    identity = _reference(
        "factorized-identity", VERIFY.SOURCE.IDENTITY.SCHEMA, 1)
    subject = _reference(
        "factorized-subject", VERIFY.CORE.SUBJECT_SCHEMA, 2)
    receipt = _reference(
        "factorized-receipt", CONTRACT.RECEIPT_SCHEMA, 3)
    batch = _reference(
        "factorized-batch", VERIFY.BATCH.BATCH_SCHEMA, 4)
    references = [
        identity,
        subject,
        receipt,
        batch,
        _reference(
            "factorized-kernel", VERIFY.CORE.OBJECT.KERNEL_SCHEMA, 5),
    ]
    rows = [{
        "coordinates": {
            "campaign_id": "factorized-campaign",
            "candidate_record_id": "factorized-candidate",
            "source_identity_result_id": identity["artifact_id"],
        },
        "subject": subject,
        "receipt": receipt,
        "outcome": "PROVED",
        "contract_outcome": "PROVED",
        "fusion_outcome": "PROVED",
        "braided_outcome": "PROVED",
    }]
    return VERIFY._root_document(
        VERIFY._body(identity, rows, {row["artifact_id"]: row
                                      for row in references}, batch))


def main():
    schema = CI.loads_exact_json(
        VERIFY._SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    validator = jsonschema.Draft202012Validator(schema)

    root = _fixture()
    assert validator.is_valid(root)
    assert VERIFY._validate_root(copy.deepcopy(root)) == root
    assert root["body"]["member_count"] == 1
    assert root["body"]["verifier_process_count"] == 1
    assert root["body"]["source_identity_deep_reopened"] is True
    assert all(root["body"][field] is False
               for field in VERIFY._FALSE_AUTHORITIES)

    changed = copy.deepcopy(root)
    changed["body"]["member_count"] = True
    _must_reject(
        lambda: VERIFY._validate_root(changed),
        "bool-as-int member count survived")
    changed = copy.deepcopy(root)
    changed["body"]["scientific_authority"] = True
    _must_reject(
        lambda: VERIFY._validate_root(changed),
        "scientific authority mutation survived")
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

    implementation = root["body"]["implementation"]
    assert len(implementation["source_bindings"]) == len(VERIFY._SOURCE_PATHS)
    assert [row["path"] for row in implementation["source_bindings"]] == list(
        VERIFY._SOURCE_PATHS)
    for row in implementation["source_bindings"]:
        raw = (VERIFY._ROOT / row["path"]).read_bytes()
        assert row == {
            "path": row["path"],
            "byte_count": len(raw),
            "sha256": VERIFY._sha256(raw),
        }

    fake_identity = {
        "result_id": "factorized-identity-result",
        "campaign_id": "factorized-campaign",
        "candidate_record_id": "factorized-candidate",
    }
    fake_raw = CI.canonical_bytes(fake_identity)
    fake_subject_raw = CI.canonical_bytes({"schema": "spec@v3"})
    fake_subject = CONTRACT.artifact_reference(
        "factorized-subject", VERIFY.CORE.SUBJECT_SCHEMA, fake_subject_raw)
    fake_reopened = {
        "identity": fake_identity,
        "identity_raw": fake_raw,
        "subject": fake_subject,
        "subject_raw": fake_subject_raw,
        "survivor": {},
        "kernel": {},
        "kernel_raw": b"{}\n",
    }
    original_reopen = VERIFY.SOURCE.reopen
    entered = []

    def fake_reopen(discovery, source, *, repo):
        entered.append((discovery, source, repo))
        return fake_reopened

    VERIFY.SOURCE.reopen = fake_reopen
    try:
        reopened, identity_reference, item = VERIFY._source_state(
            "/discovery", "/source", "/repo")
    finally:
        VERIFY.SOURCE.reopen = original_reopen
    assert entered == [("/discovery", "/source", "/repo")]
    assert reopened == fake_reopened
    assert identity_reference == CONTRACT.artifact_reference(
        fake_identity["result_id"], VERIFY.SOURCE.IDENTITY.SCHEMA, fake_raw)
    assert item == {
        "coordinates": {
            "campaign_id": "factorized-campaign",
            "candidate_record_id": "factorized-candidate",
            "source_identity_result_id": "factorized-identity-result",
        },
        "subject": fake_subject,
        "raw": fake_subject_raw,
    }

    progress = io.StringIO()
    with contextlib.redirect_stderr(progress):
        for phase in VERIFY._PHASES:
            VERIFY._emit_progress(phase, "STARTED")
            VERIFY._emit_progress(phase, "RETURNED")
    events = [
        CI.loads_exact_json(line.removeprefix(
            VERIFY._PROGRESS_PREFIX).rstrip("\n"))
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
        VERIFY._emit_progress("SHARED_C4_C5_BATCH", "STARTED")
    assert CI.canonical_bytes(root) == before

    with tempfile.TemporaryDirectory() as parent:
        existing = Path(parent) / "existing"
        existing.mkdir()
        _must_reject(
            lambda: VERIFY.run_real(
                "/discovery", "/source", existing,
                environment=dict(VERIFY.os.environ)),
            "existing output reached the verifier")

    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        assert VERIFY.main([]) == 0
    assert output.getvalue() == (
        "factorized braided local verification: UNRUN "
        "(explicit --run-real required)\n")

    print(
        "theory_factorized_braided_local_verification_archive_test=PASS "
        "source_reopen=1 member=1 shared_batch=1 C4_C5=1 "
        "durable_candidate=true authority=false default_unrun=true")


if __name__ == "__main__":
    main()
