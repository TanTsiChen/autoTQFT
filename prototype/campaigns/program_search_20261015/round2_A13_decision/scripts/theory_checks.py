"""Symbolic fusion-family obstruction and a failed natural strengthening."""
from pathlib import Path
from collections import Counter
import json
import sympy as s
from spectra import Cyclo,moment
n,h=s.symbols('n h',positive=True)
r=2+(n*h-1)/2+2+(h-1)/2
inverse_squares=2+(n*h-1)/8+2/n+(h-1)/(8*n)
cross=s.factor((n*h)**2*(4*inverse_squares-r))
assert s.simplify(cross-n*h*h*(9*n+15-h*(n-1))/2)==0
assert cross.subs({n:9,h:15})==-24300
family=dict(construction='(TY(Z_n) x Vec_Z_h)^Z2, simultaneous inversion; n,h odd and n>1',
            distinguished_child='Vec_(Z_n x Z_h)',parent_rank=str(s.factor(r)),
            genus_one_cross_product=str(cross),failure_condition='h*(n-1) > 9*n+15',
            checked_instance={'n':9,'h':15,'delta0':-24300},
            evidence='Realized fusion analogue, not a modular condensation')
r0=next(x for x in json.loads(Path('results/exceptional.json').read_text()) if x['name']=='E6_SU2_10')
F=Cyclo(r0['certificate']['field_order'])
P=Counter({F.parse(x['base']):x['multiplicity'] for x in r0['parent_spectrum']})
Q=Counter({F.parse(x['base']):x['multiplicity'] for x in r0['child_spectrum']})
curv=[]
for t in range(10):
    a,b,c=[F.integer(moment(P,t+j,F)) for j in range(3)]
    u,v,w=[F.integer(moment(Q,t+j,F)) for j in range(3)]
    value=a*c*v*v-b*b*u*w
    curv.append(dict(g=t+1,numerator=value,parent_moments=[a,b,c],child_moments=[u,v,w]))
    if value<0:break
assert curv[-1]['numerator']<0
Path('results/theory_checks.json').write_text(json.dumps(dict(fusion_family=family,
   relative_logconvexity=dict(operation=r0['name'],status='FALSE',inequality='R_(g+2) R_g >= R_(g+1)^2',
                             checked_genera=curv,caveat='This refutes a strengthening, not A13')),indent=2)+'\n')
print('Fusion family:',cross)
print('Relative log-convexity failure:',curv[-1])
