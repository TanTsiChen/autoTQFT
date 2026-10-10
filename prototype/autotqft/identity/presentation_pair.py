"""Exact comparison of complete matrix inputs and original pair evidence.

Fresh comparison is conditional mathematics: it neither verifies categories
nor manages research membership. A consumer joins its checked NF/NFR products
to the comparison and reads the resulting record without running algebra.

Original receipt-based pair evidence remains readable through its separate
recorded-evidence functions. That format is not a second fresh execution path.
A pair decision gives no global quotient, category census or novelty claim.
Certificate replay is not algorithmically independent of its compiler.
"""

import functools
import hashlib
import math
import os
from pathlib import Path
import time

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.backends import julia_process as PROCESS
from autotqft.evidence import reference as REFERENCE


PAIR_SCHEMA = "scientific-exact-presentation-pair@v1-candidate"
PAIR_AUTHORITY = (
    "frozen_proved_parent_pair_no_equivalence_verdict_no_quotient_no_writer")

_HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_REPO = os.path.dirname(_HERE)

COMPARISON_FORMAT = "exact-category-comparison@1"


def compare_inputs(left, right, *, braided, seconds=None, supplied_witness=None,
                   environment=None, progress=None):
    """Compare exact matrix data, conditional on positive category premises.

    No category verifier, research occurrence or parent receipt is consulted.
    A supplied witness is checked even for equal inputs. A nonresult or failed
    witness never refutes either category or proves they are distinct.
    """
    if not isinstance(left, bytes) or not isinstance(right, bytes) or type(braided) is not bool:
        raise TypeError("comparison requires original input bytes and an explicit scope")
    remaining = _remaining_time(seconds)
    scope = "NFR" if braided else "NF"
    if left == right and supplied_witness is None:
        return dict(scope=scope, outcome="EQUIVALENT", proof_kind="IDENTICAL_COMPLETE_PRESENTATION",
                    result=None, replay=None, runtime={}, detail="identical original complete inputs")
    result = dict(scope=scope, outcome="UNRESOLVED", proof_kind="COMPARISON_NOT_COMPLETED",
                  result=None, replay=None, runtime={}, detail="")
    try:
        env = dict(os.environ if environment is None else environment)
        runtime = PROCESS.JuliaProcessRuntime.from_environment(env)
        files = {"left.json": left, "right.json": right}
        if supplied_witness is not None:
            if type(supplied_witness) is not dict or set(supplied_witness) != {
                    "target_side", "target_to_source_labels", "target_basis_gauge"} or \
                    supplied_witness["target_side"] not in {"candidate", "reference"}:
                raise ValueError("select the target side, complete label map and all gauge blocks")
            files["witness.json"] = CI.source_bytes(supplied_witness)
        with PROCESS.staged_julia_inputs(files, prefix="autotqft-category-comparison-") as temporary:
            root = Path(temporary)
            command = runtime.command(Path(_REPO) / "prototype/jl/category_compare.jl",
                root / "left.json", root / "right.json", scope,
                root / "witness.json" if supplied_witness is not None else "", root)
            budget = remaining()
            process = PROCESS.capture_process(command, repo=root, environment=env,
                deadline=None if budget is None else time.monotonic() + budget,
                observe_stderr_line=progress)
            if process.returncode:
                raise MatrixPairEquivalenceUnavailable("exact comparison process did not complete: " +
                    PROCESS.process_failure_detail(process.returncode, process.stderr))
            if any((root / name).read_bytes() != raw for name, raw in files.items()):
                raise MatrixPairEquivalenceRejected("comparison changed its staged exact input")
            observed = CI.loads_source_json((root / "check.json").read_bytes(), "comparison result")
            if (type(observed) is not dict or set(observed) != {"result", "replay", "runtime"}
                    or type(observed["runtime"]) is not dict):
                raise MatrixPairEquivalenceRejected("native comparison returned an incomplete check")
        result.update(observed)
        kernel = observed["result"]
        result.update(proof_kind=kernel["proof_kind"], detail=kernel["detail"])
        if kernel["outcome"] in _MATRIX_TERMINAL_PROOFS and \
                isinstance(observed["replay"], dict) and \
                observed["replay"].get("replay_state") == "EXACT_TERMINAL_REPLAY_VALID":
            result["outcome"] = kernel["outcome"]
        elif kernel["outcome"] in _MATRIX_TERMINAL_PROOFS:
            result["detail"] = (observed["replay"] or {}).get("detail") or "mathematical certificate replay did not complete"
        remaining()
        validate_comparison_check(result, left, right, braided=braided,
                                  supplied_witness=supplied_witness)
    except Exception as error:
        result.update(outcome="UNRESOLVED", detail=type(error).__name__ + ": " + str(error))
    return result


