import B905L_R47

/-!
# Round 48: transversality of line atoms, the heavy-atom / kernel reduction of U*, and the link
with the diagonal model bound

Setting (as in Rounds 45–47).  `X ≤ V4^ι` is a configuration, `Dsp X` the span of the support
vectors `sv x`, `eXs X = dim X - dim Dsp X` the strengthened excess `e'`, `nsupp X` the number of
coordinates on which `X` is not identically zero, and `Ker X p` the kernel of coordinate `p`
inside `X`.

Results.

* `criticalS_transversal` (**transversality**): in a critical* configuration two coordinates
  either have the same kernel or transversal kernels (`Ker X p ⊔ Ker X q = X`).  Together with
  Round 47 (`criticalS_coord_surj`: every non-zero coordinate has a kernel of codimension 2) this
  says that a critical* configuration is a union of pairwise disjoint line atoms.
* `criticalS_vanish_on_Ker`: in a critical* configuration a coordinate that vanishes on `Ker X p`
  is identically zero or belongs to the atom of `p`.
* `ustar_of_remaining` (**heavy-atom / kernel reduction**): for any subspace-closed property `P`,
  the bound `8 e'(X) ≤ |supp X|` (Claim U*) holds for all configurations with `P` as soon as it
  holds for the critical* configurations with `P` in which every non-zero atom is *light*
  (`atomWt X p < 8`) and has *kernel defect one* (`dim Dsp (Ker X p) + 1 = dim Dsp X`).
* `TZ` (type-zero diagonal group data with a fixed central part `A₀`) is subspace closed, and
  `diag_bound_of_ustar` / `diag_bound_32_of_ustar`: if Claim U* holds on the remaining class for
  type-zero configurations, then every type-zero diagonal model satisfies
  `dim X + dim A₀ ≤ n + n / 8`; for `n = 32` (the frame length of `L1`, `L2`, `L3`) this is
  `dim X + dim A₀ ≤ 36`, i.e. `r ≤ 20`.
-/

open Module Finset
open B905.R40 B905.R43 B905.R45 B905.R46 B905.R47

namespace B905.R48

section General

variable {ι : Type*}

/-- The kernel of a linear map on a submodule, pushed into the ambient space, has the same
dimension. -/
lemma finrank_map_ker_subtype {M : Type*} [AddCommGroup M] [Module (ZMod 2) M]
    (X : Submodule (ZMod 2) (ι → V4)) (φ : X →ₗ[ZMod 2] M) :
    finrank (ZMod 2) ((LinearMap.ker φ).map X.subtype) = finrank (ZMod 2) (LinearMap.ker φ) :=
  Submodule.finrank_map_subtype_eq X _

variable [Fintype ι]

/-- The coordinate map of `p` on `X`. -/
def coordMap (X : Submodule (ZMod 2) (ι → V4)) (p : ι) : X →ₗ[ZMod 2] V4 :=
  (LinearMap.proj (R := ZMod 2) (φ := fun _ : ι => V4) p).comp X.subtype

omit [Fintype ι] in
lemma map_ker_coordMap (X : Submodule (ZMod 2) (ι → V4)) (p : ι) :
    (LinearMap.ker (coordMap X p)).map X.subtype = Ker X p := by
  ext y
  simp only [Submodule.mem_map, LinearMap.mem_ker, coordMap, LinearMap.coe_comp,
    Function.comp_apply, Submodule.coe_subtype, LinearMap.coe_proj, Function.eval, mem_Ker]
  constructor
  · rintro ⟨z, hz, rfl⟩; exact ⟨z.2, hz⟩
  · rintro ⟨hy, hyp⟩; exact ⟨⟨y, hy⟩, hyp, rfl⟩

/-- Rank–nullity for a coordinate: `dim X ≤ dim Ker X p + 2`. -/
lemma finrank_le_Ker_add_two (X : Submodule (ZMod 2) (ι → V4)) (p : ι) :
    finrank (ZMod 2) X ≤ finrank (ZMod 2) (Ker X p) + 2 := by
  have hrn := LinearMap.finrank_range_add_finrank_ker (coordMap X p)
  have h1 : finrank (ZMod 2) (LinearMap.range (coordMap X p)) ≤ 2 := by
    have := Submodule.finrank_le (LinearMap.range (coordMap X p))
    rwa [finrank_V4] at this
  have h2 := finrank_map_ker_subtype X (coordMap X p)
  rw [map_ker_coordMap] at h2
  omega

