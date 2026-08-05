# CR-1 receipt-backed independent C6 executor pre-audit — 2026-08-04

## Scope and decision

This audit fixes the mathematical-independence boundary immediately after the
receipt-backed F-to-R successor candidate vertical.  It does not change the
search quantifier, C4/C5 primary validity, C7 equivalence, category identity,
admission, release, or product-writing rules.

The next component is a fresh-process C6 executor over the exact presentation
already bound by CR-1.  It must use the separately implemented
`AtlasFIndependent.jl` and `AtlasRIndependent.jl` kernels, bind the unchanged
primary receipt and its deterministic logical-coordinate projection, and emit
typed independent receipts.  Existing dual-replay proposition payloads and
the independent CR-1 archive/profile replay are useful differential evidence,
but neither is a C6 receipt for this successor transaction.

The executor belongs to the admission lane.  Candidate search and primary
local verification stop before it unless stronger assurance is explicitly
requested.

## Exact input boundary

One C6 route consumes:

- one freshly resolved CR-1 artifact closure;
- its exact F and R presentation-evidence adapter records;
- every source receipt, source presentation, implementation reference, and
  runtime reference named by those records;
- the complete logical N/F/R coordinate identities reconstructed by the
  adapter; and
- a newly observed, domain-separated C6 exact-runtime-v2 attestation whose
  environment body is validated by the immutable v1 implementation.

The adapter pair is freshly replayed against the supplied closure before any
category algebra runs.  Equal content addresses require equal exact bytes.
The executor independently constructs the complete matrix-indexed transport
consumed by its Julia kernel and checks that the F projection of the R
transport is exactly the adapter's F presentation.  A transport mismatch is
an input/join failure, not a negative theorem about the category.

The process-local result retains every direct adapter dependency and the
complete small evidence closure of each primary receipt.  It does not copy the
entire historical CR-1 archive recursively.  The later C6 closure builder must
merge the unchanged original resolved assignments with the new C6 artifacts
under exact-address/equal-byte collision checks.

## Route-specific execution

### Ordinary scalar route

The scalar route has two different primary receipts and retains that graph:

1. a fresh independent F process checks the complete N/F presentation,
   including completeness, rigidity, associator invertibility, and every
   multiplicity-contracted pentagon; and
2. a fresh independent R process checks the complete N/F/R presentation,
   including its own independent F path, R-block invertibility, and both
   matrix hexagons.

The second process does not trust the primary dependent-R receipt's F parent.
Its full braided receipt therefore supplies independent evidence for the
complete braided proposition.  Any later optimization that replaces this
with an independent-parent/dependent-child graph must prove exactly the same
strength before it can replace this baseline.

### A1 shared-receipt route

The A1 route has one primary braided receipt over one complete N/F/R
presentation.  One fresh complete independent braided execution may be
projected into distinct F and R independent receipts because its trace proves
both predicates over the exact same logical coordinates.  The receipts retain
different proposition profiles and claim joins.  Sharing one process does not
merge the F and R claims or their support records.

## Mathematical implementation boundary

The independent component may share the accepted exact algebraic-number
substrate, canonical value language, and deterministic transport contract.
It must not import or invoke the primary `Verify.jl` implementation.  Its
implementation identity and complete component-source closure are bound into
every receipt and must differ from each named primary implementation.

The mathematical implementation identity contains only the independent Julia
driver, `AtlasFIndependent.jl`, `AtlasRIndependent.jl`, their exact substrate,
runtime probe, and pinned Julia package bytes.  The Python route binder is a
different component: it validates CR-1, constructs the deterministic
transport, and mints receipts, but is not presented as a second mathematical
implementation.  The versioned Runtime overlay must bind both components.

`AtlasFIndependent.jl` reconstructs the full matrix coordinate universe and
checks strict-unit closure, simple-dual bubbles, complete block invertibility,
and all pentagons.  `AtlasRIndependent.jl` first establishes that F proposition,
then reconstructs every R block and checks both hexagons.  Neither component
computes equivalence, a solution-family quotient, novelty, a census, or
admission.

The driver must expose the F and R stage outcomes without executing the F
mathematics twice inside one braided process.  This is a representation and
execution improvement only; the complete predicate set is unchanged.

## Receipt and assurance boundary

Each independent receipt binds:

- the applicable primary receipt identity and primary implementation;
- the exact source presentation and adapter record;
- the complete logical transport used by the independent kernel;
- the fresh runtime attestation;
- the distinct independent implementation and every component byte;
- the complete C0/C4 or C0/C4/C5 trace; and
- an explicit absence of search, equivalence, admission, writer, release, and
  product authority.

