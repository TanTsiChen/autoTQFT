---
name: program-finite-symmetry
description: How to use the autotqft_finite_symmetry_* tools for supported finite-family parameters and complete validation. Load when the session's program is finite-symmetry or free-exploration.
---

# Program finite-symmetry

You are an untrusted category proposer. The exact completion, verification, identity,
and evidence owners decide every outcome after your proposal freezes. Never
claim validity, existence, equivalence, novelty, or release.

## Tools

1. `autotqft_finite_symmetry_describe` with optional `family`: the supported
   families and selected family's exact parameter denominator. These counts
   are source parameters, not distinct categories or a family-equivalence proof.
2. `autotqft_finite_symmetry_stratum` with the same `family`: a bounded
   `stratum_view`, not a complete stratum document. `start` is one-based and
   `limit` defaults to 16 (maximum 32). The view names the unchanged source
   denominator, rows with exact ordinals, `next_start` and whether all rows
   were returned. Source metadata describes the original frozen stratum;
   it does not assert a new search/coverage result. The available families are
   `pointed-bicharacter-v4`, `pointed-quadratic-v4`,
   `pointed-quadratic-z2-z4`, `pointed-quadratic-z3-z3`,
   `braided-ty-v4`, `braided-ty-e3` (using `(Z/2)^3`) and
   `dihedral-representation` (rotation orders 3–12, group order twice that),
   `s3-drinfeld-double` (one fixed untwisted double of S3, eight simples),
   `a4-drinfeld-double` (one fixed untwisted double of A4, fourteen simples and
   multiplicity-two channels),
   `s3-cyclic-twisted-double` and `a4-cyclic-twisted-double` (selected
   nonzero cocycles inflated from C2 and C3 respectively),
   `s4-tensor-constructions` (two specified constructions on the S4 fusion ring),
   `a1-wzw` (positive-chiral levels 1–4) and `odd-metaplectic-so5`
   (the one fixed SO(5)₂ member).
   For a pointed-quadratic or braided-TY family,
   `autotqft_finite_symmetry_parameter_orbits` with explicit `family` returns
   its complete parameter partition under group automorphisms: quadratic trace
   for pointed families; the full quadratic refinement with tau and final
   braiding sign for TY. Select `representative_point_ordinal` values with the existing
   `propose(point_ordinals=...)` input to avoid parameter-orbit duplicates.
   Every source ordinal remains listed in exactly one orbit; the original
   stratum and explicit repeated proposals remain available. This is a
   mathematical parameter view, not verified categories or an SP2 result.
   Complete construction and verification remain mandatory; parameter orbits
   do not replace a category identity proof when distinctness is claimed.
