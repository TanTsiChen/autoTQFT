"""Exact four-member A1 construction-edge evidence join.

The proposal-edge adapter and the causal A1 verifier intentionally stop at
different boundaries.  The former owns one Atlas edge key/result but retains
only structural replay.  The latter independently reconstructs the A1
formula, generally verifies the complete presentation, joins independent C6
and C7 evidence, and exposes four typed lane-neutral category roots.

This module connects those existing owners without rerunning category algebra.
For every A1 level 1--4 it requires the same finite-manifest member, the same
construction-replay identity, byte-identical complete presentation data, and
the same exact F/R SP2 output.  Its result is a process-local evidence
capability only.  It does not admit an edge, assemble a catalog, establish P2
adequacy, or grant release, writer, product, or scientific authority.
"""

from __future__ import annotations

import hashlib
import re

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import db_schema as DBS
import kb_identity_v2 as K2
import solver_verifier_causal_symmetry_a1_construction_membership as \
    CONSTRUCTION
import solver_verifier_causal_symmetry_a1_c6_assurance as C6
import solver_verifier_causal_symmetry_a1_independent_c7 as C7
import solver_verifier_causal_symmetry_a1_transitive_closure as TRANSITIVE
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_a1_construction_binding as BINDING
import solver_verifier_cr1_a1_construction_edge_claim as EDGE
import solver_verifier_lane_neutral_verified_category as COMMON


SCHEMA = "scientific-cr1-a1-construction-edge-replay-join@v1-candidate"
AUTHORITY = (
    "four_exact_a1_construction_edges_bound_to_independent_formula_c6_c7_"
    "evidence_no_admission_no_product")
RESULT_PREFIX = "cr1-a1-construction-edge-replay-join-sha256-"
RESULT_TAG = "autotqft-cr1-a1-construction-edge-replay-join@v1"

_LEVELS = (1, 2, 3, 4)
_SOURCE_KEY = re.compile(r"^causal-a1/level-([0-9]{4})$")

_TRUE_FIELDS = (
    "complete_four_edge_scope_bound",
    "one_distinct_edge_per_a1_level",
    "finite_manifest_member_identity_join_replayed",
    "construction_replay_identity_join_replayed",
    "complete_exact_n_f_r_presentation_bytes_equal",
    "source_f_and_r_sp2_outputs_equal",
    "independent_formula_general_verifier_replay_bound",
    "independent_c6_local_validity_bound",
    "independent_c7_identity_bound",
    "typed_transitive_closure_reopened",
    "independent_construction_replay_completed",
    "category_algebra_not_recomputed_by_join",
)

_FALSE_FIELDS = (
    "proposal_edge_replaced",
    "standalone_durable_authority",
    "scientific_edge_admission_established",
    "selected_edge_catalog_scope_established",
    "edge_conflict_resolution_established",
    "product_edge_adequacy_established",
    "category_identity_authority",
    "equivalence_authority",
    "admission_authority",
    "release_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "genesis_authority",
    "scientific_authority",
)

_MEMBER_FIELDS = {
    "level",
    "edge_claim_package",
    "proposal_edge_claim",
    "construction_presentation",
    "binding_source_presentation",
    "binding_construction_replay",
    "source_construction_membership",
    "independent_formula_replay",
    "local_validity_assurance",
    "identity_assurance",
    "verified_category_member",
    "fusion_source_sp2_identity",
    "braided_source_sp2_identity",
    "route_neutral_braided_category_identity",
}

_RESULT_FIELDS = {
    "activation",
    "authority",
    "edge_profile",
    "source_transitive_closure",
    "members",
    "levels",
    "member_count",
    *_TRUE_FIELDS,
    *_FALSE_FIELDS,
}


class A1ConstructionEdgeReplayJoinRejected(ValueError):
    """The four proposal edges did not match the exact A1 evidence graph."""


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise A1ConstructionEdgeReplayJoinRejected(
            "construction-edge join value is not exact JSON") from exc


def _sha256(value):
    raw = value if isinstance(value, bytes) else CI.canonical_bytes(value)
    return hashlib.sha256(raw).hexdigest()


