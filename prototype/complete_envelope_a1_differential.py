"""End-to-end scoped differential for the frozen and current A1 paths.

The legacy child process reloads the captured complete envelope, compares its
entire canonical byte stream, and extracts the exact N/F/R claim projection
from that same in-memory assembly.  The parent then constructs and verifies
the current A1 level-1 presentation, checks the shared scientific
propositions, and only afterward closes, freshly replays, and durably archives
the current Runtime-bound receipt graph.

The result establishes scoped agreement only.  It is neither an independent
implementation, a total successor-semantic equivalence, nor a category census.
"""

import argparse
from functools import lru_cache
import hashlib
import json
import os
import subprocess
import sys

import jsonschema

import canonical_identity as CI
import complete_envelope_a1_fresh_replay as LEGACY_FRESH
import complete_envelope_a1_oracle_capture as CAPTURE
import complete_envelope_a1_scientific_crosswalk as CROSSWALK


LEGACY_CHILD_SCHEMA = (
    "complete-envelope-a1-legacy-replay-projection@v1-candidate")
RESULT_SCHEMA = "complete-envelope-a1-differential@v1-candidate"
RESULT_NAME = "differential.json"
CURRENT_ARCHIVE_NAME = "current-runtime-archive"
CURRENT_QUARANTINE_NAME = "current-runtime-quarantine"
COMMON_SCOPE = "a1-level-1-exact-nfr-and-local-coherence-only"

_LEGACY_PREFIX = "complete-envelope-a1-legacy-replay-sha256-"
_LEGACY_TAG = "autotqft-complete-envelope-a1-legacy-replay@v1"
_RESULT_PREFIX = "complete-envelope-a1-differential-sha256-"
_RESULT_TAG = "autotqft-complete-envelope-a1-differential@v1"
_HERE = os.path.dirname(os.path.abspath(__file__))
_RESULT_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "complete_envelope_a1_differential_v1_candidate.schema.json")
_CHILD_TOKEN = object()


