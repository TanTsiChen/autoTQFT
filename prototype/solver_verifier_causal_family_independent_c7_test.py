"""Focused exact and adversarial checks for family-batched independent C7."""

import copy

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_fr_independent_c7 as INDEPENDENT
import atlas_r_primary_artifact as R_ARTIFACT
import canonical_identity as CI
import kb_identity_v2 as K2
import solver_verifier_causal_family_identity as PRIMARY
import solver_verifier_causal_family_independent_c7 as C7
import solver_verifier_causal_finite_family_package as PACKAGE
import solver_verifier_contract as CONTRACT


_LABELS = ["1", "x"]
_N = [
    ["1", "1", "1", 1],
    ["1", "x", "x", 1],
    ["x", "1", "x", 1],
    ["x", "x", "1", 1],
]


def _rejects(action, label, exception=C7.CausalFamilyIndependentC7Rejected):
    try:
        action()
    except exception:
        return
    raise AssertionError("family independent C7 accepted " + label)


def _reference(artifact_id, schema, marker=None):
    raw = CI.canonical_bytes({
        "fixture": artifact_id if marker is None else marker})
    return CONTRACT.artifact_reference(artifact_id, schema, raw)


def _signature(marker):
    return CI.canonical_json({
        "schema": INDEPENDENT.GAUGE_SIGNATURE_SCHEMA,
        "lattice_canonicalization": INDEPENDENT.LATTICE_CANONICALIZATION,
        "support_pattern": [1],
        "saturated_kernel_basis": [[1]],
        "invariant_vector": [{"rat": [marker, 1]}],
    })


def _result():
    f_signature = _signature(1)
    r_signature = _signature(-1)
    f_identity = K2.mint_spine_identity(
        "F", _LABELS, "1", _N,
        canonical_f_orbit_signature=f_signature)
    r_identity = K2.mint_spine_identity(
        "R", _LABELS, "1", _N,
        canonical_f_orbit_signature=f_signature,
        canonical_joint_fr_orbit_signature=r_signature)
    f_presentation = _reference(
        "family-independent-c7-fixture-f",
        "complete-exact-nf-presentation@v1")
    r_presentation = _reference(
        "family-independent-c7-fixture-r",
        "complete-exact-nfr-presentation@v1")
    fusion = [{
        "presentation": f_presentation,
        "logical_presentation": _reference(
            "family-independent-c7-fixture-logical-f",
            F_ARTIFACT.LOGICAL_SCHEMA),
        "primary_category_identity": copy.deepcopy(f_identity),
        "independent_category_identity": copy.deepcopy(f_identity),
        "canonical_f_orbit_signature": f_signature,
        "signature_candidates": [{
            "candidate_id": "F-000001-00000000",
            "signature": f_signature,
        }],
        "signature_candidate_count": 1,
    }]
    braided = [{
        "presentation": r_presentation,
        "parent_fusion_presentation": copy.deepcopy(f_presentation),
        "logical_presentation": _reference(
            "family-independent-c7-fixture-logical-r",
            R_ARTIFACT.LOGICAL_SCHEMA),
        "primary_category_identity": copy.deepcopy(r_identity),
        "independent_fusion_parent": copy.deepcopy(f_identity),
        "independent_category_identity": copy.deepcopy(r_identity),
        "canonical_joint_fr_orbit_signature": r_signature,
        "signature_candidates": [{
            "candidate_id": "R-000001-00000000",
            "signature": r_signature,
        }],
        "signature_candidate_count": 1,
    }]
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": C7.AUTHORITY,
        "source_lane": "category_coordinates",
        "source_package": _reference(
            "family-independent-c7-fixture-package", PACKAGE.SCHEMA),
        "primary_identity_result": _reference(
            "family-independent-c7-fixture-primary", PRIMARY.SCHEMA),
        "implementation": _reference(
            "family-independent-c7-fixture-implementation",
            C7.IMPLEMENTATION_SCHEMA),
        "runtime_contract": _reference(
            "family-independent-c7-fixture-runtime",
            INDEPENDENT.EXECUTION_RUNTIME.SCHEMA),
        "evaluator_input": _reference(
            "family-independent-c7-fixture-evaluator-input",
            INDEPENDENT.EVALUATOR_INPUT_SCHEMA),
        "evaluator_output": _reference(
            "family-independent-c7-fixture-evaluator-output",
            INDEPENDENT.EVALUATOR_OUTPUT_SCHEMA),
        "canonical_based_ring_payload": copy.deepcopy(
            f_identity["payload"]["based_ring_identity"]["payload"]),
        "canonical_to_source_minimizers": [["1", "x"]],
        "fusion_replays": fusion,
        "braided_replays": braided,
        "fusion_replay_count": 1,
        "braided_replay_count": 1,
        "minimizer_count": 1,
        **{field: True for field in C7._TRUE_FIELDS},
        **{field: False for field in C7._FALSE_FIELDS},
    }
    return {
        "schema": C7.SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "replay_id": C7._content_id(C7.RESULT_PREFIX, C7.RESULT_TAG, body),
        "body": body,
    }


