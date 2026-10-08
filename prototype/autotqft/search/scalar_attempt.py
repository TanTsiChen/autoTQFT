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
from autotqft.verification import environment as VERIFY_ENVIRONMENT
from autotqft.evidence import category_record as CATEGORY
from autotqft.backends.category_execution import CategoryVerificationSession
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
        route = request["solver_route_profile"]
        if route not in {
                "scalar-pentagon-normal-return-batch@v1",
                "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1",
                "scalar-pentagon-main-slice-normal-return-batch@v1",
                "scalar-hexagon-normal-return-batch@v1",
                "scalar-hexagon-enumeration-normal-return-batch@v1"}:
            raise ValueError("unsupported archived scalar route")
        expected_inputs = (["complete-exact-n-presentation@v1"] if route.startswith("scalar-pentagon-")
                           else [ADAPTER.FUSION_PRESENTATION_PROFILE])
        if [ref["artifact_schema"] for ref in request["input_artifacts"]] != expected_inputs:
            raise ValueError("attempt input schemas changed")
        session = body["producer_session"]
        if session is not None:
            ADAPTER.validate_snapshot_manifest(session)
        parent = body["parent"]
        if route.startswith("scalar-pentagon-"):
            if parent is not None:
                raise ValueError("F query acquired an upstream parent")
        else:
            if type(parent) is not dict or set(parent) != {"record", "bundle", "category_record", "binding"}:
                raise ValueError("R query lacks its exact archived parent")
            # A fusion parent has no parent of its own: recursive R ancestry is
            # outside this contract and is rejected before descending.
            if parent["record"]["body"]["parent"] is not None:
                raise ValueError("R query substituted a braided parent")
            parent_record = validate_record(parent["record"])
            parent_request = parent_record["body"]["request"]
            if not parent_request["solver_route_profile"].startswith("scalar-pentagon-"):
                raise ValueError("R query parent is not an F query")
            bundle = COMPLETION.validate_bundle(parent["bundle"], parent_request)
            proof = REFERENCE.validate(parent["category_record"])
            inputs = request["input_artifacts"]
            binding = {
                "parent_attempt_id": parent_record["attempt_id"],
                "parent_attempt_record": record_reference(parent_record),
                "parent_proposal_bundle": COMPLETION.bundle_reference(bundle, parent_request),
                "parent_presentation": inputs[0],
                "positive_parent_record": proof,
            }
            if (parent["binding"] != binding or
                    bundle["execution_outcome"] != "COMPLETED" or
                    inputs[0] not in [r["proposal_artifact"] for r in bundle["proposals"]] or
                    proof["artifact_schema"] != CATEGORY.FORMAT):
                raise ValueError("R request changed its complete F return or positive parent record")
        return record
    except ScalarAttemptRejected:
        raise
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise ScalarAttemptRejected("invalid scalar attempt request or parent snapshot") from exc


