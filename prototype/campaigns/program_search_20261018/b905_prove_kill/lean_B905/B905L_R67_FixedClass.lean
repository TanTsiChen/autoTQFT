import B905L_R65_Lagrangian


/-!
# Round 67 (part 3): classes containing an `A`-fixed odd vector contribute one dimension

This is the correct (weaker) replacement of the refuted R66 class-span conjecture
(`B905L_R67_PairCounter`, `B905L_R67_SharpCounter`).

* `card_range_dot_le_two`: if `f : A → {0,1}` is additive mod 2 and `f a = 0` forces
  `m · a = 0` for all `m ∈ O'`, then the values `(m · a)_{m ∈ O'}` take at most 2 values.
* **`card_range_le_of_lagrangian_classes_fixed`**: in the setting of R65
  `card_range_le_of_lagrangian_classes`, let `J` be a set of classes `i` each containing an odd
  vector `zᵢ` fixed by every `S_a` (`zᵢ + yᵢ ∈ M`). Then
  `|S(A)| ≤ 2^{c/8}` or `2 |S(A)| 2^{|J|} ≤ 2^{c/8 + 2j}`, i.e. `e ≤ c/8 − 1 + 2j − |J|`.
  (Proof: `a ↦ b_a(zᵢ)` is a character of `A`, equal to `1` wherever some character of the class
  group is nonzero, by `bit_one_of_congruent_pair`; so the class group spans `≤ 1` dimension.)
* **`L_of_lagrangian_classes_fixed`**: hence `8 r ≤ 5 c` when `2 j ≤ |J| + δ + 1`.

The examples of `B905L_R67_PairData` / `B905L_R67_SharpData` show that the per-class bound `2`
of R65 is attained by classes without fixed odd vector, already at `δ = 2`.
-/

open Matrix

namespace B905.LatticeL
namespace R67

open K11 R63 R64 R65

variable {c r : ℕ}

