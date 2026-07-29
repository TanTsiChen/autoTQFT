"""Mint and replay proposal-only spherical/ribbon Atlas subject identities.

The wrappers introduce no new coordinates.  A spherical subject is the exact
view of one proposal-registry pivotal child classified spherical in a
structurally validated proposal artifact.  A ribbon subject is the exact view
of one balanced child together with its induced spherical wrapper.  Its exact
Drinfeld lineage is a mandatory admission and replay relation, not a subject
identity coordinate.  This module replays the artifact's closed
identity/lineage structure; it does not independently recompute F/R coherence
or turn the artifact's classification into a scientific proof.  Wrapper bytes
and this proposal artifact have no verdict or product authority.
"""

import copy
import hashlib
import canonical_identity as CI
import identity_domain_registry_successor as IDENTITY
import kb_identity_v2 as K2
import scalar_refinement_artifact as REFINEMENT


SPHERICAL_KEY_SCHEMA = "spherical-refinement-child-key@v1"
RIBBON_KEY_SCHEMA = "ribbon-refinement-child-key@v2"
SUBJECT_SET_SCHEMA = "atlas-refinement-subject-identity-set@v1"

# Compatibility-only constants for exact replay of the superseded, unreleased
# proposal key.  The v1 profile is deliberately absent from the current
# successor registry and has no identity-resolution or product authority.
LEGACY_RIBBON_KEY_SCHEMA_V1 = "ribbon-refinement-child-key@v1"
LEGACY_RIBBON_DOMAIN_V1 = (
    "autotqft.atlas.subject.ribbon-child@balanced-equivalence-v1")
LEGACY_RIBBON_NAMESPACE_V1 = "CH"

SPHERICAL_PROFILE = {
    "object_kind": "spherical_refinement_child",
    "identity_profile": SPHERICAL_KEY_SCHEMA,
    "equivalence_ruleset": "restricted-pivotal-child-equivalence@v1",
}
RIBBON_PROFILE = {
    "object_kind": "ribbon_refinement_child",
    "identity_profile": RIBBON_KEY_SCHEMA,
    "equivalence_ruleset":
        "restricted-balanced-and-induced-spherical-child-equivalence@v2",
}

_IDENTITY_REGISTRY_SHA256 = IDENTITY.PROPOSAL_REGISTRY_SEMANTIC_SHA256
_IDENTITY_REGISTRY, _IDENTITY_RAW = IDENTITY.load_registry(
    expected_semantic_sha256=_IDENTITY_REGISTRY_SHA256)


def _reference(identity):
    CI.validate_identity(identity)
    return K2.canonical_identity_reference(identity)


def _same_identity(left, right, label):
    if (
            left["id"] != right["id"] or
            not CI.compare_identity_for_write(left, right)):
        raise ValueError(label + " identity envelope mismatch")


def _same_reference(reference, identity, label):
    K2.validate_identity_reference(reference)
    _same_identity(reference["canonical_identity"], identity, label)


def _build_context(artifact):
    REFINEMENT.validate_artifact(artifact)
    pivotal = {
        row["identity"]["id"]: row
        for row in artifact["quotient_children"]["pivotal"]
    }
    balanced = {
        row["identity"]["id"]: row
        for row in artifact["quotient_children"]["balanced"]
    }
    lineages = {}
    for identity in artifact["lineage_edges"]:
        balanced_id = identity["payload"]["balanced_child"]["id"]
        if balanced_id in lineages:
            raise ValueError("balanced child has multiple Drinfeld lineages")
        lineages[balanced_id] = identity
    if set(lineages) != set(balanced):
        raise ValueError("Drinfeld lineage does not cover every balanced child")
    return {
        "artifact": artifact,
        "pivotal": pivotal,
        "balanced": balanced,
        "lineages": lineages,
    }


def _mint_spherical_from_row(row):
    if row["classification"] != {"spherical": True}:
        raise ValueError("pivotal child is not classified spherical")
    payload = {
        "schema": SPHERICAL_KEY_SCHEMA,
        "pivotal_child": _reference(row["identity"]),
    }
    return IDENTITY.mint_registered_identity(
        _IDENTITY_REGISTRY, SPHERICAL_PROFILE, payload,
        expected_registry_semantic_sha256=_IDENTITY_REGISTRY_SHA256)


def _validate_spherical_in_context(identity, context):
    IDENTITY.validate_registered_identity(
        _IDENTITY_REGISTRY, SPHERICAL_PROFILE, identity,
        expected_registry_semantic_sha256=_IDENTITY_REGISTRY_SHA256)
    payload = identity["payload"]
    if (
            not isinstance(payload, dict) or
            set(payload) != {"schema", "pivotal_child"} or
            payload.get("schema") != SPHERICAL_KEY_SCHEMA):
        raise ValueError("invalid spherical wrapper payload")
    K2.validate_identity_reference(payload["pivotal_child"])
    pivotal = payload["pivotal_child"]["canonical_identity"]
    row = context["pivotal"].get(pivotal["id"])
    if row is None:
        raise ValueError("spherical wrapper child is absent from exact bundle")
    _same_identity(pivotal, row["identity"], "spherical pivotal child")
    expected = _mint_spherical_from_row(row)
    _same_identity(identity, expected, "spherical wrapper")
    return identity