def _build_record(prepared, nonce, ordinal, retry, parent, session):
    if session is not None and (type(session) is not ADAPTER.CausalProposalCampaignSession or
            session.next_request_ordinal != ordinal):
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
    route = request["solver_route_profile"]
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
    """Original category evidence and its checked complete-batch occurrence."""

    _base_directory: str
    attempt_id: str
    _batch_manifest_id: str
    _record_raw: bytes
    proposal_id: str
    _selection_raw: bytes
    category_record: CATEGORY.CategoryRecord
    _route: str

    verification_after_complete_archive_observed = True
    archive_observation_authority = causal_invocation_provenance_authority = False
    scientific_authority = release_authority = writer_authority = product_authority = False

    @property
    def selection(self):
        return CI.loads_canonical_document(self._selection_raw, "archived proposal selection")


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
    """Retain original records in the existing attempt summary, in full order."""
    if type(attempt) is not CompletedScalarAttempt or role not in {"fusion", "braiding"}:
        raise ScalarAttemptRejected("verified attempt or role is invalid")
    verifications = tuple(verifications)
    modes = {"fusion"} | ADAPTER.COVERAGE_MODES if role == "fusion" else {"braiding"}
    if (_mode(attempt.record["body"]["request"]) not in modes or
            any(type(row) is not ArchivedScalarVerification for row in verifications) or
            tuple(row.proposal_id for row in verifications) != attempt.proposal_ids):
        raise ScalarAttemptRejected("verified attempt omitted, reordered or replaced a proposal")
    rows, raw_by_id = [], {}
    for verification in verifications:
        if (verification.attempt_id != attempt.attempt_id or
                verification._batch_manifest_id != attempt.batch_manifest_id or
                verification._record_raw != attempt._record_raw):
            raise ScalarAttemptRejected("verification belongs to another archived attempt")
        reference, proof = verification.selection["proposal_artifact"], verification.category_record
        if (not isinstance(proof, CATEGORY.CategoryRecord) or
                proof.scope != ("NF" if role == "fusion" else "NFR") or
                reference["artifact_id"] != verification.proposal_id):
            raise ScalarAttemptRejected("verification changed its proposal or scope")
        _reference_matches_raw(reference, proof.input_bytes, "verified archived proposal")
        raw_by_id[verification.proposal_id] = proof.input_bytes
        rows.append(dict(proposal_artifact=reference, record=proof.raw.decode("utf-8")))
    return raw_by_id, dict(attempt_record_reference=record_reference(attempt.record),
        proposal_bundle=attempt.proposal_bundle_reference, records=rows)


def validate_verification_summary(summary, role):
    """Read the original category records; the batch separately fixes completeness."""
    if (role not in {"fusion", "braiding"} or type(summary) is not dict or
            set(summary) != {"attempt_record_reference", "proposal_bundle", "records"} or
            type(summary["records"]) is not list):
        raise ScalarAttemptRejected("invalid verification summary")
    try:
        for name, schema in (("attempt_record_reference", RECORD_SCHEMA),
                             ("proposal_bundle", COMPLETION.BUNDLE_SCHEMA)):
            REFERENCE.validate(summary[name])
            if summary[name]["artifact_schema"] != schema:
                raise ValueError("archive type changed")
        proofs, ids = [], []
        for row in summary["records"]:
            if type(row) is not dict or set(row) != {"proposal_artifact", "record"}:
                raise ValueError("invalid original record binding")
            proof = CATEGORY.CategoryRecord.load(row["record"].encode("utf-8"))
            if proof.scope != ("NF" if role == "fusion" else "NFR"):
                raise ValueError("category proof has another scope")
            _reference_matches_raw(row["proposal_artifact"], proof.input_bytes, "recorded proposal")
            proofs.append(proof)
            ids.append(row["proposal_artifact"]["artifact_id"])
        if ids != sorted(set(ids)):
            raise ValueError("recorded proposals repeated or reordered")
        return proofs
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise ScalarAttemptRejected("invalid original category evidence") from exc


def reopen_recorded_verifications(summary, base_directory, role):
    """Join every original category record to its complete archived return."""
    proofs = validate_verification_summary(summary, role)
    state = _open_completed_attempt_state(base_directory,
        summary["attempt_record_reference"]["artifact_id"], summary["proposal_bundle"]["artifact_id"])
    modes = {"fusion"} | ADAPTER.COVERAGE_MODES if role == "fusion" else {"braiding"}
    if (_mode(state["request"]) not in modes or
            record_reference(state["record"]) != summary["attempt_record_reference"] or
            state["batch_state"]["root_reference"] != summary["proposal_bundle"] or
            [row["proposal_artifact"] for row in summary["records"]] !=
            [row["proposal_artifact"] for row in state["batch_state"]["batch"].bundle["proposals"]]):
        raise ScalarAttemptRejected("recorded attempt differs from its complete archive")
    raws = {key: state["batch_state"]["batch"].artifact_bytes(key) for key in state["proposal_ids"]}
    for row, proof in zip(summary["records"], proofs):
        if raws[row["proposal_artifact"]["artifact_id"]] != proof.input_bytes:
            raise ScalarAttemptRejected("proof input differs from its original proposal")
        _check_record_parent(proof, state)
    state["category_records"] = proofs
    return state, raws

