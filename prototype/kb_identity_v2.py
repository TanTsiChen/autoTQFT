"""Pre-activation production shapes for collision-safe scientific identities.

The amended ADR 0023 design is accepted, but product activation is deferred.
This module therefore writes only caller-selected staging locations; it never
mutates ``kb/`` and carries no product authority.

The important boundary is already production-shaped:

* a spine retains the complete, domain-separated canonical key preimage;
* its full SHA-256 address is duplicated only under an equality check;
* parent and relation references resolve against complete identities;
* an equal address is idempotent only when canonical bytes are equal; and
* complete sets are planned and validated before an atomic publication.
"""

import functools
import hashlib
import itertools
import os
import re
import tempfile
from types import MappingProxyType

import canonical_identity as CI
import identity_domain_registry as IDR
import spine_origin as ORIGIN


SPINE_SCHEMA = "spine@v2"
SPINE_KEY_SCHEMA = "spine-canonical-key@v3"
BASED_RING_KEY_SCHEMA = "based-ring-canonical-key@v1"
BASED_RING_CANONICALIZATION = "unit-duality-layout-lexmin@v1"
EVENT_SCHEMA = "kb-evidence-validity-event@v2"
EVENT_BODY_SCHEMA = "kb-evidence-validity-event-body@v2"
EVENT_V3_SCHEMA = "kb-evidence-validity-event@v3"
EVENT_V3_BODY_SCHEMA = "kb-evidence-validity-event-body@v3"
IDENTITY_REFERENCE_SCHEMA = "canonical-identity-reference@v1"

SPINE_RULESETS = {
    "NOCAT": "autotqft-rules@0.2",
    "F": "equivalence@v1",
    "R": "equivalence@v1-joint-fr-gauge@2",
}
EVENT_DOMAIN = "autotqft.kb.evidence-validity-event@v2"

# This digest binds exact registry content, not a machine-specific path.  The
# path is resolved relative to this module, so moving or cloning the repo does
# not alter the binding.  The bound registry is proposal-only and therefore
# cannot authorize a product migration.
IDENTITY_DOMAIN_REGISTRY_SHA256 = (
    "59630fd7729056299c6cf48e0031178b"
    "5c5a1212344720b841e708db63d67439")
_IDENTITY_DOMAIN_REGISTRY = IDR.load_registry(
    IDR.proposal_registry_path(),
    expected_sha256=IDENTITY_DOMAIN_REGISTRY_SHA256,
    require_released=False)


def _profile(object_kind, identity_profile, equivalence_ruleset):
    return MappingProxyType({
        "object_kind": object_kind,
        "identity_profile": identity_profile,
        "equivalence_ruleset": equivalence_ruleset,
    })


_BASED_RING_PROFILE = _profile(
    "based_ring",
    BASED_RING_KEY_SCHEMA,
    BASED_RING_CANONICALIZATION)
_SPINE_PROFILES = MappingProxyType({
    level: _profile(
        "categorical_spine",
        SPINE_KEY_SCHEMA,
        ruleset)
    for level, ruleset in SPINE_RULESETS.items()
})
_EVENT_V3_PROFILE = _profile(
    "evidence_validity_event",
    EVENT_V3_BODY_SCHEMA,
    "exact-event-body-equality@v3")


def _registered_entry(profile):
    return IDR.resolve_profile(
        _IDENTITY_DOMAIN_REGISTRY,
        expected_registry_sha256=
            IDENTITY_DOMAIN_REGISTRY_SHA256,
        **profile)


BASED_RING_DOMAIN = _registered_entry(
    _BASED_RING_PROFILE)["domain"]
SPINE_DOMAINS = {
    level: _registered_entry(profile)["domain"]
    for level, profile in _SPINE_PROFILES.items()
}
EVENT_V3_DOMAIN = _registered_entry(
    _EVENT_V3_PROFILE)["domain"]

