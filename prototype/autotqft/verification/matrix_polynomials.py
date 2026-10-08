"""Independent complete strict-unit matrix fusion polynomials and gauge paths.

This module does not call Julia, Singular, or a Gröbner engine. It rebuilds
every matrix-pentagon contraction, both associator-inverse identities, every
rigidity-bubble localization and the full product-GL factor/path census as
sparse integer polynomials. There is no rank or equation truncation.

The gauge convention is F_target = U_left F_source inverse(U_right);
left paths use U_ab^e tensor U_ec^d and right paths U_bc^f tensor U_af^d.
Unit-adjacent factors are fixed to the identity in these coordinates.
This describes the common polynomial problem, not a category, a geometric
quotient, a strict-unit/full-group theorem bridge or an orbit decision.
No persistence protocol, identity authority or current-registry lock belongs
at this mathematical boundary.
"""

import collections
import itertools

from autotqft.evidence import exact_json as CI
from autotqft.evidence import category_contract as CONTRACT
from autotqft.identity import spine as SPINE


POLYNOMIAL_SCHEMA = "sparse-rational-polynomial@v1"


def _nv(fusion, a, b, c):
    return fusion.get((a, b, c), 0)


def _associator_blocks(labels, unit, fusion):
    blocks = []
    nonunit = [
        label for label in labels
        if label != unit
    ]
    for a, b, c, d in itertools.product(
            nonunit, nonunit, nonunit, labels):
        rows = [
            (e, alpha, beta)
            for e in labels
            for alpha in range(
                1, _nv(fusion, a, b, e) + 1)
            for beta in range(
                1, _nv(fusion, e, c, d) + 1)
        ]
        cols = [
            (f, gamma, delta)
            for f in labels
            for gamma in range(
                1, _nv(fusion, b, c, f) + 1)
            for delta in range(
                1, _nv(fusion, a, f, d) + 1)
        ]
        if len(rows) != len(cols):
            raise ValueError(
                "fusion associativity gives unequal path-space dimensions")
        if rows:
            blocks.append({
                "key": (a, b, c, d),
                "rows": rows,
                "cols": cols,
                "dimension": len(rows),
            })
    return blocks


def _coordinate_data(labels, unit, fusion, blocks):
    fkeys = [
        (
            (
                block["key"][0],
                block["key"][1],
                block["key"][2],
                block["key"][3],
                row[0],
                col[0],
            ),
            (
                row[1],
                row[2],
                col[1],
                col[2],
            ),
        )
        for block in blocks
        for row in block["rows"]
        for col in block["cols"]
    ]
    inverse_keys = [
        (
            block["key"],
            col,
            row,
        )
        for block in blocks
        for col in block["cols"]
        for row in block["rows"]
    ]
    bubble_keys = [
        label for label in labels
        if label != unit
    ]
    scientific_count = (
        len(fkeys) +
        len(inverse_keys) +
        len(bubble_keys)
    )
    uses_anchor = scientific_count == 0
    internal = []
    serialized = []
    for key in fkeys:
        internal.append(("F", key))
        serialized.append({
            "kind": "F",
            "base": list(key[0]),
            "indices": list(key[1]),
        })
    for key in inverse_keys:
        internal.append(("inverse", key))
        serialized.append({
            "kind": "associator_inverse",
            "block": list(key[0]),
            "column_path": list(key[1]),
            "row_path": list(key[2]),
        })
    for key in bubble_keys:
        internal.append(("bubble_inverse", key))
        serialized.append({
            "kind": "duality_bubble_inverse",
            "label": key,
        })
    if uses_anchor:
        internal.append(("anchor", None))
        serialized.append({
            "kind": "zero_coordinate_anchor",
        })
    variable_index = {
        descriptor: index
        for index, descriptor in enumerate(
            internal, start=1)
    }
    return {
        "fkeys": fkeys,
        "inverse_keys": inverse_keys,
        "bubble_keys": bubble_keys,
        "scientific_count": scientific_count,
        "uses_anchor": uses_anchor,
        "internal": internal,
        "serialized": serialized,
        "variable_index": variable_index,
    }


# Sparse polynomials are maps from sorted tuples of one-based variable
# indices to integer coefficients. Repeated indices represent powers.
ZERO = {}
ONE = {(): 1}


def _var(index):
    return {(index,): 1}


def _poly_add(left, right, right_scale=1):
    out = dict(left)
    for monomial, coefficient in right.items():
        value = (
            out.get(monomial, 0) +
            right_scale * coefficient)
        if value:
            out[monomial] = value
        else:
            out.pop(monomial, None)
    return out


