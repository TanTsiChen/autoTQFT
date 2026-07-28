# Theory rule-evolution gate audit: ADR 0020 through 0023

**Date:** 2026-07-27
**Status:** review dossier; ADR 0020, ADR 0021, and the amended scientific
designs of ADR 0022 and ADR 0023 accepted by the scientific lead on
2026-07-27, with product activation for both amended designs deferred
**Scope:** the working-tree proposal based on repository `HEAD` `90215f1`

## 1. Decision boundary

This audit separates four statements that must not be conflated:

1. a mathematical rule is well posed;
2. an implementation appears to realize that rule;
3. the required release evidence has replayed;
4. a human rule-evolution decision has released the rule.

Passing a unit test establishes only the proposition exercised by that test.
In-memory refinement predicates do not create product children, segmented
boundary tests do not constitute one end-to-end test, and a future migration
requirement is not satisfied by documenting it.

The audit records the ADR 0020–0022 decisions and recommends a disposition for
the remaining proposal:

| ADR | Mathematical assessment | Current mechanical evidence | Recommended gate disposition |
|---|---|---|---|
| [0020](../decisions/0020-exact-algebraic-root-identity.md) | The primitive irreducible polynomial plus exact public root order removes the finite-resolution identity defect; duplicate-rejecting byte parsing prevents parser policy from selecting the exact object | Strong local schema/checker/solver coverage, strict Python/Julia top-level and nested duplicate-key controls, a production-door fail-closed regression, and a cross-stack empty-depot fresh-process replay on Darwin arm64 | **Accepted 2026-07-27.** Darwin arm64 is the initial replay-qualified platform; v1/v2 are compatibility-only, and item 7 remains a separate genesis obligation |
| [0021](../decisions/0021-nonradical-child-chart-point-count.md) | The characteristic-zero trace-form rank is the correct distinct geometric-point count for a finite commutative quotient; exact `vdim == extracted` also proves the direct path without presupposing radicality | The theorem path, independent replay, actual atlas accounting seam, exact direct path, quotient boundary, and mutation rejection are implemented | **Accepted 2026-07-27.** The strict campaign rerun remains mandatory before artifacts minted under the old semantics can enter the product |
| [0022](../decisions/0022-exact-categorical-refinement-child-contract.md) | The parent/child separation and complete-block principles are sound after two required amendments: every balanced child binds its Drinfeld-induced pivotal child, and parent unitarizability is distinct from child-compatible unitarity | The convention-locked induced-pivotal checker, exact scalar stabilizer inclusion/action-equivariance/orbit descent, and positive-dimension unitary-ribbon theorem application pass. A proposal-only scalar bundle now binds exact parent, child, lineage, and completeness identities and freshly regenerates every mathematical claim; independent Python code replays the persistence boundary. Profile release, complete metric-existence semantics, the direct atomic witness, and multiplicity equivalence remain open | **Amended scientific design accepted 2026-07-27; product activation deferred.** The scalar braided-parent campaign may proceed only with its explicit parent-only firewall |
| [0023](../decisions/0023-collision-safe-canonical-scientific-identity.md) | The amended design preserves the sound exact-envelope core and normatively defines a canonical saturated gauge-lattice basis, registry-fixed identity domains, exact reference closure, object-versus-record separation with lossless multi-origin history, and manifest-scoped migration closure | Python and Julia reproduce the same committed value bytes; isolated successor controls close the canonical lattice, exact R-parent envelope, event-v3 subject/evidence replay, and nineteen-entry domain registry locally. The four added profiles bind scalar pivotal/balanced children, lineage, and completeness. A normalized OR/PV/MB/RL/RC/SR proposal closes exact edge endpoints, multi-origin assembly, typed conflicts, and immutable supersession. The proposal all-root mechanism closes logical-root snapshots, exactly-once file classification, exact format scans, scanner replay, and item accounting locally. Registry/profile release, product persistence, a released real-root manifest, real dispositions, independent remint, and product wiring remain absent; the current KB is unchanged | **Amended scientific design accepted 2026-07-27; product activation deferred.** Every remaining release, replay, migration, and remint item remains mandatory |

No canonical database write, campaign harvest, identity remint, or child mint is
authorized by this audit.

## 2. ADR 0020: exact algebraic-root identity

### 2.1 Mathematical review

The legacy finite-decimal selector is fail-closed but cannot be a universal
exact identity. Replacing it with

```text
primitive positive-leading irreducible minimal polynomial
+ exact real/imaginary lexicographic root index
```

is mathematically sufficient. Sorting all roots by exact algebraic comparison
removes library enumeration order from the public identity. Rational values
remain canonical reduced pairs with positive denominator.

Exact arithmetic does not repair an ambiguous byte document. The Python and
Julia specification readers must reject a repeated JSON member before ordinary
first-wins or last-wins materialization can select the object that is sent to
the verifier. This applies recursively, including inside one algebraic-value
record.

The migration qualification is essential: converting a legacy selector to v3
proves equality to the exact root accepted by the legacy reader. It does not
prove what an external decimal source intended. The required F and joint F/R
spine remint is also unavoidable because canonical content encodings and the
joint gauge rule both changed.

### 2.2 Release-evidence matrix

