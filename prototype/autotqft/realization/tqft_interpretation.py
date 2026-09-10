"""Qualified physical interpretation of a deliberately bounded category profile.

The category evidence owner establishes complete N/F/R validity. This consumer
checks additional structure for strict pointed V4 sign presentations and
derives conditional bosonic 2+1D modular-TQFT data. It selects no Hamiltonian,
numerical study, absolute chiral central charge or scientific admission.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product

from autotqft.realization.category_input import export_category_input
from autotqft.verification.scalar_spec import validate_complete


PROFILE = "strict-pointed-v4-positive-ribbon@v1"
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
    value = Fraction(value)
    return value.numerator if value.denominator == 1 else {
        "rational": [value.numerator, value.denominator]}


def _multiply(left, right):
    return [[sum(a*b for a, b in zip(row, column))
             for column in zip(*right)] for row in left]


def pointed_v4_genus_dimension(genus):
    """Closed oriented vacuum-surface prediction for this modular profile.

    This is 4**g, not a claim about a finite lattice or a surface with boundaries,
    punctures or defects. The caller must first establish profile applicability.
    """
    if type(genus) is not int or genus < 0:
        raise ValueError("Genus must be a nonnegative integer.")
    return 4**genus


def derive_pointed_v4(spec):
    """Check the selected extra structure and derive data in the supplied order.

    This mathematical consumer does not establish retained category validity.
    Use interpret_retained_category for evidence-bound proposal inputs. Labels
    and source names have no semantics; fusion determines the group operation.
    """
    validate_complete(spec)
    labels = spec["labels"]

    def unavailable(reason, *, status="unsupported", **diagnostics):
        return {"profile": PROFILE, "status": status, "reason": reason,
                "diagnostics": diagnostics, "derived_data": None}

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
    if any(value != {"rat": [1, 1]} for value in spec["F"].values()):
        return unavailable("The current interpretation requires the supplied strict F=1 gauge.")
    r = {}
    for a, b in product(labels, repeat=2):
        raw = {"rat": [1, 1]} if unit in (a, b) else spec["R"][f"{a}|{b}|{fusion[a, b]}"]
        if raw not in ({"rat": [1, 1]}, {"rat": [-1, 1]}):
            return unavailable("The current interpretation requires real sign braiding.")
        r[a, b] = raw["rat"][0]
    if any(r[fusion[a, b], c] != r[a, c]*r[b, c] or
           r[a, fusion[b, c]] != r[a, b]*r[a, c]
           for a, b, c in product(labels, repeat=3)):
        return unavailable("Braiding is not a bicharacter in the supplied strict gauge.",
                           status="inapplicable")

    twists = {a: r[a, a] for a in labels}
    if any(twists[fusion[a, b]] != r[a, b]*r[b, a]*twists[a]*twists[b]
           for a, b in product(labels, repeat=2)):
        return unavailable("The chosen twist does not satisfy ribbon balancing.",
                           status="inapplicable")
    transparent = [a for a in labels if all(r[a, b]*r[b, a] == 1 for b in labels)]
    if transparent != [unit]:
        return unavailable("Nontrivial transparent objects prevent this modular interpretation.",
                           status="inapplicable", transparent_simple_objects=transparent)
    s = [[Fraction(r[a, b]*r[b, a], 2) for b in labels] for a in labels]
    identity = [[int(i == j) for j in range(4)] for i in range(4)]
    s_squared = _multiply(s, s)
    xi = Fraction(sum(twists.values()), 2)
    st = [[s[i][j]*twists[b] for j, b in enumerate(labels)] for i in range(4)]
    if (s_squared != identity or xi not in (1, -1) or
            _multiply(_multiply(st, st), st) != [[xi*x for x in row] for row in s_squared]):
        return unavailable("Exact modular consistency checks failed.", status="inapplicable")

    return {
        "profile": PROFILE, "status": "interpreted", "reason": None,
        "physical_scope": {
            "spacetime_dimension": "2+1", "type": "bosonic_unitary_modular",
            "unitary_structure": "Orthonormal one-dimensional fusion spaces; F=1 and unit-modulus R.",
            "rigidity_and_ribbon": "Self-duals; evaluation/coevaluation and positive pivotal dimensions equal one; theta(a)=R(a,a).",
            "framing_convention": "S normalized by D; topological T is diag(theta), without an absolute framing phase.",
        },
        "derived_data": {
            "labels": list(labels), "unit": unit, "vacuum_index": labels.index(unit),
            "fusion_table": [[fusion[a, b] for b in labels] for a in labels],
            "duals": list(labels), "quantum_dimensions": [1]*4,
            "total_quantum_dimension": 2,
            "R_table": [[r[a, b] for b in labels] for a in labels],
            "normalized_S": [[_number(x) for x in row] for row in s],
            "twists": [twists[a] for a in labels],
            "topological_T": [[twists[a] if i == j else 0 for j in range(4)]
                              for i, a in enumerate(labels)],
            "multiplicative_central_charge": _number(xi),
            "chiral_central_charge_mod_8": 0 if xi == 1 else 4,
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
        "checks": {"fusion_products": 16, "bicharacter_equations": 128,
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
    if profile != PROFILE:
        result = {"profile": profile, "status": "unsupported",
                  "reason": "No implemented interpreter for the requested profile.",
                  "derived_data": None}
    else:
        result = derive_pointed_v4(category["complete_presentation"])
    return {
        **result,
        "retained_result_reference": category["retained_result_reference"],
        "complete_presentation_reference": category["retained_result"]["body"]["artifacts"]["complete_presentation"],
        "category_verification": "Reopened by the public evidence owner; this consumer does not replace verification.",
    }
