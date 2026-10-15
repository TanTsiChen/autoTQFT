# Status of the multiplicity budget theorem (`Budget.lean`)

## Round: pointed `(N, k) = (6, 4)` via the associator, branch by branch

**Outcome.** `budget_core_N_ge_five` is **still open**. Its two `sorry`s are unchanged and are still
the only `sorry`s in the project. `(6, 4)` is **not** excluded, so nothing was wired in. The full
`lake build` succeeds. New modules (no `sorry`; axioms `propext`, `Classical.choice`, `Quot.sound`
only): `IntegratedBranch`, `IntegratedBranchZ6K4Lin`, `IntegratedBranchZ6K4Pos`,
`IntegratedBranchZ6K4Surv`, `IntegratedBranchZ3Calib`. No existing statement or definition changed.
The full branch table is in `Z6K4_BRANCHES.md`.

### Task 1: all 24 character branches of `Z/6 + 24`

| Level | Result | Status |
|---|---|---|
| Integrated identities (selection rule, (p1)/(p7)/(p8)/(p9) label symmetries, integrated (p4)/(p5), `6t²+24t-1=0`), no positivity | 10 branches excluded (`lin_excluded_*`; each forces a rational `t`, e.g. `t = -2` for the `ROUTE_codex3` branch `(1,5,2,4)`) | **formal** |
| Same, with positivity (C*) | 4 more excluded (`pos_excluded_*`, Farkas certificates). Without positivity they survive (`pos_excluded_*_solution`) | **formal** |
| Survivors | 10 branches, explicit non-negative solutions (`surv_*_solution_nonneg`). Up to `e ↦ e+3` these are 6 classes: `ε = ±1` with `e ∈ {(0,0,0,0), (0,0,3,3), (0,0,2,4)}` | **formal** |
| Pointwise norm LP (per-`g` (p4)/(p5) diagonals, (p9) supports, Fourier eigenspace and uncertainty bounds), every `(α, c_t)` | excludes some rotation phases of `(0,0,2,4)` (6/9 for `ε = -1`, 6/18 for `ε = +1`, for each `α`). All other phases survive | script (exact LP, floating-point input bounds) |
| Affine system (p1)–(p3), (p6)–(p9), including the trace condition (p2) | consistent for every surviving datum | script (double precision) |
| Quadratic (p4)/(p5) (Levenberg–Marquardt, 186 data × 20 starts) | no solution found; best residual ≥ 0.27 | script (numerical; not a proof) |

**Calibration.** `Z/3 + 6` (`N = 3`, `k = 2`) passes every check used:
* `IntegratedBranchZ3Calib` excludes exactly Izumi's Case IV and keeps Cases I and II.
* The pointwise LP keeps the true phase.
* The numerical solver finds the `Z/3 + 6` solution with residual `3.6e-15`, and (p10) holds to `1.8e-15`.
* The solver finds nothing in Case II, matching Izumi's theorem that Case II never occurs.

### Task 2: wiring and uniformity

Not possible. Branches survive every linear or positivity identity available, and for the all-trivial
branch this holds for every `k` (`NearGroupIntegrated.trivial_branch_solution`). A proof must
therefore use the quadratic (p4)/(p5) relations, or the cubic (p10), on these classes. No such
argument was found. The bridge from a realization to Izumi's coordinates is also not formalized.

### Task 3: honest assessment

Six classes survive every linear and positivity-based equation that was brought to bear. The full
quadratic system was searched numerically for every discrete datum of these classes, and no solution
was found. So there is **no** evidence here for a `k ≥ 3` near-group candidate at `(6, 4)`. There is
also no proof of non-existence. `(5, 8)`, script only: 10 of 30 branches survive the integrated
identities without positivity.


## Round: non-pointed `K ≃ Rep(G)` exclusions, conductor doubling, pointed `(5,8)`/`(6,4)`

**Outcome.** `budget_core_N_ge_five` is **still open**: its two `sorry`s (pointed `K` outside
`N ≡ 2 (mod 3) ∧ 3 ∣ k`; non-pointed `K`) are unchanged and remain the only `sorry`s in the project.
The full `lake build` succeeds. New modules (no `sorry`; axioms `propext`, `Classical.choice`,
`Quot.sound` only): `CatFiber`, `AbsorptionCatFiber`, `CoendSymm`, `RepS3Exclusion`,
`M2Automorphism`, `GaloisBlocks`, `GaloisCharCyclic`, `RepQ8Dic3Exclusion`. No existing statement or
definition was changed. The `p`-th power indicator generalization was not pursued further.

### Task 1 — non-pointed `K ≃ Rep(G)`

The hypothesis "`K` is tensor equivalent to `Rep(G)`" is the structure `IntegralRepEquiv E X G`
(`IntegralRepEquiv.lean`, added in the previous round, unchanged).

| Item | Lean | Status |
|---|---|---|
| Fiber functors on a monoidal linear category; pull-back along a tensor equivalence; transported braiding | `CatFiber.lean`: `CatFiber`, `pullback`, `toRepFiber`, `transBraid`, `symm_transport` | **formal** |
| The two absorption functors `Y ↦ Hom(X, Y ⊗ X)`, `Y ↦ Hom(X, X ⊗ Y)` are fiber functors on `K` | `AbsorptionCatFiber.lean`: `absL`, `absR` | **formal** |
| If both absorption functors are symmetric for one braiding of `K`, the coend algebra `𝒜` is commutative | `CoendSymm.lean`: `coend_comm_of_symm` | **formal** |
| A fiber functor on `Rep(G)` whose Galois algebra has a character is symmetric (previous round) | `RepFiberSymm.lean`: `RepFiber.symm_of_char` | **formal** |
| General exclusion: if `G` is nonabelian and every fiber functor on `Rep(G)` has a Galois character, then `IntegralRepEquiv E X G` is impossible | `RepS3Exclusion.lean`: `no_integralRepEquiv_of_galChar` (via `budget_core_of_coend_comm`) | **formal** |
| Galois characters exist when `|G| = 6` | `RepFiber.exists_galChar_of_card_six` | **formal** |
| Galois characters exist when `|G| ∈ {8, 12}` and all subgroups of order 4 are cyclic (no order-4 automorphism of `M₂(ℂ)` with scalar fixed points; no `G`-action on `M₂(ℂ)^m` with scalar invariants) | `M2Automorphism.lean`, `GaloisBlocks.lean`, `GaloisCharCyclic.lean`: `exists_galChar_of_cyclic4` | **formal** |
| **`K ≃ Rep(S₃)` is impossible** | `no_integralRepEquiv_S3` (also `no_integralRepEquiv_of_card_six`) | **formal** |
| **`K ≃ Rep(Q₈)` is impossible** | `RepQ8Dic3Exclusion.lean`: `no_integralRepEquiv_Q8` | **formal** |
| **`K ≃ Rep(Dic₃)` is impossible** | `no_integralRepEquiv_Dic3` | **formal** |
| `K ≃ Rep(D₄)`, `K ≃ Rep(A₄)` | — | **open** |

*Why D₄ and A₄ stay open.* These groups have a Klein four subgroup of central type, so `Rep(G)` has
twisted (non-symmetric) fiber functors. Their Galois algebras are `M₂(ℂ)²` (D₄) or `M₂(ℂ)³` (A₄),
with no character. The absorption functors may be twisted, and then the coend algebra need not
be commutative, so `budget_core_of_coend_comm` does not apply. The degrees of the twisted dual
also match those of `K`, so `budget_core_of_coend_degree_mismatch` does not apply either. Excluding
these cases needs a further invariant of the twisted coend. That invariant was not found.

The classification of all fiber functors on `Rep(G)` by central-type pairs `(H, [ψ])` was **not**
formalized in general. The proof only needs the weaker fact above, that a Galois character exists,
and proves it directly for the groups concerned.

*Relation to `budget_core_N_ge_five`.* The theorem's hypotheses do not give an equivalence
`K ≃ Rep(G)`. These exclusions are therefore conditional results and do not remove the
non-pointed `sorry`.

### Task 2 — `second_moment_conductor_doubling`: `2f ∣ M`

Done in the previous round (`QuadraticConductor.lean`: `CentreDataEven.conductor_doubling_dvd`).
Unchanged.

### Task 3 — pointed `(N, k) = (5, 8)` / `(6, 4)` via the associator

**Not attempted in this round.** No contradiction was derived and no consistency analysis of the
`NGGroupOutSystem` equations for these cases was done. The pointed `sorry` stays open.

### Calibration

`Z/3 + 6` (`N = 3`, `k = 2`, pointed `K = Rep(ℤ/3)`) stays outside every exclusion. The new
exclusions all assume `IntegralRepEquiv E X G` for a nonabelian `G`, and with pointed `K` the only
possible `G` are abelian.


## Round: `p`-th rotations, conductor doubling, `K ≃ Rep(G)` hypothesis

**Outcome.** `budget_core_N_ge_five` is **still open**; its two `sorry`s (pointed `K` outside
`N ≡ 2 (mod 3) ∧ 3 ∣ k`; non-pointed `K`) are the only `sorry`s in the project. The full
`lake build` succeeds. New modules (all `sorry`-free, axioms `propext`, `Classical.choice`,
`Quot.sound` only): `PRotationArith`, `PRotationCat`, `QuadraticConductor`, `IntegralRepEquiv`.
No existing statement or definition was changed (`Budget.lean` only gained a comment).

### Task 1 — `p`-th rotations for primes `p ∤ N`: the argument closes for no `p ≥ 5`

| Item | Lean | Status |
|---|---|---|
| `dim Hom(𝟙, X^{⊗(n+1)}) = U n`, `U(n+2) = κU(n+1) + NU(n)` (any rank-one extension) | `PRotationCat.lean`: `finrank_S_tpow`, `finrank_unit_tpow` | **formal** |
| `dim Hom(𝟙, X^{⊗p}) = N^{(p-1)/2} · B_p` for odd `p`, `κ = Nk` (`B_p = blocks N k p`, the number of `N^{(p-1)/2}`-dimensional Heisenberg blocks) | `finrank_unit_tpow_prime`, `PRot.U_pred_eq_blocks` | **formal** |
| Lucas congruences: `U(p-1) ≡ 0` if `Δ = κ²+4N` is a residue mod `p`, `N·U(p-1) ≡ κ` if not | `PRotationArith.lean`: `U_pred_of_residue`, `U_pred_of_nonresidue` (via `(κ+√Δ)^p` in `ℤ[√Δ]`) | **formal** |
| `B_p ≥ (p-1)k` for `p ≥ 5`, `Nk² ≥ 2` | `blocks_ge` | **formal** |
| **No-go**: for every prime `p ≥ 5`, `p ∤ N(κ²+4N)`, the `p`-th rotation trace form `ν_p(X) = ε ∑_j m_j ζ^j`, `∑ m_j = B_p` (`ε` = Euler sign of `N` mod `p`) is satisfied by the actual `ν_p(X) ∈ {0, k}` | `PRot.traceFormP_satisfiable`; for realizations `SphericalRealization.fsInd_traceFormP` | **formal** |

*Why nothing closes for `p ≥ 5`.* The generalized normal form (the `p` gap actions of `G` on
`Hom(𝟙, X^{⊗p})` form a cyclic Heisenberg system whose radical is the diagonal; blocks have
dimension `N^{(p-1)/2}`; the rotation acts on each block with trace `ε ζ^j` because its only fixed
point on `G^p/diag` is `0` when `p ∤ N`) can only say `ν_p = ε ∑ m_j ζ^j` with `∑ m_j = B_p`. With
`ν_p ∈ {0, k}` this is a congruence `B_p ≡ ε ν_p (mod p)` together with `B_p ≥ k` (`ε = 1`) or
`B_p ≥ (p-1)k` (`ε = -1`). The congruence is automatic (Lucas: `B_p ≡ (N/p) ν_p`), and the bound
holds for `p ≥ 5` since `B_5 = Nk³ + 2k` and `B_p` grows exponentially. Only `p = 3`, where
`B_3 = k`, is small enough: it closes exactly for `N ≡ 2 (mod 3)`, `3 ∣ k` (`no_pointed_of_two`).
The block sign `ε = (N/p)` was additionally checked numerically on explicit Heisenberg models
for `(N, p) = (2,3), (4,3), (5,3), (2,5), (3,5), (4,5), (2,7)`. That check is outside Lean and
is not used by the formal no-go. The formal statement only uses `N^{(p-1)/2} ≡ ε`.

Because of this no-go, the categorical construction of the `p` gap actions, their block
decomposition and the order-`p` trace formula were **not** formalized: they cannot produce a new
exclusion. Nothing new was wired into `budget_core_N_ge_five`.

**Pointed `(N, k)` that remain open** (with `N ≥ 5`, `k ≥ 3`, `N` and `k` not both odd, `K` pointed):
* every `N ≡ 0 (mod 3)` (e.g. `N = 6, 12, 15`, …; `3 ∣ N` puts `p = 3` outside the argument);
* every `N ≡ 1 (mod 3)` (`ν₃` and the block phases are consistent: `pointed_one_blocks_full/zero`);
* `N ≡ 2 (mod 3)` with `3 ∤ k` (then `3 ∣ Δ`, so `ν₃` is not determined by the Galois argument).

Only `N ≡ 2 (mod 3)`, `3 ∣ k` is excluded. Combining all primes `p` changes nothing.

### Task 2 — `second_moment_conductor_doubling`: `2f ∣ M` (done)

| Item | Lean | Status |
|---|---|---|
| Galois action on `√s` is the Jacobi symbol: `σ_u(√s) = (s/u)√s` for odd `u` prime to `Ms` | `QuadraticConductor.lean`: `jacobi_character` | **formal** |
| Elementary conductor lemma: if `(s/u) = 1` for all odd `u ≡ 1 (mod m)` prime to `ms`, then `f ∣ m` (`f = s` if `s ≡ 1 mod 4`, else `4s`) | `quadConductor_dvd_of_jacobi` (CRT + quadratic reciprocity) | **formal** |
| Conductor–discriminant (quadratic case) `√s ∈ ℚ(ζ_M²)`, `M = 2m` ⇒ `f ∣ m` | `sqrt_mem_cyclotomic_conductor_dvd` | **formal** |
| **`2f ∣ M`** for `k ≥ 3`, `Δ = c²s`, `s` squarefree | `CentreDataEven.conductor_doubling_dvd` | **formal** |

This adds a constraint but no exclusion: the primes of `f` divide `Δ`, which is consistent
with the Cauchy prime support of `M`.

### Task 3 — non-pointed `K ≃ Rep(G)`

| Item | Lean | Status |
|---|---|---|
| Structure "`K` is `ℂ`-linearly tensor equivalent to `Rep(G)`" | `IntegralRepEquiv.lean`: `IntegralRepEquiv` (uses the monoidal full subcategory `E.Supp (· ≠ X)`) | **formal (definition)** |
| Classification of fiber functors on `Rep(G)` by central-type pairs `(H, [ψ])` | — | **not formalized** |
| Identification of the coend algebra `𝒜 ⊆ End(X ⊗ X)` with `H^*` | — | **not formalized** |
| The five theorems `IntegralRepEquiv E X G → False` for `G ∈ {S₃, D₄, Q₈, A₄, Dic₃}` | — | **not proved** (not stated, to avoid new `sorry`s) |

Remark: `CoendDegrees.lean` already proves `𝒜 ≅ ∏_c M_{N_{XX}^c}`, so for non-pointed `K` the
algebra `𝒜` is never commutative. Proving it commutative is therefore the same as proving the
exclusion. The missing content is the Hopf-algebraic identification `𝒜 ≅ H^*` together with the
classification of fiber functors. Mathlib has neither (it has Tannaka reconstruction of `G` from
the forgetful functor only, and no sum-of-squares formula for `FDRep`).

### Calibration

`Z/3 + 6` (`N = 3`, `k = 2`) stays outside every exclusion: `no_pointed_of_two` needs
`N ≡ 2 (mod 3)`, `conductor_doubling_dvd` needs `k ≥ 3`, `fsInd_traceFormP` is a consistency
statement (not an exclusion), and `IntegralRepEquiv` is only a hypothesis.


## Round: `SPHERICAL_INDICATORS.tex` / `ROUTE_codex7.md` — all-branch third rotation, Rep(G) fiber functors

**Outcome.** `budget_core_N_ge_five` (`Budget.lean`) is **still open overall**, but its proof is now
split into three cases and **one case is proved**: pointed `K`, `N ≡ 2 (mod 3)`, `3 ∣ k`. The two
remaining cases are explicit `sorry`s inside the proof (pointed `K` with `N ≢ 2 (mod 3)` or
`3 ∤ k`; non-pointed `K`). These are the only `sorry`s in the project. All new modules build, contain
no `sorry`, and depend only on `propext`, `Classical.choice`, `Quot.sound`. No existing statement or
definition was changed. New library roots: `ThirdRotationGeneral`, `NearGroupBetaSymm`,
`ThirdRotationBlocks`, `ThirdRotationAllBranch`, `ConductorDoubling`, `FiberFunctorFinite`.

### Task 1(a) — non-degeneracy of the categorical pairing (`hnondeg`)

| Item | Lean | Status |
|---|---|---|
| The commutation pairing of the strand actions is the Heisenberg bicharacter | `ThirdRotationAllBranch.lean`: `betaC_eq_betaM` (definitional) | **formal** |
| Symmetry of `β` | `NearGroupBetaSymm.lean`: `betaM_symm`; `betaC_symm` | **formal** |
| Non-degeneracy of `β` (characters `β(−,h)` enumerate `Ĝ`), for every pointed spherical realization with irrational `d` | `betaM_nondeg`, `betaC_nondeg` | **formal** |

### Task 1(b) — removing the branch hypothesis (`hbranch`)

| Item | Lean | Status |
|---|---|---|
| Branch-free algebraic data (symmetric non-degenerate `β`, order-three `w`, no trivial-character assumption) | `ThirdRotationGeneral.lean`: `ThirdRot.GenData` | **formal** |
| All-branch trace normal form (Fitting decomposition into character blocks; `tr w = (Σ rᵢωⁱ)(Σ mᵢωⁱ)`-type form for every block) | `trace_form`, `TraceForm`, `eis_coords`, `unit_conv` | **formal** |
| All-branch obstruction for `N ≡ 2 (mod 3)` | `ThirdRot.GenData.false_of_two` | **formal** |
| Canonical character blocks `blk χ` (joint generalized eigenspaces of the defects), internal direct sum, trace/dimension additivity | `ThirdRotationBlocks.lean` | **formal** |
| Every pointed spherical realization with irrational `d` yields `GenData` on `Hom(1, X³)` with `w` = rotation, `|G| = N` | `ThirdRotationAllBranch.lean`: `genData`, `exists_genData`, `card_K_eq` | **formal** |
| **Unconditional theorem**: no pointed spherical realization with irrational `d`, `κ = Nk`, `k > 0`, `N ≡ 2 (mod 3)`, `3 ∣ k` | `no_pointed_of_two` | **formal** |
| The old conditional statement with both hypotheses discharged | `no_trivial_branch_of_two'` | **formal** |
| Wired into `budget_core_N_ge_five` as a proved subcase | `Budget.lean` | **formal** (the case split) |

### `N ≡ 1 (mod 3)` constraints and conductor doubling

| Item | Lean | Status |
|---|---|---|
| `ν₃(X) = 0` if `N ≡ 1 (mod 3)`, `3 ∣ k`; `ν₃(X) = k` if `N ≡ 1 (mod 3)`, `3 ∤ k` | `fsInd_three_X_of_one_dvd`, `fsInd_three_X_of_one_not_dvd` | **formal** |
| `3 ∣ k`: equal phase multiplicities over the character blocks | `pointed_one_blocks_zero` | **formal** |
| `3 ∤ k`: every block trace is `1` (`N · tr(w | blk χ) = dim blk χ`) | `pointed_one_blocks_full` | **formal** |
| `second_moment_conductor_doubling`: `k ≥ 3` ⇒ `2 ∣ M` and `2d − κ ∈ ℚ(ζ_M²)` | `ConductorDoubling.lean` | **formal** |
| Conductor–discriminant step `ℚ(√Δ) ⊆ ℚ(ζ_{M/2})` ⇒ `f ∣ M/2` (i.e. `2f ∣ M`) | — | **not formalized** (needs the conductor of a quadratic field) |
| Turning the `N ≡ 1` constraints, and the cases `3 ∣ N`, and `N ≡ 2` with `3 ∤ k`, into an exclusion | — | **open** — this is the first `sorry` in `budget_core_N_ge_five` |

### Task 2 — non-pointed `K ≃ Rep(G)` via fiber functors

`FiberFunctorFinite.lean` proves the finite/algebraic ingredients:

| Item | Lean | Status |
|---|---|---|
| `square_support_small_order` (`r² ∣ n`, `n ∈ {6,8,12}` ⇒ `r ∈ {1,2}`, `r = 1` for `n = 6`) | `square_support_small_order` | **formal** |
| Cyclic groups are not of central type (a singly generated algebra is commutative, so it is `M_r(ℂ)` only for `r ≤ 1`) | `commutative_of_adjoin_singleton`, `matrix_rank_le_one_of_adjoin_singleton` | **formal** |
| Order-four subgroups: `S₃` none; `Q₈`, `Dic₃` cyclic only; `D₄` normal, cyclic or Klein; `A₄` normal Klein | `S3_no_order_four`, `Q8_order_four_cyclic`, `Dic3_order_four_cyclic`, `D4_order_four`, `A4_order_four` | **formal** |
| `v4_alternating_form_invariant` (`GL₂(𝔽₂)`-invariance) and uniqueness of the non-degenerate alternating form on `(ℤ/2)²` | `v4_alternating_form_invariant`, `v4_alternating_form_unique` | **formal** |
| Algebraic core of `invariant_alternating_twist_cocommutative` (an invariant diagonal twist gives a cocommutative twisted coproduct on the group-like elements) | `twist_cocommutative` | **formal** |
| `commutative_degree_mismatch` | `commutative_degree_mismatch` | **formal** |
| Classification of fiber functors on `Rep(G)` by central-type pairs `(H, [ψ])` (finite Tannaka / Galois-object reconstruction) | — | **not formalized** |
| Realization of the idempotents `e_χ ⊗ e_η` and the twist inside `ℂ[G × G]`, i.e. instantiating `twist_cocommutative` | — | **not formalized** |
| Identification of the coend algebra of the absorption fiber functor with `H*` (`absorption_coend_dual_identification`) | — | **not formalized** |
| A notion "`K` is tensor equivalent to `Rep(G)`" inside the `SphericalRealization` interface, and the resulting theorems for `G ∈ {S₃, D₄, Q₈, A₄, Dic₃}` via `budget_core_of_coend_comm` | — | **not formalized** — the second `sorry` (non-pointed `K`) remains |

Note that `Rep(D₄)`, `Rep(Q₈)` and `Rep(H₈)` share fusion rules, so these exclusions cannot be
derived from fusion rules alone; they need the tensor-equivalence hypothesis, which the current
interface cannot express.

