"""Second derivation. No graph, path, parameter or output read from other programs.
Start with the unselected pair contacts. Keep trit powers as formal labels
in the Bloch wave operator. Use rational elimination directly for the gap.
"""
import budget
from fractions import Fraction as Q
from itertools import product
from collections import defaultdict, Counter
from functools import lru_cache
from math import prod

pm=(1,-1)
bare=list(product((0,*pm,'e'),(0,*pm,'f'),(0,*pm)))
unit=(0,0,0,0)
def atom(val,site,d=1):
    return tuple(d*val if i==site else 0 for i in range(4))
def bad(w,a,c,r):
    return {i for i in range(3) if w[i] in pm and w[i]!=(a,c,r)[i]}
# Resolve the contacts as substitutions on bare levels, in both directions.
changes=[]
for s in pm:
    changes.extend([({0:0},{0:s},atom(s,0)),({1:0},{1:s},atom(-s,2)),
                    ({2:0},{2:s},atom(s,3)),({1:'f',2:0},{1:0,2:s},None)])
    for t in pm:changes.append(({0:s,1:t},{0:'e',1:'f'},None))
changes.append(({0:0},{0:'e'},atom(-1,1)))
assert len(changes)==13
def legal_graph(a,c,r):
    states=[w for w in bare if not bad(w,a,c,r)]
    strong=[];weak=[]
    mins=[10,10,10]; nbad=0
    for word in bare:
        defects=bad(word,a,c,r)
        cnt=[0,0]
        for start,end,angle in changes:
            for init,dest,sgn in [(start,end,1),(end,start,-1)]:
                if defects.intersection(init) or any(word[i]!=v for i,v in init.items()):continue
                nxt=tuple(dest.get(i,x) for i,x in enumerate(word))
                if defects!=bad(nxt,a,c,r):continue
                cnt[int(angle is not None)]+=1
                if not defects:
                    i=states.index(word);j=states.index(nxt)
                    if angle is None:strong.append((j,i))
                    else:weak.append((j,i,tuple(sgn*v for v in angle)))
        if word==(0,0,0):continue
        penalty=10*(3-word.count(0))-5*cnt[0]-cnt[1]
        if defects:
            nbad+=1
            mins[0]=min(mins[0],penalty)
        else:
            mins[1]=min(mins[1],penalty+int(word.count(0)==2 and word[1]!='f'))
            mins[2]=min(mins[2],penalty)
    assert len(states)==18 and len(strong)==10 and len(weak)==54 and nbad==30
    assert mins[0]>0 and mins[1]>=2
    return states,strong,weak,mins
def vertex():
    return [0,1,2,3],[],[(i,j,atom(1,idx)) for idx,(a,b) in enumerate([(0,1),(0,2),(1,3),(2,3)]) for i,j in ((a,b),(b,a))]
def costs(ws,D=2):
    return [D*(3-w.count(0)) if isinstance(w,tuple) else D*int(w!=0) for w in ws]
# Pure Fraction Gaussian solves. Matrices all have strictly positive pivots.
@lru_cache(None)
def inverse(rows):
    n=len(rows)
    a=[list(map(Q,r))+[Q(i==j) for j in range(n)] for i,r in enumerate(rows)]
    for k in range(n):
        h=a[k][k];assert h>0
        a[k]=[v/h for v in a[k]]
        for j in range(n):
            if j!=k and a[j][k]:
                y=a[j][k]
                a[j]=[v-y*z for v,z in zip(a[j],a[k])]
    return [r[n:] for r in a]
def matrix(diag,st):
    A=[[Q(0)]*len(diag) for _ in diag]
    for i,t in enumerate(diag):A[i][i]=t
    for i,j in st:A[i][j]-=1
    return A
def inv_occ(H):
    return inverse(tuple(tuple(r[1:]) for r in H[1:]))
def act(M,x):return [sum(a*b for a,b in zip(row,x)) for row in M]
def bloch(states,st,weak,mod,D=2):
    R=inv_occ(matrix(costs(states,D),st))
    rows=[[(j+1,c) for j,c in enumerate(row) if c] for row in R]
    last={(0,unit):Q(1)}; hist=[last]
    energy=[]
    for n in range(1,5):
        source=defaultdict(Q)
        for (j,w),c in last.items():
            for a,b,step in weak:
                if b==j:
                    u=tuple((x+y)%mod for x,y in zip(w,step))
                    source[a,u]+=c
        energy.append({u:-c for (i,u),c in source.items() if not i and c})
        if n==4:break
        for order in range(1,n):
            for u,e in energy[order-1].items():
                assert u==unit
                for key,c in hist[n-order].items():source[key]+=c*e
        last=defaultdict(Q)
        for (i,u),a in source.items():
            if i and a:
                for j,b in rows[i-1]:last[j,u]+=a*b
        hist.append(last)
    assert not energy[0] and not energy[2]
    return energy[1],energy[3]