def validate_comparison_check(check, left, right, *, braided, supplied_witness=None):
    """Check recorded mathematical scope; this is not a fresh certificate replay."""
    if (type(check) is not dict or set(check) != {"scope", "outcome", "proof_kind", "result", "replay", "runtime", "detail"}
            or check["scope"] != ("NFR" if braided else "NF") or check["outcome"] not in {"EQUIVALENT", "DISTINCT", "UNRESOLVED"}
            or type(check["runtime"]) is not dict or type(check["detail"]) is not str):
        raise MatrixPairEquivalenceRejected("comparison changed its mathematical scope")
    if check["proof_kind"] == "IDENTICAL_COMPLETE_PRESENTATION":
        if left != right or supplied_witness is not None or check["outcome"] != "EQUIVALENT" or \
                check["result"] is not None or check["replay"] is not None:
            raise MatrixPairEquivalenceRejected("identical-input comparison changed its premises")
        return check
    if check["outcome"] == "UNRESOLVED":
        return check
    kernel = loads_pair_result_artifact(CI.source_bytes(check["result"]))
    profile = "braided_fusion_category" if braided else "fusion_category"
    if (kernel["categorical_profile"] != profile or kernel["outcome"] != check["outcome"]
            or kernel["proof_kind"] != check["proof_kind"] or
            kernel["subjects"]["candidate"] != _expected_subject_binding(left, "candidate") or
            kernel["subjects"]["reference"] != _expected_subject_binding(right, "reference") or
            check["runtime"].get("backend") != "julia"):
        raise MatrixPairEquivalenceRejected("comparison differs from its exact inputs or native result")
    replay = check["replay"]
    if (type(replay) is not dict or set(replay) != {"replay_state", "detail", "proof_replay"} or
            replay["replay_state"] != "EXACT_TERMINAL_REPLAY_VALID" or
            type(replay["proof_replay"]) is not dict):
        raise MatrixPairEquivalenceRejected("comparison has no complete mathematical certificate replay")
    _mathematical_replay_fields(check["proof_kind"], replay["proof_replay"], profile)
    if (supplied_witness is not None) != (kernel["evidence"].get("witness_search_route") == "SUPPLIED_EXACT_WITNESS_REPLAY"):
        raise MatrixPairEquivalenceRejected("comparison changed its supplied-witness scope")
    if supplied_witness is not None and (replay["proof_replay"].get("supplied_witness_only") is not True or
            kernel["evidence"].get("based_ring_isomorphism_count") is not None):
        raise MatrixPairEquivalenceRejected("supplied comparison changed its witness-only scope")
    return check


def comparison_parent(parent, *, braided):
    """Select the needed claim from an already checked complete product.

    NFR proves NF, but NF never supplies braiding. Keep the original bytes and
    proof reference: choosing NF does not manufacture a weaker parent product.
    This is a comparison precondition, not category verification.
    """
    profile = "braided_fusion_category" if braided else "fusion_category"
    if parent["proposition_profile"] not in _ACCEPTED_PARENT_PROFILES[profile]:
        raise MatrixPairEquivalenceRejected("parent proof does not establish the requested NF/NFR scope")
    return parent


