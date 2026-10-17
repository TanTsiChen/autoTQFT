"""Certify frontier winners against exact source fields and Arb intervals.

CSV values are display decimals only. This companion file distinguishes
certified comparisons from unresolved overlaps; no fit is a universal bound.
"""
import collections, csv, json, math
from fractions import Fraction as F
from functools import lru_cache
import sympy as s
from flint import arb, fmpq, fmpq_poly as P
from mine import ROOT, ball, load, values
from wzw_corpus import Cyclo

@lru_cache(None)
def field(L): return Cyclo(L)

def sball(x):
    if x.is_Rational: return arb(int(x.p))/int(x.q)
    if x.is_Add: return sum(map(sball,x.args),arb(0))
    if x.is_Mul:
        ans=arb(1)
        for a in x.args:ans*=sball(a)
        return ans
    if x.is_Pow and x.exp==s.Rational(1,2):return sball(x.base).sqrt()
    if x.is_Pow and x.exp.is_Integer:return sball(x.base)**int(x.exp)
    raise ValueError(str(x))

def lift(poly,L,K):
    return sum((c*K.powers[(i*(K.L//L))%K.L] for i,c in enumerate(poly.coeffs())),P([]))

def compare(a,b):
    Ka,pa,ba=a;Kb,pb,bb=b
    if ba>bb:return 1
    if ba<bb:return -1
    if not Ka and not Kb:
        diff=s.simplify(pa-pb)
        if diff==0:return 0
        if diff.is_positive:return 1
        if diff.is_negative:return -1
    if Ka and Kb:
        if Ka.L==Kb.L and pa==pb:return 0
        K=field(math.lcm(Ka.L,Kb.L))
        if lift(pa,Ka.L,K)==lift(pb,Kb.L,K):return 0
    if Ka and not Kb and pb.is_Rational and pa==P([fmpq(int(pb.p),int(pb.q))]):return 0
    if Kb and not Ka and pa.is_Rational and pb==P([fmpq(int(pa.p),int(pa.q))]):return 0
    return None

def main():
    rows=[r for r in load() if not r.get('number_field')];by={r['id']:r for r in rows}; vals={};features={}
    for r in rows:
        K,b2,D=values(r);vals[r['id']]=(K,b2,ball(b2,K.L) if K else sball(b2))
        integer=(int(b2[0]) if b2.degree()==0 and b2[0].denominator==1 else None) if K else (int(b2) if b2.is_Integer else None)
        features[r['id']]=dict(invertibles=r['invertibles'],N=r.get('fs_exponent'),rank=r['rank'],o=r.get('galois_orbits'),
                               B=r.get('boundary_count'),s=r.get('fusion_subcategory_count'),e=r.get('invertible_exponent'),b2_integer=integer)
    cache={};out=[]
    for f in csv.DictReader((ROOT/'results/frontiers.csv').open()):
        sc,x,y,example=f['scope'],f['x'],f['y'],f['example'];v=F(f['x_value'])
        key=(sc,x,y,v)
        if key not in cache:
            cache[key]=[r for r in rows if ((sc=='all_modular' and r.get('modular',r['family']=='Double')) or r['family']==sc)
                         and features[r['id']].get(x)==v and (y=='b2' or features[r['id']].get(y) is not None)]
        candidates=cache[key]; assert len(candidates)==int(f['sample_count'])
        sign=1 if f['direction']=='max' else -1;ties=[];unresolved=[];violations=[]
        for r in candidates:
            if y=='b2': c=compare(vals[example],vals[r['id']])
            else:
                delta=features[example][y]-features[r['id']][y]; c=(delta>0)-(delta<0)
            if c is None:unresolved.append(r['id'])
            elif c==0:ties.append(r['id'])
            elif c!=sign:violations.append(r['id'])
        assert not violations,(f,violations)
        out.append(dict(scope=sc,x=x,x_value=str(v),y=y,direction=f['direction'],example=example,
                        certified=not unresolved,tie_count=len(ties),unresolved=unresolved,sample_count=len(candidates)))
    data=dict(frontiers=len(out),certified=sum(x['certified'] for x in out),
              conventions='Exact equality in common cyclotomic fields; strict comparisons by certified Arb intervals. SymPy exact radicals for family data. CSV decimals are display values.',
              entries=out)
    (ROOT/'results/frontier_certificates.json').write_text(json.dumps(data,indent=2)+'\n')
    print('certified frontiers',data['certified'],'/',len(out))

if __name__=='__main__':main()
