import B905L_R61_Rigid


/-!
# Round 62 (part 2): type-zero transfer to the pieces `Λ^{±S_a}` for an arbitrary element `b`

Let `L` be a lifted action on an even unimodular lattice, `a` any element, and
`Λ⁺ = Λ^{S_a}`, `Λ⁻ = Λ^{−S_a}` (R60 `plusLat`, `minusLat`). For another element `b` write
`M = Λ^{S_b}` and `M_± = Λ^± ∩ M`.

A *shift* of `b` on a sublattice `P` is a pair `(w, N)`, `N ≠ 0`, with `S_b w = w` and
`⟨w/N, x⟩ ≡ ½ β_b(x) (mod 1)` for every `x ∈ P` fixed by `S_b`, where `β_b(x)` is the phase bit
(`IsShiftOn`). By R33 `shift_typeZero`, type zero of `b` is `c − d_b + 8⟨s, s⟩ ≡ 0 (mod 8)` for a
shift `s = w/N` on the whole lattice.

* `shift_plus`, `shift_minus`: if `(w, N)` is a shift of `b` on `Λ`, then
  `(w + S_a w, 2N)` is a shift of `b` on `Λ⁺` and `(w − S_a w, 2N)` is a shift of `b` on `Λ⁻`;
  i.e. the orthogonal projections `π_± s` of the global shift are shifts on the pieces.
* `shift_norm_split`: `⟨w+S_a w, w+S_a w⟩ + ⟨w−S_a w, w−S_a w⟩ = 4⟨w, w⟩`, i.e.
  `⟨s, s⟩ = ⟨π₊ s, π₊ s⟩ + ⟨π₋ s, π₋ s⟩`.
* `rank_split`: `rank M = rank M₊ + rank M₋` (for any `ℤ`-bases of `M`, `M₊`, `M₋`); with
  `b = 0` this is `c = rank Λ⁺ + rank Λ⁻`.
* **`typeZero_transfer`** (exact anomaly additivity): with the piece anomalies
  `Ω_± = (rank Λ^± − rank M_±) + 8⟨π_± s, π_± s⟩`, computed with the projected shifts,
  `TypeZero b ⟺ Ω₊ + Ω₋ ∈ 8ℤ`. The integral form is `typeZero_transfer_int`.
* **The glue term** (`shift_diff_integral`, `anomaly_change`): any other shift `s'` of `b` on a
  piece differs from the projected one by `y = π_± s − s'` with `⟨y, M_±⟩ ⊆ ℤ`, and
  `Ω(π_± s) = Ω(s') + 8(2⟨s', y⟩ + ⟨y, y⟩)`. So, with intrinsic piece shifts `s'_±`,
  `TypeZero b ⟺ Ω(s'₊) + Ω(s'₋) + Δ₊ + Δ₋ ∈ 8ℤ` with the explicit glue terms
  `Δ_± = 8(2⟨s'_±, y_±⟩ + ⟨y_±, y_±⟩)` (`typeZero_transfer_glue`).
* Case (i) structure (`trivOnMinus_symm`): if `S_b` is trivial on `Λ^{−S_a}` then `S_a` is
  trivial on `Λ^{−S_b}` (the moved lattices of `a` and `b` are orthogonal). In that case `b` acts
  trivially on `Λ⁻`, so `rank M₋ = rank Λ⁻` and `Ω₋ = 8⟨π₋ s, π₋ s⟩` is a pure norm term
  (`typeZero_transfer_caseI`).
-/

open Matrix

namespace B905.LatticeL
namespace R62

open K11 R13 R33 R58 R60 R61

variable {c r : ℕ}

section Generic

variable {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)

lemma S_fix_plus_part (a b : Fin r → ZMod 2) {w : Fin c → ℤ} (hw : L.S b *ᵥ w = w) :
    L.S b *ᵥ (w + L.S a *ᵥ w) = w + L.S a *ᵥ w := by
  rw [Matrix.mulVec_add, Matrix.mulVec_mulVec, split_S_comm, ← Matrix.mulVec_mulVec, hw]

lemma S_fix_minus_part (a b : Fin r → ZMod 2) {w : Fin c → ℤ} (hw : L.S b *ᵥ w = w) :
    L.S b *ᵥ (w - L.S a *ᵥ w) = w - L.S a *ᵥ w := by
  rw [Matrix.mulVec_sub, Matrix.mulVec_mulVec, split_S_comm, ← Matrix.mulVec_mulVec, hw]

end Generic

section Transfer

variable (Γ : GramData c) (L : LiftedAction Γ.G r)

