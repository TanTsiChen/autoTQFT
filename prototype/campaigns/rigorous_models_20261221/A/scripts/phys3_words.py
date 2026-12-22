"""Independent check. Successive local commutator rotations on arbitrary free words.
No spectral diagonalization. The 16 face spins enter through a 65-coordinate rational solve."""
import measure
measure.begin()
import json
from pathlib import Path
from collections import defaultdict
from math import factorial, comb
from fractions import Fraction as F
from itertools import combinations, product
from flint import fmpq, fmpq_mat
from string import ascii_lowercase

root=Path('results')
def read(name):
    return json.loads((root/('phys3_'+name+'.json')).read_bytes())

rec=read('words')
def add(A,B,c=1):
    out=defaultdict(F,A)
    for k,x in B.items():
        out[k]+=c*x
    return {k:x for k,x in out.items() if x}
def mul(A,B):
    out=defaultdict(F)
    col=defaultdict(list)
    for (j,k,w),x in B.items():col[j].append((k,w,x))
    for (i,j,v),y in A.items():
        for k,w,x in col[j]:
            out[i,k,v+w]+=y*x
    return dict(out)
def sw(n):
    size=1<<n
    e=[2*i.bit_count() for i in range(size)]
    H=[{} for _ in range(5)]
    for i in range(size):
        H[0][i,i,'']=F(e[i])
        H[2][i,i,'W']=F(1)
        for k in range(n):
            H[1][i,i^(1<<k),ascii_lowercase[k]]=F(-1)
    for k in range(1,5):
        S={(i,j,w):x/(e[i]-e[j]) for (i,j,w),x in H[k].items() if e[i]!=e[j]}
        for (i,j,w),x in S.items():assert S[j,i,w[::-1]]==-x
        for m in reversed(range(5-k)):
            a=H[m]
            for p in range(1,(4-m)//k+1):
                a=add(mul(S,a),mul(a,S),-1)
                H[m+p*k]=add(H[m+p*k],a,F(1,factorial(p)))
        assert all(e[i]==e[j] for i,j,_ in H[k])
    return [{w:x for (i,j,w),x in h.items() if i==j==0 and x} for h in H]

for n in (1,2,3):
    letters=ascii_lowercase[:n]
    actual=sw(n)
    expect2={'W':F(1),**{c+c:F(rec['H2_per_link']['aa']) for c in letters}}
    expect4={}
    items=rec['H4_two_links_one_W']
    for x in letters:
        for w,c in items.items():
            if 'b' not in w:expect4[w.replace('a',x)]=F(c)
    for x,y in combinations(letters,2):
        for w,c in items.items():
            if 'b' in w and 'a' in w:expect4[w.translate(str.maketrans('ab',x+y))]=F(c)
    assert actual==[{}, {}, expect2, {}, expect4]
    assert all(actual[4][w[::-1]]==c for w,c in actual[4].items())
    print(n,'links, noncommuting letters, vacuum word counts',[len(a) for a in actual])
    if n==2:
        assert sum(c for w,c in actual[4].items() if 'a' in w and 'b' in w)==0
        assert sum(c for w,c in actual[4].items() if 'a' in w and 'W' in w)==0

# Build the even-to-odd fields directly from the ion list.
raw=read('pairs')
border=[('h',0,0),('v',1,0),('h',0,1),('v',0,0)]
M=[[0]*4 for _ in range(4)]
for c,d,*op in raw['rows']:
    if d=='D' and len(op)==2:
        (f,x,y,a),e=op
        M[2*int(f[1])+int(a[1])][border.index(tuple(e[:3]))]-=c
def fields(z):
    return [sum(x*y for x,y in zip(r,z)) for r in M]
def flip(z,i):
    return tuple(x*(-1 if i==j else 1) for j,x in enumerate(z))
count=0
for z in product((-1,1),repeat=4):
    if sum(x<0 for x in z)%2:continue
    for i,j in product(range(4),repeat=2):
        fs=[fields(t) for t in [z,flip(z,i),flip(flip(z,i),j)]]
        seen=[]
        for start,mid,end in zip(*fs):
            assert abs(start)==abs(end)==2
            # normalized moments of Y=sqrt(5)(X+mid Z) in positive real endpoint spinors
            if start==end:mu=1+mid*start
            else:
                assert mid==0
                mu=5
            seen.append((5*(1+mid*mid),mu,start!=end))
        assert sorted(seen)==[(5,1,False)]*(1+2*(i==j))+[(5,5,True)]*(2*(i!=j))+[(85,9,False)]
        count+=1
print(count,'single face histories, including all choices of starting label and return')
# On |initial>, use averages of products of Y_i on h of the four strong
# and k of the twelve weak sites. Multiplication by sum(Y_i) closes exactly.
rows=list(product(range(5),range(13)))
N=len(rows)
D=fmpq_mat(N,N)
rhs=fmpq_mat(N,1)
rhs[0,0]=1
for j,(h,k) in enumerate(rows):
    D[j,j]=80
    for a,b,x in ((h+1,k,4-h),(h-1,k,85*h),(h,k+1,12-k),(h,k-1,5*k)):
        if x:D[rows.index((a,b)),j]=-x
sol=D.solve(rhs)
assert D*sol==rhs
def weight(turn):
    val=0
    for j,(h,k) in enumerate(rows):
        num=sum(comb(8,u)*comb(4,k-u)*5**u for u in range(max(0,k-4),min(8,k)+1))
        av=fmpq(num,comb(12,k)) if turn else 1
        val+=sol[j,0]*9**h*av
    return F(str(val))/(625 if turn else 1)
b0=weight(False)
kappa=2*weight(True)
assert -2*b0==F(rec['H4_per_vertex']['identity_over_sqrt5'])
assert -kappa==F(rec['H4_per_vertex']['B_over_sqrt5'])
assert kappa>0 and F(1,1000)**2<5*kappa**2<F(1,900)**2
print('65-coordinate solve, (80-sum Y) times solution = unit column')
print('return/sqrt5 =',b0,'; two turns/sqrt5 =',kappa)
print('1/1000 < kappa < 1/900')
