import B905L_R48

/-!
# Round 49: Claim U* when the atom indicators are independent (`F₄`-planes)

Setting as in Rounds 45–48: `X ≤ V4^n` is a configuration, `Dsp X` the span of the support vectors,
`eXs X = dim X - dim Dsp X` the strengthened excess `e'`, and `nsupp X` the number of coordinates
on which `X` is not identically zero.  Two coordinates `i`, `r` belong to the same *atom* when they
vanish on the same elements of `X` (`SameZ X i r`, equivalently `Ker X i = Ker X r`).

Main results.

* `TZ_om_mem`: in type-zero data the polar vectors `om x y` lie in the central part `A₀`.
* `eight_dvd_of_clean` (**clean planes**): if `y, y' ∈ X` and, on a set `R` of atom
  representatives, `y'` and `y + y'` vanish exactly where `y` does, then `8 ∣ |supp y|`.  This is
  `eight_dvd_of_complementary` transported along the atoms.
* `Ycon X R` (**the `F₄`-plane subspace**): the `y ∈ X` for which some `y' ∈ X` equals `T y` on
  `R`, where `T (a, b) = (b, a + b)` is the order-three automorphism of `V4` (multiplication by a
  primitive cube root of unity of `𝔽₄`).  Every element of `Ycon X R` has a clean partner, and
  `dim Ycon X R ≥ 2 dim X - 2 |R|` (`finrank_Ycon`).
* `four_finrank_le_nsupp` (**even-restriction bound**): if every atom has size divisible by `4`
  and `Y ≤ X` has all support sizes divisible by `8`, then `4 dim Y ≤ nsupp X`.  The atoms of size
  `≡ 4 (mod 8)` are met an even number of times by every `y ∈ Y`, so `Y` restricted to them is
  isotropic for the coordinate symplectic form.
* `ustar_of_clean_subspace`: Claim U* for type-zero `X` follows from a subspace `Y ≤ X` of clean
  elements with `2 e'(X) ≤ dim Y`, provided all atom sizes are divisible by `4`.
* `ustar_of_atomIndep` (**Claim U* for independent atom indicators**): if the atom indicators are
  linearly independent (`AtomIndep X`: `dim Dsp X` equals the number of atoms), then every
  type-zero configuration satisfies `8 e'(X) ≤ |supp X|`.  Here the atom sizes are automatically
  divisible by `4`, and `Ycon` gives the required subspace.
* `ustar_of_remaining2_dep`, `diag_bound_32_of_ustar_dep`: the Round 48 reduction, now needing
  Claim U* only on configurations of `RemainingClass2` whose atom indicators are **dependent**.
-/

open Module Finset
open B905.R40 B905.R43 B905.R44 B905.R45 B905.R47 B905.R48

namespace B905.R49

/-! ## Part A: polar vectors lie in the central part -/

section PartA

variable {n : ℕ}

lemma dt_eq_bet_sub (u v : V4) : dt u v = bet u v - bet v u := by revert u v; decide

/-- In type-zero data (group law modulo `A₀`), every polar vector `om x y` lies in `A₀`
(it is the commutator of the two lifts). -/
theorem TZ_om_mem {A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)} {X : Submodule (ZMod 2) (Fin n → V4)}
    {μ : (Fin n → V4) → (Fin n → ZMod 2)}
    (hμ : ∀ x ∈ X, ∀ y ∈ X, μ (x + y) - μ x - μ y - betV x y ∈ A₀)
    {x y : Fin n → V4} (hx : x ∈ X) (hy : y ∈ X) : om x y ∈ A₀ := by
  have h := A₀.sub_mem (hμ y hy x hx) (hμ x hx y hy)
  have e : μ (y + x) - μ y - μ x - betV y x - (μ (x + y) - μ x - μ y - betV x y) = om x y := by
    rw [add_comm y x]
    funext i
    simp only [Pi.sub_apply, om, betV, dt_eq_bet_sub]
    ring
  rwa [e] at h

/-- Type-zero data: central elements are orthogonal to all supports. -/
theorem TZ_orth_sv {A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)} {X : Submodule (ZMod 2) (Fin n → V4)}
    {μ : (Fin n → V4) → (Fin n → ZMod 2)} (htyp : ∀ x ∈ X, ∀ a ∈ A₀, typN x (μ x + a) = 0)
    {a : Fin n → ZMod 2} (ha : a ∈ A₀) {x : Fin n → V4} (hx : x ∈ X) : a ⬝ᵥ sv x = 0 := by
  have h00 := htyp 0 X.zero_mem 0 A₀.zero_mem
  have h0a := htyp 0 X.zero_mem a ha
  have hx0 := htyp x hx 0 A₀.zero_mem
  have hxa := htyp x hx a ha
  rw [add_zero] at h00 hx0
  exact orth_of_typeZeroN x (μ 0) (μ x) a h00 h0a hx0 hxa

/-- In type-zero data the polar vectors are orthogonal to all supports: `|om x y ∩ sv z|` is
even. -/
theorem TZ_om_orth_sv {A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)}
    {X : Submodule (ZMod 2) (Fin n → V4)} (hTZ : TZ A₀ X)
    {x y z : Fin n → V4} (hx : x ∈ X) (hy : y ∈ X) (hz : z ∈ X) : om x y ⬝ᵥ sv z = 0 := by
  obtain ⟨-, μ, hμ, htyp⟩ := hTZ
  exact TZ_orth_sv htyp (TZ_om_mem hμ hx hy) hz

end PartA

/-! ## Part B: atoms, clean partners and the `F₄`-plane subspace -/