def mint_spherical_identity(pivotal_identity, artifact):
    context = _build_context(artifact)
    row = context["pivotal"].get(pivotal_identity["id"])
    if row is None:
        raise ValueError("pivotal child is absent from exact bundle")
    _same_identity(pivotal_identity, row["identity"], "pivotal child")
    return _mint_spherical_from_row(row)


def validate_spherical_identity(identity, artifact):
    return _validate_spherical_in_context(identity, _build_context(artifact))


# Ribbon identity excludes proof lineage, but every mint, validation, and
# legacy remint below still requires the artifact's convention-locked exact
# lineage relation.  This wrapper does not itself apply equation (8.30) to the
# stored F/R coordinates.
# scientific-ref: EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30
def _validated_ribbon_components(row, context, spherical_by_pivotal):
    if row["classification"] != {"ribbon": True}:
        raise ValueError("balanced child is not classified ribbon")
    balanced = row["identity"]
    lineage = context["lineages"][balanced["id"]]
    lineage_payload = lineage["payload"]
    if (
            lineage_payload["balanced_ribbon"] is not True or
            lineage_payload["induced_pivotal_spherical"] is not True or
            lineage_payload["ribbon_spherical_agreement"] is not True):
        raise ValueError(
            "Drinfeld lineage does not state ribbon/spherical agreement")
    _same_reference(
        lineage_payload["balanced_child"], balanced,
        "ribbon lineage balanced child")
    pivotal = lineage_payload["induced_pivotal_child"]["canonical_identity"]
    pivotal_row = context["pivotal"].get(pivotal["id"])
    if pivotal_row is None:
        raise ValueError("ribbon lineage pivotal child is absent from bundle")
    _same_identity(
        pivotal, pivotal_row["identity"], "ribbon lineage pivotal child")
    if pivotal_row["classification"] != {"spherical": True}:
        raise ValueError("ribbon lineage pivotal child is not spherical")
    spherical = spherical_by_pivotal.get(pivotal["id"])
    if spherical is None:
        raise ValueError("ribbon lineage has no classified spherical child")
    _validate_spherical_in_context(spherical, context)
    _same_reference(
        spherical["payload"]["pivotal_child"], pivotal,
        "ribbon induced spherical child")
    return balanced, spherical, lineage


def _mint_ribbon_from_row(row, context, spherical_by_pivotal):
    balanced, spherical, _lineage = _validated_ribbon_components(
        row, context, spherical_by_pivotal)
    payload = {
        "schema": RIBBON_KEY_SCHEMA,
        "balanced_child": _reference(balanced),
        "induced_spherical_child": _reference(spherical),
    }
    return IDENTITY.mint_registered_identity(
        _IDENTITY_REGISTRY, RIBBON_PROFILE, payload,
        expected_registry_semantic_sha256=_IDENTITY_REGISTRY_SHA256)


def _validate_ribbon_in_context(identity, context):
    IDENTITY.validate_registered_identity(
        _IDENTITY_REGISTRY, RIBBON_PROFILE, identity,
        expected_registry_semantic_sha256=_IDENTITY_REGISTRY_SHA256)
    payload = identity["payload"]
    if (
            not isinstance(payload, dict) or
            set(payload) != {
                "schema", "balanced_child", "induced_spherical_child"} or
            payload.get("schema") != RIBBON_KEY_SCHEMA):
        raise ValueError("invalid ribbon wrapper payload")
    for field in ("balanced_child", "induced_spherical_child"):
        K2.validate_identity_reference(payload[field])
    balanced = payload["balanced_child"]["canonical_identity"]
    row = context["balanced"].get(balanced["id"])
    if row is None:
        raise ValueError("ribbon wrapper child is absent from exact bundle")
    _same_identity(balanced, row["identity"], "ribbon balanced child")
    spherical = payload["induced_spherical_child"]["canonical_identity"]
    _validate_spherical_in_context(spherical, context)
    induced = spherical["payload"]["pivotal_child"]["canonical_identity"]
    spherical_by_pivotal = {induced["id"]: spherical}
    expected = _mint_ribbon_from_row(row, context, spherical_by_pivotal)
    _same_identity(identity, expected, "ribbon wrapper")
    return identity


def mint_ribbon_identity(balanced_identity, artifact):
    context = _build_context(artifact)
    row = context["balanced"].get(balanced_identity["id"])
    if row is None:
        raise ValueError("balanced child is absent from exact bundle")
    _same_identity(balanced_identity, row["identity"], "balanced child")
    spherical_by_pivotal = {}
    for pivotal_row in context["pivotal"].values():
        if pivotal_row["classification"] == {"spherical": True}:
            spherical_by_pivotal[pivotal_row["identity"]["id"]] = (
                _mint_spherical_from_row(pivotal_row))
    return _mint_ribbon_from_row(row, context, spherical_by_pivotal)


