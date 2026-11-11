"""Exact category identities and conditional structure, not validity proofs."""

from __future__ import annotations

import functools
from collections import Counter
from itertools import product
import re

from sympy.combinatorics import Permutation, PermutationGroup
from jsonschema import ValidationError

from autotqft.evidence import category_contract as CONTRACT, exact_json as CI


SPINE_KEY_SCHEMA = "spine-canonical-key@v3"
BASED_RING_KEY_SCHEMA = "based-ring-canonical-key@v1"
BASED_RING_CANONICALIZATION = "unit-duality-layout-lexmin@v1"
# These are the existing stored identity domains, not a hash of an unrelated
# capability registry. Their payloads and resulting database addresses stay unchanged.
_BASED_RING_DOMAIN = "autotqft.based-ring@isomorphism-v1"
_SPINE_DOMAINS = {
    "NOCAT": "autotqft.spine.nocat@autotqft-rules-0.2",
    "F": "autotqft.spine.f@equivalence-v1",
    "R": "autotqft.spine.r@equivalence-v1-joint-fr-gauge-2",
}
_SPINE_ID = re.compile(r"^SP2-sha256-[0-9a-f]{64}$")
_BASED_RING_ID = re.compile(r"^BR2-sha256-[0-9a-f]{64}$")


def _canonical_signature(signature, field):
    if not isinstance(signature, str):
        raise ValueError(field + " must be exact canonical JSON text")
    parsed = CI.loads_exact_json(signature)
    if CI.canonical_json(parsed) != signature:
        raise ValueError(field + " is not canonical exact JSON text")
    return signature


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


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


def abelian_automorphisms(orders):
    """Every product-cyclic group automorphism, in first-factor-fastest order.

    An image killed by the factor order extends uniquely to a homomorphism
    from that factor. It is an automorphism exactly when the whole finite
    label map is bijective. The empty product is the trivial group. This
    computes a group action, not a category-validity or equivalence verdict.
    """
    if (type(orders) not in (list, tuple) or
            any(type(q) is not int or q < 1 for q in orders)):
        raise ValueError("cyclic factor orders must be positive exact integers")
    coordinates = [tuple(reversed(x)) for x in product(*(range(q) for q in reversed(orders)))]
    indices = {x: i for i, x in enumerate(coordinates)}
    targets = [[g for g in coordinates if all(q * x % r == 0 for x, r in zip(g, orders))]
               for q in orders]
    for images in product(*targets):
        permutation = tuple(indices[tuple(sum(x[i] * images[i][j] for i in range(len(orders))) % q
                                         for j, q in enumerate(orders))] for x in coordinates)
        if len(set(permutation)) == len(coordinates):
            yield permutation


_ISOMORPHISM_PROGRESS_CHUNK = 1 << 14


def _tensor_graph(table, unit):
    """Encode every nonzero ordered tensor cell, without ring assumptions.

    Object vertices have a separate unit colour. Each cell has its exact
    integer-value colour and three differently coloured ports to its ordered
    objects. Tensor bijections lift uniquely to colour-preserving graph
    bijections, including repeated indices; absent cells encode zeros.
    For two tensors, compare coefficient multisets before using local colours.
    """
    from igraph import Graph

    rank = len(table)
    values = sorted({n for plane in table for row in plane for n in row if n})
    value_colours = {n: 5 + i for i, n in enumerate(values)}
    colours = [int(i == unit) for i in range(rank)]
    edges = []
    for a, b, c in product(range(rank), repeat=3):
        value = table[a][b][c]
        if value:
            cell = len(colours)
            colours.extend((value_colours[value], 2, 3, 4))
            edges.extend(((cell, cell+1), (cell, cell+2), (cell, cell+3),
                          (cell+1, a), (cell+2, b), (cell+3, c)))
    return Graph(n=len(colours), edges=edges), colours


def _tensor_automorphisms(graph, colours, rank):
    # Restriction to objects is faithful: each cell/port has a unique lift.
    generators = [Permutation(g[:rank], size=rank)
                  for g in graph.automorphism_group(color=colours)]
    return PermutationGroup(generators or [Permutation(list(range(rank)))])


def _product_visit_order(table, unit):
    """Retain the existing complete-action presentation order, not an identity."""
    assigned = [unit]
    while len(assigned) < len(table):
        remaining = [x for x in range(len(table)) if x not in assigned]
        assigned.append(next((x for a in assigned for b in assigned for x in remaining
                              if table[a][b][x] > 0), remaining[0]))
    return assigned