class A1DifferentialRejected(RuntimeError):
    """The frozen/current A1 evidence did not establish scoped agreement."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _content_id(prefix, tag, body):
    return prefix + _sha256(CI.canonical_bytes([tag, body]))


@lru_cache(maxsize=1)
def _result_schema_validator():
    with open(_RESULT_SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _capture_context(capture_directory):
    capture_directory = os.path.abspath(os.fspath(capture_directory))
    summary = LEGACY_FRESH.load_summary(capture_directory)
    raw = LEGACY_FRESH._regular_bytes(
        os.path.join(capture_directory, CAPTURE.SUMMARY_NAME),
        "capture summary")
    if CI.canonical_bytes(summary) != raw:
        raise A1DifferentialRejected("capture summary bytes changed")
    return capture_directory, summary, raw


def _legacy_child_document(replay_receipt, projection, summary, summary_raw):
    LEGACY_FRESH.validate_replay_receipt(replay_receipt, summary)
    projection_record = CROSSWALK.projection_document(projection)
    CROSSWALK.projection_from_document(projection_record)
    body = {
        "capture_summary_sha256": _sha256(summary_raw),
        "capture_manifest_id": summary["closure"]["manifest_id"],
        "common_scope": COMMON_SCOPE,
        "legacy_fresh_replay": _copy_exact(replay_receipt),
        "legacy_projection": projection_record,
        "process_model": LEGACY_FRESH.PROCESS_MODEL,
        "frozen_oracle_completed_normally": True,
        "captured_final_assembly_count": 1,
        "complete_exact_byte_stream_compared": True,
        "claim_records_replayed_exactly": True,
        "category_algebra_recomputed_during_projection": False,
        "independent_implementation": False,
        "independent_evidence": False,
        "scientific_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": LEGACY_CHILD_SCHEMA,
        "legacy_replay_id": _content_id(_LEGACY_PREFIX, _LEGACY_TAG, body),
        "body": body,
    }
    validate_legacy_child(document, summary, summary_raw)
    return document


def validate_legacy_child(document, summary, summary_raw):
    if (
            not isinstance(document, dict) or
            set(document) != {"schema", "legacy_replay_id", "body"} or
            document.get("schema") != LEGACY_CHILD_SCHEMA or
            not isinstance(document.get("body"), dict)):
        raise A1DifferentialRejected(
            "legacy replay projection has the wrong document shape")
    body = document["body"]
    required = {
        "capture_summary_sha256", "capture_manifest_id", "common_scope",
        "legacy_fresh_replay", "legacy_projection", "process_model",
        "frozen_oracle_completed_normally", "captured_final_assembly_count",
        "complete_exact_byte_stream_compared", "claim_records_replayed_exactly",
        "category_algebra_recomputed_during_projection",
        "independent_implementation", "independent_evidence",
        "scientific_authority", "admission_authority", "writer_authority",
        "product_authority",
    }
    if set(body) != required:
        raise A1DifferentialRejected(
            "legacy replay projection changed its exact field universe")
    if document["legacy_replay_id"] != _content_id(
            _LEGACY_PREFIX, _LEGACY_TAG, body):
        raise A1DifferentialRejected(
            "legacy replay projection identity changed")
    if (
            body["capture_summary_sha256"] != _sha256(summary_raw) or
            body["capture_manifest_id"] !=
                summary["closure"]["manifest_id"] or
            body["common_scope"] != COMMON_SCOPE or
            body["process_model"] != LEGACY_FRESH.PROCESS_MODEL or
            body["frozen_oracle_completed_normally"] is not True or
            summary["oracle"]["completed_normally"] is not True or
            body["captured_final_assembly_count"] != 1 or
            summary["oracle"]["captured_final_assembly_count"] != 1 or
            body["complete_exact_byte_stream_compared"] is not True or
            body["claim_records_replayed_exactly"] is not True or
            any(body[field] is not False for field in (
                "category_algebra_recomputed_during_projection",
                "independent_implementation", "independent_evidence",
                "scientific_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise A1DifferentialRejected(
            "legacy replay projection crossed its scoped evidence boundary")
    LEGACY_FRESH.validate_replay_receipt(
        body["legacy_fresh_replay"], summary)
    CROSSWALK.projection_from_document(body["legacy_projection"])
    CI.canonical_bytes(document)
    return document


def _legacy_child(capture_directory, *, _token=None):
    if _token is not _CHILD_TOKEN:
        raise A1DifferentialRejected(
            "legacy projection requires the differential child entrypoint")
    capture_directory, summary, summary_raw = _capture_context(
        capture_directory)
    replay_receipt, assembly = LEGACY_FRESH._replay_capture_in_child(
        capture_directory, _token=LEGACY_FRESH._CHILD_TOKEN,
        _return_assembly=True)
    # The physical replay has already reconstructed this exact object.  Keep
    # projection extraction in the same child so the expanded assembly is not
    # materialized a second time in the parent.
    with CAPTURE.closure_only_algebra_controls():
        projection = CROSSWALK.extract_legacy_projection(assembly)
    return _legacy_child_document(
        replay_receipt, projection, summary, summary_raw)


def run_legacy_projection_in_fresh_process(capture_directory):
    capture_directory, summary, summary_raw = _capture_context(
        capture_directory)
    environment = dict(os.environ)
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    completed = subprocess.run(
        [sys.executable, "-B", os.path.abspath(__file__), "--child",
         capture_directory],
        cwd=_HERE,
        env=environment,
        check=False,
        capture_output=True,
    )
    if completed.returncode != 0:
        detail = completed.stderr.decode(
            "utf-8", errors="replace").strip()
        raise A1DifferentialRejected(
            "fresh-interpreter legacy projection failed" +
            ((": " + detail) if detail else ""))
    if not completed.stdout.endswith(b"\n"):
        raise A1DifferentialRejected(
            "legacy projection child did not emit one canonical record")
    raw = completed.stdout[:-1]
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise A1DifferentialRejected(
            "legacy projection child output is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise A1DifferentialRejected(
            "legacy projection child output is not canonical")
    validate_legacy_child(document, summary, summary_raw)
    return document


def _validate_current_fresh_replay(document, manifest_id):
    import solver_verifier_cr1_fresh_replay as CURRENT_FRESH

    CURRENT_FRESH.validate_replay_receipt(document)
    cases = document["body"]["cases"]
    if (
            document["body"]["fresh_process"] is not True or
            document["body"]["independent_implementation"] is not False or
            document["body"]["independent_evidence"] is not False or
            len(cases) != 1 or cases[0]["route"] != "a1_symmetry" or
            cases[0]["manifest_id"] != manifest_id or
            cases[0]["case_id"] != manifest_id):
        raise A1DifferentialRejected(
            "current A1 closure changed its fresh-process evidence scope")
    return cases[0]


def _current_evidence(projection, capture_directory):
    import solver_verifier_contract as CONTRACT
    import solver_verifier_cr1_archive as CR1_ARCHIVE
    import solver_verifier_cr1_runtime_adapter as RUNTIME_BOUND
    import solver_verifier_proposal_adapters as PROPOSAL

    batch = PROPOSAL.propose_a1_symmetry_category(
        1, source_mode="synthetic_regression")
    if len(batch.proposal_ids) != 1:
        raise A1DifferentialRejected(
            "current A1 constructor did not return exactly one proposal")
    execution = PROPOSAL.verify_one_proposal(batch, batch.proposal_ids[0])

    # This is the cheapest exact scientific comparison.  Do not construct the
    # larger Runtime closure if the common N/F/R proposition already differs.
    crosswalk = CROSSWALK.validate_scoped_crosswalk(
        projection, batch, execution)

    closed = RUNTIME_BOUND.close_a1_symmetry_receipt(batch, execution)
    if closed.category_algebra_evaluations_during_closure != 0:
        raise A1DifferentialRejected(
            "current Runtime closure recomputed category algebra")
    current_fresh = closed.fresh_process_replay()
    fresh_case = _validate_current_fresh_replay(
        current_fresh, closed.manifest["manifest_id"])

    archive_directory = os.path.join(
        capture_directory, CURRENT_ARCHIVE_NAME)
    quarantine_directory = os.path.join(
        capture_directory, CURRENT_QUARANTINE_NAME)
    archive_session = CR1_ARCHIVE.open_cr1_archive_session()
    archive_result = archive_session.archive(
        closed._resolved, archive_directory, quarantine_directory)
    loaded = archive_session.load(
        archive_directory, closed.manifest["manifest_id"])
    if loaded.root_ids != tuple(closed.manifest["body"]["roots"]):
        raise A1DifferentialRejected(
            "durable current A1 closure changed its exact root set")

    receipt_reference = CONTRACT.document_reference(execution.receipt)
    receipt_rows = fresh_case["receipts"]
    snapshots = {row["role"]: row for row in fresh_case["snapshots"]}
    if (
            len(receipt_rows) != 1 or
            receipt_rows[0]["role"] != "symmetry_braided" or
            receipt_rows[0]["reference"] != receipt_reference or
            snapshots["assembly"]["reference"]["artifact_id"] !=
                closed.assembly["assembly_id"] or
            snapshots["runtime_bound_root"]["reference"]["artifact_id"] !=
                closed.root["root_id"]):
        raise A1DifferentialRejected(
            "current fresh replay changed its proposal receipt projection")

    evidence = {
        "level": 1,
        "source_mode": "synthetic_regression",
        "proposal": crosswalk["current_proposal"],
        "verification_receipt": receipt_reference,
        "verification_receipt_id": execution.receipt["receipt_id"],
        "runtime_closure_manifest_id": closed.manifest["manifest_id"],
        "runtime_closure_root_ids": list(closed.manifest["body"]["roots"]),
        "runtime_closure_artifact_count": len(closed._resolved.artifact_ids),
        "receipt_assembly_id": closed.assembly["assembly_id"],
        "runtime_bound_root_id": closed.root["root_id"],
        "component_binding": closed.component_binding,
        "fresh_process_replay": current_fresh,
        "archive_directory": CURRENT_ARCHIVE_NAME,
        "archive_result": archive_result,
        "category_algebra_evaluations_during_closure": 0,
        "single_guarded_writer_invoked": False,
        "scientific_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    return evidence, crosswalk


def _result_document(legacy, current, crosswalk):
    body = {
        "common_scope": COMMON_SCOPE,
        "level": 1,
        "legacy_evidence": _copy_exact(legacy),
        "current_evidence": _copy_exact(current),
        "crosswalk": _copy_exact(crosswalk),
        "outcome": "EXACT_COMMON_PROPOSITION_AGREEMENT",
        "exact_nfr_artifact_agreement": True,
        "current_local_coherence_proved": True,
        "total_semantic_equivalence_claimed": False,
        "category_census_completeness_claimed": False,
        "independent_implementation": False,
        "independent_evidence": False,
        "scientific_authority": False,
        "category_identity_authority": False,
        "equivalence_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": RESULT_SCHEMA,
        "differential_id": _content_id(_RESULT_PREFIX, _RESULT_TAG, body),
        "body": body,
    }
    return document


def validate_result(document, summary, summary_raw):
    try:
        _result_schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise A1DifferentialRejected(
            "A1 differential failed its exact schema") from exc
    if document["differential_id"] != _content_id(
            _RESULT_PREFIX, _RESULT_TAG, document["body"]):
        raise A1DifferentialRejected("A1 differential identity changed")
    body = document["body"]
    if (
            body["common_scope"] != COMMON_SCOPE or body["level"] != 1 or
            body["outcome"] != "EXACT_COMMON_PROPOSITION_AGREEMENT" or
            body["exact_nfr_artifact_agreement"] is not True or
            body["current_local_coherence_proved"] is not True or
            any(body[field] is not False for field in (
                "total_semantic_equivalence_claimed",
                "category_census_completeness_claimed",
                "independent_implementation", "independent_evidence",
                "scientific_authority", "category_identity_authority",
                "equivalence_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise A1DifferentialRejected(
            "A1 differential crossed its scoped scientific boundary")
    validate_legacy_child(
        body["legacy_evidence"], summary, summary_raw)
    projection = CROSSWALK.projection_from_document(
        body["legacy_evidence"]["body"]["legacy_projection"])
    crosswalk = body["crosswalk"]
    current = body["current_evidence"]
    CROSSWALK.validate_crosswalk_result(
        crosswalk, projection, current["proposal"],
        current["verification_receipt_id"])
    manifest_id = current["runtime_closure_manifest_id"]
    fresh_case = _validate_current_fresh_replay(
        current["fresh_process_replay"], manifest_id)
    archive = current["archive_result"]
    receipt_rows = fresh_case["receipts"]
    snapshots = {row["role"]: row for row in fresh_case["snapshots"]}
    if (
            current["level"] != 1 or
            current["source_mode"] != "synthetic_regression" or
            current["proposal"] != crosswalk["current_proposal"] or
            current["verification_receipt_id"] !=
                crosswalk["current_receipt_id"] or
            current["verification_receipt"]["artifact_id"] !=
                current["verification_receipt_id"] or
            len(receipt_rows) != 1 or
            receipt_rows[0]["role"] != "symmetry_braided" or
            receipt_rows[0]["reference"] !=
                current["verification_receipt"] or
            current["runtime_closure_root_ids"] != fresh_case["root_ids"] or
            current["runtime_closure_artifact_count"] !=
                fresh_case["artifact_count"] or
            snapshots["assembly"]["reference"]["artifact_id"] !=
                current["receipt_assembly_id"] or
            snapshots["runtime_bound_root"]["reference"]["artifact_id"] !=
                current["runtime_bound_root_id"] or
            current["archive_directory"] != CURRENT_ARCHIVE_NAME or
            archive.get("manifest_id") != manifest_id or
            archive.get("artifact_count") !=
                current["runtime_closure_artifact_count"] or
            archive.get("physical_closure_replayed") is not True or
            archive.get("category_algebra_recomputed") is not False or
            current["category_algebra_evaluations_during_closure"] != 0 or
            any(current[field] is not False for field in (
                "single_guarded_writer_invoked", "scientific_authority",
                "admission_authority", "writer_authority",
                "product_authority")) or
            any(archive.get(field) is not False for field in (
                "scientific_authority", "admission_authority",
                "product_writer_authority", "product_authority"))):
        raise A1DifferentialRejected(
            "current A1 evidence changed its closure or authority boundary")
    CI.canonical_bytes(document)
    return document


def _publish_result(path, document):
    raw = CI.canonical_bytes(document)
    if os.path.lexists(path):
        existing = LEGACY_FRESH._regular_bytes(
            path, "existing A1 differential")
        if existing != raw:
            raise A1DifferentialRejected(
                "existing A1 differential has unequal exact bytes")
        return "IDEMPOTENT"
    CAPTURE._publish_stream(path, (raw,))
    return "PUBLISHED"


def run_current_against_legacy(
        legacy, capture_directory, *, summary=None, summary_raw=None,
        publish_result=True):
    capture_directory, loaded_summary, loaded_summary_raw = _capture_context(
        capture_directory)
    if summary is not None and summary != loaded_summary:
        raise A1DifferentialRejected("caller supplied a different capture summary")
    if summary_raw is not None and summary_raw != loaded_summary_raw:
        raise A1DifferentialRejected(
            "caller supplied different capture summary bytes")
    validate_legacy_child(legacy, loaded_summary, loaded_summary_raw)
    projection = CROSSWALK.projection_from_document(
        legacy["body"]["legacy_projection"])
    current, crosswalk = _current_evidence(projection, capture_directory)
    document = _result_document(legacy, current, crosswalk)
    validate_result(document, loaded_summary, loaded_summary_raw)
    publication = "NOT_REQUESTED"
    if publish_result:
        publication = _publish_result(
            os.path.join(capture_directory, RESULT_NAME), document)
    return document, publication


def run_differential(capture_directory, *, publish_result=True):
    legacy = run_legacy_projection_in_fresh_process(capture_directory)
    return run_current_against_legacy(
        legacy, capture_directory, publish_result=publish_result)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="run the scoped complete-envelope/current A1 differential")
    parser.add_argument("capture_directory")
    parser.add_argument("--no-publish-result", action="store_true")
    parser.add_argument("--child", action="store_true", help=argparse.SUPPRESS)
    arguments = parser.parse_args(argv)
    if arguments.child:
        document = _legacy_child(
            arguments.capture_directory, _token=_CHILD_TOKEN)
        sys.stdout.buffer.write(CI.canonical_bytes(document) + b"\n")
        return
    document, publication = run_differential(
        arguments.capture_directory,
        publish_result=not arguments.no_publish_result)
    print(
        "complete_envelope_a1_differential: scoped exact N/F/R and local "
        "coherence agreement PASS; total equivalence, census completeness, "
        "and independent evidence remain false; " + publication + " " +
        document["differential_id"])


if __name__ == "__main__":
    main()
