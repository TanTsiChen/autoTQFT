"""Check every sparse term by reconstructing the physical blocks from the pairs.
No import of generator, flattener or gap routines."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as Q
from itertools import product,combinations
import measure,json
from flint import fmpq,fmpq_poly as P
measure.begin()
H=json.loads(Path('results/r8_pairs.json').read_bytes())
C=json.loads(Path('results/r8_cell.json').read_bytes())
assert H['version']=='A146.1'
assert H['clock']==348 and H['directions']==C['D'][:3]
t=P([0,1]);M=t**4+t**2-1;Z=P([]);O=P([1])
def poly(x):return P([fmpq(v) for v in x]) if isinstance(x,list) else O*fmpq(str(x))
def normalize(y):
    if isinstance(y,tuple):return y
    return (poly(y),Z,Z)
coeffs=[tuple(map(poly,entry)) for entry in H['coefficients']]
assert len(coeffs)==len(set(Counter(i for _,_,_,i in H['terms'])))
for a,b,g in coeffs:
    assert max(z.degree() for z in (a,b,g))<4 and (a or b)
    assert bool(b)==bool(g)
terms={(w,i,j):coeffs[k] for w,i,j,k in H['terms']}
assert len(terms)==len(H['terms'])
def take(w,i,j=None):return terms.pop((w,i,j),(Z,Z,Z))
def compare(got,a,b=Z,g=Z):
    assert got==(a%M,b%M,g if b%M else Z),(got,a,b,g)
def read(w,i,j=None):
    a,b,g=take(w,i,j)
    assert not b and a.degree()<=0
    return Q(str(a[0]))
def shifted(x,k):
    y=tuple(map(int,x[1:].split('_')[0].split(',')))
    z=tuple(map(int,x[1:].split('_')[1].split(',')))
    delta=tuple(q-p for p,q in zip(y,z))
    return ('wire',delta)
pairs=set();degree=Counter()
for w,i,j,k in H['terms']:
    if w=='N':continue
    a=('clock',i)
    if w.startswith('E'):
        b=(w,j);q=('clock',j)
    elif type(j)==str:
        b=j;q=shifted(j,i)
    else:b=q=('clock',j)
    pairs.add((a,b))
for a,b in pairs:
    degree[a]+=1
    if type(b)==str:degree[shifted(b,0)]+=1
    else:degree[('clock',b[1])]+=1
assert sum(degree.values())==2*len(pairs) and len(degree)==351
print('distinct sparse pairs',len(pairs),'dense',len(pairs)+348*347//2-276,
      'max degree',max(degree.values()),'data degrees',sorted(v for k,v in degree.items() if k[0]=='wire'))
# Reconstruct the charge as extracted occupations plus the collision polynomials.
mu=Q(H['constant'])-3
assert mu==Q(1,1024)
pre=[3,6,9,12,15,18]
onsite=[-mu-sum(i<p for p in pre) for i in range(348)]
for i,j in combinations(range(24),2):
    assert read('NN',i,j)==6+3*sum(j<p for p in pre)
L=C['lock'];m=[list(map(Q,d)) for d in L['diags']]
for k,p in enumerate(pre):
    for x,y,w in L['links']:assert read('T',p-3+x,p-3+y)==Q(w)
    for i in range(4):onsite[p-3+i]+=m[3][i]
# Recover both directional diagonal shifts at each end from one cross coefficient.
def shift(p,q,x,y):
    if not (p-3<=x<=p and y<q):return 0
    row=0 if y<=q-3 else 1 if y==q-2 else 2
    return m[row][x-p+3]-m[3][x-p+3]
for k,p in enumerate(pre[:3]):
    q=pre[k+3]
    for x,y in product(range(p+1),range(q+1)):
        assert read('E'+str(k),x,y)==int(x<p and y<q)+shift(p,q,x,y)+shift(q,p,y,x)
# The main-site energy offsets and the recovered annihilator map norms.
mass=defaultdict(Q)
for op,j,qs,(a,b) in C['blocks']:
    gate=op=='move';n=len(qs)-gate
    template=C['templates'][op+str(n) if gate else op]
    for w in range(1+gate):onsite[18+j+w]+=Q(template['ends'])
    for l in range(a,b):
        v=l-a;target=qs[-1]
        if gate:
            z,x,y,g=template['directions'][v//4];x,y,g=map(poly,(x,y,g))
            u,sig,_=template['leaves'][v%4]
            assert (x*x+y*y-g)%M==0
            # -T_{ul} fixes the whole scale. Verify the three scalar terms and
            # multiply each target coefficient by sqrt(g) to check without division.
            a0,a1,g0=take('T',18+j,l)
            assert g0==g and -a0==O and -4*a1==O*(u*sig)
            a0=-a0;a1=-a1
            compare(take('T',19+j,l),-sig*a0,-sig*a1,g)
            for op2,V in zip(['NX','NZ'],[x,y]):
                p,q,G=take(op2,l,target)
                assert not (p+u*V*a1)%M and not (q*g+u*V*a0)%M
                assert G==(g if q else Z)
        else:
            z,W=template['weights'][v]
            a0=poly(W);a1=g=Z
            compare(take('T',18+j,l),-a0)
        # Recover the constant and Z fields as a diagonal function of all control bits.
        c,h,G=take('N',l)
        assert G==g
        v0,v1=c-poly(onsite[l]),h
        zz=[take('NZ',l,w) for w in qs[:n]]
        for s in product([0,1],repeat=n):
            val=poly(template['offset'])+poly(template['slope'])*sum(int(l0)!=r for l0,r in zip(z,s))
            for b0,b1,G0 in zz:assert G0==g
            assert v0+sum(((-1)**k*e[0] for k,e in zip(s,zz)),Z)==val*a0
            assert v1+sum(((-1)**k*e[1] for k,e in zip(s,zz)),Z)==val*a1
        p=Q(template['offset'])+Q(template['slope'])*z.count('1')
        for i in range(1+gate):mass[j+i]+=(p*p+1)/(p*p-1)**2 if gate else 1/p**2
a=defaultdict(lambda:Z)
for j,w,V in C['checks']:
    x,y,z,r=map(poly,V)
    a[18+j]+=(x+r)/2
    compare(take('NX',18+j,w),y)
    compare(take('NZ',18+j,w),(x-r)/2)
    assert y==z
for i in range(24):compare(take('N',i),poly(onsite[i])+a[i])
assert not terms
print('all',len(H['terms']),'operator coefficients and constant reconstituted, no spare supports')
print('squared column norms per main position',list(map(str,mass.values())))
assert max(mass.values())<23 and 47*47*mu<=3 and 16*48*mu<=1
print('sparse sector estimate passed, gap in incorrect number sectors >= J/1024')
