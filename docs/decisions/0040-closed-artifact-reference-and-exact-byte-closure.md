# 0040 — Closed artifact references and exact-byte closure

**Status:** accepted human science-and-efficiency decision, 2026-08-01;
candidate contract, adversarial implementation, durable physical archive,
guarded-writer boundary review, actual-old/current complete-envelope A1
differential, and scoped independent old-A1 exact-byte replay completed;
current candidate scalar/A1 independent replay completed; immutable rule
release, product writer implementation/activation, migration, and genesis use
deferred

**Decision handle:** `CR-1`

**Builds on:**
[ADR 0023](0023-collision-safe-canonical-scientific-identity.md),
[ADR 0028](0028-normalized-immutable-claim-ledger-and-assembled-view.md),
[ADR 0032](0032-artifact-role-cardinality-and-coalescence.md), and
[ADR 0039](0039-solver-verifier-execution-contract-and-lossless-proposal-accounting.md)

**Pre-decision audit:**
[successor reference and replay-complexity pre-audit](../reports/successor-reference-and-replay-complexity-pre-audit-2026-08-01.md)

## Context

The ADR 0039 proposal and receipt path removes repeated category algebra when
an exact child, pair, family, quotient, state fold, or assembly consumes the
proper frozen parent receipt.  The candidate Atlas persistence path still
places a complete canonical identity envelope inside every logical reference.
Successive support, assurance, receipt, manifest, state, and assembly records
therefore traverse the same immutable subobjects once per logical occurrence,
even when the physical DAG codec stores each distinct envelope only once.

That representation is scientifically complete but does not scale as the
production boundary.  Its canonicalization cost follows the number of paths
through the expanded logical tree rather than the number of distinct artifact
nodes and dependency occurrences.  Local streaming changes can reduce a
temporary allocation while retaining the repeated traversal, and may trade
time for space without repairing the representation.

ADR 0023 already permits an exact reference either to embed the expected
identity envelope or to resolve it through a released content-bound closed
registry.  ADR 0028 likewise requires complete resolvability and exact bytes,
not recursive duplication inside every record.  The scientific choice is
therefore between two forms of exact self-containment, not between full
evidence and a hash-only approximation.

## Decision

### D1 — The resolved closure, not a detached record, is authoritative

The authoritative unit is the conjunction of:

1. one exact record or declared root set;
2. one immutable dependency-closed manifest;
3. every exact artifact byte sequence named by that manifest; and
4. the released profile registry and validators that interpret those bytes.

A compact record without that complete closure is unresolved.  Structural
parsing of such a record grants no scientific verdict, identity equality,
admission, writer, or product authority.  Every authority-bearing consumer
must require a resolved-closure capability rather than accept a detached
record or digest.

### D2 — Compact references retain exact byte obligations

A compact reference binds at least the typed artifact identity, artifact
schema, media type, exact byte count, and complete content digest.  These
fields locate and integrity-check the artifact; they do not replace it.  The
closed bundle retains the exact referenced bytes and the resolver compares
those bytes after every equal-address hit.

No artifact identifier, content digest, byte count, fingerprint, or manifest
membership decides category equivalence, scientific truth, or product
uniqueness.  Those decisions remain with their released exact validators and
equivalence rules.

### D3 — Validation is profile-specific and registry-bound

Every artifact schema and dependency role is selected by a released,
content-bound registry.  Callers cannot supply an unregistered schema,
media-type interpretation, validator, dependency extractor, or edge role.

Exact JSON artifacts are parsed with duplicate-key rejection and must have the
required canonical byte spelling.  Source files, TOML manifests, proof output,
binary evidence, and other non-JSON artifacts retain exact bytes and use their
own registered profile validator.  There is no universal rule that attempts to
parse every artifact as JSON.

The registry also binds the artifact's internal identity rule where one
exists.  An outer reference whose bytes pass a digest check but fail the
registered internal document identity is rejected.

### D4 — Closure preserves dependency occurrences and scientific roles

