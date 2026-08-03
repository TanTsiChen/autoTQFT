# 0035 — LRAT evidence for scalable based-ring canonicalization

**Status:** accepted human scientific-design decision, 2026-07-31;
proposal-v2 contract, source-pinned optional tool installer, Python replay, and
independent Julia replay implemented; selected level-30 two-claim persistence
and fresh Python/Julia/Lrat-Trim replay plus the complete affected regression
gate passed; claim-calibrated `SYM-CAN-I1` integration policy accepted in
[ADR 0036](0036-claim-calibrated-based-ring-canonicalization-integration.md);
successor implementation, rule release, and product activation deferred

**Builds on:**
[ADR 0008](0008-layered-search-tooling-assurance.md),
[ADR 0019](0019-dual-discovery-coordinates-and-symmetry-lineage.md),
[ADR 0023](0023-collision-safe-canonical-scientific-identity.md),
[ADR 0024](0024-claim-calibrated-verification-lanes.md), and
[ADR 0034](0034-exact-primary-artifact-envelopes-and-validator-boundaries.md)

## Context

The symmetry lane must expand beyond low A1 levels without changing the
existing `unit-duality-layout-lexmin@v1` based-ring identity. Exhaustive
relabeling defines the correct finite minimum but is factorial for an
all-self-dual label set. The proposal-v1 SAT route preserved the same finite
domain and introduced two exact UNSAT claims:

1. no admissible relabeling has a strictly smaller tensor vector; and
2. no candidate-realizing relabeling is absent from the explicit minimizer
   list.

Its shared tensor circuit removes the direct encoding's sixth-power clause
construction without any cutoff. DRUP supplied a useful differential oracle,
but the level-30 minimality trace was large and had not been independently
replayed. A scalable product candidate needs explicit propagation hints,
independent implementations, portable tool provenance, and a fail-closed
authority boundary. The evidence format may change; the mathematical
proposition may not.

<!-- scientific-ref: CruzFilipe_Heule_Hunt_Kaufmann_SchneiderKamp_LRAT@arxiv_1612_02353v1 -->
<!-- scientific-ref: Pollitt_Fleury_Biere_CaDiCaL_LRAT@doi_10.4230_LIPIcs_SAT_2023_21 -->

## Decision

### D1 — Mathematical identity and UNSAT propositions are unchanged

Proposal-v2 uses the existing based-ring identity rule, shared-circuit CNF,
explicit primary relabeling, complete minimizer list, canonical payload, and
the same two UNSAT propositions. It introduces no rank, level, coefficient,
time, memory, or search truncation.

### D2 — Proposal-v2 is immutable and does not reinterpret proposal-v1

`based-ring-canonicalization-certificate@proposal-v2` is a new certificate
schema. Proposal-v1 remains a DRUP differential artifact with its original
meaning. No reader may silently treat v1 bytes as v2 or mutate v1 semantics.

### D3 — The logical proof is standard ASCII LRAT, RUP-only

Each v2 statement binds a newline-terminated ASCII LRAT stream with explicit
clause IDs, deletion records, and positive ordered RUP antecedents. Negative
RAT antecedents are outside this profile. Every antecedent before the final
conflict must be unit under the accumulated assignment; an already satisfied
antecedent is rejected rather than treated as a no-op. The final physical
record must be the non-deletion addition of the empty clause.

Deterministic gzip may wrap a proof for storage or transport. Compression is
not part of the logical certificate: the uncompressed ASCII bytes have their
own digest and counts and are what every checker replays.

### D4 — Proof producers are replaceable and untrusted

The default producer is source-pinned CaDiCaL invoked through its public
file interface on the exact DIMACS artifact. The CLI must read the DIMACS
header so original clause IDs are reserved before learned IDs are emitted.
The private PySAT LRAT attachment path is forbidden for product evidence: the
audited route loaded clauses through the incremental API without reserving the
complete original ID range and produced a trace rejected by an external LRAT
checker.

Another producer may replace CaDiCaL if it emits a trace accepted by the same
logical contract. A source tag, commit, binary digest, internal proof check,
or UNSAT return code is provenance or defense-in-depth only.

If the exact input CNF already contains an original empty clause, CaDiCaL may
correctly return UNSAT with an empty output file. An empty file is never
accepted as evidence. The untrusted adapter instead materializes one explicit
LRAT empty-clause addition whose sole antecedent is that exact original empty
clause ID; all three replay routes check the resulting logical line normally.

