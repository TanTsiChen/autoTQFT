# 0034 — Exact primary-artifact envelopes and validator boundaries

**Status:** accepted prospective scientific-design decision, 2026-07-29,
after science-first boundary audit; proposal-only `N`, local-validity `F`,
multiplicity-free scalar-`F` semantic-subject, local-validity `R`, and
multiplicity-free scalar joint-`F/R` single-presentation semantic-subject
vertical slices, plus the local-validity pivotal and multiplicity-free scalar
pivotal single-child semantic-subject slices, implemented; global
child/braiding enumeration and quotient, general matrix equivalence, remaining
profiles, independent mathematical release replay, immutable rule release, and
product activation deferred

**Builds on:**
[ADR 0020](0020-exact-algebraic-root-identity.md),
[ADR 0022](0022-exact-categorical-refinement-child-contract.md),
[ADR 0023](0023-collision-safe-canonical-scientific-identity.md),
[ADR 0024](0024-claim-calibrated-verification-lanes.md),
[ADR 0027](0027-stage-i-core-characterization-vocabulary.md),
[ADR 0028](0028-normalized-immutable-claim-ledger-and-assembled-view.md),
[ADR 0031](0031-native-profile-external-record-reproduction-and-union-closure.md),
and
[ADR 0032](0032-artifact-role-cardinality-and-coalescence.md)

**Pre-acceptance audit:**
[ADR-0034 science-first boundary audit](../reports/adr-0034-science-first-boundary-audit-2026-07-29.md)

## Context

The successor Atlas registry correctly says that complete exact `N/F` are
primary data for a fusion category and that a braided, modular, or unitary
modular object additionally needs complete exact `R` and the applicable
refinement coordinates. It also gives each semantic artifact role a distinct
identity profile and retains multiple validated presentations.

The current implementation does not yet define the released bytes behind those
profiles. Proposal tests use a synthetic artifact body and a caller-supplied
callback. Existing exact artifacts have different purposes: spine identities,
solver problem presentations, orbit certificates, scalar-refinement bundles,
matrix equation schemes, family manifests, and campaign receipts do not assert
the same proposition. Choosing one of them by convenience would either omit
primary data or incorrectly make a solver-specific artifact mandatory for
every category.

The first draft correctly separated complete logical coordinates from search
evidence and rejected lossy sparse semantics. Its science-first audit found
that this was not yet a closed release boundary. It did not separate physical
blob identity, decoded coordinate-presentation identity, categorical validity,
and semantic category identity sharply enough; it abbreviated the complete
matrix and compatible-unitarity obligations; and it used “full ideal” without
distinguishing an ideal from its finite defining presentation or a computed
Groebner basis.

This accepted prospective design records the corrected logical boundary. It
does not select a storage optimization, activate a schema, accept an
implementation, or release a validator.

## Decision

### D0 — Scope is the Stage-I semisimple category Atlas

This decision governs finite, semisimple, complex-linear bosonic fusion,
braided, pivotal, balanced, ribbon, modular, and compatible-unitary category
profiles in the current Stage-I Atlas. It governs skeletal exact coordinate
presentations and their evidence.

It is not a definition of an arbitrary TQFT, a topological phase, a lattice
realization, a fermionic or non-semisimple category, a higher category, or any
future demand-pulled profile. A proved category receives only its exact
category-level claim. TQFT anomaly or central-charge lifts and physical
realizations retain their separate typed contracts.

### D1 — Blob, logical presentation, validity, and semantic subject are separate layers

The release model has four ordered layers:

1. A **physical blob** is an exact byte object under one encoding. Its content
   identity preserves those bytes and their encoding profile; provenance is
   retained in separate immutable records rather than folded into identity.
2. A **logical coordinate presentation** is the canonical, fully decoded
   coordinate function together with its exact parent references, scalar
   language, fusion-space bases, unit, duality, ordering, gauge, and convention
   envelope. Its identity is independent of a lossless physical encoding.
3. A **profile-validity claim** proves or refutes the applicable category
   axioms for that presentation. A well-formed presentation is not thereby a
   category.
4. A **semantic subject identity** is minted only after the required validity
   and released exact equivalence rules establish the applicable category or
   refinement-child equivalence class.

The mandatory order is therefore:

```text
physical bytes
  -> decoded complete coordinate presentation
  -> exact profile proposition
  -> claim-required exact equivalence and semantic subject
  -> guarded admission
```

An artifact validator may recompute a presentation identity and validate
references to already proved parents. It may not create a valid fusion,
braided, refinement, modular, or unitary subject merely from parseable bytes.
An inconsistent extension remains a content-bound candidate/attempt artifact
and may support a refutation; it never enters the product as a category
subject.

The current proposal registry phrase
`artifact-body-binds-exact-subject-envelope@v1` must therefore receive a
successor meaning that distinguishes presentation-subject binding from
admitted semantic-subject identity. It may not be silently reinterpreted.

### D2 — A primary logical artifact is complete exact coordinate data, not a verdict or search proof

An `N`, `F`, `R`, pivotal, or balanced primary artifact represents one exact
coordinate presentation bound to its registered direct parent presentations.
It contains or losslessly reconstructs the complete logical coordinate
function required by its profile and every datum needed to interpret that
function.

The primary-artifact validator establishes unambiguous bytes, canonical
decoding, coordinate-universe closure, exact scalar and convention closure,
direct-parent references, and lossless reconstruction. It issues no category
verdict and proves no search, quotient, novelty, census, or database-coverage
claim.

A compatible-unitary metric is a profile witness rather than a coordinate
root. Its separate obligations are fixed in D7. Search ideals, chart atlases,
equivalence certificates, and campaign receipts are assurance or campaign
artifacts. They never substitute for a missing primary coordinate role.

### D3 — Physical sparsity or a compact constructor is allowed only as a released lossless encoding

The scientific coordinate object is the full function on an independently
reconstructed finite coordinate universe. A physical encoding may be dense,
sparse, compressed, or a compact exact constructor. It may omit canonical
zeros, strict-unit coordinates, or other reconstructible entries only when all
of the following hold:

1. a released profile independently reconstructs the complete logical key
   universe from the declared parents and conventions;
2. a content-bound decoder deterministically assigns every logical key exactly
   one exact value;
