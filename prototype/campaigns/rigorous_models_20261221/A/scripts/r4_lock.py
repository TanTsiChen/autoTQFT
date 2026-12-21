"""Eliminate triangle sites. Expand every factor on at most two sites.
Test all local prefixes (even at invalid number) and the legal sector restriction."""
import measure
if __name__=='__main__':measure.begin()
from fractions import Fraction as Q
from itertools import product,combinations
from collections import Counter
from pathlib import Path
import json
def entry(k,supp,**kw):return dict(kind=k,support=supp,**kw)
def density(a,items=()):
    return entry('density' if items else 'scalar',[s for s,v in items],factor=str(a),levels=[v for s,v in items])
def gates(prefix=(1,2,4),ratios=('1/3','1/3','1')):
    """Use one copy per triangle, not three copies. Sites at its three roles denoted R0c0 etc."""
    terms=[]
    t0,t1,t2=prefix
    for r,l in enumerate(prefix):
        assert l%3
        # D=2-sum_j P_j, with different P on distinct sites
        pr=[('R%dc%d'%(s,j),list(range(3*j,min(3*j+3,k))))
            for s,k in enumerate(prefix) if s!=r for j in range((k+2)//3)]
        assert len(pr)==len({j for j,w in pr})
        a='R%dc%d'%(r,l//3)
        def add(coeff,items):
            terms.append(entry('blocked_hop',[a]+[s for s,ls in items],factor=str(coeff),
                     levels=[ls for s,ls in items],uv=[l-1,l],ratio=ratios[r]))
        add(-1,[])
        for item in pr:add(1,[item])
        terms.append(density(3))
        terms.extend(density(-3,[item]) for item in pr)
        terms.extend(density(3,pair) for pair in combinations(pr,2))
        for bits in product(range(2),repeat=len(pr)):
            count=sum(bits)
            D=2-count
            assert 1-D==-1+count
            charge=3*(1-count+sum(i*j for i,j in combinations(bits,2)))
            assert charge==3*D*(D-1)//2
            assert charge>=0 and Q(charge)+(1-D)*(1+Q(ratios[r])**2)>=int(D==2)
            if D in (0,1):assert charge==0
    assert all(len(k['support'])<=2 for k in terms)
    return terms
def verify(terms,end=(1,2,4)):
    # Explicit expression as emitted on sufficient classes of one-clock words
    lists=[tuple(range(l+1))+(max(l+1,5),) for l in end]
    tests=0
    for v in product(*lists):
        holds=[x>=y for x,y in zip(v,end)]
        occ={'R%dc%d'%(r,j):w if w//3==j else -1 for r,w in enumerate(v) for j in range(2)}
        diag=Q(0);h=[Q(0)]*3
        for row in terms:
            b=row['kind']=='blocked_hop'
            if all(occ[s] in choices for s,choices in zip(row['support'][int(b):],row.get('levels',[]))):
                if b:h[int(row['support'][0][1])]+=Q(row['factor'])
                else:diag+=Q(row['factor'])
        for j,m in enumerate(holds):
            assert h[j]==1-(sum(holds)-m)
            if sum(holds)<=1 and not m and sum(holds):assert h[j]==0
        if sum(holds)<=1:assert diag==0
        else:assert diag>=3
        tests+=1
    print(tests,'representatives of triangle occupations passed')
def pairs(rows):
    seen=set()
    for row in rows:
        if len(row['support'])!=2:continue
        def parse(s):
            if s.startswith('R'):return [(0,0),(1,0),(0,1)][int(s[1])],s[2:]
            return (0,0),s
        ((x,y),a),((u,v),b)=map(parse,row['support'])
        seen.add(min((a,b,u-x,v-y),(b,a,x-u,y-v)))
    return len(seen)
def remove(h,ratios):
    rows=[]
    for row in h['entries']:
        if row['kind']=='reservation' or any(s.startswith('t') for s in row['support']):continue
        if row['kind']=='density' and len(row['support'])==1 and row['levels'][0] in ([1],[2],[4]):
            assert row['factor']=='1'
            continue
        rows.append(row)
    n=len(h['clock'])
    assert len([k for k in rows if k['kind']=='density' and len(k['support'])==1])==n
    assert all(row.get('levels')==[h['clock'][int(j[1:])] for j in row['support']] for row in rows if row['kind']=='density')
    rows.extend(gates(ratios=ratios))
    h['entries']=rows
    h.pop('choices',None)
    h['triangles']='No physical triangle. R0,R1,R2 indicate relative cells in order. blocked_hop is factor times (1) with V=1 times remaining level projectors.'
    return h
if __name__=='__main__':
    verify(gates())
    for src,dst in [('fib23','fib22'),('fib23_sparse','fib22_sparse'),('tetra18','tetra17')]:
        h=json.loads(Path('results/r3_'+src+'.json').read_text())
        ratios=('1/3','1/3','1/3' if 'tetra' in src else '1')
        h=remove(h,ratios)
        rows=h['entries']
        assert all(len(k['support'])<=2 for k in rows)
        print(dst,Counter(k['kind'] for k in rows),'distinct pairs',pairs(rows))
        h['triangle_offsets']=[[0,0],[1,0],[1,1] if 'tetra' in src else [0,1]]
        Path('results/r4_'+dst+'.json').write_text(json.dumps(h,separators=(',',':'))+'\n')
