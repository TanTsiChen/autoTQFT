"""Fail-closed matrix-pair adapter for the common category-v2 interface.

Terminal matrix outcomes are accepted only from a fresh Julia persisted-replay
process over exact candidate, reference, and serialized-result bytes.  The
runner returns a process-local, noncopyable, one-use observation; a serialized
receipt alone is never authority.  The resulting common pair still has no
released-rule, stable-category-identity, current-view, writer, or product
authority.

Any unreplayed result, operational failure, or search miss can be recorded only
as ``INDETERMINATE``.  This preserves useful local-validity work without
turning absence of a witness into distinctness.
"""

import hashlib
import json
import os
import subprocess
import tempfile

import solver_verifier_category_v2_candidate as CATEGORY_V2
import solver_verifier_contract as CONTRACT
import solver_verifier_equivalence_executor as PAIR_CONTRACT


PAIR_RESULT_SCHEMA = "matrix-equivalence-pair@proposal-v3"
PAIR_RESULT_RULESET = (
    "equivalence@v2-candidate-pair-orbit-decision@proposal-v2")
PAIR_RESULT_CLAIM_SCOPE = (
    "one_frozen_candidate_one_frozen_reference_only_"
    "no_global_quotient_no_census_no_rule_release")
PAIR_SUBJECT_SCHEMA = "matrix-equivalence-subject-pair@proposal-v1"
BYTE_BINDING_SCHEMA = "exact-input-byte-binding@proposal-v1"

REPLAY_SCHEMA = "matrix-equivalence-persisted-replay@proposal-v1"
REPLAY_RULESET = (
    "equivalence@v2-candidate-pair-persisted-replay@proposal-v1")
REPLAY_CLAIM_SCOPE = (
    "one_serialized_candidate_pair_result_only_proposal_replay_"
    "no_rule_release_no_admission_no_identity_no_global_quotient_"
    "no_census_no_writer_no_product")
PROVED_PARENT_REPLAY_SCHEMA = (
    "matrix-equivalence-proved-parent-persisted-replay@proposal-v1")
PROVED_PARENT_REPLAY_RULESET = (
    "equivalence@v2-proved-parent-pair-persisted-replay@proposal-v1")
PROVED_PARENT_REPLAY_CLAIM_SCOPE = (
    "one_serialized_candidate_pair_result_with_two_exact_positive_parents_"
    "proposal_replay_no_rule_release_no_admission_no_identity_"
    "no_global_quotient_no_census_no_writer_no_product")
PROVED_PARENT_PAIR_SCHEMA = (
    "scientific-exact-presentation-pair@v1-candidate")

_HERE = os.path.dirname(os.path.abspath(__file__))
_DRIVER = os.path.join(_HERE, "jl", "matrix_equivalence_replay_driver.jl")

_PROFILE = {
    "fusion_category": ("F", "fusion_category"),
    "braided_fusion_category": ("R", "braided_fusion_category"),
}
_POSITIVE_PARENT_PROFILES = {
    "fusion_category": {
        "fusion-category-validity@v1",
        "braided-fusion-category-validity@v1",
    },
    "braided_fusion_category": {
        "braided-fusion-category-validity@v1",
    },
}
_AUTHORITY_FIELDS = {
    "released_scientific_verdict", "rule_release", "candidate_admission",
    "category_identity", "global_quotient", "census", "writer",
    "product_database",
}
_TERMINAL_PROOFS = {
    "EQUIVALENT": {"EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH"},
    "DISTINCT": {
        "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION",
        "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION",
    },
}
_NONTERMINAL_OUTCOMES = {
    "INDETERMINATE", "UNSUPPORTED", "INPUT_INVALID",
}
_REPLAY_KIND = {
    "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH":
        "DUAL_LABEL_BASIS_EXACT_MATRIX_GAUGE_WITNESS",
    "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION":
        "FRESH_EXHAUSTIVE_UNIT_FIXING_BASED_RING_EXCLUSION",
    "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION":
        "ALL_MAPS_EXACT_UNIT_IDEAL_ENGINE_FREE_REPLAY",
}
_PROOF_REPLAY_FIELDS = {
    "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH": {
        "proof_replay_kind",
        "unit_fixing_based_ring_isomorphism_count_recomputed",
        "witness_checker_ruleset",
        "implementation_independent",
    },
    "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION": {
        "proof_replay_kind",
        "unit_fixing_based_ring_isomorphism_count_recomputed",
        "enumerator_implementation_separate_from_producer",
        "parent_loader_independent",
        "implementation_independent",
    },
    "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION": {
        "proof_replay_kind",
        "unit_fixing_based_ring_isomorphism_count_recomputed",
        "unit_ideal_certificates_replayed",
        "groebner_engine_independent",
        "categorical_proposition_compiler_independent",
        "implementation_independent",
    },
}
_PROVED_PARENT_PROOF_FIELDS = {
    "proved_parent_receipt_mode",
    "repeated_object_verification_skipped",
    "proved_parent_pair_validation_independent",
    "closed_object_proposition_consumed_from_parent_receipts",
}
_OBSERVATION_TOKEN = object()
_PROVED_PARENT_OBSERVATION_TOKEN = object()


class MatrixPairAdapterRejected(ValueError):
    """The matrix-pair candidate boundary failed closed."""


class MatrixPairReplayNonterminal(RuntimeError):
    """Fresh persisted replay produced no terminal candidate evidence."""


def _loads_unique_json(raw, label):
    if not isinstance(raw, bytes):
        raise MatrixPairAdapterRejected(label + " is not exact bytes")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise MatrixPairAdapterRejected(label + " is not UTF-8") from exc

    def object_pairs(pairs):
        value = {}
        for key, item in pairs:
            if key in value:
                raise MatrixPairAdapterRejected(
                    label + " contains a duplicate JSON key")
            value[key] = item
        return value

    try:
        return json.loads(
            text, object_pairs_hook=object_pairs,
            parse_constant=lambda _value: (_ for _ in ()).throw(
                MatrixPairAdapterRejected(
                    label + " contains a non-finite number")))
    except MatrixPairAdapterRejected:
        raise
    except (TypeError, ValueError, json.JSONDecodeError) as exc:
        raise MatrixPairAdapterRejected(label + " is not valid JSON") from exc


