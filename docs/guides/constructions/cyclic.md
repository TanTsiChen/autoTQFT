# Cyclic near-group examples

[Families of fusion categories](../constructions.md) · [Documentation](../../README.md)

## Cyclic near-group constructions

The fixed constrained-phase Z14 survivor has a strict persisted
exact-invariant artifact, not a category or slot checkpoint. The exact
completion of a selected source branch is available through the existing CLI;
omitting the branch key selects `z14-plus-14-p1-q27-c1`:

```sh
"$JULIA_BIN" --startup-file=no --history-file=no --threads=1 \
  --project="$JULIA_VERIFY_PROJECT" \
  prototype/jl/cyclic_near_group_z14_constrained_survivor.jl \
  complete FRESH-SOURCE-DIRECTORY
```

Append a key such as `z14-plus-14-p1-q27-c2` to select another exact base.
The destination must not already exist. The command retains both sign strata
in its exact proof and writes `root-1.json` and `root-2.json`, each with all
239 source equations checked for each surviving root. An exactly excluded
branch writes no roots. Source vectors are not category or novelty verdicts.
The default branch retains its original provenance and root ordering. The
obsolete fixed numerical `build` and summary-only `reopen` modes are retired;
the strict `CyclicNearGroupInvariantArtifact.load_exact_invariant_artifact`
reader and general refinement/exactification kernels remain. A selected replay
of that old producer uses its historical source, not restored wrappers or
rewritten artifacts. This is a
from-zero computation, not resume; a partially written directory does not
establish completion of the two-root operation.

<details>
<summary><strong>Select a branch and check the proposed phases</strong></summary>

Before allocating proposals to other Z14 branches, use the existing native
`CyclicNearGroupInvariantTarget.screen_z14_branch(branch)` over representatives
from `cyclic_branch_automorphism_orbits`. It returns both signs as exact
necessary-condition exclusions or `UNRESOLVED`; screen survival alone is not
a solution. `complete_z14_branch` now completes the representative source
systems by certified linear/quadratic elimination. The complete denominator and original fixed-branch
controls run together in `prototype/jl/cyclic_near_group_invariant_target_test.jl`.
Run that known-minute-scale qualification in a frozen copy, not the development
worktree. No partial matrix or basis is a resume unit.

The existing native constructor checks every source equation and the positive
dimension root, then emits a complete normal-gauge fusion-only proposal:

```sh
"$JULIA_BIN" --startup-file=no --history-file=no --threads=1 \
  --project="$JULIA_VERIFY_PROJECT" \
  prototype/jl/cyclic_near_group_cuntz_category_generate.jl \
  SOURCE-MATH.json COMPLETE-NF.json relative_field
```

The default `relative_field` arithmetic applies to the full source equations;
it uses only the field constructed or exactly reconstructed in that invocation.
`qqbar` selects the alternative exact arithmetic. Both routes emit F from
the same exact normal-gauge formulas, combining unitary phases before reusing
equal amplitude/phase products locally. Neither option is a resume mode or
permission to accept an unchecked category.

</details>

<details>
<summary><strong>Use the Python constructors</strong></summary>

For in-process use, `NearGroupSource.construct_category(source)` takes the five
mathematical fields `group_orders`, `pairing`, `a`, `b`, `c`. It shares source
checks with verification and emits every N/F coordinate through the Cuntz
formula owner. `NearGroupSource.source_data(invariants)` encodes these fields
from native exact values; encoding is not validation. The existing direct
QQBar tuple constructor remains a mathematical control. Ordinary JSON whitespace
and opaque annotations, including diagnostic floats, are inert; mathematical
coefficients must still be exact. No artifact ID, branch name or producer
declaration is required. Historical source artifacts can be projected once
through `evidence.category.source_coordinates`; the constructor does not read
their storage protocol.

For in-process use, `construct_cyclic_near_group_category(invariants)` takes the
exact mathematical tuple directly. `encode_exact_invariant_artifact(invariants;
pairing_parameter=p)` serializes cyclic inputs; explicit noncyclic inputs carry
`group_orders` and their whole pairing instead. No `source_branch`, proposer,
ruleset, ansatz name or blindness declaration is required. Supplied research
annotations are retained but never used to decide mathematical validity;
fresh encoding does not invent authority flags. Encoding alone checks no
source equations: construction or the selected verifier must still check them.

</details>

<details>
<summary><strong>Compile and verify the associators</strong></summary>