The manifest declares a nonempty exact root set, one assignment for every
artifact identity, and every typed dependency occurrence.  The resolver
extracts dependencies from each validated artifact and requires exact equality
with the manifest graph.  It rejects missing nodes, unregistered or mistyped
edges, cycles, duplicate assignments, duplicate occurrence keys, and
unreachable extras.

"Store each artifact once" means once per exact artifact identity in the
artifact table.  It does not coalesce distinct scientific roles, origins,
evidence occurrences, proof paths, or logical records merely because their raw
bytes agree.  Repeated references remain explicit typed occurrences.  Optional
physical byte interning has no logical or scientific effect.

### D5 — Equal-address unequal-byte events fail closed and preserve both sides

An equal artifact identity with unequal exact bytes is an integrity collision.
The resolver or writer must retain both attempted byte sequences in a
quarantine-capable result, publish no root, and stop the affected release
obligation.  A map insertion, last writer, first writer, schema preference,
second digest, or probabilistic argument cannot choose one side.

An equal address with equal bytes is one immutable artifact assignment and may
be reused by multiple dependency occurrences.  Supplying that assignment
twice in one canonical manifest is still a duplicate-assignment error rather
than a second scientific object.

### D6 — Resolver reuse is transaction-local and is not independent evidence

One process-local resolver may validate and intern an immutable artifact once,
then reuse that resolved capability for every exactly matching occurrence in
the same closure.  It may not reuse a capability across changed bytes,
profile registry, validator/component closure, runtime contract, proposition,
or assurance binding.

Resolver reuse only avoids repeated byte loading, parsing, and structural
validation.  It never turns one mathematical computation into two evidence
paths.  Required independent verification and release replay run in a fresh
process with their distinct implementation binding and reconstruct the closure
from exact bytes without consuming the first process's verdict or cache.

### D7 — The candidate must improve the representation without weakening work

For one immutable closure, the target complexity is linear in the total
distinct artifact bytes plus the number of artifact nodes and dependency
occurrences.  Each artifact is content-checked and profile-validated once per
resolver; each dependency occurrence is visited once.  State, assembly, and
the guarded writer perform no category algebra.  One category proposition may
be reused only under ADR 0039's complete binding key.

This is not a memory target, resource threshold, heuristic prune, hidden
truncation, or time-for-space substitution.  The implementation may keep the
resolved closure in memory when that is faster.  Optional streaming or
sharding must preserve the same exact semantics and cannot become a reason to
repeat substantial computation.

### D8 — Persistence uses coarse scientific transaction boundaries

The durable path persists validated artifact bytes before publishing the root
manifest.  It batches at solver-return, verification-session, or release
transaction boundaries rather than writing an inner-loop event for every
algebraic operation.  Interrupted work without a published root remains an
incomplete non-verdict transaction; it cannot be mistaken for a closed
manifest.

A future physical layout may shard a large bundle, but the final root must
still flatten to and validate the complete exact logical closure.  Physical
sharding, file names, databases, and caches have no scientific authority.

### D9 — Existing candidate identities remain historical differential oracles

CR-1 does not reinterpret any complete-envelope identifier or existing
candidate schema.  New record identities use new versioned profiles.  The
complete-envelope A1 vertical remains a byte/content differential and
fresh-replay oracle until the compact path proves unchanged mathematical
receipts and complete logical roundtrip.

Because no successor writer or product activation exists yet, this decision
does not authorize an in-place product migration or remint.

### D10 — Acceptance authorizes a candidate boundary, not release

The authorized first implementation is a proposal-only closure-manifest
schema, a process-local resolver, and adversarial controls.  It has no solver,
verifier, equivalence, admission, writer, database, or product authority.

Guarded-writer work begins only after the candidate proves exact closure,
profile binding, collision quarantine, order independence, crash ordering,
and unchanged N-to-F-to-R receipt semantics.  Immutable rule release and
product activation remain separate human reviews.

## Rejected alternatives

- **Keep recursively expanded reference semantics as the production path:**
  scientifically complete, but canonical work follows repeated logical paths
  and the observed successor vertical shows that local constant-factor changes
  do not close the scaling wall.
- **Compact only state and assembly:** leaves the repeated support, assurance,
  receipt, and manifest expansion intact and creates two reference models.