hist=Counter()
tot=0; signs=Counter()
for a,b,c in product(pm,repeat=3):
    states,st,weak,mins=legal_graph(a,c,a*b)
    hist[tuple(mins)]+=1
    h2,h4=bloch(states,st,weak,3)
    w=(a%3,1,-c%3,-(a*b)%3)
    u=tuple((-s)%3 for s in w)
    assert h2=={unit:-Q(13,6)}
    assert h4=={unit:Q(827,864)+Q(5,56),w:-Q(5,112),u:-Q(5,112)}
    for val in product(range(3),repeat=4):
        powers=[Q(0)]*3
        for z,m in h4.items():powers[sum(x*y for x,y in zip(val,z))%3]+=m
        assert powers[1]==powers[2]
        good=sum(x*y for x,y in zip(val,w))%3==0
        assert powers[0]-powers[1]==Q(827,864)+(not good)*Q(15,112)
        tot+=1;signs[good]+=1
print('bare words',len(bare)*8,'illegal',30*8,'minimum illegal, occupied, and unfixed row sums in fifths',hist)
print('Bloch columns through order four',tot,signs,h2,h4)
E=vertex()
e2,e4=bloch(*E,2)
for x in product(pm,repeat=4):
    assert e2=={unit:-1}
    assert sum(c*prod(g**n for g,n in zip(x,y)) for y,c in e4.items())==(1-prod(x))*Q(1,4)
print('electric returns, all 16 signs',e2,e4)
# Two disjoint centers, keeping all states up to height two in the
# scalar (correct charge and trit word) sector. No cross-fold formula.
P=(states,st,weak)
def combined(A,B,block,D=2):
    w,s,r=A; v,t,u=B
    def ht(x):return 3-x.count(0) if isinstance(x,tuple) else (x+1)//2
    vis=[(i,j) for i in range(len(w)) for j in range(len(v))
         if ht(w[i])+ht(v[j])<=2 and not(block and i and j)]
    pos=dict((q,i) for i,q in enumerate(vis))
    left,right=costs(w,D),costs(v,D)
    prices=[left[i]+right[j] for i,j in vis]
    f=[];g=[]
    for k,(i,j) in enumerate(vis):
        for side,src,step,dest in [(0,i,s,f),(1,j,t,f),(0,i,r,g),(1,j,u,g)]:
            for z in step:
                if src==z[1]:
                    a=(z[0],j) if side==0 else (i,z[0])
                    if a in pos:dest.append((pos[a],k))
    R=inv_occ(matrix(prices,f))
    last=[Q(1)]+[Q(0)]*(len(vis)-1); energies=[]
    previous=[last]
    for n in range(1,5):
        src=[Q(0)]*len(vis)
        for i,j in g:src[i]+=last[j]
        energies.append(-src[0])
        for j in range(1,n):
            src=[x+energies[j-1]*y for x,y in zip(src,previous[n-j])]
        last=[Q(0)]+act(R,src[1:])
        previous.append(last)
    assert not energies[0] and not energies[2]
    return energies[-1]
pairs=[]
for a,b in [(P,P),(P,E),(E,E)]:
    pairs.append((combined(a,b,False),combined(a,b,True)))
diff=[y-x for x,y in pairs]
assert diff==[Q(611,108),Q(43,18),1]
assert [a for a,b in pairs]==[Q(827,432),Q(827,864),0]
bulk=Q(827,864)+sum(n*m for n,m in zip((2,4,2),diff))
assert bulk==Q(20587,864)
print('unblocked/blocked, WW WG GG',pairs,'bulk',bulk,bulk-2)
# Recompute the tilted kernel and the amplitude caps without symbolic inversion.
def tilted(graph,theta,D=2,x=Q(1,5)):
    words,st,weak=graph
    H=matrix(costs(words,D),st)
    for i,j,z in weak:H[i][j]-=x
    for i in range(1,len(H)):H[i][i]-=theta
    M=inv_occ(H)
    assert all(y>=0 for row in M for y in row)
    vec=[-r[0] for r in H[1:]]
    powers=[vec]
    for _ in range(3):powers.append(act(M,powers[-1]))
    ans=[sum(x*y for x,y in zip(vec,b))*(1+(i==2)) for i,b in enumerate(powers[1:])]
    return ans,dict(zip(words[1:],powers[1]))