For a complete source with already proposed field coordinates, the constructor
accepts the same code-free coordinate format described below:

```sh
"$JULIA_BIN" --startup-file=no --history-file=no --threads=1 \
  --project="$JULIA_VERIFY_PROJECT" \
  prototype/jl/cyclic_near_group_cuntz_category_generate.jl \
  SOURCE-MATH.json COMPLETE-NF.json relative_field \
  --coefficient-coordinates-stdin < SOURCE-COORDINATES.json
```

The public `autotqft.completion.cyclic_near_group.complete` API accepts these
ordinary exact JSON bytes as `coefficient_home_raw`. Every use checks the field embedding,
all actual source/conjugate images and every original source equation before
complete F construction. The constructor writes only the complete candidate
spec and returns its unverified bytes; progress remains on stderr. The ordinary
verifier, not a generation report, binds the source and complete F. Coordinates are
an optional arithmetic proposal, not a cached validation or
partial-state resume. Keep that proposal with local experiment inputs when
measuring or reproducing arithmetic cost.

The `CUNTZ_F_COMPILER` progress denominator is now every emitted nonunit F
coordinate, including zeros. It is derived from N before evaluation; block
observations show the active associator and its dimension. Source residuals,
F generation and serialization have separate complete denominators. None is
an overall category percentage or a proof shortcut. Complete source-theorem
verification instead reports `NEAR_GROUP_COMPLETE_F_BINDING` over the same
full domain. It shares the formulas and checked source-field arithmetic,
without a second expected F table or compiler phase; missing field factors
keep exact QQBar equality, not omitted checks. Older frozen workers keep
their literal operator-replay counts; do not reinterpret their observations
or hot-patch them. Complete qualified category verification remains mandatory.

The independent complete-category entry can then verify and retain exactly
those complete bytes. Use a fresh external root; retain stderr outside it:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.category \
  verify COMPLETE-NF.json FRESH-VERIFICATION-ROOT --scope NF
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.category \
  reopen FRESH-VERIFICATION-ROOT
```

These commands use the independent scalar/matrix operation and record owner. A complete heavy
workload remains a claim-selected run, not an ordinary development-gate command.
For complete N/F/R select `--scope NFR`. Both scopes automatically use the
qualified Python exact domain when eligible; other scalar fields and matrix
input select the native route. Intake errors do not require a native process.
Callers need no research-run record or arithmetic-selection flag. A
backend failure is not a negative category verdict. The retained proof can be
read by the category-input consumer without the original input file or producer;
reopening does not perform another solve, verification or identity calculation.
For a matrix input with an already proposed complete exact coefficient home,
the same `verify` command accepts `--coefficient-coordinates COORDINATES.json`.
The native `CoefficientFields.coefficient_home_coordinates(home;
encode_scalar=Verify.Exact.serialize_qqbar)` exports those arithmetic data;
use an ordinary JSON writer. The Python API accepts their frozen bytes as
`coefficient_coordinates` to `category.verify` or `category_execution.verify_record`.
The coordinate document contains only `fields` and
`values`: base-first monic polynomials and exact roots, then exact scalar/value
coordinate pairs in complete recursive power bases. Rational coordinates are
canonical `p/q` strings. The codec can omit rational input values: the verifier
embeds those canonically and still checks every actual value image. Include
every nonrational F/R value used by the selected operation. Fusion verification's
row-isometry arithmetic also needs F conjugates; conditional R verification
does not need complex conjugates. Its hexagon equations and inverses use only
the F/R field. The document contains no executable code, saved solver state or
validity assertion.

This optional route avoids rediscovering a supplied field and its coordinates;
it does not skip field/embedding, required coefficient-image or category checks.
`COEFFICIENT_HOME_EMBEDDING_REPLAY` reports the existing home constructor's
field check, with start/return/failure observations. Its exact local image map
is reused by consumers of that unchanged field; it is not a persisted proof
cache or a JSON field. A changed matrix presentation reports its own
`MATRIX_COEFFICIENT_FIELD_EMBEDDING` check. Original image and equation counts
remain separate from these field stages.
The category record stores and binds the original coordinate bytes.
Bad arithmetic proposals remain operational nonresults. Reopen uses those retained
bytes without algebra or today's source, as before. Exporting coordinates or
reading an old native log does not produce a category proof.

</details>

<details>
<summary><strong>Check a matrix presentation and its exact proof inputs</strong></summary>

For a matrix presentation with complete exact binary splitting maps, `verify`
also accepts `--splitting-basis SPLITTINGS.json`; the Python argument is
`splitting_basis`. Supply `simple_modules` with each label and positive
integer `vector_space_dimension`, and `fusion_basis` with every channel's
injections in the existing row-expansion convention. These are optional
untrusted proof inputs, not an additional category-spec field or a family
assertion. The verifier checks all binary bases and triple-tree equalities
before replacing explicit pentagon contractions. C1, complete input, rigidity,
F invertibility and both requested hexagons still run. Malformed or false basis
premises fall back to all generic pentagons; a backend failure remains a
nonresult. The original auxiliary bytes stay in the same ordinary proof and
read-only reopening path. This is an explicit method selection, not automatic
construction of a fiber realization or a universal performance guarantee.
For a finite-group graded realization, the same auxiliary object may also
carry `graded_associator`: the multiplication table, zero-based unit and vector
grades, and all exact ambient associator values. These values multiply the
left splitting tree. The verifier additionally checks every group/cocycle
predicate and every nonzero injection's grade, with `GRADING_GROUP` and
`AMBIENT_COCYCLE` progress stages. Do not export projective modules as ordinary
group representations or silently apply the strict-vector-space proof.
See the [mathematical conditions](../../design/multiplicity.md#complete-splitting-basis-certificates)
and [qualification state](../../reports/splitting-basis-pentagon-study-2026-09-21.md).

For complete finite-abelian near-group N/F in the qualified positive-source
normal gauge, select the existing source theorem explicitly:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.category \
  verify COMPLETE-NF.json FRESH-VERIFICATION-ROOT --scope NF \
  --near-group-source SOURCE-MATH.json
```

