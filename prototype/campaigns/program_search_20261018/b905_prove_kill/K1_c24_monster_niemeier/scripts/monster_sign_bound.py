"""Exhaustive rank-16 exclusion above the normal Conway sign group 2^11.

The two M24 orbits on nonzero signs reduce all sign planes to 4092 pairs.
For ranks >=2 an invariant 12-space makes the plane calculation sufficient.
This is a family exclusion, not a Monster-wide exclusion.
"""
import json, sys
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'pydeps'))
from mmgroup import mat24, Xsp2_Co1
from gf2 import fixed_space, basis

def main():
    pg=json.loads((ROOT/'results/mathieu_generators.json').read_text())['permutations_zero_based']
    unseen=set(range(1,2048)); orbits=[]
    while unseen:
        a=min(unseen); orbit={a}; queue=[a]
        while queue:
            v=queue.pop()
            for p in pg:
                w=int(mat24.op_gcode_perm(v,p))&2047
                if w not in orbit: orbit.add(w);queue.append(w)
        unseen-=orbit
        orbits.append((a,orbit))
    assert [len(o) for a,o in orbits]==[759,1288]
    mats=[[int(x) for x in Xsp2_Co1('y',a).as_compressed_Co1_bitmatrix()] for a in range(2048)]
    # H=<e_0,...,e_10,e_23>, with fixed line L=<e_23>.
    H=[1<<i for i in range(11)]+[1<<23]
    functionals=[]
    for a,mat in enumerate(mats):
        differences=[mat[i]^(1<<i) for i in range(11)]+[mat[23]^(1<<23)]
        assert all(x in (0,1<<23) for x in differences)
        ell=sum(int(bool(x))<<j for j,x in enumerate(differences))
        assert ell==(a & 2047)
        functionals.append(ell)
    assert len(basis(functionals))==11
    pair_results=[]
    for a,orbit in orbits:
        dimensions=Counter(); examples={}
        for b in range(1,2048):
            if b==a: continue
            fx=fixed_space([mats[a],mats[b]])
            assert len(fx)<=12
            # dim(F(A) intersect H)=12-rank(A)=10 for a plane.
            outside_rank=len(basis([v & ~sum(H) for v in fx]))
            assert outside_rank==len(fx)-10 and outside_rank<=2
            dimensions[len(fx)]+=1;examples[len(fx)]=b
        pair_results.append(dict(first_sign=a,orbit_size=len(orbit),
                                 fixed_dimension_counts=dict(dimensions),example_second_signs=examples))
    out=dict(scope='Every elementary Conway image contained in the normal sign group D=2^11',
             invariant_H_basis=H,fixed_line=1<<23,
             H_fixed_dimension_formula='12-rank(A)',
             all_nonzero_sign_orbits=[dict(representative=a,size=len(o)) for a,o in orbits],
             plane_checks=pair_results,
             higher_rank_argument='For rank r>=2, projection of F(A) to V/H has dimension <=2, hence dim F(A)<=14-r.',
             rank_bounds={str(r):(13 if r==0 else 14 if r==1 else 15) for r in range(12)},
             maximum_rank=15,attained_by='results/monster_rank15.json',
             global_consequence='Since D:M24 contains a Sylow 2-subgroup of Co1, m2(M)<=15+6=21 (using the source reduction to G_x0).')
    (ROOT/'results/monster_sign_bound.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))

if __name__=='__main__':main()