section PartB

variable {n : ℕ}

/-- Coordinates `i` and `r` lie in the same atom of `X`: they vanish on the same elements. -/
def SameZ (X : Submodule (ZMod 2) (Fin n → V4)) (i r : Fin n) : Prop :=
  ∀ x ∈ X, (x i = 0 ↔ x r = 0)

lemma sameZ_iff_Ker (X : Submodule (ZMod 2) (Fin n → V4)) (i r : Fin n) :
    SameZ X i r ↔ Ker X i = Ker X r := by
  constructor
  · intro h
    ext x
    simp only [mem_Ker]
    exact ⟨fun ⟨hx, hxi⟩ => ⟨hx, (h x hx).1 hxi⟩, fun ⟨hx, hxr⟩ => ⟨hx, (h x hx).2 hxr⟩⟩
  · intro h x hx
    have h1 : x ∈ Ker X i ↔ x ∈ Ker X r := by rw [h]
    simp only [mem_Ker] at h1
    exact ⟨fun hi => (h1.1 ⟨hx, hi⟩).2, fun hr => (h1.2 ⟨hx, hr⟩).2⟩

/-- `R` covers the support of `X` by atoms. -/
def Covers (X : Submodule (ZMod 2) (Fin n → V4)) (R : Finset (Fin n)) : Prop :=
  ∀ i, (∃ x ∈ X, x i ≠ 0) → ∃ r ∈ R, SameZ X i r

lemma qv_eq_qv_iff (a b : V4) : qv a = qv b ↔ (a = 0 ↔ b = 0) := by revert a b; decide

/-- An element of `X` vanishing on a covering set `R` is zero. -/
lemma eq_zero_of_covers {X : Submodule (ZMod 2) (Fin n → V4)} {R : Finset (Fin n)}
    (hcov : Covers X R) {x : Fin n → V4} (hx : x ∈ X) (h0 : ∀ r ∈ R, x r = 0) : x = 0 := by
  funext i
  by_contra hne
  obtain ⟨r, hr, hir⟩ := hcov i ⟨x, hx, hne⟩
  exact hne ((hir x hx).2 (h0 r hr))