def reopen_archive_qualified_verifications(verifications):
    """Reopen each complete attempt once, then check every supplied occurrence.

    The state belongs only to this call. Every wrapper, selection, category record and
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


def _check_record_parent(proof, state):
    """Bind an R extension to the exact NF proof selected before this attempt."""
    expected = state["record"]["body"]["parent"]
    parent = proof.fusion_parent
    if expected is None:
        if proof.scope != "NF" or parent is not None:
            raise ScalarAttemptRejected("F verification acquired a parent or wrong scope")
    elif (proof.scope != "NFR" or parent is None or
            CATEGORY.reference(parent) != expected["category_record"]):
        raise ScalarAttemptRejected("R verification changed its original NF proof")
    elif state["request"]["input_artifacts"] != [expected["binding"]["parent_presentation"]]:
        raise ScalarAttemptRejected("R verification changed its mathematical input")
    if parent is not None:
        _reference_matches_raw(expected["binding"]["parent_presentation"],
                               parent.input_bytes, "original NF proof input")

def _artifact_binding(reopened):
    state = reopened["state"]
    return {
        "attempt_id": state["attempt_id"],
        "attempt_record": CI.copy_exact(record_reference(state["record"])),
        "proposal_bundle": CI.copy_exact(state["batch_state"]["root_reference"]),
        "presentation": CI.copy_exact(reopened["proposal_reference"]),
        "category_record": CATEGORY.reference(reopened["category_record"]),
    }


def reopen_braided_occurrences(occurrences):
    """Open each complete F/R archive once and bind every positive occurrence.

    This search boundary owns original attempt/parent and complete NF/NFR record joins.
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
        if fusion["category_record"].outcome != "PROVED" or braided["category_record"].outcome != "PROVED":
            raise ScalarAttemptRejected("identity requires complete positive NF/NFR records")
        parent = braided["state"]["record"]["body"]["parent"]
        # Equal presentation/proof bytes from another attempt do not make
        # that attempt the original producer parent of this R occurrence.
        if (parent["record"] != fusion["state"]["record"] or
                parent["bundle"] != fusion["state"]["batch_state"]["batch"].bundle or
                parent["category_record"] != CATEGORY.reference(fusion["category_record"]) or
                braided["category_record"].fusion_parent.raw != fusion["category_record"].raw):
            raise ScalarAttemptRejected("braided occurrence changed its original F attempt or proof")
        prepared.append({"occurrence_id": row["occurrence_id"],
            "fusion_archive_binding": _artifact_binding(fusion),
            "braided_archive_binding": _artifact_binding(braided),
            "braided_raw": braided["proposal_raw"]})
    return prepared


def _verification_from_state(verification, state):
    if (state["record_raw"] != verification._record_raw or
            state["request"]["solver_route_profile"] != verification._route):
        raise ScalarAttemptRejected("upstream verification changed its original attempt")
    batch = state["batch_state"]["batch"]
    selection, = BATCH_ARCHIVE.select(batch, [verification.proposal_id])
    if CI.canonical_bytes(selection) != verification._selection_raw:
        raise ScalarAttemptRejected("upstream verification selection changed")
    proof = verification.category_record
    if not isinstance(proof, CATEGORY.CategoryRecord):
        raise ScalarAttemptRejected("upstream verification lacks original category evidence")
    raw = batch.artifact_bytes(verification.proposal_id)
    if proof.input_bytes != raw:
        raise ScalarAttemptRejected("upstream proof differs from its archived proposal")
    _check_record_parent(proof, state)
    return dict(state=state, selection=selection, proposal_reference=selection["proposal_artifact"],
                proposal_raw=raw, category_record=proof)


def _fusion_parent_binding(parent_verification):
    reopened, = reopen_archive_qualified_verifications([parent_verification])
    proof = reopened["category_record"]
    if proof.scope != "NF" or proof.outcome != "PROVED":
        raise ScalarAttemptRejected("R parent needs complete positive NF evidence")
    state = reopened["state"]
    binding = dict(parent_attempt_id=state["attempt_id"],
        parent_attempt_record=record_reference(state["record"]),
        parent_proposal_bundle=state["batch_state"]["root_reference"],
        parent_presentation=reopened["proposal_reference"],
        positive_parent_record=CATEGORY.reference(proof))
    return dict(binding=binding, category_record=proof, snapshot=dict(
        record=state["record"], bundle=state["batch_state"]["batch"].bundle,
        category_record=CATEGORY.reference(proof), binding=binding))


