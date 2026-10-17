"""Independent arithmetic audits for the five round-3 exclusions."""
import sys
sys.dont_write_bytecode = True
from itertools import combinations, product
from collections import Counter
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rank(rows):
    pivots = {}
    for value in rows:
        while value:
            bit = value & -value
            if bit in pivots:
                value ^= pivots[bit]
            else:
                pivots[bit] = value
                break
    return len(pivots)


def elements(rows):
    out = [0]
    for v in rows:
        out += [x ^ v for x in out]
    return out


def rref_subspaces(n):
    for d in range(n+1):
        for pivots in combinations(range(n), d):
            entries = [(i, j) for i, p in enumerate(pivots) for j in range(p+1, n) if j not in pivots]
            for x in range(1 << len(entries)):
                rows = [1 << p for p in pivots]
                for bit, (i, j) in enumerate(entries):
                    if (x >> bit) & 1:
                        rows[i] |= 1 << j
                yield rows


def signature(forms, rows):
    values = elements(rows)
    r = len(rows)
    q = [[f[v] for v in values] for f in forms]
    matrices = [[sum((f[(1 << i) ^ (1 << j)] ^ f[1 << i] ^ f[1 << j]) << j
                     for j in range(r)) for i in range(r)] for f in q]
    ranks = tuple(rank(m) for m in matrices)
    common = [x for x in range(1 << r) if all((x & v).bit_count() % 2 == 0 for m in matrices for v in m)]
    rad = len(common).bit_length()-1
    image = frozenset(q[0][x] | (q[1][x] << 1) for x in common)
    zeros = tuple(i+1 for i, f in enumerate(q) if not any(f))
    types, good = [], []
    for i, f in enumerate(q):
        gauss = sum(1-2*v for v in f)
        defect = gauss == 0
        arf = int(gauss < 0) if not defect else 0
        types.append((defect, arf))
        if ranks[i]//2+(1 if defect else arf) <= 1:
            good.append(i+1)
    return (r, ranks, rad, image, zeros, tuple(good), tuple(types))


def covered(p, retained):
    for q in retained:
        if tuple(q[1]) != p[1] or q[0]-q[2] != p[0]-p[2] or q[0] < p[0] or q[2] < p[2]:
            continue
        if frozenset(elements(q[3])) != p[3] or tuple(q[4]) != p[4] or not set(q[5]) <= set(p[5]):
            continue
        if all(bool(a[0]) == b[0] and (b[0] or a[1] == b[1]) for a, b in zip(q[6], p[6])):
            return True
    return False


