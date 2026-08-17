"""Direct-Runtime scalar/A1 adapter for the ADR-0043 release unit.

This additive successor preserves the exact ADR-0042 route transformation but
obtains its three route-manifest roots from the direct scalar/A1 Runtime.  It
does not import or initialize Runtime-v10 through Runtime-v12, the matrix
adapter, an ambient registry, caller callbacks, or automatic fallback.

The input is one already resolved current 73-profile independent-C7 closure.
Every output remains candidate-only and non-authoritative.  This module alone
does not close execution influence, source bytes, typed occurrences, package
trust, fresh release replay, or immutable activation.
"""

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_r_primary_artifact as R_ARTIFACT
import scalar_a1_release_runtime_contract as RELEASE_RUNTIME
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import exact_runtime_attestation_v3 as RUNTIME_ATTESTATION
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_category_v2_scalar_a1_adapter as CANDIDATE_ADAPTER
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_candidate_admission as ADMISSION
import solver_verifier_cr1_category_membership as MEMBERSHIP
import solver_verifier_cr1_independent_c7 as INDEPENDENT_C7


_DIRECT_RUNTIME_ROOT_ROLES = frozenset({
    "callback_binding_root",
    "component_registry_root",
    "component_root",
    "effective_component_root",
    "identity_registry_root",
    "profile_registry_root",
    "repository_byte_envelope_root",
    "runtime_contract_root",
    "runtime_contract_semantic_root",
    "semantic_seed_manifest_root",
})
_ROUTE_ROOT_ROLES = (
    "component_registry_root",
    "identity_registry_root",
    "runtime_contract_root",
)


class ScalarA1ReleaseAdapterRejected(ValueError):
    """The direct scalar/A1 release-basis exact join failed closed."""


def _root_assignments(runtime_capability):
    """Project the three route roots from the fixed direct Runtime only."""
    try:
        roots = RELEASE_RUNTIME.root_role_assignments(runtime_capability)
        if set(roots) != _DIRECT_RUNTIME_ROOT_ROLES:
            raise ScalarA1ReleaseAdapterRejected(
                "direct scalar/A1 Runtime root-role surface changed")
        return {role: roots[role] for role in _ROUTE_ROOT_ROLES}
    except CI.IdentityCollisionError:
        raise
    except ScalarA1ReleaseAdapterRejected:
        raise
    except (KeyError, TypeError, ValueError, RuntimeError) as exc:
        raise ScalarA1ReleaseAdapterRejected(
            "release adapter lacks its exact direct source-bound Runtime "
            "roots") from exc


def _load_reference(resolved, reference, loader, id_field, label):
    try:
        raw = resolved.artifact_bytes(reference["artifact_id"])
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise ScalarA1ReleaseAdapterRejected(
                label + " compact reference changed")
    except CI.IdentityCollisionError:
        raise
    except (ValueError, RuntimeError) as exc:
        if isinstance(exc, ScalarA1ReleaseAdapterRejected):
            raise
        raise ScalarA1ReleaseAdapterRejected(
            label + " is outside the exact resolved closure") from exc
    document = loader(raw)
    if document[id_field] != reference["artifact_id"]:
        raise ScalarA1ReleaseAdapterRejected(
            label + " address differs from its exact bytes")
    return document


def _load_logical(resolved, reference, level):
    try:
        raw = resolved.artifact_bytes(reference["artifact_id"])
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise ScalarA1ReleaseAdapterRejected(
                level + " logical compact reference changed")
        identity = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError, RuntimeError) as exc:
        if isinstance(exc, (
                CI.IdentityCollisionError,
                ScalarA1ReleaseAdapterRejected)):
            raise
        raise ScalarA1ReleaseAdapterRejected(
            level + " logical presentation is outside the exact closure") \
            from exc
    if CI.canonical_bytes(identity) != raw or identity.get("id") != (
            reference["artifact_id"]):
        raise ScalarA1ReleaseAdapterRejected(
            level + " logical presentation bytes or identity changed")
    try:
        if level == "N":
            RELEASE.N_ARTIFACT.validate_logical_presentation_identity(identity)
        elif level == "F":
            F_ARTIFACT.validate_logical_presentation_identity(identity)
        else:
            R_ARTIFACT.validate_logical_presentation_identity(identity)
    except (TypeError, ValueError) as exc:
        raise ScalarA1ReleaseAdapterRejected(
            level + " logical presentation failed exact validation") from exc
    return identity


