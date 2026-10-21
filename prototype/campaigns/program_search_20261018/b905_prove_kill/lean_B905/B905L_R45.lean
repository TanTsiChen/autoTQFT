import B905L_R44

/-!
# Round 45: reduction to critical configurations, and the rank-one invariant `W_g`

Two structural facts used in the Round 45 analysis of the diagonal and non-diagonal cases.

**Part 1 (diagonal case).** For a configuration `X ≤ V4^ι` put
`eX X = dim X - dim (D_X + ⟨1⟩)` (`D_X = Dsp X`, the span of the supports) and let `nsupp X` be
the number of coordinates on which `X` is not identically zero. A configuration is *critical* if
no hyperplane `H < X` has a strictly smaller `D_H + ⟨1⟩`. Theorem `bound_of_critical`: for any
property `P` inherited by subspaces (e.g. type zero) and any constant `c`, if `c · eX X ≤ nsupp X`
holds for every critical `X` with `P X`, then it holds for every `X` with `P X`.
With `c = 8` this is the reduction of the conjectured bound `8e ≤ |supp|` (which gives `r ≤ 20`
on the three lattices) to critical configurations.

**Part 2 (non-diagonal case, rank one).** For an involutive coordinate permutation `σ` and a code
`C`, let `M_σ = {v | v + v ∘ σ ∈ C}` and `W_σ = M_σ^⊥`. Theorem `orth_Mσ_le`: `W_σ ≤ C^⊥` and every
vector of `W_σ` is `σ`-invariant. For a self-dual `C` this gives `W_σ ≤ C^σ`. Hence the invariant
`dim (W + C^σ) - dim C^σ` of the Round 40/41 crude bound is always `0` for a single involution,
and the crude bound is exactly `20 + t = 21` in rank one: it can never decide rank one by itself.
-/

open Module Finset
open B905.R40

namespace B905.R45

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-! ## Part 1: reduction to critical configurations -/

/-- The all-ones vector. -/
def oneV : ι → ZMod 2 := fun _ => 1

/-- `D_X + ⟨1⟩`. -/
def D1 (X : Submodule (ZMod 2) (ι → V4)) : Submodule (ZMod 2) (ι → ZMod 2) :=
  Dsp X ⊔ Submodule.span (ZMod 2) {oneV}

/-- The excess `e(X) = dim X - dim (D_X + ⟨1⟩)`. -/
noncomputable def eX (X : Submodule (ZMod 2) (ι → V4)) : ℤ :=
  (finrank (ZMod 2) X : ℤ) - finrank (ZMod 2) (D1 X)

open Classical in
/-- The number of coordinates on which `X` is not identically zero. -/
noncomputable def nsupp (X : Submodule (ZMod 2) (ι → V4)) : ℕ :=
  (univ.filter (fun i => ∃ x ∈ X, x i ≠ 0)).card

/-- `X` is critical: every hyperplane `H` of `X` has the same `D_H + ⟨1⟩`. -/
def Critical (X : Submodule (ZMod 2) (ι → V4)) : Prop :=
  ∀ H : Submodule (ZMod 2) (ι → V4), H ≤ X →
    finrank (ZMod 2) H + 1 = finrank (ZMod 2) X → D1 X ≤ D1 H

omit [Fintype ι] [DecidableEq ι] in
lemma Dsp_mono {H X : Submodule (ZMod 2) (ι → V4)} (h : H ≤ X) : Dsp H ≤ Dsp X :=
  Submodule.span_mono (Set.image_mono h)

omit [Fintype ι] [DecidableEq ι] in
lemma D1_mono {H X : Submodule (ZMod 2) (ι → V4)} (h : H ≤ X) : D1 H ≤ D1 X :=
  sup_le_sup_right (Dsp_mono h) _

lemma nsupp_mono {H X : Submodule (ZMod 2) (ι → V4)} (h : H ≤ X) : nsupp H ≤ nsupp X := by
  classical
  unfold nsupp
  apply card_le_card
  intro i
  simp only [mem_filter, mem_univ, true_and]
  rintro ⟨x, hx, hxi⟩
  exact ⟨x, h hx, hxi⟩

omit [DecidableEq ι] in
/-- A hyperplane whose `D + ⟨1⟩` is strictly smaller has excess at least `e(X)`. -/
lemma eX_le_of_hyperplane {H X : Submodule (ZMod 2) (ι → V4)} (hHX : H ≤ X)
    (hdim : finrank (ZMod 2) H + 1 = finrank (ZMod 2) X) (hD : ¬ D1 X ≤ D1 H) :
    eX X ≤ eX H := by
  have hlt : D1 H < D1 X := lt_of_le_of_ne (D1_mono hHX) (fun h => hD h.ge)
  have hfin : finrank (ZMod 2) (D1 H) < finrank (ZMod 2) (D1 X) :=
    Submodule.finrank_lt_finrank_of_lt hlt
  unfold eX
  omega

