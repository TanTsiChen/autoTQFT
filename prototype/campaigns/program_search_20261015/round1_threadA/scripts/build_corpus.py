#!/usr/bin/env python
"""Build exact, labelled examples. Run from the repository root in <local-python-env>."""
from pathlib import Path
from collections import Counter
from itertools import product
from math import gcd, lcm
import json
import sympy as s
from exact import Cyclo, su2, su3

OUT=Path('results'); OUT.mkdir(exist_ok=True)
CATS=[]; OPS=[]

def dump(name,data):
    (OUT/name).write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')

def add_cat(name,kind,dims,D,gsd=None,**kw):
    rec=dict(name=name,evidence='realized category; standard construction, F/R not reconstructed',
             kind=kind,rank=len(dims),dimensions=list(map(str,dims)),FPdim=str(D),**kw)
    if gsd is not None: rec['gsd']=list(map(int,gsd))
    CATS.append(rec);return rec

def algebraic_cat(name,kind,F,dims,spins,D,gsd,**kw):
    return add_cat(name,kind,[F.text(d) for d in dims],F.text(D),gsd,
        cyclotomic_order=F.n,root_embedding='z=exp(2*pi*i/n)',
        twists=[F.text(t) for t in spins],**kw)

def gsd_rational(dsq,genus_max=6):
    dsq=list(map(s.Rational,dsq));D=sum(dsq)
    out=[D**(g-1)*sum(d**(1-g) for d in dsq) for g in range(1,genus_max+1)]
    assert all(v.q==1 for v in out),out
    return list(map(int,out))

def add_op(name,parent,child,a,rM,rL,Dp,Dl,gp,gl,**kw):
    OPS.append(dict(name=name,parent=parent,child=child,algebra_dimension=str(a),
        parent_rank=int(gp[0]),local_rank=rL,module_rank=rM,
        confined_rank=None if rM is None else rM-rL,
        parent_FPdim=str(Dp),local_FPdim=str(Dl),
        parent_gsd=list(map(int,gp)),local_gsd=list(map(int,gl)),
        evidence='realized condensation; recorded standard algebra/branching',**kw))