- **Detached hashes without a closed exact-byte bundle:** cannot replay the
  claim, detect an unavailable artifact, or satisfy ADR 0023 collision rules.
- **Parse every artifact as canonical JSON:** rejects legitimate non-JSON
  component and evidence bytes and confuses byte integrity with one format.
- **Deduplicate logical artifacts solely by equal raw bytes:** can erase roles,
  origins, occurrences, and independent evidence paths.
- **Treat a resolver cache as independent replay:** repeats one implementation
  state and does not supply independent scientific evidence.
- **Build a storage service, scheduler, or distributed content store in the
  first slice:** those are not needed to prove this boundary and would expand
  the implementation before its scientific contract is tested.

## Required evidence before immutable release

1. exact schema and canonical-byte vectors for records, registry, manifest,
   and artifact assignments;
2. missing, extra, duplicate, cyclic, mistyped, unknown-profile, and
   noncanonical-artifact rejections;
3. equal-address unequal-byte collision evidence that retains both sides and
   publishes no root;
4. order-independent manifest identity without loss of dependency
   occurrences or scientific roles;
5. exact logical roundtrip against the complete-envelope A1 closure;
6. one ordinary category and one symmetry proposal vertical through the same
   resolver boundary;
7. unchanged N-to-F-to-R mathematical receipts with one C4 parent evaluation;
8. state and assembly projection with zero category-algebra callbacks;
9. fresh independent replay that consumes exact bytes but no transaction
   cache or prior verdict; and
10. crash-ordering, idempotence, and collision-quarantine controls before any
    guarded writer review.

## Candidate implementation checkpoint — 2026-08-01

The first authorized candidate boundary is implemented in
`prototype/closed_artifact_closure.py` with separate exact profile-registry and
closure-manifest schemas.  Its focused controls establish:

- exact-JSON and opaque non-JSON profile separation;
- one exact assignment per artifact identity while retaining every dependency
  occurrence and equal-byte artifact with a distinct logical identity;
- missing, corrupt, extra, duplicate, cyclic, mistyped, noncanonical, and
  unreachable closure rejection;
- equal-address unequal-byte collision output that retains both byte inputs
  and publishes no root;
- order-independent manifest identity and one validation per artifact per
  resolver;
- fresh-resolver revalidation without cache promotion to independent evidence;
  and
- iterative validation of a 2,000-node chain without a recursion-depth bound.

`prototype/solver_verifier_cr1_adapter.py` then consumes the existing ordinary
category and A1 symmetry proposal batches and receipts.  During closure, the
solver, constructor, primary verifier, and dependent-child verifier entrypoints
are replaced by fatal controls.  The ordinary F-parent/R-child chain preserves
both receipt byte strings and exactly one C4 parent predicate; the symmetry
path preserves its direct braided receipt.  Neither path invokes category
algebra during closure or changes the immutable proposal bundles.

This checkpoint initially used a nonserializable proposal-only compilation of
observed profile descriptors to local callbacks.  It deliberately had no
released validator-component binding and no scientific authority.  The later
fixed-registry hardening below supersedes that input-derived compiler before
any release or product use.  At this first checkpoint, the complete-envelope
A1 differential, RuntimeContract/component binding, durable archive,
state/assembly projection, crash-safe writer evidence, and immutable activation
were still open.

### Post-acceptance science-first hardening

A second audit of the actual adapters rejected several checks that were only
set-level rather than occurrence-exact.  The candidate now requires each
proposal-bundle origin to belong to the exact proposal row that names it; its
solver index and raw origin identity must select one distinct row of the
producer output; and the selected row's canonical proposal bytes must equal
the archived proposal bytes.  Every producer row is accounted exactly once.
Exchanging two valid origins between two valid proposals is therefore a
mechanical rejection even though the two origin-ID sets remain equal.

The adapter also binds the outer artifact schema and media type for every
bundle, origin, proposal, receipt, parameter, and ruleset reference instead of
accepting a correctly parsed document under the wrong logical type.  The
scalar category route fixes its N-only, F-parent, and parent-receipt request
closure and its primary/dependent receipt profiles.  The A1 route fixes its
parameter/ruleset/primary-output closure.  Their C0/C4/C5 predicate DAGs and
receipt bytes remain unchanged, and the full existing category-plus-A1
vertical still passes with solver, constructor, and verifier entrypoints
disabled during closure.

