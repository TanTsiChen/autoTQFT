"""Bounded independent checks of the rank-12 novelty proof; not an NF verifier.

Reads the accompanying mathematical inputs without researcher implementations.
Python 3.10+ and SymPy 1.14 suffice for the independent mathematics. Optional
--record uses the repository's original-proof reader to bind these coordinates,
not to rerun verification. This is a claim-scoped audit, not a maintained tool.
"""
import argparse
import gzip
import json
import lzma
import time
from fractions import Fraction
from functools import lru_cache
from itertools import product, permutations
from pathlib import Path
from tempfile import TemporaryDirectory

import sympy as S
from sympy.polys.matrices import DomainMatrix
from sympy.matrices.normalforms import smith_normal_form

if not __debug__:
    raise SystemExit('Run without -O: exact audit assertions must be enabled.')
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--evidence', type=Path,
                    default=Path(__file__).with_name('novelty-inputs.json.xz'))
parser.add_argument('--record', type=Path,
                    help='Compressed original CATEGORY.json; requires prototype on PYTHONPATH')
args = parser.parse_args()
START = time.monotonic()
with lzma.open(args.evidence, 'rt', encoding='utf-8') as handle:
    INPUTS = json.load(handle)
w_symbol = S.Symbol('w')
K = S.QQ.alg_field_from_poly(S.Poly(w_symbol**8-w_symbol**4+1), alias='w')
Z, O, W = K.zero, K.one, K.unit


def read(path):
    return INPUTS[Path(path).name]


def dec(values):
    return K.new([S.QQ(x) for x in reversed(values)])


def log(stage, **details):
    print(json.dumps(dict(stage=stage, seconds=round(time.monotonic()-START, 3), **details)), flush=True)


if args.record:
    # Keep acceptance of the original record at its existing owner. The checks
    # below only join the published audit coordinates to that record's input.
    from autotqft.evidence import category_record
    import shutil

    with TemporaryDirectory(prefix='rank12-original-record-') as directory:
        path = Path(directory) / 'CATEGORY.json'
        with gzip.open(args.record, 'rb') as source, path.open('wb') as target:
            shutil.copyfileobj(source, target)
        proof = category_record.reopen(path)
        assert proof.scope == 'NF' and proof.outcome == 'PROVED'
        spec = json.loads(proof.input_bytes)
        home = json.loads(proof.witnesses['coefficient_coordinates'])
    raw = read('rprime-extension-nf-coordinates-v1.json')
    assert spec['schema'] == 'spec@v3' and spec['indexing'] == 'multiplicity@v2'
    assert spec['labels'] == raw['labels'] and spec['unit'] == raw['unit']
    assert sorted(spec['N']) == sorted(raw['N']) and not spec['R']
    assert set(spec['F']) == set(raw['F_alphabet_indices_zero_based'])
    assert len(home['fields']) == 1
    field = home['fields'][0]
    polynomial = [1, 0, 0, 0, -1, 0, 0, 0, 1]
    assert list(map(Fraction, field['polynomial'])) == polynomial
    # Among Phi_24 roots ordered lexicographically by real then imaginary
    # parts, the eighth is exp(pi*i/12), the export's chosen embedding.
    assert field['root'] == dict(coeffs=polynomial, root_index=8,
                                 root_order='real_imag_lex_exact@v1')

    def atom(value):
        if set(value) == {'rat'}:
            return ('rat', Fraction(*value['rat']))
        assert set(value) == {'coeffs', 'root_index', 'root_order'}
        assert value['root_order'] == 'real_imag_lex_exact@v1'
        return ('alg', tuple(value['coeffs']), value['root_index'])

    images = {}
    for literal, coordinates in home['values']:
        key, value = atom(literal), tuple(map(Fraction, coordinates))
        assert len(value) == 8
        assert key not in images or images[key] == value
        images[key] = value
    alphabet = [tuple(map(Fraction, row)) for row in raw['alphabet_coefficients_ascending']]
    visited = set()
    for key, index in raw['F_alphabet_indices_zero_based'].items():
        literal = atom(spec['F'][key])
        value = (literal[1],) + (Fraction(0),)*7 if literal[0] == 'rat' else images[literal]
        assert value == alphabet[index], ('original-proof coordinate mismatch', key)
        visited.add(index)
    assert len(visited) == len(alphabet) == 100572
    assert len(spec['N']) == 336 and len(spec['F']) == 157952
    log('original_proof_binding', scope=proof.scope, outcome=proof.outcome,
        N=len(spec['N']), F=len(spec['F']), alphabet_values=len(visited),
        verification_rerun=False)
    del proof, spec, home, images, alphabet


