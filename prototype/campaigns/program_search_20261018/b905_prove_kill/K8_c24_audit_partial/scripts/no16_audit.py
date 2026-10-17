"""Rebuild No.16 central glue and FULL outer action, including all subgroups."""
from common import *
from itertools import product, permutations
from collections import Counter

GENERATORS=[(2,0,0,0,1,1,1,1),(1,1,0,0,1,1,0,0),
            (0,1,0,1,0,1,0,1),(1,1,1,1,0,0,0,0)]

def main():
    C={(0,)*8};todo=list(C)
    for c in todo:
        for g in GENERATORS:
            v=tuple((a+b)%(4 if i<4 else 2) for i,(a,b) in enumerate(zip(c,g)))
            if v not in C:C.add(v);todo.append(v)
    assert len(C)==128
    scalar={c for c in C if not any(a%2 for a in c[:4])}
    target={tuple(2*a for a in u)+(parity(sum(a<<i for i,a in enumerate(u))),)*4 for u in product([0,1],repeat=4)}
    assert scalar==target
    assert {c for c in C if not any(c[:4])}=={(0,)*8}
    J={sum((a%2)<<i for i,a in enumerate(c)) for c in C}
    assert len(J)==16
    assert all(x&15 in [0,15] for x in J if x>>4 in [0,15])
    outer=[]
    for pa,pb,signs in product(permutations(range(4)),permutations(range(4)),product([1,-1],repeat=4)):
        def act(c):
            v=[0]*8
            for i in range(4):v[pa[i]]=signs[i]*c[i]%4;v[4+pb[i]]=c[4+i]
            return tuple(v)
        if any(act(c) not in C for c in GENERATORS):continue
        p=[0]*12
        for i in range(4):
            p[i]=pa[i]+(4 if signs[i]<0 else 0)
            p[4+i]=pa[i]+(0 if signs[i]<0 else 4)
            p[8+i]=8+pb[i]
        outer.append(tuple(p))
    identity=tuple(range(12));outer=[identity]+sorted(set(outer)-{identity})
    assert len(outer)==192
    subgroups=elementary_subgroups(outer)
    rows=[];hist=Counter()
    for _,gs in subgroups:
        pa=[tuple(outer[g][i]%4 for i in range(4)) for g in gs]
        pb=[tuple(outer[g][i+8]-8 for i in range(4)) for g in gs]
        ao=orbits(pa,4);bo=orbits(pb,4);d=len(gs)
        k=len(bo)-(1 if any(len(o)==1 for o in bo) else 0)
        options=[]
        for complexflags in product([0,1],repeat=len(ao)):
            choices=[]
            for x in J:
                j=x&15;t=x>>4
                if any(not fl and any(j>>i&1 for i in o) for o,fl in zip(ao,complexflags)):continue
                if any(len({j>>i&1 for i in o})>1 for o in ao):continue
                if any(len({t>>i&1 for i in o})>1 for o in bo):continue
                choices.append(x)
            ell=len(choices).bit_length()-1
            r=sum(len(o)==1 and not fl for o,fl in zip(ao,complexflags))
            e=sum(len(o)>1 and not fl for o,fl in zip(ao,complexflags))
            c=sum(complexflags)
            u=2*r+4*e+2*c+ell
            bound=k+d+u
            if all(complexflags):bound=min(bound,13+d)
            options.append({'complex_orbits':complexflags,'square_dimension':ell,
                            'projective_bound':u,'bound':bound})
        r=sum(len(o)==1 for o in ao);e=len(ao)-r
        if r:
            options.append({'commutator':'nonzero','projective_bound':2*r+4*e+1,
                            'bound':k+d+2*r+4*e+1})
        bound=max(o['bound'] for o in options)
        assert bound<=15,(gs,ao,bo,k,options)
        hist[d]+=1
        rows.append({'generators':gs,'outer_rank':d,'A3_orbits':ao,'A1_orbits':bo,
                     'fixed_free_center_rank':k,'options':options,'bound':bound})
    # Explicit all-subgroup coverage is stronger than a conjugacy-class list.
    save('no16_independent.json',{'glue_order':128,'outer_order':192,'all_elementary_subgroups':len(rows),
         'actual_subgroup_histogram':dict(hist),'inner_bound':rows[0]['bound'],
         'full_bound':max(r['bound'] for r in rows),'rows':rows})
    print('No16:',len(rows),'actual elementary subgroups of full outer group; inner',rows[0]['bound'],
          'full',max(r['bound'] for r in rows),flush=True)

if __name__=='__main__':main()
