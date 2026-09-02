# 0043 — Exact authority projection and four-closure release unit

**Status:** accepted human release-unit architecture decision, 2026-08-08;
authority-free successor implementation authorized; post-freeze provenance
wording amended 2026-08-13; executable-retention wording reconciled with
ADR 0053 on 2026-09-02; immutable rule release, out-of-package trust selection,
current-view, writer, product, external-union, and genesis authority deferred

**Decision handle:** `SCA1-RU-A`

**Builds on:**
[ADR 0037](0037-certificate-backed-based-ring-canonicalization-release-architecture.md),
[ADR 0038](0038-versioned-successor-claim-runtime-and-admitted-support-records.md),
[ADR 0040](0040-closed-artifact-reference-and-exact-byte-closure.md), and
[ADR 0042](0042-released-scalar-a1-category-identity-membership-and-assurance.md)

**Pre-decision audit:**
[scalar/A1 route-scoped immutable release-unit decision audit](../reports/scalar-a1-route-scoped-immutable-release-unit-decision-audit-2026-08-08.md)

## Context

ADR 0042 accepts the first scalar/A1 scientific release slice but deliberately
leaves its physical release unit undecided. The current candidate Runtime line
is not that unit: Runtime-v12 imports Runtime-v11, which imports the broader
Runtime-v10 category-v2/matrix candidate line. Effective-v25 also retains a
substantially wider scope and implementation inventory than the selected
scalar/A1 qualification capability. Exact co-presence is useful development
evidence, but it neither proves that dormant implementations cannot influence
an authority-bearing execution nor makes unfinished matrix requirements part
of the accepted scalar/A1 proposition.

The choice is therefore not whether to preserve stronger code. All candidate
matrix, multiplicity, full-ideal, census, and symmetry work remains preserved.
The choice is which exact implementation and evidence closure may influence or
authorize the first immutable scalar/A1 scientific records.

## Decision

### D1 — Release authority is the exact projection of the accepted claim

The first scalar/A1 release unit uses an exact authority projection. Its
authority-acceptance surface contains every capability required by ADR 0042's
accepted scalar/A1 proposition and no capability for an unselected matrix,
census, novelty, current-view, writer, product, external-union, or genesis
claim.

This is a claim-calibration rule, not a file-count or resource target. A
shared source file remains in the trusted closure whenever it can influence a
selected execution. A separately callable repository function need not be
made impossible to invoke; its output must be unable to acquire released
authority except through the sealed accepted surface.

### D2 — Four distinct closures are derived and checked

The release unit separately derives:

1. the **authority-acceptance graph**: every Runtime root, component, profile,
   claim, assurance, and writer-facing acceptance edge that can authorize a
   released record;
2. the **execution-influence graph**: every import, initialization, shared
   state, resolver, callback, fallback, and call path that can affect selected
   execution;
3. the **exact source-byte closure**: every implementation, schema, runtime,
   environment, and dependency byte sequence required by the first two
   graphs; and
4. the **artifact and typed-occurrence closure**: every exact scientific
   artifact and every distinct dependency, role, assurance, route, and origin
   occurrence required by the selected proposition.

No one graph substitutes for another. A source scan does not prove authority
non-reachability, a runtime trace does not prove absence of an unexecuted path,
and a profile count does not prove any closure.

### D3 — Human seeds are semantic; complete inventories are mechanical

Humans review a small fixed semantic seed set: the accepted claims, qualified
routes, adapters, immutable roots, and release roles. The complete profile,
component, source, artifact, and occurrence inventories are derived from those
seeds by registered rules and fail closed on an unresolved dependency.

A handwritten complete profile or source allowlist is not release evidence.
An independent implementation must reconstruct the four closures and prove
set equality with the candidate derivation. Dynamic execution tracing is an
adversarial supplement, not the completeness proof.

### D4 — The successor bootstraps the selected surface directly

The scalar/A1 successor must not obtain its selected state by importing and
initializing the broad Runtime-v10 to Runtime-v12 predecessor chain. It binds
the common runtime engine and every genuinely shared dependency directly,
with all import-time effects and shared state included in the execution-
influence closure.