def _content_id(body):
    return RESULT_PREFIX + _sha256([RESULT_TAG, body])


def _validate_reference(reference, schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionEdgeReplayJoinRejected(
            label + " is not an exact artifact reference") from exc
    if schema is not None and reference["artifact_schema"] != schema:
        raise A1ConstructionEdgeReplayJoinRejected(label + " changed schema")
    return reference


def _reference_matches_raw(reference, raw, label):
    _validate_reference(reference, None, label)
    if not isinstance(raw, bytes):
        raise A1ConstructionEdgeReplayJoinRejected(
            label + " is not exact bytes")
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise A1ConstructionEdgeReplayJoinRejected(
            label + " differs from its exact bytes")
    return raw


def _load_json(loader, reference, schema, label):
    _validate_reference(reference, schema, label)
    try:
        raw = loader(reference["artifact_id"])
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionEdgeReplayJoinRejected(label + " is absent") \
            from exc
    _reference_matches_raw(reference, raw, label)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise A1ConstructionEdgeReplayJoinRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise A1ConstructionEdgeReplayJoinRejected(
            label + " is not canonical exact JSON")
    return document, raw


def _same_identity(left, right, label):
    try:
        same = (
            left["id"] == right["id"] and
            CI.compare_identity_for_write(left, right))
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionEdgeReplayJoinRejected(
            label + " is not an exact identity") from exc
    if not same:
        raise A1ConstructionEdgeReplayJoinRejected(label + " differs")
    return left


def _same_identity_reference(reference, identity, label):
    try:
        K2.validate_identity_reference(reference)
        exact = reference["canonical_identity"]
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionEdgeReplayJoinRejected(
            label + " is not an exact identity reference") from exc
    _same_identity(exact, identity, label)
    return reference


def _put(store, reference, raw, label):
    _reference_matches_raw(reference, raw, label)
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise A1ConstructionEdgeReplayJoinRejected(
            label + " collides with unequal exact bytes")
    store[reference["artifact_id"]] = bytes(raw)


def _closure_reference(closure):
    manifest = closure.manifest
    raw = CI.canonical_bytes(manifest)
    return CONTRACT.artifact_reference(
        manifest["manifest_id"], CLOSURE.MANIFEST_SCHEMA, raw), raw


def _common_members(closure):
    members = {}
    for artifact_id in closure.root_ids:
        reference = closure.artifact_reference(artifact_id)
        document, _raw = _load_json(
            closure.artifact_bytes, reference, COMMON.SCHEMA,
            "A1 verified-category root")
        member = COMMON.validate_member(document)
        match = _SOURCE_KEY.fullmatch(member["body"]["source_member_key"])
        if match is None:
            raise A1ConstructionEdgeReplayJoinRejected(
                "A1 verified-category root has another source-member key")
        level = int(match.group(1))
        if level not in _LEVELS or level in members:
            raise A1ConstructionEdgeReplayJoinRejected(
                "A1 verified-category roots do not form levels 1--4")
        members[level] = (reference, member)
    if tuple(sorted(members)) != _LEVELS:
        raise A1ConstructionEdgeReplayJoinRejected(
            "A1 verified-category closure is not the exact four-level scope")
    return members


def _edge_artifacts(edge):
    return {
        artifact_id: edge.artifact_bytes(artifact_id)
        for artifact_id in edge.artifact_ids}


def _edge_reference_index(document):
    body = document["body"]
    references = [
        EDGE.package_reference(document),
        body["binding_receipt"],
        body["edge_claim"],
        body["edge_projection"],
        body["edge_proof_package"],
        *body["binding_evidence_artifacts"],
    ]
    index = {}
    for reference in references:
        _validate_reference(reference, None, "proposal-edge artifact")
        prior = index.get(reference["artifact_id"])
        if prior is not None and prior != reference:
            raise A1ConstructionEdgeReplayJoinRejected(
                "proposal-edge artifact ID names unequal references")
        index[reference["artifact_id"]] = reference
    return index


def _edge_row(edge, common_reference, common_member, closure):
    document = EDGE.validate_package_with_artifacts(
        edge.document, _edge_artifacts(edge))
    body = document["body"]
    level = body["level"]
    common_body = common_member["body"]
    if level not in _LEVELS:
        raise A1ConstructionEdgeReplayJoinRejected(
            "proposal edge is outside A1 levels 1--4")

    receipt, _receipt_raw = _load_json(
        edge.artifact_bytes, body["binding_receipt"],
        BINDING.RECEIPT_SCHEMA, "proposal-edge binding receipt")
    receipt = BINDING.validate_receipt(receipt)
    evidence = receipt["body"]["evidence"]

    manifest_identity = evidence["family_manifest_identity"][
        "canonical_identity"]
    member_identity = evidence["family_member_identity"][
        "canonical_identity"]
    replay_identity, _replay_raw = _load_json(
        edge.artifact_bytes, evidence["construction_replay_identity"],
        BINDING._CONSTRUCTION_REPLAY_IDENTITY_ARTIFACT_SCHEMA,
        "proposal-edge construction replay")
    try:
        manifest = BINDING.A1.validate_manifest(manifest_identity["payload"])
        BINDING._validate_a1_artifact_structure({
            "schema": BINDING.A1.ARTIFACT_SCHEMA,
            "family_manifest_identity": manifest_identity,
            "family_member_identity": member_identity,
            "construction_replay_identity": replay_identity,
        }, manifest)
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionEdgeReplayJoinRejected(
            "proposal-edge A1 construction lineage failed exact replay") \
            from exc

    source_presentation, source_raw = _load_json(
        edge.artifact_bytes, evidence["source_presentation"],
        BINDING.CR1.PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
        "proposal-edge source presentation")
    try:
        DBS.validate_spec_v3(source_presentation)
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionEdgeReplayJoinRejected(
            "proposal-edge source presentation is not complete spec@v3") \
            from exc
    candidate_spec = replay_identity["payload"]["candidate"]["spec"]
    if CI.canonical_bytes(candidate_spec) != source_raw:
        raise A1ConstructionEdgeReplayJoinRejected(
            "proposal-edge source and construction replay presentations differ")

    construction, _construction_raw = _load_json(
        closure.artifact_bytes, common_body["origin_evidence"],
        CONSTRUCTION.MEMBERSHIP_SCHEMA,
        "independent construction membership")
    construction = CONSTRUCTION.validate_membership(construction)
    construction_body = construction["body"]
    physical, physical_raw = _load_json(
        closure.artifact_bytes,
        common_body["physical_braided_presentation"],
        "complete-exact-nfr-presentation@v1",
        "verified-category physical presentation")
    try:
        DBS.validate_spec_v3(physical)
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionEdgeReplayJoinRejected(
            "verified-category presentation is not complete spec@v3") from exc
    if source_raw != physical_raw:
        raise A1ConstructionEdgeReplayJoinRejected(
            "proposal and independently verified presentations differ")
    if (
            construction_body["level"] != level or
            construction_body["construction_ruleset"] != BINDING.A1.RULESET or
            construction_body["physical_presentation"] !=
                common_body["physical_braided_presentation"]):
        raise A1ConstructionEdgeReplayJoinRejected(
            "construction membership changed level, ruleset, or presentation")

    closure_manifest_identity, _manifest_raw = _load_json(
        closure.artifact_bytes,
        construction_body["family_manifest_identity"],
        "canonical-identity@v1", "construction family manifest")
    closure_member_identity, _member_raw = _load_json(
        closure.artifact_bytes,
        construction_body["family_member_identity"],
        "canonical-identity@v1", "construction family member")
    closure_replay_identity, _closure_replay_raw = _load_json(
        closure.artifact_bytes,
        construction_body["construction_replay_identity"],
        "canonical-identity@v1", "construction replay identity")
    _same_identity(
        manifest_identity, closure_manifest_identity,
        "proposal/independent family manifest")
    _same_identity(
        member_identity, closure_member_identity,
        "proposal/independent family member")
    _same_identity(
        replay_identity, closure_replay_identity,
        "proposal/independent construction replay")

    c6_member, _c6_raw = _load_json(
        closure.artifact_bytes, common_body["local_validity_assurance"],
        C6.MEMBER_SCHEMA, "A1 independent C6 assurance")
    c7_member, _c7_raw = _load_json(
        closure.artifact_bytes, common_body["identity_assurance"],
        C7.MEMBER_SCHEMA, "A1 independent C7 assurance")
    c6_member = C6.validate_member(c6_member)
    c7_member = C7.validate_member(c7_member)
    if (
            c6_member["body"]["level"] != level or
            c7_member["body"]["level"] != level):
        raise A1ConstructionEdgeReplayJoinRejected(
            "C6/C7 assurance changed the selected A1 level")

    edge_body = receipt["body"]
    _same_identity_reference(
        edge_body["fusion_parent_support"],
        common_body["fusion_source_sp2_identity"],
        "proposal/verified F SP2 output")
    _same_identity_reference(
        edge_body["category_output"],
        common_body["braided_source_sp2_identity"],
        "proposal/verified R SP2 output")
    _same_identity_reference(
        edge_body["construction_presentation"],
        BINDING.construction_presentation_identity(
            closure_manifest_identity, closure_member_identity),
        "proposal/verified construction presentation")

    return {
        "level": level,
        "edge_claim_package": EDGE.package_reference(document),
        "proposal_edge_claim": _copy_exact(body["edge_claim"]),
        "construction_presentation": _copy_exact(
            edge_body["construction_presentation"]),
        "binding_source_presentation": _copy_exact(
            evidence["source_presentation"]),
        "binding_construction_replay": _copy_exact(
            evidence["construction_replay_identity"]),
        "source_construction_membership": _copy_exact(
            common_body["origin_evidence"]),
        "independent_formula_replay": _copy_exact(
            construction_body["fresh_construction_replay"]),
        "local_validity_assurance": _copy_exact(
            common_body["local_validity_assurance"]),
        "identity_assurance": _copy_exact(common_body["identity_assurance"]),
        "verified_category_member": _copy_exact(common_reference),
        "fusion_source_sp2_identity": _copy_exact(
            common_body["fusion_source_sp2_identity"]),
        "braided_source_sp2_identity": _copy_exact(
            common_body["braided_source_sp2_identity"]),
        "route_neutral_braided_category_identity": _copy_exact(
            common_body["braided_mathematical_category_identity"]),
    }


def validate_result(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise A1ConstructionEdgeReplayJoinRejected(
            "construction-edge join result is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {
                "schema", "canonicalizer", "digest_algorithm", "result_id",
                "body"} or
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict) or
            set(exact["body"]) != _RESULT_FIELDS):
        raise A1ConstructionEdgeReplayJoinRejected(
            "construction-edge join result envelope changed")
    body = exact["body"]
    if (
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["edge_profile"] != BINDING.EDGE_PROFILE or
            body["levels"] != list(_LEVELS) or
            body["member_count"] != len(_LEVELS) or
            any(body[field] is not True for field in _TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS) or
            exact["result_id"] != _content_id(body)):
        raise A1ConstructionEdgeReplayJoinRejected(
            "construction-edge join crossed its fixed evidence boundary")
    _validate_reference(
        body["source_transitive_closure"], CLOSURE.MANIFEST_SCHEMA,
        "source transitive closure")
    members = body["members"]
    if (
            not isinstance(members, list) or
            [row.get("level") for row in members
             if isinstance(row, dict)] != list(_LEVELS) or
            any(not isinstance(row, dict) or set(row) != _MEMBER_FIELDS
                for row in members)):
        raise A1ConstructionEdgeReplayJoinRejected(
            "construction-edge join member accounting changed")
    for row in members:
        for field, schema in (
                ("edge_claim_package", EDGE.SCHEMA),
                ("proposal_edge_claim", EDGE.CLAIMS.CLAIM_SCHEMA),
                ("binding_source_presentation",
                 BINDING.CR1.PROPOSAL.BRAIDED_PRESENTATION_PROFILE),
                ("binding_construction_replay",
                 BINDING._CONSTRUCTION_REPLAY_IDENTITY_ARTIFACT_SCHEMA),
                ("source_construction_membership",
                 CONSTRUCTION.MEMBERSHIP_SCHEMA),
                ("independent_formula_replay", BINDING.A1.INDEPENDENT_SCHEMA),
                ("local_validity_assurance", C6.MEMBER_SCHEMA),
                ("identity_assurance", C7.MEMBER_SCHEMA),
                ("verified_category_member", COMMON.SCHEMA)):
            _validate_reference(row[field], schema, "join member " + field)
        try:
            K2.validate_identity_reference(row["construction_presentation"])
            K2.validate_spine_identity(
                row["fusion_source_sp2_identity"], expected_level="F")
            K2.validate_spine_identity(
                row["braided_source_sp2_identity"], expected_level="R")
            COMMON.RELEASE.validate_mathematical_identity(
                row["route_neutral_braided_category_identity"],
                expected_level="R")
        except (KeyError, TypeError, ValueError) as exc:
            raise A1ConstructionEdgeReplayJoinRejected(
                "join member contains an invalid exact identity") from exc
    return exact


