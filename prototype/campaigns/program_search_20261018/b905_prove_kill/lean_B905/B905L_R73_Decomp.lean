import B905L_R64_OddDecomp
import B905L_R65_Lagrangian


/-!
# Round 73 (part 1): character decomposition at an arbitrary scale

R64's `halfProj_odd_decomp` treats a half-projector-stable sublattice `N ⊆ ℤ^c` with
`⟨N, N⟩ ⊆ 2ℤ` and `[ℤ^c : N]² = 2^c` (`N(1/2)` unimodular, "level 2"). R72 showed (`LG`) that
such an `N` need not exist once the eigen-sublattices glue with exponent `4`. Here the scale is
arbitrary:

* **`scaledProj_odd_decomp`**: if `⟨N, N⟩ ⊆ qℤ`, `[ℤ^c : N]² = q^c` (`N(1/q)` unimodular) and `N`
  is stable under every half-projector `(1 + S_a)/2`, then the characters with a nonzero piece
  split as `E ⊔ O`, the action is determined by the values of the characters in `E ∪ O`,
  `8 |E| ≤ c` (and `8 |E| + 8 ≤ c` if `O ≠ ∅`), and every `l ∈ O` has an eigenvector `x ∈ N` with
  `⟨x, x⟩ ≢ 0 (mod 2q)`. For `q = 2` this is R64's theorem; `q = 4` is the exponent-4 ("level 4")
  version: `N = 2X` for a unimodular lattice `X ⊇ M` that splits over the characters.
-/

open Matrix

namespace B905.LatticeL
namespace R73

open K11 R64 R65

variable {c r : ℕ}

