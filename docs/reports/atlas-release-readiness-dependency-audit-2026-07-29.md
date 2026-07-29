# Stage-I Atlas release-readiness dependency audit

**Date:** 2026-07-29
**Scope:** the proposal-to-release boundary for MC-1 through MC-6
**Authority:** implementation audit only; no rule release, claim admission, or
product activation

## Outcome

The MC-1 through MC-6 proposal mechanisms are not blocked by another global
classification redesign. They are blocked by the absence of concrete,
content-bound validator implementations and authoritative persistence at the
interfaces where the proposal code still accepts runtime callbacks.

Real-root disposition, remint, or product writing must not precede this layer.
Doing so would let a caller choose the implementation that establishes a
subject, primary artifact, proposition, evidence replay, gate, edge, public
record, or count state. A frozen profile name alone does not freeze the
validator behind that name.

The first release-candidate increment therefore binds the complete
`scientific-claim-validation-suite@v1` role universe and implements four roles
whose deterministic validators already exist:

- Atlas profile registry;
- successor identity-domain registry;
- subject/artifact registry; and
- claim-contract registry.

The candidate registry binds one fixed entrypoint per implemented role, its
recursively discovered repository-local Python import closure, all registered
data/schema dependencies, and the exact pinned Python requirements file. It
persists only repository-relative paths. The registry semantic SHA-256 is
`21e27e6550d8582bce59f6368691ed64c7bb5adf08b5080ab50a7472e1ad6e02`.

Ten validation-suite roles remain explicitly open:

- additional-artifact relation;
- artifact locator;
- artifact parser;
- assurance bundle;
- claim admission;
- claim record;
- evidence replay;
- primary artifact;
- proposition; and
- subject/parent validation.

The post-admission, assembly, typed-edge, migration, public-view, count, and
writer callbacks are additional release obligations outside this fourteen-role
suite. The candidate refuses `require_released=True`, carries no product
authority, and retains fresh-process execution, live runtime attestation,
independent registry replay, completion of the remaining roles, and human rule
review as blockers.

## Scientific gap found before the next implementation group

The subject/artifact registry names exact primary-artifact profiles for `N`,
`F`, `R`, pivotal, balanced, and compatible-unitary metric data. The current
runtime tests exercise those profiles with synthetic artifact bodies and
caller-supplied validators. There is not yet a released generic artifact
envelope, producer, parser, or content validator for those six roles.

Existing exact spine, scalar-refinement, matrix-scheme, A1, and campaign
artifacts are valuable inputs, but none may silently become the universal
primary-artifact format. Their propositions differ: a coordinate presentation,
a solver ideal, a quotient-completeness certificate, a refinement-family
artifact, and an enumeration receipt are not interchangeable.

Therefore the next rule-design decision is the proposed
[ADR 0034](../decisions/0034-exact-primary-artifact-envelopes-and-validator-boundaries.md).
Its first draft passed in direction but failed the required science-first
boundary audit: physical blobs, logical presentations, categorical validity,
and semantic subject identity were not sufficiently separated; matrix and
compatible-unitarity closure was abbreviated; and “full ideal” was ambiguous.
The [persisted audit](adr-0034-science-first-boundary-audit-2026-07-29.md)
returned that draft for revision. The revised design now records the exact
layering, Stage-I scope, complete matrix/refinement obligations, complete
polynomial-problem evidence, and external-source boundary. Human review
accepted it prospectively on 2026-07-29 without releasing any implementation
or runtime authority.

The first proposal-only vertical implementation now covers `N`. Separate
identity overlays bind physical blob, complete logical presentation, validity
proposition, and post-validity based-ring subject semantics. Dense and sparse
blobs reconstruct the same complete logical tensor, with sparse omitted-zero
semantics explicitly carried by the blob contract. Ordinary and separately
implemented exact Python replays must agree. The component overlay binds four
N-scoped callables and their complete local dependency closures, but explicitly
leaves all four parent suite roles globally open: these call signatures are not
yet successor claim-runtime adapters and they do not cover `F`, `R`, or
refinements. Cross-language replay, real locators/evidence paths, legacy item
dispositions, runtime attestation, and human release remain blockers. No
admission, migration, writer, or product authority was added.

The next proposal-only increment now covers the complete local-validity `F`
boundary for both scalar and genuine-multiplicity presentations. Dense blobs
state every admissible matrix entry; compact blobs omit only mechanically
reconstructed strict-unit entries and still state every non-unit entry,
including exact zeros. Both decode against the exact logical `N` parent to one
complete matrix function with explicit fusion-space bases, path orders,
associator direction, rigidity and gauge conventions, and indexed algebraic
values. An exact positive `N` proposition is mandatory before the ordinary
matrix checker and a separately implemented exact matrix replay may issue the
local F proposition. Rank-one, exact non-rational `Z3`, gauge-coboundary, and
genuine-multiplicity `Rep(A4)` controls pass.

This increment also records a scientifically necessary stop: local F validity
does not mint a semantic fusion-category identity. Scalar identity waits for a
content-bound exact-equivalence component, and genuine multiplicity waits for
general `equivalence@v2`. The F component overlay therefore binds parser,
primary-artifact, and proposition callables but deliberately leaves the
subject/parent role unresolved. `R`, refinements, claim-runtime adapters,
release evidence, and product authority remain open.

## Dependency order

1. **Accepted primary-data design.** Implement the prospectively accepted ADR
   0034 without weakening its four-layer identity order, exact `N/F/R` and
   refinement universes, algebraic-value bridge, complete solver-problem
   evidence, or external/legacy separation. Design acceptance grants no
   runtime authority.
2. **Vertical core slices.** Implement common blob/logical-
   presentation/subject primitives and then complete content-bound slices in
   order: `N` artifact plus based-ring proposition and identity, `F` plus
   fusion proposition and claim-required identity, `R` plus braided
   proposition and identity,
   followed by refinement and compatible-unitarity child slices. Locator,
   parser, replay, subject/parent, and additional-artifact components close
   within those slices rather than preceding their mathematical propositions.
3. **Admission components.** Bind claim-record, assurance-bundle, admission,
   state, availability, policy, expected-run, conflict, assembly, and release-
   scope validators. Complete the lossless operational-outcome mapping.
4. **Edge and public-data components.** Bind mathematical edge witnesses,
   global edge-catalog assembly, occurrence dispositions, public record/scope,
   explicit-domain count state/support, and guarded product/annex writers.
5. **Release evidence.** Execute independent registry/component replay,
   fresh-process execution, and exact runtime attestation. Present the complete
   immutable candidate at the human rule-evolution gate. Acceptance must not be
   inferred from implementation or tests.
6. **Real migration.** Only under released components, publish and replay the
   all-real-root universe, disposition every identity and semantic occurrence,
   remint all current objects/relations/evidence, and obtain zero omission and
   zero unresolved product-eligible items.
7. **Stage-I campaigns.** Run `T-EXT-QUAL`, the source-blind empty-state
   `T-50` build, post-freeze `T-EXT-OBJECT`/`T-45` three-source validation,
   close every in-scope residual without lowering its bar, and repeat before
   the genesis decision.

This order does not make stronger census work a universal discovery blocker.
It fixes authority and exact data semantics before any migration or product
write that would depend on them.

## Commit and push cadence

A coherent local commit is not a push milestone. Dependent release-candidate
increments use focused tests and local commits. The next planned push boundary
is the complete, reviewed Atlas validation/persistence release candidate, or
the repository's existing fifteen-unpushed-commit trigger if reached first.
Every actual push still runs the unchanged full pre-push gate.