The public candidate entrypoints and root schemas now say `scalar category`
and `A1 symmetry` explicitly.  This is a capability declaration, not a
permanent scientific restriction: matrix presentations and additional
symmetry families require their own registered profiles and tests rather than
being silently treated as covered by these two routes.  This hardening did not
by itself close the RuntimeContract/component binding, independent replay,
state/assembly, archive, writer, or activation obligations.

The passing real scalar and A1 closures were then audited as data, but their
observed edges were not retained as runtime policy.  Their reviewed scientific
and route universe is a fixed proposal-only registry of 23 artifact schemas
with explicit media interpretations and role-to-target sets.  The later
runtime integration adds five interface-only schemas—the CR-1 RuntimeContract,
two typed runtime-bound roots, receipt state, and receipt assembly—for 28
profiles in the compiled registry.  Those five additions do not expand the
category or symmetry-family capability.  Category and A1 closures name the
same immutable registry identity regardless of which artifacts appear in one
transaction.  A crafted origin that presents an NF object as a producer output
is rejected instead of teaching the registry a new allowed target.  An
unregistered profile produces a typed unsupported capability with no root and
no scientific verdict; it is not a claim that the underlying category is
invalid.

The fixed callbacks also validate the complete scalar N/NF/NFR scope, full
outer producer-output contract, complete verifier-implementation body,
expected logical component set, source media profile, and each component's
content-bound logical identity.  The real scalar N-to-F-to-R plus A1 vertical
passes with unchanged receipt bytes and fatal category-algebra entrypoints
during closure.  The compiled registry maps, frozen descriptors, resolved
reference table, and resolved byte table are now mechanically immutable in
addition to being noncopyable and nonserializable.  At that sub-checkpoint its
callbacks and exact source bytes were not yet bound through the single
RuntimeContract/component registry.  The successor checkpoint below adds that
candidate binding without granting release or scientific authority.

The adapter's former two-step path validated every immutable artifact while
building the manifest and then immediately repeated the same work in a
resolver.  The atomic candidate now constructs the resolved capability from
the builder's already validated transaction index.  Its manifest and
canonical assignments are byte-identical to the two-step path.  An explicit
later call to the public resolver still rechecks every byte, profile,
dependency occurrence, and graph edge, so fresh replay and independent
evidence semantics are unchanged.  This removes duplicate work rather than
exchanging time for space or weakening a check.

The fixed profile/component candidate must extend the single RuntimeContract
and component-registry architecture accepted by ADR 0038.  A parallel CR-1
release registry with independent authority would create two validator
universes and is not an acceptable shortcut.  While the expanded-envelope
differential was running, it retained the pre-change RuntimeContract bytes as
its oracle; the content-bound remint began only after that result was frozen.
The oracle's bound runtime/component sources were not changed under the live
computation.

The next integration sequence is therefore fixed:

1. freeze the expanded-envelope result, exact logical closure, and diagnostic
   resource trace without turning its runtime into a threshold;
2. enumerate the complete scalar-category and A1 artifact/profile/role
   universes from the passing closures, then review and freeze them rather
   than deriving allowed validators from each input batch;
3. bind those fixed profiles, validator entrypoints, dependency extractors,
   schemas, and complete source-component bytes through the existing
   RuntimeContract/component registry, with unknown profiles remaining a
   typed non-verdict capability residual;
4. repeat the unchanged-receipt and exact logical-content differential in a
   fresh process;
5. project only resolved receipts and typed dependencies into state and
   assembly, with fatal category-algebra controls; and
6. review durable ordering, idempotence, and collision quarantine before any
   writer implementation or immutable activation decision.

