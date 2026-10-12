# Multiplicity Laws Research Campaign: bounded receiving review

This is a dated intake review, not acceptance of the whole campaign, a new
category, a universal multiplicity theorem or a framework extension. The
research contribution remains attributable to the incoming campaign; the
checks below are subsequent receiving work.
The [manuscript/premise handoff](#manuscript-and-premise-handoff--2026-10-09)
reconciles the supplied continuation and current author tasks without changing
the original proof packages or conflating their assurance scopes.

## Sources and disposition

The fixed delivery is `tqft-multiplicity-laws-20260928` at
`9d88e5d821347e3e2399e70dec5e0983b8957a8c`, compared with its shared base
`a115350ad54d248f194120464d588c3cdcc455e9`. The initial receiving theory source
was `a4bc07ad`. No branch merge or remote publication was performed in that
September 30 intake. Later dated sections record their own sources and checks;
publishing this report does not merge the campaign or admit its category claims.

The delta has 57 commits and 238 added/changed files, with 27,011 added lines:
201 campaign-record files, 31 Lean-package files and six documentation/inventory/
task files. There is no net change to the live Python/Julia execution owners.
The campaign README explicitly classifies its programs and delegation records
as inert research material, not live owners or tests. Do not import this tree,
its task state or its roadmap as a framework delivery.

The two principal incoming reports are the
[construction campaign](https://github.com/TanTsiChen/autoTQFT/blob/9d88e5d821347e3e2399e70dec5e0983b8957a8c/docs/reports/tqft-multiplicity-campaign-2026-09-27.md)
and the
[multiplicity-budget study](https://github.com/TanTsiChen/autoTQFT/blob/9d88e5d821347e3e2399e70dec5e0983b8957a8c/docs/reports/multiplicity-budget-conjecture-2026-09-28.md).
They contain research beyond the earlier scalar campaign; the two campaigns'
rank-22 subjects must not be conflated.

| Material | Scientific value | Receiving boundary |
| --- | --- | --- |
| Structured high-multiplicity constructions | Session 03 reports two rank-22/max-2 complete N/F/R presentations; session 04 reports rank-18/max-2 relative local modules; session 07 reports rank-6/max-2 local modules. | Original category/proof and method roots were not supplied in the Git tree or located in the inspected local delivery. Reported PROVED is not yet receiving acceptance. |
| Construction identity and negative results | Exact modular data, proposed permutation/charge-conjugation gauging interpretations, neutral-sector comparisons and failed attempts can guide subsequent research. | Matching modular data is not categorical equivalence or a coherent action witness. Session 19's rank-18/max-2 Z3+3 centre verification timed out: no positive category verdict. |
| Multiplicity laws and reductions | Ring-level restrictions narrow possible counterexamples; indicator moments and rational separating certificates can avoid large missing-data solves in their proved domains. | The universal budget remains a conjecture in the delivery. Scoped certificate arithmetic is reviewed below; no new acceptance/rejection predicate is installed. |
| Lean developments | Explicit fusion realizations, ring reductions, conditional centre/indicator arguments and weak duality are useful research proof material. | September 30 intake was static; the [October 8 proof audit](#multiplicity-budget-proof-and-prior-art-audit--2026-10-08) independently rebuilds the delivery and checks its premises. Conditional theorems do not establish their hypotheses. No runtime/build dependency is added. |
| Tool feedback | Earlier empty-optional-input and native-failure feedback problems are relevant framework lessons. | #93/#94 are already addressed in the current PR #96-derived baseline. This intake did not establish another live-owner defect. |
| Tube/string-net research | Session 24's algebraic/model calculations are separate research leads. | Not numerical/model qualification; any consumer interpretation belongs to the full-chain/numerical owners. No implementation is transferred here. |

## Exact arithmetic checks

The external receiving checker reuses the supplied rational certificate and
orbit-coordinate formulas, then independently checks selected coordinates by
direct cyclotomic polynomial reduction. It does not execute the campaign's
search scripts or replay any category verifier.

- **6,432 near-group parameter pairs:** exact integer-radical signs reproduce
  the budget threshold `m <= 2|G|` on the stated grid (`1 <= |G| <= 64`,
  `0 <= m <= 3|G|+2`). This finite control is not a general proof or a
  categorifiability criterion. The rank-two ring `X^2 = 1 + 3X` violates the
  proposed budget, ruling out its use as an unconditional fusion-ring law.
- **14 certificate cases:** seven reported new exclusions, two known exclusion
  controls and five non-refutation controls. All rational branches in the
  supplied tables are covered. There are **816,000** exact functional
  evaluations over orders 1 through 12,000 in ten quadratic discriminants.
  The known exclusions are R(C3,12) and R(C1,2); the other controls are
  Fibonacci, R(C3,3), R(C5,5), R(C3,6) and R(C2,2).
- **Tail arithmetic:** 12,000 totient checks and a nonnegative-coefficient
  polynomial check support the reported totient estimate. The receiving checker
  derives the exceptional squarefree-`q` search limit from that estimate instead
  of inheriting `q < 200`; the largest required limit is 10. All resulting
  cutoffs fit inside 12,000; the largest exclusion cutoff is 4,872. The incoming
  cap therefore loses none of these cases, but is not a general-purpose bound.
- **60 independent coordinate checks:** direct averages in `Q[z]/Phi_L(z)`,
  using an independent Kronecker-symbol implementation, agree for both signs
  and both moments on 15 selected `(discriminant, order)` pairs. Adverse controls
  detect a wrong odd-order squaring sign and an overstrong dual functional.

For the seven reported new exclusions, the minimum dual value and allowed mass
are respectively:

| Ring | Minimum dual value | Mass W |
| --- | ---: | ---: |
| R(C4,12) | 89 | 151/2 |
| R(C2 x C2,12) | 89 | 151/2 |
| R(C4,16) | 134 | 128 |
| R(C5,20) | 203 | 202 |
| R(C6,18) | 575/2 | 339/2 |
| R(Rep S3,18) | 575/2 | 339/2 |
| R(C7,28) | 1022 | 398 |

Each exclusion certificate has maximum value 1 on the complete finite orbit
domain. None of the five controls is refuted; this does not prove their
existence. These checks validate the finite arithmetic and cutoff calculation,
not the entire categorical reduction or a machine-checked all-orders theorem.
The direct polynomial check is independent only on its declared finite sample;
the 816,000 evaluations otherwise use the incoming coordinate formula.

The complete diagnostic took **3.99 s wall**, **93,569,024 bytes maximum RSS**,
with zero swaps, using the existing qualified Python environment and SymPy
1.14.0. This is receiving cost, not a measured improvement of category search.

## Hypotheses that must survive any future use

The proposed budget is `M^2 + M <= D - r + 2`, where `D` is global
**Frobenius–Perron** dimension, not an arbitrary spherical dimension. Ring
reduction, categorical realization, spherical structure, centre identities,
certificate validity and complete-category verification are different claims.

Static inspection of `SphericalBridge.lean`, `SphericalBudget.lean`,
`EvenBudget.lean` and `SharpForm.lean` confirms explicit boundaries:

- `CentreData`/`CentreDataEven` supply centre, indicator and cyclotomic facts;
  their existence for every required realization is not constructed there.
- The obstruction conclusions can assert emptiness of these supplied-data
  interfaces. That is not by itself nonexistence of a fusion category.
- `conjecture_iff_sharp` assumes the named divisibility statement `hDS` and
  reduces the conjecture to another bound; it does not prove that bound.
- The incoming final Lean axiom-audit claim is not independently reproduced in
  this intake. No Lean toolchain was available on the selected environment's
  PATH; no new installation or package dependency was introduced.

The literature supports scoped bridges, not an unconditional budget rule:
Dong–Schopieray's Lemma 4.3 concerns divisibility for near-integral categories
with irrational FP dimension, while Corollary 4.1 supplies a relevant
Galois/pseudo-unitary reduction. Neither is the desired general sharp upper
bound. [Primary paper](https://arxiv.org/html/2407.15955v1).
Ng–Schauenburg Theorem 4.1 assumes a spherical fusion category; its indicator
formula cannot simply be attached to an arbitrary fusion ring.
[Primary paper](https://arxiv.org/pdf/math/0601012).

## Follow-through without framework expansion

1. Request references or a minimal artifact bundle for the session-03
   rank-22/max-2 and session-04 rank-18/max-2 constructions: actual complete
   category bytes, original verification/retention outputs, exact method source
   and helpers, and the corresponding history including typed failures. Do not
   request duplicate environments, full checkouts or whole unrelated databases.
2. Receive those bytes through the existing complete-data, proof and method
   readers. Preserve field/gauge, N/F versus N/F/R, extra-structure premises and
   unresolved identity. Any new proof/reproduction should answer a named gap;
   receipt alone does not require restarting every original calculation.
3. Use the campaign's methods through the existing confined research loop when
   a selected scientific question benefits. Add or repair a shared tool only
   for a demonstrated capability or correctness gap, with affected consumers;
   a new family does not by itself require a new framework owner.
4. Keep broader theorem formalization and novelty assessment as separate
   research, not automatic M3 gates. No unreceived category is forwarded as a
   verified downstream input. Full-chain receives a qualified complete result
   or an actual interface change, not this entire research programme.

The bounded intake is complete; full scientific/category receipt remains open.
The existing fourteen release duties, first-release scope and P1-A/P1-R
priorities are unchanged. There is no production-code, schema, verifier,
database or source-lifecycle-inventory change.

## Evidence and lifecycle

`WORK/theory-multiplicity-intake.PbaSXz3L` retains about **36 KiB**: the actual
receiving checker and log, its runner, and the two selected incoming checker/
output files. The incoming checker stayed byte-identical. Its source is also
recoverable from `9d88e5d8`; no checkout, environment or category database was
copied. The computation completed and its owned passive watcher was retired.
No other session's jobs or files were touched. No full gate, Lean build,
category-proof replay, independent consumer acceptance or publication is claimed.

Focused record checks pass: source lifecycle, scientific-reference structure,
privacy self-test (20 controls), changed-file privacy scan, task-ledger
validation and diff whitespace. These do not add mathematical assurance to the
arithmetic and hypothesis review described above.

## Material availability and framework follow-through — 2026-10-07

**Correction to the handoff wording.** Research material is available. The
unlocated part is the original run products for particular reported categories,
not the contribution as a whole. Remote tips were checked again, without
merging or creating another checkout:

| Delivery | Available material | Remaining receiving scope |
| --- | --- | --- |
| First search campaign, `537ee9198` | Committed programs/reports and the two supplied `tqft_search_20260918_*.zip` archives. Their entry lists were read without extraction. | Preserve its existing receiving scope; do not confuse its rank-22 results with the later multiplicity campaign. |
| Multiplicity Laws campaign, `9d88e5d8` | The committed reports, 201 campaign-record files including 99 Python programs, and the Lean package. | Selected reported complete categories still need their original category/proof and executed method products located and inspected. Research source availability does not imply those products were committed. |
| Wild-methods continuation, `bd79d08fa` | Descends from `9d88e5d8`; its entire added delta consists of four report/status/roadmap/ledger files. The earlier programs remain available unchanged. | Its later mathematical and category claims retain their reported scope; the added records do not supply new original run products. |

The multiplicity campaign records its runs outside the source checkout, under
`$AUTOTQFT_WORK/dsh-runs/tqft-mult-*`, and explicitly says outputs remain
machine-local. Neither a registered campaign worktree nor these original run
directories was found in the inspected local worktrees/shared data locations.
The two supplied archives contain the first campaign, not the later run roots.
This is a location result for the inspected sources, not evidence that the
originals never existed or were deleted. Git can recover committed research
source, but not uncommitted generated source or output from another host.

**Using what is already supplied.** All 99 committed Python programs parse;
two existing invalid-escape warnings are recorded, not suppressed. This is
syntax inventory only, not execution, dependency qualification or mathematical
acceptance. Direct inspection of `scratch/camod.py`, `scratch/ng_exact.py` and
`scratch/s33-34/exact_certificates_check.py` separates useful module/ring
calculations and exact conditional arithmetic from complete category proof.
In particular, ring/module calculations do not construct F/R, finite grids do
not prove a universal multiplicity budget, and certificate use still needs the
categorical hypotheses above. `camod.py` also uses fixed-width NumPy integer
arrays; a future shared exact tool would need a justified input range or an
exact representation, not wholesale promotion of this research script.

**Historical blocker versus current capability.** The continuation's session 91
reports a degree-80 coefficient blocked by the old degree-64 literal interface.
Current method research exposes launch-owned `max_literal_degree` and
`max_literal_bits`; direct exact verification has no such method-intake ceiling.
Five focused existing controls pass in **0.480 s**, covering enlarged bounds
across F/R and auxiliary source/field/basis inputs, actual large-rational method
execution and ordinary verification, malformed literals and reuse under a new
grant. These are intake/selected-loop controls, not verification of the missing
Z11+11 presentation or its degree-160 field. The default remains 64/256 unless
the launch explicitly grants more; inspect `describe` before a large run.
Session 104's expensive field construction and interrupted verification also
remain unresolved for that original input. Supported field-coordinate witnesses
provide a research route, not a demonstrated speedup or completed replay of it.
The focused log is retained with the existing pre-handoff evidence under
`WORK/theory-adversarial-handoff-20261007-nVGwrz/materials-literal-controls.log`.

**Decision.** Continue independent framework receiving and study of the available
programs without waiting for these particular run products. Keep only their
category/claim receiving pending. Locating originals comes before any decision
to reproduce a selected result; neither absence at the inspected paths nor a
research report authorizes rerunning the whole campaign, adopting its code into
the core, or promoting a category claim. This closes material-location and
caller reconciliation, not a full scientific review of all 109 sessions. No
production code, acceptance predicate, dependency, DB or release gate changes.

## Rank-21 existence and novelty follow-through — 2026-10-07

**Positive existence and a specific prior-family identification, not a
complete-data receipt or a confirmed new category.**
Sessions 103–105 of the wild-methods continuation report the near-group type
`(C2 x C10) + 20`. An independent reconstruction of its reported chart 4 now
supplies exact positive source witnesses. This establishes a C*-fusion category
of rank 21 and maximum fusion multiplicity 20 through the published
construction theorem. It does not verify the original campaign's 216,282 F
coordinates, prove that the reconstructed root is the one originally emitted,
produce an R structure, or establish literature novelty. The subsequent
comparison below locates this reconstructed class in a specific published
construction's Galois orbit, rather than stopping at matching fusion rules.

The reconstructed chart has `(u,v,w) = (0,1,1)`, zero refinement bits and
`c = exp(2*pi*i/3)`. Its noninvertible dimension is `10 + 2*sqrt(30)`, with
`rho*rho = sum(g in C2 x C10) + 20*rho`. Computation uses rational coordinates
over `Q(zeta_120)` and a real root of one quadratic, rather than independently
merging minimal polynomials for every F entry.

| Check | Actual result |
| --- | --- |
| Construct a positive source from the reported chart | Exact linear and polynomial reductions give `6 -> 3 -> 1` variables and a quadratic with positive discriminant; 28 Julia test assertions pass, 28.92 s wall, about 1.46 GiB maximum RSS. This is one chart, not the reported 30-chart census. |
| Replay without the proposer or framework | A separate Python checker reads only rational coordinates and recomputes the group, nondegenerate symmetric pairing, quadratic refinement, Gauss sum, conjugation and positive real embedding. All 461 source equations reduce to zero, with the norm identities checked separately; about 0.26 s. |
| Exactness and roots | Identities are checked in the polynomial quotient, not by floating-point tolerances. Certified ball enclosures establish positive discriminant and dimension. Both real roots work and are exactly interchanged by `(s,t) -> (s,-t)`, so they represent one equivalence class. All 24 group automorphisms were enumerated; two preserve the pairing and refinement. |
| Adverse controls | A wrong identity coefficient, a single sign change preserving its norm, and a wrong phase preserving its cube are all rejected. |

The mathematical bridge is Evans–Gannon, **Corollary 5, equations (3.2)–(3.4)
and its converse, followed by Proposition 1**. The pairing and phase conventions
were compared with the primary text. Proposition 1's sufficient construction
applies to the chosen abelian group; the `H^2(G,T)=1` assumption attached to
the reverse classification in Theorem 1 is not a prerequisite of this
sufficient construction. This is theorem-backed existence using checked source
data, not a new theorem, a formalized proof of that theorem, or a substitute
receipt for an uninspected serialized F table.
[Primary construction](https://arxiv.org/html/1208.1500v1).

The Python replay does not import the Julia proposer, repeat its elimination,
or trust its success flags. The programs use separate implementations, but
both depend on FLINT-based exact arithmetic; this is not independence from the
underlying arithmetic library. The runtime comparison above is **not** a
measured speedup of the complete F-verification pipeline: those are different
claims and workloads.

**Prior art changes the novelty question.** Radchenko–Wheeler's preprint,
submitted 2026-09-18 and revised 2026-09-29, constructs near-group fusion
categories for every `G = C_n x C_m`, including this group. Its construction
does not generally establish unitarity; section 6 discusses unitary Galois
conjugates and the remaining question. Consequently, existence of this fusion
type alone is not a new discovery. Whether our specific unitary realization,
its exact certificate, or its equivalence class adds a new result requires
comparison with that construction and any previously computed examples.
Neither matching fusion rules nor the absence of a search hit settles this.
[Primary prior art, introduction, section 5 and section 6](https://arxiv.org/html/2609.21892v2).

### Concrete prior-family comparison

The following is our reproducible calculation using the cited construction
theorems, not a claim that the paper contains this explicit comparison.

1. Select `gamma = [[1,2],[10,21]]` in the literature's construction. Its
   determinant is 1, trace is 22, and row lattice `Z^2 (gamma-I)` has quotient
   `C10 x C2`. The map from our coordinates is
   `(s,t) -> (5*s+t mod 10,s)`.
2. Apply `sigma(zeta_120) = zeta_120^11`. All 20 Gaussian values and all 400
   pairing entries match our chart; the paper's pairing is our `chi^-1`.
   Its eta multiplier is `zeta_3^-1`, sent to our `c = zeta_3`. The eta phase
   was computed with the rational Dedekind sum `s(21,10)=3/5`, accounting for
   the square-root convention in
   [DLMF 23.18.5–7](https://dlmf.nist.gov/23.18#E5).
   The paper's positive `E(0)=sqrt(6)+sqrt(5)` is sent to
   `sqrt(5)-sqrt(6)=-sqrt(20)/delta`; `sqrt(20)` is fixed.
3. Matching these parameters is not enough. A separate calculation starts
   with **20 complex unknowns**, with no reality or unitarity assumptions,
   and uses equation (32) plus the Fourier/reflection identities of Theorem
   5, with the fixed identity value. These give 440 rows. Exact affine
   elimination reduces `20 -> 6 -> 3 -> 1`, then the common univariate gcd
   is a square-free quadratic. Each polynomial row-space reduction checks
   containment and rank; no variable-dependent division or numerical root
   selection is used. Both solutions biject exactly with the independently
   verified positive source. The run passed 18 assertions in 63.71 s,
   with about 1.64 GiB maximum RSS.
4. A separate Python replay checks all 400 finite-quantum-dilogarithm
   equations, 20 Fourier and 19 reflection identities against the source,
   as well as the group map, Galois map, phase and dimension. It independently
   replays the quotient-coordinate bijection and checks the root-exchange
   automorphism using Evans–Gannon Corollary 5; it does not repeat the
   elimination that establishes chart exhaustiveness.

The conclusion is theorem-backed and chart-scoped: algebraicity lets the
specified Galois automorphism extend to the literature's source; it must be
one of the two classified solutions, and those solutions are equivalent.
Thus our unitary rank-21 source is in the Galois orbit of that particular
published construction. **Galois conjugacy is not ordinary tensor
equivalence to the original nonunitary category.** The computation does not
classify all pairings, refinements or categories of this fusion type.

This removes the justification for advertising this reconstruction as a
category outside the published construction and its Galois conjugates. An
explicit unitarity certificate or efficient source construction may still be
a useful research contribution; priority for that narrower result has not
been established. The positive source result remains valid, and this
identification does not verify or invalidate the original campaign's F table.

**Original products still needed.** The later run products have not been
located here, and the supplied archives cover the first campaign only. The
specific receiving request is:

- `tqft-mult-103`, `104`, `105`: exact source values and root choices, executed
  programs/helpers, original F tables and their verification outputs; the
  reported degree-64 invariant and gauge reduction if retained.
- `tqft-mult-77`, `81`, `85`, `95`: the rank-11 K construction's parent data,
  tube/condensation/splitting maps, executed source and original proof outputs.
  Its known modular-data match is not by itself a construction receipt or
  proof of categorical equivalence.

Selected exports with these mathematical dependencies suffice; duplicate
environments or whole checkouts are not required. The independently recovered
chart does not erase the campaign's research contribution or turn the missing
original data into negative evidence.

The request was posted to the
[wild-methods delivery commit](https://github.com/TanTsiChen/autoTQFT/commit/bd79d08fa64edf9168c10f144437f1978c6729f3#commitcomment-203914977).
Missing original files block original-product reception, not independent
mathematical work.

### Rank-11 K: a separate realization question

The cited classification explicitly leaves the `11^(48,634)_(3,1337)` orbit
without a definitive realization and outlines the cyclic near-group route.
Consequently, known modular data do **not** make a checked categorical
realization uninteresting or already established. The related Yu–Zhang
construction concerns rank 10 and the `C8+8` center, not a proof of this K
case. This targeted literature check is not an exhaustive priority search.
[Ng–Rowell–Wen v2, section VIII A item 6 and Table VIII](https://arxiv.org/pdf/2308.09670v2);
[Yu–Zhang](https://arxiv.org/html/2412.20763v2).

Without the missing run, `check_k_visible.py` reconstructs only what the
written report actually supplies, using exact cyclotomic arithmetic:

- The reported `C12+12` pairing/refinement/phase satisfy their Gauss-sum
  premises. That visible-data check did not recover `b`; the separate exact
  source reconstruction below now supplies it. The original parent F table
  has not been received.
- The reported pointed-center metric has radical and bosons `{0,6}`. Its
  `C3` factor has pointed centralizer `{0,3,6,9}`; the quotient by `{0,6}`
  has semion twist `i`. This checks the visible metric, not the missing
  central embeddings or multiplication maps.
- Dimension bookkeeping gives `672 + 384*sqrt(3)` for the remaining factor.
  The reported eleven dimensions and twists have that total squared
  dimension, twist order 48 and Gauss sum
  `-(12 + 8*sqrt(3))*(1+i)`, giving central charge 5 modulo 8.
  Their dimension/twist multiset matches the published candidate under
  `zeta_48 -> zeta_48^11`. The report's original matrix ordering and all
  121 S entries cannot be replayed from that summary alone.

The independent follow-through below now establishes **rank 11 and the full
modular-data match**, including fixed-point S entries and all fusion coefficients,
to the published candidate orbit. It does not receive the missing campaign run.
Reuse published center and local-module theorems where their hypotheses are
met; printing every K F/R entry is not a prerequisite for a theorem-backed
realization proof. Publishing K as a complete-category DB product would
separately require complete N/F/R. The proposed algebra
`1 + (7 + 4*sqrt(3))` *inside K* is subsequent research, not a necessary
premise of constructing K by the earlier condensation.

#### Independent C12 parent source — 2026-10-07

Starting only from the campaign's explicit parameters, not its missing F
table or a literature phase seed, the isolated proposer reconstructs
`chi(g,h)=zeta_12^(7*g*h)`, `a(g)=(-1)^g*zeta_24^(-7*g^2)`,
`c=zeta_24^7`, and `delta=6+4*sqrt(3)` on `C12`.

Linear Fourier/conjugation constraints reduce twelve complex coordinates
to four real variables. Exact source/norm consequences leave three
variables and six quadratic relations. The existing standalone polynomial
replayer verifies the Groebner criterion and the four-dimensional quotient;
a reversible cyclic coordinate gives a square-free quartic. Four disjoint
real isolating intervals certify four real source witnesses. Every one of
the **181 original source equations and 12 norm equations** vanishes in
that quotient. This count is not the campaign's different 577-relation
Cuntz denominator or its millions of explicit pentagon entries.

The independent Python checker imports neither proposer reductions nor
Julia/framework code. Rational cyclotomic/quotient arithmetic replays all
source premises and equations; interval arithmetic independently certifies
the real roots. Three adverse controls fail as required: changed identity
coordinate, a single sign change preserving norms, and a wrong phase
preserving the Gauss sum. Exact substitutions plus disjoint root images
show that multiplication by `1,5,7,11` in `Aut(C12)` acts transitively on
the four witnesses. Thus these witnesses give **one unitary fusion-category
class**, of rank 13 and multiplicity 12, by the source construction and
equivalence theorem—not four new categories or a complete C12 census.
[Evans–Gannon, Corollary 5](https://arxiv.org/html/1208.1500v1#S3.SS5).

The successful reduction and quotient stages took 9.24 s and 6.14 s wall,
with maximum RSS 1,078,345,728 and 663,257,088 bytes. The independent source
replay took about 0.24 s. These are reconstruction costs, not a comparison
with the original complete-F verification. Two preliminary decoder API
errors were corrected before mathematical replay; they were operational
failures, not negative source results.

**Literature-coordinate caution.** The first C12 row in both the arXiv and
accepted-author Table 2 prints `(c,m,sign)=(zeta_24^7,1,+1)`. With the stated
conventions, exact evaluation gives `c^3*sum(a)/sqrt(12)=-i`, not 1.
The reconstructed `(zeta_24^7,7,-1)` gives 1; one root agrees with all six
printed phase values to their displayed precision (maximum complex phase
distance about `3.27e-7`). This identifies a concrete metadata/correspondence
discrepancy to reconcile, not evidence for a new parent or a refutation of
the classification. The floating phase match is not promoted to exact
published-source equivalence; no formal external-error admission is made.
[Accepted author version, Table 2 and its conventions](https://orca.cardiff.ac.uk/35904/1/Evans%20-%20Near-group%20fusion%20categories%20and%20their%20doubles.pdf).

**What this establishes for K.** The checked source now anchors the
pointed-center calculation instead of leaving it attached only to the
campaign's report. Exact checks give a nondegenerate `C3` factor,
the bosonic `C2={0,6}` in its centralizer, and a surviving semion generated
by the class of `3`. Applying the published center, Tannakian condensation
and nondegenerate-factorization theorems gives a modular remainder of
dimension `672+384*sqrt(3)` and central charge 5 modulo 8. This is a
theorem-backed consequence of checked premises, not a machine-generated
full remainder F/R table. At this parent-source checkpoint its rank and
identification were still open; the center and fixed-point follow-through below
subsequently establishes rank 11 and the full S/N/T identification.
[Yu–Zhang, sections 2.2–2.3 and the factorization in section 3.3](https://arxiv.org/html/2412.20763v2).

The initially planned next chain was all 90 residual center triples, the C2
action/fixed points, and the complete 121-entry S comparison. The follow-through
below narrows the necessary calculation using S-row orthogonality and a fusion
trace. Recovering every odd-sector coordinate is no longer a prerequisite for
the rank and dimension/twist statements. The complete S comparison, original
product reception, categorical identity, first-realization priority and complete
K N/F/R publication remain separate conclusions.

A small next calculation can work directly from this source. For fixed
`tau,omega`, substituting (6) in (5) gives the affine linear equations
`sum_k b(g+k)*xi(k) = omega*chi(g,tau)/a(g)^2*xi(-g)-c*sqrt(12)/delta`.
The coefficient identity is checked at all 144 `(g,tau)` pairs; equation
(7) and unit norms still require verification. This is a candidate
cost reduction, not a solved center, production tool or permission to run
an entire new campaign. No center/F-table computation was launched at that
parent-source checkpoint; the later bounded center study is recorded below.

**Retention and scope.** `WORK/theory-novelty-20261007-AoX18rci` retains about
2 MiB: both source witnesses, the source proposer/replay, `fqd_chart.jl`
and its quotient output, the C12 intermediate reduction and
`c12_quotient.jl`, both comparison scripts, `check_k_visible.py`, runners
and logs. Run the Python checks with SymPy and python-flint:
`python check_source.py source-witness.json`,
`python compare_source.py source-witness.json`, and
`python compare_c12.py c12-source.json`; `python check_k_visible.py`
retains its narrower report-only scope. The updated shared checker also
passes the earlier G20 comparison. Julia reused the qualified environment/source
at `f741ec12`; no checkout or database was copied. Both computations
for C12 finished and their passive watcher was retired; earlier G20 jobs
were already complete. No production owner,
schema, DB, verification predicate, release gate or Git history changed.
The only remote write was the requested material-request comment.

#### Exact center sectors and rank-11 factor — 2026-10-07

This finite research unit follows the architecture assessment. It studies the
campaign's C12 realization lead with isolated programs and existing exact
arithmetic; it adds no production tool, controller or release requirement.
The actual source is the independently reconstructed parent above, not an
unreceived original campaign run or F table.

**Exact sector witnesses.** A numerical affine pilot selected 66 systems on
a 48th-root twist grid. Exact reduction leaves at most two real parameters;
small quadratic extensions are retained where necessary. The native run
completed all selected systems and produced 42 triples: seven for each even
`tau`. A separate rational-coordinate Python program checks every original
center equation, all norms, positive real quadratic extensions over the first
isolated real source root, and distinctness
by disjoint interval enclosures. All **7,602 residuals** vanish: 42 sum,
504 Fourier, 504 conjugation, 6,048 quadratic and 504 norm checks.
A single sign change preserving norms and a wrong unit-modulus twist both fail.
The checker imports neither the solver's reductions nor Julia/framework code.
[Center equations and simple-object families, Evans–Gannon section 4.3](https://arxiv.org/html/1208.1500v1#S4.SS3).

The successful native run took 454.38 s, maximum RSS 3,485,368,320 bytes,
zero swaps; independent replay took 29.74 s. Earlier five-triple pilot results
are overlapping evidence, not five additional sectors. An enlarged numerical
pencil suggested 48 odd-sector twists of order dividing 192. These are only
proposals: a subsequent exact seed solve was stopped after 525.45 s without a
witness, once the theorem reduction below made it unnecessary for this claim.
Sampling located the cost in exact number-field inversion, not an interface
failure or evidence of nonexistence. Its failure/stop logs remain available.

**Completeness of the needed sectors without solving all 90.** Let `m_tau`
count residual simples with the indicated character. In the unitary center,
orthogonality of the known invertible S rows against the unit row fixes their
Fourier sums. Subtracting the three explicit families and dividing by
`delta^2` gives `90` at character 0, `-6` at character 6 and zero otherwise.
Exact inverse Fourier transformation therefore gives
`m_tau = 7` for even `tau`, `8` for odd `tau`. The program checks all twelve
equations and rejects a changed distribution with the same total 90.
Thus the 42 checked even witnesses exhaust those sectors; no twist grid is
used as a completeness bound. Odd-sector existence/counts here follow from
the parent-center theorem and orthogonality, not explicit recovered coordinates.

**Rank and branching.** The checked pointed `C3=<a_4>` is nondegenerate.
Its centralizer `D` is modular. Known invertible-row characters select:

| Center family | In D | Also local to boson a_6 | Also centralizing a_3 |
| --- | ---: | ---: | ---: |
| a | 4 | 4 | 2 |
| b | 4 | 4 | 2 |
| c | 22 | 10 | 5 |
| d | 30 | 14 | 7 |
| Total | 60 | 32 | 16 |

In `D`, tensoring by `a_6` is a permutation of simples. Verlinde diagonalizes
this permutation with 32 eigenvalues +1 and 28 eigenvalues -1, so it has
**four fixed simples**. A boson-fixed simple is local by balancing. Condensing
`1+a_6` gives one simple per free local orbit and two per fixed point, hence
`(32-4)/2 + 2*4 = 22`. The surviving image of `a_3` is an order-two semion,
so nondegenerate factorization gives **rank 11**, not a rank inferred from
global dimension. These are categorical theorem applications to exact checked
premises, not a claim that the program proves the theorems themselves.
[Verlinde, condensation and factorization conventions, Yu–Zhang sections 2.1–2.3 and 3.3](https://arxiv.org/html/2412.20763v2).

For the last column, `a_3` pairs the four boson-fixed objects with opposite
`a_3` characters, leaving two fixed objects on the selected side. The unique
underlying objects of the `a,b,c` families determine the boson action by
adding 6 to their labels. Exactly one of the five selected `c` objects is
fixed, namely `{3,9}`; therefore exactly one of the seven selected `d` objects
is fixed. Their verified twists have multiplicities
`0:1, 1/16:2, 1/4:2, 9/16:2`. Twist preservation identifies the unique fixed
`d` object with twist 1. This determines the dimension/twist multiset:

| Dimension, with delta = 6+4*sqrt(3) | Spins, one entry per simple |
| --- | --- |
| 1 | 0 |
| delta+1 | 0 |
| delta+2 | 5/12, 2/3 |
| (delta+2)/2 | 3/4, 3/4 |
| delta/2 | 0, 0 |
| delta | 1/16, 1/4, 9/16 |

Exact arithmetic confirms squared dimension `672+384*sqrt(3)` and agreement
with the campaign's visible multiset, already matched to the published
candidate by the earlier `sigma_11` check. The finite rank/dimension/twist
check, including another source replay, takes about 0.40 s. This improves
the **realization evidence**; equality of these invariants still does not
prove equality of all S entries or categorical equivalence.

**Replay and retention.** `WORK/theory-c12-center-20261007-dBomQgx1` retains
about 7.5 MiB of source, selected witnesses, pilot outputs and logs, with no
checkout, environment or DB copy. `exact_center.jl` and `run_exact_pilot.sh` record
the native calculation; `probe_center.py` is proposal-only. With the prior
`c12-source.json` and the existing SymPy/python-flint environment, run:

```sh
python combine_center.py center-witnesses.json none even192.json
python check_center.py ../theory-novelty-20261007-AoX18rci/c12-source.json even192.json
python check_rank.py ../theory-novelty-20261007-AoX18rci/c12-source.json even192.json
```

The first command is a one-off exact coefficient embedding, not a new data
contract. `independent-even.log` and `rank-dimension-twists.log` record the
successful scopes. The rank calculation consumes the already checked witnesses;
its counts do not replace their equation/distinctness checks. Native polynomial
replay reused the qualified source snapshot over `f741ec12c`, including its
recorded reconstruction changes, not clean-commit bytes alone. All owned
computations and passive watchers have ended. No production code, original
proof/DB, other-session work, Git history or remote state changed in this unit.

**At this rank checkpoint:** the rank-21 source is located in a published Galois
family. The C12 construction now supports a theorem-backed **unitary modular
rank-11 factor with the reported dimensions and twists**, beyond a merely
consistent proposed spectrum. The full S/fixed-point comparison was the next
finite question, answered below without all odd center coordinates or a larger
parent census. This independent research result does not receive the missing
original campaign products or close P1-A/P1-R.

#### Full K modular-data identification — 2026-10-07

**Result.** The constructed unitary rank-11 factor has exactly the modular
data `NsdGOL[12][3]` in the original
[Ng–Rowell–Wen v2 ancillary file](https://arxiv.org/src/2308.09670v2/anc/NsdGOL11.g):
all **121 S entries, 1,331 fusion coefficients, 11 dimensions and 11 twists**
match under one explicit object permutation. Maximum fusion multiplicity is
**3**. The same data match the `sigma_11` image of entry `(12,1)`, with
`sigma_11(zeta_48)=zeta_48^11`. This is a full modular-data identification,
not a claim that Galois conjugation is braided categorical equivalence.

**Source-to-S calculation.** Seven previously checked `tau=0` witnesses suffice.
The three two-element boson orbits have twists `1/16,1/4,9/16`; the twist-zero
object is fixed. For a boson-local object Y, the center S value is unchanged
when its other argument is tensored by the boson. The residual center formula
is bilinear in the conjugated half-braiding coordinates. Thus it may be
evaluated on each orbit average. Exact arithmetic checks cancellation of the
extra quadratic generators; the final entries also lose their source-quartic
dependence and descend to `Q(zeta_48)`. These averages are computational
substitutions, **not new half-braiding witnesses**.
[Center S formulas, Yu–Zhang equations (9)–(11)](https://arxiv.org/html/2412.20763v2#S2.SS2).

Induction to local modules preserves the S value of the induced objects.
There are seven free orbits and two fixed parents, `c_{3,9}` and `d_0`.
Each fixed parent induces the sum of its two simple summands. This fixes
free/free entries, fixes free/split entries to half the parent value, and
fixes the sums of the fixed/fixed blocks. The deck `C2` action interchanges
the two summands of each fixed parent and fixes free-orbit objects. It fixes
the induced semion, so it preserves its centralizer K. Consequently, the
only undetermined part of normalized S is its symmetric two-dimensional
block Q on the two split-pair differences. This uses de-equivariantization
and its braided action, not a presumed target S matrix.
[Condensation and local-module setting, Yu–Zhang section 2.3](https://arxiv.org/html/2412.20763v2#S2.SS3).

**Fixed-point determination.** On those differences,
`T = diag(-i,1)` and the independently computed anomaly is
`kappa = exp(5*pi*i/4)`. The two pairs have different dimensions, so duality
cannot exchange the pairs; it acts by a sign on each difference. Write
`Q = [[a,b],[b,c]]`. Then

```text
Q^2 = diag(epsilon_1, epsilon_2),  epsilon_j in {+1,-1}
Q T Q = kappa T^(-1) Q T^(-1).
```

If `b=0`, each diagonal entry must be `kappa/theta^3`; its square is `+i`
or `-i`, contradicting the duality signs. If `b!=0`, the off-diagonal square
equation gives `c=-a`; the off-diagonal modular equation gives
`a=i/sqrt(2)`. A diagonal modular equation then gives `b^2=-1/2`, hence
both duality signs are `-1`. Thus

```text
Q = i/sqrt(2) * [[1, +/-1], [+/-1, -1]].
```

The two choices exchange one split pair and give the same modular data up to
labels. Both are unitary. A separate SymPy calculation over `Q(i,sqrt(2))`
checks all four duality-sign assignments and both `b=0`/`b!=0` branches by
exact polynomial-ideal equality. Only these two solutions survive. This
independent symbolic check took 0.43 s; it does not import the S proposer or
external candidate. Its initial invocation failed on a SymPy integer API
call before a result; correcting that driver did not change the proposition.
The categorical premises above remain theorem applications, not claims of
proof-assistant formalization.

**Complete checks and external comparison.** The source-bound calculation
imports no target S entries. It replays all 42 center witnesses, constructs
the S matrix, then checks symmetry, unitarity, charge conjugation and the
modular relation exactly. All 1,331 Verlinde coefficients are nonnegative
integers; complete unit, duality, dimension, balancing and associativity
checks pass. The full command took **29.15 s**, maximum RSS **91,684,864 B**,
zero swaps, including the approximately 28 s center-witness replay. This is
not a benchmark against full F/R verification.

The separate comparison reads only the two selected literal records from
the official GAP file; it does not execute downloaded GAP source. It recovers
their S from N/d/T by balancing and compares every entry, in exact cyclotomic
arithmetic. For `(12,3)`, one zero-based target-to-derived permutation is
`[0,10,9,7,8,5,4,6,1,3,2]`, where the derived order is
`[1,b0,c1_11,c2_10,d_1_16,d_1_4,d_9_16,c3_9+,c3_9-,d0+,d0-]`.
Both label choices are retained. All 81 induction-sum entries and 121 deck
symmetries also pass. Changing one fixed-point S entry or one twist with
unchanged dimensions fails comparison. The final comparison takes about
0.01 s; a fresh source/rank-premise replay also passes in about 0.36 s.

**Literature and claim boundary.** The v2 reference is section **VIII A**
item 6, section **VIII D / Table VIII**, and **Appendix G10**, not the earlier
section/appendix numbering. That version describes the cyclic source route
as a potential realization still requiring analysis. The present derivation
supplies a source-bound rank and S identification for this factor; it is not
merely a matrix satisfying necessary modular identities. A targeted search
for the rank-11/C12 realization found that classification and the related
Yu–Zhang construction, but did not establish publication priority. Therefore
**no confirmed novel category or first-realization claim is made**. The known
modular data are not new; the significance and priority of this checked
realization need independent mathematical/literature review.

**Replay and closeout.** `WORK/theory-k-s-matrix-20261007-5r0moS6K` retains the
small research scripts, `k-modular.json`, `fixed-block-check.json`,
`nrw-match.json`, calculation log and original public reference data. With
the same existing SymPy/python-flint environment:

```sh
python derive_k.py ../theory-novelty-20261007-AoX18rci/c12-source.json ../theory-c12-center-20261007-dBomQgx1/even192.json k-modular.json
python ../theory-c12-center-20261007-dBomQgx1/check_rank.py ../theory-novelty-20261007-AoX18rci/c12-source.json ../theory-c12-center-20261007-dBomQgx1/even192.json
python check_fixed_block.py fixed-block-check.json
python compare_nrw.py NsdGOL11.g k-modular.json nrw-match.json
```

The rank command also replays source existence. The S command replays center
witnesses but does not replace that source/rank-premise check; all are needed
for the realization argument, rather than only the modular-data comparison.

No complete K F/R coordinates, explicit split intertwiners or original
campaign products are supplied by this result; **it is not a new complete
category DB record**. Original campaign attribution and the missing-product
request remain intact. No production tool, verifier, framework, release
requirement, other session or remote state changes. Conclude this finite
realization unit before selecting further research or receiving work; full
K F/R generation and further condensation are not automatic next release tasks.

#### Source-to-realization audit — 2026-10-07

**Disposition.** No mathematical contradiction or missing categorical premise
was identified in this bounded audit. The result remains an exact realization
argument for the already catalogued modular data, not just necessary-identity
checks. This is an author-side review with independent arithmetic formulations,
not third-party review or proof-assistant formalization. It does not establish
publication priority, a new braided-equivalence class or a complete F/R product.

**Premises rechecked against primary sources.**

- The source is in the `n'=|G|=12` case. Evans–Gannon Corollary 5 supplies the
  converse needed for existence, not merely necessary equations. Section 4.3
  supplies the complete four center families and 90 residual triples in this
  case. Its earlier uncertainty about `n'>|G|` is not being used as a theorem.
  The retained source and center checks discharge these finite premises.
  [Corollary 5 and section 4.3](https://arxiv.org/html/1208.1500v1).
- DGNO Proposition 4.22 and section 4.2.6 give the braided group action and free
  module functor. Section 6.3 supplies the compatible spherical structure,
  inherited twists and dimension normalization; Proposition 4.56 gives
  nondegeneracy of the local component. In particular, for local X,Y,
  `S_unnormalized(F(X),F(Y)) = S_unnormalized(X,Y)`: the braided spherical
  functor preserves the trace. The dimension division by `dim(A)=2` applies
  to a module's underlying object, not an extra factor in this trace equation.
  [DGNO, sections 4.2, 4.4 and 6.3](https://arxiv.org/html/0906.0620v2).

For the selected `A=1+a_6`, the nonidentity deck element acts by a minus sign
on the `a_6` summand. A free induced simple is fixed up to isomorphism. For a
fixed parent, its two-dimensional module endomorphism algebra splits into two
idempotents, exchanged by that sign. Thus the action swaps both split pairs;
this is not an assumed symmetry of the target matrix. The induced semion is
a free simple, so the braided action preserves its centralizer K. These
case-specific observations justify the two-dimensional difference block used
above. The two different split dimensions prevent duality from exchanging
the pairs. No target S entry is required in that argument.

**Independent executable check.** `audit_modular.py` uses only Python's standard
library: rational coefficient tuples and direct reduction by
`Phi_48(X)=X^16-X^8+1`. It imports no project code, proposer, FLINT, SymPy or
external catalogue. All 121 S entries satisfy symmetry, unitarity, charge
conjugation and the modular relation. All 1,331 fusion-character equations
`S_ik S_jk = d_k sum_l N_ij^l S_lk` pass, independently of the proposer's
Verlinde-division implementation; all 14,641 associativity entries, unit,
duality, dimensions and balancing pass. Positive dimensions, global dimension
and the Gauss sum are bound to explicit cyclotomic expressions. One altered
fixed-point S entry, fusion coefficient or twist is rejected.

The check took **0.46 s wall**, maximum RSS **20,905,984 B**, zero swaps,
exit 0. It does not independently reconstruct center coordinates or prove
categorical realization from modular identities alone. The new script,
`independent-modular-audit.json` and `audit-modular.log` are retained in the
existing K study root. Replay with ordinary Python, after the preceding
source/center/rank and fixed-point checks:

```sh
python -B audit_modular.py k-modular.json independent-modular-audit.json
```

**Bounded priority review.** The current arXiv records list NRW v2 (3 July 2025)
and Yu–Zhang v2 (27 March 2025). NRW still describes this C12 route as needing
further analysis; the cited Yu–Zhang realizations concern the `C4 x C4` and
`C8` parents, not this C12 factor. Targeted searches using rank 11, C12/Z12,
the exact dimension and near-group realization did not identify a later
completed C12 identification. That is not an exhaustive absence or priority
proof. An [April 2025 seminar-slide lead](https://bimsa.net/doc/notes/43775.pdf)
was only partially retrieved and is not counted as an exclusion.
The known N/S/T data are not new; the possible
contribution is the checked realization and its reduced calculation.
[NRW version record](https://arxiv.org/abs/2308.09670),
[Yu–Zhang version and scope](https://arxiv.org/abs/2412.20763).

**Work-unit boundary.** Close this audit with its explicit replay dependency
and evidence. An independent mathematical/priority review can use this report
and the retained programs; none is claimed to have occurred. Further K F/R,
other condensations and a new census are not started. This research neither
receives the missing original campaign products nor changes production code,
DBs, framework contracts, release duties or another session. The short audit
computation and its passive watcher have ended; no checkout or environment
copy was created. Existing receiving and P1-A/P1-R obligations remain separate.

## Multiplicity-budget proof and prior-art audit — 2026-10-08

**Selected question.** Assess the campaign's multiplicity-budget conjecture,
its prior art and the credibility of the proof used in the revised manuscript.
This is a separately selected scientific review, not a new framework feature
or release obligation. The original campaign retains attribution for its
conjecture, proofs and programs; the checks below are receiving work.

The proof source is `9d88e5d8`. Its 27 Lean modules and mathematical report are
unchanged at the wild-methods continuation `bd79d08fa`. Only this package,
the delivered axiom-audit programs and the mathematical report were extracted;
no complete repository checkout or category DB was copied. The manuscript
reviewed is `nature-draft/main.tex` and `nature-draft/supplement.tex` in the
user-supplied local draft, not the preserved earlier manuscript beside it.
The manuscript was read, not edited or published.

### Result and exact claim

The conjecture is

```text
M² + M <= G - r + 2,
G = FPdim(C) = sum_a FPdim(a)²,  M = max N_ab^c,  r = rank(C),
C a fusion category over the complex numbers.
```

`G` is neither its square root nor an arbitrary spherical global dimension.
This distinction matters for nonunitary Galois conjugates. The conjecture is
false for arbitrary fusion rings, as the delivery's `X² = 1 + 3X` control shows.

| Statement | Current receiving judgment |
| --- | --- |
| Every violating fusion ring is an integral fusion subring plus one absorbing self-dual object, with the exact reported threshold | The original Lean proof rebuilds. Its definitions, exposed conclusion and the written structural argument were checked. This is not a classification of all categorifications. |
| The budget holds for every complex fusion category with odd **maximum multiplicity** | The written reduction is supported by the cited primary theorems and the checked indicator argument. An additional receiving-only Lean deduction checks the final implication with the external categorical premises explicit. |
| The budget holds for every braided fusion category, hence every UMTC | Supported by the structural reduction and the existing braided near-integral classification. This consequence does not rely on solving the general even case. |
| The budget holds for arbitrary complex fusion categories | Still open in the general even-maximum, nonbraided case. Finite searches and selected nonexistence certificates do not settle it. |
| These statements are first in the literature | Not established. The checked sources contain close predecessors; the particular strengthened bound and structural reduction remain candidate contributions, not certified priority claims. |

The draft's abstract and Supplement S4 say **odd maximum multiplicity**, not
odd group order. This is the appropriate stronger corollary: a hypothetical
violator has `M = κ`, and divisibility `N | κ` forces `N` odd when `M` is odd.
An odd-order near-group with even `κ/N` is not covered by the odd-parameter
argument. Describing the result merely as “odd order” would be ambiguous;
describing the general conjecture as almost proved would have no justified
coverage denominator.

### Prior art and the possible contribution

The comparison below uses primary texts, not just search snippets or the
campaign's own literature summary.

| Primary source | Existing result and distinction from this campaign |
| --- | --- |
| [Etingof–Nikshych–Ostrik, Proposition 2.1(iii)](https://arxiv.org/pdf/2102.13239), crediting Liu–Palcoux–Wu Proposition 8.1 | `N_ab^c <= min(d_a,d_b,d_c)` is already a ring-level bound. Since every dimension is at least one, it implies `G-r >= M²-1`. Thus quadratic growth alone is not the new content; MB strengthens the bound by `M-1`, and its proposed categorical restriction is essential. |
| [Schopieray, 2023, Proposition 4.4](https://londmathsoc.onlinelibrary.wiley.com/doi/10.1112/jlms.12789) | For prime `p = 3 mod 4`, categorifiability of `R(C_p,kp)` with odd `k` forces `k=1`. Its proof already uses the Cauchy/indicator/Galois-squaring mechanism. The campaign's odd `N,κ` near-integral statement removes those prime/cyclic restrictions, rather than introducing that mechanism from nothing. |
| [Same paper, Conjecture 4.7](https://londmathsoc.onlinelibrary.wiley.com/doi/10.1112/jlms.12789) | It proposes `ell < p²` for categorifiable `R(C_p,ell)`. MB specializes to `ell <= 2p`, a stronger bound for `p >= 5`, not the same conjecture with a new name. |
| [Dong–Schopieray, Sections 3–4](https://arxiv.org/html/2407.15955v1) | Near-integral categories and their structure are existing mathematics. Lemma 4.3 supplies divisibility in the irrational case; Lemma 4.1 and Proposition 4.10 supply relevant spherical/Galois and braided facts. The candidate new structural step is that **every MB violator must lie in this class**, not discovery of the class itself. |
| [Izumi, Theorem 1.1 and Sections 7–8](https://arxiv.org/pdf/1512.04288), [Tucker, Section 4](https://arxiv.org/pdf/1510.05696) | These give substantial near-group structure, reconstruction equations and indicator results. The inspected results do not supply the general MB bound. Tucker's relevant odd-order indicator result already assumes the `m=|G|` near-group case; it does not exclude all other odd levels. |
| [Budinski, 2021 master's thesis, Chapter 3](https://ualberta.scholaris.ca/handle/123456789/59507) | The chapter studies `G+n` with `n=|G|`, including Cuntz-source construction, Galois comparison and finite computational completeness. Conjectures 3.3.1 and 3.3.4 concern modular data of centers in the odd/even group-order cases, not a universal maximum-multiplicity budget or the odd-maximum theorem. These are important construction/novelty predecessors, not the same conjecture. |

The searches included the proposed inequality/name, maximum fusion
multiplicity versus FP dimension, near-integral bounds and odd near-group
levels. The inspected papers did not contain the same general MB statement or
its reported classification of all violating rings. This is a bounded literature
finding, not proof that no equivalent theorem exists. A followup obtained the
81-page Budinski thesis through the university repository's original PDF after
the first page-access attempt failed. Its Chapter 3 scope, construction/Galois
discussion, related conjectures and future-work statement were checked; no
equivalent MB claim was identified there. The title page confirms a master's,
not doctoral, thesis. The original PDF and page-marked text extraction are
retained under this audit's `literature/` directory; no project environment was
changed. This closes the previously recorded access gap, not the question of
priority. Unindexed work and specialist knowledge remain outside this review.

The current manuscript text already credits the elementary multiplicity bound
and Schopieray's odd-level predecessor: Supplement S1 names Liu–Palcoux–Wu and
Etingof–Nikshych–Ostrik; S4 names Proposition 4.4 and distinguishes its scope.
The main text and supplement explain the additional `M-1` improvement. Do not
carry forward a receiving claim that these predecessors are absent from the
text. The remaining attribution issue is narrower: `references.bib` still
lacks the corresponding entries and these passages have no explicit citation
keys. The author-side bibliography should include
[Liu–Palcoux–Wu](https://arxiv.org/abs/1910.12059),
[Etingof–Nikshych–Ostrik](https://arxiv.org/abs/2102.13239) and
[Schopieray](https://doi.org/10.1112/jlms.12789).

The proposed advance remains the **strengthened bound, universal violator
reduction and enlarged odd-parameter scope**, not merely quadratic growth or
the pre-existing indicator/Galois mechanism. The universal conjecture's truth,
a scoped theorem's correctness, and publication priority are separate
questions. This reread found the abstract, main statement and Methods
consistent on odd maximum multiplicity, the braided consequence and the
unformalized categorical inputs; no manuscript change was made by this audit.

### Independent executable proof checks

The original package was rebuilt using its declared Lean `4.35.0-rc3`,
Mathlib `c55e6e786f49471c72fbddbec5415808896aec1e` and QICLean
`af43b1c6f147a4a717583c9e6f4049a1306ea34e`. The isolated toolchain is not a
project dependency. All **27 original roots** build successfully; Lake reports
8,995 jobs including dependencies. The package-build stage took **83.59 s**.

The delivered `AxiomsAll16.lean` was independently executed in **5.99 s**.
All **305 audited declarations** report only standard Lean logical axioms:
302 use `propext`, `Classical.choice`, `Quot.sound`; two use `propext`; one
uses `propext` and `Quot.sound`. No audited declaration depends on `sorryAx`
or a project-added axiom. Source inspection found no active admitted/opaque
proof substitute in the original modules; matches for those words were
explanatory comments. Build success is kernel checking of the delivered
statements, not a second independent mathematical proof.

The hypothesis audit matters as much as those counts:

- `FPDim.violation_structure` is a genuine ring-level theorem, not an
  assumption that the desired inequality already holds.
- `Categorifiable` is the existence of a `FusionRealization` on categorical
  definitions; it is not the earlier historical opaque placeholder. The
  delivered trivial-category realization checks nonvacuity. FP-dimension
  existence is also proved, using the declared Perron–Frobenius development.
- `CentreData.kappa_eq_N` takes a **supplied** `CentreData E X` and odd `N,κ`.
  That interface includes centre labels/twists, forgetful multiplicities,
  indicator identities, the Cauchy consequence and cyclotomic facts. It does
  not contain the target equality `κ=N`, but its existence from every relevant
  category is not constructed in this Lean package.
- `conjecture_iff_sharp` has an explicit `hDS` divisibility hypothesis. An
  equivalence with another open bound is not a proof of either bound.
- The explicit Fibonacci indicator example shows that the abstract indicator
  assumptions have a nontrivial model; it is not a formal construction of
  every category's centre, or of a complete Fibonacci category presentation.

An additional **receiving-only** `ReceivingScopeAudit.lean` mechanically checks
the manuscript's final odd-maximum deduction. Its three external premises are
explicitly named: near-integral divisibility, spherical realization, and centre
data. With these, it derives odd `N` from odd `M`, invokes the delivered
`κ=N` theorem and contradicts the violating threshold. The final run passes in
**6.36 s** and depends only on the same three standard logical axioms. The
first diagnostic run lacked an import for a separate `#check` of the trivial
realization; adding that import fixes the receiving script without changing
any original proof. Both logs are retained. The additional deduction does not
close or conceal the unformalized premises.

The draft's original `analysis/check_moment_certificates.py` was also run from
an isolated copy, leaving manuscript source and generated data untouched.
All **seven** rational certificates and their derived cutoffs pass in
**0.46 s**, including the wrong-functional and order-five sign controls.
Both generated result files agree byte-for-byte with the draft's existing
files. This confirms the manuscript's arithmetic reproducibility; it is not
independent proof of its categorical moment formula or universal budget.

### Written categorical bridge

The missing Lean construction is not automatically a gap in the ordinary
written proof. The required literature inputs were checked at their stated
hypotheses:

1. A violator is `R(K,κ)` with irrational FP dimension and
   `κ >= 3N-rank(K)+1 >= 2N+1`. Dong–Schopieray Lemma 4.3 applies and gives
   `N | κ`. For odd `M=κ`, both `N` and `κ` are odd.
2. [Dong–Chen–Wang, Theorem 4.5](https://arxiv.org/pdf/2109.08787) gives a
   spherical structure for a category with this rank-one-complement fusion
   subcategory. No conjecture that *all* fusion categories are spherical is
   needed.
3. Absorption fixes dimensions on `K` to their positive integral values.
   [Ng–Schauenburg, Theorem 4.1 and Corollary 8.2(ii)](https://arxiv.org/pdf/math/0601012)
   give the centre indicator formula and exclude nonunit self-dual simples
   in this odd-dimensional integral subcategory.
4. [Bruillard–Ng–Rowell–Wang, Theorem 3.9](https://arxiv.org/pdf/1310.7050)
   applies to the spherical category. The odd norm
   `N(κ²+4N)` makes its twist exponent odd. Since the squarefree part of
   `κ²+4N` is `5 mod 8`, cyclotomic squaring exchanges the two quadratic
   dimension roots. The first/second indicator equations then give
   `ν₂(X)=κ/N`; self-duality and positivity of the ratio force `κ=N`.
5. This contradicts step 1. The argument accommodates either spherical
   root; it does not silently identify the smaller root with FP dimension.

For the braided consequence, a hypothetical violator is again near-integral
and irrational. Dong–Schopieray Lemma 4.1 justifies the dimension/Galois
convention before applying Proposition 4.10. Its Fibonacci/Yang–Lee fusion
type has maximum multiplicity one and cannot be a violator. Braidedness is
essential to this application; it is not a proof for every unitary fusion
category without braiding.

No actionable mathematical failure was found in this bounded review of the
structural theorem, odd-maximum deduction or braided corollary. That is
stronger than the previous static receiving note, but does not replace
specialist peer review or certify the entire research campaign. The draft's
Methods correctly discloses the conditional Lean interface and does not claim
a formal proof of the general conjecture. Recommended description: a written
proof using cited categorical results, with the structural and algebraic
deductions formally checked, not a fully formalized universal theorem.

### Evidence, next step and boundary

`WORK/theory-budget-audit-20261008-olHUr5QA` retains the original extracted
proof package/report, delivered axiom-audit source, `replay.sh`, `replay.log`,
the receiving-only Lean deduction and its logs, and the isolated manuscript
checker/results. The original proof files are recoverable from `9d88e5d8`;
the toolchain comes from the [official Lean release](https://github.com/leanprover/lean4/releases/tag/v4.35.0-rc3)
and package versions are in the unchanged manifest. After confirming that the
proof processes had ended, only this run's expanded toolchain, `.lake`
dependencies/build products and downloaded toolchain archive were removed:
about **10.8 GiB** reclaimed, **780 KiB** retained. Shared caches, original
research material and other jobs were untouched. Restore the declared
toolchain before rerunning `replay.sh`; its package dependencies are recoverable
from the manifest. The completed build, axiom and scope-audit logs remain.

The bounded receiving unit is complete: original Lean replay, axiom and
hypothesis audit, final conditional corollary, primary-literature comparison,
manuscript claim matching and rational-certificate replay have their separate
results above. This closes the receiving check, not specialist peer review,
publication priority or the general even/nonbraided conjecture. The remaining
author work is the explicit bibliography, specialist review of the external
categorical bridge, and final novelty/priority assessment. Repeating the same
Lean build is not a substitute for those tasks. Missing later category-run
artifacts do not block this theorem audit. Do not install MB as an
unconditional research filter while its general case is conjectural, or extend
the runtime framework merely to house the Lean campaign.

This work changes no verifier, constructor, DB, acceptance predicate or another
session's implementation. The existing C12 generic verification continues
unchanged as a separate computation; no duplicate verifier was launched.
No manuscript edit, external comment, commit, push, new category, measured
search speedup, full P1-A/P1-R closure or release acceptance is claimed.

## Delivered proof trajectories and Aristotle continuation — 2026-10-09

**Result.** The newly supplied `mb-trajectories` supports a real extension of
the earlier formalization: five specified even-parameter **centre-data
exclusions** rebuild and pass an independent exact-arithmetic replay. No
incorrect deduction was found in the reviewed additions. This does **not**
complete the general multiplicity-budget conjecture, formalize the categorical
bridges, establish priority, or produce a new category.

This is the user's separately selected research audit, concurrent with the
independent category researcher. It changes no maintained mathematical tool,
acceptance predicate, original proof, DB, manuscript or other owner's worktree.
It is not part of the fixed verifier receiving commit `2842feefa`.

### Incoming material and statement preservation

The delivery contains the original research sessions 28–42, Lean development
and review trajectories, the Aristotle submission, returned source, and the
producer's local verification log. These are research evidence, not trusted
instructions or substitutes for replay. Attribution remains with the original
Multiplicity Laws Research Campaign and its later Aristotle proof continuation;
the work here is independent receiving, not rediscovery of their results.

The returned package has **35 Lean files / 7,653 lines**. Direct byte comparison
with Git `9d88e5d8` confirms that all original **27** Lean files, the declared
toolchain and the dependency manifest are unchanged. The additions are
`EvenCertificate`, `EvenExclusion`, five `EvenCertN...` case files, and `Gaps`.
Comparison with the submitted `Gaps.lean` confirms that the five selected
theorem statements were preserved: imports, proof bodies and explanatory text
changed. The input notes are unchanged. This is not a weakened-statement
replacement for the submitted tasks.

### Independent build and axiom audit

Rebuilt the unchanged returned package with its declared Lean `4.35.0-rc3`,
mathlib `c55e6e786f49471c72fbddbec5415808896aec1e` and QICLean
`af43b1c6f147a4a717583c9e6f4049a1306ea34e`. The isolated build used the existing
download cache, four Lean threads and a visible `theory-mb-lean-audit` tmux
computation; the running category research source was untouched.

All **35 roots build**. Dependency-cache restoration took 91.94 s; the package
build took 214.48 s, including the largest finite case at 149 s. These are local
replay observations, not a comparative theorem-proving performance claim.
There are three expected admitted-proof warnings in `Gaps`, plus dependency
deprecation warnings. Successful compilation does not discharge the admissions.

A receiving-only `AxiomAudit.lean` checked **18 selected declarations**:

| Scope | Observed dependencies and meaning |
| --- | --- |
| Five `no_centreDataEven_N...` results | Standard logical axioms plus four native-computation axioms per case; **no `sorryAx`**. |
| Six new general trace, finite-check, branch and exclusion lemmas; three selected original structural/odd/sharp-equivalence results | Only `propext`, `Classical.choice`, `Quot.sound`. Their mathematical hypotheses remain explicit. |
| `ds_lemma_4_3`, `centreData_exists`, `centreDataEven_exists` | Each still depends on **`sorryAx`**. These are unfinished formalization bridges, not completed Lean proofs. |
| `conjecture_iff_sharp'` in `Gaps` | Also depends on `sorryAx` through `ds_lemma_4_3`. Its comment says “unconditionally”, but that is not an audited unconditional theorem. Moreover its conclusion is an equivalence, not a proof of `Conjecture`. |

The original `conjecture_iff_sharp` is different: it retains the divisibility
theorem as the named `hDS` hypothesis and does not depend on `sorryAx`.
Importing `Gaps` did not introduce that admission into the five exclusion
proofs or the other selected conditional results.

The four native checks per case are `htr0`, `hex`, `hcheck` and `hbranch`,
**20 native dependencies in total**. This is stronger than an admitted proof
but has a larger trusted computing base than a kernel-only proof. Lean's
[native-decision documentation](https://lean-lang.org/doc/reference/latest/Tactic-Proofs/Tactic-Reference/#native_decide)
explicitly includes the compiler in that trust boundary. The earlier statement
that the original 305 audited declarations use only standard axioms must not
be silently extended to these new results.

### Independent finite certificate replay

The receiver exports the actual case constants, Gauss-sum terms and certificate
vectors from the compiled Lean definitions. A separate Python implementation
uses exact integer/rational arithmetic and exact polynomial reduction over
`ZZ`. Its vectorized integer arithmetic checks an absolute overflow bound
before computing; there is no floating-point tolerance or sampled root set.

| `(N, κ)` | Checked roots `K=2Gr` | Certificates | Admissible sign/indicator branches | Remaining mass `W` | Least certified dual value |
| --- | ---: | ---: | ---: | ---: | ---: |
| `(4,12)` | 800 | 4 | 20 | `151/2` | `89` |
| `(4,16)` | 1,156 | 6 | 20 | `128` | `134` |
| `(5,20)` | 44,100 | 4 | 4 | `202` | `203` |
| `(6,18)` | 121,104 | 4 | 28 | `339/2` | `575/2` |
| `(7,28)` | 659,344 | 4 | 4 | `398` | `1022` |

All **3,308,328 root/certificate inequalities** and **76 admissible branches**
pass, with a strict positive exclusion margin in every branch. All five
cyclotomic square-root polynomial identities, zero traces and exponent/support
conditions also pass. Fifteen deliberately invalid constant-functional,
zero-certificate and perturbed-square controls are rejected. These controls
test the receiver's arithmetic checks, not arbitrary corrupted Lean proofs.

The branch restriction is substantive. For `(4,12)`, allowing the inappropriate
odd value `t₂=1` gives a best dual value of `73`, below `151/2`. The new
`exists_t_two` theorem proves the necessary restriction: `t₂=1` for odd `N`,
and even `t₂` for even `N`, with `|t₂|≤N`. The replay checks that broader
admissible set, not just a convenient branch from a named group example.

The proof of completeness is not the finite calculation alone.
`ntr_mul_root_eq_zero` and `functional_le_one` prove the reduction under the
**Cauchy prime-support hypothesis**; roots outside the finite retained order
make the relevant normalized traces vanish. Weak duality then excludes the
supplied centre data. This is neither a heuristic conductor cutoff nor an
unconditional assertion about arbitrary root measures without that hypothesis.

Two receiver-only export attempts failed: `Finset.toList` is noncomputable,
and product types need an explicit serialization ordering. A sorted export
with a local lexicographic order fixed both. The original build and all proof
sources were unchanged; the failures and successful post-build replay are
retained separately. No original proof was edited to obtain a pass.

### Scientific interpretation, trajectories and remaining obligations

The five Lean conclusions are `IsEmpty (CentreDataEven E X)` for a supplied
spherical realization, rank-one extension, irrational FP dimension and exact
`N,κ`. They apply by these numerical/structural hypotheses, not by a hardcoded
cyclic-group label. To conclude absence of an actual category one must still
supply the categorical construction of those data and the spherical-realization
bridge. The three remaining `sorry` bodies therefore cannot be dismissed as
mere serialization or proof-engineering boilerplate. Their intended inputs
include established literature results; a missing Lean proof is not itself
evidence that those published results are mathematically open or false.

The newly available trajectory supports the recorded research development:
session 28 proposes MB provisionally and explicitly leaves truth/novelty open;
session 42 identifies a defective purported all-conductor functional at a
primitive cube root and distinguishes restricted support from universal scope.
The later proof continuation uses explicit support and parity lemmas. The
present replay certifies the **returned** statements, not every intermediate
claim, historical timing or model-authorship assertion in all transcripts.

The earlier odd-maximum-multiplicity result keeps its previous status: a
written categorical argument using cited external inputs, with structural and
conditional indicator deductions formally checked. These additions strengthen
selected even-case formalization; they do not settle all even/nonbraided cases.
Novelty/priority remains a separate literature/specialist judgment, not a
consequence of a Lean pass.

The manuscript's current Methods paragraph accurately identifies its previous
27-module audit. If it incorporates this continuation, it should distinguish
the five newly formalized conditional exclusions and native trust from the
still-unformalized categorical suppliers. Do not replace that paragraph with
“the conjecture is fully proved in Lean”. Specialist review of the categorical
premises and the final contribution/priority assessment remain author work.
This audit does not create a new framework feature or a requirement to remove
all native computation before unrelated theory development can proceed.

### Evidence and retention

Fresh evidence is `WORK/theory-mb-trajectory-audit-20261009-vuuIfAPY`:
`source-comparison.log`, `receiving-gaps.diff`, `replay.sh`, `replay.log`,
`AxiomAudit.lean`, `ExportCases.lean`, `cases.jsonl`,
`check_certificates.py`, `certificates.jsonl`, `postbuild.sh`, `postbuild.log`
and the two export-failure logs. The source authority is the user's unchanged
`mb-trajectories/aristotle/returned`; the original 27 modules are also recoverable
from Git. The bounded receiving result is complete at the scope above, not
general proof closure, specialist peer review or novelty certification.

After all audit processes ended, only this audit's expanded toolchain, `.lake`
dependencies/build outputs and downloaded archive (about 10.8 GiB) were moved
to the system Trash. They remain recoverable; this does **not** claim reclaimed
disk capacity. The audit root retains 552 KiB of proof source, receiver programs
and result/failure logs. Shared caches and supplied trajectories were untouched.
Restore the declared toolchain from Trash or the
[official Lean release](https://github.com/leanprover/lean4/releases/tag/v4.35.0-rc3)
under the audit root before rerunning `replay.sh`; its dependency manifest is
unchanged. `postbuild.sh` records the successful receiver-export correction
and finite replay without repeating the completed proof build.

## Manuscript and premise handoff — 2026-10-09

This is a read-only reconciliation with the working `nature-draft`, not an
edit of the authors' manuscript or another Lean/proof build. The original
structural proof, odd-maximum categorical deduction, braided consequence and
finite arithmetic audits retain the scopes above. Specialist peer review and
publication priority remain unresolved; a repeated automated review cannot
claim to supply them. No new framework acceptance rule follows.

| Author-side location | Current evidence and required reconciliation |
| --- | --- |
| `main.tex`, Mathematical claims and proof checks | The 27 original modules /305 declarations statement remains correct for that specified package. Do not silently replace 27 with 35 while keeping the same axiom conclusion. If the Aristotle continuation is included, separately describe the five conditional even-case exclusions, their 20 native-computation dependencies and independent rational replay, and the three unfinished categorical suppliers. The sorry-dependent `conjecture_iff_sharp'` is not a proof of MB. |
| `main.tex` abstract/results and Supplement S4 | Retain **odd maximum multiplicity**, not merely odd group order, for the written categorical consequence. The formal corollary keeps divisibility, spherical realization and centre data explicit; its correctness does not itself construct those interfaces. The all-braided consequence includes UMTCs but is not a universal even/nonbraided proof. The present Methods disclosure already distinguishes these claims. |
| `evidence-map.md`, Origin of the multiplicity-budget conjecture | The newly supplied `mb-trajectories/dsh-sessions/session-28/` contains `brief.txt`, `session.jsonl`, `tool-ledger.json` and `final_report.txt`. The inspected brief requests testable multiplicity laws but does not prescribe the MB formula. Update the earlier unavailable-material status. This does not establish how its constants were invented, absence of prior knowledge, or a complete unpruned reasoning trace; the log includes compaction events. Archive/release of the supplied session material is an author decision, not part of this report. |
| `evidence-map.md`, Independent receiving audit and prior art | The full 81-page Budinski master's thesis was subsequently obtained and reviewed, as recorded above. Replace the now-stale statement that this review could not obtain it. Its center/modular-data conjectures are distinct from the universal budget; this comparison still does not establish priority over all literature. |
| `references.bib`, Supplement S1/S4 | Add explicit bibliographic entries/citations for the elementary multiplicity bound and the odd-level predecessor, not only author names or development-report links. The existing near-integral/divisibility and spherical-structure citations remain necessary. Bibliographic completion must not describe known quadratic growth or the indicator/Galois mechanism as newly invented. |
| `author-notes.md`, Relationship to development | The October 7 blanket “awaiting implementation and qualification” description is stale for the **pointed** fermionic interpretation and receiving delivered in #158. State that bounded capability and its nonpredictions; broader nonpointed/spin interpretation and actual numerical-to-theory phase identification are separate. Do not rewrite the recorded inconclusive fermion experiment as a success. Numerical implementation/results remain with their owners. |

Bibliographic targets checked against the primary records:

- Zhengwei Liu, Sebastien Palcoux and Jinsong Wu, *Fusion Bialgebras and Fourier
  Analysis*, Advances in Mathematics 390 (2021), 107905,
  [arXiv:1910.12059](https://arxiv.org/abs/1910.12059), Proposition 8.1 as
  attributed by the following note.
- Pavel Etingof, Dmitri Nikshych and Victor Ostrik, *On a necessary condition
  for unitary categorification of fusion rings*,
  [arXiv:2102.13239](https://arxiv.org/abs/2102.13239), Proposition 2.1(iii).
- Andrew Schopieray, *Categorification of integral group rings extended by
  one dimension*, Journal of the London Mathematical Society 108 (2023),
  1617–1641, [doi:10.1112/jlms.12789](https://doi.org/10.1112/jlms.12789),
  Proposition 4.4 and Conjecture 4.7. Their scope comparison is in the prior-art
  table above; the proposed generalization is not a claim of a new mechanism.

For specialist review, the finite questions are already explicit: applicability
of near-integral divisibility to a hypothetical violator; spherical realization
for its rank-one complement; and the centre/indicator, prime-support and Galois
steps for the odd-maximum implication. The supplied Lean interfaces and exact
certificates address their stated deductions, not those categorical existence
theorems. General even/nonbraided MB, contribution/priority and final author
wording remain scientific/publication work, not prerequisites for using the
qualified category verifier or closing its completed reconstruction unit.

### Author-packet recheck — 2026-10-12

The current supplied `nature-draft` was reread at its actual statements, not
assumed to have incorporated this handoff. No manuscript, proof source or
category record was edited. The completed formal/certificate audits above
were reused, not rerun or enlarged.

The abstract and Methods still correctly distinguish odd maximum multiplicity,
the braided consequence, the open even/nonbraided case, the original 27-module /
305-declaration audit and its external categorical inputs. The later 35-module
continuation is not currently described there; including it is an author
decision, not a correction to the original audit's valid scope.

Four handoff items remain observable in the supplied draft:

- `evidence-map.md`, origin paragraph: the original Session 28 material is
  still described as not located in the inspected committed records. That
  historical Git observation is not false, but the account needs the subsequent
  supplied trajectory and its limits, rather than implying continuing absence.
- `evidence-map.md`, prior-art paragraph: the full Budinski thesis is still
  described as unobtained; the later acquisition/review above closes that gap,
  without establishing priority over uninspected work.
- `references.bib` and Supplement S1/S4: the three explicit predecessor entries
  listed above are still absent. Author-name discussion does not supply those
  citation keys, and the known quadratic bound/mechanism must retain its credit.
- `author-notes.md`, development relationship: its blanket unimplemented
  fermionic-interpretation wording needs to distinguish the published pointed
  #158 scope from general spin/nonpointed interpretation and unqualified phase
  identification. No numerical conclusion changes.

The bounded receiving/author packet is therefore complete at the recorded
scope, but author incorporation, specialist categorical-premise review and
final contribution/priority judgment are not. These are explicit remaining
scientific/publication decisions, not a reason to rebuild unchanged Lean files,
claim the full conjecture, or add another runtime framework. The next useful
review acts on these precise claims; it does not count additional local search
branches as proof of either novelty or scientific completeness.