/-- For a non-zero coordinate of a critical* configuration, `dim Ker X p + 2 = dim X`. -/
lemma finrank_Ker_add_two {X : Submodule (ZMod 2) (ι → V4)} (hX : CriticalS X) (p : ι)
    (hp : ∃ x ∈ X, x p ≠ 0) : finrank (ZMod 2) (Ker X p) + 2 = finrank (ZMod 2) X := by
  have hrn := LinearMap.finrank_range_add_finrank_ker (coordMap X p)
  have hsurj : LinearMap.range (coordMap X p) = ⊤ := by
    rw [LinearMap.range_eq_top]
    intro v
    obtain ⟨x, hx, hxv⟩ := criticalS_coord_surj hX p hp v
    exact ⟨⟨x, hx⟩, hxv⟩
  rw [hsurj, finrank_top, finrank_V4] at hrn
  have h2 := finrank_map_ker_subtype X (coordMap X p)
  rw [map_ker_coordMap] at h2
  omega

/-- The kernel of a linear functional that does not vanish on `X` is a hyperplane of `X`. -/
lemma finrank_inf_ker_add_one (X : Submodule (ZMod 2) (ι → V4))
    (f : (ι → V4) →ₗ[ZMod 2] ZMod 2) (hf : ∃ x ∈ X, f x ≠ 0) :
    finrank (ZMod 2) (X ⊓ LinearMap.ker f : Submodule (ZMod 2) (ι → V4)) + 1 =
      finrank (ZMod 2) X := by
  let g : X →ₗ[ZMod 2] ZMod 2 := f.comp X.subtype
  have hrn := LinearMap.finrank_range_add_finrank_ker g
  have hsurj : LinearMap.range g = ⊤ := by
    obtain ⟨x, hx, hfx⟩ := hf
    rw [LinearMap.range_eq_top]
    intro c
    have hc1 : f x = 1 := zmod2_eq_one hfx
    refine ⟨c • ⟨x, hx⟩, ?_⟩
    simp [g, hc1]
  rw [hsurj, finrank_top, Module.finrank_self] at hrn
  have hmap : (LinearMap.ker g).map X.subtype = X ⊓ LinearMap.ker f := by
    ext y
    simp only [Submodule.mem_map, LinearMap.mem_ker, g, LinearMap.coe_comp, Function.comp_apply,
      Submodule.coe_subtype, Submodule.mem_inf]
    constructor
    · rintro ⟨z, hz, rfl⟩; exact ⟨z.2, hz⟩
    · rintro ⟨hy, hfy⟩; exact ⟨⟨y, hy⟩, hfy, rfl⟩
  have h2 := finrank_map_ker_subtype X g
  rw [hmap] at h2
  omega

/-- A linear functional on `V4` taking the value `1` at a prescribed non-zero vector. -/
def selV (u : V4) : V4 →ₗ[ZMod 2] ZMod 2 :=
  if u.1 = 1 then LinearMap.fst (ZMod 2) (ZMod 2) (ZMod 2)
  else LinearMap.snd (ZMod 2) (ZMod 2) (ZMod 2)

lemma selV_self {u : V4} (hu : u ≠ 0) : selV u u = 1 := by
  unfold selV
  have key : ∀ u : V4, u ≠ 0 → (if u.1 = 1 then u.1 else u.2) = 1 := by decide
  have := key u hu
  split_ifs with h
  · simp [h]
  · simp only [LinearMap.snd_apply]; simpa [h] using this

lemma V4_four : ∀ u0 u1 v : V4, u0 ≠ 0 → u1 ≠ 0 → u1 ≠ u0 →
    v = 0 ∨ v = u0 ∨ v = u1 ∨ v = u0 + u1 := by
  decide