def result_reference(document):
    exact = validate_result(document)
    raw = CI.canonical_bytes(exact)
    return CONTRACT.artifact_reference(exact["result_id"], SCHEMA, raw)


_EDGE_TYPE = EDGE.ResolvedA1ConstructionEdgeClaim
_CLOSURE_TYPE = TRANSITIVE.CausalA1TransitiveClosure
_EDGE_VALIDATE = EDGE.validate_package_with_artifacts
_CLOSURE_VALIDATE = TRANSITIVE.validate_a1_transitive_closure
_C6_VALIDATE = C6.validate_member
_C7_VALIDATE = C7.validate_member
_CONSTRUCTION_VALIDATE = CONSTRUCTION.validate_membership
_COMMON_VALIDATE = COMMON.validate_member
_BINDING_VALIDATE = BINDING.validate_receipt
_A1_STRUCTURE_VALIDATE = BINDING._validate_a1_artifact_structure

_ROUTE_BINDINGS = (
    (EDGE, "ResolvedA1ConstructionEdgeClaim", _EDGE_TYPE),
    (EDGE, "validate_package_with_artifacts", _EDGE_VALIDATE),
    (TRANSITIVE, "CausalA1TransitiveClosure", _CLOSURE_TYPE),
    (TRANSITIVE, "validate_a1_transitive_closure", _CLOSURE_VALIDATE),
    (C6, "validate_member", _C6_VALIDATE),
    (C7, "validate_member", _C7_VALIDATE),
    (CONSTRUCTION, "validate_membership", _CONSTRUCTION_VALIDATE),
    (COMMON, "validate_member", _COMMON_VALIDATE),
    (BINDING, "validate_receipt", _BINDING_VALIDATE),
    (BINDING, "_validate_a1_artifact_structure", _A1_STRUCTURE_VALIDATE),
)