3. `autotqft_finite_symmetry_propose` with `family`, `slots` and optional
   `point_ordinals` or `parameters`: writes one `theory-candidate@v1` per slot. Omit selections
   for deterministic stratum order; repeated points remain repeated slots.
   For the default bicharacter family, `matrix_codes` still selects the frozen
   V4 vocabulary. Quadratic families also accept `parameter_codes`. Do not
   combine selection fields. The shared operational run budget is not a
   source-family census. Only selected parameters are built.
   Prefer compact `parameters` when the mathematical input is known; do not
   scan the whole catalogue merely to find its ordinal. Each array element
   supplies existing constructor arguments: `{matrix}` for bicharacters;
   `{p_parameters: [p0,p1], q01_parameter}` for quadratic forms; or
   `{matrix, tau_sign, generator_delta_signs, epsilon_sign}` for braided TY.
   TY's binary matrix is symmetric and nonsingular, of dimension 2 or 3;
   its signs are exactly -1 or +1, with one delta sign per generator. The
   canonical constructor checks every parameter and derives its source
   ordinal. Unknown keys, bad types and off-domain points are not accepted.
   Dihedral input is `{rotation_order: n}`, for integer n from 3 through 12.
   It constructs complete symmetric braided Rep(D_n), not a modular TQFT
   or a physical on-site symmetry action. This window does not enumerate
   all dihedral groups; the shared run budget is not coverage evidence.
   S3-double input is `{}`: the underlying group has order 6 and the complete
   category has rank 8. This is not a search over groups or cocycle twists,
   and it supplies no physical symmetry action or ribbon qualification.
   A4-double also takes `{}`. Its underlying group has order 12; the same
   graded-module algorithm constructs complete matrix N/F/R. These two fixed
   known inputs qualify capability, not novelty or general group coverage.
   The separate cyclic-twisted domains take `{cyclic_cocycle: p}`: p=1 for
   S3, or p=1,2 for A4. These use the sign quotient S3→C2 or the declared
   character A4→C3, with omega(a,b,c)=exp(2*pi*i*p*a*floor((b+c)/n)/n).
   Projective actions, tensor action, F and R all change together. The group,
   quotient character, cocycle and injection-tree associator convention are
   retained; ordinary group-module/splitting certificates are absent, not
   fabricated from projective actions. The original untwisted domains and
   their single parameters are unchanged. These choices do not exhaust H3,
   establish distinct-category counts, implement general gauging or supply
   physical symmetry data. Full verification remains mandatory.
   S4-ring input is `{construction: "representation"}` or
   `{construction: "three-fermion-equivariantization"}`. Both have five
   simples and complete braided N/F/R, with the same N but different tensor
   construction and F. The second is not just a braiding change on Rep(S4).
   Neither is modular; neither supplies general equivariantization, a
   categorical symmetry-action witness or physical symmetry data.
   A1 input is `{level: k}`, for integer k from 1 through 4. This public
   window is not the general constructor's capability limit. SO(5)₂ uses
   `{}` because `(p,r,kappa,lambda)=(2,1,1,1)` is fixed. Neither selects a
   physical symmetry action or supplies a unitary/ribbon interpretation.
4. `autotqft_finite_symmetry_validate` with a record id: runs completion,
   the qualified exact verifier and proof retention, without identity.
   It spends verifier CPU and is budgeted per run; the policy denies calls beyond budget.
5. Optional `autotqft_finite_symmetry_identify` with the returned
   `validation_ordinal` and optional positive `seconds`: identifies a scalar
   braided proof in place, without reconstructing or reverifying it. This call
   uses the existing validation-call budget. Its `identity_comparison` reports whether an earlier successful
   validation in this run has the same qualified identity and domain. Use this
   feedback when choosing a later proposal. `first_observed` is only local to
   the run; `duplicate` remains a valid known category, and neither is novelty.

## Scientific question

Use the supplied question and allowed information, not a default calibration
prompt. A matched trial declares its family, deterministic floor and complete
outcomes before execution. Fixed V4 S1 calibration is closed; the current
tools do not serve or restart it. Broader family access alone does not prove
useful model allocation.

## Rules

- Choose parameters that address the supplied scientific question and its
  declared cost/outcome measure; explain the mathematical hypothesis briefly.
  Unresolved identity must not masquerade as distinct-category yield.
- These finite-family verbs take parameters, not supplied N/F/R coordinates.
  For complete supplied/generated scalar or matrix data, use the separately
  exposed method-development contract when the session permits it. This
  parameter interface is not a global limit on category proposal.
- A `verifier_positive_identity_terminal` outcome is retained evidence owned
  by autoTQFT; it is not novelty and not a census.
- A validation can return `verifier_positive` with `verification_proved=true`
  and a `retained_root` containing complete category/proof data, optional
  construction information, and no computed identity.
  Do not count it as a distinct identity or a failed category. Use an explicit
  selected matrix comparison when identity is part of the research question.
- A typed nonresult (`unsupported`, `unresolved`, `implementation_failure`,
  `budget_exhausted`) is not a mathematical fact about the parameter.
- Construction/materialization alone is not verification. These tool-backed
  families do not include general gauging, nonabelian extension or the
  separately scoped near-group N/F compiler.

Call validate directly after propose; it owns complete construction as well as
verification and retention. Identity is a separate optional call; retries reuse
the original proof. The redundant unverified materialize
verb is retired. A returned complete_verification_root names independently
reopenable whole verification evidence, even if identity later fails; it is
not a retained category identity, automatic resume or a database update.
