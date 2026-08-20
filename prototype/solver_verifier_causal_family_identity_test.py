"""Focused exact and adversarial checks for batched scalar family identity."""

import copy
import os

import canonical_identity as CI
import kb_identity_v2 as K2
import solver_verifier_causal_family_identity as IDENTITY
import solver_verifier_causal_finite_family_package as PACKAGE
import solver_verifier_contract as CONTRACT
import solver_verifier_scalar_braiding_quotient as R_QUOTIENT
import solver_verifier_scalar_fusion_quotient as F_QUOTIENT


_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_FIXTURE = os.path.join(
    _REPO, "symmetry",
    "a1_s1_category_crosspath_level_1_release_v1",
    "evidence", "category", "R2_001")


def _load(name):
    with open(os.path.join(_FIXTURE, name), encoding="utf-8") as handle:
        return CI.loads_exact_json(handle.read())


def _reference(artifact_id, schema, value):
    return CONTRACT.artifact_reference(
        artifact_id, schema, CI.canonical_bytes(value))


def _evidence_reference(artifact_id, schema):
    return _reference(artifact_id, schema, {"fixture": artifact_id})


def _family():
    fusion = []
    fusion_names = (
        "atlas_R2_001_1.json",
        "atlas_R2_001_2.json",
    )
    for index, name in enumerate(fusion_names, 1):
        spec = _load(name)
        fusion.append({
            "presentation": _reference(
                "fixture-f-%04d" % index,
                "complete-exact-nf-presentation@v1", spec),
            "spec": spec,
        })

    braided = []
    braided_names = (
        ("solved_R2_001_1_R1.json", 0),
        ("solved_R2_001_1_R2.json", 0),
        ("solved_R2_001_2_R1.json", 1),
        ("solved_R2_001_2_R2.json", 1),
    )
    for index, (name, parent_index) in enumerate(braided_names, 1):
        spec = _load(name)
        braided.append({
            "presentation": _reference(
                "fixture-r-%04d" % index,
                "complete-exact-nfr-presentation@v1", spec),
            "parent_fusion_presentation": copy.deepcopy(
                fusion[parent_index]["presentation"]),
            "spec": spec,
        })
    return fusion, braided


def _rejects(action, label, exception=IDENTITY.CausalFamilyIdentityRejected):
    try:
        action()
    except exception:
        return
    raise AssertionError("family identity accepted " + label)


def _partition(bindings, orbits):
    return {"bindings": bindings, "orbits": orbits}


