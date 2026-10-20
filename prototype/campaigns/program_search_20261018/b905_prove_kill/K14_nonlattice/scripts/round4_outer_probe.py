"""Necessary orbit bounds for the A1,2^16 D8,1 frontier."""
import ast
import csv
import json
from pathlib import Path
from binary_algebra import rank, span

ROOT = Path(__file__).resolve().parents[1]
Rbasis = [65535] + [sum(((x >> j) & 1) << x for x in range(16)) for j in range(4)]
R = span(Rbasis)
coords = {w:i for i,w in enumerate(R)}
def act(w,p):
    return sum(((w>>i)&1)<<p[i] for i in range(16))

rows=[]
central_mod_z=[]
nonreal=[]
profiles=[('real',2,2,2),('real',3,3,1),('real',4,4,0),
          ('minus',1,2,2),('minus',2,3,1),('minus',3,4,0),
          ('complex',1,2,2),('complex',2,3,1),('complex',3,4,0)]
for row in csv.DictReader((ROOT/'results/round2_affine_outer.tsv').open(),delimiter='\t'):
    gens=[tuple(v-1 for v in p) for p in ast.literal_eval(row['generators'])]
    elems={tuple(range(16))}
    for p in gens:
        elems |= {tuple(p[q[i]] for i in range(16)) for q in list(elems)}
    unseen=set(range(16));masks=[]
    while unseen:
        x=min(unseen);o={p[x] for p in elems};unseen-=o
        masks.append(sum(1<<i for i in o))
    sizes=[m.bit_count() for m in masks];f=sizes.count(1);o=len(masks)
    d=int(row['rank'])
    k=5-rank([coords[act(r,p)^r] for p in gens for r in Rbasis])
    fixedmask=sum(m for m in masks if m.bit_count()==1)
    rshort=(sum(not(r&~fixedmask) for r in R)).bit_length()-1
    square_masks={sum(((r&m).bit_count()%2)<<j for j,m in enumerate(masks)) for r in R}
    aorb=min([2*o]+[2*o-m.bit_count()-(m.bit_count()%2) for m in square_masks])
    pbound=min(15,aorb+5,2*(o-f)+{0:5,2:6,4:7,8:11,16:20}[f]-rshort)
    rows.append(dict(index=int(row['index']),rank=d,central=k,profile=sorted(sizes),
                     projective=pbound,total=pbound+k+d))
    for t in range(1,16):
        if not all(p[x^t]==(p[x]^t) for p in gens for x in range(16)):
            continue
        R0=[r for r in R if ((r>>0)^(r>>t))&1==0]
        assert len(R0)==16
        if int(row['index'])==751:
            kz=5-rank([coords[act(r,p)^r] for p in gens for r in R0])
            assert kz==k==2
            central_mod_z.append(dict(index=751,t=t,central_fixed=k,preimage_fixed_mod_z=kz))
        rs0=(sum(not(r&~fixedmask) for r in R0)).bit_length()-1
        masks0={sum(((r&m).bit_count()%2)<<j for j,m in enumerate(masks)) for r in R0}
        orb0=min([2*o]+[2*o-m.bit_count()-(m.bit_count()%2) for m in masks0])
        for name,s,codim,radical in profiles:
            extra=int((name,s) in (('real',2),('minus',1),('complex',1)))
            # The three four-dimensional profiles may have a nonzero
            # multiplicity-parity term. Kill it at cost one. Globally
            # the paired-parity length-48 code has dimension <=14,
            # recovering that cost; on fixed coordinates also use the
            # all-one square form's Witt bound.
            short=min(f-(f%2),{0:0,2:0,4:2,8:6,16:15}[f]-rs0+codim+extra)
            pb=min(11+codim,orb0,2*(o-f)+short)
            nonreal.append(dict(index=int(row['index']),t=t,kind=name,s=s,rank=d,
                central=k,profile=sorted(sizes),projective=pb,radical=radical,
                extra_parity_restriction=extra,total=k+pb+radical+d))
out=dict(maximum=max(r['total'] for r in rows),boundary=[r for r in rows if r['total']>20],rows=rows,
         nonreal_maximum=max(r['total'] for r in nonreal),
         nonreal_boundary=[r for r in nonreal if r['total']>20],nonreal_rows=nonreal,
         central_mod_z=central_mod_z)
(ROOT/'results/round4_outer_probe.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if not k.endswith('rows')},indent=2))
