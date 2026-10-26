# Contributing

autoTQFT is a scientific-development repository. A change is good when it
makes a stated mathematical proposition more correct, executable, observable,
or efficient while preserving its evidence boundary.

Read [Status](STATUS.md), the [Roadmap](docs/ROADMAP.md), and the
[Architecture](docs/ARCHITECTURE.md) before changing the live theory path.
Use the [documentation map](docs/README.md) to find the relevant contract.

## Scientific priority

Correctness dominates runtime and convenience. An optimization must not omit
required coordinates/equations/strata, weaken exact arithmetic, drop
claim-required independent evidence, or turn an operational failure into a
mathematical verdict.

When a computation exceeds available resources, preserve the proposition and
report a typed timeout, unresolved, or resource outcome. Before changing the
algorithm, budget or hardware, reconsider the value and expected cost of further
work under the [development decision rule](PROJECT_CONTINUITY.md#periodic-scientific-focus-review).
An unfinished computation is not automatically the next priority.
For theory P1-A/P1-R, name the framework capability, qualification or structural
outcome served by a research study. Contributed science is valuable without
requiring adoption of its whole codebase or completion of its research agenda;
the [roadmap](docs/ROADMAP.md#p1-a-allocation-framework-capability-and-research-validation)
owns that allocation.

Every contribution should state:

- exact subject and proposition;
- denominator or completeness scope;
- proposal/exact/numerical/review status;
- output and authority boundary;
- source and convention assumptions; and
- focused test or replay that can falsify it.

## Code shape

Until a reviewed architectural cutover, live theory work uses the current stage
packages:

- `prototype/autotqft/search/`
- `prototype/autotqft/completion/`
- `prototype/autotqft/verification/`
- `prototype/autotqft/identity/`
- `prototype/autotqft/evidence/`
- `prototype/autotqft/backends/`

These locations are not a required final layout. The
[reconstruction plan](docs/design/theory-development-execution-plan.md#framework-mainline-reconstruction-study)
proceeds through finite, qualified cutovers, not a second package or an automatic
source/API migration. Inherit qualified mathematics and inspect actual
responsibility/consumer boundaries before implementing a replacement.

Do not create a flat live owner, predecessor wrapper, parallel framework,
cross-stage private call, or `sys.path` mutation. Reuse an existing contract
when it expresses the proposition. A concrete mathematical, interface or
maintenance need can justify an abstraction on its first use; a second use
is evidence, not a prerequisite. Follow the
[P1-R purpose](PROJECT_CONTINUITY.md#p1-r-supports-scientific-research): improve
usable scientific structure, not deletion totals. Remove an implementation
only after its remaining responsibilities are covered or genuinely obsolete.

Every executable source is classified in
`scripts/source_lifecycle_inventory.csv`. Claim-scoped and historical code may
remain for its named evidence but must not silently enter the live closure.

Python is the default for new control, contracts, files, and evidence. Keep
Julia or another native backend when a selected exact/independent/measured
kernel justifies it. A language migration requires a frozen proposition,
exact differential, resource measurement, and one consumer-scoped cutover.

## Before editing

1. Load the environment described in
   [Install and operate](docs/INSTALL_AND_OPERATE.md).
2. Inspect the worktree and preserve unrelated edits.
3. Identify the current public owner and source lifecycle.
4. Read only the relevant stable contract, ADR, and latest evidence report.
5. Decide whether the test is known-long from prior route evidence.
6. When selecting a work unit, state its outcome, reason for the choice and
   ending or reconsideration condition in the existing work record under the
   [shared decision rule](PROJECT_CONTINUITY.md#periodic-scientific-focus-review).
   For performance work, assess whole-path value before implementation and
   expensive testing.

Main remains the primary development/integration worktree. Independent
development workstreams use separate worktrees where ownership requires them,
under the [three-session agreement](docs/FULLCHAIN_PARALLEL_WORK.md#objective-and-allocation).
Known-long runs use frozen safe copies, fresh external outputs, visible named
`tmux` sessions, and an observability preflight. Do not start anonymous
background processes.

## Validation

For gaps found in scientific runs, use the
[E2E capability-repair procedure](PROJECT_CONTINUITY.md#repair-capabilities-exposed-by-e2e),
including numerical dependency-based progression and autonomous receiving.
Run focused tests for the changed proposition. The structural checks are:

```sh
source .autotqft/env.local
"$AUTOTQFT_PYTHON" -B scripts/source_lifecycle_inventory.py --check
```

The ordinary development gate is:

```sh
./scripts/prepush_suites.sh
```

Only G0/G1 is automatic. G2--G6 is selected explicitly by the proposition,
assurance, archive, milestone, or release being changed. A gate pass grants
only its declared claim.

Before a known-long run, test phase entry/return, internal progress, and fake
failure on a small representative input. Finite loops report exact
completed/total; symbolic black boxes report honest phase and internal state.

## Evidence and data

Never edit retained scientific artifacts, released database bytes, or pinned
external snapshots to match new code. A correction produces a new immutable
artifact or claim with explicit lineage; historical bytes remain readable.

Proposal, progress, logs, resume checkpoints, and process exit are not
scientific evidence by themselves. Exact verification, identity/equivalence,
novelty, admission, release, and product state remain separate boundaries.

External scientific inputs require the
[reference policy](docs/SCIENTIFIC_REFERENCE_POLICY.md): inspected source,
stable version, precise locator, hypotheses, convention mapping, and declared
repository role. A citation is not an exact proof.

## Documentation

Follow [the documentation policy](docs/DOCUMENTATION.md): one current fact has
one owner. Replace obsolete current prose; do not prepend successor blocks.
Put detailed dated outcomes in `docs/reports/`, decisions in
`docs/decisions/`, and operational events in the task ledger.

Historical reports and ADRs may retain old paths and then-current conclusions.
Current-facing docs must name the live owner.

## Privacy

Follow the repository-wide [local configuration boundary](docs/PRIVACY_AND_INFORMATION_POLICY.md#local-configuration-boundary).
Keep concrete local settings out of code, documentation, task records and
remote configuration; use neutral run names and portable examples. Inspect
generated artifacts and outgoing comments as well as the source diff, then run:

```sh
./scripts/test_privacy_scan.sh
./scripts/privacy_scan.sh incremental
```

See [Privacy and information policy](docs/PRIVACY_AND_INFORMATION_POLICY.md).

## Commits and pushes

Create a local commit when one coherent change is focused-tested and its
nonclaims are accurate. Inspect the exact diff and staged paths; do not mix
unrelated work.

Push at a reviewed milestone, not merely because a process finished. The
native pre-push hook runs the ordinary gate on the exact outbound tip. Stronger
scientific gates remain explicit. Before publication, review privacy, stale
paths/links, lifecycle, documentation consistency, and the complete outbound
diff.

Use the repository's safe Git publication procedure and never bypass hooks or
rewrite shared history without explicit authority.

## Repository map

- `prototype/autotqft/`: live theory vertical
- `prototype/`: claim-scoped research corpus and fixtures
- `prototype/jl/`: selected live exact kernels plus claim-scoped Julia work
- `docs/`: current guides, stable contracts, ADRs, and reports
- `scripts/`: environment, validation, privacy, monitoring, and inventory tools
- `tasks/`: append-only operational ledger and mutable session checkpoint
- `kb/`, `rings/`, `sources/`: scientific data/evidence surfaces
- `harness/`, `proposals/`: claim-scoped automation and proposal surfaces

The [prototype guide](prototype/README.md) provides the detailed code map.