Steps 1 and 2 are complete for the explicitly scalar-category and A1 scopes.
The pre-change complete-envelope A1 differential passed after
47,118.08 seconds with its exact test, RuntimeContract, and component roots
frozen in the [oracle report](../reports/expanded-envelope-a1-oracle-freeze-2026-08-02.md).
Its resource trace is diagnostic only and creates no runtime or memory
threshold.  The old oracle bytes were not changed while it ran.  The successor
below implements steps 3--5 at candidate scope inside the existing authority
architecture.  The step-4 run establishes a fresh process with no parent
capability or cache; it does not claim the distinct implementation required
for independent evidence.  The existence of the step-5 candidate neither
waives that stronger obligation nor authorizes archive/writer work.  This
freeze grants no released admission, writer, product, or immutable-rule
authority.

### RuntimeContract integration pre-audit

The current expanded-envelope RuntimeContract binds repository-relative paths,
content digests, registry identities, and scoped component identities, then
rereads the named repository files during validation.  That is the frozen
oracle's existing runtime semantics and must not be changed underneath its
live computation.  A path-plus-digest binding by itself, however, is not the
closed exact-byte bundle required by CR-1 D1.

The compact successor must therefore make the selected RuntimeContract,
profile registry, validator and dependency-extractor implementations,
schemas, and every source-component byte sequence reachable artifacts in the
same manifest.  Repository-relative paths may remain portable logical names,
but the manifest must contain typed references and exact assignments for the
bytes; it cannot rely on a checkout as an unstated external store.  The
RuntimeContract and existing component registry select the only allowed
implementations, while the CR-1 resolver proves that their exact bytes are
present.  Neither layer becomes a second scientific authority.

Consequently, adding only new digest fields to the current RuntimeContract
would be insufficient.  The post-oracle remint must version the compact root
or runtime binding as needed, preserve the pre-change bytes as a differential
oracle, and add adversarial controls for missing implementation bytes,
implementation-reference substitution, unreachable source extras, and
RuntimeContract/profile-registry disagreement before state or assembly work.

This order does not make scalar or A1 coverage permanent.  Each additional
matrix or symmetry-family profile extends the reviewed registry and must pass
the same exact-closure and fresh-replay obligations.

### Runtime-bound receipt-state checkpoint — 2026-08-02

`prototype/atlas_validator_component_registry_v14.py` registers exactly one
scalar/A1 CR-1 profile compiler and binds its complete selected source closure.
`prototype/atlas_validator_component_effective_v14.py` incorporates that scope
without changing the v13 predecessor, and
`prototype/atlas_runtime_contract_v2.py` binds the frozen v1 oracle, effective
v14 component, fixed 30-profile registry identity, and every selected
implementation/schema byte as compact references with exact assignments.
There is no caller-selected callback and no parallel scientific authority.

`prototype/solver_verifier_cr1_runtime_adapter.py` consumes the already issued
ordinary scalar F-parent/R-child or A1 receipt and constructs one closure whose
root is receipt assembly.  Receipt state contains only exact receipt
references, the typed parent edge when present, and the runtime-bound route
root.  Assembly checks those counts and bindings but has no current-view,
admission, writer, or product authority.  Fatal controls on the solver,
constructor, and object-verifier entrypoints prove that closure, state, and
assembly perform zero category-algebra evaluations; the original receipt byte
strings are unchanged.  Missing source bytes, source substitution,
RuntimeContract/profile disagreement, unsupported scope, and authority
mutations fail closed.

This completes candidate implementations of sequence steps 3--5.  The scalar
and A1 closures are transported together as one canonical exact-byte request
to a new interpreter, with no temporary files or operational timeout.  No
process-local capability or prior verdict crosses the boundary.  The child
recompiles the fixed registry, resolves both manifests, and returns exact
assembly, state, runtime-root, legacy-root, and receipt bytes; every returned
byte sequence equals its parent assignment.  Category-algebra entrypoints are
fatal in the child.  The replay receipt explicitly records
`independent_implementation = false` and `independent_evidence = false`.

Thus the no-parent-cache fresh-process differential in step 4 is complete, but
required evidence item 9's genuinely independent implementation remains open.
The executed complete-envelope A1 differential through the new boundary,
released component/runtime authority, and immutable activation also remain
open.  The
later guarded-writer boundary review is recorded below.  Matrix and
additional-family profiles are named capability
extensions, not implicit blockers for releasing the explicitly scalar/A1
component scope; they remain global Atlas requirements where the selected
claim needs them.

