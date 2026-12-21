"""Literal A64 pair factors. All 281 positions, all external blocking masks,
and a direct recoupling comparison without the compact history frames."""
import measure
measure.begin()
from r3_a23 import (F,U2,dims,bare,clean,line,x,lower,top,toggle,
                     pull,valid,symbol,d,mod)
from r3_terms import (Z,poly,table,ident,diag,kron,adj,mul,scale,plus,raw)
from fractions import Fraction
from itertools import product
from types import SimpleNamespace
from pathlib import Path
import json
I=ident(4)
basis={k:'0123' for k in dims}
basis.update({'t'+str(i):'0123' for i in range(1,4)})
st=['k1','k2','k3']
clk=list(st)
basis.update({a:'LRuv' for a in st})
for i in range(1,36):
    if i<35:
        for a in ('p','q'):
            j=a+str(i)
            basis[j]='LRUF'
            clk.append(j)
    j='s'+str(i)
    basis[j]='0axb'
    clk.append(j)
assert len(clk)==106
entries=[]
def emit(sites,L):
    assert 1<=len(sites)==len(set(sites))<=2
    assert len(L) and all(len(r)==4**len(sites) for r in L)
    H=mul(adj(L),L)
    assert adj(H)==H
    assert any(bool(a) for row in H for a in row)
    assert any(a.irrational() for row in H for a in row)==any(a.irrational() for row in L for a in row)
    prefactor=next(c for c in (Z(1),Z(2),Z(10)/9) if mul(H,H)==scale(H,c))
    entries.append(dict(support=sites,rows=len(L),factor=raw(L),strength=str(prefactor.r[0])))
def words(a):
    return [''.join(z) for z in product(*(basis[j] for j in a))]
def ban(sites,allowed):
    emit(sites,[[Z(int(w==v)) for v in words(sites)] for w in words(sites) if w not in allowed])
moves=[]
def hop(sites,left,right,atten=False):
    r=Z(1)/(3 if atten else 1)
    assert left!=right and left in words(sites) and right in words(sites)
    emit(sites,[[Z(int(z==right))-r*int(z==left) for z in words(sites)]])
    cpos=tuple(clk.index(a) for a in sites if a in clk)
    moves.append((cpos,left[:len(cpos)],right[:len(cpos)],'flag' if left=='LR' else 'hop',atten))
def test(c,letter,k,passer):
    assert mul(passer,passer)==passer and adj(passer)==passer
    emit([c,k],kron(diag([int(x==letter) for x in basis[c]]),plus(I,scale(passer,-1))))
pair0=set('LL Lu Lv uR vR RR'.split())
join=set('LL LU LF uR vR RR'.split())
inner=set('RR UR LR FF LU LL'.split())
bridge=set('RR FR UR LU LL LF'.split())
ban(['k1'],'Luv')
for i,k in enumerate(st):
    t='t'+str(i+1)
    ban([k,t],{p+q for p,q in product(basis[k],basis[t]) if (p in 'vL')==(q==str(i+1))})
    hop([k,t],'u0','v'+str(i+1),i<2)
    if i!=2:
        ban([k,st[i+1]],pair0)
        hop([k,st[i+1]],'vR','Lu',True)
ban(['k3','p1'],join)
hop(['k3','p1'],'vR','LU')
for j in range(1,35):
    p,q,s=[a+str(j) for a in 'pqs']
    ban([p,q],inner)
    ban([p,s],{a+b for a,b in product(basis[p],basis[s]) if (a!='F' if b=='0' else a in 'LF')})
    ban([q,s],{a+b for a,b in product(basis[q],basis[s]) if (a!='F' if b=='0' else a in 'RF')})
    hop([p,q],'LR','FF')
    hop([p,s],'U0','La')
    hop([q,s],'Rb','U0')
    if j!=34:
        n='p'+str(j+1)
        ban([q,n],bridge)
        hop([q,n],'UR','LU')
ban(['q34','s35'],{a+b for a,b in product('LRUF','0axb') if (a=='L')==(b!='0')})
hop(['q34','s35'],'U0','La')

# Logical circuit, independent of the compact frame changes.
steps=[]
one=(1,3)
for i in range(4):
    e,z='b'+str(i),'b'+str(i+1)
    pre=[('a'+str(i+1),one,'b5',toggle),('a0' if not i else 'b'+str(i-1),one,z,toggle),
         ('b5',(0,1,2),e,toggle)]
    steps.extend(pre+[(z,(1,2),e,top),(z,(3,),e,F)]+[pre[k] for k in ([2,1,0] if i!=3 else [2,0])])
steps.extend([('a5',one,'b3',lower),('b4',one,'b5',toggle),('b5',(2,3),'b4',lower),('a5',one,'b5',U2)])
assert len(steps)==35
g=SimpleNamespace(labels={})
def blocks(a,x,b):
    return [[Z()]*4+a[j]+x[j]+b[j] for j in range(4)]
