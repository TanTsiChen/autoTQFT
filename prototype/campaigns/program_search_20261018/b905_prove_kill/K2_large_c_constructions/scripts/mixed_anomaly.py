"""Exact polar obstructions missed by counting torus fixed points alone.

For a standard involution sigma and a commuting toral t_v, the cyclic
type is d_minus/4 + q((v+sigma(v))/2). For an arbitrary order-two lift,
linear terms can change, but this quadratic form's polar form cannot.
Only the polar rank is used for the lift-independent upper bounds.
"""
from itertools import combinations
import json
from pathlib import Path

import numpy as np

from barnes_wall import lattice, sign_action, fixed_equations
from exact import basis, gram_functions, nullspace, quadratic_space, span

ROOT = Path(__file__).resolve().parents[1]


def bits(v, n):
    return np.array([(v >> i) & 1 for i in range(n)], dtype=np.int64)


def main():
    rows = []
    for m in (3, 5, 7):
        _, gram, exponents = lattice(m)
        n = len(gram)
        q, b = gram_functions(gram.tolist())
        # Choose lower-coordinate signs; their canonical KRR lifts have u=1
        # for odd m>=5. The first such sign suffices for the polar obstruction.
        signs = [sign_action(m, [1 << i], exponents) for i in range(m)]
        h = np.tril(gram, -1) + np.diag(np.diag(gram)//2)
        identity = np.eye(n, dtype=np.int64)
        lift_defect = np.tril((h - signs[0] @ h @ signs[0].T) % 2, -1)
        if m >= 5:
            assert not np.any(lift_defect)
        profiles = []
        for k in range(1, m + 1):
            fixed = nullspace(fixed_equations(signs[:k]), n)
            transformed = []
            for v in fixed:
                value = bits(v, n) @ (identity + signs[0])
                assert not np.any(value % 2)
                transformed.append(value // 2)
            pairings = np.array(transformed) @ gram @ np.array(transformed).T % 2
            polar_rows = [sum(int(a) << j for j, a in enumerate(row)) for row in pairings]
            polar_rank = len(basis(polar_rows))
            assert polar_rank % 2 == 0
            # B on F imposes toral singularity; this additional B_sigma
            # imposes isotropy regardless of affine/linear lift corrections.
            toral = quadratic_space(fixed, q, b)
            max_kernel = min(toral["singular_dimension"], len(fixed) - polar_rank//2)
            # Every binary linear combination of necessary polar forms is
            # again zero on the kernel; use the largest rank in their pencil.
            base_vectors=np.array([bits(v,n) for v in fixed])
            forms=[base_vectors @ gram @ base_vectors.T % 2]
            for sign in signs[:k]:
                projected=base_vectors @ (identity+sign)
                assert not np.any(projected%2)
                projected//=2
                forms.append(projected @ gram @ projected.T % 2)
            width=len(fixed)
            packed=basis(sum(int(form[i,j])<<(width*i+j) for i in range(width) for j in range(width)) for form in forms)
            pencil_max=0
            mask=(1<<width)-1
            for value in span(packed):
                pencil_max=max(pencil_max,len(basis((value>>(width*i))&mask for i in range(width))))
            max_kernel=min(max_kernel,width-pencil_max//2)
            b0_rows=[sum(int(a)<<j for j,a in enumerate(row)) for row in forms[0]]
            toral_radical=nullspace(b0_rows,width)
            radical_vectors=np.array([bits(v,width) for v in toral_radical],dtype=np.int64).reshape(-1,width)
            radical_rank=max(len(basis(sum(int(a)<<j for j,a in enumerate(row))
                                      for row in radical_vectors @ form @ radical_vectors.T % 2)) for form in forms)
            # Project K to F/rad(B0); its image has dimension <= rank(B0)/2.
            # Its intersection with rad(B0) is isotropic for every B_sigma.
            radical_bound=width-len(basis(b0_rows))//2-radical_rank//2
            max_kernel=min(max_kernel,radical_bound)
            profiles.append(dict(independent_linear_signs=k, fixed_dimension=len(fixed),
                                 toral_singular_max=toral["singular_dimension"],
                                 additional_polar_rank=polar_rank,
                                 polar_pencil_dimension=len(packed),polar_pencil_max_rank=pencil_max,
                                 toral_radical_additional_polar_rank=radical_rank,
                                 radical_refined_kernel_bound=radical_bound,
                                 kernel_rank_upper=max_kernel,
                                 total_rank_upper_without_negation=max_kernel+k,
                                 total_rank_upper_with_negation=max_kernel+k+1))
        rows.append(dict(m=m, c=n, canonical_first_sign_has_trivial_lift_cocycle=not np.any(lift_defect),
                         profiles=profiles))
        # The other Omega^+(2m,2) orbit of maximal singular spaces: replace
        # the highest-coordinate Z by X. (The two orbits need not fuse in O(L).)
        x = np.zeros((n, n), dtype=np.int64)
        bit = 1 << (m - 1)
        for i in range(n):
            if not i & bit:
                x[i, i] = -1
                x[i, i | bit] = 2 ** ((m - i.bit_count()) % 2)
            else:
                x[i, i] = 1
        assert np.array_equal(x @ x, identity)
        assert np.array_equal(x @ gram @ x.T, gram)
        alternate = signs[:-1] + [x]
        fixed = nullspace(fixed_equations(alternate), n)
        transformed = []
        for v in fixed:
            value = bits(v, n) @ (identity + signs[0])
            assert not np.any(value % 2)
            transformed.append(value // 2)
        pairings = np.array(transformed) @ gram @ np.array(transformed).T % 2
        polar_rank = len(basis(sum(int(a) << j for j, a in enumerate(row)) for row in pairings))
        base_vectors=np.array([bits(v,n) for v in fixed])
        b0=base_vectors @ gram @ base_vectors.T % 2
        b0_rows=[sum(int(a)<<j for j,a in enumerate(row)) for row in b0]
        radical=nullspace(b0_rows,len(fixed))
        radical_vectors=np.array([bits(v,len(fixed)) for v in radical],dtype=np.int64).reshape(-1,len(fixed))
        radical_rank=len(basis(sum(int(a)<<j for j,a in enumerate(row))
                              for row in radical_vectors @ pairings @ radical_vectors.T % 2))
        kernel_upper=min(len(fixed)-polar_rank//2,len(fixed)-len(basis(b0_rows))//2-radical_rank//2)
        rows[-1]["other_maximal_singular_orbit"] = dict(fixed_dimension=len(fixed),
            additional_polar_rank=polar_rank,
            toral_polar_rank=len(basis(b0_rows)),toral_radical_additional_polar_rank=radical_rank,
            kernel_rank_upper=kernel_upper,total_rank_upper_with_negation=kernel_upper+m+1)
        print(json.dumps(rows[-1]), flush=True)
    (ROOT / "results" / "mixed_anomaly.json").write_text(json.dumps(dict(
        scope=__doc__, cases=rows,
        limitation="Bounds for displayed sign projections. Extension to conjugate extraspecial projections uses the orthogonal group conjugacy argument in the report."), indent=2) + "\n")


if __name__ == "__main__":
    main()