3. the canonical logical serialization of the reconstructed full function is
   compared, rather than the incidental sparse/dense blob spelling; and
4. the decoder, encoding version, dependencies, and exact constructor inputs
   are bound by the release manifest.

An omitted key without that rule, a caller-selected sparse convention, a
top-k list, a support guess, or failure to enumerate the coordinate domain is
incomplete input. It cannot be interpreted as zero or as a scientific
negative. A logically empty coordinate universe is valid when independently
derived, as for the applicable rank-one strict-unit presentation; it is not the
same as a missing artifact.

Two blobs that decode to the same canonical logical presentation have the same
logical artifact identity while retaining distinct blob/provenance records.
Two different bases, gauges, label presentations, or exact coordinate
functions remain different logical presentations even when a later exact
equivalence claim binds them to one semantic category.

No materialization, streaming, compression, RAM, or wall-time strategy is a
truth condition.

### D4 — The `N` artifact fixes the complete fusion-tensor presentation

An `n_coordinates` logical artifact contains or losslessly reconstructs:

- the complete finite simple-object index set and tensor unit;
- the declared exact duality permutation and its presentation convention;
- every integer fusion coefficient on the complete ordered triple domain;
- the canonical logical ordering and value language; and
- the exact decoder and parent-free presentation envelope.

Display names, ranks, fingerprints, modular data, or an external row cannot
replace the complete tensor. Nonnegativity, unit and duality consistency,
associativity, Frobenius reciprocity, and the remaining based-ring axioms are
independently checked proposition obligations. Only after those obligations
pass may the canonical based-ring identity be minted. A syntactically complete
but invalid integer tensor remains a candidate presentation, not a based ring.

### D5 — `F` and `R` artifacts bind complete matrix presentations and exact scalar semantics

An `f_coordinates` logical artifact binds one exact `N` parent presentation
and contains or reconstructs every admissible associator block and matrix
entry. Its profile fixes at least:

- all external and intermediate simple labels;
- every multiplicity index and the ordered basis of each
  `Hom(c, a tensor b)` fusion space;
- the source and target direct-sum block order and associator direction;
- unitors or the exact released strict-unit reconstruction;
- evaluation, coevaluation, duality, and rigidity conventions needed to
  interpret the presentation;
- the presentation gauge action and simple-label ordering; and
- every exact scalar in the released value language.

The artifact may be parsed and retained before its parent claim closes, but a
fusion-profile proposition or admission requires the bound `N` parent to have
independently passed its based-ring proposition.

An `r_coordinates` logical artifact analogously binds one exact `F` parent and
contains or reconstructs every admissible braiding block. Its profile fixes the
source and target fusion-space bases and the accepted source-row/target-column
matrix convention. A braided-profile proposition or admission requires the
bound `F` parent to have independently passed its fusion-category proposition.
Missing, repeated, extra, out-of-domain, or table-absent coordinates fail
closed.

The scalar contract distinguishes the canonical algebraic-value language from
an optional common number-field presentation. Individual `spec@v3` roots may
be compared in the fixed algebraic closure without requiring a primitive
element. If an artifact declares a common field, every generator, basis,
embedding, coercion, and conjugation map needed by its claims is exact and
content-bound.

For the complex semisimple fusion-category scope, ENO Theorem 2.30 establishes
the existence of an algebraic-number-field model. The release review must bind
that theorem and separately close the exact algebraic-presentation bridge for
every selected braiding and refinement profile; implementation support for
`QQBar` alone is not a completeness proof and no arbitrary incoming gauge is
required to be algebraic.
<!-- scientific-ref: ENO_algebraic_number_field_model@arxiv_math_0203060v11 -->

The consumer independently reconstructs the complete coordinate universes,
expands the released encoding, and compares the canonical logical functions.
A presentation digest, orbit count, `S/T`, or matching fingerprint cannot
substitute for this process.

### D6 — Validity and equivalence are proposition- and claim-calibrated

After logical artifact validation, the ordinary exact proposition validators
replay the complete applicable local axioms. These include the based-ring
axioms for `N`; associator block invertibility, pentagons, and rigidity for
`F`; braiding block invertibility and both hexagons for `R`; and the complete
refinement obligations for each selected child profile. A theorem-derived or
symmetry-derived constructor does not waive these direct checks when the
complete coordinates are available.

Only a profile-valid presentation may enter semantic identity resolution.
Released exact equivalence may then relate several presentations to one
category or refinement child. Artifact validation does not itself run or
claim a solution-family exhaustion, global quotient, family census, or product
genesis.

The selected scientific claim determines the remaining identity obligation:

- one-object existence needs the complete valid presentation, not a global
  enumeration;
- reference-scoped novelty additionally needs every required candidate-centred
  exact comparison;
- a finite census needs solution-family and global-equivalence-quotient
  exhaustion; and
- product genesis needs exactly-once identity over every released finite
  window and family manifest.

> **ADR-0047 successor note (2026-08-20):** preserve the historical claim list
> above, but current external discovery status is
> `THREE_DATABASE_UNMATCHED` and requires complete role-aware comparison only
> with the authenticated AnyonWiki, GHY, and finite-Kac category-reference
> scopes. It is separate from own-canon internal identity and has no open-
> literature completion conjunct.

Unsupported equivalence remains `UNRESOLVED`. It never causes presentation
selection, a novelty conclusion, or an implicit merge.

### D7 — Refinement and compatible-unitarity artifacts preserve the full child contract

Pivotal and balanced logical artifacts contain the complete applicable child
coordinates and bind their exact parent presentations. Their validators use
the complete profile-specific universes and conventions accepted by ADR 0022;
they do not replace matrix equality by traces, determinants, samples, or
producer annotations.

A balanced artifact binds its exact braided parent, the convention-locked
Drinfeld isomorphism, the derived pivotal coordinates, the exact induced
pivotal child, and the common fusion-parent joins. Under the accepted EGNO
convention the pivotal lineage is `j = u compose theta`; it is derived and
replayed rather than trusted from the producer.
<!-- scientific-ref: EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30 -->
<!-- scientific-ref: Bartlett_pivotal_indicator_and_operator_formula@arxiv_1502_02882v2 -->

A positive compatible-unitarity witness for one exact ribbon child binds and
checks at least:

- the exact conjugation embedding;
- every positive-definite Hermitian fusion-space Gram block;
- tensor/dagger compatibility and every associator isometry;
- compatible standard duality solutions;
- braiding isometry directly or through a checked application of the released
  automatic-unitarity theorem;
- the induced pivotal structure, exact twist, ribbon predicate, and the same
  exact ribbon-child identity; and
- every positivity and theorem hypothesis used to identify that child.

This preserves ADR 0022's distinction between parent unitarizability and
child-compatible unitarity. A parent metric alone does not promote every
ribbon child. Yamagami's basis criterion and Galindo's automatic-braiding and
unique-unitary-ribbon results apply only after their complete hypotheses and
coordinate translations are checked.
<!-- scientific-ref: Yamagami_unitary_F_basis_criterion@doi_10.2969_jmsj_1191593955 -->
<!-- scientific-ref: Galindo_unitary_braiding_and_ribbon@arxiv_1209_2022v3 -->

A positive metric is an existence witness. Its absence, one rejected metric,
timeout, bounded ansatz, or unsupported representation cannot prove
nonexistence. A negative compatible-unitarity claim requires a complete exact
decision of the relevant existence proposition or an applicable checked
theorem obstruction. For a proved exact ribbon child, Galindo's positivity
necessity makes both a nonpositive real and a nonreal simple ribbon quantum
dimension complete same-child obstructions; neither conclusion depends on
failure of a sampled metric.

### D8 — Complete solver problem evidence is retained without becoming a universal category field

An ideal is a mathematical object, not a request to enumerate and store all of
its infinitely many elements. The release contract therefore uses
**complete polynomial problem presentation** for the finite exact data that
defines a solver proposition. That problem presentation binds as applicable:

- coefficient ring or field and algebraic-closure or chosen-embedding scope;
- the complete variable universe and exact domains;
- the complete defining generator system or a content-bound independently
  replayable reconstruction of it;
- equations, inequations, invertibility constraints, localization, and
  saturation;
- gauge action, gauge-fixing hypotheses, excluded strata, and an exhaustive
  chart or branch cover;
- exact generator provenance and canonical ordering.

Solver evidence is a separate content-bound layer. Each Groebner, cofactor,
trace-form, point-extraction, orbit-membership, quotient, coverage, or other
certificate binds the exact complete-problem or chart identity it proves and
the exact proof semantics used. The selected claim's assurance bundle binds
every certificate on which its result depends. A different exact proof of the
same problem does not silently change the problem identity.

For positive solution-family enumeration, every chart retains its complete
defining problem. Every nonempty chart additionally retains all exact
solutions, ordinary exact verification, and the required quotient/point-count
evidence; every empty chart retains its exact emptiness certificate. A
coordinate table cannot replace that evidence.

For a global emptiness claim, an exact contradiction found in a generator
subideal may suffice when the certificate binds that subideal to the complete
generator universe and independently proves the required ideal membership.
A full Groebner basis is retained when it is part of the certificate, but it
is neither the definition of the ideal nor a mandatory representation for a
different exact proof route.

An exact construction or theorem that establishes one category does not have
to manufacture a solver ideal. Conversely, every solver problem, chart,
quotient, or exhaustive search artifact on which an emitted completeness,
nonexistence, or census claim depends remains immutable, content-addressed,
available, and replayable. Finding a solution table never authorizes deleting
that evidence. A bounded miss has no negative semantics.

### D9 — Artifact, local proposition, and claim-specific assurance are separate content-bound layers

Guarded admission requires all applicable layers:

1. a content-bound byte loader, decoder, and primary-artifact or profile-
   witness validator that establishes the complete logical presentation and
   direct-parent closure without issuing a category verdict;
2. a content-bound proposition validator that directly replays every local
   mathematical axiom required by the selected category/refinement profile;
3. content-bound equivalence, theorem, completeness, novelty, census, or
   genesis validators for every additional obligation actually selected by
   the claim; and
4. an assurance bundle that accounts exactly for every input, component,
   dependency, result, and replay path.

Theorem hypotheses are mandatory when that theorem path is used; unrelated
theorems and global searches are not appended to a local existence claim.
Neither a shared mutable derived object nor an unregistered runtime callback
may provide a verdict. The released validation-suite manifest binds the exact
components, schemas, decoder, dependency closure, runtime attestation,
registry versions, and fresh replay path.

### D10 — Multiple exact presentations and proof paths remain first-class

Distinct valid logical coordinate presentations for one semantic role are all
retained. Released exact equivalence may bind them to one canonical semantic
subject, but it does not merge their logical artifact identities, blob
provenance, or proof histories. Equal subjects do not require equal
presentation bytes; equal physical bytes do not establish categorical
validity.

Two lossless physical encodings of the same canonical logical presentation
are one logical artifact with multiple retained blob/provenance records, not a
false theorem of multiple mathematical presentations. Independent proof paths
remain independent immutable claim records under the same claim key.

An unequal value becomes a typed scientific conflict only after released
validation establishes the same exact claim key, semantic subject, profile,
coordinate or predicate meaning, normalization, and convention. Unequal
coordinates in different gauges, bases, refinement children, source scopes,
or physical encodings are not conflicts merely because a display aligns their
field names. Source priority, arrival order, artifact size, runtime, or storage
convenience cannot select a winner.

### D11 — External source records, validation-derived completions, and product artifacts remain separate

Raw AnyonWiki, Gannon--Hoehn--Yamauchi, and Kac records retain their exact
source-local tokens, absences, precision, and native claim profiles. They are
not mutated, relabelled, or “completed” into primary coordinate artifacts.

A complete exact source-blind product subject, or a separately identified
validation-derived reconstruction, may carry the new logical envelopes. A
compact Kac/symmetry constructor may serve as a physical lossless encoding
only when its released decoder reconstructs the complete profile-required
coordinates and those coordinates pass the ordinary exact verifier. It never
acquires product authority from the external record.

Every legacy or current artifact type intended for admission or migration
under this release requires an explicit lossless adapter and independent
replay. Every other type in the frozen migration universe receives an
item-accounted retention, annex, compatibility-only, supersession, or
non-migration disposition. The human gate does not require manufacturing a
universal adapter for material outside that declared universe, but no in-scope
artifact may acquire the new profile by relabelling.

### D12 — Release is a human rule-evolution gate

