"""Solve every section modulo the prescribed rank-14 torus, exactly."""
from fractions import Fraction as F
import json
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from binary_algebra import rank,pack,bits,parity,echelon,reduce,affine_solve,span
ROOT=Path(__file__).resolve().parents[1]
d=json.loads((ROOT/"results/round3_lift_probe.json").read_text())
l=json.loads((ROOT/"results/round3_rank20_probe.json").read_text())
G=np.array(l['lattice_gram'],dtype=np.int64)
V=np.array(l['toral_vectors'],dtype=np.int64)
toral=[pack(v) for v in V@G]
gauge=echelon([v<<(32*i) for i in range(5) for v in toral])
assert len(gauge)==70
eq=[(int(a),b) for a,b in d['phase_equations']]
assert all(parity(v&a)==0 for v in gauge for a,b in eq)
qb=[]; ext=list(gauge)
for v in d['phase_solution']['kernel']:
    w=reduce(v,echelon(ext))
    if w: qb.append(w); ext.append(w)
assert len(qb)==15
p0=d['phase_solution']['particular']
records=[]
for r in d['fixed_lattice_data']:
    masks=list(map(int,r['phase_linear_masks']));const=int(r['phase_constant'])
    basis=list(map(int,r['basis_binary_masks']));base=int(r['cocycle_character'])
    def char(section,with_constant):
        t=pack([parity(section&m) for m in masks])^(const if with_constant else 0)
        return pack([parity(t&b) for b in basis])^(base if with_constant else 0)
    c0=np.array(bits(char(p0,True),len(basis)),dtype=np.int64)
    cs=np.array([bits(char(q,False),len(basis)) for q in qb],dtype=np.int64).reshape(15,len(basis))
    hi=[[F(x) for x in row] for row in r['inverse_gram']]
    assert all((x*8).denominator==1 for row in hi for x in row)
    A=np.array([[int(8*x) for x in row] for row in hi],dtype=np.int64).reshape(len(basis),len(basis))
    # Numerator here is 16*f = 4*(32-k)+c A c^T.
    value=4*(32-len(basis))+int(c0@A@c0)
    assert value%16==0
    lin=[int(2*c0@A@c+ c@A@c) for c in cs]
    polar=2*cs@A@cs.T
    assert all(x%16==0 for x in lin)
    assert np.all(polar%16==0)
    polynomial=(value//16%2,pack([x//16%2 for x in lin]),
                [pack([int(polar[i,j]//16)%2 if j>i else 0 for j in range(15)]) for i in range(15)])
    mixed=[]
    for shift in map(int,r['toral_character_shifts']):
        delta=np.array(bits(shift,len(basis)),dtype=np.int64)
        val=int(2*c0@A@delta+delta@A@delta)
        coeff=2*cs@A@delta
        assert val%16==0 and np.all(coeff%16==0)
        mixed.append((pack([int(x//16)%2 for x in coeff]),val//16%2))
    records.append(dict(index=r['index'],polynomial=polynomial,mixed=mixed))
mixed=[e for r in records for e in r['mixed']]
s=affine_solve(mixed,15,certificate=True)
out=dict(status="PASS",phase_quotient_dimension=15,mixed_solution=s,
         phase_quotient_basis=[str(x) for x in qb],particular=str(p0),
         type_polynomials=records,certified_rank20=False)
if s['consistent']:
    solutions=[]
    for x in span(s['kernel']):
        x^=s['particular']
        vals=[]
        for r in records:
            constant,linear,rows=r['polynomial']
            val=constant^parity(linear&x)
            for i,row in enumerate(rows):
                if x>>i&1:val^=parity(row&x)
            vals.append(val)
        if not any(vals):solutions.append(x)
    out['type_zero_sections']=solutions
    if solutions:
        choice=solutions[0];section=p0
        for i,v in enumerate(qb):
            if choice>>i&1:section^=v
        assert all(parity(a&section)==b for a,b in eq)
        out.update(certified_rank20=True,section=str(section),
                   generator_phases=[bits(section>>(32*i),32) for i in range(5)])
(ROOT/'results/round3_lift_solution.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(status='PASS',mixed_consistent=s['consistent'],
    mixed_dimension=s.get('dimension'),type_zero_sections=len(out.get('type_zero_sections',[])),
    certified_rank20=out['certified_rank20'])))
