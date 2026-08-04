# Complete-envelope A1 CR-1 differential design — 2026-08-02

## Decision boundary

The remaining component-local A1 differential is a representation and scoped
scientific-agreement test.  It is not a successor admission release, a product
migration, or a claim that the current one-object A1 receipt contains every
proposition in the older successor assembly.

The frozen oracle ends in one candidate baseline assembly containing seven
records: four support records and three N/F/R claim records.  Its state and
assembly have no event, current-view, writer, release, or product authority.
The assembly embeds complete identity envelopes through its state, admission
manifest, histories, and physical manifest bundle.  Treating those expanded
assembly bytes as one opaque CR-1 leaf would preserve a byte string but would
not exercise the compact reference model or prove that repeated logical
envelopes can be represented once.  Such a test is explicitly insufficient.

## Exact transport evidence required

A differential-only, versioned bridge must:

1. leave every frozen complete-envelope identity and old source byte unchanged;
2. identify every valid nested `canonical-identity@v1` envelope and every
   valid `canonical-identity-reference@v1` occurrence;
3. retain each distinct complete identity exactly once as a typed compact
   artifact while retaining every occurrence, its reference kind, and its
   parent edge;
4. qualify equal logical addresses by complete canonical envelope comparison;
5. place the compact root and all identity artifacts inside the ordinary CR-1
   exact-byte manifest and fixed profile-validation boundary;
6. reject missing, corrupt, mistyped, cyclic, noncanonical, duplicate, and
   equal-address/unequal-byte inputs without a scientific verdict;
7. re-expand only from resolved exact artifact bytes, freshly validate every
   reconstructed identity, and reproduce the complete old assembly canonical
   bytes exactly; and
8. grant no validity, equivalence, admission, writer, database, release,
   product, or independent-evidence authority.

The bridge is a differential transport profile, not the final successor record
schema.  Receipt-to-successor-record adaptation and the dependency-closed
admitted current view remain global Stage-I gates owned by the common Atlas
assembly and guarded-writer path.

## Scoped scientific crosswalk

The current A1 symmetry route supplies one complete exact `spec@v3` N/F/R
presentation and a one-object braided-fusion-category receipt.  At level 1,
the old fixture and the new proposal use the same exact pointed data after the
explicit label bijection `0 -> g0`, `1 -> g1`:

- the complete fusion tensor is identical;
- the nontrivial associator is exactly `-1`; and
- the nontrivial braiding root is the positive root `i` under the recorded
  exact root-order convention.

The differential must use the existing lossless spec-to-primary-artifact
adapters and compare reconstructed canonical identities, not compare informal
names or floating-point approximations.  The old F and R claim values must be
`true`, and the new receipt must itself report proved contract, fusion
coherence, and braided coherence for that exact proposal.  This separate
current-path judgment is not called an independent implementation.

This is only the common proposition surface.  The old N claim additionally
binds based-ring canonicalization and a resolved based-ring subject; the old
closure also contains assurance, admission, claim dependencies, state, and
assembly semantics.  The current one-object receipt does not establish those
facts.  Exact bridge roundtrip preserves them as old oracle content, while the
new receipt cross-checks the overlapping N/F/R validity content.  No total
semantic equivalence or replacement is inferred.

## Execution order

The codec and its adversarial synthetic controls must pass before the frozen
oracle is run again.  The final oracle run is fresh-process and has no
operational timeout; its observed time and memory remain diagnostics, never
scientific cutoffs.  The wrapper may perform one coarse result publication
after computation, but it must not add inner-loop persistence.  A same-module
fresh replay is useful exact-byte evidence and remains explicitly distinct
from the later independent implementation obligation.

## Candidate implementation checkpoint — 2026-08-02

The complete execution path is now implemented without changing any frozen
oracle source:

1. `complete_envelope_cr1_bridge.py` stores each distinct valid canonical
   identity once, preserves every identity/reference occurrence, rejects
   marker collisions and equal-address unequal-envelope inputs, and reproduces
   the complete expanded canonical byte stream rather than only its digest.
2. `complete_envelope_a1_oracle_capture.py` checks the frozen source hashes,
   observes exactly one existing `ValidationSession.mint_assembly` return,
   requires the unchanged oracle to return normally, and publishes only one
   coarse post-computation exact stream plus a root-last durable archive.  It
   adds no timeout and no inner-loop I/O.
3. `complete_envelope_a1_fresh_replay.py` enforces the process boundary by
   spawning a new interpreter.  A same-process API call cannot mint
   `fresh_process = true`.  The child reloads the durable archive, reconstructs
   the assembly, and compares every canonical byte with the captured stream.
4. `complete_envelope_a1_scientific_crosswalk.py` validates the frozen
   seven-record assembly and exact N/F/R claim chain, applies only the declared
   `0 -> g0`, `1 -> g1` bijection, and compares the complete N tensor plus the
   exact F and R logical-presentation identities.  A valid negative-`i` R
   presentation is rejected as scientific disagreement.
5. `complete_envelope_a1_differential.py` extracts that small projection in
   the same fresh child that already materialized the old assembly, so the
   expanded envelope is not loaded a second time.  The parent runs the current
   A1 proposer and verifier, performs the cheap exact crosswalk before building
   the larger Runtime closure, then freshly replays and durably archives the
   current receipt closure.  The final content-derived result binds both
   evidence paths and explicitly denies total semantic equivalence, census
   completeness, independent evidence, admission, writer, and product
   authority.

Adversarial unit controls and the real current-side
proposer/verifier/crosswalk/Runtime/fresh-replay/archive composition pass.  The
fixed registry now contains 30 profiles: the prior 28 plus two transport-only
complete-envelope bridge profiles.  These profiles preserve old content and
do not widen category or symmetry-family coverage.  The final candidate
bindings are:

- fixed profile registry:
  `closed-artifact-profile-registry-sha256-2c82ab2b55a7d0b10eddfe43ee8172cec0694d31fbde0fce116a9e607d75e262`;
- v14 component semantic SHA-256:
  `4ed5662be779ea5606c60c09f3bd2595192e2f12b43bba9ba2ff9984f44a3cfb`;
- effective-v14 semantic SHA-256:
  `5406ec1c0b62b5760426d54165142960f8a1e21aeff5bcba71661f96a54abad2`;
  and
- RuntimeContract-v2 semantic SHA-256:
  `cbcae466278f639e33e110f09df45e22407e599323abade005789fbc9eaceb68`.

The actual frozen-oracle capture and combined differential subsequently
completed without an operational timeout under this final binding.  The
[execution report](complete-envelope-a1-cr1-differential-execution-2026-08-03.md)
records the exact result, manifests, counts, crosswalk, and deliberately false
authority flags.  The scoped A1 N/F/R and local-coherence proposition passed;
total semantic equivalence, census completeness, and independent evidence did
not become true in that differential.  A standalone Julia implementation
subsequently resolved the complete old archive and compared all
6,942,387,135 bytes under a separately bound receipt; see the
[independent replay execution report](complete-envelope-a1-independent-replay-execution-2026-08-03.md).
That later evidence is scoped to the old closure/round-trip proposition.  A
successor
[fixed-profile and route replay](cr1-independent-profile-union-replay-2026-08-03.md)
has now closed the remaining 22 profiles and independent current-A1 and
ordinary-scalar execution at their declared archive/profile/route scopes.
Released effective component/runtime and environment authority and human
immutable activation remain separate later obligations.
