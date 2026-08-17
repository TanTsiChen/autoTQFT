# Development-gate second-split audit — 2026-08-15

## Question and ruling

This audit asks whether ordinary development pushes should continue to replay
and remint every unreleased Runtime, registry overlay, provenance envelope,
archive layer, and candidate-version compatibility path.

The ruling is no.  The repository has not released a database or a public
candidate-format compatibility contract.  Scientific correctness still
requires exact validation of the current changed proposition, but preserving
every pre-release implementation generation is not itself a scientific
proposition.  Ordinary pushes therefore prove repository integrity and a
fixed cross-cutting scientific kernel.  Focused tests remain mandatory for the
changed surface. Current provenance, explicit migrations, frozen archives,
scientific milestones, and production activation keep separate claim-scoped
gates.

The follow-up
[historical gate scientific-yield audit](historical-gate-scientific-yield-audit-2026-08-15.md)
reconstructs actual command invocations, distinguishes direct scientific tests
from evidence/release machinery, and identifies the first consolidation set.
It creates no additional gate.

Status update: the missing current successor was subsequently built, packaged,
and independently replayed. G5 is now `claim_selected_active`, and the exact
finite 2026-08-15 scalar/A1 returned-batch package passed. This does not change
the second-split ruling or make G5 automatic; broader fresh-end-to-end, release,
external-union, genesis, writer, and product claims remain false.

## Measured evidence

The first split remained too broad.  One run of
`prototype/atlas_support_admission_v2_test.py` was interrupted after
89,978.33 seconds of wall time.  It used 50,367.10 seconds of user CPU,
1,223.14 seconds of system CPU, and a maximum resident set of 1,802,960,896
bytes, with no swap or block I/O.  The run had already executed the new v1,
v2, and v3 deterministic-receipt rejection-order controls.  It was later in
final assembly/state identity comparison:

```text
validate_assembly
  -> _validate_state_fold_from_validated_manifest
  -> same_identity
  -> compare_identity_for_write_streaming
  -> validate_identity_streaming
  -> iterative_canonical_sha256
  -> iter_canonical_bytes
```

The interruption is an operational `INCOMPLETE`, not a failed scientific
verdict.  The independently useful integration test
`prototype/atlas_validation_session_test.py` passed in 648.14 seconds with a
maximum resident set below 100 MB.

A new synthetic test was then built for only the changed control-flow
proposition: valid deterministic receipts must still reach assurance replay,
while changed but internally rehashed receipts must fail before that replay,
for admission v1, v2, and v3.  Early attempts exposed two unrelated import
closures:

- importing the F/R context support replayed identity-registry artifacts v1
  through v11 and was interrupted after 157.46 seconds;
- importing the based-ring release candidate through support v1 replayed its
  earlier identity-registry chain; a passing run still took about 58 seconds.

After the test substituted only the downstream interfaces that occur beyond
the ordering boundary, while continuing to execute the production receipt
construction and validation functions, it passed in 3.53 seconds with a
maximum resident set of 31,883,264 bytes.  Full registry, E3, F/R-context, and
native category replay tests remain unchanged and callable at their own claim
boundaries.

These measurements do not define a timeout or memory limit.  They identify
unrelated repeated work and justify changing gate ownership.

## Repository version-stack inventory

A read-only filename inventory found 252 implementation, candidate JSON,
schema, and test files across the five largest numbered stacks:

| Stack | Files |
|---|---:|
| `atlas_runtime_contract_v*` | 32 |
| `atlas_subject_artifact_registry_v*` | 35 |
| `atlas_validator_component_effective_v*` | 42 |
| `atlas_validator_component_registry_v*` | 78 |
| `identity_domain_registry_artifact_v*` | 65 |

There are also 210 explicit Python imports from a numbered module into another
numbered base, identity, component, Runtime, or context dependency.  These
counts are maintenance indicators, not a deletion list.  Some versions encode
genuinely different scientific propositions or exact frozen evidence; others
are merely additive pre-release construction history.

Future consolidation should start with the latter: generate one current
registry/Runtime closure directly, keep mathematically distinct profiles as
named current definitions, and retain an old executable reader only for an
explicit migration or self-contained archive claim.  That refactor must be
differentially checked on the complete current mathematical projection before
the predecessor chain leaves the active path.

