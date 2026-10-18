import B905L_R8_Transport

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 8 (continued): assembling peeling, transport and the projected cut
-/

open Matrix

namespace B905.LatticeL
namespace R8

open K11

variable {c r : ℕ}

/-! ### Orbit counting for any multiplicative map on `F₂^r` -/

lemma card_range_mul_card_ker {M : Type*} [Monoid M] (f : (Fin r → ZMod 2) → M) (h0 : f 0 = 1)
    (hadd : ∀ a b, f (a + b) = f a * f b) :
    2 ^ r = Nat.card {a // f a = 1} * Nat.card (Set.range f) := by
  classical
  have h1 : (Finset.univ : Finset (Fin r → ZMod 2)).card = 2 ^ r := by
    rw [Finset.card_univ, Fintype.card_fun, ZMod.card, Fintype.card_fin]
  have hK : Nat.card {a // f a = 1} = (Finset.univ.filter (fun a => f a = 1)).card := by
    rw [Nat.card_eq_fintype_card, Fintype.card_subtype]
  have hI : Nat.card (Set.range f) = (Finset.univ.image f).card := by
    rw [Nat.card_eq_card_toFinset, Set.toFinset_range]
  have hfib : ∀ x ∈ Finset.univ.image f,
      (Finset.univ.filter (fun a => f a = x)).card =
        (Finset.univ.filter (fun a => f a = 1)).card := by
    intro x hx
    obtain ⟨a0, _, rfl⟩ := Finset.mem_image.1 hx
    have hsq : f a0 * f a0 = 1 := by rw [← hadd, add_self_fun, h0]
    apply Finset.card_nbij' (fun a => a0 + a) (fun a => a0 + a)
    · intro a ha
      simp only [Finset.coe_filter, Finset.mem_univ, true_and, Set.mem_setOf_eq] at ha ⊢
      rw [hadd, ha, hsq]
    · intro a ha
      simp only [Finset.coe_filter, Finset.mem_univ, true_and, Set.mem_setOf_eq] at ha ⊢
      rw [hadd, ha, mul_one]
    · intro a _
      show a0 + (a0 + a) = a
      rw [← add_assoc, add_self_fun, zero_add]
    · intro a _
      show a0 + (a0 + a) = a
      rw [← add_assoc, add_self_fun, zero_add]
  rw [← h1, Finset.card_eq_sum_card_image f Finset.univ, Finset.sum_congr rfl hfib,
    Finset.sum_const, smul_eq_mul, hK, hI, mul_comm]

/-! ### The isometric and toral parts of the image on the first summand -/

variable {n m : ℕ}

/-- `A_U^iso = {a | S_a is the identity on the first summand}`; it contains `A_U = trivU`.
The isometric image rank on the first summand is `b_U = r − dim A_U^iso` and the toral image
rank on it is `k_U = dim A_U^iso − dim A_U`; so `r_U = b_U + k_U`. -/
def isoU (n m : ℕ) {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ} (L : LiftedAction G r)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a)) : Submodule (ZMod 2) (Fin r → ZMod 2) where
  carrier := {a | subU n m n m (L.S a) = 1}
  zero_mem' := by show subU n m n m (L.S 0) = 1; rw [L.S_zero, subU_one]
  add_mem' := by
    intro a b ha hb
    show subU n m n m (L.S (a + b)) = 1
    rw [L.S_add, subU_mul _ _ (hS a), ha, hb, Matrix.one_mul]
  smul_mem' := by
    intro x a ha
    rcases (show ∀ k : ZMod 2, k = 0 ∨ k = 1 by decide) x with rfl | rfl
    · rw [zero_smul]; show subU n m n m (L.S 0) = 1; rw [L.S_zero, subU_one]
    · rw [one_smul]; exact ha

lemma trivU_le_isoU {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ} (L : LiftedAction G r)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a)) : trivU n m L hS ≤ isoU n m L hS :=
  fun _ ha => ha.1

