import B905L_U1
import B905L_R16_TraceExact

/-!
# Round 54 (part 2): the fixed-rank inequality (Route 2)

Notation: `|K| = 2^k` (toral kernel), `|E| = 2^e` (`E = S(A)`), `f = cdim S 0` the rank of the
`E`-fixed lattice `Λ^E` (the trivial character lattice).  Route 2 is the inequality

  `k + e ≤ f/2 + 5(c − f)/8`,  i.e.  `8(k + e) ≤ 4 f + 5 (c − f)`   (`FixedRankIneq`),

which is stronger than Statement L (`lattice_core_L_of_fixedRankIneq`).

* `glue_bound_fixed`: for a unimodular character decomposition (`charSum S = ⊤`),
  `|E|^8 · 2^f ≤ 2^c` — the nontrivial character lattices are even unimodular, hence of rank
  `≥ 8`, and only they separate the elements of `E`.
* `card_range_pow_mul_le_of_halfProj`: the same after an integral half-projector rescaling
  (K11's criterion, refined by the fixed rank).
* **`fixedRankIneq_of_maximal_toral`**: Route 2 holds when the toral kernel is maximal
  (`δ = c/2 − k = 0`).
* `fixedRankIneq_of_small`: Route 2 holds when `e ≤ δ`.
* Hence a counterexample to Route 2 needs `1 ≤ δ < e` (`fixedRankIneq_of_not`).
* `fixed_eq_zero_of_sum_trace`: if `∑_a tr S_a = 0` then `Λ^E = 0` (the Cartan part of the
  weight-one average is `2^r · rank Λ^E`).
* **`fixedRankIneq_E8`**: Route 2 holds for every type-zero lifted action on `E8` (from the exact
  weight-one traces `trc = −8`, `R16.trc_eq_E8`: at `r = 5` the weight-one average vanishes,
  so `Λ^E = 0`).
-/

open Matrix

namespace B905.LatticeL
namespace R54

open K11 U1

variable {c r : ℕ} (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ)

lemma charSign_zero_left (a : Fin r → ZMod 2) : charSign 0 a = 1 := by
  simp [charSign]

lemma finrank_charLattice (l : Fin r → ZMod 2) :
    Module.finrank ℤ (charLattice S l) = cdim S l := by
  rw [Module.finrank_eq_card_basis (cBasis S l).2, Fintype.card_fin]

open Classical in
/-- The isometry image is separated by the **nontrivial** nonzero character lattices. -/
lemma card_range_le_nontriv (hS0 : S 0 = 1) (hadd : ∀ a b, S (a + b) = S a * S b) :
    Nat.card (Set.range S) ≤
      2 ^ (Finset.univ.filter (fun l => l ≠ 0 ∧ charLattice S l ≠ ⊥)).card := by
  classical
  set X := Finset.univ.filter (fun l => l ≠ 0 ∧ charLattice S l ≠ ⊥) with hX
  let ψ : (Fin r → ZMod 2) → (X → ZMod 2) := fun a l => (l : Fin r → ZMod 2) ⬝ᵥ a
  have hfib : ∀ a b, ψ a = ψ b → S a = S b := by
    intro a b hab
    have h1 : S (a + b) = 1 := by
      apply S_eq_one_of_support S hS0 hadd
      intro l hl
      by_cases hl0 : l = 0
      · rw [hl0, zero_dotProduct]
      have hlX : l ∈ X := by rw [hX, Finset.mem_filter]; exact ⟨Finset.mem_univ _, hl0, hl⟩
      have := congrFun hab ⟨l, hlX⟩
      simp only [ψ] at this
      rw [dotProduct_add, this]
      have : ∀ u : ZMod 2, u + u = 0 := by decide
      exact this _
    have h2 : S b * S b = 1 := by rw [← hadd, add_self_fun, hS0]
    calc S a = S a * (S b * S b) := by rw [h2, Matrix.mul_one]
      _ = S (a + b) * S b := by rw [hadd, Matrix.mul_assoc]
      _ = S b := by rw [h1, Matrix.one_mul]
  have hinj : Function.Injective (fun M : Set.range S => ψ (Classical.choose M.2)) := by
    rintro ⟨M, hM⟩ ⟨N, hN⟩ h
    simp only at h
    have := hfib _ _ h
    rw [Classical.choose_spec hM, Classical.choose_spec hN] at this
    exact Subtype.ext this
  calc Nat.card (Set.range S) ≤ Nat.card (X → ZMod 2) := Nat.card_le_card_of_injective _ hinj
    _ = 2 ^ X.card := by
      rw [Nat.card_eq_fintype_card, Fintype.card_fun, ZMod.card, Fintype.card_coe]

variable (Γ : GramData c)

lemma sum_cdim (hiso : ∀ a, (S a)ᵀ * Γ.G * S a = Γ.G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) : ∑ l, cdim S l = c := by
  have := card_cIdx S Γ hiso hS0 hadd
  rw [Fintype.card_sigma] at this
  simpa using this

lemma cdim_zero_le (hiso : ∀ a, (S a)ᵀ * Γ.G * S a = Γ.G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) : cdim S 0 ≤ c := by
  calc cdim S 0 ≤ ∑ l, cdim S l :=
        Finset.single_le_sum (f := fun l => cdim S l) (fun _ _ => Nat.zero_le _)
          (Finset.mem_univ _)
    _ = c := sum_cdim S Γ hiso hS0 hadd

open Classical in
/-- Unimodular character decomposition: `8 · #{nontrivial nonzero pieces} + f ≤ c`. -/
lemma glue_count_fixed (hiso : ∀ a, (S a)ᵀ * Γ.G * S a = Γ.G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) (htop : charSum S = ⊤) :
    8 * (Finset.univ.filter (fun l => l ≠ 0 ∧ charLattice S l ≠ ⊥)).card + cdim S 0 ≤ c := by
  classical
  set X := Finset.univ.filter (fun l => l ≠ 0 ∧ charLattice S l ≠ ⊥) with hX
  have hprod := prod_det_cGram S Γ hiso hS0 hadd
  have hq : Nat.card ((Fin c → ℤ) ⧸ charSum S) = 1 := by
    rw [htop]; exact Nat.card_unique
  rw [hq] at hprod
  have hD1 : ∀ l, (cGram S Γ.G l).det = 1 := by
    intro l
    have hdvd : (cGram S Γ.G l).det ∣ ∏ l, (cGram S Γ.G l).det :=
      Finset.dvd_prod_of_mem _ (Finset.mem_univ l)
    rw [hprod] at hdvd
    norm_num at hdvd
    have hpos := cGram_det_pos S Γ l
    rcases Int.isUnit_iff.1 (isUnit_of_dvd_one hdvd) with h | h
    · exact h
    · omega
  have hrank : ∀ l ∈ X, 8 ≤ cdim S l := by
    intro l hl
    simp only [hX, Finset.mem_filter] at hl
    have hpos : 0 < cdim S l := by
      have := (charLattice_eq_bot_iff S l).not.1 hl.2.2
      omega
    exact even_unimodular_rank_ge_eight (cGram S Γ.G l) (cGram_symm S Γ l)
      (cGram_posDef S Γ l) (cGram_even S Γ l) (hD1 l) hpos
  have h0X : (0 : Fin r → ZMod 2) ∉ X := by
    simp [hX]
  calc 8 * X.card + cdim S 0 = ∑ _l ∈ X, 8 + cdim S 0 := by
        rw [Finset.sum_const, smul_eq_mul, mul_comm]
    _ ≤ ∑ l ∈ X, cdim S l + cdim S 0 := Nat.add_le_add_right (Finset.sum_le_sum hrank) _
    _ = ∑ l ∈ insert 0 X, cdim S l := by rw [Finset.sum_insert h0X, add_comm]
    _ ≤ ∑ l, cdim S l := Finset.sum_le_sum_of_subset (Finset.subset_univ _)
    _ = c := sum_cdim S Γ hiso hS0 hadd

/-- **Glue bound refined by the fixed rank** (unimodular character decomposition):
`|E|^8 · 2^f ≤ 2^c`. -/
theorem glue_bound_fixed (hiso : ∀ a, (S a)ᵀ * Γ.G * S a = Γ.G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) (htop : charSum S = ⊤) :
    Nat.card (Set.range S) ^ 8 * 2 ^ cdim S 0 ≤ 2 ^ c := by
  classical
  have h1 := card_range_le_nontriv S hS0 hadd
  have h2 := glue_count_fixed S Γ hiso hS0 hadd htop
  calc Nat.card (Set.range S) ^ 8 * 2 ^ cdim S 0
      ≤ (2 ^ (Finset.univ.filter (fun l => l ≠ 0 ∧ charLattice S l ≠ ⊥)).card) ^ 8 *
          2 ^ cdim S 0 := Nat.mul_le_mul_right _ (Nat.pow_le_pow_left h1 8)
    _ = 2 ^ (8 * (Finset.univ.filter (fun l => l ≠ 0 ∧ charLattice S l ≠ ⊥)).card +
          cdim S 0) := by rw [← pow_mul, ← pow_add, mul_comm]
    _ ≤ 2 ^ c := Nat.pow_le_pow_right (by norm_num) h2

omit Γ

/-- **Integral projector criterion refined by the fixed rank.** Hypotheses of K11's
`card_range_pow_le_of_halfProj`, plus `2ℤ^c ⊆ M`; conclusion `|E|^8 · 2^f ≤ 2^c`. -/
theorem card_range_pow_mul_le_of_halfProj (Γ : GramData c)
    (hiso : ∀ a, (S a)ᵀ * Γ.G * S a = Γ.G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) (M : Submodule ℤ (Fin c → ℤ))
    (hM2 : ∀ v ∈ M, ∀ w ∈ M, (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w))
    (hM4 : ∀ v ∈ M, (4 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ v))
    (hidx : Nat.card ((Fin c → ℤ) ⧸ M) ^ 2 = 2 ^ c)
    (hproj : ∀ a, ∀ v ∈ M, ∃ w ∈ M, v + S a *ᵥ v = (2 : ℤ) • w)
    (h2M : ∀ x : Fin c → ℤ, (2 : ℤ) • x ∈ M) :
    Nat.card (Set.range S) ^ 8 * 2 ^ cdim S 0 ≤ 2 ^ c := by
  classical
  have hcard0 : Nat.card ((Fin c → ℤ) ⧸ M) ≠ 0 := by
    intro h
    rw [h] at hidx
    exact absurd hidx.symm (by positivity)
  obtain ⟨bM⟩ := exists_basis_fin_of_finite_index M hcard0
  let W : Matrix (Fin c) (Fin c) ℤ := Matrix.of fun i j => (bM j : Fin c → ℤ) i
  have hWv : ∀ y, W *ᵥ y = ∑ j, y j • (bM j : Fin c → ℤ) := by
    intro y
    funext i
    simp [W, Matrix.mulVec, dotProduct, Finset.sum_apply, mul_comm]
  have hWmem : ∀ y, W *ᵥ y ∈ M := by
    intro y
    rw [hWv]
    exact Submodule.sum_mem _ (fun j _ => Submodule.smul_mem _ _ (bM j).2)
  have hWrepr : ∀ m (hm : m ∈ M), W *ᵥ (bM.repr ⟨m, hm⟩) = m := by
    intro m hm
    rw [hWv]
    have h2 := congrArg Subtype.val (bM.sum_repr ⟨m, hm⟩)
    rw [Submodule.coe_sum] at h2
    simpa using h2
  have hWinj : Function.Injective W.mulVec := by
    intro y z hyz
    have h : ∑ j, (y - z) j • bM j = 0 := by
      apply Subtype.ext
      rw [Submodule.coe_sum]
      simp only [Submodule.coe_smul, Submodule.coe_zero]
      rw [← hWv, Matrix.mulVec_sub, hyz, sub_self]
    have := Fintype.linearIndependent_iff.1 bM.linearIndependent (y - z) h
    funext j
    exact sub_eq_zero.1 (this j)
  have hdetW : W.det ^ 2 = 2 ^ c := by
    have hidx' := Submodule.natAbs_det_basis_change (Pi.basisFun ℤ (Fin c)) M bM
    have hQ : (Pi.basisFun ℤ (Fin c)).det ((↑) ∘ bM) = W.det := by
      rw [Module.Basis.det_apply]
      exact congrArg Matrix.det (by ext i j; simp [Module.Basis.toMatrix_apply, W])
    rw [hQ] at hidx'
    have h3 : ((W.det.natAbs : ℕ) : ℤ) ^ 2 = ((2 ^ c : ℕ) : ℤ) := by
      rw [hidx', ← Nat.cast_pow, hidx]
    rw [Int.natCast_natAbs, sq_abs] at h3
    rw [h3, Nat.cast_pow, Nat.cast_ofNat]
  have hdet0 : W.det ≠ 0 := by
    intro h
    rw [h] at hdetW
    exact absurd hdetW (by rw [zero_pow two_ne_zero]; exact (by positivity : (0 : ℤ) < 2 ^ c).ne)
  have cancel2 : ∀ X Y : Matrix (Fin c) (Fin c) ℤ, (2 : ℤ) • X = (2 : ℤ) • Y → X = Y :=
    fun X Y h => smul_right_injective _ (two_ne_zero) h
  -- the rescaled Gram matrix
  have hdiv : ∀ i j, (2 : ℤ) ∣ (Wᵀ * Γ.G * W) i j := by
    intro i j
    rw [entry_eq_bilin (Wᵀ * Γ.G * W), bilin_conj]
    exact hM2 _ (hWmem _) _ (hWmem _)
  let GN : Matrix (Fin c) (Fin c) ℤ := Matrix.of fun i j => (Wᵀ * Γ.G * W) i j / 2
  have hGN : (2 : ℤ) • GN = Wᵀ * Γ.G * W := by
    ext i j
    simp only [GN, Matrix.smul_apply, Matrix.of_apply, smul_eq_mul]
    exact Int.mul_ediv_cancel' (hdiv i j)
  have hGNsymm : GNᵀ = GN := by
    apply cancel2
    rw [← Matrix.transpose_smul, hGN, Matrix.transpose_mul, Matrix.transpose_mul,
      Matrix.transpose_transpose, Γ.symm, Matrix.mul_assoc]
  have hGNquad : ∀ x, 2 * (x ⬝ᵥ (GN *ᵥ x)) = (W *ᵥ x) ⬝ᵥ (Γ.G *ᵥ (W *ᵥ x)) := by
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
    omega
  have hGNeven : ∀ i, 2 ∣ GN i i := by
    intro i
    have h4 : (4 : ℤ) ∣ (Wᵀ * Γ.G * W) i i := by
      rw [entry_eq_bilin (Wᵀ * Γ.G * W), bilin_conj]
      exact hM4 _ (hWmem _)
    show (2 : ℤ) ∣ (Wᵀ * Γ.G * W) i i / 2
    omega
  have hGNdet : GN.det = 1 := by
    have h1 := congrArg Matrix.det hGN
    rw [Matrix.det_smul, Matrix.det_mul, Matrix.det_mul, Matrix.det_transpose, Γ.det_one,
      Fintype.card_fin, mul_one, ← sq, hdetW] at h1
    have h2 : (2 : ℤ) ^ c ≠ 0 := by positivity
    have := mul_left_cancel₀ h2 (h1.trans (mul_one _).symm)
    exact this
  let ΓN : GramData c := ⟨GN, hGNsymm, hGNpos, hGNeven, hGNdet⟩
  -- the conjugated action
  have hSmem : ∀ a, ∀ v ∈ M, S a *ᵥ v ∈ M := by
    intro a v hv
    obtain ⟨w, hw, hwe⟩ := hproj a v hv
    have : S a *ᵥ v = (2 : ℤ) • w - v := by rw [← hwe]; abel
    rw [this]
    exact M.sub_mem (M.smul_mem _ hw) hv
  let SN : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ := fun a =>
    Matrix.of fun i j => bM.repr ⟨S a *ᵥ (bM j : Fin c → ℤ), hSmem a _ (bM j).2⟩ i
  have hWSN : ∀ a, W * SN a = S a * W := by
    intro a
    ext i j
    have h := congrFun (hWrepr _ (hSmem a _ (bM j).2)) i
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
  have hSNiso : ∀ a, (SN a)ᵀ * ΓN.G * SN a = ΓN.G := by
    intro a
    show (SN a)ᵀ * GN * SN a = GN
    apply cancel2
    calc (2 : ℤ) • ((SN a)ᵀ * GN * SN a) = (SN a)ᵀ * ((2 : ℤ) • GN) * SN a := by
          rw [Matrix.mul_smul, Matrix.smul_mul]
      _ = (W * SN a)ᵀ * Γ.G * (W * SN a) := by
          rw [hGN, Matrix.transpose_mul]; simp only [Matrix.mul_assoc]
      _ = (S a * W)ᵀ * Γ.G * (S a * W) := by rw [hWSN]
      _ = Wᵀ * ((S a)ᵀ * Γ.G * S a) * W := by
          rw [Matrix.transpose_mul]; simp only [Matrix.mul_assoc]
      _ = (2 : ℤ) • GN := by rw [hiso, hGN]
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
    obtain ⟨m, hm, hme⟩ := charProj_mem_smul_of_halfProj S hS0 hadd M hproj l (W *ᵥ y)
      (hWmem y)
    refine ⟨bM.repr ⟨m, hm⟩, hWinj ?_⟩
    rw [Matrix.mulVec_smul, hWrepr, ← hme]
    unfold charProj
    rw [Matrix.mulVec_sum]
    refine Finset.sum_congr rfl (fun a _ => ?_)
    rw [Matrix.mulVec_smul, Matrix.mulVec_mulVec, hWSN, ← Matrix.mulVec_mulVec]
  have hfix := glue_bound_fixed SN ΓN hSNiso hSN0 hSNadd htop
  rw [← hrange] at hfix
  -- the fixed lattice of `S` embeds into that of `SN` via `x ↦ 2x` written in the basis of `M`
  have hcd : cdim S 0 ≤ cdim SN 0 := by
    let φ : charLattice S 0 →ₗ[ℤ] charLattice SN 0 :=
      { toFun := fun x => ⟨bM.repr ⟨(2 : ℤ) • (x : Fin c → ℤ), h2M x⟩, fun a => by
            apply hWinj
            rw [charSign_zero_left, one_smul, Matrix.mulVec_mulVec, hWSN, ← Matrix.mulVec_mulVec,
              hWrepr, Matrix.mulVec_smul, x.2 a, charSign_zero_left, one_smul]⟩
        map_add' := fun x y => by
          apply Subtype.ext
          apply hWinj
          simp only [Submodule.coe_add, Matrix.mulVec_add, hWrepr, smul_add]
        map_smul' := fun t x => by
          apply Subtype.ext
          apply hWinj
          simp only [Submodule.coe_smul, RingHom.id_apply, Matrix.mulVec_smul, hWrepr]
          rw [smul_comm] }
    have hφ : Function.Injective φ := by
      intro x y hxy
      have h1 := congrArg (fun z : charLattice SN 0 => W *ᵥ (z : Fin c → ℤ)) hxy
      simp only [φ, LinearMap.coe_mk, AddHom.coe_mk, hWrepr] at h1
      exact Subtype.ext (smul_right_injective _ two_ne_zero h1)
    have := LinearMap.finrank_le_finrank_of_injective hφ
    rwa [finrank_charLattice, finrank_charLattice] at this
  calc Nat.card (Set.range S) ^ 8 * 2 ^ cdim S 0 ≤ Nat.card (Set.range S) ^ 8 * 2 ^ cdim SN 0 :=
        Nat.mul_le_mul_left _ (Nat.pow_le_pow_right (by norm_num) hcd)
    _ ≤ 2 ^ c := hfix

/-! ### Route 2 -/

/-- **The fixed-rank inequality (Route 2)** for a lifted action: with `|K| = 2^k`, `|E| = 2^e`
and `f = rank Λ^E`, `8 (k + e) ≤ 4 f + 5 (c − f)`, i.e. `k + e ≤ f/2 + 5(c − f)/8`. -/
def FixedRankIneq (Γ : GramData c) (L : LiftedAction Γ.G r) : Prop :=
  ∀ k e : ℕ, Nat.card {a // L.S a = 1} = 2 ^ k → Nat.card (Set.range L.S) = 2 ^ e →
    8 * (k + e) ≤ 4 * cdim L.S 0 + 5 * (c - cdim L.S 0)

lemma eq_two_pow_of_dvd {n x : ℕ} (h : x ∣ 2 ^ n) : ∃ k, x = 2 ^ k := by
  obtain ⟨k, _, hk⟩ := (Nat.dvd_prime_pow Nat.prime_two).1 h
  exact ⟨k, hk⟩

/-- **Route 2 implies Statement L.** -/
theorem lattice_core_L_of_fixedRankIneq (Γ : GramData c) (L : LiftedAction Γ.G r)
    (h : FixedRankIneq Γ L) : 8 * r ≤ 5 * c := by
  have hr := card_eq_kernel_mul_image L
  obtain ⟨k, hk⟩ := eq_two_pow_of_dvd (Dvd.intro _ hr.symm)
  obtain ⟨e, he⟩ := eq_two_pow_of_dvd (Dvd.intro_left _ hr.symm)
  have hke : r = k + e := by
    rw [hk, he, ← pow_add] at hr
    exact Nat.pow_right_injective (le_refl 2) hr
  have := h k e hk he
  have hf := cdim_zero_le L.S Γ L.isometry L.S_zero L.S_add
  omega

/-- **Route 2 at maximal toral kernel** (`δ = 0`): `|E|^8 · 2^f ≤ 2^c`. -/
theorem card_range_pow_mul_le_of_maximal_toral (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (hK : Nat.card {a // L.S a = 1} ^ 2 = 2 ^ c) :
    Nat.card (Set.range L.S) ^ 8 * 2 ^ cdim L.S 0 ≤ 2 ^ c := by
  obtain ⟨k, hk⟩ := eq_two_pow_of_dvd (Dvd.intro _ ((sq _).symm.trans hK))
  have hc : c = 2 * k + 2 * 0 := by
    rw [hk, ← pow_mul] at hK
    have := Nat.pow_right_injective (le_refl 2) hK
    omega
  obtain ⟨hM2, hM4, h2M, hidx⟩ := toralLat_props Γ L F hT hk hc
  rw [mul_zero, add_zero] at hidx
  exact card_range_pow_mul_le_of_halfProj L.S Γ L.isometry L.S_zero L.S_add (toralLat Γ L)
    hM2 hM4 hidx (fun b => stab_eq_top_of_maximal Γ L F hT hK b) h2M

/-- **Route 2 holds when the toral kernel is maximal** (`2k = c`). -/
theorem fixedRankIneq_of_maximal_toral (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (hK : Nat.card {a // L.S a = 1} ^ 2 = 2 ^ c) : FixedRankIneq Γ L := by
  intro k e hk he
  have h := card_range_pow_mul_le_of_maximal_toral Γ L F hT hK
  rw [he, ← pow_mul, ← pow_add] at h
  have h1 := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 h
  rw [hk, ← pow_mul] at hK
  have h2 := Nat.pow_right_injective (le_refl 2) hK
  omega

/-- **Route 2 holds when `e ≤ δ`**, i.e. `2 (k + e) ≤ c`. -/
theorem fixedRankIneq_of_small (Γ : GramData c) (L : LiftedAction Γ.G r)
    (h : ∀ k e : ℕ, Nat.card {a // L.S a = 1} = 2 ^ k → Nat.card (Set.range L.S) = 2 ^ e →
      2 * (k + e) ≤ c) : FixedRankIneq Γ L := by
  intro k e hk he
  have := h k e hk he
  have hf := cdim_zero_le L.S Γ L.isometry L.S_zero L.S_add
  omega

/-- **Where a counterexample to Route 2 must live:** if Route 2 fails, then `1 ≤ δ < e`, i.e.
`2k < c < 2(k + e)`. -/
theorem fixedRankIneq_of_not (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (hfail : ¬ FixedRankIneq Γ L) :
    ∃ k e : ℕ, Nat.card {a // L.S a = 1} = 2 ^ k ∧ Nat.card (Set.range L.S) = 2 ^ e ∧
      2 * k < c ∧ c < 2 * (k + e) := by
  have hr := card_eq_kernel_mul_image L
  obtain ⟨k, hk⟩ := eq_two_pow_of_dvd (Dvd.intro _ hr.symm)
  obtain ⟨e, he⟩ := eq_two_pow_of_dvd (Dvd.intro_left _ hr.symm)
  refine ⟨k, e, hk, he, ?_, ?_⟩
  · rcases Nat.lt_or_ge (2 * k) c with h | h
    · exact h
    · exfalso
      apply hfail
      have hK := toral_kernel_card_sq_le Γ L F hT
      rw [hk, ← pow_mul] at hK
      have h2 := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 hK
      apply fixedRankIneq_of_maximal_toral Γ L F hT
      rw [hk, ← pow_mul]
      congr 1
      omega
  · by_contra h
    apply hfail
    apply fixedRankIneq_of_small Γ L
    intro k' e' hk' he'
    have h1 : k' = k := Nat.pow_right_injective (le_refl 2) (hk'.symm.trans hk)
    have h2 : e' = e := Nat.pow_right_injective (le_refl 2) (he'.symm.trans he)
    omega


/-! ### Route 2 on `E8`, via the weight-one average -/

open R9 R13 R16 in
/-- **The Cartan part of the weight-one average detects `Λ^E`:** if `∑_a tr S_a = 0`, every
vector fixed by all `S_a` is zero. -/
theorem fixed_eq_zero_of_sum_trace {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (h : ∑ a, (L.S a).trace = 0) (x : Fin c → ℤ) (hx : ∀ a, L.S a *ᵥ x = x) : x = 0 := by
  set Pm : Matrix (Fin c) (Fin c) ℤ := ∑ a, L.S a with hPm
  have hmul : ∀ b, Pm * L.S b = Pm := by
    intro b
    rw [hPm, Finset.sum_mul]
    simp only [← L.S_add]
    exact Equiv.sum_comp (Equiv.addRight b) L.S
  have hsq : Pm * Pm = (2 ^ r : ℤ) • Pm := by
    have e1 : Pm * Pm = ∑ b, Pm * L.S b := by
      rw [← Finset.mul_sum]
    rw [e1, Finset.sum_congr rfl (fun b _ => hmul b)]
    rw [Finset.sum_const, Finset.card_univ, Fintype.card_fun, ZMod.card, Fintype.card_fin,
      ← Nat.cast_smul_eq_nsmul ℤ]
    push_cast
    rfl
  set e : Matrix (Fin c) (Fin c) ℚ := ((1 : ℚ) / 2 ^ r) • qm Pm with he
  have hee : e * e = e := by
    rw [he, Matrix.smul_mul, Matrix.mul_smul, smul_smul, ← qm_mul, hsq]
    have : qm ((2 ^ r : ℤ) • Pm) = (2 ^ r : ℚ) • qm Pm := by
      ext i j
      simp only [qm, Matrix.map_apply, Matrix.smul_apply, smul_eq_mul]
      push_cast
      ring
    rw [this, smul_smul]
    congr 1
    field_simp
  have hrk := R9.rank_eq_trace_of_idem e hee
  have htr : e.trace = (1 / 2 ^ r : ℚ) * ((Pm.trace : ℤ) : ℚ) := by
    rw [he, Matrix.trace_smul, smul_eq_mul]
    congr 1
    simp [qm, Matrix.trace]
  have hPt : Pm.trace = 0 := by rw [hPm, Matrix.trace_sum]; exact h
  rw [htr, hPt] at hrk
  have hr0 : e.rank = 0 := by exact_mod_cast (by simpa using hrk : (e.rank : ℚ) = 0)
  have hev : ∀ v, e *ᵥ v = 0 := by
    intro v
    have h1 : Module.finrank ℚ (LinearMap.range e.mulVecLin) = 0 := hr0
    rw [Submodule.finrank_eq_zero] at h1
    have : e.mulVecLin v ∈ LinearMap.range e.mulVecLin := LinearMap.mem_range_self _ v
    rw [h1, Submodule.mem_bot] at this
    exact this
  have hPx : Pm *ᵥ x = (2 ^ r : ℤ) • x := by
    rw [hPm, Matrix.sum_mulVec]
    simp only [hx]
    rw [Finset.sum_const, Finset.card_univ, Fintype.card_fun, ZMod.card, Fintype.card_fin,
      ← Nat.cast_smul_eq_nsmul ℤ]
    push_cast
    rfl
  have hex : e *ᵥ (fun i => (x i : ℚ)) = fun i => (x i : ℚ) := by
    funext i
    have h2 := congrFun hPx i
    simp only [Matrix.mulVec, dotProduct, Pi.smul_apply, smul_eq_mul] at h2
    have h3 : (∑ j, ((Pm i j : ℤ) : ℚ) * (x j : ℚ)) = (2 ^ r : ℚ) * (x i : ℚ) := by
      exact_mod_cast h2
    simp only [he, Matrix.mulVec, dotProduct, Matrix.smul_apply, smul_eq_mul, qm,
      Matrix.map_apply]
    simp_rw [mul_assoc]
    rw [← Finset.mul_sum, h3]
    field_simp
  funext i
  have := congrFun (hex.symm.trans (hev _)) i
  simpa using this

open R13 R16 in
/-- **Route 2 holds on `E8`** for every type-zero lifted action. -/
theorem fixedRankIneq_E8 (L : LiftedAction E8Data.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) : FixedRankIneq E8Data L := by
  intro k e hk he
  have hr := card_eq_kernel_mul_image L
  have hke : r = k + e := by
    rw [hk, he, ← pow_add] at hr
    exact Nat.pow_right_injective (le_refl 2) hr
  have h5 := rank_le_five_E8 L F hT
  have hf := cdim_zero_le L.S E8Data L.isometry L.S_zero L.S_add
  rcases Nat.lt_or_ge r 5 with hlt | hge
  · omega
  · have hr5 : r = 5 := by omega
    -- the weight-one average vanishes
    have hsum : ∑ a, trc L rootE8 a = 0 := by
      rw [← Finset.add_sum_erase _ _ (Finset.mem_univ 0), trc_zero, rootE8_card]
      have : ∀ a ∈ (Finset.univ : Finset (Fin r → ZMod 2)).erase 0, trc L rootE8 a = -8 :=
        fun a ha => (trc_eq_E8 L F a (Finset.ne_of_mem_erase ha)).1
          (hT a (Finset.ne_of_mem_erase ha))
      rw [Finset.sum_congr rfl this, Finset.sum_const, Finset.card_erase_of_mem
        (Finset.mem_univ _), Finset.card_univ, card_elems, hr5]
      norm_num
    have hsplit : ∑ a, trc L rootE8 a = ∑ a, (L.S a).trace +
        ∑ x ∈ rootE8, ∑ a, (if L.S a *ᵥ x = x then sgnZ (phase L a x) else 0) := by
      unfold trc
      rw [Finset.sum_add_distrib, Finset.sum_comm]
    have h1 := sum_trace_nonneg L
    have h2 := Finset.sum_nonneg (fun x (_ : x ∈ rootE8) => sum_stab_nonneg E8Data L x)
    have htr0 : ∑ a, (L.S a).trace = 0 := by linarith
    have hbot : charLattice L.S 0 = ⊥ := by
      rw [eq_bot_iff]
      intro x hx
      rw [Submodule.mem_bot]
      exact fixed_eq_zero_of_sum_trace L htr0 x (fun a => by
        have := hx a
        rwa [charSign_zero_left, one_smul] at this)
    have hc0 := (charLattice_eq_bot_iff L.S 0).1 hbot
    omega

end R54
end B905.LatticeL
