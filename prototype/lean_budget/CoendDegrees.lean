import CoendSemisimple
import NonPointedDegrees

/-!
# Degree matching for every rank-one extension

Non-pointed route, items A.2–A.3, now unconditional.  Let `E` be a spherical realization of a
rank-one extension `K ∪ {X}` with irrational `d = dim X`, and let `𝒜 ⊆ End(X ⊗ X)` be the coend
algebra (`CoendSemisimple.lean`: semisimple, `dim 𝒜 = N`, regular trace `N λ`).  Write
`𝒜 ≅ ∏_j M_{n_j}(ℂ)` (Wedderburn).  The coend trace identity
`∑_{c ∈ K} d_c Tr(a | W_c) + d Tr(a | T) = d² λ(a)` (`CoendTrace.lean`), evaluated at the rank-one
matrix units `e_j`, gives the integer identities

  `N (∑_c d_c [W_c : S_j] + d [T : S_j]) = (N + κ d) n_j`,

and the irrationality of `d` splits them.  Consequences (`coend_degree_matching`):

* `⊕_c d_c W_c ≅ 𝒜` and every `W_c = Hom(c, X ⊗ X)` is a simple `𝒜`-module; there is a bijection
  `σ : Irr(K) ≃ Irr(𝒜)` with `n_{σ(c)} = d_c`: **the degree multisets of `K` and of `𝒜` agree**;
* `N [T : S_j] = κ n_j`, i.e. `T = Hom(X, X ⊗ X) ≅ (κ / N) · 𝒜` (`T ≅ k · reg` when `κ = N k`).

`𝒜` plays the role of the dual Hopf algebra `H^*` of the absorption fiber functor
`ω(c) = Hom(X, c ⊗ X)` (whose endomorphism algebra `H = ∏_c End(ω(c))` has degrees `d_c`); the
facts about `H^*` that the route needs are proved here directly for `𝒜`.

* `budget_false_of_coend_degree_mismatch` : the connection to the budget: any Wedderburn
  decomposition of `𝒜` with a degree multiset different from that of `K` is contradictory.
* `budget_false_of_coend_comm` : in particular, if `𝒜` is commutative then `K` is pointed.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module Finset

attribute [local instance 2000] RightRigidCategory.rightDual

/-- Rational coefficient separation over `ℂ`. -/
theorem nat_coeff_eq_of_not_rat {d : ℂ} (hd : d ∉ Set.range (algebraMap ℚ ℂ)) {a b n m : ℕ}
    (h : (a : ℂ) + d * b = n + d * m) : a = n ∧ b = m := by
  by_cases hbm : b = m
  · subst hbm
    refine ⟨?_, rfl⟩
    have : (a : ℂ) = n := by linear_combination h
    exact_mod_cast this
  · exfalso
    have hne : ((b : ℂ) - m) ≠ 0 := by
      intro h0; apply hbm; exact_mod_cast sub_eq_zero.mp h0
    apply hd
    refine ⟨((n : ℚ) - a) / ((b : ℚ) - m), ?_⟩
    rw [eq_ratCast]
    push_cast
    field_simp
    linear_combination -h

namespace SphericalRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
  {E : SphericalRealization R} {X : ι}

/-- The `𝒜`-module `W_i = Hom(S_i, X ⊗ X)` (action by postcomposition). -/
def homRep (h : R.IsRankOneExtension X) (i : ι) :
    E.coendSub X h →ₐ[ℂ] Module.End ℂ (E.S i ⟶ E.S X ⊗ E.S X) where
  toFun a := Linear.rightComp ℂ (E.S i) a.1
  map_one' := by
    ext w
    show w ≫ 𝟙 _ = w
    simp
  map_mul' a b := by
    ext w
    show w ≫ (b.1 ≫ a.1) = (w ≫ b.1) ≫ a.1
    simp
  map_zero' := by
    ext w
    show w ≫ 0 = 0
    simp
  map_add' a b := by
    ext w
    show w ≫ (a.1 + b.1) = w ≫ a.1 + w ≫ b.1
    exact Preadditive.comp_add _ _ _ _ _ _
  commutes' r := by
    ext w
    show w ≫ (algebraMap ℂ (End (E.S X ⊗ E.S X)) r) = r • w
    rw [Algebra.algebraMap_eq_smul_one]
    show w ≫ (r • 𝟙 _) = r • w
    rw [Linear.comp_smul, Category.comp_id]

