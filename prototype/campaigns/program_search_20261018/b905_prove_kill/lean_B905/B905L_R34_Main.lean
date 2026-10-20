import B905L_R34_Frame
import B905L_R34_Code
import B905L_R32_Reduce
import B905L_R33_Main


/-!
# Round 34 (part 4): the root sublattice of a rank-16 even unimodular lattice

Let `Γ : GramData 16`. By `exists_root_frame16` it contains an orthogonal frame of `16` roots,
giving `V` with `Vᵀ G V = 2·1`. The map `y ↦ Vᵀ G y` embeds the lattice into `ℤ¹⁶` (norms
doubled); its image contains `2ℤ¹⁶` and its reduction mod 2 is a doubly-even self-dual code
(`frameCode`). By `desd_classify` this code is of `d₁₆⁺` type or of `e₈ ⊕ e₈` type:

* `d₁₆⁺` type: explicit vectors with Gram matrix `hD16` (`D16` root sublattice);
* `e₈ ⊕ e₈` type: the lattice is the orthogonal sum of the complements of two halves of the
  frame, which gives a block Gram matrix.

Main results: `rootSublattice16 : R32.RootSublattice16`, hence (with `E8RankBound`)
`LHoldsAt_sixteen'` (Statement L at charge 16), `LHoldsAt_lt_twentyfour` and
`minimal_charge_ge_twentyfour` (a minimal counterexample has charge `≥ 24`).
-/

open Matrix Finset

namespace B905.LatticeL.R34

open R12

/-! ### Complements of orthogonal roots -/