class Coordinates:
    def __init__(self, path):
        self.raw = read(path)
        self.labels = self.raw['labels']
        self.rank = len(self.labels)
        ix = {v:i for i,v in enumerate(self.labels)}
        self.N = {(ix[a],ix[b],ix[c]):n for a,b,c,n in self.raw['N']}
        self.F = {}
        for key, value in self.raw['F_alphabet_indices_zero_based'].items():
            parts = key.split('|')
            self.F[tuple(ix[v] for v in parts[:6])+tuple(int(v)-1 for v in parts[6:])] = value

    def n(self, a, b, c):
        return self.N.get((a,b,c), 0)

    @lru_cache(None)
    def value(self, index):
        return dec(self.raw['alphabet_coefficients_ascending'][index])

    def f(self, *key):
        if tuple(key) not in self.F and 0 in key[:3]:
            a,b,c,d,e,f,i,j,k,l=key
            assert self.n(a,b,e)>i and self.n(e,c,d)>j and self.n(b,c,f)>k and self.n(a,f,d)>l
            return O if (j==k if a==0 else j==l if b==0 else i==l) else Z
        return self.value(self.F[tuple(key)])

    def paths(self, a, b, c, d):
        left = [(e,i,j) for e in range(self.rank) for i in range(self.n(a,b,e)) for j in range(self.n(e,c,d))]
        right = [(e,i,j) for e in range(self.rank) for i in range(self.n(b,c,e)) for j in range(self.n(a,e,d))]
        return left, right


def plus(poly, mon, coeff):
    poly[mon] = poly.get(mon, Z) + coeff
    if not poly[mon]:
        del poly[mon]


def multiply(p, q):
    out = {}
    for a, x in p.items():
        for b, y in q.items():
            plus(out, tuple(sorted(a+b)), x*y)
    return out


def substitute(poly, replacements):
    out = {}
    for mon, coeff in poly.items():
        term = {():coeff}
        for i in mon:
            term = multiply(term, replacements.get(i, {(i,):O}))
        for m, c in term.items():
            plus(out, m, c)
    return out


def row_reduce(polys):
    mons = sorted({m for p in polys for m in p}, key=lambda m:(-len(m), m))
    rows = [[p.get(m,Z) for m in mons] for p in polys if p]
    reduced, pivots = DomainMatrix(rows, (len(rows),len(mons)), K).rref()
    return [{m:c for m,c in zip(mons,row) if c} for row in reduced.to_list()[:len(pivots)]]


def load_poly(entries):
    return {tuple(m):dec(c) for m,c in entries if dec(c)}


def algebra_equations(C, ratio):
    vertices = [(*t,i) for t in product((4,5),repeat=3) for i in range(4)]
    indices = {v:i for i,v in enumerate(vertices)}
    def coefficient(a,b,c,i):
        if a == 0 or b == 0:
            return {():O} if c == (b if a == 0 else a) else {}
        if c == 0:
            return {():O if a == 4 else ratio} if a != b else {}
        return {(indices[a,b,c,i],):O} if (a,b,c,i) in indices else {}
    equations = {}
    for a,b,c,d in product((4,5),(4,5),(4,5),(0,4,5)):
        left, right = C.paths(a,b,c,d)
        for e,i,j in left:
            poly = multiply(coefficient(a,b,e,i), coefficient(e,c,d,j))
            for f,k,l in right:
                factor = C.f(a,b,c,d,e,f,i,j,k,l)
                for mon,value in multiply(coefficient(b,c,f,k),coefficient(a,f,d,l)).items():
                    plus(poly, mon, -factor*value)
            equations[a,b,c,d,e,i,j] = poly
    return equations