theorem trace_homRep (h : R.IsRankOneExtension X) (i : ι) (a : E.coendSub X h) :
    LinearMap.trace ℂ _ (homRep h i a) = homTrace (E := E) (X := X) i a.1 := rfl

/-- **Degree matching** for a given Wedderburn decomposition `𝒜 ≃ ∏_j M_{n_j}(ℂ)` (`n_j > 0`):
the block sizes are the degrees `d_c` of `K` along a bijection `σ`, and `T = Hom(X, X ⊗ X)` has
multiplicities `b_j` with `N b_j = κ n_j`. -/
theorem coend_degree_matching_of_equiv (h : R.IsRankOneExtension X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) {m : ℕ} {n : Fin m → ℕ}
    (φ : E.coendSub X h ≃ₐ[ℂ] FrobeniusAlg.MatPi n) (hn : ∀ j, 0 < n j) :
    (∃ σ : {c : ι // c ≠ X} ≃ Fin m, ∀ c, n (σ c) = R.N X X c.1) ∧
      ∃ b : Fin m → ℕ, (∑ j, n j * b j = R.rankOneKappa X) ∧
        ∀ j, R.rankOneN X * b j = R.rankOneKappa X * n j := by
  obtain ⟨e, -, hreg, hrep⟩ := FrobeniusAlg.wedderburn_idempotents_of_equiv φ hn
  choose M hMtr hMdim using fun i => hrep (E.S i ⟶ E.S X ⊗ E.S X) (homRep h i)
  have hNpos := one_le_rankOneN' h
  have key : ∀ j, R.rankOneN X * (∑ c ∈ univ.erase X, R.N X X c * M c j) =
      R.rankOneN X * n j ∧ R.rankOneN X * M X j = R.rankOneKappa X * n j := by
    intro j
    obtain ⟨y, hy, z, hz, hyz⟩ := Submodule.mem_sup.1 (coendAlg_le_sup (e j).2)
    obtain ⟨s, rfl⟩ := Submodule.mem_span_singleton.1 hy
    have hid := coend_character_identity_general h s hz
    have hM : ∀ i, homTrace (E := E) (X := X) i (s • 𝟙 _ + z) = (M i j : ℂ) := by
      intro i
      rw [hyz, ← trace_homRep]
      exact hMtr i j
    simp only [hM] at hid
    have hns : (n j : ℂ) = R.rankOneN X * s := by
      have h1 := hreg j
      rw [trace_mulRight_coendSub_eq, ← hyz, map_add, map_smul, trFun_one,
        trFun_coendAlg0 hz] at h1
      have := E.dimS_ne_zero X
      rw [← h1]
      field_simp
      ring
    have hq := E.dimS_X_quadratic h
    apply nat_coeff_eq_of_not_rat hirr
    push_cast
    linear_combination (R.rankOneN X : ℂ) * hid - E.dimS X ^ 2 * hns + (n j : ℂ) * hq
  have hcol : ∀ j, ∑ c ∈ univ.erase X, R.N X X c * M c j = n j := fun j =>
    Nat.eq_of_mul_eq_mul_left (by omega) (key j).1
  have hrow : ∀ c : {c : ι // c ≠ X}, ∑ j, M c.1 j * n j = R.N X X c.1 := by
    intro c
    rw [E.mult X X c.1, hMdim c.1]
    exact Finset.sum_congr rfl fun j _ => mul_comm _ _
  obtain ⟨σ, -, hσ⟩ := NonPointed.weighted_multiplicity_is_permutation
    (fun c : {c : ι // c ≠ X} => R.N X X c.1) n (fun c j => M c.1 j)
    (fun c => h.one_le_coeff c.1 c.2) hn hrow (fun j => by
      rw [← hcol j]
      exact (Finset.sum_subtype (univ.erase X) (fun c => by simp)
        (fun c => R.N X X c * M c j)).symm)
  refine ⟨⟨σ, hσ⟩, fun j => M X j, ?_, fun j => (key j).2⟩
  rw [FusionRingData.rankOneKappa, E.mult X X X, hMdim X]

/-- **Degree matching** (unconditional, every rank-one extension with irrational `d`): the coend
algebra is `∏_j M_{n_j}(ℂ)` with the block sizes `n_j` equal to the degrees `d_c` of `K` (as
multisets, via `σ`), and `N b_j = κ n_j` for the multiplicities `b_j` of `T`. -/
theorem coend_degree_matching (h : R.IsRankOneExtension X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    ∃ (m : ℕ) (n : Fin m → ℕ), (∀ j, 0 < n j) ∧
      Nonempty (E.coendSub X h ≃ₐ[ℂ] FrobeniusAlg.MatPi n) ∧
      (∃ σ : {c : ι // c ≠ X} ≃ Fin m, ∀ c, n (σ c) = R.N X X c.1) ∧
      ∃ b : Fin m → ℕ, (∑ j, n j * b j = R.rankOneKappa X) ∧
        ∀ j, R.rankOneN X * b j = R.rankOneKappa X * n j := by
  have := coendSub_isSemisimple (E := E) h
  obtain ⟨m, n, hn, ⟨φ⟩⟩ := FrobeniusAlg.exists_wedderburn (A := E.coendSub X h)
  exact ⟨m, n, hn, ⟨φ⟩, coend_degree_matching_of_equiv h hirr φ hn⟩

/-- **Connection to the budget core.**  If some Wedderburn decomposition of the coend algebra has
a degree multiset different from that of `K`, the realization cannot exist.  (Since `𝒜` plays
the role of `H^*` for the absorption fiber functor, this is the criterion
`no_trace_identity_of_degree_mismatch` applied to an actual realization.) -/
theorem false_of_coend_degree_mismatch (h : R.IsRankOneExtension X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) {m : ℕ} {n : Fin m → ℕ}
    (φ : E.coendSub X h ≃ₐ[ℂ] FrobeniusAlg.MatPi n) (hn : ∀ j, 0 < n j)
    (hmis : NonPointed.degreeMultiset (fun c : {c : ι // c ≠ X} => R.N X X c.1) ≠
      NonPointed.degreeMultiset n) : False := by
  obtain ⟨⟨σ, hσ⟩, -⟩ := coend_degree_matching_of_equiv h hirr φ hn
  exact hmis (NonPointed.degreeMultiset_eq_of_equiv _ n σ hσ)

/-- **Commutative coend algebra forces `K` pointed.**  If `𝒜` is commutative (i.e. the absorption
fiber functor has a commutative dual, as for the forgetful functor of `Rep(G)`), then every
`d_c = 1`.  Hence a realization with a non-pointed `K` and commutative `𝒜` is impossible. -/
theorem coend_comm_pointed (h : R.IsRankOneExtension X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ))
    (hcomm : ∀ a b : E.coendSub X h, a * b = b * a) (c : ι) (hc : c ≠ X) : R.N X X c = 1 := by
  obtain ⟨m, n, hn, ⟨φ⟩, ⟨σ, hσ⟩, -⟩ := coend_degree_matching h hirr
  have h1 : ∀ j, n j = 1 := by
    intro j
    by_contra hne
    have h2 : 2 ≤ n j := by have := hn j; omega
    let a : Fin (n j) := ⟨0, by omega⟩
    let b : Fin (n j) := ⟨1, by omega⟩
    have hab : a ≠ b := by simp [a, b, Fin.ext_iff]
    have hc' := hcomm (φ.symm (FrobeniusAlg.munit n j a b)) (φ.symm (FrobeniusAlg.munit n j b a))
    rw [← map_mul, ← map_mul, FrobeniusAlg.munit_mul_same, FrobeniusAlg.munit_mul_same] at hc'
    have := congrArg (fun x => x j a a) (φ.symm.injective hc')
    simp [FrobeniusAlg.munit, Matrix.single_apply, hab] at this
    exact hab this.symm
  rw [← hσ ⟨c, hc⟩, h1]

end SphericalRealization

end AutoTQFT
