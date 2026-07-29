# 0026 — Same-child UMTC profile join

**Status:** accepted scientific-design decision, 2026-07-28; proposal profile
registry and claim-record same-child/polarity enforcement implemented;
released checker artifacts, migration, and product release remain deferred

**Builds on:**
[ADR 0017](0017-categorical-profile-separation-and-restart-semantics.md),
[ADR 0022](0022-exact-categorical-refinement-child-contract.md),
[ADR 0023](0023-collision-safe-canonical-scientific-identity.md),
[ADR 0024](0024-claim-calibrated-verification-lanes.md), and
[ADR 0025](0025-open-world-faceted-modular-category-atlas.md)

**Evidence review:**
[Modular-category classification semantics and authority audit](../reports/modular-category-classification-semantics-authority-audit-2026-07-28.md)

## Context

The planning profile DAG currently contains sibling profiles
`modular_category` and `compatible_unitary_ribbon_category`, both descending
from `ribbon_fusion_category`. It has no node expressing their conjunction.

A conjunction based only on a shared fusion or braided parent would be
incorrect. One parent may have multiple ribbon-refinement children, and a
positive parent unitarizability witness cannot be copied to all of them. A
modularity proof concerning one child and a compatible-unitarity proof
concerning another child therefore cannot establish a unitary modular tensor
category. Historical pseudo-unitarity and external `UMTC` labels also do not
supply the missing compatible positive dagger structure.

The join must be strict enough to prevent those promotions without requiring
byte-identical presentations of two objects that have already been proved
ribbon equivalent under the released identity convention.

## Decision

### D1 — Add one universal conjunction profile

The successor profile registry will contain:

```text
unitary_modular_tensor_category
  parents:
    - modular_category
    - compatible_unitary_ribbon_category
  join_subject:
    same_exact_ribbon_child
```

`UMTC` may be used as a display alias only for this released profile. It is not
a construction class, a WZW-specific class, a pseudo-unitarity label, or a
legacy-string interpretation.

### D2 — Both conjuncts bind the same canonical ribbon-child subject

The join references one canonical ribbon-child identity under the released
ribbon-equivalence and identity domains. Its two parent claims may originate
from different exact presentations or evidence artifacts only after exact
ribbon equivalence resolves those presentations to that same child identity.
Byte equality is neither required nor sufficient.

Sharing a based ring, fusion parent, braided parent, modular fingerprint,
external record, or source family does not meet the subject-equality
obligation. An exact equivalence at a weaker level also does not establish the
ribbon-child identity needed by this join.

### D3 — Positive admission is a conjunction of current exact claims

`unitary_modular_tensor_category` is `PROVED` for a child only when:

1. a current released `modular_category` claim proves exact braiding
   nondegeneracy and every profile-required modular identity for that child;
2. a current released `compatible_unitary_ribbon_category` claim proves
   child-compatible unitarity for the same child;
3. both parent claims and the child identity are content-bound to their exact
   rulesets, profiles, conventions, inputs, and evidence; and
4. the join and both parent claims pass the required fresh replay.

The compatible-unitarity claim may use either a complete atomic positive
dagger/metric, standard-duality, and ribbon-child witness, or a released
theorem-application certificate that identifies the compatible child by exact
coordinates. Existence of some compatible child is insufficient when the
certificate does not identify the joined child.

### D4 — Pseudo-unitarity and parent unitarizability are not substitutes

None of the following can establish the join:

- `pseudo_unitary=true` or `MTC_pseudounitary`;
- unitarizability of the fusion or braided parent without child identity;
- unitary-looking matrices in an arbitrary presentation gauge;
- matching `S`, `T`, twists, dimensions, or other fingerprints;
- an external `UMTC` or family label; or
- failure to find, or rejection of, one candidate compatible-unitarity
  witness.

Any theorem-backed implication from a proved unitary child to an intrinsic
pseudo-unitarity predicate is recorded separately under the predicate
semantics selected by MC-3. It is not an alternative admission route.

### D5 — Outcomes preserve every proved lower profile

If either conjunct is exactly refuted for the joined child, the conjunction is
refuted for that child while the other proved conjunct remains intact. A
rejected supplied metric, failed optimization, bounded witness search, timeout,
or missing implementation does not refute compatible-unitarity existence and
therefore leaves that branch nonterminal.

If neither conjunct is refuted but at least one is unresolved or not evaluated,
the UMTC profile is not proved. The implementation must preserve the
difference between `UNRESOLVED`, `NOT_EVALUATED`, and operational failure; it
may not collapse them into a mathematical negative.

### D6 — Object existence and coverage completeness remain separate

One-object UMTC admission closes only the two profile branches and identity
join for that exact child. It does not require enumeration of unrelated
ribbon children, a finite-window census, or product genesis.

A finite UMTC census must prove that every compatible-unitary modular child in
its declared domain was generated and quotient-resolved. It may do so through
complete child enumeration or through a theorem-backed direct construction
whose hypotheses and exhaustiveness cover the complete declared domain. This
does not waive the broader all-refinement coverage independently required by
an atlas or product claim that explicitly includes it.

### D7 — The join has adversarial cross-child controls

Before release, tests must include:

1. a positive exact UMTC child whose two parent claims join successfully;
2. two valid claims attached to distinct ribbon children of the same lower
   parent, whose attempted join is rejected;
3. a parent-unitarity or pseudo-unitarity claim with no child-compatible
   witness, whose attempted join is rejected;
4. an exact ribbon-equivalence resolution between different presentations of
   the same child, whose join succeeds only after identity resolution;
5. a legacy or external `UMTC` label with no current parent claims, whose join
   is rejected; and
6. unresolved compatible-unitarity evidence that preserves a proved modular
   child without promoting or erasing it.

## Consequences

- The current sibling profile nodes remain scientifically meaningful; the new
  node is a genuine two-parent join rather than a rename of either sibling.
- Current historical `UMTC` rows remain
  `LEGACY_UMTC_CLAIM_REQUIRES_REVERIFICATION` until both exact parent claims and
  the same-child join are regenerated.
- Acceptance alone did not modify the historical planning registry. After the
  MC-3 vocabulary freeze, the separately versioned successor proposal registry
  added this join without changing historical rulesets.
- The successor proposal registry and claim-record mechanism now implement the
  join. A positive assertion requires the complete registered parent set and
  proves every parent true. A negative assertion requires a nonempty subset of
  registered parents, proves every supplied parent false, and checks every one
  against the same exact child. This permits either exact refuted conjunct (or
  both) to prove the conjunction false without treating a true, missing, or
  unresolved branch as a refutation. These caller-supplied proposal callbacks
  have no admission or product authority.
- No current object acquires a UMTC claim through this ADR, and no product or
  migration authority is activated.
