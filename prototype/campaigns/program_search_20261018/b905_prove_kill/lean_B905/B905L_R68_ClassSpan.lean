import B905L_R67_FixedClass


/-!
# Round 68, front A: class span and Statement L at deficiency two

Setting of R65/R67: `U ⊆ F₂^c` Lagrangian for `bform Γ` with `preLat U` half-projector stable,
the odd vectors of `preLat U` fall into `j` classes modulo `M = R39.toralSub L` (representatives
`yᵢ`).

* `ClassSpanLeOne Γ L U yᵢ`: **class `i` spans at most one dimension**, i.e. there is a
  character `f` of `A` whose kernel fixes every odd eigenvector of `preLat U` in class `i`.
  (Equivalently, the characters of `A` occurring on odd eigenvectors of class `i` all lie in
  `{0, f}`.) R67's "class containing an `A`-fixed odd vector" is a special case
  (`classSpanLeOne_of_fixed`).
* **`card_range_le_of_lagrangian_classes_span`**: if `J` is a set of classes each spanning at
  most one dimension, then `|S(A)| ≤ 2^{c/8}` or `2 |S(A)| 2^{|J|} ≤ 2^{c/8 + 2j}`.
* **`L_of_lagrangian_classes_span`**: L when `2j ≤ |J| + δ + 1`.
* **`L_of_defect_le_two_of_span`**: Statement L for every action with deficiency `δ ≤ 2`, given
  at `δ = 2` the R65 data (G1)+(G2) (a stable Lagrangian `U` whose odd vectors fall into two
  classes) **and** that at least one of the two classes spans at most one dimension
  ("at most one odd class group spans two dimensions"). This is the precise reduction of
  `L_of_defect_le_two` to the triple-lemma consequence.
-/

open Matrix

namespace B905.LatticeL
namespace R68

open K11 R63 R64 R65 R67

variable {c r : ℕ}

lemma zmod2_val_cases (u : ZMod 2) : (u.val : ℤ) = 0 ∨ (u.val : ℤ) = 1 := by
  fin_cases u
  · left; rfl
  · right; rfl

lemma zmod2_val_add (u v : ZMod 2) :
    (2 : ℤ) ∣ ((u + v).val : ℤ) - (u.val : ℤ) - (v.val : ℤ) := by
  fin_cases u <;> fin_cases v <;> decide

section Span

variable (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)

/-- **Class span at most one.** The class of `yi` (odd vectors `x` of `preLat U` with
`x + yi ∈ M`) spans at most one dimension: some character `f` of `A` has kernel fixing every odd
eigenvector of `preLat U` in that class. -/
def ClassSpanLeOne (U : Submodule (ZMod 2) (Fin c → ZMod 2)) (yi : Fin c → ℤ) : Prop :=
  ∃ f : Fin r → ZMod 2, ∀ x, redHom Γ x ∈ U → ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x) →
    (∀ g, L.S g *ᵥ x = x ∨ L.S g *ᵥ x = -x) → redHom Γ (x + yi) ∈ R39.toralSub L →
    ∀ a, f ⬝ᵥ a = 0 → L.S a *ᵥ x = x