def based_ring_isomorphisms(source, target, source_unit, target_unit, *, progress=None):
    """All unit-preserving exact tensor bijections, as index-image tuples.

    The caller checks the dense integer cubes. One exact graph isomorphism f
    and the complete source automorphism group give precisely the fibre fG.
    Only this full-action consumer expands G; canonical N uses its generators.
    Neither operation verifies ring axioms or establishes category equivalence.
    Observer failure has no mathematical control role.
    """
    rank = len(source)
    if rank != len(target):
        return []

    def observe(phase, state, **counts):
        try:
            if progress is not None:
                progress({"phase": phase, "state": state, **counts})
        except Exception:
            pass

    observe("PRIMARY_TENSOR_GRAPH", "STARTED", rank=rank)
    if (Counter(n for plane in source for row in plane for n in row) !=
            Counter(n for plane in target for row in plane for n in row)):
        observe("PRIMARY_TENSOR_GRAPH", "RETURNED", isomorphic=False)
        return []
    try:
        graph, colours = _tensor_graph(source, source_unit)
        other, other_colours = _tensor_graph(target, target_unit)
        isomorphic, image, _ = graph.isomorphic_bliss(other, return_mapping_12=True,
                                                    color1=colours, color2=other_colours)
    except Exception:
        observe("PRIMARY_TENSOR_GRAPH", "FAILED")
        raise
    observe("PRIMARY_TENSOR_GRAPH", "RETURNED", isomorphic=isomorphic)
    if not isomorphic:
        return []
    observe("PRIMARY_AUTOMORPHISM_GROUP", "STARTED")
    try:
        group = _tensor_automorphisms(graph, colours, rank)
        order = int(group.order())
    except Exception:
        observe("PRIMARY_AUTOMORPHISM_GROUP", "FAILED")
        raise
    observe("PRIMARY_AUTOMORPHISM_GROUP", "RETURNED", automorphism_order=order,
            generator_count=len(group.generators))
    observe("PRIMARY_COMPLETE_FIBRE", "STARTED", completed=0, total=order)
    found = []
    try:
        for sigma in group.generate_schreier_sims(af=True):
            found.append(tuple(image[x] for x in sigma))
            if len(found) % _ISOMORPHISM_PROGRESS_CHUNK == 0:
                observe("PRIMARY_COMPLETE_FIBRE", "OBSERVED", completed=len(found), total=order)
        visit = _product_visit_order(source, source_unit)
        found.sort(key=lambda sigma: tuple(sigma[x] for x in visit))
    except Exception:
        observe("PRIMARY_COMPLETE_FIBRE", "FAILED", completed=len(found), total=order)
        raise
    observe("PRIMARY_COMPLETE_FIBRE", "RETURNED", completed=len(found), total=order)
    return found


class _LayoutSearch:
    """Exact lexicographic-minimum canonical layout with stabilizer-orbit and bound pruning."""

    def __init__(self, domain):
        self.rank = domain["rank"]
        self.unit = domain["unit"]
        self.table = domain["table"]
        self.dual = domain["dual"]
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
            orbit = stabilizer.orbit(x) & candidates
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
            substabilizer = stabilizer.stabilizer(x)
            self.search(rest, child, substabilizer, weight * orbit_size, next_branch)
            self.inverse[t] = None
            if partner is not None:
                self.inverse[partner] = None


def _canonical_based_ring_layout(labels, unit, fusion_tensor):
    """Minimize the fusion tensor over unit/duality-compatible relabelings.

    The lexicographic minimum is found by a depth-first search over canonical
    positions that explores
    one representative per orbit of the pointwise stabilizer of the partial
    assignment and prunes against the best vector by the cells it already
    determines (a cell with one free position tightens that position's
    domain).  `automorphism_order` is the order of the automorphism group,
    which equals the number of minimizing relabelings; the orbit-weighted
    count of the search must agree or the layout is refused.
    """
    domain = _based_ring_layout_domain(labels, unit, fusion_tensor)
    graph, colours = _tensor_graph(domain["table"], domain["unit"])
    automorphisms = _tensor_automorphisms(graph, colours, domain["rank"])
    automorphism_order = int(automorphisms.order())
    search = _LayoutSearch(domain)
    search.search(frozenset(search.positions), dict(search.initial_domain), automorphisms, 1)
    if search.best_vector is None or search.best_inverse is None:
        raise AssertionError("based-ring canonicalization found no relabeling")
    if search.best_count != automorphism_order:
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
    payload = {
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
        "automorphism_order": automorphism_order,
        "N": canonical_rows,
    }
    return (payload, search.best_inverse[1:], automorphisms,
            _product_visit_order(domain["table"], domain["unit"]))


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
    return _canonical_based_ring_layout(
        list(labels), unit, [list(row) for row in rows])