### Task 3 — calibration

`Z/3 + 6` has `N = 3`. Every new exclusion assumes `N ≡ 2 (mod 3)` (`no_pointed_of_two`) or is a
constraint (not an exclusion) under `N ≡ 1 (mod 3)`; `3 ∣ N` is never excluded. The fiber-functor
lemmas are about `Rep(G)` for the five groups listed, and `Z/3 + 6` is not of that form. So nothing
proved this round excludes `Z/3 + 6`.


## Round: `NONLINEAR_INDICATORS.tex` / `ROUTE_codex6.md` — third rotation, group-output pentagons, non-pointed degrees

**Outcome.** `budget_core_N_ge_five` (`Budget.lean`) is **still open** and is still the only
`sorry` in the project. All new modules build, contain no `sorry`, and depend only on
`propext`, `Classical.choice`, `Quot.sound`. No existing statement or definition was changed.
New library roots: `FrobeniusCongruence`, `UnitIndicatorGalois`, `OrderThreeTrace`,
`ThirdRotationAlgebra`, `ThirdRotationCat`, `ThirdRotationBridge`, `NearGroupGroupOut`,
`DegreeConsistency`.

### Task 1(a) — spherical replacement for the rotation normal form (no positivity)

The part of Izumi's normal form that the ν₃ argument uses was isolated as a purely algebraic
structure `ThirdRot.Data W G` (`ThirdRotationAlgebra.lean`): two representations `v0, v1` of a
finite abelian group `G` on a finite-dimensional space `W`, the Weyl commutation relation with a
pairing `β`, an order-three operator `w` with `w³ = 1` and `w v1 w⁻¹`-type compatibility, the
trivial-character branch condition and non-degeneracy of `β`. Every step is done with explicit
inverses / dual bases; nothing uses positivity or complex conjugation.

| Item | Lean | Status |
|---|---|---|
| `β` symmetric bicharacter, quadratic refinement `λ`, projection `P`, resolution of identity, key block identity, `R³ = c` | `ThirdRotationAlgebra.lean`: `resolution`, `key_block`, `cube_scalar` | **formal** |
| Explicit inverse of the Gauss matrix and Gauss-sum identity (`3 ∤ |G|`) | `Sm`, `trace_Rm_mul_trace_Sm` | **formal** |
| Trace formula: `tr w = (Σ rᵢωⁱ)(Σ mᵢωⁱ)`, `Σ r = |G|`, `|G|·Σ m = dim W`, norm of `Σ rᵢωⁱ` equal to 1 | `trace_w`, `trace_w_eq` | **formal** |
| Arithmetic consequences | `third_inventory_two/zero/one`, `Data.trace_w_ne_of_two`, `Data.three_dvd_of_trace_w_eq_zero` | **formal** |
| Order-three trace lemma (multiplicities of ω-eigenvalues) | `OrderThreeTrace.lean`: `order_three_trace` | **formal** |

### Task 1(b) — ν₃ formula and exclusion

| Item | Lean | Status |
|---|---|---|
| `dim Hom(1, X³) = κ` | `ThirdRotationCat.lean`: `finrank_unit_tpow_three` | **formal** |
| Galois / Euler criterion: `ν_p(X) ∈ {0, k}` for primes `p ∤ N` | `UnitIndicatorGalois.lean`: `fsInd_prime_X` | **formal** |
| `ν₃(X) = k` when `N ≡ 2 (mod 3)`, `3 ∣ k` | `fsInd_three_X_of_two` | **formal** |
| No `ThirdRot.Data` on `Hom(1, X³)` with `w` = rotation, `|G| = N`, `N ≡ 2 (mod 3)`, `3 ∣ k`, `k > 0` | `no_thirdRot_data_of_two` | **formal** |
| Categorical strand actions `γ₁₂, γ₂₃` on `Hom(1, X³)`, rotation intertwines them, rotation cubes to 1 | `ThirdRotationBridge.lean`: `gam12`, `gam23`, `rot_gam23`, `fsEndLinear_cube` | **formal** |
| **Weyl relation proved categorically** `γ₁₂(h)γ₂₃(g) = β(h,g) γ₂₃(g)γ₁₂(h)` | `gam12_gam23_comm` | **formal** |
| Exclusion for spherical realizations: pointed, irrational `d`, `κ = Nk`, `N ≡ 2 (mod 3)`, `3 ∣ k`, `k > 0`, **assuming** (i) the categorical pairing `betaC` is non-degenerate and (ii) the trivial-character branch condition | `no_trivial_branch_of_two` | **formal, conditional on (i), (ii)** |
| Derivation of (i) non-degeneracy of `betaC` from the realization | — | **open** (needs `betaC` related to the characters `χ_h` through F-moves; the data without non-degeneracy has trivial models, so it is genuinely needed) |
| Derivation of (ii) (being in the all-trivial-character branch) from the realization | — | **open** (it is the branch hypothesis of the consultant argument) |
| `N ≡ 1 (mod 3)` multiplicity constraints exposed categorically | — | arithmetic done (`third_inventory_one`), not wired to realizations |
| Combination with ν₂ and centre twists for all `k ≥ 3` | — | **not done** |

Sanity check: `Z/3 + 6` has `N = 3`, so it is outside every hypothesis `N ≡ 2 (mod 3)` used above;
nothing proved here excludes it.

### Task 2 — group-output pentagons

| Item | Lean | Status |
|---|---|---|
| `F^{ρρρ}_g` as a `κ × κ` matrix `Gc`, explicit inverse `Gic` | `NearGroupGroupOut.lean`: `Gc`, `Gic`, `Gc_Gic`, `Gic_Gc` | **formal** |
| `F^{ρhρ}_g` data `Yc` and expansions | `Yc` | **formal** |
| Pentagon on `(ρ,ρ,ρ,ρ)` with group output; components with one group channel | `pentagon_group_out`, `pentagon_group_out_left_group`, `pentagon_group_out_right_group` | **formal** |
| New structure extending `NGDimSystem` and realization theorem (every spherical realization yields a solution) | `NGGroupOutSystem`, `groupOutSystem_nonempty` | **formal** |
| Components with group channels at both ends | — | not treated (needs pointed associator data in the interface) |

### Task 3 — non-pointed `K` from fusion rules

**Negative result (formal).** `DegreeConsistency.lean`: `degree_conditions_satisfiable` shows
that for every rank-one extension with `κ = N k` the coend degree conditions (a bijection `σ`,
`n_{σ(c)} = N_{XX}^c`, `N b_j = κ n_j`, `Σ n_j b_j = κ`) always have a solution. Hence the fusion
rules of `K` together with these degree conditions alone **cannot** exclude `Rep(S3)`, `Rep(D4)`,
`Rep(Q8)`, `Rep(A4)` or `Rep(Dic3)` (also, e.g., `Rep(D4)`, `Rep(Q8)` and `Rep(H8)` share fusion
rules). Closing these instances needs more structure of the coend algebra (e.g. commutativity,
`budget_core_of_coend_comm`, or the classification of fiber functors), which was not formalized.
They are therefore **not** wired into `budget_core_N_ge_five` as proved subcases.

## Round: H* link for the coend algebra, group-output pentagons, pointed core

**Outcome.** `budget_core_N_ge_five` (`Budget.lean`) is **still open** and is still the only
`sorry` in the project. All new modules build, contain no `sorry`, and depend only on
`propext`, `Classical.choice`, `Quot.sound`. No existing statement or definition was changed.
New library roots: `FrobeniusSemisimple`, `CoendSemisimple`, `CoendDegrees`, `BudgetCoend`.

### Task 1 — the H* link (done in substance, without naming the Hopf algebra)

The coend algebra `𝒜 ⊆ End(X⊗X)` (from `CoendTrace.lean`) is treated directly as the algebra
playing the role of `H*`. Everything the H* identification was meant to provide is proved for
`𝒜` itself, for **every** rank-one extension `X` with irrational `d`:

| Item | Lean | Status |
|---|---|---|
| Trace-form criterion for semisimplicity; Wedderburn decomposition `A ≅ ∏ M_{n_j}(ℂ)`; trace of right multiplication on `∏ M_{n_j}` | `FrobeniusSemisimple.lean`: `isSemisimpleRing_of_trace`, `MatPi`, `exists_wedderburn`, `trace_mulRight_algEquiv` | **formal** |
| Explicit basis of `𝒜` and dual basis, `dim 𝒜 = N` | `CoendSemisimple.lean`: `cbasis`, `cbeta`, `cbeta_cbasis`, `cbasis_linearIndependent`, `finrank_coendAlg` | **formal** |
| Regular trace = normalized categorical trace: `N · tr = d² · χ_reg` on `𝒜` (i.e. `s = λ`) | `regFun_eq` | **formal** |
| `𝒜` is a semisimple `ℂ`-algebra | `coendSub`, `coendSub_isSemisimple` | **formal** |
| Degree matching: `𝒜 ≅ ∏_j M_{n_j}`, a bijection `σ` between the simples `c ≠ X` and the blocks with `n_{σc} = d_c = N_{XX}^c`, multiplicities `b_j` with `N b_j = κ n_j`, `Σ n_j b_j = κ` (i.e. `T ≅ k·reg` and the degree multisets of `K` and of `𝒜 ≅ H*` coincide) | `CoendDegrees.lean`: `coend_degree_matching` | **formal, unconditional** |
| Mismatch criterion on an actual realization | `false_of_coend_degree_mismatch`; budget form `budget_core_of_coend_degree_mismatch` (`BudgetCoend.lean`) | **formal** |
| Commutative `𝒜` forces `K` pointed | `coend_comm_pointed`; budget form `budget_core_of_coend_comm` | **formal** |
| Exactness of `ω` | — | not needed on this route (not formalized) |
| Classification of fiber functors of `Rep(S3)`, `Rep(D4)`, `Rep(Q8)`, `Rep(A4)`, `Rep(Dic3)` (central-type subgroups) | — | **not formalized** |

Consequence: for these `K`, the exclusion now reduces exactly to "the coend algebra `𝒜` of the
realization is commutative" (equivalently: the absorption fiber functor is the forgetful
functor up to the classified twists). Proving this needs the classification of fiber functors
(Movshev / Ostrik / central-type subgroup theory), which is not available in Mathlib and was not
built this round. The arithmetic-level exclusions `repS3/repD4/repA4/repDic3_no_trace_identity`
from the previous round remain valid and now apply verbatim once `𝒜` is known commutative
(`budget_core_of_coend_comm`).

### Task 2 — group-output pentagons (`F^{ρρρ}_g`)

**Not advanced.** These require new recoupling data (`F^{ρρρ}_g`, `F^{ρρh}_g`, …) not present
in `SphericalRealization`'s current near-group interface; `NGDimSystem` is unchanged.

### Task 3 — the pointed core (emptiness of `NGDimSystem` for `k ≥ 3`)

**Open.** No contradiction found. `ν₃(ρ)` is known (previous rounds, `FSIndRoots`) to be a sum
of `κ` cube roots of unity, but its expression through `F` and the twist/tube-algebra dictionary
were not formalized. The `Z/3 + 6` (`k = 2`) solution shows that any obstruction must use
`k ≥ 3`.

## Round: `ROUTE_codex4.md` / `NONPOINTED_ROUTE.tex` — non-pointed `K` and the pointed nonlinear core

**Outcome.** `budget_core_N_ge_five` (`Budget.lean`) is **still open**. It is still the only
`sorry` in the project. Every new module builds, contains no `sorry`, and depends only on
`propext`, `Classical.choice` and `Quot.sound` (checked with `#print axioms`). No existing
statement or definition was changed. `ROUTE_codex4.md`, `NONPOINTED_ROUTE.tex` and
`codex4_nonpointed_checks.py` are in the project root. New library roots: `NonPointedDegrees`,
`AbsorptionFiber`, `CoendTrace`, `NearGroupMixed2`, `RankOneReductions`, `NearGroupDimension`,
`BudgetNearGroup2`.

### Front A — non-pointed `K`

| Item | Lean | Status |
|---|---|---|
| A.1 absorption fiber functor `ω(c) = Hom(X, c⊗X)`: tensorator, naturality, associativity, unit coherence, strong monoidality (linear iso), faithfulness, `dim ω(c) = N_{XX}^c` | `AbsorptionFiber.lean`: `absMu`, `absMu_natural`, `absMu_assoc`, `absMu_unit_left/right`, `absMuEquiv`, `omega_faithful`, `finrank_omega_S` | **formal** |
| A.1 exactness / full Hopf reconstruction (`H = End(ω)`) | — | not formalized |
| A.2 categorical coend trace identity on the coend algebra in `End(X⊗X)`: `Σ_{c≠X} N_{XX}^c tr_c + d·tr_X = d²·s` | `CoendTrace.lean`: `coendOp`, `coendAlg`, `coend_character_identity(_one/_general)` | **formal** |
| A.2 identification coend algebra ≅ `H*`, `χ_reg` and semisimplicity, hence `Σ d_c W_c ≅ reg`, `T ≅ k·reg` as characters of `H*` | — | **not formalized** (Hopf-algebra layer) |
| A.2 irrationality splitting and the permutation-matrix lemma (`Mn = d`, `Mᵀd = n` ⇒ permutation; degrees match) | `NonPointedDegrees.lean`: `int_coeff_eq_of_irrational`, `weighted_multiplicity_is_permutation`, `degree_matching_of_trace_identity`, `kappa_dvd_of_trace_identity` | **formal** |
| A.3 general criterion: degree multiset mismatch ⇒ no trace identity, for every `k` | `no_trace_identity_of_degree_mismatch`, `no_trace_identity_of_commutative_dual` | **formal** |
| A.3 instances `Rep(S3)`, `Rep(D4)`/`Rep(Q8)`, `Rep(A4)`, `Rep(Dic3)` | `repS3/repD4/repA4/repDic3_no_trace_identity`, `repS3_rank_contradiction` | **formal** (arithmetic level) |
| A.3 `Rep(D6)`-type: degree data compatible with the identity | `repD6_survivor` | survivor (not excluded) |
| A.4 pointed Morita criterion (`J_B` simple ⇒ pointed dual rank-one extension with the same `N, κ, k`) | `RankOneReductions.lean`: `budget_defect_morita`, `budget_defect_deequivariant`, `deequivariant_parameters`, `deequivariant_trivial_of_squarefree` | arithmetic parts **formal**; the categorical statement **not formalized** |

So the non-pointed instances are formal *at the level of the degree arithmetic*; feeding them a
genuine `K` requires the not-formalized Hopf link of item A.2 (and, for A.3, the classification of
fiber functors of the given `K`).

### Front B — pointed `K`

| Item | Lean | Status |
|---|---|---|
| B.1 mixed pentagons `(ρ,g,ρ,ρ)`, `(ρ,ρ,g,ρ)` | `NearGroupMixed2.lean`: `mixed_pentagon_rgrr`, `mixed_pentagon_rrgr` | **formal** (every spherical realization) |
| B.1 group-channel component of the all-`ρ` pentagon | `pentagon_left_group` | **formal** |
| B.1 pentagons with group *output* (need new `F^{ρρρ}_g` data) | — | not formalized |
| B.1 rigidity: Frobenius–Schur sign `ν² = 1`, zigzags, `P₁₁ P'₁₁ = d⁻²` | `NearGroupDimension.lean`: `fs_sign_exists`, `fs_sign_sq`, `zigzag1/2`, `Pc_one_mul_Pic_one` | **formal** |
| B.1 completed system | `NGMixedSystem2`, `NGDimSystem` (adds `d`, `d² = N + κd`, `d` irrational, `P₁₁P'₁₁ = d⁻²`); `mixedSystem2_nonempty`, `dimSystem_nonempty` (every realization gives a solution) | **formal** |
| B.2 nonlinear contradiction on the trivial-character branch for `k ≥ 3` | — | **open**; no argument found and no solution of `NGDimSystem` with `k ≥ 3` exhibited |
| B.2 conditional pointed result | `BudgetNearGroup2.lean`: `budget_core_pointed_of_dim` (emptiness of `NGDimSystem` for `k ≥ 3`, `|G| ≥ 5`, parity ⇒ pointed budget core) | **formal**; hypothesis open |

`k = 1, 2` check: every equation of `NGDimSystem` is *proved* to hold in every spherical
realization (`dimSystem_nonempty`), so the known `k = 2` (`Z/3 + 6`) and `k = 1` examples
automatically satisfy the system; any future contradiction must use `k ≥ 3`. Since no
contradiction was found, this check is so far only this consistency statement.

### Exact frontier

* **Pointed `K` (near-group `G + kρ`):** open exactly at "`NGDimSystem G k κ` is empty for
  `k ≥ 3`, `|G| ≥ 5`, not both odd" (plus the group-output pentagons, which are not yet in the system).
  Everything downstream of that is proved (`budget_core_pointed_of_dim`).
* **Non-pointed, group-theoretical `K` with `J_B` simple:** would reduce to the pointed case;
  only the arithmetic of the reduction is formal.
* **Non-pointed `K` with a fiber functor whose dual degrees mismatch (`Rep(S3)`, `Rep(D4)`,
  `Rep(Q8)`, `Rep(A4)`, `Rep(Dic3)` types):** excluded *modulo* the Hopf link (coend algebra ≅ `H*`,
  regular character); the categorical trace identity and all arithmetic are formal.
* **Non-pointed `K` of `Rep(D6)` type, other degree-compatible types, and non-group-theoretical
  `K`:** open; no reduction.

## Round: `ROUTE_codex3.md` — rigidity, Heisenberg compression, mixed pentagons, integrated identities

**Outcome.** `budget_core_N_ge_five` (`Budget.lean`) is **still open**. It is still the only
`sorry` in the project. Every new module builds, contains no `sorry`, and depends only on
`propext`, `Classical.choice` and `Quot.sound` (checked with `#print axioms`). No existing
statement or definition was changed. `ROUTE_codex3.md`, `ROUTE_codex3_details.md` and
`codex3_exact_experiment.py` are in the project root. New library roots, in order: `NearGroupSwap`,
`NearGroupRigid`, `HeisenbergAbstract`, `NearGroupHeisenberg`, `NearGroupIntegrated`,
`NearGroupMixed`, `BudgetNearGroup`.

| Task | Content | Status |
|---|---|---|
| 1 | rigidity equations; Heisenberg compression `T ≅ ℂ^N ⊗ E`, eq. (20); mixed pentagons `(ρ,ρ,ρ,g)` and `(g,ρ,ρ,ρ)` | **formal** (for every spherical realization) |
| 1 | remaining mixed pentagons (`(ρ,g,ρ,ρ)`, `(ρ,ρ,g,ρ)`, group-output channels) | not formalized |
| 2 | spherical Fourier/reflection identities (Izumi (p1), (p7), (p8)) | **not done** |
| 3 | uniform integrated scalar identity | **shown impossible** for the trivial branch (`trivial_branch_solution`); general dichotomy and the `(6,4)` branch formal |
| 4 | system with `dim E ≥ 3`, `d` irrational ⇒ `False` | **open**; only the conditional reduction to `budget_core` for pointed `K` is proved |

### A counterexample to the plain system (`NearGroupSwap.lean`)

`NGRecouplingSystem.swap` gives the flip `L_{αβ;ij} = δ_{αj}δ_{βi}`, `P = P' = 1` and
`Q = R = Q' = R' = 0`. This solves every equation of `NGRecouplingSystem G J κ` (block `F`, its
full inverse, `U(g)`, the all-`ρ` pentagon) for every `κ`. It also works for the Heisenberg
`U` with any `dim E` (`nonempty_heisenberg`). So the requested statement "`NGRecouplingSystem`
with `dim E ≥ 3` ⇒ `False`" is **false as formalized**. Equations that see the group channels
have to be added; the next item does this.

### Rigidity (`NearGroupRigid.lean`)

* The self-duality pairing `ρ ⊣ ρ` (`nonempty_iso_rightDual`, `selfPairing`), maps to and from
  the unit (`to_unit_eq`, `from_unit_eq`), and the Frobenius rotations `rotR`, `rotL`, which are
  injective (`rotR_injective`, `rotL_injective`).
* **`Qc_one_nondeg`, `Rc_one_nondeg`**: the unit-channel pairings `Q_{1;ij}` and `R_{uv;1}` are
  non-degenerate, in every spherical realization.
* `NGRigidSystem` = `NGRecouplingSystem` + these two equations. It is realized by every
  spherical realization (`rigidSystem`), and it excludes the swap solution (`swap_not_rigid`).

### Heisenberg compression (`HeisenbergAbstract.lean`, `NearGroupHeisenberg.lean`)

* `heisenberg_basis` (abstract): a representation of the finite abelian `(K, μ)` whose
  character is `|K| k δ_{c,1}` has a basis indexed by `K × Fin k` on which `U_c` is the shift
  `(x, r) ↦ (μ x c, r)`. No inner product is used.
* `heisenberg_T_basis`, `Uc_heis`: for irrational `d` this applies to `T = Hom(ρ, ρ⊗ρ)` with
  `U(g)`. In the resulting fusion basis,
  `U(g)_{(y,s),(x,r)} = λ_g⁻¹ δ_{s,r} δ_{y, x g⁻¹}`.
* `NGHeisenbergSystem G k κ`: `NGRigidSystem G (G × Fin k) κ` together with the abelian
  operation and `U` in this form. Lemmas: `kappa_eq` (`κ = |G| k`), **`correction_compressed`**
  (eq. (20): `∑_g Q_{g;ij} U(g) R_{uv;g} = δ_{s,r} λ_{g₀}⁻¹ Q_{g₀;ij} R_{uv;g₀}`) and
  `pentagon_compressed`. `heisenbergSystem_nonempty`: every spherical realization with irrational
  `d` and `κ = N k` yields a solution.

### Mixed pentagons (`NearGroupMixed.lean`)

* `W(g) = F^{ρρg}_ρ` (`Wc`) and **`mixed_pentagon_rrrg`**:
  `∑_m L_{uv;im} W(g)_{mj} = ∑_{a,b} W(g)_{ua} W(g)_{vb} L_{ab;ij}`.
* `V(g) = F^{gρρ}_ρ` (`Vc`) and **`mixed_pentagon_grrr`**:
  `∑_{v'} L_{uv';ij} V(g)_{vv'} = ∑_{a,m} V(g)_{ai} V(g)_{mj} L_{uv;am}`.
* In both pentagons the group channels drop out, because `Hom(g ⊗ h, ρ) = 0` and
  `Hom(ρ, g ⊗ h) = 0` (`hom_tensor_K_to_rho`, `hom_rho_to_tensor_K`). `W(g)` and `V(g)` are
  non-degenerate (`Wc_nondeg`, `Vc_nondeg`).
* `NGMixedSystem G k κ` = `NGHeisenbergSystem` + `W`, `V`, their non-degeneracy and both
  pentagons. `mixedSystem_nonempty` shows every realization yields a solution.