/-- `|{S_a restricted to the first summand}| · 2^{dim A_U^iso} = 2^r`. -/
lemma card_isoImage {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ} (L : LiftedAction G r)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a)) :
    Nat.card (Set.range fun a => subU n m n m (L.S a)) *
      2 ^ Module.finrank (ZMod 2) (isoU n m L hS) = 2 ^ r := by
  have h := card_range_mul_card_ker (fun a => subU n m n m (L.S a))
    (by rw [L.S_zero, subU_one]) (fun a b => by rw [L.S_add, subU_mul _ _ (hS a)])
  have hk : Nat.card {a // subU n m n m (L.S a) = 1} =
      2 ^ Module.finrank (ZMod 2) (isoU n m L hS) := by
    have := Module.natCard_eq_pow_finrank (K := ZMod 2) (V := isoU n m L hS)
    rw [Nat.card_zmod] at this
    rw [← this]
    rfl
  rw [h, hk, mul_comm]

/-! ### The transport hypotheses, stated precisely -/

/-- **(T) for the projected cut, in the form needed by K12.** For the projector `e`, there is a
transported vertex `Γ' = U ⊥ R` (block-diagonal Gram matrix, `U = ℤ^n` even unimodular of rank
`n`, `R = ℤ^m`), carrying a full lifted action of the **same rank** `r` with fixed-lattice data,
all nonzero elements of type zero, both summands invariant, and whose isometric image on `U`
has the same size as the image of the original action on `e(ℚ^c)`. -/
def CutTransport (Γ : GramData c) (L : LiftedAction Γ.G r) (e : Matrix (Fin c) (Fin c) ℚ)
    (n m : ℕ) : Prop :=
  ∃ (Γ' : GramData (n + m)) (L' : LiftedAction Γ'.G r) (F' : FixedData L'),
    IsBlockDiag n m n m Γ'.G ∧ (∀ a, IsBlockDiag n m n m (L'.S a)) ∧
    (∀ a, a ≠ 0 → TypeZero F' a) ∧
    Nat.card (Set.range fun a => subU n m n m (L'.S a)) =
      Nat.card (Set.range fun a => qm (L.S a) * e)

/-- `CutTransport` together with K12's implicit toral bound on `U`: the toral part of the
image on `U` has rank at most `n/2`, i.e. `2 (dim A_U^iso − dim A_U) ≤ n`. -/
def CutTransportTor (Γ : GramData c) (L : LiftedAction Γ.G r) (e : Matrix (Fin c) (Fin c) ℚ)
    (n m : ℕ) : Prop :=
  ∃ (Γ' : GramData (n + m)) (L' : LiftedAction Γ'.G r)
    (F' : FixedData L') (hS' : ∀ a, IsBlockDiag n m n m (L'.S a)),
    IsBlockDiag n m n m Γ'.G ∧ (∀ a, a ≠ 0 → TypeZero F' a) ∧
    Nat.card (Set.range fun a => subU n m n m (L'.S a)) =
      Nat.card (Set.range fun a => qm (L.S a) * e) ∧
    2 * (Module.finrank (ZMod 2) (isoU n m L' hS') - Module.finrank (ZMod 2) (trivU n m L' hS'))
      ≤ n

/-- **Projected cut, corrected form (proved from (T) and (P)).** At a charge-minimal, rank-maximal
counterexample, any transported vertex `U ⊥ R` (with `0 < n < c`, `8 ∣ n`) has image rank on `U`
(toral plus isometric) `r_U` with `8 r ≤ 5 (c − n) + 8 r_U`; in particular `8 r_U > 5 n`, i.e.
`r_U ≥ 5n/8 + s`. -/
theorem cut_image_rank_of_transport {Γ : GramData c} {L : LiftedAction Γ.G r} {F : FixedData L}
    (hmin : IsMinimalLCounterexample c r Γ L F) (hnm : n + m = c) (hn : 0 < n) (hm : 0 < m)
    (h8n : 8 ∣ n) (Γ' : GramData (n + m)) (hG' : IsBlockDiag n m n m Γ'.G)
    (L' : LiftedAction Γ'.G r) (F' : FixedData L') (hS' : ∀ a, IsBlockDiag n m n m (L'.S a))
    (hT' : ∀ a, a ≠ 0 → TypeZero F' a) :
    8 * r ≤ 5 * m + 8 * (r - Module.finrank (ZMod 2) (trivU n m L' hS')) ∧
    5 * n < 8 * (r - Module.finrank (ZMod 2) (trivU n m L' hS')) := by
  obtain ⟨⟨hc, h8, hr, hT, hv⟩, hless, -⟩ := hmin
  have h8m : 8 ∣ m := by
    have : 8 ∣ n + m := hnm ▸ h8
    exact (Nat.dvd_add_right h8n).1 this
  have hL := hless m (by omega)
  obtain ⟨-, h1, h2⟩ := peel_block_violation Γ' hG' L' F' hT' hS' hm h8m hL
  exact ⟨h1, h2 (by omega)⟩

/-- **K12's projected-cut lemma, reduced to transport.** If every projected cut at a minimal
counterexample admits a transported vertex with K12's toral bound (`CutTransportTor`), then
`ProjectedCutClaim` holds. The peeling input is `peel_block_violation`. -/
theorem projectedCutClaim_of_transportTor (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L)
    (htr : IsMinimalLCounterexample c r Γ L F → ∀ e : Matrix (Fin c) (Fin c) ℚ, e * e = e →
      eᵀ * qm Γ.G = qm Γ.G * e → (∀ a, e * qm (L.S a) = qm (L.S a) * e) →
      (∀ x ∈ Dlat Γ L, ∃ m : ℤ, qbil Γ.G (e *ᵥ qv x) (e *ᵥ qv x) = 2 * m) →
      0 < e.rank → e.rank < c → 8 ∣ e.rank → CutTransportTor Γ L e e.rank (c - e.rank)) :
    ProjectedCutClaim Γ L F := by
  intro hmin e he1 he2 he3 he4 hn hnc h8n
  obtain ⟨Γ', L', F', hS', hG', hT', hcard, htor⟩ := htr hmin e he1 he2 he3 he4 hn hnc h8n
  have hnm : e.rank + (c - e.rank) = c := by omega
  obtain ⟨h1, -⟩ := cut_image_rank_of_transport hmin hnm hn (by omega) h8n Γ' hG' L' F' hS' hT'
  have hci := card_isoImage L' hS'
  rw [hcard] at hci
  have hti : Module.finrank (ZMod 2) (trivU e.rank (c - e.rank) L' hS') ≤
      Module.finrank (ZMod 2) (isoU e.rank (c - e.rank) L' hS') :=
    Submodule.finrank_mono (trivU_le_isoU L' hS')
  set i := Module.finrank (ZMod 2) (isoU e.rank (c - e.rank) L' hS')
  set t := Module.finrank (ZMod 2) (trivU e.rank (c - e.rank) L' hS')
  have hir : i ≤ r := by
    have := Submodule.finrank_le (isoU e.rank (c - e.rank) L' hS')
    rwa [Module.finrank_fin_fun] at this
  have hcard2 : Nat.card (Set.range fun a => qm (L.S a) * e) = 2 ^ (r - i) := by
    have h2 : 2 ^ r = 2 ^ (r - i) * 2 ^ i := by rw [← pow_add, Nat.sub_add_cancel hir]
    rw [h2] at hci
    exact Nat.eq_of_mul_eq_mul_right (by positivity) hci
  rw [hcard2, ← pow_mul, ← pow_add]
  apply Nat.pow_le_pow_right (by norm_num)
  omega

end R8
end B905.LatticeL

/-! ### From the projected cut towards "forced failure of projected evenness" -/

namespace B905.LatticeL
namespace R8

open K11

variable {c r : ℕ}

/-- The rational character projector `e_χ = 2^{-r} ∑_a χ(a) S_a`. -/
noncomputable def eChar {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (l : Fin r → ZMod 2) : Matrix (Fin c) (Fin c) ℚ :=
  ((2 : ℚ) ^ r)⁻¹ • ∑ a, ((charSign l a : ℤ) : ℚ) • qm (L.S a)

lemma qm_S_mul {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (a b : Fin r → ZMod 2) :
    qm (L.S a) * qm (L.S b) = qm (L.S (a + b)) := by rw [← qm_mul, L.S_add]

lemma sum_char_S_mul {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (l b : Fin r → ZMod 2) :
    qm (L.S b) * (∑ a, ((charSign l a : ℤ) : ℚ) • qm (L.S a)) =
      ((charSign l b : ℤ) : ℚ) • ∑ a, ((charSign l a : ℤ) : ℚ) • qm (L.S a) := by
  rw [Matrix.mul_sum, Finset.smul_sum]
  simp only [Matrix.mul_smul, qm_S_mul]
  refine Fintype.sum_equiv (Equiv.addLeft b) _ _ (fun a => ?_)
  simp only [Equiv.coe_addLeft, smul_smul]
  congr 1
  have h := charSign_add l b (b + a)
  rw [← add_assoc, add_self_fun, zero_add] at h
  have hb := charSign_mul_self l b
  have : charSign l a = charSign l b * charSign l (b + a) := h
  simp only [this, Int.cast_mul]

lemma sum_char_mul_S {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (l b : Fin r → ZMod 2) :
    (∑ a, ((charSign l a : ℤ) : ℚ) • qm (L.S a)) * qm (L.S b) =
      ((charSign l b : ℤ) : ℚ) • ∑ a, ((charSign l a : ℤ) : ℚ) • qm (L.S a) := by
  rw [← sum_char_S_mul, Matrix.sum_mul, Matrix.mul_sum]
  refine Finset.sum_congr rfl (fun a _ => ?_)
  rw [Matrix.smul_mul, Matrix.mul_smul, qm_S_mul, qm_S_mul, add_comm]

lemma S_mul_eChar {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (l b : Fin r → ZMod 2) :
    qm (L.S b) * eChar L l = ((charSign l b : ℤ) : ℚ) • eChar L l := by
  rw [eChar, Matrix.mul_smul, sum_char_S_mul, smul_comm]

lemma eChar_mul_S {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (l b : Fin r → ZMod 2) :
    eChar L l * qm (L.S b) = ((charSign l b : ℤ) : ℚ) • eChar L l := by
  rw [eChar, Matrix.smul_mul, sum_char_mul_S, smul_comm]

lemma eChar_comm {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (l b : Fin r → ZMod 2) :
    eChar L l * qm (L.S b) = qm (L.S b) * eChar L l := by
  rw [eChar_mul_S, S_mul_eChar]

lemma eChar_idem {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (l : Fin r → ZMod 2) :
    eChar L l * eChar L l = eChar L l := by
  have e1 : eChar L l * eChar L l = ((2 : ℚ) ^ r)⁻¹ •
      ∑ a, ((charSign l a : ℤ) : ℚ) • (qm (L.S a) * eChar L l) := by
    rw [show eChar L l * eChar L l = (((2 : ℚ) ^ r)⁻¹ •
      ∑ a, ((charSign l a : ℤ) : ℚ) • qm (L.S a)) * eChar L l from rfl]
    rw [Matrix.smul_mul, Finset.sum_mul]
    simp only [Matrix.smul_mul]
  rw [e1]
  simp only [S_mul_eChar, smul_smul]
  have hsq : ∀ a, ((charSign l a : ℤ) : ℚ) * ((charSign l a : ℤ) : ℚ) = 1 := fun a => by
    exact_mod_cast charSign_mul_self l a
  simp only [hsq, one_smul, Finset.sum_const, Finset.card_univ, card_F2_fun]
  rw [← Nat.cast_smul_eq_nsmul ℚ, smul_smul]
  push_cast
  rw [inv_mul_cancel₀ (by positivity), one_smul]

lemma eChar_transpose (Γ : GramData c) (L : LiftedAction Γ.G r) (l : Fin r → ZMod 2) :
    (eChar L l)ᵀ * qm Γ.G = qm Γ.G * eChar L l := by
  rw [eChar, Matrix.transpose_smul, Matrix.transpose_sum, Matrix.smul_mul, Matrix.mul_smul,
    Finset.sum_mul, Matrix.mul_sum]
  congr 1
  refine Finset.sum_congr rfl (fun a _ => ?_)
  have hSS : L.S a * L.S a = 1 := by rw [← L.S_add, add_self_fun, L.S_zero]
  rw [Matrix.transpose_smul, Matrix.smul_mul, Matrix.mul_smul, ← qm_transpose, ← qm_mul, ← qm_mul,
    invol_GS Γ (L.S a) (L.isometry a) hSS]

lemma card_range_S_eChar_le {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (l : Fin r → ZMod 2) : Nat.card (Set.range fun a => qm (L.S a) * eChar L l) ≤ 2 := by
  classical
  have hsub : (Set.range fun a => qm (L.S a) * eChar L l) ⊆ {eChar L l, -eChar L l} := by
    rintro _ ⟨a, rfl⟩
    simp only [S_mul_eChar]
    unfold charSign
    split_ifs
    · left; simp
    · right; simp
  calc Nat.card (Set.range fun a => qm (L.S a) * eChar L l)
      ≤ Nat.card ({eChar L l, -eChar L l} : Set (Matrix (Fin c) (Fin c) ℚ)) :=
        Nat.card_mono (Set.toFinite _) hsub
    _ ≤ 2 := by
        rw [Nat.card_eq_card_toFinset]
        simp only [Set.toFinset_insert, Set.toFinset_singleton]
        exact Finset.card_insert_le _ _

lemma eChar_mulVec (G : Matrix (Fin c) (Fin c) ℤ) (L : LiftedAction G r) (l : Fin r → ZMod 2)
    (x : Fin c → ℤ) : eChar L l *ᵥ qv x = ((2 : ℚ) ^ r)⁻¹ • qv (charProj L.S l x) := by
  funext i
  have hc : (charProj L.S l x i : ℤ) = ∑ a, charSign l a * ∑ j, L.S a i j * x j := by
    simp only [charProj, Finset.sum_apply, Pi.smul_apply, smul_eq_mul, Matrix.mulVec, dotProduct]
  simp only [qv, Pi.smul_apply, smul_eq_mul, hc, eChar, Matrix.mulVec, dotProduct,
    Matrix.smul_apply, Matrix.sum_apply, Matrix.map_apply, Int.cast_sum, Int.cast_mul,
    Finset.mul_sum, Finset.sum_mul]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl (fun a _ => Finset.sum_congr rfl (fun j _ => by ring))

lemma eChar_even (Γ : GramData c) (L : LiftedAction Γ.G r) (hev : AllCharProjEven Γ L)
    (l : Fin r → ZMod 2) (x : Fin c → ℤ) (hx : x ∈ Dlat Γ L) :
    ∃ k : ℤ, qbil Γ.G (eChar L l *ᵥ qv x) (eChar L l *ᵥ qv x) = 2 * k := by
  obtain ⟨k, hk⟩ := hev l x hx
  refine ⟨k, ?_⟩
  rw [eChar_mulVec, qbil, Matrix.mulVec_smul, smul_dotProduct, dotProduct_smul, ← qv_mulVec,
    ← qv_dot, hk]
  simp only [smul_eq_mul]
  push_cast
  field_simp
  ring

/-- **First half of K12's "forced failure", proved from the projected cut.** At a charge-minimal,
rank-maximal counterexample, if `ProjectedCutClaim` holds and all character projections of `D`
are even, then no character projector has rank `n` with `0 < n < c` and `8 ∣ n`. (Such a
character has isometric image `{±e_χ}` of size `≤ 2`, so the projected cut would give
`n + 8 r ≤ 5 c + 8`, contradicting `8 r > 5 c` and `n ≥ 8`.) -/
theorem no_proper_char_rank_div_eight (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hPC : ProjectedCutClaim Γ L F) (hmin : IsMinimalLCounterexample c r Γ L F)
    (hev : AllCharProjEven Γ L) (l : Fin r → ZMod 2) :
    ¬ (0 < (eChar L l).rank ∧ (eChar L l).rank < c ∧ 8 ∣ (eChar L l).rank) := by
  rintro ⟨h0, hc, h8⟩
  have h := hPC hmin (eChar L l) (eChar_idem L l) (eChar_transpose Γ L l) (fun a => eChar_comm L l a)
    (fun x hx => eChar_even Γ L hev l x hx) h0 hc h8
  have hcard := card_range_S_eChar_le L l
  have h2 : 2 ^ ((eChar L l).rank + 8 * r) ≤ 2 ^ (5 * c + 8) := by
    calc 2 ^ ((eChar L l).rank + 8 * r) ≤ 2 ^ (5 * c) *
          Nat.card (Set.range fun a => qm (L.S a) * eChar L l) ^ 8 := h
      _ ≤ 2 ^ (5 * c) * 2 ^ 8 := Nat.mul_le_mul_left _ (Nat.pow_le_pow_left hcard 8)
      _ = 2 ^ (5 * c + 8) := by rw [pow_add]
  have h3 := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 h2
  obtain ⟨⟨-, -, -, -, hv⟩, -, -⟩ := hmin
  obtain ⟨k, hk⟩ := h8
  omega

end R8
end B905.LatticeL

/-! ### The assembled reduction of Statement L -/

namespace B905.LatticeL
namespace R8

open K11

/-- **What K12's route needs, assembled.** Statement L holds for every `c` provided that, at
every charge-minimal, rank-maximal counterexample:
* (A) every projected cut admits a transported vertex with K12's toral bound
  (`CutTransportTor`; this is (T) for `U ⊥ R` plus the bound `k_U ≤ n/2`);
* (B) all character projections of `D` are even (`AllCharProjEven`);
* (C) the "rank-four case" is impossible: a counterexample with all character projections even
  and no proper character of rank divisible by 8 does not exist (K12 settles this with the
  Gauss-sum pairing, uniqueness of `E₈` and K11's all-charge `E₈^{c/8}` theorem).

The proof uses `projectedCutClaim_of_transportTor` (which contains the proved peeling theorem)
and `no_proper_char_rank_div_eight`. -/
theorem LHoldsAt_of_route
    (hA : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → ∀ e : Matrix (Fin c) (Fin c) ℚ, e * e = e →
      eᵀ * qm Γ.G = qm Γ.G * e → (∀ a, e * qm (L.S a) = qm (L.S a) * e) →
      (∀ x ∈ Dlat Γ L, ∃ m : ℤ, qbil Γ.G (e *ᵥ qv x) (e *ᵥ qv x) = 2 * m) →
      0 < e.rank → e.rank < c → 8 ∣ e.rank → CutTransportTor Γ L e e.rank (c - e.rank))
    (hB : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → AllCharProjEven Γ L)
    (hC : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → AllCharProjEven Γ L →
      (∀ l, ¬ (0 < (eChar L l).rank ∧ (eChar L l).rank < c ∧ 8 ∣ (eChar L l).rank)) → False)
    (c : ℕ) : LHoldsAt c := by
  apply LHoldsAt_of_no_minimal_counterexample
  intro c r Γ L F hmin
  have hPC := projectedCutClaim_of_transportTor Γ L F (hA c r Γ L F)
  exact hC c r Γ L F hmin (hB c r Γ L F hmin)
    (fun l => no_proper_char_rank_div_eight Γ L F hPC hmin (hB c r Γ L F hmin) l)

/-- The same reduction, phrased for `lattice_core_L`'s statement. -/
theorem lattice_core_L_of_route
    (hA : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → ∀ e : Matrix (Fin c) (Fin c) ℚ, e * e = e →
      eᵀ * qm Γ.G = qm Γ.G * e → (∀ a, e * qm (L.S a) = qm (L.S a) * e) →
      (∀ x ∈ Dlat Γ L, ∃ m : ℤ, qbil Γ.G (e *ᵥ qv x) (e *ᵥ qv x) = 2 * m) →
      0 < e.rank → e.rank < c → 8 ∣ e.rank → CutTransportTor Γ L e e.rank (c - e.rank))
    (hB : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → AllCharProjEven Γ L)
    (hC : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → AllCharProjEven Γ L →
      (∀ l, ¬ (0 < (eChar L l).rank ∧ (eChar L l).rank < c ∧ 8 ∣ (eChar L l).rank)) → False)
    (c r : ℕ) (hc : 0 < c) (h8 : 8 ∣ c) (hr : r ≤ 2 * c) (Γ : GramData c)
    (L : LiftedAction Γ.G r) (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) :
    8 * r ≤ 5 * c :=
  LHoldsAt_of_route hA hB hC c r hc h8 hr Γ L F hT

end R8
end B905.LatticeL