_SPINE_ID = re.compile(r"^SP2-sha256-[0-9a-f]{64}$")
_BASED_RING_ID = re.compile(r"^BR2-sha256-[0-9a-f]{64}$")
_EVENT_ID = re.compile(r"^EV2-sha256-[0-9a-f]{64}$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_SAFE_PATH = re.compile(r"^(?!/)(?!.*(?:^|/)\.\.(?:/|$))[^\x00]+$")


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _exact_document_bytes(document):
    return CI.canonical_bytes(document)


def _canonical_signature(signature, field):
    if not isinstance(signature, str):
        raise ValueError("%s must be exact canonical JSON text" % field)
    parsed = CI.loads_exact_json(signature)
    if CI.canonical_json(parsed) != signature:
        raise ValueError("%s is not canonical exact JSON text" % field)
    return signature


def _canonical_based_ring_uncached(labels, unit, fusion_tensor):
    """Return the exact ring-isomorphism canonical fusion-tensor projection.

    Both sparse-row order and simple-object labels are presentation data.
    The unit is sent to ``"1"`` and the non-unit tensor is minimized over
    every bijection compatible with the exact dual involution.  This is the
    same mathematical key used by L0, generalized to arbitrary nonnegative
    integer coefficients without an ``Int8`` representation ceiling.

    Associativity and the remaining based-ring axioms are independent
    verifier/L0 obligations.  This function owns only exact identity under
    based-ring relabeling.
    """
    if (
            not isinstance(labels, list) or
            not labels or
            any(not isinstance(label, str) or not label for label in labels) or
            len(set(labels)) != len(labels) or
            not isinstance(unit, str) or
            unit not in labels or
            not isinstance(fusion_tensor, list)):
        raise ValueError("invalid based-ring identity input")
    coefficients = {}
    for row in fusion_tensor:
        if (
                not isinstance(row, list) or len(row) != 4 or
                any(not isinstance(label, str) for label in row[:3]) or
                any(label not in labels for label in row[:3]) or
                not _is_int(row[3]) or row[3] <= 0):
            raise ValueError(
                "based-ring identity requires positive sparse N rows")
        key = tuple(row[:3])
        if key in coefficients:
            raise ValueError("duplicate fusion coefficient in spine identity")
        coefficients[key] = row[3]
    for a in labels:
        for b in labels:
            expected_left = 1 if b == a else 0
            expected_right = 1 if b == a else 0
            if coefficients.get((unit, a, b), 0) != expected_left:
                raise ValueError("left-unit fusion rows are not canonical")
            if coefficients.get((a, unit, b), 0) != expected_right:
                raise ValueError("right-unit fusion rows are not canonical")

    dual = {}
    for a in labels:
        partners = [
            b for b in labels
            if coefficients.get((a, b, unit), 0) == 1
        ]
        if (
                len(partners) != 1 or
                any(
                    coefficients.get((a, b, unit), 0) not in (0, 1)
                    for b in labels)):
            raise ValueError(
                "fusion-unit pairing does not define a simple dual")
        dual[a] = partners[0]
    if dual.get(unit) != unit or any(
            dual.get(dual[a]) != a for a in labels):
        raise ValueError("fusion-unit pairing is not an involution")

    nonunit = [label for label in labels if label != unit]
    source_position = {
        label: index for index, label in enumerate(labels)
    }
    self_dual = [label for label in nonunit if dual[label] == label]
    dual_pairs = [
        (label, dual[label])
        for label in nonunit
        if source_position[label] < source_position[dual[label]]
    ]
    if len(self_dual) + 2 * len(dual_pairs) != len(nonunit):
        raise ValueError("dual-orbit partition is incomplete")

    rank = len(labels)
    target_self_dual = tuple(range(2, 2 + len(self_dual)))
    first_pair = 2 + len(self_dual)
    target_pairs = tuple(
        (first_pair + 2 * index, first_pair + 2 * index + 1)
        for index in range(len(dual_pairs))
    )
    best_vector = None
    best_inverse = None
    automorphism_order = 0
    for self_targets in itertools.permutations(target_self_dual):
        for pair_order in itertools.permutations(
                range(len(target_pairs))):
            for orientation in range(1 << len(dual_pairs)):
                source_to_target = {unit: 1}
                for source, target in zip(self_dual, self_targets):
                    source_to_target[source] = target
                for index, (left, right) in enumerate(dual_pairs):
                    target_left, target_right = target_pairs[
                        pair_order[index]]
                    if (orientation >> index) & 1:
                        target_left, target_right = (
                            target_right, target_left)
                    source_to_target[left] = target_left
                    source_to_target[right] = target_right
                if len(source_to_target) != rank:
                    raise AssertionError(
                        "canonical based-ring relabeling is incomplete")
                inverse = [None] * (rank + 1)
                for source, target in source_to_target.items():
                    inverse[target] = source
                vector = tuple(
                    coefficients.get(
                        (inverse[a], inverse[b], inverse[c]), 0)
                    for a in range(2, rank + 1)
                    for b in range(2, rank + 1)
                    for c in range(2, rank + 1)
                )
                if best_vector is None or vector < best_vector:
                    best_vector = vector
                    best_inverse = inverse
                    automorphism_order = 1
                elif vector == best_vector:
                    automorphism_order += 1
    if best_vector is None or best_inverse is None:
        raise AssertionError("based-ring canonicalization found no relabeling")

    canonical_labels = [str(index) for index in range(1, rank + 1)]
    canonical_rows = []
    for a in range(1, rank + 1):
        for b in range(1, rank + 1):
            for c in range(1, rank + 1):
                value = coefficients.get(
                    (best_inverse[a], best_inverse[b], best_inverse[c]), 0)
                if value:
                    canonical_rows.append([
                        str(a), str(b), str(c), value])
    canonical_dual = []
    source_to_canonical = {
        source: target
        for target, source in enumerate(best_inverse)
        if target and source is not None
    }
    for target in range(1, rank + 1):
        canonical_dual.append(str(
            source_to_canonical[dual[best_inverse[target]]]))
    return {
        "schema": BASED_RING_KEY_SCHEMA,
        "canonicalization": BASED_RING_CANONICALIZATION,
        "rank": rank,
        "labels": canonical_labels,
        "unit": "1",
        "dual_pair_count": len(dual_pairs),
        "dual": canonical_dual,
        "canonical_cell_vector": list(best_vector),
        "automorphism_order": automorphism_order,
        "N": canonical_rows,
    }


def _canonical_based_ring_cache_key(labels, unit, fusion_tensor):
    """Return one exact presentation key, or None for the legacy reject path."""
    if (
            not isinstance(labels, list) or
            any(not isinstance(label, str) for label in labels) or
            not isinstance(unit, str) or
            not isinstance(fusion_tensor, list)):
        return None
    frozen_rows = []
    for row in fusion_tensor:
        if (
                not isinstance(row, list) or len(row) != 4 or
                any(not isinstance(label, str) for label in row[:3]) or
                not _is_int(row[3])):
            return None
        frozen_rows.append(tuple(row))
    return tuple(labels), unit, tuple(frozen_rows)


@functools.lru_cache(maxsize=128)
def _canonical_based_ring_cached(key):
    labels, unit, fusion_rows = key
    return _canonical_based_ring_uncached(
        list(labels), unit, [list(row) for row in fusion_rows])


def canonical_based_ring(labels, unit, fusion_tensor):
    """Return the exact canonical ring, reusing only identical input bytes.

    The bounded process-local cache is a lossless performance device: an
    eviction recomputes the complete permutation minimum.  A deep exact copy
    prevents a caller from mutating the cached value.
    """
    key = _canonical_based_ring_cache_key(labels, unit, fusion_tensor)
    if key is None:
        return _canonical_based_ring_uncached(labels, unit, fusion_tensor)
    return CI.loads_exact_json(CI.canonical_json(
        _canonical_based_ring_cached(key)))


def mint_based_ring_identity(labels, unit, fusion_tensor):
    return IDR.mint_registered_identity(
        _IDENTITY_DOMAIN_REGISTRY,
        _BASED_RING_PROFILE,
        canonical_based_ring(labels, unit, fusion_tensor),
        expected_registry_sha256=
            IDENTITY_DOMAIN_REGISTRY_SHA256)


def validate_based_ring_identity(identity):
    IDR.validate_registered_identity(
        _IDENTITY_DOMAIN_REGISTRY,
        _BASED_RING_PROFILE,
        identity,
        expected_registry_sha256=
            IDENTITY_DOMAIN_REGISTRY_SHA256)
    if not _BASED_RING_ID.fullmatch(identity["id"]):
        raise ValueError(
            "based-ring identity does not use a full BR address")
    payload = identity["payload"]
    required = {
        "schema", "canonicalization", "rank", "labels", "unit",
        "dual_pair_count", "dual", "canonical_cell_vector",
        "automorphism_order", "N",
    }
    if (
            not isinstance(payload, dict) or
            set(payload) != required or
            payload.get("schema") != BASED_RING_KEY_SCHEMA or
            payload.get("canonicalization") !=
                BASED_RING_CANONICALIZATION):
        raise ValueError("invalid based-ring canonical-key payload")
    canonical = canonical_based_ring(
        payload["labels"], payload["unit"], payload["N"])
    if canonical != payload:
        raise ValueError("based-ring identity projection is not canonical")
    return identity


def spine_key_payload(
        level, labels, unit, fusion_tensor, *,
        canonical_f_orbit_signature=None,
        canonical_joint_fr_orbit_signature=None):
    if level not in SPINE_DOMAINS:
        raise ValueError("unsupported spine identity level")
    payload = {
        "schema": SPINE_KEY_SCHEMA,
        "level": level,
        "based_ring_identity": mint_based_ring_identity(
            labels, unit, fusion_tensor),
    }
    if level == "NOCAT":
        if (
                canonical_f_orbit_signature is not None or
                canonical_joint_fr_orbit_signature is not None):
            raise ValueError("NOCAT identity cannot carry orbit signatures")
    elif level == "F":
        payload["canonical_f_orbit_signature"] = _canonical_signature(
            canonical_f_orbit_signature,
            "canonical_f_orbit_signature")
        if canonical_joint_fr_orbit_signature is not None:
            raise ValueError("F identity cannot carry a joint F/R signature")
    else:
        payload["canonical_f_orbit_signature"] = _canonical_signature(
            canonical_f_orbit_signature,
            "canonical_f_orbit_signature")
        payload["canonical_joint_fr_orbit_signature"] = _canonical_signature(
            canonical_joint_fr_orbit_signature,
            "canonical_joint_fr_orbit_signature")
    return payload


def mint_spine_identity(
        level, labels, unit, fusion_tensor, *,
        canonical_f_orbit_signature=None,
        canonical_joint_fr_orbit_signature=None):
    if level not in _SPINE_PROFILES:
        raise ValueError("unsupported spine identity level")
    return IDR.mint_registered_identity(
        _IDENTITY_DOMAIN_REGISTRY,
        _SPINE_PROFILES[level],
        spine_key_payload(
            level, labels, unit, fusion_tensor,
            canonical_f_orbit_signature=
                canonical_f_orbit_signature,
            canonical_joint_fr_orbit_signature=
                canonical_joint_fr_orbit_signature),
        expected_registry_sha256=
            IDENTITY_DOMAIN_REGISTRY_SHA256)


def validate_spine_identity(identity, expected_level=None):
    CI.validate_identity(identity, expected_namespace="SP")
    if not _SPINE_ID.fullmatch(identity["id"]):
        raise ValueError("spine identity does not use a full SP address")
    payload = identity["payload"]
    if (
            not isinstance(payload, dict) or
            payload.get("schema") != SPINE_KEY_SCHEMA or
            payload.get("level") not in SPINE_DOMAINS):
        raise ValueError("invalid spine canonical-key payload")
    level = payload["level"]
    if expected_level is not None and level != expected_level:
        raise ValueError("spine identity level mismatch")
    IDR.validate_registered_identity(
        _IDENTITY_DOMAIN_REGISTRY,
        _SPINE_PROFILES[level],
        identity,
        expected_registry_sha256=
            IDENTITY_DOMAIN_REGISTRY_SHA256)
    required = {"schema", "level", "based_ring_identity"}
    if level in ("F", "R"):
        required.add("canonical_f_orbit_signature")
    if level == "R":
        required.add("canonical_joint_fr_orbit_signature")
    if set(payload) != required:
        raise ValueError("spine canonical-key payload shape is invalid")
    validate_based_ring_identity(payload["based_ring_identity"])
    if level in ("F", "R"):
        _canonical_signature(
            payload["canonical_f_orbit_signature"],
            "canonical_f_orbit_signature")
    if level == "R":
        _canonical_signature(
            payload["canonical_joint_fr_orbit_signature"],
            "canonical_joint_fr_orbit_signature")
    return identity


def expected_f_parent_identity(r_identity):
    """Recompute the only exact F parent compatible with an R identity."""
    validate_spine_identity(r_identity, expected_level="R")
    payload = r_identity["payload"]
    return IDR.mint_registered_identity(
        _IDENTITY_DOMAIN_REGISTRY,
        _SPINE_PROFILES["F"],
        {
            "schema": SPINE_KEY_SCHEMA,
            "level": "F",
            "based_ring_identity": payload["based_ring_identity"],
            "canonical_f_orbit_signature":
                payload["canonical_f_orbit_signature"],
        },
        expected_registry_sha256=
            IDENTITY_DOMAIN_REGISTRY_SHA256)


def _validate_provenance(provenance):
    if not isinstance(provenance, dict) or set(provenance) != {
            "artifact", "sha256", "ruleset_registry_sha256"}:
        raise ValueError("spine provenance shape is invalid")
    if (
            not isinstance(provenance["artifact"], str) or
            not _SAFE_PATH.fullmatch(provenance["artifact"]) or
            not _SHA256.fullmatch(str(provenance["sha256"])) or
            not _SHA256.fullmatch(
                str(provenance["ruleset_registry_sha256"]))):
        raise ValueError("spine provenance is not content-bound and portable")


def validate_spine_document(
        document, known_spines=None, *,
        origin_artifact_loader=None,
        l0_replay_validator=None,
        released_l0_window=None,
        symmetry_origin_validators=None):
    required = {
        "schema", "spine_id", "canonical_identity", "level", "ring",
        "representative", "members", "orbit_size", "equivalence_ruleset",
        "relations", "provenance", "origin",
    }
    allowed = required | {
        "parent_spine", "parent_canonical_identity",
        "aut_order", "invariant_vector",
        "residual_gauge",
    }
    if (
            not isinstance(document, dict) or
            not required <= set(document) or
            not set(document) <= allowed or
            document["schema"] != SPINE_SCHEMA):
        raise ValueError("invalid spine@v2 document shape")
    level = document["level"]
    validate_spine_identity(
        document["canonical_identity"], expected_level=level)
    if (
            document["spine_id"] !=
            document["canonical_identity"]["id"] or
            document["equivalence_ruleset"] != SPINE_RULESETS.get(level)):
        raise ValueError("spine document identity/ruleset binding is invalid")
    ORIGIN.validate_spine_origin(
        document["origin"],
        document["canonical_identity"]["payload"][
            "based_ring_identity"],
        artifact_loader=origin_artifact_loader,
        l0_replay_validator=l0_replay_validator,
        released_l0_window=released_l0_window,
        symmetry_validators=symmetry_origin_validators,
        mint_based_ring_identity=mint_based_ring_identity,
        validate_based_ring_identity=validate_based_ring_identity)
    for field in ("ring", "representative"):
        if not isinstance(document[field], str) or not document[field]:
            raise ValueError("spine document %s is invalid" % field)
    members = document["members"]
    if (
            not isinstance(members, list) or
            not members or
            any(not isinstance(member, str) or not member for member in members) or
            members != sorted(set(members)) or
            document["representative"] not in members or
            not _is_int(document["orbit_size"]) or
            document["orbit_size"] <= 0):
        raise ValueError("spine membership evidence is invalid")
    _validate_provenance(document["provenance"])
    CI.canonical_bytes(document)

    if level == "R":
        if (
                "parent_spine" not in document or
                not isinstance(document["parent_spine"], str) or
                not _SPINE_ID.fullmatch(document["parent_spine"])):
            raise ValueError("R spine lacks a full parent identity")
        parent_identity = document.get("parent_canonical_identity")
        validate_spine_identity(
            parent_identity, expected_level="F")
        if (
                document["parent_spine"] != parent_identity["id"] or
                not CI.compare_identity_for_write(
                    expected_f_parent_identity(
                        document["canonical_identity"]),
                    parent_identity)):
            raise ValueError(
                "R spine parent does not match its exact F projection")
    elif (
            "parent_spine" in document or
            "parent_canonical_identity" in document):
        raise ValueError("only an R spine may carry an F parent")

    if "aut_order" in document and (
            not _is_int(document["aut_order"]) or
            document["aut_order"] <= 0):
        raise ValueError("spine automorphism order is invalid")
    if "residual_gauge" in document and (
            not isinstance(document["residual_gauge"], str) or
            not re.fullmatch(
                r"(?:trivial|finite:[1-9][0-9]*|unresolved)",
                document["residual_gauge"])):
        raise ValueError("spine residual gauge is invalid")
    relations = document["relations"]
    if not isinstance(relations, list):
        raise ValueError("spine relations must be an array")
    relation_keys = []
    for relation in relations:
        if not isinstance(relation, dict) or set(relation) != {
                "kind", "other", "other_present",
                "other_canonical_identity"}:
            raise ValueError("spine relation shape is invalid")
        if (
                not isinstance(relation["kind"], str) or
                not relation["kind"] or
                not isinstance(relation["other_present"], bool)):
            raise ValueError("spine relation metadata is invalid")
        validate_spine_identity(relation["other_canonical_identity"])
        if relation["other"] != relation[
                "other_canonical_identity"]["id"]:
            raise ValueError("spine relation address/preimage mismatch")
        relation_keys.append((relation["kind"], relation["other"]))
    if relation_keys != sorted(set(relation_keys)):
        raise ValueError("spine relations are duplicated or unordered")

    if known_spines is not None:
        if level == "R":
            parent = known_spines.get(document["parent_spine"])
            if parent is None or parent["level"] != "F":
                raise ValueError("R spine parent does not resolve to an F spine")
            if not CI.compare_identity_for_write(
                    parent["canonical_identity"],
                    document["parent_canonical_identity"]):
                raise ValueError(
                    "R spine parent envelope differs from the resolved F spine")
        for relation in relations:
            target = known_spines.get(relation["other"])
            if relation["other_present"]:
                if target is None:
                    raise ValueError("present spine relation target is absent")
                CI.compare_identity_for_write(
                    target["canonical_identity"],
                    relation["other_canonical_identity"])
            elif target is not None:
                raise ValueError(
                    "absent spine relation target is present in the set")
    return document


def validate_spine_set(
        documents, quarantine_directory=None, *,
        origin_artifact_loader=None,
        l0_replay_validator=None,
        released_l0_window=None,
        symmetry_origin_validators=None):
    by_id = {}
    for document in documents:
        validate_spine_document(
            document,
            origin_artifact_loader=origin_artifact_loader,
            l0_replay_validator=l0_replay_validator,
            released_l0_window=released_l0_window,
            symmetry_origin_validators=symmetry_origin_validators)
        address = document["spine_id"]
        previous = by_id.setdefault(address, document)
        if previous != document:
            previous_bytes = _exact_document_bytes(previous)
            incoming_bytes = _exact_document_bytes(document)
            if quarantine_directory is not None:
                _quarantine(
                    quarantine_directory,
                    address,
                    "within-set full spine identity has different "
                    "scientific documents",
                    [
                        ("incoming-first", previous_bytes),
                        ("incoming-second", incoming_bytes),
                    ])
            CI.check_equal_id_content(
                address, previous_bytes,
                address, incoming_bytes)
            raise AssertionError(
                "equal differing spine documents escaped collision handling")
    member_owners = {}
    for document in by_id.values():
        validate_spine_document(
            document,
            known_spines=by_id,
            origin_artifact_loader=origin_artifact_loader,
            l0_replay_validator=l0_replay_validator,
            released_l0_window=released_l0_window,
            symmetry_origin_validators=symmetry_origin_validators)
        for member in document["members"]:
            key = (document["level"], document["ring"], member)
            previous = member_owners.setdefault(key, document["spine_id"])
            if previous != document["spine_id"]:
                raise ValueError(
                    "one member belongs to multiple same-level spines")
    return by_id


def spine_document_from_record(
        record, provenance, full_parent_by_legacy,
        origin_by_based_ring_id, *,
        origin_artifact_loader=None,
        l0_replay_validator=None,
        released_l0_window=None,
        symmetry_origin_validators=None):
    """Convert one additive Julia proposal record to ``spine@v2``.

    The historical ID remains only a lookup key for resolving a parent within
    the same planned batch.  It is not copied into the successor document.
    """
    if not isinstance(record, dict) or record.get("kind") != "spine":
        raise ValueError("not a Julia spine record")
    level = record.get("level")
    identity = record.get("canonical_identity")
    validate_spine_identity(identity, expected_level=level)
    based_ring_id = identity["payload"]["based_ring_identity"]["id"]
    if (
            not isinstance(origin_by_based_ring_id, dict) or
            based_ring_id not in origin_by_based_ring_id):
        raise ValueError(
            "spine record lacks a typed origin for its based ring")
    origin = CI.loads_exact_json(CI.canonical_json(
        origin_by_based_ring_id[based_ring_id]))
    members = record.get("members")
    document = {
        "schema": SPINE_SCHEMA,
        "spine_id": identity["id"],
        "canonical_identity": identity,
        "level": level,
        "ring": record.get("ring"),
        "representative": record.get("representative"),
        "members": sorted(members) if isinstance(members, list) else members,
        "orbit_size": record.get("orbit_size"),
        "equivalence_ruleset": SPINE_RULESETS.get(level),
        "relations": [],
        "provenance": provenance,
        "origin": origin,
    }
    for field in ("aut_order", "invariant_vector"):
        if field in record:
            document[field] = record[field]
    if level == "R":
        legacy_parent = record.get("parent_spine")
        parent_identity = full_parent_by_legacy.get(legacy_parent)
        if (
                parent_identity is None or
                record.get("parent_spine_identity_id") !=
                    parent_identity["id"]):
            raise ValueError(
                "R spine parent legacy/full identity mapping is inconsistent")
        document["parent_spine"] = parent_identity["id"]
        document["parent_canonical_identity"] = parent_identity
    validate_spine_document(
        document,
        origin_artifact_loader=origin_artifact_loader,
        l0_replay_validator=l0_replay_validator,
        released_l0_window=released_l0_window,
        symmetry_origin_validators=symmetry_origin_validators)
    return document


def spine_documents_from_records(
        records, provenance, origin_by_based_ring_id, *,
        origin_artifact_loader=None,
        l0_replay_validator=None,
        released_l0_window=None,
        symmetry_origin_validators=None):
    records = list(records)
    full_parent_by_legacy = {}
    for record in records:
        if record.get("level") == "F":
            legacy = record.get("spine_id")
            identity = record.get("canonical_identity")
            validate_spine_identity(identity, expected_level="F")
            previous = full_parent_by_legacy.setdefault(
                legacy, identity)
            if (
                    previous is not identity and
                    not CI.compare_identity_for_write(
                        previous, identity)):
                raise ValueError(
                    "one legacy F address maps to multiple full identities")
    documents = [
        spine_document_from_record(
            record,
            provenance,
            full_parent_by_legacy,
            origin_by_based_ring_id,
            origin_artifact_loader=origin_artifact_loader,
            l0_replay_validator=l0_replay_validator,
            released_l0_window=released_l0_window,
            symmetry_origin_validators=symmetry_origin_validators)
        for record in records
    ]
    validate_spine_set(
        documents,
        origin_artifact_loader=origin_artifact_loader,
        l0_replay_validator=l0_replay_validator,
        released_l0_window=released_l0_window,
        symmetry_origin_validators=symmetry_origin_validators)
    return documents


def _quarantine(
        quarantine_directory, address, reason, byte_inputs):
    CI._raise_quarantined_collision(
        quarantine_directory, address, reason, byte_inputs)


def _fsync_directory(path):
    descriptor = os.open(
        path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _existing_spine_set_result(
        target_directory, planned, quarantine_directory):
    if not os.path.lexists(target_directory):
        return None
    if not os.path.isdir(target_directory):
        raise ValueError("spine publication target is not a directory")
    actual_names = set(os.listdir(target_directory))
    if actual_names != set(planned):
        raise ValueError(
            "existing spine set has missing or extra documents")
    for name, incoming in planned.items():
        path = os.path.join(target_directory, name)
        existing = open(path, "rb").read()
        if existing != incoming:
            _quarantine(
                quarantine_directory,
                name[:-5],
                "existing full-identity spine document differs",
                [("existing", existing), ("incoming", incoming)])
    return {
        "planned": len(planned),
        "published": 0,
        "idempotent": len(planned),
    }


def publish_spine_set(
        documents, target_directory, quarantine_directory=None, *,
        origin_artifact_loader=None,
        l0_replay_validator=None,
        released_l0_window=None,
        symmetry_origin_validators=None):
    """Atomically publish one serialized complete set or prove idempotence.

    An exclusive adjacent lock makes the single-writer precondition
    fail-closed under an accidental second caller.  Readers can observe only
    the absent target or the fully renamed immutable directory.
    """
    documents = list(documents)
    target_directory = os.path.abspath(target_directory)
    if quarantine_directory is None:
        quarantine_directory = os.path.join(
            os.path.dirname(target_directory),
            "identity-collision-quarantine")
    by_id = validate_spine_set(
        documents,
        quarantine_directory=quarantine_directory,
        origin_artifact_loader=origin_artifact_loader,
        l0_replay_validator=l0_replay_validator,
        released_l0_window=released_l0_window,
        symmetry_origin_validators=symmetry_origin_validators)
    planned = {
        address + ".json": _exact_document_bytes(document)
        for address, document in by_id.items()
    }
    existing = _existing_spine_set_result(
        target_directory, planned, quarantine_directory)
    if existing is not None:
        return existing

    parent = os.path.dirname(target_directory)
    os.makedirs(parent, exist_ok=True)
    lock_path = target_directory + ".publish.lock"
    try:
        lock_descriptor = os.open(
            lock_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError as exc:
        raise ValueError(
            "spine publication has an active or unrecovered writer lock") from exc
    stage = None
    try:
        with os.fdopen(lock_descriptor, "wb") as lock_handle:
            lock_handle.write(
                CI.canonical_bytes({
                    "schema": "spine-set-publication-lock@v1",
                    "target": os.path.basename(target_directory),
                }))
            lock_handle.flush()
            os.fsync(lock_handle.fileno())
        existing = _existing_spine_set_result(
            target_directory, planned, quarantine_directory)
        if existing is not None:
            return existing
        stage = tempfile.mkdtemp(
            prefix=".spine-v2-stage-", dir=parent)
        for name in sorted(planned):
            path = os.path.join(stage, name)
            with open(path, "xb") as handle:
                handle.write(planned[name])
                handle.flush()
                os.fsync(handle.fileno())
        _fsync_directory(stage)
        if os.path.lexists(target_directory):
            raise ValueError(
                "spine publication target appeared during staging")
        os.rename(stage, target_directory)
        stage = None
        _fsync_directory(parent)
    finally:
        if stage is not None and os.path.isdir(stage):
            for name in os.listdir(stage):
                os.unlink(os.path.join(stage, name))
            os.rmdir(stage)
        if os.path.exists(lock_path):
            os.unlink(lock_path)
            _fsync_directory(parent)
    return {
        "planned": len(planned),
        "published": len(planned),
        "idempotent": 0,
    }


def _validate_evidence_reference(reference):
    if not isinstance(reference, dict) or set(reference) != {
            "path", "sha256", "profile", "outcome"}:
        raise ValueError("invalid evidence reference shape")
    if (
            not isinstance(reference["path"], str) or
            not _SAFE_PATH.fullmatch(reference["path"]) or
            not _SHA256.fullmatch(str(reference["sha256"])) or
            not isinstance(reference["profile"], str) or
            not reference["profile"] or
            not isinstance(reference["outcome"], str) or
            not reference["outcome"]):
        raise ValueError("invalid evidence reference")


def canonical_event_body(body):
    required = {
        "schema", "subject_id", "subject_payload_sha256",
        "evidence_validity", "reason_code", "evidence",
    }
    if (
            not isinstance(body, dict) or
            set(body) != required or
            body.get("schema") != EVENT_BODY_SCHEMA or
            not isinstance(body.get("subject_id"), str) or
            not body["subject_id"] or
            not _SHA256.fullmatch(
                str(body.get("subject_payload_sha256"))) or
            body.get("evidence_validity") not in {
                "UNDER_REVIEW", "INVALIDATED", "VALID"} or
            not isinstance(body.get("reason_code"), str) or
            not body["reason_code"] or
            not isinstance(body.get("evidence"), list) or
            not body["evidence"]):
        raise ValueError("invalid evidence-validity event body")
    evidence = []
    for reference in body["evidence"]:
        _validate_evidence_reference(reference)
        evidence.append(dict(reference))
    evidence.sort(key=lambda reference: (
        reference["path"],
        reference["sha256"],
        reference["profile"],
        reference["outcome"],
    ))
    if len({
            CI.canonical_json(reference)
            for reference in evidence}) != len(evidence):
        raise ValueError("evidence-validity references are duplicated")
    canonical = dict(body)
    canonical["evidence"] = evidence
    CI.canonical_bytes(canonical)
    return canonical


def validate_event_body(body):
    if canonical_event_body(body) != body:
        raise ValueError(
            "evidence-validity event body is not canonically ordered")
    return body


def mint_validity_event(body, seq):
    if not _is_int(seq) or seq <= 0:
        raise ValueError("evidence-validity event sequence is invalid")
    identity = CI.mint_identity(
        EVENT_DOMAIN, "EV", canonical_event_body(body))
    return {
        "schema": EVENT_SCHEMA,
        "event_id": identity["id"],
        "seq": seq,
        "canonical_identity": identity,
    }


def validate_validity_event(event, expected_seq=None):
    if (
            not isinstance(event, dict) or
            set(event) != {
                "schema", "event_id", "seq", "canonical_identity"} or
            event.get("schema") != EVENT_SCHEMA):
        raise ValueError("invalid evidence-validity event document")
    if (
            not _is_int(event["seq"]) or
            event["seq"] <= 0 or
            (expected_seq is not None and event["seq"] != expected_seq)):
        raise ValueError(
            "evidence-validity event sequence is not contiguous")
    identity = event["canonical_identity"]
    CI.validate_identity(
        identity,
        expected_domain=EVENT_DOMAIN,
        expected_namespace="EV")
    if (
            not _EVENT_ID.fullmatch(identity["id"]) or
            event["event_id"] != identity["id"]):
        raise ValueError("event full address does not bind its identity")
    validate_event_body(identity["payload"])
    return event


def publish_validity_event_log(
        events, target_path, quarantine_directory=None):
    """Publish a complete contiguous event log without overwrite."""
    events = list(events)
    target_path = os.path.abspath(target_path)
    if quarantine_directory is None:
        quarantine_directory = os.path.join(
            os.path.dirname(target_path),
            "identity-collision-quarantine")
    by_id = {}
    subject_payloads = {}
    for index, event in enumerate(events, start=1):
        validate_validity_event(event, expected_seq=index)
        address = event["event_id"]
        document = _exact_document_bytes(event)
        previous = by_id.setdefault(address, event)
        if previous is not event:
            previous_document = _exact_document_bytes(previous)
            try:
                CI.compare_identity_for_write(
                    previous["canonical_identity"],
                    event["canonical_identity"])
            except CI.IdentityCollisionError:
                _quarantine(
                    quarantine_directory,
                    address,
                    "within-log full event identity has different "
                    "scientific bodies",
                    [
                        ("incoming-first", previous_document),
                        ("incoming-second", document),
                    ])
            raise ValueError(
                "one scientific validity event occurs at multiple "
                "sequence positions")
        body = event["canonical_identity"]["payload"]
        subject = body["subject_id"]
        payload = body["subject_payload_sha256"]
        prior = subject_payloads.setdefault(subject, payload)
        if prior != payload:
            raise ValueError(
                "one validity subject has multiple payload identities")
    raw = b"".join(
        _exact_document_bytes(event) + b"\n"
        for event in events)
    if os.path.exists(target_path):
        existing = open(target_path, "rb").read()
        if existing != raw:
            _quarantine(
                quarantine_directory,
                os.path.basename(target_path),
                "existing full-identity validity log differs",
                [("existing", existing), ("incoming", raw)])
        return {
            "events": len(events),
            "published": False,
            "idempotent": True,
        }
    os.makedirs(os.path.dirname(target_path), exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".validity-v2-", dir=os.path.dirname(target_path))
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        try:
            os.link(temporary, target_path)
        except FileExistsError:
            existing = open(target_path, "rb").read()
            if existing != raw:
                _quarantine(
                    quarantine_directory,
                    os.path.basename(target_path),
                    "concurrent full-identity validity log differs",
                    [("existing", existing), ("incoming", raw)])
            return {
                "events": len(events),
                "published": False,
                "idempotent": True,
            }
        _fsync_directory(os.path.dirname(target_path))
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return {
        "events": len(events),
        "published": True,
        "idempotent": False,
    }


def canonical_identity_reference(identity):
    """Embed one complete expected identity envelope in a typed reference."""
    CI.validate_identity(identity)
    canonical = CI.loads_exact_json(CI.canonical_json(identity))
    return {
        "schema": IDENTITY_REFERENCE_SCHEMA,
        "id": canonical["id"],
        "canonical_identity": canonical,
    }


def validate_identity_reference(
        reference, resolver=None, *,
        expected_domain=None, expected_namespace=None):
    if (
            not isinstance(reference, dict) or
            set(reference) != {
                "schema", "id", "canonical_identity"} or
            reference.get("schema") != IDENTITY_REFERENCE_SCHEMA or
            not isinstance(reference.get("id"), str)):
        raise ValueError("invalid canonical identity reference")
    identity = reference["canonical_identity"]
    CI.validate_identity(
        identity,
        expected_domain=expected_domain,
        expected_namespace=expected_namespace)
    if reference["id"] != identity["id"]:
        raise ValueError("identity reference address/envelope mismatch")
    if resolver is None:
        return reference
    try:
        resolved = (
            resolver(reference["id"])
            if callable(resolver)
            else resolver[reference["id"]])
    except (KeyError, TypeError):
        raise ValueError(
            "identity reference does not resolve in the closed registry")
    if not CI.compare_identity_for_write(identity, resolved):
        raise ValueError(
            "resolved identity differs from the expected envelope")
    return reference


def canonical_event_body_v3(body):
    """Canonical event body with an exact subject envelope, never a hash pair."""
    required = {
        "schema", "subject", "evidence_validity",
        "reason_code", "evidence",
    }
    if (
            not isinstance(body, dict) or
            set(body) != required or
            body.get("schema") != EVENT_V3_BODY_SCHEMA or
            body.get("evidence_validity") not in {
                "UNDER_REVIEW", "INVALIDATED", "VALID"} or
            not isinstance(body.get("reason_code"), str) or
            not body["reason_code"] or
            not isinstance(body.get("evidence"), list) or
            not body["evidence"]):
        raise ValueError("invalid v3 evidence-validity event body")
    validate_identity_reference(body["subject"])
    evidence = []
    for reference in body["evidence"]:
        _validate_evidence_reference(reference)
        evidence.append(dict(reference))
    evidence.sort(key=lambda reference: (
        reference["path"],
        reference["sha256"],
        reference["profile"],
        reference["outcome"],
    ))
    if len({
            CI.canonical_json(reference)
            for reference in evidence}) != len(evidence):
        raise ValueError("evidence-validity references are duplicated")
    canonical = dict(body)
    canonical["subject"] = canonical_identity_reference(
        body["subject"]["canonical_identity"])
    canonical["evidence"] = evidence
    CI.canonical_bytes(canonical)
    return canonical


def _validate_loaded_evidence(
        reference, artifact_loader, evidence_validators):
    if not callable(artifact_loader):
        raise ValueError(
            "v3 event consumer requires an evidence artifact loader")
    if (
            not isinstance(evidence_validators, dict) or
            reference["profile"] not in evidence_validators or
            not callable(evidence_validators[reference["profile"]])):
        raise ValueError(
            "v3 event evidence profile lacks a released validator")
    try:
        raw = artifact_loader(reference["path"])
    except (KeyError, OSError):
        raise ValueError("v3 event evidence artifact is absent")
    if not isinstance(raw, bytes):
        raise ValueError("v3 event evidence loader did not return bytes")
    if hashlib.sha256(raw).hexdigest() != reference["sha256"]:
        raise ValueError("v3 event evidence artifact bytes changed")
    replay = evidence_validators[reference["profile"]](raw)
    expected = {
        "profile": reference["profile"],
        "outcome": reference["outcome"],
    }
    if replay != expected:
        raise ValueError(
            "v3 event evidence replay does not establish the cited outcome")


def validate_event_body_v3(
        body, *, subject_resolver,
        evidence_artifact_loader, evidence_validators):
    if canonical_event_body_v3(body) != body:
        raise ValueError(
            "v3 evidence-validity event body is not canonically ordered")
    validate_identity_reference(
        body["subject"], resolver=subject_resolver)
    for reference in body["evidence"]:
        _validate_loaded_evidence(
            reference,
            evidence_artifact_loader,
            evidence_validators)
    return body


def mint_validity_event_v3(body, seq):
    if not _is_int(seq) or seq <= 0:
        raise ValueError("v3 evidence-validity event sequence is invalid")
    identity = IDR.mint_registered_identity(
        _IDENTITY_DOMAIN_REGISTRY,
        _EVENT_V3_PROFILE,
        canonical_event_body_v3(body),
        expected_registry_sha256=
            IDENTITY_DOMAIN_REGISTRY_SHA256)
    return {
        "schema": EVENT_V3_SCHEMA,
        "event_id": identity["id"],
        "seq": seq,
        "canonical_identity": identity,
    }


def validate_validity_event_v3(
        event, expected_seq=None, *,
        subject_resolver,
        evidence_artifact_loader, evidence_validators):
    if (
            not isinstance(event, dict) or
            set(event) != {
                "schema", "event_id", "seq", "canonical_identity"} or
            event.get("schema") != EVENT_V3_SCHEMA):
        raise ValueError("invalid v3 evidence-validity event document")
    if (
            not _is_int(event["seq"]) or
            event["seq"] <= 0 or
            (expected_seq is not None and event["seq"] != expected_seq)):
        raise ValueError(
            "v3 evidence-validity event sequence is not contiguous")
    identity = event["canonical_identity"]
    IDR.validate_registered_identity(
        _IDENTITY_DOMAIN_REGISTRY,
        _EVENT_V3_PROFILE,
        identity,
        expected_registry_sha256=
            IDENTITY_DOMAIN_REGISTRY_SHA256)
    if (
            not _EVENT_ID.fullmatch(identity["id"]) or
            event["event_id"] != identity["id"]):
        raise ValueError("v3 event full address does not bind its identity")
    validate_event_body_v3(
        identity["payload"],
        subject_resolver=subject_resolver,
        evidence_artifact_loader=evidence_artifact_loader,
        evidence_validators=evidence_validators)
    return event


def publish_validity_event_log_v3(
        events, target_path, quarantine_directory=None, *,
        subject_resolver,
        evidence_artifact_loader, evidence_validators):
    """Publish a complete v3 log only after subject and evidence replay."""
    events = list(events)
    target_path = os.path.abspath(target_path)
    if quarantine_directory is None:
        quarantine_directory = os.path.join(
            os.path.dirname(target_path),
            "identity-collision-quarantine")
    by_id = {}
    subjects = {}
    for index, event in enumerate(events, start=1):
        validate_validity_event_v3(
            event,
            expected_seq=index,
            subject_resolver=subject_resolver,
            evidence_artifact_loader=evidence_artifact_loader,
            evidence_validators=evidence_validators)
        address = event["event_id"]
        document = _exact_document_bytes(event)
        previous = by_id.setdefault(address, event)
        if previous is not event:
            previous_document = _exact_document_bytes(previous)
            try:
                CI.compare_identity_for_write(
                    previous["canonical_identity"],
                    event["canonical_identity"])
            except CI.IdentityCollisionError:
                _quarantine(
                    quarantine_directory,
                    address,
                    "within-log v3 event identity has different bodies",
                    [
                        ("incoming-first", previous_document),
                        ("incoming-second", document),
                    ])
            raise ValueError(
                "one v3 scientific validity event occurs at multiple "
                "sequence positions")
        subject = event["canonical_identity"]["payload"]["subject"][
            "canonical_identity"]
        if subject["id"] in subjects:
            prior = subjects[subject["id"]]
            try:
                same = CI.compare_identity_for_write(prior, subject)
            except CI.IdentityCollisionError:
                _quarantine(
                    quarantine_directory,
                    subject["id"],
                    "one v3 validity subject address has different envelopes",
                    [
                        ("subject-first", CI.canonical_bytes(prior)),
                        ("subject-second", CI.canonical_bytes(subject)),
                    ])
            if not same:
                raise ValueError(
                    "one v3 validity subject has multiple identities")
        else:
            subjects[subject["id"]] = subject
    raw = b"".join(
        _exact_document_bytes(event) + b"\n"
        for event in events)
    if os.path.exists(target_path):
        existing = open(target_path, "rb").read()
        if existing != raw:
            _quarantine(
                quarantine_directory,
                os.path.basename(target_path),
                "existing v3 validity log differs",
                [("existing", existing), ("incoming", raw)])
        return {
            "events": len(events),
            "published": False,
            "idempotent": True,
        }
    os.makedirs(os.path.dirname(target_path), exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".validity-v3-", dir=os.path.dirname(target_path))
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        try:
            os.link(temporary, target_path)
        except FileExistsError:
            existing = open(target_path, "rb").read()
            if existing != raw:
                _quarantine(
                    quarantine_directory,
                    os.path.basename(target_path),
                    "concurrent v3 validity log differs",
                    [("existing", existing), ("incoming", raw)])
            return {
                "events": len(events),
                "published": False,
                "idempotent": True,
            }
        _fsync_directory(os.path.dirname(target_path))
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return {
        "events": len(events),
        "published": True,
        "idempotent": False,
    }
