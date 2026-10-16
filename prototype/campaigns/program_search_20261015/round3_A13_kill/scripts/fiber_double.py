"""Exact finite-group certificate for the A13 counterexample.

Run from the workspace in the <local-python-env> environment. No input is modified.
All numerical certificates use Python integers and fractions, with no floats.
"""
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]


class Dihedral:
    """Dih(C_rotation_order); (a,b) denotes r^a s^b."""

    def __init__(self, rotation_order):
        self.rotation_order = rotation_order
        self.elements = tuple(product(range(rotation_order), range(2)))
        self.order = len(self.elements)
        self.identity = (0, 0)
        self.table = {(x, y): self.multiply(x, y)
                      for x in self.elements for y in self.elements}
        self.inverses = {x: ((-(-1)**x[1]*x[0]) % rotation_order, x[1])
                         for x in self.elements}

    def multiply(self, x, y):
        return ((x[0] + (-1)**x[1]*y[0]) % self.rotation_order,
                (x[1] + y[1]) % 2)

    @staticmethod
    def parity(x):
        return x[0] % 2

    def commutator(self, x, y):
        return self.table[self.table[self.table[x, y], self.inverses[x]],
                          self.inverses[y]]

    def centralizer(self, z):
        return tuple(x for x in self.elements
                     if self.table[x, z] == self.table[z, x])


def hom_counts_by_parity(group, genus):
    """Count Hom(pi_1(Sigma_genus) x Z, group) by quotient homomorphism.

    A bit tuple records a1,b1,...,ag,bg,z. For each possible z, all the
    surface generators lie in its centralizer. Convolution of exact
    commutator histograms imposes the single surface relation.
    """
    result = Counter({bits: 0 for bits in product(range(2), repeat=2*genus+1)})
    for z in group.elements:
        centralizer = group.centralizer(z)
        bracket = {(a, b): Counter() for a, b in product(range(2), repeat=2)}
        for x in centralizer:
            for y in centralizer:
                bracket[group.parity(x), group.parity(y)][group.commutator(x, y)] += 1
        for bits in product(range(2), repeat=2*genus):
            state = Counter({group.identity: 1})
            for handle in range(genus):
                updated = Counter()
                for x, nx in state.items():
                    for y, ny in bracket[bits[2*handle], bits[2*handle+1]].items():
                        updated[group.table[x, y]] += nx*ny
                state = updated
            result[bits+(group.parity(z),)] += state[group.identity]
    return result


def dihedral_spectrum(rotation_order):
    """Exact double spectrum for even rotation order >= 4.

    Two central classes have 4 linear and (n/2-1) degree-2 characters;
    n/2-1 noncentral rotation classes have centralizer C_n;
    two reflection classes have centralizer C_2 x C_2.
    """
    n = rotation_order
    assert n >= 4 and n % 2 == 0
    dims = Counter({1: 8, 2: (n*n-4)//2})
    dims[n//2] += 8
    assert sum(mult*d*d for d, mult in dims.items()) == (2*n)**2
    return Counter({Fraction((2*n)**2, d*d): mult for d, mult in dims.items()})


def moment(spectrum, t):
    return sum(mult*base**t for base, mult in spectrum.items())


def counterexample(k=25):
    rank_c = (64**k+7*52**k)//2
    z2_c = (8128**k+15*6400**k+16*5008**k)//2
    rank_d = 64**k
    z2_d = 8128**k
    delta = z2_c*rank_d-rank_c*z2_d
    residual = 7*1651**k-15*1600**k-16*1252**k
    assert delta == -2**(8*k-1)*residual
    return dict(k=k, group_order=2*20**k, subgroup_order=20**k,
                algebra_dimension=2, rank_C=rank_c, Z2_C=z2_c,
                rank_D=rank_d, Z2_D=z2_d, cross_0=delta,
                normalized_negative_margin=residual)


def main():
    group = Dihedral(20)
    assert all(group.parity(group.table[x, y]) == (group.parity(x)+group.parity(y)) % 2
               for x in group.elements for y in group.elements)
    assert all(group.table[group.table[x, y], z] == group.table[x, group.table[y, z]]
               for x in group.elements for y in group.elements for z in group.elements)
    data = {}
    for genus in (1, 2):
        counts = hom_counts_by_parity(group, genus)
        normalized = {bits: Fraction(count, 20) for bits, count in counts.items()}
        assert all(value.denominator == 1 for value in normalized.values())
        classes = Counter(normalized.values())
        expected = Counter({64: 1, 52: 7}) if genus == 1 else Counter({8128: 1, 6400: 15, 5008: 16})
        assert classes == expected, (genus, classes)
        assert normalized[(0,)*(2*genus+1)] == moment(dihedral_spectrum(10), genus-1)
        assert sum(normalized.values())/2 == moment(dihedral_spectrum(20), genus-1)
        if genus == 2:
            for bits, value in normalized.items():
                assert value == (5008 if bits[-1] else (6400 if any(bits[:-1]) else 8128))
        data[str(genus)] = {
            "normalized_count_histogram": {str(value): mult for value, mult in sorted(classes.items())},
            "records": [{"quotient_bits": list(bits), "hom_count": counts[bits],
                         "hom_count_divided_by_H_order": int(value)}
                        for bits, value in sorted(normalized.items())],
        }
    example = counterexample()
    assert example["cross_0"] < 0
    first_failure = next(k for k in range(1, 26) if counterexample(k)["cross_0"] < 0)
    assert first_failure == 25
    result = {
        "status": "REALIZED_COUNTEREXAMPLE",
        "construction": "G={(g_1,...,g_25) in Dih(C_20)^25: parity(g_i) is independent of i}; K=Dih(C_10)^25",
        "categories": "C=Z(Vec_G), D=Z(Vec_K), A=Fun(G/K)",
        "group_model": "(a,b)*(c,d)=(a+(-1)^b*c mod 20,b+d mod 2); parity(a,b)=a mod 2",
        "counting_method": "Exact centralizer commutator convolution; no floating-point arithmetic",
        "seed_counts": data,
        "counterexample": example,
        "first_failure_in_this_fixed_seed_family": first_failure,
        "family_prefix": [counterexample(k) for k in range(1, 26)],
    }
    (ROOT/"results").mkdir(exist_ok=True)
    (ROOT/"results/fiber_double_certificate.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"status": result["status"], "seed_count_histograms": {
        g: row["normalized_count_histogram"] for g, row in data.items()},
        "counterexample": example}, indent=2))


if __name__ == "__main__":
    main()