C = Coordinates('rprime4-c5-nf-coordinates.json')
D = Coordinates('rprime-extension-nf-coordinates-v1.json')
assert C.N == {k:v for k,v in D.N.items() if max(k)<6}
for key in C.F:
    assert C.f(*key) == D.f(*key)
log('parent_binding', N=len(C.N), F=len(C.F))

sqrt2, sqrt3 = W**3-W**9, W**2+W**-2
dims = [O]*4+[4*O+3*sqrt2]*2+[sqrt2*sqrt3*(O+sqrt2)]*2+[sqrt3*(O+sqrt2)]*4
assert sum((x*x for x in dims),Z) == 144*O+96*sqrt2
for a,b in product(range(12),repeat=2):
    assert dims[a]*dims[b] == sum((D.n(a,b,c)*dims[c] for c in range(12)),Z)
assoc = 0
for a,b,c,d in product(range(12),repeat=4):
    assert sum(D.n(a,b,e)*D.n(e,c,d) for e in range(12)) == sum(D.n(b,c,f)*D.n(a,f,d) for f in range(12))
    assoc += 1
duals = [next(b for b in range(12) if D.n(a,b,0)) for a in range(12)]
subcats = []
for mask in range(1<<11):
    subset = {0}|{i+1 for i in range(11) if mask & (1<<i)}
    if all(duals[a] in subset for a in subset) and all(c in subset for (a,b,c),n in D.N.items() if a in subset and b in subset):
        subcats.append(sorted(subset))
assert sorted(subcats)==sorted([[0],[0,1],[0,2],[0,3],[0,1,2,3],list(range(6)),list(range(12))])
noncomm = next((a,b,c) for a,b,c in product(range(12),repeat=3) if D.n(a,b,c)!=D.n(b,a,c))
assert all((int(a>=6)+int(b>=6)-int(c>=6))%2 == 0 for a,b,c in D.N)
log('ring', associativity_coordinates=assoc, dimensions='1^4,(4+3sqrt2)^2,(sqrt6*(1+sqrt2))^2,(sqrt3*(1+sqrt2))^4', subcategories=subcats, noncommutative_witness=noncomm)

# Derive the mixed-orbit linear space rather than assume a finite rank cutoff.
perms = {g:[i^(g&1) for i in range(2)]+[2+(i^g) for i in range(4)] for g in range(4)}
P = S.Matrix(6,6,lambda i,j:int(perms[1][j]==i))
Q = S.Matrix(6,6,lambda i,j:int(perms[2][j]==i))
z = S.symbols('z:36'); M = S.Matrix(6,6,z)
lin,_ = S.linear_eq_to_matrix(list(P*M-M.T)+list(M*P-M.T)+list(Q*M-M)+list(M*Q-M),z)
assert lin.rank()==32
a,b,u,v = S.symbols('a b u v')
ansatz = S.Matrix(6,6,lambda i,j: a if i<2 and j<2 else b if i>=2 and j>=2 else (u if i==(j-2)%2 else v) if i<2 else (v if (i-2)%2==j else u))
assert lin*S.Matrix(list(ansatz))==S.zeros(lin.rows,1)
assert S.Matrix(list(ansatz)).jacobian([a,b,u,v]).rank()==4
residual=ansatz*ansatz.T-S.eye(6)-Q-4*(ansatz+ansatz.T)
assert S.expand((residual[0,0]-residual[0,1])/2-((u-v)**2-1))==0
assert S.expand(residual[0,2]-(a+2*b-4)*(u+v))==0
assert S.expand(residual[2,3]/2-(u*v+2*b*b-4*b))==0
for bb in range(3):
    assert residual.subs({a:4-2*bb,b:bb,u:2 if bb==1 else 1,v:1 if bb==1 else 0})==S.zeros(6)
assert [C.f(g,g,g,g,0,0,0,0,0,0) for g in (1,2,3)]==[-O,O,-O]
log('module_nimrep', linear_rank=32, integer_cases=3, rank_cutoff_used=False, note='Unbounded PF/orbit argument separately reviewed in prose')

