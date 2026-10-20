"""Exact phase and anomaly tests for the specified rank-20 lattice image."""
import json
from pathlib import Path
import sys
import sympy as sp
from sympy.polys.matrices import DomainMatrix
from sympy.polys.matrices.normalforms import smith_normal_decomp
sys.path.insert(0,str(Path(__file__).resolve().parent))
from binary_algebra import pack,bits,rank,affine_solve,parity,nullspace

ROOT=Path(__file__).resolve().parents[1]
d=json.loads((ROOT/"results/round3_rank20_probe.json").read_text())
n=32;I=sp.eye(n);G=sp.Matrix(d["lattice_gram"]);V=sp.Matrix(d["toral_vectors"])
gens=[sp.Matrix(s) for s in d["image_generators"]]
C=sp.Matrix(n,n,lambda i,j:G[i,j] if i>j else G[i,i]/2 if i==j else 0)
cache={}
def cocycle(S):
    k=tuple(S)
    if k not in cache:
        D=C-S*C*S.T
        cache[k]=[sum((int(D[i,j])%2)<<j for j in range(i+1,n)) for i in range(n)]
    return cache[k]
def f(S,x):
    x=pack(x);rows=cocycle(S)
    return sum(((x>>i)&1)*parity(rows[i]&x) for i in range(n))%2
eq=[]
for i,S in enumerate(gens):
    for k in range(n):eq.append((pack((I+S).row(k))<<(i*n),f(S,S.row(k))))
    for j,T in enumerate(gens[:i]):
        for k in range(n):eq.append(((pack((I+T).row(k))<<(i*n))^(pack((I+S).row(k))<<(j*n)),
                                    f(S,T.row(k))^f(T,S.row(k))))
sol=affine_solve(eq,n*len(gens),certificate=True)
assert sol["consistent"]
print('phase dimension',sol['dimension'],flush=True)

def integer_kernel(M):
    if not any(M):return sp.eye(M.cols)
    dm=DomainMatrix.from_Matrix(M).convert_to(sp.ZZ)
    DD,SS,TT=smith_normal_decomp(dm)
    DD,SS,TT=[x.to_Matrix() for x in (DD,SS,TT)]
    r=sum(DD[i,i]!=0 for i in range(min(DD.shape)))
    K=TT[:,r:]
    assert M*K==sp.zeros(M.rows,K.cols)
    return K

# Symbolic phase of each image word: a constant and 32 linear masks.
words=[(I,[0]*n,0)]
for i,S in enumerate(gens):
    old=list(words)
    for T,linear,const in old:
        newlin=[linear[k]^(pack(T.row(k))<<(i*n)) for k in range(n)]
        newconst=const ^ pack([f(S,T.row(k)) for k in range(n)])
        words.append((T*S,newlin,newconst))
words += [(-T,linear,const) for T,linear,const in list(words)]
records=[]
for wi,(S,linear,const) in enumerate(words):
    U=integer_kernel((S-I).T).T
    H=U*G*U.T
    Hinv=H.inv() if U.rows else sp.zeros(0)
    ur=[pack(U.row(i)) for i in range(U.rows)]
    base=pack([f(S,U.row(i)) for i in range(U.rows)])
    ds=[pack(U*G*V.row(i).T) for i in range(V.rows)]
    records.append(dict(index=wi,S=S,U=U,Hinv=Hinv,linear=linear,const=const,
                        ur=ur,base=base,toral_character_shifts=ds))
    if wi%16==15:print('fixed lattices',wi+1,flush=True)

def character(r,section):
    t=r['const']^pack([parity(section&a) for a in r['linear']])
    return r['base']^pack([parity(t&a) for a in r['ur']])
def type8(r,char):
    if not r['ur']:return sp.Integer(32)
    v=sp.Matrix(bits(char,len(r['ur'])))
    return 32-len(r['ur'])+2*(v.T*r['Hinv']*v)[0]
def bad(section):
    result=[]
    for r in records:
        ch=character(r,section)
        tests=[type8(r,ch^t) for t in [0]+r['toral_character_shifts']]
        assert all(v.q==1 and v%4==0 for v in tests)
        if any(v%8 for v in tests):result.append([r['index'],[int(v)%8 for v in tests]])
    return result
fail=bad(sol['particular'])
print('initial bad cosets',len(fail),flush=True)
out=dict(status="PASS",phase_solution=sol,particular_bad_cosets=fail,
         phase_equations=[[str(a),b] for a,b in eq],
         fixed_lattice_data=[dict(index=r['index'],basis=[[int(x) for x in row] for row in r['U'].tolist()],
             inverse_gram=[[str(x) for x in row] for row in r['Hinv'].tolist()],
             phase_linear_masks=[str(x) for x in r['linear']],phase_constant=str(r['const']),
             basis_binary_masks=[str(x) for x in r['ur']],cocycle_character=str(r['base']),
             toral_character_shifts=[str(x) for x in r['toral_character_shifts']]) for r in records],
         scope="Specific image and toral group; existence requires every mixed anomaly to vanish.")
(ROOT/"results/round3_lift_probe.json").write_text(json.dumps(out,indent=2)+"\n")
