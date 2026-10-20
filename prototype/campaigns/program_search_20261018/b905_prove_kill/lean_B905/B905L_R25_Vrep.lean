import B905L_R27_Code

/-!
# Round 25 (part 5): the vector representation `V = ℂ^16` of a frame-monomial action

For a frame-monomial lifted action `L` on `E8` we realise the (projective) action on the
`16` weights `±e_k` of `so(16)`: `ρ(a) e_X = ψ(Ω_a(X)) e_{S_a X}` where `ψ` is the standard
character of `ℤ/2^{r+2}`.  Then
* `rhoV_projRep`: `ρ(a) ρ(b) = (-1)^{Δ(a,b)} ρ(a+b)`;
* `rhoV_iso`: `ρ(a)` is orthogonal for the pairing `G16` of `e_X` with `e_{-X}`;
* `trace_rhoV`: if `Δ(a,a) = 0` then `tr ρ(a) = chiV(a)`.
-/

open Matrix

namespace B905.LatticeL
namespace R25

open K11 R13 R16 R17 R20 R24

variable {r : ℕ}

/-! ### Frame vectors -/

/-- The frame vector `±e_k` with index `(k, b)` (`b = true` for the minus sign). -/
def fvec (p : Fin 8 × Bool) : Fin 8 → ℤ := bsgn p.2 • Pi.single p.1 1

lemma fvec_inj : ∀ p p' : Fin 8 × Bool, fvec p = fvec p' → p = p' := by decide

/-- The negated index. -/
def negI (p : Fin 8 × Bool) : Fin 8 × Bool := (p.1, !p.2)

lemma fvec_negI (p : Fin 8 × Bool) : fvec (negI p) = -fvec p := by
  unfold fvec negI
  cases p.2 <;> simp [bsgn]

lemma negI_negI (p : Fin 8 × Bool) : negI (negI p) = p := by
  unfold negI; simp

lemma isFrameStd_fvec (p : Fin 8 × Bool) : IsFrameStd (fvec p) := by
  unfold fvec
  cases p.2
  · exact ⟨p.1, Or.inl (by simp [bsgn])⟩
  · exact ⟨p.1, Or.inr (by simp [bsgn])⟩

/-- The action of a signed permutation on indices. -/
noncomputable def sig (S : Matrix (Fin 8) (Fin 8) ℤ) (p : Fin 8 × Bool) : Fin 8 × Bool :=
  (fperm S p.1, xor p.2 (decide (fsign S p.1 = -1)))

lemma bsgn_xor (b c : Bool) : bsgn (xor b c) = bsgn b * bsgn c := by
  cases b <;> cases c <;> simp [bsgn]

lemma fsign_eq_bsgn (S : Matrix (Fin 8) (Fin 8) ℤ) (k : Fin 8) :
    fsign S k = bsgn (decide (fsign S k = -1)) := by
  rcases fsign_cases S k with h | h <;> simp [h, bsgn]

lemma Sb_fvec {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) (p : Fin 8 × Bool) :
    Sbm S *ᵥ fvec p = fvec (sig S p) := by
  unfold fvec sig
  rw [mulVec_smul, Sbm_single hS, smul_smul, bsgn_xor, ← fsign_eq_bsgn]

lemma sig_negI (S : Matrix (Fin 8) (Fin 8) ℤ) (p : Fin 8 × Bool) :
    sig S (negI p) = negI (sig S p) := by
  unfold sig negI; simp

lemma sig_inj {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) (hSS : S * S = 1)
    {p p' : Fin 8 × Bool} (h : sig S p = sig S p') : p = p' := by
  apply fvec_inj
  have hSb : Sbm S * Sbm S = 1 := by
    rw [← Sbm_mul hS hS (by rw [hSS]; exact isFrameMonomial_one), hSS, Sbm_one]
  calc fvec p = (Sbm S * Sbm S) *ᵥ fvec p := by rw [hSb, one_mulVec]
    _ = Sbm S *ᵥ fvec (sig S p) := by rw [← mulVec_mulVec, Sb_fvec hS]
    _ = fvec p' := by rw [h, ← Sb_fvec hS, mulVec_mulVec, hSb, one_mulVec]