# Source-bound exact cup pencil, omitted-chart certificate, nonzero elimination.
pencil = read('rprime-algebra-missing-charts-v1.json')
all_roots = set()
for rec in pencil['cycles']:
    matrices=[]
    for aa,bb,ee in rec['types']:
        cc,ff = 9-ee,9-aa
        matrices.append(DomainMatrix([[C.f(aa,bb,cc,0,ee,ff,i,0,j,0) for j in range(4)] for i in range(4)],(4,4),K))
    matrix=matrices[0]
    for nxt in matrices[1:]: matrix=matrix.matmul(nxt)
    assert matrix.to_list()==[[dec(x) for x in row] for row in rec['monodromy']]
    cp=matrix.charpoly()
    if rec['ratio_exponent']==-1: cp=list(reversed(cp))
    cp=[x/cp[0] for x in cp]
    assert list(reversed(cp))==[dec(x) for x in rec['polynomial_ascending']]
    roots=[dec(x) for x in rec['roots']]
    polynomial={0:O}
    for root,mult in zip(roots,rec['factor_multiplicities']):
        for _ in range(mult):
            new={}
            for degree,value in polynomial.items():
                new[degree+1]=new.get(degree+1,Z)+value
                new[degree]=new.get(degree,Z)-root*value
            polynomial=new
    assert [polynomial.get(i,Z) for i in range(5)]==list(reversed(cp))
    all_roots.update(roots)
assert all_roots=={W,W**9,W**17}
equations=algebra_equations(C,W**9)
peer=read('rprime-nonpointed-algebra-v1.json')['branches'][9]
basis=[[dec(x) for x in row] for row in peer['linear_basis']]
linear=[p for key,p in equations.items() if key[3]==0]
matrix=DomainMatrix([[p.get((i,),Z) for i in range(32)] for p in linear],(len(linear),32),K)
assert len(matrix.rref()[1])==20
assert len(DomainMatrix(basis,(12,32),K).rref()[1])==12
sub={i:{(j,):row[i] for j,row in enumerate(basis) if row[i]} for i in range(32)}
assert all(not substitute(p,sub) for p in linear)
certificate=read('rprime-algebra-branch-certificates-v1.json')
zero_sub={i:{mon:c for mon,c in p.items() if mon!=(4,)} for i,p in sub.items()}
total={}
for rec in certificate['missing_zero_chart']['original_source_combination']:
    poly=substitute(equations[tuple(rec['coordinate'])],zero_sub)
    assert poly==load_poly(rec['restricted_polynomial'])
    for mon,c in poly.items(): plus(total,mon,dec(rec['coefficient'])*c)
assert total=={():O}
# Independently regenerate the full nonzero-chart elimination from original F.
original=[substitute(p,sub) for p in equations.values()]
replacements={4:{():O}}; rounds=[]
for _ in range(12):
    reduced=row_reduce([substitute(p,replacements) for p in original])
    linear=[p for p in reduced if max(map(len,p))<=1]
    assert not any(set(p)=={()} for p in linear)
    rounds.append((len(reduced),len(linear)))
    if not linear: break
    new={}
    for p in linear:
        pivot=next(m for m in p if m)
        new[pivot[0]]={m:-c/p[pivot] for m,c in p.items() if m!=pivot}
    replacements={i:substitute(p,new) for i,p in replacements.items()}|new
else: raise AssertionError('elimination did not finish')
stored=read('rprime-algebra-elimination-gauge4-v1.json')
decode_terms=lambda terms:{tuple(t['monomial']):dec(t['coefficient']) for t in terms}
assert replacements=={int(i):decode_terms(p) for i,p in stored['substitutions'].items()}
assert reduced==[decode_terms(p) for p in stored['remaining_equations']]
assert len(reduced)==1 and set(reduced[0])=={(),(11,),(11,11)}
assert reduced[0][(11,)]**2-4*reduced[0][()]*reduced[0][(11,11)] != Z
log('algebra_coverage', original_equations=len(equations), cup_roots=[1,9,17], zero_chart_combination_terms=len(certificate['missing_zero_chart']['original_source_combination']), nonzero_chart_rounds=rounds, remaining_quadratic_distinct_roots=True)

for power in (1,17):
    eqs=algebra_equations(C,W**power)
    ls=[p for key,p in eqs.items() if key[3]==0]
    lm=DomainMatrix([[p.get((i,),Z) for i in range(32)] for p in ls],(len(ls),32),K)
    null=lm.nullspace().to_list()
    replacement={i:{(j,):row[i] for j,row in enumerate(null) if row[i]} for i in range(32)}
    consequences=row_reduce([substitute(p,replacement) for p in eqs.values()])
    assert {():O} in consequences
