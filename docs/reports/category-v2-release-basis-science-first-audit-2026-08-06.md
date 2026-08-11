# Category-v2 release-basis science-first audit — 2026-08-06

**Audience:** scientific lead, theory developers, and rule-release reviewers

**Status:** pre-implementation audit complete; no immutable rule, record,
writer, product, or genesis authority is granted

**Purpose:** re-audit the scalar/A1 category-v2 release proposal together with
the preceding solver/verifier, closure, identity-remint, C7-reuse, CAT-V2, and
MC-1 through MC-6 decisions

## Executive verdict

The solver/verifier execution contract, exact-byte closure, and narrowly
scoped same-transaction C7 reuse pass unchanged.  The additive released-v2
remint and CAT-V2 layering are scientifically sound in direction but require
the successor rules in ADR 0042 before implementation can seek immutable
release.

The audit found one concrete semantic defect in ADR 0041's wording.  A
membership is a proposition from one exact presentation to one category
identity.  Distinct equivalent presentations therefore retain distinct
memberships to one category identity; only an identical presentation may
share one membership while retaining multiple origins.  The existing
candidate implementation already follows the former structure in its
cross-route pair test.  The text saying that a complete category class joins
one common membership is superseded by ADR 0042.

The audit also requires a strict separation between:

1. the mathematical category identity, which is independent of evidence,
   producer route, construction origin, execution environment, and machine;
2. the presentation-membership proposition and its released assurance; and
3. the category row assembled from all released memberships in one exact
   equivalence class.

The first implementation-conformance pass exposed one further defect before
any immutable activation: the draft membership payload included its
route-specific release assurance.  That would mint different membership
identities when the same exact presentation was replayed through another
route, runtime, or environment.  It contradicts both ADR 0042's one-
presentation proposition and MC-4's normalized claim/evidence split.  The
corrected contract keeps membership as the evidence-independent proposition
`(presentation, mathematical category identity, categorical profile,
ruleset, exact F parent)` and makes each assurance a separate content-bound
support record naming that proposition.  No candidate closure may be frozen
until the implementation and adversarial controls conform to this correction.

The first complete current-byte vertical then exposed a second, independent
boundary error in its final fixture expectation. The real frozen scalar
`R2_001` pair-4 output and A1 level one have equal complete mathematical
category identities but different exact presentations. They therefore
require two memberships and one exact `EQUIVALENT` pair, not one coalesced
membership. All route-local mathematics passed before the incorrect
singleton assertion failed after 7,451.95 seconds. A second complete run
constructed and freshly resolved the corrected pair and partition, then
failed after 7,413.76 seconds because a final test assertion read the
partition wrapper through `body` rather than
`canonical_identity.payload`. That schema access was corrected and added to
the focused candidate gate; neither failure was accepted as a scientific
pass.

The final current-byte rerun exited 0 in 7,534.18 seconds with maximum RSS
1,140,375,552 bytes and zero swaps. It completed both route-local verticals,
retained the two distinct memberships and two route assurances, proved their
equal complete mathematical category identity through one terminal
`EQUIVALENT` pair, retained disjoint category- and symmetry-coordinate
origins, closed a two-member one-class one-proof partition under all 80
profiles, rejected every exercised cross-route evidence substitution, and
granted no C8, global-quotient, current-canon, uniqueness, release, writer, or
product authority. The resource values are diagnostic observations, not
constraints.

The same implementation audit found that the authority-free pair and
partition claim builders do not yet emit a separate qualification
mechanically covering their membership assurances. Retaining assurance
documents as sibling closure roots is lossless evidence storage but is not,
by itself, a typed support proposition. This creates no current false claim
because all release authority is false. It is now an explicit immutable-
activation blocker and must be closed without placing evidence inside
mathematical claim identities.

No reviewed decision makes runtime, memory, rank, multiplicity, or an
operational search control part of the scientific truth conditions.

## Decision dispositions

| Decision | Scientific disposition | Remaining boundary |
|---|---|---|
| ADR 0039 solver/verifier execution contract | Pass | Released adapters and writer remain separate gates |
| ADR 0040 exact-byte closure | Pass | Fresh-process release replay and writer crash evidence remain open |
| ADR 0040 additive released-v2 remint | Amend through ADR 0042 | Mathematical identity must be separated from evidence-bearing release records and reminted from production `spec@v3` |
| ADR 0040 one-use C7 observation | Pass without generalization | It may suppress only the immediately redundant A1-local execution and supplies no durable or independent evidence |
| ADR 0041 CAT-V2 layering | Amend through ADR 0042 | Correct membership cardinality, release-assurance composition, and route-independent identity |
| Matrix `equivalence@v2` candidate-pair procedure | Retain as candidate | A distinct negative compiler and stable general matrix category identity remain release requirements |
| MC-1 through MC-6 | Prior design dispositions remain valid | Implementation-conformance and actual product-evidence audits remain required |

