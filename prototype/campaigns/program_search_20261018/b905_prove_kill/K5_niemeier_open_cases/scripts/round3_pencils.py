"""Exact restrictions of the D4 central-square pencils.

This supplements scalar Witt bounds: multiple equations on one local
projection must hold on the same subspace. No remaining bound is a group
construction or an exclusion unless it is at most fifteen.
"""
import sys
sys.dont_write_bytecode = True
from collections import Counter
from itertools import permutations, product
import json
import os
from pathlib import Path
import numpy as np
from binary import basis, combine, nullspace, quadratic_profile, span
from uniform_glue_bounds import (full_center_actions, fixed_center_representatives,
                                orbit_square_map, square_constraints, pairing,
                                subspaces, reduce_vector)

ROOT = Path(__file__).resolve().parents[1]
JOINT_CACHE = {}


def pencil_signature(rows, fs):
    r = len(rows)
    fs = [[f[combine(x, rows)] for x in range(1 << r)] for f in fs]
    qs = [fs[0], fs[1], [a ^ b for a, b in zip(*fs)]]
    polar_rows = [[sum((q[(1 << i) ^ (1 << j)] ^ q[1 << i] ^ q[1 << j]) << j
                       for j in range(r)) for i in range(r)] for q in qs]
    rad = nullspace(polar_rows[0]+polar_rows[1], r)
    image = basis(sum(f[x] << i for i, f in enumerate(fs)) for x in rad)
    return (r, tuple(len(basis(a)) for a in polar_rows), len(rad), image,
            tuple(a+1 for a, q in enumerate(qs) if not any(q)))


def exact_d4_signatures():
    models = json.loads((ROOT / "results/d4_triality.json").read_text())["models"]
    candidates = set()
    for m in models:
        f = m["square_forms_vector_spinor_cospinor"]
        for rows in subspaces(m["projective_rank"]):
            base = pencil_signature(rows, [f[1], f[0]])
            r, ranks, rad, im, zero = base
            for order in permutations((1, 2, 3)):
                image = basis(sum(((v & a).bit_count() % 2) << j
                                  for j, a in enumerate(order[:2])) for v in im)
                candidates.add((r, tuple(ranks[a-1] for a in order), rad, image,
                                tuple(j+1 for j, a in enumerate(order) if a in zero)))
    return dominate_signatures(candidates)


