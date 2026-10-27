# Local matrix-seed constraints before braiding expansion

This finite P1-A method study starts from accepted main `0f74c70e6`, after
the separately reviewed #591/#593 research-receiving closeout. It changes no
maintained mathematical core, verifier, host, category format or downstream
interface. The defined theory reconstruction remains closed.

## Question and reason for this unit

The [previous generator-pair study](theory-generator-braiding-2026-10-22.md#two-hexagon-preparation-and-generator-pair-reconstruction----24-october)
already reconstructs complete R from supplied matrix pair seeds. Directly
substituting unknown pair seeds throughout every hexagon increased polynomial
degrees and did not finish the bounded earlier probes. Repeating that expansion
or rebuilding the supplied-seed method would add no capability.

Instead, can local spectator conditions first isolate finitely many matrix
directions, leaving only a one-variable scale calculation before full exact
acceptance? The [retained scalar reduction](theory-generator-braiding-2026-10-22.md)
works well on its selected case but requires supplied root-order relations.
This experiment must not receive that order or a reference R table. The known
rank-11/multiplicity-three input is a method control, not a discovery target
or a reason to repeat its already completed classification.

## Mathematics and limits

Fix complete coherent N/F, strict units, fusion bases and a simple tensor
generator g with a summand-generation plan. All entries of R(g,g) are unknown,
including zeros and off-diagonal multiplicity entries. The second hexagon
computes the matrix for braiding `(g tensor g)` past g as a quadratic expression
in these entries with fixed F inverses. Naturality requires identity action
on the spectator copies of each simple summand of `g tensor g`: off-diagonal
spectator blocks vanish and diagonal copies agree.

These are necessary homogeneous quadratic equations. They do not establish
the remaining hexagons, invertibility, or agreement with a unit/generator
output whose value is already fixed. Those obligations are not discarded.
This is an application of the braiding axioms in
[EGNO, Definition 8.1.1 and equations (8.1)--(8.2)](https://math.mit.edu/~etingof/egnobookfinal.pdf), not a new
categorical theorem or a trusted sufficient-proof route.

An invertible self-braiding cannot have every coordinate zero. Its direction
therefore belongs to exactly one chart: preceding coordinates vanish and the
first nonzero coordinate is normalized to one. Every chart is solved, using
the existing sparse exact affine/ideal/root calculation. No preferred nonzero
matrix entry, diagonal basis or numerical eigenvector is assumed. An unsolved
or positive-dimensional chart is a method nonresult, not an omitted branch.

For each finite direction, exact determinants discard singular self-blocks.
The existing two-hexagon propagation reconstructs the complete R as polynomials
in one common scale. Both complete hexagon families then constrain that scale
by an exact univariate GCD; each merge checks its Bezout identity. Only powers
of the explicitly nonzero scale may be removed. An unconstrained scale remains
unresolved. All exact finite roots are retained. The resulting candidates still
go through the unchanged native NF/NFR verifier and original-product reader.

## Implementation boundary

The experimental [method](evidence/generator-braiding-2026-10-22/projective_seed.py)
reuses the existing fixed-F tensor composition, pair reconstruction, exact
coefficient decoding and selected-hexagon mathematics. The existing seed
search's finite polynomial solve is factored into one shared function rather
than copied into the chart method. No family router, automatic method choice,
new maintained API, research controller or acceptance bypass is introduced.

The [controls](evidence/generator-braiding-2026-10-22/projective_seed_test.py)
exercise projective coverage, zero entries, algebraic roots, nonfinite branches,
the complete matrix seed and a non-diagonal basis. Actual receiving reuses the
existing full consumer, including one complete NF proof, dependent complete R
proofs, an adverse R and subprocess-free cold category-to-lattice exports.
Original records and stopped research sources are not modified.

## Results and disposition

Both complete consumers pass: original coordinates with generator X1/copy 1,
and a non-diagonal basis with generator X2/copy 3. Each starts from N/F alone.
Nine matrix seed variables give 81 spectator entries and 72 distinct necessary
quadratics. All nine projective charts are examined. In the original basis
the first three charts contain three directions each; in the changed basis
the first two contain six and three. Remaining charts are empty. Each of the
nine directions has the final scale constraint `scale^3-1`, derived from the
complete equations rather than supplied as a root-order premise.

For **each basis**, the resulting 27 complete R tables agree exactly with the
whole candidate set of the separately implemented scalar reduction. Both
independently constructed symmetric and nonsymmetric reference braidings are
present. The independent native verifier checks 64,881 NF pentagon predicates
once, then 5,670 two-orientation hexagon predicates for every candidate. All
27 complete N/F/R records pass with the original NF binding. Cold exports with
subprocess creation forbidden reproduce the complete data. Doubling one
nonzero scalar R produces `DISPROVED` at the hexagon stage in both bases.
No equivalence, unitarity, modularity or novelty conclusion follows.

| Measured selected consumer | Original basis | Changed basis |
| --- | ---: | ---: |
| New matrix-seed search | 74.486 s | 124.407 s |
| Existing scalar search on the same input | 49.647 s | 625.160 s |
| Whole comparison, proofs, adverse check and cold reads | 203.337 s | 831.321 s |
| Peak parent RSS of that combined consumer | 222,347,264 B | 1,298,399,232 B |

The whole-consumer time includes **both** searches and exact candidate-set
comparison; it is not the new method's standalone cost. Parent RSS similarly
includes the old scalar solve, and native-child peak was not separately
measured. These are single qualification observations on a shared machine,
not a controlled general speedup result. Focused checks overlapped part of the
search work. The new method is slower on the original basis and substantially
less costly in this changed-basis observation; neither observation establishes
a universal method-selection rule.

The useful capability is a matrix self-braiding search that does not need the
scalar method's supplied root-order relations, when the local projective locus
is finite. Retain it as optional experimental source with its controls. Do not
promote it to the maintained solver, replace the scalar path, prescribe it to
agents or launch a larger known case automatically. Positive-dimensional local
directions can occur even if the complete problem is finite: this method then
declines rather than claiming nonexistence or complete coverage.

The initial **55 focused tests pass** in 51.395 seconds. They cover disjoint charts, vanishing first entries, exact roots
over rational and algebraic fields, nilpotents, empty loci, unresolved later
charts, nonhomogeneous refusal, matrix multiplicity, independent scaling and
the scalar limit. No live-agent or full release qualification was run.

## Review correction: actual fusion support (#598)

The two independent [PR #596 reviews](https://github.com/TanTsiChen/autoTQFT/pull/596)
identify one confirmed defect, tracked in [#598](https://github.com/TanTsiChen/autoTQFT/issues/598).
The spectator lookup re-derived intermediate labels from their fusion with
the generator, without requiring that they occur in the generator square.
Existing dihedral-5 and A1 level-4 inputs therefore raised absent-path errors.
Both new controls reproduce the failure on `05d0868bb` before this correction;
the existing pair-seed reconstruction already accepts the dihedral input.

Use the composition's returned row/column paths as the single support owner.
The correction indexes the first spectator copy from those paths and still
checks every actual matrix entry. It adds no category-family exception, skipped
equation, fallback solver or acceptance shortcut. The adjacent pair and scalar
reconstruction paths validate their summands; reverse-hexagon composition uses
returned paths, and the maintained hexagon sums include the generator-square
fusion coefficient. This audit found no second instance of the same defect.

The corrected **56 focused tests pass in 50.440 seconds**. Dihedral-5 now reaches
the intended positive-dimensional method nonresult: it does not claim that a
category or braiding is absent. The new A1 level-4 full consumer starts from NF
alone, obtains two finite projective directions and four distinct complete R
tables, including the reference and reverse braidings. The independent native
verifier proves NF and all four NFR records; original-NF binding, complete cold
exports and an adverse hexagon rejection pass. Search takes 7.821 seconds and
the complete consumer takes 67.870 seconds in this observation. These are known
controls, not new categories or an equivalence/classification result.

Exact before/after comparison also preserves all 81 spectator entries and the
same set of 72 necessary polynomials on both original and changed H27 bases.
The original-basis complete H27 replay passes in 200.157 seconds: all 27 complete
candidate tables equal the scalar reference set, native NF/NFR checks and
original cold exports pass, and adverse R is disproved. The new search takes
75.486 seconds and the scalar reference takes 48.834 seconds in that replay;
this repair is not a speedup claim.
The changed-basis whole consumer is not rerun for this support correction;
its original qualification above is retained, with the exact local comparison
and focused changed-basis controls. No live-agent or full release suite is run.

## Receiving main 31a8e60fc

Two independent reviews accept the repaired `8c78f25f8` source. Before integration,
receive main `31a8e60fc`, which adds #589's selected current-study context but
does not change the mathematical dependencies of this experiment. Both the
reviewed theory source and the accepted #589 implementation/test bytes remain
unchanged. Only the ledger conflicts: retain main's exact byte prefix and replay
the five theory events through the existing writer, preserving their content
and per-task order.

On the combined source, all 56 theory controls pass in 49.510 seconds. The
research-host, study-handoff and category-handoff suites complete 207 tests in
67.454 seconds: 205 pass and two optional MPS tests skip for an unavailable
dependency. The complete A1 consumer passes again in 69.970 seconds, including
all four complete NFR proofs, original NF binding, cold exports and adverse
hexagon rejection. Its compact receipt is 7,035 bytes; temporary records are
removed. No actionable interaction defect is found. The unchanged H27 full
consumers retain the qualifications above; no new live-agent or release
qualification is claimed.

## Reproduction and retention

Use the existing configured environment. The test driver writes a compact
receipt through its own writer; it does not retain another category DB.

```sh
PYTHONPATH=prototype:docs/reports/evidence/generator-braiding-2026-10-22 \
  "$AUTOTQFT_PYTHON" -B -m unittest projective_seed_test seed_search_test scalar_reduction_test controls
PYTHONPATH=prototype:docs/reports/evidence/generator-braiding-2026-10-22 \
  "$AUTOTQFT_PYTHON" -B docs/reports/evidence/generator-braiding-2026-10-22/projective_seed_test.py \
  --consumer "$FRESH_RECEIPT"
```

Use `--changed-basis-consumer` with another fresh receipt for the second full
control, or `--sparse-consumer` for the complete A1 support regression.
Temporary proof copies are removed by the consumers, including
on failure. Source and the small scientific receipts remain recoverable; no new
environment, expanded checkout, model run or scheduler task is needed.
The initial two retained receipts total 63,442 bytes; the two repair receipts
add 38,754 bytes outside the checkout. This unit does not duplicate a category
DB or retain another native environment.

This unit ends at its actual capability and cost result. It does not turn the
method into a default solver or make the next larger case a release obligation.
No new category, novelty, general completion guarantee or inference-efficiency
gain follows. #555/#426 qualification, #574 default field discovery, selected
#352 obligations and joint release receiving retain their separate scopes.
