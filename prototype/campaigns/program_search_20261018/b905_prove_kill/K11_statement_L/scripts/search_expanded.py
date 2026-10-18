"""Expanded exact screens and seeded 2-neighbours, with explicit coverage.

Exhausts the 65,536 coordinate subspaces in the 16 standard monomials
of RM(2,5), samples general subspaces, and samples invariant neighbours.
It does not exhaust all RM(2,5) subspaces or any full automorphism group.
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import hashlib
import json
import random
import sys
import numpy as np
import sympy as sp
from lattice_exact import (assert_even_unimodular, binary_basis, binary_kernel,
    binary_span, bits, bw32_basis, dplus_basis, e8_basis, integral, integer_kernel,
    mask, matrix_json)
from search_bw32 import f2_rows, witt_index
from search_e8_glue import consistent
from glue_neighbors import two_neighbor

ROOT = Path(__file__).resolve().parents[1]
SEED = 905110218


def fixed_space(gens, n):
    return tuple(binary_kernel([row for S in gens
                               for row in f2_rows((S-sp.eye(n)).tolist())], n))


def sign_section_ranks(G, gens):
    """Necessary and sufficient binary square/commutator equations.

    Used as a phase-independent exclusion only when -I occurs: its lift can
    be normalized, forcing the remaining phases to be signs.
    """
    n = G.rows
    assert n**3 < 2**62
    assert all(max([abs(int(x)) for x in S]+[0]) < 2**50 for S in gens)
    C = np.array([[int(G[i,j])%2 if i>j else int(G[i,i]/2)%2 if i==j else 0
                   for j in range(n)] for i in range(n)], dtype=np.int64)
    matrices = [np.array(S.tolist(),dtype=np.int64)%2 for S in gens]
    fs = [np.triu((C-S.T @ C @ S)%2,1) for S in matrices]
    dc = [f2_rows(((S-np.eye(n,dtype=np.int64))%2).T.tolist()) for S in matrices]
    equations = []
    for i,S in enumerate(matrices):
        sq = np.sum(S*(fs[i] @ S),axis=0)%2
        equations.extend((dc[i][j]<<(i*n),int(sq[j])) for j in range(n))
        for h,T in enumerate(matrices[:i]):
            rhs = (np.sum(T*(fs[i] @ T),axis=0)+np.sum(S*(fs[h] @ S),axis=0))%2
            equations.extend(((dc[h][j]<<(i*n))^(dc[i][j]<<(h*n)),int(rhs[j]))
                             for j in range(n))
    rank = len(binary_basis(row for row,_ in equations))
    aug = len(binary_basis(row|(rhs<<(n*len(gens))) for row,rhs in equations))
    return rank, aug


def screen(G, gens, qcache=None):
    n, b = G.rows, len(gens)
    limit = 5*n//8
    F = fixed_space(gens,n)
    V = sp.Matrix.hstack(*(bits(x,n) for x in F)) if F else sp.zeros(n,0)
    if qcache is not None and F in qcache:
        w = qcache[F]
    else:
        w = witt_index(V.T*G*V)
        if qcache is not None:
            qcache[F] = w
    upper = min(n//2-int(b>n//8), w)
    record = {"c":n,"b":b,"fixed_dimension":len(F),"fixed_basis":list(F),
              "singular_index":w,"upper_rank":b+upper,"polar_ranks":[]}
    non_scalar = [S for S in gens if S != -sp.eye(n)]
    if len(non_scalar)<b and all(sp.trace(S)==n-2 for S in non_scalar):
        roots = [integer_kernel(S+sp.eye(n)) for S in non_scalar]
        if all(U.cols==1 and (U.T*G*U)[0]==2 for U in roots):
            assert all((U.T*G*V)[0]==0 for i,U in enumerate(roots) for V in roots[:i])
            masks = [mask(U) for U in roots]
            record["orthogonal_root_masks"] = masks
            record["root_residue_rank"] = len(binary_basis(masks))
            record["upper_rank"] = n//2+1 if len(binary_basis(masks))==len(roots) else None
            record["reason"] = "proved full orthogonal-root reflection theorem"
            return record
    if b+upper <= limit:
        record["reason"] = "fixed singular space and maximal-toral theorem"
        return record
    if any(S == -sp.eye(n) for S in gens):
        rank,aug = sign_section_ranks(G,gens)
        record["phase_equation_ranks"] = [rank,aug]
        if rank != aug:
            record["upper_rank"] = None
            record["reason"] = "no elementary lift section"
            return record
    # Any tested polar form gives a valid necessary upper bound.
    for S in gens + [gens[i]*gens[j] for i in range(b) for j in range(i)]:
        W = (sp.eye(n)+S)*V/2
        assert integral(W)
        Q = W.T*G*W
        rank = len(binary_basis(f2_rows(Q.tolist())))
        assert rank%2 == 0 and all(Q[j,j]%2 == 0 for j in range(Q.rows))
        upper = min(upper,len(F)-rank//2)
        record["polar_ranks"].append(rank)
        if b+upper <= limit:
            break
    record["upper_rank"] = b+upper
    record["reason"] = "fixed singular space and tested mixed polar forms"
    return record


def root_frame(G, cap=7):
    """Deterministic orthogonal roots from a finite, explicitly stated pool."""
    n = G.rows
    pool = [sp.eye(n)[:,i] for i in range(n) if G[i,i] == 2]
    for i in range(n):
        for j in range(i):
            for sign in [-1,1]:
                if G[i,i]+G[j,j]+2*sign*G[i,j] == 2:
                    pool.append(sp.eye(n)[:,i]+sign*sp.eye(n)[:,j])
    selected = []
    for v in pool:
        if all((v.T*G*w)[0] == 0 for w in selected):
            selected.append(v)
            if len(selected) == cap:
                break
    return selected


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    rng = random.Random(SEED)
    B = bw32_basis()
    G = B.T*B/8
    Bi = B.inv()
    mons = [()]+[(i,) for i in range(5)]+list(combinations(range(5),2))
    signwords = [sum(int(all(x>>j&1 for j in m))<<x for x in range(32)) for m in mons]
    gens = [Bi*sp.diag(*[(-1 if w>>x&1 else 1) for x in range(32)])*B for w in signwords]
    for S in gens:
        assert integral(S) and S.T*G*S == G
    rows = [binary_basis(f2_rows((S-sp.eye(32)).tolist())) for S in gens]
    cache, bounds = {}, Counter()
    survivors = []
    digest = hashlib.sha256()
    for word in range(1<<16):
        b = word.bit_count()
        if b <= 4:
            upper = 16+b
        elif b == 5:
            upper = 20
        else:
            F = tuple(binary_kernel([r for i in range(16) if word>>i&1 for r in rows[i]],32))
            if F not in cache:
                V = sp.Matrix.hstack(*(bits(x,32) for x in F)) if F else sp.zeros(32,0)
                cache[F] = witt_index(V.T*G*V)
            upper = b+min(15,cache[F])
        if upper > 20:
            rec = screen(G,[gens[i] for i in range(16) if word>>i&1],cache)
            upper = rec["upper_rank"]
            if upper is not None and upper>20:
                survivors.append({"monomial_subset":word,**rec})
        bounds[str(upper)] += 1
        digest.update(word.to_bytes(2,'little')+bytes([255 if upper is None else upper]))
    print("BW coordinate subspaces",dict(bounds),"survivors",len(survivors),flush=True)
    coordinate = {"subspaces":65536,"monomials":[list(m) for m in mons],
                  "upper_rank_counts":dict(bounds),"not_excluded":len(survivors),
                  "survivors":survivors,"enumeration_sha256":digest.hexdigest()}
    def image(word):
        s = 0
        for j in range(16):
            if word>>j&1:
                s ^= signwords[j]
        return Bi*sp.diag(*[(-1 if s>>x&1 else 1) for x in range(32)])*B
    samples = []
    neighbours = []
    # Random arbitrary linear subspaces, half with negation forced in.
    for trial in range(384):
        b = 6+trial%11
        basis = [1] if trial%2 == 0 else []
        while len(basis)<b:
            basis = list(binary_basis(basis+[rng.randrange(1,1<<16)]))
        S = [image(x) for x in basis]
        rec = screen(G,S,cache)
        samples.append({"trial":trial,"image_basis":basis,**rec})
        if trial<48:
            F = rec["fixed_basis"]
            for attempt in range(10000):
                vmask = 0
                for x in F:
                    if rng.getrandbits(1):
                        vmask ^= x
                v = bits(vmask,32)
                if vmask and (v.T*G*v)[0]%4 == 0:
                    break
            else:
                raise AssertionError("no singular neighbour vector in fixed space")
            T,H,D,lift = two_neighbor(G,v)
            trans = [T.inv()*s*T for s in S]
            assert all(integral(s) for s in trans)
            nr = screen(H,trans)
            neighbours.append({"seed":"BW32","trial":trial,"image_basis":basis,
                "toral_mask":vmask,"basis":matrix_json(T),"gram":matrix_json(H),
                "generators":[matrix_json(s) for s in trans],**nr})
        if trial%64 == 0:
            print("BW random subspaces",trial+1,flush=True)
    # Two independent exact neighbours of every archived Niemeier Gram model,
    # plus E8^k and D_(8m)^+ seeds through rank 48.
    seeds = [(d["catalogue_file"],sp.Matrix(d["gram"])) for d in
             json.loads((ROOT/"results/niemeier.json").read_text())["records"]]
    E = e8_basis()
    for k in [1,2,3,4,5,6]:
        seeds.append((f"E8^{k}",sp.diag(*([E.T*E]*k))))
    for m in [2,3,4,5,6]:
        D = dplus_basis(8*m)
        seeds.append((f"D{8*m}+",D.T*D))
    for name,J in seeds:
        assert_even_unimodular(J)
        n = J.rows
        roots = root_frame(J,cap=min(7,n-1))
        group = [-sp.eye(n)]+[sp.eye(n)-v*v.T*J for v in roots]
        F = fixed_space(group,n)
        for trial in range(2):
            for attempt in range(10000):
                vmask = 0
                for x in F:
                    if rng.getrandbits(1):
                        vmask ^= x
                v = bits(vmask,n)
                if vmask and (v.T*J*v)[0]%4 == 0:
                    break
            else:
                raise AssertionError((name,"no invariant singular residue found"))
            T,H,D,lift = two_neighbor(J,v)
            trans = [T.inv()*s*T for s in group]
            assert all(integral(s) for s in trans)
            nr = screen(H,trans)
            neighbours.append({"seed":name,"trial":trial,"seed_gram":matrix_json(J),
                "toral_mask":vmask,"basis":matrix_json(T),"gram":matrix_json(H),
                "generators":[matrix_json(s) for s in trans],**nr})
        print("neighbours",name,"c",n,"image rank",len(group),flush=True)
    unresolved_samples = [i for i,x in enumerate(samples)
                          if x["upper_rank"] is not None and x["upper_rank"]>20]
    unresolved_neighbours = [i for i,x in enumerate(neighbours)
                            if x["upper_rank"] is not None and 8*x["upper_rank"]>5*x["c"]]
    result = {"python":sys.executable,"random_seed":SEED,
        "coordinate_subspace_exhaustion":coordinate,
        "random_BW_subspaces":len(samples),"random_BW_not_excluded":unresolved_samples,
        "random_BW_records":samples,"neighbour_count":len(neighbours),
        "distinct_seed_residue_pairs":len({(x["seed"],x["toral_mask"]) for x in neighbours}),
        "neighbour_seeds":dict(Counter(x["seed"] for x in neighbours)),
        "neighbours_not_excluded":unresolved_neighbours,"neighbour_records":neighbours,
        "scope":"specified complete coordinate family and seeded samples only; arbitrary phases allowed by necessary bounds",
        "status":"screens, not an unrestricted lattice or subgroup classification"}
    (ROOT/"results/expanded_search.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if not k.endswith("records")
                      and k!="coordinate_subspace_exhaustion"},indent=2),flush=True)


if __name__ == "__main__":
    main()
