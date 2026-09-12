"""Finite local-model controls with an independent occupation-basis oracle.

The document uses explicit exact matrices. The reference instead applies
spin ladder, clock and Fock occupation rules directly, rightmost factor first.
Neither the lattice interpreter nor the matrix-free compiler builds the oracle.
All basis states and both fermion parities are retained, in the declared order.
"""

import itertools
import math

import numpy as np


FAMILIES = ("spin_one", "qutrit_clock", "mixed_qudit", "fermion_hopping",
            "fermion_pairing", "fermion_qutrit")


def local_kinds(family, sites):
    """Declare the complete finite denominator before allocating any matrix."""
    if family not in FAMILIES or type(sites) is not int or not 3 <= sites <= 10:
        raise ValueError("Local controls require a named family and 3..10 sites.")
    if family == "spin_one":
        kinds = ["S"]*sites
    elif family == "qutrit_clock":
        kinds = ["T"]*sites
    elif family in {"mixed_qudit", "fermion_qutrit"}:
        first = "Q" if family == "mixed_qudit" else "F"
        kinds = [first if i % 2 == 0 else "T" for i in range(sites)]
    else:
        kinds = ["F"]*sites
    dimensions = [3 if k in {"S", "T"} else 2 for k in kinds]
    if not 64 <= math.prod(dimensions) <= 2048:
        raise ValueError("Local qualification declares a complete dimension of 64..2048.")
    return kinds, dimensions


def _spaces():
    half = {"rational": [1, 2]}
    r = {"sqrt": half}
    ir = {"complex": [0, r]}
    minus_ir = {"complex": [0, {"multiply": [-1, r]}]}
    omega = {"complex": [{"rational": [-1, 2]}, {"multiply": [half, {"sqrt": 3}]}]}
    omega_h = {"conjugate": omega}
    matrices = {
        "S": {"Sx": [[0, r, 0], [r, 0, r], [0, r, 0]],
              "Sy": [[0, minus_ir, 0], [ir, 0, minus_ir], [0, ir, 0]],
              "Sz": [[1, 0, 0], [0, 0, 0], [0, 0, -1]],
              "Sz2": [[1, 0, 0], [0, 0, 0], [0, 0, 1]]},
        "T": {"X": [[0, 0, 1], [1, 0, 0], [0, 1, 0]],
              "Xh": [[0, 1, 0], [0, 0, 1], [1, 0, 0]],
              "Z": [[1, 0, 0], [0, omega, 0], [0, 0, omega_h]],
              "Zh": [[1, 0, 0], [0, omega_h, 0], [0, 0, omega]]},
        "Q": {"X": [[0, 1], [1, 0]], "Z": [[1, 0], [0, -1]]},
        "F": {"c": [[0, 1], [0, 0]], "cd": [[0, 0], [1, 0]],
              "n": [[0, 0], [0, 1]]}}
    return {k: {"basis": {"states": list(range(3 if k in {"S", "T"} else 2))},
                **({"parity": [1, -1]} if k == "F" else {}),
                "operators": {name: {"matrix": matrix} for name, matrix in ops.items()}}
            for k, ops in matrices.items()}


def _transitions(kind, operator, value):
    if kind == "S":
        m = 1-value
        if operator in {"Sz", "Sz2"}:
            return [(value, m if operator == "Sz" else m*m)]
        result = []
        for delta in (-1, 1):
            if -1 <= m+delta <= 1:
                amplitude = math.sqrt(2-m*(m+delta))/2
                if operator == "Sy":
                    amplitude *= -1j*delta
                result.append((value-delta, amplitude))
        return result
    if kind == "T":
        if operator in {"X", "Xh"}:
            return [((value+(1 if operator == "X" else -1)) % 3, 1)]
        return [(value, np.exp((1 if operator == "Z" else -1)*2j*np.pi*value/3))]
    if kind == "Q":
        return [(1-value, 1)] if operator == "X" else [(value, 1-2*value)]
    if operator == "n":
        return [(value, value)]
    return [(1-value, 1)] if (operator == "c" and value == 1) or (operator == "cd" and value == 0) else []


def occupation_matrix(kinds, terms, order):
    """Full direct action; Fock signs count occupied preceding fermion sites."""
    dimensions = [3 if kinds[i] in {"S", "T"} else 2 for i in order]
    basis = list(itertools.product(*(range(d) for d in dimensions)))
    index = {ket: i for i, ket in enumerate(basis)}
    positions = {site: p for p, site in enumerate(order)}
    matrix = np.zeros((len(basis), len(basis)), complex)
    for numerator, denominator, support, hc in terms:
        term = np.zeros_like(matrix)
        for column, ket in enumerate(basis):
            current = {ket: complex(numerator)/denominator}
            for site, operator in reversed(support):
                following = {}
                p, kind = positions[site], kinds[site]
                for state, coefficient in current.items():
                    sign = 1
                    if kind == "F" and operator in {"c", "cd"}:
                        sign = (-1)**sum(state[j] for j in range(p) if kinds[order[j]] == "F")
                    for value, amplitude in _transitions(kind, operator, state[p]):
                        out = state[:p]+(value,)+state[p+1:]
                        following[out] = following.get(out, 0)+coefficient*sign*amplitude
                current = following
            for bra, amplitude in current.items():
                term[index[bra], column] += amplitude
        matrix += term+term.conj().T if hc else term
    return matrix if np.any(matrix.imag) else matrix.real.copy()


