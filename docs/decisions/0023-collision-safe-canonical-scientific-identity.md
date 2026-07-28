# 0023 — Collision-safe canonical scientific identity

Status: accepted (amended scientific-design decision, 2026-07-27; product
activation deferred pending release evidence)

Builds on: [0014](0014-kb-storage-canonical-text-ledger-plus-derived-query-index.md),
[0015](0015-kb-federation-theory-realization-canons-spine-identity-schema-evolution.md),
[0016](0016-catalogue-equivalence-convention.md), and
[0020](0020-exact-algebraic-root-identity.md)

## Context

The current catalogue mints a spine identifier from the first 16 hexadecimal
digits of SHA-256, or 64 bits. Evidence-validity events retain the first 24
hexadecimal digits, or 96 bits. The spine identifier is a primary catalogue
key and a future realization correspondence anchor.

Distinct current filenames do not prove that distinct canonical keys never
shared a short prefix. More importantly, the persisted spine does not retain
the complete canonical key preimage, and the existing-file ingest path assumes
that an equal short identifier denotes the same orbit. A prefix collision can
therefore alias, replace, or cross-link distinct scientific objects.

The implementation audit found a second defect in the historical address:
`_sid` hashes the sparse `N` rows in their incoming array order. Current debug
records happen to use one order within each ring, but permuting the rows of the
same fusion tensor changes the old address. Extending that digest from 16 to
64 hexadecimal digits would preserve a noncanonical preimage and is therefore
not a migration.

The proposal audit then found a third, independent presentation defect.
Although the proposal canonicalized the based-ring subidentity, it computed
the F and joint `(F,R)` orbit signatures in the incoming label coordinates.
The exact integer-kernel basis used to serialize the complete gauge invariants
depends on that row order. On an exact Ising control, changing only the incoming
order of `1`, `sigma`, and `psi` changed the old proposal signature and hence
the successor spine identity. Quotienting by ring automorphisms inside each
presentation does not repair a mismatch between two coordinate systems.

The deeper scientific review found four further contract gaps. Pulling F/R
coordinates into one canonical based-ring presentation still leaves the
integer-kernel basis noncanonical up to unimodular change of basis. Several
proposal references compare only an address, level, or detached payload hash
rather than the exact referenced identity envelope. A singular origin plus
whole-document equality conflates one mathematical object with its evolving
record and can discard either category-coordinate or symmetry-coordinate
lineage. Finally, scanning the current repository is not a definition of the
closed universe that genesis must migrate. These are correctness and
completeness defects, not performance questions.

Using all 256 digest bits makes an accidental collision far less likely, but
probability is not the project's equality rule. Scientific correctness
requires a writer to detect an equal address with different canonical content
and fail closed.

## Proposed decision

### D1. Canonical identity uses an exact, versioned value language

`autotqft-exact-json@v1` admits only:

- null and Boolean values;
- arbitrary-size integers;
- NFC Unicode strings;
- arrays; and
- string-keyed objects.

Floating-point values are forbidden. Object keys are sorted by Unicode scalar
order. Strings use UTF-8 and a fixed minimal JSON escape convention. Duplicate
keys and non-NFC strings are rejected rather than normalized silently.

The canonical byte grammar is fully specified:

- there is no insignificant whitespace;
- null and Booleans are exactly `null`, `true`, and `false`;
- an integer is its shortest base-10 form, with no leading plus or zero and
  with zero rendered as `0`;
- arrays preserve order and use comma-separated canonical values inside
  `[` and `]`;
- object keys are sorted lexicographically by their Unicode scalar sequences
  and use comma-separated canonical key/value pairs inside `{` and `}`;
- strings are surrounded by ASCII quotation marks; quotation mark, reverse
  solidus, backspace, form feed, line feed, carriage return, and tab use
  `\"`, `\\`, `\b`, `\f`, `\n`, `\r`, and `\t`; every other scalar below
  U+0020 uses a lowercase four-digit `\u` escape; every other scalar,
  including solidus and U+2028/U+2029, is emitted directly as UTF-8; and
- surrogate code points and invalid UTF-8 are rejected.

A parser may accept a noncanonical but otherwise valid JSON spelling only as
input. Identity hashing and persisted proposal output always reserialize the
admitted value through this grammar. Duplicate keys must be rejected before
object materialization, so parsing can never silently choose one value.

