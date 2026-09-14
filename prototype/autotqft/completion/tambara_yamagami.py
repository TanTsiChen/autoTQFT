"""Complete normal-basis TY fusion coordinates, without validity authority.

The supplied group law, bicharacter and tau/character table are untrusted.
Materialization does not prove a category, braiding, identity or census.
"""

from copy import deepcopy

from sympy import I, Rational

from autotqft.backends import exact_algebraic as EXACT
from autotqft.verification import scalar_spec as SPEC


# scientific-ref:Turaev_Vainerman_TY_associator@arxiv_1009_1798v2
def fusion_data(group, products, character, tau_over_character):
    """Return all N and nonunit F coordinates; the first group label is unit.

    Tables are indexed by pairs of group labels. In particular, the final
    table is tau * chi(e,f)**(-1), not tau * chi(e,f). These coincide for
    elementary-2 groups but not in general. Every returned value is owned.
    """
    group = tuple(group)
    if (not group or any(type(a) is not str or not a or "|" in a or a == "m"
                         for a in group) or len(set(group)) != len(group)):
        raise ValueError("TY group labels must be distinct nonempty strings without m or |")
    pairs = {(a, b) for a in group for b in group}
    if (any(set(table) != pairs for table in
            (products, character, tau_over_character)) or
            any(value not in group for value in products.values())):
        raise ValueError("TY group product and character tables must cover every pair")
    labels = (*group, "m")
    fusion = {
        (a, b): (group if a == b == "m" else
                 ("m",) if "m" in (a, b) else (products[a, b],))
        for a in labels for b in labels}
    rows = [[a, b, c, 1] for a in labels for b in labels for c in fusion[a, b]]
    values = {}
    for a in labels[1:]:
        for b in labels[1:]:
            for c in labels[1:]:
                for e in fusion[a, b]:
                    for d in fusion[e, c]:
                        for f in fusion[b, c]:
                            if d not in fusion[a, f]:
                                continue
                            if a != "m" and b == "m" and c != "m":
                                value = character[a, c]
                            elif a == c == "m" and b != "m":
                                value = character[b, d]
                            elif a == b == c == "m":
                                value = tau_over_character[e, f]
                            else:
                                value = {"rat": [1, 1]}
                            values["|".join((a, b, c, d, e, f))] = deepcopy(value)
    return rows, values


def cyclic_four_fusion(pairing_parameter: int, tau_sign: int):
    """Materialize one complete TY(C4) N/F, still requiring exact verification."""
    if (type(pairing_parameter) is not int or pairing_parameter not in (1, 3) or
            type(tau_sign) is not int or tau_sign not in (-1, 1)):
        raise ValueError("TY(C4) requires pairing 1 or 3 and tau sign -1 or 1")
    group = tuple(str(a) for a in range(4))
    roots = [EXACT.serialize(I**e) for e in range(4)]
    scaled = [EXACT.serialize(Rational(tau_sign, 2) * I**e) for e in range(4)]
    phases = {(a, b): pairing_parameter * int(a) * int(b) % 4
              for a in group for b in group}
    rows, values = fusion_data(
        group, {(a, b): str((int(a) + int(b)) % 4) for a, b in phases},
        {key: roots[e] for key, e in phases.items()},
        {key: scaled[-e % 4] for key, e in phases.items()})
    spec = dict(schema="spec@v3", indexing="scalar@v1", ring="TY-C4",
                cat="TY-C4-p%d-sign%d" % (pairing_parameter, tau_sign),
                labels=[*group, "m"], unit="0", N=rows, F=values, R={},
                unrecognised=[], multiplicity_free=True)
    SPEC.validate_complete_fusion(spec)
    return spec