/-- **Character decomposition of a half-projector-stable lattice at scale `q`.** Let `a ↦ S a`
be an isometric action of `F₂^r` on the even unimodular `(ℤ^c, G)`, `8 ∣ c`, and let `N ⊆ ℤ^c`
satisfy `⟨N, N⟩ ⊆ qℤ` and `[ℤ^c : N]² = q^c` (so `N(1/q)` is unimodular), and be stable under
every half-projector. Then there are disjoint sets `E` (even characters) and `O` (odd
characters) such that `S a` is determined by the values `l · a` for `l ∈ E ∪ O`, `8 |E| ≤ c`,
`8 |E| + 8 ≤ c` when `O ≠ ∅`, and every `l ∈ O` has an eigenvector `x ∈ N` with
`⟨x, x⟩ ≢ 0 (mod 2q)`. -/
theorem scaledProj_odd_decomp (Γ : GramData c) (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ)
    (hiso : ∀ a, (S a)ᵀ * Γ.G * S a = Γ.G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) (h8 : 8 ∣ c) (q : ℕ) (hq : q ≠ 0)
    (N : Submodule ℤ (Fin c → ℤ))
    (hNq : ∀ v ∈ N, ∀ w ∈ N, (q : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w))
    (hidx : Nat.card ((Fin c → ℤ) ⧸ N) ^ 2 = q ^ c)
    (hproj : ∀ a, ∀ v ∈ N, ∃ w ∈ N, v + S a *ᵥ v = (2 : ℤ) • w) :
    ∃ E O : Finset (Fin r → ZMod 2), Disjoint E O ∧
      (∀ a b, (∀ l ∈ E, l ⬝ᵥ a = l ⬝ᵥ b) → (∀ l ∈ O, l ⬝ᵥ a = l ⬝ᵥ b) → S a = S b) ∧
      8 * E.card ≤ c ∧ (O.Nonempty → 8 * E.card + 8 ≤ c) ∧
      ∀ l ∈ O, ∃ x ∈ N, (∀ a, S a *ᵥ x = charSign l a • x) ∧
        ¬ (2 * (q : ℤ)) ∣ x ⬝ᵥ (Γ.G *ᵥ x) := by
  classical
  have hcard0 : Nat.card ((Fin c → ℤ) ⧸ N) ≠ 0 := by
    intro h
    rw [h] at hidx
    exact absurd hidx.symm (by positivity)
  obtain ⟨bN⟩ := exists_basis_fin_of_finite_index N hcard0
  let W : Matrix (Fin c) (Fin c) ℤ := Matrix.of fun i j => (bN j : Fin c → ℤ) i
  have hWv : ∀ y, W *ᵥ y = ∑ j, y j • (bN j : Fin c → ℤ) := by
    intro y
    funext i
    simp [W, Matrix.mulVec, dotProduct, Finset.sum_apply, mul_comm]
  have hWmem : ∀ y, W *ᵥ y ∈ N := by
    intro y
    rw [hWv]
    exact Submodule.sum_mem _ (fun j _ => Submodule.smul_mem _ _ (bN j).2)
  have hWrepr : ∀ m (hm : m ∈ N), W *ᵥ (bN.repr ⟨m, hm⟩) = m := by
    intro m hm
    rw [hWv]
    have h2 := congrArg Subtype.val (bN.sum_repr ⟨m, hm⟩)
    rw [Submodule.coe_sum] at h2
    simpa using h2
  have hWinj : Function.Injective W.mulVec := by
    intro y z hyz
    have h : ∑ j, (y - z) j • bN j = 0 := by
      apply Subtype.ext
      rw [Submodule.coe_sum]
      simp only [Submodule.coe_smul, Submodule.coe_zero]
      rw [← hWv, Matrix.mulVec_sub, hyz, sub_self]
    have := Fintype.linearIndependent_iff.1 bN.linearIndependent (y - z) h
    funext j
    exact sub_eq_zero.1 (this j)
  have hq0 : (q : ℤ) ≠ 0 := by exact_mod_cast hq
  have hqpos : (0 : ℤ) < q := by positivity
  have hdetW : W.det ^ 2 = (q : ℤ) ^ c := by
    have hidx' := Submodule.natAbs_det_basis_change (Pi.basisFun ℤ (Fin c)) N bN
    have hQ : (Pi.basisFun ℤ (Fin c)).det ((↑) ∘ bN) = W.det := by
      rw [Module.Basis.det_apply]
      exact congrArg Matrix.det (by ext i j; simp [Module.Basis.toMatrix_apply, W])
    rw [hQ] at hidx'
    have h3 : ((W.det.natAbs : ℕ) : ℤ) ^ 2 = ((q ^ c : ℕ) : ℤ) := by
      rw [hidx', ← Nat.cast_pow, hidx]
    rw [Int.natCast_natAbs, sq_abs] at h3
    rw [h3, Nat.cast_pow]
  have hdet0 : W.det ≠ 0 := by
    intro h
    rw [h] at hdetW
    exact absurd hdetW (by rw [zero_pow two_ne_zero]; exact (pow_ne_zero c hq0).symm)
  have cancel2 : ∀ X Y : Matrix (Fin c) (Fin c) ℤ, (q : ℤ) • X = (q : ℤ) • Y → X = Y :=
    fun X Y h => smul_right_injective _ hq0 h
  -- the rescaled Gram matrix
  have hdiv : ∀ i j, (q : ℤ) ∣ (Wᵀ * Γ.G * W) i j := by
    intro i j
    rw [entry_eq_bilin (Wᵀ * Γ.G * W), bilin_conj]
    exact hNq _ (hWmem _) _ (hWmem _)
  let GN : Matrix (Fin c) (Fin c) ℤ := Matrix.of fun i j => (Wᵀ * Γ.G * W) i j / q
  have hGN : (q : ℤ) • GN = Wᵀ * Γ.G * W := by
    ext i j
    simp only [GN, Matrix.smul_apply, Matrix.of_apply, smul_eq_mul]
    exact Int.mul_ediv_cancel' (hdiv i j)
  have hGNsymm : GNᵀ = GN := by
    apply cancel2
    rw [← Matrix.transpose_smul, hGN, Matrix.transpose_mul, Matrix.transpose_mul,
      Matrix.transpose_transpose, Γ.symm, Matrix.mul_assoc]
  have hGNquad : ∀ x, (q : ℤ) * (x ⬝ᵥ (GN *ᵥ x)) = (W *ᵥ x) ⬝ᵥ (Γ.G *ᵥ (W *ᵥ x)) := by
    intro x
    rw [← bilin_conj, ← hGN, Matrix.smul_mulVec, dotProduct_smul, smul_eq_mul]
  have hGNpos : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (GN *ᵥ x) := by
    intro x hx
    have hWx : W *ᵥ x ≠ 0 := by
      intro h
      apply hx
      apply hWinj
      rw [h, Matrix.mulVec_zero]
    have := Γ.posDef _ hWx
    rw [← hGNquad] at this
    by_contra hneg
    push_neg at hneg
    nlinarith
  -- the conjugated action
  have hSmem : ∀ a, ∀ v ∈ N, S a *ᵥ v ∈ N := by
    intro a v hv
    obtain ⟨w, hw, hwe⟩ := hproj a v hv
    have : S a *ᵥ v = (2 : ℤ) • w - v := by rw [← hwe]; abel
    rw [this]
    exact N.sub_mem (N.smul_mem _ hw) hv
  let SN : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ := fun a =>
    Matrix.of fun i j => bN.repr ⟨S a *ᵥ (bN j : Fin c → ℤ), hSmem a _ (bN j).2⟩ i
  have hWSN : ∀ a, W * SN a = S a * W := by
    intro a
    ext i j
    have h := congrFun (hWrepr _ (hSmem a _ (bN j).2)) i
    exact h
  have hWcancel : ∀ X Y : Matrix (Fin c) (Fin c) ℤ, W * X = W * Y → X = Y := by
    intro X Y h
    ext i j
    have : W *ᵥ (fun k => X k j) = W *ᵥ (fun k => Y k j) := by
      funext i'
      exact congrFun (congrFun h i') j
    exact congrFun (hWinj this) i
  have hWcancelR : ∀ X Y : Matrix (Fin c) (Fin c) ℤ, X * W = Y * W → X = Y := by
    intro X Y h
    have h2 : X * W * W.adjugate = Y * W * W.adjugate := by rw [h]
    rw [Matrix.mul_assoc, Matrix.mul_assoc, Matrix.mul_adjugate, Matrix.mul_smul,
      Matrix.mul_smul, Matrix.mul_one, Matrix.mul_one] at h2
    exact smul_right_injective _ hdet0 h2
  have hSN0 : SN 0 = 1 := hWcancel _ _ (by rw [hWSN, hS0, Matrix.one_mul, Matrix.mul_one])
  have hSNadd : ∀ a b, SN (a + b) = SN a * SN b := by
    intro a b
    apply hWcancel
    rw [hWSN, hadd, Matrix.mul_assoc, ← hWSN, ← Matrix.mul_assoc, ← hWSN, Matrix.mul_assoc]
  have hSNiso : ∀ a, (SN a)ᵀ * GN * SN a = GN := by
    intro a
    apply cancel2
    calc (q : ℤ) • ((SN a)ᵀ * GN * SN a) = (SN a)ᵀ * ((q : ℤ) • GN) * SN a := by
          rw [Matrix.mul_smul, Matrix.smul_mul]
      _ = (W * SN a)ᵀ * Γ.G * (W * SN a) := by
          rw [hGN, Matrix.transpose_mul]; simp only [Matrix.mul_assoc]
      _ = (S a * W)ᵀ * Γ.G * (S a * W) := by rw [hWSN]
      _ = Wᵀ * ((S a)ᵀ * Γ.G * S a) * W := by
          rw [Matrix.transpose_mul]; simp only [Matrix.mul_assoc]
      _ = (q : ℤ) • GN := by rw [hiso, hGN]
  have hiff : ∀ a b, SN a = SN b ↔ S a = S b := by
    intro a b
    constructor
    · intro h
      apply hWcancelR
      rw [← hWSN, ← hWSN, h]
    · intro h
      apply hWcancel
      rw [hWSN, hWSN, h]
  have hrange : Nat.card (Set.range S) = Nat.card (Set.range SN) := by
    let f : Set.range S → Set.range SN := fun X => ⟨SN (Classical.choose X.2), _, rfl⟩
    refine Nat.card_congr (Equiv.ofBijective f ⟨?_, ?_⟩)
    · intro X Y hXY
      have h := congrArg Subtype.val hXY
      simp only [f] at h
      rw [hiff, Classical.choose_spec X.2, Classical.choose_spec Y.2] at h
      exact Subtype.ext h
    · rintro ⟨_, a, rfl⟩
      refine ⟨⟨S a, a, rfl⟩, Subtype.ext ?_⟩
      simp only [f]
      rw [hiff]
      exact Classical.choose_spec (⟨a, rfl⟩ : ∃ b, S b = S a)
  have htop : charSum SN = ⊤ := by
    rw [eq_top_iff]
    intro y _
    apply mem_charSum_of_proj SN hSN0 hSNadd (0 : Fin r → ZMod 2)
    intro l _
    obtain ⟨m, hm, hme⟩ := charProj_mem_smul_of_halfProj S hS0 hadd N hproj l (W *ᵥ y)
      (hWmem y)
    refine ⟨bN.repr ⟨m, hm⟩, hWinj ?_⟩
    rw [Matrix.mulVec_smul, hWrepr, ← hme]
    unfold charProj
    rw [Matrix.mulVec_sum]
    refine Finset.sum_congr rfl (fun a _ => ?_)
    rw [Matrix.mulVec_smul, Matrix.mulVec_mulVec, hWSN, ← Matrix.mulVec_mulVec]
  have hGNdet1 : GN.det = 1 := by
    have h1 := congrArg Matrix.det hGN
    rw [Matrix.det_smul, Matrix.det_mul, Matrix.det_mul, Matrix.det_transpose, Γ.det_one,
      Fintype.card_fin, mul_one, ← sq, hdetW] at h1
    have h2 : (q : ℤ) ^ c ≠ 0 := pow_ne_zero c hq0
    exact mul_left_cancel₀ h2 (h1.trans (mul_one _).symm)
  -- every character piece is unimodular
  have hdets : ∀ l, (cGram SN GN l).det = 1 := by
    have hprod := prod_det_cGram' SN GN hGNsymm hGNpos hGNdet1 hSNiso hSN0 hSNadd
    rw [htop] at hprod
    have h1 : Nat.card ((Fin c → ℤ) ⧸ (⊤ : Submodule ℤ (Fin c → ℤ))) = 1 := Nat.card_unique
    rw [h1] at hprod
    norm_num at hprod
    have hpos := fun l => cGram_det_pos' SN GN hGNsymm hGNpos l
    intro l
    rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ l)] at hprod
    have hrest : (1 : ℤ) ≤ ∏ m ∈ Finset.univ.erase l, (cGram SN GN m).det :=
      Finset.prod_induction _ (fun x : ℤ => 1 ≤ x) (fun a b ha hb => by nlinarith) le_rfl
        (fun m _ => by have := hpos m; omega)
    have hl := hpos l
    nlinarith
  -- even and odd characters
  let Ev : (Fin r → ZMod 2) → Prop := fun l => ∀ j, 2 ∣ cGram SN GN l j j
  set E := Finset.univ.filter (fun l => cdim SN l ≠ 0 ∧ Ev l) with hEdef
  set O := Finset.univ.filter (fun l => cdim SN l ≠ 0 ∧ ¬ Ev l) with hOdef
  have hsum : ∑ l, cdim SN l = c := by
    have := card_cIdx' SN GN hGNsymm hGNpos hSNiso hSN0 hSNadd
    rw [Fintype.card_sigma] at this
    simpa using this
  have hEr : ∀ l ∈ E, 8 ≤ cdim SN l ∧ 8 ∣ cdim SN l := by
    intro l hl
    simp only [hEdef, Finset.mem_filter, Finset.mem_univ, true_and] at hl
    exact ⟨even_unimodular_rank_ge_eight (cGram SN GN l) (cGram_symm' SN GN hGNsymm l)
      (cGram_posDef' SN GN hGNpos l) hl.2 (hdets l) (Nat.pos_of_ne_zero hl.1),
      eight_dvd_rank_of_even_unimodular (cGram SN GN l) (cGram_symm' SN GN hGNsymm l)
      (cGram_posDef' SN GN hGNpos l) hl.2 (hdets l)⟩
  have hE8 : 8 * E.card ≤ ∑ l ∈ E, cdim SN l := by
    rw [mul_comm, ← smul_eq_mul, ← Finset.sum_const]
    exact Finset.sum_le_sum (fun l hl => (hEr l hl).1)
  have hEle : ∑ l ∈ E, cdim SN l ≤ c :=
    le_trans (Finset.sum_le_sum_of_subset (Finset.subset_univ _)) hsum.le
  have hEdvd : 8 ∣ ∑ l ∈ E, cdim SN l := Finset.dvd_sum (fun l hl => (hEr l hl).2)
  refine ⟨E, O, ?_, ?_, le_trans hE8 hEle, ?_, ?_⟩
  · rw [Finset.disjoint_left]
    intro l h1 h2
    simp only [hEdef, hOdef, Finset.mem_filter, Finset.mem_univ, true_and] at h1 h2
    exact h2.2 h1.2
  · intro a b hE hO
    have hab : SN (a + b) = 1 := by
      apply S_eq_one_of_support SN hSN0 hSNadd
      intro l hl
      have hd : cdim SN l ≠ 0 := fun h => hl ((charLattice_eq_bot_iff SN l).2 h)
      have hlab : l ⬝ᵥ a = l ⬝ᵥ b := by
        by_cases hev : Ev l
        · exact hE l (by simp [hEdef, hd, hev])
        · exact hO l (by simp [hOdef, hd, hev])
      rw [dotProduct_add, hlab]
      exact CharTwo.add_self_eq_zero _
    have hS1 : S (a + b) = 1 := by
      apply hWcancelR
      rw [← hWSN, hab, Matrix.mul_one, Matrix.one_mul]
    have hbb : b + b = 0 := by funext i; exact CharTwo.add_self_eq_zero (b i)
    have h2 : S b * S b = 1 := by rw [← hadd, hbb, hS0]
    calc S a = S a * (S b * S b) := by rw [h2, Matrix.mul_one]
      _ = S (a + b) * S b := by rw [hadd, Matrix.mul_assoc]
      _ = S b := by rw [hS1, Matrix.one_mul]
  · rintro ⟨l0, hl0⟩
    have hl0' := hl0
    simp only [hOdef, Finset.mem_filter, Finset.mem_univ, true_and] at hl0'
    have hl0E : l0 ∉ E := by
      intro h
      simp only [hEdef, Finset.mem_filter, Finset.mem_univ, true_and] at h
      exact hl0'.2 h.2
    have h1 : cdim SN l0 + ∑ l ∈ E, cdim SN l ≤ c := by
      refine le_trans ?_ hsum.le
      rw [← Finset.add_sum_erase Finset.univ _ (Finset.mem_univ l0)]
      refine Nat.add_le_add_left (Finset.sum_le_sum_of_subset (fun l hl => ?_)) _
      rw [Finset.mem_erase]
      exact ⟨fun h => hl0E (h ▸ hl), Finset.mem_univ _⟩
    have h2 := Nat.pos_of_ne_zero hl0'.1
    obtain ⟨u, hu⟩ := hEdvd
    obtain ⟨v, hv⟩ := h8
    omega
  · intro l hl
    simp only [hOdef, Finset.mem_filter, Finset.mem_univ, true_and] at hl
    obtain ⟨j, hj⟩ : ∃ j, ¬ 2 ∣ cGram SN GN l j j := by
      by_contra h; push_neg at h; exact hl.2 h
    refine ⟨W *ᵥ cvec SN l j, hWmem _, fun a => ?_, ?_⟩
    · rw [Matrix.mulVec_mulVec, ← hWSN, ← Matrix.mulVec_mulVec, cvec_mem SN l j a,
        Matrix.mulVec_smul]
    · rw [← hGNquad]
      intro h4
      apply hj
      obtain ⟨t, ht⟩ := h4
      refine ⟨t, ?_⟩
      simp only [cGram, Matrix.of_apply]
      apply mul_left_cancel₀ hq0
      linarith



/-- **A scaled-unimodular lattice contains `q ℤ^c`.** If `N ⊆ ℤ^c` has `⟨N, N⟩ ⊆ qℤ` and
`[ℤ^c : N]² = q^c` (so `N(1/q)` is unimodular), then `q x ∈ N` for every `x ∈ ℤ^c`
(`N^# = q⁻¹ N ⊇ (ℤ^c)^# = ℤ^c`). -/
theorem smul_mem_of_scaled_unimodular (Γ : GramData c) (q : ℕ) (hq : q ≠ 0)
    (N : Submodule ℤ (Fin c → ℤ)) (hNq : ∀ v ∈ N, ∀ w ∈ N, (q : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w))
    (hidx : Nat.card ((Fin c → ℤ) ⧸ N) ^ 2 = q ^ c) (x : Fin c → ℤ) : (q : ℤ) • x ∈ N := by
  classical
  have hcard0 : Nat.card ((Fin c → ℤ) ⧸ N) ≠ 0 := by
    intro h
    rw [h] at hidx
    exact absurd hidx.symm (by positivity)
  obtain ⟨bN⟩ := exists_basis_fin_of_finite_index N hcard0
  let W : Matrix (Fin c) (Fin c) ℤ := Matrix.of fun i j => (bN j : Fin c → ℤ) i
  have hWv : ∀ y, W *ᵥ y = ∑ j, y j • (bN j : Fin c → ℤ) := by
    intro y
    funext i
    simp [W, Matrix.mulVec, dotProduct, Finset.sum_apply, mul_comm]
  have hWmem : ∀ y, W *ᵥ y ∈ N := by
    intro y
    rw [hWv]
    exact Submodule.sum_mem _ (fun j _ => Submodule.smul_mem _ _ (bN j).2)
  have hq0 : (q : ℤ) ≠ 0 := by exact_mod_cast hq
  have hdetW : W.det ^ 2 = (q : ℤ) ^ c := by
    have hidx' := Submodule.natAbs_det_basis_change (Pi.basisFun ℤ (Fin c)) N bN
    have hQ : (Pi.basisFun ℤ (Fin c)).det ((↑) ∘ bN) = W.det := by
      rw [Module.Basis.det_apply]
      exact congrArg Matrix.det (by ext i j; simp [Module.Basis.toMatrix_apply, W])
    rw [hQ] at hidx'
    have h3 : ((W.det.natAbs : ℕ) : ℤ) ^ 2 = ((q ^ c : ℕ) : ℤ) := by
      rw [hidx', ← Nat.cast_pow, hidx]
    rw [Int.natCast_natAbs, sq_abs] at h3
    rw [h3, Nat.cast_pow]
  have hdet0 : W.det ≠ 0 := by
    intro h
    rw [h] at hdetW
    exact absurd hdetW (by rw [zero_pow two_ne_zero]; exact (pow_ne_zero c hq0).symm)
  have hdiv : ∀ i j, (q : ℤ) ∣ (Wᵀ * Γ.G * W) i j := by
    intro i j
    rw [entry_eq_bilin (Wᵀ * Γ.G * W), bilin_conj]
    exact hNq _ (hWmem _) _ (hWmem _)
  let GN : Matrix (Fin c) (Fin c) ℤ := Matrix.of fun i j => (Wᵀ * Γ.G * W) i j / q
  have hGN : (q : ℤ) • GN = Wᵀ * Γ.G * W := by
    ext i j
    simp only [GN, Matrix.smul_apply, Matrix.of_apply, smul_eq_mul]
    exact Int.mul_ediv_cancel' (hdiv i j)
  have hGNdet1 : GN.det = 1 := by
    have h1 := congrArg Matrix.det hGN
    rw [Matrix.det_smul, Matrix.det_mul, Matrix.det_mul, Matrix.det_transpose, Γ.det_one,
      Fintype.card_fin, mul_one, ← sq, hdetW] at h1
    have h2 : (q : ℤ) ^ c ≠ 0 := pow_ne_zero c hq0
    exact mul_left_cancel₀ h2 (h1.trans (mul_one _).symm)
  have hWcancelR : ∀ X Y : Matrix (Fin c) (Fin c) ℤ, X * W = Y * W → X = Y := by
    intro X Y h
    have h2 : X * W * W.adjugate = Y * W * W.adjugate := by rw [h]
    rw [Matrix.mul_assoc, Matrix.mul_assoc, Matrix.mul_adjugate, Matrix.mul_smul,
      Matrix.mul_smul, Matrix.mul_one, Matrix.mul_one] at h2
    exact smul_right_injective _ hdet0 h2
  have hadjGN : GN.adjugate * GN = 1 := by
    rw [Matrix.adjugate_mul, hGNdet1, one_smul]
  have hZ : W * GN.adjugate * Wᵀ * Γ.G = (q : ℤ) • (1 : Matrix (Fin c) (Fin c) ℤ) := by
    apply hWcancelR
    calc W * GN.adjugate * Wᵀ * Γ.G * W = W * GN.adjugate * (Wᵀ * Γ.G * W) := by
          simp only [Matrix.mul_assoc]
      _ = W * GN.adjugate * ((q : ℤ) • GN) := by rw [hGN]
      _ = (q : ℤ) • (W * (GN.adjugate * GN)) := by
          rw [Matrix.mul_smul, Matrix.mul_assoc]
      _ = (q : ℤ) • (1 : Matrix (Fin c) (Fin c) ℤ) * W := by
          rw [hadjGN, Matrix.mul_one, Matrix.smul_mul, Matrix.one_mul]
  have hx : (q : ℤ) • x = W *ᵥ (GN.adjugate *ᵥ (Wᵀ *ᵥ (Γ.G *ᵥ x))) := by
    rw [Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, hZ,
      Matrix.smul_mulVec, Matrix.one_mulVec]
  rw [hx]
  exact hWmem _

/-- The values of a finite set of characters take at most `2^{|E|}` values. -/
lemma card_range_dot_le_pow (E : Finset (Fin r → ZMod 2)) :
    Nat.card (Set.range (fun (a : Fin r → ZMod 2) (l : E) => (l : Fin r → ZMod 2) ⬝ᵥ a)) ≤
      2 ^ E.card := by
  classical
  have := Nat.card_le_card_of_injective (fun x : Set.range (fun (a : Fin r → ZMod 2) (l : E) =>
    (l : Fin r → ZMod 2) ⬝ᵥ a) => x.1) Subtype.val_injective
  rwa [Nat.card_eq_fintype_card (α := E → ZMod 2), Fintype.card_fun, ZMod.card,
    Fintype.card_coe] at this

/-- **Statement L from a scale-`q` split lattice and an odd-span bound.** Let `L` be type zero
with `|K| = 2^k`, and let `N` be a half-projector-stable lattice with `N(1/q)` unimodular
(`⟨N, N⟩ ⊆ qℤ`, `[ℤ^c : N]² = q^c`). Suppose every set `O` of characters each of which has an
eigenvector `x ∈ N` with `⟨x, x⟩ ≢ 0 (mod 2q)` takes at most `2^{δ+1}` values, `δ = c/2 − k`
("odd span `≤ δ + 1`"). Then `8 r ≤ 5 c`. For `q = 2` this is the shape of R71's δ = 2 assembly;
`q = 4` is the exponent-4 version. -/
theorem L_of_scaled_split (h8 : 8 ∣ c) (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (q : ℕ) (hq : q ≠ 0)
    (N : Submodule ℤ (Fin c → ℤ)) (hNq : ∀ v ∈ N, ∀ w ∈ N, (q : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w))
    (hidx : Nat.card ((Fin c → ℤ) ⧸ N) ^ 2 = q ^ c)
    (hproj : ∀ a, ∀ v ∈ N, ∃ w ∈ N, v + L.S a *ᵥ v = (2 : ℤ) • w)
    (hodd : ∀ O : Finset (Fin r → ZMod 2), (∀ l ∈ O, ∃ x ∈ N,
        (∀ a, L.S a *ᵥ x = charSign l a • x) ∧ ¬ (2 * (q : ℤ)) ∣ x ⬝ᵥ (Γ.G *ᵥ x)) →
      Nat.card (Set.range (fun (a : Fin r → ZMod 2) (l : O) => (l : Fin r → ZMod 2) ⬝ᵥ a)) ≤
        2 ^ (c / 2 - k + 1)) :
    8 * r ≤ 5 * c := by
  classical
  obtain ⟨E, O, -, hdet, hE8, hO8, hOx⟩ := scaledProj_odd_decomp Γ L.S L.isometry L.S_zero
    L.S_add h8 q hq N hNq hidx hproj
  let fE : (Fin r → ZMod 2) → (E → ZMod 2) := fun a l => (l : Fin r → ZMod 2) ⬝ᵥ a
  let fO : (Fin r → ZMod 2) → (O → ZMod 2) := fun a l => (l : Fin r → ZMod 2) ⬝ᵥ a
  have hcount := card_range_le_mul L.S fE fO (fun a b h1 h2 => hdet a b
    (fun l hl => congrFun h1 ⟨l, hl⟩) (fun l hl => congrFun h2 ⟨l, hl⟩))
  have hfE : Nat.card (Set.range fE) ≤ 2 ^ E.card := card_range_dot_le_pow E
  by_cases hO : O.Nonempty
  · have hfO : Nat.card (Set.range fO) ≤ 2 ^ (c / 2 - k + 1) := hodd O hOx
    have hEc : E.card + 1 ≤ c / 8 := by have := hO8 hO; omega
    apply L_of_image_le_deficiency h8 Γ L F hT hk (e := c / 8 + (c / 2 - k)) _ le_rfl
    calc Nat.card (Set.range L.S) ≤ Nat.card (Set.range fE) * Nat.card (Set.range fO) := hcount
      _ ≤ 2 ^ E.card * 2 ^ (c / 2 - k + 1) := Nat.mul_le_mul hfE hfO
      _ = 2 ^ (E.card + 1 + (c / 2 - k)) := by rw [← pow_add]; congr 1; omega
      _ ≤ 2 ^ (c / 8 + (c / 2 - k)) := Nat.pow_le_pow_right (by norm_num) (by omega)
  · rw [Finset.not_nonempty_iff_eq_empty] at hO
    have hfO : Nat.card (Set.range fO) ≤ 1 := by
      have h0 : O.card = 0 := by rw [hO]; rfl
      exact (card_range_dot_le_pow (r := r) O).trans (by rw [h0, pow_zero])
    have hEc : E.card ≤ c / 8 := by omega
    apply L_of_image_le_deficiency h8 Γ L F hT hk (e := c / 8) _ (by omega)
    calc Nat.card (Set.range L.S) ≤ Nat.card (Set.range fE) * Nat.card (Set.range fO) := hcount
      _ ≤ 2 ^ E.card * 1 := Nat.mul_le_mul hfE hfO
      _ ≤ 2 ^ (c / 8) := by rw [mul_one]; exact Nat.pow_le_pow_right (by norm_num) hEc

end R73
end B905.LatticeL