def comparison_record(check, parents, *, supplied_witness=None):
    """Join a conditional comparison to two publicly reopened positive products.

    Parents are the evidence owner's checked views, not result summaries. The
    comparison retains references; it does not copy either category or source.
    """
    if len(parents) != 2:
        raise MatrixPairEquivalenceRejected("comparison needs exactly two complete parents")
    for parent in parents:
        comparison_parent(parent, braided=check["scope"] == "NFR")
    validate_comparison_check(check, *(p["complete_spec_raw"] for p in parents),
                              braided=check["scope"] == "NFR", supplied_witness=supplied_witness)
    return dict(format=COMPARISON_FORMAT, parents=[p["result_reference"] for p in parents],
                check=check, supplied_witness=supplied_witness)


def read_comparison(raw, parents):
    """Read original comparison evidence and its positive-parent joins, without algebra."""
    document = CI.loads_source_json(raw, "category comparison")
    if type(document) is not dict or set(document) != {"format", "parents", "check", "supplied_witness"} or \
            document["format"] != COMPARISON_FORMAT:
        raise MatrixPairEquivalenceRejected("comparison record has an unsupported shape")
    expected = comparison_record(document["check"], parents, supplied_witness=document["supplied_witness"])
    if document != expected:
        raise MatrixPairEquivalenceRejected("comparison changed its original positive parents")
    return document
_PAIR_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_exact_presentation_pair_v1_candidate.schema.json")

_ACCEPTED_PARENT_PROFILES = {
    "fusion_category": {
        "fusion-category-validity@v1",
        "braided-fusion-category-validity@v1",
    },
    "braided_fusion_category": {
        "braided-fusion-category-validity@v1",
    },
}