def _require_routes():
    if any(getattr(owner, name, None) is not expected
           for owner, name, expected in _ROUTE_BINDINGS):
        raise A1ConstructionEdgeReplayJoinRejected(
            "construction-edge join route changed after import")


def _build(edge_claims, closure):
    _require_routes()
    if (
            not isinstance(edge_claims, (list, tuple)) or
            len(edge_claims) != len(_LEVELS) or
            any(type(edge) is not _EDGE_TYPE for edge in edge_claims)):
        raise A1ConstructionEdgeReplayJoinRejected(
            "construction-edge join requires four exact edge capabilities")
    if type(closure) is not _CLOSURE_TYPE:
        raise A1ConstructionEdgeReplayJoinRejected(
            "construction-edge join requires the exact A1 closure capability")
    _CLOSURE_VALIDATE(closure)
    closure_reference, closure_raw = _closure_reference(closure)
    common = _common_members(closure)

    by_level = {}
    for edge in edge_claims:
        level = edge.document["body"]["level"]
        if level not in _LEVELS or level in by_level:
            raise A1ConstructionEdgeReplayJoinRejected(
                "construction-edge capabilities repeat or omit an A1 level")
        by_level[level] = edge
    if tuple(sorted(by_level)) != _LEVELS:
        raise A1ConstructionEdgeReplayJoinRejected(
            "construction-edge capabilities are not levels 1--4")

    rows = [
        _edge_row(by_level[level], *common[level], closure)
        for level in _LEVELS]
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "edge_profile": BINDING.EDGE_PROFILE,
        "source_transitive_closure": closure_reference,
        "members": rows,
        "levels": list(_LEVELS),
        "member_count": len(rows),
        **{field: True for field in _TRUE_FIELDS},
        **{field: False for field in _FALSE_FIELDS},
    }
    result = {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "result_id": _content_id(body),
        "body": body,
    }
    result = validate_result(result)

    artifacts = {}
    _put(artifacts, closure_reference, closure_raw, "A1 closure manifest")
    for artifact_id in closure.artifact_ids:
        _put(
            artifacts, closure.artifact_reference(artifact_id),
            closure.artifact_bytes(artifact_id), "A1 closure artifact")
    for edge in edge_claims:
        reference_index = _edge_reference_index(edge.document)
        if set(reference_index) != set(edge.artifact_ids):
            raise A1ConstructionEdgeReplayJoinRejected(
                "proposal-edge artifact inventory changed")
        for artifact_id in edge.artifact_ids:
            raw = edge.artifact_bytes(artifact_id)
            _put(
                artifacts, reference_index[artifact_id], raw,
                "proposal-edge artifact")
    result_raw = CI.canonical_bytes(result)
    _put(artifacts, result_reference(result), result_raw, "join result")
    return result, artifacts