| Required item | Evidence | Assessment |
|---|---|---|
| 1. Python rejects malformed exact identities; both stacks reject ambiguous bytes | `prototype/db_schema.py`, `prototype/schemas/spec_v3.schema.json`, and `prototype/db_schema_test.py` reject reducible, nonprimitive, negative-leading, malformed-order, out-of-range, and noncanonical rational values. The Python and Julia byte readers reject top-level and nested repeated members before materialization; `prototype/ring_pipeline_test.py` additionally proves the ordinary production door returns `INPUT_INVALID` without creating per-ring output | **Closed locally** |
| 2. Julia separates close roots and rejects malformed identities | `prototype/jl/gate_test.jl` distinguishes roots closer than the legacy selector radius, exercises canonical JSON with a coefficient beyond `Int64`, and rejects reducible, nonprimitive, negative-leading, wrong-order, Boolean-index, out-of-range, and noncanonical rational inputs | **Closed locally** |
| 3. Genuine multiplicity v2/v3 agreement | `prototype/jl/v2_checker_test.jl` rebuilds the genuine `N^{3,3}_3=2` control under exact v3 and compares it with legacy v2 | **Closed locally** |
| 4. One solver-to-spine regression | `prototype/spec_v3_e2e_test.py` and `prototype/jl/spec_v3_e2e_driver.jl` solve all four Ising F tables from N alone, emit and verify non-rational v3 values, pass them through the actual Python ring-result ingester without rewriting, reconstruct the same `QQBar` tables in a fresh Julia process, and run ordinary spine minting | **Closed locally** |
| 5. Legacy compatibility | Existing scalar and matrix positive/negative tests retain v1/v2 fail-closed reading | **Closed locally** |
| 6. Clean-environment byte and platform replay | An empty temporary Julia depot was instantiated and precompiled solely from the pinned Manifest; within it, the end-to-end regression launched two independent startup-free Julia processes, resolved and canonically ordered the four Ising tables, compared every emitted byte, and used a third Julia process to read the Python-ingested objects | **Closed for the initial replay-qualified platform:** the scientific lead designated Darwin arm64 on 2026-07-27. Every additional operating system, architecture, or dependency graph remains unqualified until the same replay passes |
| 7. Migration/remint accounting | The ADR and roadmap name the obligation | **Open; correctly assigned before genesis** |

### 2.3 Remaining release and rollout work

1. Before admitting any additional implementation platform, rerun
   `prototype/spec_v3_e2e_test.py` from an empty Manifest-pinned package
   environment there. An untested platform is unqualified implementation
   evidence, not a scientific scope restriction.
2. Before remint work and genesis, complete the migration inventory and
   disposition manifest.
   Every legacy artifact must end in exactly one of: exact migration,
   compatibility-only retention, invalidation, or unresolved identity.
3. Keep legacy root-selector radii classified as compatibility controls only.
   They must not influence autonomous product objects.

## 3. ADR 0021: nonradical child-chart point count

### 3.1 Mathematical review

For a finite commutative algebra

```text
A = K[x_1, ..., x_n] / I
```

over a characteristic-zero field, the radical of the trace pairing is the
nilradical. Its rank is the dimension of the reduced algebra over `K`, equal
to the number of geometric points over an algebraic closure, including residue
field embeddings and excluding nilpotent scheme multiplicity. This is exactly
the count required for distinct exact catalogue candidates.

The implementation correctly preserves both quantities:

- `vdim` is quotient scheme length;
- `distinct_points` is the trace-form rank when nonreduced;
- `extracted` is the number of distinct exact assignments that survived exact
  reconstruction.

When exact `vdim == extracted`, the scheme-length upper bound plus that many
pairwise distinct terminally verified points proves the direct path without
assuming radicality. Otherwise admission requires replayed
`trace_form_rank == distinct_points == extracted`. Any failure remains
`UNRESOLVED`.

### 3.2 Release-evidence matrix

| Required item | Evidence | Assessment |
|---|---|---|
| 1. Scheme length four, one geometric point | `positive_completeness_test.jl` constructs `QQ[x,y]/(x^2,y^2)`, independently replays `vdim=4`, and obtains trace rank one | **Closed locally** |
| 2. Radical direct path | The full-ideal Fibonacci atlas replays every leaf under `scheme_length_equals_extracted@v1` | **Closed locally** |
| 3. Mutation rejection | The Julia replay now rejects mutations of distinct count, scheme length, point-count method, generator digest, serialized basis, and atlas model; Python contract tests reject corresponding schema/accounting mutations | **Closed locally** |
| 5. Strict campaign rerun | Not due before rule release | **Open; correctly assigned before genesis/product use** |

### 3.3 Wording amendment and evidence boundary

The draft ADR previously said that atlas replay “sums distinct child orbits.”
That was too strong because the atlas does not own the equivalence quotient.
The proposal now says that it sums distinct extracted chart points over
disjoint leaves and that the subsequent shared exact equivalence quotient
produces child orbits.

The current corpus does not supply a natural nonradical Pentagon atlas leaf,
and this audit does not fabricate a fusion category merely to obtain one.
Instead, the regression closes the implementation proposition compositionally:

1. a constructed exact quotient independently proves
   `vdim=4`, `trace_form_rank=1`, and one extracted geometric point;
2. that replay is passed through the exact helper called by the production
   atlas loop, which returns one and rejects scheme length as the contribution;
