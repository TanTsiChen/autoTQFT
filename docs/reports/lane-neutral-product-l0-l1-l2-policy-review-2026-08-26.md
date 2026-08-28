# Lane-neutral product L0/L1/L2 policy review

**Status:** human decision packet; no lineage-independent product root,
immutable activation, current-scope authority, domain-cover authority, or
release authority is minted by this document

**Accepted successor:** [ADR 0050](../decisions/0050-lane-neutral-product-comparison-scope-and-trust-selection.md)
accepts the audited policy with corrections.  It renames the comparison
layers P0/P1/P2/P3, removes construction lineage from P0, predeclares scope
before output closure, compares semantic evidence adequacy rather than
incidental proof realization, and removes future scalar/matrix overlap from
the first projector's blockers.  The proposal below remains historical review
input and is not implementation authority where it differs from ADR 0050.

**Implementation successor (2026-08-27):** the authority-free ADR-0050
projector now resolves a predeclared semantic scope from an authenticated
public product reopen, reconstructs P0/P1/P2 from the exact P3 closure, and
retains the exact generation-one transaction receipt in each P3. A two-clean
trial at exact commit `785b4611` reproduced the same scope and P0/P1/P2 roots;
both P3 histories independently validated one receipt. P3 equality was
observed but is not required. Construction/relation-edge accounting, evidence
adequacy, final-tip qualification, trust selection, and immutable activation
remain open. The exact evidence is recorded in the
[current-view readiness successor](lane-neutral-six-member-current-view-readiness-2026-08-26.md).

## Question

The real six-member lane-neutral package has crossed the common router,
writer, recovery, and durable-reopen path.  Before repeated clean genesis can
compare two products, the project must decide which scientific facts are equal
across runs and which exact execution facts are retained without participating
in that equality.

The labels in this report mean **product-comparison L0/L1/L2/L3**.  They are
not the category-search L0 fusion-ring, L1 categorification, and L2 braiding
stages, and they are not credibility grades.

## Current evidence

The publicly reopened current view contains:

- 9 mathematical category records: 4 fusion and 5 braided;
- 11 distinct presentation memberships;
- 11 distinct physical presentations; and
- 12 retained assurance occurrences.

The source package retains both `category_coordinates` and
`symmetry_coordinates` origins.  Equal mathematical memberships coalesce in
the current view while distinct physical presentations and assurance
occurrences remain lossless.

The package's selected-scope proposition has a different denominator.  It is
an R-only scope over 6 members and 5 braided classes.  Its frozen bytes
explicitly state that `current_scope_established` and
`domain_cover_established` are false.  It therefore cannot be relabelled as a
current-scope proposition for all 9 F/R records, and it cannot establish a
finite-domain census.

The current snapshot and active head additionally retain application order,
package references, generation, and transaction receipts.  Those facts are
necessary for exact replay of one execution, but fresh package order or
transaction identities may differ across two scientifically equal clean
genesis runs.

## Existing modular projection is not the product projector

`prototype/solver_verifier_causal_product_modular_projection.py` consumes one
legacy causal-family package member and one level-R assurance, then derives
modular data such as exact S/T information through Julia/Nemo and
Python/SymPy routes.  It does not account for the 9 product records, 11
memberships, 11 presentations, 12 assurance occurrences, or current-scope
quantifier.

That module remains useful evidence for a member-level modular-invariant
claim.  Adapting its output into product equality would conflate a derived
invariant projection with the lossless lineage-independent scientific
product.  No such reuse is recommended.

## Proposed conservative equality policy

This section is a proposal for human review, not an accepted release policy.

### Product-comparison L0 — category census

L0 should compare the complete sorted set of mathematical category identities
present in the selected product view, with their category layer (F or R),
released construction/family lineage, and separately typed quantified scope
propositions.

For the present fixture, the observable record denominator is therefore 9,
not 5.  The existing 6-member R scope may appear as an exact R-only scope
proposition, but it must not be widened to cover the 4 F records or promoted to
current/domain coverage.