def _hash_path(path):
    digest = hashlib.sha256()
    count = 0
    try:
        with open(path, "rb") as handle:
            while True:
                chunk = handle.read(1024 * 1024)
                if not chunk:
                    break
                count += len(chunk)
                digest.update(chunk)
    except OSError as exc:
        raise MatrixPairAdapterRejected(
            "matrix-pair input bytes are unavailable") from exc
    return count, digest.hexdigest()


def reference_for_path(path, artifact_schema, prefix):
    """Build a path-free compact reference without loading the whole file."""
    count, digest = _hash_path(path)
    reference = {
        "schema": CONTRACT.ARTIFACT_REFERENCE_SCHEMA,
        "artifact_id": prefix + digest,
        "artifact_schema": artifact_schema,
        "media_type": "application/json",
        "byte_count": count,
        "sha256": digest,
    }
    return CONTRACT._validate_artifact_reference(reference)


def _validate_reference(reference, label, expected_schema=None):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (TypeError, ValueError, KeyError) as exc:
        raise MatrixPairAdapterRejected(
            label + " is not a compact exact-byte reference") from exc
    if (
            reference["media_type"] != "application/json" or
            (expected_schema is not None and
             reference["artifact_schema"] != expected_schema)):
        raise MatrixPairAdapterRejected(label + " has the wrong profile")
    return reference


def _require_path_reference(path, reference, label):
    _validate_reference(reference, label)
    count, digest = _hash_path(path)
    if reference["byte_count"] != count or reference["sha256"] != digest:
        raise MatrixPairAdapterRejected(
            label + " path bytes differ from their compact reference")


def _binding_from_reference(reference, role):
    return {
        "schema": BYTE_BINDING_SCHEMA,
        "role": role,
        "media_type": "application/json",
        "byte_count": reference["byte_count"],
        "digest_algorithm": "sha256",
        "sha256": reference["sha256"],
    }


def _validate_binding(binding, reference, role, label):
    required = {
        "schema", "role", "media_type", "byte_count",
        "digest_algorithm", "sha256",
    }
    if (
            not isinstance(binding, dict) or set(binding) != required or
            binding != _binding_from_reference(reference, role)):
        raise MatrixPairAdapterRejected(label + " byte binding changed")


def _validate_standalone_binding(binding, role, label):
    required = {
        "schema", "role", "media_type", "byte_count",
        "digest_algorithm", "sha256",
    }
    if (
            not isinstance(binding, dict) or set(binding) != required or
            binding["schema"] != BYTE_BINDING_SCHEMA or
            binding["role"] != role or
            binding["media_type"] != "application/json" or
            isinstance(binding["byte_count"], bool) or
            not isinstance(binding["byte_count"], int) or
            binding["byte_count"] < 0 or
            binding["digest_algorithm"] != "sha256" or
            not isinstance(binding["sha256"], str) or
            len(binding["sha256"]) != 64 or
            any(character not in "0123456789abcdef"
                for character in binding["sha256"])):
        raise MatrixPairAdapterRejected(
            label + " has an invalid exact-byte binding")
    return binding


def loads_matrix_presentation_artifact(raw, expected_schema):
    """Parse a bound matrix input structurally, without proving its profile."""
    if expected_schema not in {"spec@v2", "spec@v3"}:
        raise MatrixPairAdapterRejected(
            "unsupported matrix presentation artifact schema")
    document = _loads_unique_json(raw, "matrix presentation")
    if (
            not isinstance(document, dict) or
            document.get("schema") != expected_schema):
        raise MatrixPairAdapterRejected(
            "matrix presentation changed its declared schema")
    return document


def loads_pair_result_artifact(raw):
    """Parse one proposal result envelope; this grants no terminal claim."""
    document = _loads_unique_json(raw, "matrix pair result artifact")
    required = {
        "schema", "ruleset", "claim_scope", "outcome",
        "categorical_profile", "proof_kind", "detail", "evidence",
    }
    fields = frozenset(document) if isinstance(document, dict) else frozenset()
    if fields not in {frozenset(required), frozenset(required | {"subjects"})}:
        raise MatrixPairAdapterRejected(
            "matrix pair result artifact has the wrong exact field set")
    if (
            document["schema"] != PAIR_RESULT_SCHEMA or
            document["ruleset"] != PAIR_RESULT_RULESET or
            document["claim_scope"] != PAIR_RESULT_CLAIM_SCOPE or
            document["categorical_profile"] not in _PROFILE or
            not isinstance(document["outcome"], str) or
            not isinstance(document["proof_kind"], str) or
            not isinstance(document["detail"], str) or
            not isinstance(document["evidence"], dict) or
            document["outcome"] not in
                set(_TERMINAL_PROOFS) | _NONTERMINAL_OUTCOMES):
        raise MatrixPairAdapterRejected(
            "matrix pair result artifact changed its proposal envelope")
    outcome = document["outcome"]
    proof = document["proof_kind"]
    if outcome in _TERMINAL_PROOFS:
        if proof not in _TERMINAL_PROOFS[outcome] or "subjects" not in document:
            raise MatrixPairAdapterRejected(
                "terminal matrix result lacks its exact proof or subjects")
    if "subjects" in document:
        subjects = document["subjects"]
        if (
                not isinstance(subjects, dict) or
                set(subjects) != {"schema", "candidate", "reference"} or
                subjects["schema"] != PAIR_SUBJECT_SCHEMA):
            raise MatrixPairAdapterRejected(
                "matrix result subject envelope changed")
        _validate_standalone_binding(
            subjects["candidate"], "candidate", "matrix candidate")
        _validate_standalone_binding(
            subjects["reference"], "reference", "matrix reference")
    return document


