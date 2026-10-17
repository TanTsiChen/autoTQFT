import Mathlib

/-!
# The finite core of the five-eighths law B905

B905 (an AI-proposed conjecture): a holomorphic VOA of central charge `c` admits a faithful
anomaly-free action of `(ZMod 2)^n` only if `n ≤ 5c/8`; equivalently, the minimal central
charge of a VOA realizing `n` toric codes is `8⌈n/5⌉`. The VOA statements cannot be formalized
here. Its proofs at `c = 8` and `c = 16` reduce to three finite facts, formalized below.

* **c = 8 (character count).** An elementary abelian 2-group acts on the 248-dimensional
  weight-one space of `V_{E8}`, and every anomaly-free involution has adjoint trace `-8`
  (class 2B). The average of the character is the dimension of the invariants, which is
  nonnegative, so `|G| ≤ 32`.
* **Anomaly detection by cyclic restrictions.** A cubic multilinear polynomial over `ZMod 2`
  with zero constant term that vanishes on every vector is zero. This is the polynomial
  identity behind detecting the full `H³((ZMod 2)^r, U(1))` anomaly by cyclic restrictions.
* **c = 16 (triply-even codes).** An anomaly-free rank-11 group would produce a triply-even
  binary code of length 32 and dimension 11. The bound `dim ≤ 10` at length 32, and `dim ≤ 5`
  at length 16 (attained by RM(1,4)), are what is needed.

**Part II (OPEN or possibly FALSE):** Liu's general bound `16 · dim C ≤ 5 n` for triply-even
codes of length `n`. Prove it, or prove its negation by an explicit code. Both are valuable.

Rules: do not change existing statements or definitions; add helper lemmas and NEW theorems
freely. If a statement is mis-formalized, say so in the summary and add a corrected version as
a new theorem.

Ported to Lean and Mathlib v4.35.0-rc3. The proofs use the current character-average
and orthogonal-complement APIs. The affected linear-algebra proofs select the canonical
additive group of `ZMod 2` locally, avoiding the general nilpotent/simple-group instance.
Statements and definitions are unchanged.
-/

open Finset

namespace B905

/-! ## c = 8: the character count -/

/-- If a finite group acts on a 248-dimensional complex representation and every
nonidentity element has character value `-8`, then the group has order at most 32. -/
theorem c8_count {G : Type} [Group G] [Fintype G] [DecidableEq G]
    (V : FDRep ℂ G) (hdim : Module.finrank ℂ V = 248)
    (htr : ∀ g : G, g ≠ 1 → V.character g = -8) : Fintype.card G ≤ 32 := by
  have hav := FDRep.average_char_eq_finrank_invariants V
  have hsum : ∑ g : G, V.character g = 256 - 8 * (Fintype.card G : ℂ) := by
    rw [← Finset.add_sum_erase _ _ (Finset.mem_univ (1 : G))]
    rw [Finset.sum_congr rfl (fun g hg => htr g (Finset.ne_of_mem_erase hg))]
    rw [FDRep.char_one, hdim, Finset.sum_const, Finset.card_erase_of_mem (Finset.mem_univ _),
      Finset.card_univ, nsmul_eq_mul]
    have h1 : 1 ≤ Fintype.card G := Fintype.card_pos
    push_cast [Nat.cast_sub h1]
    ring
  rw [hsum] at hav
  have key : (256 - 8 * (Fintype.card G : ℂ)) = (Fintype.card G : ℂ) *
      (Module.finrank ℂ (Representation.invariants V.ρ) : ℂ) := by
    rw [← hav, Nat.card_eq_fintype_card, ← mul_assoc,
      mul_inv_cancel₀ (Nat.cast_ne_zero.mpr Fintype.card_ne_zero), one_mul]
  have key' : (Fintype.card G : ℤ) * (Module.finrank ℂ (Representation.invariants V.ρ) : ℤ) =
      256 - 8 * (Fintype.card G : ℤ) := by
    exact_mod_cast key.symm
  have hnn : (0 : ℤ) ≤ (Fintype.card G : ℤ) *
      (Module.finrank ℂ (Representation.invariants V.ρ) : ℤ) := by positivity
  have : (Fintype.card G : ℤ) ≤ 32 := by linarith
  exact_mod_cast this

/-! ## Anomaly detection: cubic forms over ZMod 2 -/

/-- Indicator vector of a finite set of coordinates. -/
def ind {r : ℕ} (S : Finset (Fin r)) : Fin r → ZMod 2 := fun l => if l ∈ S then 1 else 0

lemma sum1_ind {r : ℕ} (a : Fin r → ZMod 2) (S : Finset (Fin r)) :
    (∑ i, a i * ind S i) = ∑ i ∈ S, a i := by
  have : ∀ i, a i * ind S i = if i ∈ S then a i else 0 := by
    intro i; unfold ind; split_ifs <;> ring
  rw [Finset.sum_congr rfl (fun i _ => this i), Finset.sum_ite_mem, Finset.univ_inter]

