# Solver-route quantifier and materialization audit — 2026-08-01

## Status and scope

This report classifies the current theory-side scientific solver and
constructor routes under ADR 0039.  It distinguishes the proposition requested
from the physical behavior of the current implementation: what is materialized
in memory, what is persisted, and what certificate is later checked.  Test-only
fault injectors and ordinary deterministic verifiers are not counted as solver
routes.

This is an adapter inventory, not a release.  It changes no result, route,
database, solver, verifier, equivalence rule, or writer authority.  The four
solver query kinds below are logical quantifiers, not performance modes.

**Authority correction (2026-08-05):** the later phrase “existing independent
C4 replay” is historical and superseded. The callable C4 validator binds
manifest/envelope/witness hashes but does not replay witness content; no
current EMPTY candidate has NOCAT product authority, and harvest remains
disabled pending content replay and remint.

**D5 execution correction (2026-08-08):** the amended human decision makes a
complete archive-atomic normal-return batch the common floor and treats a
no-root interruption as `NONTERMINAL`. Streaming or smaller atomic batches are
conditionally mandatory only where exact rerun cannot mechanically reproduce
complete outputs; they remain optional recovery enhancements for deterministic
exactly replayable routes. The route observations below remain valid, but any
phrase “arbitrary-interruption D5 closure” names the stronger acknowledged-
prefix proposition rather than a universal production requirement. C8 remains
separate.

## Classification rules

- `find_one_presentation` asks only for one existence witness from a closed
  coordinate problem.
- `complete_partial_presentation` accepts explicitly partial exact coordinates
  and may propose completions without claiming that it found every completion.
- `enumerate_declared_finite_solution_domain` requests every solution in one
  fully declared finite domain plus a separately checked coverage candidate.
- `propose_empty_domain_certificate` requests an exact proof candidate that one
  fully declared finite domain is empty.
- A supplied complete presentation bypasses the solver and enters the
  single-object verifier.
- Exact completeness, emptiness, identity, and quotient checks are
  set/equivalence-certifier work even when they reuse the solver's ideal or
  character-system builders.

The same executable can currently contain several rows of this table.  That is
the coupling to remove; it is not permission to coerce those rows into one
query.

## Production and release-relevant routes

