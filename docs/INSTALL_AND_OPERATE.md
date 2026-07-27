# Install and operate autoTQFT

**Audience:** contributors installing, migrating, testing, or running autoTQFT

**Status:** active runbook

**Purpose:** define the supported local layout, persistent environment,
installation checks, and the separation between blind production and external
validation

## Outcome and authority

A usable theory installation has:

1. a Git checkout containing only portable code, contracts, and committed
   scientific records;
2. a separate persistent data workspace;
3. a CPython 3.12 environment matching `requirements.txt`;
4. the Julia version and package graph pinned by
   `prototype/jl/Manifest.toml`; and
5. an explicit run profile that either excludes or admits external validation
   sources.

The mechanical owner of these environment claims is:

```bash
"$AUTOTQFT_PYTHON" scripts/check_environment.py PROFILE
```

where `PROFILE` is `core`, `theory`, `production`, `external`, or `formal`.
A green profile establishes only that its declared environment is available.
It does not establish database completeness, validate a scientific candidate,
or close any open roadmap obligation.

This runbook owns installation and ordinary operation. Versioned campaign
manifests own scientific scope and algorithm identity; `docs/ROADMAP.md` and
the task ledger own current ordering and completion state. The prose in this
runbook explains the intended workflow, while `scripts/check_environment.py`
mechanically enforces the profile facts listed below.

## Support boundary

The currently exercised theory environment is macOS on arm64. Linux is an
intended platform, but the present CI checks repository privacy and does not
yet exercise the Python/Julia scientific stack. Native Windows is untested.
Do not describe an unexercised platform as supported merely because package
installation succeeds.

The numerical-realization lane does not yet have a released installation
profile. Exact diagonalization and other numerical workloads declare their own
resource requirements; the theory-side memory-pressure policy does not apply
to them.

Required tools:

- Git;
- CPython 3.12.x; and
- Julia 1.12.6, matching the committed Julia manifest.

Optional tools:

- `lake`/`elan` for the Lean E4 lane;
- `msolve` for an untrusted proposal-engine experiment; and
- `gh` for GitHub publication workflow only.

Use an upstream-supported installer or a native package manager. Homebrew is
one valid macOS choice, not a repository requirement. The scientific runtime
does not depend on `gh`.

## Directory contract

The recommended project-level layout is:

```text
autoTQFT-project/
├── autoTQFT/       # Git checkout
└── autoTQFT-data/  # persistent work, caches, runs, and external sources
```

The repository has no root-level `data/` directory. AnyonWiki's own
`data/` subtree is part of that external source checkout; it is not an
autoTQFT repository path.

The checker requires:

- `AUTOTQFT_DATA` to be an existing directory outside the Git checkout; and
- `AUTOTQFT_WORK` to resolve exactly to `AUTOTQFT_DATA/work`.

This separation prevents generated results, large source captures, native
binaries, caches, and machine paths from entering Git accidentally. A Python
virtual environment may live in the ignored `.autotqft/venv` directory because
it is a disposable checkout-local tool environment, not scientific data.

## First installation

Run these commands from the repository root. Replace the clone step with the
equivalent operation if the checkout already exists.

### 1. Create the Python environment

```bash
python3.12 -m venv .autotqft/venv
.autotqft/venv/bin/python -m ensurepip --upgrade
.autotqft/venv/bin/python -m pip install --requirement requirements.txt
```

`requirements.txt` pins the complete Python runtime/test distribution set.
Changing one of those versions is an environment change that requires the
focused tests and scientific replay appropriate to the affected dependency.

### 2. Create the persistent core configuration

For a new installation:

```bash
if [ ! -e .autotqft/env.local ]; then
  cp .autotqft/env.local.example .autotqft/env.local
fi
. .autotqft/env.local
mkdir -p "$AUTOTQFT_DATA"
mkdir -p "$AUTOTQFT_WORK" "$JULIA_DEPOT_PATH"
mkdir -p "$AUTOTQFT_WORK/sysimages"
```

The committed example derives the default sibling layout from the current Git
root. Edit the ignored copy when the data workspace belongs elsewhere. Do not
commit the resulting machine paths.

`.autotqft/env.local` is the persistent configuration; shell variables are only
its current process view. Source the file in each working shell. The shared
pre-push gate also sources it automatically. A global shell profile is not
recommended because it makes repository selection and the external-source
firewall less explicit.

The core file actively unsets all six external-source variables. Re-sourcing
it therefore returns a shell to blind-production mode even after an external
validation session.

### 3. Instantiate the exact Julia environment

```bash
"$JULIA_BIN" --startup-file=no --history-file=no \
  --project="$JULIA_VERIFY_PROJECT" \
  -e 'using Pkg; Pkg.instantiate(); Pkg.precompile()'
```

The production `Project.toml` and `Manifest.toml` are committed. Do not add
packages to that environment merely to build an accelerator. In particular,
an optional PackageCompiler sysimage is built from a separate overlay as
described in `prototype/jl/README.md`.