This does not authorize a second engine, ledger, state, assembly, or writer.
The successor remains an additive adapter over the one common architecture of
ADR 0038. Physical source sharing is allowed; ambient registry mutation,
import-order semantics, caller callbacks, automatic successor fallback, and
unregistered dynamic imports remain forbidden.

### D5 — Broader candidate work remains immutable and non-authoritative

The v23--v25 component line, Runtime-v10 through Runtime-v12, matrix adapters,
general multiplicity work, full-ideal machinery, and broader symmetry work are
retained as candidate implementation and evidence. They are neither deleted
nor reinterpreted. No authority field or blocker in those reviewed bytes is
changed in place.

The new projection receives new content-derived identities in dependency
order. Candidate receipts may be referenced as historical evidence but may
not be relabelled as released replay.

The later repository-contraction decision in ADR 0053 narrows “retained” here
to evidence preservation, not permanent executable retention. P1-R51 removes
the now-unsupported Runtime-v11/v12, v24/v25 registry/effective, and old-adapter
consumer source only after establishing that the direct execution projection
does not reach it. The six frozen predecessor candidate records, their schemas,
and Git provenance remain unchanged; no record is refreshed, reinterpreted, or
promoted. This amendment changes no authority or scientific proposition.

P1-R52 applies the same boundary to the Runtime-v10/v23 category-v2 inventory
wrapper after confirming that the direct 81-profile/category-v2/matrix owners
retain its mathematical propositions and the selected execution projection
does not reach it. The frozen v10/v23 records and schemas remain immutable;
no candidate identity, blocker, or authority field is changed.

### D6 — Denial is enforced at every authority-bearing acceptance boundary

Every unselected component, profile, Runtime root, schema, and result is denied
by default at the authority-acceptance boundary. Controls must reject direct
resolver bypass, old Runtime capabilities, crossed roots, substituted imports,
extra or missing roles and profiles, callback injection, and output-root
substitution.

An untrusted process may still execute proposal or candidate code. Scientific
soundness rests on exact accepted-record provenance and sealed admission, not
on pretending that repository code cannot be called. Any unselected code that
can affect a selected execution through initialization or shared state is part
of the execution-influence closure and must be bound and reviewed rather than
called dormant.

### D7 — Matrix and symmetry capabilities are additive successors

A later matrix or symmetry release extends the same common identity, state,
assembly, and writer architecture through a newly reviewed immutable
successor. Co-presence in an earlier package supplies no authority and waives
no later assurance.

Before matrix product membership or cross-profile uniqueness, the later
successor must satisfy ADR 0042's complete-N disjoint-domain proof or exact
scalar-overlap identity/equivalence bridge. A later symmetry-family release
must separately bind its construction manifest, exact construction evidence,
family-coverage proposition, and bridge to the common category identity.

### D8 — Performance is diagnostic and consequential, not normative

Reducing unrelated initialization, registry traversal, and source scanning is
an expected consequence of exact authority projection. It is not a reason to
omit a dependency, narrow a proposition, weaken replay, introduce a resource
threshold, or trade time for space. All required shared bytes and computations
remain in the selected closure regardless of their cost.

### D9 — Acceptance authorizes an authority-free candidate only

This decision authorizes implementation and adversarial qualification of new
identity, profile, component, effective-contract, Runtime, closure, and package
successors with every authority field false. It does not select the required
out-of-package trust record and grants no immutable rule, current-view, writer,
product, external-union, novelty, census, or genesis authority.

Activation requires a later review of the frozen exact bytes, the independently
reconstructed four closures, the complete fresh released replay, and the
separately accepted trust record. No self-hashing package or verifier can
authenticate itself.

## Authority-free execution checkpoint

The semantic-seed-bound direct Runtime
`scalar-a1-release-runtime-sha256-d0658240f267f4b357af375d3339c8fae5cfe3e8d119629a3ee0cee81c2aa638`
completed the complete current-byte two-route vertical in 8,394.56 seconds
with 1,139,163,136-byte maximum RSS, zero swap, and zero block I/O. The run
passed the old/direct transformation differential, all 80/81/83/85-profile
closures, crossed-route controls, four strict independent Julia origin
projections, and the separately ordered optional A1 Layer-B fresh-C7 binding.
This closes actual route-output execution at candidate scope only.

