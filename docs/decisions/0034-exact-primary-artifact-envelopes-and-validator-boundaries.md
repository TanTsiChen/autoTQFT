# 0034 — Exact primary-artifact envelopes and validator boundaries

**Status:** proposed scientific-design decision; not accepted, not released,
and not implemented as a product rule

**Builds on:**
[ADR 0020](0020-exact-algebraic-root-identity.md),
[ADR 0022](0022-exact-categorical-refinement-child-contract.md),
[ADR 0023](0023-collision-safe-canonical-scientific-identity.md),
[ADR 0027](0027-stage-i-core-characterization-vocabulary.md),
[ADR 0028](0028-normalized-immutable-claim-ledger-and-assembled-view.md), and
[ADR 0032](0032-artifact-role-cardinality-and-coalescence.md)

## Context

The successor Atlas registry correctly says that complete exact `N/F` are
primary data for a fusion category and that a braided, modular, or unitary
modular object additionally needs complete exact `R` and the applicable
refinement coordinates. It also gives each semantic artifact role a distinct
identity profile and retains multiple validated presentations.

The current implementation does not yet define the released bytes behind those
profiles. Proposal tests use a synthetic artifact body and a caller-supplied
callback. Existing exact artifacts have different purposes: spine identities,
solver ideals, orbit certificates, scalar-refinement bundles, matrix equation
schemes, family manifests, and campaign receipts do not assert the same
proposition. Choosing one of them by convenience would either omit primary
data or incorrectly make a solver-specific artifact mandatory for every
category.

This decision proposes the released logical boundary. It does not select a
storage optimization, activate a schema, or accept an implementation.

## Decision proposal

### D1 — A primary artifact is complete exact data, not a verdict or search proof

Each primary artifact represents one exact coordinate presentation bound to
one exact subject and its registered direct parents. It contains the complete
logical coordinate function required by its profile, together with the exact
field, basis, unit, ordering, and convention data needed to interpret every
coordinate.

The artifact validator establishes byte/format closure, coordinate-universe
completeness, exact subject/parent binding, and lossless reconstruction. It does
not by itself establish the categorical proposition. Pentagon, hexagon,
rigidity, modularity, compatible unitarity, and other profile claims are issued
only by their content-bound proposition validators and evidence replay.

### D2 — Physical sparsity is allowed only as a released lossless encoding

The scientific object is the full function on an independently reconstructed
finite coordinate universe. A physical encoding may omit entries such as
canonical zeros or strict-unit coordinates only when a released decoder
reconstructs every logical key and value exactly and the consumer compares the
reconstructed full universe.

An omitted key without such a rule, a caller-selected sparse convention, a
top-k list, a support guess, or failure to enumerate the coordinate domain is
incomplete input. It cannot be interpreted as zero or as a scientific
negative. Dense and losslessly decoded sparse encodings have the same logical
semantics; runtime or RAM does not choose between truth conditions.

### D3 — The `N` artifact fixes the complete based-ring presentation

An `n_coordinates` artifact contains or losslessly reconstructs:

- the complete finite simple-object set and tensor unit;
- exact duality;
- every fusion coefficient on the complete ordered triple domain;
- the exact coefficient/integer value language and presentation convention;
- the complete canonical based-ring identity envelope; and
- any released lossless reconstruction profile used by the physical bytes.

Rank, names, fingerprints, modular data, or an external row cannot replace the
complete tensor. Based-ring axioms are proposition evidence, not inferred from
the artifact's existence.

### D4 — `F` and `R` artifacts bind complete presentation coordinates and parents

An `f_coordinates` artifact binds one exact fusion-parent presentation, its
exact `N` parent artifact and subject, every admissible `F` block/key under the
released basis convention, all exact values, and the exact field/root
descriptors required by ADR 0020. An `r_coordinates` artifact analogously
binds one exact braided-parent presentation, its exact `F` parent, the complete
admissible `R` universe, and all exact values and conventions.

The consumer independently regenerates both coordinate universes from the
parents, expands any released lossless encoding, and byte-compares the complete
functions. Subject identities are then recomputed under the released
equivalence rules. A presentation digest, orbit count, `S/T`, or matching
fingerprint cannot substitute for this process.

