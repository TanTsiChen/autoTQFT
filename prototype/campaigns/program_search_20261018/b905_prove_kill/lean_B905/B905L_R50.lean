import B905L_R49

/-!
# Round 50: squares, self-orthogonality and heavy atoms in type-zero data

Setting as in Rounds 45–49 (`X ≤ V4^n`, type-zero data `TZ A₀ X`, atoms = classes of coordinates
vanishing on the same elements of `X`).

Main results.

* `TZ_sv_mem` (**squares**): in type-zero data every support vector `sv y` (the square of the
  lift of `y`) lies in the central part `A₀`; hence `Dsp X ≤ A₀` (`TZ_Dsp_le`).
* `TZ_sv_orth` (**self-orthogonality**): `sv x ⬝ᵥ sv y = 0` for all `x, y ∈ X`, i.e. any two
  supports meet evenly; more generally `A₀ ⊥ Dsp X` (`TZ_Dsp_orth`).
* `TZ_Dsp_four_dvd` (**`Dsp X` is doubly even**) and `four_dvd_asz_of_ind_mem`: an atom whose
  indicator lies in `Dsp X` (an atom in the support of no relation) has size divisible by `4`,
  whether or not the atom indicators are independent.
* `eight_dvd_asz_of_block` (**F₄-blocks are heavy**): if two elements of `X` vanish off the atom
  of `p` and are independent at `p`, then `8` divides the size of that atom.
* `eight_dvd_asz_of_clean_pair` (**clean pairs differing in one atom**): if `x, x'` both have
  clean partners and meet the same atoms except that `x` meets the atom of `p` and `x'` does not,
  then `8` divides the size of the atom of `p`.
* `remaining_no_block`, `remaining_no_clean_pair`: consequently, in the remaining class (all atoms
  of size `< 8`) type-zero data contain neither `F₄`-blocks nor such clean pairs.
* `diag_bound_32_of_dep_nonpos`: the diagonal bound `r ≤ 20` at length 32 follows from the
  (stronger, experimentally supported) statement that type-zero configurations of
  `RemainingClass2` with dependent atom indicators have `e' ≤ 0`.
-/

open Module Finset
open B905.R40 B905.R43 B905.R44 B905.R45 B905.R47 B905.R48 B905.R49

namespace B905.R50

variable {n : ℕ}

/-! ## Squares and self-orthogonality -/

lemma V4_add_self (u : V4) : u + u = 0 := by revert u; decide

lemma sq_identity (a b : ZMod 2) (u : V4) :
    qv u = a - b - b - bet u u - (a - a - a - bet 0 0) := by
  revert a b u; decide

/-- **Squares lie in the central part.** In type-zero data (group law modulo `A₀`), the support
vector `sv y = betV y y` (the square of the lift of `y`) lies in `A₀`. -/
theorem TZ_sv_mem {A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)} {X : Submodule (ZMod 2) (Fin n → V4)}
    {μ : (Fin n → V4) → (Fin n → ZMod 2)}
    (hμ : ∀ x ∈ X, ∀ y ∈ X, μ (x + y) - μ x - μ y - betV x y ∈ A₀)
    {y : Fin n → V4} (hy : y ∈ X) : sv y ∈ A₀ := by
  have h0 := hμ 0 X.zero_mem 0 X.zero_mem
  have hyy := hμ y hy y hy
  have e0 : (0 : Fin n → V4) + 0 = 0 := add_zero 0
  have e1 : y + y = 0 := by funext i; exact V4_add_self (y i)
  rw [e0] at h0
  rw [e1] at hyy
  have e : sv y = (μ 0 - μ y - μ y - betV y y) - (μ 0 - μ 0 - μ 0 - betV 0 0) := by
    funext i
    simp only [sv, Pi.sub_apply, betV, Pi.zero_apply]
    exact sq_identity _ _ _
  rw [e]
  exact A₀.sub_mem hyy h0