/-- `(w, N)` is a shift of `b` on the sublattice `P`: `N ≠ 0`, `S_b w = w`, and
`2N ∣ 2⟨w, x⟩ − N β_b(x)` for every `x ∈ P` fixed by `S_b`. -/
def IsShiftOn (b : Fin r → ZMod 2) (P : AddSubgroup (Fin c → ℤ)) (w : Fin c → ℤ) (N : ℤ) :
    Prop :=
  N ≠ 0 ∧ L.S b *ᵥ w = w ∧ ∀ x ∈ P, L.S b *ᵥ x = x →
    (2 * N) ∣ 2 * (w ⬝ᵥ (Γ.G *ᵥ x)) - N * bitOf (phase L b x)

/-- Every element has a shift on the whole lattice (R57 `exists_shift`). -/
theorem exists_shift_top (F : FixedData L) (b : Fin r → ZMod 2) :
    ∃ w N, IsShiftOn Γ L b ⊤ w N := by
  obtain ⟨w, N, hN, hfix, hcong⟩ := R57.exists_shift Γ L F b
  exact ⟨w, N, hN, hfix, fun x _ hx => hcong x hx⟩

/-- **The projected shift on `Λ⁺`.** -/
theorem shift_plus (a b : Fin r → ZMod 2) {w : Fin c → ℤ} {N : ℤ}
    (h : IsShiftOn Γ L b ⊤ w N) : IsShiftOn Γ L b (plusLat L a) (w + L.S a *ᵥ w) (2 * N) := by
  obtain ⟨hN, hw, hc⟩ := h
  refine ⟨mul_ne_zero two_ne_zero hN, S_fix_plus_part L a b hw, fun x hx hxb => ?_⟩
  have hin : (w + L.S a *ᵥ w) ⬝ᵥ (Γ.G *ᵥ x) = 2 * (w ⬝ᵥ (Γ.G *ᵥ x)) := by
    rw [add_dotProduct, inner_S_swap Γ L a, (mem_plusLat L).1 hx]; ring
  obtain ⟨k, hk⟩ := hc x (AddSubgroup.mem_top x) hxb
  exact ⟨k, by rw [hin]; linear_combination 2 * hk⟩

/-- **The projected shift on `Λ⁻`.** -/
theorem shift_minus (a b : Fin r → ZMod 2) {w : Fin c → ℤ} {N : ℤ}
    (h : IsShiftOn Γ L b ⊤ w N) : IsShiftOn Γ L b (minusLat L a) (w - L.S a *ᵥ w) (2 * N) := by
  obtain ⟨hN, hw, hc⟩ := h
  refine ⟨mul_ne_zero two_ne_zero hN, S_fix_minus_part L a b hw, fun x hx hxb => ?_⟩
  have hin : (w - L.S a *ᵥ w) ⬝ᵥ (Γ.G *ᵥ x) = 2 * (w ⬝ᵥ (Γ.G *ᵥ x)) := by
    rw [sub_dotProduct, inner_S_swap Γ L a, (mem_minusLat L).1 hx, Matrix.mulVec_neg,
      dotProduct_neg]; ring
  obtain ⟨k, hk⟩ := hc x (AddSubgroup.mem_top x) hxb
  exact ⟨k, by rw [hin]; linear_combination 2 * hk⟩

/-- `⟨S_a w, S_a w⟩ = ⟨w, w⟩`. -/
lemma norm_S (a : Fin r → ZMod 2) (w : Fin c → ℤ) :
    (L.S a *ᵥ w) ⬝ᵥ (Γ.G *ᵥ (L.S a *ᵥ w)) = w ⬝ᵥ (Γ.G *ᵥ w) := by
  rw [inner_S_swap Γ L a, split_S_S]

/-- **Norm splitting**: `⟨π₊w, π₊w⟩ + ⟨π₋w, π₋w⟩ = ⟨w, w⟩` in the form
`⟨w+S_a w, w+S_a w⟩ + ⟨w−S_a w, w−S_a w⟩ = 4⟨w, w⟩`. -/
theorem shift_norm_split (a : Fin r → ZMod 2) (w : Fin c → ℤ) :
    (w + L.S a *ᵥ w) ⬝ᵥ (Γ.G *ᵥ (w + L.S a *ᵥ w)) +
      (w - L.S a *ᵥ w) ⬝ᵥ (Γ.G *ᵥ (w - L.S a *ᵥ w)) = 4 * (w ⬝ᵥ (Γ.G *ᵥ w)) := by
  simp only [Matrix.mulVec_add, Matrix.mulVec_sub, add_dotProduct, sub_dotProduct,
    dotProduct_add, dotProduct_sub, norm_S Γ L a]
  ring

end Transfer

/-! ### Rank additivity over the split -/

section Rank

variable {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)

