"""Canonical based-ring and scalar F/R SP2 identities for the live lane."""

from __future__ import annotations

import functools
import hashlib
import itertools
from pathlib import Path
import re

from autotqft.evidence import exact_json as CI


SPINE_KEY_SCHEMA = "spine-canonical-key@v3"
BASED_RING_KEY_SCHEMA = "based-ring-canonical-key@v1"
BASED_RING_CANONICALIZATION = "unit-duality-layout-lexmin@v1"
IDENTITY_DOMAIN_REGISTRY_SHA256 = (
    "59630fd7729056299c6cf48e0031178b"
    "5c5a1212344720b841e708db63d67439")
_PROTOTYPE = Path(__file__).resolve().parents[2]
_REGISTRY_PATH = _PROTOTYPE / "identity_domain_registry_proposal.json"
_SPINE_RULESETS = {
    "F": "equivalence@v1",
    "R": "equivalence@v1-joint-fr-gauge@2",
}
_BASED_RING_PROFILE = (
    "based_ring", BASED_RING_KEY_SCHEMA, BASED_RING_CANONICALIZATION)
_SPINE_PROFILES = {
    level: ("categorical_spine", SPINE_KEY_SCHEMA, ruleset)
    for level, ruleset in _SPINE_RULESETS.items()
}
_SPINE_ID = re.compile(r"^SP2-sha256-[0-9a-f]{64}$")
_BASED_RING_ID = re.compile(r"^BR2-sha256-[0-9a-f]{64}$")


@functools.lru_cache(maxsize=1)
def _registry():
    raw = _REGISTRY_PATH.read_bytes()
    if hashlib.sha256(raw).hexdigest() != IDENTITY_DOMAIN_REGISTRY_SHA256:
        raise ValueError("identity-domain registry differs from its bound bytes")
    document = CI.loads_exact_json(raw.decode("utf-8"))
    if (
            raw != CI.canonical_bytes(document) + b"\n" or
            document.get("schema") != "identity-domain-registry@v1" or
            document.get("activation") != "proposal-only" or
            not isinstance(document.get("entries"), list)):
        raise ValueError("identity-domain registry contract changed")
    return document


def _entry(profile):
    object_kind, identity_profile, ruleset = profile
    matches = [
        row for row in _registry()["entries"]
        if (
            row.get("object_kind") == object_kind and
            row.get("identity_profile") == identity_profile and
            row.get("equivalence_ruleset") == ruleset and
            row.get("canonicalizer") == CI.CANONICALIZER and
            row.get("digest_algorithm") == CI.DIGEST_ALGORITHM and
            row.get("value_language") == "autotqft-exact-json-values@v1")
    ]
    if len(matches) != 1:
        raise ValueError("identity profile does not resolve exactly once")
    return matches[0]


def _mint(profile, payload):
    entry = _entry(profile)
    return CI.mint_identity(entry["domain"], entry["namespace"], payload)


def _validate_registered(identity, profile):
    entry = _entry(profile)
    CI.validate_identity(
        identity, expected_domain=entry["domain"],
        expected_namespace=entry["namespace"])
    return identity


