"""Rebuild A23 and A43 without reading a circuit file or construction code.
Check microscopic contacts, the full pullback and direct Fibonacci loop columns."""
import measure
if __name__=="__main__":measure.begin()
from r3_terms import *
from functools import lru_cache

d=1+T**2
D=1+d*d
assert (d*d-1-d)%mod==0
x,y=[1,0,0,d],[0,1,1,T*d]
def line(v):
    return mat(4,lambda i,j: Z(v[i]*v[j])/poly(sum(a*a for a in v)))
def reflect(v):return plus(ident(4),scale(line(v),-2))
U=reflect([a-b for a,b in zip(x,y)])
U2=mat(4,lambda i,j:[[0,0,1,0],[0,-T,0,T*T],[1,0,0,0],[0,T*T,0,T]][i][j])
for u in (U,U2):
    assert mul(u,[[Z(a)] for a in x])==[[Z(a)] for a in y]
    assert mul(u,u)==ident(4)
F=mat(4,lambda i,j:[[T*T,T,0,0],[T,-T*T,0,0],[0,0,1,0],[0,0,0,1]][i][j])
one=(1,3)
toggle=perm((2,3,0,1))
lower=perm((1,0,3,2))
top=perm((0,1,3,2))
zero=diag([1,0,0,0])
bare=diag([1,0,1,0])
clean=diag([1,1,0,0])
dims={s+str(i):4 for s in 'ba' for i in range(6)}
def build(short,resets=()):
    g=(19+len(resets)//2) if short else 21
    groups=[list(range(j,j+3)) for j in range(0,3*g,3)]
    links=[(0,1),(1,2),(2,3),(3,4)]+[(j-1,j) for j in range(6,3*g,3)]
    if not short:links[5]=(4,9)
    name=('a54_'+str(g+4)) if resets else ('a43' if short else 'a23')
    w=Walk(name,dims,groups,links,[1,2,4])
    for i in range(6):w.test(4,'b'+str(i),clean)
    if not short:
        w.gate(4,5,'a0',one,'b5',perm((0,2,1,3)))
        w.gate(6,7,'a0',one,'b5',perm((1,0,2,3)))
        w.gate(7,8,'b0',one,'b5',perm((1,0,2,3)))
        guard=w.test(8,'b5',diag([1,0,1,1]))
        for a,h,b in product(range(2),repeat=3):
            inp=(b,0,0,0,0,h,a,0,0,0,0,0)
            out=apply(w,[5,7,8],{inp:poly(1)})
            ((state,val),)=out.items()
            assert val==1 and guard[state[5]][state[5]]==int(a+h+b!=1)
        w.w={k:ident(4) for k in dims}
        w.norm.clear()
    path=[]
    for j in range(4):
        e,z='b'+str(j),'b'+str(j+1)
        b='b'+str(j-1) if j else 'a0'
        first=[('a'+str(j+1),one,'b5',toggle),(b,one,z,toggle),('b5',(0,1,2),e,toggle)]
        path+=first+[(z,(1,2),e,top),(z,(3,),e,F)]
        path+=[first[2],first[0]] if short and j==3 else first[::-1]
    path+=[('a5',one,'b3',lower),('b4',one,'b5',toggle),('b5',(2,3),'b4',lower),
           ('a5',one,'b5',U2 if short else U)]
    slots=iter([j for j in range(5 if short else 10,g*3) if j%3])
    loc=[]
    for row in path:
        k=row[2]
        prev,n=w.w[k],w.norm[k]
        v=next(slots)
        loc.append(v)
        w.gate(v-1,v,*row)
        if row[3] is F and k in resets:
            v=next(slots)
            w.reset(v-1,v,k,F,prev,n)
    assert len(path)==len(loc)==(35 if short else 36) and not list(slots)
    qs=[w.test(loc[-1],k,q) for k,q in (('b3',bare),('b4',bare if short else zero),('b5',line(x)))]
    assert qs[2]==line(x)
    # All 256 inputs for a flip, both legal and illegal, all three spares.
    for a,b,c,z,e,u,v,s in product(range(2),repeat=8):
        word=(e+2*s,z+2*v,0,0,0,a+2*u,b,c,0,0,0,0)
        out=apply(w,loc[:8],{word:poly(1)})
        assert all(row[1:]==word[1:] and row[0]//2==s for row in out)
        if not (u or v or s) and allowed(a,b,e) and allowed(c,z,e):
            for f in (0,1):
                assert out.get((f,)+word[1:],0)==symbol(a,b,c,z,e,f)
    # Packed digit readout on arbitrary old spares. The packed h may mix.
    for e,h,label in product(range(4),range(4),range(2)):
        word=(0,0,0,label,e,h,0,0,0,0,0,label)
        out=apply(w,loc[-3:-1],{word:poly(1)})
        ((row,c),)=out.items()
        assert row[4]%2==h//2 and row[5]==(h%2)+2*(e%2^(h//2))
        assert row[4]//2==e//2
    w.finish()
    assert len(w.irrat)=={'a43':17,'a23':18,'a54_24':13,'a54_25':10}[name]
    return w,loc
def apply(w,indices,vec):
    for j in indices:
        a,b,m,gate=w.labels[j]
        i,k=list(dims).index(a),list(dims).index(b)
        new={}
        for state,c in vec.items():
            for r,val in gate[state[i]*m+state[k]]:
                v=list(state)
                v[i],v[k]=divmod(r,m)
                u=tuple(v)
                new[u]=(new.get(u,0)+c*val)%mod
        vec={q:z for q,z in new.items() if z}
    return vec

def allowed(a,b,c):return (a+b+c)!=1
@lru_cache(None)
def symbol(a,b,c,z,e,f):
    if not all(allowed(*g) for g in ((a,b,e),(e,c,z),(b,c,f),(a,f,z))):return poly(0)
    if a+b+c+z<4:return poly(1)
    return T if e!=f else (-1)**e*T*T
def valid(a,b):return all(allowed(a[j],b[j-1],b[j]) for j in range(6))
def pull(w,loc,a,short):
    ans=defaultdict(dict)
    for tail in product(range(2),repeat=3):
        state=tail+(0,2*tail[-1] if short else 0,0)+a
        # A43 can start the reverse walk with this redundant copy since the
        # first three tree labels do not change through the fourth flip.
        col=apply(w,reversed(loc),{state[:5]+(h,)+a:poly(val) for h,val in enumerate(x) if val!=0})
        assert all(all(q<2 for q in row) and row[6:]==a for row in col)
        assert (sum(y*y for y in col.values())-D)%mod==0
        for row,val in col.items():
            b=row[:6]
            for tar,z in col.items():
                f=tar[:6]
                ans[b][f]=(ans[b].get(f,0)+val*z)%mod
    return {b:{f:v for f,v in l.items() if v} for b,l in ans.items()}
def audit():
    w,ls=build(False)
    alt,short=build(True)
    for resets in (('b0','b3'),('b0','b1','b2','b3')):
        h,idx=build(True,resets)
        assert [h.labels[j] for j in idx]==[alt.labels[j] for j in short]
    num=Counter()
    words=list(product(range(2),repeat=6))
    for a in words:
        mat0=pull(w,ls,a,False)
        assert mat0==pull(alt,short,a,True)
        legal=[b for b in words if valid(a,b)]
        for b in words:
            num['checked']+=1
            got=mat0.get(b,{})
            if got:
                assert allowed(b[4],a[5],b[5])
                assert all(valid(a,b)==valid(a,f) for f in got)
            if b not in legal:
                if got:num['unguarded illegal']+=1
                continue
            num['legal']+=1
            target={}
            for f in legal:
                v=d
                for j in range(6):v=(v*symbol(1,b[j-1],a[j],f[j],f[j-1],b[j]))%mod
                if b==f:v+=1
                if v:target[f]=v
            assert got==target
            num['entries']+=len(got)
        # Scaled idempotence also off the allowed subspace.
        for b,l in mat0.items():
            v=defaultdict(Poly)
            for f,r in l.items():
                for q,r2 in mat0[f].items():v[q]+=r*r2
            assert all((u-D*l.get(q,0))%mod==0 for q,u in v.items()) and l.keys()<=v.keys()
    print('A23 and shorter version coincide on all clean inputs, elimination verified separately.',dict(num))
    assert tuple(num[k] for k in ('checked','legal','entries','unguarded illegal'))==(4096,322,1836,1221)
if __name__=='__main__':audit()
