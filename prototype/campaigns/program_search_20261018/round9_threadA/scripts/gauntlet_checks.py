"""Exact twisted-cyclic checks and symbolic all-family coverage ledger."""
from pathlib import Path
from itertools import product
from math import gcd,lcm
import json
import sys
import sympy as s

assert 'instrMCPdev' in sys.executable
out=Path('results')
rows=[];cocycle_equations=0
for n in range(1,61):
    # Multiplying the generator cocycle exponent by a gives every H^3 class.
    omega=lambda x,y,z: x*((y+z)//n)
    if n<=12:
        for w,x,y,z in product(range(n),repeat=4):
            defect=omega(x,y,z)+omega(w,(x+y)%n,z)+omega(w,x,y)-omega((w+x)%n,y,z)-omega(w,x,(y+z)%n)
            assert defect%n==0
            cocycle_equations+=1
    carries={}
    for g in range(n):
        order=n//gcd(n,g)
        carries[g]=sum((((j*g)%n)+g)//n for j in range(order))
        assert carries[g]==g//gcd(n,g)
    for a in range(n):
        orders=[]
        for g in range(n):
            order=n//gcd(n,g)
            restricted_class_order=n//gcd(n,a*g*carries[g])
            orders.append(order*restricted_class_order)
        E=lcm(*orders)
        assert E==n*n//gcd(n,a)
        assert (n*n)%E==0
        rows.append({"n":n,"cocycle_class":a,"E":E,"D_pointed":n,"D_double":n*n})
(out/'twisted_cyclic.json').write_text(json.dumps({"cocycles":len(rows),"cocycle_equations_checked":cocycle_equations,
    "cocycle_equations_scope":"generator class a=1 for n<=12; equations linear in a",
    "exponent_scope":"all 1830 cyclic cohomology classes for n<=60, all cyclic subgroups",
    "rows":rows},indent=2))

sqrt=s.sqrt
near=[]
for n,m,status in [(1,1,'Fibonacci'),(2,2,'known near-group'),(3,3,'known near-group'),(3,6,'known unitary near-group'),(4,8,'ring only; existence unresolved here')]:
    d=(m+sqrt(m*m+4*n))/2
    near.append({"n":n,"m":m,"d":str(d),"D":str(s.expand(n+d*d)),"category_status":status})
(out/'near_group_dimensions.json').write_text(json.dumps(near,indent=2))

coverage={
 "all_finite_groups":{
  "scope":"Every finite group, hence all orders <=60, symmetric/alternating, sporadic, Lie type, and all direct/fiber products; analytical coverage, not an enumeration.",
  "A902":"True for all group-theoretical categories by Ng-Schauenburg 9.2, but refuted outside that class by the dimension-18 TY category.",
  "A903":"All untwisted D(G): Q(zeta_exp(G)) splits every centralizer representation, and the Hopf/R/ribbon maps are defined over that field. This argument does NOT settle arbitrary twisted D^omega(G) at its exact exponent field.",
  "A909":"Every qualifying Rep(G), pointed category, and twisted D^omega(G) is group-theoretical, hence weakly group-theoretical, without using multiplicity-freeness.",
  "A911":"Explicit counterexample Rep(A5). For every k>=1, Rep(A5^k) has a degree-three simple and its double has no etale algebra of dimension three: neither an index-three subgroup nor a normal subgroup of order three exists."
 },
 "condensations_and_walls":{
  "electric":"Fun(G/H): local output D(H); applies whenever the usual construction is defined, with compatible restrictions for twisting.",
  "magnetic":"Untwisted C[N], N normal: local output D(G/N). No assertion that every twisted quotient is admissible.",
  "wall":"(Vec_G)^H is Morita equivalent to pointed Vec_(G semidirect H); thus group-theoretical for every H acting by group automorphisms, including conjugation and doubly transitive permutation examples.",
  "meaning":"These settle A902 and A909 on the whole group construction range, not beyond it. Walls are usually not modular, so A903 is tested only on their centers."
 },
 "products_and_fibers":{
  "exponent":"FSexp(C boxtimes D)=lcm(E_C,E_D); no power-growth inference can turn A902's false cyclic detection into a theorem.",
  "MF":"M(C boxtimes D)=M(C)M(D). Qualifying weakly group-theoretical factors stay so under every tensor power.",
  "group_fibers":"G_1 x_Q ... x_Q G_k is a finite group for every k; all-group statements apply directly, without moving sums through kth powers.",
  "A911":"All-k A5 product obstruction recorded above; no numerical extrapolation."
 },
 "known_exotics_and_quantum_groups":{
  "Haagerup":"s=1, G=C3; A907 accepts the known category. Most integral-scope cards do not apply.",
  "extended_Haagerup_and_Asaeda_Haagerup":"Nonintegral, and not the single free odd-group orbit in A907. These are exclusions by hypotheses, not positive gauntlet tests. No new F-symbol or center reconstruction was done.",
  "near_groups":"Known C3+6 satisfies A910. The twelve stretched rings are not evidence for categories at stretch>=2.",
  "quantum_groups":"SU(2)_8 refutes A904 by known braid-image classification; Fibonacci refutes A905; Ising refutes A906. Integral metaplectic categories, when the MF hypothesis is met, lie in the known weakly group-theoretical range for A909.",
  "non_GT_integral":"TY(F3^2, anisotropic chi, 1/3) refutes A902 and satisfies A909. Its center gives a split-field construction case for A903 over Q(zeta_12)."
 },
 "remaining_gaps":{
  "A903":"No complete exact-field audit of arbitrary twisted doubles, integral quantum groups, or all integral Morita/condensation outputs. Not promoted.",
  "A907":"No solution or nonexistence proof for C3 stretch two. This is already the explicit stretched-family existence direction in the literature.",
  "A909":"No categorification beyond the existing weakly group-theoretical range, and no first open categorical witness identified. The supplied integral ring window is entirely covered by small-dimension theorems.",
  "A910":"No new obstruction at level two; C4+8 remains an unresolved target in this audit, not a certified smallest open case across all current literature."
 }
}
(out/'gauntlet_scope.json').write_text(json.dumps(coverage,indent=2,ensure_ascii=False))
print('PASS',len(rows),'twisted cyclic records;',cocycle_equations,'generator cocycle equations; symbolic all-group coverage saved')