3. the real atlas regression exercises exhaustive cover reconstruction,
   witness binding, raw point accounting, terminal exact verification, and
   disjointness; and
4. the real exact equivalence regression separately owns orbit
   identification and replays every membership edge.

A naturally occurring nonradical child chart remains valuable future
cross-validation, but it is not silently assumed to exist and is not needed
to change the mathematical theorem. The scientific lead accepted the rule on
2026-07-27; the strict-campaign rerun remains a separate rollout obligation.

## 4. ADR 0022: categorical-refinement children

### 4.1 What is already established

The working proposal has useful exact evidence:

- pivotal operators are reconstructed from supplied F data on complete
  multiplicity blocks;
- pointed `Z3`, Yang--Lee, and `Rep(A4)` controls exercise spherical,
  nonspherical, gauge-transformed, negative-indicator, and nonscalar-block
  behavior;
- balancing checks complete double-braiding matrices rather than traces,
  determinants, or selected entries;
- the source-row/target-column R convention, joint gauge law, double braiding,
  and metric equations are algebraically consistent with one another;
- parent-unitarity witnesses use exact positive Hermitian coordinate metrics
  and survive non-unitary presentation gauges, including a non-diagonal
  `GL(2)` control;
- the primary-source boundary is now stated precisely: Galindo Remark 2.2(ii)
  records the unitary-F-basis criterion and cites Yamagami Section 4, while
  Theorem 3.2 separately proves that every braiding on an already unitary
  fusion category is unitary;
- an explicit finite-group representation writer constructs the genuine
  `N^{3,3}_3=2` `Rep(A4)` F/R parent from intertwiners and the symmetric flip;
  the independent exact checker verifies both complete matrix hexagons under
  v2, v3, and a non-diagonal joint F/R gauge;
- full scalar Laurent-character systems are solved and independently counted;
  missing and duplicate solutions are rejected;
- multiplicity-free parent stabilizers, rather than all ring automorphisms,
  act on child data; the `V4` cocycle control demonstrates the distinction.
- the strict braided campaign now binds parent-only authority in every
  `ring_result`; both its whole-set validator and independent Julia replayer
  reject fields outside the closed F-parent/R-parent row vocabularies, and a
  forced `refinement_children` mutation fails fresh replay.

These results justify continuing the design. They do not yet justify product
child admission.

The scientific review also found two semantic gaps that the earlier draft did
not close:

1. a twist on a rigid braided category determines a pivotal structure through
   the Drinfeld isomorphism, but the current balanced checker neither derives
   that pivotal structure nor binds the balanced child to the corresponding
   pivotal-child identity; and
2. the current positive Gram checker proves parent unitarizability. It does not
   prove that every pivotal, balanced, or ribbon child of that parent is
   compatible with the same dagger. Galindo's unique unitary-ribbon theorem
   must identify one exact enumerated child, not be applied to all ribbon
   children.

The second distinction is mechanically testable on symmetric `Rep(Z2)`: its
standard braided parent is unitary and has the two ribbon twists
`theta[s]=+1` and `theta[s]=-1`, but the negative-twist child has negative
ribbon quantum dimension and is not the canonical unitary-ribbon child. Both
remain valid ribbon children; only their child-compatible-unitarity
classification differs.

### 4.2 Open release obligations