| Current surface | Current logical work | ADR 0039 classification | Materialization today | Persistence today | Defect or adapter obligation |
|---|---|---|---|---|---|
| `prototype/fusion_rings.py` and the released L0 campaign | enumerate every based ring for one declared rank and multiplicity upper bound, then exact-check and isomorphism-deduplicate | `enumerate_declared_finite_solution_domain`; released manifest replay is the separate coverage/quotient certificate | all surviving rings are collected in memory | the release path persists every selected ring and the set manifest | preserve unchanged; emit a proposal bundle before exact identity/quotient admission, and keep rank/multiplicity bounds typed as the finite proposition rather than permanent capability limits |
| `prototype/jl/src/Solve.jl::solve_pentagon` | solve the declared main gauge slice of the complete pentagon system | either `find_one_presentation`, `complete_partial_presentation`, or the proposal phase of finite enumeration, depending on its caller | returns a `PentagonSolved` vector containing every table extracted by that invocation | no persistence at the library boundary | callers must declare the query; every returned complete table needs one bundle origin even when the caller stops after the first positive; `PentagonEmptyCandidate` remains only a proof candidate |
| `Solve.enumerate_full_ideal_child_atlas` | enumerate the complete determinant-open child-chart atlas with origin and coverage evidence | `enumerate_declared_finite_solution_domain` when global coverage is requested; it may be used as a proposal fallback by a find-one caller but retains no completeness authority there | returns all extracted tables and exact leaf origins | atlas witnesses are durable in the census runner; candidate first-positive and NOCAT adapters now archive every returned presentation before checking the first | preserve the full ideal and all leaf evidence; the remaining gap is the general ordinary-runner boundary plus interruption-safe streaming from the solver itself |
| `Solve.solve_hexagon` | solve the complete hexagon ideal for one fixed exact F presentation | `complete_partial_presentation` for a partially specified braided object, or proposal phase of `enumerate_declared_finite_solution_domain` for a braiding census | returns the complete extracted R-table vector when zero-dimensional, an empty vector for a solver-side contradiction, or a nonterminal value | caller-dependent | persist every returned complete F/R presentation; an empty vector has no emptiness authority until `hexagon_completeness` or another released proof checker accepts the complete ideal claim |
| `Solve.hexagon_completeness` | compare all extracted R tables with an independently replayed exact point-count or empty-system witness for one fixed F | set certifier for `declared_solution_family` or `declared_empty_locus` | does not propose new R tables; rebuilds/checks the complete system | witness is persisted by census callers | keep separate from `solve_hexagon`; its receipt binds the frozen R family and cannot be inferred from solver return shape |
| `prototype/jl/ring_runner.jl`, ordinary N-only fixed-ring path | solve all F proposals, exact-check each, establish coverage, quotient valid F presentations, solve/check all R for every valid F, establish per-parent and global joint completeness | a composition of `enumerate_declared_finite_solution_domain`, single-object verification, C8 coverage, and C7/C8 quotient receipts | all F and R solution vectors are materialized; joint pairs stay in memory until quotient; the current strict-completeness flags govern final acceptance more than execution, so the set/quotient work also runs in the ordinary default N-only path | every emitted F/R spec and census evidence is written under the run output; later debug ingest retains verified raw presentations | no proposal loss, but responsibilities are fused and raw presentations are not product-unique categories; preserve this as the census lane and add a distinct request/bundle plus per-presentation lane whose C7/C8 work is scheduled only by the selected identity or set claim |
| `ring_runner.jl`, supplied complete F/R | check supplied coordinates and derive the requested classifier profile | no solver; `one_closed_presentation` verifier | supplied presentation only | current result/spec path | bypass the solver contract and reject missing-coordinate completion at this entrypoint |
| `ring_runner.jl`, supplied complete F with missing R | solve/check all R children and, in census mode, certify the solution family | `complete_partial_presentation` followed, only when requested, by a set certificate | all R tables are returned and emitted | every current child spec is written | separate the first proposal bundle from optional braiding completeness and quotient receipts |
| `ring_runner.jl`, NOCAT audit | seek one F counterexample to the NOCAT proposition; on a solver-side empty candidate, attempt a separately replayed global emptiness certificate and possibly a full-atlas fallback | two requests that must not be conflated: `find_one_presentation` for refutation, then `propose_empty_domain_certificate` only after the first request has no witness and the declared proof route is selected | `solve_pentagon` or the full atlas can return multiple tables before the runner verifies the first positive | candidate adapter archives the complete returned batch in an append-only attempt before the first check; the empty-locus candidate has no verdict authority | normal-return loss defect closed at candidate scope; retain the current counterexample/EMPTY differential and add solver streaming before claiming arbitrary-interruption D5 closure |
| `prototype/first_positive.py` plus `prototype/jl/first_positive_runner.jl`, N-only input | expose the first exact-verifier-positive F or F/R presentation; use the full atlas only as a fallback | `find_one_presentation` | `solve_pentagon`, full-atlas fallback, and each invoked `solve_hexagon` materialize vectors before sequential inspection | candidate adapter preserves the selected positive and content-addresses every complete member of each returned batch as `NOT_YET_VERIFIED` | normal-return loss defect closed at candidate scope; do not generate R for later F parents after the true early stop, and add solver streaming before claiming arbitrary-interruption D5 closure |
| first-positive, supplied complete F and missing R | complete one explicitly partial exact braided presentation and expose the first verified completion | `complete_partial_presentation` | `solve_hexagon` returns the current entire R vector before inspection | candidate adapter retains every returned F/R completion and separately copies the selected positive | keep the positive nonblocking on sibling verification; release and general archive activation remain deferred |
| first-positive, claimed complete presentation | byte-preserving local validation | no solver; `one_closed_presentation` verifier | one supplied object | supplied bytes and one result | preserve as the clean model for a closed verifier entrypoint; no proposal bundle is needed |
| `Solve.solve_refinement_character_system` and `prototype/scalar_refinement_artifact.py` | solve a complete finite pivotal or balancing character system using Smith form, enumerate every exact point, and replay the whole list | proposal phase of `enumerate_declared_finite_solution_domain`, followed by a set certificate | every point is collected in one vector; positive-dimensional or addressability failures stay nonterminal | the refinement artifact retains all selected children, orbit lineages, and completeness evidence | preserve the complete character problem; future streaming or chunking may change storage topology only if exact item accounting and the same set proof remain intact |
| `prototype/symmetry_a1_s1.py` and its governed campaign | deterministically construct the unique exact N/F/R presentation for each selected A1 level, independently reconstruct it, and close the finite parameter manifest | per member: `complete_partial_presentation` by an exact constructor with no verdict; manifest: `enumerate_declared_finite_solution_domain` plus independent family-cover replay | one complete presentation per level; campaign iterates every declared member; the independent Julia replay now consumes one loaded closed-object ladder and retains fusion, braided, and classifier results without repeating lower scalar predicates | every member, replay, origin, and family manifest is durable | wrap each primary member in the common untrusted proposal contract and keep the finite-family receipt separate without weakening the released family quantifier; unchanged-result replay remains required before activation |
| `prototype/discover.py` | orchestrate L0 enumeration, all categorifications, and all braidings before recording discoveries | orchestration, not a solver; currently it unconditionally selects census APIs | receives full L0, F, and R lists | legacy in-memory result only | replace unconditional census coupling with explicit claim-calibrated requests; discovery may use find/partial routes, while a selected finite-window census still invokes the complete set lanes |