/-- **Counting with a separating character.** -/
lemma card_range_dot_le_two (O' : Finset (Fin r → ZMod 2)) (f : (Fin r → ZMod 2) → ℤ)
    (h01 : ∀ a, f a = 0 ∨ f a = 1) (hadd : ∀ a b, (2 : ℤ) ∣ f (a + b) - f a - f b)
    (hkey : ∀ a, f a = 0 → ∀ m ∈ O', m ⬝ᵥ a = 0) :
    Nat.card (Set.range (fun (a : Fin r → ZMod 2) (l : O') => (l : Fin r → ZMod 2) ⬝ᵥ a)) ≤ 2 := by
  classical
  let fO : (Fin r → ZMod 2) → (O' → ZMod 2) := fun a l => (l : Fin r → ZMod 2) ⬝ᵥ a
  show Nat.card (Set.range fO) ≤ 2
  have hz : ∀ a, f a = 0 → fO a = fO 0 := by
    intro a ha
    funext l
    simp only [fO, dotProduct_zero]
    exact hkey a ha l l.2
  have hone : ∀ a b, f a = 1 → f b = 1 → fO a = fO b := by
    intro a b ha hb
    have hab : f (a + b) = 0 := by
      have h := hadd a b
      rw [ha, hb] at h
      rcases h01 (a + b) with h0 | h1
      · exact h0
      · rw [h1] at h; norm_num at h
    funext l
    have h := hkey (a + b) hab l l.2
    rw [dotProduct_add] at h
    show (l : Fin r → ZMod 2) ⬝ᵥ a = (l : Fin r → ZMod 2) ⬝ᵥ b
    have key : ∀ u v : ZMod 2, u + v = 0 → u = v := by decide
    exact key _ _ h
  obtain ⟨a1, ha1⟩ : ∃ a1, ∀ a, f a = 1 → fO a = fO a1 := by
    by_cases h : ∃ a1, f a1 = 1
    · obtain ⟨a1, h1⟩ := h
      exact ⟨a1, fun a ha => hone a a1 ha h1⟩
    · push_neg at h
      exact ⟨0, fun a ha => absurd ha (h a)⟩
  let g : Fin 2 → (O' → ZMod 2) := ![fO 0, fO a1]
  have hsub : Set.range fO ⊆ Set.range g := by
    rintro _ ⟨a, rfl⟩
    rcases h01 a with h0 | h1
    · exact ⟨0, (hz a h0).symm⟩
    · exact ⟨1, (ha1 a h1).symm⟩
  have h1 := Nat.card_mono (Set.finite_range g) hsub
  have h2 := Nat.card_le_card_of_surjective (Set.rangeFactorization g)
    Set.rangeFactorization_surjective
  rw [Nat.card_eq_fintype_card (α := Fin 2), Fintype.card_fin] at h2
  omega

lemma prod_two_four {j : ℕ} (J : Finset (Fin j)) :
    (∏ i : Fin j, (if i ∈ J then 2 else 4 : ℕ)) * 2 ^ J.card = 4 ^ j := by
  classical
  have h1 : (∏ i : Fin j, (if i ∈ J then 2 else 1 : ℕ)) = 2 ^ J.card := by
    rw [Finset.prod_ite_mem, Finset.univ_inter, Finset.prod_const]
  rw [← h1, ← Finset.prod_mul_distrib]
  rw [show (4 : ℕ) ^ j = ∏ _i : Fin j, 4 by rw [Finset.prod_const, Finset.card_univ,
    Fintype.card_fin]]
  refine Finset.prod_congr rfl (fun i _ => ?_)
  split_ifs <;> norm_num

section Fixed

variable (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)

/-- **Generalised line case with fixed odd vectors.** In the setting of R65
`card_range_le_of_lagrangian_classes`, if each class `i ∈ J` contains an odd vector `zᵢ`
(`⟨zᵢ, zᵢ⟩ ≢ 0 mod 4`, `zᵢ + yᵢ ∈ M`) fixed by all of `S(A)`, then
`|S(A)| ≤ 2^{c/8}` or `2 |S(A)| 2^{|J|} ≤ 2^{c/8 + 2j}`. -/
theorem card_range_le_of_lagrangian_classes_fixed (h8 : 8 ∣ c)
    (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (U : Submodule (ZMod 2) (Fin c → ZMod 2)) (hUorth : (bform Γ).orthogonal U = U)
    (hstab : ∀ a, ∀ v, redHom Γ v ∈ U →
      ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p)
    {j : ℕ} (y : Fin j → Fin c → ℤ)
    (hcls : ∀ x, redHom Γ x ∈ U → ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x) →
      ∃ i, redHom Γ (x + y i) ∈ R39.toralSub L)
    (J : Finset (Fin j)) (z : Fin j → Fin c → ℤ)
    (hz : ∀ i ∈ J, ¬ (4 : ℤ) ∣ z i ⬝ᵥ (Γ.G *ᵥ z i) ∧ (∀ a, L.S a *ᵥ z i = z i) ∧
      redHom Γ (z i + y i) ∈ R39.toralSub L) :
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
    obtain ⟨hz4, hzfix, hzM⟩ := hz i hi
    refine card_range_dot_le_two (Og i) (fun a => R13.bitOf (phase L a (z i)))
      (fun a => bitOf_cases' _) (fun a b => bit_add Γ L a b (z i) (hzfix a) (hzfix b)) ?_
    intro a ha m hm
    by_contra hma
    obtain ⟨hmO, hmcls⟩ := (hmemOg i m).1 hm
    have hM : redHom Γ (z i + xo m) ∈ R39.toralSub L := by
      have h1 := hcls' m hmO
      rw [hmcls] at h1
      have e : redHom Γ (z i + xo m) = redHom Γ (z i + y i) + redHom Γ (xo m + y i) := by
        rw [map_add, map_add, map_add]
        have h22 : redHom Γ (y i) + redHom Γ (y i) = 0 := R62.vec2_add_self _
        rw [show redHom Γ (z i) + redHom Γ (y i) + (redHom Γ (xo m) + redHom Γ (y i)) =
          redHom Γ (z i) + redHom Γ (xo m) + (redHom Γ (y i) + redHom Γ (y i)) by abel, h22,
          add_zero]
      rw [e]
      exact (R39.toralSub L).add_mem hzM h1
    have h1 := bit_one_of_congruent_pair Γ L F hT a (z i) (xo m) hM hz4 (hzfix a)
      (hneg m hmO a hma)
    have ha' : R13.bitOf (phase L a (z i)) = 0 := ha
    rw [h1] at ha'
    exact absurd ha' one_ne_zero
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

/-- **L from fixed odd vectors.** Under the hypotheses of
`card_range_le_of_lagrangian_classes_fixed`, if `|K| = 2^k` and `2 j ≤ |J| + (c/2 − k) + 1`,
then `8 r ≤ 5 c`. -/
theorem L_of_lagrangian_classes_fixed (h8 : 8 ∣ c) (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k)
    (U : Submodule (ZMod 2) (Fin c → ZMod 2)) (hUorth : (bform Γ).orthogonal U = U)
    (hstab : ∀ a, ∀ v, redHom Γ v ∈ U →
      ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p)
    {j : ℕ} (y : Fin j → Fin c → ℤ)
    (hcls : ∀ x, redHom Γ x ∈ U → ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x) →
      ∃ i, redHom Γ (x + y i) ∈ R39.toralSub L)
    (J : Finset (Fin j)) (z : Fin j → Fin c → ℤ)
    (hz : ∀ i ∈ J, ¬ (4 : ℤ) ∣ z i ⬝ᵥ (Γ.G *ᵥ z i) ∧ (∀ a, L.S a *ᵥ z i = z i) ∧
      redHom Γ (z i + y i) ∈ R39.toralSub L)
    (hj : 2 * j ≤ J.card + (c / 2 - k) + 1) : 8 * r ≤ 5 * c := by
  rcases card_range_le_of_lagrangian_classes_fixed Γ L F h8 hT U hUorth hstab y hcls J z hz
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
      have hJ : 0 < 2 ^ J.card := by positivity
      have h1 := Nat.le_of_mul_le_mul_right h hJ
      omega
    exact L_of_image_le_deficiency h8 Γ L F hT hk h' (by omega)

end Fixed

end R67
end B905.LatticeL
