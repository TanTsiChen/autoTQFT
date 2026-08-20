"""Typed exact-byte closure profiles for the scalar post-freeze transport.

This additive registry preserves the fixed 30-profile CR-1 registry exactly
and adds only the handoff, transport batch, source-lineage, and complete
sibling-receipt summary profiles.  It records transport provenance and exact
verification evidence; it does not reinterpret transported bytes as solver
proposals or grant scientific, equivalence, admission, release, or product
authority.
"""

from functools import lru_cache

import closed_artifact_closure as CLOSURE
import scalar_a1_source_blind_postfreeze_bridge as BRIDGE
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1
import solver_verifier_proposal_adapters as PROPOSAL
import solver_verifier_transport_batch as TRANSPORT


BASE_PROFILE_COUNT = 30
OVERLAY_PROFILE_COUNT = 4
COMBINED_PROFILE_COUNT = 34
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "e68f483b93ab5dc2e3f7de7652f378ef8224865cebf97de950c24d40e41d44ad")


class ScalarA1PostfreezeTransportProfileRegistryRejected(ValueError):
    """The fixed transport-evidence profile universe failed closed."""


def _occurrences(role, references):
    result = []
    for index, reference in enumerate(references):
        CONTRACT._validate_artifact_reference(reference)
        result.append(CLOSURE.DependencyOccurrence(
            role=role,
            occurrence=role + ":%08d" % index,
            reference=BRIDGE._copy_exact(reference)))
    return result


def _handoff_occurrences(document):
    body = document["body"]
    result = []
    result.extend(_occurrences(
        "postfreeze_source_artifact",
        [row["artifact"] for row in body["source_artifacts"]] + [
            body["source_release"], body["source_manifest"],
            body["category_result_source"], body["category_replay_source"],
            body["comparison_source"], body["n_input"]["source_artifact"],
        ]))
    result.extend(_occurrences(
        "transport_n_parent", [body["n_input"]["transport_artifact"]]))
    result.extend(_occurrences(
        "transported_f_presentation",
        [row["transport_artifact"]
         for row in body["fusion_presentations"]]))
    result.extend(_occurrences(
        "transported_fr_presentation",
        [row["transport_artifact"]
         for row in body["braided_presentations"]]))
    result.extend(_occurrences(
        "fusion_transport_batch_root",
        [body["fusion_transport_batch"]["batch"]]))
    result.extend(_occurrences(
        "fusion_transport_batch_inventory",
        body["fusion_transport_batch"]["artifact_index"]))
    result.extend(_occurrences(
        "a1_constructor_request", [body["a1_batch"]["request"]]))
    result.extend(_occurrences(
        "a1_constructor_bundle", [body["a1_batch"]["bundle"]]))
    result.extend(_occurrences(
        "a1_constructor_inventory", body["a1_batch"]["artifact_index"]))
    result.extend(_occurrences(
        "a1_constructor_proposal", [body["a1_proposal"]]))
    result.extend(_occurrences(
        "selected_category_presentation",
        [body["selected_intersection"]["category_presentation"]]))
    result.extend(_occurrences(
        "selected_a1_presentation",
        [body["selected_intersection"]["a1_presentation"]]))
    return tuple(result)


def _transport_batch_occurrences(document):
    body = document["body"]
    result = []
    result.extend(_occurrences(
        "transport_parent_presentation", [body["parent_presentation"]]))
    if body["parent_receipt"] is not None:
        result.extend(_occurrences(
            "transport_parent_receipt", [body["parent_receipt"]]))
    result.extend(_occurrences(
        "transported_presentation",
        [row["presentation"] for row in body["presentations"]]))
    result.extend(_occurrences(
        "transport_lineage",
        [reference for row in body["presentations"]
         for reference in row["lineages"]]))
    return tuple(result)


