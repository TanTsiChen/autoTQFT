# Braided multiplicity budget: proof and independent-review packet

Date: 2026-11-07.


## Source and publication boundary

This review branch is based on `mb-case-study-20261015`, commit
[`e66ce39f3ecfe7b7baa638b61baa4dff2aecb018`](https://github.com/TanTsiChen/autoTQFT/commit/e66ce39f3ecfe7b7baa638b61baa4dff2aecb018).
The original agentic research and supplemental Lean proofs remain in that
history, including the project's original attribution. This continuation is
not presented as a replacement for that contribution or a fresh proof of all
of its inherited lemmas.

The scoped diff changes `PivFusion.lean`, `SphericalLift.lean` and
`SphericalOfRankOne.lean`; adds nine braided proof modules and two independent
consumer modules; registers those modules in the existing Lake project and
source inventory; and supplies this review packet. The mathematical sources
live in [prototype/lean_budget](../../prototype/lean_budget).
No production verifier, category database, research-host policy, private test,
local configuration, compiled object or dependency cache is included.

Review against this research base, not against current main: the inherited
research project is intentionally not being imported wholesale into the
maintained framework. Earlier project-wide status documents in the base are
historical context, not a claim about current-main release status.

## Local audit conclusion
No confirmed mathematical or formalization defect was found in the reviewed
all-braided endpoint. The local proof is closed for the FP-dimension statement:

  M^2 + M <= FPdim(C) - rank(C) + 2,

for a braided fusion category over C, with M the maximum fusion coefficient.
It is no longer merely an odd-parameter result or a conditional numerical
obstruction. Publication and independent mathematical review are distinct
from this local proof/audit checkpoint.

This continuation uses the original multiplicity-budget agentic research and
supplemental Lean development in the immutable source base identified below. It does not replace
that contribution or claim that its earlier non-braided open cases are solved.

## 1. Statement and semantic scope
MultiplicityBudget.lean defines:
  - FusionRingData: natural fusion coefficients, unit, involutive duality,
    associativity, pairing and Frobenius reciprocity;
  - FusionRealization: an actual C-linear abelian semisimple rigid monoidal
    category, finite-dimensional Hom spaces, finitely many labelled simple
    isomorphism classes, simple unit, and matching Hom-space multiplicities;
  - BraidedFusionRealization: that same realization with Mathlib's natural
    braiding satisfying both hexagons;
  - FPDim: a positive real dimension character;
  - maxMult: maximum over every fusion triple;
  - rank: number of simple labels;
  - globalDim: sum of squared FP dimensions, not its square root.

These are the standard finite semisimple fusion-category hypotheses, not an
additional unitarity, modularity, positivity-of-spherical-dimensions, odd-rank,
odd-order, or bounded-multiplicity requirement. Degenerate and symmetric
braidings are allowed. No cyclotomic encoding or algebraicity assumption
on arbitrary input F/R symbols occurs in the endpoint. Algebraicity of the
particular quadratic dimension and finite-order twists is derived where used.

The category-size convention is Type 1 with Type 0 Hom spaces and a finite
chosen labelling. Standard complex fusion categories admit such equivalent
models. That general equivalence-to-a-small-labelled-model statement is not a
separate theorem in this patch; the formal theorem is about the explicit
FusionRealization structure. The structure's fields were checked against the
ordinary mathematical definition, and no stronger substantive assumption
was identified.

FP dimension existence is proved in FPDimExists.lean; uniqueness is proved
in MultiplicityBudget.lean. The review consumer from_fusion_realization
takes only an ordinary fusion realization and its braiding, obtains the
FP character from proved existence, and applies the expanded endpoint.
Another consumer checks independence of the chosen FP character.

## 2. Dependency and admission audit
The expanded endpoint is
  AutoTQFT.BraidedFusionRealization.multiplicity_budget_explicit
in BraidedBudget.lean:35. It has no unresolved rank-one exclusion, dimension
gap, classification, Vafa theorem, or divisibility assumption as a parameter.

The local source import closure contains 100 modules, of which twelve are
the new/refactored proof modules. Budget.lean is NOT in this closure.
The old non-braided Budget.lean still has two admitted branches within its
open N >= 5 core; neither is an imported dependency of the new endpoint.

The new main proof uses the original ring reduction and categorical
divisibility, constructs the braided spherical witness, proves the twist
constraint, and invokes the proved projector contradiction. The intermediate
braided_budget_of_rankOne_exclusion remains explicitly conditional, but it
does not supply an unproved premise to the final theorem.

Fresh selected-declaration inspection in this review checked eight endpoints
and bridges, including FP existence, N-divides-kappa, centre Vafa, spherical
braiding retention, and the projector:
  all are propositions;
  none is unsafe or partial;
  their transitive axiom lists contain only the installed standard
  propext, Classical.choice and Quot.sound.
Standard axioms were checked by declaration and loaded standard-library
origin, not names alone. There is no sorryAx, native-decide admission, or
custom mathematical axiom in these selected proof dependencies.
The eight selected declaration results are retained in
[evidence/braided-budget-2026-11-07/declarations.json](evidence/braided-budget-2026-11-07/declarations.json).

## 3. Mathematical chain checked
A. General reduction, not an enumeration.
   The original proved ring inequalities take ANY budget violation to a
   rank-one extension K union {X}, with X self-dual and irrational FP
   dimension. For c in K, a_c = N_XX^c = FPdim(c) is a positive integer,
   cX = Xc = a_c X, and
     X^2 = sum_(c in K) a_c c + kappa X.
   Write N_K = sum a_c^2 = FPdim(K), NOT rank(K). The existing categorical
   theorem gives kappa = N_K k; the exact budget defect gives k >= 3.

B. The spherical step retains the actual braiding.
   The three inherited-file changes expose the same concrete pivotalization
   and a selected fusion-closed set of lifts; they do not weaken a proof
   hypothesis or postulate a new spherical structure on all fusion categories.
   The chosen forgetful functor is full, faithful, additive and monoidal.
   Its pulled-back braiding maps to the original braiding, as explicitly
   proved by chosenForget_map_braiding. This avoids replacing the category
   by an unrelated spherical realization and silently assuming it braided.
   No general pivotal/spherical existence conjecture is used.

C. Monodromy and roots of unity are categorical.
   The original simple objects embed into the actual Drinfeld centre.
   Normalized monodromy traces restrict to unital characters of the original
   ring. Their values on X are 0, d, or kappa-d. The finite-order twist
   theorem is proved from the centre, not inserted as a classification axiom.
   Completeness of these particular lifts among ALL central simples is
   neither asserted nor used.

D. The two embeddings are handled without a norm-preservation error.
   The spherical dimension d may be either real root of
     d^2 = N_K + kappa d.
   Absorption, balancing and finite-order twists force every twist on K to 1.
   If theta_X != 1, each possible monodromy value implies
     |kappa d| <= 2 N_K.
   A Galois automorphism exchanges d and kappa-d while preserving the exact
   polynomial identities and finite-order equation. Reapplying the norm
   argument to those transformed identities gives the second bound.
   It does NOT assume that a Galois automorphism preserves absolute values,
   and it does NOT assume categorical Galois transport.
   Thus kappa^2 <= 4 N_K, contradicting kappa = N_K k with k >= 3.
   Hence every twist is identity. Naturality extends this to arbitrary
   objects; balancing then makes the actual self-braiding an involution.

E. The last obstruction is an actual projector.
   p = (id + c_XX)/2 is idempotent on X tensor X and
     tr(p) = (d^2+d)/2.
   On each Hom(S_i, X tensor X), postcomposition with p is an idempotent
   ordinary finite-dimensional complex linear map. Its trace is the natural
   number rank of its image. Categorical trace decomposition therefore gives
     tr(p) = A+B d,       A,B in N.
   Irrationality of d separates coefficients:
     N_K = 2A,           kappa+1 = 2B.
   This makes N_K even and kappa odd, incompatible with kappa = N_K k.
   No symmetric-category classification, Deligne theorem, Tannakian
   quotient, or positivity of d is an unproved premise here.

## 4. Independent mathematical cross-check
Dong--Schopieray, Near-integral fusion, Lemmas 4.1/4.3 and Proposition 4.10:
https://arxiv.org/html/2407.15955v1

Their results establish the relevant spherical/divisibility facts and
classify the irrational braided near-integral case. In combination with
the original reduction of budget violators, that classification supplies
a different mathematical route excluding the offending parameters. This
is a consistency cross-check, not an imported Lean axiom. The present
formal proof uses the narrower twist/projector argument instead.
This review does not establish novelty of the inequality or proof route.

## 5. Executed checks and limits
Prior completed checkpoint, reused explicitly rather than claimed rerun:
  - all twelve changed proof modules compiled and incrementally replayed;
  - 38 selected propositions inspected;
  - leanchecker --fresh -v BraidedBudget passed with exit 0, replaying the
    endpoint and all imported declarations in a fresh kernel environment.
  The full fresh check uses Lean's bundled kernel, not a second independently
  implemented kernel.

Newly executed in this review:
  - source inspection of all new proof modules, all three inherited-file
    diffs, the category/braiding/FP definitions, and the critical inherited
    reduction, sphericalization, trace, Galois and Vafa interfaces/proofs;
  - local import-closure enumeration, excluding the admitted Budget module;
  - eight selected compiled declarations independently inspected, exit 0;
  - BraidedBudgetScopeAudit.lean compiled, exit 0;
  - its four propositions report only the three standard logical axioms;
  - leanchecker -v BraidedBudgetScopeAudit passed, exit 0.

The scope consumer includes an actual finite-dimensional-vector-space
category and the proved rank-two counterexample to the ring-only statement.
These controls check usage and prevent a scope mistake; they are not a
substitute for the universal proof.

An initial consumer replay invocation omitted the pinned toolchain from
PATH and could not launch lean. It checked no proof and is not counted as
a pass. The correctly configured invocation above completed successfully.

This review did not re-audit every line of Mathlib/QICLean, independently
rebuild the entire inherited environment, or rerun the full fresh check.
It does not constitute an external independent reviewer's approval or
formal verification of the production N/F/R verifier.

Publication-checkout validation:
  - all fourteen changed Lean sources match the previously audited sources
    byte for byte;
  - all fourteen were recompiled from this checkout into a fresh, ignored
    output directory, reusing the pinned dependencies;
  - the four scope-consumer propositions again reported only the three
    standard axioms, and their incremental kernel replay passed;
  - source-lifecycle, task-ledger, diff and selected-file privacy checks
    passed. The shared development-push gate is a separate Git-hook check,
    not evidence for the mathematical theorem.

## 6. Remaining boundaries
- The braided FP-dimension theorem has no identified remaining proof
  obligation in the inspected formalization.
- The unrestricted NON-BRAIDED multiplicity-budget conjecture is separate;
  its existing open cases are not solved by this result.
- Do not substitute an arbitrary spherical/categorical global dimension
  for FPdim(C), especially in nonunitary examples.
- Do not describe the result as only an odd-order proof, or as a theorem
  about arbitrary commutative fusion rings.
- Independent mathematical review and any later integration are separate
  decisions. This packet publishes the locally checked continuation for
  review; it does not record independent approval or a merge into main.


## 7. Reproduction from this branch

Use the existing pinned project without updating its dependency revisions:

- Lean: `leanprover/lean4:v4.35.0-rc3` (`lean-toolchain`).
- Mathlib: `v4.35.0-rc3`; locked revision
  `c55e6e786f49471c72fbddbec5415808896aec1e`.
- QICLean: `af43b1c6f147a4a717583c9e6f4049a1306ea34e`.
- Transitive dependencies: the unchanged `lake-manifest.json`.

With that Lean toolchain installed and `lake` on PATH, run from the checkout:

```sh
cd prototype/lean_budget
lake build +BraidedBudgetScopeAudit:olean
lake env lean BraidedBudget.lean
lake env lean BraidedBudgetControls.lean
lake env lean BraidedBudgetScopeAudit.lean
lake env leanchecker --fresh -v BraidedBudget
lake env leanchecker -v BraidedBudgetScopeAudit
```

The targeted Lake build includes the proof chain and both consumers; it does
not build or import the admitted non-braided `Budget` endpoint. A bare
`lake build` still targets the inherited research project and is not the
admission check for this theorem. The three direct Lean invocations print
the selected dependency axioms; each should contain only `propext`,
`Classical.choice` and `Quot.sound`. Inspect theorem types as well: an
axiom-free conditional theorem would not discharge its explicit premises.

The prior fresh replay completed in approximately fifteen minutes with
about 8.2 GiB peak resident memory. Those are observations, not time or
memory caps. Dependency installation or a cold source build can take longer.
Reuse a matching environment when available, but do not use its old compiled
versions of the fourteen changed sources in place of rebuilding this branch.

The structured inspection used the existing
[ResearchAudit.lean at c6ff880c](https://github.com/TanTsiChen/autoTQFT/blob/c6ff880cfccc49b142aa0177d11df3be8ca216bb/prototype/lean/ResearchAudit.lean),
separately from compilation and kernel replay. The retained JSON lists its
selected declarations, full statements and transitive axiom classifications;
it does not replace a replay of the proof terms.

## 8. Requested independent-review focus

1. Check `FusionRealization`, `BraidedFusionRealization`, `FPDim` and the
   expanded endpoint against the ordinary complex braided fusion-category
   statement, including arbitrary finite rank and multiplicity.
2. Check that sphericalization carries the original braiding and that
   neither a general pivotal-existence conjecture nor a classification
   hypothesis is smuggled into the reduction.
3. Check the Galois step on exact identities and roots of unity; it must not
   assume preservation of complex absolute values.
4. Check the actual Hom-space idempotent-rank trace bridge and the parity
   contradiction, not merely their scalar formulas.
5. Replay the endpoint, inspect its premises and axioms, and confirm that
   the unresolved non-braided `Budget` module is outside its import closure.

The novelty of the inequality and its proof route requires a separate
literature assessment. Neither this packet nor a successful Lean replay
settles that question.
