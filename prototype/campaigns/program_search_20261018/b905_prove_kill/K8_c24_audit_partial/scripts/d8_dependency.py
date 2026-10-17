"""Independent short D8^3 proof certificate, not the large profile optimizer."""
from common import *
from orthogonal_models import all_models
from lattice_spotchecks import closure, norm, multiplicity
from itertools import product
from math import prod

def pair(a,b):
    # 2 times the D8 discriminant bilinear form: v.s=1, s.s=0.
    return parity(((a&0x15)<<1)&b)^parity(((b&0x15)<<1)&a)

def main():
    rows=all_models(16)
    assert len(rows)==12
    for r in rows:
        # Scalar order is Q_s, Q_v, Q_c in this coordinate convention.
        qs,qv,qc=r['scalar_forms']
        assert not any(a&2 for a in r['q']) or qs['replaceable'] or qc['replaceable']
        assert max(qs['singular_index'],qc['singular_index'])<=8
        if (r['kind'],r['s'])!=('R',0):assert r['rank']<=9
    C=closure([('D',8)]*3,[(2,2,0),(2,0,2),(3,1,1)])
    packed={sum(a<<(2*i) for i,a in enumerate(c)) for c in C};cb=basis(packed)
    def normword(x):return sum(norm(('D',8),(x>>(2*i))&3) for i in range(3))
    reps={}
    for x in range(64):
        r=reduce(x,cb)
        if r not in reps or (normword(x),x)<(normword(reps[r]),reps[r]):reps[r]=x
    forbidden=[z for z in reps.values() if normword(z)==2]
    assert len(forbidden)==4
    neighbors=[]
    for z in forbidden:
        C0={c for c in packed if not pair(c,z)};new=C0|{c^z for c in C0}
        rootwords=[c for c in new if normword(c)==2]
        supports=[{i for i in range(3) if (c>>(2*i))&3} for c in rootwords]
        blocks=[{i} for i in range(3)]
        for support in supports:
            touched=[b for b in blocks if b&support];blocks=[b for b in blocks if not b&support]
            blocks.append(set.union(*touched))
        components=[]
        for block in blocks:
            count=112*len(block)
            for c,s in zip(rootwords,supports):
                if s<=block:count+=prod(multiplicity(('D',8),(c>>(2*i))&3) for i in range(3))
            components.append((8*len(block),count))
        assert sorted(components) in [[(8,240),(8,240),(8,240)],[(8,240),(16,480)]]
        neighbors.append({'z':z,'components':components})
    boundpairs=[{'half_rank':s,'bound':min(15-s,11+s)+2} for s in range(8)]
    assert max(r['bound'] for r in boundpairs)==15
    save('d8_dependency.json',{'local_models':rows,'central_neighbors':neighbors,
                             'outer_diagonal_bounds':boundpairs,'full_bound':15,
                             'dependencies':'triply-even length-48 bound; E8^3 and D16E8 bounds'})
    print('D8: all 12 projective covers, all four central neighbors, full bound 15.')

if __name__=='__main__':main()
