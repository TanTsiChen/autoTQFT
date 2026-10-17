"""Verify saved exact invariants and counterexample certificates; never rebuild.

Run in instrMCPdev. Existence is a cited input, not a numeric test result.
"""
import collections, datetime, hashlib, itertools, json, math, pathlib
from fractions import Fraction as F
from functools import lru_cache
import sympy as s
from flint import fmpq, fmpq_poly as P
from wzw_corpus import Cyclo
from mine import ball, load

ROOT = pathlib.Path(__file__).resolve().parents[1]

@lru_cache(None)
def field(L):
    return Cyclo(L)

def verify_row(row):
    r, g = row['rank'], row['invertibles']
    if 'dimension_field_presentation' in row:
        K = field(row['dimension_field_presentation']['conductor_containing_field'])
        parse = lambda x: P([fmpq(v) for v in x])
        hist = [(parse(d), n) for d, n in row['dimension_histogram']] if 'dimension_histogram' in row else [(parse(d), 1) for d in row['dimensions']]
        D, b = parse(row['global_dimension']), parse(row['dmax'])
        assert sum((n*K.mul(d,d) for d,n in hist),P([])) == D, row['id']
        assert sum(n for d,n in hist if d == 1) == g
        assert all(d == b or ball(b-d,K.L)>0 for d,n in hist)
        assert all(ball(d,K.L)>0 for d,n in hist)
    else:
        var = s.Symbol('x')
        nf = row.get('number_field')
        poly = s.sympify(nf['minimal_polynomial']) if nf else None
        def norm(x):
            x=s.simplify(x)
            return s.rem(x,poly,var) if nf else x
        hist = [(s.sympify(d), n) for d,n in row['dimension_histogram']] if 'dimension_histogram' in row else [(s.sympify(d), 1) for d in row['dimensions']]
        D,b=map(s.sympify,[row['global_dimension'],row['dmax']])
        assert norm(sum(n*d*d for d,n in hist)-D)==0, row['id']
        assert sum(n for d,n in hist if norm(d-1)==0)==g
        root=s.CRootOf(poly,2) if nf else None
        for d,n in hist:
            diff=norm(b-d)
            if nf:
                assert d.subs(var,root)>0
                assert diff==0 or diff.subs(var,root)>0
            else:
                assert d>0 and diff>=0
    assert sum(n for d,n in hist)==r
    if row.get('twists'):
        ts=list(map(F,row['twists']))
        assert len(ts)==r
        assert math.lcm(*(t.denominator for t in ts))==row['twist_order']
    if row.get('dimension_twist_histogram'):
        ts=row['dimension_twist_histogram']
        assert sum(n for d_t,n in ts)==r
        assert math.lcm(*(F(d_t[1]).denominator for d_t,n in ts))==row['twist_order']
    if row.get('modular',row['family']=='Double'):
        assert row['universal_grading_order']==g

def counterexamples():
    old=json.loads((ROOT/'results/small_counterexamples.json').read_text())
    A=s.Matrix(old['B1007']['S_times_6'])
    assert A==A.T and A*A==36*s.eye(8)
    assert all(x.is_Rational for x in A)
    dims=list(A.row(0)); assert sum(x*x for x in dims)==36
    assert len(set(dims))+dims.count(1)-1==4<8
    # The standard double construction supplies existence; rational S fixes
    # every Verlinde eigencharacter, hence all 8 canonical Galois orbits.
    cc=F(3*11,11+2); order=(cc/8).denominator
    degree=s.totient(26)//2
    assert (order,degree)==(104,6) and order>16*degree
    # The continuation's product audit finds a smaller WZW witness.
    cc3=F(3*3,3+2); order3=(cc3/8).denominator; degree3=s.totient(10)//2
    assert (order3,degree3)==(40,2) and order3>16*degree3
    assert all((x*x+y*y)%3 != 0 for x,y in itertools.product(range(3),repeat=2) if (x,y)!=(0,0))
    assert 18+36*4+18*9==324 and 3**2>3
    # Recheck the EH certificate, using an independent subset iteration.
    eh=json.loads((ROOT/'results/exotic_center.json').read_text())
    K=field(13); hist=[(P([fmpq(c) for c in d]),n) for d,n in eh['dimension_histogram']]
    sq=[K.mul(d,d) for d,n in hist]; D=P([fmpq(c) for c in eh['global_dimension']])
    passed=[]; total=0
    for tail in itertools.product(*(range(n+1) for d,n in hist[1:])):
        counts=(1,*tail); total+=1
        sub=sum((n*d2 for n,d2 in zip(counts,sq)),P([]))
        quotient=K.mul(D,K.inv(sub))
        if all(c.denominator==1 for c in quotient.coeffs()):
            passed.append(list(counts))
    assert total==eh['subcategory_certificate']['dimension_multiset_candidates_tested']
    assert passed==[p['counts'] for p in eh['subcategory_certificate']['passing']]
    assert len(passed)==2 and eh['boundary_count']==4
    return dict(B1005='9 > 3; anisotropy checked, Morita classification is cited input',
                B1007='8 > 4; rational modular S checked',B1009=f'4 > 2; {total} dimension multisets independently checked',
                B1012='SU(2)_3: 40 > 32; also original SU(2)_11: 104 > 96; exact field-degree and charge formulas')

def main():
    rows=load()
    assert len({r['id'] for r in rows})==len(rows),'duplicate category identifiers'
    for row in rows:
        verify_row(row)
    manifest=json.loads((ROOT/'results/input_manifest.json').read_text())
    for name,digest in manifest.items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    result=dict(verified_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                category_records=len(rows),families=dict(collections.Counter(r['family'] for r in rows)),
                immutable_input_hashes=len(manifest),counterexamples=counterexamples(),
                scope='Exact dimension identities, positive maxima, recorded twist orders, saved counterexample certificates. Existence and Morita classification remain cited inputs; this is not a construction of F/R symbols.')
    (ROOT/'results/saved_verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