L0 must exclude package IDs, transaction generations, snapshot/head IDs,
publication receipts, attempt/session IDs, and solver ordinals.  Equality at
this layer says that the same quotient objects and the same declared domains
are present; it does not say that the full scientific databases or execution
histories are equal.

### Product-comparison L1 — full scientific product

L1 should add every scientifically distinct logical and physical N/F/R
presentation, presentation-to-category membership, F parent of every R
presentation, typed construction or relation edge, and exact released scope
proposition.

Repeated clean genesis should require equality at this layer.  In particular,
coalescing two equal memberships must not erase their distinct physical
presentations or origins, and a braided identity must not erase its fusion
parent.

### Product-comparison L2 — evidence adequacy

L2 should add the complete multiset of semantic proof obligations, independent
route classes, validity/equivalence/coverage dispositions, role
cardinalities, and occurrence accounting.  Every referenced byte string must
be resolved and validated before projection.

Fresh run-instance IDs are not part of the compared L2 root.  Their exact
multiset must nevertheless remain in a separately bound, non-compared annex
so that normalization cannot erase missing evidence, duplicate evidence, or
route collapse.

### Product-comparison L3 — transaction lineage

L3 should retain the exact application order, package objects, generations,
snapshots, heads, and publication receipts for one run.  It remains fully
reopenable and auditable but is not required to be equal across independent
clean genesis executions.

## Origin normalization requires route-specific review

Raw origin identifiers mix semantic lineage with operational coordinates.
They must not be copied wholesale into L0/L1, and they must not be discarded
wholesale either.

A released projector should use a registered route-specific semantic origin
adapter:

- symmetry construction retains the exact family, level, root data/global
  form where applicable, construction operation, ruleset, and semantic input;
- category-coordinate construction retains the declared fusion-ring/input
  identity, solver mode, ruleset, and semantic subject;
- session, attempt, worker, nonce, temporary path, request ordinal, and raw
  solver index remain only in the exact run-instance annex or L3.

The exact field list for every registered route is a human scientific policy
decision.  A generic "drop IDs" rule is too weak, while comparing every raw
origin byte is too strong.

## Historical blocking decisions before ADR 0050

The following choices cannot be inferred from the current artifact bytes:

1. whether the first released L0 root covers both F and R records, as
   recommended here, or a separately selected layer-specific product;
2. which exact current-scope proposition covers that denominator—the existing
   R-only scope does not;
3. the route-specific semantic origin fields and independent-route classes;
4. the run-local normalization whitelist and placement of physical encodings;
5. how future scalar/matrix overlap enters L0/L1 without re-keying an existing
   category.

Until these are accepted, an implementation could emit only an
authority-free full-fidelity observation.  It must not call that observation
a released L0/L1/L2 root or use it for immutable activation.

## Historical recommended implementation order

1. Accept an additive policy decision fixing the five choices above and an
   exact current-scope proposition for the selected denominator.
2. Implement a new authority-free projector that accepts a product directory,
   internally calls the public current-view reopen path, resolves every source
   object, and emits separately typed L0, L1, L2, run-instance-annex, and L3
   roots.
3. Require strict schemas, canonical bytes, content-derived identities,
   object-first/root-last publication, and public durable reopen.  Every
   authority field remains false.
4. Test package-order permutation, fresh transaction IDs, missing or duplicate
   presentations, lost F/R parentage, origin-route collapse, assurance
   occurrence changes, scope widening, referenced-byte tampering, and
   normalization of an unlisted field.
5. Run two fresh six-member genesis executions and require L1/L2 equality
   while retaining distinct exact L3 histories.
6. Select the separate ADR-0043 out-of-package trust record, then conduct the
   human immutable-activation review over the frozen package, projector,
   router, writer, comparison roots, trust record, and activation diff.

## Non-claims

This review does not establish a released current view, selected current-scope
coverage, finite-domain coverage, category census, novelty, external-database
union, clean genesis, product exactly-once authority, or immutable activation.
It also does not block category or symmetry search from retaining another
fully verified positive category while product-release policy is reviewed.