def loads_replay_receipt_artifact(raw):
    """Parse one replay receipt structurally; fresh-process history is absent."""
    receipt = _loads_unique_json(raw, "matrix replay receipt artifact")
    required = {
        "schema", "ruleset", "claim_scope", "replay_state", "detail",
        "proposal_terminal_replay_valid", "replayed_pair_outcome",
        "replayed_pair_proof_kind", "proof_replay", "bindings", "authority",
    }
    if (
            not isinstance(receipt, dict) or set(receipt) != required or
            receipt["schema"] != REPLAY_SCHEMA or
            receipt["ruleset"] != REPLAY_RULESET or
            receipt["claim_scope"] != REPLAY_CLAIM_SCOPE or
            not isinstance(receipt["replay_state"], str) or
            receipt["replay_state"] not in {
                "EXACT_TERMINAL_REPLAY_VALID",
                "NONTERMINAL_RESULT_REJECTED",
                "REPLAY_REJECTED",
            } or
            not isinstance(receipt["detail"], str) or
            not isinstance(receipt["proof_replay"], dict)):
        raise MatrixPairAdapterRejected(
            "matrix replay receipt artifact changed its exact envelope")
    authority = receipt["authority"]
    if (
            not isinstance(authority, dict) or
            set(authority) != _AUTHORITY_FIELDS or
            any(value is not False for value in authority.values())):
        raise MatrixPairAdapterRejected(
            "matrix replay receipt artifact crossed an authority boundary")
    bindings = receipt["bindings"]
    if (
            not isinstance(bindings, dict) or
            set(bindings) != {
                "candidate", "reference", "serialized_result",
                "requested_profile", "expected_pair_schema",
                "expected_pair_ruleset", "expected_pair_claim_scope"} or
            bindings["requested_profile"] not in _PROFILE or
            bindings["expected_pair_schema"] != PAIR_RESULT_SCHEMA or
            bindings["expected_pair_ruleset"] != PAIR_RESULT_RULESET or
            bindings["expected_pair_claim_scope"] != PAIR_RESULT_CLAIM_SCOPE):
        raise MatrixPairAdapterRejected(
            "matrix replay receipt artifact changed its bindings")
    for key, role in (
            ("candidate", "candidate"),
            ("reference", "reference"),
            ("serialized_result", "serialized_pair_result")):
        _validate_standalone_binding(
            bindings[key], role, "matrix replay " + key)
    if receipt["replay_state"] == "EXACT_TERMINAL_REPLAY_VALID":
        compact = {}
        for key, schema in (
                ("candidate", "matrix-presentation@candidate-v1"),
                ("reference", "matrix-presentation@candidate-v1"),
                ("serialized_result", PAIR_RESULT_SCHEMA)):
            binding = bindings[key]
            compact[key] = {
                "schema": CONTRACT.ARTIFACT_REFERENCE_SCHEMA,
                "artifact_id": "matrix-replay-" + key + "-sha256-" +
                    binding["sha256"],
                "artifact_schema": schema,
                "media_type": binding["media_type"],
                "byte_count": binding["byte_count"],
                "sha256": binding["sha256"],
            }
        _validate_terminal_receipt(
            receipt, compact["candidate"], compact["reference"],
            compact["serialized_result"], {
                "outcome": receipt["replayed_pair_outcome"],
                "proof_kind": receipt["replayed_pair_proof_kind"],
            }, bindings["requested_profile"])
    elif (
            receipt["proposal_terminal_replay_valid"] is not False or
            receipt["replayed_pair_outcome"] is not None or
            receipt["replayed_pair_proof_kind"] is not None or
            receipt["proof_replay"] != {}):
        raise MatrixPairAdapterRejected(
            "nonterminal matrix replay receipt acquired terminal evidence")
    return receipt


def loads_proved_parent_replay_receipt_artifact(raw):
    """Parse one terminal proved-parent replay receipt structurally."""
    receipt = _loads_unique_json(
        raw, "proved-parent matrix replay receipt artifact")
    if (
            not isinstance(receipt, dict) or
            receipt.get("replay_state") != "EXACT_TERMINAL_REPLAY_VALID"):
        raise MatrixPairAdapterRejected(
            "proved-parent replay artifact is not terminal")
    bindings = receipt.get("bindings")
    if not isinstance(bindings, dict):
        raise MatrixPairAdapterRejected(
            "proved-parent replay artifact has no exact bindings")

    def compact(key, artifact_schema):
        binding = bindings.get(key)
        role = (
            "serialized_pair_result"
            if key == "serialized_result" else key)
        _validate_standalone_binding(
            binding, role, "proved-parent replay " + key)
        return {
            "schema": CONTRACT.ARTIFACT_REFERENCE_SCHEMA,
            "artifact_id": (
                "proved-parent-replay-" + key + "-sha256-" +
                binding["sha256"]),
            "artifact_schema": artifact_schema,
            "media_type": binding["media_type"],
            "byte_count": binding["byte_count"],
            "sha256": binding["sha256"],
        }

    candidate = compact("candidate", "matrix-presentation@candidate-v1")
    reference = compact("reference", "matrix-presentation@candidate-v1")
    result = compact("serialized_result", PAIR_RESULT_SCHEMA)
    parent_pair = compact("proved_parent_pair", PROVED_PARENT_PAIR_SCHEMA)
    _validate_proved_parent_terminal_receipt(
        receipt, candidate, reference, result, parent_pair,
        {
            "outcome": receipt["replayed_pair_outcome"],
            "proof_kind": receipt["replayed_pair_proof_kind"],
        }, bindings["requested_profile"])
    return receipt


def _validate_result_document(
        document, candidate_reference, reference_reference, profile):
    required = {
        "schema", "ruleset", "claim_scope", "outcome",
        "categorical_profile", "proof_kind", "detail", "evidence",
        "subjects",
    }
    if (
            not isinstance(document, dict) or set(document) != required or
            document["schema"] != PAIR_RESULT_SCHEMA or
            document["ruleset"] != PAIR_RESULT_RULESET or
            document["claim_scope"] != PAIR_RESULT_CLAIM_SCOPE or
            document["categorical_profile"] != profile or
            not isinstance(document["detail"], str) or
            not isinstance(document["evidence"], dict)):
        raise MatrixPairAdapterRejected(
            "matrix pair result changed its exact proposal envelope")
    outcome = document["outcome"]
    proof = document["proof_kind"]
    if not isinstance(outcome, str) or not isinstance(proof, str):
        raise MatrixPairAdapterRejected(
            "matrix pair result has a non-string outcome or proof kind")
    if outcome not in _TERMINAL_PROOFS or proof not in _TERMINAL_PROOFS[outcome]:
        raise MatrixPairReplayNonterminal(
            "matrix pair result does not carry a replayable terminal proof")
    subjects = document["subjects"]
    if (
            not isinstance(subjects, dict) or
            set(subjects) != {"schema", "candidate", "reference"} or
            subjects["schema"] != PAIR_SUBJECT_SCHEMA):
        raise MatrixPairAdapterRejected(
            "matrix pair result has an invalid subject envelope")
    _validate_binding(
        subjects["candidate"], candidate_reference, "candidate",
        "matrix candidate")
    _validate_binding(
        subjects["reference"], reference_reference, "reference",
        "matrix reference")
    return document