/-- In type-zero data the span of the supports lies in the central part. -/
theorem TZ_Dsp_le {A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)} {X : Submodule (ZMod 2) (Fin n → V4)}
    (hTZ : TZ A₀ X) : Dsp X ≤ A₀ := by
  obtain ⟨-, μ, hμ, -⟩ := hTZ
  unfold Dsp
  rw [Submodule.span_le]
  rintro _ ⟨y, hy, rfl⟩
  exact TZ_sv_mem hμ hy

/-- **Self-orthogonality.** In type-zero data any two supports meet in an even number of
coordinates: `sv x ⬝ᵥ sv y = 0`. -/
theorem TZ_sv_orth {A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)} {X : Submodule (ZMod 2) (Fin n → V4)}
    (hTZ : TZ A₀ X) {x y : Fin n → V4} (hx : x ∈ X) (hy : y ∈ X) : sv x ⬝ᵥ sv y = 0 := by
  obtain ⟨-, μ, hμ, htyp⟩ := hTZ
  rw [dotProduct_comm]
  exact TZ_orth_sv htyp (TZ_sv_mem hμ hy) hx

/-! ## The span of the supports is doubly even -/

/-- `Dsp X` is self-orthogonal (and orthogonal to `A₀`) for type-zero data. -/
theorem TZ_Dsp_orth {A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)}
    {X : Submodule (ZMod 2) (Fin n → V4)} (hTZ : TZ A₀ X) {a : Fin n → ZMod 2} (ha : a ∈ A₀)
    {b : Fin n → ZMod 2} (hb : b ∈ Dsp X) : a ⬝ᵥ b = 0 := by
  obtain ⟨-, μ, -, htyp⟩ := hTZ
  let f : (Fin n → ZMod 2) →ₗ[ZMod 2] ZMod 2 :=
    { toFun := fun b => a ⬝ᵥ b
      map_add' := fun x y => dotProduct_add a x y
      map_smul' := fun c x => dotProduct_smul c a x }
  have hle : Dsp X ≤ LinearMap.ker f := by
    unfold Dsp
    rw [Submodule.span_le]
    rintro _ ⟨x, hx, rfl⟩
    exact TZ_orth_sv htyp ha hx
  exact hle hb

lemma pt_add (u v : ZMod 2) :
    ((if u + v ≠ 0 then 1 else 0) + 2 * (if u ≠ 0 ∧ v ≠ 0 then 1 else 0) : ℕ) =
      (if u ≠ 0 then 1 else 0) + (if v ≠ 0 then 1 else 0) := by
  revert u v; decide

lemma pt_dot (u v : ZMod 2) :
    u * v = (((if u ≠ 0 ∧ v ≠ 0 then 1 else 0 : ℕ)) : ZMod 2) := by
  revert u v; decide

lemma wt_add_two_mul (a b : Fin n → ZMod 2) :
    wt (a + b) + 2 * (univ.filter (fun i => a i ≠ 0 ∧ b i ≠ 0)).card = wt a + wt b := by
  unfold wt
  simp only [Finset.card_filter, Finset.mul_sum, ← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro i _
  exact pt_add (a i) (b i)

lemma dot_eq_card (a b : Fin n → ZMod 2) :
    a ⬝ᵥ b = ((univ.filter (fun i => a i ≠ 0 ∧ b i ≠ 0)).card : ZMod 2) := by
  rw [Finset.card_filter, Nat.cast_sum]
  unfold dotProduct
  apply Finset.sum_congr rfl
  intro i _
  exact pt_dot (a i) (b i)

/-- **`Dsp X` is doubly even** for type-zero data: every sum of supports has weight divisible
by `4`. -/
theorem TZ_Dsp_four_dvd {A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)}
    {X : Submodule (ZMod 2) (Fin n → V4)} (hTZ : TZ A₀ X) {d : Fin n → ZMod 2}
    (hd : d ∈ Dsp X) : 4 ∣ wt d := by
  classical
  have hDA := TZ_Dsp_le hTZ
  induction hd using Submodule.span_induction with
  | mem x hx =>
    obtain ⟨y, hy, rfl⟩ := hx
    exact hTZ.1 y hy
  | zero =>
    have : wt (0 : Fin n → ZMod 2) = 0 := by simp [wt]
    rw [this]; exact dvd_zero 4
  | add x y hx hy ihx ihy =>
    have horth := TZ_Dsp_orth hTZ (hDA hx) hy
    rw [dot_eq_card, ZMod.natCast_eq_zero_iff_even] at horth
    obtain ⟨c, hc⟩ := horth
    have h := wt_add_two_mul x y
    rw [hc] at h
    obtain ⟨u, hu⟩ := ihx
    obtain ⟨v, hv⟩ := ihy
    exact ⟨u + v - c, by omega⟩
  | smul c x hx ih =>
    rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) c with rfl | rfl
    · have : wt ((0 : ZMod 2) • x) = 0 := by simp [wt]
      rw [this]; exact dvd_zero 4
    · simpa using ih

