"""Independent reconstruction of the multiplicity D3.4 common-source artifact.

This module does not call Julia, Singular, or a Gröbner engine.  It rebuilds
the complete strict-unit coordinate set, every matrix-pentagon contraction,
both associator-inverse identities, every rigidity-bubble localization, and
the full product-GL factor/path representation directly as sparse integer
polynomials.

The artifact is proposal-only.  Reconstructing this common source neither
computes the geometric quotient nor chooses an invariant, component, or slice
presentation.
"""

from autotqft.identity import spine as SPINE
from autotqft.evidence import reference as REFERENCE
import collections
import hashlib
import itertools
import json
import os

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.evidence import category_contract as DBS


ARTIFACT_SCHEMA = (
    "matrix-fusion-scheme-and-gauge-action@proposal-v1")
SOURCE_SCHEME_SCHEMA = (
    "strict-unit-matrix-fusion-scheme@proposal-v1")
GAUGE_ACTION_SCHEMA = (
    "strict-unit-product-gl-action@proposal-v1")
POLYNOMIAL_SCHEMA = "sparse-rational-polynomial@v1"
AUTHORITY_SCOPE = (
    "proposal_only_common_source_for_d3_4_"
    "quotient_presentations")

SOURCE_RULES = {
    "coordinate_profile":
        "complete-strict-unit-matrix-associator-coordinates@v1",
    "pentagon_profile":
        "complete-matrix-pentagon-contraction@v1",
    "associator_localization_profile":
        "two-sided-explicit-inverse-matrices@v1",
    "rigidity_localization_profile":
        "explicit-duality-bubble-inverses@v1",
    "polynomial_profile":
        "sparse-rational-monomials-by-coordinate-index@v1",
    "deduplication_profile":
        "exact-polynomial-first-occurrence-within-family@v1",
    "based_ring_coordinates":
        "unit-duality-layout-lexmin@v1",
    "configured_truncation": False,
}

GAUGE_RULES = {
    "full_group":
        "product-over-nonzero-Hom(a_tensor_b,c)-of-GL(Nabc)",
    "strict_unit_subgroup":
        "unit-adjacent-factors-fixed-to-identity@v1",
    "strict_unit_bridge":
        "equivalence@v2-strict-unit-gauge-bridge@proposal",
    "f_action":
        "F_target=U_left*F_source*inverse(U_right)",
    "left_path_action":
        "U_ab^e[alpha,alpha_prime]*"
        "U_ec^d[beta,beta_prime]",
    "right_path_action":
        "U_bc^f[gamma,gamma_prime]*"
        "U_af^d[delta,delta_prime]",
    "parent_witness_profile":
        "equivalence@v2-matrix-gauge-witness@proposal",
}

# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: ENO_Ocneanu_rigidity_fixed_fusion_rules@arxiv_math_0203060v11
THEOREM_BINDINGS = {
    "closed_orbit_stabilizer": {
        "id": (
            "Davidovich_Hagge_Wang_fusion_system_"
            "stabilizer@arxiv_1305_2229v1"),
        "source": "https://arxiv.org/abs/1305.2229",
        "source_version": "arXiv:1305.2229v1",
        "locator": (
            "Section 4.1 (fusion-system stabilizer paragraph)"),
        "role": (
            "the full gauge stabilizer is the point-independent "
            "scalar coboundary subgroup on the valid fusion-system locus"),
    },
    "geometric_quotient": {
        "id": (
            "Hagge_Titsworth_geometric_fusion_"
            "quotient@arxiv_1509_03275v1"),
        "source": "https://arxiv.org/abs/1509.03275",
        "source_version": "arXiv:1509.03275v1",
        "locator": "Theorem 1.5",
        "role": (
            "Spec(O(X)^G) is the geometric quotient whose "
            "set-theoretic fibers are gauge orbits"),
    },
    "finite_orbit_support": {
        "id": (
            "ENO_Ocneanu_rigidity_fixed_fusion_rules@"
            "arxiv_math_0203060v11"),
        "source": "https://arxiv.org/abs/math/0203060",
        "source_version": "arXiv:math/0203060v11",
        "locator": "Theorem 2.28",
        "role": (
            "fixed fusion rules admit finitely many equivalence "
            "classes; this does not itself enumerate the quotient"),
    },
}

