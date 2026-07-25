# Theory algorithm audit before C4 recertification and clean-room restart

Date: 2026-07-24
Status: active restart gate; no C4 campaign or database ingest has been launched

## Decision

Scientific correctness is the first optimization criterion. Runtime and memory improvements are
accepted only when theorem scope, fail-closed verdict semantics, and independent replay remain
unchanged. In particular, no engine status, presolver flag, resource limit, or benchmark result is
product evidence.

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

- the **C4 gate** covers global no-categorification proofs for the 24 historical NOCAT rings;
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

## Implemented algorithm changes

The following changes preserve or strengthen the proof boundary:

- M1-prioritized gauge-matroid bases minimize explicit stratum obligations exactly.
- Presolve uses deterministic iteration, an occurrence index, a head-index queue, direct sparse
  input, and a replayable Laurent elimination trace.
- C4 is certificate-first and bounded. A miss is `UNRESOLVED`; unbounded fallback is disabled by
  the manifest.
- Large systems use deterministic term-count windows for candidate discovery; smaller systems use
  geometric prefixes. The bounded engine is pinned to `std`.
- Witness lifts track only a proving generator core. Cofactors retain full generator indices and
  omitted entries mean exact zero; the full generator list remains hash-bound and replayed.
- The product identity `V(product p_i) = union V(p_i)` provides one exact certificate for all
  residual pivot-zero strata, with per-pivot fallback.
- Generator hashes stream directly from Singular one polynomial at a time. Trace and replay
  monomials use sparse variable/exponent pairs rather than original-variable-length vectors.
- Proposal and verification working sets are separated at large-system phase boundaries.
  Untracked Singular probe ideals are finalized precisely rather than retained through tracked
  lifts.
- Completed witness files are replayed and reused on resume.
- C4 execution pins one worker, one Julia thread, and one BLAS/OpenMP thread. Ambient solver and
  diagnostic variables are scrubbed before the manifest policy is applied.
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

For every C4 `EMPTY`, the independent replayer still:

1. rebuilds the pentagon generators from `N`;
2. validates the exact presolve trace and M1 denominator premises;
3. reproduces the complete-generator hash;
4. checks the sparse cofactor identity exactly;
5. checks the M1/non-M1 pivot partition and the exact product or per-pivot stratum scope.

## Remaining stage-by-stage findings

| Stage | Current state | Finding | Required action |
|---|---|---|---|
| L0 ring enumeration | Frobenius-orbit binary backtracking | Partial associativity repeatedly rescans `O(n^5)` equations; symmetry is leaf-only; durable budget/resume is absent | Add incremental constraints, partial canonical augmentation or stabilizer chains, and deterministic subtree checkpoints before rank 8--9 |
| Based-ring verification | Independent exact `O(n^5)` check | Small at ranks at most 9 and not a measured wall | Keep as the independent verifier |
| Pentagon construction | Backend-generic exact builder | Fast for C4; generator mass still controls downstream cost | Keep; emit structural telemetry for scheduling |
| Presolve | Exact sparse elimination with replay trace | Positive localized vdim is now replayable through a sparse Rabinowitsch model | Pressure-test larger reduced systems; keep radical-only mismatches residual |
| C4 EMPTY | Bounded core identities plus global strata cover | Algorithm and trust path now scale through the tested R7 case; regression gates pass and the C4 baseline is frozen | Run and whole-set validate the 24-ring no-ingest campaign |
| Positive F enumeration | Full solve on one gauge-fixed slice; replayed empty-strata fast path implemented | The current corpus closes by the main chart plus empty strata; a future surviving locus still needs enumeration | Replace the governed strata fixture; keep an actual surviving locus fail-closed until its deterministic full-ideal child chart exists |
| Solution extraction | Triangular components plus hash-indexed exact dedup | Historical multi-leading-variable gaps now resolve on tested rings | Add deterministic extraction telemetry and retain all-or-nothing component failure |
| Positive completeness witness | Slice/coverage/quotient and presolve-localized vdim implemented | A genuinely surviving lower-stratum child chart and radical-only witness remain pending | Pressure-test larger systems; bind any future child chart to its full ideal, trace, localized count, and shared exact quotient |
| Fusion verifier | Exact M1 and pentagon checks | Repeated parsing and prerequisite verification remain | Introduce parse-once typed inputs and verified-layer tokens |
| Hexagon completeness | Rebuilds field/systems and recomputes algebra | Repeated work and non-cyclotomic field wall remain | Cache immutable field/system data; reuse proof state where sound; finish Hecke tier 2 |
| Modular classifier | Exact QQBar ladder | Rechecks fusion/braiding prerequisites on several paths | Refactor to one monotone verification ladder |
| Batch scheduling | Coarse file-size proxy | File bytes do not predict exact-algebra cost | Schedule from variables/generators/terms/strata and measured RSS; keep single-writer barriers |
| Artifact checkpointing | Some aggregate JSON rewrites | Coarse recovery and potentially quadratic I/O remain outside C4 | Use per-item immutable fragments and one validated merge |

The enumerator gap blocks a claim of fresh rank-8--9 exhaustion, but not the fixed 24-ring C4
recertification. For the current corpus, all 387 F-only KB objects avoid the selected-main-pivot
obstruction and every current positive lower stratum has an audit emptiness route. A clean restart
still requires governed replacement evidence. Any new ring with a genuinely surviving lower
stratum remains inadmissible until the child-chart lane closes it.

## C4 launch gate

The 24-ring campaign may launch only after:

- the exact 47-obligation census is reproduced from the frozen manifest;
- C4, witness round-trip, schema/harvest, deterministic-output, and pre-push suites pass;
- the single-thread execution policy and all algorithm knobs are manifest-bound;
- small, medium, generator-heavy, and high-rank pilots replay successfully;
- per-worker peak RSS and phase time are recorded, with `jobs=1` for the reference profile;
- code, manifest, tests, and this benchmark decision are committed;
- the production compute phase remains no-ingest until the whole-set harvest barrier.

The representative pilots and the final full suites pass. The C4 baseline is frozen at
`01c01c5`; the audited positive/localized follow-up forms the launch snapshot. The 24-ring run
remains unlaunched.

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

After C4 and corpus-scoped positive-F coverage close, a clean-room restart remains scientifically desirable. It is the
direct demonstration that current contracts, algorithms, and proof admissions regenerate the
database without inheriting historical state. It should also wait for:

1. parse-once verifier and classifier prerequisite reuse;
2. hexagon/completeness reconstruction reuse;
3. structural scheduling and resource admission;
4. a Manifest-matched sysimage built from the frozen snapshot;
5. the enumerator redesign for every rank whose ring list is regenerated;
6. deterministic worker-count and interruption/resume pilots.

The restart is layered: ring-list regeneration and reconciliation; N-only pentagon/C4; positive F
enumeration and completeness; hexagon completeness and classification; gauge/spine materialization;
whole-set coverage and clean-room reports. Each layer is a barrier.

## Revised implementation order

1. Freeze the separately verified C4 baseline and positive/localized follow-up.
2. Run the exact 24-ring C4 campaign no-ingest; validate the whole set, then perform the single
   controlled harvest.
3. Run the governed positive-strata replacement campaign. If it exposes a surviving locus,
   implement and independently replay the full-ideal child chart before admission.
4. Refactor parse-once verification, hexagon proof-state reuse, and Hecke tier 2.
5. Redesign enumeration pruning, symmetry handling, and durable subtree resume before rank 8--9.
6. Finish the genesis-blocking multiplicity stations.
7. Freeze the full-restart snapshot and execute the layered clean-room replay.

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
