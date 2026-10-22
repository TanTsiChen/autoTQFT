import B905L_R51_H14Data

/-!
# Round 51: the hypothesis `E0` is not independent of the length

`E0` (Round 50) asks that every type-zero configuration in `RemainingClass2` whose atom indicators
are linearly dependent has `e' ≤ 0`; `diag_bound_32_of_dep_nonpos` derives the diagonal bound
`r ≤ 20` at length 32 from it.

This file constructs, at length 56, a type-zero configuration `X56` in `RemainingClass2` with
linearly dependent atom indicators and `e' = 1` (`E0_fails_at_length_56`). So no proof of `E0` can
work uniformly in the length; any proof of `E0` (or of Claim U*) at length 32 must use the length.
The configuration still satisfies Claim U* (`8 e' = 8 ≤ 56`), so it is not a counterexample to
the diagonal bound.

Construction. `C` is a Hermitian self-dual `F₄`-linear code of length 14 (found by a random
search, `scripts/R51/herm5.py`). `X56` is its `F₂`-span inside `V4^56`, every coordinate of `C`
repeated 4 times (the 14 blocks of 4 coordinates are the atoms). `A₀` is the space of
block-constant vectors and `μ = 0`. Every fact that depends on the specific code is a finite
table checked by `decide +kernel` (generator matrix, independence certificates as explicit
inverse matrices, witnesses); the rest is proved structurally:

* `F₄`-linearity gives critical* (`criticalS_of_Tall_closed`);
* Hermitian self-orthogonality (a quadratic-form identity on the generators) gives an even
  number of non-zero blocks for every element, which gives type zero;
* the dimensions `dim X = 14`, `dim Dsp X = 13`, `dim Dsp (Ker X p) = 12`,
  `dim Dsp (Ker X p ⊓ Ker X q) ≥ 11` come from explicit independent supports and from an upper
  bound by the even block vectors.
-/

open Module Finset
open B905.R40 B905.R43 B905.R44 B905.R45 B905.R47 B905.R48 B905.R49 B905.R50 B905.R51

namespace B905.R51.H14

/-! ## A lower bound for dimensions from an invertible pivot matrix -/

/-- If `r` vectors of `S` have an invertible matrix of values under `r` linear functionals, then
`r ≤ dim S`. -/
lemma le_finrank_of_pivots {M : Type*} [AddCommGroup M] [Module (ZMod 2) M]
    [FiniteDimensional (ZMod 2) M] {S : Submodule (ZMod 2) M} {r : ℕ} (v : Fin r → M)
    (hv : ∀ t, v t ∈ S) (ℓ : Fin r → M →ₗ[ZMod 2] ZMod 2) (N : Fin r → Fin r → ZMod 2)
    (hN : ∀ t u, ∑ k, ℓ k (v t) * N k u = if t = u then 1 else 0) :
    r ≤ finrank (ZMod 2) S := by
  have hli : LinearIndependent (ZMod 2) v := by
    rw [Fintype.linearIndependent_iff]
    intro g hg u
    have h1 : ∀ k, ∑ t, g t * ℓ k (v t) = 0 := by
      intro k
      have := congrArg (ℓ k) hg
      simpa [map_sum, map_smul, smul_eq_mul] using this
    calc g u = ∑ t, g t * (if t = u then 1 else 0) := by simp
      _ = ∑ t, g t * ∑ k, ℓ k (v t) * N k u := by simp_rw [hN]
      _ = ∑ k, (∑ t, g t * ℓ k (v t)) * N k u := by
          simp_rw [Finset.mul_sum, Finset.sum_mul]
          rw [Finset.sum_comm]
          simp_rw [mul_assoc]
      _ = 0 := by simp [h1]
  have h1 := finrank_span_eq_card hli
  have h2 : Submodule.span (ZMod 2) (Set.range v) ≤ S := by
    rw [Submodule.span_le]
    rintro _ ⟨t, rfl⟩
    exact hv t
  have h3 := Submodule.finrank_mono h2
  rw [h1, Fintype.card_fin] at h3
  exact h3

/-! ## `F₄`-linearity and critical* -/

lemma Tall_gen (t : Fin 14) : Tall (gen t) = emb (bitc (tallC t)) := by
  funext i
  rw [Tall_apply, TqL_apply, emb_apply]
  exact table_tall t (blk i)

