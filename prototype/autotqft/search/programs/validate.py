"""Worker accounting for candidate execution and optional identity comparisons.

Complete method and constructed data use the independent category verifier and record.
Research parameters select mathematical constructors before that boundary. The Worker accounts for
their typed proofs, not rediscovered files or exception-carried verdicts;
method provenance and optional identity remain separate research records.
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
import resource
import tempfile
import time
from types import SimpleNamespace

from autotqft.completion import ConstructionUnsupported
from autotqft.evidence import exact_json as CI, files as FILES, reference as REFERENCE
from autotqft.evidence import construction as CONSTRUCTION
from autotqft.identity import complete_scalar as SCALAR_IDENTITY
from autotqft.identity import presentation_pair as PAIR
from autotqft.identity import selected_partition as PARTITION
from autotqft.search import candidate as CANDIDATE, execution as EXECUTION
from autotqft.search.programs import AUTHORITY, parameters
from autotqft.search.programs.method_development import candidate_outcome, PRIOR_REPORT_SELECTION
from autotqft.search.programs.retained import retained_roots
from autotqft.evidence import category as CATEGORY_PROOF
from autotqft.evidence import category_record as RECORD
from autotqft.evidence import category_contract as CONTRACT
from autotqft.backends import category_execution as VERIFICATION


class ResearchInputError(ValueError):
    """An owned research-input diagnostic, not a category validity verdict."""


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


_DIAGNOSTIC_ERRORS = (ResearchInputError, CANDIDATE.ParameterRejected, ConstructionUnsupported,
    EXECUTION.FiniteSymmetryCompletionUnavailable,
    SCALAR_IDENTITY.CompleteScalarIdentityRejected, SCALAR_IDENTITY.CompleteScalarIdentityUnavailable,
    SCALAR_IDENTITY.CompleteScalarIdentityDisagreement,
    PAIR.PairEquivalenceRejected, PAIR.MatrixPairEquivalenceRejected, PAIR.MatrixPairEquivalenceUnavailable)


def _reason(chain):
    """One line from the deepest owner-typed exception; a foreign exception contributes its class name only (no paths, no commands)."""
    typed = [e for e in chain if isinstance(e, _DIAGNOSTIC_ERRORS)]
    innermost = chain[-1]
    if typed:
        owner = typed[-1]
        tail = "" if owner is innermost else " (%s)" % type(innermost).__name__
        return "%s: %s%s" % (type(owner).__name__, str(owner).split("\n", 1)[0][:512], tail)
    return type(innermost).__name__


def _complete_input(record, run_root):
    """Decode research packaging; the verifier owns mathematical validation."""
    profile = record["categorical_profile"]
    if profile not in _MATRIX_PROPOSITIONS:
        raise ResearchInputError("unsupported complete-input profile")
    raw = FILES.read_regular(Path(CANDIDATE.resolve_file(run_root, record["artifact"])))
    document = CI.loads_source_json(raw, allow_float=True)
    return CONTRACT.split_input(document)


def parameter_input(record, run_root):
    """Read an original research parameter without constructing its output."""
    path = Path(CANDIDATE.resolve_file(run_root, record["artifact"]))
    candidate = CI.loads_canonical_document(FILES.read_regular(path))
    candidate, parameter, _raw = CANDIDATE.load_parameter_candidate(candidate, root=path.parent)
    if (candidate["candidate_record_id"] != record["candidate_record_id"] or
            candidate["body"]["origin"]["coordinate_lane"] != "symmetry_coordinate"):
        raise ResearchInputError("structured input changed its recorded research occurrence")
    payload = candidate["body"]["payload"]
    reference = {"schema": REFERENCE.SCHEMA,
                 "artifact_id": "source-parameter-sha256-" + payload["sha256"],
                 "artifact_schema": payload["payload_schema"], "media_type": payload["media_type"],
                 "byte_count": payload["byte_length"], "sha256": payload["sha256"]}
    return parameter, reference


def _verification_input(record, run_root, attempt):
    """Finish preparation before the verifier owns its bytes and workspace.

    Parsed candidates, constructor parameters and witness trees live only in
    this scope. Retain construction information only when it has a consumer.
    """
    information = None
    if "categorical_profile" in record:
        spec, auxiliary = _complete_input(record, run_root)
        profile = record["categorical_profile"]
    else:
        attempt.stage = "completion"
        parameter, attempt.parameter_reference = parameter_input(record, run_root)
        raw, presentation, witnesses, information = EXECUTION.verification_input(parameter)
        return raw, {"complete-exact-nfr-presentation@v1": "braided_fusion_category",
                     "complete-exact-nf-presentation@v1": "fusion_category"}[presentation], witnesses, information
    return (CI.source_bytes(spec), profile,
            {name: CI.source_bytes(value) for name, value in auxiliary.items()}, information)


def _verify_input(record, run_root, proof_output, attempt):
    """Resolve research input, then use one mathematical verification product."""
    raw, profile, witnesses, information = _verification_input(record, run_root, attempt)
    attempt.stage = "verification"
    attempt.proof = VERIFICATION.verify_record(raw, braided=profile == "braided_fusion_category",
        progress=EXECUTION.forward_progress, **witnesses)
    attempt.stage = "retention"
    proof_output.mkdir()
    attempt.retained_verification = RECORD.retain(attempt.proof, proof_output / RECORD.FILE)
    if attempt.proof.outcome != "PROVED":
        attempt.stage = "verification"
        return None
    if information is not None:
        CONSTRUCTION.retain(proof_output, RECORD.input_reference(attempt.proof), information,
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
             "verification_outcome": None, "verification_record_id": None,
             "complete_verification_root": None,
             "identity_wall_budget_seconds": None}
    attempt = SimpleNamespace(stage="verification" if supplied else "completion", proof=None,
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
        # The writer published these checked bytes and returned their record.
        # Keep that result, including on a later failure/interruption;
        # never scan a path which might belong to an earlier attempt.
        proof = attempt.retained_verification
        if proof is not None:
            outcome = proof.outcome
            proof_id = RECORD.reference(proof)["artifact_id"]
            entry["verification_proved"] = outcome == "PROVED"
            entry["verification_outcome"] = outcome
            entry["verification_record_id"] = proof_id
            entry["complete_verification_root"] = "verification/%04d" % ordinal
            if outcome == "PROVED":
                entry["retained_root"] = entry["complete_verification_root"]
                entry["retained_root_reference"] = proof_id
                entry["outcome"] = "verifier_positive"
                entry["identity"] = None
                if "reason" not in entry:
                    entry["reason"] = "complete category and proof retained"
                record["outcome"] = entry["outcome"]
                record["retained_root_reference"] = proof_id
            if outcome != "PROVED":
                entry["outcome"] = {"DISPROVED": "verifier_rejection",
                                    "INPUT_INVALID": "verifier_rejection",
                                    "UNSUPPORTED": "unsupported"}.get(outcome, "unresolved")
                entry["stage"] = attempt.stage
                entry["reason"] = outcome + ": " + proof.checks[-1]["detail"]
                record["outcome"] = entry["outcome"]
        if attempt.proof is not None and proof is None:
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
            "verification_record_id": entry["verification_record_id"],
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
        inspected = read_validation_proof(worker.run_root, entry)
        inputs = read_validation_input(record, entry, worker.run_root, inspected)
        spec = inputs["spec"]
        if (inspected["proposition_profile"] != "braided-fusion-category-validity@v1" or
                spec["indexing"] != "scalar@v1"):
            raise ConstructionUnsupported("scalar identity requires complete scalar N/F/R; use scoped matrix comparison for matrix proofs")
        raw = inspected["complete_spec_raw"]
        relative = "identities/%04d.json" % ordinal
        proof_reference = inspected["result_reference"]
        evidence = entry.get("identity_evidence")
        if evidence is not None:
            if evidence.get("path") != relative or evidence.get("verification") != proof_reference:
                raise ResearchInputError("identity does not bind this original proof")
            identity_raw = FILES.read_regular(Path(CANDIDATE.resolve_file(worker.run_root, relative)))
            kernel = CI.loads_canonical_document(identity_raw)
            if evidence.get("kernel") != REFERENCE.build("identity-%d" % ordinal, kernel["schema"], identity_raw):
                raise ResearchInputError("recorded identity bytes changed")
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


def read_validation_proof(run_root, validation):
    """Bind one research occurrence to the public complete positive product."""
    ordinal = validation.get("ordinal")
    relative = "verification/%04d" % ordinal if type(ordinal) is int and ordinal > 0 else None
    if relative is None or validation.get("complete_verification_root") != relative or validation.get("retained_root") != relative:
        raise ResearchInputError("validation changed its complete proof location")
    root = Path(run_root) / relative
    marker = CATEGORY_PROOF.marker(root)
    if marker is None:
        raise ResearchInputError("validation has no retained category proof")
    CANDIDATE.resolve_file(run_root, relative + "/" + marker)
    inspected = CATEGORY_PROOF.read(root, include_construction=False)
    identifier = inspected["result_reference"]["artifact_id"]
    # Original completed research records remain readable. Fresh attempts only
    # write CATEGORY.json and the verification_record_id field.
    field = "verification_record_id" if "record" in inspected else "verification_receipt_id"
    if validation.get(field) != identifier or validation.get("retained_root_reference") != identifier:
        raise ResearchInputError("validation changed its original complete proof")
    return inspected


def read_validation_input(record, validation, run_root, inspected):
    """Check a research occurrence against its independently readable proof.

    No current constructor/parameter validator runs. Complete supplied values
    must match exactly; structured input provenance and any recorded restriction
    relation retain their own checks, without becoming category-validity rules.
    """
    original = CATEGORY_PROOF.mathematical_inputs(inspected)
    if "categorical_profile" in record:
        spec, auxiliary = _complete_input(record, run_root)
        profile = record["categorical_profile"]
        if not CI.same_source_value(original, {"spec": spec, **auxiliary}):
            raise ResearchInputError("complete proof differs from its original mathematical input")
    else:
        parameter, source = parameter_input(record, run_root)
        if validation.get("parameter_reference") != source:
            raise ResearchInputError("construction proof changed its recorded parameter source")
        body = parameter["body"]
        profile = {"complete-exact-nfr-presentation@v1": "braided_fusion_category",
                   "complete-exact-nf-presentation@v1": "fusion_category"}[body["requested_output"]]
        if "spec" in body and not CI.same_source_value(body["spec"], original["spec"]):
            raise ResearchInputError("supplied presentation differs from the original complete proof")
        if parameter["schema"] in ("symmetry-scalar-subcategory-parameter@v1-candidate",
                                    "symmetry-fusion-subcategory-parameter@v1-candidate",
                                    "symmetry-braided-subcategory-parameter@v1-candidate"):
            from autotqft.completion.subcategory import check_restriction
            check_restriction(body["parent"]["spec"], body["simple_labels"], original["spec"])
        for name in CONTRACT.WITNESS_NAMES:
            if body.get(name) is not None and not CI.same_source_value(body[name], original.get(name)):
                raise ResearchInputError("complete proof changed its supplied mathematical witness")
    if inspected["proposition_profile"] != _MATRIX_PROPOSITIONS[profile]:
        raise ResearchInputError("complete proof differs from its original NF/NFR profile")
    return original


def _matrix_parent(run_root, candidate, validation, profile):
    """Read original proof for the explicitly requested comparison scope."""
    ordinal = validation.get("ordinal")
    relative = "verification/%04d" % ordinal if type(ordinal) is int and ordinal > 0 else None
    if (relative is None or validation.get("complete_verification_root") != relative or
            validation.get("candidate_record_id") != candidate.get("candidate_record_id")):
        raise ResearchInputError("matrix comparison changed its candidate/validation occurrence")
    if validation.get("retained_root") == relative:
        inspected = read_validation_proof(run_root, validation)
        original = read_validation_input(candidate, validation, run_root, inspected)
        return _matrix_profile(inspected, profile, original["spec"]["indexing"])
    # Original structured archives keep their producing protocol; new Worker
    # attempts never write this second result/proof join.
    from autotqft.evidence import finite_symmetry as BRIDGE
    CANDIDATE.resolve_file(run_root, relative + "/RECEIPT.json")
    inspected = CATEGORY_PROOF.read(run_root / relative)
    result_root = "validations/%04d" % ordinal
    if validation.get("retained_root") != result_root:
        raise ResearchInputError("matrix comparison needs the original complete category/proof join")
    CANDIDATE.resolve_file(run_root, result_root + "/RESULT.json")
    opened = BRIDGE.inspect_retained_result(run_root / result_root)
    if (opened["source_candidate_raw"] != Path(CANDIDATE.resolve_file(run_root, candidate["artifact"])).read_bytes() or
            opened["result"]["result_id"] != validation.get("retained_root_reference") or
            opened["result"]["body"]["artifacts"]["verification_receipt"] != inspected["result_reference"] or
            inspected["result_reference"]["artifact_id"] != validation.get("verification_receipt_id")):
        raise ResearchInputError("matrix comparison does not bind its original complete proof and construction")
    return _matrix_profile(inspected, profile,
                           CI.loads_source_json(inspected["complete_spec_raw"])["indexing"])


def _matrix_profile(inspected, profile, indexing):
    PAIR.comparison_parent(inspected, braided=profile == "braided_fusion_category")
    if indexing != "multiplicity@v2":
        raise ResearchInputError("matrix comparison requires matrix-indexed complete inputs")
    return inspected


def _retained_matrix_parent(worker, product_id, profile):
    """Select an authorized original proof, not a result summary or fresh proof."""
    for row in retained_roots(worker, result_ids={product_id}, include_proof=True):
        return _matrix_profile(row["proof"], profile, row["indexing"])
    raise ResearchInputError("comparison needs the selected original complete proof in the permitted retained roots")


def _matrix_read_context(run_root):
    root = Path(run_root)
    ledger = json.loads(Path(CANDIDATE.resolve_file(root, "worker/ledger.json")).read_bytes())
    checked = {}

    def parent(endpoint, profile):
        if set(endpoint) in ({"product_id"}, {"receipt_id"}):
            key = (next(iter(endpoint.values())), profile)
            if key not in checked:
                checked[key] = _retained_matrix_parent(SimpleNamespace(run_root=root), key[0], profile)
            return checked[key]
        if set(endpoint) != {"candidate_record_id", "validation_ordinal"}:
            raise ResearchInputError("comparison endpoint is neither a candidate occurrence nor an original product")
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
        raise ResearchInputError("selected comparison changed its explicit matrix profile or scope")
    artifacts, parents = {}, []
    for endpoint in entry["endpoints"]:
        parent = read_parent(endpoint, profile)
        parents.append(parent)
    if len(parents) != 2:
        raise ResearchInputError("comparison requires exactly two original endpoints")
    subjects = [p["complete_presentation_reference"] for p in parents]
    if isinstance(entry.get("record"), dict) and set(entry["record"]) == {"comparison"}:
        reference = entry["record"]["comparison"]
        path = entry["artifacts"].get(reference["artifact_id"])
        raw = FILES.read_regular(Path(CANDIDATE.resolve_file(root, path)))
        if REFERENCE.build(reference["artifact_id"], PAIR.COMPARISON_FORMAT, raw) != reference:
            raise ResearchInputError("comparison evidence changed its original bytes")
        opened = PAIR.read_comparison(raw, parents)["check"]
        outcome = opened["outcome"] if opened["outcome"] in {"EQUIVALENT", "DISTINCT"} else "unresolved"
        if (opened["scope"] != ("NFR" if profile == "braided_fusion_category" else "NF") or
                outcome != entry["outcome"] or opened["proof_kind"] != entry["proof_kind"]):
            raise ResearchInputError("comparison summary differs from its original checked evidence")
        return dict(opened, categorical_profile=profile)
    # Read original pair/result/replay archives; fresh comparisons do not mint
    # those execution or parent-receipt envelopes.
    for parent in parents:
        for key, raw in parent["artifact_bytes"].items():
            if artifacts.setdefault(key, raw) != raw:
                raise ResearchInputError("selected parents disagree on an artifact")
    if entry.get("proof_kind") == "IDENTICAL_COMPLETE_PRESENTATION":
        if (subjects[0] != subjects[1] or entry.get("outcome") != "EQUIVALENT" or
                entry.get("record") is not None or entry.get("supplied_witness") is not None):
            raise ResearchInputError("identical-presentation comparison changed its complete subjects")
        return {"outcome": "EQUIVALENT", "proof_kind": "IDENTICAL_COMPLETE_PRESENTATION",
                "categorical_profile": profile}
    for key, path in entry["artifacts"].items():
        raw = Path(CANDIDATE.resolve_file(root, path)).read_bytes()
        if artifacts.setdefault(key, raw) != raw:
            raise ResearchInputError("comparison overwrote a parent artifact")
    opened = PAIR.read_matrix_pair_evidence(entry["record"], artifacts)
    selected = {p["complete_presentation_reference"]["artifact_id"]: p["result_reference"] for p in parents}
    actual = {m["subject"]["artifact_id"]: m["parent_receipt"] for m in opened["pair"]["body"]["members"]}
    if (selected != actual or opened["pair"]["body"]["categorical_profile"] != profile or
            opened["result"]["outcome"] != entry.get("outcome") or
            opened["result"]["proof_kind"] != entry.get("proof_kind")):
        raise ResearchInputError("comparison summary differs from its exact selected pair")
    return opened["result"]


def read_matrix_comparison(run_root, entry):
    """Reopen original worker/authorized retained parents and C7 without algebra.

    Parent proofs stay in their original roots. Only new pair artifacts live
    beside the ledger; today's source is not a reading premise.
    Retained product endpoints need their original proof roots, still selected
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
        raise ResearchInputError("select distinct candidate ids and an explicit NF/NFR profile")
    root, ledger, parent = _matrix_read_context(run_root)
    members, identical, edges, representatives = [], {}, {}, {}

    def add_fact(left, right, outcome):
        if left == right:
            if outcome != "EQUIVALENT":
                raise ResearchInputError("a selected candidate cannot be distinct from itself")
            return
        key = tuple(sorted((left, right)))
        if edges.setdefault(key, outcome) != outcome:
            raise ResearchInputError("selected comparisons contradict one another")

    for key in sorted(ids):
        outcome, validation = candidate_outcome([r for r in ledger["validations"] if r["candidate_record_id"] == key])
        if outcome not in {"complete_verified_identity_unresolved", "terminal_complete_verified_identity"}:
            raise ResearchInputError("every selected member needs its original complete positive matrix proof")
        endpoint = dict(candidate_record_id=key, validation_ordinal=validation["ordinal"])
        proof = parent(endpoint, profile)
        subject = proof["complete_presentation_reference"]
        members.append(dict(endpoint, subject=subject,
                            parent_proof=proof["result_reference"]))
        subject_key = CI.canonical_bytes(subject)
        group = identical.setdefault(subject_key, [])
        if group:
            add_fact(group[0], key, "EQUIVALENT")
        group.append(key)
        representatives.setdefault(subject_key, (key, proof))
    source_partition = None
    if identity_method == "near_group_source" and len(representatives) > 1:
        from autotqft.identity.cyclic_near_group import selected_category_partition
        source_partition = selected_category_partition([p for _, p in representatives.values()])
        candidates = {p["complete_presentation_reference"]["artifact_id"]: key
                      for key, p in representatives.values()}
        for left, right, outcome in source_partition["pair_facts"]:
            add_fact(candidates[left], candidates[right], outcome)
    terminal, nonterminal = [], []
    for entry in ledger.get("matrix_comparisons", []):
        endpoints = [row.get("candidate_record_id") for row in entry["endpoints"]]
        if entry.get("categorical_profile") != profile or not all(key in ids for key in endpoints):
            continue
        if len(endpoints) != 2:
            raise ResearchInputError("selected comparison needs exactly two endpoints")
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
                                 "description": "Two complete positive matrix parents: same-run candidate_record_ids or result_ids from list_retained. The selected original complete proofs must remain readable. Existing proofs are read, never copied or recomputed; new candidates still require their producer's validate verb.",
                                 "items": {"type": "string"}},
        "categorical_profile": {"type": "string", "enum": list(_MATRIX_PROPOSITIONS)},
        "supplied_witness": {"oneOf": [{"type": "object", "additionalProperties": False,
            "properties": {"target_presentation_id": {"type": "string"},
                           "target_to_source_labels": {"type": "object", "additionalProperties": {"type": "string"}},
                           "target_basis_gauge": {"type": "object"}},
            "required": ["target_presentation_id", "target_to_source_labels", "target_basis_gauge"]},
            {"type": "string", "description": "The path returned for a research-report experiment in this run; select its three top-level witness fields, leaving other report annotations out of mathematical checking."}, PRIOR_REPORT_SELECTION],
            "description": "Optional full invertible gauge, including unit channels, supplied directly or selected from a generated research report without copying matrices into a tool call. Exact checking only; a failed witness does not trigger search or prove DISTINCT."},
        "seconds": {"type": "number", "exclusiveMinimum": 0,
                    "description": "Explicit total wall budget for this selected C7 decision and certificate replay; exhaustion is unresolved."}},
    "required": ["presentation_ids", "categorical_profile", "seconds"],
})
def compare_matrix(params, worker, program):
    """Compare selected public category products; validity is never recomputed."""
    del program
    from autotqft.dshworker import WorkerRefused
    if worker.run_root is None:
        raise WorkerRefused("invalid_request", "comparison needs a run root for evidence and accounting")
    ids, seconds = params.get("presentation_ids"), params.get("seconds")
    profile, witness = params.get("categorical_profile"), params.get("supplied_witness")
    if (type(ids) is not list or len(ids) != 2 or any(type(key) is not str or not key for key in ids)
            or type(profile) is not str or profile not in _MATRIX_PROPOSITIONS
            or type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds <= 0):
        raise WorkerRefused("invalid_request", "select two products, an explicit NF/NFR profile and a positive finite wall budget")
    started, cpu0, native0 = time.monotonic(), time.process_time(), _children_cpu_seconds()
    witness_fields = ("target_presentation_id", "target_to_source_labels", "target_basis_gauge")
    try:
        if type(witness) is str or (type(witness) is dict and "method_root" in witness):
            from autotqft.search.programs.method_development.verbs import read_selected_report
            _raw, report = read_selected_report(worker, witness)
            # Research annotations are not coefficients or evidence. Check only
            # the selected mathematical witness, without rewriting its report.
            witness = {key: report[key] for key in witness_fields}
        witness = CI.loads_source_json(CI.source_bytes(witness))
    except (OSError, TypeError, ValueError, KeyError, RecursionError) as exc:
        raise WorkerRefused("invalid_request", "exact witness input unavailable: " + type(exc).__name__) from exc
    if witness is not None and (type(witness) is not dict or set(witness) != set(witness_fields) or
            witness["target_presentation_id"] not in ids):
        raise WorkerRefused("invalid_request", "supplied witness must name one selected target and its full gauge")
    selected = []
    for key in ids:
        candidate = next((r for r in worker.ledger["candidates"] if r.get("candidate_record_id") == key), None)
        if candidate is None:
            selected.append({"product_id": key})
            continue
        outcome, validation = candidate_outcome([r for r in worker.ledger["validations"] if r["candidate_record_id"] == key])
        if outcome not in {"complete_verified_identity_unresolved", "terminal_complete_verified_identity"}:
            raise WorkerRefused("invalid_request", "comparison needs two complete positive matrix proofs")
        selected.append({"candidate_record_id": key, "validation_ordinal": validation["ordinal"]})
    comparisons = worker.ledger.setdefault("matrix_comparisons", [])
    entry = dict(ordinal=len(comparisons) + 1, categorical_profile=profile, endpoints=selected,
        requested_seconds=seconds, outcome="unresolved", stage="parents", record=None, artifacts={},
        global_identity_computed=False, novelty_assessed=False)
    if witness is not None:
        entry["supplied_witness"] = witness
    comparisons.append(entry)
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
        supplied = None if witness is None else dict(
            target_side="candidate" if ids.index(witness["target_presentation_id"]) == 0 else "reference",
            target_to_source_labels=witness["target_to_source_labels"],
            target_basis_gauge=witness["target_basis_gauge"])
        entry["stage"] = "comparison"
        worker.checkpoint()
        check = PAIR.compare_inputs(*(p["complete_spec_raw"] for p in parents),
            braided=profile == "braided_fusion_category", seconds=remaining(),
            supplied_witness=supplied, progress=EXECUTION.forward_progress)
        document = PAIR.comparison_record(check, parents, supplied_witness=supplied)
        raw = CI.source_bytes(document)
        reference = REFERENCE.build("category-comparison-%d" % entry["ordinal"], PAIR.COMPARISON_FORMAT, raw)
        directory = worker.run_root / "matrix-comparisons" / ("%04d" % entry["ordinal"])
        directory.mkdir(parents=True, exist_ok=False)
        path = directory / "comparison.json"
        FILES.write_bytes_new(path, raw)
        entry.update(record={"comparison": reference},
            artifacts={reference["artifact_id"]: path.relative_to(worker.run_root).as_posix()},
            outcome=check["outcome"] if check["outcome"] in {"EQUIVALENT", "DISTINCT"} else "unresolved",
            proof_kind=check["proof_kind"], detail=check["detail"],
            stage="complete" if check["outcome"] in {"EQUIVALENT", "DISTINCT"} else "comparison")
    except Exception as exc:
        entry.update(outcome="unresolved", reason=_reason(_chain(exc)))
    finally:
        entry.update(seconds=round(time.monotonic()-started, 6), cpu_seconds=round(time.process_time()-cpu0, 6),
                     native_cpu_seconds=round(_children_cpu_seconds()-native0, 6))
        worker.checkpoint()
    return {"authority": AUTHORITY, **matrix_comparison_view(entry)}