def _canonical_signature(signature, field):
    if not isinstance(signature, str):
        raise ValueError(field + " must be exact canonical JSON text")
    parsed = CI.loads_exact_json(signature)
    if CI.canonical_json(parsed) != signature:
        raise ValueError(field + " is not canonical exact JSON text")
    return signature


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _canonical_based_ring_uncached(labels, unit, fusion_tensor):
    """Minimize the fusion tensor over unit/duality-compatible relabelings."""
    if (
            not isinstance(labels, list) or not labels or
            any(not isinstance(label, str) or not label for label in labels) or
            len(set(labels)) != len(labels) or
            not isinstance(unit, str) or unit not in labels or
            not isinstance(fusion_tensor, list)):
        raise ValueError("invalid based-ring identity input")
    coefficients = {}
    for row in fusion_tensor:
        if (
                not isinstance(row, list) or len(row) != 4 or
                any(not isinstance(label, str) for label in row[:3]) or
                any(label not in labels for label in row[:3]) or
                not _is_int(row[3]) or row[3] <= 0):
            raise ValueError("based-ring identity requires positive sparse N")
        key = tuple(row[:3])
        if key in coefficients:
            raise ValueError("duplicate fusion coefficient in based-ring identity")
        coefficients[key] = row[3]
    for a in labels:
        for b in labels:
            expected = 1 if b == a else 0
            if (
                    coefficients.get((unit, a, b), 0) != expected or
                    coefficients.get((a, unit, b), 0) != expected):
                raise ValueError("fusion tensor does not have the declared unit")
    dual = {}
    for a in labels:
        partners = [
            b for b in labels if coefficients.get((a, b, unit), 0) == 1]
        if (
                len(partners) != 1 or
                any(coefficients.get((a, b, unit), 0) not in (0, 1)
                    for b in labels)):
            raise ValueError("fusion-unit pairing does not define a simple dual")
        dual[a] = partners[0]
    if dual.get(unit) != unit or any(dual.get(dual[a]) != a for a in labels):
        raise ValueError("fusion-unit pairing is not an involution")

    nonunit = [label for label in labels if label != unit]
    source_position = {label: index for index, label in enumerate(labels)}
    self_dual = [label for label in nonunit if dual[label] == label]
    dual_pairs = [
        (label, dual[label]) for label in nonunit
        if source_position[label] < source_position[dual[label]]]
    if len(self_dual) + 2 * len(dual_pairs) != len(nonunit):
        raise ValueError("dual-orbit partition is incomplete")

    rank = len(labels)
    target_self_dual = tuple(range(2, 2 + len(self_dual)))
    first_pair = 2 + len(self_dual)
    target_pairs = tuple(
        (first_pair + 2 * index, first_pair + 2 * index + 1)
        for index in range(len(dual_pairs)))
    best_vector = None
    best_inverse = None
    automorphism_order = 0
    for self_targets in itertools.permutations(target_self_dual):
        for pair_order in itertools.permutations(range(len(target_pairs))):
            for orientation in range(1 << len(dual_pairs)):
                source_to_target = {unit: 1}
                source_to_target.update(zip(self_dual, self_targets))
                for index, (left, right) in enumerate(dual_pairs):
                    target_left, target_right = target_pairs[pair_order[index]]
                    if (orientation >> index) & 1:
                        target_left, target_right = target_right, target_left
                    source_to_target[left] = target_left
                    source_to_target[right] = target_right
                if len(source_to_target) != rank:
                    raise AssertionError("based-ring relabeling is incomplete")
                inverse = [None] * (rank + 1)
                for source, target in source_to_target.items():
                    inverse[target] = source
                vector = tuple(
                    coefficients.get((inverse[a], inverse[b], inverse[c]), 0)
                    for a in range(2, rank + 1)
                    for b in range(2, rank + 1)
                    for c in range(2, rank + 1))
                if best_vector is None or vector < best_vector:
                    best_vector = vector
                    best_inverse = inverse
                    automorphism_order = 1
                elif vector == best_vector:
                    automorphism_order += 1
    if best_vector is None or best_inverse is None:
        raise AssertionError("based-ring canonicalization found no relabeling")
    source_to_canonical = {
        source: target for target, source in enumerate(best_inverse)
        if target and source is not None}
    canonical_rows = []
    for a in range(1, rank + 1):
        for b in range(1, rank + 1):
            for c in range(1, rank + 1):
                value = coefficients.get(
                    (best_inverse[a], best_inverse[b], best_inverse[c]), 0)
                if value:
                    canonical_rows.append([str(a), str(b), str(c), value])
    return {
        "schema": BASED_RING_KEY_SCHEMA,
        "canonicalization": BASED_RING_CANONICALIZATION,
        "rank": rank,
        "labels": [str(index) for index in range(1, rank + 1)],
        "unit": "1",
        "dual_pair_count": len(dual_pairs),
        "dual": [
            str(source_to_canonical[dual[best_inverse[target]]])
            for target in range(1, rank + 1)],
        "canonical_cell_vector": list(best_vector),
        "automorphism_order": automorphism_order,
        "N": canonical_rows,
    }


def _cache_key(labels, unit, fusion_tensor):
    if (
            not isinstance(labels, list) or
            any(not isinstance(label, str) for label in labels) or
            not isinstance(unit, str) or not isinstance(fusion_tensor, list)):
        return None
    rows = []
    for row in fusion_tensor:
        if (
                not isinstance(row, list) or len(row) != 4 or
                any(not isinstance(label, str) for label in row[:3]) or
                not _is_int(row[3])):
            return None
        rows.append(tuple(row))
    return tuple(labels), unit, tuple(rows)