omit [Fintype ι] in
/-- Elements of `X` vanishing at a coordinate `p` whose values at `q` cover `V4` force
`Ker X p ⊔ Ker X q = X`. -/
lemma sup_eq_of_cover {X : Submodule (ZMod 2) (ι → V4)} {p q : ι}
    (hcov : ∀ v : V4, ∃ y ∈ Ker X p, y q = v) : Ker X p ⊔ Ker X q = X := by
  apply le_antisymm (sup_le (Ker_le X p) (Ker_le X q))
  intro x hx
  obtain ⟨y, hy, hyq⟩ := hcov (x q)
  have hyX := (mem_Ker.1 hy).1
  have hz : x - y ∈ Ker X q := mem_Ker.2 ⟨X.sub_mem hx hyX, by simp [hyq]⟩
  have : x = y + (x - y) := by abel
  rw [this]
  exact Submodule.add_mem_sup hy hz

omit [Fintype ι] in
/-- On `Ker X p`, the values at `q` lie in a line `{0, u₀}` of `V4`, unless the kernels are
transversal. -/
lemma values_line {X : Submodule (ZMod 2) (ι → V4)} {p q : ι}
    (hsup : Ker X p ⊔ Ker X q ≠ X) {y0 : ι → V4} (hy0 : y0 ∈ Ker X p) (hy0q : y0 q ≠ 0) :
    ∀ y ∈ Ker X p, y q = 0 ∨ y q = y0 q := by
  intro y hy
  by_contra hne
  push_neg at hne
  apply hsup
  apply sup_eq_of_cover
  intro v
  rcases V4_four _ _ v hy0q hne.1 hne.2 with rfl | rfl | rfl | rfl
  · exact ⟨0, (Ker X p).zero_mem, rfl⟩
  · exact ⟨y0, hy0, rfl⟩
  · exact ⟨y, hy, rfl⟩
  · exact ⟨y0 + y, (Ker X p).add_mem hy0 hy, rfl⟩

/-- **Transversality.** In a critical* configuration two coordinates have either the same kernel
or transversal kernels. -/
theorem criticalS_transversal {X : Submodule (ZMod 2) (ι → V4)} (hX : CriticalS X) (p q : ι) :
    Ker X p = Ker X q ∨ Ker X p ⊔ Ker X q = X := by
  by_cases hp : ∃ x ∈ X, x p ≠ 0
  swap
  · push_neg at hp
    right
    apply le_antisymm (sup_le (Ker_le X p) (Ker_le X q))
    intro x hx
    exact Submodule.mem_sup_left (mem_Ker.2 ⟨hx, hp x hx⟩)
  by_cases hq : ∃ x ∈ X, x q ≠ 0
  swap
  · push_neg at hq
    right
    apply le_antisymm (sup_le (Ker_le X p) (Ker_le X q))
    intro x hx
    exact Submodule.mem_sup_right (mem_Ker.2 ⟨hx, hq x hx⟩)
  by_contra hcon
  push_neg at hcon
  obtain ⟨hne, hsup⟩ := hcon
  have hsup' : Ker X q ⊔ Ker X p ≠ X := by rwa [sup_comm]
  -- step A: each kernel is not contained in the other
  have hdimp := finrank_Ker_add_two hX p hp
  have hdimq := finrank_Ker_add_two hX q hq
  have hA : ∃ y ∈ Ker X p, y q ≠ 0 := by
    by_contra h
    push_neg at h
    apply hne
    apply Submodule.eq_of_le_of_finrank_eq
    · intro y hy; exact mem_Ker.2 ⟨(mem_Ker.1 hy).1, h y hy⟩
    · omega
  have hB : ∃ z ∈ Ker X q, z p ≠ 0 := by
    by_contra h
    push_neg at h
    apply hne
    symm
    apply Submodule.eq_of_le_of_finrank_eq
    · intro z hz; exact mem_Ker.2 ⟨(mem_Ker.1 hz).1, h z hz⟩
    · omega
  obtain ⟨y0, hy0, hy0q⟩ := hA
  obtain ⟨z0, hz0, hz0p⟩ := hB
  have hlp := values_line hsup hy0 hy0q
  have hlq := values_line hsup' hz0 hz0p
  -- step C: the hyperplane
  let f : (ι → V4) →ₗ[ZMod 2] ZMod 2 :=
    (selV (z0 p)).comp (LinearMap.proj (R := ZMod 2) (φ := fun _ : ι => V4) p) +
    (selV (y0 q)).comp (LinearMap.proj (R := ZMod 2) (φ := fun _ : ι => V4) q)
  have hf : ∀ x : ι → V4, f x = selV (z0 p) (x p) + selV (y0 q) (x q) := fun x => rfl
  have hfy0 : f y0 ≠ 0 := by
    rw [hf, (mem_Ker.1 hy0).2, map_zero, zero_add, selV_self hy0q]
    exact one_ne_zero
  have hdim := finrank_inf_ker_add_one X f ⟨y0, (mem_Ker.1 hy0).1, hfy0⟩
  have hH : ∀ h ∈ (X ⊓ LinearMap.ker f : Submodule (ZMod 2) (ι → V4)), (h p = 0 ↔ h q = 0) := by
    intro h hh
    rw [Submodule.mem_inf, LinearMap.mem_ker] at hh
    obtain ⟨hhX, hfh⟩ := hh
    rw [hf] at hfh
    constructor
    · intro hhp
      rcases hlp h (mem_Ker.2 ⟨hhX, hhp⟩) with h0 | h1
      · exact h0
      · exfalso
        rw [hhp, map_zero, zero_add, h1, selV_self hy0q] at hfh
        exact one_ne_zero hfh
    · intro hhq
      rcases hlq h (mem_Ker.2 ⟨hhX, hhq⟩) with h0 | h1
      · exact h0
      · exfalso
        rw [hhq, map_zero, add_zero, h1, selV_self hz0p] at hfh
        exact one_ne_zero hfh
  have hext := criticalS_pair_ext hX inf_le_left hdim p q hH
  apply hne
  ext x
  simp only [mem_Ker]
  constructor
  · rintro ⟨hx, hxp⟩; exact ⟨hx, (hext x hx).1 hxp⟩
  · rintro ⟨hx, hxq⟩; exact ⟨hx, (hext x hx).2 hxq⟩

