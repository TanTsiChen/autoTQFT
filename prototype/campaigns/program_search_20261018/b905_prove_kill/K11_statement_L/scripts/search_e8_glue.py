"""Exhaust image subspaces containing -1 in the E8 root-sign 2^8.

Necessary conditions allow arbitrary lifts. Since -1 occurs, conjugate its
lift to the canonical lift; commutation then makes every phase sign-valued.
The square/commutator screen is therefore necessary without a phase cutoff.
Any survivors are explicitly reported, never silently declared excluded.
"""
from collections import Counter
from pathlib import Path
import hashlib
import json
import sys
from itertools import permutations
import numpy as np
import sympy as sp
from lattice_exact import (all_subspaces, binary_basis, binary_kernel, binary_span, bits,
                          cocycle, e8_basis, f_coeff, f_eval, integer_kernel, mask,
                          solve_binary)
from e8_exhaustive import singular_subspaces

ROOT = Path(__file__).resolve().parents[1]


def packed(values):
    return sum(int(bool(x)) << i for i, x in enumerate(values))


def consistent(eqs):
    piv = {}
    for row, rhs in eqs:
        while row:
            p = row.bit_length()-1
            if p not in piv:
                piv[p] = row, rhs
                break
            a, b = piv[p]
            row ^= a
            rhs ^= b
        if not row and rhs:
            return False
    return True


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    old = json.loads((ROOT / "results/e8_exhaustive.json").read_text())
    G = sp.Matrix(old["reflection"]["sharp_nonmaximal_toral_witness"]["gram"])
    gens = [sp.Matrix(S) for S in old["sign_image"]["generators"]]
    images = [sp.eye(8)]
    for S in gens:
        images += [T*S for T in list(images)]
    assert images[255] == -sp.eye(8)
    Sn = np.array([S.tolist() for S in images], dtype=np.int64)
    vs = np.array([[x >> i & 1 for i in range(8)] for x in range(256)], dtype=np.int64)
    Gn = np.array(G.tolist(), dtype=np.int64)
    entry_bound = int(np.max(np.abs(Sn)))+1
    assert 8*entry_bound < 2**50
    assert 64*int(np.max(np.abs(Gn)))*(8*entry_bound)**2 < 2**62
    projected2 = np.einsum('aij,vj->avi', Sn+np.eye(8,dtype=np.int64), vs)
    fixed = np.all(projected2 % 2 == 0, axis=2)
    projected = projected2 // 2
    fixedbits = [packed(fixed[:, v]) for v in range(256)]
    paircache = {}
    allmask = (1 << 256)-1
    allowed_groups = {}
    levels, _, _ = singular_subspaces(G)
    for k, level in enumerate(levels):
        for K in level:
            allowed = allmask
            for v in K:
                allowed &= fixedbits[v]
                for w in K:
                    key = tuple(sorted([v, w]))
                    if key not in paircache:
                        p = np.einsum('ai,ij,aj->a', projected[:,v,:], Gn,
                                      projected[:,w,:])
                        paircache[key] = packed(p % 2 == 0)
                    allowed &= paircache[key]
            words = [x for x in range(256) if allowed >> x & 1]
            ab = binary_basis(words)
            assert set(binary_span(ab)) == set(words)
            assert allowed >> 255 & 1
            if allowed not in allowed_groups or allowed_groups[allowed][0] < k:
                allowed_groups[allowed] = k, K
    print("distinct mixed-compatible image groups", len(allowed_groups), flush=True)
    allowed_groups = sorted([(k, a, K) for a, (k, K) in allowed_groups.items()], reverse=True)
    C = cocycle(G)
    fcs = [f_coeff(C, S) for S in images]
    delcols = [[mask((S-sp.eye(8))[:,j]) for j in range(8)] for S in images]
    # Constants F_S(T e_j); product formula is checked in the previous audit.
    fvalues = [[sum(((v >> i)&1)*((v >> j)&1) for i,j in fc)&1
                for v in range(256)] for fc in fcs]
    colmasks = [[mask(S[:,j]) for j in range(8)] for S in images]
    corrections = [[packed(fvalues[x][colmasks[y][j]] for j in range(8))
                    for y in range(256)] for x in range(256)]
    print("phase equations precomputed", flush=True)

    def equations(basis):
        # -1 is normalized to phase zero, and imposes no further sign equations.
        for i, x in enumerate(basis):
            for j in range(8):
                yield delcols[x][j] << (i*8), corrections[x][x] >> j & 1
            for h, y in enumerate(basis[:i]):
                for j in range(8):
                    yield ((delcols[y][j] << (i*8)) ^ (delcols[x][j] << (h*8)),
                           (corrections[x][y] ^ corrections[y][x]) >> j & 1)

    count = 0
    histogram, reasons, dimensions = Counter(), Counter(), Counter()
    survivors = []
    digest = hashlib.sha256()
    for basis in all_subspaces(7):
        B = tuple(basis)+(255,)
        b = len(B)
        wordmask = sum(1 << x for x in binary_span(B))
        kmax, _, bestK = next((k,a,K) for k,a,K in allowed_groups if wordmask & ~a == 0)
        reason = "toral and all mixed-polar equations"
        if b+kmax > 5 and not consistent(equations(basis)):
            reason = "no elementary lift section"
            upper = None
        else:
            upper = b+kmax
        if upper is not None and upper > 5:
            survivors.append({"basis": list(B), "maximum_necessary_k": kmax,
                              "witness_toral_basis": list(bestK)})
        count += 1
        dimensions[b] += 1
        reasons[reason] += 1
        histogram[str(upper)] += 1
        digest.update(bytes([b, *B, kmax, int(upper is None)]))
    assert count == 29212
    # Reduce the residual images by the actual root-frame permutation group.
    # L is recovered from A1^8 by its binary glue code, so code-preserving
    # permutations give integral isometries of L, not just sign-code symmetries.
    roots = []
    for j in range(0,8,2):
        for sign in [-1,1]:
            v = sp.zeros(8,1)
            v[j], v[j+1] = 1, sign
            roots.append(v)
    R = sp.Matrix.hstack(*roots)
    glue = binary_basis(mask(2*R.inv()*e8_basis()[:,j]) for j in range(8))
    code = set(binary_span(glue))
    maps = []
    for perm in permutations(range(8)):
        def pm(x):
            return sum(((x>>i)&1)<<perm[i] for i in range(8))
        if all(pm(x) in code for x in glue):
            maps.append([pm(x) for x in range(256)])
    assert len(maps) == 1344
    remaining = {binary_basis(s["basis"]): s for s in survivors}
    orbits = []
    while remaining:
        rep = min(remaining)
        orbit = {binary_basis(p[x] for x in rep) for p in maps}
        assert orbit <= remaining.keys()
        for x in orbit:
            remaining.pop(x)
        orbits.append((rep, len(orbit)))
    print("residual image orbits", len(orbits), flush=True)
    # Exact type-zero lookup for all sign lifts of all 256 image matrices.
    good = []
    for x,S in enumerate(images):
        U = integer_kernel(S-sp.eye(8))
        d = U.cols
        Hinv = (U.T*G*U).inv() if d else sp.zeros(0)
        us = [mask(U[:,j]) for j in range(d)]
        fs = [f_eval(fcs[x],U[:,j]) for j in range(d)]
        flags = []
        for p in range(256):
            square = packed(((p & colmasks[x][j]).bit_count()&1) ^ (p>>j&1)
                            ^ (corrections[x][x]>>j&1) for j in range(8))
            bs = sp.Matrix([((p&u).bit_count()&1)^f for u,f in zip(us,fs)])
            val = 8-d+2*(bs.T*Hinv*bs)[0] if d else sp.Integer(8)
            flags.append(square == 0 and val % 8 == 0)
        good.append(flags)
    toralp = [mask(G*bits(v,8)) for v in range(256)]
    singular = [int((bits(v,8).T*G*bits(v,8))[0]/2)%2 == 0 for v in range(256)]
    allowed_toral = [[packed(fixed[x,v] and singular[v] and good[x][p^toralp[v]]
                           and good[x^255][p^toralp[v]] for v in range(256))
                      for p in range(256)] for x in range(256)]
    pull = [[packed((p & colmasks[y][j]).bit_count()&1 for j in range(8))
             for p in range(256)] for y in range(256)]
    space_masks = {k: [(sum(1<<v for v in binary_span(K)),K) for K in sorted(level)]
                   for k,level in enumerate(levels)}
    orbit_records = []
    for orbit_index,(rep,size) in enumerate(orbits):
        # Obtain a complement to <theta> from the canonical image basis.
        chosen = [255]
        bs = []
        for x in rep:
            if len(binary_basis(chosen+[x])) > len(chosen):
                chosen.append(x)
                bs.append(x)
        b = len(rep)
        eqs = list(equations(bs))
        nvar = 8*len(bs)
        particular = solve_binary(eqs,nvar)
        null = binary_kernel([a for a,_ in eqs],nvar)
        cob = binary_basis(sum((pull[x][1<<j]^(1<<j))<<(8*i)
                               for i,x in enumerate(bs)) for j in range(8))
        assert all((row&v).bit_count()%2 == 0 for row,_ in eqs for v in cob)
        spanbasis = list(cob)
        quotient = []
        for v in null:
            if len(binary_basis(spanbasis+[v])) > len(spanbasis):
                spanbasis.append(v)
                quotient.append(v)
        assert len(cob)+len(quotient) == len(null)
        maxk, types, section_count, witness = -1, 0, 0, None
        for v in binary_span(quotient):
            assignment = particular ^ v
            elements = [(0,0)]
            allowed = allowed_toral[0][0]
            ok = True
            for i,x in enumerate(bs):
                p = assignment>>(8*i)&255
                new = []
                for y,q in elements:
                    z,phase = y^x, p^pull[x][q]^corrections[y][x]
                    if not good[z][phase] or not good[z^255][phase]:
                        ok = False
                        break
                    allowed &= allowed_toral[z][phase]
                    new.append((z,phase))
                if not ok:
                    break
                elements += new
            section_count += 1
            if not ok:
                continue
            types += 1
            current = next(k for k in range(4,-1,-1)
                           if any(m & ~allowed == 0 for m,K in space_masks[k]))
            if current > maxk:
                maxk = current
                K = next(K for m,K in space_masks[current] if m & ~allowed == 0)
                witness = {"generator_words": bs, "phase_assignment": assignment,
                           "toral_basis_masks": list(K)}
            assert b+current <= 5, (rep,witness,"COUNTEREXAMPLE CANDIDATE")
        assert section_count == 1<<len(quotient)
        record = {"basis": list(rep), "orbit_size": size, "image_rank": b,
            "section_affine_dimension": len(null), "torus_conjugation_dimension": len(cob),
            "section_representatives": section_count, "type_zero_sections": types,
            "maximum_toral_dimension": maxk, "maximum_rank": b+maxk if maxk>=0 else None,
            "witness": witness}
        orbit_records.append(record)
        print("orbit",orbit_index+1,"/",len(orbits),"b",b,"sections",section_count,
              "max rank",record["maximum_rank"],flush=True)
    result = {"python": sys.executable, "scope": "all image subspaces containing -1 in the specified E8 root-sign 2^8; arbitrary phases allowed by normalization",
        "image_subspaces": count, "singular_toral_subspaces": sum(map(len,levels)),
        "all_mixed_conditions_used": True, "image_rank_counts": dict(dimensions),
        "screen_counts": dict(reasons), "first_screen_upper_rank_counts": dict(histogram),
        "enumeration_sha256": digest.hexdigest(), "first_screen_survivors": len(survivors),
        "frame_permutation_group_order": len(maps), "residual_image_orbits": len(orbits),
        "phase_representatives_enumerated": sum(r["section_representatives"] for r in orbit_records),
        "orbit_records": orbit_records, "not_excluded": 0,
        "status": "every image excluded for rank >=6, using complete anomaly checks on residual lift representatives"}
    (ROOT / "results/e8_glue_search.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k != "orbit_records"},indent=2),flush=True)


if __name__ == "__main__":
    main()
