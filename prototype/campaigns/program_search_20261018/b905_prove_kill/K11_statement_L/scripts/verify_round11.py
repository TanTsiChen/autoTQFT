"""Independent round-eleven verifier: no producer or lattice-helper imports.

Code coverage is re-enumerated by permutation orbits, rather than the
producer's building-up construction. Contradictions are checked by XOR,
and signed-module heads by membership in independently grown subspace sets.
"""
from collections import Counter, deque
from itertools import combinations_with_replacement
from pathlib import Path
import hashlib
import json
import math
import sys

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round11"


def read(name):
    return json.loads((OUT / name).read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def span(rows):
    answer = {0}
    for row in rows:
        answer |= {x ^ row for x in answer}
    return frozenset(answer)


def reduced(rows):
    """Independent low-pivot RREF, used to identify permutation orbits."""
    pivots = {}
    for value in rows:
        for p in sorted(pivots):
            if value >> p & 1:
                value ^= pivots[p]
        if value:
            p = (value & -value).bit_length()-1
            for q in list(pivots):
                if pivots[q] >> p & 1:
                    pivots[q] ^= value
            pivots[p] = value
    return tuple(pivots[p] for p in sorted(pivots))


def subspace_sets(n):
    levels, all_spaces = {frozenset({0})}, {frozenset({0})}
    for _ in range(n):
        levels = {S | frozenset(x ^ v for x in S) for S in levels
                  for v in range(1, 1 << n) if v not in S}
        all_spaces |= levels
    return all_spaces


def dot(x, y):
    return (x & y).bit_count() % 2


def signed_modules():
    data = read("non_elementary_d5.json")
    pspaces, rspaces = subspace_sets(4), subspace_sets(5)
    rspaces.remove(frozenset(range(32)))
    assert len(pspaces) == 67 and len(rspaces) == 373
    seen, histogram, types = set(), Counter(), Counter()
    for rec in data["records"]:
        P, R = span(rec["pattern_relations"]), span(rec["double_relations"])
        assert P in pspaces and R in rspaces and (P, R) not in seen
        seen.add((P, R))
        labs = [0] + [min((1 << j) ^ r for r in P) for j in range(4)]
        assert labs == rec["labels"]
        characters = sorted(span(labs)) + [16]
        heads = {}
        for chi in characters:
            constraints = [sum((1 << j) for j, lab in enumerate(labs) if (lab ^ chi) >> bit & 1)
                           for bit in range(5)]
            heads[chi] = frozenset(v for v in range(32) if all(v & m in R for m in constraints))
        e = 5-(len(R).bit_length()-1)
        assert rec["double_rank"] == e
        failed = rec["failure"] is not None
        if failed:
            target, functional = rec["failure"]
            assert target in labs and 0 < functional < 32
            assert all(dot(functional, v) == 0 for chi, vs in heads.items() if chi != target for v in vs)
        else:
            assert e in (1, 2)
            assert all(len(span(v for chi, vs in heads.items() if chi != target for v in vs)) == 32
                       for target in set(labs))
            assert {int(k): span(v) for k, v in rec["heads"].items()} == heads
            W = heads[16]
            assert span(rec["common_order_two_head_basis"]) == W
            active = rec["order_four_characters"]
            assert set(active) == {chi for chi, vs in heads.items() if not vs <= R}
            admissible = []
            for selected_mask in range(1 << len(active)):
                chosen = [c for i, c in enumerate(active) if selected_mask >> i & 1]
                if len(chosen) > 5+e:
                    continue
                if len(span([*W, *(v for c in chosen for v in heads[c])])) != 32:
                    continue
                if any(len(span([*W, *(v for c in chosen if c != target for v in heads[c])])) != 32
                       for target in chosen):
                    continue
                a = len(span(c ^ chosen[0] for c in chosen)).bit_length()-1
                admissible.append([selected_mask, len(chosen), a, a+1+2*(5+e)-2*len(chosen)])
            assert admissible == rec["admissible_active_sets"]
            bound = max(row[-1] for row in admissible)
            assert bound == rec["image_rank_bound"]
            common_dim = len(W).bit_length()-1
            types[e, common_dim, len(active), bound] += 1
            if e == 2:
                assert len(admissible) == 1 and admissible[0][1:] == [6, 3, 6]
                assert all(len(heads[c]) == 2 for c in active)
                vectors = [next(v for v in heads[c] if v) for c in active]
                assert len(span(vectors)) == 32
                assert all(len(span(vectors[:j]+vectors[j+1:])) == 32 for j in range(6))
        histogram[e, not failed] += 1
    assert len(seen) == 24991 == len(pspaces)*len(rspaces) == data["cases"]
    assert [[e, ok, n] for (e, ok), n in sorted(histogram.items())] == data["histogram"]
    assert [[*key, n] for key, n in sorted(types.items())] == data["surviving_types"]
    assert sum(n for (e, ok), n in histogram.items() if ok) == 576
    # Check the arithmetic cases used after the symbolic determinant-two lemma.
    assert 6+(16-2) == 20  # e=2, two independent determinant-two signs
    assert 7+(16-4) < 21  # e=1, b=7 and four independent determinant-two signs
    assert 6+(16-2) == 20  # e=1, three outside blocks, at least two have determinant two
    assert [s for s in range(5) if 4-s <= 1] == [3, 4]
    assert data["remaining_shape"]["D_invariants_by_block"] == [[4]]*4+[[2]]*4
    return {"signed_module_cases": len(seen), "signed_module_survivors": 576,
            "possible_non_elementary_d5_groups": 2, "non_elementary_d5_group_types_excluded": 1}


def code_orbits():
    H8 = [(1 << j) | ((15 ^ (1 << j)) << 4) for j in range(4)]
    seeds = [[3 << (2*j) for j in range(6)], H8+[3 << 8, 3 << 10],
             [(1 << j) | ((63 ^ (1 << j)) << 6) for j in range(6)]]
    all_codes, counts = set(), []
    for seed in seeds:
        start = reduced(seed)
        orbit, queue = {start}, deque([start])
        while queue:
            C = queue.popleft()
            for i in range(11):
                changed = reduced(v ^ ((3 << i) if ((v >> i) ^ (v >> (i+1))) & 1 else 0) for v in C)
                if changed not in orbit:
                    orbit.add(changed); queue.append(changed)
        assert not (all_codes & orbit)
        assert all(dot(v, w) == 0 for v in seed for w in seed)
        all_codes |= orbit
        counts.append(len(orbit))
    assert counts == [10395, 44550, 20790]
    expected = math.prod(2**i+1 for i in range(1, 6))
    assert len(all_codes) == expected == 75735
    # Convert each word set to its unique high-pivot RREF using minima.
    canonical = []
    for C in all_codes:
        smallest = {}
        for v in span(C)-{0}:
            p = v.bit_length()-1
            smallest[p] = min(smallest.get(p, v), v)
        canonical.append(tuple(smallest[p] for p in sorted(smallest, reverse=True)))
    data = read("selfdual12.json")
    digest = hashlib.sha256(json.dumps(sorted(canonical), separators=(",", ":")).encode()).hexdigest()
    assert data["basis_digest"] == digest
    assert data["counts_by_even_length"] == [1, 3, 15, 135, 2295, 75735]
    return {"selfdual_codes_independently_enumerated": len(all_codes), "permutation_orbit_sizes": counts}


def phase_contradictions():
    total, xor_terms = 0, 0
    for n, expected in ((8, 795), (12, 5382)):
        data = read(f"phase_code_{n}.json")
        H, ann = data["glue_basis"], data["annihilator_basis"]
        assert len(reduced(H)) == n//2 and span(ann) == span(H)
        assert all(dot(h, k) == 0 for h in H for k in H)
        m = n//2
        types = [(a, b) for a in range(4) for b in range(a, 4)]
        possible = set()
        for pairs in combinations_with_replacement(types, m):
            for parity in range(1 if any(a == b for a, b in pairs) else 2):
                oriented = list(pairs)
                if parity:
                    oriented[0] = oriented[0][::-1]
                rows = [sum(((a >> bit) & 1) << i | ((b >> bit) & 1) << (m+i)
                            for i, (a, b) in enumerate(oriented)) for bit in range(2)]
                if len(reduced(rows)) == 2:
                    possible.add((pairs, parity))
        seen = set()
        for rec in data["records"]:
            key = (tuple(map(tuple, rec["pairs"])), rec["orientation_parity"])
            assert key in possible and key not in seen
            seen.add(key)
            pairs = list(key[0])
            if key[1]:
                pairs[0] = pairs[0][::-1]
            columns = [a for a, b in pairs]+[b for a, b in pairs]
            dual = [sum((v >> j & 1) << i for i, v in enumerate(columns)) for j in range(2)]
            assert dual == rec["dual_rows"]
            B = rec["B_basis"]
            assert len(reduced(B)) == n-2 and all(dot(b, h) == 0 for b in B for h in dual)
            equations = []
            for j, b in enumerate(B):
                equations.extend(((h & ~b) << (n*j), dot(h, b)) for h in ann)
            for j, b in enumerate(B):
                for k in range(j):
                    equations.extend((((h & B[k]) << (n*j)) ^ ((h & b) << (n*k)), 0) for h in ann)
            assert len(equations) == rec["equations"]
            dependency = int(rec["xor_contradiction"], 16)
            assert 0 < dependency < 1 << len(equations)
            lhs, rhs = 0, 0
            for j, (a, b) in enumerate(equations):
                if dependency >> j & 1:
                    lhs ^= a; rhs ^= b; xor_terms += 1
            assert lhs == 0 and rhs == 1
        assert seen == possible and len(seen) == expected
        total += len(seen)
    return {"radical_phase_contradictions": total, "xor_equation_terms_checked": xor_terms}


def count_certificates():
    brown = read("brown_budget.json")
    impossible = []
    for rec in brown["records"]:
        d = rec["d"]
        choices = [m for m in range(2*d+1) if 32-2*d-6*m >= 0 and (32-2*d-6*m) % 8 == 0]
        assert choices == rec["negative_length_one_forms"]
        if not choices:
            impossible.append(d)
        data = read(f"d{d:02}.json")
        A, x, y = map(sp.Matrix, (data["rows"], data["integer_primal"], data["rational_dual"]))
        assert all(v >= 0 and v.q == 1 for v in x)
        assert all(v >= 0 for v in y)
        assert all(v >= 0 for v in sp.Matrix(data["rhs"])-A*x)
        assert A.T*y == sp.Matrix(data["objective"])
        primal = (sp.Matrix(data["objective"]).T*x)[0]
        dual = (sp.Matrix(data["rhs"]).T*y)[0]
        assert primal == dual == data["LP_and_ILP_optimum"] == 15+d
        assert data["primal_is_full_lattice_phase_data"] is False
    assert impossible == [11, 14, 15] == brown["impossible_all_length_one_d"]
    return {"exact_LP_ILP_pairs": 11, "brown_all_length_one_exclusions": impossible}


def lattice_realization():
    data = read("non_elementary_d5_realization.json")
    def matrix(rows):
        return sp.Matrix([[sp.Rational(x) for x in row] for row in rows])
    def bits(v):
        return sum(int(x) % 2 << i for i, x in enumerate(v))
    G, J = matrix(data["gram"]), matrix(data["character_sum_basis"])
    S = [matrix(rows) for rows in data["image_generators"]]
    assert G == G.T and all(x.q == 1 for x in G) and G.det() == 1
    assert all(G[i, i] % 2 == 0 for i in range(32))
    _, diagonal = G.LDLdecomposition(hermitian=False)
    assert all(diagonal[i, i] > 0 for i in range(32))
    assert all(x.q == 1 for x in J)
    smith = smith_normal_form(J, domain=sp.ZZ)
    assert sorted(abs(int(smith[i, i])) for i in range(32)) == data["smith_invariants"] == [1]*27+[2]*4+[4]
    for k, (label, cols) in enumerate(zip(data["character_labels"], data["character_columns"])):
        U = J[:, cols]
        D = smith_normal_form(U, domain=sp.ZZ)
        assert all(abs(D[j, j]) == 1 for j in range(U.cols))
        assert (U.T*G*U).det() == data["character_discriminant_orders"][k]
        assert all(s*U == (-1 if label >> i & 1 else 1)*U for i, s in enumerate(S))
    assert len(set(data["character_labels"])) == 8
    products = {tuple(sp.eye(32))}
    for s in S:
        assert all(x.q == 1 for x in s) and s.T*G*s == G and s*s == sp.eye(32)
        assert all(s*t == t*s for t in S)
        products |= {tuple(s*sp.Matrix(32, 32, p)) for p in products}
    assert len(products) == 64 and S[-1] == -sp.eye(32)
    C = sp.Matrix(32, 32, lambda i, j: G[i, j] if i > j else G[i, i]/2 if i == j else 0)
    Fs = [C-s.T*C*s for s in S[:-1]]
    def f(j, v):
        return sum(int(Fs[j][i, k]*v[i]*v[k]) for i in range(32) for k in range(i+1, 32)) % 2
    equations = []
    for j, s in enumerate(S[:-1]):
        for l in range(32):
            equations.append((bits((sp.eye(32)+s)[:, l]) << (32*j), f(j, s[:, l])))
        for k in range(j):
            for l in range(32):
                a = (bits((S[k]-sp.eye(32))[:, l]) << (32*j)) ^ (bits((sp.eye(32)-s)[:, l]) << (32*k))
                equations.append((a, f(k, s[:, l]) ^ f(j, S[k][:, l])))
    assert equations == [(int(a, 16), b) for a, b in data["equations"]]
    dependency = int(data["xor_contradiction"], 16)
    assert 0 < dependency < 1 << len(equations)
    a, b = 0, 0
    for i, (x, y) in enumerate(equations):
        if dependency >> i & 1:
            a ^= x; b ^= y
    assert (a, b) == (0, 1)
    F = data["fixed_residue_basis"]
    constraints = [bits((s-sp.eye(32))[i, :]) for s in S for i in range(32)]
    assert len(reduced(F)) == 32-len(reduced(constraints))
    assert all(dot(row, v) == 0 for row in constraints for v in F)
    return {"new_rank32_lattice_images": 1, "image_elements_verified": 64,
            "full_lattice_phase_equations": len(equations), "full_section_contradictions": 1}


def mixed_realization():
    data = read("elementary_d6_mixed_realization.json")
    def matrix(rows):
        return sp.Matrix([[sp.Rational(x) for x in row] for row in rows])
    def vector(v):
        return sp.Matrix([v >> i & 1 for i in range(8)])
    def bitmask(v):
        return sum(int(x) % 2 << i for i, x in enumerate(v))
    G, J = matrix(data["local_gram"]), matrix(data["local_character_sum_basis"])
    assert G.det() == 1 and abs(J.det()) == 8 and all(x.q == 1 for x in J)
    assert all(G[i, i] % 2 == 0 for i in range(8))
    _, DD = G.LDLdecomposition(hermitian=False)
    assert all(DD[i, i] > 0 for i in range(8))
    global_J = matrix(data["global_character_sum_basis"])
    D = smith_normal_form(global_J, domain=sp.ZZ)
    assert sorted(abs(int(D[i, i])) for i in range(32)) == [1]*26+[2]*6
    total_contradictions = 0
    for key, width, expected in (("radical_data", 6, 3), ("global_radical_data", 12, 31)):
        rad = data[key]
        H, B, masks = rad["H_basis"], rad["B_basis"], rad["block_masks"]
        Z, phases, parity = rad["Z_basis"], rad["phase_restrictions"], rad["parity"]
        assert len(span(H)) == len(span(Z)) == 1 << (width//2)
        assert all(dot(h, z) == 0 for h in H for z in Z)
        negative = [sum(m for i, m in enumerate(masks) if b >> i & 1) for b in B]
        words = span(H)
        assert [h for h in sorted(words) if all(h & m in words for m in negative)] == [0]
        generated = [parity]
        for j, m in enumerate(negative):
            generated.append((phases[j] & ~m) ^ (parity & m))
            for k in range(j):
                generated.append((negative[k] & phases[j]) ^ (m & phases[k]))
        assert span(generated) == span(Z)
        expected_spaces = set()
        # Every hyperplane in Z is the kernel of a nonzero coordinate functional.
        for functional in range(1, 1 << len(Z)):
            values = {0}
            for x in range(1 << len(Z)):
                if dot(x, functional):
                    continue
                value = 0
                for i, row in enumerate(Z):
                    if x >> i & 1:
                        value ^= row
                values.add(value)
            if parity in values:
                expected_spaces.add(frozenset(values))
        checked = set()
        for rec in rad["excluded_Z_spaces"]:
            allowed, ann = span(rec["Z_basis"]), rec["annihilator_basis"]
            assert allowed in expected_spaces and allowed not in checked
            checked.add(allowed)
            assert len(reduced(ann)) == width-(len(allowed).bit_length()-1)
            assert all(dot(a, z) == 0 for a in ann for z in allowed)
            equations = []
            for j, m in enumerate(negative):
                equations.extend(((h & ~m) << (width*j), dot(h, m & parity)) for h in ann)
            for j, m in enumerate(negative):
                for k in range(j):
                    equations.extend((((h & negative[k]) << (width*j)) ^ ((h & m) << (width*k)), 0) for h in ann)
            dependency = int(rec["xor_contradiction"], 16)
            assert 0 < dependency < 1 << len(equations)
            lhs, rhs = 0, 0
            for j, (a, b) in enumerate(equations):
                if dependency >> j & 1:
                    lhs ^= a; rhs ^= b
            assert (lhs, rhs) == (0, 1)
        assert checked == expected_spaces and len(checked) == expected
        total_contradictions += len(checked)
    S = [matrix(rows) for rows in data["image_generators"]]
    assert S[-1] == -sp.eye(8)
    assert all(all(x.q == 1 for x in s) and s.T*G*s == G and s*s == sp.eye(8) for s in S)
    C = sp.Matrix(8, 8, lambda i, j: G[i, j] if i > j else G[i, i]/2 if i == j else 0)
    matrices = [matrix(rec["matrix"]) for rec in data["images"]]
    Fs = [C-s.T*C*s for s in matrices]
    def f(index, v):
        return sum(int(Fs[index][i, j]*v[i]*v[j]) for i in range(8) for j in range(i+1, 8)) % 2
    for x in range(16):
        product = sp.eye(8)
        for j in range(4):
            if x >> j & 1:
                product = product*S[j]
        assert matrices[x] == product
    equations = []
    for j in range(3):
        for l in range(8):
            equations.append((bitmask((sp.eye(8)+S[j])[:, l]) << (8*j), f(1 << j, S[j][:, l])))
        for k in range(j):
            for l in range(8):
                equations.append(((bitmask((S[k]-sp.eye(8))[:, l]) << (8*j)) ^
                                  (bitmask((sp.eye(8)-S[j])[:, l]) << (8*k)),
                                  f(1 << k, S[j][:, l]) ^ f(1 << j, S[k][:, l])))
    assert equations == [tuple(x) for x in data["section_equations"]]
    particular = int(data["section_assignment"], 16)
    assert all(dot(row, particular) == rhs for row, rhs in equations)
    assert 24-len(reduced(a for a, b in equations)) == 15 == data["homogeneous_dimension"]
    F, toral = data["fixed_residue_basis"], data["toral_phase_basis"]
    constraints = [bitmask((s-sp.eye(8))[i, :]) for s in S for i in range(8)]
    assert len(reduced(F)) == 8-len(reduced(constraints)) == 5
    assert all(dot(row, v) == 0 for row in constraints for v in F)
    assert toral == [bitmask(G*vector(v)) for v in F]
    trans = data["section_translation_basis"]
    assert len(reduced(trans)) == 15 and all(dot(row, v) == 0 for row, rhs in equations for v in trans)
    assert set(trans) == {t << (8*j) for t in toral for j in range(3)}
    def multiply(x, y):
        i, p = x; j, q = y
        phase = sum((dot(p, bitmask(matrices[j][:, l])) ^ (q >> l & 1) ^ f(i, matrices[j][:, l])) << l for l in range(8))
        return i ^ j, phase
    generators = list(map(tuple, data["generators"]))
    assert generators[:3] == [(1 << j, particular >> (8*j) & 255) for j in range(3)]
    assert generators[3] == (8, 0) and generators[4:] == [(0, t) for t in toral]
    for i, g in enumerate(generators):
        assert multiply(g, g) == (0, 0)
        assert all(multiply(g, h) == multiply(h, g) for h in generators[:i])
    elements = [(0, 0)]
    for g in generators:
        elements += [multiply(h, g) for h in list(elements)]
    assert len(set(elements)) == 512
    records = data["elements_and_type_numerators"]
    assert elements == [tuple(rec[:2]) for rec in records]
    fixed = []
    for i, rec in enumerate(data["images"]):
        U = matrix(rec["fixed_basis"]) if rec["fixed_rank"] else sp.zeros(8, 0)
        assert U.cols == 8-(matrices[i]-sp.eye(8)).rank()
        assert (matrices[i]-sp.eye(8))*U == sp.zeros(8, U.cols)
        assert all(x.q == 1 for x in U)
        if U.cols:
            D = smith_normal_form(U, domain=sp.ZZ)
            assert all(abs(D[j, j]) == 1 for j in range(U.cols))
        fixed.append(U)
    table = []
    for i, phase, saved in records:
        U = fixed[i]
        chars = sp.Matrix([f(i, U[:, j]) ^ dot(phase, bitmask(U[:, j])) for j in range(U.cols)])
        value = sp.Integer(8-U.cols)
        if U.cols:
            value += 2*(chars.T*(U.T*G*U).inv()*chars)[0]
        assert value == saved and value.q == 1 and value % 4 == 0
        table.append(int(value/4) % 2)
    hyp = data["quadratic_hyperplane"]
    U = hyp["basis"]
    assert len(reduced(U)) == 8 and all(dot(v, hyp["functional"]) == 0 for v in U)
    values = []
    for x in range(256):
        value = 0
        for j, u in enumerate(U):
            if x >> j & 1:
                value ^= u
        values.append(table[value])
    polar = [sum((values[(1 << i) ^ (1 << j)] ^ values[1 << i] ^ values[1 << j]) << j
                 for j in range(8)) for i in range(8)]
    assert polar == hyp["polar_rows"] and len(reduced(polar)) == 8
    for x, value in enumerate(values):
        predicted = sum(values[1 << j] for j in range(8) if x >> j & 1)
        predicted += sum((polar[j] >> k & 1) for j in range(8) for k in range(j) if x >> j & 1 and x >> k & 1)
        assert predicted % 2 == value
    assert 256-2*sum(values) == 16 == hyp["gauss_sum"]
    old = json.loads((ROOT / "results/round10/template1.json").read_text())
    assert old["maximal_elementary_groups"] == 1
    old_hyp = old["groups"][0]["quadratic_hyperplane"]
    assert old_hyp["polar_rank"] == 8 and old_hyp["gauss_sum"] == 16
    assert 4+32//2 == data["rank_bound"] == 20
    return {"mixed_d6_images": 1, "mixed_local_elements_and_types": 512,
            "mixed_radical_contradictions": total_contradictions,
            "mixed_maximal_lift_groups": 1, "mixed_all_phase_rank_bound": 20}


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    manifest = read("manifest.json")
    for key in ("certificate_sha256", "producer_sha256", "input_sha256"):
        for name, digest in manifest[key].items():
            assert sha(ROOT / name) == digest, name
    result = {"status": "passed", "python": sys.executable}
    for check in (code_orbits, phase_contradictions, count_certificates, signed_modules, lattice_realization, mixed_realization):
        value = check(); result.update(value); print(json.dumps(value), flush=True)
    manifest["status"] = "independently verified by scripts/verify_round11.py"
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    result.update(elementary_remaining_d=list(range(6, 17)), non_elementary_remaining_d=list(range(5, 32)),
                  rank32_settled=False, KILL=False, low_charge_inputs_independently_reproved=False,
                  proof_scope="finite certificates independently checked; general determinant-two and budget arguments are mathematical proofs in the report",
                  certificate_sha256={**manifest["certificate_sha256"], "results/round11/manifest.json": sha(OUT / "manifest.json")},
                  producer_sha256=manifest["producer_sha256"], input_sha256=manifest["input_sha256"], verifier_sha256=sha(Path(__file__)))
    (OUT / "verification.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"status": result["status"], "rank32_settled": False, "KILL": False}), flush=True)


if __name__ == "__main__":
    main()