def dominate_signatures(candidates):
    keep = []
    for p in sorted(candidates):
        r, ranks, rad, im, zero = p[:5]
        if any(q != p and q[3:] == p[3:] and q[1] == ranks and q[0]-q[2] == r-rad and
               q[0] >= r and q[2] >= rad and
               all(qh >= h and q[0]-qh//2 >= r-h//2 for qh, h in zip(q[1], ranks))
               for q in candidates):
            continue
        keep.append(p)
    return keep


def classical_signatures(models):
    candidates, enumeration = set(), []
    for m in models:
        n = m["projective_rank"]
        fs = m["central_square_forms"][:2]
        polar_rows = [sum((f[(1 << i) ^ (1 << j)] ^ f[1 << i] ^ f[1 << j]) << j
                          for j in range(n)) for f in fs for i in range(n)]
        rad = nullspace(polar_rows, n)
        rzero = [combine(x, rad) for x in nullspace(
            [sum(f[v] << i for i, v in enumerate(rad)) for f in fs], len(rad))]
        full = basis(rzero)
        complement = []
        for i in range(n):
            if reduce_vector(1 << i, full):
                complement.append(1 << i)
                full = basis(list(full)+[1 << i])
        core_forms = [[f[combine(x, complement)] for x in range(1 << len(complement))] for f in fs]
        raw = set()
        if m["kind"] == "plus" and m["half_polar_rank"] == 0:
            # One nonzero nondegenerate form of dimension n. For polar
            # rank 2s the radical has dimension at most n/2-s. For a
            # zero restriction the exact Witt index is used instead.
            w = m["quadratic_profiles"][0]["witt_index"]
            raw.add((w, (0, 0, 0), w, (), (1, 2, 3), (1, 2, 3), ((False, 0),)*3))
            for s in range(n//2+1):
                t = n//2-s
                if s:
                    for arf in (0, 1):
                        raw.add((2*s+t, (2*s, 0, 2*s), t, (), (2,), (2,),
                                 ((False, arf), (False, 0), (False, arf))))
                if t:
                    raw.add((2*s+t, (2*s, 0, 2*s), t, (1,), (2,), (2,) if s else (1, 2, 3),
                             ((True, 0), (False, 0), (True, 0))))
            enumerated = "all quadratic restriction profiles; Witt/radical bound"
        else:
            count = 0
            for rows in subspaces(len(complement)):
                r, ranks, rd, im, zero = pencil_signature(rows, core_forms)
                quadratic = [quadratic_profile(rows, lambda x, a=a:
                    sum(core_forms[j][x] for j in range(2) if (a >> j) & 1) % 2) for a in (1, 2, 3)]
                good = tuple(a for a in (1, 2, 3) if r-quadratic[a-1]["witt_index"] <= 1)
                types = tuple((q["defective"], q["arf"]) for q in quadratic)
                raw.add((r+len(rzero), ranks, rd+len(rzero), im, zero, good, types))
                count += 1
            enumerated = count
        for p in raw:
            r, ranks, rd, im, zero, good, types = p
            for order in ((1, 2, 3), (3, 2, 1)):
                image = basis(sum(((v & a).bit_count() % 2) << j
                                  for j, a in enumerate(order[:2])) for v in im)
                candidates.add((r, tuple(ranks[a-1] for a in order), rd, image,
                                tuple(j+1 for j, a in enumerate(order) if a in zero),
                                tuple(j+1 for j, a in enumerate(order) if a in good),
                                tuple(types[a-1] for a in order)))
        enumeration.append({"kind": m["kind"], "half_polar_rank": m["half_polar_rank"],
                            "cover_rank": n, "zero_radical_dimension": len(rzero),
                            "core_dimension": len(complement), "subspaces": enumerated})
    return dominate_signatures(candidates), enumeration


def joint_polar_bound(relations, ch):
    """Submodularity and the three-form symmetric-matrix rank inequality.

    For alternating A,B: 2 dim(im A+im B) <= rk A+rk B+rk(A+B).
    The support dimension of a pencil is a monotone submodular function
    of its subspaces. All values here are upper bounds, except the
    explicitly prescribed local lines/planes, which have exact ranks.
    """
    o = len(ch)
    free = [i for i in range(2*o) if i not in {w.bit_length()-1 for w in relations}]
    dim = len(free)
    if dim > 4:
        return sum(p[0]-p[2] for p in ch)
    quotient = lambda w: sum(((reduce_vector(w, relations) >> j) & 1) << i for i, j in enumerate(free))
    known = {1: 0}  # bitset of a subspace -> its exact support dimension
    for i, p in enumerate(ch):
        vectors = [quotient(a << (2*i)) for a in (1, 2, 3)]
        for a, v in enumerate(vectors):
            key = (1 << v) | 1
            if key in known and known[key] != p[1][a]:
                return -1
            known[key] = p[1][a]
        key = sum(1 << v for v in set([0]+vectors))
        if key in known and known[key] != p[0]-p[2]:
            return -1
        known[key] = p[0]-p[2]
    spaces = [(sum(1 << v for v in span(s)), s) for s in subspaces(dim)]
    index = {mask: i for i, (mask, _) in enumerate(spaces)}
    count = len(spaces)
    upper = [sum(p[0]-p[2] for p in ch)]*count
    lower = [max((v for m, v in known.items() if m & mask == m), default=0) for mask, _ in spaces]
    for mask, value in known.items():
        upper[index[mask]] = value
    # Rank upper bounds on missing scalar forms by addition.
    line = [0]+[upper[index[(1 << v)|1]] for v in range(1, 1 << dim)]
    for _ in range(dim+1):
        for v in range(1, 1 << dim):
            line[v] = min(line[v], min(line[w]+line[v ^ w] for w in range(1 << dim)))
    for mask, rows in spaces:
        ix = index[mask]
        upper[ix] = min(upper[ix], sum(line[v] for v in rows))
        if len(rows) == 2:
            a, b = rows
            upper[ix] = min(upper[ix], (line[a]+line[b]+line[a ^ b])//2)
    operations = []
    for i, (mi, si) in enumerate(spaces):
        for j, (mj, sj) in enumerate(spaces[:i+1]):
            union = sum(1 << v for v in span(basis(si+sj)))
            operations.append((index[union], i, j, index[mi & mj]))
    changed = True
    while changed:
        changed = False
        for target, i, j, intersection in operations:
            v = upper[i]+upper[j]-lower[intersection]
            if v < upper[target]:
                upper[target] = v
                changed = True
        if any(a < b for a, b in zip(upper, lower)):
            return -1
    return upper[index[(1 << (1 << dim))-1]]


def subdirect_bound(checks, o, signatures, kernel_bounds=(), central_rank=None, forbidden_checks=(), target_adjoint=None, saturation=None):
    """Use surjectivity to each actual local projection, not its cover.

    All local polar forms on U have their recorded local ranks. A basis
    of their span has joint radical of codimension at most the sum of
    those ranks. The joint radical maps into the product of the local
    radicals, with all remaining linear square equations imposed.
    """
    words = span(checks)
    choices = []
    for i in range(o):
        forced = {a for a in (1, 2, 3) if a << (2*i) in words}
        choices.append([p for p in signatures if forced <= set(p[4])])
    best, witness, examined = -1, None, 0
    for ch in product(*choices):
        examined += 1
        qrel = basis(list(checks)+[a << (2*i) for i, p in enumerate(ch) for a in p[4]])
        # Surjective local projections cannot acquire a new zero form.
        if any(reduce_vector(a << (2*i), qrel) == 0 and a not in p[4]
               for i, p in enumerate(ch) for a in (1, 2, 3)):
            continue
        # Every pulled-back local polar form has its actual local rank.
        # A zero sum cannot have one rank larger than all other ranks
        # combined. In particular equal local forms have equal ranks.
        impossible = False
        for w in words:
            ranks = [p[1][a-1] if (a := ((w >> (2*i)) & 3)) else 0 for i, p in enumerate(ch)]
            if 2*max(ranks, default=0) > sum(ranks):
                impossible = True
                break
        if impossible:
            continue
        r = sum(p[0] for p in ch)
        scalar = r-max(sum(p[1][a-1]//2 if (a := ((w >> (2*i)) & 3)) else 0
                           for i, p in enumerate(ch)) for w in words)
        if all(len(p) > 6 for p in ch):
            for w in words:
                selected = [(p, (w >> (2*i)) & 3) for i, p in enumerate(ch) if (w >> (2*i)) & 3]
                loss = sum(p[1][a-1]//2 for p, a in selected)
                penalty = 1 if any(p[6][a-1][0] for p, a in selected) else sum(p[6][a-1][1] for p, a in selected) % 2
                scalar = min(scalar, r-loss-penalty)
        for mask, kernel_rank in kernel_bounds:
            scalar = min(scalar, kernel_rank+sum(p[0] for i, p in enumerate(ch) if not (mask >> i) & 1))
        if saturation is not None:
            inner_bound, center_dimension = saturation
            scalar = min(scalar, inner_bound-center_dimension+2*o-len(qrel))
        if central_rank is not None:
            repl = basis(list(qrel)+[2 << (2*i) for i, p in enumerate(ch) if 2 in p[5]])
            if all(reduce_vector(2 << (2*i), repl) == 0 for i in range(o)):
                scalar = min(scalar, 15-central_rank)
            linear = basis(list(qrel)+[a << (2*i) for i, p in enumerate(ch)
                                       for a in (1, 2, 3) if p[1][a-1] == 0])
            if any(reduce_vector(w, linear) == 0 or
                   any(reduce_vector(w ^ (a << (2*i)), qrel) == 0
                       for i, p in enumerate(ch) for a in p[5]) for w in forbidden_checks):
                scalar = min(scalar, 15-central_rank)
        if scalar <= best:
            continue
        prel = basis(list(checks)+[a << (2*i) for i, p in enumerate(ch)
                                  for a in (1, 2, 3) if p[1][a-1] == 0])
        if any(reduce_vector(a << (2*i), prel) == 0 and p[1][a-1] != 0
               for i, p in enumerate(ch) for a in (1, 2, 3)):
            continue
        rad_images = [v << (2*i) for i, p in enumerate(ch) for v in p[3]]
        loss = len(basis(sum(((w & v).bit_count() % 2) << j for j, v in enumerate(rad_images))
                         for w in checks))
        radical = sum(p[2] for p in ch)-loss
        original_polar_relations = prel
        cost = 0
        for weight, v in sorted((p[1][a-1], a << (2*i)) for i, p in enumerate(ch) for a in (1, 2, 3)):
            if reduce_vector(v, prel):
                cost += weight
                prel = basis(list(prel)+[v])
        bound = min(scalar, radical+cost)
        if target_adjoint is not None and bound > max(best, target_adjoint):
            compact = tuple((p[0]-p[2], p[1], 0) for p in ch)
            key = (original_polar_relations, compact)
            if key not in JOINT_CACHE:
                JOINT_CACHE[key] = joint_polar_bound(original_polar_relations, compact)
            joint = JOINT_CACHE[key]
            if joint < 0:
                continue
            bound = min(bound, radical+joint)
        if bound > best:
            best, witness = bound, ch
    assert best >= 0
    return best, witness, examined


def local_profiles():
    models = json.loads((ROOT / "results/d4_triality.json").read_text())["models"]
    profiles = {checks: {} for checks in (0, 1, 2, 3, 7)}
    counts = []
    for model in models:
        # d4_triality stores Qv, Qs, Qc, whereas central labels are Qs,Qv.
        forms = model["square_forms_vector_spinor_cospinor"]
        fs = [forms[1], forms[0], forms[2]]
        count = 0
        for rows in subspaces(model["projective_rank"]):
            values = span(rows)
            ps = [quadratic_profile(rows, lambda x, f=f: f[x]) for f in fs]
            for order in permutations(range(3)):
                zero = sum((not any(fs[j][x] for x in values)) << a for a, j in enumerate(order))
                record = (len(rows), tuple(ps[j]["polar_rank"] // 2 for j in order))
                for checks in profiles:
                    # 1,2,3 denote the character; 7 denotes all characters.
                    required = 0 if not checks else (7 if checks == 7 else 1 << (checks-1))
                    if zero & required == required:
                        profiles[checks].setdefault(record, {"kind": model["kind"],
                            "half_polar_rank": model["half_polar_rank"], "basis": list(rows),
                            "character_order": order})
            count += 1
        counts.append({"kind": model["kind"], "half_polar_rank": model["half_polar_rank"],
                       "subspaces": count})
    out = {}
    for check, candidates in profiles.items():
        keep = []
        for p, witness in sorted(candidates.items()):
            # Sufficient domination for sums of scalar polar bounds. All
            # Arf/defective penalties are discarded, giving upper bounds.
            vector = (p[0],) + tuple(p[0]-h for h in p[1])
            if any(q != p and all(a >= b for a, b in zip(
                (q[0],) + tuple(q[0]-h for h in q[1]), vector)) for q in candidates):
                continue
            keep.append({"rank": p[0], "half_polar_ranks": [0]+list(p[1]),
                         "witness": witness})
        out[check] = keep
    return out, counts


def constrained_bound(checks, o, profiles):
    words = span(checks)
    wordset = set(words)
    choices = []
    for i in range(o):
        local = [a for a in (1, 2, 3) if a << (2*i) in wordset]
        key = 0 if not local else (local[0] if len(local) == 1 else 7)
        choices.append(profiles[key])
    best, witness = -1, None
    for ch in product(*choices):
        r = sum(p["rank"] for p in ch)
        loss = max(sum(p["half_polar_ranks"][(w >> (2*i)) & 3]
                       for i, p in enumerate(ch)) for w in words)
        bound = r-loss
        if bound > best:
            best, witness = bound, ch
    return best, [{"rank": p["rank"], "half_polar_ranks": p["half_polar_ranks"]}
                  for p in witness]


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    profiles, counts = local_profiles()
    signatures = exact_d4_signatures()
    raw = json.loads((ROOT / "results/D4_6_outer_bound.json").read_text())
    old = json.loads((ROOT / "results/D4_6_uniform_bound.json").read_text())
    neighbors = json.loads((ROOT / "results/D4_6_central_neighbors.json").read_text())
    forbidden = set(neighbors["forbidden_nonzero_central_cocodes"])
    cb = basis(raw["glue_basis"])
    actions, perms = full_center_actions(raw, 6)
    records, cache = [], {}
    for row, previous in zip(raw["subgroups"], old["subgroups"]):
        if row["rank"] == 0:
            records.append({**previous, "orbit_sizes": [1]*6})
            continue
        gens = row["generator_indices"]
        center = fixed_center_representatives(gens, actions, cb, 6)
        orbits, phi = orbit_square_map(gens, actions, perms, 6)
        checks = square_constraints(gens, actions, cb, phi, 6)
        o = len(orbits)
        alternatives = []
        for sub in subspaces(len(center)):
            kb = [combine(x, center) for x in sub]
            if any(reduce_vector(k, cb) in forbidden for k in span(kb)):
                alternatives.append({"central_rank": len(kb), "central_representatives": kb,
                                     "total_rank_bound": 15, "source": "D8^3 central neighbor"})
                continue
            new = basis(list(checks)+[sum(pairing(k, v, 6) << i for i, v in enumerate(phi)) for k in kb])
            key = (tuple(w.bit_count() for w in orbits), new, row["rank"]+len(kb))
            if key not in cache:
                kernels = []
                for mask in range(1, 1 << o):
                    sizes = [w.bit_count() for i, w in enumerate(orbits) if (mask >> i) & 1]
                    if sum(sizes) <= 3:
                        # No hexacode word is supported on <=3 factors.
                        # Local square-zero adjoint ranks are <=3, with
                        # anomaly the nonzero indicator. Among <=3 odd
                        # blocks, an even-support additive code has rank
                        # at most 3*floor(t/2).
                        odd = sum(s % 2 for s in sizes)
                        kernels.append((mask, 3*(len(sizes)-odd)+3*(odd//2)))
                cache[key] = subdirect_bound(new, o, signatures, kernels,
                                             target_adjoint=15-row["rank"]-len(kb), saturation=(15, 6))
            p, witness, examined = cache[key]
            alternatives.append({"central_rank": len(kb), "central_representatives": kb,
                                 "square_constraint_basis": list(new), "adjoint_rank_bound": p,
                                 "maximizing_profiles": witness,
                                 "local_profile_tuples_examined": examined,
                                 "total_rank_bound": row["rank"]+min(15, len(kb)+p)})
        upper = min(previous["total_rank_upper_bound"], max(a["total_rank_bound"] for a in alternatives))
        records.append({"rank": row["rank"], "generator_indices": gens,
                        "orbit_sizes": row["orbit_sizes"], "alternatives": alternatives,
                        "total_rank_upper_bound": upper, "rank16_excluded_for_this_image": upper <= 15})
    out = {"lattice": "D4^6", "verdict": "EXCLUDED" if all(r["rank16_excluded_for_this_image"] for r in records) else "OPEN", "local_subspace_enumerations": counts,
           "local_profiles": profiles, "subdirect_local_signatures": signatures,
           "component_images": len(records),
           "excluded_component_images": sum(r["rank16_excluded_for_this_image"] for r in records),
           "full_group_upper_bound": max(r["total_rank_upper_bound"] for r in records),
           "profiles": [dict(rank=k[0], orbit_sizes=k[1], upper_bound=k[2], count=v)
                        for k, v in sorted(Counter((r["rank"], tuple(r["orbit_sizes"]),
                                                   r["total_rank_upper_bound"]) for r in records).items())],
           "subgroups": records}
    (ROOT / "results/D4_6_round3_pencils.json").write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("subgroups", "local_profiles")}, indent=2))


if __name__ == "__main__":
    main()