LIMITATIONS = [
    "NO_GENERAL_PRODUCT_GL_QUOTIENT_COMPUTED",
    "NO_STRICT_UNIT_FULL_G_THEOREM_BRIDGE_VERIFIED",
    "NO_MATRIX_F_SYMBOL_SOLVER",
    "NO_NEGATIVE_ORBIT_DECISION",
    "NO_QUOTIENT_POINT_COUNT",
    "NO_BRAIDED_OR_REFINEMENT_EXTENSION",
    "NO_PRODUCT_OR_DATABASE_AUTHORITY",
]

CERTIFIED_CLAIMS = {
    "based_ring_exactly_verified": True,
    "canonical_based_ring_coordinates": True,
    "complete_strict_unit_coordinate_set": True,
    "complete_matrix_pentagon_contraction": True,
    "all_associator_blocks_two_sided_inverted": True,
    "all_duality_bubbles_inverted": True,
    "complete_product_gl_factor_census": True,
    "complete_associator_action_path_census": True,
}

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    HERE, "schemas",
    "matrix_fusion_scheme_artifact_proposal_v1.schema.json")
FIXTURE_PATH = os.path.join(
    HERE, "fixtures",
    "matrix_fusion_scheme_a4.artifact.proposal.json")


def _schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _sha(value):
    return hashlib.sha256(
        CI.canonical_bytes(value)).hexdigest()


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _identity_reference(identity):
    return REFERENCE.canonical_identity_reference(identity)


def _canonical_ring(labels, unit, rows):
    identity = SPINE.mint_based_ring_identity(
        labels, unit, rows)
    SPINE.validate_based_ring_identity(identity)
    payload = identity["payload"]
    fusion = {
        tuple(row[:3]): row[3]
        for row in payload["N"]
    }
    return (
        payload["labels"],
        payload["unit"],
        fusion,
        identity,
    )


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


