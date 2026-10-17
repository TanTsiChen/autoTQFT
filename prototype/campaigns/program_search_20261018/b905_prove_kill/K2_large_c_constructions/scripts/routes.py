"""Exact bookkeeping for tensor, semispin, code, and finite-isometry routes."""
from fractions import Fraction
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def code_bound(length, d):
    if d == 1:
        return 5*length//16
    if d == 2:
        return length//2
    if d == 4:
        return max(0,length-1)
    return length


def main():
    semispin=[]
    for c in (32,40,48,64,128,248,256,512,1024):
        N=2*c
        rows=[]
        for radical_linear in (0,1):
            for s in range(N.bit_length()):
                d=2**(s+radical_linear)
                if N%d:
                    continue
                bound=2*s+code_bound(N//d,d)-(1-radical_linear)
                rows.append(dict(symplectic_half_rank=s,radical_linear=bool(radical_linear),
                                 block_dimension=d,upper_bound=bound))
        assert all(8*r["upper_bound"]<=5*c for r in rows)
        semispin.append(dict(c=c,center_containing_bound=5*c//8,
                             center_omitting_profiles=rows,
                             conditional_input="Triply-even binary code bound dim <= 5*length/16 for d=1 and center-containing case"))
    permutations=[]
    for d in range(1,11):
        copies=2**d
        r=9+d
        assert r<=5*copies
        permutations.append(dict(seed="V_E8",copies=copies,regular_translation_rank=d,
                                  rank=9+d,c=8*copies,slope=str(Fraction(r,8*copies)),
                                  every_diagonal_involution_type=0,
                                  every_nontrivial_permutation_coset_twisted_weight=str(Fraction(2**(d-1)*8,16))))
    # RM(1,3) is the doubly-even [8,4,4] code. Its fourth direct sum
    # is a residue of an extremal Type II Z4 code by Harada 1104.3925.
    rm13=[sum((((coef&1)^((coef>>1)&x).bit_count()%2))<<x for x in range(8)) for coef in range(16)]
    assert {x.bit_count() for x in rm13}=={0,4,8}
    residue=dict(length=32,dimension=16,non_triply_even_word=next(x for x in rm13 if x.bit_count()==4),
                 code="RM(1,3)^4", theorem="Every doubly-even self-dual binary length-32 code is an extremal Type II Z4 residue (Harada, Proposition 3.3).",
                 conclusion="Extremal Type II Z4 residues need not be triply even.")
    thompson=dict(c=248,threshold=155,toral_kernel_bound=124,
                  v2_order_Th=15,v2_order_plus_minus_Th=16,upper_bound=140,
                  scope="Projection contained in plus/minus Thompson; no assertion that the entire lattice isometry group is exhausted")
    (ROOT/"results"/"routes.json").write_text(json.dumps(dict(
        semispin=semispin,permutation_orbits=permutations,z4_residue_counterexample=residue,
        thompson=thompson,orbifold_rank_bookkeeping="Canonical H-dual plus G/H preserves rank(G); extra symmetries require a new anomaly calculation"),indent=2)+"\n")
    print(json.dumps(dict(status="PASS",semispin_c=[r["c"] for r in semispin],
                          permutation_orbits=len(permutations),z4_correction=True,thompson_projected_upper=140)))


if __name__ == "__main__":
    main()
