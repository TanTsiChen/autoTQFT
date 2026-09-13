"""Qualified physical interpretation of a deliberately bounded category profile.

The category evidence owner establishes complete N/F/R validity. This consumer
checks additional structure for pointed V4 presentations and
derives conditional bosonic 2+1D modular-TQFT data. It selects no Hamiltonian,
numerical study, absolute chiral central charge or scientific admission.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product

from sympy import I, expand

from autotqft.realization.category_input import export_category_input
from autotqft.verification.scalar_spec import validate_complete


PROFILE = "strict-pointed-v4-positive-ribbon@v1"
FOURTH_ROOT_PROFILE = "pointed-v4-fourth-root-positive-ribbon@v1"
PROFILES = (PROFILE, FOURTH_ROOT_PROFILE)
SOURCES = {
    "pointed_structure": "https://arxiv.org/abs/2005.05243v1",
    "ribbon_and_modular_data": "https://math.mit.edu/~etingof/egnobookfinal.pdf",
    "entropy": "https://arxiv.org/abs/hep-th/0510092v2",
}


class InterpretationUnavailable(ValueError):
    """A valid category is outside, or fails a premise of, this interpretation."""

    def __init__(self, interpretation):
        self.interpretation = interpretation
        super().__init__(interpretation["reason"])


def _number(value):
    if value in (I, -I):
        return {"coeffs": [1, 0, 1], "root_order": "real_imag_lex_exact@v1",
                "root_index": 2 if value == I else 1}
    value = Fraction(value)
    return value.numerator if value.denominator == 1 else {
        "rational": [value.numerator, value.denominator]}


def _multiply(left, right):
    return [[expand(sum(a*b for a, b in zip(row, column)))
             for column in zip(*right)] for row in left]


def _fourth_root(value):
    """Decode only exact canonical fourth roots; do not round other roots."""
    for root in (1, I, -1, -I):
        encoded = {"rat": [root, 1]} if root in (1, -1) else _number(root)
        if value == encoded:
            return root
    return None


def pointed_v4_genus_dimension(genus):
    """Closed oriented vacuum-surface prediction for this modular profile.

    This is 4**g, not a claim about a finite lattice or a surface with boundaries,
    punctures or defects. The caller must first establish profile applicability.
    """
    if type(genus) is not int or genus < 0:
        raise ValueError("Genus must be a nonnegative integer.")
    return 4**genus


def derive_pointed_v4(spec, *, profile=PROFILE):
    """Check the selected extra structure and derive data in the supplied order.

    This mathematical consumer requires coherent complete N/F/R from category
    verification; validate_complete checks representation, not the pentagon
    or hexagons. Unit-modulus F/R provide the orthonormal pointed unitary
    structure. The canonical positive spherical structure has d(a)=1 and
    theta(a)=R(a,a), including nontrivial associators (EGNO 8.4, 8.15, 9.5).
    This consumer does not establish retained category validity.
    Use interpret_retained_category for evidence-bound proposal inputs. Labels
    and source names have no semantics; fusion determines the group operation.
    """
    validate_complete(spec)
    labels = spec["labels"]

    def unavailable(reason, *, status="unsupported", **diagnostics):
        return {"profile": profile, "status": status, "reason": reason,
                "diagnostics": diagnostics, "derived_data": None}

    if profile not in PROFILES:
        return unavailable("No implemented interpreter for the requested profile.")
    if len(labels) != 4:
        return unavailable("This interpretation requires four invertible simple objects.")
    unit = spec["unit"]
    fusion = {}
    for a, b, c, multiplicity in spec["N"]:
        if multiplicity != 1 or (a, b) in fusion:
            return unavailable("Fusion is outside the multiplicity-free pointed profile.")
        fusion[a, b] = c
    if len(fusion) != 16 or any(
            fusion.get((a, unit)) != a or fusion.get((unit, a)) != a or
            fusion.get((a, a)) != unit for a in labels):
        return unavailable("Fusion is not the elementary abelian group of order four.")
    if any(fusion[fusion[a, b], c] != fusion[a, fusion[b, c]] or
           fusion[a, b] != fusion[b, a] for a, b, c in product(labels, repeat=3)):
        return unavailable("The supplied fusion operation is not the required group.")
    strict = profile == PROFILE
    if strict and any(value != {"rat": [1, 1]} for value in spec["F"].values()):
        return unavailable("The current interpretation requires the supplied strict F=1 gauge.")
    if not strict and any(_fourth_root(value) is None for value in spec["F"].values()):
        return unavailable("This profile requires exact fourth-root F phases in the supplied gauge.")
    r = {}
    for a, b in product(labels, repeat=2):
        raw = {"rat": [1, 1]} if unit in (a, b) else spec["R"][f"{a}|{b}|{fusion[a, b]}"]
        if strict and raw not in ({"rat": [1, 1]}, {"rat": [-1, 1]}):
            return unavailable("The current interpretation requires real sign braiding.")
        r[a, b] = _fourth_root(raw)
        if r[a, b] is None:
            return unavailable("This profile requires exact fourth-root R phases in the supplied gauge.")
    if strict and any(r[fusion[a, b], c] != r[a, c]*r[b, c] or
           r[a, fusion[b, c]] != r[a, b]*r[a, c]
           for a, b, c in product(labels, repeat=3)):
        return unavailable("Braiding is not a bicharacter in the supplied strict gauge.",
                           status="inapplicable")

    monodromy = {(a, b): r[a, b]*r[b, a] for a, b in product(labels, repeat=2)}
    if (any(value not in (1, -1) for value in monodromy.values()) or
            any(monodromy[fusion[a, b], c] != monodromy[a, c]*monodromy[b, c] or
                monodromy[a, fusion[b, c]] != monodromy[a, b]*monodromy[a, c]
                for a, b, c in product(labels, repeat=3))):
        return unavailable("Monodromy is not the required V4 sign bicharacter.", status="inapplicable")
    twists = {a: r[a, a] for a in labels}
    if any(twists[fusion[a, b]] != r[a, b]*r[b, a]*twists[a]*twists[b]
           for a, b in product(labels, repeat=2)):
        return unavailable("The chosen twist does not satisfy ribbon balancing.",
                           status="inapplicable")
    transparent = [a for a in labels if all(r[a, b]*r[b, a] == 1 for b in labels)]
    if transparent != [unit]:
        return unavailable("Nontrivial transparent objects prevent this modular interpretation.",
                           status="inapplicable", transparent_simple_objects=transparent)
    s = [[Fraction(int(monodromy[a, b]), 2) for b in labels] for a in labels]
    identity = [[int(i == j) for j in range(4)] for i in range(4)]
    s_squared = _multiply(s, s)
    xi = expand(Fraction(1, 2)*sum(twists.values()))
    st = [[s[i][j]*twists[b] for j, b in enumerate(labels)] for i in range(4)]
    if (s_squared != identity or xi not in (1, I, -1, -I) or
            _multiply(_multiply(st, st), st) != [[xi*x for x in row] for row in s_squared]):
        return unavailable("Exact modular consistency checks failed.", status="inapplicable")

    return {
        "profile": profile, "status": "interpreted", "reason": None,
        "physical_scope": {
            "spacetime_dimension": "2+1", "type": "bosonic_unitary_modular",
            "unitary_structure": ("Orthonormal one-dimensional fusion spaces; F=1 and unit-modulus R." if strict else
                                  "Orthonormal one-dimensional fusion spaces; every supplied F/R coefficient is an exact unit-modulus fourth root."),
            "rigidity_and_ribbon": ("Self-duals; evaluation/coevaluation and positive pivotal dimensions equal one; theta(a)=R(a,a)." if strict else
                                    "Self-duals with associator-compatible rigidity; the canonical positive spherical structure has d(a)=1 and theta(a)=R(a,a). Nontrivial F does not permit setting all duality maps to one."),
            "framing_convention": "S normalized by D; topological T is diag(theta), without an absolute framing phase.",
        },
        "derived_data": {
            "labels": list(labels), "unit": unit, "vacuum_index": labels.index(unit),
            "fusion_table": [[fusion[a, b] for b in labels] for a in labels],
            "duals": list(labels), "quantum_dimensions": [1]*4,
            "total_quantum_dimension": 2,
            "R_table": [[_number(r[a, b]) for b in labels] for a in labels],
            "normalized_S": [[_number(x) for x in row] for row in s],
            "twists": [_number(twists[a]) for a in labels],
            "topological_T": [[_number(twists[a]) if i == j else 0 for j in range(4)]
                              for i, a in enumerate(labels)],
            "multiplicative_central_charge": _number(xi),
            "chiral_central_charge_mod_8": (1, I, -1, -I).index(xi)*2,
            "absolute_chiral_central_charge": None,
            "transparent_simple_objects": transparent,
            "lagrangian_subgroups_in_this_profile": [[unit, a] for a in labels
                                                       if a != unit and twists[a] == 1],
            "closed_surface_ground_space": {
                "genus_formula": "4**g for a nonnegative integer genus g",
                "examples": [{"genus": g, "dimension": pointed_v4_genus_dimension(g)}
                             for g in (0, 1, 2)],
                "assumptions": "Closed connected oriented vacuum surface, no punctures, boundaries or defects; a realization in the gapped topological regime.",
                "finite_lattice_exact_degeneracy": "not_implied",
            },
            "topological_entanglement_entropy": {
                "gamma_nats": {"log_base": "e", "argument": 2},
                "entropy_convention": "von Neumann; S(A)=alpha*boundary_length-gamma+corrections",
                "assumptions": "Vacuum-sector ground state and contractible disk; region/complement scales large compared with the correlation length; controlled boundary corrections.",
                "discrimination": "Total quantum dimension only; equal gamma does not identify equal TQFTs.",
            },
        },
        "checks": {"fusion_products": 16,
                   **({"bicharacter_equations": 128} if strict else {
                       "monodromy_bicharacter_equations": 128,
                       "unit_modulus_F_coordinates": len(spec["F"]),
                       "unit_modulus_R_coordinates": len(spec["R"]),
                       "nontrivial_associator_in_supplied_gauge": any(
                           value != {"rat": [1, 1]} for value in spec["F"].values()),
                       "coherence": "Required from category verification; not reverified by this consumer."}),
                   "balancing_equations": 16, "S_unitarity": True,
                   "projective_modular_relation": True, "positive_dimensions": True},
        "limitations": [
            "These are conditional theory predictions, not lattice measurements or a realization certificate.",
            "The anyon data do not fix an absolute chiral central charge or invertible sector.",
            "No lattice family, Hamiltonian, numerical geometry or expected state count is prescribed.",
            "Unavailable profile interpretation does not invalidate a verified category or rule out realization.",
        ],
        "sources": dict(SOURCES),
    }


def interpret_retained_category(retained_root, *, profile=PROFILE):
    """Derive a separately bound target through the public retained-data reader."""
    category = export_category_input(retained_root)
    if profile not in PROFILES:
        result = {"profile": profile, "status": "unsupported",
                  "reason": "No implemented interpreter for the requested profile.",
                  "derived_data": None}
    else:
        result = derive_pointed_v4(category["complete_presentation"], profile=profile)
    return {
        **result,
        "retained_result_reference": category["retained_result_reference"],
        "complete_presentation_reference": category["retained_result"]["body"]["artifacts"]["complete_presentation"],
        "category_verification": "Reopened by the public evidence owner; this consumer does not replace verification.",
    }


def check_supplied_interpretation(raw, category):
    """Bind a supplied physical interpretation without claiming its qualification.

    The interpretation owner supplies its scientific checks and scope. This
    input reader enforces exact category association and explicit nonpredictions;
    a status string or matching hash does not establish physical correctness.
    """
    from autotqft.evidence.exact_json import loads_exact_json
    document = loads_exact_json(raw.decode("utf-8"))
    if (not isinstance(document, dict) or
            document.get("retained_result_reference") != category["retained_result_reference"] or
            document.get("complete_presentation_reference") != category["retained_result"]["body"]["artifacts"]["complete_presentation"]):
        raise ValueError("A supplied interpretation must bind the selected retained result and complete presentation.")
    if (document.get("status") not in {"interpreted", "unsupported", "inapplicable", "unresolved"}
            or not isinstance(document.get("profile"), str) or not document["profile"].strip()):
        raise ValueError("A supplied interpretation needs a named scope and an explicit status.")
    if document["status"] == "interpreted":
        if (not isinstance(document.get("derived_data"), dict) or
                not document.get("checks") or not document.get("limitations") or
                not (document.get("physical_scope") or document.get("physical_structure"))):
            raise ValueError("Supplied predictions need their checks, physical structure/scope and limitations.")
    elif document.get("derived_data") is not None:
        raise ValueError("An unavailable interpretation cannot supply positive derived predictions.")
    return document