### Durable archive checkpoint — 2026-08-02

`prototype/closed_artifact_archive.py` implements sequence step 6's physical
persistence boundary.  It freshly resolves the supplied closure, writes and
fsyncs every content-addressed object, fsyncs the object directory, reloads
those physical bytes, and replays the complete exact closure before atomically
linking the manifest root last.  It then fsyncs the root and archive
directories and reloads the published closure.  File names and paths remain
operational layout details; the manifest and exact bytes retain all logical
authority.

An interrupted transaction with no published root is an incomplete
non-verdict.  Exact retry fills or reuses its objects and is idempotent.
Focused controls interrupt after the first object, immediately before root
publication, and after the root link but before its directory fsync.  Each
retry reconstructs the same exact closure.  Equal-address unequal-byte input
retains both byte sequences in a durable quarantine and publishes no root.  A
missing or changed member beneath an already published root is likewise
quarantined as corruption and is never silently repaired.

`prototype/solver_verifier_cr1_archive.py` resolves the only permitted profile
compiler through effective v14, requires RuntimeContract/component/registry
agreement, and accepts only the runtime-bound scalar-category or A1 receipt
assembly roots.  Both real closures persist and reload with identical root,
state, assembly, and receipt bytes while category-algebra entrypoints are
fatal.  RuntimeContract v2 binds the archive implementation and its schemas as
exact source components, so a checkout cannot silently substitute the
persistence semantics.

This checkpoint grants physical archive persistence authority only.  It has
no scientific-validity, admission, guarded-writer, product, independent-
implementation, independent-evidence, release, or immutable-rule authority.
It makes guarded-writer design review eligible under D10; it does not
authorize or implement a product writer.  At this checkpoint the remaining
scalar/A1 component obligations were the complete-envelope differential
through the new boundary, a genuinely distinct replay implementation,
released component/runtime authority, and human immutable activation.  The
later checkpoints below supersede the first two items at their stated scopes.

### Guarded-writer boundary review — 2026-08-02

The subsequent
[guarded-writer boundary audit](../reports/cr1-guarded-writer-boundary-audit-2026-08-02.md)
closes the component-local integration review without granting writer
authority.  A durable CR-1 root is an exact proposal/receipt archive, not a
dependency-closed admitted current view.  It lacks released admission,
validity/lifecycle event heads, post-admission availability and policy folds,
exact category-canon membership, conflict-free common assembly, and an
independently replayed release scope.  Feeding it directly to a product writer
would incorrectly promote persistence to scientific authority.

The single common guarded writer from ADRs 0028, 0038, and 0039 remains the
only product path.  No CR-1-, symmetry-, canonicalization-, or support-specific
writer is permitted.  The CR-1 component can therefore complete exact-byte
qualification independently while continuing to deny admission and writer
authority.  Successor receipt-to-record adaptation, released admission,
category identity/equivalence, event/current-view semantics, common assembly,
no-write writer differential, and actual product activation remain global
Stage-I gates rather than scalar/A1 profile-component blockers.

### Complete-envelope differential harness checkpoint — 2026-08-02

The old expanded assembly is not treated as one opaque CR-1 leaf.
`prototype/complete_envelope_cr1_bridge.py` retains every distinct valid
canonical identity once, every identity/reference occurrence and typed edge,
and reconstructs the complete expanded canonical byte stream.  Its two
transport-only profiles increase the fixed registry from 28 to 30 without
widening scientific or symmetry-family coverage.

`prototype/complete_envelope_a1_oracle_capture.py` checks the frozen source
hashes, observes exactly one existing final assembly only after the unchanged
oracle returns normally, and performs no inner-loop persistence or operational
timeout.  `prototype/complete_envelope_a1_fresh_replay.py` now makes the
fresh-process statement mechanical: the public path spawns a new interpreter,
and a same-process call cannot issue that claim.  The child reloads the durable
closure and compares every reconstructed canonical byte, while explicitly
denying independent-implementation and independent-evidence status.