* Not formalized: the pentagons `(ρ,g,ρ,ρ)` and `(ρ,ρ,g,ρ)`, pentagons with group outputs, and any
  rigidity relation tying the entries to `d` (for example `P_{11}P'_{11} = d⁻²`).

### Integrated identities (`NearGroupIntegrated.lean`)

* **`integrated_dichotomy`**: take a rational linear system `A v = b₀ + t b₁` with a complex
  solution at an irrational `t`. Then `A v = b₀` and `A v = b₁` both have rational solutions.
  **`integrated_certificate`**: so integrated (linear, rational) identities exclude an
  irrational `t = 1/d` **exactly when** some rational left null vector `y` of `A` has
  `(y·b₀, y·b₁) ≠ 0`.
* `z6_branch_t`, **`z6_branch_false`**: for the `(6,4)` character branch `(1,5,2,4)`, the four
  diagonal equations force `t = -2`, which contradicts `d² = 24d + 6`. This is the consultant's
  Gröbner computation, formalized.
* **`trivial_branch_solution`**: for the all-trivial-character branch, every `k ≥ 1` and every
  `d > 0`, there is an explicit `S₄`-symmetric tensor that satisfies both families of
  integrated diagonal equations. It is non-negative when `d ≥ 3k`. So **no** integrated
  diagonal identity excludes the trivial branch, for any `k`. This means the uniform scalar
  identity `Σ_branch (…) = poly(d, N, k)` that Task 3 hoped for cannot exist in that form.
  Excluding the trivial branch needs non-linear (non-integrated) information.

### Connection to the budget core (`BudgetNearGroup.lean`)

* `budget_core_pointed_of_heisenberg` and `budget_core_pointed_of_mixed`. These assume
  hypothesis `H`: no `NGHeisenbergSystem` (resp. `NGMixedSystem`) exists with `k ≥ 3`,
  `|G| ≥ 5`, and `|G|, k` not both odd. Under `H`, the hypotheses of `budget_core_N_ge_five`
  with pointed `K` give `False`. `H` itself is **not** proved. To our knowledge the
  non-existence of near-group categories `G + |G|k` with `k ≥ 3` is open in the literature.
  The file does not import `Budget.lean`.

### What would close Task 4

A proof of `H` for `NGMixedSystem`. Two caveats:

* The swap counterexample shows that the rigidity equations are essential.
* The trivial-branch solution shows that integrated linear identities alone cannot do it.

The next steps would be the remaining mixed pentagons and the spherical Fourier/reflection
identities, followed by a non-linear argument on the trivial branch.


## Round: `ROUTE_codex2.md` — abelian reduction, `a_Z ≤ 2` categorically, the near-group recoupling system

**Outcome.** `budget_core_N_ge_five` (`Budget.lean`) is **still open** and is still the only
`sorry` in the project. Every new file builds (`lake build` on each new module), contains no
`sorry`, and every new theorem depends only on `propext`, `Classical.choice`, `Quot.sound`
(checked with `#print axioms`). No existing statement or definition was changed.
`ROUTE_codex2.md` is in the project root. New library roots: `BudgetPointed`, `CentreInventory`,
`CentreDataEvenInventory`, `NearGroupPentagon`, `NearGroupBeta`, `NearGroupSystem`.

| Task | Content | Status |
|---|---|---|
| 1 | pointed `K` in the budget setting is abelian (`d` always irrational) | **formal** |
| 2 | `a_Z ≤ 2`, `a_Z = 2 ⇒ b_Z = k` categorically; unconditional inventory | **formal** |
| 3 | fusion bases, block `F = (P Q; R L)` + full inverse, `U(g)`, eq. (16), all-`ρ` pentagon (19)+(20) | **formal** (for every spherical realization) |
| 4 | no solution with `dim E ≥ 3` | **open**; partial identities below |

### Task 1 — the abelian-pointed reduction (`BudgetPointed.lean`)

* `SphericalRealization.dimS_not_rational_of_kappa_eq`: if `κ = N k` with `N, k ≥ 1` then
  `d = dim X` is irrational (`(Nk)² + 4N` lies strictly between `(Nk)²` and `(Nk+2)²` and is not
  `(Nk+1)²` by parity). No FP-dimension input.
* `budget_pointed_comm`: under the hypotheses of `budget_core_N_ge_five` (`k ≥ 3`, `N ≥ 5`), a
  pointed integral part `K` is an **abelian** group (spherical Izumi, `pointed_comm_of_irrational`).
* `budget_pointed_gram`: the centre data then satisfy `UᵀU = N I + J`.

### Task 2 — `a_Z ≤ 2` categorically (`CentreInventory.lean`, `CentreDataEvenInventory.lean`)