zero=scale(I,0)
for j,(c,levels,k,B) in enumerate(steps,1):
    site='s'+str(j)
    P=diag([int(t in levels) for t in range(4)])
    A=plus(I,scale(P,-2))
    C=scale(plus(I,B),Z(1)/2)
    D=scale(plus(I,scale(B,-1)),Z(1)/2)
    L1=blocks(scale(A,-1),I,zero)
    L2=blocks(scale(C,-1),scale(D,-1),I)
    for L in (L1,L2):assert mul(L,adj(L))==scale(I,2)
    emit([site,c],L1)
    emit([site,k],L2)
    U=plus(kron(I,C),kron(A,D))
    assert U==plus(kron(plus(I,scale(P,-1)),I),kron(P,B))
    assert adj(U)==U and mul(U,U)==ident(16)
    g.labels[j]=(c,k,4,table(U))
    moves.extend([((clk.index(site),),'a',a,'fork',False) for a in 'xb'])
for j in range(6):test('k3','v','b'+str(j),clean)
for a,v in [('b3',bare),('b4',bare),('b5',line(x))]:test('s35','b',a,v)
for r in entries:
    assert all(len(p[1])==0 for p in r['factor'].values())
from collections import Counter
nonrational=[r['support'] for r in entries if any(len(v[0])>1 for v in r['factor'].values())]
assert len(nonrational)==6
print('A70 positive squared norms',Counter(r['strength'] for r in entries),
      'nonrational factors',nonrational)
print('real positive factors',len(entries),'distinct supports',len({tuple(sorted(r['support'])) for r in entries}))

# Enumerate words allowed by the pair penalties and the local flag estimate.
def local(w):
    p,q,s=w
    return p+q in inner and ('F' not in p+q if s=='0' else p in 'LF' and q in 'RF')
triples={w for w in words(['p1','q1','s1']) if local(w)}
assert triples==set('RR0 UR0 LR0 LRa LRx LRb FFa FFx FFb LU0 LL0'.split())
assert Fraction(2,3)*Fraction(5,3)>1   # lower 2 by 2 flag block
triples.remove('LR0')
L=[s for s in words(st) if s[0]!='R' and s[:2] in pair0 and s[1:] in pair0]
for j in range(34):
    L=[w+t for w in L for t in triples if (w[-2 if j else -1]+t[0]) in (bridge if j else join)]
L={w+t for w in L for t in ('axb' if w[-2]=='L' else '0')}
seq=[w+'RR0'*34+'0' for w in ('uRR','vRR','LuR','LvR','LLu','LLv')]
for j in range(34):
    seq+=['LLL'+'LL0'*j+t+'RR0'*(33-j)+'0' for t in 'UR0 LRa LRx LRb FFa FFx FFb LU0'.split()]
seq+=['LLL'+'LL0'*34+t for t in 'axb']
assert set(seq)==L and len(L)==len(seq)==281 and all(len(w)==106 for w in L)
assert [j for j,w in enumerate(seq) if w[2]=='v']==[5]
assert [j for j,w in enumerate(seq) if w[-1]=='b']==[280]
expected=[-1,0,1,2,3,4]
for i in range(34):expected.extend(6+i*8+v for v in [-1,0,1,1,1,4,4,3])
expected.extend([277,278,278])
def holders(w):
    return tuple(int(c in 'vL') for c in w[:3])
edges=set()
copies=0
for j,w in enumerate(seq):
    assert holders(w)==tuple(int(j>=s) for s in (1,3,5))
    for sites,a,b,op,atten in moves:
        u=''.join(w[i] for i in sites)
        if u not in (a,b):continue
        v=list(w)
        for k,l in zip(sites,b if u==a else a):v[k]=l
        v=''.join(v)
        assert v in L
        k=seq.index(v)
        assert (holders(w)!=holders(v))==(a=='u')
        if u==b:continue
        assert j<k and atten==(k<=4)
        if op=='flag' and w[sites[1]+1]!='a':
            assert k-j==3 and w[sites[1]+1] in 'xb'
            copies+=1
            continue
        assert expected[k]==j and (j,k) not in edges
        edges.add((j,k))
assert len(edges)==280 and copies==68
for mask in product(range(2),repeat=3):
    allowed={j for j,w in enumerate(seq) if not any(x*y for x,y in zip(mask,holders(w)))}
    assert 0 in allowed and all(j in allowed for j,k in edges if k in allowed)
print('A64 all 281 legal positions, 280 comparison edges, 68 redundant flag edges and eight boundary masks passed')

# Decode the tree at the last fork. Directly test the resulting logical blocks.
words6=list(product((0,1),repeat=6))
count=legal=bad=0
for a in words6:
    z=pull(g,list(range(1,36)),a,True)
    for b in words6:
        col=z.get(b,{})
        if not valid(a,b):
            bad+=bool(col)
            continue
        legal+=1
        ref={}
        for y in words6:
            if not valid(a,y):continue
            q=d
            for j in range(6):
                q=q*symbol(1,b[j-1],a[j],y[j],y[j-1],b[j])%mod
            if b==y:q+=1
            if q:ref[y]=q
        assert col==ref
        count+=len(col)
assert (legal,count,bad)==(322,1836,1221)
print('legal columns, legal entries, invalid nonzero columns',legal,count,bad)
out=dict(basis=basis,entries=entries,convention='Per translate sum J times L^dagger L for A64. For A70 divide each term by strength. Each factor is L, columns in listed tensor order with the last site fastest. Row,column start at zero. Coefficients as A23 section 8. t1,t2,t3 are incident triangles as in section 1. The triangle role labels are one-based.')
Path('results/r4_fib110.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