The Python argument is `near_group_source`. Supply mathematical JSON with
`group_orders`, `pairing`, `a`, `b`, `c`, not an old artifact envelope, family
label or prior verdict. Finite-product indices enumerate the first factor
fastest; vectors and the exact pairing table use the same order.
All source equations, complete input-domain/unit/rigidity checks and every
normal-gauge F coordinate must agree. Invertibility and all pentagons then
follow from the qualified complete-basis theorem. This route does not run the
direct pentagon loop. It retains the actual source in the ordinary proof;
reopening uses the existing reader without executing algebra.
An invalid source or a different valid gauge gives an unbound sufficient proof
(`UNRESOLVED`), not a negative category claim and not an automatic generic
fallback. Malformed or unusable source proposals are operational nonresults,
not a refutation of the supplied category. Actual category input defects retain their usual outcomes; backend
failures remain nonresults. Do not combine this source with `--splitting-basis`.
Optional coefficient coordinates here must cover the source values and required
conjugates; the exact supplied F values are bound directly. A separately
requested R proof still needs its ordinary complete arithmetic inputs and
checks. No R, identity, physical interpretation or novelty follows from N/F.
See the [mathematical scope](../../design/multiplicity.md#complete-near-group-source-proof).

For a supplied mathematical source without a complete presentation yet,
construction and verification consume the same source:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.completion.cyclic_near_group \
  SOURCE-MATH.json COMPLETE-NF.json
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.category \
  verify COMPLETE-NF.json FRESH-VERIFICATION-ROOT --scope NF \
  --near-group-source SOURCE-MATH.json
```

Construction success is not acceptance. The ordinary proof retains its actual
outcome; only a complete positive proof can supply category input. The
constructor defaults to relative-field arithmetic (`--arithmetic qqbar` selects
the qualified alternative) and accepts optional `--coefficient-coordinates PATH`.
Both cyclic and explicit noncyclic finite-abelian sources use the same kernel;
no noncyclic group is reinterpreted as cyclic. Reopen with the ordinary
`evidence.category reopen` command; the category exporter consumes
`FRESH-VERIFICATION-ROOT` directly.

Run heavy cases from a qualified frozen safe copy in tmux under a declared
whole-process budget. The Python verifier launches a native child: a bounded
launcher must account for the whole process group, not leave an orphan after
timing out only the Python parent. The retired Cuntz replay wrapper is not an
alternative entrypoint.

The Z5-only verification, compilation and legacy bundle readers are retired
from current execution. Original Z5 verification/equivalence envelopes reopen
at their preserved producing or qualified pre-cut source; no completed data
is migrated or subjected to current-code resume rules. Use the [construction and verification commands](../categories.md#verify-a-construction-parameter) for a new source, and the public category
reader for ordinary retained complete parent proofs.

</details>

---

[Families of fusion categories](../constructions.md)
