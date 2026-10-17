"""Reproduce a rank-15 Monster subgroup, and exact centralizer calculations.

This is NOT a rank-16 counterexample or a global upper-bound computation.
"""
import sys, json, importlib.metadata
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'pydeps'))
from mmgroup import MM, Xsp2_Co1, XLeech2, mat24
from gf2 import basis, span, combine, nullspace, fixed_space, quadratic_data

def q(v):
    return (XLeech2(v)**2).ord >> 24

def main():
    lifts=[Xsp2_Co1('y',a) for a in (3,7)]
    mats=[g.as_compressed_Co1_bitmatrix() for g in lifts]
    fixed=fixed_space(mats)
    assert len(fixed)==12 and all(q(v)==0 for v in span(fixed))
    assert all((XLeech2(v)*g).ord==v for g in lifts for v in fixed)
    qgens=[MM('q',1<<24)]+[MM('q',v) for v in fixed]
    gens=qgens+[MM(g) for g in lifts]
    assert len(gens)==15
    assert all(g.order()==2 and g*g==MM() for g in gens)
    assert all(g*h==h*g for i,g in enumerate(gens) for h in gens[:i])
    # Four distinct Conway images, and an independent rank-12 quotient in Q.
    image_keys={tuple(int(x) for x in g.as_compressed_Co1_bitmatrix())
                for g in [Xsp2_Co1(),lifts[0],lifts[1],lifts[0]*lifts[1]]}
    assert len(image_keys)==4 and len(basis(fixed))==12
    # Independently exhaust all products using the G_x0 representation and
    # its canonical reduced data. Check exponent two on every element.
    elements=[Xsp2_Co1()]
    for g in gens:
        gx=Xsp2_Co1(g)
        elements += [x*gx for x in elements]
    keys=set()
    chars=Counter()
    for x in elements:
        assert x*x==Xsp2_Co1()
        keys.add(tuple(x.data))
        chars[int(x.chi_G_x0()[0])] += 1
    assert len(keys)==32768
    # Exact normal-sign quotient centralizing W pointwise: all 2048 possibilities.
    good=[]
    for a in range(2048):
        g=Xsp2_Co1('y',a)
        if all(((XLeech2(v)*g).ord & 0xffffff)==v for v in fixed):
            good.append(a)
    assert good==[0,3,4,7]
    out={'mmgroup_version':importlib.metadata.version('mmgroup'),
         'rank':15,'order':32768,'generators':[str(g) for g in gens],
         'generator_atoms':[[int(a) for a in g.mmdata] for g in gens],
         'W_basis':[int(v) for v in fixed], 'A_y_parameters':[3,7],
         'fixed_space':quadratic_data(fixed,q),'Q_intersection_order':8192,
         'conway_image_order':4,'all_products_distinct':len(keys),
         'all_products_square_to_one':True,'character_counts':dict(chars),
         'sign_quotient_fixing_W':good,
         'scope':'Explicit rank 15 only. No claim to global rank 15 or to excluding rank 16.'}
    (ROOT/'results/monster_rank15.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