### D5 — Refinement artifacts preserve exact child and common-parent lineage

Pivotal and balanced artifacts contain the complete applicable child
coordinates and bind their exact parent presentations. A balanced artifact
also binds the convention-locked Drinfeld-induced pivotal child and the common
fusion-parent joins required by ADR 0022. A compatible-unitary metric artifact
contains the complete positive Gram-block/isometry witness for one exact ribbon
child and binds its balanced parent.

<!-- scientific-ref: EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30 -->
<!-- scientific-ref: Yamagami_unitary_F_basis_criterion@doi_10.2969_jmsj_1191593955 -->

A positive metric is an existence witness. Its absence, one rejected metric,
timeout, or unsupported representation cannot prove nonexistence.

### D6 — Full ideals and exhaustive search artifacts are retained without becoming universal row fields

The complete polynomial ideal, localization/chart cover, quotient-membership
atlas, trace-form witness, and exhaustive solver output remain mandatory
evidence whenever they support a solver-completeness, quotient-completeness,
nonexistence, or finite-census claim. They are retained in immutable assurance
or campaign artifacts and referenced by the applicable claims.

They are not mandatory primary-coordinate fields for a category established
by a different exact construction or theorem. Conversely, a coordinate table
cannot replace the full ideal or cover evidence when an exhaustive search claim
requires it. This separation preserves full ideals without making a
solver-specific representation the definition of every category.

### D7 — Artifact validation and proposition validation are independent layers

Admission requires both:

1. a content-bound primary-artifact validator that proves exact parsing,
   complete logical coordinates, field/convention closure, subject identity,
   direct-parent extraction, and endpoint joins; and
2. a content-bound proposition validator and assurance bundle that replay all
   mathematical axioms, theorem hypotheses, and claim-specific completeness
   obligations.

Neither layer may accept a verdict returned by an unregistered runtime
callback. The released validation-suite manifest binds the exact component,
dependency closure, runtime attestation, registry versions, and replay path for
both layers.

### D8 — Multiple exact presentations remain first-class

Distinct valid artifacts for one semantic role are all retained. Released
exact equivalence may bind several presentations to one canonical subject, but
it does not merge their artifact identities or proof histories. Equal bytes do
not prove subject equality, and equal subjects do not require equal bytes.

An exclusive unequal scientific value produces a typed conflict. Source
priority, arrival order, artifact size, runtime, or storage convenience cannot
select a winner.

### D9 — Release is a human rule-evolution gate

Implementation tests may establish that a candidate follows this decision;
they cannot release it. The human rule-evolution review must inspect the exact
schemas, validator components, dependency/runtime bindings, independent replay,
negative controls, and lossless mappings from every admitted legacy/current
artifact type.

Only the accepted immutable release may govern real-root remint and product
admission. Genesis remains a later, separate human gate.

## Rejected alternatives

- **Store only `S/T`, fingerprints, or derived invariants:** these do not
  determine complete category data or exact identity.
- **Treat missing sparse entries as zero:** this silently truncates the logical
  coordinate function.
- **Put every solver ideal directly in every product row:** this confuses
  search evidence with primary data and excludes exact non-solver
  constructions.
- **Discard full ideals after a solution table is found:** this destroys the
  evidence needed for exhaustion, nonexistence, or quotient-completeness
  claims.
- **Let one callback validate all artifact kinds:** profile-specific
  completeness and endpoint semantics would become caller-selected.
- **Select one valid presentation:** this loses exact evidence and makes the
  result order-dependent.

## Consequences if accepted

- Exact logical `N/F/R` completeness is representation-independent and cannot
  be weakened by a sparse storage choice.
- Full ideals remain available for every claim that needs them, without being
  misidentified as the category's primary coordinate object.
- The next implementation order is `N`, then `F`, then `R`, then pivotal,
  balanced, and compatible-unitary metric adapters/validators, followed by
  proposition and admission components.
- Existing artifacts are migrated only through explicit lossless adapters;
  no legacy file acquires the new profile by relabelling.
- `T-KB-CHAR`, real-root migration, and product writers remain blocked until
  the rule candidate is accepted and every released validator passes.