Every identity hashes the canonical array

```text
[
  "autotqft-canonical-identity@v1",
  domain,
  namespace,
  "autotqft-exact-json@v1",
  payload
]
```

The domain binds the mathematical object and rule version. The namespace binds
the public identifier family. Neither is inferred from a filename.

Product writers do not accept a caller-selected domain or namespace. A
released, content-bound identity-domain registry maps each scientific object
kind, identity profile, equivalence ruleset, and canonicalizer version to
exactly one domain, namespace, value language, and digest algorithm. The
release manifest binds the registry version and exact bytes. Two
implementations of the same released profile must resolve the same entry.
Changing that entry creates a new versioned identity domain and requires an
item-accounted migration disposition; it must not fork one scientific profile
into caller-chosen identity families.

### D2. Authoritative identifiers retain the full digest

The proposed public form is

```text
<NAMESPACE>2-sha256-<64 lowercase hexadecimal digits>
```

Examples of namespaces are `SP` for spines and `EV` for evidence-validity
events. Different spine levels and equivalence rules use different domains.
A shortened digest may be rendered in a UI, log, or citation, but it is never
stored or consumed as authoritative identity.

The identity envelope stores:

- schema, domain, namespace, canonicalizer, and digest algorithm;
- the complete digest and public identifier; and
- the complete exact payload needed to reproduce the canonical preimage.

### D3. A digest is an address, never an equality oracle

Before treating an equal identifier as an idempotent re-emission, every writer
must:

1. validate both identity envelopes;
2. recompute each full digest from its canonical envelope; and
3. compare the complete canonical envelope bytes.

Equal identifiers with different canonical **identity-envelope** bytes are an
integrity collision. The writer must preserve both envelopes, quarantine the
attempted write, and stop the affected release obligation. It must not merge,
overwrite, replace, stamp membership, or select one identity. A genuine digest
collision triggers a versioned algorithm migration; it never changes
mathematical equality.

This comparison is deliberately narrower than whole-record byte equality.
Equal canonical object envelopes accompanied by different origin,
provenance, membership, relation, or evidence records are not digest
collisions. They enter the typed record reconciliation rules in D5. A writer
must neither discard those records nor misreport ordinary record evolution as
a hash collision.

This rule also catches canonicalizer disagreement. Independent implementations
must reproduce the same bytes, not merely the same displayed digest.

### D4. Spine identity payloads are explicit

A spine identity payload records the full canonical based-ring subidentity and
the complete categorical orbit-signature serialization used by the released
equivalence rule. A joint `(F,R)` spine additionally binds the complete joint
signature under `equivalence@v1-joint-fr-gauge@2`. The identity domain
distinguishes NOCAT, F, and joint F/R rules.

The based-ring subidentity is the exact ring-isomorphism representative
obtained by minimizing the complete fusion tensor over every unit- and
duality-compatible relabeling, not merely an arbitrary presentation whose
sparse rows happen to be sorted. Sorting rows removes array-order dependence
but does not remove simple-object relabeling.

The categorical signature must be computed in that same canonical based-ring
coordinate system:

1. choose one exact source-to-canonical map attaining the based-ring minimum;
2. pull every F and R coordinate through that map;
3. construct the ordered F/R coordinate lists and exact gauge-character
   matrices from the canonical labels and canonical tensor; and
4. construct the intrinsic saturated gauge-character lattice and its
   versioned canonical integer basis;
5. serialize the complete zero-pattern, canonical basis, and exact invariant
   vector in that basis; and
6. minimize that complete signature over the exhaustive automorphism group of
   the canonical ring.

More precisely, for a canonically ordered nonzero support \(S\), let \(M_S\)
be the corresponding row restriction of the integer gauge-exponent matrix and
let

```text
L_S = { ell in Z^S : ell M_S = 0 }.
```

The public basis is not the basis returned by a linear-algebra backend. Under
`autotqft-saturated-row-hnf@v1`, it is the unique row-Hermite basis of the
saturated lattice \(L_S\), with zero rows omitted, pivot columns increasing
from top to bottom, positive pivots, zero entries below each pivot, and entries
above each pivot reduced to the half-open interval from zero to one less than
that pivot. The coordinates of \(S\) are the released canonical F/R coordinate
order. The signature retains this basis and, in its row order, the exact
monomials

