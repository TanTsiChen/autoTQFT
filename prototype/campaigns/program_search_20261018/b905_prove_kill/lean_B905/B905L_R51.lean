import B905L_R50

/-!
# Round 51: pair defects in the pair-irreducible remaining class, and `F₄`-linear configurations

Setting as in Rounds 45–50 (`X ≤ V4^ι`, `Dsp X` the span of the supports, `eXs X = dim X - dim Dsp X`,
atoms = classes of coordinates with the same kernel).

Main results.

* `finrank_KerPair_add_four`: in a critical* configuration the pair kernel of two non-zero atoms
  with different kernels has codimension `4`.
* `nsupp_KerPair_add_atomWt`: passing to the pair kernel removes at least the two atoms from the
  support.
* `rc2_pair_defect` (**pair defects in `RemainingClass2`**): for two non-zero atoms `p, q` with
  different kernels, the *pair defect* `δ = dim Dsp X - dim Dsp (Ker X p ⊓ Ker X q)` is at most `3`,
  and `δ = 3` forces `atomWt X p + atomWt X q < 8`.
* `rc2_pair_defect_le_two`: if both atom weights are divisible by `4`, then `δ ≤ 2`.
* `criticalS_of_Tall_closed`: an `F₄`-linear configuration (closed under the coordinatewise
  order-three map `T`) is critical*.
-/

open Module Finset
open B905.R40 B905.R43 B905.R44 B905.R45 B905.R47 B905.R48 B905.R49 B905.R50

namespace B905.R51

section PairDefect

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

omit [Fintype ι] [DecidableEq ι] in
/-- The pair kernel is the kernel of `q` inside the kernel of `p`. -/
lemma KerPair_eq_Ker_Ker (X : Submodule (ZMod 2) (ι → V4)) (p q : ι) :
    KerPair X p q = Ker (Ker X p) q := by
  ext x
  simp only [KerPair, Submodule.mem_inf, mem_Ker]
  tauto

omit [Fintype ι] [DecidableEq ι] in
/-- The kernel of `r` inside `Ker X p` is `Ker X p ⊓ Ker X r`. -/
lemma Ker_Ker_eq (X : Submodule (ZMod 2) (ι → V4)) (p r : ι) :
    Ker (Ker X p) r = Ker X p ⊓ Ker X r := by
  ext x
  simp only [Submodule.mem_inf, mem_Ker]
  tauto

omit [DecidableEq ι] in
/-- In a critical* configuration, the pair kernel of two non-zero atoms with different kernels
has codimension `4`. -/
lemma finrank_KerPair_add_four {X : Submodule (ZMod 2) (ι → V4)} (hX : CriticalS X) {p q : ι}
    (hp : ∃ x ∈ X, x p ≠ 0) (hq : ∃ x ∈ X, x q ≠ 0) (hne : Ker X p ≠ Ker X q) :
    finrank (ZMod 2) (KerPair X p q) + 4 = finrank (ZMod 2) X := by
  have hsup : Ker X p ⊔ Ker X q = X := (criticalS_transversal hX p q).resolve_left hne
  have h := Submodule.finrank_sup_add_finrank_inf_eq (Ker X p) (Ker X q)
  rw [hsup] at h
  have h1 := finrank_Ker_add_two hX p hp
  have h2 := finrank_Ker_add_two hX q hq
  unfold KerPair
  omega

omit [DecidableEq ι] in
/-- In a critical* configuration, a non-zero coordinate `q` whose kernel differs from that of `p`
is still non-zero on `Ker X p`. -/
lemma exists_Ker_ne_zero {X : Submodule (ZMod 2) (ι → V4)} (hX : CriticalS X) {p q : ι}
    (hq : ∃ x ∈ X, x q ≠ 0) (hne : Ker X p ≠ Ker X q) : ∃ y ∈ Ker X p, y q ≠ 0 := by
  obtain ⟨y, hy, hyq⟩ := criticalS_disjoint_lines hX p q hq hne (1, 0)
  exact ⟨y, hy, by rw [hyq]; decide⟩

omit [DecidableEq ι] in
/-- The atom of `q` in `X` is contained in the atom of `q` in `Ker X p`. -/
lemma atomWt_le_atomWt_Ker (X : Submodule (ZMod 2) (ι → V4)) (p q : ι) :
    atomWt X q ≤ atomWt (Ker X p) q := by
  classical
  unfold atomWt
  apply card_le_card
  intro r hr
  simp only [mem_filter, mem_univ, true_and] at hr ⊢
  rw [Ker_Ker_eq, Ker_Ker_eq, hr]

