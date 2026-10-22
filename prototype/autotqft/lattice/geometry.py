"""Repeated reference cells and explicit or translated interaction records."""

from __future__ import annotations

from itertools import product
from math import gcd
from numbers import Integral

import sympy as sp

from .expressions import check, constant, object_keys, require


class Geometry:
    """A finite factor set. Basis entries are factors, including co-located ones."""

    def __init__(self, definition, instance, order=None):
        object_keys(definition, ("vectors", "basis"), ("origin",), "lattice")
        vectors = definition["vectors"]
        require(isinstance(vectors, list) and bool(vectors), "empty lattice vectors")
        self.dimension = len(vectors)
        d = self.dimension
        require(all(isinstance(v, list) and len(v) == d for v in vectors),
                "this geometry profile requires square reference vectors")
        self.vectors = tuple(tuple(constant(x) for x in v) for v in vectors)
        require(all(x.is_real is True for v in self.vectors for x in v), "nonreal lattice vectors")
        require(sp.simplify(sp.Matrix(self.vectors).det()).is_zero is False,
                "dependent or unresolved reference vectors")
        require(isinstance(definition.get("origin", []), list), "origin must be a list")
        self.origin = tuple(constant(x) for x in definition.get("origin", [0]*d))
        require(len(self.origin) == d and all(x.is_real is True for x in self.origin), "invalid origin")
        require(isinstance(definition["basis"], list) and bool(definition["basis"]), "empty lattice basis")
        self.positions = {}
        for item in definition["basis"]:
            object_keys(item, ("id", "position"), where="basis entry")
            name = item["id"]
            require(isinstance(name, str) and name and name not in self.positions, "duplicate or invalid basis ID")
            require(isinstance(item["position"], list), "basis position must be a list")
            position = tuple(constant(x) for x in item["position"])
            require(len(position) == d and all(x.is_real is True for x in position), "invalid basis position")
            self.positions[name] = position
        require(isinstance(instance["shape"], list) and isinstance(instance["periodic"], list), "shape/periodic must be lists")
        self.shape = tuple(instance["shape"])
        self.periodic = tuple(instance["periodic"])
        require(len(self.shape) == d and all(type(n) is int and n > 0 for n in self.shape), "invalid shape")
        require(len(self.periodic) == d and all(type(x) is bool for x in self.periodic), "invalid periodic axes")
        if order is None:
            order = {"axes": list(reversed(range(d))), "basis": list(self.positions)}
        object_keys(order, ("axes", "basis"), where="reference_order")
        require(isinstance(order["axes"], list) and isinstance(order["basis"], list), "reference order must use lists")
        require(all(type(x) is int for x in order["axes"]) and
                sorted(order["axes"]) == list(range(d)), "reference axes must be a permutation")
        require(all(isinstance(x, str) for x in order["basis"]) and len(order["basis"]) == len(self.positions) and set(order["basis"]) == set(self.positions),
                "reference basis order must be a permutation")
        self.cells = []
        for coordinates in product(*(range(self.shape[a]) for a in order["axes"])):
            cell = [0]*d
            for axis, value in zip(order["axes"], coordinates):
                cell[axis] = value
            self.cells.append(tuple(cell))
        self.factors = tuple((cell, basis) for cell in self.cells for basis in order["basis"])
        self.index = {factor: i for i, factor in enumerate(self.factors)}

    def position(self, cell, basis):
        return tuple(sp.expand(self.origin[j]+self.positions[basis][j]+
                               sum(cell[k]*self.vectors[k][j] for k in range(self.dimension)))
                     for j in range(self.dimension))

    def window(self, bounds):
        """Select a half-open rectangular window in lifted cell coordinates.

        A physical position is origin + sum(u[a]*vectors[a]); bounds gives
        [lower, upper) for each u[a], in cell units, including basis offsets.
        Periodic images are selected exactly, without a fixed image-search
        stencil. A window may cross a coordinate seam. It may span one entire
        period, but not more: periodic_full_axes records those identifications.
        A proper subperiod rectangle has no continuum winding; a full-period
        strip does. Neither statement certifies discrete connectivity or a
        useful physical length scale.

        Returned image_cells are paired with factor_indices and give actual
        lifted cells for position(image_cell, basis_name). Map physical factor
        names to a saved state's ProductBasis before measuring. Empty samples
        remain empty. open_cell_boundary_axes marks windows reaching beyond
        the interior of the declared reference-cell box on open axes; it is
        not a model-specific determination of a physical edge termination.
        No interaction graph, TEE interpretation or state data is used.
        """
        require(isinstance(bounds, (list, tuple)) and len(bounds) == self.dimension
                and all(isinstance(b, (list, tuple)) and len(b) == 2 for b in bounds),
                "supply one lower/upper interval per spatial axis")
        bounds = [tuple(constant(x) for x in b) for b in bounds]
        require(all(lo.is_real is True and hi.is_real is True and lo < hi
                    for lo, hi in bounds), "window bounds must be finite, real and increasing")
        require(all(not p or hi-lo <= n
                    for (lo, hi), n, p in zip(bounds, self.shape, self.periodic)),
                "a periodic window cannot contain multiple copies of a factor")
        inverse = sp.Matrix(self.vectors).T.inv()
        offsets = {b: inverse * sp.Matrix(p) for b, p in self.positions.items()}
        selected, images = [], []
        for i, (cell, basis) in enumerate(self.factors):
            image = list(cell)
            inside = True
            for a, ((lo, hi), size, periodic) in enumerate(zip(bounds, self.shape, self.periodic)):
                u = sp.simplify(cell[a]+offsets[basis][a])
                shift = -sp.floor((u-lo)/size) if periodic else 0
                u += shift*size
                contained = sp.And(lo <= u, u < hi)
                require(contained in (sp.true, sp.false), "unresolved physical window boundary")
                inside = inside and contained is sp.true
                image[a] += int(shift)*size
            if inside:
                selected.append(i)
                images.append(image)
        return {"factor_indices": selected, "image_cells": images,
                "periodic_full_axes": [a for a, ((lo, hi), n, p) in
                    enumerate(zip(bounds, self.shape, self.periodic)) if p and hi-lo == n],
                "open_cell_boundary_axes": [a for a, ((lo, hi), n, p) in
                    enumerate(zip(bounds, self.shape, self.periodic)) if not p and (lo <= 0 or hi >= n)]}

    def torus_band(self, normal, *, width=0.5, offset=0.):
        """Sample a half-open continuum band at the actual physical factors.

        In fractional torus coordinates u relative to the declared origin,
        select frac(normal.u - offset) < width. A primitive integer normal
        defines an annulus before discretization, with cycle (-n_y, n_x).
        Basis offsets are Cartesian positions, not cell coordinates. This
        construction neither tests interaction-graph connectivity nor decides
        whether finite widths are adequate for a topological measurement.
        The list/tuple normal accepts exact integer scalars, including NumPy
        integers; floating values and booleans are not integer coordinates.
        """
        require(self.dimension == 2 and all(self.periodic),
                "a torus band requires two periodic spatial axes")
        require(isinstance(normal, (list, tuple)) and len(normal) == 2 and
                all(isinstance(x, Integral) and not isinstance(x, bool) for x in normal)
                and gcd(*normal) == 1,
                "a torus band normal must be a primitive integer pair")
        normal = tuple(int(x) for x in normal)
        width_value, offset_value = constant(width), constant(offset)
        require(width_value.is_real is True and 0 < width_value < 1 and
                offset_value.is_real is True, "require 0 < width < 1 and a real offset")
        inverse = sp.Matrix(self.vectors).T.inv()
        basis_phase = {}
        for basis, position in self.positions.items():
            cell_offset = inverse * sp.Matrix(position)
            basis_phase[basis] = sp.simplify(sum(normal[a]*cell_offset[a]/self.shape[a]
                                                for a in range(2)) - offset_value)
        selected, complement = [], []
        for index, (cell, basis) in enumerate(self.factors):
            phase = basis_phase[basis] + sum(sp.Rational(normal[a]*cell[a], self.shape[a])
                                            for a in range(2))
            included = (phase - sp.floor(phase)) < width_value
            require(included in (sp.true, sp.false), "unresolved physical band boundary")
            (selected if included is sp.true else complement).append(index)
        require(bool(selected) and bool(complement),
                "this finite torus band must contain factors and leave an exterior")
        return {"factor_indices": selected, "complement_factor_indices": complement,
                "boundary_cycle": [-normal[1], normal[0]]}

    def support_components(self, factors, edges):
        """Connected components and periodic windings on an explicit spatial graph.

        ``factors`` contains physical ``(cell, basis_name)`` pairs, as in
        ``self.factors``. ``edges`` contains pairs of these physical endpoints
        in the *lifted* lattice. For example, on a length-four periodic axis,
        an edge from cell 3 to cell 4 crosses the seam; replacing cell 4 by
        cell 0 would describe a different lifted edge. Both endpoints may be
        translated together by any whole period. Edges are undirected and
        restricted to the selected factors; isolated factors remain components.
        Out-of-sample endpoints on an open axis are rejected, not wrapped.

        Each component returns its indices in this geometry's factor order and
        an exact integer ``winding_basis`` in units of the declared periods.
        The basis generates windings of closed graph walks; a seam-crossing
        tree has an empty basis. SymPy's Hermite normal form preserves integer
        multiplicities rather than replacing a double winding by a primitive
        one. The basis has no chosen boundary orientation.

        The caller supplies and justifies the spatial graph. No Hamiltonian
        coupling graph is inferred. These graph facts do not certify a disk,
        annulus, absence of pinches, boundary count or a useful physical width.
        Examine the actual region, its complement and relevant unions as the
        measurement requires. No state data or phase judgment enters this call.
        """
        from sympy.matrices.normalforms import hermite_normal_form

        def endpoint(factor):
            require(isinstance(factor, (list, tuple)) and len(factor) == 2,
                    "supply physical (cell, basis_name) endpoints")
            member = self.member(*factor)
            require(not member["outside"], "spatial graph endpoint outside open geometry")
            return self.index[member["factor"]], member["winding"]

        adjacency = {endpoint(f)[0]: [] for f in factors}
        for edge in edges:
            require(isinstance(edge, (list, tuple)) and len(edge) == 2,
                    "supply pairs of lifted physical endpoints")
            i, left = endpoint(edge[0])
            j, right = endpoint(edge[1])
            if i in adjacency and j in adjacency:
                shift = tuple(b-a for a, b in zip(left, right))
                adjacency[i].append((j, shift))
                adjacency[j].append((i, tuple(-x for x in shift)))

        images, result = {}, []
        for root in sorted(adjacency):
            if root in images:
                continue
            images[root] = (0,)*self.dimension
            pending, component, cycles = [root], [], set()
            while pending:
                i = pending.pop()
                component.append(i)
                for j, shift in adjacency[i]:
                    image = tuple(a+b for a, b in zip(images[i], shift))
                    if j not in images:
                        images[j] = image
                        pending.append(j)
                    else:
                        cycle = tuple(a-b for a, b in zip(image, images[j]))
                        if any(cycle):
                            cycles.add(cycle)
            winding = (hermite_normal_form(sp.Matrix(sorted(cycles)).T).T.tolist()
                       if cycles else [])
            result.append({"factor_indices": sorted(component),
                           "winding_basis": [[int(x) for x in row] for row in winding]})
        return result

    def member(self, cell, basis):
        """Reduce a list/tuple of exact integer lifted coordinates.

        Normalize integer scalars, including NumPy integers, before exact
        winding arithmetic. Continuous positions and booleans are not cells.
        """
        require(isinstance(cell, (list, tuple)) and len(cell) == self.dimension and
                all(isinstance(x, Integral) and not isinstance(x, bool) for x in cell),
                "invalid member cell")
        cell = tuple(int(x) for x in cell)
        require(isinstance(basis, str) and basis in self.positions, f"unknown basis: {basis}")
        winding = tuple(q//size if periodic else 0
                        for q, size, periodic in zip(cell, self.shape, self.periodic))
        representative = tuple(q-w*size for q, w, size in zip(cell, winding, self.shape))
        outside = any(not 0 <= q < size for q, size in zip(representative, self.shape))
        return {
            "factor": (representative, basis), "cell": tuple(cell), "winding": winding,
            "raw_position": self.position(cell, basis),
            "representative_position": self.position(representative, basis),
            "outside": outside,
        }


