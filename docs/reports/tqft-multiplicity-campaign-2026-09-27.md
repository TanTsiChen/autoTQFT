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
