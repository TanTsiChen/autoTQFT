#!/usr/bin/env python
"""Independent finite verification. Imports no certificate producer."""
import hashlib
import itertools
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round7"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def packed_mul(a, b):
    answer = 0
    for i in range(2):
        for j in range(2):
            value = 0
            for k in range(2):
                value ^= ((a >> (2*i+k)) & 1) & ((b >> (2*k+j)) & 1)
            answer |= value << (2*i+j)
    return answer


def det(a):
    return ((a & 1) & ((a >> 3) & 1)) ^ (((a >> 1) & 1) & ((a >> 2) & 1))


def packed(code):
    return (code & 1) | ((code & 2) * 3) | ((code & 4) * 2)


def check_matrices(records):
    symmetric = [a for a in range(16) if ((a >> 1) & 1) == ((a >> 2) & 1)]
    subgroup_count = 0
    for record in records:
        h = packed(record["H"])
        p = record["characteristic"]
        v = (p & 1, p >> 1)
        p_outer = sum((v[i] & v[j]) << (2*i+j) for i in range(2) for j in range(2))
        allowable = [a for a in symmetric if packed_mul(packed_mul(a, h), a) == 0
                     and not (p == 0 and a != 0 and det(a) == 0)
                     and not (p != 0 and a == p_outer)]
        groups = {frozenset([0])}
        queue = list(groups)
        while queue:
            group = queue.pop()
            for a in allowable:
                if a in group:
                    continue
                if any(packed_mul(packed_mul(a, h), b) != packed_mul(packed_mul(b, h), a)
                       for b in group):
                    continue
                extension = group | {a ^ b ^ packed_mul(packed_mul(a, h), b) for b in group}
                if not extension <= set(allowable):
                    continue
                if extension not in groups:
                    groups.add(extension)
                    queue.append(extension)
        saved = {frozenset(packed(a) for a in group) for group in record["groups"]}
        assert groups == saved
        assert max(map(len, groups)) == record["max_order"] <= (2 if h else 4)
        assert all(len(group) != 4 or any(det(a) for a in group) for group in groups)
        subgroup_count += len(groups)
    assert len(records) == 32
    return subgroup_count


def phase_polynomial(x, a):
    # Algebraic normal form in the Boolean ring: repeated variables reduce to one.
    terms = {0}
    for i in range(4):
        if ((x ^ a) >> i) & 1:
            terms.symmetric_difference_update([1 << i])
    for i in range(4):
        for j in range(4):
            if (x >> i) & 1 and (a >> j) & 1:
                terms.symmetric_difference_update([(1 << i) | (1 << j)])
    return frozenset(terms)


def evaluate(poly, point):
    return sum((point & term) == term for term in poly) % 2


def check_phases(records):
    polynomials = {}
    for x in range(16):
        for a in range(16):
            poly = phase_polynomial(x, a)
            polynomials.setdefault(poly, set()).add(x)
    assert len(polynomials) == len(records) == 51
    for record in records:
        matching = [poly for poly in polynomials if sum(evaluate(poly, v) << v for v in range(16))
                    == record["function"]]
        assert len(matching) == 1
        poly = matching[0]
        assert sorted(polynomials[poly]) == record["labels"]
        support = [v for v in range(16) if evaluate(poly, v)]
        assert support == record["support"] and len(support) >= 4
        assert all((label & v).bit_count() % 2 == 0
                   for label in record["labels"] for v in support)
        assert len(set(record["labels"]) - {0}) <= 3
    assert all(0 not in (a ^ b) for a, b in itertools.combinations(polynomials, 2))


def compositions(n, parts):
    if parts == 1:
        yield (n,)
    else:
        for first in range(n+1):
            for tail in compositions(n-first, parts-1):
                yield (first,) + tail