@functools.lru_cache(maxsize=128)
def _canonical_based_ring_cached(key):
    labels, unit, rows = key
    return _canonical_based_ring_uncached(
        list(labels), unit, [list(row) for row in rows])


def canonical_based_ring(labels, unit, fusion_tensor):
    key = _cache_key(labels, unit, fusion_tensor)
    if key is None:
        return _canonical_based_ring_uncached(labels, unit, fusion_tensor)
    return CI.loads_exact_json(CI.canonical_json(
        _canonical_based_ring_cached(key)))


def mint_based_ring_identity(labels, unit, fusion_tensor):
    return _mint(
        _BASED_RING_PROFILE,
        canonical_based_ring(labels, unit, fusion_tensor))


def validate_based_ring_identity(identity):
    _validate_registered(identity, _BASED_RING_PROFILE)
    if not _BASED_RING_ID.fullmatch(identity["id"]):
        raise ValueError("based-ring identity does not use a full BR address")
    payload = identity["payload"]
    required = {
        "schema", "canonicalization", "rank", "labels", "unit",
        "dual_pair_count", "dual", "canonical_cell_vector",
        "automorphism_order", "N",
    }
    if (
            not isinstance(payload, dict) or set(payload) != required or
            payload.get("schema") != BASED_RING_KEY_SCHEMA or
            payload.get("canonicalization") != BASED_RING_CANONICALIZATION or
            canonical_based_ring(
                payload["labels"], payload["unit"], payload["N"]) != payload):
        raise ValueError("invalid canonical based-ring identity")
    return identity


def mint_spine_identity(
        level, labels, unit, fusion_tensor, *,
        canonical_f_orbit_signature=None,
        canonical_joint_fr_orbit_signature=None):
    if level not in _SPINE_PROFILES:
        raise ValueError("live scalar identity supports only F/R spines")
    payload = {
        "schema": SPINE_KEY_SCHEMA,
        "level": level,
        "based_ring_identity": mint_based_ring_identity(
            labels, unit, fusion_tensor),
        "canonical_f_orbit_signature": _canonical_signature(
            canonical_f_orbit_signature, "canonical_f_orbit_signature"),
    }
    if level == "R":
        payload["canonical_joint_fr_orbit_signature"] = _canonical_signature(
            canonical_joint_fr_orbit_signature,
            "canonical_joint_fr_orbit_signature")
    elif canonical_joint_fr_orbit_signature is not None:
        raise ValueError("F identity cannot carry a joint F/R signature")
    return _mint(_SPINE_PROFILES[level], payload)


def validate_spine_identity(identity, expected_level=None):
    CI.validate_identity(identity, expected_namespace="SP")
    if not _SPINE_ID.fullmatch(identity["id"]):
        raise ValueError("spine identity does not use a full SP address")
    payload = identity["payload"]
    if (
            not isinstance(payload, dict) or
            payload.get("schema") != SPINE_KEY_SCHEMA or
            payload.get("level") not in _SPINE_PROFILES):
        raise ValueError("invalid scalar spine identity")
    level = payload["level"]
    if expected_level is not None and level != expected_level:
        raise ValueError("spine identity level mismatch")
    _validate_registered(identity, _SPINE_PROFILES[level])
    required = {
        "schema", "level", "based_ring_identity",
        "canonical_f_orbit_signature"}
    if level == "R":
        required.add("canonical_joint_fr_orbit_signature")
    if set(payload) != required:
        raise ValueError("spine canonical-key payload shape is invalid")
    validate_based_ring_identity(payload["based_ring_identity"])
    _canonical_signature(
        payload["canonical_f_orbit_signature"],
        "canonical_f_orbit_signature")
    if level == "R":
        _canonical_signature(
            payload["canonical_joint_fr_orbit_signature"],
            "canonical_joint_fr_orbit_signature")
    return identity


def expected_f_parent_identity(r_identity):
    validate_spine_identity(r_identity, expected_level="R")
    payload = r_identity["payload"]
    return _mint(_SPINE_PROFILES["F"], {
        "schema": SPINE_KEY_SCHEMA,
        "level": "F",
        "based_ring_identity": payload["based_ring_identity"],
        "canonical_f_orbit_signature":
            payload["canonical_f_orbit_signature"],
    })