The human decision on 2026-07-29 accepts this scientific design prospectively
and authorizes proposal-only implementation against it. That decision grants
no registry, profile, validator, identity, remint, migration, admission,
writer, or product authority.

Implementation tests may establish that a candidate follows this decision;
they cannot release it. Before any immutable rule release, a human rule-
evolution review must inspect the exact schemas, identity-layer separation,
validator components, dependency/runtime bindings, independent replay,
negative controls, lossless mappings, and every in-scope migration
disposition.

Only a separately accepted immutable release may govern semantic-subject
remint, real-root migration, claim admission, or product writing. Genesis
remains a later, separate human gate.

### Proposal-only `N` implementation evidence, 2026-07-29

The first vertical candidate implements only the `N` boundary. It adds three
successor identities without changing proposal 9 or proposal 10 in place:

- canonical physical `N` blob;
- complete ordered logical `N` presentation; and
- exact based-ring validity proposition.

The identity-registry overlay has semantic SHA-256
`7e104d072ffd48c981378c52d25bd133c504b22ad19b6dd4b78288930af7a496`.
The subject/artifact overlay has semantic SHA-256
`6bd4085e823003397076e7c5192df40666227472125829601851176c77389346`.
The N-scoped component overlay has semantic SHA-256
`130ee73a2cb332b956c723e99f1f5f2e7ce8e84e001a733d2119ca5154414719`.

Dense and sparse physical encodings reconstruct the same rank-cubed logical
function. The sparse blob must explicitly declare that every unlisted ordered
triple has coefficient zero; omission is therefore a registered decoding rule,
not a silent inference. Coordinate order, fusion convention, and arbitrary-
precision nonnegative-integer language are explicit. Complete but invalid
coordinates produce an exact negative validity proposition and no semantic
based-ring subject. Only agreement between the ordinary based-ring checker and
a separately implemented dense left-regular replay permits the existing
canonical `BR2` subject to be minted.

Adversarial controls cover dense/sparse and reordered-sparse physical
differences, relabelled presentations, incomplete tensors, duplicate and
out-of-domain sparse keys, implicit omission semantics, noncanonical and
duplicate-key JSON, identity remint tampering, checker disagreement,
arbitrary-size coefficients, a noncommutative `S3` group ring, and all 6,561
coefficient tensors for one declared self-dual rank-two unit/dual fixture over
the test alphabet `{0,1,2}`. The last finite set varies the eight coefficients
only; it is a differential test domain, not a classification of every
rank-two duality presentation, an admitted coefficient window, or a scientific
bound.

Four fixed callables are content-bound for N-scoped parser, primary-decoding,
validity-replay, and post-validity subject extraction. They are deliberately
marked as partial scope candidates; their global validation-suite roles remain
open pending successor claim-runtime adapters and the other artifact profiles.
The second replay is still Python and is not the required cross-language
release replay. Legacy item dispositions, `F`, `R`, refinements, admission,
runtime attestation, migration, writers, and human immutable release all
remain open. This increment grants no verdict, admission, migration, writer,
product, or genesis authority.

### Proposal-only `F` local-validity implementation evidence, 2026-07-29

The second vertical candidate implements the complete parent-bound `F`
presentation and local fusion-category proposition without claiming that local
validity is semantic category identity. It adds three successor identities:

- canonical physical `F` blob;
- complete ordered logical associator-matrix presentation; and
- exact parent-bound fusion-category validity proposition.

The F identity overlay has semantic SHA-256
`6fde6635d4136e57d1dbe8997c89589c359fb3e6537b09cd679d115049985ec5`.
The F subject/artifact overlay has semantic SHA-256
`d805dcb7f107fd634a297ceb697e1c9a7a0732291189d61a0c1c0df1ed42febd`.
The F-scoped component overlay has semantic SHA-256
`c9762d20587dd1bf5883dd6ad18dd28638d4b146355c9e5e717b749a2accead8`.

The logical universe is reconstructed from the exact logical `N` parent. It
binds every nonzero fusion space with the ordered basis `1..N_ab^c`, every
source and target path, the associator direction, strict-unit rule, duality and
rigidity convention, full product-`GL` gauge action, label order, and every
exact `spec@v3` scalar. The dense encoding states every admissible entry. The
compact encoding may omit only strict-unit entries, and must state every
non-unit entry including exact zeros; therefore neither encoding converts a
missing scientific coordinate into zero. Both decode to the same complete
logical function.

A fusion proposition first replays and binds the exact positive `N` validity
proposition. It then sends a delimiter-free canonical transport through the
ordinary matrix checker and a separately implemented exact matrix checker.
The latter independently rebuilds strict-unit closure, every full associator
block, rigidity bubble, and multiplicity-contracted pentagon. A disagreement
is an implementation failure, not a selectable verdict. Controls cover dense
and compact encodings, physical reordering, a rank-one empty independent
coordinate universe, an indexed non-rational `Z3` cocycle, a nontrivial
vertex-basis coboundary, complete invalid data, malformed roots and coordinates,
and the independently constructed `Rep(A4)` parent with
`N^{3,3}_3=2`.

This local-validity slice itself intentionally stops before semantic subject
minting. Its immutable v3 component overlay binds parser, primary-decoding,
and local-proposition roles only. The successor scalar-equivalence candidate
below consumes that proposition without retroactively changing its identity or
authority. The genuine-multiplicity lane still needs general
`equivalence@v2`. `R`, refinements, legacy dispositions, runtime attestation,
claim-runtime wiring, admission, migration, writers, and human immutable
release remain open. No outcome here has product or genesis authority.

### Proposal-only multiplicity-free scalar-`F` subject evidence, 2026-07-29

The next narrow successor closes the claim-required scalar subject mechanism
locally without changing the general matrix boundary. It reuses the existing
registered `categorical_spine / spine-canonical-key@v3 / equivalence@v1`
identity profile; it does not create a second category-identity domain. The
subject/artifact successor has semantic SHA-256
`951cd53ccfad2b908bbdb82a107cc3989d7e6066c83abc4824bacd5131690284`.
The scalar-subject component overlay has semantic SHA-256
`f77014e1eae571dd3de601c8e30de112bfc1584c4b2b703f65cb6b7fdee2a1f7`.

