# Theory algorithm audit before C4 recertification and clean-room restart

Date: 2026-07-24; updated 2026-07-26; authority correction 2026-08-05
Status correction: the campaign computed and hash-bound 18 `EMPTY` candidate artifacts, but the
current callable validator does not reconstruct and independently replay the certificate content.
Its former harvest path is disabled, and the historical grades are not current product authority.
All later statements in this report calling C4 closed or those 18 rows definitive are superseded
pending a content-replaying adapter, fresh whole-set replay, and remint. The six historical false
NOCAT assertions remain separately bound to exact positive invalidations.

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

- the **C4 gate** audits the 24 historical NOCAT assertions: 18 remain active proof targets and
  six are now exact-positive-evidence-bound invalidations;
- the **positive-F gate** covers enumeration of every gauge-equivalence class
  of categorification, including lower gauge strata, for each selected fixed
  `N` whose declared census claim requests that enumeration;
- the **restart gate** covers enumeration and end-to-end verification of the governed database.

Passing C4 does not pass the positive-F or restart gates.
These are closed-domain census and genesis gates, not an unbounded
classification of all categories.  A candidate-scoped existence/discovery
claim may instead stop after one complete exact presentation for its selected
profile, independent replay, and the exact identity/novelty obligations of
that claim.  It earns no all-solutions, fixed-`N` census, or negative theorem
from that stop.  Conversely, selecting a census or finite-window DB claim
makes its complete cover and quotient mandatory; performance cannot silently
weaken it.

## Scientific scope correction: EMPTY is not full F-symbol enumeration

C4 uses a monotone emptiness argument. If a generator subset defines an ideal
`J subset I` and a replayed identity proves `b^s in J`, then `b^s in I`; omitted equations can
only shrink the variety. A bounded generator core may therefore propose an emptiness witness,
provided that the witness retains full-generator indices, hashes the complete generator list, and
the independent replayer verifies the identity against generators rebuilt from `N`.

This reasoning cannot enumerate nonempty solutions. The fixed-`N`
positive-F census and governed restart claims under this audit require every
gauge-equivalence class of F-symbol solutions in their declared domains, not
every raw point on continuous gauge orbits. For those claims:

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

Future exact-symbolic theory design uses a physical 8 GiB RAM machine as a soft
diagnostic profile. This applies to ring enumeration, pentagon/hexagon algebra,
gauge/stratum work, witness emission, and independent replay.

- It is a design diagnostic, not an optimization target, theorem-admission
  rule, or absolute hard constraint.
- A single exact worker is the baseline. C4 pins one Julia thread and one BLAS/OpenMP thread;
  ring-level parallelism is process-level and admitted from measured memory.
- Leave operating-system and runtime headroom when practical, but no RSS band
  is an implementation target or acceptance condition.
- Review asymptotic time and space, repeated work, and explosive branching
  before treating peak RSS as an isolated memory-management problem.
- Optimization should remove duplicate live representations and superlinear
  data structures before considering a time-for-space exchange; do not accept
  a material stable slowdown merely to save a small amount of memory.
- Campaign watchdog envelopes remain host-specific operational limits. They are not scientific
  thresholds and need not equal the 8 GiB design reference. Every watchdog has
  an explicit disabled state; a feasible resource-stopped item remains open,
  and whole-set closure requires zero operational residual.
- Algebraic diagnostics must remain lower-order work: avoid persistent
  inner-loop or frequent resource-event streams, keep diagnostic state bounded,
  and inspect a genuinely stalled process only as needed.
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
only as a no-ingest audit for further counterexamples.

The later `R7_038` transition diagnostic exposed a fourth false historical NOCAT assertion.
After the bounded proposer missed, a degree-reverse-lexicographic Gröbner basis established that
the all-M1-localized reduced ideal is nonempty and zero-dimensional. Lexicographic conversion
then extracted 256 exact Pentagon tables over `Q(zeta_16)`. The generic pipeline continued into
per-table hexagon completeness and crossed the soft 8 GiB envelope after 102 fusion tables had
already passed the exact Julia checker; that `MEM_BUDGET` is only an operational status. One
canonical table was separately checked by both the Julia/QQBar and Python/SymPy implementations:
both rebuilt the based ring, checked every Pentagon equation and associator determinant, and
checked all rigidity bubbles exactly. This single table disproves `NOCAT:R7_038`; an append-only
validity event binds the correction to the retained fixture. The corrected manifest therefore
had 20 active targets plus four invalidations at this point.
The corrected N-only runner was then exercised end to end with ingestion disabled: it retained
the solver's exact count of 256, verified only the first extracted table, returned
`COUNTEREXAMPLE` in 109.93 seconds at 3.612 GiB peak child RSS, and emitted no R4, gauge,
hexagon, or braiding state. This is the intended existential audit contract, not a substitute
for the later all-F catalogue workflow.

