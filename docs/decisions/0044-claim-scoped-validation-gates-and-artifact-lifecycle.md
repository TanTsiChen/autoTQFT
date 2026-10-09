# 0044 — Claim-scoped validation gates and scientific artifact lifecycle

**Status:** accepted human science-first validation-architecture decision,
2026-08-14; amended 2026-08-15 after the measured second gate split;
immutable release, production activation, and any automated impact selector
remain deferred

**Current cadence amendment (2026-10-08):** ordinary pushes run the bounded
common selection. Theory, full-chain and numerical regressions are separately
callable through the same shell entry and selected by the changed proposition
and actual consumers. Slow scientific tests remain required for affected
claims, with their assertions and independent methods preserved; they are not
all common push prerequisites. The earlier entry counts and command-placement
descriptions below are historical. Current selection is owned by
[governance](../REPOSITORY_GOVERNANCE.md#gate-applicability-contract) and the
actual shell, without a duplicate inventory, permissive mode or new selector.

**Current production-boundary checkpoint (2026-08-18):** this ADR's
development-gate layering is unchanged. The separate theory-boundary legacy v1
all-entry validator has been restored. A structural claim-scope candidate now
validates caller-declared dependency graphs, but typed clean-product/external-
validation subject schemas and deterministic scope compilers are not human-
frozen. Its `scope_policy` remains unresolved, `ready` is always false, and it
grants no launch authority. Freezing those schemas and compilers is an
explicit pending human decision, not an implementation closure inferred from
this ADR.

**Static-entry successor checkpoint (2026-08-20):** the accepted layering is
now enforced against the exact ordinary-push command sequence as well as the
G0--G6 applicability matrix. The active inventory contains 51 ordered G0/G1
entries (22 G0 and 29 G1): 48 Python commands, two shell commands, and one
Julia aggregate over four fixed bodies; 14 entries retain explicit transition
blockers and destinations. The inventory binds commands, owners, lifecycle,
and aggregate bodies but has no semantic impact-selection or classification
authority. Its coordinated evolution with the shell entry remains human-
reviewed rule evolution. The current G1 discovery vertical is the compact
source-blind Vec(Z2) known-match sentinel; the predecessor proposal-adapter
differential remains G2-callable rather than deleted, and the full own-canon
qualification is excluded from ordinary pre-push. The Julia aggregate creates
no shared verdict object, but its process runtime state is shared and wrapper
modules do not establish process isolation.

**Residual-current checkpoint (2026-09-04):** the 2026-08-20 paragraph above
records the then-current gate and is not retroactively rewritten. P1-R115 now
removes that residual source-blind own-canon known-match sentinel, its focused
predecessor control, and their one G2 selector after pre-cut replay and
post-cut complete-category, retained-identity, R4, and full-gate controls. The
ordinary inventory remains 37 exact G0/G1 entries and the claim-scoped selector
count is nine. Frozen historical data/results and Git recovery remain; future
reference comparison must be a minimum consumer of live owners rather than a
revival of the retired stack. This contraction changes neither the validation
layers nor any scientific authority boundary.

**Decision handle:** `VALIDATION-LAYERS-V1`

**Builds on:**
[ADR 0030](0030-legacy-migration-public-query-and-genesis-validation-sandwich.md),
[ADR 0039](0039-solver-verifier-execution-contract-and-lossless-proposal-accounting.md),
[ADR 0040](0040-closed-artifact-reference-and-exact-byte-closure.md), and
[ADR 0043](0043-exact-authority-projection-and-four-closure-release-unit.md)

**Pre-decision audit:**
[claim-scoped validation-gate audit](../reports/claim-scoped-validation-gate-audit-2026-08-14.md)

**Second-split audit:**
[development-gate second-split audit](../reports/development-gate-second-split-audit-2026-08-15.md)

**Historical scientific-yield audit:**
[historical gate scientific-yield audit](../reports/historical-gate-scientific-yield-audit-2026-08-15.md)

## Context

The repository had one mechanically shared pre-push entry, but that entry
evaluated several different propositions as one undifferentiated pass.  It
combined repository hygiene, exact verifier invariants, current source-bound
Runtime candidates, frozen historical compatibility, independent archive
replay, and the complete scalar/A1 release vertical.  A push therefore
implicitly required every earlier candidate and every current provenance root
to move together.

This coupling produced a concrete false dependency.  Adding a separately
selected proposal mode changed one source file and therefore correctly changed
the conservative repository envelope and Runtime identities.  The selected
scalar/A1 mathematical projection did not change.  Nevertheless, a multi-hour
gate reached a downstream assertion that required the complete non-source
artifact-ID set to equal the previous observation.  The failure established a
stale current-provenance chain; it did not establish a mathematical regression
or a requirement that the new implementation reproduce the old Runtime ID.

Exact provenance, frozen-history replay, and independent release validation
remain scientifically valuable.  The defect was their unconditional placement
in every development push, not their existence or rigor.

## Decision

### D1 — Validation is layered by the proposition being asserted

The repository uses the following layers:

| Layer | Proposition |
|---|---|
| `G0 repository` | privacy, environment contract, schema/generator boundaries, canonical-data discipline, and scientific-reference policy |
| `G1 scientific kernel` | exact arithmetic and roots, local axioms, canonical identity, fail-closed verdicts, no hidden truncation, and solver/verifier interface invariants |
| `G2 affected semantics` | every mathematical claim in the statically known dependency closure of a change, compared through its canonical scientific projection |
| `G3 current provenance` | current selected Runtime, source/component closure, artifact graph, and writer-facing candidate consistency |
| `G4 compatibility/archive` | explicitly supported readers and migrations, plus byte integrity and self-replay of frozen historical artifacts |
| `G5 scientific milestone` | fresh end-to-end current-lane execution, independent replay, release-package evidence, and every finite completeness/equivalence proposition claimed by that milestone |
| `G6 production activation` | repeated source-blind empty-state generation, exactly-once product identity, and zero-unresolved validation against the complete authenticated three-database record union |

The ordinary push entry proves `G0` and a fixed cross-cutting `G1` kernel.
Before a coherent commit, the contributor must also run the focused `G2`
tests selected by the mathematical or implementation proposition that changed.
The push script does not pretend that an ever-growing union of all candidate
tests is a sound dependency selector.  A change that claims a source-bound
release candidate current must close its applicable `G3` chain.  `G4` runs
only for an explicitly supported reader, migration, or frozen archive.  `G5`
is mandatory before closing the named scientific milestone, with its suite
selected from that milestone's declared claims.  `G6` is mandatory before
product activation and is not implemented as a green placeholder while its
scientific tasks remain open.

No learned or heuristic impact selector is introduced.  Test selection is an
auditable engineering judgement over declared propositions and dependencies.
An automated selector, if later justified by the repository's scale, must be
explicit, reviewable, conservative on unknown inputs, and differentially
validated before it can carry enforcement authority.

The canonical executable applicability contract is
`scripts/validation_gate_policy.json`. Its validator fixes every G0--G6 owner,
trigger, phase, execution readiness, entrypoint, authority ceiling, positive
use case, exclusion, and nonclaim. Only G0/G1 may be automatic on an ordinary
push. G2--G6 require an explicit semantic scope; path mappings and learned
selectors have no authority, and unknown changes cannot skip focused
validation. The contract prevents routing drift but cannot infer the true
mathematical dependency closure of a change, so the contributor/main agent's
scope declaration remains subject to scientific review.

### D2 — One push entry does not mean one scientific proposition

The native Git hook runs `scripts/prepush_suites.sh` only when every pushed
non-deletion object is the clean checked-out `HEAD`, and it verifies that HEAD
and the worktree remain unchanged while the gate runs. The harness only
verifies and delegates to that native hook. The `ops ship` path separately
runs the same proposition once on an initially unstaged, declared whole
outbound file set, resolves the branch's configured upstream, and then pushes
that exact final tip snapshot without repeating the hook. A single push may
batch several local commits; exactness binds the final tip OID/tree, not the
number of commits in its unpublished history. This is a development-push gate,
not an alias for every scientific acceptance test. Remote CI currently
rechecks privacy only; it must not be described as remote enforcement of this
scientific kernel unless a later explicit decision actually installs it.

`scripts/scientific_milestone_suites.sh` owns the stronger current scalar/A1
milestone proposition through an explicit archive/package/absent-output
interface. The finite 2026-08-15 returned-batch instance passed after its fresh
package and independent replay were assembled. Predecessor layer receipts
remain historical evidence and are not an automatic compatibility substitute.
The pass establishes only the finite propositions named by that receipt and
still grants no broader fresh-end-to-end, immutable rule, current-view,
writer, product, external-union, or genesis authority. Those authorities
retain their own accepted contracts and human gates.

### D3 — Mathematical identity, evidence identity, and release identity are distinct

A scientific object is compared through its canonical mathematical content:
the complete claimed `N`, `F`, `R`, refinement data, exact field identities,
and the declared equivalence relation.  This projection must remain stable
when an implementation-only change preserves the object and claim.

Evidence/provenance identities bind source, environment, toolchain, inputs,
execution and replay.  They must change when any bound byte changes.  A
release identity binds one reviewed mathematical object or finite claim to one
reviewed evidence closure.  A new provenance identity is therefore expected
for a successor release and is not a compatibility failure by itself.

Differential validation must report separately:

1. whether the complete mathematical projection changed;
2. which provenance roots changed and why; and
3. whether any artifact, typed occurrence, role, quantifier, or authority edge
   was lost, added, or reassigned without a reviewed disposition.

Exact equality of all artifact IDs remains valid for self-validation of one
frozen release.  It is not the general definition of semantic compatibility
between releases.

### D4 — Version support is explicit, finite, and absent by default before release

Every persisted format has one declared lifecycle state:

- `current-write`: the only format emitted by the current writer;
- `supported-read`: accepted as input but never newly emitted;
- `migratable`: accepted only by one exact, tested, one-way migration;
- `archived`: frozen bytes and a frozen validator/replay environment, with no
  current-runtime compatibility promise; or
- `retired`: historical documentation only.

There is no default promise to reproduce every v1/v2 Runtime or candidate with
the current implementation.  In particular, an unreleased `@candidate`
schema, Runtime, registry overlay, provenance envelope, or observation may be
replaced, collapsed, or retired when the current design changes.  Its old
reader and tests are not retained merely because a numbered file exists.

Compatibility becomes a project obligation only through an explicit decision
that names a real released consumer, irreplaceable scientific archive, or
required migration.  A compatibility-only format must remain unable to
acquire current scientific authority.  If its migration remains supported,
the migration must preserve the complete declared mathematical projection and
must fail closed outside its domain.  A lifecycle inventory is useful before a
public release, but building one for all pre-release experiments is not a
prerequisite for simplifying the current development tree or gate.

### D5 — Frozen history self-validates; it does not constrain successor IDs

A frozen artifact is checked against its frozen bytes, declared validator and
environment.  Cheap byte-integrity checks may run frequently.  A complete old
replay belongs to `G4` or `G5`, according to the claim.  Current source bytes
are not silently substituted into a historical proof, and a historical
artifact does not require a successor Runtime to retain its content address.

During the transition, an old source-bound candidate may be preserved in Git
while its current-runtime reader is red.  That state is an explicit incomplete
milestone, not permission to call the old candidate current and not a reason
to block unrelated development pushes.  A later milestone must either archive
it with a self-contained replay or produce and independently replay its
successor.

Repository-wide source envelopes, Runtime closures, occurrence graphs, and
their SHA chains are minted or compared when a current milestone or release
claim requires them.  They are not refreshed merely to permit an ordinary
push.  This does not weaken content addressing: an artifact's own digest is
still checked whenever that artifact is created or consumed, and a frozen or
released package must still bind its complete declared closure.  What is
removed from the push path is repeated whole-closure equality against
unreleased predecessor observations.

### D6 — No operational time or memory threshold changes a result

Gate layers are separated to remove irrelevant work, not to impose a timeout.
The agent-harness push hook has no fixed elapsed-time cutoff.  Output remains
observable while a gate runs.  Resource exhaustion is an operational
`INCOMPLETE`, `TIMEOUT`, or `UNRESOLVED` state at the applicable layer and can
block milestone or product activation; it never becomes scientific rejection
or acceptance.

Runtime and memory measurements remain diagnostics.  The theory-side 8 GiB
profile remains a pressure test for avoidable complexity, not an admission
criterion.  Full validation may use a larger production machine whenever the
scientifically correct feasible calculation requires it.

### D7 — Exact evidence may be reused only under full binding

Content-addressed receipts may avoid repeated computation when every
mathematical input, source, environment, toolchain, profile, equivalence rule,
and authority role is identical and the consuming claim permits reuse.
Independent evidence remains separately executed.  Production activation
still requires the fresh and repeated replays named by ADRs 0030, 0031, 0040,
and 0043.

Open-ended proposal campaigns are not push gates.  Their candidates remain
untrusted until they pass the exact layer required by the claim they seek.

## Current suite implementation

The first implementation moved the complete ADR-0043 direct scalar/A1
release-candidate block, independent Julia archive layers, source-blind
post-freeze bridge, and full scalar/A1 vertical out of the ordinary push entry.
It temporarily retained every former test in the union of the development and
milestone scripts.

The measured second split removes that temporary all-history union promise.
The development entry now contains repository checks and a fixed
cross-cutting scientific kernel. Its first operation validates the G0--G6
applicability contract and adversarially checks that no stronger gate was
inserted into ordinary pre-push. A follow-up dependency audit found that the
nominal milestone entry still listed a predecessor downstream manifest and
its additive layer-37 through layer-85 receipts. Those bytes are valid frozen
historical evidence, but they are not the current source-aligned proposition.
At that checkpoint the milestone entry failed closed at the named missing-
current-successor blocker. The later fresh finite returned-batch package and
independent replay closed that exact blocker, and G5 is now
`claim_selected_active` through the explicit package/absent-output interface
described in D2. That finite pass does not close the newer current88 replay or
any broader release/current-view/writer/product claim. All tests
remain callable for their owning candidate, archive, migration, or claim;
their mere existence does not make them a permanent push or milestone
dependency. No scientific validator is deleted by this gate change.

This design does not optimize documentation-only pushes, parallelize suites,
or select tests from a learned route.  Further changes require a science-first
audit of the exact proposition and measured execution path.

## Science-first audit

The decision changes when propositions are required, not what any proposition
means.  Exact local validity, complete declared quantifiers, equivalence,
independent replay, source closure, typed occurrences, fail-closed behavior,
and production exactly-once validation are unchanged at the layers that claim
them.  No scientific validator or stronger capability is deleted.  A focused
test cannot be omitted from a change merely because it is not in the fixed
push script, and a development pass cannot conceal the currently red coverage
audit or promote candidate evidence.  Correctness, accuracy, completeness,
and rigor therefore remain prior to performance; the throughput gain comes
from ceasing to assert unrelated pre-release compatibility and lifecycle
claims on every development action.