_EXECUTION_FACTORY_TOKEN = object()


class A1ConstructionEdgeReplayJoinExecution:
    """Immutable process-local evidence join retaining both exact owners."""

    __slots__ = ("_edges", "_closure", "_result_raw", "_artifacts", "_sealed")

    def __init__(self, edges, closure, result, artifacts, *, _factory_token=None):
        if _factory_token is not _EXECUTION_FACTORY_TOKEN:
            raise A1ConstructionEdgeReplayJoinRejected(
                "construction-edge join execution lacks its exact factory")
        object.__setattr__(self, "_edges", tuple(edges))
        object.__setattr__(self, "_closure", closure)
        object.__setattr__(self, "_result_raw", CI.canonical_bytes(result))
        object.__setattr__(self, "_artifacts", dict(artifacts))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("construction-edge join executions are immutable")

    def __reduce__(self):
        raise TypeError("construction-edge join executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("construction-edge join executions are process-local")

    @property
    def result(self):
        return validate_result(CI.loads_exact_json(
            self._result_raw.decode("utf-8")))

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifacts))

    def artifact_bytes(self, artifact_id):
        try:
            return bytes(self._artifacts[artifact_id])
        except KeyError as exc:
            raise A1ConstructionEdgeReplayJoinRejected(
                "artifact is outside this construction-edge join") from exc


def join_four_a1_construction_edges(edge_claims, a1_transitive_closure):
    """Bind four proposal edges to the existing exact A1 evidence graph."""
    result, artifacts = _build(edge_claims, a1_transitive_closure)
    return A1ConstructionEdgeReplayJoinExecution(
        edge_claims, a1_transitive_closure, result, artifacts,
        _factory_token=_EXECUTION_FACTORY_TOKEN)


def validate_execution(execution):
    if type(execution) is not A1ConstructionEdgeReplayJoinExecution:
        raise A1ConstructionEdgeReplayJoinRejected(
            "construction-edge join validation requires its exact capability")
    result, artifacts = _build(execution._edges, execution._closure)
    if result != execution.result or artifacts != execution._artifacts:
        raise A1ConstructionEdgeReplayJoinRejected(
            "construction-edge join execution changed after issuance")
    return result


def reopen_join_sources(execution):
    """Return the replayed result and its still-live exact inputs once."""
    result = validate_execution(execution)
    return result, tuple(execution._edges), execution._closure
