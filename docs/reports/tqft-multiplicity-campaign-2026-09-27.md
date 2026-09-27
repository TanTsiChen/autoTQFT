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