def _logical_reference(identity, schema):
    raw = CI.canonical_bytes(identity)
    return CONTRACT.artifact_reference(identity["id"], schema, raw)


def _additional_assignments(
        resolved, spec_raw, runtime_attestation, root_assignments):
    manifest_raw = CI.canonical_bytes(resolved.manifest)
    rows = [
        (CLOSURE.manifest_reference(resolved.manifest), manifest_raw),
        (RELEASE.production_spec_reference(spec_raw), spec_raw),
    ]
    rows.extend(root_assignments[role] for role in sorted(root_assignments))
    RUNTIME_ATTESTATION.validate_recorded(runtime_attestation)
    attestation_raw = CI.canonical_bytes(runtime_attestation)
    attestation_ref = CONTRACT.artifact_reference(
        runtime_attestation["attestation_id"],
        RUNTIME_ATTESTATION.SCHEMA, attestation_raw)
    rows.append((attestation_ref, attestation_raw))
    by_id = {}
    for reference, raw in rows:
        prior = by_id.get(reference["artifact_id"])
        if prior is not None and prior != (reference, raw):
            raise CI.IdentityCollisionError(
                "release additional artifact address has unequal bytes")
        by_id[reference["artifact_id"]] = (reference, raw)
    return tuple(by_id[key] for key in sorted(by_id)), attestation_ref


def _role_artifacts(
        resolved, level, logical, replay, membership_receipt,
        admission_receipt, admission_assurance, additional_assignments,
        attestation_reference, spec_reference, root_assignments):
    f_logical = (
        logical if level == "F" else
        logical["payload"]["f_logical_presentation"])
    n_logical = f_logical["payload"]["n_logical_presentation"]
    f_reference = _logical_reference(f_logical, F_ARTIFACT.LOGICAL_SCHEMA)
    n_reference = _logical_reference(
        n_logical, RELEASE.N_ARTIFACT.LOGICAL_SCHEMA)
    if (
            resolved.artifact_reference(f_reference["artifact_id"]) !=
                f_reference or
            resolved.artifact_reference(n_reference["artifact_id"]) !=
                n_reference):
        raise ScalarA1ReleaseAdapterRejected(
            "release route logical F/N parents changed in the source closure")
    roles = {
        "candidate_admission_receipt":
            ADMISSION.receipt_reference(admission_receipt),
        "candidate_closure_manifest": CLOSURE.manifest_reference(
            resolved.manifest),
        "candidate_membership_receipt":
            MEMBERSHIP.receipt_reference(membership_receipt),
        "component_registry_root":
            root_assignments["component_registry_root"][0],
        "identity_registry_root":
            root_assignments["identity_registry_root"][0],
        "independent_c6_assurance": replay["body"]["c6_assurance"],
        "independent_c7_replay":
            INDEPENDENT_C7.replay_reference(replay),
        "logical_f_presentation": f_reference,
        "logical_n_presentation": n_reference,
        "native_equivalence_context":
            admission_assurance["body"]["native_equivalence_context"],
        "native_n_support": admission_assurance["body"]["native_n_support"],
        "portable_environment_attestation": attestation_reference,
        "primary_local_validity": admission_receipt["body"][
            "target_validation"],
        "production_spec_v3": spec_reference,
        "runtime_contract_root":
            root_assignments["runtime_contract_root"][0],
    }
    if level == "R":
        roles["logical_r_presentation"] = _logical_reference(
            logical, R_ARTIFACT.LOGICAL_SCHEMA)
    assigned = {
        reference["artifact_id"]: reference
        for reference, _raw in additional_assignments}
    for role in (
            "component_registry_root", "identity_registry_root",
            "portable_environment_attestation", "production_spec_v3",
            "runtime_contract_root", "candidate_closure_manifest"):
        reference = roles[role]
        if assigned.get(reference["artifact_id"]) != reference:
            raise ScalarA1ReleaseAdapterRejected(
                "release route additional role changed: " + role)
    return roles


