# Development checks

[Documentation](../README.md) / [Operation index](../INSTALL_AND_OPERATE.md#operation-index)

Choose a focused check for a change or run the development gate. The checks below use the configured Python environment.

**On this page**

- [Git hooks for development](#git-hooks-for-development)
- [Choosing test execution](#choosing-test-execution)
- [Ordinary development](#ordinary-development)
- [Environment and focused checks](#environment-and-focused-checks)
- [Development gate and domain checks](#development-gate-and-domain-checks)
- [Theory reconstruction development checks](#theory-reconstruction-development-checks)

## Git hooks for development

The development hooks are optional for running examples. The installer
changes Git configuration for this repository.

```sh
./scripts/install_githooks.sh
```

## Choosing test execution

These rules apply to theory, numerical and full-chain development, including
the common gate. Choose from the actual complete workload, prior measurements,
available authorized resources and the property being checked, not a module
name, a fixed time cutoff or the mere availability of a cluster.

- Run known-light, bounded unit/regression tests locally in an appropriate
  environment, including small numerical calculations and finite exact checks.
  Numerical imports alone do not require a remote allocation.
- Use authorized remote compute resources for known-heavy, growing or materially
  uncertain computation. A small input or a "focused" label does not make an
  opaque algebra stage cheap. Reuse the existing workload history instead of
  adding a mandatory pilot before every test.
- Checks of a remote runtime, scheduler, hardware or original remote data run
  where that property can actually be tested, even when small. A local pass does
  not qualify the remote environment; mock controls do not qualify native PBS.

Reuse a suitable environment and preserve exact arithmetic, double precision
and applicable native-runtime qualification. If local dependencies are missing,
report that setup gap and select an appropriate existing environment; do not
silently mutate another session's setup. Keep inference credentials local and
original remote scientific arrays at their scientific workspace.

Execution location and allocation size are separate decisions. Do not inherit a
whole-host reservation merely because a test belongs to theory or numerical
code. Remote research retains its owner's isolation policy, site grants and
shared submission boundary; this local-test rule grants no login-node compute
access. Do not silently reroute an accepted or explicitly remote-qualified job
after a wait or failure. No additional scheduler, classifier, approval queue or
per-test qualification framework is needed.

## Ordinary development

For routine development see the [common gate and domain checks](#development-gate-and-domain-checks).
The following guides cover common scientific tasks.

- [Check supplied data](categories.md#verify-a-complete-presentation) or [verify a construction](categories.md#verify-a-construction-parameter).
- [Check extra properties](categories.md#optional-category-properties), [interpret a braiding](interpretation.md#category-level-topological-qualification)
  or [select a spin extension](interpretation.md#spin-sectors-for-a-selected-extension).
- [Compare matrix presentations](equivalence.md#compare-matrix-presentations), [compare scalar presentations](equivalence.md#compare-scalar-presentations)
  or [partition a selected set](equivalence/partition.md#partition-a-finite-selection).
- [Inspect external sources](category-records/comparisons.md#external-source-comparisons) and [AnyonWiki inputs](category-records/queries.md#check-anyonwiki-source-records).

## Environment and focused checks

Load the environment and active Python package:

```sh
source .autotqft/env.local
export PYTHONPATH=prototype
```

Run focused tests for the proposition changed. For numerical development,
apply the [test-selection and autonomous-acceptance boundary](../design/first-round-numerical-protocol.md#numerical-test-selection-and-autonomous-acceptance):
local correctness, actual integration and independent research decisions need
different evidence. Record why a complete autonomous episode is needed or why
existing evidence remains applicable; elapsed time alone does not decide this.
Select affected checks from the following; the presented-input suite exercises
the current independent-proof CLI, while the finite-symmetry evidence suite
qualifies needed original archive reads with disposable fixtures:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.backends.julia_process_test
AUTOTQFT_TEST_NATIVE_OBJECT_VERIFY=1 "$AUTOTQFT_PYTHON" -B -m unittest autotqft.search.presented_test
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.finite_symmetry_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.quantum_group_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.braided_ty_v4_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.braided_ty_e3_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_quadratic_test
"$AUTOTQFT_PYTHON" -B -m autotqft.backends.proposal_test
```

The quantum-group control covers all four complete A1 members, independent
formula/twist/category checks, original SP2/L0/cross-path joins, the beyond-window
generation and source-firewall controls, and complete SO(5)₂ validation.
It has measured multi-minute native work: use a frozen persistent copy for a
new full run. Historical S1 manifest/origin replay uses its producing source,
not a duplicate current generator or a reminted completed result. The separate
obsolete A1 direct-return archive protocol is retained in source `71f03746`;
current public A1 results use the ordinary finite-symmetry reader.

The existing finite-symmetry worker also accepts `s3-cyclic-twisted-double`
with `parameters: [{cyclic_cocycle: 1}]`, and `a4-cyclic-twisted-double` with
power 1 or 2. Use `slots: 1` and then the same `validate` verb with the returned
candidate id. Proposal only binds the parameter; validation constructs complete
N/F/R and runs the ordinary exact checker. A4 has rank 14 and multiplicity two:
use the frozen-source/tmux rule for full validations, based on its measured
multi-minute cost. The original untwisted S3/A4 domains still take `{}`.
These are selected cyclic inflations, not arbitrary H3 or general gauging.
Projective modules are not exported as ordinary representation certificates.
An unresolved identity does not erase a complete positive category result.

TY callers use `autotqft.search.braided_ty.V4` or `.E3` directly. The V4
control also checks the complete C4 fusion construction and a wrong-inverse
negative. `autotqft.completion.tambara_yamagami.cyclic_four_fusion(p, sign)`
accepts `p=1,3` and `sign=-1,1` and returns an unverified complete scalar
N/F with empty R. Send its exact bytes through
`backends.category_execution.verify_record(raw, braided=False)`;
do not pass its N/F proof off as N/F/R.
The current braided public proposer is unchanged.

## Development gate and domain checks

Check that the inventory agrees with the source tree.

```sh
"$AUTOTQFT_PYTHON" -B scripts/source_lifecycle_inventory.py --check
```

The ordinary pre-push gate includes the existing based-ring SAT comparison.
Its development environment therefore needs the selected SAT Python extras,
even when ordinary category construction does not use SAT:

```sh
"$AUTOTQFT_PYTHON" -m pip install -r requirements-sat-evidence.txt
```

This does not install or qualify the separate external LRAT producer/checker.
The installation-checker's unit test is hermetic about optional packages;
an actual SAT capability check still rejects absent or wrong-version packages.
The ordinary pre-push proposition is:

```sh
./scripts/prepush_suites.sh
```

It runs the bounded common checks at the checked tree, including small real
complete-category, lattice-algebra and finite-matrix controls. It does not run
constructor families, enumeration corpora or the native theory battery and
needs no configured Julia runtime. It does not qualify all domain behavior or
mint a scientific milestone. Affected G2--G6 checks remain required for their
declared changed or released proposition.

Select theory, full-chain and numerical scopes independently or combine them:

```sh
./scripts/prepush_suites.sh --theory
./scripts/prepush_suites.sh --fullchain
./scripts/prepush_suites.sh --numerical
./scripts/prepush_suites.sh --common --fullchain --numerical
./scripts/prepush_suites.sh --theory-regressions
```

An explicit domain option does not implicitly run common or another domain.
Repeated/overlapping options do not repeat shared checks. `--theory` preserves
the former gate's exact mathematical battery and named Worker/method controls;
it can be slow and requires the configured Julia runtime/project.
`--theory-regressions` replaces the named Worker/method selection with their
complete modules, without adding unrelated domains. These are not every
theory campaign or full release qualification. Full-chain and numerical scopes
retain the former gate's shared consumer/host and small ED/evidence controls,
respectively; native MPS and further method tests remain affected-operation
checks. A scope pass never substitutes for those additional responsibilities.

The existing focused interface remains available after loading the environment:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest -v autotqft.dshworker_test \
  autotqft.search.programs.method_development_test
```

The same unittest interface accepts a class or individual test ID. Choose
additional mathematical, numerical and real CLI/DSH controls from the changed
proposition and consumers under the
[selection rules](../REPOSITORY_GOVERNANCE.md#gate-applicability-contract).
Do not infer full theory or agent qualification from a common-gate pass.
The numerical job-lifetime controls use `tmux` and the shared resource-observation
dependency `psutil`, now pinned in `requirements.txt`. They do not require
the optional PETSc/SLEPc or TeNPy methods. The separate
[DSH integration suite](../../integrations/dsh/docs/checks.md#checks) also
resumes a real matrix-free calculation and needs PETSc/SLEPc for that case.

## Theory reconstruction development checks

These are development checks, not a research launcher or a new runtime harness.
Follow the [successor construction procedure](../design/theory-development-execution-plan.md#construction-procedure-for-the-successor);
the semantic acceptance contract owns the checks' meaning and limits. These
preservation commands exercise the preceding paths, not whole-successor acceptance.
From the selected checkout and qualified local environment, run the preserved
scientific controls:

```sh
source .autotqft/env.local
export PYTHONPATH=prototype
"$AUTOTQFT_PYTHON" -B -m unittest -v \
  solver_verifier_object_executor_test.ReconstructionScientificControls
"$AUTOTQFT_PYTHON" -B -m unittest -v \
  solver_verifier_object_executor_test.ReconstructionNativeControls
```

The native selection checks real matrix NF/NFR, cold reads, nameless scalar
completion and independent replay. It requires the
qualified Julia environment; absence is a failed qualification, not a skip.
Use the existing frozen-source policy if extending this to a known-long case.
Disposable test outputs use temporary directories and are cleaned by the tests.

For quick reconstruction-boundary checks, select the existing direct, report-only
and generated-method controls. They require no new launcher or constructor family:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest -v \
  autotqft.completion.scalar_test.ScalarCompletionBoundaryTest \
  autotqft.verification.category_test.CategoryCoreTest.test_fresh_producer_and_cold_reader_without_old_control \
  autotqft.search.programs.method_development_test.MethodDevelopmentLoopTest.test_bounded_research_report_without_category_carrier \
  autotqft.search.programs.method_development_test.MethodDevelopmentLoopTest.test_general_scalar_profile_uses_existing_terminal \
  autotqft.search.programs.method_development_test.MethodDevelopmentLoopTest.test_controlled_failure_and_successful_revision \
  autotqft.search.programs.method_development_test.MethodDevelopmentLoopTest.test_authorized_untrusted_reuse_without_hashes_or_proof_reopening
```

These scripted controls check freedom from compulsory completion and separate
research products, not model effectiveness, high-rank qualification or a full
release gate. When callers change, update guards to intercept the actual
forbidden operation and assert no call occurred; an unused legacy mock proves
nothing about the current path.

The optional scalar tool has a separate actual-native boundary control. It
requires the configured Julia environment, completes raw N-to-F-to-R, retains
complete original category proofs and reads them without running mathematics
again. It excludes the old proof/research owners throughout. This is a bounded
known-case tool-integration check, not generic completion or coverage:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest -v \
  autotqft.completion.scalar_test.ScalarCompletionNativeBoundaryTest
```

The independent mathematical/product module also has broader qualification.
Its full native selection includes known many-minute high-rank/reduction cases;
use the existing immutable-source and visible-monitoring policy for that run,
not for every quick boundary check:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest -v autotqft.verification.category_test
```

Its direct Python operation is `autotqft.verification.category.verify(raw,
braided=...)`. It accepts complete exact bytes; `braided=False` means NF with
empty R, while `True` means NFR. Supply ordinary UTF-8 JSON; a canonical-identity
encoder is not required. Duplicate keys, floating mathematical numbers and
invalid coordinates are rejected, but descriptive Unicode need not be normalized.
Mathematical labels remain distinct strings, not silently normalized aliases.
The returned `CategoryCheck` contains scope,
checks and runtime observations, not a retained product. Optional `fusion_input`
supplies NF bytes for a conditional **R-on-NF** result: that result does not prove
the supplied NF. The direct call does not package Python source. Its deadline
bounds native execution; ordinary in-process Python mathematics is synchronous.
Python exact zero decisions use SymPy and do not select Sage from the host's
installed packages. Separate algebraic research may explicitly call
`exact_algebraic.zero_status(value, backend="sage")`; an unavailable selected
backend returns `unknown`, without numerical or implicit SymPy fallback. Its
full substrate qualification is explicitly selected with
`"$AUTOTQFT_PYTHON" -B prototype/numberfield_test.py --full-composita --zero-backend sage` in a suitable
environment. That is not a Sage category-verifier qualification.

For complete matrix inputs, both `verify` and `verify_record` accept optional
original-byte arguments `splitting_basis` and `coefficient_coordinates`. The
former supplies complete binary bases checked against every required triple
change of basis; absent/false premises retain the full generic pentagon route.
It cannot replace either hexagon. The latter supplies a field tower and exact
coordinates, whose embeddings and every used image are checked by the existing
arithmetic owner. An unusable coordinate proposal is unresolved, not category
refutation. A field covering only F may still require ordinary field construction
for R. These are mathematical inputs, not saved solver state or permission to
skip checks. Conditional R may use coefficient coordinates, but does not accept
an unused fusion splitting witness; that witness belongs to its proved NF parent.

For a retained product use `autotqft.backends.category_execution.verify_record`
with the same raw bytes and braided scope. Its optional `fusion_parent` must be
a complete positive NF `CategoryRecord`. It freezes and executes the selected
source once, binds the complete parent before checking R, and returns the record.
Its deadline covers the entire process, including input algebra and nested native
execution. Failure of the outer proof process/source preparation raises an
operational exception, not a mathematical rejection. A contained native process
failure instead produces an UNRESOLVED check with its selected source preserved.
A caught R-stage failure retains a completed NF check. An abnormal native exit
without a usable result supplies neither an observed runtime nor completed
predicates inferred from progress. This is not partial-state recovery; whole NF
parent records remain the conservative reuse boundary. Source snapshots and inputs are disposable staging; they
are removed on success or failure. This explicit entry has process-startup cost;
do not use it as a wrapper around an already completed direct check.

`category_record.retain` and `category_record.reopen` in `autotqft.evidence`
write/read one original record, including negative and operational outcomes.
Saving publishes complete bytes without overwriting existing evidence or rerunning
math. Opening checks the original binding; subsequent property access reuses that
checked record. `record.sources` exposes original source bytes; unchanged child
source is resolved from its full retained parent. `record.witnesses` returns the
original auxiliary bytes supplied to this operation; it does not assert that
each proposed witness succeeded. Parent-only witnesses remain in the original
parent record. Only `outcome == "PROVED"`
establishes the record's declared NF/NFR validity. Identity, ribbon, modularity
and physical qualification remain separate. Reopening needs no producer/backend.
Diagnostic strings survive JSON escaping unchanged, including non-normalized
Unicode and filesystem surrogate escapes. They cannot gate the mathematics or
prevent recording an operational nonresult. The product's evidence binding is
separate from the unchanged canonical-identity protocol.

For a complete matrix near-group proposal, the same `verify`/`verify_record`
operations accept `near_group_source` as original JSON bytes containing
`group_orders`, `pairing`, `a`, `b`, `c`. Group factors are integers at least two;
the empty list is the trivial group. Finite-product coordinates enumerate the
first factor fastest; the full pairing rows and both vectors use that ordering.
Coefficients use the existing exact-number encoding. No artifact ID, family
metadata, source-question declaration or canonical JSON formatting is required.
Additional annotations are ignored as mathematical premises, not checked for
producer identity or authority; their original bytes are retained.
The selected positive-dimension G+|G| theorem determines dimension and
multiplicity. Optional `coefficient_coordinates` proposes arithmetic only.

The checker verifies the source equations, faithful coefficient images and all
supplied normal-gauge N/F coordinates. A false/malformed source or different F
gauge is UNRESOLVED, not a refutation; this route does not silently fall back to
generic pentagons. Invalid or missing category coordinates keep their ordinary
typed outcomes. R must still pass its own predicates. Do not supply both a
splitting basis and a near-group source, or resupply a fusion witness for an
R-on-NF call. The complete parent already retains its original witness.
Historical source envelopes must be reduced to their mathematical input at a
one-time data selection boundary, not interpreted by this new core. This does
not modify original completed records or turn source data alone into a category.

This mathematical operation needs no agent launcher. The source-theorem path,
declared high-multiplicity qualification, research/public consumers and runtime
reuse are transferred and published in the concluded #157 theory unit.
The focused suite also includes complete generic and splitting
verification of D(A4), rank 14/max 2; its measured cost applies only to that fixed
input and environment. Keep the existing original-record readers for their
recorded data, without using their executor as this operation's implementation.

Run the target semantic probes separately:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest -v \
  solver_verifier_object_executor_test.ReconstructionBoundaryTest
"$AUTOTQFT_PYTHON" -B -m unittest -v \
  solver_verifier_object_executor_test.ReconstructionProductBoundaryTest
```

The product-boundary selection also requires the qualified native environment.
It checks scalar and genuine-multiplicity complete parent-bound proofs through
retention, cold reads and actual inventory/selection/task/Worker consumers,
including refusals after parent evidence is missing or changed. This is local
consumer qualification, not independent full-chain receiving.

A nonzero exit exposes an unmet reconstruction obligation; retain
that exit and its reasons. Do not use `expectedFailure`, skips, invented input
metadata or a compatibility wrapper to report success. These probes are not
silently added to the ordinary pre-push gate or the file's historical `main()`
qualification. Accepting an affected successor boundary requires them to pass
through the actual new owner, plus the additional scientific/consumer checks
named in the contract. Tests' present call wiring does not prescribe successor
APIs. Current results belong in Status and the work-unit record, not this guide.

The present classes do not cover every residual found by the
[execution-inheritance audit](../reports/theory-p1r-owner-handoff-2026-09-30.md#execution-inheritance-audit-and-construction-correction--2026-10-05).
When implementing the successor, extend the existing tests for strict-unit
encoding, ambient-policy independence, actual backend/source selection and
public N-input normalization, alongside their adverse controls. Do not label
the prior ad-hoc reproductions as maintained regression coverage. Inspect the
actual selected path as well: copied policy can survive both import isolation
and the listed passing tests. No new runner or per-edit gate is needed.