## Compatibility and diagnostic solver routes

The following routes remain valuable differential oracles but are not product
entrypoints:

| Surface | Classification | Required treatment |
|---|---|---|
| `prototype/categorify.py` | untrusted `complete_partial_presentation`; `sympy.solve` may under-enumerate | retain every returned verified witness as a proposal, retain `UNRESOLVED` on misses, and never use its count for completeness |
| `prototype/completeness.py` | legacy combined finite enumerator and set certifier | preserve as an E2/E3 differential oracle; do not promote its result unless its explicitly listed count, stratum-cover, and quotient gaps all close |
| `prototype/braid.py` | untrusted `complete_partial_presentation`; not a completeness oracle | retain all returned verified R proposals; only the exact noncommutative obstruction can support its scoped negative |
| `prototype/braid_completeness.py` | legacy combined finite R enumerator and set certifier | preserve as a differential oracle; bind its exact distinct-count gate separately from each one-object hexagon receipt |
| `prototype/jl/solver_validate.jl`, `spec_v3_e2e_driver.jl`, `witness_roundtrip.jl`, `hexagon_driver.jl`, and `s2_certify.jl` | development, replay, or certificate drivers around the same exact APIs | keep out of product routing; when used as assurance evidence, identify the exact request, implementation, subject, and whether the output is proposal or certificate receipt |

The based-ring SAT/LRAT canonicalization lane is not a topological-coordinate
solver.  It belongs to exact identity/equivalence certification (C7).  The
compatible-metric, pivotal, balanced, and local primary-artifact validators are
also not solver routes unless a future endpoint actually selects missing
coordinates.  A method name containing “solve” is not the boundary; selecting
unknown coordinates is.

## Cross-route findings

### 1. Query semantics currently live in callers, not solver results

`solve_pentagon` and `solve_hexagon` return the same physical list whether the
caller wants one witness or an exhaustive family.  This is mathematically
sound, but the caller currently adds or discards quantifier semantics
implicitly.  The ADR 0039 request must therefore be minted before invocation,
and its exact query identity must flow into every proposal and certificate
receipt.

### 2. A returned vector is already materialized scientific information

When an exact API returns a vector of complete tables, stopping after its first
verified member is not a true streaming early stop.  The computation already
selected all coordinates in that vector.  Every member must be durably
accounted even if validation of the first positive unblocks the caller.

