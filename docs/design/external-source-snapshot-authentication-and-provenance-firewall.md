# External-source snapshot authentication and provenance firewall

**Audience:** external-benchmark adapter, parser, verifier, and release
implementers

**Status:** normative design boundary for candidate external-source work;
source correctness and release authority remain separate

**Purpose:** prevent a self-consistent generated universe or a
validation-derived mapping from being mistaken for authenticated source
evidence

**On this page**

- [1. Why this boundary is necessary](#1-why-this-boundary-is-necessary)
- [2. Required snapshot authentication](#2-required-snapshot-authentication)
- [3. Source-only projection](#3-source-only-projection)
- [4. Counts are observations, not capability boundaries](#4-counts-are-observations-not-capability-boundaries)
- [5. Independent replay and authority ceiling](#5-independent-replay-and-authority-ceiling)
- [6. Mandatory one-fault controls](#6-mandatory-one-fault-controls)
- [7. Current implementation and extension rule](#7-current-implementation-and-extension-rule)

## 1. Why this boundary is necessary

External databases supply assertions to validate, not unquestioned answers.
They cannot seed a source-blind category proposal. Explicitly source-informed
research has its own declared access and cannot be labelled source-blind;
its complete outputs still require ordinary exact verification. Parsing a
source never establishes its truth. Before a source-local candidate claims
that it represents the pinned external occurrence, distinguish three layers:

1. **authenticated source transport:** the exact files or responses that
   belong to the pinned source snapshot;
2. **source-only occurrence projection:** record, item, locator, raw bytes,
   parse state, and source assertions reconstructed from that transport; and
3. **validation-derived evidence:** exact invariants, mappings, fibres,
   comparisons, theorem certificates, and later product-side results computed
   by autoTQFT.

A generic envelope can be internally self-consistent while lying about the
snapshot or allowing layer 3 to change layer 2. Such an envelope is not an
authenticated source occurrence. Independent primary and replay
implementations do not repair this defect if both consume the same unattested
descriptor.

## 2. Required snapshot authentication

Every source-local session that claims a pinned occurrence must, before
emitting a candidate:

- bind the committed source registry entry and its source identity;
- verify the configured source root or capture against the complete portable
  tree/capture identity required by that registry;
- reject path traversal, symlink escape, missing required members, extra
  members where the snapshot contract is closed, and byte/hash drift;
- reconstruct source-item identities from the versioned domain separator and
  portable relative path rather than trusting caller-supplied IDs;
- bind every selected record back to its source item, locator, source identity
  assertions, parent relation, diagnostic links, and parse state; and
- keep operational absence distinct from a malformed snapshot and from a
  scientific source assertion.

Updating lengths and hashes inside a resealed generated universe is not
snapshot authentication. The configured source bytes must independently agree
with the committed pin.

Machine-local absolute paths are resolver inputs only. They never enter a
scientific identity, receipt, or portable artifact.

These bindings protect the named external evidence, not today's code or every
intermediate operation. Authenticate at the owning intake boundary and reuse
that checked input within the operation. Do not add producer-version locks,
new authority envelopes or repeated whole-snapshot hashing to ordinary
research merely because a downstream field is inspected.

## 3. Source-only projection

The source-local profile must use a projection that includes exactly the
source-layer fields required by its proposition. In particular:

- a based-ring or modular child record may retain its source locator, source
  item IDs, source identity assertions, parent IDs, diagnostics, and parse
  state;
- validation-derived `comparison_mappings`, inferred invariant values,
  candidate category IDs, and product comparisons must not enter the source
  occurrence identity or its native/source-local closure;
- whole-page and parsed-field evidence must have an explicit nonoverlapping
  raw-occurrence partition; and
- the selected source record and every reverse source-item attachment must
  agree exactly.

Changing a schema-valid validation-derived invariant while leaving source
bytes fixed must leave the source-only profile and its artifact closure
byte-identical. Removing a validation-derived artifact must not make a
source-only candidate scientifically false; at most it can affect a later
consumer whose proposition explicitly requires that derived artifact.

## 4. Counts are observations, not capability boundaries

Snapshot totals are exact regression sentinels for one pinned capture. They are
not parser, rank, multiplicity, record-count, time, RAM, or scientific
capability limits.

A session must recompute declared unresolved/present/absent counts from the
actual source items and records and require exact agreement. It must not demand
that unrelated unresolved counts equal zero. Adding an honestly classified,
unrelated unresolved source occurrence may change the snapshot census, but it
must not disable a scientifically independent supported lane or change an
existing source-only profile.

## 5. Independent replay and authority ceiling

Where independent replay is claimed, the two paths must separately:

- authenticate the same pinned snapshot;
- reconstruct the source-only projection;
- parse the selected source fields; and
- verify the exact occurrence/record joins.

They may share only audited transport, canonical content-addressing, and
snapshot-validation primitives. They must not share the scientific parser or
theorem result whose independence is claimed.

Recorded producer bytes remain required and authenticated by their artifact
reference. They need not equal today's producer implementation. Independently
reconstructing every declared source item does not prove that the recorded
program executed; missing or tampered recorded bytes still fail the closure.

Passing this boundary establishes only that the process reconstructed the
pinned source occurrence losslessly under the declared profile. It does not
establish:

- source truth or source correctness;
- category existence, identity, or equivalence;
- native-profile reproduction by the source-blind product;
- an external-database error;
- a record disposition;
- external-union completeness; or
- admission, release, writer, product, novelty, census, or genesis authority.

Those conclusions require their own exact propositions and independently
replayed evidence.

Semantic layers do not require separate stored workflows. The Kac adapter
authenticates the original capture and directly builds its derived comparison
fields with per-field provenance; a second parser independently reconstructs
them from the transcripts. No intermediate validation-cache database is needed.
Printed decimal S and central charge do not thereby become exact source data.

## 6. Mandatory one-fault controls

At minimum, each applicable source adapter must cover:

1. source bytes changed and the generated universe consistently resealed while
   the committed snapshot identity is retained: reject;
2. source-item ID changed together with all record references: reject;
3. locator, source identity assertion, parent, diagnostic, or parse-state
   mutation under a resealed universe: reject;
4. cross-record or wrong-source attachment, including reverse item linkage:
   reject;
5. validation-derived mapping or invariant changed under a valid reseal:
   source-only profile and closure remain byte-identical;
6. validation-derived mapping artifact removed: source-only reconstruction
   remains valid when that mapping is not part of the proposition;
7. unrelated unresolved record/item added with exact summary counts:
   existing selected output remains byte-identical;
8. missing configured source root or unreadable required file: operationally
   unavailable, not rejected source science;
9. path escape or malformed snapshot contract: rejected, not operationally
   unavailable; and
10. any authority bit promoted by the source-local layer: reject.

These controls test semantic separation, not only stale content hashes. Each
mutation must be resealed far enough that a shallow ID check would otherwise
accept it.

## 7. Current implementation and extension rule

The retained AnyonWiki exact `S+h` source-occurrence path implements this
boundary by authenticating the configured pinned tree, reminting source item
identities, rebuilding source-only record projections, excluding
validation-derived comparison mappings, and independently replaying selected
occurrences. The completed 353-page page-science experiment demonstrated the
same separation for character tokens, `SL2Z` availability, and
categorification prose; its executable harness is retired, while its bounded
observation remains in the ledger and producing Git revision. These counts are
snapshot facts only, and all stronger authority remains false.

GHY and Kac use different transport forms, but the same layer separation
applies. A contributor extending any external lane must first identify the
source transport, source-only projection, and validation-derived artifacts in
that lane. If they cannot be separated mechanically, the correct result is a
typed unresolved design boundary—not a best-effort source profile.

The current source-native AnyonWiki interpreters also exclude derived mapping
descriptors from their returned records and no longer resolve derived files.
Changed, consistently resealed comparison values and missing comparison files
leave all five focused source projections unchanged; comparison consumers
still reject stale or missing required artifacts. The complete intake retains
independent source-universe replay before interpretation. Inventory shape
validation alone neither authenticates source extraction nor proves membership.
See the [complete extraction and replay qualification](../reports/theory-search-campaign-review-2026-09-22.md#source-extraction-without-temporary-replay-artifacts).
