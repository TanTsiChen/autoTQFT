import B905L_R58_Coupling


/-!
# Round 58 (part A): an explicit type-zero action on `E₈` refuting two intermediate claims

An explicit lifted action of `F₂²` on the `E₈` Gram matrix (`E8Data`), all of whose nonzero
elements have type zero (for **every** choice of fixed-lattice data `F`):

* `k = (1,0)`: the toral element with `τ_k = (0,0,1,1,0,0,0,0)`;
* `g = (0,1)`: a lift of the **reflection** `s_α` in the simple root `α = e₀` (moved rank `1`);
* `k + g`.

Consequences (`e8_reflection_example`):

1. **A type-zero element with `S_a ≠ ±1` and moved rank `1`** (`trace S_g = 6`, so
   `c − d_g = 1`).  So "every type-zero image element with `S_a ≠ ±1` has moved rank `m_a ≥ 8`" is
   false (already in rank `8`, for a single reflection).
2. **The half-projector of `g` does not preserve the toral lattice** `M = {x : G x mod 2 ∈ τ(K)}`:
   `x = e₀ + e₁ ∈ M`, `(x + S_g x)/2 = e₁ ∉ M` (its norm is `2 ≢ 0 mod 4`).  So the half-projector
   invariance used in K11's maximal case (`dim K = c/2`) fails as soon as `dim K < c/2`; the
   coupling theorem `R58.halfProj_toral_mem_dual` (half-projectors map `M` into its 2-dual) is the
   correct replacement.
-/

open Matrix

namespace B905.LatticeL
namespace R58

open K11 R13 R15 R16 R20 R21 R33 R39 R57

variable {c r : ℕ}

/-! ### Generic type-zero criteria -/

