"""All-genus certificate for each recorded operation using a finite tail bound.

For x_i=D/d_i² and y_a=E/e_a², the cross product at genus g is
sum_(i,a) (x_i-y_a)(x_i*y_a)^(g-1). The largest base is DE and has
positive coefficient |Inv C||Inv D|(D-E). Bound all negative terms
by B*b^(g-1), check the remaining finite prefix exactly.
"""
from collections import Counter
from pathlib import Path
import json
import sympy as s
from exact import Cyclo
from real_cyclo import OrderedReal

R=Path('results');cats={c['name']:c for c in json.loads((R/'categories.json').read_text())}
ops=json.loads((R/'condensations.json').read_text())+json.loads((R/'stress_condensations.json').read_text())
certs=[]
for o in ops:
    name=o['name']
    if o['local_rank']==1:
        certs.append(dict(example=name,certificate='Lagrangian: every parent spectral base D/d_i² >=1',
                          all_genus=True,nonunitary_control='Yang-Lee' in name));continue
    if name.startswith('product_'):
        certs.append(dict(example=name,certificate='Deligne-product closure from component certificates',all_genus=True));continue
    pcat=cats.get(o['parent']);ccat=cats.get(o['child'])
    n=o.get('cyclotomic_order') or (pcat or {}).get('cyclotomic_order') or 4
    F=Cyclo(n);O=OrderedReal(F);zero=F.K.zero
    def squares(values):
        return [F.parse(str(s.simplify(s.sympify(v)**2))) for v in values]
    pp=([F.parse(v) for v in o['parent_dimension_squares']] if 'parent_dimension_squares' in o
        else squares(pcat['dimensions']))
    if 'local_dimension_squares' in o:qq=[F.parse(v) for v in o['local_dimension_squares']]
    elif 'local_dimensions' in o:qq=squares(o['local_dimensions'])
    elif ccat:qq=squares(ccat['dimensions'])
    else:raise AssertionError(('No local dimensions',name))
    D=sum(pp,zero);E=sum(qq,zero);assert O.sign(D-E)>0
    P=Counter(D/v for v in pp);Q=Counter(E/v for v in qq)
    assert all(O.sign(D-v)>=0 for v in P) and all(O.sign(E-v)>=0 for v in Q)
    top=D*E;coeff=F.K.convert(P[D]*Q[E])*(D-E)
    neg=[]
    for u,mu in P.items():
        for v,mv in Q.items():
            if O.sign(u-v)<0:neg.append((u*v,F.K.convert(mu*mv)*(v-u)))
    if not neg:
        certs.append(dict(example=name,certificate='Every coefficient x_i-y_a is nonnegative',all_genus=True,
                          spectral_levels=[len(P),len(Q)]));continue
    b=neg[0][0]
    for u,_ in neg:
        if O.sign(u-b)>0:b=u
    B=sum((v for _,v in neg),zero)
    assert O.sign(top-b)>0
    ratio=b/top;rhs=B;T=0
    while O.sign(coeff-rhs)<0:
        T+=1;rhs*=ratio
        assert T<128,('Tail too long',name)
    prefix=[]
    for t0 in range(T):
        cross=sum((F.K.convert(mu*mv)*(u-v)*(u*v)**t0 for u,mu in P.items() for v,mv in Q.items()),zero)
        val=F.integer(cross);prefix.append(val)
        assert val>=0,('COUNTEREXAMPLE',name,t0+1,val)
    certs.append(dict(example=name,certificate='Exact finite prefix plus dominant-positive-tail bound',all_genus=True,
        cyclotomic_order=n,tail_exponent_T=T,prefix_cross_products=prefix,
        largest_base=F.text(top),largest_base_coefficient=F.text(coeff),
        largest_negative_base=F.text(b),negative_coefficient_sum=F.text(B),
        tail_inequality='c_top >= B*(b/top)^T',
        real_generator_polynomial=str(O.p.as_expr()),isolating_interval=list(map(str,O.interval))))
    print(name,'certified all genera, prefix length',T,flush=True)
(R/'all_genus_certificates.json').write_text(json.dumps(certs,indent=2)+'\n')
print('All-genus certificates:',len(certs),'maximum prefix:',max(c.get('tail_exponent_T',0) for c in certs))