```text
product_{s in S} value_s ^ ell_s.
```

This basis is complete, not a sparse approximation. Over the algebraically
closed exact field used by the verifier, the image of the vertex-gauge torus
in the nonzero coordinate torus is a subtorus, and \(L_S\) is the character
lattice of the quotient torus. Therefore two points with the same support are
in the same scalar-gauge orbit exactly when every character in \(L_S\) agrees;
agreement on one integer basis is equivalent to agreement on all of \(L_S\).
The separately serialized zero-pattern distinguishes the support strata.

An independent checker must prove that every basis row annihilates \(M_S\),
that its integer row span equals the complete saturated kernel rather than a
finite-index sublattice, and that the serialized matrix is the specified
row-Hermite form. Exact Smith, Hermite, or index calculations may be used as
proof machinery, but a backend-specific kernel basis may never enter the
public preimage.

If several source-to-canonical maps attain the same based-ring minimum, any
one may be chosen: two such maps differ by a canonical-ring automorphism, and
the final exhaustive automorphism minimum removes precisely that ambiguity.
The implementation may not serialize a kernel basis in incoming coordinates,
serialize an arbitrary unimodular basis in canonical coordinates, sort the
invariant vector into a lossy multiset, or trust a caller-supplied signature as
product authority. The production writer must receive the signature from the
released exact quotient/replay path. Arbitrary exact vertex-gauge changes and
unimodular mutations of an intermediate kernel basis must leave the identity
unchanged; controls outside the same exact orbit must remain distinguishable.

This is the scalar-torus contract of `equivalence@v1`. It does not define the
general multiplicity gauge quotient. A future `equivalence@v2` identity must
bind its own complete, independently replayable quotient signature under the
relevant product of general linear groups; it may not extrapolate the scalar
character lattice.

The proposal's direct enumeration of compatible relabelings defines the
reference semantics but is not the required final algorithm. In particular,
it grows factorially on an all-self-dual `A1` label set. A released scalable
canonical-labeling algorithm or certificate must reproduce the same exact
minimum on differential and adversarial controls. It may not impose a
permanent rank/level cutoff or replace ring-isomorphism identity with an
incoming presentation label.

Every product spine record additionally carries a nonempty, canonically
ordered set `origins`. A category-coordinate origin binds the based-ring
identity to one exact accepted leaf of a released L0 replay for its categorical
rank and fusion-multiplicity window. A symmetry-coordinate origin instead
binds a versioned family manifest, family member, and exact construction replay
that independently reconstructs the same based-ring identity. Both origins
may, and when established must, coexist on one object record. If a symmetry
object lies inside the single frozen L0 window supplied by the product writer,
the assembled record must also carry a matching category-coordinate origin. If
it lies outside, it records the exact outside coordinates and acquires no
L0-completeness claim.

Neither an origin record nor assertion fields inside a replay artifact
self-authorize. The released writer supplies the frozen L0 window, a fixed
replay validator, and a fixed registry of released symmetry-construction
validators; an absent validator or an origin-selected window fails closed. An
external-source presentation remains in the validation annex and may map by
an exact isomorphism, but no external source is a product origin.

Every origin and provenance artifact path is canonical POSIX-relative to the
release-manifest-declared repository or evidence root. Absolute paths, parent
or current directory segments, empty segments, trailing separators, and
machine-specific backslashes are rejected. The content hash binds the bytes;
moving a complete evidence bundle to another machine changes neither the
relative path nor the expected hash.

For an R spine, the complete expected F-parent identity envelope must equal the
identity recomputed from the R spine's own based-ring identity and canonical
F-orbit signature. Resolving merely to some F-level address is insufficient.

The persisted spine document retains the identity envelope. The query index
may index the digest, but it derives identity only from the canonical text
layer.

### D5. Scientific-object identity is separate from record identity

The scientific lead accepted the following normalized immutable-edge policy
on 2026-07-27. Origin, provenance, entry membership, scientific relation, and
realization correspondence are separate typed content-derived edge records;
evidence-validity events retain their own event identities. An assembled
spine-record revision contains exact canonical references to those immutable
edges rather than mutable inline claims. A later evidence addition creates a
new record revision with an exact canonical `supersedes` set. It does not edit
an old revision or re-key the mathematical spine object.

