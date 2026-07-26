# Theory algorithm audit before C4 recertification and clean-room restart

Date: 2026-07-24; updated 2026-07-25
Status: active replacement-snapshot gate; the running e52 C4 attempt remains no-ingest and became
audit-only after exposing an exact `R6_026` counterexample; no harvest or database ingest occurred

## Decision

Scientific correctness and completeness strictly dominate runtime and memory efficiency; they
are constraints on optimization, not entries in a weighted objective. Runtime and memory
improvements are accepted only when theorem scope, exhaustive coverage, fail-closed verdict
semantics, and independent replay remain unchanged or become stronger. In particular, no engine
status, presolver flag, resource limit, bounded miss, or benchmark result is product evidence.

There is no useful instance-independent claim that one exact-polynomial algorithm is globally
optimal. The operational standard is:

1. preserve the mathematical claim and its independently replayed certificate;
2. remove provable asymptotic waste, repeated representations, and unused engine objects;
3. minimize proof obligations when the minimization is mathematically exact;
4. compare remaining choices on stratified instances using wall time, peak RSS, artifact bytes,
   and interruption loss;
5. prefer Pareto improvements. A small memory saving does not justify a substantial stable
   slowdown; a measured trade-off must be explicit and may become a resource profile rather than
   the global default;
6. freeze the selected policy in a committed manifest before a campaign starts.

This audit distinguishes three gates:

- the **C4 gate** audits the 24 historical NOCAT assertions: 21 remain active proof targets and
  three are now exact-positive-evidence-bound invalidations;
- the **positive-F gate** covers enumeration of every gauge-equivalence class of categorification,
  including lower gauge strata;
- the **restart gate** covers enumeration and end-to-end verification of the governed database.

Passing C4 does not pass the positive-F or restart gates.

## Scientific scope correction: EMPTY is not full F-symbol enumeration

C4 uses a monotone emptiness argument. If a generator subset defines an ideal
`J subset I` and a replayed identity proves `b^s in J`, then `b^s in I`; omitted equations can
only shrink the variety. A bounded generator core may therefore propose an emptiness witness,
provided that the witness retains full-generator indices, hashes the complete generator list, and
the independent replayer verifies the identity against generators rebuilt from `N`.

This reasoning cannot enumerate nonempty solutions. The final theory deliverable requires every
gauge-equivalence class of F-symbol solutions, not every raw point on continuous gauge orbits.
For that claim:

- every nonempty chart must use the full ideal for solution extraction;
- every extracted F-table must pass the exact pentagon checker;
- the main transverse gauge slice is insufficient when a non-M1 pivot can vanish;
- lower strata must either be proved empty or enumerated in a disjoint, exhaustive chart cover;
- presolve-localized positive completeness needs a trace-bound certificate for the saturated
  reduced ideal, not merely an engine count.

The presolve-aware main-slice count is now replayable, but the general lower-stratum child-chart
enumerator remains pending. Consequently, a whole-database restart is not scientifically ready
even after C4 closes.

## Sparse representation is not a Gröbner basis

These terms describe different layers of the computation:

- A sparse multivariate polynomial stores only its nonzero monomials, and each monomial stores
  only variables with nonzero exponents. A dense representation stores a coefficient slot for a
  prescribed monomial region, or at least a full original-variable-length exponent vector per
  term. Over the same exact coefficient field they denote exactly the same polynomial.
- A Gröbner-basis computation is a proof-search and elimination algorithm for an ideal. It may use
  sparse polynomial storage internally, but new leading terms and S-polynomials can cause
  intrinsic degree growth and fill-in. Sparse storage does not remove that algebraic complexity.
- Exact presolve, unit localization, integer Smith normal form, and an exhaustive zero/nonzero
  branch cover are mathematical transformations or proof steps. They are not consequences of
  choosing a sparse container.

The practical rule is therefore to keep exact systems sparse by default, while choosing the proof
algorithm from the structure of the claim. For C4, a contradiction in a generator subideal is
enough and a Gröbner basis is only one way to discover it. For positive enumeration, the full
chart ideal and its complete solution set remain mandatory even if every polynomial is stored
sparsely.

## Theory reference-machine pressure profile

Future exact-symbolic theory design uses a physical 8 GiB RAM machine as a soft reference profile.
This applies to ring enumeration, pentagon/hexagon algebra, gauge/stratum work, witness emission,
and independent replay.

- It is a design-pressure tool, not a theorem-admission rule or an absolute hard constraint.
- A single exact worker is the baseline. C4 pins one Julia thread and one BLAS/OpenMP thread;
  ring-level parallelism is process-level and admitted from measured memory.
- The practical target for a large worker is roughly 5.5--6 GiB peak RSS, leaving operating-system
  and runtime margin. A justified exception may exceed this; it must report both time and memory.
- Optimization should remove duplicate live representations and superlinear data structures before
  considering a time-for-space exchange.
- Campaign watchdog envelopes remain host-specific operational limits. They are not scientific
  thresholds and need not equal the 8 GiB design reference.

The 8 GiB figure does **not** apply to the numerical/realization side. Exact diagonalization and
tensor-network tasks have resource models set by Hilbert-space dimension, sparsity, target
eigenpairs, bond dimension, precision, and accelerator backend. They require their own declared
profiles and admission control. The shared rules are correctness, reproducibility, telemetry, and
avoidance of needless copies, not a shared RAM number.

## Measured C4 profile

