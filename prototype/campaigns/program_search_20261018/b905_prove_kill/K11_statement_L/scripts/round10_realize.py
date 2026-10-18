"""Exact completion obstructions for the saved round-nine lattice images.

The finite lift enumeration uses canonical global negation. It covers all
phases on the specified images, but is not an enumeration of all lattices.
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import hashlib
import json
import sys

import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form

from lattice_exact import (binary_basis, binary_kernel, binary_span, bits,
    cocycle, f_coeff, f_eval, integral, mask, matrix_json, solve_binary)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round10"


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def combination(word, rows):
    result = 0
    for i, row in enumerate(rows):
        if word >> i & 1:
            result ^= row
    return result


def anf(table):
    values = list(table)
    n = (len(values)-1).bit_length()
    for i in range(n):
        for v in range(len(values)):
            if v >> i & 1:
                values[v] ^= values[v ^ (1 << i)]
    return [i for i, v in enumerate(values) if v]


def local_equations(S, C):
    equations = []
    fs = [f_coeff(C, s) for s in S]
    for j, s in enumerate(S):
        for l in range(8):
            equations.append((mask((sp.eye(8)+s)[:, l]) << (8*j), f_eval(fs[j], s[:, l])))
        for k in range(j):
            for l in range(8):
                coefficients = (mask((S[k]-sp.eye(8))[:, l]) << (8*j)) ^ (
                    mask((sp.eye(8)-s)[:, l]) << (8*k))
                rhs = f_eval(fs[k], s[:, l]) ^ f_eval(fs[j], S[k][:, l])
                equations.append((coefficients, rhs))
    return equations


def quadratic_hyperplane(table, n):
    best = None
    for functional in range(1, 1 << n):
        U = binary_kernel([functional], n)
        restricted = [table[x] for x in binary_span(U)]
        monomials = anf(restricted)
        if any(x.bit_count() > 2 for x in monomials):
            continue
        rows = [sum((restricted[(1 << i) | (1 << j)] ^ restricted[1 << i]
                     ^ restricted[1 << j]) << j for j in range(n-1) if i != j)
                for i in range(n-1)]
        rank = len(binary_basis(rows))
        bound = n-rank//2
        candidate = {"functional": functional, "basis": U,
            "restricted_anf": monomials, "polar_rows": rows, "polar_rank": rank,
            "hyperplane_dimension": n-1, "isotropic_dimension_bound": n-1-rank//2,
            "rank_cost_bound": bound}
        radical = binary_kernel(rows, n-1)
        candidate["radical_basis"] = radical
        candidate["radical_values"] = [restricted[v] for v in radical]
        candidate["gauss_sum"] = sum(1-2*x for x in restricted)
        if best is None or bound < best["rank_cost_bound"]:
            best = candidate
        if bound <= 5:
            return candidate
    return best


def hamming_model(table, n):
    """Recover a linear embedding in H8 + H8 from the anomaly truth table."""
    translations = binary_basis(v for v in range(1 << n)
        if all(table[x ^ v] == table[x] for x in range(1 << n)))
    assert len(translations) == 2 and n == 8
    full, complement = list(translations), []
    for i in range(n):
        v = 1 << i
        if len(binary_basis([*full, v])) > len(full):
            full.append(v)
            complement.append(v)
    values = [table[v] for v in binary_span(complement)]
    ones = [x for x, f in enumerate(values) if f]
    planes = set()
    for triple in combinations(ones, 3):
        U = binary_basis(triple)
        if len(U) == 3 and all(values[x] for x in binary_span(U) if x):
            planes.add(U)
    assert len(planes) == 2
    planes = sorted(planes)
    assert len(binary_basis([*planes[0], *planes[1]])) == 6
    domain = [*translations, *(combination(x, complement) for U in planes for x in U)]
    target = [255, 255 << 8, 15, 51, 85, 15 << 8, 51 << 8, 85 << 8]
    conversion = {combination(v, domain): combination(v, target) for v in range(256)}
    code_rows = [conversion[1 << i] for i in range(8)]
    assert len(binary_basis(code_rows)) == 8
    for x in range(256):
        word = combination(x, code_rows)
        assert word.bit_count() % 4 == 0 and word.bit_count()//4 % 2 == table[x]
    return {"code_length": 16, "code_rows": code_rows,
        "translation_basis": translations, "quotient_basis": complement,
        "anomaly_one_planes": planes}


def gluing_certificate(template, T, G):
    J = sp.Matrix(template["character_sum_basis"])
    roots_J = T*J
    glue_vectors = []
    for h in template["H_basis"]:
        v = sp.zeros(8, 1)
        for block in template["blocks"]:
            word = combination((h >> block["disc_start"]) & ((1 << block["a"])-1),
                               block["disc_representatives_in_roots"])
            for j in range(block["rank"]):
                v[block["root_start"]+j] = sp.Rational((word >> j) & 1, 2)
        glue_vectors.append(v)
    doubled = sp.Matrix.hstack(2*roots_J, *(2*v for v in glue_vectors))
    assert integral(doubled)
    glued = hermite_normal_form(doubled.applyfunc(int))/2
    assert glued == T
    assert G == 2*glued.T*glued and G.det() == 1
    assert integral(G) and all(G[i, i] % 2 == 0 for i in range(8))
    return {"glue_generators_in_roots": [matrix_json(v) for v in glue_vectors],
        "reconstructed_basis_in_roots": matrix_json(glued),
        "determinant": 1, "even": True, "positive": True,
        "character_sum_index": abs(int(J.det()))}


def local_completion(kind, template, T, G):
    C = cocycle(G)
    b = template["b"]
    S = [sp.Matrix(rows) for rows in template["image_generators"][:-1]]
    equations = local_equations(S, C)
    particular = solve_binary(equations, 8*(b-1))
    kernel = binary_kernel([a for a, _ in equations], 8*(b-1))
    F = binary_kernel([mask((s-sp.eye(8))[j, :]) for s in S for j in range(8)], 8)
    toral = [mask(G*bits(v, 8)) for v in F]
    translations = binary_basis(t << (8*j) for j in range(b-1) for t in toral)
    assert len(translations) == (b-1)*len(F)
    assert all(all((a & v).bit_count() % 2 == 0 for a, _ in equations) for v in translations)
    extended, quotient = list(translations), []
    for v in kernel:
        if len(binary_basis([*extended, v])) > len(extended):
            quotient.append(v)
            extended.append(v)
    assert len(extended) == len(kernel)
    images = [sp.Matrix(rec["matrix"]) for rec in template["lift_extension"]["images"]]
    fixed = [sp.Matrix(rec["fixed_basis"]) if rec["fixed_rank"] else sp.zeros(8, 0)
             for rec in template["lift_extension"]["images"]]
    fs = [f_coeff(C, s) for s in images]
    transpose_actions = [[mask(s.T*bits(v, 8)) for v in range(256)] for s in images]
    corrections = [[sum(f_eval(fs[i], s[:, j]) << j for j in range(8)) for s in images]
                   for i in range(1 << b)]
    # The exact type numerator is precomputed for every sign phase. Only
    # square-compatible elements encountered below must have integral type.
    type_tables = []
    for index, U in enumerate(fixed):
        Hinv = (U.T*G*U).inv() if U.cols else None
        us = [mask(U[:, j]) for j in range(U.cols)]
        constants = [f_eval(fs[index], U[:, j]) for j in range(U.cols)]
        table = []
        for phase in range(256):
            chars = sp.Matrix([((phase & u).bit_count() % 2) ^ c for u, c in zip(us, constants)])
            numerator = sp.Integer(8-U.cols)
            if U.cols:
                numerator += 2*(chars.T*Hinv*chars)[0]
            table.append(numerator)
        type_tables.append(table)
    def multiply(x, y):
        i, p = x
        j, q = y
        return i ^ j, transpose_actions[j][p] ^ q ^ corrections[i][j]
    groups = []
    for selector in range(1 << len(quotient)):
        solution = particular ^ combination(selector, quotient)
        generators = [((1 << b)-1, 0)]
        generators += [(1 << j, (solution >> (8*j)) & 255) for j in range(b-1)]
        generators += [(0, t) for t in toral]
        for i, g in enumerate(generators):
            assert multiply(g, g) == (0, 0)
            for h in generators[:i]:
                assert multiply(g, h) == multiply(h, g)
        elements = [(0, 0)]
        for g in generators:
            elements += [multiply(h, g) for h in list(elements)]
        assert len(set(elements)) == len(elements)
        n = len(generators)
        numerators = [type_tables[i][p] for i, p in elements]
        assert all(v.q == 1 and v % 4 == 0 for v in numerators)
        anomalies = [int(v/4) % 2 for v in numerators]
        hyperplane = quadratic_hyperplane(anomalies, n)
        groups.append({"selector": selector, "section_assignment": hex(solution),
            "dimension": n, "generators": generators, "elements": elements,
            "type_numerators": list(map(int, numerators)),
            "anomaly_anf": anf(anomalies), "anomaly_histogram": dict(Counter(anomalies)),
            "quadratic_hyperplane": hyperplane,
            "hamming_model": None if hyperplane else hamming_model(anomalies, n)})
    return {"template": kind, "image_rank": b, "fixed_residue_basis": F,
        "toral_phase_basis": toral, "equations": equations,
        "particular_solution": hex(particular), "homogeneous_basis": kernel,
        "section_translation_basis": translations, "quotient_basis": quotient,
        "affine_solution_dimension": len(kernel),
        "maximal_elementary_groups": len(groups), "groups": groups,
        "gluing": gluing_certificate(template, T, G)}


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    common = json.loads((ROOT / "results/round9/templates.json").read_text())
    T = sp.Matrix([[sp.Rational(x) for x in row] for row in common["basis_in_roots"]])
    G = sp.Matrix(common["gram"])
    for kind in range(1, 5):
        record = local_completion(kind, common["templates"][str(kind)], T, G)
        write(OUT / f"template{kind}.json", record)
        print(json.dumps({"template": kind, "groups": record["maximal_elementary_groups"],
            "bounds": [g["quadratic_hyperplane"]["rank_cost_bound"] if g["quadratic_hyperplane"] else None
                       for g in record["groups"]]}), flush=True)


if __name__ == "__main__":
    main()