def _transport_lineage_occurrences(document):
    body = document["body"]
    result = []
    result.extend(_occurrences(
        "transport_source_artifact", [body["source_artifact"]]))
    result.extend(_occurrences(
        "transported_presentation", [body["transported_presentation"]]))
    result.extend(_occurrences(
        "transport_parent_presentation", [body["parent_presentation"]]))
    if body["parent_receipt"] is not None:
        result.extend(_occurrences(
            "transport_parent_receipt", [body["parent_receipt"]]))
    return tuple(result)


def _summary_occurrences(document):
    body = document["body"]
    result = []
    result.extend(_occurrences("postfreeze_handoff", [body["handoff"]]))
    result.extend(_occurrences(
        "fusion_transport_batch", [body["fusion_transport_batch"]]))
    result.extend(_occurrences(
        "verified_f_presentation",
        [row["presentation"] for row in body["fusion_receipts"]]))
    result.extend(_occurrences(
        "verified_f_receipt",
        [row["receipt"] for row in body["fusion_receipts"]]))
    result.extend(_occurrences(
        "braiding_transport_batch",
        [row["batch"] for row in body["braiding_transport_batches"]]))
    result.extend(_occurrences(
        "verified_fr_presentation",
        [row["presentation"] for row in body["braiding_receipts"]]))
    result.extend(_occurrences(
        "verified_fr_receipt",
        [row["receipt"] for row in body["braiding_receipts"]]))
    return tuple(result)


def _profile(schema, rules, validator, extractor, identity_profile):
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=identity_profile,
        dependency_extraction_profile=(
            "fixed-postfreeze-transport-occurrences@v1"),
        dependency_rules=rules,
        validator=validator,
        dependency_extractor=extractor)


