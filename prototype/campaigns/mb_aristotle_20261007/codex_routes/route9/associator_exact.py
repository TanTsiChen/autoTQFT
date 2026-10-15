"""Exact branch inventories and conditional integrated certificates for round 9.

All files are written below the working directory. No positivity is used.
The paired Izumi presentation is distinguished from the weaker spherical
three-Heisenberg rotation decomposition throughout the output.
"""
from collections import Counter
from dataclasses import asdict
from itertools import combinations_with_replacement
import itertools
import argparse
import csv
import json
from pathlib import Path

import sympy as sp

from izumi_experiment import branches, trivial_branch

OUT = Path("results/associator_6_4")


def rational_vector(v):
    return [str(x) for x in v]


def minimal_integrated_system(br):
    """Only A1 and A7 and their duals: no A8, A9, or positivity."""
    k, bar = br.k, br.pairing
    unseen = set(itertools.product(range(k), repeat=4))
    orbits = []
    while unseen:
        orbit = {min(unseen)}
        stack = list(orbit)
        while stack:
            r, s, t, u = stack.pop()
            for other in ((s, bar[t], bar[r], u), (t, bar[s], r, bar[u])):
                if other not in orbit:
                    orbit.add(other)
                    stack.append(other)
        unseen -= orbit
        if all((br.charges[r]+br.charges[s]-br.charges[t]-br.charges[u]) % br.n == 0
               for r, s, t, u in orbit):
            orbits.append(sorted(orbit))
    A = sp.zeros(2*k*k, len(orbits))
    for j, orbit in enumerate(orbits):
        for r, s, t, u in orbit:
            A[s*k+u, j] += 1
            A[k*k+r*k+t, j] += 1
    diagonal = sp.Matrix([int(i//k == i % k) for i in range(k*k)]*2)
    return A, diagonal, orbits


def integrated(br):
    A, diagonal, orbits = minimal_integrated_system(br)
    b0, b1 = sp.ones(A.rows, 1), -diagonal
    result = {
        "charges": list(br.charges), "pairing": list(br.pairing),
        "epsilon": br.epsilon, "orbit_representatives": [o[0] for o in orbits],
        "orbits": orbits, "A": A.tolist(), "b0": list(b0), "b1": list(b1),
        "rank": A.rank(), "variables": A.cols,
        "scope": "A1,A4,A5,A6,A7 and coefficient-dual equations; no A8,A9,positivity.",
    }
    for y in A.T.nullspace():
        a, b = (y.T*b0)[0], (y.T*b1)[0]
        if not (a or b):
            continue
        if b:
            y, a, b = y/b, a/b, sp.Integer(1)
        assert y.T*A == sp.zeros(1, A.cols)
        t = sp.Symbol("t")
        f, h = br.n*t*t+br.n*br.k*t-1, a+b*t
        s, u, gcd = sp.gcdex(h, f, t)
        assert gcd == 1 and sp.expand(s*h+u*f) == 1
        result.update(status="excluded_integrated_equalities", y=rational_vector(y),
                      identity=str(h), bezout_h=str(s), bezout_dimension=str(u))
        return result
    witnesses = []
    for rhs in (b0, b1):
        v, free = A.gauss_jordan_solve(rhs)
        v = v.subs({p: 0 for p in free})
        assert A*v == rhs
        witnesses.append(rational_vector(v))
    result.update(status="survives_integrated_equalities", v0=witnesses[0],
                  v1=witnesses[1], witness="v=v0+t*v1, valid for every t")
    return result


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, default=lambda x: int(x)) + "\n")


def inventory():
    OUT.mkdir(parents=True, exist_ok=True)
    patterns = []
    pattern_lookup = {}
    for eps in (1, -1):
        for br in branches(6, 4, epsilon=eps):
            if any(br.roots):
                continue
            row = integrated(br)
            row["id"] = f"e{eps}_q{''.join(map(str,br.charges))}"
            patterns.append(row)
            pattern_lookup[(eps, tuple(sorted(br.charges)))] = row
    dump(OUT / "integrated_patterns.json", patterns)
    manifest = []
    for beta in (1, 5):
        for refinement in (0, 1):
            for eps in (1, -1):
                for br in branches(6, 4, bicharacter=beta,
                                   refinement=refinement, epsilon=eps):
                    p = pattern_lookup[(eps, tuple(sorted(br.charges)))]
                    manifest.append({
                        "id": br.label(), "data": asdict(br),
                        "dimension_roots": ["12+5*sqrt(6)", "12-5*sqrt(6)"],
                        "integrated_pattern": p["id"], "integrated_status": p["status"],
                        "linear_status": "not_checked", "quadratic_status": "not_checked",
                        "cubic_status": "not_checked", "full_spherical_pentagons": "not_checked",
                        "scope": "paired Izumi presentation, not a spherical completeness claim",
                    })
    assert len(manifest) == 1404
    dump(OUT / "paired_branches.json", manifest)
    # One reference refinement is enough for the algebraic rotation inventory.
    # The second refinement simply relabels q by q+3 (and the cube-root labels).
    with (OUT / "rotation_branches.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "beta", "q0", "c0", "q1", "c1", "q2", "c2",
                         "q3", "c3", "status", "FS_signs_not_filtered", "dimension_signs"])
        count = 0
        for beta in (1, 5):
            for i, blocks in enumerate(combinations_with_replacement(range(18), 4)):
                flat = [v for j in blocks for v in divmod(j, 3)]
                writer.writerow([f"b{beta}_{i:04d}", beta, *flat,
                                 "rotation_decomposition_only", "+1|-1", "+1|-1"])
                count += 1
    assert count == 11970
    # These controls pass the exact same integrated routine.
    controls = [integrated(trivial_branch(n, k)) for n, k in [(3, 2), (3, 1), (5, 1)]]
    assert all(c["status"] == "survives_integrated_equalities" for c in controls)
    dump(OUT / "integrated_controls.json", controls)
    totals = dict(Counter(row["integrated_status"] for row in manifest))
    dump(OUT / "inventory_counts.json", {
        "paired_phase_branches_with_reference_duplicates": len(manifest),
        "integrated_patterns": len(patterns), "paired_branch_status": totals,
        "unpaired_rotation_multisets": count,
        "spherical_exclusion": False, "candidate_associator": False,
    })
    N, m, t = sp.symbols("N m t")
    dimension = N*t*t+2*m*N*t-1
    assert sp.expand(N*(t+m)**2-dimension-(N*m*m+1)) == 0
    words = [q for q in itertools.product((-1,1), repeat=4) if q[0]+q[1] == q[2]+q[3]]
    reached, stack = {(1,1,1,1)}, [(1,1,1,1)]
    while stack:
        r,s,t0,u = stack.pop()
        for q in ((s,-t0,-r,u),(t0,-s,r,-u)):
            if q not in reached:
                reached.add(q)
                stack.append(q)
    assert reached == set(words) and len(words) == 6
    dump(OUT / "uniform_support_certificate.json", {
        "hypotheses": "k=2m; m copies each of chi,chi^-1; chi^4 != 1; minimal bilinear integrated presentation",
        "allowed_charge_words": words, "orbit_transitive": True,
        "aggregate_equations": ["S=m^2", "2*S=m^2-m*t"],
        "conclusion": "t=-m",
        "unit_certificate": "1=(N*(t+m)^2-(N*t^2+2*m*N*t-1))/(N*m^2+1)",
        "category_exclusion_without_presentation_bridge": False,
    })
    print(json.dumps(totals), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", action="store_true")
    args = parser.parse_args()
    inventory()
