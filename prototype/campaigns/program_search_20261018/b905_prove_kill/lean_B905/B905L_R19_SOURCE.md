# Rounds 18–19 source (consolidated)

Full source of the hand-written Round 18–19 Lean files. All Round 18–19 modules have been
consolidated into eleven files, listed in `lakefile.toml`. Every theorem and definition name is
unchanged; each original module body is wrapped in an anonymous `section … end` with a header
`/-! ## from \`B905L_R1x_…\` -/`.

| File | Contents |
| --- | --- |
| `B905L_R19_Core.lean` | hand-written: former `R18_Code`, `Rep`, `Fast`, `Valid`, `EncData`, `Enc`, `Par`, `Conf`, `Lam`, `R19_Sylow`, `Grp`, `Span`, `Bits`, `Check`, `Sound`, `Tab`, `TFacts`, `Fx` (reproduced below; `EncData` holds the generated encoding tables `QLt`, `PBt`, `QMt` from `scripts/R18/mk_enc.py`) |
| `B905L_R19_Cert1.lean` | generated tables: former `TData`, `TNS`, `TMat` |
| `B905L_R19_Cert2.lean` | generated kernel checks of the table facts: former `TInv0–3`, `TComm0–14`, `TFib`, `TFX0–5`, `TMD0–7`, `TMQ0–7`, `TBad0–5`, `TRep0–25` |
| `B905L_R19_Cert3.lean` … `B905L_R19_Cert8.lean` | generated node records: former `Nd0` … `Nd103` (each chunk checked by `decide +kernel`) |
| `B905L_R19_Main.lean` | assembly: `tabsOK_TT`, `bound_all`, `e8RankBound` (reproduced below) |
| `B905L_R19_Cor.lean` | unconditional corollaries (reproduced below) |

Import chain: `R17_Frame`, `R15_E8Sixteen` → `Core` → `Cert1` → {`Cert2`, …, `Cert8`} → `Main` → `Cor` → `R20_SelfPair`.

**Regenerating the certificate.** `scripts/R18/` contains the search (`gen.cpp`, `dfs*.cpp`, Python
helpers) whose output is `scripts/R18/cert.pkl` (also as text: `cert.txt`). `scripts/R19/gen.py`,
`reps.py`, `emit.py`, `emit2.py`, `emit3.py` turn `cert.pkl` (with `scripts/R19/data.pkl`,
`reps.pkl`, `need.pkl`, `ranges.pkl`) into the split generated modules; then
`python3 scripts/R19/consolidate.py SPLIT_DIR` merges them into `B905L_R19_Cert1.lean` …
`B905L_R19_Cert8.lean`.


## `B905L_R19_Core.lean`

```lean
import B905L_R17_Frame
import B905L_R15_E8Sixteen

/-! # Rounds 18-19: hand-written part of the `E8RankBound` certificate proof

Consolidated by `scripts/R19/consolidate.py` from the modules
`B905L_R18_Code`, `B905L_R18_Rep`, `B905L_R18_Fast`, `B905L_R18_Valid`, `B905L_R18_EncData`, `B905L_R18_Enc`, `B905L_R18_Par`, `B905L_R18_Conf`, `B905L_R18_Lam`, `B905L_R19_Sylow`, `B905L_R19_Grp`, `B905L_R19_Span`, `B905L_R19_Bits`, `B905L_R19_Check`, `B905L_R19_Sound`, `B905L_R19_Tab`, `B905L_R19_TFacts`, `B905L_R19_Fx`. -/

/-! ## from `B905L_R18_Code` -/
section
/-!
# Round 18 (part 1): numeric codes for signed permutations of the `D8` frame

A signed permutation `e_j ↦ ± e_{σ j}` of the eight frame coordinates is stored as a natural
number `c = ∑_j F_j 16^j` with `F_j = σ j + 8 s_j < 16` (`s_j = 1` for the sign `−1`).
`cmul` and `cinv` are the group operations on codes; `mon c` is the signed permutation matrix.
A frame-monomial isometry `S` of `E8` (in the root basis) is related to its code by
`S * dcL = dcL * mon c` (`RepC S c`).
-/

open Matrix

namespace B905.LatticeL
namespace R18

open R17

/-- The `j`-th 4-bit field of a code. -/
def fld (c j : ℕ) : ℕ := c / 16 ^ j % 16

/-- Encode eight fields. -/
def enc8 (f : ℕ → ℕ) : ℕ :=
  f 0 + 16 * f 1 + 256 * f 2 + 4096 * f 3 + 65536 * f 4 + 1048576 * f 5 + 16777216 * f 6 +
    268435456 * f 7

lemma fld_enc8 (f : ℕ → ℕ) (hf : ∀ j, f j < 16) (j : ℕ) (hj : j < 8) : fld (enc8 f) j = f j := by
  have h0 := hf 0; have h1 := hf 1; have h2 := hf 2; have h3 := hf 3
  have h4 := hf 4; have h5 := hf 5; have h6 := hf 6; have h7 := hf 7
  unfold fld enc8
  interval_cases j <;> norm_num <;> omega

lemma fld_lt (c j : ℕ) : fld c j < 16 := Nat.mod_lt _ (by norm_num)

/-- Codes of size `< 16^8` are determined by their fields. -/
lemma enc8_fld (c : ℕ) (hc : c < 16 ^ 8) : enc8 (fld c) = c := by
  unfold enc8 fld
  norm_num
  omega

lemma enc8_lt (f : ℕ → ℕ) (hf : ∀ j, f j < 16) : enc8 f < 16 ^ 8 := by
  have h0 := hf 0; have h1 := hf 1; have h2 := hf 2; have h3 := hf 3
  have h4 := hf 4; have h5 := hf 5; have h6 := hf 6; have h7 := hf 7
  unfold enc8; norm_num; omega

/-- The permutation part `σ j` of a code. -/
def sig (c j : ℕ) : ℕ := fld c j % 8

/-- The sign bit `s_j` of a code. -/
def sgn (c j : ℕ) : ℕ := fld c j / 8

lemma sig_lt (c j : ℕ) : sig c j < 8 := Nat.mod_lt _ (by norm_num)

lemma sgn_lt (c j : ℕ) : sgn c j < 2 := by
  unfold sgn; have := fld_lt c j; omega

lemma fld_eq (c j : ℕ) : fld c j = sig c j + 8 * sgn c j := by
  unfold sig sgn; omega

/-- Product of codes: `(a * b) e_j = a (b e_j)`. -/
def cmul (a b : ℕ) : ℕ :=
  enc8 (fun j => sig a (sig b j) + 8 * ((sgn a (sig b j) + sgn b j) % 2))

/-- Inverse of a code (correct when the permutation part is a bijection). -/
def cinv (a : ℕ) : ℕ :=
  enc8 (fun i => ((List.range 8).find? (fun j => sig a j == i)).getD 0 +
    8 * sgn a (((List.range 8).find? (fun j => sig a j == i)).getD 0))

/-- The identity code. -/
def cid : ℕ := enc8 (fun j => j)

lemma cmul_field_lt (a b j : ℕ) :
    sig a (sig b j) + 8 * ((sgn a (sig b j) + sgn b j) % 2) < 16 := by
  have := sig_lt a (sig b j); have := Nat.mod_lt (sgn a (sig b j) + sgn b j) (by norm_num : 2 > 0)
  omega

lemma sig_cmul (a b j : ℕ) (hj : j < 8) : sig (cmul a b) j = sig a (sig b j) := by
  have h := fld_enc8 _ (fun j => cmul_field_lt a b j) j hj
  have h1 := sig_lt a (sig b j)
  show fld (cmul a b) j % 8 = _
  rw [cmul, h]
  omega

lemma sgn_cmul (a b j : ℕ) (hj : j < 8) :
    sgn (cmul a b) j = (sgn a (sig b j) + sgn b j) % 2 := by
  have h := fld_enc8 _ (fun j => cmul_field_lt a b j) j hj
  have h1 := sig_lt a (sig b j)
  show fld (cmul a b) j / 8 = _
  rw [cmul, h]
  omega

/-- The signed permutation matrix of a code (frame coordinates). -/
def mon (c : ℕ) : Matrix (Fin 8) (Fin 8) ℤ :=
  fun i j => if sig c j = i.val then (if sgn c j = 1 then -1 else 1) else 0

lemma mon_cmul (a b : ℕ) : mon (cmul a b) = mon a * mon b := by
  ext i j
  simp only [mon, mul_apply]
  rw [sig_cmul a b j j.2, sgn_cmul a b j j.2]
  rw [Finset.sum_eq_single (⟨sig b j, sig_lt b j⟩ : Fin 8)]
  · simp only
    have h1 := sgn_lt a (sig b j); have h2 := sgn_lt b j
    interval_cases ha : sgn a (sig b j) <;> interval_cases hb : sgn b j <;> split_ifs <;> simp_all
  · intro k _ hk
    have : sig b j ≠ k.val := fun h => hk (Fin.ext h.symm)
    simp [this]
  · intro h; exact absurd (Finset.mem_univ _) h

end R18
end B905.LatticeL
end

/-! ## from `B905L_R18_Rep` -/
section
/-!
# Round 18 (part 2): codes of frame-monomial matrices

`RepC S c` says that the matrix `S` (in the root basis of `E8`) acts on the frame `{±fr j}` as
the signed permutation with code `c`.  Codes are unique, multiplicative, and every
frame-monomial matrix has a code.
-/

open Matrix

namespace B905.LatticeL
namespace R18

open R17

lemma dc_mul_dcL : dc * dcL = (4 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ) := by decide +kernel

/-- `S` permutes the frame by the signed permutation with code `c`. -/
def RepC (S : Matrix (Fin 8) (Fin 8) ℤ) (c : ℕ) : Prop := S * dcL = dcL * mon c

lemma mul_dcL_dc (S : Matrix (Fin 8) (Fin 8) ℤ) : S * dcL * dc = (4 : ℤ) • S := by
  rw [Matrix.mul_assoc, dcL_mul_dc, Matrix.mul_smul, Matrix.mul_one]

lemma dc_mul_dcL_mul (S : Matrix (Fin 8) (Fin 8) ℤ) : dc * (dcL * S) = (4 : ℤ) • S := by
  rw [← Matrix.mul_assoc, dc_mul_dcL, Matrix.smul_mul, Matrix.one_mul]

lemma smul_four_cancel {S T : Matrix (Fin 8) (Fin 8) ℤ} (h : (4 : ℤ) • S = (4 : ℤ) • T) :
    S = T := by
  ext i j
  have := congrFun (congrFun h i) j
  simp only [Matrix.smul_apply, smul_eq_mul] at this
  omega

/-- A code determines its matrix. -/
lemma repC_unique {S T : Matrix (Fin 8) (Fin 8) ℤ} {c : ℕ} (hS : RepC S c) (hT : RepC T c) :
    S = T := by
  apply smul_four_cancel
  rw [← mul_dcL_dc S, ← mul_dcL_dc T, hS, hT]

/-- A matrix determines the signed permutation matrix of its code. -/
lemma mon_unique {S : Matrix (Fin 8) (Fin 8) ℤ} {c c' : ℕ} (h : RepC S c) (h' : RepC S c') :
    mon c = mon c' := by
  apply smul_four_cancel
  rw [← dc_mul_dcL_mul, ← dc_mul_dcL_mul, ← h, ← h']

lemma mon_self (c : ℕ) (j : Fin 8) :
    mon c ⟨sig c j, sig_lt c j⟩ j = if sgn c j = 1 then -1 else 1 := by
  simp [mon]

lemma enc8_congr {f g : ℕ → ℕ} (h : ∀ j, j < 8 → f j = g j) : enc8 f = enc8 g := by
  unfold enc8
  rw [h 0 (by norm_num), h 1 (by norm_num), h 2 (by norm_num), h 3 (by norm_num),
    h 4 (by norm_num), h 5 (by norm_num), h 6 (by norm_num), h 7 (by norm_num)]

lemma code_ext {c c' : ℕ} (hc : c < 16 ^ 8) (hc' : c' < 16 ^ 8)
    (h : ∀ j, j < 8 → fld c j = fld c' j) : c = c' := by
  rw [← enc8_fld c hc, ← enc8_fld c' hc']
  exact enc8_congr h

/-- Codes are determined by their signed permutation matrices. -/
lemma code_eq_of_mon {c c' : ℕ} (hc : c < 16 ^ 8) (hc' : c' < 16 ^ 8) (h : mon c = mon c') :
    c = c' := by
  apply code_ext hc hc'
  intro j hj
  have e := congrFun (congrFun h ⟨sig c j, sig_lt c j⟩) ⟨j, hj⟩
  have hsig : sig c' j = sig c j := by
    by_contra hne
    have : mon c' ⟨sig c j, sig_lt c j⟩ ⟨j, hj⟩ = 0 := by
      simp only [mon]
      rw [if_neg hne]
    rw [this, mon_self c ⟨j, hj⟩] at e
    split_ifs at e
    simp at e
  have e2 := e
  rw [mon_self c ⟨j, hj⟩] at e2
  have : mon c' ⟨sig c j, sig_lt c j⟩ ⟨j, hj⟩ = if sgn c' j = 1 then -1 else 1 := by
    simp only [mon]
    rw [if_pos hsig]
  rw [this] at e2
  have hsg : sgn c j = sgn c' j := by
    have h1 := sgn_lt c j; have h2 := sgn_lt c' j
    simp only at e2
    interval_cases hx : sgn c j <;> interval_cases hy : sgn c' j <;> simp_all
  rw [fld_eq, fld_eq, hsig, hsg]

lemma repC_code_unique {S : Matrix (Fin 8) (Fin 8) ℤ} {c c' : ℕ} (hc : c < 16 ^ 8)
    (hc' : c' < 16 ^ 8) (h : RepC S c) (h' : RepC S c') : c = c' :=
  code_eq_of_mon hc hc' (mon_unique h h')

lemma repC_mul {S T : Matrix (Fin 8) (Fin 8) ℤ} {c d : ℕ} (hS : RepC S c) (hT : RepC T d) :
    RepC (S * T) (cmul c d) := by
  unfold RepC at *
  rw [mon_cmul, Matrix.mul_assoc, hT, ← Matrix.mul_assoc, hS, Matrix.mul_assoc]

lemma fld_enc8' (f : ℕ → ℕ) (hf : ∀ j, j < 8 → f j < 16) (j : ℕ) (hj : j < 8) :
    fld (enc8 f) j = f j := by
  have h0 := hf 0 (by norm_num); have h1 := hf 1 (by norm_num); have h2 := hf 2 (by norm_num)
  have h3 := hf 3 (by norm_num); have h4 := hf 4 (by norm_num); have h5 := hf 5 (by norm_num)
  have h6 := hf 6 (by norm_num); have h7 := hf 7 (by norm_num)
  unfold fld enc8
  interval_cases j <;> norm_num <;> omega

lemma enc8_lt' (f : ℕ → ℕ) (hf : ∀ j, j < 8 → f j < 16) : enc8 f < 16 ^ 8 := by
  have h0 := hf 0 (by norm_num); have h1 := hf 1 (by norm_num); have h2 := hf 2 (by norm_num)
  have h3 := hf 3 (by norm_num); have h4 := hf 4 (by norm_num); have h5 := hf 5 (by norm_num)
  have h6 := hf 6 (by norm_num); have h7 := hf 7 (by norm_num)
  unfold enc8; norm_num; omega

lemma fld_cid (j : ℕ) (hj : j < 8) : fld cid j = j :=
  fld_enc8' (fun j => j) (fun k h => show k < 16 by omega) j hj

lemma cid_lt : cid < 16 ^ 8 := enc8_lt' _ (fun k h => show k < 16 by omega)

lemma sig_cid (j : ℕ) (hj : j < 8) : sig cid j = j := by
  unfold sig; rw [fld_cid j hj]; omega

lemma sgn_cid (j : ℕ) (hj : j < 8) : sgn cid j = 0 := by
  unfold sgn; rw [fld_cid j hj]; omega

lemma mon_cid : mon cid = 1 := by
  ext i j
  simp only [mon, Matrix.one_apply, sig_cid j j.2, sgn_cid j j.2]
  by_cases h : i = j
  · subst h; simp
  · have : (j : ℕ) ≠ i := fun e => h (Fin.ext e.symm)
    simp [this, h]

lemma repC_one : RepC 1 cid := by
  unfold RepC; rw [mon_cid, Matrix.one_mul, Matrix.mul_one]

lemma cmul_lt (a b : ℕ) : cmul a b < 16 ^ 8 := enc8_lt _ (fun j => cmul_field_lt a b j)

lemma fld_cmul (a b j : ℕ) (hj : j < 8) :
    fld (cmul a b) j = sig a (sig b j) + 8 * ((sgn a (sig b j) + sgn b j) % 2) :=
  fld_enc8 _ (fun j => cmul_field_lt a b j) j hj

lemma cmul_assoc (a b c : ℕ) : cmul (cmul a b) c = cmul a (cmul b c) := by
  apply code_ext (cmul_lt _ _) (cmul_lt _ _)
  intro j hj
  have hc := sig_lt c j
  have hbc := sig_lt b (sig c j)
  rw [fld_cmul _ _ j hj, fld_cmul _ _ j hj, sig_cmul _ _ _ hc, sgn_cmul _ _ _ hc,
    sig_cmul _ _ _ hj, sgn_cmul _ _ _ hj]
  omega

lemma cid_cmul (a : ℕ) (ha : a < 16 ^ 8) : cmul cid a = a := by
  apply code_ext (cmul_lt _ _) ha
  intro j hj
  rw [fld_cmul _ _ j hj, sig_cid _ (sig_lt a j), sgn_cid _ (sig_lt a j), fld_eq a j]
  have := sgn_lt a j
  omega

lemma cmul_cid (a : ℕ) (ha : a < 16 ^ 8) : cmul a cid = a := by
  apply code_ext (cmul_lt _ _) ha
  intro j hj
  rw [fld_cmul _ _ j hj, sig_cid _ hj, sgn_cid _ hj, fld_eq a j]
  have := sgn_lt a j
  omega


lemma mulVec_fr (S : Matrix (Fin 8) (Fin 8) ℤ) (j i : Fin 8) : (S *ᵥ fr j) i = (S * dcL) i j := by
  simp [mulVec, dotProduct, fr, mul_apply]

lemma dcL_mon_apply (c : ℕ) (i j : Fin 8) :
    (dcL * mon c) i j = (if sgn c j = 1 then -1 else 1) * dcL i ⟨sig c j, sig_lt c j⟩ := by
  rw [mul_apply, Finset.sum_eq_single (⟨sig c j, sig_lt c j⟩ : Fin 8)]
  · rw [mon_self]; ring
  · intro k _ hk
    have : sig c j ≠ k.val := fun h => hk (Fin.ext h.symm)
    simp [mon, this]
  · intro h; exact absurd (Finset.mem_univ _) h

open Classical in
/-- Every frame-monomial matrix has a code. -/
lemma exists_repC {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) :
    ∃ c, c < 16 ^ 8 ∧ RepC S c := by
  choose σ hσ using hS
  let f : ℕ → ℕ := fun j => if h : j < 8 then
    (σ ⟨j, h⟩).val + 8 * (if S *ᵥ fr ⟨j, h⟩ = fr (σ ⟨j, h⟩) then 0 else 1) else 0
  have hf : ∀ j, j < 8 → f j < 16 := by
    intro j hj
    simp only [f, dif_pos hj]
    have := (σ ⟨j, hj⟩).2
    split_ifs <;> omega
  refine ⟨enc8 f, enc8_lt' f hf, ?_⟩
  ext i j
  have hfj := fld_enc8' f hf j j.2
  have hsig : sig (enc8 f) j = σ j := by
    unfold sig; rw [hfj]; simp only [f, dif_pos j.2, Fin.eta]
    have := (σ j).2
    split_ifs <;> omega
  have hsgn : sgn (enc8 f) j = if S *ᵥ fr j = fr (σ j) then 0 else 1 := by
    unfold sgn; rw [hfj]; simp only [f, dif_pos j.2, Fin.eta]
    have := (σ j).2
    split_ifs <;> omega
  rw [dcL_mon_apply, ← mulVec_fr]
  have hk : (⟨sig (enc8 f) j, sig_lt _ _⟩ : Fin 8) = σ j := Fin.ext hsig
  rw [hk, hsgn]
  by_cases h1 : S *ᵥ fr j = fr (σ j)
  · rw [if_pos h1, h1]; simp [fr]
  · rw [if_neg h1]
    have h2 : S *ᵥ fr j = -fr (σ j) := (hσ j).resolve_left h1
    rw [h2]; simp [fr]


/-! ### Isometries and the parity of the sign changes -/

lemma mon_orth (c : ℕ) (hinj : ∀ i j : Fin 8, sig c i = sig c j → i = j) :
    (mon c)ᵀ * mon c = 1 := by
  ext i j
  rw [mul_apply, Finset.sum_eq_single (⟨sig c i, sig_lt c i⟩ : Fin 8)]
  · simp only [transpose_apply, mon_self]
    by_cases h : i = j
    · subst h; rw [mon_self]; simp only [Matrix.one_apply_eq]; split_ifs <;> norm_num
    · have : sig c j ≠ sig c i := fun e => h (hinj i j e.symm)
      simp only [mon, if_neg this, Matrix.one_apply_ne h, mul_zero]
  · intro k _ hk
    have : sig c i ≠ k.val := fun h => hk (Fin.ext h.symm)
    simp [mon, this]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma dcL_gram : dcLᵀ * E8 * dcL = (4 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ) := by decide +kernel

/-- A matrix representing an honest signed permutation is an isometry of `E8`. -/
lemma iso_of_repC {N : Matrix (Fin 8) (Fin 8) ℤ} {c : ℕ} (h : RepC N c)
    (horth : (mon c)ᵀ * mon c = 1) : Nᵀ * E8 * N = E8 := by
  have key : dcLᵀ * (Nᵀ * E8 * N) * dcL = dcLᵀ * E8 * dcL := by
    have e1 : dcLᵀ * (Nᵀ * E8 * N) * dcL = (N * dcL)ᵀ * E8 * (N * dcL) := by
      simp only [transpose_mul, Matrix.mul_assoc]
    rw [e1, h, dcL_gram]
    have e2 : (dcL * mon c)ᵀ * E8 * (dcL * mon c) = (mon c)ᵀ * (dcLᵀ * E8 * dcL) * mon c := by
      simp only [transpose_mul, Matrix.mul_assoc]
    rw [e2, dcL_gram, Matrix.mul_smul, Matrix.mul_one, Matrix.smul_mul, horth]
  have hd : dcᵀ * dcLᵀ = (4 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ) := by
    rw [← transpose_mul, dcL_mul_dc, transpose_smul, transpose_one]
  have k2 : dcᵀ * (dcLᵀ * (Nᵀ * E8 * N) * dcL) * dc = dcᵀ * (dcLᵀ * E8 * dcL) * dc := by
    rw [key]
  have expand : ∀ X : Matrix (Fin 8) (Fin 8) ℤ, dcᵀ * (dcLᵀ * X * dcL) * dc = (16 : ℤ) • X := by
    intro X
    have : dcᵀ * (dcLᵀ * X * dcL) * dc = (dcᵀ * dcLᵀ) * X * (dcL * dc) := by
      simp only [Matrix.mul_assoc]
    rw [this, hd, dcL_mul_dc]
    simp only [Matrix.smul_mul, Matrix.one_mul, Matrix.mul_smul, Matrix.mul_one, smul_smul]
    norm_num
  rw [expand, expand] at k2
  ext i j
  have := congrFun (congrFun k2 i) j
  simp only [Matrix.smul_apply, smul_eq_mul] at this
  omega

/-- A code realised by an integral isometry. -/
def IntIso (c : ℕ) : Prop := ∃ N : Matrix (Fin 8) (Fin 8) ℤ, RepC N c ∧ Nᵀ * E8 * N = E8

lemma intIso_cid : IntIso cid := ⟨1, repC_one, by simp⟩

lemma intIso_mul {a b : ℕ} (ha : IntIso a) (hb : IntIso b) : IntIso (cmul a b) := by
  obtain ⟨N, hN, hNi⟩ := ha
  obtain ⟨M, hM, hMi⟩ := hb
  refine ⟨N * M, repC_mul hN hM, ?_⟩
  rw [transpose_mul]
  calc Mᵀ * Nᵀ * E8 * (N * M) = Mᵀ * (Nᵀ * E8 * N) * M := by simp only [Matrix.mul_assoc]
    _ = E8 := by rw [hNi, hMi]

lemma intIso_foldr (l : List ℕ) (h : ∀ x ∈ l, IntIso x) : IntIso (l.foldr cmul cid) := by
  induction l with
  | nil => exact intIso_cid
  | cons x t ih =>
    simp only [List.foldr_cons]
    exact intIso_mul (h x (by simp)) (ih (fun y hy => h y (by simp [hy])))

/-- The candidate integral matrix of a code. -/
def Smat (c : ℕ) : Matrix (Fin 8) (Fin 8) ℤ := fun i j => (dcL * mon c * dc) i j / 4

lemma ones_vecMul_mon (c : ℕ) (j : Fin 8) :
    ((fun _ => (1 : ℤ)) ᵥ* mon c) j = if sgn c j = 1 then -1 else 1 := by
  simp only [vecMul, dotProduct, one_mul]
  rw [Finset.sum_eq_single (⟨sig c j, sig_lt c j⟩ : Fin 8)]
  · exact mon_self c j
  · intro k _ hk
    have : sig c j ≠ k.val := fun h => hk (Fin.ext h.symm)
    simp [mon, this]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma sign_eq (s : ℕ) (hs : s < 2) : (if s = 1 then (-1 : ℤ) else 1) = 1 - 2 * (s : ℤ) := by
  interval_cases s <;> norm_num

lemma dc_col0 : dc 0 0 = 1 ∧ dc 1 0 = -1 ∧ dc 2 0 = -1 ∧ dc 3 0 = -1 ∧ dc 4 0 = -1 ∧
    dc 5 0 = -1 ∧ dc 6 0 = -1 ∧ dc 7 0 = 1 := by
  decide +kernel

/-- **Integral frame-monomial matrices change an even number of signs.** -/
lemma sgn_sum_even {N : Matrix (Fin 8) (Fin 8) ℤ} {c : ℕ} (h : RepC N c) :
    (sgn c 0 + sgn c 1 + sgn c 2 + sgn c 3 + sgn c 4 + sgn c 5 + sgn c 6 + sgn c 7) % 2 = 0 := by
  let w : Fin 8 → ℤ := ![-1, 1, 0, 0, 0, 0, 0, 0]
  have hw : w ᵥ* dcL = fun _ => 1 := by decide +kernel
  have e1 : ((w ᵥ* N) ᵥ* dcL) ᵥ* dc = (4 : ℤ) • (w ᵥ* N) := by
    rw [vecMul_vecMul, dcL_mul_dc, vecMul_smul, vecMul_one]
  have e2 : (w ᵥ* N) ᵥ* dcL = (fun _ => (1 : ℤ)) ᵥ* mon c := by
    rw [vecMul_vecMul, h, ← vecMul_vecMul, hw]
  rw [e2] at e1
  have e3 := congrFun e1 0
  simp only [Pi.smul_apply, smul_eq_mul] at e3
  rw [vecMul, dotProduct, Fin.sum_univ_eight] at e3
  simp only [ones_vecMul_mon] at e3
  have hc := dc_col0
  obtain ⟨d0, d1, d2, d3, d4, d5, d6, d7⟩ := hc
  rw [d0, d1, d2, d3, d4, d5, d6, d7] at e3
  simp only [sign_eq _ (sgn_lt _ _)] at e3
  simp only [Fin.isValue, Fin.val_zero, Fin.val_one, Fin.val_two] at e3
  have v3 : ((3 : Fin 8) : ℕ) = 3 := rfl
  have v4 : ((4 : Fin 8) : ℕ) = 4 := rfl
  have v5 : ((5 : Fin 8) : ℕ) = 5 := rfl
  have v6 : ((6 : Fin 8) : ℕ) = 6 := rfl
  have v7 : ((7 : Fin 8) : ℕ) = 7 := rfl
  rw [v3, v4, v5, v6, v7] at e3
  omega

end R18
end B905.LatticeL
end

/-! ## from `B905L_R18_Fast` -/
section
/-!
# Round 18 (part 3): kernel-friendly arithmetic on codes

`cmulF` computes `cmul` with shifts and masks only; `cmulF_eq` proves that both agree.  Checks
that are run by `decide +kernel` use the fast versions.
-/

namespace B905.LatticeL
namespace R18

lemma land_eq' (x y : ℕ) : Nat.land x y = x &&& y := rfl
lemma shiftRight_eq' (x y : ℕ) : Nat.shiftRight x y = x >>> y := rfl
lemma shiftLeft_eq' (x y : ℕ) : Nat.shiftLeft x y = x <<< y := rfl
lemma xor_eq' (x y : ℕ) : Nat.xor x y = x ^^^ y := rfl

lemma shiftRight_land15 (c s : ℕ) : Nat.land (Nat.shiftRight c (4 * s)) 15 = fld c s := by
  rw [land_eq', shiftRight_eq']
  have h1 : (c >>> (4 * s)) &&& 15 = (c >>> (4 * s)) % 2 ^ 4 :=
    Nat.and_two_pow_sub_one_eq_mod _ 4
  rw [h1, Nat.shiftRight_eq_div_pow, fld, pow_mul]
  norm_num

lemma land7_of_lt (y : ℕ) (hy : y < 16) : Nat.land y 7 = y % 8 := by
  interval_cases y <;> rfl

lemma land8_of_lt (y : ℕ) (hy : y < 16) : Nat.land y 8 = 8 * (y / 8) := by
  interval_cases y <;> rfl

lemma land_land15 (x m : ℕ) (hm : m < 16) : Nat.land x m = Nat.land (Nat.land x 15) m := by
  simp only [land_eq']
  apply Nat.eq_of_testBit_eq
  intro i
  simp only [Nat.testBit_and]
  by_cases hi : i < 4
  · have : Nat.testBit 15 i = true := by interval_cases i <;> rfl
    rw [this]; simp
  · have : Nat.testBit m i = false := by
      apply Nat.testBit_eq_false_of_lt
      calc m < 16 := hm
        _ = 2 ^ 4 := by norm_num
        _ ≤ 2 ^ i := Nat.pow_le_pow_right (by norm_num) (by omega)
    rw [this]; simp

lemma xor_flip (g s : ℕ) (hg : g < 16) (hs : s < 2) :
    Nat.xor g (8 * s) = g % 8 + 8 * ((g / 8 + s) % 2) := by
  interval_cases g <;> interval_cases s <;> rfl

/-- One output field of the fast product. -/
def fF (a b s : ℕ) : ℕ :=
  Nat.xor (Nat.land (Nat.shiftRight a (Nat.mul 4 (Nat.land (Nat.shiftRight b s) 7))) 15)
    (Nat.land (Nat.shiftRight b s) 8)

/-- Fast product of codes. -/
def cmulF (a b : ℕ) : ℕ :=
  Nat.add (Nat.add (Nat.add (fF a b 0) (Nat.shiftLeft (fF a b 4) 4))
      (Nat.add (Nat.shiftLeft (fF a b 8) 8) (Nat.shiftLeft (fF a b 12) 12)))
    (Nat.add (Nat.add (Nat.shiftLeft (fF a b 16) 16) (Nat.shiftLeft (fF a b 20) 20))
      (Nat.add (Nat.shiftLeft (fF a b 24) 24) (Nat.shiftLeft (fF a b 28) 28)))

lemma fF_eq (a b j : ℕ) :
    fF a b (4 * j) = sig a (sig b j) + 8 * ((sgn a (sig b j) + sgn b j) % 2) := by
  unfold fF
  have hb : Nat.land (Nat.shiftRight b (4 * j)) 15 = fld b j := shiftRight_land15 b j
  have h7 : Nat.land (Nat.shiftRight b (4 * j)) 7 = sig b j := by
    rw [land_land15 _ 7 (by norm_num), hb, land7_of_lt _ (fld_lt b j)]; rfl
  have h8 : Nat.land (Nat.shiftRight b (4 * j)) 8 = 8 * sgn b j := by
    rw [land_land15 _ 8 (by norm_num), hb, land8_of_lt _ (fld_lt b j)]; rfl
  have hm : Nat.mul 4 (sig b j) = 4 * sig b j := rfl
  rw [h7, h8, hm, shiftRight_land15, xor_flip _ _ (fld_lt _ _) (sgn_lt _ _)]
  rfl

lemma cmulF_eq (a b : ℕ) : cmulF a b = cmul a b := by
  have e : ∀ j, fF a b (4 * j) = sig a (sig b j) + 8 * ((sgn a (sig b j) + sgn b j) % 2) :=
    fF_eq a b
  have e0 := e 0; have e1 := e 1; have e2 := e 2; have e3 := e 3
  have e4 := e 4; have e5 := e 5; have e6 := e 6; have e7 := e 7
  simp only [Nat.mul_zero, Nat.mul_one] at e0 e1 e2 e3 e4 e5 e6 e7
  norm_num at e2 e3 e4 e5 e6 e7
  unfold cmulF cmul enc8
  simp only [shiftLeft_eq', Nat.shiftLeft_eq, Nat.add_eq]
  rw [e0, e1, e2, e3, e4, e5, e6, e7]
  ring

end R18
end B905.LatticeL
end

/-! ## from `B905L_R18_Valid` -/
section
/-!
# Round 18 (part 4): every even signed permutation of the frame is an integral isometry

`ValidC c`: the code `c` is a signed permutation (injective permutation part) with an even
number of sign changes.  `intIso_of_valid` realises it by an integral isometry of `E8`.
-/

open Matrix

namespace B905.LatticeL
namespace R18

open R17

/-- Sum of the eight sign bits. -/
def sgnSum (c : ℕ) : ℕ :=
  sgn c 0 + sgn c 1 + sgn c 2 + sgn c 3 + sgn c 4 + sgn c 5 + sgn c 6 + sgn c 7

/-- A valid code: honest signed permutation with an even number of sign changes. -/
def ValidC (c : ℕ) : Prop :=
  c < 16 ^ 8 ∧ (∀ i j : Fin 8, sig c i = sig c j → i = j) ∧ sgnSum c % 2 = 0

/-- The code of a permutation of the frame coordinates. -/
def pcode (σ : Equiv.Perm (Fin 8)) : ℕ := enc8 (fun j => if h : j < 8 then (σ ⟨j, h⟩ : ℕ) else 0)

lemma pcode_field_lt (σ : Equiv.Perm (Fin 8)) (j : ℕ) :
    (if h : j < 8 then (σ ⟨j, h⟩ : ℕ) else 0) < 16 := by
  split_ifs
  · have := (σ ⟨j, by assumption⟩).2; omega
  · omega

lemma fld_pcode (σ : Equiv.Perm (Fin 8)) (j : Fin 8) : fld (pcode σ) j = σ j := by
  rw [pcode, fld_enc8 _ (pcode_field_lt σ) j j.2, dif_pos j.2]

lemma sig_pcode (σ : Equiv.Perm (Fin 8)) (j : Fin 8) : sig (pcode σ) j = σ j := by
  unfold sig; rw [fld_pcode]; have := (σ j).2; omega

lemma sgn_pcode (σ : Equiv.Perm (Fin 8)) (j : Fin 8) : sgn (pcode σ) j = 0 := by
  unfold sgn; rw [fld_pcode]; have := (σ j).2; omega

lemma pcode_lt (σ : Equiv.Perm (Fin 8)) : pcode σ < 16 ^ 8 := enc8_lt _ (pcode_field_lt σ)

lemma pcode_one : pcode 1 = cid := by
  apply code_ext (pcode_lt 1) cid_lt
  intro j hj
  rw [fld_pcode 1 ⟨j, hj⟩, fld_cid j hj]
  rfl

lemma pcode_mul (σ τ : Equiv.Perm (Fin 8)) : pcode (σ * τ) = cmul (pcode σ) (pcode τ) := by
  apply code_ext (pcode_lt _) (cmul_lt _ _)
  intro j hj
  rw [fld_cmul _ _ j hj, fld_pcode _ ⟨j, hj⟩]
  have h1 : sig (pcode τ) j = τ ⟨j, hj⟩ := sig_pcode τ ⟨j, hj⟩
  have h2 : sgn (pcode τ) j = 0 := sgn_pcode τ ⟨j, hj⟩
  rw [h1, h2, sig_pcode σ (τ ⟨j, hj⟩), sgn_pcode σ (τ ⟨j, hj⟩)]
  simp [Equiv.Perm.mul_apply]

lemma pcode_swap_valid : ∀ x y : Fin 8,
    RepC (Smat (pcode (Equiv.swap x y))) (pcode (Equiv.swap x y)) := by
  unfold RepC; decide +kernel

lemma intIso_pcode_swap (x y : Fin 8) : IntIso (pcode (Equiv.swap x y)) := by
  refine ⟨_, pcode_swap_valid x y, iso_of_repC (pcode_swap_valid x y) (mon_orth _ ?_)⟩
  intro i j h
  rw [sig_pcode, sig_pcode] at h
  exact (Equiv.swap x y).injective (Fin.ext h)

lemma intIso_pcode (σ : Equiv.Perm (Fin 8)) : IntIso (pcode σ) := by
  induction σ using Equiv.Perm.swap_induction_on with
  | one => rw [pcode_one]; exact intIso_cid
  | swap_mul f x y _ ih => rw [pcode_mul]; exact intIso_mul (intIso_pcode_swap x y) ih

/-! ### Diagonal sign changes -/

/-- The diagonal code with sign bits `m / 2^j % 2`. -/
def dcode (m : ℕ) : ℕ := enc8 (fun j => j + 8 * (m / 2 ^ j % 2))

/-- Generators: sign changes of the coordinates `0` and `j`. -/
def dgen (j : ℕ) : ℕ := dcode (1 + 2 ^ j)

/-- Product of the generators selected by the bits `1..7` of `m`. -/
def dprod (m : ℕ) : ℕ :=
  ((List.range' 1 7).filter (fun j => m / 2 ^ j % 2 == 1)).foldr (fun j acc => cmul (dgen j) acc) cid

lemma dgen_rep : ∀ j ∈ List.range' 1 7, RepC (Smat (dgen j)) (dgen j) := by
  unfold RepC; decide +kernel

lemma dgen_inj : ∀ j ∈ List.range' 1 7, ∀ a b : Fin 8, sig (dgen j) a = sig (dgen j) b → a = b := by
  decide +kernel

lemma intIso_dgen (j : ℕ) (hj : j ∈ List.range' 1 7) : IntIso (dgen j) :=
  ⟨_, dgen_rep j hj, iso_of_repC (dgen_rep j hj) (mon_orth _ (dgen_inj j hj))⟩

lemma intIso_dprod (m : ℕ) : IntIso (dprod m) := by
  unfold dprod
  generalize hl : (List.range' 1 7).filter (fun j => m / 2 ^ j % 2 == 1) = l
  have hsub : ∀ j ∈ l, j ∈ List.range' 1 7 := by
    intro j hj; rw [← hl] at hj; exact (List.mem_filter.1 hj).1
  clear hl
  induction l with
  | nil => exact intIso_cid
  | cons x t ih =>
    simp only [List.foldr_cons]
    exact intIso_mul (intIso_dgen x (hsub x (by simp))) (ih (fun j hj => hsub j (by simp [hj])))

/-- Even sign patterns factor through the pair generators. -/
lemma dcode_eq_dprod : ∀ m < 256, (m % 2 + m / 2 % 2 + m / 4 % 2 + m / 8 % 2 + m / 16 % 2 +
    m / 32 % 2 + m / 64 % 2 + m / 128 % 2) % 2 = 0 → dcode m = dprod m := by
  decide +kernel

/-! ### The general case -/

lemma valid_perm (c : ℕ) (hinj : ∀ i j : Fin 8, sig c i = sig c j → i = j) :
    ∃ σ : Equiv.Perm (Fin 8), ∀ j : Fin 8, (σ j : ℕ) = sig c j := by
  let f : Fin 8 → Fin 8 := fun j => ⟨sig c j, sig_lt c j⟩
  have hf : Function.Injective f := fun i j h => hinj i j (congrArg Fin.val h)
  exact ⟨Equiv.ofBijective f (Finite.injective_iff_bijective.1 hf), fun j => rfl⟩

/-- The sign bits of a code, as a mask. -/
def sgnMask (c : ℕ) : ℕ :=
  sgn c 0 + 2 * sgn c 1 + 4 * sgn c 2 + 8 * sgn c 3 + 16 * sgn c 4 + 32 * sgn c 5 +
    64 * sgn c 6 + 128 * sgn c 7

lemma sgnMask_lt (c : ℕ) : sgnMask c < 256 := by
  have s0 := sgn_lt c 0; have s1 := sgn_lt c 1; have s2 := sgn_lt c 2; have s3 := sgn_lt c 3
  have s4 := sgn_lt c 4; have s5 := sgn_lt c 5; have s6 := sgn_lt c 6; have s7 := sgn_lt c 7
  unfold sgnMask; omega

lemma sgnMask_bit (c j : ℕ) (hj : j < 8) : sgnMask c / 2 ^ j % 2 = sgn c j := by
  have s0 := sgn_lt c 0; have s1 := sgn_lt c 1; have s2 := sgn_lt c 2; have s3 := sgn_lt c 3
  have s4 := sgn_lt c 4; have s5 := sgn_lt c 5; have s6 := sgn_lt c 6; have s7 := sgn_lt c 7
  unfold sgnMask
  interval_cases j <;> simp only [pow_zero, Nat.div_one, Nat.reducePow] <;> omega

lemma sgnMask_even (c : ℕ) (hev : sgnSum c % 2 = 0) :
    (sgnMask c % 2 + sgnMask c / 2 % 2 + sgnMask c / 4 % 2 + sgnMask c / 8 % 2 +
      sgnMask c / 16 % 2 + sgnMask c / 32 % 2 + sgnMask c / 64 % 2 + sgnMask c / 128 % 2) % 2
      = 0 := by
  have h0 : sgnMask c % 2 = sgn c 0 := by simpa using sgnMask_bit c 0 (by norm_num)
  have h1 : sgnMask c / 2 % 2 = sgn c 1 := by simpa using sgnMask_bit c 1 (by norm_num)
  have h2 : sgnMask c / 4 % 2 = sgn c 2 := by simpa using sgnMask_bit c 2 (by norm_num)
  have h3 : sgnMask c / 8 % 2 = sgn c 3 := by simpa using sgnMask_bit c 3 (by norm_num)
  have h4 : sgnMask c / 16 % 2 = sgn c 4 := by simpa using sgnMask_bit c 4 (by norm_num)
  have h5 : sgnMask c / 32 % 2 = sgn c 5 := by simpa using sgnMask_bit c 5 (by norm_num)
  have h6 : sgnMask c / 64 % 2 = sgn c 6 := by simpa using sgnMask_bit c 6 (by norm_num)
  have h7 : sgnMask c / 128 % 2 = sgn c 7 := by simpa using sgnMask_bit c 7 (by norm_num)
  rw [h0, h1, h2, h3, h4, h5, h6, h7]
  exact hev

lemma dcode_field_lt (m j : ℕ) : j < 8 → j + 8 * (m / 2 ^ j % 2) < 16 := by
  intro hj; have := Nat.mod_lt (m / 2 ^ j) (by norm_num : 2 > 0); omega

lemma sig_dcode (m j : ℕ) (hj : j < 8) : sig (dcode m) j = j := by
  unfold sig dcode; rw [fld_enc8' _ (dcode_field_lt m) j hj]
  have := Nat.mod_lt (m / 2 ^ j) (by norm_num : 2 > 0); omega

lemma sgn_dcode (m j : ℕ) (hj : j < 8) : sgn (dcode m) j = m / 2 ^ j % 2 := by
  unfold sgn dcode; rw [fld_enc8' _ (dcode_field_lt m) j hj]
  have := Nat.mod_lt (m / 2 ^ j) (by norm_num : 2 > 0); omega

lemma valid_decomp (c : ℕ) (hlt : c < 16 ^ 8) (σ : Equiv.Perm (Fin 8))
    (hσ : ∀ j : Fin 8, (σ j : ℕ) = sig c j) : c = cmul (pcode σ) (dcode (sgnMask c)) := by
  apply code_ext hlt (cmul_lt _ _)
  intro j hj
  have e1 : sig (pcode σ) j = sig c j := (sig_pcode σ ⟨j, hj⟩).trans (hσ ⟨j, hj⟩)
  have e2 : sgn (pcode σ) j = 0 := sgn_pcode σ ⟨j, hj⟩
  simp only [fld_cmul _ _ j hj, sig_dcode _ j hj, sgn_dcode _ j hj, sgnMask_bit c j hj, e1, e2]
  have := sgn_lt c j
  have := fld_eq c j
  omega

/-- **Every valid code is realised by an integral isometry of `E8`.** -/
theorem intIso_of_valid {c : ℕ} (hc : ValidC c) : IntIso c := by
  obtain ⟨hlt, hinj, hev⟩ := hc
  obtain ⟨σ, hσ⟩ := valid_perm c hinj
  have hd : IntIso (dcode (sgnMask c)) := by
    rw [dcode_eq_dprod _ (sgnMask_lt c) (sgnMask_even c hev)]
    exact intIso_dprod _
  have h := intIso_mul (intIso_pcode σ) hd
  rw [← valid_decomp c hlt σ hσ] at h
  exact h

end R18
end B905.LatticeL
end

/-! ## from `B905L_R18_EncData` -/
section
/-!
# Round 18 (data): tables for the encoding of the Sylow 2-subgroup `P2 = D ⋊ Q`

Generated by `scripts/R18/mk_enc.py`.  An element of `P2` is encoded as `e = m + 256 q`
(`m < 256` a sign mask, `q < 128` an index into `QLt`), standing for the code
`cmul (dcode m) (qlc q)`.
* `QLt`: the 128 permutation codes of `Q` (32 bits each);
* `PBt`: `pb q m`, the mask `m` transported by the permutation `qlc q` (8 bits each);
* `QMt`: `qm a b`, the index of `qlc a * qlc b` (7 bits each).
-/

namespace B905.LatticeL
namespace R18

def QLt : ℕ := 0x123456710234567013245671032456701235467102354670132546710325467012345761023457601324576103245760123547610235476013254761032547623014567231045673201456732104567230154672310546732015467321054672301457623104576320145763210457623015476231054763201547632105476012367451023674501326745103267450123675410236754013267541032675401237645102376450132764510327645012376541023765401327654103276542301674523106745320167453210674523016754231067543201675432106754230176452310764532017645321076452301765423107654320176543210765445670123456710234567013245671032546701235467102354670132546710324576012345761023457601324576103254760123547610235476013254761032456723014567231045673201456732105467230154672310546732015467321045762301457623104576320145763210547623015476231054763201547632106745012367451023674501326745103267540123675410236754013267541032764501237645102376450132764510327654012376541023765401327654103267452301674523106745320167453210675423016754231067543201675432107645230176452310764532017645321076542301765423107654320176543210

def PBt : ℕ := 0xff7fbf3fdf5f9f1fef6faf2fcf4f8f0ff777b737d7579717e767a727c7478707fb7bbb3bdb5b9b1beb6bab2bcb4b8b0bf373b333d3539313e363a323c3438303fd7dbd3ddd5d9d1ded6dad2dcd4d8d0df575b535d5559515e565a525c5458505f979b939d9599919e969a929c9498909f171b131d1519111e161a121c1418101fe7ebe3ede5e9e1eee6eae2ece4e8e0ef676b636d6569616e666a626c6468606fa7aba3ada5a9a1aea6aaa2aca4a8a0af272b232d2529212e262a222c2428202fc7cbc3cdc5c9c1cec6cac2ccc4c8c0cf474b434d4549414e464a424c4448404f878b838d8589818e868a828c8488808f070b030d0509010e060a020c0408000ff7fbf3fdf5f9f1fef6faf2fcf4f8f0ff777b737d7579717e767a727c7478707fb7bbb3bdb5b9b1beb6bab2bcb4b8b0bf373b333d3539313e363a323c3438303fe7ebe3ede5e9e1eee6eae2ece4e8e0ef676b636d6569616e666a626c6468606fa7aba3ada5a9a1aea6aaa2aca4a8a0af272b232d2529212e262a222c2428202fd7dbd3ddd5d9d1ded6dad2dcd4d8d0df575b535d5559515e565a525c5458505f979b939d9599919e969a929c9498909f171b131d1519111e161a121c1418101fc7cbc3cdc5c9c1cec6cac2ccc4c8c0cf474b434d4549414e464a424c4448404f878b838d8589818e868a828c8488808f070b030d0509010e060a020c0408000ff7fbf3fdf5f9f1fef6faf2fcf4f8f0ffb7bbb3bdb5b9b1beb6bab2bcb4b8b0bf777b737d7579717e767a727c7478707f373b333d3539313e363a323c3438303fd7dbd3ddd5d9d1ded6dad2dcd4d8d0df979b939d9599919e969a929c9498909f575b535d5559515e565a525c5458505f171b131d1519111e161a121c1418101fe7ebe3ede5e9e1eee6eae2ece4e8e0efa7aba3ada5a9a1aea6aaa2aca4a8a0af676b636d6569616e666a626c6468606f272b232d2529212e262a222c2428202fc7cbc3cdc5c9c1cec6cac2ccc4c8c0cf878b838d8589818e868a828c8488808f474b434d4549414e464a424c4448404f070b030d0509010e060a020c0408000ff7fbf3fdf5f9f1fef6faf2fcf4f8f0ffb7bbb3bdb5b9b1beb6bab2bcb4b8b0bf777b737d7579717e767a727c7478707f373b333d3539313e363a323c3438303fe7ebe3ede5e9e1eee6eae2ece4e8e0efa7aba3ada5a9a1aea6aaa2aca4a8a0af676b636d6569616e666a626c6468606f272b232d2529212e262a222c2428202fd7dbd3ddd5d9d1ded6dad2dcd4d8d0df979b939d9599919e969a929c9498909f575b535d5559515e565a525c5458505f171b131d1519111e161a121c1418101fc7cbc3cdc5c9c1cec6cac2ccc4c8c0cf878b838d8589818e868a828c8488808f474b434d4549414e464a424c4448404f070b030d0509010e060a020c0408000ff7fbf3fef6faf2fdf5f9f1fcf4f8f0ff777b737e767a727d7579717c7478707fb7bbb3beb6bab2bdb5b9b1bcb4b8b0bf373b333e363a323d3539313c3438303fd7dbd3ded6dad2ddd5d9d1dcd4d8d0df575b535e565a525d5559515c5458505f979b939e969a929d9599919c9498909f171b131e161a121d1519111c1418101fe7ebe3eee6eae2ede5e9e1ece4e8e0ef676b636e666a626d6569616c6468606fa7aba3aea6aaa2ada5a9a1aca4a8a0af272b232e262a222d2529212c2428202fc7cbc3cec6cac2cdc5c9c1ccc4c8c0cf474b434e464a424d4549414c4448404f878b838e868a828d8589818c8488808f070b030e060a020d0509010c0408000ff7fbf3fef6faf2fdf5f9f1fcf4f8f0ff777b737e767a727d7579717c7478707fb7bbb3beb6bab2bdb5b9b1bcb4b8b0bf373b333e363a323d3539313c3438303fe7ebe3eee6eae2ede5e9e1ece4e8e0ef676b636e666a626d6569616c6468606fa7aba3aea6aaa2ada5a9a1aca4a8a0af272b232e262a222d2529212c2428202fd7dbd3ded6dad2ddd5d9d1dcd4d8d0df575b535e565a525d5559515c5458505f979b939e969a929d9599919c9498909f171b131e161a121d1519111c1418101fc7cbc3cec6cac2cdc5c9c1ccc4c8c0cf474b434e464a424d4549414c4448404f878b838e868a828d8589818c8488808f070b030e060a020d0509010c0408000ff7fbf3fef6faf2fdf5f9f1fcf4f8f0ffb7bbb3beb6bab2bdb5b9b1bcb4b8b0bf777b737e767a727d7579717c7478707f373b333e363a323d3539313c3438303fd7dbd3ded6dad2ddd5d9d1dcd4d8d0df979b939e969a929d9599919c9498909f575b535e565a525d5559515c5458505f171b131e161a121d1519111c1418101fe7ebe3eee6eae2ede5e9e1ece4e8e0efa7aba3aea6aaa2ada5a9a1aca4a8a0af676b636e666a626d6569616c6468606f272b232e262a222d2529212c2428202fc7cbc3cec6cac2cdc5c9c1ccc4c8c0cf878b838e868a828d8589818c8488808f474b434e464a424d4549414c4448404f070b030e060a020d0509010c0408000ff7fbf3fef6faf2fdf5f9f1fcf4f8f0ffb7bbb3beb6bab2bdb5b9b1bcb4b8b0bf777b737e767a727d7579717c7478707f373b333e363a323d3539313c3438303fe7ebe3eee6eae2ede5e9e1ece4e8e0efa7aba3aea6aaa2ada5a9a1aca4a8a0af676b636e666a626d6569616c6468606f272b232e262a222d2529212c2428202fd7dbd3ded6dad2ddd5d9d1dcd4d8d0df979b939e969a929d9599919c9498909f575b535e565a525d5559515c5458505f171b131e161a121d1519111c1418101fc7cbc3cec6cac2cdc5c9c1ccc4c8c0cf878b838e868a828d8589818c8488808f474b434e464a424d4549414c4448404f070b030e060a020d0509010c0408000ffbf7f3fdf9f5f1fefaf6f2fcf8f4f0ff7b77737d7975717e7a76727c7874707fbbb7b3bdb9b5b1bebab6b2bcb8b4b0bf3b37333d3935313e3a36323c3834303fdbd7d3ddd9d5d1dedad6d2dcd8d4d0df5b57535d5955515e5a56525c5854505f9b97939d9995919e9a96929c9894909f1b17131d1915111e1a16121c1814101febe7e3ede9e5e1eeeae6e2ece8e4e0ef6b67636d6965616e6a66626c6864606faba7a3ada9a5a1aeaaa6a2aca8a4a0af2b27232d2925212e2a26222c2824202fcbc7c3cdc9c5c1cecac6c2ccc8c4c0cf4b47434d4945414e4a46424c4844404f8b87838d8985818e8a86828c8884808f0b07030d0905010e0a06020c0804000ffbf7f3fdf9f5f1fefaf6f2fcf8f4f0ff7b77737d7975717e7a76727c7874707fbbb7b3bdb9b5b1bebab6b2bcb8b4b0bf3b37333d3935313e3a36323c3834303febe7e3ede9e5e1eeeae6e2ece8e4e0ef6b67636d6965616e6a66626c6864606faba7a3ada9a5a1aeaaa6a2aca8a4a0af2b27232d2925212e2a26222c2824202fdbd7d3ddd9d5d1dedad6d2dcd8d4d0df5b57535d5955515e5a56525c5854505f9b97939d9995919e9a96929c9894909f1b17131d1915111e1a16121c1814101fcbc7c3cdc9c5c1cecac6c2ccc8c4c0cf4b47434d4945414e4a46424c4844404f8b87838d8985818e8a86828c8884808f0b07030d0905010e0a06020c0804000ffbf7f3fdf9f5f1fefaf6f2fcf8f4f0ffbbb7b3bdb9b5b1bebab6b2bcb8b4b0bf7b77737d7975717e7a76727c7874707f3b37333d3935313e3a36323c3834303fdbd7d3ddd9d5d1dedad6d2dcd8d4d0df9b97939d9995919e9a96929c9894909f5b57535d5955515e5a56525c5854505f1b17131d1915111e1a16121c1814101febe7e3ede9e5e1eeeae6e2ece8e4e0efaba7a3ada9a5a1aeaaa6a2aca8a4a0af6b67636d6965616e6a66626c6864606f2b27232d2925212e2a26222c2824202fcbc7c3cdc9c5c1cecac6c2ccc8c4c0cf8b87838d8985818e8a86828c8884808f4b47434d4945414e4a46424c4844404f0b07030d0905010e0a06020c0804000ffbf7f3fdf9f5f1fefaf6f2fcf8f4f0ffbbb7b3bdb9b5b1bebab6b2bcb8b4b0bf7b77737d7975717e7a76727c7874707f3b37333d3935313e3a36323c3834303febe7e3ede9e5e1eeeae6e2ece8e4e0efaba7a3ada9a5a1aeaaa6a2aca8a4a0af6b67636d6965616e6a66626c6864606f2b27232d2925212e2a26222c2824202fdbd7d3ddd9d5d1dedad6d2dcd8d4d0df9b97939d9995919e9a96929c9894909f5b57535d5955515e5a56525c5854505f1b17131d1915111e1a16121c1814101fcbc7c3cdc9c5c1cecac6c2ccc8c4c0cf8b87838d8985818e8a86828c8884808f4b47434d4945414e4a46424c4844404f0b07030d0905010e0a06020c0804000ffbf7f3fefaf6f2fdf9f5f1fcf8f4f0ff7b77737e7a76727d7975717c7874707fbbb7b3bebab6b2bdb9b5b1bcb8b4b0bf3b37333e3a36323d3935313c3834303fdbd7d3dedad6d2ddd9d5d1dcd8d4d0df5b57535e5a56525d5955515c5854505f9b97939e9a96929d9995919c9894909f1b17131e1a16121d1915111c1814101febe7e3eeeae6e2ede9e5e1ece8e4e0ef6b67636e6a66626d6965616c6864606faba7a3aeaaa6a2ada9a5a1aca8a4a0af2b27232e2a26222d2925212c2824202fcbc7c3cecac6c2cdc9c5c1ccc8c4c0cf4b47434e4a46424d4945414c4844404f8b87838e8a86828d8985818c8884808f0b07030e0a06020d0905010c0804000ffbf7f3fefaf6f2fdf9f5f1fcf8f4f0ff7b77737e7a76727d7975717c7874707fbbb7b3bebab6b2bdb9b5b1bcb8b4b0bf3b37333e3a36323d3935313c3834303febe7e3eeeae6e2ede9e5e1ece8e4e0ef6b67636e6a66626d6965616c6864606faba7a3aeaaa6a2ada9a5a1aca8a4a0af2b27232e2a26222d2925212c2824202fdbd7d3dedad6d2ddd9d5d1dcd8d4d0df5b57535e5a56525d5955515c5854505f9b97939e9a96929d9995919c9894909f1b17131e1a16121d1915111c1814101fcbc7c3cecac6c2cdc9c5c1ccc8c4c0cf4b47434e4a46424d4945414c4844404f8b87838e8a86828d8985818c8884808f0b07030e0a06020d0905010c0804000ffbf7f3fefaf6f2fdf9f5f1fcf8f4f0ffbbb7b3bebab6b2bdb9b5b1bcb8b4b0bf7b77737e7a76727d7975717c7874707f3b37333e3a36323d3935313c3834303fdbd7d3dedad6d2ddd9d5d1dcd8d4d0df9b97939e9a96929d9995919c9894909f5b57535e5a56525d5955515c5854505f1b17131e1a16121d1915111c1814101febe7e3eeeae6e2ede9e5e1ece8e4e0efaba7a3aeaaa6a2ada9a5a1aca8a4a0af6b67636e6a66626d6965616c6864606f2b27232e2a26222d2925212c2824202fcbc7c3cecac6c2cdc9c5c1ccc8c4c0cf8b87838e8a86828d8985818c8884808f4b47434e4a46424d4945414c4844404f0b07030e0a06020d0905010c0804000ffbf7f3fefaf6f2fdf9f5f1fcf8f4f0ffbbb7b3bebab6b2bdb9b5b1bcb8b4b0bf7b77737e7a76727d7975717c7874707f3b37333e3a36323d3935313c3834303febe7e3eeeae6e2ede9e5e1ece8e4e0efaba7a3aeaaa6a2ada9a5a1aca8a4a0af6b67636e6a66626d6965616c6864606f2b27232e2a26222d2925212c2824202fdbd7d3dedad6d2ddd9d5d1dcd8d4d0df9b97939e9a96929d9995919c9894909f5b57535e5a56525d5955515c5854505f1b17131e1a16121d1915111c1814101fcbc7c3cecac6c2cdc9c5c1ccc8c4c0cf8b87838e8a86828d8985818c8884808f4b47434e4a46424d4945414c4844404f0b07030e0a06020d0905010c0804000ff7fbf3fdf5f9f1fef6faf2fcf4f8f0ffd7dbd3ddd5d9d1ded6dad2dcd4d8d0dfe7ebe3ede5e9e1eee6eae2ece4e8e0efc7cbc3cdc5c9c1cec6cac2ccc4c8c0cf777b737d7579717e767a727c7478707f575b535d5559515e565a525c5458505f676b636d6569616e666a626c6468606f474b434d4549414e464a424c4448404fb7bbb3bdb5b9b1beb6bab2bcb4b8b0bf979b939d9599919e969a929c9498909fa7aba3ada5a9a1aea6aaa2aca4a8a0af878b838d8589818e868a828c8488808f373b333d3539313e363a323c3438303f171b131d1519111e161a121c1418101f272b232d2529212e262a222c2428202f070b030d0509010e060a020c0408000ff7fbf3fdf5f9f1fef6faf2fcf4f8f0ffe7ebe3ede5e9e1eee6eae2ece4e8e0efd7dbd3ddd5d9d1ded6dad2dcd4d8d0dfc7cbc3cdc5c9c1cec6cac2ccc4c8c0cf777b737d7579717e767a727c7478707f676b636d6569616e666a626c6468606f575b535d5559515e565a525c5458505f474b434d4549414e464a424c4448404fb7bbb3bdb5b9b1beb6bab2bcb4b8b0bfa7aba3ada5a9a1aea6aaa2aca4a8a0af979b939d9599919e969a929c9498909f878b838d8589818e868a828c8488808f373b333d3539313e363a323c3438303f272b232d2529212e262a222c2428202f171b131d1519111e161a121c1418101f070b030d0509010e060a020c0408000ff7fbf3fdf5f9f1fef6faf2fcf4f8f0ffd7dbd3ddd5d9d1ded6dad2dcd4d8d0dfe7ebe3ede5e9e1eee6eae2ece4e8e0efc7cbc3cdc5c9c1cec6cac2ccc4c8c0cfb7bbb3bdb5b9b1beb6bab2bcb4b8b0bf979b939d9599919e969a929c9498909fa7aba3ada5a9a1aea6aaa2aca4a8a0af878b838d8589818e868a828c8488808f777b737d7579717e767a727c7478707f575b535d5559515e565a525c5458505f676b636d6569616e666a626c6468606f474b434d4549414e464a424c4448404f373b333d3539313e363a323c3438303f171b131d1519111e161a121c1418101f272b232d2529212e262a222c2428202f070b030d0509010e060a020c0408000ff7fbf3fdf5f9f1fef6faf2fcf4f8f0ffe7ebe3ede5e9e1eee6eae2ece4e8e0efd7dbd3ddd5d9d1ded6dad2dcd4d8d0dfc7cbc3cdc5c9c1cec6cac2ccc4c8c0cfb7bbb3bdb5b9b1beb6bab2bcb4b8b0bfa7aba3ada5a9a1aea6aaa2aca4a8a0af979b939d9599919e969a929c9498909f878b838d8589818e868a828c8488808f777b737d7579717e767a727c7478707f676b636d6569616e666a626c6468606f575b535d5559515e565a525c5458505f474b434d4549414e464a424c4448404f373b333d3539313e363a323c3438303f272b232d2529212e262a222c2428202f171b131d1519111e161a121c1418101f070b030d0509010e060a020c0408000ff7fbf3fef6faf2fdf5f9f1fcf4f8f0ffd7dbd3ded6dad2ddd5d9d1dcd4d8d0dfe7ebe3eee6eae2ede5e9e1ece4e8e0efc7cbc3cec6cac2cdc5c9c1ccc4c8c0cf777b737e767a727d7579717c7478707f575b535e565a525d5559515c5458505f676b636e666a626d6569616c6468606f474b434e464a424d4549414c4448404fb7bbb3beb6bab2bdb5b9b1bcb4b8b0bf979b939e969a929d9599919c9498909fa7aba3aea6aaa2ada5a9a1aca4a8a0af878b838e868a828d8589818c8488808f373b333e363a323d3539313c3438303f171b131e161a121d1519111c1418101f272b232e262a222d2529212c2428202f070b030e060a020d0509010c0408000ff7fbf3fef6faf2fdf5f9f1fcf4f8f0ffe7ebe3eee6eae2ede5e9e1ece4e8e0efd7dbd3ded6dad2ddd5d9d1dcd4d8d0dfc7cbc3cec6cac2cdc5c9c1ccc4c8c0cf777b737e767a727d7579717c7478707f676b636e666a626d6569616c6468606f575b535e565a525d5559515c5458505f474b434e464a424d4549414c4448404fb7bbb3beb6bab2bdb5b9b1bcb4b8b0bfa7aba3aea6aaa2ada5a9a1aca4a8a0af979b939e969a929d9599919c9498909f878b838e868a828d8589818c8488808f373b333e363a323d3539313c3438303f272b232e262a222d2529212c2428202f171b131e161a121d1519111c1418101f070b030e060a020d0509010c0408000ff7fbf3fef6faf2fdf5f9f1fcf4f8f0ffd7dbd3ded6dad2ddd5d9d1dcd4d8d0dfe7ebe3eee6eae2ede5e9e1ece4e8e0efc7cbc3cec6cac2cdc5c9c1ccc4c8c0cfb7bbb3beb6bab2bdb5b9b1bcb4b8b0bf979b939e969a929d9599919c9498909fa7aba3aea6aaa2ada5a9a1aca4a8a0af878b838e868a828d8589818c8488808f777b737e767a727d7579717c7478707f575b535e565a525d5559515c5458505f676b636e666a626d6569616c6468606f474b434e464a424d4549414c4448404f373b333e363a323d3539313c3438303f171b131e161a121d1519111c1418101f272b232e262a222d2529212c2428202f070b030e060a020d0509010c0408000ff7fbf3fef6faf2fdf5f9f1fcf4f8f0ffe7ebe3eee6eae2ede5e9e1ece4e8e0efd7dbd3ded6dad2ddd5d9d1dcd4d8d0dfc7cbc3cec6cac2cdc5c9c1ccc4c8c0cfb7bbb3beb6bab2bdb5b9b1bcb4b8b0bfa7aba3aea6aaa2ada5a9a1aca4a8a0af979b939e969a929d9599919c9498909f878b838e868a828d8589818c8488808f777b737e767a727d7579717c7478707f676b636e666a626d6569616c6468606f575b535e565a525d5559515c5458505f474b434e464a424d4549414c4448404f373b333e363a323d3539313c3438303f272b232e262a222d2529212c2428202f171b131e161a121d1519111c1418101f070b030e060a020d0509010c0408000ffbf7f3fdf9f5f1fefaf6f2fcf8f4f0ffdbd7d3ddd9d5d1dedad6d2dcd8d4d0dfebe7e3ede9e5e1eeeae6e2ece8e4e0efcbc7c3cdc9c5c1cecac6c2ccc8c4c0cf7b77737d7975717e7a76727c7874707f5b57535d5955515e5a56525c5854505f6b67636d6965616e6a66626c6864606f4b47434d4945414e4a46424c4844404fbbb7b3bdb9b5b1bebab6b2bcb8b4b0bf9b97939d9995919e9a96929c9894909faba7a3ada9a5a1aeaaa6a2aca8a4a0af8b87838d8985818e8a86828c8884808f3b37333d3935313e3a36323c3834303f1b17131d1915111e1a16121c1814101f2b27232d2925212e2a26222c2824202f0b07030d0905010e0a06020c0804000ffbf7f3fdf9f5f1fefaf6f2fcf8f4f0ffebe7e3ede9e5e1eeeae6e2ece8e4e0efdbd7d3ddd9d5d1dedad6d2dcd8d4d0dfcbc7c3cdc9c5c1cecac6c2ccc8c4c0cf7b77737d7975717e7a76727c7874707f6b67636d6965616e6a66626c6864606f5b57535d5955515e5a56525c5854505f4b47434d4945414e4a46424c4844404fbbb7b3bdb9b5b1bebab6b2bcb8b4b0bfaba7a3ada9a5a1aeaaa6a2aca8a4a0af9b97939d9995919e9a96929c9894909f8b87838d8985818e8a86828c8884808f3b37333d3935313e3a36323c3834303f2b27232d2925212e2a26222c2824202f1b17131d1915111e1a16121c1814101f0b07030d0905010e0a06020c0804000ffbf7f3fdf9f5f1fefaf6f2fcf8f4f0ffdbd7d3ddd9d5d1dedad6d2dcd8d4d0dfebe7e3ede9e5e1eeeae6e2ece8e4e0efcbc7c3cdc9c5c1cecac6c2ccc8c4c0cfbbb7b3bdb9b5b1bebab6b2bcb8b4b0bf9b97939d9995919e9a96929c9894909faba7a3ada9a5a1aeaaa6a2aca8a4a0af8b87838d8985818e8a86828c8884808f7b77737d7975717e7a76727c7874707f5b57535d5955515e5a56525c5854505f6b67636d6965616e6a66626c6864606f4b47434d4945414e4a46424c4844404f3b37333d3935313e3a36323c3834303f1b17131d1915111e1a16121c1814101f2b27232d2925212e2a26222c2824202f0b07030d0905010e0a06020c0804000ffbf7f3fdf9f5f1fefaf6f2fcf8f4f0ffebe7e3ede9e5e1eeeae6e2ece8e4e0efdbd7d3ddd9d5d1dedad6d2dcd8d4d0dfcbc7c3cdc9c5c1cecac6c2ccc8c4c0cfbbb7b3bdb9b5b1bebab6b2bcb8b4b0bfaba7a3ada9a5a1aeaaa6a2aca8a4a0af9b97939d9995919e9a96929c9894909f8b87838d8985818e8a86828c8884808f7b77737d7975717e7a76727c7874707f6b67636d6965616e6a66626c6864606f5b57535d5955515e5a56525c5854505f4b47434d4945414e4a46424c4844404f3b37333d3935313e3a36323c3834303f2b27232d2925212e2a26222c2824202f1b17131d1915111e1a16121c1814101f0b07030d0905010e0a06020c0804000ffbf7f3fefaf6f2fdf9f5f1fcf8f4f0ffdbd7d3dedad6d2ddd9d5d1dcd8d4d0dfebe7e3eeeae6e2ede9e5e1ece8e4e0efcbc7c3cecac6c2cdc9c5c1ccc8c4c0cf7b77737e7a76727d7975717c7874707f5b57535e5a56525d5955515c5854505f6b67636e6a66626d6965616c6864606f4b47434e4a46424d4945414c4844404fbbb7b3bebab6b2bdb9b5b1bcb8b4b0bf9b97939e9a96929d9995919c9894909faba7a3aeaaa6a2ada9a5a1aca8a4a0af8b87838e8a86828d8985818c8884808f3b37333e3a36323d3935313c3834303f1b17131e1a16121d1915111c1814101f2b27232e2a26222d2925212c2824202f0b07030e0a06020d0905010c0804000ffbf7f3fefaf6f2fdf9f5f1fcf8f4f0ffebe7e3eeeae6e2ede9e5e1ece8e4e0efdbd7d3dedad6d2ddd9d5d1dcd8d4d0dfcbc7c3cecac6c2cdc9c5c1ccc8c4c0cf7b77737e7a76727d7975717c7874707f6b67636e6a66626d6965616c6864606f5b57535e5a56525d5955515c5854505f4b47434e4a46424d4945414c4844404fbbb7b3bebab6b2bdb9b5b1bcb8b4b0bfaba7a3aeaaa6a2ada9a5a1aca8a4a0af9b97939e9a96929d9995919c9894909f8b87838e8a86828d8985818c8884808f3b37333e3a36323d3935313c3834303f2b27232e2a26222d2925212c2824202f1b17131e1a16121d1915111c1814101f0b07030e0a06020d0905010c0804000ffbf7f3fefaf6f2fdf9f5f1fcf8f4f0ffdbd7d3dedad6d2ddd9d5d1dcd8d4d0dfebe7e3eeeae6e2ede9e5e1ece8e4e0efcbc7c3cecac6c2cdc9c5c1ccc8c4c0cfbbb7b3bebab6b2bdb9b5b1bcb8b4b0bf9b97939e9a96929d9995919c9894909faba7a3aeaaa6a2ada9a5a1aca8a4a0af8b87838e8a86828d8985818c8884808f7b77737e7a76727d7975717c7874707f5b57535e5a56525d5955515c5854505f6b67636e6a66626d6965616c6864606f4b47434e4a46424d4945414c4844404f3b37333e3a36323d3935313c3834303f1b17131e1a16121d1915111c1814101f2b27232e2a26222d2925212c2824202f0b07030e0a06020d0905010c0804000ffbf7f3fefaf6f2fdf9f5f1fcf8f4f0ffebe7e3eeeae6e2ede9e5e1ece8e4e0efdbd7d3dedad6d2ddd9d5d1dcd8d4d0dfcbc7c3cecac6c2cdc9c5c1ccc8c4c0cfbbb7b3bebab6b2bdb9b5b1bcb8b4b0bfaba7a3aeaaa6a2ada9a5a1aca8a4a0af9b97939e9a96929d9995919c9894909f8b87838e8a86828d8985818c8884808f7b77737e7a76727d7975717c7874707f6b67636e6a66626d6965616c6864606f5b57535e5a56525d5955515c5854505f4b47434e4a46424d4945414c4844404f3b37333e3a36323d3935313c3834303f2b27232e2a26222d2925212c2824202f1b17131e1a16121d1915111c1814101f0b07030e0a06020d0905010c0804000ffdfefcf7f5f6f4fbf9faf8f3f1f2f0ff7d7e7c777576747b797a78737172707fbdbebcb7b5b6b4bbb9bab8b3b1b2b0bf3d3e3c373536343b393a38333132303fdddedcd7d5d6d4dbd9dad8d3d1d2d0df5d5e5c575556545b595a58535152505f9d9e9c979596949b999a98939192909f1d1e1c171516141b191a18131112101fedeeece7e5e6e4ebe9eae8e3e1e2e0ef6d6e6c676566646b696a68636162606fadaeaca7a5a6a4aba9aaa8a3a1a2a0af2d2e2c272526242b292a28232122202fcdceccc7c5c6c4cbc9cac8c3c1c2c0cf4d4e4c474546444b494a48434142404f8d8e8c878586848b898a88838182808f0d0e0c070506040b090a08030102000ffdfefcf7f5f6f4fbf9faf8f3f1f2f0ff7d7e7c777576747b797a78737172707fbdbebcb7b5b6b4bbb9bab8b3b1b2b0bf3d3e3c373536343b393a38333132303fedeeece7e5e6e4ebe9eae8e3e1e2e0ef6d6e6c676566646b696a68636162606fadaeaca7a5a6a4aba9aaa8a3a1a2a0af2d2e2c272526242b292a28232122202fdddedcd7d5d6d4dbd9dad8d3d1d2d0df5d5e5c575556545b595a58535152505f9d9e9c979596949b999a98939192909f1d1e1c171516141b191a18131112101fcdceccc7c5c6c4cbc9cac8c3c1c2c0cf4d4e4c474546444b494a48434142404f8d8e8c878586848b898a88838182808f0d0e0c070506040b090a08030102000ffdfefcf7f5f6f4fbf9faf8f3f1f2f0ffbdbebcb7b5b6b4bbb9bab8b3b1b2b0bf7d7e7c777576747b797a78737172707f3d3e3c373536343b393a38333132303fdddedcd7d5d6d4dbd9dad8d3d1d2d0df9d9e9c979596949b999a98939192909f5d5e5c575556545b595a58535152505f1d1e1c171516141b191a18131112101fedeeece7e5e6e4ebe9eae8e3e1e2e0efadaeaca7a5a6a4aba9aaa8a3a1a2a0af6d6e6c676566646b696a68636162606f2d2e2c272526242b292a28232122202fcdceccc7c5c6c4cbc9cac8c3c1c2c0cf8d8e8c878586848b898a88838182808f4d4e4c474546444b494a48434142404f0d0e0c070506040b090a08030102000ffdfefcf7f5f6f4fbf9faf8f3f1f2f0ffbdbebcb7b5b6b4bbb9bab8b3b1b2b0bf7d7e7c777576747b797a78737172707f3d3e3c373536343b393a38333132303fedeeece7e5e6e4ebe9eae8e3e1e2e0efadaeaca7a5a6a4aba9aaa8a3a1a2a0af6d6e6c676566646b696a68636162606f2d2e2c272526242b292a28232122202fdddedcd7d5d6d4dbd9dad8d3d1d2d0df9d9e9c979596949b999a98939192909f5d5e5c575556545b595a58535152505f1d1e1c171516141b191a18131112101fcdceccc7c5c6c4cbc9cac8c3c1c2c0cf8d8e8c878586848b898a88838182808f4d4e4c474546444b494a48434142404f0d0e0c070506040b090a08030102000ffefdfcf7f6f5f4fbfaf9f8f3f2f1f0ff7e7d7c777675747b7a7978737271707fbebdbcb7b6b5b4bbbab9b8b3b2b1b0bf3e3d3c373635343b3a3938333231303fdedddcd7d6d5d4dbdad9d8d3d2d1d0df5e5d5c575655545b5a5958535251505f9e9d9c979695949b9a9998939291909f1e1d1c171615141b1a1918131211101feeedece7e6e5e4ebeae9e8e3e2e1e0ef6e6d6c676665646b6a6968636261606faeadaca7a6a5a4abaaa9a8a3a2a1a0af2e2d2c272625242b2a2928232221202fcecdccc7c6c5c4cbcac9c8c3c2c1c0cf4e4d4c474645444b4a4948434241404f8e8d8c878685848b8a8988838281808f0e0d0c070605040b0a0908030201000ffefdfcf7f6f5f4fbfaf9f8f3f2f1f0ff7e7d7c777675747b7a7978737271707fbebdbcb7b6b5b4bbbab9b8b3b2b1b0bf3e3d3c373635343b3a3938333231303feeedece7e6e5e4ebeae9e8e3e2e1e0ef6e6d6c676665646b6a6968636261606faeadaca7a6a5a4abaaa9a8a3a2a1a0af2e2d2c272625242b2a2928232221202fdedddcd7d6d5d4dbdad9d8d3d2d1d0df5e5d5c575655545b5a5958535251505f9e9d9c979695949b9a9998939291909f1e1d1c171615141b1a1918131211101fcecdccc7c6c5c4cbcac9c8c3c2c1c0cf4e4d4c474645444b4a4948434241404f8e8d8c878685848b8a8988838281808f0e0d0c070605040b0a0908030201000ffefdfcf7f6f5f4fbfaf9f8f3f2f1f0ffbebdbcb7b6b5b4bbbab9b8b3b2b1b0bf7e7d7c777675747b7a7978737271707f3e3d3c373635343b3a3938333231303fdedddcd7d6d5d4dbdad9d8d3d2d1d0df9e9d9c979695949b9a9998939291909f5e5d5c575655545b5a5958535251505f1e1d1c171615141b1a1918131211101feeedece7e6e5e4ebeae9e8e3e2e1e0efaeadaca7a6a5a4abaaa9a8a3a2a1a0af6e6d6c676665646b6a6968636261606f2e2d2c272625242b2a2928232221202fcecdccc7c6c5c4cbcac9c8c3c2c1c0cf8e8d8c878685848b8a8988838281808f4e4d4c474645444b4a4948434241404f0e0d0c070605040b0a0908030201000ffefdfcf7f6f5f4fbfaf9f8f3f2f1f0ffbebdbcb7b6b5b4bbbab9b8b3b2b1b0bf7e7d7c777675747b7a7978737271707f3e3d3c373635343b3a3938333231303feeedece7e6e5e4ebeae9e8e3e2e1e0efaeadaca7a6a5a4abaaa9a8a3a2a1a0af6e6d6c676665646b6a6968636261606f2e2d2c272625242b2a2928232221202fdedddcd7d6d5d4dbdad9d8d3d2d1d0df9e9d9c979695949b9a9998939291909f5e5d5c575655545b5a5958535251505f1e1d1c171615141b1a1918131211101fcecdccc7c6c5c4cbcac9c8c3c2c1c0cf8e8d8c878685848b8a8988838281808f4e4d4c474645444b4a4948434241404f0e0d0c070605040b0a0908030201000ffdfefcfbf9faf8f7f5f6f4f3f1f2f0ff7d7e7c7b797a7877757674737172707fbdbebcbbb9bab8b7b5b6b4b3b1b2b0bf3d3e3c3b393a3837353634333132303fdddedcdbd9dad8d7d5d6d4d3d1d2d0df5d5e5c5b595a5857555654535152505f9d9e9c9b999a9897959694939192909f1d1e1c1b191a1817151614131112101fedeeecebe9eae8e7e5e6e4e3e1e2e0ef6d6e6c6b696a6867656664636162606fadaeacaba9aaa8a7a5a6a4a3a1a2a0af2d2e2c2b292a2827252624232122202fcdcecccbc9cac8c7c5c6c4c3c1c2c0cf4d4e4c4b494a4847454644434142404f8d8e8c8b898a8887858684838182808f0d0e0c0b090a0807050604030102000ffdfefcfbf9faf8f7f5f6f4f3f1f2f0ff7d7e7c7b797a7877757674737172707fbdbebcbbb9bab8b7b5b6b4b3b1b2b0bf3d3e3c3b393a3837353634333132303fedeeecebe9eae8e7e5e6e4e3e1e2e0ef6d6e6c6b696a6867656664636162606fadaeacaba9aaa8a7a5a6a4a3a1a2a0af2d2e2c2b292a2827252624232122202fdddedcdbd9dad8d7d5d6d4d3d1d2d0df5d5e5c5b595a5857555654535152505f9d9e9c9b999a9897959694939192909f1d1e1c1b191a1817151614131112101fcdcecccbc9cac8c7c5c6c4c3c1c2c0cf4d4e4c4b494a4847454644434142404f8d8e8c8b898a8887858684838182808f0d0e0c0b090a0807050604030102000ffdfefcfbf9faf8f7f5f6f4f3f1f2f0ffbdbebcbbb9bab8b7b5b6b4b3b1b2b0bf7d7e7c7b797a7877757674737172707f3d3e3c3b393a3837353634333132303fdddedcdbd9dad8d7d5d6d4d3d1d2d0df9d9e9c9b999a9897959694939192909f5d5e5c5b595a5857555654535152505f1d1e1c1b191a1817151614131112101fedeeecebe9eae8e7e5e6e4e3e1e2e0efadaeacaba9aaa8a7a5a6a4a3a1a2a0af6d6e6c6b696a6867656664636162606f2d2e2c2b292a2827252624232122202fcdcecccbc9cac8c7c5c6c4c3c1c2c0cf8d8e8c8b898a8887858684838182808f4d4e4c4b494a4847454644434142404f0d0e0c0b090a0807050604030102000ffdfefcfbf9faf8f7f5f6f4f3f1f2f0ffbdbebcbbb9bab8b7b5b6b4b3b1b2b0bf7d7e7c7b797a7877757674737172707f3d3e3c3b393a3837353634333132303fedeeecebe9eae8e7e5e6e4e3e1e2e0efadaeacaba9aaa8a7a5a6a4a3a1a2a0af6d6e6c6b696a6867656664636162606f2d2e2c2b292a2827252624232122202fdddedcdbd9dad8d7d5d6d4d3d1d2d0df9d9e9c9b999a9897959694939192909f5d5e5c5b595a5857555654535152505f1d1e1c1b191a1817151614131112101fcdcecccbc9cac8c7c5c6c4c3c1c2c0cf8d8e8c8b898a8887858684838182808f4d4e4c4b494a4847454644434142404f0d0e0c0b090a0807050604030102000ffefdfcfbfaf9f8f7f6f5f4f3f2f1f0ff7e7d7c7b7a797877767574737271707fbebdbcbbbab9b8b7b6b5b4b3b2b1b0bf3e3d3c3b3a393837363534333231303fdedddcdbdad9d8d7d6d5d4d3d2d1d0df5e5d5c5b5a595857565554535251505f9e9d9c9b9a999897969594939291909f1e1d1c1b1a191817161514131211101feeedecebeae9e8e7e6e5e4e3e2e1e0ef6e6d6c6b6a696867666564636261606faeadacabaaa9a8a7a6a5a4a3a2a1a0af2e2d2c2b2a292827262524232221202fcecdcccbcac9c8c7c6c5c4c3c2c1c0cf4e4d4c4b4a494847464544434241404f8e8d8c8b8a898887868584838281808f0e0d0c0b0a090807060504030201000ffefdfcfbfaf9f8f7f6f5f4f3f2f1f0ff7e7d7c7b7a797877767574737271707fbebdbcbbbab9b8b7b6b5b4b3b2b1b0bf3e3d3c3b3a393837363534333231303feeedecebeae9e8e7e6e5e4e3e2e1e0ef6e6d6c6b6a696867666564636261606faeadacabaaa9a8a7a6a5a4a3a2a1a0af2e2d2c2b2a292827262524232221202fdedddcdbdad9d8d7d6d5d4d3d2d1d0df5e5d5c5b5a595857565554535251505f9e9d9c9b9a999897969594939291909f1e1d1c1b1a191817161514131211101fcecdcccbcac9c8c7c6c5c4c3c2c1c0cf4e4d4c4b4a494847464544434241404f8e8d8c8b8a898887868584838281808f0e0d0c0b0a090807060504030201000ffefdfcfbfaf9f8f7f6f5f4f3f2f1f0ffbebdbcbbbab9b8b7b6b5b4b3b2b1b0bf7e7d7c7b7a797877767574737271707f3e3d3c3b3a393837363534333231303fdedddcdbdad9d8d7d6d5d4d3d2d1d0df9e9d9c9b9a999897969594939291909f5e5d5c5b5a595857565554535251505f1e1d1c1b1a191817161514131211101feeedecebeae9e8e7e6e5e4e3e2e1e0efaeadacabaaa9a8a7a6a5a4a3a2a1a0af6e6d6c6b6a696867666564636261606f2e2d2c2b2a292827262524232221202fcecdcccbcac9c8c7c6c5c4c3c2c1c0cf8e8d8c8b8a898887868584838281808f4e4d4c4b4a494847464544434241404f0e0d0c0b0a090807060504030201000ffefdfcfbfaf9f8f7f6f5f4f3f2f1f0ffbebdbcbbbab9b8b7b6b5b4b3b2b1b0bf7e7d7c7b7a797877767574737271707f3e3d3c3b3a393837363534333231303feeedecebeae9e8e7e6e5e4e3e2e1e0efaeadacabaaa9a8a7a6a5a4a3a2a1a0af6e6d6c6b6a696867666564636261606f2e2d2c2b2a292827262524232221202fdedddcdbdad9d8d7d6d5d4d3d2d1d0df9e9d9c9b9a999897969594939291909f5e5d5c5b5a595857565554535251505f1e1d1c1b1a191817161514131211101fcecdcccbcac9c8c7c6c5c4c3c2c1c0cf8e8d8c8b8a898887868584838281808f4e4d4c4b4a494847464544434241404f0e0d0c0b0a090807060504030201000ffdfefcf7f5f6f4fbf9faf8f3f1f2f0ffdddedcd7d5d6d4dbd9dad8d3d1d2d0dfedeeece7e5e6e4ebe9eae8e3e1e2e0efcdceccc7c5c6c4cbc9cac8c3c1c2c0cf7d7e7c777576747b797a78737172707f5d5e5c575556545b595a58535152505f6d6e6c676566646b696a68636162606f4d4e4c474546444b494a48434142404fbdbebcb7b5b6b4bbb9bab8b3b1b2b0bf9d9e9c979596949b999a98939192909fadaeaca7a5a6a4aba9aaa8a3a1a2a0af8d8e8c878586848b898a88838182808f3d3e3c373536343b393a38333132303f1d1e1c171516141b191a18131112101f2d2e2c272526242b292a28232122202f0d0e0c070506040b090a08030102000ffdfefcf7f5f6f4fbf9faf8f3f1f2f0ffedeeece7e5e6e4ebe9eae8e3e1e2e0efdddedcd7d5d6d4dbd9dad8d3d1d2d0dfcdceccc7c5c6c4cbc9cac8c3c1c2c0cf7d7e7c777576747b797a78737172707f6d6e6c676566646b696a68636162606f5d5e5c575556545b595a58535152505f4d4e4c474546444b494a48434142404fbdbebcb7b5b6b4bbb9bab8b3b1b2b0bfadaeaca7a5a6a4aba9aaa8a3a1a2a0af9d9e9c979596949b999a98939192909f8d8e8c878586848b898a88838182808f3d3e3c373536343b393a38333132303f2d2e2c272526242b292a28232122202f1d1e1c171516141b191a18131112101f0d0e0c070506040b090a08030102000ffdfefcf7f5f6f4fbf9faf8f3f1f2f0ffdddedcd7d5d6d4dbd9dad8d3d1d2d0dfedeeece7e5e6e4ebe9eae8e3e1e2e0efcdceccc7c5c6c4cbc9cac8c3c1c2c0cfbdbebcb7b5b6b4bbb9bab8b3b1b2b0bf9d9e9c979596949b999a98939192909fadaeaca7a5a6a4aba9aaa8a3a1a2a0af8d8e8c878586848b898a88838182808f7d7e7c777576747b797a78737172707f5d5e5c575556545b595a58535152505f6d6e6c676566646b696a68636162606f4d4e4c474546444b494a48434142404f3d3e3c373536343b393a38333132303f1d1e1c171516141b191a18131112101f2d2e2c272526242b292a28232122202f0d0e0c070506040b090a08030102000ffdfefcf7f5f6f4fbf9faf8f3f1f2f0ffedeeece7e5e6e4ebe9eae8e3e1e2e0efdddedcd7d5d6d4dbd9dad8d3d1d2d0dfcdceccc7c5c6c4cbc9cac8c3c1c2c0cfbdbebcb7b5b6b4bbb9bab8b3b1b2b0bfadaeaca7a5a6a4aba9aaa8a3a1a2a0af9d9e9c979596949b999a98939192909f8d8e8c878586848b898a88838182808f7d7e7c777576747b797a78737172707f6d6e6c676566646b696a68636162606f5d5e5c575556545b595a58535152505f4d4e4c474546444b494a48434142404f3d3e3c373536343b393a38333132303f2d2e2c272526242b292a28232122202f1d1e1c171516141b191a18131112101f0d0e0c070506040b090a08030102000ffefdfcf7f6f5f4fbfaf9f8f3f2f1f0ffdedddcd7d6d5d4dbdad9d8d3d2d1d0dfeeedece7e6e5e4ebeae9e8e3e2e1e0efcecdccc7c6c5c4cbcac9c8c3c2c1c0cf7e7d7c777675747b7a7978737271707f5e5d5c575655545b5a5958535251505f6e6d6c676665646b6a6968636261606f4e4d4c474645444b4a4948434241404fbebdbcb7b6b5b4bbbab9b8b3b2b1b0bf9e9d9c979695949b9a9998939291909faeadaca7a6a5a4abaaa9a8a3a2a1a0af8e8d8c878685848b8a8988838281808f3e3d3c373635343b3a3938333231303f1e1d1c171615141b1a1918131211101f2e2d2c272625242b2a2928232221202f0e0d0c070605040b0a0908030201000ffefdfcf7f6f5f4fbfaf9f8f3f2f1f0ffeeedece7e6e5e4ebeae9e8e3e2e1e0efdedddcd7d6d5d4dbdad9d8d3d2d1d0dfcecdccc7c6c5c4cbcac9c8c3c2c1c0cf7e7d7c777675747b7a7978737271707f6e6d6c676665646b6a6968636261606f5e5d5c575655545b5a5958535251505f4e4d4c474645444b4a4948434241404fbebdbcb7b6b5b4bbbab9b8b3b2b1b0bfaeadaca7a6a5a4abaaa9a8a3a2a1a0af9e9d9c979695949b9a9998939291909f8e8d8c878685848b8a8988838281808f3e3d3c373635343b3a3938333231303f2e2d2c272625242b2a2928232221202f1e1d1c171615141b1a1918131211101f0e0d0c070605040b0a0908030201000ffefdfcf7f6f5f4fbfaf9f8f3f2f1f0ffdedddcd7d6d5d4dbdad9d8d3d2d1d0dfeeedece7e6e5e4ebeae9e8e3e2e1e0efcecdccc7c6c5c4cbcac9c8c3c2c1c0cfbebdbcb7b6b5b4bbbab9b8b3b2b1b0bf9e9d9c979695949b9a9998939291909faeadaca7a6a5a4abaaa9a8a3a2a1a0af8e8d8c878685848b8a8988838281808f7e7d7c777675747b7a7978737271707f5e5d5c575655545b5a5958535251505f6e6d6c676665646b6a6968636261606f4e4d4c474645444b4a4948434241404f3e3d3c373635343b3a3938333231303f1e1d1c171615141b1a1918131211101f2e2d2c272625242b2a2928232221202f0e0d0c070605040b0a0908030201000ffefdfcf7f6f5f4fbfaf9f8f3f2f1f0ffeeedece7e6e5e4ebeae9e8e3e2e1e0efdedddcd7d6d5d4dbdad9d8d3d2d1d0dfcecdccc7c6c5c4cbcac9c8c3c2c1c0cfbebdbcb7b6b5b4bbbab9b8b3b2b1b0bfaeadaca7a6a5a4abaaa9a8a3a2a1a0af9e9d9c979695949b9a9998939291909f8e8d8c878685848b8a8988838281808f7e7d7c777675747b7a7978737271707f6e6d6c676665646b6a6968636261606f5e5d5c575655545b5a5958535251505f4e4d4c474645444b4a4948434241404f3e3d3c373635343b3a3938333231303f2e2d2c272625242b2a2928232221202f1e1d1c171615141b1a1918131211101f0e0d0c070605040b0a0908030201000ffdfefcfbf9faf8f7f5f6f4f3f1f2f0ffdddedcdbd9dad8d7d5d6d4d3d1d2d0dfedeeecebe9eae8e7e5e6e4e3e1e2e0efcdcecccbc9cac8c7c5c6c4c3c1c2c0cf7d7e7c7b797a7877757674737172707f5d5e5c5b595a5857555654535152505f6d6e6c6b696a6867656664636162606f4d4e4c4b494a4847454644434142404fbdbebcbbb9bab8b7b5b6b4b3b1b2b0bf9d9e9c9b999a9897959694939192909fadaeacaba9aaa8a7a5a6a4a3a1a2a0af8d8e8c8b898a8887858684838182808f3d3e3c3b393a3837353634333132303f1d1e1c1b191a1817151614131112101f2d2e2c2b292a2827252624232122202f0d0e0c0b090a0807050604030102000ffdfefcfbf9faf8f7f5f6f4f3f1f2f0ffedeeecebe9eae8e7e5e6e4e3e1e2e0efdddedcdbd9dad8d7d5d6d4d3d1d2d0dfcdcecccbc9cac8c7c5c6c4c3c1c2c0cf7d7e7c7b797a7877757674737172707f6d6e6c6b696a6867656664636162606f5d5e5c5b595a5857555654535152505f4d4e4c4b494a4847454644434142404fbdbebcbbb9bab8b7b5b6b4b3b1b2b0bfadaeacaba9aaa8a7a5a6a4a3a1a2a0af9d9e9c9b999a9897959694939192909f8d8e8c8b898a8887858684838182808f3d3e3c3b393a3837353634333132303f2d2e2c2b292a2827252624232122202f1d1e1c1b191a1817151614131112101f0d0e0c0b090a0807050604030102000ffdfefcfbf9faf8f7f5f6f4f3f1f2f0ffdddedcdbd9dad8d7d5d6d4d3d1d2d0dfedeeecebe9eae8e7e5e6e4e3e1e2e0efcdcecccbc9cac8c7c5c6c4c3c1c2c0cfbdbebcbbb9bab8b7b5b6b4b3b1b2b0bf9d9e9c9b999a9897959694939192909fadaeacaba9aaa8a7a5a6a4a3a1a2a0af8d8e8c8b898a8887858684838182808f7d7e7c7b797a7877757674737172707f5d5e5c5b595a5857555654535152505f6d6e6c6b696a6867656664636162606f4d4e4c4b494a4847454644434142404f3d3e3c3b393a3837353634333132303f1d1e1c1b191a1817151614131112101f2d2e2c2b292a2827252624232122202f0d0e0c0b090a0807050604030102000ffdfefcfbf9faf8f7f5f6f4f3f1f2f0ffedeeecebe9eae8e7e5e6e4e3e1e2e0efdddedcdbd9dad8d7d5d6d4d3d1d2d0dfcdcecccbc9cac8c7c5c6c4c3c1c2c0cfbdbebcbbb9bab8b7b5b6b4b3b1b2b0bfadaeacaba9aaa8a7a5a6a4a3a1a2a0af9d9e9c9b999a9897959694939192909f8d8e8c8b898a8887858684838182808f7d7e7c7b797a7877757674737172707f6d6e6c6b696a6867656664636162606f5d5e5c5b595a5857555654535152505f4d4e4c4b494a4847454644434142404f3d3e3c3b393a3837353634333132303f2d2e2c2b292a2827252624232122202f1d1e1c1b191a1817151614131112101f0d0e0c0b090a0807050604030102000ffefdfcfbfaf9f8f7f6f5f4f3f2f1f0ffdedddcdbdad9d8d7d6d5d4d3d2d1d0dfeeedecebeae9e8e7e6e5e4e3e2e1e0efcecdcccbcac9c8c7c6c5c4c3c2c1c0cf7e7d7c7b7a797877767574737271707f5e5d5c5b5a595857565554535251505f6e6d6c6b6a696867666564636261606f4e4d4c4b4a494847464544434241404fbebdbcbbbab9b8b7b6b5b4b3b2b1b0bf9e9d9c9b9a999897969594939291909faeadacabaaa9a8a7a6a5a4a3a2a1a0af8e8d8c8b8a898887868584838281808f3e3d3c3b3a393837363534333231303f1e1d1c1b1a191817161514131211101f2e2d2c2b2a292827262524232221202f0e0d0c0b0a090807060504030201000ffefdfcfbfaf9f8f7f6f5f4f3f2f1f0ffeeedecebeae9e8e7e6e5e4e3e2e1e0efdedddcdbdad9d8d7d6d5d4d3d2d1d0dfcecdcccbcac9c8c7c6c5c4c3c2c1c0cf7e7d7c7b7a797877767574737271707f6e6d6c6b6a696867666564636261606f5e5d5c5b5a595857565554535251505f4e4d4c4b4a494847464544434241404fbebdbcbbbab9b8b7b6b5b4b3b2b1b0bfaeadacabaaa9a8a7a6a5a4a3a2a1a0af9e9d9c9b9a999897969594939291909f8e8d8c8b8a898887868584838281808f3e3d3c3b3a393837363534333231303f2e2d2c2b2a292827262524232221202f1e1d1c1b1a191817161514131211101f0e0d0c0b0a090807060504030201000ffefdfcfbfaf9f8f7f6f5f4f3f2f1f0ffdedddcdbdad9d8d7d6d5d4d3d2d1d0dfeeedecebeae9e8e7e6e5e4e3e2e1e0efcecdcccbcac9c8c7c6c5c4c3c2c1c0cfbebdbcbbbab9b8b7b6b5b4b3b2b1b0bf9e9d9c9b9a999897969594939291909faeadacabaaa9a8a7a6a5a4a3a2a1a0af8e8d8c8b8a898887868584838281808f7e7d7c7b7a797877767574737271707f5e5d5c5b5a595857565554535251505f6e6d6c6b6a696867666564636261606f4e4d4c4b4a494847464544434241404f3e3d3c3b3a393837363534333231303f1e1d1c1b1a191817161514131211101f2e2d2c2b2a292827262524232221202f0e0d0c0b0a090807060504030201000ffefdfcfbfaf9f8f7f6f5f4f3f2f1f0ffeeedecebeae9e8e7e6e5e4e3e2e1e0efdedddcdbdad9d8d7d6d5d4d3d2d1d0dfcecdcccbcac9c8c7c6c5c4c3c2c1c0cfbebdbcbbbab9b8b7b6b5b4b3b2b1b0bfaeadacabaaa9a8a7a6a5a4a3a2a1a0af9e9d9c9b9a999897969594939291909f8e8d8c8b8a898887868584838281808f7e7d7c7b7a797877767574737271707f6e6d6c6b6a696867666564636261606f5e5d5c5b5a595857565554535251505f4e4d4c4b4a494847464544434241404f3e3d3c3b3a393837363534333231303f2e2d2c2b2a292827262524232221202f1e1d1c1b1a191817161514131211101f0e0d0c0b0a090807060504030201000fff7fbf3fdf5f9f1fef6faf2fcf4f8f07f777b737d7579717e767a727c747870bfb7bbb3bdb5b9b1beb6bab2bcb4b8b03f373b333d3539313e363a323c343830dfd7dbd3ddd5d9d1ded6dad2dcd4d8d05f575b535d5559515e565a525c5458509f979b939d9599919e969a929c9498901f171b131d1519111e161a121c141810efe7ebe3ede5e9e1eee6eae2ece4e8e06f676b636d6569616e666a626c646860afa7aba3ada5a9a1aea6aaa2aca4a8a02f272b232d2529212e262a222c242820cfc7cbc3cdc5c9c1cec6cac2ccc4c8c04f474b434d4549414e464a424c4448408f878b838d8589818e868a828c8488800f070b030d0509010e060a020c040800fff7fbf3fef6faf2fdf5f9f1fcf4f8f07f777b737e767a727d7579717c747870bfb7bbb3beb6bab2bdb5b9b1bcb4b8b03f373b333e363a323d3539313c343830dfd7dbd3ded6dad2ddd5d9d1dcd4d8d05f575b535e565a525d5559515c5458509f979b939e969a929d9599919c9498901f171b131e161a121d1519111c141810efe7ebe3eee6eae2ede5e9e1ece4e8e06f676b636e666a626d6569616c646860afa7aba3aea6aaa2ada5a9a1aca4a8a02f272b232e262a222d2529212c242820cfc7cbc3cec6cac2cdc5c9c1ccc4c8c04f474b434e464a424d4549414c4448408f878b838e868a828d8589818c8488800f070b030e060a020d0509010c040800fffbf7f3fdf9f5f1fefaf6f2fcf8f4f07f7b77737d7975717e7a76727c787470bfbbb7b3bdb9b5b1bebab6b2bcb8b4b03f3b37333d3935313e3a36323c383430dfdbd7d3ddd9d5d1dedad6d2dcd8d4d05f5b57535d5955515e5a56525c5854509f9b97939d9995919e9a96929c9894901f1b17131d1915111e1a16121c181410efebe7e3ede9e5e1eeeae6e2ece8e4e06f6b67636d6965616e6a66626c686460afaba7a3ada9a5a1aeaaa6a2aca8a4a02f2b27232d2925212e2a26222c282420cfcbc7c3cdc9c5c1cecac6c2ccc8c4c04f4b47434d4945414e4a46424c4844408f8b87838d8985818e8a86828c8884800f0b07030d0905010e0a06020c080400fffbf7f3fefaf6f2fdf9f5f1fcf8f4f07f7b77737e7a76727d7975717c787470bfbbb7b3bebab6b2bdb9b5b1bcb8b4b03f3b37333e3a36323d3935313c383430dfdbd7d3dedad6d2ddd9d5d1dcd8d4d05f5b57535e5a56525d5955515c5854509f9b97939e9a96929d9995919c9894901f1b17131e1a16121d1915111c181410efebe7e3eeeae6e2ede9e5e1ece8e4e06f6b67636e6a66626d6965616c686460afaba7a3aeaaa6a2ada9a5a1aca8a4a02f2b27232e2a26222d2925212c282420cfcbc7c3cecac6c2cdc9c5c1ccc8c4c04f4b47434e4a46424d4945414c4844408f8b87838e8a86828d8985818c8884800f0b07030e0a06020d0905010c080400fff7fbf3fdf5f9f1fef6faf2fcf4f8f07f777b737d7579717e767a727c747870bfb7bbb3bdb5b9b1beb6bab2bcb4b8b03f373b333d3539313e363a323c343830efe7ebe3ede5e9e1eee6eae2ece4e8e06f676b636d6569616e666a626c646860afa7aba3ada5a9a1aea6aaa2aca4a8a02f272b232d2529212e262a222c242820dfd7dbd3ddd5d9d1ded6dad2dcd4d8d05f575b535d5559515e565a525c5458509f979b939d9599919e969a929c9498901f171b131d1519111e161a121c141810cfc7cbc3cdc5c9c1cec6cac2ccc4c8c04f474b434d4549414e464a424c4448408f878b838d8589818e868a828c8488800f070b030d0509010e060a020c040800fff7fbf3fef6faf2fdf5f9f1fcf4f8f07f777b737e767a727d7579717c747870bfb7bbb3beb6bab2bdb5b9b1bcb4b8b03f373b333e363a323d3539313c343830efe7ebe3eee6eae2ede5e9e1ece4e8e06f676b636e666a626d6569616c646860afa7aba3aea6aaa2ada5a9a1aca4a8a02f272b232e262a222d2529212c242820dfd7dbd3ded6dad2ddd5d9d1dcd4d8d05f575b535e565a525d5559515c5458509f979b939e969a929d9599919c9498901f171b131e161a121d1519111c141810cfc7cbc3cec6cac2cdc5c9c1ccc4c8c04f474b434e464a424d4549414c4448408f878b838e868a828d8589818c8488800f070b030e060a020d0509010c040800fffbf7f3fdf9f5f1fefaf6f2fcf8f4f07f7b77737d7975717e7a76727c787470bfbbb7b3bdb9b5b1bebab6b2bcb8b4b03f3b37333d3935313e3a36323c383430efebe7e3ede9e5e1eeeae6e2ece8e4e06f6b67636d6965616e6a66626c686460afaba7a3ada9a5a1aeaaa6a2aca8a4a02f2b27232d2925212e2a26222c282420dfdbd7d3ddd9d5d1dedad6d2dcd8d4d05f5b57535d5955515e5a56525c5854509f9b97939d9995919e9a96929c9894901f1b17131d1915111e1a16121c181410cfcbc7c3cdc9c5c1cecac6c2ccc8c4c04f4b47434d4945414e4a46424c4844408f8b87838d8985818e8a86828c8884800f0b07030d0905010e0a06020c080400fffbf7f3fefaf6f2fdf9f5f1fcf8f4f07f7b77737e7a76727d7975717c787470bfbbb7b3bebab6b2bdb9b5b1bcb8b4b03f3b37333e3a36323d3935313c383430efebe7e3eeeae6e2ede9e5e1ece8e4e06f6b67636e6a66626d6965616c686460afaba7a3aeaaa6a2ada9a5a1aca8a4a02f2b27232e2a26222d2925212c282420dfdbd7d3dedad6d2ddd9d5d1dcd8d4d05f5b57535e5a56525d5955515c5854509f9b97939e9a96929d9995919c9894901f1b17131e1a16121d1915111c181410cfcbc7c3cecac6c2cdc9c5c1ccc8c4c04f4b47434e4a46424d4945414c4844408f8b87838e8a86828d8985818c8884800f0b07030e0a06020d0905010c080400fff7fbf3fdf5f9f1fef6faf2fcf4f8f0bfb7bbb3bdb5b9b1beb6bab2bcb4b8b07f777b737d7579717e767a727c7478703f373b333d3539313e363a323c343830dfd7dbd3ddd5d9d1ded6dad2dcd4d8d09f979b939d9599919e969a929c9498905f575b535d5559515e565a525c5458501f171b131d1519111e161a121c141810efe7ebe3ede5e9e1eee6eae2ece4e8e0afa7aba3ada5a9a1aea6aaa2aca4a8a06f676b636d6569616e666a626c6468602f272b232d2529212e262a222c242820cfc7cbc3cdc5c9c1cec6cac2ccc4c8c08f878b838d8589818e868a828c8488804f474b434d4549414e464a424c4448400f070b030d0509010e060a020c040800fff7fbf3fef6faf2fdf5f9f1fcf4f8f0bfb7bbb3beb6bab2bdb5b9b1bcb4b8b07f777b737e767a727d7579717c7478703f373b333e363a323d3539313c343830dfd7dbd3ded6dad2ddd5d9d1dcd4d8d09f979b939e969a929d9599919c9498905f575b535e565a525d5559515c5458501f171b131e161a121d1519111c141810efe7ebe3eee6eae2ede5e9e1ece4e8e0afa7aba3aea6aaa2ada5a9a1aca4a8a06f676b636e666a626d6569616c6468602f272b232e262a222d2529212c242820cfc7cbc3cec6cac2cdc5c9c1ccc4c8c08f878b838e868a828d8589818c8488804f474b434e464a424d4549414c4448400f070b030e060a020d0509010c040800fffbf7f3fdf9f5f1fefaf6f2fcf8f4f0bfbbb7b3bdb9b5b1bebab6b2bcb8b4b07f7b77737d7975717e7a76727c7874703f3b37333d3935313e3a36323c383430dfdbd7d3ddd9d5d1dedad6d2dcd8d4d09f9b97939d9995919e9a96929c9894905f5b57535d5955515e5a56525c5854501f1b17131d1915111e1a16121c181410efebe7e3ede9e5e1eeeae6e2ece8e4e0afaba7a3ada9a5a1aeaaa6a2aca8a4a06f6b67636d6965616e6a66626c6864602f2b27232d2925212e2a26222c282420cfcbc7c3cdc9c5c1cecac6c2ccc8c4c08f8b87838d8985818e8a86828c8884804f4b47434d4945414e4a46424c4844400f0b07030d0905010e0a06020c080400fffbf7f3fefaf6f2fdf9f5f1fcf8f4f0bfbbb7b3bebab6b2bdb9b5b1bcb8b4b07f7b77737e7a76727d7975717c7874703f3b37333e3a36323d3935313c383430dfdbd7d3dedad6d2ddd9d5d1dcd8d4d09f9b97939e9a96929d9995919c9894905f5b57535e5a56525d5955515c5854501f1b17131e1a16121d1915111c181410efebe7e3eeeae6e2ede9e5e1ece8e4e0afaba7a3aeaaa6a2ada9a5a1aca8a4a06f6b67636e6a66626d6965616c6864602f2b27232e2a26222d2925212c282420cfcbc7c3cecac6c2cdc9c5c1ccc8c4c08f8b87838e8a86828d8985818c8884804f4b47434e4a46424d4945414c4844400f0b07030e0a06020d0905010c080400fff7fbf3fdf5f9f1fef6faf2fcf4f8f0bfb7bbb3bdb5b9b1beb6bab2bcb4b8b07f777b737d7579717e767a727c7478703f373b333d3539313e363a323c343830efe7ebe3ede5e9e1eee6eae2ece4e8e0afa7aba3ada5a9a1aea6aaa2aca4a8a06f676b636d6569616e666a626c6468602f272b232d2529212e262a222c242820dfd7dbd3ddd5d9d1ded6dad2dcd4d8d09f979b939d9599919e969a929c9498905f575b535d5559515e565a525c5458501f171b131d1519111e161a121c141810cfc7cbc3cdc5c9c1cec6cac2ccc4c8c08f878b838d8589818e868a828c8488804f474b434d4549414e464a424c4448400f070b030d0509010e060a020c040800fff7fbf3fef6faf2fdf5f9f1fcf4f8f0bfb7bbb3beb6bab2bdb5b9b1bcb4b8b07f777b737e767a727d7579717c7478703f373b333e363a323d3539313c343830efe7ebe3eee6eae2ede5e9e1ece4e8e0afa7aba3aea6aaa2ada5a9a1aca4a8a06f676b636e666a626d6569616c6468602f272b232e262a222d2529212c242820dfd7dbd3ded6dad2ddd5d9d1dcd4d8d09f979b939e969a929d9599919c9498905f575b535e565a525d5559515c5458501f171b131e161a121d1519111c141810cfc7cbc3cec6cac2cdc5c9c1ccc4c8c08f878b838e868a828d8589818c8488804f474b434e464a424d4549414c4448400f070b030e060a020d0509010c040800fffbf7f3fdf9f5f1fefaf6f2fcf8f4f0bfbbb7b3bdb9b5b1bebab6b2bcb8b4b07f7b77737d7975717e7a76727c7874703f3b37333d3935313e3a36323c383430efebe7e3ede9e5e1eeeae6e2ece8e4e0afaba7a3ada9a5a1aeaaa6a2aca8a4a06f6b67636d6965616e6a66626c6864602f2b27232d2925212e2a26222c282420dfdbd7d3ddd9d5d1dedad6d2dcd8d4d09f9b97939d9995919e9a96929c9894905f5b57535d5955515e5a56525c5854501f1b17131d1915111e1a16121c181410cfcbc7c3cdc9c5c1cecac6c2ccc8c4c08f8b87838d8985818e8a86828c8884804f4b47434d4945414e4a46424c4844400f0b07030d0905010e0a06020c080400fffbf7f3fefaf6f2fdf9f5f1fcf8f4f0bfbbb7b3bebab6b2bdb9b5b1bcb8b4b07f7b77737e7a76727d7975717c7874703f3b37333e3a36323d3935313c383430efebe7e3eeeae6e2ede9e5e1ece8e4e0afaba7a3aeaaa6a2ada9a5a1aca8a4a06f6b67636e6a66626d6965616c6864602f2b27232e2a26222d2925212c282420dfdbd7d3dedad6d2ddd9d5d1dcd8d4d09f9b97939e9a96929d9995919c9894905f5b57535e5a56525d5955515c5854501f1b17131e1a16121d1915111c181410cfcbc7c3cecac6c2cdc9c5c1ccc8c4c08f8b87838e8a86828d8985818c8884804f4b47434e4a46424d4945414c4844400f0b07030e0a06020d0905010c080400fffdfefcf7f5f6f4fbf9faf8f3f1f2f07f7d7e7c777576747b797a7873717270bfbdbebcb7b5b6b4bbb9bab8b3b1b2b03f3d3e3c373536343b393a3833313230dfdddedcd7d5d6d4dbd9dad8d3d1d2d05f5d5e5c575556545b595a58535152509f9d9e9c979596949b999a98939192901f1d1e1c171516141b191a1813111210efedeeece7e5e6e4ebe9eae8e3e1e2e06f6d6e6c676566646b696a6863616260afadaeaca7a5a6a4aba9aaa8a3a1a2a02f2d2e2c272526242b292a2823212220cfcdceccc7c5c6c4cbc9cac8c3c1c2c04f4d4e4c474546444b494a48434142408f8d8e8c878586848b898a88838182800f0d0e0c070506040b090a0803010200fffefdfcf7f6f5f4fbfaf9f8f3f2f1f07f7e7d7c777675747b7a797873727170bfbebdbcb7b6b5b4bbbab9b8b3b2b1b03f3e3d3c373635343b3a393833323130dfdedddcd7d6d5d4dbdad9d8d3d2d1d05f5e5d5c575655545b5a5958535251509f9e9d9c979695949b9a9998939291901f1e1d1c171615141b1a191813121110efeeedece7e6e5e4ebeae9e8e3e2e1e06f6e6d6c676665646b6a696863626160afaeadaca7a6a5a4abaaa9a8a3a2a1a02f2e2d2c272625242b2a292823222120cfcecdccc7c6c5c4cbcac9c8c3c2c1c04f4e4d4c474645444b4a4948434241408f8e8d8c878685848b8a8988838281800f0e0d0c070605040b0a090803020100fffdfefcfbf9faf8f7f5f6f4f3f1f2f07f7d7e7c7b797a787775767473717270bfbdbebcbbb9bab8b7b5b6b4b3b1b2b03f3d3e3c3b393a383735363433313230dfdddedcdbd9dad8d7d5d6d4d3d1d2d05f5d5e5c5b595a5857555654535152509f9d9e9c9b999a9897959694939192901f1d1e1c1b191a181715161413111210efedeeecebe9eae8e7e5e6e4e3e1e2e06f6d6e6c6b696a686765666463616260afadaeacaba9aaa8a7a5a6a4a3a1a2a02f2d2e2c2b292a282725262423212220cfcdcecccbc9cac8c7c5c6c4c3c1c2c04f4d4e4c4b494a4847454644434142408f8d8e8c8b898a8887858684838182800f0d0e0c0b090a080705060403010200fffefdfcfbfaf9f8f7f6f5f4f3f2f1f07f7e7d7c7b7a79787776757473727170bfbebdbcbbbab9b8b7b6b5b4b3b2b1b03f3e3d3c3b3a39383736353433323130dfdedddcdbdad9d8d7d6d5d4d3d2d1d05f5e5d5c5b5a595857565554535251509f9e9d9c9b9a999897969594939291901f1e1d1c1b1a19181716151413121110efeeedecebeae9e8e7e6e5e4e3e2e1e06f6e6d6c6b6a69686766656463626160afaeadacabaaa9a8a7a6a5a4a3a2a1a02f2e2d2c2b2a29282726252423222120cfcecdcccbcac9c8c7c6c5c4c3c2c1c04f4e4d4c4b4a494847464544434241408f8e8d8c8b8a898887868584838281800f0e0d0c0b0a09080706050403020100fffdfefcf7f5f6f4fbf9faf8f3f1f2f07f7d7e7c777576747b797a7873717270bfbdbebcb7b5b6b4bbb9bab8b3b1b2b03f3d3e3c373536343b393a3833313230efedeeece7e5e6e4ebe9eae8e3e1e2e06f6d6e6c676566646b696a6863616260afadaeaca7a5a6a4aba9aaa8a3a1a2a02f2d2e2c272526242b292a2823212220dfdddedcd7d5d6d4dbd9dad8d3d1d2d05f5d5e5c575556545b595a58535152509f9d9e9c979596949b999a98939192901f1d1e1c171516141b191a1813111210cfcdceccc7c5c6c4cbc9cac8c3c1c2c04f4d4e4c474546444b494a48434142408f8d8e8c878586848b898a88838182800f0d0e0c070506040b090a0803010200fffefdfcf7f6f5f4fbfaf9f8f3f2f1f07f7e7d7c777675747b7a797873727170bfbebdbcb7b6b5b4bbbab9b8b3b2b1b03f3e3d3c373635343b3a393833323130efeeedece7e6e5e4ebeae9e8e3e2e1e06f6e6d6c676665646b6a696863626160afaeadaca7a6a5a4abaaa9a8a3a2a1a02f2e2d2c272625242b2a292823222120dfdedddcd7d6d5d4dbdad9d8d3d2d1d05f5e5d5c575655545b5a5958535251509f9e9d9c979695949b9a9998939291901f1e1d1c171615141b1a191813121110cfcecdccc7c6c5c4cbcac9c8c3c2c1c04f4e4d4c474645444b4a4948434241408f8e8d8c878685848b8a8988838281800f0e0d0c070605040b0a090803020100fffdfefcfbf9faf8f7f5f6f4f3f1f2f07f7d7e7c7b797a787775767473717270bfbdbebcbbb9bab8b7b5b6b4b3b1b2b03f3d3e3c3b393a383735363433313230efedeeecebe9eae8e7e5e6e4e3e1e2e06f6d6e6c6b696a686765666463616260afadaeacaba9aaa8a7a5a6a4a3a1a2a02f2d2e2c2b292a282725262423212220dfdddedcdbd9dad8d7d5d6d4d3d1d2d05f5d5e5c5b595a5857555654535152509f9d9e9c9b999a9897959694939192901f1d1e1c1b191a181715161413111210cfcdcecccbc9cac8c7c5c6c4c3c1c2c04f4d4e4c4b494a4847454644434142408f8d8e8c8b898a8887858684838182800f0d0e0c0b090a080705060403010200fffefdfcfbfaf9f8f7f6f5f4f3f2f1f07f7e7d7c7b7a79787776757473727170bfbebdbcbbbab9b8b7b6b5b4b3b2b1b03f3e3d3c3b3a39383736353433323130efeeedecebeae9e8e7e6e5e4e3e2e1e06f6e6d6c6b6a69686766656463626160afaeadacabaaa9a8a7a6a5a4a3a2a1a02f2e2d2c2b2a29282726252423222120dfdedddcdbdad9d8d7d6d5d4d3d2d1d05f5e5d5c5b5a595857565554535251509f9e9d9c9b9a999897969594939291901f1e1d1c1b1a19181716151413121110cfcecdcccbcac9c8c7c6c5c4c3c2c1c04f4e4d4c4b4a494847464544434241408f8e8d8c8b8a898887868584838281800f0e0d0c0b0a09080706050403020100fffdfefcf7f5f6f4fbf9faf8f3f1f2f0bfbdbebcb7b5b6b4bbb9bab8b3b1b2b07f7d7e7c777576747b797a78737172703f3d3e3c373536343b393a3833313230dfdddedcd7d5d6d4dbd9dad8d3d1d2d09f9d9e9c979596949b999a98939192905f5d5e5c575556545b595a58535152501f1d1e1c171516141b191a1813111210efedeeece7e5e6e4ebe9eae8e3e1e2e0afadaeaca7a5a6a4aba9aaa8a3a1a2a06f6d6e6c676566646b696a68636162602f2d2e2c272526242b292a2823212220cfcdceccc7c5c6c4cbc9cac8c3c1c2c08f8d8e8c878586848b898a88838182804f4d4e4c474546444b494a48434142400f0d0e0c070506040b090a0803010200fffefdfcf7f6f5f4fbfaf9f8f3f2f1f0bfbebdbcb7b6b5b4bbbab9b8b3b2b1b07f7e7d7c777675747b7a7978737271703f3e3d3c373635343b3a393833323130dfdedddcd7d6d5d4dbdad9d8d3d2d1d09f9e9d9c979695949b9a9998939291905f5e5d5c575655545b5a5958535251501f1e1d1c171615141b1a191813121110efeeedece7e6e5e4ebeae9e8e3e2e1e0afaeadaca7a6a5a4abaaa9a8a3a2a1a06f6e6d6c676665646b6a6968636261602f2e2d2c272625242b2a292823222120cfcecdccc7c6c5c4cbcac9c8c3c2c1c08f8e8d8c878685848b8a8988838281804f4e4d4c474645444b4a4948434241400f0e0d0c070605040b0a090803020100fffdfefcfbf9faf8f7f5f6f4f3f1f2f0bfbdbebcbbb9bab8b7b5b6b4b3b1b2b07f7d7e7c7b797a7877757674737172703f3d3e3c3b393a383735363433313230dfdddedcdbd9dad8d7d5d6d4d3d1d2d09f9d9e9c9b999a9897959694939192905f5d5e5c5b595a5857555654535152501f1d1e1c1b191a181715161413111210efedeeecebe9eae8e7e5e6e4e3e1e2e0afadaeacaba9aaa8a7a5a6a4a3a1a2a06f6d6e6c6b696a6867656664636162602f2d2e2c2b292a282725262423212220cfcdcecccbc9cac8c7c5c6c4c3c1c2c08f8d8e8c8b898a8887858684838182804f4d4e4c4b494a4847454644434142400f0d0e0c0b090a080705060403010200fffefdfcfbfaf9f8f7f6f5f4f3f2f1f0bfbebdbcbbbab9b8b7b6b5b4b3b2b1b07f7e7d7c7b7a797877767574737271703f3e3d3c3b3a39383736353433323130dfdedddcdbdad9d8d7d6d5d4d3d2d1d09f9e9d9c9b9a999897969594939291905f5e5d5c5b5a595857565554535251501f1e1d1c1b1a19181716151413121110efeeedecebeae9e8e7e6e5e4e3e2e1e0afaeadacabaaa9a8a7a6a5a4a3a2a1a06f6e6d6c6b6a696867666564636261602f2e2d2c2b2a29282726252423222120cfcecdcccbcac9c8c7c6c5c4c3c2c1c08f8e8d8c8b8a898887868584838281804f4e4d4c4b4a494847464544434241400f0e0d0c0b0a09080706050403020100fffdfefcf7f5f6f4fbf9faf8f3f1f2f0bfbdbebcb7b5b6b4bbb9bab8b3b1b2b07f7d7e7c777576747b797a78737172703f3d3e3c373536343b393a3833313230efedeeece7e5e6e4ebe9eae8e3e1e2e0afadaeaca7a5a6a4aba9aaa8a3a1a2a06f6d6e6c676566646b696a68636162602f2d2e2c272526242b292a2823212220dfdddedcd7d5d6d4dbd9dad8d3d1d2d09f9d9e9c979596949b999a98939192905f5d5e5c575556545b595a58535152501f1d1e1c171516141b191a1813111210cfcdceccc7c5c6c4cbc9cac8c3c1c2c08f8d8e8c878586848b898a88838182804f4d4e4c474546444b494a48434142400f0d0e0c070506040b090a0803010200fffefdfcf7f6f5f4fbfaf9f8f3f2f1f0bfbebdbcb7b6b5b4bbbab9b8b3b2b1b07f7e7d7c777675747b7a7978737271703f3e3d3c373635343b3a393833323130efeeedece7e6e5e4ebeae9e8e3e2e1e0afaeadaca7a6a5a4abaaa9a8a3a2a1a06f6e6d6c676665646b6a6968636261602f2e2d2c272625242b2a292823222120dfdedddcd7d6d5d4dbdad9d8d3d2d1d09f9e9d9c979695949b9a9998939291905f5e5d5c575655545b5a5958535251501f1e1d1c171615141b1a191813121110cfcecdccc7c6c5c4cbcac9c8c3c2c1c08f8e8d8c878685848b8a8988838281804f4e4d4c474645444b4a4948434241400f0e0d0c070605040b0a090803020100fffdfefcfbf9faf8f7f5f6f4f3f1f2f0bfbdbebcbbb9bab8b7b5b6b4b3b1b2b07f7d7e7c7b797a7877757674737172703f3d3e3c3b393a383735363433313230efedeeecebe9eae8e7e5e6e4e3e1e2e0afadaeacaba9aaa8a7a5a6a4a3a1a2a06f6d6e6c6b696a6867656664636162602f2d2e2c2b292a282725262423212220dfdddedcdbd9dad8d7d5d6d4d3d1d2d09f9d9e9c9b999a9897959694939192905f5d5e5c5b595a5857555654535152501f1d1e1c1b191a181715161413111210cfcdcecccbc9cac8c7c5c6c4c3c1c2c08f8d8e8c8b898a8887858684838182804f4d4e4c4b494a4847454644434142400f0d0e0c0b090a080705060403010200fffefdfcfbfaf9f8f7f6f5f4f3f2f1f0bfbebdbcbbbab9b8b7b6b5b4b3b2b1b07f7e7d7c7b7a797877767574737271703f3e3d3c3b3a39383736353433323130efeeedecebeae9e8e7e6e5e4e3e2e1e0afaeadacabaaa9a8a7a6a5a4a3a2a1a06f6e6d6c6b6a696867666564636261602f2e2d2c2b2a29282726252423222120dfdedddcdbdad9d8d7d6d5d4d3d2d1d09f9e9d9c9b9a999897969594939291905f5e5d5c5b5a595857565554535251501f1e1d1c1b1a19181716151413121110cfcecdcccbcac9c8c7c6c5c4c3c2c1c08f8e8d8c8b8a898887868584838281804f4e4d4c4b4a494847464544434241400f0e0d0c0b0a09080706050403020100fff7fbf3fdf5f9f1fef6faf2fcf4f8f0dfd7dbd3ddd5d9d1ded6dad2dcd4d8d0efe7ebe3ede5e9e1eee6eae2ece4e8e0cfc7cbc3cdc5c9c1cec6cac2ccc4c8c07f777b737d7579717e767a727c7478705f575b535d5559515e565a525c5458506f676b636d6569616e666a626c6468604f474b434d4549414e464a424c444840bfb7bbb3bdb5b9b1beb6bab2bcb4b8b09f979b939d9599919e969a929c949890afa7aba3ada5a9a1aea6aaa2aca4a8a08f878b838d8589818e868a828c8488803f373b333d3539313e363a323c3438301f171b131d1519111e161a121c1418102f272b232d2529212e262a222c2428200f070b030d0509010e060a020c040800fff7fbf3fef6faf2fdf5f9f1fcf4f8f0dfd7dbd3ded6dad2ddd5d9d1dcd4d8d0efe7ebe3eee6eae2ede5e9e1ece4e8e0cfc7cbc3cec6cac2cdc5c9c1ccc4c8c07f777b737e767a727d7579717c7478705f575b535e565a525d5559515c5458506f676b636e666a626d6569616c6468604f474b434e464a424d4549414c444840bfb7bbb3beb6bab2bdb5b9b1bcb4b8b09f979b939e969a929d9599919c949890afa7aba3aea6aaa2ada5a9a1aca4a8a08f878b838e868a828d8589818c8488803f373b333e363a323d3539313c3438301f171b131e161a121d1519111c1418102f272b232e262a222d2529212c2428200f070b030e060a020d0509010c040800fffbf7f3fdf9f5f1fefaf6f2fcf8f4f0dfdbd7d3ddd9d5d1dedad6d2dcd8d4d0efebe7e3ede9e5e1eeeae6e2ece8e4e0cfcbc7c3cdc9c5c1cecac6c2ccc8c4c07f7b77737d7975717e7a76727c7874705f5b57535d5955515e5a56525c5854506f6b67636d6965616e6a66626c6864604f4b47434d4945414e4a46424c484440bfbbb7b3bdb9b5b1bebab6b2bcb8b4b09f9b97939d9995919e9a96929c989490afaba7a3ada9a5a1aeaaa6a2aca8a4a08f8b87838d8985818e8a86828c8884803f3b37333d3935313e3a36323c3834301f1b17131d1915111e1a16121c1814102f2b27232d2925212e2a26222c2824200f0b07030d0905010e0a06020c080400fffbf7f3fefaf6f2fdf9f5f1fcf8f4f0dfdbd7d3dedad6d2ddd9d5d1dcd8d4d0efebe7e3eeeae6e2ede9e5e1ece8e4e0cfcbc7c3cecac6c2cdc9c5c1ccc8c4c07f7b77737e7a76727d7975717c7874705f5b57535e5a56525d5955515c5854506f6b67636e6a66626d6965616c6864604f4b47434e4a46424d4945414c484440bfbbb7b3bebab6b2bdb9b5b1bcb8b4b09f9b97939e9a96929d9995919c989490afaba7a3aeaaa6a2ada9a5a1aca8a4a08f8b87838e8a86828d8985818c8884803f3b37333e3a36323d3935313c3834301f1b17131e1a16121d1915111c1814102f2b27232e2a26222d2925212c2824200f0b07030e0a06020d0905010c080400fff7fbf3fdf5f9f1fef6faf2fcf4f8f0efe7ebe3ede5e9e1eee6eae2ece4e8e0dfd7dbd3ddd5d9d1ded6dad2dcd4d8d0cfc7cbc3cdc5c9c1cec6cac2ccc4c8c07f777b737d7579717e767a727c7478706f676b636d6569616e666a626c6468605f575b535d5559515e565a525c5458504f474b434d4549414e464a424c444840bfb7bbb3bdb5b9b1beb6bab2bcb4b8b0afa7aba3ada5a9a1aea6aaa2aca4a8a09f979b939d9599919e969a929c9498908f878b838d8589818e868a828c8488803f373b333d3539313e363a323c3438302f272b232d2529212e262a222c2428201f171b131d1519111e161a121c1418100f070b030d0509010e060a020c040800fff7fbf3fef6faf2fdf5f9f1fcf4f8f0efe7ebe3eee6eae2ede5e9e1ece4e8e0dfd7dbd3ded6dad2ddd5d9d1dcd4d8d0cfc7cbc3cec6cac2cdc5c9c1ccc4c8c07f777b737e767a727d7579717c7478706f676b636e666a626d6569616c6468605f575b535e565a525d5559515c5458504f474b434e464a424d4549414c444840bfb7bbb3beb6bab2bdb5b9b1bcb4b8b0afa7aba3aea6aaa2ada5a9a1aca4a8a09f979b939e969a929d9599919c9498908f878b838e868a828d8589818c8488803f373b333e363a323d3539313c3438302f272b232e262a222d2529212c2428201f171b131e161a121d1519111c1418100f070b030e060a020d0509010c040800fffbf7f3fdf9f5f1fefaf6f2fcf8f4f0efebe7e3ede9e5e1eeeae6e2ece8e4e0dfdbd7d3ddd9d5d1dedad6d2dcd8d4d0cfcbc7c3cdc9c5c1cecac6c2ccc8c4c07f7b77737d7975717e7a76727c7874706f6b67636d6965616e6a66626c6864605f5b57535d5955515e5a56525c5854504f4b47434d4945414e4a46424c484440bfbbb7b3bdb9b5b1bebab6b2bcb8b4b0afaba7a3ada9a5a1aeaaa6a2aca8a4a09f9b97939d9995919e9a96929c9894908f8b87838d8985818e8a86828c8884803f3b37333d3935313e3a36323c3834302f2b27232d2925212e2a26222c2824201f1b17131d1915111e1a16121c1814100f0b07030d0905010e0a06020c080400fffbf7f3fefaf6f2fdf9f5f1fcf8f4f0efebe7e3eeeae6e2ede9e5e1ece8e4e0dfdbd7d3dedad6d2ddd9d5d1dcd8d4d0cfcbc7c3cecac6c2cdc9c5c1ccc8c4c07f7b77737e7a76727d7975717c7874706f6b67636e6a66626d6965616c6864605f5b57535e5a56525d5955515c5854504f4b47434e4a46424d4945414c484440bfbbb7b3bebab6b2bdb9b5b1bcb8b4b0afaba7a3aeaaa6a2ada9a5a1aca8a4a09f9b97939e9a96929d9995919c9894908f8b87838e8a86828d8985818c8884803f3b37333e3a36323d3935313c3834302f2b27232e2a26222d2925212c2824201f1b17131e1a16121d1915111c1814100f0b07030e0a06020d0905010c080400fff7fbf3fdf5f9f1fef6faf2fcf4f8f0dfd7dbd3ddd5d9d1ded6dad2dcd4d8d0efe7ebe3ede5e9e1eee6eae2ece4e8e0cfc7cbc3cdc5c9c1cec6cac2ccc4c8c0bfb7bbb3bdb5b9b1beb6bab2bcb4b8b09f979b939d9599919e969a929c949890afa7aba3ada5a9a1aea6aaa2aca4a8a08f878b838d8589818e868a828c8488807f777b737d7579717e767a727c7478705f575b535d5559515e565a525c5458506f676b636d6569616e666a626c6468604f474b434d4549414e464a424c4448403f373b333d3539313e363a323c3438301f171b131d1519111e161a121c1418102f272b232d2529212e262a222c2428200f070b030d0509010e060a020c040800fff7fbf3fef6faf2fdf5f9f1fcf4f8f0dfd7dbd3ded6dad2ddd5d9d1dcd4d8d0efe7ebe3eee6eae2ede5e9e1ece4e8e0cfc7cbc3cec6cac2cdc5c9c1ccc4c8c0bfb7bbb3beb6bab2bdb5b9b1bcb4b8b09f979b939e969a929d9599919c949890afa7aba3aea6aaa2ada5a9a1aca4a8a08f878b838e868a828d8589818c8488807f777b737e767a727d7579717c7478705f575b535e565a525d5559515c5458506f676b636e666a626d6569616c6468604f474b434e464a424d4549414c4448403f373b333e363a323d3539313c3438301f171b131e161a121d1519111c1418102f272b232e262a222d2529212c2428200f070b030e060a020d0509010c040800fffbf7f3fdf9f5f1fefaf6f2fcf8f4f0dfdbd7d3ddd9d5d1dedad6d2dcd8d4d0efebe7e3ede9e5e1eeeae6e2ece8e4e0cfcbc7c3cdc9c5c1cecac6c2ccc8c4c0bfbbb7b3bdb9b5b1bebab6b2bcb8b4b09f9b97939d9995919e9a96929c989490afaba7a3ada9a5a1aeaaa6a2aca8a4a08f8b87838d8985818e8a86828c8884807f7b77737d7975717e7a76727c7874705f5b57535d5955515e5a56525c5854506f6b67636d6965616e6a66626c6864604f4b47434d4945414e4a46424c4844403f3b37333d3935313e3a36323c3834301f1b17131d1915111e1a16121c1814102f2b27232d2925212e2a26222c2824200f0b07030d0905010e0a06020c080400fffbf7f3fefaf6f2fdf9f5f1fcf8f4f0dfdbd7d3dedad6d2ddd9d5d1dcd8d4d0efebe7e3eeeae6e2ede9e5e1ece8e4e0cfcbc7c3cecac6c2cdc9c5c1ccc8c4c0bfbbb7b3bebab6b2bdb9b5b1bcb8b4b09f9b97939e9a96929d9995919c989490afaba7a3aeaaa6a2ada9a5a1aca8a4a08f8b87838e8a86828d8985818c8884807f7b77737e7a76727d7975717c7874705f5b57535e5a56525d5955515c5854506f6b67636e6a66626d6965616c6864604f4b47434e4a46424d4945414c4844403f3b37333e3a36323d3935313c3834301f1b17131e1a16121d1915111c1814102f2b27232e2a26222d2925212c2824200f0b07030e0a06020d0905010c080400fff7fbf3fdf5f9f1fef6faf2fcf4f8f0efe7ebe3ede5e9e1eee6eae2ece4e8e0dfd7dbd3ddd5d9d1ded6dad2dcd4d8d0cfc7cbc3cdc5c9c1cec6cac2ccc4c8c0bfb7bbb3bdb5b9b1beb6bab2bcb4b8b0afa7aba3ada5a9a1aea6aaa2aca4a8a09f979b939d9599919e969a929c9498908f878b838d8589818e868a828c8488807f777b737d7579717e767a727c7478706f676b636d6569616e666a626c6468605f575b535d5559515e565a525c5458504f474b434d4549414e464a424c4448403f373b333d3539313e363a323c3438302f272b232d2529212e262a222c2428201f171b131d1519111e161a121c1418100f070b030d0509010e060a020c040800fff7fbf3fef6faf2fdf5f9f1fcf4f8f0efe7ebe3eee6eae2ede5e9e1ece4e8e0dfd7dbd3ded6dad2ddd5d9d1dcd4d8d0cfc7cbc3cec6cac2cdc5c9c1ccc4c8c0bfb7bbb3beb6bab2bdb5b9b1bcb4b8b0afa7aba3aea6aaa2ada5a9a1aca4a8a09f979b939e969a929d9599919c9498908f878b838e868a828d8589818c8488807f777b737e767a727d7579717c7478706f676b636e666a626d6569616c6468605f575b535e565a525d5559515c5458504f474b434e464a424d4549414c4448403f373b333e363a323d3539313c3438302f272b232e262a222d2529212c2428201f171b131e161a121d1519111c1418100f070b030e060a020d0509010c040800fffbf7f3fdf9f5f1fefaf6f2fcf8f4f0efebe7e3ede9e5e1eeeae6e2ece8e4e0dfdbd7d3ddd9d5d1dedad6d2dcd8d4d0cfcbc7c3cdc9c5c1cecac6c2ccc8c4c0bfbbb7b3bdb9b5b1bebab6b2bcb8b4b0afaba7a3ada9a5a1aeaaa6a2aca8a4a09f9b97939d9995919e9a96929c9894908f8b87838d8985818e8a86828c8884807f7b77737d7975717e7a76727c7874706f6b67636d6965616e6a66626c6864605f5b57535d5955515e5a56525c5854504f4b47434d4945414e4a46424c4844403f3b37333d3935313e3a36323c3834302f2b27232d2925212e2a26222c2824201f1b17131d1915111e1a16121c1814100f0b07030d0905010e0a06020c080400fffbf7f3fefaf6f2fdf9f5f1fcf8f4f0efebe7e3eeeae6e2ede9e5e1ece8e4e0dfdbd7d3dedad6d2ddd9d5d1dcd8d4d0cfcbc7c3cecac6c2cdc9c5c1ccc8c4c0bfbbb7b3bebab6b2bdb9b5b1bcb8b4b0afaba7a3aeaaa6a2ada9a5a1aca8a4a09f9b97939e9a96929d9995919c9894908f8b87838e8a86828d8985818c8884807f7b77737e7a76727d7975717c7874706f6b67636e6a66626d6965616c6864605f5b57535e5a56525d5955515c5854504f4b47434e4a46424d4945414c4844403f3b37333e3a36323d3935313c3834302f2b27232e2a26222d2925212c2824201f1b17131e1a16121d1915111c1814100f0b07030e0a06020d0905010c080400fffdfefcf7f5f6f4fbf9faf8f3f1f2f0dfdddedcd7d5d6d4dbd9dad8d3d1d2d0efedeeece7e5e6e4ebe9eae8e3e1e2e0cfcdceccc7c5c6c4cbc9cac8c3c1c2c07f7d7e7c777576747b797a78737172705f5d5e5c575556545b595a58535152506f6d6e6c676566646b696a68636162604f4d4e4c474546444b494a4843414240bfbdbebcb7b5b6b4bbb9bab8b3b1b2b09f9d9e9c979596949b999a9893919290afadaeaca7a5a6a4aba9aaa8a3a1a2a08f8d8e8c878586848b898a88838182803f3d3e3c373536343b393a38333132301f1d1e1c171516141b191a18131112102f2d2e2c272526242b292a28232122200f0d0e0c070506040b090a0803010200fffefdfcf7f6f5f4fbfaf9f8f3f2f1f0dfdedddcd7d6d5d4dbdad9d8d3d2d1d0efeeedece7e6e5e4ebeae9e8e3e2e1e0cfcecdccc7c6c5c4cbcac9c8c3c2c1c07f7e7d7c777675747b7a7978737271705f5e5d5c575655545b5a5958535251506f6e6d6c676665646b6a6968636261604f4e4d4c474645444b4a494843424140bfbebdbcb7b6b5b4bbbab9b8b3b2b1b09f9e9d9c979695949b9a999893929190afaeadaca7a6a5a4abaaa9a8a3a2a1a08f8e8d8c878685848b8a8988838281803f3e3d3c373635343b3a3938333231301f1e1d1c171615141b1a1918131211102f2e2d2c272625242b2a2928232221200f0e0d0c070605040b0a090803020100fffdfefcfbf9faf8f7f5f6f4f3f1f2f0dfdddedcdbd9dad8d7d5d6d4d3d1d2d0efedeeecebe9eae8e7e5e6e4e3e1e2e0cfcdcecccbc9cac8c7c5c6c4c3c1c2c07f7d7e7c7b797a7877757674737172705f5d5e5c5b595a5857555654535152506f6d6e6c6b696a6867656664636162604f4d4e4c4b494a484745464443414240bfbdbebcbbb9bab8b7b5b6b4b3b1b2b09f9d9e9c9b999a989795969493919290afadaeacaba9aaa8a7a5a6a4a3a1a2a08f8d8e8c8b898a8887858684838182803f3d3e3c3b393a3837353634333132301f1d1e1c1b191a1817151614131112102f2d2e2c2b292a2827252624232122200f0d0e0c0b090a080705060403010200fffefdfcfbfaf9f8f7f6f5f4f3f2f1f0dfdedddcdbdad9d8d7d6d5d4d3d2d1d0efeeedecebeae9e8e7e6e5e4e3e2e1e0cfcecdcccbcac9c8c7c6c5c4c3c2c1c07f7e7d7c7b7a797877767574737271705f5e5d5c5b5a595857565554535251506f6e6d6c6b6a696867666564636261604f4e4d4c4b4a49484746454443424140bfbebdbcbbbab9b8b7b6b5b4b3b2b1b09f9e9d9c9b9a99989796959493929190afaeadacabaaa9a8a7a6a5a4a3a2a1a08f8e8d8c8b8a898887868584838281803f3e3d3c3b3a393837363534333231301f1e1d1c1b1a191817161514131211102f2e2d2c2b2a292827262524232221200f0e0d0c0b0a09080706050403020100fffdfefcf7f5f6f4fbf9faf8f3f1f2f0efedeeece7e5e6e4ebe9eae8e3e1e2e0dfdddedcd7d5d6d4dbd9dad8d3d1d2d0cfcdceccc7c5c6c4cbc9cac8c3c1c2c07f7d7e7c777576747b797a78737172706f6d6e6c676566646b696a68636162605f5d5e5c575556545b595a58535152504f4d4e4c474546444b494a4843414240bfbdbebcb7b5b6b4bbb9bab8b3b1b2b0afadaeaca7a5a6a4aba9aaa8a3a1a2a09f9d9e9c979596949b999a98939192908f8d8e8c878586848b898a88838182803f3d3e3c373536343b393a38333132302f2d2e2c272526242b292a28232122201f1d1e1c171516141b191a18131112100f0d0e0c070506040b090a0803010200fffefdfcf7f6f5f4fbfaf9f8f3f2f1f0efeeedece7e6e5e4ebeae9e8e3e2e1e0dfdedddcd7d6d5d4dbdad9d8d3d2d1d0cfcecdccc7c6c5c4cbcac9c8c3c2c1c07f7e7d7c777675747b7a7978737271706f6e6d6c676665646b6a6968636261605f5e5d5c575655545b5a5958535251504f4e4d4c474645444b4a494843424140bfbebdbcb7b6b5b4bbbab9b8b3b2b1b0afaeadaca7a6a5a4abaaa9a8a3a2a1a09f9e9d9c979695949b9a9998939291908f8e8d8c878685848b8a8988838281803f3e3d3c373635343b3a3938333231302f2e2d2c272625242b2a2928232221201f1e1d1c171615141b1a1918131211100f0e0d0c070605040b0a090803020100fffdfefcfbf9faf8f7f5f6f4f3f1f2f0efedeeecebe9eae8e7e5e6e4e3e1e2e0dfdddedcdbd9dad8d7d5d6d4d3d1d2d0cfcdcecccbc9cac8c7c5c6c4c3c1c2c07f7d7e7c7b797a7877757674737172706f6d6e6c6b696a6867656664636162605f5d5e5c5b595a5857555654535152504f4d4e4c4b494a484745464443414240bfbdbebcbbb9bab8b7b5b6b4b3b1b2b0afadaeacaba9aaa8a7a5a6a4a3a1a2a09f9d9e9c9b999a9897959694939192908f8d8e8c8b898a8887858684838182803f3d3e3c3b393a3837353634333132302f2d2e2c2b292a2827252624232122201f1d1e1c1b191a1817151614131112100f0d0e0c0b090a080705060403010200fffefdfcfbfaf9f8f7f6f5f4f3f2f1f0efeeedecebeae9e8e7e6e5e4e3e2e1e0dfdedddcdbdad9d8d7d6d5d4d3d2d1d0cfcecdcccbcac9c8c7c6c5c4c3c2c1c07f7e7d7c7b7a797877767574737271706f6e6d6c6b6a696867666564636261605f5e5d5c5b5a595857565554535251504f4e4d4c4b4a49484746454443424140bfbebdbcbbbab9b8b7b6b5b4b3b2b1b0afaeadacabaaa9a8a7a6a5a4a3a2a1a09f9e9d9c9b9a999897969594939291908f8e8d8c8b8a898887868584838281803f3e3d3c3b3a393837363534333231302f2e2d2c2b2a292827262524232221201f1e1d1c1b1a191817161514131211100f0e0d0c0b0a09080706050403020100fffdfefcf7f5f6f4fbf9faf8f3f1f2f0dfdddedcd7d5d6d4dbd9dad8d3d1d2d0efedeeece7e5e6e4ebe9eae8e3e1e2e0cfcdceccc7c5c6c4cbc9cac8c3c1c2c0bfbdbebcb7b5b6b4bbb9bab8b3b1b2b09f9d9e9c979596949b999a9893919290afadaeaca7a5a6a4aba9aaa8a3a1a2a08f8d8e8c878586848b898a88838182807f7d7e7c777576747b797a78737172705f5d5e5c575556545b595a58535152506f6d6e6c676566646b696a68636162604f4d4e4c474546444b494a48434142403f3d3e3c373536343b393a38333132301f1d1e1c171516141b191a18131112102f2d2e2c272526242b292a28232122200f0d0e0c070506040b090a0803010200fffefdfcf7f6f5f4fbfaf9f8f3f2f1f0dfdedddcd7d6d5d4dbdad9d8d3d2d1d0efeeedece7e6e5e4ebeae9e8e3e2e1e0cfcecdccc7c6c5c4cbcac9c8c3c2c1c0bfbebdbcb7b6b5b4bbbab9b8b3b2b1b09f9e9d9c979695949b9a999893929190afaeadaca7a6a5a4abaaa9a8a3a2a1a08f8e8d8c878685848b8a8988838281807f7e7d7c777675747b7a7978737271705f5e5d5c575655545b5a5958535251506f6e6d6c676665646b6a6968636261604f4e4d4c474645444b4a4948434241403f3e3d3c373635343b3a3938333231301f1e1d1c171615141b1a1918131211102f2e2d2c272625242b2a2928232221200f0e0d0c070605040b0a090803020100fffdfefcfbf9faf8f7f5f6f4f3f1f2f0dfdddedcdbd9dad8d7d5d6d4d3d1d2d0efedeeecebe9eae8e7e5e6e4e3e1e2e0cfcdcecccbc9cac8c7c5c6c4c3c1c2c0bfbdbebcbbb9bab8b7b5b6b4b3b1b2b09f9d9e9c9b999a989795969493919290afadaeacaba9aaa8a7a5a6a4a3a1a2a08f8d8e8c8b898a8887858684838182807f7d7e7c7b797a7877757674737172705f5d5e5c5b595a5857555654535152506f6d6e6c6b696a6867656664636162604f4d4e4c4b494a4847454644434142403f3d3e3c3b393a3837353634333132301f1d1e1c1b191a1817151614131112102f2d2e2c2b292a2827252624232122200f0d0e0c0b090a080705060403010200fffefdfcfbfaf9f8f7f6f5f4f3f2f1f0dfdedddcdbdad9d8d7d6d5d4d3d2d1d0efeeedecebeae9e8e7e6e5e4e3e2e1e0cfcecdcccbcac9c8c7c6c5c4c3c2c1c0bfbebdbcbbbab9b8b7b6b5b4b3b2b1b09f9e9d9c9b9a99989796959493929190afaeadacabaaa9a8a7a6a5a4a3a2a1a08f8e8d8c8b8a898887868584838281807f7e7d7c7b7a797877767574737271705f5e5d5c5b5a595857565554535251506f6e6d6c6b6a696867666564636261604f4e4d4c4b4a494847464544434241403f3e3d3c3b3a393837363534333231301f1e1d1c1b1a191817161514131211102f2e2d2c2b2a292827262524232221200f0e0d0c0b0a09080706050403020100fffdfefcf7f5f6f4fbf9faf8f3f1f2f0efedeeece7e5e6e4ebe9eae8e3e1e2e0dfdddedcd7d5d6d4dbd9dad8d3d1d2d0cfcdceccc7c5c6c4cbc9cac8c3c1c2c0bfbdbebcb7b5b6b4bbb9bab8b3b1b2b0afadaeaca7a5a6a4aba9aaa8a3a1a2a09f9d9e9c979596949b999a98939192908f8d8e8c878586848b898a88838182807f7d7e7c777576747b797a78737172706f6d6e6c676566646b696a68636162605f5d5e5c575556545b595a58535152504f4d4e4c474546444b494a48434142403f3d3e3c373536343b393a38333132302f2d2e2c272526242b292a28232122201f1d1e1c171516141b191a18131112100f0d0e0c070506040b090a0803010200fffefdfcf7f6f5f4fbfaf9f8f3f2f1f0efeeedece7e6e5e4ebeae9e8e3e2e1e0dfdedddcd7d6d5d4dbdad9d8d3d2d1d0cfcecdccc7c6c5c4cbcac9c8c3c2c1c0bfbebdbcb7b6b5b4bbbab9b8b3b2b1b0afaeadaca7a6a5a4abaaa9a8a3a2a1a09f9e9d9c979695949b9a9998939291908f8e8d8c878685848b8a8988838281807f7e7d7c777675747b7a7978737271706f6e6d6c676665646b6a6968636261605f5e5d5c575655545b5a5958535251504f4e4d4c474645444b4a4948434241403f3e3d3c373635343b3a3938333231302f2e2d2c272625242b2a2928232221201f1e1d1c171615141b1a1918131211100f0e0d0c070605040b0a090803020100fffdfefcfbf9faf8f7f5f6f4f3f1f2f0efedeeecebe9eae8e7e5e6e4e3e1e2e0dfdddedcdbd9dad8d7d5d6d4d3d1d2d0cfcdcecccbc9cac8c7c5c6c4c3c1c2c0bfbdbebcbbb9bab8b7b5b6b4b3b1b2b0afadaeacaba9aaa8a7a5a6a4a3a1a2a09f9d9e9c9b999a9897959694939192908f8d8e8c8b898a8887858684838182807f7d7e7c7b797a7877757674737172706f6d6e6c6b696a6867656664636162605f5d5e5c5b595a5857555654535152504f4d4e4c4b494a4847454644434142403f3d3e3c3b393a3837353634333132302f2d2e2c2b292a2827252624232122201f1d1e1c1b191a1817151614131112100f0d0e0c0b090a080705060403010200fffefdfcfbfaf9f8f7f6f5f4f3f2f1f0efeeedecebeae9e8e7e6e5e4e3e2e1e0dfdedddcdbdad9d8d7d6d5d4d3d2d1d0cfcecdcccbcac9c8c7c6c5c4c3c2c1c0bfbebdbcbbbab9b8b7b6b5b4b3b2b1b0afaeadacabaaa9a8a7a6a5a4a3a2a1a09f9e9d9c9b9a999897969594939291908f8e8d8c8b8a898887868584838281807f7e7d7c7b7a797877767574737271706f6e6d6c6b6a696867666564636261605f5e5d5c5b5a595857565554535251504f4e4d4c4b4a494847464544434241403f3e3d3c3b3a393837363534333231302f2e2d2c2b2a292827262524232221201f1e1d1c1b1a191817161514131211100f0e0d0c0b0a09080706050403020100

def QMt : ℕ := 0x2020c042830e022428d062c38f40a122c44a932e42a52ad46ad3af2060a1c2468b1e2264a9d266cb9f60e1a3c64e9b3e62e5abd66edbbf812224c852a34e83262cd872e3cfc1a326cc5ab36ec3a72edc7af3efa162a5ca56ab5ea366adda76ebdfe1e3a7ce5ebb7ee3e7afde7efbff022428d062c38f002020c042830e42a52ad46ad3af40a122c44a932e2264a9d266cb9f2060a1c2468b1e62e5abd66edbbf60e1a3c64e9b3e83262cd872e3cf812224c852a34ec3a72edc7af3efc1a326cc5ab36ea366adda76ebdfa162a5ca56ab5ee3e7afde7efbffe1e3a7ce5ebb7e042830e002020c062c38f022428d44a932e40a122c46ad3af42a52ad2468b1e2060a1c266cb9f2264a9d64e9b3e60e1a3c66edbbf62e5abd852a34e812224c872e3cf83262cdc5ab36ec1a326cc7af3efc3a72eda56ab5ea162a5ca76ebdfa366adde5ebb7ee1e3a7ce7efbffe3e7afd062c38f022428d042830e002020c46ad3af42a52ad44a932e40a122c266cb9f2264a9d2468b1e2060a1c66edbbf62e5abd64e9b3e60e1a3c872e3cf83262cd852a34e812224cc7af3efc3a72edc5ab36ec1a326ca76ebdfa366adda56ab5ea162a5ce7efbffe3e7afde5ebb7ee1e3a7c08300080c3810a0a340890e3c18b48b10284cb912a4ab50a94ebd1ab28708182c7891a2a748992e7c99b68f18386cf993a6af58b96efd9bb89320488d3a14a8b360c98f3e1cbc9b3068cdbb16acbb70e9cfbf1eba972858ad7a95aab768d9af7e9dbe9f3878edfb97aebf78f9efff9fb0a340890e3c18b08300080c3810a4ab50a94ebd1ab48b10284cb912a2a748992e7c99b28708182c7891a6af58b96efd9bb68f18386cf993a8b360c98f3e1cb89320488d3a14acbb70e9cfbf1ebc9b3068cdbb16aab768d9af7e9dba972858ad7a95aebf78f9efff9fbe9f3878edfb97a0c3810a08300080e3c18b0a340894cb912a48b10284ebd1ab4ab50a92c7891a28708182e7c99b2a748996cf993a68f18386efd9bb6af58b98d3a14a89320488f3e1cb8b360c9cdbb16ac9b3068cfbf1ebcbb70e9ad7a95aa972858af7e9dbab768d9edfb97ae9f3878efff9fbebf78f90e3c18b0a340890c3810a08300084ebd1ab4ab50a94cb912a48b10282e7c99b2a748992c7891a28708186efd9bb6af58b96cf993a68f18388f3e1cb8b360c98d3a14a8932048cfbf1ebcbb70e9cdbb16ac9b3068af7e9dbab768d9ad7a95aa972858efff9fbebf78f9edfb97ae9f3878100060414087061204685160c7875081624548972652856a5568d7a73040e143448f163244e95364cf9770c1e3474c9f3672c5eb576cdfb79102644950a74693066c5970e7c7d183664d58b766d3876e5d78f7e7b142e54b54af56b346ed5b74efd7f1c3e74f5cbf76f3c7ef5f7cfff71204685160c7871000604140870652856a5568d7a7508162454897263244e95364cf973040e143448f1672c5eb576cdfb770c1e3474c9f3693066c5970e7c79102644950a746d3876e5d78f7e7d183664d58b766b346ed5b74efd7b142e54b54af56f3c7ef5f7cfff7f1c3e74f5cbf7614087061000604160c787120468554897265081624568d7a752856a53448f163040e14364cf973244e9574c9f3670c1e3476cdfb772c5eb5950a7469102644970e7c793066c5d58b766d183664d78f7e7d3876e5b54af56b142e54b74efd7b346ed5f5cbf76f1c3e74f7cfff7f3c7ef5160c787120468514087061000604568d7a752856a554897265081624364cf973244e953448f163040e1476cdfb772c5eb574c9f3670c1e34970e7c793066c5950a7469102644d78f7e7d3876e5d58b766d183664b74efd7b346ed5b54af56b142e54f7cfff7f3c7ef5f5cbf76f1c3e7418104001c185021a144811e1c58358914205c995225a954a15e9d5a33850c103c58d123a54c913e5cd9378d1c307cd9d327ad5cb17edddb399124409d1a5429b164c19f1e5c3d993460dd9b562db974e1df9f5e3b952c50bd5ad52bb56cd1bf5edd3f9d3c70fddbd72fbd7cf1ffdfdf31a144811e1c58318104001c185025a954a15e9d5a358914205c995223a54c913e5cd933850c103c58d127ad5cb17edddb378d1c307cd9d329b164c19f1e5c399124409d1a542db974e1df9f5e3d993460dd9b562bb56cd1bf5edd3b952c50bd5ad52fbd7cf1ffdfdf3f9d3c70fddbd721c1850218104001e1c5831a144815c9952258914205e9d5a35a954a13c58d123850c103e5cd933a54c917cd9d3278d1c307edddb37ad5cb19d1a54299124409f1e5c39b164c1dd9b562d993460df9f5e3db974e1bd5ad52b952c50bf5edd3bb56cd1fddbd72f9d3c70ffdfdf3fbd7cf11e1c5831a144811c1850218104005e9d5a35a954a15c9952258914203e5cd933a54c913c58d123850c107edddb37ad5cb17cd9d3278d1c309f1e5c39b164c19d1a5429912440df9f5e3db974e1dd9b562d993460bf5edd3bb56cd1bd5ad52b952c50ffdfdf3fbd7cf1fddbd72f9d3c702060a1c2264a9d2468b1e266cb9f60e1a3c62e5abd64e9b3e66edbbf002020c022428d042830e062c38f40a122c42a52ad44a932e46ad3afa162a5ca366adda56ab5ea76ebdfe1e3a7ce3e7afde5ebb7ee7efbff812224c83262cd852a34e872e3cfc1a326cc3a72edc5ab36ec7af3ef2264a9d2060a1c266cb9f2468b1e62e5abd60e1a3c66edbbf64e9b3e022428d002020c062c38f042830e42a52ad40a122c46ad3af44a932ea366adda162a5ca76ebdfa56ab5ee3e7afde1e3a7ce7efbffe5ebb7e83262cd812224c872e3cf852a34ec3a72edc1a326cc7af3efc5ab36e2468b1e266cb9f2060a1c2264a9d64e9b3e66edbbf60e1a3c62e5abd042830e062c38f002020c022428d44a932e46ad3af40a122c42a52ada56ab5ea76ebdfa162a5ca366adde5ebb7ee7efbffe1e3a7ce3e7afd852a34e872e3cf812224c83262cdc5ab36ec7af3efc1a326cc3a72ed266cb9f2468b1e2264a9d2060a1c66edbbf64e9b3e62e5abd60e1a3c062c38f042830e022428d002020c46ad3af44a932e42a52ad40a122ca76ebdfa56ab5ea366adda162a5ce7efbffe5ebb7ee3e7afde1e3a7c872e3cf852a34e83262cd812224cc7af3efc5ab36ec3a72edc1a326c28708182a748992c7891a2e7c99b68f18386af58b96cf993a6efd9bb08300080a340890c3810a0e3c18b48b10284ab50a94cb912a4ebd1aba972858ab768d9ad7a95aaf7e9dbe9f3878ebf78f9edfb97aefff9fb89320488b360c98d3a14a8f3e1cbc9b3068cbb70e9cdbb16acfbf1eb2a7489928708182e7c99b2c7891a6af58b968f18386efd9bb6cf993a0a3408908300080e3c18b0c3810a4ab50a948b10284ebd1ab4cb912aab768d9a972858af7e9dbad7a95aebf78f9e9f3878efff9fbedfb97a8b360c989320488f3e1cb8d3a14acbb70e9c9b3068cfbf1ebcdbb16a2c7891a2e7c99b28708182a748996cf993a6efd9bb68f18386af58b90c3810a0e3c18b08300080a340894cb912a4ebd1ab48b10284ab50a9ad7a95aaf7e9dba972858ab768d9edfb97aefff9fbe9f3878ebf78f98d3a14a8f3e1cb89320488b360c9cdbb16acfbf1ebc9b3068cbb70e92e7c99b2c7891a2a7489928708186efd9bb6cf993a6af58b968f18380e3c18b0c3810a0a3408908300084ebd1ab4cb912a4ab50a948b1028af7e9dbad7a95aab768d9a972858efff9fbedfb97aebf78f9e9f38788f3e1cb8d3a14a8b360c98932048cfbf1ebcdbb16acbb70e9c9b30683040e143244e953448f16364cf9770c1e3472c5eb574c9f3676cdfb7100060412046851408706160c787508162452856a55489726568d7a7b142e54b346ed5b54af56b74efd7f1c3e74f3c7ef5f5cbf76f7cfff7910264493066c5950a746970e7c7d183664d3876e5d58b766d78f7e73244e953040e14364cf973448f1672c5eb570c1e3476cdfb774c9f3612046851000604160c787140870652856a55081624568d7a75489726b346ed5b142e54b74efd7b54af56f3c7ef5f1c3e74f7cfff7f5cbf7693066c59102644970e7c7950a746d3876e5d183664d78f7e7d58b7663448f16364cf973040e143244e9574c9f3676cdfb770c1e3472c5eb51408706160c787100060412046855489726568d7a7508162452856a5b54af56b74efd7b142e54b346ed5f5cbf76f7cfff7f1c3e74f3c7ef5950a746970e7c7910264493066c5d58b766d78f7e7d183664d3876e5364cf973448f163244e953040e1476cdfb774c9f3672c5eb570c1e34160c787140870612046851000604568d7a7548972652856a55081624b74efd7b54af56b346ed5b142e54f7cfff7f5cbf76f3c7ef5f1c3e74970e7c7950a74693066c59102644d78f7e7d58b766d3876e5d1836643850c103a54c913c58d123e5cd9378d1c307ad5cb17cd9d327edddb318104001a144811c185021e1c58358914205a954a15c995225e9d5a3b952c50bb56cd1bd5ad52bf5edd3f9d3c70fbd7cf1fddbd72ffdfdf399124409b164c19d1a5429f1e5c3d993460db974e1dd9b562df9f5e33a54c913850c103e5cd933c58d127ad5cb178d1c307edddb37cd9d321a1448118104001e1c5831c185025a954a158914205e9d5a35c99522bb56cd1b952c50bf5edd3bd5ad52fbd7cf1f9d3c70ffdfdf3fddbd729b164c199124409f1e5c39d1a542db974e1d993460df9f5e3dd9b5623c58d123e5cd933850c103a54c917cd9d327edddb378d1c307ad5cb11c185021e1c58318104001a144815c995225e9d5a358914205a954a1bd5ad52bf5edd3b952c50bb56cd1fddbd72ffdfdf3f9d3c70fbd7cf19d1a5429f1e5c399124409b164c1dd9b562df9f5e3d993460db974e13e5cd933c58d123a54c913850c107edddb37cd9d327ad5cb178d1c301e1c5831c185021a1448118104005e9d5a35c995225a954a15891420bf5edd3bd5ad52bb56cd1b952c50ffdfdf3fddbd72fbd7cf1f9d3c709f1e5c39d1a5429b164c19912440df9f5e3dd9b562db974e1d993460409142c449952e42954ad469d5af001040c041850e021448d061c58f60d1c3c64d9d3e62d5cbd66dddbf2050c1c2458d1e2254c9d265cd9fc19346cc59b56ec3974edc79f5ef811244c851a54e83164cd871e5cfe1d3c7ce5dbd7ee3d7cfde7dfdffa152c5ca55ad5ea356cdda75eddf42954ad469d5af409142c449952e021448d061c58f001040c041850e62d5cbd66dddbf60d1c3c64d9d3e2254c9d265cd9f2050c1c2458d1ec3974edc79f5efc19346cc59b56e83164cd871e5cf811244c851a54ee3d7cfde7dfdffe1d3c7ce5dbd7ea356cdda75eddfa152c5ca55ad5e449952e409142c469d5af42954ad041850e001040c061c58f021448d64d9d3e60d1c3c66dddbf62d5cbd2458d1e2050c1c265cd9f2254c9dc59b56ec19346cc79f5efc3974ed851a54e811244c871e5cf83164cde5dbd7ee1d3c7ce7dfdffe3d7cfda55ad5ea152c5ca75eddfa356cdd469d5af42954ad449952e409142c061c58f021448d041850e001040c66dddbf62d5cbd64d9d3e60d1c3c265cd9f2254c9d2458d1e2050c1cc79f5efc3974edc59b56ec19346c871e5cf83164cd851a54e811244ce7dfdffe3d7cfde5dbd7ee1d3c7ca75eddfa356cdda55ad5ea152c5c48816284c8972a4a856a94e8d7ab08006080c0870a0a046890e0c78b68c1e386cc9f3a6ac5eb96ecdfbb2840e182c48f1a2a44e992e4cf9bc983668cd8b76acb876e9cf8f7eb89026488d0a74a8b066c98f0e7cbe9c3e78edcbf7aebc7ef9efcfffba942e58ad4af5aab46ed9af4efdb4a856a94e8d7ab48816284c8972a0a046890e0c78b08006080c0870a6ac5eb96ecdfbb68c1e386cc9f3a2a44e992e4cf9b2840e182c48f1acb876e9cf8f7ebc983668cd8b76a8b066c98f0e7cb89026488d0a74aebc7ef9efcfffbe9c3e78edcbf7aab46ed9af4efdba942e58ad4af5a4c8972a48816284e8d7ab4a856a90c0870a08006080e0c78b0a046896cc9f3a68c1e386ecdfbb6ac5eb92c48f1a2840e182e4cf9b2a44e99cd8b76ac983668cf8f7ebcb876e98d0a74a89026488f0e7cb8b066c9edcbf7ae9c3e78efcfffbebc7ef9ad4af5aa942e58af4efdbab46ed94e8d7ab4a856a94c8972a48816280e0c78b0a046890c0870a08006086ecdfbb6ac5eb96cc9f3a68c1e382e4cf9b2a44e992c48f1a2840e18cf8f7ebcb876e9cd8b76ac9836688f0e7cb8b066c98d0a74a8902648efcfffbebc7ef9edcbf7ae9c3e78af4efdbab46ed9ad4af5aa942e5850b102454b912652b50a556bd1a7103000414381061234085163c18770f183474f993672f58b576fd9b7307081434789163274895367c997d1b3064d5bb166d3b70e5d7bf1e79132044953a14693360c5973e1c7f1f3874f5fb976f3f78f5f7ff9f7b172854b57a956b3768d5b77e9d752b50a556bd1a750b102454b91261234085163c1871030004143810672f58b576fd9b770f183474f99363274895367c99730708143478916d3b70e5d7bf1e7d1b3064d5bb16693360c5973e1c79132044953a146f3f78f5f7ff9f7f1f3874f5fb976b3768d5b77e9d7b172854b57a95654b912650b102456bd1a752b50a514381061030004163c187123408574f993670f183476fd9b772f58b534789163070814367c9973274895d5bb166d1b3064d7bf1e7d3b70e5953a1469132044973e1c793360c5f5fb976f1f3874f7ff9f7f3f78f5b57a956b172854b77e9d7b3768d556bd1a752b50a554b912650b1024163c18712340851438106103000476fd9b772f58b574f993670f1834367c997327489534789163070814d7bf1e7d3b70e5d5bb166d1b3064973e1c793360c5953a1469132044f7ff9f7f3f78f5f5fb976f1f3874b77e9d7b3768d5b57a956b17285458a12205ca93225aa52a15ead3a318202001c283021a242811e2c38378e1a307ce9b327ae5ab17eedbb33860a103c68b123a64a913e6cb93d9a3260ddab362dba72e1dfaf3e399222409d2a3429b262c19f2e3c3f9e3a70fdebb72fbe7af1ffefbf3b962a50bd6ab52bb66ad1bf6ebd35aa52a15ead3a358a12205ca93221a242811e2c38318202001c283027ae5ab17eedbb378e1a307ce9b323a64a913e6cb933860a103c68b12dba72e1dfaf3e3d9a3260ddab3629b262c19f2e3c399222409d2a342fbe7af1ffefbf3f9e3a70fdebb72bb66ad1bf6ebd3b962a50bd6ab525ca932258a12205ead3a35aa52a11c2830218202001e2c3831a242817ce9b3278e1a307eedbb37ae5ab13c68b123860a103e6cb933a64a91ddab362d9a3260dfaf3e3dba72e19d2a34299222409f2e3c39b262c1fdebb72f9e3a70ffefbf3fbe7af1bd6ab52b962a50bf6ebd3bb66ad15ead3a35aa52a15ca932258a12201e2c3831a242811c2830218202007eedbb37ae5ab17ce9b3278e1a303e6cb933a64a913c68b123860a10dfaf3e3dba72e1ddab362d9a32609f2e3c39b262c19d2a3429922240ffefbf3fbe7af1fdebb72f9e3a70bf6ebd3bb66ad1bd6ab52b962a5060d1c3c62d5cbd64d9d3e66dddbf2050c1c2254c9d2458d1e265cd9f409142c42954ad449952e469d5af001040c021448d041850e061c58fe1d3c7ce3d7cfde5dbd7ee7dfdffa152c5ca356cdda55ad5ea75eddfc19346cc3974edc59b56ec79f5ef811244c83164cd851a54e871e5cf62d5cbd60d1c3c66dddbf64d9d3e2254c9d2050c1c265cd9f2458d1e42954ad409142c469d5af449952e021448d001040c061c58f041850ee3d7cfde1d3c7ce7dfdffe5dbd7ea356cdda152c5ca75eddfa55ad5ec3974edc19346cc79f5efc59b56e83164cd811244c871e5cf851a54e64d9d3e66dddbf60d1c3c62d5cbd2458d1e265cd9f2050c1c2254c9d449952e469d5af409142c42954ad041850e061c58f001040c021448de5dbd7ee7dfdffe1d3c7ce3d7cfda55ad5ea75eddfa152c5ca356cddc59b56ec79f5efc19346cc3974ed851a54e871e5cf811244c83164cd66dddbf64d9d3e62d5cbd60d1c3c265cd9f2458d1e2254c9d2050c1c469d5af449952e42954ad409142c061c58f041850e021448d001040ce7dfdffe5dbd7ee3d7cfde1d3c7ca75eddfa55ad5ea356cdda152c5cc79f5efc59b56ec3974edc19346c871e5cf851a54e83164cd811244c68c1e386ac5eb96cc9f3a6ecdfbb2840e182a44e992c48f1a2e4cf9b48816284a856a94c8972a4e8d7ab08006080a046890c0870a0e0c78be9c3e78ebc7ef9edcbf7aefcfffba942e58ab46ed9ad4af5aaf4efdbc983668cb876e9cd8b76acf8f7eb89026488b066c98d0a74a8f0e7cb6ac5eb968c1e386ecdfbb6cc9f3a2a44e992840e182e4cf9b2c48f1a4a856a948816284e8d7ab4c8972a0a0468908006080e0c78b0c0870aebc7ef9e9c3e78efcfffbedcbf7aab46ed9a942e58af4efdbad4af5acb876e9c983668cf8f7ebcd8b76a8b066c989026488f0e7cb8d0a74a6cc9f3a6ecdfbb68c1e386ac5eb92c48f1a2e4cf9b2840e182a44e994c8972a4e8d7ab48816284a856a90c0870a0e0c78b08006080a04689edcbf7aefcfffbe9c3e78ebc7ef9ad4af5aaf4efdba942e58ab46ed9cd8b76acf8f7ebc983668cb876e98d0a74a8f0e7cb89026488b066c96ecdfbb6cc9f3a6ac5eb968c1e382e4cf9b2c48f1a2a44e992840e184e8d7ab4c8972a4a856a948816280e0c78b0c0870a0a046890800608efcfffbedcbf7aebc7ef9e9c3e78af4efdbad4af5aab46ed9a942e58cf8f7ebcd8b76acb876e9c9836688f0e7cb8d0a74a8b066c9890264870f183472f58b574f993676fd9b7307081432748953478916367c99750b102452b50a554b912656bd1a7103000412340851438106163c187f1f3874f3f78f5f5fb976f7ff9f7b172854b3768d5b57a956b77e9d7d1b3064d3b70e5d5bb166d7bf1e7913204493360c5953a146973e1c772f58b570f183476fd9b774f993632748953070814367c997347891652b50a550b102456bd1a754b912612340851030004163c1871438106f3f78f5f1f3874f7ff9f7f5fb976b3768d5b172854b77e9d7b57a956d3b70e5d1b3064d7bf1e7d5bb16693360c59132044973e1c7953a14674f993676fd9b770f183472f58b53478916367c9973070814327489554b912656bd1a750b102452b50a51438106163c18710300041234085f5fb976f7ff9f7f1f3874f3f78f5b57a956b77e9d7b172854b3768d5d5bb166d7bf1e7d1b3064d3b70e5953a146973e1c7913204493360c576fd9b774f993672f58b570f1834367c99734789163274895307081456bd1a754b912652b50a550b1024163c187143810612340851030004f7ff9f7f5fb976f3f78f5f1f3874b77e9d7b57a956b3768d5b172854d7bf1e7d5bb166d3b70e5d1b3064973e1c7953a14693360c5913204478e1a307ae5ab17ce9b327eedbb33860a103a64a913c68b123e6cb9358a12205aa52a15ca93225ead3a318202001a242811c283021e2c383f9e3a70fbe7af1fdebb72ffefbf3b962a50bb66ad1bd6ab52bf6ebd3d9a3260dba72e1ddab362dfaf3e399222409b262c19d2a3429f2e3c37ae5ab178e1a307eedbb37ce9b323a64a913860a103e6cb933c68b125aa52a158a12205ead3a35ca93221a2428118202001e2c3831c28302fbe7af1f9e3a70ffefbf3fdebb72bb66ad1b962a50bf6ebd3bd6ab52dba72e1d9a3260dfaf3e3ddab3629b262c199222409f2e3c39d2a3427ce9b327eedbb378e1a307ae5ab13c68b123e6cb933860a103a64a915ca93225ead3a358a12205aa52a11c283021e2c38318202001a24281fdebb72ffefbf3f9e3a70fbe7af1bd6ab52bf6ebd3b962a50bb66ad1ddab362dfaf3e3d9a3260dba72e19d2a3429f2e3c399222409b262c17eedbb37ce9b327ae5ab178e1a303e6cb933c68b123a64a913860a105ead3a35ca93225aa52a158a12201e2c3831c283021a242811820200ffefbf3fdebb72fbe7af1f9e3a70bf6ebd3bd6ab52bb66ad1b962a50dfaf3e3ddab362dba72e1d9a32609f2e3c39d2a3429b262c19922240810a0c3912a4cb891a2c7993a6cfa14a8d3b16acdba95aad7b97aedfc18b0e3d1ab4ebc99b2e7d9bb6efe1cb8f3f1ebcfbe9dbaf7f9fbeff0008083102848b0818287183868f20488933068c9b2858a973878e9f40890a350a94ab48992a758b96af60c98b370e9cbb68d9ab778f9ebf830e042932e44a8b1e2469b3e64ea34e852b36ec5aab5ea56bb7ee5ec38f062d3af46acb9f266dbbf66ee3cf872f3efc7aebdfa76fbffe7e020c002122c40a0a1c2061a3c60e224c812326cc1a2a5ca163a7ce1e428d02252ad42a4a9d2265abd62e62cd83272edc3a6adda367afde3e85021c195225c98d123c59d327cda5429d1b562dd9ad52bd5bd72fddc5831e1d5a35e9cd933e5ddb37ede5c39f1f5e3df9edd3bf5fdf3ffd040018114205890c103851c3078d24409913460d992c50b953c70f9d44811a154a15a94c913a55cb17ad64c19b174e1db96cd1bb57cf1fbd870614097265488f163449f3674ca746950b766d58af56b54bf76f5cc787160d7a7568cf97364dfb776ce7c7970f7e7d78efd7b74fff7f7c060410016245080e143041e3470c26449103664d182e54b143e74f1c468512056a55284e953245eb572c66c593076e5d386ed5b347ef5f3c891a2c7993a6cf810a0c3912a4cba95aad7b97aedfa14a8d3b16acdbc99b2e7d9bb6efc18b0e3d1ab4ebe9dbaf7f9fbeffe1cb8f3f1ebcfb0818287183868f0008083102848b2858a973878e9f20488933068c9b48992a758b96af40890a350a94ab68d9ab778f9ebf60c98b370e9cbb8b1e2469b3e64e830e042932e44aab5ea56bb7ee5ea34e852b36ec5acb9f266dbbf66ec38f062d3af46aebdfa76fbffe7ee3cf872f3efc7a0a1c2061a3c60e020c002122c40a2a5ca163a7ce1e224c812326cc1a4a9d2265abd62e428d02252ad42a6adda367afde3e62cd83272edc3a8d123c59d327cd85021c195225c9ad52bd5bd72fdda5429d1b562dd9cd933e5ddb37edc5831e1d5a35e9edd3bf5fdf3ffde5c39f1f5e3df90c103851c3078d040018114205892c50b953c70f9d24409913460d994c913a55cb17ad44811a154a15a96cd1bb57cf1fbd64c19b174e1db98f163449f3674c87061409726548af56b54bf76f5ca746950b766d58cf97364dfb776cc787160d7a7568efd7b74fff7f7ce7c7970f7e7d780e143041e3470c060410016245082e54b143e74f1c26449103664d184e953245eb572c468512056a55286ed5b347ef5f3c66c593076e5d38912a4cb810a0c3993a6cf891a2c7b16acdba14a8d3b97aedfa95aad7d1ab4ebc18b0e3d9bb6efc99b2e7f1ebcfbe1cb8f3f9fbeffe9dbaf7102848b0008083183868f08182873068c9b20488933878e9f2858a9750a94ab40890a358b96af48992a770e9cbb60c98b378f9ebf68d9ab7932e44a830e0429b3e64e8b1e246b36ec5aa34e852bb7ee5eab5ea56d3af46ac38f062dbbf66ecb9f266f3efc7ae3cf872fbffe7eebdfa76122c40a020c0021a3c60e0a1c206326cc1a224c8123a7ce1e2a5ca1652ad42a428d0225abd62e4a9d22672edc3a62cd8327afde3e6adda3695225c985021c19d327cd8d123c5b562dd9a5429d1bd72fddad52bd5d5a35e9c5831e1ddb37edcd933e5f5e3df9e5c39f1fdf3ffdedd3bf5142058904001811c3078d0c103853460d9924409913c70f9d2c50b9554a15a944811a15cb17ad4c913a574e1db964c19b17cf1fbd6cd1bb5972654887061409f3674c8f16344b766d58a746950bf76f5caf56b54d7a7568c787160dfb776ccf97364f7e7d78e7c7970fff7f7cefd7b74162450806041001e3470c0e143043664d1826449103e74f1c2e54b1456a552846851205eb572c4e9532476e5d3866c59307ef5f3c6ed5b34993a6cf891a2c7912a4cb810a0c3b97aedfa95aad7b16acdba14a8d3d9bb6efc99b2e7d1ab4ebc18b0e3f9fbeffe9dbaf7f1ebcfbe1cb8f3183868f0818287102848b00080833878e9f2858a973068c9b204889358b96af48992a750a94ab40890a378f9ebf68d9ab770e9cbb60c98b39b3e64e8b1e246932e44a830e042bb7ee5eab5ea56b36ec5aa34e852dbbf66ecb9f266d3af46ac38f062fbffe7eebdfa76f3efc7ae3cf8721a3c60e0a1c206122c40a020c0023a7ce1e2a5ca16326cc1a224c8125abd62e4a9d22652ad42a428d0227afde3e6adda3672edc3a62cd8329d327cd8d123c595225c985021c1bd72fddad52bd5b562dd9a5429d1ddb37edcd933e5d5a35e9c5831e1fdf3ffdedd3bf5f5e3df9e5c39f11c3078d0c10385142058904001813c70f9d2c50b953460d9924409915cb17ad4c913a554a15a944811a17cf1fbd6cd1bb574e1db964c19b19f3674c8f1634497265488706140bf76f5caf56b54b766d58a746950dfb776ccf97364d7a7568c787160fff7f7cefd7b74f7e7d78e7c79701e3470c0e14304162450806041003e74f1c2e54b143664d1826449105eb572c4e9532456a552846851207ef5f3c6ed5b3476e5d3866c5930a146953b166d5ba956b57b976f5f8106143912654b8916347993674fe1c7973f1e7d7be9d7b77f9f7f7fc187163d1a756bc997367d9b776f20449133064d1b2854b173874f1f0004103102450b0814307183470f60c593370e5d3b68d5b3778f5f3f408512350a552b489532758b572fa3429d2b362ddaab52bd6bb72fde83021c293225ca8b123c69b327cee3c39f2f3e3dfaebd3bf6fbf3ffec3831e2d3a35eacb933e6dbb37ee22409923260d9a2a50b963a70f9e0200182122058a0a103861a3078e62c19b272e1dba6ad1bb67af1fbe42811a252a15aa4a913a65ab17aea54e851b56ec59ad5ea55bd7ee5d850e041952e4498d1e2459d3e64de5cf871f5efc79eddfa75fdffe7dc58f061d5af469cd9f265ddbf66d244c811346cc192c5ca153c7ce1d040c001142c4090c1c2051c3c60d64cd83174edc396cdda357cfde3d448d02154ad4294c9d2255cbd62da74a8d0b76acd8af5aad4bf7aedc870a0c0972a4c88f1a2c49f3a6cce7cb8f0f7ebcf8efdbaf4fffbefcc78b0e0d7ab4e8cf9b2e4dfbb6ec26488903668c982e58a943e78e9c060808016284880e182841e3868c66c98b076e9cb86ed9ab47ef9ebc46890a056a94a84e992a45eb96aca956b57b976f5fa146953b166d5b8916347993674f8106143912654be9d7b77f9f7f7fe1c7973f1e7d7bc997367d9b776fc187163d1a756b2854b173874f1f20449133064d1b0814307183470f0004103102450b68d5b3778f5f3f60c593370e5d3b489532758b572f408512350a552bab52bd6bb72fdea3429d2b362dda8b123c69b327ce83021c293225caebd3bf6fbf3ffee3c39f2f3e3dfacb933e6dbb37eec3831e2d3a35ea2a50b963a70f9e22409923260d9a0a103861a3078e0200182122058a6ad1bb67af1fbe62c19b272e1dba4a913a65ab17ae42811a252a15aaad5ea55bd7ee5da54e851b56ec598d1e2459d3e64d850e041952e449eddfa75fdffe7de5cf871f5efc79cd9f265ddbf66dc58f061d5af4692c5ca153c7ce1d244c811346cc190c1c2051c3c60d040c001142c4096cdda357cfde3d64cd83174edc394c9d2255cbd62d448d02154ad429af5aad4bf7aedca74a8d0b76acd88f1a2c49f3a6cc870a0c0972a4c8efdbaf4fffbefce7cb8f0f7ebcf8cf9b2e4dfbb6ecc78b0e0d7ab4e82e58a943e78e9c26488903668c980e182841e3868c060808016284886ed9ab47ef9ebc66c98b076e9cb84e992a45eb96ac46890a056a94a8b166d5ba146953b976f5fa956b57912654b8106143993674f8916347f1e7d7be1c7973f9f7f7fe9d7b77d1a756bc187163d9b776fc9973673064d1b20449133874f1f2854b17102450b0004103183470f081430770e5d3b60c593378f5f3f68d5b3750a552b408512358b572f4895327b362ddaa3429d2bb72fdeab52bd693225ca83021c29b327ce8b123c6f3e3dfae3c39f2fbf3ffeebd3bf6d3a35eac3831e2dbb37eecb933e63260d9a22409923a70f9e2a50b96122058a02001821a3078e0a1038672e1dba62c19b27af1fbe6ad1bb652a15aa42811a25ab17ae4a913a6b56ec59a54e851bd7ee5dad5ea55952e449850e0419d3e64d8d1e245f5efc79e5cf871fdffe7deddfa75d5af469c58f061ddbf66dcd9f265346cc19244c8113c7ce1d2c5ca15142c409040c0011c3c60d0c1c20574edc3964cd8317cfde3d6cdda3554ad429448d0215cbd62d4c9d225b76acd8a74a8d0bf7aedcaf5aad4972a4c8870a0c09f3a6cc8f1a2c4f7ebcf8e7cb8f0fffbefcefdbaf4d7ab4e8c78b0e0dfbb6eccf9b2e43668c9826488903e78e9c2e58a94162848806080801e3868c0e1828476e9cb866c98b07ef9ebc6ed9ab456a94a846890a05eb96ac4e992a4b976f5fa956b57b166d5ba146953993674f8916347912654b8106143f9f7f7fe9d7b77f1e7d7be1c7973d9b776fc997367d1a756bc1871633874f1f2854b173064d1b2044913183470f0814307102450b000410378f5f3f68d5b3770e5d3b60c593358b572f489532750a552b4085123bb72fdeab52bd6b362ddaa3429d29b327ce8b123c693225ca83021c2fbf3ffeebd3bf6f3e3dfae3c39f2dbb37eecb933e6d3a35eac3831e23a70f9e2a50b963260d9a22409921a3078e0a10386122058a02001827af1fbe6ad1bb672e1dba62c19b25ab17ae4a913a652a15aa42811a2bd7ee5dad5ea55b56ec59a54e8519d3e64d8d1e245952e449850e041fdffe7deddfa75f5efc79e5cf871ddbf66dcd9f265d5af469c58f0613c7ce1d2c5ca15346cc19244c8111c3c60d0c1c205142c409040c0017cfde3d6cdda3574edc3964cd8315cbd62d4c9d22554ad429448d021bf7aedcaf5aad4b76acd8a74a8d09f3a6cc8f1a2c4972a4c8870a0c0fffbefcefdbaf4f7ebcf8e7cb8f0dfbb6eccf9b2e4d7ab4e8c78b0e03e78e9c2e58a943668c9826488901e3868c0e18284162848806080807ef9ebc6ed9ab476e9cb866c98b05eb96ac4e992a456a94a846890a0c18b0e3c99b2e7d1ab4ebd9bb6efe1cb8f3e9dbaf7f1ebcfbf9fbeff810a0c3891a2c7912a4cb993a6cfa14a8d3a95aad7b16acdbb97aedf40890a348992a750a94ab58b96af60c98b368d9ab770e9cbb78f9ebf00080830818287102848b183868f20488932858a973068c9b3878e9fc38f062cb9f266d3af46adbbf66ee3cf872ebdfa76f3efc7afbffe7e830e0428b1e246932e44a9b3e64ea34e852ab5ea56b36ec5abb7ee5e428d0224a9d22652ad42a5abd62e62cd8326adda3672edc3a7afde3e020c0020a1c206122c40a1a3c60e224c8122a5ca16326cc1a3a7ce1ec5831e1cd933e5d5a35e9ddb37ede5c39f1edd3bf5f5e3df9fdf3ffd85021c18d123c595225c99d327cda5429d1ad52bd5b562dd9bd72fdd44811a14c913a554a15a95cb17ad64c19b16cd1bb574e1db97cf1fbd04001810c1038514205891c3078d24409912c50b953460d993c70f9dc787160cf97364d7a7568dfb776ce7c7970efd7b74f7e7d78fff7f7c87061408f1634497265489f3674ca746950af56b54b766d58bf76f5c46851204e9532456a55285eb572c66c59306ed5b3476e5d387ef5f3c06041000e1430416245081e3470c26449102e54b143664d183e74f1cc99b2e7c18b0e3d9bb6efd1ab4ebe9dbaf7e1cb8f3f9fbefff1ebcfb891a2c7810a0c3993a6cf912a4cba95aad7a14a8d3b97aedfb16acdb48992a740890a358b96af50a94ab68d9ab760c98b378f9ebf70e9cbb08182870008083183868f102848b2858a9720488933878e9f3068c9bcb9f266c38f062dbbf66ed3af46aebdfa76e3cf872fbffe7ef3efc7a8b1e246830e0429b3e64e932e44aab5ea56a34e852bb7ee5eb36ec5a4a9d226428d0225abd62e52ad42a6adda3662cd8327afde3e72edc3a0a1c206020c0021a3c60e122c40a2a5ca16224c8123a7ce1e326cc1acd933e5c5831e1ddb37edd5a35e9edd3bf5e5c39f1fdf3ffdf5e3df98d123c585021c19d327cd95225c9ad52bd5a5429d1bd72fddb562dd94c913a544811a15cb17ad54a15a96cd1bb564c19b17cf1fbd74e1db90c1038504001811c3078d14205892c50b9524409913c70f9d3460d99cf97364c787160dfb776cd7a7568efd7b74e7c7970fff7f7cf7e7d788f1634487061409f3674c9726548af56b54a746950bf76f5cb766d584e9532446851205eb572c56a55286ed5b3466c59307ef5f3c76e5d380e1430406041001e3470c16245082e54b1426449103e74f1c3664d18d1ab4ebd9bb6efc18b0e3c99b2e7f1ebcfbf9fbeffe1cb8f3e9dbaf7912a4cb993a6cf810a0c3891a2c7b16acdbb97aedfa14a8d3a95aad750a94ab58b96af40890a348992a770e9cbb78f9ebf60c98b368d9ab7102848b183868f000808308182873068c9b3878e9f20488932858a97d3af46adbbf66ec38f062cb9f266f3efc7afbffe7ee3cf872ebdfa76932e44a9b3e64e830e0428b1e246b36ec5abb7ee5ea34e852ab5ea5652ad42a5abd62e428d0224a9d22672edc3a7afde3e62cd8326adda36122c40a1a3c60e020c0020a1c206326cc1a3a7ce1e224c8122a5ca16d5a35e9ddb37edc5831e1cd933e5f5e3df9fdf3ffde5c39f1edd3bf595225c99d327cd85021c18d123c5b562dd9bd72fdda5429d1ad52bd554a15a95cb17ad44811a14c913a574e1db97cf1fbd64c19b16cd1bb514205891c3078d04001810c103853460d993c70f9d24409912c50b95d7a7568dfb776cc787160cf97364f7e7d78fff7f7ce7c7970efd7b7497265489f3674c87061408f16344b766d58bf76f5ca746950af56b5456a55285eb572c46851204e9532476e5d387ef5f3c66c59306ed5b3416245081e3470c06041000e143043664d183e74f1c26449102e54b14d9bb6efd1ab4ebc99b2e7c18b0e3f9fbefff1ebcfbe9dbaf7e1cb8f3993a6cf912a4cb891a2c7810a0c3b97aedfb16acdba95aad7a14a8d358b96af50a94ab48992a740890a378f9ebf70e9cbb68d9ab760c98b3183868f102848b081828700080833878e9f3068c9b2858a972048893dbbf66ed3af46acb9f266c38f062fbffe7ef3efc7aebdfa76e3cf8729b3e64e932e44a8b1e246830e042bb7ee5eb36ec5aab5ea56a34e8525abd62e52ad42a4a9d226428d0227afde3e72edc3a6adda3662cd8321a3c60e122c40a0a1c206020c0023a7ce1e326cc1a2a5ca16224c812ddb37edd5a35e9cd933e5c5831e1fdf3ffdf5e3df9edd3bf5e5c39f19d327cd95225c98d123c585021c1bd72fddb562dd9ad52bd5a5429d15cb17ad54a15a94c913a544811a17cf1fbd74e1db96cd1bb564c19b11c3078d14205890c1038504001813c70f9d3460d992c50b952440991dfb776cd7a7568cf97364c787160fff7f7cf7e7d78efd7b74e7c79709f3674c97265488f163448706140bf76f5cb766d58af56b54a7469505eb572c56a55284e9532446851207ef5f3c76e5d386ed5b3466c59301e3470c16245080e1430406041003e74f1c3664d182e54b142644910e1c7973e9d7b77f1e7d7bf9f7f7fc187163c997367d1a756bd9b776fa146953a956b57b166d5bb976f5f81061438916347912654b993674f60c593368d5b3770e5d3b78f5f3f4085123489532750a552b58b572f20449132854b173064d1b3874f1f00041030814307102450b183470fe3c39f2ebd3bf6f3e3dfafbf3ffec3831e2cb933e6d3a35eadbb37eea3429d2ab52bd6b362ddabb72fde83021c28b123c693225ca9b327ce62c19b26ad1bb672e1dba7af1fbe42811a24a913a652a15aa5ab17ae22409922a50b963260d9a3a70f9e02001820a10386122058a1a3078ee5cf871eddfa75f5efc79fdffe7dc58f061cd9f265d5af469ddbf66da54e851ad5ea55b56ec59bd7ee5d850e0418d1e245952e4499d3e64d64cd8316cdda3574edc397cfde3d448d0214c9d22554ad4295cbd62d244c8112c5ca15346cc193c7ce1d040c0010c1c205142c4091c3c60de7cb8f0efdbaf4f7ebcf8fffbefcc78b0e0cf9b2e4d7ab4e8dfbb6eca74a8d0af5aad4b76acd8bf7aedc870a0c08f1a2c4972a4c89f3a6cc66c98b06ed9ab476e9cb87ef9ebc46890a04e992a456a94a85eb96ac26488902e58a943668c983e78e9c06080800e1828416284881e3868ce9d7b77e1c7973f9f7f7ff1e7d7bc997367c187163d9b776fd1a756ba956b57a146953b976f5fb166d5b89163478106143993674f912654b68d5b3760c593378f5f3f70e5d3b4895327408512358b572f50a552b2854b1720449133874f1f3064d1b08143070004103183470f102450bebd3bf6e3c39f2fbf3ffef3e3dfacb933e6c3831e2dbb37eed3a35eaab52bd6a3429d2bb72fdeb362dda8b123c683021c29b327ce93225ca6ad1bb662c19b27af1fbe72e1dba4a913a642811a25ab17ae52a15aa2a50b9622409923a70f9e3260d9a0a1038602001821a3078e122058aeddfa75e5cf871fdffe7df5efc79cd9f265c58f061ddbf66dd5af469ad5ea55a54e851bd7ee5db56ec598d1e245850e0419d3e64d952e4496cdda3564cd8317cfde3d74edc394c9d225448d0215cbd62d54ad4292c5ca15244c8113c7ce1d346cc190c1c205040c0011c3c60d142c409efdbaf4e7cb8f0fffbefcf7ebcf8cf9b2e4c78b0e0dfbb6ecd7ab4e8af5aad4a74a8d0bf7aedcb76acd88f1a2c4870a0c09f3a6cc972a4c86ed9ab466c98b07ef9ebc76e9cb84e992a446890a05eb96ac56a94a82e58a9426488903e78e9c3668c980e1828406080801e3868c1628488f1e7d7bf9f7f7fe1c7973e9d7b77d1a756bd9b776fc187163c997367b166d5bb976f5fa146953a956b57912654b993674f8106143891634770e5d3b78f5f3f60c593368d5b3750a552b58b572f408512348953273064d1b3874f1f20449132854b17102450b183470f00041030814307f3e3dfafbf3ffee3c39f2ebd3bf6d3a35eadbb37eec3831e2cb933e6b362ddabb72fdea3429d2ab52bd693225ca9b327ce83021c28b123c672e1dba7af1fbe62c19b26ad1bb652a15aa5ab17ae42811a24a913a63260d9a3a70f9e22409922a50b96122058a1a3078e02001820a10386f5efc79fdffe7de5cf871eddfa75d5af469ddbf66dc58f061cd9f265b56ec59bd7ee5da54e851ad5ea55952e4499d3e64d850e0418d1e24574edc397cfde3d64cd8316cdda3554ad4295cbd62d448d0214c9d225346cc193c7ce1d244c8112c5ca15142c4091c3c60d040c0010c1c205f7ebcf8fffbefce7cb8f0efdbaf4d7ab4e8dfbb6ecc78b0e0cf9b2e4b76acd8bf7aedca74a8d0af5aad4972a4c89f3a6cc870a0c08f1a2c476e9cb87ef9ebc66c98b06ed9ab456a94a85eb96ac46890a04e992a43668c983e78e9c26488902e58a9416284881e3868c06080800e18284f9f7f7ff1e7d7be9d7b77e1c7973d9b776fd1a756bc997367c187163b976f5fb166d5ba956b57a146953993674f912654b8916347810614378f5f3f70e5d3b68d5b3760c593358b572f50a552b489532740851233874f1f3064d1b2854b172044913183470f102450b08143070004103fbf3ffef3e3dfaebd3bf6e3c39f2dbb37eed3a35eacb933e6c3831e2bb72fdeb362ddaab52bd6a3429d29b327ce93225ca8b123c683021c27af1fbe72e1dba6ad1bb662c19b25ab17ae52a15aa4a913a642811a23a70f9e3260d9a2a50b9622409921a3078e122058a0a103860200182fdffe7df5efc79eddfa75e5cf871ddbf66dd5af469cd9f265c58f061bd7ee5db56ec59ad5ea55a54e8519d3e64d952e4498d1e245850e0417cfde3d74edc396cdda3564cd8315cbd62d54ad4294c9d225448d0213c7ce1d346cc192c5ca15244c8111c3c60d142c4090c1c205040c001fffbefcf7ebcf8efdbaf4e7cb8f0dfbb6ecd7ab4e8cf9b2e4c78b0e0bf7aedcb76acd8af5aad4a74a8d09f3a6cc972a4c88f1a2c4870a0c07ef9ebc76e9cb86ed9ab466c98b05eb96ac56a94a84e992a446890a03e78e9c3668c982e58a9426488901e3868c16284880e182840608080

end R18
end B905.LatticeL
end

/-! ## from `B905L_R18_Enc` -/
section
/-!
# Round 18 (part 5): the encoding of `P2 = D ⋊ Q`

An element of the Sylow 2-subgroup `P2` of the frame stabiliser is encoded by a natural number
`e = m + 256 q < 32768` standing for the code `codeOf e = cmul (dcode m) (qlc q)`.  The product
`mulE` is computed from the tables of `B905L_R18_EncData`, and `codeOf_mulE` shows that it is
the product of codes.  All table facts are checked by `decide +kernel`.
-/

namespace B905.LatticeL
namespace R18

/-! ### A loop combinator for kernel checks -/

/-- `allBelow n f` checks `f i` for all `i < n` (kernel-friendly recursion). -/
def allBelow (n : ℕ) (f : ℕ → Bool) : Bool := Nat.rec true (fun i ih => f i && ih) n

lemma allBelow_spec {n : ℕ} {f : ℕ → Bool} (h : allBelow n f = true) : ∀ i, i < n → f i = true := by
  induction n with
  | zero => intro i hi; omega
  | succ n ih =>
    intro i hi
    have h' : (f n && allBelow n f) = true := h
    rw [Bool.and_eq_true] at h'
    rcases Nat.lt_succ_iff_lt_or_eq.1 hi with hi | hi
    · exact ih h'.2 i hi
    · rw [hi]; exact h'.1

/-! ### Table lookups -/

def qlc (q : ℕ) : ℕ := Nat.land (Nat.shiftRight QLt (Nat.mul 32 q)) 4294967295

def pb (q m : ℕ) : ℕ := Nat.land (Nat.shiftRight PBt (Nat.mul 8 (Nat.add (Nat.mul 256 q) m))) 255

def qm (a b : ℕ) : ℕ := Nat.land (Nat.shiftRight QMt (Nat.mul 7 (Nat.add (Nat.mul 128 a) b))) 127

lemma pb_lt (q m : ℕ) : pb q m < 256 := by
  unfold pb; rw [land_eq']; exact lt_of_le_of_lt Nat.and_le_right (by norm_num)

lemma qm_lt (a b : ℕ) : qm a b < 128 := by
  unfold qm; rw [land_eq']; exact lt_of_le_of_lt Nat.and_le_right (by norm_num)

/-- The product of encoded elements. -/
def mulE (a b : ℕ) : ℕ :=
  Nat.add (Nat.xor (Nat.land a 255) (pb (Nat.shiftRight a 8) (Nat.land b 255)))
    (Nat.mul 256 (qm (Nat.shiftRight a 8) (Nat.shiftRight b 8)))

/-- The code of an encoded element. -/
def codeOf (e : ℕ) : ℕ := cmul (dcode (e % 256)) (qlc (e / 256))

/-- Fast diagonal code. -/
def dcodeF (m : ℕ) : ℕ :=
  Nat.add (Nat.add (Nat.add (Nat.mul 8 (Nat.land m 1))
      (Nat.shiftLeft (Nat.add 1 (Nat.mul 8 (Nat.land (Nat.shiftRight m 1) 1))) 4))
      (Nat.add (Nat.shiftLeft (Nat.add 2 (Nat.mul 8 (Nat.land (Nat.shiftRight m 2) 1))) 8)
        (Nat.shiftLeft (Nat.add 3 (Nat.mul 8 (Nat.land (Nat.shiftRight m 3) 1))) 12)))
    (Nat.add (Nat.add (Nat.shiftLeft (Nat.add 4 (Nat.mul 8 (Nat.land (Nat.shiftRight m 4) 1))) 16)
        (Nat.shiftLeft (Nat.add 5 (Nat.mul 8 (Nat.land (Nat.shiftRight m 5) 1))) 20))
      (Nat.add (Nat.shiftLeft (Nat.add 6 (Nat.mul 8 (Nat.land (Nat.shiftRight m 6) 1))) 24)
        (Nat.shiftLeft (Nat.add 7 (Nat.mul 8 (Nat.land (Nat.shiftRight m 7) 1))) 28)))

lemma bit_eq (m j : ℕ) : Nat.land (Nat.shiftRight m j) 1 = m / 2 ^ j % 2 := by
  rw [land_eq', shiftRight_eq', Nat.shiftRight_eq_div_pow]
  exact Nat.and_one_is_mod _

lemma dcodeF_eq (m : ℕ) : dcodeF m = dcode m := by
  unfold dcodeF dcode enc8
  simp only [bit_eq, shiftLeft_eq', Nat.shiftLeft_eq, Nat.add_eq, Nat.mul_eq]
  have : Nat.land m 1 = m % 2 := by rw [land_eq']; exact Nat.and_one_is_mod _
  rw [this]
  norm_num
  ring

/-! ### Table facts -/

lemma qlc_zero : qlc 0 = cid := by decide +kernel

/-- Every table entry is a permutation code (no signs, injective). -/
def permOK (c : ℕ) : Bool :=
  Nat.blt c (16 ^ 8) &&
  (allBelow 8 fun j => Nat.beq (sgn c j) 0) &&
  (allBelow 8 fun i => allBelow 8 fun j => Nat.beq i j || !Nat.beq (sig c i) (sig c j))

lemma qlc_permOK : allBelow 128 (fun q => permOK (qlc q)) = true := by decide +kernel

lemma qm_ok : allBelow 128 (fun a => allBelow 128 fun b =>
    Nat.beq (qlc (qm a b)) (cmulF (qlc a) (qlc b))) = true := by decide +kernel

lemma pb_ok : allBelow 128 (fun q => allBelow 256 fun m =>
    Nat.beq (cmulF (qlc q) (dcodeF m)) (cmulF (dcodeF (pb q m)) (qlc q))) = true := by
  decide +kernel

lemma qlc_inj_ok : allBelow 128 (fun a => allBelow 128 fun b =>
    Nat.beq a b || !Nat.beq (qlc a) (qlc b)) = true := by decide +kernel

/-! ### Consequences of the table facts -/

lemma beq_true {a b : ℕ} (h : Nat.beq a b = true) : a = b := Nat.eq_of_beq_eq_true h

lemma qlc_mul (a b : ℕ) (ha : a < 128) (hb : b < 128) :
    qlc (qm a b) = cmul (qlc a) (qlc b) := by
  have := allBelow_spec (allBelow_spec qm_ok a ha) b hb
  rw [← cmulF_eq]; exact beq_true this

lemma dcode_lt (m : ℕ) : dcode m < 16 ^ 8 := enc8_lt' _ (dcode_field_lt m)

lemma qlc_dcode (q m : ℕ) (hq : q < 128) (hm : m < 256) :
    cmul (qlc q) (dcode m) = cmul (dcode (pb q m)) (qlc q) := by
  have := allBelow_spec (allBelow_spec pb_ok q hq) m hm
  rw [← cmulF_eq, ← cmulF_eq, ← dcodeF_eq, ← dcodeF_eq]; exact beq_true this

lemma qlc_inj {a b : ℕ} (ha : a < 128) (hb : b < 128) (h : qlc a = qlc b) : a = b := by
  have := allBelow_spec (allBelow_spec qlc_inj_ok a ha) b hb
  rw [Bool.or_eq_true] at this
  rcases this with h1 | h1
  · exact beq_true h1
  · rw [h, Bool.not_eq_true'] at h1
    have : Nat.beq (qlc b) (qlc b) = true := Nat.beq_refl _
    rw [this] at h1; exact absurd h1 (by decide)

lemma xor_bit (x y j : ℕ) : (x ^^^ y) / 2 ^ j % 2 = (x / 2 ^ j % 2 + y / 2 ^ j % 2) % 2 := by
  have h := Nat.testBit_xor x y j
  simp only [Nat.testBit_eq_decide_div_mod_eq] at h
  have h1 := Nat.mod_two_eq_zero_or_one (x / 2 ^ j)
  have h2 := Nat.mod_two_eq_zero_or_one (y / 2 ^ j)
  have h3 := Nat.mod_two_eq_zero_or_one ((x ^^^ y) / 2 ^ j)
  rcases h1 with h1 | h1 <;> rcases h2 with h2 | h2 <;> rcases h3 with h3 | h3 <;> simp_all

lemma dcode_xor (x y : ℕ) : dcode (x ^^^ y) = cmul (dcode x) (dcode y) := by
  apply code_ext (dcode_lt _) (cmul_lt _ _)
  intro j hj
  rw [fld_cmul _ _ j hj, sig_dcode _ _ hj, sig_dcode _ _ hj, sgn_dcode _ _ hj, sgn_dcode _ _ hj,
    dcode, fld_enc8' _ (dcode_field_lt _) j hj, xor_bit]

lemma mulE_mod (a b : ℕ) : mulE a b % 256 = (a % 256) ^^^ pb (a / 256) (b % 256) := by
  have hx : (a % 256) ^^^ pb (a / 256) (b % 256) < 256 :=
    Nat.xor_lt_two_pow (n := 8) (Nat.mod_lt _ (by norm_num)) (pb_lt _ _)
  have e1 : Nat.land a 255 = a % 256 := by
    rw [land_eq']; exact Nat.and_two_pow_sub_one_eq_mod a 8
  have e2 : Nat.shiftRight a 8 = a / 256 := by rw [shiftRight_eq', Nat.shiftRight_eq_div_pow]
  have e3 : Nat.land b 255 = b % 256 := by
    rw [land_eq']; exact Nat.and_two_pow_sub_one_eq_mod b 8
  unfold mulE
  rw [e1, e2, e3, xor_eq']
  simp only [Nat.add_eq, Nat.mul_eq]
  omega

lemma mulE_div (a b : ℕ) : mulE a b / 256 = qm (a / 256) (b / 256) := by
  have hx : (a % 256) ^^^ pb (a / 256) (b % 256) < 256 :=
    Nat.xor_lt_two_pow (n := 8) (Nat.mod_lt _ (by norm_num)) (pb_lt _ _)
  have e1 : Nat.land a 255 = a % 256 := by
    rw [land_eq']; exact Nat.and_two_pow_sub_one_eq_mod a 8
  have e2 : ∀ x, Nat.shiftRight x 8 = x / 256 := by
    intro x; rw [shiftRight_eq', Nat.shiftRight_eq_div_pow]
  have e3 : Nat.land b 255 = b % 256 := by
    rw [land_eq']; exact Nat.and_two_pow_sub_one_eq_mod b 8
  unfold mulE
  rw [e1, e2, e2, e3, xor_eq']
  simp only [Nat.add_eq, Nat.mul_eq]
  omega

lemma mulE_lt (a b : ℕ) : mulE a b < 32768 := by
  have h1 := Nat.mod_lt (mulE a b) (by norm_num : 256 > 0)
  have h2 := mulE_div a b
  have h3 := qm_lt (a / 256) (b / 256)
  omega

lemma codeOf_lt (e : ℕ) : codeOf e < 16 ^ 8 := cmul_lt _ _

/-- **The encoded product is the product of codes.** -/
theorem codeOf_mulE (a b : ℕ) (ha : a < 32768) (hb : b < 32768) :
    codeOf (mulE a b) = cmul (codeOf a) (codeOf b) := by
  have qa : a / 256 < 128 := by omega
  have qb : b / 256 < 128 := by omega
  unfold codeOf
  rw [mulE_mod, mulE_div, dcode_xor, qlc_mul _ _ qa qb]
  rw [cmul_assoc, ← cmul_assoc (dcode (pb (a / 256) (b % 256))),
    ← qlc_dcode _ _ qa (Nat.mod_lt _ (by norm_num))]
  simp only [cmul_assoc]

lemma qlc_lt (q : ℕ) (hq : q < 128) : qlc q < 16 ^ 8 := by
  have h := allBelow_spec qlc_permOK q hq
  unfold permOK at h
  simp only [Bool.and_eq_true] at h
  exact Nat.blt_eq.mp h.1.1

lemma qlc_sgn (q : ℕ) (hq : q < 128) (j : ℕ) (hj : j < 8) : sgn (qlc q) j = 0 := by
  have h := allBelow_spec qlc_permOK q hq
  unfold permOK at h
  simp only [Bool.and_eq_true] at h
  exact beq_true (allBelow_spec h.1.2 j hj)

lemma qlc_sig_inj (q : ℕ) (hq : q < 128) (i j : ℕ) (hi : i < 8) (hj : j < 8)
    (h : sig (qlc q) i = sig (qlc q) j) : i = j := by
  have h0 := allBelow_spec qlc_permOK q hq
  unfold permOK at h0
  simp only [Bool.and_eq_true] at h0
  have := allBelow_spec (allBelow_spec h0.2 i hi) j hj
  rw [Bool.or_eq_true] at this
  rcases this with h1 | h1
  · exact beq_true h1
  · rw [h, Bool.not_eq_true'] at h1
    have : Nat.beq (sig (qlc q) j) (sig (qlc q) j) = true := Nat.beq_refl _
    rw [this] at h1; exact absurd h1 (by decide)

lemma sig_codeOf (e j : ℕ) (hj : j < 8) : sig (codeOf e) j = sig (qlc (e / 256)) j := by
  unfold codeOf; rw [sig_cmul _ _ _ hj, sig_dcode _ _ (sig_lt _ _)]

lemma sgn_codeOf (e j : ℕ) (he : e < 32768) (hj : j < 8) :
    sgn (codeOf e) j = e % 256 / 2 ^ (sig (qlc (e / 256)) j) % 2 := by
  unfold codeOf
  rw [sgn_cmul _ _ _ hj, sgn_dcode _ _ (sig_lt _ _), qlc_sgn _ (by omega) j hj]
  simp only [add_zero]
  exact Nat.mod_mod _ _

/-- Encodings are determined by their codes. -/
theorem codeOf_inj {a b : ℕ} (ha : a < 32768) (hb : b < 32768) (h : codeOf a = codeOf b) :
    a = b := by
  have qa : a / 256 < 128 := by omega
  have qb : b / 256 < 128 := by omega
  have hq : a / 256 = b / 256 := by
    apply qlc_inj qa qb
    apply code_ext (qlc_lt _ qa) (qlc_lt _ qb)
    intro j hj
    rw [fld_eq, fld_eq, qlc_sgn _ qa j hj, qlc_sgn _ qb j hj, ← sig_codeOf a j hj,
      ← sig_codeOf b j hj, h]
  -- the masks agree at every bit `σ j`, and `σ` is onto `{0..7}`
  have hm : a % 256 = b % 256 := by
    have hbits : ∀ j, j < 8 → a % 256 / 2 ^ (sig (qlc (a / 256)) j) % 2 =
        b % 256 / 2 ^ (sig (qlc (a / 256)) j) % 2 := by
      intro j hj
      rw [← sgn_codeOf a j ha hj, hq, ← sgn_codeOf b j hb hj, h]
    have honto : ∀ k, k < 8 → ∃ j, j < 8 ∧ sig (qlc (a / 256)) j = k := by
      have hinj : Function.Injective (fun j : Fin 8 => (⟨sig (qlc (a / 256)) j, sig_lt _ _⟩ : Fin 8)) :=
        fun i j hij => Fin.ext (qlc_sig_inj _ qa i j i.2 j.2 (congrArg Fin.val hij))
      intro k hk
      obtain ⟨j, hj⟩ := (Finite.injective_iff_surjective.1 hinj) ⟨k, hk⟩
      exact ⟨j, j.2, congrArg Fin.val hj⟩
    apply Nat.eq_of_testBit_eq
    intro k
    by_cases hk : k < 8
    · obtain ⟨j, hj, hjk⟩ := honto k hk
      have := hbits j hj
      rw [hjk] at this
      simp only [Nat.testBit_eq_decide_div_mod_eq, this]
    · have h1 : a % 256 < 2 ^ k := lt_of_lt_of_le (Nat.mod_lt _ (by norm_num))
        (by calc (256 : ℕ) = 2 ^ 8 := by norm_num
              _ ≤ 2 ^ k := Nat.pow_le_pow_right (by norm_num) (by omega))
      have h2 : b % 256 < 2 ^ k := lt_of_lt_of_le (Nat.mod_lt _ (by norm_num))
        (by calc (256 : ℕ) = 2 ^ 8 := by norm_num
              _ ≤ 2 ^ k := Nat.pow_le_pow_right (by norm_num) (by omega))
      rw [Nat.testBit_eq_false_of_lt h1, Nat.testBit_eq_false_of_lt h2]
  omega

end R18
end B905.LatticeL
end

/-! ## from `B905L_R18_Par` -/
section
/-!
# Round 18 (part 6): parity of sign masks and validity of encoded codes
-/

namespace B905.LatticeL
namespace R18

/-- Parity of the low eight bits. -/
def par8 (m : ℕ) : ℕ :=
  (m % 2 + m / 2 % 2 + m / 4 % 2 + m / 8 % 2 + m / 16 % 2 + m / 32 % 2 + m / 64 % 2 +
    m / 128 % 2) % 2

/-- Fast version of `codeOf`. -/
def codeOfF (e : ℕ) : ℕ := cmulF (dcodeF (e % 256)) (qlc (e / 256))

lemma codeOfF_eq (e : ℕ) : codeOfF e = codeOf e := by
  unfold codeOfF codeOf; rw [cmulF_eq, dcodeF_eq]

lemma sgnSum_codeOf_ok :
    allBelow 32768 (fun e => Nat.beq (sgnSum (codeOfF e) % 2) (par8 (e % 256))) = true := by
  decide +kernel

lemma sgnSum_codeOf (e : ℕ) (he : e < 32768) : sgnSum (codeOf e) % 2 = par8 (e % 256) := by
  have := allBelow_spec sgnSum_codeOf_ok e he
  rw [codeOfF_eq] at this
  exact beq_true this

lemma validC_codeOf {e : ℕ} (he : e < 32768) (hp : par8 (e % 256) = 0) : ValidC (codeOf e) := by
  refine ⟨codeOf_lt e, ?_, by rw [sgnSum_codeOf e he, hp]⟩
  intro i j h
  rw [sig_codeOf e i i.2, sig_codeOf e j j.2] at h
  exact Fin.ext (qlc_sig_inj _ (by omega) i j i.2 j.2 h)

/-! ### Parity is a homomorphism -/

lemma par_pb_ok : allBelow 128 (fun q => allBelow 256 fun m => Nat.beq (par8 (pb q m)) (par8 m)) =
    true := by decide +kernel

lemma par_xor_ok : allBelow 256 (fun x => allBelow 256 fun y =>
    Nat.beq (par8 (Nat.xor x y)) ((par8 x + par8 y) % 2)) = true := by decide +kernel

lemma par_mulE (a b : ℕ) (ha : a < 32768) :
    par8 (mulE a b % 256) = (par8 (a % 256) + par8 (b % 256)) % 2 := by
  rw [mulE_mod]
  have hq : a / 256 < 128 := by omega
  have hx := beq_true (allBelow_spec (allBelow_spec par_xor_ok _ (Nat.mod_lt a (by norm_num)))
    _ (pb_lt (a / 256) (b % 256)))
  rw [xor_eq'] at hx
  rw [hx, beq_true (allBelow_spec (allBelow_spec par_pb_ok _ hq) _ (Nat.mod_lt b (by norm_num)))]

end R18
end B905.LatticeL
end

/-! ## from `B905L_R18_Conf` -/
section
/-!
# Round 18 (part 7): configurations — frame actions with encoded images

A `Conf r` is a lifted action of rank `r` on `E8` whose matrices are all represented by codes
of the form `codeOf e` (`e < 32768`, an element of the Sylow subgroup `P2`).  The map `a ↦ E a`
is a homomorphism into `(ℕ, mulE)`; conjugating by an element of `P2` with an even number of
sign changes transports a configuration to another one with the same image size and the same
number of fixed vectors mod 2.
-/

open Matrix

namespace B905.LatticeL
namespace R18

open R13 R15 R17

/-! ### Basic facts on codes -/

lemma repC_smat {N : Matrix (Fin 8) (Fin 8) ℤ} {c : ℕ} (h : RepC N c) : N = Smat c := by
  ext i j
  have e := congrFun (congrFun (mul_dcL_dc N) i) j
  rw [h] at e
  simp only [Matrix.smul_apply, smul_eq_mul] at e
  unfold Smat
  rw [e]; omega

lemma dcode_zero : dcode 0 = cid := by decide +kernel

lemma codeOf_zero : codeOf 0 = cid := by
  unfold codeOf
  rw [show (0 : ℕ) % 256 = 0 from rfl, show (0 : ℕ) / 256 = 0 from rfl, dcode_zero, qlc_zero,
    cid_cmul _ cid_lt]

/-! ### Configurations -/

/-- A lifted action on `E8` whose matrices have codes in the encoded Sylow subgroup. -/
structure Conf (r : ℕ) where
  L : LiftedAction E8Data.G r
  E : (Fin r → ZMod 2) → ℕ
  E_lt : ∀ a, E a < 32768
  rep : ∀ a, RepC (L.S a) (codeOf (E a))

namespace Conf

variable {r : ℕ} (C : Conf r)

lemma S_eq (a : Fin r → ZMod 2) : C.L.S a = Smat (codeOf (C.E a)) := repC_smat (C.rep a)

lemma E_eq_of_S {a b : Fin r → ZMod 2} (h : C.L.S a = C.L.S b) : C.E a = C.E b := by
  have h1 := C.rep a
  rw [h] at h1
  exact codeOf_inj (C.E_lt a) (C.E_lt b) (repC_code_unique (codeOf_lt _) (codeOf_lt _) h1 (C.rep b))

lemma S_eq_of_E {a b : Fin r → ZMod 2} (h : C.E a = C.E b) : C.L.S a = C.L.S b := by
  rw [C.S_eq a, C.S_eq b, h]

lemma E_add (a b : Fin r → ZMod 2) : C.E (a + b) = mulE (C.E a) (C.E b) := by
  have h1 : RepC (C.L.S (a + b)) (codeOf (mulE (C.E a) (C.E b))) := by
    rw [C.L.S_add, codeOf_mulE _ _ (C.E_lt a) (C.E_lt b)]
    exact repC_mul (C.rep a) (C.rep b)
  exact codeOf_inj (C.E_lt _) (mulE_lt _ _)
    (repC_code_unique (codeOf_lt _) (codeOf_lt _) (C.rep _) h1)

lemma E_zero : C.E 0 = 0 := by
  have h1 : RepC (C.L.S 0) (codeOf 0) := by rw [C.L.S_zero, codeOf_zero]; exact repC_one
  exact codeOf_inj (C.E_lt _) (by norm_num)
    (repC_code_unique (codeOf_lt _) (codeOf_lt _) (C.rep _) h1)

lemma E_sq (a : Fin r → ZMod 2) : mulE (C.E a) (C.E a) = 0 := by
  rw [← C.E_add, R17.fun_add_self, C.E_zero]

lemma E_comm (a b : Fin r → ZMod 2) : mulE (C.E a) (C.E b) = mulE (C.E b) (C.E a) := by
  rw [← C.E_add, ← C.E_add, add_comm]

lemma E_par (a : Fin r → ZMod 2) : par8 (C.E a % 256) = 0 := by
  rw [← sgnSum_codeOf _ (C.E_lt a)]
  exact sgn_sum_even (C.rep a)

/-- The image, as a finite set of encodings. -/
def img : Finset ℕ := Finset.univ.image C.E

lemma mem_img {e : ℕ} : e ∈ C.img ↔ ∃ a, C.E a = e := by simp [img]

lemma card_range : Nat.card (Set.range C.L.S) = C.img.card := by
  have h : Set.range C.L.S = (fun e => Smat (codeOf e)) '' (C.img : Set ℕ) := by
    ext X
    simp only [Set.mem_range, Set.mem_image, Finset.mem_coe, mem_img]
    constructor
    · rintro ⟨a, rfl⟩; exact ⟨C.E a, ⟨a, rfl⟩, (C.S_eq a).symm⟩
    · rintro ⟨e, ⟨a, rfl⟩, rfl⟩; exact ⟨a, C.S_eq a⟩
  rw [h, Nat.card_image_of_injOn, Nat.card_eq_fintype_card]
  · simp only [Finset.coe_sort_coe, Fintype.card_coe]
  · intro x hx y hy hxy
    obtain ⟨a, rfl⟩ := C.mem_img.1 hx
    obtain ⟨b, rfl⟩ := C.mem_img.1 hy
    have : C.L.S a = C.L.S b := by rw [C.S_eq a, C.S_eq b]; exact hxy
    exact C.E_eq_of_S this

end Conf

/-! ### Transport invariance of the image size and of the fixed vectors -/

section TransInv

variable {c : ℕ} {Γ Γ' : GramData c}

lemma card_range_trans (E : IntEquiv Γ.G Γ'.G) (L : LiftedAction Γ.G r) :
    Nat.card (Set.range (transAction E L).S) = Nat.card (Set.range L.S) := by
  have h : Set.range (transAction E L).S = (fun X => E.Q * X * E.P) '' Set.range L.S := by
    ext X
    simp only [Set.mem_range, Set.mem_image]
    constructor
    · rintro ⟨a, rfl⟩; exact ⟨L.S a, ⟨a, rfl⟩, rfl⟩
    · rintro ⟨Y, ⟨a, rfl⟩, rfl⟩; exact ⟨a, rfl⟩
  rw [h, Nat.card_image_of_injective]
  intro X Y hXY
  have e : E.P * (E.Q * X * E.P) * E.Q = E.P * (E.Q * Y * E.P) * E.Q := by
    simp only at hXY; rw [hXY]
  have k : ∀ Z : Matrix (Fin c) (Fin c) ℤ, E.P * (E.Q * Z * E.P) * E.Q = Z := by
    intro Z
    calc E.P * (E.Q * Z * E.P) * E.Q = (E.P * E.Q) * Z * (E.P * E.Q) := by
          simp only [Matrix.mul_assoc]
      _ = Z := by rw [E.PQ, Matrix.one_mul, Matrix.mul_one]
  rw [k, k] at e
  exact e

lemma card_rowFix_trans (E : IntEquiv Γ.G Γ'.G) (L : LiftedAction Γ.G r) :
    Nat.card (rowFix (transAction E L)) = Nat.card (rowFix L) := by
  have hS : ∀ a, (transAction E L).S a = E.Q * L.S a * E.P := fun a => rfl
  have hPQ : redZ2 E.P * redZ2 E.Q = 1 := by
    rw [← redZ2_mul, E.PQ]; ext i j; by_cases h : i = j <;> simp [redZ2, Matrix.one_apply, h]
  have hQP : redZ2 E.Q * redZ2 E.P = 1 := by
    rw [← redZ2_mul, E.QP]; ext i j; by_cases h : i = j <;> simp [redZ2, Matrix.one_apply, h]
  apply Nat.card_congr
  refine
    { toFun := fun v => ⟨v.1 ᵥ* redZ2 E.Q, ?_⟩
      invFun := fun w => ⟨w.1 ᵥ* redZ2 E.P, ?_⟩
      left_inv := ?_
      right_inv := ?_ }
  · rw [mem_rowFix]
    intro g
    have hv := (mem_rowFix _ _).1 v.2 g
    rw [hS, redZ2_mul, redZ2_mul] at hv
    calc v.1 ᵥ* redZ2 E.Q ᵥ* redZ2 (L.S g)
        = v.1 ᵥ* (redZ2 E.Q * redZ2 (L.S g) * redZ2 E.P) ᵥ* redZ2 E.Q := by
          simp only [Matrix.vecMul_vecMul, Matrix.mul_assoc, hPQ, Matrix.mul_one]
      _ = v.1 ᵥ* redZ2 E.Q := by rw [hv]
  · rw [mem_rowFix]
    intro g
    have hw := (mem_rowFix _ _).1 w.2 g
    rw [hS, redZ2_mul, redZ2_mul]
    calc w.1 ᵥ* redZ2 E.P ᵥ* (redZ2 E.Q * redZ2 (L.S g) * redZ2 E.P)
        = w.1 ᵥ* redZ2 (L.S g) ᵥ* redZ2 E.P := by
          simp only [Matrix.vecMul_vecMul, ← Matrix.mul_assoc, hPQ, Matrix.one_mul]
      _ = w.1 ᵥ* redZ2 E.P := by rw [hw]
  · intro v
    apply Subtype.ext
    simp only [Matrix.vecMul_vecMul, hQP, Matrix.vecMul_one]
  · intro w
    apply Subtype.ext
    simp only [Matrix.vecMul_vecMul, hPQ, Matrix.vecMul_one]

end TransInv

/-! ### Transport by conjugation -/

/-- The encoded conjugation `y ↦ pp * y * p`. -/
def kap (p pp y : ℕ) : ℕ := mulE (mulE pp y) p

/-- Data of an admissible conjugator: `p`, its inverse `pp`, and an even number of signs. -/
structure Conj where
  p : ℕ
  pp : ℕ
  p_lt : p < 32768
  pp_lt : pp < 32768
  mul1 : mulE p pp = 0
  mul2 : mulE pp p = 0
  par : par8 (p % 256) = 0

namespace Conj

variable (K : Conj)

lemma pp_par : par8 (K.pp % 256) = 0 := by
  have h := par_mulE K.p K.pp K.p_lt
  rw [K.mul1, K.par] at h
  have h1 : par8 (K.pp % 256) < 2 := Nat.mod_lt _ (by norm_num)
  have h0 : par8 (0 % 256) = 0 := rfl
  rw [h0] at h
  omega

lemma intIso_p : IntIso (codeOf K.p) := intIso_of_valid (validC_codeOf K.p_lt K.par)

lemma intIso_pp : IntIso (codeOf K.pp) := intIso_of_valid (validC_codeOf K.pp_lt K.pp_par)

/-- The integral matrix of `p`. -/
noncomputable def N : Matrix (Fin 8) (Fin 8) ℤ := K.intIso_p.choose

/-- The integral matrix of `pp`. -/
noncomputable def N' : Matrix (Fin 8) (Fin 8) ℤ := K.intIso_pp.choose

lemma N_rep : RepC K.N (codeOf K.p) := K.intIso_p.choose_spec.1

lemma N'_rep : RepC K.N' (codeOf K.pp) := K.intIso_pp.choose_spec.1

lemma N_iso : K.Nᵀ * E8 * K.N = E8 := K.intIso_p.choose_spec.2

lemma N_mul : K.N * K.N' = 1 := by
  have h := repC_mul K.N_rep K.N'_rep
  rw [← codeOf_mulE _ _ K.p_lt K.pp_lt, K.mul1, codeOf_zero] at h
  exact repC_unique h repC_one

lemma N'_mul : K.N' * K.N = 1 := by
  have h := repC_mul K.N'_rep K.N_rep
  rw [← codeOf_mulE _ _ K.pp_lt K.p_lt, K.mul2, codeOf_zero] at h
  exact repC_unique h repC_one

/-- The integral self-equivalence of `E8` given by `p`. -/
noncomputable def equiv : IntEquiv E8Data.G E8Data.G where
  P := K.N
  Q := K.N'
  PQ := K.N_mul
  QP := K.N'_mul
  gram := K.N_iso

end Conj

/-- **Transport of a configuration by an admissible conjugator.** -/
noncomputable def Conf.conj {r : ℕ} (C : Conf r) (K : Conj) : Conf r where
  L := transAction K.equiv C.L
  E a := kap K.p K.pp (C.E a)
  E_lt a := mulE_lt _ _
  rep a := by
    show RepC (K.N' * C.L.S a * K.N) _
    unfold kap
    rw [codeOf_mulE _ _ (mulE_lt _ _) K.p_lt, codeOf_mulE _ _ K.pp_lt (C.E_lt a)]
    exact repC_mul (repC_mul K.N'_rep (C.rep a)) K.N_rep

lemma Conf.conj_E {r : ℕ} (C : Conf r) (K : Conj) (a : Fin r → ZMod 2) :
    (C.conj K).E a = kap K.p K.pp (C.E a) := rfl

lemma Conf.conj_card_range {r : ℕ} (C : Conf r) (K : Conj) :
    Nat.card (Set.range (C.conj K).L.S) = Nat.card (Set.range C.L.S) :=
  card_range_trans _ _

lemma Conf.conj_card_rowFix {r : ℕ} (C : Conf r) (K : Conj) :
    Nat.card (rowFix (C.conj K).L) = Nat.card (rowFix C.L) :=
  card_rowFix_trans _ _

end R18
end B905.LatticeL
end

/-! ## from `B905L_R18_Lam` -/
section
/-!
# Round 18 (part 8): the lifting obstruction for a commuting pair

For two elements `a, b` of a lifted action, the cocycle equations for the pairs `(a, a)`,
`(b, b)` and `(a, b)`, `(b, a)` form a linear system for the phase vectors `t_a, t_b` modulo
`2^(r+1)` whose right-hand side is `2^r` times a vector of bits computed from `S_a`, `S_b`.
An integer vector `λ` that annihilates the coefficient matrix but has odd product with the bit
vector shows that no lifted action contains the pair (`pair_obstruction`).  This is the
decidable lifting condition for commuting pairs.
-/

open Matrix

namespace B905.LatticeL
namespace R18

open R17

variable {c r : ℕ} {G : Matrix (Fin c) (Fin c) ℤ}

/-- The bit `F_S(x)` as an integer `0` or `1`. -/
def fval (G S : Matrix (Fin c) (Fin c) ℤ) (x : Fin c → ℤ) : ℤ := ((Fbit G S x).val : ℤ)

/-- The bit vector of the equation for `(a, a)`. -/
def fSq (G S : Matrix (Fin c) (Fin c) ℤ) : Fin c → ℤ := fun i => fval G S (fun k => S k i)

/-- The bit vector of the commutation equation, `F_A(B e_i) − F_B(A e_i)`. -/
def fCm (G A B : Matrix (Fin c) (Fin c) ℤ) : Fin c → ℤ :=
  fun i => fval G A (fun k => B k i) - fval G B (fun k => A k i)

lemma eq_sq (L : LiftedAction G r) (a : Fin r → ZMod 2) :
    L.t a + L.t a ᵥ* (L.S a).map (Int.cast : ℤ → ZMod (2 ^ (r + 1))) +
      (2 ^ r : ZMod (2 ^ (r + 1))) • (fun i => ((fSq G (L.S a) i : ℤ) : ZMod (2 ^ (r + 1)))) =
      0 := by
  funext i
  have h := L.cocycle a a i
  rw [fun_add_self, L.t_zero, Pi.zero_apply] at h
  simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul, Pi.zero_apply, vecMul, dotProduct,
    Matrix.map_apply, fSq, fval, Int.cast_natCast]
  linear_combination -h

lemma eq_cm (L : LiftedAction G r) (a b : Fin r → ZMod 2) :
    L.t b + L.t a ᵥ* (L.S b).map (Int.cast : ℤ → ZMod (2 ^ (r + 1))) -
      (L.t a + L.t b ᵥ* (L.S a).map (Int.cast : ℤ → ZMod (2 ^ (r + 1)))) +
      (2 ^ r : ZMod (2 ^ (r + 1))) • (fun i => ((fCm G (L.S a) (L.S b) i : ℤ) :
        ZMod (2 ^ (r + 1)))) = 0 := by
  funext i
  have h1 := L.cocycle a b i
  have h2 := L.cocycle b a i
  rw [add_comm b a] at h2
  simp only [Pi.add_apply, Pi.sub_apply, Pi.smul_apply, smul_eq_mul, Pi.zero_apply, vecMul,
    dotProduct, Matrix.map_apply, fCm, fval, Int.cast_sub, Int.cast_natCast]
  linear_combination h2 - h1

lemma dot_vecMul_swap {R : Type*} [CommRing R] (v t : Fin c → R) (M : Matrix (Fin c) (Fin c) R) :
    v ⬝ᵥ (t ᵥ* M) = t ⬝ᵥ (M *ᵥ v) := by
  rw [dotProduct_mulVec, dotProduct_comm]

lemma two_pow_ne_zero_zmod (r : ℕ) : (2 ^ r : ZMod (2 ^ (r + 1))) ≠ 0 := by
  intro h
  have h' : ((2 ^ r : ℕ) : ZMod (2 ^ (r + 1))) = 0 := by rw [Nat.cast_pow]; exact_mod_cast h
  rw [ZMod.natCast_eq_zero_iff] at h'
  have := Nat.le_of_dvd (by positivity) h'
  rw [pow_succ] at this
  have : 0 < 2 ^ r := by positivity
  omega

/-- **The lifting obstruction for a pair.**  If an integer vector `(λ₁, λ₂, λ₃)` kills the
coefficients of `t_a` and `t_b` in the combination `λ₁·E(a,a) + λ₂·E(b,b) + λ₃·E(a,b)` but has odd
product with the bit vector, then the pair `S_a, S_b` cannot occur in a lifted action. -/
theorem pair_obstruction (L : LiftedAction G r) (a b : Fin r → ZMod 2) (l1 l2 l3 : Fin c → ℤ)
    (hA : l1 + L.S a *ᵥ l1 - l3 + L.S b *ᵥ l3 = 0)
    (hB : l2 + L.S b *ᵥ l2 + l3 - L.S a *ᵥ l3 = 0)
    (hK : (l1 ⬝ᵥ fSq G (L.S a) + l2 ⬝ᵥ fSq G (L.S b) + l3 ⬝ᵥ fCm G (L.S a) (L.S b)) % 2 = 1) :
    False := by
  set m := 2 ^ (r + 1)
  let φ : ℤ →+* ZMod m := Int.castRingHom (ZMod m)
  have e1 := congrArg (fun v => (φ ∘ l1) ⬝ᵥ v) (eq_sq L a)
  have e2 := congrArg (fun v => (φ ∘ l2) ⬝ᵥ v) (eq_sq L b)
  have e3 := congrArg (fun v => (φ ∘ l3) ⬝ᵥ v) (eq_cm L a b)
  simp only [dotProduct_zero] at e1 e2 e3
  simp only [dotProduct_add, dotProduct_sub, dotProduct_smul, dot_vecMul_swap, smul_eq_mul] at e1 e2 e3
  have cA : φ ∘ l1 + (L.S a).map φ *ᵥ (φ ∘ l1) - φ ∘ l3 + (L.S b).map φ *ᵥ (φ ∘ l3) = 0 := by
    funext j
    have := congrArg (fun v => φ (v j)) hA
    simp only [Pi.add_apply, Pi.sub_apply, map_add, map_sub, Pi.zero_apply, map_zero,
      RingHom.map_mulVec] at this
    simpa using this
  have cB : φ ∘ l2 + (L.S b).map φ *ᵥ (φ ∘ l2) + φ ∘ l3 - (L.S a).map φ *ᵥ (φ ∘ l3) = 0 := by
    funext j
    have := congrArg (fun v => φ (v j)) hB
    simp only [Pi.add_apply, Pi.sub_apply, map_add, map_sub, Pi.zero_apply, map_zero,
      RingHom.map_mulVec] at this
    simpa using this
  have dA := congrArg (fun v => L.t a ⬝ᵥ v) cA
  have dB := congrArg (fun v => L.t b ⬝ᵥ v) cB
  simp only [dotProduct_zero, dotProduct_add, dotProduct_sub] at dA dB
  have hmap : ∀ v w : Fin c → ℤ, (φ ∘ v) ⬝ᵥ (fun i => ((w i : ℤ) : ZMod m)) = φ (v ⬝ᵥ w) := by
    intro v w
    simp [dotProduct, φ, map_sum]
  rw [hmap] at e1 e2 e3
  rw [dotProduct_comm (⇑φ ∘ l1)] at e1
  rw [dotProduct_comm (⇑φ ∘ l2)] at e2
  rw [dotProduct_comm (⇑φ ∘ l3) (L.t b), dotProduct_comm (⇑φ ∘ l3) (L.t a)] at e3
  have hS : (Int.cast : ℤ → ZMod m) = φ := rfl
  rw [hS] at e1 e2 e3
  have key : (2 ^ r : ZMod m) * φ (l1 ⬝ᵥ fSq G (L.S a) + l2 ⬝ᵥ fSq G (L.S b) +
      l3 ⬝ᵥ fCm G (L.S a) (L.S b)) = 0 := by
    rw [map_add, map_add]
    linear_combination e1 + e2 + e3 - dA - dB
  obtain ⟨u, hu⟩ : ∃ u, l1 ⬝ᵥ fSq G (L.S a) + l2 ⬝ᵥ fSq G (L.S b) +
      l3 ⬝ᵥ fCm G (L.S a) (L.S b) = 2 * u + 1 :=
    ⟨(l1 ⬝ᵥ fSq G (L.S a) + l2 ⬝ᵥ fSq G (L.S b) + l3 ⬝ᵥ fCm G (L.S a) (L.S b)) / 2, by omega⟩
  rw [hu] at key
  have h2 : (2 ^ (r + 1) : ZMod m) = 0 := by
    have : ((2 ^ (r + 1) : ℕ) : ZMod m) = 0 := ZMod.natCast_self _
    exact_mod_cast this
  have : (2 ^ r : ZMod m) = 0 := by
    have k2 : (2 ^ r : ZMod m) * φ (2 * u + 1) = 2 ^ (r + 1) * φ u + 2 ^ r := by
      simp only [map_add, map_mul, map_one, map_ofNat]; ring
    rw [k2, h2, zero_mul, zero_add] at key
    exact key
  exact two_pow_ne_zero_zmod r this

end R18
end B905.LatticeL
end

/-! ## from `B905L_R19_Sylow` -/
section
/-!
# Round 19 (part 1): frame actions are conjugate to configurations

Every frame-monomial lifted action on `E8` is integrally conjugate (by a permutation of the eight
frame coordinates) to a configuration `Conf r` whose codes lie in the encoded Sylow subgroup
`P2 = D ⋊ Q`.  The permutation parts of the action form a `2`-subgroup of `S8`, which lies in a
Sylow `2`-subgroup; all Sylow `2`-subgroups are conjugate to the permutation group `Q` of the
codes `qlc q` (`q < 128`), which has order `2^7` and odd index `315`.
-/

open Matrix
open scoped Pointwise

namespace B905.LatticeL
namespace R19

open R13 R15 R17 R18

/-! ### The subgroup `Q` of `S8` -/

lemma qinv_ok : allBelow 128 (fun a => (List.range 128).any (fun b =>
    Nat.beq (qm a b) 0 && Nat.beq (qm b a) 0)) = true := by decide +kernel

lemma exists_qinv {a : ℕ} (ha : a < 128) : ∃ b, b < 128 ∧ qm a b = 0 ∧ qm b a = 0 := by
  have h := allBelow_spec qinv_ok a ha
  rw [List.any_eq_true] at h
  obtain ⟨b, hb, hb'⟩ := h
  rw [Bool.and_eq_true] at hb'
  exact ⟨b, List.mem_range.1 hb, beq_true hb'.1, beq_true hb'.2⟩

lemma sig_qlc_zero (j : ℕ) (hj : j < 8) : sig (qlc 0) j = j := by
  rw [qlc_zero]; exact sig_cid j hj

/-- The permutation of `Fin 8` underlying `qlc q`. -/
def Qfun (q : ℕ) : Fin 8 → Fin 8 := fun j => ⟨sig (qlc q) j, sig_lt _ _⟩

lemma Qfun_inj {q : ℕ} (hq : q < 128) : Function.Injective (Qfun q) := by
  intro i j h
  exact Fin.ext (qlc_sig_inj q hq i j i.2 j.2 (congrArg Fin.val h))

/-- The permutation `qlc q` as an element of `S8`. -/
noncomputable def Qperm (q : ℕ) : Equiv.Perm (Fin 8) :=
  if h : q < 128 then Equiv.ofBijective (Qfun q) (Finite.injective_iff_bijective.1 (Qfun_inj h))
  else 1

lemma Qperm_apply {q : ℕ} (hq : q < 128) (j : Fin 8) : ((Qperm q j : Fin 8) : ℕ) = sig (qlc q) j := by
  unfold Qperm; rw [dif_pos hq]; rfl

lemma Qperm_mul {a b : ℕ} (ha : a < 128) (hb : b < 128) : Qperm a * Qperm b = Qperm (qm a b) := by
  ext j
  rw [Equiv.Perm.mul_apply, Qperm_apply ha, Qperm_apply hb, Qperm_apply (qm_lt a b),
    qlc_mul a b ha hb, sig_cmul _ _ _ j.2]

lemma Qperm_zero : Qperm 0 = 1 := by
  ext j
  rw [Qperm_apply (by norm_num), sig_qlc_zero j j.2]; rfl

/-- The Sylow subgroup `Q` of `S8`. -/
noncomputable def Qsub : Subgroup (Equiv.Perm (Fin 8)) where
  carrier := {σ | ∃ q, q < 128 ∧ σ = Qperm q}
  mul_mem' := by
    rintro _ _ ⟨a, ha, rfl⟩ ⟨b, hb, rfl⟩
    exact ⟨qm a b, qm_lt a b, Qperm_mul ha hb⟩
  one_mem' := ⟨0, by norm_num, Qperm_zero.symm⟩
  inv_mem' := by
    rintro _ ⟨a, ha, rfl⟩
    obtain ⟨b, hb, hab, -⟩ := exists_qinv ha
    refine ⟨b, hb, ?_⟩
    apply inv_eq_of_mul_eq_one_right
    rw [Qperm_mul ha hb, hab, Qperm_zero]

lemma Qperm_injOn : Set.InjOn Qperm (Set.Iio 128) := by
  intro a ha b hb h
  have ha' : a < 128 := ha
  have hb' : b < 128 := hb
  apply qlc_inj ha' hb'
  apply code_ext (qlc_lt a ha') (qlc_lt b hb')
  intro j hj
  have e := congrArg (fun σ : Equiv.Perm (Fin 8) => ((σ ⟨j, hj⟩ : Fin 8) : ℕ)) h
  simp only [Qperm_apply ha', Qperm_apply hb'] at e
  rw [fld_eq, fld_eq, qlc_sgn a ha' j hj, qlc_sgn b hb' j hj, e]

lemma card_Qsub : Nat.card Qsub = 2 ^ 7 := by
  have hs : ((Qsub : Set (Equiv.Perm (Fin 8)))) = Qperm '' Set.Iio 128 := by
    ext σ
    simp only [SetLike.mem_coe, Set.mem_image, Set.mem_Iio]
    constructor
    · rintro ⟨q, hq, rfl⟩; exact ⟨q, hq, rfl⟩
    · rintro ⟨q, hq, rfl⟩; exact ⟨q, hq, rfl⟩
  have h1 : Nat.card Qsub = Nat.card ((Qsub : Set (Equiv.Perm (Fin 8)))) := rfl
  rw [h1, Nat.card_coe_set_eq, hs, Qperm_injOn.ncard_image]
  have h2 : (Set.Iio 128 : Set ℕ) = ((Finset.range 128 : Finset ℕ) : Set ℕ) := by
    ext x; simp
  rw [h2, Set.ncard_coe_finset, Finset.card_range]
  norm_num

lemma Qsub_pgroup : IsPGroup 2 Qsub := IsPGroup.of_card card_Qsub

lemma Qsub_index : Qsub.index = 315 := by
  have h := Subgroup.index_mul_card Qsub
  rw [card_Qsub, Nat.card_eq_fintype_card, Fintype.card_perm] at h
  have h8 : (Fintype.card (Fin 8)).factorial = 315 * 2 ^ 7 := by
    rw [Fintype.card_fin]; rfl
  rw [h8] at h
  exact Nat.eq_of_mul_eq_mul_right (by norm_num) h

/-- `Q` as a Sylow `2`-subgroup of `S8`. -/
noncomputable def Qsyl : Sylow 2 (Equiv.Perm (Fin 8)) :=
  IsPGroup.toSylow Qsub_pgroup (by rw [Qsub_index]; decide)

lemma Qsyl_coe : (Qsyl : Subgroup (Equiv.Perm (Fin 8))) = Qsub := rfl

/-! ### Codes with permutation part in `Q` -/

lemma dcode_of_sig_id {d : ℕ} (hd : d < 16 ^ 8) (h : ∀ j, j < 8 → sig d j = j) :
    d = dcode (sgnMask d) := by
  apply code_ext hd (dcode_lt _)
  intro j hj
  rw [fld_eq, fld_eq, sig_dcode _ j hj, sgn_dcode _ j hj, sgnMask_bit d j hj, h j hj]

/-- A code whose permutation part is that of `qlc q` is an encoded element `codeOf e`. -/
lemma exists_codeOf {c q : ℕ} (hc : c < 16 ^ 8) (hq : q < 128)
    (h : ∀ j, j < 8 → sig c j = sig (qlc q) j) : ∃ e, e < 32768 ∧ codeOf e = c := by
  obtain ⟨b, hb, hqb, hbq⟩ := exists_qinv hq
  set d := cmul c (qlc b) with hd
  have hsig : ∀ j, j < 8 → sig d j = j := by
    intro j hj
    rw [hd, sig_cmul _ _ _ hj, h _ (sig_lt _ _), ← sig_cmul _ _ _ hj, ← qlc_mul q b hq hb, hqb,
      sig_qlc_zero j hj]
  have hd' := dcode_of_sig_id (cmul_lt _ _) hsig
  refine ⟨sgnMask d + 256 * q, by have := sgnMask_lt d; omega, ?_⟩
  unfold codeOf
  have e1 : (sgnMask d + 256 * q) % 256 = sgnMask d := by have := sgnMask_lt d; omega
  have e2 : (sgnMask d + 256 * q) / 256 = q := by have := sgnMask_lt d; omega
  rw [e1, e2, ← hd', cmul_assoc, ← qlc_mul b q hb hq, hbq, qlc_zero, cmul_cid c hc]

/-! ### The reduction -/

lemma pcode_inv_mul (g : Equiv.Perm (Fin 8)) : cmul (pcode g⁻¹) (pcode g) = cid := by
  rw [← pcode_mul, inv_mul_cancel, pcode_one]

lemma pcode_mul_inv (g : Equiv.Perm (Fin 8)) : cmul (pcode g) (pcode g⁻¹) = cid := by
  rw [← pcode_mul, mul_inv_cancel, pcode_one]

/-- The integral self-equivalence of `E8` given by a permutation `g` of the frame coordinates
(`P` represents `g⁻¹`, `Q` represents `g`). -/
noncomputable def permEquiv (g : Equiv.Perm (Fin 8)) : IntEquiv E8Data.G E8Data.G where
  P := (intIso_pcode g⁻¹).choose
  Q := (intIso_pcode g).choose
  PQ := by
    have h := repC_mul (intIso_pcode g⁻¹).choose_spec.1 (intIso_pcode g).choose_spec.1
    rw [pcode_inv_mul] at h
    exact repC_unique h repC_one
  QP := by
    have h := repC_mul (intIso_pcode g).choose_spec.1 (intIso_pcode g⁻¹).choose_spec.1
    rw [pcode_mul_inv] at h
    exact repC_unique h repC_one
  gram := (intIso_pcode g⁻¹).choose_spec.2

lemma permEquiv_rep (g : Equiv.Perm (Fin 8)) {S : Matrix (Fin 8) (Fin 8) ℤ} {c : ℕ}
    (h : RepC S c) : RepC (conjS (permEquiv g) S) (cmul (cmul (pcode g) c) (pcode g⁻¹)) :=
  repC_mul (repC_mul (intIso_pcode g).choose_spec.1 h) (intIso_pcode g⁻¹).choose_spec.1

/-- **Frame actions are conjugate to configurations**, with the same image size and the same
number of row-fixed vectors mod 2. -/
theorem exists_conf {r : ℕ} (L : LiftedAction E8Data.G r) (hL : ∀ a, IsFrameMonomial (L.S a)) :
    ∃ C : Conf r, Nat.card (Set.range C.L.S) = Nat.card (Set.range L.S) ∧
      Nat.card (rowFix C.L) = Nat.card (rowFix L) := by
  choose c hc using fun a => exists_repC (hL a)
  have hmul : ∀ a b, c (a + b) = cmul (c a) (c b) := by
    intro a b
    refine repC_code_unique (hc _).1 (cmul_lt _ _) (hc (a + b)).2 ?_
    rw [L.S_add]; exact repC_mul (hc a).2 (hc b).2
  have hzero : c 0 = cid := by
    refine repC_code_unique (hc _).1 cid_lt (hc 0).2 ?_
    rw [L.S_zero]; exact repC_one
  have hinv : ∀ a j, j < 8 → sig (c a) (sig (c a) j) = j := by
    intro a j hj
    rw [← sig_cmul _ _ _ hj, ← hmul, fun_add_self, hzero, sig_cid j hj]
  let f : (Fin r → ZMod 2) → Fin 8 → Fin 8 := fun a j => ⟨sig (c a) j, sig_lt _ _⟩
  have finj : ∀ a, Function.Injective (f a) := by
    intro a i j h
    have h' : sig (c a) i = sig (c a) j := congrArg Fin.val h
    apply Fin.ext
    rw [← hinv a i i.2, ← hinv a j j.2, h']
  let φ : (Fin r → ZMod 2) → Equiv.Perm (Fin 8) := fun a =>
    Equiv.ofBijective (f a) (Finite.injective_iff_bijective.1 (finj a))
  have φ_apply : ∀ a j, ((φ a j : Fin 8) : ℕ) = sig (c a) j := fun a j => rfl
  have φ_add : ∀ a b, φ (a + b) = φ a * φ b := by
    intro a b; ext j
    rw [Equiv.Perm.mul_apply, φ_apply, φ_apply, φ_apply, hmul, sig_cmul _ _ _ j.2]
  have φ_zero : φ 0 = 1 := by
    ext j; rw [φ_apply, hzero, sig_cid j j.2]; rfl
  let H : Subgroup (Equiv.Perm (Fin 8)) :=
    { carrier := Set.range φ
      mul_mem' := by
        rintro _ _ ⟨a, rfl⟩ ⟨b, rfl⟩
        exact ⟨a + b, φ_add a b⟩
      one_mem' := ⟨0, φ_zero⟩
      inv_mem' := by
        rintro _ ⟨a, rfl⟩
        refine ⟨a, ?_⟩
        symm
        apply inv_eq_of_mul_eq_one_right
        rw [← φ_add, fun_add_self, φ_zero] }
  have hHp : IsPGroup 2 H := by
    rintro ⟨_, a, rfl⟩
    refine ⟨1, ?_⟩
    apply Subtype.ext
    show φ a * φ a = 1
    rw [← φ_add, fun_add_self, φ_zero]
  obtain ⟨P, hP⟩ := hHp.exists_le_sylow
  obtain ⟨g, hg⟩ := MulAction.exists_smul_eq (Equiv.Perm (Fin 8)) P Qsyl
  have hconj : ∀ a, ∃ q, q < 128 ∧ g * φ a * g⁻¹ = Qperm q := by
    intro a
    have h1 : φ a ∈ (P : Subgroup (Equiv.Perm (Fin 8))) := hP ⟨a, rfl⟩
    have h2 : MulAut.conj g • φ a ∈ MulAut.conj g • (P : Subgroup (Equiv.Perm (Fin 8))) :=
      Subgroup.smul_mem_pointwise_smul _ _ _ h1
    rw [← Sylow.coe_subgroup_smul, hg, Qsyl_coe] at h2
    exact h2
  let E := permEquiv g
  let L' := transAction E L
  have hrep : ∀ a, RepC (L'.S a) (cmul (cmul (pcode g) (c a)) (pcode g⁻¹)) :=
    fun a => permEquiv_rep g (hc a).2
  have hcode : ∀ a, ∃ e, e < 32768 ∧ codeOf e = cmul (cmul (pcode g) (c a)) (pcode g⁻¹) := by
    intro a
    obtain ⟨q, hq, hgq⟩ := hconj a
    refine exists_codeOf (cmul_lt _ _) hq ?_
    intro j hj
    have e := congrArg (fun σ : Equiv.Perm (Fin 8) => ((σ ⟨j, hj⟩ : Fin 8) : ℕ)) hgq
    simp only [Equiv.Perm.mul_apply] at e
    rw [Qperm_apply hq] at e
    rw [← e, sig_cmul _ _ _ hj, sig_cmul _ _ _ (sig_lt _ _)]
    have k1 : sig (pcode g⁻¹) j = ((g⁻¹ ⟨j, hj⟩ : Fin 8) : ℕ) := sig_pcode g⁻¹ ⟨j, hj⟩
    rw [k1, ← φ_apply a (g⁻¹ ⟨j, hj⟩)]
    exact sig_pcode g _
  choose e he using hcode
  refine ⟨⟨L', e, fun a => (he a).1, fun a => by rw [(he a).2]; exact hrep a⟩, ?_, ?_⟩
  · exact card_range_trans E L
  · exact card_rowFix_trans E L

end R19
end B905.LatticeL
end

/-! ## from `B905L_R19_Grp` -/
section
/-!
# Round 19 (part 2): the group of encodings, configurations and conjugation

Basic algebra of the encoded Sylow subgroup `(ℕ, mulE)` on `e < 32768` (associativity, unit),
the image `C.img` of a configuration (a finite elementary abelian group of encodings whose size
is a power of two), conjugation (`kap`), and the bound that is to be proved for every
configuration (`Bound`).
-/

open Matrix

namespace B905.LatticeL
namespace R19

open R13 R15 R17 R18

/-! ### The group law on encodings -/

theorem mulE_assoc {a b c : ℕ} (ha : a < 32768) (hb : b < 32768) (hc : c < 32768) :
    mulE (mulE a b) c = mulE a (mulE b c) := by
  apply codeOf_inj (mulE_lt _ _) (mulE_lt _ _)
  rw [codeOf_mulE _ _ (mulE_lt _ _) hc, codeOf_mulE _ _ ha hb, codeOf_mulE _ _ ha (mulE_lt _ _),
    codeOf_mulE _ _ hb hc, cmul_assoc]

lemma mulE_zero {a : ℕ} (ha : a < 32768) : mulE a 0 = a := by
  apply codeOf_inj (mulE_lt _ _) ha
  rw [codeOf_mulE _ _ ha (by norm_num), codeOf_zero, cmul_cid _ (codeOf_lt _)]

lemma zero_mulE {a : ℕ} (ha : a < 32768) : mulE 0 a = a := by
  apply codeOf_inj (mulE_lt _ _) ha
  rw [codeOf_mulE _ _ (by norm_num) ha, codeOf_zero, cid_cmul _ (codeOf_lt _)]

/-- Cancellation by an involution. -/
lemma mulE_cancel_right {a s : ℕ} (ha : a < 32768) (hs : s < 32768) (hss : mulE s s = 0) :
    mulE (mulE a s) s = a := by
  rw [mulE_assoc ha hs hs, hss, mulE_zero ha]

lemma mulE_cancel_left {a s : ℕ} (ha : a < 32768) (hs : s < 32768) (hss : mulE s s = 0) :
    mulE s (mulE s a) = a := by
  rw [← mulE_assoc hs hs ha, hss, zero_mulE ha]

end R19

/-! ### Configurations -/

namespace R18
namespace Conf

variable {r : ℕ} (C : Conf r)

lemma img_lt {e : ℕ} (h : e ∈ C.img) : e < 32768 := by
  obtain ⟨a, rfl⟩ := C.mem_img.1 h; exact C.E_lt a

lemma zero_mem : 0 ∈ C.img := C.mem_img.2 ⟨0, C.E_zero⟩

lemma mul_mem {x y : ℕ} (hx : x ∈ C.img) (hy : y ∈ C.img) : mulE x y ∈ C.img := by
  obtain ⟨a, rfl⟩ := C.mem_img.1 hx
  obtain ⟨b, rfl⟩ := C.mem_img.1 hy
  exact C.mem_img.2 ⟨a + b, C.E_add a b⟩

lemma sq_zero {x : ℕ} (hx : x ∈ C.img) : mulE x x = 0 := by
  obtain ⟨a, rfl⟩ := C.mem_img.1 hx; exact C.E_sq a

lemma comm {x y : ℕ} (hx : x ∈ C.img) (hy : y ∈ C.img) : mulE x y = mulE y x := by
  obtain ⟨a, rfl⟩ := C.mem_img.1 hx
  obtain ⟨b, rfl⟩ := C.mem_img.1 hy
  exact C.E_comm a b

lemma par_zero {x : ℕ} (hx : x ∈ C.img) : par8 (x % 256) = 0 := by
  obtain ⟨a, rfl⟩ := C.mem_img.1 hx; exact C.E_par a

/-- The image has `2^b` elements. -/
lemma card_img_pow : ∃ b, C.img.card = 2 ^ b := by
  have h := card_eq_kernel_mul_image C.L
  rw [C.card_range] at h
  have hd : C.img.card ∣ 2 ^ r := ⟨_, by rw [h, mul_comm]⟩
  exact (Nat.dvd_prime_pow Nat.prime_two).1 hd |>.imp fun _ h => h.2

end Conf
end R18

namespace R19

open R13 R15 R17 R18

/-! ### Conjugation -/

lemma kap_zero (K : Conj) : kap K.p K.pp 0 = 0 := by
  unfold kap; rw [mulE_zero K.pp_lt, K.mul2]

lemma kap_mul (K : Conj) {a b : ℕ} (ha : a < 32768) (hb : b < 32768) :
    kap K.p K.pp (mulE a b) = mulE (kap K.p K.pp a) (kap K.p K.pp b) := by
  unfold kap
  have hp := K.p_lt
  have hpp := K.pp_lt
  have hX : mulE K.pp a < 32768 := mulE_lt _ _
  have hY : mulE K.pp b < 32768 := mulE_lt _ _
  have e1 : mulE K.p (mulE K.pp b) = b := by rw [← mulE_assoc hp hpp hb, K.mul1, zero_mulE hb]
  symm
  calc mulE (mulE (mulE K.pp a) K.p) (mulE (mulE K.pp b) K.p)
      = mulE (mulE K.pp a) (mulE K.p (mulE (mulE K.pp b) K.p)) := mulE_assoc hX hp (mulE_lt _ _)
    _ = mulE (mulE K.pp a) (mulE (mulE K.p (mulE K.pp b)) K.p) := by
        rw [mulE_assoc hp hY hp]
    _ = mulE (mulE K.pp a) (mulE b K.p) := by rw [e1]
    _ = mulE (mulE (mulE K.pp a) b) K.p := (mulE_assoc hX hb hp).symm
    _ = mulE (mulE K.pp (mulE a b)) K.p := by rw [mulE_assoc hpp ha hb]

/-- `kap` is undone by the conjugation with the roles of `p` and `pp` exchanged. -/
lemma kap_inv (K : Conj) {a : ℕ} (ha : a < 32768) : mulE (mulE K.p (kap K.p K.pp a)) K.pp = a := by
  unfold kap
  have hp := K.p_lt
  have hpp := K.pp_lt
  rw [mulE_assoc hp (mulE_lt _ _) hpp, mulE_assoc (mulE_lt _ _) hp hpp, K.mul1,
    mulE_zero (mulE_lt _ _), ← mulE_assoc hp hpp ha, K.mul1, zero_mulE ha]

lemma kap_inj (K : Conj) {a b : ℕ} (ha : a < 32768) (hb : b < 32768)
    (h : kap K.p K.pp a = kap K.p K.pp b) : a = b := by
  rw [← kap_inv K ha, ← kap_inv K hb, h]

lemma conj_img {r : ℕ} (C : Conf r) (K : Conj) : (C.conj K).img = C.img.image (kap K.p K.pp) := by
  ext e
  simp only [Conf.mem_img, Finset.mem_image, Conf.conj_E]
  constructor
  · rintro ⟨a, rfl⟩; exact ⟨C.E a, ⟨a, rfl⟩, rfl⟩
  · rintro ⟨x, ⟨a, rfl⟩, rfl⟩; exact ⟨a, rfl⟩

/-! ### Diagonal elements -/

lemma qm_zero_ok : allBelow 128 (fun a => Nat.beq (qm a 0) a) = true := by decide +kernel

lemma qm_zero {a : ℕ} (ha : a < 128) : qm a 0 = a := beq_true (allBelow_spec qm_zero_ok a ha)

/-- Conjugation maps diagonal elements to diagonal elements. -/
lemma kap_diag (K : Conj) {y : ℕ} (hy : y < 256) : kap K.p K.pp y < 256 := by
  have h1 : kap K.p K.pp y / 256 = 0 := by
    unfold kap
    rw [mulE_div, mulE_div, show y / 256 = 0 by omega, qm_zero (by have := K.pp_lt; omega)]
    have := congrArg (· / 256) K.mul2
    simp only [mulE_div] at this
    exact this
  have := mulE_lt (mulE K.pp y) K.p
  unfold kap; unfold kap at h1; omega

/-- The conjugation with the roles of `p` and `pp` exchanged. -/
def conjSymm (K : Conj) : Conj where
  p := K.pp
  pp := K.p
  p_lt := K.pp_lt
  pp_lt := K.p_lt
  mul1 := K.mul2
  mul2 := K.mul1
  par := K.pp_par

lemma kap_symm (K : Conj) {a : ℕ} (ha : a < 32768) :
    kap (conjSymm K).p (conjSymm K).pp (kap K.p K.pp a) = a := kap_inv K ha

lemma kap_diag_iff (K : Conj) {y : ℕ} (hy : y < 32768) : kap K.p K.pp y < 256 ↔ y < 256 := by
  constructor
  · intro h
    have := kap_diag (conjSymm K) h
    rwa [kap_symm K hy] at this
  · exact kap_diag K

/-! ### The bound -/

/-- The bound to be proved for every configuration: small image, or `|rowFix| · |image| ≤ 2^9`. -/
def Bound {r : ℕ} (C : Conf r) : Prop :=
  C.img.card ≤ 16 ∨ Nat.card (rowFix C.L) * C.img.card ≤ 512

lemma card_img_conj {r : ℕ} (C : Conf r) (K : Conj) : (C.conj K).img.card = C.img.card := by
  rw [← Conf.card_range, ← Conf.card_range, Conf.conj_card_range]

lemma bound_conj {r : ℕ} (C : Conf r) (K : Conj) (h : Bound (C.conj K)) : Bound C := by
  unfold Bound at *
  rw [card_img_conj, Conf.conj_card_rowFix] at h
  exact h

/-- The number of row-fixed vectors is a power of two, at most `2^8`. -/
lemma card_rowFix_pow {r : ℕ} (C : Conf r) : ∃ f, f ≤ 8 ∧ Nat.card (rowFix C.L) = 2 ^ f := by
  classical
  refine ⟨Module.finrank (ZMod 2) (rowFix C.L), finrank_le_c _, ?_⟩
  rw [Nat.card_eq_fintype_card, Module.card_eq_pow_finrank (K := ZMod 2), ZMod.card]

end R19
end B905.LatticeL
end

/-! ## from `B905L_R19_Span` -/
section
/-!
# Round 19 (part 3): spans of commuting involutions, and bit masks

`spanL gs` lists the products of all subsets of `gs` (with respect to `mulE`).  For commuting
involutions this is a group (`spanL_closed`), and adjoining an element outside the span doubles
it (`spanL_nodup_cons`).  We also collect the bit-mask utilities used by the kernel checks.
-/

open Matrix

namespace B905.LatticeL
namespace R19

open R13 R15 R17 R18

/-! ### Spans -/

/-- All products of subsets of `gs`. -/
def spanL : List ℕ → List ℕ
  | [] => [0]
  | g :: gs => spanL gs ++ (spanL gs).map (mulE g)

lemma spanL_cons (g : ℕ) (gs : List ℕ) : spanL (g :: gs) = spanL gs ++ (spanL gs).map (mulE g) :=
  rfl

lemma mem_spanL_cons {g x : ℕ} {gs : List ℕ} :
    x ∈ spanL (g :: gs) ↔ x ∈ spanL gs ∨ ∃ a ∈ spanL gs, x = mulE g a := by
  rw [spanL_cons, List.mem_append, List.mem_map]
  constructor
  · rintro (h | ⟨a, ha, rfl⟩)
    · exact Or.inl h
    · exact Or.inr ⟨a, ha, rfl⟩
  · rintro (h | ⟨a, ha, rfl⟩)
    · exact Or.inl h
    · exact Or.inr ⟨a, ha, rfl⟩

lemma zero_mem_spanL : ∀ gs : List ℕ, 0 ∈ spanL gs
  | [] => List.mem_singleton.2 rfl
  | _ :: gs => mem_spanL_cons.2 (Or.inl (zero_mem_spanL gs))

lemma spanL_length : ∀ gs : List ℕ, (spanL gs).length = 2 ^ gs.length
  | [] => rfl
  | _ :: gs => by
    rw [spanL_cons, List.length_append, List.length_map, spanL_length gs, List.length_cons,
      pow_succ]; ring

lemma spanL_lt : ∀ (gs : List ℕ), (∀ g ∈ gs, g < 32768) → ∀ x ∈ spanL gs, x < 32768
  | [], _, x, hx => by rw [List.mem_singleton.1 hx]; norm_num
  | g :: gs, h, x, hx => by
    rcases mem_spanL_cons.1 hx with hx | ⟨a, -, rfl⟩
    · exact spanL_lt gs (fun k hk => h k (List.mem_cons_of_mem _ hk)) x hx
    · exact mulE_lt _ _

lemma spanL_sub_img {r : ℕ} (C : Conf r) :
    ∀ (gs : List ℕ), (∀ g ∈ gs, g ∈ C.img) → ∀ x ∈ spanL gs, x ∈ C.img
  | [], _, x, hx => by rw [List.mem_singleton.1 hx]; exact C.zero_mem
  | g :: gs, h, x, hx => by
    rcases mem_spanL_cons.1 hx with hx | ⟨a, ha, rfl⟩
    · exact spanL_sub_img C gs (fun k hk => h k (List.mem_cons_of_mem _ hk)) x hx
    · exact C.mul_mem (h g (List.mem_cons_self ..))
        (spanL_sub_img C gs (fun k hk => h k (List.mem_cons_of_mem _ hk)) a ha)

/-- Generators: involutions below `32768` that commute pairwise. -/
def GensOK (gs : List ℕ) : Prop :=
  (∀ g ∈ gs, g < 32768 ∧ mulE g g = 0) ∧ ∀ g ∈ gs, ∀ h ∈ gs, mulE g h = mulE h g

lemma GensOK.tail {g : ℕ} {gs : List ℕ} (h : GensOK (g :: gs)) : GensOK gs :=
  ⟨fun k hk => h.1 k (List.mem_cons_of_mem _ hk),
    fun a ha b hb => h.2 a (List.mem_cons_of_mem _ ha) b (List.mem_cons_of_mem _ hb)⟩

lemma GensOK.lt {gs : List ℕ} (h : GensOK gs) : ∀ g ∈ gs, g < 32768 := fun g hg => (h.1 g hg).1

lemma comm_spanL {g : ℕ} (hg : g < 32768) :
    ∀ (gs : List ℕ), (∀ k ∈ gs, k < 32768) → (∀ k ∈ gs, mulE g k = mulE k g) →
      ∀ x ∈ spanL gs, mulE g x = mulE x g
  | [], _, _, x, hx => by
    rw [List.mem_singleton.1 hx, mulE_zero hg, zero_mulE hg]
  | k :: ks, hlt, hc, x, hx => by
    have hk : k < 32768 := hlt k (List.mem_cons_self ..)
    have hlt' : ∀ j ∈ ks, j < 32768 := fun j hj => hlt j (List.mem_cons_of_mem _ hj)
    have ih := comm_spanL hg ks hlt' (fun j hj => hc j (List.mem_cons_of_mem _ hj))
    rcases mem_spanL_cons.1 hx with hx | ⟨a, ha, rfl⟩
    · exact ih x hx
    · have ha' := spanL_lt ks hlt' a ha
      rw [← mulE_assoc hg hk ha', hc k (List.mem_cons_self ..), mulE_assoc hk hg ha', ih a ha,
        ← mulE_assoc hk ha' hg]

lemma spanL_sq : ∀ (gs : List ℕ), GensOK gs → ∀ x ∈ spanL gs, mulE x x = 0
  | [], _, x, hx => by rw [List.mem_singleton.1 hx]; rfl
  | g :: gs, h, x, hx => by
    have ht := h.tail
    rcases mem_spanL_cons.1 hx with hx | ⟨a, ha, rfl⟩
    · exact spanL_sq gs ht x hx
    · have hg := h.1 g (List.mem_cons_self ..)
      have ha' := spanL_lt gs ht.lt a ha
      have hcomm := comm_spanL hg.1 gs ht.lt
        (fun k hk => h.2 g (List.mem_cons_self ..) k (List.mem_cons_of_mem _ hk)) a ha
      rw [mulE_assoc hg.1 ha' (mulE_lt _ _), ← mulE_assoc ha' hg.1 ha', ← hcomm,
        mulE_assoc hg.1 ha' ha', spanL_sq gs ht a ha, mulE_zero hg.1, hg.2]

/-- **The span of commuting involutions is closed under `mulE`.** -/
lemma spanL_closed : ∀ (gs : List ℕ), GensOK gs →
    ∀ x ∈ spanL gs, ∀ y ∈ spanL gs, mulE x y ∈ spanL gs
  | [], _, x, hx, y, hy => by
    rw [List.mem_singleton.1 hx, List.mem_singleton.1 hy]; exact List.mem_singleton.2 rfl
  | g :: gs, h, x, hx, y, hy => by
    have ht := h.tail
    have hg := h.1 g (List.mem_cons_self ..)
    have hcomm := comm_spanL hg.1 gs ht.lt
      (fun k hk => h.2 g (List.mem_cons_self ..) k (List.mem_cons_of_mem _ hk))
    have ih := spanL_closed gs ht
    have hlt := spanL_lt gs ht.lt
    rcases mem_spanL_cons.1 hx with hx | ⟨a, ha, rfl⟩ <;>
      rcases mem_spanL_cons.1 hy with hy | ⟨b, hb, rfl⟩
    · exact mem_spanL_cons.2 (Or.inl (ih x hx y hy))
    · refine mem_spanL_cons.2 (Or.inr ⟨mulE x b, ih x hx b hb, ?_⟩)
      rw [← mulE_assoc (hlt x hx) hg.1 (hlt b hb), ← hcomm x hx, mulE_assoc hg.1 (hlt x hx) (hlt b hb)]
    · exact mem_spanL_cons.2 (Or.inr ⟨mulE a y, ih a ha y hy, mulE_assoc hg.1 (hlt a ha) (hlt y hy)⟩)
    · refine mem_spanL_cons.2 (Or.inl ?_)
      have e : mulE (mulE g a) (mulE g b) = mulE a b := by
        rw [mulE_assoc hg.1 (hlt a ha) (mulE_lt _ _), ← mulE_assoc (hlt a ha) hg.1 (hlt b hb),
          ← hcomm a ha, mulE_assoc hg.1 (hlt a ha) (hlt b hb), ← mulE_assoc hg.1 hg.1 (mulE_lt _ _),
          hg.2, zero_mulE (mulE_lt _ _)]
      rw [e]; exact ih a ha b hb

/-- **Adjoining an element outside the span doubles it.** -/
lemma spanL_nodup_cons {y : ℕ} {gs : List ℕ} (h : GensOK (y :: gs)) (hnd : (spanL gs).Nodup)
    (hy : y ∉ spanL gs) : (spanL (y :: gs)).Nodup := by
  have ht := h.tail
  have hyy := h.1 y (List.mem_cons_self ..)
  have hlt := spanL_lt gs ht.lt
  rw [spanL_cons, List.nodup_append]
  refine ⟨hnd, ?_, ?_⟩
  · refine List.Nodup.map_on ?_ hnd
    intro a ha b hb hab
    rw [← mulE_cancel_left (hlt a ha) hyy.1 hyy.2, hab, mulE_cancel_left (hlt b hb) hyy.1 hyy.2]
  · intro a ha b hb hab
    rw [List.mem_map] at hb
    obtain ⟨c, hc, rfl⟩ := hb
    apply hy
    have : y = mulE a c := by
      rw [hab, mulE_cancel_right hyy.1 (hlt c hc) (spanL_sq gs ht c hc)]
    rw [this]
    exact spanL_closed gs ht a ha c hc

/-! ### Bit masks -/

/-- Kernel-friendly bit test. -/
def tb (m i : ℕ) : Bool := Nat.beq (Nat.land (Nat.shiftRight m i) 1) 1

lemma lor_eq' (x y : ℕ) : Nat.lor x y = x ||| y := rfl

lemma tb_eq (m i : ℕ) : tb m i = m.testBit i := by
  unfold tb
  rw [land_eq', shiftRight_eq', Nat.and_one_is_mod, Nat.shiftRight_eq_div_pow,
    Nat.testBit_eq_decide_div_mod_eq]
  cases h : Nat.beq (m / 2 ^ i % 2) 1
  · have : m / 2 ^ i % 2 ≠ 1 := fun e => by rw [e] at h; exact absurd h (by decide)
    exact (decide_eq_false this).symm
  · exact (decide_eq_true (Nat.eq_of_beq_eq_true h)).symm

/-- The mask with the bits `i ∈ l` set. -/
def orMask : List ℕ → ℕ
  | [] => 0
  | i :: l => Nat.lor (orMask l) (Nat.shiftLeft 1 i)

lemma testBit_orMask (l : List ℕ) (i : ℕ) : (orMask l).testBit i = true ↔ i ∈ l := by
  induction l with
  | nil => simp [orMask]
  | cons j l ih =>
    rw [orMask, lor_eq', Nat.testBit_lor, shiftLeft_eq', Nat.one_shiftLeft, Nat.testBit_two_pow,
      Bool.or_eq_true, ih, List.mem_cons, decide_eq_true_eq]
    constructor
    · rintro (h | h)
      · exact Or.inr h
      · exact Or.inl h.symm
    · rintro (h | h)
      · exact Or.inr h.symm
      · exact Or.inl h

/-- Nodup check with a running mask. -/
def ndChk : List ℕ → ℕ → Bool
  | [], _ => true
  | e :: l, m => !(tb m e) && ndChk l (Nat.lor m (Nat.shiftLeft 1 e))

lemma ndChk_spec : ∀ (l : List ℕ) (m : ℕ), ndChk l m = true →
    l.Nodup ∧ ∀ e ∈ l, m.testBit e = false
  | [], _, _ => ⟨List.nodup_nil, fun _ h => absurd h List.not_mem_nil⟩
  | e :: l, m, h => by
    rw [ndChk, Bool.and_eq_true, Bool.not_eq_true', tb_eq] at h
    obtain ⟨h1, h2⟩ := ndChk_spec l _ h.2
    have hm : ∀ x ∈ l, m.testBit x = false ∧ x ≠ e := by
      intro x hx
      have := h2 x hx
      rw [lor_eq', Nat.testBit_lor, shiftLeft_eq', Nat.one_shiftLeft, Nat.testBit_two_pow,
        Bool.or_eq_false_iff, decide_eq_false_iff_not] at this
      exact ⟨this.1, fun hx' => this.2 hx'.symm⟩
    refine ⟨List.nodup_cons.2 ⟨fun he => (hm e he).2 rfl, h1⟩, ?_⟩
    intro x hx
    rcases List.mem_cons.1 hx with rfl | hx
    · exact h.1
    · exact (hm x hx).1

end R19
end B905.LatticeL
end

/-! ## from `B905L_R19_Bits` -/
section
/-!
# Round 19 (part 4): kernel-friendly list and bit utilities

Population counts (`popN`), row masks (`andRows`, `orRows`), and list combinators (`allL`,
`allZ`) written with primitive recursion so that `decide +kernel` evaluates them quickly, each
with its specification.
-/

namespace B905.LatticeL
namespace R19

open R18

/-! ### Population count -/

/-- Population counts of the bytes, four bits each. -/
def POPt : ℕ := 0x8776766576656554766565546554544376656554655454436554544354434332766565546554544365545443544343326554544354434332544343324332322176656554655454436554544354434332655454435443433254434332433232216554544354434332544343324332322154434332433232214332322132212110

def popByte (y : ℕ) : ℕ := Nat.land (Nat.shiftRight POPt (Nat.mul 4 y)) 15

/-- Number of set bits among the first `8 n` bits. -/
def popN (x : ℕ) (n : ℕ) : ℕ :=
  Nat.rec 0 (fun k acc => Nat.add acc (popByte (Nat.land (Nat.shiftRight x (Nat.mul 8 k)) 255))) n

lemma popByte_ok : ∀ y < 256, popByte y = ∑ v ∈ Finset.range 8, if y.testBit v then 1 else 0 := by
  decide +kernel

lemma testBit_byte (x k v : ℕ) (hv : v < 8) :
    (Nat.land (Nat.shiftRight x (Nat.mul 8 k)) 255).testBit v = x.testBit (8 * k + v) := by
  rw [land_eq', shiftRight_eq', Nat.testBit_land, Nat.testBit_shiftRight,
    show (255 : ℕ) = 2 ^ 8 - 1 from rfl, Nat.testBit_two_pow_sub_one]
  simp [hv, Nat.mul_eq]

lemma popN_spec (x n : ℕ) : popN x n = ∑ v ∈ Finset.range (8 * n), if x.testBit v then 1 else 0 := by
  induction n with
  | zero => rfl
  | succ k ih =>
    have h1 : popN x (k + 1) =
        popN x k + popByte (Nat.land (Nat.shiftRight x (Nat.mul 8 k)) 255) := rfl
    have hlt : Nat.land (Nat.shiftRight x (Nat.mul 8 k)) 255 < 256 := by
      rw [land_eq']; exact lt_of_le_of_lt Nat.and_le_right (by norm_num)
    rw [h1, ih, popByte_ok _ hlt, show 8 * (k + 1) = 8 * k + 8 by ring, Finset.sum_range_add]
    congr 1
    apply Finset.sum_congr rfl
    intro v hv
    rw [testBit_byte x k v (Finset.mem_range.1 hv)]

lemma popN_card (x n : ℕ) :
    popN x n = ((Finset.range (8 * n)).filter (fun v => x.testBit v = true)).card := by
  rw [popN_spec, Finset.card_filter]

/-! ### Row masks -/

/-- Intersection of the rows `R i`, `i ∈ l`, starting from `init`. -/
def andRows (R : ℕ → ℕ) (init : ℕ) : List ℕ → ℕ
  | [] => init
  | i :: l => Nat.land (andRows R init l) (R i)

lemma testBit_andRows (R : ℕ → ℕ) (init : ℕ) (l : List ℕ) (v : ℕ) :
    (andRows R init l).testBit v = true ↔ init.testBit v = true ∧ ∀ i ∈ l, (R i).testBit v = true := by
  induction l with
  | nil => simp [andRows]
  | cons j l ih =>
    rw [andRows, land_eq', Nat.testBit_land, Bool.and_eq_true, ih]
    constructor
    · rintro ⟨⟨h1, h2⟩, h3⟩
      refine ⟨h1, fun i hi => ?_⟩
      rcases List.mem_cons.1 hi with rfl | hi
      · exact h3
      · exact h2 i hi
    · rintro ⟨h1, h2⟩
      exact ⟨⟨h1, fun i hi => h2 i (List.mem_cons_of_mem _ hi)⟩, h2 j (List.mem_cons_self ..)⟩

/-- Union of the rows `R i`, `i ∈ l`. -/
def orRows (R : ℕ → ℕ) : List ℕ → ℕ
  | [] => 0
  | i :: l => Nat.lor (orRows R l) (R i)

lemma testBit_orRows (R : ℕ → ℕ) (l : List ℕ) (v : ℕ) :
    (orRows R l).testBit v = true ↔ ∃ i ∈ l, (R i).testBit v = true := by
  induction l with
  | nil => simp [orRows]
  | cons j l ih =>
    rw [orRows, lor_eq', Nat.testBit_lor, Bool.or_eq_true, ih]
    constructor
    · rintro (⟨i, hi, h⟩ | h)
      · exact ⟨i, List.mem_cons_of_mem _ hi, h⟩
      · exact ⟨j, List.mem_cons_self .., h⟩
    · rintro ⟨i, hi, h⟩
      rcases List.mem_cons.1 hi with rfl | hi
      · exact Or.inr h
      · exact Or.inl ⟨i, hi, h⟩

lemma testBit_xor_all (x W v : ℕ) (hv : v < W) :
    (Nat.xor x (2 ^ W - 1)).testBit v = !(x.testBit v) := by
  rw [xor_eq', Nat.testBit_xor, Nat.testBit_two_pow_sub_one]
  simp [hv]

/-! ### List combinators -/

/-- `allL p l`: `p` holds on every element. -/
def allL {α : Type} (p : α → Bool) (l : List α) : Bool :=
  List.rec (motive := fun _ => Bool) true (fun a _ ih => p a && ih) l

lemma allL_iff {α : Type} (p : α → Bool) (l : List α) : allL p l = true ↔ ∀ a ∈ l, p a = true := by
  induction l with
  | nil => simp [allL]
  | cons a l ih =>
    show (p a && allL p l) = true ↔ _
    rw [Bool.and_eq_true, ih]
    constructor
    · rintro ⟨h1, h2⟩ b hb
      rcases List.mem_cons.1 hb with rfl | hb
      · exact h1
      · exact h2 b hb
    · intro h
      exact ⟨h a (List.mem_cons_self ..), fun b hb => h b (List.mem_cons_of_mem _ hb)⟩

/-- `allZ p as bs`: the lists have the same length and `p` holds on corresponding entries. -/
def allZ {α β : Type} (p : α → β → Bool) (as : List α) : List β → Bool :=
  List.rec (motive := fun _ => List β → Bool)
    (fun l => List.rec (motive := fun _ => Bool) true (fun _ _ _ => false) l)
    (fun a _ ih l => List.rec (motive := fun _ => Bool) false (fun b bs _ => p a b && ih bs) l) as

lemma allZ_spec {α β : Type} (p : α → β → Bool) :
    ∀ (as : List α) (bs : List β), allZ p as bs = true → ∀ a ∈ as, ∃ b ∈ bs, p a b = true
  | [], _, _, a, ha => absurd ha List.not_mem_nil
  | a :: as, [], h, _, _ => by simp [allZ] at h
  | a :: as, b :: bs, h, x, hx => by
    have h' : (p a b && allZ p as bs) = true := h
    rw [Bool.and_eq_true] at h'
    rcases List.mem_cons.1 hx with rfl | hx
    · exact ⟨b, List.mem_cons_self .., h'.1⟩
    · obtain ⟨c, hc, hpc⟩ := allZ_spec p as bs h'.2 x hx
      exact ⟨c, List.mem_cons_of_mem _ hc, hpc⟩

/-- Equality of lists of naturals. -/
def listEq (l m : List ℕ) : Bool := allZ Nat.beq l m

lemma listEq_spec : ∀ (l m : List ℕ), listEq l m = true → l = m
  | [], [], _ => rfl
  | [], _ :: _, h => by simp [listEq, allZ] at h
  | _ :: _, [], h => by simp [listEq, allZ] at h
  | a :: l, b :: m, h => by
    have h' : (Nat.beq a b && allZ Nat.beq l m) = true := h
    rw [Bool.and_eq_true] at h'
    rw [Nat.eq_of_beq_eq_true h'.1, listEq_spec l m h'.2]

end R19
end B905.LatticeL
end

/-! ## from `B905L_R19_Check` -/
section
/-!
# Round 19 (part 5): the certificate checker

The search tree of the enumeration is stored as node records (`NodeRec`).  A node `j` stands
for the group `spanL (rec j).gens` of encodings.  Phase 1 runs over the subgroups of the diagonal
part (sign changes) up to conjugation; phase 2 extends a group by non-diagonal elements, keeping
its diagonal part fixed.  The functions here only *check* a record against global tables
(`Tabs`): the involution list `INV`, the commuting table `COMM`, non-liftable pairs `BAD`, fixed
vectors mod 2 `FX`, fibres of the permutation part `FIB`, the diagonal involutions `DIAGM`, the
node masks `NS` and the node ranks `KT`.  Soundness is proved in `B905L_R19_Sound`.

A witness is packed into one natural number: the conjugator `p` (bits `0–14`), its inverse `pp`
(bits `15–29`), the target node `t` (bits `30–41`), the index of the new element (bits `42–52`,
phase 1 only) and the indices of the images (11 bits each, from bit `53`).
-/

namespace B905.LatticeL
namespace R19

open R18

/-- All-ones masks. -/
def ALLI : ℕ := 2 ^ 1167 - 1
def ALL256 : ℕ := 2 ^ 256 - 1

/-- A node record of the certificate. -/
structure NodeRec where
  gens : List ℕ
  gidx : List ℕ
  sidx : List ℕ
  kind : ℕ
  b1 : ℕ
  b2 : ℕ
  pl : List ℕ
  cover : List ℕ
  wit : List ℕ
  wit1 : List ℕ

/-- The global tables. -/
structure Tabs where
  INV : ℕ → ℕ
  COMM : ℕ → ℕ
  BAD : ℕ → ℕ
  FX : ℕ → ℕ
  FIB : ℕ → ℕ
  DIAGM : ℕ
  NS : ℕ → ℕ
  KT : ℕ → ℕ
  N : ℕ
  N1 : ℕ

/-! ### Packed witnesses -/

def wP (w : ℕ) : ℕ := Nat.land w 32767
def wPP (w : ℕ) : ℕ := Nat.land (Nat.shiftRight w 15) 32767
def wT (w : ℕ) : ℕ := Nat.land (Nat.shiftRight w 30) 4095
def wI (w : ℕ) : ℕ := Nat.land (Nat.shiftRight w 42) 2047
def wImgs (w n : ℕ) : List ℕ :=
  (List.range n).map (fun k => Nat.land (Nat.shiftRight w (Nat.add 53 (Nat.mul 11 k))) 2047)

/-! ### The checks -/

/-- An admissible conjugator. -/
def conjChk (p pp : ℕ) : Bool :=
  Nat.blt p 32768 && Nat.blt pp 32768 && Nat.beq (mulE p pp) 0 && Nat.beq (mulE pp p) 0 &&
    Nat.beq (par8 (p % 256)) 0

/-- Generators: commuting involutions. -/
def gensChk (gs : List ℕ) : Bool :=
  allL (fun g => Nat.blt g 32768 && Nat.beq (mulE g g) 0) gs &&
    allL (fun g => allL (fun h => Nat.beq (mulE g h) (mulE h g)) gs) gs

/-- The image check of a witness for the generator list `ys`. -/
def imgChk (T : Tabs) (p pp t : ℕ) (ys imgs : List ℕ) : Bool :=
  allZ (fun y m => Nat.beq (T.INV m) (kap p pp y) && tb (T.NS t) m) ys imgs

/-- A witness: conjugation by `p` maps the elements `ys` (`k + 1` of them) into the group of
node `t`, and node `t` has rank `k + 1`. -/
def witChk (T : Tabs) (ys : List ℕ) (k w : ℕ) : Bool :=
  conjChk (wP w) (wPP w) && Nat.blt (wT w) T.N && Nat.beq (T.KT (wT w)) (k + 1) &&
    imgChk T (wP w) (wPP w) (wT w) ys (wImgs w (k + 1))

/-- Checks common to all nodes. -/
def commonChk (T : Tabs) (j : ℕ) (R : NodeRec) : Bool :=
  Nat.beq (T.KT j) R.gens.length && Nat.ble R.gens.length 15 && gensChk R.gens &&
    ndChk (spanL R.gens) 0 && listEq (spanL R.gens) (0 :: R.sidx.map T.INV) &&
    Nat.beq (T.NS j) (orMask R.sidx) &&
    allL (fun gi => Nat.blt gi 1167 && tb (T.NS j) gi) R.gidx

/-- Kind 0: the group contains a non-liftable pair. -/
def badChk (T : Tabs) (j : ℕ) (R : NodeRec) : Bool :=
  Nat.blt R.b1 1167 && Nat.blt R.b2 1167 && tb (T.NS j) R.b1 && tb (T.NS j) R.b2 &&
    tb (T.BAD R.b1) R.b2

/-- The common fixed vectors of the listed elements (as a 256-bit mask). -/
def fixr (T : Tabs) (R : NodeRec) : ℕ := andRows T.FX ALL256 R.gidx

/-- The candidate mask: commuting with the listed elements, outside the group, outside its
fibres, not paired badly with the cover, and not listed in `pl`. -/
def candM (T : Tabs) (j : ℕ) (R : NodeRec) : ℕ :=
  Nat.land (Nat.land (Nat.land (Nat.land (andRows T.COMM ALLI R.gidx) (Nat.xor (T.NS j) ALLI))
    (Nat.xor (orRows T.FIB ((spanL R.gens).map (fun s => Nat.shiftRight s 8))) ALLI))
    (Nat.xor (orRows T.BAD R.cover) ALLI)) (Nat.xor (orMask R.pl) ALLI)

/-- Kinds 1 and 2: the group itself satisfies the bound, the cover lies in the group, and every
candidate is listed in `pl`. -/
def mainChk (T : Tabs) (j : ℕ) (R : NodeRec) : Bool :=
  (Nat.ble (2 ^ R.gens.length) 16 || Nat.ble (2 ^ R.gens.length * popN (fixr T R) 32) 512) &&
    allL (fun c => Nat.blt c 1167 && tb (T.NS j) c) R.cover && Nat.beq (candM T j R) 0

/-- The size bound to beat for a fixed-space dimension `e`. -/
def cntM (len e : ℕ) : ℕ := max 32 (max (2 * 2 ^ len) (2 ^ (10 - e)))

/-- Size of the diagonal part of the group. -/
def kSz (R : NodeRec) : ℕ := ((spanL R.gens).filter (fun s => Nat.blt s 256)).length

/-- Upper bound for the number of permutation parts of an extension. -/
def qCnt (T : Tabs) (R : NodeRec) : ℕ :=
  popN (orMask ((spanL R.gens).map (fun s => Nat.shiftRight s 8))) 16 +
    popN (orMask (R.pl.map (fun i => Nat.shiftRight (T.INV i) 8))) 16

/-- Number of candidates keeping at least `2^e` fixed vectors. -/
def fCnt (T : Tabs) (R : NodeRec) (e : ℕ) : ℕ :=
  (R.pl.filter (fun i => Nat.ble (2 ^ e) (popN (Nat.land (fixr T R) (T.FX i)) 32))).length

/-- Kind 1: the counting bound excludes every extension. -/
def cntChk (T : Tabs) (R : NodeRec) : Bool :=
  allL (fun e => Nat.blt (kSz R * qCnt T R) (cntM R.gens.length e) ||
    Nat.blt (fCnt T R e + 2 ^ R.gens.length) (cntM R.gens.length e)) (List.range 9)

/-- Kind 2: every candidate has a witness. -/
def witsChk (T : Tabs) (R : NodeRec) : Bool :=
  allZ (fun i w => witChk T (T.INV i :: R.gens) R.gens.length w) R.pl R.wit

/-- The full check of a node (phase 2 part). -/
def nodeChk (T : Tabs) (j : ℕ) (R : NodeRec) : Bool :=
  commonChk T j R &&
    ((Nat.beq R.kind 0 && badChk T j R) ||
      (mainChk T j R && ((Nat.beq R.kind 1 && cntChk T R) || (Nat.beq R.kind 2 && witsChk T R))))

/-- Phase-1 candidate mask: diagonal involutions outside the group without a witness. -/
def cand1M (T : Tabs) (j : ℕ) (R : NodeRec) : ℕ :=
  Nat.land (Nat.land T.DIAGM (Nat.xor (T.NS j) ALLI)) (Nat.xor (orMask (R.wit1.map wI)) ALLI)

/-- The phase-1 check of a node. -/
def p1Chk (T : Tabs) (j : ℕ) (R : NodeRec) : Bool :=
  Nat.beq (cand1M T j R) 0 &&
    allL (fun w => Nat.blt (wT w) T.N1 && witChk T (T.INV (wI w) :: R.gens) R.gens.length w) R.wit1

end R19
end B905.LatticeL
end

/-! ## from `B905L_R19_Sound` -/
section
/-!
# Round 19 (part 6): soundness of the certificate checker

`TabsOK T rec` collects the facts about the tables that are verified separately (by kernel
computation and, for the non-liftable pairs, by the pair obstruction), together with the node
checks.  From it we prove that every configuration satisfies the bound (`bound_of_tabsOK`), and
hence `E8RankBound` (`e8RankBound_of_bound`).
-/

open Matrix

namespace B905.LatticeL
namespace R19

open R13 R15 R17 R18

/-! ### Vectors mod 2 as bytes -/

/-- A vector mod 2 as a number below `256`. -/
def encV (w : Fin 8 → ZMod 2) : ℕ := ∑ k : Fin 8, (w k).val * 2 ^ (k : ℕ)

/-- The inverse of `encV`. -/
def decV (v : ℕ) : Fin 8 → ZMod 2 := fun k => if v.testBit k then 1 else 0

set_option maxRecDepth 100000 in
lemma encV_ok : ∀ w : Fin 8 → ZMod 2, encV w < 256 ∧ decV (encV w) = w := by decide +kernel

lemma encV_inj {w w' : Fin 8 → ZMod 2} (h : encV w = encV w') : w = w' := by
  rw [← (encV_ok w).2, ← (encV_ok w').2, h]

/-- The row-fixed vectors are counted by any mask containing their codes. -/
lemma card_rowFix_le {r : ℕ} (C : Conf r) (M : ℕ)
    (h : ∀ w ∈ rowFix C.L, M.testBit (encV w) = true) : Nat.card (rowFix C.L) ≤ popN M 32 := by
  classical
  rw [popN_card]
  have hf : ∀ w : rowFix C.L,
      encV w.1 ∈ (Finset.range (8 * 32)).filter (fun v => M.testBit v = true) := by
    intro w
    rw [Finset.mem_filter, Finset.mem_range]
    exact ⟨lt_of_lt_of_le (encV_ok w.1).1 (by norm_num), h w.1 w.2⟩
  have := Nat.card_le_card_of_injective
    (fun w : rowFix C.L => (⟨encV w.1, hf w⟩ :
      ((Finset.range (8 * 32)).filter (fun v => M.testBit v = true) : Set ℕ)))
    (by
      intro a b hab
      apply Subtype.ext
      exact encV_inj (congrArg Subtype.val hab))
  rw [Nat.card_coe_set_eq, Set.ncard_coe_finset] at this
  exact this

/-! ### Non-liftable pairs and the table hypotheses -/

/-- No configuration contains both encodings. -/
def NoPair (e f : ℕ) : Prop := ∀ (r : ℕ) (C : Conf r), e ∈ C.img → f ∈ C.img → False

/-- The facts about the tables and the node records that make the certificate sound. -/
structure TabsOK (T : Tabs) (rec : ℕ → NodeRec) : Prop where
  inv_cover : ∀ x, x < 32768 → x ≠ 0 → mulE x x = 0 → par8 (x % 256) = 0 →
    ∃ i, i < 1167 ∧ T.INV i = x
  comm_ok : ∀ i j, i < 1167 → j < 1167 → mulE (T.INV i) (T.INV j) = mulE (T.INV j) (T.INV i) →
    (T.COMM i).testBit j = true
  bad_ok : ∀ i j, i < 1167 → j < 1167 → (T.BAD i).testBit j = true → NoPair (T.INV i) (T.INV j)
  fx_ok : ∀ i, i < 1167 → ∀ (r : ℕ) (C : Conf r), T.INV i ∈ C.img →
    ∀ w ∈ rowFix C.L, (T.FX i).testBit (encV w) = true
  fib_ok : ∀ q i, q < 128 → i < 1167 → (T.FIB q).testBit i = true → T.INV i / 256 = q
  diag_ok : ∀ i, i < 1167 → T.INV i < 256 → T.DIAGM.testBit i = true
  node_ok : ∀ j, j < T.N → nodeChk T j (rec j) = true
  p1_ok : ∀ j, j < T.N1 → p1Chk T j (rec j) = true
  n1_le : T.N1 ≤ T.N
  start_gens : (rec 0).gens = []
  start_pos : 0 < T.N1

/-! ### Facts from the common node check -/

/-- What `commonChk` guarantees about a node. -/
structure NodeFacts (T : Tabs) (j : ℕ) (R : NodeRec) : Prop where
  kt : T.KT j = R.gens.length
  len : R.gens.length ≤ 15
  gok : GensOK R.gens
  nd : (spanL R.gens).Nodup
  ns : ∀ i, (T.NS j).testBit i = true → T.INV i ∈ spanL R.gens
  gidx : ∀ gi ∈ R.gidx, gi < 1167 ∧ T.INV gi ∈ spanL R.gens

lemma gensChk_ok {gs : List ℕ} (h : gensChk gs = true) : GensOK gs := by
  unfold gensChk at h
  rw [Bool.and_eq_true, allL_iff, allL_iff] at h
  refine ⟨fun g hg => ?_, fun g hg k hk => ?_⟩
  · have := h.1 g hg
    rw [Bool.and_eq_true, Nat.blt_eq, Nat.beq_eq] at this
    exact this
  · have := (allL_iff _ _).1 (h.2 g hg) k hk
    rw [Nat.beq_eq] at this
    exact this

lemma commonChk_facts {T : Tabs} {j : ℕ} {R : NodeRec} (h : commonChk T j R = true) :
    NodeFacts T j R := by
  unfold commonChk at h
  simp only [Bool.and_eq_true, Nat.beq_eq, Nat.ble_eq] at h
  obtain ⟨⟨⟨⟨⟨⟨h1, h2⟩, h3⟩, h4⟩, h5⟩, h6⟩, h7⟩ := h
  have hspan := listEq_spec _ _ h5
  have hns : ∀ i, (T.NS j).testBit i = true → T.INV i ∈ spanL R.gens := by
    intro i hi
    rw [h6, testBit_orMask] at hi
    rw [hspan]
    exact List.mem_cons_of_mem _ (List.mem_map_of_mem hi)
  refine ⟨h1, h2, gensChk_ok h3, (ndChk_spec _ _ h4).1, hns, ?_⟩
  intro gi hgi
  have := (allL_iff _ _).1 h7 gi hgi
  rw [Bool.and_eq_true, Nat.blt_eq, tb_eq] at this
  exact ⟨this.1, hns gi this.2⟩

/-! ### Spans -/

lemma gen_mem_spanL : ∀ (gs : List ℕ), (∀ g ∈ gs, g < 32768) → ∀ g ∈ gs, g ∈ spanL gs
  | [], _, g, hg => absurd hg List.not_mem_nil
  | a :: gs, h, g, hg => by
    rcases List.mem_cons.1 hg with rfl | hg
    · refine mem_spanL_cons.2 (Or.inr ⟨0, zero_mem_spanL gs, ?_⟩)
      rw [mulE_zero (h g (List.mem_cons_self ..))]
    · exact mem_spanL_cons.2 (Or.inl (gen_mem_spanL gs
        (fun k hk => h k (List.mem_cons_of_mem _ hk)) g hg))

lemma card_spanL {gs : List ℕ} (hnd : (spanL gs).Nodup) :
    (spanL gs).toFinset.card = 2 ^ gs.length := by
  rw [List.toFinset_card_of_nodup hnd, spanL_length]

lemma kap_span (K : Conj) {ts : List ℕ} (hts : GensOK ts) :
    ∀ (gs : List ℕ), (∀ g ∈ gs, g < 32768) → (∀ g ∈ gs, kap K.p K.pp g ∈ spanL ts) →
      ∀ x ∈ spanL gs, kap K.p K.pp x ∈ spanL ts
  | [], _, _, x, hx => by
    rw [List.mem_singleton.1 hx, kap_zero]; exact zero_mem_spanL ts
  | g :: gs, hlt, hk, x, hx => by
    have hlt' : ∀ k ∈ gs, k < 32768 := fun k hk => hlt k (List.mem_cons_of_mem _ hk)
    have ih := kap_span K hts gs hlt' (fun k hk' => hk k (List.mem_cons_of_mem _ hk'))
    rcases mem_spanL_cons.1 hx with hx | ⟨a, ha, rfl⟩
    · exact ih x hx
    · rw [kap_mul K (hlt g (List.mem_cons_self ..)) (spanL_lt gs hlt' a ha)]
      exact spanL_closed ts hts _ (hk g (List.mem_cons_self ..)) _ (ih a ha)

/-- **Witness step.** If conjugation maps the generators of a group of rank `n` into a group
of the same rank, it maps the first group onto the second. -/
lemma wit_step (K : Conj) {gs ts : List ℕ} (hgs : GensOK gs) (hts : GensOK ts)
    (hnd : (spanL gs).Nodup) (hndt : (spanL ts).Nodup) (hlen : ts.length = gs.length)
    (hk : ∀ g ∈ gs, kap K.p K.pp g ∈ spanL ts) :
    ∀ x ∈ spanL ts, ∃ z ∈ spanL gs, kap K.p K.pp z = x := by
  classical
  have hlt := spanL_lt gs hgs.lt
  have hsub : (spanL gs).toFinset.image (kap K.p K.pp) ⊆ (spanL ts).toFinset := by
    intro x hx
    rw [Finset.mem_image] at hx
    obtain ⟨z, hz, rfl⟩ := hx
    rw [List.mem_toFinset] at hz ⊢
    exact kap_span K hts gs hgs.lt hk z hz
  have hcard : ((spanL gs).toFinset.image (kap K.p K.pp)).card = (spanL ts).toFinset.card := by
    rw [Finset.card_image_of_injOn, card_spanL hnd, card_spanL hndt, hlen]
    intro a ha b hb hab
    rw [Finset.mem_coe, List.mem_toFinset] at ha hb
    exact kap_inj K (hlt a ha) (hlt b hb) hab
  have heq := Finset.eq_of_subset_of_card_le hsub hcard.ge
  intro x hx
  rw [← List.mem_toFinset, ← heq, Finset.mem_image] at hx
  obtain ⟨z, hz, rfl⟩ := hx
  exact ⟨z, List.mem_toFinset.1 hz, rfl⟩

/-! ### Applying a witness -/

lemma gensOK_of_img {r : ℕ} (C : Conf r) {gs : List ℕ} (h : ∀ g ∈ gs, g ∈ C.img) : GensOK gs :=
  ⟨fun g hg => ⟨C.img_lt (h g hg), C.sq_zero (h g hg)⟩,
    fun g hg k hk => C.comm (h g hg) (h k hk)⟩

lemma nodeChk_common {T : Tabs} {j : ℕ} {R : NodeRec} (h : nodeChk T j R = true) :
    commonChk T j R = true := by
  unfold nodeChk at h
  rw [Bool.and_eq_true] at h
  exact h.1

/-- **Using a witness.**  If `y` lies in a configuration containing the group of node `j` but
not in that group, a witness for `y` transports the configuration to one containing the group
of a node of rank one higher; the diagonal condition is transported too. -/
lemma apply_wit {T : Tabs} {rec : ℕ → NodeRec} (hT : TabsOK T rec) {j : ℕ}
    (hF : NodeFacts T j (rec j)) {r : ℕ} (C : Conf r)
    (hH : ∀ x ∈ spanL (rec j).gens, x ∈ C.img) {y : ℕ} (hy : y ∈ C.img)
    (hyH : y ∉ spanL (rec j).gens) {w : ℕ}
    (hw : witChk T (y :: (rec j).gens) (rec j).gens.length w = true) :
    ∃ K : Conj, wT w < T.N ∧ T.KT (wT w) = T.KT j + 1 ∧
      (∀ x ∈ spanL (rec (wT w)).gens, x ∈ (C.conj K).img) ∧
      ((∀ x ∈ C.img, x < 256 → x ∈ spanL (rec j).gens) →
        ∀ x ∈ (C.conj K).img, x < 256 → x ∈ spanL (rec (wT w)).gens) := by
  unfold witChk conjChk at hw
  simp only [Bool.and_eq_true, Nat.blt_eq, Nat.beq_eq] at hw
  obtain ⟨⟨⟨⟨⟨⟨⟨hp, hpp⟩, h1⟩, h2⟩, hpar⟩, ht⟩, hkt⟩, himg⟩ := hw
  let K : Conj := ⟨wP w, wPP w, hp, hpp, h1, h2, hpar⟩
  set t := wT w
  have hFt := commonChk_facts (nodeChk_common (hT.node_ok t ht))
  have hall : ∀ g ∈ y :: (rec j).gens, g ∈ C.img := by
    intro g hg
    rcases List.mem_cons.1 hg with rfl | hg
    · exact hy
    · exact hH g (gen_mem_spanL _ hF.gok.lt g hg)
  have hgok := gensOK_of_img C hall
  have hnd := spanL_nodup_cons hgok hF.nd hyH
  have hk : ∀ g ∈ y :: (rec j).gens, kap K.p K.pp g ∈ spanL (rec t).gens := by
    intro g hg
    obtain ⟨m, -, hm⟩ := allZ_spec _ _ _ himg g hg
    rw [Bool.and_eq_true, Nat.beq_eq, tb_eq] at hm
    rw [← hm.1]
    exact hFt.ns m hm.2
  have hlen : (rec t).gens.length = (y :: (rec j).gens).length := by
    rw [← hFt.kt, hkt, List.length_cons]
  have hst := wit_step K hgok hFt.gok hnd hFt.nd hlen hk
  refine ⟨K, ht, by rw [hkt, hF.kt], ?_, ?_⟩
  · intro x hx
    obtain ⟨z, hz, rfl⟩ := hst x hx
    rw [conj_img, Finset.mem_image]
    exact ⟨z, spanL_sub_img C _ hall z hz, rfl⟩
  · intro hdiag x hx hx8
    rw [conj_img, Finset.mem_image] at hx
    obtain ⟨z, hz, rfl⟩ := hx
    have hz8 : z < 256 := (kap_diag_iff K (C.img_lt hz)).1 hx8
    have hzH := hdiag z hz hz8
    exact kap_span K hFt.gok _ hgok.lt hk z (mem_spanL_cons.2 (Or.inl hzH))

/-! ### Candidates -/

lemma idx_of_mem {T : Tabs} {rec : ℕ → NodeRec} (hT : TabsOK T rec) {r : ℕ} (C : Conf r)
    {y : ℕ} (hy : y ∈ C.img) (hy0 : y ≠ 0) : ∃ i, i < 1167 ∧ T.INV i = y :=
  hT.inv_cover y (C.img_lt hy) hy0 (C.sq_zero hy) (C.par_zero hy)

lemma testBit_ALLI {i : ℕ} (hi : i < 1167) : (2 ^ 1167 - 1 : ℕ).testBit i = true := by
  rw [Nat.testBit_two_pow_sub_one]; exact decide_eq_true hi

/-- **Every element outside the group is a listed candidate.** -/
lemma cand_mem_pl {T : Tabs} {rec : ℕ → NodeRec} (hT : TabsOK T rec) {j : ℕ} {R : NodeRec}
    (hF : NodeFacts T j R) (hcov : ∀ c ∈ R.cover, c < 1167 ∧ T.INV c ∈ spanL R.gens)
    (hcand : candM T j R = 0) {r : ℕ} (C : Conf r) (hH : ∀ x ∈ spanL R.gens, x ∈ C.img)
    (hdiag : ∀ x ∈ C.img, x < 256 → x ∈ spanL R.gens) {y : ℕ} (hy : y ∈ C.img)
    (hyH : y ∉ spanL R.gens) : ∃ i ∈ R.pl, i < 1167 ∧ T.INV i = y := by
  have hy0 : y ≠ 0 := by
    rintro rfl; exact hyH (zero_mem_spanL _)
  obtain ⟨i, hi, hiy⟩ := idx_of_mem hT C hy hy0
  have hb : (candM T j R).testBit i = false := by rw [hcand]; exact Nat.zero_testBit i
  unfold candM ALLI at hb
  simp only [land_eq', Nat.testBit_land, testBit_xor_all _ 1167 _ hi] at hb
  have a1 : (andRows T.COMM (2 ^ 1167 - 1) R.gidx).testBit i = true := by
    refine (testBit_andRows _ _ _ _).2 ⟨testBit_ALLI hi, fun gi hgi => ?_⟩
    obtain ⟨hg1, hg2⟩ := hF.gidx gi hgi
    refine hT.comm_ok gi i hg1 hi ?_
    rw [hiy]; exact C.comm (hH _ hg2) hy
  have a2 : (T.NS j).testBit i = false := by
    cases h : (T.NS j).testBit i
    · rfl
    · exact absurd (hiy ▸ hF.ns i h) hyH
  have hlt := spanL_lt _ hF.gok.lt
  have a3 : (orRows T.FIB ((spanL R.gens).map (fun s => Nat.shiftRight s 8))).testBit i =
      false := by
    cases h : (orRows T.FIB ((spanL R.gens).map (fun s => Nat.shiftRight s 8))).testBit i
    · rfl
    · exfalso
      obtain ⟨q, hq, hfq⟩ := (testBit_orRows _ _ _).1 h
      rw [List.mem_map] at hq
      obtain ⟨s, hs, rfl⟩ := hq
      have hs8 : Nat.shiftRight s 8 = s / 256 := Nat.shiftRight_eq_div_pow s 8
      have hsl := hlt s hs
      have hq : Nat.shiftRight s 8 < 128 := by rw [hs8]; omega
      have hfib := hT.fib_ok _ i hq hi hfq
      rw [hiy, hs8] at hfib
      have hss := spanL_sq _ hF.gok s hs
      have hx8 : mulE y s < 256 := by
        have e1 := mulE_div y s
        rw [hfib, ← mulE_div, hss] at e1
        have : mulE y s / 256 = 0 := e1
        omega
      have hxH := hdiag _ (C.mul_mem hy (hH s hs)) hx8
      have hyeq : mulE (mulE y s) s = y := by
        rw [mulE_assoc (C.img_lt hy) hsl hsl, hss, mulE_zero (C.img_lt hy)]
      exact hyH (hyeq ▸ spanL_closed _ hF.gok _ hxH _ hs)
  have a4 : (orRows T.BAD R.cover).testBit i = false := by
    cases h : (orRows T.BAD R.cover).testBit i
    · rfl
    · exfalso
      obtain ⟨c, hc, hbc⟩ := (testBit_orRows _ _ _).1 h
      obtain ⟨hc1, hc2⟩ := hcov c hc
      exact hT.bad_ok c i hc1 hi hbc r C (hH _ hc2) (hiy ▸ hy)
  rw [a1, a2, a3, a4] at hb
  simp only [Bool.not_false, Bool.true_and, Bool.not_eq_false'] at hb
  exact ⟨i, (testBit_orMask _ _).1 hb, hi, hiy⟩

/-! ### Counting -/

lemma rowFix_le_andRows {T : Tabs} {rec : ℕ → NodeRec} (hT : TabsOK T rec) {r : ℕ} (C : Conf r)
    (l : List ℕ) (hl : ∀ i ∈ l, i < 1167 ∧ T.INV i ∈ C.img) :
    Nat.card (rowFix C.L) ≤ popN (andRows T.FX ALL256 l) 32 := by
  refine card_rowFix_le C _ (fun w hw => (testBit_andRows _ _ _ _).2 ⟨?_, fun i hi => ?_⟩)
  · unfold ALL256
    rw [Nat.testBit_two_pow_sub_one]
    exact decide_eq_true (encV_ok w).1
  · exact hT.fx_ok i (hl i hi).1 r C (hl i hi).2 w hw

lemma img_eq_span {r : ℕ} (C : Conf r) {gs : List ℕ} (hnd : (spanL gs).Nodup)
    (hH : ∀ x ∈ spanL gs, x ∈ C.img) (hall : ∀ x ∈ C.img, x ∈ spanL gs) :
    C.img.card = 2 ^ gs.length := by
  classical
  have : C.img = (spanL gs).toFinset := by
    ext x; rw [List.mem_toFinset]; exact ⟨hall x, hH x⟩
  rw [this, card_spanL hnd]

/-- The bound when the image is the group of the node. -/
lemma bound_of_eq {T : Tabs} {rec : ℕ → NodeRec} (hT : TabsOK T rec) {j : ℕ} {R : NodeRec}
    (hF : NodeFacts T j R) {r : ℕ} (C : Conf r) (hH : ∀ x ∈ spanL R.gens, x ∈ C.img)
    (hall : ∀ x ∈ C.img, x ∈ spanL R.gens)
    (hm : 2 ^ R.gens.length ≤ 16 ∨ 2 ^ R.gens.length * popN (fixr T R) 32 ≤ 512) : Bound C := by
  unfold Bound
  rw [img_eq_span C hF.nd hH hall]
  rcases hm with hm | hm
  · exact Or.inl hm
  · right
    have h1 := rowFix_le_andRows hT C R.gidx (fun i hi => ⟨(hF.gidx i hi).1, hH _ (hF.gidx i hi).2⟩)
    have h2 : Nat.card (rowFix C.L) ≤ popN (fixr T R) 32 := h1
    calc Nat.card (rowFix C.L) * 2 ^ R.gens.length ≤ popN (fixr T R) 32 * 2 ^ R.gens.length :=
          Nat.mul_le_mul_right _ h2
      _ = 2 ^ R.gens.length * popN (fixr T R) 32 := mul_comm _ _
      _ ≤ 512 := hm

lemma card_filter_range_le (M n : ℕ) (S : Finset ℕ)
    (h : ∀ v ∈ S, v < 8 * n ∧ M.testBit v = true) : S.card ≤ popN M n := by
  rw [popN_card]
  apply Finset.card_le_card
  intro v hv
  rw [Finset.mem_filter, Finset.mem_range]
  exact h v hv

/-- **The counting bound (kind 1).** -/
lemma bound_of_cnt {T : Tabs} {rec : ℕ → NodeRec} (hT : TabsOK T rec) {j : ℕ} {R : NodeRec}
    (hF : NodeFacts T j R) (hcov : ∀ c ∈ R.cover, c < 1167 ∧ T.INV c ∈ spanL R.gens)
    (hcand : candM T j R = 0)
    (hm : 2 ^ R.gens.length ≤ 16 ∨ 2 ^ R.gens.length * popN (fixr T R) 32 ≤ 512)
    (hcnt : cntChk T R = true) {r : ℕ} (C : Conf r) (hH : ∀ x ∈ spanL R.gens, x ∈ C.img)
    (hdiag : ∀ x ∈ C.img, x < 256 → x ∈ spanL R.gens) : Bound C := by
  classical
  by_cases hall : ∀ x ∈ C.img, x ∈ spanL R.gens
  · exact bound_of_eq hT hF C hH hall hm
  push_neg at hall
  obtain ⟨y, hy, hyH⟩ := hall
  have hcandC := fun {x} (hx : x ∈ C.img) (hxH : x ∉ spanL R.gens) =>
    cand_mem_pl hT hF hcov hcand C hH hdiag hx hxH
  unfold Bound
  by_contra hnb
  push_neg at hnb
  obtain ⟨h16, h512⟩ := hnb
  obtain ⟨b, hb⟩ := C.card_img_pow
  obtain ⟨f, hf8, hf⟩ := card_rowFix_pow C
  rw [hb] at h16 h512
  rw [hf] at h512
  -- the size bound
  have hlt : 2 ^ R.gens.length < 2 ^ b := by
    rw [← hb, ← card_spanL hF.nd]
    apply Finset.card_lt_card
    rw [Finset.ssubset_iff_of_subset]
    · exact ⟨y, hy, by rw [List.mem_toFinset]; exact hyH⟩
    · intro x hx; rw [List.mem_toFinset] at hx; exact hH x hx
  have hM : cntM R.gens.length f ≤ 2 ^ b := by
    unfold cntM
    refine max_le ?_ (max_le ?_ ?_)
    · have : 5 ≤ b := by
        by_contra hb5; push_neg at hb5
        have : 2 ^ b ≤ 2 ^ 4 := Nat.pow_le_pow_right (by norm_num) (by omega)
        omega
      calc 32 = 2 ^ 5 := rfl
        _ ≤ 2 ^ b := Nat.pow_le_pow_right (by norm_num) this
    · have : R.gens.length < b := (Nat.pow_lt_pow_iff_right (by norm_num)).1 hlt
      calc 2 * 2 ^ R.gens.length = 2 ^ (R.gens.length + 1) := by ring
        _ ≤ 2 ^ b := Nat.pow_le_pow_right (by norm_num) this
    · have : 9 < f + b := by
        have h' : 2 ^ 9 < 2 ^ (f + b) := by rw [pow_add]; exact h512
        exact (Nat.pow_lt_pow_iff_right (by norm_num)).1 h'
      exact Nat.pow_le_pow_right (by norm_num) (by omega)
  have he := (allL_iff _ _).1 hcnt f (List.mem_range.2 (by omega))
  rw [Bool.or_eq_true, Nat.blt_eq, Nat.blt_eq] at he
  rcases he with he | he
  · -- counting permutation parts
    have hfib : ∀ q ∈ C.img.image (fun x => x / 256),
        (C.img.filter (fun a => a / 256 = q)).card ≤ kSz R := by
      intro q hq
      rw [Finset.mem_image] at hq
      obtain ⟨x0, hx0, rfl⟩ := hq
      have hx0l := C.img_lt hx0
      have hsub : (C.img.filter (fun a => a / 256 = x0 / 256)).image (mulE x0) ⊆
          ((spanL R.gens).filter (fun s => Nat.blt s 256)).toFinset := by
        intro z hz
        rw [Finset.mem_image] at hz
        obtain ⟨a, ha, rfl⟩ := hz
        rw [Finset.mem_filter] at ha
        have h8 : mulE x0 a < 256 := by
          have e1 := mulE_div x0 a
          rw [ha.2, ← mulE_div, C.sq_zero hx0] at e1
          have : mulE x0 a / 256 = 0 := e1
          omega
        rw [List.mem_toFinset, List.mem_filter, Nat.blt_eq]
        exact ⟨hdiag _ (C.mul_mem hx0 ha.1) h8, h8⟩
      have hinj : Set.InjOn (mulE x0) (C.img.filter (fun a => a / 256 = x0 / 256) : Set ℕ) := by
        intro a ha c hc hac
        rw [Finset.mem_coe, Finset.mem_filter] at ha hc
        rw [← mulE_cancel_left (C.img_lt ha.1) hx0l (C.sq_zero hx0), hac,
          mulE_cancel_left (C.img_lt hc.1) hx0l (C.sq_zero hx0)]
      rw [← Finset.card_image_of_injOn hinj]
      refine (Finset.card_le_card hsub).trans ?_
      rw [List.toFinset_card_of_nodup (hF.nd.filter _)]
      rfl
    have hq : (C.img.image (fun x => x / 256)).card ≤ qCnt T R := by
      have hsub : C.img.image (fun x => x / 256) ⊆
          ((Finset.range 128).filter (fun v =>
            (orMask ((spanL R.gens).map (fun s => Nat.shiftRight s 8))).testBit v = true)) ∪
          ((Finset.range 128).filter (fun v =>
            (orMask (R.pl.map (fun i => Nat.shiftRight (T.INV i) 8))).testBit v = true)) := by
        intro v hv
        rw [Finset.mem_image] at hv
        obtain ⟨x, hx, rfl⟩ := hv
        have hx8 : x / 256 < 128 := by have := C.img_lt hx; omega
        have hsh : Nat.shiftRight x 8 = x / 256 := Nat.shiftRight_eq_div_pow x 8
        rw [Finset.mem_union, Finset.mem_filter, Finset.mem_filter, Finset.mem_range]
        by_cases hxH : x ∈ spanL R.gens
        · left
          refine ⟨hx8, (testBit_orMask _ _).2 ?_⟩
          rw [← hsh]; exact List.mem_map_of_mem hxH
        · right
          obtain ⟨i, hi, -, hix⟩ := hcandC hx hxH
          refine ⟨hx8, (testBit_orMask _ _).2 ?_⟩
          rw [← hsh, ← hix]; exact List.mem_map_of_mem (f := fun i => Nat.shiftRight (T.INV i) 8) hi
      refine (Finset.card_le_card hsub).trans ((Finset.card_union_le _ _).trans ?_)
      unfold qCnt
      apply Nat.add_le_add
      · rw [popN_card]
      · rw [popN_card]
    have h1 := Finset.card_le_mul_card_image C.img (kSz R) hfib
    rw [hb] at h1
    have h2 : 2 ^ b ≤ kSz R * qCnt T R := h1.trans (Nat.mul_le_mul_left _ hq)
    omega
  · -- counting fixed vectors
    have hsub : C.img ⊆ (spanL R.gens).toFinset ∪
        ((R.pl.filter (fun i => Nat.ble (2 ^ f) (popN (Nat.land (fixr T R) (T.FX i)) 32))).map
          T.INV).toFinset := by
      intro x hx
      rw [Finset.mem_union, List.mem_toFinset, List.mem_toFinset]
      by_cases hxH : x ∈ spanL R.gens
      · exact Or.inl hxH
      · right
        obtain ⟨i, hi, hi1, hix⟩ := hcandC hx hxH
        rw [← hix]
        refine List.mem_map_of_mem (List.mem_filter.2 ⟨hi, ?_⟩)
        rw [Nat.ble_eq, ← hf]
        have := rowFix_le_andRows hT C (i :: R.gidx) (by
          intro k hk
          rcases List.mem_cons.1 hk with rfl | hk
          · exact ⟨hi1, hix ▸ hx⟩
          · exact ⟨(hF.gidx k hk).1, hH _ (hF.gidx k hk).2⟩)
        exact this
    have h1 := (Finset.card_le_card hsub).trans (Finset.card_union_le _ _)
    rw [hb, card_spanL hF.nd] at h1
    have h2 := List.toFinset_card_le
      ((R.pl.filter (fun i => Nat.ble (2 ^ f) (popN (Nat.land (fixr T R) (T.FX i)) 32))).map T.INV)
    rw [List.length_map] at h2
    have h3 : 2 ^ b ≤ fCnt T R f + 2 ^ R.gens.length := by
      unfold fCnt
      omega
    omega

/-! ### The two phases -/

lemma mainChk_parts {T : Tabs} {j : ℕ} {R : NodeRec} (h : mainChk T j R = true) :
    (2 ^ R.gens.length ≤ 16 ∨ 2 ^ R.gens.length * popN (fixr T R) 32 ≤ 512) ∧
      (∀ c ∈ R.cover, c < 1167 ∧ (T.NS j).testBit c = true) ∧ candM T j R = 0 := by
  unfold mainChk at h
  simp only [Bool.and_eq_true, Bool.or_eq_true, Nat.ble_eq, Nat.beq_eq] at h
  refine ⟨h.1.1, fun c hc => ?_, h.2⟩
  have := (allL_iff _ _).1 h.1.2 c hc
  rw [Bool.and_eq_true, Nat.blt_eq, tb_eq] at this
  exact this

/-- The phase-2 property of a node: every configuration containing its group, with the same
diagonal part, satisfies the bound. -/
def P2prop (rec : ℕ → NodeRec) (j : ℕ) : Prop :=
  ∀ (r : ℕ) (C : Conf r), (∀ x ∈ spanL (rec j).gens, x ∈ C.img) →
    (∀ x ∈ C.img, x < 256 → x ∈ spanL (rec j).gens) → Bound C

/-- The phase-1 property of a node: every configuration containing its group satisfies the
bound. -/
def P1prop (rec : ℕ → NodeRec) (j : ℕ) : Prop :=
  ∀ (r : ℕ) (C : Conf r), (∀ x ∈ spanL (rec j).gens, x ∈ C.img) → Bound C

lemma step2 {T : Tabs} {rec : ℕ → NodeRec} (hT : TabsOK T rec) {j : ℕ} (hj : j < T.N)
    (ih : ∀ t, t < T.N → T.KT t = T.KT j + 1 → P2prop rec t) : P2prop rec j := by
  intro r C hH hdiag
  have hc := hT.node_ok j hj
  unfold nodeChk at hc
  simp only [Bool.and_eq_true, Bool.or_eq_true, Nat.beq_eq] at hc
  obtain ⟨hcom, hk⟩ := hc
  have hF := commonChk_facts hcom
  rcases hk with ⟨-, hbad⟩ | ⟨hmain, hk⟩
  · unfold badChk at hbad
    simp only [Bool.and_eq_true, Nat.blt_eq, tb_eq] at hbad
    obtain ⟨⟨⟨⟨h1, h2⟩, h3⟩, h4⟩, h5⟩ := hbad
    exact (hT.bad_ok _ _ h1 h2 h5 r C (hH _ (hF.ns _ h3)) (hH _ (hF.ns _ h4))).elim
  obtain ⟨hm, hcov, hcand⟩ := mainChk_parts hmain
  have hcov' : ∀ c ∈ (rec j).cover, c < 1167 ∧ T.INV c ∈ spanL (rec j).gens :=
    fun c hc => ⟨(hcov c hc).1, hF.ns c (hcov c hc).2⟩
  rcases hk with ⟨-, hcnt⟩ | ⟨-, hwits⟩
  · exact bound_of_cnt hT hF hcov' hcand hm hcnt C hH hdiag
  · by_cases hall : ∀ x ∈ C.img, x ∈ spanL (rec j).gens
    · exact bound_of_eq hT hF C hH hall hm
    push_neg at hall
    obtain ⟨y, hy, hyH⟩ := hall
    obtain ⟨i, hi, -, hiy⟩ := cand_mem_pl hT hF hcov' hcand C hH hdiag hy hyH
    obtain ⟨w, -, hw⟩ := allZ_spec _ _ _ hwits i hi
    rw [hiy] at hw
    obtain ⟨K, ht, hkt, hHt, hdt⟩ := apply_wit hT hF C hH hy hyH hw
    exact bound_conj C K (ih _ ht hkt r (C.conj K) hHt (hdt hdiag))

lemma kt_le {T : Tabs} {rec : ℕ → NodeRec} (hT : TabsOK T rec) {t : ℕ} (ht : t < T.N) :
    T.KT t ≤ 15 := by
  have hF := commonChk_facts (nodeChk_common (hT.node_ok t ht))
  rw [hF.kt]; exact hF.len

/-- **Phase 2.** -/
theorem claim2 {T : Tabs} {rec : ℕ → NodeRec} (hT : TabsOK T rec) :
    ∀ n j, j < T.N → T.KT j + n = 15 → P2prop rec j := by
  intro n
  induction n with
  | zero =>
    intro j hj hn
    refine step2 hT hj (fun t ht hkt => ?_)
    have := kt_le hT ht
    omega
  | succ m ihm =>
    intro j hj hn
    exact step2 hT hj (fun t ht hkt => ihm t ht (by omega))

lemma step1 {T : Tabs} {rec : ℕ → NodeRec} (hT : TabsOK T rec) {j : ℕ} (hj : j < T.N1)
    (ih : ∀ t, t < T.N1 → T.KT t = T.KT j + 1 → P1prop rec t) : P1prop rec j := by
  intro r C hH
  have hjN : j < T.N := lt_of_lt_of_le hj hT.n1_le
  have hF := commonChk_facts (nodeChk_common (hT.node_ok j hjN))
  by_cases hd : ∀ x ∈ C.img, x < 256 → x ∈ spanL (rec j).gens
  · exact claim2 hT (15 - T.KT j) j hjN (by have := kt_le hT hjN; omega) r C hH hd
  push_neg at hd
  obtain ⟨x, hx, hx8, hxH⟩ := hd
  have hx0 : x ≠ 0 := by rintro rfl; exact hxH (zero_mem_spanL _)
  obtain ⟨i, hi, hix⟩ := idx_of_mem hT C hx hx0
  have hp := hT.p1_ok j hj
  unfold p1Chk at hp
  rw [Bool.and_eq_true, Nat.beq_eq] at hp
  obtain ⟨hcand, hws⟩ := hp
  have hb : (cand1M T j (rec j)).testBit i = false := by rw [hcand]; exact Nat.zero_testBit i
  unfold cand1M ALLI at hb
  simp only [land_eq', Nat.testBit_land, testBit_xor_all _ 1167 _ hi] at hb
  have a1 : T.DIAGM.testBit i = true := hT.diag_ok i hi (hix ▸ hx8)
  have a2 : (T.NS j).testBit i = false := by
    cases h : (T.NS j).testBit i
    · rfl
    · exact absurd (hix ▸ hF.ns i h) hxH
  rw [a1, a2] at hb
  simp only [Bool.not_false, Bool.true_and, Bool.not_eq_false'] at hb
  rw [testBit_orMask, List.mem_map] at hb
  obtain ⟨w, hw, hwi⟩ := hb
  have hw' := (allL_iff _ _).1 hws w hw
  rw [Bool.and_eq_true, Nat.blt_eq, hwi, hix] at hw'
  obtain ⟨K, -, hkt, hHt, -⟩ := apply_wit hT hF C hH hx hxH hw'.2
  exact bound_conj C K (ih _ hw'.1 hkt r (C.conj K) hHt)

/-- **Phase 1.** -/
theorem claim1 {T : Tabs} {rec : ℕ → NodeRec} (hT : TabsOK T rec) :
    ∀ n j, j < T.N1 → T.KT j + n = 15 → P1prop rec j := by
  intro n
  induction n with
  | zero =>
    intro j hj hn
    refine step1 hT hj (fun t ht hkt => ?_)
    have := kt_le hT (lt_of_lt_of_le ht hT.n1_le)
    omega
  | succ m ihm =>
    intro j hj hn
    exact step1 hT hj (fun t ht hkt => ihm t ht (by omega))

/-- **Soundness of the certificate: every configuration satisfies the bound.** -/
theorem bound_of_tabsOK {T : Tabs} {rec : ℕ → NodeRec} (hT : TabsOK T rec) {r : ℕ}
    (C : Conf r) : Bound C := by
  have h0 := kt_le hT (lt_of_lt_of_le hT.start_pos hT.n1_le)
  refine claim1 hT (15 - T.KT 0) 0 hT.start_pos (by omega) r C ?_
  intro x hx
  rw [hT.start_gens] at hx
  rw [List.mem_singleton.1 hx]
  exact C.zero_mem

/-- **From the bound for configurations to `E8RankBound`.** -/
theorem e8RankBound_of_bound (h : ∀ (r : ℕ) (C : Conf r), Bound C) : R14.E8RankBound := by
  apply E8RankBound_iff_frame.2
  intro r L hL
  obtain ⟨C, hrange, hfix⟩ := exists_conf L hL
  rcases h r C with h1 | h1
  · rw [← Conf.card_range, hrange] at h1
    exact rank_le_nine_of_image_card_le_sixteen E8Data L h1
  · rw [← Conf.card_range, hrange, hfix] at h1
    have h2 := two_pow_le_rowFix_mul_image L
    exact (Nat.pow_le_pow_iff_right (by norm_num)).1 (h2.trans (by simpa using h1))

end R19
end B905.LatticeL
end

/-! ## from `B905L_R19_Tab` -/
section
/-!
# Round 19 (part 7): data representation for the certificate

Tables are stored as lists of big numbers (`tabRow`), node records as packed numbers that are
unpacked by `unpack` (`mkRec`), and the node checks are run chunk by chunk (`chunkChk`).
None of these representation details matter for soundness: `chunkChk_spec` turns a successful
chunk check into the node checks used by `TabsOK`.
-/

namespace B905.LatticeL
namespace R19

open R18

/-- Row `i` of a table stored in chunks of `per` rows of `W` bits each. -/
def tabRow (CH : List ℕ) (per W i : ℕ) : ℕ :=
  Nat.land (Nat.shiftRight (CH.getD (i / per) 0) (W * (i % per))) (2 ^ W - 1)

/-- The `n` fields of width `W` of a packed number. -/
def unpack (W x n : ℕ) : List ℕ :=
  (List.range n).map (fun k => Nat.land (Nat.shiftRight x (W * k)) (2 ^ W - 1))

/-- A node record from packed data. -/
def mkRec (gens : List ℕ) (gi si kind b1 b2 npl pl ncv cv nw wit nw1 wit1 : ℕ) : NodeRec where
  gens := gens
  gidx := unpack 11 gi gens.length
  sidx := unpack 11 si (2 ^ gens.length - 1)
  kind := kind
  b1 := b1
  b2 := b2
  pl := unpack 11 pl npl
  cover := unpack 11 cv ncv
  wit := unpack (53 + 11 * (gens.length + 1)) wit nw
  wit1 := unpack (53 + 11 * (gens.length + 1)) wit1 nw1

/-- The empty record. -/
def NodeRec.dflt : NodeRec := ⟨[], [], [], 0, 0, 0, [], [], [], []⟩

/-- The checks of one node. -/
def oneChk (T : Tabs) (j : ℕ) (R : NodeRec) : Bool :=
  nodeChk T j R && (!(Nat.blt j T.N1) || p1Chk T j R)

/-- The checks of a chunk of consecutive nodes starting at `base`. -/
def chunkChk (T : Tabs) (base : ℕ) (l : List NodeRec) : Bool :=
  List.rec (motive := fun _ => ℕ → Bool) (fun _ => true)
    (fun R _ ih b => oneChk T b R && ih (Nat.succ b)) l base

lemma chunkChk_cons (T : Tabs) (base : ℕ) (R : NodeRec) (l : List NodeRec) :
    chunkChk T base (R :: l) = (oneChk T base R && chunkChk T (base + 1) l) := rfl

lemma chunkChk_spec (T : Tabs) : ∀ (l : List NodeRec) (base : ℕ), chunkChk T base l = true →
    ∀ m, m < l.length → nodeChk T (base + m) (l.getD m NodeRec.dflt) = true ∧
      (base + m < T.N1 → p1Chk T (base + m) (l.getD m NodeRec.dflt) = true)
  | [], _, _, m, hm => absurd hm (Nat.not_lt_zero _)
  | R :: l, base, h, m, hm => by
    rw [chunkChk_cons, Bool.and_eq_true] at h
    cases m with
    | zero =>
      have h1 := h.1
      unfold oneChk at h1
      rw [Bool.and_eq_true, Bool.or_eq_true, Bool.not_eq_true'] at h1
      refine ⟨h1.1, fun hlt => ?_⟩
      rcases h1.2 with h2 | h2
      · have h3 : Nat.blt base T.N1 = true := Nat.blt_eq.symm ▸ (by simpa using hlt)
        rw [h3] at h2
        exact absurd h2 (by decide)
      · exact h2
    | succ m =>
      have := chunkChk_spec T l (base + 1) h.2 m (by simp at hm; omega)
      rw [show base + (m + 1) = base + 1 + m by omega]
      exact this

end R19
end B905.LatticeL
end

/-! ## from `B905L_R19_TFacts` -/
section
/-!
# Round 19 (part 10): kernel checks for the table facts, and their soundness

* `allR`: a bounded universal quantifier evaluated by the kernel;
* non-liftable pairs: `noPair_of_cert` (from the pair obstruction of Round 18), transport by
  conjugation (`noPair_conj`), and the row check `badRowChk` for the `BAD` table;
* the involution cover through binary search (`invChk`), the commuting table (`commRowChk`),
  the fibres (`fibChk`) and the diagonal mask (`diagChk`).
-/

open Matrix

namespace B905.LatticeL
namespace R19

open R13 R15 R17 R18

/-! ### Bounded quantifiers -/

/-- `f x` for all `x ∈ [a, a + n)`. -/
def allR (f : ℕ → Bool) (a n : ℕ) : Bool := Nat.rec true (fun i ih => f (a + i) && ih) n

lemma allR_spec {f : ℕ → Bool} {a : ℕ} : ∀ {n : ℕ}, allR f a n = true →
    ∀ x, a ≤ x → x < a + n → f x = true
  | 0, _, x, h1, h2 => absurd h2 (by omega)
  | n + 1, h, x, h1, h2 => by
    have h' : (f (a + n) && allR f a n) = true := h
    rw [Bool.and_eq_true] at h'
    by_cases hx : x = a + n
    · rw [hx]; exact h'.1
    · exact allR_spec h'.2 x h1 (by omega)

/-! ### Non-liftable pairs -/

lemma noPair_symm {e f : ℕ} (h : NoPair e f) : NoPair f e :=
  fun r C hf he => h r C he hf

lemma noPair_conj {e f : ℕ} (K : Conj) (h : NoPair (kap K.p K.pp e) (kap K.p K.pp f)) :
    NoPair e f := by
  intro r C he hf
  refine h r (C.conj K) ?_ ?_
  · rw [conj_img]; exact Finset.mem_image_of_mem _ he
  · rw [conj_img]; exact Finset.mem_image_of_mem _ hf

/-- The three conditions of the pair obstruction, as a decidable test. -/
def pairCertOK (e f : ℕ) (l1 l2 l3 : Fin 8 → ℤ) : Bool :=
  decide (l1 + Smat (codeOf e) *ᵥ l1 - l3 + Smat (codeOf f) *ᵥ l3 = 0) &&
    decide (l2 + Smat (codeOf f) *ᵥ l2 + l3 - Smat (codeOf e) *ᵥ l3 = 0) &&
    decide ((l1 ⬝ᵥ fSq E8Data.G (Smat (codeOf e)) + l2 ⬝ᵥ fSq E8Data.G (Smat (codeOf f)) +
      l3 ⬝ᵥ fCm E8Data.G (Smat (codeOf e)) (Smat (codeOf f))) % 2 = 1)

/-- **A certified pair does not lift.** -/
theorem noPair_of_cert {e f : ℕ} {l1 l2 l3 : Fin 8 → ℤ} (h : pairCertOK e f l1 l2 l3 = true) :
    NoPair e f := by
  intro r C he hf
  obtain ⟨a, rfl⟩ := C.mem_img.1 he
  obtain ⟨b, rfl⟩ := C.mem_img.1 hf
  unfold pairCertOK at h
  simp only [Bool.and_eq_true, decide_eq_true_eq] at h
  obtain ⟨⟨hA, hB⟩, hK⟩ := h
  rw [← C.S_eq a, ← C.S_eq b] at hA hB hK
  exact pair_obstruction C.L a b l1 l2 l3 hA hB hK

/-! ### The `BAD` rows -/

/-- Fields of a packed transport entry: partner index, representative, swap flag, conjugator
and its inverse. -/
def eJ (x : ℕ) : ℕ := Nat.land x 2047
def eR (x : ℕ) : ℕ := Nat.land (Nat.shiftRight x 11) 255
def eS (x : ℕ) : ℕ := Nat.land (Nat.shiftRight x 19) 1
def eP (x : ℕ) : ℕ := Nat.land (Nat.shiftRight x 20) 32767
def ePP (x : ℕ) : ℕ := Nat.land (Nat.shiftRight x 35) 32767

/-- A transport entry for the pair `(INV i, INV (eJ x))`. -/
def entryChk (INV RA RB : ℕ → ℕ) (NR i x : ℕ) : Bool :=
  Nat.blt (eR x) NR && conjChk (eP x) (ePP x) &&
    (Nat.beq (eS x) 0 && Nat.beq (kap (eP x) (ePP x) (INV i)) (RA (eR x)) &&
        Nat.beq (kap (eP x) (ePP x) (INV (eJ x))) (RB (eR x)) ||
      Nat.beq (kap (eP x) (ePP x) (INV i)) (RB (eR x)) &&
        Nat.beq (kap (eP x) (ePP x) (INV (eJ x))) (RA (eR x)))

/-- Row `i` of `BAD` is exactly the set of partners of the listed entries, all valid. -/
def badRowChk (T : Tabs) (RA RB : ℕ → ℕ) (NR i : ℕ) (l : List ℕ) : Bool :=
  Nat.beq (T.BAD i) (orMask (l.map eJ)) && allL (entryChk T.INV RA RB NR i) l

lemma conj_of_chk {p pp : ℕ} (h : conjChk p pp = true) :
    ∃ K : Conj, K.p = p ∧ K.pp = pp := by
  unfold conjChk at h
  simp only [Bool.and_eq_true, Nat.blt_eq, Nat.beq_eq] at h
  obtain ⟨⟨⟨⟨hp, hpp⟩, h1⟩, h2⟩, hpar⟩ := h
  exact ⟨⟨p, pp, hp, hpp, h1, h2, hpar⟩, rfl, rfl⟩

lemma entry_noPair {INV RA RB : ℕ → ℕ} {NR i x : ℕ}
    (hrep : ∀ k, k < NR → NoPair (RA k) (RB k)) (h : entryChk INV RA RB NR i x = true) :
    NoPair (INV i) (INV (eJ x)) := by
  unfold entryChk at h
  simp only [Bool.and_eq_true, Bool.or_eq_true, Nat.blt_eq, Nat.beq_eq] at h
  obtain ⟨⟨hr, hc⟩, h3⟩ := h
  obtain ⟨K, hKp, hKpp⟩ := conj_of_chk hc
  apply noPair_conj K
  rw [hKp, hKpp]
  rcases h3 with ⟨⟨-, h4⟩, h5⟩ | ⟨h4, h5⟩
  · rw [h4, h5]; exact hrep _ hr
  · rw [h4, h5]; exact noPair_symm (hrep _ hr)

lemma badRow_noPair {T : Tabs} {RA RB : ℕ → ℕ} {NR i : ℕ} {l : List ℕ}
    (hrep : ∀ k, k < NR → NoPair (RA k) (RB k)) (h : badRowChk T RA RB NR i l = true) :
    ∀ j, (T.BAD i).testBit j = true → NoPair (T.INV i) (T.INV j) := by
  intro j hj
  unfold badRowChk at h
  rw [Bool.and_eq_true, Nat.beq_eq] at h
  rw [h.1, testBit_orMask, List.mem_map] at hj
  obtain ⟨x, hx, rfl⟩ := hj
  exact entry_noPair hrep ((allL_iff _ _).1 h.2 x hx)

/-- Row checks for consecutive rows starting at `base`. -/
def badRowsChk (T : Tabs) (RA RB : ℕ → ℕ) (NR base : ℕ) (ls : List (List ℕ)) : Bool :=
  List.rec (motive := fun _ => ℕ → Bool) (fun _ => true)
    (fun l _ ih b => badRowChk T RA RB NR b l && ih (Nat.succ b)) ls base

lemma badRowsChk_spec (T : Tabs) (RA RB : ℕ → ℕ) (NR : ℕ) :
    ∀ (ls : List (List ℕ)) (base : ℕ), badRowsChk T RA RB NR base ls = true →
      ∀ i, base ≤ i → i < base + ls.length → ∃ l, badRowChk T RA RB NR i l = true
  | [], _, _, i, h1, h2 => absurd h2 (by simp; omega)
  | l :: ls, base, h, i, h1, h2 => by
    have h' : (badRowChk T RA RB NR base l && badRowsChk T RA RB NR (base + 1) ls) = true := h
    rw [Bool.and_eq_true] at h'
    by_cases hi : i = base
    · exact ⟨l, hi ▸ h'.1⟩
    · exact badRowsChk_spec T RA RB NR ls (base + 1) h'.2 i (by omega) (by simp at h2; omega)

/-! ### The involution cover, commuting table, fibres and diagonal mask -/

/-- Binary search for `x` in the increasing table `INV` on `[0, 1167)`. -/
def bsearch (INV : ℕ → ℕ) (x : ℕ) : ℕ :=
  (Nat.rec (motive := fun _ => ℕ → ℕ → ℕ) (fun lo _ => lo)
    (fun _ ih lo hi => cond (Nat.ble (INV ((lo + hi) / 2)) x) (ih ((lo + hi) / 2) hi)
      (ih lo ((lo + hi) / 2))) 11) 0 1167

/-- Every valid encoding in `[a, a + n)` is listed. -/
def invChk (INV : ℕ → ℕ) (a n : ℕ) : Bool :=
  allR (fun x => Nat.beq x 0 || !(Nat.beq (mulE x x) 0) || !(Nat.beq (par8 (x % 256)) 0) ||
    (Nat.blt (bsearch INV x) 1167 && Nat.beq (INV (bsearch INV x)) x)) a n

lemma invChk_spec {INV : ℕ → ℕ} {a n : ℕ} (h : invChk INV a n = true) :
    ∀ x, a ≤ x → x < a + n → x ≠ 0 → mulE x x = 0 → par8 (x % 256) = 0 →
      ∃ i, i < 1167 ∧ INV i = x := by
  intro x h1 h2 hx0 hxx hp
  have := allR_spec h x h1 h2
  simp only [Bool.or_eq_true, Bool.not_eq_true', Bool.and_eq_true, Nat.beq_eq, Nat.blt_eq] at this
  rcases this with ((h3 | h3) | h3) | h3
  · exact absurd h3 hx0
  · exact absurd hxx (Nat.ne_of_beq_eq_false h3)
  · exact absurd hp (Nat.ne_of_beq_eq_false h3)
  · exact ⟨_, h3.1, h3.2⟩

/-- Row `i` of `COMM` is all ones, or contains every commuting partner. -/
def commRowChk (T : Tabs) (i : ℕ) : Bool :=
  Nat.beq (T.COMM i) ALLI ||
    allR (fun j => !(Nat.beq (mulE (T.INV i) (T.INV j)) (mulE (T.INV j) (T.INV i))) ||
      tb (T.COMM i) j) 0 1167

lemma commRowChk_spec {T : Tabs} {i : ℕ} (h : commRowChk T i = true) :
    ∀ j, j < 1167 → mulE (T.INV i) (T.INV j) = mulE (T.INV j) (T.INV i) →
      (T.COMM i).testBit j = true := by
  intro j hj hc
  unfold commRowChk at h
  rw [Bool.or_eq_true, Nat.beq_eq] at h
  rcases h with h | h
  · rw [h]; unfold ALLI; exact testBit_ALLI hj
  · have := allR_spec h j (Nat.zero_le _) (by omega)
    rw [Bool.or_eq_true, Bool.not_eq_true', tb_eq] at this
    rcases this with h3 | h3
    · exact absurd hc (Nat.ne_of_beq_eq_false h3)
    · exact h3

/-- The fibre table is sound. -/
def fibChk (T : Tabs) : Bool :=
  allR (fun q => allR (fun i => !(tb (T.FIB q) i) || Nat.beq (Nat.shiftRight (T.INV i) 8) q) 0 1167)
    0 128

lemma fibChk_spec {T : Tabs} (h : fibChk T = true) :
    ∀ q i, q < 128 → i < 1167 → (T.FIB q).testBit i = true → T.INV i / 256 = q := by
  intro q i hq hi hb
  have := allR_spec (allR_spec h q (Nat.zero_le _) (by omega)) i (Nat.zero_le _) (by omega)
  rw [Bool.or_eq_true, Bool.not_eq_true', tb_eq, Nat.beq_eq] at this
  rcases this with h3 | h3
  · rw [hb] at h3; exact absurd h3 (by decide)
  · rw [← h3]; exact (Nat.shiftRight_eq_div_pow _ 8).symm

/-- The diagonal mask contains every diagonal involution. -/
def diagChk (T : Tabs) : Bool :=
  allR (fun i => !(Nat.blt (T.INV i) 256) || tb T.DIAGM i) 0 1167

lemma diagChk_spec {T : Tabs} (h : diagChk T = true) :
    ∀ i, i < 1167 → T.INV i < 256 → T.DIAGM.testBit i = true := by
  intro i hi h8
  have := allR_spec h i (Nat.zero_le _) (by omega)
  rw [Bool.or_eq_true, Bool.not_eq_true', tb_eq] at this
  rcases this with h3 | h3
  · have h4 : Nat.blt (T.INV i) 256 = true := Nat.blt_eq.mpr h8
    rw [h4] at h3; exact absurd h3 (by decide)
  · exact h3

end R19
end B905.LatticeL
end

/-! ## from `B905L_R19_Fx` -/
section
/-!
# Round 19 (part 11): fixed vectors mod 2 through bit matrices

An `8 × 8` matrix over `ZMod 2` is stored as a 64-bit number (`bm`), row `k` in bits
`8k … 8k+7`.  Multiplying a row vector (`encV`) by it is a xor of rows (`bvm`, `vecMul_bm`).
The mod-2 reductions of the matrices of the diagonal codes `m < 256` and of the permutation codes
`256 q` are checked against tables `MD`, `MQ` (`mdChk`, `mqChk`); together with the factorisation
`codeOf e = codeOf (e % 256) · codeOf (256 (e / 256))` this proves the `FX` table sound
(`fx_sound`).
-/

open Matrix

namespace B905.LatticeL
namespace R19

open R13 R15 R17 R18

/-! ### Bit matrices -/

def rowB (x k : ℕ) : ℕ := Nat.land (Nat.shiftRight x (8 * k)) 255

def pick (v x k : ℕ) : ℕ := cond (Nat.testBit v k) (rowB x k) 0

/-- Row vector times bit matrix. -/
def bvm (v x : ℕ) : ℕ :=
  Nat.xor (pick v x 0) (Nat.xor (pick v x 1) (Nat.xor (pick v x 2) (Nat.xor (pick v x 3)
    (Nat.xor (pick v x 4) (Nat.xor (pick v x 5) (Nat.xor (pick v x 6) (pick v x 7)))))))

/-- The matrix stored in a 64-bit number. -/
def bm (x : ℕ) : Matrix (Fin 8) (Fin 8) (ZMod 2) := fun k j => if x.testBit (8 * k + j) then 1 else 0

def xor8 (d : Fin 8 → Bool) : Bool :=
  xor (d 0) (xor (d 1) (xor (d 2) (xor (d 3) (xor (d 4) (xor (d 5) (xor (d 6) (d 7)))))))

lemma encV_testBit : ∀ (w : Fin 8 → ZMod 2) (j : Fin 8), (encV w).testBit j = decide (w j = 1) := by
  decide +kernel

lemma encV_testBit_ge (w : Fin 8 → ZMod 2) {j : ℕ} (hj : 8 ≤ j) : (encV w).testBit j = false :=
  Nat.testBit_eq_false_of_lt (lt_of_lt_of_le (encV_ok w).1
    (by calc (256 : ℕ) = 2 ^ 8 := rfl
          _ ≤ 2 ^ j := Nat.pow_le_pow_right (by norm_num) hj))

lemma testBit_rowB (x k j : ℕ) : (rowB x k).testBit j = (decide (j < 8) && x.testBit (8 * k + j)) := by
  unfold rowB
  rw [land_eq', shiftRight_eq', Nat.testBit_land, Nat.testBit_shiftRight,
    show (255 : ℕ) = 2 ^ 8 - 1 from rfl, Nat.testBit_two_pow_sub_one, Bool.and_comm]

lemma testBit_pick (v x k j : ℕ) :
    (pick v x k).testBit j = (v.testBit k && (decide (j < 8) && x.testBit (8 * k + j))) := by
  unfold pick
  cases v.testBit k
  · simp
  · simp [testBit_rowB]

lemma testBit_bvm (v x j : ℕ) : (bvm v x).testBit j =
    (decide (j < 8) && xor8 (fun k => v.testBit k && x.testBit (8 * k + j))) := by
  unfold bvm xor8
  simp only [xor_eq', Nat.testBit_xor, testBit_pick]
  by_cases hj : j < 8 <;> simp [hj]

lemma sum8 : ∀ d : Fin 8 → Bool,
    ((∑ k, if d k then (1 : ZMod 2) else 0) = 1) ↔ xor8 d = true := by
  decide +kernel

lemma mul_ite_bool : ∀ (a : ZMod 2) (b : Bool),
    a * (if b = true then 1 else 0) = if (decide (a = 1) && b) = true then 1 else 0 := by
  decide

lemma vecMul_bm (w : Fin 8 → ZMod 2) (x : ℕ) : encV (w ᵥ* bm x) = bvm (encV w) x := by
  apply Nat.eq_of_testBit_eq
  intro j
  by_cases hj : j < 8
  · rw [show j = ((⟨j, hj⟩ : Fin 8) : ℕ) from rfl, encV_testBit, testBit_bvm]
    have e1 : (w ᵥ* bm x) ⟨j, hj⟩ =
        ∑ k, if (decide (w k = 1) && x.testBit (8 * k + j)) = true then (1 : ZMod 2) else 0 := by
      simp only [vecMul, dotProduct, bm]
      refine Finset.sum_congr rfl (fun k _ => ?_)
      exact mul_ite_bool _ _
    rw [e1]
    have e3 : xor8 (fun k : Fin 8 => (encV w).testBit k && x.testBit (8 * k + j)) =
        xor8 (fun k : Fin 8 => decide (w k = 1) && x.testBit (8 * k + j)) := by
      congr 1; funext k; rw [encV_testBit]
    simp only [show decide ((⟨j, hj⟩ : Fin 8).val < 8) = true from decide_eq_true hj, Bool.true_and]
    rw [e3]
    by_cases hs : xor8 (fun k : Fin 8 => decide (w k = 1) && x.testBit (8 * k + j)) = true
    · rw [hs]; exact decide_eq_true ((sum8 _).2 hs)
    · rw [Bool.not_eq_true] at hs
      rw [hs]
      refine decide_eq_false (fun h => ?_)
      rw [sum8] at h
      rw [h] at hs
      exact absurd hs (by decide)
  · push_neg at hj
    rw [encV_testBit_ge _ hj, testBit_bvm]
    simp [show ¬ j < 8 by omega]

/-! ### Soundness of the `FX` table -/

/-- The mod-2 matrix of a diagonal code is `MD m`. -/
def mdChk (MD : ℕ → ℕ) (m : ℕ) : Bool :=
  !(Nat.beq (par8 m) 0) || decide (redZ2 (Smat (codeOf m)) = bm (MD m))

/-- The mod-2 matrix of a permutation code is `MQ q`. -/
def mqChk (MQ : ℕ → ℕ) (q : ℕ) : Bool := decide (redZ2 (Smat (codeOf (256 * q))) = bm (MQ q))

/-- Row `i` of `FX` contains every vector fixed by the mod-2 matrix of `INV i`. -/
def fxRowChk (T : Tabs) (MD MQ : ℕ → ℕ) (i : ℕ) : Bool :=
  allR (fun v => !(Nat.beq (bvm (bvm v (MD (T.INV i % 256))) (MQ (T.INV i / 256))) v) ||
    tb (T.FX i) v) 0 256

lemma repC_smat_self {c : ℕ} (hc : ValidC c) : RepC (Smat c) c := by
  obtain ⟨N, hN, -⟩ := intIso_of_valid hc
  rw [← repC_smat hN]; exact hN

lemma pb_zero_zero : pb 0 0 = 0 := by decide +kernel

lemma qm_zero_left_ok : allBelow 128 (fun b => Nat.beq (qm 0 b) b) = true := by decide +kernel

lemma mulE_split {e : ℕ} (he : e < 32768) : mulE (e % 256) (256 * (e / 256)) = e := by
  have h1 := mulE_mod (e % 256) (256 * (e / 256))
  have h2 := mulE_div (e % 256) (256 * (e / 256))
  rw [Nat.mod_mod, Nat.mul_mod_right, show e % 256 / 256 = 0 by omega, pb_zero_zero,
    Nat.xor_zero] at h1
  rw [show e % 256 / 256 = 0 by omega, show 256 * (e / 256) / 256 = e / 256 by omega,
    beq_true (allBelow_spec qm_zero_left_ok _ (by omega))] at h2
  omega

/-- **The `FX` table is sound.** -/
theorem fx_sound (T : Tabs) (MD MQ : ℕ → ℕ) (hmd : ∀ m, m < 256 → mdChk MD m = true)
    (hmq : ∀ q, q < 128 → mqChk MQ q = true) {i : ℕ} (hrow : fxRowChk T MD MQ i = true)
    {r : ℕ} (C : Conf r) (hi : T.INV i ∈ C.img) :
    ∀ w ∈ rowFix C.L, (T.FX i).testBit (encV w) = true := by
  intro w hw
  have he := C.img_lt hi
  have hp := C.par_zero hi
  obtain ⟨a, ha⟩ := C.mem_img.1 hi
  have hw' := (mem_rowFix _ _).1 hw a
  rw [C.S_eq a, ha] at hw'
  have hm8 : T.INV i % 256 < 256 := Nat.mod_lt _ (by norm_num)
  have hq8 : T.INV i / 256 < 128 := by omega
  have hm : RepC (Smat (codeOf (T.INV i % 256))) (codeOf (T.INV i % 256)) :=
    repC_smat_self (validC_codeOf (by omega) (by rw [Nat.mod_mod]; exact hp))
  have hq : RepC (Smat (codeOf (256 * (T.INV i / 256)))) (codeOf (256 * (T.INV i / 256))) :=
    repC_smat_self (validC_codeOf (by omega) (by rw [Nat.mul_mod_right]; rfl))
  have hprod := repC_mul hm hq
  rw [← codeOf_mulE _ _ (by omega) (by omega), mulE_split he] at hprod
  have hS := repC_unique (repC_smat_self (validC_codeOf he hp)) hprod
  have hMD := hmd _ hm8
  unfold mdChk at hMD
  rw [Bool.or_eq_true, Bool.not_eq_true'] at hMD
  have hpm : par8 (T.INV i % 256) = 0 := hp
  rcases hMD with h | h
  · rw [hpm] at h; exact absurd h (by decide)
  have hMQ := hmq _ hq8
  unfold mqChk at hMQ
  rw [decide_eq_true_eq] at h hMQ
  rw [hS, redZ2_mul, h, hMQ, ← Matrix.vecMul_vecMul] at hw'
  have hx := congrArg encV hw'
  rw [vecMul_bm, vecMul_bm] at hx
  have := allR_spec hrow (encV w) (Nat.zero_le _) (by have := (encV_ok w).1; omega)
  rw [Bool.or_eq_true, Bool.not_eq_true', tb_eq] at this
  rcases this with h3 | h3
  · rw [hx] at h3
    exact absurd h3 (by simp)
  · exact h3

end R19
end B905.LatticeL
end
```

## `B905L_R19_Main.lean`

```lean
import B905L_R19_Cert2
import B905L_R19_Cert3
import B905L_R19_Cert4
import B905L_R19_Cert5
import B905L_R19_Cert6
import B905L_R19_Cert7
import B905L_R19_Cert8

/-!
# Round 19 (part 12): assembly — `E8RankBound` holds

All table facts and node checks are combined into `TabsOK TT recOf`; soundness
(`bound_of_tabsOK`) and the reduction `e8RankBound_of_bound` give `R14.E8RankBound`.
(Generated by `scripts/R19/emit3.py`.)
-/

namespace B905.LatticeL
namespace R19

open R18

/-- All node chunks. -/
def ALLCH : List (List NodeRec) := [CH0, CH1, CH2, CH3, CH4, CH5, CH6, CH7, CH8, CH9, CH10, CH11, CH12, CH13, CH14, CH15, CH16, CH17, CH18, CH19, CH20, CH21, CH22, CH23, CH24, CH25, CH26, CH27, CH28, CH29, CH30, CH31, CH32, CH33, CH34, CH35, CH36, CH37, CH38, CH39, CH40, CH41, CH42, CH43, CH44, CH45, CH46, CH47, CH48, CH49, CH50, CH51, CH52, CH53, CH54, CH55, CH56, CH57, CH58, CH59, CH60, CH61, CH62, CH63, CH64, CH65, CH66, CH67, CH68, CH69, CH70, CH71, CH72, CH73, CH74, CH75, CH76, CH77, CH78, CH79, CH80, CH81, CH82, CH83, CH84, CH85, CH86, CH87, CH88, CH89, CH90, CH91, CH92, CH93, CH94, CH95, CH96, CH97, CH98, CH99, CH100, CH101, CH102, CH103]

/-- The node records. -/
def recOf (j : ℕ) : NodeRec := (ALLCH.getD (j / 32) []).getD (j % 32) NodeRec.dflt

theorem allch_ok : ∀ k, k < 104 → chunkChk TT (32 * k) (ALLCH.getD k []) = true ∧
    (ALLCH.getD k []).length = (if k < 103 then 32 else 5) := by
  intro k hk
  interval_cases k
  · exact ⟨chunk0_ok, rfl⟩
  · exact ⟨chunk1_ok, rfl⟩
  · exact ⟨chunk2_ok, rfl⟩
  · exact ⟨chunk3_ok, rfl⟩
  · exact ⟨chunk4_ok, rfl⟩
  · exact ⟨chunk5_ok, rfl⟩
  · exact ⟨chunk6_ok, rfl⟩
  · exact ⟨chunk7_ok, rfl⟩
  · exact ⟨chunk8_ok, rfl⟩
  · exact ⟨chunk9_ok, rfl⟩
  · exact ⟨chunk10_ok, rfl⟩
  · exact ⟨chunk11_ok, rfl⟩
  · exact ⟨chunk12_ok, rfl⟩
  · exact ⟨chunk13_ok, rfl⟩
  · exact ⟨chunk14_ok, rfl⟩
  · exact ⟨chunk15_ok, rfl⟩
  · exact ⟨chunk16_ok, rfl⟩
  · exact ⟨chunk17_ok, rfl⟩
  · exact ⟨chunk18_ok, rfl⟩
  · exact ⟨chunk19_ok, rfl⟩
  · exact ⟨chunk20_ok, rfl⟩
  · exact ⟨chunk21_ok, rfl⟩
  · exact ⟨chunk22_ok, rfl⟩
  · exact ⟨chunk23_ok, rfl⟩
  · exact ⟨chunk24_ok, rfl⟩
  · exact ⟨chunk25_ok, rfl⟩
  · exact ⟨chunk26_ok, rfl⟩
  · exact ⟨chunk27_ok, rfl⟩
  · exact ⟨chunk28_ok, rfl⟩
  · exact ⟨chunk29_ok, rfl⟩
  · exact ⟨chunk30_ok, rfl⟩
  · exact ⟨chunk31_ok, rfl⟩
  · exact ⟨chunk32_ok, rfl⟩
  · exact ⟨chunk33_ok, rfl⟩
  · exact ⟨chunk34_ok, rfl⟩
  · exact ⟨chunk35_ok, rfl⟩
  · exact ⟨chunk36_ok, rfl⟩
  · exact ⟨chunk37_ok, rfl⟩
  · exact ⟨chunk38_ok, rfl⟩
  · exact ⟨chunk39_ok, rfl⟩
  · exact ⟨chunk40_ok, rfl⟩
  · exact ⟨chunk41_ok, rfl⟩
  · exact ⟨chunk42_ok, rfl⟩
  · exact ⟨chunk43_ok, rfl⟩
  · exact ⟨chunk44_ok, rfl⟩
  · exact ⟨chunk45_ok, rfl⟩
  · exact ⟨chunk46_ok, rfl⟩
  · exact ⟨chunk47_ok, rfl⟩
  · exact ⟨chunk48_ok, rfl⟩
  · exact ⟨chunk49_ok, rfl⟩
  · exact ⟨chunk50_ok, rfl⟩
  · exact ⟨chunk51_ok, rfl⟩
  · exact ⟨chunk52_ok, rfl⟩
  · exact ⟨chunk53_ok, rfl⟩
  · exact ⟨chunk54_ok, rfl⟩
  · exact ⟨chunk55_ok, rfl⟩
  · exact ⟨chunk56_ok, rfl⟩
  · exact ⟨chunk57_ok, rfl⟩
  · exact ⟨chunk58_ok, rfl⟩
  · exact ⟨chunk59_ok, rfl⟩
  · exact ⟨chunk60_ok, rfl⟩
  · exact ⟨chunk61_ok, rfl⟩
  · exact ⟨chunk62_ok, rfl⟩
  · exact ⟨chunk63_ok, rfl⟩
  · exact ⟨chunk64_ok, rfl⟩
  · exact ⟨chunk65_ok, rfl⟩
  · exact ⟨chunk66_ok, rfl⟩
  · exact ⟨chunk67_ok, rfl⟩
  · exact ⟨chunk68_ok, rfl⟩
  · exact ⟨chunk69_ok, rfl⟩
  · exact ⟨chunk70_ok, rfl⟩
  · exact ⟨chunk71_ok, rfl⟩
  · exact ⟨chunk72_ok, rfl⟩
  · exact ⟨chunk73_ok, rfl⟩
  · exact ⟨chunk74_ok, rfl⟩
  · exact ⟨chunk75_ok, rfl⟩
  · exact ⟨chunk76_ok, rfl⟩
  · exact ⟨chunk77_ok, rfl⟩
  · exact ⟨chunk78_ok, rfl⟩
  · exact ⟨chunk79_ok, rfl⟩
  · exact ⟨chunk80_ok, rfl⟩
  · exact ⟨chunk81_ok, rfl⟩
  · exact ⟨chunk82_ok, rfl⟩
  · exact ⟨chunk83_ok, rfl⟩
  · exact ⟨chunk84_ok, rfl⟩
  · exact ⟨chunk85_ok, rfl⟩
  · exact ⟨chunk86_ok, rfl⟩
  · exact ⟨chunk87_ok, rfl⟩
  · exact ⟨chunk88_ok, rfl⟩
  · exact ⟨chunk89_ok, rfl⟩
  · exact ⟨chunk90_ok, rfl⟩
  · exact ⟨chunk91_ok, rfl⟩
  · exact ⟨chunk92_ok, rfl⟩
  · exact ⟨chunk93_ok, rfl⟩
  · exact ⟨chunk94_ok, rfl⟩
  · exact ⟨chunk95_ok, rfl⟩
  · exact ⟨chunk96_ok, rfl⟩
  · exact ⟨chunk97_ok, rfl⟩
  · exact ⟨chunk98_ok, rfl⟩
  · exact ⟨chunk99_ok, rfl⟩
  · exact ⟨chunk100_ok, rfl⟩
  · exact ⟨chunk101_ok, rfl⟩
  · exact ⟨chunk102_ok, rfl⟩
  · exact ⟨chunk103_ok, rfl⟩

lemma TT_N : TT.N = 3301 := rfl
lemma TT_N1 : TT.N1 = 704 := rfl

lemma rec_ok (j : ℕ) (hj : j < TT.N) : nodeChk TT j (recOf j) = true ∧
    (j < TT.N1 → p1Chk TT j (recOf j) = true) := by
  rw [TT_N] at hj
  obtain ⟨h1, h2⟩ := allch_ok (j / 32) (by omega)
  have hm : j % 32 < (ALLCH.getD (j / 32) []).length := by
    rw [h2]; split_ifs with h
    · exact Nat.mod_lt _ (by norm_num)
    · omega
  have := chunkChk_spec TT _ _ h1 (j % 32) hm
  rw [show 32 * (j / 32) + j % 32 = j by omega] at this
  exact this

theorem md_all : ∀ m, m < 256 → mdChk MDf m = true := by
    intro x hx
    by_cases h0 : x < 32
    · exact allR_spec md0_ok x (by omega) (by omega)
    by_cases h1 : x < 64
    · exact allR_spec md1_ok x (by omega) (by omega)
    by_cases h2 : x < 96
    · exact allR_spec md2_ok x (by omega) (by omega)
    by_cases h3 : x < 128
    · exact allR_spec md3_ok x (by omega) (by omega)
    by_cases h4 : x < 160
    · exact allR_spec md4_ok x (by omega) (by omega)
    by_cases h5 : x < 192
    · exact allR_spec md5_ok x (by omega) (by omega)
    by_cases h6 : x < 224
    · exact allR_spec md6_ok x (by omega) (by omega)
    exact allR_spec md7_ok x (by omega) (by omega)

theorem mq_all : ∀ q, q < 128 → mqChk MQf q = true := by
    intro x hx
    by_cases h0 : x < 16
    · exact allR_spec mq0_ok x (by omega) (by omega)
    by_cases h1 : x < 32
    · exact allR_spec mq1_ok x (by omega) (by omega)
    by_cases h2 : x < 48
    · exact allR_spec mq2_ok x (by omega) (by omega)
    by_cases h3 : x < 64
    · exact allR_spec mq3_ok x (by omega) (by omega)
    by_cases h4 : x < 80
    · exact allR_spec mq4_ok x (by omega) (by omega)
    by_cases h5 : x < 96
    · exact allR_spec mq5_ok x (by omega) (by omega)
    by_cases h6 : x < 112
    · exact allR_spec mq6_ok x (by omega) (by omega)
    exact allR_spec mq7_ok x (by omega) (by omega)

theorem fx_all : ∀ i, i < 1167 → fxRowChk TT MDf MQf i = true := by
    intro x hx
    by_cases h0 : x < 195
    · exact allR_spec fx0_ok x (by omega) (by omega)
    by_cases h1 : x < 390
    · exact allR_spec fx1_ok x (by omega) (by omega)
    by_cases h2 : x < 585
    · exact allR_spec fx2_ok x (by omega) (by omega)
    by_cases h3 : x < 780
    · exact allR_spec fx3_ok x (by omega) (by omega)
    by_cases h4 : x < 975
    · exact allR_spec fx4_ok x (by omega) (by omega)
    exact allR_spec fx5_ok x (by omega) (by omega)

theorem comm_all : ∀ i, i < 1167 → commRowChk TT i = true := by
    intro x hx
    by_cases h0 : x < 33
    · exact allR_spec comm0_ok x (by omega) (by omega)
    by_cases h1 : x < 65
    · exact allR_spec comm1_ok x (by omega) (by omega)
    by_cases h2 : x < 98
    · exact allR_spec comm2_ok x (by omega) (by omega)
    by_cases h3 : x < 436
    · exact allR_spec comm3_ok x (by omega) (by omega)
    by_cases h4 : x < 468
    · exact allR_spec comm4_ok x (by omega) (by omega)
    by_cases h5 : x < 505
    · exact allR_spec comm5_ok x (by omega) (by omega)
    by_cases h6 : x < 547
    · exact allR_spec comm6_ok x (by omega) (by omega)
    by_cases h7 : x < 581
    · exact allR_spec comm7_ok x (by omega) (by omega)
    by_cases h8 : x < 611
    · exact allR_spec comm8_ok x (by omega) (by omega)
    by_cases h9 : x < 643
    · exact allR_spec comm9_ok x (by omega) (by omega)
    by_cases h10 : x < 881
    · exact allR_spec comm10_ok x (by omega) (by omega)
    by_cases h11 : x < 927
    · exact allR_spec comm11_ok x (by omega) (by omega)
    by_cases h12 : x < 966
    · exact allR_spec comm12_ok x (by omega) (by omega)
    by_cases h13 : x < 1088
    · exact allR_spec comm13_ok x (by omega) (by omega)
    exact allR_spec comm14_ok x (by omega) (by omega)

theorem inv_all : ∀ x, x < 32768 → x ≠ 0 → mulE x x = 0 → par8 (x % 256) = 0 →
    ∃ i, i < 1167 ∧ TT.INV i = x := by
    intro x hx
    by_cases h0 : x < 8192
    · exact invChk_spec inv0_ok x (by omega) (by omega)
    by_cases h1 : x < 16384
    · exact invChk_spec inv1_ok x (by omega) (by omega)
    by_cases h2 : x < 24576
    · exact invChk_spec inv2_ok x (by omega) (by omega)
    exact invChk_spec inv3_ok x (by omega) (by omega)

theorem rep_all : ∀ k, k < NRp → NoPair (RAf k) (RBf k) := by
    intro x hx
    have hx' : x < 201 := hx
    by_cases h0 : x < 8
    · exact rep0_ok x (by omega) (by omega)
    by_cases h1 : x < 16
    · exact rep1_ok x (by omega) (by omega)
    by_cases h2 : x < 24
    · exact rep2_ok x (by omega) (by omega)
    by_cases h3 : x < 32
    · exact rep3_ok x (by omega) (by omega)
    by_cases h4 : x < 40
    · exact rep4_ok x (by omega) (by omega)
    by_cases h5 : x < 48
    · exact rep5_ok x (by omega) (by omega)
    by_cases h6 : x < 56
    · exact rep6_ok x (by omega) (by omega)
    by_cases h7 : x < 64
    · exact rep7_ok x (by omega) (by omega)
    by_cases h8 : x < 72
    · exact rep8_ok x (by omega) (by omega)
    by_cases h9 : x < 80
    · exact rep9_ok x (by omega) (by omega)
    by_cases h10 : x < 88
    · exact rep10_ok x (by omega) (by omega)
    by_cases h11 : x < 96
    · exact rep11_ok x (by omega) (by omega)
    by_cases h12 : x < 104
    · exact rep12_ok x (by omega) (by omega)
    by_cases h13 : x < 112
    · exact rep13_ok x (by omega) (by omega)
    by_cases h14 : x < 120
    · exact rep14_ok x (by omega) (by omega)
    by_cases h15 : x < 128
    · exact rep15_ok x (by omega) (by omega)
    by_cases h16 : x < 136
    · exact rep16_ok x (by omega) (by omega)
    by_cases h17 : x < 144
    · exact rep17_ok x (by omega) (by omega)
    by_cases h18 : x < 152
    · exact rep18_ok x (by omega) (by omega)
    by_cases h19 : x < 160
    · exact rep19_ok x (by omega) (by omega)
    by_cases h20 : x < 168
    · exact rep20_ok x (by omega) (by omega)
    by_cases h21 : x < 176
    · exact rep21_ok x (by omega) (by omega)
    by_cases h22 : x < 184
    · exact rep22_ok x (by omega) (by omega)
    by_cases h23 : x < 192
    · exact rep23_ok x (by omega) (by omega)
    by_cases h24 : x < 200
    · exact rep24_ok x (by omega) (by omega)
    exact rep25_ok x (by omega) (by omega)

theorem badrow_all : ∀ i, i < 1167 → ∃ l, badRowChk TT RAf RBf NRp i l = true := by
    intro x hx
    by_cases h0 : x < 195
    · exact badRowsChk_spec TT RAf RBf NRp _ _ bad0_ok x (by omega) (by rw [bad0_len]; omega)
    by_cases h1 : x < 390
    · exact badRowsChk_spec TT RAf RBf NRp _ _ bad1_ok x (by omega) (by rw [bad1_len]; omega)
    by_cases h2 : x < 585
    · exact badRowsChk_spec TT RAf RBf NRp _ _ bad2_ok x (by omega) (by rw [bad2_len]; omega)
    by_cases h3 : x < 780
    · exact badRowsChk_spec TT RAf RBf NRp _ _ bad3_ok x (by omega) (by rw [bad3_len]; omega)
    by_cases h4 : x < 975
    · exact badRowsChk_spec TT RAf RBf NRp _ _ bad4_ok x (by omega) (by rw [bad4_len]; omega)
    exact badRowsChk_spec TT RAf RBf NRp _ _ bad5_ok x (by omega) (by rw [bad5_len]; omega)

/-- **All table facts and node checks hold.** -/
theorem tabsOK_TT : TabsOK TT recOf where
  inv_cover := inv_all
  comm_ok i j hi hj hc := commRowChk_spec (comm_all i hi) j hj hc
  bad_ok i j hi _ hb := by
    obtain ⟨l, hl⟩ := badrow_all i hi
    exact badRow_noPair rep_all hl j hb
  fx_ok i hi r C hC := fx_sound TT MDf MQf md_all mq_all (fx_all i hi) C hC
  fib_ok := fibChk_spec fib_ok
  diag_ok := diagChk_spec diag_ok
  node_ok j hj := (rec_ok j hj).1
  p1_ok j hj := (rec_ok j (lt_of_lt_of_le hj (by rw [TT_N, TT_N1]; norm_num))).2 hj
  n1_le := by rw [TT_N, TT_N1]; norm_num
  start_gens := rfl
  start_pos := by rw [TT_N1]; norm_num

/-- **Every configuration satisfies the image bound.** -/
theorem bound_all {r : ℕ} (C : Conf r) : Bound C := bound_of_tabsOK tabsOK_TT C

/-- **`E8RankBound` holds**: every lifted action on an even unimodular Gram matrix of size `8`
has rank at most `9`. -/
theorem e8RankBound : R14.E8RankBound := e8RankBound_of_bound (fun _ C => bound_all C)

end R19
end B905.LatticeL
```

## `B905L_R19_Cor.lean`

```lean
import B905L_R19_Main
import B905L_R15_Assembly
import B905L_R15_Moved

/-!
# Round 19 (part 13): unconditional consequences of `E8RankBound`

The results of Rounds 14–15 that assumed `E8RankBound` now hold outright.
-/

namespace B905.LatticeL
namespace R19

open R13 R14 R15

/-- **Rank-9 bound on `E8`**: every lifted action on a rank-8 Gram matrix has `r ≤ 9`. -/
theorem rank_le_nine_E8 {r : ℕ} (Γ : GramData 8) (L : LiftedAction Γ.G r) : r ≤ 9 :=
  e8RankBound r Γ ⟨L⟩

/-- **Swap case of two blocks**: `r ≤ 10`. -/
theorem rank_le_ten_of_swap' (Γ : GramData (8 * 2)) (hG : R9.IsBlockGram8 Γ.G) {r : ℕ}
    (L : LiftedAction Γ.G r) (hswap : ∃ g, ¬ R9.IsBlockGram8 (L.S g)) : r ≤ 10 :=
  rank_le_ten_of_swap e8RankBound Γ hG L hswap

/-- **Block-preserving actions on `t` blocks**: `r ≤ 9 t`. -/
theorem rank_le_nine_mul_of_pres' (t r : ℕ) (Γ : GramData (8 * t)) (hG : R9.IsBlockGram8 Γ.G)
    (L : LiftedAction Γ.G r) (hpres : ∀ a, R9.IsBlockGram8 (L.S a)) : r ≤ 9 * t :=
  rank_le_nine_mul_of_pres e8RankBound t r Γ hG L hpres

/-- **Actions moving every block**: `r ≤ 5 t` (no type-zero hypothesis). -/
theorem rank_le_five_mul_of_moved' {t r : ℕ} (Γ : GramData (8 * t)) (hG : R9.IsBlockGram8 Γ.G)
    (L : LiftedAction Γ.G r) (hmov : ∀ i, ∃ a, sig hG L a i ≠ i) : r ≤ 5 * t :=
  rank_le_five_mul_of_moved e8RankBound Γ hG L hmov

/-- **Statement L on `t` rank-8 blocks reduces to the block-preserving case.** -/
theorem LHoldsOnBlocks8_of_blockPres (t : ℕ) (hBP : ∀ f, f ≤ t → BlockPresL f) :
    R9.LHoldsOnBlocks8 t :=
  LHoldsOnBlocks8_of_rankBound e8RankBound t hBP

/-- **Two blocks reduce to the block-preserving two-block case.** -/
theorem LHoldsOnBlocks8_two_of_blockPres
    (hBP : ∀ (r : ℕ) (Γ : GramData (8 * 2)), R9.IsBlockGram8 Γ.G →
      ∀ (L : LiftedAction Γ.G r) (F : FixedData L), (∀ a, a ≠ 0 → TypeZero F a) →
      (∀ a, R9.IsBlockGram8 (L.S a)) → 8 * r ≤ 5 * (8 * 2)) :
    R9.LHoldsOnBlocks8 2 :=
  LHoldsOnBlocks8_two_of_rankBound e8RankBound hBP

end R19
end B905.LatticeL
```