(A,u),(B,v)=[tilted(q,0) for q in (P,E)]
(A1,_),(B1,_)=[tilted(q,Q(1,40)) for q in (P,E)]
for n,m,d in [(5,4,10),(4,5,9),(4,1,9)]:
    assert n*A[0]+m*B[0]<Q(5,8)
    for i in [0,1]:
        assert 10*n*(A1[i]+A1[i+1])+9*m*(B1[i]+B1[i+1]) < d*Q(99,100)
vac=Q(1,1)/(1+A[1])**8/(1+B[1])**6
assert vac>Q(11,20) and A[1]>B[1]
# Upper bound using only the four rows touched by a conversion.
exc=6*5**4*sum(u[(-1,-1,i)]*u[('e','f',i)] for i in [0,1])
# In last trit test a=c=-1, ab=1.
assert exc<Q(21,40)
print('kernel continuation < 99/100, shift < 5/8, empty > 11/20 and upper gap < 21/40 in its units')
# Dirichlet minimization by solving Kirchhoff's equations with unit terminal drop.
def current(edges):
    nodes=sorted({u for a,b,g in edges for u in (a,b)}-{'in','out'})
    L=[[Q(0) for _ in nodes] for _ in nodes];v=[Q(0)]*len(nodes)
    for a,b,g in edges:
        for j,h in [(a,b),(b,a)]:
            if j in nodes:
                i=nodes.index(j)
                L[i][i]+=g
                if h in nodes:L[i][nodes.index(h)]-=g
                elif h=='in':v[i]+=g
    x=act(inverse(tuple(tuple(row) for row in L)),v)
    val=dict(zip(nodes,x),**{'in':1,'out':0})
    I=sum(g*(val[a]-val[b])**2 for a,b,g in edges)
    assert I==sum(g*(1-val[b if a=='in' else a]) for a,b,g in edges if 'in' in (a,b))
    return I
# Use the physical single- and double-excitation matrices, with the cut as
# a list of literal occupied states. Use the incident positive source only.
p_s,p_st,p_w=P
def layers(k):
    y={p_s[0]:1}
    for j in [2,1]:
        keys=[i for i,w in enumerate(p_s) if w.count(0)==j]
        D=[[Q(5,8)+2*(3-j) if a==b else 0 for b in keys] for a in keys]
        for a,b in p_st:
            if a in keys:
                D[keys.index(a)][keys.index(b)]-=k if p_s[a][0]!=p_s[b][0] else 1
        rhs=[sum(y.get(p_s[b],0) for a,b,_ in p_w if a==i) for i in keys]
        y.update(dict(zip((p_s[i] for i in keys),act(inverse(tuple(tuple(row) for row in D)),rhs))))
    return {''.join(str(i) if isinstance(i,str) else {0:'0',-1:'s',1:'r'}[i] for i in w):q for w,q in y.items()}
for k,threshold in [(1,Q(1,100)),(Q(1,2),Q(1,125)),(0,Q(4,625))]:
    y=layers(k)
    net=[('in','s00',25*y['s00']),('in','0s0',25*y['0s0']),
         ('out','00r',25*y['00r']),('out','e00',25*y['e00'])]
    for i,j in [('s00','ss0'),('0s0','ss0'),('ss0','ef0'),('ef0','e0r'),('e0r','00r'),('e0r','e00')]:
        net.append((i,j,y[i]*y[j]))
    assert current(net)>threshold
    print('collision lower factor',k,'conductance with common prefactor removed',current(net))
den=2+Q(5,8)
gcur=current([('in','a',25/den),('a','z',2/den**3),('z','b',2/den**3),('b','out',25/den)])
assert gcur>Q(1,20)
var=Q(40,160*625)
assert var==Q(1,50**2) and vac*(1-var)>Q(37,50)**2 and Q(36,50)**2>Q(1,2)
print('charge conductance',gcur,'variance',var)
# Derive shared trits from the four corners, checking the exponent and
# gauge transformations at fixed signs, with only integer powers.
def corners(p):
    x,y=p
    return [p,(x+1,y),(x+1,y+1),(x,y+1)]
def edges(p):
    z=corners(p)
    return [(z[0],z[1]),(z[0],z[3]),(z[1],z[2]),(z[3],z[2])]
def word(p,s):
    a,b,c,d=(s[i] for i in edges(p))
    return dict(zip(corners(p),[(a,0),(0,1),(-c,0),(0,-a*b)]))
