"""Re-solve and exactly certify all nine D6 polar-support LPs.

The nine problem instances are read as certificates from the evidence; their
answers/duals are NOT used. All subspaces, inequalities and duals are rebuilt.
This is certificate verification, not a rerun of K5's global profile optimizer.
"""
from common import *
from fractions import Fraction as F
from itertools import combinations
import numpy as np
from scipy.optimize import linprog

def subspaces(n):
    spaces={frozenset([0]):()};levels=[[frozenset([0])]]
    for lev in levels:
        nxt=[]
        for s in lev:
            todo=set(range(1<<n))-s
            while todo:
                x=min(todo);coset={v^x for v in s};todo-=coset
                new=s|coset
                if new not in spaces:spaces[new]=basis(new);nxt.append(new)
        if nxt:levels.append(nxt)
    return sorted(spaces,key=lambda s:(len(s),sorted(s)))

def main():
    source=json.loads((ROOT/'inputs/K5_results/D6_4_round3_pencils.json').read_text())
    instances=source['polar_support_certificates']
    out=[]
    for inst in instances:
        rel=basis(inst['relations'])
        raw=[reduce(1<<i,rel) for i in range(8)]
        qb=basis(raw);lookup={x:i for i,x in enumerate(span(qb))}
        local=[lookup[x] for x in raw];n=len(qb)
        spaces=subspaces(n);index={s:i for i,s in enumerate(spaces)};m=len(spaces)
        A=[];rhs=[];descriptions=[]
        def add(coeff,b,desc):
            row=[0]*m
            for i,v in coeff.items():row[i]+=v
            A.append(row);rhs.append(b);descriptions.append(desc)
        def equal(s,k,desc):
            i=index[frozenset(s)];add({i:1},k,desc);add({i:-1},-k,desc)
        for i in range(m):add({i:-1},0,['nonnegative',i])
        equal([0],0,['zero'])
        for a,s in enumerate(spaces):
            for b,t in enumerate(spaces):
                if s<=t:add({a:1,b:-1} if a!=b else {},0,['monotone',a,b])
                if a>=b:continue
                inter=index[s&t];join=index[frozenset(x^y for x in s for y in t)]
                co={}
                for k,v in [(join,1),(inter,1),(a,-1),(b,-1)]:co[k]=co.get(k,0)+v
                add(co,0,['submodular',a,b])
        for a,b in combinations(range(1,1<<n),2):
            plane=index[frozenset([0,a,b,a^b])]
            co={plane:2}
            for x in [a,b,a^b]:
                k=index[frozenset([0,x])];co[k]=co.get(k,0)-1
            add(co,0,['alternating_support',a,b])
        for i,(rank,ranks,rad) in enumerate(inst['local_cores_and_ranks']):
            a,b=local[2*i:2*i+2]
            for x,k in zip([a,b,a^b],ranks):equal([0,x],k,['local_line',i,x])
            equal([0,a,b,a^b],rank-rad,['local_pencil',i])
        target=index[frozenset(range(1<<n))]
        cost=np.zeros(m);cost[target]=-1
        lp=linprog(cost,A_ub=np.array(A,dtype=float),b_ub=np.array(rhs,dtype=float),bounds=[(None,None)]*m,method='highs')
        assert lp.success,lp.message
        dual=[(i,F(float(-y)).limit_denominator(10000)) for i,y in enumerate(lp.ineqlin.marginals) if y<-1e-10]
        assert all(y>=0 for i,y in dual)
        for j in range(m):assert sum(A[i][j]*y for i,y in dual)==int(j==target)
        exact=sum(rhs[i]*y for i,y in dual)
        assert exact<=inst['bound']
        out.append({'formal_dimension':n,'subspaces':m,'exact_upper_bound':str(exact),
                    'dual':[{'constraint':descriptions[i],'coefficient':str(y)} for i,y in dual]})
    assert [int(F(r['exact_upper_bound'])) for r in out]==[4,5,4,5,4,5,4,5,4]
    save('d6_support_audit.json',{'instances':out,'scope':'all nine joint-support LPs; global profile enumeration not rerun'})
    print('D6: all nine rebuilt polar-support LPs certified exactly: 4,5,4,5,4,5,4,5,4.')

if __name__=='__main__':main()
