# 0041 — Layered released category membership, pair disposition, and scope partition

**Status:** accepted human scientific-interface decision, 2026-08-06;
release-candidate implementation authorized; D6 common-membership wording and
the scalar/A1 release basis are superseded by ADR 0042; immutable rule release,
general matrix category identity, current-view activation, writer activation,
and genesis use deferred; executable v23/Runtime-v10 retention reconciled with
ADR 0053 on 2026-09-02

**Decision handle:** `CAT-V2-1`

**Builds on:**
[ADR 0016](0016-catalogue-equivalence-convention.md),
[ADR 0023](0023-collision-safe-canonical-scientific-identity.md),
[ADR 0024](0024-claim-calibrated-verification-lanes.md),
[ADR 0039](0039-solver-verifier-execution-contract-and-lossless-proposal-accounting.md),
and [ADR 0040](0040-closed-artifact-reference-and-exact-byte-closure.md)

**Successor clarification:**
[ADR 0042](0042-released-scalar-a1-category-identity-membership-and-assurance.md)
preserves the layered propositions but corrects the cardinality relation:
distinct equivalent presentations retain distinct memberships and join one
common mathematical category identity.  It also separates mathematical
identity from evidence-bearing release assurance, and keeps the membership
proposition itself independent of route-specific assurance and origin.

## Context

One complete presentation can be locally valid without establishing its
relation to another presentation. One exact pair can be equivalent or
distinct without accounting for a whole finite campaign. A complete partition
of one selected finite campaign does not prove that the campaign exhausts a
theoretical solution domain. These are different propositions with different
quantifiers and evidence obligations.

The multiplicity-free scalar and A1 routes already produce complete F and
joint-F/R SP2 identities under released equivalence semantics, at candidate
authority. The genuine-multiplicity route can terminally decide some exact
pairs but does not yet have a general, source- and order-independent permanent
category quotient signature. Symmetry construction and origin are additional
lineage claims; a category remains valid without a known symmetry origin and
may have more than one origin.

A monolithic category record would therefore either make scalar/A1 admission
wait for unrelated matrix or census work, or silently weaken matrix,
uniqueness, origin, or completeness semantics. This ADR separates the claims
before released-v2 implementation.

## Decision

### D1 — Membership is a single-presentation proposition

`category-membership@v2` states that one exact complete presentation belongs
to one stable category identity under one explicit categorical level, profile,
and equivalence ruleset. It binds the complete released scientific record,
fresh release assurance, independent identity replay, exact parentage, and
the immutable candidate-evidence closure.

Membership alone grants no pair-comparison completeness, selected-scope
uniqueness, novelty, solution-family coverage, census, current-view, writer,
or product authority.

### D2 — Pair disposition is a separate three-valued proposition

`category-pair-disposition@v2` states exactly one of:

- `EQUIVALENT`, with a complete exact witness or two memberships in the same
  class under a proved complete identity invariant;
- `DISTINCT`, with a complete exact obstruction under the declared ruleset;
  or
- `INDETERMINATE`, when neither terminal proposition is established.

`INDETERMINATE` does not refute either presentation and must never be treated
as `DISTINCT`. It blocks every merge, novelty, selected-scope uniqueness, or
product-admission claim that requires a terminal disposition for that pair.

### D3 — Selected-scope partition is finite and explicitly quantified

`selected-scope-category-partition@v2` binds one immutable finite scope and
proves that every supplied presentation appears exactly once in one category
class, with complete terminal evidence for every required equivalence and
distinctness relation. It rejects omissions, duplicates, scope changes,
unresolved members, `INDETERMINATE` residuals, and unproved merges.

The partition may use a spanning set of exact equivalence witnesses within a
class and exact distinctness between class anchors because equivalence is
transitive. This is a complete proof compression, not sampling or heuristic
pruning. A complete canonical identity invariant may replace the corresponding
pair executions at its declared profile.

The result proves exactly-once uniqueness only inside that selected scope. It
does not prove that the scope exhausts a solver domain, a fusion ring, a
symmetry family, a rank/multiplicity window, all categories, or the literature.

### D4 — Domain coverage and census remain separate

A finite-domain census requires both:

1. a selected-scope partition; and
2. a separately certified domain-cover proposition such as claim-selected C8.

Neither membership nor partition implicitly requests C8, a full ideal, a
global quotient, or an unbounded census. Those stronger mechanisms remain
mandatory exactly when the declared scientific claim requires them.

### D5 — F and R identities remain distinct layers

F membership identifies a fusion-category class. R membership identifies a
braided-category class and must bind the exact F presentation and F membership
that it refines. A braided pair disposition must preserve this parent
projection. Braided distinctness does not imply fusion distinctness.

Schema versions and mathematical rulesets are separate fields. A
`category-membership@v2` record may correctly use scalar `equivalence@v1` or
joint-F/R `equivalence@v1-joint-fr-gauge@2`; genuine multiplicity selects the
separately named `equivalence@v2` ruleset. The shared spelling `v2` creates no
semantic implication.

### D6 — Construction and origin are optional post-identity edges

A symmetry, category-coordinate, or other construction may point to an
already identified category through a separate immutable edge. Origin is not
a prerequisite for local validity, membership, or category existence. Two
constructions that produce the same category yield one category row and two
edges; an origin failure can refute only that origin claim.

No lane may create a private category identity. Scalar category-coordinate
and A1 symmetry routes that resolve the same exact F/R class must join the
same mathematical category identity and membership profile. Distinct exact
presentations retain distinct memberships, as corrected by ADR 0042.

### D7 — Genuine multiplicity fails closed at its actual open boundary

Matrix local validity and terminal pair dispositions remain valuable even
before a general stable category quotient signature exists. They may feed a
release-candidate pair and finite-partition audit. A final product membership
for a new genuine-multiplicity category still requires a source- and
order-independent permanent category identity, or an equally strict
ring-specific classification identity.

A pair-search miss remains `INDETERMINATE`. A scope-local representative hash,
first-seen presentation, member-list hash, or arbitrary anchor cannot become a
permanent category identity.

### D8 — Released identities are additive and closure-bound

Every authoritative v2 object is newly minted and binds the complete
`candidate-evidence-manifest@v1`, released rule/profile/component/runtime and
environment roots, and claim-required fresh release assurance. Existing
mixed-version candidate objects remain immutable evidence and are never
reinterpreted in place.

After the fresh mathematical assurance, membership joins, pair assembly,
partition, current folds, assembly, and writer preparation perform exact-byte
resolution and deterministic graph/fold operations only. They may not invoke
solver, ideal, pentagon, hexagon, C7, or category-equivalence entrypoints.

### D9 — Authority is monotone but not transitive across claim types

Membership does not imply partition. Pair disposition does not imply scope
coverage. Partition does not imply domain exhaustion. Origin does not imply
validity. External native-profile reproduction does not imply category
mapping. No consumer may infer a stronger proposition merely because its
dependencies are individually valid.

## Rejected alternatives

- **One monolithic released category record:** conflates quantifiers, makes
  scope or origin changes threaten category identity, and couples supported
  scalar/A1 admission to unresolved matrix or census work.
- **Membership plus an implicit pair relation:** loses exact
  `INDETERMINATE` outcomes needed by matrix and external comparison paths.
- **Scope-local union-find representative as product identity:** can re-key a
  category when later presentations arrive and is neither source- nor
  order-independent.
- **Require construction origin for membership:** rejects valid categories
  with no known symmetry origin and duplicates categories with multiple
  constructions.
- **Treat selected-scope uniqueness as census completeness:** omits the
  independent domain-cover quantifier.

## First implementation milestone

The authorized release-candidate slice is:

1. a dependency-closed `candidate-evidence-manifest@v1` over the original
   mixed-version candidate objects;
2. fixed schemas and validators for membership, pair disposition, and
   selected-scope partition, with every release/current/writer/product field
   false;
3. one scalar category-coordinate and one A1 symmetry route producing the same
   mathematical category identity while retaining one membership per distinct
   exact presentation;
4. F/R parent, collision, cross-route, `INDETERMINATE`, missing/duplicate
   scope member, origin-optional, multiple-origin, and no-authority controls;
5. a matrix pair adapter that remains release-candidate until its independent
   assurance and stable general identity obligations close.

