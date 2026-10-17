"""Exact tests of audited envelopes, plus empirical pair/triple frontiers."""
import csv,json,math,pathlib
from fractions import Fraction as F
import sympy as s
from flint import arb,fmpq,fmpq_poly as P
from wzw_corpus import Cyclo
ROOT=pathlib.Path(__file__).resolve().parents[1]

def ball(poly,L):
    return sum((arb(v)*(2*arb.pi()*i/L).cos() for i,v in enumerate(poly.coeffs())),arb(0))

def load():
    rows=[]
    for filename in ['groups.jsonl','wzw.jsonl','families.jsonl']:
        p=ROOT/'results'/filename
        if p.exists(): rows += [json.loads(x) for x in p.read_text().splitlines()]
    p=ROOT/'results'/'exotic_center.json'
    if p.exists(): rows.append(json.loads(p.read_text()))
    return rows

def values(row):
    """Return b^2, Delta as exact SymPy scalars or FLINT field elements."""
    if 'dimension_field_presentation' in row:
        L=row['dimension_field_presentation']['conductor_containing_field']; K=Cyclo(L)
        b=P([fmpq(x) for x in row['dmax']]); D=P([fmpq(x) for x in row['global_dimension']]); return K,K.mul(b,b),D
    if row.get('number_field'): return None,None,None # nonmodular EH records, excluded from these claims
    return None,s.sympify(row['dmax'])**2,s.sympify(row['global_dimension'])

def main():
    rows=load(); checks=[]
    for row in rows:
        modular=row.get('modular',row['family']=='Double')
        if not modular: continue
        K,b2,D=values(row); r=row['rank']; g=row['invertibles']
        if r>g:
            if K:
                a=3*g*b2-P([r]); v=K.mul(a,a)-5*g*g*K.mul(b2,b2)
                av=ball(a,K.L); vv=ball(v,K.L)
                verdict='PASS' if av>0 and (not v or vv>0) else ('FAIL' if av<0 or vv<0 else 'UNRESOLVED_INTERVAL')
                ratio=float(arb(r)/(g*ball(b2,K.L)))
                witness={'a_coefficients':[str(x) for x in a.coeffs()], 'squared_gap_coefficients':[str(x) for x in v.coeffs()],'L':K.L}
            else:
                a=s.simplify(3*g*b2-r); v=s.simplify(a*a-5*g*g*b2*b2)
                verdict='PASS' if a>0 and v>=0 else 'FAIL'
                ratio=float(r/(g*b2)); witness={'a':str(a),'squared_gap':str(v)}
            checks.append(dict(card='B1001',id=row['id'],verdict=verdict,ratio_approx=ratio,exact=witness))
        weak=(D.degree()==0 and D[0].denominator==1) if K else D.is_Integer is True
        if weak:
            N=row.get('fs_exponent'); e=row.get('invertible_exponent')
            if N is None or e is None:
                checks.append(dict(card='B1006',id=row['id'],verdict='NOT_TESTED',reason='missing exponent or invertible group exponent')); continue
            gap=4*e*b2-(P([N]) if K else N)
            if K:
                v=ball(gap,K.L); verdict='PASS' if not gap or v>0 else ('FAIL' if v<0 else 'UNRESOLVED_INTERVAL')
                exact={'gap_coefficients':[str(x) for x in gap.coeffs()],'L':K.L}
                ratio=float(arb(N)/(4*e*ball(b2,K.L)))
            else:
                gap=s.simplify(gap); verdict='PASS' if gap>=0 else 'FAIL'; exact={'gap':str(gap)}; ratio=float(N/(4*e*b2))
            checks.append(dict(card='B1006',id=row['id'],verdict=verdict,ratio_approx=ratio,exact=exact))
    out=ROOT/'results'/'envelope_tests.json';out.write_text(json.dumps(checks,indent=2))
    for card in ['B1001','B1006']:
        cs=[x for x in checks if x['card']==card]
        print(card,{v:sum(x['verdict']==v for x in cs) for v in sorted(set(x['verdict'] for x in cs))})
        print('largest ratios',[(x['id'],x['ratio_approx']) for x in sorted([x for x in cs if 'ratio_approx' in x],key=lambda x:x['ratio_approx'],reverse=True)[:12]])
    # Meaningful fixed-x frontiers: no global-dimension/rank pair is permitted.
    pools=[]
    for row in rows:
        if row.get('number_field'): continue
        K,b2,D=values(row)
        b2approx=float(ball(b2,K.L)) if K else float(b2.evalf())
        b2integer=(int(b2[0]) if b2.degree()==0 and b2[0].denominator==1 else None) if K else (int(b2) if b2.is_Integer else None)
        p=dict(id=row['id'],family=row['family'],modular=row.get('modular',row['family']=='Double'),rank=row['rank'],invertibles=row['invertibles'],b2=b2approx,
               b2_integer=b2integer,e=row.get('invertible_exponent'),N=row.get('fs_exponent'),o=row.get('galois_orbits'),B=row.get('boundary_count'),s=row.get('fusion_subcategory_count'))
        pools.append(p)
    pairs=[('invertibles','b2'),('N','b2'),('N','rank'),('o','rank'),('o','invertibles'),('B','b2'),('s','B'),('e','N'),('e','b2'),('b2_integer','N'),('o','s')]
    frontiers=[]
    for x,y in pairs:
        for scope in ['all_modular','Rep','Double','WZW','pointed','twisted_elementary']:
            ps=[p for p in pools if p[x] is not None and p[y] is not None and ((scope=='all_modular' and p['modular']) or p['family']==scope)]
            for v in sorted({p[x] for p in ps}):
                subset=[p for p in ps if p[x]==v]
                for direction in ['min','max']:
                    win=(min if direction=='min' else max)(subset,key=lambda p:p[y])
                    frontiers.append(dict(scope=scope,x=x,x_value=v,y=y,direction=direction,value=win[y],example=win['id'],sample_count=len(subset),comparison='b2 values displayed numerically; exact source expressions retained'))
    with (ROOT/'results'/'frontiers.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(frontiers[0]));w.writeheader();w.writerows(frontiers)
    triples=[]
    by={}
    for p in pools:
        if p['b2_integer'] is None: continue
        by.setdefault((p['family'],p['invertibles'],p['b2_integer']),[]).append(p)
    for (fam,g,b2),ps in sorted(by.items()):
        win=max(ps,key=lambda p:p['rank']);triples.append(dict(family=fam,g=g,b2=b2,max_rank=win['rank'],example=win['id'],sample_count=len(ps)))
    (ROOT/'results'/'triple_frontiers.json').write_text(json.dumps(triples,indent=2))

if __name__=='__main__':main()