class PairEquivalenceRejected(ValueError):
    """A pair, parent binding, or exact kernel result was inconsistent."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


@functools.lru_cache(maxsize=1)
def _pair_schema_validator():
    with open(_PAIR_SCHEMA_PATH, encoding="utf-8") as handle:
        schema = CI.loads_exact_json(handle.read())
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _pair_id(body):
    return "exact-presentation-pair-sha256-" + _sha256(CI.canonical_bytes([
        "autotqft-scientific-exact-presentation-pair@v1",
        PAIR_SCHEMA,
        body,
    ]))


def validate_exact_presentation_pair(document):
    """Validate the portable no-verdict pair document."""
    from autotqft.verification import receipt as RECEIPT
    try:
        CI.canonical_bytes(document)
        _pair_schema_validator().validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise PairEquivalenceRejected(
            "exact presentation-pair structural contract failed") from exc
    if document["pair_id"] != _pair_id(document["body"]):
        raise PairEquivalenceRejected(
            "exact presentation-pair identity does not bind its body")
    body = document["body"]
    if body["authority"] != PAIR_AUTHORITY:
        raise PairEquivalenceRejected(
            "exact presentation-pair authority changed")
    try:
        for row in body["members"]:
            REFERENCE.validate(row["subject"])
            REFERENCE.validate(row["parent_receipt"])
    except (TypeError, ValueError, KeyError) as exc:
        raise PairEquivalenceRejected(
            "exact presentation-pair artifact binding is invalid") from exc
    members = body["members"]
    expected = sorted(
        members,
        key=lambda row: (
            row["subject"]["artifact_id"], row["parent_receipt_id"]))
    if members != expected:
        raise PairEquivalenceRejected(
            "exact presentation-pair members are not canonical")
    subject_ids = [row["subject"]["artifact_id"] for row in members]
    parent_ids = [row["parent_receipt_id"] for row in members]
    if ((len(set(subject_ids)) != 2 or len(set(parent_ids)) != 2) and
            members[0] != members[1]):
        raise PairEquivalenceRejected(
            "repeated pair endpoints must name the same complete parent proof")
    for row in members:
        if (
                row["parent_receipt"]["artifact_id"] !=
                row["parent_receipt_id"] or
                row["parent_receipt"]["artifact_schema"] !=
                RECEIPT.SCHEMA):
            raise PairEquivalenceRejected(
                "pair parent-receipt reference differs from its identity")
    profile = body["categorical_profile"]
    if body["member_proposition_profile"] not in (
            _ACCEPTED_PARENT_PROFILES[profile]):
        raise PairEquivalenceRejected(
            "parent proposition is weaker than the requested pair profile")
    return document


def loads_exact_presentation_pair(raw_bytes):
    try:
        document = CI.loads_canonical_document(raw_bytes, "exact presentation-pair")
    except (UnicodeDecodeError, ValueError) as exc:
        raise PairEquivalenceRejected(
            "exact presentation-pair is not a canonical exact JSON object") from exc
    return validate_exact_presentation_pair(document)


# Matrix full-gauge decisions and their persisted certificate replay.
MATRIX_KERNEL_SCHEMA = "matrix-equivalence-pair@proposal-v3"
MATRIX_KERNEL_RULESET = (
    "equivalence@v2-candidate-pair-orbit-decision@proposal-v2")
MATRIX_KERNEL_SCOPE = (
    "one_frozen_candidate_one_frozen_reference_only_"
    "no_global_quotient_no_census_no_rule_release")

_MATRIX_TERMINAL_PROOFS = {
    "EQUIVALENT": {"EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH"},
    "DISTINCT": {
        "EXACT_SELF_BRAIDING_TRACE_EXCLUSION",
        "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION",
        "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION",
    },
}
_MATRIX_OUTCOMES = set(_MATRIX_TERMINAL_PROOFS) | {
    "INDETERMINATE", "UNSUPPORTED", "INPUT_INVALID"}
_MATRIX_PAIR_PROPOSITIONS = {
    "fusion_category": (
        "exact-fusion-category-presentation-equivalence@v2-matrix-candidate"),
    "braided_fusion_category": (
        "exact-braided-fusion-category-presentation-equivalence@v2-matrix-candidate"),
}


class MatrixPairEquivalenceRejected(ValueError):
    """A matrix pair dependency or exact kernel result was inconsistent."""


class MatrixPairEquivalenceUnavailable(RuntimeError):
    """The pinned exact matrix execution environment was unavailable."""


def _expected_subject_binding(raw, role):
    return {
        "schema": "exact-input-byte-binding@proposal-v1",
        "role": role,
        "media_type": "application/json",
        "byte_count": len(raw),
        "digest_algorithm": "sha256",
        "sha256": _sha256(raw),
    }


# Persisted C7 is a separate certificate check, not another decision algorithm.
PROVED_PARENT_REPLAY_SCHEMA = "matrix-equivalence-proved-parent-persisted-replay@proposal-v1"
_REPLAY_RULESET = "equivalence@v2-proved-parent-pair-persisted-replay@proposal-v1"
_REPLAY_SCOPE = (
    "one_serialized_candidate_pair_result_with_two_exact_positive_parents_"
    "proposal_replay_no_rule_release_no_admission_no_identity_"
    "no_global_quotient_no_census_no_writer_no_product")
_REPLAY_KINDS = {
    "EXACT_SELF_BRAIDING_TRACE_EXCLUSION": "FRESH_EXACT_SELF_BRAIDING_TRACE_EXCLUSION",
    "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH": "DUAL_LABEL_BASIS_EXACT_MATRIX_GAUGE_WITNESS",
    "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION": "FRESH_EXHAUSTIVE_UNIT_FIXING_BASED_RING_EXCLUSION",
    "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION": "ALL_MAPS_EXACT_UNIT_IDEAL_ENGINE_FREE_REPLAY",
}


def _mathematical_replay_fields(kind, proof, profile):
    """One owner of certificate coverage; unrelated execution metadata is not a premise."""
    count = proof.get("unit_fixing_based_ring_isomorphism_count_recomputed")
    supplied = kind == "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH" and proof.get("supplied_witness_only") is True
    if kind == "EXACT_SELF_BRAIDING_TRACE_EXCLUSION" or supplied:
        valid_count = count is None
    elif kind == "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH":
        valid_count = count is None or type(count) is int and count > 0
    else:
        valid_count = type(count) is int and count >= 0
    if not valid_count or kind not in _REPLAY_KINDS:
        raise MatrixPairEquivalenceRejected("matrix replay has invalid map accounting")
    expected = dict(proof_replay_kind=_REPLAY_KINDS[kind],
        unit_fixing_based_ring_isomorphism_count_recomputed=count, implementation_independent=False)
    if kind == "EXACT_SELF_BRAIDING_TRACE_EXCLUSION":
        if profile != "braided_fusion_category":
            raise MatrixPairEquivalenceRejected("self-braiding replay has no braided premise")
    elif kind == "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH":
        expected["witness_checker_ruleset"] = "equivalence@v2-matrix-gauge-witness-dual-basis@proposal-v1"
        if supplied:
            expected["supplied_witness_only"] = True
    elif kind == "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION":
        if count != 0:
            raise MatrixPairEquivalenceRejected("based-ring exclusion retained admissible maps")
        expected.update(enumerator_implementation_separate_from_producer=True, parent_loader_independent=False)
    else:
        if count < 1:
            raise MatrixPairEquivalenceRejected("unit-ideal exclusion has no finite map denominator")
        expected.update(unit_ideal_certificates_replayed=count, groebner_engine_independent=True,
                        categorical_proposition_compiler_independent=False)
    if any(proof.get(key) != value or type(proof.get(key)) is not type(value) for key, value in expected.items()):
        raise MatrixPairEquivalenceRejected("matrix replay changed its complete mathematical assurance")
    return expected


def _replay_binding(reference, role):
    return {"schema": "exact-input-byte-binding@proposal-v1", "role": role,
            "media_type": "application/json", "byte_count": reference["byte_count"],
            "digest_algorithm": "sha256", "sha256": reference["sha256"]}


def _checked_replay_binding(binding, role):
    if (not isinstance(binding, dict) or set(binding) != {
            "schema", "role", "media_type", "byte_count", "digest_algorithm", "sha256"} or
            binding["schema"] != "exact-input-byte-binding@proposal-v1" or
            binding["role"] != role or binding["media_type"] != "application/json" or
            binding["digest_algorithm"] != "sha256"):
        raise MatrixPairEquivalenceRejected("matrix replay changed an exact input binding")
    REFERENCE.validate({
        "schema": REFERENCE.SCHEMA,
        "artifact_id": "matrix-replay-" + role,
        "artifact_schema": "matrix-replay-input@v1",
        "media_type": binding["media_type"], "byte_count": binding["byte_count"],
        "sha256": binding["sha256"]})


def loads_matrix_presentation_artifact(raw, expected_schema):
    """Structural historical read; complete parent validity is a separate join."""
    if not isinstance(raw, bytes):
        raise MatrixPairEquivalenceRejected("matrix presentation requires exact bytes")
    document = CI.loads_source_json(raw, "matrix presentation", allow_float=True)
    if (expected_schema not in {"spec@v2", "spec@v3"} or not isinstance(document, dict) or
            document.get("schema") != expected_schema):
        raise MatrixPairEquivalenceRejected("matrix presentation changed its profile")
    return document


def loads_pair_result_artifact(raw):
    """Read recorded proposal bytes without promoting their declared result."""
    if not isinstance(raw, bytes):
        raise MatrixPairEquivalenceRejected("matrix pair result requires exact bytes")
    document = CI.loads_source_json(raw, "matrix pair result", allow_float=True)
    required = {"schema", "ruleset", "claim_scope", "outcome", "categorical_profile",
                "proof_kind", "detail", "evidence"}
    if (not isinstance(document, dict) or set(document) not in (required, required | {"subjects"}) or
            document["schema"] != MATRIX_KERNEL_SCHEMA or document["ruleset"] != MATRIX_KERNEL_RULESET or
            document["claim_scope"] != MATRIX_KERNEL_SCOPE or
            document["categorical_profile"] not in _MATRIX_PAIR_PROPOSITIONS or
            not isinstance(document["outcome"], str) or document["outcome"] not in _MATRIX_OUTCOMES or
            not isinstance(document["proof_kind"], str) or not isinstance(document["detail"], str) or
            not isinstance(document["evidence"], dict)):
        raise MatrixPairEquivalenceRejected("matrix pair result changed its exact envelope")
    if document["outcome"] in _MATRIX_TERMINAL_PROOFS and (
            document["proof_kind"] not in _MATRIX_TERMINAL_PROOFS[document["outcome"]] or "subjects" not in document):
        raise MatrixPairEquivalenceRejected("terminal matrix result lacks its proof or subjects")
    if "subjects" in document:
        subjects = document["subjects"]
        if (not isinstance(subjects, dict) or set(subjects) != {"schema", "candidate", "reference"} or
                subjects["schema"] != "matrix-equivalence-subject-pair@proposal-v1"):
            raise MatrixPairEquivalenceRejected("matrix result subject envelope changed")
        for role in ("candidate", "reference"):
            _checked_replay_binding(subjects[role], role)
    return document


def loads_proved_parent_replay_receipt_artifact(raw):
    """Check the complete recorded replay contract, not current source or a new run."""
    if not isinstance(raw, bytes):
        raise MatrixPairEquivalenceRejected("matrix replay receipt requires exact bytes")
    receipt = CI.loads_source_json(raw, "matrix replay receipt", allow_float=True)
    required = {"schema", "ruleset", "claim_scope", "replay_state", "detail", "proposal_terminal_replay_valid",
                "replayed_pair_outcome", "replayed_pair_proof_kind", "proof_replay", "bindings", "authority"}
    if (not isinstance(receipt, dict) or set(receipt) != required or
            receipt["schema"] != PROVED_PARENT_REPLAY_SCHEMA or receipt["ruleset"] != _REPLAY_RULESET or
            receipt["claim_scope"] != _REPLAY_SCOPE or receipt["replay_state"] != "EXACT_TERMINAL_REPLAY_VALID" or
            receipt["proposal_terminal_replay_valid"] is not True or not isinstance(receipt["detail"], str)):
        raise MatrixPairEquivalenceRejected("matrix replay has no complete terminal receipt")
    authority = receipt["authority"]
    if (not isinstance(authority, dict) or set(authority) != {
            "released_scientific_verdict", "rule_release", "candidate_admission", "category_identity",
            "global_quotient", "census", "writer", "product_database"} or
            any(value is not False for value in authority.values())):
        raise MatrixPairEquivalenceRejected("matrix replay acquired an unrelated authority")
    bindings = receipt["bindings"]
    if (not isinstance(bindings, dict) or set(bindings) != {
            "candidate", "reference", "serialized_result", "proved_parent_pair", "requested_profile",
            "expected_pair_schema", "expected_pair_ruleset", "expected_pair_claim_scope",
            "expected_proved_parent_pair_schema"} or bindings["requested_profile"] not in _MATRIX_PAIR_PROPOSITIONS or
            bindings["expected_pair_schema"] != MATRIX_KERNEL_SCHEMA or bindings["expected_pair_ruleset"] != MATRIX_KERNEL_RULESET or
            bindings["expected_pair_claim_scope"] != MATRIX_KERNEL_SCOPE or
            bindings["expected_proved_parent_pair_schema"] != PAIR_SCHEMA):
        raise MatrixPairEquivalenceRejected("matrix replay changed its bound proposition")
    for name, role in (("candidate", "candidate"), ("reference", "reference"),
                       ("serialized_result", "serialized_pair_result"), ("proved_parent_pair", "proved_parent_pair")):
        _checked_replay_binding(bindings[name], role)
    outcome, kind, proof = receipt["replayed_pair_outcome"], receipt["replayed_pair_proof_kind"], receipt["proof_replay"]
    if (not isinstance(outcome, str) or not isinstance(kind, str) or
            kind not in _MATRIX_TERMINAL_PROOFS.get(outcome, ()) or not isinstance(proof, dict)):
        raise MatrixPairEquivalenceRejected("matrix replay changed its terminal proof")
    proposition = proof.get("closed_object_proposition_consumed_from_parent_receipts")
    if proposition not in _ACCEPTED_PARENT_PROFILES[bindings["requested_profile"]]:
        raise MatrixPairEquivalenceRejected("matrix replay has an invalid parent proposition")
    expected = _mathematical_replay_fields(kind, proof, bindings["requested_profile"])
    expected.update(proved_parent_receipt_mode=True, repeated_object_verification_skipped=True,
        proved_parent_pair_validation_independent=False,
        closed_object_proposition_consumed_from_parent_receipts=proposition)
    if proof != expected or any(type(proof[key]) is not type(value) for key, value in expected.items()):
        raise MatrixPairEquivalenceRejected("matrix replay changed its complete assurance boundary")
    return receipt


def validate_recorded_replay_join(pair, result, receipt, *, pair_reference, result_reference):
    """Join already validated pair/result/replay records at one read boundary.

    The caller resolves exact references and complete positive parents. This
    checks their recorded proposition, not current source or fresh mathematics.
    No digest is recomputed here.
    """
    body = pair["body"]
    references = {"candidate": body["members"][0]["subject"],
                  "reference": body["members"][1]["subject"],
                  "serialized_result": result_reference, "proved_parent_pair": pair_reference}
    supplied = receipt["proof_replay"].get("supplied_witness_only") is True
    if supplied != (result["evidence"].get("witness_search_route") == "SUPPLIED_EXACT_WITNESS_REPLAY"):
        raise MatrixPairEquivalenceRejected("recorded replay changed its supplied-witness scope")
    if supplied and result["evidence"].get("based_ring_isomorphism_count") is not None:
        raise MatrixPairEquivalenceRejected("a supplied witness does not exhaust label maps")
    if (pair_reference["artifact_id"] != pair["pair_id"] or
            pair_reference["artifact_schema"] != PAIR_SCHEMA or
            result_reference["artifact_schema"] != MATRIX_KERNEL_SCHEMA or
            result["outcome"] not in _MATRIX_TERMINAL_PROOFS or
            result["categorical_profile"] != body["categorical_profile"] or
            any(result["subjects"][role] != _replay_binding(references[role], role)
                for role in ("candidate", "reference")) or
            receipt["bindings"]["requested_profile"] != body["categorical_profile"] or
            receipt["replayed_pair_outcome"] != result["outcome"] or
            receipt["replayed_pair_proof_kind"] != result["proof_kind"] or
            receipt["proof_replay"]["closed_object_proposition_consumed_from_parent_receipts"] != body["member_proposition_profile"] or
            any(receipt["bindings"][key] != _replay_binding(reference,
                    "serialized_pair_result" if key == "serialized_result" else key)
                for key, reference in references.items())):
        raise MatrixPairEquivalenceRejected("recorded replay proves a different exact pair proposition")
    return receipt


def _remaining_time(seconds):
    """One optional caller-declared wall budget, never a mathematical cap."""
    if seconds is not None and (type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds <= 0):
        raise MatrixPairEquivalenceRejected("matrix pair wall budget must be positive and finite")
    deadline = None if seconds is None else time.monotonic() + seconds

    def remaining():
        if deadline is None:
            return None
        value = deadline - time.monotonic()
        if value <= 0:
            raise TimeoutError("selected matrix pair wall budget exhausted; no comparison verdict")
        return value
    return remaining


def _read_pair_artifact(reference, artifacts):
    REFERENCE.validate(reference)
    try:
        raw = artifacts[reference["artifact_id"]]
    except KeyError as exc:
        raise MatrixPairEquivalenceRejected("matrix pair lacks a complete evidence dependency") from exc
    if REFERENCE.build(reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"]) != reference:
        raise MatrixPairEquivalenceRejected("matrix pair dependency changed its exact bytes")
    return raw


def _resolve_matrix_parent(member, artifacts, proposition="fusion-category-validity@v1"):
    from autotqft.verification import closed_object as OBJECT, receipt as RECEIPT
    if member["subject"]["artifact_schema"] not in {
            "complete-exact-nf-presentation@v1", "complete-exact-nfr-presentation@v1", "spec@v3"}:
        raise MatrixPairEquivalenceRejected("matrix selection requires its qualified complete v3 subject domain")
    receipt_raw = _read_pair_artifact(member["parent_receipt"], artifacts)
    receipt = RECEIPT.loads_exact_document(receipt_raw, primary_only=False)
    role = receipt["body"]["verifier_role"]
    if role not in {"primary_exact", "dependent_exact"}:
        raise MatrixPairEquivalenceRejected("matrix parent is not a qualified complete object proof")
    resolve = (OBJECT.resolve_recorded_execution if role == "primary_exact" else
               OBJECT.resolve_recorded_braided_child)
    parent = resolve(receipt_raw,
        lambda ref: _read_pair_artifact(ref, artifacts))
    receipt = parent.receipt
    if (RECEIPT.document_reference(receipt, primary_only=False) != member["parent_receipt"] or
            receipt["body"]["subject"] != member["subject"] or
            receipt["body"]["outcome"] != "PROVED" or
            receipt["body"]["proposition_profile"] != proposition):
        raise MatrixPairEquivalenceRejected("matrix parent proves another complete proposition")
    loads_matrix_presentation_artifact(parent.artifact_bytes(member["subject"]["artifact_id"]), "spec@v3")
    return parent


def _resolve_matrix_pair_parents(pair, artifacts):
    """Resolve both full original proofs, independent of an ambient member set."""
    from autotqft.verification import receipt as RECEIPT
    body = pair["body"]
    profile = body["categorical_profile"]
    if body["member_proposition_profile"] not in _ACCEPTED_PARENT_PROFILES[profile]:
        raise MatrixPairEquivalenceRejected("selected matrix parents do not prove the requested profile")
    parents = []
    checked = {}
    for member in body["members"]:
        key = member["subject"]["artifact_id"]
        if key not in checked:
            checked[key] = _resolve_matrix_parent(member, artifacts, body["member_proposition_profile"])
        parent = checked.get(key)
        if (parent is None or parent.receipt["body"]["subject"] != member["subject"] or
                RECEIPT.document_reference(parent.receipt, primary_only=False) != member["parent_receipt"]):
            raise MatrixPairEquivalenceRejected("matrix pair changed an already checked selected parent")
        if parent.receipt["body"]["proposition_profile"] != body["member_proposition_profile"]:
            raise MatrixPairEquivalenceRejected("matrix parent and pair proposition disagree")
        parents.append(parent)
    return tuple(parents)


def read_matrix_pair_evidence(record, artifacts):
    """Read a retained exact pair/result/replay against complete original parents.

    ``record`` contains their three original artifact references. ``artifacts``
    supplies original bytes, not current implementation files. This reader
    checks recorded scientific joins; it neither authenticates arbitrary input
    nor reruns category algebra. No second pair-disposition or category identity
    envelope is needed.
    """
    if type(record) is not dict or set(record) != {"pair", "result", "replay"}:
        raise MatrixPairEquivalenceRejected("matrix pair evidence needs its pair, result and replay")
    pair = loads_exact_presentation_pair(_read_pair_artifact(record["pair"], artifacts))
    _resolve_matrix_pair_parents(pair, artifacts)
    if record["replay"]["artifact_schema"] != PROVED_PARENT_REPLAY_SCHEMA:
        raise MatrixPairEquivalenceRejected("matrix pair evidence changed its replay profile")
    result = loads_pair_result_artifact(_read_pair_artifact(record["result"], artifacts))
    replay = loads_proved_parent_replay_receipt_artifact(_read_pair_artifact(record["replay"], artifacts))
    validate_recorded_replay_join(pair, result, replay,
        pair_reference=record["pair"], result_reference=record["result"])
    return dict(pair=pair, result=result, replay=replay)