S2={}
for k in range(1,33):
    F,ds,ts,D,gsd=su2(k,6);S2[k]=(F,ds,ts,D,gsd)
    algebraic_cat(f'SU(2)_{k}','unitary modular',F,ds,ts,D,gsd,
        weakly_integral=k in (1,2,4),source='WZW SU(2); Kac-Peterson',
        ADE_A_type=dict(algebra_labels=[0],algebra_dimension=1,module_rank=k+1,local_rank=k+1))
    if k%2:
        ix=list(range(0,k+1,2));Dr=sum((ds[i]**2 for i in ix),F.K.zero)
        zr=[F.integer(Dr**(g-1)*sum((ds[i]**(2-2*g) for i in ix),F.K.zero)) for g in range(1,7)]
        algebraic_cat(f'SO(3)_{k}','unitary modular, even SU(2) subcategory at odd level',
                       F,[ds[i] for i in ix],[ts[i] for i in ix],Dr,zr,
                       weakly_integral=k==1,source='Even-label subcategory of SU(2)')
    if k%4==0:
        m=k//4;a=F.K.convert(2)
        local=[ds[j] for j in range(0,k//2,2)]+[ds[k//2]/2]*2
        confined=[ds[j] for j in range(1,k//2,2)]
        Dl=D/4
        assert sum((v*v for v in local),F.K.zero)==Dl
        assert sum((v*v for v in local+confined),F.K.zero)==D/2
        gl=[F.integer(Dl**(g-1)*sum((v**(2-2*g) for v in local),F.K.zero)) for g in range(1,7)]
        add_op(f'SU2_D_{k}',f'SU(2)_{k}',f'D-type local SU(2)_{k}',2,2*m+2,m+2,
               F.text(D),F.text(Dl),gsd,gl,algebra_labels=[0,k],
               local_dimensions=[F.text(v) for v in local],
               confined_dimensions=[F.text(v) for v in confined],
               source='ADE: type D at k divisible by 4')

for k,blocks,rM in [(10,[[0,6],[3,7],[4,10]],6),
                    (28,[[0,10,18,28],[6,12,16,22]],8)]:
    F,ds,ts,D,gp=S2[k];a=sum((ds[i] for i in blocks[0]),F.K.zero)
    dl=[sum((ds[i] for i in b),F.K.zero)/a for b in blocks]
    assert all(all(ts[i]==ts[b[0]] for i in b) for b in blocks)
    Dl=D/a**2;assert sum((v*v for v in dl),F.K.zero)==Dl
    gl=[F.integer(Dl**(g-1)*sum((v**(2-2*g) for v in dl),F.K.zero)) for g in range(1,7)]
    t=ds[1]
    if k==10:
        modules=[F.K.one,t,t*t-1,t,F.K.one,(t*t-1)/t]
        local_indices=[0,4,5]
    else:
        v=t**4-3*t*t+1
        modules=[v/(t*t-1),t*v/(t*t-1),v,t**3-2*t,t*t-1,t,F.K.one,v/t]
        local_indices=[6,0]
    assert sum((v*v for v in modules),F.K.zero)==D/a
    assert sorted(F.text(modules[i]) for i in local_indices)==sorted(F.text(v) for v in dl)
    add_op(f'SU2_E{rM}',f'SU(2)_{k}','Ising (Spin(5)_1)' if k==10 else 'Fibonacci (G2_1)',
        F.text(a),rM,len(dl),F.text(D),F.text(Dl),gp,gl,branching_blocks=blocks,
        local_dimensions=[F.text(v) for v in dl],
        confined_dimensions=[F.text(v) for i,v in enumerate(modules) if i not in local_indices],
        source='ADE connected étale E6/E8; E7 is not a new commutative extension')

for k in [1,2,3,4,5,6,7,8,9,10,12]:
    F,labels,ds,ts,D,gp=su3(k,6)
    algebraic_cat(f'SU(3)_{k}','unitary modular',F,ds,ts,D,gp,
        weakly_integral=k in (1,3),source='WZW SU(3); quantum Weyl dimension')
    if k%3==0:
        seen=set();local=[];confined=[];blocks=[]
        for a,b in labels:
            if (a,b) in seen:continue
            orbit={(a,b),(k-a-b,a),(b,k-a-b)};seen|=orbit
            inds=sorted(labels.index(l) for l in orbit)
            sector=local if (a-b)%3==0 else confined
            if len(orbit)==1:
                sector.extend([ds[inds[0]]/3]*3);blocks.extend([inds]*3)
            else:
                sector.append(ds[inds[0]]);blocks.append(inds)
        Dl=D/9
        assert sum((v*v for v in local),F.K.zero)==Dl
        assert sum((v*v for v in local+confined),F.K.zero)==D/3
        gl=[F.integer(Dl**(g-1)*sum((v**(2-2*g) for v in local),F.K.zero)) for g in range(1,7)]
        add_op(f'SU3_Z3_{k}',f'SU(3)_{k}',f'SU(3)_{k}/Z3',3,len(local)+len(confined),len(local),
               F.text(D),F.text(Dl),gp,gl,local_dimensions=[F.text(v) for v in local],
               confined_dimensions=[F.text(v) for v in confined],source='Bosonic simple-current extension')
    if k in (5,9):
        if k==5:
            blocks=[[(0,0),(2,2)],[(0,2),(3,2)],[(2,0),(2,3)],
                    [(2,1),(0,5)],[(1,2),(5,0)],[(3,0),(0,3)]]
        else:
            blocks=[[(0,0),(9,0),(0,9),(4,1),(1,4),(4,4)],
                    [(2,2),(2,5),(5,2)],[(2,2),(2,5),(5,2)]]
        ix=[[labels.index(l) for l in b] for b in blocks]
        a=sum((ds[i] for i in ix[0]),F.K.zero)
        dl=[sum((ds[i] for i in b),F.K.zero)/a for b in ix]
        assert all(v==F.K.one for v in dl)
        assert all(all(ts[i]==ts[b[0]] for i in b) for b in ix)
        Dl=D/a**2;assert Dl==F.K.convert(len(dl))
        gl=[len(dl)**g for g in range(1,7)]
        add_op(f'SU3_embedding_{k}',f'SU(3)_{k}','SU(6)_1' if k==5 else 'E6_1',
            F.text(a),12,len(dl),F.text(D),str(len(dl)),gp,gl,
            branching_blocks=blocks,local_dimensions=['1']*len(dl),
            confined_dimensions=None,source='Conformal embedding SU(3)_5 ⊂ SU(6)_1 or SU(3)_9 ⊂ E6_1',
            limitation='Full confined dimensions not reconstructed; module rank is trace(bb^t)=12')

# Fibonacci and its nonunitary Galois conjugate, in a common cyclotomic field.
F,ds,ts,D,gp=S2[3];ix=[0,2];df=[ds[i] for i in ix];tf=[ts[i] for i in ix];Df=sum((v*v for v in df),F.K.zero)
zf=[F.integer(Df**(g-1)*sum((v**(2-2*g) for v in df),F.K.zero)) for g in range(1,7)]
algebraic_cat('Fibonacci','unitary modular',F,df,tf,Df,zf,weakly_integral=False,source='SO(3)_3')
yl_d=[F.galois(v,3) for v in df];yl_t=[F.galois(v,3) for v in tf];yl_D=F.galois(Df,3)
add_cat('Yang-Lee','nonunitary modular Galois conjugate', ['1','(1+sqrt(5))/2'],F.text(Df),zf,
    categorical_dimensions=[F.text(v) for v in yl_d],categorical_global_dimension=F.text(yl_D),
    twists=[F.text(v) for v in yl_t],cyclotomic_order=F.n,weakly_integral=False,
    source='Galois z -> z^3 applied to Fibonacci',
    limitation='FP dimensions stay positive; categorical dimensions are Galois conjugated')
fib20=[]
for n in range(1,5):
    tau=sum((d*d*t**n for d,t in zip(df,tf)),F.K.zero)
    assert tau!=F.K.zero
    # xi_n^20=1 iff tau_n^20=(tau_n*bar(tau_n))^10, without choosing a square root.
    assert tau**20==(tau*F.conjugate(tau))**10
    fib20.append(dict(n=n,tau=F.text(tau),phase_20_is_one=True))
dump('fibonacci_higher_charges.json',dict(order=5,tests=fib20,
    no_boundary_source='DMNO property-S categories: Fibonacci has infinite Witt order',
    status='exact phase checks plus cited categorical theorem; not an F/R boundary search'))

# Ising modular structures, including the familiar zesting family of twists.
F=Cyclo(16)
for nu in range(1,16,2):
    add_cat(f'Ising_nu{nu}','unitary modular', ['1','1','sqrt(2)'],4,gsd_rational([1,1,2]),
        weakly_integral=True,twist_exponents=[0,8,nu],cyclotomic_order=16,
        source='Eight Ising braided classes; twists parameterized by odd nu',
        operation='zesting / change of Ising modular structure')

# Odd metaplectic categories: SO(N)_2, with the electric Z2 condensation.
for N in list(range(3,32,2))+[49,81,101,257]:
    sq=[1,1]+[4]*((N-1)//2)+[N,N];gp=gsd_rational(sq)
    add_cat(f'SO({N})_2','unitary modular', ['1','1']+['2']*((N-1)//2)+[f'sqrt({N})']*2,
        4*N,gp,weakly_integral=True,integral=s.integer_nthroot(N,2)[1],
        source='Odd metaplectic WZW category; inversion Z2 gauging of cyclic metric group',
        twists_description='1,1; exp(pi*i*j*(N-j)/N); ±exp(pi*i*(N-1)/8)')
    add_op(f'metaplectic_{N}',f'SO({N})_2',f'pointed Z_{N}',2,N+1,N,4*N,N,gp,
        [N**g for g in range(1,7)],local_dimensions=['1']*N,
        confined_dimensions=[f'sqrt({N})'],algebra_labels=['1','Z'],source='Inverse Z2 gauging')

# Small finite groups, exact standard character degree / centralizer tables.
GROUPS={
 'S3':(6,[1,1,2],[(1,[1,1,2],[0,0,0]),(3,[1,1],[0,s.Rational(1,2)]),(2,[1]*3,[s.Rational(j,3) for j in range(3)])]),
 'A4':(12,[1,1,1,3],[(1,[1,1,1,3],[0]*4),(3,[1]*4,[0,0,s.Rational(1,2),s.Rational(1,2)])]+[(4,[1]*3,[s.Rational(j,3) for j in range(3)])]*2),
 'S4':(24,[1,1,2,3,3],[(1,[1,1,2,3,3],[0]*5),(6,[1]*4,[0,0,s.Rational(1,2),s.Rational(1,2)]),
       (3,[1,1,1,1,2],[0,0,0,0,s.Rational(1,2)]),(8,[1]*3,[s.Rational(j,3) for j in range(3)]),
       (6,[1]*4,[s.Rational(j,4) for j in range(4)])]),
 'A5':(60,[1,3,3,4,5],[(1,[1,3,3,4,5],[0]*5),(15,[1]*4,[0,0,s.Rational(1,2),s.Rational(1,2)]),
       (20,[1]*3,[s.Rational(j,3) for j in range(3)])]+[(12,[1]*5,[s.Rational(j,5) for j in range(5)])]*2),
 'D8':(8,[1,1,1,1,2],[(1,[1,1,1,1,2],[0]*5),(1,[1,1,1,1,2],[0,0,0,0,s.Rational(1,2)]),
       (2,[1]*4,[s.Rational(j,4) for j in range(4)])]+[(2,[1]*4,[0,0,s.Rational(1,2),s.Rational(1,2)])]*2),
 'Q8':(8,[1,1,1,1,2],[(1,[1,1,1,1,2],[0]*5),(1,[1,1,1,1,2],[0,0,0,0,s.Rational(1,2)])]+
       [(2,[1]*4,[s.Rational(j,4) for j in range(4)])]*3)
}
for n in list(range(2,10))+[11,13]:
    GROUPS[f'C{n}']=(n,[1]*n,[(1,[1]*n,[s.Rational(a*j,n)%1 for j in range(n)]) for a in range(n)])
for n in [5,7,9,11,13]:
    ir=[1,1]+[2]*((n-1)//2)
    GROUPS[f'D{2*n}']=(2*n,ir,[(1,ir,[0]*len(ir))]+
        [(2,[1]*n,[s.Rational(a*j,n)%1 for j in range(n)]) for a in range(1,(n+1)//2)]+
        [(n,[1,1],[0,s.Rational(1,2)])])
GROUP_DATA={}
for name,(order,ir,classes) in GROUPS.items():
    assert sum(d*d for d in ir)==order
    dims=[];tw=[]
    for size,cs,sp in classes:
        assert sum(d*d for d in cs)*size==order
        assert len(cs)==len(sp)
        dims.extend(size*d for d in cs);tw.extend(sp)
    assert sum(d*d for d in dims)==order**2
    gp=gsd_rational([d*d for d in dims]);GROUP_DATA[name]=(order,ir,dims,gp)
    add_cat(f'Rep({name})','symmetric fusion',ir,order,source='Ordinary representation category',weakly_integral=True)
    add_cat(f'Vec_{name}','pointed fusion',[1]*order,order,source='Trivial associator graded vector spaces',weakly_integral=True)
    add_cat(f'D({name})','unitary modular',dims,order**2,gp,
        weakly_integral=True,twist_angles=list(map(str,tw)),
        source='Drinfeld centre of Vec_G; simples (conjugacy class, centralizer irrep)',
        bosons=sum(t%1==0 for t in tw),character_degrees=ir)
    add_op(f'D_{name}_electric',f'D({name})','Vec',order,order,1,order**2,1,gp,[1]*6,
        algebra_multiplicities=ir,algebra_simple_dimensions=ir,
        local_dimensions=['1'],confined_dimensions=['1']*(order-1),source='Canonical electric Lagrangian; module category Vec_G')
    add_op(f'D_{name}_magnetic',f'D({name})','Vec',order,len(ir),1,order**2,1,gp,[1]*6,
        algebra_multiplicities=[1]*len(classes),algebra_simple_dimensions=[c[0] for c in classes],
        local_dimensions=['1'],confined_dimensions=list(map(str,ir[1:])),source='Magnetic Lagrangian; module category Rep(G)')
    assert sum(c[0] for c in classes)==order

# Subgroup electric condensations D(G) -> D(H).
for G,H in [('S3','C2'),('S3','C3'),('A4','C3'),('A4','C2'),('S4','S3'),('S4','A4'),
            ('S4','D8'),('A5','A4'),('A5','C5'),('A5','C3'),('D14','C7'),('D26','C13')]:
    og,ir,dg,gp=GROUP_DATA[G];oh,_,dh,gl=GROUP_DATA[H]
    # Only local data are reconstructed here; total module rank deliberately absent.
    add_op(f'subgroup_{G}_{H}',f'D({G})',f'D({H})',og//oh,None,len(dh),og**2,oh**2,gp,gl,
        source='Connected étale Fun(G/H) inside Rep(G) ⊂ D(G)',
        limitation='Total/ confined module ranks not reconstructed for these subgroup cases')

# Twisted cyclic doubles and their actual 3-cocycle checks.
cocycles=[]
for n in range(2,7):
    for p in range(n):
        def w(a,b,c):return p*a*((b+c)//n)%n
        checked=0
        for a,b,c,d in product(range(n),repeat=4):
            assert (w(b,c,d)+w(a,(b+c)%n,d)+w(a,b,c)-w((a+b)%n,c,d)-w(a,b,(c+d)%n))%n==0
            checked+=1
        F=Cyclo(n*n);tw=[F.root(p*a*a+n*a*b) for a,b in product(range(n),repeat=2)]
        assert sum(tw,F.K.zero)==F.K.convert(n)
        cocycles.append(dict(n=n,p=p,pentagon_checks=checked,
            cyclic_coboundary_obstruction=sum(w(1,j,1) for j in range(n))%n,
            twists=[F.text(t) for t in tw],cyclotomic_order=n*n))
        add_cat(f'Vec_C{n}_omega{p}','pointed fusion',[1]*n,n,
                source='omega(a,b,c)=exp(2*pi*i*p*a*floor((b+c)/n)/n)',weakly_integral=True)
        add_cat(f'Domega(C{n},{p})','unitary modular',[1]*(n*n),n*n,[n**(2*g) for g in range(1,7)],
                twists=[F.text(t) for t in tw],cyclotomic_order=n*n,weakly_integral=True,
                source='Twisted double of cyclic group; exact cocycle checked')
        add_op(f'twisted_electric_{n}_{p}',f'Domega(C{n},{p})','Vec',n,n,1,n*n,1,
               [n**(2*g) for g in range(1,7)],[1]*6,source='Canonical Lagrangian, boundary Vec_Cn^omega',
               local_dimensions=['1'],confined_dimensions=['1']*(n-1))
dump('cyclic_cocycles.json',cocycles)

for n in [2,3,4,5,8,9]:
    add_cat(f'TY(C{n})','unitary fusion',[1]*n+[f'sqrt({n})'],2*n,weakly_integral=True,
            source='Tambara-Yamagami with chi(a,b)=exp(2*pi*i*ab/n), tau=+1/sqrt(n)',
            limitation='Fusion dimensions and standard existence; no braiding claimed')
add_cat('Haagerup H3','unitary fusion',['1']*3+['(3+sqrt(13))/2']*3,'(39+9*sqrt(13))/2',
        weakly_integral=False,source='Realized Haagerup-Izumi Z3 category',
        limitation='Fusion/dimension control only; no modular data reconstructed')
add_cat('near-group Z3+3 control','unitary fusion',['1']*3+['(3+sqrt(21))/2'],
        '(21+3*sqrt(21))/2',weakly_integral=False,source='Known near-group control, not a research focus')

# Diagonal condensation and products: exactly computed from existing modular entries.
base=[c for c in CATS if c['name'] in ['Fibonacci','Yang-Lee','Ising_nu1','SU(2)_4','SU(3)_3','D(S3)']]
for c in base:
    r=c['rank'];D=c['FPdim'];gp=[v*v for v in c['gsd']]
    add_op('diagonal_'+c['name'],c['name']+' x reverse', 'Vec', D,r,1,f'({D})^2',1,gp,[1]*6,
        algebra_multiplicities=[1]*r,source='Canonical diagonal Lagrangian in C ⊠ C^rev',
        limitation='Yang-Lee case is categorical, not a unitary physical condensation' if c['name']=='Yang-Lee' else '')
for first,second in [('SU2_D_4','metaplectic_17'),('SU2_E6','SU3_embedding_5'),('metaplectic_9','metaplectic_31')]:
    a=next(o for o in OPS if o['name']==first);b=next(o for o in OPS if o['name']==second)
    add_op('product_'+first+'_'+second,a['parent']+' x '+b['parent'],a['child']+' x '+b['child'],
        f"({a['algebra_dimension']})*({b['algebra_dimension']})",a['module_rank']*b['module_rank'],
        a['local_rank']*b['local_rank'],f"({a['parent_FPdim']})*({b['parent_FPdim']})",
        f"({a['local_FPdim']})*({b['local_FPdim']})",[x*y for x,y in zip(a['parent_gsd'],b['parent_gsd'])],
        [x*y for x,y in zip(a['local_gsd'],b['local_gsd'])],source='Deligne product of independently realized condensations')
    OPS[-1]['factor_operations']=[first,second]
    OPS[-1]['dimension_interpretation']='Each parenthesized cyclotomic factor is in its own source field; resolve via factor_operations.'

dump('categories.json',CATS);dump('condensations.json',OPS)
dump('corpus_metadata.json',dict(categories=len(CATS),condensations=len(OPS),
    arithmetic='Exact rationals and quotient Q[z]/Phi_n, with z interpreted as exp(2*pi*i/n)',
    limitations=['No complete F/R reconstruction except explicit pointed cocycle pentagons',
                 'Standard WZW/centre/extension existence is cited, not reproved',
                 'Some confined dimensions and subgroup module ranks are explicitly unavailable',
                 'Quantum dimensions alone are not a new category certificate']))
print(f'Wrote {len(CATS)} category records and {len(OPS)} condensation records.')