def validate_ribbon_identity(identity, artifact):
    return _validate_ribbon_in_context(identity, _build_context(artifact))


def remint_legacy_ribbon_identity_v1(legacy_identity, artifact):
    """Strictly validate one unreleased v1 proposal key and remint v2.

    The old lineage coordinate is checked against the exact artifact before it
    is omitted from the v2 subject key.  This compatibility control neither
    registers v1 as a current profile nor grants either identity product
    authority.
    """
    context = _build_context(artifact)
    CI.validate_identity(
        legacy_identity,
        expected_domain=LEGACY_RIBBON_DOMAIN_V1,
        expected_namespace=LEGACY_RIBBON_NAMESPACE_V1)
    payload = legacy_identity["payload"]
    if (
            not isinstance(payload, dict) or
            set(payload) != {
                "schema", "balanced_child", "induced_spherical_child",
                "drinfeld_lineage"} or
            payload.get("schema") != LEGACY_RIBBON_KEY_SCHEMA_V1):
        raise ValueError("invalid legacy ribbon wrapper payload")
    for field in (
            "balanced_child", "induced_spherical_child", "drinfeld_lineage"):
        K2.validate_identity_reference(payload[field])

    balanced = payload["balanced_child"]["canonical_identity"]
    row = context["balanced"].get(balanced["id"])
    if row is None:
        raise ValueError("legacy ribbon child is absent from exact bundle")
    _same_identity(balanced, row["identity"], "legacy ribbon balanced child")

    spherical = payload["induced_spherical_child"]["canonical_identity"]
    _validate_spherical_in_context(spherical, context)
    induced = spherical["payload"]["pivotal_child"]["canonical_identity"]
    balanced_checked, spherical_checked, lineage = (
        _validated_ribbon_components(
            row, context, {induced["id"]: spherical}))
    _same_identity(
        balanced, balanced_checked, "legacy ribbon balanced child")
    _same_identity(
        spherical, spherical_checked, "legacy ribbon spherical child")
    _same_reference(
        payload["drinfeld_lineage"], lineage, "legacy ribbon lineage")
    return _mint_ribbon_from_row(
        row, context, {induced["id"]: spherical})


def mint_subject_identity_set(artifact):
    context = _build_context(artifact)
    spherical_by_pivotal = {}
    for row in context["pivotal"].values():
        if row["classification"] == {"spherical": True}:
            spherical_by_pivotal[row["identity"]["id"]] = (
                _mint_spherical_from_row(row))
    ribbon = []
    for row in context["balanced"].values():
        if row["classification"] == {"ribbon": True}:
            ribbon.append(
                _mint_ribbon_from_row(row, context, spherical_by_pivotal))
    spherical = sorted(spherical_by_pivotal.values(), key=lambda row: row["id"])
    ribbon.sort(key=lambda row: row["id"])
    return {
        "schema": SUBJECT_SET_SCHEMA,
        "activation": "proposal-only",
        "product_authority": False,
        "source_bundle": {
            "schema": artifact["schema"],
            "semantic_sha256": hashlib.sha256(
                CI.canonical_bytes(artifact)).hexdigest(),
            "completeness_identity": _reference(
                artifact["completeness_identity"]),
        },
        "spherical_children": copy.deepcopy(spherical),
        "ribbon_children": copy.deepcopy(ribbon),
    }


def validate_subject_identity_set(document, artifact):
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "activation", "product_authority", "source_bundle",
                "spherical_children", "ribbon_children"} or
            document.get("schema") != SUBJECT_SET_SCHEMA or
            document.get("activation") != "proposal-only" or
            document.get("product_authority") is not False):
        raise ValueError("invalid Atlas refinement-subject set")
    expected = mint_subject_identity_set(artifact)
    if document != expected:
        raise ValueError("refinement-subject set differs from complete fresh remint")
    context = _build_context(artifact)
    for identity in document["spherical_children"]:
        _validate_spherical_in_context(identity, context)
    for identity in document["ribbon_children"]:
        _validate_ribbon_in_context(identity, context)
    CI.canonical_bytes(document)
    return document


def exact_parent(identity, parent_kind, artifact):
    """Extract one exact Atlas parent after full wrapper replay."""
    context = _build_context(artifact)
    if identity["domain"] == IDENTITY.resolve_profile(
            _IDENTITY_REGISTRY, **SPHERICAL_PROFILE,
            expected_registry_semantic_sha256=
                _IDENTITY_REGISTRY_SHA256)["domain"]:
        _validate_spherical_in_context(identity, context)
        if parent_kind != "pivotal_child":
            raise ValueError("spherical wrapper has no requested parent kind")
        return copy.deepcopy(
            identity["payload"]["pivotal_child"]["canonical_identity"])
    _validate_ribbon_in_context(identity, context)
    if parent_kind == "balanced_child":
        field = "balanced_child"
    elif parent_kind == "spherical_child":
        field = "induced_spherical_child"
    else:
        raise ValueError("ribbon wrapper has no requested parent kind")
    return copy.deepcopy(identity["payload"][field]["canonical_identity"])