A stdlib-only selected-record reader now recognizes those immutable canonical
Runtime bytes without initializing the full Runtime/component/solver graph.
It issues no capability and cannot replace full Runtime validation. The
no-authority execution-boundary candidate
`scalar-a1-release-execution-boundary-sha256-9e3f1d7875a8741672546ed13b6192286f7102d0f8a3432b6baf7db380347d45`
encodes the six ADR-0039 roles, immutable canonical-byte handoff,
full-binding-only sealed verifier reuse, fresh independent/release replay,
isolated Python/Julia invocation, no scientific truncation, and NONTERMINAL
resource stops. Process/dependency separation, causal archive-aware handoff,
and enforcement remain false.

The path-free current-environment inventory
`scalar-a1-release-external-runtime-inventory-sha256-71737ef75c6c3e1a640652456d18a063ab5397adc9bbd7391de76d73417b1195`
binds nine logical roots, 15,298 entries, all 2,808 Python distribution-file
occurrences, and 1,189,855,728 regular-file bytes. Verifier-core Python
dependencies are separate from producer-only SAT dependencies. The whole
current Julia application plus conservative package, artifact, and
scratchspace roots and both native SAT-evidence tools are retained. A fresh
stdlib-only implementation reconstructed every tree and parsed installed
`RECORD` CSV files independently of the primary traversal and metadata API;
both implementations and the schema are exact source roots of the candidate.

The successor authority-acceptance audit
`scalar-a1-release-authority-acceptance-v2-sha256-a1d752b9ec97c244447f6d3357364d2e09ef934974640f678f6dd9f937de373b`
now binds all three direct adapter stages and the observed terminal graph's 179
selected instance edges in addition to the 85 profiles, 677 type edges, and
170 callbacks. This repairs the predecessor observation gap; it does not make
the terminal occurrence manifest an authority graph. Independent receipt
`scalar-a1-release-authority-positive-independent-replay-sha256-73a126756cd08df8470dd832064ed0d803d7fe241377dc8a8c84687e9fe7350d`
reconstructs both Runtime surfaces, all profile/callback/adapter inventories,
the terminal graph's structure and profile typing, and the exact 179-edge
positive subset. Twelve negative-boundary classes still lack persisted
complete fresh replay, terminal payload bytes are not supplied by that
manifest, complete independent authority-graph reconstruction is absent, and
every authority field remains false.

The post-Layer-85 boundary audit then corrected the execution seed from the
profile compiler alone to all three adapters named by the semantic seed. The
compact candidate
`scalar-a1-release-direct-chain-execution-sha256-11061b152e67fb1a5c99d116115e1547077b119fe9a1aef058828519210e4d4e`
binds 132 static modules, 562 import edges, 16 dynamic sites, 138
registered-dynamic modules, a 389-file repository safety union, 1,154
positively reached functions, and 3,587 unresolved dispatch sites. The older
352-file compiler envelope is an exact strict subset; its 37-file supplement
contains the downstream direct adapters and qualification Runtime. A
stdlib-only implementation independently reconstructed the static,
registered-dynamic, and 389-file sets in receipt
`scalar-a1-release-direct-chain-execution-independent-replay-sha256-4c4d0b2ba415037df6963366c9ed19d438fb4fd923de9e145e063f43e777364c`.
The positive call graph remains diagnostic rather than independently closed,
and the 389 files remain a safety envelope rather than an execution allowlist
or exact source closure. The full audit is
[recorded separately](../reports/scalar-a1-post-layer85-four-closure-readiness-audit-2026-08-10.md).

A subsequent source-level audit fixes the scope of that statement more
precisely. The three semantic-seed adapters begin only the downstream
acceptance transformation. The historical full vertical that supplies their
inputs imports Runtime-v11 and Runtime-v12 and constructs the category algebra
before those adapters run. Both direct capture programs reuse that historical
vertical, while their receipts explicitly deny complete algebra,
execution-influence, source-byte, and fresh-release closure. The 389-file set
is therefore a downstream-acceptance sub-boundary, not the boundary of the
complete scientific release execution. Before access enforcement, a direct
full-release driver must expose separate primary-mathematics, downstream,
independent-replay, archive, and package-verifier roots without broad
predecessor initialization. Their mechanically derived phase closures, not a
handwritten or prematurely enforced allowlist, are the D2/D3 release unit.