The resolver accepts only a complete multiplicity-free logical `F`
presentation whose exact parent-bound proposition replays to `PROVED_VALID`.
It reconstructs the complete non-unit scalar universe, including explicit
zeros, and the Julia kernel independently reloads the transported object,
rechecks fusion-category validity, and proves exact equality with the
`N`-derived scalar key universe. It then computes the canonical saturated
character lattice on each support and minimizes its signature over the
complete based-ring automorphism group. This is the multiplicity-free
support-plus-monomial classifier and automorphism action of
[Hagge--Titsworth](https://arxiv.org/abs/1509.03275), Theorems 1.2--1.3 and
Corollary 1.4. Python validates the signature envelope, independently remints
the full collision-safe `SP2` identity, and byte-compares its exact based-ring
parent. It does not pretend that envelope reminting is an independent second
derivation of the orbit signature.
<!-- scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1 -->

The non-unit gauge-coordinate set is a lossless strict-unit normalization,
not a truncated gauge group. If a full scalar gauge `u` carries one
strict-unit fusion system to another, the three unit-associator equations
force
`u^(1,a)_a = u^(a,1)_a = u^(1,1)_1 = s` for every simple `a` and one common
nonzero scalar `s`. Multiplication by the scalar coboundary
`h^(a,b)_c = zeta(a) zeta(b) / zeta(c)`, with `zeta(1)=s^-1` and all other
`zeta(a)=1`, fixes every unit-adjacent gauge coordinate to one while acting
trivially on every F-symbol. The remaining gauge coordinates are exactly
`u^(a,b)_c` with `a,b != 1`, which are all and only the columns used by the
character matrix. Thus the computed scalar torus has the same orbits on the
strict-unit valid locus as the full scalar gauge group. This argument closes
only the multiplicity-free scalar normalization used by `equivalence@v1`; it
does not close the general product-`GL` quotient or the still-open matrix
`equivalence@v2` theorem bridge.
<!-- scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1 -->

Exact controls show that dense and strict-unit encodings have one subject;
nontrivial scalar gauge coboundaries and simultaneous relabel/order changes
preserve it; a nontrivial `Z3` cocycle remains distinct from the trivial
class; rank one has a complete empty coordinate universe; and the exact
rank-six `R6_026` fusion-category witness exercises 277 scalar coordinates
with eight zero entries and a support-restricted lattice. Address, parent,
coordinate-count, automorphism-count, support-type, lattice-shape, registry,
scope, and release-authority mutations fail closed. Genuine multiplicity is
rejected before the scalar kernel and remains assigned to unresolved
`equivalence@v2`.

This is content-bound candidate evidence, not an immutable rule release. A
fresh independent mathematical replay of scalar orbit identity, released
runtime and claim adapters, real legacy dispositions, human rule review, and
product wiring remain open. The candidate proves neither all scalar solutions
for a based ring nor any global census, novelty, `R`, refinement, or genesis
claim.

### Evidence status after the complete exact R local-validity candidate

The R successor adds three identities without changing any earlier one:
canonical physical R bytes, one complete exact F-parent-bound ordered
braiding presentation, and its local braided-fusion validity proposition. The
identity, subject/artifact, and content-bound component registry semantic
SHA-256 values are respectively
`4ff1922fbbe6864f485379133f5dbf398f4419facae2a03a162cdb077f84a760`,
`7d5daea22d5d353f5dfbf5ed9fc7c00de8c171c65459da8c627f298158663880`,
and
`fe775c46ec7a262dd689540c8d0306a1a0ff9119892c80c7064bbac723369d2f`.

The logical presentation binds the exact F identity, every ordered fusion-
space basis, every source and target block dimension, and every admissible R
matrix coordinate. Compact storage omits only strict-unit blocks, which are
reconstructed as exact identities; dense storage must state those entries and
agree. Before adapting an existing `spec@v3` table, the adapter freshly
rederives and byte-compares its complete F logical parent. Missing,
repeated, out-of-range, contradictory-unit, noncanonical, or parent-mismatched
data fail closed.

The local proposition requires a replayed `PROVED_VALID` F proposition. The
ordinary matrix checker and a separately implemented checker then prove every
R block invertible and evaluate both hexagons exactly. The second checker does
not import the ordinary verifier and computes each hexagon entry as an
explicit multiplicity contraction. Rank one, exact-root semion, singular and
invertible-but-wrong R tables, asymmetric scalar gauge, noncommutative
`Vec(S3)`, and a non-diagonal GL(2)-gauged `Rep(A4)` presentation with
nonsymmetric `R^{3,3}_3` exercise the boundary.
<!-- scientific-ref: EGNO_braiding_hexagons@tensor_categories_2015_def_8_1_1 -->

This proposition is deliberately local. It does not mint a braided-category
subject, solve joint F/R equivalence, enumerate braidings, establish
modularity or a ribbon/compatible-unitary child, or grant release, admission,
migration, writer, census, novelty, or product authority. The scope-limited
successor below consumes this unchanged proposition to identify one valid
multiplicity-free presentation; genuine multiplicity still needs general
matrix `equivalence@v2`.

### Proposal-only multiplicity-free scalar joint-`F/R` subject evidence, 2026-07-29

The next successor closes semantic identity for one complete proved-valid
multiplicity-free braided presentation without claiming a global braiding
classification. It reuses the registered
`categorical_spine / spine-canonical-key@v3 /
equivalence@v1-joint-fr-gauge@2` domain rather than inventing a second braided
identity. The subject/artifact successor has semantic SHA-256
`25c210263a5b0e8ce10b0fed99b0ca963153046a369792309d41681fc5495a0b`;
the content-bound component overlay has semantic SHA-256
`c39ffb09ddf482058b4513361b4bd70cd3478dd175bc52c848b10272610c0f30`.

For a fixed complete scalar coordinate universe and fixed zero support, place
the nonzero `F` and `R` coordinates in a vector `x` and write the normalized
vertex-gauge action as the integer character matrix `M`, with one row per
retained coordinate and one column per non-unit gauge vertex. Two vectors
`x,y` with the same support are in one gauge-torus orbit exactly when the
coordinatewise ratio `y/x` lies in the image of that torus homomorphism. The
necessary monomial equalities are indexed by the integer left kernel of `M`.
They are also sufficient over the complex numbers: Smith reduction turns the
map into integer power maps, every nonzero complex number has every required
root, and the saturated integer left kernel is precisely the full character
annihilator of the image. Thus zero support plus all saturated-kernel
monomials classifies the orbit on that fixed support. The implementation uses
the complete concatenated `F/R` matrix, not an invariant sample, and minimizes
the resulting exact signature over every based-ring automorphism.

Davidovich--Hagge--Wang Section 4.1 supplies the simultaneous `F/R` gauge and
based-ring relabelling action and its orbit/equivalence interpretation.
Hagge--Titsworth supplies the multiplicity-free `F` character-lattice
classifier, but does not provide the detailed joint-`F/R` proof above; the
joint extension is therefore an explicit repository argument, not an
uncited attribution. In the repository's source-row/target-column convention
the scalar braiding row is `R_target = (u_ab/u_ba) R_source`. An asymmetric
normalized `Z3` gauge control fixes this relative sign; reversing only the R
rows would change braided orbits and identities.
<!-- scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1 -->
<!-- scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1 -->

The strict-unit reduction is lossless for this joint action. The scalar-F
argument already normalizes every unit-adjacent gauge coordinate by a scalar
coboundary
`h^(a,b)_c = zeta(a) zeta(b) / zeta(c)`. The same coboundary acts trivially on
R because `h^(a,b)_c / h^(b,a)_c = 1`. Therefore the non-unit vertex columns
used by the joint matrix represent the full scalar gauge orbits on the
strict-unit valid locus. This does not extend the argument to product-`GL`
matrix gauge.

The resolver freshly replays the R proposition, including its exact F parent
and ordinary plus independent local checkers. One Julia kernel again checks
braided validity, reconstructs both complete coordinate universes, computes
the exact F parent and joint subject, and reports no global claims. Python
then validates the existing scalar-F envelope, independently reconstructs the
canonical F and joint character matrices and their saturated integer left
kernels, remints the full R identity and exact F parent, and compares complete
canonical bytes. Reusing the joint kernel's already rechecked F projection
avoids a second identical Julia run; it removes duplicate work, not a proof
obligation.

Controls distinguish semion from anti-semion while retaining the same F
parent; identify an asymmetric simultaneous Z3 gauge and a simultaneous
label/order change; accept the genuinely empty rank-one F/R universe; reject
local invalidity and genuine multiplicity; and fail on coordinate-count,
automorphism-count, parent, address, lattice, registry, scope, release, and
global-claim mutations. The component resolves only
`r_coordinates_scalar` and `braided_fusion_category_scalar`.

This candidate identifies the orbit of one already valid presentation. It
does not enumerate all braidings of a fusion parent, prove that a supplied
solution family is exhaustive, partition a complete solution set, or close a
finite census, novelty dossier, corrected historical R-spine remint, genesis,
admission, writer, or product claim. Those global obligations remain on the
separate braiding-enumeration and exhaustive joint-quotient lane. General
multiplicity remains fail-closed to `equivalence@v2`, and immutable release
still requires independent mathematical replay, runtime attestation, real
legacy dispositions, claim-runtime wiring, and human review.

### Proposal-only exact pivotal local-validity evidence, 2026-07-29

The first refinement vertical slice now keeps three identities distinct:
canonical physical pivotal-coordinate bytes, the complete exact pivotal
presentation bound to one exact `F` parent, and the proposition that this one
presentation is a valid pivotal structure together with its separately
reported spherical classification. Their proposal registry semantic digests
are, respectively, `5dac05d938fa879cd57294576251874e20ddb6ae2946068a50dc5a9dececfddb`
for the identity overlay,
`76263886513edd4edf4761466813c13a30fb73a57a86cff4f1bdb365750d2e57`
for the subject/artifact overlay, and
`79dfd2e2c8bf0fc431552c797048fb6d0f6031e123bec2697dac8aea59929bba`
for the content-bound validator-component overlay.

The only accepted physical encoding is currently a dense exact value for
every simple label; omission has no zero, unit, or reconstruction semantics.
The validator freshly replays the complete exact `F` proposition, reconstructs
the canonical pivotal-operator block on every admissible fusion channel, and
requires the reconstructed channel set to equal the complete `N`-derived
channel universe before accepting local pivotal validity. Sphericality is an
additional exact classification of an already valid pivotal presentation,
not a prerequisite for retaining the child. Consequently both `Z2` characters
are retained as distinct valid spherical presentations, and a non-real `Z3`
character is retained as a valid non-spherical presentation. A genuine
`Rep(A4)` control with `N^{3,3}_3=2` exercises the complete matrix operator
path. Incomplete, duplicate, wrong-parent, reducible-root, invalid-coordinate,
noncanonical-byte, registry, proposition, and identity mutations fail closed.
<!-- scientific-ref: Bartlett_pivotal_indicator_and_operator_formula@arxiv_1502_02882v2 -->

This is one ordinary mathematical implementation of the local theorem and
does not yet have a mathematically independent replay. That independent
derivation is an explicit release blocker. The local-validity slice itself
deliberately mints no semantic pivotal-child identity; its scalar successor is
described next. Genuine-multiplicity equivalence remains an open
general-matrix problem. Neither slice makes an all-child enumeration,
child-set completeness, quotient completeness, balanced, ribbon, compatible
unitarity, census, admission, writer, release, or product claim. The existing
stronger Smith-enumeration and refinement-bundle mechanisms are retained for
the separate global completeness lane; local validation or identity of a
nominated child does not invoke them.

### Proposal-only scalar pivotal-child identity evidence, 2026-07-29

The registered scope-limited scalar successor consumes only a proved-valid
complete multiplicity-free pivotal proposition. It reconstructs the complete
scalar F parent, reruns exact local pivotal validity, and identifies the child
under every based-ring relabelling that returns that complete F table to the
same exact scalar-gauge orbit. Its canonicalization is the already registered
`canonical-parent-signature-minimizer-orbit@v1`; it does not introduce a
second nearly synonymous identity rule. The subject/artifact successor digest
is `53083d470bb4753b4c9f8520066c03335f6f7c15bd608bdc2aafaf937c0cff46`,
and the content-bound component digest is
`edc457e2f41ae9be4eb44d3da782e70bb85ca32d5b29807711e53cfc61b1513c`.

The scientific controls traverse the real `N -> F -> pivotal validity ->
child identity` chain. Rank one proves that an empty independent F-coordinate
space is complete rather than missing. The two `Z2` pivotal structures remain
distinct children of one parent. The two non-real `Z3` characters remain
valid nonspherical children and are identified by inversion in the exact
trivial-F parent stabilizer. Most importantly, a pulled-back nontrivial `V4`
cocycle has based-ring automorphism order six but partitions its four pivotal
characters as `[1,1,2]`; quotienting by all of `Aut(N)` would instead produce
the incorrect `[1,3]`. A complete matrix-valid `Rep(A4)` proposition fails
closed at unresolved matrix equivalence. Reminted parent, child, coordinate-
universe, orbit-size, global-claim, registry, scope, and release mutations are
rejected.
<!-- scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1 -->
<!-- scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1 -->

This closes the semantic identity of one nominated scalar pivotal child, not
the set of all children. The Julia identity primitive computes the parent
stabilizer; Python independently rebinds the exact parent, profile, coordinate
universe, and receipt envelope, but does not independently derive the
stabilizer mathematics. At that increment, independent mathematical replay,
global Smith enumeration and quotient completeness, genuine-multiplicity
equivalence, balanced/ribbon/compatible-unitarity successors, release,
admission, writer, and product authority remained open.

A subsequent execution audit found that the one-parent/many-child integration
test repeated the same complete `F` proposition and the same complete pivotal
proposition after each had already run in the current top-level transaction.
The private composition path now retains a nonserializable transaction-local
context bound to the complete canonical identity bytes and the proposition
kind. It reduces the controlled two-child `Z2` path from `5 / 4 / 2` to
`1 / 2 / 2` executions of `F` local replay, pivotal local replay, and scalar
identity kernel respectively. The registered one-argument component remains
the full-replay boundary; changed bytes, a context of the wrong proposition
kind, and attempted serialization fail. This context is neither evidence nor
authority, is never persisted or shared across processes, and is discarded
with the top-level transaction. The exact audit is
[recorded separately](../reports/pivotal-transaction-validation-reuse-audit-2026-07-29.md).

### Proposal-only exact balanced local-validity evidence, 2026-07-29

The next refinement slice separates canonical dense twist bytes, one complete
exact `R`-presentation-bound logical twist function, and the local balanced /
ribbon / Drinfeld-lineage proposition. The identity, subject/artifact, and
content-bound component registry semantic SHA-256 values are respectively
`fbef1f5814e59c703eb3c93f791092eb179c80b72f34e1c704a62be049e15fa6`,
`80c347d0cd9a8165ec2faeeb894a19a4ae1f0985bcce931c4c1bea476be91df9`,
and
`9aaa518885c1e34128f3270ad59a0d972a016b08a6c7d7f535ab4a5e359330a2`.

The proposition requires the exact bound `R` proposition to replay positive,
checks the complete double-braiding equation on every matrix block, and
retains balanced non-ribbon presentations. It reconstructs the accepted
Drinfeld isomorphism from the exact parent, derives rather than accepts the
pivotal coordinates, creates a complete pivotal artifact through the existing
artifact contract, and binds its exact local pivotal proposition. Ribbon
duality must agree with induced-pivotal sphericality. The physical schema has
no field through which a producer can supply an alleged induced pivotal
coordinate.
<!-- scientific-ref: EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30 -->
<!-- scientific-ref: Bartlett_pivotal_indicator_and_operator_formula@arxiv_1502_02882v2 -->

Controls include the pivotal-indicator-sensitive semion, a retained balanced
non-ribbon pointed `Z3` child, complete invalid twist data, and the genuine-
multiplicity `Rep(A4)` path with `N^{3,3}_3=2`. Physical reordering and all
incomplete, duplicate, outside-parent, reducible-root, producer-derived,
wrong-parent, remint, registry, scope, and authority mutations have explicit
dispositions. The complete focused suite passed; detailed evidence and the
separate static-registry loading audit are
[recorded here](../reports/balanced-local-validity-and-registry-loading-audit-2026-07-29.md).

This local slice itself mints no balanced, ribbon, or induced-pivotal semantic
child and makes no all-child, quotient-completeness, compatible-unitarity,
release, admission, writer, or product claim. The following separate scalar
successor now joins the exact braided-parent and fusion-parent stabilizers,
mints both child identities, and binds the lineage edge before using the
existing ribbon-v2 wrapper. General matrix equivalence and global Smith
completeness remain separate open lanes.

### Proposal-only scalar balanced-child and Drinfeld-lineage identity evidence, 2026-07-29

The next scope-limited successor consumes only one proved-valid complete
multiplicity-free balanced proposition. It computes the exact stabilizers of
the complete fusion and braided parents, identifies the nominated balanced
coordinate function under the braided-parent stabilizer, identifies the
verifier-derived pivotal coordinate function under the fusion-parent
stabilizer, and mints both registered child identities plus their exact
Drinfeld lineage. Every braided-parent action is replayed on `theta`, the
Drinfeld scalar `u`, and `gamma = u theta`; pure scalar vertex gauge acts
trivially on these simple-object coordinates.

The subject/artifact successor semantic SHA-256 is
`30ba59c8e2ad44a1d0c94fecc07c9303a72a440cadfea81dd8eb7b2bc4ffb349`.
The content-bound component successor semantic SHA-256 is
`2a09d7583595ffaa6797534b04212f39fbef89dc3c6eb53a6cc1fb4eeecffbfb`.
The latter registers only the scope-limited balanced
`subject_and_parent_validator`. It deliberately leaves the claim runtime's
different-signature `additional_artifact_relation_validator` open; an internal
proposition-to-lineage result is not that endpoint-connection verdict.

The persisted all-child pointed-`Z3` bundle supplies the differential control:
local ribbon and non-ribbon inputs reproduce byte-identical balanced child,
induced pivotal child, and lineage identities, and reproduce exactly the
applicable wrapper identities. A separate `V4` bicharacter control has six
fusion-parent stabilizers but only two braided-parent stabilizers; its selected
balanced orbit has size two while the induced pivotal orbit has size three.
Thus neither all of `Aut(N)` nor the fusion stabilizer can be substituted for
the braided stabilizer.
<!-- scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1 -->
<!-- scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1 -->
<!-- scientific-ref: EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30 -->
<!-- scientific-ref: Bartlett_pivotal_indicator_and_operator_formula@arxiv_1502_02882v2 -->

This closes the semantic identity and exact lineage of one nominated scalar
child only. It does not enumerate the child set, prove a global quotient,
claim a complete braiding family, implement matrix equivalence or independent
mathematical replay, or grant relation-validator, compatible-unitarity,
release, admission, writer, or product authority. The stronger global Smith
lane is retained for census and genesis obligations. Detailed evidence is in
the [balanced scalar subject and lineage audit](../reports/balanced-scalar-subject-and-lineage-audit-2026-07-29.md).

### Proposal-only scalar compatible-unitarity evidence, 2026-07-29

The next successor binds one canonical dense exact scalar Gram family to one
proved balanced proposition and its exact existing ribbon-v2 subject. The
physical blob covers every nonzero fusion channel exactly once. Its logical
witness records the conjugation, metric convention, gauge law, complete
coordinate universe, and exact balanced/ribbon endpoints. The proposition
freshly replays the content-bound balanced subject and Drinfeld lineage, the
complete parent associator and braiding isometries, and the Galindo
same-ribbon-child identification.

The identity-domain, subject/artifact, and component registry semantic
SHA-256 values are respectively
`e80a1cf91690db5133a8d217785c3a26425db0e8d3844c7951bed0107430b93d`,
`ebe5c4a776baaf8e03a4a5bbf8ec714e0ba9721deedbcf40f0fe6c3ad281ecd3`,
and
`5903b3041afc8add5d11a4dc3bb35b8b651ea2af008e9a10ab1809a3c24969a4`.
The component overlay registers only scalar parser, primary-artifact,
proposition, and subject roles. It deliberately does not register the claim
runtime's differently shaped additional-artifact relation validator.

Positive `Rep(Z2)` proves the same exact child compatible-unitary; its other
ribbon child has an exact negative quantum dimension and is proved
incompatible. An exact nonreal dimension is the same kind of theorem-level
obstruction. Rejection of one complete candidate metric leaves existence
`UNRESOLVED`. A non-unit-modulus `Z3` gauge with its exactly transformed Gram
witness remains positive. Non-ribbon inputs are outside this profile and
genuine multiplicity fails closed without weakening the retained matrix
checker.

Within one driver invocation the child classifier reuses the exact
parent-metric result computed immediately above rather than repeating the
same deterministic equations; it still reconstructs the Drinfeld lineage.
That reuse is explicitly named in the receipt and is not independent replay,
evidence, or authority. Complete metric existence/nonexistence, metric-orbit
or global-child census, matrix child identity, independent replay, release,
admission, writer, and product authority remain open.
<!-- scientific-ref: Yamagami_unitary_F_basis_criterion@doi_10.2969_jmsj_1191593955 -->
<!-- scientific-ref: Galindo_unitary_braiding_and_ribbon@arxiv_1209_2022v3 -->

The v5--v8 component digests above were reminted because exact implementation
source bytes changed when repeated static predecessor-registry validation was
removed. Each successor still binds the complete canonical predecessor bytes,
accepted semantic digest, schema, and version; every scientific proposition
still performs its full registered replay. The remint changes no scientific
profile, identity, verdict, or authority.

The v3--v11 component chain was reminted again on 2026-07-30 after the
pre-push closure check correctly detected that the later exact-nonreal ribbon
dimension correction in `Verify.jl` changed a dependency shared by the earlier
F-through-balanced components. Every version was regenerated in predecessor
order from its committed `expected_document()` and reloaded against its new
fixed digest. This changes dependency certificates only; component scopes,
scientific propositions, verdict semantics, and authority remain unchanged.

## Rejected alternatives

- **Apply this contract to arbitrary future TQFT profiles:** `N/F/R` are the
  Stage-I semisimple category coordinates, not a universal ontology.
- **Let parseable coordinates establish a category subject:** this creates a
  circular identity before the categorical proposition is proved.
- **Hash physical sparse/dense bytes as the scientific presentation:** this
  confuses a blob encoding with the decoded coordinate object.
- **Store only `S/T`, fingerprints, or derived invariants:** these do not
  determine complete category data or exact identity.
- **Treat missing sparse entries as zero:** this silently truncates the logical
  coordinate function.
- **Put every solver ideal directly in every product row:** this confuses
  search evidence with primary data and excludes exact non-solver
  constructions.
- **Discard solver problem or quotient evidence after a solution table is
  found:** this destroys evidence needed for exhaustion, nonexistence, or
  quotient-completeness claims.
- **Require a full Groebner basis as the definition of every ideal:** this
  confuses one proof representation with the complete polynomial problem.
- **Use a parent metric as a generic child-compatible-unitarity witness:** this
  can promote the wrong ribbon child.
- **Let one callback validate all artifact kinds:** profile-specific
  completeness and endpoint semantics would become caller-selected.
- **Select one valid presentation:** this loses exact evidence and makes the
  result order-dependent.
- **Complete external databases in place:** this destroys source semantics and
  contaminates source-blind product causality.

## Consequences of the accepted design

- Exact logical `N/F/R` completeness is representation-independent and cannot
  be weakened by a sparse storage choice.
- Physical blob identity, logical presentation identity, profile validity, and
  semantic category identity receive distinct schemas and validators.
- The current subject/artifact proposal receives a successor version; no
  existing artifact or subject envelope silently acquires the new semantics.
- Complete solver problem presentations and all claim-bearing proof artifacts
  remain available without being misidentified as universal category fields.
- Implementation proceeds in vertical scientific slices after common envelope
  primitives: `N` artifact plus based-ring proposition and identity, then `F`,
  then `R`, then pivotal/balanced/ribbon and compatible-unitary child slices,
  and finally claim-specific equivalence/completeness and guarded admission.
- Existing artifacts are migrated only through explicit lossless adapters;
  raw external records remain immutable comparison inputs.
- No time, memory, compression, materialization, or streaming target changes a
  proposition or release obligation.
- `T-KB-CHAR`, semantic-subject remint, real-root migration, and product
  writers remain blocked until the implemented contract receives immutable
  rule release and every released vertical slice and independent replay
  passes.
