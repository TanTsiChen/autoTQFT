"""Exact dimension supports for the odd-q PSL2 construction of arXiv:2103.14316."""
from itertools import product
from math import prod
from pathlib import Path
import json
import sympy as sp


def supports(dimensions):
    return {frozenset(map(int, sp.factorint(d))) for d in dimensions}


def merge(families):
    result = {frozenset()}
    for family in families:
        result = {a | b for a in result for b in family}
    return result


def dimensions(q):
    assert q > 5 and sp.isprime(q)
    epsilon = 1 if q % 4 == 1 else -1
    ordinary = {1, q, q-1, q+1, (q+epsilon)//2}
    # Unipotent centralizers are abelian of order q; regular tori are cyclic.
    # Involutions have dihedral centralizers, with degrees 1 and 2. The
    # latter mixed product equals an already included regular-torus size.
    classes = {(q*q-1)//2, q*(q-1), q*(q+1), q*(q+epsilon)//2}
    return ordinary, ordinary | classes


if __name__ == '__main__':
    parameters = [29, 67, 157, 227]
    rows = []
    char_families, double_families = [], []
    for q in parameters:
        ordinary, double = dimensions(q)
        char_families.append(supports(ordinary))
        double_families.append(supports(double))
        rows.append(dict(q=q, character_dimensions=sorted(ordinary), double_dimensions=sorted(double),
                         unipotent_dimension=(q*q-1)//2))
    char_supports, double_supports = merge(char_families), merge(double_families)
    rho = set.union(*(set(s) for s in double_supports))
    result = dict(parameters=parameters, factors=rows, rho=sorted(rho),
                  sigma_character=max(map(len, char_supports)),
                  sigma_double=max(map(len, double_supports)),
                  double_witness=prod((q*q-1)//2 for q in parameters))
    assert len(rho) == 14 and result['sigma_character'] == 6 and result['sigma_double'] == 10
    (Path(__file__).resolve().parents[1] / 'results/psl2_extremal.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