log('other_cup_branches', excluded=[1,17], method='Complete linear kernel followed by original-F polynomial row consequences')

# Recontract each selected tensorator equation from F; replay every row witness.
scalar=sorted(k for k,n in C.N.items() if n==1 and 0 not in k[:2])
si={v:i for i,v in enumerate(scalar)}
multi=sorted(k for k,n in C.N.items() if n>1)
gi={key:i for i,key in enumerate((v,r,c) for v in multi for r in range(C.N[v]) for c in range(C.N[v]))}
phases=[O,W**6,-O,-W**6]
spans=read('rprime-symmetry-source-spans-v1.json')
counts=[]
for record in spans['records']:
    raw=read(record['source']); sigma=raw['permutation']; sources=[]
    def vertex(a,b,c,i,j):
        if C.n(a,b,c)==1:
            return {():phases[raw['scalar_phases'][si[a,b,c]]]} if (a,b,c) in si else {():O}
        term=raw['coordinate_mapping'][gi[(a,b,c),i,j]]
        return {} if term is None else {(term[0],):phases[term[1]]}
    for key,stored_poly in raw['independent_source_equations']:
        a,b,c,d,e,f,alpha,beta,gamma,delta=key; poly={}
        for i,j in product(range(C.n(a,b,e)),range(C.n(e,c,d))):
            value=C.f(*(tuple(sigma[q] for q in (a,b,c,d,e,f))+(i,j,gamma,delta)))
            for mon,coeff in multiply(vertex(a,b,e,alpha,i),vertex(e,c,d,beta,j)).items(): plus(poly,mon,value*coeff)
        for k,l in product(range(C.n(b,c,f)),range(C.n(a,f,d))):
            value=C.f(a,b,c,d,e,f,alpha,beta,k,l)
            for mon,coeff in multiply(vertex(b,c,f,k,gamma),vertex(a,f,d,l,delta)).items(): plus(poly,mon,-value*coeff)
        assert poly==load_poly(stored_poly)
        sources.append(poly)
    for proof in record['proofs']:
        total={}
        for j,coeff in proof['source_combination']:
            for mon,value in sources[j].items(): plus(total,mon,dec(coeff)*value)
        assert total==load_poly(proof['polynomial'])
    counts.append(dict(equations=len(sources),proofs=len(record['proofs']),constant_one=record['constant_one']))
log('tensorator_source_certificates', charts=counts, equations=sum(x['equations'] for x in counts))

# Recover scalar torus component count from original scalar F equations.
integer_rows=set()
for key in C.F:
    a,b,c,d,e,f,*_=key
    if sum(x>=4 for x in (a,b,c))>2 or not C.f(*key): continue
    vertices=[(a,b,e),(e,c,d),(b,c,f),(a,f,d)]
    if any(C.N[v]!=1 for v in vertices): continue
    row=[0]*len(scalar)
    for vertex,sign in zip(vertices,(1,1,-1,-1)):
        if vertex in si: row[si[vertex]]+=sign
    integer_rows.add(tuple(row))
integer=S.Matrix(sorted(integer_rows))
smith=smith_normal_form(integer,domain=S.ZZ)
diagonal=[abs(int(smith[i,i])) for i in range(min(smith.shape)) if smith[i,i]]
weights=S.Matrix([[int(a==x)+int(b==x)-int(c==x) for x in range(1,6)] for a,b,c in scalar])
assert integer*weights==S.zeros(integer.rows,5)
assert weights.rank()==len(scalar)-len(diagonal)==5
assert S.prod(diagonal)==2
ring_maps=[(0,)+p for p in permutations(range(1,6)) if all(C.N.get(tuple(((0,)+p)[i] for i in key),0)==n for key,n in C.N.items())]
assert len(ring_maps)==4
cycle=read('rprime-field-invariants-v1.json')['scalar_cycle_i']
cycle_values=[]
for sigma in ring_maps:
    value=O; exponents=[0]*len(scalar)
    for term in cycle:
        key=term['coordinate']; exponent=term['exponent']
        mapped=tuple(sigma[i] for i in key[:6])+tuple(key[6:])
        value*=C.f(*mapped)**exponent
        a,b,c,d,e,f=mapped[:6]
        for vertex,sign in zip([(a,b,e),(e,c,d),(b,c,f),(a,f,d)],(1,1,-1,-1)):
            if vertex in si: exponents[si[vertex]]+=exponent*sign
    assert not any(exponents)
    cycle_values.append(value)