/-- In a critical* configuration a coordinate vanishing on `Ker X p` is identically zero on `X`
or has the same kernel as `p`. -/
theorem criticalS_vanish_on_Ker {X : Submodule (ZMod 2) (ι → V4)} (hX : CriticalS X)
    (p q : ι) (hq : ∀ y ∈ Ker X p, y q = 0) : (∀ x ∈ X, x q = 0) ∨ Ker X q = Ker X p := by
  rcases criticalS_transversal hX p q with h | h
  · exact Or.inr h.symm
  · left
    have hle : Ker X p ≤ Ker X q := fun y hy => mem_Ker.2 ⟨(mem_Ker.1 hy).1, hq y hy⟩
    rw [sup_eq_right.2 hle] at h
    intro x hx
    rw [← h] at hx
    exact (mem_Ker.1 hx).2

/-- Two distinct line atoms of a critical* configuration are disjoint lines of the dual
projective geometry: the values of a non-zero coordinate `q` on `Ker X p` already cover `V4`. -/
theorem criticalS_disjoint_lines {X : Submodule (ZMod 2) (ι → V4)} (hX : CriticalS X)
    (p q : ι) (hq : ∃ x ∈ X, x q ≠ 0) (hne : Ker X p ≠ Ker X q) :
    ∀ v : V4, ∃ y ∈ Ker X p, y q = v := by
  rcases criticalS_transversal hX p q with h | h
  · exact absurd h hne
  · intro v
    obtain ⟨x, hx, hxv⟩ := criticalS_coord_surj hX q hq v
    rw [← h] at hx
    obtain ⟨y, hy, z, hz, rfl⟩ := Submodule.mem_sup.1 hx
    refine ⟨y, hy, ?_⟩
    rw [← hxv, Pi.add_apply, (mem_Ker.1 hz).2, add_zero]

/-! ## The heavy-atom / kernel reduction of Claim U* -/

open Classical in
/-- The weight of the atom of `p`: the number of coordinates with the same kernel as `p`. -/
noncomputable def atomWt (X : Submodule (ZMod 2) (ι → V4)) (p : ι) : ℕ :=
  (univ.filter (fun q => Ker X q = Ker X p)).card

variable [DecidableEq ι]