/-- `U` is a `ℤ`-basis (as columns) of the sublattice `{x ∈ P : S_b x = x}`. -/
structure FixBasis (b : Fin r → ZMod 2) (P : AddSubgroup (Fin c → ℤ)) (d : ℕ) where
  U : Matrix (Fin c) (Fin d) ℤ
  mem : ∀ y, U *ᵥ y ∈ P
  fix : ∀ y, L.S b *ᵥ (U *ᵥ y) = U *ᵥ y
  span : ∀ x ∈ P, L.S b *ᵥ x = x → ∃ y, U *ᵥ y = x
  indep : Function.Injective U.mulVec

/-- The fixed data of `b` give a `FixBasis` of `Λ^{S_b}` (`P = ⊤`). -/
def FixBasis.ofFixedData (F : FixedData L) (b : Fin r → ZMod 2) : FixBasis L b ⊤ (F.d b) where
  U := F.U b
  mem _ := AddSubgroup.mem_top _
  fix y := by
    have h := congrArg (fun M => M *ᵥ y) (F.U_fixed b)
    simp only [Matrix.sub_mul, Matrix.one_mul, Matrix.zero_mulVec, Matrix.sub_mulVec] at h
    rw [Matrix.mulVec_mulVec]
    exact sub_eq_zero.1 h
  span x _ hx := F.U_spans b x (by rw [Matrix.sub_mulVec, Matrix.one_mulVec, hx, sub_self])
  indep := F.U_indep b

lemma linIndep_card_le {ι : Type*} [Fintype ι] {n : ℕ} {y : ι → Fin n → ℤ}
    (h : LinearIndependent ℤ y) : Fintype.card ι ≤ n := by
  have := h.fintype_card_le_finrank
  rwa [Module.finrank_fin_fun] at this

lemma sum_mulVec_single {m : ℕ} (U : Matrix (Fin c) (Fin m) ℤ) (l : Fin m → ℤ) :
    ∑ j, l j • (U *ᵥ Pi.single j 1) = U *ᵥ l := by
  conv_rhs => rw [show l = ∑ j, l j • (Pi.single j 1 : Fin m → ℤ) by
    funext i; simp [Finset.sum_apply, Pi.single_apply]]
  rw [Matrix.mulVec_sum]
  simp_rw [Matrix.mulVec_smul]