The next transition audit found that `R7_016` should not enter a Gröbner search at all. Its
complete fusion tensor is exactly the representation ring of
\(D_{11}=\langle r,s\mid r^{11}=s^2=1,\ srs=r^{-1}\rangle\), the dihedral group of order 22,
under
`1 -> A`, `2 -> B`, `3 -> V1`, `7 -> V2`, `4 -> V3`, `6 -> V4`, `5 -> V5`.
The constructive verifier builds all seven representations over
\(\mathbb Q(\zeta_{11})\), checks the group law on every pair of group elements, checks exact
character orthogonality and the \(1^2+1^2+5(2^2)=22\) irreducible-dimension census, decomposes
every tensor character by exact inner products, and matches all 343 fusion coefficients.
Finite-dimensional characteristic-zero representations of a finite group form a fusion
category (see Etingof--Gelaki--Nikshych--Ostrik,
[Tensor Categories](https://math.mit.edu/~etingof/book-main.pdf), Example 1.10, together with
Maschke semisimplicity). Thus `Rep(D_11)` is an exact constructive categorification, and a fifth
append-only event invalidates `NOCAT:R7_016`; spending another hour on that Pentagon ideal would
be scientifically redundant.

`R7_027` does not admit the same group-representation shortcut. Its invertible simples form
`C4`, its `1,2,3,6,7` subring has the `TY(C4)` fusion rules, and its dimension census is
\(1^2+1^2+1^2+1^2+3(2^2)=16\). The corrected exact fallback nevertheless closed the all-M1
localized system, extracted 256 exact F-table candidates, and independently checked the first
candidate against every Pentagon equation. The N-only audit therefore stopped at
`COUNTEREXAMPLE` after 111.51 solver seconds (120.69 seconds end to end) with 4.423 GiB peak
child RSS and no R4 or hexagon work. This existential witness is sufficient to refute NOCAT;
it is not a claim of global F-class or braided completeness. A sixth append-only event now
invalidates `NOCAT:R7_027`, so the current partition is 18 active plus six invalidations.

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

The later `R6_035` review isolated a representation mismatch rather than weakening the theorem.
Lifting one bounded-basis target directly through roughly eight thousand pre-toric generators
materialized an enormous input-width provenance problem. The exact full-determinant reduction,
however, already supplies an exhaustive zero/nonzero partition. Most branches close by Smith
character arithmetic; each survivor has a complete, canonically reconstructed localized branch
ideal. Version 2 of the toric witness therefore keeps the structural closures and attaches an
ordinary exact cofactor identity only to each survivor. Replay starts from `N`, repeats the
entire determinant/SNF/branch construction, rebuilds every survivor after exact zero
substitution and unit-content normalization, and checks the full branch-generator hash,
localization monomial, and cofactor identity. No cofactor is expanded back through an artificial
eight-thousand-column presentation because the exhaustive branch theorem does not require that
representation.

A one-ring, one-thread, no-ingest `R6_035` pressure run with the manifest's deterministic
30,720-pop initial presolve prefix closed 15 branches structurally and the sole survivor by a
seven-support identity `1 = sum c_i f_i` in the complete 959-generator normalized branch ideal.
The v2 slice and the remaining gauge stratum both replayed from the original fusion tensor, giving
global `EMPTY` in about 109 seconds; the driver recorded 5.255 GB peak worker-tree RSS under the
soft 8 GiB envelope. These are pre-freeze engineering measurements, not campaign evidence and
not a database update.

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
targets had an empty-strata route in audit evidence; none demonstrated a genuinely
surviving child chart. At that audit stage, a governed replacement campaign was still required
before changing the released fixture.

The selected deterministic policy is per-pivot for at most two residual pivots and product-first
for three or more. On the three rings where both routes completed, aggregate wall time improved
from 149.73 s to 124.21 s; on the fourth, the policy changes an over-7.25-GiB failure into a
sub-6-GiB completion. This is not a time-for-space trade: it improves aggregate time and removes
the observed memory cliff. Campaign rows now retain failure tails and sampled per-child peak RSS
so future routing changes have both time and memory evidence.

The governed replacement attempt later exposed a certificate-extraction regression rather than a
new mathematical wall. On `FR_4_1_2_4`, the bounded computation had already reduced the target to
the one-element basis `[1]`, but the emitter discarded its provenance and called a fresh
target-specific `lift` against all 1,934 generators. That second computation remained inside
Singular's lift/syzygy path for more than one hour and forty-five minutes without producing a
certificate. The same route had already timed out on `FR_5_1_2_3` after finding a 2,385-element
bounded basis.

The first repair carried a sparse transformation through the same bounded standard-basis
computation, composed only the quotient row used by the target, and verified the resulting
polynomial identity before serialization. Very wide presentations retained the quotient-support
algorithm because tracking every input column can dominate there. The routing threshold was
strictly an engineering choice: neither route could truncate the ideal, change a claim, or admit
a failed row.

The next frozen-run pressure test then caught an overbroad part of that repair. After five targets
had certified, `FR_3_1_0_3` retained provenance for a 327-row basis over 518 input columns. The
worker exceeded 24 GB and had already run longer than the previous exact endpoint, which had
finished in 177.09 seconds near 2 GiB. Continuing on a larger host would have hidden a genuine
time-and-space algorithm regression. The run was stopped without harvest or scientific claim.

The corrected three-route design keeps complete tracked provenance where it is fast and retains
quotient-support lifting above the tracked-width band. Only in the lower quarter of that band may
a finite-field transformation propose a smaller input support. That proposal is never evidence:
the emitter re-runs membership over `QQ`, extracts new exact `QQ` cofactors, expands them back to
the complete input width, and verifies the full polynomial identity. A modular miss, coefficient
cancellation, failed `QQ` recheck, or extraction failure falls back to the complete exact route.
The witness still hashes the complete generator list, and the engine-free replayer rebuilds that
list from `N`.

Three pre-freeze scale cards and one same-machine A/B fix the routing policy:

- `FR_3_1_0_3`: finite-field support proposed 7 of 518 columns; all seven survived exact `QQ`
  rechecking. The complete endpoint certified in 175.18 seconds at 1.97 GiB, and all three
  witnesses replayed.
- `FR_4_1_2_4`: broad modular compaction certified in 205.3 seconds at 3.38 GiB, whereas complete
  tracked provenance certified in 127.0 seconds at 3.53 GiB. Saving about 0.15 GiB at a large time
  penalty is a rejected time-for-space trade; this wider input remains on the tracked route.
- `FR_5_1_2_3`: complete tracked provenance certified both residual pivots in 94.8 seconds at
  1.85 GiB, and both witnesses replayed.

The unit regression separately forces a modular false-support case to fail `QQ` rechecking and
fall back, plus a valid 2-of-256 proposal whose exact full-width witness replays. These diagnostics
validate the routing and trust boundaries; they do not replace the governed 23-target whole-set
rerun.

The later frozen `ddaf40d` campaign supplied that missing whole-set evidence. With both resource
watchdogs disabled, one immutable snapshot certified all 23 active targets under one campaign
identity. The run referenced 21 distinct witness files; a fresh Julia process replayed all 21 and
all binding and cofactor-identity checks passed. The whole-set validator then confirmed the exact
23-row target partition, exact witness-file partition, replay partition, source-tree pin, manifest
hash and code-tree identity before the committed writer replaced the historical fixture. The five
W1 main-slice targets remain named-deferred, so this closes only the declared AnyonWiki-local
positive-strata subcampaign; it is not main-slice enumeration and does not evaluate the
three-database external union.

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
| Toric branch-variable and Smith-transform limits | Bound an optional exact structural proposer | A materialized survivor may close only by an independently replayed identity on its complete localized branch ideal; alternatively, one replayed identity in the complete transformed localized ideal may close all coordinate values without enumerating branches. Any identity miss or limit excess falls through to the general full ideal and is never `EMPTY` |
| Witness exponent search bound | Bound candidate discovery | Full principal saturation supplies its exact stabilization exponent, even above `smax`, and extraction/replay uses that exponent |
| Per-ring wall time and memory envelope | Protect an execution host and make interruption resumable | Emit `TIMEOUT_BUDGET`/`UNRESOLVED`; rerun the exception under a larger or improved exact route before whole-set completion |
| Worker/thread count | Resource scheduling only | It cannot change the candidate set, proof scope, or admission result |
| Positive-F chart solving | No semantic truncation is permitted | Solve the full ideal on every surviving chart and prove the chart cover and exact quotient exhaustive |

The v2 manifest consequently enables the unbounded exact witness fallback. “Unbounded” here means
that the internal degree/exponent ladder cannot define the scientific result; the outer operational
watchdog may still stop a worker honestly. A whole-set harvest remains forbidden while even one
active target is timed out or unresolved.

## Post-W7 generality audit of solver-to-verifier routing

The frozen W7 barrier was the right checkpoint for a generality audit: the
positive-strata milestone was closed, while `T-ASYS4`, the strategic
main-agent controller, braided completion, and the final clean restart had
not yet inherited the current routing policy. `T-ASYS4` increment 4
subsequently crossed this gate with exact route controls and no additional
scientific authority. `T-MAIN-AGENT` then crossed it by exposing route
diagnostics only as content-bound scheduling state: the controller can choose
an existing exact action but cannot modify its proposition, fallback,
certificate, verifier, or admission postcondition. This review covers the
73-commit development wave after `f128ef0` through `ddaf40d` and the current
presolve, solve, witness, toric, child-chart, gauge-quotient, verifier, and
release-admission paths.

In this report, an **empirically calibrated route value** means a constant
chosen from pressure measurements or exact A/B runs. It does not mean a
machine-learned policy, a theorem, a universal constant, or a scientific
boundary. The following distinctions are mandatory:

| Class | Current examples | Scientific contract |
|---|---|---|
| Lossless representation | Sparse monomial storage, occurrence indices, streamed canonical hashes, hash-indexed deduplication | Represents the same exact object; byte binding and independent replay must be invariant |
| Exact equivalence transformation | Solitary-linear and localized-unit elimination, scalar-row normalization, exact Smith row operations while retaining the full relation system | May reduce work only under mechanically checked hypotheses; reconstruction or replay proves equivalence |
| Theorem-specific exact specialization | Laurent-character analysis for complete paired-inverse binomial hexagon systems, multiplicity-free torus gauge quotient, exhaustive determinant support charts | Has terminal force only inside its checked theorem domain; outside that domain the general exact route remains available |
| Empirically calibrated routing | Presolve queue costs and term guards, tracked-width and lower-quarter provenance bands, near-full promotion, pivot-count switching, bounded discovery ladders, small-cyclotomic conductor preference | Selects which exact proposer/emitter runs first; a miss or route failure cannot narrow the proposition or become a verdict |
| Operational or capability boundary | Host watchdogs, optional toric materialization limits, current multiplicity-free implementation | Must return a typed nonterminal result or use a complete fallback; it cannot be interpreted as nonexistence |
| Terminal authority | Full exact identities, exhaustive covers and quotients, independently replayed certificates, exact theorem checks in the verifier and release barrier | No empirical routing value is an input to the scientific verdict |

The audit found no known route-dependent scientific admission. In
particular, the verifier does not read solver routing environment variables;
release admission still requires theorem-grade or independently replayed
evidence, terminal point accounting, the global F-cover and exact quotient,
and, for braided output, every per-F raw count plus the joint quotient.
Bounded subideals remain negative-emptiness proposers only and never define a
positive enumeration.

The audit did identify generality risks that must not be mistaken for
soundness proofs:

- constants such as the presolve `6/3/64` guards, tracked-width `4096`,
  modular-proposal minimum `256`, lower-quarter and near-full bands, and the
  two-pivot switch are corpus-calibrated routing choices rather than
  universal optima;
- the governed W7 barrier proves the frozen 23-target proposition, not route
  optimality or completeness for future structural families;
- the full child-chart implementation has a forced Fibonacci survivor and a
  constructed cross-chart control, but still has thin natural-corpus
  survivor coverage;
- Laurent-character hexagon analysis is exact only when the complete system
  has all inverse pairs and every generator is monomial or binomial; an
  explicit non-binomial regression must fall through;
- the multiplicity-free torus gauge quotient cannot be exported to
  multiplicity-bearing categories, where the gauge group is nonabelian; and
- the finite cyclotomic conductor ceiling is now only a coefficient-
  representation route because a general embedded primitive-field fallback is
  complete for the displayed algebraic coefficients; the fusion-multiplicity
  window remains a versioned finite proposition, never permanent ontology.

The route-invariance matrix now checks incremental versus one-shot exact
Groebner ideals, cost-aware versus ordinary positive-F coverage,
tracked-versus-quotient-versus-modular-proposed bounded provenance with exact
full-list replay, toric survivor and tamper controls, and the same
`Vec(Z2)` hexagon system through Laurent-character and generic exact
Groebner counting. These tests do not prove universal performance; they
mechanically enforce that the specialized routes preserve the result on
overlapping domains.

This is the first of two required generality gates. It closed before
`T-ASYS4` increment 4 and remained a prerequisite for the subsequently
landed main-agent policy. A second freeze audit is
required after braided/refinement/multiplicity implementation and before the
clean-room database restart. That later audit must review every newly added
specialization, rerun cross-route differentials on a structurally broader
set, confirm all misses fail closed, and verify that no operational budget is
encoded as a scientific boundary. Neither gate requires optimizing every
constant: exactness, completeness, accuracy, rigor, and availability of the
general route dominate routing efficiency.

## Follow-up semantic audit beyond C4

The same rule was applied to adjacent legacy theory paths:

| Boundary | Finding | Correction |
|---|---|---|
| Legacy Python categorification enumeration | Zero-dimensionality and verified candidates were labeled `COMPLETE` even when the distinct count, lower strata, or gauge quotient were not certified; a failed gauge-witness search was treated as inequivalence | `COMPLETE` now requires count, strata, and quotient gates; otherwise verified candidates are retained under `UNRESOLVED` |
| Legacy Python braiding enumeration | A zero-dimensional hexagon ideal plus `sympy.solve` could be labeled `COMPLETE` without a certified distinct count | Missing or unsupported radical count now yields `UNRESOLVED` |
| Legacy Python end-to-end discovery | Equal modular data were merged although `(S,T)` is not a complete equivalence invariant | Only an explicit exact gauge witness merges candidates; an indeterminate collision remains separate and blocks classification completeness |
| Gannon--Höhn S-matrix relabeling | The invariant-preserving permutation search silently stopped after 20,000 candidates, so a late match could become a false mismatch | The exact backtracking search now streams every admissible permutation with no semantic cap |
| Hexagon cyclotomic-home search | Failure to find a conductor at `N <= 60` was described as “non-cyclotomic” and later retained as `UNRESOLVED_FIELD` | The finite conductor search is now a route only. A miss constructs the exact embedded primitive field generated by every displayed F-value, with no finite primitive-element search cap; witnesses bind the monic irreducible polynomial and exact root index, and replay is independent of the route ceiling |
| Hexagon radical-count admission | An engine-cited radical distinct count could populate the same KB completeness grade as an independently replayed witness | The replayed Groebner basis now supplies the quotient's standard-monomial basis and exact trace pairing; over `QQ` or any declared characteristic-zero number field its rank is the distinct geometric-point count. Ingest and coverage admit only theorem or successful replay; the radical engine is proposer/diagnostic only |
| Global braided catalogue | A complete raw hexagon count for each displayed F-table had no separate exact quotient of all `(F,R)` pairs | Strict mode now requires global F completeness, every admitted raw R count, terminal classification, and an exhaustive joint `Aut(N) semidirect Gauge` quotient |
| Joint F/R gauge action | The historical spine code used the inverse R character relative to the checker’s F convention | The shared action now uses `R' = R u_ab^c/u_ba^c`, is bound as `equivalence@v1-joint-fr-gauge@2`, and has an asymmetric `Z3` regression; all 199 historical R-spines are quarantined pending remint, while F-spines are unaffected |
| External decimal twist intake | One unrecognized twist token raised out of `parse_ring`; the T-ledger caught that exception and silently skipped the entire ring | Every raw source row now retains its source-local block/row ID and tokens; candidate failure is row-local and any potentially affected comparison becomes `UNRESOLVED` |
| External corpus sweep completion | The historical Verlinde sweep tested only the first S block of each successfully parsed S-bearing ring, and corpus self-check commands could still exit successfully after source parse skips | The v2 sweep enumerates every source ring and every S block; parse/check failures are retained in the artifact and all corpus commands fail closed |
| Kac source-object enumeration | The v0 generator silently skipped failed finite sweep points and deduplicated distinct WZW source records by T fingerprint; the first v1 transcript digest also retained nondeterministic blank-only PTY pagination lines | The v1 source-capture writer accounts for every finite sweep point and retains call/parse failures as explicit nonterminal source records rather than discarding them; a nonterminal capture may be preserved for diagnosis but cannot pass source-closure or release validation. Every source-local WZW query point is retained, T collisions are non-identifying annotations, and transcript normalization removes only blank-only pagination plus operational timing while retaining every nonblank source character and parsed raw line |
| External source pins | The v1 source manifest could be overwritten by a partial environment and pinned AnyonWiki by git HEAD without binding dirty source bytes; an intermediate v3 draft pinned the Kac generator but not the imported execution/parser backend; naïve relative-path hashing would also be host-separator-dependent, delimiter-ambiguous, or blind to empty source directories | The v3 writer requires AnyonWiki, Gannon--Höhn, the official Kac archive, and its pristine extracted binary together; hashes the complete directory structure and every regular local source file by sorted typed NFC-normalized POSIX-relative records plus exact bytes; rejects symlinks and special files; binds each tree to a declared source-internal root and binds the Kac query manifest, generator, execution/parser backend, and generated DB; omits local paths and host metadata; requires an explicit write action; and separately labels local snapshot presence versus unfinished online authenticity, source inventory, and entity resolution. Migration copies bytes and runs a non-mutating check rather than rebasing hashes |
| Historical `verified_local_db` | Rows sharing a T fingerprint were described as a deduplicated object union and Kac agreement used the global `VERIFIED` label | The compatibility artifact is now a source-local modular-signature index; no row is merged as a categorical object and Kac supplies signature corroboration only |
| L0 enumerator artifacts | Static subtree counters were described as durable partial-exhaustion certificates although execution was all-or-nothing and had no checkpoint/replayer | Historical output is explicitly a deterministic complete-run record. A local proposal now adds immutable subtree artifacts, lossless resume, accepted-leaf digests, and a fresh cover/leaf replayer, but release still requires review and a clean frozen-snapshot rank 1--7 rerun/replay |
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
- Empty hexagon ideals use the same proof boundary: a bounded, untracked Gröbner pass may locate
  and delta-compact a small proving subideal, but the emitted exact cofactor identity is recomputed
  over the true coefficient field and replayed against the complete hexagon-generator hash. A
  genuine `Vec(S3)` nonbraided category is the regression control; every proposer miss falls back
  to the unbounded full-ideal emitter.
- Native sparse routing tries those identities before determinant construction, independently
  reconfirms a hit over Singular, and sends only a miss to the toric then bounded-Gröbner lanes.
- The full-determinant toric route localizes at every associator-block determinant, applies exact
  Smith character reduction without discarding torsion, and exhausts a manifest-bounded
  zero/nonzero partition. Version 2 closes structural survivors only with complete-branch
  localized membership identities that are hash-bound and independently replayed.
- When a redundant unit-binomial system would require a pathological square left Smith
  transformation, an exact rational row basis is transformed and every unselected binomial is
  retained as an ordinary generator. This changes presentation only; no equation is dropped.
- Version 3 may instead close the complete transformed localized ideal with one exact cofactor
  identity, without claiming that an exponential zero/nonzero branch partition was enumerated.
  Finite-field support reduction is proposal-only; `QQ` recheck, rational cofactor emission, and
  independent replay remain mandatory.
- Presolve uses deterministic iteration, an occurrence index, a head-index queue, direct sparse
  input, and a replayable Laurent elimination trace. The campaign pins initial and fallback
  queue-pop counts for a reproducible exact prefix; wall time is only an operational
  backstop, and zero disables either control.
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
- Generator hashes stream directly from Singular one polynomial at a time. The v3 analysis hash
  also streams the byte-for-byte historical canonical JSON instead of materializing a second giant
  string. Trace and replay monomials use sparse variable/exponent pairs rather than
  original-variable-length vectors.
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
   reconstructs every determinant, repeats the Smith analysis exactly, and checks either every
   v2 survivor identity against independently rebuilt complete localized branch ideals or the
   v3 identity against the complete transformed localized ideal;
4. checks the M1/non-M1 pivot partition and the exact product or per-pivot stratum scope.

## Remaining stage-by-stage findings

### 2026-07-30 exact child-chart lex-route differential

The general full-ideal child atlas previously constructed every leaf directly
in a lexicographic ring and called `Singular.std`.  The solver already used
Singular's exact standard-basis/FGLM-to-lex route elsewhere, so the child atlas
now uses the same `stdfglm` route with direct lex as a complete fallback.  No
generator, determinant localization, chart, point, quotient, coefficient
field, or replay obligation changed.

The acceptance evidence has three independent layers:

1. every Fibonacci leaf passed exact mutual ideal membership between routed
   and direct bases, with identical dimension, scheme length, and extracted
   exact `QQBar` point set; a positive-dimensional control fell through to
   direct lex and retained dimension one;
2. the real N-only `R3_002` differential produced byte-identical F/R specs and
   every F/hexagon witness, plus a byte-identical scientific `ring_result`
   projection after removing operational source/environment/timing fields;
3. a fresh process replayed the complete result and passed all F-spec,
   F-atlas, hexagon-count, terminal-pair, F-quotient, and joint-F/R-quotient
   checks.

The direct baseline took 10,855.62 seconds and the routed run 905.74 seconds;
the first full-rank atlas leaf closed at 497.7 seconds rather than about
10,528 seconds.  The large 1.354 GB canonical leaf witness was byte-identical,
so proof emission/replay rather than the new solving route now dominates this
case.  Its in-memory replay peaked near 29 GB during observation.  That is a
separate representation/lifetime audit lead, not permission to remove,
truncate, sample, or weaken any certificate check.

### 2026-07-30 child-atlas replay multiplicity and reference audit

The follow-up audit separated five obligations that had previously been
blurred together:

1. bind the exact witness bytes by hash;
2. admit only the declared witness claim kind;
3. independently rebuild the complete leaf ideal and replay both ideal
   inclusions, Buchberger's criterion, and the point-count claim;
4. bind all replayed leaves into the deterministic exhaustive cover; and
5. repeat the complete result replay in a fresh process.

All five remain.  What did not remain was a producer-side replay immediately
after each leaf emission, followed by the same leaf replay inside the atlas
cover.  The latter strictly subsumes the former and writes the same leaf
receipt into the final certificate.  Removing the first calculation changes
no trust boundary: the atlas replay is still engine-independent, and the
fresh-process result replay is still independent of producer memory.

Reference checking also no longer parses the complete witness merely to
recover its kind and then parses it again for the mathematical replay.  The
reference hash is streamed with bounded auxiliary allocation, the reference
must declare `vdim`, and the mathematical replay itself rejects an unknown or
future claim kind even when the altered bytes are rehashed.  The general
witness replayer now admits only the exact `empty` and `vdim` contracts.  This
is a fail-closed strengthening, not a format relaxation.

On the real source-blind `R3_002` control, the first full-rank leaf moved from
497.7 seconds to 158.4--162.6 seconds after the duplicate replay was removed.
The complete run repeated at 525.17 and 536.51 seconds, compared with 905.74
seconds before this audit and 10,855.62 seconds for the saved direct-lex
baseline.  Both follow-up runs retained the 1,354,625,510-byte witness with
the same SHA-256.  All 30 non-operational artifacts and the normalized
scientific result were byte-identical, current schema validation passed, and
fresh-process replay again passed all 21 result checks.  The hash/single-parse
change showed no separately claimable timing improvement; its deterministic
benefits are removal of duplicate object materialization and strict unknown-
kind rejection.

The canonical JSON emitter still materializes a large document, and the exact
SparsePolys replay itself remains the dominant calculation.  These are valid
future representation/lifetime audit leads, but neither the 8 GiB diagnostic
profile nor a sampled RSS value authorizes certificate compression, omitted
checks, a weaker proof, or a scientific stop.

### 2026-07-30 forced-atlas R4 proof-dependency audit

A forced full-atlas run previously recomputed two closely related local
systems in sequence: R4 rebuilt the solver main slice, and the complete atlas
then rebuilt its preferred full-rank chart with every associator determinant
localized.  The audit did not treat the two ideals as identical.  The latter
is the determinant-open, category-relevant part of the former and therefore
may have fewer algebraic points.  It cannot replace ordinary R4 on the
main-slice/empty-strata route.

For a successful forced atlas, however, global positive-F coverage already
depends on the stronger complete chart tree: every leaf count replays, every
determinant-open point is exactly checked, the rank-deficient residual is
empty, and the shared `Aut(N)`-by-Gauge quotient closes.  The preferred atlas
leaf begins with the exact gauge complement supplied by the proposer.  The
runner now defers the separate R4 calculation in this one route and, only
after atlas coverage certifies, projects that leaf's exact local count,
witness, and replay receipt into a route-typed R4 certificate.

This change is accepted only with the following fail-closed boundaries:

1. the projection is explicitly local and determinant-open; it carries no
   global authority of its own;
2. schema semantics bind its route, leaf ID, dimension, scheme length,
   distinct-point count when needed, extraction count, witness, and replay to
   the unique first all-nonzero full-rank atlas leaf;
3. the fresh-process braided-result replayer rebuilds and replays the atlas
   before checking that binding; and
4. an unresolved, uncertified, empty-inconsistent, verifier-rejected, or
   projection-binding-failed atlas triggers the original independent R4 route
   instead of inheriting the projection.

Historical full-atlas artifacts with an independently computed R4 remain
valid.  This is proof-DAG reuse under a stronger completed obligation, not a
theorem-scope relaxation, a resource cutoff, or a claim that raw and
determinant-localized ideals are equal.

The milestone pre-push gate also exercised this compatibility claim against
the promoted A1 level-one category/symmetry cross-path.  Its historical
`braided-result-replay@v1` predates the route fields.  The current replayer
still rejects a one-field partial route and still enforces exact atlas-leaf
binding whenever the route is present, but it emits the named
`atlas_preferred_r4_projection_bound` check only for such route-bearing
artifacts.  A legacy artifact with both fields absent therefore reproduces its
original canonical replay bytes instead of acquiring a vacuously true new
field.  The frozen and current replays agree on every scientific field and
the scientific projection remains unchanged.

Focused acceptance exercised both contracts.  The complete positive-F suite
passed its Fibonacci atlas, nonreduced trace-form, constructed surviving-child,
cover-replay, and quotient controls.  A strict N-only `R2_001` run emitted the
new `deferred` then `derived` R4 events, certified two F parents and all four
braided parents, passed current schema semantics, and passed every
fresh-process braided-result replay check including the new leaf binding.  Its
scientific projection outside the intentionally replaced R4 certificate and
operational fields matched the frozen `6debaf1` result.  That historical
full-atlas result itself also passed the new schema and fresh replayer, and the
rank-one trivial route remained unchanged.

### 2026-07-30 scalar parent-bound verifier audit

The verifier call graph had a second exact-work duplication independent of
the atlas replay issue. A runner first certified every scalar F parent, but
each emitted R child then entered `verify_modular` through the file API and
reparsed and reverified the same N/F parent. The fresh-process result replayer
likewise verified each F parent and then repeated that lower ladder for every
child. Standalone `verify_modular` itself could parse one file up to three
times through nested public entry points.

The accepted boundary is proof-DAG reuse, not cached authority. Scalar
standalone checks now parse once and execute the same monotone lower ladder on
the loaded exact object. The runner and fresh replayer create an
unserializable, process-local parent state only after the complete exact
fusion verdict is `PROVED`. Every child is parsed once, exact-bound to the
same labels, unit, N, and F values, and still runs its own R validation, both
hexagons, and modular classification. A fresh process always reconstructs the
parent state from its specification; no artifact bit, digest-only cache, or
caller assertion can replace that verification. This first milestone is
restricted to the scalar multiplicity-free lane. Matrix-valued multiplicity
lanes retain their separate verifier and require their own typed reuse audit.

Acceptance was semantic rather than timing-based. Pointed-Z3 controls gave
identical full verdict tuples for standalone and parent-bound batches; exact
N and F mutations were rejected at the parent binding, while a zero R entry
and malformed JSON produced the same standalone and batch failures. The gate
and positive-completeness suites passed. A strict N-only `R2_001` run again
produced two certified F parents and four terminal F/R parents, and a fresh
process replayed every atlas, hexagon, terminal, F-quotient, and joint
F/R-quotient check. Its normalized scientific projection was identical to a
clean snapshot of the immediately preceding `28fce87` implementation. The
rank-one strict producer/replayer regression and the current DB schema suite
also passed. No runtime measurement is assigned scientific authority.

### 2026-07-30 pre-campaign solver--verifier boundary freeze

The current 16-target strict braided campaign call graph was re-audited after
the scalar parent-bound change. Its governed path is the multiplicity-free
scalar `ring_runner` followed by the fresh `braided_result_replay`; it does not
invoke the matrix verifier, refinement-artifact bundle, symmetry constructor,
external-source adapters, or a spine writer. Repeated parsing still visible in
those future lanes is real technical debt, but changing it is not a reason to
expand the present campaign. Each lane must receive its own exact loaded-object
and differential audit before activation.

The remaining expensive repetitions on the current path are scientific
obligations unless a separately proved dependency is introduced. A proposed
F or R solution must pass the exact checker; a witness must be replayed before
the producer can claim its proposition; the release gate must replay it again
in a fresh process; F-only and joint F/R quotients certify different
partitions; and the fresh replayer must reconstruct their complete membership
edges. None of these may be removed merely because the producer computed
related intermediate data. Reusing `Aut(N)` enumerations or eliminating an
in-process quotient replay is deferred: on the measured `R3_002` control the
F and joint quotients together took about two seconds, while the full F-atlas
station took 517.5 seconds of a 536.5-second run. The small potential gain does
not justify changing a proof contract immediately before the campaign.

The optimizations admitted on this scalar path now have explicit generality
boundaries:

1. exact `stdfglm` replaces direct lex only for a zero-dimensional leaf and
   retains direct lex as an exact fallback; the emitted witness is reduced and
   lifted against the complete original ideal and independently replayed;
2. producer-side atlas replay is performed once rather than twice, while the
   mandatory fresh-process replay remains;
3. forced full-atlas R4 reuse is only the preferred determinant-open leaf of
   an already certified complete atlas, with schema-bound replay and the
   independent R4 route as fail-closed fallback; and
4. scalar fusion-parent reuse is process-local, exact-bound on labels/unit/N/F,
   repeated afresh in the independent replayer, and does not apply to matrix
   data.

These routes passed exact differentials; none is a time, memory, degree,
branch, rank, multiplicity, or solution truncation. Bounded presolve and
certificate probes remain proposers only and must reach an exact fallback or
return unresolved.

The next governed run is therefore frozen to the committed 16-ring manifest,
one ring worker, one Julia thread per worker, zero wall-time stop, zero memory
stop, no ingest, and the complete exact fallback. The worker/thread choice is
operational scheduling, not a scientific bound. A prior `R3_002` run measured
21.514 GiB peak child RSS on a 48 GiB validation host, so two simultaneous
algebra workers would leave little headroom for the operating system and
interactive applications. This scheduling choice follows the measured
headroom, not an unproved attribution of a prior host interruption to
out-of-memory failure. Final external-union validation may use substantially
more memory; the eight-GiB theory pressure profile remains diagnostic only.
The host should remain awake during a long run, and any interruption is
resumable operational evidence rather than a mathematical verdict.

| Stage | Current state | Finding | Required action |
|---|---|---|---|
| L0 ring enumeration | Frobenius-orbit binary backtracking; ranks 1--7 have complete-run records and corpus reconciliation; a local proposal now supplies canonical durable subtree/resume/replay contracts | Partial associativity repeatedly rescans `O(n^5)` equations; symmetry is leaf-only; the historical records remain neither durable nor independently replayed, and the new contract has no clean-snapshot release evidence yet | Review the artifact contract and replay ranks 1--7 under it; then add incremental constraints and sound partial symmetry pruning before rank 8--9, preserving the exact accepted set |
| Symmetry-coordinate construction | ADR 0019 now requires a second, independent production first quantifier organized by root data, levels, global forms, and construction operations | The earlier “construction library” was a phrase rather than a productized producer: no family-manifest/coverage schema, complete `F/R` constructor, external-data firewall regression, or typed realization-seed contract exists | Freeze the contracts, land a production-blind exact `A1` `N/S/T -> q`-`6j F/R` pilot, then expand all-root-data object data, multiplicity-aware higher-Lie-type `F/R`, and one-at-a-time closure operations without weakening L0 completeness |
| Based-ring verification | Independent exact `O(n^5)` check | Small at ranks at most 9 and not a measured wall | Keep as the independent verifier |
| Pentagon construction | Backend-generic exact builder | Fast for C4; generator mass still controls downstream cost | Keep; emit structural telemetry for scheduling |
| Presolve | Exact sparse elimination with replay trace | Positive localized vdim and nonreduced distinct-point counts are replayable through a sparse Rabinowitsch model plus characteristic-zero trace-form rank | Pressure-test larger reduced systems without turning pressure success into an admission rule |
| C4 EMPTY | Direct or bounded core identities, exact full-determinant toric/hybrid branch proofs, exact global localized-ideal membership, deterministic exact chart fallback, unbounded exact witness fallback, and exact constructive realization checks | **Complete for the historical C4 set:** one frozen run now has 18/18 replayed active `EMPTY` artifacts, while exact positive evidence invalidates R6_013, R6_015, R6_026, R7_016, R7_027, and R7_038 | Preserve the released barrier as a regression; move to the general positive child-chart lane |
| Positive F enumeration | Replayed empty-strata fast path plus deterministic full-ideal support-rank atlas; bounded provenance uses complete tracked transformations, exact quotient-support lifting, or finite-field-proposed support followed by mandatory exact `QQ` readmission | The complete original-coordinate Pentagon ideal and every F-block determinant are bound on every leaf; a constructed exact survivor exercises the child branch because the current corpus has no natural survivor; the frozen 23-target campaign and all 21 witness replays passed the whole-set barrier, with five W1 main-slice targets still explicitly unresolved | Preserve the governed fixture, forced-atlas and provenance-routing regressions; close the named W1 main-slice obligations only through their own complete campaigns |
| Solution extraction | Triangular components plus hash-indexed exact dedup | Historical multi-leading-variable gaps now resolve on tested rings | Add deterministic extraction telemetry and retain all-or-nothing component failure |
| Positive completeness witness | Slice/coverage/quotient, presolve-localized vdim, trace-form distinct counts, replayed full-atlas cover, and explicit replayed Aut(N)-then-Gauge membership edges implemented | No current corpus table naturally occupies a child chart, so the surviving-child control remains constructed | Pressure-test larger systems without making pressure success an admission rule; retain nonreduced and child-chart negative controls |
| Fusion verifier | Exact M1 and pentagon checks; scalar loaded-object entry and process-local verified-parent state implemented | Each prepared parent state is checked once and is not rechecked per R child; an explicitly replaced parent set is checked anew, and matrix-valued multiplicity parents remain separate | Preserve scalar differential/fresh-replay controls; design the matrix-lane analogue only with an equally exact binding |
| Hexagon completeness | Per-F raw counts, replayed empty-ideal cores, exact trace-form distinct counts, a complete Laurent-character/Smith route, a general embedded primitive coefficient-field fallback, and a strict global joint `(F,R)` quotient with exhaustive replayed Aut(N) memberships are implemented | The historical 18 raw-count walls are closed, and cross-route tests cover cyclotomic, non-cyclotomic degree-three, and degree-six compositum arithmetic. Governed production artifacts still predate the corrected joint quotient, general-field descriptor, strict terminal allowlist, and trace-form route | Run the fresh governed strict global braided campaign, replay every field/count/classifier/quotient obligation, then validate the corrected R-spine mint |
| Gauge/spine identity | Corrected shared joint F/R action is implemented and regression-tested | The historical 199 R-spines use the inverse relative R character and are not current identity evidence | Remint every R-spine under `equivalence@v1-joint-fr-gauge@2`, recompute relation edges, and reconcile entry coverage; retain old IDs only as audit history |
| Modular classifier | Exact QQBar monotone loaded-object ladder with standalone parse-once and parent-bound scalar batches | Scalar duplicate lower-rung work is removed without changing predicates; no equivalent matrix batch exists yet | Preserve standalone/batch verdict identity and fresh-process replay; audit matrix reuse separately rather than projecting scalar assumptions |
| Unitary and refinement profiles | Pseudo-unitary canonical-ribbon branch is separated from unitarizability; non-pseudo bare `(N,F,R)` stops at braided tags; ADR 0018 accepts the full child scope. Accepted ADR 0022 now has exact pivotal/spherical, balancing/ribbon, convention-locked induced-pivotal, positive-dimension child-unitarity theorem-application, raw-character, scalar parent-stabilizer, supplied parent-metric checkers, and an independently constructed matrix-hexagon-verified braided `Rep(A4)` parent | Product child/lineage schemas, persistent parent/completeness and stabilizer-equivariance binding, independent artifact replay, direct atomic unitary-child witnesses, complete compatible-metric existence, and multiplicity `equivalence@v2` remain absent | Release and complete the accepted hierarchy before claiming complete TQFT-profile coverage |
| External validation sources | The v3 manifest pins all three local snapshots plus the Kac query/generator/backend chain; the immutable Kac source capture retains all 168 query points and is terminal, and exactification now lives in a separately bound validation-derived artifact. Source-local decimal rows and unadmitted candidates remain distinct; T matching is explicitly non-identifying | The mixed-layer `KacReference@v0` and first-S-only Verlinde calibration remain historical. Exact Kac S reconstruction, legacy consumer migration, pinned every-S-block online-corpus reruns, complete source inventories/authenticity records, N/S/source-ID entity resolution, and v2 re-adjudication of historical mismatch candidates are absent | Complete those remaining source/object mappings and reruns from the same pins. Lossless capture writers preserve nonterminal call/parse states; closure and release gates, not evidence preservation, fail closed. Keep the T-signature ledger as annex corroboration only |
| Batch scheduling | Coarse file-size proxy | File bytes do not predict exact-algebra cost | Schedule from variables/generators/terms/strata and measured RSS; keep single-writer barriers |
| Artifact checkpointing | Some aggregate JSON rewrites | Coarse recovery and potentially quadratic I/O remain outside C4 | Use per-item immutable fragments and one validated merge |

The enumerator gap blocks a claim of fresh rank-8--9 exhaustion, but not the fixed historical C4
audit partition. For the current corpus, all 387 F-only KB objects avoid the selected-main-pivot
obstruction and every current positive lower stratum has an audit emptiness route. The general
child-chart lane is now closed in code and by a constructed exact survivor; a clean restart still
requires governed replacement evidence for the current positive strata.

## C4 launch and harvest gate (completed 2026-07-26)

The replacement campaign launched only after:

- the active 18-target set and the exact `R6_013`, `R6_015`, `R6_026`, `R7_016`, `R7_027`, and `R7_038` invalidations form the complete, disjoint
  historical NOCAT partition;
- C4, witness round-trip, schema/harvest, deterministic-output, and pre-push suites pass;
- the single-thread execution policy and all algorithm knobs are manifest-bound;
- small, medium, generator-heavy, and high-rank pilots replay successfully;
- per-worker peak RSS and phase time are recorded, with `jobs=1` for the reference profile;
- code, manifest, tests, and this benchmark decision are committed;
- the production compute phase remains no-ingest until the whole-set harvest barrier.

The historical baseline at `01c01c5`, `c4_nocat_v1`, and the e52 run remain audit references;
none is the release snapshot. The corrected `c4_nocat_v2` campaign froze code, tests, validity
events, and manifest together. Its first pass produced 17 `EMPTY` artifacts and one strictly
operational `MEM_BUDGET` for `R7_029`; the same snapshot and run directory were resumed with a
10 GiB soft envelope, skipped all 17 terminal artifacts, and recomputed only `R7_029`.
The complete 18-artifact set then passed the 18-plus-six whole-set barrier. Only after that
check did the committed writer release `autotqft-rules@0.2` and upgrade the 18 active entries.

## Positive-F gate

Before a clean-room restart can claim all F-symbol classes in the current corpus, the governed
empty-strata evidence must replace the old fixture. The implemented general extension contract is:

1. Define a deterministic, disjoint cover of the gauge quotient. M1 pivots are globally nonzero;
   every remaining pivot-zero locus is either replayably empty or becomes a child chart.
2. On each surviving chart, choose only gauge characters valid on that stratum, solve the **full**
   chart ideal, and retain explicit chart premises in the artifact.
3. Solve child charts directly in original coordinates; any future exact presolve optimization
   must lift through its replayed trace, reject denominator debris, and preserve the same complete
   ideal. Every retained point passes the independent pentagon checker.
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

## Post-C4 fail-closed coverage baseline

After excluding historical R-spines minted with the inverted relative R character, the canonical
audit reports:

- 98 current F-spines and 199 named-deferred stale R-spines out of 297;
- 387 definitively covered entries, 4848 named-deferred entries, and 325 unaccounted entries out
  of 5560;
- all 18 current historical NOCAT records with definitive global proof admission; and
- 325 remaining leaks, all in spine membership rather than C4 proof admission.

The 4848 deferred entries include stale-R members and the already named rank-8 tail; they are not
current equivalence evidence. The 325 total is an audit-set sum, not a count of distinct physical
categories. This RED state is the scientifically correct post-C4 restart baseline. The historical
1012/5235 membership numerator and GREEN report relied on stale R-spine evidence and may not be
used for current closure.

## First corrected frozen-run follow-up

The first frozen 21-target v2 run finished no-ingest with 16 `EMPTY`, one `MEM_BUDGET`, and four
`TIMEOUT_BUDGET` rows. All 53 witnesses belonging to the 16 admitted rows replayed in a fresh
process against the complete reconstructed generator lists. The then-current manifest and its three exact
validity-event exclusions validate, but the whole-set harvest barrier correctly refuses the five
missing result artifacts: `R6_035`, `R7_016`, `R7_027`, `R7_029`, and `R7_038`. At that
snapshot all five were operationally unresolved and supported no negative scientific conclusion.
Subsequent exact work closed `R6_035`, invalidated the `R7_016`, `R7_027`, and `R7_038`
assertions where exact positive evidence exists, and closed `R7_029` by an independently replayed
global localized-ideal identity. Those individual pre-freeze conclusions did not substitute for
the later completed whole-set run.

The run and its follow-up diagnostics changed the algorithm verdict in three ways:

- Replacing the determinant scalar-deduplication key's giant outer tuple by a complete,
  collision-free normalized term stream in a single `String` runtime type preserves exact
  equality rather than using a digest. On `R6_035`, the same full-determinant toric probe fell
  from 223.012 seconds in the frozen snapshot to 13.456--13.759 seconds in follow-up runs.
  These timings are advisory and host-specific; the exact-key equivalence, regression tests, and
  real-witness replay are the acceptance evidence.
- A target-specific Singular `lift` experiment did not solve certificate materialization.
  `R6_035` crossed both 8 GiB and 12 GiB soft envelopes without emitting an identity (observed
  peaks 8.729 and 12.611 GiB). The experiment was removed rather than left as an expensive
  prelude to the established tracked-basis path.
- Eight exact delta-debugging probes reduced a related 8,106-generator candidate only to 7,093
  generators, took 247.613 seconds, and increased the localization exponent from 2 to 10.
  That time-for-space trade is not a justified production default. Core compaction remains an
  untrusted optional proposer, never a completeness premise.
- The replacement extraction route leaves the exhaustive determinant/SNF branch cover intact and
  gives each structural survivor its complete normalized localized ideal. On the current
  deterministic presolve prefix, `R6_035` has 16 branches: 15 close structurally and the final
  branch has a replayed seven-support unit-ideal identity over all 959 normalized generators.
  This produces `toric-branch-witness@v2`; it is an exact branch-cover theorem, not a sparse-core
  approximation to the original ideal.

The timeout rows also exposed a documentation and implementation gap: the frozen
`ring_pipeline` had a killable per-ring process budget and stage heartbeats, but no killable
intra-ring stage budget. One optional bounded Gröbner call could therefore consume the entire
ring budget and prevent the general exact fallback from running. The follow-up worktree now
runs that specific proposer in a forked Singular child under a manifest-bound 600-second
operational deadline. Expiry returns no mathematical verdict and continues to the general exact
route. The outer memory sampler and ring-time stop now account for and clean the complete
Julia/Singular worker tree. Exact hit, exact miss, expired-deadline, parent-kernel reuse, and
process-tree cleanup regressions pass. This closes the implementation shape. It is not a claim
that every intra-ring stage has an independent budget.

## R7_029 exact transition closure

`R7_029` is now an exact `EMPTY` result, not a resource-derived conclusion. The cost-aware chart
uses gauge complement `[127,320,808]`. Exact presolve transforms 988 variables and 22,967
Pentagon generators to 137 variables and 21,520 generators through 851 replayable eliminations.
The full fusion-category localization reconstructs 73 nontrivial associator determinants
(56 blocks of size 2, eight of size 3, one of size 4, and eight of size 5). After exact
localization and compaction, the system has 16,576 generators, 131 unit coordinates, and 32
nonunit coordinates.

The 2,188 unit-supported binomials make a full square left Smith transformation needlessly
quadratic. The implementation therefore selects an exact rational row basis of rank 103, performs
Smith reduction on that basis, and retains every unselected binomial as an ordinary generator.
No equation is discarded. The retained torsion invariants are
`[2,2,2,2,2,2,2,4,4,4,12]`. The resulting complete transformed localized ideal has 71
variables, 12,491 generators, 39 unit coordinates, 32 nonunit coordinates, and 41,257 terms.

Enumerating the nominal zero/nonzero partition would materialize \(2^{32}\) branches. That
representation is unnecessary for this case: a single exact identity proves
`1 = sum c_i f_i` in the **complete transformed localized ideal**, and therefore closes all
values of all 32 nonunit coordinates simultaneously. `toric-branch-witness@v3` records this
semantic distinction explicitly:

- `branch_partition_exhaustive=false` means that no exponential branch table is claimed;
- `binding_global_membership_scope=true` and `global_localized_ideal_closed=true` bind the
  complete transformed ideal;
- the nested ordinary cofactor witness is independently replayed before `EMPTY` is admitted.

The schema treats the exhaustive-branch and global-membership routes as mutually exclusive.
Thus the branch-variable limit remains an operational proposer limit, not a scientific boundary,
and v3 does not mislabel global ideal closure as branch enumeration.

Finite-field linear algebra is used only as an untrusted support proposer. At the fixed
engineering prime 32,003 it reduced an 8,192-column degree-2 candidate to 23 input columns.
The 23-column identity was then recomputed over `QQ`, emitted as exact rational cofactors, and
replayed against the independently rebuilt complete 12,491-generator list. A bad prime or
incomplete modular support can only cause a miss and fallthrough; it cannot admit a result.

A one-ring, one-thread, no-ingest run under the soft 8 GiB theory profile finished in 123.72
seconds with 6.177 GiB peak child RSS. Certificate construction and replay accounted for 47.34
seconds. The final status is `EMPTY`, the current schema validates it, the main v3 witness
replays, and all three pivot-zero strata replay. These measurements are engineering scale cards;
the exact identities and their independent reconstruction are the evidence.

The final replay bottleneck was not polynomial arithmetic but materializing the complete
canonical generator JSON and a second giant decimal string solely to hash them. The replacement
hash routine streams the **byte-for-byte same historical canonical serialization** into SHA-256.
A regression compares the streaming and materialized digests, and the same already-emitted
R7_029 witness still replays. In a direct same-witness comparison, replay fell from 747.953 to
59.429 seconds. This is a representation/lifetime improvement, not a changed canonical order,
digest, or proof contract. A separate experiment that changed exact residual-key representation
and therefore changed canonical ordering was rejected and reverted.

The corrected manifest now calibrates both presolve queue-pop budgets to 120,000 because this
case passed 100,000 pops before reaching its 851-elimination fixpoint. The number is operational:
every prefix is exact and replayable, a stopped prefix must fall through to another exact route
or remain unresolved, and neither 120,000 nor any future calibration is a theorem boundary.
Zero disables the queue-pop or wall-clock control for an unbounded presolve attempt.

The frozen replacement campaign supplied the required common-snapshot evidence. Its 8 GiB pass
completed 17 targets but stopped `R7_029` at a measured 8.132 GiB with `MEM_BUDGET`; no
`ring_result` or scientific verdict was emitted. Resuming the same snapshot and run directory
with a 10 GiB soft envelope skipped the 17 terminal artifacts and completed only `R7_029` in
153.04 seconds, with 62.47 seconds in certificate construction/replay and 7.839 GiB peak child
RSS recorded by the driver. The proposition, algorithm, exact arithmetic, and replay contract
were unchanged. This is the intended meaning of a soft reference profile: it motivates
optimization and records pressure, but an honest resource retry is preferable to weakening the
science.

All 18 active artifacts then passed schema validation, exact payload binding, witness hashes,
global scope, and independent replay exactly once. Together with the six validity-bound
invalidation events they passed the complete, disjoint historical barrier. The controlled writer
subsequently released `autotqft-rules@0.2` and upgraded all 18 active NOCAT entries. C4 is closed
for this historical set; it does not close positive F-symbol enumeration or the clean-room
database restart.

## Hexagon follow-up: exact character structure before generic elimination

The braided-wall review found that the historical hexagon timeout class is nonuniform. Several
rank-9 inputs close quickly with the general basis algorithm, while a neighboring input remains
inside Singular standard-basis construction. Treating all of them as one timeout class would hide
the actual algebraic structure.

For the inspected hard input, the complete hexagon system has 128 variables and 886 generators.
Every variable has its explicit inverse partner, every generator is binomial, and exact
normalization gives 640 distinct character rows of integer rank 128. Their complete integer left
kernel has rank 512. One explicit relation has a nontrivial exact cyclotomic constant, so the
system is empty. This is a theorem about the full system, not a sparse-core or bounded-search
inference.

The implementation now checks this applicability before generic Groebner elimination. It emits
`hexagon-toric-witness@v1`, binds the full generator stream and canonical row stream, and replays
an empty claim by directly checking the stored integer relation. For a consistent full-rank
system, replay checks a complete `ZZ` relation basis and recomputes the Smith lattice index; the
trivial-associator `Vec(Z2)` control gives exactly two points. Characteristic zero makes that
finite torus fibre reduced, so the index is both multiplicity count and distinct-point count.
Non-binomial systems retain the complete Groebner/trace-form route unchanged.

Commit `6ef89244f2571f0d32612f70997aa8e2ce0e572f` supplied the required whole-target raw-count
audit. All 18 historical timeout parents independently rechecked as fusion categories, all 18
inputs occurred exactly once, all witness hashes matched, and all 18 witnesses replayed in a
fresh process. The exact result partition is six systems with 512 raw braidings, one with 81,
and eleven empty systems; equivalently, seven Smith-index witnesses and eleven explicit
character-relation contradictions, for 3,153 raw braidings in total.

This closes the historical raw hexagon enumeration/count wall, not the global braided catalogue.
The governed strict run must still account for a terminal exact classifier verdict for every
retained pair, replay every general-field/count witness and the joint
`Aut(N) semidirect Gauge` quotient, and remint the corrected R-spines. The
scalar coefficient-field home has since been closed by the exact embedded
primitive-field fallback. Any residual at the remaining later quantifiers
remains unresolved.

## Revised implementation order

0. **Completed:** finish this semantic audit, keep stale R-spines and external signature proxies
   quarantined, run the full regression suite, and freeze one review snapshot. ADR 0018 accepts the full
   refinement hierarchy and the no-permanent-cap multiplicity policy; the pinned source
   census, not the current provisional value 2, freezes the first multiplicity cap.
1. **Completed:** close the operational gaps exposed by the first corrected frozen run: retain its 16 replayed
   `EMPTY` results as audit evidence, keep resource exits scientifically non-semantic, isolate
   optional bounded probes from the general exact fallback,
   use the replayed hybrid branch certificate in place of the failed large-core
   witness-extraction experiment, retain the exact `R7_038` counterexample, and make the
   N-only audit stop explicitly at `COUNTEREXAMPLE` after its first exact-positive F-table
   verdict, without claiming global F completeness or entering the hexagon lane. The remaining
   `R7_029` transition diagnostic is now closed by the exact v3 global-membership route. Freeze a
   new snapshot, rerun all 18 active C4 targets no-ingest, validate the full 18-plus-six
   historical partition, and only then perform the single controlled harvest.
2. **Completed:** implement and independently replay the general full-ideal child-chart route,
   including a constructed exact survivor and explicit cross-chart quotient membership evidence.
3. **Completed:** the frozen `ddaf40d` positive-strata replacement certified all 23 active
   targets with watchdogs disabled; 21/21 witnesses replayed in a fresh process, the exact
   whole-set barrier passed, and the writer replaced the fixture without absorbing the five
   named W1 main-slice residuals or claiming the external union.
4. Close the multiplicity-free braided lane: the 18 historical raw-count walls are now exactly
   replayed; carry those counts, the trace-form fallback, terminal pair accounting and exhaustive
   joint-membership replay into governed strict artifacts, including the
   general embedded-field descriptor/replay route, then run a validation-scale
   corrected R-spine remint.
5. Release the accepted ADR 0022 hierarchy: persist and independently replay the locally
   passing convention-locked induced-pivotal and positive-dimension child-unitarity paths,
   release the supplied parent-metric checker together with complete metric-existence and
   direct atomic child-witness artifacts, and finish the versioned pivotal/spherical and
   balanced/ribbon child contracts required by the approved catalogue scope. Preserve all
   child orbits, including non-spherical pivotal and balanced non-ribbon children; the
   pseudo-unitary canonical child is a fast path, not a quotient.
6. Review and release the locally implemented durable L0 subtree/resume/replay contract;
   independently rerun and replay ranks 1--7, then redesign enumeration pruning and symmetry
   handling before rank 8--9 while preserving the exact accepted set.
7. Run the pinned rank-at-most-6 multiplicity census; then continue the
   genesis-blocking multiplicity stations after the closed matrix-hexagon
   control: D3.4 quotient mini-trial; `equivalence@v2`; matrix solver; bounded multiplicity-ring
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
