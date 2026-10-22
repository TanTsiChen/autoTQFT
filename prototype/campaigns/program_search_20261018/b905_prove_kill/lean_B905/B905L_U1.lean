import B905L

/-!
# Round 53 (U1): a uniform trade-off reduction of Statement L

Everything here is uniform in the rank `c`; nothing depends on a lattice census.
Notation: `K` is the toral kernel (`S a = 1`), `|K| = 2^k`, `δ = c/2 − k` the toral defect,
`τ(K) ⊆ F₂^c` the toral subspace and `M_T = {v : G v mod 2 ∈ τ(K)}` (`toralLat`).

* `halfProjStab S M`: for a sublattice `M`, the set of `a` whose half-projector `(1 + S a)/2`
  maps `M` into `M` is an **additive subgroup** (`(1 + S S')/2 = 2PP' − P − P' + 1`, integrally).
* `rank_le_of_halfProjStab`: **uniform trade-off inequality.** If `M ⊇ 2ℤ^c` has `(M, M) ⊆ 2ℤ`,
  norms in `4ℤ` and `[ℤ^c : M]² = 2^(c + 2δ')`, and its stabilizer has index `≤ 2^s`, then
  `8 r ≤ 8 k + c + 4 δ' + 8 s`. `lattice_core_L_of_halfProjStab`: L whenever `2k + δ' + 2s ≤ c`.
* `toralLat_props`: `M_T` is admissible with `δ' = δ`. `rank_le_of_toralStab`:
  `8 r + 4 δ ≤ 5 c + 8 s` for the stabilizer of `M_T`; `lattice_core_L_of_toralStab`: L when
  `2 s ≤ δ`.
* `halfProj_toral_dual`: for **every** element `b`, `(1 + S_b)/2` maps `M_T` into its even dual
  `M_T^#` (preimage of `τ(K)^⊥`); `halfProj_image_isotropic`: the induced obstruction map
  `M_T → M_T^#/M_T ≅ τ(K)^⊥/τ(K)` has totally isotropic image.
  `sub_mem_toralLat_of_mem_stab`: stabilizing elements act trivially on `ℤ^c/M_T`.
