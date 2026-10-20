"""Exhaust normalized A7^4 A1^4 glue; certify five-A7 obstructions."""
from collections import Counter
from fractions import Fraction as F
from itertools import product, permutations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
zero = (0,)*8
def add(x,y): return tuple((a+b) % (8 if i<4 else 2) for i,(a,b) in enumerate(zip(x,y)))
def neg(x): return tuple((-a) % (8 if i<4 else 2) for i,a in enumerate(x))
def q(x): return (7*sum(a*a for a in x[:4])+4*sum(x[4:])) % 16
def b(x,y): return (7*sum(a*c for a,c in zip(x[:4],y[:4]))+4*sum(a*c for a,c in zip(x[4:],y[4:]))) % 8
def norm8(x): return sum(a*(8-a) for a in x[:4])+4*sum(x[4:])
def span(gs):
    s={zero}
    for g in gs:
        cyc={zero}; x=g
        while x not in cyc: cyc.add(x); x=add(x,g)
        s={add(a,c) for a in s for c in cyc}
    return s

g0=(1,1,1,1,1,0,0,0)
torsion_gens=[tuple(4*int(i==j) for i in range(4))+(1,1,1,1) for j in range(4)]
torsion=span(torsion_gens)
assert len(torsion)==16
H=span([g0]+torsion_gens)
assert len(H)==64
ambient=list(product(range(8),repeat=4))
perp={x+y for x in ambient for y in product(range(2),repeat=4)
      if all(b(x+y,g)==0 for g in [g0]+torsion_gens)}
assert len(perp)==1024
unseen=set(perp); cosets=[]; which={}
while unseen:
    r=min(unseen); c={add(r,h) for h in H}
    i=len(cosets)
    for x in c: which[x]=i
    cosets.append(c); unseen-=c
assert len(cosets)==16
reps=[min(c) for c in cosets]
assert reps[0]==zero
plus=[[which[add(x,y)] for y in reps] for x in reps]
qv=[q(x) for x in reps]
lagrangians=set()
for i,j in product(range(16),repeat=2):
    sub={0}
    for g in (i,j):
        cyc={0}; x=g
        while x not in cyc:cyc.add(x); x=plus[x][g]
        sub={plus[a][c] for a in sub for c in cyc}
    if len(sub)==4 and all(qv[k]==0 for k in sub):lagrangians.add(tuple(sorted(sub)))
glues=[set().union(*(cosets[i] for i in s)) for s in sorted(lagrangians)]
assert glues
for c in glues:
    assert len(c)==256 and all(q(x)==0 for x in c)
    assert min(norm8(x) for x in c if x!=zero)>=32
    assert {x for x in c if add(x,x)==zero}==torsion
    # The projection to the A1 discriminants is surjective.
    assert len({x[4:] for x in c})==16
    assert {x[:4] for x in c if x[4:]==(0,)*4}=={
        x[:4] for x in c if all(a%2==0 for a in x[:4]) and x[4:]==(0,)*4}

# Stabilizing the normalized H is sufficient to prove equivalence of all
# normalized candidates; no assertion of the entire isometry group is needed.
lookup={frozenset(c):i for i,c in enumerate(glues)}
orbits=[]; unseen=set(range(len(glues)))
def act(x,pa,py,signs):
    return tuple((signs[i]*x[pa[i]])%8 for i in range(4))+tuple(x[4+py[i]] for i in range(4))
stabilizers=[]
for pa,py,sgn in product(permutations(range(4)),permutations(range(4)),product((1,-1),repeat=4)):
    if all(act(g,pa,py,sgn) in H for g in [g0]+torsion_gens):
        stabilizers.append((pa,py,sgn))
while unseen:
    start=min(unseen); orb=set()
    for pa,py,sgn in stabilizers:
        c=frozenset(act(x,pa,py,sgn) for x in glues[start])
        assert c in lookup
        orb.add(lookup[c])
    assert start in orb
    orbits.append(sorted(orb)); unseen-=orb