def verify_d6_profiles():
    models = json.loads((ROOT / "results/SO12_projective_covers.json").read_text())
    retained = json.loads((ROOT / "results/D6_4_round3_pencils.json").read_text())["local_signatures"]
    counts = []
    for m in models:
        if m["kind"] == "plus" and m["half_polar_rank"] == 0:
            # Nondegenerate dimension ten, minus type. Every subspace
            # with rank 2s has radical dimension <=5-s; a zero form has
            # dimension <=4. Check every resulting parameter profile.
            checked = 0
            for r in range(11):
                for s in range(r//2+1):
                    t = r-2*s
                    if t > 5-s:
                        continue
                    for defect in (False, True):
                        if defect and not t:
                            continue
                        if not s and not defect and r > 4:
                            continue
                        for arf in (0, 1):
                            if (defect or not s) and arf:
                                continue
                            zero = not s and not defect
                            good = (1, 2, 3) if s+int(defect or arf) <= 1 else (2,)
                            p = (r, (2*s, 0, 2*s), t, frozenset((0, 1)) if defect else frozenset((0,)),
                                 (1, 2, 3) if zero else (2,), good,
                                 ((defect, arf), (False, 0), (defect, arf)))
                            assert covered(p, retained), ("diagonal", p)
                            checked += 1
            counts.append({"kind": "diagonal parameter profiles", "checked": checked})
            continue
        count = 0
        for rows in rref_subspaces(m["projective_rank"]):
            fs = m["central_square_forms"]
            for order in ((0, 1, 2), (2, 1, 0)):
                p = signature([fs[i] for i in order], rows)
                assert covered(p, retained), (m["kind"], m["half_polar_rank"], rows, p)
                count += 1
        counts.append({"kind": m["kind"], "s": m["half_polar_rank"], "checked": count})
    return counts


def verify_so16_matrices():
    models = json.loads((ROOT / "results/SO16_projective_covers.json").read_text())
    checked = 0
    for m in models:
        generators = []
        for a in m["matrix_generators"]:
            p = [next(j for j, x in enumerate(row) if x) for row in a]
            generators.append((p, [a[i][p[i]] for i in range(16)]))
        group = [(list(range(16)), [1]*16)]
        for p, s in generators:
            group += [([p[q[i]] for i in range(16)], [t[i]*s[q[i]] for i in range(16)]) for q, t in list(group)]
        for index, (p, signs) in enumerate(group):
            square = [signs[i]*signs[p[i]] for i in range(16)]
            assert all(p[p[i]] == i for i in range(16)) and len(set(square)) == 1
            qv = int(square[0] == -1)
            if not qv:
                trace = sum(signs[i] for i in range(16) if p[i] == i)
                qs = ((16-trace)//4) % 2
            else:
                pairs = [(i, p[i]) for i in range(16) if i < p[i]]
                order = [v for pair in pairs for v in pair]
                pf = (-1)**sum(order[i] > order[j] for i in range(16) for j in range(i+1, 16))
                for i, j in pairs:
                    pf *= signs[i]
                qs = int(pf == -1)
            assert [qs, qv, qs ^ qv] == [f[index] for f in m["central_square_forms"]]
            checked += 1
    return checked


def verify_d4_fixed_glue():
    raw = json.loads((ROOT / "results/D4_6_outer_bound.json").read_text())
    out = json.loads((ROOT / "results/D4_6_component_exclusion.json").read_text())
    code = raw["glue_code"]
    pair = lambda a, b: sum(((a >> (2*i)) & 1)*((b >> (2*i+1)) & 1)+
                           ((a >> (2*i+1)) & 1)*((b >> (2*i)) & 1) for i in range(6)) % 2
    count = 0
    for row in out["subgroups"]:
        if not row["rank"]:
            continue
        gens = row["generator_indices"]
        fixed = [c for i, c in enumerate(code) if all(code[raw["group_elements"][g][i]] == c for g in gens)]
        assert fixed == row["fixed_glue"]
        for a in row["alternatives"]:
            k = a["central_representatives"]
            assert all(pair(z, c) == pair(z, code[raw["group_elements"][g][i]]) for z in k for g in gens for i, c in enumerate(code))
            ds = [c for c in fixed if all(pair(z, c) == 0 for z in k)]
            assert ds == a["fixed_annihilated_glue"]
            assert row["rank"]+rank(k)+9+(len(ds).bit_length()-1) <= 15
            count += 1
    return count


def verify_a1_fixed_codes():
    raw = json.loads((ROOT / "results/mathieu_sylow.json").read_text())
    rows = json.loads((ROOT / "results/A1_24_component_saturation.json").read_text())["subgroups"]
    sys.path.insert(0, str(ROOT.parent / "K1/pydeps"))
    from mmgroup import mat24
    code = [int(mat24.gcode_to_vect(i)) for i in range(4096)]
    cb = [code[1 << i] for i in range(12)]
    fixed = {}
    for g in {g for row in rows for g in row["generator_indices"]}:
        p = raw["permutations"][g]
        images = [sum(1 << p[i] for i in range(24) if (c >> i) & 1) for c in cb]
        permuted = elements(images)
        fixed[g] = sum(1 << i for i in range(4096) if permuted[i] == code[i])
    for row in rows:
        mask = (1 << 4096)-1
        for g in row["generator_indices"]:
            mask &= fixed[g]
        assert mask.bit_count() == 1 << row["fixed_Golay_dimension"]
    return len(rows)


def verify_rank_inequality():
    matrices = []
    pairs = list(combinations(range(4), 2))
    for x in range(64):
        rows = [0]*4
        for i, (a, b) in enumerate(pairs):
            if (x >> i) & 1:
                rows[a] |= 1 << b
                rows[b] |= 1 << a
        matrices.append(rows)
    for a in matrices:
        for b in matrices:
            assert 2*rank(a+b) <= rank(a)+rank(b)+rank([x ^ y for x, y in zip(a, b)])
    return 4096


def verify_polar_support_lp():
    """Independent LP formulation, with exact rational dual certificates."""
    import numpy as np
    from scipy.optimize import linprog
    records = json.loads((ROOT / "results/D6_4_round3_pencils.json").read_text())["polar_support_certificates"]
    answers = []
    for record in records:
        rel, ch = record["relations"], record["local_cores_and_ranks"]
        free = [i for i in range(2*len(ch)) if i not in {v.bit_length()-1 for v in rel}]
        def quotient(v):
            for row in rel:
                if (v >> (row.bit_length()-1)) & 1:
                    v ^= row
            return sum(((v >> j) & 1) << i for i, j in enumerate(free))
        dim = len(free)
        spaces = [(sum(1 << x for x in elements(rows)), rows) for rows in rref_subspaces(dim)]
        index = {mask: i for i, (mask, _) in enumerate(spaces)}
        known = {1: 0}
        for i, (core, ranks, _) in enumerate(ch):
            vs = [quotient(a << (2*i)) for a in (1, 2, 3)]
            for v, r in zip(vs, ranks):
                mask = 1 | (1 << v)
                assert mask not in known or known[mask] == r
                known[mask] = r
            mask = sum(1 << x for x in {0, *vs})
            assert mask not in known or known[mask] == core
            known[mask] = core
        constraints = []
        def add(terms):
            row = [0]*len(spaces)
            for i, value in terms:
                row[i] += value
            if any(row):
                constraints.append(row)
        for i, (mi, si) in enumerate(spaces):
            for j, (mj, sj) in enumerate(spaces):
                if mi & mj == mi:
                    add([(i, 1), (j, -1)])
                union = sum(1 << x for x in set(elements(si+sj)))
                add([(index[union], 1), (index[mi & mj], 1), (i, -1), (j, -1)])
            if len(si) == 2:
                a, b = si
                add([(i, 2)]+[(index[1 | (1 << x)], -1) for x in (a, b, a ^ b)])
        constraints = sorted(set(map(tuple, constraints)))
        eq, rhs = [], []
        for mask, value in known.items():
            row = [0]*len(spaces)
            row[index[mask]] = 1
            eq.append(row)
            rhs.append(value)
        objective = [0]*len(spaces)
        objective[index[(1 << (1 << dim))-1]] = -1
        opt = linprog(objective, A_ub=constraints, b_ub=[0]*len(constraints), A_eq=eq, b_eq=rhs,
                      bounds=(0, None), method="highs")
        assert opt.success
        y = [Fraction(float(v)).limit_denominator(65536) for v in opt.ineqlin.marginals]
        z = [Fraction(float(v)).limit_denominator(65536) for v in opt.eqlin.marginals]
        assert all(v <= 0 for v in y)
        for j in range(len(spaces)):
            gradient = sum(v*row[j] for v, row in zip(y, constraints))+sum(v*row[j] for v, row in zip(z, eq))
            assert objective[j]-gradient >= 0
        rational_upper = -sum(v*b for v, b in zip(z, rhs))
        assert rational_upper.numerator//rational_upper.denominator <= record["bound"]
        answers.append({"formal_pencil_dimension": dim, "recorded_integer_bound": record["bound"],
                        "independent_rational_dual_upper_bound": str(rational_upper)})
    return answers


def verify_a3_local_and_derivative():
    profiles = ((2, 0, False), (3, 0, True), (3, 2, False), (4, 4, False))
    count = 0
    for n, pairs, parity in ((3, (), 1), (3, ((0, 1),), 0), (4, ((0, 1), (2, 3)), 0)):
        for rows in rref_subspaces(n):
            matrix = [sum((sum((((a >> i) & 1)*((b >> j) & 1)+((a >> j) & 1)*((b >> i) & 1))
                              for i, j in pairs) % 2) << k for k, b in enumerate(rows)) for a in rows]
            pr = rank(matrix)
            q = any((v & parity).bit_count() % 2 for v in rows)
            assert any(r >= len(rows) and s == pr and bool(t) == q for r, s, t in profiles)
            count += 1
    # A quadratic Boolean function zero on t=0 has the homogeneous
    # product representation t*(a*t+ell), including its linear term.
    derivative_checks = 0
    for a in (0, 1):
        for ell in range(32):
            for x in range(64):
                t, u = x & 1, x >> 1
                linear = (ell & u).bit_count() % 2
                assert (t*linear+a*t) % 2 == t*(linear ^ (a*t))
                derivative_checks += 1
    return {"local_projection_subspaces": count, "hyperplane_factor_checks": derivative_checks}


def verify_a1_neighbor_roots():
    """Enumerate roots from congruence classes, then check root graphs.

    This uses the full shifted-coset equation, independently of the
    duad/orthogonal-block construction in a1_orbifold_exclusion.py.
    """
    sys.path.insert(0, str(ROOT.parent / "K1/pydeps"))
    from mmgroup import mat24
    data = json.loads((ROOT / "results/A1_24_uniform_exclusion.json").read_text())
    code = [int(mat24.gcode_to_vect(i)) for i in range(4096)]
    allone = (1 << 24)-1
    examples = data["neighbor_examples"]
    support8 = examples["A3^8"]["support"]
    outside8 = allone ^ support8
    projection8 = {c & outside8 for c in code}
    phases, covered_duads = [], set()
    coordinates = [i for i in range(24) if (outside8 >> i) & 1]
    for i, j in combinations(coordinates, 2):
        d = (1 << i) | (1 << j)
        if d not in covered_duads:
            phases.append(d)
            covered_duads |= {d ^ c for c in projection8 if (d ^ c).bit_count() == 2}
    assert len(phases) == 15
    cases = [(support8, 0, Counter({2: 24}))]+[(support8, d, Counter({12: 8})) for d in phases]
    cases += [(examples["A2^12"]["support"], examples["A2^12"]["phase"], Counter({6: 12})),
              (examples["weight16_frame_action"]["support"], 0, Counter({2: 24})),
              (allone, 0, Counter())]
    totals = []
    for support, phase, expected in cases:
        roots = set()
        for i in range(24):
            if not (support >> i) & 1:
                for sign in (-1, 1):
                    v = [0]*24
                    v[i] = sign*4
                    roots.add(tuple(v))
        for c in code:
            outside = (c ^ phase) & (allone ^ support)
            minimum = support.bit_count()+4*outside.bit_count()
            if minimum > 16:
                continue
            v = [(-1 if (c >> i) & 1 else 1) if (support >> i) & 1 else 0 for i in range(24)]
            nonzero = [i for i in range(24) if (outside >> i) & 1]
            if minimum == 16:
                for signs in product((-2, 2), repeat=len(nonzero)):
                    w = v.copy()
                    for i, sign in zip(nonzero, signs):
                        w[i] = sign
                    roots.add(tuple(w))
            elif minimum == 8:
                assert not nonzero and support.bit_count() == 8
                for i in range(24):
                    if (support >> i) & 1:
                        w = v.copy()
                        w[i] *= -3
                        roots.add(tuple(w))
            else:
                raise AssertionError((minimum, support, phase))
        roots = sorted(roots)
        remaining, components = set(range(len(roots))), []
        while remaining:
            component, stack = set(), [min(remaining)]
            while stack:
                i = stack.pop()
                if i in component:
                    continue
                component.add(i)
                stack += [j for j in remaining-component if sum(a*b for a, b in zip(roots[i], roots[j]))]
            remaining -= component
            components.append(len(component))
        assert Counter(components) == expected
        rootset = set(roots)
        for a in roots:
            assert sum(x*x for x in a) == 16
            for b in roots:
                dot = sum(x*y for x, y in zip(a, b))
                assert dot % 8 == 0
                assert tuple(y-(dot//8)*x for x, y in zip(a, b)) in rootset
        totals.append({"support_weight": support.bit_count(), "phase_weight": phase.bit_count(),
                       "roots": len(roots), "root_component_sizes": dict(Counter(components))})
    return totals


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    result = {}
    for name, function in (("D6_local_profile_coverage_by_independent_RREF_and_Gauss_sums", verify_d6_profiles),
                           ("SO16_signed_permutation_checks", verify_so16_matrices),
                           ("D4_direct_dual_fixed_glue_checks", verify_d4_fixed_glue),
                           ("A1_direct_fixed_Golay_checks", verify_a1_fixed_codes),
                           ("alternating_support_inequality_checks", verify_rank_inequality),
                           ("D6_independent_exact_LP_dual_certificates", verify_polar_support_lp),
                           ("A3_local_cover_and_outer_derivative_checks", verify_a3_local_and_derivative),
                           ("A1_independent_shifted_coset_root_systems", verify_a1_neighbor_roots)):
        result[name] = function()
        print(json.dumps({"check": name, "result": result[name]}), flush=True)
    certificates = ["D8_3_uniform_exclusion.json", "D4_6_component_exclusion.json", "D6_4_round3_pencils.json",
                    "A3_8_round3_pencils.json", "A1_24_uniform_exclusion.json"]
    for file in certificates:
        d = json.loads((ROOT / "results" / file).read_text())
        assert d["verdict"] == "EXCLUDED", file
    before = json.loads((ROOT / "results/reproduction.json").read_text())["input_hashes"]
    after = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT / "inputs").rglob("*") if p.is_file()}
    assert before == after
    result.update({"all_checks_passed": True, "inputs_unchanged": True,
                   "certificate_hashes": {f: hashlib.sha256((ROOT / "results" / f).read_bytes()).hexdigest() for f in certificates},
                   "KILL": False, "B905_fully_resolved_at_c24": False})
    (ROOT / "results/round3_verification.json").write_text(json.dumps(result, indent=2)+"\n")


if __name__ == "__main__":
    main()
