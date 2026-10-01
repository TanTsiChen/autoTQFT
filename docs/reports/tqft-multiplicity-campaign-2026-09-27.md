# Multiplicity campaign: physical construction programs with matrix-valued F/R (2026-09-27)

Task `T-TQFT-MULT-SEARCH-20260927`. Successor of the September 18--21 scalar
campaign ([report](tqft-search-method-development-2026-09-18.md), branch
`jiaqis-search-sep19th`), which ended with the finding that every complete
multiplicity-free result lay in a classified family and that the next door was
fusion multiplicity. `main` now proves `multiplicity@v2` presentations
(matrix pentagons and hexagons), so this campaign asks `gpt-6-astra` at effort
`max`, through the method-development program, for physical construction
programs whose outputs carry genuine multiplicity, emitted as complete matrix
N/F/R and verified.

Every session runs on a frozen detached worktree with a fresh run root outside
the checkout, in a `tmux` session `tqft-mult-NN` with `compute` and `progress`
windows, with the execution grant `python`+`julia`, 900 s, 6 GiB sampled RSS
and 64 MiB per output file, and 16 proposal slots. Briefs, launch scripts and
run-root pointers are machine-local under `$AUTOTQFT_WORK/tqft-mult-search/NN/`.
Run roots are `$AUTOTQFT_WORK/dsh-runs/tqft-mult-NN-<stamp>`. Nothing here is a
novelty claim; identity at multiplicity is pairwise on `main`, so every complete
proof ends at the typed terminal `unresolved` with `verification_outcome PROVED`.

## Session 01 (2026-09-27, main `a115350a`)

Brief: six physical principles (permutation gauging, non-abelian and
anyon-permuting gauging, SymTFT sandwiches, condensation and its reverse,
cosets, one invented principle), each as an exact program with its bounding
theorem and an escape assessment, at least four complete matrix candidates
submitted to the verifier. Run `tqft-mult-01-20260927-135620`, 16/16 slots,
launch exit 0, about 40 minutes.

| Output | Evidence |
| --- | --- |
| Untwisted D(S3), built by S3 conjugation-defect gauging of Vec and again as the untwisted S3 Dijkgraaf-Witten slab | Two complete presentations, 2,623 F / 101 R each, both PROVED in 34 s and 37 s; `compare_matrix` proves them braided-EQUIVALENT (`matrix-comparisons/0001`) |
| Vec(V4)^Z3 with two bicharacters (one is Rep(A4)) | Rank 4, multiplicity 2, 123 F / 15 R each, both PROVED in 33 s and 35 s; the finite-group endpoints of the invented junction-occupancy bootstrap |
| Z2 permutation gaugings of Fib^2, Ising^2, A1 levels 1--3 squared | Exact orbifold rings and modular data, F counts 5,636 / 17,276 / 1,022 / 17,276 / 183,725; only the level-3 case has multiplicity (2, rank 22); no F/R constructed |
| SU(3) simple-current condensations at levels 3, 6, 9 and the level-9 exceptional support | Orbit and dimension data only; local-module rings not computed |
| Diagonal A1 cosets k=1--3 and A2 cosets k=1--2 | Known local-module extensions; the A2 level-2 coset has rank 20, multiplicity 2, 63,419 F |
| Four non-integral near-group junction-occupancy rings (C3 wire colors, 3 or 4 junction states) | Ring hypotheses with cost envelopes; coherence unsolved |

All four proofs are group-theoretical controls, as the proposer's own escape
assessments say. The session qualified the matrix route end to end and left
every construction pipeline with an explicit unresolved stop. The proposer's
final message is retained machine-locally as `01/final_report.txt`.

Defect exposed: the dsh client sends every optional field, so `feedback`
arrived with an empty `selected_partition` and `read_method` with
`method_root ""`; the worker refused all fourteen such calls and the proposer
could not read any of its ten research reports. Fixed on this branch
(`84f08bf7`, empty optional values mean absent, regression test), reported as
issue #93. Session 02 runs on the fixed commit.

## Session 02 (2026-09-27, branch `84f08bf7` = main `a115350a` plus the #93 fix)

Brief: at least two complete multiplicity-bearing N/F/R that are neither
twisted doubles nor pointed equivariantizations, with exact modular data
compared in code against quantum-group categories of the same rank and global
dimension; routes in order: Drinfeld centres of TY(Z3) and of the near-group
Z3+3 (string-net picture), charge-conjugation gauging of SU(3)_3 and SU(3)_4,
and the nontrivial extension choice of the Fib^2 and Ising^2 permutation
gaugings. Session 01 was attached as a method root and its reports were read.
Run `tqft-mult-02-20260927-143725`, 16/16 slots, launch exit 0, about 65 minutes.

| Output | Evidence |
| --- | --- |
| Neutral Z2-equivariantization of the A1 level-3 bilayer, (C(A1,3) x C(A1,3))^{Z2}, and its mirror | Rank 14, multiplicity 2, 26,061 F / 393 R each, both PROVED in 44 s and 47 s (2,486,400 pentagon entries); `compare_matrix` proves the two mirrors braided-DISTINCT (39 s). Premodular with transparent Rep(Z2); S has rank 10; modularization central charges 18/5 and 22/5 mod 8; exact ribbon data over Q(zeta_40); no same-rank/dimension match in the generated A1, A2, B2, G2 catalogue at levels 1--64 |
| Z(TY(Z3, chi, +)) and Z(TY(Z3, chi, -)) | Rank 15, multiplicity-free, D^2 = 36, 7,982 F / 286 R each, both PROVED in 47 s and 46 s; braided-DISTINCT (42 s); exact S, T over Q(zeta_24), c = 0; modular data match a generated A1 level-4 Galois conjugate times a metric C3 datum, with a recorded pivotal adjustment |
| Fib^2 and Ising^2 permutation torsors | Both Fib^2 torsors match A1 level-8 Galois ribbon data over Q(zeta_40); the Ising^2 data over Q(zeta_32) match no tested Ising-product member; no defect F/R constructed |
| Charge-conjugation gauging of SU(3)_3 and SU(3)_4 | Rank ansatz 12 and 18; the cost preflight failed on an integer/algebraic-number division before producing a ring |

The two bilayer outputs are the campaign's first complete verified
multiplicity-bearing categories that are not group-theoretical; they are the
neutral sector of a known-action permutation gauging, not the full modular
gauging (rank 22, 183,725 F, now within reach at the measured cost).
The near-group Z3+3 centre was not attempted.

Two defects exposed. The first two centre candidates carried an optional
`coefficient_coordinates` object that the Julia loader refused; the proposer
saw only `IMPLEMENTATION_FAILURE` with no cause (issue #94); resubmitted
without coordinates, both proved. `read_method` still refused an empty
`report_reference` and `feedback` an empty-string candidate id; fixed on this
branch (`5f71da08`). The brief itself misdirected the proposer to `feedback`
for prior-run reports; `read_method` with `method_root` is the right verb.
The proposer's final message is retained machine-locally as `02/final_report.txt`.

## Session 03 (2026-09-27, branch `5f71da08`)

Brief: the full modular Z2 permutation gauging of the A1 level-3 bilayer at
rank 22 for both H^3 torsor choices, verified, with exact modular data compared
against generated quantum-group candidates; then the near-group Z3+3 centre
preflight and the repaired SU(3) charge-conjugation cost audit. Sessions 01
and 02 were attached as method roots; the execution grant was 1,500 s, 8 GiB
and 256 MiB per file. Run `tqft-mult-03-20260927-152316`, 16/16 slots, launch
exit 0, about 100 minutes.

| Output | Evidence |
| --- | --- |
| Z2 permutation gauging of C(A1,3) x C(A1,3), torsor 0, built as local modules of the diagonal Z2-charge algebra 1+(8,2,2) in A1_8^(9) x A1_2^(13) x A1_2^(15) with positive repivotalization | Rank 22, multiplicity 2, 1,170 N rows, 183,725 F / 1,217 R over Q(zeta_80), 16.6 MB presentation, PROVED in 645 s wall / 537 s verifier CPU (37,142,400 pentagon entries) |
| The same with torsor 1, the semion Z2-zest of that presentation | PROVED in 567 s wall / 486 s verifier CPU |
| Exact ribbon data of both | S, T and central charge 18/5 mod 8 over Q(zeta_80); unitary; explicit permutation to the Borisov-Halpern-Schweigert permutation-orbifold data; the two torsors have different dimension-twist multisets, so no modular-data permutation relates them; `compare_matrix` C7 unresolved after 120 s and 1,500 s budgets |
| Quantum-group sieve at rank 22 | Every A1/A2/B2/G2 candidate at levels 1--64 in full, neutral and local-module form: five of rank 22 (A1 levels 21, 42, 43, 80; A2 level 10), all excluded by the global-dimension Galois test against 120+40 sqrt5; no rank-22 Deligne product of the requested shape exists. A non-match against a declared generated list only |
| Neutral-sector binding | The rank-22 neutral sector and the session-02 rank-14 presentation share 8,225 literal F entries and differ on 753 blocks; a binary-basis gauge over Q(zeta_20) (368 unit pivots, 13 free scalings) was computed and replayed |
| H^2 fractionalization | Unique class for this seed (invariants/norm of the swapped C2 x C2 module is trivial) |
| Near-group Z3+3 centre preflight | Centre global dimension 63; induction Gram matrix and formal codegrees computed; the surviving inventory has rank 18 and 274,643 F, above the construction gate; the complete centre ring and maximal multiplicity remain unresolved; a construction needs Izumi's exact Cuntz-algebra invariants and at least four slots |
| Charge-conjugation gauging of SU(3)_3 and SU(3)_4 (repaired audit) | SU(3)_3/C: rank 12, multiplicity-free, 42,569 F, c = 4; SU(3)_4/C: rank 18, multiplicity 2, 378,963 F, c = 32/7, requiring the twisted-weight reversal convention; exact modular, fusion-eigenvalue and associativity checks pass; no F/R constructed |

The two rank-22 categories are the campaign's first complete verified modular
categories with genuine multiplicity outside the group-theoretical world.
They are the Z2 permutation orbifold of the A1 level-3 bilayer, a known
theory, identified through exact modular data; their complete matrix F/R had
not, to our knowledge, been written out and machine-verified before. No
novelty is claimed. The compatible rank-20 defect fusion ring (four defects,
multiplicity 2, 51,379 F) was derived but no separate G-crossed table emitted.
The proposer's final message is retained machine-locally as `03/final_report.txt`.

## Session 04 (2026-09-27, branch `5f71da08`)

Brief: the charge-conjugation gauging of SU(3)_4 as complete verified matrix
N/F/R (with the SU(3)_3 case as fallback), exact ribbon audits and quantum-group
comparisons, both Ising^2 permutation torsors as complete F/R, and one exact
step toward the near-group Z3+3 centre. Sessions 01--03 attached; grant 1,800 s,
10 GiB, 256 MiB. Run `tqft-mult-04-20260927-170416`, 16/16 slots, launch exit 0,
about 90 minutes.

| Output | Evidence |
| --- | --- |
| Proposed charge-conjugation gauging of SU(3)_4, built as diagonal-charge local modules in an A1 level-12 x level-4 relative product | Rank 18, multiplicity 2, 1,117 N rows, 378,963 F / 1,274 R over Q(zeta_168), 36.8 MB, PROVED in 1,868 s wall / 1,735 s verifier CPU (154,246,708 pentagon entries; Julia peak about 2.8 GiB) |
| Its exact ribbon data | S, T, c = 32/7 mod 8; explicit permutation to the SU(3)_4 outer-automorphism orbifold data with Galois element 1 and the twisted-weight reversal [2,1,0]; 1,309 R-balancing blocks checked. The categorical seed equivalence and crossed-action binding remain unresolved (no exceptional rank-level functor or A2 quantum-6j gauge certificate) |
| Ising^2 Z2 permutation gauging, both torsors | Rank 15, multiplicity-free, 17,276 F / 371 R each, PROVED in 81 s and 69 s; `compare_matrix` DISTINCT (53 s); exact S/T with c = 1, BHS permutations and every F/R zest relation pass; categorical permutation-action identification unresolved |
| Quantum-group sieve | For rank 18 and rank 15, every same-rank A1/A2/B2/G2 entry (full, neutral, bosonic-current local) at levels 1--64 is excluded by global dimension under all Galois conjugates; a finite-list exclusion, not novelty |
| Near-group Z3+3 | Numerical recognition of an exact branch over an extension of Q(sqrt21) with 29 scalar-subsystem Izumi equations checked, not the complete Cuntz system; no centre data |

Campaign totals after four sessions: fifteen complete presentations PROVED, of
which nine carry genuine multiplicity (two rank-4, two rank-14, two rank-22,
one rank-18 at multiplicity 2, plus the two multiplicity-indexed D(S3) proofs),
and six are multiplicity-free controls (two Z(TY(Z3)), two Ising^2 torsors, and
the two D(S3) presentations counted above once more by indexing). Every one is
identified with a known theory by exact modular data or by construction; none
is a novelty claim. The proposer's final message is retained machine-locally as
`04/final_report.txt`.

## Session 05 (2026-09-27, branch `5f71da08`)

Brief: the S3 permutation gauging of Fib^3 as complete verified N/F/R with the
Z3 gauging as intermediate control, ribbon audits and comparisons, and the
near-group Z3+3 fusion category proved through the finite-abelian near-group
source route. Sessions 01--04 attached. Run `tqft-mult-05-20260927-184148`,
16/16 slots, launch exit 0, about 45 minutes. No candidate was emitted.

| Output | Evidence |
| --- | --- |
| Fib^3 / Z3 preflight | Rank 20, maximum multiplicity 3, 549,539 F, 232,593,700 pentagon entries (estimated 47--63 min of verification at the measured rate); exact orbifold ring and S/T pass internal checks; c = 42/5 mod 8 |
| Fib^3 / S3 preflight | Rank 24, maximum multiplicity 3, 6,023,411 F, about 10^10 pentagon entries (estimated 34--45 h; presentation at least 217 MB); exact ring and non-abelian Bantay S/T pass internal checks; c = 42/5 |
| Cohomology and stages | H^2 fractionalization trivial (Inv(Fib^3) = 0), ordinary H^2(U(1)) = 0, H^3 torsors Z3 and Z6, H^4(U(1)) = 0 by Lyndon-Hochschild-Serre with normalized bar checks; the 24 x 20 branching matrix intertwines S and T and preserves the rank-16 sign-centralizer products |
| Quantum-group sieve at ranks 20 and 24 | All same-rank A1/A2/B2/G2 rows at levels 1--64 excluded by dimension; no nontrivial fusion-subring product factorization |
| Near-group Z3+3 | Four branch/bicharacter experiments each pass 15 further exact normalization, Fourier and trilinear identities over Q(sqrt21, i sqrt(3d), i sqrt3); two numerical matrix pentagon searches (243 complex unknowns) stagnate at residual 0.84; twelve structured gauges fail preliminary checks; the full Cuntz system and the source/F binding remain open |

The construction gate was honest: no crossed defect associators were built,
and the S3 case is beyond this verifier at any session budget. The lesson for
the next session is a direct crossed-extension construction with standalone
verification, and a lower-dimensional parametrisation of the Izumi equations.
The proposer's final message is retained machine-locally as `05/final_report.txt`.

## Session 06 (2026-09-27, branch `5f71da08`)

Brief: the crossed-extension construction itself (explicit Z_n permutation-defect
F/R, equivariantized), first on pointed controls, then reproducing the rank-22
Z2 gauging from crossed data and comparing it by `compare_matrix` with the
session-03 proof regenerated in the same run, then the Z3 gauging of Fib^3.
Sessions 01--05 attached. Run `tqft-mult-06-20260927-191631`, 16/16 slots,
launch exit 0, about 90 minutes.

| Output | Evidence |
| --- | --- |
| Z2 gauging of the pointed (A1 level 1)^2 bilayer by a charge de-equivariantization round trip | Rank 9, multiplicity-free, 1,022 F, PROVED in 37 s; internal crossed checks of 2,176 pentagon entries and two 288-entry crossed hexagons. A round trip through a known parent, not an independent defect construction |
| Neutral Z3-equivariantization of (A1 level 1)^3 | Rank 8, multiplicity 2, 1,183 F, PROVED in 38 s |
| Session-03 rank-22 torsor-0 category regenerated here by method reuse, and a charge-vertex-normalized presentation of it | Both rank 22, multiplicity 2, 183,725 F; PROVED in 406 s and 392 s; the parent-gauge audit checks every coordinate under identity labels |
| Neutral Z3-equivariantization of Fib^3 | Rank 8, multiplicity 3, 20,303 F, PROVED in 54 s; 64-entry neutral S block and eight twists bound with Galois element 1 |
| Crossed round trip on the rank-22 parent | Stopped at the 1,800 s execution limit before any candidate; the requested `compare_matrix` was not run; the binding gap stays open |
| Full Z3 gauging of Fib^3 | Not written (rank 20, multiplicity 3, 549,539 F); the defect-space and genus-two sewing-block reports are preparatory only |

## State after six sessions (2026-09-27)

Twenty complete presentations PROVED across six sessions, thirteen with genuine
multiplicity, the largest at rank 18 with 378,963 F coordinates and 154 million
pentagon entries in 1,868 s. The physical programs that reached complete
verified output on this verifier are: finite-group gauging and the
Dijkgraaf-Witten slab (D(S3), Vec(V4)^Z3); the Drinfeld centre (Z(TY(Z3)));
Z2 permutation gauging of bilayers, both as neutral sectors and as full modular
categories for both torsors (A1 level 3, Ising, pointed); Z3 permutation
equivariantization of triple layers (neutral sectors, pointed and Fibonacci);
and the charge-conjugation gauging of SU(3)_4 (as a proposed identification).
Every proved category is identified with a known theory by exact modular data
or by construction; none is a novelty claim, and in no case is the categorical
binding of a relative-product presentation to its named gauging certified
beyond ring, action and modular-data agreement. Beyond reach at session scale:
the S3 permutation gauging of Fib^3 (10^10 pentagon entries), the full Z3
gauging of Fib^3 (549,539 F; needs a genuine crossed construction and a
standalone hour of verification), and the near-group Z3+3 and its centre
(the Izumi system was not solved by generic search). Worker defects found and
fixed on this branch: #93 (empty optional fields) and the diagnosability gap
#94 (reported, not changed). All records are on branch
`tqft-multiplicity-search-20260927`; nothing is pushed.

## Session 07 (2026-09-27): anyon condensation with fixed-point resolution

Session 07 opened the campaign's third physical route to multiplicity, anyon
condensation of a diagonal simple current with fixed-point resolution, and the
phase-2 goal of finding data no construction has written down completely. It
used all sixteen slots and proved one category.

| Target | Result |
| --- | --- |
| Z3 simple-current condensation of SU(3) level 6 (the D-type modular invariant) | Rank 6, multiplicity 2, 5,525 F, PROVED in 191 s. Built as local modules of the reversed A1 level 16 charge algebra 1+16 (the A2 level 6 x A1 level 16 marginal data of the E8 level 1 conformal embedding); R-derived S and T match the resolved fixed-point target under the permutation [0,3,1,2,4,5], Galois element 1; c = 16/3. The categorical mirror binding is not certified |
| SU(3) level 3 charge-conjugation gauging | Rank 12, multiplicity-free, 42,569 F. No complete candidate built: the two- and three-factor diagonal A1 relative-local adaptation fails the exact rank and dimension tests, and the finite family sieve misses. Its 3 sqrt 2 dimensional simples exclude group-theoreticality; the ENO p^a q^b theorem gives solvable, hence weakly group-theoretical, at global dimension 144 |
| Z2 permutation gauging of the A1 level 4 bilayer | Preflight only: rank 30, multiplicity 2, 1,379,705 F, 769,545,216 pentagon entries, above the ~250 million budget. Two independent counts agree; not submitted |
| Z3 simple-current condensation of SU(3) level 9 (the E-type invariant uses a different algebra; the simple-current one) | Preflight only: rank 9, multiplicity 5, 446,234 F, 298,844,187 pentagon entries, global dimension 336+192 sqrt 3 approximately 668.55, c = 6 |

The proved rank-6 category is the D-series modular invariant of SU(3) level 6, a
known theory; the complete matrix F and R for it had not, to our knowledge, been
written down and machine-verified before. The most interesting preflight is the
rank-9 multiplicity-5 condensation of SU(3) level 9: its global dimension
336+192 sqrt 3 is exactly the non-pointed factor that Ng, Rowell and Wen
(arXiv:2308.09670) list at rank 9 as a candidate realization of their potential
modular datum by condensing the Z3 bosons of SU(3) level 9, and its 298 million
pentagon entries sit just above one session budget but within a standalone hour
of verification. It is the campaign's best current route to a complete verified
presentation of a modular category whose full data is not in the literature,
though the modular datum itself is a known (identified) one.

## Phase 2: construction and search methods (2026-09-27)

After session 07 the user redirected the campaign: the goal is new methods to
find or construct TQFTs, with attention to the structure of high multiplicity;
a new theory is not required. Sessions from 08 onward are judged by the method
they deliver, its reach and cost, and at least one verified category that
proves it works.

## Session 08 (2026-09-27): the modular-data sieve and cross-match

Session 08 built an exact modular-data library of construction space and a
cross-matcher, and submitted no candidate (python only, sixteen slots). The
sieve itself remains incomplete against the brief.

| Class | Base entries |
| --- | --- |
| Quantum groups (A1 22, A2 7, B2 7, G2 9) | 45 |
| Diagonal-current condensations with fixed-point resolution | 16 |
| Z2 and Z3 permutation gaugings | 16 and 6 |
| Charge-conjugation gaugings | 12 |
| Twisted doubles | 74 |
| Ribbon zestings | 32 |

The library holds 201 base entries with 6,688 simultaneous-Galois image
recipes. The cross-match found 752 direct pairwise coincidences between
different constructions, each with an explicit permutation and Galois element.
It also found one quantum-group product match and 16 pointed-stabilized
witnesses covering 10 base pairs. These coincidences are cheap identity
certificates for later proofs. Only two entries are unmatched within this
library, and neither is a novelty claim:

- The Z3 permutation gauging of three G2 level 1 layers, torsor 2: rank 20,
  multiplicity 3, c = 2/5, 549,539 F, 232,593,700 pentagon entries, global
  dimension 225+90 sqrt 5. No campaign route builds it yet.
- The Z3 permutation gauging of three A1 level 1 layers, torsor 2: rank 20,
  multiplicity 2, c = 3, 33,187 F, 2,310,496 pentagon entries. It is
  downranked because an exact tensor-factor certificate exposes a rank-10 core.

Both entries passed a replay of all 8,000 Verlinde equations. Coverage gaps are
independently conjugated layers, multi-fixed-point B2 resolution, most
small-group cocycles, and higher-rank gauging matrices.

## Session 09 (2026-09-27): braided zesting and twisted Drinfeld doubles

Session 09 tried two construction methods new to the campaign and proved three
complete presentations. It split its sixteen slots evenly between the methods.

| Method and target | Result |
| --- | --- |
| Twisted double D^omega(A4) from quasi-Hopf Clebsch-Gordan recoupling, omega inflated from A4/V4 = Z3, class 1 | Rank 14, multiplicity 2, 62,317 F, PROVED in 86 s; S and T match the generated Dijkgraaf-Pasquier-Roche data under the identity permutation; c = 0 |
| The same for the second nontrivial inflated class | Rank 14, multiplicity 2, 62,317 F, PROVED in 86 s; same match |
| Negative-semion braided zest of the session-03 rank-22 Z2 gauging of the A1 level-3 bilayer | Rank 22, multiplicity 2, 183,725 F, PROVED in 379 s; the ribbon audit matches the other H^3 torsor of the permutation-orbifold data under an explicit permutation, Galois element 1, c = 18/5 |

The twisted-double method is the campaign's first construction of a
multiplicity-bearing category directly from a group 3-cocycle, without a
gauging or condensation step. Its preflight costs were:

| Group | Rank | Max multiplicity | F | Pentagon entries |
| --- | --- | --- | --- | --- |
| S3 | 8 | 1 | 2,623 | 96,356 |
| D4 | 22 | 1 | 34,209 | 2,154,496 |
| Q8 | 22 | 1 | 34,209 | 2,154,496 |
| A4 | 14 | 2 | 62,317 | 8,982,806 |

The zesting method produced a structural result rather than a new modular
datum. The session-07 rank-6 condensation has only the trivial Z3 grading, so
all of its scalar zestings are trivial. All four scalar Z2 zestings of the
rank-22 gauging reproduce the two known torsors. Zesting by the negative semion
therefore moves between the H^3 torsors of the permutation gauging, and it is a
cheap way to obtain one torsor's complete F/R from the other's. Open parts of
the brief are general invertible-valued zesting and full H^3 coverage, since
only cocycles inflated from abelian quotients were tested.

## Session 10 (2026-09-27): mirror transfer through a holomorphic conformal embedding

Session 10 turned session 07's one-off trick into a general method and proved
it on a new pair. The method rests on one theorem: for a finite conformal
inclusion of strongly rational vertex algebras into a holomorphic one, an
extension algebra with maximal marginal algebras gives a braid-reversing
equivalence between the two local-module categories. Validation certifies the
category that is built. It does not certify the binding to the named commutant.

| Item | Result |
| --- | --- |
| Method | Exact A1 bosonic local recoupling and braid reversal for levels 4, 8, ..., 24 |
| Reach | 11 hypothesis-dependent holomorphic pair descriptors, 7 with multiplicity 2 or more, and 21 pointed-gluing controls |
| Reverse of the A1 level 20 local modules of 0+20 | Rank 7, multiplicity 2, 18,456 F, 2,510,266 pentagon entries, PROVED in 69 s; the R-derived S and T match the resolved-local data under the identity permutation, Galois element 1, c = 58/11 mod 8 |
| Z3 condensation of SU(3) level 9 | Mirror located as the commutant of A2 level 9 in E8 level 1 cubed with the correct three-current marginal; neither side gained an executable F/R builder; no candidate submitted |
| Z3 gauging of G2 level 1 cubed, torsor 2 (session 08's unmatched lead) | Exact reverse modular match to the Z3 gauging of F4 level 1 cubed, torsor 2; the orbifold bulk is pointed of rank 9 and the gluing and defect F/R are missing |

The measured lesson is where the saving lies. Both mirror sides have identical
F and pentagon counts, so the method does not reduce verification cost. It
reduces construction cost, because the easy side is built from a
multiplicity-free parent: the parent-to-local pentagon reduction is about 130
times for A1 levels 16, 20 and 24. The method therefore trades a
multiplicity-bearing Racah computation for multiplicity-free recoupling plus a
local projection.

## Session 11 (2026-09-28): a ring-only junction-symmetry solver

Session 11 built the campaign's first method that finds a braided category from
its fusion ring alone rather than constructing it from a parent. The method,
`ring-junction-elimination` v2, takes a fusion ring and optional twists. It
fixes the gauge of each multiplicity space by its rotation and braid
eigenvalues, imposes those eigenvalues as constraints, and eliminates the
pentagon and hexagon systems exactly by sparse elimination with a bounded
Groebner backend.

The multiplicity anatomy of the proved categories set the method's limits:

- In the rank-4 multiplicity-2 controls the rotation acts trivially and the
  braid spectra are simple ({±1} or {±i}), so the junction lines are fixed up
  to phases.
- In session 07's rank-6 category, R^{33}_2 = -1 on a 2-dimensional space
  leaves a residual U(2) gauge, while R^{33}_3 has eigenvalues {omega, -omega}
  and fixes the lines.
- In the multiplicity-3 Fibonacci-neutral sector the braid eigenvalues
  {zeta_10, -zeta_10, -zeta_10} leave U(1) x U(2). The Z3 insertion splits the
  three lines but does not commute with braiding, so no simultaneous eigenbasis
  exists.

| Ring | Unknowns (raw, branch, remaining) | Result |
| --- | --- | --- |
| Rep(A4) ring, rank 4, multiplicity 2 | 138, 61, 0 | Solved blind in 0.25 s over Q(zeta_3); PROVED in 37 s; EQUIVALENT to the regenerated control by compare_matrix |
| The same ring, three-fermion crossing | 138, 61, 0 | Solved blind in 0.29 s; PROVED in 36 s; EQUIVALENT to its control |
| Fibonacci-neutral Z3 sector, rank 8, multiplicity 3 | 20,493 to 20,235 | Stopped at the implementation's partial-system gate; no solution |
| Near-group Z3+3, rank 4, multiplicity 3 | 263, 207, 66 with 1,149 residual equations | Groebner elimination over Q(sqrt 21, sqrt -3) exhausted its 2,205 s budget; unresolved, not a nonexistence result |

The demonstrated reach is rank 4 with multiplicity 2. Degenerate braid spectra
and non-commuting junction actions are what prevent a universal canonical
basis at multiplicity 3.

## Session 12 (2026-09-28): the condensation web

Session 12 built an étale-algebra finder that works from F and R rather than
from modular data. For a candidate bosonic object it solves the algebra
equations from F and R, checks an explicit separability section, and builds the
local-module F and R by splitting free modules and recoupling balanced bases.
It also added a diagonal Z2 condensed fiber product of two verified inputs. The
enumerator is a tested partial implementation, not the complete one the brief
asked for. The session regenerated seven proved seeds by method reuse, which
are re-proofs and not new categories, and proved three new children.

| Seed | Candidate objects | Witnessed algebras | Obstructed | Unresolved | Children proved |
| --- | --- | --- | --- | --- | --- |
| D(S3) | 9 | 6 | 1 | 2 | 2 |
| D^omega(A4), each twisted class | 20 | 4 | 2 | 14 | 0 |
| Vec(V4)^Z3 | 16 | 2 | 8 | 6 | 0 |
| SU(3)_6/Z3 mirror seed | 1 | 1 | 0 | 0 | 0 |
| Ising bilayer, torsor 0 | 5 | 5 | 0 | 0 | 0 |
| Rank-22 bilayer gauging, torsor 0 | 2 | 2 | 0 | 0 | 0 |

The obstructions are exact. In D(S3) the object 1+sign+std+c0 gives the unit
ideal, so no algebra exists on it; the other obstructions are unequal dual
multiplicities. The new proofs:

- **Non-abelian condensations of D(S3).** The algebras 1+std and 1+c0, each
  with a 2-dimensional summand, give rank-4 multiplicity-free children with
  27 F each. Both PROVED in about 24 s, match toric-code S and T under the
  identity permutation, and compare EQUIVALENT to each other.
- **Condensed fiber product.** Condensing 1+(sign,e) in D(S3) times the proved
  rank-4 child gives rank 8, multiplicity-free, 2,623 F. It PROVED in 35 s. Its
  modular data match D(S3) and the even scalar Z2 zests, and the braided
  comparison with D(S3) is unresolved after 120 s.

Unfinished parts are exhaustive gauge quotients for repeated summands, the A4
children, the second Ising torsor and the full crossmatch with session 08.

## Session 14 (2026-09-28): the composed pipeline from cocycle to children

Session 14 chained three new methods into one pipeline: cocycle, then twisted
double by quasi-Hopf recoupling, then exact F/R-level algebras, then complete
local-module children. It resolved every candidate object, built 21 proper
children and proved 5 of them.

| Seed | Candidate objects | Witnessed / obstructed / unresolved | Children built / proved | Max child multiplicity |
| --- | --- | --- | --- | --- |
| D(A4) | 57 | 15 / 42 / 0 | 7 / 3 | 1 |
| D^omega1(A4) | 20 | 12 / 8 / 0 | 7 / 1 | 1 |
| D^omega2(A4) | 20 | 12 / 8 / 0 | 7 / 1 | 1 |

The proved children, each identified by an exact match to the
Dijkgraaf-Pasquier-Roche S and T of a subgroup double, are:

- **From D(A4).** The children are D(C2) at rank 4 with 27 F, D(C3) at rank 9
  with 512 F, and D(V4) at rank 16 with 3,375 F.
- **From the two twisted doubles.** The children are D^omega1(C3) and
  D^omega2(C3), both at rank 9 with 512 F. The three rank-9 children compare
  pairwise DISTINCT.

The independent Lagrangian check counts module categories by subgroup: (1, 1,
1, 2, 2) for (1, C2, C3, V4, A4) untwisted and (1, 1, 0, 2, 0) for either
twist.

The pipeline works end to end, but every child is pointed, while the parents
have multiplicity 2. The measured structural lesson is that condensation moves
down, to doubles of subquotients, and lowers multiplicity. Multiplicity grows
in the opposite direction, under gauging and equivariantization. A
multiplicity search built on the condensation web must therefore run it in
reverse: start from a child and look for the gaugings that produce a
multiplicity-bearing parent.

## Session 15 (2026-09-28): defects from a parent, then gauging back

Session 15 ran the condensation web upward. For a nondegenerate braided parent
P with a full Tannakian Rep(G) and the regular algebra A = Fun(G), it splits all
free modules and recouples balanced bases. That gives three categories: the
full module category P_A, which is the G-crossed extension of the child; its
neutral component P_A^0, the child itself; and, by equivariantization, P again.
For cyclic G it implements the torsor twist F' = omega_k^{-1} F with
omega_k(g,h,l) = zeta_n^{k g floor((h+l)/n)}. It realizes the adjusted
re-gauging by stacking the cyclic cocycle double and condensing the diagonal
Rep(C_n). All fourteen emitted categories PROVED.

| Construction | Rank | Max multiplicity | F | Result |
| --- | --- | --- | --- | --- |
| Z3-crossed extension of D(V4) from D(A4) (the A4/V4 symmetry defects of the V4 toric code) | components 16, 1, 1 | 4 | 9,653 | Fusion-only PROVED for torsors 0, 1, 2 and a reversed-generator control |
| Z2-crossed extension of the A1 level-3 bilayer from the rank-22 gauging (the permutation defects) | components 16, 4 | 2 | 51,379 | Fusion-only PROVED for torsors 0, 1 |
| Reverse Z3 gauging with torsor 1 | 14 | 2 | 62,317 | PROVED; ribbon match to D^omega1(A4), identity permutation, Galois element 1 |
| Reverse Z3 gauging with torsor 2 | 14 | 2 | 62,317 | PROVED; ribbon match to D^omega2(A4), identity permutation, Galois element 1 |
| Reverse Z2 gauging with torsor 1 | 22 | 2 | 183,725 | PROVED; ribbon match to session 03's torsor 1, identity permutation, Galois element 1 |

These are the campaign's first complete symmetry-defect presentations. The
crossed interpretation rests on the stated theorem; the verifier checked the
fusion category, not the crossed coherence. The reverse gaugings are the
crossed-extension route that sessions 05 and 06 could not build directly. They
reach the twisted A4 doubles and the other bilayer torsor from their untwisted
partners by a construction that never solves a defect F-symbol from scratch.
The pairwise matrix comparisons with the targets were unresolved at the
300-second limit or not admitted, so the identifications rest on exact modular
data.

The multiplicity lesson from session 14 needs a correction. Local
condensation lowers multiplicity, but the full module category keeps the
non-local anyons, and it reaches multiplicity 4 from a multiplicity-2 parent.
The reach audit finds the required Tannakian embedding with a nontrivial child
in all three A4 doubles (Z3, extension rank 18) and in both bilayer gaugings
(Z2, extension rank 20).

## Session 13 (2026-09-28): a numerical-then-exact backend for the ring finder

Session 13 gave session 11's ring-only finder a second backend. It solves the
reduced system by damped Newton and Newton-CG at 220 digits, recognizes each
coordinate in the number field by PSLQ, and then checks every pentagon and
hexagon equation exactly. It fixed the multiplicity-3 basis with the Z3
insertion operator and left the braid matrices as unknowns.

| Ring | Unknowns | Result |
| --- | --- | --- |
| Rep(A4) ring, rank 4, multiplicity 2 | 138, 61, 3 | Two braided classes over Q(sqrt -3), each exactly checked internally; both PROVED; the pair compares DISTINCT; 0.47 s each |
| Rep(A4) x Vec(Z2) ring, rank 8, multiplicity 2 | 1,256 to 3 | Two presentations over Q(sqrt -3), each passing all 29,536 pentagon and 2,848 hexagon entries internally; not submitted |
| Near-group Z3+3, rank 4, multiplicity 3 | 263, 207, 66 | Zero accepted solutions after 56 starts in two charts and about 5,468 s; residuals stalled near 1 |
| Neutral Fib^3 Z3 sector, rank 8, multiplicity 3 | 20,493 to 20,383 | Nine starts reached residuals below 10^-185 on a 1,144-variable block, but all failed PSLQ recognition in Q(zeta_15) and were discarded; about 3,904 s |

The finder's verified reach is now rank 4 at multiplicity 2, plus exactly
checked rank-8 multiplicity-2 product branches. It is not a general
multiplicity-3 finder, and no failure here is a nonexistence result. The
near-group system probably needs Izumi's own equations in the Cuntz
parametrization, not a reduced pentagon system. For the cubic ring, the next
step is to solve and recognize the untouched 19,239 variables, not to refine
the block.

## Session 17 (2026-09-28): a family finder for near-group categories

Session 17 replaced the pentagon system of the near-group ring G + |G|, which
generic search had failed on three times, with Izumi's structural system. The
method, `izumi-fourier-elimination` v2, enumerates bicharacters and quadratic
refinements. It then applies conjugate-Fourier elimination and solves and
replays the moment equations exactly in quadratic towers.

| G | Solutions modulo Aut(G) | Field | F required |
| --- | --- | --- | --- |
| Z2 | 2 | Q(zeta_24), degree 8 | 66 |
| Z3 | 2 | Q(zeta_12, sqrt((3+sqrt 21)/6)), degree 16 | 263 |
| Z4 | 2 | Q(zeta_8, sqrt(-(1+i)/2)), degree 8 | 698 |
| Z2 x Z2 | 1 | Q(zeta_8), degree 4 | 698 |
| Z5 | at least 1 (search incomplete) | Q(zeta_5), degree 4 | 1,497 |

All retained solutions passed an exact residual replay, and the search over the
four groups of order at most 4 took 10.9 s. The counts are solutions of the
implemented system, not equivalence classes of categories. The step from a
Cuntz solution to F-symbols was not implemented, so no near-group category or
centre was emitted or proved. The comparison target for the Z3+3 centre, the G2
level 3 x A2 level 1 data, was generated independently: rank 18, multiplicity
2, 274,643 F and 82,601,046 pentagon entries, within one validate call. The
Izumi system is small in unknowns (n complex b variables) but has n^2+n moment
equations, and the complete F count grows as n^4+7n^3+n^2-6n+2.

## Session 16 (2026-09-28): defect grafting and a new torsor-1 gauging

Session 16 generalized session 15's upward route in two directions.

The first is defect grafting. It forms the equal-grade fiber product of two
crossed extensions, with the product associator, crossed braiding and diagonal
action, and then equivariantizes. The relative H^3 torsor classes add. Every
pair among the Z2 defect extensions of the A1 level-3 bilayer, the Ising
bilayer and SU(3)_4 is graftable, and the D(V4) defects graft with themselves
over Z3. None fits the verifier:

| Pair | Gauged rank, multiplicity | Gauged F | Gauged pentagon entries |
| --- | --- | --- | --- |
| Ising bilayer x Ising bilayer, Z2 | 72, 2 | 9,616,631 | 8.9 x 10^9 |
| D(V4) defects x D(V4) defects, Z3 | 94, 6 | 21,410,397 | 3.8 x 10^10 |
| A1 level-3 bilayer x Ising bilayer, Z2 | 114, 4 | 102,446,981 | 3.1 x 10^11 |

The other four pairs cost more. Even the cheapest pair is about 60 times over
the 150-million pentagon-entry target, so grafting is a correct construction
whose outputs are beyond this verifier. The measured reason is that the fiber
product multiplies ranks.

The second is the torsor twist on a new parent. From the rank-18 SU(3)_4
charge-conjugation gauging, the session built the charge-conjugation defects of
SU(3)_4 as full modules. Both torsors PROVED as fusion categories, with
components of rank 15 and 3 and 114,713 F each. Twisting to torsor 1 and
equivariantizing back gave the torsor-1 SU(3)_4/C gauging: rank 18,
multiplicity 2, 378,963 F and 1,274 R, PROVED in 1,602 s. It is the first
torsor-1 build of this gauging in the campaign. Its S and T match the
regenerated torsor-1 orbifold data exactly, and c = 32/7 mod 8.

## Session 18 (2026-09-28): near-group categories from Izumi data

Session 18 completed the near-group family method. The method,
`izumi-cuntz-family` v2, reconstructs the Cuntz endomorphism images from exact
Izumi data. It evaluates every F coordinate as a right-tree adjoint times a
left tree, and emits the complete multiplicity@v2 N/F. The junction channels of
rho x rho -> rho are labelled by the group, and the triple block has dimension
n+n^2. All seven retained Izumi solutions from session 17 became verified
categories:

| G | Solution | Rank | Max multiplicity | F | Result |
| --- | --- | --- | --- | --- | --- |
| Z2 | 0 and 1 | 3 | 2 | 66 | Both PROVED in 23 s; DISTINCT |
| Z2 x Z2 | 0 | 5 | 4 | 698 | PROVED in 32 s |
| Z3 | 0 and 1 | 4 | 3 | 263 | Both PROVED in 22 s; DISTINCT |
| Z4 | 0 and 1 | 5 | 4 | 698 | Both PROVED in 33 s; DISTINCT |

The Z3+3 near-group category had defeated generic pentagon search in sessions
05, 11 and 13. Built from its Izumi data, it verifies in 22 s. Three emissions
were refused before submission and repaired by correcting the Fourier and
junction orientation, without changing the source data.

The Z3+3 centre was decomposed exactly into 18 central simples, with 288
half-braiding equations, 324 Hom spaces and a dimension-exhaustion check. Its
exact modular data match the internally generated G2 level 3 x A2 level 1 data
under an explicit permutation with Galois element 1. The complete centre N/F/R
was not emitted: the recoupling execution hit the 2,400 s limit before writing
a candidate. The modular-data match is not a braided-equivalence certificate.

## Session 20 (2026-09-28): paradigm hunt

The user judged phases 1 and 2 to contain no new paradigm, since every method
was a known operation implemented. Session 20 was asked instead for new
physical operations. The brief defined a known closure K: quantum groups,
twisted doubles and known centres, closed under stacking, reversal, Galois
conjugation, spherical change, condensation, gauging with torsors, zesting,
condensed fiber product and minimal modular extension. Each candidate operation
needed a physical statement and an explicit attempt to reduce it to moves in K.
No new operation was established. All three candidates reduce, and each
reduction is at the level of the operation, not merely of its outputs:

- **Partial Higgsing of SU(2) level k to the binary tetrahedral group 2T.** It
  reduces to gauging the residual 2T SPT with the induced torsor k mod 24,
  under stated assumptions on the massive modes and counterterms. The code
  derives H^3(2T, U(1)) = Z/24 from quaternion arithmetic and the Gysin
  sequence of the sphere bundle, generated by the restricted c_2. It is an
  infrared reduction, not a direct condensation of SU(2)_k, whose central
  charge obstructs that stronger claim.
- **Circle compactification of a finite 2-group gauge theory.** The 2-group
  has pi_1 = A4, pi_2 = Z3, trivial action and a nonzero Postnikov class. A
  local Fourier transformation turns each vacuum into D^omega_k(A4) x D(Z3),
  with omega_k inflated from the Postnikov class, and ordinary electric
  condensation removes D(Z3). The code checked all 20,736 cocycle equations
  and the Fourier gluing identity. Both reduced outputs, D^omega1(A4) and
  D^omega2(A4), PROVED, and the comparison owner decides them DISTINCT as
  braided categories although their modular data are Galois-related.
- **Galois-partner gluing.** It reduces, whenever it is defined, to Galois
  conjugation, reversal, stacking and diagonal condensation. Fixed labels alone
  do not define it: the would-be diagonal in semion x reverse(anti-semion) is a
  fermion.

Compactification with an action twist, and the Walker-Wang defect
compactification, remain undecided rather than new.

## Session 21 (2026-09-28): TQFT flow

Run `tqft-mult-21-20260928-144526`, 16 of 16 slots, exit 0. The session tested
the user's TQFT-flow program. It glues a time direction to a topological
order, so evolution is a walk on a graph whose vertices are modular categories
and whose edges are gapped interfaces (condensations and their inverse
gaugings). It tested four guesses, with five complete N/F/R proofs, ten
research reports and one report-size implementation failure.

The edge ledger has 8 vertices and 5 distinct downward edges. D(A4) and its
C3-inflated twist both condense A = 1 + chi + chi^2 to a common rank-16 child
(global dimension 144 to 16, maximum multiplicity 2 to 1, 3,375 F). D(S3) and
its C2-SPT regauging both condense A = 1 + sgn to a common rank-9 child (36 to
9). Reversed A1 level 16 condenses A = 1 + 16 to a rank-6 child with maximum
multiplicity 2 (5,525 F).

- **G1 (fixed points): refuted in its "fixed-point resolution only" form.**
  The proved rank-6 child has N_{[4],[6]}^{[6]} = 2, and it receives the two
  parent channels 6 and 10. All three objects have trivial stabilizers. New
  multiplicity can therefore come from two parent channels merging, not only
  from resolving a fixed point. Global dimension decreased in every computed
  case. The simple-current multiplicity bound held in these cases, but its
  general form is open.
- **G2 (holonomy): open.** Explicit symmetry functors were computed with their
  channel tensorators:
  - D(S3): std <-> c0, with 2,600 transport equations.
  - Ising^2: the layer swap.
  - Fib^3: the cyclic permutation.
  - D(C3): inversion.
  - D(V4): an order-three flux permutation.

  All five are visible. No loop of invertible walls of length at most 4 was
  constructed. A condensation round trip is not automatically an
  autoequivalence: the sign-charge round trip sends the unit to 1 + sgn.
- **G3 (invisible symmetries): open.** For D(A4) and its twist, the exact
  diagonal-sign ansatz has 493 variables and nullity 13, and all 2^13
  solutions are trivialized by explicit natural isomorphisms. This does not
  exclude invisible symmetries that are not diagonal. The rank-22 and
  near-group centres were not searched.
- **G4 (flow-time compactification): open, with a smaller gauging.** The
  C2-SPT gauging of inversion on D(C3) PROVED and is DISTINCT from D(S3). Its
  transposition twists change from +-1 to +-i, so it is not an isotope. The
  gauging of Fib^3 by its cyclic permutation is still missing the sewing of the
  nonneutral defects.

Verified presentations:

| Category | Rank | Max mult | F entries | Comparison |
|---|---|---|---|---|
| D(A4) | 14 | 2 | 62,317 | none |
| Twisted D(A4) | 14 | 2 | 62,317 | none |
| Reversed A1_16 local child | 6 | 2 | 5,525 | none |
| D(S3) | 8 | 1 | 2,623 | control |
| C2-SPT regauging | 8 | 1 | 2,623 | DISTINCT from D(S3) |

All five passed their ribbon audits.

## Session 22 (2026-09-28): near-group categories G + 2|G|, incomplete

Run `tqft-mult-22-20260928-150909`, 16 of 16 slots, exit 0. The brief asked
for Izumi's m = 2n near-group system to be derived from the Cuntz relations,
checked against the controls, and then used on the open cases. The controls
were Z3+6 (two conjugate categories exist) and the excluded Z2+4, Z4+8 and
Z2xZ2+8. The open cases were Z5+10, Z6+12, Z7+14, Z8+16 and Z3xZ3+18.

The outcome is incomplete. No category was reconstructed and no exclusion was
proved. Even the Z3+6 control was not recovered, so every case, controls
included, is UNRESOLVED. The session never derived the complete Izumi
Section 10 system (the nontrivial flavour-character sectors, the Case I to III
identification and the rho^2(T) constraints). It retained:

- exact bicharacter and refinement enumeration for all nine groups;
- period-three Fourier spectra;
- trace, matrix-autocorrelation and rho^2(S_0) constraints derived from the
  Cuntz relations, with exact word checks;
- eight frontier Newton attempts at 240 digits, in which convergence of a
  selected subsystem did not imply convergence of all retained equations.

The trace and autocorrelation subsystem has exact witnesses even for the
excluded controls, so on its own it cannot decide existence. The session's
guess that a C* near-group G + 2|G| needs 3-torsion in G remains a conjecture
that these runs did not strengthen. A successor needs the full Section 10
system before it searches the frontier.

## Session 23 (2026-09-28): card drawing, deck A

Run `tqft-mult-23-20260928-152424`, 16 of 16 slots, exit 0. The user asked for
wild guessing instead of systematic enumeration. Each card was one physical
guess, the smallest case, one cheap test, and a verdict against the known
closure K. Before launch, the literature check marked three seed cards as known
or partly known:

- Hecke images are Galois conjugates (Harvey, Hu and Wu, arXiv:1912.11955).
- Galois-conjugate categories with identical centre modular data already
  exist: Z/15 Haagerup-Izumi (arXiv:2609.25185), and the Mignard-Schauenburg
  isotopes.
- Finite-field solving with lifting is already used for Haagerup-Izumi
  categories (arXiv:2609.25185).

The fourteen cards:

| Card | Verdict | Case and reason |
|---|---|---|
| Hidden Galois | reduces | D(A4): the coordinate field and the S,T field both have degree 2, so there is no gap |
| Braid-first (Tuba-Wenzl) | refuted as automatic | D(A4) has a reducible 2-dimensional braid block, sign ambiguities and a 7-dimensional block |
| Fermionic Hecke plus coset | reduces | Ising: Galois or spherical choice, reversal, extension condensation |
| Decohere and repurify | reduces | the C3-charge centralizer of D(A4) (dimension 48, Mueger centre Rep(C3)) is purified by torsor gauging |
| Square roots | refuted | rank 14 is not a square |
| Pentagon erasure repair | survives, as a computational method | see below |
| Slab sandwich, subgroup boundaries | reduces | Rep(A4) balanced with Rep(C3) gives D(C3); general Walker-Wang slabs open |
| Multiplicity entropy | refuted | the tested functional changes on the reversible D(V4) <-> D(A4) edge |
| Kondo screening of a channel | refuted | associativity coefficients 1 against 2 |
| Anyon Cooper pairing | refuted as bulk condensation | the internal Mat_2 algebra of the S3 charge is not commutative |
| Seiberg-like boundary duality | reduces | Morita duality of Vec_A4 and Rep(A4) |
| Measurement with feedforward | reduces | the regular Rep(C3) syndrome is electric condensation D(A4) -> D(V4) |
| Adams winding | refuted | psi^2(std) = 1 - sign + std is virtual |
| Reversible-collision anyons | refuted as modular | the Yang-Baxter flip has trivial monodromy |

Pentagon erasure repair erases a multiplicity block of F, rebuilds it from the
generic pentagon equations over a completely split prime, and lifts it
p-adically. On D^omega1(A4), two repaired complete presentations (62,317 F,
539 R) were reconstructed in 0.42 s and 0.53 s, lifting modulo 97^8 and
109^8. Both PROVED and both compare EQUIVALENT to their regenerated controls.
Novelty confidence is low: prior multiplicity-aware reconstruction in F-symbol
solvers would remove it. No physical construction outside K was found.

## Session 19 (2026-09-28): the centre of the Z3+3 near-group

Run `tqft-mult-19-20260928-075309`, exit 0. For Z(Z3+3) the centre chain
emitted a complete rank-18 presentation: centre maximum multiplicity 2 (the
parent has 3), 274,643 F and 1,126 R. It took a 2,408 s build using
quadratic-tower arithmetic, sparse Hom bases, cached binary projections and
central-tree contractions. The owner validation request stopped at its 3,600 s
limit with no verdict, so this presentation is emitted but not verified.
Internal ribbon checks passed. The regenerated decomposition matches the
generated S and T of G2_3 x A2_1 under the centre-to-product permutation
[0,1,2,6,15,3,17,5,8,4,16,7,9,14,10,12,11,13] with Galois element 1. That is
a modular-data match, not a proved braided equivalence.

The rank-10 centres of the two Z2+2 solutions stopped before Hom and F assembly.
The last profile spent 3,480 s solving half-braidings. The rank-28 Z(Z4+4)
parent regeneration timed out. No timeout here establishes nonexistence.

## Session 24 (2026-09-28): an exact string-net for the Z3+3 near-group

Run `tqft-mult-24-20260928-152628`, 6 of 8 slots, exit 0. This was the first
line-2 session: exactly solvable models for the high-multiplicity outputs, with
no exact diagonalization and only exact arithmetic. It was allowed to give up
and did not need to. It built a generalized Levin-Wen string-net with vertex
multiplicity labels from the session-18 F of Z3+3. The reconstructed parent
received an independent PROVED N/F receipt. The lattice checks below are exact
research checks retained by the session, not owner certification.

- **Sizes.** On the theta graph (2 vertices, 3 edges, 1 plaquette) on the
  torus, the vertex-admissible space has dimension 27 with both multiplicity
  indices (a padded register has dimension 576, and the two vertex projectors
  of rank 63 have a common image of 27). The tube algebra has dimension 51 and
  its centre has dimension 18.
- **Plaquette algebra.** All 16 loop-fusion identities
  B^s B^t = sum_u N_st^u B^u hold with zero residual (11,664 scalar entries),
  and B^2 = B holds on 729 entries. The arithmetic has degree 8 for plaquettes
  and degree 24 for splitting the excitations.
- **Torus ground space.** trace(B) = rank(B) = 18, equal to the tube-centre
  dimension (the Turaev-Viro invariant of the 3-torus under the stated
  correspondence).
- **Excitations.** There are 18 primitive central idempotents, checked
  through 324 orthogonality products, 288 half-braiding equations and 324
  Schur checks. Their dimensions and twists (exponents over 21) are: dimension
  1 three times (0, 7, 7); d nine times (3, 6, 10, 10, 12, 13, 13, 19, 19);
  1+d three times (0, 7, 7); and 2+d three times (0, 0, 14), where
  d = (3 + sqrt(21))/2. Exact S-unitarity, S^2 = C, (S T^-1)^3 = C and both
  Gauss sums pass.
- **Hamiltonian.** A positive metric on tube states, 2,916 detailed-balance
  entries and all projector commutators are checked. The gap is 1 from the
  projector identities alone.

The rank 18 and the 21st-root twists agree with session 19's independently
emitted centre. The second target, an exactly solvable condensation wall, was
not reached. By the session's own assessment, Levin-Wen models,
multiplicity-labelled string-nets and tube algebras are established. What it
adds is an explicit exact model and certificate for a multiplicity-3 near-group,
not a new phase.

## Session 25 (2026-09-28): card drawing, deck B, inside a multiplicity space

Run `tqft-mult-25-20260928-155955`, 16 of 16 slots, exit 0. The cards treated
the m-dimensional junction space as a physical degree of freedom. No new method
was established. Here SURVIVES means unresolved after a nontrivial test.

| Card | Verdict | Case and reason |
|---|---|---|
| Full junction rotations | reduces | C3+3, m = 3: the unrestricted clock-and-shift commutant is scalar in the canonical chart |
| Multiplicity torsion | reduces | electric 1+3 in D(A4): one algebra class, local modules D(C3) |
| Majorana shadow | reduces conditionally | A4 doubles have no invertible fermion; a coherent bosonic return is gauging |
| Semisimplification | reduces | level-3 sl3 tilting modules; the negligible quotient is a quantum-group construction |
| Multiplicity TQFT | survives, unresolved | C3+2 control: junction R has eigenvalues +-i, but the four-dimensional block leaks with rank 2 |
| Junction measurement | reduces | the symmetric multiplication direction completes to condensation; an arbitrary vector gives no coherent algebra |
| Parity colouring | reduces conditionally | one odd path in Rep(A4) gives 12 parity violations; coherence needs gauging |
| Logarithmic trace surgery | survives, unresolved | nondegenerate residue pairing, but no fusion completion |
| Multi-edge RSOS | survives, unresolved | local Yang-Baxter test passes only as a standard Baxterization control |
| CM ideal pinning | reduces | a nonprincipal ideal of Z[sqrt(-5)] becomes an ordinary basis change over C |
| Sewing-sector extraction | survives, unresolved | rank-3 projector in a seven-dimensional block; on Aff(F8) (m = 6) adjacent projectors fail to commute by -1/18 |
| Oriented-path flux | reduces | an invariant pointed bicharacter followed by C3 equivariantization |

Two complete degenerate (non-modular) rank-4 braided presentations (123 F,
15 R) PROVED and compare DISTINCT. They are not modular, and their global
identity was not computed.

### Prior-art check for sessions 19 and 24

A web search after session 24 (only a few queries, not a full review) scopes
the claim. The anyon content is known. Z3+3 is the category of modules of
A = 1 + X in G2 level 3 (the conformal embedding G2_3 in E6_1), so
Z(Z3+3) = G2_3 x E6_1^rev, whose modular data equal those of G2_3 x A2_1. This
matches session 19. Evans and Gannon computed near-group doubles
(arXiv:1208.1500), and arXiv:2308.10673 uses the embedding. The twists agree:
the 7-dimensional representation of G2_3 has h = 2/7 = 6/21 and the adjoint
has h = 4/7 = 12/21. String-nets with vertex multiplicity spaces and
tube-algebra excitation theory are also established (Lin, Levin and Burnell;
Christian, Green, Huston and Penneys, JHEP 09 (2023) 055; arXiv:2405.17379;
arXiv:2608.05071).

No explicit worked lattice model was found for any near-group with m >= 2, and
none built from exact multiplicity F with exact certification. Hahn and Wolf's
generalization is multiplicity-free. A priority claim still needs three
further checks: the explicit half-E6 F-symbols of Hagge and Hong, the Anyonica
database, and extended-string-net examples.

## Session 26 (2026-09-28): card drawing, deck C, TQFT data as a code

Run `tqft-mult-26-20260928-160319`, 16 of 16 slots, exit 0. The deck treated
the pentagon and hexagon equations as an error-correcting code whose codewords
are categories. It drew eleven cards and established no new method.

- **Crossover.** Splice F from two categories on one fusion ring, then repair.
  The tested repair returns to the recipient, so it reduces to the identity.
- **Code distance.** Survives with the minimum unresolved. Erasures were
  recovered for S3 and A4 (4 and 12 coordinates), but only calibration bounds
  were obtained.
- **Braiding-only decoding.** Survives, unresolved. On A4 at multiplicity 2,
  an R-preserving gauge changes 540 F entries, so uniqueness after full gauge
  fixing is open.
- **Reduces:** syndrome walk (a fixed complement pins one basin),
  potential-data decoding (on the ring rho^2 = 1 + 2 rho, all eight sign
  choices fail the trace gate), compression, neighbour learning, invariant
  hashing (standard braid invariants), evolutionary mutation (uniform
  arithmetic mutation is Galois conjugation) and active queries.
- **Belief-propagation repair.** Survives as scoped repair. It rebuilt four
  blocks (16 coordinates) of D^omega1(A4), including a nonidentity electric
  block. Emission took 0.81 s and verification 80.7 s, and the result PROVED.

Five complete presentations PROVED: three A4 controls and two decoded outputs.
Both decoded outputs are EQUIVALENT to omega1, DISTINCT from the untwisted and
omega2 controls, and EQUIVALENT to each other. The observed recombination is
therefore projection onto the recipient, not a torsor or zesting jump. A
diagnostic correction: the nontrivial A4 twists needed relabelling to share a
ring with the untwisted control, so no three-parent splice was assumed.

## Session 28 (2026-09-28): card drawing, deck D, islands and laws

Run `tqft-mult-28-20260928-162533`, 16 of 16 slots, exit 0. The brief stated
the lesson of about 40 earlier cards: the known closure K is closed under
composition and under every gapped operation tried. A card could survive only
by reaching an island (a category outside the quantum-group and group closure)
through a new mechanism, or by stating a new, testable law on fusion
multiplicity. No island mechanism survived. One law survives provisionally.

- **Quadratic budget: survives provisionally.** With M the maximum fusion
  multiplicity, r the rank and D the global Frobenius-Perron dimension, the
  guess is M^2 + M <= D - r + 2. There is no counterexample on the tested
  controls, which include the channel-merging and fixed-point cases, five
  torsor doubles, three resolved A1 local rings and freshly proved
  presentations: 24 audit rows with repeats. On near-group rings G + m it is
  equivalent to m <= 2|G|. Z3+6 satisfies it with the exact gap
  12 sqrt(3) - 20 > 0. Neither its truth nor its novelty is established.
- **Known route:** grafting (a binary electric-magnetic graft gives double
  semion, the known C2 cocycle torsor; complete presentation PROVED); boundary
  spectroscopy (C3+3 tube twists select G2_3 times a pointed rank-3 factor
  among 26 tested matches, an inverse modular match); island orbifolds
  (Grossman-Izumi-Snyder); Fourier-port bootstrap (needs Izumi's equations);
  channel-merging identity (induction and Frobenius reciprocity).
- **Refuted:** Pell ferry (Galois conjugation preserves N), Hecke spin pump
  (cubing C3 twists destroys modularity), dimension passport (C4+4 and V4+4
  differ in exponent), thermal-Hall compass (trivial anomaly on both sides),
  collision-rank rigidity (Rep(H27)), rank crowding (C2+2 has M^2 = 4 > r = 3).

The C3+3 category and its complex conjugate each PROVED as complete N/F and
compare DISTINCT as fusion categories.

A literature check after the session found that Evans-Gannon and Izumi prove
m = |G| - 1 or |G| divides m, and that exact answers are known for C1, C2 and
C3 (Ostrik, Larson) and for elementary abelian 2-groups (Schopieray,
arXiv:2208.07319). Ostrik's lecture notes state that finiteness of near-group
examples for a fixed group is open. The near-group case of the law would
therefore bound an open quantity; it is a conjecture, not a result. Izumi's
Theorem 12.17 (twisted crossed products giving m = 2^s |G/H|) is the natural
place to look for a counterexample with s >= 2.

## Session 27 (2026-09-28): are near-group centres Lie-theoretic?

Run `tqft-mult-27-20260928-160505`, 9 of 10 slots, exit 0. Session 19 matched
Z(Z3+3) with G2_3 x A2_1 by modular data. This session tested the guess that
Z(Z_n + n) is a Lie-theoretic modular category times a pointed Z_n factor. It
generated the near-groups with the session 18 Izumi generator and computed the
centres through the session 24 tube algebra. The counts below are positive
Izumi-source orbits under Aut(Z_n), not categorical equivalence classes.

| n | Source orbits | Centre rank | Rotation order | Verdict |
|---|---|---|---|---|
| 2 | 2 | 10 | 12 | unresolved (the lead is a condensation of SU(2)_10 x Spin(5)_1^rev by 1 + (10, vector), not a direct product) |
| 3 | 2 | 18 | 21 | unresolved reproduction of the G2_3 x A2_1 lead |
| 4 | 2 | 28 | 32 | no match in the searched range |
| 5 | 3 | 40 each | 15, 45, 45 | no match in the searched range |

For n = 4, both computed pointed sectors have radical {0, 2}. Given the source
premises, that obstructs any modular rank-4 pointed direct factor. For n = 5
the pointed sectors are nondegenerate, with central charges 0, 4 and 4 mod 8.

The sieve covered types A1 to A8, B2 to B8, C2 to C8, D4 to D8, E6 to E8, F4
and G2 at levels 1 to 32. It included every rank-compatible product with the
required pointed factor and all independent Galois dimension images, over
1,024 family-level screens. The remaining rank-7 and rank-8 products fail exact
dimension conditions. That is an exclusion by necessary invariants, not a full
S,T comparison and not a nonexistence proof.

The full centre S,T stayed unresolved: a name-shadowing bug hit the control
slot, and the corrected runs failed the primitive-projector count check. For
n = 3, generated Weyl data pass the extension and dimension tests for
A = 1 + V(1,1) in G2_3: dim A = d + 2, local modules of dimension 3, and
c(G2_3) = c(E6_1) = 6. The guess in its literal pointed-product form is
disfavoured for n >= 4. Condensation-based Lie constructions remain open.

## Session 29 (2026-09-28): exact string-nets for Z2+2 and Z4+4, and a wall

Run `tqft-mult-29-20260928-165219`, 8 of 8 slots, exit 0. This was the second
moderate line-2 trial. Everything was exact, with no diagonalization and no
numerical spectra. The results are checks passed in untrusted research code,
not independent acceptance.

- **Z2+2 (half E6, multiplicity 2): complete.**
  - Sizes: 14 admissible theta states and a tube algebra of dimension 24.
  - Plaquette algebra: 1,764 entry identities; B^2 = B on 196 entries;
    trace B = 10 = dim Z(Tube).
  - Excitations: 10 primitive central idempotents, 90 half-braiding equations,
    exact S-unitarity, and both Gauss sums equal to 6 + 2 sqrt(3).
  - Gap 1 on the theta patch.
  - With d = 1 + sqrt(3) and twists exp(2 pi i k/12), the anyons are:
    dimension 1 twice (k = 0, 6); d five times (3, 4, 7, 7, 10); 1 + d twice
    (0, 6); and 2 + d once (0).
  - These match the reverse of the diagonal-Z2 condensation of
    SU(2)_10 x Spin(5)_1^rev. That is a Lie-theoretic relation at the level of
    dimensions and twists, not a proved equivalence.
- **Restriction wall between the Z3+3 string-net and D(Z3): partial.**
  - The bulk theta spaces have dimensions 27 and 9, and the open mixed patch
    has 63 admissible states.
  - Mixed checks: 999 pentagon entries, 81 unitarity entries and 2,304
    vertex-commutation checks.
  - The defect tube has dimension 12, with 12 primitive wall excitations,
    matching the bimodule count 4 x 3. Their dimensions are 1 (nine times) and
    (3 + sqrt(21))/2 (three times).
  - Vacuum tunnelling sends A_g and B_g to (g, g) and C_{g,h} to
    (g, h) + (h, g). The nine anyons that contain only X have no channel.
  - The session gave up on the closed wall plaquette operators: the wall
    plaquettes, the overlapping commutators and the wall gap were not reached.
    That is not a nonexistence result.
- **Z4+4 (multiplicity 4): partial.**
  - Sizes: 44 admissible theta states and a tube algebra of dimension 88.
  - 48,400 plaquette entry identities; B^2 = B on 1,936 entries.
  - trace B = 28, matching the rank of the centre from session 27.
  - Gap 1.
  - The anyon idempotents and ribbon data were not reached.

Together with session 24, the campaign now has exact multiplicity string-nets at
m = 2, 3 and 4. Multiplicity-aware Levin-Wen models, tube algebras and
bimodule walls are established theory. What is new is the explicit exact
instances.

## Session 30 (2026-09-28): stress test of the multiplicity budget conjecture

Run `tqft-mult-30-20260928-170255`, 12 of 12 slots, exit 0. The session tested
the session-28 law M^2 + M <= D - r + 2 (M the maximum fusion multiplicity, D
the global Frobenius-Perron dimension, r the rank). It found no categorical
counterexample. The conjecture remains unresolved.

- **Known families.** 302 parameter cases passed; overlapping families are not
  deduplicated. The format is count and minimum slack D - r + 2 - M^2 - M.
  Pointed members give slack 0, because the law is an equality exactly for
  pointed categories (M = 1 and D = r).

  | Family | Cases | Minimum slack |
  |---|---|---|
  | SU(2)_k | 60 | 0 |
  | SU(3)_k | 20 | 0 |
  | SU(4)_k | 8 | 0 |
  | Sp(4)_k | 10 | 1 |
  | G2_k | 10 | (1 + sqrt(5))/2 |
  | Rep(dihedral) | 58 | 3 |
  | Rep(generalized dihedral) | 25 | 0 |
  | Rep(prime Frobenius) | 18 | 3 |
  | Rep(AGL(1,q)) | 18 | 0 |
  | Rep(extraspecial) | 12 | 3 |
  | Rep(symmetric) | 7 | 0 |
  | Rep(alternating) | 5 | 0 |
  | Rep(SL(2,q)), Rep(PSL(2,q)), q = 2, 3, 4, 5, 7 | 5 each | 3 |
  | Drinfeld doubles | 11 | 0 (non-pointed minimum 28) |
  | Tambara-Yamagami | 25 | 0 (non-pointed minimum 1) |
  | Classified near-groups | 5 | 12 sqrt(3) - 20 |

  GAP was unavailable, so the group characters came from generated class
  algebras.
- **Known criteria do not imply it.** The code re-derived law <=> m <= 2n on
  near-group rings; at m = 2n the slack decreases towards 3/4 as n grows. For
  n >= 2, every ring with k >= 3 passes the implemented formal-codegree,
  divisibility, d-number and pseudo-unitary tests, unitary Schur positivity,
  and Frobenius-Schur/Cauchy prime compatibility. That is 3,780 rings over 30
  groups. After the known classifications, 24 group families remain open, and
  Schopieray's C7 levels m = 42, 70, 672, 10710 and 49210 survive. The
  conjecture predicts all of these are not categorifiable. The full
  Frobenius-Schur indicators and Schopieray's arithmetic eliminations were not
  reproduced.
- **Proof status.** The session re-derived the reduction to a single dominant
  self-dual rho with maximal triple (rho, rho, rho). For generalized
  near-groups it derived the slack t(d^2 - 1) + 2 - M^2 - M, which gives the law
  whenever t >= 2; 90 generalized tensor rings and 144 G-quadratic rings pass.
  Under pseudo-unitarity, moments of the centre recover k <= 1 for n = 1, 2 but
  give no bound for n >= 3. All five C7 targets admit positive two-moment
  root-of-unity measures, so moments alone cannot exclude them. The full law
  remains open.

## Session 31 (2026-09-28): card drawing, deck E, laws

Run `tqft-mult-31-20260928-174926`, 16 of 16 slots, exit 0. Each card was a
conjectural law. The corpus had 66 regenerated rings, 56 of them eligible for
braiding, which is only partial campaign coverage. Here m = N_XX^X, g is the
number of invertibles, and slack is the right side minus the left side.

- **Survives: the braided dimension gap.** For a self-dual simple X with
  m >= 2 in a braided fusion category, d_X >= m + 1.
  - Frobenius reciprocity alone gives only d_X >= m. The fusion-only Z3+6
    near-group, with d = 3 + 2 sqrt(3) < 7, shows that braiding is needed.
  - Writing X^2 = sum_{u in H} u + m X + sum_Y n_Y Y with h = |H| and
    R = sum_Y n_Y d_Y, the condition is equivalent to h + R >= m + 1.
    Only non-integral m < d < m + 1 with h <= m and R < m + 1 - h can
    violate it.
  - Cases where the non-invertibles share one dimension reduce to braided
    near-groups, which Thornton and Siehler have classified. The possible new
    content is non-homogeneous rank >= 4.
  - An expanded scan of 136 self-channels, 119 of them non-integral, found no
    failure. Slack 0 occurs for Rep(A4), the SU(3)_3 adjoint and dimension-3
    labels in three A4 torsor doubles. The smallest positive slack is
    delta = sin(5 pi/14)/sin(pi/14) - 3 (the SU(3)_4 adjoint and the SU(2)_12
    local [4]). A side conjecture, non-integral d >= m + 2, also survives with
    minimum slack delta - 1.
  - The literature check drew only on the model's own knowledge.
- **Refuted, each with a counterexample:**
  - m <= g: the SU(2)_12 local category.
  - |n_+ - n_-| <= 1 (normalized braiding imbalance): Rep(A5).
  - M(Z(C)) <= M(C): Vec_A4 -> D(A4).
  - M(Z(C)) >= M(C): C3+3 -> Z(C3+3).
  - M_child <= M_parent: the SU(2)_16 condensation.
  - m <= the degree of Q(d_X): Rep(A4).
  - M <= phi(ord T): D(A4) x D(A4).
- **Proved at ring level:** the free-orbit induction bound
  N_child = sum_h N_ab^{hc} <= |H| M_parent, and the transitive-orbit identity
  d^2 = h + K d with D = g + (g/h) d^2.
- **Not new:** (R^{XX}_c)^2 = (theta_c/theta_X^2) I (Turaev ribbon balancing),
  and |nu_3(X)| <= dim Hom(1, X^3) (Ng-Schauenburg).

## Session 32 (2026-09-28): the half-E6 multiplicity-qubit model in closed form

Run `tqft-mult-32-20260928-202032`, 8 of 8 slots, exit 0. This was the third
moderate line-2 trial, exact only. The user asked for a beautiful, simple
exact model with genuine fusion multiplicity.

- **Closed-form F.** The session gauge-fixed the Z2+2 (half E6) F-symbols to a
  compact table with 18 distinct values, down from 20. The table lies over
  Q(t, i), where t = sqrt(1 + sqrt(3)) (degree 8); smaller fields are
  unproved. Pentagon (872 entries) and unitarity (41 blocks) were replayed
  exactly. The complete N/F PROVED independently (`verification/0001`); its
  identity was not computed. In the notation below, d = 1 + sqrt(3),
  r = 1/d, u = 1/t, a = (1 - i)(1 - i sqrt(3))/4, q = (1 + i)/2 and
  b = -u conj(a).
  - The nontrivial blocks are F^{gXg}_X = F^{XgX}_g = -1,
    F^{gXX}_X = diag(1, -1), F^{XgX}_X = [[0, i], [-i, 0]],
    F^{XXg}_X = [[0, 1], [1, 0]], F^{XXX}_1 = a [[1, 1], [-i, i]],
    F^{XXX}_g = a [[1, 1], [i, -i]], and a 6 x 6 block F^{XXX}_X.
- **The model.** On the honeycomb, every edge is a qutrit {1, g, X}, and every
  vertex where three X edges meet carries a multiplicity qubit.
  H = - sum_v A_v - sum_p B_p with B_p = (I + B_p^g + d B_p^X)/D and
  D = 6 + 2 sqrt(3).
  - The 1, g sector acts like a toric code.
  - X loops genuinely mix the multiplicity qubit.
  - One hexagon with all external colours has 11,232 admissible states and
    359,200 nonzero B entries.
- **Patch certificates.**
  - Six vertices: 9 loop identities.
  - Two adjacent hexagons (192 states): idempotence and commutation on 36,864
    entries each, and 20 vertex-face pairs.
  - The joint projector sectors have dimensions 2, 18, 18 and 154, giving a
    face-penalty gap of 1 without diagonalization.
- **Ribbon operators.** Crossing tensors come from tube projectors (p_d = P_9
  and p_{1+d} = ((1 + d)/d)(1 - E_g) P_6). There are 480 local pull-through
  entries, and the twists i and -1 are reproduced exactly. Full endpoint
  creation and multi-face commutators were not reached.
- **Multiplicity-filter wall.** Two closed hexagons next to the wall (45
  states) pass idempotence and mixed commutation (2,025 entries each), with
  sectors 1, 2, 14 and 28 and gap 1. The three-face wall-bulk certificate was
  not reached.

The session gave up on the remaining ribbon and wall certificates and on a
smaller field at the slot limit. By its own assessment, multiplicity Levin-Wen
models, the Hagge-Hong half-E6 F-symbols and ribbon operators are known. What
is new is the derived compact gauge and the explicit exact patch calculations.

## Session 33 (2026-09-28): proof attempt on the near-group core of MB

Run `tqft-mult-33-20260928-224717`, 12 of 16 slots, exit 0. The brief asked for
an exclusion of any single near-group ring R(G, kn) with k >= 3, starting with
R(Z4, 12) and R(Z5, 15). No category was constructed and no target was
decided at the owner boundary.

- **Proposed exclusion of R(C5, 15), pseudo-unitary case.** Here
  d = (15 + 7 sqrt5)/2, D = 10 + 15 d and Norm(D) = 1225 = 5^2 7^2. The
  proposed argument:
  1. Induction to the centre, quadratic Galois symmetry and integrality force
     the central dimension inventory 5[1] + 5[1+3d] + 10[2+3d], so all five
     invertibles lift centrally.
  2. A symmetric central C5 would de-equivariantize to a simple of dimension
     d/5, whose norm -1/5 is not an integer.
  3. Otherwise, after factoring off the nondegenerate pointed C5, 20 twists
     remain. The first two Frobenius-Schur indicator identities force
     (R1, R2) to be one of (-15, 13), (-15, -1), (6, -22), (6, -8).
  4. By the Cauchy theorem, twist orders involve only the primes 5 and 7. For
     such orders the normalized trace mu(e)/phi(e) is at least -1/4, so each
     rational moment of 20 roots is at least -5. That contradicts every pair.

  Two separately written exact implementations replayed the arithmetic, and
  the main workflow re-checked the norms and the -1/4 bound. The categorical
  steps (the central inventory, the "Galois vacuum", the descent) have not
  been reviewed. The session called this a proposal, not a theorem. It was
  sent to the audit in session 35.
- **Other targets.**
  - R(C4, 12) reduces conditionally to two rank-four based rings with
    h^2 = 1 and hX = Xh = Y, where X^2 = 1 + 3X + 3Y or h + 3X + 3Y.
  - For R(C6, 18), 146 central dimension inventories survive.
  - For R(C7, 42), R(C7, 70) and R(C3 x C3, 27), only the necessary
    dimension types were generated. For R(C7, 42) an integral two-moment
    relaxation also has a witness.

  All of these are UNRESOLVED.
- **General lemma.** A rational sum of r roots of unity whose orders have
  prime support in P is at least r min(0, min over S of (-1)^|S| / prod over
  p in S of (p - 1)), where S ranges over subsets of P.

Evidence: `method-experiments/obstruction-adversarial-replay/v0001/experiments/0003`.

## Session 34 (2026-09-28): proof attempt on the braided dimension gap

Run `tqft-mult-34-20260928-224720`, 12 of 12 slots, exit 0 (one
implementation failure, repaired and rerun). BG remains open. No
counterexample was found.

- **Braid-trace bound.** Suppose a ribbon fusion category has categorical
  dimensions equal to its FP dimensions, for example the canonical ribbon
  structure of a pseudo-unitary braided category. Let X != 1 be self-dual
  with m = N_XX^X >= 2, and let s = m_+ - m_- be the signature of c_{X,X} on
  Hom(X, X (x) X). Then d_X >= m + ||s| - 1|.
  - Proof: take the trace of c_{X,X} channel by channel,
    theta_X d_X = s rho d_X + E with rho^2 = theta_X^{-1}. Every other channel
    eigenvalue has modulus 1, so |E| <= d_X (d_X - m).
  - The main workflow checked the proof.
  - Corollaries:
    - BG holds whenever m is even.
    - A scalar self-channel braid gives d_X >= 2m - 1.
    - |s| >= 3 gives d_X >= m + 2.
    - A pseudo-unitary counterexample needs odd m >= 3 and |s| = 1.
  - Rep(A4) attains the bound (m = 2, s = 0, d = 3).
  - A Fibonacci/Galois control shows that the positivity hypothesis cannot
    be dropped by relabelling dimensions.
- **Small-rank census.** For generated rank <= 6 and m = 2..5, two
  independently organized exact enumerations agree on 78 necessary
  generator graphs. They give 27 marked commutative based-ring cases with
  h + R_X < m + 1. All 27 are excluded as braided, but the exclusions rest on
  cited theorems:
  - 16 near-groups, by Thornton;
  - seven with a non-abelian FP splitting field;
  - four by a central C2 quotient to a forbidden near-group.

  These are proposer-level calculations, not owner-certified proofs.
- **Side question.** Whether d_X >= m + 2 for non-integral d_X remains
  unresolved. It holds when |s| >= 3.

Evidence: `method-experiments/braided-gap-final-proof-audit/v0001/experiments/0001`.

## Session 35 (2026-09-28): adversarial audit of the proposed C5 exclusion

Run `tqft-mult-35-20260928-231334`, 12 of 12 slots, exit 0. The brief asked
the session to refute session 33's pseudo-unitary exclusion of R(C5, 15),
first by running the same chain on near-group rings known to be
categorified. The verdict is "repaired conditional outline". The exclusion
stays UNRESOLVED; it is neither confirmed nor refuted.

- **Controls.** The chain, written as a function of (G, m), excludes no known
  category. The table below lists each ring with the chain's output.

  | Ring | Known status | Chain output |
  |---|---|---|
  | R(C3, 6) | exists, unitary (Izumi Thm 10.19) | not excluded; 14 inventories |
  | R(C5, 5) | exists (m = n family) | not excluded; a moment witness |
  | R(C4, 4) | exists (m = n family) | degenerate branches remain |
  | R(C3, 3) | exists (m = n family) | not excluded; a moment witness |
  | R(C2, 2) | exists (unitary half-E6) | a fermionic branch remains |
  | Tambara-Yamagami | exists (m = 0) | argument does not apply |
  | R(C3, 9), R(C3, 12) | excluded by Larson | not excluded; the chain is weaker |

  One tempting generalization is wrong. Replacing "symmetric" by "Tannakian"
  for every group would falsely exclude the unitary R(C2, 2). For C5 there is
  no such problem, because a symmetric pointed category of odd order is
  Tannakian.
- **Steps.**
  1. The argument forces the mixed part of the central inventory. The pure
     part is one of 100[d], 51[d] + [7d] or 2[d] + 2[7d]. The session
     recomputed the induction as F(I(rho)) = 15 sum_g g + 235 rho.
  2. The symmetric branch survives for C5.
  3. The twist of the neutral A-object needs the Galois-vacuum and anisotropy
     argument; neutrality alone does not fix it. Freeness of the pointed
     factor selects 100[d]. All four metrics and both indicator signs
     reproduce the four (R1, R2) pairs.
  4. The trace bound was checked independently. The possible normalized
     traces are 1, -1/4, -1/6, 1/24 and 0. Since Norm(D^2) = 5^4 7^4, the
     prime 2 cannot enter.
- **What is missing.** The primary-text theorem locators and hypotheses were
  not verified. These are the induced unit and formal codegrees, the Galois
  action on T, the indicator formulas, descent, the spherical Cauchy
  theorem, and the scope of Schopieray's results.
- **Other targets.**
  - R(C4, 12) keeps degenerate and super pointed branches. A bosonic C2
    descent has a simple of dimension e = d/2 = 3 + sqrt10 with
    e^2 = 1 + 6e. That is only the minimal polynomial of a dimension, not a
    rank-two fusion rule, so Ostrik's rank-2 theorem does not apply.
  - R(C6, 18) allows 2 or 6 central invertibles.

Evidence: `method-experiments/c5-adversarial-audit/v0001/experiments/0001`
and `method-experiments/near-group-chain-controls`.

## Session 36 (2026-09-29): the braided gap for odd m

Run `tqft-mult-36-20260928-234607`, 10 of 12 slots, exit 0. The brief
targeted the sector that session 34 left open for pseudo-unitary categories
(odd m, |s| = 1), then non-pseudo-unitary and non-pivotal categories. BG
remains UNRESOLVED.

- **m = 3 with trivial twist.** In a ribbon fusion category whose categorical
  dimensions are its FP dimensions, a self-dual X with m = 3 and
  theta_X = 1 has d_X >= 4. This is a proposer-level argument that the main
  workflow did not re-derive:
  - 3 < d < 4 forces s = 1 and a residual trace of zero.
  - Then h >= 3 makes <X> symmetric, and h = 2 contradicts the central C2
    descent.
  - Finally h = 1 needs two residual simples of dimension sqrt2. That
    forces d^4 - 6d^3 + 7d^2 + 6d - 7 = 0, whose Galois group D4 is not
    abelian, contradicting cyclotomicity.
- **Galois extension of the braid-trace bound.** Apply a field automorphism
  sigma to the trace identity. Conjugated dimensions are characters of the
  fusion ring, so |sigma(q_Z)| <= d_Z, and conjugated twists are still roots
  of unity. Hence
  d_X (d_X - m) >= |sigma(q_X)| |sigma(theta_X) - s sigma(rho)|.
  If some conjugate of the categorical dimension q_X of X has modulus d_X,
  the parity bound follows. Only X needs this; the whole category need not
  be pseudo-unitary. The main workflow checked this argument. A universal
  shortcut through a positive Galois conjugate fails: Fibonacci x Yang-Lee
  has no pseudo-unitary Galois conjugate, though it is not a BG
  counterexample.
- **Controls.**
  - Rep(A4) and the SU(3)_3 adjoint attain equality (m = 2, s = 0).
  - The SU(3)_4 and SU(3)_5 adjoints are strict.
  - Rep(F_q x| F_q^*) has m = q - 2, d = q - 1 and s = 1 for odd q, so the
    remaining sector (odd m, |s| = 1) contains categories with equality.
  - The Haagerup centre object x6 has m = 1 and is outside the hypothesis.

  These controls also showed that the suggested tighter bound
  |E| <= R + h - |A| fails on Rep(A4); the correct form is |E| <= R + |A|.
- **Remaining.** Other twists at m = 3, odd m >= 5, and non-pseudo-unitary or
  non-pivotal categories in general.

Evidence: `method-experiments/braided-gap-odd-final-ledger/v0001/experiments/0001`.

## Session 37 (2026-09-29): a conditional family exclusion for near-groups

Run `tqft-mult-37-20260928-234608`, 12 of 12 slots, exit 0 (one report hit
the size guard). The brief asked for the session-33 chain as a function of
(p, k) on R(C_p, kp) for primes p <= 50 and 3 <= k <= 12, and for work on
R(C4, 12) and R(C6, 18). Every fresh verdict is UNRESOLVED until the cited
premises are checked against primary texts.

- **Norm.** Norm(D) = p^2 (p k^2 + 4). The main workflow checked this at
  (5, 3), giving 1225, and at (4, 3), giving 640.
- **Proposed theorem (odd k).** Let p be an odd prime and k odd, and let C be
  pseudo-unitary with ring R(C_p, kp). If all p invertibles lift to Z(C),
  then k = 1. The argument:
  1. A symmetric central C_p is Tannakian and descends to a simple of
     dimension d/p, which is not an algebraic integer. Otherwise C_p is
     nondegenerate and factors off.
  2. In the centralizer, the rational root moments are
     R1 = -k^2/2 - (k/2) chi(-t) sqrt(eps (pk^2+4)) and
     R2 = -k^2/2 + ((2 nu2 - k)/2) chi(-2t) sqrt(eps (pk^2+4)).
  3. Norm(D) is odd, so by the Cauchy theorem the twist exponent is odd, and
     squaring is a Galois automorphism. Hence R2 = sigma_2(R1).
  4. Comparing radical coefficients gives nu2(rho) = k. Self-duality makes
     nu2 = +-1, so k = 1.

  The main workflow checked the parity step, which is unavailable at
  k = 2. The theorem needs no braiding on C.
- **Central lifting.** A restriction/adjunction lemma removes central simples
  whose forgetful image is pointed. With the finite type and Gram
  computation, this forces central lifting for every odd prime p <= 47 and
  odd k in 3..11. That gives 65 conditional exclusions for p >= 5; the
  C3 cases were already known. No uniform lifting proof beyond the grid was
  found, and even k (65 cases for p >= 5) stays UNRESOLVED.
- **Controls.** All 30 prime controls at k = 1, 2 survive. For k = 1 the
  argument gives nu2 = +1. At k = 2 the odd-exponent step is unavailable, for
  example for R(C3, 6).
- **R(C4, 12), conditional exclusion.** Here D = 80 + 24 sqrt10 and
  Norm(D) = 640. After removing the bosonic and nondegenerate branches, the
  remaining pointed forms force moments among -8, -12, -16 and -18 times
  sqrt10. The bound |Tr_norm(sqrt10 xi)| <= 5/4 then needs at least 64 roots,
  but only 62 are available. The arithmetic was replayed independently, and
  R(C4, 4) survives the same chain.
- **R(C6, 18), pruning.** Norm(D) = 2088. The inventories are pruned
  146 -> 79 -> 55 -> 42, and the full-C6 branch is conditionally excluded
  (168 roots needed, 147 available). What remains is a central-fermion C2
  branch.

- **Premise audit (main workflow).** The four cited theorems were read in
  primary texts and state what the arguments use: Ostrik 1309.4822 Thm 2.13
  (induced unit), Ng-Schauenburg math/0601012 Thm 4.1 and Thm 5.5
  (indicators, FS exponent), Dong-Lin-Ng 1201.6644 Prop 4.7 (Galois action
  on twists; the centre has anomaly 1) and Bruillard-Ng-Rowell-Wang
  1310.7050 (Cauchy). The derivations built on them remain unrefereed.

Evidence: `method-experiments/odd-prime-galois-closure/v0001/experiments/0001`
and `method-experiments/last-slot-galois-replay/v0001/experiments/0001`.

## Session 38 (2026-09-29): the near-group chain against real centres

Run `tqft-mult-38-20260929-003814`, 12 of 12 slots, exit 0. The brief asked
the session to test every intermediate claim of the session-33/35/37 chain
against the Drinfeld centres of near-group categories that exist, and to
write a referee-grade proof.

- **Validation.** No mismatch was found in the correctly scoped chain.

  | Category, data | Claims checked | Result |
  |---|---|---|
  | C3+3, both orientations | inventory, all three lifts, twists, Galois vacuum; R1 = R2 = (-1 +- sqrt(-7))/2; nu2 = 1 | match |
  | C5+5, C3^2 datum | same checks; (R1, R2) = (-2, -2); nu2 = 1 | match |
  | C5+5, both C9 data | same checks; (R1, R2) = (1, 1); nu2 = 1 | match |
  | C3+6, both orientations | WZW / local-module reconstruction; (R1, R2) = (-2 +- 4i, -2); nu2 = 1 | match; the odd-exponent step does not apply |

  For C3+3 and C5+5 the session regenerated Izumi's Cuntz data and computed
  every endpoint rotation spectrum. The exact eigenspace dimensions matched
  the reconstructed twist tables. At k = 1 the value nu2(rho) = 1 = k is what
  Theorem 4.4's elimination predicts.
- **Qualifications.**
  - Asserting nu2 = k without the odd-exponent hypothesis is false. For
    C3+6, nu2 = 1 while k = 2, because its twist exponent is 12.
  - For R(C5, 15), the inventory 5[1] + 5[1+3d] + 10[2+3d] is only the
    mixed part. The argument forces 100[d] as well.
  - The lifting lemma proves injectivity, not surjectivity. Full lifting for
    R(C5, 15) is proved separately.
  - Signed Galois symmetry of the normalized S-matrix is an extra standard
    dependency of the inventory chain. Theorem 4.4 does not use it.
- **Referee-grade proof.** A 25 KB self-contained proof proposal is in
  `method-experiments/referee-chain-report/v0002/experiments/0001`. It covers
  R(C5, 15) and the odd-prime, odd-k generalization under the lifting
  hypothesis, with explicit modular-data formulas and exact computations.
- **Gaps.** The full off-diagonal binding of S to the Cuntz data was not
  completed. Yu's identification of the centre and the Evans-Gannon formula
  locators were not retrieved independently.

## Session 39 (2026-09-29): odd-order near-groups with odd k

Run `tqft-mult-39-20260929-003815`, 12 of 12 slots, exit 0. The brief asked
for a uniform proof of central lifting and an attack on even k. The session
found a stronger route that needs no lifting at all.

- **Theorem (report Theorem 4.4).** For a group G of odd order n and odd
  k >= 3, no pseudo-unitary fusion category has the near-group ring
  R(G, kn). The main workflow checked the proof line by line. It has not
  been refereed. The proof:
  1. Sum the Ng-Schauenburg indicator formula over the central simples Z,
     with F(Z) = sum_g u g + b rho and a = sum_g u. This gives
     A_j + d B_j = D sum_g nu_j(g) and B_j + d C_j = D nu_j(rho), where
     (A_j, B_j, C_j) are the theta^j-weighted sums of (a^2, ab, b^2).
  2. Since n is odd, sum_g nu_j(g) = 1 for j = 1, 2.
  3. D D' = n^2 (n k^2 + 4) is odd, so by the Cauchy theorem the twist
     exponent is odd. Also n(n k^2 + 4) = 5 mod 8, so the Galois
     automorphism sigma_2 squares every twist and sends d to d'.
  4. Eliminating gives B_2 = B_1 = nk, C_1 = k d' and C_2 = k d, hence
     nu_2(rho) = k. Self-duality forces nu_2 = +-1, so k = 1.

  The main workflow added two observations. The argument extends to any
  spherical structure, because odd-order invertibles have dimension 1 and
  the proof is symmetric in d and d'. It also needs no Dong-Lin-Ng
  rationality: work in Q(zeta_M) with M = lcm(N, |s|) odd.

  The theorem agrees with every known case:
  - k = 1 gives nu_2 = 1;
  - n = 1 recovers Ostrik's rank-2 theorem;
  - it agrees with Larson for C3 and with Schopieray for C7 at odd k;
  - it leaves Z3+6 (k = 2) untouched.

  New cases include C5 at every odd k and C3 x C3 at k = 3. For odd k it
  supersedes the inventory arguments of sessions 33, 35 and 37.
- **Even k and even |G| (proposer-level, not checked in-house).** A coupled
  quadratic-trace bound over all conductors gives proposed contradictions in
  every retained branch for these rings:
  - R(C3, 12), which Larson already excludes, as a consistency check;
  - R(C5, 20), where the weighted root mass needed is 203 against 202
    available;
  - R(C7, 28);
  - R(C4, 16);
  - R(C6, 18), in both the full-C6 branch and the 42 fermionic inventories.

  R(C3, 6) survives, as it must, and R(C5, 10) is unresolved.
- **Successor ideas.** Classify even-k inventories uniformly without
  assuming lifting. The virtual object 2 rho - k sum_g g cancels every mixed
  type with 2b = ka.

The elimination in steps 3-4 is Lean-checked as `nearGroup_indicator_core`,
with the categorical inputs as hypotheses.

Evidence: `method-experiments/independent-moment-proof-audit/v0001/experiments/0003`.

## Session 40 (2026-09-29): an inventory-free obstruction for even parity

Run `tqft-mult-40-20260929-012906`, 12 of 12 slots (nine reports and three
corrected implementation failures), exit 0. The brief targeted the case left
open by Corollary 4.5: rank-one extensions R(K, kappa) with FPdim K = N even
or kappa even. The verdict is UNRESOLVED; the deductions are proof
proposals.

- **Identities.** Let C be spherical with ring R(K, kappa) and
  Delta = kappa^2 + 4N not a square. Write x = dim rho, x' = kappa - x and
  t_j = sum_c d_c nu_j(c). Then:
  - A_j = 2N t_j and B_j = kappa t_j for every j, and k = kappa/N is an
    integer.
  - The first two follow by applying to the aggregate equation at index j a
    Galois automorphism sigma_u that exchanges x and x', and subtracting
    the equation at index uj. This uses sigma_u(t_j) = t_{uj}, from the
    integral subcategory's own Galois symmetry.
  - The induced unit contains V with F(V) = 1 + k rho.
- **Square moments.** Put w_Z = (b_Z - k a_Z / 2)^2 >= 0 and remove the two
  twist-one summands 1 and V of I(1). Then
  P_j = sum_Z w_Z theta_Z^j = (x - x')(nu_j(rho) - k t_j / 2) - k^2/2,
  with total mass W = 2N + (N^2 - 1) k^2 / 2.
- **Main-workflow check.** The main workflow re-derived both identities and
  the value of W.
- **Obstruction.** Dual certificates, exact trace bounds over roots of unity
  of every conductor, show that no admissible configuration of twists
  realizes the forced moments within mass W. The certificates were replayed
  with a separate Gauss-polynomial and Ramanujan-sum implementation.
  | Ring | Lower bound vs mass W |
  |---|---|
  | R(C5, 20) | 203 > 202 |
  | R(C7, 28) | 680 > 398 |
  | R(C4, 12) | 251/2 > 151/2 |
  | R(C4, 16) | 192 > 128 |
  | R(C6, 18) | 345/2 > 339/2 |
  | R(Rep S3, 18) | 345/2 > 339/2 |
  | R(C2 x C2, 12) | 443/2 > 151/2 |

  | Control | Result |
  |---|---|
  | R(C3, 6) | survives (16 <= 22) |
  | R(C2, 2) | survives |
  | Fibonacci | survives |
  | R(C_n, n), n <= 7 | survive |
  | R(C3, 12) | contradiction recovered (Larson) |
  | R(C1, 2), R(C1, 4) | contradiction recovered (Ostrik) |
  | R(C2, 4) | proposed contradiction (20 > 10) |

  The certificates are not refereed, and some margins are one unit.

Evidence: `method-experiments/square-moment-independent-audit/v0002/experiments/0002`.

## Session 41 (2026-09-29): the braided gap at m = 3

Run `tqft-mult-41-20260929-012907`, 10 of 12 slots, exit 0. The session
applied the aggregate indicator method to BG. It found proposer-level
arguments, not checked in-house, for a braided pseudo-unitary (FP-positive
ribbon) category with a self-dual X, m = 3.

- **When d_X >= 4 holds.** Any one of the following suffices:
  - [Q(d_X) : Q] <= 2;
  - generated rank <= 6;
  - theta_X^3 = 1.
- **Local shape.** The residual constituents are reduced to
  X^2 = 1 + 3X + Y, with Y self-dual and phi <= d_Y < 3.
- **Rank <= 6 census.** Two enumerations agree on seven necessary matrices,
  and all seven are excluded.
- **Identity audit.** Raw twists need the denominator theta_{sigma-hat(0)}
  in the Galois action; SU(3)_4 rejects the formula without it. For a
  degenerate category, Z(C) cannot be replaced by C x C^rev.
- **Controls.** Rep(A4), the SU(3)_k adjoints, the affine groups q <= 11
  and the Haagerup centre all pass.
- **Remaining.** For m = 3, a violation needs dimension-field degree >= 3,
  generated rank >= 7 and theta_X^3 != 1. Odd m >= 5 with |s| = 1 remains
  open.

Evidence: `method-experiments/aggregate-gap-final-ledger/v0001/experiments/0001`.

## Session 42 (2026-09-29): referee of the square-moment obstruction

Run `tqft-mult-42-20260929-052234`, 10 of 12 slots, exit 0. The brief asked
for an adversarial referee of session 40's obstruction, using a fresh
implementation.

- **Steps 1-4 confirmed.**
  1. The induced unit has two distinct multiplicity-one summands, 1 and V,
     with F(V) = 1 + k rho, and k is an integer.
  2. The spherical dimensions inherited on K are d_c. The integral
     subcategory's centre makes t_j Galois-equivariant. Conjugation by a
     quadratic automorphism extends to a common cyclotomic field, so the
     argument does not need sigma_2.
  3. Both removed summands have twist 1. The remaining weights are
     nonnegative rational squares, even without pseudo-unitarity.
  4. The session obtained (A_0, B_0, C_0) = (2N^2, N kappa, 2N + kappa^2)
     independently, which gives the stated W.
- **A flaw found and repaired.** The certificate over Q(sqrt10) used for
  R(C4, 12) and R(C2 x C2, 12) is not bounded by 1 on every root of unity: it
  takes the value 3/2 at a primitive cube root. The main workflow confirmed
  this value by hand. A repaired functional still excludes both rings.
- **Other certificates confirmed** for every conductor: R(C5, 20) at
  203 > 202, where the other indicator branch needs 295, and R(C7, 28),
  R(C4, 16), R(C6, 18), R(Rep S3, 18), R(C3, 12), R(C1, 2), R(C1, 4) and
  R(C2, 4).
- **Controls survive:** both Izumi R(C3, 6) solutions, Fibonacci and
  Yang-Lee, R(C2, 2), R(C_n, n) for n = 3..7, R(C2 x C2, 4), and
  Tambara-Yamagami for C2, C3, C5.

Evidence: `method-experiments/referee-final-audit/v0001/experiments/0001`.

## Main workflow (2026-09-29): LP check and FP-dimension existence in Lean

- **Third check of the square-moment certificates.** After Galois-orbit
  averaging, the moment problem is an exact four-row linear program. It was
  solved over orders <= 3400, and the dual functionals were checked on every
  orbit of order <= 5000.
  - Minimum masses against W: R(C4, 12) and R(C2 x C2, 12) 89 > 151/2;
    R(C4, 16) 134 > 128; R(C5, 20) 203 > 202; R(C6, 18) and R(Rep S3, 18)
    575/2 > 339/2; R(C7, 28) 1022 > 398.
  - The controls survive: Fibonacci exactly at W = 2, R(C3, 3), R(C5, 5),
    R(C3, 6) and R(C2, 2).
  - A first run mishandled how squaring moves odd-order orbits. It excluded
    Fibonacci and R(C3, 3); the controls caught this and it was fixed.
  - Remaining before these are theorems: a written tail bound beyond order
    5000, and a specialist referee.
- **Lean.** The project moved to Lean and Mathlib v4.35.0-rc3. The weak
  Perron-Frobenius theorem and the positive-matrix uniqueness lemma were
  vendored from LionSR/TNLean (Apache-2.0; they rest on LionSR/QICLean's
  fixed-point theorem). `FusionRingData.exists_fpDim` now proves that every
  fusion ring has an FP dimension, with axioms propext, Classical.choice and
  Quot.sound only. The quantifier over FPDim in the Lean conjecture
  statement is therefore no longer vacuous.

## Main workflow (2026-09-29, later): a formal Lean track for the budget theorem

The user redirected the work to a formal Lean verification of the budget
theorem, with gpt-6-astra as the review and Lean-research subagent. All
subagents ran through `codex exec` (model gpt-6-astra, reasoning effort max);
DSH sessions cannot run Lean. Every delivered file was re-verified in the main
workflow: independent recompilation, a scan for `sorry`/`axiom`/`native_decide`,
and `#print axioms`.

- **Review (read-only).** The reviewer found no incorrect or vacuous ring-level
  statement. Its four documentation findings were fixed: the opaque predicates
  had default bodies (now replaced, below); "both directions" overstated
  `violation_structure`; a reversed docstring on `leftMat`; a stale axiom row.
- **Roadmap (read-only).** Eight work packages, each citing only Mathlib names
  verified in the pinned checkout. Packages 1, 3, 4 and the first lemma of 6
  are done below; 5 and 7 (square-moment certificates) remain.
- **Categorical witness (main workflow).** `Categorifiable R` is now
  `Nonempty (FusionRealization R)`: a fusion category over C on Mathlib's
  `Abelian`, `Linear C`, `MonoidalLinear` and `RigidCategory` classes, with
  its simples labelled by the basis of R and matching the unit, duality and
  fusion coefficients. No `opaque` declaration remains. Two consequences
  (Schur for the labelled simples; the unit's fusion coefficients) are proved.
- **Delegated packages (gpt-6-astra).**
  - `cyclotomic_two_neg`: the Galois automorphism zeta -> zeta^2 of an
    odd-order cyclotomic field negates sqrt(s) for squarefree s = 5 mod 8 with
    s | M (prime Gauss sums). This is step 4 of Theorem 4.4.
  - `sum_primitiveRoots_eq_moebius` and `trace_primitiveRoot_div_finrank`:
    the normalized trace of a primitive n-th root is mu(n)/phi(n). First
    lemma of the certificate plan.
  - `trivialRing_categorifiable` and `Categorifiable.reindex`: Vec_C realizes
    the rank-one ring, and categorifiability is relabelling-invariant.
  - `NearIntegralIndicatorData.kappa_eq_N` and `nearGroup_k_eq_one`:
    Corollary 4.5 and Theorem 4.4 assembled from a structure whose fields are
    exactly the literature inputs (Ng-Schauenburg formula with dim = FPdim,
    odd twist order, first and second indicators, s | M). The statement
    region was frozen for the subagent and checked byte-identical afterwards.
- **What is not formalized.** The derivation of those fields from a spherical
  fusion category (Mathlib has no spherical structure, centre simples, twists
  or indicators), closure of `Categorifiable` under fusion subrings, and the
  square-moment certificates. The universal budget theorem remains open.
- **Audit.** Every audited declaration in the project reports only propext,
  Classical.choice and Quot.sound. Deprecated tactics were updated for
  v4.35.0-rc3.
- **Second round (same day).** Two more delegated Lean packages, both
  re-verified: `NearIntegralCyclotomicData` replaces the assumed odd twist
  order and the assumed automorphism by E = Q(zeta_M) and the literal Cauchy
  statement, deriving the rest from Mathlib's cyclotomic Galois group; and
  `fibonacciIndicatorData` inhabits the indicator interface with the
  Fibonacci centre's data over Q(zeta_5), so the interface is jointly
  satisfiable. The project now has nine modules; 70 audited declarations
  report only the three standard axioms.
- **Adversarial review (read-only).** Verdict: the categorical witness is
  faithful to the ENO definition (objectwise X ~ X** is ENO Prop. 2.1, no
  pivotal assumption sneaks in); the indicator interface is a numerical
  interface whose FP-dimension reading is the pseudo-unitary case, with the
  general spherical case reachable by d = dim rho and dim c = d_c; the number
  theory is correctly stated; one table of report sentences overclaimed or
  was stale (named-hypothesis vs. no-assumption wording, "content-free"
  leftovers, stale build notes) and was corrected.
- **Square-moment certificates become theorems (modulo a human referee).**
  A gpt-6-astra referee supplied an explicit tail bound (coordinates of an
  averaged root of unity are mu(m)/phi(m) and an induced quadratic Gauss sum,
  both O(1/phi(m)); phi(m) >= 8 (m/30)^(7/8); cutoff N_0 <= 4872 for every
  ring) and closed-form rational certificates with all-order proofs. The main
  workflow re-derived the constants and checked every certificate with exact
  rational arithmetic on all orbits of order <= 12,000
  (`exact_certificates_check.py`, campaign scratch directory): dual-feasible
  everywhere, dual value above W for every branch, controls unrefuted. The
  referee also made the categorical reduction explicit (dim c = d_c, the
  equivariance of t_j via the integral subcategory's own indicator formula,
  the induced-unit summand V, the zeroth moments). Report §4.4 now states
  the exclusions of R(C4,12), R(C2xC2,12), R(C4,16), R(C5,20), R(C6,18),
  R(Rep S3,18), R(C7,28) as proved for spherical categories, hence MB for all
  spherical fusion categories with M <= 15 (T3.20(c)), subject to a human
  specialist's reading of that reduction. Not formalized in Lean.

- **Third round (same day).** `Pivotal.lean`: pivotal structures on
  Mathlib's rigid categories (natural X ~ X** with explicit unit and tensor
  comparisons), the two pivotal traces, dimensions, spherical structures;
  proved cyclicity, conjugation and isomorphism invariance, dim 1 = 1,
  additivity and C-linearity of the trace, and dim (X (x) Y) = dim X dim Y
  under the spherical axiom (the purely pivotal multiplicativity was not
  closed). `FusionSubring.lean`: fusion subrings are fusion rings (ring
  level); the categorical closure of `Categorifiable` under subrings is open,
  with the blockers recorded (closure of the supported full subcategory under
  kernels, cokernels, finite products; rigidity). Eleven modules; 94 audited
  declarations report only the three standard axioms.

- **Fourth round (same day).** `SphericalRealization.lean`: a fusion
  realization with a spherical structure; End(1) is one-dimensional (Schur),
  giving a scalar map; dim is additive over biproducts; the multiplicity of
  S_k in any decomposition equals dim Hom(S_k, X); dim X* = dim X; and the
  dimension character laws dim_1 = 1, dim_i dim_j = sum_k N_ij^k dim_k,
  dim_{i*} = dim_i. This is the second step of the categorical bridge (the
  absorption argument dim c = d_c for rank-one extensions now needs only the
  non-vanishing of dimensions of simples). Twelve modules; 129 audited
  declarations report only the three standard axioms.

- **Fifth round (same day).** `DimNeZero.lean`: dimensions of the labelled
  simples are nonzero (the elementary form of ENO Theorem 2.3: the cup and
  the pivotal cap are nonzero elements of one-dimensional Hom spaces whose
  composition pairing is nonzero). `RankOneAbsorption.lean` and
  `RankOneSpherical.lean`: a rank-one extension R(K, kappa) as a ring with a
  distinguished X, and in every spherical realization dim c = N_XX^c for
  c in K and dim X squared = N + kappa dim X. These are the ring-side fields
  of the indicator interface, now derived rather than assumed. Fifteen
  modules; 151 audited declarations (149 on the three standard axioms, two
  definitions on propext alone).

- **Sixth round (same day).** `SubringRealization.lean` closes the item
  left open in the third round: categorifiability is closed under fusion
  subrings (`Categorifiable.sub`). The support predicate is Hom-vanishing
  against the excluded simples; closure under subobjects, quotients, limits,
  biproducts, tensor products and duals follows from the multiplicity lemmas
  and the pairing axiom; Mathlib's abelian full-subcategory instance and the
  fully faithful transport of exact pairings supply the structure. Sixteen
  modules; 191 audited declarations (189 on the three standard axioms, two
  definitions on propext alone).

- **Seventh round (same day).** `BasedRingIso.lean`: based-ring
  isomorphisms and transport of categorifiability along them, completing the
  witness API. `SphericalBridge.lean`: `CentreData`, the explicit interface of
  Drinfeld-centre inputs (twists, forgetful multiplicities, indicators with
  the Ng-Schauenburg formula, indicator normalizations, NS Cor. 8.2(ii),
  Cauchy divisibility, cyclotomic membership) for a spherical realization of
  a rank-one extension; from it, with all ring-side quantities derived from
  the realization, `CentreData.kappa_eq_N` proves Corollary 4.5 and
  `CentreData.k_eq_one` Theorem 4.4 for spherical fusion realizations. The
  unformalized remainder is the construction of `CentreData` from the
  realization, i.e. the theory of the centre. A gpt-6-astra review of the
  day's modules (cut short by an upstream rate limit, findings salvaged from
  its log) confirmed the trace conventions against Ng-Schauenburg §2 and the
  non-vanishing proof, and led to three fixes: the ENO citation now points to
  the elementary argument preceding Theorem 2.3, the complement of X is
  packaged as a fusion subring, and the pivotal file's dual-instance priority
  is global so importing files elaborate the unit's dual consistently.
  Eighteen modules; 233 audited declarations (231 on the three standard
  axioms, two definitions on propext alone).

- **Eighth round (same day).** `SphericalBudget.lean` joins the two halves
  of the Lean track. `violation_isRankOneExtension` repackages the
  Lean-checked Theorem 3.9: a violator has a maximizer X that is a rank-one
  extension with 2N + 1 <= kappa. `no_centreData_of_violation` and
  `budget_of_centreData_odd`: a spherical realization of a violator with odd
  N and kappa admits no centre data, since Corollary 4.5 would force
  kappa = N; hence MB holds for every spherical realization whose rank-one
  maximizers have odd parameters and centre data. `one_le_coeff` packages
  positivity of the absorption coefficients from associativity, and
  `rankOne_budget_iff` gives Theorem 3.9 in both directions in the rank-one
  vocabulary (MB iff kappa <= 3N - rank K). `SquareMoment.lean` (delegated
  to gpt-6-astra, re-verified) proves the algebraic core of the even-parity
  square-moment reduction at the indices u j: B = kappa t and A = 2N t from
  Galois equivariance with fixed coefficients, the completed-square moment P
  and, from assumed index-zero moments, the total mass W with two summands of
  coefficients (1,0), (1,k) removed. `GaloisExchange.lean` (same route)
  constructs, for an irrational root lying in the supplied cyclotomic field
  (nonzero modulus, specified primitive root), the automorphism exchanging the
  two roots of the dimension quadratic, with its exponent on the primitive
  root.
  Twenty-one modules; 258 audited declarations (255 on the three standard
  axioms, three on fewer). Even-parity exclusions and the construction
  of the centre data remain outside Lean. A second, narrowed gpt-6-astra
  review (completed) found no Lean issue in SubringRealization, BasedRingIso,
  the remaining CentreData fields or the new module, classified every
  CentreData field against Ng-Schauenburg, and listed report sentences that
  overstated "conditional only on CentreData"; the wording now states the
  rank-one and parity hypotheses separately and that the existence of the
  centre data is not formalized.

- **Ninth round (same day).** `EvenBridge.lean` (delegated to gpt-6-astra,
  re-verified): `CentreDataEven` extends the centre interface by kappa = N k,
  the convention nu_0 = dim, the centre's unit, Ostrik's induced-unit summand
  V with F(V) = 1 + k X, and the Ng-Schauenburg formula for the integral part
  with integer centre dimensions; from it, for a spherical realization of a
  rank-one extension with irrational dim X, the completed-square weights on
  the twists have mass W = 2N + (N^2 - 1) k^2 / 2 and moments P_m for every
  index m. The exchanging automorphism is constructed (GaloisExchange), the
  equivariance and the mass are derived. This formalizes the numerical
  consequences of steps (i)-(iv) of the report's square-moment reduction,
  conditional on the supplied interface (no centre object is constructed);
  the coordinates, tail bound and per-ring certificates remain on paper with
  the exact Python check. A third gpt-6-astra review (read-only, complete)
  found no Lean issue in the four even-parity modules, classified every new
  field (literature input, consequence, or convention) and led to these
  wording corrections and to reclassified field docstrings.
  `MomentBound.lean` (main workflow): the weights are
  quarter squares of integers and the twists have modulus one, so the first
  moment gives the necessary condition (k/2)|2d - kappa + k| <= W, the
  triangle-inequality certificate. Twenty-three modules; 275 audited
  declarations (272 on the three standard axioms, three on fewer).

- **Tenth round (same day).** `SharpForm.lean` (main workflow): Theorem 3.19
  as a conditional Lean theorem. For a rank-one extension with kappa = N k
  the budget fails iff k >= 3, and with N | kappa it holds iff kappa <= 2N
  (from `rankOne_budget_iff` and 1 <= rank K <= N). `conjecture_iff_sharp`
  carries Dong-Schopieray Lemma 4.3 as a named hypothesis and shows the
  budget conjecture equivalent to the sharp bound kappa <= 2N for every
  categorifiable rank-one extension with irrational d_X; the half from the
  sharp bound to the conjecture needs no divisibility. `dimS_not_rational`
  transfers irrationality from the FP dimension to the spherical dimension,
  the hypothesis of the even-parity bridge. `EvenBudget.lean` composes the
  chain for violators: irrational spherical dimension, the moment identities
  and the first-moment bound for every supplied interface, and emptiness of
  the interface for a realization in which the bound fails. A fourth
  gpt-6-astra read-only review found no Lean issue in SharpForm and
  EvenBudget and confirmed hDS as an honest rendering of DS Lemma 4.3.
  Twenty-five modules; 288 audited
  declarations (285 on the three standard axioms, three on fewer).

- **Twelfth round (2026-09-30).** `MomentDuality.lean` (delegated to
  gpt-6-astra, re-verified): the weights are nonnegative rationals, the moment
  sums P_m are elements of the cyclotomic subfield Q(zeta), and weak duality
  holds: any Q-linear certificate functionals bounded by 1 on the M-th roots
  of unity give Lambda_1(P_1) + Lambda_2(P_2) <= W; P_1 is explicit and P_2
  has the branch form (2d - kappa)(nu - k t/2) - k^2/2 with nu = +-1 and an
  integer |t| <= N. This is item (a) of the square-moment plan; the
  Galois-averaged coordinates (uniform in M), the tail bound and the per-ring
  certificate checks remain on paper. Twenty-six modules; 298 audited
  declarations (295 on the three standard axioms, three on fewer). A fifth
  gpt-6-astra read-only review of the top-level narrative (STATUS subsection,
  roadmap checkpoint, report status rows and axiom ledger) confirmed the
  counts and the conditional statements and led to wording corrections:
  Theorem 3.19 is an equivalence, the odd-parity budget quantifies over all
  rank-one maximizers, the square-moment weights are those of the remaining
  centre labels, weak duality is no longer listed as remaining, the axiom
  ledger names its three exceptions, and the audit covers the listed
  declarations rather than every definition.

- **Fourteenth round (2026-09-30).** `GaloisAverage.lean` (delegated to
  gpt-6-astra, re-verified): the Galois average over an intermediate field F
  of a number field L (Tr_{L/F}/[L:F]) is F-linear, fixes F, and its trace
  to Q agrees with the full normalized trace; for a primitive m-th root of
  unity this is mu(m)/phi(m), so for a quadratic F with a trace-zero basis
  element the rational coordinate of the average of any root of unity is
  mu(m)/phi(m), independently of F. This is the rational part of the
  coordinate formula behind the certificates; the sqrt(s)-coordinate (Gauss
  sums), the tail bound and the per-ring checks remain on paper.
  Twenty-seven modules; 305 audited declarations (302 on the three standard
  axioms, three on fewer).

- **Records (2026-09-30).** The check programs, the axiom audit drivers and
  the gpt-6-astra delegation and review prompts and final messages cited by
  this report and the conjecture report are copied as inert claim-scoped
  records under `prototype/campaigns/tqft_mult_20260927/`; outputs, caches,
  logs and literature texts stay machine-local.


## Phase 3 (2026-09-29): the two-line programme resumed on a new branch

After the Lean track was frozen as a milestone, the user restated the campaign
goal in two lines and asked for a new branch. Line 1: wild research with
gpt-6-astra toward new ways to find or construct TQFTs, with attention to the
structure of high multiplicity; the pattern is guess, then cases, then proof
with the existing tools; a new theory is not required, a new executable route
is. Line 2: exactly solvable models for the line-1 outputs, with gpt-6-astra
and never the lattice ED verifier. Records continue on
`tqft-wild-methods-20260929`, branched from the Lean milestone head
`9d88e5d8`. Sessions run on the frozen `5f71da08` checkout with the
session-42 grant (python and julia, 2,400 s, 10 GiB, 256 MiB) and every
earlier run attached as a method root.

### Operator literature check before deck F

The check used web search and the arXiv text of Evans-Gannon (1208.1500). It
moved two of the operator's own seed ideas onto the ban list and re-scoped a
third; the notes are retained at `$AUTOTQFT_WORK/tqft-mult-search/43/literature-notes.md`.

- **Invisible holonomies are soft autoequivalences.** Davydov
  (arXiv:1312.7466) names tensor autoequivalences that are trivial on the
  Grothendieck ring but not isomorphic to the identity "soft"; for Rep(G) they
  are the class-preserving outer automorphisms, and for Z(Vec_G) the double
  class-preserving automorphisms extended by the Bogomolov multiplier.
  Kobayashi and Barkeshli (arXiv:2501.03314) give the physics and the gauging
  by SPT decoration invisible to the torus partition function. Edie-Michell
  (arXiv:2002.03220, arXiv:1709.04721) proved the gauge autoequivalence groups
  of the type A, B, C and G_2 quantum-group categories and of the ADE
  subfactor centres trivial. The session-21 guess G3 is therefore a known
  concept; the only open door is an example outside group-theoretical and
  quantum-group categories.
- **The plaquette-algebra bootstrap is the pentagon.** Commutation of the
  Levin-Wen plaquette operators is proved from the pentagon identity
  (Lin-Levin arXiv:1402.4081) and the MPO reformulation is the same equation
  (arXiv:1511.08090, arXiv:2008.11187).
- **The Z4+4 centre is inside K.** Evans-Gannon give exactly two near-group
  systems for G = Z4 (Table 2), matching session 27's two source orbits, and
  remark that Zn+n doubles resemble affine so(n+4) at level 2. Example 2.3.1
  of arXiv:2412.20763 identifies the Z2 condensation of Z(Z4+4) with
  C(Z2, q) x C(sl_3, 5)_ad, so Z(Z4+4) is a Z2 gauging of the semion-like
  pointed factor times SU(3)_5^ad, a category the campaign verified in
  session 01 (rank 7, multiplicity 2). Session 27's product search failed
  because the structure is a gauging, not a product. The same paper states
  the open question for Z4xZ4+16 (centre rank 304) and Z8+8 (centre rank 88).
  Yu (arXiv:2312.12195) shows Z(Z3+6) = C(Z3, eta) x C(sl_3, 9)^0_{Z3}, whose
  non-pointed factor is the session-07 multiplicity-5 target SU(3)_9/Z3.
- **Islands are moving.** Gannon-Schopieray-Yadav (arXiv:2609.25185,
  September 2026) construct Haagerup-Izumi categories for every odd N, prove
  the Evans-Gannon centre conjecture for them, exhibit three Z/15 categories
  with identical centre modular data, and show that the centre of a Z/5
  Haagerup-Izumi category has no split ribbon form over a cyclotomic field.
  Maeurer et al. (arXiv:2601.20012) computed F and R for Z(Haagerup).
  Association-scheme fusion rings are Bannai's (J. Alg. Comb. 1993); their
  categorification census is unrecorded.

Every computed near-group centre in these sources is pointed times
Lie-theoretic up to a finite gauging or condensation. Any card claiming that
near-group centres are Lie-theoretic must beat this known content.

## Session 43 (2026-09-29): card drawing, deck F, wild cards

Run `tqft-mult-43-20260929-193756`, 16 of 16 slots (one bookkeeping failure
repaired and replayed), exit 0. The brief carried the ban list of about sixty
reduced cards from decks A to E and the operator's literature check above.
The proposer drew sixteen cards: F1 to F8 were the operator's seeds, F9 to
F16 its own. Four methods were registered (`wild-card-laboratory` and
`scheme-unit-audit` withdrawn; `ramification-second-case`, two versions, and
`ramified-lift-presentation` concluded unresolved). Recorded execution,
verification and comparison cost about 88.5 s; the largest tested case has
rank 4 and multiplicity 2. No new construction principle was established.

| Card | Verdict | Case and reason |
|---|---|---|
| F1 soft census | known on the control; targets untested | D(A4) trivial by computed Out_cl(A4) and a Sylow restriction; SU(3)_6/Z3, Z(Z3+3) and the rank-22 gauging were not reached |
| F2 ancestry recognizer | reduces to K | inverse recognition of quantum-group condensation; the C4 ancestry was not searched |
| F3 scheme rings | refuted as posed | the Shrikhande adjacency algebra has N_AA^1 = 6, so it is not a fusion ring with a unit; Bannai's construction gives an algebra |
| F4 pentagon collision | known | C2+2: Jacobian rank 59 plus gauge rank 7 equals the 66 F variables; no defect, as Ocneanu rigidity predicts |
| F5 arithmetic normalization | known | C2+2 descends from field degree 8 to 4 by a non-unitary gauge; minimality unproved (cf. arXiv:2608.23693) |
| F6 circle reduction | known | Mod(C) alone lacks the monoidal and spherical input of a Douglas-Reutter state sum |
| F7 crosscap gauging | known | reflection-enriched input gives unoriented or equivariant bordism data, not an oriented anyon category |
| F8 weak Hopf tube | reduces to K | the C3+3 tube corner lacks coproduct data; excitation reconstruction returns Z(C) |
| F9 ramification atlas | survives as a search coordinate only | see below |
| F10 replica particle | known | Deligne Rep(S_{3/2}) has exterior dimension -1/16 at degree three; interpolation loses positivity and finite rank |
| F11 detailed-balance bootstrap | known | C2+2 fusion probabilities obey detailed balance, but the hypergroup normalization supplies no F |
| F12 sign-free recoupling | known | a nonnegative unitary is a permutation, which blocks the fixed-gauge ansatz on the six-entry C2+2 row |
| F13 vacuum Krylov tomography | refuted in its full-span form | Rep(A4) has rank 4 but vacuum Krylov rank 3; the vector (0, 1, -1, 0) is invisible |
| F14 exterior exclusion | known | with symmetric hypotheses it returns to Deligne/Tannakian reconstruction |
| F15 commuting-square reservoir | known | a 4 x 4 Hadamard passes orthogonality; Ocneanu connections still need flatness and finite depth |
| F16 determinant action | known | a binary gauge changes a scalar F determinant by 1/4; bare determinants are not gauge invariant |

**F9, the ramification atlas.** Reduce the pentagon system of a verified
presentation modulo a prime dividing the global dimension and compare the
Jacobian rank with the gauge rank. For C2+2 (half E6) the characteristic-zero
Jacobian rank is 59 with gauge rank 7 among 66 variables; at p = 3 the ranks
are 58 and 7, one non-gauge tangent. For Rep(A4) over F_4 at p = 2 the quotient
tangent has dimension 2 (0 in characteristic zero) with 94 invertible F
blocks; nonlinear lifts were not attempted there. On the descended
degree-four C2+2 slice, all 872 pentagon residuals generate the ideal
(r^2 - 3), residual 565 equals i(r^2 - 3)/8, and its derivative spans the
tangent quotient. The two roots are Galois conjugates. Both descended
complete N/F presentations (66 coordinates, multiplicity 2) PROVED
(`verification/0001`, `verification/0002`) and compare EQUIVALENT
(comparison 0001, binary gauge J_XX^1, J_XX^g scaled by sqrt(1 + sqrt 3)).
The proposer ranked F9 first with novelty unresolved and named the kill:
bad-prime pentagon or Hensel-search literature, or lifts that are only gauge
or Galois.

**Operator assessment of F9.** The tangent defects are the known failure of
Ocneanu rigidity for degenerate fusion categories in positive characteristic:
Etingof-Nikshych-Ostrik (Annals 162, 2005, Section 9) show that rigidity and
unique lifting hold for categories whose global dimension is nonzero modulo
p, and fail otherwise because the deformation cohomology need not vanish
(their example is Rep of a group whose order p divides). Etingof
(arXiv:1704.07855) proves lifting faithful for separable categories.
Rigidity over the fraction field means a deformation over the Witt vectors
is gauge-trivial in characteristic zero, so a bad-prime tangent is never the
shadow of a new characteristic-zero point; the Galois-only lifts observed
here agree. Gannon-Schopieray-Yadav (arXiv:2609.25185) already solve
structure equations modulo 2 and lift 2-adically, choosing primes where the
Jacobian is invertible; F9 looks exactly where Hensel fails. F9 is therefore
not a route to new categories over C. It survives only as a detector of
degenerate reductions. The open door left by this deck is F1 on
categories that are neither group-theoretical nor covered by Edie-Michell's
planar-algebra results (arXiv:2002.03220, arXiv:1709.04721): the C3+3
near-group, its centre and the permutation gaugings. Session 45 takes it.

## Session 44 (2026-09-29): the multiplicity-four model, stopped by the host

Run `tqft-mult-44-20260929-193756`, line 2, exit 0 but no final message: at
20:27 the machine-local memory watchdog saw one sample with 1.32 GB free plus
inactive memory and stopped the proposer it took for the newest, chosen by
process id; after a process-id wraparound that was session 44, not the newer
session 45. The watchdog now requires two consecutive low samples and picks
the newest session by elapsed time. Nothing here is a fault of the proposer,
and the stop is not a scientific result.

Before the stop the session had built, from the s18 Izumi F of the Z4+4
near-group (698 F coordinates), the string-net tube algebra of dimension 88 and
certified: 17,653 pentagon entries PASSED; 816 unitarity entries in 177
unitary blocks PASSED; a centre of dimension 28 PASSED (11,332 structure
constants, 2,176 compatible products, 92 commutator equations of rank 16 on 44
unknowns). The arithmetic lives in Q(zeta_96, t) with t > 0 and
t^2 = 2 + 2 sqrt 2 (degree 64; cyclotomic degree 32; dimension field
Q(sqrt 2)); the rotation has order 32. The exact centre splitting reached 26
parts (endpoint Lagrange splits 4, 8, 13, 15, 15; rotation 22; winding 26;
twelve centre generators all 26) in 1,471 s and stopped at one unsplit
central factor of degree 2, so the 28 primitive idempotents are 26 explicit
ones plus a conjugate pair in a quadratic extension. Half-braidings, Schur, S,
T, Gauss sums and Verlinde are NOT REACHED. The second method, a quadratic
splitter, was killed with its host session after 876 s. Session 46 relaunches
line 2 from this state with the operating rule of executions under about
900 s and checkpointed reports.

Operator note for the comparison step: arXiv:2412.20763, Example 2.3.1,
identifies the Z2 condensation of Z(Z4+4) with C(Z2, q) x C(sl_3, 5)_ad, so the
28-anyon table, once complete, has a known Z2 boson condensation of rank 14.

## Session 47 (2026-09-29): Z2-extensions of near-groups from Brauer-Picard data

Run `tqft-mult-47-20260929-203755`, 14 of 14 slots (two emitter I/O failures
repaired), exit 0. The brief asked for the route of Grossman-Jordan-Snyder
(arXiv:1211.6414, Theorem 4.9): if the near-group C_p = Z_p + p is self-dual
(Izumi, arXiv:1512.04288, for every 2^G1 system) and Out(C_p) is trivial,
there are exactly two Z2-extensions of C_p by the module category
M_p = mod-C[Z_p]; for p = 3 the extension is Ostrik's category V (the 2221
subfactor, objects of dimension (sqrt 3 + sqrt 7)/2). GJS left the
outer-automorphism computation open for p > 3. Longest execution 316 s, peak
99 MB.

- **Parents.** Five complete N/F presentations PROVED: both orientations of
  C3 (`verification/0001`, `0002`; compare_matrix DISTINCT in 78 s) and the
  three Izumi source orbits of C5 (`verification/0003` to `0005`; 1,497 F
  coordinates each; literal degrees up to 8 and 16). No C7 realization was
  reached.
- **Out(C_p), exact but at research-report authority.** Sixteen label
  automorphisms tested across the five cases after quotienting natural
  isomorphisms: six equivalent-map witness classes and ten obstruction
  certificates (nonzero central-F obstructions to inversion). Reported groups:
  Out(C3) = 1 for both orientations (the known answer, Han's thesis); for C5,
  Out = Z2 for source 0 (bicharacter class 1: inversion has a full gauge
  witness) and Out = 1 for sources 1 and 2 (bicharacter class 2). GJS's
  hypothesis therefore holds for two of the three C5 categories and fails for
  the third.
- **Module category.** The pointed associator is trivial in every case, so
  A = sum_g g has coefficient-one multiplication with section 1/p. M_p has rank
  p + 1: the module T = A of dimension sqrt p and p character modules m_i of
  dimension d/sqrt p, that is (sqrt 3 + sqrt 7)/2 for p = 3 and (3 + sqrt 5)/2
  for p = 5. The module channels X T = sum m_i and X m_i = T + sum_j m_j have
  multiplicity one; the multiplicity p stays in X^2. The Morita dual has the
  self-dual ring Z_p + p (F-level self-duality was not constructed; Izumi's
  theorem is the backstop).
- **Extension ring.** Rank 2p + 2 (8, 12, 16 for p = 3, 5, 7), maximal
  multiplicity p, FP dimension 45 + 15 sqrt 5 for p = 5; two associative
  graded rings with right-action sign epsilon = +-1
  (m_i m_j = g^{i + epsilon j} + X). Neither sign was bound to an F-level
  gluing: the mixed and odd pentagon blocks (2,100, 11,158 and 34,968 unknown
  F entries after fixing the even block, maximal blocks 12, 30, 56) were not
  solved, so no extension was validated and no H^3 torsor representative was
  built.

**Operator check against Izumi.** Corollary 13.5 of arXiv:1512.04288 states,
for m = n, Out(C) = {theta in Aut(G) preserving the bicharacter and the data
a(g), b(g)}, and Izumi's Z5 example (before Example 13.9) notes that the
solution with a(g) = a(-g) and b(g) = b(-g) has Out(C) = Z2. Session 47's
F-symbol computation reproduces this: Z2 for the inversion-symmetric source
and trivial for the two conjugate sources. The result is therefore known, and
the campaign's Out tool is confirmed by an independent method. Existence of
exactly two Z2-extensions of each trivial-Out C5 follows from GJS Theorem 4.9
with Izumi's self-duality; the odd part M_5 is the odd sector of Izumi's
2^5 1 subfactor (Evans-Gannon Table 2 lists three Z5 systems, one per
source orbit). Explicit F-symbols of these rank-12 extensions were not found
in the literature. The extension solve is the next unit (session 48): p = 3 as
the control against Ostrik's V, then the two C5 sources with trivial Out.

## Session 46 (2026-09-29): the multiplicity-four model, complete

Run `tqft-mult-46-20260929-203501`, line 2, 6 of 10 slots, exit 0; longest
execution 783 s, peak 281 MB, under the operating rule adopted after the
session-44 stop. Everything is exact (no diagonalization, no numerics, no
ED); "PASSED" is a retained research check, not owner certification. The
session re-derived session 44's state and finished the excitation theory of
the Z4+4 string-net.

- **Input and tube algebra (PASSED).** 29 source checks, 65 Cuntz checks, 698
  F coordinates, 17,653 pentagon entries, 816 unitarity entries in 177 blocks,
  5 caps; tube dimension 88 with 2,176 products and 11,332 structure
  constants; centre dimension 28.
- **Idempotents and half-braidings (PASSED).** 28 primitive idempotents (784
  pairwise products, 28 rank-one corners, one sum-to-unit identity); the two
  quadratic corners of the 26-part checkpoint split inside the working field
  E = Q(zeta_96, t), t^2 = 2 + 2 sqrt 2, degree 64, without enlargement; 700
  half-braiding blocks with 58,368 entries; 784 Schur pairs; 28 ribbon twists
  matching the inverse rotation.
- **Modular data (PASSED).** Exact S and T with minimal field Q(zeta_32) of
  degree 16; S-unitarity, S^2 = C and (S T^{-1})^3 = C on 784 entries each with
  scalar 1; both Gauss sums 16 + 8 sqrt 2; central charge 0 mod 8; all 21,952
  Verlinde coefficients non-negative integers (18,696 zeros, 3,136 ones, 120
  twos). With d = 2 + 2 sqrt 2 the 28 anyons are: dimension 1 four times
  (twists 1, 1, i, i), d fourteen times (twist orders 2, 4, 8, 8, 32 x 4 with
  exponents 1; 3; 3, 5; 5, 13, 21, 29, each order-32 class twice), 1 + d four
  times (1, 1, i, i) and 2 + d six times (1, 1, 1, -1, -1, and order 4
  exponent 3). The four simple currents form Z4 with twists (1, i, 1, i) and
  both its metric and the conjugate metric have radical {0, 2} (32 checks),
  confirming session 27. Every non-invertible anyon contains X; the bulk
  fusion multiplicity is 2 while the input register has multiplicity 4.
- **Z2 condensation control (PASSED).** Condensing the boson g^2 gives rank
  14 with dimensions 1 (x2), 1 + sqrt 2 (x4), 2 + sqrt 2 (x4), d (x2),
  1 + d (x2), the dimensions of C(Z2, q) x SU(3)_5^ad, as arXiv:2412.20763
  Example 2.3.1 states; this is a dimension-level agreement, not a braided
  equivalence proof.
- **Hamiltonian (PASSED on declared patches).** Five-state edges and an XXX
  ququart; H = sum_v (1 - A_v) + sum_p (1 - B_p) with
  B_p = (sum_j B_p^{g^j} + d B_p^X)/(16 + 8 sqrt 2). Hexagon with boundary
  XX1111: 24 states, 144 nonzero B entries, 25 loop identities on 14,400
  entries, projector and Hermiticity checks on 576 entries, 6 vertex-face
  pairs. Adjacent patch with unit boundary: 44 states, 244 nonzeros per face,
  idempotence and commutator on 1,936 entries each, Hermiticity on 3,872, 20
  vertex-face pairs; joint projector dimensions (1, 4, 4, 35) give
  face-penalty gap 1 on the patch. The unrestricted hexagon count (474,496
  admissible states, 415,248,384 potential positions over 15,625 colourings)
  was given up.

Retained table, exact S and T, fusion rules and ledger:
`method-experiments/four-portable-ledger/v0001/experiments/0001`. With
sessions 24, 29 and 32 the campaign now holds exact multiplicity string-nets
with complete excitation data at m = 2, 3 and 4. The proposer's own
assessment: the explicit exact m = 4 model and certificate are the
contribution; the modular data and the identification are known.

## Session 45 (2026-09-29): soft symmetries of non-group-theoretical categories

Run `tqft-mult-45-20260929-201728`, 12 of 12 slots, exit 0. The brief
escalated deck-F card F1: does any campaign multiplicity category that is
neither group-theoretical nor covered by Edie-Michell's planar-algebra
results carry a nontrivial soft (braided) autoequivalence, that is an
invisible holonomy acting only on multiplicity spaces (Davydov
arXiv:1312.7466; Kobayashi-Barkeshli arXiv:2501.03314)? Four regenerated
parents received owner PROVED receipts (the reversed A1_16 local-module
category, both Ising^2/Z2 torsors, the twisted A4 doubles); the symmetry
computations are exact research reports. Format below: (fusion-level soft
group, braided soft group); Lie-algebra quotient dimension; field; F/R
equation counts.

| Case | Result |
|---|---|
| Vec(V4) | (Z2, -); 0; Q; 27/0: the expected H^2(V4, C^x), positive control |
| D(V4) | (order 64, trivial); 0; Q; 3,375/225: braided trivial as Davydov predicts |
| Rep(A4) | (Z2, trivial); 0; Q(zeta_12); 123/15: diag(-i, i) on the repeated 3 x 3 -> 3 channel is a nonnatural tensor autoequivalence that fails the braiding; Out_cl(A4) = 1 governs only the braided part |
| D(A4) | (open, trivial); 0; Q(zeta_12); 62,317/539: braided triviality from computed Out_2cl(A4) and the Bogomolov kernel |
| Z2+2 | (trivial, -); 0; 66/0: agrees with Edie-Michell |
| C3+3, both orientations | (trivial, -); 0; 263/0 each: small-block elimination forces U = tI with t^2 = 1, both signs natural; a presentation-specific certificate |
| reversed A1_16 local modules (s07) | (trivial, trivial); 0; Q(zeta_72); 5,525/97; identification with SU(3)_6/Z3 conditional |
| Ising^2/Z2 torsors (s04), both | (Z2, trivial); 0; Q(zeta_32); 17,276/371 each: the grading sign u_ab^c = (-1)^{g_1(a) g_2(b)} fixes all F, violates 96 R entries, is nonnatural at i07 x i11 -> i13; dimensions include 2 sqrt 2, so not group-theoretical |
| rank-22 A1_3^2/Z2 torsors (s03), both | (open, open); 0; Q(zeta_80), reduction mod 8081; 183,725/1,217: Lie minor rank 1,196 against natural dimension 21; finite groups not computed |
| A4 inflation torsors k = 1, 2 | (open, trivial); 0; Q(zeta_36); 62,317/539 each: conditional on the declared DPR/Lagrangian reduction |
| Z(C3+3) (s19, emitted) | NOT REACHED |

No nontrivial braided soft symmetry was found, so no gauging, isotope
candidate or SPT-decorated lattice model followed. The tensor-level Z2's on
Rep(A4) and the Ising^2/Z2 torsors are grading-induced and break the braiding;
they are not the object sought. For the unreached case the literature
decides: BrPic(C3+3) = Z2 (Grossman-Jordan-Snyder, Remark 4.11), and since
Z(C3+3) has the modular data of G2_3 x E6_1^rev the nontrivial braided
autoequivalence is inversion on the pointed Z3 factor, which permutes simple
currents and is therefore not soft. The executable gain is a soft-symmetry
census tool (small-block stabilizer elimination, exact finite solving, a Lie
layer through rank 22). The F1 door is closed for every tested case, with the
finite groups of the rank-22 gauging as the remaining unknown.

## Session 48 (2026-09-29): the extension solve, unresolved

Run `tqft-mult-48-20260929-211948`, 14 of 14 slots, exit 0; every execution
under 900 s and 4 GiB. The brief asked for explicit F-symbols of the
Z2-extensions E_p = C_p + M_p predicted by Grossman-Jordan-Snyder with
Izumi's self-duality: p = 3 as the control (Ostrik's V) and the two
trivial-Out Z5+5 sources. No complete presentation was obtained.

- **p = 3, both orientations, both signs epsilon.** 345 of 2,100 unknown
  coordinates derived directly (283 (C,C,M) blocks, 46 (C,M,g), 16 (M,g,h));
  4,424 (C,C,C,M) pentagon entries and 690 pointed-right entries replayed
  exactly; 1,755 coordinates remain. Target ring: rank 8, odd dimensions
  sqrt 3 and (sqrt 3 + sqrt 7)/2, maximal multiplicity 3.
- **p = 5, sources 1 and 2, both signs.** 1,883 of 11,158 coordinates per
  sign (1,551 (C,C,M), 236 (C,M,C), 96 (M,C,C) pointed-right blocks); module
  coherence and 7,532 pointed-right pentagon entries passed; 9,275 remain.
  Target rings: rank 12, FP dimension 45 + 15 sqrt 5, odd dimensions sqrt 5
  and (3 + sqrt 5)/2, maximal multiplicity 5. Source 0 (Out = Z2) was not
  attempted.
- **Where it stops.** The even block stays fixed; module injections use an
  explicit kernel basis with positive unitary normalization; the invertibles
  act on the right by character twists, which induces the Tambara-Yamagami
  seed beta = chi^epsilon; the right-X tensorators and the odd-odd bases with
  their residual gauge are unresolved. The affine elimination seeded by
  Tambara-Yamagami data stopped at nonlinear systems (816,582 remaining-family
  entries scanned per seed at p = 5); some seed and gauge branches gave scoped
  contradictions that establish no global obstruction for either sign. No
  H^3(Z2, C^x) torsor class was obtained. Partial coordinates live in the
  tower K(r, t, sqrt p) with r^2 = D and t^2 = d, degree bound 32, not a
  minimal field. The final consolidation execution failed a 32 KB output
  assertion, so the earlier per-execution reports are the retained evidence
  (`extension-module-blocks/v0001/experiments/0001` to `0004`,
  `extension-right-pointed/v0001/experiments/0001`,
  `extension-affine-bootstrap/v0001` and `v0002`).

The extension route is parked with its partial recouplings and solver
diagnostics; a second attempt needs a different parametrization of the
odd-odd blocks (for example through the Z2-de-equivariantization relation or
a conformal-embedding realization for p = 3) rather than more elimination.

## Session 49 (2026-09-29): multiplicity nine from the Haagerup island

Run `tqft-mult-49-20260929-214546`, 14 of 14 slots, exit 0; longest
construction execution 98 s, peak 224 MB. The physical guess: gauging the
invertible-line symmetry of an island turns its exotic associativity into
fusion multiplicity. Known background: Izumi (arXiv:1512.04288, Theorem 12.9
and Remark 12.10) and Gannon-Schopieray-Yadav (arXiv:2609.25185, Theorem 6.3)
prove that the Z3-equivariantization of a Haagerup category, the relative
centre with respect to its pointed part, is the near-group (Z3 x Z3) + 9;
Evans-Gannon give exactly one such system; the Haagerup F-symbols are
published (Osborne-Stiegemann-Wolf, Huang-Lin). No explicit F-symbols of the
multiplicity-9 near-group were found by the operator. Write s = sqrt 13 and
v = sqrt(6 + 6 s).

- **Haagerup control, PROVED (`verification/0001`).** Derived from the
  fusion rules and the transparent-ansatz pentagons without external tables:
  rank 6, multiplicity-free, 1,259 non-unit F coordinates over
  Q(sqrt((s - 3)/2), v) of degree 8; 46,494 pentagon entries and 594 unitary
  blocks replayed; the three non-invertible second indicators are +1; the
  exact associativity test excludes the algebras 1 + a^i r, which with the
  Grossman-Snyder classification identifies H3 (a research identification,
  not an owner equivalence).
- **The fold, PROVED (`verification/0002`).** The strict inner Z3-action
  read from the transparent F and the complete equivariant binary bases
  relative to Vec(Z3) only give (Z3 x Z3) + 9: rank 10, maximal multiplicity
  9, d_R = (9 + 3 s)/2, 11,693 F coordinates with 14 distinct values, largest
  block 90 x 90, field K_9 = Q(s, v, sqrt((s - 3)/6), sqrt(-3)) of degree 16;
  1,190,013 pentagon entries and 1,252 unitary blocks replayed exactly before
  submission. This is the campaign's largest verified multiplicity (the
  previous maximum was 5 at preflight and 4 verified).
- **Independent route, PROVED (`verification/0003`).** Session 17's exact
  Izumi solver extended to F_3^2: the split bicharacter diag(1, 2) with c = 1
  gives four exact source presentations over a degree-8 field, each passing
  109 source equations; session 18's Cuntz evaluation reconstructs a complete
  N/F with 11,693 coordinates (31 distinct values) over K_9, with 325 Cuntz
  image relations checked and the same pentagon replay. The `compare_matrix`
  of the two routes hit its 300 s limit, and a restricted gauge matched the
  pointed data but failed the RRR -> R preflight: no EQUIVALENT or DISTINCT
  claim yet. The nonsplit chart sweep stopped at a solver API error, which
  does not affect the split-form proof.
- **Register-to-bulk structure (research report
  `nine-register-bulk-audit/v0001/experiments/0001`).** Theta-graph state
  count 189, tube algebra dimension 423, central commutator rank 81 on 189
  diagonal variables, centre dimension 108 = 9 (9 + 3), as Evans-Gannon's
  rank formula predicts. The centre fusion maxima carried in the brief were
  1, 2, 2 at m = 2, 3, 4 and unmeasured at m = 9; the proposer's tentative
  bound max N_{Z(C)} <= ceil(m/2) predicts 5 there, the sharp test for
  session 50. (Correction, 2026-09-30: the m = 2 entry was an unmeasured
  operator-side value; session 61's exact Verlinde audit of the session-29
  centre gives 2, six coefficient-2 entries among 1,000, in agreement with
  Hong-Rowell-Wang arXiv:0710.5761 Section 2. The sequence is 2, 2, 2, 2.)

The proposer's assessment, which the operator shares: the existence theorems
are known; the contribution is an executable, measured route to explicit
verified multiplicity-9 data from an island, with the two-route equivalence,
the bulk fusion maximum and any novelty still open.

## Session 50 (2026-09-29): the multiplicity-nine model, stopped by the relay

Run `tqft-mult-50-20260929-223745`, exit 1 (the relay returned "server
overloaded" in the middle of the proposer's second method revision; the run is
a valid input, not a result). Before the stop the session had, in an 8 s
execution, rebuilt the theta-graph model from the session-49 F of
(Z3 x Z3) + 9 and confirmed the register-to-bulk sizes exactly: admissible
theta space 189, tube algebra 423, central commutator rank 81 on the 189
diagonal variables, centre dimension 108. It also re-validated the session-49
F as a control (PROVED in 48 s, `verification/0001`). No plaquette, pointed
sector or idempotent certificate was reached. Relaunched as session 51 with
session 50 attached.

### Operator literature check before sessions 51 and 52

The sharp test written into session 50's brief, a centre fusion maximum of 5
at m = 9 from the tentative bound max N_{Z(C)} <= ceil(m/2), is settled by
known theory, so the briefs were rewritten before relaunch:

- Gannon-Schopieray-Yadav (arXiv:2609.25185, Corollary 6.6) prove the ribbon
  equivalence Z(C^G) = Z(C) x Z(Vec_G) for an untwisted pseudo-unitary
  Haagerup-Izumi category C with G = Z/N odd: the crossed product C x| G is
  tensor equivalent to C x Vec_G through (X, g) -> (X alpha_g) x g because the
  action is conjugation and the pointed associator is trivial, and the centre
  is Morita invariant (Izumi, arXiv:1512.04288, Remark 12.10, observed the
  same factorization). For the session-49 near-group this reads
  Z((Z3 x Z3) + 9) = Z(H) x D(Z3): rank 12 x 9 = 108, the nine currents with
  the hyperbolic twists of D(Z3), and every dimension of the Haagerup double
  (1, 3 d_r + 1, 3 d_r + 2 four times, 3 d_r six times, 3 d_r = d_R) nine
  times; the modular data are Evans-Gannon's MD_{E,H} with E = G x G^ and
  |H| = 13.
- Evans-Gannon (arXiv:1208.1500, Proposition 7(b)) give every fusion
  coefficient of MD_{G,G'} in closed form; the largest possible value is 2
  (in N_{b,c,c} and N_{c,c,c}). Under their Conjecture 2, which GSY prove
  realized for the constructed ((Z/N)^2, N^2) family, the centre fusion
  maximum of every odd-n near-group double is at most 2.

Consequences recorded before any new measurement: the ceil(m/2) conjecture is
refuted at m = 9 by known theory (prediction 2, not 5); the register
multiplicity 9 of the folded island is invisible in the bulk beyond a
decoupled D(Z3) layer; the folded-island route therefore produces
high-multiplicity fusion categories and string-nets whose bulk is a stack of
known theories. Session 51 measures the centre maximum exactly from the tube
algebra as the test of the factorization at the level of fusion
multiplicities. The register-only lesson also motivates session 52 (the
register floor of a Morita class, below).

The operator's literature search for explicit F-symbols of the even-order
islands 3^{Z4} and 3^{Z2 x Z2} (Izumi, arXiv:1609.07604; Grossman-Izumi,
arXiv:1501.07679 for their centres' modular data) found none published; the
m = 16 folds stay a costed but unlaunched option.

## Session 52 (2026-09-29): the register floor of a Morita class

Run `tqft-mult-52-20260929-230444`, exit 0; every execution under 11 s. The
guess: a Levin-Wen string-net for a bulk B = Z(D) needs a vertex register of
dimension N_max(D), and a Morita move (same bulk, different D) changes it.
Define the **register floor** m_ess(B) = min N_max(D) over all fusion
categories D with Z(D) braided equivalent to B, equivalently over the
Lagrangian algebras L of B (D = B_L). It is a Morita invariant, hence a
property of the TQFT. Group-theoretical bulks have floor 1 (Vec_G^omega), and
so does the session-49 fold, Z(H) x D(Z3) with the multiplicity-free
representative H x Vec(Z3) (GSY Corollary 6.6). The question was whether the
other near-group bulks can shed their register.

- **Proof mechanism (exact integers).** A Lagrangian algebra
  L = sum_a L_a a must satisfy L_0 = 1, theta_a = 1 on its support,
  L_a <= d_a, sum_a L_a d_a = dim D and S L = L. The session enumerated every
  such vector on the campaign's exact centres (twist-one S columns from the
  verified F through the tube-algebra methods of sessions 24, 29 and 46; a
  fresh Z3+3 parent PROVED in-run). When the only survivor is the near-group's
  own vacuum vector, every D in the class has rank(D) = sum_a L_a^2 (from
  I(1) = L and F I(1) = sum_X X X*), the simple currents outside L map to
  distinct invertibles forming G, and the one remaining simple X has
  d_X = d and X^2 = sum_g g + n X by Frobenius reciprocity and the Q-linear
  independence of 1 and d: the fusion ring, hence the multiplicity n, is
  forced. Uniqueness of a vector forces the ring, not the associator.
- **Z(Z2+2), rank 10: floor 2.** One vector, the vacuum e0 + e8 + e9, rank
  sum 3; commutators 0/100 nonzero. The operator's pre-launch belief that the
  half-E6 near-group is Morita equivalent to the multiplicity-free even part
  of SU(2)_10 was wrong and the proposer refuted it by dimension
  (6 + 2 sqrt 3 against 12 + 6 sqrt 3). The rank-10 "E6 double" of
  Hong-Rowell-Wang therefore admits no multiplicity-free string-net: its
  register floor is 2.
- **Z(Z3+3), rank 18: floor 3.** One vector, e0 + e15 + e16 + e17, rank
  sum 4; commutators 0/324 nonzero. Two other dimension-feasible vectors fail
  S L = L. This is the exact counterpart of Evans-Gannon's remark (Section
  4.4) that MD_{G,G'} has a single monomial modular invariant.
- **Z(Z4+4), rank 28: floor in [1, 4].** Two vectors: the vacuum
  e0 + e24 + e25 + e26 + e27 (rank sum 5) and e0 + e17 + e18 + e24 + 2 e26
  (rank sum 8), both with 0/784 nonzero commutator entries. The second vector
  has overlap 4 with the vacuum, the rank of the module category
  mod-(1 + a^2) over the Z2 subgroup algebra, and its dimensions allow only a
  rank-8 partner with four invertibles and four simples of dimension
  1 + sqrt 2, the dimensions of a Z2-graded extension of the A7 even part
  3^{Z2} that cannot be the product 3^{Z2} x Vec(Z2) (whose centre has rank
  56). Session 53 builds that partner.
- **The Evans-Gannon family, conditional on their closed-form data and on
  near-group categorification (23 metric charts).** Cyclic n = 3, 5, 7, 11,
  13: one vector each, floor n. Cyclic n = 9: two vectors (rank sums 10, 18),
  floor in [1, 9]; Z3 x Z3 with the split (hyperbolic) form: eight vectors
  (rank sums 10, 10, 12, 12, 18, 18, 18, 18), the rank-18 ones being
  H x Vec(Z3), floor 1 as known; Z3 x Z3 with the anisotropic form: four
  vectors, all rank sum 10, floor 9. Cyclic n = 15: two vectors, both rank
  sum 16, both forcing the near-group ring, floor 15. Every survivor has
  S L = L exactly and vanishing Gauss/Fourier residuals.

The law the session conjectures: for odd cyclic squarefree n the near-group
bulk Z(Z_n + n) is register-essential with floor n; primality of n + 4 is
not needed, and several vectors need not lower the floor (n = 15). The
operator's reading of the table is sharper: the register is removable exactly
when n is a perfect square, through the index-sqrt(n) subgroup algebra (the
module category of rank sqrt(n) + sqrt(n) matches the overlap of the second
vector with the vacuum for n = 4 and n = 9), so that a square register
behaves as the junction space of a Z_{sqrt n} gauge field and a prime register
cannot be gauged away. The sharpest tests are the rank-8 partner of Z4+4
(session 53) and the rank-18 partner of cyclic Z9+9, whose F the campaign
does not have. For a modular B the session records the bound
m_ess(B x B^rev) = min over module categories M of N_max(End_B(M)) <= N_max(B)
(Mueger, Ostrik), so the rank-9 multiplicity-5 category SU(3)_9/Z3 has floor
in [1, 5] with no improvement established. The optional two-route comparison
(case 6) was not attempted for lack of slots.

Assessment shared by proposer and operator: Lagrangian-Morita theory and
Evans-Gannon's invariants are known; the register floor as an invariant, the
proved floors 2 and 3 on the campaign's own exact centres, the square-register
reading and the sieve (twist-one columns, bounded integer search, rank and
invertible-image constraints, construct only register-lowering duals) are the
candidate contributions; literature novelty is not established.

## Session 51 (2026-09-29/30): the multiplicity-nine model, resumed

Run `tqft-mult-51-20260929-230444`, 6 of 12 slots, exit 0; largest execution
423 s, peak 4.0 GB; no F revalidation, no numerics, no ED. Line 2's exact
string-net of the near-group (Z3 x Z3) + 9 (session 49's F, 11,693
coordinates over the degree-16 field K_9) with its test rewritten after the
operator's literature check: the centre is predicted to be Z(H) x D(Z3) (GSY
Corollary 6.6) with fusion maximum 2 (Evans-Gannon), not 5.

- **Sizes and plaquette algebra, PASSED.** Theta space 189, tube algebra 423,
  centre 108 (session 50). All 100 loop-fusion identities
  B^s B^t = sum_u N_st^u B^u over 3,572,100 entry positions, B^2 = B on
  35,721 positions, trace B = rank B = 108. The tube structure constants live
  in the degree-8 subfield Q(s, v, q) with s^2 = 13, v^2 = 6 + 6 s, q^2 = -3
  (92 distinct values, 62,946 nonzero constants).
- **Pointed sector, PASSED.** Exactly nine simple currents forming Z3 x Z3
  with metric q(x, y) = omega^{xy}: hyperbolic (trivial radical, five
  isotropic elements), the twists of D(Z3), as GSY Corollary 6.5 predicts for
  an untwisted fold. Nondegenerate monodromy forces a free action: twelve
  orbits of size nine (1,701 half-braiding entries, 810 tensor
  coefficients).
- **Central splitting, 54 of 108 PASSED; inventory complete.** Fifty-four
  primitive idempotents isolated over the degree-8 tube field (3,025
  orthogonality products, 55 parts summing to the unit); the residual part
  has central and regular dimension 54, supported on R only, so its 54 simples
  all have dimension delta. Dimension inventory exactly 1 (9), delta + 1 (9),
  delta + 2 (36), delta (54) with delta = (9 + 3 sqrt 13)/2, and the full twist
  multiset 1 (24), omega (15), omega^2 (15) and, for each r in
  {2, 5, 6, 7, 8, 11}, zeta_13^r (5), omega zeta_13^r (2), omega^2 zeta_13^r
  (2), obtained from exact polynomial identities and ranks 30, 12, 12 on the
  residual, not from diagonalization. All 108 dimensions and twists are
  nine-current products of a rank-12 inventory, as the factorization
  predicts; the specific identification with Z(H), the tensor-structure
  factorization, S and the modular identities were not reached.
- **Centre fusion maximum, NOT REACHED.** The residual rotation has two
  irreducible degree-6 factors over the tube field; the primitive 13th roots
  need a degree-48 compositum, and no enlarged-field tensor-fusion
  computation was attempted at moderate effort. The sequence stays
  m = 2, 3, 4, 9 -> 1, 2, 2, ?, with 2 the literature prediction.
- **Hamiltonian patch, PASSED (fixed-boundary scope).** Ten-state edges,
  nine-state registers at R-R-R vertices, H = sum_v (1 - A_v) +
  sum_p (1 - B_p) with B_p = (sum_g B_p^g + delta B_p^R)/D and
  D = (117 + 27 sqrt 13)/2; the RR1111 hexagon has 99 admissible states, 100
  loop identities, 9,801 projector and Hermiticity checks, projector rank 1,
  face-penalty rank 98 and exact face gap 1 from the projector identities.

The operator's conclusion: the m = 9 model is exact and certified up to the
centre splitting, and the bulk is confirmed to be a stack of Z(H) with D(Z3)
at the level of dimensions, twists and the free current action. The missing
fusion maximum is cheaper to obtain on the rank-12 island double Z(H) itself,
transferred through the known ribbon equivalence, than by a degree-48
splitting of the folded tube algebra; that is the next line-2 unit.

## Session 53 (2026-09-29/30): register removal at multiplicity four

Run `tqft-mult-53-20260929-233452`, exit 0; largest execution 212 s. The
guess from session 52's second Lagrangian vector: the four-dimensional
register of the near-group Z4+4 is removable by a Morita move through the
index-2 subgroup algebra, because a square register is the junction space of
a Z2 gauge field. Every step is exact; the complete N/F of the partner is
owner-verified, the Morita and bulk statements are exact research checks.

- **Subgroup algebra and modules, PASSED.** The pointed 3-cocycle of Z4+4 is
  identically 1, so A = 1 + a^2 is a connected separable algebra with
  coefficient-one multiplication and section m^dagger/2. Four simple right
  modules A, aA, X_+, X_- of normalized dimensions sqrt 2, sqrt 2, 2 + sqrt 2,
  2 + sqrt 2; all 80 internal Homs computed; the module rank 4 equals the
  overlap of the second vector with the vacuum.
- **The partner D' = A-A-bimodules, PROVED (`verification/0001`).** Rank 8,
  dimensions 1 (4), 1 + sqrt 2 (4), global dimension 16 + 8 sqrt 2,
  **maximum fusion multiplicity 1**; ring 1, g, h, gh, x, gx, hx, ghx with
  g^2 = h^2 = 1, gh = hg, xg = hx, xh = gx, x^2 = 1 + gx + hx (invertibles
  Z2 x Z2, x self-dual, gx and hx dual to each other); 1,527 non-unit F
  coordinates with 33 distinct literals over Q(i, t), t^4 - 4 t^2 - 4 = 0
  (degree 8); 36,385 pentagon entries replayed before submission.
- **The neutral component is not the A7 even part.** The unique nontrivial
  Z2-grading has trivial component C_0 with basis 1, a, r, ar where
  r^* = ar and r^2 = a + r + ar (dimensions 1, 1, 1 + sqrt 2, 1 + sqrt 2), the
  non-self-dual rank-4 ring of Larson's second family (arXiv:1401.1879,
  k = 1), not SU(2)_6^even as the brief guessed. D' is the crossed product
  of C_0 by the outer Z2 that swaps r and r^* (charge conjugation); its
  tensorator passed 224 F-gauge equations.
- **Bulk identity, PASSED (exact research).** The tube algebra of D' has
  dimension 192 and centre rank 28 (139,264 associativity triples); explicit
  centre transport through 1,792 half-braiding blocks and 784 Schur spaces
  gives exact agreement with session 46's Z(Z4+4): 784/784 S entries, 28/28
  twists, 28/28 dimensions. The transported vacuum vector is exactly session
  52's second vector (coefficients 1, 1, 1, 1, 2 at indices 0, 17, 18, 24, 26;
  squared norm 8, overlap 4 with the near-group vacuum).

Consequences. The register floor of the 28-anyon bulk Z(Z4+4) is 1: the
multiplicity-four Levin-Wen model of session 46 (five edge labels, a
four-dimensional register at every R-R-R vertex) and the multiplicity-free
model of D' (eight edge labels, no register) realize the same bulk; register
removal trades the vertex channel for a doubled edge alphabet. The operator's
dimension check, (8 + 4 sqrt 2)^2 = 186.51 = dim C(Z2, q) x SU(3)_5^ad,
together with arXiv:2412.20763's identification of the Z2 condensation of
Z(Z4+4), reads Z(Z4+4) as the charge-conjugation Z2-gauging of
C(Z2, q) x SU(3)_5^ad with Z(C_0) the condensed theory; session 54 tests
this exactly. The square-register law stays conjectural; its sharp odd test
is the rank-18 partner of cyclic Z9+9 through its order-3 subgroup, whose F
the campaign does not have. Known ingredients: Morita duality, the Lagrangian
correspondence, Izumi's self-duality, Evans-Gannon's prediction of a second
monomial invariant for square n; the explicit verified partner, its
multiplicity-freeness and the scoped floor are the campaign's deliverables,
with literature novelty unassessed.

## Session 54 (2026-09-30): island doubles and the register-free model

Run `tqft-mult-54-20260930-001244`, 11 of 12 slots, exit 0; exact arithmetic
only, no F revalidation of the parents, no numerics, no ED. Line 2 closes the
two loose ends of sessions 51 and 53 on the small side of the Morita moves.

- **The Haagerup double Z(H), exact, and the m = 9 fusion maximum.** From
  session 49's PROVED Haagerup F (1,259 coordinates, degree 8): theta space 45,
  tube algebra 171, centre rank 12, all twelve primitive idempotents (splitting
  over a degree-96 field), exact S and T in Q(zeta_39); dimensions 1, 3 d_r + 1,
  3 d_r + 2 (four), 3 d_r (six); twists 1 (four), omega, omega^2 and zeta_13^r
  for r in {2, 5, 6, 7, 8, 11}; half-braidings, ribbon traces, S^2 = C,
  (S T^-1)^3 = C, Gauss sums and Verlinde all PASSED; of 1,728 fusion
  coefficients 447 vanish, 1,241 equal 1 and 40 equal 2: **maximum 2**. The
  known ribbon equivalence Z((Z3 x Z3) + 9) = Z(H) x D(Z3) (GSY Corollary 6.6)
  transfers this to the fold: the centre fusion maximum at m = 9 is 2, the
  sequence is m = 2, 3, 4, 9 -> 1, 2, 2, 2 as the brief carried it (the m = 2
  entry is corrected to 2 by session 61), and all 108 dimensions and twists of
  session 51 are the nine-current products of this rank-12 inventory (PASSED).
  This is the exact measurement session 51 could not reach on the folded tube
  algebra, obtained where it is cheap.
- **The neutral component C_0, PROVED (`verification/0001`), and its double.**
  The rank-4 trivially graded component of session 53's partner (163 F
  coordinates) received its own owner receipt; theta 24, tube 48, centre 14,
  exact S and T in Q(zeta_8), Verlinde maximum 2 (20 twos in 2,744). Its
  modular data match C(Z2, q) x SU(3)_5^ad with q(1) = i simultaneously in S
  (196 entries) and T (14 twists), the A2 generator being the declared
  comparison hypothesis, with the exact dimension identity
  2 (48 + 32 sqrt 2) = (8 + 4 sqrt 2)^2. So Z(Z4+4) is, at the modular-data
  level, the Z2 charge-conjugation gauging of the semion times SU(3)_5^ad, the
  gauging realized by the crossed product C_0 x| Z2 = D'; arXiv:2412.20763's
  condensation statement is the same fact read downward.
- **The register-free model of the 28-anyon bulk, PASSED.** The
  multiplicity-free string-net of D': theta 72, tube 192, centre 28, all
  idempotents, exact S and T over Q(zeta_32), Verlinde maximum 2 (120 twos in
  21,952); rank, dimension and twist pairs, duality and fusion histogram match
  session 46's Z(Z4+4), and the vacuum vector is e0 + e17 + e18 + e24 + 2 e26
  under session 53's matching with S L = L and T L = L. Hamiltonian
  H = sum_v (1 - A_v) + sum_p (1 - B_p), B_p = sum_x d_x B_p^x / (16 + 8 sqrt 2)
  on eight-state edges with no vertex register: 64 loop-fusion identities over
  331,776 entries, B^2 = B, trace 28; a hexagon with 72 admissible states,
  41,472 dual-adjoint checks, projector and Hermiticity at 5,184 entries each,
  1,572,864 vertex-projector checks, exact fixed-boundary face gap 1. Eight
  edge labels replace five labels plus a four-dimensional R-R-R register; no
  total Hilbert-space compression is claimed.

Not reached: a fresh simultaneous S relabelling to session 46's historical
ordering (session 53's transport stands), a measured adjacent-face commutator
(global commutation rests on the spherical theorem), and the optional A7-even
comparison. Assessment: the transfer theorem, the Evans-Gannon bound and the
condensation identification are known; the exact Haagerup-double fusion
maximum, the PROVED rank-4 category with its exact modular-data match, and the
explicit register-free model are the line-2 deliverables.

## Session 55 (2026-09-30): the odd test of the square-register law

Run `tqft-mult-55-20260930-001447`, 14 of 14 slots, exit 0; largest execution
790 s (the first degree-12 source solve, which tripped a report-size guard and
was redone chart by chart). The first odd case of the law: the cyclic
near-group Z9+9, whose double has, conditional on Evans-Gannon's data, exactly
two Lagrangian vectors (session 52), and its Morita partner through the
order-3 subgroup algebra.

- **Cyclic Z9+9, PROVED (`verification/0001`).** Session 17's exact Izumi
  solver extended to Z9: the two bicharacter classes {1, 4, 7} and {2, 5, 8}
  with refinements a_k(g) = zeta_9^{4 k g^2}, every b(g) exact, source field of
  degree 24, the second source the conjugate relabelling of the first. Session
  18's Cuntz evaluation then gave the complete N/F: rank 10, nine invertibles
  forming Z9, one R with d_R = (9 + 3 sqrt 13)/2, maximal multiplicity 9,
  11,693 F coordinates (122 distinct values, individual literals of degree at
  most 24 in a degree-48 field), 1,190,013 pentagon entries and 1,252 unitarity
  blocks replayed before submission. This is the campaign's second verified
  multiplicity-9 category and, unlike session 49's fold, has no known stack
  structure in its bulk (Evans-Gannon's MD_{Z9, Z13}).
- **The partner through A = 1 + a^3 + a^6, PROVED (`verification/0002`).**
  Trivial restricted cocycle, coefficient-one multiplication, section
  m^dagger/3; six simple right modules (three coset modules of normalized
  dimension sqrt 3 and three character summands of R of dimension
  d_R/sqrt 3), all internal Homs; the A-A-bimodule category has rank 18, nine
  invertibles and nine simples of dimension (3 + sqrt 13)/2 (the dimension
  list of H x Vec(Z3), though the bulk differs), global dimension
  (117 + 27 sqrt 13)/2, **maximal fusion multiplicity 1**, 36,989 F
  coordinates in the parent's degree-48 field, 3,614,797 pentagon entries
  replayed, then owner-verified. Both validations stopped only at the
  uncomputed global identity.
- **Bulk comparison, conditional.** The Morita theorem applied to the checked
  algebra gives Z(partner) = Z(Z9+9) as a research conclusion (no separate
  owner centre receipt); the tube algebra, idempotents and twists of either
  side were not computed in the 14 slots. Under Evans-Gannon's modular data
  the enumeration reproduces centre rank 108, the two vacuum vectors and their
  overlap 6, the rank-18 vector being
  sum_{h in {0, 3, 6}} (a_h + b_h) + 2 (c_{0,3} + c_{0,6} + c_{3,6}).

Consequence: m_ess(Z(Z9+9)) = 1 at research level, without the modular-data
hypothesis. The square-register guess now holds in both computed square cases
(n = 4 through the Z2 algebra, n = 9 through the Z3 algebra) and the folded
(Z3 x Z3) + 9 (known); the non-square obstruction is proved only where the
exact centres were enumerated (n = 2, 3) and conditional elsewhere. Line 2's
proposed next model is the 18-label register-free string-net against the
10-label multiplicity-nine model. Known ingredients: Izumi's existence and
Cuntz construction, Evans-Gannon's two Z9 systems and their second invariant,
Morita duality; the campaign's deliverables are the explicit verified cyclic F,
its explicit verified multiplicity-free partner and the measured first odd
test, with literature novelty unadjudicated.

## Session 57 (2026-09-30): is bulk multiplicity register-essential?

Run `tqft-mult-57-20260930-011735`, 14 of 14 slots, exit 0; largest execution
53 s, largest validation 178 s. The register floor was extended from
near-group doubles to the campaign's genuinely modular multiplicity-2
categories, whose multiplicity comes from fixed-point resolution rather than
from a vertex register. For a modular B the bulk is B x B^rev (Mueger) and its
Morita representatives are the duals End_B(M) over module categories M
(Ostrik). The session re-proved the three parents in-run and rederived their
exact ribbon data before enumerating.

- **SU(3)_6/Z3 (rank 6, multiplicity 2; session 07): floor 2.** Double of
  rank 36, twist-one support 12, exactly six necessary vectors, all
  graph-type (the S3 of relabellings of the three resolved fixed-point
  labels m1, m4, m5, one of them the canonical diagonal), each of rank sum 6
  and each forcing B's own ring, dimensions and single invertible. No
  non-graph vector survives.
- **The reversed A1 level-20 local modules (rank 7, multiplicity 2; session
  10): floor 2.** Double of rank 49, support 9, two vectors, both graph-type
  (identity and the swap of the two resolved labels), rank sum 7, forcing B's
  ring.
- **The rank-14 bilayer neutral sector (sessions 02/03): not a modular bulk.**
  Fresh R-derived data show a nontrivial transparent boson with twist 1 and
  S of rank 10; the sector is premodular (the neutral equivariantization,
  not the full rank-22 gauging), so no double enumeration applies. The
  operator's brief was wrong to list it.
- **Control, Z(C_0) = C(Z2, q) x SU(3)_5^ad (rank 14; session 54): floor 1.**
  Support 4, one vector of rank sum 4 forcing exactly C_0's ring
  (g^2 = 1, g x = x^* , x^2 = g + x + x^*, x x^* = 1 + x + x^*), realized by
  C_0's vacuum; the semion maps to g. The crossed product D' of session 53 is
  not a Morita partner of C_0 (centre ranks 28 and 14).
- **Control double, SU(3)_5^ad x its reverse (rank 49): floor 2.** Support
  13, three vectors: two graph-type of rank sum 7 and one non-graph vector
  L = (1 + X_22) x (1 + X_22) + (X_03 + X_30) x (X_03 + X_30) of rank sum 8,
  whose Gram-forced partner has dimensions 1, 1, d, d, d, d, d^2, d^2 with
  d = 1 + sqrt 2 and a coefficient 2 in c^2 = 1 + a + ga + b + gb + 2c + 2gc,
  so it does not lower the multiplicity; the theorem-specified partner is the
  diagonal Z2 quotient of C_0 x C_0^op (ring matched exactly, no new F
  certified).

All S L = L, T L = L and rank-one commutator residuals vanish (216, 98, 14 and
147 vector entries; 7,776, 4,802, 196 and 7,203 commutator entries). Lower
bounds use adjunction (rank D = sum L_a^2), invertible images, dimension
exhaustion and a strengthened norm-one Gram peeling; upper bounds are known
representatives. Results: m_ess(B x B^rev) = 2 for all three modular
multiplicity-2 categories, while m_ess(B x semion) = 1 for B = SU(3)_5^ad
because stacking a pointed category changes the Morita class, not the register
inside the old bulk (C_0 has dimension 8 + 4 sqrt 2, SU(3)_5^ad x semion as a
fusion category 96 + 64 sqrt 2). The session states a sufficient rigidity
criterion: a pseudo-unitary modular B with no nontrivial connected etale
algebra has only graph-type Lagrangian algebras in B x B^rev, hence
m_ess = N_max(B), independently of the fixed-point origin of the multiplicity;
along resolved WZW families the register is conjectured to persist except at
exceptional quantum-subgroup boundaries whose forced rings actually lower
N_max. Sharpest next test, costed: SU(3)_9/Z3 (rank 9, multiplicity 5) with
the E9 exceptional quantum subgroup: double of rank 81, support 25, eleven
affine directions after the vacuum fix; the enumeration fits one short slot,
while a full recoupling validation would carry about 297 million pentagon
entries.

Assessment: Mueger, Ostrik, the Lagrangian correspondence and Ocneanu's
exceptional quantum subgroups are known; the exact floors 2, 2, 2, 1 and the
reusable Gram-floor sieve are the campaign's evidence, with no novelty or
owner floor certificate claimed.

## Session 56 (2026-09-30): the register-free model at multiplicity nine, first pass

Run `tqft-mult-56-20260930-011735`, 4 of 12 slots, exit 0; largest execution
573 s, peak 411 MB. Line 2's string-net of session 55's rank-18 partner D9 of
the cyclic near-group Z9+9 (multiplicity-free, 36,989 F coordinates in a
degree-48 field), the register-free twin of the ten-label multiplicity-nine
model.

- **Sizes and field, PASSED.** Theta space 405, tube algebra 1,539, centre
  108 by exact commutator rank (1,431 = 1,134 + 297; 24,948 equations;
  166,212 basis-centre commutators replayed). The 331 distinct tube constants
  generate a degree-24 subfield Q(zeta_9, sqrt 13, v) of the degree-48 F
  field, with no sqrt(d_R) component; the F reconstruction (36,989
  coordinates), weighted Gram identities (16,038 blocks) and inverse-F
  products (77,274 entries) were replayed exactly.
- **Plaquette algebra, PASSED.** All 324 identities
  B^s B^t = sum_u N_st^u B^u over 53,144,100 matrix positions; B^2 = B with
  trace B = rank B = 108 on the 405-state theta space.
- **Pointed sector, PASSED.** Nine dimension-one central objects forming Z9
  with q(h) = zeta_9^{7 h^2} and b(h, k) = zeta_9^{5 h k}, trivial radical,
  free action with twelve orbits of size nine (5,103 half-braiding checks).
  This cyclic current group cannot contain Z3 x Z3, so the bulk of Z9+9 is not
  the stack Z(H) x D(Z3) of the folded (Z3 x Z3) + 9: two verified
  multiplicity-9 near-groups with the same dimensions and different bulks.
- **Not reached.** Primitive idempotents (0 of 108), dimensions, twists, S,
  T, the Verlinde maximum, the vacuum-multiplicity vector (rank sum 18
  expected), the hexagon certificates of the 18-label Hamiltonian
  H = sum_v (1 - A_v) + sum_p (1 - B_p), B_p = sum_x d_x B_p^x / D with
  D = (117 + 27 sqrt 13)/2, and the register-9 sizes of Z9+9 itself. The
  session stopped at slot 4 on a checkpoint defect (the oversized B matrix
  had been omitted from the checkpoint that the continuation needed), an
  implementation failure, not an algebraic one; it used no fifth slot.

Relaunched as session 59 with the checkpoint lesson, the cheap vacuum-sector
dimension test (the trivial-label tube subalgebra has dimension
sum_a L_a^2 = rank of D9 = 18, no splitting needed), the hexagon certificates
and the register-9 sizes as targets.

## Session 58 (2026-09-30): the E9 test on the rank-9 multiplicity-5 bulk

Run `tqft-mult-58-20260930-015158`, six executions, exit 0; largest execution
10.7 s, peak 0.49 GB; no F constructed. The sharpest test named by session
57: does the exceptional quantum subgroup of SU(3) at level 9 (the (E6)_1
conformal embedding) lower the register of B = SU(3)_9/Z3, the campaign's
rank-9 multiplicity-5 modular category (Ng-Rowell-Wen's rank-9 datum)? The A2
quantum-group generator and the Z3 fixed-point resolution are the declared
hypothesis throughout, since B's 446,234 F coordinates were never validated.

- **Modular data of B, exact under the hypothesis.** Rank 9 as six free
  triality-zero Z3-orbits plus three resolved copies of the fixed point (3,3)
  (the brief's orbit count was wrong); dim B = 336 + 192 sqrt 3, central
  charge 6, N_max = 5; S, T, Gauss sum, 729 Verlinde entries and 6,561
  associativity checks with zero residuals.
- **The rank-81 double, enumerated exactly.** Twist-one support 25, eleven
  affine directions after the vacuum fix, 49 necessary Lagrangian vectors:
  48 graph-type of rank sum 9 (each forcing B's own ring, maximum 5) and one
  exceptional vector L = (1 + U) x (1 + U) + 2 V x V with U = [(4,4)],
  V = [(2,2)], coefficients 1, 1, 1, 1, 2, rank sum 8, diagonal overlap 4. A
  closed-form parametrization of the solution set (a free integer t in
  {0, 1}) reproduces the bounded enumeration. No second exceptional vector
  exists; the two Evans-Pugh cell systems are neither distinguished nor
  identified by the vector.
- **The exceptional partner, ring forced.** The connected etale algebra
  A = 1 + U (dimension 8 + 4 sqrt 3, local modules the pointed (E6)_1 of rank
  3, separability theorem-backed) has four right modules of normalized
  dimensions 1, 1, 1, d with d = 3 + 2 sqrt 3 and ring rho^2 = 1 + g + g^2 +
  6 rho; the A-A-bimodule partner has rank 8, dimensions 1, 1, 1, d, d, c, c,
  c with c = 7 + 4 sqrt 3, invertible group Z3, and the complete ring
  a^2 = G + 6a, b^2 = G + 6b, ab = C, a c_i = b + 2C, c_i c_j =
  g^{i-j} + 2a + 2b + 4C (G = 1 + g + g^2, C = c_0 + c_1 + c_2), all 4,096
  associativity entries passing, Grothendieck algebra C^4 + M_2(C): **maximal
  multiplicity 6**, above B's own 5.

Result: m_ess(B x B^rev) = 5, conditionally exact, the strongest
register-essential case in the campaign; the E9 quantum subgroup concentrates
the fusion channels into a coefficient-6 near-group-like sector instead of
spreading them, so "exceptional subgroup implies register drop" fails and the
rigidity criterion of session 57 (no nontrivial etale algebra) is sufficient
but not necessary. The campaign's floor table now reads: Z2+2: 2; Z3+3: 3;
Z4+4, Z9+9, (Z3 x Z3)+9: 1; the three session-57 modular doubles: 2; Z(C_0):
1; the SU(3)_9/Z3 double: 5 (conditional). Sharpest next test, preflighted:
E21 (SU(3)_21 in (E7)_1): rank 31, maximum 17, double rank 961, support 109;
enumeration and Gram forcing only, since a recoupling validation would carry
23.8 billion F coordinates. Physically, this Morita class cannot remove its
vertex registers.

## Session 60 (2026-09-30): the concentration law, refuted at E21, E6 and E8

Run `tqft-mult-60-20260930-022757`, twelve executions, exit 0; largest
execution 30 s (the level-28 modular checks, which hit the operating guard
once and were resumed from a checkpoint) and 3.6 GB peak; no F constructed.
A wild guess with its prediction fixed before the decisive computation. The
guess (the concentration law): within one Morita class the global dimension
is fixed, so a member of lower rank has larger objects and more channels per
triple; vertex registers are concentrated channels, hence the maximal fusion
multiplicity should be non-increasing in the rank, the register floor should
sit at a Lagrangian vector of maximal rank sum, and an exceptional vector of
rank sum below rank B should never lower the register. Every campaign case
up to session 58 was consistent (Z4+4: 5 -> 4, 8 -> 1; Z9+9: 10 -> 9,
18 -> 1; E9: 8 -> 6, 9 -> 5).

- **E21, conditional on the A2 generator and the Z3 resolution.** B21 =
  SU(3)_21/Z3 (28 free triality-zero orbits plus the resolved (7,7)): rank
  31, N_max 17, field Q(zeta_24) of degree 8 (not the naive degree 32);
  unitarity, S^2, the modular relation, the dimension character, 923,521
  associativity entries and 29,791 Verlinde coefficients with zero residual.
  The rank-961 double, enumerated on its 109 twist-one coordinates (2,352
  exact rows, affine dimension 11, no 961 x 961 cyclotomic S built): exactly
  13 necessary vectors, twelve graph-type of rank sum 31 and one non-graph
  vector of rank sum 32 with diagonal overlap 8, the descended (E7)_1 vacuum
  A = [(0,0)] + [(4,4)] + [(6,6)] + [(10,10)] (connected, twist-free,
  dim(A)^2 = dim B21 / 2, local modules the pointed rank-2 (E7)_1 with twist
  -i). **Prediction recorded before forcing: 32 > 31, so the law predicts
  partner N_max <= 17.** Result: eight right modules (dimensions 1, a, b, c
  each twice in w = 2 cos(pi/12), N_max 3), and the A-A-bimodule ring fully
  forced with 32 simples and two invertibles, 1,048,576 associativity and
  923,521 Gram entries passing, an independent diagonal-Z2 quotient matching
  all 32^3 coefficients: **N_max = 18**, visibly 3 x 3 + 3 x 3. The
  conditional floor of the multiplicity-17 bulk is 17, attained at rank 31,
  while its unique maximal-rank vector forces 18.
- **SU(2) calibration (A1 generator hypothesis).** The E6 partner of
  SU(2)_10 has 6 right modules and 12 bimodule simples with N_max 2 against
  the bulk's (11, 1); the E8 partner of SU(2)_28 has 8 right modules and 32
  bimodule simples with N_max 8 against (29, 1); both violate the law. The
  D-type vector at level 4m has rank sum 4m + 4 against the diagonal 4m + 1
  and 2m + 2 right modules.
- **PROVED-bulk controls (no hypothesis).** Z(Z4+4): (5, 4), (8, 1);
  Z(Z9+9): (10, 9), (18, 1); Z(C_0): (4, 1) unique; the folded bulk
  Z(H) x D(Z3): (10, 9) twice, (12, 2) twice, (18, 1) four times; E9
  (conditional): (8, 6), (9, 5). No violation among the proved controls. Two
  scope corrections: session 55 proves the Z9+9 / D9 pair and floor 1 but
  not an exhaustive binding of the Evans-Gannon chart to the tube algebra;
  and the SU(3)_5^ad double of session 57 is not graph-only, its vectors
  being (7, 2) twice and (8, 2) once.

Verdict: the concentration law is false in three independent cases; rank
controls neither the peak multiplicity nor the floor, and maximal-rank-only
screening for register-free partners is unsound. Channel overlap and
quotient identifications can raise the register while the rank grows. The
narrower assertion that lower-rank exceptional vectors never lower registers
is untested by a counterexample and stays open. What survives as the search
method: certify an intrinsic register by auditing every necessary vector
with Gram forcing, never by rank; the reverse moves D9 -> Z9+9 and
D' -> Z4+4 remain constructions of high multiplicity, but a rank drop is not
what makes them work. Sharpest next test named by the session: owner-level
transport of the SU(2)_10 / E6 algebra with an N/F verification of the E6
dual (17,763 non-unit F, 1,422,161 pentagon entries). Durable report:
`e-twenty-one-independent-audit` v2, report v0002/0001.

## Session 59 (2026-09-30): the register-free model at multiplicity nine, completed

Run `tqft-mult-59-20260930-015830`, eleven executions in eleven of twelve
slots, exit 0; largest execution 198 s, peak 0.45 GB; exact arithmetic
only, no diagonalization, no floating point, no lattice ED. Session 56's
continuation after its checkpoint defect: the oversized plaquette matrix was
recomputed from the checkpointed tube data instead of being reloaded.

- **Vacuum sector, PASSED.** The unit-labelled tube corner has dimension 18
  (the rank of D9, as the vacuum vector's rank sum predicts), commutator
  rank 9 and centre dimension 9, not the 12 of session 55's labelling
  guess: complex decomposition C^6 + M_2(C)^3, vacuum multiplicities six
  ones and three twos (6 + 3 x 4 = 18). All nine vacuum-supported sectors
  were isolated: three each of dimensions 1, delta + 1 and delta + 2 with
  delta = (9 + 3 sqrt 13)/2. The Evans-Gannon label assignment was not
  reached.
- **Hexagon certificates of the 18-label Hamiltonian, PASSED.** Boundary
  colouring (p0, p0, p0, p0, x0, x0), 45 admissible states, D = (117 + 27
  sqrt 13)/2: all 324 loop-fusion identities over 656,100 positions; the
  projector B^2 = B on 2,025 entries with rank and trace 1; Hermiticity in
  the exact positive metric transported to an orthonormal basis; 36,450
  loop-adjoint entries; 270 vertex/face support constraints over six
  vertex-face pairs; the face penalty (1 - B)^2 = 1 - B of rank 44 with
  exact gap 1. Not reached: a direct adjacent-face commutation test (global
  commutation rests on the spherical pentagon theorem; no thermodynamic gap
  equality is claimed). The complete patch and all 18 loop matrices were
  checkpointed, reloaded and replayed. Register trade in words: ten labels
  with a nine-dimensional R-R-R register against eighteen labels with none,
  no total Hilbert-space compression claimed.
- **Register-9 sizes of the cyclic Z9+9 model, PASSED.** Theta space 189,
  tube algebra 423, centre 108 by exact commutator rank 315 = 234 + 81
  (38,961 compatible products, 95,256 nullspace equations replayed), the
  same sizes as the folded (Z3 x Z3)+9 model of session 51.
- **Central idempotents, PARTIAL, and a provenance correction.** Fifteen of
  108 primitives isolated over the measured degree-24 field Q(zeta_9, sqrt
  13, v): dimensions 1 (nine), delta + 1 (three), delta + 2 (three); twists
  1 (nine), zeta_9 (two), zeta_9^4 (two), zeta_9^7 (two), every dimension
  and twist replayed from corner ranks and the corrected inverse rotation.
  Session 62's provenance audit, confirmed against the splitting method's
  own inputs (base = session 56's D9 replay, centre ranks 1,134 + 297, tube
  constants 635,688), shows these were split in the REGISTER-FREE model's
  centre, not in the register-9 tube of dimension 423: they extend session
  56's nine currents by the six vacuum sectors of dimensions delta + 1 and
  delta + 2, all within one route. The register-9 model has sizes only and
  no idempotent yet, so the two routes are compared by sizes and global
  dimension alone; no sector bijection or S/T match exists. (The record
  first written for this session claimed a cross-check; that claim is
  withdrawn.) Gave up on the full splitting after three splitting slots on a
  genuine field obstruction: on a central-rank-54 projector the winding W
  satisfies W^117 = 1 and Phi_13(W^9) e = 0, so splitting it needs the
  primitive 13th roots, which with zeta_9 generate a degree-72 field outside
  the degree-24 working field (Evans-Gannon's 54 sectors of dimension delta
  carry Z13 quantum numbers); 39 further sectors, including a rank-3 block
  not separated by the chosen winding, stay unresolved.

Durable ledger: `cyclic-resumed-ledger`, report v0001/0001. Both models of
the rank-108 bulk now have exact sizes on record, the register-free one with
its Hamiltonian certificates; the complete splitting of the centre over the
degree-72 field, and any idempotent of the register-9 model, are the open
line-2 items.

## Session 62 (2026-09-30): the centre of the half-E6 near-group as a fusion category, and a corrected premise

Run `tqft-mult-62-20260930-030848`, seven executions in seven of twelve
slots, exit 0; largest execution 18 s, peak 0.11 GB; exact arithmetic only.
Line 2's task was the explicit F of the rank-10 centre B = Z(Z2+2) as a
fusion category, the string-net input for the mirror bilayer of the half-E6
phase, on the operator's premise that N_max(B) = 1 (the campaign's old
"m = 2 gives 1" entry). The premise was false.

- **The fusion ring of Z(Z2+2), exact.** From session 29's tube idempotents
  and half-braidings (90 tensor blocks, 30 unitary half-braidings replayed):
  all 1,000 direct central Hom dimensions agree with the Verlinde
  coefficients, independently replayed in a second arithmetic
  implementation; histogram 762 zeros, 232 ones, 6 twos, so **N_max = 2**,
  with witness s_7 s_9 = s_1 + s_2 + s_3 + 2 s_9 where s_7, s_9 underlie
  g + rho and 1 + g + rho (Hom system of 52 equations in 9 variables, rank
  7); 10,000 ring-associativity identities pass. This agrees with the
  Hong-Rowell-Wang / Izumi fusion table (U W = X_1 + X_2 + X_3 + 2 W, W W =
  1 + Y + X_4 + X_5 + 2 U + 2 V) and with session 61's audit.
- **The centre-F extractor, stopped at a field obstruction.** All 244 raw
  channel injections retained; 228 isometries and 89 of 100 product
  resolutions normalized; 16 normalization radicals unresolved, the first
  being a 5 x 3 injection with Gram scalar (22 + 12 sqrt 3)/13 whose
  square-root polynomial is irreducible over the measured degree-32 working
  field Q(3^{1/4}, sqrt 2, i, sqrt(1 + sqrt 3)), so the normalization needs
  degree 64 and the minimal F field is unknown. Of the 16,125 non-unit F
  coordinates required (largest block 12 x 12), none was assembled; no
  candidate, no validation, no R. Gave up at the six-slot cutoff.
- **The mirror-bilayer model.** Multiplicity-aware theta space 256 and tube
  dimension 792 (combinatorial counts); the centre rank 100 is Mueger's
  theorem, not a measured commutator rank; no plaquette, projector,
  Hermiticity, face-gap or hexagon certificate reached. The register trade
  the brief proposed (two dimension-2 layer registers against ten labels
  with none) is not achieved with this input: the multiplicity-two channels
  of B keep a dimension-2 register, which is exactly session 61's exact
  floor 2 for this bilayer. Another Morita representative is not excluded.
- **Provenance audit of session 59 (the correction recorded above).** The
  fifteen split idempotents come from the rank-18 register-free D9 tube,
  not from the register-9 tube; the two routes agree on the bulk rank 108
  and the global dimension only.

Method lesson: neither modularity nor mirror pairing implies a
multiplicity-free centre; compute the Verlinde maximum before promising a
register-free model. Durable ledger: `mirror-bilayer-stop-ledger` v1,
report v0001/0001; ring and projections in `centre-multiplicity-audit` v1,
report v0001/0001.

## Session 61 (2026-09-30): registers under stacking

Run `tqft-mult-61-20260930-030848`, twelve executions, exit 0; every
execution under 3 s, peak 0.10 GB; no F constructed. Three guesses with
their predictions on file before the enumerations, on the two PROVED
register-essential near-group bulks B2 = Z(Z2+2) (rank 10, floor 2) and
B3 = Z(Z3+3) (rank 18, floor 3), with exact S and T replayed from sessions
29 and 24 and the abelian doubles D^omega(Z_n) in Dijkgraaf-Pasquier-Roche
closed form. (A) Mirror cancellation: since B x B^rev = Z(B) (Mueger), the
floor of the mirror bilayer is at most N_max(B), the Verlinde maximum of
the bulk as a fusion category. (B) Ancilla absorption: a register is a
gauge charge that an abelian gauge-theory layer can absorb when it carries
an anyon pairing with the bulk's current into a boson. (C) Distinct
registers multiply.

- **The premise of (A) fails at n = 2.** The exact Verlinde audit gives
  N_max(B2) = 2 (six of 1,000 coefficients, witness N_{7,9}^9 = 2; the
  campaign's old "m = 2 gives 1" entry is corrected above) and N_max(B3) =
  2; both S nondegenerate; the same-chirality stack B2 x B2 is a different
  bulk from the mirror (different twist multisets).
- **The floor table, all vectors enumerated on the twist-one support and
  Gram-forced** (P/NP = product/non-product vectors; pairs = (partner rank,
  maximal multiplicity)): B2 x B2^rev: rank 100, support 20, 4 vectors
  (1/3), two graph shadows (10, 2) and one (12, 2), floor **2**; B2 x B2:
  rank 100, support 13, 2 vectors, the non-product (12, 2) realized by the
  diagonal algebra 1 + (g, g) in (Z2+2) x (Z2+2), floor **2**; B3 x B3^rev:
  rank 324, support 48, affine dimension 4, field degree 12, 5 vectors
  (1/4), two graph shadows (18, 2) and two (24, [3, 4]), floor **2**, the
  first strict register decrease under stacking (3 per layer); B2 x toric
  code: 3 vectors (2/1), the fermion-pairing partner (6, 2), floor **2**;
  B2 x double semion: product only, floor 2; B3 x D(Z3): 4 vectors (2/2),
  partners (12, 3), floor **3**; B3 x D^omega(Z3), both twists: product
  only, floor 3; B2 x B3: rank 180, one vector, floor **6**. The half-E6
  rank-12 partners needed residual factorization, dimension exhaustion and
  a parity argument beyond ordinary peeling to force maximum 2.
- **Predictions.** (A) fails at n = 2 and holds as a strict drop 3 -> 2 at
  n = 3; (B) the twist-and-order pairing rule predicted the existence of
  non-product vectors correctly in all five ancilla stacks, but no ancilla
  lowered a floor; (C) held for the one mixed pair, not as a theorem.

What survives: m_ess(B x C) <= m_ess(B) m_ess(C) and m_ess(B x B^rev) <=
N_max(B), with strict submultiplicativity in one case and no absorption.
The construction reading: for a mirror stack use the fusion category
underlying B as the string-net input (register 2 here, not 0); for B2 x B2
use the diagonal-subgroup bimodule dual. A register-free construction needs
a realized multiplicity-free partner, and none occurs here. Next test named
by the session: B2 x D(Z2 x Z2) (rank 160, support 42, affine dimension 9,
preflighted). Durable report: `stacking-law-research-report` v1, report
v0001/0001.

## Session 63 (2026-09-30): the square-free law, and an exact Z2 x Z4 + 8 near-group

Run `tqft-mult-63-20260930-034314`, fourteen executions in all fourteen
slots, exit 0; largest execution 781 s (a Groebner solve at the operating
guard), peak 0.15 GB. The guess (the square-free law): the register n of
the near-group G + n is the junction space of a G-graded gauge structure,
the Morita move through the subgroup algebra of H <= G of order h divides
it by h^2, so the floor of Z(G + n) is the square-free part of n whenever
the needed subgroups exist. Predictions frozen before any computation:
floor 2 at n = 8, 3 at n = 12, 1 at n = 16, the first two being partial
register removals, which no campaign case had shown.

- **The even modular-data gate is a literature gap.** Evans-Gannon's
  closed-form modular data (their Section 4.4) covers odd n only; for even
  order they write that the data "will be provided elsewhere". No chart was
  admitted at n = 8, 12 or 16, so the conditional floors, supports and
  vector counts are uncomputed, not zero, and all three predictions remain
  untested globally.
- **The subgroup audit, exact and conditional on an actual positive
  near-group in the standard gauge.** For an ISOTROPIC subgroup H of order
  h (isotropy for the near-group's bicharacter, not merely the order, is
  what the move needs), the partner has rank n + h^2 and the vacuum overlap
  is the right-module rank n/h + h, not h: (n, h) = (8, 2): rank 12,
  overlap 6, floor interval [1, 4]; (12, 2): rank 16, overlap 8, [1, 6];
  (16, 4): rank 32, overlap 8, [1, 4]. Among the 32 labelled nondegenerate
  bicharacters on Z4 x Z4, 14 have no cyclic isotropic subgroup of order 4
  although all admit the non-cyclic 2G, so the n = 16 test must first
  identify the actual source class. A4 and D6 are outside the abelian
  Cuntz construction.
- **The order-eight construction, exact but not validated.** Twelve source
  charts each for Z8 and Z2 x Z4 over Q(zeta_48): four Z8 quadratic
  branches unresolved (FGLM at the guard), two Z2 x Z4 branches surviving;
  the near-group Z2 x Z4 + 8 reconstructed with the bicharacter
  chi((a, b), (c, e)) = (-1)^{ac} i^{be}: rank 9, multiplicity 8, d = 4 +
  2 sqrt 6, 7,698 complete F coordinates with 75 distinct values, base field
  Q(zeta_24) of degree 8 with source/F extension bounds 16/32; internal
  exact replay of 162 source checks, 257 Cuntz relations, 929 unitarity
  blocks and 635,501 pentagon entries. The slots ran out before candidate
  emission, so there is no validate call and no receipt; the subgroup
  partner's ring, maximum and F are uncomputed.

Refined conjecture recorded by the session: for a compatible isotropic H,
N_max(C_H) = n/h^2, with equality to the floor of the whole Morita class a
separate, stronger claim. Next: two to four executions to emit and validate
the Z2 x Z4 + 8 tower from its retained checkpoint
(`even-eight-cuntz-checkpoint` v2, report v0002/0001), then the isotropic
Z2 partner. At n = 16 the parent needs 94,370 F coordinates with a
272-dimensional largest register block.

## Session 64 (2026-09-30): the register-9 model's own centre, split completely, and the two-route check

Run `tqft-mult-64-20260930-033514`, twelve executions in all twelve slots,
exit 0; largest execution 797 s (an early dense attempt at the operating
guard), peak 3.5 GB; exact arithmetic only. Line 2's correction task after
session 62's provenance audit: the cyclic register-9 model of Z9+9 (session
55's PROVED F, 11,693 coordinates) had sizes only. Two dense attempts at the
splitting hit the 790 s guard at the first endpoint projector; a small-corner
reduction (corner dimensions ten times 10 plus 99) then split the centre.

- **The complete inventory of the rank-108 centre, from the cyclic F.**
  Theta 189, tube 423, centre 108 rebuilt; tube field of degree 24, K =
  Q(z, s, v) with z = zeta_9, s = sqrt 13 and 2 v^2 = 6 - 2z + 8z^3 - 8z^4
  - 29z^5 + s (2 + 2z^3 - 2z^4 - 9z^5). With delta = (9 + 3 sqrt 13)/2:
  nine currents J_h of dimension 1 and twist z^{7 h^2}; nine sectors A_h of
  dimension delta + 1 and twist z^{7 h^2}; thirty-six sectors B_{h,k}
  (unordered distinct h, k mod 9) of dimension delta + 2 and twist
  z^{7 h k}; fifty-four sectors C_{h,a} (a in {2, 5, 6, 7, 8, 11}) of
  dimension delta and twist z^{7 h^2} r^a with r a primitive 13th root.
  The first 54 split over K; the residual 54 split in 481 s over K[r]/psi_13
  (rank 6 over K, ambient rational rank 144, minimal compositum degree not
  claimed), with X^9 e = e, W^117 e = e, commutation and Phi_13(W^9) e = 0
  checked, 54 rank-one and 63 zero Fourier projectors, total dimension and
  the positive Gauss sum replayed. This is Evans-Gannon's predicted
  inventory 1 (9), delta + 1 (9), delta + 2 (36), delta (54) with the
  zeta_13 sectors, now derived from the verified F.
- **The near-group's own vacuum vector** is J_0 + A_0 + sum_{h=1}^{8}
  B_{0,h}: ten entries of coefficient 1, rank sum 10, the vector session 52
  identified as the Z9+9 vacuum under Evans-Gannon's labelling.
- **Two-route check.** All fifteen sectors previously split in the
  register-free model (session 59: the nine J_h, A_0, A_3, A_6, B_{0,3},
  B_{0,6}, B_{3,6}) match in dimension and twist; the exact current action
  (pairing with J_1: z^{5h} on J_h and A_h, z^{7(h+k)} on B_{h,k}; the D9
  transport passing 161,109 compatible-product checks) extends the sector
  bijection to 27: all J_h, all A_h and the nine B_{h,h+3}. 243 exact
  S-matrix entries compared (the nine current rows against the 27 matched
  sectors), no mismatch. Unmatched, not disproved: the other 27 B sectors
  and the 54 C sectors, whose full S rows were not reconstructed.

The rank-108 bulk of the cyclic Z9+9 now has one complete exact centre
inventory from the register-9 route and a 27-sector, 243-entry agreement
with the register-free route. Durable ledger: `register-nine-final-ledger`
v1, report v0001/0001.

## Session 65 (2026-09-30): the first partial register removal, PROVED

Run `tqft-mult-65-20260930-043612`, eleven executions, exit 0; largest
execution 27 s, peak 0.27 GB; exact arithmetic only. The proof step of
session 63's square-free law at n = 8, h = 2, with the prediction
registered before the partner was computed (right modules 6, partner rank
12, maximal multiplicity 2).

- **The parent, PROVED.** The near-group Z2 x Z4 + 8 with bicharacter
  chi((a, b), (c, e)) = (-1)^{ac} i^{be}, rank 9, one non-invertible R of
  dimension d = 4 + 2 sqrt 6, multiplicity 8, 7,698 F coordinates over the
  tower Q(zeta_24)(v, w); exact replay of 162 source equations, 929
  unitarity blocks and 635,501 pentagon entries; owner receipt
  `verification/0001`, outcome PROVED. The campaign's first even non-square
  near-group.
- **The unique isotropic subgroup.** Of the three elements of order two,
  only (0, 2) has chi(g, g) = 1 ((1, 0) and (1, 2) have -1), so H = {0,
  (0, 2)} is the only isotropic order-2 subgroup; the restricted 3-cocycle
  is identically 1, A = 1 + (0, 2) with group multiplication and the
  separability section s(e_t) = (1/2) sum_h e_h x e_{t-h}. Six simple
  right modules: the four cosets and the two character summands r_0, r_1
  of R x A, underlying dimensions 2, 2, 2, 2, d, d; internal Homs [m_x,
  m_y] = sum_h (y - x + h), [m_x, r_s] = R, [r_s, r_t] = sum_{b = s + t} g
  + 4 R.
- **The partner, PROVED.** Rank 12: eight invertibles P_abc forming a group
  of order 8 and four simples X_lr of dimension 2 + sqrt 6, ring P_abc X_lr
  = X_{l+c, r+b}, X_lr P_abc = X_{l+b, r+c} (non-commutative), X_lr X_st =
  sum_a P_{a, r+s, l+t} + 2 sum_{u+v = 1+l+r+s+t} X_uv, all 144 products
  checked: **maximal multiplicity 2 = 8/2^2**, as predicted. Complete
  balanced recoupling: 15,811 F coordinates with 89 distinct values of
  literal degree at most 8, 1,280,657 pentagon entries replayed; owner
  receipt `verification/0002`, outcome PROVED.
- **The bulk record.** Tube research on the near-group: theta space 152,
  tube dimension 336, centre dimension 88 (commutator rank 64 on 152
  unknowns, 25,344 compatible products), the n (n + 3) count. Only the
  subgroup vacuum corner was split (C^8 + M_2(C)); the partner's vacuum
  vector transported into it, L_H = a_0 + b_0 + a_2 + b_2 + 2 c_{0,2} +
  c_{0,4} + c_{0,6} + c_{2,4} + c_{2,6} (a_g, b_g, c_{g,k} underlying g,
  g + R, g + k + R), has squared norm 12, parent overlap 6 and twist-one
  support. No full centre, S or T.

Result: the first PROVED intermediate-multiplicity Morita partner in the
campaign, a register of dimension 8 reduced to 2 while the edge labels grow
from 9 to 12; the floor of Z(Z2 x Z4 + 8) is now in [1, 2], with the
square-free law predicting exactly 2. Refined heuristic recorded by the
session: verified isotropic subgroup algebras with measured balanced
action sectors, not arithmetic divisibility alone. Sharpest construction
test named: n = 12 with Z2 x Z6 (predicted partner rank 16, overlap 8,
multiplicity 3). Durable report: `partial-removal-report` v3, report
v0003/0001.

## Session 66 (2026-09-30): two models of the n = 8 bulk

Run `tqft-mult-66-20260930-051938`, twelve executions in all twelve slots,
exit 0; largest execution 791 s (a plaquette-loop pass at the operating
guard), peak 3.8 GB; exact arithmetic only, no ED. Line 2's model of
session 65's partial register removal: the register-8 string-net of the
PROVED near-group C8 = Z2 x Z4 + 8 against the register-2 string-net of its
PROVED rank-12 partner P12, both from the verified F.

- **Sizes and plaquette certificates, PASSED in both models.** C8: theta
  space 152, tube 336, centre 88 (diagonal commutator rank 64 on 152);
  P12: theta 240, tube 704, centre 88 (rank 152 on 240). All 81 and 144
  plaquette fusion identities; B^2 = B with trace = rank = 88 (23,104 and
  57,600 projector entries); 635,501 and 1,280,657 pentagon entries
  replayed. Both tube fields are exactly K = Q(zeta_24)(v) of degree 16;
  sqrt d cancels.
- **The register-2 hexagon, PASSED.** Boundary p0 six times, 12 admissible
  states, 144 loop identities, 12 adjoint identities, Hermiticity and the
  projector B_ij = d_i d_j / (48 + 16 sqrt 6) over Q(sqrt 6) of rank 1;
  H = 1 - B of rank 11 with face-penalty gap 1 by projector identities; the
  chosen boundary avoids the multiplicity-two channels, and no thermodynamic
  gap is claimed.
- **Pointed sector and idempotents.** Eight currents forming Z2 x Z4 with
  q(g) = (-1)^a i^{b^2} for g = (a, b); 44 of 88 primitives over K: eight
  a_g (dimension 1), eight b_g (1 + d), 28 c_{g,h} (2 + d), with twists
  theta(a_g) = theta(b_g) = chi(g, g) and theta(c_{g,h}) = chi(g, h). Each
  order-two current fixes 8 sectors (4 visible, 4 residual) and the
  order-four currents fix none, the even-order fixed points Evans-Gannon
  warned about; 14 current-action orbits.
- **Vacua and the two routes, PASSED.** L_C8 = a_0 + b_0 + sum_{h != 0}
  c_{0,h} (norm 9) and L_P12 = a_0 + b_0 + a_2 + b_2 + 2 c_{0,2} + c_{0,4}
  + c_{0,6} + c_{2,4} + c_{2,6} (norm 12), overlap 6, all supported twists
  1, the vectors of sessions 65 and 67; the P12 unit corner matches the
  nine vacuum sectors in dimension, twist and multiplicity as a multiset.
- **Gave up on the residual 44-way splitting**: the residual rotation has
  exact order 48 and minimal-polynomial degree 16, and exact quadratic tests
  exclude zeta_48 from K, so the splitting field has degree at least 32
  over Q; S, T and the Verlinde maximum were not reached (session 67
  obtained the dimension-twist inventory by a different route).

Register trade in words: nine labels with an eight-dimensional R-R-R
register against twelve labels with two-dimensional registers on the
multiplicity-two channels only; no total Hilbert-space compression claim.

## Session 67 (2026-09-30): the exact floor of the n = 8 bulk is 2

Run `tqft-mult-67-20260930-051938`, fourteen executions in all fourteen
slots, exit 0; largest execution 795 s (residual splitting at the operating
guard), peak 0.32 GB; exact arithmetic only. The floor of Z(C8) for the
PROVED near-group C8 = Z2 x Z4 + 8, computed from the bulk's own centre,
with the prediction (floor 2, the square-free part of 8) frozen before the
computation.

- **The centre from the verified F.** Theta 152, tube 336, centre 88
  (commutator rank 64 on 152 diagonal coordinates); tube constants generate
  Q(zeta_24, v) of degree 16, twists in Q(zeta_48) of degree 16. 52
  reconstructible primitive supports (44 group-endpoint primitives by small
  corners plus eight rank-one rotation blocks), a rank-36 degenerate
  residual that hit the arithmetic and time guards (not a demonstrated
  field impossibility). Eight currents forming Z2 x Z4 with theta_g =
  chi(g, g), each order-two current fixing four unordered-pair sectors.
  The complete dimension-twist spectrum: dimension 1 and 1 + d, eight each
  (two at each of k = 0, 12, 24, 36 for theta = zeta_48^k); dimension
  2 + d, 28 (13, 3, 9, 3 at those exponents); dimension d, 44 (multiplicity
  two at k = 3, 8, 9, 20, 27, 30, 32, 33, 42, 44 and four at 11, 14, 17,
  26, 35, 41). Both Gauss sums 48 + 16 sqrt 6; dimension exhaustion; dim C8
  = 8 + d^2 = 48 + 16 sqrt 6.
- **The complete enumeration.** Twist-one support 17, affine dimension 3,
  1,331 bounded lattice assignments, exactly **five** necessary vectors:
  the C8 vacuum (rank sum 9, forced maximum 8); the subgroup <(1, 0)>,
  also the cyclic <(0, 1)> (9, 8); P12 through <(0, 2)> (12, at least 2,
  2 attained), transported exactly with vacuum overlap 6; <(1, 2)>, also
  the cyclic <(1, 1)> (9, 8); the full group twisted by the 2-cocycle
  mu((a, b), (c, e)) = (-1)^{ae} (9, 8). There is one isotropic order-two
  subgroup, not two; the non-isotropic order-four subgroups still yield
  full-centre vectors (the cyclic Z4 a rank-9 one, the Klein subgroup the
  same rank-12 vector). The two-vector guess of the brief fails.
- **The floor.** Multiplicity 1 is excluded: four vectors force near-group
  rings of maximum 8; for the rank-12 vector, adjunction gives a positive
  object Q = X + Y with distinct simples and the exact identity Q^2 =
  2 (g_0 + g_1 + g_2 + g_3) + 8 Q, and the coefficient 8 on X is a sum of
  four fusion coefficients, so one is at least 2; the PROVED P12 attains 2.
  **m_ess(Z(C8)) = 2**, a tube-derived research certificate.
- **Scope.** Exact S columns for all 17 twist-one sectors with the residual
  rows encoded algebraically, 289 column-orthogonality checks, 4,913
  integral twist-one Verlinde triples with maximum 2; the full Verlinde
  maximum stays in [2, 10] and the full S^2 and ST checks are uncomputed;
  the mirror-bilayer floor is at most 4 through P12 x P12^op.

The square-free prediction survives at n = 8 with an exact floor; the
refined search must include subgroups, cocycles and projective register
actions, not subgroup order alone. Sharpest next test named: n = 12
(predicted floor 3; tube 744, centre 180 expected, about 4.45 times the
compatible products), parent construction separate; n = 16 predicts 1 but
needs substantially more streaming. Durable report:
`eight-floor-final-report` v1, report v0001/0001.

## Session 69 (2026-09-30): the complete exact modular data of the n = 8 bulk

Run `tqft-mult-69-20260930-064413`, twelve executions in all twelve slots,
exit 0; largest execution 323 s, peak 0.56 GB; exact arithmetic only, no
diagonalization, no numerical spectra, no lattice ED. Line 2's follow-up to
session 67: the rank-36 residual of Z(C8), C8 = Z2 x Z4 + 8, split
exactly, then the complete modular data of the rank-88 bulk.

- **The field.** The tube field K = Q(zeta_24, v) has degree 16. Adjoining
  r^2 = zeta_24 (degree 32) is insufficient: one measured separator
  discriminant Delta is exactly a nonsquare there. Adjoining s^2 = Delta
  gives the degree-64 field Q(zeta_48, v, s), which splits all 88 supports
  (definitions and witnesses checkpointed). Every closed modular
  coefficient descends to Q(zeta_48), degree 16.
- **The inventory.** With d = 4 + 2 sqrt 6 and theta = zeta_48^k:
  dimension 1, eight sectors (k = 0, 12, 24, 36, twice each); 1 + d, eight
  with the same twists; 2 + d, 28 (13, 3, 9, 3 at those exponents); d, 44
  (twice at k = 3, 8, 9, 20, 27, 30, 32, 33, 42, 44, four times at 11, 14,
  17, 26, 35, 41): an exact match to session 67's spectrum, now with every
  primitive individually reconstructible. Nine sectors carry C8 vacuum
  multiplicity 1, the other 79 carry 0.
- **The checks, all PASSED.** 88 idempotence identities, 7,744 combined
  idempotence/orthogonality relations, centrality of all 88 supports,
  completeness sum e = 1; dimension exhaustion, 7,048 raw scalar-action
  checks, 88 ribbon twists, 7,744 ribbon S entries; unitarity, S^2 = C and
  (ST)^3 = S^2 over 7,744 entries each; both Gauss sums 48 + 16 sqrt 6; all
  681,472 Verlinde coefficients nonnegative integers (620,064 zeros, 59,392
  ones, 2,016 twos), reduced by checked current identities and permutation
  symmetry to 2,440 direct exact sums. **Verlinde maximum 2.** An
  assembly defect in the first ribbon pass (a symmetric put applied twice
  on 72 diagonal entries) was found and repaired; nothing mathematical
  remains FAILED.
- **Currents.** The Z2 x Z4 action on the 88 sectors is retained; each
  order-two current fixes four visible and four residual sectors, the
  order-four currents act freely.
- **Two routes.** The transported P12 vacuum (norm-square 12, overlap 6
  with the C8 vacuum) satisfies S L = L and T L = L over all 88 entries,
  and its nine vacuum-supported sectors match the partner's as
  dimension/twist/vacuum-multiplicity multisets; this is not a unique
  objectwise braided-equivalence witness. The 12-state local hexagon of
  P12 passes the exact projector and Hermiticity identities (rank B = 1,
  rank H = 11, H^2 = H): local gap 1, not a thermodynamic gap.
- **T3.** The mirror bilayer Z(C8) x Z(C8)^rev has rank 7,744 and twist-one
  support 692; its floor is at most 2 by Mueger's diagonal (improving the
  P12 x P12^op bound 4); the Lagrangian enumeration was NOT REACHED.

The rank-88 bulk is the first even-n near-group double of the campaign
with complete exact modular data. Its Verlinde maximum 2 equals its
register floor 2 (session 67), while Z(Z9 + 9) has Verlinde maximum 2
(Evans-Gannon) and floor 1 (session 55): the floor and the bulk's own
fusion maximum are independent invariants. Durable reports:
`eight-full-primitives` v4, `eight-ribbon-modular` v2 (complete S, T),
`eight-two-route-final` v1.

## Session 68 (2026-09-30): the square-free law at n = 12, three partners of multiplicity 3 PROVED

Run `tqft-mult-68-20260930-064413`, fourteen executions in all fourteen
slots, exit 0; largest execution 782 s (the bulk splitting at the operating
guard), peak 0.58 GB; exact arithmetic only. Line 1's test of the
square-free law at n = 12, with the predictions frozen first
(`twelve-predictions` v1, report v0001/0001): partner rank 16, eight right
modules, maximal multiplicity 3 through each isotropic order-two subgroup;
multiplicity 12 through the non-isotropic order-three subgroup.

- **The source.** Z2 x Z6: 8 labelled nondegenerate bicharacters, 96
  labelled Gauss charts, 30 automorphism-orbit charts; chart 11 solved,
  charts 7, 23 and 24 unresolved, the other 26 unit ideals. Z12: 4
  bicharacters, 24 charts; charts 6, 11, 12 and 17 keep unresolved quartic
  branches, the other 20 are unit ideals; no positive Z12 source was
  reached (Evans-Gannon's four Z12 systems must sit in those four charts;
  unit ideals exclude only their declared charts). The validated source has
  chi((a, b), (c, e)) = (-1)^(ae + bc) exp(2 pi i be / 3): the even
  near-group C12 = Z2 x Z6 + 12, rank 13, twelve invertibles, one R with
  d_R = 6 + 4 sqrt 3 (d^2 = 12 d + 12), **maximal multiplicity 12**, 32,906
  F coordinates. The scan began over Q(zeta_72) and descended: the source
  field Q(z, v), z = zeta_12, v^2 = 14 z^3 + 24 z^2 + 14 z, has degree 8;
  the F field Q(z, v, w), w^2 = 6 + 4 sqrt 3, degree 16. Exact unitarity and
  pentagon replayed; owner verification **PROVED**, `verification/0001`.
- **The partners.** Three isotropic order-two generators, (0, 3), (1, 0)
  and (1, 3), all with trivial restricted cocycle; each gives eight right
  modules (overlap 12/2 + 2 = 8), a partner of rank 16 with twelve
  invertibles forming Z2 x Z6 and four simples X_i of dimension 3 + 2 sqrt
  3, the ring X_i X_j = (three distinct invertibles) + 3 X_u + 3 X_v with
  u != v, fusion histogram {1: 288, 3: 32}, **maximal multiplicity 3 =
  12/4**, 66,287 F coordinates in 6,848 blocks; owner verification
  **PROVED** separately, `verification/0002`, `0003`, `0004`. Global
  dimension 96 + 48 sqrt 3 on both sides. Equivalence between the three
  presentations was not computed.
- **The order-three subgroup.** H = <(0, 2)>: trivial restricted cocycle,
  the subgroup algebra exists, but H is non-isotropic; the checked
  projective commutator is M_3(C) rather than nine scalar sectors, giving
  seven right modules and a rank-13 partner with the ring P X = X P = X,
  X^2 = sum_P P + 12 X: maximal multiplicity 12, an exact ring derivation
  without F data, exactly as predicted.
- **The bulk.** From the verified F of C12: theta 324, tube 744, centre
  rank 180 (the n (n + 3) pattern of n = 4, 8, 9 continues); 76 primitive
  supports recorded before the 782-s guard; the twist-one enumeration and
  the floor certificate were not reached.

The second partial register removal, 12 -> 3, is PROVED with every
prediction met; the floor of Z(C12) is at most 3, not yet exactly 3.
Multiplicity 3 is new to the campaign; literature novelty is not claimed.
Sharpest next test: n = 16 (Z4 x Z4 or Z2 x Z8, an isotropic order-four
subgroup, predicted complete removal to multiplicity 1), then 18 -> 2.
Durable report: `twelve-final-report` v1, report v0001/0001.

## Session 71 (2026-09-30): two exactly solvable models of the rank-180 n = 12 bulk

Run `tqft-mult-71-20260930-081909`, nine executions in nine of twelve
slots, exit 0; largest execution 639 s, peak 0.71 GB; exact arithmetic
only, no diagonalization, no numerical spectra, no lattice ED. Line 2's
string-nets for session 68's PROVED pair: the register-12 model of C12 =
Z2 x Z6 + 12 (13 labels) and the register-3 model of its isotropic partner
P16 through H = {0, (0, 3)} (16 labels). Proposer-side exact research
certificates; the N/F proofs are session 68's.

- **Sizes.** Register 12: theta 324, tube 744, centre 180 (full commutator
  rank 564). Register 3: theta 504, tube 1,536, centre 180 (commutator
  rank 1,356). The tube constants of both models generate K = Q(zeta_12,
  v) of degree 8 (v^2 = 14 z^3 + 24 z^2 + 14 z, z = zeta_12): the cap root
  w of the F field disappears; F reconstruction and inverse checks use the
  degree-16 ambient tower.
- **Vacuum tests.** The unit-edge tube subalgebras have dimensions 13 and
  16, the ranks of the two fusion categories, and both have 13-dimensional
  centres: the two Lagrangian vectors have support 13 each.
- **Plaquette and hexagon (register 3).** All 256 theta identities B^s B^t
  = sum N B^u, B^2 = B, trace B = rank B = 180. With d = 6 + 4 sqrt 3 and D
  = 12 + d^2 = 96 + 48 sqrt 3, the hexagon with six unit boundary labels has
  16 admissible states; over Q(sqrt 3): 576 local F-entry checks, 256 loop
  identities, 16 loop-adjoint identities, B^2 = B = B^dagger, rank B = 1,
  rank (1 - B) = 15, face-penalty gap 1 from projector identities. The
  register trade: 13 labels with a 12-dimensional R-R-R register against 16
  labels with 3-dimensional X-X-X registers; no compression claim.
- **Pointed sector.** Twelve currents forming Z2 x Z6 with chi((a, b),
  (c, e)) = (-1)^(ae + bc) omega^(be), q(a, b) = omega^(b^2), omega =
  zeta_3; twists 1 (four) and omega (eight); the metric has a radical of
  order 4; the action is not free: each order-two current fixes 12 simples,
  the others none; 18 orbits.
- **Bulk data, partial.** 108 of 180 primitive supports: 90 over degree 8
  (reconstructing session 68's 76) and 18 over Q(zeta_48, v) of degree 32.
  Families: 12 a_g (dimension 1), 12 b_g (1 + d), 66 c_{g,h} (2 + d) with
  twists chi(g, g), chi(g, g), chi(g, h); 18 of dimension d with twist
  exponents mod 48 in {12 x 4, 24 x 2, 28 x 8, 40 x 4}. Twist conductor 48,
  31 twist-one simples; sum d_i^2 = D^2 and both Gauss sums equal D.
  **S and the Verlinde maximum NOT REACHED**: a separator has an
  irreducible quartic over Q(zeta_48), which cannot split in the quadratic
  extension Q(zeta_48, v); the remaining 72 supports sit in 24 rank-2 and
  six rank-4 blocks (an exact field obstruction, session 69's pattern one
  degree higher).

Both models of the n = 12 bulk now have exact sizes, vacuum tests and
certificates on record; the modular data waits on a quartic extension.
Durable report: `twelve-two-models-final` v1, report v0001/0001.

## Session 70 (2026-09-30): the square-free law at n = 16, complete removal 16 -> 1 PROVED

Run `tqft-mult-70-20260930-081909`: 14 executions over 14 slots, exit 0,
largest execution 792 s (`sixteen-cuntz-checkpoint` v1), peak 2.11 GB; the
owner verification of the rank-32 partner took 1,801 s.

- **Predictions frozen before computation** (`sixteen-predictions` v1, report
  v0001/0001): isotropic order-4 partner of rank 32 and multiplicity 1,
  order-2 partners of rank 20 and multiplicity 4, floor 1. All three met.
- **Source.** Z4 x Z4: 32 nondegenerate bicharacters, 384 labelled Gauss
  charts, 24 automorphism-orbit charts; chart 15 gave the exact positive
  source with bicharacter i^(2ac + ad + bc + 2bd); the remaining chart
  classification is incomplete (software-failed solves unresolved). Z2 x Z8:
  96 labelled charts, 12 orbits, scan only, no positive source. Parent: rank
  17, maximal multiplicity 16, d_R = 8 + 4 sqrt 5 with d_R^2 = 16 d_R + 16,
  94,370 F coordinates, largest block 272; the source and F field is
  Q(i, sqrt 5, w) with w^2 = 8 + 4 sqrt 5, degree 8 (phase conductor 4, not
  the naive 96). Exact source, unitarity and pentagon replay; verification/0001
  PROVED (fusion-category-validity@v1, 4,394,571-byte subject).
- **Partners.** The solved bicharacter has exactly one isotropic order-4
  subgroup, 2G = {(0,0), (0,2), (2,0), (2,2)}; no cyclic order-4 option.
  Through 2G: 8 right modules, rank 32, MAXIMAL MULTIPLICITY 1, 387,167 F,
  verification/0002 PROVED (37,462,962-byte subject). Through <(0,2)> and
  <(2,0)>: 10 modules each, rank 20, multiplicity 4, 188,667 F,
  verification/0003 and 0004 PROVED (11,171,419 bytes each). Through
  <(2,2)>: the exact ring only (the F table was lost to the report-size cap;
  its count 188,667 re-enumerated from the re-derived ring). Restricted
  cocycles and chi on H x H trivial; balanced Hom dimensions computed, not
  assigned. Order-4 ring: 16 invertibles forming Z2^4 plus 16 simples of
  dimension 2 + sqrt 5, every noninvertible product one invertible plus four
  distinct noninvertibles. Order-2 rings: pointed Z4 x Z2 x Z2 plus four
  simples of dimension 4 + 2 sqrt 5.
- **Bulk and law.** Own tube of the parent: theta 560, tube 1,312, centre
  rank 304 = 16 x 19 (commutator rank 256, 1,395,968 kernel checks). Floor 1:
  the multiplicity-free partner attains the universal lower bound, no
  twist-one enumeration needed. Measured floors: 4 -> 1, 8 -> 2, 9 -> 1,
  12 <= 3, 16 -> 1. The proposer's refined construction criterion: isotropy,
  trivialized cocycles and verified uniform free balanced sectors; its next
  test: Z3 x Z6 + 18 through an order-3 subgroup (rank 27, nine modules,
  multiplicity 2). Identity comparisons between the partners were not
  computed.

The first proved removal of a noncyclic square register: three PROVED
partners of one PROVED multiplicity-16 category. Durable report:
`sixteen-final-evidence` v1, report v0001/0001. The literature adjudication
below places the mechanism of this law in Izumi's de-equivariantization
theorem.

## Session 72 (2026-09-30): the complete exact modular data of the rank-180 n = 12 bulk

Run `tqft-mult-72-20260930-092115`: 12 executions over 12 slots, exit 0,
largest execution 381 s (`twelve-central-continuation` v1), peak 0.7 GB.

- **Predictions frozen** (`twelve-bulk-predictions` v1): inventory
  12 / 12 / 66 / 90 and Verlinde maximum 2. Both met.
- **The extension.** Session 71's separator quartic, irreducible over
  Q(zeta_48), factors into quadratics over K_32 = Q(zeta_48, v) with
  v^2 = 14 z^12 + 24 z^8 + 14 z^4 (z = zeta_48): its relative degree is 2,
  not 4. The splitting field is L = K_32(s), absolute degree 64, with
  s^2 = Delta, 12 Delta = -1 - 4z^2 + 2z^4 + 2z^6 - 2z^8 + 4z^10 + z^12 -
  4z^14 + v(-5 + 5z^2 + 2z^4 - 6z^6 + 7z^8 - 7z^12 + 3z^14); the complete
  quadratic-tower criterion certifies Delta a nonsquare in K_32, and all
  four quartic roots satisfy exact substitution and factor-product
  identities. All remaining blocks (rank-4 blocks 2, 3, 6, 7, 10, 11 and
  rank-2 blocks 12-35) split after this single quadratic step.
- **Inventory and checks.** With d = 6 + 4 sqrt 3 and D = 96 + 48 sqrt 3:
  12 x 1, 12 x (1 + d), 66 x (2 + d), 90 x d (the 72 new primitives all of
  dimension d, twist exponents mod 48 in {3, 15, 18, 27, 39, 42} x 4 and
  {7, 10, 19, 31, 34, 43} x 8). PASSED: 180 idempotence and centrality
  certificates, 32,400 ordered orthogonality identities, completeness,
  dimension exhaustion D^2 = 16128 + 9216 sqrt 3, unitarity, S^2 = C and
  (ST)^3 = C on 32,400 entries each, 180 ribbon-twist identities, both Gauss
  sums equal to D. The closed S and T coefficients lie in Q(zeta_48), degree
  16. Full twist histogram (exponent mod 48: count): 0: 31, 3: 4, 7: 8,
  8: 6, 10: 8, 12: 4, 15: 4, 16: 22, 18: 4, 19: 8, 24: 17, 27: 4, 28: 8,
  31: 8, 32: 10, 34: 8, 39: 4, 40: 10, 42: 4, 43: 8.
- **Verlinde.** All 5,832,000 coefficients nonnegative integers (8,460 direct
  exact sums plus current and permutation identities): 5,449,032 zeros,
  372,672 ones, 10,296 twos; maximum 2.
- **Vacua and currents.** L_C = a_0 + b_0 + sum_(h = 1..11) c_(0,h) (support
  13, norm 13) and L_P = a_0 + a_3 + b_0 + b_3 + 2 c_(0,3) + sum_(h in
  {1, 2, 4, 5}) (c_(0,h) + c_(3,h)) (support 13, norm 16), overlap 8; SL = L
  and TL = L for both. Each order-two current fixes six c-sectors and six
  d-sectors; the other nonidentity currents fix none. Twist-one support 31,
  rank of S - I on it 26, kernel 5, affine dimension 4 after L_0 = 1; the
  floor enumeration itself was not run.
- **Unfinished.** The independent two-route match (partner tube against the
  parent's S and T) was NOT REACHED: the final slot failed before any algebra
  on a missing accessor, and the corrected version is retained unexecuted at
  the 12-slot cap. Untrusted exact research certificates; no owner receipt.

The n = 12 bulk joins the n = 8 bulk with complete exact modular data. Durable
data: `twelve-ribbon-modular` v1 (modular_checkpoint: S, T, sector ordering,
vectors) and `twelve-full-primitives` v2 (primitive recipes).

## Literature adjudication (2026-09-30): what the campaign's claims add to the record

At the operator's pause an eight-agent web check (four searchers, one per
claim group, each followed by an adversarial refuter; 469 page reads of arXiv
texts) adjudicated the campaign's claims. Verdicts, with the sources to cite:

- **The square-free law's mechanism is published.** Izumi, arXiv:1512.04288,
  Section 12 (orbifold construction I, de-equivariantization) contains it for
  C* near-groups G + |G|: Theorem 12.5 (an isotropic subgroup H, H inside
  H^perp, gives n/h + h simples with multiplicity n/h^2), Remark 12.6(2) (the
  near-group is Morita equivalent to the crossed product, rank n + h^2),
  Corollary 12.7 (Lagrangian H gives multiplicity-free Haagerup-Izumi-type
  rules), Examples 12.12 (Z4 + 4), 12.13 ((Z3 x Z3) + 9 to the Haagerup
  category, Ostrik's observation), 12.14 (Z9 + 9 to twisted-Haagerup rules),
  Remark 12.10 (Z(C_rho) = Z(C_sigma) x Z(Vec^omega_K)). The closed formulas
  and the square-free bound are unprinted one-line corollaries; for
  noncyclic G the existence of an isotropic subgroup of the required order
  depends on the bicharacter (session 70's Z4 x Z4 has exactly one) and is
  not examined in print. Gannon-Schopieray-Yadav, arXiv:2609.25185
  (21 Sep 2026) prove Z(near-group ((Z/N)^2, N^2)) = Z(HI_N) x Z(Vec_(Z/N))
  and warn that the subgroup alone does not determine the
  de-equivariantization.
- **Floors and methods.** Grossman-Jordan-Snyder, arXiv:1211.6414, Remark
  4.11: the Morita class of Z3 + 3 (the Izumi-Xu category) is a single
  point, so floor 3 is a corollary and session 52's enumeration an
  independent check. The necessary Lagrangian-vector conditions are
  Lan-Wang-Wen's tunneling-matrix conditions (arXiv:1408.6514) and
  Evans-Gannon's monomial modular invariants (arXiv:1208.1500, Section 4.4,
  where the Z4 invariant (4.60) anticipates the rank-18 partner); the
  norm-one Gram peeling is the Coquereaux-Isasi-Schieber modular splitting
  method (arXiv:math-ph/0609064).
- **Modular data and categories.** Rowell-Solomon-Zhang, arXiv:2305.09108,
  print T and the block S of Z((Z2 x Z4) + 8) for one of the four systems,
  with a notebook; Meng-Yu, arXiv:2608.06064 (Aug 2026), the rank-6
  multiplicity-2 partner of (Z2 x Z4) + 8 and its Rep(Z2) condensation to
  D x C(Z2, q) with D of rank 18; Yu-Zhang, arXiv:2412.20763, the
  (Z4 x Z4) + 16 near-group with session 70's bicharacter (unique for it),
  its centre of rank 304 and a Rep(Z2 x Z4) condensation to rank 10;
  Ng-Rowell-Wen, arXiv:2308.09670, Appendix A, the rank n(n + 3) inventory
  of Z(A + |A|) for every abelian A and a rank-180 centre for the CYCLIC
  Z12 + 12, F x C(Z3, q); Evans-Gannon, Section 4.3, eq. (4.51), the tube
  algebra of G + |G| itself (dimension 5n^2 + 2n: 88 at n = 4 and 423 at
  n = 9, matching sessions 46 and 59) and Proposition 7(b) the odd-n
  Verlinde bound 2 (verified numerically to n <= 29 by Budinski).
- **Two corrections to earlier sections.** (1) Sessions 55 and 56 stated that
  Z(Z9 + 9) is not a stack Z(H) x D(Z3): by Izumi's Remark 12.10 it is the
  TWISTED stack Z(C_sigma) x D^omega(Z3) with omega nontrivial, whose
  pointed factor is C(Z9, q), exactly the Z9 metric group measured; only the
  untwisted stack is excluded. (2) Session 68's (Z2 x Z6) + 12 (chart 11,
  hyperbolic-times-zeta_3 bicharacter, d = 6 + 4 sqrt 3) is Izumi's Example
  12.18, one of the two solutions missing from Evans-Gannon's Table 2;
  Izumi's Theorem 12.17 gives a cocycle-twisted Klein-four algebra whose
  partner is the near-group Z3 + 6, a register drop 12 -> 6 outside the
  isotropic law (the isotropic-Z2 partners drop to 3).
- **Not found in print, the campaign's additions.** Explicit verified
  F-symbols of any G + |G| with |G| >= 3 (n = 8, 9, 12, 16) or of their
  partners (ranks 8, 12, 16, 18, 20, 32): every source stops at Cuntz data,
  and Edie-Michell-Hill (arXiv:2609.26684) tabulate none. The register floor
  as a named invariant and its independence from the bulk Verlinde maximum
  (Z(Z9 + 9): maximum 2, floor 1; Z((Z2 x Z4) + 8): maximum 2, floor 2), with
  the exact floor 2 at n = 8 (session 67's lower bound). The complete modular
  data of Z((Z2 x Z6) + 12) (session 72) and its quartic obstruction. The
  exact symbolic string-net certificates of the partner models (tube
  dimensions 192, 704, 1,536 and 1,539). The gauge-junction reading of the
  register. The multiplicity of the E9 bimodule category over SU(3)_9/Z3
  (session 58: 6, conditional on the A2 generator); Coquereaux and
  collaborators hold the 72-dimensional Ocneanu algebra of E9 unprinted.

Consequence for the ending condition: the isotropic-subgroup law does not
pass the novelty check as a method; what survives is data (the F tables, the
rank-88 and rank-180 modular data, the model certificates) and framing (the
floor). Line 1 therefore turns to targets outside Izumi's theorem, and line 2
to the user's 2026-09-30 restatement: new, physically simple exact models.

## Session 73 (2026-09-30): the condensation network of the rank-180 n = 12 bulk and the exact floor 3

Run `tqft-mult-73-20260930-144120`: 10 executions over 14 slots, exit 0,
largest execution 19 s (`twelve-pointed-subtree` v1), peak 0.1 GB. A first
launch at 14:37 failed at its first model call on a relay credential change
and was relaunched at 14:41 with the key taken from the shell profile.

- **Predictions frozen before computation** (`twelve-condensation-checkpoint`
  v1): P1, the four radical currents generate Tannakian Rep(Z2 x Z2) whose
  condensation is C(Z3, q) x SU(3)_9/Z3 of rank 27; P2, the floor at n = 12
  is exactly 3; P3, the tree is 180 -> partials -> 27 -> 9 and nothing else;
  P4, the partial condensations are unclassified. Outcomes: P1 met as
  modular data, P2 met, P3 refuted, P4 not established.
- **The floor at n = 12 is exactly 3.** The exhaustive twist-one enumeration
  (support 31, affine dimension 4, 160 nodes) gives SIX necessary vectors,
  not the five guessed: two of norm 13 (forced maximum 12), three of norm 16
  with packet witnesses giving at least 3 (session 68's PROVED partners
  attain 3), and a sixth Klein-four-supported vector of norm 16 whose 27
  integral residual Gram factors all force at least 6. All six are realized
  by theorem constructions inside the pointed subtree below.
- **P1.** The Tannakian condensation has rank 27 and dimension
  1008 + 576 sqrt 3 and splits by Mueger as C(Z3, omega^(a^2)) x B with B of
  rank 9, dimension 336 + 192 sqrt 3, central charge 6, Verlinde maximum 5;
  all requested modular identities pass (S^2 = C, (ST)^3 = xi C, 729 Verlinde
  and 6,561 associativity entries). B matches session 58's SU(3)_9/Z3 datum
  EXACTLY under the permutation [0, 4, 5, 1, 2, 3, 6, 7, 8] with no Galois
  conjugation (session 58's S conjugated only to the inverse-monodromy
  convention). This is the first derivation of that rank-9 datum from a
  PROVED F in the campaign; it is a modular-data match, not a
  braided-equivalence receipt.
- **Partial condensations.** Each order-two radical current condenses to a
  rank-66 category of dimension 4032 + 2304 sqrt 3, central charge 0,
  Verlinde maximum 3, which splits off the same Z3 factor leaving a rank-22
  remainder of dimension 1344 + 768 sqrt 3 and central charge 6 that is
  Deligne-prime under the rank-two classification theorem; h = 6 and h = 9
  give identical modular data (Frobenius-Schur exponent 48), h = 3 a distinct
  one (exponent 24). Their dimension spectra exclude products of pointed,
  Ising, SU(2) and SU(3) categories at small levels; "unclassified" is not
  claimed.
- **The tree is larger than P3.** Besides 180 -> 66 -> 27 -> 9 -> 1, the boson
  1 + b_0 (dimension 8 + 4 sqrt 3) condenses to the rank-144 relative centre
  D(Z2 x Z6) whose 48 isotropic subgroups were checked exhaustively,
  giving 180 -> 144 -> {36, 16, 9, 4, 1}; by transitivity the exceptional
  algebra of B lifts to sum_(h = 0, 3, 6, 9) (a_h + b_h) (dimension
  32 + 16 sqrt 3) and reaches the rank-9 pointed endpoint. The necessary
  etale census has 45 vectors: 33 constructed by theorems, 12 unresolved
  (among them 1 + b_3, 1 + b_6, 1 + b_9 with local dimension exactly 144),
  none rejected; fusion-closed support was correctly rejected as an
  etale-algebra filter.
- **Gauging perspective.** Conjectural search law: find the Tannakian charges
  of a near-group double, resolve the neutral component with the dual-group
  action, split the pointed factors, and reconstruct the crossed extension
  whose gauging gives the bulk; the known precedents at n = 4, 8, 9, 16
  (Yu-Zhang, Meng-Yu, Izumi) are distinguished from this computation.
  Sharpest next test: the algebra 1 + b_3 (recoupling block of dimension 15;
  multiplication, associativity, commutativity and separability from the
  extracted F and R), estimated at 30-60 minutes.

Durable report: `twelve-condensation-research-report` v1, report
v0001/0001; exact checkpoints for the bulk, the six vectors and their Grams,
the rank-9 core, the three rank-66 partials, the pointed subtree and the
45-vector census are retained in the run.

## Session 74 (2026-09-30): gauged-core exact models, and the decoupled twisted stack at n = 9

Run `tqft-mult-74-20260930-144120`: 12 executions over 12 slots, exit 0,
largest execution 217 s (`cyclic-register-nine-sizes` v4, a reused session-59
method), peak 0.39 GB. First line-2 unit under the user's 2026-09-30
restatement (exact models only, never the lattice ED verifier, new and
physically simple). A first launch at 14:37 failed on the relay credential
change and was relaunched at 14:41.

- **T0, the free-mode boundary, corrected and proved in scope.** The brief's
  field-exclusion premise was wrong at n = 4 (d = 2 + 2 sqrt 2 lies in
  Q(sqrt 2)); the proposer replaced it by non-weak-integrality: under the
  hypothesis that a gapped model's order is generated from pointed, Ising and
  SO(N)_1 sectors by finite products, extensions and finite gauging (a
  weakly integral class), none of the five near-group bulks nor Z(C_0) can
  be realized, because their global dimensions are irrational (d^2 is not an
  integer; Z(C_0) has dimension 96 + 64 sqrt 2). No unrestricted
  free-parafermion no-go is claimed. Exact solvability is taken as commuting
  Hermitian projectors with a frustration-free penalty Hamiltonian and the
  gap identity H^2 - lambda_min H >= 0.
- **The decoupled twisted stack at n = 9, PASSED.** On the PROVED F of the
  rank-18 partner D9 (36,989 nonunit coordinates) a retained binary gauge
  factorizes the category EXACTLY as C_sigma x Vec^omega(Z3): a rank-6 core
  (Z3 plus three simples with twisted-Haagerup rules) and a pointed factor
  with the nontrivial 3-cocycle omega(a, b, c) = zeta_3^(a floor((b + c)/3)),
  cyclic invariant zeta_3. Tube data multiply: core theta/tube/centre
  45/171/12, twisted gauge factor 9/9/9, stack 405/1,539/108. The hexagon
  patch of the stack has H = (1 - B_core) x 1 + 1 x (1 - B_gauge) with
  B^2 = B, Hermiticity, matter space 6, gauge space 3, face gap 1. So the
  rank-108 bulk of Z9 + 9 has a model with six matter labels and one Z3
  qutrit per edge and no register: a twisted-Haagerup string-net layer
  decoupled from a twisted Z3 Dijkgraaf-Witten layer (Izumi's Remark 12.10
  realized on lattice data). The local junction decomposition PASSED: the
  mixed F-blocks give commuting Z3 actions with nine orthogonal rank-1
  character projectors.
- **n = 4 and n = 8: coordinate changes, not new models.** The rank-8 partner
  is relabelled as four core labels times a Z2 gauge qubit (all mixed
  associators retained; the gauge generator exchanges the two noninvertible
  core labels), and the rank-12 partner as six core labels times a Z2 qubit
  with a residual multiplicity-2 matter register. Tube/centre and
  unit-boundary patch certificates PASSED (72/192/28 and 240/704/88, gap 1);
  full tube commutator ranks 164, 616, 1,431 at n = 4, 8, 9. The n = 4 sizes
  quoted in the brief were reversed: 44/88 is the near-group, 72/192 the
  partner. n = 12 and n = 16 stacks NOT REACHED (centre targets 180, 304);
  the two non-near-group doubles NOT REACHED.
- **T2, the register as a gauge junction.** Literal tube-algebra
  isomorphisms FAIL by dimension (88 vs 192 at n = 4, 423 vs 1,539 at n = 9)
  and the theta spaces differ (44 vs 72, 189 vs 405): Morita equivalence
  gives no on-site unitary, so the slogan holds at the level of bulk
  equivalence and of the n = 9 junction decomposition, not as a local
  Hilbert-space equivalence.
- **T3, the simplest measured model.** No pointed or Ising core reaches these
  bulks by finite gauging (T0). The smallest alphabet certified is the
  four-edge-state string-net of C_0 (no register, no gauge variable;
  24/48/14; nonunit-boundary patch with gap 1) for Z(C_0) = C(Z2, q) x
  SU(3)_5^ad; no global minimality claim.

Model table (edge labels / vertex register): n = 4: 5/4, 8/1, 4 x 2/1; n = 9:
10/9, 18/1, 6 x 3/1 (decoupled); n = 8: 9/8, 12/2, 6 x 2/2; n = 16: 17/16,
32/1 or 20/4, proposed 8 x 4/1; n = 12: 13/12, 16/3, proposed 8 x 2/3; Z(C_0):
4/1. Adjacent-face commutation and arbitrary-boundary plaquettes NOT REACHED;
gap 1 is a face-penalty identity, not a thermodynamic gap. The proposer's
assessment: physically informative simplifications inside the string-net and
gauging frameworks; no beyond-string-net Hamiltonian certified. Durable
ledger: `exact-model-ledger` v1 and `junction-character-audit` v1, report
v0001/0001. Next: all-boundary n = 9 plaquettes, one adjacent-face overlap
and an explicit Morita wall to the register-9 model.

## Session 75 (2026-09-30): the non-invertible bosons of a near-group double do not condense

Run `tqft-mult-75-20260930-152659`: 12 executions over 14 slots, exit 0,
largest execution 314 s (`eight-boson-tube-obstruction` v2), peak 0.23 GB.

- **Frozen guess.** The four radical bosons b_h (h = 0, 3, 6, 9; dimension
  7 + 4 sqrt 3, twist 1) of Z((Z2 x Z6) + 12) were guessed to be the charge
  objects of four gauge theories of order 12: 1 + b_0 condensing to the
  untwisted D(Z2 x Z6) (known, the relative centre) and 1 + b_h for h = 3, 6,
  9 to twisted or non-abelian doubles of order 12 (P1 etale, P2 nonpointed
  integral local categories of dimension 144 and rank below 144, P3 h = 6, 9
  coincide, P4 a non-abelian double occurs). The dimension identity is
  exact and general: d^2 = nd + n gives n + d^2 = n(d + 2), so an EXISTING
  algebra 1 + b_g leaves local dimension n^2.
- **Control, h = 0.** The branching of 1 + b_0 gives rank 144, all simples
  invertible, pointed group (Z2 x Z6)^2, central charge 0, Frobenius-Schur
  exponent 6, matching D(Z2 x Z6) exactly under an explicit flux-charge
  permutation (existence by the relative-centre theorem; no fresh
  multiplication witness).
- **Obstruction, h = 3, 6, 9.** For each nonzero h, 48 rows of the branching
  equation W d_local = 12 S[1 + b_h] equal sqrt 3; positivity and the
  dimension identities force a local simple restricting to two equal-twist
  residual parents, and an exhaustive partner test finds, for every possible
  partner, a confined row with a nonzero S-sum (at h = 3 the forced row
  r_12/0 against r_1/0/0 gives sums sqrt 3/6, sqrt 3/12, sqrt 3/12), which
  contradicts S W = W S'. An independent rational Gram system (48 or 72
  variables, rank one above the variable count) fails as well. No local
  branching datum survives, so rank, dimensions and identification are
  undefined rather than inferred. P1, P2, P4 refuted at the conditional
  research-certificate level; P3 not applicable.
- **Comparison hypotheses built in-run.** All five untwisted doubles of order
  12 (the dihedral and dicyclic doubles have rank 32, not the 15 quoted in
  the brief), all 24 classes of H^3(Z2 x Z6, U(1)) = Z2 x Z6 x Z2 (all
  pointed of rank 144) and the 12 cyclic classes, plus the order-8 doubles.
- **n = 8.** On Z((Z2 x Z4) + 8), b_0 reproduces D(Z2 x Z4) (rank 64, all
  invertible, exponent 4), while the other boson b_(0,2) is obstructed by
  algebraic integrality: a fresh parent-F and tube calculation (44
  primitives, 152/336/88) finds 24 rows forcing a local dimension
  2 sqrt 6 / 3 whose square 8/3 is not an integer. No multiplication was
  constructed in either case.

Law after this session: in a near-group double only the boson b_0 condenses,
always to the untwisted D(G); the remaining bosons are non-condensable despite
their trivial twist and square local dimension, so "one gauge theory per
boson" fails and a bosonic twist plus a square global dimension does not make
a condensate. Under the proposer's sign-budget hypotheses, nonzero order-two
cases could survive only at n = 4 or 12; n = 12 fails, n = 4 is the sharp
family test. Durable report: `boson-condensation-research-report` v1, report
v0001/0001.

## Session 76 (2026-09-30): the exceptional layer of the multiplicity-9 phase, exactly

Run `tqft-mult-76-20260930-153211`: 12 executions over 12 slots, exit 0,
largest execution 199 s (`cyclic-register-nine-sizes` v4, reused), peak
1.41 GB (`exceptional-core-ribbon` v3).

- **T1, the core's centre.** From the rank-6 core's F (1,259 coordinates,
  restricted from the PROVED rank-18 partner of Z9 + 9 through session 74's
  factor cochain) the twelve primitive central idempotents of the core tube
  algebra (45/171/12) give, with d = (3 + sqrt 13)/2: dimension 1 (twist 1),
  1 + 3d (twist 1), 2 + 3d four times (twists 1, zeta_9^2, zeta_9^5,
  zeta_9^8), 3d six times (twists zeta_13^(2, 5, 6, 7, 8, 11)); the frozen
  inventory prediction was met. The modular field is the full
  Q(zeta_117) = Q(zeta_9, zeta_13) of degree 72, not the predicted
  degree-24 subfield of the F field. PASSED: unitarity, S^2 = I, (ST)^3 = I,
  both Gauss sums (39 + 9 sqrt 13)/2, all 1,728 Verlinde coefficients
  nonnegative integers with maximum 2. The S matrix is retained in closed
  form (entries in Q(sqrt 13), sums of ninth roots, sums of thirteenth
  roots). The stack identity is proved through the factorization: the 108
  primitives of D9 are the 12 x 9 products with S_((i,h),(j,k)) =
  S^core_(ij) zeta_9^(-14hk)/3 and T_(i,h) = T^core_i zeta_9^(7h^2) (pointed
  metric Z9, q(h) = zeta_9^(7h^2)). An in-run Evans-Gannon-style untwisted
  comparison hypothesis passes its own modular checks but has T-order 39
  against 117 here: the twisted layer's modular data differ from the
  untwisted Haagerup double's.
- **T2, the Hamiltonian.** Core plaquettes for arbitrary boundaries: 46,170
  of 46,656 boundary words admissible, idempotence, Hermiticity, vertex
  compatibility and adjacent-face commutation by universal tensor reduction
  (46,494 pentagon and 1,431 weighted-unitarity checks); the vacuum-boundary
  two-face core patch has 63 states with all 3,969 commutator entries zero,
  face ranks 6 and 6, joint rank 1. The twisted Z3 layer in explicit qutrit
  Dijkgraaf-Witten form: 243 of 729 hexagon boundaries admissible, 177,147
  adjacent-commutation phase checks over 19,683 flat colourings. The stack:
  11,219,310 admissible hexagon boundary words, two-face patch of 567
  states, joint ground rank 1, one-penalty rank 14, face gap 1 by the
  identity H^2 - H = 2 sum_(i<j) (1 - P_i)(1 - P_j).
- **T3, the Morita wall.** Six A-modules (three cosets of dimension sqrt 3,
  three R-characters of dimension sqrt 3 d), the algebra associative and
  separable, 99 parent-side and 189 dual-side vertex channels, 37,017 wall
  associator coordinates retained with Gram-isometry checks, the dual gauge
  matching 38,637 F entries; the nine-dimensional R-R-R register decomposes
  exactly into nine rank-1 Z3 x Z3 character projectors that enter the
  bimodule labels and convert to core-plus-gauge labels. NOT REACHED: the
  108-character linking-tube transparency and the normalized wall-patch
  multiplication; the charge decomposition is not an on-site unitary.
- **T4, n = 16.** The brief's HI(Z4)-type core hypothesis FAILED at the fusion
  level (an order-4 invertible cannot embed in the recorded Z2^4); a
  corrected 8 x 4 ring hypothesis has theta/tube 1,472/7,168 and a fusion
  obstruction to decoupling; the actual F binding NOT REACHED.

The multiplicity-9 phase now has its exceptional layer written down exactly:
a six-label string-net whose centre is the twisted Haagerup-type modular
category of rank 12 with ninth-root twists, decoupled from a twisted Z3 gauge
layer. Durable ledger: `exceptional-layer-ledger` v1, report v0001/0001;
complete wall cells in `wall-cell-retention` v1, reports 0001 and 0002. Next
named by the proposer: the 108-character linking-tube map, 2-4 checkpointed
runs.

## Session 78 (2026-09-30): the anyons of the six-label-plus-qutrit model, and its untwisted twin

Run `tqft-mult-78-20260930-162539`: 12 executions over 12 slots, exit 0,
largest execution 344 s (`cyclic-register-nine-sizes` v4, reused), peak
1.82 GB.

- **T1, ribbon operators (PASSED as exact local identities).** Twisted Z3
  layer: nine ribbon types with flux a = h mod 3 and charge k = 2a +
  2 floor(h/3) mod 3, crossing phase zeta_9^((a + 3k) b) and cocycle
  dressing at bends, twist zeta_9^(7h^2); 81 cocycle identities, 81
  pull-through equations, 81 primitive products, 81 endpoint actions, nine
  twist-eigenvector identities; 3 x 3 edge operators, tube of dimension 9.
  Cyclic core: twelve types built from the half-braidings; 72 crossing
  matrices (largest 14 x 14), 432 pull-through identities over 212,706
  positions, 42 endpoint rotation blocks, 144 central scalar actions; all 144
  ordered two-ribbon closures reproduce the exact S (largest closure
  52 x 52); off-endpoint commutation from these identities, the channel
  support and 46,494 pentagon entries. Stack: the 108 product ribbons cover
  all 11,664 ordered braiding pairs factorwise. The separately contracted
  six-edge ribbon-twist patch was NOT REACHED (annular twist operators and
  categorical twist traces passed instead).
- **T2, the wall (9 of 108).** Explicit balanced wall transport matches the
  nine pointed characters, (core vacuum, h) <-> P_(4h mod 9), with all
  twists matching (1,701 parent tube-character products, 162 transport
  scalars, 324 balanced-projection entries, 162 product-cochain
  comparisons). The 99 non-pointed characters (i, h), i = 1..11, need their
  cross-corner intertwiners; the final endpoint preparation hit a
  coefficient-pool conjugation defect, repaired in a version that the
  exhausted slot grant could not run. Not an algebraic obstruction.
- **T3, the untwisted twin (PASSED at the model level).** From session 49's
  PROVED rank-6 Haagerup control: theta/tube/centre 45/171/12, twelve
  primitives, exact S and T in Q(zeta_39) (T-order 39), dimensions 1,
  1 + 3d, four of 2 + 3d with twists 1, 1, omega, omega^-1, six of 3d with
  twists zeta_13^(2,5,6,7,8,11), Verlinde maximum 2 over 1,728 entries. The
  twisted and untwisted centres have equal dimension inventories but
  neither a relabelling nor any cyclotomic Galois action equates their S:
  the twisted entry S[3,3] is not fixed by zeta_117 -> zeta_117^40 while
  every untwisted entry is. The untwisted stack H x Vec(Z3) passes the same
  local model checks as the twisted one (63 x 63 exceptional and 9 x 9 gauge
  two-face matrices, commuting Hermitian projectors, face gap 1) and its
  inventories match session 51's folded data including the 54 split
  primitives; individual primitive binding and the folded F-level
  factorization were NOT REACHED, so the identification with the folded
  near-group remains conditional on Izumi's theorem.

Twin table: cyclic Z9 + 9 = twisted-Haagerup layer (T-order 117) x twisted Z3
gauge layer, wall 9/108; folded (Z3 x Z3) + 9 = Haagerup layer (T-order 39) x
untwisted Z3 gauge layer, identification pending. Both decoupled models use six
labels plus one qutrit per edge and no register. Durable ledger:
`twin-local-model-ledger` v1, report v0001/0001 (full S dictionaries). Next
named by the proposer: the remaining wall blocks, 2-4 runs.

## Session 79 (2026-09-30): exact models of the register-essential phases, and the register criterion

Run `tqft-mult-79-20260930-171123`: 12 executions over 12 slots, exit 0,
largest execution 127 s (`essential-near-group-ribbons` v1), peak 0.16 GB. No
candidate or verification receipt was emitted; every PASSED below is the
proposer's exact identity on the PROVED F of the attached roots, not an owner
verdict.

- **T1, Z(Z2 + 2) (PASSED).** Three labels, register 2, theta/tube/centre
  14/24/10; plaquette idempotence and Hermiticity as symbolic tensor
  reductions over all 729 hexagon boundary words (130 cyclic representatives,
  11,232 admissible path states); explicit two-face matrices on the unit
  exterior (dimension 14; 392 idempotence and Hermiticity entries, 196
  commutator entries, gap identity H^2 - H = 2(1 - B_p)(1 - B_q), gap 1);
  ten primitive central idempotents; ten ribbon operators with 90 pull-through
  blocks (2,016 entries), 14 endpoint characters and 100 two-ribbon closures
  reproducing S; S unitary, S^2 = C, (S T^-1)^3 = C, both Gauss sums
  6 + 2 sqrt 3, T-order 12, S and T in a subfield of Q(sqrt 2, 3^(1/4), i, t)
  with t^2 = 1 + sqrt 3. Inventory correction to session 29: dimensions 1, 1,
  five of d, two of 1 + d and one of 2 + d with d = 1 + sqrt 3. Essentialness:
  the single twist-one Lagrangian vector e_0 + e_8 + e_9 (rank sum 3) and ring
  forcing R^2 = 1 + g + 2R give floor 2; this fixes the underlying object and
  fusion ring of any partner, not its associator.
- **T2, Z(Z3 + 3) (PASSED).** Four labels, register 3, theta/tube/centre
  27/51/18; 4,096 boundary words (700 representatives, 98,226 path states);
  two-face dimension 27 with 1,458/729 entries and gap 1; 18 primitives; 288
  pull-through blocks (13,986 entries), 27 endpoint characters, 324 closures;
  S and T in Q(zeta_21), T-order 21, Gauss sums (21 + 3 sqrt 21)/2.
  Essentialness: the single vector e_0 + e_15 + e_16 + e_17 (rank sum 4),
  floor 3; the Morita-singleton statement stays the cited
  Grossman-Jordan-Snyder theorem.
- **T3, the SU(3)_6/Z3 double (PASSED, identification conditional).** Six
  labels with multiplicity 2 at the fixed-point-resolved vertices, register 2,
  theta/tube/centre 108/384/36 (centre by the modular-centre theorem);
  417,717 pentagon entries, 96 positive binary Gram blocks, 5,832 F-adjoint
  and 108 R-adjoint entries; two-face 23,328/11,664 entries, gap 1; 36 tube
  primitives; 1,296 pull-through blocks (2,108,997 entries), 108 endpoint
  checks; all 1,296 tube-derived crossing entries equal S_ac conj(S_bd) and
  theta_(a,b) = theta_a conj(theta_b), so the 36 anyons are the pairs of B's
  six (twists zeta_36^(0, 32, 24, 12, 32, 32), c = 16/3). Essentialness: only
  the unit of B is twist-one, so B has no nontrivial connected etale algebra,
  every Lagrangian of B x B^rev is graph-type and its partner carries B's ring
  with maximum 2 (witness N_(2,3)^3 = 2): floor 2. The parent is session 07's
  reversed A1 level-16 local-module category; its identification with
  SU(3)_6/Z3 is conditional as recorded there. This is the campaign's first
  exact model of a bulk whose register is essential for a non-near-group
  reason.
- **T4, the criterion.** Proved: a register reduction exists exactly when a
  Lagrangian algebra of the bulk has a lower-multiplicity partner, and
  Izumi's isotropic-subgroup construction (or a connected etale algebra of B)
  supplies one whenever it lowers. Conjectured: in these families every
  lowering partner arises that way; evidence the floors 2, 3, 2, 2, 2 and the
  folded n = 8 floor 2, with session 58's E9 non-lowering as the warning that
  an algebra alone does not lower. Cyclic isotropy controls for the canonical
  bicharacter: none at orders 2 and 3, present at 4, 8, 9, 12 and 16; not a
  classification of arbitrary bicharacters. Local-data table (labels /
  register): essential Z2 + 2 (3 / 2), Z3 + 3 (4 / 3), SU(3)_6/Z3 (6 / 2),
  local20 and SU(3)_5^ad (7 / 2); reducible-then-essential folded n = 8
  (12 / 2); register-free n = 4 (8 / 1, or 4 x Z2), n = 9 twins (6 x Z3),
  n = 16 (32 / 1); n = 12 (16 / 3; the proposer did not re-derive session
  73's floor).
- **T5 NOT REACHED**: the slots went to T1-T4 and two repairs (an n = 3
  decoder that assumed r^2 = 0, repaired by the exact normal-basis bridge
  r = b t, b^2 d = D; a 33,883-byte report over the 32 KB cap, repaired with
  an lzma codec). The proposer's assessment: retained exact operator
  artifacts (the T3 tube binding above all) and an "irreducible junction"
  language inside the Morita string-net framework; not a new TQFT, not a
  honeycomb-simple Hamiltonian, not an encoding-independent local degree of
  freedom.

Operator's literature note (belief): Z2 + 2 is the 1/2 E6 fusion category,
whose rank-10 centre Hong-Rowell-Wang (arXiv:0710.5761) computed, and Z3 + 3
is the Izumi-Xu category, so both string-nets are Levin-Wen models of known
categories; the retained novelty is the complete exact certificate set with
the register and the floor statements. Durable ledger:
`essential-phase-final-ledger` v1, report v0001/0001.

## Session 77 (2026-09-30): the cyclic near-group Z12 + 12 PROVED, and the semion in the boson quotient

Run `tqft-mult-77-20260930-162103`: 14 executions over 14 slots, exit 0,
largest execution 850 s (`cyclic-tube-pointed` v1, stopped at its resource
guard), peak 3.69 GB. Frozen predictions P1-P4 are in the brief.

- **P1 met: Z12 + 12 PROVED.** Session 68's chart 12 solved exactly:
  c = zeta_24^7, chi(g, h) = zeta_24^(14 g h), a(g) = (-1)^g zeta_24^(-7 g^2);
  rank 13, N_max 12, d = 6 + 4 sqrt 3, 32,906 F coordinates (271 distinct
  values) in the degree-32 field Q(zeta_24, u) with u quartic over
  Q(zeta_24); 577 Cuntz relations, 2,641 unitary F blocks and 5,636,325
  pentagon entries replayed; owner verification `verification/0001` PROVED
  (receipt `verification-receipt-sha256-e1bd028f...`, 2,015,821-byte subject,
  196 s). Session 68's Z12 charts 6, 11, 12 and 17 were quartic
  obstructions, not exclusions. The translation of (c, m, signs) to
  Evans-Gannon's Table 2 convention is not established by matching c alone.
- **P2 met for the visible sector.** From the PROVED F: tube 744, diagonal
  324, corners 13 x 12 and 168; the 90 small-corner primitives are 12 a_g
  (dimension 1), 12 b_g (1 + d) and 66 c_(g,h) (2 + d) with twists
  theta(a_g) = theta(b_g) = zeta_12^(7 g^2), theta(c_(g,h)) = zeta_12^(7 g h);
  12 rho-corner Fourier projectors of rank 14 each. The 90 d-type
  primitives were NOT REACHED: the monolithic tube algebra (850 s, 3.69 GB),
  the small-corner route (span 50 of 90), the rho-corner and the
  Fourier-sector route (sector 0, span 12 of 14) all stopped at the
  760-850 s guards, and the span-50 and span-12 bases were not retained.
  The residual is a 7-dimensional semisimple neutral algebra with a Z2
  current action; no closed-form hypothesis was used to fill the gap, so S,
  T, the Gauss sums and the rank-180 measurement are open.
- **P3 refuted as stated, and the structure matched.** The exact pointed
  audit gives q(g) = zeta_12^(7 g^2), braiding zeta_12^(7 g h), radical and
  bosons {0, 6}, the nondegenerate Z3 = {0, 4, 8} (P = C(Z3, omega^(x^2))) and
  the pointed Z4 = {0, 3, 6, 9} of F with generator twist i; the algebra
  1 + a_6 is constructed with its multiplication, associativity, braided
  commutativity and separability checked (not only a branching matrix). Its
  quotient F_H has dimension 1344 + 768 sqrt 3 but contains the order-two
  class [a_3] = [a_9] of twist i, a semion, so F_H = C(Z2, i) x K with K of
  dimension 672 + 384 sqrt 3 and central charge 5 mod 8; F_H has even rank
  and cannot itself be rank 11. Unlike session 73's rank-22 remainders
  (bosonic pointed part, same dimension), the cyclic quotient carries a
  nondegenerate semion. K's rank is bracketed by the exact mass balance
  (known mass 378 + 216 sqrt 3): rank 11 with three d and two d/2 objects
  missing, or 14, 17, 20.
- **P4 refuted.** The maximal pointed Tannakian subgroup is Z2, not Z4;
  the "Z4 route" to C(Z3, q) x SU(3)_9/Z3 does not exist for this parent.

**Operator's adjudication against Ng-Rowell-Wen (arXiv:2308.09670 v2, text
extracted 2026-09-30).** Appendix A item 6 states, for Z12 + 12, that
Z(C) = F x C(Z3, q) has rank 180 and dimension 48^2 (7 + 4 sqrt 3), that the
boson condensation [F^Z2]_0 "factors as B x C(Z2, q') where B is a modular
category of dimension 96 (7 + 4 sqrt 3) ~ 1337.1075", and that this is
evidence for a candidate realization of the potential datum
11^(48,634)_(3,1337). So the semion split session 77 found is exactly
NRW's C(Z2, q') factor, and K's dimension 672 + 384 sqrt 3 = 96 (7 + 4 sqrt 3)
equals B's; the operator's frozen P3 had misread B's dimension by the factor
2. Table VIII lists the target's invariants: rank 11, T-order 48, central
charge 3 (K's derived 5 mod 8 is the reverse orientation, -5 = 3 mod 8),
dimensions 1, 3 + 2 sqrt 3 (twice), 4 + 2 sqrt 3 (twice), 6 + 4 sqrt 3
(three times), 7 + 4 sqrt 3, 8 + 4 sqrt 3 (twice), whose squares sum to
672 + 384 sqrt 3 exactly and whose histogram is session 77's rank-11
bracket; Section VIII D adds that the datum has one potential condensible
algebra 1 + (7 + 4 sqrt 3, 0) reducing it to a pointed Z2 x Z3 category,
the analogue of session 75's boson law. NRW's realization is a
modular-data computation "as in [131]" (Rowell-Solomon-Zhang); the
campaign's contribution would be the same datum derived from a PROVED F,
which now needs the 90 d-type primitives, the semion split and K's twists.
Retained report: `cyclic-realization-report` v2, report v0002/0001 (the
corrected condensation tree Z = P x F, Z_H = P x F_H, F_H = Sem x K with
central charges F 6, K 5, P 2, Sem 1). The proposer's next test: the
7-dimensional neutral residual with a sparse compiled action, 4-8 bounded
executions, then 4-8 more for the 180 primitives and S; Z5 + 5 (centre rank
40, tube 135) as a cheaper control.

## Session 80 (2026-09-30): the coupled gauge-matter model at n = 16, and the rank-40 exceptional layer

Run `tqft-mult-80-20260930-175424`: 12 executions over 12 slots, exit 0,
largest execution 820 s (`sixteen-core-primitives` v2), peak 2.38 GB. Frozen
predictions P1-P4 are in the brief; P1 and P2 met, P3 and P4 refuted.

- **T1, the core (P1 met; a new PROVED category).** Session 70's rank-32
  multiplicity-free partner of Z4 x Z4 + 16 carries a faithful universal
  grading by Z2 x Z2 with four eight-label components. The trivial component
  is a rank-8 fusion category with four invertibles (Z2 x Z2) and four simples
  x_g of dimension d = 2 + sqrt 5 obeying g x_h = x_(g+h) and
  x_g x_h = (g + h) + sum_k x_k, the generalized-Haagerup rules for K = Z2 x Z2;
  its 5,783-coordinate F (23 distinct literals, field Q(i, w) with
  w^2 = 8 + 4 sqrt 5, degree 8) is independently PROVED, `verification/0001`
  (532,842-byte subject). Its own tube data: theta/tube/centre 128/448/40,
  438,272 pentagon identities and 6,144 unitarity entries replayed. The
  centre has rank 40 (not the predicted 19): dimensions 1 (four), 5 + 2 sqrt 5
  (24), 9 + 4 sqrt 5 (four), 8 + 4 sqrt 5 (eight); twists zeta_10^e with
  multiplicities e = 0: 20, 2: 1, 3: 3, 5: 12, 7: 3, 8: 1; T-order 10; S in
  Q(sqrt 5) (a 15-value dictionary), T in Q(zeta_5); central charge 0 mod 8;
  Verlinde maximum 4; 40 primitive idempotents with 1,600 orthogonality
  checks; unitarity, S^2 = (ST)^3 = C and both Gauss sums passed.
- **T2, decoupling refuted exactly (P2 met).** The partner's ring is not a
  product ring (p_1 x_0 = x_4 but x_0 p_1 = x_1): it is a split categorical
  crossed product in which each nonzero grade fixes the four core
  invertibles and translates the four matter labels x_g. The minimal mixed
  obstruction is the single block F(p_6, p_6, p_6; p_6, p_0, p_0) = -1,
  invariant under every normalized binary gauge; the pointed associator on
  Z2^4 has class (-1)^(u_1(a) t_1(b) t_1(c) + u_2(a) t_2(b) t_2(c)) while the
  grading section itself has class 0 after an explicit cochain; an explicit
  gauge makes 26,606 of 70,920 mixed scalar blocks unit (maximum unresolved).
  The bulk's 16 currents form Z4 x Z4 with q(a, b) = (-1)^(a^2 + ab + b^2)
  and radical 2G: a degenerate sector, not a pointed modular double, so it
  defines no Dijkgraaf-Witten class.
- **T3, the phase obstruction (P3, P4 refuted).** For every one of the eight
  classes in H^3(Z2 x Z2, U(1)) the stack core x Vec^omega(Z2 x Z2) has centre
  rank 40 x 16 = 640, not 304 (2,048 cocycle and 512 slant-symmetry
  equations), and the near-group inventory 16/16/120/152 is not divisible
  by 16; an invertible Morita wall to the near-group bulk cannot exist. The
  decoupled eight-label-plus-two-qubit stack is therefore a model of a
  different phase, and the multiplicity-16 phase is a genuinely coupled one.
  Core certificates PASSED: B^2 = B, Hermiticity, adjacent commutation, vertex
  compatibility and face gap 1 by all-boundary symbolic reductions (262,144
  boundary words), explicit 128-state two-face matrices (32,768 idempotence
  and Hermiticity entries, 16,384 commutator entries, ranks 8, 8, 1).
- **T4, the coupled model.** The rank-32 crossed-product string-net: 32
  states per edge, no register, one layer, theta/tube 1,472/7,168, centre 304
  (session 70's retained Morita evidence), largest F block 5, largest
  hexagon block 23,136; the 2,048-state two-face identities PASSED by exact
  matrix factorization (ranks 32, 32, 1, gap 1). Other wall cells and T5
  (the 99 wall characters) NOT REACHED.

Operator's reading (belief): dim Z(near-group) = 16 x dim Z(core) exactly
((40 + 16 sqrt 5)^2 x 16 = 5 x 2^10 (9 + 4 sqrt 5)), so the rank-304 bulk is
consistent with the Z2 x Z2 gauging of the rank-40 layer by the crossed
product's conjugation action, and the counts close if the action fixes the
four invertibles, the four 9 + 4 sqrt 5 anyons and the eight 8 + 4 sqrt 5
anyons and pairs the 24 anyons of dimension 5 + 2 sqrt 5 (trivial sector
16 + 16 + 24 + 32 = 88, three flux sectors of 72 = 32 + 40 each, both of
dimension 4 dim Z(core)); that is session 82's frozen prediction. Literature
scope: Izumi's Deligne-product Remark 12.10 (arXiv:1512.04288) is stated for
the odd-K converse construction of his Theorem 12.9, and Evans-Gannon
(arXiv:1006.1326) generalize their Haagerup-Izumi modular data only to
abelian K of odd order; the even case K = Z2 x Z2 here, with its PROVED F and
exact rank-40 modular data, is outside both, and the existence of the
rank-8 category itself follows from Izumi's Theorem 12.5 applied to the
Z4 x Z4 + 16 near-group (Evans-Gannon Table 2; Yu-Zhang arXiv:2412.20763).
Durable ledgers: `sixteen-local-ledger` v1 (full S and T, local formulas) and
`sixteen-final-bound-evidence` v1, reports v0001/0001.

## Session 81 (2026-09-30): the rank-11 datum from a PROVED F, and the charge-first centre of Z(Z12 + 12)

Run `tqft-mult-81-20260930-181956`: 14 executions over 14 slots, exit 0,
largest execution 243 s (`cyclic-visible-transfer` v1), peak 1.99 GB, every
report under 32 KB, no execution near the guard. No candidate or receipt was
emitted; every PASSED below is an exact research replay on session 77's
PROVED F (`verification/0001` of session 77).

- **The method that unblocked n = 12.** Where session 77's monolithic tube
  algebra, small-corner and Fourier-sector routes all stopped at the guards,
  session 81 projected onto current-charge sectors BEFORE multiplying: the
  rho corner splits into twelve 14-dimensional commutative Fourier algebras
  (current propagation q -> q - 2g, two parity orbits of six sectors),
  the seven visible neutral primitives and a 7-dimensional residual were
  resolved by immediate coefficient projection, and all 90 d-type primitives
  followed as exact rank-one projector recipes (dimension d = 6 + 4 sqrt 3)
  in 43 s. Centre: rank 180, T-order 192, Verlinde maximum 2, S and T in
  Q(zeta_192) (degree 64); unitarity, S^2 = C, (ST)^3 = S^2, both Gauss sums
  and the near-group vacuum's S-invariance PASSED. Mueger split verified on
  S: Z = P x F with P = C(Z3, omega^(x^2)), F of rank 60, dimension
  768 (7 + 4 sqrt 3), central charge 6. P1 met.
- **The condensation, exactly.** Session 77's constructed algebra 1 + a_6
  (multiplication, associativity, braided commutativity, separability) gives
  a rank-22 local datum passing the explicit 60 x 22 branching intertwiners
  and the modular identities (dimension 192 (7 + 4 sqrt 3), central charge
  6, Verlinde maximum 3); its semion is the image of a_3 (twist i), and the
  semion's S-centralizer recovers K: rank 11, dimension
  96 (7 + 4 sqrt 3) = 672 + 384 sqrt 3, T-order and Frobenius-Schur exponent
  48, central charge 5 mod 8 (reverse 3), Verlinde maximum 3, S in Q(zeta_24)
  with eight distinct labelled Galois conjugates; twists (dimension: spin)
  1: 0; 7 + 4 sqrt 3: 0; 8 + 4 sqrt 3: 5/12, 2/3; 4 + 2 sqrt 3: 3/4, 3/4;
  3 + 2 sqrt 3: 0, 0; 6 + 4 sqrt 3: 1/4, 9/16, 1/16. The two d/2 bosons are
  the halves of the unique fixed d-primitive P_(rotation = 1) - p_b0 - p_b6.
  P2 met. K's unique nontrivial potential algebra object 1 + (7 + 4 sqrt 3)
  has the pointed branching candidate Z2 x Z3 of dimension 6 with
  q(a, b) = (-i)^(a^2) omega^(-b^2); its multiplication was not constructed,
  so P3 stays unresolved as an algebra.
- **P4, resolved by the operator offline (2026-09-30, after the run).**
  Ng-Rowell-Wen print the complete S and T of 11^(48,634)_(3,1337) (their
  Section E, entry 12; text extracted from the arXiv PDF, the parsed S
  verified unitary with residual 0). Their T is
  (0, 0, 0, 1/4, 1/4, 3/4, 3/16, 11/16, 0, 1/3, 7/12). Session 81's exact K
  (its S, T and dimensions from the retained `cyclic-k-ribbon` checkpoint)
  equals NRW's datum under the Galois automorphism zeta_48 -> zeta_48^11
  (equivalently ^35, or ^13 and ^37 combined with complex conjugation) and a
  dimension-preserving relabelling: all 121 S entries and all eleven twists
  agree: first found numerically, then replayed exactly in the cyclotomic
  field Q(zeta_48) (the parsed NRW entries as cyclotomic elements, the
  relabelling [0, 6, 7, 4, 5, 8, 9, 10, 1, 3, 2] of NRW's order to K's, all
  121 S entries and all eleven T entries equal as identities; the same
  holds under zeta_48 -> zeta_48^37 with complex conjugation). This is an
  operator-side check outside the pipeline's receipts. NRW list this datum
  under "potential modular data whose realizations are unknown or not
  definitively constructed" (their Table VIII) and describe the route as
  "a candidate realization"; the campaign has now derived it from a verified
  F through Z(Z12 + 12) = C(Z3, q) x F, [F^Z2]_0 = C(Z2, i) x K, with the
  semion's origin (a_3 in the pointed Z4 of F) exact. What remains for a
  theorem-level claim: K's own algebra multiplication (P3) and owner-level
  receipts; identity is a
  modular-data match up to Galois, not a constructed braided equivalence.
- **Two n = 12 routes.** The cyclic double gives Sem x K by one boson; the
  non-cyclic Z((Z2 x Z6) + 12) gives SU(3)_9/Z3 x Z3 by the Klein-four
  Tannakian condensation (session 73). They are distinct condensation trees
  of two distinct multiplicity-12 doubles.

Proposer's next tests: construct K's multiplication by relative-centre
descent (2-4 executions); then Z5 + 5 (tube 135 against 744 here; 5n^2 + 2n
corrected), Z7 + 7 (259), Z8 + 8 (336) toward NRW's other near-group
candidates. Durable ledger: `cyclic-final-evidence-ledger` v1, report
v0001/0001 (checkpoint lineage across seven methods).

## Session 82 (2026-09-30): the multiplicity-16 phase as a gauged SET, exactly

Run `tqft-mult-82-20260930-191027`: 12 executions over 12 slots, exit 0,
largest execution 276 s (`gauging-core-projectors` v1), peak 3.55 GB; four
slots went to load-time defects of the compiled-coefficient library before
the projector rebuild succeeded from its checkpoint. Frozen predictions
P1-P4 are in the brief.

- **T1, the action on the 40 anyons (P1 met).** The crossed product's
  conjugation action, lifted to the core's tube algebra (33,280 composable
  product checks per grade, not S/T permutation tests), fixes the four
  invertibles, the four anyons of dimension 9 + 4 sqrt 5 and the eight of
  dimension 8 + 4 sqrt 5 globally, and pairs the 24 anyons of dimension
  5 + 2 sqrt 5 into twelve orbits of size 2, each nonzero grade fixing 24
  anyons (cycles g1 = (1 2)(5 6)(8 11)(9 10)(15 18)(16 17)(26 27)(30 31),
  g2 = (0 3)(4 7)(5 6)(9 10)(14 19)(16 17)(26 27)(34 35), g3 = g1 g2).
  The core F is NOT invariant under the bare label permutation (264, 264
  and 96 sign mismatches), so the on-site symmetry acts with a gauge
  dressing.
- **T2, the sector count (P2 met; d-defect refinement open).** Trivial flux:
  16 a + 16 b + 24 c + 32 d = 88; each nonzero flux: 32 c + 40 d = 72 (24
  defects each, by the fixed-simple rank theorem for a G-crossed extension
  with nondegenerate neutral component); total 304 with every sector of
  dimension 11,520 + 5,120 sqrt 5 = 4 dim Z(core). F-derived endpoint
  characters: theta_a(g) = theta_b(g) = q(g) (four positive, twelve negative
  in each family), theta_c(g,h) = chi(g, h) (neutral 18 positive, 6 negative;
  each nonzero flux eight each of 1, i, -1, -i); each nonzero flux has eight
  G-fixed c-defects (four characters each) and 16 d-defects yielding 40
  simples whose stabilizer cocycles, orbits and flux twists remain
  unresolved.
- **P3 corrected.** The core centre's invertibles already have twists 1, -1,
  -1, -1 and neutral gauging inherits them, so the sign pattern of the 16
  currents needs no fractionalization; the nontrivial fractionalization is
  instead the NONSPLIT current extension 0 -> 2(Z4 x Z4) -> Z4 x Z4 -> Z2 x Z2
  -> 0 (the bulk currents Z4 x Z4 over the grading group).
- **T3, the lattice gauging (literal P4 refuted; corrected construction
  partial).** The bare edge-permutation gauging FAILS (explicit 24-state
  plaquette patches show sign-opposite entries). The corrected coupling
  data PASS: 512 tensorator entries, 128 compositors, 512 group-coherence
  equations, 2,048 unitary binary transports, all 77,627 retained F
  coordinates agreeing, with the unavoidable F(p_6, p_6, p_6) = -1 carried
  by the coupling; the factored two-face identities on 2,048 states PASS
  (ranks 32, 32, 1, one-violation rank 62, gap 1). The corrected model is
  B_crossed = A_gauge B_matter with tensorator/compositor dressing, Gauss
  vertices on the dual lattice, 8 matter labels plus two gauge qubits per
  edge and no register. NOT REACHED: the full 387,167-coordinate replay and
  the complete gauge-invariant circuit identification.
- **T4, the principle.** Faithful extensions give gauged exceptional
  centres; the odd-K n = 9 example decouples, n = 16 does not, and this is
  not a universal "iff odd" theorem. Table (matter labels / gauge /
  coupling / register): n = 4: 4 / Z2 / coupled / 0; n = 8: 6 / Z2 / coupled
  / 2; n = 9: 6 / Z3 / twisted stack / 0; n = 12: 8 / Z2 / unresolved / 3;
  n = 16: 8 / Z2 x Z2 / gauged SET / 0. T5 (99 wall characters) NOT REACHED.
  Proposer's assessment: the explicit exceptional action, sector
  decomposition and coupling obstruction are physically interesting;
  general gauging is prior art; neither literature novelty nor
  honeycomb-like simplicity is certified.

Durable reports: `gauging-centre-action` v1 and `gauging-sectors-and-coupling`
v2, reports v0001/0001 and v0002/0001. Next named: the full F replay of the
corrected gauged plaquette (2-3 stages) and the d-defect modules.

## Session 83 (2026-09-30): no second Z3 x Z3 near-group, and the Haagerup double in seconds

Run `tqft-mult-83-20260930-192639`: 12 executions over 14 slots, exit 0,
largest execution 278 s (`nine-charge-algebra` v2, whose report the privacy
filter rejected for an embedded local path; redone in 7 s), peak 3.72 GB.
Frozen predictions P1-P4 are in the brief; the brief's premise that
Evans-Gannon's Table 2 lists two Z3 x Z3 + 9 near-groups was the operator's
error, taken from Ng-Rowell-Wen's Appendix A item 7 rather than from
Evans-Gannon.

- **Source charts (P1 unresolved, and now explained).** In session 49's
  convention the proved chart is B = diag(1, 2), c = 1, with the unique even
  refinement a(g) = omega^(g^T B g); its four sources form one explicitly
  checked automorphism orbit (stabilizer order 4). The complementary split
  phases c = omega, omega^2 give the unit ideal; the anisotropic form
  B = diag(1, 1) gives the unit ideal already in the Fourier-autocorrelation
  subsystem for c = zeta_6^(+-1) and a nonzero constant norm residual
  4 - 4 sqrt 13/3 for c = -1 (the zero-variable solver defect of session 49
  repaired). No second candidate or receipt exists. Operator's adjudication
  (text extracted from arXiv:1208.1500 and arXiv:1512.04288 on 2026-09-30):
  Evans-Gannon's Proposition 6 states "There is 1 solution each for
  G = Z2 x Z2 and G = Z3 x Z3", Table 2 has a single Z3 x Z3 row (c = 1,
  m = -1, signs (1, 2)), and Izumi's Example 12.13 says "there is a unique
  C* near-group category for G = Z3 x Z3", whose two Lagrangians H1 and H2
  give Grossman-Snyder's two Morita-equivalent Haagerup-rules categories
  (the same centre Z(H)). So the near-group route that Ng-Rowell-Wen suggest
  for their candidate 12^(39,406)_(4,1276) has no second near-group behind
  it; session 83's chart obstruction is the computational counterpart, and
  the datum's realization stays open.
- **The anomaly obstruction (P2 refuted jointly with P3; P4 refuted as a
  Drinfeld-centre realization).** Drinfeld centres and twisted group doubles
  have normalized Gauss sum +1 (central charge 0 mod 8), so a rank-12 factor
  with central charge 4 cannot sit beside D^omega(Z3) inside any centre; the
  NRW twin (normalized Gauss sum -1) would need a c = 4 pointed partner such
  as the anisotropic order-9 metric (twists mod 3: 0, 1, 1, 1, 2, 2, 1, 2, 2)
  and is not itself a Drinfeld centre. No fourth Haagerup-rules Morita class
  is established or excluded.
- **The control, freshly PROVED and its centre in seconds.** The first
  near-group rebuilt from session 49's route: rank 10, N_max 9, 11,693 F
  (31 distinct values), field Q(sqrt 13, sqrt(6 + 6 sqrt 13), sqrt(-3),
  sqrt((9 + 3 sqrt 13)/2)) of degree 16, PROVED `verification/0001`
  (709,543-byte subject). Charge projection adapted to F_3^2 reduces the
  rho corner (99) to nine 11-dimensional commutative algebras (891 current
  centrality checks); theta 189, tube 423, centre 108 with inventory
  9 a + 9 b + 36 c + 54 d; complete S and T in Q(zeta_39): symmetry,
  unitarity, S^2 = I, (ST)^3 = I, Gauss sums, vacuum S-invariance, Verlinde
  maximum 2 (1,728 entries: 447 zeros, 1,241 ones, 40 twos). Pointed sector:
  hyperbolic Z3 x Z3 with trivial radical, Gauss sum +1, untwisted D(Z3),
  matching session 51's folded metric under (x, y) -> (x + y, x - y). The
  rank-12 centralizer: dimensions 1, 1 + delta, four of 2 + delta, six of
  delta with delta = (9 + 3 sqrt 13)/2; T = diag zeta_39^(0, 0, 13, 26, 0, 0,
  33, 24, 21, 18, 15, 6), T-order and FS exponent 39, central charge 0: the
  untwisted Haagerup double, non-residue twists 2, 5, 6, 7, 8, 11 on the six
  delta objects, exactly Ng-Rowell-Wen's realized 12^(39,560)_(0,1276); its
  closed-form S (A = (13 - 3 sqrt 13)/78, B = (13 + 3 sqrt 13)/78,
  D = 1/sqrt 13, C_k = (zeta_13^k + zeta_13^-k)/sqrt 13) is retained.

Proposer's next tests: reconcile the source conventions (1-2 audits), then
Z5 + 5 (tube 135, centre rank 40) and Z7 + 7 (259). Operator's next line-1
unit instead: the rank-8 de-equivariantized parent of the rank-11 datum at
n = 12 (session 85). Durable ledger: `twin-evidence-ledger` v1, report
v0001/0001.

## Session 84 (2026-09-30): the gauged-SET lattice model at n = 16, complete

Run `tqft-mult-84-20260930-200556`: 12 executions over 12 slots, exit 0,
largest execution 273 s (`flux-twist-inventory` v2), peak 1.79 GB; exact
arithmetic only, no lattice verifier. Frozen predictions P1-P4 are in the
brief.

- **P1 confirmed: the full-F replay.** The corrected gauged plaquette
  (session 82's tensorators J, compositors gamma and omega) reproduces all
  387,167 coordinates of the PROVED rank-32 crossed-product F (session 70,
  verification/0002) across the 64 grade triples, 309,540 of them newly
  covered, with zero discrepancies; no further cochain or change of J is
  needed. The binding is through the authorized parent reconstruction and
  normalization, not a byte comparison with the historical file.
- **P2 confirmed structurally; P3 confirmed.** With d = 8 + 4 sqrt 5, each
  nonzero flux sector carries eight G-fixed d-defects of dimension d, each
  with four ordinary stabilizer characters, plus four exchanged pairs, giving
  8 x 4 + 4 x 2 = 40 simples of dimension d per sector. The charge action on
  the 288-dimensional flux corner is explicit (2,240 current-hexagon entries,
  4,608 action compositions, 1,152 monomial unitarity checks, 288
  projector-action traces); the cocycle triviality of the stabilizers uses
  the stated crossed-ribbon radical argument, and the labelled polynomial
  module packets are retained without expanding individual representation
  matrices. The complete 304 inventory: neutral 16 a + 16 b + 24 c + 32 d
  = 88 (a and b twists 1 x 4, -1 x 12; c twists 1 x 18, -1 x 6; neutral d
  exponents mod 40: 8 x 4, 12 x 12, 28 x 12, 32 x 4); each nonzero flux
  32 c + 40 d = 72 (each fourth root eight times on c; d exponents 3, 7, 13,
  17, 23, 27, 33, 37 four times each and 5, 15, 25, 35 twice each). All
  orders divide 40, the fourth-root closure holds, both exact Gauss sums
  equal 160 + 64 sqrt 5, and the normalized Gauss phase is 1: central charge
  0 mod 8, as a Drinfeld centre requires.
- **P4 confirmed in its local and sector form, refuted in its literal
  form.** The explicit model on 8 matter labels plus two gauge qubits per
  edge, H = sum_v (1 - Q_v) + sum_p [(1 - A_p) + (1 - M_p)] with
  A_p = (1/4) sum_g L_(0, g) (the Gauss projector of the dual vertex, not
  an additional term), M_p = (40 + 16 sqrt 5)^-1 sum_a d_a L_(a, 0) and
  B_p = A_p M_p = (160 + 64 sqrt 5)^-1 sum d_a L_(a, g): A^2 = A, M^2 = M,
  B^2 = B, B = AM, Hermiticity (393,216 unitarity entries with the six
  negative pointed self-duality phases kept) and [A, M] = 0 PASSED;
  adjacent-face commutation and Gauss compatibility PASSED by the symbolic
  arbitrary-boundary reductions; the explicit unit-exterior patches give
  face ranks 8, 4, 1 on 32 states (one-violation rank 10) and two-face ranks
  32, 32, 1 on 2,048 states (one-violation rank 62), local gap 1. The
  plaquette circuit is a genuine unitary (32 edge images and 2,048 vertex
  phases), and on the Gauss sector A_p = 1 the split Hamiltonian equals the
  32-label string-net Hamiltonian plaquette by plaquette. Off that sector
  the equality is FALSE (H_split - (1 - AM) = (1 - A)(1 - M), rank 21 on a
  face), and the exact global gap is only bounded below by 1.
- **The construction ledger (T4).** n = 4: 4 matter labels, Z2, register 1,
  the historical coupled model; n = 8: coupling unresolved, register 2;
  n = 9: 6 labels, Z3, register 1, the decoupled twisted stack; n = 12:
  coupling unresolved, register 3; n = 16: 8 labels, Z2 x Z2, register 1,
  the coupled model with these certificates. The principle stands as
  stated: gauge a coherent exceptional matter layer; decoupling requires an
  actual product cochain. The proposer's next cost estimate for n = 12 is
  6-12 bounded checkpoints. T5 (the 99 wall characters at n = 9) NOT
  REACHED. The proposer's assessment: the concrete coupling, the resolved
  flux packets and the register-free circuit are the advance; literature
  novelty, minimality and a honeycomb-like free-mode mechanism are not
  established.

Operator's reading: line 2's multiplicity-16 model is complete as a
commuting-projector Hamiltonian with exact certificates, and the correct
statement of P4 is the sector one (the model's gauge-invariant sector is the
string-net; the full space is larger by construction). Next line-2 unit
(session 86): the n = 12 row, where the register 3 is essential (session 73's
floor), so the gauged-SET picture must keep the register inside the matter
layer. Durable ledger: `gauged-model-certificates` v1, report v0001/0001.

## Session 85 (2026-09-30): the rank-8 parent of the rank-11 datum, PROVED, and K rederived exactly

Run `tqft-mult-85-20260930-201313`: 14 executions over 14 slots, exit 0,
three failed executions (a construction assertion and two checkpoint-boundary
timeouts, all repaired by the proposer), largest execution 245 s
(`eight-core-tube` v1), peak 1.84 GB; exact arithmetic only. Frozen
predictions P1-P4 are in the brief; the brief's core inventory (two
invertibles and six simples) was the operator's error.

- **P1 confirmed with the corrected inventory.** From the PROVED Z12 + 12
  (session 77) through its isotropic Z2 = {0, 6}: the Morita dual of rank
  16 (N_max 3, 66,287 F, 279 distinct values) and the de-equivariantized
  core C_rho of rank 8 (N_max 3, 8,087 F, 279 distinct values), both in the
  inherited degree-32 field Q(zeta_24, u), both owner-PROVED
  (`verification/0003` and `verification/0004`; the earlier receipts 0001
  and 0002 prove the complex-conjugate presentations, a source-to-target
  orientation error the proposer found and corrected). C_rho has six
  invertibles forming Z6 and two simples x_1, x_2 of dimension 3 + 2 sqrt 3
  (x_1 x_1 = p_3 + p_7 + p_11 + 3 x_1 + 3 x_2, x_1 x_2 = p_0 + p_4 + p_8 +
  3 x_1 + 3 x_2), dimension 48 + 24 sqrt 3.
- **P2 confirmed.** The dual carries a faithful Z2 grading with neutral
  component C_rho; the extension is not a product even at ring level
  (p_1 x_0 = x_2 while x_0 p_1 = x_1, the core ring being commutative), so
  the dual is a genuinely coupled crossed product, as at n = 16.
- **P3 confirmed at modular-data scope.** Charge projection reduces the
  x-corner to a 64-dimensional neutral algebra with eleven primitive
  central idempotents (theta 144, tube 384, centre 66), and the F-derived
  centre is Z(C_rho) = C(Z3, omega^(x^2)) x Sem(i) x K: all 66 dimensions,
  twists, S in Q(zeta_24) and T in Q(zeta_48) retained; unitarity, S^2 = C,
  (ST)^3 = S^2, both Gauss sums 48 + 24 sqrt 3 and vacuum S-invariance
  PASS; Verlinde maximum 3. K has rank 11, dimension 96 (7 + 4 sqrt 3),
  T-order and Frobenius-Schur exponent 48, central charge 5 mod 8, S-field
  of degree 8, and its S and T equal session 81's K entrywise under the
  relabelling [0, 1, 6, 7, 4, 5, 3, 9, 2, 8, 10] with no Galois action.
  Combined with the operator's exact replay (session 81's record), K equals
  Ng-Rowell-Wen's 11^(48,634)_(3,1337) exactly in Q(zeta_48) under
  zeta_48 -> zeta_48^11, now reached by two independent exact routes (the
  rank-180 centre of the near-group and the rank-66 centre of its small
  parent). The remaining gaps are unchanged: an owner-level receipt for
  modular data and a constructed braided equivalence.
- **P4 unresolved globally; the fixed-bulk floor is exact.** The
  eight-label register-3 string-net of C_rho passes the all-boundary
  symbolic reductions and the explicit 144-dimensional unit-exterior
  two-face identities (idempotence, positive-metric Hermiticity, adjacent
  commutation, gap 1); the pointed ribbon equations pass; the non-pointed
  crossing matrices were NOT REACHED. Of 1,386 dimension candidates exactly
  one necessary Lagrangian vector survives, and adjunction forces rank 8
  and N_max 3: eight labels with register floor 3 are minimal for this
  bulk. K itself, having nonzero central charge, is no Drinfeld centre, so
  a model whose anyons contain K must carry the abelian companion.

Operator's reading: the small-parent route is now the cheaper of the two
exact routes to K (a 384-dimensional tube algebra against session 81's
rank-180 centre), and the register-3 model of C_rho is line 2's smallest
exact model of a phase containing K. Session 86 (running) finds the same
sizes (rank 8, theta 144, tube 384, 8,087 F) for the core of the
(Z2 x Z6) + 12 partner; the operator's prediction, frozen before either
result: session 73's rank-22 remainder of central charge 6 is Sem x K
(central charges 1 + 5, dimension 2 x 96 (7 + 4 sqrt 3)), so both n = 12
near-group doubles contain K and session 73's Deligne-primeness claim is
wrong. Proposer's next test: the multiplication of K's algebra
1 + (7 + 4 sqrt 3). Durable ledger: `eight-final-ledger` v1, report
v0001/0001.

## Session 86 (2026-09-30): the n = 12 row, a register-3 gauged model of the folded phase

Run `tqft-mult-86-20260930-210329`: 12 executions over 12 slots, exit 0,
one failed execution (repaired), largest execution 275 s
(`twelve-core-charge-primitives` v1), peak 4.09 GB; exact arithmetic only.
Frozen predictions P1-P4 are in the brief.

- **P1 confirmed.** The PROVED rank-16 partner of (Z2 x Z6) + 12 (session
  68, verification/0002) has universal grading Z2 with neutral core C_0:
  six invertibles forming Z6 = <g> and two simples X_0, X_1 of dimension
  3 + 2 sqrt 3 with g^k X_a = X_(a+k mod 2) and X_a X_b = sum of the g^k
  with k = a + b + 1 mod 2 plus 3 X_0 + 3 X_1; all eight X X X vertex types
  carry the 3-dimensional register. The core has 8,087 F coordinates in the
  degree-8 field Q(zeta_12, sqrt(24 + 14 sqrt 3)), replays 690,017 pentagon
  and 8,496 unitarity entries, and is PROVED as its own category
  (`verification/0001`).
- **P2 confirmed in a corrected form.** The order-two section p_1 fixes the
  core invertibles and exchanges the X's; the coupling data (160 J blocks,
  32 gamma, 8 omega, 320 lambda blocks; gamma and omega trivial) reproduce
  all 66,287 parent F coordinates with zero discrepancies. The register
  tensorators are -I_3, scalar rather than mixing, and the lambda blocks are
  scalar too, so the predicted matrix-valued coupling on the multiplicity-3
  channels is false in this gauge: the coupling is a sign pattern (-, -, +)
  on the three channels that no natural phase trivializes, and a Deligne
  product is excluded already by the noncommutative parent ring (the core
  ring is commutative). No global minimal obstruction over all core gauges
  was established.
- **P3 confirmed in the sector form.** H = sum_v (1 - Q_v) + sum_p [(1 - A_p)
  + (1 - M_p)] with A = (L_00 + L_01)/2, M = sum_a d_a L_a0 / (48 + 24
  sqrt 3), B = AM, on 8 matter labels with the register-3 junction space
  plus one gauge qubit per edge: A^2 = A, M^2 = M, B^2 = B, B = AM,
  Hermiticity and [A, M] = 0 PASSED; arbitrary-boundary adjacent-face
  commutation and Gauss compatibility PASSED symbolically with every
  register index retained; explicit one-face (dimension 16, ranks 8, 2, 1,
  one-violation rank 8) and two-face (dimension 576, ranks 16, 16, 1,
  one-violation rank 30) patches with local gap 1; a register-aware
  vertex-gauge intertwiner identifies the matching Gauss sectors with
  session 71's register-3 string-net (theta 504, tube 1,536), not the
  unrestricted space.
- **P4 partial, and the operator's twin prediction refuted.** All 66
  primitives with S and T over Q(zeta_24), the modular identities and
  287,496 Verlinde entries PASS; Gauss sums 48 + 24 sqrt 3, central charge
  0; the Mueger split is a Z3 metric factor times a rank-22 remainder of
  dimension 1344 + 768 sqrt 3, prime subject to the rank-2 classification
  argument, and the twist multiset equals session 73's partial for
  H = {a_0, a_3} after complex conjugation (the exact S relabelling NOT
  REACHED). So the core's centre has T-order 24 while session 85's cyclic
  core centre has T-order 48: the two n = 12 cores share a fusion ring and
  the F count 8,087 but are different categories (fields of degree 8 and
  32), their centres are Z3 x (rank-22 prime) and Z3 x Sem x K, and the
  operator's prediction recorded under session 85 (rank-22 = Sem x K) is
  refuted; session 87 (line 1) independently found the remainder's
  nonidentity invertible to be a boson, not a semion. The Z2 action fixes
  42 anyons and pairs 12 orbits (96 neutral lifts, hence 84 flux anyons of
  the rank-180 bulk); the flux twists and family matching NOT REACHED.
- **The construction ledger row.** n = 12: 8 matter labels, Z2 gauge qubit,
  sign-coupled X exchange, register 3 (essential), exact local
  certificates. The cyclic twin's gauged model remains untested.

Operator's reading: the n = 12 row is filled and the register-essential
gauged SET is a new kind of entry in the ledger (the register survives inside
the matter layer, coupled only by signs). Next line-2 unit (session 88): the
anyons of the minimal model containing the rank-11 datum, the eight-label
register-3 string-net of the cyclic core C_rho, with the 66 ribbon operators
and the register's role in the K ribbons. Durable ledger:
`twelve-ribbon-ledger` v2.

## Session 87 (2026-09-30): the small-parent census, a rank-10 realization, and the law cut down to a principle

Run `tqft-mult-87-20260930-212526`: 13 executions over 14 slots, exit 0,
largest execution 29 s, peak 0.78 GB, plus one owner verification of
1,237 s; exact arithmetic only. Frozen predictions P1-P4 are in the brief.

- **P1 supported at modular-data scope.** The pointed sector of session
  80's rank-40 core centre at n = 16 is the three-fermion theory (Z2 x Z2,
  twists 1, -1, -1, -1, central charge 4) and its Mueger centralizer is a
  rank-10 modular datum of dimension 720 + 320 sqrt 5: simple dimensions 1,
  six of 5 + 2 sqrt 5, two of 8 + 4 sqrt 5, one of 9 + 4 sqrt 5; twists 1,
  1, six of -1, zeta_5, zeta_5^4; central charge 4; T-order and
  Frobenius-Schur exponent 10; S in Q(sqrt 5), T in Q(zeta_5); Verlinde
  maximum 4; all simples self-dual; unitarity, S^2 = I, (ST)^3 = -I and
  Gauss sums -(20 + 8 sqrt 5) exact; the product identity holds on all
  1,600 S entries and 40 twists under an explicit relabelling. Operator's
  exact comparison (2026-09-30, text extracted from arXiv:2308.09670): the
  factor's S (times 20 + 8 sqrt 5) and T equal Ng-Rowell-Wen's rank-10
  entry 10^(10,168)_(4,1435) entrywise in Q(sqrt 5) under the relabelling
  [0, 3, 4, 5, 6, 7, 8, 9, 2, 1], with no Galois action; they realize that
  datum as a Z5-boson condensation of SU(5)_5, and realize the other
  rank-10 datum of the same dimension, 10^(20,676)_(0,1435), as the full
  condensation of the Z4 x Z4 near-group double. So the n = 16 small parent
  gives a second exact route, from a PROVED near-group F, to a datum
  already realized by quantum groups: a check of the machine, not a new
  datum.
- **P2 refuted.** Session 73's three folded rank-66 partials agree with the
  cyclic small-parent centre in dimensions but have twelve twist-one
  simples against ten, under every Galois automorphism of Q(zeta_48); the
  folded rank-22 remainder's nonidentity invertible is a boson, not a
  semion, so it is not Sem x K and session 73's conditional primeness
  argument survives. The two n = 12 near-group doubles are not gaugings of
  one rank-66 theory (consistent with session 86's T-order 24 against 48).
- **P3 unresolved.** Only A = 1 + b with d(b) = 7 + 4 sqrt 3 survives the
  necessary-object audit in K (connectedness, self-duality, twist
  triviality, S-column positivity, branching intertwiners, local
  modular/Verlinde identities pass); the candidate local datum is pointed
  of rank 6 with q(h, k) = (-i)^(h^2) omega^(-k^2), central charge 5,
  T-order 12. The multiplication itself was not constructed (unit,
  associativity, commutativity and separability untested); the proposer's
  next test is the restricted canonical multiplication in the
  six-dimensional Hom(A x A, A), 2-4 executions.
- **P4 refuted as a uniform low-rank law; a conditional principle
  survives.** Census of the small parents (h = subgroup order, parent
  rank/multiplicity, centre rank, split pointed part, exceptional factor as
  rank; dimension; central charge, T-order, Verlinde maximum): n = 4, h = 2,
  4/1, 14, Sem(i), (7; 48 + 32 sqrt 2; 7, 8, 2); n = 8, h = 2, 6/2, 36,
  Sem(-i), (18; 480 + 192 sqrt 6; 1, 24, 3), the n = 8 parent freshly
  PROVED (`verification/0001`, 1,237 s) and its full pointed sector carrying
  a fermionic radical; n = 9, h = 3, 6/1, 12, trivial, the twisted Haagerup
  double (12; (1287 + 351 sqrt 13)/2; 0, 117, 2); n = 12 cyclic, 8/3, 66,
  C(Z3, q) x Sem(i), K (11; 672 + 384 sqrt 3; 5, 48, 3); n = 12 folded,
  8/3, 66, C(Z3, q), (22; 1344 + 768 sqrt 3; 6, 24, 3); n = 16, h = 4,
  8/1, 40, three-fermion, (10; 720 + 320 sqrt 5; 4, 10, 4). So n = 4 is not
  Ising-type, n = 8 has rank 18 with sqrt 6, and n alone does not determine
  the factor. The surviving principle: construct the small parent, measure
  a non-degenerate pointed sector, take its centralizer; gauging back needs
  compatible extension data.

Operator's reading: the census settles what the small-parent route can and
cannot do. Its one realization of a datum listed as not definitively
constructed remains K (rank 11); the rank-10 factor at n = 16 is a known
quantum-group datum reached a second way. Next line-1 unit (session 89): the
odd cyclic near-groups Z5 + 5 and Z7 + 7 from Evans-Gannon's Table 2 charts,
whose doubles Ng-Rowell-Wen cite for condensation realizations, with the
odd-cyclic splitting Z(Z_n + n) = C(Z_n, q) x E_(n+3), and K's algebra
multiplication. Durable ledger: `small-parent-final-ledger` v1, report
v0001/0001.

## Session 88 (2026-09-30): the anyons of the rank-11 model at tube level, and the two n = 12 gauged models

Run `tqft-mult-88-20260930-221124`: 12 executions over 12 slots, exit 0,
no failed executions, largest execution 246 s (`k-ribbon-modules` v1), peak
3.11 GB; exact arithmetic only. Frozen predictions P1-P4 are in the brief.

- **P1 partial.** From session 85's PROVED core (verification/0004) the
  run rebuilt the 8,087-coordinate F, the 384-dimensional tube algebra and
  the eleven neutral primitives, and constructed the 66 ribbon tensors (528
  crossing matrices, 1 x 1 to 20 x 20). PASSED: 1,088 local pull-through
  equations over 481,536 entry positions and 1,300 K crossing-support
  checks (the graphical form of off-endpoint commutation); at tube level
  66 of 66 endpoint characters (1,584 independent neutral-character
  comparisons), 66 of 66 categorical twists, and all 66 pointed-times-K
  products. NOT REACHED: the explicit tailed two-hexagon ribbon matrices,
  separately multiplied patch commutators and hexagon twist checks (0 of
  66); vacuum-corner endpoints reach only 8 of the 66 sectors, the rest
  need nonvacuum endpoint support (tails).
- **P2 refuted literally, confirmed as a word-algebra statement.** 176
  exact 3 x 3 register subblocks were retained (112 nonzero and all
  nonscalar, 64 zero by absent support). Words in two K crossing corners
  generate the full 9-dimensional matrix algebra on all eight X X X
  junction types (bases 1, A, B, A^2, AB, BA, B^2, A^2 B, A B^2), but the
  two anyons of dimension 3 + 2 sqrt 3 alone generate only dimension 3 in
  each fixed corner (their auxiliary supports differ); the 7 + 4 sqrt 3
  anyon with a supported 3 + 2 sqrt 3 anyon gives 9. Pointed transport is
  scalar on 48 of 48 register blocks after associator transport. The
  register is an essential noncommutative junction for the K anyons, not
  an autonomous qutrit gate.
- **P3 confirmed categorically.** All 36 pointed pairs, all 121 K pairs
  and all 4,356 product entries of S are reproduced by inverse-oriented
  Hopf contractions, with S_((h,a),(k,b)) = zeta_48^(-8hk) S^K_ab / sqrt 6;
  a spatial patch embedding NOT REACHED.
- **P4 partial.** The cyclic dual (verification/0003) has the Z2 grading
  and the section p_1 swapping the X's; all 66,287 F coordinates replay
  with zero failures; the register-3 gauged Hamiltonian passes the same
  certificates as session 86's folded one (A^2 = A, M^2 = M, B = AM,
  Hermiticity, [A, M] = 0, symbolic all-boundary commutation, one-face
  dimension 16 with ranks 8, 2, 1, two-face dimension 576 with ranks 16,
  16, 1, local gap 1, matching-Gauss-sector transport). The predicted sign
  distinction fails: both models have J_XXX = -I_3, scalar lambda,
  gamma = omega = 1 and the sign pattern (-, -, +); they differ in the
  field (degree 32 against 8), the core centre's T-order (48 against 24)
  and the exceptional factor (K of rank 11 against the rank-22 remainder).

Operator's reading: the anyon content of the minimal K model is certified at
tube level and the register's role is now exact; the missing piece is the
spatial one (tailed ribbons on a two-hexagon patch), which is session 90's
unit. Durable ledger: `k-anyon-final-ledger` v1, report v0001/0001.

## Session 89 (2026-09-30): Z5 + 5 and Z7 + 7 PROVED, their exceptional factors, and the odd-cyclic split

Run `tqft-mult-89-20260930-223719`: 14 executions over 14 slots, exit 0,
two failed executions (repaired), largest execution 224 s
(`odd-centre-resume` v2), peak 3.62 GB, five owner verifications; exact
arithmetic only. Frozen predictions P1-P4 are in the brief.

- **P1 confirmed.** From Evans-Gannon's Table 2 invariants, a bounded exact
  chart scan found three source-orbit presentations of Z5 + 5 (c = -1,
  zeta_3, conj zeta_3; rank 6, N_max 5, 1,497 F each, 34/49/49 distinct
  values, radical towers over Q(zeta_10) and Q(zeta_15) with degree bounds
  8, 32, 32) and two of Z7 + 7 (c = -i, +i; rank 8, N_max 7, 4,811 F each,
  82 distinct values, a tower over Q(zeta_28, sqrt 77) with degree bound
  96), exactly the counts of Evans-Gannon's Proposition 6; all five are
  PROVED (`verification/0001` to `0005`).
- **P2 confirmed for four of five centres.** Charge projection gives the
  centres of rank n(n+3): rank 40 with inventory (5, 5, 10, 20) and pointed
  metric q(g) = zeta_5^(2g^2) for the two Z5 systems with c = zeta_3^(+-1);
  rank 70 with inventory (7, 7, 21, 35) and q(g) = zeta_7^(+-g^2) for both
  Z7 systems. The Mueger split gives the exceptional factors E_8 (dimensions
  1, 1 + d, two of 2 + d, four of d; global dimension (315 + 135 sqrt 5)/2;
  central charge 4; T-order and Frobenius-Schur exponent 45; Verlinde
  maximum 2; twist exponents mod 45 of 0, 0, 27, 18, 0, 40, 25, 10 and 0,
  0, 27, 18, 0, 35, 20, 5, Galois conjugate under zeta_45 -> zeta_45^26)
  and E_10 (dimensions 1, 1 + d, three of 2 + d, five of d; global
  dimension (693 + 77 sqrt 77)/2; central charges 6 and 2, complex
  conjugates; T-order 77; Verlinde maximum 2; twist exponents mod 77 of 0,
  0, 66, 33, 55, 63, 35, 28, 21, 7 and their negatives); all four pass
  unitarity, S^2 = I, (ST)^3 = xi I, Gauss sums and Verlinde, with closed
  forms over Q(zeta_45) and Q(zeta_308) retained; all are prime at fusion-
  data scope. The c = -1 Z5 system's centre is partial: q(g) =
  zeta_5^(g^2), neutral rotation order 15, and a residual quadratic does
  not separate four simples without an auxiliary extension. Operator's
  comparison (text extracted from arXiv:2308.09670): Ng-Rowell-Wen realize,
  as "condensation reductions" of the Z5 and Z7 near-group doubles, three
  rank-8 data of dimension (315 + 135 sqrt 5)/2 and one rank-10 datum of
  dimension (693 + 77 sqrt 77)/2; E_8's dimensions, central charge 4,
  T-order 45 and twist multiset equal their 8^(45,289)_(4,308.4) exactly,
  and E_10's dimensions, central charge 6, T-order 77 and twist multiset
  equal their 10^(77,298)_(6,684.3) exactly (the S matrices were not
  replayed against the printed closed forms); the partial c = -1 system,
  with rotation order 15, is the natural candidate for their T-order-15
  entries.
- **P3 stated, not proved uniformly.** With central lifts q(g) = chi(g, g)
  and chi non-degenerate, oddness makes the pointed metric non-degenerate
  and Mueger's theorem splits the centre without condensation; the rank
  n(n+3) follows once the standard tube inventory (n, n, n(n-1)/2,
  n(n+3)/2) is proved, which was done case by case (n = 5, 7 here; n = 3,
  9 historical), not symbolically for all odd n. The T-orders 21, 45, 77,
  117 at n = 3, 5, 7, 9 fit n(n + 4), Evans-Gannon's MD_(Z_n, Z_(n+4))
  indexing.
- **P4 unresolved.** For K's algebra A = 1 + b only the formal unit
  normalization of the six-coordinate multiplication ansatz passed;
  associativity, braided commutativity and separability need the trivalent
  tube tensorator, which the retained modular tables do not supply; the
  equation sets are retained. The pointed candidate for the local modules
  (Z2 x Z3, q(h, k) = (-i)^(h^2) omega^(-k^2), central charge 5, T-order
  12) passes the modular checks and all 216 Verlinde coefficients.

Operator's reading: the odd-cyclic machine works as predicted at n = 5 and
7, reproducing from PROVED F the exceptional factors that Ng-Rowell-Wen
obtained by condensation, and the T-order pattern n(n + 4) points at n = 11
and 13, whose factors of rank 14 and 16 lie outside the classified range.
Next line-1 unit (session 91): Z11 + 11 (and Z13 + 13 if slots allow), the
c = -1 Z5 completion, and K's tensorator. Durable ledger:
`odd-centre-resume` v2, report v0002/0001.

## Session 90 (2026-09-30): the tailed ribbons of the rank-11 model, not yet spatial

Run `tqft-mult-90-20260930-230123`: 12 executions over 12 slots, exit 0,
no failed executions, largest execution 246 s, peak 3.13 GB; exact
arithmetic only. Frozen predictions P1-P4 are in the brief.

- **P1 unresolved.** The tail construction is in place: all 66 sectors have
  nonzero tail support (only 8 with a vacuum tail), the 384-dimensional
  endpoint Fourier map has 46 blocks of size 2 to 48 with 16,992
  inverse-entry checks, the 528 crossing matrices are rebuilt with 66 of 66
  endpoint characters, 66 of 66 categorical twists, 144 annular endpoint
  blocks and 704 + 64 direct pull-through equations; the spatial
  Hamiltonian on the two-hexagon patch is explicit (two 144 x 144
  plaquettes with 1,536 nonzeros each; idempotence, Hermiticity and mutual
  commutation on 103,680 entries). But the full tailed patch ribbons,
  spatial endpoint characters, framed hexagon twists and off-endpoint
  ribbon commutators were NOT REACHED (0 of 66 each): the inward-tail cup
  and vertex embedding is missing. A plain Wilson loop is not the framed
  rotation (the K_6 self-loop eigenvalue is -1 against the twist
  zeta_48^32), so the twist certificate needs the framed operator.
- **P2 unresolved.** Spatial closures NOT REACHED (0 of 121 K pairs, 0 of
  36 pointed pairs); the categorical contractions of session 88 stand.
- **P3 partial.** At corner level the word algebra has dimension 9 at all
  eight junctions and the delta pair dimension 3; pointed scalar transport
  passes 48 of 48; there are 48 nonzero off-auxiliary crossing blocks, so
  the compressed corner action is not an invariant isolated register
  action: the register carries non-abelian fusion-channel mixing.
- **P4 partial.** The 66-row anyon table is retained (label (h, a),
  dimension, twist exponent 28 h^2 + t_a mod 48 with t = (0, 0, 0, 0, 36,
  36, 32, 27, 20, 12, 3), layers, tail support); a fresh replay finds one
  necessary Lagrangian vector among 1,386 and adjunction forces rank 8 with
  maximum multiplicity 3 for fusion-category realizations of this fixed
  bulk (8 labels / register 3 against 13/12 and 16/3 elsewhere in the
  campaign); associator uniqueness and priority are not established.

Operator's reading: two sessions have left the spatial ribbon certificate
of the K model open (the proposer's estimate for the inward-tail graph of
32,256 states is 6-10 further checkpoints). Line 2 moves to the new exact
models that session 89's PROVED odd cyclic near-groups make available (the
register-essential string-nets of Z5 + 5 and Z7 + 7), and keeps the K
model's spatial ribbons as an optional target. Durable ledger:
`tailed-spatial-ledger` v1, report v0001/0001.

## Session 91 (2026-10-01): Z11 + 11 reduced to a positive source, blocked at the exact-literal interface

Run `tqft-mult-91-20260930-233224`: 14 executions over 14 slots, exit 0,
no failed executions, largest execution 782 s (`odd-chart-border` v1), peak
0.30 GB; exact arithmetic only; no new owner receipt. Frozen predictions
P1-P4 are in the brief.

- **P1 unresolved, not refuted.** The bounded exact chart scan at n = 11
  (30 labelled charts, six automorphism classes) recovered four positive
  source-chart orbits, Evans-Gannon's count, each replaying 277 exact
  source identities, with two other charts unit ideals; the system has
  rank 12, N_max 11 and 24,015 admissible F coordinates (counted, not
  materialized) over a source field that is an irreducible quartic over
  Q(zeta_132), degree 160. One canonical Cuntz coefficient has minimal
  degree 80, above the degree-64 limit of the owner's exact-literal
  interface, so no candidate could be submitted in this gauge: the
  obstruction is the encoding, not existence. At n = 13 four charts are
  unit ideals and the remaining chart gives an exact octic quotient over
  Q(zeta_26) (1,600 multiplication-commutation entries, 38 relations;
  positive embeddings untested; 44,033 F coordinates).
- **P2 not derived**, and corrected: the dimension-d simples occur (n+3)/2
  times, not (n+1)/2 (the inventories at n = 5 and 7 already say so).
- **P4 unresolved twice over.** The c = -1 Z5 system's tube algebra (135),
  rho corner (35) and seven-dimensional neutral algebra (343 associativity
  entries) are rebuilt, q(g) = zeta_5^(g^2) has trivial radical and the
  neutral rotation has order 15, but the separating quadratic does not
  split in Q(zeta_L)(sqrt d) for L = 30, 60, 120, 90; its exact polynomial
  and discriminant are retained (the proposer's next step: adjoin the
  discriminant explicitly). K's tensorator was not assembled and no
  identity beyond the formal unit normalization was added.

Operator's reading: the odd-cyclic machine's exact-representation limit is
now the binding constraint. The degree-64 literal limit is an owner contract
of the verifier interface; raising it is a repository decision outside this
campaign's authority and is flagged for the user. Session 93 (line 1) tries
the proposer-side route, a field-aware gauge descent at n = 11, with the Z13
positive embedding, the Z5 discriminant adjunction and K's tensorator as the
remaining targets. Durable ledger: `odd-cyclic-final-ledger` v1, report
v0001/0001.

## Session 92 (2026-10-01): the register-5 and register-7 string-nets of Z5 + 5 and Z7 + 7

Run `tqft-mult-92-20260930-234221`: 12 executions over 12 slots, exit 0,
one failed execution (repaired), largest execution 247 s, peak 0.95 GB;
exact arithmetic only. Frozen predictions P1-P4 are in the brief.

- **P1 confirmed at n = 5 and n = 7.** From session 89's PROVED F (the
  c = zeta_3 Z5 system, 1,497 F, 54,917 pentagon and 1,675 unitarity
  entries replayed; the c = -i Z7 system, 4,811 F) the string-nets have
  exactly the predicted sizes: theta 65, tube 135, centre 40 for Z5 + 5 and
  119, 259, 70 for Z7 + 7. Plaquette idempotence, Hermiticity, vertex
  compatibility, adjacent-face commutation and the face-gap identity pass
  by symbolic reductions over 46,656 (n = 5) and 262,144 (n = 7) hexagon
  boundary words (1,640,250 admissible states at n = 5; dense all-boundary
  matrices not enumerated); explicit unit-boundary patches: one face of
  dimension 6 (rank 1, one-violation rank 5) and two faces of dimension 65
  (ranks 6, 6, 1; one-violation rank 10; 8,450 idempotence and Hermiticity
  entries, 4,225 commutator and gap entries) at n = 5, one face 8/1 and two
  faces of dimension 119 (ranks 8, 8, 1; one-violation rank 14) at n = 7,
  face gap 1 in all cases; the local controls also pass for the other two
  PROVED Z5 systems.
- **P2 confirmed categorically at n = 5.** 40 of 40 endpoint characters,
  40 of 40 twists, 12,250 neutral pull-through entries, 325 pointed hexagon
  entries and 1,600 of 1,600 categorical Hopf closures, factoring as
  pointed times E_8; the spatial inward-tail matrices were not built. At
  n = 7 ten neutral diagonal characters and 100 closures were reached; the
  70 crossing matrices and 4,900 closures NOT REACHED.
- **P3 confirmed within Morita fusion-category string-nets.** The
  twist-one Lagrangian enumeration of the rank-40 bulk has 35 dimension
  candidates and, after 1,400 SL = L equations, exactly one surviving
  vector, L = A_0 + B_0 + sum over g != 0 of C_(0,g) (forgetting to 1,
  1 + rho and 1 + a_g + rho), of square norm 6; distinct central
  invertibles and ring forcing give N_(rho rho)^rho = 5: floor 5 with
  six fusion labels minimal. At n = 7: 462 candidates, one vector after
  32,340 equations, floor 7 with eight labels minimal, transferred to the
  conjugate system by 4,811 exact conjugation checks. The absence of
  isotropic subgroups alone would not prove the universal floor; the
  exhaustive enumeration does.
- **P4 partial.** The seven nontrivial E_8 register corners jointly
  generate the full 25-dimensional matrix algebra Mat_5 on the rho rho rho
  junction (25 word pivots, maximum word length 2), but each corner alone
  generates dimension 5; the pointed crossings are scalars zeta_5^(-g^2),
  not ordinary characters in g, so the literal character clause fails. The
  c = -1 control has rotation order 15 against 45 and remains incomplete.
  T5 (the K model's inward-tail ribbons) NOT REACHED.

Operator's reading: line 2 now has exact models with essential registers of
sizes 2, 3, 5 and 7 on 3 to 8 labels (Z2 + 2: 3/2; Z3 + 3: 4/3; the
SU(3)_6/Z3 double host: 6/2; the K host C_rho: 8/3; Z5 + 5: 6/5; Z7 + 7:
8/7), each with the floor certified by exhaustive Lagrangian enumeration,
and the same open item in every case above register 3: the spatial (tailed)
ribbon certificate. Session 94 (line 2) attacks that item on the smallest
new host first. Durable ledger: `odd-model-ledger` v1, report v0001/0001.

## Session 93 (2026-10-01): the degree obstruction at n = 11 and 13, and the c = -1 Z5 factor completed

Run `tqft-mult-93-20261001-003411`: 14 executions over 14 slots, exit 0,
one failed execution, largest execution 225 s, peak 4.33 GB (one overshoot
of the 4 GiB guard, after which guards were tightened); exact arithmetic
only; no new owner receipt. Frozen predictions P1-P4 are in the brief.

- **P1 unresolved: no diagonal or tested mixing gauge descends the degree.**
  The complete coefficient-degree histogram of the positive Z11 + 11 source
  (all 24,015 coordinates, zeros included; canonical gauge: degree 1 for
  19,380, 2 for 42, 4 for 132, 8 for 231, 10 for 400, 20 for 1,410, 40 for
  210 and 80 for 2,210; maximum 208-bit integers) and after the rescaling
  J_(rho rho)^g -> sqrt d J_(rho rho)^g (degree 80 for 1,110, maximum 145
  bits). The diagonal coordinate F[(rho, 0, 1), (rho, 0, 1)] = b(1) keeps
  degree 80 under every diagonal vertex rescaling, its square too, and
  three explicit mixing gauges also exceed the degree-64 ceiling of the
  exact-literal interface; no candidate was emitted. The general
  non-diagonal (semilinear GL_11) descent remains open. At n = 13 four
  positive involution embeddings exist (379 source identities and 33,124
  large-block unitarity entries checked) and the histogram of the 44,033
  coordinates ends at degree 96 for 1,884 of them (maximum 193 bits), so
  the same limit binds there.
- **P2 conditional only.** The tube sizes 627 / 275 / 143 (full / diagonal
  / rho corner), 3,025 current-hexagon and 1,452 tensor-law entries were
  reached; q(g) = zeta_11^(g^2) has trivial radical and Gauss phase i, so
  the centralizer's central charge would be 6 mod 8; the projector and
  neutral-algebra steps stopped at the memory guards, and rank 154, the
  inventory (11, 11, 55, 77), E_14's dimensions, T-order 165 and primeness
  stay conditional.
- **P4 half confirmed.** One explicit discriminant adjunction splits the
  four residual primitives of the c = -1 Z5 system (session 89,
  verification/0001): E_8' has rank 8, dimensions 1, 1 + d, two of 2 + d,
  four of d, global dimension 45 (1 + d) = (315 + 135 sqrt 5)/2, twists
  zeta_15^(0, 0, 12, 3, 10, 10, 5, 5), S in Q(sqrt 5), T in Q(zeta_15),
  central charge 0, T-order and Frobenius-Schur exponent 15, unitarity,
  S^2 = C, (ST)^3 = C, Gauss sums and all 512 Verlinde entries (maximum 2),
  prime at fusion-data scope, a different Galois orbit from the T-order-45
  E_8; only 1 and 1 + b survive the necessary etale conditions. Operator's
  comparison (arXiv:2308.09670 text): E_8' equals Ng-Rowell-Wen's third
  Z5-double datum 8^(15,100)_(0,308.4) by dimensions, central charge,
  T-order and twist multiset (S not replayed), so the three PROVED Z5 + 5
  systems account for two of the three rank-8 data they realize from that
  double. K's tensorator, F_bbb, R_bb, multiplication and local modules
  remain unassembled (not obstructed) for the fourth session running.
- **Correction.** Session 83's control is (Z3 x Z3) + 9, not Z9 + 9; the
  odd-cyclic table's n = 9 row rests on sessions 55/56/76.

Operator's reading: the exact-representation limit is now measured (degree
80 at n = 11 and 96 at n = 13 in every tested gauge) and is the binding
constraint of the odd-cyclic machine beyond n = 9; whether to raise the
interface's degree ceiling is an owner-contract decision for the user. Line
1's next unit (session 95) makes K's algebra its primary target, adds the
condensation trees of the rank-40 and rank-70 doubles (to account for the
remaining Ng-Rowell-Wen rank-8 datum), and gives the semilinear descent a
bounded last attempt. Durable ledger: `field-limit-final-ledger` v1, report
v0001/0001.

## Session 94 (2026-10-01): inward tails on the register-5 host, the register-7 crossings, and the spatial certificate still open

Run `tqft-mult-94-20261001-003659`: 12 executions over 12 slots, exit 0,
no failed executions, largest execution 248 s, peak 1.03 GB; exact
arithmetic only. Frozen predictions P1-P4 are in the brief.

- **P1 unresolved, with the tail construction now explicit.** On the
  six-label register-5 string-net of Z5 + 5 the cup/F embedding J of the
  135-dimensional tube algebra into the 4,725-dimensional patch space
  (4,150 nonzeros) satisfies J^dagger J = Dim(C) I on all 18,225 entries;
  an orientation defect (a tail left outside) was repaired by applying the
  sector half-braiding rather than permuting labels; 40 attachment
  matrices and 40 rank-one preparation candidates of size 4,725 x 4,725
  pass 80 sparse inverse identities and 189,000 inverse-action entry
  positions; 40 factored off-endpoint spectator commutators pass on a
  182,250-state three-face extension whose 36 plaquette blocks were
  recomputed from F (3,350 projector/adjoint, 270 zero-block and 1,476
  cup/factorization checks), and vertex compatibility passes 80
  nonendpoint support checks. NOT REACHED: spatial endpoint characters (0
  of 40) and framed hexagon twists (0 of 40); no sector is proved
  unreachable. The proposer corrects the brief: session 79 supplied
  register-aware tensors and graphical identities, not multiplied tailed
  patch ribbons.
- **P2, P3 unresolved.** Spatial closures 0 of 1,600 (all 1,600
  categorical closures replayed; they are not spatial Hopf links); the
  Mat_5 word algebra (dimension 25, each of seven generators alone 5,
  pointed scalars zeta_5^(-g^2)) is a tube-crossing statement, not an
  invariant spatial junction realization.
- **P4 partial.** Z7 + 7 at categorical scope: 70 crossing families (1,344
  nonempty blocks of size 1 to 9; 10,290 inverse-entry checks), 70 of 70
  twists, all 4,900 categorical closures (1,672 pairs directly, 3,228 by
  the checked pointed-centralizer product identity), and the Mat_7
  register certificate (dimension 49, words of length at most 2, each of
  nine generators alone 7; determinant 399 modulo 617 with 2,401
  inverse-entry checks). Register-7 spatial ribbons and the K host's 11
  neutral spatial certificates NOT REACHED.

Operator's reading: three sessions (88, 90, 94) have built every ingredient
of the spatial ribbon certificate on two hosts without closing it; the
proposer's remaining plan is concrete (bind the endpoint diagrams on the
1,350-state rho/rho block, then framing and closures; 6-10 checkpoints).
Session 96 gives that plan one dedicated session; if it does not close, the
spatial certificate is beyond the per-session budget and the user should
decide whether to keep spending on it. Durable ledger: `spatial-tail-ledger`
v1, report v0001/0001.

## Session 96 (2026-10-01): the dedicated spatial session; one endpoint binds, the other does not

Run `tqft-mult-96-20261001-014256`: 12 executions over 12 slots, exit 0,
no failed executions (two checkpoint-guard timeouts at 231 s, in
`endpoint-convention-repair` v1, repaired by the proposer in v2, and in
`endpoint-generation-and-mirror` v1, left unresolved), peak 1.64 GB;
exact arithmetic only. Frozen predictions P1-P4 are in the brief.
Declared before launch: this was the one dedicated session for the
spatial certificate; it did not close it.

- **P1 unresolved; the first endpoint closes, the second does not.** A
  corrected oriented F-cup embedding with source weight
  sqrt(d_h/(d_i d_y)) gives a 1,350 x 35 rho/rho block and five 65 x 6
  pointed blocks; with the retained Fourier inverse they define 40
  factored rank-one preparations W_a = C_i f_a eta^dagger of size 4,725 x
  4,725 (equality with session 94's preparations not established). An
  exact convention search over eight endpoint conventions found exactly
  one that passes all nine sector checks. First-endpoint characters PASSED
  40 of 40: 42 independently contracted generator intertwiners over
  578,700 entry positions; twelve rho-corner generators span the
  35-dimensional endpoint corner with words of length at most two. The
  preparation-scope certificates of session 94 were recomputed and pass
  (40 spectator commutators with 80 operator equalities on the
  182,250-state extension; 3,350 / 270 / 1,476 plaquette-block checks; 80
  vertex-compatibility checks). FAILED at the opposite endpoint: all four
  cap-only exchange conventions leave the cup image, with a retained
  nonzero exact witness in 35 of 35 non-pointed sectors (the five pointed
  sectors unresolved there). This rejects the tested repair, not ribbon
  existence. Two-endpoint open-ribbon certificate 0 of 40.
- **P2 unresolved, with the framing ingredient in hand.** The spatial tail
  rotation and its adjoint reproduce theta_a^(-1) and theta_a for 40 of
  40 sectors (98,400 intertwiner positions; the rho rotation matrix has
  18,675 nonzeros). The closed framed hexagon ribbon, which needs both
  endpoints, was not reached (0 of 40).
- **P3, P4 unresolved / untested.** Spatial closures 0 of 64 (E_8 block),
  0 of 25 (pointed), 0 of 1,600; the compressed crossing algebra has
  dimension 25 and the 35-dimensional endpoint corner is a different
  algebra; K-host transfer 0 of 11.

Operator's reading: over sessions 88, 90, 94 and 96 the register-5 host
now has every local ingredient (embedding, one bound endpoint, spectator
commutation, framing rotation) but no two-endpoint string operator. The
obstruction is localized: the target endpoint needs a binding that is not
a cap-only exchange of the source one. Line 2 pauses at this point; a
fifth session is the user's call. Durable ledger:
`spatial-certificate-ledger` v1, report v0001/0001.

## Session 95 (2026-10-01): K's algebra constructed, the Z5 condensation tree settled, the n = 11 descent obstructed

Run `tqft-mult-95-20261001-013806`: 14 executions over 14 slots (seven
replays of retained methods, seven new methods), exit 0, one failed
execution (the closing export `algebra-trees-final-ledger` v1: assertion in
its construct step after 232 s at 3.54 GB; thirteen reports survive), largest
execution 244 s, peak 3.54 GB; exact arithmetic only. Frozen predictions
P1-P4 are in the brief.

- **P1 supported at the scoped level: K's algebra is explicit.** With b the
  boson of K of dimension 7 + 4 sqrt 3 = (2 + sqrt 3)^2, the trivalent maps
  of A = 1 + b were solved from the half-braiding intertwiner equations and
  composed through the ambient associator: F^{bbb}_1 = I_2, R^1_{bb} = 1,
  R^b_{bb} = diag(1, -1) in an adapted orthonormal basis (the full
  F^{bbb}_b is 29 x 29 and unretained); the six multiplication coordinates
  are u = l = r = 1, p = (2 + sqrt 3) e^{2 i phi}, v = sqrt(6 + 4 sqrt 3)
  e^{i phi}, w = 0, a single basis-change orbit. PASSED: unit, full ambient
  associativity, commutativity, specialness, both Frobenius identities,
  separability with the bimodule section m^dagger/(8 + 4 sqrt 3), twist and
  S-column checks. NOT REACHED: the retained full centre pentagon/hexagon
  certificate, the restricted canonical-map test, explicit local-module
  actions. The local modules of A form a pointed modular category of rank
  6: q(h, k) = (-i)^{h^2} omega^{-k^2}, central charge 5, T-order 12,
  identified by the pointed classification after exact branching.
  Operator's check: dim K / (dim A)^2 = 96(7 + 4 sqrt 3) / (8 + 4 sqrt 3)^2
  = 6 and c = 5 = -(2 + 1) mod 8, so K_A^loc is the reverse of
  C(Z3, omega^{x^2}) x Sem(i), K's complementary Mueger factors in
  Z(C_rho). Consequence to be tested (session 97): condensing 1 + b in the
  whole Z(C_rho) gives Z(Vec_{Z6}^omega) with omega of order 2, and the
  eight-label core's category of A-modules is pointed of rank 6, so the
  K-host string-net is one boson condensation above the double semion
  stacked with the Z3 toric code.
- **P2 settled: the Z5 tree is 40 -> 25 -> 1.** Exhaustive necessary-object
  sieves leave only 1, 1 + b_0 and the canonical Lagrangian object L; all
  three Z5 + 5 algebras 1 + b_0 were constructed (p = sqrt(1 + d_5), v =
  sqrt(d_5); every algebra identity passes). The local modules of 1 + b_0
  are pointed of rank 25 with q(g, k) = zeta_5^{a(g^2 - k^2)}, c = 0 (the
  Z5 toric code); restricted to the exceptional factor, E_8 and E_8' cover
  C(Z5, zeta_5^{-a k^2}) with a = 2 (c = 4) and a = 1 (c = 0). The
  predicted third same-dimension rank-8 route is excluded by dimension:
  every surviving nontrivial condensation has local dimension at most 25.
  The final step's two isotropic lines have identical lifted objects; their
  lifts and algebra-isomorphism classification remain unresolved.
- **P3 unresolved.** Z7 + 7: candidate tree 70 -> 49 -> 1 with E_10^{+-}
  (rank 10, dimension 77(1 + d_7), c = 6 / 2, T-order 77, dimensions 1,
  1 + d_7, three of 2 + d_7, five of d_7) covering C(Z7, zeta_7^{-+ k^2});
  primality and branching pass, the multiplication is not constructed.
- **P4 unresolved, with an exact obstruction to the tested descent.** At n
  = 11 the GL_11 semilinear intertwiner system has rank 120 on 121
  variables, so only scalar solutions exist and they fail the b(1)
  condition; deg eta = 80, deg eta^2 = 40. Canonical-gauge degree histogram
  1: 19,380; 2: 42; 4: 132; 8: 231; 10: 400; 20: 1,410; 40: 210; 80:
  2,210; rescaled 1: 19,380; 2: 53; 4: 352; 10: 400; 20: 2,620; 40: 100;
  80: 1,110. No candidate emitted.

Operator's reading. (i) The covering law: every exceptional Mueger factor
built in the campaign (E_8, E_8', E_10, K) carries one nontrivial etale
algebra 1 + b with b non-invertible whose local modules are pointed; each
exceptional phase is an abelian gauge theory with one non-invertible boson
un-condensed, which suggests the reverse search (un-condensing one boson
from a pointed theory) as a construction method. (ii) n = 11: phi(165) =
80, so the coefficient field is Q(zeta_165)-sized and its degree-40 subfield
is real; unitary-gauge invariants are real and lie in degree at most 40 <
64, so the exact-literal ceiling is met exactly when Z11 + 11 admits a gauge
over the real subfield, i.e. when it is equivalent to its complex conjugate
with trivial descent obstruction. The Frobenius-Schur indicators of rho
decide the first condition exactly.

## Session 97 (2026-10-01): the covering law confirmed at the modular level, the Z7 algebra built, and Z11 + 11 proved to have no real gauge

Run `tqft-mult-97-20261001-030407`: 14 executions over 14 slots, exit 0, six
executions ended on proposer-side defects (five versions of the Z7 algebra
method before v6 passed; one unreported first version of the invariant
method), largest execution 253 s, peak 0.91 GB; exact arithmetic only. Frozen
predictions P1, P2 are in the brief. Durable ledger:
`covering-law-and-definition-ledger` v1, report v0001/0001 (22,565 bytes).

- **P1, K: the local modules match the reverse of the complementary factors
  exactly.** From the retained multiplication of A = 1 + b and K's S and T,
  the local modules have rank 6, all dimensions 1, twists zeta_12^(0, 8, 8,
  9, 5, 5), q(h, k) = (-i)^(h^2) omega^(-k^2), S = (-1)^(h h')
  omega^(2 k k') / sqrt 6 in the retained inverse-oriented convention; the
  comparison with the reverse of C(Z3, omega^(x^2)) x Sem(i) passes with a
  relabelling and no Galois action (66 branching equations, 36 S entries, 6
  twists, 216 Verlinde coefficients). The whole-centre local data are the
  36 anyons of Z(Vec_{Z6}^omega) with omega of class 3 in H^3(Z6, U(1)) =
  Z6 (order 2: nontrivial on Z2, trivial on Z3), the double semion stacked
  with the Z3 toric code; explicit local actions and a braided functor
  remain unconstructed. **The operator's boundary claim is refuted:** the
  forgetful image of b in C_rho is 1 + x_1 + x_2 (dim x_i = 3 + 2 sqrt 3),
  so A forgets to 2 * 1 + x_1 + x_2, End_A(A) has dimension 2, the tensor
  unit of the ordinary-module category is not simple, and that category is
  not Vec_{Z6}^omega; its simple objects are unresolved (it is a two-corner
  multifusion category whose corners have dimension 6, operator's reading).
  Likewise the Z5 and Z7 algebras forget to 2 * 1 + rho, so the "n
  invertible modules" statement of the brief does not follow.
- **Z7 + 7 closed at the algebra level.** Both central multiplications of
  1 + b_0 pass (p = sqrt(1 + d_7), v = sqrt(d_7), section
  m^dagger/(2 + d_7)): per system 64 half-braiding checks, 152
  associativity, 21 commutativity and 152 coordinates for each Frobenius
  identity, plus unit, specialness and separability. The tree 70 -> 49 -> 1
  is supported as an exact algebra/modular-data construction with
  exceptional locals C(Z7, zeta_7^(-+ k^2)); full centre certification
  and explicit local actions open.
- **P2, Z11 + 11: no real gauge exists.** All 1,815 tested block traces
  tau are real (the 144 rho rho rho -> rho blocks have degree 2, the rest
  are rational). The Frobenius-Schur indicators of rho on Hom spaces of
  dimensions 1, 11, 132, 1,573 are (nu_2, nu_3, nu_4, nu_5) = (1,
  -zeta_3, 0, (1 + sqrt 5)/2): nu_3 is non-real, so by Ng-Schauenburg
  gauge invariance with the canonical pseudo-unitary pivotal structure the
  category is not equivalent to its complex conjugate and admits no real
  gauge. A gauge-invariant spectral contraction recovers b(1) of degree 80,
  and an exact generator-span test gives the matching upper bound: the
  minimal common coefficient field has degree 80. Corrections to the
  brief: session 95's eta^2 is not real, the identification of the field
  with Q(zeta_165) is unproved, and a common-field degree of 80 does not by
  itself prove that every gauge contains an individual coefficient of
  degree above 64. No candidate, no validate call. At n = 13 the tested
  indicators are (1, 1, 0, 0), all real; E_14 not reached.
- **Covering table (all algebras 1 + b):** E_8 (dim b = 1 + d_5) covers
  C(Z5, zeta_5^(-2 k^2)); E_8' covers C(Z5, zeta_5^(-k^2)); E_10^(+-) (dim
  b = 1 + d_7) cover C(Z7, zeta_7^(-+ k^2)); K (dim b = 7 + 4 sqrt 3)
  covers the anti-semion stacked with the reverse Z3 anyons. The direct
  covering part of P1 is supported; uniqueness of the algebra is
  unresolved. Reverse construction as stated by the proposer: dimension
  and branching equations as a sieve, then coherent N/F/R, a constructed
  multiplication with every identity, and explicit local modules.

Operator's reading. The degree-64 ceiling is now a decision, not a
diagnostic: Z11 + 11 has no real gauge and its coefficients jointly need a
degree-80 field, so the candidate can enter the interface only if the
ceiling is raised to at least 80 or a field-tower literal is added (owner
contract; theory and integration co-review). At n = 13 the coefficient field
is an octic extension of Q(zeta_26) of degree 96 and every tested indicator
is real, so a real gauge may exist and would place all coefficients in the
degree-48 real subfield, inside the ceiling; session 98 tests this by the
linear descent system.

## Session 98 (2026-10-01): no real form for Z13 + 13 either, and a bounded census of one-boson covers

Run `tqft-mult-98-20261001-041521`: 14 executions over 14 slots, exit 0, no
failed executions, largest execution 100 s, peak 0.11 GB; exact arithmetic
only. Frozen predictions P1, P2 are in the brief. Durable ledger:
`real-obstruction-and-reverse-sieve-ledger` v2, report v0002/0001.

- **P1 refuted: Z13 + 13 has no real gauge.** The coefficient field L =
  Q(zeta_26)[u]/p_8(u) has degree 96, is closed under complex conjugation,
  and has a real fixed field of degree 48. The proposer states the
  vertex-gauge equations as quadratic (350 normalized unknown entries, 377
  with unit channels, 44,033 nonunit equations). An exact scalar obstruction
  settles the question before any system is solved: the one-by-one block
  F^{g_1 rho g_1}_rho equals zeta_13 and its scalar vertex gauges cancel, so
  conjugation with labels fixed requires (zeta_13 - zeta_13^-1) x = 0 with x
  nonzero (rank 1, nullity 0). The only relabellings that absorb
  conjugation are g -> 5g and g -> 8g, both of which square to inversion
  rather than the identity, so the object-level descent cocycle cannot
  close. No re-gauged histogram, no candidate, no validate call; the
  canonical histogram stays 1: 36,528; 2: 219; 4: 338; 12: 2,604; 24: 288;
  48: 2,172; 96: 1,884 (193 bits). Whether some complex gauge keeps every
  individual coefficient at degree at most 64 remains unresolved: a common
  field of degree 96 does not exclude it.
- **P2 unresolved: the bounded reverse sieve.** Over quadratic fields with
  D in {2, 3, 5, 6, 7, 10, 13, 17, 21} and dimensions a + b w with -2 <= a
  <= 8, 0 <= b <= 4, after Galois, formal-codegree and elementary fusion
  filters the surviving dimension inventories are: target C(Z3, q), ranks
  5-8: 2, 10, 11, 13; target C(Z5, q), ranks 7-8: 4, 9; target C(Z3, q),
  ranks 9-10: 26, 27; target Sem x reverse Z3, ranks 9-10: 18, 41. These
  161 inventories pass necessary conditions only; none is a modular
  category. E_6 survives as the dimension control; E_8 and E_8' share one
  inventory whose retained modular branching was replayed. A rank-9 ring
  with three simples each of dimension 1, 1 + sqrt 3 and 2 + sqrt 3 passed
  all 6,561 associativity equations, but its proposed cover fails: the
  ordinary-module Gram matrix forces a module of dimension (1 + sqrt 3)/2,
  not an algebraic integer. No N/F/R candidate. Corrections: the free-module
  functor does not in general land in local modules; K's retained cover is
  Sem(-i), not Sem(i), stacked with the reverse Z3 anyons.
- **E_14 not reached.**

Operator's reading. Both large odd near-groups now have exact obstructions
to a real form: at n = 11 the third Frobenius-Schur indicator is non-real,
at n = 13 the gauge-invariant block zeta_13 forces a relabelling of order
four. Neither result excludes descent to a non-real subfield of degree at
most 64: at n = 11 an involution of the coefficient field that fixes zeta_33
and inverts zeta_5 preserves d, nu_3 and nu_5, and at n = 13 an involution
acting trivially on Q(zeta_13) needs only an involutive relabelling. Session
99 runs this Galois-descent census over all involutions and continues the
sieve with fusion-ring enumeration and the modular character-table test.

## Session 99 (2026-10-01): the Galois-descent census; only the non-split inversion form closes, and the split field is degree 80 / 96

Run `tqft-mult-99-20261001-045044`: 14 executions over 14 slots, exit 0, four
executions without a passing status (two hit the proposer's 781 s operating
guard in the first census version, two key errors in the second; the third
version passed), largest execution 781 s, peak 0.27 GB; exact arithmetic
only. Frozen predictions P1-P3 are in the brief. Durable ledger:
`galois-descent-census-ledger` v1, report v0001/0001.

- **The fields, exactly.** With theta = b(1): at n = 11 the coefficient
  field is L = Q(zeta_33)[theta] of relative degree 4 and absolute degree
  80 (the source presentation lived in a degree-160 field; all F
  generators lie in L); at n = 13 it is Q(zeta_13)[theta] of relative
  degree 8 and absolute degree 96. L_11 is NOT Q(zeta_165): modulo 67 at
  zeta_33 = 4 its quartic factors as 2 + 2 while the cyclotomic extension
  would need degree 4 (the operator's brief assumed Q(zeta_165);
  corrected). Normality over Q and the full automorphism groups remain
  unresolved, so the involution table is not asserted exhaustive.
- **P1, P2 refuted in the form predicted; the closing census is complete
  in scope.** Let beta fix the cyclotomic base and send b(g) to b(-g), and
  c be complex conjugation. At n = 11 beta (fixed degree 40) fixes d, nu_2
  to nu_5, chi(g, h) and the block traces and closes with psi = -1; c and c
  beta change nu_3 and give no equivalence. At n = 13 beta (fixed degree
  48) closes with psi = -1; c and c beta fix the indicators but invert
  zeta_13 and need psi = 5 or 8, which cannot close. The possible-closing
  subgroup census is complete: only beta can close (a quadratic extension
  over Q(zeta_33, d) and an irreducible quartic modulo 53 over Q(zeta_13,
  d)). For beta the permutation gauge P replays all 24,015 / 44,033 nonunit
  F coordinates with P beta(P) = 1 and lambda = 1; the fixed fields are
  Q(zeta_33, sqrt 5) (degree 40) and Q(zeta_13, b(1) + b(-1)) (degree 48).
  But beta permutes the invertible simples g and -g: this is a NON-SPLIT
  descent, not a split N/F gauge of degree 40 or 48; the retained local
  Hilbert-90 basis does not split those object orbits. Conditional on the
  retained research inputs, the gauge-invariant spectral contraction gives
  minimum SPLIT common coefficient-field degrees 80 and 96. This does not
  prove a per-coordinate degree-64 obstruction; the minimum non-split
  fields are unresolved. Candidates 0, validate calls 0.
- **P3 confirmed at rank <= 8.** All 36 inventories for the target C(Z3,
  q) were exhausted with N <= 3 and all compatible dualities: rank 5, 2
  inventories, 0 associative rings; rank 6, 10 inventories, 1 ring, 2
  modular-data classes; rank 7, 11 inventories, 0 rings; rank 8, 13
  inventories, 4 rings, all failing the actual formal codegrees (trace 229
  against the required 324). The rank-6 ring is the E_6 control: six
  labelled solutions, exactly two conjugate classes after relabelling,
  twist order 21, Gauss-sum phase +-i, pointed-Z3 branching; symmetry,
  unitarity, balancing, Vafa relations and the anomaly-aware modular
  equations pass. No fresh centre-S comparison, braided equivalence or
  etale-algebra construction is claimed. E_14 and the rank 9-10
  inventories were not reached.

Operator's reading. The interface question is settled at the level that
matters for the current contract: the split, simple-labelled N/F of Z11 + 11
and Z13 + 13 needs a common coefficient field of degree 80 and 96
respectively, and no real or split subfield form exists; whether every
individual coefficient could be forced below degree 64 in some gauge is an
unproved and contrived possibility. The user decides whether to raise the
ceiling or add a field-tower literal. The bounded sieve now says that up to
rank 8 the only modular categories covering the Z3 anyons by one
non-invertible boson are the E_6 pair.

## Session 100 (2026-10-01): Z3 + 6 PROVED by condensation, the first exact F at the m = 2|G| edge

Run `tqft-mult-100-20261001-055539`: 14 executions over 14 slots, exit 0, six
executions without a passing status (four versions of the centre method:
assertion, 791 s operating-guard timeout, assertion, extension-needed
assertion; one 454 s ribbon timeout; the closing ledger's S-comparison
assertion), largest execution 791 s, one execution sampled 4.10 GiB (above
the requested 4 GiB cap, recorded); exact arithmetic only. Frozen
predictions P1-P4 are in the brief. Session 22's direct Cuntz route was not
used.

- **P1 confirmed, with a correction: Z3 + 6 has a PROVED exact F.** In the
  PROVED (Z2 x Z6) + 12 (session 68) the 2-torsion subgroup K = {(0,0),
  (0,3), (1,0), (1,3)} with the nonzero class of H^2(K, U(1)) = Z2,
  mu((a, 3b), (c, 3e)) = (-1)^(bc), lifts to a central algebra A on the
  anyons a_0, a_3, a_6, a_9 (64 cocycle, 1,296 half-braiding, 208
  central-product, 52 unitarity and 16 braided-commutativity equations;
  connected, separable with section m^dagger/4). Its right modules are
  three coset modules and rho' whose underlying object is 2 rho (the brief
  said rho), so d' = 3 + 2 sqrt 3 and rho'^2 = 1 + g + g^2 + 6 rho'. The
  module associator gives a rank-4 presentation with 19 nonzero N entries
  and 1,883 F coordinates, 69 distinct coefficients generating
  Q(i, 12^(1/4)) of degree 8; coisometric balanced recoupling passed 192
  tree equalities, 82,083 pentagon entries and 2,034 unitarity entries;
  one validate call returned PROVED (verification/0001, receipt
  a2447899...; kernel: all pentagon equations hold in the multiplicity
  lane). To the operator's knowledge this is the first explicit verified
  F of a near-group with m = 2|G| anywhere; identity and novelty are not
  computed.
- **P2 partially confirmed.** The charge-first centre from the new F gives
  (theta, tube, centre) = (54, 96, 27), 27 primitive idempotents, exact S
  and T over Q(zeta_12), T-order 12, central-charge phase 1, Verlinde
  maximum 5, and the checked Mueger split C(Z3, q) x E_9 with q(a) =
  exp(2 pi i a^2/3) (729 tensor-product S entries). E_9's dimensions and
  twists agree with the retained rank-9 SU(3)_9/Z3 datum, but the final
  cross-session S comparison hit a sparse-checkpoint decoding bug; the
  corrected comparison is retained unexecuted, so no relabelling or
  Galois witness is claimed (Yu's theorem is matched at the level of
  dimensions and twists, not yet S).
- **P3 partially confirmed.** The exact Z3 charge projectors on the
  six-dimensional junction space have ranks (2, 2, 2) and an explicit
  unitary Fourier basis identifies it with C^3 tensor C^2; the flavour
  doublet is the projective K-module realized by Pauli matrices with XZ =
  -ZX. In the chosen gauge one F entry mixes flavour sectors, so a canonical
  identification of the flavour factor, and Izumi's Case I / II / III, remain
  unresolved.
- **P4 only scoped.** The nontrivial cocycle fails central commutativity in
  the inspected canonical-lift charts at n = 8 and n = 16; session 70's
  parent is Z4 x Z4 + 16, not (Z2)^4 + 16 (brief corrected). Only n = 12
  succeeds among the solved parents. The parents K x G that would give the
  five open targets Z5 + 10, Z6 + 12, Z7 + 14, Z8 + 16 and (Z3 x Z3) + 18
  have orders 20, 24, 28, 32 and 36, beyond the current chart machinery.

Operator's reading. The multiplicity-doubling mechanism is now exact on one
case: a register of multiplicity 2|G| is the group's Fourier space tensored
with the two-dimensional projective module of a Klein four-group, and the
m = 2|G| near-group is the Klein-four condensation of an m = |G| near-group
whose group contains K. For line 2 this yields a new exact-model target: a
four-label string-net with a six-dimensional register whose bulk is the Z3
anyons stacked with SU(3)_9/Z3.

## Session 101 (2026-10-01): Yu's theorem verified from the F, the flavour algebra from F alone, both Z3 + 6 conjugates PROVED, the n = 20 parent reduced

Run `tqft-mult-101-20261001-071622`: 10 executions (the proposer closed the
session with its evidence ledger at ten), exit 0, five executions without a
passing status (a key error and an assertion in the register audit, a key
error in the conjugate checkpoint, one n = 20 elimination that timed out and
lost its oversized report, one n = 20 field-division defect), peak 0.30 GiB;
exact arithmetic only. Frozen predictions P1-P4 are in the brief. Durable
ledger: `session-one-o-one-evidence-ledger` v1, experiment 1.

- **P1 confirmed: E_9 is the retained SU(3)_9/Z3 datum exactly.** With
  session 58's S converted to the inverse-monodromy convention (T
  unchanged), the zero-based permutation (0, 4, 5, 1, 2, 3, 6, 7, 8) with
  k = 1 (no Galois action) matches 81 S entries, 9 twists and 9
  dimensions; against session 73's 27 local modules of Rep(K) the match
  covers 729 S entries, 27 twists and 27 dimensions. The pointed factor is
  C(Z3, q) with q(a) = eta^(a^2), eta = e^(2 pi i/3). Yu's description of
  Z(Z3 + 6) is thus verified at modular-data level from an explicit F; no
  braided equivalence is constructed.
- **P2 confirmed in its intrinsic part, qualified in its obstruction
  part.** From F alone, D = F^{g r r}_r[r; r] and U = F^{r g r}_r[r; r]
  satisfy U D = omega^2 D U and generate M_3 tensor I_2 on the
  six-dimensional junction space; their commutant is I_3 tensor M_2, the
  flavour algebra, with charge ranks (2, 2, 2) and a Pauli basis X^2 = Z^2
  = 1, XZ = -ZX. The algebra is gauge-covariant; its generators are not
  canonical. For M = F^{r r r}_r[r; r] the equations [M, H tensor 1] = [M,
  1 tensor H] = 0 have rank 35 in 36 unknowns, so only scalars survive: no
  vertex gauge preserves the flavour factor independently at both
  vertices. This does not exclude every tensor-factorization ansatz.
  Izumi's Section 10 case remains unresolved (the defining antiunitaries,
  rotation and intertwiner are not in the retained records). Correction to
  the brief: the parent's K-lifted anyons condense; they do not survive as
  four pointed anyons of Z(Z3 + 6).
- **P3 confirmed: the second conjugate is PROVED.** Complex conjugation
  separates the two categories by the third Frobenius-Schur indicator of
  rho', 3 - i sqrt 3 against 3 + i sqrt 3; the Galois group of
  Q(i, 12^(1/4)) is D4 of order 8, and an explicit fourth-root vertex gauge
  pairs the t -> -t images, leaving two orbits among the four
  positive-unitary images. The conjugate presentation (1,883 F
  coordinates; 82,083 pentagon and 2,034 unitarity entries replayed)
  validated PROVED in one call (verification/0001 of this run). The two
  conjugates descend from session 68's charts 11 and 24 (relabelling and 16
  cocycle-transport equations retained); no identification with an
  Evans-Gannon table omission is claimed.
- **P4 unresolved after exactly three executions.** The hyperbolic-K chart
  of (Z2 x Z10) + 20 (K-form (-1)^(a epsilon), Z5 quadratic form
  zeta_5^(-2 j^2), bicharacter zeta_5^(4 j k)) has 20 complex B variables;
  21 Fourier/normalization equations of rank 14 leave 6 free variables; the
  Cuntz moments are 20 quadratic and 400 cubic equations over
  Q(zeta_30, sqrt 30) of degree 16, or in a seven-variable encoding 222
  normalized moments on 112 monomials with rowspace rank 86. The first
  elimination timed out, the second recovered the exact recipe, the third
  stopped on a field-division defect. No positive source, F, validation or
  centrality test was reached; no nonexistence claim. Correction to the
  brief: the child Z5 + 10 would have d = 5 + sqrt 30, not 5 + sqrt 35.

Operator's reading. Both Z3 + 6 categories are now in the verified corpus
with their centre identified exactly, and the multiplicity-6 register is an
interacting flavour doublet rather than six independent channels. The
doubling law (every m = 2|G| near-group is a Klein-four condensation of an
m = |G| near-group on K x G) has exact evidence only at |G| = 3; the n = 20
parent is reduced to a six-variable exact system in a degree-16 field,
inside the interface ceiling, and session 102 attempts its solution and the
condensation to Z5 + 10, session 22's first open case.

## Session 102 (2026-10-01): the frozen (Z2 x Z10) + 20 chart is exactly inconsistent

Run `tqft-mult-102-20261001-081350`: 6 executions (the proposer closed the
session with its evidence ledger after the certificate), exit 0, two
executions without a passing status (a constant-consequence assertion in
the first triangular version and an assertion in the first ledger version),
about 39 s of parent computation in total, peak 119 MiB; exact arithmetic
only. Frozen predictions P1-P3 are in the brief. Durable ledger:
`session-one-o-two-evidence-ledger` v2, report v0002/0001.

- **P1 resolved by its certificate alternative: the frozen chart has no
  solution.** With the field arithmetic of Q(zeta_30, sqrt 30) (degree 16)
  repaired through checked norm inverses, the exact replay of the retained
  hyperbolic-K chart, including the phase c = zeta_30^25, gives 0 formal
  solutions and 0 positive sources. A complete witness uses 11 quadratic
  and 59 cubic moments: sum_i w_i f_i - (h^2 - 30) T =
  106,971,111,685,234,939,255,289,777,789,700, a nonzero integer, with
  all 21 Fourier/normalization equations replayed, T of 25 terms and zero
  remainder; a separately implemented phase-polynomial replay
  (`twenty-certificate-replay` v1) reproduces the certificate. No F was
  emitted (the rank-21 presentation would need 216,282 nonunit
  coordinates), no validate call was made. This is retained exact research
  evidence for one chart, not an owner verdict and not a nonexistence
  statement about (Z2 x Z10) + 20.
- **P2 blocked, P3 not reached.** Without a PROVED parent no centrality,
  module or associator certificate exists; the abstract Klein-four
  calculation (64 cocycle identities, 16 Pauli projective products) is not a
  central-algebra certificate. The hypothetical Z5 + 10 presentation would
  need 12,897 nonunit F coordinates. Charge ranks (2, 2, 2, 2, 2), the
  flavour algebra, the Mueger split and the exceptional rank 13 remain
  guesses.
- **Untested:** the phases c = zeta_30^5 and zeta_30^15 and the other
  bicharacter and refinement choices of Z2 x Z10; the proposer estimates
  one preflight of at most 850 s per phase and records order-24 and
  register-10 costs.

Operator's reading. The doubling route to Z5 + 10 is neither open nor
closed: one chart is exactly dead, the chart family is not yet exhausted.
Since the moment certificate costs seconds, session 103 runs the complete
chart census; an exhaustive set of unit-ideal certificates would be a scoped
nonexistence theorem for (Z2 x Z10) + 20 and would close the Klein-four
route to Z5 + 10 (not Z5 + 10 itself), while one consistent chart reopens
the full solve.

## Session 103 (2026-10-01): the complete chart census of (Z2 x Z10) + 20; four charts survive with positive sources, the F is assembled but not yet validated

Run `tqft-mult-103-20261001-084051`: 14 executions over 14 slots, exit 0,
three executions without a passing status (two assertion versions of the
Cuntz-formula checkpoint, one 782 s operating-guard timeout in the corrected
coherence replay), largest execution 782 s, peak 0.68 GiB; exact arithmetic
only. Frozen predictions P1-P3 are in the brief. Durable ledger:
`session-one-o-three-evidence-ledger` v1, experiment 1 (the complete
30-row table with parameters, timings, integer witnesses, digests,
hypotheses and limitations).

- **P1 confirmed at the source level: the census is complete and four
  charts survive.** The atlas has 192 labelled charts (16 nondegenerate
  symmetric bicharacters, four even refinements each, three
  Gauss-compatible phases) and 30 representatives under the 24 group
  automorphisms; completeness is conditional on Izumi's positive unitary
  (C*) m = |G| normal form with its sign reduction and does not cover
  non-unitary fusion categories. 26 representatives (144 labelled charts)
  carry integer unit-ideal certificates, each freshly re-evaluated in
  1.3-7.8 s (integer-weight digests matched, all Fourier rows replayed,
  every weighted remainder zero); all three phases of session 102's frozen
  hyperbolic chart are among them. Four representatives (48 labelled
  charts) survive, all with refinement bits (0, 0): charts 4 and 5 with
  bicharacter parameters (u, v, w) = (0, 1, 1) and c = zeta_60^20,
  zeta_60^40; charts 15 and 17 with (0, 1, 3) and c = zeta_60^10,
  zeta_60^50. Each survivor reduces exactly from 6 to 3 to 1 variables,
  ending in a quadratic; both roots at h = +sqrt 30 pass the original
  moment equations and the conjugation/positivity audit (20
  source-conjugation identities per root): eight positive-source solutions,
  not eight equivalence classes.
- **P2 incomplete: assembled, not validated.** For chart 4 all 216,282 F
  coordinates were assembled as exact factored expressions (35,022
  nonzero, 440 distinct values); a mixed-block orientation error was
  detected and corrected; the corrected replay passed unitarity but
  exhausted the operating guard during the pentagon equations, and the
  canonical-literal emission did not produce a candidate. No validate call,
  no receipt. The working coefficient tower has dimension bound 128; the
  individual-coefficient bound 64 was asserted in the assembly but the
  minimal degrees are not established.
- **P3 unreached.** The inherited ansatz of individually central invertible
  lifts for the Klein-four algebra meets chi(k, k) = -1; this does not
  exclude a mixed half-braiding on the whole algebra. No child
  presentation, no Z5 + 10.
- **Scope.** No nonexistence theorem follows and the doubling route is not
  closed; Z5 + 10 remains open. The next parents, (Z2)^2 x Z6 + 24 and
  Z2 x Z14 + 28, would need 428,978 and 768,938 nonunit F coordinates, and
  the current two-generator implementation does not handle rank-3 groups.

Operator's reading. The Cuntz-level existence of (Z2 x Z10) + 20 in four
charts is the strongest line-1 evidence so far for a near-group not in the
campaign's record; its validation is a matter of a staged pentagon audit and
a literal emission within the interface, which session 104 attempts, with
the owner verifier as the authority. The verifier's wall budget may bind at
216,282 coordinates with coefficients up to degree 64.

## Session 104 (2026-10-01): the chart-4 F of (Z2 x Z10) + 20 passes its full pentagon audit and enters the owner verifier, which was terminated without a verdict

Run `tqft-mult-104-20261001-102136`, interim record written while the
session's single validate call is still inside the owner verifier; amended at 13:12 when the session was
terminated at the user's instruction (closing paragraph below). Final
counts: ten executions, four methods, one candidate, one validate call
without a returned verdict, one ledger error.

- **The audit passed.** The staged pentagon audit of session 103's corrected
  chart-4 assembly passed more than 96 million pentagon entries with zero
  violations: six staged blocks (one of 1,067,477 and several of 3,503,600
  entries, one block cut partway by the 781 s guard with no violation) and
  the four-rho blocks evaluated in collected form (3,688,000 and
  77,280,000 entries in 97 s and 198 s). Unitarity passed. The
  canonical-literal emission succeeded: 216,282 coordinates whose
  minimal-polynomial degrees are 1: 190,386; 2: 432; 4: 3,064; 8: 6,720;
  16: 4,416; 32: 6,720; 64: 4,544, with 56 distinct minimal polynomials
  (25 of degree at least 32), every one inside the degree-64 ceiling.
- **The owner verifier accepted the literal and is computing.** Its exact
  value reconstruction of the 216,282 coordinates finished quickly; its
  coefficient home-field construction (466 relative merges) reached a home
  field of degree 64 by merge 58, and merge 66, the factorization of a
  degree-64 polynomial over that field, had run for more than forty
  minutes at the time of this record (Julia process alive at 94 minutes
  total, 1.4-2.7 GB). The launcher's identity budget of 3,600 s did not cut
  the verification wall clock. No verdict yet; no receipt.

Operator's reading. The bottleneck is not the mathematics but the
presentation: 56 distinct minimal polynomials up to degree 64 force the
verifier to build a home field of degree 64 or 128 by expensive merges. The
remedy is a field-minimizing gauge before emission. Independently, the
child Z5 + 10 (12,897 coordinates) can be validated on its own presentation
whatever the parent's verification state. Session 105 is launched in
parallel on both; the verifier is left running.

**Termination (13:12, at the user's instruction).** The owner verifier had
run for 2 h 15 min and was still inside `COEFFICIENT_HOME_FIELD_FACTORIZATION`
at merge 66 of 466, the same degree-64 factorization since 11:54 (78 min on
one merge; 65 merges completed in the first 57 min), at about 2 GB RSS. The
tmux session, the worker and the Julia process were stopped; the single
validate call returned no verdict and the ledger records the validation with
no outcome. The chart-4 candidate therefore remains proposal material: its
F passed the proposer's pentagon audit of more than 96 million entries, but it
is unverified by the owner and is neither PROVED nor DISPROVED. The launcher's
`--identity-budget 3600` did not bound the verifier's wall clock. The open
owner-interface question for the user is the cost of degree-64 home-field
verification at 216,282 coordinates (hours without a measured end against
31 s for the 1,883-coordinate Z3 + 6 children), which session 105 showed to
be intrinsic to this category, not a presentation artefact.

## Session 105 (2026-10-01): no central Klein-four algebra on the chart-4 parent, and the degree-64 field floor is intrinsic

Run `tqft-mult-105-20261001-123252`, launched in parallel with session 104's
owner verification, 12:32 to 13:08. Twelve executions, eight methods, two
conclusions (one method withdrawn, one unresolved), no candidate and no
validate call; four proposer-side request-format errors (a feedback call
without an explicit selected partition and three read-method calls on
unavailable inputs), no checkpoint-guard timeout; longest execution 60 s,
peak sampled RSS 368 MB. All three frozen predictions were refuted or left
unreached.

- **P1 refuted: the Klein-four route to Z5 + 10 is closed on this parent.**
  The twisted group algebra of K = {(0,0), (0,5), (1,0), (1,5)} in Z2 x Z10
  with cocycle mu((a,5b),(c,5e)) = (-1)^(bc) (a nonzero class in H^2(K,U(1)))
  exists on the chart-4 F: 64 cocycle checks and 816 algebra, unit and
  separability identities pass with section m^dagger/4, and it is connected.
  Its mixed half-braiding does not: the 96 scalar unknowns (80 group scalars
  and the 16 entries of the rho-crossing matrix) reduce by character
  separation and an exhaustive screen of the 24 permutations to one admissible
  permutation (0, 15, 10, 5) and four unknowns, whose 120 equations have
  coefficient rank 4 and augmented rank 5. An independent entrywise replay
  (640 mixed group-rho equations, 2,400 inverse-block entries) isolates the
  incompatible pair q_5 q_15 = 1 and 0 = -i q_5 q_15. The support lemma
  behind it is the campaign's new gate: commutativity of the algebra forces
  chi(k,k) = 1 for every k in K, and the self-pairings of 5 and 15 fail on
  this chart irrespective of any group cocycle, so the restricted bicharacter
  must be alternating (hyperbolic) for a central Klein-four algebra to exist.
  Six ordinary right modules do exist (the five K-cosets and the Pauli module
  on 2 rho with R_(a,5b) = Z^b X^a, cross-Homs zero), but without centrality
  they form no fusion child: the 12,897-coordinate Z5 + 10 presentation was
  not constructed and no validate call was made. The result is an exact
  obstruction to the specified condensation route, not nonexistence of
  Z5 + 10 and not an owner verdict on the parent.
- **P2 unreached.** With no PROVED child there is no register-10 audit,
  centre, exceptional rank, twists or conjugate; the guessed exceptional rank
  13 remains untested. The Pauli action on 2 rho is not a register audit.
- **P3 refuted, with the optimal gauge retained.** The gauge-invariant
  contraction tau = Tr((P_0 x P_9) F^{rho rho rho}_rho[rho,rho]) has an
  irreducible minimal polynomial of degree 64 (Krylov rank 64, exact Horner
  zero), so no common split coefficient field of degree at most 32 exists;
  the checked indicators are nu_2 = 1 and nu_3 = 1 - zeta_60^10. Rescaling
  every rho rho -> g vertex by w = sqrt(10 + 2 sqrt 30), with w^2 in Q(tau)
  and sigma(w) = -w the unique nontrivial automorphism over Q(tau), descends
  the common coefficient field from degree 128 to the optimal degree 64 =
  Q(tau): 216,282 descent equations and 461 closing-cocycle checks pass.
  The degree histogram (degree: coordinates) becomes 1: 190,386; 2: 472;
  4: 5,904; 8: 9,120; 16: 4,256; 32: 1,600; 64: 4,544 (from 1: 190,386;
  2: 432; 4: 3,064; 8: 6,720; 16: 4,416; 32: 6,720; 64: 4,544), with 431
  distinct values and 53 minimal polynomials (from 440 and 56). The gauge is
  nonunitary, so matrix unitarity is not inferred; no re-emission or
  validate call followed, because the degree-64 floor is intrinsic and the
  degree-64 owner verification of the original literal was already running.
- **The rank-three charge atlas.** For the group (C2)^3 x C3 = (C2)^2 x C6
  the proposer enumerated 64 binary symmetric forms (28 nondegenerate), 56
  nondegenerate bicharacters, 336 automorphisms, 1,344 labelled Gauss charts
  and 24 chart orbits; each nondegenerate binary form has exactly one
  alternating nondegenerate K-plane (the kernel of x -> x^T S x on the binary
  3-space), so the Klein-four gate can be satisfied only once the binary
  2-rank is at least 3. The conditional child is Z6 + 12 (rank 7, N_max 12,
  d = 6 + sqrt 42, 25,814 F coordinates); its parent (Z2)^2 x Z6 + 24 would
  have rank 25, N_max 24, 428,978 F coordinates and 232,920,576 four-rho
  pentagon entries. No source was solved; the atlas is eligibility, not a
  positive source and not a half-braiding.
- **Doubling law, restated.** Two Klein-four parents at |G| = 12 gave the two
  PROVED Z3 + 6 presentations; the chart-4 parent at |G| = 20 has six modules
  and no compatible central algebra; the dimension identity d_child =
  d_parent/2 is arithmetic, not a tensor product. The mechanism is
  conditional on the alternating gate, not a universal existence law.
- **Session 104 at this record.** The parent's owner verification is still
  inside the degree-64 home-field factorization at merge 66 of 466 after
  2 h 10 min; session 104's record remains interim.
- **What is new, as belief.** The exact Klein-four gate (chi(k,k) = 1 on K
  as a necessary condition for a central twisted K4 algebra, checked on an F
  rather than on fusion data), the degree-64 invariant that makes the
  verifier's home field intrinsic to the chart-4 category, and the
  order-24 charge atlas are campaign evidence; none is established
  literature novelty, and no new category is proved.

Line 1 is paused after this session at the user's instruction (2026-10-01),
with session 104's verifier left running; its verdict is to be recorded when
it returns. The sharpest recorded next test is the order-24 source screen for
(Z2)^2 x Z6 + 24 with the Klein-four gate checked on the source before any
428,978-coordinate assembly.

## Session 106 (2026-10-01): the n = 8 row of the construction ledger filled, six labels and one qubit with an essential doublet

Run `tqft-mult-106-20261001-162931`, 16:29 to 17:12, the first line-2 unit
after the user's 2026-10-01 decision that "simple" means an exactly solvable
commuting-projector model with the fewest local degrees of freedom, filled one
ledger row at a time. Twelve executions over 12 slots, six methods, exit 0;
three proposer-side defects repaired (an unavailable receipt import replaced
by exact source reconstruction, a missing import, a centre-coordinate
checkpoint expanded through its proper basis), four request-format errors,
longest execution 285 s, peak sampled RSS 1.46 GB; exact arithmetic only.
Frozen predictions P1-P4 are in the brief; all four held, with one correction
to the brief (a Drinfeld centre has central charge 0 mod 8, not 1) and one
transcription error in the brief corrected below. n = 12 had already been
filled by sessions 86 and 88, so n = 8 was the open row.

- **P1 confirmed: grading and core.** The universal grading of the PROVED
  rank-12 partner P12 is Z2 with g(P_abc) = b + c and g(X_lr) = l + r + 1;
  the neutral core is {1, u, v, uv, x, y} with u = P_011, v = P_100,
  x = X_01, y = X_10: u^2 = v^2 = 1, u exchanges x and y, v fixes them,
  x^2 = y^2 = u + uv + 2(x + y), xy = 1 + v + 2(x + y), dim x = dim y =
  2 + sqrt 6, and exactly the eight X X X channels carry the doublet. Its
  1,881 F coordinates equal session 87's PROVED core coordinate for
  coordinate (76,185 core pentagon and 2,080 unitarity entries replayed), so
  no second validation was needed.
- **P2 confirmed: the coupling.** With the odd section s = P_001 (fixing the
  four core invertibles, swapping x and y) the coupling data J (96 blocks,
  J_XXX = -I_2 on all eight doublet channels), gamma and omega (trivial) and
  lambda (192 scalar-sign blocks, 288 entries, 138 positive and 54 negative)
  reproduce all 15,811 F coordinates of P12 from the core F with zero
  discrepancies. The coupling is a sign pattern, not a matrix action; a
  two-block invariant certifies that no phase redefinition of sections or
  junction bases removes it: J(a, a; 1) = -1 at a = P_011 while
  gamma(s, s; a) = 1 would need eta(a)^2 = -1 and +1 at once. The Deligne
  product with Vec_Z2 is excluded separately by the noncommutative parent
  ring against the commutative core ring.
- **P3 confirmed: the model.** H = sum_v (1 - Q_v) + sum_p [(1 - A_p) +
  (1 - M_p)] on six matter labels with the register-2 junction space plus
  one Z2 qubit per edge, A = (L_(1,0) + L_(1,1))/2, M = sum_a d_a L_(a,0) /
  (24 + 8 sqrt 6), B = AM. PASSED: A^2 = A, M^2 = M, B^2 = B, B = AM,
  Hermiticity, [A, M] = 0; adjacent-face commutation and Gauss compatibility
  by symbolic arbitrary-boundary reductions with every register index
  retained (2,985,984 boundary words); the one-face patch (dimension 12,
  ranks 6, 2, 1, one-violation rank 6) and the two-face register patch
  (dimension 288, ranks 12, 12, 1, one-violation rank 22), both with local
  gap 1; and a depth-3 circuit of edge bijections and scalar-sign vertex
  gates identifying the Gauss sector with session 66's register-2 string-net
  (theta 240, tube 704) plaquette by plaquette. The gauge dressing acts on
  the doublet by the scalar -I_2, so the two-dimensional junction space is
  retained, not removed: the register is essential (floor 2, session 67) and
  the model attains it. A unitary onto the unrestricted string-net space
  fails by dimension (6 against 12 on one face), as at n = 12 and 16.
- **P4 confirmed: 20 / 8 / 48 / 40.** The Z2 action on the 36 anyons of the
  core centre Sem(-i) x D_18 fixes 20 and pairs 8 orbits (measured from the
  primitive images, not assumed); the rank-88 bulk splits into 48 neutral
  lifts and 40 flux anyons (graded tube commutants). Neutral inventory by
  dimension (1, 1 + d, 2 + d, d): 8, 8, 12, 20; flux against session 69's
  types: 0, 0, 16, 24; flux twists zeta_48^k with k = 0, 24 eight times
  each, 7, 13, 31, 37 four times each, 15, 21, 39, 45 twice each; bulk Gauss
  sum 48 + 16 sqrt 6, flux contribution zero, central charge 0 mod 8 (the
  brief's "1" corrected: D_18 has c = 1 and Sem(-i) has c = -1). The neutral
  quotient S passes 2,304 entries and 1,296 branching identities; the
  individual match against session 69's complete S was NOT REACHED.
- **The ledger row and table.** n = 8: 6 matter labels, Z2, register 2,
  coupling J_XXX = -I_2 with a negative fixed-invertible invariant, full
  coupling and model certificates. Minimal-model table (labels x gauge /
  register): n = 4: 4 x Z2 / 1; n = 8: 6 x Z2 / 2; n = 9: 6 x Z3 / 1;
  n = 12 (both twins): 8 x Z2 / 3; n = 16: 8 x (Z2 x Z2) / 1; register-
  essential: Z2 + 2: 3 / 2, Z3 + 3: 4 / 3, Z5 + 5: 6 / 5, Z7 + 7: 8 / 7,
  SU(3)_6/Z3 double: 6 / 2. The gauged register-essential rows (n = 8, 12)
  are the campaign's own kind of entry: the register survives inside the
  matter layer and the gauge symmetry couples to it only by signs.
- **Correction to the brief.** The brief stated Z3 + 6 with 25,814 F
  coordinates; the PROVED Z3 + 6 presentations have 1,883 (sessions 100 and
  101); 25,814 is session 105's count for the unconstructed Z6 + 12. The
  proposer's ledger transcribed the wrong figure and it carries no weight.
- **The proposer's screen for the next row.** For Z3 + 6 the proposer
  separated the operator's two guesses: a Morita register floor of 2 (to be
  tested by Lagrangian enumeration) and a Z3 gauge qutrit (a stronger
  conjecture that first needs a bosonic Rep(Z3) in the rank-27 centre; a
  nondegenerate C(Z3, q) factor supplies no bosonic gauge charges).
- **What is new, as belief.** The complete n = 8 coupling and its
  15,811-coordinate replay, the two-block phase obstruction, the explicit
  essential-register Hamiltonian with its patch ranks and matching-sector
  circuit, and the F-derived 20/8 action with the 48/40 split and flux twist
  packets. The partner and the rank-18 factor are named by Izumi (Theorem
  12.5, Remark 12.6(2)) and Meng-Yu (arXiv:2608.06064); SET gauging and
  string-net mechanisms are prior art; no literature novelty is certified.

Next in line 2 (session 107): the Z3 + 6 row. First the screen the proposer
named (the invertible anyons of the F-derived rank-27 centre and their
twists: no bosonic Rep(Z3) means no Z3 gauge layer in either direction), then
the exact register floor by twist-one Lagrangian enumeration of
C(Z3, q) x SU(3)_9/Z3, the Fun(Z3) module category and its dual if the
pointed associator allows the algebra, one validate call for a lower-
multiplicity partner if one exists, and the certificates of the best model;
predictions frozen before launch.

## Session 107 (2026-10-01): the Z3 + 6 row; the composite register is essential, floor 6, and there is no gauge layer

Run `tqft-mult-107-20261001-171719`, 17:17 to 18:19. Ten executions over 12
slots, nine methods, one candidate, one validate call (PROVED), exit 0; two
proposer-side defects repaired (the subgroup module actions needed exact
one-cochains (0, 2, 10) mod 12 rather than literal identity cocycles; the
all-pairs primitive replay hit the 300 s checkpoint guard at 270 s and was
resumed from its retained splits by base-field traces and CRT induction),
seven request-format errors, longest execution 285 s, peak sampled RSS
2.05 GB; exact arithmetic only. Frozen predictions P1-P4 are in the brief:
P1 held, P2 half held, P3 and P4 were refuted, and the operator's picture of
a Z3 gauge qutrit with a register-2 matter layer is false.

- **P1 confirmed: no gauge layer.** The F-derived rank-27 centre (Mueger
  factors of ranks 3 and 9, Verlinde maximum 5 over 19,683 entries) has three
  invertible anyons with twists 1, eta, eta (eta = e^(2 pi i/3)); the vacuum
  is the only invertible boson, so there is no Tannakian Rep(Z3), no
  Lagrangian algebra containing its regular algebra (by twist-one support,
  not by a guessed classification), no faithfully Z3-graded Morita partner,
  and no anomaly-free Z3 gauging into this bulk; integrality of dimensions
  forces any Tannakian sector into the pointed Z3, so no finite group gauges
  it at all. Z3 + 6 is neither an ordinary Z3-equivariantization nor
  de-equivariantizable through a central Rep(Z3) (it can trivially be the
  de-equivariantization of C x Rep(Z3), which says nothing). The pointed
  associator of Vec_Z3 inside Z3 + 6 is trivial (27 entries equal to 1), so
  A = 1 + g + g^2 is a connected separable algebra; it is not etale because
  the category is unbraided: any braiding would embed it fully faithfully in
  its centre preserving N_(rho rho)^rho = 6, while every centre multiplicity
  is at most 5.
- **P3 refuted: the floor is 6.** The twist-one support of the centre is
  {0, 1, 9, 18}; the affine system of 42 rows has rank 4 and free dimension
  0, with exactly one bounded assignment: the single necessary Lagrangian
  vector e_0 + e_1 + e_9 + e_18 of rank sum 4, whose three central
  invertibles stay distinct in every dual, so the remaining simple is forced
  to satisfy X^2 = 1 + g + g^2 + 6X. Hence m_ess(Z(Z3 + 6)) = 6, attained by
  the native category: every Morita fusion-category string-net of this bulk
  has exactly four labels and multiplicity 6. One necessary vector (five at
  n = 8) is a statement about underlying objects, not about algebra
  structures; Grossman-Jordan-Snyder's singleton theorem for Z3 + 3 is not
  transplanted. The conjugate presentation's centre has pointed twists 1,
  eta^2, eta^2 and is a different bulk, not another representative.
- **P2 half right, the register-2 dual refuted.** The right A-modules are A,
  M_0, M_1, M_2 with underlying objects A, rho, rho, rho, g cycling the M_i
  and rho . M_i = A + 2(M_0 + M_1 + M_2), as predicted. But the bimodule
  left and right actions obey R L = eta L R, so the rho-sector bimodule
  algebra is the twisted C[Z3 x Z3] = M_3(C) and the simple bimodule has
  underlying object 3 rho: the dual D has rank 4, the Z3 + 6 ring and
  N_max 6. The module coefficient 2 is a nimrep coefficient, not a dual
  fusion multiplicity. D's F was not constructed (the floor-6 branch).
- **P4 replaced by the native model, PROVED and certified.** The native
  four-label presentation re-emitted in this run (1,883 F coordinates, 69
  coefficients generating Q(i, 12^(1/4)) of degree 8, root order fixed by
  exact rational bisection) validated PROVED in one call (verification/0001,
  receipt 0308244f...). The model H = sum_v (1 - Q_v) + sum_p (1 - B_p) with
  B = (L_1 + L_g + L_g^2 + (3 + 2 sqrt 3) L_rho)/(24 + 12 sqrt 3) on four edge
  labels with the six-dimensional rho rho -> rho junction: sizes (theta,
  tube, centre) = (54, 96, 27); PASSED: B^2 = B, Hermiticity, the loop
  algebra L_x L_y = sum N L_z; PASSED symbolically with every register index
  retained: vertex compatibility, adjacent-face commutation and all 4,096
  hexagon boundary words; one-face patch of dimension 4 (B rank 1,
  one-violation rank 3), two-face patch of dimension 54 (ranks 4, 4, 1;
  one- and two-violation ranks 6 and 47; the 30 off-diagonal register states
  retained and annihilated), face gap 1 by H^2 - H = 2 sum P_i P_j. The
  register: the clock Weyl pair U D = omega^2 D U generates M_3 x I_2 on the
  junction, the commutant I_3 x M_2 is the Pauli doublet, and no vertex gauge
  preserves either tensor leg (36 unknowns, rank 35, scalar kernel), while
  the 39-dimensional F block mixes the pointed intermediate channels with the
  36 paired-register states: C^3 x C^2 is a single strongly coupled junction,
  not a Z3 Gauss-law register with a spectator doublet. Optional T4: all 27
  primitive central idempotents (729 orthogonality products by CRT
  induction, 729 S entries and 27 twists matching the retained modular data
  under an explicit relabelling) and all 27 ribbon operators at local level
  (108 crossing blocks, 432 pull-through blocks over 179,712 positions, 27
  self-twist traces, every crossing keeping all six register coordinates);
  the spatial two-endpoint certificate remains the session 96 loose end.
- **The ledger row.** Z3 + 6: 4 labels x no gauge / register 6, essential
  and flavour-coupled, bulk C(Z3, q) x SU(3)_9/Z3. The gauged rows stay
  n = 8: 6 x Z2 / 2, n = 12: 8 x Z2 / 3, n = 16: 8 x (Z2 x Z2) / 1; the
  register-free rows n = 4 and n = 9; the essential rows Z2 + 2, Z3 + 3,
  Z5 + 5, Z7 + 7, SU(3)_6/Z3 double. Z3 + 6 is the first essential register
  of composite size in the ledger and the first with two coupled factors.
- **What is new, as belief.** The exact floor 6 with its one-vector
  certificate, the nimrep-versus-dual obstruction (why a module coefficient
  2 lowers nothing), the no-gauge-layer screen, and the assembled
  minimum-register model with its ribbons. Izumi's Klein-four construction
  (Theorem 12.17, Example 12.18) and Yu's centre description are known;
  whether these exact statements are absent from the literature, including
  Gannon-Schopieray-Yadav arXiv:2609.25185, is not established.

Line 2 continues with the two recorded loose ends in the proposer's order:
session 108 the n = 9 Morita wall (the 99 remaining characters, the wall
tube algebra, the folded twin's F-level factorization; estimated 3-5
executions), then the spatial two-endpoint ribbon certificate (session 96's
open item; estimated 4-8 executions); predictions frozen before launch.

## Session 108 (2026-10-01): the n = 9 wall stays at 9 of 108; the folded twin factorizes with trivial cocycle

Run `tqft-mult-108-20261001-182156`, 18:22 to 19:07, the third bounded
attempt at the Morita wall between the register-9 near-group model of
Z9 + 9 and the six-label-plus-qutrit stack (sessions 76 and 78 before it).
Twelve executions over 12 slots, six methods and three reused, three
conclusions (all unresolved), no errors; two reports lost to oversized
pre-repair outputs and rerun compactly; longest execution 295 s, peak
sampled RSS 3.84 GB (one earlier sample 4.13 GB; the final doublet
calculation checkpointed at its memory guard); exact arithmetic only.
Frozen predictions P1-P4 are in the brief: P1 and P2 unresolved, P3 half
confirmed, P4 only at the level of local dimensions.

- **P1 unresolved: no new wall match.** The retained dictionary is still the
  pointed one, (core vacuum, h) -> P_(4h mod 9) with both twists
  zeta_9^(7h^2) (exponents 0, 7, 1, 0, 4, 4, 0, 1, 7 for h = 0..8). The
  session repaired session 78's inherited defect (winding-fusion
  multiplicity contributions were overwritten rather than summed; the former
  closure residual -(zeta_9 + zeta_9^3 + zeta_9^4)/3 is now zero), after
  which all nine charge blocks of the 99-dimensional endpoint space close
  (dimension 11 each, degree-10 rotation identities), the rotation shift is
  26 h^2 mod 117, and 83 of the 99 endpoint images are rank one (eight
  doublets remain). None of the 99 cross-corner intertwiners was evaluated:
  the transport step never started before the slots ran out. No algebraic
  obstruction was found; the cost of the transport is unbenchmarked (the
  proposer withdraws its earlier 600-850 s estimate).
- **P2 not reached.** The normalized wall-patch multiplication, its
  dimension, centre and identity-channel certificate remain unknown; the
  local cells (37,017 wall coordinates, the 38,637-entry dual gauge binding,
  the nine orthogonal rank-one register packets P_uv = (1/9) sum zeta_3^(-ua
  - vb) L_(3a) R_(3b) <-> x_(3u+v)) replay exactly but are not the anyon
  dictionary.
- **P3 half confirmed: the folded partner factorizes with trivial cocycle.**
  From session 49's PROVED folded near-group (Z3 x Z3) + 9 the raw rank-18
  dual through H_1 = {(0,0), (1,1), (2,2)} (in (u, v) coordinates; raw labels
  g00, g20, g10) was derived (21,141 tree equalities, 36,989 nonunit F
  coordinates, 24 distinct values) and factorizes exactly as a six-label
  core K = {p0, p5, p7, x0, x4, x8} times Vec(Z3): 532 binary gauge entries
  (258 nontrivial), all 36,989 nonunit F equations and 27 pointed
  associators replayed with zero residual, cocycle class p = 0, omega = 1,
  the mirror of session 74's twisted factorization. Binding K to session
  49's Haagerup control and the folded register-9 model's 108 primitives
  (0 of 108) were not reached, and no candidate was emitted, so the twin
  identification is lattice-certified at the F level but not bound to a
  named category.
- **P4 at dimension level only.** Both walls have six modules of normalized
  dimensions sqrt 3 (three) and sqrt 3 d (three) and 99/189 channels; that
  they differ only by cocycle phases is not established.
- **Status of the item.** After sessions 76, 78 and 108 the wall has nine of
  108 characters matched; every local ingredient is in place and the
  remaining step is an unbenchmarked transport. The item is left OPEN and is
  not re-queued without the user's decision. The twin table now reads:
  cyclic Z9 + 9 = twisted-Haagerup layer x twisted Z3 layer (F-level
  factorization, session 74; wall 9/108); folded (Z3 x Z3) + 9 = Haagerup-
  rules core x untwisted Z3 layer (F-level factorization, this session;
  core binding and primitive binding open).
- **What is new, as belief.** The exact folded cochain with trivial cocycle
  and the repaired endpoint data are implementation evidence inside the
  Morita/string-net framework (Izumi Remark 12.10, Examples 12.13/12.14;
  Kitaev-Kong; Barter-Bridgeman-Wolf); no novelty is certified.

Next in line 2 (session 109, the last ordered item): the spatial two-endpoint
string operator, tested first on the ten-anyon Z2 + 2 host with the
dual-sector target-endpoint rule of the matrix-product-operator construction
and the cap-only exchange as the control, then transferred to the register-5
host of sessions 94 and 96; predictions frozen before launch. After it line 2
stops and reports.

## Session 109 (2026-10-01): the spatial string operator on the smallest host; both endpoints bind separately, the dictionary joining them does not, and line 2 stops

Run `tqft-mult-109-20261001-190921`, 19:09 to 19:48, the fifth and last
ordered attempt at the spatial two-endpoint certificate (sessions 88, 90, 94
and 96 before it), this time on the ten-anyon Z2 + 2 host with the dual-sector
target-endpoint rule and the cap-only exchange as the control. Twelve
executions over 12 slots, five methods and five reused, five conclusions (all
unresolved), no errors; two defects repaired (an oversized small-host report,
an n = 5 class-name adapter), two checkpoint-guard stops in the register-5
transfer; longest execution 250 s, peak sampled RSS 0.84 GB; exact arithmetic
only. Frozen predictions P1-P4 are in the brief: P1 and P3 unresolved, P2
supported with a correction, P4 not executed. Correction to the brief: it
stated that session 108 had closed the n = 9 wall item; session 108's own
ledger says the wall stayed at 9 of 108, and the proposer flagged the error.

- **P1 unresolved: the two endpoints bind, their join does not.** On a
  216-state inward-tail two-face patch (tube 24; J^dagger J = (6 + 2 sqrt 3)
  I_24; the source cup carries the weight sqrt(d_h/(d_i d_y)) and has a
  weighted Gram) the source endpoint characters pass 10 of 10 (14
  intertwiner equations, 4,860 entries) and the target endpoint in the
  opposite-algebra convention R_t = P_F^dagger A_t^T P_F with F-bends (1, 0)
  passes 10 of 10; inverse crossings with evaluation and coevaluation
  identify all ten rigid duals (sectors 1 and 2 are each other's duals, the
  rest self-dual); 82 of 82 source/opposite endpoint pairs commute (335,304
  entries); vertex compatibility passes by support. But the raw opposite
  action and the rigid-dual half-braiding were not joined into one physical
  orientation-reversing tube anti-isomorphism on the patch, so complete
  two-endpoint strings stand at 0 of 10, framed hexagon twists 0 of 10,
  spatial Hopf closures 0 of 100, and the nonvacuous spectator-plaquette
  commutation was not reached.
- **P2 supported, with a correction.** The cap-only exchange fails on this
  host too, with exact witnesses: in the non-self-dual sectors 1 and 2, in
  all six non-pointed self-dual sectors (3, 4, 5, 7, 8, 9), and also in the
  pointed self-dual sector 6 (the brief predicted pointed sectors would
  pass); residual squared norms (2 - sqrt 3)/6 for sectors 1-5, 1/12 for 7
  and 8, 1 - sqrt 3/2 for 9, 1/3 for 6. Session 96's failures were therefore
  not a host-size effect. The proposer's lesson: P_a^dagger = P_a for central
  projections, so the dagger is not sector duality; the target needs the
  transposed coupon through an orientation-reversing anti-isomorphism.
- **P3 unresolved.** On the register-5 host (4,725 states, tube 135) the
  same opposite-algebra rule binds the target for the five pointed sectors
  (5 of 40; 18 paired tests, 147,600 entries per endpoint); the 35-dimensional
  rho corner has an exact spanning-word certificate but only three of its
  four generator tests completed before the final generator checkpointed
  twice; complete bindings 0 of 40, framed twists 0 of 40, spatial closures 0
  of 64 (E_8 block) and 0 of 1,600. Not an algebraic obstruction.
- **P4 not executed.**
- **Status table (tube anyons / complete spatial strings):** Z2 + 2: 10 / 0;
  Z5 + 5: 40 / 0; K host: 66 / 0; Z7 + 7: 70 / 0; cyclic n = 9 stack: 108 /
  0; Z3 + 6: 27 / 0; gauged models: tube-level only. Every model's anyon
  content is certified at tube level; no model has a two-endpoint spatial
  string operator.
- **What is new, as belief.** The exact opposite-coupon repair, the nine
  cap-control witnesses including a self-dual pointed one, the ten rigid
  duals from inverse crossings and the 82 commuting endpoint pairs are
  campaign diagnostics inside Levin-Wen, tube-algebra and MPO theory
  (Levin-Wen 2005; Bultinck et al. 2017; Williamson-Bultinck-Verstraete;
  Lan-Wen; Kitaev-Kong; Hu-Stirling-Wu); Z2 + 2 is the known 1/2 E6 control.
  Nothing new is established.
- **Remaining costs, unbenchmarked:** joining the two dictionaries on one
  oriented patch (2-4 checkpoints after reconstruction), then the framed
  hexagon and Hopf contractions (4-8 small-host checkpoints, then 4-8 at
  n = 5, possibly a larger patch); the n = 9 wall's 99 bindings and wall
  patch (several checkpoints, no credible total).

Line 2 stops here (2026-10-01). Every row of the construction ledger is
filled with exact commuting-projector certificates: n = 4 (4 x Z2 / 1), n = 8
(6 x Z2 / 2), n = 9 (6 x Z3 / 1, two decoupled models), n = 12 (8 x Z2 / 3,
both twins), n = 16 (8 x Z2 x Z2 / 1), Z3 + 6 (4 / 6, essential), and the
register-essential phases Z2 + 2 (3 / 2), Z3 + 3 (4 / 3), Z5 + 5 (6 / 5),
Z7 + 7 (8 / 7) and the SU(3)_6/Z3 double (6 / 2). Two loose ends stay open
after repeated bounded attempts, the n = 9 wall (9 of 108 after three
sessions) and the spatial two-endpoint string operator (none after five);
both are left for the user's decision with their unbenchmarked costs.

## The multiplicity budget conjecture (2026-09-28)

Sessions 28, 30 and 31 produced two conjectural laws, now written up in
[the multiplicity budget conjecture report](multiplicity-budget-conjecture-2026-09-28.md),
with a Lean 4 + Mathlib formalization in `prototype/lean_budget/`.

- **Multiplicity budget (MB).** Every fusion category has
  M^2 + M <= FPdim - rank + 2. It is proved for weakly integral rings and for
  M <= 2. On near-group rings it is equivalent to m <= 2|G|. Equality holds
  exactly for pointed categories. The possible violators are classified (on
  paper and in Lean) as rank-one extensions of integral rings, so MB is equivalent to
  kappa <= 2 FPdim(D) for near-integral categories, which Z3+6 attains. No known
  category violates it.
- **Braided dimension gap (BG).** In a braided fusion category, a self-dual X
  with N_XX^X = m >= 2 has d_X >= m + 1. It holds for weakly integral and
  equal-dimension braided categories, with equality on every braided
  near-group. No counterexample was found in scans of quantum-group
  categories. BG implies MB for braided categories; the ring-level step is
  Lean-checked without `sorry`.

The report was built by a workflow: proofs with adversarial referees, four
counterexample hunts, literature agents, a Lean agent, and critics. A separate
referee pass covered the BG section. Both statements are open conjectures, and
their novelty rests on searches, not on a specialist review.

The last `sorry` in the Lean file, the violator classification
`violation_structure`, was then proved (two independent provers, two
reviewers). The file has no `sorry`, and `#print axioms` gives only `propext`,
`Classical.choice` and `Quot.sound` for all 54 audited declarations. The
conjectures themselves remain stated over opaque categorification predicates.

Sessions 33 to 35 then attacked both conjectures directly. Session 34 proved,
for pseudo-unitary braided categories, the bound d_X >= m + ||s| - 1|, which
gives BG whenever m is even. Session 33 proposed a pseudo-unitary exclusion
of R(C5, 15). Session 35 audited it: it excludes none of the known
categories, but the premises taken from the literature are still
unverified. The conjecture report carries both results with that status.

Session 36 extended the braid-trace bound to a Galois form: X need only
have some Galois conjugate of its categorical dimension of modulus d_X.
Session 37 proposed a conditional family exclusion of odd k >= 3 for
R(C_p, kp) (odd primes p <= 47) and of R(C4, 12). The main workflow then
checked the four cited theorems (Ostrik, Ng-Schauenburg, Dong-Lin-Ng,
Bruillard-Ng-Rowell-Wang) in primary texts. The derivations built on them
await specialist review.

Session 39 then found a short uniform proof: for a group of odd order n and
odd k >= 3, no pseudo-unitary (indeed spherical) category has the ring
R(G, kn) (report Theorem 4.4). It uses only the indicator formula, the Cauchy
theorem and one Galois automorphism, and its algebraic core is Lean-checked.
Session 38 validated the underlying moment calculations on the real centres
of C3+3, C5+5 and C3+6. For near-groups, only even k and even |G| remain
open.

The main workflow then generalized Theorem 4.4 to every rank-one extension
R(K, kappa) (report Corollary 4.5): if FPdim K and kappa are both odd, then
kappa = FPdim K. By Ng-Schauenburg Cor. 8.2(ii), an odd-dimensional integral
K has no nontrivial self-dual simple, so no extra hypothesis is needed. No
spherical category violates MB with FPdim K and M both odd. The algebraic
core is Lean-checked. Session 40 proposed an inventory-free square-moment
obstruction for the even-parity case, which would exclude R(C4, 12) and
several other open rings. Its dual certificates await an independent check.
