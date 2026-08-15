# 0044 — Claim-scoped validation gates and scientific artifact lifecycle

**Status:** accepted human science-first validation-architecture decision,
2026-08-14; amended 2026-08-15 after the measured second gate split;
immutable release, production activation, and any automated impact selector
remain deferred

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

### D2 — One push entry does not mean one scientific proposition

All ways to execute `git push` continue to call
`scripts/prepush_suites.sh`.  That single vendor-neutral entry prevents an
entrance-specific bypass.  It is a development-push gate, not an alias for
every scientific acceptance test.

`scripts/scientific_milestone_suites.sh` first runs the development gate and
then the tests selected for the current scalar/A1 milestone.  It is not an
automatic union of every historical candidate test.  A milestone pass still
grants no immutable rule, current-view, writer, product, external-union, or
genesis authority.  Those authorities retain their own accepted contracts and
human gates.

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
cross-cutting scientific kernel.  The milestone entry contains the explicitly
selected current scalar/A1 proposition.  All other tests remain callable and
must run when their implementation, candidate, archive, migration, or claim is
changed or promoted; their mere existence does not make them a permanent
push or milestone dependency.  No test file or scientific validator is
deleted by this gate change.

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
