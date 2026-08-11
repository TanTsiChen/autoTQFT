"""Closure controls for the fixed 81-profile category-v2 candidate universe."""

import hashlib
import json

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_category_v2_candidate as CATEGORY_V2
import solver_verifier_category_v2_matrix_pair_adapter as MATRIX_PAIR
import solver_verifier_category_v2_profile_registry as PROFILES
import solver_verifier_contract as CONTRACT


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("invalid category-v2 closure accepted: " + label)


def _json_bytes(document):
    return json.dumps(
        document, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def _reference(name, schema, raw):
    return CONTRACT.artifact_reference(
        "category-v2-profile-test-" + name + "-sha256-" +
        hashlib.sha256(raw).hexdigest(),
        schema,
        raw,
    )


def _old_evidence_closure(old_registry, combined_registry):
    assignments = []
    references = {}
    for role in ("presentation", "membership", "independent-replay"):
        raw = _json_bytes({"role": role})
        reference = _reference(role, "json-document-source@v1", raw)
        assignments.append((reference, raw))
        references[role] = reference
    old_resolved, old_assignments = CLOSURE.build_and_resolve_closure(
        tuple(references.values()), assignments, old_registry
    )
    evidence = CATEGORY_V2.build_candidate_evidence_manifest(
        old_resolved,
        presentation=references["presentation"],
        candidate_membership=references["membership"],
        independent_identity_replay=references["independent-replay"],
    )
    evidence_raw = CI.canonical_bytes(evidence)
    evidence_reference = CATEGORY_V2.evidence_manifest_reference(evidence)
    old_manifest = old_resolved.manifest
    old_manifest_raw = CI.canonical_bytes(old_manifest)
    old_manifest_reference = CLOSURE.manifest_reference(old_manifest)
    new_assignments = [
        *old_assignments,
        (old_manifest_reference, old_manifest_raw),
        (evidence_reference, evidence_raw),
    ]
    resolved, _canonical = CLOSURE.build_and_resolve_closure(
        (evidence_reference,), new_assignments, combined_registry
    )
    assert resolved.root_ids == (evidence_reference["artifact_id"],)
    assert resolved.artifact_bytes(evidence_reference["artifact_id"]) == (
        evidence_raw
    )
    assert resolved.artifact_bytes(old_manifest_reference["artifact_id"]) == (
        old_manifest_raw
    )
    assert old_registry.reference["artifact_id"] in resolved.artifact_ids
    rejects(
        lambda: CLOSURE.build_and_resolve_closure(
            (evidence_reference,),
            [row for row in new_assignments
             if row[0] != old_manifest_reference],
            combined_registry,
        ),
        "candidate evidence without its exact source closure manifest",
    )


def _binding(reference, role):
    return {
        "schema": MATRIX_PAIR.BYTE_BINDING_SCHEMA,
        "role": role,
        "media_type": "application/json",
        "byte_count": reference["byte_count"],
        "digest_algorithm": "sha256",
        "sha256": reference["sha256"],
    }


def _matrix_indeterminate_closure(combined_registry):
    candidate_raw = _json_bytes({"schema": "spec@v2", "side": "candidate"})
    reference_raw = _json_bytes({"schema": "spec@v2", "side": "reference"})
    candidate_reference = _reference("matrix-candidate", "spec@v2", candidate_raw)
    reference_reference = _reference("matrix-reference", "spec@v2", reference_raw)
    result = {
        "schema": MATRIX_PAIR.PAIR_RESULT_SCHEMA,
        "ruleset": MATRIX_PAIR.PAIR_RESULT_RULESET,
        "claim_scope": MATRIX_PAIR.PAIR_RESULT_CLAIM_SCOPE,
        "outcome": "INDETERMINATE",
        "categorical_profile": "fusion_category",
        "proof_kind": "IMPLEMENTATION_FAILURE",
        "detail": "the exact pair decision did not close",
        "evidence": {},
        "subjects": {
            "schema": MATRIX_PAIR.PAIR_SUBJECT_SCHEMA,
            "candidate": _binding(candidate_reference, "candidate"),
            "reference": _binding(reference_reference, "reference"),
        },
    }
    result_raw = _json_bytes(result)
    result_reference = _reference(
        "matrix-result", MATRIX_PAIR.PAIR_RESULT_SCHEMA, result_raw
    )
    receipt = {
        "schema": MATRIX_PAIR.REPLAY_SCHEMA,
        "ruleset": MATRIX_PAIR.REPLAY_RULESET,
        "claim_scope": MATRIX_PAIR.REPLAY_CLAIM_SCOPE,
        "replay_state": "NONTERMINAL_RESULT_REJECTED",
        "detail": "nonterminal outcomes cannot become terminal evidence",
        "proposal_terminal_replay_valid": False,
        "replayed_pair_outcome": None,
        "replayed_pair_proof_kind": None,
        "proof_replay": {},
        "bindings": {
            "candidate": _binding(candidate_reference, "candidate"),
            "reference": _binding(reference_reference, "reference"),
            "serialized_result": _binding(
                result_reference, "serialized_pair_result"
            ),
            "requested_profile": "fusion_category",
            "expected_pair_schema": MATRIX_PAIR.PAIR_RESULT_SCHEMA,
            "expected_pair_ruleset": MATRIX_PAIR.PAIR_RESULT_RULESET,
            "expected_pair_claim_scope": MATRIX_PAIR.PAIR_RESULT_CLAIM_SCOPE,
        },
        "authority": {
            field: False for field in MATRIX_PAIR._AUTHORITY_FIELDS
        },
    }
    receipt_raw = _json_bytes(receipt)
    receipt_reference = _reference(
        "matrix-receipt", MATRIX_PAIR.REPLAY_SCHEMA, receipt_raw
    )
    MATRIX_PAIR.loads_pair_result_artifact(result_raw)
    MATRIX_PAIR.loads_replay_receipt_artifact(receipt_raw)
    pair = MATRIX_PAIR.record_indeterminate_pair(
        candidate_reference=candidate_reference,
        candidate_local_validity=receipt_reference,
        reference_reference=reference_reference,
        reference_local_validity=receipt_reference,
        profile="fusion_category",
        support_references=(result_reference, receipt_reference),
        reason="the exact matrix pair remains unresolved",
    )
    pair_raw = CI.canonical_bytes(pair)
    pair_reference = CATEGORY_V2.pair_disposition_reference(pair)
    assignments = [
        (candidate_reference, candidate_raw),
        (reference_reference, reference_raw),
        (result_reference, result_raw),
        (receipt_reference, receipt_raw),
        (pair_reference, pair_raw),
    ]
    resolved, _canonical = CLOSURE.build_and_resolve_closure(
        (pair_reference,), assignments, combined_registry
    )
    assert resolved.root_ids == (pair_reference["artifact_id"],)
    CATEGORY_V2.loads_pair_disposition(
        resolved.artifact_bytes(pair_reference["artifact_id"])
    )
    rejects(
        lambda: CLOSURE.build_and_resolve_closure(
            (pair_reference,),
            [row for row in assignments if row[0] != receipt_reference],
            combined_registry,
        ),
        "matrix pair without its replay receipt bytes",
    )

    duplicate_raw = result_raw[:-1] + b',"outcome":"EQUIVALENT"}'
    duplicate_reference = _reference(
        "duplicate-matrix-result",
        MATRIX_PAIR.PAIR_RESULT_SCHEMA,
        duplicate_raw,
    )
    rejects(
        lambda: CLOSURE.build_and_resolve_closure(
            (duplicate_reference,),
            ((duplicate_reference, duplicate_raw),),
            combined_registry,
        ),
        "a matrix result with a duplicate JSON key",
    )


def main():
    old_registry, unchecked = PROFILES._compiled_registry_pair()
    combined = PROFILES.compile_category_v2_profile_registry_candidate()
    assert combined is unchecked
    assert combined.document["registry_id"] == (
        PROFILES.COMBINED_PROFILE_REGISTRY_ID
    )
    old_rows = {
        row["artifact_schema"]: row
        for row in old_registry.document["body"]["profiles"]
    }
    combined_rows = {
        row["artifact_schema"]: row
        for row in combined.document["body"]["profiles"]
    }
    assert len(old_rows) == PROFILES.BASE_PROFILE_COUNT == 70
    assert len(combined_rows) == PROFILES.COMBINED_PROFILE_COUNT == 81
    assert all(combined_rows[schema] == row
               for schema, row in old_rows.items())
    assert combined.scientific_authority is False

    _old_evidence_closure(old_registry, combined)
    _matrix_indeterminate_closure(combined)

    print(
        "solver_verifier_category_v2_profile_registry_test: immutable "
        "70-profile base plus 11 exact evidence/category/matrix profiles, "
        "old-closure dependency closure, duplicate-key rejection, matrix "
        "INDETERMINATE closure, and no scientific authority passed"
    )


if __name__ == "__main__":
    main()