/-- **Clean planes.** If `y, y' ∈ X` and on a covering set `R` the vectors `y'` and `y + y'`
vanish exactly where `y` does, then (for type-zero data) `8` divides the support size of `y`. -/
theorem eight_dvd_of_clean {A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)}
    {X : Submodule (ZMod 2) (Fin n → V4)} (hTZ : TZ A₀ X) {R : Finset (Fin n)}
    (hcov : Covers X R) {y y' : Fin n → V4} (hy : y ∈ X) (hy' : y' ∈ X)
    (hc : ∀ r ∈ R, (y' r = 0 ↔ y r = 0) ∧ (y r + y' r = 0 ↔ y r = 0)) :
    8 ∣ wt (sv y) := by
  obtain ⟨h4, μ, hμ, htyp⟩ := hTZ
  have hyy' : y + y' ∈ X := X.add_mem hy hy'
  have key : ∀ i, (y' i = 0 ↔ y i = 0) ∧ ((y + y') i = 0 ↔ y i = 0) := by
    intro i
    by_cases hi : ∃ x ∈ X, x i ≠ 0
    · obtain ⟨r, hr, hir⟩ := hcov i hi
      refine ⟨?_, ?_⟩
      · rw [hir y' hy', hir y hy]; exact (hc r hr).1
      · rw [hir _ hyy', hir y hy, Pi.add_apply]; exact (hc r hr).2
    · push_neg at hi
      rw [hi y hy, hi y' hy', hi _ hyy']
      simp
  have e1 : sv y = sv y' := by
    funext i; exact (qv_eq_qv_iff _ _).2 (key i).1.symm
  have e2 : sv (y + y') = sv y := by
    funext i; exact (qv_eq_qv_iff _ _).2 (key i).2
  exact eight_dvd_of_complementary X A₀ μ hμ htyp hy hy' e1 e2 (h4 y hy)

/-- The order-three automorphism `T (a, b) = (b, a + b)` of `V4`. -/
def TqL : V4 →ₗ[ZMod 2] V4 :=
  (LinearMap.snd (ZMod 2) (ZMod 2) (ZMod 2)).prod
    (LinearMap.fst (ZMod 2) (ZMod 2) (ZMod 2) + LinearMap.snd (ZMod 2) (ZMod 2) (ZMod 2))

lemma TqL_apply (u : V4) : TqL u = (u.2, u.1 + u.2) := rfl

lemma TqL_eq_zero_iff (u : V4) : TqL u = 0 ↔ u = 0 := by revert u; decide

lemma add_TqL_eq_zero_iff (u : V4) : u + TqL u = 0 ↔ u = 0 := by revert u; decide

lemma TqL_three (u : V4) : TqL (TqL (TqL u)) = u := by revert u; decide

/-- `T` applied in every coordinate. -/
def Tall : (Fin n → V4) →ₗ[ZMod 2] (Fin n → V4) :=
  LinearMap.pi (fun i => TqL.comp (LinearMap.proj (R := ZMod 2) (φ := fun _ : Fin n => V4) i))

lemma Tall_apply (v : Fin n → V4) (i : Fin n) : Tall v i = TqL (v i) := rfl

lemma Tall_three (v : Fin n → V4) : Tall (Tall (Tall v)) = v := by
  funext i; simp only [Tall_apply, TqL_three]

lemma res_Tall (R : Finset (Fin n)) (v : Fin n → V4) : res R (Tall v) = Tall (res R v) := by
  funext i
  simp only [res_apply, Tall_apply]
  split_ifs
  · rfl
  · exact (map_zero TqL).symm

/-- **The `F₄`-plane subspace**: the `y ∈ X` admitting `y' ∈ X` with `y' = T y` on `R`. -/
def Ycon (X : Submodule (ZMod 2) (Fin n → V4)) (R : Finset (Fin n)) :
    Submodule (ZMod 2) (Fin n → V4) :=
  X ⊓ Submodule.comap ((res R).comp Tall) (X.map (res R))

lemma Ycon_le (X : Submodule (ZMod 2) (Fin n → V4)) (R : Finset (Fin n)) : Ycon X R ≤ X :=
  inf_le_left

/-- Every element of `Ycon X R` has a clean partner. -/
lemma clean_of_mem_Ycon {X : Submodule (ZMod 2) (Fin n → V4)} {R : Finset (Fin n)}
    {y : Fin n → V4} (hy : y ∈ Ycon X R) :
    ∃ y' ∈ X, ∀ r ∈ R, (y' r = 0 ↔ y r = 0) ∧ (y r + y' r = 0 ↔ y r = 0) := by
  obtain ⟨-, hy2⟩ := hy
  rw [SetLike.mem_coe, Submodule.mem_comap] at hy2
  obtain ⟨y', hy', he⟩ := hy2
  refine ⟨y', hy', fun r hr => ?_⟩
  have h := congrFun he r
  simp only [LinearMap.comp_apply, res_apply, if_pos hr, Tall_apply] at h
  rw [h]
  exact ⟨TqL_eq_zero_iff _, add_TqL_eq_zero_iff _⟩

/-- `res R` is injective on `X` when `R` covers `X`. -/
lemma finrank_map_res {X : Submodule (ZMod 2) (Fin n → V4)} {R : Finset (Fin n)}
    (hcov : Covers X R) : finrank (ZMod 2) (X.map (res R)) = finrank (ZMod 2) X := by
  rw [← LinearMap.range_domRestrict]
  apply LinearMap.finrank_range_of_inj
  intro a b hab
  have hab' : res R (a.1 - b.1) = 0 := by
    rw [map_sub]
    exact sub_eq_zero.2 hab
  have h0 := eq_zero_of_covers hcov (X.sub_mem a.2 b.2) (fun r hr => by
    have := congrFun hab' r
    rwa [res_apply, if_pos hr] at this)
  exact Subtype.ext (sub_eq_zero.1 h0)

lemma res_mem_supSub' (R : Finset (Fin n)) (v : Fin n → V4) : res R v ∈ supSub V4 R := by
  intro i hi
  rw [res_apply, if_neg hi]

lemma Tall_injective : Function.Injective (Tall : (Fin n → V4) →ₗ[ZMod 2] (Fin n → V4)) := by
  intro a b h
  rw [← Tall_three a, ← Tall_three b, h]

/-- **Dimension of the `F₄`-plane subspace**: `dim Ycon X R ≥ 2 dim X - 2 |R|`. -/
theorem finrank_Ycon {X : Submodule (ZMod 2) (Fin n → V4)} {R : Finset (Fin n)}
    (hcov : Covers X R) :
    2 * finrank (ZMod 2) X ≤ finrank (ZMod 2) (Ycon X R) + 2 * R.card := by
  set A := X.map (res R) with hAdef
  have hA : A ≤ supSub V4 R := by
    rintro _ ⟨v, -, rfl⟩
    exact res_mem_supSub' R v
  have hcomp : (res R).comp (Tall : (Fin n → V4) →ₗ[ZMod 2] (Fin n → V4)) =
      Tall.comp (res R) := by
    exact LinearMap.ext fun v => res_Tall R v
  have hmap : (Ycon X R).map (res R) = A ⊓ A.comap Tall := by
    unfold Ycon
    rw [hcomp, Submodule.comap_comp, ← Submodule.map_inf_eq_map_inf_comap]
  set B' := A.comap Tall ⊓ supSub V4 R with hB'
  have hAB : A ⊓ B' = A ⊓ A.comap Tall := by
    rw [hB', ← inf_assoc, inf_right_comm, inf_eq_left.2 hA]
  have hsup : A ⊔ B' ≤ supSub V4 R := sup_le hA inf_le_right
  have hTT : A.map ((Tall : (Fin n → V4) →ₗ[ZMod 2] (Fin n → V4)).comp Tall) ≤ B' := by
    rintro _ ⟨v, hv, rfl⟩
    refine ⟨?_, ?_⟩
    · show Tall (Tall (Tall v)) ∈ A
      rw [Tall_three]; exact hv
    · intro i hi
      simp only [LinearMap.comp_apply, Tall_apply]
      rw [hA hv i hi]
      simp [TqL_apply]
  have hinjTT : Function.Injective
      ((Tall : (Fin n → V4) →ₗ[ZMod 2] (Fin n → V4)).comp Tall) :=
    Tall_injective.comp Tall_injective
  have hfTT : finrank (ZMod 2) (A.map ((Tall : (Fin n → V4) →ₗ[ZMod 2] (Fin n → V4)).comp Tall))
      = finrank (ZMod 2) A :=
    (LinearEquiv.finrank_eq (Submodule.equivMapOfInjective _ hinjTT A)).symm
  have h1 := Submodule.finrank_mono hTT
  have h2 := Submodule.finrank_mono hsup
  have h3 := Submodule.finrank_sup_add_finrank_inf_eq A B'
  have h4 : finrank (ZMod 2) (supSub V4 R) = R.card * 2 := by
    rw [finrank_supSub, finrank_V4]
  have h5 : finrank (ZMod 2) A = finrank (ZMod 2) X := finrank_map_res hcov
  have h6 := Submodule.finrank_map_le (res R) (Ycon X R)
  rw [hmap, ← hAB] at h6
  omega

end PartB

/-! ## Part C: atom sizes and the even-restriction bound -/

section PartC

variable {n : ℕ}

open Classical in
/-- The size of the atom of the coordinate `r`. -/
noncomputable def asz (X : Submodule (ZMod 2) (Fin n → V4)) (r : Fin n) : ℕ :=
  (univ.filter (fun i => SameZ X i r)).card

lemma one_le_asz (X : Submodule (ZMod 2) (Fin n → V4)) (r : Fin n) : 1 ≤ asz X r := by
  classical
  unfold asz
  apply Finset.card_pos.2
  exact ⟨r, by simp only [Finset.mem_filter, Finset.mem_univ, true_and]; intro x _; exact Iff.rfl⟩

/-- `res T` is injective on `P` as soon as only `0 ∈ P` vanishes on `T`. -/
lemma finrank_map_res_of_inj {M : Type*} [AddCommGroup M] [Module (ZMod 2) M]
    [Module.Finite (ZMod 2) M] (T : Finset (Fin n)) (P : Submodule (ZMod 2) (Fin n → M))
    (h : ∀ v ∈ P, res T v = 0 → v = 0) :
    finrank (ZMod 2) (P.map (res T)) = finrank (ZMod 2) P := by
  rw [← LinearMap.range_domRestrict]
  apply LinearMap.finrank_range_of_inj
  intro a b hab
  have hab' : res T (a.1 - b.1) = 0 := by
    rw [map_sub]
    exact sub_eq_zero.2 hab
  exact Subtype.ext (sub_eq_zero.1 (h _ (P.sub_mem a.2 b.2) hab'))

lemma qv_eq_ite (u : V4) : qv u = if u = 0 then 0 else 1 := by revert u; decide

/-- The support size of `x ∈ X` as a sum of atom sizes over the atoms it meets. -/
theorem wt_sv_eq_sum {X : Submodule (ZMod 2) (Fin n → V4)} {R : Finset (Fin n)}
    (hcov : Covers X R) (hdist : ∀ r ∈ R, ∀ r' ∈ R, SameZ X r r' → r = r')
    {x : Fin n → V4} (hx : x ∈ X) :
    wt (sv x) = ∑ r ∈ R, if x r = 0 then 0 else asz X r := by
  classical
  rw [wt_sv_eq]
  have hset : univ.filter (fun i => x i ≠ 0) =
      R.biUnion (fun r => univ.filter (fun i => SameZ X i r ∧ x r ≠ 0)) := by
    ext i
    simp only [mem_filter, mem_univ, true_and, mem_biUnion]
    constructor
    · intro hi
      obtain ⟨r, hr, hir⟩ := hcov i ⟨x, hx, hi⟩
      exact ⟨r, hr, hir, fun h => hi ((hir x hx).2 h)⟩
    · rintro ⟨r, -, hir, hxr⟩ h
      exact hxr ((hir x hx).1 h)
  rw [hset, card_biUnion]
  · apply sum_congr rfl
    intro r _
    by_cases h : x r = 0
    · simp [h]
    · simp only [h, if_false, ne_eq, not_false_eq_true, and_true]
      unfold asz
      congr 1
  · intro r hr r' hr' hne
    rw [Function.onFun, Finset.disjoint_left]
    intro i hi hi'
    simp only [mem_filter, mem_univ, true_and] at hi hi'
    apply hne
    apply hdist r hr r' hr'
    intro y hy
    rw [← hi.1 y hy, hi'.1 y hy]

/-- The support of `X` as the disjoint union of its atoms. -/
theorem nsupp_eq_sum {X : Submodule (ZMod 2) (Fin n → V4)} {R : Finset (Fin n)}
    (hcov : Covers X R) (hsupp : ∀ r ∈ R, ∃ x ∈ X, x r ≠ 0)
    (hdist : ∀ r ∈ R, ∀ r' ∈ R, SameZ X r r' → r = r') :
    nsupp X = ∑ r ∈ R, asz X r := by
  classical
  unfold nsupp
  have hset : univ.filter (fun i => ∃ x ∈ X, x i ≠ 0) =
      R.biUnion (fun r => univ.filter (fun i => SameZ X i r)) := by
    ext i
    simp only [mem_filter, mem_univ, true_and, mem_biUnion]
    constructor
    · intro hi
      exact hcov i hi
    · rintro ⟨r, hr, hir⟩
      obtain ⟨x, hx, hxr⟩ := hsupp r hr
      exact ⟨x, hx, fun h => hxr ((hir x hx).1 h)⟩
  rw [show (univ.filter (fun i => ∃ x ∈ X, x i ≠ 0)).card =
      (R.biUnion (fun r => univ.filter (fun i => SameZ X i r))).card by rw [← hset]]
  rw [card_biUnion]
  · apply sum_congr rfl
    intro r _
    unfold asz
    congr 1
  · intro r hr r' hr' hne
    rw [Function.onFun, Finset.disjoint_left]
    intro i hi hi'
    simp only [mem_filter, mem_univ, true_and] at hi hi'
    apply hne
    apply hdist r hr r' hr'
    intro y hy
    rw [← hi y hy, hi' y hy]

lemma div4_cast (a : ℕ) (h : 4 ∣ a) : ((a / 4 : ℕ) : ZMod 2) = if a % 8 = 4 then 1 else 0 := by
  obtain ⟨t, rfl⟩ := h
  rw [Nat.mul_div_cancel_left _ (by norm_num)]
  rcases Nat.even_or_odd t with ⟨s, rfl⟩ | ⟨s, rfl⟩
  · rw [if_neg (by omega)]
    rw [ZMod.natCast_eq_zero_iff_even]
    exact ⟨s, rfl⟩
  · rw [if_pos (by omega)]
    push_cast
    rw [show (2 : ZMod 2) = 0 from rfl, zero_mul, zero_add]

/-- **Even-restriction bound.** If every atom has size divisible by `4` and every element of
`Y ≤ X` has support size divisible by `8`, then `4 dim Y ≤ |supp X|`. -/
theorem four_finrank_le_nsupp {X : Submodule (ZMod 2) (Fin n → V4)} {R : Finset (Fin n)}
    (hcov : Covers X R) (hsupp : ∀ r ∈ R, ∃ x ∈ X, x r ≠ 0)
    (hdist : ∀ r ∈ R, ∀ r' ∈ R, SameZ X r r' → r = r') (h4 : ∀ r ∈ R, 4 ∣ asz X r)
    {Y : Submodule (ZMod 2) (Fin n → V4)} (hYX : Y ≤ X) (h8 : ∀ y ∈ Y, 8 ∣ wt (sv y)) :
    4 * finrank (ZMod 2) Y ≤ nsupp X := by
  classical
  set S := R.filter (fun r => asz X r % 8 = 4) with hS
  set Sc := R.filter (fun r => ¬ asz X r % 8 = 4) with hSc
  -- every `y ∈ Y` meets an even number of the atoms in `S`
  have heven : ∀ y ∈ Y, ∑ r ∈ S, qv (y r) = 0 := by
    intro y hy
    have hw := wt_sv_eq_sum hcov hdist (hYX hy)
    have e4 : (∑ r ∈ R, if y r = 0 then 0 else asz X r) =
        4 * ∑ r ∈ R, (if y r = 0 then 0 else asz X r / 4) := by
      rw [Finset.mul_sum]
      apply sum_congr rfl
      intro r hr
      split_ifs
      · rfl
      · exact (Nat.mul_div_cancel' (h4 r hr)).symm
    have h2 : 2 ∣ ∑ r ∈ R, (if y r = 0 then 0 else asz X r / 4) := by
      have := h8 y hy
      rw [hw, e4] at this
      omega
    have hc : ((∑ r ∈ R, (if y r = 0 then 0 else asz X r / 4) : ℕ) : ZMod 2) = 0 :=
      (ZMod.natCast_eq_zero_iff_even).2 (even_iff_two_dvd.2 h2)
    rw [← hc, hS, Finset.sum_filter]
    push_cast
    apply sum_congr rfl
    intro r hr
    rw [qv_eq_ite]
    by_cases hy0 : y r = 0
    · simp [hy0]
    · rw [if_neg hy0, if_neg hy0, div4_cast _ (h4 r hr)]
  -- hence `Y` restricted to `S` is isotropic
  have hiso : ∀ y ∈ Y, ∀ z ∈ Y, ∑ r ∈ S, dt (y r) (z r) = 0 := by
    intro y hy z hz
    have h1 := heven (y + z) (Y.add_mem hy hz)
    simp only [Pi.add_apply, qv_add, Finset.sum_add_distrib, heven y hy, heven z hz,
      zero_add] at h1
    exact h1
  set W := Y.map (res S) with hW
  have hWS : W ≤ supSub V4 S := by
    rintro _ ⟨v, -, rfl⟩
    exact res_mem_supSub' S v
  have hWiso : ∀ a ∈ W, ∀ b ∈ W, omE S a b = 0 := by
    rintro _ ⟨y, hy, rfl⟩ _ ⟨z, hz, rfl⟩
    rw [omE_res, omE_apply]
    exact hiso y hy z hz
  have hWdim := iso_bound S W hWS hWiso
  -- the kernel part
  set K := Y ⊓ LinearMap.ker (res S : (Fin n → V4) →ₗ[ZMod 2] (Fin n → V4)) with hK
  have hrn : finrank (ZMod 2) Y = finrank (ZMod 2) W + finrank (ZMod 2) K := by
    have h := LinearMap.finrank_range_add_finrank_ker ((res S).domRestrict Y)
    rw [LinearMap.range_domRestrict, ← hW] at h
    have hk : finrank (ZMod 2) (LinearMap.ker ((res S).domRestrict Y)) = finrank (ZMod 2) K := by
      rw [LinearMap.ker_domRestrict, ← Submodule.finrank_map_subtype_eq,
        Submodule.map_comap_subtype]
    omega
  have hKinj : ∀ v ∈ K, res Sc v = 0 → v = 0 := by
    intro v hv hres
    obtain ⟨hvY, hvk⟩ := hv
    rw [SetLike.mem_coe, LinearMap.mem_ker] at hvk
    apply eq_zero_of_covers hcov (hYX hvY)
    intro r hr
    by_cases hrS : asz X r % 8 = 4
    · have := congrFun hvk r
      rwa [res_apply, if_pos (mem_filter.2 ⟨hr, hrS⟩)] at this
    · have := congrFun hres r
      rwa [res_apply, if_pos (mem_filter.2 ⟨hr, hrS⟩)] at this
  have hKdim : finrank (ZMod 2) K ≤ Sc.card * 2 := by
    rw [← finrank_map_res_of_inj Sc K hKinj]
    have hle : K.map (res Sc) ≤ supSub V4 Sc := by
      rintro _ ⟨v, -, rfl⟩
      exact res_mem_supSub' Sc v
    have := Submodule.finrank_mono hle
    rwa [finrank_supSub, finrank_V4] at this
  -- the support count
  have hns := nsupp_eq_sum hcov hsupp hdist
  have hsplit := Finset.sum_filter_add_sum_filter_not R (fun r => asz X r % 8 = 4) (asz X)
  rw [← hS, ← hSc] at hsplit
  have hS4 : 4 * S.card ≤ ∑ r ∈ S, asz X r := by
    rw [mul_comm, ← smul_eq_mul, ← Finset.sum_const]
    apply Finset.sum_le_sum
    intro r hr
    have := one_le_asz X r
    have h4r := h4 r (mem_filter.1 hr).1
    omega
  have hSc8 : 8 * Sc.card ≤ ∑ r ∈ Sc, asz X r := by
    rw [mul_comm, ← smul_eq_mul, ← Finset.sum_const]
    apply Finset.sum_le_sum
    intro r hr
    have := one_le_asz X r
    have h4r := h4 r (mem_filter.1 hr).1
    have h8r := (mem_filter.1 hr).2
    omega
  omega

end PartC

/-! ## Part D: Claim U* from clean subspaces; the independent-atom case -/

section PartD

variable {n : ℕ}

/-- **Claim U* from a clean subspace.**  For type-zero `X` with atom representatives `R` whose
atom sizes are all divisible by `4`: a subspace `Y ≤ X` all of whose elements have clean partners
with `2 e'(X) ≤ dim Y` forces `8 e'(X) ≤ |supp X|`. -/
theorem ustar_of_clean_subspace {A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)}
    {X : Submodule (ZMod 2) (Fin n → V4)} (hTZ : TZ A₀ X) {R : Finset (Fin n)}
    (hcov : Covers X R) (hsupp : ∀ r ∈ R, ∃ x ∈ X, x r ≠ 0)
    (hdist : ∀ r ∈ R, ∀ r' ∈ R, SameZ X r r' → r = r') (h4 : ∀ r ∈ R, 4 ∣ asz X r)
    {Y : Submodule (ZMod 2) (Fin n → V4)} (hYX : Y ≤ X)
    (hclean : ∀ y ∈ Y, ∃ y' ∈ X, ∀ r ∈ R, (y' r = 0 ↔ y r = 0) ∧ (y r + y' r = 0 ↔ y r = 0))
    (hdim : 2 * eXs X ≤ finrank (ZMod 2) Y) : (8 : ℤ) * eXs X ≤ nsupp X := by
  have h8 : ∀ y ∈ Y, 8 ∣ wt (sv y) := by
    intro y hy
    obtain ⟨y', hy', hc⟩ := hclean y hy
    exact eight_dvd_of_clean hTZ hcov (hYX hy) hy' hc
  have h := four_finrank_le_nsupp hcov hsupp hdist h4 hYX h8
  have h' : (4 : ℤ) * finrank (ZMod 2) Y ≤ nsupp X := by exact_mod_cast h
  linarith

/-- Elements of `Dsp X` are constant on atoms and vanish off the support of `X`. -/
lemma Dsp_atom_const {X : Submodule (ZMod 2) (Fin n → V4)} {d : Fin n → ZMod 2}
    (hd : d ∈ Dsp X) :
    (∀ i r, SameZ X i r → d i = d r) ∧ (∀ i, (∀ x ∈ X, x i = 0) → d i = 0) := by
  induction hd using Submodule.span_induction with
  | mem v hv =>
    obtain ⟨x, hx, rfl⟩ := hv
    exact ⟨fun i r h => (qv_eq_qv_iff _ _).2 (h x hx),
      fun i h => by simp only [sv, h x hx, qv_zero]⟩
  | zero => exact ⟨fun _ _ _ => rfl, fun _ _ => rfl⟩
  | add a b _ _ ha hb =>
    exact ⟨fun i r h => by simp only [Pi.add_apply, ha.1 i r h, hb.1 i r h],
      fun i h => by simp only [Pi.add_apply, ha.2 i h, hb.2 i h, add_zero]⟩
  | smul c a _ ha =>
    exact ⟨fun i r h => by simp only [Pi.smul_apply, ha.1 i r h],
      fun i h => by simp only [Pi.smul_apply, ha.2 i h, smul_zero]⟩

/-- For any covering set of atom representatives, `dim Dsp X ≤ |R|`. -/
theorem finrank_Dsp_le_card {X : Submodule (ZMod 2) (Fin n → V4)} {R : Finset (Fin n)}
    (hcov : Covers X R) : finrank (ZMod 2) (Dsp X) ≤ R.card := by
  have hinj : ∀ d ∈ Dsp X, res R d = 0 → d = 0 := by
    intro d hd hres
    obtain ⟨hc1, hc2⟩ := Dsp_atom_const hd
    funext i
    by_cases hi : ∃ x ∈ X, x i ≠ 0
    · obtain ⟨r, hr, hir⟩ := hcov i hi
      rw [hc1 i r hir]
      have := congrFun hres r
      rwa [res_apply, if_pos hr] at this
    · push_neg at hi
      exact hc2 i hi
  rw [← finrank_map_res_of_inj R (Dsp X) hinj]
  have hle : (Dsp X).map (res R) ≤ supSub (ZMod 2) R := by
    rintro _ ⟨v, -, rfl⟩ i hi
    rw [res_apply, if_neg hi]
  have := Submodule.finrank_mono hle
  rwa [finrank_supSub, Module.finrank_self, mul_one] at this

/-- A linear test on the atom representatives that vanishes on every support vanishes on the
whole of `Dsp X`. -/
lemma dvd_two_of_Dsp {X : Submodule (ZMod 2) (Fin n → V4)} {R : Finset (Fin n)} (c : Fin n → ℕ)
    (hc : ∀ x ∈ X, 2 ∣ ∑ r ∈ R, (if x r = 0 then 0 else c r))
    {r₀ : Fin n} (hr₀ : r₀ ∈ R) {d : Fin n → ZMod 2} (hd : d ∈ Dsp X) (hd1 : d r₀ = 1)
    (hd0 : ∀ r ∈ R, r ≠ r₀ → d r = 0) : 2 ∣ c r₀ := by
  let φ : (Fin n → ZMod 2) →ₗ[ZMod 2] ZMod 2 :=
    ∑ r ∈ R, ((c r : ℕ) : ZMod 2) • LinearMap.proj (R := ZMod 2) (φ := fun _ : Fin n => ZMod 2) r
  have hφ : ∀ v, φ v = ∑ r ∈ R, ((c r : ℕ) : ZMod 2) * v r := by
    intro v
    simp [φ, LinearMap.sum_apply]
  have hle : Dsp X ≤ LinearMap.ker φ := by
    unfold Dsp
    rw [Submodule.span_le]
    rintro _ ⟨x, hx, rfl⟩
    rw [SetLike.mem_coe, LinearMap.mem_ker, hφ]
    have h2 := (ZMod.natCast_eq_zero_iff_even).2 (even_iff_two_dvd.2 (hc x hx))
    rw [← h2]
    push_cast
    apply sum_congr rfl
    intro r _
    rw [sv, qv_eq_ite]
    split_ifs <;> simp
  have h0 := hle hd
  rw [LinearMap.mem_ker, hφ, Finset.sum_eq_single r₀ (fun r hr hne => by rw [hd0 r hr hne,
    mul_zero]) (fun h => absurd hr₀ h), hd1, mul_one] at h0
  exact even_iff_two_dvd.1 ((ZMod.natCast_eq_zero_iff_even).1 h0)

/-- **Claim U* for independent atom indicators.**  If some covering set `R` of atom
representatives has at most `dim Dsp X` elements (the atom indicators are linearly independent),
then every type-zero configuration satisfies `8 e'(X) ≤ |supp X|`. -/
theorem ustar_of_full_rank {A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)}
    {X : Submodule (ZMod 2) (Fin n → V4)} (hTZ : TZ A₀ X) {R : Finset (Fin n)}
    (hcov : Covers X R) (hRD : R.card ≤ finrank (ZMod 2) (Dsp X)) :
    (8 : ℤ) * eXs X ≤ nsupp X := by
  classical
  have hDR := finrank_Dsp_le_card hcov
  -- `Dsp X` maps onto the coordinates `R`
  have hinj : ∀ d ∈ Dsp X, res R d = 0 → d = 0 := by
    intro d hd hres
    obtain ⟨hc1, hc2⟩ := Dsp_atom_const hd
    funext i
    by_cases hi : ∃ x ∈ X, x i ≠ 0
    · obtain ⟨r, hr, hir⟩ := hcov i hi
      rw [hc1 i r hir]
      have := congrFun hres r
      rwa [res_apply, if_pos hr] at this
    · push_neg at hi
      exact hc2 i hi
  have hle : (Dsp X).map (res R) ≤ supSub (ZMod 2) R := by
    rintro _ ⟨v, -, rfl⟩ i hi
    rw [res_apply, if_neg hi]
  have hmapeq : (Dsp X).map (res R) = supSub (ZMod 2) R := by
    apply Submodule.eq_of_le_of_finrank_eq hle
    rw [finrank_map_res_of_inj R (Dsp X) hinj, finrank_supSub, Module.finrank_self, mul_one]
    omega
  have hunit : ∀ r₀ ∈ R, ∃ d ∈ Dsp X, d r₀ = 1 ∧ ∀ r ∈ R, r ≠ r₀ → d r = 0 := by
    intro r₀ hr₀
    have hmem : (Pi.single r₀ 1 : Fin n → ZMod 2) ∈ supSub (ZMod 2) R := by
      intro i hi
      rw [Pi.single_apply, if_neg (fun h => hi (by rw [h]; exact hr₀))]
    rw [← hmapeq] at hmem
    obtain ⟨d, hd, hde⟩ := hmem
    refine ⟨d, hd, ?_, fun r hr hne => ?_⟩
    · have := congrFun hde r₀
      rwa [res_apply, if_pos hr₀, Pi.single_eq_same] at this
    · have := congrFun hde r
      rwa [res_apply, if_pos hr, Pi.single_apply, if_neg hne] at this
  -- atom data
  have hsupp : ∀ r ∈ R, ∃ x ∈ X, x r ≠ 0 := by
    intro r hr
    by_contra hcon
    push_neg at hcon
    obtain ⟨d, hd, hd1, -⟩ := hunit r hr
    rw [(Dsp_atom_const hd).2 r hcon] at hd1
    exact zero_ne_one hd1
  have hdist : ∀ r ∈ R, ∀ r' ∈ R, SameZ X r r' → r = r' := by
    intro r hr r' hr' hrr'
    by_contra hne
    obtain ⟨d, hd, hd1, hd0⟩ := hunit r hr
    have := (Dsp_atom_const hd).1 r r' hrr'
    rw [hd1, hd0 r' hr' (Ne.symm hne)] at this
    exact one_ne_zero this
  -- atom sizes are divisible by `4`
  have hDE := hTZ.1
  have h2 : ∀ r ∈ R, 2 ∣ asz X r := by
    intro r₀ hr₀
    obtain ⟨d, hd, hd1, hd0⟩ := hunit r₀ hr₀
    refine dvd_two_of_Dsp (asz X) (fun x hx => ?_) hr₀ hd hd1 hd0
    rw [← wt_sv_eq_sum hcov hdist hx]
    exact dvd_trans (by norm_num) (hDE x hx)
  have h4 : ∀ r ∈ R, 4 ∣ asz X r := by
    intro r₀ hr₀
    obtain ⟨d, hd, hd1, hd0⟩ := hunit r₀ hr₀
    have := dvd_two_of_Dsp (fun r => asz X r / 2) (fun x hx => ?_) hr₀ hd hd1 hd0
    · have h2r := h2 r₀ hr₀
      try simp only at this
      omega
    · show 2 ∣ ∑ r ∈ R, (if x r = 0 then 0 else asz X r / 2)
      have hw := wt_sv_eq_sum hcov hdist hx
      have e2 : (∑ r ∈ R, if x r = 0 then 0 else asz X r) =
          2 * ∑ r ∈ R, (if x r = 0 then 0 else asz X r / 2) := by
        rw [Finset.mul_sum]
        apply sum_congr rfl
        intro r hr
        split_ifs
        · rfl
        · exact (Nat.mul_div_cancel' (h2 r hr)).symm
      have := hDE x hx
      rw [hw, e2] at this
      omega
  -- the `F₄`-plane subspace
  have hY := finrank_Ycon hcov (X := X)
  have hdim : 2 * eXs X ≤ finrank (ZMod 2) (Ycon X R) := by
    unfold eXs
    have : finrank (ZMod 2) (Dsp X) = R.card := le_antisymm hDR hRD
    rw [this]
    omega
  exact ustar_of_clean_subspace hTZ hcov hsupp hdist h4 (Ycon_le X R)
    (fun y hy => clean_of_mem_Ycon hy) hdim

/-- The atom indicators of `X` are linearly independent: some covering set of atom
representatives has at most `dim Dsp X` elements.  (Since `dim Dsp X ≤ |R|` for every covering
set, `finrank_Dsp_le_card`, this says that the number of atoms equals `dim Dsp X`.) -/
def AtomIndep (X : Submodule (ZMod 2) (Fin n → V4)) : Prop :=
  ∃ R : Finset (Fin n), Covers X R ∧ R.card ≤ finrank (ZMod 2) (Dsp X)

/-- **Claim U* holds for every type-zero configuration with independent atom indicators.** -/
theorem ustar_of_atomIndep {A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)}
    {X : Submodule (ZMod 2) (Fin n → V4)} (hTZ : TZ A₀ X) (hX : AtomIndep X) :
    (8 : ℤ) * eXs X ≤ nsupp X := by
  obtain ⟨R, hcov, hRD⟩ := hX
  exact ustar_of_full_rank hTZ hcov hRD

/-- **Reduction of Claim U* to dependent atoms.**  Claim U* holds for all type-zero
configurations as soon as it holds for those in `RemainingClass2` whose atom indicators are
linearly dependent. -/
theorem ustar_of_remaining2_dep (A₀ : Submodule (ZMod 2) (Fin n → ZMod 2))
    (hU : ∀ X, TZ A₀ X → RemainingClass2 X → ¬ AtomIndep X → (8 : ℤ) * eXs X ≤ nsupp X) :
    ∀ X, TZ A₀ X → (8 : ℤ) * eXs X ≤ nsupp X :=
  ustar_of_remaining2 (TZ A₀) (TZ_mono A₀) (fun X hX hR => by
    by_cases h : AtomIndep X
    · exact ustar_of_atomIndep hX h
    · exact hU X hX hR h)

/-- **The diagonal bound at length 32 from Claim U* on dependent atoms.**  If Claim U* holds
for the type-zero configurations of `RemainingClass2` with linearly dependent atom indicators,
then every type-zero diagonal model satisfies `dim X + dim A₀ ≤ 36`, i.e. `r ≤ 20`. -/
theorem diag_bound_32_of_ustar_dep (A₀ : Submodule (ZMod 2) (Fin 32 → ZMod 2))
    (hU : ∀ X, TZ A₀ X → RemainingClass2 X → ¬ AtomIndep X → (8 : ℤ) * eXs X ≤ nsupp X)
    (X : Submodule (ZMod 2) (Fin 32 → V4)) (h4 : ∀ x ∈ X, 4 ∣ wt (sv x))
    (μ : (Fin 32 → V4) → (Fin 32 → ZMod 2))
    (hμ : ∀ x ∈ X, ∀ y ∈ X, μ (x + y) - μ x - μ y - betV x y ∈ A₀)
    (htyp : ∀ x ∈ X, ∀ a ∈ A₀, typN x (μ x + a) = 0) :
    finrank (ZMod 2) X + finrank (ZMod 2) A₀ ≤ 36 :=
  diag_bound_32_of_ustar A₀ (fun Y hY hR => by
    by_cases h : AtomIndep Y
    · exact ustar_of_atomIndep hY h
    · exact hU Y hY hR h) X h4 μ hμ htyp

end PartD

end B905.R49