/-- Passing to the pair kernel removes at least the two atoms of `p` and `q` from the support. -/
lemma nsupp_KerPair_add_atomWt {X : Submodule (ZMod 2) (ι → V4)} (hX : CriticalS X) {p q : ι}
    (hp : ∃ x ∈ X, x p ≠ 0) (hq : ∃ x ∈ X, x q ≠ 0) (hne : Ker X p ≠ Ker X q) :
    nsupp (KerPair X p q) + atomWt X p + atomWt X q ≤ nsupp X := by
  have h1 := nsupp_Ker_add_atomWt X p hp
  have hq' := exists_Ker_ne_zero hX hq hne
  obtain ⟨y, hy, hyq⟩ := hq'
  have h2 := nsupp_Ker_add_atomWt (Ker X p) q ⟨y, hy, hyq⟩
  have h3 := atomWt_le_atomWt_Ker X p q
  rw [← KerPair_eq_Ker_Ker] at h2
  omega

omit [DecidableEq ι] in
lemma one_le_atomWt (X : Submodule (ZMod 2) (ι → V4)) (p : ι) : 1 ≤ atomWt X p := by
  classical
  unfold atomWt
  apply Finset.card_pos.2
  exact ⟨p, by simp⟩

/-- **Pair defects in the pair-irreducible remaining class.** For two non-zero atoms `p, q` with
different kernels of a configuration in `RemainingClass2`, the pair defect
`dim Dsp X - dim Dsp (Ker X p ⊓ Ker X q)` is at most `3`, and if it equals `3` then the two atoms
together have fewer than `8` coordinates. -/
theorem rc2_pair_defect {X : Submodule (ZMod 2) (ι → V4)} (hR : RemainingClass2 X) {p q : ι}
    (hp : ∃ x ∈ X, x p ≠ 0) (hq : ∃ x ∈ X, x q ≠ 0) (hne : Ker X p ≠ Ker X q) :
    finrank (ZMod 2) (Dsp X) ≤ finrank (ZMod 2) (Dsp (KerPair X p q)) + 3 ∧
      (finrank (ZMod 2) (Dsp X) = finrank (ZMod 2) (Dsp (KerPair X p q)) + 3 →
        atomWt X p + atomWt X q < 8) := by
  have hX : CriticalS X := hR.1.1
  have hstep := hR.2 p q hp hq hne
  have hdim := finrank_KerPair_add_four hX hp hq hne
  have hns := nsupp_KerPair_add_atomWt hX hp hq hne
  have hwp := one_le_atomWt X p
  have hwq := one_le_atomWt X q
  have hDle : finrank (ZMod 2) (Dsp (KerPair X p q)) ≤ finrank (ZMod 2) (Dsp X) :=
    Submodule.finrank_mono (Dsp_mono inf_le_left |>.trans (Dsp_mono (Ker_le X p)))
  unfold eXs at hstep
  have hdimZ : (finrank (ZMod 2) (KerPair X p q) : ℤ) + 4 = finrank (ZMod 2) X := by
    exact_mod_cast hdim
  have hnsZ : (nsupp (KerPair X p q) : ℤ) + atomWt X p + atomWt X q ≤ nsupp X := by
    exact_mod_cast hns
  have hwpZ : (1 : ℤ) ≤ atomWt X p := by exact_mod_cast hwp
  have hwqZ : (1 : ℤ) ≤ atomWt X q := by exact_mod_cast hwq
  have hDleZ : (finrank (ZMod 2) (Dsp (KerPair X p q)) : ℤ) ≤ finrank (ZMod 2) (Dsp X) := by
    exact_mod_cast hDle
  constructor
  · have : (finrank (ZMod 2) (Dsp X) : ℤ) ≤ finrank (ZMod 2) (Dsp (KerPair X p q)) + 3 := by
      linarith
    exact_mod_cast this
  · intro heq
    have heqZ : (finrank (ZMod 2) (Dsp X) : ℤ) = finrank (ZMod 2) (Dsp (KerPair X p q)) + 3 := by
      exact_mod_cast heq
    have : (atomWt X p : ℤ) + atomWt X q < 8 := by linarith
    exact_mod_cast this