lemma sig_fixed_iff (S : Matrix (Fin 8) (Fin 8) ℤ) (k : Fin 8) (b : Bool) :
    sig S (k, b) = (k, b) ↔ (fperm S k = k ∧ fsign S k = 1) := by
  unfold sig
  rcases fsign_cases S k with h | h <;> simp [h]

/-! ### The character `ψ` -/

/-- The standard character of `ℤ/2^{r+2}`. -/
noncomputable def psi (r : ℕ) : AddChar (ZMod (2 ^ (r + 1 + 1))) ℂ := ZMod.stdAddChar

lemma psi_two_torsion {z : ZMod (2 ^ (r + 1 + 1))} (hz : 2 * z = 0) :
    psi r z = (sgnZ z : ℂ) := by
  have h1 : psi r z * psi r z = 1 := by
    rw [← AddChar.map_add_eq_mul, ← two_mul, hz, AddChar.map_zero_eq_one]
  unfold sgnZ
  split_ifs with h
  · rw [h, AddChar.map_zero_eq_one]; simp
  · have hne : psi r z ≠ 1 := by
      intro h'
      apply h
      apply ZMod.injective_stdAddChar
      change psi r z = psi r 0
      rw [h', AddChar.map_zero_eq_one]
    have : (psi r z - 1) * (psi r z + 1) = 0 := by linear_combination h1
    rcases mul_eq_zero.1 this with h2 | h2
    · exact absurd (sub_eq_zero.1 h2) hne
    · push_cast; linear_combination h2

lemma psi_emb (u : ZMod 2) : psi r (emb (r + 1) u) = sgnC u := by
  rw [psi_two_torsion (two_emb u), sgnZ_emb]
  unfold sgnC
  split_ifs <;> simp

/-! ### The representation -/

section
variable (L : LiftedAction E8Data.G r)

/-- The projective vector representation. -/
noncomputable def rhoV (a : Fin r → ZMod 2) : Matrix (Fin 8 × Bool) (Fin 8 × Bool) ℂ :=
  fun p' p => if p' = sig (L.S a) p then psi r (Qm L a (fvec p)) else 0

/-- The pairing of `e_X` with `e_{-X}`. -/
def G16 : Matrix (Fin 8 × Bool) (Fin 8 × Bool) ℂ := fun p' p => if p' = negI p then 1 else 0

end

variable {L : LiftedAction E8Data.G r}

lemma rhoV_mul_apply (a b : Fin r → ZMod 2) (p'' p : Fin 8 × Bool) :
    (rhoV L a * rhoV L b) p'' p = if p'' = sig (L.S a) (sig (L.S b) p) then
      psi r (Qm L a (fvec (sig (L.S b) p))) * psi r (Qm L b (fvec p)) else 0 := by
  rw [Matrix.mul_apply, Finset.sum_eq_single (sig (L.S b) p)]
  · unfold rhoV
    simp only [if_true]
    split_ifs <;> simp
  · intro p' _ hp'
    unfold rhoV
    rw [if_neg hp', mul_zero]
  · intro h; exact absurd (Finset.mem_univ _) h

theorem rhoV_projRep (hL : ∀ a, IsFrameMonomial (L.S a)) : IsProjRep (rhoV L) (Delta L) where
  zero := by
    ext p' p
    unfold rhoV
    have hs : sig (L.S 0) p = p := by
      apply fvec_inj
      rw [← Sb_fvec (hL 0), L.S_zero, Sbm_one, one_mulVec]
    rw [hs, Qm_zero, AddChar.map_zero_eq_one, Matrix.one_apply]
  mul := by
    intro a b
    ext p'' p
    rw [rhoV_mul_apply, Matrix.smul_apply]
    have hsig : sig (L.S (a + b)) p = sig (L.S a) (sig (L.S b) p) := by
      apply fvec_inj
      rw [← Sb_fvec (hL _), L.S_add, Sbm_mul (hL a) (hL b) (by rw [← L.S_add]; exact hL _),
        ← mulVec_mulVec, Sb_fvec (hL b), Sb_fvec (hL a)]
    unfold rhoV
    rw [hsig]
    split_ifs
    · rw [Qm_cocycle hL a b (isFrameStd_fvec p), AddChar.map_add_eq_mul, AddChar.map_add_eq_mul,
        psi_emb, Sb_fvec (hL b), smul_eq_mul]
      have := sgnC_mul_self (Delta L a b)
      linear_combination -(psi r (Qm L a (fvec (sig (L.S b) p))) * psi r (Qm L b (fvec p))) *
        this
    · simp

lemma G16_transpose : (G16 : Matrix (Fin 8 × Bool) (Fin 8 × Bool) ℂ)ᵀ = G16 := by
  ext p' p
  unfold G16
  simp only [Matrix.transpose_apply]
  congr 1
  apply propext
  constructor
  · intro h; rw [h, negI_negI]
  · intro h; rw [h, negI_negI]

lemma G16_sq : (G16 : Matrix (Fin 8 × Bool) (Fin 8 × Bool) ℂ) * G16 = 1 := by
  ext p' p
  rw [Matrix.mul_apply, Finset.sum_eq_single (negI p)]
  · unfold G16
    rw [if_pos rfl, mul_one, Matrix.one_apply, negI_negI]
  · intro x _ hx
    unfold G16
    rw [if_neg hx, mul_zero]
  · intro h; exact absurd (Finset.mem_univ _) h

theorem rhoV_iso (hL : ∀ a, IsFrameMonomial (L.S a)) (a : Fin r → ZMod 2) :
    (rhoV L a)ᵀ * G16 * rhoV L a = G16 := by
  have hS := hL a
  have hSS := S_invol L a
  ext p p'
  rw [Matrix.mul_apply, Finset.sum_eq_single (sig (L.S a) p')]
  · rw [Matrix.mul_apply, Finset.sum_eq_single (sig (L.S a) p)]
    · unfold rhoV G16
      simp only [Matrix.transpose_apply, if_true]
      by_cases h : p = negI p'
      · rw [if_pos (by rw [h, sig_negI]), if_pos h, mul_one, h, fvec_negI, Qm_neg hL,
          ← AddChar.map_add_eq_mul, neg_add_cancel, AddChar.map_zero_eq_one]
      · rw [if_neg, if_neg h]
        · simp
        · intro h'
          apply h
          apply sig_inj hS hSS
          rw [h', sig_negI]
    · intro x _ hx
      unfold rhoV
      simp only [Matrix.transpose_apply]
      rw [if_neg hx, zero_mul]
    · intro h; exact absurd (Finset.mem_univ _) h
  · intro x _ hx
    unfold rhoV
    rw [if_neg hx, mul_zero]
  · intro h; exact absurd (Finset.mem_univ _) h

theorem trace_rhoV (hL : ∀ a, IsFrameMonomial (L.S a)) (a : Fin r → ZMod 2)
    (hq : Delta L a a = 0) : (rhoV L a).trace = (chiV L a : ℂ) := by
  classical
  unfold Matrix.trace chiV
  rw [Fintype.sum_prod_type (f := fun p => (rhoV L a).diag p)]
  push_cast
  refine Finset.sum_congr rfl (fun k _ => ?_)
  simp only [Matrix.diag_apply, Fintype.sum_bool]
  unfold rhoV
  by_cases hk : FixPos L a k
  · rw [if_pos ((sig_fixed_iff _ k true).2 hk).symm, if_pos ((sig_fixed_iff _ k false).2 hk).symm,
      if_pos hk]
    have h2 : 2 * oo L a k = 0 := by
      rw [oo_two_of_fixed hL a hk.1 hk.2, hq, emb_zero]
    have hf : fvec (k, false) = Pi.single k 1 := by simp [fvec, bsgn]
    have ht : fvec (k, true) = -Pi.single k 1 := by simp [fvec, bsgn]
    rw [hf, ht, Qm_neg hL, Qm_single, neg_of_two_torsion h2, psi_two_torsion h2]
    push_cast; ring
  · rw [if_neg (fun h => hk ((sig_fixed_iff _ k true).1 h.symm)),
      if_neg (fun h => hk ((sig_fixed_iff _ k false).1 h.symm)), if_neg hk]
    simp

lemma card_idx : Fintype.card (Fin 8 × Bool) = 16 := by simp

end R25
end B905.LatticeL
