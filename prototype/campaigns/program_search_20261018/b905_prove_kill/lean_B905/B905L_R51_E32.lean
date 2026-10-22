import B905L_R51_H14
import B905L_R51_E32Data

/-!
# Round 51: `E0` fails at length 32

`E0` (Round 50) asks that every type-zero configuration in `RemainingClass2` whose atom indicators
are linearly dependent has `e' ≤ 0`; `diag_bound_32_of_dep_nonpos` derives the diagonal bound
`r ≤ 20` at length 32 from it (for a fixed central part `A₀`).

This file constructs, **at length 32**, a type-zero configuration `X32` in `RemainingClass2` with
linearly dependent atom indicators and `e' = 1` (`E0_fails_at_length_32`), and concludes that the
hypothesis `hE` of `diag_bound_32_of_dep_nonpos` is false for the corresponding `A₀`
(`not_E0_at_length_32`). So the route to the diagonal bound through `E0` is closed; the
configuration still satisfies Claim U* (`8 e' = 8 ≤ 32 = |supp X|`), so it is not a counterexample
to the diagonal bound itself.

Construction. `X₀` is an 8-dimensional `F₂`-subspace of `V4^8` that is totally singular for the
quadratic form "number of non-zero coordinates mod 2" and is *not* `F₄`-linear (found by a random
search, `scripts/R51/find32.py`). `X32` is `X₀` with every coordinate repeated 4 times (8 atoms of
size 4), `A₀` is the space of block-constant vectors and `μ = 0`. Every fact depending on the
specific subspace is a finite table checked by `decide +kernel` (`B905L_R51_E32Data`). Critical* is
certified hyperplane by hyperplane: every hyperplane of `X32` is the image of the kernel of a
non-zero functional on the coefficient space `F₂^8` (`exists_functional`), and for each of the 255
functionals the table lists 7 elements of the kernel with independent supports.
-/

open Module Finset
open B905.R40 B905.R43 B905.R44 B905.R45 B905.R47 B905.R48 B905.R49 B905.R50 B905.R51

namespace B905.R51.E32

/-! ## Dimension of `X32` -/

theorem finrank_X32 : finrank (ZMod 2) X32 = 8 := by
  apply le_antisymm
  · have := finrank_range_le_card (R := ZMod 2) gen
    simp only [Set.finrank, Fintype.card_fin] at this
    exact this
  · let ℓ : Fin 8 → (Fin 32 → V4) →ₗ[ZMod 2] ZMod 2 := fun k =>
      (if gPivE k then LinearMap.snd (ZMod 2) (ZMod 2) (ZMod 2)
        else LinearMap.fst (ZMod 2) (ZMod 2) (ZMod 2)).comp
        (LinearMap.proj (R := ZMod 2) (φ := fun _ : Fin 32 => V4) (rep (gPivB k)))
    refine H14.le_finrank_of_pivots gen (fun t => Submodule.subset_span ⟨t, rfl⟩) ℓ gInv ?_
    intro t u
    have : ∀ k, ℓ k (gen t) = gval t k := by
      intro k
      by_cases h : gPivE k <;> simp [ℓ, gval, gen, blk_rep, h]
    simp_rw [this]
    exact table_gen t u

/-! ## Hyperplanes of `X32` and critical* -/

/-- The coefficient map `F₂^8 → X32`. -/
noncomputable def coefL : (Fin 8 → ZMod 2) →ₗ[ZMod 2] (Fin 32 → V4) :=
  ∑ t, (LinearMap.proj (R := ZMod 2) (φ := fun _ : Fin 8 => ZMod 2) t).smulRight (gen t)

lemma coefL_apply (c : Fin 8 → ZMod 2) : coefL c = emb c := by
  rw [emb_eq]
  simp [coefL]

lemma range_coefL : LinearMap.range coefL = X32 := by
  apply le_antisymm
  · rintro _ ⟨c, rfl⟩
    rw [coefL_apply]
    exact emb_mem c
  · intro x hx
    obtain ⟨c, rfl⟩ := exists_emb hx
    exact ⟨c, coefL_apply c⟩