def adapt_membership_chain(
        membership_manifest, independent_c7_manifest, resolved, *,
        runtime_capability):
    """Adapt one exact scalar or A1 F[/R] chain without category algebra."""
    root_assignments = _root_assignments(runtime_capability)
    CANDIDATE_ADAPTER._require_registry(
        resolved,
        expected_registry_id=
            INDEPENDENT_C7.CURRENT_COMBINED_PROFILE_REGISTRY_ID)
    MEMBERSHIP.validate_manifest(membership_manifest)
    INDEPENDENT_C7.validate_manifest(independent_c7_manifest)
    membership_ref = MEMBERSHIP.manifest_reference(membership_manifest)
    independent_ref = INDEPENDENT_C7.manifest_reference(
        independent_c7_manifest)
    CANDIDATE_ADAPTER._require_exact_document(
        membership_manifest, membership_ref, resolved,
        MEMBERSHIP.loads_manifest, "manifest_id", "membership manifest")
    CANDIDATE_ADAPTER._require_exact_document(
        independent_c7_manifest, independent_ref, resolved,
        INDEPENDENT_C7.loads_manifest, "manifest_id",
        "independent-C7 manifest")
    if independent_ref["artifact_id"] not in resolved.root_ids:
        raise ScalarA1ReleaseAdapterRejected(
            "independent-C7 manifest is not a source closure root")

    membership_body = membership_manifest["body"]
    independent_body = independent_c7_manifest["body"]
    if independent_body["category_membership_manifest"] != membership_ref:
        raise ScalarA1ReleaseAdapterRejected(
            "independent C7 names another membership manifest")
    membership_rows = membership_body["memberships"]
    replay_rows = independent_body["replays"]
    if (
            len(membership_rows) != len(replay_rows) or
            [row["level"] for row in membership_rows] !=
                [row["level"] for row in replay_rows]):
        raise ScalarA1ReleaseAdapterRejected(
            "membership and independent-C7 level accounting differ")
    route = independent_body["route"]
    if (
            route not in RELEASE.SUPPORTED_ROUTES or
            membership_body["route"] != route):
        raise ScalarA1ReleaseAdapterRejected(
            "release adapter received an unsupported or crossed route")

    outputs = {}
    prior_math = None
    prior_assurance = None
    prior_membership = None
    for membership_row, replay_row in zip(membership_rows, replay_rows):
        level = membership_row["level"]
        membership_receipt = _load_reference(
            resolved, membership_row["receipt"], MEMBERSHIP.loads_receipt,
            "receipt_id", level + " membership receipt")
        replay = _load_reference(
            resolved, replay_row["replay"], INDEPENDENT_C7.loads_replay,
            "replay_id", level + " independent-C7 replay")
        replay_body = replay["body"]
        receipt_body = membership_receipt["body"]
        if (
                replay_body["route"] != route or
                receipt_body["route"] != route or
                replay_body["level"] != level or
                receipt_body["level"] != level or
                replay_body["candidate_membership_receipt"] !=
                    membership_row["receipt"] or
                replay_body["equivalence_ruleset"] !=
                    receipt_body["equivalence_ruleset"] or
                replay_body["independent_c7_assurance_established"] is not
                    True or
                replay_body["complete_sp2_envelope_compared"] is not True):
            raise ScalarA1ReleaseAdapterRejected(
                level + " candidate membership/C7 exact join changed")
        CANDIDATE_ADAPTER._same_identity(
            membership_row["category_identity"],
            replay_row["category_identity"],
            level + " manifest category identity")
        CANDIDATE_ADAPTER._same_identity(
            receipt_body["category_identity"],
            replay_body["independent_category_identity"],
            level + " receipt/replay category identity")
        CANDIDATE_ADAPTER._same_identity(
            replay_body["primary_category_identity"],
            replay_body["independent_category_identity"],
            level + " independent SP2 agreement")

        admission_receipt = _load_reference(
            resolved, receipt_body["candidate_admission_receipt"],
            ADMISSION.loads_receipt, "receipt_id",
            level + " candidate admission receipt")
        admission_assurance = _load_reference(
            resolved, admission_receipt["body"]["admission_assurance"],
            ADMISSION.loads_assurance, "assurance_id",
            level + " candidate admission assurance")
        logical = _load_logical(
            resolved, replay_body["logical_presentation"], level)
        spec_raw = RELEASE.canonical_spec_v3_from_logical(
            logical, level=level)
        spec_reference = RELEASE.production_spec_reference(spec_raw)
        runtime_attestation = replay_body["independent_math"]["body"][
            "exact_runtime_attestation"]
        additions, attestation_reference = _additional_assignments(
            resolved, spec_raw, runtime_attestation, root_assignments)
        roles = _role_artifacts(
            resolved, level, logical, replay, membership_receipt,
            admission_receipt, admission_assurance, additions,
            attestation_reference, spec_reference, root_assignments)
        route_manifest = RELEASE.build_route_manifest(
            resolved, route=route, category_level=level,
            role_artifacts=roles, additional_assignments=additions)
        mathematical_identity = RELEASE.remint_mathematical_identity(
            replay_body["independent_category_identity"], logical, spec_raw,
            fusion_parent=prior_math)
        membership = RELEASE.build_membership_candidate(
            mathematical_identity,
            _logical_reference(
                logical,
                F_ARTIFACT.LOGICAL_SCHEMA if level == "F" else
                R_ARTIFACT.LOGICAL_SCHEMA),
            fusion_parent=prior_membership)
        assurance = RELEASE.build_assurance_candidate(
            route_manifest, mathematical_identity, membership,
            resolved=resolved,
            additional_assignments=additions,
            logical_presentation=logical, spec_v3_raw=spec_raw,
            source_sp2_identity=replay_body["independent_category_identity"],
            fusion_parent=prior_assurance)
        outputs[level] = {
            "production_spec_v3": spec_raw,
            "production_spec_reference": spec_reference,
            "route_manifest": route_manifest,
            "mathematical_category_identity": mathematical_identity,
            "assurance": assurance,
            "membership": membership,
            "additional_assignments": additions,
        }
        prior_math = mathematical_identity
        prior_assurance = assurance
        prior_membership = membership

    return {
        "route": route,
        "levels": tuple(row["level"] for row in membership_rows),
        "memberships": outputs,
        "root_membership": prior_membership,
        "root_assurance": prior_assurance,
        "released_authority": False,
        "current_view_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def artifact_assignments(adapted):
    """Return deduplicated non-base assignments emitted by this adapter."""
    if (
            not isinstance(adapted, dict) or
            adapted.get("released_authority") is not False or
            adapted.get("levels") not in {("F",), ("F", "R")}):
        raise ScalarA1ReleaseAdapterRejected(
            "release adapter output has the wrong boundary")
    rows = []
    for level in adapted["levels"]:
        value = adapted["memberships"][level]
        rows.extend(value["additional_assignments"])
        for document, reference in (
                (value["route_manifest"],
                 RELEASE.route_manifest_reference(value["route_manifest"])),
                (value["assurance"],
                 RELEASE.assurance_reference(value["assurance"])),
                (value["membership"],
                 RELEASE.membership_reference(value["membership"]))):
            rows.append((reference, CI.canonical_bytes(document)))
    by_id = {}
    for reference, raw in rows:
        prior = by_id.get(reference["artifact_id"])
        if prior is not None and prior != (reference, raw):
            raise CI.IdentityCollisionError(
                "release adapter artifact address has unequal exact bytes")
        by_id[reference["artifact_id"]] = (reference, raw)
    return tuple(by_id[key] for key in sorted(by_id))
