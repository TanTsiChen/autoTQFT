import B905L_R64_DefectOne


/-!
# Round 65 (part 1): the generalised line case — stable Lagrangian overlattices of `M`

Setting: `L` type zero, `|K| = 2^k`, deficiency `δ = c/2 − k`, `T = τ(K)`, `M = preLat T`,
`X = T^⊥/T` of dimension `2δ`. Statement L is equivalent to `e ≤ c/8 + δ` (`e = log₂ |S(A)|`,
`gap_bound_iff`); `L_of_image_le_deficiency` packages this.

* `bit_one_of_congruent_pair`: the R64 key lemma for every deficiency — if `x + n ∈ M`,
  `S_a x = x`, `S_a n = −n` and `⟨x, x⟩ ≢ 0 (mod 4)`, the phase bit `b_a(x)` is `1`.
* `card_range_dot_le_four`: the R64 counting argument, abstracted: a set of characters `O'` for
  which the "three-element covering" condition holds spans at most 2 dimensions.
* **`card_range_le_of_lagrangian_classes`** (generalised line case): let `U ⊆ F₂^c` be
  Lagrangian for the mod-2 form (`U^⊥ = U`, i.e. `preLat U` is 2-self-dual of index `2^{c/2}`)
  and half-projector stable, and suppose the vectors of `preLat U` with norm `≢ 0 (mod 4)` lie in
  at most `j` classes modulo `M`. Then `|S(A)| ≤ 2^{c/8}` or `2 |S(A)| ≤ 2^{c/8 + 2j}`: the odd
  characters split into `≤ j` groups, each spanning `≤ 2` dimensions.
* **`L_of_lagrangian_classes`**: hence `8 r ≤ 5 c` whenever `2 j ≤ δ + 1`. For `j = 0`
  (`preLat U` even after halving, i.e. `q|_U = 0`) and for `j = 1` (a single odd class, the R64
  line case `L_of_defectOne_line`) this holds at every deficiency.
-/

open Matrix

namespace B905.LatticeL
namespace R65

open K11 R63 R64

variable {c r : ℕ}

