# Exact HI Fourier coordinates to complete multiplicity-25 N/F

On theory source **`690b2cf7`**, an explicit order-five Haagerup–Izumi (HI)
matrix gives a complete **rank-26, maximum-multiplicity-25** fusion category
over `G = Z5 x Z5`. The existing constructor emits **701 N / 500,477 F / no R**;
the existing qualified source-theorem verifier returns **PROVED** for those
complete supplied bytes. This closes a concrete exact-data construction, not
classification, novelty, a complete center, physical qualification or M3.

Evidence, actual experiment programs and failures are retained at
`WORK/theory-hi-intake.kCFWmW2y`. No production kernel or acceptance predicate
changes. This is independent theory research while other owners receive prior
increments; their implementation, task state and release authority are untouched.

## Scientific question and source boundary

The selected question is whether a small explicit Hermitian HI solution can
provide exact **noncyclic, genuine-multiplicity** near-group input, avoiding a
fresh large generic nonlinear completion. This was selected against optional
continuation of the original rank-18 full center and another original-gauge
metric example, not merely to increase a rank parameter.

Primary sources are:

- Gannon–Schopieray–Yadav, [On Haagerup–Izumi fusion categories,
  v1](https://arxiv.org/abs/2609.25185v1): complete HI equations, the cubic
  criterion and the explicit order-five matrix used here.
- Izumi, [A Cuntz algebra approach to the classification of near-group
  categories, v2](https://arxiv.org/abs/1512.04288v2), Theorem 12.9: motivation
  for the HI/near-group relation, not a supplied gauge-equivalence witness.
- Evans–Gannon, [Near-group fusion categories and their doubles,
  v1](https://arxiv.org/abs/1208.1500v1), Corollary 5: the existing complete
  finite-abelian source predicates and sufficient construction theorem.

The new HI paper's cyclic existence construction, pseudo-unitary Galois
conjugates and stated unitary examples have different scopes. Neither an
existence theorem nor decimal phase tables are complete exact N/F. The
relative center involved in the motivation is not automatically braided or
the full Drinfeld center. None of those broader assertions is used as an
unverified premise of this category proof.

## Exact construction and checks

Let `d = (5 + sqrt(29))/2`, `h = sqrt(d+9)`,
`eta = (d+h)/2`, `eta' = (d-h)/2`,
`s = i sqrt(4d-eta^2)`, `x = (eta+s)/2`, `y = (eta'-h/s)/2`.
The selected positive-root Hermitian matrix is

```text
          [ d-2  -1    -1    -1    -1 ]
          [ -1   -1     x     y     x ]
A =       [ -1  bar(x) -1     y     y ] / (d-1).
          [ -1  bar(y) bar(y) -1    x ]
          [ -1  bar(x) bar(y) bar(x) -1 ]
```

With `zeta = exp(2 pi i/5)` represented exactly and the first factor varying
fastest, the tested Fourier bridge is

```text
b(g,k) = (1/5) sum_r A(r,g) zeta^(k r)
chi((g,k),(j,l)) = zeta^(g l + k j)
a(g,k) = zeta^(-g k),  c = 1,  Delta = 5d.
```

These proposed coordinates are checked, not accepted because they resemble
a literature construction. HI E1, E2, E3, E4, cubic C and Hermiticity give
**50, 1, 25, 625, 625 and 25** exact zero checks respectively. All target
dimension, nondegenerate symmetric bicharacter, quadratic and **701 b-equation**
checks pass. The source field has degree **32**, tower degrees `2,2,2,4`;
actual embeddings and conjugates are retained, not decimal recognition.
An order-three point supplies a smaller exact control.

The reduction is mathematically motivated: the HI column sum supplies `b(0)`,
column correlations supply autocorrelation, and Fourier expansion of cubic C
supplies the near-group cubic equation. We additionally test all equations
directly. The independent `independent.py` checker uses rational multivariate
polynomial remainders, without Nemo/Hecke, the constructor or source verifier.
It reconstructs the stated matrix and Fourier binding and agrees on every HI
and b equation. Altering `b(1,0)` breaks 25 Fourier, 2 conjugation, 25
autocorrelation and 625 cubic equations.

The existing [qualified source theorem](source-question-admission-audit-2026-09-11.md#source-theorem-coherence-qualification)
checks the full matrix domain, unit, rigidity, every source premise and
**every actual F entry**. Complete binary-basis coherence discharges the
pentagons; this is not a fresh brute-force enumeration of every pentagon and
not a self-approved generated method. The largest associator is **650 x 650**.
The actual complete result is `proved-NF/RECEIPT.json` plus its six artifacts;
source coordinates and proof provenance are preserved inside that closure.

## Costs, failures and consumers

Measured processes use the qualified environment and one thread. These are
whole-path observations, not a speedup comparison with another category.

| Work | Wall time | Maximum RSS |
| --- | ---: | ---: |
| Corrected confined order-three + order-five exact reports | 175.75 s | 5,637,996,544 B |
| Independent rational-polynomial positive/adverse check | 8.33 s | 33,013,760 B |
| Source writer, complete constructor, exact proof and retained export | 122.51 s | 3,393,945,600 B |
| Altered high-multiplicity F, actual task/Worker and cleanup | 72.37 s | 3,625,713,664 B |
| Original proof/method reads after snapshot disposal | 3.39 s | 748,290,048 B |

The order-five confined invocation itself takes 161.56 s under the unchanged
240-second grant. Full source writing, construction and verification within
the construction/proof process take 24.48, 32.23 and 63.16 s respectively. All measured stages
have zero swaps. Internal field/equation/F-binding progress is recorded.

The full eight-experiment method history is retained: five research reports
and three implementation failures, including a deliberate failure control.
Early actual mistakes were a Nemo field/array expression and a captured local
polynomial variable that replaced an order-five radical. The latter failed
the unchanged equations; it is not a paper defect or category refutation.
The source-writer's first invocation stopped at an invalid Julia docstring.
Reports remain untrusted. No failed attempt or its cost is removed from the
history, and no long failed solve is resumed under changed code.

Setting the nonzero coordinate `rho|rho|rho|rho|rho|rho|10|10|10|14` to zero
returns **UNRESOLVED**: the supplied F no longer binds the source's complete
normal gauge. It does not inherit the valid source's proof, nor is a failed
sufficient criterion treated as generic categorical refutation. The first
control selected the unit-to-unit duality bubble instead; it reached the
earlier rigidity check, so the control's expected nonresult assertion was
wrong. That failed control is retained (58.21 s /2,899,738,624 B); no core
predicate was changed to make it pass.

Actual task preparation and a lattice-proposal Worker consume the complete
retained input without a backend or current-source lookup. The 25-dimensional
unit F block and selected nonzero high-multiplicity coordinate match exactly;
R remains `not_supplied_in_fusion_profile`, identity `not_computed`, and
physical interpretation unassessed. Task/Worker staging is removed on exit;
all seven original proof files remain unchanged. This is sender integration,
not independent full-chain acceptance or a lattice proposal.

After all worker processes finished, the clean 93-MiB source checkout was
removed; Git retains `690b2cf7`. The redundant 34,834,742-byte constructor
staging spec was removed only after byte equality with the complete retained
proof. Temporary task/Worker copies were already removed on exit. About
35 MiB remain: one complete proof, actual method versions/reports, programs,
primary-source intake and logs, not another environment or DB clone. The
post-cleanup public method/retained listing and report/category reads preserve
all **60 original files /36,021,140 bytes**, while forbidding backend execution,
current-source lookup and writes. All three method versions and eight attempts
remain visible. No study worker or passive observer is left running.

For inspection, run `read.py` with the configured Python and `PYTHONPATH`
pointing at the current `prototype`. Re-execution is a fresh study: restore
the recorded producing source/environment and run the retained program under
a new output root, not over `proved-NF`. The confined source is independently
available in each method version; no recovered checkout is needed just to read.

Record closeout additionally checks 211 local documentation links, all 81
registered scientific-reference dependencies, source lifecycle, task accounting,
20 privacy controls and the intended-file scan. Ordinary G0/G1 is not rerun for
this science-record-only delta; the actual new category and consumers have the
separate qualifications above.

## P1-A/P1-R boundary and next decision

This unit reuses method declaration/revision/report accounting, exact literal
and coefficient-field owners, the complete constructor, closed proof and
category-input consumers. No new framework, verifier, source lock, resumable
algebra state or permanent source/environment copy is needed. The executable
repository remains **452 files /216,022 lines**; this scientific unit is not
whole-repository contraction or P1-R completion.

On this study's `690b2cf7` source, the confined method produces exact source
coordinates; its explicit
developer harness then invokes the existing public constructor and verifier.
It does **not** demonstrate an autonomous runtime-agent completion call. The
then-current Julia method bundle exposes the exact codec, not the existing Cuntz
constructor. Whether direct reuse of that mathematical owner should be added
to the existing method helper is a concrete usability question; copying its
formulas into every generated method or introducing another orchestrator is
not the default answer. The subsequent
[confined-construction increment](confined-near-group-construction-2026-09-30.md)
addresses this gap using those existing owners; its implementation and
qualification are separate from this original scientific result.

Conclude this finite HI point rather than automatically launch higher orders,
all phases or the full center. At the next work-unit boundary compare that
demonstrated method/construction gap with the next substantive scientific
question. Existing P1-R owner-qualified replacements, all remaining release
obligations and actual independent receiving remain open. Unknown identity,
missing R and unassessed physical interpretation must remain visible to every
consumer; a known construction yielding complete coordinates is not a claim
of a newly discovered category.

## Original-data conjugation structure

A subsequent finite study on **`5c90ff92`** checks an explicit **involutive
conjugate-linear tensor self-map** of this original rank-26/max-25 N/F. It
does not construct another category. Evidence and actual programs are at
`WORK/theory-hi-conjugation.N3E3Mkkj`; the parent remains the original
`theory-hi-intake.kCFWmW2y/proved-NF`.

The question was selected against further optional A4 symmetry work and
starting another near-group backend. The alternative
[graph-planar-algebra construction](https://arxiv.org/abs/2609.26684v1)
addresses cyclic examples through order 13; it does not need to become a new
implementation dependency for this already complete noncyclic parent.

Every automorphism of `Z5 x Z5` is a matrix in `GL(2,F5)`. Complete enumeration
of its **480** elements gives **8** preserving `chi`, the same **8** preserving
both `chi` and `a`, but only the identity also preserving `b`. Against the
complex-conjugated source, the corresponding counts are again **480/8/8/1**;
the unique matching map is

```text
phi(g,k) = (-g,k),   phi(rho) = rho.
```

This uses the finite source-comparison criterion of Evans–Gannon Corollary 5,
not a large continuous gauge solve. The existing Python source-orbit owner
already supports noncyclic finite abelian groups and confirms orbit size 480;
the older cyclic-only Julia helper is not the live domain boundary. No second
orbit implementation or trusted comparison route is added. A trivial source
stabilizer is **not** asserted to classify all tensor autoequivalences.

On `Hom(rho*rho,rho)`, send the original basis vector indexed by `(g,k)` to
the one indexed by `phi(g,k)`; use identity on every one-dimensional channel.
The confined method checks **all 500,477 actual F coordinates**, including
zeros, against complex conjugation with this simultaneous object/basis map.
It checks every nonzero N row, all **51 unit channels**, and **1,325** equations
for the square of the complete binary tensorator. The F domain is mapped
bijectively. Thus the claimed map is checked on the original full category,
not inferred just from the source tuple or sampled coefficients. Its square
is the identity on objects and binary morphisms. Complex-linear C7 semantics
are unchanged: this study produces no C7 receipt, ordinary linear self-map,
braiding, physical time-reversal interpretation or novelty claim.

An independent Python rational-polynomial quotient calculation checks the
field relations and conjugation involution, Fourier/source binding, every
one of the 480 source comparisons, all **17,576** N coefficients including
zeros, full F-coordinate permutation and tensorator-square equations. It
uses neither Nemo/Hecke nor the constructor. It does **not** duplicate the
native algebraic-number evaluation of every F value; that full calculation
has its own explicit code review and discriminating controls. Original proof
binding is read through the qualified source-parent owner, not assumed from
an untrusted report. The three full native outcomes are:

| Supplied map/data | F failures / 500,477 | Confined wall time |
| --- | ---: | ---: |
| Original data and the stated conjugation map | 0 | 13.657 s |
| Original data but identity object/basis map | 42,100 | 12.828 s |
| Stated map with one nonzero F coordinate set to zero | 2 | 13.362 s |

The three-call driver takes **43.35 s /2,213,134,336 B RSS**; the successful
independent qualification and public report consumption take
**6.16 s /847,331,328 B**. No swap or performance-ratio claim is involved.
The driver then hit an absent optional `matrix_comparisons` ledger field;
the three complete reports were consumed directly without rerunning science.
The first qualification incorrectly expected the canonical source to serialize
Delta separately (5.44 s); its positive-root dimension is fixed by the source
profile. An initial original-read control also wrongly assumed every historical
research report was positive (1.96 s). Corrected reads compare actual original
content, preserving failed reports as well. These harness failures remain in
the logs; they are neither category refutations nor erased attempts.

After snapshot disposal, original category and method/report reads take
**1.96 s /534,511,616 B**, preserving **86 files /36,556,959 bytes** while
forbidding writes, backend execution and current-source lookup. About **684 KiB**
of new methods/reports/programs/logs remain; the original eight HI attempts,
including failed source reports and implementation failures, remain visible.
Ordinary G0/G1 is not rerun for this records-only delta; the unchanged native
implementation retains its `bdadd009` qualification, separate from this
study's full positive/adverse and independent checks.

The existing method directory, `read_method`, feedback and original category
reader suffice. Reports retain their untrusted type and cannot promote the
parent's identity or physical interpretation. No candidate, new DB, source
schema, production predicate or executable repository file is added. The
completed worker/observer and clean 93-MiB source snapshot are retired; Git
retains the source, while actual methods, reports, controls and failure logs
remain. Independent receiving is still separate. Conclude this selected
conjugation question rather than automatically begin descent to real
coordinates, a full symmetry classification or another larger near-group.
Record closeout checks 227 local links, 81 scientific-reference bindings,
source lifecycle, task accounting, 20 privacy controls and the scoped diff;
all 14 remaining release duties are preserved unchanged.

## Quartic field relation on the original source

On **`06f8c276`**, a finite source calculation identifies a selected quartic
field conjugate with an explicit relabelling of the original rank-26/max-25
near-group data. This answers a candidate-selection question without
constructing another 500,477-entry F table or adding a general proof-transport
route. Actual programs, three confined reports and independent/read-only
checks are at `WORK/theory-hi-field-relation.DNDVwCKD`; the complete parent
remains the original `theory-hi-intake.kCFWmW2y/proved-NF`.

Section 7.2 of [Gannon–Schopieray–Yadav,
v1](https://arxiv.org/html/2609.25185v1#S7.SS2) motivates the HI relabelling.
The calculation checks the actual original coordinates rather than assuming
the paper's classification. In the degree-32 field above, take

```text
sigma(d) = d,  sigma(h) = -h,  sigma(s) = -h/s,  sigma(zeta) = zeta.
```

All four defining polynomials vanish under this map; its square sends `s`
to `-s`, and its fourth power fixes every field generator. It commutes with
the actual complex conjugation and fixes the positive dimension `Delta=5d`.
All 25 HI matrix entries satisfy `sigma(A[g,j])=A[2g,2j]`. The Fourier change
of index then gives the near-group relabelling

```text
phi(g,k) = (2g,3k) modulo 5,  with 3 = 2^(-1) modulo 5.
```

<!-- scientific-ref: Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1 -->

For each power from one through four, the program checks every original
source value: **25 a +25 b +625 pairing +1 c +1 Delta =677 equalities**.
All hold. The group map has order four and satisfies all 625 group-law
equalities. The existing
[`Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1`](../SCIENTIFIC_REFERENCES.md#evans_gannon_neargroup_cuntzarxiv_1208_1500v1)
Corollary-5 criterion therefore places this conjugated source in the same
monoidal class under its original positive-source premises. This is a
selected source-level conclusion, **not a new C7 receipt or category record**.

Independent qualification uses SymPy's pure-Python rational Groebner quotient,
not the confined FLINT implementation, constructor or verifier. It constructs
`s^(-1)` from an 8-by-8 rational multiplication matrix and separately checks
all field, conjugation, group and source equalities. The wrong field map
`(d,-h,s,zeta)` fails one defining polynomial. Keeping the correct field map
but using the identity group map gives 20 b mismatches at each of powers
one, two and three. Neither failed proposal refutes the parent category.

| Work | Wall time | Maximum RSS |
| --- | ---: | ---: |
| Three confined reports and original-input preservation | 2.92 s | 587,644,928 B |
| Independent rational positive/adverse checks | 0.87 s | 80,035,840 B |
| Original proof binding and actual method/category reads | 4.68 s | 806,912,000 B |

The individual confined calls take 0.501, 0.281 and 0.452 seconds. All measured
processes have zero swaps; no speedup ratio is inferred. Public readers bind
the original qualified source and its coefficient coordinates, preserve the
three reports as untrusted research, and reopen the complete 701 N /500,477 F
/no R parent with identity still uncomputed. With writes, backend execution
and current-source lookup forbidden, **74 files /36,094,605 bytes** remain
unchanged. No new candidate, validation or matrix comparison is recorded.

This is distinct from the earlier full-F conjugate-linear involution. The
current calculation does **not** evaluate all F values under `sigma`, provide
a coherent C4 categorical action, cover the full Galois orbit, prove center
equivalence or imply novelty or physical symmetry. Arbitrary Galois maps need
not preserve the required positivity or complex-star premises. The public
selected-partition operation, which requires complete verified parents, was
not invoked on a source-only image.

The finite question is concluded. No production source, acceptance predicate,
framework, environment, checkout or parent DB copy is added. About 156 KiB of
actual programs/reports/logs remain; temporary method staging is cleaned by
the existing executor, and no worker or watcher remains. The executable census
stays 452 files /216,380 lines. The unchanged production path retains ordinary
G0/G1 qualification on `d2abec0d`; that is separate from this study's checks.
At the next boundary compare open scientific questions with concrete
P1-R/release needs, not another automatic conjugate or larger example.
Independent receiving, the structural gap and all 14 remaining release duties
remain open at their existing scopes.
Record closeout passes 235 local link/anchor checks, 81 registered-reference
bindings, source lifecycle, task accounting, 20 privacy controls and the
intended-file scan. All prior checkpoint completions and remaining duties
are preserved.

## Coherent quartic action on the complete original data

On **`fee963c8`**, the selected source relation is extended to a coherent
**semilinear C4 action over an exact working coefficient field** on the original
rank-26/max-25 N/F. The confined method checks all four powers on every one
of the **500,477 original F entries**, rather than inferring categorical
coherence from the source tuple. Actual programs, three reports and independent
controls remain at `WORK/theory-hi-quartic-action.Xlo5HeL3`.

This question was selected against another unitary-metric example, whose
orthonormal-source premise is already covered by the
[existing contract](../design/multiplicity.md#complete-near-group-source-proof),
and a new constructor family with a larger dependency chain. It closes the
specific field-extension and binary-composition gaps left by the preceding
source study. It does not turn field descent or all Galois images into M3 gates.

### Field and categorical calculation

Let K be the original degree-32 field generated by `d,h,s,zeta`. The original
F values also involve the positive `w=sqrt(5d)`. Exact native factorization
finds `t^2-5d` irreducible over K; therefore `L=K(w)` has degree 64. This is a
working field, not a claim that every split form needs degree 64. Choose the
extension of the previous sigma that fixes w. Its fourth power is the identity.
Every defining relation is checked for the four proposed images; the chosen
extension also commutes with the recorded complex conjugation.

An independent good-prime certificate avoids native field factorization.
Modulo **571**, the source generators have the residue values
`(d,h,s,zeta)=(520,23,20,106)`. The four defining equations vanish, and their
triangular derivatives are `464,46,40,443`, all nonzero. Thus the monic source
order over integers with 2 inverted is etale at this degree-one residue point.
If the integral square root of `5d` belonged to K, it would reduce to this
residue field. But `5d=316` and `316^285=-1 mod 571`; the program also checks
all 571 possible square roots. This certifies the quadratic extension, not
merely the failure of a bounded root search. The wrong field assignment
`(d,-h,s,zeta)` fails its defining relation.

The object map is `phi(g,k)=(2g,3k)`, fixing rho. On the 25-dimensional
`Hom(rho*rho,rho)` use the same permutation of the original basis; every
one-dimensional binary channel has identity map. The program checks:

- all source-field coordinates against their original exact embeddings,
  and each actual F value against an explicit coefficient expression;
- complete N preservation and all **51 unit channels**;
- **4 x 500,477 =2,001,908** exact F covariance equations and bijective
  coordinate coverage, including zeros; and
- all **21,200** binary matrix-entry equations for the 16 products in C4.

Independent integer computation additionally checks all **17,576** N entries,
including zeros, the complete binary composition law and the full F-index
permutation. Its orbits consist of **5 fixed coordinates and 125,118 four-cycles**.
This independently qualifies fields and indices; it does not repeat the native
algebraic evaluation of every F value. The prior independent rational source
calculation retains its original scope. No generated calculation approves a
category or modifies the existing proof/identity owners.

| Supplied data/map | F failures at powers 1/2/3/4 | Confined wall time |
| --- | --- | ---: |
| Original data and the specified map | 0 /0 /0 /0 | 90.733 s |
| Original data with identity label/basis map | 12,500 /12,500 /12,500 /0 | 92.548 s |
| Correct map with one nonzero F entry changed to zero | 2 /2 /2 /0 | 94.859 s |

All three reports check the complete denominator. Power four is the identity
also on the altered input; the earlier failures distinguish the supplied
transformation or data, not existence of the parent category. Whole execution
takes **281.86 s /4,653,170,688 B maximum RSS**. The independent finite-field
check takes **0.01 s /17,973,248 B**; independent domain/group checking takes
**2.74 s /465,698,816 B**. All have zero swaps. No speedup ratio is claimed.
The initial driver mistakenly added an unsupported `threads` grant member;
it was refused before mathematical execution (0.83 s). Its log and empty method
ledger remain; the launch schema and permissions were not weakened.

### Consumers and closeout

Actual method listing, explicit source/helper inspection and source-independent
report reads preserve the original outcomes and prior quartic source linkage.
The complete category remains N/F without R, with identity uncomputed. After
the completed worker/observer and 93-MiB temporary source are retired, public
reads preserve **100 files /36,407,481 bytes** in **4.68 s /801,751,040 B**,
zero swaps, with writes, backend execution and current-source lookup forbidden.
The source remains recoverable at `fee963c8`; about **480 KiB** of actual methods,
reports, programs and logs remain, without a parent/environment/DB copy.

This is not an ordinary complex-linear C4 self-action for gauging, a generic
C7 receipt, a new category, a full Galois classification, a descended form,
braiding, physical symmetry or novelty. The existing research tools suffice;
no executable repository file or acceptance predicate changes. The last full
G0/G1 remains `d2abec0d`, with the later reader's focused scope unchanged.
Conclude this finite structure question; actual scientific-record receiving,
joint structural/scale resolution and the other 14 release duties remain open.

## Specified central regular algebras in the original gauge

On `77f482ff`, the selected question is whether the original complete
rank-26/max-25 parent supplies explicit central algebras suitable as inputs to
a future de-equivariantization. This is chosen over more rho half-braiding
solutions, larger HI orders or another metric example. The near-group ring
and semilinear C4 action do not supply this premise. Section 6.3 of
[Gannon–Schopieray–Yadav](https://arxiv.org/html/2609.25185v1#S6.SS3)
requires a specified central algebra, not just a subgroup, to recover an HI
category by that construction. We check the actual retained data rather than
infer its equivalence to their relative center.

The prior [cyclic central-lift method](method-development-loop-2026-09-17.md#original-near-group-invertible-central-lifts--2026-09-29)
is explicit research lineage. Its exact phase/path calculation is adapted
through the existing confined method interface to this noncyclic parent;
the complete original N/F proof is read, not copied or recomputed. The native
independent check instead reconstructs exact numbers with QQBar and uses dense
path matrices over the degree-four cyclotomic field.

Write an invertible as `(g,k)` with both coordinates modulo five, and
`zeta=exp(2*pi*i/5)`. The complete calculation uniquely forces

```text
r((g,k),(j,l)) = zeta^(g*l+k*j),
r((g,k),rho)   = zeta^(-g*k).
```

Uniqueness follows from nonzero one-dimensional crossing spaces and actual
mixed-F equations, not a root-of-unity search assumption. All **650**
components are independently forced. All **33,125** half-hexagon entries,
including **15,000 zeros**, and **16,250** tensor-product closure entries
hold. Every one of the **62,352** relevant original F coordinates is used;
the largest mixed block is **25 by 25**. The original 500,477-entry full F
table remains the parent, not a truncated new category.

The pointed associator is one on all **15,625** triples. Its monodromy pairing
has trivial radical. Of the six order-five subgroups of the actual fusion
group, exactly the two coordinate axes have trivial restricted braiding.
For either axis `H`, set `A=sum(h in H) h`. The witness has the original unit,
all 25 multiplication coefficients equal to one and the 25 components of
the section `A -> A tensor A` equal to `1/5` on pairs with product equal to
the input label. Both witnesses are connected, commutative, associative and
separable central algebras. The computation checks unit laws, associativity,
braided commutativity, multiplication centrality, splitting and both
bimodule laws. The independent check multiplies the full 5-by-25 and 25-by-5
matrices, including all zero components, rather than reuse the phase solver.

Each other order-five subgroup contains an `h` with `r(h,h) != 1`.
Commutativity would force its nonzero `h tensor h -> h^2` multiplication
coefficient to equal itself times this scalar, an exact obstruction. This
excludes fully supported regular multiplication on those four supports,
not all central algebras or all possible quotients. The two axes are maximal
isotropic only inside the 25-object pointed sector; they are not asserted
Lagrangian in the full center.

Discriminating controls agree between the two calculations:

- Changing `r(g1,rho)` gives **50** failed half-hexagon entries and **70**
  failed tensor-closure entries.
- Changing one multiplication coefficient to two gives **12** failed
  associativity entries, **8** failures of each bimodule law and **1** failed
  splitting entry for each axis.
- Changing one section coefficient leaves the algebra laws intact but gives
  **8** failures of each bimodule law and **1** failed splitting entry.

All four confined attempts remain research reports, including the three
deliberately wrong witnesses; none creates a category or verifier receipt.
The four calls take **1.650 /1.557 /1.586 /1.558 s**. Whole research preparation,
execution and feedback take **10.92 s /762,806,272 B maximum RSS**; independent
dense exact checking takes **11.37 s /1,982,038,016 B**. Original-proof and
actual method source/history/report readers take **2.65 s /775,618,560 B**,
preserving **35 files /36,346,645 bytes**, with writes, backend execution and
current-source lookup refused. All measured processes have zero swaps. These
are complete costs of this finite study, not a speedup over a generic solver.

`WORK/theory-hi-central-algebra.0UMpdDZR` retains about **476 KiB** of actual
programs, helpers, four reports, original-input references and logs. No parent
DB, environment or source checkout is copied. Per-call staging is discarded;
the owned worker and passive observer are closed. No production code, trusted
predicate, execution framework or source census changes. The existing method
and retained-reader owners suffice; this is not a new generic algebra solver
or live-model result. The original N/F still has no R and unknown identity.

Conclude this specified central-algebra question. Full module tensor bases,
quotient N/F and equivalence to the motivating HI category remain uncomputed;
there is no new category, physical qualification or novelty claim. A future
quotient study needs its own selected scientific question and complete output,
not automatic continuation of this case. Scientific-record receiving, final
release qualification and all other P1-A/P1-R duties remain separate.

## Right modules over one specified central algebra

The selected construction now yields complete **rank-10/max-1 N/F** from the
original **rank-26/max-25** parent. Ordinary independent verification proves
the complete child, and actual task/Worker consumption passes. The child has
225 N and 20,375 F entries, five invertibles and five noninvertibles. Its
noncommutative fusion ring forbids braiding. Identity, equivalence to the
motivating HI presentation, novelty and physical qualification are not
computed. The failed attempts below are retained costs and nonresults, not
additional categories or grounds for mathematical rejection.

On `7ca94e83`, select a complete quotient N/F question over another action
extension or owner-dependent public interpretation work. The original
rank-26/max-25 N/F and the central algebra on the specified support
`{g0,g1,g2,g3,g4}` are available,
but the retained local-module program requires a braided parent. That is not
the right premise here: [EGNO, Theorem 8.23.3](https://math.mit.edu/~etingof/egnobookfinal.pdf)
constructs right modules using the specified central structure. No full
ambient R or full center is required. This is an exact-data construction
question, not an assertion that a general classification problem is solved.

The experimental method adapts the actual retained
`WORK/theory-repeated-algebra.cSOtVF/local_modules_reduced.jl`: keep exact module
Hom spaces, known-simple retractions, spectral splitting, relative tensor
products and recoupling; remove the locality projection and ambient braiding.
Only crossings with the central algebra use the supplied half-braiding.
No new public gauging operation, trusted predicate or research framework is
introduced. The parent/report selectors, confined execution, typed outcomes
and subsequent category verification use the existing method-development
owners. The selected regular algebra is not a blanket permission to quotient
by any invertible subgroup.

The method checks the selected half-hexagons and tensor closure, complete
algebra multiplication/section coordinates, unit/associativity/commutativity,
separability and both bimodule equations. It decomposes every free module,
checks all simple-module Hom dimensions and complete binary tensor bases,
and derives all F coordinates from the original parent associator, checking
descent before solving the full tree-basis equations. An unsupported exact
eigenproblem remains unresolved. The output is N/F only and requires fresh
ordinary verification; construction assertions are not a category verdict.

The Vec(C3) regular-algebra control returns complete rank-one N/F and passes
ordinary verification. Altered central structure, multiplication and section
are refused before any candidate is written. These deliberately invalid
research inputs produce failed method executions, not verifier refutations
or nonexistence claims. The whole pilot takes 47.40 s /1,961,312,256 B maximum
RSS, with zero swaps. The initial separate driver incorrectly expected a new
Worker to restore its prior in-memory method registration; it failed before
mathematical execution. Original proof files and complete attempt logs remain;
the corrected driver uses a fresh independent run with explicit registration,
not fabricated recovered accounting or a new resume mechanism. That failed
driver replaced the pilot's in-memory accounting checkpoint; the pilot's
proof files, method source, attempt logs and summary survive. They are not
misrepresented as an intact method-history index. Inspection of the public
launcher confirms that it already requires a fresh run root and does not
promise interrupted-session reconstruction. This harness misuse is not
evidence for adding another resume or accounting framework.

Two original-parent attempts expose different representation costs. Both
complete the ten-simple decomposition, all 100 binary products and the first
555 of 1,000 associator triples, but neither writes a complete proposal:

- The first retained a linked JSON object for the 500,477-entry F table.
  Native sampling locates linear key scans. Converting that one lookup
  boundary to an ordinary dictionary reduces the time to the same 555-triple
  checkpoint from 313.365 to 42.212 seconds. This is a stage comparison, not
  a completed-path speedup. The production input owner already uses a checked
  dictionary; no duplicate production reader is introduced.
- The indexed attempt builds the full 438,125-entry ambient rho associator,
  then repeatedly factors minimal polynomials inside QQBar binary arithmetic
  at the first all-noninvertible recoupling. Native sampling identifies the
  compositum/LLL work. Both diagnosed attempts are stopped and retained as
  nonresults, not silently resumed or counted as categories.

The revised research program uses the original checked degree-32 coefficient
tower and its already justified quadratic extension by positive `sqrt(D)`.
It binds every distinct original F value to its exact embedded coordinate
before linear algebra. Floating approximations only order possible
coordinates; exact minimal-polynomial and root-uniqueness checks decide every
match. The C5 splitting eigenvalues are accepted only after their complete
annihilator vanishes. Output returns exact algebraic data to the ordinary
verifier, never the parent's near-group source theorem as authority for the
child. Intermediate revisions additionally attempted optional checked
arithmetic coordinates; the completed route below does not require them.

The intermediate field revisions also retain two implementation failures:
an unused allocation exposed a scalar-type/local-matrix name collision, and
the next revision looked for a nonexistent serialized dimension field.
The corrected method derives `D=5d` from the supplied positive root, checking
`d^2=5d+1` and `D^2=25D+25`. The unchanged Vec(C3) full control passes on the
field-capable implementation; the original-parent positive run is separate.

The five-level tower itself is not a satisfactory matrix representation: its
positive run reaches only 101 associator triples at 493.583 seconds. Sampling
shows repeated field division, allocation and garbage collection. Its complete
four-attempt driver takes 757.78 s /13,403,045,888 B maximum RSS before the
diagnosed stop, with zero swaps and no quotient proposal. The next revision
uses Hecke's existing exact absolute-simple-field isomorphism, with coordinate
round trips and the existing certified embedding owner. It transports
conjugation through that isomorphism and rechecks every original F image.
This changes the representation of the same degree-64 field, not the module
equations, category predicates, input data or execution grant.

The absolute-field attempt is also a nonresult: it completes 20 binary
products by 502.666 seconds, while small cyclotomic entries incur large-field
polynomial extended-GCD inversions. Its four-attempt driver takes 889.55 s
/4,729,389,056 B maximum RSS, with zero swaps. This is a useful rejection of
an arithmetic choice, not evidence that the quotient mathematics fails.

The selected correction is a structural linear reduction. All module actions,
relative products and right tree bases for this algebra are computed over
`Q(zeta_5)`; every parent associator used in those stages is checked to stay
in that subfield. Only
the three-rho parent associator needs the full extension. The program checks
the independence of the complete 64-vector rational basis and the exact
recomposition of all 91 original F values, using 16 coefficients over the
cyclotomic field. Descent and full tree-basis equations are then solved for
each coefficient over the small field, and recombined into full exact F.
The ordinary independent verifier, not this experimental program, checks
invertibility and all category predicates on the recombined data. No component
is sampled or discarded. The changed recoupling reruns the complete Vec(C3)
control and the three original-parent adverse premises.

That revision exposes a scalar-output implementation error: after lifting a
cyclotomic value, the codec still passes the small field to the full embedding.
The failed multiplication-control execution is not counted as a successful
adverse mathematical control. The correction uses the coefficient home's
actual field; the unchanged small complete proof and wrong-central control
are reused, while the two affected algebra controls and the positive rerun.

Before full F was constructed, independent integer checks on the
completed fusion stage pass: rank 10, maximum multiplicity 1, **225** positive
N coefficients, **10,000** associativity, **6,760** free-functor, **260**
Frobenius-reciprocity and **100** exact dimension equations. There are five
invertibles and five noninvertibles of dimension `D/5`, with global dimension
`(25+D^2)/5 = 10+5D`, where `D^2=25D+25` is the original parent's positive
noninvertible dimension. This independent stage check takes 1.77 s
/455,065,600 B maximum RSS, zero swaps. Independent integer path counting
also gives **20,375 F coordinates** and **2,741,250** full pentagon matrix
entries including units. Counting this denominator is not checking the
pentagon equations; the final qualification below consumes the actual proved
N/F, not just intermediate progress.

The same integer table has **120 noncommuting N entries**. For example,
`N[M1,M5,M6]=1` but `N[M5,M1,M6]=0`. Any braiding would supply an isomorphism
between these two products, so no category realizing this N can have R.
This requires neither a gauge search nor solving hexagons. The complete
augmented integer, dimension and denominator check passes in 1.89 s
/457,228,288 B maximum RSS, zero swaps; it does not replace complete F
verification.

The next positive attempt completes all 1,000 associator triples at
1,424.224 seconds and assembles all **20,375 F coordinates** at 1,465.680
seconds, but times out at the unchanged 1,800-second limit during optional
coefficient-coordinate packaging. It is a retained `resource_stop`, not a
written candidate or a verified category. Native sampling shows number-field
multiplication and rational normalization; source inspection finds that the
program repeats conjugate-coordinate conversion per F entry although there
are only **55 distinct values**. The complete three-attempt driver costs
2,033.51 s /10,099,376,128 B maximum RSS, zero swaps.

The subsequent revision reuses that already computed exact-value set for
coordinate registration, once per distinct value and its conjugate, with
finite output-stage progress. All F entries, tree equations, scalar images
and ordinary verification are unchanged. The prior complete small proof and
three unaffected adverse controls are reused. The original positive starts
again from the beginning; no partial calculation is resumed and no limit is
enlarged. This is a diagnosed implementation cost on the selected complete
path, not a new mathematical investigation or generic caching mechanism.

That correction finishes all 55 registrations in **5.845 s**, but exposes a
different unnecessary output cost: canonical serialization enumerates and
orders the roots of the construction's artificial degree-64 primitive
generator. Native sampling identifies `qqbar_roots_fmpz_poly` and
`qqbar_cmp_root_order`. The positive again reaches its unchanged limit, with
no candidate: whole driver 1,801.92 s /8,171,061,248 B maximum RSS, zero swaps.
The mathematical N/F had already been fully encoded before this optional
descriptor. This is another retained `resource_stop`, not a category failure.

The selected follow-through returns that complete exact N/F directly through
the existing contract. The ordinary verifier owns construction of its field
from the actual scalar alphabet, with unused descriptors disabled. Removing
the optional output also removes its otherwise unused conjugate-coordinate
transport, not a category or construction predicate. Original coefficient
binding, the complete 64-vector basis, exact recomposition, central/algebra
premises, module bases and all tree equations remain. All unaffected complete
and adverse controls are reused. No scalar identity, completed data format,
trusted kernel or execution grant is changed; no new cache or framework is
introduced. This attempt requires fresh ordinary category proof, completed
below.

The two packaging failures also delimit the earlier control coverage:
Vec(C3) checked recoupling and ordinary direct-spec verification, but did not
exercise complete serialization of the high-degree auxiliary field. The
original adverse premises stopped before that output. A changed high-degree
representation needs its necessary output checked before another expensive
construction; algebraic arithmetic success alone is insufficient. Here that
optional representation is removed rather than promoted into another
required contract or release gate.

The direct-spec attempt writes the complete **225 N /20,375 F /0 R** proposal:
**1,462.184 s**, 7,880,409,088 B peak sampled RSS and 4,758,485 output bytes.
No parent source theorem or optional coefficient coordinates accompany the
child. Ordinary exact verification independently replays all 56 required
coefficient images and checks all **4,000** associator blocks: 3,375 scalar
nonzero checks, 500 exact isometry certificates and 125 determinant checks.
The complete **2,741,250-entry** pentagon check passes in **265.639 s**,
including 80,189 strict-unit identities. Whole ordinary validation takes
**314.367 s** and returns **PROVED**. The workflow's remaining `unresolved`
outcome is explicitly at the identity stage: it is not an unresolved category
proof. The child supplies no parent source-theorem certificate or optional
field descriptor. The verifier constructs and checks its own arithmetic from
the actual coefficients; the construction's artificial degree-64 primitive
is not itself an F coordinate. No minimal coefficient-field degree is claimed.

The successful construction-plus-validation driver takes **1,779.99 s**,
with **7,880,409,088 B** maximum RSS and zero swaps. This is an end-to-end
completed-path measurement, not a speedup ratio against incomplete attempts.
The source is `7ca94e83`, reusing the qualified environment. The confined
constructor keeps its unchanged 1,800-second wall grant, 20-GiB sampled-RSS
and 32-MiB output allowances; ordinary verification is a separate call. One
compute worker and one passive observer expose finite central, free-module,
fusion-product, associator and output stages. Sampling the expensive native
calls identified the representation problems above without changing live
source or treating a timeout as a mathematical negative.

Retained evidence is under `WORK/theory-hi-module-EbWKMi`:

- `science-retry-worker/method-experiments/central-modules/v0010` contains
  the actual successful method and frozen helpers; prior versions retain
  their complete, adverse, implementation-failure and resource-stop outcomes.
- `science-retry-worker/verification/0004` is the ordinary complete proof;
  `science-retry-worker/validations/0004` is the retained complete category.
- `plain-output-summary.json` and `plain-output.log` record the complete
  successful execution, exact denominator, verification and unresolved identity.
- `fusion_qualification.py` independently checks the integer fusion,
  free-functor, reciprocity, exact-dimension and noncommutativity assertions.
  `qualify.py` applies them to the actual proved output, not a progress sample.
  It then checks `prepare_lattice_task -> read_task -> Worker.read`, preserving
  an exact nontrivial F value, absent R and uncomputed identity. Original proof,
  method/helper and historical-outcome readers require no backend execution,
  writes or current-source lookup.

Two final reader-harness mistakes are retained and corrected in the checker
only: the per-experiment stderr is a diagnostic tail, so the early module
event must be read from the complete transported log; a proved category with
unknown identity is `complete_verified_identity_unresolved`, not merely
`candidate_written`. Neither issue changes the mathematical data, original
history or completed proof. Final qualification passes before cleanup and
again afterward: **4.19 s /837,206,016 B** maximum RSS, zero swaps. All **334
original files /63,013,553 bytes** remain unchanged, including parent/algebra
inputs, pilot proof, method histories and the complete child.

The roughly **93-MiB** expanded source was byte-compared with `7ca94e83`
(7,398 files /87,227,257 bytes) and removed only after all consumers finished;
Git retains the exact source. The empty temporary directory and this work
unit's completed observer are also retired. Roughly **31 MiB** of actual
methods, helpers, scientific evidence, failed attempts and logs remain; the
parent/environment were reused rather than copied. No worker remains for
this unit, and no completed database or original proof was deleted.

Conclude this one central-module question. The practical improvement combines
small-field linear algebra with exact full-field recombination and removal of
an unnecessary output dependency; it does not weaken any full category check
or add a production framework. Python retains orchestration/evidence and
Julia retains the qualified exact kernels. The other central algebra,
equivalence to a known HI presentation, full center and additional structure
are separate optional questions, not automatic next experiments or M3 gates.
Actual independent receiving, the remaining P1-R structural/scale work and
combined release qualification remain open; this selected result does not
complete the whole P1-A/P1-R goal.