def _remint(document):
    document["replay_id"] = C7._content_id(
        C7.RESULT_PREFIX, C7.RESULT_TAG, document["body"])
    return document


def main():
    result = _result()
    assert C7.validate_result(result) == result

    changed = copy.deepcopy(result)
    changed["body"]["released_authority"] = True
    _rejects(
        lambda: C7.validate_result(_remint(changed)),
        "release authority")

    changed = copy.deepcopy(result)
    changed["body"]["fusion_replays"][0]["signature_candidates"] = []
    changed["body"]["fusion_replays"][0]["signature_candidate_count"] = 0
    _rejects(
        lambda: C7.validate_result(_remint(changed)),
        "an incomplete minimizer fibre")

    changed = copy.deepcopy(result)
    malformed = CI.loads_exact_json(changed["body"]["fusion_replays"][0][
        "signature_candidates"][0]["signature"])
    malformed["saturated_kernel_basis"][0].append(0)
    changed["body"]["fusion_replays"][0]["signature_candidates"][0][
        "signature"] = CI.canonical_json(malformed)
    _rejects(
        lambda: C7.validate_result(_remint(changed)),
        "a malformed invariant lattice")

    changed = copy.deepcopy(result)
    changed["body"]["braided_replays"][0][
        "parent_fusion_presentation"] = _reference(
            "family-independent-c7-fixture-other-f",
            "complete-exact-nf-presentation@v1")
    _rejects(
        lambda: C7.validate_result(_remint(changed)),
        "an absent F parent")

    changed = copy.deepcopy(result)
    changed["body"]["fusion_replays"][0][
        "primary_category_identity"] = K2.mint_spine_identity(
            "F", _LABELS, "1", _N,
            canonical_f_orbit_signature=_signature(2))
    _rejects(
        lambda: C7.validate_result(_remint(changed)),
        "primary-independent SP2 disagreement")

    changed = copy.deepcopy(result)
    changed["body"]["canonical_to_source_minimizers"] = [
        ["1", "x"], ["1", "x"]]
    changed["body"]["minimizer_count"] = 2
    _rejects(
        lambda: C7.validate_result(_remint(changed)),
        "a repeated canonical-label minimizer")

    _rejects(
        lambda: C7.CausalFamilyIndependentC7Execution(result, {}),
        "a caller-forged execution capability")

    retained = {}
    first = _reference(
        "family-independent-c7-logical-collision",
        F_ARTIFACT.LOGICAL_SCHEMA, marker=1)
    second = _reference(
        "family-independent-c7-logical-collision",
        F_ARTIFACT.LOGICAL_SCHEMA, marker=2)
    C7._retain_logical_artifact(
        retained, first, CI.canonical_bytes({"fixture": 1}))
    _rejects(
        lambda: C7._retain_logical_artifact(
            retained, second, CI.canonical_bytes({"fixture": 2})),
        "unequal bytes at one logical address",
        exception=CI.IdentityCollisionError)

    _rejects(
        lambda: C7._reference_matches_raw({}, b"{}", "malformed fixture"),
        "a malformed evidence reference")

    print(
        "solver_verifier_causal_family_independent_c7_test: one common "
        "based ring, complete minimizer-fibre accounting, exact F/R parent "
        "projection, authority ceiling, signature-lattice shape, address "
        "collision, and unforgeable-capability controls passed")


if __name__ == "__main__":
    main()
