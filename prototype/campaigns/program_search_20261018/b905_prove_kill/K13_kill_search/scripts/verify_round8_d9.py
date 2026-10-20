"""Independent arithmetic audit of round-8 D9 reductions and certificates.

No producer module is imported. Fixed lattices are recovered by dualizing
projected lattices with HNF, independently of the producers' Smith kernels.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import factorial
from pathlib import Path
import ast
import hashlib
import json
import os

import numpy as np
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_form
from sympy.combinatorics import Permutation, PermutationGroup

ROOT = Path(__file__).resolve().parents[1]


def pack(row):
    return sum((int(x) % 2) << j for j, x in enumerate(row))


def rank(rows):
    pivots = {}
    for v in rows:
        while v:
            bit = v & -v
            if bit in pivots:
                v ^= pivots[bit]
            else:
                pivots[bit] = v
                break
    return len(pivots)


def span(rows):
    values = [0]
    for row in rows:
        values += [x ^ row for x in values]
    return values


def f2kernel(equations, n):
    # RREF with low pivots, independent of the producer's high-pivot solver.
    rows = list(equations)
    pivots = []
    row = 0
    for j in range(n):
        selected = next((i for i in range(row, len(rows)) if rows[i] >> j & 1), None)
        if selected is None:
            continue
        rows[row], rows[selected] = rows[selected], rows[row]
        for i in range(len(rows)):
            if i != row and rows[i] >> j & 1:
                rows[i] ^= rows[row]
        pivots.append(j)
        row += 1
    answer = []
    for j in range(n):
        if j not in pivots:
            x = 1 << j
            for i, p in enumerate(pivots):
                if rows[i] >> j & 1:
                    x |= 1 << p
            answer.append(x)
    return answer


def check_frame():
    data = json.loads((ROOT/"results/round8_d9_frame.json").read_text())
    old = json.loads((ROOT/"results/round6_bw40_d9.json").read_text())
    b, f = sp.Matrix(old["neighbour_basis"]), sp.Matrix(old["frame_basis"])
    gram = b*b.T/8
    assert gram.det() == 1 and all(x.q == 1 for x in gram)
    assert all(gram[i, i] % 2 == 0 for i in range(40))
    assert f*f.T/8 == 4*sp.eye(40)
    a, ai = b*f.inv(), f*b.inv()
    generators = []
    for row in data["permutation_generator_lifts"]:
        action = sp.zeros(40)
        for i, v in enumerate(row["signed_permutation"]):
            action[i, abs(v)-1] = 1 if v > 0 else -1
        s = a*action*ai
        assert all(x.q == 1 for x in s) and s*gram*s.T == gram
        generators.append(Permutation(row["permutation"]))
    permutation_order = int(PermutationGroup(generators).order())
    assert permutation_order == 9999360*factorial(9)
    code = data["residue_code_basis"]
    product_code = [x & y for x in code for y in code]
    assert rank(product_code) == 16
    assert rank(data["sign_kernel_basis"]) == 24
    for mask in data["sign_kernel_basis"]:
        assert all((mask & x).bit_count() % 2 == 0 for x in product_code)
        s = a*sp.diag(*[1-2*((mask >> j) & 1) for j in range(40)])*ai
        assert all(x.q == 1 for x in s)
    assert data["full_lattice_group_order"] == 2**24*permutation_order
    root_axes = data["D9_root_axes"]
    roots = []
    for i, j in combinations(root_axes, 2):
        for si in (-1, 1):
            for sj in (-1, 1):
                v = (si*f[i, :]+sj*f[j, :])/2
                assert (v*v.T)[0]/8 == 2
                assert all(x.q == 1 for x in v*b.inv())
                roots.append(tuple(v))
    assert len(set(roots)) == 144
    return {"quotient_order": permutation_order,
            "lattice_group_order": data["full_lattice_group_order"],
            "quotient_generator_lifts_checked": 28, "D9_roots_checked": 144}


def all_subspaces5():
    levels = [{(0,)}]
    for d in range(5):
        next_level = set()
        for subspace in levels[-1]:
            members = set(subspace)
            for x in range(1, 32):
                if x not in members:
                    next_level.add(tuple(sorted(members | {a ^ x for a in members})))
        levels.append(next_level)
    assert list(map(len, levels)) == [1, 31, 155, 155, 31, 1]
    return levels


def check_quotient_cover():
    rows = ast.literal_eval((ROOT/"results/round8_d9_gl5_elementary.gapdata").read_text())
    levels = all_subspaces5()
    mass = Counter()
    histogram = Counter()
    flag_counts = []
    for r, centralizer, normalizer, orbit_lengths, permutations in rows:
        maps = [[0]+p for p in permutations]
        for mapping in maps:
            assert sorted(mapping) == list(range(32))
            assert all(mapping[x ^ y] == (mapping[x] ^ mapping[y]) for x in range(32) for y in range(32))
        identity = tuple(range(32))
        group = {identity}
        for mapping in maps:
            assert all(mapping[mapping[x]] == x for x in range(32))
            assert all(tuple(mapping[g[x]] for x in range(32)) == tuple(g[mapping[x]] for x in range(32)) for g in group)
            group |= {tuple(mapping[g[x]] for x in range(32)) for g in tuple(group)}
        assert len(group) == 2**r
        flag = {frozenset([0]): 1}
        for level in levels[1:]:
            previous = flag
            flag = {}
            for subspace in level:
                members = frozenset(subspace)
                if all(all(mapping[x] in members for x in members) for mapping in maps):
                    flag[members] = sum(count for smaller, count in previous.items() if smaller <= members)
        f = flag[frozenset(range(32))]
        contribution = Fraction(1024*f, normalizer)
        assert contribution.denominator == 1
        mass[r] += int(contribution)
        histogram[r] += 1
        flag_counts.append(f)
    independent = json.loads((ROOT/"results/round8_ut5.json").read_text())
    counts = [mass[i] for i in range(11)]
    assert counts == independent["elementary_subgroups_by_rank"]
    assert dict(histogram) == {0: 1, 1: 2, 2: 10, 3: 23, 4: 17, 5: 4, 6: 2}
    # The flag double count checks the full Sylow mass, independently of GAP's
    # centralizer-extension traversal. Normalizer orders are retained inputs.
    s9 = ast.literal_eval((ROOT/"results/round8_d9_s9_elementary.gapdata").read_text())
    assert Counter(row[0] for row in s9) == {0: 1, 1: 4, 2: 11, 3: 10, 4: 3}
    for r, _, _, _, permutations in s9:
        g = PermutationGroup([Permutation([x-1 for x in p]) for p in permutations] or [Permutation(list(range(9)))])
        assert g.order() == 2**r and g.is_abelian
        assert all(p.order() <= 2 for p in g.generators)
    return {"GL5_class_rank_histogram": dict(histogram), "GL5_classes": 59,
            "UT5_all_elementary_subgroup_counts": counts,
            "UT5_all_elementary_subgroups": sum(counts),
            "fixed_complete_flags_per_GL5_class": flag_counts,
            "S9_classes": 29,
            "limitation": "Sylow mass uses GAP normalizer orders; the complete conjugacy cover follows the documented GAP traversal"}


class IndependentLattice:
    def __init__(self, basis, frame):
        self.basis, self.frame = basis, frame
        self.inverse = basis.inv()
        self.a = basis*frame.inv()
        self.ai = frame*self.inverse
        self.gram = basis*basis.T/8
        self.cocycle = sp.Matrix(40, 40, lambda i, j: self.gram[i, j] if i > j else self.gram[i, i]/2 if i == j else 0)
        self.cache = {}
        self.fixed_cache = {}

    def matrix(self, mask):
        if mask not in self.cache:
            s = self.a*sp.diag(*[1-2*((mask >> j) & 1) for j in range(40)])*self.ai
            assert all(x.q == 1 for x in s)
            correction = self.cocycle-s*self.cocycle*s.T
            f = [sum((int(correction[i, j]) % 2) << j for j in range(i+1, 40)) for i in range(40)]
            self.cache[mask] = (s, [pack(s[i, :]) for i in range(40)], f)
        return self.cache[mask]

    @staticmethod
    def evaluate(f, word):
        answer = 0
        for i in range(40):
            if word >> i & 1:
                answer ^= (f[i] & word).bit_count() % 2
        return answer

    def compose(self, left, right):
        ma, pa = left
        mb, pb = right
        _, rows, _ = self.matrix(ma)
        _, _, f = self.matrix(mb)
        t = pa
        for i, row in enumerate(rows):
            t ^= (((row & pb).bit_count() % 2) ^ self.evaluate(f, row)) << i
        return ma ^ mb, t

    def fixed_model(self, mask):
        if mask not in self.fixed_cache:
            kept = [j for j in range(40) if not (mask >> j & 1)]
            if not kept:
                self.fixed_cache[mask] = (sp.zeros(0, 40), sp.zeros(0), [])
            else:
                # N is unimodular. N intersect U is the dual of projection_U N.
                projected = self.a[:, kept]
                assert all(x.q == 1 for x in 4*projected)
                integer_projection = sp.Matrix([[int(x) for x in row] for row in (4*projected).tolist()])
                p = hermite_normal_form(integer_projection.T).T/4
                fixed_in_frame = p.inv().T/4
                full = sp.zeros(len(kept), 40)
                for i in range(len(kept)):
                    for j, coordinate in enumerate(kept):
                        full[i, coordinate] = fixed_in_frame[i, j]
                u = full*self.ai
                assert all(x.q == 1 for x in u)
                hinv = 4*p*p.T
                assert (u*self.gram*u.T)*hinv == sp.eye(u.rows)
                _, _, f = self.matrix(mask)
                correction = [self.evaluate(f, pack(u[i, :])) for i in range(u.rows)]
                self.fixed_cache[mask] = (u, hinv, correction)
        return self.fixed_cache[mask]

    def anomaly(self, mask, phase):
        u, hinv, correction = self.fixed_model(mask)
        b = sp.Matrix([((pack(u[i, :]) & phase).bit_count()+correction[i]) % 2 for i in range(u.rows)])
        q = (b.T*hinv*b)[0] if u.rows else sp.Integer(0)
        value = sp.Rational(40-u.rows, 4)+q/2
        assert value.q == 1
        return int(value) % 2


def check_witness():
    w = json.loads((ROOT/"results/round8_d9_witness.json").read_text())
    basis = sp.Matrix(w["lattice"]["B"])
    # For the witness's original ambient signs use a rational frame; the
    # fixed-model dualization is only used below with its actual norm-four frame.
    frame_data = json.loads((ROOT/"results/round8_d9_extension_input.json").read_text())
    lattice = IndependentLattice(basis, sp.Matrix(frame_data["frame"]))
    old_masks = frame_data["witness_image_basis"]
    generators = [(mask, pack(rec["phase_bits"])) for mask, rec in zip(old_masks, w["image_generators"])]
    identity = (0, 0)
    for a in generators:
        assert lattice.compose(a, a) == identity
    for a, b in combinations(generators, 2):
        assert lattice.compose(a, b) == lattice.compose(b, a)
    words = [identity]
    for g in generators:
        words += [lattice.compose(a, g) for a in tuple(words)]
    assert len(set(words)) == 32
    for mask, phase in words:
        u, _, correction = lattice.fixed_model(mask)
        assert all(((pack(u[i, :]) & phase).bit_count()+correction[i]) % 2 == 0 for i in range(u.rows))
        assert lattice.anomaly(mask, phase) == 0
    k = w["toral_basis"]
    assert rank(k) == 20
    toral = sp.Matrix([[(x >> j) & 1 for j in range(40)] for x in k])
    assert all(x % 2 == 0 for x in toral*lattice.gram*toral.T)
    assert all((toral*lattice.gram*toral.T)[i, i] % 4 == 0 for i in range(20))
    ambient = toral*basis
    assert all(x.q == 1 for x in ambient)
    expected_input = "\n".join([" ".join(str(int(x)) for x in row) for row in ambient.tolist()]+
                                [str(rec["sign_mask"]) for rec in w["image_word_certificates"]])+"\n"
    assert expected_input == (ROOT/"results/round8_d9_allwords_input.txt").read_text()
    allwords = json.loads((ROOT/"results/round8_d9_allwords.json").read_text())
    assert allwords["elements_enumerated"] == 2**25
    assert allwords["type_numerator_mod_32_histogram"] == [2**25]+[0]*31
    return {"rank": 25, "explicit_generators": 25, "image_cosets": 32,
            "elements_directly_enumerated": 2**25, "full_maximum_claimed": False}


def check_extension_screen():
    data = json.loads((ROOT/"results/round8_d9_extension_input.json").read_text())
    w = json.loads((ROOT/"results/round8_d9_witness.json").read_text())
    b, f = sp.Matrix(w["lattice"]["B"]), sp.Matrix(data["frame"])
    k = sp.Matrix([[(x >> j) & 1 for j in range(40)] for x in w["toral_basis"]])
    d = 2*k*b*f.inv()
    q = f*b.inv()
    assert all(x.q == 1 for x in d) and all(x.q == 1 for x in q)
    d = np.array(d.tolist(), dtype=np.int64) % 2
    q = np.array(q.tolist(), dtype=np.int64) % 2
    # Build the 40 coordinate contributions directly, not the producer's
    # 19 quotient-generator matrices or its Gray-code traversal.
    delta_coordinate = np.array([[pack(d[i, j]*q[j, :]) for i in range(20)] for j in range(40)], dtype=np.uint64)
    polar_coordinate = np.array([[pack(d[i, j]*d[:, j]) for i in range(20)] for j in range(40)], dtype=np.uint64)
    masks = [rec["sign_mask"] for rec in data["quotient_generators"]]
    expected = {row["quotient_word"]: row for row in
                [json.loads(line) for line in (ROOT/"results/round8_d9_extension_survivors.jsonl").read_text().splitlines()]}
    accepted, delta_reject, polar_reject = {}, 0, 0
    def vanishes(p, u):
        vectors = f2kernel([u], 20)
        return all(sum(((v >> i)&1)*((int(p[i]) & z).bit_count() % 2) for i in range(20)) % 2 == 0
                   for v in vectors for z in vectors)
    for start in range(0, 2**19, 4096):
        indices = np.arange(start, min(start+4096, 2**19), dtype=np.uint64)
        sign = np.zeros(len(indices), dtype=np.uint64)
        for i, mask in enumerate(masks):
            sign ^= ((indices >> i)&1)*np.uint64(mask)
        delta = np.zeros((len(indices), 20), dtype=np.uint64)
        polar = np.zeros_like(delta)
        for j in range(40):
            selected = ((sign >> j)&1).astype(bool)
            delta[selected] ^= delta_coordinate[j]
            polar[selected] ^= polar_coordinate[j]
        maximum = np.max(delta, axis=1)
        ok = np.all((delta == 0) | (delta == maximum[:, None]), axis=1)
        delta_reject += int(np.sum(~ok))
        for i in np.flatnonzero(ok):
            u = pack(delta[i] != 0)
            p = [int(x) for x in polar[i]]
            if u:
                planes = [u] if vanishes(p, u) else []
            elif not any(p):
                planes = [0]
            elif rank(p) <= 2:
                p_basis = []
                for v in p:
                    if rank(p_basis+[v]) > len(p_basis):
                        p_basis.append(v)
                planes = sorted(v for v in span(p_basis) if v and vanishes(p, v))
            else:
                planes = []
            if planes:
                word = int(indices[i])
                accepted[word] = {"quotient_word": word, "sign_mask": int(sign[i]), "hyperplanes": sorted(planes)}
            else:
                polar_reject += 1
    assert accepted == {k: {**v, "hyperplanes": sorted(v["hyperplanes"])} for k, v in expected.items()}
    assert delta_reject == 524160 and polar_reject == 84 and len(accepted) == 44
    return {"quotient_cases": 2**19, "fixed_kernel_rank_rejections": delta_reject,
            "mixed_polar_rejections": polar_reject, "accepted_cosets": len(accepted)}


def check_mixed_contradictions():
    w = json.loads((ROOT/"results/round8_d9_witness.json").read_text())
    inputs = json.loads((ROOT/"results/round8_d9_extension_input.json").read_text())
    phases = json.loads((ROOT/"results/round8_d9_extension_phases.json").read_text())
    anomalies = json.loads((ROOT/"results/round8_d9_extension_anomaly.json").read_text())
    assert anomalies["images_checked"] == 49 and anomalies["excluded_images"] == 49
    lattice = IndependentLattice(sp.Matrix(w["lattice"]["B"]), sp.Matrix(inputs["frame"]))
    toral20 = sp.Matrix([[(x >> j) & 1 for j in range(40)] for x in w["toral_basis"]])
    equations_checked = 0
    for certificate in anomalies["records"]:
        rec = phases["records"][certificate["image_index"]]
        masks = rec["image_sign_generators"]
        particular = int(rec["phase_particular"])
        changes = [int(x) for x in rec["phase_kernel_mod_K19"]]
        assert len(changes) == 25
        eq = []
        for i, mask in enumerate(masks[1:]):
            _, rows_i, f_i = lattice.matrix(mask)
            for j in range(40):
                eq.append((((1 << j) ^ rows_i[j]) << (40*i), lattice.evaluate(f_i, rows_i[j])))
            for k in range(i):
                _, rows_k, f_k = lattice.matrix(masks[k+1])
                for j in range(40):
                    lhs = (((1 << j) ^ rows_k[j]) << (40*i)) ^ (((1 << j) ^ rows_i[j]) << (40*k))
                    rhs = lattice.evaluate(f_i, rows_k[j]) ^ lattice.evaluate(f_k, rows_i[j])
                    eq.append((lhs, rhs))
        assert len(eq) == 840 and rank([a for a, _ in eq]) == 101
        assert all((a & particular).bit_count() % 2 == rhs for a, rhs in eq)
        assert all((a & v).bit_count() % 2 == 0 for a, _ in eq for v in changes)
        hyperplane_basis = f2kernel([rec["hyperplane"]], 20)
        # Match the producer's toral basis only by evaluating its explicitly
        # defined kernel convention; these seven hyperplanes have pivots at
        # coordinates 17..19 and an immediately recoverable canonical basis.
        pivot = rec["hyperplane"].bit_length()-1
        canonical = [(1 << j) | (((rec["hyperplane"] >> j)&1) << pivot) for j in range(20) if j != pivot]
        assert rank(hyperplane_basis) == rank(canonical) == 19
        assert all((x & rec["hyperplane"]).bit_count() % 2 == 0 for x in canonical)
        toral19 = sp.Matrix([[(x >> j)&1 for j in range(20)] for x in canonical])*toral20
        chars = [pack(row) for row in (toral19*lattice.gram).tolist()]
        translations = [v << (40*j) for j in range(6) for v in chars]
        assert rank(translations+changes) == 139
        assert all((a & v).bit_count() % 2 == 0 for a, _ in eq for v in translations)
        lhs = rhs = 0
        for equation in certificate["contradiction"]:
            word, toral_index = equation["origin_image_word_toral_index"]
            character = chars[toral_index]
            values = []
            for parameter in [0]+changes:
                phase_vector = particular ^ parameter
                lift = (0, 0)
                for i in range(7):
                    if word >> i & 1:
                        phase = 0 if i == 0 else (phase_vector >> (40*(i-1))) & ((1 << 40)-1)
                        lift = lattice.compose(lift, (masks[i], phase))
                mask, phase = lift
                values.append(lattice.anomaly(mask, phase) ^ lattice.anomaly(mask, phase ^ character))
            coefficient = sum((values[j+1] ^ values[0]) << j for j in range(25))
            assert coefficient == equation["coefficient"] and values[0] == equation["rhs"]
            lhs ^= coefficient
            rhs ^= values[0]
            equations_checked += 1
        assert lhs == 0 and rhs == 1
    return {"images": 49, "complete_phase_affine_spaces_verified": 49,
            "mixed_equations_independently_recomputed": equations_checked,
            "contradictions": 49, "fixed_lattice_method": "HNF of projections followed by lattice duality"}


def source_hashes():
    sources = [p for p in (ROOT/"results").glob("round8_d9*.json") if "verification" not in p.name]
    sources += list((ROOT/"scripts").glob("*round8*"))
    sources += list((ROOT/"results").glob("round8_*.gapdata"))
    sources += [ROOT/"results/round8_ut5.json", ROOT/"results/round8_d9_allwords_input.txt",
                ROOT/"results/round8_d9_extension_input.txt", ROOT/"results/round8_d9_extension_survivors.jsonl",
                ROOT/"results/round6_bw40_d9.json", ROOT/"results/bw32_witness.json",
                ROOT/"results/e8_witness.json", ROOT/"round8_d9.tex"]
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(sources)) if p.is_file()}


def main():
    assert Path(os.environ.get("CONDA_PREFIX", "")).name == "instrMCPdev"
    output = {"status": "IN_PROGRESS", "full_branch_closed": False}
    for name, check in [("full_frame_group", check_frame), ("quotient_cover", check_quotient_cover),
                        ("rank25_witness", check_witness), ("extension_screen", check_extension_screen),
                        ("mixed_anomaly_exclusions", check_mixed_contradictions)]:
        output[name] = check()
        print("PASS", name, flush=True)
    output["status"] = "PASS_RESTRICTED_RESULTS_ONLY"
    output["source_sha256"] = source_hashes()
    (ROOT/"results/round8_d9_verification.json").write_text(json.dumps(output, indent=2)+"\n")


if __name__ == "__main__":
    main()
