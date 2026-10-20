"""A specific rank-20 toral/image attempt, not a universal search."""
from itertools import product
import json
from pathlib import Path
import sys
import numpy as np
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form

sys.path.insert(0,str(Path(__file__).resolve().parent))
from binary_algebra import rank, pack, bits, affine_solve, nullspace
ROOT=Path(__file__).resolve().parents[1]
n=32
C7=sp.Matrix(7,7,lambda i,j:2*int(i==j)-int(abs(i-j)==1))
CQ=sp.diag(C7,C7,C7,C7,2,2,2,2)
glue=json.loads((ROOT/"results/round2_d4_frontier.json").read_text())["realized_unresolved"]["glue_generators"]
grow=[]
for g in glue:
    grow.append([sp.Rational(g[i]*(7-j),8) for i in range(4) for j in range(7)]+
                [sp.Rational(y,2) for y in g[4:]])
B=hermite_normal_form((8*sp.eye(n).col_join(sp.Matrix(grow))).applyfunc(int).T).T/8
Binv=B.inv(); G=B*CQ*B.T
assert G.det()==1 and all(x.q==1 for x in G)
assert all(G[i,i]%2==0 for i in range(n))
def perm7(p):
    return sp.Matrix(7,7,lambda i,j:(1 if p[i]<p[i+1] else -1)*int(min(p[i],p[i+1])<=int(j)<max(p[i],p[i+1])))
X=perm7([4,5,6,7,0,1,2,3])
def geom(pair=(),neg=(),a1neg=(),a1perm=None):
    blocks=[(-sp.eye(7) if i in neg else sp.eye(7))*(X if i in pair else sp.eye(7)) for i in range(4)]
    A=sp.diag(*blocks,1,1,1,1)
    if a1perm is not None:
        for i in range(4):
            for j in range(4):A[28+i,28+j]=int(a1perm[i]==j)
    for i in a1neg:
        for j in range(4):A[28+i,28+j]*=-1
    S=B*A*Binv
    assert all(x.q==1 for x in S)
    assert S*G*S.T==G
    return S
gens=[geom(pair=(0,3)),geom(pair=(1,2)),geom(neg=range(4)),
      geom(a1neg=(0,1)),geom(neg=(1,2),a1perm=(1,0,3,2))]
assert all(s*s==sp.eye(n) for s in gens)
assert all(s*t==t*s for s in gens for t in gens)
images=[sp.eye(n)]
for s in [-sp.eye(n)]+gens:images += [a*s for a in images]
assert len({tuple(s) for s in images})==64

# Coordinates are twice the SU(8) diagonal logarithms, hence integral
# A7 root-lattice vectors; torus phases are v/2.
def root_log(d):return [sum(d[:i+1]) for i in range(7)]
toral=[]
for pair in ((0,3),(1,2)):
    z=[0]*n
    for i in pair:z[7*i:7*i+7]=root_log([0,0,0,0,1,1,-1,-1])
    toral.append(z)
    signs=[]
    for i in pair:
        for j in range(3):
            v=[0]*n;d=[0]*8;d[j]=1;d[j+4]=-1
            v[7*i:7*i+7]=root_log(d);signs.append(v)
    for v in signs[1:]:toral.append([a+b for a,b in zip(signs[0],v)])
for support in ((0,1),(2,3)):
    v=[0]*n
    for i in support:v[28+i]=1
    toral.append(v)
V=sp.Matrix(toral)*Binv
assert all(x.q==1 for x in V)
assert rank([pack(v) for v in V.tolist()])==14
assert all((V.row(i)*G*V.row(i).T)[0]%4==0 for i in range(14))
assert all((V.row(i)*G*V.row(j).T)[0]%2==0 for i in range(14) for j in range(14))
failures=[]
for i,S in enumerate(images):
    W=V*(sp.eye(n)+S)/2
    P=W*G*W.T
    assert all(x.q==1 for x in P)
    bad=[(a,b,int(P[a,b])%2) for a in range(14) for b in range(a) if P[a,b]%2]
    if bad:failures.append(dict(image=i,polar_rank=rank([pack(v) for v in P.tolist()]),first_bad_pair=bad[0]))
out=dict(status="PASS",image_rank=6,proposed_toral_rank=14,
         attempt_excluded=bool(failures),mixed_polar_failures=failures,
         scope="One paired-T attempt only; does not exclude other rank-20 actions.",
         lattice_basis_root_coordinates=[[str(x) for x in r] for r in B.tolist()],
         lattice_gram=[[int(x) for x in r] for r in G.tolist()],
         toral_vectors=[[int(x) for x in r] for r in V.tolist()],
         image_generators=[[[int(x) for x in r] for r in s.tolist()] for s in gens])
(ROOT/"results/round3_rank20_probe.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps({k:out[k] for k in ("status","image_rank","proposed_toral_rank","attempt_excluded")}))
