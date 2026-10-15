"""Diagonal Z2 algebras in products; stabilizers are only 1 and Z2.

A neutral free orbit contributes one local object of unchanged dimension.
A fixed neutral object splits into two of half the dimension. Orbit and
monodromy formulas are exact for these order-two extensions.
"""
from collections import Counter
from pathlib import Path
import json
from itertools import combinations_with_replacement
from spectra import Cyclo,record,product,power
from exact import su2

out=[]
def conv(A,B):return product(A,B)
def data_su2(F,k):
    ds=[F.qint(j+1,k+2) for j in range(k+1)]
    total=Counter(d*d for d in ds);signed=Counter()
    for j,d in enumerate(ds):signed[d*d]+=(-1)**j
    fixed=Counter({ds[k//2]**2:1})
    return total,signed,fixed,k%4

def data_meta(F,N):
    c=F.K.convert
    return Counter({c(1):2,c(4):(N-1)//2,c(N):2}),Counter({c(1):2,c(4):(N-1)//2,c(N):-2}),Counter({c(4):(N-1)//2}),0

def data_ising(F):
    c=F.K.convert
    return Counter({c(1):2,c(2):1}),Counter({c(1):2,c(2):-1}),Counter({c(2):1}),2

def make(F,factors,name):
    total=signed=fixed=Counter({F.K.one:1});twist=0
    for P,S,X,t in factors:
        total=conv(total,P);signed=conv(signed,S);fixed=conv(fixed,X);twist+=t
    assert twist%4==0
    dl=Counter()
    for v,m in total.items():
        assert (m+signed.get(v,0))%2==0
        neutral=(m+signed.get(v,0))//2;nf=fixed.get(v,0)
        assert neutral>=nf and (neutral-nf)%2==0
        if neutral>nf:dl[v]+=(neutral-nf)//2
    for v,m in fixed.items():dl[v/4]+=2*m
    D=sum((m*v for v,m in total.items()),F.K.zero);E=sum((m*v for v,m in dl.items()),F.K.zero)
    assert D==4*E
    P=Counter({D/v:m for v,m in total.items()});Q=Counter({E/v:m for v,m in dl.items()})
    r=record(name,'product diagonal Z2 algebra',P,Q,F,algebra_dimension=2,
             parent_square_distribution=[{'square':F.text(v),'multiplicity':m} for v,m in total.items()],
             child_square_distribution=[{'square':F.text(v),'multiplicity':m} for v,m in dl.items()],
             fixed_object_count=sum(fixed.values()),
             evidence='Realized unitary order-two simple-current extension; standard orbit/fixed-point resolution',
             source='Boson is tensor product of specified involutions; total twist +1')
    out.append(r);print(name,r['parent_rank'],r['child_rank'],r['certificate']['status'],flush=True)

F=Cyclo(4)
for n in [2,4,6,8,12,20]:make(F,[data_ising(F)]*n,'Ising_power_'+str(n))
for N in [3,5,9,17,63,257]:
    for n in [2,3,4,6]:make(F,[data_meta(F,N)]*n,'metaplectic_'+str(N)+'_power_'+str(n))
for N,M in combinations_with_replacement([3,9,17,63],2):
    if N!=M:make(F,[data_meta(F,N),data_meta(F,M),data_ising(F),data_ising(F)],'meta_'+str(N)+'_'+str(M)+'_Ising2')
for k in [4,6,8,10,12,16,20,28]:
    F=Cyclo(4*(k+2));dat=data_su2(F,k)
    for n in [2,4]:make(F,[dat]*n,'SU2_'+str(k)+'_power_'+str(n))
    make(F,[dat,dat,data_meta(F,17)],'SU2_'+str(k)+'_power2_meta17')
# Full noninvertible diagonals, with nonpointed spectators: exact closure cases.
for k in [3,4,10,28]:
    F,ds,ts,D,z=su2(k,1);P=Counter(D/(d*d) for d in ds)
    ising=Counter({F.K.convert(4):2,F.K.convert(2):1})
    C=product(product(P,P),ising)
    r=record('full_diagonal_SU2_'+str(k)+'_Ising_spectator','full diagonal with spectator',C,ising,F,
             algebra_dimension=F.text(D),evidence='Canonical diagonal in B x B^rev, tensored with Ising',
             source='Noninvertible algebra; local child Ising; ratio exactly Z_g(B)^2')
    out.append(r)
Path('results/diagonals.json').write_text(json.dumps(out,indent=2)+'\n')
assert all(r['certificate']['status']=='PASS' for r in out)