/-- Killing the atom of a non-zero coordinate `p` (passing to `Ker X p`) removes at least the
`atomWt X p` coordinates of that atom from the support. -/
lemma nsupp_Ker_add_atomWt (X : Submodule (ZMod 2) (ι → V4)) (p : ι)
    (hp : ∃ x ∈ X, x p ≠ 0) : nsupp (Ker X p) + atomWt X p ≤ nsupp X := by
  classical
  unfold nsupp atomWt
  have hdisj : Disjoint (univ.filter (fun i => ∃ x ∈ Ker X p, x i ≠ 0))
      (univ.filter (fun q => Ker X q = Ker X p)) := by
    rw [Finset.disjoint_left]
    intro i hi hi'
    simp only [mem_filter, mem_univ, true_and] at hi hi'
    obtain ⟨y, hy, hyi⟩ := hi
    rw [← hi'] at hy
    exact hyi (mem_Ker.1 hy).2
  have hsub : (univ.filter (fun i => ∃ x ∈ Ker X p, x i ≠ 0)) ∪
      (univ.filter (fun q => Ker X q = Ker X p)) ⊆
      univ.filter (fun i => ∃ x ∈ X, x i ≠ 0) := by
    intro i hi
    simp only [mem_union, mem_filter, mem_univ, true_and] at hi ⊢
    rcases hi with ⟨y, hy, hyi⟩ | hi
    · exact ⟨y, (mem_Ker.1 hy).1, hyi⟩
    · by_contra hcon
      push_neg at hcon
      obtain ⟨x, hx, hxp⟩ := hp
      have hxK : x ∈ Ker X i := mem_Ker.2 ⟨hx, hcon x hx⟩
      rw [hi] at hxK
      exact hxp (mem_Ker.1 hxK).2
  have h1 := card_le_card hsub
  rw [card_union_of_disjoint hdisj] at h1
  exact h1

omit [DecidableEq ι] in
/-- The span of supports strictly drops when passing to the kernel of a non-zero coordinate. -/
lemma finrank_Dsp_Ker_lt (X : Submodule (ZMod 2) (ι → V4)) (p : ι)
    (hp : ∃ x ∈ X, x p ≠ 0) :
    finrank (ZMod 2) (Dsp (Ker X p)) < finrank (ZMod 2) (Dsp X) := by
  apply Submodule.finrank_lt_finrank_of_lt
  refine lt_of_le_of_ne (Dsp_mono (Ker_le X p)) ?_
  intro heq
  obtain ⟨x, hx, hxp⟩ := hp
  have hle : Dsp (Ker X p) ≤
      LinearMap.ker (LinearMap.proj (R := ZMod 2) (φ := fun _ : ι => ZMod 2) p) := by
    unfold Dsp
    rw [Submodule.span_le]
    rintro _ ⟨y, hy, rfl⟩
    simp only [SetLike.mem_coe, LinearMap.mem_ker, LinearMap.coe_proj, Function.eval]
    exact (sv_apply_eq_zero_iff y p).2 (mem_Ker.1 hy).2
  have hmem : sv x ∈ Dsp (Ker X p) := heq ▸ sv_mem_Dsp hx
  have := hle hmem
  simp only [LinearMap.mem_ker, LinearMap.coe_proj, Function.eval] at this
  exact hxp ((sv_apply_eq_zero_iff x p).1 this)

omit [DecidableEq ι] in
lemma finrank_Ker_lt (X : Submodule (ZMod 2) (ι → V4)) (p : ι) (hp : ∃ x ∈ X, x p ≠ 0) :
    finrank (ZMod 2) (Ker X p) < finrank (ZMod 2) X := by
  apply Submodule.finrank_lt_finrank_of_lt
  refine lt_of_le_of_ne (Ker_le X p) ?_
  intro heq
  obtain ⟨x, hx, hxp⟩ := hp
  rw [← heq] at hx
  exact hxp (mem_Ker.1 hx).2

/-- The *remaining class* of Claim U*: critical* configurations in which every non-zero atom is
light (`atomWt < 8`) and has kernel defect one (`dim Dsp (Ker X p) + 1 = dim Dsp X`). -/
def RemainingClass (X : Submodule (ZMod 2) (ι → V4)) : Prop :=
  CriticalS X ∧ ∀ p, (∃ x ∈ X, x p ≠ 0) →
    atomWt X p < 8 ∧ finrank (ZMod 2) (Dsp (Ker X p)) + 1 = finrank (ZMod 2) (Dsp X)

/-- **One reduction step.** If `X` (with `P`) is not in the remaining class and the bound holds
for all proper subspaces with `P`, then it holds for `X`. -/
theorem ustar_step_of_not_remaining (P : Submodule (ZMod 2) (ι → V4) → Prop)
    (hP : ∀ X Y : Submodule (ZMod 2) (ι → V4), Y ≤ X → P X → P Y)
    (X : Submodule (ZMod 2) (ι → V4)) (hPX : P X)
    (ih : ∀ Y : Submodule (ZMod 2) (ι → V4), Y ≤ X →
      finrank (ZMod 2) Y < finrank (ZMod 2) X → P Y → (8 : ℤ) * eXs Y ≤ nsupp Y)
    (hX : ¬ RemainingClass X) : (8 : ℤ) * eXs X ≤ nsupp X := by
  by_cases hc : CriticalS X
  · have hr : ¬ ∀ p, (∃ x ∈ X, x p ≠ 0) →
        atomWt X p < 8 ∧ finrank (ZMod 2) (Dsp (Ker X p)) + 1 = finrank (ZMod 2) (Dsp X) :=
      fun h => hX ⟨hc, h⟩
    push_neg at hr
    obtain ⟨p, hp, hbad⟩ := hr
    have hK := ih (Ker X p) (Ker_le X p) (finrank_Ker_lt X p hp) (hP X _ (Ker_le X p) hPX)
    have hs := nsupp_Ker_add_atomWt X p hp
    have hD := finrank_Dsp_Ker_lt X p hp
    have hd := finrank_le_Ker_add_two X p
    unfold eXs at hK ⊢
    by_cases hw : atomWt X p < 8
    · have hD2 := hbad hw
      have : finrank (ZMod 2) (Dsp (Ker X p)) + 2 ≤ finrank (ZMod 2) (Dsp X) := by omega
      have hs' : (nsupp (Ker X p) : ℤ) ≤ nsupp X := by exact_mod_cast (by omega)
      omega
    · push_neg at hw
      have hs' : (nsupp (Ker X p) : ℤ) + 8 ≤ nsupp X := by exact_mod_cast (by omega)
      omega
  · unfold CriticalS at hc
    push_neg at hc
    obtain ⟨H, hHX, hdim, hD⟩ := hc
    have hH := ih H hHX (by rw [← hdim]; exact Nat.lt_succ_self _) (hP X H hHX hPX)
    have he := eXs_le_of_hyperplane hHX hdim hD
    have hs : (nsupp H : ℤ) ≤ nsupp X := by exact_mod_cast nsupp_mono hHX
    clear hD
    linarith

/-- **Heavy-atom / kernel reduction of Claim U*.** For a subspace-closed property `P`, the bound
`8 e'(X) ≤ |supp X|` holds for every configuration with `P` as soon as it holds for those in the
remaining class. -/
theorem ustar_of_remaining (P : Submodule (ZMod 2) (ι → V4) → Prop)
    (hP : ∀ X Y : Submodule (ZMod 2) (ι → V4), Y ≤ X → P X → P Y)
    (hrem : ∀ X, P X → RemainingClass X → (8 : ℤ) * eXs X ≤ nsupp X) :
    ∀ X, P X → (8 : ℤ) * eXs X ≤ nsupp X := by
  intro X
  induction h : finrank (ZMod 2) X using Nat.strong_induction_on generalizing X with
  | _ k ih =>
    intro hPX
    by_cases hr : RemainingClass X
    · exact hrem X hPX hr
    · exact ustar_step_of_not_remaining P hP X hPX
        (fun Y _ hY hPY => ih _ (h ▸ hY) Y rfl hPY) hr

/-- The pair kernel `Ker X p ⊓ Ker X q`. -/
def KerPair (X : Submodule (ZMod 2) (ι → V4)) (p q : ι) : Submodule (ZMod 2) (ι → V4) :=
  Ker X p ⊓ Ker X q

/-- The *pair-irreducible remaining class*: remaining-class configurations in which no pair
kernel `Y = Ker X p ⊓ Ker X q` of two non-zero atoms with different kernels gives an induction
step, i.e. `8 (e'(X) - e'(Y)) > |supp X| - |supp Y|` for all such pairs. -/
def RemainingClass2 (X : Submodule (ZMod 2) (ι → V4)) : Prop :=
  RemainingClass X ∧ ∀ p q, (∃ x ∈ X, x p ≠ 0) → (∃ x ∈ X, x q ≠ 0) → Ker X p ≠ Ker X q →
    (nsupp X : ℤ) - nsupp (KerPair X p q) < 8 * (eXs X - eXs (KerPair X p q))

/-- **Pair-kernel refinement of the reduction.** Claim U* holds for all configurations with `P`
as soon as it holds for the pair-irreducible remaining class. -/
theorem ustar_of_remaining2 (P : Submodule (ZMod 2) (ι → V4) → Prop)
    (hP : ∀ X Y : Submodule (ZMod 2) (ι → V4), Y ≤ X → P X → P Y)
    (hrem : ∀ X, P X → RemainingClass2 X → (8 : ℤ) * eXs X ≤ nsupp X) :
    ∀ X, P X → (8 : ℤ) * eXs X ≤ nsupp X := by
  intro X
  induction h : finrank (ZMod 2) X using Nat.strong_induction_on generalizing X with
  | _ k ih =>
    intro hPX
    have ih' : ∀ Y : Submodule (ZMod 2) (ι → V4), Y ≤ X →
        finrank (ZMod 2) Y < finrank (ZMod 2) X → P Y → (8 : ℤ) * eXs Y ≤ nsupp Y :=
      fun Y _ hY hPY => ih _ (h ▸ hY) Y rfl hPY
    by_cases hr : RemainingClass X
    · by_cases hr2 : RemainingClass2 X
      · exact hrem X hPX hr2
      · have : ¬ ∀ p q, (∃ x ∈ X, x p ≠ 0) → (∃ x ∈ X, x q ≠ 0) → Ker X p ≠ Ker X q →
            (nsupp X : ℤ) - nsupp (KerPair X p q) < 8 * (eXs X - eXs (KerPair X p q)) :=
          fun h2 => hr2 ⟨hr, h2⟩
        push_neg at this
        obtain ⟨p, q, hp, -, -, hstep⟩ := this
        have hYX : KerPair X p q ≤ X := le_trans inf_le_left (Ker_le X p)
        have hlt : finrank (ZMod 2) (KerPair X p q) < finrank (ZMod 2) X :=
          lt_of_le_of_lt (Submodule.finrank_mono inf_le_left) (finrank_Ker_lt X p hp)
        have hY := ih' _ hYX hlt (hP X _ hYX hPX)
        linarith
    · exact ustar_step_of_not_remaining P hP X hPX ih' hr

end General

/-! ## Type-zero diagonal data and the link with the model bound -/

section Model

variable {n : ℕ}

/-- Type-zero diagonal group data on `X` with central part `A₀`: all supports are doubly even
(as for supports in a doubly-even frame code), and there is a lift `μ` satisfying the group law
modulo `A₀` with every element `(x, μ x + a)` of model type zero. -/
def TZ (A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)) (X : Submodule (ZMod 2) (Fin n → V4)) : Prop :=
  (∀ x ∈ X, 4 ∣ wt (sv x)) ∧ ∃ μ : (Fin n → V4) → (Fin n → ZMod 2),
    (∀ x ∈ X, ∀ y ∈ X, μ (x + y) - μ x - μ y - betV x y ∈ A₀) ∧
    ∀ x ∈ X, ∀ a ∈ A₀, typN x (μ x + a) = 0