All measurements below are no-ingest scratch runs. They are engineering evidence, never part of
the trust chain.

- All 24 manifest pentagon systems build in under four seconds. The largest measured system,
  R7_007, has 1,886 variables and 55,703 generators.
- An arbitrary gauge-row basis produced 248 explicit pivot-zero obligations. The exact
  M1-prioritized matroid basis reduces this to the theoretical minimum of 47; with 24 slice
  witnesses, the campaign has 71 proof obligations rather than 272.
- Exact presolve eliminated roughly 80--92 percent of variables across the manifest. R7_007
  reduces from 1,886 to 148 variables and from 55,703 to 50,535 generators.
- Direct sparse presolve input reduced the R7_007 stats-only peak from 7.267 GiB to 4.363 GiB
  without changing the reduced system.
- The same reduced R7_007 system sent to msolve exceeded 10 GiB and was killed. `std` is retained
  for this lane; `slimgb` was slower on the bounded prefix probes.
- R5_002 now completes the full solve and global C4 proof in about 13 seconds with a peak near
  1.6 GiB; the earlier default route did not finish the C4 proof inside 300 seconds.
- R5_010 improved from 37.36 seconds / 3.898 GiB to 36.45 seconds / 3.240 GiB. It proves one
  localized slice plus one product certificate covering seven residual pivots; all replays pass.
- The historical R7_007 candidate-only solve took about 630 seconds. The current full global C4
  run takes 222--227 seconds in recent single-thread trials. The final precise-release trial
  peaked at 5.674 GiB, down from 7.671 GiB. Its 4,608-generator product core gives `s=0`; the
  witness has only 12 nonzero cofactor supports and covers four residual pivots.
- Single-run R7 wall times vary by several seconds inside the same Singular probes. The current
  data establish the memory improvement and unchanged proof result, but not a stable percentage
  speedup or slowdown. Campaign telemetry must compare phase distributions, not one headline run.

### Replacement-snapshot C4 follow-up

The first frozen wave exposed two distinct costs: tracked extraction from a large proving core,
and repeated bounded misses while selecting a gauge chart. The replacement candidate addresses
both without changing the theorem:

- A direct exact identity finder recognizes `Lambda^s = q g` and the localized two-generator
  pattern `g = u x`, `f = t + x h`, where `u` and `t` are supported on inverted M1 variables.
  Every proposed cofactor row is checked as a polynomial identity before emission and again by the
  independent sparse replayer.
- The cost-aware gauge selector first scans only these structural identities. It invokes bounded
  Gröbner fallback only if the direct-hit rows do not span the missing exact gauge-character rank,
  and then only on directions that can still raise that rank. Candidate discovery uses the local
  pivot-incidence neighborhood; emitted indices are mapped back to the complete generator order.
- The selected complement is exact-rank validated from `N` and is carried through the main slice,
  positive-vdim path, and all strata. Resume rejects a valid witness from a different complement
  or pivot scope. If bounded proof-friendly hints do not span the gauge rank, the selector now
  falls back to the deterministic exact full-rank chart; a heuristic miss may not delete a valid
  chart from the complete route.
- Full Singular ideals are still constructed whenever solution extraction, dimension, vdim, or an
  unbounded fallback requires them. Direct stratum witnesses no longer construct an unused full
  ideal first. This is a lifetime optimization, not a claim that full ideals are unnecessary.

Final one-thread, no-ingest replacement-candidate pilots:

- `R5_004`: 116 exact rank-extending rows, 34 direct hits, complement
  `[58,185,324]`, and zero bounded selector probes. The main localized slice has a one-generator
  identity with `s=1`; all three pivot strata use exact two-generator identities. The global
  result and all four witnesses replay. Wall time was 14.30 seconds and peak RSS was 2.07 GB
  (1.93 GiB). The superseded selector was stopped after 321.82 seconds without completing.
- `R6_010`: 396 exact candidate rows, 68 direct hits, complement
  `[95,111,374,404,853]`, and zero bounded selector probes. Presolve reduces 865 variables to 98;
  the main two-generator identity has `s=9`, and all five strata use two-generator identities.
  The global result and all six witnesses replay. Wall time was 27.33 seconds and peak RSS was
  3.73 GB (3.48 GiB).

The initial replacement audit isolated two main-slice blockers rather than hiding them behind
the successful chart cover:

- `R6_003`: the selector closes from 16 direct hits among 80 rows with complement `[109,351]`
  and no bounded fallback, but the reduced main slice has 47 variables and 5,171 generators.
  Degree 2/3/4 probes miss; a degree-6 4,096-generator probe was stopped with the whole trial at
  313.72 seconds and 2.10 GB peak RSS. Independent 512-generator windows through degree 6 finish
  quickly but also miss. Alternative exact complements reduce the slice only to 46 variables and
  do not produce an identity. Historical untracked full-GB evidence reported an empty ideal, but
  it is not an admissible theorem without a replayable cofactor identity.
- `R6_013`: the selector closes from 56 direct hits among 112 rows with complement `[207]` and
  no bounded fallback. The 88-variable, 5,527-generator main slice misses the complete bounded
  degree 2/3/4/6/8 ladder. A short full-GB observation window was stopped after a total of
  169.31 seconds at 2.65 GB peak RSS; no verdict was issued.

