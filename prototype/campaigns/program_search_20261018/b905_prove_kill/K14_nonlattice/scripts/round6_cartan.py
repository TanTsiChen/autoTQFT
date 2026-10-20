"""Both compensated Cartan neighbours, including the odd-norm shift.

This is a root-datum certificate.  It makes no assertion about a
disconnected lift, a nontoral maximum, or an outer twisted module.
"""
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path

from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_form
from sympy.polys.domains import ZZ
from binary_algebra import span, nullspace, pack, rank, quadratic_index, echelon, parity

ROOT = Path(__file__).resolve().parents[1]
old = json.loads((ROOT/'results/round5_compensated.json').read_text())
parent = Matrix(old['parent_basis_scaled_by_two'])
R = [65535]+[sum(((x >> j)&1) << x for x in range(16)) for j in range(4)]
C = span(nullspace(R,16))
alpha2 = [2,2,0,0,0,0,0,0]
beta2 = [0,2,2,0,0,0,0,0]


def hnf(rows):
    return hermite_normal_form(Matrix(rows).T).T


def singular_basis(gram):
    n = len(gram)
    polar = [pack(row) for row in gram]
    diag = [gram[i][i]//2 % 2 for i in range(n)]
    def bil(x,y):
        return sum(parity(polar[i]&y) for i in range(n) if x >> i & 1) % 2
    def q(x):
        return (sum(diag[i] for i in range(n) if x >> i & 1)+
                sum(gram[i][j] for i in range(n) for j in range(i)
                    if (x >> i & 1) and (x >> j & 1))) % 2
    rem = [1 << i for i in range(n)]
    result = []
    while any(bil(x,y) for x,y in combinations(rem,2)):
        candidates = rem[:]
        candidates += [x^y for x,y in combinations(rem,2)]
        candidates += [x^y^z for x,y,z in combinations(rem,3)]
        x = next((v for v in candidates if q(v)==0 and any(bil(v,y) for y in rem)),None)
        if x is None:
            # The remaining nondegenerate part is a single anisotropic plane.
            rad = nullspace([pack([bil(v,w) for w in rem]) for v in rem],len(rem))
            rem = [fold(rem,m) for m in rad]
            break
        y = next(y for y in rem if bil(x,y))
        if q(y): y ^= x
        result.append(x)
        rem = echelon([v ^ (x if bil(v,y) else 0) ^ (y if bil(v,x) else 0) for v in rem])
    if any(q(v) for v in rem):
        r = next(v for v in rem if q(v))
        result += echelon([v ^ (r if q(v) else 0) for v in rem])
    else:
        result += rem
    assert len(result)==quadratic_index(gram)['witt_index']
    assert all(q(x)==0 for x in result)
    assert all(bil(x,y)==0 for x,y in combinations(result,2))
    return result


def fold(basis,mask):
    v=0
    for i,b in enumerate(basis):
        if mask >> i & 1: v ^= b
    return v


out = {}
for weight in (6,10):
    support = old['support'] if weight==6 else old['untouched_coordinates']
    mask = sum(1 << i for i in support)
    h2 = Matrix([[int(i in support) for i in range(16)]+[v//2 for v in alpha2]])
    hnorm = int((h2*h2.T)[0]//4)
    parity_vector = [int(v)%2 for v in parent*h2.T/2]
    j = parity_vector.index(1)
    L0 = [list(2*parent.row(i) if i==j else parent.row(i)-parity_vector[i]*parent.row(j))
          for i in range(24)]
    # For h^2 odd, h itself is not a period: integral twisted states
    # have h.p = 1/2 mod Z.  Choose beta with (h,beta)=1/2 instead.
    correction2 = Matrix([[0]*16+(beta2 if hnorm%2 else [0]*8)])
    neighbour_generator = h2+correction2
    B = hnf(L0+[list(neighbour_generator)])
    G = B*B.T/4
    assert all(v.q==1 for v in G)
    assert all(G[i,i]%2==0 for i in range(24))
    assert G.det()==2**10
    if weight==6:
        assert B==Matrix(old['cocharacter_basis_scaled_by_two'])
    root2 = [[2*int(j==i) for j in range(24)] for i in range(16) if i not in support]
    E7 = []
    roots = []
    for i,j in combinations(range(8),2):
        for a,b in product((-2,2),repeat=2):
            v=[0]*8;v[i]=a;v[j]=b;roots.append(v)
    roots += [list(v) for v in product((-1,1),repeat=8) if sum(v)%4==0]
    E7 = [v for v in roots if sum(x*y for x,y in zip(v,alpha2))==0]
    root2 += [[0]*16+v for v in E7]
    root2.append([0]*16+alpha2)
    if weight==6:
        root2 += old['A2_roots_scaled_by_two']
    characters = Matrix(root2)*B.T/4
    assert all(v.q==1 for v in characters)
    root_smith = smith_normal_form(hnf(characters.tolist()),domain=ZZ)
    root_invariants = [abs(int(root_smith[i,i])) for i in range(root_smith.rows)]
    centre = nullspace([pack([int(v)%2 for v in row]) for row in characters.tolist()],24)
    K = Matrix([[int(v >> i & 1) for i in range(24)] for v in centre])
    centre_gram = K*G*K.T
    gram = [[int(x) for x in row] for row in G.tolist()]
    witness = singular_basis(gram)
    physical4 = [[sum(int(B[i,j]) for i in range(24) if m >> i & 1)
                  for j in range(24)] for m in witness]
    coords = [0]*24; previous = 0; histogram=Counter()
    for i in range(1 << len(witness)):
        gray = i ^ (i >> 1)
        if i:
            change = gray ^ previous
            k = change.bit_length()-1
            sign = 1 if gray & change else -1
            coords = [a+sign*b for a,b in zip(coords,physical4[k])]
        norm16 = sum(a*a for a in coords)
        assert norm16%16==0
        histogram[norm16%16]+=1
        previous=gray
    short_inside = [c for c in C if c & ~mask == 0]
    short_outside = [c for c in C if c & mask == 0]
    smith = smith_normal_form(G,domain=ZZ)
    out[str(weight)] = dict(charge=32,support=support,shift_norm=hnorm,
        shift_scaled_by_two=list(h2),period_correction_scaled_by_two=list(correction2),
        cocharacter_basis_scaled_by_two=B.tolist(),cocharacter_gram=G.tolist(),
        determinant=int(G.det()),smith=[abs(int(smith[i,i])) for i in range(24)],
        toral_anomaly=quadratic_index(gram),toral_witness_binary_basis=witness,
        toral_witness_generators_scaled_by_four=physical4,
        toral_witness_nonidentity_involutions=(1 << len(witness))-1,
        centre_two_torsion_basis=centre,centre_two_torsion_dimension=len(centre),
        centre_anomaly=quadratic_index([[int(x) for x in row] for row in centre_gram.tolist()]),
        root_character_smith=root_invariants,
        component_sign_code=short_inside,component_sign_code_dimension=(len(short_inside)).bit_length()-1,
        component_sign_code_weight_enumerator=dict(Counter(c.bit_count() for c in short_inside)),
        derived_A1_central_kernel=short_outside,
        exact_nontoral_inner_rank=None,exact_full_rank=None,
        outer_lift_classification_complete=False,independent_VOA_anomaly_methods=1)

def clean(v):
    if isinstance(v,dict): return {k:clean(w) for k,w in v.items()}
    if isinstance(v,(list,tuple)): return [clean(w) for w in v]
    if hasattr(v,'q'):
        assert v.q==1
        return int(v)
    return v

result=clean(dict(status='PASS',examples=out,
    scope='Exact Cartan root data and toral witnesses; no disconnected-lift or full-rank certificate'))
(ROOT/'results/round6_cartan.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({w:{k:v[k] for k in ('toral_anomaly','centre_two_torsion_dimension','centre_anomaly',
    'component_sign_code_dimension','component_sign_code_weight_enumerator')} for w,v in result['examples'].items()}))