The scientific crosswalk validates the frozen seven-record assembly and its
N-to-F-to-R claim chain.  Under only `0 -> g0`, `1 -> g1`, it compares the
complete fusion tensor and the exact F=-1 and R=+i logical identities with the
current A1 presentation.  The current receipt itself must prove contract,
fusion coherence, and braided coherence.  The result does not transfer the
old based-ring canonicalization, assurance/admission, state, or assembly
semantics to the current receipt and claims neither total equivalence nor a
category census.

The same fresh child extracts the small old N/F/R projection, avoiding a
second materialization of the expanded assembly.  Cheap exact crosswalk checks
precede the larger current Runtime closure.  The real current-side
proposer/verifier, crosswalk, Runtime-bound closure, fresh interpreter replay,
and durable archive composition pass under profile registry
`2c82ab2b55a7d0b10eddfe43ee8172cec0694d31fbde0fce116a9e607d75e262`,
v14 `4ed5662be779ea5606c60c09f3bd2595192e2f12b43bba9ba2ff9984f44a3cfb`,
effective-v14
`5406ec1c0b62b5760426d54165142960f8a1e21aeff5bcba71661f96a54abad2`,
and RuntimeContract-v2
`cbcae466278f639e33e110f09df45e22407e599323abade005789fbc9eaceb68`.

The actual frozen-oracle capture and combined differential subsequently
completed under these final bytes without a timeout.  The canonical result
`complete-envelope-a1-differential-sha256-048826618488a2fbd708238f102d44bd576d4cf9fe5804e1baf0588f118d5961`
records `EXACT_COMMON_PROPOSITION_AGREEMENT` for only the declared A1 level-1
N/F/R and local-coherence scope.  The frozen `6,942,387,135`-byte assembly was
compared completely, and the current 93-artifact Runtime archive replayed with
zero category-algebra evaluations during closure.  The exact execution
evidence and nonclaims are recorded in the
[execution report](../reports/complete-envelope-a1-cr1-differential-execution-2026-08-03.md).
A separately bound standalone Julia implementation subsequently closed the
distinct old-archive exact-byte gate at only its declared closure/round-trip
scope; see the
[independent replay execution report](../reports/complete-envelope-a1-independent-replay-execution-2026-08-03.md).
The successor implementation and execution below subsequently closed the
remaining fixed-profile/current-A1/ordinary-scalar candidate-evidence gate.
Released component/runtime and environment authority and human immutable
activation remain separate gates.

### Independent old-A1 replay checkpoint — 2026-08-03

The standalone Julia receipt
`complete-envelope-a1-independent-replay-sha256-76df79cf5608ff11c5b337b772d7acf9028d064d76192b81d7175602c8e89784`
binds its own exact parser, canonical emitter, bridge/Runtime/source-profile
validators, execution driver, schema, Julia project/manifest, runtime binary
and sysimage, frozen manifest/root/registry/Runtime IDs, and oracle count and
digest.  It imports no Python implementation, consumes no caller handler,
parent capability, prior verdict, prior receipt, or scientific cache, and
reconstructs the old archive from immutable bytes in a fresh interpreter.

The implementation independently resolved 121 artifacts and 586 dependency
occurrences, reconstructed 58 identity nodes, separated the one root-direct
identity occurrence from all 524 closure identity-dependency occurrences,
and compared all 6,942,387,135 bytes exactly.  It grants independent evidence
only for the old CR-1 closure/round-trip proposition.  Category algebra,
scientific truth, equivalence, category identity, admission, writer, product,
and release authority all remain false.

The old archive exercises only the two bridge profiles, the frozen
RuntimeContract profile, and five opaque source profiles.  The other 22 fixed
profiles remain typed unresolved in that historical implementation.  The old
driver remains bound to those original committed bytes rather than being
silently advanced to a successor reader.

### Independent fixed-profile and route replay checkpoint — 2026-08-03

A successor source-bound Julia implementation now independently validates all
22 exact-JSON profiles, exact embedded compact-reference assignments,
independently extracted typed dependencies, and the scalar/A1 cross-document
route relations.  Fresh processes published current-A1 receipt
`cr1-independent-archive-replay-sha256-2cb8d39be4945dd268fa275f3ebbffeed037297ce484f73a73286b7f4aa2c98c`
and representative-scalar receipt
`cr1-independent-archive-replay-sha256-5063cfc2ba4dfd8af72b5e5151884ed69a7c6ee76f70195a8a44e5a94a928568`.