/-- A basis of the orthogonal complement of a set of mutually orthogonal roots. -/
theorem perp_basis {N : ℕ} (G : Matrix (Fin N) (Fin N) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin N → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (R : Finset (Fin N → ℤ))
    (hroots : ∀ s ∈ R, s ⬝ᵥ (G *ᵥ s) = 2)
    (horth : ∀ s ∈ R, ∀ t ∈ R, s ≠ t → s ⬝ᵥ (G *ᵥ t) = 0) :
    ∀ n, R.card + n = N → ∃ W : Matrix (Fin N) (Fin n) ℤ,
      (∀ z, ∀ s ∈ R, (W *ᵥ z) ⬝ᵥ (G *ᵥ s) = 0) ∧
      (∀ x, (∀ s ∈ R, x ⬝ᵥ (G *ᵥ s) = 0) → ∃ z, W *ᵥ z = x) ∧ Function.Injective W.mulVec := by
  classical
  induction R using Finset.induction_on with
  | empty =>
    intro n hn
    simp only [card_empty, zero_add] at hn
    subst hn
    exact ⟨1, by simp, fun x _ => ⟨x, one_mulVec x⟩, fun x y h => by simpa using h⟩
  | insert s R hs ih =>
    intro n hn
    rw [card_insert_of_notMem hs] at hn
    obtain ⟨W, hperp, hspan, hinj⟩ := ih (fun t ht => hroots t (mem_insert_of_mem ht))
      (fun t ht u hu htu => horth t (mem_insert_of_mem ht) u (mem_insert_of_mem hu) htu)
      (n + 1) (by omega)
    have hsR : ∀ t ∈ R, s ⬝ᵥ (G *ᵥ t) = 0 := fun t ht =>
      horth s (mem_insert_self s R) t (mem_insert_of_mem ht) (fun e => hs (e ▸ ht))
    obtain ⟨r, hr⟩ := hspan s hsR
    obtain ⟨hHs, -⟩ := gram_sub' G hsymm hpos W hinj
    have hr2 : r ⬝ᵥ ((Wᵀ * G * W) *ᵥ r) = 2 := by
      rw [← gram_bil, hr]; exact hroots s (mem_insert_self s R)
    obtain ⟨U, hUorth, hUspan, hUinj, -⟩ := root_complement_w (Wᵀ * G * W) hHs r hr2
    refine ⟨W * U, ?_, ?_, ?_⟩
    · intro z t ht
      rw [← mulVec_mulVec]
      rcases mem_insert.1 ht with rfl | ht
      · rw [← hr, gram_bil]; exact hUorth z
      · exact hperp _ t ht
    · intro x hx
      obtain ⟨a, ha⟩ := hspan x (fun t ht => hx t (mem_insert_of_mem ht))
      have h0 := hx s (mem_insert_self _ _)
      rw [← ha, ← hr, gram_bil] at h0
      obtain ⟨z, hz⟩ := hUspan a h0
      exact ⟨z, by rw [← mulVec_mulVec, hz, ha]⟩
    · intro z z' hzz
      rw [← mulVec_mulVec, ← mulVec_mulVec] at hzz
      exact hUinj (hinj hzz)

/-! ### Odd sets -/

lemma oddSet_add {N : ℕ} (D D' : Fin N → ℤ) :
    oddSet (D + D') = symmDiff (oddSet D) (oddSet D') := by
  ext j
  simp only [oddSet, mem_filter, mem_univ, true_and, mem_symmDiff, Pi.add_apply]
  omega

lemma oddSet_zero {N : ℕ} : oddSet (0 : Fin N → ℤ) = ∅ := by
  ext j; simp [oddSet]

lemma sum_sub_card_oddSet {N : ℕ} (X : Finset (Fin N)) (D : Fin N → ℤ) :
    2 ∣ (∑ j ∈ X, D j) - ((X ∩ oddSet D).card : ℤ) := by
  have hc : ((X ∩ oddSet D).card : ℤ) = ∑ j ∈ X, (if ¬ 2 ∣ D j then (1 : ℤ) else 0) := by
    rw [sum_boole]
    congr 2
    ext j; simp [oddSet]
  rw [hc, ← sum_sub_distrib]
  apply dvd_sum
  intro j _
  split_ifs with h <;> omega

lemma dvd_sub_of_oddSet_eq {N : ℕ} {D D' : Fin N → ℤ} (h : oddSet D = oddSet D') (i : Fin N) :
    2 ∣ D i - D' i := by
  have := congrArg (fun T => i ∈ T) h
  simp only [oddSet, mem_filter, mem_univ, true_and, eq_iff_iff] at this
  omega

/-! ### The frame code -/

/-- The binary code of the frame: odd coordinates of `Vᵀ G y`. -/
noncomputable def frameCode (G V : Matrix (Fin 16) (Fin 16) ℤ) : Finset (Finset (Fin 16)) := by
  classical exact univ.filter (fun T => ∃ y, oddSet ((Vᵀ * G) *ᵥ y) = T)

lemma mem_frameCode {G V : Matrix (Fin 16) (Fin 16) ℤ} {T : Finset (Fin 16)} :
    T ∈ frameCode G V ↔ ∃ y, oddSet ((Vᵀ * G) *ᵥ y) = T := by
  classical
  unfold frameCode; simp

lemma frameCode_lift {G V : Matrix (Fin 16) (Fin 16) ℤ}
    (hVGV : Vᵀ * G * V = (2 : ℤ) • (1 : Matrix (Fin 16) (Fin 16) ℤ)) (D : Fin 16 → ℤ)
    (hD : oddSet D ∈ frameCode G V) : ∃ y, (Vᵀ * G) *ᵥ y = D := by
  obtain ⟨y0, hy0⟩ := mem_frameCode.1 hD
  exact frameN_lift hVGV y0 D (fun i => dvd_sub_of_oddSet_eq hy0.symm i)

theorem frameCode_desd {G V : Matrix (Fin 16) (Fin 16) ℤ} (hsymm : Gᵀ = G)
    (heven : ∀ i, 2 ∣ G i i) (hdet : G.det = 1)
    (hVGV : Vᵀ * G * V = (2 : ℤ) • (1 : Matrix (Fin 16) (Fin 16) ℤ))
    (hVV : V * Vᵀ * G = (2 : ℤ) • (1 : Matrix (Fin 16) (Fin 16) ℤ)) :
    DESD (frameCode G V) := by
  classical
  refine DESD.of_sd ?_ ?_ ?_ ?_
  · intro T hT T' hT'
    obtain ⟨y, rfl⟩ := mem_frameCode.1 hT
    obtain ⟨y', rfl⟩ := mem_frameCode.1 hT'
    exact mem_frameCode.2 ⟨y + y', by rw [mulVec_add, oddSet_add]⟩
  · exact mem_frameCode.2 ⟨0, by rw [mulVec_zero, oddSet_zero]⟩
  · intro T hT
    obtain ⟨y, rfl⟩ := mem_frameCode.1 hT
    have h1 := dot_self_mod_four ((Vᵀ * G) *ᵥ y)
    rw [frameN_inner hsymm hVV] at h1
    obtain ⟨k, hk⟩ := quad_even G hsymm heven y
    rw [hk] at h1
    have : (4 : ℤ) ∣ ((oddSet ((Vᵀ * G) *ᵥ y)).card : ℤ) := by
      have := dvd_sub (dvd_mul_right (4 : ℤ) k) h1
      simpa [show 2 * (2 * k) = 4 * k by ring] using this
    exact_mod_cast this
  · intro X hX
    let D : Fin 16 → ℤ := fun j => if j ∈ X then 1 else 0
    have hDdot : ∀ w : Fin 16 → ℤ, D ⬝ᵥ w = ∑ j ∈ X, w j := by
      intro w
      simp only [D, dotProduct, ite_mul, one_mul, zero_mul]
      rw [sum_ite_mem, univ_inter]
    obtain ⟨y, hy⟩ := frameN_selfdual hsymm hdet hVGV D (fun y => by
      rw [hDdot]
      have h1 := sum_sub_card_oddSet X ((Vᵀ * G) *ᵥ y)
      obtain ⟨k, hk⟩ := hX _ (mem_frameCode.2 ⟨y, rfl⟩)
      have : ((X ∩ oddSet ((Vᵀ * G) *ᵥ y)).card : ℤ) = 2 * k := by rw [hk]; push_cast; ring
      rw [this] at h1
      have := dvd_add h1 (dvd_mul_right (2 : ℤ) k)
      simpa using this)
    refine mem_frameCode.2 ⟨y, ?_⟩
    rw [hy]
    ext j
    by_cases hj : j ∈ X <;> simp [oddSet, D, hj]

/-! ### The `d₁₆⁺` case: a `D16` root sublattice -/

/-- The basis `2e₀, e₀+e₁, …, e₁₄+e₁₅` of `D16` (columns). -/
def Dstd : Matrix (Fin 16) (Fin 16) ℤ := Matrix.of fun i c =>
  if c.val = 0 then (if i.val = 0 then 2 else 0)
  else if i.val + 1 = c.val ∨ i.val = c.val then 1 else 0

/-- Frame coordinates of `D16`: products with the roots `e_{2k} ± e_{2k+1}`. -/
def FrD : Matrix (Fin 16) (Fin 16) ℤ := Matrix.of fun j i =>
  if i.val / 2 = j.val / 2 then (if j.val % 2 = 1 ∧ i.val % 2 = 1 then -1 else 1) else 0

/-- The `D16` basis in frame coordinates. -/
def Mstd : Matrix (Fin 16) (Fin 16) ℤ := FrD * Dstd

theorem Mstd_gram : Mstdᵀ * Mstd = (2 : ℤ) • R32.hD16 := by decide +kernel

theorem Mstd_odd : ∀ c j : Fin 16, (¬ 2 ∣ Mstd j c) ↔
    (c.val % 2 = 0 ∧ 2 ≤ c.val ∧ c.val ≤ j.val + 2 ∧ j.val ≤ c.val + 1) := by decide +kernel

lemma gram_entry {n m : ℕ} (G : Matrix (Fin n) (Fin n) ℤ) (U : Matrix (Fin n) (Fin m) ℤ)
    (c d : Fin m) :
    (Uᵀ * G * U) c d = (fun i => U i c) ⬝ᵥ (G *ᵥ (fun i => U i d)) := by
  simp only [Matrix.mul_apply, transpose_apply, dotProduct, mulVec, Finset.sum_mul,
    Finset.mul_sum]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl; intro i _
  apply Finset.sum_congr rfl; intro k _
  ring

/-- **The `d₁₆⁺` case.** A pairing of the frame coordinates whose consecutive unions are code
words gives a sublattice with Gram matrix `hD16`. -/
theorem d16_case {G V : Matrix (Fin 16) (Fin 16) ℤ} (hsymm : Gᵀ = G)
    (hVGV : Vᵀ * G * V = (2 : ℤ) • (1 : Matrix (Fin 16) (Fin 16) ℤ))
    (hVV : V * Vᵀ * G = (2 : ℤ) • (1 : Matrix (Fin 16) (Fin 16) ℤ))
    (P : Fin 8 → Finset (Fin 16)) (hP2 : ∀ k, (P k).card = 2)
    (hPd : ∀ k l, k ≠ l → Disjoint (P k) (P l))
    (hPC : ∀ k : Fin 7, P k.castSucc ∪ P k.succ ∈ frameCode G V) :
    ∃ U : Matrix (Fin 16) (Fin 16) ℤ, Uᵀ * G * U = R32.hD16 := by
  classical
  have hne : ∀ k, (P k).Nonempty := fun k => card_pos.1 (by rw [hP2 k]; norm_num)
  let half : Fin 16 → Fin 8 := fun j => ⟨j.val / 2, by omega⟩
  let τ : Fin 16 → Fin 16 := fun j =>
    if j.val % 2 = 0 then (P (half j)).min' (hne _) else (P (half j)).max' (hne _)
  have hτmem : ∀ j, τ j ∈ P (half j) := by
    intro j; simp only [τ]; split_ifs
    · exact min'_mem _ _
    · exact max'_mem _ _
  have hhalf : ∀ j j', τ j = τ j' → half j = half j' := by
    intro j j' he
    by_contra hne'
    have := disjoint_left.1 (hPd _ _ hne') (hτmem j)
    rw [he] at this
    exact this (hτmem j')
  have hlt : ∀ k, (P k).min' (hne k) < (P k).max' (hne k) :=
    fun k => min'_lt_max'_of_card _ (by rw [hP2 k]; norm_num)
  have hτinj : Function.Injective τ := by
    intro j j' he
    have hh := hhalf j j' he
    have hh' : j.val / 2 = j'.val / 2 := congrArg Fin.val hh
    simp only [τ] at he
    rw [hh] at he
    have h1 := hlt (half j')
    apply Fin.ext
    split_ifs at he with ha hb hb
    · omega
    · rw [he] at h1; exact absurd h1 (lt_irrefl _)
    · rw [he] at h1; exact absurd h1 (lt_irrefl _)
    · omega
  let σ : Fin 16 ≃ Fin 16 := Equiv.ofBijective τ (Finite.injective_iff_bijective.1 hτinj)
  have hστ : ∀ j, σ j = τ j := fun j => rfl
  have memP : ∀ i m, i ∈ P m ↔ (σ.symm i).val / 2 = m.val := by
    intro i m
    have hi : τ (σ.symm i) = i := by rw [← hστ, Equiv.apply_symm_apply]
    constructor
    · intro him
      by_contra hne'
      have hm : half (σ.symm i) ≠ m := fun e => hne' (congrArg Fin.val e)
      have := disjoint_left.1 (hPd _ _ hm) (hτmem (σ.symm i))
      rw [hi] at this
      exact this him
    · intro he
      have e : half (σ.symm i) = m := Fin.ext he
      have := hτmem (σ.symm i)
      rwa [hi, e] at this
  let D : Fin 16 → Fin 16 → ℤ := fun c i => Mstd (σ.symm i) c
  have hDC : ∀ c, oddSet (D c) ∈ frameCode G V := by
    intro c
    by_cases hc : c.val % 2 = 0 ∧ 2 ≤ c.val
    · let k : Fin 7 := ⟨c.val / 2 - 1, by omega⟩
      have e : oddSet (D c) = P k.castSucc ∪ P k.succ := by
        ext i
        simp only [oddSet, mem_filter, mem_univ, true_and, mem_union, D, Mstd_odd, memP,
          Fin.val_castSucc, Fin.val_succ, k]
        omega
      rw [e]; exact hPC k
    · have e : oddSet (D c) = ∅ := by
        ext i
        simp only [oddSet, mem_filter, mem_univ, true_and, D, Mstd_odd, notMem_empty,
          iff_false]
        omega
      rw [e]; exact mem_frameCode.2 ⟨0, by rw [mulVec_zero, oddSet_zero]⟩
  choose y hy using fun c => frameCode_lift hVGV (D c) (hDC c)
  refine ⟨Matrix.of fun i c => y c i, ?_⟩
  ext c d
  rw [gram_entry]
  have h2 := frameN_inner hsymm hVV (y c) (y d)
  simp only [of_apply]
  change y c ⬝ᵥ (G *ᵥ y d) = _
  rw [hy, hy] at h2
  have h3 : D c ⬝ᵥ D d = (Mstdᵀ * Mstd) c d := by
    simp only [D, dotProduct, Matrix.mul_apply, transpose_apply]
    exact Equiv.sum_comp σ.symm (fun j => Mstd j c * Mstd j d)
  rw [h3, Mstd_gram, Matrix.smul_apply, smul_eq_mul] at h2
  linarith

/-! ### The `e₈ ⊕ e₈` case: an orthogonal splitting -/

lemma frame_coord_eq {G V : Matrix (Fin 16) (Fin 16) ℤ} (hsymm : Gᵀ = G) (x : Fin 16 → ℤ)
    (j : Fin 16) : ((Vᵀ * G) *ᵥ x) j = x ⬝ᵥ (G *ᵥ (fun i => V i j)) := by
  rw [sym_dot G hsymm, ← mulVec_mulVec]
  simp [mulVec, dotProduct, transpose_apply]

/-- **The `e₈ ⊕ e₈` case.** If the frame code splits along an `8`-set `S`, the lattice is the
orthogonal sum of two rank-`8` sublattices: a block Gram matrix. -/
theorem e8_case {G V : Matrix (Fin 16) (Fin 16) ℤ} (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin 16 → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (heven : ∀ i, 2 ∣ G i i)
    (hdet : G.det = 1)
    (hVGV : Vᵀ * G * V = (2 : ℤ) • (1 : Matrix (Fin 16) (Fin 16) ℤ))
    (hVV : V * Vᵀ * G = (2 : ℤ) • (1 : Matrix (Fin 16) (Fin 16) ℤ))
    (S : Finset (Fin 16)) (hS : S.card = 8)
    (hsplit : ∀ T ∈ frameCode G V, T ∩ S ∈ frameCode G V) :
    ∃ (Γ' : GramData (8 * 2)) (V' : Matrix (Fin (8 * 2)) (Fin (8 * 2)) ℤ),
      R9.IsBlockGram8 Γ'.G ∧ V'ᵀ * G * V' = Γ'.G := by
  classical
  let f : Fin 16 → Fin 16 → ℤ := fun j i => V i j
  have hff : ∀ j k, f j ⬝ᵥ (G *ᵥ f k) = if j = k then 2 else 0 := by
    intro j k
    have := gram_entry G V j k
    rw [hVGV] at this
    rw [← this, Matrix.smul_apply, one_apply, smul_eq_mul]
    split_ifs <;> simp
  have hfinj : Function.Injective f := by
    intro j k he
    by_contra hjk
    have := hff j k
    rw [if_neg hjk, he, hff k k, if_pos rfl] at this
    norm_num at this
  have hcoord : ∀ x j, ((Vᵀ * G) *ᵥ x) j = x ⬝ᵥ (G *ᵥ f j) := fun x j => frame_coord_eq hsymm x j
  -- the two halves of the frame
  let R1 := (univ.filter (· ∉ S)).image f
  let R2 := S.image f
  have hR1c : R1.card = 8 := by
    rw [card_image_of_injective _ hfinj, filter_not, card_sdiff_of_subset (by simp)]
    simp [hS]
  have hR2c : R2.card = 8 := by rw [card_image_of_injective _ hfinj, hS]
  have hroots : ∀ s ∈ R1 ∪ R2, s ⬝ᵥ (G *ᵥ s) = 2 := by
    intro s hs
    obtain ⟨j, -, rfl⟩ : ∃ j ∈ univ, f j = s := by
      rcases mem_union.1 hs with hs | hs <;> obtain ⟨j, -, rfl⟩ := mem_image.1 hs <;>
        exact ⟨j, mem_univ _, rfl⟩
    rw [hff, if_pos rfl]
  have horth : ∀ s ∈ R1 ∪ R2, ∀ t ∈ R1 ∪ R2, s ≠ t → s ⬝ᵥ (G *ᵥ t) = 0 := by
    intro s hs t ht hst
    obtain ⟨j, rfl⟩ : ∃ j, f j = s := by
      rcases mem_union.1 hs with hs | hs <;> obtain ⟨j, -, rfl⟩ := mem_image.1 hs <;>
        exact ⟨j, rfl⟩
    obtain ⟨k, rfl⟩ : ∃ k, f k = t := by
      rcases mem_union.1 ht with ht | ht <;> obtain ⟨k, -, rfl⟩ := mem_image.1 ht <;>
        exact ⟨k, rfl⟩
    rw [hff, if_neg (fun e : j = k => hst (by rw [e]))]
  obtain ⟨W1, hperp1, hspan1, -⟩ := perp_basis G hsymm hpos R1
    (fun s hs => hroots s (mem_union_left _ hs))
    (fun s hs t ht => horth s (mem_union_left _ hs) t (mem_union_left _ ht)) 8 (by omega)
  obtain ⟨W2, hperp2, hspan2, -⟩ := perp_basis G hsymm hpos R2
    (fun s hs => hroots s (mem_union_right _ hs))
    (fun s hs t ht => horth s (mem_union_right _ hs) t (mem_union_right _ ht)) 8 (by omega)
  -- perpendicularity in frame coordinates
  have perp1 : ∀ x, (∀ s ∈ R1, x ⬝ᵥ (G *ᵥ s) = 0) ↔ ∀ j, j ∉ S → ((Vᵀ * G) *ᵥ x) j = 0 := by
    intro x
    constructor
    · intro h j hj
      rw [hcoord]; exact h _ (mem_image.2 ⟨j, mem_filter.2 ⟨mem_univ _, hj⟩, rfl⟩)
    · intro h s hs
      obtain ⟨j, hj, rfl⟩ := mem_image.1 hs
      rw [← hcoord]; exact h j (mem_filter.1 hj).2
  have perp2 : ∀ x, (∀ s ∈ R2, x ⬝ᵥ (G *ᵥ s) = 0) ↔ ∀ j, j ∈ S → ((Vᵀ * G) *ᵥ x) j = 0 := by
    intro x
    constructor
    · intro h j hj
      rw [hcoord]; exact h _ (mem_image.2 ⟨j, hj, rfl⟩)
    · intro h s hs
      obtain ⟨j, hj, rfl⟩ := mem_image.1 hs
      rw [← hcoord]; exact h j hj
  have orth12 : ∀ x x', (∀ s ∈ R1, x ⬝ᵥ (G *ᵥ s) = 0) → (∀ s ∈ R2, x' ⬝ᵥ (G *ᵥ s) = 0) →
      x ⬝ᵥ (G *ᵥ x') = 0 := by
    intro x x' hx hx'
    have h2 := frameN_inner hsymm hVV x x'
    have h0 : ((Vᵀ * G) *ᵥ x) ⬝ᵥ ((Vᵀ * G) *ᵥ x') = 0 := by
      apply sum_eq_zero
      intro j _
      by_cases hj : j ∈ S
      · rw [(perp2 x').1 hx' j hj, mul_zero]
      · rw [(perp1 x).1 hx j hj, zero_mul]
    linarith
  -- the matrix of the two bases
  let V' : Matrix (Fin 16) (Fin 16) ℤ := Matrix.of fun i c =>
    if h : c.val < 8 then W1 i ⟨c.val, h⟩ else W2 i ⟨c.val - 8, by omega⟩
  have hcol1 : ∀ c : Fin 16, c.val < 8 → ∀ s ∈ R1, (fun i => V' i c) ⬝ᵥ (G *ᵥ s) = 0 := by
    intro c hc s hs
    have := hperp1 (Pi.single ⟨c.val, hc⟩ 1) s hs
    convert this using 2
    ext i; simp [V', hc, mulVec, dotProduct, Pi.single_apply]
  have hcol2 : ∀ c : Fin 16, ¬ c.val < 8 → ∀ s ∈ R2, (fun i => V' i c) ⬝ᵥ (G *ᵥ s) = 0 := by
    intro c hc s hs
    have := hperp2 (Pi.single ⟨c.val - 8, by omega⟩ 1) s hs
    convert this using 2
    ext i; simp [V', hc, mulVec, dotProduct, Pi.single_apply]
  have hV'z : ∀ z : Fin 16 → ℤ, V' *ᵥ z = W1 *ᵥ (fun a => z ⟨a.val, by omega⟩) +
      W2 *ᵥ (fun b => z ⟨b.val + 8, by omega⟩) := by
    intro z
    ext i
    simp only [mulVec, dotProduct, Pi.add_apply, V', of_apply]
    rw [show (∑ c : Fin 16, _) = ∑ c : Fin (8 + 8), _ from rfl, Fin.sum_univ_add]
    congr 1
  have hsurj : ∀ y : Fin 16 → ℤ, ∃ z, V' *ᵥ z = y := by
    intro y
    set D := (Vᵀ * G) *ᵥ y
    let D1 : Fin 16 → ℤ := fun j => if j ∈ S then D j else 0
    have hD1 : oddSet D1 = oddSet D ∩ S := by
      ext j; by_cases hj : j ∈ S <;> simp [oddSet, D1, hj]
    obtain ⟨y1, hy1⟩ := frameCode_lift hVGV D1
      (by rw [hD1]; exact hsplit _ (mem_frameCode.2 ⟨y, rfl⟩))
    have hy1p : ∀ s ∈ R1, y1 ⬝ᵥ (G *ᵥ s) = 0 := (perp1 y1).2 (fun j hj => by
      rw [hy1]; simp [D1, hj])
    have hy2p : ∀ s ∈ R2, (y - y1) ⬝ᵥ (G *ᵥ s) = 0 := (perp2 (y - y1)).2 (fun j hj => by
      rw [mulVec_sub, Pi.sub_apply, hy1]; simp [D1, hj, D])
    obtain ⟨z1, hz1⟩ := hspan1 y1 hy1p
    obtain ⟨z2, hz2⟩ := hspan2 (y - y1) hy2p
    refine ⟨fun c => if h : c.val < 8 then z1 ⟨c.val, h⟩ else z2 ⟨c.val - 8, by omega⟩, ?_⟩
    rw [hV'z]
    have e1 : (fun a : Fin 8 => (fun c : Fin 16 => if h : c.val < 8 then z1 ⟨c.val, h⟩
        else z2 ⟨c.val - 8, by omega⟩) ⟨a.val, by omega⟩) = z1 := by
      funext a; simp
    have e2 : (fun b : Fin 8 => (fun c : Fin 16 => if h : c.val < 8 then z1 ⟨c.val, h⟩
        else z2 ⟨c.val - 8, by omega⟩) ⟨b.val + 8, by omega⟩) = z2 := by
      funext b; simp
    rw [e1, e2, hz1, hz2]
    abel
  have hdet' := det_sq_eq_one_of_surj V' hsurj
  have hunit : IsUnit V'.det := IsUnit.of_mul_eq_one _ hdet'
  have hinj : ∀ z, V' *ᵥ z = 0 → z = 0 := by
    intro z hz
    have := congrArg (fun w => V'⁻¹ *ᵥ w) hz
    simp only [mulVec_mulVec, nonsing_inv_mul V' hunit, one_mulVec, mulVec_zero] at this
    exact this
  obtain ⟨hGs, hGp⟩ := gram_sub' G hsymm hpos V' (fun z z' h => by
    have := hinj (z - z') (by rw [mulVec_sub, h, sub_self])
    exact sub_eq_zero.1 this)
  let Γ' : GramData (8 * 2) :=
    { G := V'ᵀ * G * V'
      symm := hGs
      posDef := hGp
      evenDiag := fun c => by
        rw [gram_entry]; exact quad_even G hsymm heven _
      det_one := by
        rw [det_mul, det_mul, det_transpose, hdet]
        linarith }
  refine ⟨Γ', V', ?_, rfl⟩
  intro i j hij
  change (V'ᵀ * G * V') i j = 0
  rw [gram_entry]
  rcases em (i.val < 8) with hi | hi <;> rcases em (j.val < 8) with hj | hj
  · exact absurd (by omega) hij
  · exact orth12 _ _ (hcol1 i hi) (hcol2 j hj)
  · rw [sym_dot G hsymm]; exact orth12 _ _ (hcol1 j hj) (hcol2 i hi)
  · exact absurd (by omega) hij

/-! ### The root sublattice theorem -/

/-- **Every rank-16 even unimodular lattice contains a full-rank `E8 ⊕ E8` block sublattice or a
`D16` root sublattice** (`R32.RootSublattice16`). -/
theorem rootSublattice16 : R32.RootSublattice16 := by
  intro Γ
  have hsymm : Γ.Gᵀ = Γ.G := Γ.symm
  obtain ⟨S, hcard, hroots, horth⟩ :=
    exists_root_frame16 Γ.G hsymm Γ.posDef Γ.evenDiag Γ.det_one
  obtain ⟨V, hVGV, hVV⟩ := frame_matrix_of Γ.G S hcard hroots horth
  have hC := frameCode_desd hsymm Γ.evenDiag Γ.det_one hVGV hVV
  rcases hC.desd_classify with ⟨P, hP2, hPd, hPC⟩ | ⟨S8, hS8, hsplit⟩
  · exact Or.inr (d16_case hsymm hVGV hVV P hP2 hPd hPC)
  · exact Or.inl (e8_case hsymm Γ.posDef Γ.evenDiag Γ.det_one hVGV hVV S8 hS8 hsplit)

/-! ### Consequences for Statement L -/

/-- **Statement L at charge 16** (given `E8RankBound`). -/
theorem LHoldsAt_sixteen' (hE8 : R14.E8RankBound) : LHoldsAt 16 :=
  R33.LHoldsAt_sixteen_of_rootSublattice hE8 rootSublattice16

/-- Statement L holds at every charge `c < 24`. -/
theorem LHoldsAt_lt_twentyfour (hE8 : R14.E8RankBound) {c : ℕ} (hc : c < 24) : LHoldsAt c := by
  intro r hc0 h8 hr Γ L F hT
  obtain ⟨k, rfl⟩ := h8
  have hk : k = 1 ∨ k = 2 := by omega
  rcases hk with rfl | rfl
  · exact R31.LHoldsAt_eight hE8 r hc0 ⟨1, rfl⟩ hr Γ L F hT
  · exact LHoldsAt_sixteen' hE8 r hc0 ⟨2, rfl⟩ hr Γ L F hT

/-- **A minimal counterexample to Statement L has charge at least `24`.** -/
theorem minimal_charge_ge_twentyfour (hE8 : R14.E8RankBound) {c r : ℕ} {Γ : GramData c}
    {L : LiftedAction Γ.G r} {F : FixedData L} (hmin : IsMinimalLCounterexample c r Γ L F) :
    24 ≤ c := by
  by_contra h
  obtain ⟨⟨hc, h8, hr, hT, hv⟩, -, -⟩ := hmin
  have := LHoldsAt_lt_twentyfour hE8 (by omega) r hc h8 hr Γ L F hT
  omega

end B905.LatticeL.R34