## SHA and identity roles

| Identity or digest | When it is required | Ordinary-push role |
|---|---|---|
| Git object and frontier identity | normal repository integrity and privacy scanning | retained |
| one artifact's content digest | whenever that artifact is created, loaded, or consumed | retained when the artifact is in the tested proposition |
| current source/Runtime/component closure | when claiming a current provenance milestone or release candidate | not reminted for an unrelated push |
| frozen archive closure | when the archive is explicitly supported or its self-replay is claimed | not a default push dependency |
| prior unreleased candidate digest | only if an explicit migration or comparison claim names it | no default compatibility obligation |
| immutable release/package digest | at release construction, independent replay, consumption, and later archive validation | mandatory once such a release exists |

Exact content addressing is therefore preserved.  What is removed is repeated
whole-closure equality against experimental predecessor observations whenever
an unrelated source byte changes.

## Implemented boundary

`scripts/prepush_suites.sh` now contains repository checks and a fixed set of
cross-cutting theory invariants: exact arithmetic and roots, local fusion and
realization validity, canonical identity, solver/verifier contracts, closed
artifact handling, fail-closed boundary behavior, and representative negative
and metamorphic controls.  It explicitly grants no scientific milestone,
release, external-union, genesis, writer, or product authority.

The follow-up dependency audit found that
`scripts/scientific_milestone_suites.sh` still named the frozen predecessor
downstream observation and all additive layer-37 through layer-85 receipts.
Every one of those receipts binds the same predecessor manifest, whose source
inventory records the old 6,374-byte scalar proposal driver rather than the
current 12,674-byte source. They remain valid historical evidence but cannot
close the source-aligned milestone. The command now exits `INCOMPLETE` at the
missing-current-downstream-successor blocker instead of replaying that chain.
Focused tests remain callable for their owning current candidate, explicit
archive, migration, or future promotion claim.

No learned, heuristic, or provider-specific test selector is introduced.
Unknown or cross-cutting changes require explicit dependency review and the
applicable focused tests before commit.

The push entrances also avoid stacking the same gate.  Direct pushes use the
native Git hook; the agent-harness hook verifies that the native hook is
installed and delegates to it.  A missing native hook fails closed instead of
moving a scientific calculation under a harness timeout.  Local
machine-attested harvest commits run only their strict whole-set and exact
staged-set predicates; the later push owns validation of the exact commit.  The
ops `ship` path commits first, runs the gate once, verifies that `HEAD` did not
move while the gate ran, and pushes the exact tested commit object without
re-running the identical native hook.  This removes duplicate execution
without creating a reusable pass that could be applied to different bytes.

## Follow-up residual-path audit

A repository-wide reverse search of push, gate, timeout, milestone, and
compatibility entrypoints found four additional boundary defects and closed
them without changing a scientific predicate:

- the native hook formerly ran against the ambient worktree without proving
  that every pushed object was its unchanged clean `HEAD`; it now binds that
  exact object before and after the gate;
- `ops ship` formerly accepted an already populated index, targeted a
  hard-coded remote branch, and expired its serialization lock after 1,800
  seconds; it now requires the declared files to be the complete initially
  unstaged outbound unit, resolves the configured upstream, and holds a
  process lock for the full operation with no elapsed-time expiry;
- the installation checker imposed four 900-second limits on exact Julia,
  source-pin, Kac-replay, and Lean calculations; exact checks now stream with
  no cutoff, while short software/network liveness probes remain operational
  availability checks only; and
- documentation called CI/branch protection authoritative for a scientific
  gate that remote CI does not run. Current CI enforces privacy only. The
  exact-commit development result is local recorded evidence until a later
  explicit remote-enforcement decision.

The remaining fixed timeouts found in default tooling protect short liveness,
network, sandbox, dashboard, or agent-session operations. Campaign resource
budgets retain a disable value and yield `TIMEOUT_BUDGET`/incomplete state;
they cannot establish rejection, nonexistence, equivalence, or completeness.
No other default path was found replaying the predecessor milestone chain or
running the development gate twice. This negative audit is an entrypoint
inventory, not a proof that the 737-second development kernel is performance
optimal; future profiling may still remove duplicate internal computation
only under exact differential controls.