These final receipts additionally bind the route-selected receipt set and
role mapping to the compact state, reconstruct every typed parent edge from
the resolved receipts, require exact state/assembly accounting, and require
the assembly to be the sole manifest root.  Thus individually valid route,
state, and assembly documents cannot be recombined into an inconsistent
closure.

Because exact polynomial irreducibility is checked through Nemo/FLINT, valid
executions disable Julia compiled modules and package images, bind the exact
source trees of all nine loaded external packages before module loading and
after replay, and record and remeasure the Julia executable, sysimage, and six
loaded native algebra libraries.  These bindings are path-free in the
receipts.

The current-A1 and scalar targets jointly exercise 28 registered profiles;
the historical old-A1 replay exercises the two transport profiles absent
from those Runtime closures.  A mechanical set equality checks that the
three-target evidence set covers all 30 fixed descriptors.  See the
[fixed-profile replay report](../reports/cr1-independent-profile-union-replay-2026-08-03.md).

This closes fixed-registry implementation and execution coverage at the two
declared archive/profile/route scopes.  It does not recompute category
algebra and grants no scientific verdict, equivalence, category identity,
admission, release, writer, or product authority.  Claim-selected future
matrix-family set/equivalence profiles are extensions rather than silently
covered by this fixed registry.

### Current-byte transaction qualification and released identity decision — 2026-08-06

Successor admission now rejects malformed deterministic joins before any
expensive scientific replay while retaining every replay on the valid path.
One process-local validation session is bound to its issuing process and may
reuse only an exactly equal RuntimeContract and admission proof DAG inside one
transaction. Equal-address unequal-byte inputs fail closed, and a fresh
session still performs a fresh validation. The A1 construction path has a
still narrower one-use permit: it consumes one exact fresh independent-C7
observation only for the immediately following construction binding in the
same process, manifest and resolved closure. It is nonserializable, cannot
cross closures or processes, and supplies no second independent evidence.

The resulting current-byte scalar/A1 70-profile vertical passed in 7,130.36
seconds with maximum RSS 1,143,357,440 bytes and zero recorded swaps. Both
routes completed candidate F and joint-F/R admission, exact SP2 membership,
and independent complete C7 replay. The A1 path then consumed its one-use
observation and completed receipt replay and MC-5 projection while every
category-algebra entrypoint was fatal. A separate focused independent-C7
execution passed in 374.67 seconds with maximum RSS 1,102,184,448 bytes and
zero recorded swaps. These measurements are diagnostics, not limits. The
result grants no C8, global-quotient, current-canon, uniqueness, release,
writer or product authority.

The human release-identity decision is now accepted: every authoritative
released successor record will use a newly versioned v2 identity. Its body
must bind one complete immutable `candidate-evidence-manifest@v1` and the
released rule, component, runtime, environment and replay basis that justifies
promotion. That manifest closes over the original mixed-version candidate
objects; it does not relabel them all as v1. Every candidate identity remains
historical evidence and must never be reinterpreted, mutated or promoted in
place. Reminting the released record does not authorize skipping the
claim-required fresh release
replay, and downstream exact-byte reuse does not become independent evidence.
This decision authorizes implementation of the v2 boundary; it does not by
itself release a rule, record, current view or writer.

The human C7-reuse decision is also accepted. After one complete fresh
independent-C7 replay, the immediately following A1 construction binding may
atomically consume exactly one nonserializable observation only in the same
process, for the same manifest bytes and the same resolved closure object.
The observation cannot be constructed, copied, persisted, consumed twice or
used across a process, closure, level or claim. Any mismatch rejects rather
than silently falling back. A fresh release process and every genuinely
independent evidence path still replay C7 from exact bytes. Repeating the same
implementation inside one transaction is not a second independent result;
the accepted one-use rule removes only that duplicate execution and changes
no proposition, quantifier, receipt byte or authority.