assert cycle_values==[W**6,W**6,-W**6,-W**6]
log('scalar_torus', scalar_variables=len(scalar), integer_rank=len(diagonal), connected_dimension=5, components=2, ring_automorphisms=4, excluded_by_exact_cycle=2)

# Two representatives suffice over C*: the weight-image is the connected
# kernel and the integer kernel has exactly two components. Check the full
# mixed linear kernel, not a monomial/phase ansatz for matrix vertices.
mixed=read('rprime-symmetry-mixed-v1.json')
mixed_counts=[]
for permutation_record in mixed['cases'][:2]:
    sigma=permutation_record['permutation']
    for case_index,case in enumerate(permutation_record['cases'][:2]):
        sc=case['scalar_phases']; rows=[]
        scalar_checks=0; additional_scalar_failures=0
        for key in C.F:
            a,b,c,d,e,f,*_=key
            vertices=[(a,b,e),(e,c,d),(b,c,f),(a,f,d)]
            if any(C.N[v]!=1 for v in vertices): continue
            values=[phases[sc[si[v]]] if v in si else O for v in vertices]
            mapped=tuple(sigma[i] for i in key[:6])+tuple(key[6:])
            agrees=values[0]*values[1]*C.f(*mapped)==values[2]*values[3]*C.f(*key)
            if sum(x>=4 for x in (a,b,c))<=2:
                assert agrees, ('scalar_particular',sigma,case_index,key)
                scalar_checks+=1
            else:
                additional_scalar_failures+=not agrees
        for key in C.F:
            a,b,c,d,e,f,alpha,beta,gamma,delta=key
            if sum(x>=4 for x in (a,b,c))!=2 or d<4: continue
            poly={}
            def tree(v1,r1,c1,v2,r2,c2):
                term={():O}
                for v,r,c in ((v1,r1,c1),(v2,r2,c2)):
                    if C.N[v]==1: term=multiply(term,{():phases[sc[si[v]]] if v in si else O})
                    else: term=multiply(term,{(gi[v,r,c],):O})
                return term
            for i,j in product(range(C.n(a,b,e)),range(C.n(e,c,d))):
                value=C.f(*(tuple(sigma[q] for q in (a,b,c,d,e,f))+(i,j,gamma,delta)))
                for mon,coeff in tree((a,b,e),alpha,i,(e,c,d),beta,j).items(): plus(poly,mon,value*coeff)
            for k,l in product(range(C.n(b,c,f)),range(C.n(a,f,d))):
                value=C.f(a,b,c,d,e,f,alpha,beta,k,l)
                for mon,coeff in tree((b,c,f),k,gamma,(a,f,d),l,delta).items(): plus(poly,mon,-value*coeff)
            assert all(len(m)==1 for m in poly)
            if poly: rows.append([poly.get((i,),Z) for i in range(len(gi))])
        matrix=DomainMatrix(rows,(len(rows),len(gi)),K)
        dimension=len(gi)-len(matrix.rref()[1])
        assert dimension==case['free_parameters']==(8 if case_index==0 else 0)
        mapping=case['coordinate_mapping'] if 'coordinate_mapping' in case else case['mapping']
        candidates=[[Z]*len(gi) for _ in range(dimension)]
        for i,term in enumerate(mapping):
            if term is not None: candidates[term[0]][i]=phases[term[1]]
        if dimension:
            basis_matrix=DomainMatrix(candidates,(dimension,len(gi)),K)
            assert len(basis_matrix.rref()[1])==dimension
            assert matrix.matmul(basis_matrix.transpose()).is_zero_matrix
        mixed_counts.append(dict(permutation=sigma,case=case_index,dimension=dimension,equations=len(rows),necessary_scalar_checks=scalar_checks,additional_scalar_failures=additional_scalar_failures))
