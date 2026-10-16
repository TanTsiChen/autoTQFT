"""Exact finite-data audit. Run with Python in the <local-python-env> environment.

No floating-point number decides any identity or inequality. The optional
--import-b2 argument snapshots four prior evidence files, recording their hashes.
After that the audit is self-contained in this directory.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

import numpy as np
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
FIXTURES = OUT / "fixtures"
NAMES = ["d_even_boundaries.json", "ade_boundaries.json",
         "exceptional_boundaries.json", "su3_5_fusion.json"]


def save(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n")


def unpack(entries, rank):
    ans = np.zeros((rank, rank, rank), dtype=np.int64)
    for i, j, k, value in entries:
        ans[i, j, k] = value
    return ans


def su2(level):
    ans = np.zeros((level + 1,) * 3, dtype=np.int64)
    for i, j in product(range(level + 1), repeat=2):
        for k in range(abs(i-j), min(i+j, 2*level-i-j) + 1, 2):
            ans[i, j, k] = 1
    return ans


def ring(n):
    r = len(n)
    eye = np.eye(r, dtype=np.int64)
    units = [i for i in range(r) if np.array_equal(n[i], eye)
             and np.array_equal(n[:, i, :], eye)]
    assert len(units) == 1
    unit = units[0]
    assert n.min() >= 0
    dual = n[:, :, unit].argmax(axis=1)
    assert np.array_equal(n[:, :, unit], eye[dual])
    assert np.array_equal(dual[dual], np.arange(r))
    # Independent matrix form of associativity, with no categorical assumptions.
    assert np.array_equal(np.einsum("ijx,xkl->ijkl", n, n, optimize=True),
                          np.einsum("jkx,ixl->ijkl", n, n, optimize=True))
    for i, j, k in product(range(r), repeat=3):
        assert n[i, j, k] == n[k, dual[j], i] == n[dual[i], k, j]
    return unit, dual


def condensation(c, n, f, a):
    cu, cd = ring(c)
    mu, md = ring(n)
    assert a[cu] == 1 and np.array_equal(a[cd], a)
    assert np.array_equal(f[cu], np.eye(len(n), dtype=np.int64)[mu])
    assert np.array_equal(f[:, mu], a)
    assert (f.sum(axis=0) > 0).all()
    assert np.array_equal(f[cd][:, md], f)
    assert np.array_equal(np.einsum("iu,jv,uvr->ijr", f, f, n, optimize=True),
                          np.einsum("ijk,kr->ijr", c, f, optimize=True))
    assert np.array_equal(f @ f.T, np.einsum("a,jai->ij", a, c))
    assert np.array_equal(np.einsum("iv,vmr,kr->imk", f, n, f, optimize=True),
                          np.einsum("jm,ijk->imk", f, c, optimize=True))
    # Centrality is not part of CondData; it holds in all actual fixtures
    # and, as expected, does not exclude the witness.
    assert np.array_equal(np.einsum("iv,vmp->imp", f, n),
                          np.einsum("iv,mvp->imp", f, n))
    return cu, cd, mu, md


def center_matrices(n, f, local, dual):
    # H_(i,t),mu = sum_s F_i,s N_s,j(t)^mu.
    h = np.einsum("is,stm->itm", f, n[:, local, :]).reshape(-1, len(n))
    gram = h.T @ h
    # Q_mu,nu = [sum_q q * mu * q^* : nu].
    qmat = sum(n[q] @ n[:, dual[q], :] for q in range(len(n)))
    return h, gram, qmat


def audit_bounds(c, n, f, a, unit):
    mc, mm, length = int(c.max()), int(n.max()), int(a.sum())
    lens = f.sum(axis=0)
    heights = f.max(axis=0)
    assert int(f.max()) <= length * mc
    # In fact each induction entry has a square bounded by L M(C).
    assert int(f.max())**2 <= length * mc
    hom = np.einsum("ijw,lw->ijl", c, f @ f.T, optimize=True)
    proj = np.einsum("jm,ijk->imk", f, c, optimize=True)
    supports = [np.flatnonzero(f[:, mu]) for mu in range(len(n))]
    opt_hom = np.zeros_like(n)
    opt_proj = np.zeros_like(n)
    for mu, nu, rho in product(range(len(n)), repeat=3):
        denominator = (f[supports[mu], mu, None, None]
                       * f[supports[nu], nu, None][None, :, :]
                       * f[supports[rho], rho][None, None, :])
        hvals = hom[np.ix_(supports[mu], supports[nu], supports[rho])]
        opt_hom[mu, nu, rho] = (hvals // denominator).min()
        pden = f[supports[mu], mu, None] * f[supports[rho], rho][None, :]
        pvals = proj[:, nu, :][np.ix_(supports[mu], supports[rho])]
        opt_proj[mu, nu, rho] = (pvals // pden).min()
        assert n[mu, nu, rho] * heights[mu] * heights[rho] <= mc * lens[nu]
    assert (n <= opt_hom).all() and (n <= opt_proj).all()
    return dict(M_C=mc, M_wall=mm, L=length, cap=length*mc,
                restriction_lengths=lens.tolist(), restriction_heights=heights.tolist(),
                max_restriction_length=int(lens.max()),
                elementary_K=int(hom.max()), optimized_Hom_bound=int(opt_hom.max()),
                optimized_projection_bound=int(opt_proj.max()),
                max_induction_entry=int(f.max()),
                restriction_square_bound_checked=True,
                optimized_Hom_proves_C15=bool(opt_hom.max() <= length*mc),
                optimized_projection_proves_C15=bool(opt_proj.max() <= length*mc),
                naive_length_bound_fails=bool(lens.max() > length))


def witness():
    c = np.zeros((6, 6, 6), dtype=np.int64)
    c[0] = np.eye(6, dtype=np.int64)
    c[:, 0] = np.eye(6, dtype=np.int64)
    c[1, 1, :] = 1
    for z in range(2, 6):
        c[1, z, 1] = c[z, 1, 1] = 1
        for t in range(2, 6):
            if t != z:
                c[1, z, t] = c[z, 1, t] = 1
        c[z, z, 0] = 1
        for t in range(2, 6):
            if t != z:
                c[z, z, t] = 1
                c[z, t, 1] = c[z, t, z] = c[z, t, t] = 1
    n = np.array([[[1, 0], [0, 1]], [[0, 1], [1, 3]]], dtype=np.int64)
    f = np.array([[1, 0], [1, 1]] + [[0, 1]]*4, dtype=np.int64)
    a = np.array([1, 1, 0, 0, 0, 0], dtype=np.int64)
    _, _, mu, md = condensation(c, n, f, a)
    checks = []
    for local in [[0], [0, 1]]:
        _, g, q = center_matrices(n, f, local, md)
        assert not np.array_equal(g, q)
        checks.append(dict(local=local, HtH=g.tolist(), Q=q.tolist(),
                           satisfies_center_gram=False))
    result = dict(all_CondData_axioms=True, centrality=True,
                  bounds=audit_bounds(c, n, f, a, mu),
                  all_possible_local_subcategories=checks)
    save("witness_audit.json", result)
    return result


def extra_controls():
    """Rank-two arithmetic controls; t >= 2 are based rings, not categories."""
    rows = []
    for t in range(6):
        n = np.array([[[1, 0], [0, 1]], [[0, 1], [1, t]]], dtype=np.int64)
        labels = list(product(range(2), repeat=2))
        c = np.array([[[n[i[0], j[0], k[0]] * n[i[1], j[1], k[1]]
                       for k in labels] for j in labels] for i in labels], dtype=np.int64)
        f = np.array([n[i, j] for i, j in labels], dtype=np.int64)
        a = f[:, 0]
        _, _, mu, md = condensation(c, n, f, a)
        _, g, q = center_matrices(n, f, [0], md)
        assert np.array_equal(g, q)
        assert int(n.max()) <= int(c.max())
        rows.append(dict(t=t, categorical_example=(t < 2),
                         meaning="B x B^rev and the diagonal algebra" if t < 2 else
                         "formal tensor-product based-ring control, not categorifiable",
                         F=f.tolist(), a=a.tolist(), HtH=g.tolist(),
                         M_parent=int(c.max()), M_wall=int(n.max())))
    # Full local subset control: the trivial algebra in Fibonacci.
    fib = np.array([[[1, 0], [0, 1]], [[0, 1], [1, 1]]], dtype=np.int64)
    f = np.eye(2, dtype=np.int64)
    _, _, _, md = condensation(fib, fib, f, np.array([1, 0]))
    _, g, q = center_matrices(fib, f, [0, 1], md)
    assert np.array_equal(g, q)
    save("rank_two_controls.json", dict(diagonal_controls=rows,
         full_local_control=dict(name="trivial algebra in Fibonacci", HtH=g.tolist())))
    x = sp.Symbol("x")
    d = (3 + sp.sqrt(13))/2
    quotient = sp.simplify((2 + 3*d)/(2 + d))
    poly = sp.Poly(sp.minimal_polynomial(quotient, x), x)
    assert poly.as_expr() == 9*x*x - 26*x + 13
    save("dimension_obstruction.json", dict(local_dimension=str(quotient),
         irreducible_polynomial=str(poly.as_expr()), field_trace="26/9",
         algebraic_integer=False, reason="nonintegral rational field trace"))


def fixtures():
    data = {name: json.loads((FIXTURES/name).read_text()) for name in NAMES}
    cases = []
    for row in data["d_even_boundaries.json"]:
        k = row["level"]
        cases.append((f"SU2_{k}:D", su2(k), unpack(row["full_fusion"], row["rank_boundary"]),
                      np.array(row["induction"]), np.array([int(i in [0, k]) for i in range(k+1)]),
                      [Fraction(i*(i+2), 4*(k+2)) % 1 for i in range(k+1)]))
    for row in data["ade_boundaries.json"]:
        if row["type"] == "D4":
            continue
        k, w = row["level"], row["witness"]
        cases.append((f"SU2_{k}:{row['type']}", su2(k),
                      unpack(w["boundary_fusion"], row["rank_boundary"]),
                      np.array(w["induction"]), np.array(w["algebra_multiplicities"]),
                      [Fraction(i*(i+2), 4*(k+2)) % 1 for i in range(k+1)]))
    for row in data["exceptional_boundaries.json"]:
        k, labels = row["level"], row["labels"]
        if row["family"] == "G2":
            c = unpack(row["fusion"], len(labels))
            twists = list(map(Fraction, row["twists"]))
        else:
            record = data["su3_5_fusion.json"]
            assert record["labels"] == labels
            c = unpack(record["fusion"], len(labels))
            twists = [Fraction(a*a+b*b+a*b+3*a+3*b, 3*(k+3)) % 1 for a, b in labels]
        f = np.array(row["induction"])
        cases.append((f"{row['family']}_{k}", c, unpack(row["boundary_fusion"], f.shape[1]),
                      f, np.array(row["algebra"]), twists))
    assert len(cases) == 15
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--import-b2", type=Path)
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    if args.import_b2:
        FIXTURES.mkdir(exist_ok=True)
        provenance = []
        for name in NAMES:
            src = args.import_b2 / name
            content = src.read_bytes()
            (FIXTURES/name).write_bytes(content)
            provenance.append(dict(source=str(src), copy=f"results/fixtures/{name}",
                                   sha256=sha256(content).hexdigest()))
        save("fixture_provenance.json", provenance)
    witness()
    extra_controls()
    print("Witness: all original axioms pass; every local choice fails center Gram.", flush=True)
    rows = []
    for name, c, n, f, a, twists in fixtures():
        cu, cd, mu, md = condensation(c, n, f, a)
        # A simple module is local iff its underlying twist is scalar.
        local = [v for v in range(len(n)) if len({twists[i] for i in range(len(c)) if f[i, v]}) == 1]
        assert mu in local and all(int(md[t]) in local for t in local)
        outside = [t for t in range(len(n)) if t not in local]
        for s, t in product(local, repeat=2):
            assert not n[s, t, outside].any()
        h, g, q = center_matrices(n, f, local, md)
        assert np.array_equal(g, q), (name, local, g-q)
        z = f[:, local] @ f[:, local].T
        assert int(np.trace(z)) == len(n)
        assert np.array_equal(z[cu], a)
        row = dict(name=name, rank_C=len(c), rank_wall=len(n), local=local,
                   center_gram_checked=True, modular_invariant_trace=int(np.trace(z)),
                   gram_equals_Z=bool(np.array_equal(f @ f.T, z)),
                   **audit_bounds(c, n, f, a, mu))
        assert row["M_wall"] <= row["cap"]
        rows.append(row)
        print(name, {k: row[k] for k in ["M_wall", "cap", "optimized_Hom_bound", "optimized_projection_bound"]}, flush=True)
        if name == "SU2_4:D":
            save("alpha_codomain_control.json", dict(name=name, local=local,
                FFt=(f@f.T).tolist(), Z=z.tolist(), differing_entry=[1, 1],
                FFt_entry=int((f@f.T)[1, 1]), Z_entry=int(z[1, 1])))
    save("exact_case_audit.json", rows)
    save("audit_status.json", dict(all_checks_passed=True, cases=len(rows),
         center_identity_passes=15, witness_excluded=True, universal_C15_proved=False,
         categorical_counterexample_found=False,
         input_hashes={p.name: sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/"inputs").iterdir()) if p.is_file()}))


if __name__ == "__main__":
    main()