The first enabling successor preserves the evidence-bound direct 83/85
projector byte for byte and uses a separate additive projector to reconstruct
the exact 80-profile ancestor from the direct 85-profile output. All three
registries reproduce their historical documents and bytes. A static
initialization-closure control over
the reusable vertical and direct validation candidate excludes Runtime-v10 to
Runtime-v12, the matrix pair/profile path, and all historical downstream
adapters; those dependencies remain behind the explicit historical loader.
The direct candidate is not yet the D4 full-release driver because its two
input routes still come from historical fixture constructors. The final
producer phase must run the existing source-blind complete `R2_001` category
solve, freeze all two F and four joint F/R orbits before any A1 comparison,
then retain the fresh causal proposal archives and selected receipts without
deleting sibling evidence.  An already frozen historical release may cross an
exact transport/receipt boundary, but it cannot be reminted as a new solver
normal return or producer origin.

The first additive bridge checkpoint now validates that interface against the
already promoted source-blind release. It retains the complete promoted tree
and campaign-manifest bytes, records a `cat`-only transport in an explicit
no-producer batch, rebinds every derived orbit/verdict/path/label field to the
exact result and comparison sources, and verifies every sibling.  The selected
scalar receipts remain a no-authority transport summary and are not admitted
to the producer-specific proposal CR-1; the independent A1 constructor retains
its ordinary current-byte, non-runtime-bound proposal root. This does not
satisfy D4 by itself: the final driver
must still fresh-run `solve_category`, retain its causal proposal archives,
type and close every sibling receipt as release occurrences, feed the selected
records into the direct downstream stages, and close the transitive execution
and source sets. All authority remains false at this checkpoint.

A full normal-return run published the exact terminal
`closed-artifact-closure-manifest-sha256-f9952be06b2c7437952c385f0cbab04e9fb0107f92fc2e8d798c5a30489b57e0`
archive object-first/root-last with 1,015 artifact payloads and 6,639 typed
occurrences. The run took 8,304.96 seconds, reached 1,146,798,080-byte maximum
RSS, and recorded zero swap and block I/O. The local archive is owner-writable;
its publisher's no-overwrite/root-last rule is not filesystem immutability or
out-of-package authentication.

A fresh direct-only consumer replayed those exact bytes to
`scalar-a1-release-clean-direct-terminal-replay-sha256-b1509ceddcede1ddb0341cd8bf3453d7e702bd7f2f37b610f14e3662af9af3e6`
in 1,483.08 seconds with 187,596,800-byte maximum RSS and zero swap/block I/O.
It used the direct 85-profile compiler, replayed the terminal qualification and
origin joins, recovered the two exact proposal lanes, and made all 31
registered algebra/search entrypoints fatal. The registered inventory is
deliberately finite: complete category-algebra nonexecution, other-thread and
subprocess isolation, complete execution influence, exact source closure,
independent reconstruction, package, trust, fresh release replay, and every
authority remain false.

This is evidence toward external-byte closure, not closure itself. It does not
make co-present bytes an allowlist, authenticate third-party source, prove
excluded caches unreachable, close the Julia Manifest-to-depot relation,
capture every native loader/system dependency, or establish relocation. The
current Python venv control bytes are machine-dependent and the Julia selector
is outside the selected direct application root. CPython 3.12 with `-S` also
requires a future explicit injection of the sealed verifier dependency root.
Therefore exact primary terminal replay is now observed, but independent set
equality for all four release closures, complete external runtime-byte
closure, portable package, trust, fresh release replay, and all authority
remain explicitly false.

## Rejected alternatives

- Promoting the current v25/Runtime-v12 documents in place is rejected because
  it changes reviewed bytes, omits the 85-profile successor binding, and treats
  candidate execution as released evidence.
- Releasing the full candidate inventory behind only a selected callable guard
  is rejected for the first scalar/A1 unit. It could be sound only after an
  exhaustive, independently replayed proof that every unselected scope and
  import-time influence is denied; the present implementation and tests do not
  supply that proof.
- Hand-selecting a small source bundle is rejected because apparent minimality
  can omit a real shared dependency. The selected source closure is a derived
  result, not a design preference.
- Waiting for general matrix identity or a global census is rejected because
  those claims are not premises of the already accepted one-presentation
  scalar/A1 proposition. Their implementations and exact obligations remain
  preserved for additive successors.