Julia depots, compiled caches, and sysimages are machine-local. The sysimage
resolver accepts an image only when both the production Manifest hash and a
runtime fingerprint match the current depot, Julia executable/version,
operating system, and architecture. No sysimage is required for correctness.

### 4. Install repository hooks

```bash
./scripts/install_githooks.sh
```

The native hooks apply the same commit/push gates regardless of editor or
agent vendor. They are repository workflow safeguards, not scientific proof.

### 5. Check the installation

```bash
. .autotqft/env.local
"$AUTOTQFT_PYTHON" scripts/check_environment.py core
"$AUTOTQFT_PYTHON" scripts/check_environment.py theory
./scripts/prepush_suites.sh
```

`theory` runs the exact-core Julia gate using the configured sysimage when a
compatible one is selected, and plain Julia otherwise. `msolve` is optional:
an absent or broken `msolve` produces a warning and leaves that proposal lane
unavailable; it does not invalidate the exact checker.

The pre-push suite is hermetic with respect to all three external databases.
It checks the committed engineering and scientific regression surfaces but
does not claim the open classification window is complete.

## Environment profiles

| Profile | Mechanically checked | What it does not claim |
|---|---|---|
| `core` | CPython 3.12, exact Python dependency pins, Git root, external persistent data/work layout | Julia availability or scientific correctness |
| `theory` | `core` plus pinned Julia version/project/depot, sysimage compatibility, exact-core gate; optional `msolve` health is advisory | classification completeness or formal verification |
| `production` | `theory` plus absence of all six external-source variables | that a particular campaign used a released manifest or completed |
| `external` | `theory` plus all three external source packages, the committed source pin, and deterministic Kac derived replay | online authenticity, lossless union inventory, entity resolution, or correctness of an external claim |
| `formal` | `core` plus the pinned Lean toolchain and kernel build | that every theory claim has an E4 certificate |

Run one profile deliberately; do not treat the mere presence of files or
executables as equivalent to a passing profile.

## Ordinary read-only operation

After sourcing the core environment:

```bash
"$AUTOTQFT_PYTHON" prototype/ops.py status
"$AUTOTQFT_PYTHON" scripts/dashboard.py build
```

The first command reports campaigns, Git state, and the coverage audit. The
second writes a local dashboard to `.autotqft/dashboard.html`. Both are views;
neither advances canonical scientific state.

For repository changes, run:

```bash
./scripts/prepush_suites.sh
```

`"$AUTOTQFT_PYTHON" prototype/ops.py conformance` is a broader repository
conformance audit:
it includes
`coverage_audit.py`. During an honestly incomplete theory stage that audit may
be red by design. A red coverage audit is not an installation failure, and it
must not be hidden or weakened to manufacture a green result. Consult the
roadmap for the current named gaps.
Conversely, accounting green only proves that every item is either definitive
or named-deferred. It is necessary for closure, but scientific completion also
requires the deferred count for the quantified claim to be zero.

## Scientific run modes

### Development and diagnostics

Use committed fixtures and non-ingesting commands for local diagnosis. Write
run artifacts below `AUTOTQFT_WORK`, never into the repository. A diagnostic
prefix, bounded search, timeout, or resource-limited attempt cannot support a
global completeness or nonexistence claim.

### Blind production

Blind production must begin from the core environment only:

```bash
. .autotqft/env.local
"$AUTOTQFT_PYTHON" scripts/check_environment.py production
```

Launch scientific campaigns only through their committed driver and versioned
manifest, from an exact committed code snapshot. Solver children must not
receive external database locations. Campaign-specific commands, input
partitions, budgets, resume rules, and harvest barriers belong to the campaign
manifest and its driver rather than this generic runbook.

A positive `--budget` is a per-item operational wall-clock limit.
`--budget 0` disables it; this does not change the mathematical proposition,
certificate replay, or admission rule. A timeout is always resumable unresolved
work; a feasible item remains in the residual set until it is computed or
settled by a different exact proof. Whole-set closure requires that resource
residual to be empty. The S2 driver retains only a bounded diagnostic output
tail in memory and persists terminal result rows rather than turning algebraic
inner loops into file-I/O workloads.

The theory-side 8 GiB reference is a soft diagnostic, not an optimization
target. It should expose avoidable algorithmic time/space complexity, repeated
work, representation waste, object-lifetime problems, and uncontrolled
parallelism. Scientific correctness, completeness, accuracy, and rigor
strictly dominate memory and runtime. If a sound complete calculation exceeds
the reference machine, report the operational outcome and change the
algorithm, budget, or hardware; do not narrow the proposition or evidence
threshold, and do not accept a poor time-for-space trade merely to fit the
reference. During final external-database validation the soft memory envelope
may be relaxed so validation can finish without turning memory optimization
into a competing objective.

### External validation

External validation is a separate, explicit shell state:

