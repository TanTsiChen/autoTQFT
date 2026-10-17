"""Independent GAP stabilizers, direct quadratic value counts, and codes.

This verification intentionally does not import the binary elimination
or Witt-index implementation used to produce the certificates.
"""
import sys
sys.dont_write_bytecode = True
from collections import Counter
from itertools import combinations, product
from fractions import Fraction
from pathlib import Path
import hashlib
import json
import os
import subprocess
import numpy as np
from sympy import Matrix

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT/path).read_text())


def gap_check(cases):
    lines = ["cases := ["]
    expected_ids = {"A5^4D4": [48, 29], "A7^2D5^2": [8, 3],
                    "A9^2D6": [4, 1], "A11D7E6": [2, 1], "D10E7^2": [2, 1]}
    for case in cases:
        types = case["root_factors"]
        sizes = [n+1 if k == "A" else 4 if k == "D" else 3 if n == 6 else 2 for k, n in types]
        words = list(product(*(range(s) for s in sizes)))
        index = {w: j+1 for j, w in enumerate(words)}
        maps = []
        for i, (kind, n) in enumerate(types):
            if kind == "A" or (kind == "E" and n == 6) or (kind == "D" and n % 2):
                local = [tuple(-a % sizes[i] for a in range(sizes[i]))]
            elif kind == "D":
                local = [(0, 1, 3, 2)]
                if n == 4:
                    local.append((0, 2, 1, 3))
            else:
                local = []
            for d in local:
                maps.append([index[w[:i]+(d[w[i]],)+w[i+1:]] for w in words])
        for i in range(len(types)):
            for j in range(i+1, len(types)):
                if types[i] == types[j]:
                    def swap(w):
                        v = list(w);v[i], v[j] = v[j], v[i];return tuple(v)
                    maps.append([index[swap(w)] for w in words])
        counts = Counter(r["rank"] for r in case["subgroups"])
        if len(lines) > 1:
            lines.append(",")
        lines.append('rec(name:="'+case["lattice"]+'",order:='+str(case["full_component_group_order"])+
                     ',id:='+str(expected_ids[case["lattice"]])+',counts:='+str([counts[i] for i in range(max(counts)+1)])+
                     ',glue_indices:='+str([index[tuple(w)] for w in case["glue_code"]])+
                     ',ambient_generators:=['+','.join('PermList('+str(p)+')' for p in maps)+'])')
    lines.append("];;")
    (ROOT/"results/gap_input.g").write_text("\n".join(lines)+"\n")
    env = os.environ.copy()
    env["DYLD_LIBRARY_PATH"] = "/opt/homebrew/opt/gmp/lib:/opt/homebrew/opt/readline/lib:"+env["CONDA_PREFIX"]+"/lib"
    with (ROOT/"results/gap_verification.log").open("w") as log:
        p = subprocess.run([str(ROOT.parent/"K1/gap/bin/gap"), "-l", str(ROOT.parent/"K1/gap/share/gap"),
                            "-q", "-A", "-T", "scripts/verify_gap.g"], cwd=ROOT, env=env,
                           stdout=log, stderr=subprocess.STDOUT, timeout=120)
    log = (ROOT/"results/gap_verification.log").read_text()
    assert p.returncode == 0 and "Error" not in log and "error" not in log, log
    result = read("results/gap_verification.json")
    assert len(result) == 5
    return result


