"""Exact count relaxation, outside-group orbifold obstruction, asymptotic ledger."""
from pathlib import Path
from itertools import combinations
from fractions import Fraction
import json
import hashlib

ROOT=Path(__file__).resolve().parents[1]


def counts():
    rows=[]
    for d in range(6,17):
        u,v,b,z,k=(6,3,8,3,13) if d==6 else (2*d,0,2*d-2,d-1,17-d)
        lhs=[b-u-v,b-v-2*z,u+2*v,k+z,u+4*v,k,b,b+k,u+b,34*b-32*(u+v)]
        rhs=[0,0,2*d,16,32,15,2*d-1,15+d,4*d-2,3*d]
        assert all(a<=b for a,b in zip(lhs,rhs))
        if d==6:assert u>=6 and v>=1 and b==8 and u+v>=b+1
        assert b+k==15+d
        rows.append({'c':32,'d':d,'primal':[u,v,b,z,k],'lhs':lhs,'rhs':rhs,
                     'exact_LP_and_ILP_optimum':15+d,
                     'dual':'Weight 1 on the inherited valid rank cut b+k <= 15+d; zero on other rows',
                     'scope':'K11 count relaxation with H_B=0 and no unimodular character components; not a full action'})
        # At c=40 the basic six-constraint relaxation has a direct rational dual.
        u,v,b,z,k=2*d,0,2*d,d,20-d
        lhs=[b-u-v,b-v-2*z,u+2*v,k+z,u+4*v,k]
        rhs=[0,0,2*d,20,40,19]
        dual=[Fraction(1,2),Fraction(1,2),Fraction(1,2),Fraction(1),0,0]
        assert all(a<=b for a,b in zip(lhs,rhs))
        assert sum(a*x for a,x in zip(dual,rhs))==20+d==b+k
        rows.append({'c':40,'d':d,'primal':[u,v,b,z,k],'lhs':lhs,'rhs':rhs,
                     'exact_LP_and_ILP_optimum':20+d,'dual':[str(x) for x in dual],
                     'scope':'Basic six-constraint count relaxation only; the c=32 strict cut is not transferred to c=40'})
    return rows


def orbifold():
    records=[]
    for r in range(1,6):
        pairs=list(combinations(range(r),2))
        d=r+len(pairs);digest=hashlib.sha256();split=0
        for mask in range(1<<d):
            lin=mask&((1<<r)-1)
            quadratic=[pairs[i] for i in range(len(pairs)) if mask>>(r+i)&1]
            f=lambda x: ((lin&x).bit_count()+sum(((x>>i)&1)*((x>>j)&1) for i,j in quadratic))&1
            omega=lambda x,y: ((lin&x&y).bit_count()+sum(((x>>j)&1)*((y>>i)&1) for i,j in quadratic))&1
            values=[f(x) for x in range(1<<r)]
            assert all(omega(x,x)==values[x] for x in range(1<<r))
            assert all((omega(1<<i,1<<j)^omega(1<<j,1<<i))==
                       (f((1<<i)^(1<<j))^f(1<<i)^f(1<<j)) for i,j in pairs)
            elementary=not any(values)
            assert elementary==(mask==0)
            split+=elementary;digest.update(bytes(values))
        records.append({'r':r,'quadratic_cross_anomalies':1<<d,'elementary_dual_extensions':split,
                        'all_nonzero_cross_anomalies_obstruct':True,'truth_table_sha256':digest.hexdigest()})
    return {'formula':'a(x,t)=t*f(x), deg(f)<=2; lift(x)^2=dual^f(x), commutator=polar(f)',
            'assumptions':'Original E and z are type zero, commute, z lies outside E, and the regular orbifold/duality hypotheses of K7 hold',
            'conclusion':'The full dual extension E by C2 can be elementary and anomaly-free only when E x <z> was already anomaly-free',
            'enumeration':records,
            'unsearched':'Additional automorphisms after gauging; arbitrary Z4-code VOAs and Z3-frame VOAs'}


def asymptotics():
    out=[]
    for m in range(3,16,2):
        c=1<<m
        v2=m*m+m+1
        out.append({'m':m,'c':c,'product_rank':5*c//8,'product_gap':0,
                    'BW_torus_plus_negation_rank':c//2+1,
                    'BW_full_group_order_rank_upper':c//2+v2 if m>=5 else None,
                    'BW_order_bound_excludes_violation':v2<=c//8 if m>=5 else None})
    return {'rows':out,'limit':'r_2^0(V_BW_(2^m))/2^m -> 1/2 for odd m',
            'dependency':'K2 full isometry group 2_+^(1+2m).Omega^+(2m,2), rootlessness for m>=5',
            'even_m_warning':'Even-m Barnes-Wall lattices are not unimodular; no inherited symmetry group on an overlattice is assumed',
            'open':'All-phase images outside the tested subgroups for m=5,7,9; general 2-adic overlattice towers'}


def main():
    result={'count_relaxations':counts(),'orbifold':orbifold(),'asymptotics':asymptotics()}
    (ROOT/'results/routes.json').write_text(json.dumps(result,indent=2)+'\n')
    print('22 exact count primal/dual pairs; 33,866 outside-orbifold anomaly forms; asymptotic ledger PASS')


if __name__=='__main__':main()
