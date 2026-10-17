"""Exact rank-15 anomaly-free construction in SU(2)^24/Golay.

This verifies a maximal example, not a global A1^24 rank bound.
Coordinates are products i^a j^b in each quaternion group, with central
signs stored in the binary Golay cocode. The cyclic anomaly is computed
from local SU(2) eigenvalues and the lattice shift norm.
"""
import json,sys
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'pydeps'))
from mmgroup import mat24
from gf2 import basis,reduce,span,nullspace
ALL=(1<<24)-1

def multiply(x,y):
    a,b,z=x;c,d,w=y
    correction=(a&c)^(b&d)^(b&c)
    return (a^c,b^d,z^w^int(mat24.vect_to_cocode(correction)))

def anomaly(x):
    a,b,z=x;support=a|b
    assert mat24.vect_to_cocode(support)==0
    assert support.bit_count()%4==0
    central=int(mat24.cocode_syndrome(z,0))
    return ((support.bit_count()//4)+(central & (ALL^support)).bit_count())%2

def main():
    C=[int(mat24.gcode_to_vect(i)) for i in range(4096)]
    cb=basis([int(mat24.gcode_to_vect(1<<i)) for i in range(12)])
    assert len(cb)==12
    assert Counter(x.bit_count() for x in C)=={0:1,8:759,12:2576,16:759,24:1}
    octads=sorted(x for x in C if x.bit_count()==8)
    first=octads[0];second=next(x for x in octads if not x&first)
    trio=[first,second,ALL^first^second]
    assert all(x in octads for x in trio)
    # D=<trio> <= C. The central zero-anomaly/translation subgroup is D^perp/C.
    K=[];known=cb
    for v in nullspace(trio,24):
        if reduce(v,known):K.append(v);known=basis(list(known)+[v])
    assert len(K)==9
    gens=[(0,0,int(mat24.vect_to_cocode(v))) for v in K]
    gens += [(o,0,0) for o in trio]+[(0,o,0) for o in trio]
    unit=(0,0,0)
    assert len(gens)==15
    assert all(multiply(g,g)==unit for g in gens)
    assert all(multiply(g,h)==multiply(h,g) for g in gens for h in gens)
    elements=[unit]
    for g in gens:elements += [multiply(x,g) for x in elements]
    assert len(set(elements))==32768
    ac=Counter(anomaly(x) for x in elements)
    assert ac=={0:32768}
    assert all(multiply(x,x)==unit for x in elements)
    # Independent dimension argument: central cocodes are independent,
    # and the six quaternion-axis vectors have independent adjoint images.
    assert len(basis([g[2] for g in gens[:9]]))==9
    assert len(basis([a|(b<<24) for a,b,z in gens[9:]]))==6
    mathieu=json.loads((ROOT/'results/mathieu_elementary.json').read_text())['subgroups']
    maxc=max(r['cocode_fixed_dimension'] for r in mathieu if r['rank']==1)
    maxeven=max(r['even_cocode_fixed_dimension'] for r in mathieu if r['rank']==1)
    assert maxc==8 and maxeven==7
    outer_profiles=Counter((r['rank'],r['even_cocode_fixed_dimension'],tuple(r['orbit_sizes']),r['A1_outer_ordinary_bound'])
                           for r in mathieu if r['rank'])
    out=dict(scope='A1^24 rank-15 construction and exclusions for stated families; global rank-16 case remains open.',
             inner_group='SU(2)^24 / C, with C the extended binary Golay code',
             octad_trio=[dict(vector=o,positions_zero_based=[i for i in range(24) if (o>>i)&1]) for o in trio],
             central_sign_basis=K,generators_quaternion_coordinates=[list(g) for g in gens],
             rank=15,all_products_distinct=len(set(elements)),all_products_square_to_one=True,
             anomaly_counts=dict(ac),independent_dimension_check=dict(center_rank=9,adjoint_image_rank=6),
             maximum_involution_fixed_cocode_dimension=maxc,maximum_even_fixed_cocode_dimension=maxeven,
             maximality='No nontrivial outer element centralizes the 9-dimensional central subgroup. Inside the connected group, commuting with the six block quaternions forces both adjoint axis words constant on each octad; an anomaly-free central extension is already D^perp/C.',
             outer_profiles=[dict(rank=r,even_center_bound=d,orbits=list(o),rank_bound=v,count=n)
                             for (r,d,o,v),n in sorted(outer_profiles.items())],
             caveat='Maximal by inclusion is not maximum rank. The outer profile bound uses only center fixed spaces and one SO(3) component per orbit.')
    (ROOT/'results/a1_golay.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k not in ('outer_profiles','generators_quaternion_coordinates')},indent=2))

if __name__=='__main__':main()