lemma ker_coefL : LinearMap.ker coefL = ⊥ := by
  have h := LinearMap.finrank_range_add_finrank_ker coefL
  rw [range_coefL, finrank_X32, Module.finrank_fintype_fun_eq_card, Fintype.card_fin] at h
  exact Submodule.finrank_eq_zero.1 (by omega)

/-- Every hyperplane of `X32` contains the image of the kernel of a non-zero functional on the
coefficient space. -/
lemma exists_functional {H : Submodule (ZMod 2) (Fin 32 → V4)} (hH : H ≤ X32)
    (hdim : finrank (ZMod 2) H + 1 = finrank (ZMod 2) X32) :
    ∃ w : Fin 8 → ZMod 2, w ≠ 0 ∧ ∀ c, ∑ s, c s * w s = 0 → emb c ∈ H := by
  rw [finrank_X32] at hdim
  have hinj : Function.Injective coefL := LinearMap.ker_eq_bot.1 ker_coefL
  set H' := H.comap coefL with hH'
  have hmap : H'.map coefL = H := Submodule.map_comap_eq_of_le (by rw [range_coefL]; exact hH)
  have hfin : finrank (ZMod 2) H' = 7 := by
    have := (Submodule.equivMapOfInjective coefL hinj H').finrank_eq
    rw [hmap] at this
    omega
  have hlt : H' < ⊤ := by
    apply lt_of_le_of_ne le_top
    intro htop
    have := finrank_top (ZMod 2) (Fin 8 → ZMod 2)
    rw [← htop, hfin, Module.finrank_fintype_fun_eq_card, Fintype.card_fin] at this
    omega
  obtain ⟨f, hf0, hle⟩ := Submodule.exists_le_ker_of_lt_top H' hlt
  have hrange : LinearMap.range f = ⊤ := by
    obtain ⟨c, hc⟩ : ∃ c, f c ≠ 0 := by
      by_contra h
      push_neg at h
      exact hf0 (LinearMap.ext h)
    rw [eq_top_iff]
    intro z _
    have h1 : f c = 1 := by rcases zmod2_cases (f c) with h | h <;> simp_all
    exact ⟨z • c, by rw [map_smul, h1, smul_eq_mul, mul_one]⟩
  have hker : H' = LinearMap.ker f := by
    apply Submodule.eq_of_le_of_finrank_eq hle
    have h := LinearMap.finrank_range_add_finrank_ker f
    rw [hrange, finrank_top, Module.finrank_self, Module.finrank_fintype_fun_eq_card,
      Fintype.card_fin] at h
    omega
  have hf : ∀ c, f c = ∑ s, c s * f (Pi.single s 1) := by
    intro c
    conv_lhs => rw [← Finset.univ_sum_single c]
    rw [map_sum]
    apply Finset.sum_congr rfl
    intro s _
    rw [show (Pi.single s (c s) : Fin 8 → ZMod 2) = c s • Pi.single s 1 by
      rw [← Pi.single_smul, smul_eq_mul, mul_one], map_smul, smul_eq_mul]
  refine ⟨fun s => f (Pi.single s 1), ?_, ?_⟩
  · intro hw
    apply hf0
    refine LinearMap.ext fun c => ?_
    rw [hf c, LinearMap.zero_apply]
    simp [congrFun hw]
  · intro c hc
    have hc' : c ∈ H' := by
      rw [hker, LinearMap.mem_ker, hf c]
      exact hc
    rw [← coefL_apply]
    exact hc'

lemma crit_ok' (a0 a1 a2 a3 a4 a5 a6 a7 : ZMod 2) (h : ![a0, a1, a2, a3, a4, a5, a6, a7] ≠ 0) :
    ∃ hi lo, CritOK ![a0, a1, a2, a3, a4, a5, a6, a7] hi lo := by
  rcases zmod2_cases a0 with rfl | rfl <;> rcases zmod2_cases a1 with rfl | rfl
  · exact ⟨_, _, table_crit_00 _ _ _ _ _ _ h⟩
  · exact ⟨_, _, table_crit_01 _ _ _ _ _ _ h⟩
  · exact ⟨_, _, table_crit_10 _ _ _ _ _ _ h⟩
  · exact ⟨_, _, table_crit_11 _ _ _ _ _ _ h⟩

lemma crit_ok {w : Fin 8 → ZMod 2} (hw : w ≠ 0) : ∃ hi lo, CritOK w hi lo := by
  have hw' : w = ![w 0, w 1, w 2, w 3, w 4, w 5, w 6, w 7] := by
    funext s; fin_cases s <;> rfl
  have := crit_ok' (w 0) (w 1) (w 2) (w 3) (w 4) (w 5) (w 6) (w 7) (by rwa [← hw'])
  rwa [← hw'] at this

lemma proj_sv_emb (c : Fin 8 → ZMod 2) (b : Fin 8) :
    LinearMap.proj (R := ZMod 2) (φ := fun _ : Fin 32 => ZMod 2) (rep b) (sv (emb c)) =
      qv (embB c b) := by
  simp [sv, emb_apply, blk_rep]

/-- Number of non-zero blocks, mod 2. -/
def Qb (x : Fin 32 → V4) : ZMod 2 := ∑ b, qv (x (rep b))

/-- Its polar form. -/
def Bb (x y : Fin 32 → V4) : ZMod 2 := ∑ b, dt (x (rep b)) (y (rep b))

lemma Qb_add (x y : Fin 32 → V4) : Qb (x + y) = Qb x + Qb y + Bb x y := by
  simp only [Qb, Bb, Pi.add_apply, qv_add, Finset.sum_add_distrib]

lemma Bb_gen_right {x : Fin 32 → V4} (hx : x ∈ X32) (u : Fin 8) : Bb x (gen u) = 0 := by
  induction hx using Submodule.span_induction with
  | mem y hy =>
    obtain ⟨t, rfl⟩ := hy
    simpa [Bb, gen, blk_rep] using table_B t u
  | zero => simp [Bb, dt_zero_left]
  | add y z _ _ h1 h2 =>
    simp only [Bb, Pi.add_apply, dt_add_left, Finset.sum_add_distrib] at h1 h2 ⊢
    rw [h1, h2, add_zero]
  | smul c y _ h =>
    simp only [Bb, Pi.smul_apply, H14.dt_smul_left', ← Finset.mul_sum] at h ⊢
    rw [h, mul_zero]

lemma Bb_X32 {x y : Fin 32 → V4} (hx : x ∈ X32) (hy : y ∈ X32) : Bb x y = 0 := by
  induction hy using Submodule.span_induction with
  | mem z hz =>
    obtain ⟨u, rfl⟩ := hz
    exact Bb_gen_right hx u
  | zero => simp [Bb, H14.dt_zero_right']
  | add y z _ _ h1 h2 =>
    simp only [Bb, Pi.add_apply, dt_add_right, Finset.sum_add_distrib] at h1 h2 ⊢
    rw [h1, h2, add_zero]
  | smul c y _ h =>
    simp only [Bb, Pi.smul_apply] at h ⊢
    simp_rw [dt_comm (x _) (c • y _), H14.dt_smul_left', dt_comm (y _) (x _)]
    rw [← Finset.mul_sum, h, mul_zero]

lemma Qb_X32 {x : Fin 32 → V4} (hx : x ∈ X32) : Qb x = 0 := by
  induction hx using Submodule.span_induction with
  | mem y hy =>
    obtain ⟨t, rfl⟩ := hy
    simpa [Qb, gen, blk_rep] using table_Q t
  | zero => simp [Qb, qv_zero]
  | add y z hy hz h1 h2 => rw [Qb_add, h1, h2, Bb_X32 hy hz]; simp
  | smul c y _ h =>
    rcases zmod2_cases c with rfl | rfl
    · simp [Qb, qv_zero]
    · rw [one_smul]; exact h

/-- The block embedding `F₂^8 → F₂^32`. -/
def blkL : (Fin 8 → ZMod 2) →ₗ[ZMod 2] (Fin 32 → ZMod 2) where
  toFun e := fun i => e (blk i)
  map_add' _ _ := rfl
  map_smul' _ _ := rfl

/-- The sum of the block values. -/
def sumL : (Fin 8 → ZMod 2) →ₗ[ZMod 2] ZMod 2 where
  toFun e := ∑ b, e b
  map_add' _ _ := by simp [Finset.sum_add_distrib]
  map_smul' _ _ := by simp [Finset.mul_sum]

lemma finrank_ker_sumL : finrank (ZMod 2) (LinearMap.ker sumL) = 7 := by
  have h := LinearMap.finrank_range_add_finrank_ker sumL
  have hr : LinearMap.range sumL = ⊤ := by
    rw [LinearMap.range_eq_top]
    intro c
    refine ⟨Pi.single 0 c, ?_⟩
    simp [sumL]
  rw [hr, finrank_top, Module.finrank_self, Module.finrank_fintype_fun_eq_card,
    Fintype.card_fin] at h
  omega

lemma Dsp_X32_le : finrank (ZMod 2) (Dsp X32) ≤ 7 := by
  have hle : Dsp X32 ≤ (LinearMap.ker sumL).map blkL := by
    unfold Dsp
    rw [Submodule.span_le]
    rintro _ ⟨x, hx, rfl⟩
    refine ⟨fun b => sv x (rep b), ?_, ?_⟩
    · rw [SetLike.mem_coe, LinearMap.mem_ker]
      show ∑ b, sv x (rep b) = 0
      exact Qb_X32 hx
    · funext i
      exact (sv_blockConst hx i).symm
  have h1 := Submodule.finrank_mono hle
  have h2 := Submodule.finrank_map_le blkL (LinearMap.ker sumL)
  rw [finrank_ker_sumL] at h2
  omega

theorem finrank_Dsp_X32 : finrank (ZMod 2) (Dsp X32) = 7 := by
  apply le_antisymm Dsp_X32_le
  refine H14.le_finrank_of_pivots (fun t => sv (emb (bitc (xC t))))
    (fun t => sv_mem_Dsp (emb_mem _))
    (fun k => LinearMap.proj (R := ZMod 2) (φ := fun _ : Fin 32 => ZMod 2) (rep (xPiv k)))
    xInv ?_
  intro t u
  simp_rw [proj_sv_emb]
  exact table_X t u

theorem eXs_X32 : eXs X32 = 1 := by
  unfold eXs
  rw [finrank_X32, finrank_Dsp_X32]
  norm_num

/-- **`X32` is critical\***, certified hyperplane by hyperplane. -/
theorem criticalS_X32 : CriticalS X32 := by
  intro H hH hdim
  obtain ⟨w, hw0, hwH⟩ := exists_functional hH hdim
  obtain ⟨hi, lo, hmem, hN⟩ := crit_ok hw0
  have h7 : 7 ≤ finrank (ZMod 2) (Dsp H) :=
    H14.le_finrank_of_pivots (fun t => sv (emb (bitc (cC hi lo t))))
      (fun t => sv_mem_Dsp (hwH _ (hmem t)))
      (fun k => LinearMap.proj (R := ZMod 2) (φ := fun _ : Fin 32 => ZMod 2) (rep (cPiv hi lo k)))
      (cInv hi lo) (fun t u => by simp_rw [proj_sv_emb]; exact hN t u)
  have hle := Dsp_mono hH
  have heq : Dsp H = Dsp X32 :=
    Submodule.eq_of_le_of_finrank_le hle (by rw [finrank_Dsp_X32]; exact h7)
  rw [heq]

/-! ## Type zero -/

lemma blk_finProdFinEquiv (a : Fin 8) (b : Fin 4) : blk (finProdFinEquiv (a, b)) = a := by
  ext
  show (b.val + 4 * a.val) / 4 = a.val
  omega

lemma sum_blockConst {M : Type*} [AddCommMonoid M] (f : Fin 32 → M)
    (hf : ∀ i, f i = f (rep (blk i))) : ∑ i, f i = ∑ b, 4 • f (rep b) := by
  rw [← Fintype.sum_equiv (finProdFinEquiv : Fin 8 × Fin 4 ≃ Fin 32)
    (fun p => f (finProdFinEquiv p)) f (fun _ => rfl), Fintype.sum_prod_type]
  apply Finset.sum_congr rfl
  intro a _
  have : ∀ b : Fin 4, f (finProdFinEquiv (a, b)) = f (rep a) := by
    intro b; rw [hf, blk_finProdFinEquiv]
  simp_rw [this]
  simp

lemma wt_blockConst (d : Fin 32 → ZMod 2) (hd : ∀ i, d i = d (rep (blk i))) :
    wt d = 4 * (univ.filter fun b : Fin 8 => d (rep b) ≠ 0).card := by
  unfold wt
  rw [Finset.card_filter, Finset.card_filter,
    sum_blockConst (fun i => if d i ≠ 0 then 1 else 0) (fun i => by simp only [← hd i]),
    Finset.mul_sum]
  simp

lemma cast_card_eq_Qb (x : Fin 32 → V4) :
    (((univ.filter fun b : Fin 8 => sv x (rep b) ≠ 0).card : ℕ) : ZMod 2) = Qb x := by
  rw [Finset.card_filter, Nat.cast_sum]
  unfold Qb
  apply Finset.sum_congr rfl
  intro b _
  rw [H14.qv_eq_ite]
  simp only [ne_eq, sv_apply_eq_zero_iff]

/-- The central part: block-constant vectors. -/
def A32 : Submodule (ZMod 2) (Fin 32 → ZMod 2) where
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

theorem TZ_X32 : TZ A32 X32 := by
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
      exact Finset.sum_eq_zero fun b _ => H14.four_smul_zmod2 _
    rw [hsum, add_zero, wt_blockConst (sv x) (sv_blockConst hx)]
    rw [Nat.mul_div_cancel_left _ (by norm_num : 0 < 4), cast_card_eq_Qb, Qb_X32 hx]

/-! ## Atoms -/

lemma sameZ_blk {i r : Fin 32} (h : SameZ X32 i r) : blk i = blk r := by
  by_contra hne
  obtain ⟨h0, h1⟩ := table_dist (blk i) (blk r) hne
  have := (h _ (emb_mem (bitc (dW (blk i) (blk r))))).1
  rw [emb_apply, emb_apply] at this
  exact h1 (this h0)

lemma nonzero_coord (i : Fin 32) : ∃ x ∈ X32, x i ≠ 0 := by
  let b' : Fin 8 := if blk i = 0 then 1 else 0
  have hb : b' ≠ blk i := by
    simp only [b']
    split_ifs with h
    · rw [h]; decide
    · exact Ne.symm h
  refine ⟨emb (bitc (dW b' (blk i))), emb_mem _, ?_⟩
  rw [emb_apply]
  exact (table_dist b' (blk i) hb).2

lemma Ker_rep (p : Fin 32) : Ker X32 p = Ker X32 (rep (blk p)) := by
  ext x
  simp only [mem_Ker]
  constructor
  · rintro ⟨hx, h⟩; exact ⟨hx, by rw [← blockConst hx p]; exact h⟩
  · rintro ⟨hx, h⟩; exact ⟨hx, by rw [blockConst hx p]; exact h⟩

lemma Ker_eq_iff (p q : Fin 32) : Ker X32 p = Ker X32 q ↔ blk p = blk q := by
  constructor
  · intro h
    exact sameZ_blk ((sameZ_iff_Ker X32 p q).2 h)
  · intro h
    rw [Ker_rep p, Ker_rep q, h]

theorem atomWt_X32 (p : Fin 32) : atomWt X32 p ≤ 4 := by
  classical
  unfold atomWt
  calc (univ.filter fun q => Ker X32 q = Ker X32 p).card
      ≤ (univ.filter fun q : Fin 32 => blk q = blk p).card := by
        apply card_le_card
        intro q hq
        simp only [mem_filter, mem_univ, true_and] at hq ⊢
        exact (Ker_eq_iff q p).1 hq
    _ = 4 := table_blk_card (blk p)

theorem not_atomIndep_X32 : ¬ AtomIndep X32 := by
  rintro ⟨R, hcov, hcard⟩
  rw [finrank_Dsp_X32] at hcard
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

lemma emb_mem_Ker {c : Fin 8 → ZMod 2} {b : Fin 8} (h : embB c b = 0) :
    emb c ∈ Ker X32 (rep b) :=
  mem_Ker.2 ⟨emb_mem c, by rw [emb_apply, blk_rep]; exact h⟩

lemma finrank_Dsp_Ker_X32 (b : Fin 8) : 6 ≤ finrank (ZMod 2) (Dsp (Ker X32 (rep b))) := by
  obtain ⟨hmem, hN⟩ := table_ker b
  refine H14.le_finrank_of_pivots (fun t => sv (emb (bitc (kC b t))))
    (fun t => sv_mem_Dsp (emb_mem_Ker (hmem t)))
    (fun k => LinearMap.proj (R := ZMod 2) (φ := fun _ : Fin 32 => ZMod 2) (rep (kPiv b k)))
    (kInv b) ?_
  intro t u
  simp_rw [proj_sv_emb]
  exact hN t u

theorem remainingClass_X32 : RemainingClass X32 := by
  refine ⟨criticalS_X32, fun p _ => ⟨by have := atomWt_X32 p; omega, ?_⟩⟩
  rw [Ker_rep p]
  have h6 := finrank_Dsp_Ker_X32 (blk p)
  have hlt := finrank_Dsp_Ker_lt X32 (rep (blk p)) (nonzero_coord _)
  rw [finrank_Dsp_X32] at hlt ⊢
  omega

lemma KerPair_comm' (p q : Fin 32) : KerPair X32 p q = KerPair X32 q p := inf_comm _ _

lemma pair_facts_lt {b b' : Fin 8} (hlt : b < b') :
    5 ≤ finrank (ZMod 2) (Dsp (KerPair X32 (rep b) (rep b'))) ∧
      24 ≤ nsupp (KerPair X32 (rep b) (rep b')) := by
  classical
  obtain ⟨hmem, hN, hW⟩ := table_pair b b' hlt
  have hmemKP : ∀ {c : Fin 8 → ZMod 2}, embB c b = 0 → embB c b' = 0 →
      emb c ∈ KerPair X32 (rep b) (rep b') := fun h1 h2 =>
    Submodule.mem_inf.2 ⟨emb_mem_Ker h1, emb_mem_Ker h2⟩
  constructor
  · refine H14.le_finrank_of_pivots (fun t => sv (emb (bitc (pC b b' t))))
      (fun t => sv_mem_Dsp (hmemKP (hmem t).1 (hmem t).2))
      (fun k => LinearMap.proj (R := ZMod 2) (φ := fun _ : Fin 32 => ZMod 2) (rep (pPiv b b' k)))
      (pInv b b') ?_
    intro t u
    simp_rw [proj_sv_emb]
    exact hN t u
  · rw [← table_pair_card b b' (ne_of_lt hlt)]
    unfold nsupp
    apply card_le_card
    intro i hi
    simp only [mem_filter, mem_univ, true_and] at hi ⊢
    obtain ⟨h1, h2, h3⟩ := hW (blk i) hi.1 hi.2
    exact ⟨_, hmemKP h1 h2, by rw [emb_apply]; exact h3⟩

lemma pair_facts {b b' : Fin 8} (hne : b ≠ b') :
    5 ≤ finrank (ZMod 2) (Dsp (KerPair X32 (rep b) (rep b'))) ∧
      24 ≤ nsupp (KerPair X32 (rep b) (rep b')) := by
  rcases lt_or_gt_of_ne hne with h | h
  · exact pair_facts_lt h
  · rw [KerPair_comm']; exact pair_facts_lt h

lemma nsupp_le_32 (Y : Submodule (ZMod 2) (Fin 32 → V4)) : nsupp Y ≤ 32 := by
  classical
  unfold nsupp
  exact (card_filter_le _ _).trans (by simp)

theorem remainingClass2_X32 : RemainingClass2 X32 := by
  refine ⟨remainingClass_X32, fun p q hp hq hne => ?_⟩
  have hb : blk p ≠ blk q := fun h => hne ((Ker_eq_iff p q).2 h)
  have hKP : KerPair X32 p q = KerPair X32 (rep (blk p)) (rep (blk q)) := by
    unfold KerPair; rw [Ker_rep p, Ker_rep q]
  have hdim := finrank_KerPair_add_four criticalS_X32 hp hq hne
  obtain ⟨hD, hN⟩ := pair_facts hb
  rw [← hKP] at hD hN
  have hNX := nsupp_le_32 X32
  rw [finrank_X32] at hdim
  rw [eXs_X32]
  unfold eXs
  have hdimZ : (finrank (ZMod 2) (KerPair X32 p q) : ℤ) = 4 := by
    have : finrank (ZMod 2) (KerPair X32 p q) = 4 := by omega
    exact_mod_cast this
  have hDZ : (5 : ℤ) ≤ finrank (ZMod 2) (Dsp (KerPair X32 p q)) := by exact_mod_cast hD
  have hNZ : (24 : ℤ) ≤ nsupp (KerPair X32 p q) := by exact_mod_cast hN
  have hNXZ : (nsupp X32 : ℤ) ≤ 32 := by exact_mod_cast hNX
  rw [hdimZ]
  linarith

theorem nsupp_X32 : nsupp X32 = 32 := by
  classical
  apply le_antisymm (nsupp_le_32 X32)
  unfold nsupp
  have : (univ.filter fun i : Fin 32 => ∃ x ∈ X32, x i ≠ 0) = univ :=
    eq_univ_of_forall fun i => by simpa using nonzero_coord i
  rw [this]
  simp

/-- **`E0` fails at length 32.** There is a type-zero configuration of length 32 in
`RemainingClass2` whose atom indicators are linearly dependent and whose excess is `e' = 1 > 0`.
It still satisfies Claim U*: `8 e' = 8 ≤ 32 = |supp X|`. -/
theorem E0_fails_at_length_32 :
    ∃ (A₀ : Submodule (ZMod 2) (Fin 32 → ZMod 2)) (X : Submodule (ZMod 2) (Fin 32 → V4)),
      TZ A₀ X ∧ RemainingClass2 X ∧ ¬ AtomIndep X ∧ eXs X = 1 ∧ (8 : ℤ) * eXs X ≤ nsupp X :=
  ⟨A32, X32, TZ_X32, remainingClass2_X32, not_atomIndep_X32, eXs_X32, by
    rw [eXs_X32, nsupp_X32]; norm_num⟩

/-- **The hypothesis `hE` of `diag_bound_32_of_dep_nonpos` is false** for the central part `A32`
(block-constant vectors): the diagonal bound cannot be obtained through `E0` for this `A₀`. -/
theorem not_E0_at_length_32 :
    ¬ ∀ X : Submodule (ZMod 2) (Fin 32 → V4),
      TZ A32 X → RemainingClass2 X → ¬ AtomIndep X → eXs X ≤ 0 := by
  intro h
  have := h X32 TZ_X32 remainingClass2_X32 not_atomIndep_X32
  rw [eXs_X32] at this
  norm_num at this

end B905.R51.E32
