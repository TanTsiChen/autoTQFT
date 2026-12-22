"""Full one-cell link enumeration by Pauli words and graph incidence over F2.
Computes the constant swap trace in every cycle sector, without a spin matrix.
"""
import budget
from collections import Counter
from itertools import product
from functools import reduce
from operator import xor
def bit(n,i):
    return (n>>i)&1
def dep(rows):
    piv={}
    for i,r in enumerate(rows):
        x=1<<i
        while r and r.bit_length() in piv:
            b,c=piv[r.bit_length()]
            r^=b;x^=c
        if not r:yield x
        else:piv[r.bit_length()]=r,x
def rank(rows):return len(rows)-len(list(dep(rows)))
def parity(x):return x.bit_count()&1
# Three ports each on triangles 0,1. Matter indices 6,7,8 are transverse sites.
L=[(3*a+j,3*a+(j+1)%3) for a in range(2) for j in range(3)]
L+=[(j,6+j) for j in range(3)]+[(6+j,3+j) for j in range(3)]
stars=[sum(1<<i for i,e in enumerate(L) if v in e) for v in range(9)]
assert rank(stars)==8 and reduce(xor,stars)==0
gauge={reduce(xor,(x for i,x in enumerate(stars) if bit(k,i)),0) for k in range(1<<9)}
assert len(gauge)==256
def loc(i,t):return 2*i+t
# A Pauli word is i^p X^x Z^z.
def mul(v,w):
    a,b,p=v;x,y,q=w
    return a^x,b^y,(p+q+2*parity(b&x))%4
def trace_swap(w):
    x,y,p=w
    if (x^(x>>1))&0x15555 or (y^(y>>1))&0x15555:return 0
    assert not p%2
    return 512*(-1)**((p//2+parity(x&y&0x15555))%2)
def image(g):
    cols=[];edges=[]
    for j,(u,v) in enumerate(L):
        for t in range(2):
            a=loc(u,t);b=loc(v,t^bit(g,j))
            z=(1<<a)+(1<<b)
            if j<6:
                cols.append((z,1<<b,1))
            else:
                cols.append((0,z,0))
                if j>=9:a+=6 # auxiliary q sites follow the six p sites
            edges.append((1<<a)+(1<<b))
    for a in range(12,18):
        cols.append((1<<a,0,0))
        edges.append((1<<a)+(1<<(a+6)))
    return cols,edges
classes=Counter()
reps={}
for g in range(1<<12):
    cols,edges=image(g)
    c=24-rank(edges)
    assert c==1+(g in gauge)
    word=[x|(y<<18) for x,y,_ in cols]
    assert rank(word)==30-c
    assert rank([x|(e<<36) for x,e in zip(word,edges)])==30
    for rel in dep(word):
        assert rel<1<<24
        assert reduce(xor,(v for i,v in enumerate(edges) if bit(rel,i)))!=0
    classes[c]+=1
    if g not in reps:
        for a in gauge:reps[g^a]=g
print('all 4096 links: components',sorted(classes.items()),'Pauli rank 30-c, independent cycles 6+c')
tot=Counter()
for g in sorted(set(reps.values())):
    cols,edges=image(g)
    gram=[]
    for (x,y,p),e in zip(cols,edges):
        g1=sum(parity(e&f)<<i for i,f in enumerate(edges))
        g2=sum(parity((x&v)^(y&u))<<i for i,(u,v,_) in enumerate(cols))
        assert g1==g2
        gram.append(g1)
    c=24-rank(edges)
    assert rank(gram)==24-2*c
    words=[(0,0,0)]
    for cyc in dep(edges):
        a,b,p=reduce(mul,(v for i,v in enumerate(cols) if bit(cyc,i)),(0,0,0))
        w=(a,b,parity(a&b))
        assert mul(w,w)==(0,0,0)
        words=words+[mul(v,w) for v in words]
    assert len(words)==1<<(6+c)
    dim=(1<<18)//len(words)
    assert dim==1<<(12-c)
    traces=[trace_swap(v) for v in words]
    # Inverse character transform of Tr[swap * cycle word].
    decomp=Counter()
    for k in range(len(words)):
        n=sum((-1)**parity(k&i)*t for i,t in enumerate(traces))
        assert n%(2*len(words))==0
        h=n//len(words)
        assert abs(h)<=dim
        decomp[h]+=1
    assert sum(k*v for k,v in decomp.items())==512
    tot.update(decomp)
    print('gauge representative',g,'sector dimension',dim,'constant swap trace counts',sorted(decomp.items()))
assert len(set(reps.values()))==16
print('16 gauge orbits, all cycle sectors',sum(tot.values()),'trace histogram',sorted(tot.items()))