* `toralLat_selfDual_of_maximal`, `stab_eq_top_of_maximal`: at `δ = 0` the stabilizer is
  everything (K11's maximal case).

Limitation (see `B905L_U1_REPORT.md`): an explicit rank-5 type-zero action on `E8` with
`dim K = 3` and image `⟨ε_{P∪Q}, ε_{Q∪R}⟩` (character ranks 3, 3, 2; checked by computer,
not in Lean) admits **no** admissible `M` with `δ' + 2 s ≤ 2 δ`. So the half-projector /
glue-defect mechanism alone cannot prove Statement L, even at `c = 8`.
-/

open Matrix

namespace B905.LatticeL
namespace U1

open K11

variable {c r : ℕ}

/-- The **half-projector stabilizer** of a sublattice `M`: all `a` such that `(1 + S a)/2`
maps `M` into `M`, i.e. `v + S a v ∈ 2M` for every `v ∈ M`. -/
def halfProjStab (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) (M : Submodule ℤ (Fin c → ℤ)) :
    AddSubgroup (Fin r → ZMod 2) where
  carrier := {a | ∀ v ∈ M, ∃ w ∈ M, v + S a *ᵥ v = (2 : ℤ) • w}
  zero_mem' := by
    intro v hv
    exact ⟨v, hv, by rw [hS0, Matrix.one_mulVec, two_smul]⟩
  add_mem' := by
    intro a b ha hb v hv
    obtain ⟨u, hu, hvu⟩ := ha v hv
    obtain ⟨w, hw, hvw⟩ := hb v hv
    obtain ⟨w', hw', hww⟩ := ha w hw
    refine ⟨v - u + (2 : ℤ) • w' - w, ?_, ?_⟩
    · exact M.sub_mem (M.add_mem (M.sub_mem hv hu) (M.smul_mem _ hw')) hw
    · have h1 : S b *ᵥ v = (2 : ℤ) • w - v := by rw [← hvw]; abel
      have h2 : S a *ᵥ v = (2 : ℤ) • u - v := by rw [← hvu]; abel
      have h3 : S a *ᵥ w = (2 : ℤ) • w' - w := by rw [← hww]; abel
      rw [hadd, ← Matrix.mulVec_mulVec, h1, Matrix.mulVec_sub, Matrix.mulVec_smul, h2, h3]
      simp only [smul_sub, smul_add, two_smul]
      abel
  neg_mem' := by
    intro a ha
    have : -a = a := by
      funext i
      have h : ∀ u : ZMod 2, -u = u := by decide
      exact h (a i)
    simpa [this] using ha

lemma mem_halfProjStab (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) (M : Submodule ℤ (Fin c → ℤ)) (a : Fin r → ZMod 2) :
    a ∈ halfProjStab S hS0 hadd M ↔ ∀ v ∈ M, ∃ w ∈ M, v + S a *ᵥ v = (2 : ℤ) • w := Iff.rfl

/-- Toral elements (`S a = 1`) always stabilize. -/
lemma toral_mem_halfProjStab (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) (M : Submodule ℤ (Fin c → ℤ)) (a : Fin r → ZMod 2)
    (ha : S a = 1) : a ∈ halfProjStab S hS0 hadd M := by
  intro v hv
  exact ⟨v, hv, by rw [ha, Matrix.one_mulVec, two_smul]⟩

/-- Orbit counting for any homomorphism-like family `S` on `F₂^n`: `2^n = |ker| · |image|`. -/
lemma two_pow_eq_ker_mul_range {n : ℕ} (S : (Fin n → ZMod 2) → Matrix (Fin c) (Fin c) ℤ)
    (hS0 : S 0 = 1) (hadd : ∀ a b, S (a + b) = S a * S b) :
    2 ^ n = Nat.card {a // S a = 1} * Nat.card (Set.range S) := by
  classical
  have h1 : (Finset.univ : Finset (Fin n → ZMod 2)).card = 2 ^ n := by
    rw [Finset.card_univ, Fintype.card_fun, ZMod.card, Fintype.card_fin]
  have hK : Nat.card {a // S a = 1} = (Finset.univ.filter (fun a => S a = 1)).card := by
    rw [Nat.card_eq_fintype_card, Fintype.card_subtype]
  have hI : Nat.card (Set.range S) = (Finset.univ.image S).card := by
    rw [Nat.card_eq_card_toFinset, Set.toFinset_range]
  have hfib : ∀ M ∈ Finset.univ.image S,
      (Finset.univ.filter (fun a => S a = M)).card =
        (Finset.univ.filter (fun a => S a = 1)).card := by
    intro M hM
    obtain ⟨a0, _, rfl⟩ := Finset.mem_image.1 hM
    have hsq : S a0 * S a0 = 1 := by rw [← hadd, add_self_fun, hS0]
    apply Finset.card_nbij' (fun a => a0 + a) (fun a => a0 + a)
    · intro a ha
      simp only [Finset.coe_filter, Finset.mem_univ, true_and, Set.mem_setOf_eq] at ha ⊢
      rw [hadd, ha, hsq]
    · intro a ha
      simp only [Finset.coe_filter, Finset.mem_univ, true_and, Set.mem_setOf_eq] at ha ⊢
      rw [hadd, ha, Matrix.mul_one]
    · intro a _
      show a0 + (a0 + a) = a
      rw [← add_assoc, add_self_fun, zero_add]
    · intro a _
      show a0 + (a0 + a) = a
      rw [← add_assoc, add_self_fun, zero_add]
  rw [← h1, Finset.card_eq_sum_card_image S Finset.univ, Finset.sum_congr rfl hfib,
    Finset.sum_const, smul_eq_mul, hK, hI, mul_comm]

/-- An additive subgroup of `F₂^r` is parametrized by some `F₂^n` with `|H| = 2^n`. -/
lemma exists_param (H : AddSubgroup (Fin r → ZMod 2)) :
    ∃ (n : ℕ) (ι : (Fin n → ZMod 2) →+ (Fin r → ZMod 2)), Function.Injective ι ∧
      (∀ x, ι x ∈ H) ∧ Nat.card H = 2 ^ n := by
  classical
  let W : Submodule (ZMod 2) (Fin r → ZMod 2) := AddSubgroup.toZModSubmodule 2 H
  let bW := Module.finBasis (ZMod 2) W
  refine ⟨Module.finrank (ZMod 2) W,
    (W.subtype.comp bW.equivFun.symm.toLinearMap).toAddMonoidHom, ?_, ?_, ?_⟩
  · intro x y hxy
    have := Subtype.ext hxy
    exact bW.equivFun.symm.injective this
  · intro x
    exact (bW.equivFun.symm x).2
  · have h1 : Nat.card H = Nat.card W := rfl
    rw [h1, Module.natCard_eq_pow_finrank (K := ZMod 2) (V := W), Nat.card_zmod]

/-- **Uniform trade-off inequality.** Let `|K| = 2^k`. Let `M ⊇ 2ℤ^c` be a sublattice with
`(M, M) ⊆ 2ℤ`, norms in `4ℤ` and `[ℤ^c : M]² = 2^(c + 2δ')`. If the half-projector stabilizer
of `M` has index at most `2^s` (stated as `2^r ≤ 2^s · |stab|`), then
`8 r ≤ 8 k + c + 4 δ' + 8 s`. No type-zero hypothesis is needed for this inequality. -/
theorem rank_le_of_halfProjStab (Γ : GramData c) (L : LiftedAction Γ.G r) {k δ' s : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (M : Submodule ℤ (Fin c → ℤ))
    (hM2 : ∀ v ∈ M, ∀ w ∈ M, (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w))
    (hM4 : ∀ v ∈ M, (4 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ v))
    (h2M : ∀ x : Fin c → ℤ, (2 : ℤ) • x ∈ M)
    (hidx : Nat.card ((Fin c → ℤ) ⧸ M) ^ 2 = 2 ^ (c + 2 * δ'))
    (hs : 2 ^ r ≤ 2 ^ s * Nat.card (halfProjStab L.S L.S_zero L.S_add M)) :
    8 * r ≤ 8 * k + c + 4 * δ' + 8 * s := by
  classical
  obtain ⟨n, ι, hι, hιH, hcard⟩ := exists_param (halfProjStab L.S L.S_zero L.S_add M)
  set S' : (Fin n → ZMod 2) → Matrix (Fin c) (Fin c) ℤ := fun x => L.S (ι x) with hS'
  have hS'0 : S' 0 = 1 := by simp [hS', L.S_zero]
  have hS'add : ∀ x y, S' (x + y) = S' x * S' y := by
    intro x y; simp only [hS', map_add, L.S_add]
  have hS'iso : ∀ x, (S' x)ᵀ * Γ.G * S' x = Γ.G := fun x => L.isometry _
  have hproj : ∀ x, ∀ v ∈ M, ∃ w ∈ M, v + S' x *ᵥ v = (2 : ℤ) • w := fun x => hιH x
  have hB := card_range_pow_le_of_halfProj_defect S' Γ hS'iso hS'0 hS'add M hM2 hM4 h2M hidx
    hproj
  have hcount := two_pow_eq_ker_mul_range S' hS'0 hS'add
  have hker : Nat.card {x // S' x = 1} ≤ 2 ^ k := by
    rw [← hk]
    apply Nat.card_le_card_of_injective (fun x : {x // S' x = 1} => (⟨ι x.1, x.2⟩ : {a // L.S a = 1}))
    intro x y hxy
    apply Subtype.ext
    exact hι (congrArg Subtype.val hxy)
  -- `n ≤ ...`
  have hn : 2 ^ (8 * n) ≤ 2 ^ (8 * k + (c + 4 * δ')) := by
    calc 2 ^ (8 * n) = (2 ^ n) ^ 8 := by rw [← pow_mul, mul_comm]
      _ = Nat.card {x // S' x = 1} ^ 8 * Nat.card (Set.range S') ^ 8 := by rw [hcount, mul_pow]
      _ ≤ (2 ^ k) ^ 8 * 2 ^ (c + 4 * δ') := Nat.mul_le_mul (Nat.pow_le_pow_left hker 8) hB
      _ = 2 ^ (8 * k + (c + 4 * δ')) := by rw [← pow_mul, ← pow_add, mul_comm k 8]
  have hn' := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 hn
  have hr : 2 ^ r ≤ 2 ^ (s + n) := by rw [pow_add, ← hcard]; exact hs
  have hr' := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 hr
  omega

/-- **Statement L from the trade-off.** If some admissible sublattice `M` (defect `δ'`) has a
half-projector stabilizer of index `≤ 2^s` with `2 k + δ' + 2 s ≤ c`, then `8 r ≤ 5 c`. -/
theorem lattice_core_L_of_halfProjStab (Γ : GramData c) (L : LiftedAction Γ.G r) {k δ' s : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (M : Submodule ℤ (Fin c → ℤ))
    (hM2 : ∀ v ∈ M, ∀ w ∈ M, (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w))
    (hM4 : ∀ v ∈ M, (4 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ v))
    (h2M : ∀ x : Fin c → ℤ, (2 : ℤ) • x ∈ M)
    (hidx : Nat.card ((Fin c → ℤ) ⧸ M) ^ 2 = 2 ^ (c + 2 * δ'))
    (hs : 2 ^ r ≤ 2 ^ s * Nat.card (halfProjStab L.S L.S_zero L.S_add M))
    (hbal : 2 * k + δ' + 2 * s ≤ c) : 8 * r ≤ 5 * c := by
  have := rank_le_of_halfProjStab Γ L hk M hM2 hM4 h2M hidx hs
  omega

/-! ### The toral lattice `M_T` and the dual containment of its half-projections -/

/-- Reduction `v ↦ G v (mod 2)`, identifying `Λ/2Λ` with characters `F₂^c`. -/
def resHom (G : Matrix (Fin c) (Fin c) ℤ) : (Fin c → ℤ) →+ (Fin c → ZMod 2) where
  toFun v i := (((G *ᵥ v) i : ℤ) : ZMod 2)
  map_zero' := by funext i; simp
  map_add' v w := by funext i; simp [Matrix.mulVec_add]

/-- The **toral lattice** `M_T = {v : G v mod 2 ∈ τ(K)}` (preimage of the toral subspace). -/
def toralLat (Γ : GramData c) (L : LiftedAction Γ.G r) : Submodule ℤ (Fin c → ℤ) :=
  ((toralSub L).toAddSubgroup.comap (resHom Γ.G)).toIntSubmodule

lemma mem_toralLat (Γ : GramData c) (L : LiftedAction Γ.G r) (v : Fin c → ℤ) :
    v ∈ toralLat Γ L ↔ (fun i => (((Γ.G *ᵥ v) i : ℤ) : ZMod 2)) ∈ toralSub L := Iff.rfl

/-- `M_T` is admissible for the defect machinery: `(M_T, M_T) ⊆ 2ℤ`, norms in `4ℤ`,
`2ℤ^c ⊆ M_T`, and `[ℤ^c : M_T]² = 2^(c + 2δ)` where `c = 2k + 2δ`. -/
theorem toralLat_props (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) {k δ : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hδ : c = 2 * k + 2 * δ) :
    (∀ v ∈ toralLat Γ L, ∀ w ∈ toralLat Γ L, (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w)) ∧
    (∀ v ∈ toralLat Γ L, (4 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ v)) ∧
    (∀ x : Fin c → ℤ, (2 : ℤ) • x ∈ toralLat Γ L) ∧
    Nat.card ((Fin c → ℤ) ⧸ toralLat Γ L) ^ 2 = 2 ^ (c + 2 * δ) := by
  classical
  set N := Γ.G.adjugate with hNdef
  have hNsymm : Nᵀ = N := by
    have h := Matrix.adjugate_transpose Γ.G
    rw [Γ.symm] at h
    rw [hNdef]
    exact h
  have hNG : N * Γ.G = 1 := by rw [hNdef, Matrix.adjugate_mul, Γ.det_one, one_smul]
  have hGN : Γ.G * N = 1 := by rw [hNdef, Matrix.mul_adjugate, Γ.det_one, one_smul]
  set N2 : Matrix (Fin c) (Fin c) (ZMod 2) := N.map (Int.cast : ℤ → ZMod 2) with hN2def
  set BN : LinearMap.BilinForm (ZMod 2) (Fin c → ZMod 2) := Matrix.toLinearMap₂' (ZMod 2) N2
    with hBNdef
  have hBN : ∀ x y, BN x y = x ⬝ᵥ (N2 *ᵥ y) := fun x y => Matrix.toLinearMap₂'_apply' N2 x y
  set T := toralSub L with hTdef
  have hiso : ∀ x ∈ T, ∀ y ∈ T, BN x y = 0 := by
    rintro _ ⟨a, ha, rfl⟩ _ ⟨b, hb, rfl⟩
    rw [hBN]
    exact bilin_zero_of_qlift N hNsymm _ _ (tau2_qlift Γ L F hT a ha) (tau2_qlift Γ L F hT b hb)
      (by
        rw [← tau2_add L a b ha hb]
        exact tau2_qlift Γ L F hT (a + b) (by rw [L.S_add, ha, hb, Matrix.mul_one]))
  set ρ := resHom Γ.G with hρdef
  have hρ : ∀ v i, ρ v i = (((Γ.G *ᵥ v) i : ℤ) : ZMod 2) := fun _ _ => rfl
  set M := toralLat Γ L with hMdef
  have hmemM : ∀ v, v ∈ M ↔ ρ v ∈ T := fun v => Iff.rfl
  have hdotN : ∀ v w : Fin c → ℤ, (Γ.G *ᵥ v) ⬝ᵥ (N *ᵥ (Γ.G *ᵥ w)) = v ⬝ᵥ (Γ.G *ᵥ w) := by
    intro v w
    rw [Matrix.mulVec_mulVec, hNG, Matrix.one_mulVec, dotProduct_comm, dot_G_comm Γ w v]
  have hcastBN : ∀ v w, (((v ⬝ᵥ (Γ.G *ᵥ w) : ℤ)) : ZMod 2) = BN (ρ v) (ρ w) := by
    intro v w
    rw [← hdotN, intCast_bilin, hBN]
    rfl
  have hM2 : ∀ v ∈ M, ∀ w ∈ M, (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w) := by
    intro v hv w hw
    apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1
    rw [hcastBN]
    exact hiso _ hv _ hw
  have hM4 : ∀ v ∈ M, (4 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ v) := by
    intro v hv
    obtain ⟨a, ha, hav⟩ := (hmemM v).1 hv
    obtain ⟨w0, hw0, h4⟩ := tau2_qlift Γ L F hT a ha
    have hm := quad_mod_four N hNsymm (Γ.G *ᵥ v) w0
      (fun i => ((hw0 i).trans (congrFun hav i)).symm)
    rw [hdotN] at hm
    have h4' : (4 : ℤ) ∣ w0 ⬝ᵥ (N *ᵥ w0) := h4
    omega
  have hρsurj : Function.Surjective ρ := by
    intro w
    refine ⟨N *ᵥ (fun i => ((w i).val : ℤ)), ?_⟩
    funext i
    rw [hρ, Matrix.mulVec_mulVec, hGN, Matrix.one_mulVec]
    simp
  let ψ : (Fin c → ℤ) →+ ((Fin c → ZMod 2) ⧸ T.toAddSubgroup) :=
    (QuotientAddGroup.mk' T.toAddSubgroup).comp ρ
  have hψ : Function.Surjective ψ := (QuotientAddGroup.mk'_surjective _).comp hρsurj
  have hker : ψ.ker = T.toAddSubgroup.comap ρ := by
    ext v
    simp [ψ, AddMonoidHom.mem_ker, QuotientAddGroup.eq_zero_iff]
  have hidx : Nat.card ((Fin c → ℤ) ⧸ M) ^ 2 = 2 ^ (c + 2 * δ) := by
    have e1 : Nat.card ((Fin c → ℤ) ⧸ M) =
        Nat.card ((Fin c → ZMod 2) ⧸ T.toAddSubgroup) := by
      have := Nat.card_congr (QuotientAddGroup.quotientKerEquivOfSurjective ψ hψ).toEquiv
      rw [hker] at this
      exact this
    have e2 := AddSubgroup.card_eq_card_quotient_mul_card_addSubgroup T.toAddSubgroup
    have e3 : Nat.card T.toAddSubgroup = Nat.card {a // L.S a = 1} := card_toralSub L
    have e4 : Nat.card (Fin c → ZMod 2) = 2 ^ c := by
      rw [Nat.card_eq_fintype_card, Fintype.card_fun, ZMod.card, Fintype.card_fin]
    rw [e3, e4, hk] at e2
    have e5 : Nat.card ((Fin c → ZMod 2) ⧸ T.toAddSubgroup) = 2 ^ (k + 2 * δ) := by
      have h2 : 2 ^ (k + 2 * δ) * 2 ^ k = 2 ^ c := by rw [← pow_add, hδ]; ring_nf
      have hpos : 0 < 2 ^ k := by positivity
      exact Nat.eq_of_mul_eq_mul_right hpos (e2.symm.trans h2.symm)
    rw [e1, e5, ← pow_mul, hδ]
    ring_nf
  have h2M : ∀ x : Fin c → ℤ, (2 : ℤ) • x ∈ M := by
    intro x
    rw [hmemM]
    have : ρ ((2 : ℤ) • x) = 0 := by
      funext i
      rw [hρ, Matrix.mulVec_smul, Pi.smul_apply, smul_eq_mul, Int.cast_mul]
      have : ((2 : ℤ) : ZMod 2) = 0 := by decide
      rw [this, zero_mul]
      rfl
    rw [this]
    exact T.zero_mem
  exact ⟨hM2, hM4, h2M, hidx⟩

/-- `|K| = 2^k` with `c = 2k + 2δ` for some `δ` (the toral defect). -/
lemma exists_toral_defect (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) :
    ∃ k δ : ℕ, Nat.card {a // L.S a = 1} = 2 ^ k ∧ c = 2 * k + 2 * δ := by
  obtain ⟨k, -, hk⟩ := exists_card_toral_eq_two_pow L
  have hK := toral_kernel_card_sq_le Γ L F hT
  rw [hk, ← pow_mul] at hK
  have h2k := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 hK
  have h4 := four_dvd_of_even_unimodular Γ.G Γ.symm Γ.evenDiag Γ.det_one
  exact ⟨k, c / 2 - k, hk, by omega⟩

/-- **Dual containment (uniform).** For every element `b` and every `v' ∈ M_T`, the
half-projection `u = (v' + S_b v')/2` is an integral vector with `(v, u) ∈ 2ℤ` for all
`v ∈ M_T`; i.e. `(1 + S_b)/2` maps `M_T` into the even dual `M_T^# = {u : (M_T, u) ⊆ 2ℤ}`
(the preimage of `τ(K)^⊥`). Hence the only obstruction to `b ∈ halfProjStab M_T` is the
induced map into `M_T^#/M_T ≅ τ(K)^⊥/τ(K)`, an `F₂`-space of dimension `2δ`. -/
theorem halfProj_toral_dual (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (b : Fin r → ZMod 2) (v' : Fin c → ℤ)
    (hv' : v' ∈ toralLat Γ L) :
    ∃ u : Fin c → ℤ, v' + L.S b *ᵥ v' = (2 : ℤ) • u ∧
      ∀ v ∈ toralLat Γ L, (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ u) := by
  classical
  set N := Γ.G.adjugate with hNdef
  have hNG : N * Γ.G = 1 := by rw [hNdef, Matrix.adjugate_mul, Γ.det_one, one_smul]
  set ρ := resHom Γ.G with hρdef
  have hmemM : ∀ v, v ∈ toralLat Γ L ↔ ρ v ∈ toralSub L := fun v => Iff.rfl
  have hτ : ∀ (a : Fin r → ZMod 2) (u : Fin c → ℤ), tau2 L a = ρ u →
      ∀ i, (((Γ.G *ᵥ u) i : ℤ) : ZMod 2) = ((topBit (L.t a i) : ℤ) : ZMod 2) :=
    fun a u h i => (congrFun h i).symm
  by_cases hb : L.S b = 1
  · refine ⟨v', by rw [hb, Matrix.one_mulVec, two_smul], fun v hv => ?_⟩
    obtain ⟨k, δ, hk, hδ⟩ := exists_toral_defect Γ L F hT
    exact (toralLat_props Γ L F hT hk hδ).1 v hv v' hv'
  obtain ⟨a', ha', hav'⟩ := (hmemM v').1 hv'
  have hSS : L.S b * L.S b = 1 := by rw [← L.S_add, add_self_fun, L.S_zero]
  have hz : ∀ i, (2 : ℤ) ∣ (Γ.G *ᵥ (L.S b *ᵥ v' - v')) i := by
    intro i
    apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1
    have h1 := tau_comm Γ L a' ha' b (Pi.single i 1)
    have hτ' : ∀ j, ((topBit (L.t a' j) : ℤ) : ZMod 2) = (((Γ.G *ᵥ v') j : ℤ) : ZMod 2) :=
      fun j => congrFun hav' j
    rw [dot_intCast_zmod2_congr _ _ _ hτ', dot_intCast_zmod2_congr _ _ _ hτ'] at h1
    have e1 : (Γ.G *ᵥ v') ⬝ᵥ (L.S b *ᵥ Pi.single i 1) = (Γ.G *ᵥ (L.S b *ᵥ v')) i := by
      rw [dotProduct_comm, dot_G_comm Γ, dot_GS_comm Γ (L.S b) (L.isometry b) hSS]
      simp [dotProduct, Pi.single_apply]
    have e2 : (Γ.G *ᵥ v') ⬝ᵥ Pi.single i 1 = (Γ.G *ᵥ v') i := by
      simp [dotProduct, Pi.single_apply]
    rw [Matrix.mulVec_sub, Pi.sub_apply, Int.cast_sub, ← e1, ← e2, h1, sub_self]
  choose q hq using hz
  have hz2 : L.S b *ᵥ v' - v' = (2 : ℤ) • (N *ᵥ q) := by
    have h1 : Γ.G *ᵥ (L.S b *ᵥ v' - v') = (2 : ℤ) • q := by
      funext i; rw [hq i, Pi.smul_apply, smul_eq_mul]
    calc L.S b *ᵥ v' - v' = (N * Γ.G) *ᵥ (L.S b *ᵥ v' - v') := by
          rw [hNG, Matrix.one_mulVec]
      _ = (2 : ℤ) • (N *ᵥ q) := by rw [← Matrix.mulVec_mulVec, h1, Matrix.mulVec_smul]
  have hw_eq : v' + L.S b *ᵥ v' = (2 : ℤ) • (v' + N *ᵥ q) := by
    have h1 : L.S b *ᵥ v' = v' + (2 : ℤ) • (N *ᵥ q) := by rw [← hz2]; abel
    rw [h1, smul_add, two_smul]
    abel
  refine ⟨v' + N *ᵥ q, hw_eq, fun v hv => ?_⟩
  obtain ⟨a, ha, hav⟩ := (hmemM v).1 hv
  obtain ⟨y, hy⟩ := exists_fixed_coords (L.S b) hSS (F.U b) (F.U_spans b) v
  obtain ⟨y', hy'⟩ := exists_fixed_coords (L.S b) hSS (F.U b) (F.U_spans b) v'
  have q1 := mixed_quad Γ L F hT b a hb ha v (hτ a v hav) y hy
  have q2 := mixed_quad Γ L F hT b a' hb ha' v' (hτ a' v' hav') y' hy'
  have hsum : tau2 L (a + a') = ρ (v + v') := by
    rw [tau2_add L a a' ha ha', hav, hav', map_add]
  have q3 := mixed_quad Γ L F hT b (a + a') hb (by rw [L.S_add, ha, ha', Matrix.mul_one])
    (v + v') (hτ _ _ hsum) (y + y') (by rw [Matrix.mulVec_add, hy, hy', Matrix.mulVec_add]; abel)
  have hcross : (v + v') ⬝ᵥ (Γ.G *ᵥ (v + v' + L.S b *ᵥ (v + v'))) =
      v ⬝ᵥ (Γ.G *ᵥ (v + L.S b *ᵥ v)) + v' ⬝ᵥ (Γ.G *ᵥ (v' + L.S b *ᵥ v')) +
        2 * (v ⬝ᵥ (Γ.G *ᵥ (v' + L.S b *ᵥ v'))) := by
    have s1 := dot_G_comm Γ v v'
    have s2 := dot_GS_comm Γ (L.S b) (L.isometry b) hSS v v'
    simp only [Matrix.mulVec_add, dotProduct_add, add_dotProduct]
    linarith
  have hvw : v ⬝ᵥ (Γ.G *ᵥ (v' + L.S b *ᵥ v')) = 2 * (v ⬝ᵥ (Γ.G *ᵥ (v' + N *ᵥ q))) := by
    rw [hw_eq, Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul]
  rw [hcross, hvw, add_dotProduct] at q3
  omega

/-- **Uniform bound with the toral lattice.** With `|K| = 2^k`, `c = 2k + 2δ`, and the
half-projector stabilizer of `M_T` of index at most `2^s`: `8 r + 4 δ ≤ 5 c + 8 s`. For `s = 0`
this is `lattice_core_L_of_halfProj_defect`. -/
theorem rank_le_of_toralStab (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) {k δ s : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hδ : c = 2 * k + 2 * δ)
    (hs : 2 ^ r ≤ 2 ^ s * Nat.card (halfProjStab L.S L.S_zero L.S_add (toralLat Γ L))) :
    8 * r + 4 * δ ≤ 5 * c + 8 * s := by
  obtain ⟨hM2, hM4, h2M, hidx⟩ := toralLat_props Γ L F hT hk hδ
  have := rank_le_of_halfProjStab Γ L hk (toralLat Γ L) hM2 hM4 h2M hidx hs
  omega

/-- **Statement L from the toral trade-off.** If the half-projector stabilizer of `M_T` has
index at most `2^s` with `2 s ≤ δ = c/2 − k`, then `8 r ≤ 5 c`. So every dimension of `E`
whose half-projector fails to preserve `M_T` must be paid for by two dimensions of toral
defect; a counterexample to L needs `2 · codim(stab) > δ`. -/
theorem lattice_core_L_of_toralStab (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) {k δ s : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hδ : c = 2 * k + 2 * δ)
    (hs : 2 ^ r ≤ 2 ^ s * Nat.card (halfProjStab L.S L.S_zero L.S_add (toralLat Γ L)))
    (h2s : 2 * s ≤ δ) : 8 * r ≤ 5 * c := by
  have := rank_le_of_toralStab Γ L F hT hk hδ hs
  omega

/-- A necessary condition for `b` to stabilize `M_T`: `S_b` acts trivially on `ℤ^c / M_T`,
i.e. the image of `S_b − 1` on `Λ/2Λ` lies in the toral subspace `τ(K)`. -/
theorem sub_mem_toralLat_of_mem_stab (Γ : GramData c) (L : LiftedAction Γ.G r)
    (b : Fin r → ZMod 2) (hb : b ∈ halfProjStab L.S L.S_zero L.S_add (toralLat Γ L))
    (h2M : ∀ x : Fin c → ℤ, (2 : ℤ) • x ∈ toralLat Γ L) (x : Fin c → ℤ) :
    L.S b *ᵥ x - x ∈ toralLat Γ L := by
  obtain ⟨w, hw, hxw⟩ := hb ((2 : ℤ) • x) (h2M x)
  have h1 : (2 : ℤ) • (x + L.S b *ᵥ x) = (2 : ℤ) • w := by
    rw [smul_add, ← Matrix.mulVec_smul]; exact hxw
  have h2 : x + L.S b *ᵥ x = w := smul_right_injective _ (by norm_num : (2 : ℤ) ≠ 0) h1
  have h3 : L.S b *ᵥ x - x = w - (2 : ℤ) • x := by rw [← h2, two_smul]; abel
  rw [h3]
  exact (toralLat Γ L).sub_mem hw (h2M x)

/-- **The obstruction is isotropic.** For a fixed `b` and `v, w ∈ M_T`, the half-projections
`u = (v + S_b v)/2`, `u' = (w + S_b w)/2` satisfy `(u, u') ∈ 2ℤ`. Hence the image of
`M_T → M_T^#/M_T ≅ τ(K)^⊥/τ(K)`, `v ↦ u mod M_T`, is totally isotropic for the polar form;
in particular it has dimension at most `δ`. -/
theorem halfProj_image_isotropic (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (b : Fin r → ZMod 2) (v w u u' : Fin c → ℤ)
    (hv : v ∈ toralLat Γ L) (hw : w ∈ toralLat Γ L)
    (hu : v + L.S b *ᵥ v = (2 : ℤ) • u) (hu' : w + L.S b *ᵥ w = (2 : ℤ) • u') :
    (2 : ℤ) ∣ u ⬝ᵥ (Γ.G *ᵥ u') := by
  obtain ⟨u'', hw'', hdual⟩ := halfProj_toral_dual Γ L F hT b w hw
  have he : u' = u'' := smul_right_injective _ (by norm_num : (2 : ℤ) ≠ 0) (hu'.symm.trans hw'')
  subst he
  have hSS : L.S b * L.S b = 1 := by rw [← L.S_add, add_self_fun, L.S_zero]
  -- `u'` is fixed by `S_b`
  have hfix : L.S b *ᵥ u' = u' := by
    have h1 : (2 : ℤ) • (L.S b *ᵥ u') = (2 : ℤ) • u' := by
      rw [← Matrix.mulVec_smul, ← hu', Matrix.mulVec_add, Matrix.mulVec_mulVec, hSS,
        Matrix.one_mulVec, add_comm]
    exact smul_right_injective _ (by norm_num : (2 : ℤ) ≠ 0) h1
  have hSv : (L.S b *ᵥ v) ⬝ᵥ (Γ.G *ᵥ u') = v ⬝ᵥ (Γ.G *ᵥ u') := by
    rw [dot_G_comm Γ, dot_GS_comm Γ (L.S b) (L.isometry b) hSS, hfix]
  have h2 : (2 : ℤ) * (u ⬝ᵥ (Γ.G *ᵥ u')) = 2 * (v ⬝ᵥ (Γ.G *ᵥ u')) := by
    have : ((2 : ℤ) • u) ⬝ᵥ (Γ.G *ᵥ u') = (v + L.S b *ᵥ v) ⬝ᵥ (Γ.G *ᵥ u') := by rw [hu]
    rw [smul_dotProduct, smul_eq_mul, add_dotProduct, hSv] at this
    linarith
  have h3 : u ⬝ᵥ (Γ.G *ᵥ u') = v ⬝ᵥ (Γ.G *ᵥ u') := by linarith
  rw [h3]
  exact hdual v hv

/-- When the toral kernel is maximal (`|K|² = 2^c`), `M_T` equals its even dual. -/
theorem toralLat_selfDual_of_maximal (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (hK : Nat.card {a // L.S a = 1} ^ 2 = 2 ^ c)
    (w : Fin c → ℤ) (hw : ∀ v ∈ toralLat Γ L, (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w)) :
    w ∈ toralLat Γ L := by
  classical
  set N := Γ.G.adjugate with hNdef
  have hNsymm : Nᵀ = N := by
    have h := Matrix.adjugate_transpose Γ.G
    rw [Γ.symm] at h
    rw [hNdef]
    exact h
  have hNG : N * Γ.G = 1 := by rw [hNdef, Matrix.adjugate_mul, Γ.det_one, one_smul]
  have hGN : Γ.G * N = 1 := by rw [hNdef, Matrix.mul_adjugate, Γ.det_one, one_smul]
  set N2 : Matrix (Fin c) (Fin c) (ZMod 2) := N.map (Int.cast : ℤ → ZMod 2) with hN2def
  have hN2symm : N2ᵀ = N2 := by
    ext i j
    have h := congrFun (congrFun hNsymm i) j
    show ((N j i : ℤ) : ZMod 2) = ((N i j : ℤ) : ZMod 2)
    rw [show N j i = N i j from h]
  set BN : LinearMap.BilinForm (ZMod 2) (Fin c → ZMod 2) := Matrix.toLinearMap₂' (ZMod 2) N2
    with hBNdef
  have hBN : ∀ x y, BN x y = x ⬝ᵥ (N2 *ᵥ y) := fun x y => Matrix.toLinearMap₂'_apply' N2 x y
  set T := toralSub L with hTdef
  have hiso : ∀ x ∈ T, ∀ y ∈ T, BN x y = 0 := by
    rintro _ ⟨a, ha, rfl⟩ _ ⟨b, hb, rfl⟩
    rw [hBN]
    exact bilin_zero_of_qlift N hNsymm _ _ (tau2_qlift Γ L F hT a ha) (tau2_qlift Γ L F hT b hb)
      (by
        rw [← tau2_add L a b ha hb]
        exact tau2_qlift Γ L F hT (a + b) (by rw [L.S_add, ha, hb, Matrix.mul_one]))
  have hrefl : BN.IsRefl := by
    intro x y h
    rw [hBN] at h ⊢
    rw [dotProduct_mulVec_symm N2 hN2symm]
    exact h
  have hG2N2 : Γ.G.map (Int.cast : ℤ → ZMod 2) * N2 = 1 := by
    have := congrArg (Int.castRingHom (ZMod 2)).mapMatrix hGN
    rw [map_mul, map_one] at this
    exact this
  have horth : BN.orthogonal ⊤ = ⊥ := by
    rw [eq_bot_iff]
    intro y hy
    rw [LinearMap.BilinForm.mem_orthogonal_iff] at hy
    have hNy : N2 *ᵥ y = 0 := by
      funext i
      have h : BN (Pi.single i 1) y = 0 := hy (Pi.single i 1) Submodule.mem_top
      rw [hBN] at h
      simpa [dotProduct, Pi.single_apply] using h
    rw [Submodule.mem_bot]
    calc y = (Γ.G.map (Int.cast : ℤ → ZMod 2) * N2) *ᵥ y := by rw [hG2N2, Matrix.one_mulVec]
      _ = 0 := by rw [← Matrix.mulVec_mulVec, hNy, Matrix.mulVec_zero]
  have hfT : 2 * Module.finrank (ZMod 2) T = c := by
    have h1 := Module.natCard_eq_pow_finrank (K := ZMod 2) (V := T)
    rw [Nat.card_zmod, hTdef, card_toralSub] at h1
    rw [h1, ← pow_mul, mul_comm] at hK
    exact Nat.pow_right_injective (le_refl 2) hK
  have hTorth : BN.orthogonal T = T := by
    have h3 := LinearMap.BilinForm.finrank_add_finrank_orthogonal hrefl T
    rw [horth, inf_bot_eq, finrank_bot, Module.finrank_fintype_fun_eq_card,
      Fintype.card_fin] at h3
    have hle : T ≤ BN.orthogonal T := fun x hx =>
      (LinearMap.BilinForm.mem_orthogonal_iff).2 (fun y hy => (hiso y hy x hx : BN y x = 0))
    exact (Submodule.eq_of_le_of_finrank_eq hle (by omega)).symm
  set ρ := resHom Γ.G with hρdef
  have hρ : ∀ v i, ρ v i = (((Γ.G *ᵥ v) i : ℤ) : ZMod 2) := fun _ _ => rfl
  have hmemM : ∀ v, v ∈ toralLat Γ L ↔ ρ v ∈ T := fun v => Iff.rfl
  have hdotN : ∀ v w : Fin c → ℤ, (Γ.G *ᵥ v) ⬝ᵥ (N *ᵥ (Γ.G *ᵥ w)) = v ⬝ᵥ (Γ.G *ᵥ w) := by
    intro v w
    rw [Matrix.mulVec_mulVec, hNG, Matrix.one_mulVec, dotProduct_comm, dot_G_comm Γ w v]
  have hcastBN : ∀ v w, (((v ⬝ᵥ (Γ.G *ᵥ w) : ℤ)) : ZMod 2) = BN (ρ v) (ρ w) := by
    intro v w
    rw [← hdotN, intCast_bilin, hBN]
    rfl
  rw [hmemM, ← hTorth]
  refine (LinearMap.BilinForm.mem_orthogonal_iff).2 (fun t ht => ?_)
  obtain ⟨a, ha, rfl⟩ := ht
  have hρv : ρ (N *ᵥ (fun i => topBit (L.t a i))) = tau2 L a := by
    funext i
    rw [hρ, Matrix.mulVec_mulVec, hGN, Matrix.one_mulVec]
  have hv : N *ᵥ (fun i => topBit (L.t a i)) ∈ toralLat Γ L := (hmemM _).2 ⟨a, ha, hρv.symm⟩
  show BN (tau2 L a) (ρ w) = 0
  rw [← hρv, ← hcastBN]
  exact (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).2 (hw _ hv)

/-- **The trade-off hypothesis holds at maximal toral rank** (with `M = M_T`, `s = 0`): every
half-projector preserves `M_T`. This recovers K11's maximal-toral theorem inside the
trade-off framework and shows the hypothesis is attained by every extremal example with
`dim K = c/2`. -/
theorem stab_eq_top_of_maximal (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (hK : Nat.card {a // L.S a = 1} ^ 2 = 2 ^ c)
    (b : Fin r → ZMod 2) : b ∈ halfProjStab L.S L.S_zero L.S_add (toralLat Γ L) := by
  intro v hv
  obtain ⟨u, hu, hdual⟩ := halfProj_toral_dual Γ L F hT b v hv
  exact ⟨u, toralLat_selfDual_of_maximal Γ L F hT hK u hdual, hu⟩

end U1
end B905.LatticeL
