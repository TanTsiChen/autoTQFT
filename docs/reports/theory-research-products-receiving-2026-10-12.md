# Scoped mathematical products and research direction

Original review date: 2026-10-12. Development baseline: `f0c173e85`, receiving
reviewed main `69f9364a4`. Publication preparation on `fc6d0a59d` is recorded
[below](#publication-boundary--2026-10-13-utc); the dated research decisions
below are not a current route mandate. This report receives the existing
campaign's mathematical review. It does not introduce a construction,
verifier rejection rule, research scheduler or release gate. No original proof,
experimental program, completed DB or frozen source is changed.

**No genuinely new complete category is established.** The C7 obstruction is
a concrete theorem candidate with a checked arithmetic certificate chain and
reviewed categorical reasoning; its mathematical priority remains unresolved.
The separately attributed
[Multiplicity Laws contribution](https://github.com/TanTsiChen/autoTQFT/blob/f0c173e85/docs/reports/multiplicity-laws-receiving-2026-09-30.md#author-packet-recheck--2026-10-12)
remains the broader structural result. Its original reduction, odd-maximum and
braided consequences must not be conflated with this later campaign's local
exclusions or with a proof of the general conjecture.

## Exact C7 proposition and proof boundary

The subject has fourteen simple objects `g, g*rho`, for `g` in `C7`, with

```text
g*h = gh,  rho*g = g^-1*rho,
rho*rho = 1 + 2*sum_g(g*rho).
```

Its noninvertible FP dimension is `d = 7 + 5*sqrt(2)` and total FP dimension
is `D = 7*(1+d^2) = 700 + 490*sqrt(2)`. This noncommutative ring is not the
rank-8 near-group `C7+14` for which the campaign retained a complete known-family
NF recovery. It is also unrelated to the repository's operation named C7.

The original written obstruction assumes pseudounitarity and the canonical
spherical structure. It does **not** assume braiding of the original category,
a particular F ansatz, trivial pointed associator, or a selected Q-system.
The [earlier receiving](theory-research-architecture-assessment-2026-10-07.md#later-rank-8-proof-and-c7-obstruction-receiving--2026-10-09)
independently checked all 662 rational certificates and 67,600 dual inequalities,
with adverse controls. These counts describe finite arithmetic, not a
mechanization of the categorical premises.

The subsequent owner review makes the proof shorter by applying Galois parity
first. The centre's remaining simple objects have dimensions `7*b*d` and
`sum(b^2)=98`. Its canonically normalized positive dimension column lies in
`Q(sqrt(2))`. The automorphism `sigma_17` fixes that column and preserves the
remaining sector; its squared twist action forces the fifth indicator real.
The fifth rotation acts on a 396-dimensional space, so its invariant-space
dimension `n0` is even. This uses the canonical-centre statement in
[Dong--Lin--Ng, Eq. (4.3) and Lemma 4.2](https://arxiv.org/html/1201.6644v7#S4),
not an assumed unsquared action on arbitrary modular twists.

After this categorical step, the retained exact arithmetic reduces to:

| Added moment | Complete target cases | Survivors at root budget 98 |
| --- | ---: | ---: |
| Fifth | 10 | 4 |
| Tenth | 20 | 4 |
| Twentieth | 100 | 2, both of minimum cost 94 |
| Eighth | 66 | 0, minimum cost 109 |

The 196 reused primal/dual witnesses satisfy 19,552 independently reconstructed
dual inequalities. The earlier owner replay also checks the ring's 2,744
associativity triples, fourteen induction vectors, rotation dimensions,
finite-range endpoints and an altered-target rejection. No LP optimizer is
needed to check these witnesses. The original 662 certificates remain intact.

The all-conductor argument remains essential: Cauchy's theorem restricts prime
support to `{2,5,7}`, not the exponents. Ramanujan and geometric sums show that
omitted higher-power orbits have zero selected moments and positive cost.
Discarding them relaxes the lower-bound problem. A finite conductor search
alone would not establish this claim. The primary inputs are
[BNRW, Theorem 3.9](https://arxiv.org/html/1310.7050v3#S3),
[Ng--Schauenburg, Theorem 4.1](https://arxiv.org/html/math/0601012#S4), and
[the rotation identities](https://arxiv.org/html/math/0503167#S5), together
with the induction decomposition reviewed in the original receiving.

### Removing the pseudounitary restriction

[Schopieray's published Lemma 3.1](https://londmathsoc.onlinelibrary.wiley.com/doi/10.1112/jlms.12789)
states that a categorification whose simple FP dimensions lie in `{1,d}` has
a **pseudounitary Galois conjugate**. The [arXiv HTML version](https://arxiv.org/html/2208.07319#S3.SS1)
of the lemma omits that qualification; use the published statement. It does not assert
that every original categorification is itself pseudounitary.

Applied here, the inference is short: a hypothetical complex categorification
would have a pseudounitary Galois conjugate with the same integral fusion
coefficients, contradicting the reviewed obstruction. Thus that argument
supports noncategorifiability over the complex numbers, not merely failure of
one pseudounitary construction. The same bridge applies to the reviewed C3
whole-ring obstruction. It does **not** automatically extend a selected
source-model exclusion: that needs its own coverage or Galois-closure proof.

No defect was found in the reviewed argument. The mathematical bridge is a
cited theorem and written deduction, not a new machine proof. Specialist
independent review and priority judgment remain separate; no rejection rule
is added to the maintained verifier.

## Prior art and attribution

The existing extensive literature comparison uses the actual fusion rules,
generalized near-group/quadratic/stretched-HI terminology, dimensions and root
moments. This receiving checks the consequential source statements again; it
does not turn a negative search result into proof of priority.

| Product | Defensible contribution and limit |
| --- | --- |
| C3 inversion, uniform `m >= 2` | The `m=2` eighteen-root obstruction already occurs in [Dong--Palcoux--Plessis, v1, Lemma 5.2](https://arxiv.org/html/2609.33272v1#S5.SS2), before this campaign. General arithmetic uses existing root-length tools. Any additional contribution lies in the noncommutative rank-6 centre calculation/application, not a new root-length theorem; its priority is unconfirmed. |
| C7 inversion, uniform `m=2` | No directly matching published exclusion or immediately applicable general classification was located in the reviewed sources. The potentially distinctive result is this ring-specific combination of induction, Galois parity and exact higher moments. Neither those underlying tools nor the ring family itself is new. |
| `C3^3` finite-quantum-dilogarithm exclusion | [Radchenko--Wheeler, Remark 6](https://arxiv.org/html/2609.21892v2) already records the exclusion. Another replay is not a new theorem. |
| `C4*C2^2`, `C4^2*C2`, `C8*C2^2` source exclusions | Potential case evidence for the same paper's two-generator conjecture; not unrestricted category nonexistence or a proof of that conjecture. In particular, the retained `C4^2*C2` certificate excludes the positive FP root only; transporting the entire metric base is a separate requirement. |

Two possible shortcuts do not currently replace the C7 argument:

- [Schopieray, Proposition 4.2.14](https://arxiv.org/html/1904.09418#S4.SS2)
  excludes prime multiples of fundamental units. Here `Norm(D)=9800`, not
  a prime square, so this proposition does not directly apply.
- [Gannon--Schopieray--Yadav, Remark 6.4](https://arxiv.org/html/2609.25185#S6)
  relates an existing stretched category to near-group data of group order 49
  and multiplicity 98 in this case. It neither constructs this category nor
  supplies the central algebra required for the reverse operation. A known
  near-group ring is not enough to reverse that implication.

The [C2 quadratic classification](https://ems.press/content/serial-article-files/51094?nt=1)
also has a multiplicity-two positive example, the 2D2 even part (Theorem 3.1).
The C3/C7 negatives cannot be generalized to all uniform multiplicity-two
categories. Independent specialist review should compare the exact rank-14
proposition and the 196-witness proof, rather than ask whether the broad
families or indicator methods were previously known. No external message or
priority claim is published by this receiving unit.

## Current rank-16 research: bounded direction assessment

The running campaign has closed twelve specified nonzero weighted-moment fibers,
768 partial cups, in the selected trace-five, positive-sign `omega1/xi0`
chart. This is not 768 categories or an exclusion of the full chart. The
retained packet leaves the other 380 associator parameters free and includes
the zero parity-block bilinear-norm case without division by that norm.
Its full proof is not independently requalified here.

The next completed packet instead profiles the original forty selected source
equations over the **general six-amplitude trace-five cup**, with all 380
ordinary parameters free. It retains the original linear maps and uses only
the full nonzero denominator, without importing weighted-zero relations.
This has more potential coverage than adding another fixed fiber.

The source profile reports 1,865 distinct source monomials, a cached sequential
term-product upper bound of 1,432,285, an uncollected forty-equation output
bound of 1,407,668 terms and degree at most nine. Profile construction took
about 0.4 seconds and about 64 MB recorded RSS. This receiving independently
checks the exact integer product/sum bookkeeping and parameter counts. It
does not verify all substitutions or infer polynomial rank, solve time, memory
requirements, a generic obstruction, or complete F from those bounds.

A subsequent retained profile changes coordinates by `u_j = Omega*y_j` for
the 380 free parameters. Since `Omega` is nonzero on the declared domain,
this is invertible, not a new equation or gauge restriction. The reported
uncollected output bound falls to 481,034 terms and the degree bound to six;
the cached product bound is 497,989. These are representation/support bounds,
not measured solve speedups. The program reports 2,601 affine and fifteen
trace pullback bindings; this receiving checks the bound bookkeeping, not an
independent replay of all those symbolic identities.

Direction judgment: use this symbolic domain to test whether one structural
relation can replace many fiber checks. A relation must bind the original
equations and its denominator/domain; failure to find a constant-weight
relation is not consistency or nonexistence. Reassess after the bounded
structural result or a diagnostic, rather than silently select the full
integer-moment census. Alternative constructions remain available. Heavy
nonlinear work still needs its actual resource and scientific-value assessment;
this profile does not authorize it. A future NF success would not supply R
or identify a new centre/TQFT automatically.

### Independent general-equation receiving

A subsequent finite audit starts from the retained original forty polynomials
and their affine maps, without importing campaign arithmetic or the category
verifier. It independently reconstructs all 2,601 affine numerators over
`Q(sqrt(65),i)`, then expands all forty denominator-cleared source equations.
Every one of the 31,571 collected terms matches the producer's symbolic output.
This is literal rational-coefficient equality, not a numerical fit or a
finite-field sample. The change `u_j = Omega*y_j` is reversible on
`Omega != 0`; it assigns none of the 380 associator parameters.

The denominator is exactly `Omega = 2 + sum_j(X_j^2 + Y_j^2)`.
The retained moment-cover argument makes it nonzero for its rational-moment
domain: `Omega = 1/p_(0,0)` and each normalized Fourier square has a nonzero
`sqrt(65)` coefficient and rational remaining part. Neither parity-block norm
is a denominator, so their zero cases at weighted moment `m0 = +/-2` are not
removed by this rescaling. This audit does not independently requalify the
earlier full cup/source-coordinate coverage proof or extend the forty selected
necessary equations to the complete coherence ideal.

The equation-weight reduction also passes literal independent reconstruction:
all 212 ordinary-monomial columns agree, including 108 zero base-column images
and 103 nonzero residual rows. The retained map has 24 visibly independent
free **equation weights**, not 24 remaining F parameters. A nonzero rank-16
base specialization, together with those 24 independent kernel vectors,
certifies the uniform base rank 16. The remaining problem is a `103 x 24`
polynomial system for weights of source equations; all 380 ordinary associator
parameters and the other six traces remain unassigned. Setting every ordinary
coefficient to zero is appropriate for a polynomial identity between equations,
not a requirement on an individual associator solution.

An independent finite-field diagnostic specializes the original equations at
three amplitude tuples over each of `F_101` and `F_181`. Both fields admit the
declared square roots; every used rational denominator and `Omega` remains
invertible. Original/scaled pullbacks, retained numerators and all weight
columns agree at all six points. Each non-cup coefficient matrix has rank 38,
with an explicitly retained nonzero 38-by-38 minor. Consequently its generic
characteristic-zero rank is **at least 38**, and the rational-function
equation-weight kernel has dimension **at most two**. Six rank-38 samples do
not prove the generic upper bound 38 or the rank at every allowed moment fiber.

Including the constant column gives ranks 39, 39 and 38 for tuples
`(1,2,3,4,5,6)`, `(2,3,5,7,11,13)` and `(1,1,1,1,1,1)` respectively, over both
primes. Nonzero augmented minors are retained too. Those specializations are
diagnostics, not claimed integer-moment cups or characteristic-zero
nonexistence certificates. In particular, special loci and possible vanishing
pivots must remain visible when deriving a generic identity. Altering a cup,
a retained numerator or the weight map is rejected; zeroing a minor row makes
its determinant vanish in all six cases.

Before closeout, the researcher supplied a polynomial relation supported on
source numerators 0, 17 and 21. Independent exact multiplication checks all
37,030 term products: the full combination is identically zero. Changing the
first weight by one instead leaves the 193-term first numerator, as expected.
This is a nonzero weight vector giving a **source identity**, not a nonzero
cup obstruction. It supplies a generic rank upper bound 39. Together with the
retained augmented minors, the full source-coefficient matrix has generic
rank exactly 39; the non-cup coefficient rank lies in `[38,39]`. These are
linear ranks over the rational-function field of amplitudes, not nonlinear
independence counts, dimensions of F solutions or ranks at every special cup.
No unknown amplitude polynomial was divided out in this audit.

The literal expansion/weight audit took 2.93 seconds with recorded peak RSS
about 250 MB; the six-point and adverse-control probe took 2.53 seconds.
The final relation check took 0.19 seconds. These are audit costs, not nonlinear
solve speedups. Evidence and the small independent programs are retained under
`WORK/theory-generic-cup-review-20261012-fHteDB` as `exact_expansion.py`,
`exact-chain.json`, `probe.py`, `probe-full-chain.json`, `check_relation.py`
and `exact-three-source-relation.json`. Earlier probe outputs retain their
narrower scope. No source checkout, environment or DB copy was created; the
original campaign materials are read-only inputs.

Reassessment: the suggested relation is now checked and is zero, so it does
not itself exclude a cup. The next useful research question is whether an
independent combination yields a genuinely nonzero cup-only constraint, with
all exceptional loci accounted for. Compare that outcome with an alternative
construction before automatically adding fixed fibers or unchanged benchmarks.
No unrestricted solve, heavy restart, verifier rejection rule, complete F,
new-category claim or new framework-release obligation follows from this audit.

### Special loci and coupled weight blocks

The follow-through independently reconstructs the primitive identity
`q*(a+b)*P0 + a*P17 + b*P21 = 0`, with `a = 1-sum(Y_j)`,
`b = 1+sum(X_j)` and `q = (7-sqrt(65))*Omega/16`. All three multiplication-back
bindings to the previous weights pass, as does the complete primitive source
image. Cancelling the nonzero polynomial `2*(X1-X2)` in the polynomial ring
does not divide by its value at a cup. The identity therefore also holds at
`X1=X2`. The common-weight zero locus `a=b=0` is not excluded.

Two diagnostic points illustrate the boundary. Over `F_101`, the original
non-cup and augmented ranks are both 38 at `(1,1,1,1,1,1)`, where the cancelled
factor vanishes but the primitive vector does not. Both ranks fall to 35 at
`(-1,1,-1,1,1,-1)`, where `a=b=0`. Neither point is asserted to satisfy rational
moment conditions; this is a check against unjustified pointwise rank claims,
not an admissible category example.

An independent standard-CAS calculation gives generic nullity one for the
eight-row block on weights `(18,23,35)` in the retained **pre-Omega**
four-pivot matrix. It checks every polynomial image and takes 44.02 seconds,
with about 156 MB peak RSS; no whole-solver speedup is inferred. A separate
polynomial cross-product construction then joins this block to the eight-row
block on `(18,23,34)`. Its nonzero vector annihilates all sixteen rows.
A retained nonzero 3-by-3 minor over `F_101` supplies the matching lower bound:
their joint generic rank is exactly three on these four weight coordinates.
An altered-weight control fails. No parameter factor is divided out.

All sixteen block rows are independently bound to the original forty source
numerators through the retained polynomial weight map. This last audit and
joint-kernel check take 1.74 seconds. The claim is compatibility of the two
auxiliary **weight** blocks, not consistency of the nonlinear F equations,
coverage of every special fiber, or a nonzero cup constraint. It does not
independently qualify every intervening generic-kernel reduction.

The existing independent-audit root retains `primitive_checks.py` /
`primitive-special-loci.json`, `small_block_probe.py` / `small-block.json`, and
`coupled_blocks.py` / `coupled-source-bound.json`. The earlier `coupled-blocks.json`
has the narrower block-only scope. Reusable evidence was queued to the existing
researcher without a route mandate or a new agent. Its remaining-row and
cup-coefficient investigation continues; this bounded audit is complete and
adds no production tool or release requirement.

### Independent cup-domain and original-source binding

The next audit reconstructs the two four-character Fourier transforms, the
rank-one residual matrix, the complete nine-by-nine cup and its bilinear
metric directly from the six amplitudes. All 64 residual-square, 81 cup-square
and 81 metric identities pass over exact rational coefficients in
`Q(sqrt(65),i)`. The metric uses ordinary transpose, not Hermitian conjugation;
these checks do not establish unitarity or complete F.

Independent reconstruction also checks all eight normalized Fourier squares
and all seven moment identities. Their nonzero irrational coefficients prove
nonvanishing at rational moments; the square ratios give `Omega*p00=1`.
The two explicit `m0=+/-2` controls preserve a zero parity-block norm while all
eight Fourier squares remain nonzero. No division by that norm is introduced.
Altered cup and square data fail the corresponding identities. This verifies
the displayed parametrization and normalization, not a proof that every
category lies in this chart. The audit takes 2.98 seconds and about 30 MB RSS.

Three additional off-pattern amplitude tuples over each of `F_101` and
`F_181` again give non-cup rank 38 and augmented rank 39. Every nonzero minor
is retained, and original source pullbacks are reconstructed. These remain
generic lower bounds, not a rank-38 upper-bound proof. An initially chosen
tuple has `Omega=0` modulo 101 and is rejected by the existing domain check;
it is retained as an adverse control, not counted as a valid specialization
or mathematical failure. The six valid probes take 2.01 seconds.

Finally, the audit composes the four-weight map and recomputes **all 212
columns directly from the forty original source numerators**, without trusting
intermediate zero flags. All 197 zero columns, fourteen remaining non-cup
rows and the cup-only coefficient agree literally. An altered source weight
fails. The 376,211 map-composition products and 16,357,806 source products take
78.51 seconds, with about 623 MB peak RSS. This binds any later combination
to the original equations; it is not a kernel-completeness proof or a claim
that any of the 380 associator coordinates have been solved.

The existing audit root retains `cup_domain.py` / `cup-domain.json`,
`fresh_rank.py` / `fresh-rank.json` and `source_weight_binding.py` /
`four-weight-source-bound.json`. No campaign implementation is imported and
no original data, frozen tool, DB or maintained verifier is modified.

### Nonzero cup consequence from the original equations

The researcher's proposed second four-weight vector now passes independent
exact checking. All three multiplication-back identities bind its cancellation
of `X1-X2` to the two-row cross product. All fourteen non-cup images vanish,
but its cup-only image `C` is **nonzero**, with 19,866 terms and total degree
13. This is an actual necessary polynomial condition, not the previous zero
source identity. The independent image check takes 16.61 seconds, about
460 MB RSS, and rejects an altered weight.

There is a short original-source proof of the generic rank conclusion. The
complete column binding above lifts this vector to weights of the original
forty equations. Its nonzero cup image makes it independent of the previously
checked zero source identity. Thus the non-cup coefficient matrix has at least
two independent kernel vectors; the retained nonzero 38-by-38 minor gives
the matching lower bound. Its generic rank is **exactly 38**, while the
augmented rank remains 39. This argument does not require trusting the
completeness of every intermediate kernel reduction. It is not a statement
about nonlinear solution dimension or rank on each special cup.

Two structural-factor tests, each with exact multiplication back, give

```text
C = Omega * b^3 * H,
b = 1 + X1 + X2 + X3,
degree(H) = 8,  H has 1,932 terms.
```

The tests take 1.96 seconds. Since `Omega` is nonzero on the checked
rational-moment domain, every completion in this scope must satisfy
**`b=0` or `H=0`**. The `b=0` branch is retained, not divided away. Cancelling
`X1-X2` in the polynomial identity did not exclude that locus either.
This is not a complete factorization, a classification of surviving moment
fibers, an exclusion of the whole chart, or a complete category. The necessary
condition may have many solutions; they still need the remaining coherence
equations. Mathematical priority is not asserted.

Evidence is `final_constraint.py` / `final-constraint.json` and
`constraint_factors.py` / `constraint-known-factors.json` in the same independent
audit root. The candidate's original research attribution is retained. The
next research decision is whether this condition supplies useful broad
moment/structural information, compared with another cup trace or construction;
it does not authorize enumerating all fibers or reopening the framework.

### Integer-moment branches reduce to one sextic

The subsequent research factorization and symmetry argument have now received
independent exact checks. Preserve the notation above: `H` is the degree-eight
polynomial; call the remaining sextic `S` here, although the producer's later
shear records name that sextic `H`. With `s=sqrt(65)`, multiplication back to
the independently retained cup consequence gives

```text
H = -3*(s-7)/16 * L1 * L2 * S,
L1 = -2 + X1 + X2 - X3 - Y1 - Y2 + Y3,
L2 =  2 + X1 + X2 + X3 - Y1 - Y2 - Y3.
```

`S` has 227 terms and total degree six. Its factorization proposal is reused,
but the coefficient multiplication is independent of campaign code. An
altered factor fails. No irreducibility claim is needed.

**The `b=0` branch is impossible at every integer moment assignment in this
parametrization.** Write the four unscaled Fourier squares as
`q0=16*p00=B-3*s` and `qj=16*p0j=Aj+s`, for `j=1,2,3`. The known moment
formulas give integer `B,A1,A2,A3`; these affine bindings are checked literally.
For four independent root variables, the exact eight-sign identity is

```text
product_(e1,e2,e3 in {+1,-1}) (w0+e1*w1+e2*w2+e3*w3)
  = Delta^2 - 64*q0*q1*q2*q3,
qj = wj^2,
Delta = sum_j(qj^2) - 2*sum_(j<k)(qj*qk).
```

Every one of the `9^4=6,561` residues of `(B,A1,A2,A3)` is checked in
`(Z/9Z)[s]/(s^2-65)`. None makes the right side zero: 6,318 are already
nonzero modulo three, and 243 require modulo nine. A zero value over
`Q(sqrt(65))` would have two zero integer coefficients and hence reduce to
zero, so the residue result excludes it. If `b=0`, choose `wj=w0*Xj` with
`w0^2=q0`; one of the eight factors would vanish, a contradiction. This does
not assume independent squareclasses or positivity. Zero controls outside
the specified square forms and an altered sign-norm identity behave correctly.
The result covers arbitrary integer moments, not just a finite spectral range;
it is not asserted for all rational moments.

The linear factors require a different argument. Four relabelings act by
even sign changes of the three `Y` amplitudes, fixing `b`, `S`, `Omega` and
all seven moments. The receiving reconstructs each relabeling from the actual
fusion labels and matrix basis, checks its known associators and all 2,193
affine rows, then checks the cup inclusion/left inverse and generic Fourier
vector. Thus it preserves the entire 408-coordinate source chart. It does
**not** impose the old automorphism-fixed ansatz or specialize the moments.
Naturality of relabeling transports each necessary source equation for a
complete extension; a fresh full pentagon verification is not claimed here.

If `b*S` were nonzero, each relabeling would force one of its two transformed
linear factors to vanish. All sixteen choices have checked row-combination
certificates. Four force a known nonzero Fourier amplitude to be zero; twelve
force `y=+/- (x+2)`. For squares `(B+s)/(A-3*s)` and `(C+s)/(A-3*s)` with
integer `A,B,C`, the latter relation implies `14*A=3*(B+C)`. Substituting
`A=3*k`, `C=14*k-B` leaves

```text
(B-7*k)^2 = 48*(k^2-65).
```

The exact coefficient identities pass; all 81 residue pairs modulo nine
exclude this equation. A changed-radicand zero control is retained. Hence
`b*S=0` is necessary, and the independent `b!=0` result leaves **`S=0`**.
This argument uses the four transported packets, not only the untransported
forty equations. It does not say that the linear factors can never vanish:
their intersections with `S=0` remain allowed.

The independent factor/norm/moment check takes 0.09 seconds, about 30 MB RSS;
the source-symmetry and sixteen-branch check takes 0.25 seconds, about 133 MB
RSS. Evidence in the existing audit root is `cup_factor_branches.py` /
`integer-cup-branches-bound.json` and `cup_shear_branches.py` /
`integer-cup-shear-branches.json`. The earlier, narrower factor receipt remains
readable; no original source or result is overwritten. The researcher's
parallel modulo-three/modulo-nine derivation reaches the same `b` conclusion.

This closes a finite, whole-domain branch reduction, not the rank-16 problem.
The sextic may have solutions, and all 380 ordinary associator coordinates
remain unsolved. No complete F, new category, full-chart exclusion, priority
claim, trusted rejection rule or framework change follows. The next useful
question is whether `S` under the exact square relations yields a broad
obstruction or a tractable surviving component. Compare that against another
cup trace/construction before a larger computation; do not launch the complete
moment census merely because it is finite.

## Evidence, receiving and completion

The original campaign root is
`WORK/theory-open-research-20261008-Z9K4Cxun/research`. Reuse these materials
in place; no category DB, environment or source checkout was copied:

- `owner-product-review-20261012.md`: complete inventory, proof review,
  literature comparison and their limits;
- `c7m2-pseudounitary-obstruction.txt`, `data/c7m2-pseudounitary-obstruction-v1.json`,
  and the four `work/c7m2-*-moment-bounds-*` directories: original derivation
  and exact witnesses;
- `work/owner-product-audit-20261012-zzQ7Tu/audit_arithmetic.py` and
  `proof-audit.json`: independently rebuilt arithmetic and the shorter chain;
- `data/c4c2c2-obstruction.json`, `data/c4c4c2-obstruction.json`, and
  `data/c8c2c2-obstruction.json`: source exclusions with their actual domains;
- `c2cube-m2-omega1-xi0-trace5-general-moment-cover.txt`,
  `c2cube-m2-omega1-xi0-trace5-small-weighted-permutation-exclusion.txt`, and
  the `data/c2cube-m2-omega1-xi0-trace5-general-source40-profile-v1.json`
  and `data/c2cube-m2-omega1-xi0-trace5-general-scaled-source40-profile-v1.json`
  profiles:
  the new research checkpoints, not qualified category records.

This finite receiving corrects the stale current-facing pseudounitary-only
scope and packages the already checked arithmetic for review. It deliberately
does not rerun unchanged Lean builds, all 662 certificates, full-category
verification or the parallel-verifier benchmarks. Original research programs
stay experimental. Full-chain may consume the scoped findings as research
context, not DB entries or physical predictions; no consumer API changes or
mandatory downstream implementation follows. Author/specialist review and
future priority evidence remain explicit, not completion gates invented for
P1-A/P1-R. Current priorities remain in the [roadmap](../ROADMAP.md).

The initial receiving checked 523 local file links, the named evidence and four
moment directories, and the quoted certificate totals. After the general-cup
audit, all 561 local file/self-link references in the three updated documents
resolve at the file-target level, and the new report anchor is checked. The
83-dependency scientific-reference check, scoped privacy and whitespace checks
pass; the original ledger prefix and other-owner checkpoint history remain
unchanged. This validates reporting and navigation, not the full mathematical
proof or novelty; the unchanged baseline's native tests and common gate are
not relabelled as new results.

## Publication boundary — 2026-10-13 UTC

This is a scientific-record delivery on reviewed main `fc6d0a59d`, not adoption
of campaign methods into the maintained framework. The original local receiving
history is preserved; its five commits contribute the following distinct results:

| Original owner commit | Received scope |
| --- | --- |
| `2171dc68c` | Exact C7 statement, cited Galois bridge, prior-art limits and general-cup profile |
| `502373afb` | Literal forty-equation substitution, weight-space interpretation and source identity |
| `cc388afa0` | Special zero loci and the coupled weight blocks' original-source binding |
| `f1c44e392` | Cup-domain checks, complete coefficient binding and nonzero degree-eight consequence |
| `d88f5034c` | Integer-moment branch reduction to the necessary sextic |

The report retains the campaign's research attribution separately from the
independent receiving calculations. These are later results, not replacements
for the Multiplicity Laws contribution or evidence of priority. The original
commits and external evidence remain recoverable in their existing locations.
No original evidence is overwritten. PR #265 owns the earlier `f0c173e85`
documentation reconciliation, including its author-packet discussion; the fixed
source link above avoids depending on that unmerged document anchor. Its
current-main reconciliation remains with the receiving owner. The superseded
local proof-tool commit is excluded: #275 already delivered that capability.

Publication preparation confirms the thirteen final audit receipts are readable
with their original proposition-specific fields, including the finite-field
receipt's six cases and adverse controls. No new common evidence schema is
imposed. Reading successful receipts is not a new mathematical replay.

Two bounded **actual** replays then pass using the unchanged independent audit
programs and original research inputs:

- `cup_factor_branches.py`: factor multiplication, exact moment/sign-norm binding,
  all 6,561 residue cases and adverse controls; 0.102 s, 29.34 MB recorded RSS.
- `cup_shear_branches.py`: four source-chart actions, all sixteen linear choices,
  all 81 conic residues and adverse controls; 0.283 s, 133.27 MB recorded RSS.

Their new receipts are `integer-cup-branches.json` and `integer-cup-shears.json`
under `WORK/theory-generic-cup-review-20261012-fHteDB/publication-20261013-fb8vvq`.
This reuses the 9.7 MB independent audit root and existing environment; it does
not create another source checkout, DB, Lean project or heavy computation.
The earlier full original-source binding and C7 arithmetic are retained at
their recorded scope, not counted as new replays. The published Lemma 3.1 was
rechecked at its cited primary source: preserve Galois conjugacy rather than
asserting that the original category is pseudounitary. No new priority search
or specialist acceptance is claimed.

Independent receiving should review the proposition, categorical prerequisites,
arithmetic evidence and their linkage separately. `WORK` denotes the existing
shared retained-work storage, not a repository path or downloadable proof bundle.
A reviewer without those inputs needs the original witnesses and independent
programs from the owner; the PR prose alone cannot recheck the entire proof.
Replays use fresh outputs and must not overwrite earlier records.

Full-chain may use these as scoped research context. No category input contract,
complete DB record, physical prediction, sound-pruning rule or mandatory consumer
implementation is introduced. No numerical receiving is required by this unit.
Independent scientific review and authorized merge remain open. The finite
delivery ends there; subsequent centre/cup research and novelty remain separate,
and do not automatically extend P1-A/P1-R or require another formal proof.

### Composition after the earlier receiving packet — 2026-10-13

Full-chain has read both independent reviews of `76c4ca26f` and checked the
unchanged mathematical report, original-source references and stated limits.
Those reviews replay the retained C7 arithmetic and source-bound cup reductions;
they do not mechanize the categorical bridge, establish priority or solve the
remaining sextic locus. Their scientific evidence remains attributed to its
original source and review, not counted as new mathematics in this composition.

This packet now follows #265's current-main receiving `f25bb4602`, based on
merged main `f0e2cf1d9`. Both completed-state history and all original task-event
payloads are preserved using the existing writer. #265's author discussion and
operating guidance remain with that earlier publication. The six-file diff
against #265 changes only theory documentation and coordination; all numerical,
lattice and exact-kernel executable bytes are unchanged. Relative links,
ledger-prefix/history preservation, lifecycle and outbound-content checks
qualify the composition. Updated-head independent review and authorized merge
remain separate; no original scientific campaign needs another run for these
documentation conflict resolutions.

### Independent review and merged closeout — 2026-10-13

The current-head independent reviews found no actionable defect:

- #265 at `f25bb4602`: [composition review](https://github.com/TanTsiChen/autoTQFT/pull/265#issuecomment-6149812477)
  and [issue-oriented review](https://github.com/TanTsiChen/autoTQFT/pull/265#issuecomment-6150428530).
- #279 at `8f9b9b4f0`: [scientific/composition review](https://github.com/TanTsiChen/autoTQFT/pull/279#issuecomment-6149923559)
  and [issue-oriented review](https://github.com/TanTsiChen/autoTQFT/pull/279#issuecomment-6150428880).

These reviews check the original-source arithmetic, scope and preserved task
history. The later #279 review also replays all 2,601 affine identities, forty
source expansions /31,571 terms, 212 source columns, factor/branch controls
and the shortened C7 chain's 196 certificates /19,552 inequalities. These are
replays of retained audit programs, not a new independent checker, complete
categorical formalization or new priority finding. The earlier updated-head
review checks the published Galois-conjugacy lemma; the later issue-oriented
review explicitly reports its publisher-access failure rather than claiming
another primary-source check. All original limitations above remain in force.

The operator merged #265 at `11a375951`, then #279 at `3c609dad7`. The theory
development worktree fast-forwarded to the latter. Its complete Git tree equals
reviewed `8f9b9b4f0`; both main CI checks pass. The previously passed ordinary
common gate and exact scientific replays therefore retain their unchanged
source scope. Post-merge closeout checks documentation, ledger preservation,
original-result consumption and the publication boundary; no unchanged native,
Lean or research campaign is repeated for the merge commits.

The local closeout passes the ordinary common development gate, all 576
relative links/anchors, ledger-prefix/history preservation and lifecycle checks.
The existing cold-reader reopens all seven original remote records and exports
all four positive category-to-lattice views with execution imports forbidden;
inputs, producing sources and scientific outcomes agree with the retained
baseline. This is original-result consumption, not another verification run.

This closes the bounded receiving/publication unit, not the discovery goal,
specialist/author adoption, heavy-site qualification #250, native-goal recovery
#233 or whole-repository P1-A/P1-R/M3 acceptance. No complete new category is
claimed and no maintained verifier rule, scientific API or mandatory research
route is added. The authorized independent campaign continues separately;
C12 stays retired and the old rank-24 attempt remains unresolved/deferred.

Original proof inputs, audit programs and receipts stay at the retained locations
listed above. This closeout creates no new frozen checkout, scientific-data copy
or transfer archive, and does not retire paths still used by the researcher or
independent receivers. Private execution/auth configuration remains local.

## Independent omega12 linear and gauge receiving — 2026-10-14 UTC

**The retained algebraic reduction passes at its stated conditional scope.**
This is new bounded receiving of the ongoing independent research, not an
extension of #279's already closed publication, a complete category or adoption
of a maintained tool. The subject is the rank-16, multiplicity-two partial chart
with pointed cocycle label `omega12`, `Xi=1` and selected `kappa=4`. Those labels
select one research presentation, not a category identity or a search whitelist.

The question is whether the retained linear and vertex-gauge reductions lose
possible completions of that presentation. The check reconstructs coordinates
from the original fusion products and uses its own matrix and weighted-graph
arithmetic. It imports no campaign proof helper or production verifier. The
researcher's newer calculations continue separately; this unit does not chase
each subsequent equation or claim to finish that investigation.

### Checked proposition and denominator

- Reconstruct all admissible triple-fusion paths for the declared partial
  domain: at most two noninvertible inputs, plus pointed outputs of three
  noninvertible inputs. All 19,968 supplied F blocks cover that domain; all
  36,352 nonzero coordinates have the required unchanged vertex-gauge weight.
  Both paths and multiplicity indices come from original N, not the research
  helper's path enumerator.
- Solve the 64 supplied diagonal mixed actions directly. Their complete
  allowed matrix-coordinate counts are
  `353,192,192,192,320,192,192,192`, totaling 1,825. The retained invertible
  permutation witnesses have support in those spaces. Gauge weights also
  agree on all 4,096 transported blocks and 263,168 monomial coordinates.
- Reconstruct K and H from the sixteen retained five-edge products for the
  two sign branches. Independently solve every coordinate of the necessary
  linear equation `(H K) X = X (K H)`, intersected with the mixed support,
  by weighted graph propagation. All 16,514 matrix coordinates are included,
  including components forced to zero. The disjoint-support bases agree
  exactly up to their constant fourth-root phase. Each branch has dimensions
  `209,96,96,96,160,96,96,96`, totaling 945.
- Check all 64 retained cup-coordinate polynomials against the stated product
  relations. With the supplied pseudounitary cup premise,
  `z=epsilon*(d-16)`, `d^2=16d+1`, the exact identity `z*d=epsilon` proves
  nonzero z. Each pair has `u_h*v_h=i^p_h*z`, so the proposed inverse-u vertex
  gauge is defined. Original tree weights give opposite exponents for u and v;
  K/H and each linear basis vector preserve the required weight structure.
- Independently reconstruct every entry of all sixteen normalized affine
  matrices: 3,650 represented coordinates, their constants, zero omissions
  and free-coordinate mapping. Each sign branch fixes seventeen distinct
  coefficients and retains exactly 928 free coefficients. These count the
  affine **necessary linear parameterization**, not the dimension of the
  nonlinear solution variety, a proof of existence or two inequivalent categories.

The complete receiving command passes in 0.590 s with 178,061,312 bytes peak
RSS on the recorded local runtime. Seven actual mutated-input controls pass in
4.427 s: changed known-tree weights, a dropped linear basis vector, altered K,
a changed cup-product phase, an altered affine constant, a dropped free
coordinate and an omitted sign branch are all rejected at their mathematical
boundary. Two additional algebraic controls reject an altered cycle phase and
a forbidden matrix unit. All six original JSON inputs remain byte-identical.
These measurements describe the audit, not category verification or a claimed
research-method speedup.

### Limits and framework disposition

The supplied mixed actions and square/cup edge expansions are inputs to this
check. It does **not** independently rederive them from every original pentagon,
repeat the researcher's 131,072 mixed-equation calculation, or discharge the
categorical pseudounitary cup premises. It establishes the checked algebraic
consequences of those supplied inputs. Nonlinear squares, remaining four-
noninvertible pentagons, full rigidity, complete N/F acceptance and novelty are
still unproved by this unit. No complete candidate was submitted to the public
verifier here, so it is not another whole-verifier qualification.

No supported-core defect is reproduced in this scope. The researcher can
change the chart, write exact experimental methods and retain partial findings
without registering a constructor or changing trusted acceptance. This is
observed external-agent method use, not qualification of the confined DSH
adapter, universal research effectiveness or all possible framework boundaries.
The remaining equations are a mathematical research problem, not evidence that
the verifier refused a complete supported input. Keep the experimental methods
with their research product; no new core package, theorem registry, Lean gate
or mandatory search stage is justified by this result.

### Reproduction and storage

The existing external campaign holds the six original `data/` JSON inputs:
`c2cube-m2-ring-center-v1.json` and the `c2cube-m2-omega12-xi0-` records ending in
`selected-partial-v1`, `three-transport-v1`, `pointed-normalization-v1`,
`square-cups-v1` and `cup-gauge-v1`. Its original methods and partial-scope
evidence remain there. No completed DB, frozen source or active agent file was
edited by the receiver.

The external audit root `WORK/theory-omega12-receiving-20261013-Vl8GZ8lQ/`
retains `audit_reductions.py`, `test_audit.py` and
`linear-gauge-complete-controls.json`. Using the existing theory interpreter,
run `audit_reductions.py <original-research-root> <fresh-output.json>` and
`test_audit.py <original-research-root>`. The controls create temporary mutated
fixtures, symlink unchanged originals read-only and clean their fixture roots
on exit. Only the small audit sources and final receipt are retained; no new
checkout, environment or scientific-input copy is kept. This is a research
receiving program, not a new supported public interface.

The ordinary common development gate, six-file privacy check, local-link and
task-ledger checks pass for the documentation handoff. This does not rerun the
native theory battery or full release gate. The partial scientific result has
no new category-to-lattice consumer requirement and must not hold the separate
execution handoff open; later adoption as a trusted tool would be another,
justified scientific qualification decision.