def _portable_result(fusion, braided, f_identities, r_identities):
    fusion_rows = []
    for index, row in enumerate(fusion, 1):
        fusion_rows.append({
            "presentation": copy.deepcopy(row["presentation"]),
            "verification_receipt": _evidence_reference(
                "fixture-f-receipt-%04d" % index,
                CONTRACT.RECEIPT_SCHEMA),
            "category_identity": copy.deepcopy(
                f_identities[row["presentation"]["artifact_id"]]),
            "quotient_member_index": index,
            "quotient_orbit_index": index,
        })
    braided_rows = []
    for index, row in enumerate(braided, 1):
        braided_rows.append({
            "presentation": copy.deepcopy(row["presentation"]),
            "parent_fusion_presentation": copy.deepcopy(
                row["parent_fusion_presentation"]),
            "verification_receipt": _evidence_reference(
                "fixture-r-receipt-%04d" % index,
                CONTRACT.RECEIPT_SCHEMA),
            "category_identity": copy.deepcopy(
                r_identities[row["presentation"]["artifact_id"]]),
            "quotient_member_index": index,
            "quotient_orbit_index": index,
        })
    fusion_rows.sort(key=lambda row: row["presentation"]["artifact_id"])
    braided_rows.sort(key=lambda row: row["presentation"]["artifact_id"])

    def quotient(name, candidate_schema, kernel_schema, count):
        return {
            "receipt": _evidence_reference(
                name + "-receipt", CONTRACT.RECEIPT_SCHEMA),
            "candidate": _evidence_reference(
                name + "-candidate", candidate_schema),
            "kernel": _evidence_reference(
                name + "-kernel", kernel_schema),
            "orbit_count": count,
        }

    body = {
        "activation": "scientific-milestone-candidate",
        "authority": IDENTITY.AUTHORITY,
        "source_package": _evidence_reference(
            "fixture-causal-package", PACKAGE.SCHEMA),
        "source_lane": "category_coordinates",
        "identity_profile": K2.SPINE_KEY_SCHEMA,
        "fusion_equivalence_ruleset": "equivalence@v1",
        "braided_equivalence_ruleset":
            "equivalence@v1-joint-fr-gauge@2",
        "runtime_contract": _evidence_reference(
            "fixture-runtime", IDENTITY.RUNTIME.SCHEMA),
        "implementation": _evidence_reference(
            "fixture-implementation", IDENTITY.IMPLEMENTATION_SCHEMA),
        "kernel_input": _evidence_reference(
            "fixture-kernel-input", IDENTITY.INPUT_SCHEMA),
        "kernel_result": _evidence_reference(
            "fixture-kernel-result", IDENTITY.KERNEL_SCHEMA),
        "fusion_presentations": fusion_rows,
        "braided_presentations": braided_rows,
        "fusion_quotient": quotient(
            "fixture-f-quotient", F_QUOTIENT.CANDIDATE_SCHEMA,
            F_QUOTIENT.KERNEL_SCHEMA, len(fusion_rows)),
        "braided_quotient": quotient(
            "fixture-r-quotient", R_QUOTIENT.CANDIDATE_SCHEMA,
            R_QUOTIENT.KERNEL_SCHEMA, len(braided_rows)),
        "fusion_presentation_count": len(fusion_rows),
        "braided_presentation_count": len(braided_rows),
        "fusion_identity_count": len(fusion_rows),
        "braided_identity_count": len(braided_rows),
        **{field: True for field in IDENTITY._TRUE_FIELDS},
        **{field: False for field in IDENTITY._FALSE_FIELDS},
    }
    return {
        "schema": IDENTITY.SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "result_id": IDENTITY._content_id(
            IDENTITY.RESULT_PREFIX,
            "autotqft-causal-family-sp2-consistency@v1", body),
        "body": body,
    }


def _remint(document):
    document["result_id"] = IDENTITY._content_id(
        IDENTITY.RESULT_PREFIX,
        "autotqft-causal-family-sp2-consistency@v1", document["body"])
    return document