* **`centre_simple_a_le_two`**: for every simple `Z` of the Drinfeld centre whose forgetful image
  contains some `g ∈ K` (pointed `K`, irrational `d`): `a_Z = ∑_{c∈K} [FZ : c] ≤ 2`, and
  `a_Z = 2 ⇒ N·[FZ : X] = κ` (i.e. `b_Z = k`). Proof (direct adjunction argument, no positivity):
  the algebra `End I(g)` is analysed through the adjunction isomorphism; the absorption maps give
  elements `U_x` (`Ue`, a genuine representation of `K` after normalisation by Izumi's characters),
  the idempotents `P_k = N⁻¹ ∑_x χ_k(x)⁻¹ U_x` (`Pk_idem`, `sum_Pk`) have normalised trace `1/N`
  (`tau_Pk`), so each image has integral part `2` and `X`-part `k` (`ranks_of_tau`, `rk_split`);
  `Z` embeds in one of them.
* **`centreDataEven_inventory_unconditional`**: in the budget setting (`κ = N k`, pointed `K`)
  there are centre data `D` with `D.IsGram`, `D.k = k`, and for every `g ∈ K`: all `[FZ : g] ≤ 1`,
  exactly two singletons through `g` with `X`-multiplicities summing to `k`, and exactly `N − 1`
  pairs through `g`. This is the `AbelianInventory` conclusion with its hypothesis discharged.

### Task 3 — the near-group recoupling data (`NearGroupPentagon.lean`, `NearGroupBeta.lean`, `NearGroupSystem.lean`)

All statements are about an arbitrary spherical realization of a rank-one extension with pointed
`K` (`ρ ⊗ ρ = ⊕_g g ⊕ κρ`) and an arbitrary choice of composition-dual bases; no positivity.

* `NGBasis`, `stdBasis` (existence), `card_J` (`|J| = κ`), `tBasis` (a linear basis of
  `T = Hom(ρ, ρ⊗ρ)`), `trH_eq_sum` (trace formula on `T`).
* Recoupling coefficients `Lc, Qc, Rc, Pc` (block `F = F^{ρρρ}_ρ`), `Lic, Qic, Ric, Pic`
  (`F⁻¹`, computed with `α⁻¹`), mixed matrix `Uc g = F^{ρgρ}_ρ`. Expansion lemmas `expand_in`,
  `expand_out`, `expand_g`, `expand_right`, `expand_left`, `scS_right`, `scS_left`.
* **Full inverse**: the eight block identities `inv_mul_LL/GL/LG/GG` (`F⁻¹F = 1`) and
  `mul_inv_LL/GL/LG/GG` (`FF⁻¹ = 1`).
* **`all_rho_pentagon`** (eq. (19) with the correction (20) in the form
  `∑_g Q_{g;ij} U(g)_{wℓ} R_{uv;g}`):
  `∑_{αβγ} L_{αβ;ij} L_{γw;βℓ} L_{uv;αγ} + ∑_g Q_{g;ij} U(g)_{wℓ} R_{uv;g} = ∑_η L_{uη;jℓ} L_{vw;iη}`.
* `U(g)` and Izumi's conjugation: `Uc_eq` (`U(g)` is the matrix of `t ↦ t ≫ γ_g⁻¹` on `T`),
  `trace_Uc` (`tr U(g) = tr_T γ_g⁻¹`), `Uc_mul` (the normalised `λ_g U(g)` multiply as `K`),
  `Uc_unit` (`U(1) = λ_1⁻¹ I`), `trace_Uc_unit` (`tr U(1) = κ/λ_1`), and for irrational `d`
  `trace_Uc_ne_unit` (`tr U(g) = 0`, `g ≠ 1`).
* **Eq. (16)** (`NearGroupBeta.lean`): `betaM g k = F^{gρk}_ρ` (gauge invariant),
  `mixed_relation`, the structural identity `theta_gam` (the `(ρ, g, ρ, k)` pentagon with group
  output), the shift law `trH_mu_mul_betaM`, and **`charN_mul_betaM`**: the `(ρ, g, ρ)` mixed
  entry with group output `k` (Izumi's normalised `χ_k(g)`) and the `(g, ρ, k)` entry are inverse,
  `χ_k(g)·β(g,k) = 1`. Consequently `charN_mul_right`: `χ_{xk}(g) = χ_x(g) χ_k(g)`, so with
  `chi_mul` the pairing is a **bicharacter**. (This is ROUTE_codex2's statement that the two
  occurrences of `β` coincide; in our normalisation one is the inverse of the other because the
  two mixed matrices are read in opposite directions.)
* **`NGRecouplingSystem G J κ`** (`NearGroupSystem.lean`): the above equations as plain complex
  data (blocks of `F`, `F⁻¹`, `U`, the eight inverse identities, `U(1)` scalar,
  `tr U(g) = 0` for `g ≠ 1`, the all-`ρ` pentagon), and **`recouplingSystem`**: every spherical
  realization of a near-group ring with irrational `d` and any fusion basis yields one, with
  `|J| = κ` (`recouplingSystem_nonempty`). These are *necessary* conditions: the remaining mixed
  pentagons are not included, so non-emptiness of the system does not construct a category.

Not formalized: the compressed Heisenberg form of (20) (`δ_{r,s} Q_{y−x;ij} R_{uv;y−x}`) in the
basis `T ≅ ℂ^G ⊗ E`; the formal content of (20) is the uncompressed `∑_g Q U(g) R` together with
the facts on `U(g)` listed above.

### Task 4 — the bound: partial identities

* `pentagon_contracted` (for realizations) and `NGRecouplingSystem.pentagon_contracted`
  (algebraic): tracing (19) over `w = ℓ`, every group channel except the unit vanishes:
  `∑_ℓ ∑_{αβγ} L_{αβ;ij} L_{γℓ;βℓ} L_{uv;αγ} + (κ/λ_1) Q_{1;ij} R_{uv;1} = ∑_{ℓ,η} L_{uη;jℓ} L_{vℓ;iη}`.
* `NGRecouplingSystem.trace_U_one`, `NGRecouplingSystem.trace_inv_mul`
  (`tr(F⁻¹F) = |G| + κ²`).
* No contradiction for `dim E ≥ 3` was obtained. As ROUTE_codex2 (Lemma 3) explains, the quadratic
  equations alone cannot bound `k`; the cubic pentagon (19) is the place where a bound must come
  from, and the identities above are the contractions of (19) available so far. The precise
  remaining algebraic problem is: show that `NGRecouplingSystem K J κ` together with the remaining
  mixed pentagons and the centre data has no solution when `κ ≥ 3|K|`.


## Round: the structural route of `ROUTE_codex1.md` — induction Gram matrix, abelian inventory, spherical Izumi

**Outcome.** `budget_core_N_ge_five` (`Budget.lean`) is **still open** and is still the only
`sorry` in the project. `lake build` succeeds; every new theorem depends only on `propext`,
`Classical.choice`, `Quot.sound` (checked with `#print axioms`). No existing statement or
definition was changed. `ROUTE_codex1.md` is in the project root. The steps were executed in the
requested order; status per step:

| Step | Content | Status |
|---|---|---|
| 1 | eq. (1): induction Gram matrix for every spherical realization | **formal** |
| 2a | `UᵀU = N I + J` for abelian pointed `K` | **formal** |
| 2b | `a_Z ≤ 2` | **not derivable from (1)** (formal witness); informal categorical proof only |
| 2c | uniform inventory | **formal, conditional on 2b** |
| 2d | moment problem with exact inventory | exploratory only; no uniform contradiction |
| 3 | spherical Izumi identity (8); `G` abelian, `A ≅ reg`, `T ≅ k·reg` | **formal** (for irrational `d`) |
| 4 | `dim E ≤ 2` from the reduced pentagon | **open**; no identity found |
| 5 | stretched HI test `(361, 4)` | **undecided**; no contradiction with project constraints |

### 1. New formal results (library roots, no `sorry`)

* `InductionGram.lean` (step 1, categorical): `finrank_induction_hom`, `gram_list`. For every
  spherical realization and every finite list of centre simples `Z` decomposing `I(c)`,
  `∑_Z [F Z : c][F Z : e] = dim Hom(F I(c), e) = ∑_i ∑_m N_{c i}^m N_{i* m}^e`, using
  `F I(V) = ⊕ S_iᘁ ⊗ V ⊗ S_i` (`forget_induction_obj`).
* `RankOneGram.lean` (step 1, evaluation): `gramRHS`, `AK`; for a rank-one extension
  `gramRHS_KK` (`[F I(c):e] = A^K_{c e} + d_c d_e`), `gramRHS_KX` (`= κ d_c`),
  `gramRHS_XX` (`= 2N + κ²`), i.e. `U b = κ d` and `bᵀ b = 2N + κ²`.
  `CentreDataEven.IsGram` records the unaggregated branching multiplicities `[F Z : c]` of the
  centre data as a proved property; `CentreDataEvenGram.lean`: `centreDataEven_exists_gram`
  (the existing centre-data construction, plus `D.IsGram`; existing structures unchanged).
* `RankOneGram.lean` (step 2a): `gram_pointed_comm` (`∑_Z [FZ:c][FZ:e] = N δ_{ce} + 1`, i.e.
  `UᵀU = N I + J`), `sum_a_le_pointed_comm` (`∑_Z a_Z ≤ N(N+1)`),
  `SphericalRealization.N_dual_self_of_pointed`.
* `AbelianInventory.lean` (step 2c): `Inventory.row_identities`, `column`, `pair_card`,
  `singleton_sum`; `CentreDataEven.inventory`: **if** `a_Z ≤ 2` and (`a_Z = 2 ⇒ b_Z = k`),
  then every `g ∈ K` lies in exactly two singletons `g + b X`, `g + (k − b) X`, and in `N − 1`
  pairs `g + h + kX`. `Inventory.not_forced` (step 2b): an explicit integer configuration for
  `N = 3, k = 3` satisfies every identity of (1) and has some `a_Z = 3`; hence **`a_Z ≤ 2` is not
  a consequence of eq. (1)** and needs genuinely categorical input.
* `TraceDecomp.lean`: `sc_trR_eq_sum`: `tr(f) = ∑_i d_i · Tr(g ↦ g ≫ f on Hom(S_i, A))`.
* `AbstractIzumi.lean` (step 3, abstract part): `izumi_multiplicities`, `izumi_comm`,
  `izumi_orth`, `izumi_column`, `izumi_trace`, `izumi_dvd`.
* `IzumiCategorical.lean` (step 3, categorical part, **new this round**):
  - `gam_comp`: the conjugations `γ_c = X ◁ λ_c⁻¹ ≫ α⁻¹ ≫ ρ_c ▷ X` (from `c ⊗ X ≅ X ≅ X ⊗ c`)
    compose projectively: `γ_e ≫ γ_c = s · γ_{ec}`.
  - `gamN_comp`, `gamN_unit`: after normalising on the line `Hom(𝟙, X ⊗ X)`, an honest action.
  - `trR_gam_eq_zero`: `tr(γ_c) = 0` for `c ≠ 1` (right partial trace factors through
    `Hom(𝟙, c) = 0`).
  - `character_identity`: `∑_{h∈K} χ_h(c) + d · tr U(c) = d² δ_{c,1}` (eq. (8)).
  - **`pointed_comm_of_irrational`**: pointed `K`, irrational `d` ⇒ `K` abelian.
  - `sum_chi_eq` (`A ≅ reg`) and `trace_U_eq` (`tr U(c) = κ δ_{c,1}`, i.e. `T ≅ k·reg`).
  - `CentreDataEven.gram_pointed`, `sum_a_le_pointed`: eqs. (2)–(3) for **every** pointed `K`
    (the commutativity hypothesis is discharged).

  Consequence: the non-abelian pointed cases (generalized quaternion, `S₃`, the non-abelian
  groups of order 12, …) are excluded uniformly: a spherical realization with such a `K` and
  irrational `d` does not exist. (In the `budget_core` setting `κ = N k`, `k ≥ 3`, `d` is always
  irrational: `d = (Nk + √((Nk)² + 4N))/2`, and `(Nk)² + 4N` lies strictly between `(Nk)²` and
  `(Nk + 2)²` and is not `(Nk + 1)²` by parity, so it is not a square — informal remark.) The theorem is stated for realizations and has not yet been threaded into
  `budget_core_N_ge_five`, because that statement is phrased through `CentreDataEven` data that
  already abstract away the group law.

### 2. Informal mathematics (not machine-checked)

* **`a_Z ≤ 2` and `a_Z = 2 ⇒ b_Z = k`** (step 2b). Sketch using only `Z(C)`: the `K`-part of
  `End(I(g))` contains the twisted group algebra `ℂ^θ[C_G(g)]`; the trace formula
  `Tr_{Z(C)}(f) = D · tr_C(f̂_1)` gives `dim(e I(g)) = D m / |C(g)| = m (2 + k d)` for a primitive
  idempotent `e`, which bounds the `K`-content of each summand by twice its block size. The same
  computation yields `T ≅ k·reg`. Formalizing it needs the `End(I(g))` algebra structure in the
  centre library, which does not exist yet; the route via `B = 1 ⊕ V` and `Z(C)_B ≃ Z_K(C)` needs
  module categories, also absent.
* **Moment problem with the exact inventory** (step 2d). With singletons `g + b_g X`,
  `g + (k − b_g) X` and pairs `g + h + kX`, the weights are explicit: put `δ_g = b_g − k/2`.
  The `a > 0` part of the `w`-mass is at most `(N − 1)k²/2` (singletons contribute `δ_g²`, pairs
  `0`); the pure-`X` mass is `2N + k²(N² − 1)/2 − 2∑δ_g² ≥ 2N + k² N(N − 1)/2`. With free twists
  on the pure-`X` part, the weak-duality certificates of earlier rounds improve by only `O(1/N)`.
  **No uniform contradiction**; the frontier is not changed by the inventory alone.
* **ENO on singletons**: the integrality of `D / dim Z` for `Z = g + bX` forces
  `b ∈ {0, k/2, k}` except along sparse arithmetic families (e.g. `k = N + 3, b = 1`). For odd
  generic `k` every `g` lifts to an invertible of `Z(C)`. A Tannakian lift of all of `G` would,
  after de-equivariantization, give a rank-2 fusion category with `M² = 1 + k√N M`, impossible by
  Ostrik's rank-2 classification for `k ≥ 3`. This needs the existence of a Tannakian lift, which
  is not proved.

### 3. Step 4 (research target `dim E ≤ 2`)

Not achieved. Working from the four-`X` pentagon with fusion bases and composition-dual bases
(no adjoints), step 3 gives `T = Hom(X, X ⊗ X) ≅ k·reg` as a `K`-representation (formal),
i.e. `T ≅ ℂ[K] ⊗ E` with `dim E = k`. The pentagon components through `X ⊗ X ⊗ X ⊗ X → X` then give
cubic relations on `E` (the analogues of Izumi's (p1)–(p10)). I did not find an
alternating/antisymmetrizer identity on `E^{⊗3}` that bounds `dim E`; in the `C*` setting the
known examples have `dim E ∈ {0, 1, 2}` (`Z/3 + 6` has `k = 2`), and bounding `dim E` in general
is an open problem in the literature (Evans–Gannon, Izumi). Nothing was formalized for this step.

### 4. Step 5 (stretched Haagerup–Izumi test, `(N, k) = (361, 4)`)

`papers/HaagerupIzumi_2609.25185.tex` (around lines 2239–2270) constructs the generalized HI
categories only for groups of **odd** order; a generalized HI category with
`A = (Z/2)² × Z/19` is not known to exist. At the fusion level, `α_h` is central iff
`h ∈ A[2]`, so `H = (Z/2)²` is the only candidate. If a central Tannakian lift of `H` existed,
de-equivariantization would give `ρ̄² = 1 + 4 ∑ ᾱ ρ̄` over `Z/19` (stretched HI with `r = 4`), whose
relative centre is a near-group datum with `(N, k) = (361, 4)`. All constraints proved in this
project are satisfied by the resulting data (in particular the Tannakian `Rep(Z/19)` lift forces
`b = 0` on `H_Ω`, consistent with the inventory). **Undecided:** neither a construction nor an
obstruction was found. Note `G = Z/19 × Z/19` is abelian, so step 3 does not exclude it.

### 5. Frontier

`budget_core_N_ge_five` remains open. For pointed `K` it now reduces to **abelian** `G` with
`T ≅ k·reg` (formal), eqs. (1)–(3) (formal), and the inventory under the unproved `a_Z ≤ 2`.
The decisive missing pieces are (i) a formal proof of `a_Z ≤ 2` (categorical, step 2b) and
(ii) a pentagon bound on `dim E` (step 4). Non-pointed `K` has no reduction to near-groups.



## Round: odd `N` with even `k` — indicator congruences, separation by twist order, the `p`-part

**Outcome.** `budget_core_N_ge_five` (`Budget.lean`) is **still open** and is still the only
`sorry` in the project. `lake build` succeeds, and every new theorem depends only on `propext`,
`Classical.choice` and `Quot.sound` (checked with `#print axioms`). No new `(N, k)` pair was closed.
The arithmetic levers of task item A are now formal theorems (§1). The exploratory search (§3)
shows that for `(5, 8)` they do not exclude the case, even together with the Dong–Lin–Ng Galois
symmetry of the twists.

### 1. New formal results (all in the library roots, no `sorry`)

* `IndicatorCongruence.lean` (task A, first bullet):
  - `root_sub_one_eq_mul`, `multiset_sum_sub_card_eq_mul`, `trace_sub_finrank_eq_mul`: an
    endomorphism of order dividing `n` has trace `≡` dimension modulo `(1 − ζ_n)`, with an
    algebraic-integer quotient.
  - `SphericalRealization.fsInd_sub_finrank_eq_mul`:
    `ν_n(i) − α_n(i) = (1 − ζ_n) y`, where `y` is an algebraic integer and
    `α_n(i) = dim Hom(𝟙, S_i^{⊗ n})`.
  - `prime_dvd_of_eq_one_sub_mul`: `(1 − ζ_{p^(b+1)}) ∩ ℤ = pℤ`.
  - `SphericalRealization.fsInd_congr_of_int`: if `ν_{p^(b+1)}(i) = m ∈ ℤ`, then
    `p ∣ m − α_{p^(b+1)}(i)`.
  - *Correction to the request:* for `b ≥ 1`, a `p^(b+1)`-th root of unity is not `≡ 1` modulo
    `(1 − ζ_p)` (for example `1 − i` is not divisible by `2`). The correct modulus is
    `(1 − ζ_{p^(b+1)})`. Its intersection with `ℤ` is still `pℤ`, so the integer form is
    unaffected.
* `CentreDataEvenShare.lean`: `centreDataEven_exists_share` repeats the assembly of
  `centreDataEven_exists_fs`, taking `Z(K)` from `twist_mem_integralPart_twists`. The resulting
  data also record **twist sharing**: there is `MK ∣ M` such that every prime divisor of `MK`
  divides `N`, `MK` kills every twist of `Z(K)`, and every centre simple with `a_Z ≠ 0` has a
  twist of `Z(K)`.
* `OddTwoPart.lean` (task A, second bullet; forced modulus):
  - `CentreDataEven.nu_X_eq_dim_of_twist_pow` (**forced modulus**): if `n` kills every twist,
    then `ν_n(X) = d_X`. `SphericalRealization.dimS_mem_adjoin_of_twist_pow` then gives
    `d_X ∈ ℚ(ζ_n)`.
  - `CentreDataEven.pure_moment`: if every simple with `a_Z ≠ 0` has `θ_Z^m = 1`, then for
    `m ∣ j`, `(2d − κ)(ν_j(X) − d) = ∑_{a_Z = 0} (θ_Z^j − 1) b_Z²`.
  - `SphericalRealization.exists_oddN_twoPart`: for **odd `N`** such an `m` exists and is
    **odd** (Cauchy for `Z(K)`). Every simple whose twist has even order is pure-`X`, and the
    moments at multiples of the odd part of `M` see only pure-`X` simples.
* `SqrtUnramified.lean`: `not_sq_eq_of_not_dvd` and `not_sq_eq_of_mem_adjoin`. If `p ∥ s` and
  `p ∤ m`, then `s` has no square root in `ℚ(ζ_m)`. The proof uses Mathlib's
  `ramificationIdx_eq_of_not_dvd`, which says `p` is unramified, together with primariness of `P²`.
* `PurePartGalois.lean` (the Galois element `σ_u` with `u ≡ 1` modulo a part of `M`):
  - `CentreDataEven.pure_moment_conj`: assume twist sharing for `m`, `m ∣ j ∣ M`, that `ν_j(X)`
    is a sum of `j`-th roots, and that `d_X ∉ ℚ(ζ_j)`. Then some `u ≡ 1 (mod j)` coprime to `M`
    satisfies `∑_{a_Z = 0} (θ_Z^j + θ_Z^{ju} − 2) b_Z² = −(κ² + 4N)`. The automorphism `σ_u`
    fixes `ℚ(ζ_j)`, hence `ν_j(X)`, and exchanges `d` and `κ − d`.
  - `SphericalRealization.exists_pPart_identity` (**any `N`**): for a prime `p ∣ s` with
    `p ∤ N`, take `j` to be the prime-to-`p` part of `M`. Then the hypotheses of
    `pure_moment_conj` hold, so the identity holds; this is the separation by the primes of `s`
    not dividing `N`, which task item B asked for. It applies to `(361, 4)` with `p = 5`.

### 2. What the levers give (informal consequences, checked by hand)

* **The `p`-part trace identity.** Averaging `pure_moment_conj` over `Gal(ℚ(ζ_M)/ℚ(ζ_j))` gives
  `∑_{a_Z=0} (1 − T(θ_Z^j)) b_Z² = (κ² + 4N)/2`, where `T` is the normalized trace on
  `μ_{p^v}`: `T(1) = 1`, `T = −1/(p−1)` at order `p`, and `T = 0` at higher orders. Let
  `A = ∑_{a_Z > 0} (b_Z − k a_Z/2)²`; the unit and `V` alone give `A ≥ k²/2`. We have
  `A + ∑_{a_Z = 0} b_Z² = 2N + κ²/2` and `A = −∑_{a_Z=0} T(θ_Z^j) b_Z²`. Together these give
  `p · k²/2 ≤ 2N + κ²/2`, i.e. **`p ≤ N² + 4N/k²`** for every prime `p ∣ s` with `p ∤ N`.
  This criterion was compared with the first-moment criterion over `5 ≤ N ≤ 300`,
  `3 ≤ k ≤ 60` (exploratory script). It excludes **no** pair that the first-moment criterion
  leaves open, so it was not formalized as a separate exclusion.
* **The 2-part for odd `N`.** If `√s ∈ ℚ(ζ_{M_odd})`, that is `s ≡ 1 (mod 4)` (as for `(5, 8)`
  and `(361, 4)`, where `s = 5`), no Galois element fixing the odd part moves `√s`. Then
  `W₂ = ∑_{a_Z=0} (θ_Z^{M_odd} − 1) b_Z²` is rational, and integrality of `ν_{M_odd}(X)` gives
  `c s ∣ W₂` (and `2cs ∣ W₂` when `c`, `κ` are even). For `(5, 8)` this reads
  `45 ∣ ∑_{θ_Z^{15} = −1, a_Z = 0} b_Z²`, which the recorded candidates satisfy (`630 = 14·45`).
  This is a consequence of the integrality constraints already used in the exact search, so it
  removes nothing there.
* All levers formalized this round follow from (i) `ν_j(X) ∈ ℚ(ζ_j)` and integrality, (ii) twist
  sharing, (iii) the moment identities and (iv) the Galois action on `ℚ(ζ_M)`. The exact
  integral search of earlier rounds already imposed (i)–(iv). So these levers **do not shrink the
  exploratory frontier**. They make the constraints that the search used available in Lean.

### 3. Exploratory: the Dong–Lin–Ng Galois symmetry of the twists (NOT machine-checked)

For a modular category, the Galois permutation `σ̂` satisfies `θ_{σ̂ Z} = σ²(θ_Z)` (Dong–Lin–Ng,
congruence property; the central charge of a Drinfeld centre is trivial). Together with the proved
action on types, `(a, b) ↦ (a, ka − b)` when `σ` moves `√s` (`exists_galois_ab_perm`), this gives:
(i) the square masses `m(ω) = ∑_{θ_Z=ω} b_Z²` are invariant under `ω ↦ ω^{u²}`. This holds because
`∑(ka − b)² = ∑ b²` on each twist class, by the class mass identities. Equivalently, every moment
`∑_Z b_Z² θ_Z^j` lies in the compositum of the quadratic subfields of `ℚ(ζ_M)`.
(ii) The `a > 0` types at `θ^{u²}` are the image of those at `θ`. This theorem rests on the
congruence subgroup property and was **not** formalized. It is the only constraint found this
round that rejects a previously recorded `(5, 8)` candidate: in that candidate, twist exponents
`24` and `6` carry `a > 0` multisets of different sizes.

`scripts/dln_structure.py` adds (i) to the moment search (`integral_program.DLN = True`) and
(ii) to the structure search. An optional `ansatz` flag restricts to the pairs-only ansatz.
Results for `(5, 8)`, `K = Vec_{ℤ₅}` (`Z(K) = D(ℤ₅)`), twist modulus `n = 30`:

* **All four branches `(ε, ν₂(X)) ∈ {±1}²` remain feasible.** The search finds integer data
  satisfying every implemented constraint: all moments, integrality, indicator congruences, twist
  sharing, the Galois action on types, DLN symmetry, and `V`-row Verlinde integrality up to
  `m = 8`. Raw output: `scripts/frontier_data/dln_5_8_n30.txt`. Example for `(ε, ν₂) = (1, 1)`:
  `a > 0` types `(1,0)×1, (1,1)×6, (1,4)×4, (1,7)×6, (1,8)×1, (2,8)×8`, all at twists of order
  `1` or `5`, and pure-`X` mass `670`. Square masses by twist exponent mod 30:
  `0:339, 4:48, 6:194, 9:126, 10:24, 12:164, 14:48, 15:63, 16:48, 18:164, 20:24, 21:126, 24:194, 26:48`.
  The `a > 0` multisets per exponent are
  `0: (1,0),(1,8),(2,8)⁴`; `6, 24: (1,1),(1,4)²,(1,7),(2,8)`; `12, 18: (1,1)²,(1,7)²,(2,8)`.
  These are invariant under `e ↦ 19e` and `φ`.
* With the pairs-only ansatz as well, all four branches are still feasible
  (`scripts/frontier_data/dln_5_8_n30_ansatz.txt`). Those configurations, however, contain no
  `(2, 8)` simple. For pointed `K`, Ostrik's theorem forces such simples (see the corrections in
  an earlier round), so the ansatz configurations are not valid; the non-ansatz configurations
  above contain eight `(2, 8)` simples.
* `n = 150`, which includes the twisted `Vec_{ℤ₅}^ω` centres: the first branch did not finish
  within 45 minutes, so the status there is unknown. Twisted `ω` is also excluded informally by
  the fiber-functor argument of the previous round.

### 4. Items B, C (not completed)

* **B (even `N`, pointed, `T = 2`).** `exists_pPart_identity` is the separation by twist order
  for even `N` (primes of `s` not dividing `N`). By §2 it gives nothing beyond the first-moment
  criterion. The Pell-type families of the previous round (small `s`) are unaffected, since every
  prime of `s` there is small. No new pointed case was closed.
* **C (non-pointed `K`).** Not formalized. That `Hom(X, − ⊗ X)` is a fiber functor and that
  `K ≃ Rep(H)` (Tannakian reconstruction of a semisimple Hopf algebra from a fiber functor on a
  fusion category) is not in Mathlib or in this project. Formalizing it would mean building
  coend/reconstruction theory for the project's `SphericalRealization` interface. The identity
  `t₂ = Tr(S_H)` and the Kashina–Sommerhäuser–Zhu constraints depend on it. Without it, the only
  available facts for non-pointed `K` are `|t₂| ≤ N` and the parity of `t₂`.

### 5. Surviving parameter set (task item D)

`budget_core_N_ge_five` is open for `N ≥ 5`, `k ≥ 3`, `N` and `k` not both odd, except for the
pairs excluded by the first-moment criterion, the `t₂`-moment criterion (pointed `K`), the
self-dual pointed case, and the specific certificates of earlier rounds. Within that set:

* **Odd `N`, even `k`** (`t₂ = 1` forced). The new levers give no further exclusion. Every pair
  satisfies `H(s)/√s ≲ N`. The minimal open examples are `(5, 8)` and `(361, 4)` (`s = 5`). Others
  in the earlier LP frontier include `(9, 4)`, `(9, 12)`, `(11, 4)`, `(11, 6)`, `(11, 14)`,
  `(15, 16)`, `(15, 18)`, `(17, 16)`, `(17, 20)`, `(21, 4)`, `(21, 24)`, `(23, 10)`, `(23, 26)`,
  `(25, 4)`, `(25, 6)`, `(25, 8)`, `(25, 28)`, …
  - Counterexample candidates for the implemented constraint system: the `(5, 8)` data of §3
    (exploratory, `n = 30`, untwisted `D(ℤ₅)`). Not tested: full `S`-matrix reconstruction of
    `Z(C)`, Verlinde integrality for all pairs of simples, and associativity (`F`-symbols) of `C`.
* **Even `N`, pointed `K` with `T = 2`** (cyclic or generalized quaternion `G`): the Pell-type
  families of the previous round, unchanged (e.g. `(6,4)` for `ℤ₆`, `(8,11)`, `(8,12)`,
  `(10,12)`, `(12,3)`, `(12,4)`, `(12,5)`, `(12,15)`, `(14,8)`, `(14,17)`, `(16,·)`).
* **Even `N`, pointed `K` with `2 < T < N`**: as in the previous round's table.
* **Non-pointed `K`** (only possible for `N ≥ 6`, e.g. `Rep(S₃)`-type at `N = 6`, `Rep(A₄)`,
  `Rep(D₁₂)` at `N = 12`): open in general. Only `|t₂| ≤ N` and parity are available.


## Round: uniform exclusions — `N = 3` and `N = 4` for every `k`, pointed `K`

**Outcome.** `budget_core` is now **proved for `N = 2, 3, 4` and every `k ≥ 3`**. The open part is
the new statement `budget_core_N_ge_five` (`Budget.lean`), the same claim with `N ≥ 5`; it is the
only `sorry` in the project. `lake build` succeeds. Every new theorem depends only on `propext`,
`Classical.choice` and `Quot.sound` (checked with `#print axioms`). No value of `k` is
enumerated in any of the new proofs: each is a finite kernel check over local coordinate tuples
(independent of `k`) plus polynomial inequalities proved for all `k`.

### 1. New formal results (all in the library roots, no `sorry`)

* `PointedUniform.lean` (any `N`, any `k`):
  - `false_of_tMoment`: **the `t₂`-moment criterion.** If every integer value of
    `t₂ = ∑_{c≠X} d_c ν₂(c)` is `≥ t₀` and `4N + (N² − 1)k² < H(s) f (k t₀ − 2)`, there are no even
    centre data. The functional is `−ε (H(s)/s) T(ξ² h)` (Gauss bound applied to `ξ²`); its value
    on the moments is `H(s) f (k t₂/2 − ν₂(X))`.
  - `rankOneN_eq_card_of_pointed`: pointed `K` ⇒ `N = |K|`.
  - `t_two_eq_card_of_pointed`: pointed `K` ⇒ `t₂ = T :=` number of self-dual `c ≠ X`
    (`= #{g ∈ G : g² = 1} = 1 + #involutions` for `K = Vec_G^ω`). Uses
    `fsInd_two_eq_one_of_coeff_one` for every self-dual `c` (absorption `c ⊗ X ≅ X`).
  - `two_le_card_selfDual_of_pointed`: pointed `K`, `N` even ⇒ `T ≥ 2` (parity of `t₂` plus
    `T ≥ 1`).
  - `no_sphericalRealization_pointed_of_tMoment` (criterion with `t₀ = T`) and
    `no_sphericalRealization_pointed_even_of_tMoment` (`N` even, `t₀ = 2`).
* `PointedN4.lean`: **`no_sphericalRealization_N4`** — `N = 4` is excluded for every `k ≥ 3`.
  `K` is pointed (`N ≤ 4`), so `t₂ ∈ {2, 4}`. With `16(k² + 1) = f² s`:
  - odd primes of `s` divide `k² + 1`, so they are not `3` or `7`
    (`prime_ne_three_seven_of_dvd`); hence `s ∈ {2, 5, 10}` or `s` has a prime factor
    `p ≥ 11` (`squarefreePart_N4_cases`);
  - `p ≥ 11` ⇒ `H(s)² ≥ 9s` (`sqrtCost_sq_ge_nine_mul`, from `s ≤ H(s)²`, `le_sqrtCost_sq`) ⇒ the
    `t₂`-moment criterion with `t₀ = 2` for every `k ≥ 3` (`n4_ineq_gauss`);
  - `s = 2, 5, 10`: one bound-form certificate each (`certsN4S2`, `certsN4S5`, `certsN4S10`),
    checked by the kernel on the tuples of `2` and `5`, every other prime contributing a factor
    `|τ| ≤ 1/2` (`false_of_pairCertBound_pred`, new: bound form + constraint on `t₂`). Their
    branch inequalities are polynomial inequalities valid for all `k ≥ 4`, `k ≥ 7`, `k ≥ 3`
    respectively (`n4_ineq_s2/s5/s10`); smaller `k` do not have that `s`.
* `NThreeUniform.lean`: **`no_sphericalRealization_N3`** — `N = 3` is excluded for every `k ≥ 3`.
  `3(3k² + 4) = f² s` forces `s ∈ {3, 21}` or a prime factor `≥ 11` (congruences mod 9 and 5,
  `squarefreePart_N3_cases`). `p ≥ 11`: first-moment criterion; `s = 3`: the Pell family
  (`no_sphericalRealization_N3_pell`); `s = 21`: one bound-form certificate (`certsN3S21`, `t₂ = 1`).
* `Budget.lean`: `budget_core` is proved by cases `N = 2` (`no_sphericalRealization_N_two`),
  `N = 3`, `N = 4`, and `N ≥ 5` (`budget_core_N_ge_five`, `sorry`).
* `PointedSelfDual.lean`: **`no_sphericalRealization_pointed_allSelfDual`** — a pointed `K` in which
  every object is self-dual (`G ≅ (ℤ/2)^m`) is impossible for **every** `N ≥ 2`, `k ≥ 3`. Here
  `t₂ = N`, and `3H(s)² ≥ 4s` for every squarefree `s > 1` (`four_mul_le_three_mul_sqrtCost_sq`)
  makes the `t₂`-moment criterion hold for all `N ≥ 6`, `k ≥ 3` (`selfDual_ineq`).
* `PointedCerts3.lean`: `no_sphericalRealization_of_pairCertPointedT` (per-pair certificates
  checked only at `t₂ = T`), and `no_sphericalRealization_N6_K24_pointed_T4`: `(6, 4)` with a
  pointed `K` having 4 self-dual objects (`K = Vec_{S₃}^ω`) is excluded.

### 2. The pointed frontier (task item 1)

For pointed `K` the proved uniform criteria are: first moment `4N + (N²−1)k² < H(s) f k`; the
`t₂`-moment `4N + (N²−1)k² < H(s) f (kT − 2)` with `T = #{g : g² = 1}` exact. Since `f√s ≈ Nk`, the
`t₂`-moment criterion holds asymptotically iff `H(s) T > N √s`. Consequences:

* **odd `N`**: `T = 1` is already forced for every `K` (`tAdmissible`), so pointedness adds
  nothing; `(5, 8)` and `(361, 4)` are unaffected.
* **`T = N`** (`G = (ℤ/2)^m`): closed for every `N`, `k` (`PointedSelfDual.lean`).
* **`T = 2`** (cyclic `G`, generalized quaternion `G`): the criterion needs
  `H(s)/√s > N/2` (asymptotically), so for each `N` the survivors are the `k` whose `s` has small
  `H(s)/√s`, typically Pell-type families. They are infinite in general; no uniform statement
  closes them.
* Exploratory per-pair LP with `t₂ = T` exactly (`scripts/pointed_T_scan.py`, raw output
  `scripts/frontier_data/pointed_T_scan.txt`; **not** kernel-checked), even `N ≤ 16`,
  `3 ≤ k ≤ 30`. Every other `(N, k, T)` in that range has a two-moment certificate. Open
  `(N, k, T)`:

  | `(N, k)` | `s` | open `T` | groups left open |
  |---|---|---|---|
  | (6, 4) | 6 | 2 | `ℤ₆` |
  | (8, 11) | 6 | 2 | `ℤ₈`, `Q₈` |
  | (8, 12) | 2 | 2, 4 | `ℤ₈`, `Q₈`, `ℤ₄×ℤ₂` |
  | (10, 12) | 10 | 2 | `ℤ₁₀` |
  | (12, 3) | 21 | 2, 4 | `ℤ₁₂`, `Dic₃`, `ℤ₆×ℤ₂`, `A₄` |
  | (12, 4) | 3 | 2, 4, 6, 8 | all five groups of order 12 |
  | (12, 5) | 57 | 2 | `ℤ₁₂`, `Dic₃` |
  | (12, 15) | 3 | 2, 4, 6, 8 | all five groups of order 12 |
  | (14, 8) | 14 | 2 | `ℤ₁₄` |
  | (14, 17) | 7 | 2, 4 | `ℤ₁₄` |
  | (16, 3), (16, 4), (16, 6), (16, 16) | 37, 65, 145, 41 | 2 | `ℤ₁₆`, `Q₁₆` |
  | (16, 9) | 13 | 2, 4 | groups of order 16 with `T ≤ 4` |
  | (16, 19) | 5 | 2, 4, 6, 8 | groups of order 16 with `T ≤ 8` |

  `T` values used: order 6: `ℤ₆` 2, `S₃` 4; order 8: `ℤ₈`, `Q₈` 2, `ℤ₄×ℤ₂` 4, `D₈` 6, `ℤ₂³` 8;
  order 10: `ℤ₁₀` 2, `D₁₀` 6; order 12: `ℤ₁₂`, `Dic₃` 2, `ℤ₆×ℤ₂`, `A₄` 4, `D₁₂` 8; order 14: `ℤ₁₄` 2,
  `D₁₄` 8. Only `(6, 4)`, `T = 4` was turned into a Lean proof this round.

### 3. Item 4: the indicator of a non-invertible absorbed object — the proposed extension is false

*Claim tested:* `ν₂(c) = 1` for every self-dual `c ∈ K` absorbed by `X` (`c ⊗ X ≅ d_c X`).
**This is false for rank-one extensions in general.** Counterexample (standard character theory,
not formalized): `G = 𝔽₃² ⋊ Q₈`, with `Q₈ ⊂ SL₂(𝔽₃)` acting freely on `𝔽₃² ∖ {0}` (a Frobenius group of
order 72). `Irr(G)` = the five irreducibles of `Q₈` inflated (dimensions `1,1,1,1,2`) and one
irreducible `X = Ind_{𝔽₃²}^G θ` of dimension 8 (one free orbit of the 8 nontrivial characters `θ`).
`χ_X` vanishes off `𝔽₃²`, so `c ⊗ X ≅ d_c X` for every `c` inflated from `Q₈`, and
`X ⊗ X ≅ (1 + a + b + c' + 2ρ) ⊕ 7X`, i.e. `Rep(G)` is a rank-one extension with `K = Rep(Q₈)`,
`N = 8`, `κ = 7`. The 2-dimensional `ρ` is quaternionic: `ν₂(ρ) = −1` although `ρ ⊗ X ≅ 2X`. (Here
`d_X = 8` is rational, so this is not a budget violator; it refutes the lemma, not `budget_core`.)

*Correct statement (informal, not formalized):* `X` makes `K` act on the one-object semisimple
category `⟨X⟩`, so `F(c) = Hom(X, c ⊗ X)` (dimension `d_c`) is a fiber functor and `K ≃ Rep(H)` for a
semisimple Hopf algebra `H` of dimension `N`. Then `ν₂(c)` is the Frobenius–Schur indicator of the
`H`-module `c` (for the canonical spherical structure), which can be `−1` when `d_c ≥ 2`, and
`t₂ = ∑_c d_c ν₂(c) = Tr(S_H)`. For `H = ℂ[G]` this gives `t₂ = #{g : g² = 1}`. The formalized piece is the
case `d_c = 1` (`fsInd_two_eq_one_of_coeff_one`), where `F` restricted to `⟨c⟩ = Vec_{ℤ₂}^ω` forces
`ω = 1`. For `N = 6` with `K` of type `Rep(S₃)` (dimensions `1,1,2`) one gets `ν₂(a) = 1` for the sign
object (formal), hence `t₂ = 2 + 2ν₂(c) ∈ {0, 4}`. In the two-moment LP for `(6, 4)` the
branch `t₂ = 4` has certificates and `t₂ = 0` does not (exploratory; the Lean theorem
`no_sphericalRealization_N6_K24_pointed_T4` covers only pointed `K`).

### 4. Items 2 and 3 (associativity for the `G`-action on `X`; the named pairs)

* Item 2 (`ν₂(X)` from `ω`, twists of the pure-`X` simples, the `Z(K)`-pairing via the `G`-action)
  was **not** formalized and no new equation was derived in Lean. Informally the fiber-functor
  observation above gives more than `ν₂(g) = 1`: for pointed `K` the whole class `[ω] ∈ H³(G, ℂ^×)`
  is trivial, so `Z(K) = Z(Vec_G)` is the untwisted double. The earlier searches for `(5, 8)`
  already used untwisted `Vec_{ℤ₅}` and found integer solutions, so this does not exclude `(5, 8)`.
* `(5, 8)`, `(361, 4)`: odd `N`; pointedness gives no new constraint (`t₂ = 1` was already forced).
  Still open.
* `(12, 4)`: for every pointed `K` (all groups of order 12, `T ∈ {2, 4, 8}`) the two-moment LP has
  open branches (exploratory). Non-pointed `K` of dimension 12 (e.g. `Rep(A₄)`, `Rep(D₁₂)`) not
  treated. Still open.
* `(6, 4)`: closed for `K = Vec_{S₃}^ω` (formal); open for `Vec_{ℤ₆}^ω` (`ν₂(X) = 1` branch) and for
  `Rep(S₃)`-type `K` with `ν₂(c) = −1`.
* The modular-data constraints of the earlier request (`τ⁺ = D`, induced `S`-rows, `(ST)³ = S²`) were
  not added this round.

### 5. Frontier

`budget_core_N_ge_five`: `N ≥ 5`, `k ≥ 3`, `N`, `k` not both odd. Known open pairs include `(5, 8)`,
`(6, 4)` (`ℤ₆` or `Rep(S₃)`-type `K`), `(12, 4)`, `(361, 4)`, the pointed survivors in §2, and
non-pointed `K` in general (where only `|t₂| ≤ N` and parity are known).


## Round: pointed integral part, `ν₂ = 1` for invertibles, Ostrik pairing frontier

**Outcome.** `budget_core` (`Budget.lean`) is still the only `sorry`; every other module builds
with axioms `propext`, `Classical.choice`, `Quot.sound`. New formal files (all in the library
roots, no `sorry`): `InvertibleIndicator.lean`, `PointedExclusion.lean`, `PointedCerts.lean`,
`PointedCerts2.lean`. **`(N, k) = (4, 7)` is now excluded by the kernel**, and so are
`(4, 38)`, `(4, 41)`, `(4, 117)` (plus an independent proof for `(4, 18)`). The Ostrik pairing on
the real centre (task item 1) was **not** formalized; see §4 for why it is not needed for
`(4, 7)` and why it does not exclude `(5, 8)`.

### 1. New formal results

* `InvertibleIndicator.lean`:
  - `assoc_trivial_of_module`: in a `ℂ`-linear monoidal category with simple `c`, `X`, `𝟙`,
    if `c ⊗ c ≅ 𝟙` and `c ⊗ X ≅ X` then the associator of `c` is trivial
    (`c ◁ u ≫ ρ = α⁻¹ ≫ u ▷ c ≫ λ` for every `u : c ⊗ c ⟶ 𝟙`).
  - `mate_eq_of_assoc`: with a trivial associator, the mate of `c^∨ ≅ c` agrees with it.
  - **`SphericalRealization.fsInd_two_eq_one_of_coeff_one`**: for a rank-one extension, every
    self-dual `c ≠ X` with `N_{XX}^c = 1` has `ν₂(c) = 1`.
* `PointedExclusion.lean`:
  - `IsRankOneExtension.pointed_of_rankOneN_le_four`: if `N ≤ 4` then `N_{XX}^c = 1` for all
    `c ≠ X` (the integral part `K` is pointed).
  - `t_two_pos_of_pointed`: then `t₂ = ∑_c N_{XX}^c ν₂(c) ≥ 1`.
  - `no_sphericalRealization_of_pairCertPointed`: the two-moment certificate criterion with only
    the branches `t₂ ≥ 1` to check.
* `PointedCerts.lean`: `no_sphericalRealization_N4_K28` (`(4, 7)`).
* `PointedCerts2.lean`: `no_sphericalRealization_N4_K72_pointed`, `..._N4_K152`, `..._N4_K164`,
  `..._N4_K468` (`k = 18, 38, 41, 117`).

### 2. Exploratory findings (scripts; **not** machine-checked unless stated)

* For `N = 4`, `3 ≤ k ≤ 120`, the plain two-moment LP (`scripts/pair_certificate.py`) fails
  exactly for `k ∈ {7, 18, 38, 41, 117}`. In every failing branch `t₂ ≤ 0`. With `t₂ ≥ 1`
  (`scripts/pointed_certificate.py`) every `k` in that range is closed. The five failing values
  now have kernel-checked proofs (§1). The other values would need their plain certificates
  turned into Lean instances; that was not done here.
* `(5, 8)`: with the pairs-only ansatz (§3) and `Z(K) = D(ℤ₅)` twists at twist modulus `30`,
  the exact integer search (`csearch`, `ansatz=True`) finds solutions in all four branches
  `(ε, ν₂) ∈ {±1}²`. Example solution vectors (first coordinates): `[4, 4, 11, −10, −4]`,
  `[4, 8, 13, −10, 0]`, `[−2, 10, −3, −2, −10]`, `[1, 4, 2, 4, −10]`. **So the pairing
  does not exclude `(5, 8)`.**
* `(6, 4)`: the plain search was already infeasible at twist modulus `240` for
  `K ∈ {Vec_{ℤ6}^ω, Vec_{S3}^ω}` (previous round). The pairs-only search is a restriction of the
  plain one, so it is infeasible too. At modulus `120` the forced class-2 moment is not in
  `ℚ(ζ₆₀)` (`√6` needs `8 ∣ n`).
* `(12, 4)`: every LP branch is bad, and the integer searches did not finish.

### 3. Mathematics behind the pairing (informal)

* The true structure is pairs-only. The algebra `L = ΠV` is trivial, so `End(R Y)` is
  2-dimensional. Each simple `Y` of `Z(K)` lifts to a `σ̂`-pair `(a, b), (a, ka − b)` or to a single
  `(2d_Y, k d_Y)`. Merges are impossible.
* `K` has a fiber functor: `X` is a rank-one `K`-module, so `K ≃ Rep(H)`. A pointed `K` then has
  untwisted `ω`. So the twisted-centre classes for `(4, 7)`, `(6, 4)` and `(5, 8)` are excluded
  mathematically. Only the consequence `ν₂(c) = 1` is formalized.

### 4. Frontier

* Item 1 of the request (the étale algebra `B = 𝟙 ⊕ V ⊂ I(𝟙)`, `Z(C)_B ≃ Z_K(C)`, local modules
  `= Z(K)`, the lifting statement) is **not** formalized. It needs the right adjoint `R` of the
  forgetful functor `Z(C) → C`, its lax monoidal structure (`I(𝟙)` as a commutative algebra), the
  projection formula, and module categories over algebras in `Z(C)`. `RelCentre.lean` has only the
  monoidal structure. For `(4, 7)` it turned out to be unnecessary (§1). For `(5, 8)` it is not
  sufficient (§2).
* Item 2 (Gauss sums, induced `S`-rows, `(ST)³ = S²`, Galois permutation with signs) was not
  added beyond what earlier rounds provide.
* Remaining open candidates for `budget_core`: `(5, 8)`, `(6, 4)` with non-pointed or twisted
  `K` beyond the catalogued ones, `(12, 4)`, `(361, 4)`, and the infinite families from earlier
  rounds. No candidate was written up as a full modular datum: the `(5, 8)` solutions satisfy
  only the moment/integrality/pairing constraints, not a full `S`-matrix.

## Round: exact integral programme, pair by pair

**Outcome.** `budget_core` (`Budget.lean`) is still the only `sorry`; every other module builds.
New formal file `IntegralReduction.lean` (added to the library roots; no `sorry`; axioms
`propext`, `Classical.choice`, `Quot.sound`). The exact integral search (exploratory Python + C,
**not** kernel-checked) shows: **(6,4) is integrally infeasible at twist modulus `M = 240` for
`K ∈ {Vec_{Z6}^{ω} (ω_3 = 0, both ω_2), Vec_{S3}^{ω} (p3 = 0, both p2)}`**, but **(4,7) and (5,8)
have integrally feasible data** for every constraint the project can express (§3), so no
uniform proof of `budget_core` can come from these constraints alone. (12,4) and the twisted
cases of (5,8) did not terminate; (361,4) remains as in the previous rounds.

### 1. New formal results (`IntegralReduction.lean`, namespace `AutoTQFT.CentreDataEven`)

For even centre data `D` of a spherical rank-one extension with irrational `x = dim X`
(`κ = N k`):

* `bsq_moment`: for every `j`,
  `∑_Z b_Z² θ_Z^j = (2x − κ) ν_j(X) + k (κ − x) t_j`.
* `ab_class_mass`: for every `M`-th root of unity `ω`,
  `∑_{θ_Z = ω} a_Z b_Z = k ∑_{θ_Y = ω} (dim Y)²` (sum over simples `Y` of `Z(K)`); together with
  the earlier `a_sq_class_mass` (`∑_{θ_Z = ω} a_Z² = 2 ∑_{θ_Y = ω} (dim Y)²`).
* `w_class_eq`: per twist value, `∑ (b_Z − k a_Z/2)² = ∑ b_Z² − (k²/2) ∑_{θ_Y = ω} (dim Y)²`.
* `two_dvd_M`: the twist modulus `M` is even (for `k ≥ 2`).

So, once the twist/dimension data of `Z(K)` is fixed, the moment problem is an integer programme
in the integers `a_Z, b_Z ≥ 0` and the pure-`X` multiplicities, with right-hand sides fixed by
`Z(K)` and the indicators `ν_j(X)`.

**What is *not* formalized (and is not derivable from the project's hypotheses).** The
prompt's step 1 — "the multiset of `(a_Z, θ_Z)` over simples with `a_Z > 0` is determined by
`Z(K)`" (Ostrik pairing `(a, b) ↔ (a, ka − b)` with `(2, k)` summands) — does **not** follow from
the constraints available in the project. Configurations in which one simple `Z` with
`(a_Z, b_Z) = (2 d_Y, k d_Y)` replaces the pair `Y, Y'` of the ansatz (a "merge", same twist)
satisfy every proved identity (`a_moments`, `a_sq_class_mass`, `ab_class_mass`, `bsq_moment`,
counting, `vRow_norm_dvd`, ENO divisibility, `b ≤ k a`, Galois self-pairing). Proving the ansatz
would need the relative-centre / induction structure of `Z(C) → Z(K)` beyond what
`CentreDataEven` records. The searches below are therefore run **without** the ansatz; with the
ansatz they are reported separately.

### 2. Exact constraints used by the search (`scripts/integral_program.py`)

Unknowns per twist exponent `e ∈ ℤ/n`: the multiset of `(a, b)` on simples with `a > 0` and the
pure-`X` mass. Constraints: `a_sq_class_mass`, `ab_class_mass`, `bsq_moment` for all `j`
(equivalently per twist class, after Fourier inversion), the counting identities, `b ≤ k a`,
`vRow_norm_dvd` (V-row integrality), ENO (`D²/dim Z²` an algebraic integer), and the
indicators `ν_j(X)` as elements of `ℤ[ζ_j]` with all conjugates of absolute value `≤ α_j`
(`fsInd_eq_sum_roots`), including the congruence `ν_{p^b}(X) ≡ α_{p^b} (mod 1 − ζ_p)` that a sum
of `α_{p^b}` roots of unity of `p`-power order must satisfy. Further necessary conditions used:
odd primes `p ∣ κ² + 4N`, `p ∤ N` must divide `M`; `√s ∈ ℚ(ζ_{M})` with the 2-adic refinement from
`ν₂ = ±1` (so `16 ∣ M` for `s = 2`, `48 ∣ M` for `s = 6`, `24 ∣ M` for `s = 3`); and the V-row
Verlinde counts `dim Hom(1, V^{⊗m}) ∈ ℤ_{≥0}` for `m ≤ 5`. Each branch `(ε, ν₂) ∈ {±1}²` of
`MomentDuality.exists_branch` is run separately. The integer search is an exhaustive
branch-and-bound (`scripts/csearch/bnb.c`) inside the box given by positivity; every raw point is
re-verified exactly in `ℚ(ζ_n)` (`scripts/cyclo.py`).

### 3. Results pair by pair (exploratory, not kernel-checked)

Data: `scripts/frontier_data/integral_*.jsonl`.

* **(4,7)**, `κ = 28`, `κ² + 4N = 800`, `s = 2`, minimal modulus `n = 80`. `K` pointed of order 4.
  - Infeasible: `Vec_{Z4}` with `Z(K)` metric groups #0 (`D(Z4)`) and #1 (8th-root twists),
    `Vec_{Z2²}` centres #0, #1, #3.
  - **Feasible** (all four branches): `Vec_{Z4}^{ω}` with centre #2 or #3 (twists
    `0⁴, (1/4)², (3/4)², (1/16)², (5/16)², (9/16)², (13/16)²` for #2, the conjugate list for #3) and `Vec_{Z2²}^{ω}` centre #2 (twists
    `0:6, 1/4:4, 1/2:2, 3/4:4`). One configuration (centre `Z4` #2): simples with `a > 0` of types
    `(a,b)`: `(1,0)` unit, `(1,7)` = `V`, `3 × (1,1)`, `3 × (1,6)`, `6 × (2,7)` (merges); twist
    exponents (mod 80): `0: (1,0),(1,1),(1,6),(1,7),(2,7)`; `60: (1,1)²,(1,6)²`;
    `5, 20, 25, 45, 65: (2,7)` each. Pure-`X` multiplicities by twist exponent:
    `0:135, 4:2, 5:59, 6:4, 8:2, 10:4, 12:2, 16:2, 20:86, 22:4, 24:2, 25:49, 26:4, 28:2, 30:70,
    32:2, 35:10, 36:2, 38:4, 40:37, 42:4, 44:2, 45:59, 48:2, 50:70, 52:2, 54:4, 56:2, 58:4,
    60:86, 64:2, 65:49, 68:2, 70:4, 72:2, 74:4, 75:10, 76:2` (total pure mass 338, rank 352).
    V-row Verlinde: `dim Hom(1, V^{⊗m}) = 1, 0, 1, 13, 2431, 480276` (`m = 0..5`, sign `+`).
  - With the pairing ansatz (§1): infeasible for every `K` at `n = 80` (already the rational LP is
    infeasible). `n = 160` not completed.
* **(5,8)**, `κ = 40`, `κ² + 4N = 1620`, `s = 5`, minimal modulus `n = 30`.
  - **Feasible** (all four branches) for `K = Vec_{Z5}` untwisted (`Z(K) = D(Z5)`): types
    `(1,0)×1, (1,1)×1, (1,4)×2, (1,7)×1, (1,8)×1, (2,8)×11`; twist exponents (mod 30):
    `24: (1,1),(1,4)²,(1,7),(2,8)`; `18, 12, 6: (2,8)²` each;
    `0: (1,0),(1,8),(2,8)⁴`. Pure multiplicities: `0:324, 3:3, 5:60, 6:155, 7:120, 9:9, 12:173,
    13:120, 15:6, 17:120, 18:173, 21:9, 23:120, 24:155, 25:60, 27:3` (pure mass 760, rank 777).
    V-row Verlinde: `1, 0, 1, 13, 4124, 1327165`.
  - Twisted `Vec_{Z5}^{ω}` (twists of order 25, `n = 150`): branch-and-bound did not
    terminate within 25 minutes per branch (`scripts/frontier_data/integral_5_8_twisted_n150.jsonl`).
    Status: unknown.
* **(6,4)**, `κ = 24`, `κ² + 4N = 600`, `s = 6`; forced `48 ∣ M` and `5 ∣ M`, so `n ≥ 240`
  (`n = 120` is excluded by the forced-moment condition for every `K`).
  - **Infeasible at `n = 240`, all four branches**: `Vec_{Z6}^{ω}` with `ω_3 = 0` and
    `ω_2 ∈ {0, 1}`, `Vec_{S3}^{ω}` with `p3 = 0`, `p2 ∈ {0,1}` (for `ω_2 = 1` the 10 raw lattice
    points are all killed by the indicator congruence at `j = 5`; otherwise no lattice point).
  - Not covered: `M ∈ {480, 720, …}`, and the twisted classes with `ω_3 ≠ 0` / `p3 ≠ 0` (twist
    order 9, so `n ≥ 720`); `Rep S3` has the same centre as `Vec_{S3}` (Morita equivalent), so it is
    covered by the `S3` row.
* **(12,4)**, `κ = 48`, `κ² + 4N = 2352 = 2⁴·3·7²`, `s = 3`, `n ≥ 168`. Runs for
  `Vec_{Z12}`, `Vec_{Z2×Z6}`, `D(A4)`, `D(D12)`, a model of `D^ω(Dic3)`: the branch-and-bound
  did **not terminate** within 25 minutes per branch. Status: unknown.
* **(361,4)**: `K` has dimension `19²`, hence is pointed with `G ∈ {Z_{361}, Z_{19}²}`. For `k`
  even the ansatz value `b = k a/2` is always admissible, and the configuration recorded in the
  previous round (pairing ansatz, `b_Y = 2`, `w = 0`) satisfies all implemented constraints; the
  twisted `ω` and the full integral search (`n` divisible by `361·…`) are beyond the present
  tools.

### 4. Uniform mechanism?

None was found. The only killing mechanisms observed are (i) the forced-moment / cyclotomic
field condition on `M` (kills `n = 120` for (6,4)), (ii) the indicator congruences
`ν_{p^b} ≡ α_{p^b} (mod 1 − ζ_p)` (kills (6,4), `ω_2 = 1`, at `n = 240`), and (iii) for `k` odd,
the pairing ansatz (kills (4,7) at `n = 80`), which is not available as a theorem. For the `k = 4`
family (`κ = 4N`) the ansatz is vacuous (`b = 2a` is always allowed), and (4,7), (5,8) show that
the proved constraints admit integral solutions. Hence `budget_core` cannot be closed from the
present formal inputs; additional categorical input (full `S`-matrix of `Z(C)`, Verlinde
integrality for all simples, or the relative-centre structure) would be needed.

### 5. Counterexample candidates (reportable open cases)

The two feasible configurations of §3 for **(4,7)** and **(5,8)** are recorded as counterexample
candidates *for the constraint system*, not for `budget_core` itself: they are integral data
compatible with every constraint the project can express, including V-row Verlinde counts up to
`m = 5`. Not tested (not expressible with the project's hypotheses): full `S`-matrix
reconstruction of `Z(C)` and Verlinde integrality for all pairs of simples (the data fix only
twists, dimensions and the `V`-row), and the Schur product property (needs pseudo-unitarity,
which is not a hypothesis). Whether a modular category realizing either candidate exists is open.

## Round: higher Frobenius–Schur indicators, hom-counts, T-compatibility

**Outcome.** `budget_core` is still the only `sorry`; `lake build` succeeds. All new results use
only `propext`, `Classical.choice`, `Quot.sound` (no `native_decide`). Of the seven pairs named
for this round, **(8,4) and (4,18) are now excluded** (kernel-checked); **(4,7), (5,8), (6,4),
(12,4), (361,4) survive** every constraint that was implemented (exploratory exact LP, see §4).
None of the survivors is a counterexample candidate in a strong sense: the surviving objects are
Galois-averaged twist distributions, not integral modular data (§5).

### 1. New formal results

* `FSOrder.lean`, `FSOrderPow.lean`: **Ng–Schauenburg, higher FS indicators, Thm 5.1**:
  `fsEnd_iterate_eq_id : (fsEnd V n)^[n+1] x = x`, i.e. the rotation `E^{(n+1)}` on
  `Hom(1, V^{⊗(n+1)})` has order dividing `n+1` (via the iterated tensor power `tpowCat`).
* `FSIndRoots.lean`: `trace_eq_sum_roots_of_pow_eq_one` and
  `SphericalRealization.fsInd_eq_sum_roots`: `ν_{n+1}(X)` is the sum of a multiset of
  `(n+1)`-th roots of unity of cardinality `dim Hom(1, X^{⊗(n+1)})`. Consequently `ν_j(X)` is an
  algebraic integer of `ℚ(ζ_j)` all of whose conjugates have absolute value `≤ α_j` (the
  hom-count of the round's prompt).
* `CentreDataEvenFS.lean`: `centreDataEven_exists_fs`: the even centre data can be chosen with
  `D.ν = E.fsInd` (the indicators of the data are the actual FS indicators).
* `PairCertDataM.lean`, `PairCertificateM.lean`, `PairExclusionM.lean`: certificate theorem
  `no_sphericalRealization_of_pairCertM`. In addition to the classical coordinates it uses, for
  each `J` in a list `Js` such that some odd prime `p ∣ s` does not divide `J`, the moment `P_J`:
  since `ν_J(X), t_J ∈ ℚ(ζ_J)` while `√s ∉ ℚ(ζ_J)`, the normalized trace is
  `T(P_J) = −k²/2` (`ntr_gFold_mul_eq_zero`). Coordinates `T(ξ^J)` of twists are again products
  of local `p`-adic tuples (`coordsM_mem_profLM`); weak duality for lists of moment functionals is
  `weak_dualityL`. Checks are run by `decide +kernel`.
* Kernel-checked exclusions (each: no spherical realization with this `(N, κ = Nk)`):
  - `IndicatorCerts1.lean`: **(8,4)** (`J = 12`);
  - `IndicatorCerts2.lean`: **(4,18)** (`J = 4`), (8,16), (10,15), (12,7), (12,9), (12,11);
  - `IndicatorCerts3.lean`: (18,4), (19,38), (20,3), (20,13), (20,14).
  Certificates found by `scripts/indicator_certs.py` (exact simplex), Lean generated by
  `scripts/gen_indicator_lean.py`, data in `scripts/frontier_data/indicator_certs.jsonl`.

### 2. Hom-count bounds: what they add

`X^{⊗j} = α_j Y + β_j X` with `α_1 = 0, β_1 = 1, α_{j+1} = β_j, β_{j+1} = N α_j + κ β_j`; so
`α_2 = 1, α_3 = κ, α_4 = N + κ², …`. With `δ = 2d − κ = ±f√s`, `δ² = κ² + 4N`, and
`A_j := ∑_Z w_Z θ_Z^j = δ(ν_j − k t_j/2)` (square-moment identity, all `j`):

* The positivity of the weights already gives `|σ(A_j)| ≤ W = δ²/2 − k²/2` for every conjugate.
  Using `|t_j| ≤ N` this forces `|σ(ν_j)| ≤ W/δ + κ/2 < κ + 1`, so the hom-count bound
  `|σ(ν_j)| ≤ α_j` is **implied by positivity for every `j ≥ 4`** (`α_j ≥ N + κ²`). For `j = 3`
  it is a genuine but weak restriction (`α_3 = κ`), and since `√s ∉ ℚ(ζ_3)` the only part of it
  visible to Galois-averaged functionals is `T(A_3) = 0`, which is already used.
* After averaging over `Gal(ℚ(ζ_M)/ℚ(√s))` (which is what every rational functional does),
  `A_j ∈ ℚ(√s) ∩ δ ℚ(ζ_j)`. If `√s ∉ ℚ(ζ_j)` this is exactly `T(A_j) = 0`; if `√s ∈ ℚ(ζ_j)` it is
  no constraint. So **the indicator constraints contribute to the averaged LP exactly the
  equalities `T(A_j) = 0` (`√s ∉ ℚ(ζ_j)`)**, which is what `no_sphericalRealization_of_pairCertM`
  formalizes (for odd `p ∣ s`; the 2-adic analogue, `8 ∤ J` for `s` even, was tested
  exploratorily and kills none of the survivors).
* What remains unused is integrality (lattice) information: `ν_j ∈ ℤ[ζ_j]`, the weights
  `w_Z = (b_Z − k a_Z/2)²` with integers `a_Z, b_Z`, and the actual multiset of twists. These are
  not linear and are not captured by any certificate of the present type.

**Correction to the prompt.** The claim `ν_{gu}(X) = σ_u(ν_g(X))` for every unit `u` is false
in general. At `g = 1`: `ν_1(X) = dim Hom(1, X) = 0`, but `UnitMoments.nu_unit_X` (proved) gives
`ν_u(X) = k ≠ 0` whenever `σ_u` exchanges the two roots `d, d'` (already for Fibonacci-type
examples). The relation holds only for `σ_u` fixing `d`; in general the Galois action also
permutes the simple objects.

### 3. T-compatibility (Dong–Lin–Ng)

`θ_{σ̂²(Z)} = σ²(θ_Z)` constrains how individual simples are arranged in orbits, but every
rational linear functional of the twist distribution is already invariant under the Galois action
on twists, so it adds **nothing to the Galois-averaged LP**. At primitive 8th (and 16th) roots it
is vacuous for the 2-part since `u² ≡ 1 (mod 8)` for all odd `u`. It would matter only for an
integral reconstruction (orbit sizes dividing multiplicities). It was not formalized: the
congruence property / modular Galois action `σ̂` on `Z(C)` is not in the project and its proof
(Ng–Schauenburg congruence subgroup theorem) is a large separate development.

### 4. The surviving pairs (exploratory exact LP, not machine-checked)

All moments `j` with a usable `J` (divisors of `2^4 ∏ p^2` over the Cauchy primes), the
`a`-part masses fixed by `Z(K)` (`a_moments`, `a_sq_class_mass`), twist sharing, `b ≤ ka`, and
Cauchy restriction on twist orders. For each pair, one admissible branch `(ε, ν, t)` remains;
a feasible nonnegative mass distribution over local twist classes (`p:…` = local class at `p`,
`2:z16^j` = 2-part `ζ_16^j`) is, with `W` the total weight budget:

| `(N,k)` | `κ` | `s` | `f` | branch `(ε,ν,t)` | support (mass at class) | mass / `W` |
|---|---|---|---|---|---|---|
| (6,4) | 24 | 6 | 10 | (1,1,0) | 80 @ ord3χ+·ζ16², 40 @ ord3χ+·ζ16, 40 @ 1·ζ16², 20 @ 1·ζ16, 16 @ ord3χ+·1 | 196 / 292 |
| (4,7) | 28 | 2 | 20 | (1,1,0) | 140 @ ζ16⁶, 49 @ ζ16⁴, 40 @ ζ16, 49/2 @ ζ16⁸ | 507/2 / 751/2 |
| (5,8) | 40 | 5 | 18 | (1,1,1) | 252 @ ord5χ+·ζ16⁸, 82 @ ord5χ−·1, 63 @ 1·ζ16⁸, 46 @ ord5χ+·1 | 443 / 778 |
| (12,4) | 48 | 3 | 28 | (1,1,−4) | 504 @ ord3χ+·ζ16², 252 @ 1·ζ16², 112 @ ord3χ+·ζ16⁴, 56 @ 1·ζ16⁴, 16 @ ord3χ+·1 | 940 / 1168 |
| (361,4) | 1444 | 5 | 646 | survives the indicator search (`scripts/frontier_data/indicator_certs_361.jsonl`) | | |

(Full output: `scripts/frontier_data/frontier_witness.txt`.) "Mass `≤ W`" is the dual-feasibility
form of the LP (functionals normalized to `≤ 1` on each class); the remainder is unconstrained by
these functionals.

Observations: in the `k = 4` family `(6,4)`, `(12,4)` the surviving mass sits on `2`-parts
`ζ_16^{1,2}` / `ζ_8, ζ_4` times order-`3` classes with Legendre sign `+`, exactly the low-order
configuration the prompt anticipated; no uniform argument for the `k = 4` family or for the Pell
families `κ² + 4N = f² s` was found from the linear constraints — by §2–3, any such argument
must use integrality.

### 5. Counterexample candidates?

No. A surviving LP point is a rational twist distribution of the weights; it does not provide
integers `a_Z, b_Z`, dimensions, a rank, or an `S`-matrix. Reconstructing `Z(C)` (rank, Verlinde
integrality of the full `S`) from these data is not possible without additional structure, and
no attempt produced integral data. The pairs remain **open**, not counterexamples.

### 6. Frontier after this round

The indicator certificate search over the 146 open frontier pairs plus (361,4) was run partly (≈50 pairs,
including all seven named ones); excluded in this round: (4,18), (8,4), (8,16), (10,15),
(12,7), (12,9), (12,11), (18,4), (19,38), (20,3), (20,13), (20,14). Not excluded by the
implemented constraints: (4,7), (5,8), (6,4), (12,4), (361,4), and among the others tested
(7,6), (8,11), (8,12), (9,4), (6,40), (8,7), (4,38), (11,6), (10,12), (9,12), (12,3), (12,15),
(12,5), (14,8), (14,17), (16,3), (16,4), (16,5), (15,16), (16,7), (16,6), (16,9), (16,16),
(16,19), (16,35), (16,34), (17,16), (18,3), (18,8), (18,21), (18,34), (20,4), (20,5), (20,23).
Remaining pairs of the frontier list (§4 of the previous round) were not yet tested.


## Round: kernel-checked certificates, the `N = 3` Pell family, unit moments

**Outcome.** `budget_core` is still the only `sorry`; `lake build` succeeds. Every result of this
round uses only `propext`, `Classical.choice`, `Quot.sound`. **No `native_decide` remains in the
project**: the five `Gaps.lean` exclusions are now kernel-checked.

### 1. The five `Gaps.lean` exclusions, kernel-checked

`no_centreDataEven_N4_K12`, `N4_K16`, `N5_K20`, `N6_K18`, `N7_K28` keep their statements and
their proof terms (`isEmpty_centreDataEven_N*_K*`), which are now instances of the general
certificate theorem below (`EvenCertN4K12.lean`, …, `EvenCertN7K28.lean`). The old
`checkJ`/`branchOK` certificates over all `K`-th roots (`K` up to `659344`) and their
`native_decide` calls are deleted.

### 2. General per-pair certificate machinery

* **Closed-form coordinates** (`PairCertificate.lean`, data in `PairCertData.lean`). With
  `g = w · ∏_{p ∣ s odd} g_p` (`g_p` quadratic Gauss sums, `w ∈ {1, i, √2, √−2}` built from
  16th roots of unity), the coordinates `(T y, T(y g), T(y²), T(y² g))` of every root of unity `y`
  whose order involves only the primes `2`, `Pg`, `Pe` are componentwise products of local
  tuples (`coords_mem_profL`): the `2`-part modulo `16`; for each odd `p ∣ s` four classes
  (trivial, order `p` with Legendre symbol `±1`, order `≥ p²`); for each other odd Cauchy prime
  `q` three values `T = 1, −1/(q−1), 0`. Proof: multiplicativity of `T` on coprime roots of unity.
  A bound form (`coords_eq_smul_of_bound`) needs no list of the other primes.
* **Theorem** `isEmpty_centreDataEven_of_pairCert` (`PairExclusion.lean`): given `(N, k, f, s)`,
  `w`, `Pg`, `Pe` and a list of rational functionals, if `localCheck` (each functional `≤ 1` on
  each tuple) and `branchCheck` (each admissible `(ε, ν, t)` has a functional exceeding
  `W = 2N + (N²−1)k²/2`) hold, there are no even centre data. Both checks are finite and run by
  `decide +kernel`. Core form: `isEmpty_centreDataEven_of_coordBound`; bound form for families:
  `isEmpty_centreDataEven_of_pairCertBound`.
* **Certificates**: `scripts/pair_certificate.py` (exact dual simplex on exactly these tuples;
  the tuple sets were checked to agree with the brute-force features of `scripts/moment_lp.py`),
  Lean generated by `scripts/gen_pair_lean.py`.

**Correction to the previous round.** `scripts/moment_lp.py` allowed every `|t| ≤ N`, but for odd
`N` the aggregate indicator is `t = 1` (`exists_t_two`, proved). The earlier claim that `(3, 8)`
is LP-feasible used the inadmissible branch `t = 0`.

**The `N = 3` Pell family is excluded** (`PellExclusion.lean`,
`isEmpty_centreDataEven_N3_pell`): `N = 3`, `κ = 3k`, `f² = 3k² + 4`, `k ≥ 5`, i.e.
`ℤ/3 + 24, 90, 336, 1254, …`, by one uniform pair of functionals `(−1, ∓1, −1, ∓2/3)`.

**Closed frontier pairs** (kernel-checked, `FrontierCerts1–9.lean`). Every frontier pair
(`N, k ≥ 3`, not both odd, surviving FM and TM) with `N, k ≤ 40` whose first two moments are
LP-infeasible is excluded: (3,8), (3,30), (4,3), (4,4), (5,4), (8,3), (8,5), (9,38), (14,3), (14,10), (15,6), (15,14), (16,8), (17,22), (18,5), (20,7), (23,6), (24,5), (24,6), (24,7), (24,8), (26,4), (27,8), (28,4), (28,9), (30,3), (31,6), (32,13), (34,13), (35,4), (36,12), (38,5), (39,10), (40,5) (the pairs `(4,3)`, `(4,4)`, `(5,4)`, `(6,3)`,
`(7,4)` are the `Gaps.lean` five, `(16,8)` was already excluded, `(3,8)`, `(3,30)` are in the
Pell family). Also the LP-infeasible pairs with `41 ≤ N ≤ 60, k ≤ 40` or `N ≤ 40, 41 ≤ k ≤ 60`:
(42,3), (44,8), (45,6), (48,10), (48,11), (49,10), (50,9), (50,13), (50,16), (51,4), (52,3), (54,9), (54,10), (55,10), (56,3), (56,7), (56,13), (57,30), (59,8), (59,10), (59,12), (60,6), (60,31), (5,46), (29,54), (39,58), (40,54). (Frontier classification by exploratory script; the data are in
`scripts/frontier_data/`.)

### 3. Unit moments (research note 1) — formalized, and why they do not help

`UnitMoments.lean`:
* `exists_aut_pow_of_coprime`: for every `u` prime to `M` there is `σ_u` with `σ_u(ξ) = ξ^u`.
* `t_unit`: `t_u = 1` for every unit `u`.
* `P_unit`: `P_u = −(k/2)(2 σ_u(d) − κ + k)`, i.e. `P_u = σ_u(P₁)`.
* `nu_unit_X`: `ν_u(X) = 0` if `σ_u` fixes `d`, `ν_u(X) = k` if it exchanges the roots.
* New, from the same Galois argument applied to the two Ng–Schauenburg identities separately:
  `a_moments`: `∑_Z a_Z² θ_Z^m = 2N t_m` and `∑_Z a_Z b_Z θ_Z^m = κ t_m` for **all** `m`;
  `a_sq_class_mass`: `∑_{θ_Z = ω} a_Z² = 2 ∑_{θ_Y = ω} (dim Y)²` over `Z(K)`;
  `twist_mem_of_a_ne_zero`: twist sharing recovered from the axioms of `CentreDataEven`.

**The proposed Ramanujan-sum inversion does not work.** Because the weights `w_Z` are rational,
`P_u = σ_u(P₁)`: the unit moments are Galois conjugates of `P₁` and are already used by every
Galois-averaged functional. Orbit sums of the weights at a twist order `d` are
`M⁻¹ ∑_m c_d(m) P_m`, and the Ramanujan sums `c_d(m)` are nonzero at non-units `m`, where
`ν_m(X)` and `t_m` are unknown. Example: weight `1` at each of `1, ζ₃, ζ₃²` and weight `0`
everywhere give the same `P_u` for all units `u`, with different orbit sums.

**LP test of the combination** (exploratory, `scripts`-style exact simplex, not machine-checked):
adding to the two-moment LP the new `a`-moment structure (separate `Z(K)` masses `D_ω ≥ 0` on
`N`-supported twists with `∑ D = N²`, `∑ D ω = N`, `∑ D ω² = N t`), twist sharing and the bound
`(b − ka/2)² ≤ (ka/2)²` for `a > 0` (`b ≤ ka`), the pairs `(4,7)`, `(5,8)`, `(4,18)`, `(6,4)`,
`(8,4)`, `(12,4)` and `(361,4)` stay feasible on exactly the same branches as before. So no
uniform contradiction for these Pell-type families comes from moments `j ≤ 2`, unit moments,
twist sharing and these inequalities.

### 4. Frontier

LP-feasible frontier pairs with `N, k ≤ 40` (open): (4,7), (4,18), (4,38), (5,8), (6,4), (6,9), (6,40), (7,6), (8,4), (8,7), (8,11), (8,12), (8,16), (9,4), (9,12), (10,12), (10,13), (10,15), (11,4), (11,6), (11,14), (12,3), (12,4), (12,5), (12,7), (12,9), (12,11), (12,15), (14,8), (14,17), (15,16), (15,18), (16,3), (16,4), (16,5), (16,6), (16,7), (16,9), (16,16), (16,19), (16,34), (16,35), (17,16), (17,20), (18,3), (18,4), (18,8), (18,21), (18,34), (19,38), (20,3), (20,4), (20,5), (20,13), (20,14), (20,23), (20,26), (21,4), (21,24), (22,25), (23,10), (23,26), (24,3), (24,4), (24,20), (24,23), (24,25), (24,27), (24,29), (25,4), (25,6), (25,8), (25,28), (26,11), (26,14), (26,20), (26,29), (27,4), (27,6), (27,10), (27,14), (27,30), (28,3), (28,5), (28,7), (28,11), (28,13), (28,29), (28,31), (28,35), (28,39), (29,4), (29,10), (29,32), (30,4), (30,33), (31,4), (31,34), (32,3), (32,4), (32,5), (32,6), (32,7), (32,8), (32,10), (32,11), (32,17), (32,19), (32,35), (33,4), (33,8), (33,36), (34,12), (34,33), (34,37), (35,24), (35,38), (36,3), (36,4), (36,5), (36,6), (36,7), (36,8), (36,9), (36,10), (36,11), (36,14), (36,19), (36,31), (36,33), (36,39), (37,24), (38,4), (38,6), (38,12), (38,14), (38,21), (39,6), (39,8), (39,26), (39,38), (40,3), (40,4), (40,6), (40,17), (40,32).
Pell-type examples: `(4,7)` (`s = 2`), `(5,8)` (`s = 5`), `(4,18)` (`s = 13`), `(361,4)` (`s = 5`).

## Round: the four papers, a two-moment criterion, and the case `N = 2`

**Outcome.** `budget_core` is still the only `sorry`, and `lake build` succeeds. Every new
result depends only on `propext`, `Classical.choice` and `Quot.sound` (no `native_decide`).
New in this round:

* `budget_core` is now proved in Lean for **`rankOneN X = 2`** and every `k ≥ 3`
  (`isEmpty_centreDataEven_N_two`). This covers `ℤ/2 + 8`.
* `ℤ/3 + 18` (stretched Haagerup–Izumi multiplicity `r = 6`) is excluded in Lean
  (`no_sphericalRealization_N3_K18`).
* There is a new uniform **two-moment criterion** (`isEmpty_centreDataEven_of_twoMoment`). It
  holds for every squarefree `s > 1` and uses the second moment together with `ν₂(X) = ±1`.

The paper sources are in `papers/`. They are not part of the Lean build.

### 1. What the papers prove for near-groups `G + k|G|`, `k ≥ 2`

Notation: `n = |G|`, `m = kn`, `d = (m + √(m² + 4n))/2`.

**Izumi, arXiv:1512.04288 ("A Cuntz algebra approach …").** All of his own results are
for **C\*** near-group categories.

* **Structure (`m ≥ n`, `d` irrational).** `G` is abelian and `m` is a multiple of `n`. The
  category is encoded by:
  - a nondegenerate symmetric bicharacter `⟨·,·⟩` on `G` with a quadratic refinement `a`;
  - `k = m/n` characters `χ_t` with phases `c_t`, satisfying
    `Σ_g a(g) χ_t(g) = √n c_t^{-3}`;
  - matrices `B_t(g)` with `√n B(g)` unitary;
  - the polynomial system of the irrational-case theorem (equations (p1)–(p10)).

  These equations are the associativity (pentagon) constraints written in Cuntz-algebra
  coordinates.
* **Classification results.**
  - `ℤ/3 + 6`: exactly two categories (complex conjugates).
  - No C\* near-group `ℤ/4 + 8` and no `ℤ/2×ℤ/2 + 8`.
  - A direct proof that `ℤ/2 + 4` does not exist.
  - Lists of solutions with `k = 1`.
* **Results cited, not reproved.**
  - Ostrik [O13, "Pivotal fusion categories of rank 3"]: no near-group for `G = ℤ/2` with
    `m ≥ 3`. This excludes `ℤ/2 + 2k` for all `k ≥ 2`, including `ℤ/2 + 8`, for pivotal
    categories.
  - Larson [L14, "Pseudo-unitary non-self-dual fusion categories of rank 4"]: no near-group
    for `G = ℤ/3` with `m ≥ 7`. This is stated for **pseudo-unitary** categories and would
    exclude `ℤ/3 + 18` and every `ℤ/3 + 3r` with `r ≥ 3` in that setting. The papers do not
    say whether it extends to non-pseudo-unitary spherical categories.
* **For `k ≥ 3` and `|G| ≥ 4`** the paper proves **no** existence or nonexistence theorem.
  It does not treat `ℤ/4 + 28` or `(361, 4)`.

**Evans–Gannon, arXiv:1208.1500 ("Near-group fusion categories and their doubles").**

* They obtain the modular data of the double only for `m = n − 1` and `m = n` (`k ≤ 1`).
* For `m = kn` with `k ≥ 2` they give only partial structure: their Theorem 4 equations, and
  the criterion that the half-braidings `α_g` exist iff `ḋ z(g)` is independent of `z`. They
  remark that, as far as they know, `m > n` may never be realised.
* There is no theorem for `k ≥ 3`.

**Grossman–Izumi, arXiv:1906.07397 ("Infinite families of potential modular data …").**

* Their families are tied to near-groups with `k = 1` (multiplicity `|A|`) and `k = 2`
  (multiplicity `2|A|`; their conjecture on the centre of a near-group with multiplicity
  `2|A|`).
* They give nothing for `k ≥ 3`.

**Haagerup–Izumi, arXiv:2609.25185 ("On Haagerup–Izumi fusion categories").**

* They construct Haagerup–Izumi categories for all odd cyclic `N`, together with the
  associated near-groups `(ℤ/N × ℤ/N, N²)` (`k = 1`) and a non-cyclotomic example.
* They give nothing for `k ≥ 3`.

**Conclusion for `budget_core`.**

* In the pointed case (near-groups with `k ≥ 3`), the literature excludes only:
  - `G = ℤ/2`, by Ostrik (pivotal);
  - `G = ℤ/3`, by Larson (pseudo-unitary).
* No paper constructs a near-group with `k ≥ 3`, so none supplies a counterexample.
* The pentagon equations (Izumi (p1)–(p10)) are derived only for C\* categories, in Cuntz
  algebra coordinates. Deriving them from this project's `SphericalRealization` would mean
  formalizing Izumi's whole reconstruction: the endomorphism `ρ`, the isometries
  `S_g, T_t`, and Frobenius reciprocity in a type II/III factor. I judged this out of reach
  and did **not** formalize it (task 3 not done).

### 2. The test families

Legend: FM = first-moment criterion, TM = two-moment criterion (both are Lean theorems).
"LP" is an exploratory exact LP of the first two moments (`scripts/moment_lp.py`); it is
**not** machine-checked.

| family | `(N, k)` | `κ²+4N = f² s` | Lean status | literature |
|---|---|---|---|---|
| `ℤ/2 + 8` | (2, 4) | `72 = 6²·2` | **excluded** (`isEmpty_centreDataEven_N_two`, TM) | Ostrik [O13] (pivotal) |
| all `ℤ/2 + 2k`, `k ≥ 3` | (2, k) | — | **excluded** (`isEmpty_centreDataEven_N_two`) | Ostrik [O13] |
| `ℤ/3 + 18` (`r = 6`) | (3, 6) | `336 = 4²·21` | **excluded** (`no_sphericalRealization_N3_K18`, TM) | Larson [L14] (pseudo-unitary) |
| `ℤ/3 + 24` (`r = 8`) | (3, 8) | `588 = 14²·3` | open: survives FM, TM and LP | Larson [L14] (pseudo-unitary) |
| `ℤ/3 + 90` (`r = 30`) | (3, 30) | `s = 3` | open: survives FM, TM | Larson [L14] (pseudo-unitary) |
| `ℤ/3 + 336` (`r = 112`) | (3, 112) | `s = 3` | open: survives FM, TM | Larson [L14] (pseudo-unitary) |
| `ℤ/4 + 28` | (4, 7) | `800 = 20²·2` | open: survives FM, TM and LP | none |
| `(361, 4)` | (361, 4) | `s = 5` | open: survives every proved constraint (previous rounds) | none |

For `N = 3` with `k ≤ 200`, the only `k` that survive FM and TM are `8, 30, 112`. All three
have `s = 3`: they form the Pell family `f² − 3k² = 4` (exploratory count).

**Grossman–Izumi data versus the proved constraints.** FM and TM do not assume `k ≥ 3`, so
they must not exclude any near-group that exists. I checked every `(N, k)` with `k ∈ {1, 2}`
and `N < 200`; this check is exploratory and not machine-checked. FM/TM exclude only:

* `(1, 2)`: the rank-2 ring `X² = 1 + 2X`, which is not categorifiable (Ostrik);
* `(2, 2)`: `ℤ/2 + 4`, which does not exist (Ostrik; Izumi gives a direct proof).

All `k = 1` families (Evans–Gannon, Grossman–Izumi family 1, Haagerup–Izumi) and all `k = 2`
families (Grossman–Izumi multiplicity `2|A|`, including `ℤ/3 + 6`) are untouched. They are
consistent with every proved constraint I tested. The exploratory LP also finds the known
cases `(2,1), (3,1), (4,1), (5,1), (3,2)` feasible.

### 3. New Lean results (no `sorry`)

| Result | File |
|---|---|
| `EvenCert.JointBound` (a joint bound `c·|T(y g)| − T(y) − T(y²) ≤ B` over roots of unity `y`), `JointBound.of_primary`, `ntr_sq_eq_of_coprime_two` | `JointGaussBound.lean` |
| `Profile`, `jointRho`, `jointCost`, **`exists_sqrt_jointBound`** (a joint Gauss bound for every squarefree `s > 1`) | `JointGaussProfile.lean` |
| `isEmpty_centreDataEven_of_jointBound`, **`isEmpty_centreDataEven_of_twoMoment`**, **`no_sphericalRealization_of_twoMoment`** | `SecondMomentExclusion.lean` |
| `eight_mul_le_three_mul_sqrtCost_sq`, **`isEmpty_centreDataEven_N_two`**, `no_sphericalRealization_N_two`, **`no_sphericalRealization_N3_K18`** | `NTwoExclusion.lean` |

**Two-moment criterion.** Use the notation of the first-moment theorem below, so
`κ² + 4N = f² s` with `s > 1` squarefree. Let `jointCost s` be:

* `1` if `s` is even;
* `1 + max(0, −2ρ)` if `s ≡ 1 (mod 4)`;
* `1 + max(0, ρ)` if `s ≡ 3 (mod 4)`;

where `ρ = ∏_{odd p ∣ s} (−1/(p−1))`. If

  `jointCost(s) · (4N³ + (N²−1)κ²) < H(s)·κ·f·N + 2κ²`,

then there are no even centre data, and hence no spherical realization with irrational `d_X`.

*Proof idea.*

* The second moment `P₂` has rational part `−k²/2`, the same as `P₁`. This uses the indicator
  constraint `ν₂(X) = ±1` (`CentreDataEven`).
* Add the functionals for `P₁` and `P₂`. Their sum is bounded on every root of unity by the
  joint bound: `c|T(yh)| − T(y) − T(y²) ≤ jointCost · (const)`.
* That bound is proved prime by prime, by tracking a "profile" of the Gauss sum `h = √s`
  through an induction over the odd primes of `s`.
* Weak duality then gives the inequality.

**`N = 2`.** Write `κ = 2k` and `κ² + 8 = f² s`.

* If `s ∈ {2, 3}`, the joint cost is `1` and TM applies for all `k ≥ 3`. These are the Pell
  families `k = 4, 24, …` and `k = 5, 19, …`.
* Otherwise `3 H(s)² ≥ 8 s`, and FM applies for `k ≥ 5`.
* The cases `k = 3` (`s = 11`) and `k = 4` (`s = 2`) are checked directly.

### 4. Higher moments and the Pell families

* **Higher moments.** For `j ≥ 3` the moments `P_j` are not determined by the proved centre
  data. They involve the unknown higher indicators `ν_j(X)`. `AllMoments.lean` only gives
  twist-class mass identities. So the "`j ≥ 3` Gauss bound" requested has no fixed right-hand
  side to compare against, and I did not formalize it.
* **Exploratory LP, two moments.** The LP over all roots of unity (Cauchy primes) still finds
  feasible weight vectors for `(3, 8)`, `(4, 7)`, `(5, 8)` and `(4, 18)`. Moment methods alone
  therefore cannot exclude these pairs.
* **The other proved constraints.** For the Pell-type families (`s` small compared with `N`),
  previous rounds showed that `(361, 4)` already satisfies:
  - twist sharing (`TwistSharing.lean`);
  - the `b = 1` relative-centre arithmetic (`RelativeCentreArith.lean`);
  - V-row integrality (`VRowIntegrality.lean`).

  I did not find a combination of these constraints that excludes the Pell families. No
  Pell-family criterion was proved (task 2, second half, not done).

### 5. Precise frontier

* `budget_core` remains open in Lean for `N ≥ 3`, `k ≥ 3`, `(N, k)` not both odd, whenever
  FM and TM both fail. For `N, k ≤ 40` the smallest such pairs are:
  - `(3, 8)`;
  - `(4, 3), (4, 4), (4, 7), (4, 18), (4, 38)`;
  - `(5, 4), (5, 8)`;
  - `(6, 4), (6, 9), (6, 40)`;
  - `(7, 6)`;
  - `(8, 3), (8, 4), …`.

  The full list for `N ≤ 40`, `k ≤ 200` is reproducible with the FM/TM formulas above.
* Excluding them needs genuinely associative information: Izumi's pentagon equations or the
  Ostrik/Larson arguments. In the papers these are available only for C\*/pivotal rank-3 or
  pseudo-unitary rank-4 categories, and they are not derivable from the centre data used here.
* **No counterexample.** None of the papers constructs a near-group with `k ≥ 3`. Evans–Gannon
  suggest none may exist. Every surviving family is open in the literature, except `ℤ/3 + 3r`,
  which Larson excludes in the pseudo-unitary case. So there is no construction to formalize
  (task 4 not applicable).

---


## Round: near-group routes P and C, and a parametric first-moment exclusion

**Outcome.** Neither route wins. `budget_core` is still the only `sorry`, and `lake build`
succeeds. No `native_decide` was added; every new result depends only on `propext`,
`Classical.choice` and `Quot.sound`.

* **Route P (proof):** not completed, even in the pointed case `K = Vec_G^ω`, i.e. near-groups
  `G + k|G|`. The new theorem below excludes **every** `(N, k)` with
  `H(s) k f > 4N + (N² - 1) k²` (notation below). That covers about 88% of the
  `budget_core` pairs with `N, k ≤ 40`, and about 90% of those with `N, k ≤ 100` (exploratory
  count). The pointed case is not special here: the theorem holds for every integral `K`. What
  remains are the pairs where `√(κ² + 4N)` has a squarefree part `s` that is small compared
  with `N`. These include `(361, 4)` (`s = 5`). Excluding them needs the associativity of `C`,
  which is not reachable from the centre data used here (see "Frontier").
* **Route C (counterexample):** no category was constructed, and `¬ Conjecture` was not proved.
  For the stretched Haagerup–Izumi multiplicities over `ℤ/3` (`ℤ/3 + 3r`, `r ≥ 3`), the proved
  constraints give the following:
  - odd `r` is excluded (`N` and `κ` both odd: `CentreData.kappa_eq_N`);
  - `r = 4` is now excluded in Lean (`no_sphericalRealization_N3_K12`);
  - for `r ≤ 400`, only `r = 6, 8, 30, 112` survive the first-moment test (exploratory count).

  I did not have access to the cited papers (Evans–Gannon, Izumi, Grossman–Izumi,
  arXiv:2609.25185) in this session. Their potential modular data were therefore **not**
  checked against the proved constraints. The literature statements above are taken from the
  task description.

### New Lean results (no `sorry`, no `native_decide`)

| Result | File |
|---|---|
| `rootSpan`, `ntr_mul_roots_coprime`, `ntr_mul_of_mem_rootSpan` (normalized trace is multiplicative across coprime cyclotomic parts), `exists_primary_factor`, `exists_root_split`, `GaussBound`, `GaussBound.mul` | `RootTraceMult.lean` |
| `hleg_general` (Euler's criterion, any odd prime), `leg_sum_general`, `ntr_eq_zero_of_primary`, `GaussBound.of_primary`, `gaussBound_odd` (`|T(y g_p)| ≤ p/(p-1)` for **every** root of unity `y`), `gaussBound_two` (`|T(y(η₈+η₈⁷))| ≤ 1`) | `GaussPrime.lean` |
| `sqrtCost`, `ntr_eq_zero_of_sq_rat`, `exists_sqrt_gaussBound`: for squarefree `s > 1` there is `h` with `h² = s`, `T(h) = 0` and `|T(y h)| ≤ s / H(s)` for every root of unity `y` | `SqrtGaussBound.lean` |
| **`isEmpty_centreDataEven_of_firstMoment`**, **`no_sphericalRealization_of_firstMoment`** | `FirstMomentExclusion.lean` |
| `sqrtCost_prime`, `sqrtCost_mul`, `no_sphericalRealization_N2_K6`, `no_sphericalRealization_N3_K12` | `FirstMomentInstances.lean` |

**The theorem.** Let `X` be a rank-one extension with irrational `d_X`, `N = rankOneN X`,
`κ = rankOneKappa X`. Write `κ² + 4N = f² s` with `s > 1` squarefree, and set
`H(s) = ∏_{p ∣ s} H_p` with `H_2 = 2` and `H_p = p − 1` for odd `p`. If

  `4 N³ + (N² − 1) κ² < H(s) · κ · f · N`

(for `κ = N k` this is `4N + (N² − 1) k² < H(s) k f`), then there is no spherical realization.

**Proof.**
1. **Cost of `√s`.** `exists_sqrt_gaussBound` gives `h = ± i^ε ∏_{p∣s} g_p`, where `g_p` is the
   quadratic Gauss sum and `g_2 = η₈ + η₈⁷`, with `|T(y h)| ≤ s/H(s)` for every root of unity
   `y`. Here `T` is the normalized trace.
   - Prime by prime: split `y` into its `p`-primary part and the rest. `T` factorizes over
     coprime cyclotomic parts. If the `p`-primary part has order `≥ p²` (resp. `≥ 16` for
     `p = 2`), every term has non-squarefree order and trace `0`. Otherwise it is a power of `ζ_p`,
     and `T(ζ_p^b g_p) = p/(p−1) · (−b / p)`.
   - The bounds multiply (`GaussBound.mul`).
2. **First moment.** `2 d_X − κ = ε f h` with `ε = ±1`, so `P₁ = −(k/2)(ε f h + k)`. The
   functional `Λ(ξ) = −ε (H(s)/s) T(ξ h)` is `≤ 1` on every root of unity, and its value on
   `P₁` is `H(s) k f / 2`. Weak duality (`CentreDataEven.weak_duality`) bounds this by
   `W = 2N + (N² − 1)k²/2`, which contradicts the hypothesis.

No root of unity is enumerated, and no restriction on the twist orders (Cauchy) is needed. For
`(16, 8)` the inequality is an equality. That case is the one the second moment settles
(previous round).

**Coverage** (`scripts/first_moment_frontier.py`; exploratory, **not** machine-checked):

| range | `budget_core` pairs | excluded by the first moment | surviving |
|---|---|---|---|
| `2 ≤ N ≤ 40`, `3 ≤ k ≤ 40` | 1121 | 926 | 195 |
| `2 ≤ N ≤ 100`, `3 ≤ k ≤ 100` | 7301 | 6597 | 704 |

Survivors with `k ≤ 400`, for small `N` (near-groups `ℤ/N + kN` when `K` is pointed):

| `N` | surviving `k` |
|---|---|
| 2 | 4, 5, 19, 24, 71, 140, 265 |
| 3 | 6, 8, 30, 112 |
| 4 | 3, 4, 7, 18, 38, 41, 117, 239 (`3`, `4` are excluded by the `(4,12)`, `(4,16)` certificates) |
| 5 | 4, 8, 46, 144, 332 (`4` is excluded by the `(5,20)` certificate) |

The survivors in each row follow Pell-type sequences on which `s` stays fixed and small (for
example `s = 2, 3` for `N = 2`). `(361, 4)` has `s = 5` and `H(5) = 4`: the first-moment value
is far below `W`.

### Frontier (precise)

`budget_core` is now open exactly for the even-parity pairs `(N, k)`, `k ≥ 3`, `N ≥ 2`, with
`H(s) k f ≤ 4N + (N² − 1) k²` that the specific certificates do not cover (the certificates
handle `(4,12)`, `(4,16)`, `(5,20)`, `(6,18)`, `(7,28)` and `(16,8)`; the first five are the
`Gaps.lean` certificates, which still use `native_decide`). Roughly, this is
`H(s)/√s ≲ N`. For these pairs, the constraints proved so far (moments of every order, Galois
action, twist sharing, `V`-row integrality, counting identities, and the codegree arithmetic of
`Z_K(C)`) admit the aggregate configurations recorded below (for `(361, 4)`).

Route P would need input from **associativity in `C`**. In the pointed case that means Izumi's
Cuntz-algebra equations for the structure constants of `ρ ⊗ ρ = Σ g + kn ρ`. The project's
interface (`SphericalRealization`, `CentreDataEven`) does not expose F-symbols. Extracting
them would mean choosing bases of the multiplicity spaces of a Mathlib monoidal category and
deriving the pentagon in coordinates. That is a separate large formalization, and even then no
argument for `k ≤ 2` is known to me.

Route C would need an explicit solution of the near-group pentagon with `m = r|G|`, `r ≥ 3`,
over a number field. None is known to me. The smallest candidates not yet excluded are
`ℤ/2 + 8`, `ℤ/2 + 10` (`N = 2`, `k = 4, 5`), `ℤ/3 + 18`, `ℤ/3 + 24`, `ℤ/4 + 28`, and so on.

## Round: the relative centre `Z_K(C)`, and a kernel-checked `(16, 8)`

**Outcome.** `budget_core` is still the only `sorry`; `lake build` succeeds.

* `(16, 8)` is now excluded by a **kernel-checked symbolic proof**. The exclusion no longer uses
  `native_decide` and does not enumerate roots of unity.
* The codegree and Frobenius–Perron arithmetic of `Z_K(C)` (items 2–4) is formalized for an
  arbitrary spherical fusion category of the expected shape. For `(361, 4)` with pointed `Z(K)`
  it forces exactly 361 pure-`X` simples of weight `1`. This **does not exclude** `(361, 4)`:
  a weight-1 configuration passes every codegree test I could run.
* Item 1 is only **started**. `RelCentre.lean` constructs the relative centre `Z_K(C)`
  directly, as half-braidings relative to `K`, and proves it is a monoidal category, with a
  monoidal forgetful functor to `C` and a monoidal restriction functor `Z(C) ⥤ Z_K(C)`. The
  étale algebra `B = 1 ⊕ V`, the equivalence `Z(C)_B ≃ Z_K(C)` and the fusion/spherical structure
  of `Z_K(C)` are **not formalized**. See the end of this section for why.

### New Lean results (no `sorry`; axioms `propext`, `Classical.choice`, `Quot.sound`)

| Result | File |
|---|---|
| `isEmpty_centreDataEven_N16_K128`, `no_sphericalRealization_N16_K128` (statements unchanged), now without `native_decide` | `EvenCertN16K128.lean`, `GaussTrace257.lean` |
| `QuadExt.Shape`: the shape of `Z_K(C)` as hypotheses on a spherical realization | `RelativeCentreArith.lean` |
| `Shape.pure_mul_pure`, `Shape.conj_isCharacter`, `Shape.exists_codegree_conj`, `Shape.dvd_of_pure_weights`, `Shape.not_pure_weight_19_N361_K4` | `RelativeCentreArith.lean` |
| `Shape.inv_dual`, `Shape.sum_mul_inv`, `Shape.pointed_weight_mul_sum`, `Shape.pointed_equal_weights`, `Shape.N361_K4_pointed` | `RelativeCentreArith.lean` |
| `RelHalfBraiding`, `RelCentre` with `MonoidalCategory` instance, `RelCentre.forget` (monoidal, faithful, reflects isos), `RelCentre.ofCenter : Center C ⥤ RelCentre P` (monoidal), `RelCentre.toCenter` (for `P = ⊤`) | `RelCentre.lean` |

**The `(16, 8)` proof** (`EvenCertN16K128.lean`). By Cauchy, every twist order involves only
the primes `2` and `257`. Let `g` be the quadratic Gauss sum of `257`, `T` the normalized trace,
`u(y) = T(y)` and `v(y) = T(y g)/257`. The lemmas of `GaussTrace257.lean`
(`ntr_eq_zero_of_pow`, `ntr_mul_gs_eq_zero`, `eq_pm_zeta_pow`, `uv_pm`) give, for every such
root of unity:
- `u = v = 0` unless `y^514 = 1`;
- otherwise `y = σ ζ₂₅₇ᵇ` with `u = σ`, `v = 0` if `b = 0`, and `u = −σ/256`,
  `v = σ (b/257)/256` if `b ≠ 0`.

The Legendre-symbol facts used (the symbol sums to `0`, and `−1` and `2` are squares mod `257`)
are checked by `decide +kernel`. Euler's criterion links `leg` with `quadraticChar`.

With `2 d_X − κ = 8 ε g`, the moments are `P₁ = −32 − 32 ε g` and `P₂ = −32 + 8 ε (ν − 4t) g`,
and `W = 8192`. Two functionals finish the proof:
- `Λ = −3/2 u(ξ) − ε 511/2 v(ξ) − 1/2 u(ξ²) + ε 3/2 v(ξ²)` is `≤ 1` (`cert_one`) and has
  value `8240 + 12(ν − 4t)`;
- `Λ' = −256 ε v(ξ²)` is `≤ 1` (`cert_two`) and has value `−2048(ν − 4t)`.

Since `ν = ±1`, `ν − 4t ≠ −4`, so one of the two exceeds `W`, contradicting weak duality. The old
certificate data (`checkJ` over `528392` roots) has been removed. The five `Gaps.lean`
exclusions still use their own `native_decide` certificates. They are not in the budget chain
and were not touched.

**The relative-centre arithmetic** (`RelativeCentreArith.lean`). `Shape E' a b` says:
- every simple of `E'` has dimension `a_i + b_i x`, with `x` an irrational root of
  `t² = N + Nk t`;
- each simple is either integral (`a_i > 0 = b_i`) or pure (`a_i = 0 < b_i`);
- `∑ a_i² = N²` and `∑ b_i² = N`.

This is what `Z_K(C) = Z(K) ⊕ M` would satisfy:
- `dim Z_K(C) = DN`;
- `Z(K)` has dimension `N²` and integer dimensions;
- a pure simple has underlying object `b X`, and `∑ (b x)² = DN − N² = N x²`.

Proved consequences:
1. **Pure ⊗ pure** (`pure_mul_pure`): the `Z(K)`-part of `Y_i ⊗ Y_j` has dimension `N b_i b_j`,
   and its `M`-part has weight `κ b_i b_j`.
2. **Conjugate character** (`conj_isCharacter`): `a_i + b_i (κ − x)` is a character. Its
   codegree is `N τ(D)`.
3. **Ostrik for it** (`exists_codegree_conj`): `dim Z_K(C) / f = 1 + kx`, so there are
   `m_i ≥ 0` with `∑ m_i a_i = 1` and `∑ m_i b_i = k`. Hence `k` is a nonnegative integer
   combination of the pure weights. If all pure weights equal `n`, then `n ∣ k`. This is the
   generalization of "a single pure-`X` simple forces `19 ∣ 4`".
4. **Pointed `Z(K)`** (`pointed_weight_mul_sum`): if all integral simples have dimension `1`,
   then `b_j · ∑ b_i = N` for every pure `j`. So all pure weights are equal to some `b` with
   `b² ∣ N`, and there are `N/b²` pure simples. This is the Frobenius–Perron orbit argument:
   invertibles act on pure simples by permutations, and the integral part of `Y_i ⊗ Y_j^*`
   counts the invertibles carrying `Y_j^*` to `Y_i`.
5. **`(361, 4)`, pointed** (`N361_K4_pointed`): `b ∈ {1, 19}` and `19 ∤ 4`, so `b = 1`. There are
   exactly `361` pure simples, each with underlying object `X`.

### Which `(N, k)` survive the `Z_K(C)` arithmetic (informal; partly checked numerically)

With pointed `Z(K)` (e.g. `K = Vec_G`, `G` abelian with `Z(K)` pointed), items 3–5 leave
exactly the weights `b` with `b² ∣ N` and `b ∣ k`. **`b = 1` is always allowed**, so the
codegree/FP arithmetic of `Z_K(C)` kills no pair `(N, k)` outright; it only kills the
single-simple configuration when `√N ∤ k`.

For `b = 1`, write `G' = Inv Z(K)` (order `N²`) and `H` for the common stabilizer (order `N`).
Then `M ≅ G'/H` as a `G'`-set. One checks:
- every character of `G'` that is nontrivial on `H` extends by `0` on `M`, with codegree `N²`;
  its Ostrik ratio is `D/N = 2 + kx`;
- every character of `G'/H` extends with `ψ(Y_m) = t χ(m)`, where
  `t² = λ_χ t + N χ(c₀)` (`λ_χ` is the Fourier coefficient of the `M`-part of `Y₀ ⊗ Y₀`).

The **uniform ring** `R(N, k)` has
- labels `Z/N × Z/N ⊔ Z/N`;
- `Y_m Y_n = ∑_u (u, m+n) + k ∑_p Y_p`.

It is a fusion ring whose characters have Ostrik ratios `2 + kx`, `1 + (k/2) x` and `1 + kx`.
It passes all of them exactly when `k` is even.

`scripts/relcentre_uniform_ring.py` is an exploratory script, **not machine-checked**. For
`(N, k) = (4, 2), (4, 4), (9, 2)` it checks the fusion axioms, all `N² + N` characters and all
Ostrik ratios. For `(4, 3)` it reports the predicted failure. For `(361, 4)` (`k = 4` even) the
same closed formulas show that the uniform ring passes these tests (hand computation; the
script was not run at that size). The two ratios must also be dimensions of simples of
`Z(Z_K(C)) ≅ Z(K) ⊠ Z(C)^rev`, i.e. there must be simples of `Z(C)` with `(a, b) = (2, 4)` and
`(1, 2)`; both are allowed by every constraint known for `Z(C)`.

**Conclusion for item 3:** the formal-codegree / Galois arithmetic of `Z_K(C)` gives
`k ∈ ℕ·{b_i}`, and in the pointed case a common weight `b` with `b² ∣ N` and `b ∣ k`. It does **not** produce a
contradiction for any `k ≥ 3, N ≥ 2`. In particular, `(361, 4)` survives with `b = 1`.

### Corrections to the previous round's notes (informal)

* **The "pairing theorem" (note 1 below) is false as stated.** Take any character `φ ≠ dim` of
  `K₀(K)`. It extends to a character of `K₀(C)` with `X ↦ 0`, because `φ(∑ d_c c) = 0`. Its
  codegree is the codegree `f_φ` of `K`, and Ostrik's theorem in `C` (proved:
  `exists_codegree`) gives a simple `Z` of `Z(C)` with `dim Z = D/f_φ = 2N/f_φ + (κ/f_φ) x`.
  For pointed `K`, `f_φ = N`, so `(a_Z, b_Z) = (2, k)`. When `Z(K)` is pointed, the pairing
  theorem would force `a = 1`.
  This matches the known doubles of near-group categories `G + |G|`, which contain simples of
  dimension `2 + x`.
* So the `(361, 4)` configuration in the previous round must contain simples with
  `(a, b) = (2, 4)` (one for each of the 360 nontrivial characters of `ℤ/361`, if these simples are
  distinct). Replacing four `(1, 2)` simples by one `(2, 4)` simple (weight `w = 0`, same twist)
  preserves every moment and counting identity. The configuration therefore
  still survives (informal).

### Why item 1 (étale algebra `B`, `Z(C)_B ≃ Z_K(C)`) is only started

`RelCentre.lean` covers the first layer: the monoidal category `Z_K(C)` and its functors to and
from `C` and `Z(C)`. The construction of `Z(C)` as a modular category took roughly forty files
(`Centre*.lean`, `CentreLayer*.lean`). Finishing `Z_K(C)` would mean redoing most of that
for half-braidings relative to `K` (or for `B`-modules in `Z(C)`):
- monoidal, abelian and rigid structure;
- semisimplicity and finiteness;
- the pivotal and spherical structure;
- the fusion-ring realization.

The analysis above shows that the payoff for `budget_core` would be nil. Every arithmetic
consequence of `Z_K(C)` I could extract is already proved conditionally (`QuadExt.Shape`), and
none of them excludes `(361, 4)`. Making them unconditional would not close `budget_core`.

## Previous round: pure-`X` simples, full modular data, test cases `(361, 4)` and `(16, 8)`

**Outcome.** `budget_core` is still the only `sorry`. Test case `(16, 8)` is now **excluded**
in Lean. Test case `(361, 4)` **survives** every constraint from items 1–4 that can be
evaluated without the (unknown) `S`-matrix rows of the pure-`X` simples. An explicit
surviving configuration is recorded below, so items 1–4 cannot prove `budget_core` on their
own. No candidate category realizing `(361, 4)` was found, so there is no counterexample to
MB either.

### New Lean results (all build; no `sorry`)

| Result | File | Axioms |
|---|---|---|
| `no_sphericalRealization_N16_K128`, `isEmpty_centreDataEven_N16_K128`: no spherical realization with irrational `d_X`, `N = 16`, `κ = 128` | `BudgetTestCases.lean`, `EvenCertN16K128.lean` | standard (since this round: kernel-checked symbolic proof, no `native_decide`) |
| `SphericalRealization.vRow_norm_dvd` (**Verlinde integrality of the `V`-row**, item 2): for every simple `Z` of `Z(C)`, `a_Z² + N k a_Z b_Z − N b_Z²` divides `(4 + k² N) a_Z²` | `VRowIntegrality.lean` | `propext`, `Classical.choice`, `Quot.sound` |
| `vRow_test_361_4`: for `(N, κ) = (361, 1444)`, a simple of `Z(C)` with `a_Z = 1` has `b_Z ∈ {0, 2, 4}` | `BudgetTestCases.lean` | same |
| `CentreDataEven.sum_b_dim`, `sum_a_dim`, `sum_counting`, `sum_b_sq_pure_add`, `mult_unit_eq_zero_of_a_eq_zero` (**induction counting identities**, item 1): `∑ b_Z dim Z = D x`, `∑ a_Z dim Z = D N`, hence `∑ a b = κ N`, `∑ b² = 2N + κ²`, `∑ a² = 2N²`; pure-`X` simples have `[F Z : 𝟙] = 0` | `InductionCounting.lean` | same |

**How `vRow_norm_dvd` is proved.** Take `τ` with `τ x = κ − x` and the Galois permutation `π`
of the simples (`exists_galois_perm_om`). Orthogonality gives `dim(π 𝟙) = ±(1 + k x)`, since
`D = (1 + k x) τ(D)`. Galois symmetry and the symmetry of `S` then give the whole row
`S_{Z, π𝟙} = ±(1 + k x) τ(dim Z)`. The eigenvalue `λ = S_{Z, π𝟙}/dim Z` is an algebraic
integer (`isIntegral_of_isCharacter`), and `λ + τ λ = ±T / Nm(dim Z)` with
`T = (2 + k²N) a² − 2κ a b + 2N b²`. A rational algebraic integer is an integer, and
`T + 2 Nm = (4 + k² N) a²`. For pure-`X` simples (`a = 0`) the condition is empty, since
`λ = −1`.

**Why `(16, 8)` dies (correcting the previous round).** For `(16, 8)`, `s = 257` and
`H = φ(257) = 256`. The first moment needs mass `≥ (c k / 2) H = 32 · 256 = 8192 = W`.
Equality forces every unit of square mass onto twists of order exactly `257` with a fixed
quadratic-residue label. Squaring preserves that label (`2` is a square mod `257`), so the
second moment would force `P₂ = P₁`, i.e. `ν₂(X) = 4(t₂ − 1) ∈ 4ℤ`, contradicting
`ν₂(X) = ±1`. The certificates `A₂₅₇`, `B₂₅₇`, `Z₂₅₇` of `NOTES_section4_4.md` turn this into a
strict inequality on every branch. (This round replaced that enumeration by the symbolic proof
described above.) The previous round's statement that `(16, 8)` survives
looked only at the first moment.

### Test case `(361, 4)`: the surviving configuration

Data: `N = 361 = 19²`, `k = 4`, `κ = 1444`, `κ² + 4N = 646² · 5`, `s = 5`,
`x = 722 + 323√5 = 19 φ⁹`, `1 + 4x` is a unit, and the Cauchy primes are `{2, 5, 17, 19}`.
Exploratory script, **not machine-checked in Lean**: `scripts/budget_361_4_aggregate.py`
(exact arithmetic in `ℚ(√5)`; prints `ALL CHECKS PASSED`).

* `K = Vec_{ℤ/361}`, `Z(K) = D(ℤ/361)`: 130321 invertible simples `Y = (g, χ)` with twist
  `χ(g)`, and `t_j = #{g : j g = 0}`.
* `a > 0` simples, two over each `Y`, both with `a = 1` and twist `θ_Y`:
  - for the 361 `Y = (0, χ)` (twist 1, including `Y = 𝟙`, which gives `𝟙` and `V`):
    `(a, b) = (1, 0)` and `(1, 4)`, so `w = 4 + 4`;
  - for the other 129960 `Y`: `(1, 2)` twice, so `w = 0`.
* pure-`X` simples, all with `b = 1`, total mass `Π₀ = 1040402`:
  - twist `ζ₅^{±1}`: 3230 each; twist `ζ₅^{±2}`: 3876 each;
  - twist `−ζ₅^{±1}`: 1938 each;
  - twist `1`: `323 + 342`; twist `−1`: 969;
  - each primitive 8th root of unity: 255170.

Checks passed:
- item 1: counting identities;
- total square mass `W + k²/2`;
- item 4: for **every** `j` modulo `M = 14440`, the forced indicator
  `ν_j(X) = 2t_j + (∑_Z w_Z θ_Z^j)/(2x − κ)` is an algebraic integer, with `ν₀ = x`,
  `ν₁ = 0`, `ν₂ = 1`, `ν₃ = 4`, `ν₄ = 3 − 316√5`, …, and both conjugates satisfy
  `|ν_j| ≤ dim Hom(𝟙, X^{⊗j})` (`n_j = 1, 0, 1, 1444, 2085497, …`);
- item 2: every `V`-row eigenvalue `(1 + 4x) τ(dim Z)/dim Z` is integral; the Verlinde
  numbers `dim Hom(𝟙, V^{⊗m}) = 1, 0, 1, 16, 92449, 534164544, …` (`m ≤ 8`) are nonnegative
  integers;
- item 3 (Dong–Lin–Ng `T`-compatibility, used as an external input, not formalized): the
  configuration is invariant under `θ ↦ θ^{u²}`, and every twist order uses only
  the Cauchy primes;
- twist sharing and the pairing `(a, b) ↔ (a, k a − b)` hold by construction.

Remarks:
- `dim Hom(𝟙, V^{⊗3}) = 16` forces `V ⊗ V = 𝟙 ⊕ 16 V ⊕ (simples with [F:𝟙] = 0)`, which
  is consistent with `F(V ⊗ V) = (1 + 4X)²`.
- What could **not** be checked: Verlinde integrality for products involving pure-`X`
  simples. That needs their `S`-rows, i.e. the half-braidings, and is not determined by
  any of the data above. The rank of such a centre is at least `2 · 361² = 260642` (about
  `1.3 · 10⁶` in this configuration), which puts an exhaustive search over full modular data
  out of reach. The configuration is **not** claimed to be the modular data of
  a category.

### Further research notes from this round (informal, not formalized)

1. **Pairing theorem for `a > 0` simples.** Assume `B = 𝟙 ⊕ V`, `Z(C)_B ≅ Z_K(C)`, local
   modules `= Z(K)`. Then:
   - `U(V) = 𝟙 ⊕ P_V` with `P_V` pure-`X`;
   - `I'(Y) = Z_Y ⊕ Z'_Y` for every `Y ∈ Irr Z(K)`, with distinct summands for distinct `Y`;
   - so the `a > 0` simples are exactly `2 · rank Z(K)` simples, with `(a, b) = (d_Y, b_Y)`
     and `(d_Y, k d_Y − b_Y)` and twist `θ_Y`.

   At the level of the moment data this adds nothing beyond twist sharing and `b ≤ k a`.
2. **`V`-row.** Galois symmetry gives `S_{V,Z} = −b_Z x` for pure-`X` `Z` and
   `S_{V,Z_Y} = dim Z'_Y`, so `S_{Z, 𝟙 ⊕ V} = 0` on pure-`X` simples. The numbers
   `dim Hom(𝟙, V^{⊗m})` depend only on `{dim Z}` and on the pure-`X` mass `Π₀`. For
   `(361, 4)` with `Z(K)` pointed, they force `361 ∣ #{Y : b_Y = 2}`.
3. **Characters of pure-`X` simples vanish on the induction ideal.** `χ_U(I(V)) = 0` for
   every `V ∈ C` when `[F U : 𝟙] = 0`, since `Z ⊗ I(𝟙) = I(F Z)` and `χ_U(I(𝟙)) = 0`. This
   gives linear constraints `∑_W [F W : c] S_{U,W} = 0` on the unknown rows.
4. **The relative centre.** `Z_K(C) = Z(K) ⊕ M_X`, where `M_X` is pure-`X` with
   `∑ m_i² = N`. If `M_X` has a single simple (`N = n²`, `m = n`), then `Z_K(C)` is itself a
   rank-one extension `R(Z(K), n³ k)` with irrational `d`. `ds_lemma_4_3` then forces
   `n ∣ k`, so for `(361, 4)` this would be impossible (`19 ∤ 4`). The number of simples of
   `M_X` is not determined by the data above.
5. **The uniform mechanism.** In the cases examined, constraints 1–4 kill a pair `(N, k)` when
   the first moment is tight or nearly tight, i.e. when `√s` is large compared with `N`; `(16, 8)` is
   such an equality case. When `s ≪ N²` (the family of `(361, 4)`), the pure-`X` part can
   carry the `√s` moment at twists of order `5` and `10` and absorb the rest at 8th roots of
   unity. Every Galois, indicator and `V`-row constraint is then satisfiable. A proof of
   `budget_core` therefore needs input beyond items 1–4: `S`-rows of pure-`X` simples,
   associativity in `C`, or the structure of `M_X`.

## Proved (no `sorry`; axioms `propext`, `Classical.choice`, `Quot.sound`)

* `AutoTQFT.budget_spherical_odd` (`Budget.lean`): `budget_of_centreData_odd` + `centreData_exists`.
* **Sphericity removal**: `AutoTQFT.FusionRealization.sphericalCategorifiable_of_rankOne`
  (`SphericalOfRankOne.lean`, using `SphericalLift.lean`). If `R` is categorifiable, `X` spans
  a rank-one extension, `d_X` is irrational and `κ > 0`, then `R` itself is *spherically*
  categorifiable.
  - In the pivotalization (`PivData R`), the codegree arithmetic of `DSGeneral.lean` is sharp:
    `Q = N`, `N̂ = N`, `λ = ±κ` (`DSGeneral.core_arith_sharp`). So every label `i` has a lift
    `(i, b i)` whose spherical dimension is `d_i` (for `i ≠ X`), or an irrational root `y` of
    `t² = N + κ t` (for `i = X`) (`FusionRealization.exists_positive_lift`).
  - Comparing the dimension character with this character of `R`, a product of chosen lifts
    never contains an unchosen lift (positivity of the `d_c` and irrationality of `y`). So the
    chosen lifts form a fusion subring isomorphic to `R`, and its supported subcategory is a
    spherical realization of `R` (`SubSph.subSph`, `SphericalCategorifiable.of_isIso`).
* `AutoTQFT.budget_theorem` is proved **from** `budget_spherical`. A violator has a rank-one
  maximizer with irrational `d_X` and `κ ≥ 2N + 1 > 0`, so the previous item applies.
* `AutoTQFT.CentreDataEven.conj_first_moment_bound` and `k_le_two_of_rankOneN_eq_one`
  (`RankTwoExclusion.lean`):
  - A Galois automorphism exchanging `x ↔ κ − x` maps the first moment `P₁` to another moment,
    so `(k/2)|2(κ−x) − κ + k| ≤ W` as well as `(k/2)|2x − κ + k| ≤ W`.
  - For `N = 1` (rank 2, `W = 2`) the two bounds multiply to `k² ≤ 4`.
* `AutoTQFT.budget_spherical` is proved **from** `budget_core`. The cases handled are:
  - `k ≤ 2`, which is not a violator;
  - `N = 1`, by the previous item;
  - odd `N` with odd `k`, by `CentreData.kappa_eq_N`.

## Research notes formalized in this round (no `sorry`; axioms `propext`, `Classical.choice`, `Quot.sound`)

These are proved results about a spherical realization and its Drinfeld centre. They are
**not** yet enough to close `budget_core`; see the analysis below.

* **Note 2: Galois action on the simples of `Z(C)`** (`GaloisCharacters.lean`,
  `GaloisAlgebraic.lean`, `GaloisCentre.lean`).
  - `exists_galois_perm` / `exists_galois_perm_complex`: if the columns of an invertible matrix
    `Ω` are exactly the characters of a based ring, every field automorphism permutes them.
    `isIntegral_of_isCharacter`: character values are algebraic integers.
  - `exists_galois_swap`: an automorphism of `ℚ̄ ⊂ ℂ` sending `x = dim X` to `κ − x`.
  - `SphericalRealization.aZ`, `bZ`: the weights `a_Z = Σ_{c≠X} d_c [Z : c]` and
    `b_Z = [Z : X]` of a centre object. `dZ_eq_aZ_add`: `dim Z = a_Z + b_Z x`.
  - `om_isCharacter`, `orth_om`, `exists_galois_perm_om`: the normalized `S`-columns
    `S_{Z,W}/dim W` of the modular centre are the characters of its fusion ring, so Galois
    automorphisms permute the simples of `Z(C)` (Galois symmetry of `S`).
  - `exists_galois_ab_perm`: for the automorphism exchanging `x ↔ κ − x` there is a permutation
    `σ̂` of the simples sending `(a, b)` to `(a, k a − b)` when `a > 0`, and fixing `(0, b)`.
  - `bZ_le_k_mul_aZ`: `b_Z ≤ k a_Z` whenever `a_Z > 0`.
* **Note 3: twist sharing** (`TwistSharing.lean`).
  - Splitting lemmas (`exists_split_X`, `split_comm`, `supp_tensor_of_fusion`,
    `hom_eq_zero_of_disjoint_supp`): the `K`-part of a centre object is a retract compatible with
    the half-braiding restricted to `K`, so it compresses to an object of `Z(K)`
    (`compressHalfBraiding`, `compressCentre`) with the same twist scalar
    (`twistMor_comp_of_compress`, `compress_twist_scalar`, `twist_eq_of_split_mono`).
  - `twist_mem_integralPart_twists`: **the twist of every simple `Z` of `Z(C)` with `a_Z > 0` is
    the twist of a simple of `Z(K)`**; with `CauchyCentre`, its order involves only primes
    dividing `N`.
  - This is shown directly by restricting half-braidings to `K`. The full statement
    "`B`-modules in `Z(C)` form `Z_K(C)` and local modules form `Z(K)`" is not formalized; the
    twist statement is the part used below.
* **Item 3: all moments** (`AllMoments.lean`).
  - `fourier_class_sum`: discrete Fourier inversion for weights at `M`-th roots of unity.
  - `CentreDataEven.twist_class_mass`: for every `M`-th root of unity `ω`,
    `M · Σ_{θ_Z = ω} (b_Z − k a_Z/2)² = Σ_{m<M} ω⁻ᵐ P_m`, where `P_m` is the right-hand side of
    `moments_at`. Together these are equivalent to the moment equations for all `m`.
  - `twist_class_mass_eq_zero`: a twist value carried by no centre simple (other than `𝟙`, `V`)
    has vanishing transformed moment data.

### Analysis after this round (informal, not machine-checked)

* **The per-twist equations do not exclude the hard families.** Taking Fourier transforms of
  `A_j = 2N t_j` gives, for each twist value `ω`,
  `Σ_{θ_Z=ω} a_Z² = 2α_ω` and `Σ_{θ_Z=ω} a_Z b_Z = k α_ω` with `α_ω = Σ_{θ_Y=ω} (dim Y)²` over
  `Z(K)`. So twist sharing (note 3) already follows from the moment equations. The extra
  information is the pairing `(a, b) ↔ (a, ka − b)` and `b ≤ ka` (note 2).
* **Pure-`X` simples are unconstrained.** Simples with `a_Z = 0` can carry any `M`-th root of
  unity as a twist, and their weights `w_Z = b_Z²` are only bounded by the total mass. Notes 1–3
  constrain the `a > 0` part but leave this freedom. The linear-programming relaxation over all
  moments, with integer weights, is therefore still feasible for the families noted below. These
  feasibility checks are exploratory computations, not verified in Lean.
  - `(N, k) = (361, 4)`, `s = 5`: `K` has odd order, so `t_2 = 1`. The `a > 0` part can sit on
    twists of `Z(K)` and the pure-`X` part can absorb the remaining Fourier mass. No
    contradiction found.
  - `(4, 4)`: already excluded by `no_centreDataEven_N4_K16` (`Gaps.lean`, exact certificate).
  - `(16, 8)`: an equality case of the `j = 1` bound. Notes 2–3 do not change the `j = 1`
    certificate, because its slack sits on pure-`X` simples. **Superseded:** the `j = 2`
    moment breaks the tie and `(16, 8)` is excluded (`no_sphericalRealization_N16_K128`, see
    the section at the top of this file).
* **Associativity (item 4).** For near-groups (`K` pointed) the case `κ = Nk`, `k ≥ 3` is the
  open part of the Evans–Gannon `m ≤ 2|G|`-type question; the only known example with `k ≥ 2`
  is the `ℤ/3` near-group with `κ = 6` (`k = 2`). We know of no classification covering
  `k ≥ 3`, so `budget_core` (which also allows non-pointed `K`) is an open problem. No candidate
  category was found either, so there is no counterexample.
* **Status:** `budget_core` keeps its `sorry`. Candidate further inputs:
  - fusion rules of `Z_K(C)` and the `B`-module structure (the dimension of each `B`-module is
    divisible by `dim B = 2 + kx`);
  - Frobenius–Schur indicators of `X` beyond `ν_2`;
  - pentagon constraints on the `X ⊗ X ⊗ X` block.

## What remains: exactly one `sorry`

```lean
theorem budget_core {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    (E : SphericalRealization R) (F : FPDim R) (X : ι) (h : R.IsRankOneExtension X)
    (hirr : Irrational (F.d X)) (D : CentreDataEven E X) (hk : 3 ≤ D.k)
    (hN : 2 ≤ R.rankOneN X) (hpar : ¬ (Odd (R.rankOneN X) ∧ Odd D.k)) : False
```

Filling `budget_core` makes `#print axioms AutoTQFT.budget_theorem` show only `propext`,
`Classical.choice` and `Quot.sound`. No other part of the chain uses `sorry` or `native_decide`.

The five exclusions `no_centreDataEven_N*_K*` in `Gaps.lean` are **not** used in the budget
chain. They still rely on the `native_decide` checks in `EvenCert*.lean`. Their loops run over
all `j < K`, with `K` up to `659344`, and use array lookups and Mathlib's `totient`/`moebius`.
That makes a direct `decide`/`decide +kernel` replacement infeasible. A kernel-checkable version
needs the closed form of the Galois-averaged coordinates of a root of unity over `ℚ(√s)`:
the coordinate is zero unless `δ ∣ m`, and has absolute value `h|μ(q)|/φ(m)` for `m = δq`.
Equivalently it needs conductor theory and Gauss sums for real quadratic characters of
arbitrary conductor. With that closed form, the checks reduce to divisors of `K`.

## Research notes on `budget_core` (informal; *not* formalized, *not* machine-checked)

Throughout, `C` is spherical with ring `R(K, κ)`, `κ = Nk`, and `x = dim X`. Each simple `Z` of
`Z(C)` has `F(Z) = a_Z + b_Z X`, with `a_Z` the `K`-part weighted by the `d_c`.

1. **Units.** For `u` prime to the twist modulus, Galois symmetry of the indicators of the
   integral part gives `t_u = 1`. Then `ν_u(X) = 0` if `σ_u` fixes `√s`, and `ν_u(X) = k` if it
   exchanges the roots. (Consistent with Cor. 4.5, where `u = 2`.)
2. **Galois action on `Z(C)`.** Take the Galois permutation `σ̂` of simples for an automorphism
   exchanging `x ↔ x'`. It satisfies `dim σ̂Z = ±(D/D') σ(dim Z)`, and maps `(a, b)` to
   `(a, ka − b)` when `a > 0`. In particular `b_Z ≤ k a_Z` whenever `a_Z > 0`. Pure-`X` simples
   (`a = 0`) go to pure-`X` simples with the same `b`. This explains the completed-square
   weights `(b − ka/2)²`.
3. **An étale algebra.** The subalgebra of `I(𝟙)` attached to `K ⊂ C` should be `B = 𝟙 ⊕ V`,
   with `dim B = 2 + kx = D/N`. Then:
   - `Z(C)_B` should be `Z_K(C)` and the local modules `Z(K)`.
   - The `B`-module `Y ∈ Z(K)` gives an object of `Z(C)` with `F = 2 dim Y + k dim Y · X`, all of
     whose summands have twist `θ_Y`.
   - Consequently every simple with `a_Z > 0` has its twist among the twists of `Z(K)`, whose
     orders involve only primes dividing `N`. These simples come in `σ̂`-pairs
     `(a, b), (a, ka − b)` over a single `Y`, or are `σ̂`-fixed with `b = ka/2`.
4. **Numerics (exploratory scripts, not verified).** The `j = 1` Galois-averaged dual bound
   (mass needed `≥ k²/2 + (H/h)(kc/2)` when `4 ∣ δ`, similar when `δ` is odd) exceeds `W` for
   most `(N, k)` with `N, k < 80`. It fails on an infinite family where `s` is small compared
   with `N²`, for example `(N, k) = (361, 4)` with `s = 5`, and on equality cases such as
   `(4, 4)` and `(16, 8)`. So moment methods with `j ≤ 2` alone cannot give a uniform proof.
   Some further input is needed, such as items 2–3, the fusion rules of `Z_K(C)`, or
   associativity constraints in `C`.
