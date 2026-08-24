"""Fixed scalar/A1 adapter into the common category-v2 candidate layer.

The adapter consumes an already resolved 70-profile independent-C7 closure.
It performs exact-byte joins only: no solver, pentagon, hexagon, C7 evaluator,
global quotient, or census entrypoint is called.  Scalar category-coordinate
and A1 symmetry-coordinate routes use the same output profiles and therefore
join the same SP2 category identity when their exact classes agree.

All output remains release-candidate evidence.  Fresh released assurance,
immutable rule/component/runtime release, current-view admission, and the
writer remain separate later gates.
"""

import atlas_record_engine as RECORD_ENGINE
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_category_v2_candidate as CATEGORY_V2
import solver_verifier_cr1_category_membership as MEMBERSHIP
import solver_verifier_cr1_independent_c7 as INDEPENDENT_C7


SCALAR_ROUTE = "scalar_category"
A1_ROUTE = "a1_symmetry"
SUPPORTED_ROUTES = frozenset({SCALAR_ROUTE, A1_ROUTE})

_CATEGORICAL_PROFILES = {
    "F": "fusion_category",
    "R": "braided_fusion_category",
}


class ScalarA1CategoryV2AdapterRejected(ValueError):
    """The fixed scalar/A1-to-category-v2 join failed closed."""


def _same_identity(left, right, label):
    if left.get("id") != right.get("id"):
        raise ScalarA1CategoryV2AdapterRejected(
            label + " identities differ")
    try:
        return RECORD_ENGINE.same_identity(
            left, right, label, streaming=True)
    except CI.IdentityCollisionError:
        raise
    except ValueError as exc:
        raise ScalarA1CategoryV2AdapterRejected(
            label + " identities differ") from exc


def _require_registry(
        resolved, *,
        expected_registry_id=INDEPENDENT_C7.COMBINED_PROFILE_REGISTRY_ID):
    """Require one explicit historical or current independent-C7 root.

    The default preserves the historical category-v2 lane.  Current callers
    must name the current registry explicitly; accepting either identity
    implicitly would permit mixed-provenance adapter chains.
    """
    counts = {
        INDEPENDENT_C7.COMBINED_PROFILE_REGISTRY_ID: 70,
        INDEPENDENT_C7.CURRENT_COMBINED_PROFILE_REGISTRY_ID: 73,
    }
    if expected_registry_id not in counts:
        raise ScalarA1CategoryV2AdapterRejected(
            "scalar/A1 category-v2 adapter received an unsupported profile "
            "registry mode")
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise ScalarA1CategoryV2AdapterRejected(
            "scalar/A1 category-v2 adapter requires a resolved closure")
    reference = resolved.manifest["body"]["profile_registry"]
    if (
            reference["artifact_schema"] != CLOSURE.PROFILE_REGISTRY_SCHEMA or
            reference["artifact_id"] != expected_registry_id or
            resolved.artifact_reference(reference["artifact_id"]) != reference):
        raise ScalarA1CategoryV2AdapterRejected(
            "scalar/A1 category-v2 adapter requires the fixed %d-profile " %
            counts[expected_registry_id] +
            "independent-C7 registry")


def _require_exact_document(
        document, reference, resolved, loader, id_field, label):
    raw = CI.canonical_bytes(document)
    try:
        if (
                resolved.artifact_reference(reference["artifact_id"]) !=
                    reference or
                resolved.artifact_bytes(reference["artifact_id"]) != raw):
            raise ScalarA1CategoryV2AdapterRejected(
                label + " differs from the exact resolved bytes")
    except (ValueError, RuntimeError) as exc:
        if isinstance(exc, ScalarA1CategoryV2AdapterRejected):
            raise
        raise ScalarA1CategoryV2AdapterRejected(
            label + " is outside the exact resolved closure") from exc
    loaded = loader(raw)
    if loaded != document or loaded[id_field] != reference["artifact_id"]:
        raise ScalarA1CategoryV2AdapterRejected(
            label + " address or canonical bytes changed")
    return loaded


def _load_reference(resolved, reference, loader, id_field, label):
    try:
        raw = resolved.artifact_bytes(reference["artifact_id"])
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise ScalarA1CategoryV2AdapterRejected(
                label + " compact reference changed")
    except (ValueError, RuntimeError) as exc:
        if isinstance(exc, ScalarA1CategoryV2AdapterRejected):
            raise
        raise ScalarA1CategoryV2AdapterRejected(
            label + " is outside the exact resolved closure") from exc
    document = loader(raw)
    if document[id_field] != reference["artifact_id"]:
        raise ScalarA1CategoryV2AdapterRejected(
            label + " address differs from its exact bytes")
    return document