/-- **Reduction to critical configurations.** If `c · e(X) ≤ |supp X|` holds for all critical
configurations with a property `P` inherited by subspaces, it holds for all configurations
with `P`. -/
theorem bound_of_critical (P : Submodule (ZMod 2) (ι → V4) → Prop)
    (hP : ∀ X Y : Submodule (ZMod 2) (ι → V4), Y ≤ X → P X → P Y) (c : ℕ)
    (hcrit : ∀ X, P X → Critical X → (c : ℤ) * eX X ≤ nsupp X) :
    ∀ X, P X → (c : ℤ) * eX X ≤ nsupp X := by
  intro X
  induction h : finrank (ZMod 2) X using Nat.strong_induction_on generalizing X with
  | _ k ih =>
    intro hPX
    by_cases hc : Critical X
    · exact hcrit X hPX hc
    · unfold Critical at hc
      push_neg at hc
      obtain ⟨H, hHX, hdim, hD⟩ := hc
      have hH := ih (finrank (ZMod 2) H) (by omega) H rfl (hP X H hHX hPX)
      have he := eX_le_of_hyperplane hHX hdim hD
      have hs : (nsupp H : ℤ) ≤ nsupp X := by exact_mod_cast nsupp_mono hHX
      have hc0 : (0 : ℤ) ≤ c := by positivity
      calc (c : ℤ) * eX X ≤ c * eX H := mul_le_mul_of_nonneg_left he hc0
        _ ≤ nsupp H := hH
        _ ≤ nsupp X := hs

omit [Fintype ι] [DecidableEq ι] in
/-- In a critical configuration every hyperplane has excess exactly `e(X) - 1`. -/
theorem eX_hyperplane_of_critical {H X : Submodule (ZMod 2) (ι → V4)} (hX : Critical X)
    (hHX : H ≤ X) (hdim : finrank (ZMod 2) H + 1 = finrank (ZMod 2) X) :
    eX H = eX X - 1 := by
  have h1 := hX H hHX hdim
  have h2 := D1_mono hHX
  have heq : D1 H = D1 X := le_antisymm h2 h1
  unfold eX
  rw [heq]
  omega

/-! ## Part 2: the rank-one invariant `W_σ` -/

/-- The coordinate permutation action on `𝔽₂`-vectors. -/
def permV (σ : Equiv.Perm ι) (v : ι → ZMod 2) : ι → ZMod 2 := fun i => v (σ i)

/-- `M_σ = {v | v + v ∘ σ ∈ C}`. -/
def Mσ (σ : Equiv.Perm ι) (C : Submodule (ZMod 2) (ι → ZMod 2)) : Set (ι → ZMod 2) :=
  {v | v + permV σ v ∈ C}

/-- **`W_σ` is contained in `C^⊥` and is `σ`-invariant.** Here `σ` is an involution preserving
`C`, and `w` is orthogonal to every vector of `M_σ`. -/
theorem orth_Mσ_le (σ : Equiv.Perm ι) (hσ : ∀ i, σ (σ i) = i)
    (C : Submodule (ZMod 2) (ι → ZMod 2)) (hC : ∀ c ∈ C, permV σ c ∈ C)
    (w : ι → ZMod 2) (hw : ∀ v ∈ Mσ σ C, w ⬝ᵥ v = 0) :
    (∀ c ∈ C, w ⬝ᵥ c = 0) ∧ permV σ w = w := by
  refine ⟨fun c hc => hw c ?_, ?_⟩
  · show c + permV σ c ∈ C
    exact C.add_mem hc (hC c hc)
  · -- every `u + u ∘ σ` lies in `M_σ`
    have key : ∀ u, w ⬝ᵥ u = w ⬝ᵥ permV σ u := by
      intro u
      have hm : u + permV σ u ∈ Mσ σ C := by
        show (u + permV σ u) + permV σ (u + permV σ u) ∈ C
        have : (u + permV σ u) + permV σ (u + permV σ u) = 0 := by
          funext i
          simp only [Pi.add_apply, permV, hσ, Pi.zero_apply]
          have h2 : ∀ a b : ZMod 2, a + b + (b + a) = 0 := by decide
          exact h2 _ _
        rw [this]; exact C.zero_mem
      have := hw _ hm
      rw [dotProduct_add] at this
      have h2 : ∀ a b : ZMod 2, a + b = 0 → a = b := by decide
      exact h2 _ _ this
    funext i
    have := key (Pi.single i 1)
    have e1 : w ⬝ᵥ Pi.single i 1 = w i := by simp
    have e2 : w ⬝ᵥ permV σ (Pi.single i 1) = w (σ i) := by
      have : permV σ (Pi.single i (1 : ZMod 2)) = Pi.single (σ i) 1 := by
        funext j
        simp only [permV, Pi.single_apply]
        by_cases hj : j = σ i
        · subst hj; simp [hσ]
        · have : σ j ≠ i := fun h => hj (by rw [← h, hσ])
          simp [hj, this]
      rw [this]; simp
    show w (σ i) = w i
    rw [e1, e2] at this
    exact this.symm