def main():
    fusion, braided = _family()
    package_id = "causal-scalar-finite-family-package-sha256-" + "0" * 64
    input_document, input_raw, _input_reference = IDENTITY._input_document(
        package_id, fusion, braided)
    kernel, _kernel_raw = IDENTITY._run_kernel(
        input_document, input_raw, fusion, braided, dict(os.environ))
    f_identities, r_identities = IDENTITY._validate_kernel(
        kernel, package_id, fusion, braided)
    assert len(f_identities) == 2
    assert len({identity["id"] for identity in f_identities.values()}) == 2
    assert len(r_identities) == 4
    assert len({identity["id"] for identity in r_identities.values()}) == 4
    for row in braided:
        parent_id = row["parent_fusion_presentation"]["artifact_id"]
        identity = r_identities[row["presentation"]["artifact_id"]]
        assert K2.expected_f_parent_identity(identity) == f_identities[parent_id]

    # Completeness is the N-derived coordinate universe, not map truthiness.
    # A rank-two fixture with a required nonunit coordinate must still fail
    # closed when either its complete F map or complete R map is erased.
    missing_f = copy.deepcopy(fusion[:1])
    missing_f[0]["spec"]["F"] = {}
    missing_f_input, missing_f_raw, _missing_f_reference = (
        IDENTITY._input_document(package_id, missing_f, []))
    _rejects(
        lambda: IDENTITY._run_kernel(
            missing_f_input, missing_f_raw, missing_f, [], dict(os.environ)),
        "an empty F map despite a nonempty N-derived required universe",
        exception=IDENTITY.CausalFamilyIdentityUnavailable)

    parent = copy.deepcopy(fusion[:1])
    missing_r = copy.deepcopy(braided[:1])
    missing_r[0]["parent_fusion_presentation"] = copy.deepcopy(
        parent[0]["presentation"])
    missing_r[0]["spec"]["R"] = {}
    missing_r_input, missing_r_raw, _missing_r_reference = (
        IDENTITY._input_document(package_id, parent, missing_r))
    _rejects(
        lambda: IDENTITY._run_kernel(
            missing_r_input, missing_r_raw, parent, missing_r,
            dict(os.environ)),
        "an empty R map despite a nonempty N-derived required universe",
        exception=IDENTITY.CausalFamilyIdentityUnavailable)

    f_bindings = [{
        "solver_index": index,
        "proposal_artifact": row["presentation"],
    } for index, row in enumerate(fusion, 1)]
    r_bindings = [{
        "pair_index": index,
        "proposal_artifact": row["presentation"],
    } for index, row in enumerate(braided, 1)]
    f_quotient = _partition(f_bindings, [[1], [2]])
    r_quotient = _partition(r_bindings, [[1], [2], [3], [4]])
    assert len(IDENTITY._require_partition_agreement(
        f_quotient, f_identities, "proposal_artifact", "solver_index",
        "fixture fusion")[0]) == 2
    assert len(IDENTITY._require_partition_agreement(
        r_quotient, r_identities, "proposal_artifact", "pair_index",
        "fixture joint F/R")[0]) == 4

    _rejects(
        lambda: IDENTITY._require_partition_agreement(
            _partition(f_bindings, [[1, 2]]), f_identities,
            "proposal_artifact", "solver_index", "false merge"),
        "a quotient that merges distinct SP2 identities")
    same_identity = {
        fusion[0]["presentation"]["artifact_id"]:
            f_identities[fusion[0]["presentation"]["artifact_id"]],
        fusion[1]["presentation"]["artifact_id"]:
            f_identities[fusion[0]["presentation"]["artifact_id"]],
    }
    _rejects(
        lambda: IDENTITY._require_partition_agreement(
            f_quotient, same_identity, "proposal_artifact", "solver_index",
            "false split"),
        "a quotient that splits one SP2 identity")

    changed_kernel = copy.deepcopy(kernel)
    changed_kernel["braided"][0]["parent_fusion_presentation_id"] = (
        fusion[1]["presentation"]["artifact_id"])
    _rejects(
        lambda: IDENTITY._validate_kernel(
            changed_kernel, package_id, fusion, braided),
        "an R identity reassigned to another F parent")

    first_f = fusion[0]
    first_identity = f_identities[first_f["presentation"]["artifact_id"]]
    bad_signature = CI.loads_exact_json(first_identity["payload"][
        "canonical_f_orbit_signature"])
    assert bad_signature["saturated_kernel_basis"]
    bad_signature["saturated_kernel_basis"][0][0] += 1
    malformed_identity = K2.mint_spine_identity(
        "F", first_f["spec"]["labels"], first_f["spec"]["unit"],
        first_f["spec"]["N"],
        canonical_f_orbit_signature=CI.canonical_json(bad_signature))
    _rejects(
        lambda: IDENTITY._validate_f_identity(
            malformed_identity, first_f["spec"], len(first_f["spec"]["F"])),
        "a nonsaturated F character-lattice basis")

    result = _portable_result(
        fusion, braided, f_identities, r_identities)
    assert IDENTITY.validate_result(result) == result

    changed = copy.deepcopy(result)
    changed["body"]["fusion_presentations"][1][
        "quotient_orbit_index"] = 1
    _rejects(
        lambda: IDENTITY.validate_result(_remint(changed)),
        "a portable result that merges distinct identities")

    changed = copy.deepcopy(result)
    changed["body"]["braided_presentations"][0]["category_identity"] = (
        copy.deepcopy(changed["body"]["braided_presentations"][2][
            "category_identity"]))
    _rejects(
        lambda: IDENTITY.validate_result(_remint(changed)),
        "a portable R row with another F parent's identity")

    _rejects(
        lambda: IDENTITY.CausalFamilyIdentityExecution(result, {}),
        "a caller-forged family identity capability")

    print(
        "solver_verifier_causal_family_identity_test: one shared Vec(Z2) "
        "based-ring context produced 2 exact F and 4 exact F/R SP2 "
        "identities; every saturated lattice was independently checked, "
        "both quotient directions agreed, and false merge/split, changed "
        "R parent, missing N-derived F/R universes, malformed lattice, "
        "portable-result, and forged-capability controls passed")


if __name__ == "__main__":
    main()
