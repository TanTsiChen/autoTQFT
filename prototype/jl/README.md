# Julia exact kernels

This directory contains the live exact closure and claim-scoped mathematics,
independent checks and historical experiments. Julia is a
backend for selected exact propositions; it is not the repository control
plane and it is not scientific authority by language choice.

<details>
<summary><strong>Exact verification and claim-specific checks</strong></summary>

## Live closure

Selected theory entrypoints are
`category_verify.jl`, `tqft_qualification.jl`, `category_compare.jl`,
`scalar_identity_driver.jl`,
`scalar_independent_c6_driver.jl`, `cyclic_near_group_cuntz_category_generate.jl`,
`quantum_group_generate.jl` and `algebraic_products.jl`. The complete
lifecycle set, including shared exact codecs and optional symbolic consumers,
is maintained in `scripts/source_lifecycle_inventory.csv`; this guide does not
duplicate that changing inventory.

For [physical qualification](../../docs/guides/interpretation.md#category-level-topological-qualification),
the [Python evidence reader](../autotqft/evidence/tqft.py) opens the
original proof. [`tqft_qualification.jl`](tqft_qualification.jl) loads the
same presentation. [`TQFTQualification.jl`](src/TQFTQualification.jl)
checks spherical structure, metrics and the mathematical branches.
[`SpinTorus.jl`](src/SpinTorus.jl) handles a separately selected extension.
The [Python decision](../autotqft/verification/qualification.py) keeps
the physical conclusion about the given braiding separate from the
mathematical results. The [classification tests](../autotqft/verification/qualification_test.py)
and [spin tests](../autotqft/verification/spin_test.py) exercise these paths.

`category_verify.jl` takes complete mathematical inputs for NF, NFR or
conditional R-on-NF checks. The Python product owner binds a positive original
NF proof to the conditional R result; the native operation does not mint that
parent authority. Current batches reuse their process and exact N-domain
checks while checking every supplied F/R; unexpected failures remain typed
nonresults. The old receipt/batch/campaign dispatcher is retired.

The verification entry parses complete scalar or matrix coordinates and checks
the declared based-ring, pentagon and hexagon predicates through
`ClosedScalar.jl` or `Verify.jl`. Optional checked witnesses select their
qualified sufficient proof, never omit required premises.
`category_compare.jl` separately performs conditional pair mathematics; its
caller joins complete original parent proofs. `scalar_identity_driver.jl`
computes the exact scalar SP2 identity for the same complete spec, consuming
the canonical N layout prepared by Python. Its refinement profile also performs
complete parent and child checks; use the public Python refinement operation
in the [operating guide](../../docs/INSTALL_AND_OPERATE.md), not a supplied layout.
The drivers, progress helper, and runtime probe expose verdict-inert observations;
they do not change a scientific outcome.

The shared Python closed-object owner also selects the general fusion/braided
and matrix kernel in `Verify.jl`. Both native kernels share `SpecIO.jl` for
exact bytes/values and finite progress; proposal writers no longer require a
solver. This explicit closure does not qualify every legacy refinement in
Verify. The public finite-abelian source consumer joins the near-group
generator's complete output, this shared verifier and Python finite
Corollary-5 identity. The Julia source-orbit implementation remains a selected
qualification reference, not a repeated ordinary identity stage.
The complete near-group constructor uses exact normal-gauge formulas after
source validation, including noncyclic groups and genuine multiplicities.
Literal Cuntz expansion and its paired coefficient transport are retired.
Complete qualified verification remains mandatory: an explicitly selected
source theorem must discharge all premises and bind every supplied F; it is
not constructor authority or a sampled generic pentagon check. Requested R
still needs the complete braiding checks. See the
[matrix proof boundary](../../docs/design/multiplicity.md#complete-near-group-source-proof).

`CyclicNearGroupInvariantTarget.screen_z14_branch` applies the exact necessary
linear/norm screen to both sign strata. It shares the linear/norm computation
with the fixed two-root completion; a surviving sign is still unresolved.
The obsolete Z5 fresh-verifier compilation-replay launcher is removed; its
still-needed source/compilation and full source-to-F kernels remain.

`quantum_group_generate.jl` selects the A1 formula or `src/OddMetaplecticSO5.jl`.
Both modes return the complete `spec@v3` directly, without a separate primary
output protocol. The independent `a1_formula_check.jl LEVEL SPEC.json` rebuilds
the selected root, every formula coordinate, monodromy and twist from the level
and supplied data, then runs the general coherence/classification checks.
The SO(5) kernel materializes only the fixed published `so(5)_2` exact `N/F/R` formulas. Its local
associativity and orthogonality checks guard the table translation; the
ordinary scalar verifier still owns all pentagon and hexagon verdicts. They do
not expose a generic metaplectic solver or campaign.

Python owns input contracts, process invocation, environment scrubbing,
receipts, retention and public reopen under `prototype/autotqft/`, as well as
qualified rational, pointed-phase and common quadratic scalar arithmetic.
Selected public paths require no Julia probe or installation; outside-domain
and explicitly deadline-bounded identities retain the native route. The exact
boundary and its provenance limitations are specified in
[the architecture](../../docs/ARCHITECTURE.md).

## Claim-scoped files

Other Julia sources remain available for their named claims: generic
pentagon solving, R4 experiments, independent matrix assurance, external-source replay,
Z5 near-group compilation/equivalence, A1 milestones, qualification controls,
or producing-revision historical experiments. Claim-scoped does not mean unused
or scientifically replaceable; the lifecycle inventory and actual consumers
determine current responsibilities. Obsolete experiments do not require a
permanent compatibility path in the maintained source.

They are not an alternate current framework. In particular:

- `src/Solve.jl`, `src/Presolve.jl`, and related
  drivers are generic solver research surfaces;
- the remaining claim-scoped cyclic near-group sources implement the bounded Z5/Z14 research route,
  including proposal-only phase/linear-first seed refinement, exact cyclic
  branch-orbit coverage and full invariant replay; current full F construction
  uses the shared normal-gauge formulas, not a second literal compiler;
- frozen A1/release readers validate their own point-in-time propositions; and
- independent replays must remain separate when that separation is part of
  the evidence.

The optional pentagon presolve path builds the common generator body directly
in its sparse monomial representation. It does not first allocate a full
Singular system merely to convert it back to sparse input. Native algebra is
still used when the selected subsequent solve requires it; direct native
solving and independent witness replay remain separate paths. This removes
representation overhead, not the intrinsic cost of general completion. The
bounded control is `julia --project=prototype/jl prototype/jl/pentagon_presolve_test.jl`;
`c4_test.jl` exercises the affected positive and negative certificate consumers.

Adding one of these files to a live source closure requires a proposition-level
review, exact differential, lifecycle update, and focused performance/resource
measurement. Reuse by proximity is not sufficient.

</details>

<details>
<summary><strong>Exact arithmetic and native systems</strong></summary>

## Exact arithmetic and native systems

The pinned project uses Nemo, Hecke, Singular, and JSON. Different calls have
different semantics:

- Nemo/Hecke/FLINT provide exact number-field and algebraic-number operations;
- Singular performs symbolic polynomial and Gröbner-basis computation;
- numerical seeds, when used by a claim-scoped proposer, remain untrusted until
  exactification and exact verification; and
- GAP is a separate optional proposal/materialization tool, not a replacement
  for the exact verifier or a generic F/R solver.

The expensive R4 calls are symbolic, not ordinary numerical linear algebra.
Their basis/queue/degree movement is operational evidence, not a completion
percentage unless a valid denominator is known.

</details>

## Setup

From the repository root:

```sh
julia --project=prototype/jl -e 'using Pkg; Pkg.instantiate()'
```

`Project.toml` and `Manifest.toml` define the reproducible Julia environment.
Machine-local depots, compiled caches, sysimages, and executable paths are not
evidence and must not be committed.

The full environment procedure is in
[Install and operate](../../docs/INSTALL_AND_OPERATE.md).

<details>
<summary><strong>Focused tests</strong></summary>

## Focused execution

Run the active scalar identity controls:

```sh
julia --project=prototype/jl prototype/jl/scalar_identity_test.jl
```

The Python wrappers exercise the live process boundary:

```sh
source .autotqft/env.local
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -B \
  -m autotqft.evidence.finite_symmetry_test
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -B \
  -m autotqft.search.quantum_group_test
```

These complete native controls are not uniformly short; select the affected
workload and check its prior cost before launch. Run claim-scoped drivers only
through the command recorded by their test,
dated report, or task. There is no supported command that interprets every
file in this directory as one test suite.

</details>

<details>
<summary><strong>Performance and source lifecycle</strong></summary>

## Performance and observability

Before optimizing a long exact kernel:

1. freeze the exact subject and expected scientific projection;
2. expose phase entry/return and a meaningful internal counter or state;
3. compare the candidate implementation on the same workload;
4. require exact result/accounting equality; and
5. retain the simpler implementation unless a measured benefit justifies the
   extra boundary.

Known long executions run from frozen safe copies in visible `tmux` sessions.
Progress must originate inside an expensive phase where possible. A watcher
may report liveness and resource movement, but cannot turn an opaque call into
scientific progress.

Resume is local and conservative: only a whole, independently validated work
unit under identical input, source, environment, and runtime bindings may be
reused. Partial Singular state is not persisted, and completed compiler,
verifier, retained-result, or database artifacts are downstream immutable
inputs rather than resume checkpoints.

## Source lifecycle

The authoritative classification is
`../../scripts/source_lifecycle_inventory.csv`. Check it with:

```sh
python3 scripts/source_lifecycle_inventory.py --check
```

Do not delete a claim-scoped Julia source merely because it is not live. First
resolve source-bound artifacts, dynamic includes, exact replays, and any
independence claim. Conversely, do not preserve a predecessor through a new
wrapper after its live owner has been replaced.

</details>