def _validate_terminal_receipt(
        receipt, candidate_reference, reference_reference, result_reference,
        result_document, profile):
    required = {
        "schema", "ruleset", "claim_scope", "replay_state", "detail",
        "proposal_terminal_replay_valid", "replayed_pair_outcome",
        "replayed_pair_proof_kind", "proof_replay", "bindings", "authority",
    }
    if (
            not isinstance(receipt, dict) or set(receipt) != required or
            receipt["schema"] != REPLAY_SCHEMA or
            receipt["ruleset"] != REPLAY_RULESET or
            receipt["claim_scope"] != REPLAY_CLAIM_SCOPE or
            receipt["replay_state"] != "EXACT_TERMINAL_REPLAY_VALID" or
            receipt["proposal_terminal_replay_valid"] is not True or
            not isinstance(receipt["detail"], str)):
        detail = (
            receipt.get("detail")
            if isinstance(receipt, dict) and
            isinstance(receipt.get("detail"), str)
            else "receipt envelope was invalid")
        raise MatrixPairReplayNonterminal(
            "matrix persisted replay did not establish a terminal result: " +
            detail)
    authority = receipt["authority"]
    if (
            not isinstance(authority, dict) or
            set(authority) != _AUTHORITY_FIELDS or
            any(value is not False for value in authority.values())):
        raise MatrixPairAdapterRejected(
            "matrix persisted replay crossed an authority boundary")
    bindings = receipt["bindings"]
    if (
            not isinstance(bindings, dict) or
            set(bindings) != {
                "candidate", "reference", "serialized_result",
                "requested_profile", "expected_pair_schema",
                "expected_pair_ruleset", "expected_pair_claim_scope"} or
            bindings["requested_profile"] != profile or
            bindings["expected_pair_schema"] != PAIR_RESULT_SCHEMA or
            bindings["expected_pair_ruleset"] != PAIR_RESULT_RULESET or
            bindings["expected_pair_claim_scope"] != PAIR_RESULT_CLAIM_SCOPE):
        raise MatrixPairAdapterRejected(
            "matrix persisted replay changed its exact contract bindings")
    _validate_binding(
        bindings["candidate"], candidate_reference, "candidate",
        "replay candidate")
    _validate_binding(
        bindings["reference"], reference_reference, "reference",
        "replay reference")
    _validate_binding(
        bindings["serialized_result"], result_reference,
        "serialized_pair_result", "replay result")
    outcome = receipt["replayed_pair_outcome"]
    proof = receipt["replayed_pair_proof_kind"]
    if (
            not isinstance(outcome, str) or
            not isinstance(proof, str) or
            outcome != result_document["outcome"] or
            proof != result_document["proof_kind"] or
            proof not in _TERMINAL_PROOFS.get(outcome, set())):
        raise MatrixPairAdapterRejected(
            "matrix replay receipt changed the terminal proposition")
    proof_replay = receipt["proof_replay"]
    if (
            not isinstance(proof_replay, dict) or
            set(proof_replay) != _PROOF_REPLAY_FIELDS[proof] or
            proof_replay.get("proof_replay_kind") != _REPLAY_KIND[proof] or
            proof_replay.get("implementation_independent") is not False):
        raise MatrixPairAdapterRejected(
            "matrix replay receipt lacks its exact proof replay boundary")
    count = proof_replay["unit_fixing_based_ring_isomorphism_count_recomputed"]
    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        raise MatrixPairAdapterRejected(
            "matrix replay receipt has invalid exact map accounting")
    if proof == "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH":
        if (
                count < 1 or
                proof_replay["witness_checker_ruleset"] !=
                    "equivalence@v2-matrix-gauge-witness-dual-basis@proposal-v1"):
            raise MatrixPairAdapterRejected(
                "matrix witness replay changed its exact checker contract")
    elif proof == "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION":
        if (
                count != 0 or
                proof_replay["enumerator_implementation_separate_from_producer"]
                    is not True or
                proof_replay["parent_loader_independent"] is not False):
            raise MatrixPairAdapterRejected(
                "matrix based-ring exclusion changed its replay boundary")
    else:
        replayed = proof_replay["unit_ideal_certificates_replayed"]
        if (
                count < 1 or isinstance(replayed, bool) or
                not isinstance(replayed, int) or replayed != count or
                proof_replay["groebner_engine_independent"] is not True or
                proof_replay[
                    "categorical_proposition_compiler_independent"] is not
                    False):
            raise MatrixPairAdapterRejected(
                "matrix unit-ideal exclusion changed its replay boundary")
    return receipt


