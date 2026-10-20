"""Read-only verification and conservative rank bounds for the outer envelope."""
import ast
from collections import Counter
import csv
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def rank2(rows):
    piv={}
    for v in rows:
        while v:
            p=v.bit_length()-1
            if p in piv:v^=piv[p]
            else:piv[p]=v;break
    return len(piv)
def act(v,m):
    out=0
    for i in range(4):
        if v>>i&1:
            out^=sum(int(x)<<j for j,x in enumerate(m[i]))
    return out
torus=json.loads((ROOT/"results/round3_torus_group.json").read_text())
lookup={tuple(x["root_permutation"]):x for x in torus["elements"]}
# The two-dimensional radical in D4/2D4 is also the center of the derived group.
radical={0,12,5,9}
assert all(act(v,x["torus_two_torsion_matrix"]) in radical
           for x in torus["elements"] for v in radical)
rows=[]
for row in csv.DictReader((ROOT/"results/round3_outer.tsv").open(),delimiter="\t"):
    gens=[tuple(p) for p in ast.literal_eval(row["generators"])]
    def compose(p,q):return tuple(q[i-1] for i in p)
    identity=tuple(range(1,29))
    assert all(compose(g,g)==identity for g in gens)
    assert all(compose(g,h)==compose(h,g) for g in gens for h in gens)
    elements={identity}
    for g in gens:elements|={compose(g,h) for h in elements}
    d=int(row["rank"])
    assert len(elements)==1<<d
    matrices=[lookup[g[:24]]["torus_two_torsion_matrix"] for g in gens]
    fixed=[v for v in range(16) if all(act(v,m)==v for m in matrices)]
    k=(len(fixed)).bit_length()-1
    assert len(fixed)==1<<k
    triality=any(act(v,m)!=v for m in matrices for v in radical)
    unseen=set(range(25,29)); sizes=[]
    while unseen:
        i=min(unseen); o={g[i-1] for g in elements}; unseen-=o;sizes.append(len(o))
    assert sorted(sizes)==ast.literal_eval(row["profile"])
    f=sizes.count(1); t=len(sizes)-f
    # For f=2, the inner anomaly-free fixed-coordinate kernel has
    # projective bound seven; proved separately in round3_d4_pair.json.
    fixed_projective={0:0,2:7,4:14}[f]
    if triality:
        # On a singleton the outer diagram involution forces real signs;
        # the common vector-center commutator gives a symplectic bound 3f.
        fixed_projective=3*f
    bound=k+fixed_projective+6*t+d
    rows.append(dict(index=int(row["index"]),outer_rank=d,profile=sorted(sizes),
                     torus_fixed_rank=k,nontrivial_common_triality=triality,
                     projective_bound=fixed_projective+6*t,full_rank_upper_bound=bound,
                     generators=[list(g) for g in gens]))
result=dict(status="PASS",envelope_order=4608,elementary_sylow_classes=len(rows),
            upper_bound=max(r["full_rank_upper_bound"] for r in rows),
            histogram=dict(Counter(r["full_rank_upper_bound"] for r in rows)),
            rows=rows,scope="Necessary outer envelope; neither lifting nor exact full rank is asserted.")
(ROOT/"results/round3_outer_bounds.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps({k:result[k] for k in ("status","elementary_sylow_classes","upper_bound","histogram")}))
