"""Canonical based-ring and scalar F/R SP2 identities for the live lane."""

from __future__ import annotations

import functools
import hashlib
import itertools
from itertools import product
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


def _canonical_based_ring_exhaustive(labels, unit, fusion_tensor):
    """Reference: minimize the fusion tensor over every unit/duality-compatible relabeling.

    Retained verbatim for the control `spine_canonical_layout_test.py`; the
    live function `_canonical_based_ring_uncached` returns the same payload
    by an exact pruned search (decision 82 of the dsh integration).
    """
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


def _based_ring_layout_domain(labels, unit, fusion_tensor):
    """Validate the based ring and index it for the canonical layout search."""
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
    index_of = {label: index for index, label in enumerate(labels)}
    table = [[[0] * rank for _ in range(rank)] for _ in range(rank)]
    for (a, b, c), value in coefficients.items():
        table[index_of[a]][index_of[b]][index_of[c]] = value
    return {
        "labels": labels, "unit": index_of[unit], "rank": rank,
        "table": table, "dual": [index_of[dual[label]] for label in labels],
        "self_dual": [index_of[label] for label in self_dual],
        "pairs": [(index_of[left], index_of[right]) for left, right in dual_pairs],
        "coefficients": coefficients, "dual_labels": dual,
    }


def _based_ring_automorphisms(domain):
    """Every bijection of labels fixing the unit and preserving N, as image lists.

    Backtracking with forward propagation: the next source is one whose
    image is pinned by an assigned product when such a source exists, so a
    pointed ring costs about one node per automorphism.
    """
    rank, unit, table = domain["rank"], domain["unit"], domain["table"]
    labels = [index for index in range(rank) if index != unit]
    signature = {}
    for x in range(rank):
        signature[x] = (
            x == unit,
            tuple(sorted(table[x][b][c] for b in range(rank) for c in range(rank))),
            tuple(sorted(table[b][x][c] for b in range(rank) for c in range(rank))),
            tuple(sorted(table[b][c][x] for b in range(rank) for c in range(rank))),
        )
    image = [None] * rank
    image[unit] = unit
    used = [False] * rank
    used[unit] = True
    assigned = [unit]
    found = []

    def consistent(x, y):
        # every fusion cell that involves x together with assigned sources
        for a in assigned:
            ia = image[a]
            for b in assigned:
                ib = image[b]
                if (table[a][b][x] != table[ia][ib][y] or
                        table[a][x][b] != table[ia][y][ib] or
                        table[x][a][b] != table[y][ia][ib]):
                    return False
            if (table[a][x][x] != table[ia][y][y] or
                    table[x][a][x] != table[y][ia][y] or
                    table[x][x][a] != table[y][y][ia]):
                return False
        return table[x][x][x] == table[y][y][y]

    def next_source():
        remaining = [x for x in labels if image[x] is None]
        for a in assigned:
            for b in assigned:
                for x in remaining:
                    if table[a][b][x] > 0:
                        return x
        return remaining[0]

    def visit():
        if len(assigned) == rank:
            found.append(tuple(image))
            return
        x = next_source()
        for y in range(rank):
            if used[y] or signature[y] != signature[x] or not consistent(x, y):
                continue
            image[x] = y
            used[y] = True
            assigned.append(x)
            visit()
            assigned.pop()
            used[y] = False
            image[x] = None

    visit()
    return found