theorem card_range_le_of_lagrangian_classes_span (h8 : 8 ∣ c)
    (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (U : Submodule (ZMod 2) (Fin c → ZMod 2)) (hUorth : (bform Γ).orthogonal U = U)
    (hstab : ∀ a, ∀ v, redHom Γ v ∈ U →
      ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p)
    {j : ℕ} (y : Fin j → Fin c → ℤ)
    (hcls : ∀ x, redHom Γ x ∈ U → ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x) →
      ∃ i, redHom Γ (x + y i) ∈ R39.toralSub L)
    (J : Finset (Fin j)) (hJ : ∀ i ∈ J, ClassSpanLeOne Γ L U (y i)) :
    Nat.card (Set.range L.S) ≤ 2 ^ (c / 8) ∨
      2 * Nat.card (Set.range L.S) * 2 ^ J.card ≤ 2 ^ (c / 8 + 2 * j) := by
  classical
  have hUk : 2 * Module.finrank (ZMod 2) U = c := by
    have := finrank_add_finrank_orth Γ U
    rw [hUorth] at this
    omega
  have hN2 : ∀ v ∈ preLat Γ U, ∀ w ∈ preLat Γ U, (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w) := by
    intro v hv w hw
    apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1
    rw [cast_dot_eq_bform]
    have hw' : redHom Γ w ∈ (bform Γ).orthogonal U := by rw [hUorth]; exact hw
    rw [LinearMap.BilinForm.mem_orthogonal_iff] at hw'
    exact hw' _ hv
  have hidx : Nat.card ((Fin c → ℤ) ⧸ preLat Γ U) ^ 2 = 2 ^ c := by
    rw [card_quot_preLat, ← pow_mul]; congr 1; omega
  have hproj : ∀ a, ∀ v ∈ preLat Γ U, ∃ w ∈ preLat Γ U, v + L.S a *ᵥ v = (2 : ℤ) • w := by
    intro a v hv
    obtain ⟨p, hp, he⟩ := hstab a v hv
    exact ⟨p, hp, he⟩
  obtain ⟨E, O, -, hdet, hE8, hO8, hOx⟩ := halfProj_odd_decomp Γ L.S L.isometry L.S_zero
    L.S_add h8 (preLat Γ U) hN2 hidx hproj
  have hfE : Nat.card (Set.range (fun a l => (l : Fin r → ZMod 2) ⬝ᵥ a : (Fin r → ZMod 2) →
      (E → ZMod 2))) ≤ 2 ^ E.card := by
    have := Nat.card_le_card_of_injective (fun x : Set.range (fun a l =>
      (l : Fin r → ZMod 2) ⬝ᵥ a : (Fin r → ZMod 2) → (E → ZMod 2)) => x.1) Subtype.val_injective
    rwa [Nat.card_eq_fintype_card (α := E → ZMod 2), Fintype.card_fun, ZMod.card,
      Fintype.card_coe] at this
  let fE : (Fin r → ZMod 2) → (E → ZMod 2) := fun a l => (l : Fin r → ZMod 2) ⬝ᵥ a
  by_cases hO : O.Nonempty
  swap
  · left
    rw [Finset.not_nonempty_iff_eq_empty] at hO
    have hcount := card_range_le_mul L.S fE (fun _ => ()) (fun a b h1 _ => hdet a b
      (fun l hl => congrFun h1 ⟨l, hl⟩)
      (fun l hl => by rw [hO] at hl; exact absurd hl (Finset.notMem_empty _)))
    have hU1 : Nat.card (Set.range (fun _ : Fin r → ZMod 2 => ())) ≤ 1 := by
      have := Nat.card_le_card_of_injective (fun x : Set.range (fun _ : Fin r → ZMod 2 => ()) =>
        x.1) Subtype.val_injective
      rwa [Nat.card_unique (α := Unit)] at this
    have hEc : E.card ≤ c / 8 := by omega
    calc Nat.card (Set.range L.S)
        ≤ Nat.card (Set.range fE) * Nat.card (Set.range (fun _ : Fin r → ZMod 2 => ())) := hcount
      _ ≤ 2 ^ E.card * 1 := Nat.mul_le_mul hfE hU1
      _ ≤ 2 ^ (c / 8) := by rw [mul_one]; exact Nat.pow_le_pow_right (by norm_num) hEc
  right
  have hO8' := hO8 hO
  choose! xo hxo using hOx
  have hclsO : ∀ l ∈ O, ∃ i, redHom Γ (xo l + y i) ∈ R39.toralSub L :=
    fun l hl => hcls (xo l) (hxo l hl).1 (hxo l hl).2.2
  have hj : 1 ≤ j := by
    obtain ⟨l0, hl0⟩ := hO
    obtain ⟨i, -⟩ := hclsO l0 hl0
    exact Nat.one_le_iff_ne_zero.2 (fun h0 => by subst h0; exact i.elim0)
  haveI : Nonempty (Fin j) := ⟨⟨0, hj⟩⟩
  choose! cls hcls' using hclsO
  -- the groups of odd characters
  let Og : Fin j → Finset (Fin r → ZMod 2) := fun i => O.filter (fun l => cls l = i)
  have hmemOg : ∀ i l, l ∈ Og i ↔ l ∈ O ∧ cls l = i := fun i l => Finset.mem_filter
  have hfix : ∀ l ∈ O, ∀ b, l ⬝ᵥ b = 0 → L.S b *ᵥ xo l = xo l := by
    intro l hl b hb
    rw [(hxo l hl).2.1 b, charSign, if_pos hb, one_smul]
  have hneg : ∀ l ∈ O, ∀ b, l ⬝ᵥ b ≠ 0 → L.S b *ᵥ xo l = - xo l := by
    intro l hl b hb
    rw [(hxo l hl).2.1 b, charSign, if_neg hb, neg_one_smul]
  -- pairs in one group are congruent modulo `M`
  have hpair : ∀ i, ∀ l ∈ Og i, ∀ l' ∈ Og i,
      redHom Γ (xo l + xo l') ∈ R39.toralSub L := by
    intro i l hl l' hl'
    obtain ⟨hlO, hli⟩ := (hmemOg i l).1 hl
    obtain ⟨hl'O, hl'i⟩ := (hmemOg i l').1 hl'
    have h1 := hcls' l hlO
    have h2 := hcls' l' hl'O
    rw [hli] at h1
    rw [hl'i] at h2
    have e : redHom Γ (xo l + xo l') =
        redHom Γ (xo l + y i) + redHom Γ (xo l' + y i) := by
      rw [map_add, map_add, map_add]
      have h22 : redHom Γ (y i) + redHom Γ (y i) = 0 := R62.vec2_add_self _
      rw [show redHom Γ (xo l) + redHom Γ (y i) + (redHom Γ (xo l') + redHom Γ (y i)) =
        redHom Γ (xo l) + redHom Γ (xo l') + (redHom Γ (y i) + redHom Γ (y i)) by abel, h22,
        add_zero]
    rw [e]
    exact (R39.toralSub L).add_mem h1 h2
  -- the covering condition in each group
  have hC1 : ∀ i, ∀ l ∈ Og i, ∀ a a' : Fin r → ZMod 2, l ⬝ᵥ a = 0 → l ⬝ᵥ a' = 0 →
      (∀ m ∈ Og i, m ⬝ᵥ a = 0) ∨ (∀ m ∈ Og i, m ⬝ᵥ a' = 0) ∨
        (∀ m ∈ Og i, m ⬝ᵥ (a + a') = 0) := by
    intro i l hl a a' ha ha'
    have hlO := ((hmemOg i l).1 hl).1
    have hbit : ∀ b, l ⬝ᵥ b = 0 → ¬ (∀ m ∈ Og i, m ⬝ᵥ b = 0) →
        R13.bitOf (phase L b (xo l)) = 1 := by
      intro b hb hnb
      push_neg at hnb
      obtain ⟨m, hm, hmb⟩ := hnb
      have hmO := ((hmemOg i m).1 hm).1
      exact bit_one_of_congruent_pair Γ L F hT b (xo l) (xo m) (hpair i l hl m hm)
        (hxo l hlO).2.2 (hfix l hlO b hb) (hneg m hmO b hmb)
    by_contra hcon
    push_neg at hcon
    obtain ⟨h1, h2, h3⟩ := hcon
    have haa' : l ⬝ᵥ (a + a') = 0 := by rw [dotProduct_add, ha, ha', add_zero]
    have hb := bit_add Γ L a a' (xo l) (hfix l hlO a ha) (hfix l hlO a' ha')
    rw [hbit _ haa' (by push_neg; exact h3), hbit a ha (by push_neg; exact h1),
      hbit a' ha' (by push_neg; exact h2)] at hb
    omega
  have hg4 : ∀ i, Nat.card (Set.range
      (fun (a : Fin r → ZMod 2) (l : Og i) => (l : Fin r → ZMod 2) ⬝ᵥ a)) ≤ 4 :=
    fun i => card_range_dot_le_four (Og i) (hC1 i)
  -- classes with an `A`-fixed odd vector contribute at most one dimension
  have hg2 : ∀ i ∈ J, Nat.card (Set.range
      (fun (a : Fin r → ZMod 2) (l : Og i) => (l : Fin r → ZMod 2) ⬝ᵥ a)) ≤ 2 := by
    intro i hi
    obtain ⟨f, hf⟩ := hJ i hi
    refine card_range_dot_le_two (Og i) (fun a => ((f ⬝ᵥ a).val : ℤ))
      (fun a => zmod2_val_cases _) (fun a b => by
        show (2 : ℤ) ∣ ((f ⬝ᵥ (a + b)).val : ℤ) - ((f ⬝ᵥ a).val : ℤ) - ((f ⬝ᵥ b).val : ℤ)
        rw [dotProduct_add]; exact zmod2_val_add _ _) ?_
    intro a ha m hm
    have ha' : f ⬝ᵥ a = 0 := by
      have h0 : (f ⬝ᵥ a).val = 0 := by exact_mod_cast (show ((f ⬝ᵥ a).val : ℤ) = 0 from ha)
      exact (ZMod.val_eq_zero _).1 h0
    by_contra hma
    obtain ⟨hmO, hmcls⟩ := (hmemOg i m).1 hm
    have h1 := hcls' m hmO
    rw [hmcls] at h1
    have hpm : ∀ g, L.S g *ᵥ xo m = xo m ∨ L.S g *ᵥ xo m = -xo m := by
      intro g
      by_cases hg : m ⬝ᵥ g = 0
      · exact Or.inl (hfix m hmO g hg)
      · exact Or.inr (hneg m hmO g hg)
    have hfx := hf (xo m) (hxo m hmO).1 (hxo m hmO).2.2 hpm h1 a ha'
    have hng := hneg m hmO a hma
    rw [hng] at hfx
    have hx0 : xo m = 0 := by
      have h2 : (2 : ℤ) • xo m = 0 := by
        rw [two_smul]; nth_rewrite 1 [← hfx]; exact neg_add_cancel _
      exact (smul_eq_zero.1 h2).resolve_left (by norm_num)
    apply (hxo m hmO).2.2
    rw [hx0, Matrix.mulVec_zero, dotProduct_zero]
    exact dvd_zero _
  -- the coordinate maps
  let fG : (Fin r → ZMod 2) → (∀ i : Fin j, (Og i → ZMod 2)) :=
    fun a i l => (l : Fin r → ZMod 2) ⬝ᵥ a
  have hcount := card_range_le_mul L.S fE fG (fun a b h1 h2 => hdet a b
    (fun l hl => congrFun h1 ⟨l, hl⟩)
    (fun l hl => by
      have hl' : l ∈ Og (cls l) := (hmemOg _ l).2 ⟨hl, rfl⟩
      have := congrFun (congrFun h2 (cls l)) ⟨l, hl'⟩
      exact this))
  have hfG : Nat.card (Set.range fG) ≤ ∏ i : Fin j, (if i ∈ J then 2 else 4) := by
    have h := card_range_le_prod fG
      (fun i (a : Fin r → ZMod 2) (l : Og i) => (l : Fin r → ZMod 2) ⬝ᵥ a)
      (fun a b hab => funext hab)
    refine h.trans (Finset.prod_le_prod' (fun i _ => ?_))
    split_ifs with hi
    · exact hg2 i hi
    · exact hg4 i
  have hprod := prod_two_four J
  have hEc : E.card + 1 ≤ c / 8 := by omega
  calc 2 * Nat.card (Set.range L.S) * 2 ^ J.card
      ≤ 2 * (Nat.card (Set.range fE) * Nat.card (Set.range fG)) * 2 ^ J.card :=
        Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ hcount)
    _ ≤ 2 * (2 ^ E.card * ∏ i : Fin j, (if i ∈ J then 2 else 4)) * 2 ^ J.card :=
        Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ (Nat.mul_le_mul hfE hfG))
    _ = 2 ^ (E.card + 1 + 2 * j) := by
        rw [show 2 * (2 ^ E.card * ∏ i : Fin j, (if i ∈ J then 2 else 4)) * 2 ^ J.card =
          2 * 2 ^ E.card * ((∏ i : Fin j, (if i ∈ J then 2 else 4)) * 2 ^ J.card) by ring,
          hprod, pow_add, pow_add, pow_mul]
        ring
    _ ≤ 2 ^ (c / 8 + 2 * j) := Nat.pow_le_pow_right (by norm_num) (by omega)


/-- **L from class spans.** Under the hypotheses of
`card_range_le_of_lagrangian_classes_span`, if `|K| = 2^k` and `2 j ≤ |J| + (c/2 − k) + 1`,
then `8 r ≤ 5 c`. -/
theorem L_of_lagrangian_classes_span (h8 : 8 ∣ c) (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k)
    (U : Submodule (ZMod 2) (Fin c → ZMod 2)) (hUorth : (bform Γ).orthogonal U = U)
    (hstab : ∀ a, ∀ v, redHom Γ v ∈ U →
      ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p)
    {j : ℕ} (y : Fin j → Fin c → ℤ)
    (hcls : ∀ x, redHom Γ x ∈ U → ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x) →
      ∃ i, redHom Γ (x + y i) ∈ R39.toralSub L)
    (J : Finset (Fin j)) (hJ : ∀ i ∈ J, ClassSpanLeOne Γ L U (y i))
    (hj : 2 * j ≤ J.card + (c / 2 - k) + 1) : 8 * r ≤ 5 * c := by
  rcases card_range_le_of_lagrangian_classes_span Γ L F h8 hT U hUorth hstab y hcls J hJ
    with h | h
  · exact L_of_image_le_deficiency h8 Γ L F hT hk h (by omega)
  · have hpos : 0 < Nat.card (Set.range L.S) := by
      haveI : Finite (Set.range L.S) := (Set.finite_range _).to_subtype
      exact Nat.card_pos_iff.2 ⟨⟨L.S 0, 0, rfl⟩, inferInstance⟩
    have hle : J.card + 1 ≤ c / 8 + 2 * j := by
      by_contra hcon
      push_neg at hcon
      have h1 : 2 ^ (c / 8 + 2 * j) < 2 * 2 ^ J.card := by
        rw [← pow_succ']
        exact Nat.pow_lt_pow_right (by norm_num) (by omega)
      have h2 : 2 * 2 ^ J.card ≤ 2 * Nat.card (Set.range L.S) * 2 ^ J.card :=
        Nat.mul_le_mul_right _ (by omega)
      omega
    obtain ⟨e, he⟩ : ∃ e, c / 8 + 2 * j = e + 1 + J.card := ⟨c / 8 + 2 * j - 1 - J.card, by omega⟩
    rw [he, pow_add, pow_succ] at h
    have h' : Nat.card (Set.range L.S) ≤ 2 ^ e := by
      have hJ0 : 0 < 2 ^ J.card := by positivity
      have h1 := Nat.le_of_mul_le_mul_right h hJ0
      omega
    exact L_of_image_le_deficiency h8 Γ L F hT hk h' (by omega)

/-- R67's fixed-vector hypothesis is a special case of `ClassSpanLeOne`: a class containing an
odd vector `z` fixed by all of `S(A)` spans at most one dimension (with `f` the bit character
`a ↦ b_a(z)`). -/
theorem classSpanLeOne_of_fixed (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (U : Submodule (ZMod 2) (Fin c → ZMod 2)) (yi z : Fin c → ℤ)
    (hz4 : ¬ (4 : ℤ) ∣ z ⬝ᵥ (Γ.G *ᵥ z)) (hzfix : ∀ a, L.S a *ᵥ z = z)
    (hzM : redHom Γ (z + yi) ∈ R39.toralSub L) : ClassSpanLeOne Γ L U yi := by
  classical
  -- the bit character `a ↦ b_a(z)` is additive, so it is `a ↦ f ⬝ᵥ a` for some `f`
  let g : (Fin r → ZMod 2) →+ ZMod 2 :=
    { toFun := fun a => ((R13.bitOf (phase L a z) : ℤ) : ZMod 2)
      map_zero' := by
        have h := bit_add Γ L 0 0 z (hzfix 0) (hzfix 0)
        rw [add_zero] at h
        rcases bitOf_cases' (phase L 0 z) with h0 | h1
        · rw [h0]; rfl
        · rw [h1] at h; norm_num at h
      map_add' := fun a b => by
        have h := bit_add Γ L a b z (hzfix a) (hzfix b)
        have h' := (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).2 h
        push_cast at h' ⊢
        linear_combination h' }
  let f : Fin r → ZMod 2 := fun i => g (Pi.single i 1)
  have hsingle : ∀ (i : Fin r) (u : ZMod 2), g (Pi.single i u) = u * f i := by
    intro i u
    rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) u with rfl | rfl
    · simp
    · simp [f]
  have hf : ∀ a, f ⬝ᵥ a = g a := by
    intro a
    conv_rhs => rw [← Finset.univ_sum_single a]
    rw [map_sum]
    simp only [dotProduct, hsingle]
    exact Finset.sum_congr rfl (fun i _ => mul_comm _ _)
  refine ⟨f, fun x hxU hx4 hpm hxM a ha => ?_⟩
  rcases hpm a with h | h
  · exact h
  · exfalso
    have hM : redHom Γ (z + x) ∈ R39.toralSub L := by
      have e : redHom Γ (z + x) = redHom Γ (z + yi) + redHom Γ (x + yi) := by
        rw [map_add, map_add, map_add]
        have h22 : redHom Γ yi + redHom Γ yi = 0 := R62.vec2_add_self _
        rw [show redHom Γ z + redHom Γ yi + (redHom Γ x + redHom Γ yi) =
          redHom Γ z + redHom Γ x + (redHom Γ yi + redHom Γ yi) by abel, h22, add_zero]
      rw [e]
      exact (R39.toralSub L).add_mem hzM hxM
    have h1 := bit_one_of_congruent_pair Γ L F hT a z x hM hz4 (hzfix a) h
    rw [hf] at ha
    have : ((R13.bitOf (phase L a z) : ℤ) : ZMod 2) = 0 := ha
    rw [h1] at this
    exact absurd this (by decide)

/-- **Statement L at deficiency `≤ 2`, given (G1), (G2) and one class of span `≤ 1`.**
Every type-zero action with `δ = c/2 − k ≤ 2` satisfies `8 r ≤ 5 c`, provided that, when
`δ = 2`, there is a stable Lagrangian `U` (`U^⊥ = U`, `preLat U` half-projector stable: (G1)+(G2))
whose odd vectors fall into two classes `y 0`, `y 1` modulo `M`, at least one of which spans at
most one dimension. (For `δ ≤ 1` this is R64 `L_of_defect_le_one`.) -/
theorem L_of_defect_le_two_of_span (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hδ : c / 2 - k ≤ 2)
    (hG : c / 2 - k = 2 → ∃ (U : Submodule (ZMod 2) (Fin c → ZMod 2)) (y : Fin 2 → Fin c → ℤ),
      (bform Γ).orthogonal U = U ∧
      (∀ a, ∀ v, redHom Γ v ∈ U → ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p) ∧
      (∀ x, redHom Γ x ∈ U → ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x) →
        ∃ i, redHom Γ (x + y i) ∈ R39.toralSub L) ∧
      (ClassSpanLeOne Γ L U (y 0) ∨ ClassSpanLeOne Γ L U (y 1))) :
    8 * r ≤ 5 * c := by
  classical
  have h8 := eight_dvd_rank_of_even_unimodular Γ.G Γ.symm Γ.posDef Γ.evenDiag Γ.det_one
  have hK := toral_kernel_card_sq_le Γ L F hT
  rw [hk, ← pow_mul] at hK
  have hkc : k * 2 ≤ c := (Nat.pow_le_pow_iff_right (by norm_num)).1 hK
  by_cases h2 : c / 2 - k = 2
  · obtain ⟨U, y, hUorth, hstab, hcls, hspan⟩ := hG h2
    rcases hspan with h0 | h1
    · exact L_of_lagrangian_classes_span Γ L F h8 hT hk U hUorth hstab y hcls {0}
        (by intro i hi; rw [Finset.mem_singleton] at hi; subst hi; exact h0)
        (by rw [Finset.card_singleton]; omega)
    · exact L_of_lagrangian_classes_span Γ L F h8 hT hk U hUorth hstab y hcls {1}
        (by intro i hi; rw [Finset.mem_singleton] at hi; subst hi; exact h1)
        (by rw [Finset.card_singleton]; omega)
  · refine R64.L_of_defect_le_one Γ L F hT ?_
    rw [hk, ← pow_mul, show (4 : ℕ) = 2 ^ 2 by norm_num, ← pow_add]
    exact Nat.pow_le_pow_right (by norm_num) (by obtain ⟨m, rfl⟩ := h8; omega)

end Span

end R68
end B905.LatticeL