def canonical_based_ring_context(labels, unit, fusion_tensor):
    """Return the complete canonical N, source transport and conjugated Aut(N)."""
    key = _cache_key(labels, unit, fusion_tensor)
    payload, inverse, group, visit = (
        _canonical_based_ring_layout(labels, unit, fusion_tensor)
        if key is None else _canonical_based_ring_cached(key))
    indices = {source: str(i) for i, source in enumerate(inverse, 1)}
    actions = sorted(group.generate_schreier_sims(af=True),
                     key=lambda sigma: tuple(sigma[x] for x in visit))
    return {
        "payload": CI.copy_exact(payload),
        "canonical_to_source": {str(i): labels[x] for i, x in enumerate(inverse, 1)},
        "canonical_automorphisms": [[indices[sigma[x]] for x in inverse] for sigma in actions],
    }


def canonical_based_ring(labels, unit, fusion_tensor):
    key = _cache_key(labels, unit, fusion_tensor)
    layout = (_canonical_based_ring_layout(labels, unit, fusion_tensor)
              if key is None else _canonical_based_ring_cached(key))
    return CI.copy_exact(layout[0])


def mint_based_ring_identity(labels, unit, fusion_tensor):
    return CI.mint_identity(
        _BASED_RING_DOMAIN, "BR",
        canonical_based_ring(labels, unit, fusion_tensor))


def validate_based_ring_identity(identity):
    CI.validate_identity(identity, expected_domain=_BASED_RING_DOMAIN, expected_namespace="BR")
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
    if level not in _SPINE_DOMAINS:
        raise ValueError("unsupported spine identity level")
    payload = {
        "schema": SPINE_KEY_SCHEMA,
        "level": level,
        "based_ring_identity": mint_based_ring_identity(
            labels, unit, fusion_tensor),
    }
    if level == "NOCAT":
        if canonical_f_orbit_signature is not None or canonical_joint_fr_orbit_signature is not None:
            raise ValueError("NOCAT identity cannot carry orbit signatures")
    else:
        payload["canonical_f_orbit_signature"] = _canonical_signature(
            canonical_f_orbit_signature, "canonical_f_orbit_signature")
    if level == "R":
        payload["canonical_joint_fr_orbit_signature"] = _canonical_signature(
            canonical_joint_fr_orbit_signature,
            "canonical_joint_fr_orbit_signature")
    elif canonical_joint_fr_orbit_signature is not None:
        raise ValueError("F identity cannot carry a joint F/R signature")
    return CI.mint_identity(_SPINE_DOMAINS[level], "SP", payload)


