"""The intrinsic Lambda_2 pair modules cut down the outer envelope."""
from itertools import permutations
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
torus=json.loads((ROOT/"results/round3_torus_group.json").read_text())
glue=json.loads((ROOT/"results/round2_d4_frontier.json").read_text())["realized_unresolved"]["glue_generators"]
def add(x,y):return tuple((a+b)%(8 if i<4 else 2) for i,(a,b) in enumerate(zip(x,y)))
C={(0,)*8}
for g in map(tuple,glue):
    cyc={(0,)*8};x=g
    while x not in cyc:cyc.add(x);x=add(x,g)
    C={add(a,b) for a in C for b in cyc}
def part(v):return min(v,v^15)
parts=[3,5,6]
phi={}
for x in C:
    if any(a%2 for a in x[:4]):continue
    s=sum(((a//2)%2)<<i for i,a in enumerate(x[:4]))
    if s.bit_count()!=2:continue
    y=sum(a<<i for i,a in enumerate(x[4:]))
    assert y.bit_count()==2
    i,j=part(s),part(y)
    assert phi.setdefault(i,j)==j
assert set(phi)==set(phi.values())==set(parts)
def onpart(s,p):return part(sum(((s>>i)&1)<<p[i] for i in range(4)))
records=[]; allowed=[]
for idx,t in enumerate(torus["elements"]):
    a=t["matrix_twice"]
    tau={}
    for s in parts:
        v=[(s>>i)&1 for i in range(4)]
        w=[sum(v[i]*a[i][j] for i in range(4)) for j in range(4)]
        assert all(x%2==0 for x in w)
        tau[s]=part(sum(((x//2)%2)<<i for i,x in enumerate(w)))
    assert set(tau.values())==set(parts)
    for p in permutations(range(4)):
        if all(phi[onpart(s,p)]==tau[phi[s]] for s in parts):
            allowed.append(t["root_permutation"]+[25+x for x in p])
            records.append([idx,list(p)])
assert len(allowed)==4608
(ROOT/"results/round3_module_outer.json").write_text(json.dumps(dict(status="PASS",
    order=len(allowed),pair_charge_correspondence=phi,elements=records,
    scope="Necessary module stabilizer; surjectivity and splitting are not assumed."),indent=2)+"\n")
(ROOT/"results/round3_module_outer.g").write_text("G := Group(List("+str(allowed)+",PermList));\n")
print(json.dumps(dict(status="PASS",module_outer_envelope_order=len(allowed),pair_charge_correspondence=phi)))
