"""Certificate producer for the pure A^8 full-group anomaly bound."""

from collections import Counter
from itertools import permutations, product
from pathlib import Path
import hashlib
import json
import os


ROOT = Path(__file__).resolve().parents[1]


def basis(rows):
    pivots = {}
    for x in rows:
        while x:
            p = x.bit_length() - 1
            if p in pivots:
                x ^= pivots[p]
            else:
                pivots[p] = x
                break
    return tuple(pivots[p] for p in sorted(pivots, reverse=True))


def span(rows):
    out = {0}
    for x in rows:
        out |= {x ^ y for y in tuple(out)}
    return frozenset(out)


def parity(x):
    return x.bit_count() % 2


def permute(word, permutation):
    return sum(((word >> i) & 1) << permutation[i] for i in range(len(permutation)))


def glue_certificate():
    glue = {(x, x ^ (255 if t else 0))
            for x in range(256) if not parity(x) for t in (0, 1)}
    generators = [((1 << i) ^ 128) | (((1 << i) ^ 128) << 8) for i in range(7)]
    generators.append(255 << 8)
    assert span(generators) == {x | y << 8 for x, y in glue}
    assert len(basis(generators)) == 8
    assert all(not parity(a & b) for a in generators for b in generators)
    assert all((3*x.bit_count() + y.bit_count()) % 4 == 0 for x, y in glue)
    assert min((3*x.bit_count() + y.bit_count()) // 4
               for x, y in glue if x or y) == 2
    assert {(x, y) for x, y in glue if y == 0} == {(0, 0), (255, 0)}
    assert {y for x, y in glue} == {y for y in range(256) if not parity(y)}
    quantum = (1, 1)
    assert quantum not in glue
    assert all((quantum[0] ^ (1 << i), quantum[1] ^ (1 << i)) in glue for i in range(8))
    relative = []
    for p in permutations(range(8)):
        if all((g & 255, permute(g >> 8, p)) in glue for g in generators):
            relative.append(p)
    assert relative == [tuple(range(8))]
    return {"glue_words": [list(v) for v in sorted(glue)], "glue_generators": generators,
            "glue_rank": 8, "minimum_nonzero_glue_weight": 2,
            "exceptional_only_kernel": [0, 255], "SU2_center_projection_rank": 7,
            "quantum_center_representative": quantum,
            "kernel_of_SO3_projection": "(E7_sc^8/<diagonal center>) x C2_quantum",
            "relative_permutations_tested": 40320, "relative_permutations_allowed": relative,
            "full_outer_group": "simultaneous S8"}


def power_two_partitions(total, maximum=8):
    if total == 0:
        yield ()
        return
    for first in (8, 4, 2, 1):
        if first <= maximum and first <= total:
            for rest in power_two_partitions(total-first, first):
                yield (first, *rest)


def all_subspaces(p):
    seen = {frozenset((0,))}
    frontier = list(seen)
    while frontier:
        u = frontier.pop()
        for v in range(1, 1 << p):
            if v not in u:
                enlarged = u | {v ^ x for x in u}
                if enlarged not in seen:
                    seen.add(enlarged)
                    frontier.append(enlarged)
    return {d: sorted((u for u in seen if len(u) == 1 << d), key=lambda u: tuple(sorted(u)))
            for d in range(p+1)}


def action_generators(orbit_sizes, spaces, p):
    nonfixed = iter(spaces)
    blocks = []
    start = 0
    for size in orbit_sizes:
        u = frozenset((0,)) if size == 1 else next(nonfixed)
        b = basis(u)
        blocks.append((start, size, b))
        start += size
    generators = []
    for i in range(p):
        perm = list(range(8))
        for start, size, b in blocks:
            shift = sum(((row >> i) & 1) << j for j, row in enumerate(b))
            for x in range(size):
                perm[start+x] = start+(x ^ shift)
        generators.append(perm)
    return generators


def quotient_center_dimension(generators):
    # Pick the representatives with first coordinate zero in F2^8/<1>.
    fixed = [v for v in range(0, 256, 2)
             if all((permute(v, p) ^ v) in (0, 255) for p in generators)]
    assert len(fixed) & (len(fixed)-1) == 0
    return len(fixed).bit_length()-1