/-- **Rank additivity**: `rank Λ^{S_b} = rank (Λ⁺)^{S_b} + rank (Λ⁻)^{S_b}`. -/
theorem rank_split (a b : Fin r → ZMod 2) {d dp dm : ℕ} (U : FixBasis L b ⊤ d)
    (Up : FixBasis L b (plusLat L a) dp) (Um : FixBasis L b (minusLat L a) dm) :
    d = dp + dm := by
  classical
  apply le_antisymm
  · -- `2 U e_i = Up zp_i + Um zm_i`
    have hsplit : ∀ i : Fin d, ∃ zp zm, (2 : ℤ) • (U.U *ᵥ Pi.single i 1) =
        Up.U *ᵥ zp + Um.U *ᵥ zm := by
      intro i
      set x := U.U *ᵥ Pi.single i 1
      obtain ⟨h2, hp, hm⟩ := two_smul_split L a x
      have hxb : L.S b *ᵥ x = x := U.fix _
      obtain ⟨zp, hzp⟩ := Up.span _ hp (S_fix_plus_part L a b hxb)
      obtain ⟨zm, hzm⟩ := Um.span _ hm (S_fix_minus_part L a b hxb)
      exact ⟨zp, zm, by rw [h2, hzp, hzm]⟩
    choose zp zm hz using hsplit
    let z : Fin d → (Fin (dp + dm) → ℤ) := fun i => Fin.append (zp i) (zm i)
    have hind : LinearIndependent ℤ z := by
      rw [Fintype.linearIndependent_iff]
      intro l hl
      have hp : ∑ i, l i • zp i = 0 := by
        funext j
        have := congrFun hl (Fin.castAdd dm j)
        simpa [z, Finset.sum_apply, Fin.append_left] using this
      have hm : ∑ i, l i • zm i = 0 := by
        funext j
        have := congrFun hl (Fin.natAdd dp j)
        simpa [z, Finset.sum_apply, Fin.append_right] using this
      have key : (2 : ℤ) • (U.U *ᵥ l) = 0 := by
        rw [← sum_mulVec_single, Finset.smul_sum]
        simp_rw [smul_comm (2 : ℤ) (l _), hz, smul_add, Finset.sum_add_distrib,
          ← Matrix.mulVec_smul, ← Matrix.mulVec_sum, hp, hm, Matrix.mulVec_zero, add_zero]
      have hUl : U.U *ᵥ l = 0 := by
        funext i
        have := congrFun key i
        simp only [Pi.smul_apply, smul_eq_mul, Pi.zero_apply] at this ⊢
        omega
      have : l = 0 := U.indep (by rw [hUl, Matrix.mulVec_zero])
      intro i; rw [this]; rfl
    simpa using linIndep_card_le hind
  · -- columns of `Up`, `Um` are fixed, hence `U y_j`
    have hp : ∀ j : Fin dp, ∃ y, U.U *ᵥ y = Up.U *ᵥ Pi.single j 1 :=
      fun j => U.span _ (AddSubgroup.mem_top _) (Up.fix _)
    have hm : ∀ j : Fin dm, ∃ y, U.U *ᵥ y = Um.U *ᵥ Pi.single j 1 :=
      fun j => U.span _ (AddSubgroup.mem_top _) (Um.fix _)
    choose yp hyp using hp
    choose ym hym using hm
    let y : Fin dp ⊕ Fin dm → (Fin d → ℤ) := Sum.elim yp ym
    have hind : LinearIndependent ℤ y := by
      rw [Fintype.linearIndependent_iff]
      intro l hl
      have h1 : U.U *ᵥ (∑ j, l j • y j) = 0 := by rw [hl, Matrix.mulVec_zero]
      rw [Fintype.sum_sum_type, Matrix.mulVec_add, Matrix.mulVec_sum, Matrix.mulVec_sum] at h1
      simp only [y, Sum.elim_inl, Sum.elim_inr, Matrix.mulVec_smul, hyp, hym] at h1
      rw [sum_mulVec_single Up.U (fun j => l (Sum.inl j)),
        sum_mulVec_single Um.U (fun j => l (Sum.inr j))] at h1
      have hmem : Up.U *ᵥ (fun j => l (Sum.inl j)) ∈ minusLat L a := by
        have : Up.U *ᵥ (fun j => l (Sum.inl j)) = -(Um.U *ᵥ (fun j => l (Sum.inr j))) :=
          eq_neg_of_add_eq_zero_left h1
        rw [this]; exact neg_mem (Um.mem _)
      have h0 := plusLat_inf_minusLat L a (Up.mem _) hmem
      have h0' : Um.U *ᵥ (fun j => l (Sum.inr j)) = 0 := by rw [h0, zero_add] at h1; exact h1
      have lp : (fun j => l (Sum.inl j)) = 0 := Up.indep (by rw [h0, Matrix.mulVec_zero])
      have lm : (fun j => l (Sum.inr j)) = 0 := Um.indep (by rw [h0', Matrix.mulVec_zero])
      rintro (j | j)
      · exact congrFun lp j
      · exact congrFun lm j
    simpa using linIndep_card_le hind

/-- The identity matrix is a `FixBasis` of the whole lattice for `b = 0`. -/
def FixBasis.top0 : FixBasis L 0 ⊤ c where
  U := 1
  mem _ := AddSubgroup.mem_top _
  fix y := by rw [L.S_zero, Matrix.one_mulVec]
  span x _ _ := ⟨x, Matrix.one_mulVec x⟩
  indep x y h := by simpa using h

/-- A `ℤ`-basis of `Λ^{±S_a}` is a `FixBasis` of the piece for `b = 0`. -/
def FixBasis.piece0 (P : AddSubgroup (Fin c → ℤ)) {m : ℕ} (V : Matrix (Fin c) (Fin m) ℤ)
    (hmem : ∀ y, V *ᵥ y ∈ P) (hspan : ∀ x ∈ P, ∃ y, V *ᵥ y = x)
    (hind : Function.Injective V.mulVec) : FixBasis L 0 P m where
  U := V
  mem := hmem
  fix y := by rw [L.S_zero, Matrix.one_mulVec]
  span x hx _ := hspan x hx
  indep := hind

/-- `c = rank Λ⁺ + rank Λ⁻`. -/
theorem rank_split_top (a : Fin r → ZMod 2) {cp cm : ℕ} (Vp : FixBasis L 0 (plusLat L a) cp)
    (Vm : FixBasis L 0 (minusLat L a) cm) : c = cp + cm :=
  rank_split L a 0 (FixBasis.top0 L) Vp Vm

end Rank

/-! ### The transfer -/

section Main

variable (Γ : GramData c) (L : LiftedAction Γ.G r)

/-- **Type-zero transfer, integral form.** Let `(w, N)` be a shift of `b` on `Λ`, `w₊ = w + S_a w`,
`w₋ = w − S_a w`, and let `Λ^±` have rank `c_±` and `(Λ^±)^{S_b}` rank `d_±`. Then
`TypeZero b ⟺ 8(2N)² ∣ A₊ + A₋` with `A_± = (2N)²(c_± − d_±) + 8⟨w_±, w_±⟩`, the
anomalies of the restrictions of `b` to the two pieces computed with the projected shifts
`(w_±, 2N)` (which are shifts on the pieces by `shift_plus`, `shift_minus`). -/
theorem typeZero_transfer_int (F : FixedData L) (a b : Fin r → ZMod 2) {w : Fin c → ℤ} {N : ℤ}
    (hs : IsShiftOn Γ L b ⊤ w N) {cp cm dp dm : ℕ} (Vp : FixBasis L 0 (plusLat L a) cp)
    (Vm : FixBasis L 0 (minusLat L a) cm) (Up : FixBasis L b (plusLat L a) dp)
    (Um : FixBasis L b (minusLat L a) dm) :
    TypeZero F b ↔ (8 * (2 * N) ^ 2) ∣
      ((2 * N) ^ 2 * ((cp : ℤ) - dp) +
          8 * ((w + L.S a *ᵥ w) ⬝ᵥ (Γ.G *ᵥ (w + L.S a *ᵥ w)))) +
        ((2 * N) ^ 2 * ((cm : ℤ) - dm) +
          8 * ((w - L.S a *ᵥ w) ⬝ᵥ (Γ.G *ᵥ (w - L.S a *ᵥ w)))) := by
  obtain ⟨hN, hfix, hcong⟩ := hs
  have hc := rank_split_top L a Vp Vm
  have hd := rank_split L a b (FixBasis.ofFixedData L F b) Up Um
  rw [(shift_typeZero Γ L F b w N hN hfix (fun x hx => hcong x (AddSubgroup.mem_top x) hx)).1]
  have key : ((2 * N) ^ 2 * ((cp : ℤ) - dp) +
          8 * ((w + L.S a *ᵥ w) ⬝ᵥ (Γ.G *ᵥ (w + L.S a *ᵥ w)))) +
        ((2 * N) ^ 2 * ((cm : ℤ) - dm) +
          8 * ((w - L.S a *ᵥ w) ⬝ᵥ (Γ.G *ᵥ (w - L.S a *ᵥ w)))) =
      4 * (N ^ 2 * ((c : ℤ) - F.d b) + 8 * (w ⬝ᵥ (Γ.G *ᵥ w))) := by
    have hn := shift_norm_split Γ L a w
    have hc' : (c : ℤ) = cp + cm := by exact_mod_cast hc
    have hd' : (F.d b : ℤ) = dp + dm := by exact_mod_cast hd
    rw [hc', hd']
    linear_combination 8 * hn
  rw [key, show 8 * (2 * N) ^ 2 = 4 * (8 * N ^ 2) by ring,
    mul_dvd_mul_iff_left (by norm_num : (4 : ℤ) ≠ 0)]

/-- The rational anomaly `Ω = (n − d) + 8⟨s, s⟩` of an element on a piece of rank `n` whose fixed
sublattice has rank `d`, with shift `s = w/N`. -/
noncomputable def pieceAnom (n d : ℕ) (w : Fin c → ℤ) (N : ℤ) : ℚ :=
  ((n : ℚ) - d) + 8 * ((w ⬝ᵥ (Γ.G *ᵥ w) : ℤ) : ℚ) / ((N : ℚ) ^ 2)

/-- **Type-zero transfer (exact anomaly additivity).** `TypeZero b ⟺ Ω₊ + Ω₋ ∈ 8ℤ`, where
`Ω_± = (rank Λ^± − rank (Λ^±)^{S_b}) + 8⟨π_± s, π_± s⟩` are the anomalies of `b` on the pieces,
computed with the projections `π_± s` of a global shift `s` of `b`. -/
theorem typeZero_transfer (F : FixedData L) (a b : Fin r → ZMod 2) {w : Fin c → ℤ} {N : ℤ}
    (hs : IsShiftOn Γ L b ⊤ w N) {cp cm dp dm : ℕ} (Vp : FixBasis L 0 (plusLat L a) cp)
    (Vm : FixBasis L 0 (minusLat L a) cm) (Up : FixBasis L b (plusLat L a) dp)
    (Um : FixBasis L b (minusLat L a) dm) :
    TypeZero F b ↔ ∃ k : ℤ, pieceAnom Γ cp dp (w + L.S a *ᵥ w) (2 * N) +
      pieceAnom Γ cm dm (w - L.S a *ᵥ w) (2 * N) = 8 * k := by
  have hN : N ≠ 0 := hs.1
  rw [typeZero_transfer_int Γ L F a b hs Vp Vm Up Um]
  have hN2 : ((2 * N : ℤ) : ℚ) ^ 2 ≠ 0 := by
    have : ((2 * N : ℤ) : ℚ) ≠ 0 := by exact_mod_cast mul_ne_zero two_ne_zero hN
    positivity
  set X : ℤ := ((2 * N) ^ 2 * ((cp : ℤ) - dp) +
          8 * ((w + L.S a *ᵥ w) ⬝ᵥ (Γ.G *ᵥ (w + L.S a *ᵥ w)))) +
        ((2 * N) ^ 2 * ((cm : ℤ) - dm) +
          8 * ((w - L.S a *ᵥ w) ⬝ᵥ (Γ.G *ᵥ (w - L.S a *ᵥ w)))) with hX
  have hsum : pieceAnom Γ cp dp (w + L.S a *ᵥ w) (2 * N) +
      pieceAnom Γ cm dm (w - L.S a *ᵥ w) (2 * N) = (X : ℚ) / ((2 * N : ℤ) : ℚ) ^ 2 := by
    unfold pieceAnom
    rw [hX]; push_cast
    field_simp
  rw [hsum]
  constructor
  · rintro ⟨k, hk⟩
    refine ⟨k, ?_⟩
    rw [div_eq_iff hN2, hk]; push_cast; ring
  · rintro ⟨k, hk⟩
    refine ⟨k, ?_⟩
    rw [div_eq_iff hN2] at hk
    have : (X : ℚ) = ((8 * (2 * N) ^ 2 * k : ℤ) : ℚ) := by rw [hk]; push_cast; ring
    exact_mod_cast this

/-! ### The glue term -/

/-- Two shifts of `b` on the same sublattice differ by a vector with integral pairing against the
fixed vectors: `N₁N₂ ∣ N₂⟨w₁, x⟩ − N₁⟨w₂, x⟩`, i.e. `⟨w₁/N₁ − w₂/N₂, x⟩ ∈ ℤ`. -/
theorem shift_diff_integral (b : Fin r → ZMod 2) (P : AddSubgroup (Fin c → ℤ))
    {w₁ w₂ : Fin c → ℤ} {N₁ N₂ : ℤ} (h₁ : IsShiftOn Γ L b P w₁ N₁)
    (h₂ : IsShiftOn Γ L b P w₂ N₂) (x : Fin c → ℤ) (hx : x ∈ P) (hxb : L.S b *ᵥ x = x) :
    (N₁ * N₂) ∣ N₂ * (w₁ ⬝ᵥ (Γ.G *ᵥ x)) - N₁ * (w₂ ⬝ᵥ (Γ.G *ᵥ x)) := by
  obtain ⟨k₁, hk₁⟩ := h₁.2.2 x hx hxb
  obtain ⟨k₂, hk₂⟩ := h₂.2.2 x hx hxb
  refine ⟨k₁ - k₂, ?_⟩
  have : 2 * (N₂ * (w₁ ⬝ᵥ (Γ.G *ᵥ x)) - N₁ * (w₂ ⬝ᵥ (Γ.G *ᵥ x))) =
      2 * (N₁ * N₂ * (k₁ - k₂)) := by linear_combination N₂ * hk₁ - N₁ * hk₂
  linarith

/-- **Change of shift on a piece**: `Ω(s₁) = Ω(s₂) + 8(2⟨s₂, y⟩ + ⟨y, y⟩)` with `y = s₁ − s₂`
(here `s_i = w_i/N_i`, and the pairing is written out). -/
theorem anomaly_change (n d : ℕ) (w₁ w₂ : Fin c → ℤ) {N₁ N₂ : ℤ} (h₁ : N₁ ≠ 0) (h₂ : N₂ ≠ 0) :
    pieceAnom Γ n d w₁ N₁ = pieceAnom Γ n d w₂ N₂ +
      8 * (2 * (((N₂ • w₁ - N₁ • w₂) ⬝ᵥ (Γ.G *ᵥ w₂) : ℤ) : ℚ) / ((N₁ : ℚ) * N₂ ^ 2) +
        (((N₂ • w₁ - N₁ • w₂) ⬝ᵥ (Γ.G *ᵥ (N₂ • w₁ - N₁ • w₂)) : ℤ) : ℚ) /
          ((N₁ : ℚ) ^ 2 * N₂ ^ 2)) := by
  unfold pieceAnom
  have q1 : (N₁ : ℚ) ≠ 0 := by exact_mod_cast h₁
  have q2 : (N₂ : ℚ) ≠ 0 := by exact_mod_cast h₂
  simp only [Matrix.mulVec_sub, Matrix.mulVec_smul, sub_dotProduct, dotProduct_sub,
    smul_dotProduct, dotProduct_smul, smul_eq_mul]
  have hsym : w₂ ⬝ᵥ (Γ.G *ᵥ w₁) = w₁ ⬝ᵥ (Γ.G *ᵥ w₂) := R33.dot_G_comm Γ w₂ w₁
  rw [hsym]
  push_cast
  field_simp
  ring

/-- **Transfer with intrinsic piece shifts and explicit glue terms.** If `(w'_±, N'_±)` are any
shifts of `b` on the pieces, then `TypeZero b ⟺ Ω(w'₊) + Ω(w'₋) + Δ₊ + Δ₋ ∈ 8ℤ`, where
`Δ_± = Ω(π_± s) − Ω(s'_±)` is given explicitly by `anomaly_change` and the difference
`π_± s − s'_±` pairs integrally with the fixed vectors of the piece (`shift_diff_integral`). -/
theorem typeZero_transfer_glue (F : FixedData L) (a b : Fin r → ZMod 2) {w : Fin c → ℤ} {N : ℤ}
    (hs : IsShiftOn Γ L b ⊤ w N) {cp cm dp dm : ℕ} (Vp : FixBasis L 0 (plusLat L a) cp)
    (Vm : FixBasis L 0 (minusLat L a) cm) (Up : FixBasis L b (plusLat L a) dp)
    (Um : FixBasis L b (minusLat L a) dm) {wp wm : Fin c → ℤ} {Np Nm : ℤ}
    (hp : IsShiftOn Γ L b (plusLat L a) wp Np) (hm : IsShiftOn Γ L b (minusLat L a) wm Nm) :
    (TypeZero F b ↔ ∃ k : ℤ, pieceAnom Γ cp dp wp Np + pieceAnom Γ cm dm wm Nm +
      (pieceAnom Γ cp dp (w + L.S a *ᵥ w) (2 * N) - pieceAnom Γ cp dp wp Np) +
      (pieceAnom Γ cm dm (w - L.S a *ᵥ w) (2 * N) - pieceAnom Γ cm dm wm Nm) = 8 * k) ∧
    (∀ x ∈ plusLat L a, L.S b *ᵥ x = x → (2 * N * Np) ∣
      Np * ((w + L.S a *ᵥ w) ⬝ᵥ (Γ.G *ᵥ x)) - 2 * N * (wp ⬝ᵥ (Γ.G *ᵥ x))) ∧
    (∀ x ∈ minusLat L a, L.S b *ᵥ x = x → (2 * N * Nm) ∣
      Nm * ((w - L.S a *ᵥ w) ⬝ᵥ (Γ.G *ᵥ x)) - 2 * N * (wm ⬝ᵥ (Γ.G *ᵥ x))) := by
  refine ⟨?_, fun x hx hxb => shift_diff_integral Γ L b _ (shift_plus Γ L a b hs) hp x hx hxb,
    fun x hx hxb => shift_diff_integral Γ L b _ (shift_minus Γ L a b hs) hm x hx hxb⟩
  rw [typeZero_transfer Γ L F a b hs Vp Vm Up Um]
  constructor <;> rintro ⟨k, hk⟩ <;> exact ⟨k, by linarith⟩

end Main

/-! ### Case (i): symmetry and the transfer -/

section CaseI

variable {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)

/-- **Case (i) is symmetric**: if `S_b` is trivial on `Λ^{−S_a}` then `S_a` is trivial on
`Λ^{−S_b}`. -/
theorem trivOnMinus_symm {a b : Fin r → ZMod 2} (h : TrivOnMinus L a b) : TrivOnMinus L b a := by
  intro x hx
  have hy : x - L.S a *ᵥ x ∈ minusLat L a := (two_smul_split L a x).2.2
  have h1 := h _ hy
  have hxb : L.S b *ᵥ x = -x := (mem_minusLat L).1 hx
  have h2 : L.S b *ᵥ (x - L.S a *ᵥ x) = -(x - L.S a *ᵥ x) := by
    rw [Matrix.mulVec_sub, Matrix.mulVec_mulVec, split_S_comm, ← Matrix.mulVec_mulVec, hxb,
      Matrix.mulVec_neg]; abel
  rw [h2] at h1
  have h3 : x - L.S a *ᵥ x = 0 := by
    funext i
    have := congrFun h1 i
    simp only [Pi.neg_apply, Pi.zero_apply] at this ⊢
    omega
  exact (sub_eq_zero.1 h3).symm

/-- In case (i) the moved lattices are orthogonal in the strong sense `Λ^{−S_a} ⊆ Λ^{S_b}`. -/
theorem minus_le_plus_of_triv {a b : Fin r → ZMod 2} (h : TrivOnMinus L a b) {x : Fin c → ℤ}
    (hx : x ∈ minusLat L a) : x ∈ plusLat L b := h x hx

/-- In case (i), a `ℤ`-basis of `Λ⁻` is a basis of the fixed sublattice of `b` in `Λ⁻`. -/
def FixBasis.ofTriv {a b : Fin r → ZMod 2} (h : TrivOnMinus L a b) {m : ℕ}
    (V : FixBasis L 0 (minusLat L a) m) : FixBasis L b (minusLat L a) m where
  U := V.U
  mem := V.mem
  fix y := h _ (V.mem y)
  span x hx _ := V.span x hx (by rw [L.S_zero, Matrix.one_mulVec])
  indep := V.indep

end CaseI

section CaseIMain

variable (Γ : GramData c) (L : LiftedAction Γ.G r)

/-- **Transfer in case (i).** If `S_b` is trivial on `Λ^{−S_a}`, the minus piece contributes only the
norm of the projected shift: `TypeZero b ⟺ Ω₊ + 8⟨π₋ s, π₋ s⟩ ∈ 8ℤ`. -/
theorem typeZero_transfer_caseI (F : FixedData L) (a b : Fin r → ZMod 2)
    (htriv : TrivOnMinus L a b) {w : Fin c → ℤ} {N : ℤ}
    (hs : IsShiftOn Γ L b ⊤ w N) {cp cm dp : ℕ} (Vp : FixBasis L 0 (plusLat L a) cp)
    (Vm : FixBasis L 0 (minusLat L a) cm) (Up : FixBasis L b (plusLat L a) dp) :
    TypeZero F b ↔ ∃ k : ℤ, pieceAnom Γ cp dp (w + L.S a *ᵥ w) (2 * N) +
      8 * (((w - L.S a *ᵥ w) ⬝ᵥ (Γ.G *ᵥ (w - L.S a *ᵥ w)) : ℤ) : ℚ) / ((2 * N : ℤ) : ℚ) ^ 2 =
        8 * k := by
  rw [typeZero_transfer Γ L F a b hs Vp Vm Up (FixBasis.ofTriv L htriv Vm)]
  unfold pieceAnom
  simp only [sub_self, zero_add]

/-- `Λ^{S_a} ⊥ Λ^{−S_a}`. -/
theorem inner_plus_minus (a : Fin r → ZMod 2) {p q : Fin c → ℤ} (hp : p ∈ plusLat L a)
    (hq : q ∈ minusLat L a) : p ⬝ᵥ (Γ.G *ᵥ q) = 0 := by
  have h := inner_S_swap Γ L a p q
  rw [(mem_plusLat L).1 hp, (mem_minusLat L).1 hq, Matrix.mulVec_neg, dotProduct_neg] at h
  linarith

/-- **Transfer for toral elements (no glue term).** If `S_k = 1` with toral vector `v`
(`G v = τ_k`), then `v = p + q` with `p = (v + S_a v)/2 ∈ Λ^{S_a}` and `q ∈ Λ^{−S_a}` integral, and
`TypeZero k ⟺ 4 ∣ ⟨p, p⟩ + ⟨q, q⟩`. The restrictions of `k` to the pieces are toral with toral
vectors `p`, `q`; their individual anomalies `2⟨p,p⟩`, `2⟨q,q⟩ (mod 8)` are only constrained in
sum, so the pieces need not be type zero individually. -/
theorem toral_transfer (F : FixedData L) (a k : Fin r → ZMod 2) (hk : L.S k = 1)
    (v : Fin c → ℤ) (hv : Γ.G *ᵥ v = fun i => topBit (L.t k i)) :
    ∃ p q : Fin c → ℤ, v = p + q ∧ p ∈ plusLat L a ∧ q ∈ minusLat L a ∧
      (TypeZero F k ↔ (4 : ℤ) ∣ p ⬝ᵥ (Γ.G *ᵥ p) + q ⬝ᵥ (Γ.G *ᵥ q)) := by
  obtain ⟨p, hp⟩ := toral_half_exists Γ L a k hk v hv
  have hpfix := half_fixed Γ L a v p hp
  have hq : v - p ∈ minusLat L a := by
    rw [mem_minusLat]
    have hSv : L.S a *ᵥ v = (2 : ℤ) • p - v := by rw [← hp]; abel
    rw [Matrix.mulVec_sub, hSv, hpfix, two_smul]; abel
  refine ⟨p, v - p, by abel, hpfix, hq, ?_⟩
  have h0 : v + L.S 0 *ᵥ v = (2 : ℤ) • v := by rw [L.S_zero, Matrix.one_mulVec, two_smul]
  have hiff := typeZero_coset_iff Γ L F 0 k hk v hv v h0 (typeZero_zero Γ L F)
  rw [add_zero, phase_zero_elem, bitOf_zero', mul_zero, add_zero] at hiff
  rw [hiff]
  have horth := inner_plus_minus Γ L a hpfix hq
  have horth' : (v - p) ⬝ᵥ (Γ.G *ᵥ p) = 0 := by
    rw [R33.dot_G_comm]; exact horth
  have e : v ⬝ᵥ (Γ.G *ᵥ v) = p ⬝ᵥ (Γ.G *ᵥ p) + (v - p) ⬝ᵥ (Γ.G *ᵥ (v - p)) := by
    have hv' : v = p + (v - p) := by abel
    conv_lhs => rw [hv']
    rw [Matrix.mulVec_add, add_dotProduct, dotProduct_add, dotProduct_add, horth, horth']
    ring
  rw [e]

end CaseIMain

end R62
end B905.LatticeL