| Obligation | Status and consequence |
|---|---|
| Independently verified multiplicity-bearing braided parent | **Closed locally.** `prototype/mult_control.py` builds `Rep(A4)` F and R from explicit representation matrices, intertwiner bases, and the symmetric flip rather than solving the hexagon under test |
| Matrix hexagon control | **Closed locally.** `Verify.verify_braided_v2` checks both exact matrix equations on all 94 nonempty `Rep(A4)` path-space blocks; scalar embedding, v2/v3 identity, non-diagonal `GL(2)` joint gauge, missing-entry, unit-block, wrong-joint-gauge, and invertible-mutation controls pass |
| Pivotal convention independence | **Partial.** Controls are broad, but the fair-basis/apex reconstruction remains relative to the adopted F/duality convention and needs a convention-locked independent construction or derivation |
| Balanced-to-pivotal lineage | **Coordinate, scalar orbit map, and proposal persistence closed locally; product lineage open.** `verify_balanced_pivotal_lineage_v2` locks EGNO (8.30) to the Bartlett fair pairing/source-row R convention, derives `u[a]=p[a] R_fair[a,a*;unit]` and `gamma[a]=u[a] theta[a]`, replays every pivotal block, and requires ribbon/induced-spherical agreement. The complete-set checker replays both Smith counts and every action square; the quotient layer proves exact braided-to-fusion stabilizer inclusion and orbit descent. The persistent bundle now binds the exact F/R parents and both child endpoints. Pointed `Z3`, semion, both `Rep(Z2)` ribbon children, a non-unit-modulus gauge, strict-inclusion pointed `V4`, and matrix `Rep(A4)` pass. Profile release and multiplicity-v2 lineage remain missing |
| Typed pivotal/balanced/unitary child artifacts | **Scalar pivotal/balanced proposal artifacts closed locally; unitary child and product profiles open.** The strict schema carries full parent envelopes, complete canonical child-coordinate orbits, lineage identities, classifications, and a completeness identity. It has no product authority and does not persist an atomic unitary-child witness |
| Independent persistent child replay | **Persistence boundary closed locally; independent mathematical implementation undecided.** Fresh Julia replay regenerates the complete bundle from the embedded exact parent and canonical-byte compares it. Independent Python code validates exact-root syntax, registry profiles, the R-to-F parent chain, parent-spec based-ring identity, full-envelope references, exact claim keys, Smith cardinalities, stabilizer groups, complete action and quotient-lineage graphs, partitions, classifications, and mutations. It does not independently derive Drinfeld data |
| Complete compatible-metric existence | **Missing.** A supplied positive metric proves a positive witness; rejection or search failure proves no negative existence claim |
| Child-specific compatible unitarity | **Theorem-application primitive closed locally; product/direct paths open.** The Gram checker remains a parent witness only. `verify_unitary_ribbon_child_v2` combines exact induced lineage, positive simple ribbon dimensions, and a complete supplied parent Gram/F/R witness to identify the unique Galindo unitary ribbon child; a rejected metric remains unresolved. `Rep(Z2)` retains both ribbon children and separates the positive compatible child from the exact negative-dimension obstruction. Scalar pivotal/balanced identities now persist, but the direct atomic dagger/standard-duality witness, a typed unitary-child identity/artifact, released theorem certificate, independent mathematical replay, and complete metric-existence decision remain missing |
| Persistent scalar parent-stabilizer trial | **Closed locally at proposal scope.** The bundle requires its canonical child identity partition to equal the independently replayed stabilizer quotient; gauge/relabel invariance, conjugate-parent separation, rank-one empty-coordinate, complete-empty-set, and mutation controls pass |
| Multiplicity `equivalence@v2` | **Missing.** The complete strict-unit source equations and product-`GL` factor/path census now persist in a proposal artifact with fresh Julia and independent pure-Python reconstruction. That artifact verifies no quotient-theorem hypothesis and explicitly leaves the strict-unit-to-full-`G` bridge, quotient presentation, negative orbit decision, exactly-once count, and child extension open. Continuous nonabelian parent stabilizers cannot be inferred from the scalar trial |
| Historical diagnostic-field migration | **Missing.** Existing pseudo-unitary classifier fields cannot silently become child rows |

The scalar quotient audit additionally closed a partial-proposition
admission gap. Certified F and joint F/R quotient paths now reconstruct the
complete coordinate-key universes from `N`, ignore caller key order, and
reject omitted, repeated, extra, or table-absent coordinates. The generic
torus-signature primitive remains available for algebraic controls, but a
caller-selected coordinate subset cannot receive a certified parent-quotient
verdict.

### 4.3 Recommended policy

Keep the strict F/R campaign parent-only. It may produce exact fusion and
braided parent artifacts under accepted ADR 0020 and ADR 0021, but it must not:

- mint pivotal, spherical, balanced, ribbon, modular-child, or compatible-unitary
  rows;
- treat canonical pseudo-unitary diagnostics as complete child enumeration;
- treat a balanced twist as a complete child without its replayed
  persistent identity-bound Drinfeld lineage and stabilizer equivariance;
- inherit a parent-unitarity witness as proof for every refinement child;
- infer non-unitarizability from failure of one metric witness or bounded
  metric search; or
- apply multiplicity-free child equivalence to a multiplicity-bearing parent.

That parent-only condition is now mechanically bound at the manifest,
individual-result, whole-set-validation, and independent-replay boundaries.
It is a firewall, not an implementation of the missing child contract.

ADR 0022 has been amended to make induced-pivotal lineage and parent/child
unitarity separation normative. The scientific lead accepted that amended
design and the explicit
`egno-8.30__bartlett-pairing-fair__source-row-r@v1` coordinate convention on
2026-07-27. The scalar proposal now supplies persistent child evidence,
parent binding, identity-bound induced lineage, and stabilizer replay.
Product-child authority remains deferred until profile release,
child-specific unitary compatibility, compatible-metric existence
completeness, the required assurance decision on independent mathematical
replay, and `equivalence@v2` close.

## 5. ADR 0023: collision-safe canonical scientific identity

### 5.1 Mathematical and protocol review

The current 64-bit spine prefix and 96-bit event prefix are not acceptable as
authoritative scientific equality. Checking that the present filenames are
distinct is empirical evidence about one corpus, not a proof that canonical
objects cannot alias.

The follow-up source audit found that the old spine preimage also hashes the
incoming sparse-`N` row order. It is therefore not enough to retain all 256
bits of the old digest: a presentation-only row permutation can change the
address.

A further adversarial control found that the first successor implementation
still computed F and joint F/R gauge signatures in incoming label coordinates.
The exact integer-kernel basis is coordinate-order dependent: the same exact
Ising F table produced different serialized signatures after changing only the
incoming label order. The repaired proposal first pulls `(N,F,R)` into one
canonical based-ring coordinate system and only then computes and minimizes
the complete signature over the canonical ring automorphism group. Renaming
the unit and both non-unit objects, reordering labels, and reversing sparse
rows now reproduce identical F signatures, joint F/R signatures, and full
spine identities.