The default provenance pins are:

- CaDiCaL `rel-1.9.5`, commit
  `146207318796f094dcded87349a64f0c6927309e`; and
- Lrat-Trim `rel-0.2.0`, commit
  `80f22c57fb2d74cb72210f5b334a1ffe2160a628`.

Third-party source and binaries remain in ignored machine-local storage and
are never vendored.

### D5 — Admission requires assurance level 3

Python and Julia independently reconstruct the source-bound canonical payload,
all mappings, both complete CNFs in exact clause order, and both LRAT traces.
Their LRAT parsers and ordered-RUP implementations are independent. The
source-pinned Lrat-Trim executable supplies a third development reference
replay. Neither one language nor the reference executable alone meets the
profile.

The proof producer is outside the trust base. The two autoTQFT replayers and
the exact certificate/CNF binding are the scientific evidence path. The
reference replay is required before this profile can be admitted, but is not
sole authority.

### D6 — Stronger and older routes remain differential oracles

The direct complete SAT encoding, exhaustive canonicalizer, proposal-v1 DRUP
route, naive DRUP checker, and watched DRUP checker remain available for
differential testing. Their continued existence does not let product intake
bypass v2 admission, and v2 does not weaken their propositions.

### D7 — Resource outcomes are non-verdicts

There is no rank or level threshold in the evidence contract. Any input for
which both exact v2 claims are generated and admitted may use the route.
Missing software, generation failure, checker failure, insufficient time or
memory, interruption, or unavailable evidence yields `UNRESOLVED` or
`RESOURCE_LIMIT`. It never proves identity, non-identity, minimality,
non-minimality, completeness, or incompleteness by itself.

The 8 GB theory-side pressure run remains an algorithm/lifetime diagnostic,
not an acceptance budget. Final external-union validation may deliberately
use substantially larger memory. No time-for-space rewrite is required merely
to satisfy the diagnostic.

### D8 — Based-ring identity does not merge categorical refinements

A v2 result may establish equality at the based-ring layer only. Equal fusion
tensors do not merge fusion categories, braided categories, or their `F/R`,
pivotal, balanced, ribbon, modular, or compatible-unitary children. Those
layers retain their own exact equivalence rules and evidence.

### D9 — Lean remains the highest assurance lane, not the first-production gate

A later Lean LRAT/CNF bridge can elevate this result to level 4. Stage-I first
production may proceed at strict level 3 after every gate below closes; lack of
a new Lean theorem is not permission to lower level 3 and is not itself a
scientific refutation.

### D10 — Product authority has a separate final gate

The production canonicalizer remains exhaustive until all of the following
are complete:

1. both level-30 claims are durably persisted as logical ASCII LRAT;
2. Python and Julia independently reconstruct and replay both claims;
3. the source-pinned reference checker accepts the same logical proofs;
4. A1 levels 1--14, all released 115 rings, noncommutative, reordered-unit,
   dual-pair, rank-one, large-coefficient, malformed-proof, and mutation
   controls pass;
5. full affected repository regressions pass; and
6. a separate integration audit verifies identity-layer boundaries, failure
   semantics, artifact persistence, writer behavior, and the absence of a
   hidden fallback or cutoff.

Only a later explicit rule release may then wire v2 into a product entrypoint.
The certificate's own `product_authority=false` cannot self-promote.

## Science-first audit

This decision preserves correctness because the complete finite proposition
and exact canonical payload are unchanged and every positive mapping is
checked directly. It improves rigor by replacing implicit global propagation
search in the scalable path with explicit independently replayed antecedents.
It preserves completeness because no relabeling, coefficient, rank, or level
is clipped and the second UNSAT claim proves the complete minimizer set. It
preserves accuracy by binding exact CNF bytes/order and full source/payload
content. Performance motivates the evidence representation but cannot alter
any of these requirements.

## Consequences

Proposal-v2 can now be exercised and scaled without changing product identity
semantics. Its larger proofs may be stored compressed, while checking remains
defined on one logical ASCII stream. The selected level-30 bundle has passed
durable fresh-process E3 replay. ADR 0036 now fixes the separate
claim-calibrated integration policy, but its successor interface has not yet
been implemented or released. The evidence route is therefore still a tested
proposal, not a production replacement.