lemma X56_Tall : ∀ x ∈ X56, Tall x ∈ X56 := by
  have : X56 ≤ X56.comap Tall := by
    unfold X56
    rw [Submodule.span_le]
    rintro _ ⟨t, rfl⟩
    show Tall (gen t) ∈ Submodule.span (ZMod 2) (Set.range gen)
    rw [Tall_gen]
    exact emb_mem _
  exact fun x hx => this hx

theorem criticalS_X56 : CriticalS X56 := criticalS_of_Tall_closed X56_Tall

/-! ## Every support meets an even number of blocks -/

/-- Number of non-zero blocks, mod 2. -/
def Qb (x : Fin 56 → V4) : ZMod 2 := ∑ b, qv (x (rep b))

/-- Its polar form. -/
def Bb (x y : Fin 56 → V4) : ZMod 2 := ∑ b, dt (x (rep b)) (y (rep b))

lemma dt_smul_left' (c : ZMod 2) (u v : V4) : dt (c • u) v = c * dt u v := by
  revert c u v; decide

lemma dt_zero_right' (u : V4) : dt u 0 = 0 := by revert u; decide

lemma Qb_add (x y : Fin 56 → V4) : Qb (x + y) = Qb x + Qb y + Bb x y := by
  simp only [Qb, Bb, Pi.add_apply, qv_add, Finset.sum_add_distrib]