The successor projection mints a separate based-ring identity by
lexicographically minimizing the complete exact tensor over every unit- and
duality-compatible simple-object relabeling. The F and joint F/R identities
then bind that based-ring identity and the complete categorical orbit
signature. The pre-amendment staging writer requires one typed origin
certificate. The amended product contract instead requires a nonempty
canonical set of every validated origin: category-coordinate records bind to
replayed L0 leaves in the declared rank-by-multiplicity window, while
symmetry-coordinate records bind to exact versioned
construction/family-manifest members. Both routes must reproduce the same
canonical based-ring identity; symmetry records inside the current L0 window
are cross-checked against it, while higher-rank symmetry records do not
pretend to carry an L0-completeness claim. An origin cannot choose that window
itself, and replay assertion fields do not self-authorize: the released writer
supplies one frozen L0 window plus fixed replay and construction validators.

The exact relabeling minimum is a correctness-preserving proposal
implementation, not yet a scalable one. For an all-self-dual `A1` family it
enumerates factorially many labelings. The levels-1--4 S0 control is safe, but
high-level symmetry generation requires a lossless canonical-labeling
algorithm or certificate that reproduces the same exact tensor. A permanent
level cutoff or presentation-dependent shortcut is not an acceptable release
answer.

ADR 0023 has the right correctness boundary:

- the canonical value language excludes floating-point ambiguity;
- the domain and namespace are part of the hashed preimage;
- the complete SHA-256 digest and exact payload are persisted;
- validity-event sequence is outer log order rather than identity, while its
  evidence-reference set is canonically ordered;
- a digest is an address, not an equality oracle; and
- an equal address is idempotent only after complete canonical-byte equality.

This makes a true digest collision fail closed rather than assigning false
equality. It does not prove collision impossibility, and it does not need to.
The rule is safe because collision cannot authorize merge, overwrite,
membership, or release.

The deeper implementation review nevertheless found four design obligations
that the pre-amendment draft did not state strongly enough:

1. **The gauge-character lattice needs a canonical basis.** Pulling F/R data
   into canonical based-ring coordinates removes presentation-label
   dependence, but `Nemo.kernel` still returns one basis of an integer
   kernel. A different unimodular basis describes the same character lattice
   and produces a different ordered invariant vector. Public identity must use
   a mathematically unique saturated-lattice normal form, such as a precisely
   specified row-Hermite convention, with independent replay. A
   backend-selected basis cannot enter the canonical preimage.
2. **Every scientific reference must close against an exact identity
   envelope.** The pre-increment R-spine validator checked only that
   `parent_spine` resolved to some F-level record; it did not compare the
   nested based-ring identity and canonical F-orbit signature. The event-v2
   proposal accepts an arbitrary `subject_id` plus a detached payload hash.
   Parent, event-subject, relation, migration-target, and downstream
   correspondence references must embed or resolve the expected complete
   canonical identity and compare its bytes. A second digest is still an
   address, not equality evidence.
3. **Scientific-object identity and record identity must remain separate.**
   Two rows with the same exact spine envelope but different validated
   provenance, origins, members, or later evidence are not a SHA collision.
   The current singular `origin` and equal-spine/different-document quarantine
   would force category-coordinate and symmetry-coordinate discoveries of one
   object to discard provenance or conflict. The released assembler needs a
   deterministic nonempty set of typed origins/provenance edges and typed
   merge, conflict, or append-only supersession semantics. Only different
   canonical **identity envelopes** at one address are digest collisions.
4. **“Closed world” needs a released scope manifest.** The current 1,953-item
   scan is closed over the present repository worktree. Genesis closure must
   bind every authoritative canon and reference root named by a release
   manifest, including theory, realization, campaign, and correspondence
   surfaces as applicable. Repository-local success cannot silently define a
   smaller migration universe.

These are amendments to the protocol contract, not requests to shorten the
digest or relax fail-closed behavior. The 2026-07-27 amended proposal now
makes all four obligations normative and additionally binds product
domain/namespace selection through a released identity-domain registry. The
staging implementation still lacks complete rollout of those requirements.
It now contains isolated local implementations of the canonical lattice,
R-parent and event-v3 closure, and proposal-only identity-domain registry, but
none is a released product rule.

### 5.2 Release-evidence matrix