log('mixed_matrix_coverage', cases=mixed_counts, arbitrary_complex_entries=True)

# Recover odd internal ends with SymPy, independently of the FLINT certificate.
def block(category,a,b,c,d):
    left,right=category.paths(a,b,c,d)
    return DomainMatrix([[category.f(a,b,c,d,e,f,i,j,k,l) for f,k,l in right] for e,i,j in left],(len(left),len(right)),K)

algebras=[{tuple(map(int,k.split('|'))):dec(v) for k,v in r['multiplication'].items()} for r in read('rprime-nonpointed-exact-algebras-v1.json')['records']]
cap_records=read('rprime-exported-internal-end-v3.json')['records']
for rec in cap_records:
    x=rec['simple']; left,right=D.paths(x,x,x,x)
    inverse=block(D,x,x,x,x).inv().to_list()
    evaluation=O/D.f(x,x,x,x,0,0,0,0,0,0)
    multiplication={}
    for a,b,c in product((0,4,5),repeat=3):
        for i in range(D.n(a,b,c)):
            multiplication[a,b,c,i]=evaluation*inverse[right.index((b,0,0))][left.index((0,0,0))]*D.f(x,x,b,c,a,x,0,i,0,0)
    assert multiplication=={tuple(map(int,k.split('|'))):dec(v) for k,v in rec['multiplication'].items()}
    lam={int(k):dec(v) for k,v in rec['proposed_algebra_isomorphism_to_B0'].items()}
    assert all(lam[c]*v==lam[a]*lam[b]*algebras[0][a,b,c,i] for (a,b,c,i),v in multiplication.items())
    assert any(lam[c]*v!=lam[a]*lam[b]*algebras[1][a,b,c,i] for (a,b,c,i),v in multiplication.items())
log('exported_odd_internal_ends', simples=[r['simple'] for r in cap_records], coordinates_per_simple=39, matches='B0, not B1')

# Reconstruct the fermion's lift in the *exported* gauge. This avoids trusting
# an implicit gauge bridge from the original degree-32 construction records.
central=[dec(v) for v in read('rprime-central-lifts-v1.json')['records'][2]['half_braiding']]
transport=[]
for a,b,d in product(range(12),repeat=3):
    left,right=D.paths(2,a,b,d)
    if not left: continue
    assert left==D.paths(a,2,b,d)[0]
    assert D.paths(a,2,b,d)[1]==D.paths(a,b,2,d)[1]
    assert right==D.paths(a,b,2,d)[0]
    outputs={p[0] for p in right}; assert len(outputs)==1
    c=next(iter(outputs)); n=len(left)
    H=block(D,2,a,b,d).inv().matmul(block(D,a,2,b,d)).matmul(block(D,a,b,2,d).inv()).to_list()
    value=H[0][0]
    assert value and H==[[value if i==j else Z for j in range(n)] for i in range(n)]
    powers={i:int(a==i)+int(b==i)-int(c==i) for i in range(6,12)}
    rhs=O/value
    for i,power in ((a,1),(b,1),(c,-1)):
        if i<6: rhs/=central[i]**power
    transport.append((a,b,d,c,powers,rhs))
relative={6:O}
for _ in range(6):
    for a,b,d,c,powers,rhs in transport:
        q={i:p for i,p in powers.items() if p}
        if sorted(q.values())!=[-1,1]: continue
        missing=[i for i in q if i not in relative]
        if len(missing)!=1: continue
        i=missing[0]; value=rhs
        for j,p in q.items():
            if j!=i: value/=relative[j]**p
        relative[i]=value**q[i]
assert len(relative)==6
squares=set()
for a,b,d,c,powers,rhs in transport:
    for i,p in powers.items(): rhs/=relative[i]**p
    if sum(powers.values())==0: assert rhs==O
    else:
        assert sum(powers.values())==2
        squares.add(rhs)