class _LayoutSearch:
    """Exact lexicographic-minimum canonical layout with stabilizer-orbit and bound pruning."""

    def __init__(self, domain, automorphisms):
        self.rank = domain["rank"]
        self.unit = domain["unit"]
        self.table = domain["table"]
        self.dual = domain["dual"]
        self.automorphisms = automorphisms
        rank = self.rank
        self_dual = domain["self_dual"]
        pairs = domain["pairs"]
        pair_sources = [x for left, right in pairs for x in (left, right)]
        first_pair = 2 + len(self_dual)
        # owner[t]: the position whose choice determines position t (t itself, or its pair-left)
        self.owner = {1: 1}
        self.kind = {}
        for t in range(2, 2 + len(self_dual)):
            self.owner[t] = t
            self.kind[t] = "self"
        for index in range(len(pairs)):
            left = first_pair + 2 * index
            self.owner[left] = left
            self.owner[left + 1] = left
            self.kind[left] = "pair"
        self.positions = [t for t in range(2, rank + 1) if self.owner[t] == t]
        self.initial_domain = {
            t: set(self_dual) if self.kind[t] == "self" else set(pair_sources)
            for t in self.positions}
        self.cells = [
            (a, b, c)
            for a in range(2, rank + 1) for b in range(2, rank + 1) for c in range(2, rank + 1)]
        self.cell_index = {cell: k for k, cell in enumerate(self.cells)}
        self.inverse = [None] * (rank + 1)
        self.inverse[1] = self.unit
        self.best_vector = None
        self.best_inverse = None
        self.best_count = 0
        self.nodes = 0

    def source_at(self, t, x):
        return x if self.owner[t] == t else self.dual[x]

    def cell_value(self, a, b, c):
        return self.table[self.inverse[a]][self.inverse[b]][self.inverse[c]]

    def scan(self, domains):
        """Compare the determined prefix with the best vector, tightening domains of single free positions.

        Returns ('prune', None) when this subtree cannot reach the best
        vector, ('better', None) when it is already strictly smaller,
        ('equal', None) when every cell is determined and equal, and
        ('unknown', free) otherwise, where `free` names the unassigned
        owner positions of the first cell the scan could not settle (the
        search branches on the smallest of them, so the bound keeps biting).
        """
        best = self.best_vector
        inverse = self.inverse
        table = self.table
        owner = self.owner
        dual = self.dual
        for k, (a, b, c) in enumerate(self.cells):
            ia, ib, ic = inverse[a], inverse[b], inverse[c]
            beta = best[k]
            if ia is not None and ib is not None and ic is not None:
                value = table[ia][ib][ic]
                if value < beta:
                    return "better", None
                if value > beta:
                    return "prune", None
                continue
            free = {owner[t] for t, i in ((a, ia), (b, ib), (c, ic)) if i is None}
            if len(free) != 1:
                return "unknown", free
            q = free.pop()
            admissible = set()
            strictly = False
            for x in domains[q]:
                sa = ia if ia is not None else (x if owner[a] == a else dual[x])
                sb = ib if ib is not None else (x if owner[b] == b else dual[x])
                sc = ic if ic is not None else (x if owner[c] == c else dual[x])
                value = table[sa][sb][sc]
                if value < beta:
                    strictly = True
                    admissible.add(x)
                elif value == beta:
                    admissible.add(x)
            if not admissible:
                return "prune", None
            domains[q] = admissible
            if strictly:
                return "unknown", {q}
        return "equal", None

    def placeable(self, remaining, domains):
        """Every unassigned source still has a position it may occupy (a domain restriction can strand one)."""
        assigned = {source for source in self.inverse[1:] if source is not None}
        reachable = set()
        for position in remaining:
            for x in domains[position]:
                reachable.add(x)
                reachable.add(self.dual[x])
        return all(source in reachable for source in range(self.rank) if source not in assigned)

    def newly_determined(self, t, x):
        """Values of the cells that become determined by assigning x at t, in vector order."""
        inverse = self.inverse
        table = self.table
        chosen = {t: x}
        if self.kind[t] == "pair":
            chosen[t + 1] = self.dual[x]
        values = []
        for a, b, c in self.cells:
            if a not in chosen and b not in chosen and c not in chosen:
                continue
            ia = chosen.get(a, inverse[a])
            ib = chosen.get(b, inverse[b])
            ic = chosen.get(c, inverse[c])
            if ia is None or ib is None or ic is None:
                continue
            values.append(table[ia][ib][ic])
        return tuple(values)

    def orbits(self, stabilizer, candidates):
        seen = set()
        representatives = []
        for x in sorted(candidates):
            if x in seen:
                continue
            orbit = {g[x] for g in stabilizer} & candidates
            seen |= orbit
            representatives.append((min(orbit), len(orbit)))
        return representatives

    def search(self, remaining, domains, stabilizer, weight, branch=None):
        self.nodes += 1
        if not remaining:
            vector = tuple(self.cell_value(a, b, c) for a, b, c in self.cells)
            if self.best_vector is None or vector < self.best_vector:
                self.best_vector = vector
                self.best_inverse = list(self.inverse)
                self.best_count = weight
            elif vector == self.best_vector:
                self.best_count += weight
            return
        t = min(remaining) if branch is None else branch
        candidates = set(domains[t])
        representatives = self.orbits(stabilizer, candidates)
        ordered = sorted(
            representatives, key=lambda item: (self.newly_determined(t, item[0]), item[0]))
        partner = t + 1 if self.kind[t] == "pair" else None
        rest = remaining - {t}
        for x, orbit_size in ordered:
            self.inverse[t] = x
            if partner is not None:
                self.inverse[partner] = self.dual[x]
            child = {position: domains[position] - {x, self.dual[x]} for position in rest}
            next_branch = None
            if self.best_vector is not None:
                verdict, free = self.scan(child)
                if verdict == "prune" or not self.placeable(rest, child):
                    self.inverse[t] = None
                    if partner is not None:
                        self.inverse[partner] = None
                    continue
                if verdict == "unknown":
                    next_branch = min(free)
            substabilizer = [g for g in stabilizer if g[x] == x]
            self.search(rest, child, substabilizer, weight * orbit_size, next_branch)
            self.inverse[t] = None
            if partner is not None:
                self.inverse[partner] = None