prior=json.loads((ROOT/"results/round2_d4_frontier.json").read_text())["realized_unresolved"]["glue_generators"]
prior=span([tuple(g) for g in prior])
assert frozenset(prior) in lookup
# Diagonal A7 signs preserving the original glue are global only.
diag=[s for s in product((1,-1),repeat=4)
      if all(act(tuple(g),range(4),range(4),s) in prior for g in
             json.loads((ROOT/"results/round2_d4_frontier.json").read_text())["realized_unresolved"]["glue_generators"])]
assert len(diag)==2
projection={x[:4] for x in prior}
pure={x[:4] for x in prior if x[4:]==(0,)*4}
square_preimage={a for a in ambient if tuple(2*x%8 for x in a) in pure}
assert projection==square_preimage

# Independent exact element checks underlying the charge-40 exclusions.
odd_patterns=set(); torsion_patterns=set()
for a in product(range(8),repeat=5):
    a_term=7*sum(x*x for x in a)
    for w in range(6):
        if (a_term+4*w)%16==0:
            odd_patterns.add(tuple(x%2 for x in a))
    if all(x in (0,4) for x in a):
        for d,y in product(range(4),range(2)):
            if (a_term+8*int(d!=0)+4*y)%16==0:
                torsion_patterns.add((d,y))
assert {sum(x) for x in odd_patterns}=={0,4}
assert torsion_patterns=={(0,0)}
nonzero=[x for x in odd_patterns if any(x)]
assert all(sum(a*b for a,b in zip(x,y))%2==1 for x in nonzero for y in nonzero if x!=y)

family=[]
for charge in (32,40):
    for m in range(1,charge//7+1):
        a=charge-7*m
        budget=(3*m+a)//2
        max_k=1 if m>=4 else 0
        types=[(k,l,budget-3*k-2*l) for k in range(max_k+1) for l in range(m-k+1)
               if budget-3*k-2*l>=0]
        dmin=min(sum(t) for t in types)
        pure_dimension=max(0,dmin-m)
        griesmer=sum((8+(1<<i)-1)//(1<<i) for i in range(pure_dimension))
        reason=('even-residue radical forces new roots' if m<4 else
                'pure A1 Griesmer obstruction' if griesmer>a else
                'five-A7 torsion obstruction' if m==5 else 'unique realized glue')
        family.append(dict(c=charge,A7_factors=m,A1_factors=a,
                           minimum_torsion_dimension=dmin,pure_A1_dimension_lower=pure_dimension,
                           Griesmer_required_length=griesmer,verdict=reason))
assert [r for r in family if r['verdict']=='unique realized glue']==[r for r in family if r['c']==32 and r['A7_factors']==4]
assert next(r for r in family if r['c']==40 and r['A7_factors']==4)['Griesmer_required_length']==14
out=dict(status="PASS",normalized_base_order=64,quotient_order=16,
         normalized_lagrangians=[list(s) for s in sorted(lagrangians)],
         normalized_glue_count=len(glues),stabilizer_order=len(stabilizers),
         glue_isometry_orbits=orbits,original_glue_index=lookup[frozenset(prior)],
         glue_generators=[list(g) for g in [g0]+torsion_gens],
         additional_generators=[[list(reps[i]) for i in s if i] for s in sorted(lagrangians)],
         a7_diagonal_signs=diag,center_square_preimage_equals_glue_projection=True,
         glue_projection_order=len(projection),pure_a7_glue_order=len(pure),
         c40_five_a7_odd_residue_patterns=[list(x) for x in sorted(odd_patterns)],
         c40_a7_five_d4_a1_torsion_companions=[list(x) for x in sorted(torsion_patterns)],
         excluded_exact_root_systems=["A7^4 A1^12","A7^5 A1^5","A7^5 D4 A1","A7^5 A2^2 A1"],
         full_root_D4_plus_abelian_family=family,
         scope="Charge-40 exclusions also use the torsion-dimension proof in the report.")
(ROOT/"results/round3_glue.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps({k:out[k] for k in ("status","normalized_glue_count","glue_isometry_orbits","excluded_exact_root_systems")}))

if __name__=="__main__": pass
