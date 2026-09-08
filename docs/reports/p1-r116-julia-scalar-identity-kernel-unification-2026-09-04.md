# P1-R116 Julia scalar identity kernel unification

Date: 2026-09-04

## Outcome

P1-R116 makes `prototype/jl/src/ScalarIdentity.jl` the sole Julia source
owner of the current scalar identity mathematics: canonical based-ring layout
and identity, canonical coordinate pullback, saturated F and joint F/R
character-lattice signatures, and registered SP2 envelope minting.

The exact candidate is
`b201018bd852871c9702f49f690476a3b760cbfc`. The cut removes 444 physical
source lines without adding a file, schema, framework, or identity format.
`prototype/jl/src/Spine.jl` falls from 1,025 to 581 lines. Its retained code
owns different compatibility propositions: legacy short IDs, legacy
multi-member orbit grouping, catalogue routing, evidence-validity folding,
and the fail-closed NOCAT boundary. Small same-signature entry points remain
only for current claim-scoped consumers and delegate to `ScalarIdentity`.

The lifecycle inventory remains 62 `live-core` and 625 `claim-scoped`
executables: 687 sources and 284,892 physical source lines. This is a useful
contraction but remains well above the P1-R exit ceilings of 300 executable
sources and 120,000 lines.

## Selected boundary

Before the cut, both Julia files implemented the current canonical based-ring,
saturated lattice, canonical pullback, Aut(N)-by-gauge signature, and SP2
mint. The live rapid path used `ScalarIdentity`, while C4, Atlas, C7,
causal-survivor, refinement, and compatibility paths reached the duplicate
implementation through `Spine`.

After the cut:

- `ScalarIdentity` contains the only Julia definitions of the current
  canonical based-ring layout, canonical saturated lattice signature, F and
  joint F/R signature, and SP2 mint;
- `Spine` imports that owner and preserves its current caller signatures for
  based-ring layout, identity mint, context, coordinate pullback, and current
  F/R identity;
- refinement and its exact mutation control use the live compact support-key
  lattice representation directly rather than retaining a second signature
  shape adapter; and
- the theory boundary registry binds the current canonicalization and
  saturated-lattice/SP2 source tokens to `ScalarIdentity`, while keeping the
  short 64-bit/96-bit digest and legacy orbit tokens bound to `Spine`.

The retained `Spine._signature`, legacy F/joint orbit signatures, `SP-` short
ID construction, multi-member union, and evidence reader are deliberately not
relabelled as current SP2 mathematics. They remain isolated compatibility
behavior and grant no category admission or product authority.

## Non-weakening evidence

At the preregistered pre-cut source, the exact Spine v2, live ScalarIdentity,
causal-survivor, scalar-refinement, and six-family complete finite-symmetry
controls passed. The 49,397-byte baseline transcript has SHA-256
`530b887642cc7f1fff64c343ed55e42b40ed7c36fa451bf82fda93ace2632b87`.

After the source cut, a broader focused run passed all of the following:

- Spine v2 and live ScalarIdentity exact identity controls;
- based-ring canonical SAT and independent integration controls;
- C4, `kb_identity_v2`, causal-survivor, and scalar-refinement controls;
- Atlas F, Atlas R, refinement-subject, and independent C7 controls;
- the six-family complete finite-symmetry path; and
- the solver/checker/guarded-ingest/legacy-spine exact-root E2E.

That 719,842-byte transcript has SHA-256
`d4d15441e1bf7345337ebb0ad14b12daf61b6718ec84d884be1ea1c810767504`.
It retains exact rank-one, Z2, Z3, Ising, nontrivial support/gauge mutation,
Rep(A4), complete N/F/R, qualified-verifier, SP2, retention, and negative
controls. Expected negative predicates remain negative; every enclosing test
exits successfully.

The first clean-copy gate attempt stopped before mathematical replay because
the nested safe-copy location caused a machine-local relative depot binding to
resolve incorrectly. No result was published and no partial gate state was
reused. After explicit environment binding, the next gate exposed the stale
theory-boundary source token still naming `Spine`; the registry was corrected
to the actual current owner and its focused mutation tests passed. The gate
was then restarted from its first suite at the new exact commit.

The final complete clean-safe-copy development gate passed in 215.42 seconds
with 2,905,751,552 bytes maximum RSS and zero swaps. Its 233,360-byte
transcript has SHA-256
`81aabaf33ac2040d37d535257c574c5cc300aae6656ba57bacc0fffc8f2f1e9a`.
It covered all 37 ordinary G0/G1 entries, lifecycle and boundary policy,
complete finite-symmetry construction and retention, matrix equivalence,
R6_026, Ising, and the fixed Julia/Singular kernels.

## Scientific boundary and next work

This cut changes no exact N/F/R datum, verifier predicate, coordinate domain,
canonical lattice, identity envelope, retained result, or authority. It
establishes no novelty, family exhaustion, migration, release, writer,
product, campaign, or resume authority. The old short IDs remain unsuitable
for successor product identity until the separate ADR 0023 migration boundary
is implemented and reviewed.

P1-A remains the primary scientific-development lane. Its next decision is
still to freeze a higher-information, LLM-compatible symmetry proposal
question with a matched deterministic floor and small budget, rather than run
an arbitrary known-family parameter campaign. P1-R continues between bounded
science nodes. The next contraction must select another whole consumer or
artifact cluster; this completed identity cutover is not a reason to wrap or
rewrite unrelated scientific code.