def make_model(family, seed, sites):
    """Generate exact local inputs and a separately interpreted full matrix."""
    kinds, dimensions = local_kinds(family, sites)
    rng = np.random.default_rng(np.random.SeedSequence([0x4C4F4341, FAMILIES.index(family), seed, sites]))
    regime = seed % 4
    terms = []
    def add(a, b, support, hc=False):
        terms.append((complex(a), b, support, hc))
    def random_int():
        return int(rng.integers(1, 8))
    if family == "spin_one":
        for i in range(sites-1):
            j = random_int()
            for op in ("Sx", "Sy", "Sz"):
                add(-j if regime < 2 else j, 8, [(i, op), (i+1, op)])
        for i in range(sites):
            if regime:
                add(random_int(), 2**(16 if regime == 1 else 3), [(i, "Sz2")])
            if regime == 3:
                add(random_int(), 16, [(i, "Sx")])
    elif family == "qutrit_clock":
        for i in range(sites):
            add(-random_int()+(1j*random_int() if regime > 1 else 0), 8,
                [(i, "Z"), ((i+1) % sites, "Zh")], True)
            if regime:
                add(-random_int(), 2**(16 if regime == 1 else 3), [(i, "X")], True)
    else:
        fermions = [i for i, k in enumerate(kinds) if k == "F"]
        active = fermions[:-2] if family == "fermion_hopping" and regime == 0 else fermions
        for i, kind in enumerate(kinds):
            if kind == "F" and i in active:
                add(int(rng.integers(-4, 5)), 8, [(i, "n")])
            elif kind == "Q":
                add(random_int(), 8, [(i, "Z")])
            elif kind == "T":
                add(-random_int(), 16, [(i, "Z")], True)
                if regime:
                    add(-random_int(), 2**(16 if regime == 1 else 4), [(i, "X")], True)
        for i, j in zip(active, active[1:]+active[:1]):
            if i == j:
                continue
            add(-random_int()+1j*random_int(), 8, [(i, "cd"), (j, "c")], True)
            if family in {"fermion_pairing", "fermion_qutrit"}:
                add(random_int()+1j*random_int(), 2**(16 if regime == 1 else 4),
                    [(i, "cd"), (j, "cd")], True)
                add(random_int(), 8, [(i, "n"), (j, "n")])
        for i in range(sites-1):
            if kinds[i] == "Q":
                add(random_int(), 8, [(i, "X"), (i+1, "X")], True)
            elif kinds[i] == "T" and kinds[i+1] == "Q":
                add(random_int(), 8, [(i, "Z"), (i+1, "Z")], True)
            elif kinds[i] == "F" and kinds[i+1] == "T":
                add(random_int()+1j*random_int(), 16, [(i, "n"), (i+1, "X")], True)
    names = [f"s{i:02d}" for i in range(sites)]
    order = list(range(sites)) if seed % 2 == 0 else list(reversed(range(sites)))
    spaces = _spaces()
    document = {"format": "lattice-model@v2", "id": "generated_local_ed_control",
        "units": {"energy": "E0", "length": "a"},
        "lattice": {"vectors": [[1]], "basis": [{"id": name, "position": [{"rational": [i, sites]}]}
                     for i, name in enumerate(names)]},
        "local_spaces": {k: spaces[k] for k in sorted(set(kinds))},
        "assignment": dict(zip(names, kinds)),
        "reference_order": {"axes": [0], "basis": [names[i] for i in order]},
        "domains": {"cell": {"members": names, "patterns": [{"id": "r", "members": {
            name: {"basis": name, "offset": [0]} for name in names}}]}},
        "terms": [{"id": f"t{i}", "domain": "cell", "coefficient": {"complex": [
                    {"rational": [int(a.real), b]}, {"rational": [int(a.imag), b]}]},
                   "operators": [[kinds[site], op, names[site]] for site, op in support],
                   **({"hc": True} if hc else {})} for i, (a, b, support, hc) in enumerate(terms)],
        "instance": {"shape": [1], "periodic": [False], "parameters": {}}}
    return document, occupation_matrix(kinds, terms, order), {
        "local_dimensions": [dimensions[i] for i in order], "regime": regime,
        "reference_order": order, "fermionic_sites": len([k for k in kinds if k == "F"]),
        "oracle": "complete direct spin/clock/Fock occupation action; no lattice interpreter"}
