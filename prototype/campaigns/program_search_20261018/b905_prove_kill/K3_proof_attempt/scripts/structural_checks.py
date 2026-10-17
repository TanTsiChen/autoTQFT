"""Exact code-seed checks and provenance. No VOA existence search."""
from collections import Counter
from fractions import Fraction
import hashlib
from itertools import product
import json
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    words = []
    for a0 in range(2):
        for a in range(16):
            word = sum((a0 ^ ((a & x).bit_count() % 2)) << x for x in range(16))
            words.append(word)
    assert len(set(words)) == 32
    counts = Counter(w.bit_count() for w in words)
    assert dict(counts) == {0:1,8:30,16:1}
    assert all((a & b).bit_count()%4 == 0 for a,b in product(words,repeat=2))
    assert all((a & b & c).bit_count()%2 == 0 for a,b,c in product(words,repeat=3))
    dual = []
    for j in range(17):
        total = 0
        for w, count in counts.items():
            kraw = sum((-1)**i * comb(w,i)*comb(16-w,j-i)
                       for i in range(max(0,j-(16-w)),min(j,w)+1))
            total += count*kraw
        dual.append(Fraction(total,32))
    assert all(z>=0 and z.denominator==1 for z in dual)
    assert sum(dual)==2048
    out = dict(RM_1_4=dict(length=16,dimension=5,weight_enumerator=dict(counts),
                          pair_divisibility=4,triple_divisibility=2,
                          dual_weight_enumerator={str(j):int(z) for j,z in enumerate(dual) if z}),
               padding=dict(seed_c=8,seed_rank=5,defect_identity="(n+5)-5*(c+8)/8 = n-5*c/8"),
               exact_restricted_integer_exclusion=dict(partition=[5,6],N=2048,
                    large_odd_orbit_sizes=[496*2079,527*2016],maximum_sum_p=32*2048-32,
                    required_vacuum_weight_one="(94*z-63)/4, never integral for integer z"))
    (ROOT/"results/structural_checks.json").write_text(json.dumps(out,indent=2)+"\n")
    inputs = {str(p.relative_to(ROOT)):digest(p) for p in sorted((ROOT/"inputs").rglob("*")) if p.is_file()}
    baseline = ROOT/"results/input_hashes.json"
    if baseline.exists():
        assert json.loads(baseline.read_text()) == inputs, "Supplied input changed"
    else:
        baseline.write_text(json.dumps(inputs,indent=2)+"\n")
    inspections = [
        dict(key="lam_shimakura",path="results/literature/lam_shimakura.tex.txt",sections=["Section 2, framed structure codes and holomorphicity","Section 3.1, the ten-dimensional split fusion space and module minima/multiplicities"],
             used_for="Known genuine seed, its character symmetry, and scope of code grading arguments"),
        dict(key="kurz_divisible",path="results/literature/kurz_divisible.tex.txt",sections=["Section 13, maximum dimension of binary divisible codes; explicit 5n/16 statement"],
             used_for="Survey verification of the supplied code bound; primary Liu journal proof not newly checked"),
        dict(key="yu_e8",path="results/literature/yu_e8.tex.txt",sections=["Section 8, E8 elementary subgroup classification and involution-type discussion"],
             used_for="Scope audit only; no equivariant-frame theorem or new E8-product exclusion inferred")]
    for item in inspections:
        item["sha256"] = digest(ROOT/item["path"])
    (ROOT/"results/literature/inspections.json").write_text(json.dumps(inspections,indent=2)+"\n")
    print(json.dumps(out,indent=2))


if __name__ == "__main__":
    main()