def verify_many_archived_proposals(
        completed_attempt, proposal_ids=None, *, parent_verification=None,
        environment=None, verifier_session=None):
    """Verify the selected original bytes, returning one independent record each.

    A supplied session reuses execution, not verdicts. An omitted session is
    scoped to this batch. Empty selection launches nothing; a selected subset
    grants no coverage or exhaustion claim. Every R result retains its full NF
    parent; attempt provenance stays here, outside mathematical verification.
    """
    if type(completed_attempt) is not CompletedScalarAttempt:
        raise ScalarAttemptRejected("verification requires a completed attempt")
    if verifier_session is not None and not isinstance(verifier_session, CategoryVerificationSession):
        raise ScalarAttemptRejected("verification requires a category execution session")
    try:
        ids = BATCH_ARCHIVE.selection_ids(proposal_ids)
        state = _fresh_completed_attempt_state(completed_attempt)
        selected = BATCH_ARCHIVE.select(state["batch_state"]["batch"], ids)
    except (TypeError, ValueError) as exc:
        raise ScalarAttemptRejected("invalid selection from the complete archive") from exc
    if not selected:
        return ()
    braided = _mode(state["request"]) == "braiding"
    parent = None
    if braided:
        upstream = _fusion_parent_binding(parent_verification)
        if state["record"]["body"]["parent"]["binding"] != upstream["binding"]:
            raise ScalarAttemptRejected("R verification substituted its original F attempt")
        parent = upstream["category_record"]
    elif parent_verification is not None:
        raise ScalarAttemptRejected("F verification has no parent")
    inputs = [state["batch_state"]["batch"].artifact_bytes(row["proposal_artifact"]["artifact_id"])
              for row in selected]
    options = dict(braided=braided, fusion_parent=parent)
    if verifier_session is None:
        with CategoryVerificationSession(environment=environment) as session:
            records = session.verify_many(inputs, **options)
    else:
        records = verifier_session.verify_many(inputs, **options)
    if len(records) != len(selected):
        raise ScalarAttemptRejected("verification lost a selected proposal")
    result = []
    for row, raw, proof in zip(selected, inputs, records):
        if (not isinstance(proof, CATEGORY.CategoryRecord) or proof.input_bytes != raw or
                proof.scope != ("NFR" if braided else "NF")):
            raise ScalarAttemptRejected("verification changed its input or scope")
        _check_record_parent(proof, state)
        result.append(ArchivedScalarVerification(
            state["base_directory"], state["attempt_id"], state["batch_manifest_id"],
            state["record_raw"], row["proposal_artifact"]["artifact_id"],
            CI.canonical_bytes(row), proof, state["request"]["solver_route_profile"]))
    return tuple(result)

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

            returned = proposal_session.execute(
                prepared["mode"], prepared["driver_input_raw"],
                dispatch_observer=launch_observer, progress_observer=progress_observer)
        else:
            returned = ADAPTER.run_category_driver(
                prepared["mode"], prepared["driver_input_raw"], prepared["environment"],
                launch_observer=launch_observer)
        output, witness_bytes = (returned if prepared["mode"] in ADAPTER.COVERAGE_MODES
                                 else (returned, None))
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
    if type(full_domain) is not bool:
        raise ScalarAttemptRejected("full F-domain selection must be Boolean")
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
    if type(full_domain) is not bool:
        raise ScalarAttemptRejected("full R-domain selection must be Boolean")
    if (
            proposal_session is not None and
            type(proposal_session) is not
                ADAPTER.CausalProposalCampaignSession):
        raise ScalarAttemptRejected(
            "ordinary scalar R requires the ordinary persistent session")
    upstream_parent = _fusion_parent_binding(parent_verification)
    binding = upstream_parent["binding"]
    parent_reference = binding["parent_presentation"]
    prepared = ADAPTER.prepare_scalar_braiding(
        parent_reference, upstream_parent["category_record"].input_bytes,
        full_domain=full_domain, environment=environment,
        source_mode=source_mode)
    if prepared["request"]["input_artifacts"] != [parent_reference]:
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
    Search parents/children by first occurrence in the solver's complete return,
    not by artifact address; a first proved child stops later parent searches.
    Verification tuples and their ordinals retain the archive's inventory order.
    No witness means only that this attempt
    found none, never an empty-locus or exhaustion theorem. Operational failures
    keep their existing typed exceptions and leave the published attempt roots.

    Return process-local handles and verifications, not another result schema.
    The selected pair is (proved F parent, proved complete N/F/R child). Archive
    reopening, identity and downstream export remain their existing operations.
    One independent verification session shares execution across the opened
    batches; native work starts only when the mathematical input requires it.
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

    def returned_order(attempt, verifications):
        positions = {}
        for position, row in enumerate(attempt.reopen_proposal_batch().materializations):
            positions.setdefault(row["proposal_artifact"]["artifact_id"], position)
        return sorted(enumerate(verifications, 1),
                      key=lambda item: positions[item[1].proposal_id])

    with ADAPTER.CausalProposalCampaignSession(
            session_nonce=attempt_nonce, environment=environment) as proposer, \
            CategoryVerificationSession(environment=environment) as verifier:
        fusion = supervise_scalar_fusion(
            n_reference, n_raw, base_directory=base,
            attempt_nonce=attempt_nonce + "-fusion",
            invocation_ordinal=proposer.next_request_ordinal,
            environment=environment, proposal_session=proposer)
        parents = tuple(fusion.verify_many(environment=environment, verifier_session=verifier))
        result.update(fusion_attempt=fusion, fusion_verifications=parents)
        for ordinal, parent in returned_order(fusion, parents):
            if parent.category_record.outcome != "PROVED":
                continue
            braided = supervise_scalar_braiding(
                parent, base_directory=base,
                attempt_nonce=attempt_nonce + "-braiding-%06d" % ordinal,
                invocation_ordinal=proposer.next_request_ordinal,
                environment=environment, proposal_session=proposer)
            children = tuple(braided.verify_many(
                parent_verification=parent, environment=environment, verifier_session=verifier))
            result["braiding_attempts"].append({
                "parent_verification_ordinal": ordinal,
                "attempt": braided, "verifications": children})
            for _, child in returned_order(braided, children):
                if child.category_record.outcome == "PROVED":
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
    if request["solver_route_profile"] != (
            "scalar-hexagon-enumeration-normal-return-batch@v1") or (
            request["query_kind"] !=
            "enumerate_declared_finite_solution_domain"):
        raise ScalarAttemptRejected(
            "braiding coverage proposer requires the predeclared R-family route")
    upstream = _fusion_parent_binding(parent_verification)
    if state["record"]["body"]["parent"]["binding"] != upstream["binding"]:
        raise ScalarAttemptRejected(
            "braiding coverage proposer parent differs from the R archive")
    try:
        if request["input_artifacts"] != [upstream["binding"]["parent_presentation"]]:
            raise ValueError("R request changed its mathematical F input")
    except (KeyError, TypeError, ValueError) as exc:
        raise ScalarAttemptRejected(
            "R verifier parent differs from the archived producer request") from exc

    batch = state["batch_state"]["batch"]
    replay_rows = batch.materializations
    proposal_references = [
        CI.copy_exact(row["proposal_artifact"]) for row in replay_rows]
    if len({row["artifact_id"] for row in proposal_references}) != len(
            proposal_references):
        raise ScalarAttemptRejected(
            "R-family replay order repeats one exact presentation")

    parent_reference = upstream["binding"]["parent_presentation"]
    parent_record = upstream["category_record"]
    parent_raw = parent_record.input_bytes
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
            request, parent_reference, parent_record,
            proposal_references, coverage, witness_bytes,
            empty_locus=not proposal_references)
    except (KeyError, TypeError, ValueError) as exc:
        raise ScalarAttemptRejected(
            "braiding count output did not form an exact coverage candidate") \
            from exc
    return candidate, witness_bytes