The later C6 assurance composite is structural.  It binds the primary and
independent receipts, both implementations, the receipt-backed C7 result,
support record, semantic claim key, and exact closure, then records the C6
agreement.  It must not rerun pentagon or hexagon mathematics.  Only the
subsequent versioned admission lane may consume that composite.

The current 37-profile compact registry is immutable.  C6 kernel,
implementation, assurance, and admission artifacts require an explicitly
versioned profile overlay and runtime contract; they must not be disguised as
one of the existing primary/dependent profiles.

## Required controls

The implementation must mechanically reject:

- an unresolved closure or an adapter not freshly reproduced from it;
- exchanged F/R adapters, receipts, presentations, implementations, logical
  coordinates, predicate projections, or route provenance;
- a primary receipt or presentation whose exact bytes differ from its
  reference;
- an R transport whose N/F projection differs from the F adapter;
- a repeated primary implementation presented as independent;
- a component closure that imports the primary mathematical verifier;
- a non-fresh process or a runtime that differs from the pinned attestation;
- incomplete F or R coordinates and exact pentagon or hexagon mutations;
- equal-address/unequal-byte collisions; and
- any claimed equivalence, set completeness, admission, release, writer, or
  product authority.

Positive controls cover both scalar two-receipt and A1 shared-receipt routes.
They require exact agreement with the existing primary verdicts while keeping
the implementations and evidence paths distinct.

## Science-first audit

- **Correctness:** C6 repeats the full applicable mathematical proposition by
  a different implementation and never substitutes archive integrity for
  category validity.
- **Accuracy:** source receipts, logical transports, route provenance,
  implementation identities, predicate stages, and assurance joins remain
  separately represented.
- **Completeness:** no F/R coordinate or predicate is sampled, truncated, or
  pruned; both route shapes and every required projection are covered.
- **Rigor:** every dependency is content-bound, all unsupported scopes fail
  closed, and operational resource exhaustion is never a mathematical
  verdict.

This design removes no scientific work.  It keeps expensive independent
replay out of proposal throughput while requiring it before released
admission.

## Implementation checkpoint

Steps 1--4 below now pass at process-local candidate scope.  The scalar route
uses two independent mathematical processes, while A1 uses one full braided
process and retains two proposition receipts.  Both bind the unchanged source
subjects, primary receipts and implementations, adapter records, exact
logical N/F/R identities, deterministic matrix transports, runtime-v2, and
independent source closure.  Exact F/R transport differentials, missing or
singular mathematical mutations, equal-address/unequal-byte collisions,
route/adapter substitutions, implementation distinction, and nonserializable
execution controls pass.  No primary solver or equivalence/admission/writer
entrypoint is invoked.

The immutable 37-profile successor registry remains unchanged.  A ten-profile
C6 overlay separately registers runtime-v2, the source-bound profile
RuntimeContract, the mathematical implementation and kernel, exact logical
N/F/R coordinates, dedicated complete NF/NFR matrix transports, and the C6
receipt wrapper.  The resulting 47-profile registry resolves both scalar and
A1 wrappers from exact bytes in a fresh resolver while every C4/C5 and solver
entrypoint is fatal.  The generic receipt profile is neither widened nor used
to disguise the new receipt.  Component/effective-v17 and RuntimeContract-v4
bind the route compiler, selected component, fixed profile registry, and every
selected source byte.  Missing logical or runtime dependencies, wrapper/kernel
substitutions, equal-address unequal-byte collisions, and attempts to request
released authority fail closed.

This checkpoint does not close C6 release.  Step 5 is now complete under the
separate source-bound assurance design: primary claims are fully validated in
their native 37-profile closure, C6 wrappers in their native 47-profile
closure, and their exact shared evidence is joined into a fresh 49-profile
no-algebra composite.  Scalar and A1 routes pass, including cross-route and
authority controls.  The composite is explicitly non-admissible.  Step 6,
native compact N/context profiles, released component/environment authority,
immutable human review, category-canon/current-view integration, and the
guarded writer remain separate downstream gates.

## Ordered implementation

1. expose one-pass staged F/R outcomes from the independent Julia kernel;
2. implement the fresh-process route executor and process-local artifact
   bundle;
3. pass scalar and A1 positive, mutation, collision, and implementation-
   independence controls;
4. add a versioned compact-profile and component/runtime overlay;
5. **complete:** implement the no-algebra assurance composite; and
6. implement the new admission path only after native compact N/context and
   separately bound claim validation, then retain downstream release joins as
   distinct gates.