lemma Bb_gen_right {x : Fin 56 → V4} (hx : x ∈ X56) (u : Fin 14) : Bb x (gen u) = 0 := by
  induction hx using Submodule.span_induction with
  | mem y hy =>
    obtain ⟨t, rfl⟩ := hy
    simpa [Bb, gen, blk_rep] using table_B t u
  | zero => simp [Bb, dt_zero_left]
  | add y z _ _ h1 h2 =>
    simp only [Bb, Pi.add_apply, dt_add_left, Finset.sum_add_distrib] at h1 h2 ⊢
    rw [h1, h2, add_zero]
  | smul c y _ h =>
    simp only [Bb, Pi.smul_apply, dt_smul_left', ← Finset.mul_sum] at h ⊢
    rw [h, mul_zero]

lemma Bb_X56 {x y : Fin 56 → V4} (hx : x ∈ X56) (hy : y ∈ X56) : Bb x y = 0 := by
  induction hy using Submodule.span_induction with
  | mem z hz =>
    obtain ⟨u, rfl⟩ := hz
    exact Bb_gen_right hx u
  | zero => simp [Bb, dt_zero_right']
  | add y z _ _ h1 h2 =>
    simp only [Bb, Pi.add_apply, dt_add_right, Finset.sum_add_distrib] at h1 h2 ⊢
    rw [h1, h2, add_zero]
  | smul c y _ h =>
    simp only [Bb, Pi.smul_apply] at h ⊢
    simp_rw [dt_comm (x _) (c • y _), dt_smul_left', dt_comm (y _) (x _)]
    rw [← Finset.mul_sum, h, mul_zero]

lemma Qb_X56 {x : Fin 56 → V4} (hx : x ∈ X56) : Qb x = 0 := by
  induction hx using Submodule.span_induction with
  | mem y hy =>
    obtain ⟨t, rfl⟩ := hy
    simpa [Qb, gen, blk_rep] using table_Q t
  | zero => simp [Qb, qv_zero]
  | add y z hy hz h1 h2 => rw [Qb_add, h1, h2, Bb_X56 hy hz]; simp
  | smul c y _ h =>
    rcases zmod2_cases c with rfl | rfl
    · simp [Qb, qv_zero]
    · rw [one_smul]; exact h

/-! ## Sums over block-constant functions -/

lemma blk_finProdFinEquiv (a : Fin 14) (b : Fin 4) : blk (finProdFinEquiv (a, b)) = a := by
  ext
  show (b.val + 4 * a.val) / 4 = a.val
  omega

lemma sum_blockConst {M : Type*} [AddCommMonoid M] (f : Fin 56 → M)
    (hf : ∀ i, f i = f (rep (blk i))) : ∑ i, f i = ∑ b, 4 • f (rep b) := by
  rw [← Fintype.sum_equiv (finProdFinEquiv : Fin 14 × Fin 4 ≃ Fin 56)
    (fun p => f (finProdFinEquiv p)) f (fun _ => rfl), Fintype.sum_prod_type]
  apply Finset.sum_congr rfl
  intro a _
  have : ∀ b : Fin 4, f (finProdFinEquiv (a, b)) = f (rep a) := by
    intro b; rw [hf, blk_finProdFinEquiv]
  simp_rw [this]
  simp

lemma wt_blockConst (d : Fin 56 → ZMod 2) (hd : ∀ i, d i = d (rep (blk i))) :
    wt d = 4 * (univ.filter fun b : Fin 14 => d (rep b) ≠ 0).card := by
  unfold wt
  rw [Finset.card_filter, Finset.card_filter,
    sum_blockConst (fun i => if d i ≠ 0 then 1 else 0) (fun i => by simp only [← hd i]),
    Finset.mul_sum]
  simp

lemma qv_eq_ite (u : V4) : qv u = ((if u ≠ 0 then 1 else 0 : ℕ) : ZMod 2) := by
  revert u; decide

lemma cast_card_eq_Qb (x : Fin 56 → V4) :
    (((univ.filter fun b : Fin 14 => sv x (rep b) ≠ 0).card : ℕ) : ZMod 2) = Qb x := by
  rw [Finset.card_filter, Nat.cast_sum]
  unfold Qb
  apply Finset.sum_congr rfl
  intro b _
  rw [qv_eq_ite]
  simp only [ne_eq, sv_apply_eq_zero_iff]

/-! ## Type zero -/

/-- The central part: block-constant vectors. -/
def A56 : Submodule (ZMod 2) (Fin 56 → ZMod 2) where
  carrier := {a | ∀ i, a i = a (rep (blk i))}
  add_mem' := by
    intro a b ha hb i
    show a i + b i = a (rep (blk i)) + b (rep (blk i))
    rw [← ha i, ← hb i]
  zero_mem' := fun _ => rfl
  smul_mem' := by
    intro c a ha i
    show c • a i = c • a (rep (blk i))
    rw [← ha i]

lemma four_smul_zmod2 (z : ZMod 2) : (4 : ℕ) • z = 0 := by revert z; decide

theorem TZ_X56 : TZ A56 X56 := by
  refine ⟨?_, 0, ?_, ?_⟩
  · intro x hx
    rw [wt_blockConst (sv x) (sv_blockConst hx)]
    exact dvd_mul_right 4 _
  · intro x hx y hy i
    simp only [Pi.sub_apply, Pi.zero_apply, betV]
    rw [blockConst hx i, blockConst hy i]
  · intro x hx a ha
    simp only [Pi.zero_apply, zero_add]
    unfold typN
    have hsum : ∑ i, (1 + sv x i) * a i = 0 := by
      rw [sum_blockConst _ (fun i => by rw [sv_blockConst hx i, ha i])]
      exact Finset.sum_eq_zero fun b _ => four_smul_zmod2 _
    rw [hsum, add_zero, wt_blockConst (sv x) (sv_blockConst hx)]
    rw [Nat.mul_div_cancel_left _ (by norm_num : 0 < 4), cast_card_eq_Qb, Qb_X56 hx]

/-! ## Dimensions -/

theorem finrank_X56 : finrank (ZMod 2) X56 = 14 := by
  apply le_antisymm
  · have := finrank_range_le_card (R := ZMod 2) gen
    simp only [Set.finrank, Fintype.card_fin] at this
    exact this
  · let ℓ : Fin 14 → (Fin 56 → V4) →ₗ[ZMod 2] ZMod 2 := fun k =>
      (if gPivE k then LinearMap.snd (ZMod 2) (ZMod 2) (ZMod 2)
        else LinearMap.fst (ZMod 2) (ZMod 2) (ZMod 2)).comp
        (LinearMap.proj (R := ZMod 2) (φ := fun _ : Fin 56 => V4) (rep (gPivB k)))
    refine le_finrank_of_pivots gen (fun t => Submodule.subset_span ⟨t, rfl⟩) ℓ gInv ?_
    intro t u
    have : ∀ k, ℓ k (gen t) = gval t k := by
      intro k
      by_cases h : gPivE k <;> simp [ℓ, gval, gen, blk_rep, h]
    simp_rw [this]
    exact table_gen t u

/-- The block embedding `F₂^14 → F₂^56`. -/
def blkL : (Fin 14 → ZMod 2) →ₗ[ZMod 2] (Fin 56 → ZMod 2) where
  toFun e := fun i => e (blk i)
  map_add' _ _ := rfl
  map_smul' _ _ := rfl

/-- The sum of the block values. -/
def sumL : (Fin 14 → ZMod 2) →ₗ[ZMod 2] ZMod 2 where
  toFun e := ∑ b, e b
  map_add' _ _ := by simp [Finset.sum_add_distrib]
  map_smul' _ _ := by simp [Finset.mul_sum]

lemma finrank_ker_sumL : finrank (ZMod 2) (LinearMap.ker sumL) = 13 := by
  have h := LinearMap.finrank_range_add_finrank_ker sumL
  have hr : LinearMap.range sumL = ⊤ := by
    rw [LinearMap.range_eq_top]
    intro c
    refine ⟨Pi.single 0 c, ?_⟩
    simp [sumL]
  rw [hr, finrank_top, Module.finrank_self, Module.finrank_fintype_fun_eq_card,
    Fintype.card_fin] at h
  omega

lemma Dsp_X56_le : finrank (ZMod 2) (Dsp X56) ≤ 13 := by
  have hle : Dsp X56 ≤ (LinearMap.ker sumL).map blkL := by
    unfold Dsp
    rw [Submodule.span_le]
    rintro _ ⟨x, hx, rfl⟩
    refine ⟨fun b => sv x (rep b), ?_, ?_⟩
    · rw [SetLike.mem_coe, LinearMap.mem_ker]
      show ∑ b, sv x (rep b) = 0
      exact Qb_X56 hx
    · funext i
      exact (sv_blockConst hx i).symm
  have h1 := Submodule.finrank_mono hle
  have h2 := Submodule.finrank_map_le blkL (LinearMap.ker sumL)
  rw [finrank_ker_sumL] at h2
  omega

lemma proj_sv_emb (c : Fin 14 → ZMod 2) (b : Fin 14) :
    LinearMap.proj (R := ZMod 2) (φ := fun _ : Fin 56 => ZMod 2) (rep b) (sv (emb c)) =
      qv (embB c b) := by
  simp [sv, emb_apply, blk_rep]

theorem finrank_Dsp_X56 : finrank (ZMod 2) (Dsp X56) = 13 := by
  apply le_antisymm Dsp_X56_le
  refine le_finrank_of_pivots (fun t => sv (emb (bitc (xC t))))
    (fun t => sv_mem_Dsp (emb_mem _))
    (fun k => LinearMap.proj (R := ZMod 2) (φ := fun _ : Fin 56 => ZMod 2) (rep (xPiv k)))
    xInv ?_
  intro t u
  simp_rw [proj_sv_emb]
  exact table_X t u

theorem eXs_X56 : eXs X56 = 1 := by
  unfold eXs
  rw [finrank_X56, finrank_Dsp_X56]
  norm_num

/-! ## Atoms -/

lemma sameZ_blk {i r : Fin 56} (h : SameZ X56 i r) : blk i = blk r := by
  by_contra hne
  obtain ⟨h0, h1⟩ := table_dist (blk i) (blk r) hne
  have := (h _ (emb_mem (bitc (dW (blk i) (blk r))))).1
  rw [emb_apply, emb_apply] at this
  exact h1 (this h0)

lemma nonzero_coord (i : Fin 56) : ∃ x ∈ X56, x i ≠ 0 := by
  let b' : Fin 14 := if blk i = 0 then 1 else 0
  have hb : b' ≠ blk i := by
    simp only [b']
    split_ifs with h
    · rw [h]; decide
    · exact Ne.symm h
  refine ⟨emb (bitc (dW b' (blk i))), emb_mem _, ?_⟩
  rw [emb_apply]
  exact (table_dist b' (blk i) hb).2

lemma Ker_rep (p : Fin 56) : Ker X56 p = Ker X56 (rep (blk p)) := by
  ext x
  simp only [mem_Ker]
  constructor
  · rintro ⟨hx, h⟩; exact ⟨hx, by rw [← blockConst hx p]; exact h⟩
  · rintro ⟨hx, h⟩; exact ⟨hx, by rw [blockConst hx p]; exact h⟩

lemma Ker_eq_iff (p q : Fin 56) : Ker X56 p = Ker X56 q ↔ blk p = blk q := by
  constructor
  · intro h
    exact sameZ_blk ((sameZ_iff_Ker X56 p q).2 h)
  · intro h
    rw [Ker_rep p, Ker_rep q, h]

theorem atomWt_X56 (p : Fin 56) : atomWt X56 p ≤ 4 := by
  classical
  unfold atomWt
  calc (univ.filter fun q => Ker X56 q = Ker X56 p).card
      ≤ (univ.filter fun q : Fin 56 => blk q = blk p).card := by
        apply card_le_card
        intro q hq
        simp only [mem_filter, mem_univ, true_and] at hq ⊢
        exact (Ker_eq_iff q p).1 hq
    _ = 4 := table_blk_card (blk p)

theorem not_atomIndep_X56 : ¬ AtomIndep X56 := by
  rintro ⟨R, hcov, hcard⟩
  rw [finrank_Dsp_X56] at hcard
  have himg : R.image blk = univ := by
    apply eq_univ_of_forall
    intro b
    obtain ⟨r, hr, hS⟩ := hcov (rep b) (nonzero_coord (rep b))
    refine mem_image.2 ⟨r, hr, ?_⟩
    rw [← sameZ_blk hS, blk_rep]
  have := card_image_le (s := R) (f := blk)
  rw [himg, card_univ, Fintype.card_fin] at this
  omega

/-! ## The remaining class -/

lemma emb_mem_Ker {c : Fin 14 → ZMod 2} {b : Fin 14} (h : embB c b = 0) :
    emb c ∈ Ker X56 (rep b) :=
  mem_Ker.2 ⟨emb_mem c, by rw [emb_apply, blk_rep]; exact h⟩

lemma finrank_Dsp_Ker_X56 (b : Fin 14) : 12 ≤ finrank (ZMod 2) (Dsp (Ker X56 (rep b))) := by
  obtain ⟨hmem, hN⟩ := table_ker b
  refine le_finrank_of_pivots (fun t => sv (emb (bitc (kC b t))))
    (fun t => sv_mem_Dsp (emb_mem_Ker (hmem t)))
    (fun k => LinearMap.proj (R := ZMod 2) (φ := fun _ : Fin 56 => ZMod 2) (rep (kPiv b k)))
    (kInv b) ?_
  intro t u
  simp_rw [proj_sv_emb]
  exact hN t u

theorem remainingClass_X56 : RemainingClass X56 := by
  refine ⟨criticalS_X56, fun p _ => ⟨by have := atomWt_X56 p; omega, ?_⟩⟩
  rw [Ker_rep p]
  have h12 := finrank_Dsp_Ker_X56 (blk p)
  have hlt := finrank_Dsp_Ker_lt X56 (rep (blk p)) (nonzero_coord _)
  rw [finrank_Dsp_X56] at hlt ⊢
  omega

lemma KerPair_comm' (p q : Fin 56) : KerPair X56 p q = KerPair X56 q p := inf_comm _ _

lemma pair_facts_lt {b b' : Fin 14} (hlt : b < b') :
    11 ≤ finrank (ZMod 2) (Dsp (KerPair X56 (rep b) (rep b'))) ∧
      48 ≤ nsupp (KerPair X56 (rep b) (rep b')) := by
  classical
  obtain ⟨hmem, hN, hf1, hf2, hf3⟩ := table_pair b b' hlt
  have hmemKP : ∀ {c : Fin 14 → ZMod 2}, embB c b = 0 → embB c b' = 0 →
      emb c ∈ KerPair X56 (rep b) (rep b') := fun h1 h2 =>
    Submodule.mem_inf.2 ⟨emb_mem_Ker h1, emb_mem_Ker h2⟩
  constructor
  · refine le_finrank_of_pivots (fun t => sv (emb (bitc (pC b b' t))))
      (fun t => sv_mem_Dsp (hmemKP (hmem t).1 (hmem t).2))
      (fun k => LinearMap.proj (R := ZMod 2) (φ := fun _ : Fin 56 => ZMod 2) (rep (pPiv b b' k)))
      (pInv b b') ?_
    intro t u
    simp_rw [proj_sv_emb]
    exact hN t u
  · rw [← table_pair_card b b' (ne_of_lt hlt)]
    unfold nsupp
    apply card_le_card
    intro i hi
    simp only [mem_filter, mem_univ, true_and] at hi ⊢
    exact ⟨_, hmemKP hf1 hf2, by rw [emb_apply]; exact hf3 _ hi.1 hi.2⟩

lemma pair_facts {b b' : Fin 14} (hne : b ≠ b') :
    11 ≤ finrank (ZMod 2) (Dsp (KerPair X56 (rep b) (rep b'))) ∧
      48 ≤ nsupp (KerPair X56 (rep b) (rep b')) := by
  rcases lt_or_gt_of_ne hne with h | h
  · exact pair_facts_lt h
  · rw [KerPair_comm']; exact pair_facts_lt h

lemma nsupp_le_56 (Y : Submodule (ZMod 2) (Fin 56 → V4)) : nsupp Y ≤ 56 := by
  classical
  unfold nsupp
  exact (card_filter_le _ _).trans (by simp)

theorem remainingClass2_X56 : RemainingClass2 X56 := by
  refine ⟨remainingClass_X56, fun p q hp hq hne => ?_⟩
  have hb : blk p ≠ blk q := fun h => hne ((Ker_eq_iff p q).2 h)
  have hKP : KerPair X56 p q = KerPair X56 (rep (blk p)) (rep (blk q)) := by
    unfold KerPair; rw [Ker_rep p, Ker_rep q]
  have hdim := finrank_KerPair_add_four criticalS_X56 hp hq hne
  obtain ⟨hD, hN⟩ := pair_facts hb
  rw [← hKP] at hD hN
  have hNX := nsupp_le_56 X56
  rw [finrank_X56] at hdim
  rw [eXs_X56]
  unfold eXs
  have hdimZ : (finrank (ZMod 2) (KerPair X56 p q) : ℤ) = 10 := by
    have : finrank (ZMod 2) (KerPair X56 p q) = 10 := by omega
    exact_mod_cast this
  have hDZ : (11 : ℤ) ≤ finrank (ZMod 2) (Dsp (KerPair X56 p q)) := by exact_mod_cast hD
  have hNZ : (48 : ℤ) ≤ nsupp (KerPair X56 p q) := by exact_mod_cast hN
  have hNXZ : (nsupp X56 : ℤ) ≤ 56 := by exact_mod_cast hNX
  rw [hdimZ]
  linarith

theorem nsupp_X56 : nsupp X56 = 56 := by
  classical
  apply le_antisymm (nsupp_le_56 X56)
  unfold nsupp
  have : (univ.filter fun i : Fin 56 => ∃ x ∈ X56, x i ≠ 0) = univ :=
    eq_univ_of_forall fun i => by simpa using nonzero_coord i
  rw [this]
  simp

/-- **`E0` is not independent of the length.** At length 56 there is a type-zero configuration in
`RemainingClass2` whose atom indicators are linearly dependent and whose excess is `e' = 1 > 0`
(it still satisfies Claim U*: `8 e' = 8 ≤ 56 = |supp X|`). Hence the hypothesis `E0` of
`diag_bound_32_of_dep_nonpos` can only hold at length 32 for reasons specific to small lengths:
the general-length analogue of `E0` is false. -/
theorem E0_fails_at_length_56 :
    ∃ (A₀ : Submodule (ZMod 2) (Fin 56 → ZMod 2)) (X : Submodule (ZMod 2) (Fin 56 → V4)),
      TZ A₀ X ∧ RemainingClass2 X ∧ ¬ AtomIndep X ∧ eXs X = 1 ∧ (8 : ℤ) * eXs X ≤ nsupp X :=
  ⟨A56, X56, TZ_X56, remainingClass2_X56, not_atomIndep_X56, eXs_X56, by
    rw [eXs_X56, nsupp_X56]; norm_num⟩

end B905.R51.H14