def _poly_mul(left, right):
    if not left or not right:
        return {}
    out = {}
    for left_monomial, left_coefficient in left.items():
        for right_monomial, right_coefficient in right.items():
            monomial = tuple(sorted(
                left_monomial + right_monomial))
            value = (
                out.get(monomial, 0) +
                left_coefficient * right_coefficient)
            if value:
                out[monomial] = value
            else:
                out.pop(monomial, None)
    return out


def _poly_product(*values):
    out = ONE
    for value in values:
        out = _poly_mul(out, value)
    return out


def _poly_key(polynomial):
    return tuple(sorted(
        (
            monomial,
            coefficient,
        )
        for monomial, coefficient in
            polynomial.items()))


def _serialize_polynomial(polynomial):
    terms = []
    for monomial, coefficient in polynomial.items():
        powers = collections.Counter(monomial)
        terms.append({
            "coefficient": [coefficient, 1],
            "monomial": [
                [index, exponent]
                for index, exponent in
                    sorted(powers.items())
            ],
        })
    terms.sort(
        key=lambda term: CI.canonical_json(
            term["monomial"]))
    return {
        "schema": POLYNOMIAL_SCHEMA,
        "terms": terms,
    }


def _f_accessor(
        labels, unit, fusion,
        coordinate_variables):
    def allowed(a, b, c, d, e, f):
        return (
            _nv(fusion, a, b, e) > 0 and
            _nv(fusion, e, c, d) > 0 and
            _nv(fusion, b, c, f) > 0 and
            _nv(fusion, a, f, d) > 0
        )

    def value(
            a, b, c, d, e, f,
            alpha, beta, gamma, delta):
        if not allowed(a, b, c, d, e, f):
            return ZERO
        if a == unit:
            return (
                ONE
                if e == b and f == d and
                beta == gamma
                else ZERO)
        if b == unit:
            return (
                ONE
                if e == a and f == c and
                beta == delta
                else ZERO)
        if c == unit:
            return (
                ONE
                if e == d and f == b and
                alpha == delta
                else ZERO)
        key = (
            (a, b, c, d, e, f),
            (alpha, beta, gamma, delta),
        )
        try:
            return coordinate_variables[key]
        except KeyError as error:
            raise ValueError(
                "missing complete non-unit F coordinate") from error

    return value


def _pentagon_residual(labels, fusion, f_value, coordinate):
    """One full polynomial predicate, without assuming any other F equation."""
    a, b, c, d, e, f, g, k, ell, m1, m2, m3, n1, r1, r2 = coordinate
    lhs = {}
    for n2 in range(1, _nv(fusion, f, ell, e) + 1):
        lhs = _poly_add(lhs, _poly_product(
            f_value(f, c, d, e, g, ell, m2, m3, n1, n2),
            f_value(a, b, ell, e, f, k, m1, n2, r1, r2)))
    rhs = {}
    for h in labels:
        for s1, s2, t1 in itertools.product(
                range(1, _nv(fusion, b, c, h) + 1),
                range(1, _nv(fusion, a, h, g) + 1),
                range(1, _nv(fusion, h, d, k) + 1)):
            rhs = _poly_add(rhs, _poly_product(
                f_value(a, b, c, g, f, h, m1, m2, s1, s2),
                f_value(a, h, d, e, g, k, s2, m3, t1, r2),
                f_value(b, c, d, k, h, ell, s1, t1, n1, r1)))
    return _poly_add(lhs, rhs, -1)


def _pentagon_coordinates(labels, fusion):
    """Join the two nonzero fusion trees, in the original label/index order.

    A predicate exists exactly when all six boundary multiplicities are
    positive. Grouping left trees by e and right trees by k eliminates only
    empty index ranges; it assumes no F equation, commutativity or unit rule.
    Only the current (a,b,c,d) tree lists are materialized.
    """
    products = {(a, b): [(c, fusion[a, b, c]) for c in labels
                          if fusion.get((a, b, c), 0)]
                for a, b in itertools.product(labels, repeat=2)}
    right_inputs = {(a, e): [(k, fusion[a, k, e]) for k in labels
                             if fusion.get((a, k, e), 0)]
                    for a, e in itertools.product(labels, repeat=2)}
    for a, b, c, d in itertools.product(labels, repeat=4):
        left, right = {}, {}
        for f, p in products[a, b]:
            for g, q in products[f, c]:
                for e, r in products[g, d]:
                    left.setdefault(e, []).append((f, g, p, q, r))
        for ell, p in products[c, d]:
            for k, q in products[b, ell]:
                right.setdefault(k, []).append((ell, p, q))
        for e in labels:
            for f, g, m1, m2, m3 in left.get(e, ()):
                for k, r2 in right_inputs[a, e]:
                    for ell, n1, r1 in right.get(k, ()):
                        for indices in itertools.product(*(range(1, n + 1)
                                for n in (m1, m2, m3, n1, r1, r2))):
                            yield (a, b, c, d, e, f, g, k, ell, *indices)


