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

The following is theory's execution policy, not a rule that the common PBS
adapter applies to numerical or full-chain tasks. All callers use the same
[submission and job-control boundary](../prototype/autotqft/execution/PBS.md);
policy and private site settings determine requests without being embedded in
the verifier, completion methods or a theory-specific submitter. Use the same
operator-owned cluster configuration as numerical and full-chain callers;
full-chain maintains that common authority and the shared policy/application
boundary. A distinct theory runtime does not require a copy of cluster settings.

Classify resources per scientific command. Complete supplied-data verification
has fixed coordinate and predicate domains; estimate work and memory using
fusion/path block sizes, coefficient field degree and bit sizes, live workspace,
parallel-child replication and comparable complete-path measurements. Allow
several such jobs on one theory host when aggregate requests fit with headroom.
Finite work is not constant-cost arithmetic or a universally tight peak estimate.
Exact input encoding/root isolation needs its own measured requirement, not an
assumption that it costs the same as verification. Imperfect estimates require
reasonable headroom and observation, not blanket whole-host reservations.

Use command-specific CPU and memory requirements for ordinary shared-host
admission, including numerical and full-chain work. An uncertain theory memory
estimate does not justify reserving the entire host. Estimate the actual next
operation with reasonable headroom, observe its growth and reconsider work at
meaningful checkpoints. A concrete need for isolation must be explicit; a
theory/module label does not establish it. Configure the available destinations
and their existing queue/server routes, separately from login hosts. The common
executor selects each new command using current compute-local observations and
native allocation facts, without per-job owner approval.
A login route alone does not authorize computation. If the operator explicitly
permits a host to serve both purposes, its destination can set
`allow_login_compute: true` in a shared-only profile with positive CPU and memory
headroom. Keep prohibited hosts outside the destination allowlist. See the
[PBS host and headroom contract](../prototype/autotqft/execution/PBS.md#shared-host-observations-and-access)
for observation, startup and concurrency limits.
The common submission owner excludes a destination from new shared placement
when a copied profile or destination minimum would inflate its KiB-rounded memory
allocation. Other qualified authorized destinations remain usable; the refused
candidate has a configuration diagnostic, separate from capacity contention.
Remove that arbitrary minimum from the operator configuration; do not lower the
scientific estimate. Earlier accepted originals keep their requests and IDs and
remain readable/reusable. This rule applies to direct, hosted and all three
scientific callers; local configuration describes the available site and grants.
Qualify the required isolation outcome rather than one PBS placement flag.
An ordinary reservation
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
Do not request this whole-host allowance for every exact verification by default.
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

Qualify the common profile's compute observation routes and service exclusions
before new submissions; see the [placement configuration](../prototype/autotqft/execution/PBS.md#private-site-configuration).
Each new task scans its eligible nodes. A missing observer refuses new placement
while original-job reads remain available. Roll out the repaired short-lived
controller to each actual caller without rewriting its frozen science or jobs.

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
| Apple Silicon/macOS | A qualified supported build, such as Accelerate or OpenBLAS | `VECLIB_MAXIMUM_THREADS` or `OPENBLAS_NUM_THREADS`, according to the actual linkage |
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

Qualify changed native builds in independent cold processes as well as repeated
calls, using representative operation shapes and real/complex inputs. For an
MPS runtime, include retained-state loading, unchanged-ray canonicalization and
the affected measurement consumer. After a native factorization failure, retain
the failing input and check reconstruction independently; a successful later
call does not repair the earlier result. Package version equality does not imply
equal native builds. Where possible, compare builds at the same versions to
separate backend changes from package upgrades. Correct the environment rather
than bypassing canonicalization, relaxing accuracy or retrying until an answer
agrees. These checks belong to environment qualification, not every measurement;
see the reproduced boundary in [#611](https://github.com/TanTsiChen/autoTQFT/issues/611).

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
Both this adapter and the structured construction CLI return the retained
`checks` (stage, outcome and detail) in ordinary escaped stdout JSON alongside scope and
overall outcome. Use these original diagnostics for the next research decision;
the complete inputs, witnesses and proof remain in `CATEGORY.json` for detailed
inspection. This response neither repeats verification nor proves novelty or
nonexistence. Diagnostic text is not a canonical mathematical identity value;
decode it as ordinary JSON without normalization. Operational progress stays on stderr.
Both file adapters keep verification children in the foreground command's
process group so its execution owner can stop that work. Their verification
deadlines also terminate and reap those children before returning. This does
not make a PID-only kill an owned job cancellation, or qualify containment of
arbitrary constructors/research programs that detach; shared containment
remains separately scoped under #519.
Needed older formats use the public selected-format reader, not a second writer.
The old `verification.closed_object` CLI is removed, without a forwarding shim.

### Optional category properties

Classification is an explicit optional operation on an already complete positive
category proof. It is never required by `category verify` or `category reopen`.
Supply exact Gram matrices and/or twists only when available; this command does
not search for missing structures or select a physical interpretation:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.category_properties assess \
  "$AUTOTQFT_WORK/category-proof" "$AUTOTQFT_WORK/properties.json" \
  --gram "$AUTOTQFT_WORK/gram.json" --twists "$AUTOTQFT_WORK/twists.json"
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.category_properties read \
  "$AUTOTQFT_WORK/category-proof" "$AUTOTQFT_WORK/properties.json"
```

Gram input maps each `a|b|c` fusion channel to its complete exact Hermitian
matrix, including the unit channels. Twist input maps each original simple label
to its exact twist. Keep the original basis and exact-value encoding; a changed
gauge requires compatible changed witnesses. `--gram` and `--twists` may be
omitted independently. `--seconds`, if supplied, bounds the native extra-structure
check, not category validity. Unsupported local transparency remains unknown.

The output must be a fresh supplement file. It contains witnesses, exact-check
outcomes and original category/proof references, not another N/F/R copy. `read`
derives properties and `tags` from those original predicates, without a current
verifier or native process. No separately editable summary is stored. False or
unknown optional properties do not reject FC/BFC.
A different category/proof or altered retained bytes is rejected by this optional
reader, while the original category remains independently readable. Further
assessments use new files rather than overwriting completed evidence.

For direct Python use, `evidence.category_properties.assess(...)` returns an
immutable `PropertyRecord`; pass that record to `retain(record, fresh_path)`.
The checker snapshots the supplied witnesses before work and binds them to the
outcomes on completion. `record.document` and the reader's `assessment` are
detached inspection views: modifying them cannot produce a new checked record.
To check different witnesses, call `assess` again. Retention preserves the
original record, never recomputes its binding from an editable dictionary. This
evidence association does not authenticate arbitrary producers or replace review
of their checking mathematics.

See the [property semantics](design/categorical-refinement-profiles.md#current-optional-property-supplement).
These are mathematical classifications, not lattice realization or spin-TQFT
predictions. The downstream interpreter/view integration is a separate issue/PR
(#538), not an automatic effect of storing this supplement.

### Category-level topological qualification

To test whether given N/F/R data describe the bulk anyon theory of a
bosonic or fermionic topological order, use the direct TQFT interpreter.
Run the first command only for a new complete input. For an existing
positive N/F/R proof, use its directory in the second command.

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.category verify \
  "$AUTOTQFT_PROPOSAL_ROOT/spec.json" "$AUTOTQFT_WORK/braided-proof" --scope NFR
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.tqft "$AUTOTQFT_WORK/braided-proof" --direct
```

Supply the chosen fusion and braiding data in orthonormal fusion bases
when possible. In those bases the interpreter checks the unitarity of the
given F and R matrices directly. It can also verify positive inner products
in other bases. It does not search for different F or R solutions with
the same fusion rules.

Python callers use `autotqft.evidence.tqft.interpret(root)`. The interpreter
checks unitarity, compatibility of the twists with fusion and braiding,
and which simple objects braid trivially with every anyon. The vacuum
alone gives the bosonic case. In the fermionic case the only additional
transparent simple object is a local fermion.

On `status="interpreted"`, read `physical_scope.type` and `derived_data`.
The latter contains the predictions listed below. The matrices are
`normalized_S` and `topological_T` for bosons, or
`reduced.normalized_S` and `reduced.topological_T_squared` for fermions.
For lattice research, use `--qualify` during task preparation or reuse the
original theory Worker report with `--tqft-report`. A manually supplied
`--interpretation` file is research context, not a computed prediction.
An established obstruction gives `inapplicable`. Insufficient evidence gives
`unresolved`, and N/F without a braiding gives `unsupported`. In each of
these cases `derived_data` is null. Direct mode exits with zero for a
completed decision, including `inapplicable`, and 2 for no decision.

To inspect the predictions numerically, run

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.tqft "$AUTOTQFT_WORK/braided-proof" --numerical
```

This view keeps ground-state counts as integers and gives double-precision
values for quantum dimensions, vacuum-disk γ in nats, spin and central-charge
residues when available, and modular matrices. Each complex matrix has
`real` and `imaginary` arrays in the reported basis. For fermions,
`representatives` fixes the order of the orbits for both matrices and
quantum dimensions. The reported total dimension in this basis already
counts each orbit once. The matrices apply to spin structure 00.
The lattice task retains the original exact qualification result. The numerical view
provides no certified rounding bounds. A conversion failure returns
`unavailable` without changing the exact decision.

For a parent with a chosen minimal modular extension, use the two
retained proofs and a JSON file containing the extension's `fermion`
label and the complete parent-to-extension `embedding` in the same fusion
bases. For example, a two-label parent embedded as `0` and `e12` can have
`{"fermion":"e12","embedding":{"0":"0","e12":"e12"}}`.

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.tqft "$AUTOTQFT_WORK/parent" \
  --spin-extension "$AUTOTQFT_WORK/extension" \
  --spin-selection "$AUTOTQFT_WORK/selection.json" --numerical
```

Omit `--numerical` to retain the exact spin report. Here `--gram` or
`--properties` applies to the extension. A spin selection is separate
from `--direct`. A numerical spin report includes both proof references,
the chosen fermion, the embedding and the sector bases. Read each
`maps[operation][source_sector]` using its reported target. A missing
odd R–R map leaves the parity counts and the proved blocks usable.

To inspect all branches, including the state sum for a fusion category,
use the full report.

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.tqft "$AUTOTQFT_WORK/category-proof"
```

No profile, Gram matrix or twist input is required. The optional `--seconds`
allowance bounds the extra operation; it is not a mathematical decision rule.
Python callers use `autotqft.evidence.tqft.qualify(root)`. Call
`autotqft.evidence.tqft.report_index(report)["direct"]` to locate the
physical data of the supplied braiding. This works with both scalar and
multiplicity-indexed presentations. It uses the original simple labels and
fusion bases without a family name or a choice of fermion.

| Direct interpretation | Basis | Matrix and diagonal paths returned by the index |
| --- | --- | --- |
| `bosonic_unitary_modular` | All simple objects | `S_path`, `T_diagonal_path` |
| `fermionic_super_modular` | One representative per local-fermion orbit | `S_path`, `T_squared_diagonal_path` |

Only `status="interpreted"` supplies these paths. Bare N/F has no specified
braiding. The state sum refers to the Drinfeld centre in its own branch.

For the theory Worker read `index.direct.observables`. Lattice proposal and
target comparison expose this same index under the selected report's
`direct` entry or at `observables` for an interpreted `unitary-braided@v1`
file. Each entry gives a path relative to its file and the relevant basis,
power or period. A selected extension uses `spin_torus.observables`.

| Prediction | Unitary modular | Unitary super-modular |
| --- | --- | --- |
| S and twists | S and θ | Orbit S and θ² on the doubly antiperiodic torus |
| Spin period | 1 | 1/2 on orbits |
| Central charge | modulo 8 | modulo 1/2 |
| Ground space | Closed surfaces indexed by genus | Unpunctured torus with explicit spin and parity choice |
| Vacuum-disk entropy offset γ | ln D | ln(D/√2) counting the local fermion in D |

For the given braiding, forward S uses the normalized quantum trace of
double braiding the dual of the row label with the column label. Inverse
means the inverse of this matrix. On fermion orbits, multiply the
representative block of the normalized premodular S by √2. The direct
report records the convention in `physical_scope.S` and the numerical
view in `S_convention`. For non-self-dual labels the choice of dual
can change the complex entries.

For a fermionic torus compare `closed_surface_dimension` with, for example,
`spin_surface={"sector":"00","parity":"even","physical_interpretation":"Both cycles antiperiodic, even parity."}`.
The first and second digits select the boundary conditions on the two
cycles (0 antiperiodic, 1 periodic). For r local-fermion orbits the total
is r in each structure. The 00, 01 and 10 sectors have r even and zero
odd ground states. Use only `total` in 11 unless a selected extension
supplies the split. These are topological-limit predictions.

For every positive predicted dimension q, a finite comparison needs the
ordered lowest q levels and an estimate of the gap to the next level in
the requested space. A total across parities requires global ordering.
For `even` or `odd`, supply a spectrum for that parity. If the solver resolves
a single conserved product charge with eigenvalues ±1, include
`even_product_eigenvalue` (1 or −1) in `spin_surface` and justify the assignment
in `physical_interpretation`. The assignment is a physical hypothesis.
Use the whole parity sector, including all momenta. A merged spectrum for
both parities cannot measure the gap within either one. A prediction of zero has
no spectral prefix to test. Without the required observations the result
retains `predicted_dimension` and reports `observation_unavailable`.
For a size series, two predictions can be distinguished by their dimensions
only at an instance supporting both prefixes. The same requirements apply
when reopening a claim of discrimination. An estimated finite gap alone
does not identify a ground manifold or a phase.

For a disk entropy comparison, inspect the subtraction for each state.
The measurement can finish even if parity is unresolved in every state.
In that case the comparison retains the predicted γ and returns
`observation_unavailable`. An entropy difference can discriminate between
predictions only on a state with a finite estimate in both comparisons.

If the identity metric fails on a braided input, the interpreter tries a
diagonal metric and then, for fusion multiplicities, reconstructs full
Gram matrices when linear constraints determine them up to scale.
Inspect `checks.diagonal_metric` and `checks.full_metric` for the attempts
made. A successful reconstruction includes the exact `gram` witness.
An inconclusive search leaves unitarizability unresolved unless an
independent argument settles it. A rejected candidate leaves automatic
metric reconstruction available. For example, a pointed category retains
its unitarizability proof even if `checks.supplied_metric` rejects a
proposed Gram matrix. The direct report preserves the independent
decision and reason in `unitarizable`. To test a known witness directly, pass
`gram=blocks` or `--gram blocks.json`.
Each key `a|b|c` names a positive-multiplicity fusion channel and its value
is a square array of exact coordinates of size `N_ab^c`. Include all unit
channels with the identity matrix. A scalar block of norm squared 1/4
is `[[{"rat":[1,4]}]]`. This option requires no supplied twists.
The original complete proof stays read-only, and pentagons/hexagons are not
repeated. Exact extra-structure progress goes to stderr; stdout is escaped JSON.
Exit 0 means the operation was evaluated, not that every interpretation is proved;
inspect the separately scoped `PROVED`/`DISPROVED`/`UNRESOLVED` branches. Exit 2 is
an operational nonresult. No new retained proof or category DB is written.
On a Julia process failure, the transferable report retains the observed exit
status and any recognized mathematical diagnostic. The Python qualification
logger emits the full process diagnostics only at debug level. Keep debug
logs local.

If the same category already has a checked Gram supplement, pass its original
`PropertyRecord` as `properties`, or use `--properties <original-property-file>`.
The existing property reader checks the exact category, presentation and NF/NFR
association once. A proved compatible metric is reused without repeating its
positivity or F/R isometries; missing/failed metric checks leave the ordinary
qualification route available. The supplement's selected twists are **not**
automatically selected here. An editable summary, different original subject or
changed witness is not accepted as original property evidence.

The report distinguishes original anyon data from a state-sum theory with bulk
Z(C), and separates nonunitary mathematical TQFT from physical realization.
For N/F/R outside the unitary physical scope, inspect the direct result's
`mathematical_assessment` for the original branch conclusions. For example,
Yang–Lee can have a proved modular branch and an obstruction to unitarity.
The full qualification retains the mathematical data. A timeout cannot
establish such an obstruction. Fermionic data do not select a spin extension. See the
[exact decisions and remaining limits](design/categorical-refinement-profiles.md#category-level-topological-qualification).

In `method-development` and `free-exploration`, the agent can pass the
`retained_root_reference` from a positive validation or a `result_id` from
`list_retained` to `autotqft_method_development_qualify_tqft` as `result_id`.
The tool records the full report in `tqft/NNNN.json` and returns the report
ordinal, reference and branch index. Read `index.direct` first. An optional
`gram` argument supplies the exact blocks above. For an explicit spin selection
the corresponding argument is `spin.extension_gram` on the extension.
Use `autotqft_method_development_read_tqft` with the ordinal
and a JSON path such as
`["interpretations","fermionic_anyon","data","reduced","normalized_S"]`.
Follow `next_offset` for additional pages of exact JSON text.
For double-precision predictions from the same report, pass
`view="numerical"` and `json_path=[]`, or select a field in that view
such as `["topological_entanglement_entropy","gamma_nats"]`.
Selecting a numerical observable converts only that top-level field. A
request for the root, status or failure reason renders the full view.
The Worker verifies the retained report on every read and returns
`source_reference` for the original. The numerical page digest and byte
count refer to the rendered JSON at `binding_path`. Further pages reuse
successful conversions while the original report bytes match.
Python callers can pass the result
of `interpret(root)`, `qualify(root)` or `qualify_spin(...)` to
`autotqft.evidence.tqft.numerical_predictions(report)`. With `field=...`,
an absent field on an interpreted report returns `status="unavailable"`.
During conversion the exact root order is computed once per minimal
polynomial. Each distinct indexed root still has to round-trip exactly.
For a selected extension, `torus_ground_space` contains the parity
counts, `sector_bases` gives the coordinates and `maps` gives the S and T
blocks. Check the status of the requested parity block before use.

When a task calls for a single physical interpretation, select the
`unitary-braided@v1` profile in `interpret_retained_category`, the lattice
task's `--interpretation-profile` or the operator's `interpretation_profile`.
Task preparation saves one `qualification.json` with its `physical` decision
and exact data. Specifying `--qualify` as well performs the same single
calculation. If both time allowances are supplied, they must agree.
An optional witness
contains `complete_presentation_reference` and `gram`. The existing
`matrix-supplied-unitary-ribbon@v1` profile still tests selected twists.
For the general profile compare `modular_data` on the bosonic branch or
`fermion_orbit_data` on the fermionic branch. Omit `qualification_branch`
to use the physical branch selected by the computation.

For a proved unitary modular theory, the bosonic branch lists
`fermion_centralizers`. For each order-two fermion it gives the simple
labels with trivial monodromy. In `free-exploration`, pass a chosen list to
`stacking.propose` under `subcategories` with the original result as
`parent_id`. Verify the restriction with `stacking.validate` and qualify
the resulting proof separately. For spin data of that restriction, use
its new `result_id` with `spin={extension_id,fermion,embedding}` in a
second qualification. The extension ID selects the original modular
proof. The embedding maps the restricted labels to the original labels.

Lattice preparation can explicitly run this operation and retain its original
report as `qualification.json` with kind `topological_qualification`:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.lattice_task \
  --category-root "$AUTOTQFT_WORK/category-proof" \
  --brief "$AUTOTQFT_WORK/brief.md" --output "$AUTOTQFT_WORK/lattice-task" \
  --qualify --qualification-seconds 120
```

The allowance above is optional. The `category_handoff prepare` entry accepts
the same options. To reuse a theory run, pass `--tqft-report` with the original
path for each selected report. The reader checks the original ledger entry,
content digest and selected category binding. Choose either reuse or a fresh
calculation for each scope. Both are opt-in. The lattice and comparison agents
can locate the predictions through `tqft_predictions` in `describe`.
The index and comparisons read the original result, with its input association
and byte integrity checked by the existing record owners. They do not repeat
mathematical qualification. Both agents reuse the index while paging through a
fixed task. Other research notes remain readable. An independent alternative
can use a `reference` to state a conditional theoretical hypothesis.
An operational nonresult or unresolved
branch remains available research context and does not reject the category.
Use `--tqft-report` to reuse a produced report without native work.
The `resources` argument cannot declare arbitrary JSON to be a computed TQFT
result. Saved qualifications predating the recorded `physical` selection remain
readable, but require recomputation before supplying direct predictions. Continuation, candidate reopening and comparison preserve the
original bytes. Neither receipt nor a matching binding is a new mathematical
proof or a physical realization claim.

In `target-comparison.compare_quantity`, select
`prediction="inputs/qualification.json"`. Omit `qualification_branch` to use
the computed direct physical selection, or name an explicitly different branch. The proved unitary `bosonic_modular` branch supports
closed-surface dimensions and extracted modular-data comparison under the
existing finite-size and correspondence conditions. Its conditional vacuum-disk
TEE descriptor also supports `tee_gamma` comparison under the existing entropy
and geometry conditions. The `state_sum` subject is Z(C), not the given category.
`fermionic_anyon` retains full premodular S and twists and reduced orbit S/T².
For proved unitary inputs it also supplies the intrinsic torus counts,
disk TEE and a charge residue when the exact congruence check completes.
See the [derivation](design/categorical-refinement-profiles.md#intrinsic-fermionic-predictions).
The explicitly selected unitary `state_sum`
branch also supports its supplied disk TEE without relabeling the given category.
Nonunitary data remain readable/citable; an unsupported quantity returns
`prediction_unavailable`, not a physical negative. Target reports stay outside
the blind numerical research input.

`fermion_orbit_data`, `topological_spins`, `chiral_central_charge` and
`spin_mapping_class` compare already extracted quantities. Use
`observation_path` to select the exact value in the original frozen numerical
JSON. Select from the `result` of a computed measurement, the retained
`modular_interpretations` in its analysis or a separately frozen extraction.
Experiment parameters and unsuccessful attempts cannot supply observations.
For orbit data, `observation_paths.s` and/or
`observation_paths.twist_squares` select original arrays in that one resource;
no replacement observation is supplied in the request. A whole-resource binding,
the selected paths and the original numerical analysis survive cold receiving.
This does not qualify the extraction or correspondence. The target-aware role
must justify physical meanings, labels, cycles, orientation and normalization
from the original evidence. It cannot fit a basis or replace raw values.
Spin residues use period one or one half. Select `congruence_mod_half` for
intrinsic fermionic central charge, `congruence_mod_8` for a modular theory
or selected extension, or `absolute` for an independently supplied value.
The comparison never fills a missing absolute
lift from a congruence. Missing measured quantities remain missing.
On the same observation, a prediction of 14/5 modulo 8 also predicts
3/10 modulo 1/2. Agreement with the former cannot exclude the latter.
Likewise, spin residues modulo one determine their residues modulo one half
in the declared measurement order and orientation.
To claim a distinction, cite usable quantity comparisons for the supported
hypothesis and each disfavoured alternative on a common measurement.
Raw citations, including plans and failed runs, can document limitations
but cannot supply a missing comparison. A second name for the same frozen
bytes preserves the measurement at each selected path. Spectral comparisons
match individual model and spectrum bindings across single runs and size series.
Final assessments compare only the predictions actually tested, in the selected
observational paths and declared conventions. Equal predictions, including
congruent residues, cannot distinguish alternatives; unavailable portions of a
comparison supply no exclusion. Different predictions do not by themselves
establish measurement quality, physical applicability or phase identification.
Congruence identity uses the original exact theory prediction; the measured
discrepancy and its tolerance remain binary64. Hypothesized sector, parity and
operation labels do not add measurements. Compatible cited views of the same
quantity and original observation are combined, so splitting S and squared
twists across calls cannot create a distinction. Conflicting joint predictions
remain separate; this guard does not search correspondence assignments or mix
different hypotheses into an artificial match.

For an explicitly selected fermionic modular extension, the separate Python
operation is `autotqft.evidence.tqft.qualify_spin(parent_root, extension_root,
fermion=extension_label, embedding=parent_to_extension_labels,
extension_properties=None, seconds=None, progress=None)`. Both roots must hold
original positive complete N/F/R proofs. The injection uses the same fusion
bases; it is checked against the actual coordinates, not category names.
This operation derives only torus spin sectors, with parity dimensions and
explicit source/target S/T maps. Fixed vortices use the complete F data for
their odd RR S, in the reported `Hom(b,f tensor b)` splitting coordinates. Read each
block's status; a failed exact replay stays unresolved and a supplied
nonorthonormal basis is not silently normalized. It does not choose an extension,
supply an absolute central charge or write a new DB. For a fresh `spin.json`
in either lattice preparation entry, supply `--spin-extension-root` and
`--spin-selection`. The selection file contains exactly the extension
fermion label and the full embedding, for example
`{"fermion":"psi","embedding":{"1":"1","x":"psi"}}` for matching Ising
and two-object parent presentations. The optional `--spin-extension-properties`
and `--spin-seconds` apply to the extension calculation. The report records
`requested_fermion` even if the calculation times out. Select the
`spin_torus` branch for comparison. Receiving checks the parent binding and retains the extension proof
references and supplied embedding without rerunning either proof. Each map
comparison selects operation, direction, source/target spin sector, parity and
both original index orders. Justify the original producer coordinates; raw odd
splitting bases are not assumed orthonormal and inverse maps use an inverse,
not an adjoint. Per-block nonresults remain separate from available maps and
state counts. `spin_surface` selects the spin sector and even/odd/total parity
for a genus-one closed-surface dimension comparison. Finite spectral coverage
and physical parity correspondence remain independent obligations. The
implementation and downstream acceptance record remain under #648, separately
from the already accepted theory producer.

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
  --program free-exploration \
  --run-root "$AUTOTQFT_WORK/dsh-runs/method-$(date +%Y%m%d-%H%M%S)" \
  "${research_question:?Set the selected mathematical question before launch}"
```

The launcher uses the local route/model/effort selection. Known-long work
requires a suitable frozen source and meaningful internal progress under the
[heavy-task rules](#heavy-computations); an empty/new run root does not
freeze the checkout. `--slots` bounds proposal allocation, not rank or
multiplicity. Every admitted method input, including execution or intake
failure, is accounted even without a total allowance. Omitted `--slots` means
no total count limit; per-call batch bounds do not become total research limits.
The policy's optional `maxValidationRequests` independently limits verification
and comparison. Explicit finite allocations require a total `--slots`.
These settings neither qualify a method nor make the source-blind catalogue
the full theory package. Choose ordinary files/direct tools for research outside
that exposure; supply authorized literature or a literature-capable external
host when it is needed. Do not silently relax a selected blind study.

Select inputs without copying databases or opening the host filesystem:

- `--retained-roots a:b` (or `AUTOTQFT_RETAINED_ROOTS`) selects parent
  directories of retained results/proofs. Use
  `autotqft_method_development_list_retained` to obtain the selected
  result/receipt IDs in method-only or free-exploration sessions. Stacking and
  gauging expose the same shared listing. Optional `include_structure=true`
  adds exact fusion and applicable braiding diagnostics; full data reach the
  method through `input_files`, not the catalogue response. Unreadable inputs
  remain explicit nonresults, not absent categories.
- `--method-roots a:b` (or `AUTOTQFT_METHOD_ROOTS`) selects external research roots
  for source/report inspection, selected report or ordinary JSON inputs,
  derivation or unchanged reuse. It is not a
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
- Ordinary mathematical input does not need to be a complete category or an
  already-produced finding. Use
  `input_files={"partial.json": {"input_path": "data/partial.json"}}`
  for a regular JSON file inside the current run root; add `method_root` to
  select an already-authorized research root. Paths are relative, with no
  traversal or symlinks. UTF-8, unique keys and finite JSON are checked;
  exact coefficient and coordinate checks still belong to the method/verifier.
  Original bytes are frozen once for this call, shared by its slots and copied
  read-only into confinement. No category/finding authority, arbitrary host
  access, source lock or extra input registry is introduced. Preserve required
  original input files under the creator's existing lifecycle responsibility;
  do not overwrite a scientific input needed by a retained finding.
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

- For local matrix F equations, use `autotqft_method_kit.pentagon()`, or import
  `autotqft.completion.pentagon` in direct research. Call
  `pentagon_coordinates(labels, N, inputs=(a,b,c,d), outputs=(e,))`, then
  `pentagon_terms(labels, N, coordinate)`. `N` maps label triples to integer
  multiplicities. Every selected boundary path and internal multiplicity
  contraction is retained. `describe.conventions.matrix_pentagon` gives the
  coordinate convention. Supply your exact arithmetic, unit normalization and
  symbolic unknowns; missing F is never implicitly zero. A solution of selected
  equations still needs a complete presentation and ordinary full verification.
  This does not launch a solver or build inverse/gauge/identity data.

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

The local `worker/owner.json` closure record retains the deciding observation:
connection release, unavailable client identity, client-observation failure or
Worker failure. It preserves the connection at that point and distinguishes
an absent process, a changed creation time, a non-running process and a zombie;
cleanup failure is recorded separately. A later attach/detach does not replace
this evidence. These are process observations, not inferred upstream causes or
scientific conclusions. An absent closure record does not establish a cause;
a successful fresh invocation cannot establish why an earlier owner closed.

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
node integrations/dsh/packages/bundle/lib/launch.js --mode web --port 3081 --program operator \
  --operator-roots "$AUTOTQFT_WORK/dsh-runs" \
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

This explicit-profile example produces a normal lattice-proposer task with
complete category data, a separately checked interpretation and the original
selected category-run feedback. Omit `--profile` to prepare category input
without interpretation; no narrow default is selected. Use `--interpretation`
instead to reuse an existing subject-bound interpretation without recomputing
it; supplying both options is an input error. The direct mathematical Python
APIs also require an explicit `profile` keyword.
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
the positive-cup profile and earlier outputs stay unchanged. See the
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
inside its configured roots. Explicit `--interpretation` files remain
research notes. Naming the matrix profile alone does not supply its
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

### Research assignment preparation

Apply the existing [assignment boundary](design/lattice-proposer.md#research-assignments-and-coordination)
when writing a lattice brief or an outer continuing-research task. Keep the
target, explicit user constraints and revisable initial direction distinct in
the actual task, shared allocation notes and native goal. Do not turn an initial
implementation allocation into a permanent restriction or carry an all-peer-read
obligation into a new launch.
For example, an assignment can state:

> Pursue the supplied target under the stated physical constraints. The named
> construction direction is an initial allocation and may change on scientific
> grounds before exhaustion. Consult relevant existing work when overlap or
> reuse affects your choice; no all-peer status scan is required. Preserve the
> owner, evidence and receiving responsibility for earlier pending calculations.
> When new evidence changes the value of a related calculation you own, decide
> whether its remaining output is still needed. An explicit stop preserves the
> unfinished attempt; it is not a scientific refutation or a completed result.
> Distinguish completion of an auxiliary question, a candidate's realization
> inquiry and the continuing search. Retain useful evidence of order even when
> identity is incomplete. Select further work for what it can change in the
> scientific conclusion or construction decision; pause unresolved work with its
> missing evidence and reentry condition when no useful next step is available.

Supply the actual target, restrictions and available material through the
ordinary brief and references. This wording supplies no mechanism or expected
numerical answer. Apply the [evidence and completion boundary](design/lattice-proposer.md#evidence-and-completion-of-a-question)
at consequential choices. Existing progress and decisions suffice; no new assignment
schema, registry, monitor or scientific scheduler is required.

The DSH launcher copies `program-lattice-proposal` only for its selected lattice
role. Its skill does not change an outer native research task, and ordinary-file
research does not inherit it. Check the actual selected task and role inputs;
do not copy this target-aware assignment or peer history into blind numerics.
For an existing program, prepare a distinct continuation handoff and retain the
original assignment, scientific inputs, source and job identities. Instruction
adoption does not itself cancel or restart work; an owning researcher's later
explicit continue/stop decision follows the assignment boundary above. Record
actual adoption separately from preparation; do not hot-edit a frozen inquiry or treat an
exposure check as evidence of improved scientific choices or search speed.

Analytical research and checks keep their own scientific responsibility even
when an exact operation is costly. Existing workload, observability and execution
rules apply to an outer program too. Do not interpret a confined diagnostic
limit as permission for an unrestricted shell calculation, or automatically
convert a proof question into a blind physical study to obtain execution access.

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


### Selecting a lattice target

A task can start from a physical hypothesis even if the theory is absent from
the category library. Use `--target` with a JSON file giving the target, its
source, physical scope and the predictions to test. A torus count alone can
pose a spectral question. For example, the following hypothesis uses the
vacuum and semion sectors of the semion theory.

```json
{
  "target": "Semion",
  "source": "Two sectors of U(1)_2 on an unpunctured torus",
  "physical_scope": {"type": "bosonic_unitary_modular"},
  "predictions": {
    "closed_surface_ground_space": {
      "examples": [{"genus": 1, "dimension": 2}],
      "assumptions": "Closed periodic surface in the gapped topological regime"
    }
  }
}
```

```sh
export PYTHONPATH=prototype
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.lattice_task \
  --target "$AUTOTQFT_WORK/target.json" --brief "$AUTOTQFT_WORK/brief.md" \
  --output "$AUTOTQFT_WORK/target-task"
```

Use the observable names and exact scalar conventions of `derived_data`.
Supply only known quantities. An empty `predictions` object lets the proposer
investigate a qualitative target. Quantitative comparisons then report
`prediction_unavailable`. A normalized S comparison needs `labels`,
`vacuum_index` and `normalized_S`. Twists and dimensions are optional.
For a `fermionic_super_modular` target, use `torus_ground_space` with
`genus`, `spin_convention` and `sectors`. Each supplied sector names its
predicted `dimensions` by parity. Missing sectors and parities remain unknown.
The task binds the original `target.json` as a hypothesis. No category search,
verification or interpretation runs on this input. The proposer and comparison
roles locate it in `describe.supplied_target`. Blind numerics receive the
microscopic model and numerical question separately.

For a retained category, use `--category-root` to prepare a fresh research input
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
  --qualify \
  --output "$AUTOTQFT_WORK/lattice-task-01"
```

`--qualify` is optional; without it no physical interpretation is inferred.
Use `--interpretation` for research notes or `--tqft-report` for an original
computed result. Add selected UTF-8 text resources with repeated `--reference NAME=FILE`,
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

Both roles' `describe` results expose `pdf_dependencies` for the selected
interpreter: `pypdf` for text extraction and `pymupdf` for page rendering. These
booleans report module discovery only. When the task uses original PDFs, qualify
the existing confined text and image paths in that deployment, including page
receiving by its host. On the supported macOS backend, the focused controls are
run with:

```sh
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -B -m unittest \
  autotqft.realization.lattice_research_test.PdfViewTest
```

A skipped optional test does not qualify the reader. Exercise a selected
scientific source as well when its diagrams or notation matter. Missing optional
software remains an explicit tool nonresult and does not block unrelated research. For matched experiments,
record any symmetric environment adoption and preserve original inputs,
allocations and previous failure records.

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

### Shared lattice research database

The [research database contract](design/lattice-research-database.md) separates
original scientific evidence, indexed descriptions and scoped interpretation.
The [reviewed testset inventory](../harness/benchmarks/numerical/literature-assets/README.md)
is one source; project proposals, unsuccessful attempts and independent reports
use the same record core. Neither import nor a query establishes a phase or
novelty. Numerical solvers and publication admission do not depend on this DB.

From the repository root, prepare a private import manifest, for example:

```json
{
  "sources": [
    {
      "kind": "literature",
      "source": "reviewed-testsets-2026-10-25",
      "path": "harness/benchmarks/numerical/literature-assets/catalogue.json"
    }
  ]
}
```

Paths resolve from the calling directory. Keep operational paths in this local
manifest, not in source labels. A `lattice_run` entry instead names an original
Worker run root and a stable research-source label; its owning reader checks
committed outputs, including failures and unselected revisions. A `document`
entry selects `path`, `source`, `resource`, `record_kind` and `title`, with optional
descriptive `scope`/`authority`, `relations` and `statements`. Do not supply
placeholder scope or qualification text merely to index a report. File entries can require
an exact `binding` containing `sha256` and `byte_count`. A `snapshot` entry
reopens an earlier export. Other producers use the common `record`/`ingest`
interfaces without adding model-specific tables or acceptance rules.

For one ordinary-file numerical inquiry, an `inquiry` source selects `program`
(the existing Program directory), `request` and a stable `source` label.
`research_catalogue.inquiry_records(program, request, source=...)` is the same
Python receiving operation. `Program.read_episode_reports` resolves the original
request and checks its registered episode against the retained Host investment
and selected owner inputs before reading role receipts. A shared directory or
matching physical inputs does not establish that association. Its frozen
physical inputs, question, committed numerical/comparison reports and owner
decisions produce existing model/research/evidence/assessment records. Only
declared report attachments are read. Conversations, scratch, unrelated peers
and input catalogues are not imported. Numerical assertions and comparison
interpretations remain producer statements; no phase, target match or novelty
status is inferred from their text. Ambiguous JSON (including nested duplicate
keys) remains complete original text instead of silently losing assertions.
Missing reports are listed in coverage.

This read does not dispatch, acknowledge, renew or stop an inquiry. Run indexing
after a useful original delivery or decision, independently of its publication.
If indexing is unavailable, retain the original and retry that import; do not
repeat research or make an optional DB a receiving prerequisite. Damaged selected
originals stop that import with their error, leaving earlier committed records
intact. `research_host.read_investment` supplies the shared read-only association
check; it creates no missing binding and requires no active investment. The
public `research_host.read_file_report` checks a receipt and its selected bytes;
Program supplies inquiry association when indexing, while standalone original
documents remain readable without adopting them as a new inquiry's results.
Its `materialize=False` option validates one original at a time without retaining
all payloads; Host uses this option for receipt-only cold receiving. Catalogue
imports explicitly retain the selected contents they need. Both paths check
every selected file, without adding an attachment-size limit.
To hand over an inquiry with its received reports and owner dispositions,
select its research question record (`origin.resource = episode.json#question`)
as the export root, with `--related answers concerns corrects`. Selecting only
a report does not implicitly include every later owner decision. These explicit
relations receive the inquiry context without traversing all other studies of
the same physical model. Retained but not yet Host-received native deliveries
remain with their original caller; this import does not enter recovery for them.
Accepting an already indexed pending request preserves that question root, so
the same explicit export receives its later reports and decisions. Parsed
numerical descriptions keep ordinary floating-point semantics; import does not
require exact decimal arithmetic. An unencodable optional JSON view falls back
to the original UTF-8 report text.

```sh
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -m autotqft.realization.research_catalogue \
  --database "$AUTOTQFT_WORK/lattice-research.sqlite" import \
  --manifest "$AUTOTQFT_WORK/research-sources.local.json"
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -m autotqft.realization.research_catalogue \
  --database "$AUTOTQFT_WORK/lattice-research.sqlite" query \
  --kind model --query "chiral" --count 20
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -m autotqft.realization.research_catalogue \
  --database "$AUTOTQFT_WORK/lattice-research.sqlite" export \
  --output "$AUTOTQFT_WORK/research-snapshot.json"
```

Imports are atomic and repeatable. Queries expose `total` and `next_offset`;
use the latter as `--offset` to read remaining matches. Export refuses an
existing destination. Repeat `--record ID` to export selected records and their
declared dependency closure; omission exports the complete indexed selection.
Coverage describes supplied sources, not all literature or all project history.
For a selected export it contains the original imports contributing to the
selected records and dependencies; a shared import keeps its original omissions.
A live query page carries coverage for that page's records. Use a full export
when inspecting whole-catalogue coverage, rather than expecting it on every
small query or handoff. Selected export does not decode unrelated record bodies.

To receive new descriptions starting from an older subject, select its exact
record ID and the relevant incoming relation names. Subject statements are also
included. For example, after importing the selected later reports or corrections:

```sh
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -m autotqft.realization.research_catalogue \
  --database "$AUTOTQFT_WORK/lattice-research.sqlite" export \
  --record "$AUTOTQFT_SUBJECT_RECORD" --related studies subject corrects \
  --previous "$AUTOTQFT_WORK/research-snapshot.json" \
  --output "$AUTOTQFT_WORK/research-current.json"
```

`--related` follows only the named incoming relations and subject statements
recursively, before adding outgoing dependencies. Shared dependencies do not
expand the receiving roots. With no names it receives subject statements only;
without this option export keeps its dependency-only behavior. A nonempty
`--record` selection is required. `--previous` returns `added_records`,
`omitted_records` and the previous byte binding; neither file is overwritten.
These are description changes, not resolved conflicts or scientific verdicts.
Choose relation names from the producer's descriptions: lattice responses use
`responds_to`, and research notes can use `references`. The example is a caller
selection, not an exhaustive relation vocabulary.
The Python equivalent is `snapshot(database, selected=ids, related=relations)`.
Use the same exported bytes for the report view and the selected successor task.
Select bound originals and necessary attachments separately through the existing
material reader and task owner; a catalogue entry adds no read grant.

For a new proposer task, add the exported snapshot through the existing task
owner. This example uses ordinary Python APIs and explicit caller paths:

```python
from autotqft.lattice.catalogue import snapshot
from autotqft.realization.research_catalogue import task_resource
from autotqft.realization.lattice_task import read_task, freeze_task

manifest, inputs, _ = read_task(base_task)
files = {entry['name']: (entry['kind'], inputs.selected(entry['name']))
         for entry in manifest['files']}
name, kind, raw = task_resource(snapshot(database))
files[name] = kind, raw
freeze_task(new_task, role='lattice_proposer', files=files)
```

`describe` advertises these resources. The proposer's `catalogue` verb supplies
matching records and `json_path` values for ordinary `read`. Candidate retention
and inherited context preserve their exact snapshot, even when the live DB is
unavailable. Receive a completed or checkpointed run through `lattice_run`, then
explicitly select a fresh snapshot for a subsequent task. This is not a live
database mount or an automatic campaign backfill. Target-aware catalogues stay
outside blind numerical inputs. Source scope and citations remain necessary
when independently selecting eligible physical evidence for a numerical task.

Keep original research history and materials independently available. A
`lattice_run` import receives committed outputs, not every entry in its input
catalogues; use an explicit `snapshot` source to import a prior index selection.
The proposer can read supplied unindexed materials and work without a catalogue.
Parsing is deferred until `catalogue` is called: an invalid index produces a
lookup error without disabling other research operations. This does not bypass
the original input binding checks or make an unavailable lookup an empty result.

### Ordinary-file numerical research

The optional `research-files` host gives an agent ordinary scientific files,
an explicitly selected Python environment and the independent command runner.
It does not require a numerical Study or Worker. Its local JSON grants
name `workspace`, `read_paths`, `runtime_paths`, `python`, either `pool` or an
explicit `pbs` profile, and the selected job `environment`.
These `read_paths` authorize the role's historical access. An individual
`research_run` may select a narrower `read_paths` list for its command, including
`[]` when only the workspace and runtime are needed. Omission keeps all original
grants. Other history remains readable through `research_read`; this selection
does not transfer data or change the invocation's grants. Follow the
[command-input locality boundary](../prototype/autotqft/execution/PBS.md#project-wide-submission-boundary)
when preparing shared workspaces and eligible destinations for retained-state work.
For Linux numerical commands, add an absolute `working_root` storage base on
verified compute-node-local storage. The adapter derives disjoint data namespaces
from the research workspaces, including default Host roles and separate episodes.
Each new command receives a separate directory within its workspace namespace
as its initial working directory and `AUTOTQFT_WORKDIR`, with
local `HOME`/`TMPDIR`. Keep large arrays and useful retained states there;
write compact progress and final text reports to `AUTOTQFT_WORKSPACE`, the
unchanged shared workspace. Job details expose `working_directory`; record
the actual execution host with it. To reuse a state, select its path through
the next command's `read_paths` and restrict `eligible_destinations` to nodes
where it is available. `research_read` cannot inspect an unmounted compute-local
directory. Data from other workspaces require explicit read grants; a shared
storage base does not authorize reading all roles' results. Selected data are
validated on the execution node and mounted through retained file descriptors,
including explicitly granted producer data outside the consumer's own namespace.
Use a qualified bubblewrap runtime supporting `--ro-bind-fd` and `--bind-fd` for
fresh commands with selected data or local working directories. Pinning an object
does not freeze concurrent in-place writes; consume ready producer outputs.
Other commands' data are not mounted by default, and no automatic
transfer or deletion is performed. See the
[storage boundary](../prototype/autotqft/execution/PBS.md#shared-storage-and-numerical-workspaces).
Omitting this option preserves existing workspace behavior. Adding, changing
or removing it for future commands does not relocate or relaunch an already
recorded original. Re-entry retains that original's bootstrap and storage while
still matching command arguments and requirements. It grants no old data access
to new commands; use explicit input grants when receiving historical data from
another namespace. Existing job inspection remains available with an older
confinement runtime.
Keep these grants outside Git; paths and host capacity are
installation choices. Configure the pool with `autotqft.execution.local.configure`
and keep the writable scientific workspace separate from host invocation roots.
Relative grant paths are resolved against the caller's working directory when
the host reads the configuration, before DSH changes directories. Frozen grants
contain absolute locations; the selected Python executable keeps its virtual
environment entry rather than being replaced by its symlink target. On Linux,
the optional `bubblewrap` setting selects the confinement executable. Its
relative path or PATH-selected name (default `bwrap`) is resolved to an absolute
physical location outside the writable workspace before a directory change.
Frozen grants preserve that selection, including `null` when lookup failed;
new execution cannot discover a replacement in the research directory. Missing
confinement still permits existing-file, report and job inspection. For
`research_host` continuation from another directory, use the episode's saved
`runtime.json` as `--runtime`. Its resolved locations preserve the original
workspace, inputs and execution pool. If the episode selected a separate
comparison runtime, also pass its saved `comparison-runtime.json` as
`--comparison-runtime`; both selections are checked before continuing work.

The selected Python environment can use `.pth` files, editable installs or
native libraries outside its own prefix, including symlink targets. Grant those
actual dependency roots in `runtime_paths`; `sys.prefix` alone may not cover the
installed runtime.
On macOS the selected Python, granted runtime executables and workspace programs
may create children; descendants inherit workspace-only writes, read-only inputs
and runtimes, and network denial. Data-only read grants do not grant executable
paths. This supports native theory tools as well as in-process numerical
libraries, without a new scientific Worker or per-domain executor. Linux uses
the existing read-confined bubblewrap namespace for its child runtimes.
These are foreground commands: they must wait for their children and keep them
in the owning runner's process group. For retained theory verification inside
such a command, use `verify_record(..., new_session=False)` or
`CategoryVerificationSession(new_session=False)`; direct `verify` already
offers `native_new_session=False`. Independent calls keep their own group by
default. The raw-input and structured category CLIs already select the shared
group for their verification stage. The ordinary `category_braid.verify` and
joined `centre_braid.verify` APIs also expose `native_new_session=False`; their
CLIs select it, and coefficient constructors retain the foreground group by
default. File/network confinement alone does not prevent arbitrary programs
from detaching a process session; general C ownership of those descendants is
tracked separately in [#519](https://github.com/TanTsiChen/autoTQFT/issues/519).
When preparing or changing this host configuration, check the selected native
operation through an actual confined command. Successful imports or a solve
in the operator's unrestricted shell do not qualify the child environment.
Reuse that check for unchanged jobs; do not benchmark every submission or
grant the whole home directory. Repair a missing dependency grant at the
operator boundary, preserving completed scientific outputs and failed-command
records. It is not a physical failure or a reason to change solver algorithms.

Optional PBS use follows the [shared-file host boundary](../prototype/autotqft/execution/PBS.md#scientific-callers-and-host-access).
Select only the assigned private cluster profile as `pbs`; do not pass a whole
cluster catalogue. The controller and compute node share control records,
scripts and publication paths; `working_root` is resolved on the execution node.
The adapter performs no transfers or automatic local-to-remote routing. Linux
execution needs qualified bubblewrap/user namespaces; neither a missing runtime
nor a failed transport permits unconfined execution. Theory and numerical roles
use separate granted environments and physical host assignments. Deployment
qualifies actual capacity, occupancy, placement and confinement; subsequent
research reviews the relevant current observations without repeating setup.
Scheduler requests and recorded usage are not proof of physical capacity or
enforcement. Inspect the original job after a control interruption; do not
rename and resubmit an uncertain calculation. Bounded native remote agent
receiving closed #247; per-command placement and site-capacity/accounting
receiving remain under #346/#246. Optional whole-host exclusivity in #251
is deferred; do not make that mechanism a
universal prerequisite for an otherwise qualified numerical allocation.

For local inference with a remote scientific workspace, select an optional
`remote` file owner in the local grants. Its `workspace` and `read_paths` are
absolute remote paths; `command` is an operator-supplied argument list beginning
with an absolute local executable, normally SSH invoking `research_files.py`
with a remote grants file. The remote file owner applies the existing grants,
confinement and execution backend. Configure `working_root` in that remote
grants file; the local transport does not duplicate the storage setting.
Keep that configuration and any symlinks
used to locate it outside the writable research workspace. The Python file
owner checks this separation before serving operations, independently of the
local launcher's configuration checks. Local `workspace` is a separate receiving
directory and local `python` runs only the control adapter. Remote paths are
not resolved on the local machine. Stage selected source and inputs separately
before launching; this interface does not deploy environments or mirror runs.

After staging, check the exact local grants through their actual file owner:

```sh
"$AUTOTQFT_PYTHON" -B integrations/dsh/research_files.py \
  /path/to/private/file-grants.json --check-execution
```

This deployment check reuses ordinary directory, original-job inventory and
site observations. It reaches the owner's configured PBS control hop and each
authorized compute observer; a successful SSH connection from a different
machine is insufficient. Missing host trust, unreachable control and incomplete
observations fail with their native diagnostic. Busy hosts and occupied native
resources do not fail this access check: submission still checks current capacity.
Provision only independently verified public host identities in operator-owned
trust configuration; keep strict checking enabled. No site queue/label change
is required. The check launches no inference or payload and does not change
original requests, jobs or grants. Retain its dated result privately, reuse it
until setup changes or contrary evidence appears, and separately qualify the
scientific runtime and confinement. It is not another per-turn research gate.

When selecting capacity for additional research, distinguish successful access
qualification from eligibility for the next command. For ordinary shared work,
inspect both actual occupancy and PBS capacity against that command's declared
memory, threads and sharing mode. Do not require an empty host or combine an
exclusive physical check with shared native eligibility. Existing resident work
must remain visible in the capacity assessment. Follow the [shared placement
contract](../prototype/autotqft/execution/PBS.md#shared-host-observations-and-access) and
let the existing submission owner recheck current capacity for every new command.

Ordinary read, write and job operations are forwarded through the existing JSON
interface. On `finish`, only the explicitly selected completed UTF-8 report and
records are received locally, checked against their remote byte bindings. The
file owner validates UTF-8 for both the main report and selected records before
returning those bindings; local delivery and remote reuse follow the same rule.
Completed tabular text, such as TSV, uses this same path; eligibility does not
depend on a filename extension. Each selection must resolve to a regular file
inside the research workspace. Invalid selections identify the offending entry
and the reason, including unreadable files or invalid UTF-8. This does not make
state arrays or mutable progress eligible scientific delivery records.
Machine receiving batches at most 64 original files and one MiB of UTF-8 text
(plus a final code point) per remote call. This internal transfer requires the
matching file adapter at the receiving host and remote owner; qualify both when
deploying it. Interactive reads keep their existing page limit. Each complete
file is checked against its original binding before exclusive publication;
after interruption, already received files are checked and reused. This does
not introduce an archive, persistent transfer session or scientific replay.
The delivery retains their remote originals. State arrays and mutable progress stay
remote. Authentication stays with the local inference host; the remote control
command receives no model credentials. Reconnection uses the same remote grants,
workspace and original jobs. A control failure does not authorize another solve.
This optional transport adds no scheduling or scientific decision layer.

An operator-qualified transport handoff may resume the same native context.
In the new grants, set `remote.command` to the qualified new argument list and
`remote.previous_commands` to the exact earlier argument lists being replaced.
The common `execution.grants` check is used by the episode caller, invocation
preparation and the native launcher. It permits only this explicit transport
change; local and remote workspace, read paths, runtime, execution and every other grant must
remain equal. An unrelated permission change still requires a separate context.
Prior episode/runtime files and invocation grants are immutable; create the
next invocation with the new operator configuration. If access failed before
an invocation started, retain its prepared grants and use a fresh preparation
record for the authorized new transport. Repeated access failures with unchanged
grants reuse that preparation. Preparation alone creates neither a new native
conversation nor a scientific job; any earlier native context is still resumed.

Changing a route is not evidence that files or accepted jobs are present there.
Qualify the same original file owner and execution backend first. A move to a
different site additionally requires an idle original caller, an inventory with
no unresolved or accepted jobs to lose, byte-checked scientific inputs/workspace
and qualified runtime visibility on the new eligible nodes. Disable new
submissions through the old owner before resuming. Preserve the original
conversation, physical inputs and scope; path spelling alone proves no locality.
The handoff neither copies data nor retries a scientific command automatically.

Before starting or resuming an ordinary-file role, the persistent research caller
reads one directory entry through the original local or remote file-owner
interface. Invalid local grants, such as a missing `pool` or `pbs` selection,
fail before inference. This read does not allocate resources or qualify command
execution; existing-file research does not require a command allocation.

Remote-access waiting does not require inference. If no complete owner reply arrives,
the existing caller retains an operational wait and probes again after 30 seconds,
without creating another model invocation. This fixed access cadence does not
grow with failures or use the agent's scientific review interval. During a model
turn, the same absent-reply condition writes `access-failure.json` with the
operation and original diagnostic, then concludes the turn directly. It does
not call `research_pause` or create its `pending.json`. The caller interprets
that access handoff, including after restart; it owns the next probe time.
Authentication/configuration failures can also make the owner unavailable;
retain their diagnostics for operator repair rather than assuming every outage is
transient. No failed operation is automatically replayed. Once access returns,
the original conversation checks original jobs/files before deciding how to proceed,
including when a submission or write may have succeeded before its reply was lost.
Errors returned by a reachable owner, PBS query failures and scientific decisions
remain separate. Already received scientific products need no new connection.

An older invocation may have an untyped `pending.json` whose reason describes
an outage. Do not infer execution authority from that prose, rewrite the original,
or shorten every scientific pause. An operator can receive a specifically
diagnosed old pause through the existing direct `--resume-run` entry below,
after stopping its old caller at an idle boundary and obtaining exclusive
ownership. Keep the original grants, conversation, workspace and jobs, use a
fresh invocation directory, and return its disposition to the same caller's
checkpoint before further supervision. New access failures then use the
operational handoff. Do not relaunch the campaign's preparation script as a new
inquiry or leave a second sleeping caller able to resume independently.

The operator control command owns transport connection and liveness limits. For
SSH, configure `ConnectTimeout`, `ServerAliveInterval` and `ServerAliveCountMax`
in the private command or SSH configuration. These detect unavailable access;
they are not a deadline for a responsive remote file owner. Each native PBS
control query and independent occupancy probe retains its own 30-second limit.
The enclosing file operation has no duplicate total timeout: a site observation
can compose several queries and a probe, and a job listing can inspect several
original jobs. Let their results, including timeout diagnostics and retained
command receipts, return to the caller. Do not replace this with a larger fixed
whole-operation timeout or a scientific-computation deadline.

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

For scientific review, the agent chooses the attention interval using actual execution stage, recent
progress duration and the next possible decision or intervention. Review new
initialization sooner; stable long iterations can justify a longer interval.
Save the reason with the latest observation, original job/output references and
next action in the existing pause record. The next invocation receives that
same-role handoff and checks original jobs and changed output first; full notes
and method help remain available on demand. There is no automatic stage
classifier, walltime stop or numerical accuracy change in this mechanism.
The caller retains an absolute wall-clock review time and rechecks it during
local sleep segments of at most 30 seconds. This prevents a long relative wait
from delaying an overdue review after controller suspend, and honors the saved
deadline after a clock correction. These local clock checks do not invoke
inference. Accepted remote calculations continue independently. A suspended
controller cannot observe or receive them: run unattended research on an
authorized control host that remains awake. `tmux` and a shorter review interval
do not prevent system suspend; no remote callback or credential migration is
implied.

When particular original commands can enable a useful decision before that
deadline, include their returned execution names in `research_pause`'s optional
`review_jobs` list. The existing caller immediately checks those selected
originals and, while waiting, schedules another read-only pull 30 seconds after
each observation, without inference. A background pull is bounded to 15 seconds
or the remaining review/allocation time, whichever is shorter. Completed, failed or stopped commands,
or a validated payload-exit receipt, permit an earlier same-context review;
they do not establish scientific acceptance or scheduler resource release.
Select needed pending results, not peers or already-consumed results. Omission
or an empty list preserves timer-only review. This also covers a short command
that finished between its last observation and committing the pause.

These observations use fresh, independent requests to the existing file owner;
they do not require remote push, a callback listener or a continuously connected
SSH session. A lost reply, stalled pull or unavailable per-job observation
preserves the original commands and scientific deadline. Selected local batches
retain readable results alongside per-original unavailable diagnostics; an
unreadable or foreign request exposes no execution details. This isolation covers
each selected original's read, authorization and result projection, including
valid JSON with invalid command arguments. Ordinary failures keep their existing
bounded diagnostic; control exits such as `KeyboardInterrupt` and `SystemExit`
propagate. Pending records retain
the latest observation/diagnostic and the next `observe_at`; the same caller
retries without model turns. A validated result can be received after reconnecting.
The original timed scientific review remains due even without a result change.
Provider retry waits and explicit interruption retain their separate authority;
completion attention never bypasses them. The background-query timeout applies
only to this disposable read, not submissions, other file operations or accepted
calculations. Query timeout or loss of the caller ends only the local observer
process group. Each disposable observer holds the read end of a lifetime pipe;
the caller alone holds its write end. Closing that end, including automatic
closure on caller termination, ends the observation without changing signal
handlers or stopping accepted commands. No additional persistent monitor runs.
The observer starts directly in the existing file-owner entry, without loading
the scientific research host or symbolic dependencies. Its lifetime watcher is
installed before reading grants or the request. This entry permits selected
read-only job queries only; ordinary file operations keep their existing entry.
Interpreter and transport startup remain inside the query deadline.
Adoption requires this interface on both the calling source and the selected
file-owner source. Move an existing inquiry at a safe role boundary using the
normal source/transport handoff, preserving its native context and original
jobs; do not hot-edit its frozen runtime. Earlier timer-only pauses remain
unchanged until the researcher selects a new pause.

Network-access waiting is not a scientific review decision and must not be
scheduled with `research_pause`.

The file host also continues the same native DSH conversation after an ordinary
pause, plain return or recoverable inference failure. Each invocation keeps a
fresh run directory and a `native-session.json` receipt with its session identity
and event offsets; the original private DSH home holds one growing log. It does
not copy every earlier transcript into each invocation. Keep that operational
home while this research is active. Completed scientific files and C jobs do
not acquire a dependency on the conversation. Invocations created before this
adapter have no native receipt and continue using their saved handoff.

For a direct continuation, select the unfinished file invocation with
`--resume-run`, the same `--file-config` grants, a fresh `--run-root`, and the
current review message. The launcher requires unchanged workspace and grants,
apart from the explicit operator transport handoff described above;
another role or input exposure starts a separate context. Prior tool results
are dated observations: inspect current jobs and changed files, and reread any
original needed for a scientific decision. The caller's attention schedule,
explicit-stop handling and original-job ownership remain unchanged.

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

Keep that original caller running through a scheduled wait. Its local deadline
checks do not require outer model turns. Do not wrap it in a second polling loop
that emits an unchanged heartbeat to the model after every tool yield. Retain
monitoring in the caller's existing files; use the host's available wait/notification
facility to return for a result, error, due review or user intervention. If the
external tool host necessarily returns every yield to a model, record that as a
remaining host limitation; quieter output alone does not eliminate inference.
Do not use `--once` for unattended work unless its existing caller owns re-entry.
Quiet scientific commands still receive their selected reviews, and stopping a
monitor does not authorize stopping or resubmitting the accepted command.

For routine original-job discovery, `research_job({})` returns compact fresh
observations for every authorized job, including failed and uncertain originals.
It keeps each script locator while omitting resource descriptions, successful
startup detail, duplicate telemetry and output tails. Status, failure diagnostics,
cost values and their qualifications remain visible; unknown cost is not zero. Select a returned name
for full metadata and output, or pass `details:false` with that name for a routine
status check without reading output. `names:[...]` selects a read-only batch of
returned original execution names, without enumerating other jobs or reading
output tails; it cannot combine with `name`, `stop` or `destination`.
`details:true` without a name or selected list returns full
inventory metadata without output tails. Stop or placement changes use detailed
inspection. `research_usage` retains complete execution-owned cost records and
accounting; these display choices do not cache state or alter original jobs.

Preparation, invocation and retained-result reading keep bounded failure details
in their existing local outcome records: `error_type`, `error_message`, and
available native `exit_code`, `errno` or `timeout_seconds`. A simultaneous
launcher failure is distinguished with the `launch_` prefix. Command arguments,
environment and stdout are not copied into these diagnostics. Native stderr and
validation messages may still identify private infrastructure; these operational
records are not public scientific products and require review before publication.
The details do not authorize retries or determine whether a remote action took
effect. Inspect the original prepared inputs and named work before re-entry;
continue completed numerical evidence through its original readers.

Both file and Worker hosts retain the same safe inference-cause facts. The
pinned pi-ai provider reports an undecorated `WebSocket closed <code>` failure
only when response completion was not observed. Selected transport/service
closures can therefore use bounded re-entry, including code 1000; this is not a
claim that every normal socket closure is a network outage. Protocol, payload,
policy, authentication and unclassified failures remain actionable. The
adapter preserves the original code and typed closure cause without retaining
raw provider diagnostics or changing the external provider implementation.
The exact unclassified Codex service-overload diagnostic likewise retains a
typed `service_overload` cause and uses the existing bounded server-error retry
path. An explicit conflicting status, authentication/quota code, decorated
message or other unclassified diagnostic does not acquire that retry authority.
The original `PI_AI_ERROR` code is preserved; no HTTP status is invented.
The retained numerical Worker caller also stops after five automatic follow-ups
in one consecutive inference-failure streak. A successful turn resets that
streak; a committed analysis or research pause takes precedence over exhaustion.
Exhaustion records that operator action is required, retaining the native cause
and original jobs. The shared receiver honors this disposition even when the
underlying failure class remains retryable. It persists `host_unavailable`
without a new retry deadline; restarting the outer caller does not renew the
Worker's exhausted allowance. Explicit `retry_inference=True` re-entry is
required after diagnosis. This bounds failed inference, not scientific research
turns or the lifetime of accepted commands.

For explicitly retryable inference errors, this caller retains the consecutive
failure count and next retry time in `continuation.json`. Repeated failures
double the wait, capped at 30 minutes; a longer provider `Retry-After` still
applies. The initial wait uses the configured fallback review interval. Different
retryable error codes share the same allowance, so alternating transport and
capacity errors cannot create an unlimited loop. A successful research turn
resets the streak; its requested scientific review time is not extended.
An access-only observation does not invoke inference and neither consumes nor
resets this allowance. The same caller preserves the current role's failure
count and backoff across these waits and restarts, without shortening a saved
retry deadline. A different research stage starts its own streak.
After five automatic retries, a further inference failure returns
`host_unavailable` with the original diagnostic and requires operator action.
Restarting the caller or polling with `--once` preserves the allowance and wait.
Unknown failures, authentication/input requirements and explicit interruption
remain separate stops; accepted C commands continue independently.

The same caller supervises initial lattice decisions, independent checks and
check-feedback turns. Each receiving directory keeps `attempt-NNNN` invocations
and its existing `continuation.json`; the returned `host` identifies the actual
producer. Recovery resumes the original task, conversation and committed work.
An unfinished check has no delivery yet; a changed committed report or input
binding remains an evidence error. A completed report or decision can be received
after a late launcher failure, while an explicit interruption stops routing.
Operational retries do not consume another scientific research/check round.
`Host.receive(..., retry_inference=True)` explicitly renews an exhausted Worker
allowance after diagnosis; it uses the same supervisor as numerical episodes.

The optional lattice-to-numerics caller is
`python -m autotqft.realization.research_host --help`. It consumes a prepared
lattice task or committed research decision, prepares target-blind physical
inputs, follows numerical reviews, and returns completed evidence through the
existing comparison/lattice decision loop. `--once` returns responsibility for
pending re-entry to its caller. `--continue-episode` resumes the original
workspace and jobs; it does not clone state arrays or resubmit calculations.

`--runtime` supplies the numerical role's ordinary-file grants. By default the
comparison uses that runtime with its own local workspace and additional
target read grants. Select `--comparison-runtime <local-config.json>` (or
`Host(runtime, comparison_runtime=...)`) when comparison needs a different
file owner or environment. For example, remote blind numerical research can
deliver its completed text locally, followed by local target-aware comparison
of those original reports. The separate comparison configuration contains the
same ordinary-file grant fields; it applies only to comparison. Each role keeps
its own invocation grants, workspace, reports and review interval. A failed
comparison resumes without another numerical solve or changes to numerical
permissions. Re-entry must retain both runtime selections; an explicitly
qualified transport replacement follows the existing owner-handoff rules.

Standalone `Host().receive('lattice-proposal', ...)` or
`Host().receive('proposal-check', ...)` needs only the prepared task and product
reader. It does not need a placeholder local pool or numerical runtime. These
Workers retain their existing confined diagnostic tools; passing a runtime to
`Host` does not expose its execution grants to them. The native launcher still
uses its configured interpreter/environment. Preparing or entering a numerical
episode without explicit ordinary-file grants is refused before creating work;
it never selects an implicit local backend. The full-chain CLI still requires
`--runtime` because it can enter numerical research.

Keep the [operator-owned site configuration](../prototype/autotqft/execution/PBS.md)
as the single cluster authority. Separate role workspaces/read grants and frozen
per-episode execution selections are derived permissions, not independently
maintained cluster catalogues. In particular, an outer launcher environment or
unused local-pool template is not a second numerical execution policy.

A remote owner enforces its own grants. Additional local read paths do not
change them. Keep numerical remote grants target-blind; granting the target to
a shared remote owner exposes it to every role using that owner. Separate
remote comparison requires its own prepared workspace, read grants and staged
original inputs. This option does not deploy environments, transfer inputs or
add PBS scheduling. Local comparison can read already received text without
copying state arrays or exposing the target to numerical research.

For a new remote comparison, build its target bundle from the same resolved
context used by Host, instead of maintaining a filename list in each experiment:

```python
from autotqft.lattice import materials
from autotqft.realization.lattice_task import (
    comparison_materials, inherited_context, read_task, task_context)

# candidate is the selected original proposal; task is the selected current task.
manifest, inputs, _ = read_task(task)
current = task_context(manifest, inputs)
context = inherited_context(candidate['context'], current=current)
comparison_input.mkdir(parents=True)  # fresh local staging directory
for name, original in comparison_materials(context).items():
    (comparison_input / name).write_bytes(materials.data(original))
# Stage this bundle with the existing explicit deployment operation for the
# separate comparison owner. Pass current as lattice_context to Host.prepare.
```

Without a selected current task, use `inherited_context(candidate['context'])`.
The selection includes current category, interpretation/qualification and the
original members explicitly listed by `construction-context.json`, when present.
It preserves logical filenames and original bytes, including files represented
locally by material locators. It does not copy unselected research history,
catalogues or policy, invent a theory report, or recursively follow provenance
links. Selected physical inputs and the original numerical delivery are supplied
separately. Keep this bundle out of the numerical input directory and grants.

After a changed preparation, check the selected files through the comparison's
actual file owner and confirm numerical isolation. A local binding or a successful
directory/execution preflight does not establish that those scientific files were
staged. Do not repeat this check for every unchanged invocation. Preserve completed
inquiries and their reported input limitations; a useful supplementary comparison
is a separately selected question and does not require repeating numerics.

At a completed caller's explicit study/research/check limit, use
`--continue-research <previous-output>` instead. The new explicit allowances are
additional work, not a reset of the scientific inquiry. This entry reads the
latest retained decision and candidate, keeps the complete preceding blind
numerical history, and resumes the pending action. A zero study allowance does
not launch another study. Pending operations still use their original episode;
an allocation boundary is neither a scientific stop nor an automatic renewal.
The retained question, reference resources and exposure declaration stay bound
to their original Hamiltonian, source and physical conditions, including across
zero-work continuations. A new explicit question replaces the retained one;
changed physical subjects do not inherit it. Episode continuation preserves the
same question when the latest same-subject feedback does not restate it.
One study can include many sizes, commands and agent turns, so study counts do
not measure computation or establish an adequate research allocation.

#### External investment control

The external consumption owner's task can be prepared with
`autotqft.realization.research_scope`. Select **one** scientific brief, or one
already prepared lattice task supplying both its brief and its bound target.
Select older tasks and literature separately as references. The shared prompt
builder supplies operating guidance; do not append a copied campaign acceptance
file as a second active scientific instruction. This prepares input for the
existing owner host, not a new agent, permission or investment policy.

The common owner guidance also separates exploratory investment from a claim
of realization: an informative feasible investigation can be worthwhile while
its mechanism is unresolved. It preserves justified stopping, without requiring
a no-go proof, prescribed parameter scan or positive outcome. Pass the assembled
prompt at fresh entry and re-entry rather than relying on a subordinate
proposer's skill to reach the external owner. This is an instruction change,
not an automatic update to a running conversation or frozen experimental task.

```python
from autotqft.realization import research_scope

owner_input = research_scope.prepare(
    work / "owner-input", brief=work / "scientific-question.txt",
    references=[work / "selected-prior-result.txt"],
    handoffs=[{
        "catalogue": work / "selected-research.json",
        "purpose": "Assess whether the selected finite result applies to this question.",
    }],
)
# For category-bound research, use lattice_task=prepared_lattice_task instead
# of brief=. Its existing category and interpretation remain the selection.
owner_prompt = research_scope.read(owner_input.root).prompt()
# Pass owner_prompt to the configured native owner's existing launch/resume
# entry. Keep account, runtime and process ownership in that local launcher.
# For an explicitly continuing assignment with an existing Search, use
# .prompt(search=search) at both entries, as described below.

request = program.request(
    "numerical-episode", prepared_episode,
    purpose="Investigate the explicitly selected finite physical question.",
    owner_task=owner_input.root,
)
# The usual explicit Program.accept(...) still selects this inquiry.
```

The equivalent preparation and prompt CLI is
`python -m autotqft.realization.research_scope --help`. Re-entry uses the same
prepared owner input. A new operator brief produces a new selection; it does
not overwrite previous packets. `program.owner_input(request_id)` reads the
canonical original's selection, including when a later alias or different
current task exists. Existing requests without this optional selection retain
their original behavior. Do not attach new context to an already admitted
episode by editing its input or investment record.

Program retains the selection with the original request. Host preserves it in
the existing investment binding for direct cold re-entry, and supplies its
scientific objective to ordinary-file comparison, including separate remote
comparison. It is checked text in the comparison prompt, not a grant to the
owner's filesystem. Blind NUM receives neither that objective nor the owner's
selected historical instructions. Explicitly bound target inputs must agree with the original lattice
task/episode before scientific entry; ordinary research needs no category
archive. The comparison still reads its original numerical evidence and
separately supplied interpretation; owner prose is not a category certificate.
Prepared bindings establish selection integrity, not semantic agreement of
arbitrary prose, novelty, feasibility or a physical verdict.

`handoffs` is optional. Each entry selects an existing frozen catalogue snapshot
and a receiving purpose; it does not select another native conversation. Use
the database export's explicit roots/relations for the relevant products and
corrections. Their source task/role, applicability and limitations remain in
the records; this prepared owner task is the recipient. The CLI accepts
`--handoff PURPOSE SNAPSHOT` repeatedly. It exposes selected locations and
purposes to the owner without eagerly placing every record in the prompt.
It grants nothing to NUM or comparison. A target-aware Worker receives a chosen
snapshot through the existing `research_catalogue.task_resource` path. Actual
consumer use and native-owner task isolation follow the
[task/handoff contract](design/lattice-research-database.md#task-conversations-and-scientific-handoffs)
and remain distinct from preparation and indexing.

The [scope-preparation qualification](reports/fullchain-owner-scope-2026-11-08.txt)
states the composed tests and adoption limits. Existing campaign launchers must
adopt this shared preparation at a new or safe entry; adding an unused prepared
packet does not migrate their instructions. Frozen tasks and pending scientific
work are not rewritten by that adoption.

`autotqft.realization.research_investment` is the consumption owner's entry for
one explicitly controlled program. A request is pending until that owner
accepts its question, purpose, physical conditions, method freedom and return
boundary. Accepting an inquiry allows necessary method/size/accuracy choices;
it does not approve each solve separately. Delivered proposer decisions return
to the owner. This entry never automatically routes an independent successor.

Deploy the Program, Host, original prepared tasks, credentials and command
configuration on the trusted side. Researchers use the existing restricted
DSH role tools and confined Python calculations. Do not expose the Program CLI,
database, control directory, host configuration or credentials through role
read/runtime grants or an unrestricted shell. A researcher able to launch
another credentialed Host or execution backend is outside this deployment's
guarantee. Keep the control directory outside research workspaces and granted
ancestors; the file owner refuses visible or research-writable authority paths.
Scientific subprocesses do not receive the protected Worker environment.

The investment database remains at the protected Host/File entry. Local owners
use their existing local or PBS backend. With `runtime.remote`, the proxy holds
the authority transaction through the remote submission call; the database,
scope and decision history are never copied or sent to the remote owner.
After withdrawal or loss of authority access, it sends `original_only=true`:
the remote owner may receive the same C original but cannot create an absent
command. Changed command arguments still fail C's original-identity checks.
Every controlled remote run includes this boolean, so older owners that lack
the argument refuse before submission. Upgrade the remote file-owner adapter
alongside the proxy when preparing a new controlled deployment.

The operator-selected proxy must be the researcher's only remote submission
route. Protect its transport/configuration and retain the remote owner's file
confinement; a shell or credentials that can invoke the owner directly bypass
this entry. A call admitted before withdrawal may finish remotely after a lost
reply. Inspect its original C identity; do not replay it under a new name.
Withdrawal serializes with dispatch, not the later scheduler/compute start,
and does not cancel admitted jobs. Existing remote-file research is not
automatically adopted. Qualify the selected deployment before adoption. Trusted
operator actions, other programs and numerical-private work remain outside the
selected program.

Prepare a frozen proposer/check task or an unstarted numerical episode using
the existing public preparation API. Keep the episode outside the protected
control directory. Then, on the trusted side:

```sh
python -m autotqft.realization.research_investment --root "$control_dir" create \
  --owner consumption-owner --purpose "$program_purpose"
python -m autotqft.realization.research_investment --root "$control_dir" request \
  --program proposal-check --task "$prepared_task" --purpose "$inquiry_purpose" \
  --material "$selected_original"
python -m autotqft.realization.research_investment --root "$control_dir" inspect "$request_id"
python -m autotqft.realization.research_investment --root "$control_dir" accept "$request_id" \
  --scope "$scope_file" --reason "$owner_reason"
python -m autotqft.realization.research_investment --root "$control_dir" dispatch "$request_id" --once
```

The scope file is JSON with nonempty `question`, `purpose`, `conditions`,
`freedom` and `return_boundary` strings. The owner reviews the original
materials and relevant alternatives before writing it; a researcher-supplied
statement is not acceptance. `accept` may select several necessary entries
for one inquiry atomically. For a `numerical-episode`, supply its original
`--runtime` and, if needed, `--comparison-runtime` at dispatch. The Python
API accepts an existing `research_host.Host`, including its time allocation.
CLI dispatch accepts the same explicit `--time-allocation FILE`; omitting it on
re-entry inherits the retained allocation. An extension must retain the original
start and previous-deadline history. Omitting `--once` uses the existing Host's
following/recovery behavior. After inspecting an exhausted inference allowance,
the owner may dispatch the same request with `--retry-inference`. This does not
renew investment, extend time allocation or shorten a pending backoff/pause.

Repeated requests with identical input bytes, purpose and materials reuse one
pending record. Renaming roots confers no authority. `inspect` attaches compact
same-subject request history for the owner; matching bytes are only a lookup
lead. Use `associate REQUEST ORIGINAL --reason ...` only after accepting that
the scoped physical question and purpose are the same. Different independent
replications and implementation improvements can be separately accepted even
on the same physical inputs. There is no family blacklist or novelty threshold.

`dispose WORK paused|ended|answered --reason ... --evidence ORIGINAL` withdraws
new work without changing the scientific verdict or cancelling admitted jobs.
Original job inspection, read, finish and owner-controlled stop remain available.
Re-entry receives the same original; it does not reset authorization. Only a
paused inquiry may `renew WORK --reason ... --evidence NEW_BASIS`; stale
`accept` calls and elapsed waiting do not reactivate work. Ended/answered work
needs a new accepted purpose before further investment. An unavailable authority
refuses new commands with an operational nonresult while original file/job
receiving remains available.

Record a consequential owner disposition through that operation when you adopt
it; a separate research note alone does not change investment or enter the
inquiry's shared decision history. Supply the relevant detailed rationale with
`--evidence` when it belongs in the later handoff. `dispose` and `renew` retain
the selected file versions in the Program before committing their decision;
the working files may subsequently change or be removed. A failed file copy
does not commit the disposition or renewed authority. Retained versions survive
an uncertain commit acknowledgement and remain subject to the existing binding
check. This owns only explicitly selected decision evidence, not all research
files or conversation history. Older decisions keep their original references;
recover an unavailable historical version explicitly without rewriting it or
substituting a later draft. The inquiry importer retains
selected UTF-8 text/JSON as cited evidence records; binary evidence retains its
selected binding with an explicit content omission. Select a readable summary
when a large artifact's interpretation is needed in another task. Arbitrary
owner files and native conversations are not imported. Answering one finite
question does not exclude a phase, end the whole candidate family or complete
the Search; the owner chooses those distinct decisions. A delivery alone makes
none of them automatically.

Ended/answered dispositions cannot become paused, including a delayed pause
after closure. Repeated closure and terminal-to-terminal annotations keep
investment inactive. During an authority outage, a cold Host can resume an
existing receiving context with its original binding, caller root and native
context/grants. New calculations and commands still check authority at their
owner. An unstarted role cannot enter offline: an earlier role's completed
delivery is retained, and subsequent receiving reuses it when control returns.
Readable authority with an unknown work or workspace remains a refusal.

The machine checks original input bindings, selected entry/workspace and current
authority. It does not decide physical equivalence or prove that arbitrary code
inside an admitted command stays scientifically useful. Commands admitted before
withdrawal may finish; their existing limits remain. Worker calculation admission
and C submission have explicit start boundaries, not retroactive cancellation.
The control database's request/acceptance/entry times describe owner transitions;
`entered_at` is dispatch association time, not observed inference or compute
start. Measure those separately from the original Host/C records.

For adoption, the original consumption owner selects useful new work, qualifies
all exposed controller/tool/direct-execution routes, then records actual
delivery-to-decision-to-entry delay and human involvement. Pending responsibility
belongs to that owner, not another user-confirmation loop. Existing frozen
research is not hot-edited, restarted or rerun for this acceptance. The
[implementation report](reports/fullchain-external-investment-2026-11-03.txt)
separates control tests and historical-record replay from actual adoption.

##### Deploying the next controlled inquiry

The selected deployment is a trusted owner invoking Program directly, followed
by Host and the existing restricted DSH role. The owner may prepare inputs,
accept/withdraw investment and choose runtime settings. The researcher has only
the role's declared tools and confined calculation/command environment. Do not
put an additional shell-capable researcher around Host, or classify such a
researcher as the trusted owner merely to include an existing deployment.
Shell/network access plus task instructions is not this boundary.

Use a frozen source with its built DSH bundle and qualified scientific runtime.
Keep the control directory, allocation, runtime configuration,
credentials and any owner recovery code outside researcher-writable paths and
read/runtime grants. Prepared scientific inputs use their existing selected
resource grants and original bindings. For remote commands, qualify the proxy
and selected remote owner together; no direct transport credentials or alternative submission tool
may be exposed to the researcher. The owner-side database is not copied remotely.
Generic shell, filesystem and delegation tools remain disabled by the existing
DSH profile; registered tools outside its declared roster cause profile drift.
Role-specific literature, calculation and method tools retain their existing
availability. A new outer host/tool or remote route needs its own qualification.

After `request`, owner review and `accept` above, enter an existing persistent
terminal (or create one with `tmux new-session -s "$session_name"`) on the trusted
side, select the frozen source/environment and run:

```sh
cd "$source_dir"
source .autotqft/env.local
export PYTHONPATH=prototype
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.research_investment \
  --root "$control_dir" dispatch "$request_id" --time-allocation "$allocation_file"
```

The allocation file is the owner's existing JSON admission window, not a new
default budget. Omit the flag when no window was selected. Numerical episodes
also need the original `--runtime` and optional `--comparison-runtime`. Host
follows the original role's reviews and selected completions; no outer model is
needed to poll it. A one-shot caller using `--once` must arrange its own re-entry.
After a stopped caller, repeat `dispatch` with the same request and runtime;
omit the allocation flag to inherit its saved value. Original Host locking,
context and C identity prevent parallel entry and duplicate receiving. A delivered
proposer/feedback decision returns to the consumption owner. It does not start
the next scientific question. Submit a new request for an independent successor.

Save `inspect` output for the original request on the trusted side after its
entry is associated. It records `entry.task`, `entry.program`, `original_root`,
work and owner decision times. This is recovery context, never a grant to copy
into a new root. Withdraw with `dispose WORK paused|ended|answered` and original
evidence, then use the same dispatch to receive any original result. Only paused
work can renew with a new owner-received basis; elapsed waiting is insufficient.
For provider/account repair, retain the configured owner recovery mechanism.
Add `--retry-inference` only after inspecting the stopped original; do not put it
in an unconditional restart loop.

When the authority database itself is unavailable, the Program CLI cannot read
its request/decision records. Use the existing Host receiving API against the
saved original, never create a replacement Program or grant. For a retained
lattice-proposal entry, this owner-side example uses the saved inspect output:

```python
import json
from pathlib import Path
from autotqft.realization import research_host, study_handoff

selection = json.loads(Path("original-selection.json").read_bytes())
entry = selection["entry"]
if entry["program"] != "lattice-proposal":
    raise ValueError("Select the original lattice-proposal entry.")
research_host.checked_file(entry["source"])
task, original = Path(entry["task"]), Path(selection["original_root"])
if not (original / "investment.json").is_file():
    raise ValueError("The original retained investment binding is required.")
_, result = research_host.Host().receive(
    "lattice-proposal", task, original,
    lambda run: study_handoff.read_lattice_decision(run, checkpoint=True, task=task),
)
print(json.dumps(result, ensure_ascii=False, indent=2))
```

For a retained numerical episode, use `Host(original_runtime,
comparison_runtime=original_comparison_runtime).episode(original_root)` with
the same retained binding. Both paths inherit their original allocation. Only
an existing receiving context can resume during an outage; new calculations,
commands and unstarted roles stay refused. An exhausted inference allowance
still requires explicit owner-selected `retry_inference=True`. If a needed
original file or runtime is also unavailable, restore it; a new root cannot
substitute for that evidence. Once authority returns, dispatch the same request.

For actual adoption, retain the original request/material delivery time, owner
decision time, Program association time, actual Host/C start and any human
intervention. Use those distinct events to measure delays; `entered_at` alone
is not compute start. The
[deployment report](reports/fullchain-controlled-deployment-2026-11-04.txt)
records the qualified entry and its limits. Existing unrestricted outer sessions
are unchanged. The original consumption owner selects the useful new inquiry;
numerical scientific co-review and useful adoption remain separate from runtime
controls and merge.

#### Original inquiry owner receiving

Select a receiver on the existing protected Program before entering new work.
Both `Program.dispatch(...)` and the trusted dispatch CLI publish substantive
original returns through this shared boundary. Construction/check products,
category-bound episode feedback and ordinary physical comparison returns use
the same path. Internal role transitions and quiet pending work do not notify
the outer owner. The caller still follows original jobs through the existing
Host. Publication does not require native session-storage access. Notification
is an external-host responsibility; it does not observe remote jobs again.

```sh
# Explicit human receiving:
python -m autotqft.realization.research_investment --root "$control_dir" \
  configure-receiving --human
# Alternatively, select a local JSON argv file for the existing owner host:
python -m autotqft.realization.research_investment --root "$control_dir" \
  configure-receiving --command-json "$receiver_argv_file"
python -m autotqft.realization.research_investment --root "$control_dir" returns
python -m autotqft.realization.research_investment --root "$control_dir" \
  received "$request_id" --token "$return_token"
```

The command file contains a nonempty JSON array of executable/argument strings.
Program appends one attention-text argument; no shell interprets it. A locally
selected native CLI supporting `queue` can use
`["codex", "queue", "--thread", "original-thread-id", "--message"]`.
Use the existing owner's configured executable/account environment. Do not add
`--resume` or launch a second owner: the selected native host owns idle/active
turn handling. Its successful queue command establishes only notification, not
reading the scientific evidence. A stopped host still needs its existing
process/account recovery; a queued message does not establish live receiving.
Qualification is specific to the installed native host and must be repeated if
its supported queue semantics change.

The external receiving adapter only sends through the selected notification
command; it does not inspect, delete or rewrite queued messages. In the qualified
native host, editing a queued message preserves its ID, while deletion accepts
only that ID. A separate content check cannot make automatic deletion safe
against a concurrent edit. The adapter therefore leaves queued inputs intact.

Each new notice directs the owner to first read current pending returns. If its
request has no pending return, end the notice's receiving action without another
evidence audit, acknowledgement or repeated disposition. If a current return
supersedes the notice, receive that current return instead. Any separately
outstanding investment decision remains with the owner; acknowledgement is not
that decision. This does not change research work, allocations or accounts.

A notice queued before acknowledgement can still start another native turn.
This correction supplies a short stale-notice path; it does not establish zero
extra turns or a measured reduction in real-agent review time. Earlier queued
notice text is not rewritten. Safely cancelling obsolete queued inputs would
require a supported native operation that checks the current input and removes
it atomically. The adapter does not modify the external package or its internal
database to supply that missing operation.

The pending view exposes the original return and its token. Read the referenced
scientific or operational originals, then acknowledge that exact current token.
An alias associated with the same original does not create a second obligation.
Superseded returns remain historical; an old token cannot acknowledge a new
return. Acknowledgement does not dispose or renew investment. The owner still
records its scientific decision through Program and separately enters any newly
accepted inquiry. Withdrawn investment preserves original receiving.
After an explicit Search reselection, another identical failure has a new token
in both Search and Program. Without reselection, cold reads of the acknowledged
result remain coalesced. Quiet progress followed by the same failure also creates
a new return, including for a Program without Search; quiet observations do not
notify, and consecutive quiet polls do not grow the notification history.

`returned_at` records the caller-return publication, not remote compute
completion. `attempted_at`, `notified_at` and `received_at` distinguish notification
attempt, successful command and explicit owner acknowledgement. Original Host/C
records remain the completion clock; Program decision/entry records remain
separate. Native turn completion is not acknowledgement. Human receiving leaves
an explicit pending obligation without pretending an unattended decision occurred.

The command selection is retained with each return; reconfiguration affects
future returns and does not silently redirect a pending original. A failed or
interrupted notification retains the product and visible pending state. The
attempt is committed before invoking the command. Ordinary re-entry does not
blindly repeat an uncertain notification or scientific calculation. Inspect the
original native queue/context before explicitly using `notify-returns --retry`.
`notify-returns` without `--retry` sends only previously unattempted notifications.
Neither command performs inference itself or grants new scientific work.

Ordinary `dispatch` and `returned` calls only publish. An explicitly trusted,
unconfined caller may call `notify_returns()` separately or select
`notify_owner=True` on dispatch. Do not enable that option inside a research
sandbox or grant native account/session storage to make it work. The existing
external native adapter can drain one selected Program without model polling:

```sh
python integrations/codex/inference_wait.py \
  --upstream "$AUTOTQFT_INFERENCE_BASE_URL" \
  --receiving-root "$control_dir" \
  --receiving-command-json "$receiver_argv_file" \
  -- codex resume "$original_thread_id"
```

Keep the operator-selected command file, executable and any script operands
outside the research workspace's writable grants. The adapter reads the argv
once before starting the native host and only executes matching retained
receivers. Changing Program data cannot select another external command or
destination. A mismatch remains visible without an execution attempt.
Command pinning alone is not database confinement. The native adapter opens no
Program database externally: its persistent file-confined child performs all
Program reads and updates, while the parent only invokes the fixed command.
The child reuses `autotqft.execution.files.FileGrants`, also used by the file
owner, with no execution pool or job submission. The documented script launch
requires only the configured `prototype` package path, including from another
working directory with absolute source/package paths. It requires the qualified
local file backend (macOS sandbox or Linux bubblewrap), the selected Python environment and trusted source outside
the writable Program root. A missing backend remains unavailable; it never
falls back to unrestricted database access. Root/database replacement or a
database alias is refused. Filesystem confinement covers substitutions after
identity checks, SQLite sidecars, and writes after the notification command.
Restoring the original restores access; an attempted notification without a
retained receipt remains uncertain and is not automatically sent again.
Direct `notify_returns(...)` remains an explicitly trusted operator API; its
`expected_command` argument alone does not make mutable paths safe to access
with broader filesystem authority.
The optional native drain checks only this Program once per second, stops with
the host, and preserves uncertain attempts. Its control-pipe reader runs while
idle and during notification; EOF terminates the helper even after parent-only
SIGKILL. Its confinement launcher no longer detaches from the owner's process
group; backend namespace isolation remains unchanged. An in-flight attempt whose
acknowledgement is lost remains uncertain.
A selected, non-completed Search position and its Program return commit together.
Notification requires their matching durable position;
availability of a process lock alone is insufficient. The notifier treats
request identifiers as data, never paths, and opens its lock relative to the
selected Program without following directory or lock-file symlinks.
It neither scans peers nor drives scientific decisions or review timers.

Program serializes each original Host observation through this publication;
another caller receives `host_active` while it is in progress. Explicit adoption
through `returned` uses that same original lock and the saved-observation checks
below; lock acquisition alone does not establish observation freshness. Different originals may
still proceed concurrently. Before publication, Program retains the observed
return in `return-receiving/<original>/return.json`: a small operational receipt
with evidence locators, not a second scientific workspace. Publication commits
the receipt ID, selected Search position and optional notification record in one
transaction. A retained unpublished receipt takes precedence over Host entry:
`run`/`advance` republishes it when storage recovers, without calling Host, even
when it is a failure with no product. A committed receipt cannot consume a later
explicit retry, including after a lost caller reply. If the original was first
selected into Search after that receipt was published, the new entry has not yet
received it. `Search.record` / `Program.returned` and original re-entry through
`run` / `advance` / `dispatch` first commit this selected receiving without
entering Host or launching a Worker. A failed receiving write retries the same
receipt. This distinction uses the entry's existing outcome: it is empty for
first receiving and retained across an explicit retry selection.

First receiving shares the token of an existing matching Program notice and
preserves its sent, acknowledged or uncertain state. It does not send that notice
again. The Search review still needs its separate owner decision; acknowledging
a Program notice does not select further work. If receiving was configured only
after the original return and no notification record exists, explicit first
adoption creates that record with the selected command. Without notification
configuration, the result is received into Search alone. A completed Search stays
closed, and quiet progress remains quiet. Host's scientific context
and original results remain authoritative for actual research re-entry.
The returned `owner_receiving_error` describes publication or notification failure
separately from the retained scientific outcome; `advance` retains these diagnostics by
original in `owner_receiving_errors` while progressing other selected entries.
Repeated cold receiving does not reopen
an acknowledged Search return merely because a successful launch code is absent.
For an unstarted original, the return contains its work disposition and decision
evidence. Mutable related-request and alias-association context remains available
through `inspect`; it is not a new return and cannot reopen a completed Search.
A completed Search keeps its final position even if a later Program observation
changes, such as an `ended` to `answered` annotation or an unavailable original
artifact. Those later returns remain visible, notifiable and acknowledgeable
through Program `returns` / `received`, without a new Search decision. Active,
waiting and paused Searches continue to receive selected observations normally.

Adopt the shared caller at a safe boundary; do not hot-edit frozen research.
The trusted Python caller may use `Program.returned(request, saved_outcome)` to
receive a saved original. Original/owner bindings are checked before any receipt
replacement or pending publication. A matching current observation reuses its
receipt, preserving publication and acknowledgement; it cannot consume a newly
selected Search retry. A delayed different observation is refused without
changing the current receipt, Search position or notification. `dispatch` returns
`owner_receiving_receipt` with the observation ID; a contended dispatch returns
`None` because it made no original observation, and adopting that busy reply does
nothing. Legacy unstamped values may be adopted initially or when they match the
current observation; a changed legacy value needs the explicit check below.

For a genuinely new external observation or deliberate recovery of an older
product, capture `checked = program.return_receipt(request)` **before** observing
or reviewing that original. Then call
`program.returned(request, outcome, expected_receipt=checked)`.
`Search.record` accepts the same keyword. If another observation arrived during
that work, receiving refuses the replacement: re-read the original and decide
again. `None` means no prior receipt was observed and also participates in this
check. This permits recovery of a valid old product and publication of genuinely
new failures or pending progress; no status is permanently preferred. It grants
no new calculation, renewal or successor. Do not mechanically read the latest
ID only to force an unchecked saved value through this boundary, invent a result,
or treat an intermediate role report as a whole-inquiry return.

The same operations are available to an external caller whose scientific source
must remain frozen. Run the maintained receiver in a separate process with its
own `PYTHONPATH`; the scientific process keeps its original source and runtime:

```sh
# Before the selected original observation:
PYTHONPATH="$receiving_source/prototype" "$receiving_python" -B -m \
  autotqft.realization.research_investment --root "$control_dir" \
  return-receipt "$request_id" > "$observation_file"

# After the original caller has saved its actual whole-inquiry return:
PYTHONPATH="$receiving_source/prototype" "$receiving_python" -B -m \
  autotqft.realization.research_investment --root "$control_dir" \
  returned "$request_id" --outcome "$outcome_file" --observation "$observation_file"
```

The observation file contains the canonical `original_request` and current
`receipt` (possibly `null`); another original's capture cannot authorize this
replacement. Both commands print the current receipt view. That view is not an
owner acknowledgement, notification receipt or scientific completion verdict.
In particular, adopting a contended reply with no observation publishes nothing.
These commands enter neither Host nor a Worker and do not renew withdrawn work.
They use the existing Program return records, not a separate receiving database.

After a lost publication reply, `returned` without `--observation` can receive
the same saved outcome again under the Python API's matching-observation rules;
a different current outcome is refused. Do not recapture the current receipt
just to retry a stale result. Publication is silent by default. The existing
external notifier can deliver the pending notice, or a trusted external caller
may explicitly use `--notify-owner`. The research role cannot select that
command. Configuring a receiver alone does not add publication to a frozen
caller: its actual invocation/return boundary must use these operations and be
qualified before automatic receiving is claimed.

This entry separates Program's own top-level `owner_receiving_error` and
`owner_receiving_receipt` before retention. The saved caller value remains unchanged;
nested evidence and other outcome fields retain their meaning. Identity comparison uses the same
separation for earlier saved observations, preserving their acknowledgement and
uncertain notification attempt rather than creating a new token. Sending that
uncertain notice again still requires explicit `notify-returns --retry`.
An old caller does not acquire this integration merely because its Program has
been configured. Preserve its job/context/allocation identities and qualify the
actual owner command on the selected source. Unconfigured programs retain their
existing behavior. This API/state is outside scientific-role grants.

The [qualification report](reports/fullchain-owner-receiving-2026-11-07.txt)
separates composed controls, native queue controls and actual scientific adoption.
It does not infer scientific yield from successful notification or test counts.

#### Continuing-search receiving

For an explicitly continuing assignment, the trusted consumption owner can add
`research_search.Search` to its existing Program. It stores its position in the
same protected database; do not expose either API, state or CLI to research
roles. Existing programs are not automatically adopted. Configure the scientific
objective, owner, account/runtime and resource choices locally; the receiving
semantics do not depend on a particular model or deployment.

```python
from autotqft.realization.research_search import Search

search = Search.create(program)  # Once; use Search(program) on restart.
owner_prompt = research_scope.read(owner_input.root).prompt(search=search)
# Supply this assembly to the existing owner launch/resume entry. Reassemble
# on re-entry so the original objective and current position are both present.
position = search.status()
# request_id is an original already accepted using Program.accept(...).
position = search.advance(host_for, decision={
    "revision": position["revision"],
    "requests": [request_id],
    "reason": "Investigate the accepted mechanism's unresolved finite premise.",
})
```

The prompt includes the original selected task and a compact current Search
position: status, disposition, revision, decision reason, review time, ready
requests and pending return tokens/statuses. It does not inline completed-entry
history, scientific reports, peer progress or catalogue contents. Read relevant
original evidence when making a decision, and reread the position before
committing it. This snapshot is context, not a second current-state store.
The equivalent CLI is `python -m autotqft.realization.research_scope prompt
--task "$owner_input_dir" --search-root "$control_dir"`; the Search must already
exist. Omitting `--search-root` preserves ordinary task preparation.

Completing an inquiry, or receiving all current inquiries, does not by itself
finish a continuing assignment. The owner decides whether useful work remains
within its delegation, or whether to wait, pause or explicitly complete the
Search, recording the scope and reason. A successor, parameter scan or larger
system is never mandatory. Temporary original-only recovery preserves the
scientific objective but grants no new work. Explicit pauses, completed Searches,
allocation limits and withdrawn investment remain binding. This prompt assembly
does not restart an exited owner; the existing launcher owns operational re-entry.

`host_for(request_id)` supplies the existing trusted Host configuration for that
original. `advance` commits the decision before entering Program/Host and runs
the explicitly selected entries; `follow=False` returns at the existing caller's
next receiving boundary. `run(request_id, host, follow=...)` permits independent
selected entries to progress concurrently without adding a scheduler. There is
no fixed branch count, new resource reservation or additional numerical method
approval. Root/model/job completion remains with its existing owner.

An inquiry return yields `search_decision_required` with original `returns` and
their exact tokens. The consumption owner reads the scientific originals, may
dispose of the old inquiry through Program, and accepts any new scope there.
It then supplies those received tokens and the accepted successor requests to
`advance`. Selection alone is not execution: `dispatch_intent_at` records the
committed handoff to dispatch; the original Host/C receipts establish actual
inference and computation. After a lost reply or receiving publication, reopen
`Search(program)` and call `advance(host_for)` without another decision. The
existing selected original is recovered; neither acceptance nor clocks reset.
After an explicit interruption or other nonautomatic return, acknowledge its
token and select that same original again to receive it. A retained product's
`delivery_available` does not mean its interrupted invocation, or the entire
numerical episode, has been received. Program/Host reads the original product
before launching another attempt. Selecting an existing entry remains possible
after its investment is paused, ended or answered; this does not reactivate
investment or authorize new calculations. A new Search selection still requires
an accepted Program inquiry. Retry exhaustion and time-allocation renewal remain
with the original caller and are not reset by this selection.
The revision serializes owner decisions and each received token identifies an
exact return. Unrelated background results remain pending without invalidating
an independent selection. Do not replay an old decision with a new revision to
bypass a conflicting owner choice or acknowledge a changed return.

The trusted CLI exposes the same steps:

```sh
python -m autotqft.realization.research_search --root "$control_dir" create
python -m autotqft.realization.research_search --root "$control_dir" status
python -m autotqft.realization.research_search --root "$control_dir" decide \
  --revision "$received_revision" --request "$accepted_request" \
  --reason "$selection_reason"
python -m autotqft.realization.research_search --root "$control_dir" run \
  "$accepted_request" --once
```

For numerical entries supply the existing `--runtime`, `--comparison-runtime`
and explicit `--time-allocation` when appropriate. Omitting the request from
`run` advances the persisted selected entries. The Python entry forwards explicit
Program dispatch options unchanged; it does not invent retry or deadline renewal.

The owner can explicitly select `waiting` with a finite future `review_at`, or
`paused`. This defers new search entries without withdrawing already admitted
inquiries or cancelling jobs. Use Program disposition for the latter authority
decision and the original scientific owner for job control. A dispatch intent
committed before a search pause remains recoverable; a queued successor cannot
start after that pause. Wait expiry returns responsibility to the owner and is
not permission to run. Unknown/unavailable owners leave the decision durable;
unrelated already selected work can still progress while another return is due.

Only an explicit `complete` decision ends the search, after selected returns are
received and each entry has a complete Worker delivery (`delivered`), complete
episode feedback (`feedback_ready`), or an explicit unstarted inquiry closure
(`ended`/`answered`) received from Program. A paused, unstarted inquiry is not
complete. After ending or renewing it in Program, select the same entry again
to receive that changed disposition or execute the renewed original; an old
pause token cannot stand in for the new return. Explicitly ending unstarted
work permits closure without forcing a scientific calculation.
`original_root` is a reservation, not proof that a role started. If expiry or
startup failure left only preparation, Program supplies its explicit terminal
selection and Host receives closure under the existing original lock. Worker
context and all episode roles, direct deliveries and aggregate reports are checked;
an unstarted next role cannot erase earlier work. A paused inquiry still needs
an owner decision, and a retained context or product keeps its original receiving
path. This neither renews investment nor discards retry/allocation history.
Candidate failure, `stop`, delivery,
allocation expiry and an operator model's final answer never imply completion.
An expired result retains its original episode and retry context. The lifecycle
does not select new science or prove search yield. Native owner attention, when
selected, uses the shared [Program receiving boundary](#original-inquiry-owner-receiving)
after Search has recorded the returned position; Search does not own native turns.
The owner must consume pending decisions and execute useful selections; integration
qualification needs actual follow-through, not just an active client or written
suggestion. Adopt at a new accepted boundary without editing frozen studies.

#### Research time allocation

Select `research_host --time-allocation <operator-allocation.json>` or
`Host(..., time_allocation=allocation)` to bound admission of additional work.
Use finite nonnegative Unix timestamps, with strictly increasing deadlines:

```json
{"started_at": 2000000000, "deadline": 2000003600, "previous_deadlines": []}
```

These illustrative timestamps are not a recommended duration. Choose the window
from the next useful investigation and its solve-plus-measurement cost. Keep it
in operator configuration, separate from runtime/site grants and scientific
inputs. The host derives each role's `time_allocation` grant from this single
selection. Direct ordinary-file callers can select the same grant. Related
roles and commands share the absolute deadline; it is not multiplied by
parallelism or reset by a new invocation/output directory. No selection leaves
existing behavior unchanged. This window measures elapsed calendar time;
queue/access waiting remains distinguishable from observed computation cost.

The original caller/episode retains `time-allocation.json`. Recovery inherits
it when no new selection is supplied. `--continue-research` carries it, the
original question and blind history into the new routing output. To extend the
example, retain `started_at`, append `2000003600` to `previous_deadlines`, and
choose a later `deadline`. Supply that new selection explicitly. Dropping the
allocation, changing its start or discarding earlier deadlines is not renewal.
Invocation grants and scientific originals stay immutable; the current caller
binding records the authorized extension. Resume one controller for the original
work; this interface does not coordinate competing controllers across outputs.

At expiry the caller returns `research_allocation_expired`; `research_run`
returns `allocation_expired` for a genuinely new command. Original commands can
still be inspected or re-entered unchanged. Reading/writing evidence, final
delivery and authorized stopping remain available. An existing ordinary-file
role may resume to receive its jobs and report available evidence, with new
commands refused. Its unresolved return does not automatically launch more
inference after expiry. New comparison and proposer invocations also need an
allocation; an already committed report/decision remains readable without one.

An admitted role invocation or command may finish after the deadline. Queued
jobs retain their original identity and native limits. This is an admission
boundary, not a hard route-lifetime cutoff or a command cancellation timer.
Use scientific checkpoints and the existing stop interface for an accepted job
that no longer merits completion; numerical accuracy and physical conclusions
are not changed by time expiry. The command backend does not choose investments.

If input validation reaches the deadline before a new episode is created, the
caller retains a `research_allocation_expired` result with its selected decision,
question and blind history. Explicit renewal uses `--continue-research` because
there is no new episode to recover. Direct `Host.prepare` callers receive
`AdmissionExpired`, a `ValueError` subtype, for this specific refusal. Actual
input or retention errors remain failures even when the allocation also expires;
they must not be recast as safe admission deferrals.

For an unfinished episode use `--continue-episode` with the explicit extension.
Expiry retains the episode and stage in the caller result, including when an
invocation returns pending or a provider retry is waiting. `--continue-research`
refuses that unfinished episode; renewal does not create a replacement workspace.
A same-stage admission refusal performs no inference and retains its failure
count, first failure time and retry deadline, even when that retry is already due.
Renewing time does not renew exhausted inference retries. A successful delivery
or transition to another stage keeps its existing retry semantics.

For a completed routing boundary use `--continue-research`. If expiry interrupts
a multi-check/feedback round, receive the retained stage using its saved task,
original host and `Host.receive` before routing the resulting decision. This
partial-round recovery currently requires explicit operator receiving rather
than one-command CLI renewal. The CLI refuses to restart it as a fresh inquiry;
completed checks must not be silently repeated. Inspect retained request/result
records for the completed and remaining stages. A prepared check or feedback
stage retains its allocation even when expiry refuses its first invocation.
Receiving that saved stage without a new selection inherits the original
deadline; it requires explicit renewal to admit work. This persistence creates
only a caller container, not an invocation. Existing deliveries remain readable
after expiry, and normal one-shot launches still use fresh invocation roots.

Qualify the changed controller and remote file owner together before adoption;
an older owner may not accept the admission argument. Use synchronized host
clocks. Adopt through an explicit handoff preserving original jobs, workspaces,
question and evidence. Do not rewrite active frozen runtime files. Actual-agent
adoption and measured search benefit require separate evidence; synthetic
admission/recovery controls do not establish improved scientific throughput.

The ordinary file host exposes `research_usage` (directly, `Files.usage()`) to
observe retained jobs in its workspace. It reports declared threads times
observed running duration as CPU-slot seconds. Local executor CPU observations
retain their stated accounting scope. Native PBS `cput` is exposed separately as
`scheduler_cpu_seconds`: the tested site's session accounting can omit a confined
payload, so whole-command `measured_cpu_seconds` remains unknown until that
coverage is qualified under #246. Preserve the raw report without treating even
a nonzero value as complete payload usage or calibrating cost from it. A complete
slot-time observation does not qualify payload CPU or RSS coverage.
When a command has exited but PBS accounting is still nonterminal, valid retained
command timestamps supply its completed duration at one-second resolution.
Without those timestamps, the observed scheduler walltime remains partial even
when an exit receipt exists. Terminal PBS accounting can supply the final native
running duration. Requested walltime, queue delay and access waits are
not consumed computation. Running or missing observations make the total
partial; a retired/unavailable execution root is not zero cost. Repeated reads
replace observations for the same execution-root/job identity, never add another
charge. Retain the small observation before retiring job records if it is needed
for later calibration. This tool sets no quota, makes no scientific decision,
and is not a dependency of a scientific report or lightweight postprocessing.
PBS inventory and original records come from the execution owner, with workspace
authorization at the file host. A stale local mount cannot remove jobs from the
denominator. Unattributable requests make the inventory explicitly incomplete;
inventory failure makes usage unavailable. Per-job read errors preserve healthy
observations and known costs, and malformed native replies retain their exit
status and diagnostic. Consult the [PBS observation boundary](../prototype/autotqft/execution/PBS.md#scientific-callers-and-host-access)
before recovering an original command after an observation failure.
Initial allocation and explicit extension remain caller choices. Calibrate them
against scientific progress and actual costs across both testsets before
claiming a general high-throughput default; no CPU-hour default is introduced.

After inspecting an exhausted inference allowance and resolving the cause,
`--continue-episode ... --retry-inference` explicitly renews that allowance.
It does not bypass a pending wait. This policy belongs to the project file-host
caller; it does not change an external Codex native goal's lifecycle or qualify
automatic recovery of a stalled native goal (issue #233).
The predecessor `research_loop` CLI now only inspects retained steps and
continues comparison/feedback after a whole frozen numerical result. It cannot
prepare or launch new Study research. Original records retain their declared
support and readers; no physical condition is dropped to enter an older format.

### Independent numerical session

New studies use the ordinary-file numerical research host described above and
[the independent numerical package](../prototype/autotqft/numerical/README.md).
The old `numerical_program` preparation CLI and initial/follow-up Study writers
are retired. The operator no longer advertises or dispatches those transitions.
Neither a new role nor a new protocol is required by the scientific operations.

### Optional finite MPS method

Use the independent numerical package's native MPS operations and method notes.
Existing original MPS archives remain evidence at their recorded conventions;
recovery does not recalculate or improve them.

### Bounded low-energy numerical producer

New ED work uses the independent Hamiltonian/vector operations. The old
`numerical_program execute` and `execute-measurement` commands remain solely to
finish already bound C stages. They execute the submitted immutable request,
without starting an agent or choosing research. Original-format regression
fixtures are qualification code, not an alternate production entry.

### Preview a numerical allocation

For new work, query the selected physical operation's requirements and use the
[execution package](../prototype/autotqft/execution/README.md) for command
occupation. Original Study connection receipts retain their explicit limits;
recovery must not reinterpret estimates as deadlines or scientific decisions.

### Persistent numerical execution

Recover an explicitly selected original checkpoint with its original task and,
when uncollected jobs remain, its original execution receipt:

```sh
AUTOTQFT_NUMERICAL_EXECUTION="$AUTOTQFT_ORIGINAL_EXECUTION_RECEIPT" \
node integrations/dsh/packages/bundle/lib/launch.js \
  --program numerical-study \
  --numerical-task "$AUTOTQFT_ORIGINAL_NUMERICAL_TASK" \
  --numerical-context "$AUTOTQFT_ORIGINAL_NUMERICAL_RUN" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/numerical-recovery-01" \
  --route <locally-configured-route> --keep-home
```

Without the original context, launcher and Worker refuse before creating a
new Study. The scoped recovery role can read original evidence, inspect/review
jobs, retry their admission by job identity, collect terminal results, analyze
or pause. It cannot create new experiments, solve, measure or request new C jobs.
Completed archived collections remain independent of retired producers; pending
jobs retain their original executor. Do not remove either kind of original
scientific evidence during this handover. Recovery neither supplies a scheduler
nor automatically converts historical files into a successor wrapper.

For intentional new measurements of retained states, select the original files
and their physical conventions for ordinary numerical research. Missing arrays
or unknown scope remain explicit; no solver is rerun just to reopen evidence.

### Frozen target comparison and proposer feedback

Prepare a fresh comparison task only after numerical `analysis.json` freezes.
For a supplied physical target, the proposal already binds the original file.
Omit `--category-root` in the comparison command and use
`prediction="inputs/target.json"` without a qualification branch. An optional
`--target` checks the original file against the proposal. The example below
uses a retained category and a complete numerical run. The preparer reopens their bindings, checks the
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

The retained episode consumer does not create numerical work:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.research_loop inspect \
  --step "$AUTOTQFT_ORIGINAL_STEP"

"$AUTOTQFT_PYTHON" -B -m autotqft.realization.research_loop continue-step \
  --step "$AUTOTQFT_ORIGINAL_STEP" \
  --numerical-run "$AUTOTQFT_COMPLETED_NUMERICAL_RUN" \
  --output "$AUTOTQFT_WORK/retained-feedback-01"
```

`continue-step` requires a whole frozen numerical result matching the original
prepared inputs. It reuses completed comparison/feedback or launches only their
missing roles. An unfinished computation stays with its original recovery
entry; this command cannot resubmit it. Source bytes and job identities remain
unchanged. Further science uses the ordinary-file research host and a selected
physical question. The old `run_loop`/`run_cohort` fresh-study drivers are not
public entries; their producing semantics remain only in original-evidence
regression fixtures. Historical reports can still use `research_report` to
read completed records without rebuilding their producing invocation.

`research_loop preflight` checks the current lattice/check/comparison roles and
local capability, not credentials, credits, numerical qualification or network
access. Optional capabilities are required only when the selected task needs
them. For numerical work use the numerical package and ordinary-file host's
actual environment and execution observations.

## Heavy computations

A route is known-long when prior runs reached long wall time, it enters an
opaque or unbounded algebra stage, or it covers a large exact denominator.
Roughly thirty minutes is an escalation reference, not a timeout. Inspect prior
logs and the transitive backend before launch; a renamed wrapper does not make
the same heavy stage new or cheap.

### Direct theory research execution

For an authorized external researcher, qualify the environment at the actual
command boundary, not only in the parent agent terminal. Keep the selected
interpreter, package path where needed, exact-runtime paths and thread settings
in one private shell environment file. Reuse it from the agent's existing local
launcher and mathematical commands; do not reconstruct these settings for each
experiment. Use absolute paths when changing working directories. An installed
package may need no `PYTHONPATH`. Do not export credentials into this file or
apply a controller's local paths to remote jobs.

For example, with `THEORY_ENV` naming that already-qualified local file:

```sh
. "$THEORY_ENV"
"$AUTOTQFT_PYTHON" -B path/to/selected_experiment.py
```

A detached child must source the same file **inside its command shell**; a
running tmux server need not inherit the caller's environment. Qualify a new
or changed setup with a bounded actual public mathematical call through that
child, including an adverse input, before expensive work. Missing packages or
paths are startup failures, not mathematical rejection. Do not reinstall,
requalify or hash-lock an unchanged environment for each probe. Preserve actual
experiment source and use independent output locations.

After the agent selects a bounded deterministic procedure, run its decided
stages in an ordinary program/loop. Short computations do not each need a
detached session and separate model turns for preparation, launch and readback.
New scientific choices, independent checks and unexpected failures remain
decision points; this is not a compulsory batch or research route. Known-long
work retains the existing durable execution and internal-progress rules.

Keep complete evidence in files. Return scope, result/nonresult, changed
diagnostics and precise artifact references first; read details when needed.
Avoid concatenating whole instructions, growing history and source into a
truncated tool result. Context recovery must restore current instructions,
decisions and accepted jobs without automatically dumping all prior material.
Use existing wait/control facilities for unchanged running work; distinguish
human-visible monitoring from a model invocation. Neither less output nor a
cached-token counter by itself proves improved scientific efficiency.

This is the native/direct theory caller's operating boundary, not a new
launcher, memory service or scheduler. It does not widen a confined host's
tools/grants or presume a DSH/Worker defect. Qualify those consumers separately
before changing a shared adapter. See #425/#426 for the original failures and
the still-required actual-research efficiency comparison.

### Remote execution handoff for theory research

An external theory researcher may call the mathematical tools directly and
use an authorized ordinary SSH/PBS route. A configured cluster profile does
not route its commands remotely. At startup or a receiving boundary, point
the researcher directly to the [PBS operating interface](../prototype/autotqft/execution/PBS.md#ordinary-use)
and the current **private** deployment handoff, not merely an old campaign
directory. Notify already-running sessions at an ordinary work-unit boundary;
do not interrupt or migrate their current computations to receive instructions.

Use the existing task/launch note, without adding a manifest, launcher or
registry. Supply the selected controller and profile locator, remote scientific
source/runtime and supported scope, writable experiment location, allocation
coordination and actual access grant. Keep credentials out of the handoff and
concrete site settings out of committed/public text. Reuse suitable qualified
source and environments; controller availability does not qualify every local
constructor on a remote runtime. A different source or host needs only the
affected qualification, not an automatic full setup replay for each job.

The theory researcher chooses local versus remote execution from the scientific
command, observed cost and available authorized resources. Follow PBS's
[physical-host and occupancy rules](../prototype/autotqft/execution/PBS.md#shared-host-observations-and-access)
and coordinate aggregate capacity across concurrent researchers. Name the
authorized alternative destinations, not only the first qualified host.
Use command-specific resource estimates for shared-host work; completion,
search, root encoding and uncertain memory do not by themselves require an
entire host. Any concrete isolation requirement is explicit and stays outside
mathematical input and acceptance predicates. Distinguish
the predicted job footprint from any larger scheduler reservation used for
site-specific admission isolation. Within a granted allocation, routine status
reads and result retrieval need no repeated approval unless the grant says
otherwise. A concrete resource/access blocker should be reported while useful
bounded research continues; remote execution is not a prerequisite for all work.

The operational chain is:

1. Select the useful command and qualified remote runtime; stage only necessary
   inputs/methods in a fresh output workspace. Set the actual remote paths,
   threads, memory and adequate PBS walltime explicitly. Do not inherit the
   controller machine's Julia/project paths or another role's solver settings.
2. Submit the foreground command once with `pbs.submit`. Retain its returned
   **job directory**, native job ID and scientific output location in the
   existing checkpoint. The scheduler owns computation independently of the
   inference/SSH connection; the submission host does not run the science.
3. Call `pbs.inspect` and `pbs.tail` on that same directory at a task-appropriate
   cadence. Check internal scientific progress and available compute-resource
   observations, not just scheduler liveness. After a lost reply or reconnect,
   inspect the original record and queue before considering resubmission.
   Unavailable observation is not a failed computation or mathematical rejection.
4. Separate command exit, scheduler release and scientific result. Transfer the
   selected outputs using ordinary file-transfer tools; for retained categories,
   use the qualified `autotqft.evidence.category reopen` reader on the original
   proof. Neither exit zero nor a log's success line proves category validity or
   novelty. Preserve necessary results/source before retiring disposable staging;
   do not duplicate a whole campaign or retain an idle allocation for its files.

These instructions do not grant a confined DSH host ordinary shell/network
access. Use that host's actually exposed tools and grants, or report its missing
capability to the shared-host owner; do not bypass confinement. See the
[host access boundary](../prototype/autotqft/execution/PBS.md#scientific-callers-and-host-access).
Conversely, an already-authorized external SSH/PBS researcher need not wait for
a different host's adapter. Mathematical tools and proof readers stay independent
of PBS/SSH/DSH. No new scheduler, remote fallback or recovery supervisor is added.

For receiving, distinguish instructions delivered, actually read, successful
read-only access, and actual submitted science with result readback. Do not claim
the latter from a documentation change or submit redundant test jobs for every
researcher. Use the next justified scientific command to assess real uptake.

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

For a native Codex research entry, the optional project-owned
[`inference_wait.py`](../integrations/codex/inference_wait.py) forwards inference
through its supported HTTP/SSE provider interface. Select the original inference
base URL explicitly; do not replace an existing gateway or account endpoint by
guessing a default:

```sh
python integrations/codex/inference_wait.py \
  --upstream "$AUTOTQFT_INFERENCE_BASE_URL" \
  -- codex -C "$AUTOTQFT_RESEARCH_WORKSPACE"
```

The wrapper owns a loopback forwarder for that native process. It uses a private
native TUI host, forwards request/response bytes without inspecting scientific
content, and never changes goal state, launches tools or resubmits calculations.
The default OpenAI entry uses a custom provider with native OpenAI authentication,
because the built-in provider cannot be overridden. Model selection and the
existing native login remain unchanged. An existing custom Responses provider
can be selected with `--provider`; its authentication configuration is retained.
The adapter selects that provider as well as its waiting endpoint. Supply the
provider selection through `--provider`, not a second native `model_provider`
command-line override; model, permissions and other native settings remain native.
Ordinary `codex app-server --stdio` and `codex exec` entries are also supported.
Do not supply conflicting native transport overrides or attach a remote host.

Before forwarding HTTP 500/502/503/504 or connection reset/refusal/timeout, this
entry waits 10, 20, 40, then 60 seconds on consecutive inference failures. A
successful HTTP inference response resets this wait; a longer `Retry-After`
remains binding. The forwarder makes exactly one upstream call per incoming
request. The native streaming retry loop remains the sole retry owner, with
five retries by default; its nested HTTP retries are disabled to avoid multiplying
that allowance. `--retries` configures the native allowance. `--delay`, `--max-delay`
and `--timeout` configure pacing and the upstream socket timeout (300 seconds
by default). Native cancellation ends a pending wait. The final failure is also
paced before native exhaustion handling; waiting is not a success disposition.
Diagnostics contain status, timing and failure counts, not credentials or bodies.

Other HTTP errors, including quota/authentication errors and HTTP 429s,
pass through without added waiting. Their native classification and retry policy
are unchanged. After response headers have been delivered, this adapter never
replays the stream; native streaming recovery and user controls remain native.
Compaction and other endpoints are forwarded without this retry policy. The
entry selects SSE and does not implement a second WebSocket client. It does not
watch an already running session or reactivate an already blocked goal. See the
[native and project-caller qualification](reports/host-inference-backoff-2026-10-14.md).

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
Progress lines use ordinary JSON: raw UTF-8 and escaped text have the same
meaning, without Unicode normalization or a canonical-byte requirement. The
reader still rejects duplicate keys, non-finite numbers and malformed event
fields; counters remain typed integers and authority flags must remain false.
Opaque messages are preserved on read and control characters escaped for display.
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

For exact braid-image and computational-capability checks, see the
[selected rules and input conventions](design/exact-braid-capability.md#calling-the-tools).
The optional `autotqft.search.braid_capability` CLI proposes witnesses;
`autotqft.verification.braid_capability` independently replays them. The
existing pinned Python requirements suffice. A `proved` local-density or
finite-image claim is not a category-universality verdict. The current generic
joint-control kernel also leaves reachability and register composition explicit.
`autotqft.verification.encoded_braid` derives those controls and checks a fixed
register criterion from N/F/R, rather than accepting compressed matrices. Its
positive status is `proved_conditional` when only the finite coordinate window
is supplied. `autotqft.verification.centre_braid` additionally checks original
compact centre data, using the configured Julia runtime for complete parent NF
and exact Python arithmetic for positive metrics, centre identities and
coordinate transport. Only this joined check can yield `proved` for its declared
encoding. Use an explicit finite-field prime/root and a fresh output file as
documented in the design. Missing data and unsupported criteria cannot yield a
universality verdict.

For ordinary complete `spec@v3` N/F/R, the paired commands are
`autotqft.search.category_braid` and `autotqft.verification.category_braid`.
Both use the configured Julia exact environment. Supply a request listing
`sectors` as `{"anyon": label, "total": label}` and an explicit positive
`max_conductor`. An optional complete `gram` dictionary supplies vertex metrics;
otherwise the identity is proposed and checked, never assumed. The proposer
prints a `certificate` field to pass to the verifier. See the
[complete-category interface](design/exact-braid-capability.md#ordinary-complete-category-input)
for commands and the exact scope of the global sufficient rules. A missing
metric or unsupported field remains unresolved, even for a named known UMTC.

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
