# Install and operate autoTQFT

This document owns the supported local environment and operating rules. It
does not enumerate every historical experiment in `prototype/`; a
claim-scoped command belongs with its test, task, or dated report.

autoTQFT is research software. Environment success proves that dependencies
run; it grants no scientific, release, database, or product authority.

The [theory reconstruction study](design/theory-development-execution-plan.md#framework-mainline-reconstruction-study)
uses focused checks in the existing test entry points, not a new test runner.
Current commands describe implemented behavior, not interfaces that a replacement
must preserve. Do not infer new commands, permissions, data conversion or
mandatory reruns from the target architecture. Each cutover updates affected
commands with its qualification.

## Supported layout

Use one primary Git worktree for core development and an external data root:

```text
parent/
  autoTQFT/       primary development worktree
  data/           generated work and retained local data
```

`AUTOTQFT_DATA`, `AUTOTQFT_WORK`, and the Julia depot must be outside the Git
checkout. Heavy computations use additional frozen safe copies and fresh
external output roots; they never write run artifacts into the repository.

## Prerequisites

The current checked environment expects:

- Git;
- CPython 3.12;
- Julia matching `prototype/jl/Manifest.toml`; and
- the exact Python packages in `requirements.txt`.

The Python integer-kernel producer uses python-flint. Its complete certificate
checker explicitly selects sparse Gauss-Jordan, so installing this dependency
does not turn the checker into a second call to the native HNF algorithm.
Based-ring identity uses igraph/BLISS for exact coloured-tensor graph
automorphisms and SymPy for permutation-group operations. Both are ordinary
Python requirements, not a new service; N-only identity does not enumerate the
whole group. Complete F/R context still supplies every action. An unavailable
identity dependency cannot refute an otherwise complete verified category.
Qualify dependency changes in an isolated environment before selecting it in
this worktree's ignored local configuration; do not mutate another session's
environment or completed scientific data.

GAP, PARI/GP, LRAT tools, Lean, and a Julia sysimage are optional and
claim-scoped. Their absence is an unavailable capability, not a mathematical
failure.

## First installation

From the repository root, create the local Python environment:

```sh
python3.12 -m venv .autotqft/venv
.autotqft/venv/bin/python -m pip install -r requirements.txt
cp .autotqft/env.local.example .autotqft/env.local
```

Review `.autotqft/env.local`. It is ignored machine-local configuration; do
not commit it. The template selects this checkout's `prototype` package through
`PYTHONPATH`, so the documented `python -m autotqft...` commands need no editable
installation. If reusing an older local copy, add
`export PYTHONPATH="${AUTOTQFT_REPO_ROOT}/prototype"` to that ignored file.
Then initialize external storage and the Julia environment:

```sh
source .autotqft/env.local
mkdir -p "$AUTOTQFT_DATA" "$AUTOTQFT_WORK" "$JULIA_DEPOT_PATH"
mkdir -p "$AUTOTQFT_WORK/sysimages"
"$JULIA_BIN" --project="$JULIA_VERIFY_PROJECT" \
  -e 'using Pkg; Pkg.instantiate()'
```

Install the repository-owned local Git hooks once:

```sh
./scripts/install_githooks.sh
```

Check the environment:

```sh
"$AUTOTQFT_PYTHON" scripts/check_environment.py core
"$AUTOTQFT_PYTHON" scripts/check_environment.py theory
```

The theory check runs the pinned exact Julia stack and may take materially
longer than the core check.

### Theory environment setup

Theory owns its Python dependencies, exact Julia runtime/project/depot and
mathematical verification controls. Use the pinned Python requirements and the
Julia manifest described above in a theory-selected environment. A numerical
ED/DMRG installation is not a prerequisite or a substitute for this setup.
Install dependencies into the selected interpreter's environment: exact
verification replaces `PYTHONPATH` in its child with frozen scientific source,
so dependencies supplied only through a parent-process overlay are insufficient.

For remote execution, stage the required source and original mathematical
inputs and select this environment in the ordinary
[PBS command](../prototype/autotqft/execution/PBS.md). Supply Julia settings and
thread counts per job. Qualify the actual compute-side complete N/F and N/F/R
paths, counterexamples, unavailable-runtime behavior and retained-proof reads
for the intended mathematical scope. A scalar control alone does not qualify
multiplicity data; missing runtime support is an operational nonresult.
Theory instructions and receiving evidence remain separate from numerical
runtime/BLAS qualification. Keep concrete deployment settings private.
Reuse the qualified runtime for routine jobs. Repeat the affected environment
controls when setup changes or execution evidence contradicts that qualification,
not for every submission. Each new mathematical claim still requires its own
scientific verification.

For the operator's one-theory-task-per-physical-host requirement, qualify that
outcome rather than requiring one PBS placement flag. An ordinary reservation
of the host's complete schedulable resources, including a shared consumable
resource that covers all of its CPU pools, can prevent another admitted task
from starting. Native exclusive placement is an alternative when supported,
not a mathematical prerequisite. Check the site's actual resource accounting
and test that a harmless competing command waits and starts after release.
All our theory and numerical submissions must respect the same accounting;
this does not control processes launched outside PBS. Use schedulable capacity
with system headroom, not physical nameplate memory. Record the reservation
allowance separately from predicted demand, observed use and actual thread
selection; reserving capacity does not require consuming it. Keep site values
and pool selections in private deployment instructions, not the verifier.
The [theory-site control](reports/theory-cluster-receiving-2026-10-11.md#ordinary-whole-resource-reservation--2026-10-14)
qualifies this ordinary reservation across both existing CPU pools. It does
not establish an OS memory cap: record observed cgroup/address-space limits
and any untested scheduler over-limit behavior separately from admission.
Do not replace an unnecessary placement-flag dependency with a blanket wait
for new site administration before bounded scientific controls can proceed.
The [bounded complete native control](reports/theory-cluster-receiving-2026-10-11.md#bounded-native-progress-and-memory-qualification--2026-10-14)
also qualifies actual current-source verification, internal progress,
process-tree RSS observations and cold proof reading under that allocation.
Reuse these deployment controls unless the relevant setup changes. A new
command still needs its own workload/occupancy assessment; a small successful
proof is not a general memory estimate or a requirement to rerun a pilot for
every larger input. Runtime thread capacity is not phase concurrency: the
qualified arithmetic may require a serial phase, as its progress records show.

When handing an existing theory campaign a remote execution option, provide the
private profile/environment locator, the received command adapter, and the
specific access and resource authority to that caller. Documentation elsewhere
in the repository does not establish that the running agent received it. Keep
the short-lived submission controller's source separate from the frozen
scientific source; selecting a repaired PBS adapter must not silently change
the verifier or inherit a numerical environment. Confirm the actual caller can
read its permitted configuration and inspect the assigned destination, without
launching science or repeating completed mathematical qualification merely to
acknowledge access. Ordinary authorized SSH/PBS callers do not depend on the
separate confined research-host adapter's remote exposure. Conversely, neither
a readable profile nor a free scheduler listing proves heavy-job placement,
physical occupancy or effective memory limits. Keep any unresolved resource
decision specific to the affected command, not a blanket pause on research.

### Numerical environment setup

Numerical research owns its ED/DMRG interpreters, native solvers, math-library
linkage, per-command threading and scientific controls. A remote
[PBS command](../prototype/autotqft/execution/PBS.md) selects that qualified
environment explicitly; it does not load theory's Julia or verifier settings.
Models and physical conditions, retained states and their numerical readers keep
their existing interfaces. No category target or new scientific result format
is introduced by selecting a remote execution destination.

#### Reuse and binary installation before compilation

The default is to reuse a suitable installed environment. If a change is needed,
prefer a maintained binary distribution that supplies a compatible Python,
NumPy, SciPy and native math stack together, such as a suitable Conda/Anaconda
environment. Source compilation is a fallback for an identified missing build
or capability, not the first response to a missing command or an unexpected
BLAS backend.

1. Inspect the compute platform, site instructions, shared software, environment
   modules and existing Conda prefixes. `conda env list` describes environments
   known to that installation; it is not a complete inventory of site software.
   Check package/build metadata before creating another environment.
2. Distinguish an unloaded environment from an absent installation. A compiler
   missing from `PATH` does not show that it is uninstalled. Inspect the site's
   initialization script/module and compiler installation; for example, Intel
   Fortran may be available as `ifx` even when `ifort` is absent. Load the selected
   environment in the job rather than modifying global shell configuration.
3. If the installed versions do not meet the scientific code's requirements,
   use the existing package manager to inspect a binary installation plan in a
   new prefix. Select the math backend as part of that plan. Do not overwrite
   an active environment, silently replace Conda's math stack with pip wheels,
   or change numerical algorithms to accommodate an unsuitable old package.
   A separately qualified dependency update is preferable to rebuilding solely
   to preserve incidental versions from an earlier experiment; record the new
   resolved versions and do not claim the original environment is unchanged.
4. Compile only the component for which the available binaries lack a required
   feature or compatible build. Record that concrete gap, the source version,
   build options and resulting libraries. Check the upstream build instructions
   and the already installed compiler/runtime before installing another toolchain.

For compatible compute nodes with a shared software filesystem, install once
in a shared prefix and reuse it. Different jobs and agent sessions do not need
separate package installations. Node-local working directories hold scratch,
wavefunctions and MPS data; they are not a reason to replicate environments.
Separate environments are justified by actual OS/architecture/ABI or dependency
differences, not by the number of nodes. Keep package installation and scientific
computation off login nodes where the site requires compute allocations.

After qualification, retain the resolved package/build list, actual library
observations and the command needed to select the environment. Reuse this record;
do not rebuild or rerun the full qualification for every job. Concrete prefixes,
hosts, accounts and activation paths belong in private deployment configuration.
See Conda's [environment management](https://docs.conda.io/projects/conda/en/stable/user-guide/tasks/manage-environments.html)
for prefix selection and exports. This is an installation workflow, not a new
runtime controller or scientific admission gate.

#### Native runtime qualification

The person or agent creating or changing a numerical environment owns its
runtime configuration and verification. A **qualified numerical environment**
means that the selected package builds, actual native math libraries and
numerical controls have been checked for the intended compute host. Successful
imports, matching package versions or correct small numerical results alone do
not establish that the intended backend and thread configuration are in use.
The core installation checker does not perform this native-runtime qualification.

Select the backend for the **actual compute host**, independently of the
agent/submission host. CPU vendor and OS matter; `x86_64` alone does not identify
Intel hardware.

| Compute platform | Deployment choice | Per-job library settings |
| --- | --- | --- |
| Intel CPU on an OS supported by the selected MKL release | MKL-backed BLAS/LAPACK | `MKL_NUM_THREADS`, `OMP_NUM_THREADS` |
| Apple Silicon/macOS | Qualified native Accelerate build | `VECLIB_MAXIMUM_THREADS` |
| Other platforms | A supported, maintained native backend qualified with the numerical operations | Corresponding library settings; for example, `OPENBLAS_NUM_THREADS` for OpenBLAS |

Use compatible package builds, following the upstream
[NumPy](https://numpy.org/doc/stable/building/blas_lapack.html) and
[SciPy](https://docs.scipy.org/doc/scipy/building/blas_lapack.html) instructions
where a build is needed. Installing MKL, setting `MKL_NUM_THREADS`, or adding a
library search path does not convert a package linked to another backend.
Keep the BLAS integer ABI compatible with downstream extensions such as TeNPy;
integer ABI is distinct from floating-point precision.

Check `numpy.show_config()`, `scipy.show_config()` and the actual native
libraries used by TeNPy and the selected eigensolver in the intended execution
environment. Confirm applicable thread settings before numerical imports, and
retain the observations with the selected ED/DMRG numerical controls. Resolve
backend/configuration mismatches before describing the environment as qualified.
`threadpoolctl` supplies observations for supported runtimes; an empty result
does not establish absent BLAS or serial execution, in particular for Accelerate.
Thread configuration is distinct from an enforced job-wide CPU limit; see the
[execution semantics](../prototype/autotqft/execution/README.md#cpu-and-thread-semantics).

Research agents normally reuse the supplied qualified environment. Revisit its
configuration when changing dependencies or investigating contrary execution
evidence; do not reinstall or repeat qualification for each experiment. C starts
the selected command and sets its per-job thread environment; it neither selects
nor qualifies the math library. Qualify replacements separately before using
them for new commands, preserving environments used by active jobs. Keep concrete
host settings and environment paths in ignored local configuration.

## Mathematical construction research

Theory-category research can call the mathematical tools directly or use the
existing [DSH method-development surface](#generated-category-method-research).
DSH is an optional host, not a prerequisite for construction, verification or
reading a result; the separate lattice research role is not the theory entry.
Check the [advertised first-release scope](ROADMAP.md#first-matrix-research-release)
and [current qualification](../STATUS.md) before interpreting a successful
command: a scalar test does not qualify matrix research, and a local proof or
report does not establish identity, downstream acceptance or publication.
Use launch-declared resources and existing output readers; do not bypass
confinement to export an undeclared research result.

Use the existing [lattice proposer session](#lattice-proposer-session) for
short confined calculations, `algebra_expand`, `algebra_check`, `algebra_solve`
and retained construction programs. A separate `proposal-check` session can
receive a selected mathematical question and its exact source/data references.
Original binary references use `.bin` carriers and retain their bytes; read
arrays in a confined calculation, with the format and decoding assumptions
explicit. See the [research design](design/symbolic-study.md).

The dedicated `symbolic-study` launcher and fixed-field producer are retired.
Completed archives remain readable without that runtime:

```python
from autotqft.realization.symbolic_evidence import reopen_run, lattice_research_resources

ledger, resources = reopen_run(original_run)
references = lattice_research_resources(original_run, proposal_run=proposal_run,
    revision=revision, category_root=category_root)
```

The receiving index binds original requests, implementations, results and
context, and audits known scope defects. It does not convert historical pass
labels into current mathematical qualification. Use these selected references
with the existing lattice feedback preparation boundary. No numerical input
is enlarged implicitly.

Focused affected controls:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest autotqft.realization.symbolic_evidence_test \
  autotqft.backends.operator_algebra_test autotqft.realization.lattice_program_test
"$AUTOTQFT_PYTHON" -B -m unittest autotqft.realization.pauli_count_test
```

The numerical counter retains its Python default and explicit
`pauli_backend="julia"` qualification option. That option needs the configured
confined Julia runtime and uses the retained signed Pauli kernel directly;
it does not depend on a symbolic agent or restore the retired research scope.
A selected native failure remains unavailable evidence with no silent fallback.

## Environment profiles

`scripts/check_environment.py` accepts five explicit profiles:

| Profile | Checks |
|---|---|
| `core` | Python version/pins, Git root, external storage |
| `theory` | core plus Julia project/runtime/exact gate |
| `production` | theory plus absence of external-source variables |
| `external` | theory plus all configured pinned external snapshots |
| `formal` | core plus the pinned Lean build |

Source `.autotqft/env.local` for ordinary and blind work. That file clears
external-source variables. Enable external validation only through a separate
machine-local environment whose inputs match `sources/manifest.json`; see
[the source guide](../sources/README.md).
The `external` profile checks recorded snapshot bytes and separately replays
the Kac validation-derived artifact. It does not regenerate source universes
or require the current implementation to equal a historical producer hash.
Full source accounting and independent exact comparisons are scientific work
units, not implicit environment setup.

For a bounded scientific regression without all-source qualification, use the
[targeted FP comparison](../sources/README.md#targeted-fp-scientific-comparison)
with an explicitly checked AnyonWiki snapshot. This does not require the Kac
runtime or a complete external-union campaign. Keep that environment separate
from source-blind search.

Optional tool variables are documented in `.autotqft/env.local.example`:

- `GAP_BIN`
- `PARI_GP_BIN`
- `AUTOTQFT_CADICAL_LRAT_PRODUCER_BIN`
- `AUTOTQFT_LRAT_REFERENCE_CHECKER_BIN`

Never convert a missing optional executable, timeout, or resource exit into a
negative category or source verdict.

The closed three-group GAP trial replays at the preserved qualification source
named in the [control-owner report](reports/theory-control-owner-contraction-2026-09-11.md).
From that checkout, its historical
`prototype/gap_rep_character_fusion_trial_candidate_test.py RETAINED_TRIAL.json`
checks the complete character/full-N record without GAP or a new producer.
This is not a command in the current checkout and never rewrites the record.
Current complete representation-category construction uses the shared Python
owner. For example, after loading the local environment, write a **fresh**
untrusted output outside the checkout:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.completion.representations dicyclic OUTPUT.json --parameter 5
"$AUTOTQFT_PYTHON" -B -m autotqft.completion.representations affine OUTPUT.json --parameter 5
"$AUTOTQFT_PYTHON" -B -m autotqft.completion.representations a4 OUTPUT.json
```

Use a distinct new output for each command. `dihedral` also accepts an integer
parameter; `--name` changes only descriptive metadata. Each result still needs
the ordinary closed-object verifier and applicable identity owner. Construction
does not invoke a verifier or admit a category. Full native verification and
known-minute-scale regression run from a fixed copy with the configured Julia
runtime; broader parameter costs require their own preflight. The consolidated
native consumer is `prototype/jl/finite_group_matrix_rep_category_test.jl`,
including the original scalar and matrix equations, negatives and progress
controls. The old native producer and thin generation/replay commands are
retired; their completed records and producing sources remain unchanged.
No replacement GAP exporter is added, and A4 matrix identity remains separate.

The same Python owner exposes `quantum_double(group="S3", cyclic_cocycle=1)`
and `quantum_double(group="A4", cyclic_cocycle=p)` for `p` equal to 1 or 2.
These are selected cyclic-quotient twists, not arbitrary cocycles or gauging.
The default zero parameter preserves untwisted outputs. Nonzero values refuse
the ordinary `with_construction_data` and `orthonormal` exports: projective
actions and a nontrivial ambient associator need their own compatible data.
Pass the complete returned spec to `evidence.category verify` with
`--scope NFR`; no proposal parameter or runtime-family
choice is needed. The qualified rank-14
cases take about 15 seconds to construct and 102--114 seconds to verify/retain,
before actual receiving. Reuse their recorded qualification; new scientific
work uses a fixed source, fresh output and meaningful internal progress.

The scoped `gauging` program is a different, parent-bound operation. Use its
`list_retained` verb to select a complete original-gauge D(A4) with cyclic
cocycle power zero (untwisted) or the selected power one, then:

```json
{"parent_id":"<retained result or receipt id>","section":[0,1,3,2]}
```

For the original power-one parent, add `"cyclic_cocycle":1`; omission selects
power zero. The parameter must match the complete retained parent tables, not
only its fusion rules or display name. Other powers are not supported.

Pass that object to `gauging.propose` and the returned `candidate_record_id`
to `gauging.validate`. Optional `slots` is exactly 1. The section must be a
transposition on 0,1,2,3; conjugation supplies the action. Other parent gauges,
arbitrary actions and cocycles remain unsupported. Validation binds every
parent coordinate, constructs crossed/equivariant module lineage and complete
rank-21/multiplicity-two N/F/R, then uses the ordinary exact proof/retention
path. It is known-long work: use frozen source and a fresh durable run root.
The existing matrix splitting basis supplies a checked mathematical reduction,
not verifier authority. Power one uses projective graded modules and an
explicit associator; its graded splitting basis is not ordinary group
representation metadata. Its qualified public path took about 616 seconds,
including exact proof and final retained-result checks. A complete result may
remain identity-uncomputed.

## Ordinary development

Load the environment and active Python package:

```sh
source .autotqft/env.local
export PYTHONPATH=prototype
```

Run focused tests for the proposition changed. For numerical development,
apply the [test-selection and autonomous-acceptance boundary](design/first-round-numerical-protocol.md#numerical-test-selection-and-autonomous-acceptance):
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

For a supported structured scalar or matrix N/F or N/F/R parameter, resolve,
verify and retain one independent complete proof:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.search.execution \
  "$AUTOTQFT_PROPOSAL_ROOT/parameter.json" "$AUTOTQFT_WORK/category-proof"
```

The input is the parameter itself, not a candidate envelope. The single output
must be fresh, outside the checkout, with an existing parent.
The structured CLI now writes `CATEGORY.json` through the independent verifier
and record owner; it does not create a receipt or compact result.
`autotqft.evidence.category_record.reopen(path / "CATEGORY.json")` reads all
original input/runtime/proof bytes without a process. The public
`autotqft.evidence.category.read(path)` selects this product or a needed original
archive and returns its original member roles/bytes. The explicitly historical
`category.reopen_receipt_archive(path)` reads an original `RECEIPT.json`, including
negative/nonresult evidence; it is not the general current-product reader.
Complete proofs preserve
the requested NF/NFR scope and supplied mathematical witnesses, including the
entire proved N/F parent when the result checks an R child. A bare child receipt
is insufficient. `category_record.retain` saves the already computed record;
storage never repeats verification. The research Worker, raw-input CLI and
known-reference writer use this same record path. Optional scalar attempts and
bounded cohorts now use its serial `CategoryVerificationSession` too, preserving
original parent/occurrence joins and full batches without old object receipts.
Optional
`CONSTRUCTION.json` binds useful group/module/basis information to the exact
presentation reference, not an executor object, without a
second N/F/R copy. An optional-information write failure does not erase a
successfully retained proof. The CLI does not compute identity or claim
discovery, coverage, blindness or DB admission; record actual source exposure
in the study, not in a mandatory category wrapper.
The optional `--seconds` bounds verification and record generation, not the
preceding construction. Expiration is operational failure, not refutation.
Native internal progress is forwarded to stderr as well as outer stage events.

Supplied complete data does not need a structured parameter. The file adapter
is in the existing product owner, not a research launcher. Direct Python callers
can use `category.verify` or `category_execution.verify_record`
as documented under [reconstruction checks](#theory-reconstruction-development-checks):

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.category verify \
  "$AUTOTQFT_PROPOSAL_ROOT/spec.json" "$AUTOTQFT_WORK/category-proof" \
  --scope NF
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.category reopen \
  "$AUTOTQFT_WORK/category-proof"
```

Scope is required: `NF` accepts complete N/F with absent or empty R;
`NFR` requires complete N/F/R. The adapter never silently drops supplied R.
For R over a proved NF, use `--scope NFR --fusion-parent ORIGINAL-NF-ROOT`;
the new record includes the whole original positive parent and checks the N/F
binding before R. `reopen` reads an original `CATEGORY.json`, including typed
nonpositive outcomes, without importing a verifier or launching a process.
Needed older formats use the public selected-format reader, not a second writer.
The old `verification.closed_object` CLI is removed, without a forwarding shim.

Native complete pentagon and both hexagon checks use the job's
`JULIA_NUM_THREADS` default thread pool. Set it before launching the Python
caller (for example `JULIA_NUM_THREADS=4`); `1` selects serial execution.
Keep serial execution as the ordinary baseline; additional threads are an
explicit job configuration supported by measured workload benefit. The verifier
does not choose a thread count from rank or multiplicity, run an automatic
calibration, or require a performance classifier before accepting an input.
The same environment choice works inside an ordinary PBS job; requesting PBS
CPUs alone does not configure Julia. Keep the pool within the actual allocated
CPU capacity. This is within-category equation-block concurrency, not concurrent
category requests, a distributed verifier or an F/R completion solver.
The small Python scalar specialization remains serial and does not gain a Julia
dependency. Existing qualified tensor/splitting/source proofs remain available.
Only arithmetic with reviewed read-only operands is shared across native workers;
relative number fields whose predicates mutate operands retain serial execution.
Progress reports the actual and requested workers for each affected phase;
runtime records report the default-pool capacity, not a promise of core use.
Neither a worker failure nor unfinished coverage produces a positive proof.
Choose concurrency from measured whole-path elapsed time and aggregate memory:
workers share the complete immutable input but own their column indexes, row
caches and progress counters. Small inputs may be slower with more threads.

Optional
`--splitting-basis`, `--coefficient-coordinates` and `--near-group-source`
pass mathematical inputs to their qualified verifier routes, not cached
verdicts. `--seconds` bounds this verification process including native children;
native internal observations pass unchanged to stderr. Verification and reopening
return zero for PROVED and two for a retained nonpositive
outcome. Construction/backend/I/O exceptions propagate; an operational failure
is not refutation. Neither command is automatic resume.

The retired structured `CandidateExecution` and compact-archive writer are
not current APIs. Needed original compact archives remain readable under their
recorded joins; they may lack runtime/implementation bytes required by a full
standalone proof and cannot be converted by relabelling a receipt. Do not
backfill them from today's runtime or rewrite completed DBs. Known-long
constructors/tests still require a frozen safe copy and monitored `tmux` task.

Complete output from `method-development.run_method` / `apply_method` takes a
different, direct route: one `candidates/NNNN-input.json` contains exact
`spec@v3`, or the same spec with optional mathematical witnesses. The run-local
input id is accounting, not category identity. `validate` uses the independent
verifier and retains `CATEGORY.json` under `verification/NNNN`, identified by
`verification_record_id`, without a second `validations/RESULT`
archive. Read `retained_root` from the result; do not synthesize its location.
Method source/version/input provenance remains in the research ledger and
method files. If computed, scalar identity evidence is separately recorded in
the validation row and `identities/NNNN.json`. A bare category/proof export
does not invent that provenance or identity; `category_handoff` can join an
explicit run validation to them. Positive category validity is independent of
identity availability, while failed verification or proof retention remains a
nonresult. Original completed products are not rewritten.

For a reviewed development-local proposal, put one local Codex command per
line in the ignored
`.autotqft/local-codex-commands`, in preferred order. Each command owns its own
local Codex home and authentication; autoTQFT never reads either. A candidate
is skipped only when it is absent or returns an explicit credit/quota failure.
All other failures stop the run. Invoke the local contract with the exact model
name shared by those commands and one fresh output root outside the repository.
Use `autotqft.backends.proposal.run_local_contract` from the reviewed experiment
driver. Supply `model`, `prompt`, `response_schema_path`, `response_validator`,
`task_id`, `profile`, `adjudicator` and `artifact_path` (under `proposals/theory/`),
plus the fresh output directory. The separate `run_api_contract` uses `system`
and `task` messages, the same response validator and task identity, and an API
endpoint/model/credential. Neither selects a scientific question automatically.
The old fixed-S1 CLI is retired, not a current smoke test.

Each contract writes `response.json`, the exact raw model output, and
`agent-run.json` last. It uses an ephemeral empty workspace and rejects any
observed tool call. Invocation-only overrides suppress project/global
`AGENTS.md`, memory injection/generation, local skill descriptions, plugins,
hooks, agents and web search; strict configuration rejects unsupported
settings. Ordinary Codex runtime instructions still exist: this is not a bare
API prompt or a claim that no runtime tools exist. Requalify the actual local
prompt-construction diagnostic after a CLI upgrade. No global configuration
or authentication is copied or edited. Credit-only command selection is local execution fallback,
not proposal retry. The fixed S1 aggregate producer is retired; do not launch a
new four-plus-four calibration to test a code refactor. New candidate inputs
use the public finite-symmetry bridge above. The closed S1 aggregate reader and
its exclusive accounting layer are also retired from current main. Read an
original completed S1 aggregate with its producing checkout (`e3e5edf3`) and
that checkout's recorded command. Current code continues to construct, verify,
identify and retain every individual V4 candidate; it does not recreate the
old aggregate or fill in missing historical attachments.

An original aggregate is complete only with root-level `OBSERVATION.json` and
all of its publicly checked members. A partial root from a failed attempt is
diagnostic output, not resume input.
The retained compact members use
`finite-symmetry-verified-category@v4-candidate`; new executions instead write
independent complete proofs. v2/v3 use their producing
reader or an explicit one-time conversion, not a current compatibility branch.
See the [receiving boundary](design/single-construction-retention-review.md)
before shared cutover. v4 records source mode and construction directly; it
does not write generic request/bundle/origin files.
Keep their entire directory, including the content-addressed `.bin` files:
reopen validates the saved proposal bytes, complete spec, receipt and identity
without calling the constructor or native algebra. Removing a `.bin` file is
corruption, not a request to recompute it. Historical v2 members retain their
original constructor-dependent check on the exact producing revision.
Missing original evidence is not filled by a packaging conversion. A change
of current code does not refute their categories. Fresh N/F/R reproduction is a separate check;
no in-place upgrade or completed-database rewrite occurs.

At a later product/release node, configure `AUTOTQFT_AGENT_ENDPOINT`,
`AUTOTQFT_AGENT_MODEL`, and any required `AUTOTQFT_AGENT_API_KEY` only in the
ignored local environment and rerun the same fixed proposal using
`--contract release-api`. Never copy a Codex auth file into these variables or
into the repository.

The closed two-family finite-symmetry campaign is retired. Current proposals
use the common worker and complete-category bridge, not another aggregate
campaign. Preserve the original 32-point V4 and 64-point TY-V4 results in place.
TY-V4's original aggregate reader runs from producing source `ef03ebaa`;
it reopens all 64 members and their 20-class partition. The earlier V4 source
`785b4611` has a reader that reruns native F-validity algebra: classify that
route as a computation, not a cheap no-process read. Neither completed result
is resume input, and current code must not remint its old plan or code binding.

The `Z/2 x Z/4` pointed-quadratic recorded S2 plan retains the
64-point/30-orbit denominator and 29 eligible representatives.
The fixed S2 prompt, model launcher, aggregate reader and eight-slot producer
are retired without a replacement wrapper. The general local proposer and
complete constructor remain available. The following is a historical command:
run it from the preserved producing source (`ddeefe30`), not current main.

```sh
S2_TRIAL_OUTPUT="${AUTOTQFT_WORK}/pointed-z2-z4-s2-trial"
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_quadratic_s2 \
  --reopen-trial --output "$S2_TRIAL_OUTPUT"
```

The reader checks every retained member, not just `TRIAL.json`. Its original
response schema binds the original constructor-dependent plan; rebuilding a
plan with today's source does not recreate that historical observation. Current
complete-input reproduction uses the ordinary bridge and a fresh output root,
not patched plan identifiers or an in-place result upgrade. A partial old root
remains diagnostic and cannot be resumed by the reader.

The closed S2 three-database comparison likewise uses producing source
`38b5f858` or `91aeaafa` for its corresponding original result. Its bound
reference scope and every invariant file must match that result; a similarly
named derived-data directory is not necessarily the same input. Current
selected comparisons use the existing reference-input and exact fibre owners,
not a recreated S2 aggregate.

The fixed scope producer and reader are retired. Current comparisons prepare
all records directly from the original three source-universe files:

```sh
"$AUTOTQFT_PYTHON" -B prototype/source_universe.py \
  "$ANYONWIKI_UNIVERSE" "$GHY_UNIVERSE" "$KAC_UNIVERSE" \
  --candidate-rank 3 8
```

Those variables name `source_universe.json` files, not source directories.
Artifacts resolve beside each universe. The Python entry is
`source_universe.prepare_reference_inputs(paths, ranks)`.
It checks the actual complete source envelopes and exact invariant bindings,
then returns every occurrence and rank-action bucket. Source-native roles are
explicit; comparison capabilities come from the checked invariant data. The
unchanged repository declaration supplies only its 110 AnyonWiki FC assertions
and their source-universe binding, not another membership list, policy identity
or prose/producer-hash check. The independent policy execution layer is retired;
its previous implementation is recoverable at `9fe90f6d`. All completed source
artifacts remain unchanged.
`source_universe.load_source_universe` and `validate_source_universe` return
`(document, comparisons_by_mapping_id)`. Use those checked operation-local
values directly; each new operation reopens and checks its actual inputs.
It does not authenticate raw source extraction, prove category equivalence or
write a new scope artifact. Complete unit-fixing N fibres are checked separately.
Reexecuting a historical scope-bound aggregate uses its preserved producing
source; no completed DB or original report is migrated or rewritten.

For claim-selected source integration, set the local `ANYONWIKI_DIR`,
`GANNONHOEHN_DIR` and `KAC_SOURCE_CAPTURE` inputs to
the pinned captures, then run:

```sh
"$AUTOTQFT_PYTHON" -B prototype/source_universe_test.py --external
```

This reconstructs all three source universes, runs their independent replayers
and exercises the current complete query and invalid-source controls. It
creates only disposable mapping artifacts, not a new selection envelope or
category verdict. External captures are not required by ordinary G0/G1.

For new source extraction, the three generator modules return
`(document, artifact_bytes_by_relative_path)` without writing files. Their CLI
entry points explicitly save once to the supplied output/artifact root, refusing
to overwrite existing files. The redundant producer `--replay` option is
retired; use `source_universe_anyonwiki_independent.py`,
`source_universe_ghy_independent.py` or `source_universe_kac_independent.py`
for independent source replay. Existing source-universe files, derived bytes
and registry pins remain unchanged. Kac comparison extraction takes only
`--capture`, `--artifact-root`, `--output` and the optional `--source-registry`;
exact weights, fusion and WZW central charge come directly from the source
tokens/coordinates with their distinct provenance. The old separate derived
cache and its generation/check commands are retired. Native source-claim
readers take the source root and qualified inventory, not an artifact root; only consumers requiring
derived comparisons open those artifacts. Ordinary shape validation is not
independent source authentication.

The pre-genesis own-reference catalog is historical. Its four exclusive
producer/replay/release/test modules and two protocol schemas use qualified Git
revision `d7de406f`, not current main. Reuse that frozen source and the existing
environment when an original catalog replay is actually needed. The release
reader is `prototype/source_universe_own_canon_release.py --artifact-root`
pointing to the original data root named by
`sources/own_canon_universe_release_v1.json`; the primary and independent replay
also require the original declared KB/evidence snapshot. Do not rewrite the
catalog, its declarations or old assertions to match new source.

Current proposer inventory uses `stacking.list_retained` and
`AUTOTQFT_RETAINED_ROOTS` (containers with immediate retained-root children),
plus the current run's `validations` and `verification` directories. Complete
scalar terminals cross their proof/identity reader; complete N/F or N/F/R
`RECEIPT.json` roots cross the complete-proof reader and must be positive.
Proof-only inputs expose their receipt ID as `result_id`, explicit indexing
and categorical profile, and no invented category identity.
Inventory reads check roots individually and collect their summaries, not the
entire pool's F/R tables. Optional structure output still retains its requested
N and braiding diagnostics. A single large proof may still be costly; listing
does not rerun its verifier or skip evidence checks. Explicit construction and
method selections retain the selected complete inputs.
`stacking.propose` accepts their explicit full `subcategories`, `pairs` and
`product_subcategories` selections. Default pair enumeration remains scalar
braided only. All products materialize complete data once during proposal;
allow for that cost before validation. Their candidate artifact is the plain
complete input, not a structured parameter plus candidate envelope. The run
row records its `categorical_profile`, parent selection and construction origin;
validation does not reconstruct the product. Direct mathematical callers use
`completion.deligne.product_spec` with the same complete factors and explicit
NF/NFR scope. Each candidate slot's
`proposal_cost` records local wall/Python/child CPU cost separately from
verification and model cost. If either factor is N/F-only, the product is
N/F-only; two braided factors produce N/F/R. These are deterministic
constructions selected by the proposer, not generated method-code claims.
All outputs still need full ordinary verification. Selecting a complete
product subcategory avoids ambient F/R construction, not child predicates.
Fresh scalar products no longer use a separate delayed construction protocol;
old completed results retain their recorded proof and source, without a
constructor call or format rewrite on read.
`list_subcategories` visits subcategories in lectic parent-basis order without
first finishing the full census. Continue with `next_ordinal` until it is
`null`; `total_subcategory_count` stays `null` until exhaustion. A terminal
page need not have `complete_list=true`: that flag means the response itself
contains the entire list. Changing only the page limit preserves the order;
ordinals describe the current view, not category identities. Later pages
revisit their prefix without saving a cursor or retaining the whole lattice.
This removes the full-census prerequisite, not the output-dependent cost of
enumerating every subcategory. The query does not report braiding or
nondegeneracy for N/F-only parents. Historical assertions or rank/N mappings
are not verified categories.
Unreadable results remain operational nonresults, not category nonexistence or
proof of novelty. None of these reads reconstructs original F/R or changes a DB.

The AnyonWiki native source-record check uses the pinned source inventory and
its bound record bytes. The reviewed table conventions are implemented directly
in the two independent parsers; reading an existing inventory needs neither
Git history nor a semantic-policy file. The historical interpretation record
remains in `sources/anyonwiki_native_claim_semantics_v1_candidate.json`.

```sh
"$AUTOTQFT_PYTHON" -B prototype/external_record_native_claim_profile_anyonwiki_test.py
"$AUTOTQFT_PYTHON" -B prototype/external_record_native_claim_profile_anyonwiki_full_integration_test.py
```

The second command streams all 2,745 source occurrences through the primary
and independent adapters, reporting completed record counts. Run it from a
qualified frozen source with the shared environment and an independent output
root. Scope external-source environment variables to those commands; ordinary
source-blind category/identity checks must not inherit them. This full harness
also reconstructs the source universe, whose acquisition step still records
the pinned source revision; that is separate from interpreting an existing
inventory. Unavailable source bytes are operational failures, not source
refutations. Current adapters exchange the original record and
snapshot plus a single projection with raw bytes and parsed values, not a
second raw-field/item graph. Its `source_assertion` is True, False or None:
positive source claim, explicit source nonexistence claim, or absence.
Independent reconstruction checks the entire value and its exact types, then
returns the record ID. These are not verified categories. Historical
`anyonwiki-source-record@v1` records use source `38cc20a6` or their producing
revision; older generic native-profile records use `2e9fbf26` or their producing
revision. Do not rewrite them or remint their IDs against current code. Source-only
intake does not run numeric S conversion, duality inference or bounded rational
recognition. Default numeric candidate readers remain separate.
Historical S+h N/FP alias artifacts use source `1f6bc662` or their producing
revision; their dedicated producer/bridge and expression parser are retired.
Their original bytes are not migrated. Current targeted FP checks use the
direct primary/independent assertion command described below.

The historical Z14 first-branch mechanical sample is closed. Its dedicated
trial/slot CLI is retired, with no replacement campaign or compatibility
wrapper. The [trial record](reports/z14-seed-trial-readiness-2026-09-01.md)
identifies producing commits `0b0e0753` and `88a08b57`, frozen inputs and
complete diagnostic outcomes. A selected historical replay uses that source
and the original data read-only; do not resume it against current code, remint
its checkpoints, or reopen the other 140 old slots as current search.
This retirement does not remove the generic numerical/exactification kernels
or change another workflow's conservative resume boundary. Current selected
Z14 work uses exact source completion and the public complete-category consumer
below, not the obsolete mechanical trial.

For an exact scalar braided `spec@v3`, the public Python operation
`autotqft.identity.complete_scalar.compute_scalar_refinements(spec_raw)` prepares
the canonical N context and invokes complete native parent verification.
It returns both complete child sets, Smith counts, classifications,
full canonical parent/child identities, stabilizer quotients and Drinfeld
lineage as exact data. For example, with the configured environment and
`PYTHONPATH=prototype`:

```python
from pathlib import Path
from autotqft.identity.complete_scalar import compute_scalar_refinements

result = compute_scalar_refinements(Path("parent.spec.json").read_bytes())
```

The native function is an internal kernel receiving the qualified owner's
canonical layout, not an alternate public context-admission path. Preparation
and native execution share `AUTOTQFT_IDENTITY_WALL_SECONDS` when declared;
ordinary identity's subsequent Python structural/lattice checks retain their
documented separate boundary. Run the focused refinement qualification with:

```sh
"$JULIA_BIN" --startup-file=no --history-file=no \
  --project="$JULIA_VERIFY_PROJECT" prototype/jl/scalar_refinements_test.jl
```

Direct refinement predicates use `Verify`'s matrix `*_v2` entries, including
one-dimensional blocks for scalar data and exact Gram matrices for metrics.
The scalar consumer performs that lift once after complete parent verification;
the eight old scalar predicate wrappers are no longer entrypoints.

It does not write a category database or release child profiles. The retired
scalar-refinement bundle writer/replayer is available with its original tests
at Git revision `38cc20a6`; use that source for a specifically required old
protocol replay. Do not recreate compatibility wrappers or rewrite old bundles.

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
every nonrational F/R value and its conjugate. It contains no executable code,
saved solver state or validity assertion.

This optional route avoids rediscovering a supplied field and its coordinates;
it does not skip field/embedding, coefficient/conjugate or category checks.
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
See the [mathematical conditions](design/multiplicity.md#complete-splitting-basis-certificates)
and [qualification state](reports/splitting-basis-pentagon-study-2026-09-21.md).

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
See the [mathematical scope](design/multiplicity.md#complete-near-group-source-proof).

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
is migrated or subjected to current-code resume rules. Use the construction
and verification commands above for a new source, and the public category
reader for ordinary retained complete parent proofs.

For a fresh matrix comparison, use
`autotqft.identity.presentation_pair.compare_inputs(left_bytes, right_bytes,
braided=..., seconds=..., supplied_witness=...)`. It runs conditional exact
mathematics over complete inputs, not category verification or research
accounting. One native lifetime decides the pair and replays its serialized
certificate under the caller's optional total wall budget. Only a complete
terminal replay gives `EQUIVALENT` or `DISTINCT`; backend failure, timeout or
incomplete replay gives `UNRESOLVED`, never category rejection.

A consumer first reads both complete positive products with
`autotqft.evidence.category.read`, then joins the comparison to those checked
views with `comparison_record(check, parents, supplied_witness=...)`.
`read_comparison(raw, parents)` checks the retained comparison and original
parent joins without another native run or current-code lock. NF and NFR are
explicit scopes: an NFR proof can supply the premises for a requested NF
comparison, but NF alone cannot supply NFR premises. A comparison does not
mint validity, global identity or novelty.

An optional direct `supplied_witness` names `target_side` (`candidate` or
`reference`), `target_to_source_labels` and `target_basis_gauge`. Every nonzero
target fusion channel, including unit channels, has a complete square exact
matrix. The native owner checks the unit-fixing based-ring map, invertibility
and every F/R equation. It does not enumerate label maps, build a coefficient
home or solve for an already supplied witness. Failure is nonterminal, never
`DISTINCT`, and does not silently fall back to search. Its positive result
records no exhaustive map count; the exact witness is replayed normally.

Without a supplied witness, a braided pair first checks the complete exact
self-braiding trace multiset. A mismatch returns
`DISTINCT /EXACT_SELF_BRAIDING_TRACE_EXCLUSION`; persisted replay recomputes
the count witness, with a null map count because no maps were enumerated.
Matching traces are inconclusive. This route neither discards R to decide
fusion-only equivalence nor computes global identity or novelty.

The method-development worker exposes this existing owner as `compare_matrix`:
select two `presentation_ids`: `candidate_record_id` values with complete
positive matrix proofs in this run (including different proposal programs),
or original `result_id` values from permitted retained proof roots.
`stacking.list_retained` exposes those product IDs on rows with
`complete_proof_only=true`. Configure their enclosing directory through
`AUTOTQFT_RETAINED_ROOTS`; neither the tool nor its ledger accepts arbitrary
host paths. A full `RESULT` summary alone cannot replace a missing original
proof closure. Both parents are read in place without re-proposing, copying
their archives or repeating category verification. Supply an explicit `categorical_profile`
(`fusion_category` for N/F or `braided_fusion_category` for N/F/R), and a
positive `seconds` budget for C7 plus certificate replay. Optional
`supplied_witness` uses `target_presentation_id` (one of the selected IDs) instead of the direct mathematical
`target_side` above. Pass that object directly, or pass the `path` returned by
`run_method`/`apply_method` for a `research_report` experiment containing it.
This lets a confined method compute a large gauge from selected `input_files`
without copying matrices through the model. For an authorized prior run, pass
`{"method_root": "listed-root-name", "report_path": "recorded-experiment-path"}`;
use the root name from `list_methods` and the experiment `path` from
`read_method`, not a host path or the short experiment reference alone.
The same selector works in `input_files`. The report reader preserves size/privacy bounds,
and the resolved witness must use exact JSON. The comparison's elapsed budget
includes reading that input. No report verdict substitutes for parent proofs,
full witness checking or certificate replay. A budget stop, unavailable runtime, unsupported
profile or failed certificate gives `unresolved`, not distinctness. Complete
identical presentations need no new algebra when no witness is supplied.
To check a particular tensor autoequivalence, select the same original proof
twice and supply its full gauge and object map. This checks the witness and
replays its certificate; equality with itself is not substituted for that
calculation. No copied/relabelled category or new parent verification is needed.
The requested profile selects the claim, not a replacement parent: an explicit
fusion-only comparison may use braided parents, preserving their original
complete data and proofs. No R data are dropped, no NF copy is created, and no
braided equivalence follows from the fusion-only result.
Completed comparisons still need their original proof dependencies available
when reopened. Missing, damaged or no-longer-authorized inputs give no new
mathematical conclusion; restored complete inputs can be read again. Retained
endpoints do not become new candidates or enlarge a method's selected partition.

Every attempt is in `worker/ledger.json` under `matrix_comparisons`, with
its exact endpoints, stage and measured Python/native CPU and wall time.
Fresh comparisons retain one `comparison.json` joining original parent
references to the mathematical result and serialized-certificate replay.
The native comparison never takes a Worker ledger or synthetic parent receipt.
Comparison, feedback and ledger tool responses keep outcomes and proof
references without repeating the full supplied gauge; the on-disk ledger
retains the actual exact input. This is a response projection, not loss of
proof data or a new historical format.
Admitted comparisons, including failed witnesses, remain recorded; malformed
or unavailable witness inputs are refused before attempt registration.
Feedback exposes the comparisons
involving the selected method. Only new
pair/kernel/runtime/result/replay bytes are written in `matrix-comparisons/`;
complete parent proofs remain at their original paths. The public
`autotqft.search.programs.validate.read_matrix_comparison(run_root, entry)`
checks terminal original evidence without another native run. An interrupted
attempt is not automatically resumed. These selected profile-specific pair facts do not
create a permanent category identity, global partition,
new category terminal or novelty claim. The yield report accounts pair cost
once per run, separately from candidate-validation CPU and method-version
yield; the run manifest's historical validation-request summary still concerns
single candidates. The DSH policy charges this tool against its shared
validation-request allowance. Keep the original worker ledger with the run.

For complete scalar comparisons, use
`autotqft.identity.complete_scalar.compute_complete_scalar_identity_batch` on
the exact bytes already proved at the requested profile. Its default returns
complete braided kernels; compare their entire `semantic_subject` values.
With `fusion_only=True`, it requires complete N/F and explicit empty R,
returning the F identities directly. To forget braiding from proved N/F/R,
form an explicit transient empty-R projection and retain the original proof
and subject; do not rewrite the original category. Every occurrence is
preserved. Missing data, malformed identity or failed execution gives no
comparison verdict. This is the same identity owner used by search, not a
second pair or evidence protocol. The retired scalar pair protocol is readable
at qualified `dc8e779f`.

Keep the producing Git source and exact environment recoverable with a run;
known-long comparisons use an immutable qualified checkout, not a per-pair
source copy. Original receipt-based pair/result/replay evidence remains readable
with `read_matrix_pair_evidence(record, artifacts)`, which resolves both complete
original parent proofs. Its old fresh Python executor and native process driver
are retired; no current CategoryRecord is converted into that historical format.
Older generic C7 receipts use qualified `7d122cf1`; completed data is not rewritten.

Finite selection is a research-consumer responsibility. It checks every selected
positive proof and recorded comparison before using the existing
`identity.selected_partition` graph mathematics. A view is not a portable proof
archive; keep its original evidence. Nonterminal attempts do not prove
distinctness. There is no second receipt-based fresh partition entry.

For generated matrix candidates, use the existing
`autotqft_method_development_feedback` tool with `name` and optionally:

```json
{"selected_partition": {"candidate_record_ids": ["<candidate-a>", "<candidate-b>"],
                         "categorical_profile": "braided_fusion_category"}}
```

The selected IDs must be distinct occurrences of the reported method/version,
each with a complete original positive matrix proof. Use `fusion_category` for
explicit N/F with empty R; N/F/R is never silently projected to N/F. The returned
`selected_partition` has `status`, `classes`, `required_pairs`, `next_pair`,
original `proof_parents` and terminal/nonterminal comparison ordinals. A
`PAIR_REQUIRED` result does not mean distinctness; the returned `next_pair`
can be supplied to `compare_matrix` with the explicit profile and budget.
Exact duplicate subjects and already proved equivalence paths can make another
solve unnecessary. All terminal scoped attempts are checked, even if they are
not needed in the final spanning proof. This read starts no algebra, creates no
archive or permanent identity, and does not alter the full experiment/cost
accounting returned by feedback. `COMPLETE` means only the selected finite set
is partitioned, not that the method domain or scientific search is exhausted.

`feedback` can record diagnostics and checkpoints the current worker ledger;
it is not a read-only command for an archived run. Use `read_method` with an
authorized `method_root` for historical method inspection. The existing
`autotqft.search.programs.validate.read_matrix_partition` reads a recorded
finite selection directly without modifying that run or launching algebra.

For complete near-group source-theorem parents, select the existing alternate
identity method explicitly in that same feedback request:

```json
{"selected_partition": {"candidate_record_ids": ["<candidate-a>", "<candidate-b>"],
                         "categorical_profile": "fusion_category",
                         "identity_method": "near_group_source"}}
```

The default is `recorded_comparisons`. The alternate method requires the
original canonical source/F proof for each distinct representative on the
same finite abelian group. It uses the source consumer below to add finite
theorem facts, then checks all existing scoped C7 facts as usual. Missing
premises or a contradiction refuse the view; they do not refute a category or
trigger another solver. The returned `source_theorem_partition` keeps its
selected subjects, original parents, ruleset and assurance scope. It is null
when all selected complete subjects are identical and no theorem is needed.
No `matrix_comparisons` row, permanent identity or modified category outcome
is created. The exact finite automorphism cost depends on the group.

`autotqft.identity.selected_partition.plan(subject_keys, terminal_edges)` is the
pure graph owner, not a proof reader. It uses all equivalence paths, including
later-ordered members, and actual separating edges between any members of two
components. `processed_member_count` counts whole components, not a subject
prefix. Missing separation requests another pair; any contradictory supplied
edge rejects. `check` additionally checks an entire claimed class partition.
Neither function proves category validity, domain coverage or a census.

For complete normal forms on the same finite abelian group, call
`autotqft.identity.cyclic_near_group.selected_category_partition(parents)`,
fixing the entire selection. Supply each original complete product through
`evidence.category.read(root, include_construction=False)`. Each positive proof must bind its
exact source and complete normal-gauge F; an ordinary pentagon proof without
that binding is insufficient. Read the source from the proof itself, not a
separately supplied tuple. All source/C*-premises belong to that qualified proof;
the consumer checks its evidence and computes only finite exact orbits and the
partition graph. No constructor, solver or metric replay runs on this read.
The same function recomputes a saved selection without a separate report-reader
protocol. Its complex-linear theorem scope is distinct from matrix C7, braiding,
Galois equivalence and unrestricted input classification. See the
[scientific boundary](design/multiplicity.md#complete-near-group-source-proof).

The CLI fixes the selected denominator by the complete list of proof roots:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.identity.cyclic_near_group \
  partition FIRST-COMPLETE-SOURCE-PROOF SECOND-COMPLETE-SOURCE-PROOF
```

Retain that selection and its original proof roots. The output is a selected
theorem partition, not a portable proof archive or a new identity written into
the original categories. Missing, repeated or unqualified parents reject.

Complete scalar identity controls run with
`"$AUTOTQFT_PYTHON" -B -m autotqft.identity.complete_scalar_test`. The separate
`--native-double-identity` option also forces the generic Julia HNF identity
algorithm on D(S3). That comparison has a known-long character-lattice stage;
review its recorded diagnostics and use a frozen safe copy before selecting it.
Without the option, D(S3)'s complete verification and default identity/gauge
checks still run, but do not claim agreement with that forced identity route.
The category-verifier and identity-algorithm comparisons are separate controls.

Graph controls run with `python -m autotqft.identity.selected_partition_test`.
Real parent/C7/replay/selected-scope controls run with
`python -m autotqft.identity.presentation_pair_test --selected-partition`
in the configured exact environment. Use a frozen safe copy and tmux for the
known-long native controls; an unavailable runtime is not a skipped pass.

The category-v2 identity/registry/selected-archive protocol is retired, without
an alias. Original archives remain readable at qualified source `4c798992`;
their bytes are not migrated. No second generic archive or current-code
compatibility lock replaces that experimental protocol.

Fresh proofs retain `CATEGORY.json`; the same product reader selects necessary
original `RECEIPT.json` archives at its read boundary. Reopening checks recorded
evidence without new algebra or comparison with today's implementation. A
non-PROVED outcome cannot supply a positive source-theorem parent. The source
partition establishes only its declared selected equivalence scope, not global
identity or novelty. Inspect the original
source, finite orbit and optional N-checked invertible coordinates directly:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.identity.cyclic_near_group \
  inspect COMPLETE-SOURCE-PROOF-ROOT
```

The Python equivalent is `identity.cyclic_near_group.inspect_source_parent`
on `evidence.category.read(root, include_construction=False)`. It launches no process and writes no
archive, identity terminal or original data. Its subject/parent references
resolve in the original proof; use the ordinary category exporter for complete
N/F and conventions. The source view is not a portable archive, global
classification, braiding or physical interpretation. Downstream use of this
additional view requires its own receiving, not just category-export support.
`evidence.category.near_group_source` selects the original proved witness and
normalizes source packaging only; `identity.cyclic_near_group.source_orbit`
owns the finite mathematical action. `verification.cyclic_near_group.check_cyclic_fusion_structure`
takes labels, unit, N rows, supplied group coordinates and the noninvertible
label. It checks N only, without a proof envelope or JSON-format requirement.

The dedicated `evidence.cyclic_near_group` generation/archive protocol is
retired. Existing archives remain scientifically readable through their
unchanged `verification` child, including their exact source. Outer diagnostic
generation/identity files remain readable at producing source `6e9abdb4`;
do not migrate, reseal or delete original evidence to use current readers.
No generation metadata can replace a missing source/F theorem proof.

The separate `check-source-parent` reconstruction/metric protocol and its
fresh-versus-recorded readers are retired. Their original experimental reports
remain recoverable at `ad709ffd`; no compatibility dispatcher is retained.
An existing generic positive N/F proof remains readable and valid at its
original scope, but does not automatically qualify for source classification.
If needed, explicitly verify its complete original presentation with the exact
source through the canonical source-proof interface above, writing a fresh
proof root. No original category/proof is reminted in place. Wrong source/F
binding remains a nonresult, not category nonexistence.

This fusion-only cyclic source identity is not
braiding, unrestricted GL, novelty or a product result. Known-heavy inputs
still require the frozen-copy/tmux/process-group policy above; no hidden
per-call timeout or supervisor is installed. The roadmap owns trial execution order.

For an already PROVED complete multiplicity-free N/F presentation, use
`autotqft.identity.complete_scalar.compute_complete_scalar_fusion_identity`
on those exact canonical bytes. Its braided counterpart still requires
complete N/F/R. The shared native entrypoint accepts the explicit final
argument `fusion_category` for F-only identity; omitting it retains the
braided profile. Identity does not repeat coherence verification, and its
stored-envelope validator is not an independent invariant-value evaluator.
The former Atlas-F wrapper/driver is not a supported entrypoint.

Run the repository source-ownership check with:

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
[selection rules](REPOSITORY_GOVERNANCE.md#gate-applicability-contract).
Do not infer full theory or agent qualification from a common-gate pass.
The numerical job-lifetime controls use `tmux` and the shared resource-observation
dependency `psutil`, now pinned in `requirements.txt`. They do not require
the optional PETSc/SLEPc or TeNPy methods.

### Lattice definition interpretation

The v2 format and public functions are documented in the
[lattice contract](design/lattice-model-contract-draft.md). With the environment
above loaded, inspect the same input through the individual components or
the unified entry point:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice validate harness/contracts/examples/lattice-v2/square-fermion.json
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice geometry harness/contracts/examples/lattice-v2/square-fermion.json
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice local harness/contracts/examples/lattice-v2/square-fermion.json
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice couplings harness/contracts/examples/lattice-v2/square-fermion.json
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice model harness/contracts/examples/lattice-v2/square-fermion.json --render --resolved
"$AUTOTQFT_PYTHON" -B -m unittest autotqft.lattice.interpretation_test autotqft.lattice.release_test
```

`geometry` and `local` can inspect their own definitions without interpreting
H. `couplings` resolves their dependencies and prints contribution placements;
its `coefficient_display` strings are for inspection. Python consumers use
the exact scalar objects returned by `resolve_terms` or `interpret`.
`model` without `--render` prints counts. Definition errors exit with status 2.
The entry point constructs no eigenproblem and does not assess a phase.
Runtime uses SymPy 1.14.0 with Python 3.12; the v2 grammar checks in
`release_test` additionally use jsonschema 4.26.0. The
[release guide](design/lattice-model-v2-release.md) describes the accepted
profile and consumer obligations. The old candidate inputs below remain
readable under their own marker; their historical views are not regenerated.

Regenerate a checked view by redirecting `model INPUT.json --render` to the
corresponding Markdown file. The independent source-action tests, not the
renderer, check fidelity to the selected formulas. Package-specific numerical
adapters and their qualification remain separate work.

The claim-scoped hu handoff probe executes a pinned existing Julia worker:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice.hu_worker_conformance \
  --hu-repository "$AUTOTQFT_HU_SOURCE" \
  --output "$AUTOTQFT_WORK/hu-worker-conformance"
```

Set `AUTOTQFT_HU_SOURCE` to a local repository containing commit
`7c6329ed45817c318da4cd6b2d04760374198028` from
`https://github.com/liangdonghu/autoTQFT`; the probe reads that Git object and
does not fetch or alter its checkout. It uses `JULIA_BIN` and
`JULIA_VERIFY_PROJECT` from the local environment, or explicit `--julia` and
`--project` arguments. The existing Julia project must have a readable manifest;
no package installation is performed. The output directory must be new and
outside this checkout.

Three cases of dimension 4 or 16 run with diagonal/dense representations and
original/diagnostic workers, for 12 executions, each with one thread. This is a
fixed conformance workload, not an ED size limit. `summary.json` binds source,
candidate, derived input, basis map and runtime hashes; its sibling files keep
raw results, matrix observations and logs. See the
[scoped result](reports/lattice-ed-input-conformance-2026-09-07.md) before treating
the command as evidence for a broader numerical claim.

Check the saved category-to-proposal/request example and its retained exact
pointed interpretation and independent Pauli-action controls:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest autotqft.lattice.target_handoff_example_test
```

The fixed two-record S1/v2 exporter is retired from current main; its writer
and then-supported reader remain at `61c51c30` and the historical producing
revisions. The generated files under `docs/design/examples/` stay unchanged.
These controls remain in use by the reference study; this is not a deletion
of physical mathematics or independent Hamiltonian checks. For a current
category export use the public command below, without a fixed S1 member or
hash allowlist. The example tests perform no eigensolve or category search. See the
[handoff review](reports/category-target-lattice-handoff-2026-09-07.md) for the
selected data, assumptions and missing observations.

## Category input for realization proposals

Export one supported immutable retained category, using the configured
environment and `PYTHONPATH=prototype`:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.category_input \
  "$AUTOTQFT_RETAINED_CATEGORY" --output "$AUTOTQFT_WORK/category-input.json"
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.category_input \
  "$AUTOTQFT_RETAINED_CATEGORY" --format markdown \
  --output "$AUTOTQFT_WORK/category-input.md"
```

Set `AUTOTQFT_RETAINED_CATEGORY` to one finite-symmetry retained-result
directory or a complete positive primary-verification directory containing
`RECEIPT.json`, not a campaign parent, arbitrary N/F/R file or unqualified
external record. The primary-proof route supports scalar/matrix N/F and N/F/R
without claiming identity or inventing construction provenance. Output parents must already exist and
output files must be fresh. The CLI rejects output inside the retained root,
including through a directory symlink. Omitting `--output` writes to stdout.
Keep outputs outside the checkout and retain the original evidence root. Both
views carry the full category input; the exporter does not perform a physical TQFT
interpretation or eigensolve. See the
[input boundary](design/category-proposal-input.md) for scope and next consumers.

The focused test generates small complete categories through the real
writer/verifier, so it requires the configured native exact runtime:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest -v autotqft.realization.category_input_test
```

This test also checks read-only export, preserved origin and algebraic-root
values, corrupt/missing evidence, matching human/JSON views and fresh-output
behavior. It also checks V4 and recorded Z/2 x Z/4 maps against complete N,
wrong/duplicate/missing coordinates, explicit rejection of retired v2 storage, original
construction reads and explicit task-resource transport. Current Worker
complete-proof retention is checked against one real verification call and
a later identity failure. The presented-input suite checks the direct CLI,
fresh output and optional-information failure boundaries. Exporting an already
retained v4 archive starts no native process or constructor.
For needed older data, perform a one-time conversion using its producing Git
revision and compare complete scientific data and the actual consumer. Current
main has no v2/v3 reader and never migrates implicitly on read. Preserve original
files; unsupported storage is not a negative category verdict. See the
[conversion qualification](reports/theory-contract-redundancy-audit-2026-09-23.md#one-current-storage-format).
Complete primary-proof reads also start no native process or constructor.
Matrix navigation exposes the full ordered multiplicity bases and exact blocks;
missing unit coordinates are Kronecker identities. Fusion-only input carries no R.

For retained constructions, `export_category_input(root)["construction_context"]`
supplies the small index. `category_input.read_category_input(root)` returns the
checked view and advertised original artifact bytes for either supported product.
The old `finite_symmetry.read_retained_artifact` operation is scoped to original
compact archives, not the new proof product. The existing lattice-task `resources` argument
accepts `(flat_name, "reference", raw_bytes)`; full-chain owns automatic staging.
Never promise task access to unstaged files or use provenance-only code
references as current-source fallbacks. The index alone is not an archive.

The N-only controls require no native runtime:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest -v \
  autotqft.realization.category_input_test.FusionGroupMapTest
```

For a frozen test copy, load machine-local environment configuration from its
own checkout before changing directories if it derives paths from the current
directory. A snapshot nested under work storage must explicitly retain the
real external data/depot root in its ignored local environment; a path derived
as the checkout's sibling can instead select an empty depot. Then select the
frozen source/project and run the pinned runtime probe before complete-category
tests. Do not change dependency pins to repair
a launch-path error.

## Physical input for numerical consumers

Prepare the v2 consumer view on the trusted proposal/handoff side:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice.numerical_input \
  harness/contracts/examples/lattice-v2/square-fermion.json \
  --output "$AUTOTQFT_WORK/numerical-model.json"
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice.numerical_input \
  harness/contracts/examples/lattice-v2/square-fermion.json --render \
  --output "$AUTOTQFT_WORK/numerical-model.md"
"$AUTOTQFT_PYTHON" -B -m unittest autotqft.lattice.numerical_input_test
```

Output files must be fresh and their parent must exist. The JSON remains
`lattice-model@v2`; the Markdown renders the transferred definition, including
resolved supports. Retain the source privately for identifier/unit correspondence.
Only the generated view belongs in numerical input. This command neither runs
numerics nor creates an isolated agent session. The focused tests check model
semantics and information transfer without an eigensolver. See the
[input boundary](design/numerical-input.md) for scope and limitations.

The [independent numerical operations](../prototype/autotqft/numerical/README.md)
consume this contract and joint physical conditions directly. The
[retained numerical benchmarks](../harness/benchmarks/numerical/README.md) use
`prepare_numerical_study(model, physical_conditions)`; their developer identities
and expected physics must stay outside the numerical agent's input. Focused
receiving uses `autotqft.lattice.numerical_input_test`, the framework-free
`autotqft.lattice.physical_conditions_test` and the actual native consumers in
`autotqft.numerical.physical_conditions_test`.

## Known-category realization reference study

This bounded control reuses the normal category writer, the existing pointed
interpretation and lattice v2 example, NumPy's complete dense eigensolver, and
hu's original spectrum diagnostics. It does not require a production ED worker
or modify the physical contract. See the
[design and measured results](reports/full-chain-reference-study-2026-09-08.md).

Use the configured Python/Julia environment, including the existing Julia
`JSON` dependency. Ensure the pinned hu object is available; this fetch adds
objects without checking out or modifying hu's branch:

```sh
git fetch --no-tags https://github.com/liangdonghu/autoTQFT.git \
  refs/heads/hu/lattice-numerics-architecture
AUTOTQFT_EXECUTION_THREADS="$AUTOTQFT_JOB_THREADS" \
OMP_NUM_THREADS="$AUTOTQFT_JOB_THREADS" \
OPENBLAS_NUM_THREADS="$AUTOTQFT_JOB_THREADS" \
MKL_NUM_THREADS="$AUTOTQFT_JOB_THREADS" \
VECLIB_MAXIMUM_THREADS="$AUTOTQFT_JOB_THREADS" \
NUMEXPR_NUM_THREADS="$AUTOTQFT_JOB_THREADS" \
BLIS_NUM_THREADS="$AUTOTQFT_JOB_THREADS" \
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.reference_study \
  --output "$AUTOTQFT_WORK/known-category-reference" \
  --hu-git-repo . --max-dimension 256
```

The runner binds source commit `7c6329ed45817c318da4cd6b2d04760374198028`
and checks the module bytes; it does not silently follow a moved branch tip.
Output must be a fresh directory outside the checkout. This particular 2 by 2
control has eight qubits and dimension 256; the command's budget covers that
control only and establishes no typical production size or hard test limit.
No implicit boson cutoff, sector restriction or production dimension cap is
introduced by the reference solver.

Set `AUTOTQFT_JOB_THREADS` to the selected local allocation before this bounded
command. The assignments above apply only to this invocation and its descendants;
they do not change the terminal's subsequent commands. The Julia bridge preserves
the supplied thread environment. This
short reference command does not create a shared C reservation; use the
persistent numerical executor for unattended ED. Do not use its small matrix
timing to rank large or concurrent solvers.

To consume the two already completed category roots from an earlier run, add
`--retained-controls "$AUTOTQFT_WORK/earlier-reference"` and choose a fresh
output directory. The public reader checks those roots without rerunning
category computation. This is downstream use of complete inputs, not partial
solver resume. Output inside either retained category is rejected, including
through a symlink. A failed study keeps completed inputs and diagnostics and
writes `incomplete.json`; it does not become a physical refutation.

Review `report.md` and `report.json`, then `targets.json`, construction choices,
the precomputed study request and each point's proposal, model, conformance,
numerics and local-probe files. `states.npz` retains H, all energies and all
state columns in the declared full product basis; read it with
`numpy.load(path, allow_pickle=False)`. The original hu source, bridge, spectrum
inputs, complete prefix outputs and process log are retained separately.

Focused semantics and failure controls need no native runtime:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest -v autotqft.realization.reference_study_test
```

## Cyclic-double construction review

The [construction review](design/examples/cyclic-double-proposal-review.md)
provides a claim-scoped generator and an independent finite-action oracle.
With the configured Python environment and `PYTHONPATH=prototype`:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest -v autotqft.realization.cyclic_double_example_test
```

The sample's Python entry `model_definition(3)` in
`autotqft.realization.cyclic_double_example` returns the complete physical
document without loading a model template. Interpret or render it through the
existing lattice API. `check_all_columns(document, 3, (2, 2))` compares all
6561 columns against the independent integer-group formula; it builds no dense
matrix and performs no eigensolve. These extents and dimension describe the
selected control, not a default size or production limit.

`match_output(spec, coordinates, 3)` requires an explicit label-to-(flux,charge)
witness and complete scalar data. It checks the declared construction relation,
not category validity or physical realization. Read a completed category through
`category_input.export_category_input` first and retain its evidence root.
The tested known parameter is `pointed_quadratic.Z3_Z3.build_parameter([0,0],1)`;
the existing category writer owns its verification and retention. Use fresh
external output directories for generated views and proposal files. This sample
has no live proposer CLI, discovery campaign or selected new numerical study.

## Running claim-scoped science

Before invoking a flat `prototype/*.py` or non-live Julia driver:

1. identify its named claim in a test, ADR, task, or dated report;
2. verify its source lifecycle and transitive source closure;
3. freeze exact inputs, output root, commit/tree, runtime, and expected terminal
   artifact;
4. distinguish a control from a real scientific observation; and
5. choose the applicable validation level under the
   [governance contract](REPOSITORY_GOVERNANCE.md#gate-applicability-contract),
   including the changed proposition's known dependencies.

Claim-selected checks remain directly executable; they do not need another
machine-readable selector. From `prototype/`, use the configured Python for
the applicable test: `db_schema_test.py` for data contracts,
`trace_form_independent_test.py` for independent trace-form qualification,
`negative_test.py` for axiom perturbations, `metamorphic_test.py` for
relabel/gauge/conjugation controls, and `rung0_differential.py` for the
Python/Julia based-ring differential. DSH changes use
`./scripts/dsh_bundle_vitest.sh` from the repository root. These examples are
not an exhaustive dependency list or an instruction to run them all on every
push; the selected claim determines the complete affected checks.

Do not infer a current command from a historical README paragraph. Git and
dated reports preserve old execution recipes; they are not necessarily
supported now.

For a selected AnyonWiki shipped-F/R candidate, use
`prototype/export_spec.py <ring-id> <fresh-spec.json> <cat-id>` with explicit
source identifiers. The exporter refuses existing outputs and guarded repository
scientific state before reading the source. Both N-only and numeric-category
inputs use the same output boundary. Its high-precision recognizer proposes exact algebraic
values; it does not prove equality with the decimal source. An N-only export
or any unrecognized F/R entry is not a complete category. For complete supplied
specs, the native `prototype/jl/verify_batch.jl <spec-dir> <fresh-verdicts.json>
--write-once` checks every input with the existing exact classifier. The input
directory must contain only the selected specs, not manifests or old outputs.
Use the configured Julia project, fresh external outputs and the same
known-long admission rules. A classifier result alone is not current search
retention, category identity or an external-source-error claim.

To compare a finite multiplicity-free based-ring window with the configured
AnyonWiki source, use the current released `rings/` tree and a new external
report:

```sh
"$AUTOTQFT_PYTHON" -B prototype/enum_reconcile.py rings 1 4 \
  --output <fresh-external-report.json>
```

The tool checks the released canon and independently reconstructs the source's
complete canonical keys. The rank interval must be nonempty, positive and
covered by that canon. Source duplicates and both mismatch directions remain
in the report; a mismatch returns exit 1. Invalid inputs and operational failures
do not publish a successful comparison. It never rewrites the historical
`prototype/fixtures/enumerator_reconciliation.json`. Matching N sets is not
complete F/R reproduction or category equivalence.

Current external work uses source-native occurrence accounting and the
claim-selected exact modular-datum comparison. Numerical diagnostics share
`prototype/db_numeric_categories.py`: `run_corpus(root)` accounts for every
source record and S block, while `verlinde_N(S)` only proposes an integer
tensor at its declared tolerance. The duplicate calibration writer and old
S/T-to-`spec@v1`/expected-sidecar CLI are retired; their original results and
producing source remain historical evidence, not current search inputs.
Complete search candidates use
`autotqft.backends.category_execution` and original category records. Do not
substitute a T fingerprint for an exact S/T comparison or category equivalence.

The old automatic corpus export/chunk/retry/aggregate/round-trip campaign and
its historical classification-tag interpreter are retired as one protocol.
Revision `762995f1` preserves that campaign and its qualified controls; old
reports and completed databases are unchanged. Its comparison meant exact
derived T versus admitted rational candidates, not exact decimal-source
identity, S, or category equivalence. Replaying that historical report requires
its producing source, not a permanent compatibility layer on current main.

### Finite based-ring enumeration and canon

To check the complete retained rank-1--7 canon from the repository root:

```sh
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -B -m autotqft.search.rings canon-validate
```

This read-only command checks every recorded member and its based-ring
mathematics; it does not launch Julia, enumerate new rings, resume a campaign
or require the historical source/runtime. Its 115-ring result is N-only
finite coverage, not complete categories. `canon-build` and `canon-promote`
are separate writer operations, not alternatives for reading or repairing the
original canon, and require the corresponding publication authority.

The multiplicity-free L0 enumerator uses one Python command,
`python -m autotqft.search.rings` with `PYTHONPATH=prototype` and the configured
exact Julia environment. Set `JULIA_VERIFY_PROJECT` to the running source's
`prototype/jl` directory (keep reusing the qualified package depot); the plan
records that source's Project/Manifest, not another worktree's configuration.
Its `run` action uses the qualified incremental
associativity/partial-canonical kernel. The separate `run-incremental-v3` and
older `run-partial-v2` commands are retired, not compatibility aliases; old
candidate attempts use their producing Git revision (`9fdcc73c` retains the
last dual-profile implementation). `run` takes a positive rank, fresh external
root and `--code-snapshot`, with
optional `--prefix-depth` and `--operational-max-new-subtrees`. A positive
subtree limit leaves all other units pending; zero disables it. Set
`JULIA_NUM_THREADS` for disjoint-subtree concurrency (default one); the selected
runtime is recorded in each new plan. The child excludes external-source inputs
and uses `JULIA_LOAD_PATH=@:@stdlib`. `replay` freshly executes every subtree;
`status` checks saved units without computing new ones. Resuming an attempt
requires its bound source/runtime, while completed canon reads do not require
today's implementation hashes. The same command retains `build`, `validate` and the
`canon-*` release/read actions; no forwarding Julia campaign or separate test
fixture command remains. Apply the heavy-run rules before a real large window.

For a fresh scientific comparison across execution environments, use
`compare-replay <original-complete-campaign-root> --code-snapshot <current-clean-commit>`
from the current frozen source. It reuses the existing partition/subtree
executor and computes the **entire** recorded workload, including empty
subtrees; it does not skip prior results. The mathematical cover must agree,
but source/runtime and execution-envelope identities may differ. The JSON
report on stdout includes the new attempt, complete leaf/counter equality and
any differing subtree IDs. It does not write into the original root, grant
exhaustion/release authority or broaden resume. `plan_id` remains the complete
attempt-document identity; no additional hash protocol is introduced. A
partial campaign or a failed comparison computation remains a nonresult.
Original v1 plans without runtime metadata remain eligible for this full
read-only comparison, not for continuation under the new implementation.

The frozen category cohorts use one current command:

```sh
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -m autotqft.search.bounded_scalar \
  --rank 2 run --output-dir <fresh-output-outside-repo>
```

`--rank 2` selects all three released rank-one/two rings; `3` all four rank-three
rings and `4` all ten rank-four rings. This selects a frozen target, not an
operational rank cap or census claim. Rank3/rank4 are known-long routes: follow
the safe-copy, observation and admission rules below before running them.
Use `validate <result-file>` instead of `run --output-dir ...` for a completed
result. Reading checks its recorded evidence, never equality with current code.
For an interrupted run only, add `--prior-dir <unfinished-output>` to a fresh
`run`. Recovery imports complete ring producer closures under the same inputs,
selected producer/control sources and runtime, then freshly verifies them.
Incomplete rings are recomputed; partial algebra and verifier state are not
resumed. New rings share one proposer/verifier process pair. The cohort-v1 and
rank-four-resume-v2 protocols are retired; their producing revisions remain in
Git, and their completed outputs are not rewritten for this command. The older
intent/batch/terminal attempt protocol likewise uses its qualified pre-cut
reader at `ad96207a`. Current attempts retain `request.json` and one original
complete batch; no separate terminal graph is needed. Do not feed old protocol
outputs to the new unfinished-run recovery path or rewrite them to fit it.

For an explicit finite scalar F-domain request, the existing Python entrypoint
`autotqft.search.scalar_attempt.supervise_scalar_fusion(..., full_domain=True)`
defaults to the full-ideal atlas. Select `coverage_method="main_slice"` to
request the witnessed main-slice plus all pivot-zero strata method. Both use
the same archive-before-verification chain. Every returned point is retained;
an unclosed cover returns no coverage certificate and proves neither emptiness
nor exhaustion. A full-atlas fallback is a new explicit request, preserving
the preceding batch, not an invisible retry or a current-code lock on old data.
Actual object verification, C8 replay and any quotient remain separate calls.
The new route's qualification status is recorded in the execution-owner report.

The optional direct R tool takes mathematical input:
`autotqft.completion.scalar.propose_scalar_braiding(nf_reference, nf_bytes, ...)`.
It accepts complete exact scalar N/F, not a proof execution or research record.
Use `prepare_scalar_braiding` with the same two inputs when separating request
preparation from execution. Input bytes remain original; output is an untrusted
complete return, not a validity or coverage claim. Direct callers can verify
complete returned N/F/R with the independent category operation, or reuse a
proved N/F parent through its explicit product boundary.

The optional archived-attempt workflow binds the original positive F proof
separately in its attempt record. Each archived verification exposes
`.category_record`; summaries retain those complete original bytes.
C8 takes `category_records_by_proposal_id` for every counted point and the
original NF record bytes in `domain_evidence_by_id` beside the mathematical
domain. The candidate names that proof as `fusion_parent_record`.
These are proof premises, not additional solver inputs.

`execute_scalar_braiding_global_quotient(coverage_groups)` consumes exactly the
positive pair union in its C8 evidence. `terminal_braiding_partition` takes
explicit `(original_subject_reference, CategoryRecord)` NF pairs, the positive
coverage groups, empty-locus evidence, and any joint quotient. It accounts for
these supplied parents only; neither function needs a second family registry.
Current ordinary returns can be read without proof or research owners.
Older receipt-bearing solver/attempt formats remain at their producing revision;
completed original evidence is not rewritten or admitted into unfinished-run
resume. This is an optional tool migration, not a required agent research path.

## DeepSeek Harness surface

The proposal host is the external DeepSeek Harness (`dsh`), pinned by
`.agents/skills/deepseek-harness/references/pin.json`. Everything about
building, launching, and testing it is owned by
[integrations/dsh/README.md](../integrations/dsh/README.md) and its
[operator guide](../integrations/dsh/docs/OPERATOR_GUIDE.md). In short:

```sh
source .autotqft/env.local
export AUTOTQFT_DSH_BIN="$AUTOTQFT_WORK/../dsh-cli/node_modules/.bin/dsh"   # the pinned CLI, machine-local
(cd integrations/dsh && corepack pnpm install --frozen-lockfile && ./node_modules/.bin/tsc -b)
node integrations/dsh/packages/bundle/lib/launch.js --mode run --program finite-symmetry \
  --route relay-openai --model <model> --effort high --slots 4 \
  --run-root "$AUTOTQFT_WORK/dsh-runs/$(date +%Y%m%d-%H%M%S)" "<task>"     # explicit reviewed question, inside tmux
node integrations/dsh/packages/bundle/lib/launch.js --mode web --port 3080 --program stacking \
  --route relay-openai --model <model> --run-root "$AUTOTQFT_WORK/dsh-runs/web-$(date +%s)"   # browser surface
python integrations/dsh/e2e/dsh_e2e.py --model <model> --route relay-openai --effort high   # interactive end-to-end test
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" scripts/dsh_yield_report.py "$AUTOTQFT_WORK/dsh-runs"   # yield by method label
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" scripts/dsh_allocation_controller.py --program finite-symmetry "$AUTOTQFT_WORK/dsh-runs"   # allocation per ADR 0051 D3
```

The report and allocation controller recursively scan the supplied parent
directories without a fixed depth cutoff. Overlapping roots and filesystem
aliases select each manifest path once. A manifest or existing `launch.json`
is a run boundary, so artifacts/staging are not searched as additional runs;
select an actual nested run's root explicitly when needed. Explicit web-mode
launches are outside one-shot accounting. The report lists missing/invalid
terminal manifests under `unaccounted_runs`, with `selected_run_count` and
`manifest_intake_complete`; unknown attempts/cost are not zero and missing
accounting does not imply that a run has stopped. Such a selected run prevents
automatic allocation changes unless its launch explicitly names a different
program. A nonexistent/non-directory input root is rejected. This does not
discover starts with no launch/manifest record, deduplicate copied run trees,
or measure unavailable provider/research cost; it never synthesizes a terminal.
Keep each run's existing `worker/ledger.json` with its manifest. Candidate
counts cover emitted artifacts; `proposal_occurrences` also counts recorded
parameter/read failures. Missing or contradictory accounting is reported as
unknown, never zero; old missing method labels remain unattributed. Allocation
uses all recorded attempts in its yield denominator, including failures, but
only actual verified terminal outcomes satisfy its evidence threshold.
Incomplete attribution/accounting or mixed run-method labels retain the
calibration split. This does not change the host's emitted-candidate budget
or remint historical manifests.
`validation_cpu_seconds` counts worker plus child CPU for every allowed
validation, including retries and nonresults. It supplies the allocation
tie-break at equal yield; missing measurements keep that comparison in
calibration. `verifier_cpu_seconds` remains the child-process-only diagnostic.
Allocation uses each candidate's final recorded disposition once, while the
yield report counts all requests. Neither view rewrites prior retained proofs.

### Theory reconstruction development checks

These are development checks, not a research launcher or a new runtime harness.
Follow the [successor construction procedure](design/theory-development-execution-plan.md#construction-procedure-for-the-successor);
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
[execution-inheritance audit](reports/theory-p1r-owner-handoff-2026-09-30.md#execution-inheritance-audit-and-construction-correction--2026-10-05).
When implementing the successor, extend the existing tests for strict-unit
encoding, ambient-policy independence, actual backend/source selection and
public N-input normalization, alongside their adverse controls. Do not label
the prior ad-hoc reproductions as maintained regression coverage. Inspect the
actual selected path as well: copied policy can survive both import isolation
and the listed passing tests. No new runner or per-edit gate is needed.

### Generated category method research

Use `--program free-exploration` for symmetry constructors and generated
methods under one budget, or `--program method-development` for methods
alone. The existing
[runtime skill](../.agents/skills/program-method-development/SKILL.md)
owns the propose/run/validate/feedback/revise loop; its `describe` tool
supplies the actual statement, coordinate conventions and effective limits.
These are the current hosted high-rank/genuine-multiplicity research options,
not the required successor entry or the definition of all theory research.

A person, script or external agent may invoke the same documented headless
entry. It needs no browser or project-internal operator agent. The launcher is
shared across roles, but these two programs expose category research only;
they do not merge lattice/numerical tools or contexts. The selected question,
allowed inputs and execution grant define the run. The
[host boundary](design/theory-development-execution-plan.md#theory-research-and-the-dsh-adapter)
separates this operational setup from the independently usable mathematical
tools and products; using the launcher does not make its protocol a core API.
The [later entry design](design/theory-development-execution-plan.md#research-entry-and-route-choice)
keeps route choice with the human/research agent and leaves domain-local versus
shared placement undecided. These operating commands do not settle that choice.

The [product boundary](ARCHITECTURE.md#research-products-and-maintained-tools)
separates experimental source/results from maintained tools and independent
category proofs. Current method versions and experiments live under the Worker
root's `method-experiments/`, with the existing ledger recording their links.
The selectors below permit inspection and untrusted reuse, not installation in
the core or automatic qualification. Preserve actual generated source and needed
evidence when retiring a run; a summary or Git history cannot replace uncommitted
method bytes. Follow the [work-unit storage lifecycle](#close-completed-work-without-retaining-every-working-copy).

Choose a specific mathematical question, the complete output profile, selected
inputs, measured/estimated complete-path cost and an ending condition before
launch. Reuse qualified work where it answers that question. A research run
need not produce a new category or solve arbitrary fusion rings; hypotheses,
exact counterexamples and typed nonresults remain useful at their actual scope.
Use the [local route configuration](#local-codex-login-for-model-tests);
do not put credentials in the question, source or run directory.

From the selected checkout, in the computation's named tmux window:

```sh
source .autotqft/env.local
# Set research_question to the selected mathematical question, not a generic
# instruction to keep searching. Select optional input roots and grants below.
node integrations/dsh/packages/bundle/lib/launch.js --mode run \
  --program free-exploration --slots 4 \
  --run-root "$AUTOTQFT_WORK/dsh-runs/method-$(date +%Y%m%d-%H%M%S)" \
  "${research_question:?Set the selected mathematical question before launch}"
```

The launcher uses the local route/model/effort selection. Known-long work
requires a suitable frozen source and meaningful internal progress under the
[heavy-task rules](#heavy-computations); an empty/new run root does not
freeze the checkout. `--slots` bounds proposal allocation, not rank or
multiplicity. Every admitted method input, including execution or intake
failure, consumes a slot; the default validation budget is one per slot.

Select inputs without copying databases or opening the host filesystem:

- `--retained-roots a:b` (or `AUTOTQFT_RETAINED_ROOTS`) selects parent
  directories of retained results/proofs. Use
  `autotqft_method_development_list_retained` to obtain the selected
  result/receipt IDs in method-only or free-exploration sessions. Stacking and
  gauging expose the same shared listing. Optional `include_structure=true`
  adds exact fusion and applicable braiding diagnostics; full data reach the
  method through `input_files`, not the catalogue response. Unreadable inputs
  remain explicit nonresults, not absent categories.
- `--method-roots a:b` (or `AUTOTQFT_METHOD_ROOTS`) selects earlier run roots
  for source/report inspection, selected report inputs, derivation or unchanged reuse. It is not a
  required memory system or a qualification of the methods.
  Use the exact `method_root` selector returned by `list_methods`. Distinct
  run roots named `worker` are distinguished as, for example, `first/worker`
  and `second/worker`; unique basenames remain short. These selectors address
  the launch's authorized roots, not arbitrary host paths. No directory
  rename, data copy, extra registry or new authorization syntax is needed.
- `run_method` / `apply_method` `input_files` maps flat JSON filenames
  other than `parameters.json` to those IDs or to this run's selected report
  experiment paths. For an authorized earlier report, use
  `input_files={"prior.json": {"method_root": "listed-root-name", "report_path": "recorded-experiment-path"}}`.
  The report is read in place, then its original bytes are supplied to the
  confined call; no method execution or category re-verification is involved
  in reading it. Root permission is required even when reusing another method.
  Retained inputs are `{spec, ...}`, preserving any recorded
  `splitting_basis`, `coefficient_coordinates` and `near_group_source`.
  A full result also exposes its recorded construction basis if its proof
  selected neither a basis nor a near-group source; a proof-only root cannot
  supply absent construction data. None of these inputs inherits validity.
  Damaged optional `CONSTRUCTION.json` is reported as unavailable by the public
  reader; independently proved data and required proof witnesses remain
  readable. Explicit construction/representation selection still requires its
  own readable, bound record. Damaged category proof is never ignored.
  Read `value['spec']`; absent auxiliary inputs are not regenerated.
  Small per-slot parameters remain bounded at 4,096 bytes. Reports keep their
  own JSON shape and have no mathematical authority.
- To pass recorded construction modules separately, use
  `input_files={"modules.json": {"result_id": ID, "component": "representation_data"}}`.
  This reads the existing group/module/fusion-basis object unchanged; ordinary
  ID selections keep the `{spec, ...}` shape. Missing records are unavailable,
  not reconstructed. These are research inputs, not a categorical symmetry
  action or proof; do not return them as a verifier auxiliary input.
- For finite-dimensional tensor bases, Python methods can call
  `autotqft_method_kit.tensor_basis()` and then `recouple(...)` to construct
  full nonunit F/R. `describe.conventions.tensor_basis` gives the signature,
  exact matrix/field conventions and optional associator. This loads the
  method's frozen shared helper, not the host repository; SymPy is needed only
  if selected. Assemble a complete spec from the resulting data and validate
  it normally. Caller-specific premises and encoding are not inferred.
  The same module exposes `reynolds_basis(...)` for finite-action intertwiners;
  `describe.conventions.reynolds_basis` specifies action order, projective
  inverses, grading-compatible seeds and normalization. Establish the complete
  Hom dimension and check all returned maps/decompositions. It replaces copying
  an averaging implementation into a method, not those premises or verification.

State what information was supplied. Select retained and method roots under
the study's information boundary: internal storage, confinement and a tool's
`source_blind` access class do not make literature-derived inputs source-blind.
The ordinary category writer defaults to `research`, not a discovery claim;
its optional source modes are declarations, not an information-content audit.
A parent's proof does
not transfer to changed output. Reuse requires a fresh launch grant and fresh
category verification; explicit withdrawal prevents unchanged application, not
inspection or a reasoned derivative.

The launch owner may set `AUTOTQFT_METHOD_EXECUTION` to JSON with required
`backends` (a nonempty subset of `["python","julia"]`), `seconds`,
`memory_bytes` and `output_bytes` (positive integers). For example:

```sh
export AUTOTQFT_METHOD_EXECUTION='{"backends":["python","julia"],"seconds":180,"memory_bytes":4294967296,"output_bytes":8388608}'
```

Set it **before** the launcher. These example 3-minute/4-GiB/8-MiB limits
are per method execution, not host limits or a recommended allocation for every
matrix problem. Omission keeps Python-only 60 seconds/2 GiB/1 MiB;
each call's `seconds` defaults to `min(30, grant)`, and cannot raise the grant.
Runtime probing, preparation and confined execution share this wall budget;
an exhausted budget cannot start generated code. Process cleanup may take a
small additional time. Missing or malformed runtime observations are execution
nonresults, not category rejections.
For a `resource_stop`, read `reason` and the recorded execution: they distinguish
observed wall, sampled RSS/temporary storage, output allowance and CPU/file-size
signal stops. Signal diagnostics name the configured allowance, not a measured
proof of exhaustion. An unexplained `SIGKILL` is not evidence of an out-of-memory
condition. Missing historical causes stay unknown; reading them does not rerun
or rewrite the experiment.
Optional `max_literal_degree` and `max_literal_bits` default to 64 and 256.
A complete degree-128/393-bit output needs at least those larger literal
limits and enough output space for its full spec and auxiliary inputs.
Use `describe.execution_grant` and `describe.limits` before execution.
Category statements separately declare `max_rank`; there is no hidden
rank-16 ceiling. None of these operational bounds is a mathematical limit.

These grants apply only to category method research, not exact verification
or lattice/numerical execution. Julia additionally needs the configured
`JULIA_BIN`, `JULIA_VERIFY_PROJECT` and explicit `JULIA_DEPOT_PATH`.
Generated Python/Julia uses only the supplied files and advertised installed
libraries: no network, child processes, package installation, host checkout,
credentials or writes to trusted source. The optional Python kit and Julia
codec, field and construction helpers perform mathematics and assembly, not
verification. For a finite-abelian near-group source, follow
`describe.conventions.native_near_group_construction`: the recorded constructor
accepts the exact source document and emits complete normal-gauge N/F through
`SpecIO.matrix_spec`. Return the spec and applicable auxiliary source/coordinates,
then call ordinary `validate`. No host verifier is included or imported by the
method. Reuse keeps the selected version's actual helper files, not today's
bundle. No backend failure permits an unrestricted fallback. Select the
method grant from the execution host's actual authorized resources and the
aggregate concurrent workload, following the [time-first resource policy](#memory-budget-and-host-safety).
There is no repository-wide memory amount. The explicit per-method grant
remains an execution boundary, distinct from a resource estimate or the
host's capacity; changing it is a launch-owner decision, not a permission
the generated method can grant itself.

Both languages have disposable private `HOME`/`TMPDIR` storage for ordinary
installed-library work. It is not a result channel: only declared outputs are
returned, and the private area is removed after success or failure. Its sampled
disk charge shares the existing per-file output-byte ceiling (at least 4 KiB
per entry); exceeding it is a resource stop, never a mathematical rejection.
Inputs, installed packages and the host remain read-only. Selecting a Julia
project selects its already installed packages; it does not permit installation,
network access or child processes. Qualify a selected optional package through
the actual confined method before relying on it. Confined Julia uses
`--compiled-modules=existing --pkgimages=existing`: compatible installed caches
may be read, but this call does not create or update them. A disposable read-only
depot view exposes package/artifact trees and the selected manifest packages'
current-runtime caches, not the whole host depot. Unexposed or absent caches
fall back to in-process source compilation under the same deadline and limits;
no precompilation child or unrestricted retry is permitted. Execution records
report `package_caches=existing_read_only`; this is runtime policy, not proof
that every import hit a cache, a science-result cache or attempt resume.
Install/precompile environments outside research execution when needed.
Use one selected project with the normal exact-verifier dependencies plus the
research library; the operator
must not need to switch projects between proposal, construction and validation.
Import only the library needed by the method. An umbrella package that starts
unneeded external tools is not a reason to expand execution permissions.

The shared Worker bridge waits up to 30,000 ms for a request's result by
default. This is an **observation wait**, not a scientific computation deadline.
A longer operation returns `kind: worker_operation` and its identifier. Use
`autotqft_operation` with `action: wait` (optional `wait_ms`, default 60,000)
or `action: status` to retrieve that same result. Omit the operation only with
`status` to recover the current or latest operation after losing its reply.
Read-only status sampling itself respects the observation limit and cancellation,
including while waiting for the transport lock. A zero wait makes one bounded
status sample without polling. An unavailable sample leaves the original
operation intact; it does not establish computation failure. A positive wait
retries unavailable samples within that same deadline; cancellation covers both
the status subprocess and the retry wait. Synchronous callers use the same
observer, not a second retry loop. Retained completion remains readable even
when process observation is unavailable. Repeated observation
neither re-executes the calculation nor charges another proposal/validation attempt.
An already busy Worker refuses new calculations before admission; it does not
quietly execute an expired queued request later.
Once submission begins, cancellation waits for admission to be resolved. Mutating
controls cannot be abandoned like read-only status queries. If a submission reply
is lost, the transport checks the original operation against the same method and
arguments before delivering its retained receipt; changing that request under
the same identifier remains invalid.

`action: stop` explicitly requests interruption at the scientific Worker.
It reports `stopping` until dispatch and its native-child cleanup have returned.
Stopping is an operational nonresult, never category nonexistence or invalidity.
A completed proof retains its own mathematical authority. Native code must
return control or respond to interruption for cleanup to finish; the adapter
adds no automatic force-kill deadline.
If signal delivery fails after recording `stopping`, repeat `stop` for the same
operation. Delivery is retryable; the Worker consumes the interruption once,
so repeated signals cannot interrupt native-child cleanup or result publication.
Only the current attached connection may interrupt running work; a released or
replaced connection cannot stop its successor's operation. Completed-result
retrieval remains read-only and does not require a live execution owner.

The Worker runs in its own local tmux session. Releasing the DSH connection or
losing inference does not kill admitted work. After completing it, the Worker
exits when its connection was released or its owning client has exited.
The original reply and scientific evidence remain readable. A connection can
reattach to a live Worker, or read completed replies after it exits. Starting
new work after exit requires a fresh research invocation; this is not an
automatic restart of interrupted mathematics or full conversation recovery.
Machine shutdown is outside tmux durability. Original evidence and the exact
source/environment must be checked before any replacement calculation.

Operation completion and owner health are distinct. Local transport status reports
`owner_state`: `running`, `closing`, `closed` or `failed`. A closing owner no
longer admits work, even while its process is cleaning up. An unexpected idle
exit does not erase an already completed result, but is not ordinary disposal.
The read-only `owner_alive` observation separately reports whether the recorded
process identity is still alive. A terminal cleanup record alone does not prove
process exit. Final joining waits for actual exit, including after failed cleanup,
without replacing that observation with a fixed sleep or a second PID-only check.
The accounted surface settles accepted work before numerical supervision,
including follow-up turns, and joins the writer before sealing its manifest.
If status observation is unavailable it waits rather than freezing a potentially
changing ledger. This is observation retry, never automatic scientific rerun.
Startup passes the filtered environment over a private one-use Unix socket,
not tmux command arguments or a retained environment file.
The adapter selects the configured Python command once from the caller's PATH
and checkout, preserving virtual-environment symlinks. The selected path is used
for both startup and subsequent controls; tmux's server PATH does not choose a
different runtime. Startup diagnostics enter `worker.log` before the scientific
module loads. A missing command or confirmed early process exit reports a
startup failure; unavailable observation alone does not establish an exit.
The 30-second readiness wait bounds only the caller's wait. Disposal still owns
eventual startup and connection release; it waits for actual startup or confirmed
failure and retries a failed detach for that same connection. Finalization and
explicit disposal share this release operation. A later connection cannot be
released by retrying an older connection's detach. Cleanup can therefore remain
pending while startup or release is unavailable; it must not falsely report
completion or terminate accepted science to meet the observation limit.

The local control entry is `python -B -m autotqft.worker_transport <run-root>`;
it reads a JSON action from stdin and returns exact JSON. A read-only example
is `{"action":"status","operation":"<operation-id>"}`. Access is rooted in
the selected research directory; the model-facing tool cannot choose another
role's directory. Pending operations live in `worker/active.json`; completed
replies live in `worker/operations/`. These are delivery records, not category
proofs or an additional scientific database. `worker.log` retains progress.

The existing `--dsh-patch <file>` startup overlay can set `requestTimeoutMs` on
the `autotqft-worker` row. Preserve that row's interpreter, checkout, run-root
and program bindings. Changing it changes how long a tool waits, not the
allowed mathematical computation. Method execution grants and
`--identity-budget <seconds>` retain their own explicitly scoped semantics.
See the [implementation and acceptance boundary](reports/shared-host-lifetime-2026-10-09.md).

For category output choose `complete-exact-nf-presentation@v1` or
`complete-exact-nfr-presentation@v1`, scalar or matrix. Supply every required
coordinate, including zeros and multiplicity indices. Complete data are
verified, not solved again. Optional matrix inputs expose only their
[qualified mathematical reductions](design/multiplicity.md#complete-splitting-basis-certificates);
they do not omit F/R or grant acceptance. For analysis alone use
`untrusted-research-report`, without `max_rank`; read a selected body through
`feedback(report_reference=...)`. It has no category verdict.
For `feedback` or `read_method`, select the returned short experiment `reference`
within the named method/version, such as `v0001/0002`. For `input_files`, use the
full returned experiment `path` and authorized root as described above; these
selectors have different scopes and are not interchangeable.
Empty optional `method_root`/`report_reference` strings in `feedback` and
`read_method` mean absent; an empty `selected_partition.candidate_record_ids`
selects no partition. Supplied profile/method names must still be valid;
nonempty selections must belong to their authorized method/version.

`read_method(report_reference=...)` reads the selected report and its history
without opening or returning source/helpers by default. Set `include_source=true`
to retrieve those execution inputs too. Without a report selection, the default
remains source inspection; `include_source=false` requests history alone.
`source_included` records the choice, and omitted source/helper keys mean not
requested, not missing. Unavailable code cannot block an intact report, but
source inspection and actual execution/reuse still require the recorded inputs.

`feedback`, `read_method` and `list_methods` accept `start` (one-based, default
1) and `limit` (default 16, maximum 32). Each returned collection has a
`<collection>_page` with `start`, `returned_count`, `total_count` and `next_start`.
The same request pages each collection independently: feedback has experiments
and matrix comparisons; the method index has local methods, prior versions and
`unavailable_methods`. An unreadable index is reported with its permitted root
selector, name and error type; it does not block unrelated methods or confer
availability on the damaged one. Reading or applying a selected method still
requires that method's actual inputs.
A position beyond a collection's end returns an empty page. These are row
positions, not experiment ordinals, which can have gaps. Follow the required
pages; outcome counts and selected-partition membership always cover the full
method/version. `report_reference` takes the experiment's short `reference`
(for example, `v0001/0002`), overrides only experiment paging and returns that
one experiment with its selected report. This differs from `input_files` or
witness selection, whose `report_path` takes the full experiment `path` within
the authorized root. Failure diagnostics are read only
for experiments in the response. Paging does not bound an explicitly selected
report body or source text, impose an experiment quota or alter saved records.

Read complete verification and identity separately. Category-program
`validate` returns the complete proof without computing identity. To identify a
scalar braided result, call that program's `identify` with the returned
`validation_ordinal` and optional positive `seconds`. It reads the original
proof, including on retry, and never repeats completion or verification.
The existing validation-call budget covers both operations; validation-row costs
include its subsequent identity work. A stopped identity calculation leaves the
complete category usable. A complete matrix proof
with unresolved identity remains usable category evidence; the method-yield
report calls it `complete_verified_identity_unresolved`, not distinctness or
novelty. Missing-coordinate feedback identifies incomplete data, not a
nonexistence theorem. Only the original bound `DISPROVED` verification
supplies a mathematical counterexample; contract or resource failure does not.
Feedback reads original retained failures, including nonresults, without
another algebra run. Its `diagnosis.first_failure` may describe an unbound
auxiliary premise or an operational failure, not a failed coherence equation.
Coefficient-coordinate loader failures carry the bounded cause in the retained
kernel, `validate.reason` and feedback, without host paths or a traceback.
The category was not evaluated: correct the optional coordinates, or omit them
when default arithmetic supports the exact values. Native failures still
terminate the verifier process; no later request or completed batch prefix is
accepted from it. `read_method` includes recorded diagnostics, not new algebra.
Use [category handoff](#category-program-handoff) for the complete output and
its actual physical-interpretation status.

The final `autotqft-dsh-run.json` accounts for a one-shot session; it does not
prove a category. Its absence means accounting is unavailable: check whether
the launch is live, interrupted or web-mode (which writes no such manifest).
Do not discard original proofs or infer a mathematical failure from this.
Agent source, assertions and reports remain untrusted. Qualified verification
and evidence owners retain their own scientific authority; neither host
completion nor a positive proof grants product/database release.

### Operator surface

The web-only `operator` role shows every run root, prepared task and retained
category under the scanned directories, prepares the next role's input through
the existing writers, and starts that role only after a human clicks **Allow
once** in the browser. It is an operations helper with no scientific authority.

```sh
mkdir -p "$AUTOTQFT_WORK/operator-policies"      # numerical-side policy JSON files, chosen by name
node integrations/dsh/packages/bundle/lib/launch.js --mode web --port 3081 --program operator \
  --operator-roots "$AUTOTQFT_WORK/dsh-runs" --operator-policies "$AUTOTQFT_WORK/operator-policies" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/operator-$(date +%Y%m%d-%H%M%S)"
```

Dispatched roles run `launch.js` in their own tmux sessions
(`autotqft-<program>-<stamp>-NNNN`, windows `compute` and `progress`) with the
operator launch's route, model and effort, under
`<run root>/operator/runs/`. Set `AUTOTQFT_NUMERICAL_POOL` so numerical
dispatches connect to the shared pool. Optional `AUTOTQFT_JOB_MEMORY_BYTES`
and `AUTOTQFT_JOB_THREADS` supply explicit per-job ceilings; omission leaves
those ceilings absent. `AUTOTQFT_JOB_REVIEW_SECONDS` sets the review interval.
The inventory reads current formats only; older run roots are listed as
`unreadable`. See the [operator guide](../integrations/dsh/docs/OPERATOR_GUIDE.md#24-the-operator-surface).

### Category-program handoff

Inspect a category program's actual run before explicitly selecting one of its
retained validation ordinals. `AUTOTQFT_CATEGORY_RUN` names that run and
`AUTOTQFT_RESEARCH_BRIEF` names an English proposal brief. Set
`AUTOTQFT_VALIDATION_ORDINAL` to the selected entry reported by inspection.

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.category_handoff inspect \
  "$AUTOTQFT_CATEGORY_RUN"

"$AUTOTQFT_PYTHON" -B -m autotqft.realization.category_handoff prepare \
  "$AUTOTQFT_CATEGORY_RUN" --validation "$AUTOTQFT_VALIDATION_ORDINAL" \
  --profile strict-pointed-v4-positive-ribbon@v1 \
  --brief "$AUTOTQFT_RESEARCH_BRIEF" \
  --output "$AUTOTQFT_WORK/lattice-task-01"
```

Success produces a normal lattice-proposer task with complete category data,
a separately checked interpretation and the original category-run feedback.
For a compatible complete V4 input with nontrivial associator or imaginary
braiding phases, select `--profile pointed-v4-fourth-root-positive-ribbon@v1`.
The strict profile and its historical interpretation remain available.
For general finite abelian pointed input, including non-self-dual objects, use
`--profile pointed-unitary-positive-ribbon@v1`. This requires complete scalar
N/F/R and checks unit-modulus coordinates in the supplied identity metric.
The [profile contract](design/category-proposal-input.md#category-evidence-is-not-yet-a-physical-target)
declares its paired S/T convention and nonclaims; it does not search for a new
gauge, select a numerical plan or disclose a target to blind analysis.
The developmental `--profile self-dual-scalar-positive-cups@v1` selects the
bounded self-dual scalar interpretation. It requires the supplied positive-cup
gauge and checked unitary vertex metrics; review its
[qualification and remaining limits](reports/self-dual-interpretation-results-2026-09-13.md)
before selecting it for a study. A profile is not inferred from a category name.
`--profile self-dual-scalar-positive-ribbon@v1` additionally admits either
normalized self-dual indicator sign under the reviewed identity-metric unitary
premises. It retains those indicators and the complete category proof binding;
the default and earlier profile outputs stay unchanged. See the
[optional-profile receiving](reports/self-dual-ribbon-receiving-2026-09-16.md).
Use it with the lattice session below. Exit 3 returns a structured non-ready
category or unavailable interpretation and creates no task; exit 2 reports an
invalid or inconsistent input. A same-run duplicate remains a usable known
target. This command does not launch category verification, a model or numerics.
Preparation checks only the selected proof and its proposal join. Other ledger
outcomes are reported as unchecked; their products and optional host accounting
cannot block selection. Use `inspect` for all-proof and run-accounting checks,
including checked within-run identity comparisons. Preparation does not repeat
that whole-run audit or claim a new duplicate/first-observed comparison.
The [input design](design/category-proposal-input.md#category-program-output-to-a-proposal-task)
specifies the source joins and the interpretation's limited mathematical scope.

For a supplied/generated matrix candidate with a complete retained positive
proof but unresolved identity, select its ordinal from
`complete_category_input_ordinals`. The existing `positive_validation_ordinals`
still lists identity terminals only. Add `--allow-uninterpreted` for construction
research when the selected physical profile returns an explicit nonprediction.
This does not declare the matrix category modular, identify its center, qualify the generating method or
count a new distinct category. Failed or incomplete proofs remain unusable.

The theory producer offers
`interpret_retained_category(root, profile=MATRIX_PROFILE, witness=witness,
seconds=native_wall_seconds)` from `autotqft.realization.tqft_interpretation`.
Supply the original-presentation-bound exact Gram/twist witness and an explicit
positive native-operation budget; [the matrix input contract](design/category-proposal-input.md#supplied-matrix-unitaryribbon-interpretation)
defines their shape and scope. An optional `progress` callback receives live
native phases/counts; its failure cannot change the verdict. Runtime failure
retains a bounded stderr diagnostic tail, not a category refutation. This API
does not reverify parent coherence or write the original archive.

To call this producer during ordinary task preparation, supply a JSON witness
file through the existing entry. Set `AUTOTQFT_INTERPRETATION_WITNESS` to that
file and `AUTOTQFT_INTERPRETATION_SECONDS` to the selected positive finite native
wall time:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.category_handoff prepare \
  "$AUTOTQFT_CATEGORY_RUN" --validation "$AUTOTQFT_VALIDATION_ORDINAL" \
  --profile matrix-supplied-unitary-ribbon@v1 \
  --interpretation-witness "$AUTOTQFT_INTERPRETATION_WITNESS" \
  --interpretation-seconds "$AUTOTQFT_INTERPRETATION_SECONDS" \
  --allow-uninterpreted --brief "$AUTOTQFT_RESEARCH_BRIEF" \
  --output "$AUTOTQFT_WORK/matrix-lattice-task-01"
```

The direct `lattice_task` command uses
`--interpretation-profile` for the profile and the same two new flags. The
operator's `lattice_task` transition accepts `interpretation_profile`,
`interpretation_witness` and `interpretation_seconds`; file inputs must be
inside its configured roots. Explicit `--interpretation` output remains a
separate alternative. Naming the matrix profile alone does not supply its
witness. Nonpredictions and their supplied witnesses remain inspectable in
the prepared research task; a prepared-task continuation does not recompute
them. Native progress is written to stderr. These inputs are never added to
the blind numerical task. See the [receiving scope](reports/fullchain-matrix-interpretation-2026-10-01.md).

### Lattice research preference and selected methods

The existing task writer accepts `--preference microscopic`, `--preference exact`
or `--preference neutral`; the Python argument is `preference`, also available
on the operator's `lattice_task` preparation. Omission adds no output preference.
State the scientific purpose in the research brief. The prepared task carries
one `research_preference` text resource; `describe` exposes its value separately
from `research_policy` permissions. The same tools, decisions and evidence
standards apply to all three preferences. For new hosted research, pass the
prepared task to `research_host --proposal-task`; numerical work then uses
ordinary physical files. The retained Study-format `research_loop` has its own
older preparation/recovery interface and is not a fallback for unsupported
physical inputs.

Continuation preserves the active task preference. Importing earlier methods
or history does not activate that earlier task's preference. To change the
research objective, prepare a new task and explicitly select useful original
products. Do not edit an interrupted invocation's original inputs.

For analytical continuation, selecting a calculation record carries that
attempt's original program, inputs, outputs and failure information. The next
context can discover it through `recall(kind="programs")` and run the original
source against new explicit inputs. Renamed resource identifiers are resolved
through their original bindings. No method installation, producer conversation
or numerical implementation is needed. Execution and retention alone do not
qualify a mathematical claim.

### Local Codex login for model tests

All DSH scientific roles use the same model-selection interface in
`integrations/dsh/packages/bundle/src/launch.ts`: explicit `--model` / `--effort`
override `AUTOTQFT_DSH_MODEL` / `AUTOTQFT_DSH_EFFORT`, which override project
defaults `gpt-6-astra` / `max`. Category proposal, lattice proposal, independent
checking, numerical agents and target-aware comparison share these defaults.
Model and effort remain separate configurable values, with no model allowlist
or automatic downgrade. A replacement model may need an explicitly supported
effort; `--effort ''` explicitly requests its provider default. Inspect the
retained effective request configuration when qualifying a new model or route.
Backend unavailability or rejected effort remains an operational failure.

`--input-modalities` / `AUTOTQFT_DSH_INPUT_MODALITIES` uses `auto` by default:
the project model declares `text,image`, while other models inherit their
installed provider catalogue. Explicit `text` or `text,image` applies only to
the selected model. A replacement absent from that catalogue needs its actual
capabilities declared; DSH otherwise defaults a hand-declared model to text
and omits image attachments before inference. The ordinary launch record keeps
the declared modalities; a null value means catalogue inheritance, not a
qualified capability. Verify actual image delivery when changing the route or
model. This option neither changes the selected model nor enables unsupported
modalities at the provider.

The optional `openai-codex` route reuses a file-based ChatGPT login through
DSH's native pi-ai Codex transport. It requires no API key. Select your own
home and provider in the local shell; omission uses the project model defaults:

```sh
export AUTOTQFT_CODEX_HOME="/path/to/your/codex-home"
node integrations/dsh/packages/bundle/lib/launch.js \
  --program finite-symmetry --route openai-codex \
  --slots 1 \
  --run-root "$AUTOTQFT_WORK/dsh-runs/local-login-01" \
  'Read the program skill and describe the available proposal interface.'
```

Run inside a named tmux session, or add `--no-tmux-check` for a bounded local
probe. The same route works with the lattice session below. Home resolution is
`AUTOTQFT_CODEX_HOME`, then the existing `CODEX_HOME`, then `~/.codex`. The file
must contain a current ChatGPT login with JWT access-token expiry and account
claims. OS keyring-only logins are not imported by this adapter. See the
[official Codex authentication documentation](https://learn.chatgpt.com/docs/auth#credential-storage).

The host reopens `auth.json` for each request and supplies only the access
grant to the native provider. It does not persist credentials, expose auth files
through agent tools, import Codex instructions/history/configuration, or fall
back to an API key. The official provider endpoint is retained; ambient relay
URLs are not applied. Expired or soon-expiring tokens fail with a redacted
diagnostic. Refresh the selected login with Codex outside the run and retry;
this adapter never rotates refresh tokens or writes the source file.

Account paths, provider details, model overrides and any backup-account order
are machine-local settings. Keep them outside version control (for example
in the ignored `.autotqft/env.local`) and follow the
[local configuration boundary](PRIVACY_AND_INFORMATION_POLICY.md#local-configuration-boundary).
Use neutral run names; account aliases and their order must not appear in
reports, task records, agent instructions or remote configuration.
Never copy auth into a checkout, task
input, run home or report. An operator may retry a quota-exhausted attempt with
another explicitly selected local home and a fresh run root; there is no hidden
account rotation. Preserve the failed attempt as an operational failure.
As with other routes, custom `--dsh-patch` files execute trusted host code and
must be reviewed before use with real credentials.

## Lattice proposer session

### Lattice research storage layout

Prepared tasks and lattice/check/comparison invocations use bound references to
original scientific files. New immutable results live outside the invocation:
by default `<run>-products/<role>`, or the explicit local `--research-products`
location. Fresh task bytes live under `<task>-materials` unless its caller names
an explicit owner. Drafts and the native session remain invocation-owned.
These local locations are not model-visible scientific identifiers or numerical
state formats.

`lattice.materials` resolves local selections. Use public readers rather than
assuming every logical resource is a physical file under the task or run.
Ordinary task, method, check and feedback preparation reuses checked originals;
it does not copy the full producing invocation. A later independent read still
rejects missing or changed required evidence. Removing an invocation is safe
only after its required product/continuation dependencies have been inspected.

For an independent copy, use `lattice.materials.export(output, selected)` on the
explicit scientific closure, then reopen it at the receiver. This validates the
selected originals before publication. Do not export an entire research archive
merely to pass a candidate, derivation or report to another role. ED/MPS state
retention remains numerical-owned.


Use an existing supported retained category to prepare a fresh research input
directory. This calls the public category exporter and snapshots the full data,
brief, optional interpretation, and the existing lattice specification/schema
and authoring worksheet. For retained construction input it also stages original category
and construction artifacts. `construction-context.json` lists their actual task
resource names and points to the typed group data/checks in `category.json`.
Implementation provenance remains a reference, not accessible source code.
Historical v2 exposes its availability limit without fabricating these files.
Task preparation does not start category search or a numerical study.

```sh
export PYTHONPATH=prototype
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.lattice_task \
  --category-root "$AUTOTQFT_RETAINED_CATEGORY" \
  --brief docs/design/examples/first-open-lattice-proposal-task.md \
  --interpretation "$AUTOTQFT_TARGET_INTERPRETATION" \
  --output "$AUTOTQFT_WORK/lattice-task-01"
```

`--interpretation` is optional; its declarations retain their original evidence
status. Add selected UTF-8 text resources with repeated `--reference NAME=FILE`,
`--blind-feedback NAME=FILE`, or `--target-aware-analysis NAME=FILE`. Names are
flat `.json`, `.md` or `.txt` identifiers. Supply original frozen numerical
feedback and its separate target-aware assessment when available. The preparer
checks and binds bytes; it does not qualify those analyses or claim target-blind
execution. New input snapshots use new roots; do not modify completed inputs.

With the pinned DSH CLI, pnpm 11.7 on `PATH`, the built integration, and a
configured model route, launch from a named session or use `--no-tmux-check`
for a bounded local probe:

```sh
node integrations/dsh/packages/bundle/lib/launch.js \
  --program lattice-proposal --lattice-task "$AUTOTQFT_WORK/lattice-task-01" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/lattice-01" \
  --route relay-openai --model <model-id> --effort high --keep-home \
  'Read the prepared research task, author an explicit candidate, check and freeze it, and record your response to available feedback.'
```

The launcher selects `autotqft-lattice`, with a fresh home/session, only the
lattice skill and the tools declared by its worker. Do not pass category `--slots`,
or `--allocation`. The retired `--s1-task` is rejected for every program.

For a lattice proposer or independent-check invocation interrupted by an
inference/connection failure, use `--program lattice-proposal` or
`--program proposal-check` with `--resume-run <interrupted-run> --run-root <fresh-run>`
and the original role, model, effort and route. Do not supply a new task message. The
launcher uses the original task, checks retained records, restores drafts and
the original ordered resource catalogue, and loads the native DSH session with
its complete conversation
and original session ID into a fresh private home. It preserves the failed run
and records the continuation separately. For native PDF views, recovery checks
the transcript's retained renderer and normalized image bytes, restores the
original attachment references through the native attachment service's exact-byte
committer before
inference, and retains those bytes in the successor run. Repeated continuation
therefore does not depend on an earlier private home or invocation directory.
Missing or changed bound images refuse recovery; unreferenced partial files
are not imported. Already admitted images are neither normalized again nor
required to meet a soft compression target that the native store could not meet
originally. The PDF is not rendered again. Recovery checks and selects the
checkpoint's registered proposal revisions, responses and research units before
creating the new scientific store. Their checked bytes are restored directly;
directory discovery does not decide which work was committed. Unregistered
partial files remain in the original attempt, while editable drafts remain
available without acquiring evidence authority. Missing or changed registered
files still refuse recovery. The worker's ordered catalogue binds every complete
payload, including the entire proposal explanation and assembly notes; the same
binding reader serves downstream proposal/comparison consumers. Restoring the
original catalogue order preserves outstanding `describe` cursors. Failed
publication does not expose unregistered files in the live catalogue.

The invocation manifest binds its final worker checkpoint as well as its native
transcript. A substituted older checkpoint is refused before restoring the
scientific store. An accepted tool call whose network acknowledgement was lost
remains committed work: acknowledgement counts do not replace the checkpoint.
This recovery path requires those recorded bindings; older interrupted runs
without them use their producing revision, rather than having missing bindings
invented during recovery. Ordinary historical completed-result readers retain
their original evidence checks and do not rewrite those results.

The resumed researcher can publish the next unit at the next registered ordinal;
completed-run readers retain their strict inventory checks. Completed calculations are reused as
retained research; no partial verifier or solver state is resumed and no new
scientific authority follows. Changed inputs, corrupt evidence, a different
role/model or a completed run cannot use this recovery path. A deliberate new
scientific question still uses the existing research/feedback handoff instead.
For independent checks, the existing Worker checkpoint retains editable text
drafts and the ordered bindings of completed calculations. Recovery checks the
original request and committed material before creating the successor store;
uncommitted partial files remain in the failed invocation. A committed report
needs delivery only, so recovery does not ask the model to write another report.
Calculations, reports, lattice proposals and research decisions each commit
their completion and resource bindings together. A stopped publication therefore
restores either the preceding state or the complete new unit, including after
lost acknowledgement. Recovery includes the originally advertised input
manifest when a report cites it; its recorded scientific request is unchanged.
This does not turn a generated checker into a qualified method. Interrupted
check runs without these checkpoint fields require explicit selection of their
available material for a fresh inquiry; native recovery does not reconstruct
missing commitments from a transcript. Numerical jobs retain their independent
execution and continuation lifecycle.

The worker snapshots task resources under
`lattice/inputs`, edits only `lattice/drafts`, and freezes submissions under
`lattice/revisions`. The catalogue reader also exposes submitted versions and
lattice proposer responses. `search` retrieves public arXiv metadata with explicit
pagination; `fetch` retains article HTML/PDF and available extracted text.
The API request syntax follows the [arXiv manual](https://info.arxiv.org/help/api/user-manual.html).
These tools use no API key, cookies or inherited proxy credentials. The initial
provider is arXiv-only; it does not establish complete literature coverage.

The shared DSH tool projection includes worker range, length and collection
limits in parameter descriptions when its schema DSL cannot represent them.
The worker still validates the original schema. A rejected check-production
argument reports the actual validation reason so the agent can correct it;
rejection creates no scientific result. Follow `next_offset` through complete
resource pages. Page sizes are interface limits, not scientific selection rules.

`calculate` executes a `.txt` Python draft with explicitly copied input
resources and declared output files. The first backend requires macOS
`sandbox-exec`; other hosts return unavailable, never unconfined execution.
The selected interpreter and installed packages are trusted, read-only runtime
inputs. Use a dedicated local environment when adding optional packages; do not
modify another worktree's running numerical/theory environment. Optional
`pypdf` enables confined PDF text extraction; `PyMuPDF` enables original PDF
page viewing in the lattice proposer and check role. Install optional packages
only in the selected dedicated environment, for example
`"$AUTOTQFT_PYTHON" -m pip install pypdf PyMuPDF`. The
[PyMuPDF page renderer](https://pymupdf.readthedocs.io/en/latest/page.html#Page.get_pixmap)
runs inside the same confinement. `read(resource=..., pdf_page=0, dpi=150)`
returns a native image and its source/page metadata, with zero-based page
indices. Supported resolution is 72–300 dpi; ten million raster pixels and
the existing per-file output budget are explicit diagnostic limits. A refusal
does not reduce or crop the page automatically. DSH retains both renderer and
normalized attachment bytes under the run's `session/images`; provider request
projection may rescale again. No numerical allocation changes.
NumPy/SymPy serve proposal
diagnostics when installed. Each process has a clean environment and no network,
child-process, other-session or login-file access. It can write only declared
files under `RESEARCH_OUTPUT`; ordinary relative inputs are read-only.
CPU/wall time (at most 60 seconds), per-file output limits and a sampled 2 GiB
RSS threshold bound short diagnostics; transient RSS overshoot is possible.
These are diagnostic budgets, not production numerical budgets or scientific
coverage limits. The retained result reports its limits and nonresults.

Original source bytes, code, inputs and results are under `lattice/research`.
`write(name=..., text=..., freeze=true)` also retains a draft there without
requiring a proposal or calculation. Use it for an outcome before submission,
including a scoped stop; freeze referenced trial definitions separately.
Read result resources using the ordinary paginated `read` tool. Research
records are bound into subsequent proposal records and checked on reopen;
they have no independent-check or numerical-evidence authority. A numerical consumer
receives the [physical-only export](#physical-input-for-numerical-consumers) of a
submitted model plus explicitly prepared research hypotheses. It cannot access
an ambient run root or an unregistered proposal/feedback log.

`autotqft-dsh-run.json` records definition-invalid and definition-valid proposals
and response counts separately from category validation. All original bytes,
notes and feedback bindings remain in the run. Session completion is not a
scientific verdict. Inspect the formula/model fidelity and unresolved physical
claims before making any realization claim; a successful definition check does
not establish them.

Focused controls:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest autotqft.realization.lattice_program_test autotqft.realization.lattice_research_test autotqft.dshworker_test
cd integrations/dsh
./node_modules/.bin/tsc -b
./node_modules/.bin/vitest run
```

These commands use the already installed dependencies. In a frozen source copy
with linked dependencies, do not run installation or rebuild the shared dependency
tree while any experiment uses it. Prepare and qualify a separate runtime when
dependencies need to change; completed and running experiments keep theirs.

The composition test uses the actual pinned DSH and worker with a scripted
model; it exercises a bad submission, correction, feedback and denied access.
It is not an actual LLM or numerical result. `AUTOTQFT_LATTICE_SMOKE_INPUT` may
select a prepared real-category task containing the named square-fermion
control and feedback fixtures required by the smoke. With the default fixture,
the category value is transport-only, never a synthetic verifier receipt.

### Independent proposal-check feedback

For a claim that needs check development, prepare a separate check-producing
task. Select the subject and references explicitly; do not include prior
independent answers or unrelated proposer/numerical context:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.proposal_check_program \
  --principle "$CONSTRUCTION_PRINCIPLE" --brief "$CHECK_BRIEF" \
  --reference method.txt="$PROPOSED_METHOD" --output "$CHECK_TASK"
node integrations/dsh/packages/bundle/lib/launch.js \
  --program proposal-check --check-task "$CHECK_TASK" --run-root "$CHECK_RUN" \
  --route openai-codex --model <model-id> --effort <supported-effort>
```

For a lattice proposal, replace `--principle` with both `--model` and `--source`.
The existing host selects a fresh check profile, scratch workspace and resource
catalogue. The role receives no category slots, arbitrary-file or numerical
execution tools. It writes confined calculations under `checks/calculations/`
and one `checks/report.json`; the worker ledger and run manifest bind that
report separately from proposals and numerical studies. An absent report is
incomplete check production even if the host turn completes. Qualification of
the generated mathematics remains required before using its report as
independent scientific feedback. Keep source and negative controls alongside
that qualification; no tool is installed by report creation.

Produce independent checks outside the proposer, with explicit claims, finite
scope and nonresults. For the previously reviewed honeycomb source only, the
existing checker accepts a revised mechanical model:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.honeycomb_proposal_check \
  --review-candidate \
  --model "$AUTOTQFT_PROPOSAL_RUN/lattice/revisions/r0001/model.json" \
  --source "$AUTOTQFT_PROPOSAL_RUN/lattice/revisions/r0001/source.md" \
  --output "$AUTOTQFT_WORK/proposal-check-01.json"
```

This fixed-source check uses twelve finite shape/boundary instances at its
reviewed coupling point. A different formula returns `unsupported`; it needs
its own independent review. A successful result supplies finite source-action,
Hermiticity and selected local mechanism evidence, not a full effective model
or phase identification. It performs no eigensolve.

Join the supplied report to its actual proposal and publicly reopened category:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.study_handoff check-feedback \
  --proposal-run "$AUTOTQFT_PROPOSAL_RUN" --revision r0001 \
  --category-root "$AUTOTQFT_RETAINED_CATEGORY" \
  --check "$AUTOTQFT_WORK/proposal-check-01.json" \
  --output "$AUTOTQFT_WORK/proposal-check-task-01"

node integrations/dsh/packages/bundle/lib/launch.js \
  --program lattice-proposal \
  --lattice-task "$AUTOTQFT_WORK/proposal-check-task-01" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/proposal-check-feedback-01" \
  --route openai-codex --model <model-id> --effort <supported-effort> \
  'Read previous and every required independent check; record a reasoned decision and a justified revision if needed. Preserve all limits and nonresults.'
```

Repeat `--check` for multiple current reports. Preparation checks their structure
and exact subject; the operator is responsible for selecting qualified producers
and sufficient scope. The proposer cites every required report in its response
to `previous`. It may use the described `source_resource` with
`predecessor = previous` when keeping the formula unchanged. A revision needs
a new independent check and a new feedback task; old reports remain history.
These checks remain separate from numerical comparison and DB admission. See
the [check-feedback design](design/lattice-proposer.md#independent-proposal-checks-and-revision).
Focused controls add `autotqft.realization.proposal_check_feedback_test` to the
Python tests above; the DSH composition suite exercises a four-state sign-error
repair and independent recheck with a scripted model.

### Construction research catalogue

Import the entire recorded principle set from one explicitly supplied research
run, including its indexed input histories and unsuccessful research notes:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.construction_research \
  --base-task "$AUTOTQFT_WORK/lattice-task" \
  --research-run "$AUTOTQFT_WORK/research-run" \
  --all-principles --output "$AUTOTQFT_WORK/research-catalogue-task"
```

Use the resulting task as `--base-task` to append another supplied run. Exact
duplicate versions merge with all required checks; no outcome is preferred.
Repeat `--check` to attach independently supplied reports to their exact
principle subjects. These reports still need separate scientific qualification.
`--principle research/NNNN/record.json` instead selects the original narrower
prefix mode. No filesystem search, generated-code installation or inference of
unprovided histories occurs. The proposer uses `recall` to choose experience;
ordinary notes remain references rather than invented principle records.

### Ordinary-file numerical research

The optional `research-files` host gives an agent ordinary scientific files,
an explicitly selected Python environment and the independent local command
runner. It does not require a numerical Study or Worker. Its local JSON grants
name `workspace`, `read_paths`, `runtime_paths`, `python`, `pool` and the selected
job `environment`. Keep these grants outside Git; paths and host capacity are
installation choices. Configure the pool with `autotqft.execution.local.configure`
and keep the writable scientific workspace separate from host invocation roots.
Relative grant paths are resolved against the caller's working directory when
the host reads the configuration, before DSH changes directories. Frozen grants
contain absolute locations; the selected Python executable keeps its virtual
environment entry rather than being replaced by its symlink target. For
`research_host` continuation from another directory, use the episode's saved
`runtime.json` as `--runtime`. Its resolved locations preserve the original
workspace, inputs and execution pool.

The selected Python environment can use `.pth` files, editable installs or
native libraries outside its own prefix. Grant those actual dependency roots
in `runtime_paths`; `sys.prefix` alone may not cover the installed runtime.
When preparing or changing this host configuration, check the selected native
operation through an actual confined command. Successful imports or a solve
in the operator's unrestricted shell do not qualify the child environment.
Reuse that check for unchanged jobs; do not benchmark every submission or
grant the whole home directory. Repair a missing dependency grant at the
operator boundary, preserving completed scientific outputs and failed-command
records. It is not a physical failure or a reason to change solver algorithms.

```sh
node integrations/dsh/packages/bundle/lib/launch.js \
  --program research-files --file-config "$RESEARCH_GRANTS" \
  --run-root "$INVOCATION_ROOT" \
  "Read the supplied physical input and investigate its low-energy physics."
```

The selected scientific functions are imported by ordinary scripts. The agent
reads and writes files, explicitly submits and inspects commands, requests a
later review with `pause`, or delivers a report with `finish`. A normal model
return without `finish` is not scientific delivery. A pending return names the
next attention time even when no numerical output has changed. Stopping the
inference host does not stop an accepted calculation.

The agent chooses the attention interval using actual execution stage, recent
progress duration and the next possible decision or intervention. Review new
initialization sooner; stable long iterations can justify a longer interval.
Save the reason with the latest observation, original job/output references and
next action in the existing pause record. The next invocation receives that
same-role handoff and checks original jobs and changed output first; full notes
and method help remain available on demand. There is no automatic stage
classifier, walltime stop or numerical accuracy change in this mechanism.

The persistent caller, not the prompt, owns re-entry. `research_invocation.supervise`
honors the saved time across restart and without new output. A normal ordinary-file
response with neither pause nor validated delivery is scheduled again using
the configured fallback interval. Explicit interruption, nonretryable host
failure and final delivery remain separate outcomes. The launcher command above
runs one invocation only: use the following caller or an equivalent persistent
caller for unattended research. Starting an invocation alone is not monitoring.
Pause notes are advisory: structured JSON notes are rendered as text. An invalid
attention record is retained with a visible diagnostic and uses the fallback
review interval; it must not strand research or bypass scientific delivery checks.
A pending record alone does not establish that its persistent caller is alive.
On restart, the file host honors a latest committed pause even if the outer
continuation checkpoint was not saved. A callback exception records
`stage_incomplete` before propagating its diagnostic; it does not leave an old
pending status or automatically retry scientific work. Process interruption
is recognized before reading auxiliary terminal metadata.

The optional lattice-to-numerics caller is
`python -m autotqft.realization.research_host --help`. It consumes a prepared
lattice task or committed research decision, prepares target-blind physical
inputs, follows numerical reviews, and returns completed evidence through the
existing comparison/lattice decision loop. `--once` returns responsibility for
pending re-entry to its caller. `--continue-episode` resumes the original
workspace and jobs; it does not clone state arrays or resubmit calculations.
The original `research_loop` CLI remains available for explicitly selected
Study-format episodes and their recovery. It is not the default for new hosted
research. Its numerical preparation contains H only; it must not be used to
bypass physical conditions unsupported by that older format. Existing scientific
records retain their original readers and declared support. Numerical-owner
review determines further retirement; this guidance does not delete those
consumers or extend the successor with their protocol.

### Independent numerical session

The following commands describe the retained **Study-format** interface.
Use the ordinary-file research entry above for new numerical investigations.
This section remains for interpreting and continuing explicitly selected older
episodes; its selectors and operational policy are not requirements on the
independent `autotqft.numerical` operations.

Prepare inputs on the trusted handoff side. Select the operational cell,
dimension and run budgets and the numerical quality tolerance for this study;
the placeholders below are not project defaults or production restrictions.
`AUTOTQFT_PHYSICAL_MODEL` names the submitted v2 model file, not its proposal
envelope. Research hypotheses and correspondence arguments belong in the
separate optional research packet below.

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.numerical_program \
  --model "$AUTOTQFT_PHYSICAL_MODEL" \
  --output "$AUTOTQFT_WORK/numerical-task-01" \
  --max-dimension <dimension-budget> --max-cells <cell-budget> \
  --max-runs <run-budget> --quality-tolerance <numerical-tolerance>
```

This prepares a research context. In the numerical role, `create_experiment` chooses one
instance and `method` (`auto`, `dense`, `matrix_free`); optional `low_energy`
sets its solver allocations. `run` executes a bounded experiment, or `submit(experiment_id=...)`
uses the connected C pool described below. After results arrive, `measure`
selects returned prefix counts and physical supports/cuts without another
solve. `compare_sizes` selects distinct comparable experiments and optional declared
scaling assumptions. Read these evidence resources before `analyze` freezes
all attempts and interpretations. A failed or unresolved experiment does not
force research to end. The role's skill documents the exact tool arguments.

Choose each shape and method through `create_experiment`; there is no fixed-batch CLI or
automatically selected size sequence. Use `measure` for selected retained-state
observations and `compare_sizes` for an explicitly selected family. Include
unavailable and uncomputed experiments in a requested size comparison. A completed
spectrum list alone does not perform or validate finite-size scaling.

To run the numerical role through DSH, use a separate fresh run root. It
selects individual experiments from the physical inputs and retained evidence:

```sh
node integrations/dsh/packages/bundle/lib/launch.js \
  --program numerical-study \
  --numerical-task "$AUTOTQFT_WORK/numerical-task-01" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/numerical-01" \
  --route openai-codex --model <model-id> --effort <supported-effort> --keep-home
```

The [local authentication interface](#local-codex-login-for-model-tests) or
another configured model route can supply inference. Keep account settings
and authentication outside Git. The pinned DSH and pnpm executables must be
on the launch environment's `PATH`, including inside tmux.

An input root contains `model.json` and `policy.json`, with optional
`research.json` and the preparer's `history.json`. A new research packet has a
`question`, `resources`, and `target_answers: not_supplied`. Each flat
JSON/Markdown/text resource has exactly `kind: reference` and `text`. Use
`--research FILE` or `prepare_task(..., research=packet)`; do not edit prepared
inputs. Supply general questions, physical observations and method references,
not preset TQFT answers or target-aware interpretations. The supplier must
review the actual text; declarations are not automated content certification.

Both direct worker intake and full-chain preparation reject supplied/unknown
exposure and target-aware resource kinds, including original packets inside
history. The former disclosure switches are removed. Historical readers still
preserve original exposure for independent comparison, without relabelling it
blind. The ordinary handoff copies no upstream target material. The launcher
supplies the fixed general task, refuses ambient category slots or a free-form
replacement, and creates a fresh home/session with only the numerical skill.
Ambient user/project skills and automatic AGENTS/CLAUDE loading remain disabled.

`guide` lists operations, experiments and attempts without choosing a research order.
Each experiment retains its physical instance and frozen numerical options; every
attempt retains its original status and any raw arrays, spectrum and quality
diagnostics. `measurements/` and `size-analyses/` contain separately requested
results and source references. `analysis.json` binds all attempted runs and
requested derived evidence, including failures. A missing size or failed
experiment does not prohibit independent follow-up or freezing an incomplete
analysis. All-unavailable attempts remain nonresults, not phase rejections.

Catalogue resource IDs are relative
to this directory, not arbitrary filesystem paths. The host manifest records
numerical outcomes separately from category validation or lattice proposals.
The default registered consumer is the bounded dense reference. The optional
low-energy policy below selects matrix-free partial frames after dense pilots;
unavailable capabilities and failed quality checks remain explicit nonresults.

Focused controls include `autotqft.realization.spectral_window_test`,
`autotqft.realization.observables_test`,
`autotqft.realization.numerical_program_test` and the
DSH composition suite. They test actual numerical execution, rejected access,
ambient-context exclusion and frozen analysis. This model-facing boundary
assumes trusted host code and is not an OS sandbox for arbitrary programs.

### Optional finite MPS method

Install `requirements-mps.txt` for the finite TeNPy method; ordinary ED does
not require it. Configure each job's standard numerical thread environment
before importing its libraries, as for ED. The numerical research tools select
finite DMRG explicitly; they do not switch methods automatically.

For C-connected ED/DMRG research, the pool's Python needs the base dependencies
in `requirements.txt`, including pinned `psutil`. Iterative ED additionally
needs its qualified real-double and complex-double PETSc/SLEPc bindings.
Install these into the selected runtime before creating the pool; the MPS
requirements alone provide the finite tensor-network method, not that complete
shared runtime.

For a retained small-system benchmark, the existing `measure` tool accepts
`kind: "ed_overlap"`, an MPS `experiment_id`, an ED `other_experiment_id`, and prefix counts
`qs`. It checks matching physical models/geometries and keeps both original
state bindings and the ED spectral evidence. The result reports normalized
overlaps and distances to the selected ED spans. This optional comparison
contracts only the original ED physical coordinates, while retaining omitted
weight in the distance. Its estimate includes native tensors, intermediate
prefix batches and ED/SVD storage. `max_dimension` scopes the retained ED
coordinate count, rather than the full Hilbert dimension; memory estimates are
not admission limits. It does not turn an MPS into an ED spectrum or certify
the selected manifold.

For an optional MPS quality diagnostic, `measure(kind="energy_variance")`
uses TeNPy's uncompressed double-MPO contraction without expanding a full
physical ket. The estimate includes its larger contraction workspace. An
explicit scalar energy origin is removed before MPO assembly, then the
native operator is centered at its measured mean using native sparse MPO
addition. The output retains signed
variance, a heuristic roundoff indicator and numerical consistency status;
unresolved or negative roundoff is never clipped to zero. This indicator is
not a rigorous error bound. Exact excited states also have zero variance.
Energy agreement and refinement of the actual target observables remain
separate questions. Valid coarse MPS results remain usable as warm starts.
For substantial variance contractions, pass the same request to
`estimate_measurement` and `submit(measurement=...)`. Planning compiles the
physical MPO without loading or contracting the saved state. The existing C
measurement job owns execution and exposes centering and second-moment progress
independently of the research connection. Their individual timings are retained;
`contraction_elapsed_seconds` continues to cover the complete measurement after
MPO compilation, including centering. Collection retains the original state and signed
diagnostic; it requires no new solve.

```python
from autotqft.realization import mps

options = {"trunc_params": {"chi_max": 64, "svd_min": 1e-12},
           "max_sweeps": 20, "max_E_err": 1e-10, "max_S_err": 1e-8}
cost = mps.storage_estimate(physical_model, options=options, sector=sector,
                            memory_bytes=512 * 2**20)
# Review cost against the authorized capacity before admitting this experiment.
result = mps.solve(
    physical_model,
    sector=sector,  # None, or ED's explicit {"charges": [...], "label": [...]}.
    memory_bytes=512 * 2**20,
    options=options,
    observer=record_progress,
)
result.save("RUN_ROOT/state.h5")  # a new file in an existing run directory
reopened = mps.load_result("RUN_ROOT/state.h5")
```

These example parameters are explicit experiment choices, not a universal
convergence policy. `storage_estimate` includes compiler/MPO, MPS, environments,
local solve/decomposition, retained inputs and output workspaces with explicit
runtime and allocator margins. The caller handles admission; `memory_bytes`
is a planning allocation, never a running-task kill threshold. The native RAM
estimate remains a separate approximate diagnostic. A later call may pass
`initial=reopened` to both planning and solving for a new experiment
on the same model and sector with a larger bond cap or further sweeps. The earlier MPS
remains unchanged. Sweep stability alone does not establish ground-state or
observable convergence.

`result.expectation(operands, memory_bytes=...)` accepts the existing ED
ordered product format (`factor_index`, `operator`), including string words.
`result.bond_entanglement()` returns each physical-chain prefix's Schmidt
probabilities in descending order and entropy. Native charge order is not a
global Schmidt-value ordering. `result.overlap(other)` and
`mps.compare_results([...], observables={...}, energy_tolerance=...,
observable_tolerance=..., memory_bytes=...)` compare explicit retained starts
or refinements. They report differences without certifying a global ground
state or interpreting every state-dependent difference as an error.
`mps.measurement_estimate(result, memory_bytes=..., operands=...)` experiments an
ordered-word expectation; `other=...` selects an overlap and neither selects
prefix entropies. Larger topological measurements are separate requests.
See the [resource qualification](reports/numerical-mps-cost-qualification-2026-09-16.md).
No full ket is stored by these calls. The method
currently keeps the complete MPS in memory and supports native two-site
sweeps on at least three factors; use ED below that boundary. See the
[sector/convergence qualification](reports/numerical-mps-sectors-convergence-2026-09-16.md).

Retained MPS also support candidate-space and separate topological measurements through
the same `measure` tool:

- `kind="products"` with ordered `candidate_experiment_ids` measures the full normalized
  candidate operator matrices, their Gram metric and scalar deviations in a
  resolved orthonormal span. Supply only that candidate selector; model, geometry
  and native sector must agree. `connected_split` contracts the complete
  ordered product and its two factors. Dependent candidates retain raw
  matrices with `result.status="candidate_span_unresolved"`; span averages
  and scalar deviations are then unset. The outer `status="computed"` only
  means the requested contractions completed. Selected probes do not certify
  general local indistinguishability or ground-space completeness.
- `kind="entanglement"` with `regions` selects physical regions, including
  disconnected ones; omitting regions retains the chain-prefix interface.
  Native entropy and MES contractions can use the equivalent complementary
  Schmidt side to reduce site swaps, recording `schmidt_factor_indices` while
  keeping the requested region/cycle. No singular-value truncation is added.
  Fermionic parity-unresolved diagnostics keep the original partition.
- `kind="tee"` takes three disjoint elementary `regions` and
  `construction="kitaev_preskill"` or `"levin_wen"`. It retains all entropy
  terms and a finite estimate, with explicit geometry/length-scale obligations.
- `kind="mes"` takes one region, `mes_options`, and ordered `candidate_experiment_ids`
  without an additional `experiment_id`. Candidates must share a model, geometry and native
  charge sector. Their actual Gram metric is retained. `boundary_cycle` is an
  optional declared torus-cut convention, needed for later MES interferometry.
- `kind="modular_s"` reuses two or three bound `mes_bases` and the identical
  ordered candidates. Retained cut measurements can be compared with
  `compare_measurements(quantity="modular_s", comparison="size")`; each later
  sample supplies `basis_column_orders`, one declared correspondence per cut.
  Raw overlaps are aligned before the original phase convention is applied.
  Two-cut data retains its unresolved S interpretation. This differs from the
  single `column_order` used for saved physical-generator decompositions; see
  the [comparison contract](design/first-round-numerical-protocol.md#finite-size-analysis-of-topological-data).
  `kind="mapping_class"` accepts those candidates and an
  explicit physical circuit, plus `mapping_class`, `cycle_action` and `framing`.
  Use a retained MES basis or explicit `state_coefficients` to change the
  measurement frame. Gates currently require contiguous ordered support,
  unitarity, even parity and preservation of the native charge. Nonlocal gates
  need explicitly supplied physical rearrangements. A declared generator word
  can use the existing conditional decomposition; no S/T label is inferred.
  An explicit `permutation_max_bond` limits native SVD ranks after swaps in
  this measurement. Omit it for untruncated actions. When weight is discarded,
  `approximate_physical_projection` keeps the matrix, image leakage and
  truncation diagnostics; compare observables under refinement rather than
  treating normalization as an accuracy check. This option does not change
  DMRG parameters, local gates, TEE or MES search. The
  [matched qualification](reports/numerical-mps-compression-2026-09-22.md)
  records the measured tradeoff and actual C/history controls.

All requests retain a scientific `reason`; `memory_bytes` is an optional
requirement estimate. MPS candidate
counts use `candidate_experiment_ids`, never ED `qs`. Method functions are available in
`autotqft.realization.mps_observables`. Their planning counts all intermediate
bond growth and the full workspace before a selected SVD truncation. The default
retains all nonzero singular values. No full ket is needed. Ordinary MPS overlap and
prefix measurements remain cheaper when they answer the question. See the
[separate route qualification](reports/numerical-mps-topological-measurements-2026-09-16.md).

### Bounded low-energy numerical producer

All numerical floating work follows the
[mandatory double-precision contract](design/first-round-numerical-protocol.md#mandatory-numerical-arithmetic).
Real symmetric physical Hamiltonians use `float64`; complex Hermitian ones use
`complex128`. There is no reduced-precision memory fallback or mixed-precision
solver option. New real state archives retain real double arrays; historical
complex double archives remain readable. A rejected dtype must be corrected
at its producer, not hidden by widening an already rounded array.

The base environment includes NumPy and SciPy for dense numerical checks.
The optional D consumer uses the base environment plus
`requirements-numerical.txt`. The selected standard runtime is PETSc/petsc4py
3.25.4 with SLEPc/slepc4py 3.25.1. Build both real-double and complex-double
native variants before installing their Python bindings. Follow the upstream
[PETSc multi-architecture installation](https://petsc.org/release/petsc4py/install.html)
and [SLEPc installation](https://slepc.upv.es/release/installation.html).
The qualification environment used Python 3.12 and Cython 3.2.9 to build the
bindings; native compilation uses the ordinary compiler and BLAS/LAPACK setup.
No platform-specific tuning is selected.

Install the bindings for both declared architectures in the same numerical
Python environment. `slepc_solver` reads their installed configuration and
selects the matching scalar build before native initialization. Explicit
`AUTOTQFT_PETSC_REAL_ARCH` and `AUTOTQFT_PETSC_COMPLEX_ARCH` overrides may name
installed variants. C needs only the numerical Python executable; it does not
select scalar types. One process cannot switch an already loaded PETSc scalar
build. Ordinary C jobs already use a separate process per Hamiltonian, and the
mixed-scalar qualification campaign does the same. A real-only installation
is insufficient for complex-Hermitian qualification; casting the input is
prohibited.

Add `--low-energy-options "$LOW_ENERGY_POLICY"` to task preparation for default
low-energy allocations, or supply `low_energy` to an individual `create_experiment`.
This object requires `dense_pilot_max_dimension`, `initial_count`, `max_count`
and `memory_bytes`. Optional fields are `max_iterations`, `seed`,
`exterior_levels`, `independent_starts`, `subspace_tolerance`, `chunk_rows`,
`minimum_count`, `solver`, `count_max_sectors`, `preconditioner`,
`ratio_limit` and `allow_empirical_observables`. The schema and defaults are
owned by `numerical_program.LOW_ENERGY_SCHEMA` and `LOW_ENERGY_DEFAULTS`.
The study's size/run allocations still apply; solver memory must fit the C
job grant. No value enters the lattice contract or defines a universal size
ceiling.

`solver="default"` uses standard SLEPc block LOBPCG, followed by at most one
standard block generalized-Davidson recovery when native convergence or
physical accuracy fails. `solver="robust"` calls GD directly. Both request the
same lowest `k` pairs from the same Hermitian action. LOBPCG uses
`max_iterations`; GD uses four times that native iteration allocation and a
wider standard basis. The basis rules are `min(n,max(40,4*k))` and
`min(n,max(64,16*k))`, respectively. The memory estimate reserves the robust
workspace before execution, plus a separate allowance for two retained native
workspaces across recovery and independent starts. Native/BLAS allocators can
retain freed buffers; live vector bytes alone are not a process RSS estimate.
Sparse assembly and earlier window widths keep their own allowances. These
planning upper estimates guide allocation and review, never running-job kills.
For `n < 5*k`, where block LOBPCG is inapplicable,
GD handles the requested count directly. Its expansion block is
`min(k,ncv-k)`, satisfying the native basis constraint while retaining the
entire `k`-column initial block and request. GD restarts explicitly retain
`min(ncv-block_size,max(6,k))` vectors and one previous direction; its native
tiny-space default of one vector can lose a requested degenerate partner.
Near-complete partial requests can still exhaust the iteration allocation and
must retain their actual incomplete
return. A complete `k=n` spectrum belongs to the dense reference path.
Native iteration allocations are convergence work
settings, not C wall-time termination thresholds.

The native absolute stopping target starts at the physical pair tolerance.
The consumer may tighten it when actual separation and residuals show that a
subspace needs more accurate vectors. It recomputes physical residuals and
orthogonality after either method. A partial return does not complete the
original request; native convergence alone supplies no lowest-index proof.
Independent starts, window growth, optional exact counts and the shared gap
analysis retain their separate evidence. `count_max_sectors=0` disables the
optional exact counting path. A gap ratio does not select a unique manifold.

The old `native_solver`, `native_max_matvecs`, `block_padding` and
`subspace_max_basis` execution options are retired. Historical archives remain
readable with their original methods and evidence; they are not silently
rerun under the new defaults. Raw ARPACK/PRIMME controls and the frozen custom
recovery evidence remain separate qualification history.

`preconditioner="auto"` retains eligible reference acceleration;
`preconditioner="none"` disables iterative preconditioning. Independent
counting remains enabled according to `count_max_sectors`. A reference needed
by the separate block counter can still be constructed without being applied
as a preconditioner. Compare complete solve, verification and preconditioner
costs before selecting a configuration for a physical workload.
The [matched parallel qualification](reports/parallel-matrix-free-policy-2026-09-11.md)
does not qualify an automatic PRIMME replacement: its larger aggregate yield
still loses some verified LOBPCG prefixes. Compare every required subspace,
including prior useful recoveries, and full costs for the selected physical
input. Keep failed and unresolved attempts. Matrix-free row actions consume
the declared thread grant and report actual worker use; small work blocks may
use fewer workers without changing the solver allocation or numerical precision.
The computation retains the original
`low-energy/{physical.json,summary.json,states.npz,manifest.json}`; the shared
reader checks bound metadata without loading states or rerunning ED. Explicit
`allow_empirical_observables` is required for local/ordinary-entropy probes on
a stable partial frame. Missing lowest-index coverage remains unresolved.

For a bounded control, supply a physical-only input and a separate numerical
options file containing `initial_count`, `max_count` and `memory_bytes`, with
optional iteration, tolerance, seed and empirical-stability settings documented
by `low_energy.solve_matrix_free`:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.low_energy_run solve \
  --input "$NUMERICAL_INPUT" --options "$NUMERICAL_OPTIONS" \
  --output "$LOW_ENERGY_OUTPUT"
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.low_energy_run reopen \
  --result "$LOW_ENERGY_OUTPUT" --binding "$LOW_ENERGY_BINDING" \
  --memory-bytes "$REOPEN_MEMORY_BYTES" --output "$REOPEN_OUTPUT"
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.low_energy_run assess \
  --result "$LOW_ENERGY_OUTPUT" --binding "$LOW_ENERGY_BINDING" \
  --memory-bytes "$REOPEN_MEMORY_BYTES" --output "$GAP_ASSESSMENT_OUTPUT"
```

Use fresh output paths; `solve` creates the adjacent `.binding.json` file.
For long work, prepare these commands as dependent stages through the persistent
executor below, which freezes source, physical input, options and runtime.
After collection, bind the numerical manifest to C's complete output inventory
before numerical reopening. A producer's own digest file is not independent
evidence. Reopening checks retained bytes, the physical basis and eigenpairs
without solving again, preserving the original producer versions.
`assess` additionally writes a separate coverage-limited gap assessment after
that same reopening. It does not add missing coverage to old evidence or fit
a thermodynamic gap. The reusable complete-spectrum adversarial ED cohort is
`python -B -m unittest autotqft.realization.ed_qualification_test` in the
configured numerical environment; it runs the actual iterative solver against
known finite spectra and checks useful recovery as well as false acceptance.
For continuing development, the generated driver declares a broader finite
cohort and retains every case. Use separate fresh output roots and seed ranges
for exploration and validation; the values below are examples, not reusable
holdout seeds after they have informed a fix:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.ed_qualification \
  --output "$ED_EXPLORATION" --seed-start 0 --seed-count 4 --qubits 7 8 9
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.ed_qualification \
  --output "$ED_VALIDATION" --seed-start 100 --seed-count 4 --qubits 6 7 8 9 10
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.ed_qualification \
  --compare "$ED_BASELINE" "$ED_CANDIDATE" --output "$ED_COMPARISON"
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.ed_qualification \
  --output "$ED_LOCAL_CONTROLS" --families spin_one qutrit_clock \
  --sites 4 5 --seed-start "$ED_UNUSED_SEED" --seed-count 4
```

For matched physical size sequences, write an explicit experiment at
`$ED_SIZE_PLAN`, using previously unused seeds, for example:

```json
{"families":["fermion_critical","fermion_massive","fermion_edge","ising_ferromagnet","ising_antiferromagnet","ising_tunneling"],"seeds":[1000,1001,1002,1003],"sites":[6,7,8,9,10],"faults":["none","omit_lowest","biased_boundary"]}
```

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.ed_size_qualification \
  --experiment "$ED_SIZE_PLAN" --output "$ED_SIZE_OUTPUT"
```

The complete Cartesian denominator and `scaling.json` are retained. The same
comparison command above accepts these campaigns. Prepare exploration,
same-case comparison and a disjoint validation experiment as dependent C stages for
long work. Changing a seed after inspecting it does not restore holdout status.
For the complete cubic-bond controls, run:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.ed_bond_qualification \
  --experiment "$ED_BOND_PLAN" --output "$ED_BOND_OUTPUT"
```

The JSON experiment declares `graphs`
from `tetrahedron`, `bipartite_six`, `triangular_prism`, `cube`, `mobius_eight`,
previously unused `seeds`, and `faults` from `none`, `omit_lowest`,
`biased_boundary`. Use the same C execution boundary for long work.
Each utility requirement records the independent oracle's
subspace precision; an energy-resolved splitting alone does not require an
individually resolved vector. Original failed requirements remain retained.
For an already reopened compatible size comparison, call
`finite_size.assess(comparison, coordinates=coordinates, models=models)` using
the [declared model/range boundary](design/first-round-numerical-protocol.md#conditional-extrapolation-across-comparable-sizes).
It returns a separate conditional assessment; it does not publish a physical
scaling conclusion or modify the reopened study. For a new study, select experiments
and assumptions through `compare_sizes`; it freezes the raw series and the
conditional assessment. Subsequent inspection and freezing do not repeat fits.

For the translated open-chain qualification inputs, use
`ed_size_controls.translated_chain(family, sites)` with
`fermion_critical`, `fermion_massive`, `ising_open_ordered` or
`ising_open_critical`. Prepare the resulting physical document through
`numerical_program.prepare_task`, select sizes through `create_experiment`, and name the
scientific size family in `compare_sizes`. `open_chain_spectrum` supplies a separate complete
reference after computation; `open_chain_scaling` supplies analytically
justified q=1 model/range checks, or no inverse-power model for the ordered
Ising doublet. See the [qualification and assumptions](reports/numerical-open-chain-scaling-controls-2026-09-11.md).

For a proposed exact band reduction, the public numerical API is
`pauli_count.isolated_reference_block(physical, memory_bytes=workspace,
max_sectors=complete_character_allocation, reference_coefficient_floor=exact_floor)`.
Use an integer or `Fraction` floor. Only `status=isolated_invariant_block`
supplies a proved restriction: inspect the original physical dimensions,
complete count, commutation checks, fixed character, Clifford circuit and
band-exterior bound. Preserve the bound original input and all returned
evidence. Coordinate vectors and onsite probes are not original physical
states or observables until transported. This optional algebra API does not
silently change the ordinary ED input/archive or select an asymptotic ground
manifold. See the [original ququart experiment](reports/numerical-invariant-ququart-band-2026-09-11.md).

For the translated open-chain qualification inputs, use
`ed_size_controls.translated_chain(family, sites)` with
`fermion_critical`, `fermion_massive`, `ising_open_ordered` or
`ising_open_critical`. Prepare the resulting physical document through
`numerical_program.prepare_task` and declare the spectrum sizes in the
ordinary numerical policy. `open_chain_spectrum` supplies a separate complete
reference after computation; `open_chain_scaling` supplies analytically
justified q=1 model/range checks, or no inverse-power model for the ordered
Ising doublet. See the [qualification and assumptions](reports/numerical-open-chain-scaling-controls-2026-09-11.md).

For a proposed exact band reduction, the public numerical API is
`pauli_count.isolated_reference_block(physical, memory_bytes=workspace,
max_sectors=complete_character_allocation, reference_coefficient_floor=exact_floor)`.
Use an integer or `Fraction` floor. Only `status=isolated_invariant_block`
supplies a proved restriction: inspect the original physical dimensions,
complete count, commutation checks, fixed character, Clifford circuit and
band-exterior bound. Preserve the bound original input and all returned
evidence. Coordinate vectors and onsite probes are not original physical
states or observables until transported. This optional algebra API does not
silently change the ordinary ED input/archive or select an asymptotic ground
manifold. See the [original ququart experiment](reports/numerical-invariant-ququart-band-2026-09-11.md).

Each campaign writes `plan.json`, every case record and `report.json`;
counterexamples additionally retain full oracle arrays and physical input.
Failures complete the current finite denominator and return a nonzero status.
`--fault omit_lowest` and `--fault biased_boundary` are explicit negative
controls. `--sites` selects the non-Pauli/fermion controls and cannot be combined
with `--qubits`. Available additional families are `spin_one`, `qutrit_clock`,
`mixed_qudit`, `fermion_hopping`, `fermion_pairing` and `fermion_qutrit`.
These small qualification campaigns require complete dimension 64 through 2048;
this is a diagnostic allocation, not a solver or lattice-contract limit. For
example, use 5/6 sites for mixed factors and 6/8 sites for the two-state fermion models.
`--count-physical` requests interval counting for actual local inputs; its
mathematical applicability is checked independently, and an unsupported local
representation receives no count certificate. Synthetic spectra never receive
physical counting. `--precision-policy arithmetic_floor` declares a
separate pair-accuracy allocation while preserving the subspace tolerance;
it cannot count as repairing a run made with the fixed tolerance.
Prepare known-long campaigns as C stages with the complete qualification,
solver and compiler source dependencies frozen. Use failed-case comparison
as a prerequisite to fresh validation, with physical regressions as their own
stages. The existing executor owns resources, progress and retained outputs;
the qualification driver introduces no separate scheduler or automatic code
promotion. See the [development cycle](design/first-round-numerical-protocol.md#generated-qualification-and-numerical-agent-improvement).
Empirical block stability leaves lowest-index coverage unresolved. See the
[qualification and integration review](reports/low-energy-ed-integration-2026-09-09.md).

### Preview a numerical allocation

Use the existing numerical runtime on the compute host and an existing local C
pool. The requested task supplies the physical model and numerical shape/menu
policy; caller limits remain explicit local choices. A preview does not create
or submit a job:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.numerical_jobs \
  --preview --task "$REQUESTED_NUMERICAL_TASK" --pool "$NUMERICAL_POOL" \
  --threads "$NUMERICAL_THREADS" --memory-bytes "$NUMERICAL_MEMORY_BYTES" \
  --wall-seconds "$NUMERICAL_WALL_SECONDS" > "$NUMERICAL_PREVIEW"
```

Inspect `status`, `allocation`, `policy`, `resources` and
`supplied_instance_preflight`. A `planned` status means the preview was produced;
it does not establish numerical availability, admission or scientific adequacy.
An unavailable observation raises an operational error instead of inventing
capacity. Preview preserves caller ceilings and reports free resources, but
does not issue an `admission` verdict: a ceiling is not the memory required by
the selected calculation. Actual submission may wait for resources. No preview
reserves capacity.

`--threads` and `--memory-bytes` are optional connection ceilings. Omitting
either leaves it `null` in `allocation`, including after preview; it does not
freeze the pool's observed capacity. Thread defaults are resolved when a job
is admitted from currently available pool capacity. Unavailable observations
or a fully occupied pool leave the original request prepared without assigning
default threads. There is no default single-thread allocation. The observation includes
usable logical CPUs, sampled competing load and available RAM. Small numerical
kernels may use fewer threads than their allocation; check actual CPU time and
throughput, not just environment variables or process thread counts.

To explicitly change an existing study's operational authorization, use the
same trusted connection interface before starting its next invocation:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.numerical_jobs \
  --authorize-existing --task "$REQUESTED_NUMERICAL_TASK" --pool "$NUMERICAL_POOL" \
  --output "$NUMERICAL_CONNECTION" --memory-bytes "$NUMERICAL_MEMORY_BYTES" \
  --threads "$NUMERICAL_THREADS" --reason "Explicitly revised operational authorization."
```

This replaces connection ceilings; an omitted ceiling remains omitted. It
preserves the physical task, original scientific records and accepted C job
identities. `describe` and `inspect` report `execution_authorization`, including
its explicit update and reason. Old resource prose is historical after this
update. Prepared jobs use the new authorized ceiling at submission while
retaining their original request; dispatched allocations remain unchanged.
Host/pool observations alone never grant this update. This is an operator action,
not an agent permission to change its own authorization or a new scheduler.

The preview returns the original policy unchanged; no new task is needed for
resource observation. Pass `preview["allocation"]` as the allocation keywords
to `numerical_jobs.prepare` with the existing task. An explicit scientific
policy change uses a fresh task and preserves original history and research
inputs through the existing `numerical_program.prepare_task` API.
The original request and preview stay available for inspection; neither is an
admission token. C performs a fresh resource check on submission.

The separate task-preparation CLI accepts optional `--memory-bytes` as a
prior numerical memory-requirement estimate, not an execution ceiling. It
does not require estimates in solver settings to fit inside that prior.
This adds no physical lattice-contract field,
portable machine configuration, runtime prediction or automatic scaling fit.

### Persistent numerical execution

Use one explicitly configured shared local pool for this host's numerical
jobs. Pool capacity and per-job allocations are local operating choices;
they do not enter the lattice contract or define a production size ceiling.
Choose capacity from the execution machine's resources, applicable allocation
limits and authorized use, leaving the system and other work the space they
need. A dedicated production node need not retain the same spare capacity as
a shared development machine; neither a fixed amount nor a fixed fraction of
RAM is required. Keep this authorized capacity distinct from temporary free
memory: competing work may delay a job without reducing its scientific scope.
`LocalExecution.create` currently requires explicit thread and memory capacity.
C observes host headroom at admission and reads the current pool configuration,
but it does not automatically discover or increase the deployment's authorized
capacity. Deployment configuration or its authorized caller supplies it.
The preparer connects an ordinary numerical task to the pool. It creates
no job until the numerical role selects and submits an experiment:

```sh
# Create this shared pool once, using locally selected positive capacities.
"$AUTOTQFT_PYTHON" -B -c 'import os; from autotqft.realization.numerical_execution import LocalExecution; LocalExecution.create(os.environ["AUTOTQFT_NUMERICAL_POOL"], threads=int(os.environ["AUTOTQFT_POOL_THREADS"]), memory_bytes=int(os.environ["AUTOTQFT_POOL_MEMORY_BYTES"]))'

"$AUTOTQFT_PYTHON" -B -m autotqft.realization.numerical_jobs \
  --task "$AUTOTQFT_WORK/numerical-task-01" \
  --pool "$AUTOTQFT_NUMERICAL_POOL" \
  --output "$AUTOTQFT_WORK/numerical-execution-01.json" \
  --threads "$AUTOTQFT_JOB_THREADS" \
  --memory-bytes "$AUTOTQFT_JOB_MEMORY_BYTES" \
  --review-after-seconds "$AUTOTQFT_JOB_REVIEW_SECONDS"

AUTOTQFT_NUMERICAL_EXECUTION="$AUTOTQFT_WORK/numerical-execution-01.json" \
node integrations/dsh/packages/bundle/lib/launch.js \
  --program numerical-study \
  --numerical-task "$AUTOTQFT_WORK/numerical-task-01" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/numerical-submit-01" \
  --route openai-codex --model <model-id> --effort <supported-effort> --keep-home
```

Export the pool capacity variables for the one-time creation command. Keep
all values and the receipt outside Git. The receipt contains a local pool path
and the submitted job identities; tools receive
neither a selectable path nor arbitrary stage code. Other roles do not inherit this configuration. The compute driver
receives only its required environment, without provider credentials.
Memory is an estimate of peak requirements used to arrange concurrent jobs.
Include reasonable spare capacity and avoid missing major allocations. Matching
the exact RSS peak is useful but is not required. Call this a memory estimate,
not a budget: it is not a scientific selection rule or an execution threshold.
Keep the host's actual capacity and explicit user restrictions separate. Optional
`--wall-seconds` records an estimated elapsed time; omit it when unknown.
Exceeding either estimate is recorded without interrupting the calculation.
The review interval defaults to 300 seconds and is independent of completion
time. A startup review is due immediately after submission.

For an ordinary research task, call `submit` with a selected `experiment_id`
and optional per-experiment requirements. Use `inspect`, `progress`, `control`
and `collect` with that identifier; `inspect` without an identifier lists the known jobs and
resources. `guide` describes available operations without selecting research.
An explicitly supplied connection `threads` value is both the default and a
ceiling for new jobs; `submit(..., threads=...)` may select a smaller allocation.
An omitted connection value leaves thread selection to C or an explicit job
request, subject to current pool capacity and reservations. An explicitly
supplied connection `memory_bytes` value similarly bounds each job's memory
request. Use the pool to limit aggregate concurrency. Prepared job requests remain
immutable. These settings apply to the compute child's environment.
A temporarily deferred submission stays `PREPARED` without a reservation or
terminal result. During an active numerical DSH run, the harness retries the
same frozen request when the reason is temporary resource unavailability;
C itself has no queue. Outside that harness, explicitly `submit` the same
prepared job when resources permit. Reconnection and inspection alone never
launch it. A request beyond the current pool capacity remains `PREPARED` with
a requirements-review reason and no terminal result. Increasing authorized
pool capacity permits later submission of the same request; explicitly supplied
job memory ceilings still apply. Before dispatch, `submit(memory_bytes=...)`
can revise the memory estimate, retaining the original scientific request and
the estimate history. Revise an estimate only when supported by the calculation's
requirements, not simply to fit currently free memory. Pool changes do not
alter a dispatched job's interpreter, thread allocation or reservation.
A session can end while computation
continues. Numerical `pause` records a reason and optional retained evidence,
ending the current invocation normally without freezing an analysis or changing
accepted jobs. It also works before an experiment has been selected.
The caller receiving this pause owns the next status review and explicit
continuation; the paused agent no longer monitors jobs. The executor continues
already dispatched computations independently. A pause does not install another
supervisor or mean that pending scientific work has finished. Relaunch
into a fresh run root with the **same task and receipt**
and `--numerical-context "$AUTOTQFT_WORK/previous-numerical-run"` to retain
all checkpointed plans, results, measurements and size analyses. A receipt
alone reconnects submitted jobs; it cannot restore unsubmitted research.
The original run remains unchanged. Restore only an unfinished checkpoint;
use frozen study history, retaining original research inputs, for a completed analysis. Changed input/policy or
uncheckpointed output files require an explicit audit, not automatic replay.
An entirely collected context can be continued without a C connection.
Do not rerun preparation to recover an unknown submission. Poll
loss preserves uncertainty and reservation ownership. Completed session status
is not completed-job status. `inspect` exposes typed progress, the latest applied
review, all interventions and unresolved or failed reviews. Earlier applied
reviews remain retained; `earlier_reviews_omitted` counts those omitted from the
default view. Use `inspect(include_control_history=true)` with an optional
experiment/job identifier to retrieve them. Use `progress(stage, offset)` to inspect relevant numerical log pages;
`inspect`'s short tail does not contain the entire convergence history. Raw logs
stay available through the trusted `LocalExecution.log_page` API; blind pages
retain registered numeric events and count unparsed lines without exposing
native paths/tracebacks. `control(action="review")` binds the observation,
records output/log references and interpretation in `review_notes`, and sets
the next review interval for active work. Final notes can also be recorded on
terminal jobs without changing outputs or scheduling another review. Record
the actual pages inspected and any missing diagnostics. The numerical agent performs this assessment;
C's independent process sampling does not replace it. Review reminders remain
due if no agent responds, while scientific work continues. During an active
numerical DSH run, the existing harness prompts its idle agent at the due
time and checks operational state at most 30 seconds apart while awaiting
attention or resource availability, apart from time spent in tool/model calls.
It neither assesses output nor records reviews automatically. Review meaningful
startup and recent numerical diagnostics; reading every progress page is not a
convergence criterion.
With pending jobs, an inference-error ending retains this host's supervision
and admission retry. Reasoning retries after 30 seconds, backing off to at most
five minutes; the next turn re-reads the current ledger without replaying tool
writes. The host logs unavailable inference explicitly. This does not certify
that a due scientific review occurred. Explicit interruption, abort or a
blocked/unclassified ending is not retried. If the host exits, relaunch an
unfinished study explicitly with its retained context and C connection.
Account/credential changes remain local operator choices.
`control` also supports whole-stage stop or explicit cancellation; the current
whole study is one stage. There is no
solver resume, live retuning or host-reboot recovery.

Select the per-job thread allocation with `--threads` or Python's `threads=`
argument. If omitted, C selects it from the pool as described above. Caller
thread environment variables, including `AUTOTQFT_EXECUTION_THREADS`, do not
set or override a C reservation. Preparation retains the requested value without
observing the host; admission records the concrete allocation in the reservation.
C derives the compute environment from that reservation at every stage launch.
It sets `AUTOTQFT_EXECUTION_THREADS`, `AUTOTQFT_EXECUTION_MEMORY_BYTES` and the
supported BLAS/OpenMP variables in a fresh child environment before native
library initialization. The implementation passes this mapping with
`subprocess.Popen(..., env=...)` and starts the tmux driver with `env -i`.
It never changes the caller's `os.environ`, shared tmux settings, shell startup
files or system environment. Independent tasks can use different allocations.
For a standalone bounded command, use command-prefix assignments as in the
reference example; for Python launchers, pass a separate `env` mapping. Avoid
temporarily changing a shared launcher's `os.environ` or exporting thread
settings for subsequent unrelated shell commands.
Numerical memory priors are distinct from the C allocation. A resource preview
preserves explicitly requested thread and memory ceilings and reports current
resource observations; submission retains above-capacity requirements for review
and temporary pressure for later admission without shrinking the request.
CPU load observations and admissible capacity are separate: a temporary busy sample alone does not reject a fixed
allocation that fits the shared pool and usable logical CPUs.
The DSH worker relays an explicitly supplied trusted allocation to short
diagnostics; the isolated Python diagnostic scales its aggregate CPU-time
limit by that allocation while retaining its wall deadline. Without an
execution grant the diagnostic reports a logical-capacity hint, not a C
reservation. Julia reference bridges no longer overwrite the caller's thread
settings. Operating-system core placement remains outside these adapters.

`inspect` includes sampled CPU seconds, active-core usage, process thread count
and memory, alongside the requested allocation. CPU/RSS observation loss and
failed live-observation writes do not stop a valid calculation; a zero or absent sample is
not proof of idleness. Native thread controls are cooperative settings, not an
OS quota. Completed jobs retain per-stage CPU and wall measurements. See the
[local qualification](reports/local-numerical-parallelism-2026-09-10.md) for
measured small-kernel behavior and remaining scheduling limits.

After successful collection, `numerical/computation/` retains the entire
original producer study and operational result. The fresh analysis refers to
those same attempts. It does not rerun ED or overwrite the producer analysis:
the compute-only producer has none. The existing comparison preparer reopens
this joined study after numerical analysis freezes. Failed jobs and zero-attempt
preflight refusals remain nonresults. The legacy unconfigured `run` stays
synchronous and is intended for bounded reference work.

The [backend report](reports/numerical-execution-backend-qualification-2026-09-09.md)
and [live integration report](reports/numerical-execution-integration-2026-09-09.md)
record separate qualification scopes. The [minimal C receiving review](reports/minimal-numerical-execution-review-2026-09-11.md)
records the current resource accounting and explicit deferred-submission
behavior. It does not install a cross-job scheduler or agent review service.
Previously started frozen jobs and services retain their original owner;
use that owner for its queued/dependent requests. Low-energy ED and adaptive scientific
study policy remain separate numerical work.

### Frozen target comparison and proposer feedback

Prepare a fresh comparison task only after numerical `analysis.json` freezes.
The inputs below identify the original lattice run/revision, retained category
and complete numerical run. The preparer reopens their bindings, checks the
physical model and all attempted instances, and preserves failures. It does
not execute ED or rerun category algebra. Optional repeated `--review FILE`
arguments add selected UTF-8 review records without promoting their claims.

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.study_handoff compare \
  --proposal-run "$AUTOTQFT_PROPOSAL_RUN" --revision <revision-id> \
  --category-root "$AUTOTQFT_RETAINED_CATEGORY" \
  --numerical-run "$AUTOTQFT_NUMERICAL_RUN" \
  --output "$AUTOTQFT_WORK/comparison-task-01"

node integrations/dsh/packages/bundle/lib/launch.js \
  --program target-comparison \
  --comparison-task "$AUTOTQFT_WORK/comparison-task-01" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/comparison-01" \
  --route openai-codex --model <model-id> --effort <supported-effort> --keep-home
```

This fresh `autotqft-comparison` session exposes only catalogue reads and one
assessment write. The fixed task accepts no positional prompt or category
controls. Inspect `comparison/assessment.json`, the worker ledger and host
manifest: host completion alone does not mean an assessment froze. The role
sees full target data and frozen text evidence; available binary arrays stay
bound upstream and are not executable/readable through an estimator tool.
Scoped compatibility or tension is not phase admission or a numerical rerun.

After assessment, prepare a distinct continuation for the proposer:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.study_handoff feedback \
  --comparison-run "$AUTOTQFT_WORK/dsh-runs/comparison-01" \
  --output "$AUTOTQFT_WORK/lattice-feedback-task-01"

node integrations/dsh/packages/bundle/lib/launch.js \
  --program lattice-proposal \
  --lattice-task "$AUTOTQFT_WORK/lattice-feedback-task-01" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/lattice-feedback-01" \
  --route openai-codex --model <model-id> --effort <supported-effort> --keep-home \
  'Read the prepared continuation and record a reasoned response to previous using both frozen analyses.'
```

`previous` identifies the original retained candidate, not a new submission in
this session. The lattice proposer receives the complete original numerical analysis and
separate comparison; `decide` requires both references. It may retain the model
with no new revision, or submit a justified successor. This does not overwrite
earlier decisions, observations or comparisons and does not start a new numerical
study. Follow-up microscopic proposals go through the physical input boundary
again. Focused tests are `autotqft.realization.study_handoff_test` and the DSH
composition suite. See the [handoff design](design/lattice-proposer.md#frozen-comparison-and-proposer-continuation)
for authority and access limits.

### Research-episode inspection and numerical continuation

Reopen the complete original category-to-feedback joins before routing a new
study. Select an actual category validation ordinal and supply the independently
produced checks that the comparison received. Keep all source runs immutable.

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.study_handoff inspect-episode \
  --category-run "$AUTOTQFT_CATEGORY_RUN" --validation 1 \
  --proposal-run "$AUTOTQFT_PROPOSAL_RUN" --revision r0001 \
  --check "$AUTOTQFT_PROPOSAL_CHECK" \
  --numerical-run "$AUTOTQFT_NUMERICAL_RUN" \
  --comparison-run "$AUTOTQFT_COMPARISON_RUN" \
  --feedback-run "$AUTOTQFT_FEEDBACK_RUN"

"$AUTOTQFT_PYTHON" -B -m autotqft.realization.study_handoff followup \
  --category-run "$AUTOTQFT_CATEGORY_RUN" --validation 1 \
  --proposal-run "$AUTOTQFT_PROPOSAL_RUN" --revision r0001 \
  --check "$AUTOTQFT_PROPOSAL_CHECK" \
  --numerical-run "$AUTOTQFT_NUMERICAL_RUN" \
  --comparison-run "$AUTOTQFT_COMPARISON_RUN" \
  --feedback-run "$AUTOTQFT_FEEDBACK_RUN" \
  --policy "$AUTOTQFT_NEXT_NUMERICAL_POLICY" \
  --output "$AUTOTQFT_WORK/numerical-task-next" \
  > "$AUTOTQFT_WORK/followup-preparation.json"
```

The policy file is supplied by the numerical side under its allocation, not
derived from the proposer or comparison text. For `revise`, additionally supply
`--successor-revision` and `--successor-check` for the actual newly submitted
revision. Missing revisions and explicit stop decisions create no numerical
task. Check `task_created` and `status` before launching. Preserve the returned
routing record outside the numerical input directory; it contains target-aware
provenance. Use fresh filenames and run roots for each transition.

For a prepared continuation, launch the ordinary isolated `numerical-study`
role with `--numerical-task` pointing at the new directory. After its analysis
freezes, check actual execution separately:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.study_handoff followup-complete \
  --preparation "$AUTOTQFT_WORK/followup-preparation.json" \
  --numerical-run "$AUTOTQFT_NEXT_NUMERICAL_RUN"
```

Prepare the next comparison and feedback with the same existing commands and
the selected model and new numerical run. A changed model uses its successor
run/revision and fresh checks. A frozen operational failure remains a nonresult;
none of these commands grades phase evidence or admits a DB record.

For bounded automatic continuation, use the existing source selectors with the
small research-loop driver. Run it in a named `tmux` session from a frozen source
when the selected work is long. The shared DSH launcher reads the same local
model/auth configuration as an individual role launch. Supply an existing shared
numerical pool; the driver calls `numerical_jobs.prepare` for each new task,
with the policy's required `memory_bytes` and per-call thread allocation. It
never reuses an earlier task's execution receipt or research context. The
numerical policy remains numerical-side input.
The driver's `--threads` supplies the connection default and per-job ceiling described above;
the numerical agent may explicitly allocate a different thread count to an
individual job within the existing pool.

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.research_loop \
  --category-run "$AUTOTQFT_CATEGORY_RUN" --validation 1 \
  --proposal-run "$AUTOTQFT_PROPOSAL_RUN" --revision r0001 \
  --check "$AUTOTQFT_PROPOSAL_CHECK" \
  --numerical-run "$AUTOTQFT_NUMERICAL_RUN" \
  --comparison-run "$AUTOTQFT_COMPARISON_RUN" \
  --feedback-run "$AUTOTQFT_FEEDBACK_RUN" \
  --policy "$AUTOTQFT_NEXT_NUMERICAL_POLICY" \
  --pool "$AUTOTQFT_NUMERICAL_POOL" --threads "$AUTOTQFT_JOB_THREADS" \
  --review-after-seconds "$AUTOTQFT_JOB_REVIEW_SECONDS" \
  --max-rounds 2 --output "$AUTOTQFT_WORK/research-loop-01"
```

Here `2` is an explicitly chosen example allocation of additional rounds, not
a default or convergence threshold. Every launched role gets a fresh task/run directory;
the driver checks its frozen artifacts before advancing. `round-0000.json`
records the incoming completed episode, subsequent `round-*.json` files record
completed continuations, and `result.json` records the exit and last completed
candidate summary. `step-*/` retains requests, role logs and partial results.
The summary's four assessment axes and explanatory evidence strength come from
the independent comparison. A lattice proposer stop kind is a research action.
Older missing summaries/stop kinds remain explicitly unrecorded.

For a declared multi-input allocation, the Python entry point
`research_loop.run_cohort(output, requests=[...], launch=launcher)` accepts a list
of ordinary `run_loop` keyword arguments, excluding `output` and `launch`.
Each entry can select its complete category, brief, retained research and
independent numerical policy through the existing interface. A single
`make_launcher` supplies the local execution connection; model/auth settings
remain local launcher configuration. Entries run sequentially in fresh
`entry-0001/`, `entry-0002/`, ... roots. Scientific nonresults proceed to the next
input; an incomplete operational stage stops the allocation and records every
unstarted entry. The driver neither retries failed roles nor resubmits jobs.
It does not select research outcomes or calculate an acceptance rate.

Render one completed or operationally incomplete allocation through its public
evidence readers:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.research_report \
  --loop "$AUTOTQFT_WORK/research-loop-01" \
  --output "$AUTOTQFT_WORK/reports/research-loop-01.md"
```

Choose a new output outside the original evidence roots. The linked Markdown
retains numerical nonresults, old versus new computations, checker scope,
separate target interpretation and the lattice proposer's research disposition.
It performs no measurement, fit or scientific grading. For a cohort, render
each completed entry through this same command; the cohort's `result.json`
retains the original allocation and any entries that did not start.

To start the first study of an explicitly selected checked candidate, add
`--initial` to the same command and omit `--numerical-run`, `--comparison-run`
and `--feedback-run`. Keep the category validation, proposal/revision, scoped
checks and independently supplied numerical policy. The driver reopens the
category/candidate/check joins, creates the first physical input without supplied
target answers or invented history, and runs numerical study, comparison and
lattice proposer feedback. An optional general research question uses
`--numerical-research FILE`, subject to the same no-target input boundary.
Its first stage is `step-0000`; `round-0000.json` appears only when all three
outputs reopen. `initial-request.json` retains the requested source selectors,
policy and optional completed-study path even if preparation or the first
role fails. It is an operational request, not qualified evidence.
`--max-rounds 0` allows this explicitly requested first study
and no additional studies. The result records whether that first study
completed; an interrupted initial stage has no candidate summary. This mode
does not search for/select a category or candidate, author independent checks,
or qualify their scientific implementation. Original failed/unavailable
checks retain their meaning and reported definition/source defects require
repair before numerical work. Do not combine initial mode with successor or
completed-episode selectors.

For a fresh study with retained numerical evidence, add
`--previous-numerical-run PATH` (Python: `previous_numerical_run=...`). The existing
handoff reopens that original study, preserves its successes and nonresults,
and supplies its history only when the selected physical model is identical.
Changed models start without that history. Target-exposure rules still apply.
The new numerical role chooses its work from the retained evidence; this input
does not mark the new study complete or require another solve.

To include initial candidate generation, replace the proposal/revision/check
selectors with a brief and enable check routing:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.research_loop \
  --initial --category-run "$AUTOTQFT_CATEGORY_RUN" --validation 1 \
  --proposal-brief "$AUTOTQFT_RESEARCH_BRIEF" --max-check-rounds 2 \
  --policy "$AUTOTQFT_NEXT_NUMERICAL_POLICY" \
  --pool "$AUTOTQFT_NUMERICAL_POOL" --threads "$AUTOTQFT_JOB_THREADS" \
  --review-after-seconds "$AUTOTQFT_JOB_REVIEW_SECONDS" \
  --max-rounds 1 --output "$AUTOTQFT_WORK/automatic-research-01"
```

With `--proposal-brief`, `--interpretation FILE` supplies a separately checked
physical interpretation, or `--interpretation-profile PROFILE` selects a built-in
profile. Both category-worker and retained-category entry points support this.
The supplied interpretation must bind the exact retained result and complete
presentation, and state its checks, physical scope and limitations. Association
checking does not qualify its physics. Add companion evidence through explicit
`--proposal-reference NAME=FILE` arguments. These selectors do not accompany an
already prepared `--proposal-task`.

If the selected built-in profile is unsupported or inapplicable, normal research
entry retains that nonprediction record and proceeds. Category-only construction
research is allowed; no modular target or phase comparison is invented. The
standalone task preparer keeps its strict profile default and exposes
`--allow-uninterpreted` for the same explicit behavior.

The example permits two check/feedback rounds before each numerical study and
one additional study after the initial one. Neither number is a default or
scientific threshold. Repeat `--research-run` to register several completed
lattice research archives through the existing public history reader. Each
must retain its explicit research/model disposition and, for DSH runs, a
completed terminal. Exact duplicate materials are shared while original failed
attempts, superseded principles and required checks remain available. There is
no automatic filesystem search or selection of favorable prior work. The
lattice proposer can search principles or exact programs with `recall`; the
derived index supplies no truth rank or inherited program qualification.

Add `--max-research-rounds 2` to enable up to two fresh lattice research contexts
across initial selection and both candidate-feedback boundaries. The value is an example
allocation, separate from candidate checks and numerical rounds. The lattice
proposer uses `decide(action=research)` with its intended inquiry and immutable
`sources`; no Hamiltonian or principle is required. All initial and feedback
entry points use this same operation and share the research allowance. Use
`action=stop` and a scoped `stop_kind` to pause or complete an episode. Successful
decision delivery ends the turn. A committed decision survives loss of its tool
acknowledgement and can be restored without a fresh inference request.

`decide(action=check)` explicitly selects named `subjects`, a `question`
and allowed `resources`. A principle alone does not dispatch anything. Each
selected subject receives a separate check context; a fresh lattice research
context receives the original reports, programs, results and failures. Cite the
current feedback before choosing the next action. No fabricated principle
revision is required just to deliver a decision. Earlier guides remain historical
references, not another batch of mandatory checks.

`lattice-NNNN/research-*/` and `lattice-NNNN/check-*/` retain requests,
original checks and fresh lattice feedback. Both branches return to the same
`run_lattice_research` decision consumer. `result.json.research_rounds_completed`
records total research-context consumption; `research_continuations` retains
the decision, selected candidate, current run and pending work for each entry.
`research_round_limit_reached`, `research_feedback_required`,
`candidate_checks_required` and `stage_incomplete` do not reject a phase.
A scoped stop preserves its `stop_kind`. No model submission or positive check
is required for a research-only episode.

The public Python `run_lattice_research` accepts a committed `research_run`, or
an explicit `candidate` containing `proposal_run`, `revision` and original
`checks`. Supply `category_root` and `max_check_rounds` when requesting automatic
candidate conformance checks. Without a category/check allocation it can deliver
an analytical decision without a numerical policy, execution pool or solver.
The caller's `launch` callback retains role isolation. `completed_check_run`
receives an already committed first candidate check against the exact prepared
request; a changed candidate requires its own evidence. Missing allocation is
reported as pending work, not an automatic retry or scientific refusal.

The old nested `run_construction_research` and `run_candidate_checks` entry
points are retired. Their scientific roles use this one consumer; historical
reports retain their producing paths and readers. DSH still owns interrupted
conversation recovery. Use its original checkpoint to resume an unfinished role,
or deliver an independently completed check/study through its explicit input;
this driver does not resume partial calculations or relaunch failed inference.

`calculate(code=...)` accepts an exact immutable research resource as well as a
draft. Supply the new input resources and declared outputs explicitly. Retained
programs run with the existing confinement and diagnostic allocation; they are
not installed into a trusted tool or verifier namespace.

For an existing complete retained category, replace `--category-run ...
--validation ...` with `--category-root "$AUTOTQFT_CATEGORY_ROOT"`. This
alternative also works for checked-candidate, completed-episode and follow-up
handoffs. It requires the original complete evidence, without a category worker
ledger or a new verification run. Do not supply both source selectors.

When the lattice input needs a supplied physical interpretation or already
reviewed construction history, prepare it through the existing `lattice_task`
and `construction_research` interfaces, then replace `--proposal-brief ...`
with `--proposal-task "$AUTOTQFT_LATTICE_TASK"`. The driver reopens and copies
the whole bound task, checks its category against the selected retained result
before launching, and keeps its original reference and interpretation bytes.
It does not qualify supplied physical claims. A brief alone uses the existing
default interpretation profile; an unavailable profile remains an explicit
nonresult. Initial request provenance records which entry was supplied.

The lattice proposer uses `decide(action=study, candidate=...)` to select an
exact candidate record resource from `describe.decision_guidance.candidates`.
It cites the candidate and, in feedback, every required check or both frozen
analyses. A revised candidate is selected directly; the original candidate need
not act as an intermediate selector. The driver sends
each selected model/source pair to a fresh `proposal-check` context and then
returns the report to the lattice proposer. New candidates are checked again;
the original checks and nonselected/failed submissions remain. Generated checks
retain `qualification=required_separately`: this enables exploratory research,
not automatic scientific qualification or admission. The check role receives
the source formula, which may contain untrusted target claims, but no separate
category input. The numerical role receives the physical model and eligible
same-model history. Selected research inputs remain optional and retain their
actual exposure; upstream target material is not copied automatically.

`proposal-result.json` retains all initial submissions and responses.
`step-*/candidate-checks/check-*/` records each selected candidate, exact check
request, report, calculation evidence and lattice feedback.
Feedback's `inputs/check-evidence.json`
maps each original check resource to a readable, content-bound task resource;
use it to inspect the actual code, calculations and failures. These are retained
data, not installed tools or newly qualified checkers. On a check limit,
`result.json` exposes the selected unchecked successor; no numerical task is
created for it. An absent selection, research-only outcome, missing successor,
explicit stop or incomplete stage remains an explicit operational outcome.
An existing initial candidate can instead omit `--check` and enable
`--max-check-rounds`. A completed episode can enable the same option for future
selected revisions. Without this option, the original explicit-check path is
unchanged.

The driver does not retry, infer a successor, qualify generated checks, or
cancel numerical jobs. A selected revision can enter through
`--successor-revision` and `--successor-check` after the existing independent
review. On `stage_incomplete`, inspect the recorded pending stage and any
durable jobs before further action. Complete/reopen that stage through the
existing role interfaces; do not relaunch a whole loop to replace uncollected
work. A new bounded invocation can use the source selectors from a completed
`round-*.json`, after explicit allocation and review of any later partial stage.
Always use a fresh output root. See the
[loop boundaries](design/lattice-proposer.md#per-round-evidence-and-continuation).

If the next numerical study has already completed, add
`--completed-numerical-run "$AUTOTQFT_COMPLETED_NEXT_STUDY"` to a fresh invocation
with the same predecessor selectors and numerical policy. The public reader
must reopen its frozen analysis and match the complete prepared model, policy,
research and history inputs before comparison can start. An older predecessor,
different inputs or an incomplete study cannot substitute for that result.
No new numerical role or job is launched for this first received study; later
rounds use fresh tasks normally. This consumes an immutable completed result,
not an unfinished solver or agent session.

The small operational surface can check readiness before a model allocation:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.research_loop preflight
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.research_loop inspect \
  --step "$AUTOTQFT_EPISODE/step-0000"
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.research_loop continue-step \
  --step "$AUTOTQFT_EPISODE/step-0000" --output "$AUTOTQFT_WORK/continued-step"
```

Preflight imports the compiled launcher and each selected role's actual public
verbs, compiles their parameter schemas through the actual DSH host, and probes
runtime imports inside the existing confinement. It reports optional confined
execution/PDF capability; add
`--require confined_python` or `--require pdf_pages` when essential to the
selected task. Missing optional capabilities do not block unrelated routes.
It does not probe credentials, credits or the network. Normal CLI research
entry also runs this local preflight.

New study steps retain their explicit selection before launch. `inspect`
reopens requested stages; `continue-step` requires a whole frozen numerical
study and never launches numerical work. It consumes matching completed
comparison/feedback at their original locations and starts only missing roles
in the fresh root. Original failures, arrays and job identities remain intact.
A continuation interrupted again is itself inspectable/continuable. The final
`result.json` supplies the completed episode's `sources` for `run_loop`.
An incomplete numerical study stays with its existing execution/collection
tools. A normal `numerical_research_paused` result records `numerical_task` and
`numerical_context`.
An accepted pause ends the native model turn without a closing inference call.
If launcher shutdown nevertheless fails after the checkpoint, the loop reopens
that checkpoint and its bound inputs before returning the pause, preserving the
nonzero `launch_returncode` separately. Missing or changed evidence remains
`stage_incomplete`; process exit alone never establishes a handover. Resume
with the existing context interface, then pass the
completed invocation as `inspect --numerical-run ...` or
`continue-step --numerical-run ...`. The original step stays immutable; the
receiver checks that the completed invocation consumed the exact prepared input.
`latest_episode_sources` selects the current complete episode after research-only
feedback; `latest_research_run` also names the latest construction context.
Do not infer current recovery inputs solely from `last_completed_round`.
Older steps without `selection.json` use the explicit completed-study
receiving interface above; no heuristic reconstruction or partial solver resume
is attempted. Changed prepared inputs cannot reuse a completed role as the
same attempt.

If the initial candidate check completed but its feedback transition failed,
start a fresh initial invocation for that same explicit candidate with
`--max-check-rounds` and `--completed-candidate-check-run` naming the original
check run. Do not also supply `--check` or a candidate-generation brief/task.
The public reader requires the entire newly prepared check input to match the
original and retains its report and evidence at their original location.
Only that first check is received; a changed candidate gets a fresh check.
This consumes a whole completed result and does not resume an unfinished
checker or infer which earlier result to select.

After writing its terminal accounting and requesting normal disposal, the DSH
CLI allows six seconds for remaining host handles to close. A surviving provider
handle then causes only that accounted host to exit with its terminal code.
This is an exit grace period, not a computation timeout or a C job control.

## Heavy computations

A route is known-long when prior runs reached long wall time, it enters an
opaque or unbounded algebra stage, or it covers a large exact denominator.
Roughly thirty minutes is an escalation reference, not a timeout. Inspect prior
logs and the transitive backend before launch; a renamed wrapper does not make
the same heavy stage new or cheap.

### Safe-copy rule

Run a known-long task from one clean, immutable checkout or equivalent frozen
snapshot. Keep its output outside the checkout and keep the primary `main`
worktree available for development. Reuse a suitable immutable source and
qualified environment across compatible runs before creating another copy;
give each run its own writable output root. A different source or environment
needs its own explicit qualification, not a default copy of every runtime.
Treat reused dependency installations as read-only. Before an install or
upgrade, resolve environment and dependency-directory symlinks and identify
their owner; a local `node_modules` name may refer to another session's shared
installation. Use a separate owned installation when dependencies must change,
or coordinate the shared update before writing to it.
Store the sole frozen snapshot under persistent local work storage, for example
`$AUTOTQFT_WORK/checkouts/<task>-<commit>`. Do not use a system temporary
directory for the only copy of a known-long task's checkout; temporary
checkouts are reserved for bounded disposable gates and probes.

After loading machine-local configuration inside a safe copy, resolve and
check `AUTOTQFT_DATA`, `AUTOTQFT_WORK`, `JULIA_DEPOT_PATH`, and
`JULIA_VERIFY_PROJECT` explicitly. Each must name the intended existing
external directory or that safe copy's Julia project; a path derived from the
primary worktree's current directory is not a valid binding.

Before launch, record:

- exact commit and clean tree;
- task name and complete command;
- frozen inputs and fresh output root;
- expected result/root artifact;
- progress source and watcher command;
- local resume boundary, if one exists; and
- measured CPU/memory concurrency budget.

Use the existing launcher, log and task record for this information; a separate
report or complete run for every development version is not required. Retire
superseded self-owned experiments under the
[rapid-iteration boundary](../PROJECT_CONTINUITY.md#isolate-heavy-work).

Do not remove the checkout until all worker, verifier, replay, and terminal
assembly consumers have finished. Check process commands, working directories,
and `tmux` panes before cleanup.

Receiving a reviewed tool repair does not require editing a running source.
At an idle boundary, select a suitable immutable reviewed successor for future
calls, reuse the qualified environment, and check affected positive, adverse,
operational-failure and original-read behavior. Give the researcher the actual
selected path and supported call. Keep producing sources and original records
recoverable; an old script's hardcoded path does not select the new tool. A
better diagnostic cannot recover an old discarded exit status or by itself
justify restarting an expensive scientific nonresult.

For an external research host's stalled native goal, inspect its terminal event
and actual live/retained work before resuming. Distinguish inference failure
from missing input, permission, resource decisions, trusted-tool repair and an
explicit user stop. Use the existing host continuation with the same selected
model/account and workspace; do not edit its goal database, duplicate admitted
work or install a theory supervisor. An authorized bounded retry is not a
general recovery qualification. Persistent or unknown failure needs an
actionable report, not an unlimited loop; a live PID does not prove progress.

### Close completed work without retaining every working copy

The creator owns the lifetime of source copies, input staging and temporary
test material. Ordinary tests and preparation clean their temporary material
on both successful and exceptional exits; retain a needed unresolved failure
reproducer deliberately. Fix a demonstrated lifetime leak in its existing
harness instead of adding a global retention controller.

Preserve original proofs, numerical results, precision/coverage, negative results
and the actual producing source and environment in readable or demonstrated
recoverable form. Git history can replace an expanded checkout only when the
needed source is reachable and its required data/runtime remain available.
Intermediate transfer copies and old checkouts are not permanent evidence by
default. Completed DBs and original scientific evidence are not rewritten by
this cleanup. Retain numerical states needed for further measurements, solver
initialization or rechecks under the
[numerical lifecycle contract](design/numerical-input.md#numerical-result-and-state-lifecycle).

Storage reuse must preserve input isolation as well as bytes. Use independent
copies, including filesystem copy-on-write clones where supported, for private
execution inputs. Hardlinks can invalidate admission even when ordinary readers
still reopen the data. After changing archive storage, check the consuming
preparation/submission boundary as well as public readers.

At work-unit completion, handoff or PR preparation, record five short items in
the existing note: retained evidence location; source/environment; validation
and failures; remaining consumers; temporary-material disposition. A receiver
names paths it still needs and informs the creator when that dependency ends.
Before removing a copy, check actual processes and supported readers, not only
directory age, a screening label or a successful transfer. These rules do not
claim that every historical harness already enforces cleanup automatically.

### Export a numerical study with selected states

Use the existing Python handoff entrypoint from the qualified numerical
environment. Supply the original physical model and a fresh output directory:

```python
from autotqft.realization.study_handoff import export_numerical

receipt = export_numerical(
    run, output, physical,
    retain_states=selected_experiment_ids,
)
```

`None` keeps all available states, `[]` keeps completed results only, and an
explicit list keeps the chosen current or historical experiment IDs. Use
`stage="research"` for an unfrozen study. The function validates original
evidence, checks the independent archive and returns the retained/omitted IDs
and omitted logical array bytes. That byte count is not measured reclaimed
disk space. The original study and C pool are unchanged.
Choose a destination outside all original owners, including referenced C jobs,
source snapshots and historical state directories; aliases are resolved before
this check. An archive inside an owner is not an independent retirement copy.

Before retiring an original owner, collect its jobs, check whether measurements,
warm starts or other sessions still need its states, and move those consumers
to a suitable independent archive. Keep recoverable actual source and runtime;
available original C source snapshots travel with collected result exports.
Pending executions remain attached to their original pool/connection. Neither
an old directory nor successful export alone authorizes deletion. A results-only
archive supports result reading, spectral analysis, comparison and feedback;
it cannot repeat a measurement or initialize DMRG from an omitted state.

<a id="memory-budget-and-host-safety"></a>

### Memory estimates and host capacity

Keep machine capacities and spare-memory settings in local deployment
configuration. There is no repository-wide RAM amount, spare-memory amount
or reserved fraction. A shared development machine can leave more room for
other work than a dedicated production node. Configure a production pool from
the granted execution-node allocation and necessary system headroom, not by
copying a development pool. A pool's capacity covers all concurrent task trees
together; it is not a separate allowance for each task. The numerical agent
plans against that stable authorized capacity; current availability determines
when a selected calculation can start.

Estimate the complete solver/measurement path and its peak simultaneous
storage, with reasonable uncertainty margins. Estimates coordinate concurrent
execution; they do not set scientific scope or runtime termination thresholds.
Configure actual capacity through the existing local execution inputs without
encoding hardware in the lattice contract. Local resource unavailability does not
establish production infeasibility or reject a candidate. Before a production
launch, reassess the complete workload against its actual allocation; local
implementation tests need not reproduce the production size.

Within the selected allocation, prioritize time complexity and complete-workload
elapsed time over a smaller RSS peak. Use additional memory when a fixed-workload
comparison demonstrates a net time benefit, including preparation, verification
and cleanup. Prefer mathematical reduction and removal of repeated work;
do not add speculative caches or trade substantial time for already-safe space.
Track memory growth so a faster small case does not hide infeasible scaling.

Record bytes and units explicitly: GB is decimal and GiB is binary. Distinguish
the requirement estimate, authorized capacity, temporary availability,
a comparison's optional performance target, and any actual
host-protection stop. A safety stop needs a task-specific safety reason; a benchmark
target does not supply one. Review the aggregate of concurrent task trees,
OS/development needs, RSS trend and compression/swap pressure, not only one
worker's peak. Reduce concurrency before proliferating memory-saving machinery.

RSS alone can conceal compressed or swapped native allocations. When memory
growth is suspect, also inspect the platform's footprint and compression/swap
accounting. Keep current usage, recorded peak and merely reserved virtual
address space distinct. A later garbage-collection drop does not erase an
excessive peak; a large virtual reservation alone is not physical exhaustion.

Old 3/8/12-GiB experiments keep their original cost outcomes and immutable
outputs. Those targets do not block current complete-chain qualification.
Do not reuse a stopped experiment's launcher unchanged if it embeds such a
limit; prepare the selected next run with its current authorized allocation instead.
The retained ring/campaign CLIs default optional memory stops to zero (off);
leave that contract intact rather than installing a new global watchdog.
New bounded comparisons still declare their time budget and terminal question;
changing memory policy does not authorize unlimited retries or old-job restarts.

### Visible process durability

For local work outside a batch scheduler, run the computation itself in a
descriptively named `tmux` session. Use one session per task and name its windows
or panes `compute` and `progress`. Running only the controlling client in `tmux`
is insufficient.

For batch numerical work, the compute-side scheduler owns the complete driver
and solver process tree. Stage frozen inputs and dependencies there before
admission; SSH is only a control transport. Do not tie accepted work to a
foreground SSH process, agent heartbeat, provider credentials, streamed logs or
session cleanup. Follow the [execution lifetime boundary](design/numerical-input.md#execution-lifetime-and-backend-choice)
and qualify the chosen adapter with bounded disconnection/reconciliation
checks before a long launch. The local numerical connection is described
under [persistent numerical execution](#persistent-numerical-execution);
cluster adapters and solver resume require separate qualification.

The numerical agent may inspect intermediate diagnostics and request supported
stops or parameter changes through the separate
[live supervision boundary](design/numerical-input.md#live-supervision-and-interventions).
Keep the watcher read-only; the executor applies and records authorized controls.
Loss of the monitoring connection leaves the current plan and stopping rules
in effect.

The repository intentionally has no generic durable-supervisor service.
`tmux` supplies process lifetime and visibility; scientific recovery remains a
separate local contract. It survives a client disconnect but not a host reboot.
After a host interruption, first inspect the expected terminal artifact and
the task's declared whole-unit resume boundary; never infer resumability from a
live-looking progress log.

### Observability-before-launch

Before starting a known-long real run, exercise its progress path on the
smallest representative exact input and on a fake failure. Test the composed
producer-to-output path: independently passing pacing tests can still hide
events when two layers throttle them. Require:

- immediate entry and terminal events around every known expensive phase;
- an exact completed/total counter for finite loops;
- meaningful basis, queue, degree, protocol, or subphase movement for opaque
  symbolic algebra when available;
- elapsed time and exact input/output sizes on return; and
- byte-identical scientific output when the observation sink fails.

Publish a percentage only for a defensible finite denominator; any remaining-time
projection must state its measured basis and assumptions. A historical duration
or matching configuration label does not establish remaining work for opaque
algebra. A watcher may show resource movement but cannot repair an internally
opaque phase or establish liveness from a log alone.

The read-only progress renderer is:

```sh
"$AUTOTQFT_PYTHON" scripts/watch_operational_progress.py --help
```

Use its exact options recorded by the owning task. One watcher observes one
worker; it does not launch, supervise, resume, stop, or validate that worker.
The same command owns offline analysis; the separate analyzer is retired:

```sh
"$AUTOTQFT_PYTHON" scripts/watch_operational_progress.py --analyze \
  selected=/path/to/producer-progress.jsonl --json
```

This reads the opened file's observed prefix, so an active append is not an
error. Incomplete final JSON remains ignored, not accepted as an event. Online
follow resets its pending line and per-source histories after file replacement
or observed truncation; it must not join two runs merely because a path is
reused. Keep an independent output root for each run. Native long-line snapshots,
finite-loop denominators, rolling native-event trends and task-chosen report
intervals remain observational; neither queue motion nor a recent log timestamp
proves liveness, completion, a scientific verdict or a strategy winner. Opaque
Singular work has no global completion fraction or ETA. The separate label-based
terminal-calibration protocol and its `--configuration`/`--calibration` options
are retired. Historical commands remain replayable at their producing Git
revision, without a compatibility launcher in current main.

The generic exact C4 solver uses `AUTOTQFT_C4_EXACT_GB=std` by default.
Its other current choices are `slimgb`, `localized_m1_std` and
`subset_unit_then_std_v1`. The localized choice performs the checked M1/unit
reductions before a full standard-basis call; the subset choice is a bounded
unit-ideal proposal followed by the complete fallback on a miss. Neither
changes the requested equation domain, certificate replay or validity rule.
Incremental batch strategy names are retired, not aliases. Historical runs
use their recorded producing revision; do not restart one merely to replace
its strategy name. The full standard-basis path retains native Singular
protocol output when observation is enabled; it has no reliable global-work
percentage for an unfinished basis computation.

### Minimal resume boundary

Resume may reuse only a whole independently closed unit when all relevant
scientific inputs, source bytes, environment/runtime bindings, rules, and
denominators match. Reopen the unit before skipping it.

Do not persist or reuse partial Newton iterations, partial Singular bases,
incomplete compiler output, or interrupted verifier state. Complete compiler
artifacts may be immutable inputs to a later verifier, and completed retained
results/databases may be immutable inputs to later stages, but neither is
attempt-resume state. Invalidated code or data are never retained merely to
save computation.

## Controlled concurrency

Heavy tasks may run concurrently only when their checkouts and writable roots
are independent and measured CPU/memory headroom is adequate. Decide in
advance which task yields at a natural local checkpoint if pressure rises.

Do not launch background work merely to occupy idle cores. Every process must
have a named scientific or validation purpose, one visible owner, and one
progress surface. Core development continues in the primary worktree while
the admitted long tasks run.

## External and formal lanes

External-source validation is a benchmark/evidence lane, not a prerequisite
for rapid search development. After configuring all pinned source inputs in a
separate local environment, run:

```sh
"$AUTOTQFT_PYTHON" scripts/check_environment.py external
```

The checker authenticates the configured source snapshots and the derived Kac
artifact. Individual reproductions remain owned by their tests and reports.

For a fresh finite rank-window inspection, set the following three variables
to the prepared `source_universe.json` files. Their mapping artifacts resolve
beside each file; the query reads them without changing the data:

```sh
"$AUTOTQFT_PYTHON" -B prototype/source_universe.py \
  "$ANYONWIKI_UNIVERSE_JSON" "$GHY_UNIVERSE_JSON" "$KAC_UNIVERSE_JSON" \
  --categorical-rank-max-inclusive 6
```

This emits every source-local record and its window status as a plain derived
JSON report. Six is an example, not a project limit. Unknown rank or missing
in-window N remains unresolved and blocks a whole-window multiplicity maximum.
The report grants no category validity, equivalence, source truth or external
census authority. It replaces the retired multiplicity-preflight CLI, not its
immutable historical files. The existing single-universe validation command
remains unchanged when the rank-window option is absent.

### Checking research proofs

Follow the [research-proof boundary](design/agentic-theory-control-and-proposal-experiments.md#mechanically-checkable-research-claims).
This section supplies optional checks, not a prescribed research workflow.
Do not formalize every intermediate proposition or delay exploration until a
proof tool accepts it. Select consequential claims and an adequate method by
scientific value and total cost, including formalization and mathematical
bridges. Informal and partial findings remain usable with their uncertainty
explicit; they cannot silently become sound exclusions or verifier shortcuts.
Exact category validity
uses the ordinary NF/NFR verifier and does not require Lean. Existing algebraic
certificate replay remains at its mathematical owner; see
[replayable witnesses](design/replayable-witnesses.md) for the original equations,
coefficient field, nonzero premises and coverage obligations. Do not substitute
an engine's exit status, a numerical fit or a finite sample for those checks.

When Lean is the selected method, inspect propositions in a research project:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.backends.lean \
  "$RESEARCH_PROOF_PROJECT" Research Research.selectedTheorem \
  --lake "$RESEARCH_LAKE" --output "$AUTOTQFT_WORK/selected-proof-check"
```

The output directory must be fresh. Prepare the selected Lake executable and
project's toolchain/dependencies in the authorized environment. The runner adds
no installer or toolchain override; Lake follows the project's configuration,
which can fetch missing dependencies and update its normal build cache. Review
that configuration and use a writable authorized research project.
Do not select a frozen original proof directory. This direct tool is not an
execution sandbox or a new permission grant for confined DSH methods; host
exposure remains a separate consumer responsibility.

The command builds the selected module, runs the toolchain's bundled
`leanchecker --fresh`, then reads the actual target types and transitive axioms
with a repository-owned inspector. Selected statements and their full expression
representations, declaration safety, actual axiom types/origins, step logs and
runtime observation are retained in the output directory. Each step separates
stdout from stderr; warnings remain readable without corrupting the inspector's
JSON. `check.json` describes only those formal statements:

- `checked`: kernel replay succeeded, all selected propositions are in its
  safe/nonpartial domain, and they use only the standard logical axioms (or
  none). The inspector compares actual axiom declarations and loaded origins
  with the installed standard library; familiar names alone are insufficient.
  Explicit hypotheses in the statement
  remain hypotheses; no unconditional category or novelty claim follows.
- `not_accepted`: at least one target is outside the safe/nonpartial proposition
  domain, uses an actual Lean admission, or has extra axioms requiring review.
  Those axioms retain their actual types even when their names resemble
  standard logical axioms. Native-evaluation axioms retain their
  compiler/execution trust obligation; names resembling `native_decide` are
  not automatic approval. Inspect per-target outcomes and original evidence.
- `unresolved`: the selected check could not finish, including unavailable
  tools, missing declarations, malformed inspection, build or kernel-replay failure. This never
  means that the mathematical proposition is false.

Exit codes are respectively 0, 1 and 2. Keep original proof source, necessary
dependencies and these selected check records beside the existing finding;
do not copy the campaign or create a second claim database. No report boolean
confers proof authority. Scientific review must still check the correspondence
between the formal definitions/premises and the intended mathematical claim.
The runner assumes an authorized environment and honest installed tooling;
it does not defend a host against hostile Lake build code or crafted object
files. It does not execute imported project initializers during inspection.

For the narrower optional based-ring Lean prototype:

```sh
"$AUTOTQFT_PYTHON" scripts/check_environment.py formal
```

This builds the generic Lean kernels; it does not check generated candidate
theorems. The [formal-lane guide](../prototype/lean/README.md#check) supplies the
separate fixture and selected-theorem commands. Formal success applies only
to the encoded theorem surface, not complete category verification or M3
acceptance. Missing Lean leaves this optional capability unavailable.

## Moving or repairing an installation

After moving a checkout or external data root:

1. update `.autotqft/env.local`;
2. recreate external directories;
3. re-instantiate and precompile the pinned Julia project;
4. discard or rebuild machine-bound sysimages and caches; and
5. rerun `core`, `theory`, and the focused changed-surface tests.

When a check fails, rerun the named command directly and preserve its complete
stderr. Report the profile, exact commit, command, exit status, and first
failing proposition. Do not “repair” a scientific artifact, frozen database,
or source snapshot in place to make a new implementation pass.
