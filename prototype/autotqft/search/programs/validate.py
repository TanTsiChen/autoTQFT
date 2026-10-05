"""Worker accounting for candidate execution and optional identity comparisons.

Complete method and constructed data use the same closed verifier/proof store.
Research parameters select mathematical constructors before that boundary. The Worker accounts for
their typed proofs, not rediscovered files or exception-carried verdicts;
method provenance and optional identity remain separate research records.
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
import re
import resource
import tempfile
import time
from types import SimpleNamespace

from autotqft.completion import ConstructionUnsupported
from autotqft.completion import contract as COMPLETION_CONTRACT
from autotqft.evidence import exact_json as CI, files as FILES, reference as REFERENCE
from autotqft.evidence import category_contract as CONTRACT, construction as CONSTRUCTION
from autotqft.identity import complete_scalar as SCALAR_IDENTITY
from autotqft.identity import presentation_pair as PAIR
from autotqft.identity import selected_partition as PARTITION
from autotqft.search import candidate as CANDIDATE, execution as EXECUTION
from autotqft.search.programs import AUTHORITY, parameters
from autotqft.search.programs.method_development import candidate_outcome, PRIOR_REPORT_SELECTION
from autotqft.search.programs.retained import retained_roots
from autotqft.verification import closed_object as CLOSED
from autotqft.verification import receipt as RECEIPT

def _children_cpu_seconds():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def _chain(exc):
    """Read the complete selected cause chain; cycles, not depth, end a walk."""
    chain, seen = [], set()
    while exc is not None and id(exc) not in seen:
        seen.add(id(exc))
        chain.append(exc)
        exc = exc.__cause__ if exc.__cause__ is not None else exc.__context__
    return chain


def classify(exc):
    """Classify a failed operation; never derive a verifier verdict from text.

    Parameter/domain failures keep their owning types. Nested operational
    causes remain nonresults. Verification outcomes come from the attempt's
    bound execution, not an exception.
    """
    chain = _chain(exc)
    reason = _reason(chain)
    if any(isinstance(e, (RuntimeError, OSError, MemoryError)) and
           not isinstance(e, ConstructionUnsupported) for e in chain):
        return "unresolved", reason
    if any(isinstance(e, ConstructionUnsupported) for e in chain):
        return "unsupported", reason
    if any(isinstance(e, CANDIDATE.ParameterRejected) for e in chain):
        return "verifier_rejection", reason
    return "unresolved", reason


_OWNER_PREFIXES = ("ParameterRejected", "ConstructionUnsupported", "FiniteSymmetry", "CompleteScalar", "ClosedScalar", "ClosedObject", "ExactBackend", "MatrixPairEquivalence")


def _reason(chain):
    """One line from the deepest owner-typed exception; a foreign exception contributes its class name only (no paths, no commands)."""
    typed = [e for e in chain if type(e).__name__.startswith(_OWNER_PREFIXES)]
    innermost = chain[-1]
    if typed:
        owner = typed[-1]
        tail = "" if owner is innermost else " (%s)" % type(innermost).__name__
        return "%s: %s%s" % (type(owner).__name__, str(owner).split("\n", 1)[0][:512], tail)
    return type(innermost).__name__


def _complete_input(record, run_root):
    profile = record["categorical_profile"]
    if profile not in CLOSED.PROPOSITION_PROFILES:
        raise ValueError("unsupported complete-input profile")
    raw = FILES.read_regular(Path(CANDIDATE.resolve_file(run_root, record["artifact"])))
    spec, auxiliary = CONTRACT.complete_input(CI.loads_canonical_document(raw),
                                              braided=profile == "braided_fusion_category")
    return spec, CI.canonical_bytes(spec), auxiliary


def parameter_input(record, run_root):
    """Read an original research parameter without constructing its output."""
    path = Path(CANDIDATE.resolve_file(run_root, record["artifact"]))
    candidate = CI.loads_canonical_document(FILES.read_regular(path))
    candidate, parameter, _raw = CANDIDATE.load_parameter_candidate(candidate, root=path.parent)
    if (candidate["candidate_record_id"] != record["candidate_record_id"] or
            candidate["body"]["origin"]["coordinate_lane"] != "symmetry_coordinate"):
        raise ValueError("structured input changed its recorded research occurrence")
    payload = candidate["body"]["payload"]
    reference = {"schema": REFERENCE.SCHEMA,
                 "artifact_id": "source-parameter-sha256-" + payload["sha256"],
                 "artifact_schema": payload["payload_schema"], "media_type": payload["media_type"],
                 "byte_count": payload["byte_length"], "sha256": payload["sha256"]}
    return parameter, reference


def _verify_input(record, run_root, proof_output, attempt):
    """Resolve research input, then use one mathematical verification product."""
    information = None
    if "categorical_profile" in record:
        spec, raw, auxiliary = _complete_input(record, run_root)
        profile = record["categorical_profile"]
    else:
        attempt.stage = "completion"
        parameter, attempt.parameter_reference = parameter_input(record, run_root)
        spec, presentation, construction, auxiliary = EXECUTION.resolve_parameter(parameter)
        profile = {"complete-exact-nfr-presentation@v1": "braided_fusion_category",
                   "complete-exact-nf-presentation@v1": "fusion_category"}[presentation]
        raw = CI.canonical_bytes(spec)
        if construction is not None:
            information = {key: value for key, value in construction["body"].items() if key != "spec"}
    attempt.stage = "verification"
    schema = "complete-exact-%s-presentation@v1" % (
        "nfr" if profile == "braided_fusion_category" else "nf")
    subject = COMPLETION_CONTRACT.artifact_reference(raw, schema)
    inputs = {target: CI.canonical_bytes(auxiliary[source]) for source, target in (
        ("splitting_basis", "splitting_basis_raw"),
        ("coefficient_coordinates", "coefficient_home_raw"),
        ("near_group_source", "near_group_source_raw")) if source in auxiliary}
    attempt.execution = CLOSED.execute_closed_presentation(subject, raw, profile, **inputs)
    body = attempt.execution.receipt["body"]
    if (body["subject"] != subject or body["proposition_profile"] != CLOSED.PROPOSITION_PROFILES[profile] or
            CI.canonical_bytes(CLOSED.read_presentation_inputs(attempt.execution)) !=
            CI.canonical_bytes({"spec": spec, **auxiliary})):
        raise CLOSED.ClosedObjectRejected("complete verification returned a different mathematical input or profile")
    attempt.stage = "retention"
    attempt.retained_verification = CLOSED.persist_closed_execution(attempt.execution, proof_output)
    if attempt.execution.receipt["body"]["outcome"] != "PROVED":
        attempt.stage = "verification"
        return None
    if information is not None:
        CONSTRUCTION.retain(proof_output, attempt.retained_verification, information,
                            source=attempt.parameter_reference)
    attempt.stage = "retention"


@parameters({
    "type": "object",
    "properties": {"candidate_record_id": {"type": "string", "description": "A run-local input record id returned by a proposal or method experiment."}},
    "required": ["candidate_record_id"],
})
def validate_candidate(params, worker, program):
    """Verify and retain one complete category; identity is a separate optional identify call."""
    from autotqft.dshworker import WorkerRefused
    record_id = params.get("candidate_record_id")
    if not isinstance(record_id, str) or not record_id:
        raise WorkerRefused("invalid_request", "candidate_record_id must be a nonempty string")
    record = next((r for r in worker.ledger["candidates"] if r.get("candidate_record_id") == record_id), None)
    if record is None:
        raise WorkerRefused("invalid_request", "unknown candidate record id in this run")
    # In the free-exploration union every program's validate verb is served;
    # a candidate crosses validation only through the verb of the program
    # that wrote it, so program-owned follow-up (method-development's
    # experiment and feedback accounting) is never bypassed.
    owner = record.get("program")
    if isinstance(owner, str) and owner != program.manifest["name"]:
        raise WorkerRefused("invalid_request", "candidate %s was written by program %s; validate it through that program's validate verb"
                            % (record_id[:48], owner))
    supplied = "categorical_profile" in record
    ordinal = len(worker.ledger["validations"]) + 1
    proof_output = worker.run_root / "verification" / ("%04d" % ordinal)
    proof_output.parent.mkdir(parents=True, exist_ok=True)
    started = time.time()
    cpu0 = time.process_time()
    children0 = _children_cpu_seconds()
    entry = {"ordinal": ordinal, "candidate_record_id": record_id, "requested_by": "model",
             "stage": "verification" if supplied else "completion", "outcome": "unresolved", "seconds": 0.0, "cpu_seconds": 0.0,
             "verifier_cpu_seconds": 0.0, "verification_proved": False,
             "verification_outcome": None, "verification_receipt_id": None,
             "complete_verification_root": None,
             "identity_wall_budget_seconds": None}
    attempt = SimpleNamespace(stage="verification" if supplied else "completion", execution=None,
                              retained_verification=None, parameter_reference=None)
    # The candidate summary follows the current attempt; earlier successes
    # remain independently readable in their validation rows and retained roots.
    record["outcome"] = entry["outcome"]
    record.pop("identity_id", None)
    record.pop("retained_root_reference", None)
    worker.ledger["validations"].append(entry)
    worker.checkpoint()  # the in-flight validation is visible on disk while the owners run
    try:
        _verify_input(record, worker.run_root, proof_output, attempt)
    except Exception as exc:  # An operation failed, not a mathematical verdict.
        entry["outcome"], entry["reason"] = classify(exc)
        entry["stage"] = attempt.stage
        if attempt.stage != "completion":
            entry["outcome"] = "unresolved"
        record["outcome"] = entry["outcome"]
    finally:
        if attempt.parameter_reference is not None:
            entry["parameter_reference"] = attempt.parameter_reference
        if "retained_root_reference" not in entry:
            entry["stage"] = attempt.stage
        # The writer already checked and reopened these exact bytes. Retain
        # that returned execution, including on a later failure/interruption;
        # never scan a path which might belong to an earlier attempt.
        execution = attempt.retained_verification
        if execution is not None:
            outcome = execution.receipt["body"]["outcome"]
            entry["verification_proved"] = outcome == "PROVED"
            entry["verification_outcome"] = outcome
            entry["verification_receipt_id"] = execution.receipt["receipt_id"]
            entry["complete_verification_root"] = "verification/%04d" % ordinal
            if outcome == "PROVED":
                entry["retained_root"] = entry["complete_verification_root"]
                entry["retained_root_reference"] = execution.receipt["receipt_id"]
                entry["outcome"] = "verifier_positive"
                entry["identity"] = None
                if "reason" not in entry:
                    entry["reason"] = "complete category and proof retained"
                record["outcome"] = entry["outcome"]
                record["retained_root_reference"] = execution.receipt["receipt_id"]
            if outcome != "PROVED":
                kernel = RECEIPT.recorded_kernel(execution.receipt, execution.artifact_bytes,
                                                 schema=CLOSED.KERNEL_SCHEMA)
                entry["outcome"] = {"DISPROVED": "verifier_rejection",
                                    "INPUT_INVALID": "verifier_rejection",
                                    "UNSUPPORTED": "unsupported"}.get(outcome, "unresolved")
                entry["stage"] = attempt.stage
                entry["reason"] = outcome + ": " + kernel["detail"]
                record["outcome"] = entry["outcome"]
        if attempt.execution is not None and execution is None:
            entry["outcome"] = record["outcome"] = "unresolved"
        entry["seconds"] = round(time.time() - started, 3)
        entry["cpu_seconds"] = round(time.process_time() - cpu0, 3)
        entry["verifier_cpu_seconds"] = round(_children_cpu_seconds() - children0, 3)
    _refresh_identity_comparisons(worker.ledger["validations"])
    return _validation_view(entry)


def _refresh_identity_comparisons(validations):
    """Keep occurrence summaries correct even when identification is out of order."""
    previous = {}
    for entry in validations:
        identity = entry.get("identity")
        key = (identity["domain"], identity["id"]) if identity else None
        prior = list(previous.get(key, ())) if key else []
        entry["identity_comparison"] = {
            "scope": "earlier successful validations in this run and identity domain",
            "status": ("duplicate" if prior else "first_observed") if key else "not_computed",
            "prior_validation_ordinals": prior, "novelty_assessed": False,
        }
        if key:
            previous.setdefault(key, []).append(entry["ordinal"])


def _validation_view(entry):
    """One research occurrence, with validity and optional identity kept distinct."""
    return {"authority": AUTHORITY, "candidate_record_id": entry["candidate_record_id"],
            "validation_ordinal": entry["ordinal"], "outcome": entry["outcome"],
            "stage_reached": entry["stage"], "verification_proved": entry["verification_proved"],
            "verification_outcome": entry["verification_outcome"],
            "verification_receipt_id": entry["verification_receipt_id"],
            "reason": entry.get("reason"),
            "retained_root_reference": entry.get("retained_root_reference"),
            "identity": ({"status": "computed", **entry["identity"]}
                         if entry.get("identity") else {"status": "not_computed"}),
            **({"identity_evidence": entry["identity_evidence"]} if "identity_evidence" in entry else {}),
            **({"identification": entry["identification"]} if "identification" in entry else {}),
            "identity_comparison": entry["identity_comparison"],
            "complete_verification_root": entry["complete_verification_root"],
            "retained_root": entry.get("retained_root"),
            "seconds": entry["seconds"],
            "verifier_cpu_seconds": entry["verifier_cpu_seconds"],
            "identity_wall_budget_seconds": entry["identity_wall_budget_seconds"]}


@parameters({"type": "object", "properties": {
    "validation_ordinal": {"type": "integer", "minimum": 1,
        "description": "The complete positive validation returned by validate; its proof is reused without verification."},
    "seconds": {"type": "number", "exclusiveMinimum": 0,
        "description": "Optional identity wall budget; otherwise use the launch identity budget. No identity implies no novelty claim."},
}, "required": ["validation_ordinal"]})
def identify_candidate(params, worker, program):
    """Optionally identify an existing scalar N/F/R proof; failures and retries never rerun its verifier."""
    from autotqft.dshworker import WorkerRefused
    ordinal = params.get("validation_ordinal")
    if type(ordinal) is not int or not 1 <= ordinal <= len(worker.ledger["validations"]):
        raise WorkerRefused("invalid_request", "select one existing validation ordinal")
    entry = worker.ledger["validations"][ordinal - 1]
    record = next((row for row in worker.ledger["candidates"]
                   if row.get("candidate_record_id") == entry["candidate_record_id"]), None)
    if record is None or record.get("program", program.manifest["name"]) != program.manifest["name"]:
        raise WorkerRefused("invalid_request", "identify through the program that owns this input")
    if not entry.get("verification_proved") or entry.get("retained_root") != "verification/%04d" % ordinal:
        raise WorkerRefused("invalid_request", "identification requires an independently retained complete positive proof")
    environment = dict(os.environ)
    if "seconds" in params:
        seconds = params["seconds"]
        if type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds <= 0:
            raise WorkerRefused("invalid_request", "identity seconds must be positive and finite")
        environment["AUTOTQFT_IDENTITY_WALL_SECONDS"] = str(seconds)
    started, cpu0, children0 = time.monotonic(), time.process_time(), _children_cpu_seconds()
    result = {"status": "unresolved", "reason": "identification interrupted; the complete proof is unchanged"}
    try:
        path = CANDIDATE.resolve_file(worker.run_root, entry["retained_root"] + "/RECEIPT.json")
        execution = CLOSED.reopen_closed_execution(Path(path).parent)
        receipt = execution.receipt
        if (receipt["receipt_id"] != entry.get("verification_receipt_id") or
                receipt["receipt_id"] != entry.get("retained_root_reference") or
                receipt["body"]["outcome"] != "PROVED"):
            raise ValueError("identification changed its original positive proof")
        inputs = CLOSED.read_presentation_inputs(execution)
        spec = inputs["spec"]
        if (receipt["body"]["proposition_profile"] != "braided-fusion-category-validity@v1" or
                spec["indexing"] != "scalar@v1"):
            raise ConstructionUnsupported("scalar identity requires complete scalar N/F/R; use scoped matrix comparison for matrix proofs")
        raw = CI.canonical_bytes(spec)
        relative = "identities/%04d.json" % ordinal
        proof_reference = RECEIPT.document_reference(receipt)
        evidence = entry.get("identity_evidence")
        if evidence is not None:
            if evidence.get("path") != relative or evidence.get("verification") != proof_reference:
                raise ValueError("identity does not bind this original proof")
            identity_raw = FILES.read_regular(Path(CANDIDATE.resolve_file(worker.run_root, relative)))
            kernel = CI.loads_canonical_document(identity_raw)
            if evidence.get("kernel") != REFERENCE.build("identity-%d" % ordinal, kernel["schema"], identity_raw):
                raise ValueError("recorded identity bytes changed")
            SCALAR_IDENTITY.validate_complete_scalar_braided_identity_kernel(raw, kernel)
        else:
            entry["identity_wall_budget_seconds"] = SCALAR_IDENTITY.wall_budget_seconds(environment)
            kernel = SCALAR_IDENTITY.compute_complete_scalar_braided_identity_kernel(raw, environment)
            identity_raw = CI.canonical_bytes(kernel)
            directory = worker.run_root / "identities"
            directory.mkdir(exist_ok=True)
            # Only an uncommitted scratch result can exist here. Once the join
            # is recorded, later calls read it above rather than replacing it.
            with tempfile.TemporaryDirectory(prefix=".identity-", dir=directory) as staging:
                source = Path(staging) / "kernel.json"
                FILES.write_bytes_new(source, identity_raw)
                os.replace(source, worker.run_root / relative)
            evidence = {
                "verification": proof_reference, "path": relative,
                "kernel": REFERENCE.build("identity-%d" % ordinal, kernel["schema"], identity_raw)}
        entry.update(identity_evidence=evidence,
                     identity={k: kernel["semantic_subject"][k] for k in ("id", "domain")},
                     outcome="verifier_positive_identity_terminal")
        if next(row for row in reversed(worker.ledger["validations"])
                if row["candidate_record_id"] == entry["candidate_record_id"]) is entry:
            record.update(outcome=entry["outcome"], identity_id=entry["identity"]["id"])
        result = {"status": "computed"}
    except Exception as exc:
        outcome, reason = classify(exc)
        result = {"status": "unsupported" if outcome == "unsupported" else "unresolved", "reason": reason}
    finally:
        # These remain whole-occurrence costs, as before, but identify is no
        # longer compulsory or paid again through verification on a retry.
        entry["seconds"] += round(time.monotonic() - started, 3)
        entry["cpu_seconds"] += round(time.process_time() - cpu0, 3)
        entry["verifier_cpu_seconds"] += round(_children_cpu_seconds() - children0, 3)
        entry["identification"] = result
        _refresh_identity_comparisons(worker.ledger["validations"])
        worker.checkpoint()
    return _validation_view(entry)


_MATRIX_PROPOSITIONS = {"fusion_category": "fusion-category-validity@v1",
                        "braided_fusion_category": "braided-fusion-category-validity@v1"}


def read_validation_input(record, validation, run_root, execution):
    """Check a research occurrence against its independently readable proof.

    No current constructor/parameter validator runs. Complete supplied values
    must match exactly; structured input provenance and any recorded restriction
    relation retain their own checks, without becoming category-validity rules.
    """
    original = CLOSED.read_presentation_inputs(execution)
    if "categorical_profile" in record:
        spec, _raw, auxiliary = _complete_input(record, run_root)
        profile = record["categorical_profile"]
        if CI.canonical_bytes(original) != CI.canonical_bytes({"spec": spec, **auxiliary}):
            raise ValueError("complete proof differs from its original mathematical input")
    else:
        parameter, source = parameter_input(record, run_root)
        if validation.get("parameter_reference") != source:
            raise ValueError("construction proof changed its recorded parameter source")
        receipt_path = CANDIDATE.resolve_file(
            run_root, validation["complete_verification_root"] + "/RECEIPT.json")
        recorded = CONSTRUCTION.read(Path(receipt_path).parent, execution)
        if recorded is not None and recorded[0].get("source") != source:
            raise ValueError("construction information changed its recorded input source")
        body = parameter["body"]
        profile = {"complete-exact-nfr-presentation@v1": "braided_fusion_category",
                   "complete-exact-nf-presentation@v1": "fusion_category"}[body["requested_output"]]
        if "spec" in body and CI.canonical_bytes(body["spec"]) != CI.canonical_bytes(original["spec"]):
            raise ValueError("supplied presentation differs from the original complete proof")
        if parameter["schema"] in ("symmetry-scalar-subcategory-parameter@v1-candidate",
                                    "symmetry-fusion-subcategory-parameter@v1-candidate",
                                    "symmetry-braided-subcategory-parameter@v1-candidate"):
            from autotqft.completion.subcategory import check_restriction
            check_restriction(body["parent"]["spec"], body["simple_labels"], original["spec"])
        for name in ("splitting_basis", "coefficient_coordinates", "near_group_source"):
            if name in body and CI.canonical_bytes(body[name]) != CI.canonical_bytes(original.get(name)):
                raise ValueError("complete proof changed its supplied mathematical witness")
    if execution.receipt["body"]["proposition_profile"] != CLOSED.PROPOSITION_PROFILES[profile]:
        raise ValueError("complete proof differs from its original NF/NFR profile")
    return original


def _matrix_parent(run_root, candidate, validation, profile):
    """Read the selected complete NF or NFR proof; never silently discard R."""
    ordinal = validation.get("ordinal")
    relative = "verification/%04d" % ordinal if type(ordinal) is int and ordinal > 0 else None
    if (relative is None or validation.get("complete_verification_root") != relative or
            validation.get("candidate_record_id") != candidate.get("candidate_record_id")):
        raise ValueError("matrix comparison changed its candidate/validation occurrence")
    CANDIDATE.resolve_file(run_root, relative + "/RECEIPT.json")
    execution = CLOSED.reopen_closed_execution(run_root / relative)
    receipt = execution.receipt
    if validation.get("retained_root") == relative:
        if (validation.get("retained_root_reference") != receipt["receipt_id"] or
                validation.get("verification_receipt_id") != receipt["receipt_id"]):
            raise ValueError("matrix comparison does not bind its original complete input and proof")
        read_validation_input(candidate, validation, run_root, execution)
        return _matrix_profile(execution, profile)
    # Original structured archives keep their producing protocol; new Worker
    # attempts never write this second result/proof join.
    from autotqft.evidence import finite_symmetry as BRIDGE
    result_root = "validations/%04d" % ordinal
    if validation.get("retained_root") != result_root:
        raise ValueError("matrix comparison needs the original complete category/proof join")
    CANDIDATE.resolve_file(run_root, result_root + "/RESULT.json")
    opened = BRIDGE.inspect_retained_result(run_root / result_root)
    if (opened["source_candidate_raw"] != Path(CANDIDATE.resolve_file(run_root, candidate["artifact"])).read_bytes() or
            opened["result"]["result_id"] != validation.get("retained_root_reference") or
            opened["result"]["body"]["artifacts"]["verification_receipt"] != RECEIPT.document_reference(receipt) or
            receipt["receipt_id"] != validation.get("verification_receipt_id")):
        raise ValueError("matrix comparison does not bind its original complete proof and construction")
    return _matrix_profile(execution, profile)


def _matrix_profile(execution, profile):
    body = execution.receipt["body"]
    spec = CI.loads_canonical_document(execution.artifact_bytes(body["subject"]["artifact_id"]))
    if (body["proposition_profile"] != _MATRIX_PROPOSITIONS[profile] or
            body["outcome"] != "PROVED" or
            spec.get("indexing") != "multiplicity@v2" or
            (profile == "fusion_category" and spec["R"])):
        raise ValueError("selected comparison requires complete matrix proofs of the requested NF/NFR profile")
    return execution


def _retained_matrix_parent(worker, receipt_id, profile):
    """Select an authorized original proof, not a result summary or fresh proof."""
    for row in retained_roots(worker, result_ids={receipt_id}, include_execution=True):
        if row.get("complete_proof_only") and "execution" in row:
            return _matrix_profile(row["execution"], profile)
    raise ValueError("comparison needs the selected original complete proof in the permitted retained roots")


def _matrix_read_context(run_root):
    root = Path(run_root)
    ledger = json.loads(Path(CANDIDATE.resolve_file(root, "worker/ledger.json")).read_bytes())
    checked = {}

    def parent(endpoint, profile):
        if set(endpoint) == {"receipt_id"}:
            key = (endpoint["receipt_id"], profile)
            if key not in checked:
                checked[key] = _retained_matrix_parent(SimpleNamespace(run_root=root), key[0], profile)
            return checked[key]
        if set(endpoint) != {"candidate_record_id", "validation_ordinal"}:
            raise ValueError("comparison endpoint is neither a candidate occurrence nor an original receipt")
        key = (endpoint["candidate_record_id"], endpoint["validation_ordinal"], profile)
        if key not in checked:
            candidate, = (r for r in ledger["candidates"] if r.get("candidate_record_id") == key[0])
            validation, = (r for r in ledger["validations"] if r["ordinal"] == key[1])
            checked[key] = _matrix_parent(root, candidate, validation, profile)
        return checked[key]

    return root, ledger, parent


def _read_matrix_comparison(root, entry, read_parent):
    profile = entry.get("categorical_profile")
    if (type(profile) is not str or profile not in _MATRIX_PROPOSITIONS or
            entry.get("global_identity_computed") is not False or entry.get("novelty_assessed") is not False):
        raise ValueError("selected comparison changed its explicit matrix profile or scope")
    artifacts, parents = {}, []
    for endpoint in entry["endpoints"]:
        parent = read_parent(endpoint, profile)
        parents.append(parent)
        for key in parent.artifact_ids:
            raw = parent.artifact_bytes(key)
            if artifacts.setdefault(key, raw) != raw:
                raise ValueError("selected parents disagree on an artifact")
    if len(parents) != 2:
        raise ValueError("comparison requires exactly two original endpoints")
    subjects = [p.receipt["body"]["subject"] for p in parents]
    if entry.get("proof_kind") == "IDENTICAL_COMPLETE_PRESENTATION":
        if (subjects[0] != subjects[1] or entry.get("outcome") != "EQUIVALENT" or
                entry.get("record") is not None or entry.get("supplied_witness") is not None):
            raise ValueError("identical-presentation comparison changed its complete subjects")
        return {"outcome": "EQUIVALENT", "proof_kind": "IDENTICAL_COMPLETE_PRESENTATION",
                "categorical_profile": profile}
    for key, path in entry["artifacts"].items():
        raw = Path(CANDIDATE.resolve_file(root, path)).read_bytes()
        if artifacts.setdefault(key, raw) != raw:
            raise ValueError("comparison overwrote a parent artifact")
    opened = PAIR.read_matrix_pair_evidence(entry["record"], artifacts)
    selected = {p.receipt["body"]["subject"]["artifact_id"]: RECEIPT.document_reference(p.receipt) for p in parents}
    actual = {m["subject"]["artifact_id"]: m["parent_receipt"] for m in opened["pair"]["body"]["members"]}
    if (selected != actual or opened["pair"]["body"]["categorical_profile"] != profile or
            opened["result"]["outcome"] != entry.get("outcome") or
            opened["result"]["proof_kind"] != entry.get("proof_kind")):
        raise ValueError("comparison summary differs from its exact selected pair")
    return opened["result"]


def read_matrix_comparison(run_root, entry):
    """Reopen original worker/authorized retained parents and C7 without algebra.

    Parent proofs stay in their original roots. Only new pair artifacts live
    beside the ledger; today's source is not a reading premise.
    Retained receipt endpoints need their original proof roots, still selected
    through AUTOTQFT_RETAINED_ROOTS; no host path is taken from the ledger.
    """
    root, _ledger, parent = _matrix_read_context(run_root)
    return _read_matrix_comparison(root, entry, parent)


def read_matrix_partition(run_root, candidate_record_ids, categorical_profile,
                          identity_method="recorded_comparisons"):
    """Plan exactly the selected candidate occurrences from original proofs.

    Read every terminal scoped comparison, including repeats and redundant
    edges. Identical complete subjects need no C7. Failed comparisons supply
    no relation. Explicit near-group source selection additionally consumes
    qualified canonical source proofs, without new native work. This finite
    view neither mints global identities nor changes
    candidate outcomes, experimental denominators or original evidence.
    """
    ids, profile = candidate_record_ids, categorical_profile
    if (type(ids) is not list or not ids or any(type(key) is not str or not key for key in ids) or
            len(set(ids)) != len(ids) or type(profile) is not str or profile not in _MATRIX_PROPOSITIONS or
            identity_method not in ("recorded_comparisons", "near_group_source") or
            (identity_method == "near_group_source" and profile != "fusion_category")):
        raise ValueError("select distinct candidate ids and an explicit NF/NFR profile")
    root, ledger, parent = _matrix_read_context(run_root)
    members, identical, edges, representatives = [], {}, {}, {}

    def add_fact(left, right, outcome):
        if left == right:
            if outcome != "EQUIVALENT":
                raise ValueError("a selected candidate cannot be distinct from itself")
            return
        key = tuple(sorted((left, right)))
        if edges.setdefault(key, outcome) != outcome:
            raise ValueError("selected comparisons contradict one another")

    for key in sorted(ids):
        outcome, validation = candidate_outcome([r for r in ledger["validations"] if r["candidate_record_id"] == key])
        if outcome not in {"complete_verified_identity_unresolved", "terminal_complete_verified_identity"}:
            raise ValueError("every selected member needs its original complete positive matrix proof")
        endpoint = dict(candidate_record_id=key, validation_ordinal=validation["ordinal"])
        proof = parent(endpoint, profile)
        subject = proof.receipt["body"]["subject"]
        members.append(dict(endpoint, subject=subject, parent_receipt=RECEIPT.document_reference(proof.receipt)))
        subject_key = CI.canonical_bytes(subject)
        group = identical.setdefault(subject_key, [])
        if group:
            add_fact(group[0], key, "EQUIVALENT")
        group.append(key)
        representatives.setdefault(subject_key, (key, proof))
    source_partition = None
    if identity_method == "near_group_source" and len(representatives) > 1:
        from autotqft.identity.cyclic_near_group import selected_source_partition
        selected = [dict(subject=p.receipt["body"]["subject"],
            parent_receipt=RECEIPT.document_reference(p.receipt)) for _, p in representatives.values()]
        source_partition = selected_source_partition(selected, [p for _, p in representatives.values()])
        candidates = {p.receipt["body"]["subject"]["artifact_id"]: key
                      for key, p in representatives.values()}
        for left, right, outcome in source_partition["pair_facts"]:
            add_fact(candidates[left], candidates[right], outcome)
    terminal, nonterminal = [], []
    for entry in ledger.get("matrix_comparisons", []):
        endpoints = [row.get("candidate_record_id") for row in entry["endpoints"]]
        if entry.get("categorical_profile") != profile or not all(key in ids for key in endpoints):
            continue
        if len(endpoints) != 2:
            raise ValueError("selected comparison needs exactly two endpoints")
        if entry["outcome"] not in {"EQUIVALENT", "DISTINCT"}:
            nonterminal.append(entry["ordinal"])
            continue
        opened = _read_matrix_comparison(root, entry, parent)
        add_fact(*endpoints, opened["outcome"])
        terminal.append(entry["ordinal"])
    return dict(PARTITION.plan(ids, [(*edge, outcome) for edge, outcome in edges.items()]),
        categorical_profile=profile, proof_parents=members,
        identical_presentation_groups=sorted(group for group in identical.values() if len(group) > 1),
        terminal_comparison_ordinals=terminal, nonterminal_comparison_ordinals=nonterminal,
        identity_method=identity_method, source_theorem_partition=source_partition,
        selected_scope_only=True, global_identity_computed=False, novelty_assessed=False)


def matrix_comparison_view(entry):
    """Keep outcomes and proof references in tool responses, not full gauge matrices."""
    return {key: value for key, value in entry.items() if key != "supplied_witness"}


@parameters({
    "type": "object", "additionalProperties": False,
    "properties": {
        "presentation_ids": {"type": "array", "minItems": 2, "maxItems": 2,
                                 "description": "Two complete positive matrix parents: same-run candidate_record_ids or original receipt_ids from permitted retained proof roots. A RESULT summary alone is insufficient. Existing proofs are read, never copied or recomputed; new candidates still require their producer's validate verb.",
                                 "items": {"type": "string"}},
        "categorical_profile": {"type": "string", "enum": list(_MATRIX_PROPOSITIONS)},
        "supplied_witness": {"oneOf": [{"type": "object", "additionalProperties": False,
            "properties": {"target_presentation_id": {"type": "string"},
                           "target_to_source_labels": {"type": "object", "additionalProperties": {"type": "string"}},
                           "target_basis_gauge": {"type": "object"}},
            "required": ["target_presentation_id", "target_to_source_labels", "target_basis_gauge"]},
            {"type": "string", "description": "The path returned for a research-report experiment in this run; the report must contain the same complete witness object."}, PRIOR_REPORT_SELECTION],
            "description": "Optional full invertible gauge, including unit channels, supplied directly or selected from a generated research report without copying matrices into a tool call. Exact checking only; a failed witness does not trigger search or prove DISTINCT."},
        "seconds": {"type": "number", "exclusiveMinimum": 0,
                    "description": "Explicit total wall budget for this selected C7 decision and certificate replay; exhaustion is unresolved."}},
    "required": ["presentation_ids", "categorical_profile", "seconds"],
})
def compare_matrix(params, worker, program):
    """Compare selected proved matrix presentations, without new identity authority."""
    del program  # the caller's tool namespace is not a mathematical parent scope
    from autotqft.dshworker import WorkerRefused
    if worker.run_root is None:
        raise WorkerRefused("invalid_request", "comparison needs a run root for its evidence and accounting")
    ids, seconds = params.get("presentation_ids"), params.get("seconds")
    profile, witness = params.get("categorical_profile"), params.get("supplied_witness")
    if (type(ids) is not list or len(ids) != 2 or any(type(key) is not str for key in ids) or
            type(profile) is not str or profile not in _MATRIX_PROPOSITIONS or
            type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds <= 0):
        raise WorkerRefused("invalid_request", "select two presentation ids, an explicit NF/NFR profile and a positive finite wall budget")
    started, cpu0, native0 = time.monotonic(), time.process_time(), _children_cpu_seconds()
    try:
        if type(witness) is str or (type(witness) is dict and "method_root" in witness):
            from autotqft.search.programs.method_development.verbs import read_selected_report
            _raw, witness = read_selected_report(worker, witness)
        witness = CI.copy_exact(witness)
    except (OSError, TypeError, ValueError, RecursionError) as exc:
        raise WorkerRefused("invalid_request", "exact witness input unavailable: " + type(exc).__name__) from exc
    if witness is not None and (type(witness) is not dict or set(witness) != {
            "target_presentation_id", "target_to_source_labels", "target_basis_gauge"} or
            witness["target_presentation_id"] not in ids):
        raise WorkerRefused("invalid_request", "supplied witness must name one of the selected target presentations")
    selected = []
    for key in ids:
        candidate = next((r for r in worker.ledger["candidates"] if r.get("candidate_record_id") == key), None)
        if candidate is None:
            if re.fullmatch(r"verification-receipt-sha256-[0-9a-f]{64}", key):
                selected.append({"receipt_id": key})
                continue
            raise WorkerRefused("invalid_request", "select a same-run candidate or an original verification receipt id")
        outcome, validation = candidate_outcome([r for r in worker.ledger["validations"] if r["candidate_record_id"] == key])
        if outcome not in {"complete_verified_identity_unresolved", "terminal_complete_verified_identity"}:
            raise WorkerRefused("invalid_request", "comparison needs two complete positive matrix proofs")
        selected.append({"candidate_record_id": key, "validation_ordinal": validation["ordinal"]})
    comparisons = worker.ledger.setdefault("matrix_comparisons", [])
    entry = {"ordinal": len(comparisons) + 1, "categorical_profile": profile,
             "endpoints": selected, "requested_seconds": seconds,
             "outcome": "unresolved", "stage": "parents", "record": None, "artifacts": {},
             "global_identity_computed": False, "novelty_assessed": False}
    if witness is not None:
        entry["supplied_witness"] = witness
    comparisons.append(entry)
    worker.checkpoint()
    artifacts = {}
    directory = worker.run_root / "matrix-comparisons" / ("%04d" % entry["ordinal"])

    def retain(produced):
        directory.mkdir(parents=True, exist_ok=True)
        for key, raw in produced.items():
            if key in artifacts:
                if artifacts[key] != raw:
                    raise ValueError("comparison changed an already retained artifact")
                continue
            path = directory / ("%04d.json" % (len(entry["artifacts"]) + 1))
            FILES.write_bytes_new(path, raw)
            artifacts[key] = raw
            entry["artifacts"][key] = path.relative_to(worker.run_root).as_posix()
        worker.checkpoint()

    def remaining():
        value = seconds - (time.monotonic() - started)
        if value <= 0:
            raise TimeoutError("selected comparison budget exhausted")
        return value

    try:
        remaining()
        _root, _ledger, read_parent = _matrix_read_context(worker.run_root)
        parents = [read_parent(endpoint, profile) for endpoint in selected]
        remaining()
        for parent in parents:
            for key in parent.artifact_ids:
                raw = parent.artifact_bytes(key)
                if artifacts.setdefault(key, raw) != raw:
                    raise ValueError("selected parents disagree on an artifact")
        members = [{"subject_reference": p.receipt["body"]["subject"],
                    "subject_bytes": p.artifact_bytes(p.receipt["body"]["subject"]["artifact_id"]),
                    "receipt": p.receipt} for p in parents]
        if witness is None and members[0]["subject_reference"] == members[1]["subject_reference"]:
            entry.update(outcome="EQUIVALENT", proof_kind="IDENTICAL_COMPLETE_PRESENTATION", stage="complete")
        else:
            # A chosen self-map still needs every witness equation. Reuse
            # the one original proof, not a relabelled category or fresh C4.
            unique = {member["receipt"]["receipt_id"]: member for member in members}
            family = RECEIPT.SuppliedParents(_MATRIX_PROPOSITIONS[profile], list(unique.values()))
            supplied = None if witness is None else {
                "target_artifact_id": members[ids.index(witness["target_presentation_id"])]["subject_reference"]["artifact_id"],
                "target_to_source_labels": witness["target_to_source_labels"],
                "target_basis_gauge": witness["target_basis_gauge"]}
            entry["stage"] = "C7"
            worker.checkpoint()
            endpoints = [member["subject_reference"]["artifact_id"] for member in members]
            execution, produced = PAIR.execute_exact_matrix_presentation_pair(family, *endpoints, profile,
                parent_artifacts=artifacts, operational_timeout_seconds=remaining(), supplied_witness=supplied)
            retain(produced)
            entry["execution"] = {key: execution[key] for key in ("pair", "kernel", "runtime")}
            kernel = CI.loads_canonical_document(artifacts[execution["kernel"]["artifact_id"]])
            entry["kernel_outcome"] = kernel["outcome"]
            if execution["record"] is not None:
                entry.update(record=execution["record"], outcome=kernel["outcome"],
                             proof_kind=kernel["proof_kind"], stage="complete")
            elif "failure" in execution:
                if kernel["outcome"] in {"EQUIVALENT", "DISTINCT"}:
                    entry["stage"] = "certificate_replay"
                entry["reason"] = execution["failure"]
            else:
                entry.update(reason=kernel["proof_kind"], detail=kernel["detail"])
    except Exception as exc:  # no failure or budget stop refutes either category or the pair
        entry.update(outcome="unresolved", reason=_reason(_chain(exc)))
    finally:
        entry.update(seconds=round(time.monotonic()-started, 6), cpu_seconds=round(time.process_time()-cpu0, 6),
                     native_cpu_seconds=round(_children_cpu_seconds()-native0, 6))
        worker.checkpoint()
    return {"authority": AUTHORITY, **matrix_comparison_view(entry)}