Immutable rule release, current-view assembly, the atomic writer, general
matrix category identity, migration, external-union validation, and genesis
remain later gates.

## Candidate implementation status (2026-08-06)

The first milestone is implemented and current-byte qualified at
release-candidate scope. Identity
registry v16 fixes separate domains for the dependency-closed evidence
manifest, presentation membership, three-valued pair disposition, selected scope,
and selected-scope partition. The scalar category-coordinate and A1 symmetry
adapters emit the same membership profile and the SP2 adapter is required to
join their category class when their complete exact category identities agree,
without identifying distinct exact presentations or minting another category
identity. The rank-one Vec/rank-two A1 level-one
fixture establishes the scientifically distinct branch. A complete
current-byte matched control over the frozen source-blind `R2_001` pair-4
output and A1 level one now additionally produces two exact-presentation F/R
memberships, one terminal equivalent pair, one selected scope, and one one-class partition
under all 81 profiles. Cross-route evidence is rejected. All records remain
authority-free.

The matrix adapter can produce a terminal pair result only after a fresh
persisted Julia replay. That replay is a fresh execution of the same
implementation family, not an independent mathematical implementation. A
miss or unsupported path is `INDETERMINATE`, and the adapter supplies neither
a stable general matrix category identity nor release authority.

The exact candidate dependency surface is closed by an 81-profile registry,
component registry/effective contract v23, and Runtime-v10. Their semantic
digests are respectively
`e504aa57fb037df0f3dd8936f7a2547d6fef33e003f649d5602e0e056ed20519`,
`b27ff5dddf390cc411d81e50c21a7917af636e65597088040aad70239eac9029`,
`f305ea9e12ca3ced4e0b647c81fbf967289746fab2922786cab357ab8ce34b4e`,
and
`f767bd74e97afdeb67f53e5180c669a61b1c6318d8819f45f58f5d767c2a55ee`.
Focused profile, component, and runtime qualification has passed. The final
current-byte matrix replay also passed both terminal `EQUIVALENT` and
`DISTINCT` adapter branches in 171.41 seconds with maximum RSS 1,415,495,680
bytes and no recorded swap. The complete matched scalar/A1 vertical passed
from scratch in 6,981.70 seconds with maximum RSS 1,139,212,288 bytes and no
recorded swap. Its first execution reached the final pair/scope/partition join
and exposed an orchestration defect: the active compiled registry was supplied
both as a caller assignment and as the closure builder's own registry. The
repair removes exactly that active assignment, rejects the same identity with
different bytes, and retains the predecessor 70-profile registry as scientific
evidence. The clean rerun passed the full closure and rejection controls.
These resource observations are diagnostics, not scientific constraints.

This implementation does not alter the decision boundary: fresh released
assurance and released identity/profile authority, independent matrix
assurance, stable general matrix identity, immutable rule release,
current/common assembly, the guarded atomic writer, migration,
external-union validation, and clean genesis are still open.

The current-byte qualification freezes evidence only at candidate scope. It
does not itself select or activate the immutable scalar/A1 release rule. That
authority-bearing step requires a separate human review of the exact
route-scoped ruleset, profile and dependency basis; the combined candidate
inventory is not an admissible release unit.

Component v23 and Runtime-v10 are one authority-free inventory of all current
candidate routes; they must not be promoted wholesale by changing false fields
or deleting open requirements. Release readiness is route-scoped. The
scalar/A1 common-membership route may proceed through released assurance,
current assembly, and the writer without waiting for a general matrix identity.
The matrix terminal-pair route requires its own independent assurance before
release, and a matrix presentation requires a stable general identity before
it can enter product membership or a product partition. An unsupported matrix
route fails closed locally; it does not reduce scalar/A1 authority or weaken
the matrix proposition.

ADR 0053 later separates preservation of this frozen candidate evidence from
permanent retention of its chronological executable wrapper. P1-R52 removes
the v23 registry/effective and Runtime-v10 implementations and controls only
after the current direct execution projection excludes them and the direct
81-profile, category-v2, and matrix controls pass independently. Their frozen
candidate JSON and schemas remain unchanged at the producing revision. This
changes neither the layered propositions above nor any authority decision.