Presentation- or source-local fields such as a ring name, chosen
representative, enumerator-local orbit size, or source row remain on the edge
or evidence artifact whose scope gives them meaning. They are not promoted to
single global object fields merely because one discovery arrived first.
Unknown edge kinds or profiles fail closed. An edge address collision uses D3;
two incompatible, independently valid exclusive edges instead produce a typed
scientific-record conflict and block the affected snapshot. Ingestion order,
last-writer-wins, and arbitrary primary-origin selection have no authority.

The spine identity envelope contains only the immutable mathematical object
identity: the canonical based-ring identity, categorical quotient signature,
identity profile, and released rule versions. It excludes origins,
provenance, members, relations, evidence events, ingestion order, and release
timestamps.

Each immutable record revision has its own content-derived `record_id` under a
separate record domain, retains its complete canonical record envelope, and
may name exact prior revisions in a canonical `supersedes` set. D3 collision
handling applies independently to that record address. A release snapshot
binds exactly one immutable assembled revision while retaining the append-only
revision history. The product assembler groups inputs only after exact
object-envelope equality, independently validates every origin, provenance,
membership, relation, and evidence edge, and applies released field-specific
merge rules. Set-valued fields are canonicalized only after validation.
Contradictory immutable claims produce a typed scientific-record conflict and
block the affected release; no ingestion order, arbitrary primary origin, or
last-writer-wins rule may decide them.

Consequently:

- the same address with different canonical object envelopes is a digest
  collision and is quarantined under D3;
- the same canonical object envelope with compatible independently validated
  record edges is one object with a deterministic lossless assembled record;
- the same canonical object envelope with incompatible record claims is a
  typed conflict requiring evidence or supersession, not a digest collision;
  and
- evolving evidence is represented by append-only record revision or event
  history, never by mutating object identity.

### D6. Exact references and evidence-event identity use the same rule

An evidence-validity event hashes its complete scientific body under the event
domain: the complete canonical subject identity envelope, validity state,
reason, and the canonically sorted exact evidence-reference set. The
append-only row retains that complete body. A free-form subject string plus a
detached payload digest cannot authorize subject equality. An equal event
address with different canonical event-envelope bytes is quarantined.

Every parent, event subject, relation target, migration target, entry
membership, and downstream correspondence must either embed its complete
expected canonical identity envelope or resolve through a released,
content-bound closed registry that returns those exact bytes. The consumer
validates the envelope, recomputes its address, and byte-compares it with the
expected envelope. Address equality, level equality, or a second detached
digest is insufficient.

Evidence artifact hashes remain portable addresses and integrity checks. A
claim that depends on an artifact must load the exact referenced bytes through
the release manifest and run the registered parser and replay validator; the
digest alone is not scientific evidence.

The log sequence number remains an outer ordering field and is not part of the
event identity. Consequently, moving an otherwise identical event to another
log position cannot re-key it. Repeating the same scientific event at multiple
sequence positions is rejected as a duplicate rather than treated as a digest
collision. Event-subject envelope closure and evidence-byte replay are checked
again by the log consumer rather than trusted from the writer.

### D7. Migration is item-accounted and noninterpretive

Existing `SP-<16 hex>` and `EV-<24 hex>` identifiers remain historical
compatibility references. They are not padded, reinterpreted, or presumed
equivalent to a new identifier.

Before genesis:

- every current F and corrected joint F/R spine is reminted;
- entry membership, parent links, relation edges, campaign exclusions, and
  realization correspondences are migrated;
- every old reference maps to exactly one new identity, is explicitly
  invalidated, or remains unresolved;
- no unresolved identity enters the product view; and
- the derived index is rebuilt from canonical text.

This migration is coordinated with the exact-root and corrected joint-gauge
remints. Repeated remints are not independent evidence.

### D8. Migration closure is a manifest-scoped, typed closed-world proposition

Genesis binds a released migration-universe manifest. The manifest enumerates
every authoritative canon and reference root in scope, its content identity or
immutable snapshot, and the versioned format-aware scanner for each surface
type. It includes theory canon, realization canon, campaign and exclusion
registries, evidence-event logs, entry memberships, parent and relation
edges, and realization correspondences, plus any other surface released by
that snapshot. A missing root, changed root, unregistered surface type, or
unclassified occurrence invalidates closure.