def _pentagon_family(labels, unit, fusion, f_value):
    generators = []
    descriptors = []
    seen = set()
    for coordinate in _pentagon_coordinates(labels, fusion):
        residual = _pentagon_residual(labels, fusion, f_value, coordinate)
        key = _poly_key(residual)
        if not residual or key in seen:
            continue
        seen.add(key)
        generators.append(residual)
        descriptors.append({
            "labels": dict(zip(("a", "b", "c", "d", "e", "f", "g", "k", "l"),
                               coordinate[:9])),
            "indices": dict(zip(("m1", "m2", "m3", "n1", "r1", "r2"), coordinate[9:])),
        })
    return generators, descriptors


def _inverse_family(
        blocks, f_value, inverse_variables):
    generators = []
    descriptors = []
    seen = set()

    def push(residual, descriptor):
        key = _poly_key(residual)
        if not residual or key in seen:
            return
        seen.add(key)
        generators.append(residual)
        descriptors.append(descriptor)

    for block in blocks:
        a, b, c, d = block["key"]
        rows = block["rows"]
        cols = block["cols"]
        dimension = block["dimension"]

        def associator(row_index, col_index):
            row = rows[row_index]
            col = cols[col_index]
            return f_value(
                a, b, c, d,
                row[0], col[0],
                row[1], row[2],
                col[1], col[2])

        def inverse(col_index, row_index):
            return inverse_variables[(
                block["key"],
                cols[col_index],
                rows[row_index],
            )]

        for row_index in range(dimension):
            for target_row in range(dimension):
                residual = {}
                for col_index in range(dimension):
                    residual = _poly_add(
                        residual,
                        _poly_mul(
                            associator(
                                row_index,
                                col_index),
                            inverse(
                                col_index,
                                target_row)))
                if row_index == target_row:
                    residual = _poly_add(
                        residual, ONE, -1)
                push(
                    residual,
                    {
                        "side": "F_times_inverse",
                        "block": list(block["key"]),
                        "row_path":
                            list(rows[row_index]),
                        "target_row_path":
                            list(rows[target_row]),
                    })
        for col_index in range(dimension):
            for target_col in range(dimension):
                residual = {}
                for row_index in range(dimension):
                    residual = _poly_add(
                        residual,
                        _poly_mul(
                            inverse(
                                col_index,
                                row_index),
                            associator(
                                row_index,
                                target_col)))
                if col_index == target_col:
                    residual = _poly_add(
                        residual, ONE, -1)
                push(
                    residual,
                    {
                        "side": "inverse_times_F",
                        "block": list(block["key"]),
                        "column_path":
                            list(cols[col_index]),
                        "target_column_path":
                            list(cols[target_col]),
                    })
    return generators, descriptors


def _rigidity_family(
        labels, unit, fusion,
        f_value, bubble_variables):
    generators = []
    descriptors = []
    for a in labels:
        if a == unit:
            continue
        duals = [
            b for b in labels
            if _nv(fusion, a, b, unit) == 1
        ]
        if len(duals) != 1:
            raise ValueError(
                "based ring lost its unique simple dual")
        dual = duals[0]
        bubble = f_value(
            a, dual, a, a,
            unit, unit,
            1, 1, 1, 1)
        residual = _poly_add(
            _poly_mul(
                bubble_variables[a],
                bubble),
            ONE,
            -1)
        generators.append(residual)
        descriptors.append({
            "label": a,
            "dual": dual,
        })
    return generators, descriptors


def _family(name, generators, descriptors):
    if len(generators) != len(descriptors):
        raise ValueError(
            name +
            " generator/descriptor cardinality mismatch")
    polynomials = [
        _serialize_polynomial(generator)
        for generator in generators
    ]
    return {
        "name": name,
        "count": len(polynomials),
        "polynomials": polynomials,
        "descriptors": descriptors,
    }


def _block_descriptor(block):
    return {
        "block": list(block["key"]),
        "dimension": block["dimension"],
        "left_paths": [
            list(path)
            for path in block["rows"]
        ],
        "right_paths": [
            list(path)
            for path in block["cols"]
        ],
    }