def adapt_membership_chain(
        membership_manifest, independent_c7_manifest, resolved, *,
        expected_registry_id=INDEPENDENT_C7.COMBINED_PROFILE_REGISTRY_ID):
    """Adapt exact F or F/R evidence to common category-v2 memberships."""
    _require_registry(
        resolved, expected_registry_id=expected_registry_id)
    MEMBERSHIP.validate_manifest(membership_manifest)
    INDEPENDENT_C7.validate_manifest(independent_c7_manifest)
    membership_ref = MEMBERSHIP.manifest_reference(membership_manifest)
    independent_ref = INDEPENDENT_C7.manifest_reference(
        independent_c7_manifest)
    _require_exact_document(
        membership_manifest, membership_ref, resolved,
        MEMBERSHIP.loads_manifest, "manifest_id", "membership manifest")
    _require_exact_document(
        independent_c7_manifest, independent_ref, resolved,
        INDEPENDENT_C7.loads_manifest, "manifest_id",
        "independent-C7 manifest")
    if independent_ref["artifact_id"] not in resolved.root_ids:
        raise ScalarA1CategoryV2AdapterRejected(
            "independent-C7 manifest is not a resolved closure root")

    membership_body = membership_manifest["body"]
    independent_body = independent_c7_manifest["body"]
    if independent_body["category_membership_manifest"] != membership_ref:
        raise ScalarA1CategoryV2AdapterRejected(
            "independent C7 names another membership manifest")
    membership_rows = membership_body["memberships"]
    replay_rows = independent_body["replays"]
    if (
            len(membership_rows) != len(replay_rows) or
            [row["level"] for row in membership_rows] !=
                [row["level"] for row in replay_rows]):
        raise ScalarA1CategoryV2AdapterRejected(
            "membership and independent-C7 level accounting differ")
    route = independent_body["route"]
    if route not in SUPPORTED_ROUTES or membership_body["route"] != route:
        raise ScalarA1CategoryV2AdapterRejected(
            "category-v2 adapter received an unsupported or crossed route")

    output = {}
    prior = None
    for membership_row, replay_row in zip(membership_rows, replay_rows):
        level = membership_row["level"]
        receipt = _load_reference(
            resolved, membership_row["receipt"], MEMBERSHIP.loads_receipt,
            "receipt_id", level + " membership receipt")
        replay = _load_reference(
            resolved, replay_row["replay"], INDEPENDENT_C7.loads_replay,
            "replay_id", level + " independent-C7 replay")
        receipt_body = receipt["body"]
        replay_body = replay["body"]
        if (
                receipt_body["route"] != route or
                replay_body["route"] != route or
                receipt_body["level"] != level or
                replay_body["level"] != level or
                replay_body["candidate_membership_receipt"] !=
                    membership_row["receipt"] or
                replay_body["equivalence_ruleset"] !=
                    receipt_body["equivalence_ruleset"] or
                replay_body["independent_c7_assurance_established"] is not
                    True or
                replay_body["complete_sp2_envelope_compared"] is not True):
            raise ScalarA1CategoryV2AdapterRejected(
                level + " membership/independent-C7 exact join changed")
        _same_identity(
            membership_row["category_identity"],
            replay_row["category_identity"],
            level + " manifest category identity")
        _same_identity(
            receipt_body["category_identity"],
            replay_body["independent_category_identity"],
            level + " receipt/replay category identity")
        _same_identity(
            replay_body["primary_category_identity"],
            replay_body["independent_category_identity"],
            level + " independent SP2 agreement")

        presentation = replay_body["logical_presentation"]
        evidence = CATEGORY_V2.build_candidate_evidence_manifest(
            resolved,
            presentation=presentation,
            candidate_membership=membership_row["receipt"],
            independent_identity_replay=replay_row["replay"])
        adapted = CATEGORY_V2._assemble_membership_candidate(
            category_level=level,
            categorical_profile=_CATEGORICAL_PROFILES[level],
            mathematical_ruleset=replay_body["equivalence_ruleset"],
            presentation=presentation,
            category_identity=replay_body["independent_category_identity"],
            evidence_manifest=evidence,
            candidate_membership_evidence=membership_row["receipt"],
            independent_identity_replay=replay_row["replay"],
            fusion_parent=prior)
        output[level] = {
            "evidence_manifest": evidence,
            "membership": adapted,
        }
        prior = adapted

    return {
        "route": route,
        "levels": tuple(row["level"] for row in membership_rows),
        "memberships": output,
        "root_membership": prior,
        "released_authority": False,
        "current_view_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