Within that manifest, the migration inventory scans for the exact historical
`SP-<16 hex>` and `EV-<24 hex>` forms and enumerates semantic references that
are not discoverable by textual matching. Every occurrence must belong to a
typed surface. In addition to raw identifiers, every spine membership edge is
an inventory item. A scan of the current repository is a useful development
instance of this mechanism, but it does not define the final universe.

Each item has a content-derived migration-item identity and one explicit
disposition:

- reminted current identity;
- exactly migrated current identity;
- regenerated reference;
- invalidated historical identity;
- retained historical-only reference;
- retired test fixture; or
- unresolved.

The structural genesis gate rejects omissions, duplicates, stale source
inventory, changed evidence bytes, inconsistent targets for one legacy
address, target envelopes outside the spine/event scientific domains, and
every unresolved item. Every reference target also passes the exact-envelope
closure in D6. This gate is necessary accounting evidence. It does not decide
whether a remint or cited equivalence proof is scientifically sufficient.

## Rejected alternatives

- **Keep a 64- or 96-bit prefix and check the current corpus:** absence of an
  observed collision is not a completeness theorem.
- **Use the full SHA-256 digest without retaining canonical content:** this
  still treats a digest as equality and cannot detect a true collision at the
  write boundary.
- **Use a random UUID:** it avoids content collision but loses deterministic,
  independently reproducible identity.
- **Use a database sequence as identity:** it is machine- and ingestion-order
  dependent and cannot anchor independent replay.
- **Resolve collisions by adding a suffix:** without quarantining and
  reviewing the canonicalizer or digest rule, this silently changes the
  identity protocol.
- **Serialize the integer-kernel basis returned by the active backend:** two
  unimodularly related bases define the same saturated character lattice but
  different ordered preimages.
- **Hash the whole evolving spine record as mathematical-object identity:**
  this makes new provenance re-key an unchanged object and misclassifies
  multi-lane discovery as a digest collision.
- **Reference an address plus a detached payload hash:** two digests do not
  replace validation and exact byte comparison of the referenced identity
  envelope.
- **Define the migration universe as whatever the current repository scan
  happens to find:** that silently omits authoritative roots or surface types
  outside the development worktree.

## Required evidence for release and rollout

Acceptance of this scientific design does not activate it in the product.
Before a production ruleset, writer, or migrated identifier may use it:

1. Python and Julia independently reproduce committed canonical-byte and
   full-digest vectors, including arbitrary integers, NFC Unicode, controls,
   nested arrays, and differently ordered objects.
2. Both implementations reject floats, non-NFC strings, malformed domains,
   malformed identifiers, digest mutations, payload mutations, and duplicate
   JSON keys at their parsing boundary.
3. A forced equal-address/different-identity-envelope control reaches
   collision quarantine without changing accepted state.
4. A same-object re-emission is idempotent only after exact canonical-envelope
   equality. Different record bytes for that same envelope enter typed record
   reconciliation rather than collision handling.
5. A temporary spine ingest rejects both a within-batch identity collision and
   an existing-state identity collision without modifying either input.
6. A released identity-domain registry fixes the only domain, namespace,
   canonicalizer, value language, and digest algorithm admitted for each
   product profile. Caller-selected and mismatched entries fail closed, and
   independent implementations resolve byte-identical registry entries.
7. Independent Python and Julia controls prove that sparse-row order, incoming
   simple-object names, and incoming label order do not change the successor
   based-ring or spine identity. The based-ring projection is the exact
   lexicographic minimum over every unit- and duality-compatible relabeling.
8. For exact nontrivial F and joint F/R controls, both implementations
   independently reconstruct the saturated lattice \(L_S\), prove the
   serialized row-Hermite basis has the complete kernel span, and recompute the
   ordered invariant vector. Label reorder, unit plus non-unit renaming,
   arbitrary exact vertex gauges, and unimodular mutations of an intermediate
   backend basis leave the signature and identity unchanged. A control outside
   the same exact orbit remains different.