/-- **Type zero of a toral element from its lattice vector**: if `S_k = 1`, `G v = τ_k` and
`4 ∣ ⟨v, v⟩`, then `k` has type zero (for any fixed-lattice data). -/
theorem typeZero_toral_of_vec (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (k : Fin r → ZMod 2) (hk : L.S k = 1) (v : Fin c → ℤ)
    (hv : Γ.G *ᵥ v = fun i => topBit (L.t k i)) (h4 : (4 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ v)) :
    TypeZero F k := by
  have hkfix : L.S k *ᵥ v = v := by rw [hk, Matrix.one_mulVec]
  have hkcong : ∀ x, L.S k *ᵥ x = x →
      (2 * (2 : ℤ)) ∣ 2 * (v ⬝ᵥ (Γ.G *ᵥ x)) - 2 * bitOf (phase L k x) := by
    intro x _
    have hph : phase L k x = 0 + 2 ^ r * (((v ⬝ᵥ (Γ.G *ᵥ x) : ℤ)) : ZMod (2 ^ (r + 1))) := by
      rw [phase_toral L k hk x, zero_add]
      congr 2
      rw [← hv, inner_comm, dotProduct_comm]
    obtain ⟨q, hq⟩ := bitOf_add_two_pow_mul (0 : ZMod (2 ^ (r + 1))) (Or.inl rfl)
      (v ⬝ᵥ (Γ.G *ᵥ x))
    rw [← hph, bitOf_zero', sub_zero] at hq
    exact ⟨-q, by linear_combination (-2 : ℤ) * hq⟩
  rw [(shift_typeZero Γ L F k v 2 (by norm_num) hkfix hkcong).1]
  have hdk : (F.d k : ℤ) = c := by
    have := two_d_eq L F k
    rw [hk, Matrix.trace_one, Fintype.card_fin] at this
    linarith
  rw [hdk, sub_self, mul_zero, zero_add]
  obtain ⟨m, hm⟩ := h4
  exact ⟨m, by rw [hm]; ring⟩

lemma phase_zero_vec' (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2) :
    phase L a 0 = 0 := by
  have h := phase_add Γ L a 0 0
  rw [add_zero, zero_dotProduct, Int.cast_zero, mul_zero, add_zero] at h
  have h2 : phase L a 0 + phase L a 0 - phase L a 0 = phase L a 0 - phase L a 0 := by
    rw [← h]
  simpa using h2

/-- The set of fixed vectors on which a shift `w / N` satisfies the congruence of
`R33.shift_typeZero` is an additive subgroup. -/
def congSub (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2) (w : Fin c → ℤ)
    (N : ℤ) : AddSubgroup (Fin c → ℤ) where
  carrier := {x | L.S a *ᵥ x = x ∧ (2 * N) ∣ 2 * (w ⬝ᵥ (Γ.G *ᵥ x)) - N * bitOf (phase L a x)}
  zero_mem' := by
    refine ⟨Matrix.mulVec_zero _, ?_⟩
    rw [phase_zero_vec' Γ L a, bitOf_zero', Matrix.mulVec_zero, dotProduct_zero]; simp
  add_mem' := by
    rintro x y ⟨hx, ⟨p, hp⟩⟩ ⟨hy, ⟨q, hq⟩⟩
    refine ⟨by rw [Matrix.mulVec_add, hx, hy], ?_⟩
    obtain ⟨j, hj⟩ := bitOf_phase_add_fixed Γ L a x y hx hy
    refine ⟨p + q - j, ?_⟩
    rw [Matrix.mulVec_add, dotProduct_add]
    linear_combination hp + hq - N * hj
  neg_mem' := by
    rintro x ⟨hx, ⟨p, hp⟩⟩
    have hnx : L.S a *ᵥ (-x) = -x := by rw [Matrix.mulVec_neg, hx]
    refine ⟨hnx, ?_⟩
    obtain ⟨j, hj⟩ := bitOf_phase_add_fixed Γ L a x (-x) hx hnx
    rw [add_neg_cancel, phase_zero_vec' Γ L a, bitOf_zero'] at hj
    refine ⟨-p + j, ?_⟩
    rw [Matrix.mulVec_neg, dotProduct_neg]
    linear_combination -hp + N * hj

/-- **Type zero from a shift checked on a spanning set of the fixed lattice.** -/
theorem typeZero_of_spanning_shift (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) (w : Fin c → ℤ) (N : ℤ) (hN : N ≠ 0) (hfix : L.S a *ᵥ w = w)
    {d : ℕ} (cv : Fin d → Fin c → ℤ) (hcv : ∀ j, cv j ∈ congSub Γ L a w N)
    (hspan : ∀ x, L.S a *ᵥ x = x → ∃ y : Fin d → ℤ, x = ∑ j, y j • cv j)
    (hdiv : ∀ e : ℤ, 2 * e = c + (L.S a).trace →
      8 * N ^ 2 ∣ N ^ 2 * ((c : ℤ) - e) + 8 * (w ⬝ᵥ (Γ.G *ᵥ w))) :
    TypeZero F a := by
  have hcong : ∀ x, L.S a *ᵥ x = x →
      (2 * N) ∣ 2 * (w ⬝ᵥ (Γ.G *ᵥ x)) - N * bitOf (phase L a x) := by
    intro x hx
    obtain ⟨y, rfl⟩ := hspan x hx
    have hmem : (∑ j, y j • cv j) ∈ congSub Γ L a w N :=
      AddSubgroup.sum_mem _ (fun j _ => AddSubgroup.zsmul_mem _ (hcv j) (y j))
    exact hmem.2
  rw [(shift_typeZero Γ L F a w N hN hfix hcong).1]
  exact hdiv _ (two_d_eq L F a)

/-! ### The explicit action -/

/-- The reflection of `E₈` in the simple root `e₀`: `x ↦ x − ⟨e₀, x⟩ e₀`. -/
def Sref : Matrix (Fin 8) (Fin 8) ℤ :=
  !![-1, 0, 1, 0, 0, 0, 0, 0;
     0, 1, 0, 0, 0, 0, 0, 0;
     0, 0, 1, 0, 0, 0, 0, 0;
     0, 0, 0, 1, 0, 0, 0, 0;
     0, 0, 0, 0, 1, 0, 0, 0;
     0, 0, 0, 0, 0, 1, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     0, 0, 0, 0, 0, 0, 0, 1]

/-- Phases (in `ℤ/8`, `r = 2`). -/
def tK : Fin 8 → ZMod (2 ^ (2 + 1)) := ![0, 0, 4, 4, 0, 0, 0, 0]
def tG : Fin 8 → ZMod (2 ^ (2 + 1)) := ![4, 4, 0, 0, 4, 0, 4, 4]
def tKG : Fin 8 → ZMod (2 ^ (2 + 1)) := ![4, 4, 4, 4, 4, 0, 4, 4]

def S2 (x : Fin 2 → ZMod 2) : Matrix (Fin 8) (Fin 8) ℤ := if x 1 = 0 then 1 else Sref

def t2 (x : Fin 2 → ZMod 2) : Fin 8 → ZMod (2 ^ (2 + 1)) :=
  if x 0 = 0 then (if x 1 = 0 then 0 else tG) else (if x 1 = 0 then tK else tKG)

lemma S2_isometry : ∀ a, (S2 a)ᵀ * E8Data.G * S2 a = E8Data.G := by decide +kernel

lemma S2_add : ∀ a b, S2 (a + b) = S2 a * S2 b := by decide +kernel

lemma t2_cocycle : ∀ a b i, t2 (a + b) i =
    t2 b i + ∑ j, t2 a j * ((S2 b j i : ℤ) : ZMod (2 ^ (2 + 1))) +
      (2 ^ 2 : ZMod (2 ^ (2 + 1))) * (((Fbit E8Data.G (S2 a) (fun k => S2 b k i)).val : ℕ) :
        ZMod (2 ^ (2 + 1))) := by decide +kernel

lemma S2_faithful : ∀ a, S2 a = 1 → t2 a = 0 → a = 0 := by decide +kernel

/-- **The explicit lifted action** of `F₂²` on `E₈`: a toral element and a lift of a reflection. -/
def reflAction : LiftedAction E8Data.G 2 where
  S := S2
  t := t2
  S_zero := by decide
  t_zero := by decide
  isometry := S2_isometry
  S_add := S2_add
  cocycle := t2_cocycle
  faithful := S2_faithful

/-! ### Type zero of every nonzero element -/

/-- A `ℤ`-basis of the fixed lattice of `Sref` (`x₂ = 2 x₀`): `e₁, e₀ + 2e₂, e₃, …, e₇`. -/
def cvRef : Matrix (Fin 7) (Fin 8) ℤ :=
  !![0, 1, 0, 0, 0, 0, 0, 0;
     1, 0, 2, 0, 0, 0, 0, 0;
     0, 0, 0, 1, 0, 0, 0, 0;
     0, 0, 0, 0, 1, 0, 0, 0;
     0, 0, 0, 0, 0, 1, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     0, 0, 0, 0, 0, 0, 0, 1]

lemma cvRef_span (x : Fin 8 → ℤ) (hx : Sref *ᵥ x = x) :
    ∃ y : Fin 7 → ℤ, x = ∑ j, y j • cvRef j := by
  have h0 := congrFun hx 0
  simp [Sref, Matrix.mulVec, dotProduct, Fin.sum_univ_eight] at h0
  refine ⟨![x 1, x 0, x 3, x 4, x 5, x 6, x 7], ?_⟩
  funext i
  fin_cases i <;> (simp [cvRef, Fin.sum_univ_seven]; try linarith)

def vK : Fin 8 → ℤ := ![17, 25, 34, 50, 40, 30, 20, 10]
def wG : Fin 8 → ℤ := ![45, 68, 90, 134, 110, 84, 58, 30]
def wKG : Fin 8 → ℤ := ![65, 98, 130, 194, 158, 120, 82, 42]

lemma Sref_trace : Sref.trace = 6 := by decide +kernel

lemma vK_spec : E8Data.G *ᵥ vK = fun i => topBit (reflAction.t ![1, 0] i) := by decide +kernel

lemma vK_norm : (4 : ℤ) ∣ vK ⬝ᵥ (E8Data.G *ᵥ vK) := by decide +kernel

lemma wG_fixed : reflAction.S ![0, 1] *ᵥ wG = wG := by decide +kernel

lemma wKG_fixed : reflAction.S ![1, 1] *ᵥ wKG = wKG := by decide +kernel

lemma wG_cong : ∀ j, (2 * 4 : ℤ) ∣ 2 * (wG ⬝ᵥ (E8Data.G *ᵥ cvRef j)) -
    4 * bitOf (phase reflAction ![0, 1] (cvRef j)) := by decide +kernel

lemma wKG_cong : ∀ j, (2 * 4 : ℤ) ∣ 2 * (wKG ⬝ᵥ (E8Data.G *ᵥ cvRef j)) -
    4 * bitOf (phase reflAction ![1, 1] (cvRef j)) := by decide +kernel

lemma cvRef_fixed_G : ∀ j, reflAction.S ![0, 1] *ᵥ cvRef j = cvRef j := by
  intro j; fin_cases j <;> decide +kernel

lemma cvRef_fixed_KG : ∀ j, reflAction.S ![1, 1] *ᵥ cvRef j = cvRef j := by
  intro j; fin_cases j <;> decide +kernel

lemma wG_norm : wG ⬝ᵥ (E8Data.G *ᵥ wG) = 622 := by decide +kernel

lemma wKG_norm : wKG ⬝ᵥ (E8Data.G *ᵥ wKG) = 1278 := by decide +kernel

lemma reflAction_S_G : reflAction.S ![0, 1] = Sref := by decide +kernel

lemma reflAction_S_KG : reflAction.S ![1, 1] = Sref := by decide +kernel

lemma reflAction_S_K : reflAction.S ![1, 0] = 1 := by decide +kernel

lemma nonzero_cases (a : Fin 2 → ZMod 2) (ha : a ≠ 0) :
    a = ![1, 0] ∨ a = ![0, 1] ∨ a = ![1, 1] := by
  revert a; decide

theorem reflAction_typeZero (F : FixedData reflAction) (a : Fin 2 → ZMod 2) (ha : a ≠ 0) :
    TypeZero F a := by
  rcases nonzero_cases a ha with rfl | rfl | rfl
  · exact typeZero_toral_of_vec E8Data reflAction F _ reflAction_S_K vK vK_spec vK_norm
  · refine typeZero_of_spanning_shift E8Data reflAction F _ wG 4 (by norm_num) wG_fixed cvRef
      (fun j => ⟨cvRef_fixed_G j, wG_cong j⟩) (fun x hx => cvRef_span x
        (by rw [← reflAction_S_G]; exact hx)) ?_
    intro e he
    rw [reflAction_S_G, Sref_trace] at he
    have he7 : e = 7 := by push_cast at he; omega
    subst he7
    rw [wG_norm]; norm_num
  · refine typeZero_of_spanning_shift E8Data reflAction F _ wKG 4 (by norm_num) wKG_fixed cvRef
      (fun j => ⟨cvRef_fixed_KG j, wKG_cong j⟩) (fun x hx => cvRef_span x
        (by rw [← reflAction_S_KG]; exact hx)) ?_
    intro e he
    rw [reflAction_S_KG, Sref_trace] at he
    have he7 : e = 7 := by push_cast at he; omega
    subst he7
    rw [wKG_norm]; norm_num

/-- `x = e₀ + e₁` and its half-projector image `p = e₁` under `g`. -/
def xEx : Fin 8 → ℤ := ![1, 1, 0, 0, 0, 0, 0, 0]
def pEx : Fin 8 → ℤ := ![0, 1, 0, 0, 0, 0, 0, 0]

lemma xEx_half : xEx + reflAction.S ![0, 1] *ᵥ xEx = (2 : ℤ) • pEx := by decide +kernel

lemma xEx_mem : xEx ∈ toralLattice E8Data reflAction := by
  show _ ∈ R39.toralSub reflAction
  rw [R39.mem_toralSub]
  exact ⟨![1, 0], reflAction_S_K, by decide +kernel⟩

lemma pEx_not_mem : pEx ∉ toralLattice E8Data reflAction := by
  show ¬ (_ ∈ R39.toralSub reflAction)
  rw [R39.mem_toralSub]
  decide +kernel

lemma pEx_norm : pEx ⬝ᵥ (E8Data.G *ᵥ pEx) = 2 := by decide +kernel

/-- **The `E₈` reflection example.** The explicit lifted action `reflAction` of `F₂²` on `E₈`:
1. every nonzero element has type zero, for every choice of fixed-lattice data;
2. the image element `g = (0,1)` acts by a reflection: `S_g ≠ ±1` and `trace S_g = 6`
   (moved rank `1`);
3. its half-projector does not preserve the toral lattice: `x = e₀ + e₁ ∈ M`,
   `x + S_g x = 2 e₁`, but `e₁ ∉ M` (and `⟨e₁, e₁⟩ = 2`). -/
theorem e8_reflection_example :
    (∀ F : FixedData reflAction, ∀ a, a ≠ 0 → TypeZero F a) ∧
    reflAction.S ![0, 1] ≠ 1 ∧ reflAction.S ![0, 1] ≠ -1 ∧
    (reflAction.S ![0, 1]).trace = 6 ∧
    xEx ∈ toralLattice E8Data reflAction ∧
    xEx + reflAction.S ![0, 1] *ᵥ xEx = (2 : ℤ) • pEx ∧
    pEx ∉ toralLattice E8Data reflAction ∧ pEx ⬝ᵥ (E8Data.G *ᵥ pEx) = 2 := by
  refine ⟨reflAction_typeZero, ?_, ?_, ?_, xEx_mem, xEx_half, pEx_not_mem, pEx_norm⟩
  · rw [reflAction_S_G]; decide +kernel
  · rw [reflAction_S_G]; decide +kernel
  · rw [reflAction_S_G, Sref_trace]

end R58
end B905.LatticeL
