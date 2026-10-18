"""Cyclic-double construction sample for scientific review, not a live proposer.

Generate two reviewed-size operator representations without loading a model
template. The target matcher checks a supplied coordinate/gauge witness; it
does not verify a category or search for a center decomposition. The separate
integer-group action is a finite transcription oracle, not a phase verifier.
"""

from collections import defaultdict
from fractions import Fraction
from itertools import product

import sympy as sp

from autotqft.lattice.model import interpret
from autotqft.verification.scalar_spec import validate_complete
from autotqft.evidence.category_contract import same_symbol_coordinates


def review_order(order):
    if type(order) is not int or order not in (2, 3):
        raise ValueError("This construction review implements orders 2 and 3 only.")


def character_value(order, exponent):
    """Exact Cartesian roots for the two selected local representations."""
    review_order(order)
    exponent %= order
    if exponent == 0:
        return 1
    if order == 2:
        return -1
    return {"complex": [
        {"rational": [-1, 2]},
        {"multiply": [{"rational": [1 if exponent == 1 else -1, 2]}, {"sqrt": 3}]},
    ]}


def match_output(spec, coordinates, order):
    """Check complete N/F/R against a declared (flux, charge) coordinate map.

    A successful result establishes this exact presentation match only.
    Category validity and retained provenance must come from the public reader.
    """
    review_order(order)
    validate_complete(spec)
    if (not isinstance(coordinates, dict) or set(coordinates) != set(spec["labels"]) or
            any(not isinstance(c, (tuple, list)) or len(c) != 2 or
                any(type(x) is not int or not 0 <= x < order for x in c)
                for c in coordinates.values())):
        raise ValueError("Supply one explicit finite flux/charge pair per label.")
    reverse = {tuple(c): label for label, c in coordinates.items()}
    if set(reverse) != set(product(range(order), repeat=2)):
        raise ValueError("The coordinate witness must be a bijection onto Z_n x Z_n.")
    fusion = {
        (a, b, reverse[((x[0]+y[0]) % order, (x[1]+y[1]) % order)], 1)
        for a, x in coordinates.items() for b, y in coordinates.items()
    }
    if (tuple(coordinates[spec["unit"]]) != (0, 0) or
            {tuple(row) for row in spec["N"] if row[3]} != fusion):
        return False
    expected_spec = dict(spec, F={key: {"rat": [1,1]} for key in spec["F"]}, R={})
    # scientific-ref:Kitaev_cyclic_double_construction@arxiv_quant_ph_9707021v1
    # In this supplied gauge R(a,b)=chi_charge_b(flux_a). No relabeling or
    # gauge search is implicit; equal rank, fusion or S is insufficient.
    for a, b, c, _ in fusion:
        if a == spec["unit"] or b == spec["unit"]:
            continue
        exponent = (coordinates[a][0]*coordinates[b][1]) % order
        expected = ({"rat": [1, 1]} if exponent == 0 else
                    {"rat": [-1, 1]} if order == 2 else
                    {"coeffs": [1, 1, 1], "root_order": "real_imag_lex_exact@v1",
                     "root_index": 2 if exponent == 1 else 1})
        expected_spec["R"]["|".join((a,b,c))] = expected
    return (same_symbol_coordinates(spec, expected_spec, "F") and
            same_symbol_coordinates(spec, expected_spec, "R"))