/-- **Pair defect two.** In `RemainingClass2`, two non-zero atoms with different kernels whose
weights are both divisible by `4` have pair defect at most `2`. -/
theorem rc2_pair_defect_le_two {X : Submodule (ZMod 2) (ι → V4)} (hR : RemainingClass2 X)
    {p q : ι} (hp : ∃ x ∈ X, x p ≠ 0) (hq : ∃ x ∈ X, x q ≠ 0) (hne : Ker X p ≠ Ker X q)
    (h4p : 4 ∣ atomWt X p) (h4q : 4 ∣ atomWt X q) :
    finrank (ZMod 2) (Dsp X) ≤ finrank (ZMod 2) (Dsp (KerPair X p q)) + 2 := by
  obtain ⟨h1, h2⟩ := rc2_pair_defect hR hp hq hne
  have hwp := one_le_atomWt X p
  have hwq := one_le_atomWt X q
  obtain ⟨a, ha⟩ := h4p
  obtain ⟨b, hb⟩ := h4q
  by_contra hcon
  have := h2 (by omega)
  omega

end PairDefect

/-! ## `F₄`-linear configurations are critical* -/

section F4Linear

variable {n : ℕ}

lemma sv_Tall (x : Fin n → V4) : sv (Tall x) = sv x :=
  sv_eq_of_zero_iff fun i => by rw [Tall_apply]; exact TqL_eq_zero_iff _

lemma sv_add_Tall (x : Fin n → V4) : sv (x + Tall x) = sv x :=
  sv_eq_of_zero_iff fun i => by rw [Pi.add_apply, Tall_apply]; exact add_TqL_eq_zero_iff _

lemma zmod2_cases (c : ZMod 2) : c = 0 ∨ c = 1 := by revert c; decide

/-- In a hyperplane `H` of `X`, the sum of two elements of `X` outside `H` lies in `H`. -/
lemma add_mem_of_not_mem_hyperplane {M : Type*} [AddCommGroup M] [Module (ZMod 2) M]
    [FiniteDimensional (ZMod 2) M] {H X : Submodule (ZMod 2) M} (hHX : H ≤ X)
    (hdim : finrank (ZMod 2) H + 1 = finrank (ZMod 2) X) {a b : M} (ha : a ∈ X) (hb : b ∈ X)
    (haH : a ∉ H) (hbH : b ∉ H) : a + b ∈ H := by
  have hlt : H < H ⊔ Submodule.span (ZMod 2) {a} := by
    refine lt_of_le_of_ne le_sup_left ?_
    intro heq
    apply haH
    rw [heq]
    exact Submodule.mem_sup_right (Submodule.mem_span_singleton_self a)
  have hle : H ⊔ Submodule.span (ZMod 2) {a} ≤ X :=
    sup_le hHX ((Submodule.span_singleton_le_iff_mem a X).2 ha)
  have hf := Submodule.finrank_lt_finrank_of_lt hlt
  have heq : H ⊔ Submodule.span (ZMod 2) {a} = X :=
    Submodule.eq_of_le_of_finrank_le hle (by omega)
  have hb' : b ∈ H ⊔ Submodule.span (ZMod 2) {a} := heq ▸ hb
  obtain ⟨h, hh, z, hz, rfl⟩ := Submodule.mem_sup.1 hb'
  obtain ⟨c, rfl⟩ := Submodule.mem_span_singleton.1 hz
  rcases zmod2_cases c with rfl | rfl
  · exact absurd (by simpa using hh) hbH
  · have : a + (h + (1 : ZMod 2) • a) = h + (a + a) := by rw [one_smul]; abel
    rw [this]
    have h2 : a + a = 0 := by
      rw [← two_smul (ZMod 2) a]
      have : (2 : ZMod 2) = 0 := rfl
      rw [this, zero_smul]
    rw [h2, add_zero]
    exact hh

/-- **`F₄`-linear configurations are critical*.** If `X` is closed under the coordinatewise
order-three map `T`, then every hyperplane of `X` has the same span of supports. -/
theorem criticalS_of_Tall_closed {X : Submodule (ZMod 2) (Fin n → V4)}
    (hT : ∀ x ∈ X, Tall x ∈ X) : CriticalS X := by
  intro H hHX hdim
  unfold Dsp
  rw [Submodule.span_le]
  rintro _ ⟨x, hx, rfl⟩
  by_cases h1 : x ∈ H
  · exact Submodule.subset_span ⟨x, h1, rfl⟩
  by_cases h2 : Tall x ∈ H
  · exact Submodule.subset_span ⟨Tall x, h2, sv_Tall x⟩
  have h3 := add_mem_of_not_mem_hyperplane hHX hdim hx (hT x hx) h1 h2
  exact Submodule.subset_span ⟨x + Tall x, h3, sv_add_Tall x⟩

end F4Linear

end B905.R51