That diagnosis motivated a separate exact route rather than a larger untracked Gröbner run.
Production now reconstructs every nontrivial associator-block determinant and localizes the full
presolved pentagon system on the actual fusion-category locus. Unit-supported binomials are
reduced in exact Smith coordinates, finite torsion equations are retained, and every remaining
nonunit coordinate is exhaustively split into zero/nonzero branches up to the committed limit.
Only exact unit-monomial or character-relation contradictions close a branch. Any survivor or
limit excess remains `UNRESOLVED`.

The result separates the two historical blockers scientifically:

- `R6_003`: the cost-aware complement `[109,351]` reduces 417 variables to 47 and 6,183
  generators to 5,171. The full-determinant toric analysis closes its one residual exact branch
  in about 70.5 seconds; global slice-plus-two-strata certification, including independent
  reconstruction and replay, takes about 28.8 additional seconds. The admitted route is
  `gauge_slice_plus_strata`, and all proof scopes replay. These are single-thread engineering
  timings, not evidence in the theorem.
- `R6_013`: a complete exact F-symbol table for the same historical fusion tensor passes the
  independent fusion-category checker. Therefore the old NOCAT assertion is false; no amount of
  emptiness optimization may retain it. The historical object remains immutable, while
  `kb/validity_events.jsonl` appends an `INVALIDATED` event bound to the counterexample bytes.
  It is excluded from the replacement compute set by that exact event, not by a hand-edited list.

The third frozen launch completed eight globally replayed `EMPTY` targets and then exposed a
different failure on `R6_015`. Its 4,096-generator near-full prefix remained inside a degree-8
bounded Gröbner probe for more than 31 minutes, despite using only roughly 1.5--3 GiB RSS. In an
isolated no-ingest pilot, the complete 4,298-generator ideal finished the same bounded probes in
about 1.2, 1.2, 1.2, 11.3 and 1.9 seconds at degree bounds 2, 3, 4, 6 and 8. The extra 202
relations simplify the algebra; the smaller ideal was a severe anti-optimization. The campaign
was stopped as a process group and produced no harvest. The subsequent unbounded `stdfglm` pilot
also stopped honestly at 900 seconds without a verdict. The generator-core policy now promotes a
geometric rung containing at least 90 percent of the allowed generators to the full allowed set.

