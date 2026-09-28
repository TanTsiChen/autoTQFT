"""The one validation verb: route a candidate through the public evidence bridge.

Completion, verification, identity, and evidence decide; this module only
reports the typed outcome back to the worker.  The bridge raises one
rejection type for every non-terminal end; the outcome class is recovered
from the exception chain so that a resource, runtime, or domain stop is
reported as ``unresolved`` or ``unsupported`` and never as a verifier
rejection (a typed nonresult is not a mathematical statement).
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
import re
import resource
import time

from autotqft.evidence import exact_json as CI, files as FILES
from autotqft.evidence import finite_symmetry as BRIDGE
from autotqft.identity import presentation_pair as PAIR
from autotqft.identity import selected_partition as PARTITION
from autotqft.search import candidate as CANDIDATE
from autotqft.search.programs import AUTHORITY, parameters
from autotqft.search.programs.method_development import candidate_outcome
from autotqft.verification import closed_object as CLOSED
from autotqft.verification import receipt as RECEIPT

_STAGES = ("completion", "verification", "identity", "retention")
_DOMAIN_MESSAGES = re.compile(r"wrong finite-symmetry verifier binding|family is unsupported|is unsupported")
_NONRESULT_OUTCOMES = re.compile(r"\b(UNRESOLVED|IMPLEMENTATION_FAILURE|UNSUPPORTED|INPUT_INCOMPLETE)\b")


def _children_cpu_seconds():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def _identity_of(output):
    """Read the retained identity envelope (id and domain only) from RESULT.json."""
    result = json.loads((output / "RESULT.json").read_text(encoding="utf-8"))
    identity = result["body"]["braided_category_identity"]
    return {"id": identity["id"], "domain": identity["domain"]} if identity else None


def _chain(exc):
    seen = []
    while exc is not None and exc not in seen and len(seen) < 12:
        seen.append(exc)
        exc = exc.__cause__ if exc.__cause__ is not None else exc.__context__
    return seen


def classify(exc):
    """Map the bridge's exception chain onto an outcome class and a one-line reason.

    ``verifier_rejection`` is reserved for a typed exact rejection of the
    candidate: the exact constructor refused the parameter
    (``ParameterRejected``) or the qualified verifier's receipt
    is bound to this input and says ``DISPROVED`` or ``INPUT_INVALID``.
    Human-readable exception text cannot authorize either verdict.
    Everything else is a nonresult:
    ``unsupported`` for a domain the binding does not cover and
    ``unresolved`` for runtime unavailability, resource exhaustion, kernel
    disagreement, contract drift, and any failure the chain does not type.
    A nonresult is never a mathematical statement about the candidate.
    """
    chain = _chain(exc)
    messages = " | ".join(str(e) for e in chain)
    reason = _reason(chain)
    if _DOMAIN_MESSAGES.search(messages):
        return "unsupported", reason
    if any(isinstance(e, (RuntimeError, OSError, MemoryError, TimeoutError)) for e in chain) or \
            _NONRESULT_OUTCOMES.search(messages):
        return "unresolved", reason
    if (any(isinstance(e, CANDIDATE.ParameterRejected) for e in chain) or
            any(isinstance(e, BRIDGE.FiniteSymmetryVerifiedCategoryRejected) and
                e.receipt_outcome in {"DISPROVED", "INPUT_INVALID"} for e in chain)):
        return "verifier_rejection", reason
    return "unresolved", reason


_OWNER_PREFIXES = ("ParameterRejected", "FiniteSymmetry", "CompleteScalar", "ClosedScalar", "ClosedObject", "ExactBackend", "MatrixPairEquivalence")


def _reason(chain):
    """One line from the deepest owner-typed exception; a foreign exception contributes its class name only (no paths, no commands)."""
    typed = [e for e in chain if type(e).__name__.startswith(_OWNER_PREFIXES)]
    innermost = chain[-1]
    if typed:
        owner = typed[-1]
        tail = "" if owner is innermost else " (%s)" % type(innermost).__name__
        return "%s: %s%s" % (type(owner).__name__, str(owner).split("\n", 1)[0][:512], tail)
    return type(innermost).__name__


_STAGE_BY_EXCEPTION = (
    ("CompleteScalarIdentity", "identity"),
    ("ClosedObject", "verification"),
    ("ClosedScalar", "verification"),
    ("FiniteSymmetryCompletion", "completion"),
    ("ParameterRejected", "completion"),
)


def stage_of(exc):
    """The pipeline stage the bridge stopped in, read from its exception chain.

    The evidence owner runs completion, verification, identity, and retention
    in order and wraps the first failure; the innermost typed exception names
    the stage. This diagnostic classification is not proof of verification;
    the saved whole execution is reopened separately for that claim.
    """
    chain = _chain(exc)
    for error in chain:
        if (isinstance(error, BRIDGE.FiniteSymmetryVerifiedCategoryRejected) and
                getattr(error, "stage_reached", None) in _STAGES):
            return error.stage_reached
    names = [type(e).__name__ for e in chain]
    messages = " | ".join(str(e) for e in chain)
    for prefix, stage in _STAGE_BY_EXCEPTION:
        if any(name.startswith(prefix) for name in names):
            return stage
    if "result root" in messages or "reopen" in messages or "publication" in messages:
        return "retention"
    return "completion" if "candidate" in messages or "parameter" in messages or "proposal" in messages else "verification"


@parameters({
    "type": "object",
    "properties": {"candidate_record_id": {"type": "string", "description": "A theory-candidate@v1 record id returned by propose."}},
    "required": ["candidate_record_id"],
})
def validate_candidate(params, worker, program):
    """Run completion, qualified exact verification, identity, and retention for one candidate and report only the typed outcome."""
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
    ordinal = len(worker.ledger["validations"]) + 1
    output = worker.run_root / "validations" / ("%04d" % ordinal)
    output.parent.mkdir(parents=True, exist_ok=True)
    proof_output = worker.run_root / "verification" / ("%04d" % ordinal)
    proof_output.parent.mkdir(parents=True, exist_ok=True)
    proof_existed = proof_output.exists()
    started = time.time()
    cpu0 = time.process_time()
    children0 = _children_cpu_seconds()
    entry = {"ordinal": ordinal, "candidate_record_id": record_id, "requested_by": "model",
             "stage": "completion", "outcome": "unresolved", "seconds": 0.0, "cpu_seconds": 0.0,
             "verifier_cpu_seconds": 0.0, "verification_proved": False,
             "verification_outcome": None, "verification_receipt_id": None,
             "complete_verification_root": None}
    rejected_execution = None
    budget = os.environ.get("AUTOTQFT_IDENTITY_WALL_SECONDS", "").strip()
    try:
        entry["identity_wall_budget_seconds"] = float(budget) if budget else None
    except ValueError:
        raise WorkerRefused("invalid_request", "AUTOTQFT_IDENTITY_WALL_SECONDS is not a number: " + budget[:40]) from None
    # The candidate summary follows the current attempt; earlier successes
    # remain independently readable in their validation rows and retained roots.
    record["outcome"] = entry["outcome"]
    record.pop("identity_id", None)
    record.pop("retained_root_reference", None)
    worker.ledger["validations"].append(entry)
    worker.checkpoint()  # the in-flight validation is visible on disk while the owners run
    try:
        summary = BRIDGE.run_real(
            record["artifact"].split("/", 1)[1],
            source_root=os.fspath(worker.run_root / "candidates"),
            output_directory=os.fspath(output),
            verification_output_directory=os.fspath(proof_output))
        identity = _identity_of(output)
    except Exception as exc:  # the bridge's typed end; class and stage recovered from the chain
        entry["outcome"], entry["reason"] = classify(exc)
        entry["stage"] = stage_of(exc)
        rejected_execution = next((error.execution for error in _chain(exc)
            if isinstance(error, BRIDGE.FiniteSymmetryVerifiedCategoryRejected) and
            error.execution is not None), None)
        record["outcome"] = entry["outcome"]
    else:
        entry["outcome"] = "verifier_positive_identity_terminal" if identity else "unresolved"
        entry["stage"] = "retention" if identity else "identity"
        if identity is None:
            entry["reason"] = "complete category and construction retained; exact identity is not computed"
            if summary.get("identity_unavailable"):
                entry["reason"] += "; " + summary["identity_unavailable"]
        entry["verification_proved"] = True
        entry["retained_root_reference"] = summary["result_id"]
        entry["identity"] = identity
        entry["retained_root"] = "validations/%04d" % ordinal
        record["outcome"] = entry["outcome"]
        record["retained_root_reference"] = entry["retained_root_reference"]
        if identity:
            record["identity_id"] = identity["id"]
    finally:
        # Only this attempt's independently reopened whole execution can
        # establish the saved-proof claim. Never adopt a pre-existing root or
        # infer it merely from an exception name. This is not automatic resume.
        if not proof_existed and (proof_output / "RECEIPT.json").is_file():
            try:
                execution = CLOSED.reopen_closed_execution(proof_output)
                if (rejected_execution is not None and
                        execution.receipt != rejected_execution.receipt):
                    raise ValueError("retained verification differs from this attempt's verdict")
            except (OSError, ValueError) as exc:
                entry["complete_verification_read_error"] = type(exc).__name__
            else:
                entry["verification_proved"] = execution.receipt["body"]["outcome"] == "PROVED"
                entry["verification_outcome"] = execution.receipt["body"]["outcome"]
                entry["verification_receipt_id"] = execution.receipt["receipt_id"]
                entry["complete_verification_root"] = "verification/%04d" % ordinal
                if not entry["verification_proved"]:
                    kernel = RECEIPT.recorded_kernel(execution.receipt, execution.artifact_bytes,
                                                     schema=CLOSED.KERNEL_SCHEMA)
                    entry["reason"] = entry["verification_outcome"] + ": " + kernel["detail"]
        if rejected_execution is not None and entry["complete_verification_root"] is None:
            entry["outcome"] = record["outcome"] = "unresolved"
        entry["seconds"] = round(time.time() - started, 3)
        entry["cpu_seconds"] = round(time.process_time() - cpu0, 3)
        entry["verifier_cpu_seconds"] = round(_children_cpu_seconds() - children0, 3)
    # Compare qualified identities only within this run and the same domain.
    # Expose this immediately to the proposer; the host's final manifest is
    # too late to inform its next proposal in the current session.
    prior = [row["ordinal"] for row in worker.ledger["validations"][:-1]
             if row.get("outcome") == "verifier_positive_identity_terminal"
             and entry.get("identity") is not None
             and row.get("identity") == entry["identity"]]
    entry["identity_comparison"] = {
        "scope": "earlier successful validations in this run and identity domain",
        "status": ("duplicate" if prior else "first_observed") if entry.get("identity") else "not_computed",
        "prior_validation_ordinals": prior,
        "novelty_assessed": False,
    }
    return {"authority": AUTHORITY, "candidate_record_id": record_id, "outcome": entry["outcome"],
            "stage_reached": entry["stage"], "verification_proved": entry["verification_proved"],
            "verification_outcome": entry["verification_outcome"],
            "verification_receipt_id": entry["verification_receipt_id"],
            "reason": entry.get("reason"),
            "retained_root_reference": entry.get("retained_root_reference"),
            "identity": ({"status": "computed", **entry["identity"]}
                         if entry.get("identity") else {"status": "not_computed"}),
            "identity_comparison": entry["identity_comparison"],
            "complete_verification_root": entry["complete_verification_root"],
            "retained_root": entry.get("retained_root"),
            "seconds": entry["seconds"],
            "verifier_cpu_seconds": entry["verifier_cpu_seconds"],
            "identity_wall_budget_seconds": entry["identity_wall_budget_seconds"]}


_MATRIX_PROPOSITIONS = {"fusion_category": "fusion-category-validity@v1",
                        "braided_fusion_category": "braided-fusion-category-validity@v1"}


def _matrix_parent(run_root, candidate, validation, profile):
    """Read the selected complete NF or NFR proof; never silently discard R."""
    ordinal = validation.get("ordinal")
    relative = "verification/%04d" % ordinal if type(ordinal) is int and ordinal > 0 else None
    if (relative is None or validation.get("complete_verification_root") != relative or
            validation.get("candidate_record_id") != candidate.get("candidate_record_id")):
        raise ValueError("matrix comparison changed its candidate/validation occurrence")
    CANDIDATE.resolve_file(run_root, relative + "/RECEIPT.json")
    result_root = "validations/%04d" % ordinal
    if validation.get("retained_root") != result_root:
        raise ValueError("matrix comparison needs the original complete construction join")
    CANDIDATE.resolve_file(run_root, result_root + "/RESULT.json")
    opened = BRIDGE.inspect_retained_result(run_root / result_root)
    execution = CLOSED.reopen_closed_execution(run_root / relative)
    receipt = execution.receipt
    if (opened["source_candidate_raw"] != Path(CANDIDATE.resolve_file(run_root, candidate["artifact"])).read_bytes() or
            opened["result"]["result_id"] != validation.get("retained_root_reference") or
            opened["result"]["body"]["artifacts"]["verification_receipt"] != RECEIPT.document_reference(receipt) or
            receipt["receipt_id"] != validation.get("verification_receipt_id")):
        raise ValueError("matrix comparison does not bind its original complete proof and construction")
    body = receipt["body"]
    spec = CI.loads_canonical_document(opened["complete_spec_raw"])
    if (body["proposition_profile"] != _MATRIX_PROPOSITIONS[profile] or
            spec.get("indexing") != "multiplicity@v2" or
            (profile == "fusion_category" and spec["R"])):
        raise ValueError("selected comparison requires complete matrix proofs of the requested NF/NFR profile")
    return execution


def _matrix_read_context(run_root):
    root = Path(run_root)
    ledger = json.loads(Path(CANDIDATE.resolve_file(root, "worker/ledger.json")).read_bytes())
    checked = {}

    def parent(endpoint, profile):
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
    """Reopen original worker parents and C7 bytes, without fresh algebra.

    Parent proofs stay in their original roots. Only new pair artifacts live
    beside the ledger; today's source is not a reading premise.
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
        endpoints = [row["candidate_record_id"] for row in entry["endpoints"]]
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
        "candidate_record_ids": {"type": "array", "minItems": 2, "maxItems": 2,
                                 "description": "Two complete positive matrix candidates from this run, including different served proposal programs. Fresh validation remains with each producer's validate verb.",
                                 "items": {"type": "string"}},
        "categorical_profile": {"type": "string", "enum": list(_MATRIX_PROPOSITIONS)},
        "supplied_witness": {"oneOf": [{"type": "object", "additionalProperties": False,
            "properties": {"target_candidate_record_id": {"type": "string"},
                           "target_to_source_labels": {"type": "object", "additionalProperties": {"type": "string"}},
                           "target_basis_gauge": {"type": "object"}},
            "required": ["target_candidate_record_id", "target_to_source_labels", "target_basis_gauge"]},
            {"type": "string", "description": "The path returned for a research-report experiment in this run; the report must contain the same complete witness object."}],
            "description": "Optional full invertible gauge, including unit channels, supplied directly or selected from a generated research report without copying matrices into a tool call. Exact checking only; a failed witness does not trigger search or prove DISTINCT."},
        "seconds": {"type": "number", "exclusiveMinimum": 0,
                    "description": "Explicit total wall budget for this selected C7 decision and certificate replay; exhaustion is unresolved."}},
    "required": ["candidate_record_ids", "categorical_profile", "seconds"],
})
def compare_matrix(params, worker, program):
    """Compare two full proved same-run matrix presentations across proposal methods; no global identity or novelty claim."""
    del program  # the caller's tool namespace is not a mathematical parent scope
    from autotqft.dshworker import WorkerRefused
    ids, seconds = params.get("candidate_record_ids"), params.get("seconds")
    profile, witness = params.get("categorical_profile"), params.get("supplied_witness")
    if (type(ids) is not list or len(ids) != 2 or any(type(key) is not str for key in ids) or
            type(profile) is not str or profile not in _MATRIX_PROPOSITIONS or
            type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds <= 0):
        raise WorkerRefused("invalid_request", "select two candidate ids, an explicit NF/NFR profile and a positive finite wall budget")
    started, cpu0, native0 = time.monotonic(), time.process_time(), _children_cpu_seconds()
    try:
        if type(witness) is str:
            from autotqft.search.programs.method_development.verbs import read_report
            report = next((row for row in (worker.ledger.get("method_development") or {}).get("experiments", [])
                           if row["path"] == witness and row["classification"] == "research_report"), None)
            if report is None:
                raise ValueError("witness selection is not a research report from this run")
            _raw, witness = read_report(worker.run_root, report)
        witness = CI.copy_exact(witness)
    except (OSError, TypeError, ValueError, RecursionError) as exc:
        raise WorkerRefused("invalid_request", "exact witness input unavailable: " + type(exc).__name__) from exc
    if witness is not None and (type(witness) is not dict or set(witness) != {
            "target_candidate_record_id", "target_to_source_labels", "target_basis_gauge"} or
            witness["target_candidate_record_id"] not in ids):
        raise WorkerRefused("invalid_request", "supplied witness must name one of the selected target candidates")
    selected = []
    for key in ids:
        candidate = next((r for r in worker.ledger["candidates"] if r.get("candidate_record_id") == key), None)
        if candidate is None:
            raise WorkerRefused("invalid_request", "comparison endpoint must belong to this run")
        outcome, validation = candidate_outcome([r for r in worker.ledger["validations"] if r["candidate_record_id"] == key])
        if outcome not in {"complete_verified_identity_unresolved", "terminal_complete_verified_identity"}:
            raise WorkerRefused("invalid_request", "comparison needs two complete positive matrix proofs")
        selected.append((candidate, validation))
    comparisons = worker.ledger.setdefault("matrix_comparisons", [])
    entry = {"ordinal": len(comparisons) + 1, "categorical_profile": profile,
             "endpoints": [{"candidate_record_id": c["candidate_record_id"], "validation_ordinal": v["ordinal"]}
                           for c, v in selected], "requested_seconds": seconds,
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
        parents = [_matrix_parent(worker.run_root, c, v, profile) for c, v in selected]
        for parent in parents:
            for key in parent.artifact_ids:
                raw = parent.artifact_bytes(key)
                if artifacts.setdefault(key, raw) != raw:
                    raise ValueError("selected parents disagree on an artifact")
        members = [{"subject_reference": p.receipt["body"]["subject"],
                    "subject_bytes": p.artifact_bytes(p.receipt["body"]["subject"]["artifact_id"]),
                    "receipt": p.receipt} for p in parents]
        if members[0]["subject_reference"] == members[1]["subject_reference"]:
            if witness is not None:
                raise ValueError("identical complete subjects need no supplied witness; no witness was checked")
            entry.update(outcome="EQUIVALENT", proof_kind="IDENTICAL_COMPLETE_PRESENTATION", stage="complete")
        else:
            family = RECEIPT.SuppliedParents(_MATRIX_PROPOSITIONS[profile], members)
            supplied = None if witness is None else {
                "target_artifact_id": members[ids.index(witness["target_candidate_record_id"])]["subject_reference"]["artifact_id"],
                "target_to_source_labels": witness["target_to_source_labels"],
                "target_basis_gauge": witness["target_basis_gauge"]}
            entry["stage"] = "C7"
            worker.checkpoint()
            execution = PAIR.execute_exact_matrix_presentation_pair(family, *family.member_ids, profile,
                operational_timeout_seconds=remaining(), supplied_witness=supplied)
            retain(execution[1])
            entry["execution"] = execution[0]
            kernel = CI.loads_canonical_document(artifacts[execution[0]["kernel"]["artifact_id"]])
            entry["kernel_outcome"] = kernel["outcome"]
            if kernel["outcome"] in {"EQUIVALENT", "DISTINCT"}:
                entry["stage"] = "certificate_replay"
                worker.checkpoint()
                record, produced = PAIR.replay_matrix_pair_execution(execution, artifacts,
                    julia_bin=os.environ.get("JULIA_BIN", ""), julia_project=os.environ.get("JULIA_VERIFY_PROJECT", ""),
                    operational_timeout_seconds=remaining())
                retain(produced)
                entry.update(record=record, outcome=kernel["outcome"], proof_kind=kernel["proof_kind"], stage="complete")
            else:
                entry.update(reason=kernel["proof_kind"], detail=kernel["detail"])
    except Exception as exc:  # no failure or budget stop refutes either category or the pair
        entry.update(outcome="unresolved", reason=_reason(_chain(exc)))
    finally:
        entry.update(seconds=round(time.monotonic()-started, 6), cpu_seconds=round(time.process_time()-cpu0, 6),
                     native_cpu_seconds=round(_children_cpu_seconds()-native0, 6))
        worker.checkpoint()
    return {"authority": AUTHORITY, **matrix_comparison_view(entry)}