def _source_scheme(labels, unit, fusion):
    blocks = _associator_blocks(
        labels, unit, fusion)
    coordinates = _coordinate_data(
        labels, unit, fusion, blocks)
    variable_index = coordinates[
        "variable_index"]
    f_variables = {
        key: _var(
            variable_index[("F", key)])
        for key in coordinates["fkeys"]
    }
    inverse_variables = {
        key: _var(
            variable_index[("inverse", key)])
        for key in coordinates["inverse_keys"]
    }
    bubble_variables = {
        key: _var(
            variable_index[
                ("bubble_inverse", key)])
        for key in coordinates["bubble_keys"]
    }
    f_value = _f_accessor(
        labels, unit, fusion,
        f_variables)
    pentagon_generators, pentagon_descriptors = (
        _pentagon_family(
            labels, unit, fusion, f_value))
    inverse_generators, inverse_descriptors = (
        _inverse_family(
            blocks, f_value,
            inverse_variables))
    rigidity_generators, rigidity_descriptors = (
        _rigidity_family(
            labels, unit, fusion,
            f_value, bubble_variables))
    anchor_generators = (
        [_var(1)]
        if coordinates["uses_anchor"]
        else [])
    anchor_descriptors = (
        [{
            "meaning":
                "zero-coordinate scheme anchor equals zero",
        }]
        if coordinates["uses_anchor"]
        else [])
    families = [
        _family(
            "pentagon",
            pentagon_generators,
            pentagon_descriptors),
        _family(
            "associator_inverse",
            inverse_generators,
            inverse_descriptors),
        _family(
            "rigidity",
            rigidity_generators,
            rigidity_descriptors),
        _family(
            "algebraic_anchor",
            anchor_generators,
            anchor_descriptors),
    ]
    metadata = {
        "base_field": "QQ",
        "convention":
            "strict-unit matrix associator",
        "localization_encoding": (
            "two-sided explicit associator inverses and "
            "explicit duality-bubble inverses"),
        "configured_truncation": False,
        "addressability": (
            "host Int path indices; unaddressable input is a "
            "capability residual, never a mathematical rejection"),
        "scientific_variable_count":
            coordinates["scientific_count"],
        "ambient_variable_count":
            len(coordinates["internal"]),
        "f_variable_count":
            len(coordinates["fkeys"]),
        "inverse_variable_count":
            len(coordinates["inverse_keys"]),
        "bubble_inverse_variable_count":
            len(coordinates["bubble_keys"]),
        "associator_block_count": len(blocks),
        "pentagon_equation_count":
            len(pentagon_generators),
        "inverse_equation_count":
            len(inverse_generators),
        "rigidity_equation_count":
            len(rigidity_generators),
        "algebraic_anchor_equation_count":
            len(anchor_generators),
    }
    body = {
        "metadata": metadata,
        "coordinates":
            coordinates["serialized"],
        "associator_blocks": [
            _block_descriptor(block)
            for block in blocks
        ],
        "equation_families": families,
        "complete_equation_count": sum(
            family["count"]
            for family in families),
    }
    return body, blocks


def _gauge_action(labels, unit, fusion, blocks):
    full_factors = [
        {
            "vertex": [a, b, c],
            "dimension":
                _nv(fusion, a, b, c),
        }
        for a, b, c in itertools.product(
            labels, repeat=3)
        if _nv(fusion, a, b, c) > 0
    ]
    return {
        "full_product_gl_factors":
            full_factors,
        "strict_unit_variable_factors": [
            factor
            for factor in full_factors
            if (
                factor["vertex"][0] != unit and
                factor["vertex"][1] != unit)
        ],
        "strict_unit_fixed_identity_factors": [
            factor
            for factor in full_factors
            if (
                factor["vertex"][0] == unit or
                factor["vertex"][1] == unit)
        ],
        "associator_action_blocks": [
            _block_descriptor(block)
            for block in blocks
        ],
    }


def reconstruct(labels, unit, fusion_rows):
    """Return the complete mathematical problem in canonical based-ring coordinates.

    The shared ring owner checks the exact N axioms and canonicalizes labels.
    Polynomial construction is independent of the native scheme constructor.
    The result carries no validity, equivalence or coverage verdict.
    """
    coefficients = CONTRACT.fusion_coefficients(labels, fusion_rows)
    ring = SPINE.canonical_based_ring(labels, unit,
                                    [[*key, value] for key, value in coefficients.items()])
    labels, unit = ring["labels"], ring["unit"]
    fusion = {tuple(row[:3]): row[3] for row in ring["N"]}
    source, blocks = _source_scheme(labels, unit, fusion)
    return {"based_ring": ring, "source_scheme": source,
            "gauge_action": _gauge_action(labels, unit, fusion, blocks)}


def check_reconstruction(value):
    """Rebuild the entire proposed problem, not an orbit or category proof."""
    try:
        ring = value["based_ring"]
        expected = reconstruct(ring["labels"], ring["unit"], ring["N"])
        if CI.canonical_bytes(value) != CI.canonical_bytes(expected):
            raise ValueError("matrix polynomial problem differs from complete reconstruction")
    except (KeyError, TypeError) as exc:
        raise ValueError("matrix polynomial problem is malformed") from exc
    return expected