9. Every reference type closes against exact identity-envelope bytes. In
   particular, an R spine with a present but wrong F parent is rejected;
   event subjects cannot be free strings plus detached hashes; relation,
   membership, migration, and correspondence targets are recomputed and
   byte-compared; and cited evidence bytes are loaded and replayed.
10. One exact object reached through category, symmetry, or multiple
    construction paths retains one object identity and every independently
    validated origin and provenance edge in canonical order. In-window
    symmetry origins acquire the required L0 cross-check. Compatible revisions
    merge deterministically, while a contradictory immutable claim produces a
    typed conflict or explicit supersession rather than provenance loss,
    arbitrary primary-origin selection, or collision quarantine.
11. Moving an event to another sequence position or permuting its exact
    evidence references leaves the event identity unchanged; repeating one
    event in the same log is rejected. A consumer independently repeats
    subject-envelope closure and evidence-byte replay.

Before genesis:

12. A released migration-universe manifest content-binds every authoritative
    canon/reference root and format-aware surface validator. Its inventory
    accounts for every old spine, event reference, membership, parent,
    relation, campaign exclusion, and realization correspondence; a missing
    root, new surface, omission, duplicate, or unresolved item fails closure.
13. Independent remint and replay reproduce every new identity, assembled
    record, reference edge, and exactly-once orbit partition with zero
    unresolved row.

## Consequences

If accepted and later implemented, canonical scientific identity is
collision-safe in the correctness sense: a collision cannot create a false
equality. It may stop progress until the protocol is migrated, which is the
required fail-closed behavior. Equal mathematical objects may accumulate
multiple independently validated origins without changing identity or losing
lineage.

The existing proposal implementation contains useful but incomplete
cross-language canonical based-ring and spine-key controls, including a
nontrivial rank-three relabeling. Its exact Ising regression recomputes F and
joint F/R signatures after incoming-label reordering and simultaneous
unit/non-unit renaming, then obtains identical full identities. A pointed Z3
modular control has two minimizing based-ring maps, forces the reference
canonicalizer to choose different maps under dual-pair reordering, and confirms
that the exhaustive canonical-ring automorphism minimum removes that
ambiguity. It also contains `spine@v2` and evidence-event-v2 staging shapes,
complete-set no-overwrite writers, partial relation preimage checks, and a
development inventory of 1,953 current-repository migration items: 297 spine
records, 1,237 memberships, 199 parents, 194 relations, six event records, six
campaign references, five diagnostic references, three historical mentions,
and six synthetic test occurrences. The proposal `spine@v2` staging validator
and complete-set writer currently require a singular typed category/symmetry
origin, an exact artifact loader, a writer-supplied frozen L0 window, and
released replay/construction validators.
The fixed category validator invokes the committed Julia campaign replay from
the manifest-declared evidence root with no wall-time cap; that command checks
the clean code snapshot, rebuilds the deterministic plan, reruns every
subtree, and must reproduce the origin-bound canonical `replay.json` bytes.
Controls reject an unregistered construction ruleset, self-selected smaller
window, forged outside-window coordinates, mismatched based ring, and
unauthorized or changed L0 replay. A clean-snapshot end-to-end release run of
that adapter remains required.

Those controls do not yet implement the complete amended contract. An
isolated successor primitive now computes the canonical saturated row-Hermite
basis and independently replays annihilation, nullity, saturation, exact gauge
invariance, and non-orbit separation in Python/SymPy and Julia/Nemo. It is
deliberately not wired into the legacy/staging identity path before a released
successor profile and migration, so the current signature still serializes its
prior backend-selected basis. A later local increment now makes an R spine
embed and validate its exact expected F-parent envelope, and evidence event v3
embeds, resolves, byte-compares, hashes, and replays its complete subject and
cited evidence. This closes those two proposal reference types locally, not
the general reference obligation. A proposal-only canonical registry now maps
nineteen based-ring, NOCAT, F, R, event-v3, origin-edge, provenance-edge,
membership-edge, relation-edge, realization-correspondence-edge, spine-record,
root-scan, migration-surface-registry, migration-item, migration-manifest,
pivotal-child, balanced-child, balanced-to-pivotal-lineage, and
scalar-refinement-completeness scientific profiles to their sole domain and
namespace. Python
and Julia independently reject noncanonical
bytes, duplicate keys, duplicate or unordered profiles, reused domains,
unregistered caller choices, a changed content digest, post-load in-memory
mutation, and any attempt to consume the proposal as released. Scientific
mint/validate calls recheck the bound registry digest; the repository-relative
location is not part of the identity and remains portable. This is local
implementation evidence for release item 6, not a released registry or a
successor-profile activation.