o=(0,0)
checks=0
for p in [(0,1),(1,0),(1,1),(-1,1)]:
    patch=sorted(set(edges(o)+edges(p)))
    for sign in product(pm,repeat=len(patch)):
        S=dict(zip(patch,sign))
        A=word(o,S);B=word(p,S)
        nu=sum(A[i][0]*B[i][1]-A[i][1]*B[i][0] for i in A if i in B)
        assert (nu%3!=0)==(p==(0,1) and prod(S[i] for i in edges(o))<0)
        for v in corners(o):
            C=word(o,{e:(-s if v in e else s) for e,s in S.items()})
            assert all(tuple(t*(-1 if i==v else 1)*(-1 if v==(1,0) else 1) for t in A[i])==C[i] for i in A)
        checks+=1
# Torus orbits as permutations. Check all face labels by multiplying
# actual permutations of the three colors, independently of affine group code.
from itertools import permutations
perm=list(permutations(range(3)))
def mult(t,s):return tuple(t[i] for i in s)
def inv(t):return tuple(t.index(i) for i in range(3))
def conj(g,t):return mult(g,mult(t,inv(g)))
orb={min((conj(t,u),conj(t,v)) for t in perm) for u,v in product(perm,repeat=2) if mult(u,v)==mult(v,u)}
assert len(orb)==8
res=Counter()
for signs in product(pm,repeat=8):
    out=signs[:4];end=signs[4:]
    a,c,d,b=[end[i]*out[(i+1)%4] for i in range(4)]
    for u in product(range(3),repeat=4):
        hol=(0,1,2)
        for i in range(4):
            tr=u[i] if i<2 else -u[i]
            step=tuple(out[i]*(tr+end[i]*j)%3 for j in range(3))
            hol=mult(hol,step)
        assert (hol==(0,1,2))==(a*b*c*d==1 and (a*u[0]+u[1]-c*u[2]-a*b*u[3])%3==0)
        res[hol]+=1
assert all(res[t]==3456 for t in perm)
print('neighbor sign patches',checks,'holonomies',sum(res.values()),'torus orbits',len(orb))
print("C366-368 checks passed")
# Coherent selection: rebuild the physical level set and superpose the
# two exchange amplitudes, including the line that vanishes.
def coherent(a,b,c):
    states=list(product((0,a,'e'),(0,c,'f'),(0,1,-1,'h')))
    w=[];s=[]
    for i,(l,n,z) in enumerate(states):
        arrows=[]
        if l==0:arrows += [((a,n,z),atom(a,0)),(('e',n,z),atom(-1,1))]
        if n==0:arrows += [((l,c,z),atom(-c,2))]
        if z==0:arrows += [((l,n,j),atom(j,3)) for j in pm]
        if l==a and n==c:arrows += [(('e','f',z),None)]
        if n=='f' and z==0:arrows += [((l,0,'h'),None)]
        if z in pm:
            strength=Q(1,2)+Q(1,2)*a*b*z
            assert strength in [0,1]
            if strength:arrows.append(((l,n,'h'),None))
        for nxt,ang in arrows:
            j=states.index(nxt)
            if ang is None:s.extend([(i,j),(j,i)])
            else:w.extend([(j,i,ang),(i,j,tuple(-k for k in ang))])
    assert len(states)==36 and len(w)==108 and len(s)==32
    return states,s,w
for a,b,c in product(pm,repeat=3):
    T=coherent(a,b,c)
    s2,s4=bloch(*T,3,D=3)
    assert s2=={unit:-Q(12,7)}
    assert s4=={unit:Q(170453,449442)+Q(272,74907),
         (a%3,1,-c%3,-(a*b)%3):-Q(136,74907),(-a%3,2,c%3,a*b%3):-Q(136,74907)}
    for i,p in enumerate(T[0]):
        if i:
            strength=12*(3-p.count(0))-4*sum(j==i for j,k in T[1])-sum(j==i and k!=0 for j,k,z in T[2])
            assert strength>=1
assert bloch(*E,2,D=3)==({unit:-Q(2,3)},{unit:Q(2,27),(1,1,1,1):-Q(2,27)})
print('C370 coherent selection all eight frames',s2,s4)
pairs370=[(combined(a,b,False,3),combined(a,b,True,3))
          for a,b in [(T,T),(T,E),(E,E)]]
assert [p[0] for p in pairs370]==[Q(170453,224721),Q(170453,449442),0]
bulk370=Q(170453,449442)+sum(n*(hi-lo) for n,(lo,hi) in zip([2,4,2],pairs370))
assert bulk370==Q(183372997,22022658)
print('C370 independent adjacent pairs, common bulk',pairs370,bulk370)
A,u=tilted(T,0,3,Q(1,4));B,v=tilted(E,0,3,Q(1,4))
A1,_=tilted(T,Q(1,40),3,Q(1,4));B1,_=tilted(E,Q(1,40),3,Q(1,4))
for n,m,d in [(5,4,10),(4,5,9)]:
    assert n*A[0]+m*B[0]<Q(3,4)
    for i in [0,1]:
        assert 10*n*(A1[i]+A1[i+1])+9*m*(B1[i]+B1[i+1]) < d*Q(99,100)