## Scientific audit

### Mathematical equivalence profile

For one complete multiplicity-free presentation with fixed full support, the
complete saturated character-lattice monomials classify the scalar gauge
orbit, and minimization over the complete based-ring automorphism action
upgrades the identity to the declared monoidal-equivalence profile.  The
repository's joint F/R extension uses the complete concatenated F/R character
matrix and the simultaneous gauge action.  It is not an invariant sample,
sparse approximation, or learned fingerprint.

[Hagge--Titsworth](https://arxiv.org/abs/1509.03275) supplies the
multiplicity-free invariant-theory basis.  [Davidovich--Hagge--Wang](https://arxiv.org/abs/1305.2229)
supplies the simultaneous F/R gauge and based-ring relabelling action and its
equivalence interpretation.  The detailed joint-F/R sufficiency and
strict-unit reduction are explicit repository arguments recorded in ADR
0034; they are not attributed to a stronger external theorem.
<!-- scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1 -->
<!-- scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1 -->

This result applies only after the complete fusion tensor mechanically proves
that every fusion multiplicity is zero or one.  A route name cannot establish
that hypothesis.  Genuine multiplicity remains under the matrix profile and
must fail closed at the current open boundary.

### Validity and identity assurance

An independent C7 replay proves a category-identity proposition; it
deliberately does not recompute local category algebra.  It therefore cannot
alone release a membership.  The release assurance must compose exact
released evidence for both:

- complete local validity, including the complete N/F[/R] coordinate
  universe, exact F parentage, all applicable axioms, and the required
  independent C6 replay; and
- complete category identity, including the independent C7 replay and full
  collision-safe identity envelope.

The composite assurance may join those already completed released receipts;
it must not pretend that C7 is a second local-validity implementation or run
the same implementation twice as independent evidence.

### Identity and membership cardinality

Let `P` be an exact complete presentation and `K(P)` its complete category
identity under one released profile.  The authoritative layers are:

```text
presentation P
  -> membership proposition M(P, K(P))
  -> mathematical category identity K(P)

assurance A_i(P, route, evidence, runtime)
  -> supports M(P, K(P))
```

If distinct presentations `P` and `Q` are equivalent, then `K(P) = K(Q)` but
`M(P, K(P), ...)` and `M(Q, K(Q), ...)` remain distinct membership records.
If the exact presentation is identical, one membership may be shared while
all proposal and construction origins remain separate immutable edges.  The
product category row is unique by `K`, not by selecting one membership as an
arbitrary representative.

Assurance is not an argument of `M`.  An assurance `A_i -> M(P, K(P))` binds
one exact route/runtime/evidence closure.  Multiple valid `A_i` records may
support the same `M`, and all remain preserved.  This is evidence
normalization, not evidence weakening: a released consumer must still resolve
at least one complete fresh assurance before treating `M` as admitted.

An unequal membership record, assurance record, environment root, route, or
origin is never a distinctness obstruction.  Only unequal complete
mathematical category identities under the same released categorical level
and equivalence profile can supply the scalar multiplicity-free obstruction.

### Scope completeness

A selected-scope partition proves exactly-once membership only for its
immutable supplied scope.  Product exactly-once authority additionally
requires a separately replayed statement that this scope equals the complete
set of admitted current memberships at the frozen transaction boundary.  A
finite-window or family census additionally requires its own C8/domain-cover
proposition.  None of these claims is inferred from one candidate identity or
one finite partition.

## Efficiency audit

The following transformations are lossless and recommended:

- run duplicate-key, canonical-byte, schema, exact-root, parentage, complete-N,
  and multiplicity-profile checks before expensive category algebra;
- coalesce byte-identical presentations before heavy verification while
  retaining every origin occurrence;
- produce one fresh assurance for one exact presentation, proposition,
  ruleset, implementation, component/runtime closure, and release execution;
- consume that assurance by exact-byte graph/fold operations downstream,
  without rerunning pentagon, hexagon, C6, C7, ideal, or equivalence code; and
- group released memberships by complete mathematical category identity and
  retain collision checks on the complete identity envelope rather than
  performing a heavy solver execution for every pair.

These transformations do not introduce a time or memory budget, do not trade
time for space, and do not turn an operational miss into a terminal result.
The scalar/A1 release runtime must be scoped to the qualified adapters instead
of promoting the combined candidate inventory that also contains unresolved
matrix work.

## Regression against MC-1 through MC-6

The successor rules preserve the earlier architecture:

- MC-1 remains open-world; missing claims stay unknown.
- MC-2 still requires modularity and compatible unitarity on the same exact
  ribbon child; an R membership is not a UMTC claim.
- MC-3 retains complete exact primary coordinates and makes production
  `spec@v3` remint mandatory.
- MC-4 keeps mathematical identity, primary artifacts, evidence-bearing
  claims, and assembled views distinct.
- MC-5 retains category and symmetry origins as exact post-identity edges and
  never duplicates a category because it has multiple constructions.
- MC-6 still requires no-ingest qualification, empty-state source-blind
  genesis, a frozen product, complete three-source record-union comparison,
  and a repeated clean gate.  A CAT-V2 selected-scope partition substitutes
  for none of those propositions.

## Post-correction decision audit

The corrected ADR 0042 clauses have the following science-first disposition.
“Pass” here means the rule is suitable for candidate implementation; it is not
immutable activation evidence.

| Clause | Scientific correctness, accuracy, completeness, and rigor | Efficiency consequence | Disposition |
|---|---|---|---|
| D1 identity/membership separation | Mathematical identity, membership proposition, assurance, and origins now have distinct quantifiers and identities | Exact duplicate presentations can coalesce without discarding support occurrences | Pass after removing assurance from membership identity |
| D2 route-independent mathematical identity | Route, machine, environment, evidence, and origin cannot create mathematical distinctness | Replays reuse the same mathematical key | Pass |
| D3 fresh `spec@v3` remint | Complete duplicate-rejecting logical bytes are reconstructed rather than relabelling compatibility artifacts | Cheap canonical-byte rejection precedes algebra | Pass; immutable remint evidence remains open |
| D4 complete-N eligibility | Every `N_ab^c` is checked; no route, family, rank, or resource proxy establishes multiplicity freedom | Matrix work is not invoked for proved scalar cases | Pass |
| D5 composite assurance | Local validity and category identity remain separately proved and exactly joined; assurance names the membership it supports | One completed assurance is reused downstream | Pass after normalizing the support direction; fresh released execution remains open |
| D6 role completeness | Exact role cardinality and occurrence accounting are claim-scoped and cannot imply a census | Missing/crossed dependencies fail before heavy work | Pass |
| D7 pair disposition | Only complete mathematical identity under one profile establishes scalar `EQUIVALENT` or `DISTINCT`; every released input must additionally have matching membership assurance | Evidence inequality never triggers another solver run or a false obstruction | Mathematical claim passes; separate pair qualification remains an activation blocker |
| D8 partition/scope separation | Selected-scope uniqueness, assurance qualification, current-scope closure, and domain coverage retain separate proofs | Finite partition work is not inflated into unrequested C8/census work | Pure partition claim passes; assurance-qualified partition bridge remains open |
| D9 no-algebra downstream | Deduplication is permitted only with lossless assurance/origin retention; all later operations are exact graph/fold operations | Removes repeated solver/verifier executions without weakening evidence | Pass in design; current-byte adversarial qualification remains open |
| D10 bounded initial release slice | Scalar/A1 support is not converted into matrix, UMTC, census, novelty, writer, product, or genesis authority | Unrelated stronger lanes do not block this qualified slice | Pass |

The preceding decisions remain aligned only with their original quantifiers:

- ADR 0039 remains the solver/verifier execution boundary; proposal search may
  be heuristic, but normal-return accounting and verifier verdicts are not.
- ADR 0040 remains the exact-byte closure boundary; same-transaction C7 reuse
  suppresses only one redundant execution and creates no independent evidence.
- ADR 0041 remains the membership/pair/partition/domain layering decision, with
  its common-membership wording superseded and its membership proposition now
  explicitly evidence-independent.
- MC-1 through MC-6 retain their prior dispositions.  In particular, this
  correction enforces MC-4 rather than weakening it, and keeps all MC-5 origin
  occurrences and MC-6 external-union/genesis obligations outside category
  mathematical identity.

No reviewed rule introduces a scientific timeout, memory ceiling, rank bound,
fusion-multiplicity cutoff beyond the proved scalar-profile hypothesis,
learned routing threshold, sparse approximation, or time-for-space trade.  An
8 GiB run remains only a diagnostic pressure observation; final external-union
validation may use substantially larger machines.

The candidate Runtime JSON binds the selected components and their source
closure, but its loader is necessarily part of a minimal trusted bootstrap.
Self-hashing that loader would not make its behavior independent evidence.
Immutable activation must therefore bind the bootstrap through the reviewed
release package or an externally authenticated manifest and qualify those
exact bytes in a fresh process.  Until then, `released_roots_established` and
all release authority remain false.

## Implementation disposition

ADR 0042 may remain in additive release-candidate implementation. Immutable
activation remains blocked until the exact proposed release registry,
production `spec@v3` remint, fresh-process composite assurance, route-role
completeness, corrected cross-route membership cardinality, assurance-
qualified pair/partition semantics, and no-algebra downstream path pass
current-byte adversarial qualification.
Matrix identity, C8/domain coverage, current-view closure, the guarded writer,
external-union validation, and genesis remain separate later gates.
