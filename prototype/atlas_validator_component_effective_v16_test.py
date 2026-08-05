"""Adversarial controls for effective-v14 plus v15/v16 overlays."""

import copy

import jsonschema

import atlas_fr_receipt_backed_subject as C7
import atlas_validator_component_effective_v16 as EFFECTIVE
import atlas_validator_component_registry_v15 as V15
import atlas_validator_component_registry_v16 as V16
import canonical_identity as CI
import solver_verifier_cr1_successor_compact as COMPACT


def rejects(action, label):
    try:
        action()
    except (ValueError, RuntimeError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid effective v16 contract: " + label)


def main():
    document, raw = EFFECTIVE.load_registry(
        expected_semantic_sha256=EFFECTIVE.REGISTRY_SEMANTIC_SHA256)
    assert raw.rstrip(b"\n") == CI.canonical_bytes(document)
    assert document["product_authority"] is False
    assert document["global_role_completion_claimed"] is False
    assert document["source_registry_closure"][-2:] == [
        {
            "schema": V15.SCHEMA,
            "registry_version": V15.REGISTRY_VERSION,
            "semantic_sha256": V15.REGISTRY_SEMANTIC_SHA256,
        },
        {
            "schema": V16.SCHEMA,
            "registry_version": V16.REGISTRY_VERSION,
            "semantic_sha256": V16.REGISTRY_SEMANTIC_SHA256,
        },
    ]
    pairs = [(row["role"], row["scope"]) for row in document["scope_index"]]
    assert len(pairs) == len(set(pairs)) == document["scope_count"]
    assert (V15.ROLE, C7.F_SCOPE) in pairs
    assert (V15.ROLE, C7.R_SCOPE) in pairs
    assert (V16.ROLE, V16.SCOPE) in pairs
    assert {
        "combined_receipt_and_successor_runtime_contract",
        "receipt_backed_claim_v2_implementation",
        "receipt_backed_support_v3_implementation",
    }.isdisjoint(document["open_requirements"])
    assert {
        "claim_record_validator",
        "independent_receipt_backed_c6_mathematical_executor",
        "native_compact_atlas_n_context_profiles",
        "released_receipt_backed_claim_assurance_and_admission",
        "released_runtime_environment_attestation",
    }.issubset(document["open_requirements"])

    f_resolver = EFFECTIVE.resolve_component(
        V15.ROLE, scope=C7.F_SCOPE, registry=document)
    assert f_resolver is C7.resolve_subject_from_receipt
    compiler = EFFECTIVE.resolve_component(
        V16.ROLE, scope=V16.SCOPE, registry=document)
    assert compiler is COMPACT.compile_successor_profile_registry_candidate
    assert compiler().document["registry_id"] == (
        COMPACT.COMBINED_PROFILE_REGISTRY_ID)

    for role, scope in ((V15.ROLE, C7.F_SCOPE),
                        (V15.ROLE, C7.R_SCOPE),
                        (V16.ROLE, V16.SCOPE)):
        binding = EFFECTIVE.component_binding(
            role, scope=scope, registry=document)
        EFFECTIVE.validate_component_binding(
            binding, role, scope=scope, registry=document)
        assert binding["payload"]["released_authority"] is False
        assert binding["payload"]["product_authority"] is False

    rejects(lambda: EFFECTIVE.load_registry(require_released=True),
            "released authority")
    sources = {
        "base": copy.deepcopy(EFFECTIVE._default_documents()[0]),
        "c7": copy.deepcopy(EFFECTIVE._default_documents()[1]),
        "compact": copy.deepcopy(EFFECTIVE._default_documents()[2]),
    }
    sources["compact"]["base_registry"]["semantic_sha256"] = "0" * 64
    rejects(
        lambda: EFFECTIVE.expected_document(source_documents=sources),
        "discontinuous compact predecessor")

    print(
        "atlas_validator_component_effective_v16_test: effective-v14 plus "
        "receipt-backed F/R C7 and compact 37-profile compiler scopes, exact "
        "predecessor chain, unique resolution, closed Runtime/support/claim "
        "implementation requirements, retained admission/release "
        "requirements, and no authority passed")


if __name__ == "__main__":
    main()