def _pentagon_family(
        labels, unit, fusion,
        f_value):
    generators = []
    descriptors = []
    seen = set()
    for a, b, c, d, e, f in itertools.product(
            labels, repeat=6):
        if _nv(fusion, a, b, f) == 0:
            continue
        for g in labels:
            if _nv(fusion, g, d, e) == 0:
                continue
            for k in labels:
                if _nv(fusion, a, k, e) == 0:
                    continue
                for ell in labels:
                    if _nv(fusion, c, d, ell) == 0:
                        continue
                    ranges = (
                        range(1, _nv(fusion, a, b, f) + 1),
                        range(1, _nv(fusion, f, c, g) + 1),
                        range(1, _nv(fusion, g, d, e) + 1),
                        range(1, _nv(fusion, c, d, ell) + 1),
                        range(1, _nv(fusion, b, ell, k) + 1),
                        range(1, _nv(fusion, a, k, e) + 1),
                    )
                    for (
                            m1, m2, m3,
                            n1, r1, r2) in itertools.product(
                                *ranges):
                        lhs = {}
                        for n2 in range(
                                1,
                                _nv(
                                    fusion, f,
                                    ell, e) + 1):
                            lhs = _poly_add(
                                lhs,
                                _poly_product(
                                    f_value(
                                        f, c, d, e,
                                        g, ell,
                                        m2, m3,
                                        n1, n2),
                                    f_value(
                                        a, b, ell, e,
                                        f, k,
                                        m1, n2,
                                        r1, r2)))
                        rhs = {}
                        for h in labels:
                            inner_ranges = (
                                range(
                                    1,
                                    _nv(
                                        fusion, b,
                                        c, h) + 1),
                                range(
                                    1,
                                    _nv(
                                        fusion, a,
                                        h, g) + 1),
                                range(
                                    1,
                                    _nv(
                                        fusion, h,
                                        d, k) + 1),
                            )
                            for s1, s2, t1 in itertools.product(
                                    *inner_ranges):
                                rhs = _poly_add(
                                    rhs,
                                    _poly_product(
                                        f_value(
                                            a, b, c, g,
                                            f, h,
                                            m1, m2,
                                            s1, s2),
                                        f_value(
                                            a, h, d, e,
                                            g, k,
                                            s2, m3,
                                            t1, r2),
                                        f_value(
                                            b, c, d, k,
                                            h, ell,
                                            s1, t1,
                                            n1, r1)))
                        residual = _poly_add(
                            lhs, rhs, -1)
                        key = _poly_key(residual)
                        if not residual or key in seen:
                            continue
                        seen.add(key)
                        generators.append(residual)
                        descriptors.append({
                            "labels": {
                                "a": a,
                                "b": b,
                                "c": c,
                                "d": d,
                                "e": e,
                                "f": f,
                                "g": g,
                                "k": k,
                                "l": ell,
                            },
                            "indices": {
                                "m1": m1,
                                "m2": m2,
                                "m3": m3,
                                "n1": n1,
                                "r1": r1,
                                "r2": r2,
                            },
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
        "polynomial_list_sha256":
            _sha(polynomials),
        "descriptor_list_sha256":
            _sha(descriptors),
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
        "schema": SOURCE_SCHEME_SCHEMA,
        "rules": SOURCE_RULES,
        "metadata": metadata,
        "coordinates":
            coordinates["serialized"],
        "coordinate_list_sha256":
            _sha(coordinates["serialized"]),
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
        "schema": GAUGE_ACTION_SCHEMA,
        "rules": GAUGE_RULES,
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
        "theorem_bindings": THEOREM_BINDINGS,
        "theorem_hypotheses_verified_by_this_artifact":
            False,
        "positive_parent_witness_decider_only":
            True,
        "negative_orbit_decision_available":
            False,
    }


def build_artifact(labels, unit, fusion_rows):
    labels, unit, fusion, identity = (
        _canonical_ring(
            labels, unit, fusion_rows))
    source_scheme, blocks = _source_scheme(
        labels, unit, fusion)
    gauge_action = _gauge_action(
        labels, unit, fusion, blocks)
    based_ring = _identity_reference(identity)
    bound_body = {
        "based_ring": based_ring,
        "source_scheme": source_scheme,
        "gauge_action": gauge_action,
    }
    return {
        "schema": ARTIFACT_SCHEMA,
        "activation": "proposal-only",
        "authority_scope": AUTHORITY_SCOPE,
        "product_authority": False,
        "identity_domain_registry_sha256":
            SPINE.IDENTITY_DOMAIN_REGISTRY_SHA256,
        "based_ring": based_ring,
        "source_scheme": source_scheme,
        "gauge_action": gauge_action,
        "bound_body_sha256": _sha(bound_body),
        "certified_claims": CERTIFIED_CLAIMS,
        "limitations": LIMITATIONS,
    }


def validate_artifact(artifact):
    schema = _schema()
    jsonschema.Draft202012Validator.check_schema(
        schema)
    jsonschema.validate(artifact, schema)
    if (
            artifact.get("schema") !=
                ARTIFACT_SCHEMA or
            artifact.get("activation") !=
                "proposal-only" or
            artifact.get("authority_scope") !=
                AUTHORITY_SCOPE or
            artifact.get("product_authority") is not
                False or
            artifact.get(
                "identity_domain_registry_sha256") !=
                SPINE.IDENTITY_DOMAIN_REGISTRY_SHA256 or
            artifact.get("certified_claims") !=
                CERTIFIED_CLAIMS or
            artifact.get("limitations") !=
                LIMITATIONS):
        raise ValueError(
            "matrix fusion-scheme artifact crosses its proposal boundary")
    reference = artifact["based_ring"]
    REFERENCE.validate_identity_reference(reference)
    identity = reference["canonical_identity"]
    SPINE.validate_based_ring_identity(identity)
    payload = identity["payload"]
    expected = build_artifact(
        payload["labels"],
        payload["unit"],
        payload["N"])
    if CI.canonical_bytes(expected) != CI.canonical_bytes(
            artifact):
        raise ValueError(
            "matrix fusion-scheme artifact differs from independent reconstruction")
    return artifact


def loads_artifact(text):
    artifact = CI.loads_exact_json(text)
    return validate_artifact(artifact)


def load_artifact(path):
    with open(path, "rb") as handle:
        raw = handle.read()
    try:
        text = raw.decode("utf-8")
    except UnicodeError as error:
        raise ValueError(
            "matrix fusion-scheme artifact is not UTF-8") from error
    artifact = loads_artifact(text)
    if raw != CI.canonical_bytes(artifact) + b"\n":
        raise ValueError(
            "matrix fusion-scheme artifact is not one canonical exact-JSON line")
    return artifact