def _canonical_based_ring_uncached(labels, unit, fusion_tensor):
    """Minimize the fusion tensor over unit/duality-compatible relabelings.

    The same lexicographic minimum as `_canonical_based_ring_exhaustive`,
    found by a depth-first search over canonical positions that explores
    one representative per orbit of the pointwise stabilizer of the partial
    assignment and prunes against the best vector by the cells it already
    determines (a cell with one free position tightens that position's
    domain).  `automorphism_order` is the order of the automorphism group,
    which equals the number of minimizing relabelings; the orbit-weighted
    count of the search must agree or the layout is refused.
    """
    domain = _based_ring_layout_domain(labels, unit, fusion_tensor)
    automorphisms = _based_ring_automorphisms(domain)
    search = _LayoutSearch(domain, automorphisms)
    search.search(frozenset(search.positions), dict(search.initial_domain), automorphisms, 1)
    if search.best_vector is None or search.best_inverse is None:
        raise AssertionError("based-ring canonicalization found no relabeling")
    if search.best_count != len(automorphisms):
        raise AssertionError(
            "based-ring canonicalization minimizer count disagrees with the automorphism group order")
    rank = domain["rank"]
    inverse = [None] + [labels[index] for index in search.best_inverse[1:]]
    coefficients = domain["coefficients"]
    dual_labels = domain["dual_labels"]
    source_to_canonical = {
        source: target for target, source in enumerate(inverse)
        if target and source is not None}
    canonical_rows = []
    for a in range(1, rank + 1):
        for b in range(1, rank + 1):
            for c in range(1, rank + 1):
                value = coefficients.get((inverse[a], inverse[b], inverse[c]), 0)
                if value:
                    canonical_rows.append([str(a), str(b), str(c), value])
    return {
        "schema": BASED_RING_KEY_SCHEMA,
        "canonicalization": BASED_RING_CANONICALIZATION,
        "rank": rank,
        "labels": [str(index) for index in range(1, rank + 1)],
        "unit": "1",
        "dual_pair_count": len(domain["pairs"]),
        "dual": [
            str(source_to_canonical[dual_labels[inverse[target]]])
            for target in range(1, rank + 1)],
        "canonical_cell_vector": list(search.best_vector),
        "automorphism_order": len(automorphisms),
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


def generated_subring(seed, unit, dual, supports):
    """Least dual/product-closed set containing seed in a validated based ring."""
    current = set(seed) | {unit}
    pending, processed = list(current), set()
    while pending:
        a = pending.pop()
        added = {dual[a]} | set(supports[a, a])
        for b in processed:
            added.update(supports[a, b], supports[b, a])
        processed.add(a)
        added.difference_update(current)
        current.update(added)
        pending.extend(added)
    # Each final ordered product is visited exactly once, when its later
    # endpoint is processed. Both orientations are required without commutativity.
    return frozenset(current)


def fusion_subrings(labels, unit, dual, supports):
    """All closed sets, in rank/basis order; input must be a validated based ring.

    Every subring is generated by its simples. Adjoining those simples never
    leaves it, by monotonicity of closure, so this traverses every subring
    without enumerating nonclosed subsets or repeated generator descriptions.
    """
    trivial = frozenset({unit})
    subrings, seen = [trivial], {trivial}
    for subset in subrings:
        for label in labels:
            if label not in subset:
                generated = generated_subring(subset | {label}, unit, dual, supports)
                if generated not in seen:
                    seen.add(generated)
                    subrings.append(generated)
    return sorted(subrings, key=lambda subset: (
        len(subset), tuple(i for i, label in enumerate(labels) if label in subset)))


class BasedRingExactStructureRejected(ValueError):
    """Raised when an input or claimed exact derivation fails closed."""


def adjoint_subring(subring, labels, unit, dual, supports):
    """Least adjoint subring inside an already verified based ring."""
    seed = {unit}
    for label in subring:
        seed.update(supports[label, dual[label]])
    result = generated_subring(seed, unit, dual, supports)
    if not result <= subring:
        raise AssertionError("adjoint closure escaped its parent subring")
    return result


def _left_adjoint_components(labels, unit, adjoint, supports, position):
    neighbours = {label: {label} for label in labels}
    for a in adjoint:
        for b in labels:
            for c in supports[a, b]:
                neighbours[b].add(c)
                neighbours[c].add(b)
    components = []
    remaining = set(labels)
    while remaining:
        start = min(remaining, key=position.__getitem__)
        pending = [start]
        component = set()
        while pending:
            label = pending.pop()
            if label in component:
                continue
            component.add(label)
            pending.extend(neighbours[label] - component)
        remaining.difference_update(component)
        components.append(frozenset(component))
    components.sort(key=lambda component: (
        0 if unit in component else 1,
        min(position[label] for label in component)))
    return components


def universal_grading(labels, unit, dual, supports, adjoint, position):
    """Complete grading from validated N and its computed adjoint subring."""
    # scientific-ref: EGNO_based_ring_adjoint_universal_grading@tensor_categories_2015_section_3_6
    components = _left_adjoint_components(
        labels, unit, adjoint, supports, position)
    component_of = {
        label: index for index, component in enumerate(components)
        for label in component
    }
    if components[component_of[unit]] != adjoint:
        raise BasedRingExactStructureRejected(
            "adjoint subring is not the neutral indecomposable component")
    if component_of[unit] != 0:
        raise AssertionError("neutral component is not first")
    table = []
    for left in components:
        row = []
        for right in components:
            targets = {
                component_of[c]
                for a in left for b in right for c in supports[a, b]
            }
            if len(targets) != 1:
                raise BasedRingExactStructureRejected(
                    "adjoint components do not define one exact product")
            row.append(targets.pop())
        table.append(row)
    order = len(components)
    if table[0] != list(range(order)) or any(
            table[index][0] != index for index in range(order)):
        raise BasedRingExactStructureRejected(
            "universal grading table has no two-sided identity")
    for a, b, c in product(range(order), repeat=3):
        if table[table[a][b]][c] != table[a][table[b][c]]:
            raise BasedRingExactStructureRejected(
                "universal grading table is not associative")
    inverses = []
    for index, component in enumerate(components):
        candidates = [
            other for other in range(order)
            if table[index][other] == 0 and table[other][index] == 0]
        if len(candidates) != 1:
            raise BasedRingExactStructureRejected(
                "universal grading component has no unique inverse")
        inverse = candidates[0]
        if {
                component_of[dual[label]] for label in component
        } != {inverse}:
            raise BasedRingExactStructureRejected(
                "component inverse disagrees with based-ring duality")
        inverses.append(inverse)
    degree_names = [str(index + 1) for index in range(order)]
    return {
        "components": [
            {
                "degree": degree_names[index],
                "basis_labels": [label for label in labels if label in component],
            }
            for index, component in enumerate(components)
        ],
        "degree_by_basis_label": [
            [label, degree_names[component_of[label]]] for label in labels
        ],
        "multiplication_table": [
            [degree_names[target] for target in row] for row in table
        ],
        "inverse_by_degree": [
            [degree_names[index], degree_names[inverse]]
            for index, inverse in enumerate(inverses)
        ],
        "faithful": True,
        "neutral_component_equals_adjoint_subring": True,
    }


def _fusion_products(parent):
    labels, unit, rows = parent["labels"], parent["unit"], parent["N"]
    if (type(labels) is not list or not labels or
            any(type(a) is not str or not a for a in labels) or
            len(set(labels)) != len(labels) or unit not in labels or type(rows) is not list):
        raise ValueError("fusion structure needs distinct labels and a unit")
    label_set = set(labels)
    products, seen = {}, set()
    for row in rows:
        if (type(row) is not list or len(row) != 4 or
                any(type(a) is not str or a not in label_set for a in row[:3]) or
                type(row[3]) is not int or row[3] < 0 or tuple(row[:3]) in seen):
            raise ValueError("fusion structure needs aggregated nonnegative integer N")
        a, b, c, n = row
        seen.add((a, b, c))
        if n:
            products.setdefault((a, b), {})[c] = n
    return labels, unit, products


def fusion_grading(parent):
    """N-only adjoint/universal-grading query for separately verified categories.

    Derive only the requested structure, not the full subring census or upper
    central series. The shared primary algorithm has an independent finite
    replay. This query checks its N shape, unit, duals and resulting group;
    ambient based-ring/category validity remains a separate premise.
    """
    labels, unit, products = _fusion_products(parent)
    if any(products.get((unit, a)) != {a: 1} or products.get((a, unit)) != {a: 1}
           for a in labels):
        raise ValueError("fusion grading requires the declared two-sided unit")
    dual = {}
    for a in labels:
        left = [b for b in labels if products.get((a, b), {}).get(unit, 0)]
        right = [b for b in labels if products.get((b, a), {}).get(unit, 0)]
        if (len(left) != 1 or left != right or
                products[a, left[0]][unit] != 1 or products[left[0], a][unit] != 1):
            raise ValueError("fusion grading requires a unique two-sided simple dual")
        dual[a] = left[0]
    if any(dual[dual[a]] != a for a in labels):
        raise ValueError("fusion grading requires involutive duality")
    supports = {(a, b): set(products.get((a, b), ())) for a in labels for b in labels}
    if any(not support for support in supports.values()):
        raise ValueError("fusion grading requires every simple tensor product")
    adjoint = adjoint_subring(frozenset(labels), labels, unit, dual, supports)
    return {
        "adjoint_simple_labels": [a for a in labels if a in adjoint],
        "universal_grading": universal_grading(
            labels, unit, dual, supports, adjoint,
            {label: index for index, label in enumerate(labels)}),
        "scope": "complete N-derived adjoint and universal grading conditional on separately verified category validity; no F/R, physical symmetry action, construction-group identification or validity proof; nonneutral components need not be fusion subcategories",
    }


def invertible_fusion_group(parent):
    # scientific-ref:EGNO_invertible_objects@tensor_categories_2015_section_2_11
    """Derive the complete labelled invertible group from exact N, not a name.

    X is invertible iff X*Y = Y*X = unit with coefficient one and no other
    summands. Check the resulting full group table, including associativity.
    Category validity remains a separate premise; this N-only query neither
    reads F/R nor assigns a construction group or a physical symmetry action.
    """
    labels, unit, products = _fusion_products(parent)
    inverses = {}
    for (a, b), outputs in products.items():
        if outputs == {unit: 1} and products.get((b, a)) == {unit: 1}:
            if a in inverses:
                raise ValueError("invertible group has nonunique inverses")
            inverses[a] = b
    elements = [a for a in labels if a in inverses]
    if unit not in inverses:
        raise ValueError("invertible group is missing its unit")
    table = {}
    for a in elements:
        for b in elements:
            outputs = products.get((a, b), {})
            if len(outputs) != 1 or next(iter(outputs.values())) != 1 or next(iter(outputs)) not in inverses:
                raise ValueError("invertible group is not closed with single simple products")
            table[a, b] = next(iter(outputs))
    if any(table[unit, a] != a or table[a, unit] != a for a in elements):
        raise ValueError("invertible group has an invalid unit law")
    if any(table[table[a, b], c] != table[a, table[b, c]]
           for a in elements for b in elements for c in elements):
        raise ValueError("invertible group is not associative")
    return {
        "simple_labels": elements, "unit": unit,
        "multiplication_table": [[a, b, table[a, b]] for a in elements for b in elements],
        "inverses": {a: inverses[a] for a in elements},
        "abelian": all(table[a, b] == table[b, a] for a in elements for b in elements),
        "scope": "complete labelled invertible fusion group conditional on separately verified category validity; no construction-group identification, F/R, grading or physical symmetry claim",
    }
