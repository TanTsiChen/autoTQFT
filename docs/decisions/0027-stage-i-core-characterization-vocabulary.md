# 0027 — Stage-I core characterization vocabulary

**Status:** accepted scientific-design decision, 2026-07-28; claim storage,
successor schemas, exact producers, migration, and product activation remain
deferred

**Builds on:**
[ADR 0009](0009-verifier-scope-and-phased-roadmap.md),
[ADR 0017](0017-categorical-profile-separation-and-restart-semantics.md),
[ADR 0022](0022-exact-categorical-refinement-child-contract.md),
[ADR 0024](0024-claim-calibrated-verification-lanes.md),
[ADR 0025](0025-open-world-faceted-modular-category-atlas.md), and
[ADR 0026](0026-same-child-umtc-profile-join.md)

**Evidence review:**
[Modular-category classification semantics and authority audit](../reports/modular-category-classification-semantics-authority-audit-2026-07-28.md)

## Context

The historical R5 prototype places exact invariants, Boolean type flags,
relations, construction-like family names, external matching, and a finite
catalogue no-match result in one characterization object. Several field names
are ambiguous, and several claims are stronger than the implemented check.
Promoting the object unchanged would make Stage-I product completeness depend
on optional research problems while still failing to preserve the exact data
needed to interpret its cheaper predicates.

Stage I needs a small, exact, subject-correct characterization contract for
every product object. It also needs to retain stronger R5 work without making
Deligne factorization, categorical Galois relations, condensation, or a global
named-family classification prerequisites for proving one category at its
claimed profile.

## Decision

### D1 — Profiles, core facts, predicates, and optional enrichment remain separate

Categorical profiles and exact category identity are governed by their own
registries and are not duplicated as characterization flags. Stage-I
characterization has two mandatory layers for product objects:

1. exact core data and invariants on every applicable subject; and
2. a small set of exact core predicates with explicit subject and evidence.

All other R5 propositions remain typed optional enrichment or later research
scope. Optional does not mean approximate: any optional claim that is emitted
must meet its full scientific proof obligation.

### D2 — Complete exact N/F/R data remain the primary category object

Characterization never replaces the exact category coordinates. The minimum
primary data required by a profile are:

| Exact subject | Mandatory primary coordinates and checks |
|---|---|
| based ring | complete exact fusion tensor `N`, unit, labels, and duality |
| fusion parent | the complete exact `N/F` presentation on every admissible multiplicity channel, with associator invertibility, pentagons, rigidity, conventions, and exact parent identity |
| braided parent | the complete exact `N/F/R` presentation, with every braiding block, both hexagons, conventions, and exact braided-parent identity |
| pivotal, spherical, balanced, or ribbon child | the complete child coordinates and coherence data required by that refinement profile, bound to the exact parent and child orbit |

For a one-object claim, `object_coordinate_closure` means that every coordinate
of that exact presentation is supplied or constructed and exactly verified.
For a finite census or product-completeness claim, this local closure is not
enough: the separately declared solution-family exhaustion and global
equivalence-quotient exhaustion must also be proved.

The product may store large exact `F/R` presentations in content-addressed
artifacts referenced by the category spine rather than duplicating them inside
each characterization claim. MC-4 will decide that physical storage boundary,
but it may not omit the exact coordinates, replace them by hashes without
their canonical envelopes, or make them unreplayable.

Exact `S`, `T`, twists, dimensions, fingerprints, external data, and R5
predicates cannot fill a missing `F` or `R` table. In particular, a symmetry
construction carrying only modular data remains a proposal until its complete
profile-required `F/R` data pass the ordinary exact verifier and merge through
the released equivalence contract.

### D3 — Core exact characterization data are profile- and subject-specific

The successor characterization vocabulary includes the following exact data
when its subject exists:

| Subject | Required core data |
|---|---|
| based ring | `rank`, `duality_map`, and a reference to the exact canonical based-ring identity rather than a fingerprint |
| fusion parent | `simple_fp_dimensions`, `fp_global_dimension`, `global_dimension` with its exact evidence, and `invertible_simple_inventory` with exact fusion orders |
| braided parent | `muger_center_simple_objects` and `muger_center_kind` from exact double braiding |
| spherical or ribbon child | `simple_categorical_dimensions` bound to that child |
| ribbon child | `ribbon_twist_by_simple` bound to that child |
| modular child | convention-bound exact modular data, exact Gauss sums, `multiplicative_central_charge`, and, only after exact phase identification, `topological_central_charge_mod_8` |

The category's complete `N`, `F`, `R`, and refinement coordinates remain in
the exact object/profile artifacts and are referenced rather than copied into
an untyped R5 blob. Evidence for `global_dimension` retains the exact
simple-squared-norm computation needed to replay pseudo-unitarity.

No bare `S` or `T` field is admissible. The successor convention registry must
state normalization, simple-object order, square-root and anomaly choices, and
whether a stored diagonal matrix is the ribbon twist or an
anomaly-normalized mapping-class-group generator. These exact matrices remain
invariants and validation interfaces, never category-identity or equivalence
oracles by themselves.

### D4 — Freeze six parent-level core predicates

The Stage-I core predicate vocabulary is:

| Predicate id | Exact subject | Proposition |
|---|---|---|
| `commutative_grothendieck_ring` | based ring | every fusion coefficient satisfies `N[a,b,c] = N[b,a,c]` |
| `pointed` | fusion parent | every simple object is invertible |
| `integral` | fusion parent | every simple Frobenius--Perron dimension is an integer |
| `weakly_integral` | fusion parent | the total Frobenius--Perron dimension is an integer |
| `all_simples_self_dual` | based ring, inherited by its fusion parent | the exact duality permutation fixes every simple object |
| `pseudo_unitary` | fusion parent | exact global dimension equals exact Frobenius--Perron global dimension |

