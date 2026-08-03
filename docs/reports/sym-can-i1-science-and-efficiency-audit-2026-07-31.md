# SYM-CAN-I1 science and efficiency audit — 2026-07-31

## Outcome

The original integration direction passed its exact-evidence audit but did not
pass unchanged as an authority architecture.  Human review accepted the
amended policy recorded by [ADR 0036](../decisions/0036-claim-calibrated-based-ring-canonicalization-integration.md).
The amendment retains all complete-minimizer evidence while separating the
lower based-ring subject from the stronger coordinate pullback and materialized
`Aut(N)` action required only by later equivalence consumers.

No product entrypoint, released identity, writer, admission rule, or current
database changed as a consequence of this review.

## Search and validation efficiency

The existing Python canonicalizer constructs one full non-unit tensor vector
for every duality-compatible relabeling.  At the selected rank-31 all-self-dual
A1 point the relabeling domain has `30!` members, so the exhaustive method is an
exact differential oracle but not a feasible high-level construction path.
The admitted-certificate design changes that instance from a factorial sweep to
a finite SAT proposition with independently replayed exact UNSAT evidence.

The same complete minimizer set also determines the full canonical
fusion-rule automorphism group.  Reusing it avoids the second independent
factorial search currently performed by the Julia F/R context.  Replaying a
large immutable certificate once and retaining a validator-bound admission is
likewise strictly preferable to rereading it in every N/F/R/refinement
consumer; no scientific proposition is lost by exact reuse.

Three residuals remain explicit:

1. the selected level-30 lex proof is more than 17 GB and one fresh Python
   replay took about 1950 seconds, so certification belongs at promotion or
   equivalence admission rather than unconditionally inside transient proposal
   generation;
2. proposal-v2 explicitly lists every minimizer and therefore has output at
   least proportional to `|Aut(N)|`; and
3. level-30 complete F/R coordinate representation and materialization remain
   a separate downstream question.

None is a scientific cutoff.  They are algorithm and representation residuals.

## Science-first audit

The following boundaries passed:

- N validity remains a complete independent exact proposition;
- canonicalization cannot make an invalid N into a based ring;
- minimality and complete minimizers have no rank, level, coefficient, time,
  memory, or proof-size truncation;
- resource and implementation outcomes remain non-verdicts;
- exact source coordinates, logical N, explicit and derived duality, payload,
  proof, and validator identities remain bound;
- a solver's primary model cannot control downstream coordinates or object
  identity; and
- based-ring equality grants no categorical-refinement identity.

The original architecture nevertheless coupled full materialized `Aut(N)` and
the legacy coordinate pullback to every N-level subject.  Those are stronger
F/R-equivalence obligations, not prerequisites for a lower based-ring subject.
The accepted amendment therefore uses three records: N-validity admission,
canonical-identity admission, and a separately consumable equivalence context.
One evidence bundle may derive all three without repeated work.

The original blanket ban on algorithm selection was also narrowed.  A
route-specific claim still cannot fall back, but a route-agnostic request may
transparently use any eligible exact method if it records all attempts and the
actual successful route.  This is a lossless algorithm choice, not a
scientific threshold.

Finally, untrusted SAT, fingerprint, heuristic, or AI output may schedule work
but cannot drop or merge candidates.  Exact canonical admission remains
mandatory before subject promotion, and the complete equivalence context
remains mandatory before any downstream quotient that uses it.

## Implementation disposition

ADR 0036 authorizes only a proposal implementation.  The focused Python/Julia
suite now shows, at proposal level:

1. positive matching N validity and canonical identity mint the unchanged
   based-ring subject, while negative or mismatched inputs mint none;
2. N-only subject resolution does not depend on equivalence-context success;
3. F/R consumers cannot run a claimed complete quotient without the matching
   full context;
4. exhaustive and admitted-certificate methods return the same normalized
   identity and, where requested, context;
5. required-route, any-exact-route, and differential modes retain their exact
   attempt and disagreement semantics; and
6. all current product entrypoints remain unchanged until a later human rule
   release.

The F/R differential is isolated in
`prototype/jl/src/BasedRingCanonicalSpineAdapter.jl`; the core `Spine.jl` file
has no implementation change.  Exact Z3 controls agree on the legacy primary,
complete automorphism action, current F and joint F/R signatures, and their
canonical-lattice-v2 counterparts.

This does not admit a scientific claim.  Proposal envelope validation checks
shape, content identity, and internal algebraic consistency; it does not
replace fresh method replay or an immutable released validator-component
binding.

The separate large-witness proposal qualification now passes from only the
persisted level-30 rank-31 package.  Solver-disabled Python and independently
implemented Julia both replayed the complete minimality and
minimizer-completeness LRAT streams and agreed exactly on the unchanged
canonical payload, legacy primary, and complete order-two `Aut(N)` action.
Python also reconstructed positive independent N validity, the canonical
admission, the stronger context, and the unchanged N-level subject without
consuming that context.  This is evidence that the proposal layers compose at
the selected scaling endpoint; it is not a component-bound admission.

The release pre-audit additionally found that the proposal route executor's
catch-all `ValueError` classification is too broad for release: only a typed
completed evidence-validator rejection may become `EVIDENCE_REJECTED`, while
implementation and unclassified failures must remain `UNRESOLVED`.  The
released package locator, component/admission writer, typed failure boundary,
final component-bound replay, migration, and product switch therefore remain
explicit gates.