def check_weights(data):
    # Rank-three Walsh inversion makes multiplicities even; enumerate the 6,435
    # resulting nonnegative integer compositions, without enumerating word weights.
    found = {}
    tested = 0
    for half in compositions(8, 8):
        tested += 1
        n = tuple(2*x for x in half)
        weights = tuple(sum(n[x] for x in range(8) if (s & x).bit_count() % 2)
                        for s in range(8))
        if all(w > 0 and w % 8 == 0 for w in weights[1:]):
            found[n] = weights
    saved = {tuple(row["multiplicities"]): tuple(row["weights"])
             for row in data["rank_three_length_16"]}
    assert tested == 6435 and found == saved and len(found) == 8
    for n, w in found.items():
        if sum(x != 0 for x in n[1:]) <= 6:
            assert n.count(4) == 4 and n.count(0) == 4 and w.count(16) == 1
            full = w.index(16)
            assert {x for x in range(8) if n[x]} == {x for x in range(8) if (x & full).bit_count() % 2}
        else:
            assert n == (2,)*8
    pairs = [(i, j) for i in range(4) for j in range(i)]
    overlap = {tuple(m) for m in data["four_block_overlap_patterns"]}
    expected = {m for m in itertools.product(range(5), repeat=4)
                if all((m[i]+m[j]) % 4 == 0 for i, j in pairs)}
    assert overlap == expected
    for m in overlap:
        assert all(x % 2 == 0 for x in m)
        admissible_ranks = [a for a in itertools.product(range(1, 5), repeat=4)
                            if all((a[i]-m[i]) % 2 == 0 for i in range(4))]
        assert min(map(sum, admissible_ranks)) == 8
    assert data["rank_two_length_12"] == [[4, 4, 4]]
    # Three nonzero word weights sum to twice the length.
    for w in itertools.product(range(8, 25, 8), repeat=3):
        if sum(w) == 24:
            assert w == (8, 8, 8)
            assert [(w[0]+w[1]-w[2])//2,
                    (w[0]+w[2]-w[1])//2,
                    (w[1]+w[2]-w[0])//2] == [4, 4, 4]
    return tested


def check_third_boundary():
    from sympy import Matrix, zeros
    data = json.loads((OUT / "tuple_03_boundary.json").read_text())
    assert data["verdict"] == "OPEN" and data["full_exclusion"] is False
    assert data["proof_sha256"] == sha(OUT / "tuple_03_boundary.tex")
    positions = [(i, j) for i in range(3) for j in range(i, 3)]
    matrices = []
    for code in range(64):
        A = zeros(3)
        for bit, (i, j) in enumerate(positions):
            A[i, j] = A[j, i] = (code >> bit) & 1
        matrices.append(A)
    lookup = {tuple(A): code for code, A in enumerate(matrices)}

    def mod(A):
        return A.applyfunc(lambda x: x % 2)

    def image(A):
        return {tuple(mod(A * Matrix(v))) for v in itertools.product((0, 1), repeat=3)}

    ranks = [len(image(A)).bit_length()-1 for A in matrices]
    seen_h = set()
    count = 0
    for record in data["even_cut_matrix_groups"]:
        h = record["H"]
        seen_h.add(h)
        H = matrices[h]
        assert all(H[i, i] == 0 for i in range(3))
        legal = {a for a, A in enumerate(matrices) if ranks[a] % 2 == 0 and mod(A*H*A) == zeros(3)}
        assert legal == set(record["legal_matrices"])
        operation = {}
        for a, b in itertools.product(legal, repeat=2):
            A, B = matrices[a], matrices[b]
            if mod(A*H*B) == mod(B*H*A):
                operation[a, b] = lookup[tuple(mod(A+B+A*H*B))]
        groups = {frozenset(g) for g in record["groups"]}
        assert len(groups) == len(record["groups"]) and frozenset([0]) in groups
        for group in groups:
            assert group <= legal and 0 in group
            assert all((a, b) in operation and operation[a, b] in group
                       for a, b in itertools.product(group, repeat=2))
            # Coverage certificate: every possible one-generator extension is present.
            for a in legal:
                if all((a, b) in operation for b in group):
                    extension = group | {operation[a, b] for b in group}
                    if extension <= legal:
                        assert extension in groups
        maximum = max(map(len, groups))
        assert maximum == record["max_order"] == (8 if h == 0 else 4)
        count += len(groups)
    assert len(seen_h) == 8 and count == 240
    # The disjoint quadratic pair monomials have polar ranks 2, 4, 6.
    for pairs in range(1, 4):
        A = zeros(6)
        for i in range(pairs):
            A[2*i, 2*i+1] = A[2*i+1, 2*i] = 1
        assert A.rank() == data["independent_phase_pair_polar_ranks"][pairs-1]
    # Invert the 32 weight profiles permitted at length 16 and rank five.
    integral_profiles = 0
    for full in range(32):
        weights = [0] + [16 if s == full else 8 for s in range(1, 32)]
        numerators = [sum((-1 if (s & x).bit_count() % 2 else 1) * (16-2*weights[s])
                          for s in range(32)) for x in range(32)]
        if full == 0:
            assert any(n % 32 for n in numerators)
        else:
            assert all(n in (0, 32) for n in numerators)
            assert sum(n != 0 for n in numerators) == 16
            integral_profiles += 1
    assert integral_profiles == 31
    relaxation = data["odd_matrix_relaxation"]
    assert relaxation["is_lattice_action"] is False
    subgroup = set(relaxation["codes"])
    assert len(subgroup) == 8 and all(a ^ b in subgroup for a, b in itertools.product(subgroup, repeat=2))
    assert all((1, 0, 0) not in image(matrices[a]) for a in subgroup)
    return {"verdict": "OPEN", "even_cut_cases": 8, "even_cut_groups": count,
            "rank_five_length_16_profiles": 32,
            "proof_sha256": sha(OUT / "tuple_03_boundary.tex"),
            "certificate_sha256": sha(OUT / "tuple_03_boundary.json")}


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    data = json.loads((OUT / "defect_two.json").read_text())
    assert data["proof_sha256"] == sha(OUT / "defect_two_certificate.tex")
    groups = check_matrices(data["matrix_groups"])
    check_phases(data["phase_functions"])
    compositions_checked = check_weights(data["weighted_boundaries"])
    third = check_third_boundary()
    sources = json.loads((OUT / "lean_inputs.json").read_text())
    for row in sources["declarations"]:
        path = Path(row["source_path"])
        assert sha(path) == row["sha256"]
        assert "theorem " + row["declaration"].split(".")[-1] in path.read_text()
    result = {"passed": True, "imports_producer": False,
              "conda_environment": os.environ["CONDA_DEFAULT_ENV"],
              "matrix_cases": 32, "matrix_subgroups": groups, "phase_functions": 51,
              "multiplicity_compositions": compositions_checked,
              "tuple_03_boundary": third,
              "proof_sha256": sha(OUT / "defect_two_certificate.tex"),
              "certificate_sha256": sha(OUT / "defect_two.json"),
              "lean_inputs_sha256": sha(OUT / "lean_inputs.json"),
              "scope": "Finite checks of identities and boundaries; universal lattice proof is the TeX certificate."}
    (OUT / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