def expand_domain(geometry, definition, parameters=()):
    """Return retained and omitted occurrences without endpoint deduplication.

    Both input forms use the same member reduction. A pattern is translated
    over anchors; a record supplies the lifted member cells directly.
    """
    object_keys(definition, ("members",), ("patterns", "records", "anchors", "outside"), "domain")
    patterned = "patterns" in definition
    require(patterned != ("records" in definition), "domain needs exactly one of patterns/records")
    require(patterned or "anchors" not in definition, "explicit records do not have anchors")
    members = definition["members"]
    require(isinstance(members, list) and members and all(isinstance(x, str) and x for x in members)
            and len(members) == len(set(members)), "invalid member slots")
    entries = definition["patterns" if patterned else "records"]
    require(isinstance(entries, list), "domain entries must be a list")
    ids = set()
    for entry in entries:
        object_keys(entry, ("id", "members"), ("values",), "domain entry")
        require(isinstance(entry["id"], str) and entry["id"] and entry["id"] not in ids, "invalid or duplicate occurrence ID")
        ids.add(entry["id"])
        require(isinstance(entry["members"], dict) and set(entry["members"]) == set(members), "member slots do not match declaration")
        require(isinstance(entry.get("values", {}), dict), "record values must be an object")
        for name, value in entry.get("values", {}).items():
            require(isinstance(name, str) and name and check(value, parameters=parameters) == "scalar", "invalid record value")
        for member in entry["members"].values():
            coordinate = "offset" if patterned else "cell"
            object_keys(member, ("basis", coordinate), where="member")
            geometry.member(member[coordinate], member["basis"])
    anchors = definition.get("anchors", geometry.cells) if patterned else [None]
    require(isinstance(anchors, (list, tuple)), "anchors must be an explicit list when supplied")
    if patterned:
        for cell in anchors:
            require(isinstance(cell, (list, tuple)) and len(cell) == geometry.dimension and
                    all(type(x) is int for x in cell), "invalid anchor cell")
        require(len(anchors) == len({tuple(c) for c in anchors}), "duplicate anchors")
    outside = definition.get("outside", "omit")
    require(outside in ("omit", "error"), "unknown open-boundary policy")
    retained, omitted = [], []
    for anchor in anchors:
        for entry in entries:
            occurrence_key = (entry["id"], tuple(anchor)) if patterned else entry["id"]
            resolved = {}
            for role, member in entry["members"].items():
                cell = [a+b for a, b in zip(anchor, member["offset"])] if patterned else member["cell"]
                resolved[role] = geometry.member(cell, member["basis"])
            if any(m["outside"] for m in resolved.values()):
                require(outside == "omit", f"occurrence outside open geometry: {occurrence_key}")
                omitted.append(occurrence_key)
            else:
                retained.append({"key": occurrence_key, "pattern": entry["id"],
                                 "anchor": tuple(anchor) if patterned else None,
                                 "members": resolved, "values": entry.get("values", {})})
    return retained, omitted


def resolve_domains(geometry, definitions, parameters=()):
    """Expand named support domains with the metadata needed by couplings."""
    require(isinstance(definitions, dict), "domains must be an object")
    domains = {}
    for name, definition in definitions.items():
        require(isinstance(name, str) and name, "invalid domain ID")
        records, omitted = expand_domain(geometry, definition, parameters)
        entries = definition.get("patterns", definition.get("records", []))
        values = set.intersection(*(set(e.get("values", {})) for e in entries)) if entries else set()
        domains[name] = {"records": records, "omitted": omitted, "members": definition["members"],
                         "patterns": {e["id"] for e in entries}, "values": values, "anchored": "patterns" in definition}
    return domains