def model_definition(order, shape=(2, 2)):
    """Generate -sum_v P_v -sum_p Q_p on the selected rectangular torus.

    Orders 2/3 and extents >=2 delimit this review example, not the physical
    contract or a no-realization claim. The energy unit fixes both weights to
    one; arbitrary couplings remain available through the existing contract.
    """
    review_order(order)
    if (not isinstance(shape, (tuple, list)) or len(shape) != 2 or
            any(type(x) is not int or x < 2 for x in shape)):
        raise ValueError("This cellulation review requires two integer extents >=2.")
    operators = {}
    for k in range(order):
        operators[f"X{k}"] = {"matrix": [
            [int(row == (col+k) % order) for col in range(order)] for row in range(order)]}
        operators[f"Z{k}"] = {"matrix": [
            [character_value(order, k*col) if row == col else 0
             for col in range(order)] for row in range(order)]}
    supports = {
        "vertices": {"east": ("h", [0, 0]), "west": ("h", [-1, 0]),
                     "north": ("v", [0, 0]), "south": ("v", [0, -1])},
        "faces": {"bottom": ("h", [0, 0]), "right": ("v", [1, 0]),
                  "top": ("h", [0, 1]), "left": ("v", [0, 0])},
    }
    domains = {name: {"members": list(members), "patterns": [{"id": "cell", "members": {
        member: {"basis": basis, "offset": offset} for member, (basis, offset) in members.items()
    }}]} for name, members in supports.items()}
    terms = []
    # scientific-ref:Kitaev_cyclic_double_construction@arxiv_quant_ph_9707021v1
    # P_v is the average over gauge transformations; Q_p is the discrete
    # Fourier projector onto zero oriented flux. Reversing the vertex group
    # generator relative to the cited convention leaves its full average fixed.
    for domain, letter, signs in (("vertices", "X", (1, -1, 1, -1)),
                                  ("faces", "Z", (1, 1, -1, -1))):
        for k in range(order):
            terms.append({"id": f"{domain}_{k}", "domain": domain,
                          "coefficient": {"rational": [-1, order]},
                          "operators": [["Q", f"{letter}{(sign*k) % order}", member]
                                        for member, sign in zip(supports[domain], signs)]})
    return {
        "format": "lattice-model@v2", "id": f"cyclic_double_order_{order}_review",
        "units": {"energy": "E0", "length": "a"},
        "lattice": {"vectors": [[1, 0], [0, 1]], "basis": [
            {"id": "h", "position": [{"rational": [1, 2]}, 0]},
            {"id": "v", "position": [0, {"rational": [1, 2]}]}]},
        "local_spaces": {"Q": {"basis": {"states": list(range(order))}, "operators": operators}},
        "assignment": {"h": "Q", "v": "Q"}, "domains": domains, "terms": terms,
        "instance": {"shape": list(shape), "periodic": [True, True]},
    }


def group_action(state, order, shape):
    """Independent integer gauge averaging and zero-flux indicator, weights one.

    The source formula fixes factor index 2*(x+Lx*y)+direction. This oracle
    does not read constructor domains, local matrices or interpreted terms.
    """
    lx, ly = shape
    def edge(x, y, direction):
        return 2*((x % lx)+lx*(y % ly))+direction
    result = defaultdict(Fraction)
    for y in range(ly):
        for x in range(lx):
            for g in range(order):
                out = list(state)
                for index, sign in ((edge(x, y, 0), 1), (edge(x-1, y, 0), -1),
                                    (edge(x, y, 1), 1), (edge(x, y-1, 1), -1)):
                    out[index] = (out[index]+sign*g) % order
                result[tuple(out)] -= Fraction(1, order)
            flux = (state[edge(x, y, 0)]+state[edge(x+1, y, 1)]-
                    state[edge(x, y+1, 0)]-state[edge(x, y, 1)]) % order
            if flux == 0:
                result[state] -= 1
    return {ket: value for ket, value in result.items() if value}


def check_all_columns(document, order, shape):
    """Compare the whole finite operator; no spectral agreement shortcut."""
    model = interpret(document)
    expected_factors = tuple(((x, y), direction) for y in range(shape[1])
                             for x in range(shape[0]) for direction in ("h", "v"))
    if model.geometry.factors != expected_factors:
        raise ValueError("The source formula's declared basis map changed.")
    checked = 0
    for ket in model.full_basis():
        expected, actual = group_action(ket, order, shape), model.column(ket)
        if any(sp.expand(actual.get(bra, 0)-expected.get(bra, 0)) != 0
               for bra in expected.keys() | actual.keys()):
            raise ValueError("The interpreted operator differs from the integer-group formula.")
        checked += 1
    return {"status": "all_columns_match", "column_count": checked,
            "scope": "this finite definition and basis; no phase or target acceptance"}
