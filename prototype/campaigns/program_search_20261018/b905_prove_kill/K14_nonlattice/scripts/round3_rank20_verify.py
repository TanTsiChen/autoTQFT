"""Exhaust all 2^20 lattice involutions using two fixed-lattice algorithms.

Both arithmetic routes implement the same established lattice twisted-sector
formula. This is not advertised as a two-theorem KILL verification: no KILL
is proposed. Orbifold transport supplies the rank-20 VOA action.
"""
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form
sys.path.insert(0,str(Path(__file__).resolve().parent))
from binary_algebra import bits,pack,parity,rank,nullspace
ROOT=Path(__file__).resolve().parents[1]
d=json.loads((ROOT/'results/round3_rank20_probe.json').read_text())
s=json.loads((ROOT/'results/round3_lift_solution.json').read_text())
p=json.loads((ROOT/'results/round3_lift_probe.json').read_text())
assert s['certified_rank20']
n=32;I=sp.eye(n);G=sp.Matrix(d['lattice_gram']);V=sp.Matrix(d['toral_vectors'])
gs=[sp.Matrix(x) for x in d['image_generators']]
section=int(s['section']);phases=[pack(row) for row in s['generator_phases']]
assert all(parity(int(a)&section)==b for a,b in p['phase_equations'])
assert G.det()==1 and all(G[i,i]%2==0 for i in range(n))
assert rank([pack(v) for v in V.tolist()])==14
C=sp.Matrix(n,n,lambda i,j:G[i,j] if i>j else G[i,i]/2 if i==j else 0)
def form(S):
    D=C-S*C*S.T
    return [sum((int(D[i,j])%2)<<j for j in range(i+1,n)) for i in range(n)]
def evaluate(rows,v):
    v=pack(v)
    return sum(((v>>i)&1)*parity(v&rows[i]) for i in range(n))%2
def multiply(a,b):
    S,t=a;T,u=b;ff=form(T)
    return S*T,t^pack([evaluate(ff,S.row(i))^parity(pack(S.row(i))&u) for i in range(n)])
generators=list(zip(gs,phases))+[(-I,0)]
assert all(multiply(g,g)==(I,0) for g in generators)
assert all(multiply(g,h)==multiply(h,g) for g in generators for h in generators)
toral_phases=[pack(row) for row in (V*G).tolist()]
assert all(multiply(g,(I,t))==multiply((I,t),g) for g in generators for t in toral_phases)
words=[(I,0)]
for g in generators:words += [multiply(x,g) for x in list(words)]
assert len({tuple(M) for M,t in words})==64
assert words[32]==(-I,0)

def primitive_fixed(S):
    K0=hermite_normal_form((I+S).T).T
    if not K0.rows:return K0
    # K0 contains 2*L^S, so a single binary saturation suffices.
    ker=nullspace([pack(K0.col(j)) for j in range(n)],K0.rows)
    extra=sp.Matrix([list((sp.Matrix(1,K0.rows,bits(v,K0.rows))*K0/2)) for v in ker]) if ker else sp.zeros(0,n)
    assert all(x.q==1 for x in extra)
    K=hermite_normal_form(K0.col_join(extra).T).T
    assert K*(S-I)==sp.zeros(K.rows,n)
    return K

coeff=((np.arange(1<<14,dtype=np.uint32)[:,None]>>np.arange(14,dtype=np.uint32))&1).astype(np.int64)
cosets=[]
digests=[hashlib.sha256(),hashlib.sha256()]
for wi,(S,t) in enumerate(words):
    Us=[sp.Matrix(p['fixed_lattice_data'][wi]['basis']) if p['fixed_lattice_data'][wi]['basis'] else sp.zeros(0,n),primitive_fixed(S)]
    results=[]
    for method,U in enumerate(Us):
        assert U*(S-I)==sp.zeros(U.rows,n)
        k=U.rows
        if k:
            A=8*(U*G*U.T).inv()
            assert all(x.q==1 for x in A)
            A=np.array(A.tolist(),dtype=np.int64)
            ff=form(S)
            ch=np.array([evaluate(ff,U.row(i))^parity(pack(U.row(i))&t) for i in range(k)],dtype=np.int64)
            shifts=np.array((V*G*U.T).tolist(),dtype=np.int64)%2
            chars=(coeff@shifts+ch)%2
            numerators=4*(32-k)+np.einsum('ij,ij->i',chars@A,chars)
        else:numerators=np.full(1<<14,128,dtype=np.int64)
        assert np.all(numerators%16==0), 'Not an involution type.'
        assert np.all(numerators%32==0), (wi,method,'Nonzero cyclic anomaly.')
        digests[method].update((numerators%32).astype(np.uint8).tobytes())
        results.append(dict(fixed_rank=k,checked=1<<14,
                            representative_16rho_times4_min=int(numerators.min()),
                            representative_16rho_times4_max=int(numerators.max())))
    assert results[0]['fixed_rank']==results[1]['fixed_rank']
    cosets.append(dict(image=wi,methods=results))
    if wi%16==15:print('verified lattice elements', (wi+1)*(1<<14),flush=True)
B=sp.Matrix([[sp.Rational(x) for x in row] for row in d['lattice_basis_root_coordinates']])
Binv=B.inv();outer_matrices=[]
for S,t in generators[:-1]:
    A=Binv*S*B; ff=form(S); o=sp.zeros(4)
    for j in range(4):
        r=Binv.row(28+j)
        sign=evaluate(ff,r)^parity(pack(r)&t)
        dest=next(k for k in range(4) if A[28+j,28+k])
        o[j,dest]=(-1)**sign
    outer_matrices.append(o)
outer={tuple(sp.eye(4))}
for o in outer_matrices:outer|={tuple(sp.Matrix(4,4,x)*o) for x in outer}
assert len(outer)==8
witness_outer=dict(status='PASS',outer_image_order=8,outer_image_rank=3,
                   inner_intersection_rank=17,
                   torus_matrices=[[[int(x) for x in row] for row in o.tolist()] for o in outer_matrices])
(ROOT/'results/round3_witness_outer.json').write_text(json.dumps(witness_outer,indent=2)+'\n')
out=dict(status='PASS',lattice_rank=32,elementary_rank=20,
         image_rank=6,toral_rank=14,nonidentity_involutions=2**20-1,
         inversion_generator_image=32,inversion_lift_phase=0,
         all_involution_types_zero=True,
         arithmetic_methods=['Smith normal form fixed lattice','Hermite normal form plus binary saturation'],
         anomaly_residue_stream_sha256=[x.hexdigest() for x in digests],
         cosets=cosets,transport='Anomaly-free central orbifold transport through the original inversion',
         full_orbifold_anomaly_free_rank=20,inner_orbifold_anomaly_free_rank=18,
         witness_inner_intersection_rank=17,witness_outer_image_rank=3,
         kill=False,two_independent_VOA_methods_claimed=False)
(ROOT/'results/round3_rank20_verification.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:out[k] for k in ('status','nonidentity_involutions','full_orbifold_anomaly_free_rank','inner_orbifold_anomaly_free_rank')}))
