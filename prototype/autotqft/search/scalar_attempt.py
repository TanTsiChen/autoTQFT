"""Archive-before-verification scalar attempts, using the original complete batch.

A small prelaunch record fixes the request, invocation and exact parent.
The existing batch archive is the only completed-return root: no separate
intent/terminal archive graphs or saved verifier state. A completed-empty
return is not an emptiness proof. Failed or interrupted producers stay
nonterminal; operational logs never become scientific evidence.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import re
import subprocess
import tempfile

from autotqft.completion import contract as COMPLETION, scalar as ADAPTER
from autotqft.evidence import exact_json as CI, files as EVIDENCE_FILES
from autotqft.evidence import reference as REFERENCE, scalar_batch as BATCH_ARCHIVE
from autotqft.verification import environment as VERIFY_ENVIRONMENT, receipt as RECEIPT
from autotqft.verification import local_batch as LOCAL_BATCH
from autotqft.verification.scalar_coverage import BRAIDING as R_COVERAGE

REPO = os.fspath(Path(__file__).resolve().parents[3])
_HERE = os.path.join(REPO, "prototype")
_BRAIDING_COUNT_DRIVER = os.path.join(_HERE, "jl", "scientific_scalar_braiding_count_candidate_driver.jl")
RECORD_SCHEMA = "scalar-completion-attempt@v1"
RECORD_FILE = "request.json"
_ATTEMPT_PREFIX = "scalar-attempt-sha256-"
_OPAQUE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]*$")


class ScalarAttemptRejected(ValueError):
    """The exact request, batch or parent linkage is invalid."""


class ScalarAttemptNonterminal(RuntimeError):
    """No eligible complete batch exists; this is never a scientific verdict."""

    def __init__(self, detail, attempt_id):
        super().__init__(detail)
        self.attempt_id = attempt_id
        self.scientific_verdict = None
        self.release_authority = self.writer_authority = self.product_authority = False


class ScalarAttemptNoNormalReturn(ScalarAttemptNonterminal):
    """A normal process return did not produce a COMPLETED batch."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _reference_matches_raw(reference, raw, label):
    if not isinstance(raw, bytes):
        raise ScalarAttemptRejected(label + " is not exact bytes")
    try:
        expected = REFERENCE.build(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ScalarAttemptRejected(
            label + " has an invalid artifact reference") from exc
    if expected != reference:
        raise ScalarAttemptRejected(
            label + " bytes differ from their exact reference")


def _parse_canonical(raw, label):
    try:
        return CI.loads_canonical_document(raw, label)
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarAttemptRejected(
            label + " is not a canonical exact JSON object") from exc


def _record_id(body):
    return _ATTEMPT_PREFIX + _sha256(CI.canonical_bytes([RECORD_SCHEMA, body]))


def record_reference(record):
    raw = CI.canonical_bytes(record)
    return REFERENCE.build(record["attempt_id"], RECORD_SCHEMA, raw)


def session_reference(record):
    session = record["body"]["producer_session"]
    return None if session is None else REFERENCE.build(
        session["session_id"], ADAPTER.SNAPSHOT_SCHEMA, CI.canonical_bytes(session))


def validate_record(record):
    """Check the entire recorded request and parent snapshot, not current code."""
    try:
        if set(record) != {"schema", "attempt_id", "body"} or record["schema"] != RECORD_SCHEMA:
            raise ValueError("wrong attempt record shape")
        body = record["body"]
        if (set(body) != {"request", "attempt_nonce", "invocation_ordinal",
                         "retry_of_attempt_id", "producer_session", "parent"} or
                type(body["invocation_ordinal"]) is not int or body["invocation_ordinal"] < 1 or
                type(body["attempt_nonce"]) is not str or not _OPAQUE.fullmatch(body["attempt_nonce"]) or
                record["attempt_id"] != _record_id(body)):
            raise ValueError("attempt context or identity changed")
        retry = body["retry_of_attempt_id"]
        if retry is not None and (not isinstance(retry, str) or
                                 not re.fullmatch(_ATTEMPT_PREFIX + "[0-9a-f]{64}", retry)):
            raise ValueError("retry predecessor is malformed")
        request = COMPLETION.validate_request(body["request"])
        COMPLETION.validate_direct_request(request)
        route = request["body"]["solver_route_profile"]
        if route not in {
                "scalar-pentagon-normal-return-batch@v1",
                "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1",
                "scalar-pentagon-main-slice-normal-return-batch@v1",
                "scalar-hexagon-normal-return-batch@v1",
                "scalar-hexagon-enumeration-normal-return-batch@v1"}:
            raise ValueError("unsupported archived scalar route")
        expected_inputs = (["complete-exact-n-presentation@v1"] if route.startswith("scalar-pentagon-")
                           else [ADAPTER.FUSION_PRESENTATION_PROFILE, RECEIPT.SCHEMA])
        if [ref["artifact_schema"] for ref in request["body"]["input_artifacts"]] != expected_inputs:
            raise ValueError("attempt input schemas changed")
        session = body["producer_session"]
        if session is not None:
            ADAPTER.validate_snapshot_manifest(session)
            if route not in {"scalar-pentagon-normal-return-batch@v1",
                             "scalar-hexagon-normal-return-batch@v1"}:
                raise ValueError("full-domain query cannot use an ordinary persistent session")
        parent = body["parent"]
        if route.startswith("scalar-pentagon-"):
            if parent is not None:
                raise ValueError("F query acquired an upstream parent")
        else:
            if type(parent) is not dict or set(parent) != {"record", "bundle", "receipt", "binding"}:
                raise ValueError("R query lacks its exact archived parent")
            # A fusion parent has no parent of its own: recursive R ancestry is
            # outside this contract and is rejected before descending.
            if parent["record"]["body"]["parent"] is not None:
                raise ValueError("R query substituted a braided parent")
            parent_record = validate_record(parent["record"])
            parent_request = parent_record["body"]["request"]
            if not parent_request["body"]["solver_route_profile"].startswith("scalar-pentagon-"):
                raise ValueError("R query parent is not an F query")
            bundle = COMPLETION.validate_bundle(parent["bundle"], parent_request)
            receipt = RECEIPT.validate_scoped(parent["receipt"])
            proof = receipt["body"]
            inputs = request["body"]["input_artifacts"]
            binding = {
                "parent_attempt_id": parent_record["attempt_id"],
                "parent_attempt_record": record_reference(parent_record),
                "parent_proposal_bundle": REFERENCE.build(
                    bundle["bundle_id"], COMPLETION.BUNDLE_SCHEMA, CI.canonical_bytes(bundle)),
                "parent_presentation": inputs[0],
                "positive_parent_receipt": inputs[1],
            }
            if (parent["binding"] != binding or
                    bundle["body"]["execution_outcome"] != "COMPLETED" or
                    inputs[0] not in [r["proposal_artifact"] for r in bundle["body"]["proposals"]] or
                    inputs[1] != RECEIPT.document_reference(receipt) or proof["subject"] != inputs[0] or
                    proof["outcome"] != "PROVED" or proof["verifier_role"] != "primary_exact" or
                    proof["verification_scope"] != "one_closed_presentation" or
                    proof["proposition_profile"] != LOCAL_BATCH.CHILD_PARENT_PROPOSITION_PROFILE):
                raise ValueError("R request changed its complete F return or positive parent receipt")
        return record
    except ScalarAttemptRejected:
        raise
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise ScalarAttemptRejected("invalid scalar attempt request or parent snapshot") from exc


def _build_record(prepared, nonce, ordinal, retry, parent, session):
    if session is not None and (type(session) is not ADAPTER.CausalProposalCampaignSession or
            prepared["mode"] not in {"fusion", "braiding"} or session.next_request_ordinal != ordinal):
        raise ScalarAttemptRejected("persistent proposer does not match this invocation")
    body = {"request": prepared["request"], "attempt_nonce": nonce, "invocation_ordinal": ordinal,
            "retry_of_attempt_id": retry, "producer_session": None if session is None else session.snapshot_manifest,
            "parent": None if parent is None else parent["snapshot"]}
    return validate_record({"schema": RECORD_SCHEMA, "attempt_id": _record_id(body), "body": body})


def _attempt_directory(base_directory, attempt_id):
    return os.path.join(os.path.abspath(base_directory),
                        "attempt-" + _sha256(attempt_id.encode("ascii")))


def _new_attempt_directory(base_directory, attempt_id):
    direct, resolved = EVIDENCE_FILES.resolve_output_path(base_directory, REPO, "scalar attempt store")
    if os.path.islink(direct):
        raise ScalarAttemptRejected("attempt store may not be a symlink")
    base = Path(resolved)
    base.mkdir(parents=True, exist_ok=True)
    path = _attempt_directory(base, attempt_id)
    os.mkdir(path)  # No overwrite or automatic reuse of a previous attempt.
    EVIDENCE_FILES.fsync_directory(base)
    return path


def _read_record(path):
    return validate_record(CI.loads_canonical_document(
        EVIDENCE_FILES.read_regular(Path(path, RECORD_FILE)), "scalar attempt request"))


def _open_persistent_worker_progress_log(attempt_directory):
    """Open one verdict-inert request progress stream if storage permits."""
    operational_directory = os.path.join(attempt_directory, "operational")
    try:
        os.mkdir(operational_directory)
        EVIDENCE_FILES.fsync_directory(attempt_directory)
        handle = open(
            os.path.join(operational_directory, "producer-progress.jsonl"),
            "xb", buffering=0)
    except OSError:
        return None
    return handle


def _close_persistent_worker_progress_log(handle, attempt_directory):
    """Best-effort close; progress durability never changes a science result."""
    if handle is None:
        return
    try:
        os.fsync(handle.fileno())
    except OSError:
        pass
    try:
        handle.close()
    except OSError:
        pass
    try:
        EVIDENCE_FILES.fsync_directory(os.path.join(attempt_directory, "operational"))
        EVIDENCE_FILES.fsync_directory(attempt_directory)
    except OSError:
        pass


def _write_persistent_worker_progress_event(handle, event):
    """Append one complete canonical line or raise to disable this observer."""
    pending = memoryview(CI.canonical_bytes(event) + b"\n")
    while pending:
        written = handle.write(pending)
        if written is None or written <= 0:
            raise OSError("persistent worker progress write did not advance")
        pending = pending[written:]


def _record_persistent_worker_exit(
        record, worker_exit, attempt_directory):
    """Save ordinary diagnostics; never seal, reopen or consume them as evidence.

    The campaign already captured the process's return code and stderr. Its
    failure remains nonterminal even if either log cannot be written. Existing
    logs are not overwritten; completed attempt/DB readers never use these files.
    """
    document = {
        "attempt_id": record["attempt_id"],
        **{key: worker_exit[key] for key in (
            "producer_session_id", "request_ordinal", "wait_status_kind",
            "process_returncode", "exit_code", "signal_number")},
        "stderr_log": "worker.stderr.log",
        "scope": "operational worker-exit diagnostic; not a scientific result or a resume input",
    }
    directory = os.path.join(attempt_directory, "operational")
    if os.path.islink(directory):
        raise OSError("worker diagnostic directory is a symlink")
    os.makedirs(directory, exist_ok=True)
    with open(os.path.join(directory, "worker.stderr.log"), "xb") as handle:
        handle.write(worker_exit["stderr_raw"])
    with open(os.path.join(directory, "worker-exit.json"), "xb") as handle:
        handle.write(CI.canonical_bytes(document) + b"\n")
    return document


def _mode(request):
    route = request["body"]["solver_route_profile"]
    if route == "scalar-pentagon-main-slice-normal-return-batch@v1":
        return "fusion_main_slice"
    if route == "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1":
        return "fusion_atlas"
    return "fusion" if route == "scalar-pentagon-normal-return-batch@v1" else "braiding"


@dataclass(frozen=True, slots=True, repr=False, eq=False)
class CompletedScalarAttempt:
    """A locator, not a verifier capability; every use freshly opens its batch."""

    _base_directory: str
    attempt_id: str
    batch_manifest_id: str
    _record_raw: bytes
    proposal_ids: tuple[str, ...]
    _bundle_reference_raw: bytes

    scientific_authority = causal_invocation_provenance_authority = False
    release_authority = writer_authority = product_authority = False

    @property
    def record(self):
        return validate_record(_parse_canonical(self._record_raw, "attempt record"))

    @property
    def proposal_bundle_reference(self):
        return CI.loads_canonical_document(self._bundle_reference_raw, "scalar bundle reference")

    def select_many(self, proposal_ids=None):
        state = _fresh_completed_attempt_state(self)
        return BATCH_ARCHIVE.select(state["batch_state"]["batch"], proposal_ids)

    def verify_one(self, proposal_id, *, parent_verification=None, environment=None):
        if not isinstance(proposal_id, str) or not proposal_id:
            raise ScalarAttemptRejected("one verification requires one proposal identity")
        return self.verify_many([proposal_id], parent_verification=parent_verification,
                                environment=environment)[0]

    def verify_many(self, proposal_ids=None, *, parent_verification=None,
                    environment=None, verifier_session=None):
        return verify_many_archived_proposals(self, proposal_ids,
            parent_verification=parent_verification, environment=environment,
            verifier_session=verifier_session)

    def reopen_record(self):
        return _fresh_completed_attempt_state(self)["record"]

    def reopen_proposal_batch(self):
        return _fresh_completed_attempt_state(self)["batch_state"]["batch"]


@dataclass(frozen=True, slots=True, repr=False, eq=False)
class ArchivedScalarVerification:
    """Receipt evidence and the complete batch location from which it was checked."""

    _base_directory: str
    attempt_id: str
    _batch_manifest_id: str
    _record_raw: bytes
    proposal_id: str
    _selection_raw: bytes
    execution: object
    _route: str

    verification_after_complete_archive_observed = True
    archive_observation_authority = causal_invocation_provenance_authority = False
    scientific_authority = release_authority = writer_authority = product_authority = False

    @property
    def selection(self):
        return CI.loads_canonical_document(self._selection_raw, "archived proposal selection")

    @property
    def receipt(self):
        return self.execution.receipt


def _open_completed_attempt_state(base_directory, attempt_id, batch_manifest_id):
    """Join the prelaunch record to every byte of one original completed batch."""
    if (not isinstance(attempt_id, str) or
            not re.fullmatch(_ATTEMPT_PREFIX + "[0-9a-f]{64}", attempt_id) or
            not isinstance(batch_manifest_id, str) or not batch_manifest_id):
        raise ScalarAttemptRejected("completed scalar attempt locator is invalid")
    directory = _attempt_directory(base_directory, attempt_id)
    try:
        if os.path.islink(directory):
            raise ValueError("attempt directory is a symlink")
        record = _read_record(directory)
        state = BATCH_ARCHIVE.load_archive_state(os.path.join(directory, "batch"), batch_manifest_id)
        request = state["batch"].request
        if (record["attempt_id"] != attempt_id or
                CI.canonical_bytes(record["body"]["request"]) != CI.canonical_bytes(request)):
            raise ValueError("complete return differs from the exact prelaunch request")
        parent = record["body"]["parent"]
        if parent is not None:
            receipt_id = request["body"]["input_artifacts"][1]["artifact_id"]
            if CI.canonical_bytes(parent["receipt"]) != state["batch"].artifact_bytes(receipt_id):
                raise ValueError("R return changed its original positive parent receipt")
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise ScalarAttemptRejected("completed scalar attempt cannot be reopened") from exc
    return {"base_directory": os.path.realpath(base_directory), "attempt_id": attempt_id,
            "batch_manifest_id": batch_manifest_id, "record_raw": CI.canonical_bytes(record),
            "record": record, "request": request, "batch_state": state,
            "proposal_ids": state["batch"].proposal_ids}


def load_completed_attempt(base_directory, attempt_id, batch_manifest_id):
    state = _open_completed_attempt_state(base_directory, attempt_id, batch_manifest_id)
    return CompletedScalarAttempt(state["base_directory"], state["attempt_id"],
        state["batch_manifest_id"], state["record_raw"], state["proposal_ids"],
        CI.canonical_bytes(state["batch_state"]["root_reference"]))


def _fresh_completed_attempt_state(attempt):
    if type(attempt) is not CompletedScalarAttempt:
        raise ScalarAttemptRejected("operation requires a completed scalar attempt locator")
    state = _open_completed_attempt_state(attempt._base_directory, attempt.attempt_id,
                                          attempt.batch_manifest_id)
    if (state["record_raw"] != attempt._record_raw or state["proposal_ids"] != attempt.proposal_ids or
            state["batch_state"]["root_reference"] != attempt.proposal_bundle_reference):
        raise ScalarAttemptRejected("completed locator changed its record or complete proposal set")
    return state


def summarize_verified_attempt(attempt, verifications, role):
    """Record one complete just-verified batch, without another archive read.

    The returned records are candidate accounting, not independent replay.
    Each wrapper must belong to this exact request/batch, not merely the same
    presentation. Later consumers must physically reopen the recorded attempt.
    """
    if type(attempt) is not CompletedScalarAttempt or role not in {
            "fusion", "braiding"}:
        raise ScalarAttemptRejected("verified attempt or role is invalid")
    verifications = tuple(verifications)
    record = attempt.record
    modes = {"fusion"} | ADAPTER.COVERAGE_MODES if role == "fusion" else {"braiding"}
    if _mode(record["body"]["request"]) not in modes:
        raise ScalarAttemptRejected("verified attempt role changed")
    if any(type(row) is not ArchivedScalarVerification
           for row in verifications) or tuple(
            row.proposal_id for row in verifications) != attempt.proposal_ids:
        raise ScalarAttemptRejected(
            "verified attempt omitted, reordered or replaced a proposal")
    rows, raw_by_id = [], {}
    for verification in verifications:
        if (verification.attempt_id != attempt.attempt_id or
                verification._batch_manifest_id != attempt.batch_manifest_id or
                verification._record_raw != attempt._record_raw):
            raise ScalarAttemptRejected(
                "verification belongs to another archived attempt")
        selection = verification.selection
        receipt = verification.receipt
        RECEIPT.validate_scoped(receipt)
        reference = selection["proposal_artifact"]
        if (receipt["body"]["subject"] != reference or
                reference["artifact_id"] != verification.proposal_id):
            raise ScalarAttemptRejected(
                "verified attempt changed its exact proposal binding")
        try:
            raw = verification.execution.artifact_bytes(verification.proposal_id)
        except (KeyError, TypeError, ValueError) as exc:
            raise ScalarAttemptRejected(
                "verified attempt lost its complete proposal bytes") from exc
        _reference_matches_raw(reference, raw, "verified archived proposal")
        raw_by_id[verification.proposal_id] = raw
        rows.append({
            "proposal_reference": CI.copy_exact(reference),
            "selection": CI.copy_exact(selection),
            "receipt": CI.copy_exact(receipt),
        })
    return raw_by_id, {
        "role": role,
        "attempt_id": attempt.attempt_id,
        "batch_manifest_id": attempt.batch_manifest_id,
        "attempt_record_reference": record_reference(record),
        "proposal_bundle": attempt.proposal_bundle_reference,
        "proposal_ids": list(attempt.proposal_ids),
        "verification_rows": rows,
        "all_archived_proposals_locally_verified": True,
    }


def validate_verification_summary(summary, role):
    """Check complete row order and exact receipt/route bindings, not validity."""
    if role not in {"fusion", "braiding"} or summary["role"] != role:
        raise ScalarAttemptRejected(
            "causal attempt summary role changed")
    rows = summary["verification_rows"]
    proposal_ids = summary["proposal_ids"]
    if (
            len(rows) != len(proposal_ids) or
            len(proposal_ids) != len(set(proposal_ids)) or
            summary["all_archived_proposals_locally_verified"] is not True):
        raise ScalarAttemptRejected(
            "causal attempt batch accounting is incomplete")
    expected_routes = (
        {"shared-process-local-batch-exact-scalar-closed-object@v1",
         "exact-scalar-closed-object@v1"}
        if role == "fusion" else
        {LOCAL_BATCH.CHILD_ROUTE, LOCAL_BATCH.CHILD_VERIFICATION_ROUTE_PROFILE})
    for index, row in enumerate(rows):
        receipt = row["receipt"]
        try:
            RECEIPT.validate_scoped(receipt)
        except (KeyError, TypeError, ValueError) as exc:
            raise ScalarAttemptRejected(
                "stored canonical verifier receipt is malformed") from exc
        if (
                row["proposal_reference"]["artifact_id"] !=
                    proposal_ids[index] or
                receipt["body"]["subject"] != row["proposal_reference"] or
                receipt["body"]["verification_scope"] != "one_closed_presentation" or
                receipt["body"]["verifier_role"] != (
                    "primary_exact" if role == "fusion" else "dependent_exact") or
                receipt["body"]["proposition_profile"] != (
                    "fusion-category-validity@v1" if role == "fusion" else
                    "braided-fusion-category-validity@v1") or
                receipt["body"]["verification_route_profile"] not in
                    expected_routes or
                receipt["body"]["solver_invoked"] is not False):
            raise ScalarAttemptRejected(
                "causal attempt verification row changed its exact binding")
    return rows


def reopen_recorded_verifications(summary, base_directory, role):
    """Read all recorded selection/receipt bindings in one physical transaction.

    This validates archive membership and recorded receipt structure, not the
    receipt's mathematics. It creates no verification capability or new proof.
    Search order, positive-parent dependency and route-specific process
    accounting remain obligations of the enclosing scientific consumer.
    """
    rows = validate_verification_summary(summary, role)
    state = _open_completed_attempt_state(
        base_directory, summary["attempt_id"], summary["batch_manifest_id"])
    proposal_ids = state["proposal_ids"]
    modes = {"fusion"} | ADAPTER.COVERAGE_MODES if role == "fusion" else {"braiding"}
    if (_mode(state["request"]) not in modes or
            record_reference(state["record"]) != summary["attempt_record_reference"] or
            state["batch_state"]["root_reference"] != summary["proposal_bundle"] or
            list(proposal_ids) != summary["proposal_ids"]):
        raise ScalarAttemptRejected(
            "recorded attempt differs from its complete archive")
    selections = BATCH_ARCHIVE.select(state["batch_state"]["batch"])
    raw_by_id = {}
    for proposal_id, stored, selection in zip(proposal_ids, rows, selections):
        reference = selection["proposal_artifact"]
        if (stored["proposal_reference"] != reference or
                stored["selection"] != selection):
            raise ScalarAttemptRejected(
                "recorded verification changed its archived selection")
        raw_by_id[proposal_id] = state["batch_state"]["batch"].artifact_bytes(proposal_id)
    return state, raw_by_id


def reopen_archive_qualified_verifications(verifications):
    """Reopen each complete attempt once, then check every supplied occurrence.

    The state belongs only to this call. Every wrapper, selection, receipt and
    complete subject is still checked, including repeated occurrences. A later
    call reads all physical evidence again; no verification is reconstructed.
    """
    states, result = {}, []
    for verification in verifications:
        if type(verification) is not ArchivedScalarVerification:
            raise ScalarAttemptRejected(
                "upstream verification is not an exact archive-qualified result")
        key = (verification._base_directory, verification.attempt_id,
               verification._batch_manifest_id)
        if key not in states:
            states[key] = _open_completed_attempt_state(*key)
        result.append(_verification_from_state(verification, states[key]))
    return result


def _positive_identity_receipt(receipt, level):
    # The archive reopen already checked the complete receipt envelope.
    body = receipt["body"]
    expected = {
        "F": {
            "role": "primary_exact",
            "proposition": "fusion-category-validity@v1",
            "routes": {
                "shared-process-local-batch-exact-scalar-closed-object@v1",
                "exact-scalar-closed-object@v1"},
            "subject_schema": "complete-exact-nf-presentation@v1",
            "parents": 0,
            "plan": [
                ("contract", "C0_contract_bytes"),
                ("fusion_coherence", "C4_global_coherence"),
            ],
        },
        "R": {
            "role": "dependent_exact",
            "proposition": "braided-fusion-category-validity@v1",
            "routes": {
                "shared-process-local-batch-parent-dependent-scalar-or-"
                "matrix-hexagon@v1",
                "fresh-exact-parent-dependent-scalar-or-matrix-hexagon@v1"},
            "subject_schema": "complete-exact-nfr-presentation@v1",
            "parents": 1,
            "plan": [
                ("parent_receipt_contract", "C0_contract_bytes"),
                ("parent_nf_binding", "C0_contract_bytes"),
                ("braided_coherence", "C5_child_profile"),
            ],
        },
    }[level]
    actual_plan = [
        (row["predicate_id"], row["cost_class"])
        for row in body["predicate_plan"]]
    if (
            body["outcome"] != "PROVED" or
            body["verification_scope"] != "one_closed_presentation" or
            body["verifier_role"] != expected["role"] or
            body["proposition_profile"] != expected["proposition"] or
            body["verification_route_profile"] not in expected["routes"] or
            body["subject"]["artifact_schema"] != expected["subject_schema"] or
            len(body["parent_receipt_ids"]) != expected["parents"] or
            actual_plan != expected["plan"] or
            body["unknown_coordinates_selected"] is not False or
            body["solver_invoked"] is not False or
            body["heuristic_pruning_used"] is not False or
            any(body[field] is not False for field in (
                "search_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise ScalarAttemptRejected(
            "survivor identity receipt crossed its proved local-validity scope")
    return receipt


def _artifact_binding(reopened):
    state = reopened["state"]
    return {
        "attempt_id": state["attempt_id"],
        "attempt_record": CI.copy_exact(record_reference(state["record"])),
        "proposal_bundle": CI.copy_exact(state["batch_state"]["root_reference"]),
        "presentation": CI.copy_exact(reopened["proposal_reference"]),
        "receipt": CI.copy_exact(reopened["receipt_reference"]),
    }


def reopen_braided_occurrences(occurrences):
    """Open each complete F/R archive once and bind every positive occurrence.

    This search boundary owns original attempt/parent and C4/C5 receipt joins.
    It returns complete raw inputs to the method-neutral identity owner; no
    algebra, identity, family coverage or persistent verification cache.
    """
    if type(occurrences) is not list:
        raise ScalarAttemptRejected("identity intake requires an ordered occurrence list")
    seen = set()
    for row in occurrences:
        if (type(row) is not dict or set(row) != {
                "occurrence_id", "fusion_verification", "braided_verification"} or
                type(row["occurrence_id"]) is not str or not row["occurrence_id"] or
                row["occurrence_id"] in seen):
            raise ScalarAttemptRejected("identity occurrence is malformed or repeated")
        seen.add(row["occurrence_id"])
    checked = reopen_archive_qualified_verifications([
        row[key] for row in occurrences
        for key in ("fusion_verification", "braided_verification")])
    prepared = []
    for row, fusion, braided in zip(occurrences, checked[::2], checked[1::2]):
        if (_mode(fusion["state"]["request"]) not in {"fusion"} | ADAPTER.COVERAGE_MODES or
                _mode(braided["state"]["request"]) != "braiding"):
            raise ScalarAttemptRejected("identity intake requires an F/dependent-R pair")
        _positive_identity_receipt(fusion["receipt"], "F")
        _positive_identity_receipt(braided["receipt"], "R")
        parent = braided["state"]["record"]["body"]["parent"]
        # Equal presentation/receipt bytes from another attempt do not make
        # that attempt the original producer parent of this R occurrence.
        if (parent["record"] != fusion["state"]["record"] or
                parent["bundle"] != fusion["state"]["batch_state"]["batch"].bundle or
                parent["receipt"] != fusion["receipt"] or
                braided["receipt"]["body"]["parent_receipt_ids"] != [
                    fusion["receipt"]["receipt_id"]]):
            raise ScalarAttemptRejected("braided occurrence changed its original F attempt or receipt")
        LOCAL_BATCH.validate_fusion_parent(fusion["execution"],
            request_inputs=braided["state"]["request"]["body"]["input_artifacts"])
        prepared.append({"occurrence_id": row["occurrence_id"],
            "fusion_archive_binding": _artifact_binding(fusion),
            "braided_archive_binding": _artifact_binding(braided),
            "braided_raw": braided["proposal_raw"]})
    return prepared


def _verification_from_state(verification, state):
    if state["record_raw"] != verification._record_raw:
        raise ScalarAttemptRejected(
            "upstream verification record changed on fresh reopen")
    if state["request"]["body"]["solver_route_profile"] != verification._route:
        raise ScalarAttemptRejected(
            "upstream verification route changed on fresh reopen")
    batch_state = state["batch_state"]
    selection, = BATCH_ARCHIVE.select(batch_state["batch"], [verification.proposal_id])
    if CI.canonical_bytes(selection) != verification._selection_raw:
        raise ScalarAttemptRejected(
            "upstream archived selection qualification changed")
    try:
        proposal = selection["proposal_artifact"]
        proposal_raw = batch_state["batch"].artifact_bytes(verification.proposal_id)
        receipt = verification.execution.receipt
        RECEIPT.validate_scoped(receipt)
        receipt_reference = RECEIPT.document_reference(receipt, primary_only=False)
        receipt_raw = verification.execution.artifact_bytes(
            receipt["receipt_id"])
        execution_subject_raw = verification.execution.artifact_bytes(
            proposal["artifact_id"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ScalarAttemptRejected(
            "upstream verification execution closure is incomplete") from exc
    _reference_matches_raw(
        receipt_reference, receipt_raw, "upstream verification receipt")
    if (
            receipt["body"]["subject"] != proposal or
            execution_subject_raw != proposal_raw):
        raise ScalarAttemptRejected(
            "upstream verification subject differs from archived proposal")
    return {
        "state": state,
        "selection": selection,
        "proposal_reference": proposal,
        "proposal_raw": proposal_raw,
        "receipt": receipt,
        "receipt_reference": receipt_reference,
        "receipt_raw": receipt_raw,
        "execution": verification.execution,
    }


def _fusion_parent_binding(parent_verification):
    reopened, = reopen_archive_qualified_verifications([parent_verification])
    if parent_verification._route not in {
            "scalar-pentagon-normal-return-batch@v1",
            "scalar-pentagon-main-slice-normal-return-batch@v1",
            "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1"}:
        raise ScalarAttemptRejected("R producer parent is not an archived F verification")
    try:
        LOCAL_BATCH.validate_fusion_parent(reopened["execution"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ScalarAttemptRejected("R producer parent is not an exact positive F verification") from exc
    state = reopened["state"]
    binding = {
        "parent_attempt_id": state["attempt_id"],
        "parent_attempt_record": record_reference(state["record"]),
        "parent_proposal_bundle": state["batch_state"]["root_reference"],
        "parent_presentation": reopened["proposal_reference"],
        "positive_parent_receipt": reopened["receipt_reference"],
    }
    return {"binding": binding, "execution": reopened["execution"], "snapshot": {
        "record": state["record"], "bundle": state["batch_state"]["batch"].bundle,
        "receipt": reopened["receipt"], "binding": binding}}


def _archive_qualified_execution(
        state, proposal_id, selection, reference, execution):
    """Bind one already computed execution to its archived selection."""
    receipt = execution.receipt
    try:
        RECEIPT.validate_scoped(receipt)
    except (KeyError, TypeError, ValueError) as exc:
        raise ScalarAttemptRejected(
            "archive-qualified verifier emitted an invalid receipt") from exc
    if receipt["body"]["subject"] != reference:
        raise ScalarAttemptRejected(
            "archive-qualified verifier changed its exact proposal subject")
    return ArchivedScalarVerification(
        state["base_directory"], state["attempt_id"], state["batch_manifest_id"],
        state["record_raw"], proposal_id, CI.canonical_bytes(selection),
        execution, state["request"]["body"]["solver_route_profile"])


def verify_many_archived_proposals(
        completed_attempt, proposal_ids=None, *, parent_verification=None,
        environment=None, verifier_session=None):
    """Verify selected members after one complete physical batch reopen.

    ``None`` selects the complete returned batch.  An explicit subset remains
    a subset and carries no coverage or completeness authority.  Archive,
    owner and origin accounting is shared. Qualified Python batches use
    ordinary item receipts; native batches share process/snapshot setup and
    may reuse C1 only for the complete canonical exact-N domain. Every selected
    presentation receives its own full C4 or C5 evaluation and subject-bound
    receipt. An explicit persistent verifier retains its native protocol.
    """
    if type(completed_attempt) is not CompletedScalarAttempt:
        raise ScalarAttemptRejected(
            "archive-qualified verification requires an exact completed "
            "attempt capability")
    if (
            verifier_session is not None and
            type(verifier_session) is not
                LOCAL_BATCH.LocalVerificationCampaignSession):
        raise ScalarAttemptRejected(
            "archive-qualified verification requires the canonical persistent "
            "verifier session")
    try:
        selected_ids = BATCH_ARCHIVE.selection_ids(proposal_ids)
    except BATCH_ARCHIVE.ScalarBatchRejected as exc:
        raise ScalarAttemptRejected("multi-verification selection is malformed") from exc
    state = _fresh_completed_attempt_state(completed_attempt)
    try:
        selected = BATCH_ARCHIVE.select(state["batch_state"]["batch"], selected_ids)
    except BATCH_ARCHIVE.ScalarBatchRejected as exc:
        raise ScalarAttemptRejected(
            "multi-verification selection is outside its complete archive") from exc
    if not selected:
        return ()
    selections = tuple(
        (row, row["proposal_artifact"], state["batch_state"]["batch"].artifact_bytes(
             row["proposal_artifact"]["artifact_id"])) for row in selected)
    request = state["request"]
    body = request["body"]
    route = body["solver_route_profile"]
    # The same fresh archive transaction has checked the full direct request.
    # Dispatch still binds every selected presentation and the exact F parent.
    items = [(reference, raw) for _qualification, reference, raw in selections]
    backend = LOCAL_BATCH if verifier_session is None else verifier_session
    options = {"environment": environment} if verifier_session is None else {}
    upstream_parent = None
    if route in {
            "scalar-pentagon-normal-return-batch@v1",
            "scalar-pentagon-main-slice-normal-return-batch@v1",
            "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1"}:
        if (
                parent_verification is not None or
                any(reference["artifact_schema"] !=
                    ADAPTER.FUSION_PRESENTATION_PROFILE
                    for _qualification, reference, _raw in selections)):
            raise ScalarAttemptRejected(
                "archived scalar F batch has the wrong verifier binding")
        executions = backend.execute_primary_batch(items, "fusion_category", **options)
    elif route in {
            "scalar-hexagon-normal-return-batch@v1",
            "scalar-hexagon-enumeration-normal-return-batch@v1"}:
        if (
                parent_verification is None or
                any(reference["artifact_schema"] !=
                    ADAPTER.BRAIDED_PRESENTATION_PROFILE
                    for _qualification, reference, _raw in selections)):
            raise ScalarAttemptRejected(
                "archived scalar R batch has the wrong verifier binding")
        upstream_parent = _fusion_parent_binding(parent_verification)
        if (
                state["record"]["body"]["parent"]["binding"] !=
                upstream_parent["binding"]):
            raise ScalarAttemptRejected(
                "R verifier parent differs from the prelaunch parent binding")
        try:
            LOCAL_BATCH.validate_fusion_parent(
                upstream_parent["execution"], request_inputs=body["input_artifacts"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ScalarAttemptRejected(
                "R verifier parent differs from the archived producer request") from exc
        executions = backend.execute_braided_child_batch(upstream_parent["execution"], items, **options)
    else:
        raise ScalarAttemptRejected(
            "completed causal attempt has no registered batch verifier dispatch")
    if len(executions) != len(selections):
        raise ScalarAttemptRejected(
            "local batch verifier lost an archived presentation")
    return tuple(
        _archive_qualified_execution(
            state, reference["artifact_id"], qualification, reference, execution)
        for (qualification, reference, _raw), execution in zip(selections, executions))


def _supervise_prepared(
        prepared, base_directory, attempt_nonce, invocation_ordinal,
        retry_of_attempt_id, upstream_parent=None, proposal_session=None):
    record = _build_record(prepared, attempt_nonce, invocation_ordinal,
                           retry_of_attempt_id, upstream_parent, proposal_session)
    attempt_id = record["attempt_id"]
    directory = _new_attempt_directory(base_directory, attempt_id)
    record_raw = CI.canonical_bytes(record)
    try:
        EVIDENCE_FILES.write_bytes_new(Path(directory, RECORD_FILE), record_raw)
        EVIDENCE_FILES.fsync_directory(directory)
    except OSError as exc:
        raise ScalarAttemptNonterminal("prelaunch request was not durably written", attempt_id) from exc
    launched = False
    progress_handle = None

    def launch_observer():
        nonlocal launched
        if launched:
            raise ScalarAttemptRejected("producer launch was observed more than once")
        if EVIDENCE_FILES.read_regular(Path(directory, RECORD_FILE)) != record_raw:
            raise ScalarAttemptRejected("producer launch preceded the exact prelaunch request")
        launched = True

    try:
        if proposal_session is not None:
            progress_handle = _open_persistent_worker_progress_log(directory)

            def progress_observer(event):
                if progress_handle is not None:
                    _write_persistent_worker_progress_event(progress_handle, event)

            output = proposal_session.execute(
                prepared["mode"], prepared["driver_input_raw"],
                dispatch_observer=launch_observer, progress_observer=progress_observer)
            witness_bytes = None
        elif prepared["mode"] in ADAPTER.COVERAGE_MODES:
            output, witness_bytes = ADAPTER.run_category_driver(
                prepared["mode"], prepared["driver_input_raw"], prepared["environment"],
                launch_observer=launch_observer)
        else:
            output = ADAPTER.run_category_driver(
                prepared["mode"], prepared["driver_input_raw"], prepared["environment"],
                launch_observer=launch_observer)
            witness_bytes = None
    except ADAPTER.CausalProposalCampaignUnavailable as exc:
        failure = ScalarAttemptNonterminal(
            "producer process did not yield a completed normal-return batch", attempt_id)
        if proposal_session is not None and exc.worker_exit is not None:
            try:
                _record_persistent_worker_exit(record, exc.worker_exit, directory)
            except Exception:
                failure.add_note("Operational worker-exit logs could not be written completely.")
        raise failure from exc
    except Exception as exc:
        raise ScalarAttemptNonterminal(
            "producer process did not yield a completed normal-return batch", attempt_id) from exc
    finally:
        _close_persistent_worker_progress_log(progress_handle, directory)
    if not launched:
        raise ScalarAttemptNonterminal("producer returned without a launch observation", attempt_id)
    try:
        batch = ADAPTER.complete_scalar_return(prepared, output, witness_bytes)
    except (KeyError, TypeError, ValueError) as exc:
        raise ScalarAttemptNonterminal("producer return failed exact boundary validation", attempt_id) from exc
    if output["execution_outcome"] != "COMPLETED":
        raise ScalarAttemptNoNormalReturn(
            "producer declared " + output["execution_outcome"] + "; no complete batch is eligible", attempt_id)
    try:
        state = BATCH_ARCHIVE.archive_batch(batch, os.path.join(directory, "batch"))
        return load_completed_attempt(base_directory, attempt_id, state["manifest_id"])
    except Exception as exc:
        raise ScalarAttemptNonterminal(
            "normal return did not reach a readable complete batch archive", attempt_id) from exc


def supervise_scalar_fusion(
        n_reference, n_raw, *, base_directory, attempt_nonce,
        invocation_ordinal, retry_of_attempt_id=None, environment=None,
        source_mode="source_blind_discovery", proposal_session=None, full_domain=False,
        coverage_method="full_atlas"):
    """Archive one find-one F return or explicitly selected finite-domain method."""
    if type(full_domain) is not bool or (full_domain and proposal_session is not None):
        raise ScalarAttemptRejected(
            "full F-domain selection is Boolean and requires a one-shot producer")
    if (
            proposal_session is not None and
            type(proposal_session) is not
                ADAPTER.CausalProposalCampaignSession):
        raise ScalarAttemptRejected(
            "ordinary scalar F requires the ordinary persistent session")
    prepared = ADAPTER.prepare_scalar_fusion(
        n_reference, n_raw, full_domain=full_domain,
        environment=environment, source_mode=source_mode, coverage_method=coverage_method)
    return _supervise_prepared(
        prepared, base_directory, attempt_nonce, invocation_ordinal,
        retry_of_attempt_id, proposal_session=proposal_session)


def supervise_scalar_braiding(
        parent_verification, *, base_directory, attempt_nonce,
        invocation_ordinal, retry_of_attempt_id=None, environment=None,
        source_mode="source_blind_discovery", proposal_session=None, full_domain=False):
    """Archive one parent-bound R return, optionally over its full finite domain."""
    if type(full_domain) is not bool or (full_domain and proposal_session is not None):
        raise ScalarAttemptRejected(
            "full R-domain selection is Boolean and requires a one-shot producer")
    if (
            proposal_session is not None and
            type(proposal_session) is not
                ADAPTER.CausalProposalCampaignSession):
        raise ScalarAttemptRejected(
            "ordinary scalar R requires the ordinary persistent session")
    upstream_parent = _fusion_parent_binding(parent_verification)
    prepared = ADAPTER.prepare_scalar_braiding(
        upstream_parent["execution"], full_domain=full_domain, environment=environment,
        source_mode=source_mode)
    binding = upstream_parent["binding"]
    if prepared["request"]["body"]["input_artifacts"] != [
            binding["parent_presentation"],
            binding["positive_parent_receipt"]]:
        raise ScalarAttemptRejected(
            "R producer request differs from its archive-qualified parent")
    return _supervise_prepared(
        prepared, base_directory, attempt_nonce, invocation_ordinal,
        retry_of_attempt_id, upstream_parent=upstream_parent,
        proposal_session=proposal_session)


def find_braided_positive(
        n_reference, n_raw, *, base_directory, attempt_nonce, environment=None):
    """Find one fully verified braided witness from an arbitrary scalar N.

    Every returned F and every opened R batch is archived and verified in full.
    Parents/children retain the ordinary exact proposal order; a first proved
    child stops later parent searches. No witness means only that this attempt
    found none, never an empty-locus or exhaustion theorem. Operational failures
    keep their existing typed exceptions and leave the published attempt roots.

    Return process-local handles and verifications, not another result schema.
    The selected pair is (proved F parent, proved complete N/F/R child). Archive
    reopening, identity and downstream export remain their existing operations.
    Ordinary batch verification selects its qualified Python domain or native
    fallback; this search does not require a native verification campaign.
    """
    if not isinstance(base_directory, str) or not base_directory:
        raise ScalarAttemptRejected("braided search output is absent")
    direct, base = EVIDENCE_FILES.resolve_output_path(
        base_directory, os.path.dirname(_HERE), "braided search output")
    if os.path.lexists(base_directory) and (
            direct != base or not os.path.isdir(base) or os.listdir(base)):
        raise ScalarAttemptRejected(
            "braided search requires a fresh nonsymlink output directory")
    environment = VERIFY_ENVIRONMENT.scrub_source_blind(environment)
    result = {"fusion_attempt": None, "fusion_verifications": (),
              "braiding_attempts": [], "selected": None}
    with ADAPTER.CausalProposalCampaignSession(
            session_nonce=attempt_nonce, environment=environment) as proposer:
        fusion = supervise_scalar_fusion(
            n_reference, n_raw, base_directory=base,
            attempt_nonce=attempt_nonce + "-fusion",
            invocation_ordinal=proposer.next_request_ordinal,
            environment=environment, proposal_session=proposer)
        parents = tuple(fusion.verify_many(environment=environment))
        result.update(fusion_attempt=fusion, fusion_verifications=parents)
        for ordinal, parent in enumerate(parents, 1):
            if parent.receipt["body"]["outcome"] != "PROVED":
                continue
            braided = supervise_scalar_braiding(
                parent, base_directory=base,
                attempt_nonce=attempt_nonce + "-braiding-%06d" % ordinal,
                invocation_ordinal=proposer.next_request_ordinal,
                environment=environment, proposal_session=proposer)
            children = tuple(braided.verify_many(
                parent_verification=parent, environment=environment))
            result["braiding_attempts"].append({
                "parent_verification_ordinal": ordinal,
                "attempt": braided, "verifications": children})
            for child in children:
                if child.receipt["body"]["outcome"] == "PROVED":
                    result["selected"] = (parent, child)
                    return result
    return result


def propose_archived_scalar_braiding_coverage_candidate(
        completed_attempt, parent_verification, *, environment=None):
    """Build C8 candidate bytes after a complete R-family archive exists.

    This is deliberately a proposer, not a verifier.  It derives the exact R
    count and solver order from a fresh physical archive load, runs a separate
    count-witness process that never calls the R solver, and returns an
    untrusted coverage candidate plus every witness byte.  The caller must
    separately persist these outputs and invoke C8.
    """
    if type(completed_attempt) is not CompletedScalarAttempt:
        raise ScalarAttemptRejected(
            "braiding coverage proposer requires an exact completed attempt")
    state = _fresh_completed_attempt_state(completed_attempt)
    request = state["request"]
    if request["body"]["solver_route_profile"] != (
            "scalar-hexagon-enumeration-normal-return-batch@v1") or (
            request["body"]["query_kind"] !=
            "enumerate_declared_finite_solution_domain"):
        raise ScalarAttemptRejected(
            "braiding coverage proposer requires the predeclared R-family route")
    upstream = _fusion_parent_binding(parent_verification)
    if state["record"]["body"]["parent"]["binding"] != upstream["binding"]:
        raise ScalarAttemptRejected(
            "braiding coverage proposer parent differs from the R archive")
    try:
        LOCAL_BATCH.validate_fusion_parent(
            upstream["execution"], request_inputs=request["body"]["input_artifacts"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ScalarAttemptRejected(
            "R verifier parent differs from the archived producer request") from exc

    batch = state["batch_state"]["batch"]
    replay_rows = sorted((CI.loads_canonical_document(batch.artifact_bytes(origin_id),
                          "retained scalar origin")["body"]
                          for row in batch.bundle["body"]["proposals"]
                          for origin_id in row["origin_ids"]), key=lambda row: row["solver_index"])
    proposal_references = [
        CI.copy_exact(row["proposal_artifact"]) for row in replay_rows]
    if len({row["artifact_id"] for row in proposal_references}) != len(
            proposal_references):
        raise ScalarAttemptRejected(
            "R-family replay order repeats one exact presentation")

    parent_reference = upstream["binding"]["parent_presentation"]
    parent_receipt = upstream["execution"].receipt
    parent_raw = upstream["execution"].artifact_bytes(
        parent_reference["artifact_id"])
    scientific_environment = VERIFY_ENVIRONMENT.scrub_source_blind(environment)
    with tempfile.TemporaryDirectory(
            prefix="autotqft-braiding-count-candidate-") as temporary:
        parent_path = os.path.join(temporary, "fusion-parent.spec.json")
        output_directory = os.path.join(temporary, "count-candidate")
        with open(parent_path, "xb") as handle:
            handle.write(parent_raw)
        try:
            completed = subprocess.run(
                ADAPTER.category_driver_command(
                    scientific_environment, _BRAIDING_COUNT_DRIVER,
                    parent_path, str(len(replay_rows)), output_directory,
                ),
                cwd=REPO, env=scientific_environment,
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                stderr=None,
                check=False)
        except OSError as exc:
            raise ScalarAttemptRejected(
                "braiding count-candidate process could not start") from exc
        if completed.returncode != 0:
            raise ScalarAttemptRejected(
                "braiding count-candidate process did not close normally")
        coverage_raw = open(os.path.join(
            output_directory, "hexagon-count-candidate.json"), "rb").read()
        try:
            coverage = CI.loads_exact_json(coverage_raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise ScalarAttemptRejected(
                "braiding count candidate is not exact JSON") from exc
        if CI.canonical_bytes(coverage) != coverage_raw:
            raise ScalarAttemptRejected(
                "braiding count candidate is not canonical")
        witness_bytes = {}
        witness = coverage.get("witness")
        if witness is not None:
            logical_name = witness.get("file")
            if logical_name != "hexagon-count-witness.json":
                raise ScalarAttemptRejected(
                    "braiding count witness acquired an unexpected path")
            witness_path = os.path.join(output_directory, logical_name)
            try:
                witness_bytes[logical_name] = open(witness_path, "rb").read()
            except OSError as exc:
                raise ScalarAttemptRejected(
                    "braiding count witness is absent") from exc
    try:
        candidate = R_COVERAGE.build_candidate(
            request, parent_reference, parent_receipt,
            proposal_references, coverage, witness_bytes,
            empty_locus=not proposal_references)
    except (KeyError, TypeError, ValueError) as exc:
        raise ScalarAttemptRejected(
            "braiding count output did not form an exact coverage candidate") \
            from exc
    return candidate, witness_bytes
