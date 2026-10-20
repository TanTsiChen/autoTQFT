"""Exact local-data obstruction and reverse-transport certificates for round 6.

This does not prove a full-group bound for an unclassified VOA.  The exact
full ranks used here are the two already proved families L(40,1) and D40+.
The new arithmetic checks the same-base pairs and their marked involutions.
"""
from pathlib import Path
import json
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form


ROOT = Path(__file__).resolve().parents[1]


def lattice_basis(rows):
    """Canonical row basis for a rational lattice, by integral column HNF."""
    matrix = sp.Matrix(rows)
    denominator = sp.ilcm(*[entry.q for entry in matrix])
    integral = (denominator * matrix).applyfunc(int)
    return hermite_normal_form(integral.T).T / denominator


def coordinate_inclusion(first, second):
    change = first * second.inv()
    return all(entry.q == 1 for entry in change)


def same_lattice(first, second):
    # Independent of the canonical HNF equality used in the other check.
    return coordinate_inclusion(first, second) and coordinate_inclusion(second, first)


def neighbour(basis, vector):
    pairing = basis * vector.T
    assert all(entry.q == 1 for entry in pairing)
    parity = [int(entry) % 2 for entry in pairing]
    pivot = parity.index(1)
    kernel = sp.eye(basis.rows)
    kernel[pivot, pivot] = 2
    for row, value in enumerate(parity):
        if row != pivot:
            kernel[row, pivot] = -value
    fixed = kernel * basis
    norm = (vector * vector.T)[0]
    assert norm % 4 == 0
    shift = vector / 2
    if norm % 8 == 4:
        shift += basis[pivot, :]
    result = lattice_basis(fixed.col_join(shift))
    gram = result * result.T
    assert gram.det() == 1
    assert all(entry.q == 1 for entry in gram)
    assert all(gram[i, i] % 2 == 0 for i in range(basis.rows))
    return result, fixed, norm


def construction():
    n = 40
    identity = sp.eye(n)
    roots = sp.Matrix.vstack(*[identity[i, :] - identity[n - 1, :]
                              for i in range(n - 1)])
    a_lattice = roots.col_join(4 * identity[n - 1, :])
    u = sp.ones(1, n) / 4 + identity[0, :]
    quarter = lattice_basis(a_lattice.col_join(u))
    d_lattice = roots.col_join(2 * identity[n - 1, :])
    semispin = lattice_basis(d_lattice.col_join(sp.ones(1, n) / 2))

    w = 4 * identity[n - 1, :]
    inverse = 2 * u
    self_quarter = identity[0, :] + identity[1, :] - identity[2, :] - identity[3, :]
    self_semispin = identity[1, :] + identity[2, :] - identity[3, :] - identity[4, :]
    records = []
    for name, basis, self_vector, exchange, target, base_rank, exchange_rank in (
        ("L(40,1)", quarter, self_quarter, w, semispin, 21, 25),
        ("D40+", semispin, self_semispin, inverse, quarter, 25, 21),
    ):
        assert all(entry.q == 1 for entry in self_vector * basis.inv())
        assert all(entry.q == 1 for entry in exchange * basis.inv())
        assert (self_vector * exchange.T)[0] == 0
        # Independence modulo 2L and singularity can be checked without
        # constructing a maximal singular extension of their two-space.
        residues = [self_vector * basis.inv(), exchange * basis.inv()]
        for coefficients in ((1, 0), (0, 1), (1, 1)):
            residue = coefficients[0] * residues[0] + coefficients[1] * residues[1]
            assert any(int(entry) % 2 for entry in residue)
        for vector in (self_vector, exchange, self_vector + exchange):
            assert (vector * vector.T)[0] % 4 == 0

        self_neighbour, fixed_self, self_norm = neighbour(basis, self_vector)
        reflection = sp.eye(n) - self_vector.T * self_vector / 2
        assert reflection * reflection.T == sp.eye(n)
        reflected_basis = basis * reflection
        reflection_hnf_check = lattice_basis(reflected_basis) == self_neighbour
        reflection_coordinate_check = same_lattice(reflected_basis, self_neighbour)
        assert reflection_hnf_check and reflection_coordinate_check
        exchange_neighbour, fixed_exchange, exchange_norm = neighbour(basis, exchange)
        exchange_hnf_check = lattice_basis(target) == exchange_neighbour
        exchange_coordinate_check = same_lattice(target, exchange_neighbour)
        assert exchange_hnf_check and exchange_coordinate_check
        assert (fixed_self * fixed_self.T).det() == 4
        assert (fixed_exchange * fixed_exchange.T).det() == 4
        assert (basis * basis.T).det() == 1

        records.append({
            "base": name,
            "c": n,
            "base_full_rank": base_rank,
            "base_rank_source": "K13_REPORT.tex: quarter-shift family and supplied semispin theorem",
            "independent_singular_residues": True,
            "residue_norms": [int(self_norm), int(exchange_norm)],
            "residue_inner_product": 0,
            "common_maximal_singular_K_dimension": 20,
            "common_hyperplane_H_dimension": 19,
            "same_marked_subgroup_E_rank": 20,
            "E_description": "H times negation; H avoids both indicated involutions",
            "mixed_polynomial_for_both": "0",
            "polar_half_rank_s_for_both": 0,
            "delta_for_both": 0,
            "canonical_rank_for_both": 21,
            "self_neighbour_full_rank": base_rank,
            "exchange_neighbour_full_rank": exchange_rank,
            "self_full_enlargement": base_rank - 21,
            "exchange_full_enlargement": exchange_rank - 21,
            "reflection_hnf_check": reflection_hnf_check,
            "reflection_coordinate_check": reflection_coordinate_check,
            "exchange_hnf_check": exchange_hnf_check,
            "exchange_coordinate_check": exchange_coordinate_check,
        })
    return records


def reverse_diagnostic():
    # Closed expressions here are theorem statements, not claims that the
    # abstract forms or orbit profiles have been realised by holomorphic VOAs.
    return {
        "hypotheses": "Regular orbifold duality Y=X^orb(g), quantum involution z, anomaly-free E on Y, z outside E",
        "definitions": {
            "q": "rank(E)",
            "h": "rank(C_E(z))",
            "d": "q-h=log2(size of the E-conjugacy orbit of z)",
            "s": "half the polar rank of mixed f on C_E(z)",
            "delta": "quadratic defect, as in the canonical transport theorem",
        },
        "reverse_canonical_rank": "1+q-d-s-delta",
        "necessary_inequality": "q <= r2^0(X)+d+s+delta-1",
        "conditional_sufficiency": "d+s+delta <= 1 implies q <= r2^0(X)",
        "if_base_satisfies_B905_and_target_violates": "d+s+delta >= 2+(5c/8-r2^0(X))",
        "unresolved_requirement": "A theorem bounding these orbit and mixed-anomaly defects for every full-group elementary E, or an independent endpoint full-group bound",
        "not_a_KILL": True,
        "universal_full_compensation_proved": False,
    }


def main():
    result = {
        "same_base_separating_pairs": construction(),
        "reverse_transport_diagnostic": reverse_diagnostic(),
        "conclusion": "Same base, charge, specified elementary subgroup, mixed form and canonical rank do not determine the full enlargement. Both endpoints still satisfy B905.",
    }
    destination = ROOT / "results" / "compensation_round6.json"
    destination.write_text(json.dumps(result, indent=2) + "\n")
    print("PASS: two same-base charge-40 separating pairs; four neighbours; HNF and bidirectional coordinate checks")


if __name__ == "__main__":
    main()
