"""Five-root exact closure for one fresh source-blind normal-return campaign.

Four ordinary scalar proposal-origin CR-1 roots retain every joint F/R child
and both F parents; one ordinary A1 root retains the independently constructed
symmetry presentation.  The union uses the unchanged fixed 30-profile CR-1
registry.  It proves exact artifact and typed-occurrence retention for the
entire observed batch, not finite-domain C8 coverage, a global quotient,
cross-route equivalence, a category census, release, or product authority.
"""

from collections import Counter

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import scalar_a1_fresh_source_blind_proposal_campaign as CAMPAIGN
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1
import solver_verifier_cr1_runtime_adapter as BOUND


SCALAR_ROOT_COUNT = CAMPAIGN.JOINT_FR_COUNT
SYMMETRY_ROOT_COUNT = 1
ROOT_COUNT = SCALAR_ROOT_COUNT + SYMMETRY_ROOT_COUNT


class ScalarA1FreshSourceBlindCampaignClosureRejected(ValueError):
    """The complete fresh causal campaign closure failed closed."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _put(store, reference, raw):
    try:
        CONTRACT._validate_artifact_reference(reference)
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ScalarA1FreshSourceBlindCampaignClosureRejected(
            "fresh campaign artifact has an invalid reference") from exc
    if expected != reference:
        raise ScalarA1FreshSourceBlindCampaignClosureRejected(
            "fresh campaign artifact bytes changed")
    artifact_id = reference["artifact_id"]
    prior = store.get(artifact_id)
    if prior is not None and prior != (reference, raw):
        raise CI.IdentityCollisionError(
            "fresh campaign closure retained unequal exact bytes")
    store[artifact_id] = (_copy_exact(reference), raw)


def _resolved_document(resolved, reference, label):
    try:
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise ValueError("reference differs")
        raw = resolved.artifact_bytes(reference["artifact_id"])
        document = CLOSURE.parse_canonical_exact_json(raw)
    except (KeyError, TypeError, ValueError, RuntimeError) as exc:
        raise ScalarA1FreshSourceBlindCampaignClosureRejected(
            label + " failed exact replay") from exc
    return document


def _validate_one_root(resolved, assembly_reference):
    assembly = _resolved_document(
        resolved, assembly_reference, "fresh campaign receipt assembly")
    CR1._validate_receipt_assembly(assembly)
    state_reference = assembly["body"]["receipt_state"]
    state = _resolved_document(
        resolved, state_reference, "fresh campaign receipt state")
    CR1._validate_receipt_state(state)
    outer_reference = assembly["body"]["receipt_root"]
    if state["body"]["receipt_root"] != outer_reference:
        raise ScalarA1FreshSourceBlindCampaignClosureRejected(
            "fresh campaign state/assembly root binding changed")
    if outer_reference["artifact_schema"] == CR1.RUNTIME_BOUND_CHAIN_SCHEMA:
        symmetry = False
    elif outer_reference["artifact_schema"] == (
            CR1.RUNTIME_BOUND_SYMMETRY_SCHEMA):
        symmetry = True
    else:
        raise ScalarA1FreshSourceBlindCampaignClosureRejected(
            "fresh campaign root has an unsupported route")
    _outer, legacy_reference, _runtime = BOUND._validate_runtime_projection(
        resolved, outer_reference, symmetry=symmetry)
    BOUND._validate_state_assembly_projection(
        resolved, assembly_reference, state_reference, outer_reference,
        symmetry=symmetry)
    if symmetry:
        legacy, receipt = CR1._validate_resolved_symmetry(
            resolved, legacy_reference)
        return {
            "route": "a1_symmetry",
            "assembly": assembly,
            "state": state,
            "outer_reference": outer_reference,
            "legacy": legacy,
            "receipt": receipt,
        }
    legacy, fusion_receipt, braided_receipt = CR1._validate_resolved_chain(
        resolved, legacy_reference)
    return {
        "route": "scalar_category",
        "assembly": assembly,
        "state": state,
        "outer_reference": outer_reference,
        "legacy": legacy,
        "fusion_receipt": fusion_receipt,
        "braided_receipt": braided_receipt,
    }


def validate_fresh_campaign_closure(resolved):
    """Replay all five roots and exact finite sibling accounting."""
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise ScalarA1FreshSourceBlindCampaignClosureRejected(
            "fresh campaign input is not a resolved exact closure")
    if (
            resolved.manifest["body"]["profile_registry"]["artifact_id"] !=
                CR1.FIXED_SCALAR_A1_PROFILE_REGISTRY_ID or
            len(resolved.root_ids) != ROOT_COUNT):
        raise ScalarA1FreshSourceBlindCampaignClosureRejected(
            "fresh campaign changed its registry or finite root count")
    rows = [
        _validate_one_root(
            resolved, resolved.artifact_reference(root_id))
        for root_id in resolved.root_ids]
    scalar = [row for row in rows if row["route"] == "scalar_category"]
    symmetry = [row for row in rows if row["route"] == "a1_symmetry"]
    if len(scalar) != SCALAR_ROOT_COUNT or len(symmetry) != 1:
        raise ScalarA1FreshSourceBlindCampaignClosureRejected(
            "fresh campaign changed its four-scalar/one-A1 root partition")

    fusion_bundles = [
        row["legacy"]["body"]["fusion_bundle"] for row in scalar]
    braiding_bundles = [
        row["legacy"]["body"]["braiding_bundle"] for row in scalar]
    fusion_proposals = [
        row["legacy"]["body"]["fusion_proposal"]["artifact_id"]
        for row in scalar]
    braided_proposals = [
        row["legacy"]["body"]["braided_proposal"]["artifact_id"]
        for row in scalar]
    fusion_receipts = [
        row["fusion_receipt"]["receipt_id"] for row in scalar]
    braided_receipts = [
        row["braided_receipt"]["receipt_id"] for row in scalar]
    if (
            len({row["artifact_id"] for row in fusion_bundles}) != 1 or
            sorted(Counter(
                row["artifact_id"] for row in braiding_bundles).values()) !=
                [2, 2] or
            sorted(Counter(fusion_proposals).values()) != [2, 2] or
            sorted(Counter(fusion_receipts).values()) != [2, 2] or
            len(set(braided_proposals)) != CAMPAIGN.JOINT_FR_COUNT or
            len(set(braided_receipts)) != CAMPAIGN.JOINT_FR_COUNT):
        raise ScalarA1FreshSourceBlindCampaignClosureRejected(
            "fresh campaign omitted, repeated, or crossed one sibling route")

    fusion_bundle = _resolved_document(
        resolved, fusion_bundles[0], "fresh complete F bundle")
    if len(fusion_bundle["body"]["proposals"]) != CAMPAIGN.FUSION_COUNT:
        raise ScalarA1FreshSourceBlindCampaignClosureRejected(
            "fresh campaign fusion bundle changed its complete proposal set")
    for reference in {
            row["artifact_id"]: row for row in braiding_bundles}.values():
        bundle = _resolved_document(
            resolved, reference, "fresh complete R bundle")
        if len(bundle["body"]["proposals"]) != (
                CAMPAIGN.BRAIDING_COUNT_PER_F):
            raise ScalarA1FreshSourceBlindCampaignClosureRejected(
                "fresh campaign braiding bundle changed its complete children")
    return resolved


class ScalarA1FreshSourceBlindCampaignClosure:
    """Process-local capability over the complete five-root exact closure."""

    __slots__ = ("_resolved",)

    def __init__(self, resolved):
        self._resolved = resolved

    def __reduce__(self):
        raise TypeError("fresh campaign closures are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("fresh campaign closures are process-local")

    @property
    def manifest(self):
        return self._resolved.manifest

    @property
    def root_ids(self):
        return self._resolved.root_ids

    @property
    def scientific_authority(self):
        return False

    @property
    def equivalence_authority(self):
        return False

    @property
    def category_algebra_evaluations_during_closure(self):
        return 0

    def fresh_resolve(self):
        registry = CR1.compile_scalar_a1_profile_registry_candidate()
        assignments = tuple(
            (self._resolved.artifact_reference(artifact_id),
             self._resolved.artifact_bytes(artifact_id))
            for artifact_id in self._resolved.artifact_ids)
        resolved = CLOSURE.resolve_closure(
            CI.canonical_bytes(self.manifest), assignments, registry)
        return validate_fresh_campaign_closure(resolved)


def close_fresh_source_blind_campaign(campaign):
    """Retain every fresh F/R receipt as four scalar roots plus one A1 root."""
    try:
        if (
                len(campaign["fusion_executions"]) != CAMPAIGN.FUSION_COUNT or
                len(campaign["braiding_executions"]) !=
                    CAMPAIGN.JOINT_FR_COUNT or
                campaign["category_results_frozen_before_a1_constructor"] is
                    not True or
                campaign["all_f_sibling_receipts_proved"] is not True or
                campaign["all_joint_fr_sibling_receipts_proved"] is not True or
                campaign["historical_transport_reinterpreted_as_producer"] is
                    not False or
                any(campaign[field] is not False for field in (
                    "scientific_authority", "category_identity_authority",
                    "equivalence_authority", "admission_authority",
                    "released_authority", "writer_authority",
                    "product_authority"))):
            raise ValueError("campaign boundary changed")
    except (KeyError, TypeError, ValueError) as exc:
        raise ScalarA1FreshSourceBlindCampaignClosureRejected(
            "fresh campaign result changed its reviewed boundary") from exc

    scalar_closures = {}
    for r_id in sorted(campaign["braiding_executions"]):
        f_id = campaign["braiding_parent"][r_id]
        if r_id == campaign["selected_r_id"]:
            closure = campaign["scalar_closure"]
        else:
            closure = BOUND.close_scalar_category_receipt_chain(
                campaign["fusion_batch"], campaign["fusion_executions"][f_id],
                campaign["braiding_batches"][f_id],
                campaign["braiding_executions"][r_id])
        scalar_closures[r_id] = closure
    closures = [
        scalar_closures[r_id] for r_id in sorted(scalar_closures)]
    closures.append(campaign["a1_closure"])

    registry = CR1.compile_scalar_a1_profile_registry_candidate()
    assignments = {}
    roots = []
    for closure in closures:
        resolved = closure.fresh_resolve()
        if resolved.manifest["body"]["profile_registry"] != registry.reference:
            raise ScalarA1FreshSourceBlindCampaignClosureRejected(
                "fresh sibling closure changed the fixed CR-1 registry")
        for root_id in resolved.root_ids:
            roots.append(resolved.artifact_reference(root_id))
        for artifact_id in resolved.artifact_ids:
            if artifact_id == registry.reference["artifact_id"]:
                continue
            _put(
                assignments, resolved.artifact_reference(artifact_id),
                resolved.artifact_bytes(artifact_id))
    resolved, _canonical_assignments = CLOSURE.build_and_resolve_closure(
        roots,
        tuple(assignments[artifact_id]
              for artifact_id in sorted(assignments)),
        registry)
    validate_fresh_campaign_closure(resolved)
    return ScalarA1FreshSourceBlindCampaignClosure(resolved)