def q_counts(gram):
    g = np.array(gram, dtype=np.int64)
    n = len(g)
    # A direct value table using v -> v+e_i, not a Witt decomposition.
    vals = np.zeros(1 << n, dtype=np.uint8)
    for i in range(n):
        x = np.arange(1 << i, dtype=np.uint32)
        cross = np.zeros(len(x), dtype=np.uint8)
        for j in range(i):
            if g[i,j] & 1:
                cross ^= ((x >> j) & 1).astype(np.uint8)
        vals[1 << i:1 << (i+1)] = vals[:1 << i] ^ cross ^ ((g[i,i]//2) & 1)
    radical = []
    for v in range(1 << n):
        if all(sum(((v >> i) & 1)*int(g[i,j]) for i in range(n)) % 2 == 0 for j in range(n)):
            radical.append(v)
    return dict(dimension=n, zeros=int(np.count_nonzero(vals == 0)),
                ones=int(np.count_nonzero(vals)), radical_vectors=radical,
                radical_values=[int(vals[v]) for v in radical])


def rref_spaces(n, d):
    for pivots in combinations(range(n), d):
        entries = [(i, j) for i, p in enumerate(pivots) for j in range(p+1, n) if j not in pivots]
        for mask in range(1 << len(entries)):
            rows = [1 << p for p in pivots]
            for k, (i, j) in enumerate(entries):
                rows[i] |= ((mask >> k) & 1) << j
            yield rows


def code_check():
    counts = {}
    for n, modulus in ((6, 2), (8, 4)):
        by_dim = Counter()
        for d in range(n//2+1):
            for rows in rref_spaces(n, d):
                if any(r.bit_count() % modulus for r in rows):
                    continue
                if any((r&s).bit_count() % 2 for i, r in enumerate(rows) for s in rows[:i]):
                    continue
                by_dim[d] += 1
                if n == 6:
                    columns = Counter(sum(((r >> j) & 1) << i for i, r in enumerate(rows)) for j in range(n))
                    assert all(m % 2 == 0 for m in columns.values())
        counts[str(n)] = dict(by_dim)
    a5 = read("results/A5_4D4_exclusion.json")["Spin8_certificates"]
    assert sum(counts["6"].values()) == a5["self_orthogonal_length6_codes"]
    assert sum(counts["8"].values()) == a5["doubly_even_length8_codes"]
    assert counts["8"][4] == a5["maximal_length8_codes"] == 30
    # Enumerate negative supports, independently of the 3^7 multiplicity scan.
    simplex = [sum(((a & (j+1)).bit_count()%2) << (2*j+k) for j in range(7) for k in range(2)) for a in range(8)]
    constant = [v for v in range(1 << 14) if v.bit_count() % 4 == 0 and
                all((v & w).bit_count() % 4 == 0 for w in simplex)]
    assert set(constant) == set(simplex)
    return dict(code_counts_by_dimension=counts, Spin14_sign_supports_checked=1 << 14,
                Spin14_constant_cosets=len(constant), Spin14_constant_one_cosets=0)


def matrix_lifts_check():
    results = []
    # Basis/pair tests prove the polarization identity. Deterministic
    # arbitrary integer pairs also verify the actual sign convention.
    for case in read("results/lattice_models.json")["cases"]:
        g = np.array(case["gram"], dtype=object)
        assert Matrix(case["gram"]).det() == 1
        m = np.tril(g, -1)+np.diag([g[i,i]//2 for i in range(24)])
        checked = 0
        for lift in case["component_lifts"]:
            a = np.array(lift["lattice_matrix_rows"], dtype=object)
            assert np.array_equal(a @ g @ a.T, g)
            terms = lift["lift_sign_quadratic_terms"]
            eta = lambda x: sum(int(x[i])*int(x[j]) for i,j in terms) % 2
            for t in range(30):
                x = np.array([((t+3)*(i+5)+i*i)%7-3 for i in range(24)], dtype=object)
                y = np.array([((t+7)*(i+1)+2*i*i)%5-2 for i in range(24)], dtype=object)
                assert (eta(x+y)-eta(x)-eta(y)-int((x@a)@m@(y@a).T-x@m@y.T)) % 2 == 0
                checked += 1
        results.append(dict(lattice=case["lattice"], exact_isometry_lifts=len(case["component_lifts"]),
                            additional_integer_cocycle_checks=checked))
    return results


def exceptional_and_remaining_checks():
    from d10_exclusion import families
    d10 = read("results/D10E7_2_exclusion.json")
    expected = {r["family"]: r["constant_one_derivatives"] for r in d10["E7_function_audit"]["all_family_derivative_checks"]}
    checked = 0
    for fam in families():
        # Walsh support criterion for an anti-period; this does not use
        # the direct derivative scan in the producer.
        spectrum = [1-2*x for x in fam["values"]]
        step = 1
        while step < len(spectrum):
            for start in range(0,len(spectrum),2*step):
                for j in range(step):
                    a,b = spectrum[start+j],spectrum[start+j+step]
                    spectrum[start+j],spectrum[start+j+step] = a+b,a-b
            step *= 2
        support = [i for i,x in enumerate(spectrum) if x]
        directions = [z for z in range(1,len(spectrum)) if all((z&i).bit_count()%2 for i in support)]
        assert directions == expected[fam["name"]]
        checked += 1
    # Breadth-first enumeration of additive subgroups with a linear
    # two-OR restriction; distinct from the producer's RREF scan.
    f = lambda x: int(bool(x&7)) ^ int(bool(x>>3))
    layer = {frozenset([0])}
    counts = {}
    d = 0
    while layer:
        counts[d] = len(layer)
        nxt = set()
        for group in layer:
            for x in range(1,64):
                if x not in group and all(f(x^y) == (f(x)^f(y)) for y in group):
                    nxt.add(group | frozenset(x^y for y in group))
        layer = nxt; d += 1
    target = {int(k):v for k,v in d10["E7_function_audit"]["two_OR_linear_subspaces_by_dimension"].items() if v}
    assert counts == target and max(counts) == 3
    rm = [65535]+[sum(((j>>i)&1)<<j for j in range(16)) for i in range(4)]
    gens = rm+[r << 16 for r in rm]+[255 << 32]
    words = [0]
    for g in gens:
        words += [w^g for w in words]
    assert len(set(words)) == 2048 and all(w.bit_count()%8 == 0 for w in words)
    for wt in range(0,37,4):
        for t in (0,1):
            assert ((wt//4+t)%2 == 0) == ((wt+4*t)%8 == 0)
    a7 = read("results/A7_2D5_2_partial.json")
    q = q_counts(a7["torus_gram"])
    assert (q["zeros"],q["ones"]) == (8320,8064)
    assert q["radical_values"] == [0]*4
    # Exact eigenangle calculation on every element of the rank-ten
    # projective unitary kernel cover, independently of its Boolean formula.
    def anomaly(pauli,radical,phase):
        if pauli == 0:
            angles = [Fraction(phase,8)+Fraction((radical>>j)&1,2)
                      for j in range(4) for _ in range(2)]
        elif pauli == 3:
            angles = [Fraction(phase,8)+Fraction(s,4) for _ in range(4) for s in (-1,1)]
        else:
            angles = [Fraction(phase,8)+Fraction(s,2) for _ in range(4) for s in (0,1)]
        total = sum(angles)
        assert total.denominator == 1
        angles[0] -= total
        return 2*sum(a*a for a in angles)
    for w in range(1024):
        pauli,r1,r2 = w&3,(w>>2)&7,(w>>5)&7
        u,v = w>>8&1,w>>9&1
        fval = anomaly(pauli,r1,4*u+2*v)+anomaly(pauli,r2,2*v)
        assert fval.denominator == 1
        expected_f = int(pauli == 0)*((r1.bit_count()+r2.bit_count())%2)
        assert int(fval)%2 == expected_f
    assert a7["verdict"] == "OPEN" and a7["full_rank_upper_bound"] == 16
    assert a7["superseded_by"] == "results/A7_2D5_2_exclusion.json"
    assert sum(r["rank16_excluded"] for r in a7["subgroups"]) == 6
    a7_final = read("results/A7_2D5_2_exclusion.json")
    a7_check = read("results/A7_orbifold_independent.json")
    assert a7_final["verdict"] == "EXCLUDED" and a7_final["full_rank_bound"] == 15
    assert a7_final["excluded_component_images"] == 8 and not a7_final["unresolved_component_generator_indices"]
    assert a7_check["all_checks_passed"]
    return dict(E8_Walsh_function_checks=checked, two_OR_BFS_counts=counts,
                length40_rank11_words_checked=len(words),
                length40_upper_bound_is_published_input=True,
                A7_direct_torus_counts=q, exact_unitary_kernel_eigenangle_checks=1024,
                A7_historical_unresolved_images=a7["unresolved_component_generator_indices"],
                A7_current_verdict=a7_final["verdict"], A7_unresolved_images=[],
                A7_independent_orbifold_checks=a7_check)


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    cases = read("results/mixed_glue_models.json")["cases"]
    gap = gap_check(cases)
    a9 = read("results/A9_2D6_exclusion.json")
    q = q_counts(a9["torus_gram"])
    assert q["zeros"] == q["ones"] == 1 << 17
    assert len(q["radical_vectors"]) == 4 and sum(q["radical_values"]) == 2
    from lattice_models import cartan  # only the independently inspected Cartan graph
    q11, q6 = q_counts([list(map(int, cartan("A",11).row(i))) for i in range(11)]), q_counts([list(map(int, cartan("E",6).row(i))) for i in range(6)])
    assert q11["zeros"] == 992 and q11["ones"] == 1056
    assert q6["zeros"] == 28 and q6["ones"] == 36
    code = code_check()
    lifts = matrix_lifts_check()
    continuation = exceptional_and_remaining_checks()
    files = sorted((ROOT/"inputs").rglob("*"))
    hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files if p.is_file()}
    out = dict(all_checks_passed=True, environment=os.environ["CONDA_DEFAULT_ENV"],
               GAP_full_discriminant_stabilizers=gap,
               direct_torus_value_counts={"A9_2_odd_extension": q, "A11": q11, "E6": q6},
               independent_code_checks=code, independent_cocycle_checks=lifts,
               exceptional_and_remaining_checks=continuation,
               input_sha256=hashes)
    (ROOT/"results/independent_verification.json").write_text(json.dumps(out, indent=2)+"\n")
    print("Independent checks passed for five groups and all five full exclusions, including the A7 orbifold closure.")


if __name__ == "__main__":
    main()