lemma sum_ind_aux {r : ℕ} (S : Finset (Fin r)) (F G : Fin r → ZMod 2)
    (h : ∀ i, F i = if i ∈ S then G i else 0) : (∑ i, F i) = ∑ i ∈ S, G i := by
  rw [Finset.sum_congr rfl (fun i _ => h i), Finset.sum_ite_mem, Finset.univ_inter]

lemma sum2_ind {r : ℕ} (b : Fin r → Fin r → ZMod 2) (S : Finset (Fin r)) :
    (∑ i, ∑ j, if i < j then b i j * ind S i * ind S j else 0) =
      ∑ i ∈ S, ∑ j ∈ S, if i < j then b i j else 0 := by
  apply sum_ind_aux
  intro i
  by_cases hi : i ∈ S
  · rw [ite_eq_left hi]
    apply sum_ind_aux
    intro j
    unfold ind; split_ifs <;> ring
  · rw [ite_eq_right hi]
    apply Finset.sum_eq_zero
    intro j _
    unfold ind; split_ifs <;> ring

lemma sum3_ind {r : ℕ} (c : Fin r → Fin r → Fin r → ZMod 2) (S : Finset (Fin r)) :
    (∑ i, ∑ j, ∑ k, if i < j ∧ j < k then c i j k * ind S i * ind S j * ind S k else 0) =
      ∑ i ∈ S, ∑ j ∈ S, ∑ k ∈ S, if i < j ∧ j < k then c i j k else 0 := by
  apply sum_ind_aux
  intro i
  by_cases hi : i ∈ S
  · rw [ite_eq_left hi]
    apply sum_ind_aux
    intro j
    by_cases hj : j ∈ S
    · rw [ite_eq_left hj]
      apply sum_ind_aux
      intro k
      unfold ind; split_ifs <;> ring
    · rw [ite_eq_right hj]
      apply Finset.sum_eq_zero
      intro k _
      unfold ind; split_ifs <;> ring
  · rw [ite_eq_right hi]
    apply Finset.sum_eq_zero
    intro j _
    apply Finset.sum_eq_zero
    intro k _
    unfold ind; split_ifs <;> ring

/-- A multilinear polynomial of degree at most three over `ZMod 2`, with zero constant term,
that vanishes identically has all coefficients zero. -/
theorem cubic_detect (r : ℕ) (a : Fin r → ZMod 2) (b : Fin r → Fin r → ZMod 2)
    (c : Fin r → Fin r → Fin r → ZMod 2)
    (h : ∀ x : Fin r → ZMod 2,
      (∑ i, a i * x i) + (∑ i, ∑ j, if i < j then b i j * x i * x j else 0)
        + (∑ i, ∑ j, ∑ k, if i < j ∧ j < k then c i j k * x i * x j * x k else 0) = 0) :
    (∀ i, a i = 0) ∧ (∀ i j, i < j → b i j = 0) ∧
      (∀ i j k, i < j → j < k → c i j k = 0) := by
  have hS : ∀ S : Finset (Fin r), (∑ i ∈ S, a i) + (∑ i ∈ S, ∑ j ∈ S, if i < j then b i j else 0)
      + (∑ i ∈ S, ∑ j ∈ S, ∑ k ∈ S, if i < j ∧ j < k then c i j k else 0) = 0 := by
    intro S
    have := h (ind S)
    rwa [sum1_ind, sum2_ind, sum3_ind] at this
  have ha : ∀ i, a i = 0 := by
    intro i
    have := hS {i}
    simp only [Finset.sum_singleton, lt_irrefl, false_and, ite_false, add_zero] at this
    exact this
  have hb : ∀ i j, i < j → b i j = 0 := by
    intro i j hij
    have hne : i ≠ j := ne_of_lt hij
    have hji : ¬ j < i := not_lt.mpr hij.le
    have := hS {i, j}
    simp only [Finset.sum_pair hne, ha, hij, hji, lt_irrefl, and_false, false_and, ite_true,
      ite_false, add_zero, zero_add] at this
    exact this
  refine ⟨ha, hb, ?_⟩
  intro i j k hij hjk
  have hik : i < k := lt_trans hij hjk
  have h1 : i ∉ ({j, k} : Finset (Fin r)) := by
    rw [Finset.mem_insert, Finset.mem_singleton, not_or]
    exact ⟨ne_of_lt hij, ne_of_lt hik⟩
  have h2 : j ∉ ({k} : Finset (Fin r)) := by
    rw [Finset.mem_singleton]; exact ne_of_lt hjk
  have hji : ¬ j < i := not_lt.mpr hij.le
  have hkj : ¬ k < j := not_lt.mpr hjk.le
  have hki : ¬ k < i := not_lt.mpr hik.le
  have := hS {i, j, k}
  simp only [Finset.sum_insert h1, Finset.sum_insert h2, Finset.sum_singleton, ha, hb,
    hij, hjk, hik, hji, hkj, hki, lt_irrefl, and_true, and_false, ite_true, ite_false, ite_self,
    add_zero, zero_add] at this
  exact this