## Executable applicability follow-up

The prior split stated the G0--G6 rules in ADR 0044 but left their applicability
distributed across prose and scripts. The vendor-neutral
`scripts/validation_gate_policy.json` now provides one mechanically checked
matrix. It records each layer owner, trigger, phase, execution readiness,
entrypoint, authority ceiling, positive use, exclusion, and nonclaim. The
development suite validates this matrix before expensive work and its focused
adversarial test rejects:

- automatic current-provenance, compatibility/archive, milestone, or
  production execution;
- any G5 readiness other than explicit claim-selected execution, or any
  representation of G6 as implemented;
- path mapping or learned selection as scientific authority;
- an unknown change being allowed to skip focused validation;
- duplicate or reordered G0--G6 ownership; and
- direct insertion of the stronger milestone entrypoint into ordinary
  pre-push.

This closes routing drift, not semantic judgement. G2 still requires the
contributor or main agent to state the changed proposition and conservatively
review its dependency closure. The validator cannot prove that declaration
complete, and therefore grants no scientific, milestone, release, writer, or
product authority. No gate computation, acceptance predicate, completeness
quantifier, or resource semantics changed.

## One retained pre-decision observation

Before the second-split ruling, the no-authority scalar/A1 diagnostic snapshot
had already been regenerated against the committed growth of
`prototype/jl/scientific_scalar_category_proposal_driver.jl`.  The resulting
source-aligned Runtime has the `e162` prefix.  Reverting only part of that
finite snapshot would leave an internally stale observation, while continuing
to propagate it through the old downstream chain would repeat the defect this
decision removes.  The checkpoint therefore retains this one complete
observation, freezes it as diagnostic evidence, and deliberately stops before
the stale downstream compatibility chain.

Focused exact validators passed for the repository byte envelope (9.10
seconds), Runtime record (0.05 seconds), direct qualification Runtime (223.47
seconds), typed occurrence observation (15.23 seconds), profile projection
(232.31 seconds), and Runtime contract (249.79 seconds).  The two largest
measured maximum resident sets were 235,094,016 and 229,343,232 bytes; all
recorded zero swap.  These passes establish internal consistency only.  The
snapshot grants no scientific, equivalence, completeness, release, writer, or
product authority, and its retention is not precedent for refreshing a
pre-release provenance closure after future unrelated source changes.

## Science-first audit

The split does not change an acceptance predicate.  A category, equivalence,
finite-family completeness claim, source closure, or release package must
still pass every exact and independent check declared by that claim.  It does
not turn resource exhaustion into rejection, infer completeness from a finite
window, relax external-database adjudication, or grant authority to candidate
artifacts.

The change removes only assertions that the current development action did not
make: compatibility with every unreleased experiment and equality with every
old whole-repository provenance digest.  This improves development throughput
without trading away correctness, accuracy, completeness, or rigor.

## Subsequent status and remaining work

The complete reduced gate passed on this checkpoint in 737.01 seconds of wall
time, with 806.96 seconds of user CPU, 167.20 seconds of system CPU, maximum
resident set 1,774,469,120 bytes, and zero swap.  It included exact arithmetic
and roots, N/F/R local validity, the multiplicity-two `Rep(A4)` control,
solver/verifier object and set/equivalence contracts, closed artifacts, matrix
equivalence, C4, Python/Julia differential checks, negative perturbations, and
metamorphic invariants.  This is development-gate evidence only and grants no
milestone, release, completeness, external-union, writer, or product authority.

The formerly missing current downstream successor and finite package replay
are now complete. Remaining work:

1. Consolidate the ordinary current identity, subject-artifact,
   validator-component, Runtime, and artifact-profile interfaces against the
   frozen G5 baseline, preserving every mathematical projection and distinct
   proposition without building compatibility facades for unreleased
   predecessor ladders.
2. Audit future numbered candidate layers for consolidation when they are next
   changed.  Do not build a repository-wide compatibility framework merely to
   retire pre-release experiments.
3. Before the first public database or interface release, explicitly freeze
   its supported formats, migration policy, complete evidence closure, and
   immutable digests.