def _overlay_artifact_profiles():
    source_schemas = ("json-document-source@v1",)
    fusion_inventory_schemas = tuple(sorted({
        "json-document-source@v1",
        "complete-exact-n-presentation@v1",
        PROPOSAL.FUSION_PRESENTATION_PROFILE,
        TRANSPORT.BATCH_SCHEMA,
        TRANSPORT.LINEAGE_SCHEMA,
    }))
    a1_inventory_schemas = tuple(sorted({
        CONTRACT.REQUEST_SCHEMA,
        CONTRACT.BUNDLE_SCHEMA,
        PROPOSAL.ORIGIN_SCHEMA,
        PROPOSAL.A1.PRIMARY_SCHEMA,
        PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
        "symmetry-construction-ruleset@v1-candidate",
        "symmetry-constructor-parameter@v1-candidate",
    }))
    return (
        _profile(
            BRIDGE.HANDOFF_SCHEMA, (
                ("postfreeze_source_artifact", source_schemas),
                ("transport_n_parent", (
                    "complete-exact-n-presentation@v1",)),
                ("transported_f_presentation", (
                    PROPOSAL.FUSION_PRESENTATION_PROFILE,)),
                ("transported_fr_presentation", (
                    PROPOSAL.BRAIDED_PRESENTATION_PROFILE,)),
                ("fusion_transport_batch_root", (TRANSPORT.BATCH_SCHEMA,)),
                ("fusion_transport_batch_inventory",
                 fusion_inventory_schemas),
                ("a1_constructor_request", (CONTRACT.REQUEST_SCHEMA,)),
                ("a1_constructor_bundle", (CONTRACT.BUNDLE_SCHEMA,)),
                ("a1_constructor_inventory", a1_inventory_schemas),
                ("a1_constructor_proposal", (
                    PROPOSAL.BRAIDED_PRESENTATION_PROFILE,)),
                ("selected_category_presentation", (
                    PROPOSAL.BRAIDED_PRESENTATION_PROFILE,)),
                ("selected_a1_presentation", (
                    PROPOSAL.BRAIDED_PRESENTATION_PROFILE,)),
            ), BRIDGE.loads_postfreeze_handoff, _handoff_occurrences,
            "scalar-a1-postfreeze-handoff-content-address@v1"),
        _profile(
            TRANSPORT.BATCH_SCHEMA, (
                ("transport_parent_presentation", (
                    "complete-exact-n-presentation@v1",
                    PROPOSAL.FUSION_PRESENTATION_PROFILE)),
                ("transport_parent_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
                ("transported_presentation", (
                    PROPOSAL.FUSION_PRESENTATION_PROFILE,
                    PROPOSAL.BRAIDED_PRESENTATION_PROFILE)),
                ("transport_lineage", (TRANSPORT.LINEAGE_SCHEMA,)),
            ), TRANSPORT.loads_transport_batch,
            _transport_batch_occurrences,
            "scalar-a1-postfreeze-transport-batch-content-address@v1"),
        _profile(
            TRANSPORT.LINEAGE_SCHEMA, (
                ("transport_source_artifact", source_schemas),
                ("transported_presentation", (
                    PROPOSAL.FUSION_PRESENTATION_PROFILE,
                    PROPOSAL.BRAIDED_PRESENTATION_PROFILE)),
                ("transport_parent_presentation", (
                    "complete-exact-n-presentation@v1",
                    PROPOSAL.FUSION_PRESENTATION_PROFILE)),
                ("transport_parent_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
            ), TRANSPORT.loads_transport_lineage,
            _transport_lineage_occurrences,
            "scalar-a1-postfreeze-transport-lineage-content-address@v1"),
        _profile(
            BRIDGE.TRANSPORT_VERIFICATION_SCHEMA, (
                ("postfreeze_handoff", (BRIDGE.HANDOFF_SCHEMA,)),
                ("fusion_transport_batch", (TRANSPORT.BATCH_SCHEMA,)),
                ("verified_f_presentation", (
                    PROPOSAL.FUSION_PRESENTATION_PROFILE,)),
                ("verified_f_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
                ("braiding_transport_batch", (TRANSPORT.BATCH_SCHEMA,)),
                ("verified_fr_presentation", (
                    PROPOSAL.BRAIDED_PRESENTATION_PROFILE,)),
                ("verified_fr_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
            ), BRIDGE.loads_transport_verification_summary,
            _summary_occurrences,
            "scalar-a1-postfreeze-complete-sibling-receipt-summary-content-"
            "address@v1"),
    )


@lru_cache(maxsize=1)
def _compiled_registry_pair():
    base = CR1.compile_scalar_a1_profile_registry_candidate()
    base_profiles = tuple(
        base._profiles[schema] for schema in sorted(base._profiles))
    overlay = _overlay_artifact_profiles()
    if len(overlay) != OVERLAY_PROFILE_COUNT:
        raise ScalarA1PostfreezeTransportProfileRegistryRejected(
            "post-freeze transport overlay profile count changed")
    registry = CLOSURE.compile_candidate_profile_registry(
        (*base_profiles, *overlay))
    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    combined_rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    if any(combined_rows.get(schema) != row
           for schema, row in base_rows.items()):
        raise ScalarA1PostfreezeTransportProfileRegistryRejected(
            "post-freeze transport registry changed the CR-1 base")
    expected = set(base_rows) | {
        BRIDGE.HANDOFF_SCHEMA,
        TRANSPORT.BATCH_SCHEMA,
        TRANSPORT.LINEAGE_SCHEMA,
        BRIDGE.TRANSPORT_VERIFICATION_SCHEMA,
    }
    if (
            base.document["registry_id"] !=
                CR1.FIXED_SCALAR_A1_PROFILE_REGISTRY_ID or
            len(base_rows) != BASE_PROFILE_COUNT or
            len(combined_rows) != COMBINED_PROFILE_COUNT or
            set(combined_rows) != expected):
        raise ScalarA1PostfreezeTransportProfileRegistryRejected(
            "post-freeze transport profile universe changed")
    return base, registry


def _compile_unchecked():
    return _compiled_registry_pair()[1]


def compile_postfreeze_transport_profile_registry_candidate():
    """Return the fixed no-authority 34-profile transport registry."""
    registry = _compile_unchecked()
    if registry.document["registry_id"] != COMBINED_PROFILE_REGISTRY_ID:
        raise ScalarA1PostfreezeTransportProfileRegistryRejected(
            "post-freeze transport profile registry differs from binding")
    return registry
