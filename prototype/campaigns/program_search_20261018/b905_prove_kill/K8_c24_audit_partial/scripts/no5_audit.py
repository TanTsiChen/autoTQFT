"""Independent RM code and No.5 affine-Sylow bounds, with boundary checks."""
from common import *
from itertools import combinations, product
from collections import Counter
from fractions import Fraction as F

def main():
    R=span(basis([65535]+[sum(((x>>i)&1)<<x for x in range(16)) for i in range(4)]))
    Rb=basis(R)
    C=span(basis(list(Rb)+[sum((((x>>i)&1)*((x>>j)&1))<<x for x in range(16)) for i,j in combinations(range(4),2)]))
    assert len(R)==32 and len(C)==2048
    assert all(not parity(r&c) for r in Rb for c in C)
    assert min(c.bit_count() for c in C if c)==4
    W=list(product(R,R));hist=Counter();D=[]
    for a,b in W:
        s=a|b;assert s in C and s.bit_count()%4==0
        hist[s.bit_count()]+=32
    Db=basis([a|(a<<32) for a in Rb]+[(a<<16)|(a<<32) for a in Rb]
              +[r|(r<<16)|(r<<32) for r in Rb])
    assert len(Db)==15
    D=span(Db);assert all(w.bit_count()%8==0 for w in D)
    native=json.loads((OUT/'affine_native.json').read_text());assert native['order']==1024
    rows=[];border=[]
    for gens in native['classes']:
        gs=[tuple(p) for p in gens if tuple(p)!=tuple(range(16))]
        group=permutation_closure(gs,16);d=len(group).bit_length()-1
        assert len(group)==2**d and all(compose(p,p)==group[0] for p in group)
        assert all(permute(r,p) in R for p in gs for r in Rb)
        coinv=basis(permute(r,p)^r for p in gs for r in Rb);k=5-len(coinv)
        oo=orbits(gs,16);masks=[sum(1<<i for i in o) for o in oo];n=len(oo)
        checks=[sum(parity(r&o)<<j for j,o in enumerate(masks)) for r in Rb]
        f=sum(len(o)==1 for o in oo)
        if f==0:checks.append(sum((len(o)==2)<<j for j,o in enumerate(oo)))
        checkcode=span(basis(checks))
        quad=2*n-max(x.bit_count()+parity(x) for x in checkcode)
        fixed=sum(o for o in masks if o.bit_count()==1)
        Rshort=[r for r in R if r&~fixed==0]
        te={0:0,1:0,2:0,4:2,8:6,16:15}[f]
        short_bound=te-(len(Rshort).bit_length()-1)+2*(n-f)
        u=min(10,quad,short_bound);bound=u+k+d
        row={'outer_rank':d,'fixed_center_rank':k,'orbits':oo,'projective_bound':u,
             'quadratic_bound':quad,'shortening_bound':short_bound,'initial_total_bound':bound}
        if bound>15:
            assert bound==16
            if d==3:
                assert k==3 and sorted(map(len,oo))==[1,1,1,1,2,2,4,4]
                Cshort=[c for c in C if c&~fixed==0]
                assert set(Cshort)=={0,fixed}
                points=[i for i in range(16) if fixed>>i&1]
                affine=[x^points[0] for x in points]
                assert len(basis(affine))==2
                assert all(o not in C for o in masks if o.bit_count()==2)
                row['boundary']='shortened code is all-one plane; full remaining projection would contain a forbidden weight-two support'
            else:
                assert d==6 and k==2 and sorted(map(len,oo))==[4]*4 and u==8
                row['boundary']='full eight-dimensional orbit image contains a global quaternion four-group; Leech/Monster transport'
            row['final_total_bound']=15;border.append(row)
        else:row['final_total_bound']=bound
        rows.append(row)
    assert len(rows)==752 and len(border)==6
    assert Counter(r['outer_rank'] for r in border)=={3:5,6:1}
    minima=[F(j*(j+2),16)-F(j,4)+F(1,8) for j in range(3)]
    assert minima==[F(1,8),F(1,16),F(1,8)]
    save('no5_independent.json',{'inner_projective_bound':10,'inner_bound':15,'witness_rank':15,
          'witness_support_histogram':dict(hist),'tripled_code_weight_histogram':dict(Counter(w.bit_count() for w in D)),
          'outer_classes':len(rows),'boundary_classes':len(border),'rows':rows,
          'twisted_affine_minima':list(map(str,minima)),'global_twisted_lower_bound':1,
          'orbifold_weight_one_dimension':24+3*16-48,'full_bound':15})
    print('No5: 752 classes, exactly five small-support and one quaternion boundary; full bound 15.',flush=True)

if __name__=='__main__':main()