The four scalar-refinement profiles are exercised by a proposal-only
persistent bundle. Pivotal children bind the complete F-parent envelope;
balanced children bind the complete joint F/R-parent envelope. Their payload
is the complete exact coordinate orbit under every canonical parent-signature
minimizer, not a solver index or one selected representative. Lineage
identities bind both parent envelopes and both child envelopes, while one
completeness identity binds the exact Smith counts, stabilizer orders,
complete child/reference partitions, classifications, and all lineage
references. Equal addresses are always compared through complete envelopes.

Fresh Julia replay regenerates the bundle from the embedded exact parent.
Independent Python code separately validates canonical bytes, the exact-root
language, registry profiles, full-reference closure, partitions, and
mutations. This closes the local scalar persistence mechanism only. It does
not release the four profiles, provide an independent mathematical Drinfeld
implementation, extend the identity rule to multiplicity
`equivalence@v2`, or alter the current KB.

The proposal migration consumer now adds the missing target-resolution step:
every current target envelope must resolve byte-for-byte in a caller-supplied
closed target set, and genesis rejects a historical event mapped to
compatibility-only event v2 rather than event v3 with an exact subject
envelope. This is a fail-closed mechanism control; the test target set is not
a released all-root manifest and supplies no real migration disposition.

The local normalized-record proposal now gives origin, provenance, entry
membership, scientific relation, and realization correspondence their own
registered full-envelope identities and assembles exact references to them in
an immutable spine-record revision. Every endpoint resolves byte-for-byte,
every cited edge artifact is loaded and must replay the exact assertion rather
than merely match a digest, and every source/member/realization/profile
validator defaults to absent. Category and symmetry origins coexist without
re-keying the mathematical spine; an in-window symmetry record is rejected
unless it separately references the exact matching category-origin edge.
Membership and realization correspondence carry mandatory same-layer
exclusivity keys, profile validators may declare further exact exclusive
claims, and incompatible independently valid values raise a typed scientific
record conflict. New evidence creates a new record identity with an exact
`supersedes` set; the closed history must be acyclic and has one active head
per spine. Presentation-local ring names, representatives, source rows, and
enumerator orbit sizes remain in scoped edge context and are rejected as
global record fields.

This closes the normalized edge/reference/revision mechanism locally, not its
product rollout. The registry remains proposal-only; released profile
validators, independent cross-language remint of the new edge and record
envelopes, a product persistence/snapshot writer, real migration dispositions,
and a released manifest over the real authoritative roots remain open.

The local all-root proposal now supplies the D8 mechanism separately from the
older 1,953-item worktree inventory. A content-bound registry declares eleven
required genesis surface classes and admitted root-scanner and
format-validator profiles. One manifest
embeds every logical-root declaration, complete portable directory snapshot,
exactly-once file classification, registered format-aware complete semantic
scan, MUI item envelope, and MRS scan envelope; validation resolves every root,
recomputes its snapshot, reruns its scanner, and compares the exact result.
The aggregate item digest is only an integrity summary, never equality or
scientific evidence. Machine paths are resolver-local. Different logical roots
with identical bytes remain separate provenance occurrences, while two
logical IDs resolving to the same physical directory fail as aliases. Tests
also reject scanner-time mutation, omitted or extra files/items, unknown
formats or surfaces, caller-supplied but registry-unauthorized format
implementations, missing required surfaces, and proposal-as-released use.
This is synthetic mechanism evidence, not a released surface registry,
reviewed real-root inventory, real disposition set, or independent remint.
The 1,953-item scan is not bound by a released all-root migration manifest.
No production-v1 writer or reader has changed,
and no item has been scientifically disposed or reminted.

The scientific lead accepted this amended scientific design on 2026-07-27.
That decision fixes the successor contract prospectively; it does not accept
the current staging implementation or activate a product rule. No current KB
identifier, ruleset, record shape, or correspondence acquires new authority
until every required implementation/replay item above, the all-root
item-accounted migration, and the independent remint pass with zero unresolved
row.