/-! ## c = 16: triply-even binary codes -/

/-- Hamming weight of a binary word. -/
def weight {n : ℕ} (v : Fin n → ZMod 2) : ℕ := (univ.filter (fun i => v i ≠ 0)).card

/-- A binary linear code is triply even if every codeword has weight divisible by 8. -/
def TriplyEven {n : ℕ} (C : Submodule (ZMod 2) (Fin n → ZMod 2)) : Prop :=
  ∀ v ∈ C, 8 ∣ weight v

/-! ### Auxiliary results on binary codes -/

section Codes
open Module
variable {n : ℕ}

lemma zmod2_val_ne (a : ZMod 2) : (if a ≠ 0 then 1 else 0) = a.val := by
  revert a; decide

lemma weight_eq_sum (v : Fin n → ZMod 2) : weight v = ∑ i, (v i).val := by
  unfold weight
  rw [Finset.card_filter]
  exact Finset.sum_congr rfl (fun i _ => zmod2_val_ne (v i))

lemma weight_add_mul (x y : Fin n → ZMod 2) :
    weight (x + y) + 2 * weight (x * y) = weight x + weight y := by
  have key : ∀ a b : ZMod 2, (a + b).val + 2 * (a * b).val = a.val + b.val := by decide
  rw [weight_eq_sum, weight_eq_sum, weight_eq_sum, weight_eq_sum, Finset.mul_sum,
    ← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
  exact Finset.sum_congr rfl (fun i _ => key (x i) (y i))

lemma vec_mul_self (x : Fin n → ZMod 2) : x * x = x := by
  have key : ∀ a : ZMod 2, a * a = a := by decide
  funext i; exact key (x i)

lemma vec_add_self (x : Fin n → ZMod 2) : x + x = 0 := by
  have key : ∀ a : ZMod 2, a + a = 0 := by decide
  funext i; exact key (x i)

lemma weight_mul_le (s v : Fin n → ZMod 2) : weight (s * v) ≤ weight s := by
  have key : ∀ a b : ZMod 2, (a * b).val ≤ a.val := by decide
  rw [weight_eq_sum, weight_eq_sum]
  exact Finset.sum_le_sum (fun i _ => key (s i) (v i))

lemma eq_of_supp_weight {s v : Fin n → ZMod 2} (hv : s * v = v) (hw : weight v = weight s) :
    v = s := by
  have key : ∀ a b : ZMod 2, (a * b).val ≤ a.val := by decide
  have key2 : ∀ a b : ZMod 2, (a * b).val = a.val → a * b = a := by decide
  rw [← hv] at hw
  rw [weight_eq_sum, weight_eq_sum] at hw
  have := (Finset.sum_eq_sum_iff_of_le (fun i _ => key (s i) (v i))).1 hw
  funext i
  rw [← hv]
  exact key2 _ _ (this i (Finset.mem_univ i))

lemma eq_zero_of_weight_eq_zero {v : Fin n → ZMod 2} (hw : weight v = 0) : v = 0 := by
  unfold weight at hw
  rw [Finset.card_eq_zero, Finset.filter_eq_empty_iff] at hw
  funext i
  have := hw (Finset.mem_univ i)
  exact not_not.1 this

lemma weight_zero : weight (0 : Fin n → ZMod 2) = 0 := by
  unfold weight
  rw [Finset.card_eq_zero, Finset.filter_eq_empty_iff]
  intro i _ h; exact h rfl

lemma even_inter_of_dvd4 {x y : Fin n → ZMod 2} (hx : 4 ∣ weight x) (hy : 4 ∣ weight y)
    (hxy : 4 ∣ weight (x + y)) : 2 ∣ weight (x * y) := by
  have := weight_add_mul x y
  omega

/-- The standard dot product, as a bilinear form. -/
def dotB : LinearMap.BilinForm (ZMod 2) (Fin n → ZMod 2) :=
  LinearMap.mk₂ (ZMod 2) (fun v w => ∑ i, v i * w i)
    (fun a b c => by rw [← Finset.sum_add_distrib]; exact Finset.sum_congr rfl (fun i _ => by
      simp only [Pi.add_apply]; ring))
    (fun c a b => by rw [smul_eq_mul, Finset.mul_sum]; exact Finset.sum_congr rfl (fun i _ => by
      simp only [Pi.smul_apply, smul_eq_mul]; ring))
    (fun a b c => by rw [← Finset.sum_add_distrib]; exact Finset.sum_congr rfl (fun i _ => by
      simp only [Pi.add_apply]; ring))
    (fun c a b => by rw [smul_eq_mul, Finset.mul_sum]; exact Finset.sum_congr rfl (fun i _ => by
      simp only [Pi.smul_apply, smul_eq_mul]; ring))

lemma dotB_apply (v w : Fin n → ZMod 2) : dotB v w = ∑ i, v i * w i := rfl

lemma dotB_eq_weight (v w : Fin n → ZMod 2) : dotB v w = ((weight (v * w) : ℕ) : ZMod 2) := by
  rw [dotB_apply, weight_eq_sum, Nat.cast_sum]
  exact Finset.sum_congr rfl (fun i _ => (ZMod.natCast_zmod_val _).symm)

lemma dotB_isRefl : (dotB : LinearMap.BilinForm (ZMod 2) (Fin n → ZMod 2)).IsRefl := by
  intro v w h
  rw [dotB_apply] at h ⊢
  rw [← h]
  exact Finset.sum_congr rfl (fun i _ => mul_comm _ _)

lemma dotB_orthogonal_top :
    (dotB : LinearMap.BilinForm (ZMod 2) (Fin n → ZMod 2)).orthogonal ⊤ = ⊥ := by
  rw [eq_bot_iff]
  intro m hm
  rw [LinearMap.BilinForm.mem_orthogonal_iff] at hm
  rw [Submodule.mem_bot]
  funext i
  have := hm (Pi.single i 1) Submodule.mem_top
  rw [dotB_apply] at this
  rw [Pi.zero_apply, ← this, Finset.sum_eq_single i]
  · rw [Pi.single_eq_same, one_mul]
  · intro j _ hj; rw [Pi.single_eq_of_ne hj, zero_mul]
  · intro h; exact absurd (Finset.mem_univ i) h

/-- A self-orthogonal code supported on the support of `s` has dimension at most `|s|/2`. -/
theorem selfOrth_bound (s : Fin n → ZMod 2) (W : Submodule (ZMod 2) (Fin n → ZMod 2))
    (hsupp : ∀ v ∈ W, s * v = v) (horth : ∀ v ∈ W, ∀ w ∈ W, 2 ∣ weight (v * w)) :
    2 * finrank (ZMod 2) W ≤ weight s := by
  let : AddCommGroup (ZMod 2) := (ZMod.commRing 2).toAddCommGroup
  let r : (Fin n → ZMod 2) →ₗ[ZMod 2] ({i // s i ≠ 0} → ZMod 2) :=
    LinearMap.funLeft (ZMod 2) (ZMod 2) Subtype.val
  let U := LinearMap.ker r
  have hU : n ≤ finrank (ZMod 2) U + weight s := by
    have h1 : finrank (ZMod 2) (LinearMap.range r) + finrank (ZMod 2) U = n := by
      have := LinearMap.finrank_range_add_finrank_ker r
      rwa [Module.finrank_fintype_fun_eq_card, Fintype.card_fin] at this
    have h2 := Submodule.finrank_le (LinearMap.range r)
    rw [Module.finrank_fintype_fun_eq_card] at h2
    have h3 : Fintype.card {i // s i ≠ 0} = weight s := by
      rw [Fintype.card_subtype]; rfl
    omega
  have hmemU : ∀ u ∈ U, ∀ i, s i ≠ 0 → u i = 0 := by
    intro u hu i hi
    have : r u = 0 := hu
    exact congrFun this ⟨i, hi⟩
  have hWU : W ⊓ U = ⊥ := by
    rw [eq_bot_iff]
    intro v hv
    rw [Submodule.mem_inf] at hv
    rw [Submodule.mem_bot]
    funext i
    by_cases hi : s i = 0
    · rw [← hsupp v hv.1, Pi.mul_apply, hi, zero_mul, Pi.zero_apply]
    · exact hmemU v hv.2 i hi
  have hle : W ⊔ U ≤ dotB.orthogonal W := by
    rw [sup_le_iff]
    constructor
    · intro v hv
      rw [LinearMap.BilinForm.mem_orthogonal_iff]
      intro w hw
      rw [dotB_eq_weight]
      obtain ⟨k, hk⟩ := horth w hw v hv
      rw [hk, Nat.cast_mul]
      have : ((2 : ℕ) : ZMod 2) = 0 := by decide
      rw [this, zero_mul]
    · intro u hu
      rw [LinearMap.BilinForm.mem_orthogonal_iff]
      intro w hw
      rw [dotB_apply]
      apply Finset.sum_eq_zero
      intro i _
      by_cases hi : s i = 0
      · rw [← hsupp w hw, Pi.mul_apply, hi, zero_mul, zero_mul]
      · rw [hmemU u hu i hi, mul_zero]
  have h1 := Submodule.finrank_sup_add_finrank_inf_eq W U
  rw [hWU, finrank_bot] at h1
  have h2 := Submodule.finrank_mono hle
  have h3 := LinearMap.BilinForm.finrank_add_finrank_orthogonal
    (dotB_isRefl : (dotB : LinearMap.BilinForm (ZMod 2) (Fin n → ZMod 2)).IsRefl) W
  rw [dotB_orthogonal_top, inf_bot_eq, finrank_bot, Module.finrank_fintype_fun_eq_card,
    Fintype.card_fin] at h3
  omega

/-- Rank–nullity for a linear map restricted to a subspace. -/
lemma finrank_map_add_inf_ker (φ : (Fin n → ZMod 2) →ₗ[ZMod 2] (Fin n → ZMod 2))
    (T : Submodule (ZMod 2) (Fin n → ZMod 2)) :
    finrank (ZMod 2) (T.map φ) + finrank (ZMod 2) (T ⊓ LinearMap.ker φ : Submodule _ _) =
      finrank (ZMod 2) T := by
  let : AddCommGroup (ZMod 2) := (ZMod.commRing 2).toAddCommGroup
  have h := LinearMap.finrank_range_add_finrank_ker (φ.domRestrict T)
  rw [LinearMap.range_domRestrict, LinearMap.ker_domRestrict] at h
  rw [← Submodule.map_comap_subtype, Submodule.finrank_map_subtype_eq]
  exact h


/-- Hypotheses of the master bound: `P` is a doubly-even code supported in the support of `y`,
and `I ≤ P` is a subcode that is "4-orthogonal" to `P`. -/
def MHyp (y : Fin n → ZMod 2) (P I : Submodule (ZMod 2) (Fin n → ZMod 2)) : Prop :=
  (∀ p ∈ P, y * p = p) ∧ (∀ p ∈ P, 4 ∣ weight p) ∧ I ≤ P ∧
  (∀ g ∈ I, ∀ p ∈ P, 4 ∣ weight (g * p))

lemma selfOrth_of_doublyEven (W : Submodule (ZMod 2) (Fin n → ZMod 2))
    (h : ∀ v ∈ W, 4 ∣ weight v) : ∀ v ∈ W, ∀ w ∈ W, 2 ∣ weight (v * w) :=
  fun v hv w hw => even_inter_of_dvd4 (h v hv) (h w hw) (h _ (W.add_mem hv hw))

/-- The master bound: if `P` is a doubly-even code supported in `supp y` and `I ≤ P` satisfies
`4 ∣ wt (g * p)` for all `g ∈ I`, `p ∈ P`, then `8 (dim P + dim I) ≤ 5 |y|`.

Proof by strong induction on `|y|`. If `I` contains a word `g ∉ {0, y}`, split `supp y` into
`supp g` and `supp (y + g)`. Off `supp g` take `P' = (y + g) · P` and `I' = {h ∈ I | g h = 0}`.
On `supp g` take `E = g · I` and `K = {p ∈ P | g p = p}`, and use the pair `(E ⊔ K, E ⊓ K)`.
Both pairs again satisfy the hypotheses, and
`dim P + dim I = (dim (E ⊔ K) + dim (E ⊓ K)) + (dim P' + dim I')`.
Otherwise `I ⊆ {0, y}`, and the claim follows from `dim P ≤ |y| / 2`. Taking `P = I = C` for a
triply-even `C` of length `n` gives `16 dim C ≤ 5 n`. -/
theorem master_bound : ∀ w : ℕ, ∀ (y : Fin n → ZMod 2)
    (P I : Submodule (ZMod 2) (Fin n → ZMod 2)), weight y = w → MHyp y P I →
    8 * (finrank (ZMod 2) P + finrank (ZMod 2) I) ≤ 5 * w := by
  let : AddCommGroup (ZMod 2) := (ZMod.commRing 2).toAddCommGroup
  intro w
  induction w using Nat.strong_induction_on with
  | _ w ih =>
  intro y P I hyw hM
  obtain ⟨hPy, hP4, hIP, hIP4⟩ := hM
  have hPso : 2 * finrank (ZMod 2) P ≤ w := by
    rw [← hyw]
    exact selfOrth_bound y P hPy (selfOrth_of_doublyEven P hP4)
  by_cases hg : ∃ g ∈ I, g ≠ 0 ∧ g ≠ y
  · obtain ⟨g, hgI, hg0, hgy⟩ := hg
    have hgP : g ∈ P := hIP hgI
    have hyg : y * g = g := hPy g hgP
    -- weights
    have ha : weight (y + g) + weight g = w := by
      have := weight_add_mul y g
      rw [hyg] at this
      omega
    have ha0 : weight g ≠ 0 := fun h => hg0 (eq_zero_of_weight_eq_zero h)
    have haw : weight g ≠ w := fun h => hgy (eq_of_supp_weight hyg (by rw [h, hyw]))
    let φ := LinearMap.mulLeft (ZMod 2) (y + g)
    let ψ := LinearMap.mulLeft (ZMod 2) g
    have hφ : ∀ v, φ v = (y + g) * v := fun v => rfl
    have hψ : ∀ v, ψ v = g * v := fun v => rfl
    have hygP : ∀ p ∈ P, (y + g) * p = p + g * p := by
      intro p hp; rw [add_mul, hPy p hp]
    have hdimP := finrank_map_add_inf_ker φ P
    have hdimI := finrank_map_add_inf_ker ψ I
    have hsum := Submodule.finrank_sup_add_finrank_inf_eq (I.map ψ) (P ⊓ LinearMap.ker φ)
    -- membership facts
    have hK : ∀ k ∈ P ⊓ LinearMap.ker φ, k ∈ P ∧ g * k = k := by
      intro k hk
      have hkP : k ∈ P := (Submodule.mem_inf.1 hk).1
      have hk2 : (y + g) * k = 0 := LinearMap.mem_ker.1 (Submodule.mem_inf.1 hk).2
      rw [hygP k hkP] at hk2
      refine ⟨hkP, ?_⟩
      have h2 := congrArg (· + g * k) hk2
      rw [add_assoc, vec_add_self, add_zero, zero_add] at h2
      exact h2.symm
    have hT : ∀ t ∈ I ⊓ LinearMap.ker ψ, t ∈ I ∧ g * t = 0 := by
      intro t ht
      rw [Submodule.mem_inf, LinearMap.mem_ker, hψ] at ht
      exact ht
    -- the part on the support of `g`
    have hA : MHyp g (I.map ψ ⊔ P ⊓ LinearMap.ker φ) (I.map ψ ⊓ (P ⊓ LinearMap.ker φ)) := by
      refine ⟨?_, ?_, inf_le_sup, ?_⟩
      · intro q hq
        obtain ⟨e, ⟨h, _, rfl⟩, k, hk, rfl⟩ := Submodule.mem_sup.1 hq
        rw [mul_add, hψ, ← mul_assoc, vec_mul_self, (hK k hk).2]
      · intro q hq
        obtain ⟨e, ⟨h, hh, rfl⟩, k, hk, rfl⟩ := Submodule.mem_sup.1 hq
        rw [hψ]
        have h1 := weight_add_mul (g * h) k
        have h2 : 4 ∣ weight (g * h) := by rw [mul_comm]; exact hIP4 h hh g hgP
        have h3 := hP4 k (hK k hk).1
        have h4 : 4 ∣ weight (g * h * k) := by
          rw [show g * h * k = h * (g * k) by ring, (hK k hk).2]
          exact hIP4 h hh k (hK k hk).1
        omega
      · intro x hx q hq
        obtain ⟨⟨h, hh, hxh⟩, hxK⟩ := Submodule.mem_inf.1 hx
        rw [hψ] at hxh
        obtain ⟨hxP, hgx⟩ := hK x hxK
        obtain ⟨e, ⟨h', hh', rfl⟩, k, hk, rfl⟩ := Submodule.mem_sup.1 hq
        rw [hψ]
        obtain ⟨hkP, hgk⟩ := hK k hk
        have h1 := weight_add_mul (x * (g * h')) (x * k)
        rw [← mul_add] at h1
        have h2 : x * (g * h') * (x * k) = h * h' * k := by
          rw [show x * (g * h') * (x * k) = (x * x) * h' * (g * k) by ring, vec_mul_self, hgk,
            ← hxh, show g * h * h' * k = h * h' * (g * k) by ring, hgk]
        rw [h2] at h1
        have h3 : 4 ∣ weight (x * (g * h')) := by
          rw [show x * (g * h') = h' * (g * x) by ring, hgx]
          exact hIP4 h' hh' x hxP
        have h4 : 4 ∣ weight (x * k) := by
          rw [← hxh, show g * h * k = h * (g * k) by ring, hgk]
          exact hIP4 h hh k hkP
        have h5 : 2 ∣ weight (h * h' * k) := by
          have e1 := weight_add_mul (h * h') (h * k)
          rw [show h * h' * (h * k) = h * h' * k by
            rw [show h * h' * (h * k) = (h * h) * h' * k by ring, vec_mul_self], ← mul_add] at e1
          have e2 := hIP4 h hh (h' + k) (P.add_mem (hIP hh') hkP)
          have e3 := hIP4 h hh h' (hIP hh')
          have e4 := hIP4 h hh k hkP
          omega
        omega
    -- the part off the support of `g`
    have hB : MHyp (y + g) (P.map φ) (I ⊓ LinearMap.ker ψ) := by
      have hTs : ∀ t ∈ I ⊓ LinearMap.ker ψ, (y + g) * t = t := by
        intro t ht
        rw [hygP t (hIP (hT t ht).1), (hT t ht).2, add_zero]
      refine ⟨?_, ?_, ?_, ?_⟩
      · rintro _ ⟨p, _, rfl⟩
        rw [hφ, ← mul_assoc, vec_mul_self]
      · rintro _ ⟨p, hp, rfl⟩
        rw [hφ, hygP p hp]
        have h1 := weight_add_mul p (g * p)
        rw [show p * (g * p) = g * (p * p) by ring, vec_mul_self] at h1
        have h2 := hP4 p hp
        have h3 := hIP4 g hgI p hp
        omega
      · intro t ht
        exact ⟨t, hIP (hT t ht).1, by rw [hφ]; exact hTs t ht⟩
      · rintro t ht _ ⟨p, hp, rfl⟩
        rw [hφ, show t * ((y + g) * p) = ((y + g) * t) * p by ring, hTs t ht]
        exact hIP4 t (hT t ht).1 p hp
    have hrecA := ih (weight g) (by omega) g _ _ rfl hA
    have hrecB := ih (weight (y + g)) (by omega) (y + g) _ _ rfl hB
    omega
  · push Not at hg
    have hy0 : w ≠ 0 → y ≠ 0 := by
      intro hw h; rw [h, weight_zero] at hyw; exact hw hyw.symm
    by_cases hI0 : finrank (ZMod 2) I = 0
    · rw [hI0]; omega
    · have hTne : I ≠ ⊥ := fun h => hI0 (by rw [h, finrank_bot])
      obtain ⟨v, hvI, hv0⟩ := Submodule.exists_mem_ne_zero_of_ne_bot hTne
      have hvy : v = y := hg v hvI hv0
      have hyne : y ≠ 0 := by rw [← hvy]; exact hv0
      have hle : I ≤ Submodule.span (ZMod 2) {y} := by
        intro g hgI
        by_cases hg0 : g = 0
        · rw [hg0]; exact Submodule.zero_mem _
        · rw [hg g hgI hg0]; exact Submodule.mem_span_singleton_self y
      have h1 := Submodule.finrank_mono hle
      rw [finrank_span_singleton hyne] at h1
      have hw4 : 4 ∣ w := by rw [← hyw]; exact hP4 y (hIP (hvy ▸ hvI))
      have hw0 : w ≠ 0 := fun h => hyne (eq_zero_of_weight_eq_zero (hyw.trans h))
      by_cases hw8 : 8 ≤ w
      · omega
      · -- `w = 4`: then `P ⊆ {0, y}`
        have hw : w = 4 := by omega
        have hleP : P ≤ Submodule.span (ZMod 2) {y} := by
          intro p hp
          by_cases hp0 : p = 0
          · rw [hp0]; exact Submodule.zero_mem _
          · have hpw : weight p = 4 := by
              have e1 := weight_mul_le y p
              rw [hPy p hp] at e1
              have e2 := hP4 p hp
              have e3 : weight p ≠ 0 := fun h => hp0 (eq_zero_of_weight_eq_zero h)
              omega
            rw [eq_of_supp_weight (hPy p hp) (by rw [hpw, hyw, hw])]
            exact Submodule.mem_span_singleton_self y
        have h2 := Submodule.finrank_mono hleP
        rw [finrank_span_singleton hyne] at h2
        omega


lemma weight_one : weight (1 : Fin n → ZMod 2) = n := by
  unfold weight
  have h : ∀ i ∈ (univ : Finset (Fin n)), (1 : Fin n → ZMod 2) i ≠ 0 :=
    fun _ _ => (one_ne_zero : (1 : ZMod 2) ≠ 0)
  rw [Finset.filter_true_of_mem h, Finset.card_univ, Fintype.card_fin]

/-- A triply-even code `C` gives an instance `(P, I) = (C, C)` of the master bound. -/
lemma mhyp_of_triplyEven (C : Submodule (ZMod 2) (Fin n → ZMod 2)) (hC : TriplyEven C) :
    MHyp 1 C C := by
  refine ⟨fun p _ => one_mul p, fun p hp => Nat.dvd_trans (by norm_num) (hC p hp), le_rfl, ?_⟩
  intro g hg p hp
  have h1 := weight_add_mul g p
  have h2 := hC g hg
  have h3 := hC p hp
  have h4 := hC (g + p) (C.add_mem hg hp)
  omega

/-- Liu's bound `16 · dim C ≤ 5 n` for every triply-even code of length `n`. -/
theorem liu_bound (C : Submodule (ZMod 2) (Fin n → ZMod 2)) (hC : TriplyEven C) :
    16 * finrank (ZMod 2) C ≤ 5 * n := by
  have := master_bound n 1 C C weight_one (mhyp_of_triplyEven C hC)
  omega

end Codes

/-- Generators of RM(1,4): the all-ones word and the four coordinate functions on `F₂⁴`
(coordinate `i` of `Fin 16` is identified with the binary expansion of `i`). -/
def rmGen : Fin 5 → Fin 16 → ZMod 2 :=
  ![fun _ => 1, fun i => ((i.val % 2 : ℕ) : ZMod 2), fun i => ((i.val / 2 % 2 : ℕ) : ZMod 2),
    fun i => ((i.val / 4 % 2 : ℕ) : ZMod 2), fun i => ((i.val / 8 % 2 : ℕ) : ZMod 2)]

lemma rm_weights : ∀ a b c d e : ZMod 2,
    8 ∣ weight (a • rmGen 0 + b • rmGen 1 + c • rmGen 2 + d • rmGen 3 + e • rmGen 4) := by
  decide

lemma rm_eval : ∀ a b c d e : ZMod 2,
    (a • rmGen 0 + b • rmGen 1 + c • rmGen 2 + d • rmGen 3 + e • rmGen 4) 0 = a ∧
    (a • rmGen 0 + b • rmGen 1 + c • rmGen 2 + d • rmGen 3 + e • rmGen 4) 1 = a + b ∧
    (a • rmGen 0 + b • rmGen 1 + c • rmGen 2 + d • rmGen 3 + e • rmGen 4) 2 = a + c ∧
    (a • rmGen 0 + b • rmGen 1 + c • rmGen 2 + d • rmGen 3 + e • rmGen 4) 4 = a + d ∧
    (a • rmGen 0 + b • rmGen 1 + c • rmGen 2 + d • rmGen 3 + e • rmGen 4) 8 = a + e := by
  decide

lemma rmGen_linearIndependent : LinearIndependent (ZMod 2) rmGen := by
  let : AddCommGroup (ZMod 2) := (ZMod.commRing 2).toAddCommGroup
  rw [Fintype.linearIndependent_iff]
  intro g hg
  rw [Fin.sum_univ_five] at hg
  obtain ⟨h0, h1, h2, h3, h4⟩ := rm_eval (g 0) (g 1) (g 2) (g 3) (g 4)
  rw [hg, Pi.zero_apply] at h0 h1 h2 h3 h4
  have e0 : g 0 = 0 := h0.symm
  have e1 : g 1 = 0 := by rw [e0, zero_add] at h1; exact h1.symm
  have e2 : g 2 = 0 := by rw [e0, zero_add] at h2; exact h2.symm
  have e3 : g 3 = 0 := by rw [e0, zero_add] at h3; exact h3.symm
  have e4 : g 4 = 0 := by rw [e0, zero_add] at h4; exact h4.symm
  intro i
  fin_cases i
  · exact e0
  · exact e1
  · exact e2
  · exact e3
  · exact e4

/-- Length 16: a triply-even code has dimension at most 5. -/
theorem triplyEven_16 (C : Submodule (ZMod 2) (Fin 16 → ZMod 2)) (hC : TriplyEven C) :
    Module.finrank (ZMod 2) C ≤ 5 := by
  have := liu_bound C hC
  omega

/-- Equality at length 16: there is a triply-even code of length 16 and dimension 5
(the first-order Reed–Muller code RM(1,4)). -/
theorem triplyEven_16_sharp :
    ∃ C : Submodule (ZMod 2) (Fin 16 → ZMod 2), TriplyEven C ∧ Module.finrank (ZMod 2) C = 5 := by
  refine ⟨Submodule.span (ZMod 2) (Set.range rmGen), ?_, ?_⟩
  · intro v hv
    obtain ⟨g, rfl⟩ := (Submodule.mem_span_range_iff_exists_fun (ZMod 2)).1 hv
    rw [Fin.sum_univ_five]
    exact rm_weights _ _ _ _ _
  · rw [finrank_span_eq_card rmGen_linearIndependent, Fintype.card_fin]

/-- Length 32, the case used at central charge 16: a triply-even code has dimension at most 10. -/
theorem triplyEven_32 (C : Submodule (ZMod 2) (Fin 32 → ZMod 2)) (hC : TriplyEven C) :
    Module.finrank (ZMod 2) C ≤ 10 := by
  have := liu_bound C hC
  omega

/-! ## Part II (OPEN or possibly FALSE): Liu's general bound -/

/-- Liu-type bound: a triply-even code of length `n` has `16 · dim ≤ 5 n`. -/
theorem triplyEven_liu (n : ℕ) (C : Submodule (ZMod 2) (Fin n → ZMod 2)) (hC : TriplyEven C) :
    16 * Module.finrank (ZMod 2) C ≤ 5 * n := by
  exact liu_bound C hC

end B905

-- Audit the axioms of all six main theorems in the ported environment.
#print axioms B905.c8_count
#print axioms B905.cubic_detect
#print axioms B905.triplyEven_16
#print axioms B905.triplyEven_16_sharp
#print axioms B905.triplyEven_32
#print axioms B905.triplyEven_liu