## Required evidence before immutable activation

Implementation checkpoint (2026-08-08): the additive independent Julia
reconstruction has reached 70 of the terminal 85 profiles while leaving the
30-, 37-, 49-, 58-, and 62-profile predecessors unchanged. The 37-to-49 layer still
records, without hiding, that its historical C6 transport is
multiplicity-free-only and that it validates archived C6 replay evidence rather
than rerunning that kernel. The new 49-to-58 layer recompiles nine native
N/context descriptors, validates 23 added artifacts, and reconstructs exact
subject/relation/admission, complete-envelope compatibility, Runtime-source,
and F/R claim joins. It independently recomputes the complete based-ring
axioms, canonical based ring, and tensor-preserving finite `Aut(N)` group
action. Its explicit no-authority receipt binds the exact
951-artifact/1,905-occurrence projection of the
1,015-artifact/6,639-occurrence terminal manifest and passes independent Python
projection plus Julia reminted-mutation controls. The receipt is
`scalar-a1-release-independent-layer58-replay-sha256-f7d7fa4eff5fde19baf031598441420b0df061b4fd0e02961bd46578b6306d6e`.
It validates the retained E3 artifact but does not replay LRAT or recompute F/R
category algebra, solution-family exhaustion, or the global quotient. The
additive 58-to-62 successor then independently recompiles the four
presentation-candidate-admission descriptors and reconstructs the exact
Runtime, assurance, receipt, and route-local F-to-R joins. Receipt
`scalar-a1-release-independent-layer62-replay-sha256-c3cb8a4026341885c1d941f3083b7903f06bfd714d6c1d323fb42642fb6f91c0`
binds the exact 960-artifact/2,212-occurrence projection. The terminal graph has
zero physical candidate-admission-manifest instances, which is an explicit
nonclaim rather than a vacuous replay; synthetic controls only demonstrate the
validator's behavior. The additive 62-to-66 successor then reconstructs exact
candidate SP2 memberships from the retained semantic subjects and checks every
route-local R-to-F identity, assurance, and receipt projection. Receipt
`scalar-a1-release-independent-layer66-replay-sha256-4a964ef858e184a7360a081b9e5a6515eeddf921bfb26fd9317d08de2604aee0`
binds 973 artifacts and 2,552 occurrences. It neither reruns category algebra
nor proves global category uniqueness. The additive 66-to-70 successor then
validates the archived independent-C7 source closure and, through a separate
Julia/Nemo implementation, exhausts the canonical-label minimizer fibres,
reconstructs the character matrices, proves the complete saturated integer
kernels, exactly reevaluates every invariant, and remints all four SP2
envelopes. Receipt
`scalar-a1-release-independent-layer70-replay-sha256-5bb09e7a9cbd1fe210449c1f90bfb50d73b395c5ee84a91aefc79092ac8ab02b`
binds 983 artifacts and 2,966 occurrences. This assurance is complete only for
the retained multiplicity-free presentations; multiplicity-bearing
`equivalence@v2`, category algebra, solution-family exhaustion, global
quotient or braiding enumeration, C8, and global category uniqueness remain
open. The other 15 profiles and every one of the four complete closures below
remain open; this is progress evidence, not activation evidence.

The additive 70-to-80 successor now independently reconstructs the candidate
release basis. It preserves the layer-70 mathematical result and validates the
ten-profile, 24-artifact, 3,207-occurrence overlay. Both route-local source
manifests are checked as exact closed projections of the layer-70 artifact and
typed-occurrence graph; the native 80-profile registry is recompiled; all four
canonical `spec@v3` transports are rebuilt from complete logical N/F/R data;
and the recorded exact Runtime is checked. Membership remains a pure
presentation/category-identity proposition, while assurance separately joins
route, closure, spec, C7, evidence, and membership. The two exact R
presentations therefore remain two memberships even though the complete
multiplicity-free identity proves their pair equivalent. The partition proves
one class only in the explicitly supplied two-member scope. Receipt
`scalar-a1-release-independent-layer80-replay-sha256-84080e10c8b23428f74e9d3de444fdefde02a8ce5f478544a927917f841b3e48`
binds the cumulative 80-profile, 1,007-artifact, 6,173-occurrence projection.
Assurance qualification, proposal-origin support, current/domain closure,
census completeness, novelty, global uniqueness, multiplicity-bearing
equivalence, and every authority remain false. Five terminal profiles and all
four complete closures below remain open; the next boundary is 80-to-83.