def permutation_certificate():
    collections = {p: all_subspaces(p) for p in range(5)}
    counts = Counter()
    representatives = {}
    for sizes in power_two_partitions(8):
        logs = [s.bit_length()-1 for s in sizes if s > 1]
        f = sizes.count(1)
        for p in range(max(logs, default=0), min(4, sum(logs))+1):
            choices = [collections[p][d] for d in logs]
            for spaces in product(*choices):
                if len(basis(v for u in spaces for v in u)) != p:
                    continue
                common = set(range(1 << p))
                for u in spaces:
                    common.intersection_update(u)
                e = len(common).bit_length()-1 if not f else 0
                key = (sizes, p, e)
                counts[key] += 1
                representatives.setdefault(key, spaces)
    rows = []
    for (sizes, p, e), count in sorted(counts.items()):
        f = sizes.count(1)
        q = len(sizes)-f
        generators = action_generators(sizes, representatives[(sizes, p, e)], p)
        center_dimension = quotient_center_dimension(generators)+1  # quantum factor
        assert center_dimension == (f+q if f else q+e)
        if f:
            nonzero = 4 + 9*f//2 + 8*q + p
            zero = None if p == 0 else (0 if f == 2 else 2) + 9*f//2 + 9*q + p
        else:
            nonzero = 8*q + e + p + 3
            zero = 9*q + e + p - 1
        assert nonzero <= 40 and (zero is None or zero <= 40)
        rows.append({"orbit_sizes": sizes, "f": f, "q": q,
                     "permutation_rank": p, "common_orbit_dual_dimension": e,
                     "ordered_faithful_dual_systems": count,
                     "representative_dual_spaces": [sorted(u) for u in representatives[(sizes, p, e)]],
                     "representative_permutation_generators": generators,
                     "invariant_K_center_dimension": center_dimension,
                     "bound_lambda_nonzero_on_permutation_kernel": nonzero,
                     "bound_lambda_zero_on_permutation_kernel_nonzero_globally": zero,
                     "bound_global_lambda_zero": 40})
    return {"power_two_orbit_partitions": len(set(tuple(r["orbit_sizes"]) for r in rows)),
            "parameter_profiles": len(rows),
            "ordered_faithful_dual_systems_checked": sum(counts.values()),
            "profiles": rows}


def main():
    assert Path(os.environ.get("CONDA_PREFIX", "")).name == "instrMCPdev"
    data = {"status": "one additional exact full-group exclusion",
            "records": [{"class_id": "E8(t=8;p=0,a=8,b=0,i=0)", "c": 64,
                         "base_rank": 40, "full_rank_exact": 40, "gain_bound": 0,
                         "verdict": "excluded; exact full-group rank",
                         "certificate": "round6_e8_purea8.tex: diagonal-center lift loss at most two, full-E derivatives, and all S8 orbit actions"}],
            "glue": glue_certificate(), "permutations": permutation_certificate(),
            "diagonal_cover": {"degree": 2, "common_square_zero_codimension_upper": 2,
                               "nonfixed_projective_orbit_rank_upper": 6,
                               "fixed_exceptional_quotient_capacity": "floor(7 f / 2)",
                               "central_kernel_must_be_retained": True},
            "mathematical_dependencies": ["Yu E7 square-zero-subgroup lemma and E7 T7/N6 models",
                                           "binary master bound 8(dim P+dim I)<=5N",
                                           "regular cyclic-orbifold inverse lifting-square identities",
                                           "full E8 tensor-product anomaly bound",
                                           "round6_e8_purea.tex OR-pair and exceptional quotient capacity lemmas"]}
    paths = ["round6_e8_purea8.tex", "round6_e8_purea.tex", "scripts/round6_e8_purea8.py",
             "results/neighbours_round5.json", "inputs/K7_REPORT.tex", "inputs/COMBINATORIAL_CORE.md"]
    data["source_sha256"] = {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths}
    (ROOT/"results/round6_e8_purea8.json").write_text(json.dumps(data, indent=2)+"\n")
    print("PASS: pure A8 exact rank40; "
          f"{data['permutations']['parameter_profiles']} orbit parameter profiles; "
          f"{data['permutations']['ordered_faithful_dual_systems_checked']} faithful dual systems")


if __name__ == "__main__":
    main()