The standard definition of weak integrality is the total-dimension statement;
see Definition 3.5.5 in
[*Tensor Categories*](https://math.mit.edu/~etingof/egnobookfinal.pdf).
The per-simple-square test used by the draft prototype may be retained only as
a theorem-backed decision criterion with its hypotheses and Proposition 3.5.7
recorded separately. It is not the stored definition.

`abelian` is not a canonical predicate because it is overloaded in physics and
category prose. A display may derive “abelian anyons” from `pointed` together
with `commutative_grothendieck_ring`, but that phrase carries no additional
authority.

### D5 — Replace particle Booleans by complete exact inventories

The fusion-parent `invertible_simple_inventory` identifies every invertible
simple, its inverse or dual, and its exact fusion order. A ribbon-child view
then binds the exact child twist to those same simple-object identities.

The two Stage-I ribbon-child inventories are canonically named:

- `order_two_twist_minus_one_invertible_simple_objects`; and
- `order_two_twist_plus_one_invertible_simple_objects`.

`fermion_simple_objects` may be a display/query alias for the first inventory.
Existence Booleans such as `has_fermion` may be derived views, but the complete
object list is authoritative.

The second inventory is exactly the primitive currently checked by the draft
code. It must not be named `has_condensable_boson`: it neither supplies nor
verifies a connected commutative separable algebra. A condensable-algebra
claim requires an explicit algebra object or a theorem-application certificate
that constructs and checks one.

### D6 — Modularity, symmetry, and unitarity remain profile claims

`modular`, `symmetric`, `premodular`, compatible unitarity, and UMTC are not
duplicated as untyped characterization flags. Exact Müger-center data support
the applicable braided/profile classification. Pseudo-unitarity remains the
fusion-parent intrinsic predicate defined above; it never substitutes for the
same-child compatible-unitarity branch accepted by ADR 0026.

### D7 — Predicate truth and epistemic state are both explicit

For every applicable core predicate, the product distinguishes:

- the proposition proved true;
- its negation proved exactly;
- unresolved after an admissible attempt;
- not evaluated; and
- not applicable to the subject.

MC-4 will choose the storage representation and enum names. It may not collapse
these states or reuse the top-level classifier's `DISPROVED`-means-inconsistent
semantics ambiguously. Field absence remains unknown, never false.

### D8 — Candidate admission and Stage-I product closure have different gates

A category proved at its selected categorical profile retains that result even
if characterization is unfinished. Optional characterization never blocks that
local profile admission unless the selected scientific claim explicitly
asserts it.

Before a category enters the activated Stage-I product, every core datum and
predicate applicable to its released profile must have exact evidence and a
terminal applicable value. An implementation failure or unresolved exact
decision leaves the characterization/product gate open without erasing the
proved lower profile. This product requirement applies equally to newly
discovered, category-lane, and symmetry-lane objects.

### D9 — Stronger R5 work is retained outside the core gate

The following remain valuable typed proposal, optional enrichment, or
successor research lanes:

- Deligne factorization and primality;
- exact subcategory, centralizer, and product-equivalence relations;
- the `twist_field_galois_fingerprint` diagnostic and genuine categorical
  Galois relations;
- condensable algebras and anyon-condensation relations;
- Witt and categorical-Morita relations;
- Drinfeld-center recognition and gauging;
- fusion-rule pattern diagnostics; and
- construction families, theorem-domain placement, external family labels,
  and finite-catalogue no-match results in their separate ADR-0025 facets.

The current factorization scan may remain a proposal primitive. It cannot emit
a product `prime` claim until a released certificate records exhaustive
candidate-subcategory accounting and every exact nondegeneracy decision. A
positive decomposition additionally binds the exact subcategory, its
centralizer, and the proved product relation.

### D10 — Legacy data are renamed or split without information loss

The successor migration applies at least these dispositions:

- ambiguous R5 `FPdim` becomes `fp_global_dimension`;
- `quantum_dimensions` is split into `simple_fp_dimensions` and child-bound
  `simple_categorical_dimensions` rather than inferred across subjects;
- `fusion_fingerprint` becomes a reference to the exact canonical based-ring
  identity;
- `self_dual` becomes `all_simples_self_dual`;
- `abelian` becomes a derived display only;
- `has_fermion` and its single witness become the complete exact negative-twist
  inventory;
- `has_condensable_boson` and its witness become the precise positive-twist
  inventory, with no condensation claim;
- factorization and twist-Galois outputs move to optional typed artifacts; and
- named-family and no-match outputs split into pattern, construction,
  validation-annex, and diagnostic facets.

Historical bytes and asserted field names remain preserved as migration
evidence. No old value is silently reinterpreted as a current claim.

## Consequences

- The Stage-I core is deliberately small enough to be semantically closed and
  large enough to support physical characterization, exact external
  comparison, and candidate prioritization.
- The exact Julia verifier remains the future product producer; the legacy
  Python `Characterization@v0-draft` path is diagnostic compatibility code
  until its outputs are replaced or retired.
- Stronger characterization implementations are preserved and may mature
  independently. Their absence cannot reduce a proved category profile, while
  an emitted stronger claim receives no reduced evidence standard.
- MC-4 must now decide how these typed claims and their evidence are stored.
  MC-5 and MC-6 remain responsible for relation/construction edges and legacy
  migration/public-query policy.