The next immutable projection is now independently replayed through profile
83. It adds only the qualification Runtime and pair/partition candidate
assurance-support records: three artifacts and 406 occurrences, for cumulative
counts of 1,010 and 6,579. All 388 selected archived Runtime components are
rebound from exact bytes, while the deliberately external loader bootstrap
remains outside the archive and therefore outside any source-byte, package, or
trust claim. The support relations prove candidate coverage for the supplied
two-member scope and retained pair proof; the records explicitly deny fresh
released assurance and released qualification. Receipt
`scalar-a1-release-independent-layer83-replay-sha256-a03c72045f9e704f9fe9bb6b09f5123da39d69a90e4756feb52a859534fa75b2`
records this no-authority boundary. The 83-to-85 origin-support projection and
the independent equality proof for all four closures remain separate gates.

The additive 83-to-85 successor now completes the fixed terminal profile
projection. It recompiles the two origin-support descriptors, validates four
membership/assurance support records and one partition support record, and
exactly reproduces the five-artifact/60-occurrence overlay. Its independent
Julia implementation reconstructs every route-local proposal-to-origin owner
map from exact source-closure bytes, selects the complete owner set of the
route-selected proposal, joins the selected proposal through the C7 and
presentation-evidence chain, and derives the partition's exact four F/R
obligations from the assurance-qualified R rows plus their required F parents.
Receipt
`scalar-a1-release-independent-layer85-replay-sha256-7c5b4299a30b99fbc46a735293b3b6e40a14701682901174c7bf27c388411e6c`
binds all 85 profiles, 1,015 artifacts, and 6,639 occurrences; the full
write-once replay took 315.47 seconds with 2,264,580,096-byte maximum RSS and
zero swap/block I/O. This closes terminal-profile interpretation only.
Proposal origin remains operational provenance rather than a scientific
construction edge; released support, independent set equality for the four
closures below, portable packaging, external trust, fresh release replay, and
every authority remain false.

1. a fixed reviewed semantic seed manifest for both real scalar/A1 routes;
2. mechanically derived authority-acceptance, execution-influence, exact
   source-byte, and artifact/typed-occurrence closures;
3. independent reconstruction and exact set equality for all four closures;
4. a direct common-engine bootstrap with no broad predecessor initialization,
   ambient registry, caller callback, automatic fallback, or unregistered
   dynamic import;
5. exact binding of the complete 85-profile origin-support slice, identity-v19
   domains, Python projector, independent Julia projection, schemas,
   scientific references, portable environment, and required common
   dependencies;
6. complete ordinary scalar and A1 route controls, including two equivalent
   distinct presentations, one identical presentation with multiple routes
   and origins, exact R-to-F parent support, every unselected sibling proposal,
   and accepted D5 normal-return retention;
7. adversarial denials for every unselected scope class, matrix schema and
   adapter, old Runtime capability, resolver bypass, crossed root, import
   substitution, callback, and extra or missing profile, role, artifact, and
   occurrence;
8. fresh-process exact replay of every release-required mathematical and
   independent path, with downstream solver, ideal, pentagon, hexagon, C6, C7,
   and equivalence entrypoints fatal after assurance;
9. one repository-portable exact-byte package and a distinct verifier that
   reconstructs its complete closure;
10. a separately accepted out-of-package trust record authenticating the
    package and verifier bytes;
11. complete privacy, scientific-reference, source-firewall, collision,
    migration, and affected-regression review; and
12. a separate human immutable-activation decision inspecting the frozen
    bytes, closure evidence, trust record, and activation diff.

## Science-first audit

The decision preserves every axiom, coordinate, equivalence action, assurance,
independent replay, role, and provenance occurrence required by the accepted
scalar/A1 claim. It retains stronger unfinished capabilities without granting
them premature authority, and it makes hidden execution influence an explicit
trusted-closure obligation. Correctness, accuracy, completeness, and rigor
therefore determine the unit; reduced runtime traversal is only a secondary
consequence.