| Required item | Evidence | Assessment |
|---|---|---|
| 1. Independent canonical bytes and full digests | `prototype/canonical_identity.py`, `prototype/jl/src/CanonicalIdentity.jl`, and the shared committed fixture reproduce the same arbitrary-integer, Unicode, nested, domain-separated vectors | **Closed locally** |
| 2. Malformed-value and parser rejection | Independent Python and Julia parsing boundaries reject duplicate keys before object materialization, floats/exponents, non-finite values where the host parser admits them, non-NFC strings, lone surrogates, trailing content, malformed domain/namespace values, payload/digest mutations, and short identifiers | **Closed locally** |
| 3. Forced equal-address/different-object-envelope collision | Both implementations reject unequal canonical envelopes at the primitive. The proposal-only Python writer injects a deterministic equal full digest, preserves both conflicting bytes, writes a portable quarantine manifest, and creates no target identity | **Closed locally at the proposal primitive/writer boundary; production wiring remains gated** |
| 4. Object idempotence versus record reconciliation | The no-overwrite object writer validates and byte-compares an object envelope before returning idempotent. The normalized-record proposal gives compatible evidence additions new SR identities with exact `supersedes` references; old revisions remain immutable, the history is acyclic, and one active head is selected only by explicit supersession | **Closed locally at the proposal mechanism.** Product persistence, released profile validators, all-root migration, and independent remint remain gated |
| 5. Spine writer collision controls | A temporary full-identity spine ingest rejects within-batch and existing-state forced object-envelope collisions with quarantine. The released short-ID writer rejects detectable differing content before related writes | **Detectable-collision hardening closed; full production identity release remains open** |
| 6. Released identity-domain registry | `identity_domain_registry_proposal.json` is one canonical exact-JSON line whose SHA-256 is independently bound by Python and Julia. Both implementations resolve the same nineteen BR, NOCAT/F/R SP, event-v3, OR/PV/MB/RL/RC, SR, MRS/MSR/MUI/MUM, pivotal-child, balanced-child, refinement-lineage, and refinement-completeness entries and reject duplicate keys, noncanonical bytes, unordered or duplicate profiles, reused domains, unregistered caller choices, content-hash drift, post-load mutation, and proposal-as-released use. Proposal scientific mint/validate calls recheck the binding, and all pre-existing identity fixtures are unchanged | **Partial.** The content-bound registry mechanism and proposed mapping are closed locally. Its activation is explicitly `proposal-only`; no human-reviewed release manifest binds a released registry or edge-profile validator set, so it has no product authority |
| 7. Canonical based-ring projection | Python and Julia consume one committed F/R/NOCAT fixture, canonicalize N identically, preserve complete orbit-signature preimages, and produce the same current proposal IDs. Julia recomputes exact Ising signatures after label reordering and simultaneous renaming; pointed Z3 covers a nonunique minimizing ring map | **Canonical-coordinate semantics closed locally; scalable lossless canonical labeling and product release remain open** |
| 8. Canonical saturated gauge-lattice signature | An isolated Julia/Nemo producer computes the integer left kernel and canonical row-Hermite basis, then independently checks annihilation, full nullity, SNF saturation, and normal form. Python/SymPy reconstructs the same controls by Smith decomposition and a separately implemented row-Hermite conversion. Exact Ising tests cover arbitrary vertex gauges, a non-orbit mutation, relabeling, and unimodular backend-basis mutation | **Core primitive closed locally; identity wiring remains gated.** The legacy/staging identity path deliberately retains its prior signature until the released successor profile and migration exist. Cross-stack product-envelope remint remains open |
| 9. Exact reference closure | Relation records carry expected identity envelopes and compare them when present. The local successor R validator embeds and recomputes the complete expected F-parent envelope, and event v3 resolves and byte-compares its complete subject identity plus cited evidence bytes. The normalized MB and RC edges now resolve both endpoints through closed registries, run domain-specific endpoint validators, and replay every evidence artifact as the exact assertion. A genesis-ready migration plan resolves every complete target envelope byte-for-byte in a closed target set and rejects compatibility-only event-v2 targets | **Closed locally for the proposal reference mechanisms.** The local resolver sets are not a released all-root manifest or real disposition set, released endpoint/profile validators do not yet exist, and no product identity profile is active |
| 10. Lossless multi-origin record assembly | `spine_record.py` assigns independent registered OR/PV/MB/RL/RC identities, retains complete endpoints, canonically assembles their exact references in SR revisions, and rejects unknown profiles. Category and symmetry origins coexist without re-keying SP; an in-window symmetry revision requires its separate exact category edge. Mandatory membership/correspondence and profile-declared exclusivity keys produce typed conflicts on unequal valid values. Compatible additions create immutable acyclic revisions with exact `supersedes`; presentation-local fields remain edge-scoped | **Closed locally at the normalized proposal mechanism.** Clean-snapshot L0 authority, released edge-profile validators, product persistence/snapshot selection, complete S1 construction, cross-language remint, and rollout remain open |
| 11. Event identity/order and consumer closure | Event-v3 identity excludes log sequence, canonically orders evidence references, rejects duplicate occurrences, resolves and byte-compares the complete subject envelope, hashes cited bytes, dispatches the registered replay profile, and repeats those checks in the consumer | **Closed locally for the proposal v3 event.** Event v2 remains compatibility-only proposal evidence, and product activation still depends on the registry, complete reference universe, record model, manifest, and remint |
| 12. All-root migration-universe manifest | The earlier repository-wide development scan identifies 1,953 items. The new proposal mechanism separately content-binds eleven required genesis surface classes, logical roots, root-scanner and format-validator profiles, complete tree snapshots, exactly-once file classifications, format-aware complete item scans, all item/scan envelopes, full replay, and exact downstream item accounting. A caller-provided implementation cannot authorize an unregistered format. Byte-identical distinct logical roots remain separate provenance and no physical paths persist | **Closed locally at the proposal mechanism; genesis product remains open.** The registry and scanners have no release authority, only synthetic roots were exercised, no manifest over the real authoritative roots was published, and every real disposition remains open |
| 13. Independent remint and exactly-once replay | No production-v1 reader/writer has changed and no real item has been disposed or reminted | **Open** |

### 5.3 Decision and activation policy

The scientific lead first authorized **AMEND** and then accepted the resulting
scientific design on 2026-07-27. ADR 0023 preserves the strict cross-language
exact value language, domain separation, canonical based-ring semantics, full
digest, retained preimage, and different-object-envelope collision quarantine
while adding:

- a unique row-Hermite basis of the complete saturated gauge-character
  lattice with independent span/saturation replay;
- a released identity-domain registry and exact envelope closure for every
  parent, subject, relation, membership, migration, and correspondence
  reference;
- separate immutable object and record identities, lossless canonical
  multi-origin assembly, typed conflicts, and append-only supersession; and
- a released all-root migration-universe manifest with format-aware surface
  validators.

The scientific lead accepted the amended design on 2026-07-27. This releases
only the prospective scientific contract, not the current staging schemas,
current identities, or production behavior.

The current canonical KB still consumes v1 records, the item inventory
contains no scientific dispositions, and no independent remint has run.
Product activation remains deferred after any design acceptance. No old
`SP-` or `EV-` identifier may be padded, reinterpreted, or silently
grandfathered.

## 6. Local replay record

The focused rule-gate suite replayed on 2026-07-27 under Darwin arm64,
CPython 3.12.13, Julia 1.12.6, requirements lock
`c47a1180ef31dc4b98dfd1b859c224278ac4a987b0a0221ad8d4e75b9071e494`,
and Julia Manifest lock
`cf539c9613515c851b95ecf04b25c2e7025ca45befd0594486bc882d6ded37dd`:

| Regression | Result |
|---|---|
| `prototype/db_schema_test.py` | PASS; all contract assertions and 125 off-contract rejections, including duplicate-key, strict-request type/binding, rank-one-route, and complete quotient-coordinate-universe mutations |
| `prototype/jl/gate_test.jl` | PASS; exact-root negatives, all four Ising solver tables, native-integer capability residual, typed malformed-input handling, and unknown-backend/missing-file `UNRESOLVED` semantics verified |
| `prototype/jl/positive_completeness_test.jl` | PASS; six exact radical/nonradical trace-form controls, full-atlas, mutation, terminal, and quotient controls |
| `prototype/trace_form_independent_test.py` | PASS; an independent SymPy standard-monomial/multiplication-matrix implementation reproduces the six Julia trace-rank controls and rejects a positive-dimensional quotient |
| `prototype/spec_v3_e2e_test.py` | PASS both in the persistent environment and after an empty temporary Julia depot was instantiated from the lock; two independent four-table emissions byte-identical, four Python-ingested tables reconstructed exactly, and two F spines minted |
| `prototype/mult_control_test.py` | PASS; the explicit-representation writer exactly reproduces the committed 123-F/15-R braided `Rep(A4)` fixture |
| `prototype/jl/matrix_hexagon_test.jl` | PASS; scalar embedding plus 48 matrix-parent assertions covering v2/v3, 94 path-space blocks, exact symmetry, non-diagonal joint gauge, completeness, unit convention, and equation mutation |
| `prototype/canonical_identity_test.py` and `prototype/jl/canonical_identity_test.jl` | PASS; independent exact canonical bytes, Unicode-scalar key order, minimal control-character escaping, strict duplicate-key and malformed-value parsing, full domain-separated identities, the cross-language collision primitive, Python canonical-byte idempotence, and forced spine/event collision quarantine |
| `prototype/identity_domain_registry_test.py` and `prototype/jl/identity_domain_registry_test.jl` | PASS; both implementations bind the same nineteen exact proposal entries and registry digest, reject malformed/duplicate/unordered/reused/caller-selected inputs and post-load mutation, and reject proposal-as-released use |
| `prototype/jl/refinement_artifact_test.jl` and `prototype/scalar_refinement_artifact_test.py` | PASS; the exact Julia core freshly regenerates the parent-bound scalar bundle, while Python independently replays its strict schema, exact roots, R-to-F and parent-spec identity binding, full reference envelopes, exact claim keys, Smith counts, stabilizer groups, complete action/lineage graphs, partitions, classifications, and reminted mutations. Z3 gauge/relabel invariance, conjugate-parent separation, rank-one empty coordinates, and complete empty-set representation pass |
| `prototype/migration_universe_test.py` | PASS; eleven required surface classes are jointly covered through complete movable logical roots, registry-bound scanner/format profiles, exactly-once file classification, full format scans, full embedded MUI/MRS/MUM envelopes, scanner replay, and exact item accounting. Missing/changed roots, physical aliases, scanner-time mutation, unclassified files, unknown or caller-selected format/surface/profile, incomplete scans, changed replay, and missing/extra dispositions fail; byte-identical distinct logical roots remain separate provenance |
| `prototype/spine_record_test.py` | PASS; all five immutable edge types and SR revisions resolve exact endpoints, replay exact edge assertions, retain category/symmetry origins together, reject changed/unknown evidence and caller-selected domains, preserve source-local context, produce order-invariant records, keep superseded revisions immutable, reject open history and sibling heads, and raise typed conflicts for incompatible valid same-layer claims |
| `prototype/spine_origin_test.py` | PASS; exact L0 leaf and replay binding, fixed fresh-Julia command-adapter construction, failed or byte-changed command-output rejection, unauthorized replay rejection, portable evidence-root paths, writer-supplied window enforcement, registered symmetry construction dispatch, based-ring equality, and in/out-of-window mutations |
| `prototype/jl/l0_exhaustion_test.jl` | PASS; durable partial state, lossless resume, deterministic prefix-cover reconstruction, every-subtree fresh replay, exact accepted-ring union, prefix-depth invariance, and tamper rejection |
| `prototype/kb_identity_v2_test.py` and `prototype/jl/spine_identity_v2_test.jl` | PASS; independent canonical N projection, shared F/R/NOCAT full IDs, exact Ising F and joint F/R signature recomputation under label reorder and unit/non-unit renaming, pointed Z3 nonunique-minimizer invariance, event sequence/evidence-order invariance, parent and relation preimage closure, serialized complete-set publication, idempotence, competing-writer rejection, mutation rejection, and forced full-digest collision quarantine |
| `prototype/canonical_identity_migration_test.py` | PASS; all 1,953 current items are closed-world classified, an unclassified old-ID surface fails, inventory and plan bytes are content-bound, typed targets and evidence hashes are checked, omitted items fail, genesis resolves each exact target in a closed set, compatibility-only event-v2 targets fail, and every unresolved item is rejected |
| `prototype/kb_spine_test.py` and `prototype/kb_validity_test.py` | PASS; released short-ID writers and consumers reject detectable within-batch, existing-state, writer-side event, and consumer-side event collisions without mutating the accepted state |
| `prototype/rank_one_braided_replay_test.py` | PASS; a fresh strict N-only rank-one producer persists F-quotient memberships and the independent process replays every F and joint F/R quotient check; supplied F-only and F/R inputs remain `UNRESOLVED` when asked for global F completeness; a forced refinement-child field is rejected by fresh replay |