def _validate_proved_parent_terminal_receipt(
        receipt, candidate_reference, reference_reference, result_reference,
        proved_parent_pair_reference, result_document, profile,
        expected_parent_proposition=None):
    if (
            not isinstance(receipt, dict) or
            receipt.get("schema") != PROVED_PARENT_REPLAY_SCHEMA or
            receipt.get("ruleset") != PROVED_PARENT_REPLAY_RULESET or
            receipt.get("claim_scope") !=
                PROVED_PARENT_REPLAY_CLAIM_SCOPE):
        raise MatrixPairAdapterRejected(
            "proved-parent matrix replay changed its exact contract")
    _validate_reference(
        proved_parent_pair_reference, "proved-parent pair",
        PROVED_PARENT_PAIR_SCHEMA)
    bindings = receipt.get("bindings")
    if (
            not isinstance(bindings, dict) or
            set(bindings) != {
                "candidate", "reference", "serialized_result",
                "proved_parent_pair", "requested_profile",
                "expected_pair_schema", "expected_pair_ruleset",
                "expected_pair_claim_scope",
                "expected_proved_parent_pair_schema"} or
            bindings["expected_proved_parent_pair_schema"] !=
                PROVED_PARENT_PAIR_SCHEMA):
        raise MatrixPairAdapterRejected(
            "proved-parent matrix replay changed its bindings")
    _validate_binding(
        bindings["proved_parent_pair"], proved_parent_pair_reference,
        "proved_parent_pair", "proved-parent replay pair")

    proof_kind = receipt.get("replayed_pair_proof_kind")
    proof_replay = receipt.get("proof_replay")
    consumed_parent_proposition = (
        proof_replay.get(
            "closed_object_proposition_consumed_from_parent_receipts")
        if isinstance(proof_replay, dict) else None)
    if (
            proof_kind not in _PROOF_REPLAY_FIELDS or
            not isinstance(proof_replay, dict) or
            set(proof_replay) !=
                _PROOF_REPLAY_FIELDS[proof_kind] |
                _PROVED_PARENT_PROOF_FIELDS or
            proof_replay["proved_parent_receipt_mode"] is not True or
            proof_replay["repeated_object_verification_skipped"] is not True or
            proof_replay[
                "proved_parent_pair_validation_independent"] is not False or
            consumed_parent_proposition not in
                _POSITIVE_PARENT_PROFILES[profile] or
            (expected_parent_proposition is not None and
             consumed_parent_proposition != expected_parent_proposition)):
        raise MatrixPairAdapterRejected(
            "proved-parent matrix replay changed its exact proof boundary")

    projected = dict(receipt)
    projected["schema"] = REPLAY_SCHEMA
    projected["ruleset"] = REPLAY_RULESET
    projected["claim_scope"] = REPLAY_CLAIM_SCOPE
    projected["bindings"] = {
        key: value for key, value in bindings.items()
        if key not in {
            "proved_parent_pair", "expected_proved_parent_pair_schema"}}
    projected["proof_replay"] = {
        key: value for key, value in proof_replay.items()
        if key not in _PROVED_PARENT_PROOF_FIELDS}
    _validate_terminal_receipt(
        projected, candidate_reference, reference_reference,
        result_reference, result_document, profile)
    return receipt