lemma TZ_mono (A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)) :
    ∀ X Y : Submodule (ZMod 2) (Fin n → V4), Y ≤ X → TZ A₀ X → TZ A₀ Y := by
  rintro X Y hYX ⟨h4, μ, hμ, ht⟩
  exact ⟨fun x hx => h4 x (hYX hx), μ, fun x hx y hy => hμ x (hYX hx) y (hYX hy),
    fun x hx a ha => ht x (hYX hx) a ha⟩

/-- **Claim U* on the remaining class implies the diagonal model bound.** If
`8 e'(X) ≤ |supp X|` holds for all type-zero configurations in the pair-irreducible remaining
class, then every
type-zero diagonal model with doubly-even supports satisfies `dim X + dim A₀ ≤ n + n / 8`. -/
theorem diag_bound_of_ustar (A₀ : Submodule (ZMod 2) (Fin n → ZMod 2))
    (hU : ∀ X, TZ A₀ X → RemainingClass2 X → (8 : ℤ) * eXs X ≤ nsupp X)
    (X : Submodule (ZMod 2) (Fin n → V4)) (h4 : ∀ x ∈ X, 4 ∣ wt (sv x))
    (μ : (Fin n → V4) → (Fin n → ZMod 2))
    (hμ : ∀ x ∈ X, ∀ y ∈ X, μ (x + y) - μ x - μ y - betV x y ∈ A₀)
    (htyp : ∀ x ∈ X, ∀ a ∈ A₀, typN x (μ x + a) = 0) :
    finrank (ZMod 2) X + finrank (ZMod 2) A₀ ≤ n + n / 8 := by
  have hUs := ustar_of_remaining2 (TZ A₀) (TZ_mono A₀) hU X ⟨h4, μ, hμ, htyp⟩
  have he := eX_le_eXs X
  have hns : nsupp X ≤ n := by
    unfold nsupp
    exact le_trans (card_le_univ _) (by simp)
  have hX : ∀ a ∈ A₀, ∀ x ∈ X, a ⬝ᵥ sv x = 0 := by
    intro a ha x hx
    have h00 := htyp 0 X.zero_mem 0 A₀.zero_mem
    have h0a := htyp 0 X.zero_mem a ha
    have hx0 := htyp x hx 0 A₀.zero_mem
    have hxa := htyp x hx a ha
    rw [add_zero] at h00 hx0
    exact orth_of_typeZeroN x (μ 0) (μ x) a h00 h0a hx0 hxa
  have h1' : ∀ a ∈ A₀, a ⬝ᵥ (1 : Fin n → ZMod 2) = 0 := by
    intro a ha
    have h00 := htyp 0 X.zero_mem 0 A₀.zero_mem
    have h0a := htyp 0 X.zero_mem a ha
    rw [add_zero] at h00
    exact one_orth_of_typeZeroN (μ 0) a h00 h0a
  have h2 := B905.R41.central_bound X A₀ ⊤ le_top hX h1'
  have h3 : finrank (ZMod 2) (D1 X) ≤ finrank (ZMod 2) ↥(Dsp X ⊔
      Submodule.span (ZMod 2) {(1 : Fin n → ZMod 2)} ⊔ B905.R40.dotB.orthogonal ⊤) :=
    Submodule.finrank_mono le_sup_left
  unfold eX at he
  omega

/-- **Length 32** (the frame length of `L1`, `L2`, `L3`): Claim U* on the pair-irreducible
remaining class gives
`dim X + dim A₀ ≤ 36`, i.e. `r = dim X + dim A₀ - 16 ≤ 20` for diagonal actions. -/
theorem diag_bound_32_of_ustar (A₀ : Submodule (ZMod 2) (Fin 32 → ZMod 2))
    (hU : ∀ X, TZ A₀ X → RemainingClass2 X → (8 : ℤ) * eXs X ≤ nsupp X)
    (X : Submodule (ZMod 2) (Fin 32 → V4)) (h4 : ∀ x ∈ X, 4 ∣ wt (sv x))
    (μ : (Fin 32 → V4) → (Fin 32 → ZMod 2))
    (hμ : ∀ x ∈ X, ∀ y ∈ X, μ (x + y) - μ x - μ y - betV x y ∈ A₀)
    (htyp : ∀ x ∈ X, ∀ a ∈ A₀, typN x (μ x + a) = 0) :
    finrank (ZMod 2) X + finrank (ZMod 2) A₀ ≤ 36 :=
  diag_bound_of_ustar A₀ hU X h4 μ hμ htyp

end Model


end B905.R48