After the normalized-record and all-root mechanism increments and their
science-first re-audits, the
checkpoint and registries parsed, the task ledger validated with 205 events,
and the 56-entry boundary registry still accounted for all 73 Julia and 18
Python CLI controls. The complete pre-push suite, incremental privacy scan,
focused Python/Julia identity regressions, and diff check passed. No released
ruleset, current-KB object, legacy identifier, migration disposition, or
production writer changed; these proposal controls do not activate the new
profiles.

After the exact serializer, selector-free matrix-spec emitter, and
Rep(A4)-ring proposal-certificate work landed in the working milestone, the
0020 empty-depot test was repeated from the pinned Manifest. Two fresh solver
processes again emitted four byte-identical Ising tables, the Python ingester
preserved all exact values, and a third fresh Julia process reconstructed all
four tables and minted two F spines. This is current working-tree gate
preflight. The eventual strict campaign identity must still bind the final
clean Git snapshot; this replay does not authorize an unfrozen tree.

This is current-host evidence. It is not a declaration that another operating
system, architecture, dependency graph, or future ruleset is supported.

The later science-first re-audit found that the exact specification loader had
classified a native-integer addressability failure, and more generally every
untyped loader exception, as invalid input. The first case now has a typed
capability residual; explicit byte/value-contract failures have dedicated
input-error types; missing files plus unknown parser/backend failures remain
`UNRESOLVED`; and cancellation or process-level memory exhaustion propagates
to the operational supervisor. The same audit added the independent SymPy
trace-form implementation and exact R-parent/event-v3 reference closure. These
increments pass locally but do not alter the deferred product gates recorded
above.

## 7. Ordered next actions

Rule acceptance and KB migration are distinct events. Accepting 0020, 0021,
0022, or the design of 0023
changes the authority of the named mathematical and serialization contracts;
it must not edit `autotqft-rules@0.2`, reinterpret any existing entry, or stamp
historical objects as if they had been reminted. The strict braided campaign
is deliberately no-ingest. A later append-only ruleset release may become
current only together with complete item-accounted exact-root migration,
coordinated F/joint-FR remint, independent replay, and zero unresolved
identity rows.

1. Record the 2026-07-27 scientific-lead acceptance of ADR 0020, ADR 0021,
   amended ADR 0022, and amended ADR 0023. Product activation for ADR 0022 and
   ADR 0023 remains deferred until their implementation and release evidence
   close.
2. Preserve Darwin arm64 as the initial replay-qualified platform and require
   the same empty-depot replay before any additional platform is admitted.
3. Rerun the strict full-atlas/braided campaign under accepted ADR 0021 before
   any old-semantics artifact can enter the product.
4. Implement accepted ADR 0023 in the proposal spine/event/record shapes,
   carrying the locally closed canonical saturated gauge-lattice, exact
   R-parent, event-v3 subject/evidence, and content-bound proposal registry
   into a human-reviewed released successor profile, then complete
   membership/migration/correspondence reference closure,
   object/record separation, multi-origin assembly, and the all-root migration
   manifest. Only after all release evidence closes may the canonical
   whole-product writer and readers activate it. The current staging writers
   and repository-local inventory gate predate the amendments; they do not
   mutate the current v1 KB or authorize product output.
5. Freeze the strict braided-parent campaign contract and run it without
   refinement-child writes.
6. Before genesis, execute the item-accounted exact-root and identity
   migrations and the coordinated F/joint-FR spine remint.
7. Use the closed braided `Rep(A4)` matrix parent as the positive control while
   defining and replaying the 0022 child schema, parent binding, completeness
   witness, compatible-metric artifact, and multiplicity
   `equivalence@v2`.

This order avoids both failure modes: delaying parent verification on an
unfinished child layer, and allowing an unfinished child layer to acquire
authority from already verified parents.
