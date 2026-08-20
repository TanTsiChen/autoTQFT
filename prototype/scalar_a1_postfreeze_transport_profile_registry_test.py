"""Cheap adversarial controls for typed post-freeze transport profiles."""

import copy

import canonical_identity as CI
import scalar_a1_postfreeze_transport_profile_registry as PROFILES
import scalar_a1_source_blind_postfreeze_bridge as BRIDGE
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1
import solver_verifier_proposal_adapters as PROPOSAL
import solver_verifier_transport_batch as TRANSPORT


def _reference(name, schema):
    return CONTRACT.artifact_reference(name, schema, b"{}")


def _summary():
    body = {
        "activation": "transport-verification-only",
        "authority": BRIDGE.TRANSPORT_VERIFICATION_AUTHORITY,
        "handoff": _reference("handoff", BRIDGE.HANDOFF_SCHEMA),
        "fusion_transport_batch": _reference(
            "fusion-batch", TRANSPORT.BATCH_SCHEMA),
        "fusion_receipts": [{
            "f_k": 1,
            "presentation": _reference(
                "fusion-presentation", PROPOSAL.FUSION_PRESENTATION_PROFILE),
            "receipt": _reference("fusion-receipt", CONTRACT.RECEIPT_SCHEMA),
        }],
        "braiding_transport_batches": [{
            "f_k": 1,
            "batch": _reference("braiding-batch", TRANSPORT.BATCH_SCHEMA),
        }],
        "braiding_receipts": [{
            "pair_ordinal": 1,
            "f_k": 1,
            "presentation": _reference(
                "braided-presentation",
                PROPOSAL.BRAIDED_PRESENTATION_PROFILE),
            "receipt": _reference(
                "braided-receipt", CONTRACT.RECEIPT_SCHEMA),
        }],
        "selected_pair_ordinal": 1,
        "selected_f_k": 1,
        "selected_r_k": 1,
        "all_declared_siblings_verified": True,
        "producer_invocation_claimed": False,
        "producer_normal_return_claimed": False,
        "raw_engine_candidate_accounting_claimed": False,
        "proposal_cr1_integration_claimed": False,
        "scientific_authority": False,
        "category_identity_authority": False,
        "equivalence_authority": False,
        "admission_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    return {
        "schema": BRIDGE.TRANSPORT_VERIFICATION_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "summary_id": (
            BRIDGE.TRANSPORT_VERIFICATION_PREFIX + BRIDGE._sha256(
                CI.canonical_bytes([
                    "autotqft-scalar-a1-postfreeze-transport-verification@v1",
                    body,
                ]))),
        "body": body,
    }


def _remint(document, change):
    changed = copy.deepcopy(document)
    change(changed["body"])
    changed["summary_id"] = (
        BRIDGE.TRANSPORT_VERIFICATION_PREFIX + BRIDGE._sha256(
            CI.canonical_bytes([
                "autotqft-scalar-a1-postfreeze-transport-verification@v1",
                changed["body"],
            ])))
    return CI.canonical_bytes(changed)


def _rejects(operation, label):
    try:
        operation()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError(label + " was not rejected")


def main():
    base, registry = PROFILES._compiled_registry_pair()
    assert base.document["registry_id"] == (
        CR1.FIXED_SCALAR_A1_PROFILE_REGISTRY_ID)
    assert registry.document["registry_id"] == (
        PROFILES.COMBINED_PROFILE_REGISTRY_ID)
    assert len(base._profiles) == PROFILES.BASE_PROFILE_COUNT == 30
    assert len(registry._profiles) == PROFILES.COMBINED_PROFILE_COUNT == 34
    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    combined_rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    assert all(combined_rows[schema] == row
               for schema, row in base_rows.items())
    assert set(combined_rows) - set(base_rows) == {
        BRIDGE.HANDOFF_SCHEMA,
        BRIDGE.TRANSPORT_VERIFICATION_SCHEMA,
        TRANSPORT.BATCH_SCHEMA,
        TRANSPORT.LINEAGE_SCHEMA,
    }

    summary = _summary()
    raw = CI.canonical_bytes(summary)
    assert BRIDGE.loads_transport_verification_summary(raw) == summary
    assert BRIDGE.transport_verification_summary_reference(summary) == (
        CONTRACT.artifact_reference(
            summary["summary_id"], BRIDGE.TRANSPORT_VERIFICATION_SCHEMA, raw))
    occurrences = PROFILES._summary_occurrences(summary)
    assert len(occurrences) == 7
    assert {row.role for row in occurrences} == {
        "postfreeze_handoff", "fusion_transport_batch",
        "verified_f_presentation", "verified_f_receipt",
        "braiding_transport_batch", "verified_fr_presentation",
        "verified_fr_receipt",
    }

    _rejects(
        lambda: BRIDGE.loads_transport_verification_summary(_remint(
            summary,
            lambda body: body.__setitem__(
                "producer_normal_return_claimed", True))),
        "producer normal-return authority")
    _rejects(
        lambda: BRIDGE.loads_transport_verification_summary(_remint(
            summary,
            lambda body: body.__setitem__(
                "all_declared_siblings_verified", False))),
        "an incomplete sibling summary")
    _rejects(
        lambda: BRIDGE.loads_transport_verification_summary(_remint(
            summary,
            lambda body: body["braiding_receipts"][0].__setitem__(
                "f_k", 2))),
        "an F/R sibling outside the declared F universe")
    _rejects(
        lambda: BRIDGE.loads_transport_verification_summary(_remint(
            summary,
            lambda body: body.__setitem__("selected_pair_ordinal", True))),
        "a boolean selected-pair ordinal")

    print(
        "scalar_a1_postfreeze_transport_profile_registry_test: the exact "
        "30-profile CR-1 base is unchanged, four typed transport profiles "
        "are added, complete sibling roles are explicit, and producer, "
        "incomplete-universe, crossed-parent, and boolean-ordinal mutations "
        "fail closed")


if __name__ == "__main__":
    main()
