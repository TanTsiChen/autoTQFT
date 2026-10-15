"""Controls are labelled by the actual structures checked, never as algebras."""
import json
from pathlib import Path
from collections import Counter
from spectra import Cyclo,spectrum,record

F=Cyclo(4);c=F.K.convert
# Full dimension-level induction/restriction matrix, 47 parent simples,
# 63 local and 7 confined modules. Row 0 is the tensor unit.
p=[1,1]+[2]*31+[3]*14
m=[1]*63+[3]*7
b=[[0]*70 for _ in p]
b[0][0]=b[1][0]=1
for j in range(31):b[j+2][2*j+1]=b[j+2][2*j+2]=1
for j in range(7):b[33+2*j][63+j]=b[34+2*j][63+j]=1
assert all(sum(bij*dj for bij,dj in zip(row,m))==di for row,di in zip(b,p))
assert all(sum(b[i][j]*p[i] for i in range(47))==2*m[j] for j in range(70))
assert sum(d*d for d in p)==252
assert sum(d*d for d in m)==126
r=record('formal_full_dimension_branching','FORMAL dimension matrix',spectrum(F,[c(d*d) for d in p]),spectrum(F,[c(1)]*63),F,
    evidence='No fusion product, modular S,T, associator, or algebra structure asserted.',
    parent_dimensions=p,module_dimensions=m,local_columns=list(range(63)),branching=b,algebra_dimension=2,
    identities=['B m = d','B^T d = 2m','D_C=252=4 D_D','D_M=126=D_C/2','B_0j=delta_0j'],
    obstruction='If all 63 local simples were invertible, Z2 defect fusion imposes additional constraints absent here.')
assert r['certificate']['status']=='FAIL' and r['cross_g1_to_g3'][0]=='-7056'
# The round-1 modular-pair control: both endpoints are genuine modular categories,
# but the purported relation is only a dimension/Witt shadow.
cats=json.loads(Path('inputs/round1/results/categories.json').read_text())
c0=next(x for x in cats if x['name']=='D(S4)')
r2=record('unrelated_modular_pair_D(S4)_D(C12)','FORMAL relation, realized endpoints',
          spectrum(F,[c(int(d)**2) for d in c0['dimensions']]),spectrum(F,[c(1)]*144),F,
          evidence='Both endpoints realized; no condensation or modular intertwiner claimed.',algebra_dimension=2,
          dimension_identity='576=4*144',Witt_classes='Both zero')
assert r2['cross_g1_to_g3'][0]=='-168912'
# Exact fusion-ring-level analogue: Rep(A5) -> Vec_{C15}, a=2.
# The dimension-two object 1+1 is not connected, so use Rep(S4) -> Vec_C6,
# with the actual dimension-two connected object 1+sign (Fun(S4/A4)).
# Its REAL modules are Rep(A4), not the declared child Vec_C6.
r3=record('fusion_ring_pair_Rep(S4)_Vec_C6','FORMAL relation, realized fusion rings',
          spectrum(F,[c(d*d) for d in [1,1,2,3,3]]),spectrum(F,[c(1)]*6),F,
          evidence='Actual fusion rings and dimension-two connected etale object; child identification intentionally false.',
          algebra_dimension=2,dimension_identity='24=4*6',actual_modules='Rep(A4), dimension 12; symmetric setting has no modular local-dimension formula')
# The square product fails even with a genuine dimension-two algebra object.
ds=[d*e for d in [1,1,2,3,3] for e in [1,1,2,3,3]]
r4=record('fusion_ring_pair_Rep(S4xS4)_Vec_C144','FORMAL relation, realized fusion rings',
          spectrum(F,[c(d*d) for d in ds]),spectrum(F,[c(1)]*144),F,
          evidence='Actual fusion rings and algebra 1+(sign x 1); the proposed child is not its module category.',
          actual_modules='Rep(A4 x S4), dimension 288',algebra_dimension=2)
assert r4['certificate']['status']=='FAIL'
Path('results/formal_controls.json').write_text(json.dumps([r,r2,r3,r4],indent=2)+'\n')
for x in [r,r2,r3,r4]:print(x['name'],x['cross_g1_to_g3'][0],x['certificate']['status'])