/-! ## Part 3: certificate for the rank-one boundary case on `L1` (bit-mask data) -/

/-- Parity of `|a ∩ b|` for 32-bit masks. -/
def parB (a b : ℕ) : Bool := ((List.range 32).filter (fun p => (a &&& b).testBit p)).length % 2 == 1

/-- Image of a 32-bit mask under a coordinate permutation given as a list. -/
def permB (g : List ℕ) (v : ℕ) : ℕ :=
  (List.range 32).foldl (fun acc p => if v.testBit p then acc ||| (1 <<< g.getD p 0) else acc) 0

/-- A basis of the frame code of `L1 = (D20 D12)+` (Round 42 frame data, bit `p` = coordinate `p`). -/
def l1CodeBasis : List ℕ := [0xc0c0, 0xc3, 0xf, 0x33, 0xc0003, 0x3003, 0x30003, 0x303, 0xc03, 0xc0c00000, 0x33000000, 0x3055556, 0xc55556, 0x59500003, 0xc055556, 0x355556]

/-- Membership test for `C^⊥` (`= C`, the code being self-dual of dimension 16). -/
def inCperp (v : ℕ) : Bool := l1CodeBasis.all (fun b => !parB v b)

/-- The four octads of the `r = 20` octad configuration (`X = ⊕ V4·1_O`, `e = 4`). -/
def l1Octads : List ℕ := [2790260739, 199740, 799680, 1503707136]

/-- The three involutions `g ∈ Aut(C)` (swaps inside the pairs of one or two octads) for which the
crude rank-one bound for the octad configuration is exactly `21`. -/
def l1Invs : List (List ℕ) := [[0, 1, 3, 2, 5, 4, 6, 7, 8, 9, 11, 10, 12, 13, 14, 15, 17, 16, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31], [0, 1, 2, 3, 4, 5, 7, 6, 9, 8, 10, 11, 13, 12, 14, 15, 16, 17, 19, 18, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31], [0, 1, 3, 2, 5, 4, 7, 6, 9, 8, 11, 10, 13, 12, 14, 15, 17, 16, 19, 18, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31]]

/-- A basis of `span(octads)^⊥` (pairs inside an octad). -/
def octPairs : List ℕ := [0x3, 0x100001, 0x400001, 0x2000001, 0x4000001, 0x20000001, 0x80000001, 0xc, 0x14, 0x24, 0x404, 0x804, 0x10004, 0x20004, 0xc0, 0x140, 0x240, 0x1040, 0x2040, 0x40040, 0x80040, 0xc000, 0x204000, 0x804000, 0x1004000, 0x8004000, 0x10004000, 0x40004000]

/-- The code basis is self-orthogonal. -/
theorem l1Code_selforth : l1CodeBasis.all inCperp = true := by decide +kernel

/-- The octads lie in `C^⊥ = C`. -/
theorem l1Octads_mem : l1Octads.all inCperp = true := by decide +kernel

/-- The three involutions preserve the code (`C ↦ C^⊥ = C`). -/
theorem l1Invs_aut : l1Invs.all (fun g => l1CodeBasis.all (fun b => inCperp (permB g b))) = true := by
  decide +kernel

/-- `M_g ⊇ span(octads)^⊥`: for every basis vector `v` of `span(octads)^⊥`, `v + g v ∈ C`. Hence
`W_g = M_g^⊥ ≤ span(octads) = D_X + ⟨1⟩`, so the deduction `dim(D_X + 1 + W_g) - dim(D_X + 1)` in
the crude bound vanishes and that bound is `16 + t + e = 21`. -/
theorem l1Invs_M : l1Invs.all (fun g => octPairs.all (fun v => inCperp (v ^^^ permB g v))) = true := by
  decide +kernel

end B905.R45