class _MatrixPairReplayObservationBase:
    """Shared immutable capability for both persisted-replay routes."""

    __slots__ = (
        "_candidate_reference", "_reference_reference", "_result_reference",
        "_proved_parent_pair_reference", "_receipt_reference",
        "_receipt_raw", "_receipt_schema", "_profile", "_outcome",
        "_proof_kind", "_expected_parent_receipts",
        "_expected_parent_proposition", "_assurance_profile", "_used")

    def __init__(
            self, token, expected_token, candidate_reference,
            reference_reference, result_reference, receipt_reference,
            receipt_raw, receipt_schema, profile, outcome, proof_kind, *,
            proved_parent_pair_reference=None,
            expected_parent_receipts=None,
            expected_parent_proposition=None,
            assurance_profile=None):
        if token is not expected_token:
            raise TypeError(
                "matrix replay observations come only from the fixed runner")
        for reference, label, schema in (
                (candidate_reference, "matrix candidate", None),
                (reference_reference, "matrix reference", None),
                (result_reference, "matrix pair result", PAIR_RESULT_SCHEMA),
                (receipt_reference, "matrix replay receipt", receipt_schema)):
            _validate_reference(reference, label, schema)
        if proved_parent_pair_reference is not None:
            _validate_reference(
                proved_parent_pair_reference, "proved-parent pair",
                PROVED_PARENT_PAIR_SCHEMA)
        if expected_parent_receipts is None:
            frozen_parent_receipts = None
        else:
            if (
                    not isinstance(expected_parent_receipts, dict) or
                    set(expected_parent_receipts) != {
                        candidate_reference["artifact_id"],
                        reference_reference["artifact_id"]}):
                raise MatrixPairAdapterRejected(
                    "proved-parent replay lost its two exact parent bindings")
            frozen_parent_receipts = tuple(sorted(
                (subject_id, dict(reference))
                for subject_id, reference in
                expected_parent_receipts.items()))
            for _subject_id, reference in frozen_parent_receipts:
                _validate_reference(
                    reference, "proved-parent receipt",
                    CONTRACT.RECEIPT_SCHEMA)
        object.__setattr__(
            self, "_candidate_reference", dict(candidate_reference))
        object.__setattr__(
            self, "_reference_reference", dict(reference_reference))
        object.__setattr__(self, "_result_reference", dict(result_reference))
        object.__setattr__(
            self, "_proved_parent_pair_reference",
            None if proved_parent_pair_reference is None else
            dict(proved_parent_pair_reference))
        object.__setattr__(
            self, "_receipt_reference", dict(receipt_reference))
        object.__setattr__(self, "_receipt_raw", receipt_raw)
        object.__setattr__(self, "_receipt_schema", receipt_schema)
        object.__setattr__(self, "_profile", profile)
        object.__setattr__(self, "_outcome", outcome)
        object.__setattr__(self, "_proof_kind", proof_kind)
        object.__setattr__(
            self, "_expected_parent_receipts", frozen_parent_receipts)
        object.__setattr__(
            self, "_expected_parent_proposition",
            expected_parent_proposition)
        object.__setattr__(self, "_assurance_profile", assurance_profile)
        object.__setattr__(self, "_used", False)

    def __setattr__(self, _name, _value):
        raise AttributeError("matrix replay observations are immutable")

    def __reduce__(self):
        raise TypeError("matrix replay observations are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("matrix replay observations are process-local")

    def __copy__(self):
        raise TypeError("matrix replay observations cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("matrix replay observations cannot be copied")

    def _consume(self):
        if self._used:
            raise MatrixPairAdapterRejected(
                "matrix replay observation was already consumed")
        expected_receipt = CONTRACT.artifact_reference(
            self._receipt_reference["artifact_id"], self._receipt_schema,
            self._receipt_raw)
        if expected_receipt != self._receipt_reference:
            raise MatrixPairAdapterRejected(
                "matrix replay observation receipt bytes changed")
        receipt = _loads_unique_json(
            self._receipt_raw, "matrix observation replay receipt")
        result_document = {
            "outcome": self._outcome,
            "proof_kind": self._proof_kind,
        }
        if self._proved_parent_pair_reference is None:
            _validate_terminal_receipt(
                receipt, self._candidate_reference,
                self._reference_reference, self._result_reference,
                result_document, self._profile)
        else:
            _validate_proved_parent_terminal_receipt(
                receipt, self._candidate_reference,
                self._reference_reference, self._result_reference,
                self._proved_parent_pair_reference, result_document,
                self._profile, self._expected_parent_proposition)
        object.__setattr__(self, "_used", True)
        value = {
            "candidate_reference": dict(self._candidate_reference),
            "reference_reference": dict(self._reference_reference),
            "result_reference": dict(self._result_reference),
            "receipt_reference": dict(self._receipt_reference),
            "receipt_raw": self._receipt_raw,
            "profile": self._profile,
            "outcome": self._outcome,
            "proof_kind": self._proof_kind,
        }
        if self._proved_parent_pair_reference is not None:
            value.update({
                "additional_terminal_evidence": (
                    dict(self._proved_parent_pair_reference),),
                "assurance_profile": self._assurance_profile,
                "expected_parent_receipts": {
                    subject_id: dict(reference)
                    for subject_id, reference in
                    self._expected_parent_receipts},
                "expected_parent_proposition":
                    self._expected_parent_proposition,
            })
        return value


class MatrixPairReplayObservation(_MatrixPairReplayObservationBase):
    """One-use evidence from the standalone full-object replay route."""

    __slots__ = ()

    def __init__(
            self, token, candidate_reference, reference_reference,
            result_reference, receipt_reference, receipt_raw, profile,
            outcome, proof_kind):
        super().__init__(
            token, _OBSERVATION_TOKEN, candidate_reference,
            reference_reference, result_reference, receipt_reference,
            receipt_raw, REPLAY_SCHEMA, profile, outcome, proof_kind)


class MatrixProvedParentPairReplayObservation(
        _MatrixPairReplayObservationBase):
    """One-use evidence from a fresh C7 replay over proved parents."""

    __slots__ = ()

    def __init__(
            self, token, candidate_reference, reference_reference,
            result_reference, proved_parent_pair_reference,
            receipt_reference, receipt_raw, profile, outcome, proof_kind,
            expected_parent_receipts, expected_parent_proposition):
        super().__init__(
            token, _PROVED_PARENT_OBSERVATION_TOKEN, candidate_reference,
            reference_reference, result_reference, receipt_reference,
            receipt_raw, PROVED_PARENT_REPLAY_SCHEMA, profile, outcome,
            proof_kind,
            proved_parent_pair_reference=proved_parent_pair_reference,
            expected_parent_receipts=expected_parent_receipts,
            expected_parent_proposition=expected_parent_proposition,
            assurance_profile=(
                "matrix-equivalence-v2-fresh-proved-parent-persisted-"
                "terminal-replay@candidate-v1"))


def _run_fresh_replay_process(arguments, temporary_prefix):
    with tempfile.TemporaryDirectory(prefix=temporary_prefix) as temporary:
        receipt_path = os.path.join(temporary, "receipt.json")
        completed = subprocess.run(
            [*arguments, receipt_path],
            cwd=os.path.join(_HERE, "jl"),
            check=False,
            stdout=subprocess.PIPE,
            # The receipt file owns the replay result. Structured,
            # verdict-inert progress must remain visible to long-running
            # callers instead of being trapped in this adapter process.
            stderr=None,
            text=True,
        )
        if completed.returncode != 0:
            raise MatrixPairReplayNonterminal(
                "fresh matrix persisted-replay process did not complete")
        try:
            with open(receipt_path, "rb") as handle:
                return handle.read()
        except OSError as exc:
            raise MatrixPairReplayNonterminal(
                "fresh matrix persisted replay emitted no receipt") from exc


def observe_fresh_terminal_replay(
        *, candidate_path, candidate_reference, reference_path,
        reference_reference, profile, result_path, result_reference,
        julia_bin, julia_project):
    """Run one fresh Julia persisted replay without a wall-time cutoff."""
    if profile not in _PROFILE:
        raise MatrixPairAdapterRejected("unsupported matrix pair profile")
    if not isinstance(julia_bin, str) or not julia_bin:
        raise MatrixPairAdapterRejected("matrix replay Julia runtime is absent")
    if not isinstance(julia_project, str) or not julia_project:
        raise MatrixPairAdapterRejected("matrix replay Julia project is absent")
    _validate_reference(candidate_reference, "matrix candidate")
    _validate_reference(reference_reference, "matrix reference")
    _validate_reference(
        result_reference, "matrix pair result", PAIR_RESULT_SCHEMA)
    if candidate_reference["artifact_id"] == reference_reference["artifact_id"]:
        raise MatrixPairAdapterRejected(
            "matrix pair requires two distinct presentation identities")
    _require_path_reference(
        candidate_path, candidate_reference, "matrix candidate")
    _require_path_reference(
        reference_path, reference_reference, "matrix reference")
    _require_path_reference(
        result_path, result_reference, "matrix pair result")
    with open(result_path, "rb") as handle:
        result_raw = handle.read()
    result = _validate_result_document(
        _loads_unique_json(result_raw, "matrix pair result"),
        candidate_reference, reference_reference, profile)

    receipt_raw = _run_fresh_replay_process(
        [
            julia_bin,
            "--startup-file=no",
            "--history-file=no",
            "--project=" + julia_project,
            _DRIVER,
            candidate_path,
            reference_path,
            profile,
            result_path,
        ],
        "autotqft-matrix-pair-replay-")

    _require_path_reference(
        candidate_path, candidate_reference, "matrix candidate")
    _require_path_reference(
        reference_path, reference_reference, "matrix reference")
    _require_path_reference(
        result_path, result_reference, "matrix pair result")
    receipt = _validate_terminal_receipt(
        _loads_unique_json(receipt_raw, "matrix replay receipt"),
        candidate_reference, reference_reference, result_reference,
        result, profile)
    receipt_digest = hashlib.sha256(receipt_raw).hexdigest()
    receipt_reference = CONTRACT.artifact_reference(
        "matrix-equivalence-persisted-replay-sha256-" + receipt_digest,
        REPLAY_SCHEMA, receipt_raw)
    return MatrixPairReplayObservation(
        _OBSERVATION_TOKEN,
        candidate_reference, reference_reference, result_reference,
        receipt_reference, receipt_raw, profile,
        receipt["replayed_pair_outcome"],
        receipt["replayed_pair_proof_kind"])


def _proved_parent_pair_contract(
        path, profile, candidate_reference, reference_reference):
    """Reopen the exact pair and retain its endpoint-to-receipt contract."""
    try:
        with open(path, "rb") as handle:
            pair = PAIR_CONTRACT.loads_exact_presentation_pair(handle.read())
    except (OSError, TypeError, ValueError) as exc:
        raise MatrixPairAdapterRejected(
            "proved-parent pair failed its exact portable contract") from exc
    body = pair["body"]
    if body["categorical_profile"] != profile:
        raise MatrixPairAdapterRejected(
            "proved-parent pair changed the requested category profile")
    expected_subjects = {
        candidate_reference["artifact_id"]: candidate_reference,
        reference_reference["artifact_id"]: reference_reference,
    }
    members = {
        row["subject"]["artifact_id"]: row
        for row in body["members"]
    }
    if (
            set(members) != set(expected_subjects) or
            any(members[subject_id]["subject"] != reference
                for subject_id, reference in expected_subjects.items())):
        raise MatrixPairAdapterRejected(
            "proved-parent pair differs from the two exact replay inputs")
    return (
        {
            subject_id: dict(members[subject_id]["parent_receipt"])
            for subject_id in sorted(members)
        },
        body["member_proposition_profile"],
    )


def observe_fresh_proved_parent_terminal_replay(
        *, candidate_path, candidate_reference, reference_path,
        reference_reference, profile, result_path, result_reference,
        proved_parent_pair_path, proved_parent_pair_reference,
        julia_bin, julia_project):
    """Freshly replay C7 while consuming an exact positive-parent pair."""
    if profile not in _PROFILE:
        raise MatrixPairAdapterRejected("unsupported matrix pair profile")
    if not isinstance(julia_bin, str) or not julia_bin:
        raise MatrixPairAdapterRejected("matrix replay Julia runtime is absent")
    if not isinstance(julia_project, str) or not julia_project:
        raise MatrixPairAdapterRejected("matrix replay Julia project is absent")
    for item, label, schema in (
            (candidate_reference, "matrix candidate", None),
            (reference_reference, "matrix reference", None),
            (result_reference, "matrix pair result", PAIR_RESULT_SCHEMA),
            (proved_parent_pair_reference, "proved-parent pair",
             PROVED_PARENT_PAIR_SCHEMA)):
        _validate_reference(item, label, schema)
    if candidate_reference["artifact_id"] == reference_reference["artifact_id"]:
        raise MatrixPairAdapterRejected(
            "matrix pair requires two distinct presentation identities")
    for path, reference, label in (
            (candidate_path, candidate_reference, "matrix candidate"),
            (reference_path, reference_reference, "matrix reference"),
            (result_path, result_reference, "matrix pair result"),
            (proved_parent_pair_path, proved_parent_pair_reference,
             "proved-parent pair")):
        _require_path_reference(path, reference, label)
    expected_parent_receipts, expected_parent_proposition = (
        _proved_parent_pair_contract(
            proved_parent_pair_path, profile,
            candidate_reference, reference_reference))
    with open(result_path, "rb") as handle:
        result_raw = handle.read()
    result = _validate_result_document(
        _loads_unique_json(result_raw, "matrix pair result"),
        candidate_reference, reference_reference, profile)

    receipt_raw = _run_fresh_replay_process(
        [
            julia_bin,
            "--startup-file=no",
            "--history-file=no",
            "--project=" + julia_project,
            _DRIVER,
            candidate_path,
            reference_path,
            profile,
            result_path,
            proved_parent_pair_path,
        ],
        "autotqft-matrix-proved-parent-pair-replay-")

    for path, reference, label in (
            (candidate_path, candidate_reference, "matrix candidate"),
            (reference_path, reference_reference, "matrix reference"),
            (result_path, result_reference, "matrix pair result"),
            (proved_parent_pair_path, proved_parent_pair_reference,
             "proved-parent pair")):
        _require_path_reference(path, reference, label)
    receipt = _validate_proved_parent_terminal_receipt(
        _loads_unique_json(
            receipt_raw, "proved-parent matrix replay receipt"),
        candidate_reference, reference_reference, result_reference,
        proved_parent_pair_reference, result, profile,
        expected_parent_proposition)
    receipt_digest = hashlib.sha256(receipt_raw).hexdigest()
    receipt_reference = CONTRACT.artifact_reference(
        "matrix-equivalence-proved-parent-persisted-replay-sha256-" +
        receipt_digest,
        PROVED_PARENT_REPLAY_SCHEMA, receipt_raw)
    return MatrixProvedParentPairReplayObservation(
        _PROVED_PARENT_OBSERVATION_TOKEN,
        candidate_reference, reference_reference, result_reference,
        proved_parent_pair_reference, receipt_reference, receipt_raw, profile,
        receipt["replayed_pair_outcome"],
        receipt["replayed_pair_proof_kind"],
        expected_parent_receipts, expected_parent_proposition)


def _adapt_consumed_terminal(
        value, candidate_local_validity, reference_local_validity):
    level, categorical_profile = _PROFILE[value["profile"]]
    candidate = CATEGORY_V2.unclassified_comparison_subject(
        category_level=level,
        categorical_profile=categorical_profile,
        mathematical_ruleset="equivalence@v2",
        presentation=value["candidate_reference"],
        local_validity_evidence=candidate_local_validity)
    reference = CATEGORY_V2.unclassified_comparison_subject(
        category_level=level,
        categorical_profile=categorical_profile,
        mathematical_ruleset="equivalence@v2",
        presentation=value["reference_reference"],
        local_validity_evidence=reference_local_validity)
    basis = (
        "exact_equivalence_witness" if value["outcome"] == "EQUIVALENT"
        else "exact_distinctness_obstruction")
    pair = CATEGORY_V2._assemble_pair_disposition_candidate(
        candidate, reference,
        disposition=value["outcome"],
        decision_basis=basis,
        assurance_profile=value.get(
            "assurance_profile",
            "matrix-equivalence-v2-fresh-persisted-terminal-replay@candidate-v1"),
        terminal_evidence=(
            value["result_reference"], value["receipt_reference"],
            *value.get("additional_terminal_evidence", ())))
    return {
        "pair_disposition": pair,
        "replay_receipt_assignment": (
            value["receipt_reference"], value["receipt_raw"]),
        "stable_category_identity_established": False,
        "released_authority": False,
        "current_view_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def adapt_terminal_observation(observation):
    """Consume one fresh terminal replay into one unclassified common pair.

    This compatibility entry point uses the pair-specific replay receipt as
    both endpoint evidence.  A finite multi-pair scope should instead use
    :func:`adapt_terminal_observation_with_positive_parents`, so that one
    presentation keeps the same independently bound local-validity evidence
    in every pair where it occurs.
    """
    if not isinstance(observation, MatrixPairReplayObservation):
        raise MatrixPairAdapterRejected(
            "terminal matrix pair requires a fixed replay observation")
    value = observation._consume()
    return _adapt_consumed_terminal(
        value, value["receipt_reference"], value["receipt_reference"])


def _positive_parent(raw, label):
    try:
        receipt = CONTRACT.loads_exact_document(raw)
    except (TypeError, ValueError) as exc:
        raise MatrixPairAdapterRejected(
            label + " is not an exact verification receipt") from exc
    body = receipt["body"]
    if (
            body["outcome"] != "PROVED" or
            body["verification_scope"] != "one_closed_presentation"):
        raise MatrixPairAdapterRejected(
            label + " is not a positive one-presentation parent")
    return receipt, CONTRACT.document_reference(receipt)


def _adapt_with_positive_parents(
        observation, observation_type, candidate_parent_receipt_raw,
        reference_parent_receipt_raw):
    if not isinstance(observation, observation_type):
        raise MatrixPairAdapterRejected(
            "terminal matrix pair requires a fixed replay observation")
    candidate_receipt, candidate_receipt_reference = _positive_parent(
        candidate_parent_receipt_raw, "matrix candidate parent receipt")
    reference_receipt, reference_receipt_reference = _positive_parent(
        reference_parent_receipt_raw, "matrix reference parent receipt")
    value = observation._consume()
    accepted_profiles = _POSITIVE_PARENT_PROFILES[value["profile"]]
    expected_parent_receipts = value.get("expected_parent_receipts")
    expected_parent_proposition = value.get("expected_parent_proposition")
    for role, receipt, receipt_reference, presentation in (
            ("candidate", candidate_receipt, candidate_receipt_reference,
             value["candidate_reference"]),
            ("reference", reference_receipt, reference_receipt_reference,
             value["reference_reference"])):
        body = receipt["body"]
        if (
                body["subject"] != presentation or
                body["proposition_profile"] not in accepted_profiles or
                (expected_parent_proposition is not None and
                 body["proposition_profile"] !=
                    expected_parent_proposition) or
                (expected_parent_receipts is not None and
                 expected_parent_receipts.get(
                     presentation["artifact_id"]) != receipt_reference)):
            raise MatrixPairAdapterRejected(
                "matrix %s parent does not prove its exact presentation "
                "and proved-parent pair binding" % role)
    adapted = _adapt_consumed_terminal(
        value, candidate_receipt_reference, reference_receipt_reference)
    assignments = (
        (candidate_receipt_reference, candidate_parent_receipt_raw),
        (reference_receipt_reference, reference_parent_receipt_raw),
    )
    adapted["positive_parent_receipt_assignments"] = tuple(sorted(
        assignments, key=lambda row: row[0]["artifact_id"]))
    return adapted


def adapt_terminal_observation_with_positive_parents(
        observation, *, candidate_parent_receipt_raw,
        reference_parent_receipt_raw):
    """Adapt one replay while retaining endpoint-stable validity evidence.

    Both exact parent receipts are revalidated, required to prove the
    corresponding presentation, and required to support the requested
    categorical profile.  This keeps an endpoint's category-v2 subject key
    independent of which pair comparison happened to consume it.  The result
    still establishes only one pair disposition and no category identity,
    quotient, census, release, writer, or product authority.
    """
    return _adapt_with_positive_parents(
        observation, MatrixPairReplayObservation,
        candidate_parent_receipt_raw, reference_parent_receipt_raw)


def adapt_proved_parent_terminal_observation_with_positive_parents(
        observation, *, candidate_parent_receipt_raw,
        reference_parent_receipt_raw):
    """Adapt one fresh C7-only replay over its exact proved parents."""
    return _adapt_with_positive_parents(
        observation, MatrixProvedParentPairReplayObservation,
        candidate_parent_receipt_raw, reference_parent_receipt_raw)


def record_indeterminate_pair(
        *, candidate_reference, candidate_local_validity,
        reference_reference, reference_local_validity, profile,
        support_references, reason):
    """Record a matrix miss or unreplayed result without a terminal claim."""
    if profile not in _PROFILE:
        raise MatrixPairAdapterRejected("unsupported matrix pair profile")
    level, categorical_profile = _PROFILE[profile]
    candidate = CATEGORY_V2.unclassified_comparison_subject(
        category_level=level,
        categorical_profile=categorical_profile,
        mathematical_ruleset="equivalence@v2",
        presentation=candidate_reference,
        local_validity_evidence=candidate_local_validity)
    reference = CATEGORY_V2.unclassified_comparison_subject(
        category_level=level,
        categorical_profile=categorical_profile,
        mathematical_ruleset="equivalence@v2",
        presentation=reference_reference,
        local_validity_evidence=reference_local_validity)
    return CATEGORY_V2.assemble_indeterminate_pair_candidate(
        candidate, reference,
        assurance_profile=(
            "matrix-equivalence-v2-nonterminal-or-unreplayed@candidate-v1"),
        nonterminal_support=tuple(support_references),
        nonterminal_reason=reason)
