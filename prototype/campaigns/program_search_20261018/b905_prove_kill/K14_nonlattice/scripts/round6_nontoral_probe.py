"""Exhaust all rank-three projective A1 planes in the derived A1 factor.

The span of the three commutator words has dimension two or three.
We enumerate it up to the known S6 coordinate action and GL(3,2).
Adjoin the entire commuting torus. This is a bounded construction
search, not a classification of all inner elementary subgroups.
"""
from collections import Counter, deque
from itertools import combinations
import json
from pathlib import Path
from sympy import Matrix
from binary_algebra import span, nullspace, echelon, pack, rank, quadratic_index

ROOT=Path(__file__).resolve().parents[1]
datum=json.loads((ROOT/'results/round6_cartan.json').read_text())['examples']['6']
B=Matrix(datum['cocharacter_basis_scaled_by_two']);G=Matrix(datum['cocharacter_gram'])
C=datum['derived_A1_central_kernel'];Cb=echelon(C);Ccoord={w:i for i,w in enumerate(span(Cb))}
S=datum['support'];outside=[i for i in range(16) if i not in S]
source={v:i for i,v in enumerate(span([1|(x<<1) for x in S[:5]]))}
actions=[]
for k in range(5):
    target=S[:];target[k],target[k+1]=target[k+1],target[k]
    images=span([1|(x<<1) for x in target[:5]])
    p=[images[source[1|(x<<1)]]>>1 for x in range(16)]
    actions.append({c:sum(((c >> i)&1)<<p[i] for i in range(16)) for c in C})

spaces=set()
for d in (2,3):
    for rows in combinations(C[1:],d):
        if rank(rows)==d:spaces.add(frozenset(span(rows)))
assert len(spaces)==310
orbits=[]
while spaces:
    V=min(spaces,key=lambda s:(len(s),sorted(s)))
    orbit={V};todo=deque([V])
    while todo:
        H=todo.popleft()
        for action in actions:
            K=frozenset(action[x] for x in H)
            if K not in orbit:orbit.add(K);todo.append(K)
    spaces-=orbit;orbits.append((V,len(orbit)))

rows=[]
for V,count in orbits:
    forms=echelon(sorted(V))
    if len(forms)==2:forms.append(0)
    # Coordinates are b12, b13, b23 on a three-dimensional domain.
    active=forms[0]|forms[1]|forms[2]
    kernels={i:((forms[2] >> i)&1)|(((forms[1] >> i)&1)<<1)|(((forms[0] >> i)&1)<<2)
             for i in outside if active >> i & 1}
    qbasis=[]
    for j in range(3):
        desired=sum(int(kernel != 1 << j)<<i for i,kernel in kernels.items())
        choices=[c for c in C if c&active==desired]
        if not choices:break
        qbasis.append(min(choices))
    row=dict(commutator_word_basis=forms,orbit_size=count,active_coordinates=list(kernels),
             elliptic_refinement_exists=len(qbasis)==3)
    if len(qbasis)<3:
        rows.append(row);continue
    # q_i(v) is nonzero off its kernel for an active quaternion plane;
    # for inactive coordinates it is the chosen linear refinement.
    supports=[]
    for v in range(8):
        s=0
        for i in outside:
            if i in kernels:
                value=v not in (0,kernels[i])
            else:
                value=sum(((qbasis[j] >> i)&1) for j in range(3) if v >> j & 1)%2
            s|=int(value)<<i
        assert s in C
        supports.append(s)
    f=[s.bit_count()//2%2 for s in supports]
    cubic=sum(f)%2
    constraints=[pack([int(B[j,i]//2)%2 for j in range(24)]) for i in kernels]
    K=nullspace(constraints,24)
    KL=Matrix([[int(v >> i & 1) for i in range(24)] for v in K])
    physical=KL*B/2
    gram=Matrix.zeros(len(K)+3)
    gram[:len(K),:len(K)]=KL*G*KL.T
    for j in range(3):
        gram[len(K)+j,len(K)+j]=2*f[1 << j]
        for k in range(j):
            b=f[(1 << j)|(1 << k)]^f[1 << j]^f[1 << k]
            gram[len(K)+j,len(K)+k]=gram[len(K)+k,len(K)+j]=b
        for k in range(len(K)):
            value=sum(physical[k,i] for i in outside if qbasis[j] >> i & 1)
            assert value.q==1
            gram[k,len(K)+j]=gram[len(K)+j,k]=int(value)%2
    plane_checks=[]
    if cubic:
        planes={tuple(sorted(span([a,b]))) for a,b in combinations(range(1,8),2)}
        for plane in sorted(planes):
            U=echelon(plane)
            restricted=Matrix.zeros(len(K)+2)
            restricted[:len(K),:len(K)]=gram[:len(K),:len(K)]
            for j,u in enumerate(U):
                restricted[len(K)+j,len(K)+j]=2*f[u]
                for k in range(len(K)):
                    value=sum(gram[k,len(K)+b] for b in range(3) if u >> b & 1)%2
                    restricted[k,len(K)+j]=restricted[len(K)+j,k]=value
            polar=f[U[0]^U[1]]^f[U[0]]^f[U[1]]
            restricted[len(K),len(K)+1]=restricted[len(K)+1,len(K)]=polar
            plane_checks.append(dict(basis=U,singular_rank=quadratic_index(restricted.tolist())['witt_index']))
    exact=max(r['singular_rank'] for r in plane_checks) if cubic else quadratic_index(gram.tolist())['witt_index']
    row.update(projective_supports=supports,anomaly_values=f,cubic_coefficient=cubic,
               commuting_torus_dimension=len(K),total_elementary_rank=len(K)+3,
               quadratic_singular_rank=None if cubic else exact,
               cubic_projection_plane_checks=plane_checks,exact_rank_in_this_construction=exact)
    rows.append(row)

out=dict(status='PASS',commutator_subspaces=310,orbits=len(orbits),rows=rows,
    quadratic_rank_histogram=dict(Counter(row['quadratic_singular_rank'] for row in rows
        if row['elliptic_refinement_exists'] and not row['cubic_coefficient'])),
    best_rank_in_this_search=max(row['exact_rank_in_this_construction'] for row in rows if row['elliptic_refinement_exists']),
    scope='All derived-A1 projective rank-three configurations with commutator span of dimension two or three, enlarged by their commuting torus; higher projective rank and E7 nontoral couplings are not classified',
    exact_inner_rank=None,exact_full_rank=None)
(ROOT/'results/round6_nontoral_probe.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='rows'},indent=2))