def validate_spine_identity(identity, expected_level=None):
    payload = identity.get("payload") if isinstance(identity, dict) else None
    if (
            not isinstance(payload, dict) or
            payload.get("schema") != SPINE_KEY_SCHEMA or
            payload.get("level") not in _SPINE_DOMAINS):
        raise ValueError("invalid scalar spine identity")
    level = payload["level"]
    if expected_level is not None and level != expected_level:
        raise ValueError("spine identity level mismatch")
    CI.validate_identity(identity, expected_domain=_SPINE_DOMAINS[level], expected_namespace="SP")
    if not _SPINE_ID.fullmatch(identity["id"]):
        raise ValueError("spine identity does not use a full SP address")
    required = {
        "schema", "level", "based_ring_identity"}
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
    validate_spine_identity(r_identity, expected_level="R")
    payload = r_identity["payload"]
    return CI.mint_identity(_SPINE_DOMAINS["F"], "SP", {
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


def iter_fusion_subrings(labels, unit, dual, supports):
    """Enumerate every closed set once in lectic basis order, without a census.

    Unit/dual/product closure is extensive, monotone and idempotent. Starting
    at closure(empty), Next-Closure gives the immediate lectic successor:
    adjoin the last possible absent label to the preceding basis prefix, and
    accept its closure only if that prefix is unchanged. Only the current set
    and a trial closure survive; neither all subsets nor all outputs are saved.
    This is conditional structure of a separately validated based ring.
    """
    # scientific-ref:Borchmann_NextClosure@arxiv_1111_3975v2_theorem_1
    current = generated_subring((), unit, dual, supports)
    while True:
        yield current
        prefix = set(current)
        for i in range(len(labels) - 1, -1, -1):
            label = labels[i]
            if label in prefix:
                prefix.remove(label)
                continue
            trial = generated_subring(prefix | {label}, unit, dual, supports)
            if all(a in prefix for a in labels[:i] if a in trial):
                current = trial
                break
        else:
            return


def fusion_subrings(labels, unit, dual, supports):
    """Complete structural-evidence consumer, retaining rank/basis order."""
    return sorted(iter_fusion_subrings(labels, unit, dual, supports), key=lambda subset: (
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
    products = {}
    for (a, b, c), n in CONTRACT.fusion_coefficients(labels, rows).items():
        products.setdefault((a, b), {})[c] = n
    return labels, unit, products


def _fusion_supports(parent):
    """N support and duals shared by conditional structural queries."""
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
    return labels, unit, dual, supports


def full_fusion_subcategories(parent):
    """All embedded full fusion subcategories of a separately verified parent.

    This is the complete finite closure lattice, not a list of inequivalent
    categories or new validity evidence. No nonclosed subsets are enumerated.
    """
    labels, unit, dual, supports = _fusion_supports(parent)
    return [[a for a in labels if a in subset]
            for subset in fusion_subrings(labels, unit, dual, supports)]


def iter_full_fusion_subcategories(parent):
    """Stream the same full subcategories in lectic parent-basis order."""
    labels, unit, dual, supports = _fusion_supports(parent)
    for subset in iter_fusion_subrings(labels, unit, dual, supports):
        yield [a for a in labels if a in subset]


def fusion_grading(parent):
    """N-only adjoint/universal-grading query for separately verified categories.

    Derive only the requested structure, not the full subring census or upper
    central series. The shared primary algorithm has an independent finite
    replay. This query checks its N shape, unit, duals and resulting group;
    ambient based-ring/category validity remains a separate premise.
    """
    labels, unit, dual, supports = _fusion_supports(parent)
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


def braiding_transparency(parent, *, allow_native=True, environment=None, deadline=None,
                          native_new_session=False):
    # scientific-ref:EGNO_centralizer@tensor_categories_2015_section_8_20
    """Complete N/R double-braiding relation, conditional on category validity.

    In the source-row/target-column convention, R_ab R_ba acts in the
    original (a,b,c) fusion basis.
    Compare the entire matrix with the identity, not its trace/eigenvalues.
    Scalar products commute and share the two orientations. Matrix witnesses
    use each ordered channel's own basis; the reverse product is not copied.
    Strict-unit identities may be implicit or explicitly recorded. Their
    validity is part of the separate category proof, not this diagnostic.
    No F/R coherence, ribbon, modular or physical symmetry verdict is produced.
    """
    from autotqft.backends import algebraic_products as PRODUCTS
    from autotqft.backends import julia_process as JULIA
    from autotqft.evidence import category_contract as CONTRACT
    JULIA.remaining_seconds(deadline)
    scalar = parent.get("indexing") == "scalar@v1"
    # Both indexings use only N/R. Check their exact shape and coordinates
    # without reading F or counting its universe. Complete category validity
    # remains a separate premise, not a result of this conditional query.
    try:
        CONTRACT.validate_spec_v3(dict(parent, F={}))
    except ValidationError as exc:
        raise ValueError("double braiding requires exact N/R coordinates: " + exc.message) from exc
    labels, unit = parent["labels"], parent["unit"]
    positions = {label: index for index, label in enumerate(labels)}
    channels = {(a, b, c): n for a, b, c, n in parent["N"] if n}
    if any(channels.get((b, a, c)) != n for (a, b, c), n in channels.items()):
        raise ValueError("braiding transparency requires commutative fusion multiplicities")
    if scalar and any(tuple(key.split("|")) not in channels for key in parent["R"]):
        raise ValueError("scalar double braiding has an out-of-universe R entry")
    selected = [(a, b, c) for a, b, c in channels
                if a != unit and b != unit and (not scalar or positions[a] <= positions[b])]
    # Canonical bounded keys establish inclusion in the R universe; equality
    # with its full block-size sum proves completeness without a second key set.
    if (sum(unit not in key.split("|")[:2] for key in parent["R"])
            != sum(n*n for (a, b, _), n in channels.items() if unit not in (a, b))):
        raise ValueError("double braiding requires complete strict-unit N/R accounting")
    witnesses = {}
    noncentralizing = {a: set() for a in labels}
    matrix_entries = 0
    if scalar:
        products = PRODUCTS.multiply([
            [parent["R"]["|".join((a, b, c))], parent["R"]["|".join((b, a, c))]]
            for a, b, c in selected], allow_native=allow_native,
            coefficient_fields=(parent.get("coefficient_field"),)*2,
            environment=environment, deadline=deadline, new_session=native_new_session)
        for (a, b, c), value in zip(selected, products, strict=True):
            if value != {"rat": [1, 1]}:
                for subject, partner in ((a, b), (b, a)):
                    noncentralizing[subject].add(partner)
                    witnesses.setdefault(subject, {"partner": partner, "fusion_channel": c,
                                                    "double_braiding": value})
    else:
        from fractions import Fraction
        from autotqft.backends import exact_algebraic as EXACT
        from autotqft.backends import scalar_alphabets as ALPHABETS

        native_sums = None
        if all(set(value) == {"rat"} for value in parent["R"].values()):
            entries = {key: Fraction(*value["rat"]) for key, value in parent["R"].items()}
            zero, one = Fraction(0), Fraction(1)
            encode = lambda value: {"rat": [value.numerator, value.denominator]}
        else:
            # Select the whole R alphabet before computing any relation. Reuse
            # bounded exact fields first. Optional readers disable native work;
            # explicit verification can use the maintained exact QQBar codec.
            decoded = ALPHABETS.scalar_field_values(parent["R"].values(),
                                                   generator=parent.get("coefficient_field"))
            if decoded is None:
                if not allow_native:
                    raise PRODUCTS.ExactProductRequiresNative(
                        "matrix double braiding is outside the selected local exact fields")
                terms = [
                    [[parent["R"][f"{a}|{b}|{c}|{i+1}|{k+1}"],
                      parent["R"][f"{b}|{a}|{c}|{k+1}|{j+1}"]]
                     for k in range(channels[a, b, c])]
                    for a, b, c in selected
                    for i in range(channels[a, b, c])
                    for j in range(channels[a, b, c])]
                native_sums = iter(PRODUCTS.sum_products(
                    terms, coefficient_fields=(parent.get("coefficient_field"),)*2,
                    environment=environment, deadline=deadline, new_session=native_new_session))
            else:
                field = EXACT.Field(decoded.values())
                values = {key: field(value) for key, value in decoded.items()}
                entries = {key: values[CI.canonical_json(value)] for key, value in parent["R"].items()}
                zero, one = field.zero, field.one
                encode = lambda value: EXACT.serialize(field.K.to_sympy(value))
        for a, b, c in selected:
            dimension = channels[a, b, c]
            forward, reverse = "|".join((a, b, c)), "|".join((b, a, c))
            if native_sums is not None:
                for i in range(dimension):
                    for j in range(dimension):
                        value = next(native_sums)
                        matrix_entries += 1
                        identity = {"rat": [int(i == j), 1]}
                        if value != identity:
                            noncentralizing[a].add(b)
                            witnesses.setdefault(a, {
                                "partner": b, "fusion_channel": c,
                                "source_basis_index": i+1, "target_basis_index": j+1,
                                "double_braiding_entry": value, "identity_entry": identity})
                continue
            right_rows = [[(j, value) for j in range(dimension)
                           if (value := entries[f"{reverse}|{k+1}|{j+1}"]) != zero]
                          for k in range(dimension)]
            for i in range(dimension):
                row = [zero] * dimension
                for k in range(dimension):
                    left = entries[f"{forward}|{i+1}|{k+1}"]
                    if left != zero:
                        for j, right in right_rows[k]:
                            row[j] += left * right
                for j, value in enumerate(row):
                    matrix_entries += 1
                    if value != (one if i == j else zero):
                        noncentralizing[a].add(b)
                        if a not in witnesses:
                            witnesses[a] = {"partner": b, "fusion_channel": c,
                                            "source_basis_index": i+1, "target_basis_index": j+1,
                                            "double_braiding_entry": encode(value),
                                            "identity_entry": {"rat": [int(i == j), 1]}}
    result = {
        "transparent_simple_objects": [a for a in labels if a not in witnesses],
        "centralizing_simple_objects": {
            a: [b for b in labels if b not in noncentralizing[a]] for a in labels},
        "nontransparent_witnesses": {a: witnesses[a] for a in labels if a in witnesses},
        "nonzero_fusion_channel_count": len(channels),
        "implicit_unit_channel_count": sum(a == unit or b == unit for a, b, _ in channels),
        "evaluated_nonunit_channel_products": len(selected),
        "scope": "exact " + ("scalar" if scalar else "matrix") + " double-braiding diagnostics conditional on a separately verified complete category; no ribbon, modular TQFT or physical symmetry claim",
    }
    if not scalar:
        result["evaluated_nonunit_matrix_entries"] = matrix_entries
    JULIA.remaining_seconds(deadline)
    return result