assert (1+A[1])**8*(1+B[1])**6<Q(50,33)
# z labels +1, -1 are both driven, only +1 is active at the last sign choice.
U,st,moves=T
sol={0:1}
for nzero in [2,1]:
    ids=[i for i,q in enumerate(U) if q.count(0)==nzero]
    rhs=tuple(sum(sol.get(j,0) for i,j,m in moves if i==k) for k in ids)
    sm=tuple(tuple(3*(3-nzero)+Q(3,4) if i==j else -int((i,j) in st) for j in ids) for i in ids)
    sol.update(zip(ids,act(inverse(sm),rhs)))
names=['s00','0s0','00r','e00','ss0','ef0','e0h','e0r']
seq=[(-1,0,0),(0,-1,0),(0,0,1),('e',0,0),(-1,-1,0),('e','f',0),('e',0,'h'),('e',0,1)]
cap={k:sol[U.index(word)] for k,word in zip(names,seq)}
net=[('in' if i<2 else 'out',names[i],16*cap[names[i]]) for i in range(4)]
for i,j in [(0,4),(1,4),(4,5),(5,6),(6,7),(7,2),(7,3)]:
    net.append((names[i],names[j],cap[names[i]]*cap[names[j]]))
assert current(net)>Q(1,3000)
print('C370 Kirchhoff bound',current(net))
# Independent trace of leakage: pin the two branch amplitudes to +1 and
# eliminate f. The two inverse responses differ by 4/(4+3V).
for V in [0,1,2,3,10,100]:
    M=inverse(((2,-1,-1),(-1,2,0),(-1,0,2+V)))
    assert M[1][2]==Q(1,4+3*V)
# A separate support check. Take both maximal arrangements of undriven
# levels. Record which subsets of the locally switchable bonds are possible
# by directly computing the connected components of the single-ion graph.
for n in [(3,3,1),(3,2,2)]:
    for removed in (-1,0,1,2):
        sizes=[(n[i]-(removed==i),3-(removed==i)) for i in range(3)]
        bonds=[(i,a,b) for i,(u,t) in enumerate(sizes)
               for a in range(t) for b in range(a+1,t) if b>=u]
        good=[]
        for k in range(1<<len(bonds)):
            comp={(i,a):a for i,(u,t) in enumerate(sizes) for a in range(t)}
            for j,(i,a,b) in enumerate(bonds):
                if k>>j&1:
                    old,new=comp[i,a],comp[i,b]
                    for m in range(sizes[i][1]):
                        if comp[i,m]==old:comp[i,m]=new
            if all(len({comp[i,a] for a in range(u)})==u for i,(u,t) in enumerate(sizes)):
                good.append(k)
        def avoid(good,needed):
            if not needed:return [()]
            return [(k,)+v for k in good for v in avoid([h for h in good if h>k and h&k not in [h,k]],needed-1)]
        if removed<0:assert not avoid(good,8)
        else:
            patterns=avoid(good,4)
            if patterns:
                assert n==(3,2,2) and removed==0
                assert {tuple(x.bit_count() for x in t) for t in patterns}=={(1,)*4,(2,)*4}
# Directly check product parities of any pair of full-support four-letter
# choices on six ports that coincide on exactly the two shared ports.
from itertools import combinations
nchecks=0
for z in [0,2,3]:
    for sig in pm:
        ports=[(1,-1),(z,sig)]+[(i,j) for i in [0,2,3] for j in pm if i!=z]
        selections=[set(ids) for ids in combinations(range(6),4) if len({ports[q][0] for q in ids})==4]
        for a,b in product(selections,repeat=2):
            if len(a&b)==2:
                assert prod(ports[j][1] for j in a)==prod(ports[j][1] for j in b)
                nchecks+=1
        for i,j in product(range(6),repeat=2):
            remaining=[q for q in range(6) if q not in [i,j]]
            for p in remaining:
                def violates(q):
                    e=[0]*4
                    for point,sg in zip([i,q,j,p],[1,1,-1,-1]):
                        k,l=ports[point];e[k]+=sg*l
                    return 0<sum(v%3!=0 for v in e)<4
                assert any(violates(q) for q in remaining)
print('two-selector bound, parity pair checks',nchecks,'and single-switch checks passed')
print('independent verification passed')