/-- **Atoms whose indicator is a sum of supports have size divisible by `4`.** This holds with or
without relations among the atom indicators: if the indicator of the atom of `p` lies in
`Dsp X` (i.e. `p` is in the support of no relation), then `4 ∣ asz X p`. -/
theorem four_dvd_asz_of_ind_mem {A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)}
    {X : Submodule (ZMod 2) (Fin n → V4)} (hTZ : TZ A₀ X) {p : Fin n}
    [DecidablePred (fun i => SameZ X i p)]
    (h : (fun i => if SameZ X i p then (1 : ZMod 2) else 0) ∈ Dsp X) : 4 ∣ asz X p := by
  classical
  have h4 := TZ_Dsp_four_dvd hTZ h
  have hw : wt (fun i => if SameZ X i p then (1 : ZMod 2) else 0) = asz X p := by
    unfold wt asz
    congr 1
    ext i
    by_cases hi : SameZ X i p <;> simp [hi]
  rwa [hw] at h4

/-! ## Heavy atoms -/

lemma sv_eq_of_zero_iff {x y : Fin n → V4} (h : ∀ i, (x i = 0 ↔ y i = 0)) : sv x = sv y := by
  funext i
  exact (qv_eq_qv_iff _ _).2 (h i)

/-- **`F₄`-blocks are heavy.** Let `y, y' ∈ X` vanish at every coordinate outside the atom of `p`,
with `y p`, `y' p`, `y p + y' p` all non-zero. Then for type-zero data `8 ∣ asz X p`. -/
theorem eight_dvd_asz_of_block {A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)}
    {X : Submodule (ZMod 2) (Fin n → V4)} (hTZ : TZ A₀ X) {p : Fin n} {y y' : Fin n → V4}
    (hy : y ∈ X) (hy' : y' ∈ X) (hv : ∀ i, ¬ SameZ X i p → y i = 0 ∧ y' i = 0)
    (h1 : y p ≠ 0) (h2 : y' p ≠ 0) (h3 : y p + y' p ≠ 0) : 8 ∣ asz X p := by
  classical
  have hyy' : y + y' ∈ X := X.add_mem hy hy'
  have key : ∀ i, (y i ≠ 0 ↔ SameZ X i p) ∧ (y' i ≠ 0 ↔ SameZ X i p) ∧
      ((y + y') i ≠ 0 ↔ SameZ X i p) := by
    intro i
    by_cases hi : SameZ X i p
    · refine ⟨⟨fun _ => hi, fun _ => ?_⟩, ⟨fun _ => hi, fun _ => ?_⟩, ⟨fun _ => hi, fun _ => ?_⟩⟩
      · exact fun h => h1 ((hi y hy).1 h)
      · exact fun h => h2 ((hi y' hy').1 h)
      · exact fun h => h3 (by simpa using (hi _ hyy').1 h)
    · obtain ⟨a, b⟩ := hv i hi
      simp [hi, a, b]
  have e1 : sv y = sv y' := sv_eq_of_zero_iff fun i =>
    not_iff_not.mp ((key i).1.trans (key i).2.1.symm)
  have e2 : sv (y + y') = sv y := sv_eq_of_zero_iff fun i =>
    not_iff_not.mp ((key i).2.2.trans (key i).1.symm)
  have hw : wt (sv y) = asz X p := by
    rw [wt_sv_eq]
    unfold asz
    congr 1
    ext i
    simp only [mem_filter, mem_univ, true_and]
    exact (key i).1
  obtain ⟨h4, μ, hμ, htyp⟩ := hTZ
  have := eight_dvd_of_complementary X A₀ μ hμ htyp hy hy' e1 e2 (h4 y hy)
  rwa [hw] at this

/-- **Clean pairs differing in one atom.** Let `R` be a set of distinct atom representatives
covering `X`, `p ∈ R`, and let `x, x' ∈ X` both have clean partners. If `x` and `x'` meet the same
atoms of `R` except that `x` meets the atom of `p` and `x'` does not, then (for type-zero data)
`8 ∣ asz X p`. -/
theorem eight_dvd_asz_of_clean_pair {A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)}
    {X : Submodule (ZMod 2) (Fin n → V4)} (hTZ : TZ A₀ X) {R : Finset (Fin n)}
    (hcov : Covers X R) (hdist : ∀ r ∈ R, ∀ r' ∈ R, SameZ X r r' → r = r') {p : Fin n}
    (hp : p ∈ R) {x x' : Fin n → V4} (hx : x ∈ X) (hx' : x' ∈ X)
    (hcx : ∃ y ∈ X, sv x = sv y ∧ sv (x + y) = sv x)
    (hcx' : ∃ y ∈ X, sv x' = sv y ∧ sv (x' + y) = sv x')
    (hagree : ∀ r ∈ R, r ≠ p → (x r = 0 ↔ x' r = 0)) (hxp : x p ≠ 0) (hx'p : x' p = 0) :
    8 ∣ asz X p := by
  classical
  obtain ⟨h4, μ, hμ, htyp⟩ := hTZ
  obtain ⟨y, hy, e1, e2⟩ := hcx
  obtain ⟨y', hy', e1', e2'⟩ := hcx'
  have h8 := eight_dvd_of_complementary X A₀ μ hμ htyp hx hy e1 e2 (h4 x hx)
  have h8' := eight_dvd_of_complementary X A₀ μ hμ htyp hx' hy' e1' e2' (h4 x' hx')
  rw [wt_sv_eq_sum hcov hdist hx] at h8
  rw [wt_sv_eq_sum hcov hdist hx'] at h8'
  rw [← Finset.add_sum_erase R _ hp, if_neg hxp] at h8
  rw [← Finset.add_sum_erase R _ hp, if_pos hx'p, zero_add] at h8'
  have hs : (∑ r ∈ R.erase p, if x r = 0 then 0 else asz X r) =
      ∑ r ∈ R.erase p, if x' r = 0 then 0 else asz X r := by
    apply Finset.sum_congr rfl
    intro r hr
    have h := hagree r (Finset.mem_of_mem_erase hr) (Finset.ne_of_mem_erase hr)
    by_cases hxr : x r = 0
    · rw [if_pos hxr, if_pos (h.1 hxr)]
    · rw [if_neg hxr, if_neg (fun h' => hxr (h.2 h'))]
  rw [hs] at h8
  exact (Nat.dvd_add_left h8').1 h8

/-- The atom weight of Round 48 is the atom size of Round 49. -/
lemma atomWt_eq_asz (X : Submodule (ZMod 2) (Fin n → V4)) (p : Fin n) :
    atomWt X p = asz X p := by
  classical
  unfold atomWt asz
  congr 1
  ext i
  simp only [mem_filter, mem_univ, true_and]
  exact (sameZ_iff_Ker X i p).symm

/-- **No `F₄`-blocks in the remaining class.** -/
theorem remaining_no_block {A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)}
    {X : Submodule (ZMod 2) (Fin n → V4)} (hTZ : TZ A₀ X) (hR : RemainingClass X) {p : Fin n}
    {y y' : Fin n → V4} (hy : y ∈ X) (hy' : y' ∈ X)
    (hv : ∀ i, ¬ SameZ X i p → y i = 0 ∧ y' i = 0)
    (h1 : y p ≠ 0) (h2 : y' p ≠ 0) (h3 : y p + y' p ≠ 0) : False := by
  have h8 := eight_dvd_asz_of_block hTZ hy hy' hv h1 h2 h3
  have hlt := (hR.2 p ⟨y, hy, h1⟩).1
  rw [atomWt_eq_asz] at hlt
  have := one_le_asz X p
  obtain ⟨t, ht⟩ := h8
  omega

/-- **No clean pairs differing in one atom in the remaining class.** -/
theorem remaining_no_clean_pair {A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)}
    {X : Submodule (ZMod 2) (Fin n → V4)} (hTZ : TZ A₀ X) (hR : RemainingClass X)
    {R : Finset (Fin n)} (hcov : Covers X R) (hdist : ∀ r ∈ R, ∀ r' ∈ R, SameZ X r r' → r = r')
    {p : Fin n} (hp : p ∈ R) {x x' : Fin n → V4} (hx : x ∈ X) (hx' : x' ∈ X)
    (hcx : ∃ y ∈ X, sv x = sv y ∧ sv (x + y) = sv x)
    (hcx' : ∃ y ∈ X, sv x' = sv y ∧ sv (x' + y) = sv x')
    (hagree : ∀ r ∈ R, r ≠ p → (x r = 0 ↔ x' r = 0)) (hxp : x p ≠ 0) (hx'p : x' p = 0) :
    False := by
  have h8 := eight_dvd_asz_of_clean_pair hTZ hcov hdist hp hx hx' hcx hcx' hagree hxp hx'p
  have hlt := (hR.2 p ⟨x, hx, hxp⟩).1
  rw [atomWt_eq_asz] at hlt
  have := one_le_asz X p
  obtain ⟨t, ht⟩ := h8
  omega

/-! ## The diagonal bound from `e' ≤ 0` on the dependent remaining class -/

/-- **Diagonal bound from `e' ≤ 0` on the dependent part of `RemainingClass2`.** If every
type-zero configuration of `RemainingClass2` with linearly dependent atom indicators has
`e' ≤ 0`, then every type-zero diagonal model of length 32 satisfies `dim X + dim A₀ ≤ 36`. -/
theorem diag_bound_32_of_dep_nonpos (A₀ : Submodule (ZMod 2) (Fin 32 → ZMod 2))
    (hE : ∀ X, TZ A₀ X → RemainingClass2 X → ¬ AtomIndep X → eXs X ≤ 0)
    (X : Submodule (ZMod 2) (Fin 32 → V4)) (h4 : ∀ x ∈ X, 4 ∣ wt (sv x))
    (μ : (Fin 32 → V4) → (Fin 32 → ZMod 2))
    (hμ : ∀ x ∈ X, ∀ y ∈ X, μ (x + y) - μ x - μ y - betV x y ∈ A₀)
    (htyp : ∀ x ∈ X, ∀ a ∈ A₀, typN x (μ x + a) = 0) :
    finrank (ZMod 2) X + finrank (ZMod 2) A₀ ≤ 36 :=
  diag_bound_32_of_ustar_dep A₀ (fun Y hY hR hD => by
    have := hE Y hY hR hD
    have h0 : (0 : ℤ) ≤ nsupp Y := Nat.cast_nonneg _
    linarith) X h4 μ hμ htyp

end B905.R50