/-- **L from the image bound at deficiency `δ = c/2 − k`.** If `|S(A)| ≤ 2^e` with
`e ≤ c/8 + (c/2 − k)` then `8 r ≤ 5 c`. -/
theorem L_of_image_le_deficiency (h8 : 8 ∣ c) (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) {k e : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (he : Nat.card (Set.range L.S) ≤ 2 ^ e)
    (hek : e ≤ c / 8 + (c / 2 - k)) : 8 * r ≤ 5 * c := by
  obtain ⟨b, hb⟩ : ∃ b, Nat.card (Set.range L.S) = 2 ^ b := by
    have hr' := card_eq_kernel_mul_image L
    rw [hk] at hr'
    have hdvd : Nat.card (Set.range L.S) ∣ 2 ^ r := ⟨2 ^ k, by rw [hr']; ring⟩
    obtain ⟨b, -, hb⟩ := (Nat.dvd_prime_pow Nat.prime_two).1 hdvd
    exact ⟨b, hb⟩
  apply (gap_bound_iff h8 Γ L F hT hk hb).1
  rw [hb] at he
  have := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 he
  omega

section Bits

variable (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)

/-- **The key bit lemma, any deficiency.** If `x + n ∈ M`, `S_a x = x`, `S_a n = −n` and
`⟨x, x⟩ ≢ 0 (mod 4)`, then the phase bit `b_a(x)` is `1` (since `x = π_a(x + n)`, the coupling on
`M` gives `4 ∣ ⟨x, x⟩ + 2 b_a(x)`). -/
theorem bit_one_of_congruent_pair (hT : ∀ a, a ≠ 0 → TypeZero F a) (a : Fin r → ZMod 2)
    (x n : Fin c → ℤ) (hxn : redHom Γ (x + n) ∈ R39.toralSub L)
    (hx4 : ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x)) (hxf : L.S a *ᵥ x = x) (hnf : L.S a *ᵥ n = -n) :
    R13.bitOf (phase L a x) = 1 := by
  have hp : (x + n) + L.S a *ᵥ (x + n) = (2 : ℤ) • x := by
    rw [Matrix.mulVec_add, hxf, hnf, two_smul]; abel
  have h4 := coupling_M Γ L F hT a (x + n) x hxn hp
  rcases bitOf_cases' (phase L a x) with h0 | h1
  · rw [h0, mul_zero, add_zero] at h4
    exact absurd h4 hx4
  · exact h1

end Bits

/-! ### Counting -/

/-- **Abstract R64 counting.** Let `O'` be a finite set of characters such that for every
`l ∈ O'` and `a, a' ∈ ker l`, one of `a, a', a + a'` is killed by all of `O'`. Then the values
`(l · a)_{l ∈ O'}` take at most 4 values. -/
lemma card_range_dot_le_four (O' : Finset (Fin r → ZMod 2))
    (hC1 : ∀ l ∈ O', ∀ a a' : Fin r → ZMod 2, l ⬝ᵥ a = 0 → l ⬝ᵥ a' = 0 →
      (∀ m ∈ O', m ⬝ᵥ a = 0) ∨ (∀ m ∈ O', m ⬝ᵥ a' = 0) ∨ (∀ m ∈ O', m ⬝ᵥ (a + a') = 0)) :
    Nat.card (Set.range (fun (a : Fin r → ZMod 2) (l : O') => (l : Fin r → ZMod 2) ⬝ᵥ a)) ≤ 4 := by
  classical
  have hval : ∀ z : ZMod 2, z ≠ 0 → z = 1 := by decide
  let inAO : (Fin r → ZMod 2) → Prop := fun a => ∀ l ∈ O', l ⬝ᵥ a = 0
  let fO : (Fin r → ZMod 2) → (O' → ZMod 2) := fun a l => (l : Fin r → ZMod 2) ⬝ᵥ a
  show Nat.card (Set.range fO) ≤ 4
  have hfOadd : ∀ a b, fO (a + b) = fO a + fO b := by
    intro a b; funext l; simp only [fO, Pi.add_apply, dotProduct_add]
  have hfO0 : ∀ a, inAO a → fO a = fO 0 := by
    intro a ha; funext l; simp only [fO, dotProduct_zero]; exact ha l l.2
  have hfOinv : ∀ a b, inAO (a + b) → fO a = fO b := by
    intro a b hab
    funext l
    have h := hab l l.2
    rw [dotProduct_add] at h
    show (l : Fin r → ZMod 2) ⬝ᵥ a = (l : Fin r → ZMod 2) ⬝ᵥ b
    have key : ∀ u v : ZMod 2, u + v = 0 → u = v := by decide
    exact key _ _ h
  by_cases hO : O'.Nonempty
  · obtain ⟨l0, hl0⟩ := hO
    obtain ⟨a2, ha2⟩ : ∃ a2, ∀ a, l0 ⬝ᵥ a ≠ 0 → l0 ⬝ᵥ (a + a2) = 0 := by
      by_cases h : ∃ a2, l0 ⬝ᵥ a2 ≠ 0
      · obtain ⟨a2, h2⟩ := h
        refine ⟨a2, fun a ha => ?_⟩
        rw [dotProduct_add, hval _ ha, hval _ h2]; decide
      · push_neg at h
        exact ⟨0, fun a ha => absurd (h a) ha⟩
    obtain ⟨a1, ha1⟩ : ∃ a1, ∀ a, l0 ⬝ᵥ a = 0 → inAO a ∨ inAO (a + a1) := by
      by_cases h : ∃ a1, l0 ⬝ᵥ a1 = 0 ∧ ¬ inAO a1
      · obtain ⟨a1, h1, h1'⟩ := h
        refine ⟨a1, fun a ha => ?_⟩
        rcases hC1 l0 hl0 a a1 ha h1 with h | h | h
        · exact Or.inl h
        · exact absurd h h1'
        · exact Or.inr h
      · push_neg at h
        exact ⟨0, fun a ha => Or.inl (h a ha)⟩
    have case0 : ∀ a, l0 ⬝ᵥ a = 0 → fO a = fO 0 ∨ fO a = fO a1 := by
      intro a ha
      rcases ha1 a ha with h | h
      · exact Or.inl (hfO0 a h)
      · exact Or.inr (hfOinv a a1 h)
    let g : Fin 4 → (O' → ZMod 2) := ![fO 0, fO a1, fO a2, fO (a1 + a2)]
    have hsub : Set.range fO ⊆ Set.range g := by
      rintro _ ⟨a, rfl⟩
      by_cases ha : l0 ⬝ᵥ a = 0
      · rcases case0 a ha with h | h
        · exact ⟨0, h.symm⟩
        · exact ⟨1, h.symm⟩
      · rcases case0 (a + a2) (ha2 a ha) with h | h
        · refine ⟨2, ?_⟩
          show fO a2 = fO a
          have h' := hfOinv a a2 (by
            intro l hl
            have := congrFun h ⟨l, hl⟩
            simpa [fO] using this)
          exact h'.symm
        · refine ⟨3, ?_⟩
          show fO (a1 + a2) = fO a
          rw [hfOadd] at h ⊢
          funext l
          have hl := congrFun h l
          simp only [Pi.add_apply] at hl ⊢
          rw [← hl, add_assoc, CharTwo.add_self_eq_zero, add_zero]
    have h1 := Nat.card_mono (Set.finite_range g) hsub
    have h2 := Nat.card_le_card_of_surjective (Set.rangeFactorization g)
      Set.rangeFactorization_surjective
    rw [Nat.card_eq_fintype_card (α := Fin 4), Fintype.card_fin] at h2
    omega
  · rw [Finset.not_nonempty_iff_eq_empty] at hO
    have h := Nat.card_le_card_of_surjective (fun _ : Unit => (⟨fO 0, 0, rfl⟩ : Set.range fO))
      (by
        rintro ⟨_, a, rfl⟩
        refine ⟨(), Subtype.ext ?_⟩
        funext l
        exact (Finset.eq_empty_iff_forall_notMem.1 hO _ l.2).elim)
    rw [Nat.card_unique (α := Unit)] at h
    have h' : Nat.card (Set.range fO) ≤ 1 := h
    omega

/-- Counting with finitely many coordinate maps: if `S a` is determined by `(f i a)_i`, then
`|S(A)| ≤ ∏ᵢ |fᵢ(A)|`. -/
lemma card_range_le_prod {A ι X : Type*} [Finite A] [Fintype ι] {B : ι → Type*}
    (S : A → X) (f : ∀ i, A → B i) (h : ∀ a b, (∀ i, f i a = f i b) → S a = S b) :
    Nat.card (Set.range S) ≤ ∏ i, Nat.card (Set.range (f i)) := by
  classical
  let Φ : Set.range S → ∀ i, Set.range (f i) := fun X i =>
    ⟨f i (Classical.choose X.2), _, rfl⟩
  have hΦ : Function.Injective Φ := by
    rintro ⟨X, hX⟩ ⟨Y, hY⟩ hXY
    have := h _ _ (fun i => congrArg Subtype.val (congrFun hXY i))
    rw [Classical.choose_spec hX, Classical.choose_spec hY] at this
    exact Subtype.ext this
  haveI : ∀ i, Finite (Set.range (f i)) := fun i => Set.finite_range _
  have := Nat.card_le_card_of_injective Φ hΦ
  rwa [Nat.card_pi] at this

/-! ### The generalised line case -/

section Lagrangian

variable (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)

/-- **Generalised line case (image bound).** Let `U ⊆ F₂^c` satisfy `U^⊥ = U` (so `preLat U`
is 2-self-dual of index `2^{c/2}`), let `preLat U` be stable under every half-projector
`(1 + S_a)/2`, and let `y₀, …, y_{j−1}` be such that every `x ∈ preLat U` with
`⟨x, x⟩ ≢ 0 (mod 4)` satisfies `x + yᵢ ∈ M` for some `i`. Then
`|S(A)| ≤ 2^{c/8}` or `2 |S(A)| ≤ 2^{c/8 + 2j}`. -/
theorem card_range_le_of_lagrangian_classes (h8 : 8 ∣ c) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (U : Submodule (ZMod 2) (Fin c → ZMod 2)) (hUorth : (bform Γ).orthogonal U = U)
    (hstab : ∀ a, ∀ v, redHom Γ v ∈ U →
      ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p)
    {j : ℕ} (y : Fin j → Fin c → ℤ)
    (hcls : ∀ x, redHom Γ x ∈ U → ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x) →
      ∃ i, redHom Γ (x + y i) ∈ R39.toralSub L) :
    Nat.card (Set.range L.S) ≤ 2 ^ (c / 8) ∨
      2 * Nat.card (Set.range L.S) ≤ 2 ^ (c / 8 + 2 * j) := by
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
  -- the coordinate maps
  let fG : (Fin r → ZMod 2) → (∀ i : Fin j, (Og i → ZMod 2)) :=
    fun a i l => (l : Fin r → ZMod 2) ⬝ᵥ a
  have hcount := card_range_le_mul L.S fE fG (fun a b h1 h2 => hdet a b
    (fun l hl => congrFun h1 ⟨l, hl⟩)
    (fun l hl => by
      have hl' : l ∈ Og (cls l) := (hmemOg _ l).2 ⟨hl, rfl⟩
      have := congrFun (congrFun h2 (cls l)) ⟨l, hl'⟩
      exact this))
  have hfG : Nat.card (Set.range fG) ≤ 4 ^ j := by
    have h := card_range_le_prod fG
      (fun i (a : Fin r → ZMod 2) (l : Og i) => (l : Fin r → ZMod 2) ⬝ᵥ a)
      (fun a b hab => funext hab)
    calc Nat.card (Set.range fG) ≤ ∏ i : Fin j, Nat.card (Set.range
          (fun (a : Fin r → ZMod 2) (l : Og i) => (l : Fin r → ZMod 2) ⬝ᵥ a)) := h
      _ ≤ ∏ _i : Fin j, 4 := Finset.prod_le_prod' (fun i _ => hg4 i)
      _ = 4 ^ j := by rw [Finset.prod_const, Finset.card_univ, Fintype.card_fin]
  have hEc : E.card + 1 ≤ c / 8 := by omega
  calc 2 * Nat.card (Set.range L.S)
      ≤ 2 * (Nat.card (Set.range fE) * Nat.card (Set.range fG)) :=
        Nat.mul_le_mul_left _ hcount
    _ ≤ 2 * (2 ^ E.card * 4 ^ j) := Nat.mul_le_mul_left _ (Nat.mul_le_mul hfE hfG)
    _ = 2 ^ (E.card + 1 + 2 * j) := by
        rw [pow_add, pow_add, pow_mul]; norm_num; ring
    _ ≤ 2 ^ (c / 8 + 2 * j) := Nat.pow_le_pow_right (by norm_num) (by omega)

/-- **Generalised line case.** Under the hypotheses of `card_range_le_of_lagrangian_classes`,
if `|K| = 2^k` and `2 j ≤ δ + 1` with `δ = c/2 − k` the deficiency, then `8 r ≤ 5 c`. -/
theorem L_of_lagrangian_classes (h8 : 8 ∣ c) (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k)
    (U : Submodule (ZMod 2) (Fin c → ZMod 2)) (hUorth : (bform Γ).orthogonal U = U)
    (hstab : ∀ a, ∀ v, redHom Γ v ∈ U →
      ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p)
    {j : ℕ} (y : Fin j → Fin c → ℤ)
    (hcls : ∀ x, redHom Γ x ∈ U → ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x) →
      ∃ i, redHom Γ (x + y i) ∈ R39.toralSub L)
    (hj : 2 * j ≤ c / 2 - k + 1) : 8 * r ≤ 5 * c := by
  rcases card_range_le_of_lagrangian_classes Γ L F h8 hT U hUorth hstab y hcls with h | h
  · exact L_of_image_le_deficiency h8 Γ L F hT hk h (by omega)
  · rcases Nat.eq_zero_or_pos j with hj0 | hj0
    · subst hj0
      exact L_of_image_le_deficiency h8 Γ L F hT hk (e := c / 8)
        (by have : 2 ^ (c / 8 + 2 * 0) = 2 ^ (c / 8) := by simp
            omega) (by omega)
    · obtain ⟨e, he⟩ : ∃ e, c / 8 + 2 * j = e + 1 := ⟨c / 8 + 2 * j - 1, by omega⟩
      rw [he, pow_succ] at h
      exact L_of_image_le_deficiency h8 Γ L F hT hk (e := e) (by omega) (by omega)

/-- **Singular stable Lagrangians** (`j = 0`): if `U^⊥ = U`, `preLat U` is half-projector
stable and every vector of `preLat U` has norm divisible by 4, then `8 r ≤ 5 c` (any
deficiency). -/
theorem L_of_lagrangian_singular (h8 : 8 ∣ c) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (U : Submodule (ZMod 2) (Fin c → ZMod 2)) (hUorth : (bform Γ).orthogonal U = U)
    (hstab : ∀ a, ∀ v, redHom Γ v ∈ U →
      ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p)
    (hsing : ∀ x, redHom Γ x ∈ U → (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x)) : 8 * r ≤ 5 * c := by
  obtain ⟨k, -, hk⟩ := exists_card_toral_eq_two_pow L
  exact L_of_lagrangian_classes Γ L F h8 hT hk U hUorth hstab (j := 0) Fin.elim0
    (fun x hx h4 => absurd (hsing x hx) h4) (by omega)

/-- **Single odd class, any deficiency** (`j = 1`; generalises `L_of_defectOne_line`): if
`U^⊥ = U`, `preLat U` is half-projector stable and all vectors of `preLat U` with norm
`≢ 0 (mod 4)` are congruent to one `y` modulo `M`, then `8 r ≤ 5 c`. -/
theorem L_of_lagrangian_single_class (h8 : 8 ∣ c) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (U : Submodule (ZMod 2) (Fin c → ZMod 2)) (hUorth : (bform Γ).orthogonal U = U)
    (hstab : ∀ a, ∀ v, redHom Γ v ∈ U →
      ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p) (y : Fin c → ℤ)
    (hcls : ∀ x, redHom Γ x ∈ U → ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x) →
      redHom Γ (x + y) ∈ R39.toralSub L) : 8 * r ≤ 5 * c := by
  obtain ⟨k, -, hk⟩ := exists_card_toral_eq_two_pow L
  have hK := toral_kernel_card_sq_le Γ L F hT
  rw [hk, ← pow_mul] at hK
  have h2k := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 hK
  by_cases hmax : k * 2 = c
  · apply lattice_core_L_of_maximal_toral Γ L F hT
    rw [hk, ← pow_mul, hmax]
  exact L_of_lagrangian_classes Γ L F h8 hT hk U hUorth hstab (j := 1) (fun _ => y)
    (fun x hx h4 => ⟨0, hcls x hx h4⟩) (by omega)

end Lagrangian

end R65
end B905.LatticeL