By contrast, after one braided positive is found, not invoking `solve_hexagon`
for later F parents is a true early stop: those R presentations were never
materialized.  No fictitious sibling count is required.

### 3. Emission and verification must be separate passes over a returned batch

Before the candidate adapters, first-positive and NOCAT serialized a table
immediately before checking it and returned inside the loop.  The implemented
normal-return adapter order is:

1. freeze the returned batch and its solver/proof context;
2. serialize or content-address every complete presentation exactly once;
3. emit one lossless proposal bundle with every materialization origin;
4. check proposals in the claim-selected order; and
5. return the first scoped positive receipt without waiting for optional
   sibling verification.

This adds durable scientific output, not periodic computation logging.  One
manifest per returned batch is sufficient; no per-equation or high-frequency
checkpoint write is introduced.

### 4. Ordinary census persistence is lossless but not yet category-unique

The ordinary runner does the opposite of first-positive: it persists all raw
presentations, but the debug KB can retain several presentations of one
category.  The new proposal archive should preserve that information, while
exact category-canon identity is minted only after C7/C8 quotient evidence.

### 5. Empty-system and positive-family requests must split

NOCAT still composes witness search and global empty certification inside one
runner, but new attempts freeze them as distinct requests.  The
`find_one_presentation` tracker completes before the
`propose_empty_domain_certificate` tracker is invoked.  An accepted legacy C4
proof is retained in the latter bundle only as an untrusted `empty_locus`
candidate; the existing independent C4 replay remains the `EMPTY` authority.

## Adapter order

1. Add lossless batch accounting to first-positive and NOCAT.  This is closed
   for normally returned batches at candidate-adapter scope; solver-level
   streaming/materialization callbacks remain required for arbitrary process
   interruption between in-memory return and durable commit.
2. Make the ordinary fixed-ring runner emit the same proposal-bundle shape
   without changing its existing complete census result, so both loss and
   no-loss paths share one boundary.  A distinct candidate scalar adapter now
   emits that shape for N-to-F and proved-F-to-R normal-return batches; the
   legacy census runner is intentionally unchanged and general rewiring remains
   open.
3. Expose closed one-object checker entrypoints separately from the existing
   F/R coverage, global quotient, and empty-locus certifiers.  The candidate
   receipt builders and adversarial role/scope controls are split.  Scalar
   fusion, braided, and classification consumers now execute only their
   requested rung prefix from one parse; the matrix braided wrapper also uses
   one parse.  The scalar F/R identity kernels and pair-equivalence kernel use
   process-local proof-state bindings rather than rerunning their local
   ladders.  Typed parent-receipt wiring now covers one-object verification,
   dependent R children, scalar F and R coverage/emptiness, scalar F and joint
   F/R quotienting, and receipt-only terminal accounting.  Matrix-family
   set/equivalence profiles remain open.
4. Introduce one content-bound validation session so each unique proposition
   is evaluated once per exact implementation, while required independent
   receipts and fresh-process release replay remain separate.  The source
   adapter and cheap-before-replay state/assembly boundary are implemented;
   exact RuntimeContract remint plus structural and real A1 differentials are
   still required before this item closes.
5. Wrap each symmetry constructor member in the same proposal contract and
   retain the existing independent reconstruction and finite-family receipt.
   The candidate A1 level adapter and rank-one category adapter now share the
   same request/bundle interface and retain their exact producer outputs; this
   does not replace the existing independent reconstruction or finite-family
   receipt.
6. Keep legacy Python proposers and completeness modules as differential
   oracles until a separately reviewed migration either adapts or retires each
   product-ineligible route.

The representative candidate vertical now preserves the standalone exact
verdict while reducing the tested parent-plus-R-child path from two C4 plans to
one, and the A1 level-1 constructor enters the same no-authority proposal
boundary before ordinary verification.  Frozen legacy-route differentials,
RuntimeContract remint, and a separate human immutable-activation review still
precede any rewiring.  The current old-architecture long baseline remains
evidence for replay multiplicity; it is not a release gate for these candidate
adapters.