More importantly, a direct scientific review identifies `R6_015` with the tensor-closed simple
set `{A,B,C,F,G,H}` in `Rep(D(S3))`, under `1->A`, `2->B`, `3->C`, `4->F`, `5->G`, `6->H`.
The committed constructive verifier rebuilds all eight irreducible Yetter--Drinfeld modules,
computes their exact Drinfeld-double characters over `Q(omega)`, decomposes all 64 tensor
products by exact Gaussian elimination, matches the published fusion table, and then checks the
six-object closure and all 56 nonzero coefficients against the historical tensor. The published
table appears in Cui, Hong and Wang,
[Universal quantum computation with weakly integral anyons](https://www.math.purdue.edu/~cui177/Papers/1.pdf),
Table 2. This proves existence of a fusion category independently of the old single-slice
pipeline. The append-only validity event therefore invalidates `NOCAT:R6_015`; the original
record remains audit history.

The subsequently launched e52 no-ingest audit produced 24 exact F-symbol candidate tables for
`R6_026` in 65.7 seconds. Its downstream R4-completeness phase then crossed the soft 8 GiB
memory envelope and was recorded as `MEM_BUDGET`. All 24 candidates pass the independent exact
fusion-category verifier. This unfinished enumeration
cannot establish the number of gauge classes, but a single verified table already disproves
`NOCAT:R6_026`. One canonical exact table is retained as a regression fixture and bound to a
third append-only invalidation event. Because the running snapshot still includes `R6_026` among
its active emptiness targets, its whole-set harvest barrier is permanently red. It may continue
only as a no-ingest audit for further counterexamples; the corrected manifest has 21 active
targets plus three invalidations and requires a new frozen run.

Fibonacci is a positive control for the toric route: at least one exact branch survives, so the
proposer cannot promote a known fusion category to `EMPTY`. Smith-torsion and tampered-analysis
negative controls independently exercise the non-vacuous replay boundary.

The first frozen v2 launch then exposed a routing regression: enabling the general toric route
before the already-landed direct identities made `R5_004` take 57.92 seconds instead of the
14.30-second direct pilot, with no stronger admitted claim. Production now scans the same exact
one- and two-generator patterns directly over the sparse reduced polynomials, materializes a
Singular presentation only on a hit, and invokes toric analysis only on a miss. The resulting
`R5_004` pilots took 8.99--11.09 seconds with the same globally replayed one-row slice and three
strata; the measured sparse precheck itself took 0.168 seconds in the later run. The two-generator
`R6_010` route likewise remained ahead of toric, completing globally in 21.73 seconds at
3.652 GiB with a 0.257-second sparse precheck.
`R6_003` correctly misses that scan, still takes the toric route, and completed a later cold
single-worker trial in 129.20 seconds at 2.84 GiB peak RSS. The direct miss scans the sparse
13,340-term input through support indices and allocates no CAS system; phase telemetry is retained
so later campaign rows can separate host/runtime variation from routing cost.

Two tempting extraction changes were rejected. A target-specific direct `lift` produced a zero
remainder but failed the exact reconstructed identity, so it cannot emit a witness. A
quotient-support lift used about 3.14 GB but did not finish in 314.66 seconds, so it is not an
acceptable time-for-space default. On `R6_003`, scalar deduplication reduces 5,169 reduced
generators to 4,489; additionally stripping common M1-unit monomial content gives 1,305
localized generators. The latter is only localization-equivalent, requires explicit replay
semantics, and still creates a full degree-2 time wall. It remains a profiler hypothesis, not a
production transformation. `prototype/jl/c4_candidate_profile.jl` preserves these bounded
experiments as an engineering-only reproduction tool and always emits `NO_VERDICT` (or
`NO_GLOBAL_VERDICT`); its output cannot enter the database.

### Positive-coverage stratum wall follow-up

The four generation-3 positive-strata TIMEOUT rings were re-probed serially with one thread,
bounded degree 2/3/4/6/8, `knife_only=1`, no ingest, and replayed witnesses:

- `FR_4_1_0_5`: product 50.38 s; per-pivot 13.54 s.
- `FR_5_1_0_3`: product 22.83 s; per-pivot 14.87 s.
- `FR_5_1_2_3`: product 76.52 s; per-pivot 95.80 s.
- `FR_4_1_2_4`: product exceeded both 6 GiB and 7.25 GiB envelopes (the latter after about
  270 s); per-pivot completed in 152.39 s under the 6 GiB envelope.

Every ring had exactly two residual non-M1 pivots. The successful proof set emitted eight
emptiness witnesses, all eight independently replayed. Thus all 23 current positive-strata
targets have an empty-strata route in audit evidence; none currently demonstrates a genuinely
surviving child chart. A governed replacement campaign is still required before changing the
released fixture.

The selected deterministic policy is per-pivot for at most two residual pivots and product-first
for three or more. On the three rings where both routes completed, aggregate wall time improved
from 149.73 s to 124.21 s; on the fourth, the policy changes an over-7.25-GiB failure into a
sub-6-GiB completion. This is not a time-for-space trade: it improves aggregate time and removes
the observed memory cliff. Campaign rows now retain failure tails and sampled per-child peak RSS
so future routing changes have both time and memory evidence.

### Presolve-localized positive completeness follow-up

The positive lane now propagates every original M1-backed 1x1 coordinate through the exact
elimination trace and represents their simultaneous nonvanishing by sparse Rabinowitsch inverse
equations. This corrects the earlier incomplete design of multiplying only kept M1 coordinates:
that shortcut is conservative for EMPTY but not exact enough for positive enumeration.

Across the 20 current positive-strata targets with locally available N payloads, final
localization overhead was at most three factors and six factor terms; 16 targets used one
single-term factor. Two no-ingest, one-thread scale cards passed:

- `FR_4_1_0_3`: 99 to 26 reduced variables, one inverse factor, 20 distinct solutions,
  11.72 s solve plus 4.78 s witness/replay, 1.52 GiB peak RSS.
- `FR_5_1_0_1`: 106 to 21 reduced variables, three inverse factors, 64 distinct solutions,
  11.46 s solve plus 5.64 s witness/replay, 1.61 GiB peak RSS. All 64 passed the exact
  fusion-category checker; exact classification gave eight gauge classes and four
  `Aut(N)` orbits with automorphism-group order six, matching the four existing F-spines.

These scratch measurements close the historical triangular-extractor gap on the second ring but
do not replace a governed campaign fixture.

## Semantic audit of every C4 bound and cap

The operative distinction is between a finite proposer and the final mathematical route. An exact
hit may finish a proof early; a miss never narrows the proposition.

| Mechanism | Permitted role | Required complete behavior |
|---|---|---|
| Sparse polynomial and sparse exponent storage | Lossless representation of the same exact polynomials | No semantic fallback is needed; hashes and replay bind the exact system |
| Presolve time budget | Stop an exact, replayable sequence of bijective eliminations early | Hand the exact residual system to the full solver; a partial trace is not a verdict |
| Degree ladder, `smax`, generator prefixes and term-count windows | Propose an exact membership identity in a subideal | A hit is replayed against the full generator list; a miss proceeds to full exact solving or stays unresolved |
| Generator-core threshold | Avoid a large tracked lift after a proving subideal is known | Never used for positive enumeration; near-full rungs are promoted to the full allowed set |
| Cost-aware gauge hints | Choose a chart likely to have cheap lower-stratum certificates | If hints do not span, use the deterministic exact full-rank complement and retain every stratum obligation |
| Toric branch-variable and Smith-transform limits | Bound an optional exact structural proposer | Any survivor or limit excess falls through to the full ideal; it is never `EMPTY` |
| Witness exponent search bound | Bound candidate discovery | Full principal saturation supplies its exact stabilization exponent, even above `smax`, and extraction/replay uses that exponent |
| Per-ring wall time and memory envelope | Protect an execution host and make interruption resumable | Emit `TIMEOUT_BUDGET`/`UNRESOLVED`; rerun the exception under a larger or improved exact route before whole-set completion |
| Worker/thread count | Resource scheduling only | It cannot change the candidate set, proof scope, or admission result |
| Positive-F chart solving | No semantic truncation is permitted | Solve the full ideal on every surviving chart and prove the chart cover and exact quotient exhaustive |

The v2 manifest consequently enables the unbounded exact witness fallback. “Unbounded” here means
that the internal degree/exponent ladder cannot define the scientific result; the outer operational
watchdog may still stop a worker honestly. A whole-set harvest remains forbidden while even one
active target is timed out or unresolved.

## Follow-up semantic audit beyond C4

The same rule was applied to adjacent legacy theory paths:

| Boundary | Finding | Correction |
|---|---|---|
| Legacy Python categorification enumeration | Zero-dimensionality and verified candidates were labeled `COMPLETE` even when the distinct count, lower strata, or gauge quotient were not certified; a failed gauge-witness search was treated as inequivalence | `COMPLETE` now requires count, strata, and quotient gates; otherwise verified candidates are retained under `UNRESOLVED` |
| Legacy Python braiding enumeration | A zero-dimensional hexagon ideal plus `sympy.solve` could be labeled `COMPLETE` without a certified distinct count | Missing or unsupported radical count now yields `UNRESOLVED` |
| Legacy Python end-to-end discovery | Equal modular data were merged although `(S,T)` is not a complete equivalence invariant | Only an explicit exact gauge witness merges candidates; an indeterminate collision remains separate and blocks classification completeness |
| Gannon--Höhn S-matrix relabeling | The invariant-preserving permutation search silently stopped after 20,000 candidates, so a late match could become a false mismatch | The exact backtracking search now streams every admissible permutation with no semantic cap |
| Hexagon cyclotomic-home search | Failure to find a conductor at `N <= 60` was described as “non-cyclotomic” | It remains `UNRESOLVED_FIELD` and is described as a conductor-search/Hecke-tier capability gap; the cap never proves non-cyclotomicity |
| Hexagon radical-count admission | An engine-cited radical distinct count could populate the same KB completeness grade as an independently replayed witness | Ordinary hexagon witnesses now replay immediately; ingest and coverage admit only theorem or witnessed trust, while radical-only matches remain explicit engine evidence pending a squarefree witness |
| Global braided catalogue | A complete raw hexagon count for each displayed F-table had no separate exact quotient of all `(F,R)` pairs | Strict mode now requires global F completeness, every admitted raw R count, terminal classification, and an exhaustive joint `Aut(N) semidirect Gauge` quotient |
| Joint F/R gauge action | The historical spine code used the inverse R character relative to the checker’s F convention | The shared action now uses `R' = R u_ab^c/u_ba^c`, is bound as `equivalence@v1-joint-fr-gauge@2`, and has an asymmetric `Z3` regression; all 199 historical R-spines are quarantined pending remint, while F-spines are unaffected |
| External decimal twist intake | One unrecognized twist token raised out of `parse_ring`; the T-ledger caught that exception and silently skipped the entire ring | Every raw source row now retains its source-local block/row ID and tokens; candidate failure is row-local and any potentially affected comparison becomes `UNRESOLVED` |
| External corpus sweep completion | The historical Verlinde sweep tested only the first S block of each successfully parsed S-bearing ring, and corpus self-check commands could still exit successfully after source parse skips | The v2 sweep enumerates every source ring and every S block; parse/check failures are retained in the artifact and all corpus commands fail closed |
| Kac source-object enumeration | The v0 generator silently skipped failed finite sweep points and deduplicated distinct WZW source records by T fingerprint | The v1 generator accounts for every finite sweep point, refuses artifact replacement on any call/parse gap, retains every source-local WZW object, and records T collisions as non-identifying annotations |
| External source pins | The v1 source manifest could be overwritten by a partial environment and pinned AnyonWiki by git HEAD without binding dirty source bytes | The v2 writer requires AnyonWiki, Gannon--Höhn, and Kac together, hashes actual source content, omits local paths, and writes atomically only after the full pin validates |
| Historical `verified_local_db` | Rows sharing a T fingerprint were described as a deduplicated object union and Kac agreement used the global `VERIFIED` label | The compatibility artifact is now a source-local modular-signature index; no row is merged as a categorical object and Kac supplies signature corroboration only |
| L0 enumerator artifacts | Static subtree counters were described as durable partial-exhaustion certificates although execution was all-or-nothing and had no checkpoint/replayer | Current output is explicitly a deterministic complete-run record; durable subtree artifacts, budget/resume, cover replay, and accepted-leaf digests are required before any released exhaustion claim |
| Categorical profile semantics | Pseudo-unitarity was treated as full unitarizability, and bare non-pseudo-unitary `(N,F,R)` was promoted to a ribbon/MTC profile | Intrinsic squared norms and global-dimension equality define pseudo-unitarity; the pseudo branch is `MTC_pseudounitary` with unitarizability unresolved, while the non-pseudo branch stops at exact braided/Müger-center tags until pivotal/ribbon data are supplied |

These legacy Python paths are diagnostics and regression oracles, not the production
completeness authority. The Julia exact-core coverage, replay, and quotient contracts remain the
governed path.

## Implemented algorithm changes

The following changes preserve or strengthen the proof boundary:

- M1-prioritized gauge-matroid bases minimize the number of explicit stratum obligations exactly.
- A deterministic cost-aware complement selects only rows with exact zero-stratum candidates,
  using structure-first linear-matroid greedy and rank-closing bounded fallback.
- Exact one- and two-generator localized identities bypass unnecessary Gröbner discovery while
  retaining complete-generator hashes, indices, and independent replay.
- Native sparse routing tries those identities before determinant construction, independently
  reconfirms a hit over Singular, and sends only a miss to the toric then bounded-Gröbner lanes.
- The full-determinant toric route localizes at every associator-block determinant, applies exact
  Smith character reduction without discarding torsion, and exhausts a manifest-bounded
  zero/nonzero partition. It uses every pentagon generator but constructs no unused CAS ideal.
- Presolve uses deterministic iteration, an occurrence index, a head-index queue, direct sparse
  input, and a replayable Laurent elimination trace.
- C4 is certificate-first, but the final witness path retains an unbounded exact fallback.
  Bounded misses fall through; an outer resource stop remains `TIMEOUT_BUDGET` or `UNRESOLVED`.
- Large systems use deterministic term-count windows for candidate discovery; smaller systems use
  geometric prefixes. The bounded engine is pinned to `std`.
- Witness lifts track only a proving generator core. Cofactors retain full generator indices and
  omitted entries mean exact zero; the full generator list remains hash-bound and replayed.
- Full saturation retains its exact stabilization exponent and passes it directly to witness
  extraction; `witness_smax` is no longer a semantic cap.
- A geometric generator prefix covering at least 90 percent of the allowed list is promoted to
  the full allowed ideal, avoiding the measured near-full anti-optimization.
- The product identity `V(product p_i) = union V(p_i)` provides one exact certificate for all
  residual pivot-zero strata, with per-pivot fallback.
- Generator hashes stream directly from Singular one polynomial at a time. Trace and replay
  monomials use sparse variable/exponent pairs rather than original-variable-length vectors.
- Proposal and verification working sets are separated at large-system phase boundaries.
  Untracked Singular probe ideals are finalized precisely rather than retained through tracked
  lifts.
- Completed witness files are replayed and reused on resume only when their chart complement,
  pivot/product scope, and system kind match the current obligation.
- C4 execution pins one worker, one Julia thread, and one BLAS/OpenMP thread. Ambient solver and
  diagnostic variables are scrubbed before the manifest policy is applied.
- Campaign stop and liveness operate on the validated detached process group, not only its Python
  leader, so an interrupted campaign cannot leave an exact Julia worker outside the watchdog.
- Positive-F artifacts now separate main-slice R4, global gauge-orbit coverage, and the
  `equivalence@v1` exactly-once quotient. The fast path combines a replayed slice count with a
  replayed M1/non-M1 pivot cover; exact zero-pattern/kernel signatures and exhaustive `Aut(N)`
  then produce the quotient partition. Overall completeness is the conjunction, never an alias
  for either component.
- Gauge-class lookup is hash-indexed by immutable exact signatures rather than a linear scan.
  Hash collisions still fall back to exact QQBar equality. The boundary independently validates
  the table partitions and re-enumerates `Aut(N)`.
- Presolve-localized positive counts use a trace-bound Rabinowitsch ideal for the all-M1-unit open
  set. The replayer independently reconstructs the reduced ideal and localization factors before
  checking the vdim witness.
- Solution extraction deduplicates exact QQBar assignment tuples through hash buckets with exact
  collision checks, replacing the cross-component quadratic scan.

For every C4 `EMPTY`, the independent replayer:

1. rebuilds the pentagon generators from `N`;
2. validates the exact presolve trace and M1 denominator premises;
3. either reproduces the complete-generator hash and checks the sparse cofactor identity, or
   reconstructs every determinant and repeats the Smith/branch analysis exactly;
4. checks the M1/non-M1 pivot partition and the exact product or per-pivot stratum scope.

## Remaining stage-by-stage findings

| Stage | Current state | Finding | Required action |
|---|---|---|---|
| L0 ring enumeration | Frobenius-orbit binary backtracking; ranks 1--7 have complete-run records and corpus reconciliation | Partial associativity repeatedly rescans `O(n^5)` equations; symmetry is leaf-only; the present artifact is neither durable nor independently replayed | Add incremental constraints and sound partial symmetry pruning, then deterministic subtree artifacts, budget/resume, cover replay, and leaf digests; replay ranks 1--7 before rank 8--9 |
| Based-ring verification | Independent exact `O(n^5)` check | Small at ranks at most 9 and not a measured wall | Keep as the independent verifier |
| Pentagon construction | Backend-generic exact builder | Fast for C4; generator mass still controls downstream cost | Keep; emit structural telemetry for scheduling |
| Presolve | Exact sparse elimination with replay trace | Positive localized vdim is now replayable through a sparse Rabinowitsch model | Pressure-test larger reduced systems; keep radical-only mismatches residual |
| C4 EMPTY | Direct or bounded core identities, exact full-determinant toric branch proofs, deterministic exact chart fallback, and unbounded exact witness fallback | R5_004, R6_010, and R6_003 replay globally; exact positive evidence invalidates the historical R6_013, R6_015, and R6_026 NOCAT assertions | Freeze and run the corrected v2 partition: 21 active no-ingest targets plus all three bound invalidations |
| Positive F enumeration | Full solve on one gauge-fixed slice; replayed empty-strata fast path implemented | The current corpus closes by the main chart plus empty strata, but the general surviving-locus route is absent | Implement and independently replay the deterministic full-ideal child chart now, using a constructed exact survivor if necessary; then replace the governed strata fixture |
| Solution extraction | Triangular components plus hash-indexed exact dedup | Historical multi-leading-variable gaps now resolve on tested rings | Add deterministic extraction telemetry and retain all-or-nothing component failure |
| Positive completeness witness | Slice/coverage/quotient and presolve-localized vdim implemented | A genuinely surviving lower-stratum child chart and radical-only witness remain pending | Bind the required child chart to its full ideal, trace, localized count, and shared exact quotient; pressure-test larger systems without making pressure success an admission rule |
| Fusion verifier | Exact M1 and pentagon checks | Repeated parsing and prerequisite verification remain | Introduce parse-once typed inputs and verified-layer tokens |
| Hexagon completeness | Per-F raw counts plus strict global joint `(F,R)` quotient are implemented | Repeated work, radical-only evidence, and unresolved coefficient-field homes remain; governed production artifacts predate the joint quotient | Cache immutable field/system data; add squarefree/radical replay, extend conductor coverage and Hecke tier 2, then rerun strict global braided completeness |
| Gauge/spine identity | Corrected shared joint F/R action is implemented and regression-tested | The historical 199 R-spines use the inverse relative R character and are not current identity evidence | Remint every R-spine under `equivalence@v1-joint-fr-gauge@2`, recompute relation edges, and reconcile entry coverage; retain old IDs only as audit history |
| Modular classifier | Exact QQBar ladder | Rechecks fusion/braiding prerequisites on several paths | Refactor to one monotone verification ladder |
| Unitary and refinement profiles | Pseudo-unitary canonical-ribbon branch is separated from unitarizability; non-pseudo bare `(N,F,R)` stops at braided tags; ADR 0018 accepts the full child scope | The compatible-unitary-structure constructor/checker and explicit pivotal/spherical plus balanced/ribbon input, equivalence, and enumeration contracts are absent | Implement the accepted hierarchy and unitary witness axis before claiming complete TQFT-profile coverage |
| External validation sources | Source-local decimal rows and unadmitted candidates are now distinguishable; T matching is explicitly non-identifying; sweep/pin writers now fail closed | Local source corpora are not mounted in the present environment. The committed source pin, Kac reference, and Verlinde calibration predate the new completeness contracts, and object-level entity resolution using N/S/source IDs is absent | Regenerate `sources-manifest@v2`, `KacReference@v1`, every-S-block Verlinde validation, and the source ledgers from the same pins; then build object-level mappings. Keep the T-signature ledger as annex corroboration only |
| Batch scheduling | Coarse file-size proxy | File bytes do not predict exact-algebra cost | Schedule from variables/generators/terms/strata and measured RSS; keep single-writer barriers |
| Artifact checkpointing | Some aggregate JSON rewrites | Coarse recovery and potentially quadratic I/O remain outside C4 | Use per-item immutable fragments and one validated merge |

The enumerator gap blocks a claim of fresh rank-8--9 exhaustion, but not the fixed historical C4
audit partition. For the current corpus, all 387 F-only KB objects avoid the selected-main-pivot
obstruction and every current positive lower stratum has an audit emptiness route. A clean restart
still requires governed replacement evidence. Any new ring with a genuinely surviving lower
stratum remains inadmissible until the child-chart lane closes it.

## C4 launch gate

The replacement campaign may launch only after:

- the active 21-target set and the exact `R6_013`, `R6_015`, and `R6_026` invalidations form the complete, disjoint
  historical NOCAT partition;
- C4, witness round-trip, schema/harvest, deterministic-output, and pre-push suites pass;
- the single-thread execution policy and all algorithm knobs are manifest-bound;
- small, medium, generator-heavy, and high-rank pilots replay successfully;
- per-worker peak RSS and phase time are recorded, with `jobs=1` for the reference profile;
- code, manifest, tests, and this benchmark decision are committed;
- the production compute phase remains no-ingest until the whole-set harvest barrier.

The historical baseline at `01c01c5` and `c4_nocat_v1` remain audit references, but the first
frozen wave proved that they are not the launch snapshot. The replacement candidate passes the
C4, positive-completeness, witness-roundtrip, gate, and v2-checker suites; globally replays
`R5_004`, `R6_010`, and `R6_003`; and binds both historical corrections to exact positive
evidence. The corrected `c4_nocat_v2` is the next launch manifest. It runs 21 active targets
no-ingest and carries all three validity-bound exclusions through the whole-set barrier. The e52
snapshot predates the third invalidation and is not harvestable.

## Positive-F gate

Before a clean-room restart can claim all F-symbol classes in the current corpus, the governed
empty-strata evidence must replace the old fixture. The general extension contract remains:

1. Define a deterministic, disjoint cover of the gauge quotient. M1 pivots are globally nonzero;
   every remaining pivot-zero locus is either replayably empty or becomes a child chart.
2. On each surviving chart, choose only gauge characters valid on that stratum, solve the **full**
   chart ideal, and retain explicit chart premises in the artifact.
3. Extend every solution through the exact presolve trace, reject denominator debris, and pass the
   independent pentagon checker. The main-slice implementation now does this with a replayed
   all-M1 Rabinowitsch count; child charts must use the same contract.
4. Reuse the landed exact gauge/`Aut(N)` quotient across the union of child-chart outputs and add
   explicit cross-chart membership witnesses where representatives originate in different charts.
5. Prove chart-level distinct counts and whole-cover exhaustiveness with replayable evidence.
   Engine dimension or vdim values alone remain residual evidence.

An emptiness core may prune a chart, but a core miss or a core solution is never a positive
enumeration result.

## Whole-database restart gate

After C4 closes, a clean-room restart is required to demonstrate that current contracts,
algorithms, and proof admissions regenerate the database without inheriting historical state.
It is scientifically admissible only after these semantic obligations close:

1. positive-F coverage includes a deterministic full-ideal child chart for every surviving
   lower stratum, with replayed chart counts and one exact cross-chart quotient;
2. hexagon enumeration is complete over the declared coefficient-field scope, every
   unsupported field or solver stop is explicit, and the strict global joint `(F,R)` quotient
   closes;
3. every regenerated multiplicity-free rank has a replayed exhaustion certificate from the
   ring enumerator;
4. multiplicity capability covers a finite, versioned rank-by-maximum-multiplicity window,
   including its own ring-list exhaustion and `equivalence@v2` quotient. For the
   rank-at-most-6 external-reproduction slice, a pinned lossless census fixes
   `m_external`; the current value 2 is provisional evidence only. Reproduction is
   followed by separately certified windows above `m_external`, with no permanent
   finite multiplicity ceiling;
5. the compatible-unitary-structure profile and the fusion-parent pivotal/spherical plus
   braided-parent balanced/ribbon refinement hierarchy have a declared release scope. A bare
   parent remains a valid lower-rung object, but it cannot stand in for enumeration of its
   refinement children;
6. every R-spine is reminted under `equivalence@v1-joint-fr-gauge@2` (or the released
   multiplicity successor), and all relation edges are recomputed;
7. pinned external corpora pass lossless source enumeration, candidate-recognition accounting,
   every-S-block validation, all-source content pinning, finite Kac sweep accounting, and
   object-level entity resolution for the declared validation window; and
8. all bounded proposers have tested fallthrough to an exact route or an explicit incomplete
   outcome.

Execution-readiness work remains valuable but cannot substitute for those gates: parse-once
reuse, immutable proof-state reuse, structural scheduling, a Manifest-matched sysimage, and
deterministic interruption/resume pilots should be completed before launching the expensive
wave. Failure to finish an engineering improvement may justify a slower run or a larger machine;
it may not narrow the restart proposition.

The restart is layered: source and ruleset freeze; ring-list regeneration and reconciliation;
N-only pentagon/C4; positive F enumeration and completeness; ribbon-refinement and compatible
unitary profiles; hexagon completeness and classification; gauge/spine materialization; external
object-level reconciliation; whole-set coverage and clean-room reports. Each layer is a barrier.

## Current fail-closed coverage baseline

After excluding historical R-spines minted with the inverted relative R character, the canonical
audit reports:

- 98 current F-spines and 199 named-deferred stale R-spines out of 297;
- 387 definitively covered entries, 4848 named-deferred entries, and 325 unaccounted entries out
  of 5560;
- 21 current historical NOCAT records without the required global proof admission; and
- 346 total leaks across the audit's tracked sets.

The 4848 deferred entries include stale-R members and the already named rank-8 tail; they are not
current equivalence evidence. The 346 total is an audit-set sum, not a count of distinct physical
categories. This RED state is the scientifically correct restart baseline. The historical
1012/5235 membership numerator and GREEN report relied on stale R-spine evidence and may not be
used for current closure.

## Revised implementation order

0. Finish this semantic audit, keep stale R-spines and external signature proxies quarantined,
   run the full regression suite, and freeze one review snapshot. ADR 0018 accepts the full
   refinement hierarchy and the no-permanent-cap multiplicity policy; the pinned source
   census, not the current provisional value 2, freezes the first multiplicity cap.
1. Freeze the corrected validity-bound v2 snapshot and rerun the 21 active C4 targets no-ingest;
   validate the full 21-plus-three historical partition, then perform the single controlled
   harvest.
2. Implement and independently replay the general full-ideal child-chart route, including
   cross-chart quotient evidence; do not wait for a natural corpus survivor.
3. Run the governed positive-strata replacement campaign and require every locus to close through
   replayed emptiness or the child-chart route.
4. Close the multiplicity-free braided lane: squarefree/radical replay, unresolved coefficient
   fields and Hecke tier 2, strict joint `(F,R)` completeness, and a validation-scale corrected
   R-spine remint.
5. Implement the compatible-unitary-structure checker/constructor and the versioned
   pivotal/spherical and balanced/ribbon refinement contracts required by the approved
   catalogue scope. Preserve all child orbits, including non-spherical pivotal and balanced
   non-ribbon children; the pseudo-unitary canonical child is a fast path, not a quotient.
6. Redesign enumeration pruning, symmetry handling, and durable subtree resume; independently
   replay ranks 1--7, then exhaust ranks 8--9.
7. Run the pinned rank-at-most-6 multiplicity census; then finish the genesis-blocking
   multiplicity stations in their corrected order: matrix hexagon and controls; D3.4
   quotient mini-trial; `equivalence@v2`; matrix solver; bounded multiplicity-ring
   enumeration; external-slice re-close; and separately versioned higher-cap discovery
   windows.
8. Run the pinned external-source audit and build object-level mappings using N/S/source IDs;
   retain T fingerprints only as corroboration.
9. Remint the production spine under the final equivalence version, freeze the full-restart
   snapshot, and execute the layered clean-room replay.

## Algorithm references

- Vercleyen and Slingerland, [On Low Rank Fusion Rings](https://arxiv.org/abs/2205.15637):
  symmetry breaking, pivotal reductions, and constraint-ordered backtracking.
- Berthomieu, Eder, and Safey El Din,
  [msolve: A Library for Solving Polynomial Systems](https://arxiv.org/abs/2104.03572):
  degree-reverse-lexicographic Gröbner bases, change of order, and rational parametrization.
- Berthomieu, Eder, and Safey El Din,
  [New efficient algorithms for computing saturation ideals](https://arxiv.org/abs/2202.13387):
  saturation-specific F4 methods relevant to localization experiments, subject to coefficient
  field and replayable-certificate requirements.