```bash
if [ ! -e .autotqft/env.validation.local ]; then
  cp .autotqft/env.validation.local.example \
    .autotqft/env.validation.local
fi
. .autotqft/env.local
. .autotqft/env.validation.local
"$AUTOTQFT_PYTHON" scripts/check_environment.py external
```

The external profile covers the two online databases, AnyonWiki and
Gannon--Höhn--Yamauchi, and the locally generated Kac external database. It
checks their exact configured snapshot identity and the Kac
source-capture-to-validation derivation. It does not prove that the downloaded
online bytes are authentic or current, that every source record has been
inventoried, or that cross-source duplicates have been resolved. Those are
separate external-union obligations.

Kac source capture is protocol-framed: the driver waits for Kac's actual
interactive response boundary rather than treating a quiet interval as
completion. `KAC_COMMAND_WATCHDOG_SECONDS` is an optional transport watchdog;
it defaults to `0` (disabled). A positive value is operational only, and any
expiry rejects the entire observation rather than admitting a truncated source
record.

External data is an answer key for validation, not an input to the blind
product database. autoTQFT may complete missing topological fields in order to
verify and generate its own database; it does not silently rewrite or
"complete" an external database. An apparent external inconsistency remains a
finding until exact theorem-level checks, independent replay, provenance
review, and the external-error dossier procedure all pass.

To return to production mode:

```bash
. .autotqft/env.local
"$AUTOTQFT_PYTHON" scripts/check_environment.py production
```

### Formal lane

Install `elan` from its upstream distribution, then run:

```bash
. .autotqft/env.local
"$AUTOTQFT_PYTHON" scripts/check_environment.py formal
(
  cd prototype/lean
  ./check_certs.sh
)
```

The profile checks toolchain availability and the generic Lean kernel build.
`check_certs.sh` performs the certificate regeneration and type-checking run.

## Clean-room full-database order

The eventual full-database validation has two non-interchangeable phases:

1. From a clean committed snapshot, source only `env.local`, require a green
   `production` profile, and regenerate autoTQFT's own declared database window
   without external identifiers, ordering, or topological answer data.
2. Freeze and hash those product artifacts. Only then source
   `env.validation.local`, require a green `external` profile, construct the
   exact versioned union of all three external databases, and compare through
   the governed validation machinery.

This order prevents answer-key leakage. External database incompleteness is a
property of the external sources; autoTQFT's completeness obligation is
defined by its own versioned scope and certificates. The current rank and
multiplicity windows are reproducibility milestones, not permanent scientific
boundaries.

## Failure meanings

Treat outcomes according to their layer:

- a failed environment profile means that run mode is unavailable on this
  machine;
- a missing optional tool means only its optional lane is unavailable;
- a missing external package means external validation is `UNAVAILABLE`, while
  hermetic development and blind production may remain available;
- `TIMEOUT`, memory termination, native-process failure, and `UNRESOLVED` are
  operational outcomes, never refutations;
- a failed exact checker is meaningful only within that checker's declared
  input and proposition contract;
- a red coverage audit records incomplete accounting and blocks closure. It
  does not imply that an already replayed positive or negative theorem is
  false; and
- a green coverage audit records complete accounting, not scientific
  completion, while any named-deferred item remains.

Do not change manifests, source hashes, mathematical scope, or evidence
thresholds to make an environment or campaign pass.

## Migration to another machine

1. Copy or clone the Git repository normally.
2. Copy the external data workspace and source snapshots byte-for-byte.
3. Recreate the Python environment from `requirements.txt`; do not copy a
   virtual environment.
4. Copy the two environment examples to their ignored local names and adapt
   only machine-local paths.
5. Re-instantiate and precompile the pinned Julia project in the new depot.
   Treat copied Julia compiled caches and sysimages as disposable; the runtime
   fingerprint will reject an incompatible image until it is rebuilt.
6. Run `core`, `theory`, and `production`.
7. If external validation is needed, source the validation file and run
   `external`.

For source migration, the authoritative detailed procedure is
`sources/README.md`. In particular, migration changes paths, never expected
hashes:

```bash
"$AUTOTQFT_PYTHON" prototype/gen_sources_manifest.py --check
"$AUTOTQFT_PYTHON" prototype/gen_kac_reference.py --check-derived-v1
```

Do not use `--write` to force copied material to match. Different bytes are a
different external snapshot and require a new versioned acquisition and review.

Kac's captured JSON and validation-derived artifact are portable. Re-executing
the pinned native Kac member requires a compatible platform or virtual
environment. A different-platform binary is a separately identified
corroboration path, not a hash replacement for the pinned member.

## Before asking for help

Report:

- the profile name and its PASS/FAIL/WARN lines;
- the repository commit;
- the operating system and architecture;
- whether a compatible sysimage was selected; and
- the exact command that failed.

Do not publish secrets, private endpoints, machine-local source paths, or raw
external database content. Operational diagnostics must remain distinct from
scientific evidence.