assert len(squares)==1
square=squares.pop(); t=S.Symbol('t')
factorization=S.Poly.from_dict({(2,):O,(0,):-square},t,domain=K).factor_list()[1]
roots=[-p.rep.nth(0)/p.rep.nth(1) for p,_ in factorization if p.degree()==1]
assert len(roots)==2, 'Lift needs a field extension; do not assume the old gauge'
gamma=central+[roots[0]*relative[i] for i in range(6,12)]
scalar=lambda a,b,c,d:block(D,a,b,c,d).to_list()[0][0]
for a,b,d,c,_,_ in transport:
    lhs=block(D,a,2,b,d).scalarmul(gamma[a]*gamma[b])
    rhs=block(D,2,a,b,d).matmul(block(D,a,b,2,d)).scalarmul(gamma[c])
    assert lhs==rhs
tensor_square=[scalar(2,2,a,a)/scalar(2,a,2,a)*scalar(a,2,2,a)*gamma[a]**2 for a in range(12)]
assert gamma[2]==-O and tensor_square==[O]*12
log('exported_central_fermion', hexagon_blocks=len(transport), self_braiding=-1, central_tensor_order=2, roots_in_export_field=len(roots))
# Negative control: changing one odd half-braiding value must be detected.
mutated=gamma.copy(); mutated[6]+=O
rejected=sum(block(D,a,2,b,d).scalarmul(mutated[a]*mutated[b]) != block(D,2,a,b,d).matmul(block(D,a,b,2,d)).scalarmul(mutated[c]) for a,b,d,c,_,_ in transport)
assert rejected>0
log('negative_control', mutation='one odd half-braiding value plus one', rejected_blocks=rejected, original_evidence_changed=False)

# The standard alpha-induction images x*A: independently recompute actions
# and all image-to-image bimodule Hom dimensions in the exported gauge.
h=lambda x:next(y for y in range(12) if D.n(2,x,y))
images=[]
action_coordinates=0
for x in range(12):
    channels={d:[a for a in (0,2) if D.n(x,a,d)] for d in range(12)}
    channels={d:ls for d,ls in channels.items() if ls}; left={}; right={}
    for d,ls in channels.items():
        target=channels[h(d)]; L=[[Z]*len(ls) for _ in target]; R=[[Z]*len(ls) for _ in target]
        for j,a in enumerate(ls):
            i=target.index(h(a))
            R[i][j]=scalar(x,a,2,h(d))
            L[i][j]=gamma[x]*scalar(x,2,a,h(d))/scalar(2,x,a,h(d))
        left[d],right[d]=L,R
    for d,ls in channels.items():
        n=len(ls)
        dm=lambda rows:DomainMatrix(rows,(n,n),K)
        identity=DomainMatrix([[O if i==j else Z for j in range(n)] for i in range(n)],(n,n),K)
        assert dm(right[h(d)]).matmul(dm(right[d]))==identity.scalarmul(scalar(d,2,2,d))
        assert dm(left[h(d)]).matmul(dm(left[d])).scalarmul(scalar(2,2,d,d))==identity
        assert dm(right[h(d)]).matmul(dm(left[d]))==dm(left[h(d)]).matmul(dm(right[d])).scalarmul(scalar(2,d,2,d))
        action_coordinates+=3*n*n
    images.append((channels,left,right))
dimensions=[]
for x,y in product(range(12),repeat=2):
    A,L,R=images[x]; B,LL,RR=images[y]
    variables=[(d,i,j) for d in A if d in B for i in range(len(B[d])) for j in range(len(A[d]))]
    index={v:i for i,v in enumerate(variables)}; rows=[]
    for source_action,target_action in ((L,LL),(R,RR)):
        for d in A:
            if d not in B: continue
            for i,j in product(range(len(B[h(d)])),range(len(A[d]))):
                row=[Z]*len(variables)
                for k in range(len(B[d])): row[index[d,k,j]]+=target_action[d][i][k]
                for k in range(len(A[h(d)])): row[index[h(d),i,k]]-=source_action[d][k][j]
                rows.append(row)
    dim=len(variables)-len(DomainMatrix(rows,(len(rows),len(variables)),K).rref()[1]) if variables else 0
    assert dim==int(x==y)
    dimensions.append(dim)
log('exported_alpha_homs', action_coordinates=action_coordinates, pairs=len(dimensions), simple_images=sum(dimensions))
log('PASS', scope='Bounded exact audit, not full NF re-verification or universal novelty proof')
