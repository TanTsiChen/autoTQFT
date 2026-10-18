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


/-! ## Round 2 targets (from the K10 lattice-VOA reduction; see COMBINATORIAL_CORE.md)

Part I (proved on paper): the weighted Liu bound (W) and the semispin numerical bound (S).
Part II (OPEN): the lattice matrix-and-phase inequality (L) of COMBINATORIAL_CORE.md. Formalize
it faithfully as NEW definitions and a NEW theorem `lattice_core_L`; then prove it or prove its
negation. Its proof would establish B905 for every lattice VOA.
-/


/-- Replicating coordinate `j` of a word `w j` times turns the `w`-weighted weight into the
Hamming weight. -/
lemma weight_replicate (n : ℕ) (w : Fin n → ℕ) (v : Fin n → ZMod 2) :
    weight (fun k : Fin (∑ j, w j) => v (finSigmaFinEquiv.symm k).1) =
      ∑ j, (if v j ≠ 0 then w j else 0) := by
  rw [weight_eq_sum]
  have h1 : (∑ k : Fin (∑ j, w j), (v (finSigmaFinEquiv.symm k).1).val) =
      ∑ x : (Σ j, Fin (w j)), (v x.1).val := by
    rw [← Equiv.sum_comp finSigmaFinEquiv]
    exact Finset.sum_congr rfl (fun x _ => by rw [Equiv.symm_apply_apply])
  rw [h1, Fintype.sum_sigma]
  refine Finset.sum_congr rfl (fun j _ => ?_)
  show ∑ _y : Fin (w j), (v j).val = _
  rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul, ← zmod2_val_ne]
  by_cases h : v j ≠ 0
  · rw [if_pos h, if_pos h, mul_one]
  · rw [if_neg h, if_neg h, mul_zero]

/-- W. Weighted triply-even bound: positive integer weights, all weighted weights divisible by 8. -/
theorem weighted_triplyEven (n : ℕ) (w : Fin n → ℕ) (hw : ∀ j, 0 < w j)
    (D : Submodule (ZMod 2) (Fin n → ZMod 2))
    (hD : ∀ v ∈ D, 8 ∣ ∑ j, (if v j ≠ 0 then w j else 0)) :
    16 * Module.finrank (ZMod 2) D ≤ 5 * ∑ j, w j := by
  let : AddCommGroup (ZMod 2) := (ZMod.commRing 2).toAddCommGroup
  let p : Fin (∑ j, w j) → Fin n := fun k => (finSigmaFinEquiv.symm k).1
  have hp : Function.Surjective p := by
    intro j
    refine ⟨finSigmaFinEquiv ⟨j, ⟨0, hw j⟩⟩, ?_⟩
    show (finSigmaFinEquiv.symm (finSigmaFinEquiv ⟨j, ⟨0, hw j⟩⟩)).1 = j
    rw [Equiv.symm_apply_apply]
  let R : (Fin n → ZMod 2) →ₗ[ZMod 2] (Fin (∑ j, w j) → ZMod 2) :=
    LinearMap.funLeft (ZMod 2) (ZMod 2) p
  have hR : Function.Injective R := LinearMap.funLeft_injective_of_surjective _ _ p hp
  have hT : TriplyEven (D.map R) := by
    rintro _ ⟨v, hv, rfl⟩
    have e : weight (R v) = ∑ j, (if v j ≠ 0 then w j else 0) := weight_replicate n w v
    rw [e]
    exact hD v hv
  have h1 := liu_bound (D.map R) hT
  rwa [← (Submodule.equivMapOfInjective R hR D).finrank_eq] at h1

lemma weight_single {m : ℕ} (i : Fin m) : weight (Pi.single i (1 : ZMod 2)) = 1 := by
  rw [weight_eq_sum, Finset.sum_eq_single i]
  · rw [Pi.single_eq_same]; rfl
  · intro j _ hj; rw [Pi.single_eq_of_ne hj]; rfl
  · intro h; exact absurd (Finset.mem_univ i) h

lemma two_mul_le_five_pow (u : ℕ) : 2 * (u + 5) ≤ 5 * 2 ^ (u + 1) := by
  induction u with
  | zero => norm_num
  | succ k ih =>
    have : 2 ^ (k + 1 + 1) = 2 * 2 ^ (k + 1) := by rw [pow_succ]; ring
    omega

/-- S. Semispin numerical bound: `2s + ε + dim D - 1 ≤ 5N/16`, written without subtraction. -/
theorem semispin_bound (N s ε d : ℕ) (hN : 32 ≤ N) (h16 : 16 ∣ N) (hε : ε ≤ 1)
    (hd : d = 2 ^ (s + ε)) (hdN : d ∣ N)
    (D : Submodule (ZMod 2) (Fin (N / d) → ZMod 2))
    (hD : ∀ v ∈ D, (8 / Nat.gcd 8 d) ∣ weight v) :
    2 * s + ε + Module.finrank (ZMod 2) D ≤ 5 * N / 16 + 1 := by
  let : AddCommGroup (ZMod 2) := (ZMod.commRing 2).toAddCommGroup
  have hdim : Module.finrank (ZMod 2) D ≤ N / d := by
    have := Submodule.finrank_le D
    rwa [Module.finrank_fintype_fun_eq_card, Fintype.card_fin] at this
  obtain ⟨q, hq⟩ := hdN
  have hd0 : 0 < d := by rw [hd]; positivity
  have hNd : N / d = q := by rw [hq]; exact Nat.mul_div_cancel_left q hd0
  have h2s : 2 * s + ε ≤ 2 * (s + ε) := by omega
  rcases (show s + ε = 0 ∨ s + ε = 1 ∨ s + ε = 2 ∨ s + ε = 3 ∨ s + ε = 4 ∨ 5 ≤ s + ε by omega)
    with h | h | h | h | h | h
  · -- `d = 1`: Liu's bound
    have hd1 : d = 1 := by rw [hd, h]; rfl
    have h8 : 8 / Nat.gcd 8 d = 8 := by rw [hd1]; rfl
    have hT : TriplyEven D := fun v hv => h8 ▸ hD v hv
    have := liu_bound D hT
    rw [hd1] at hq
    omega
  · -- `d = 2`: doubly-even codes are self-orthogonal
    have hd2 : d = 2 := by rw [hd, h]; rfl
    have h4 : 8 / Nat.gcd 8 d = 4 := by rw [hd2]; rfl
    have hso := selfOrth_bound 1 D (fun v _ => one_mul v)
      (selfOrth_of_doublyEven D (fun v hv => h4 ▸ hD v hv))
    rw [weight_one] at hso
    rw [hd2] at hq
    omega
  · -- `d = 4`: even codes are proper subspaces
    have hd4 : d = 4 := by rw [hd, h]; rfl
    have h2 : 8 / Nat.gcd 8 d = 2 := by rw [hd4]; rfl
    rw [hd4] at hq
    have hq0 : 0 < N / d := by omega
    have hne : D ≠ ⊤ := by
      intro htop
      have hmem : Pi.single (⟨0, hq0⟩ : Fin (N / d)) (1 : ZMod 2) ∈ D := htop ▸ Submodule.mem_top
      have := hD _ hmem
      rw [h2, weight_single] at this
      omega
    have hlt := Submodule.finrank_lt hne
    rw [Module.finrank_fintype_fun_eq_card, Fintype.card_fin] at hlt
    omega
  · have hd8 : d = 8 := by rw [hd, h]; rfl
    rw [hd8] at hq
    omega
  · have hd16 : d = 16 := by rw [hd, h]; rfl
    rw [hd16] at hq
    omega
  · obtain ⟨u, hu⟩ : ∃ u, s + ε = u + 5 := ⟨s + ε - 5, by omega⟩
    have hX := two_mul_le_five_pow u
    have hdX : d = 32 * 2 ^ u := by rw [hd, hu, pow_add]; ring
    have hX1 : 1 ≤ 2 ^ u := Nat.one_le_two_pow
    have hq1 : 1 ≤ q := by
      rcases Nat.eq_zero_or_pos q with h0 | h0
      · rw [h0, mul_zero] at hq; omega
      · exact h0
    have hY : 10 * 2 ^ u + q ≤ 10 * (2 ^ u * q) + 1 := by nlinarith
    have hNY : N = 32 * (2 ^ u * q) := by rw [hq, hdX]; ring
    have h2u : 2 ^ (u + 1) = 2 * 2 ^ u := by rw [pow_succ]; ring
    omega

namespace LatticeL
open Matrix

/-! ### Definitions for Statement L -/

/-- The Gram matrix data: a symmetric, positive-definite, even, unimodular integral `c × c`
matrix. -/
structure GramData (c : ℕ) where
  G : Matrix (Fin c) (Fin c) ℤ
  symm : Gᵀ = G
  posDef : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)
  evenDiag : ∀ i, 2 ∣ G i i
  det_one : G.det = 1

/-- The matrix `C` of Statement L: strict lower triangle of `G`, half the diagonal, zero above. -/
def lowerC {c : ℕ} (G : Matrix (Fin c) (Fin c) ℤ) : Matrix (Fin c) (Fin c) ℤ :=
  Matrix.of fun i j => if j < i then G i j else if i = j then G i i / 2 else 0

/-- The bit `F_S(x) = ∑_{i<j} (C - SᵀCS)_{ij} x_i x_j (mod 2)`. -/
def Fbit {c : ℕ} (G S : Matrix (Fin c) (Fin c) ℤ) (x : Fin c → ℤ) : ZMod 2 :=
  ((∑ i, ∑ j, if i < j then (lowerC G - Sᵀ * lowerC G * S) i j * x i * x j else 0 : ℤ) : ZMod 2)

/-- The lifted action of `A = F₂^r` on the lattice: isometries `S a` and phases
`t a ∈ (ℤ/m)^c`, `m = 2^(r+1)`, satisfying the cocycle equations and faithfulness. -/
structure LiftedAction {c : ℕ} (G : Matrix (Fin c) (Fin c) ℤ) (r : ℕ) where
  S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ
  t : (Fin r → ZMod 2) → Fin c → ZMod (2 ^ (r + 1))
  S_zero : S 0 = 1
  t_zero : t 0 = 0
  isometry : ∀ a, (S a)ᵀ * G * S a = G
  S_add : ∀ a b, S (a + b) = S a * S b
  cocycle : ∀ a b i, t (a + b) i =
    t b i + ∑ j, t a j * ((S b j i : ℤ) : ZMod (2 ^ (r + 1))) +
      (2 ^ r : ZMod (2 ^ (r + 1))) * (((Fbit G (S a) (fun k => S b k i)).val : ℕ) :
        ZMod (2 ^ (r + 1)))
  faithful : ∀ a, S a = 1 → t a = 0 → a = 0

/-- Fixed-lattice data: for each `a`, the columns of `U a` form a `ℤ`-basis of the saturated
kernel `{x ∈ ℤ^c | (S a - I) x = 0}`, and `b a` are the bits of item 4. -/
structure FixedData {c r : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) where
  d : (Fin r → ZMod 2) → ℕ
  U : ∀ a, Matrix (Fin c) (Fin (d a)) ℤ
  U_fixed : ∀ a, (L.S a - 1) * U a = 0
  U_spans : ∀ a (x : Fin c → ℤ), (L.S a - 1) *ᵥ x = 0 → ∃ y, U a *ᵥ y = x
  U_indep : ∀ a, Function.Injective (U a).mulVec
  b : ∀ a, Fin (d a) → ZMod 2
  b_spec : ∀ a j, ∑ i, L.t a i * ((U a i j : ℤ) : ZMod (2 ^ (r + 1))) +
      (2 ^ r : ZMod (2 ^ (r + 1))) * (((Fbit G (L.S a) (fun i => U a i j)).val : ℕ) :
        ZMod (2 ^ (r + 1))) =
    (2 ^ r : ZMod (2 ^ (r + 1))) * (((b a j).val : ℕ) : ZMod (2 ^ (r + 1)))

/-- The rational number `bᵀ H⁻¹ b`, `H = Uᵀ G U`, with `b` embedded as a `0/1` vector. -/
noncomputable def shiftNorm {c d : ℕ} (G : Matrix (Fin c) (Fin c) ℤ)
    (U : Matrix (Fin c) (Fin d) ℤ) (b : Fin d → ZMod 2) : ℚ :=
  (fun j => ((b j).val : ℚ)) ⬝ᵥ
    (((Uᵀ * G * U).map (Int.cast : ℤ → ℚ))⁻¹ *ᵥ (fun j => ((b j).val : ℚ)))

/-- Item 5 for the element `a`: `c - d_a + 2 bᵀ H⁻¹ b ∈ 8ℤ`, as an exact rational identity. -/
def TypeZero {c r : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r} (F : FixedData L)
    (a : Fin r → ZMod 2) : Prop :=
  ∃ k : ℤ, ((c : ℚ) - (F.d a : ℚ)) + 2 * shiftNorm G (F.U a) (F.b a) = 8 * k


/-! ### Toral part: helper lemmas -/

section Toral
variable {c r : ℕ}

lemma half_mul_intCast_eq_iff (x y : ℤ) :
    (2 ^ r : ZMod (2 ^ (r + 1))) * (x : ZMod (2 ^ (r + 1))) = 2 ^ r * (y : ZMod (2 ^ (r + 1))) ↔
      (x : ZMod 2) = (y : ZMod 2) := by
  have h1 : (2 ^ r : ZMod (2 ^ (r + 1))) * (x : ZMod (2 ^ (r + 1))) =
      (((2 ^ r * x : ℤ)) : ZMod (2 ^ (r + 1))) := by push_cast; ring
  have h2 : (2 ^ r : ZMod (2 ^ (r + 1))) * (y : ZMod (2 ^ (r + 1))) =
      (((2 ^ r * y : ℤ)) : ZMod (2 ^ (r + 1))) := by push_cast; ring
  rw [h1, h2, ZMod.intCast_eq_intCast_iff_dvd_sub, ZMod.intCast_eq_intCast_iff_dvd_sub]
  have h3 : (((2 ^ (r + 1) : ℕ) : ℤ)) = 2 ^ r * 2 := by push_cast; ring
  have h4 : 2 ^ r * y - 2 ^ r * x = 2 ^ r * (y - x) := by ring
  rw [h3, h4, mul_dvd_mul_iff_left (by positivity)]
  rfl

lemma two_torsion_eq (x : ZMod (2 ^ (r + 1))) (hx : 2 * x = 0) :
    x = 2 ^ r * ((((x.val / 2 ^ r : ℕ)) : ℤ) : ZMod (2 ^ (r + 1))) := by
  have hxv : x = (((x.val : ℕ) : ℤ) : ZMod (2 ^ (r + 1))) := by
    rw [Int.cast_natCast, ZMod.natCast_zmod_val]
  have h2 : (((2 * x.val : ℕ) : ℤ) : ZMod (2 ^ (r + 1))) = ((0 : ℤ) : ZMod (2 ^ (r + 1))) := by
    rw [Int.cast_zero, ← hx]
    conv_rhs => rw [hxv]
    push_cast; ring
  rw [ZMod.intCast_eq_intCast_iff_dvd_sub] at h2
  have h3 : 2 ^ r ∣ x.val := by
    have h4 : ((2 ^ r * 2 : ℕ) : ℤ) ∣ ((2 * x.val : ℕ) : ℤ) := by
      have : ((2 ^ (r + 1) : ℕ) : ℤ) = ((2 ^ r * 2 : ℕ) : ℤ) := by rw [pow_succ]
      rw [← this]
      have h5 := h2
      rw [zero_sub, dvd_neg] at h5
      exact h5
    rw [Int.natCast_dvd_natCast] at h4
    rw [mul_comm 2 x.val] at h4
    exact Nat.dvd_of_mul_dvd_mul_right (by norm_num) h4
  conv_lhs => rw [hxv]
  have h6 : ((x.val : ℕ) : ℤ) = 2 ^ r * ((x.val / 2 ^ r : ℕ) : ℤ) := by
    exact_mod_cast (Nat.mul_div_cancel' h3).symm
  rw [h6]
  push_cast
  ring

lemma Fbit_one (G : Matrix (Fin c) (Fin c) ℤ) (x : Fin c → ℤ) : Fbit G 1 x = 0 := by
  unfold Fbit
  have : lowerC G - (1 : Matrix (Fin c) (Fin c) ℤ)ᵀ * lowerC G * 1 = 0 := by
    rw [Matrix.transpose_one, Matrix.one_mul, Matrix.mul_one, sub_self]
  rw [this]
  have h0 : (∑ i, ∑ j, if i < j then (0 : Matrix (Fin c) (Fin c) ℤ) i j * x i * x j else 0 : ℤ)
      = 0 := by
    apply Finset.sum_eq_zero; intro i _
    apply Finset.sum_eq_zero; intro j _
    split_ifs
    · rw [Matrix.zero_apply, zero_mul, zero_mul]
    · rfl
  rw [h0, Int.cast_zero]

lemma Fbit_basis (G S : Matrix (Fin c) (Fin c) ℤ) (i : Fin c) :
    Fbit G S (fun k => (1 : Matrix (Fin c) (Fin c) ℤ) k i) = 0 := by
  unfold Fbit
  have h0 : (∑ k, ∑ l, if k < l then (lowerC G - Sᵀ * lowerC G * S) k l *
      (1 : Matrix (Fin c) (Fin c) ℤ) k i * (1 : Matrix (Fin c) (Fin c) ℤ) l i else 0 : ℤ) = 0 := by
    apply Finset.sum_eq_zero; intro k _
    apply Finset.sum_eq_zero; intro l _
    by_cases hkl : k < l
    · rw [if_pos hkl]
      by_cases hk : k = i
      · have hl : l ≠ i := fun h => absurd (h ▸ hk ▸ hkl) (lt_irrefl _)
        rw [Matrix.one_apply_ne hl, mul_zero]
      · rw [Matrix.one_apply_ne hk, mul_zero, zero_mul]
    · rw [if_neg hkl]
  rw [h0, Int.cast_zero]

lemma sum_mul_one_col {m : ℕ} (v : Fin c → ZMod m) (i : Fin c) :
    ∑ j, v j * (((1 : Matrix (Fin c) (Fin c) ℤ) j i : ℤ) : ZMod m) = v i := by
  rw [Finset.sum_eq_single i]
  · rw [Matrix.one_apply_eq, Int.cast_one, mul_one]
  · intro j _ hj; rw [Matrix.one_apply_ne hj, Int.cast_zero, mul_zero]
  · intro h; exact absurd (Finset.mem_univ i) h

variable {G : Matrix (Fin c) (Fin c) ℤ}

lemma LiftedAction.t_add_of_toral (L : LiftedAction G r) (a b : Fin r → ZMod 2)
    (hb : L.S b = 1) : L.t (a + b) = L.t a + L.t b := by
  funext i
  rw [L.cocycle a b i, hb, Fbit_basis, sum_mul_one_col]
  rw [ZMod.val_zero, Nat.cast_zero, mul_zero, add_zero, Pi.add_apply]
  exact add_comm _ _

lemma add_self_fun (a : Fin r → ZMod 2) : a + a = 0 := by
  have key : ∀ x : ZMod 2, x + x = 0 := by decide
  funext i; exact key (a i)

lemma LiftedAction.two_mul_t (L : LiftedAction G r) (a : Fin r → ZMod 2) (ha : L.S a = 1)
    (i : Fin c) : 2 * L.t a i = 0 := by
  have h := L.t_add_of_toral a a ha
  rw [add_self_fun, L.t_zero] at h
  have := congrFun h i
  rw [Pi.add_apply, Pi.zero_apply] at this
  rw [two_mul]; exact this.symm

end Toral

/-! ### Integer quadratic forms -/

section Quad

lemma intCast_bilin {R : Type*} [CommRing R] {n : ℕ} (M : Matrix (Fin n) (Fin n) ℤ)
    (v u : Fin n → ℤ) :
    (((v ⬝ᵥ (M *ᵥ u) : ℤ)) : R) =
      (fun i => (v i : R)) ⬝ᵥ (M.map (Int.cast : ℤ → R) *ᵥ fun i => (u i : R)) := by
  simp only [dotProduct, mulVec, Matrix.map_apply]
  push_cast
  rfl

lemma dotProduct_conj {n : ℕ} (A B : Matrix (Fin n) (Fin n) ℤ) (x : Fin n → ℤ) :
    x ⬝ᵥ ((A * B * Aᵀ) *ᵥ x) = (Aᵀ *ᵥ x) ⬝ᵥ (B *ᵥ (Aᵀ *ᵥ x)) := by
  rw [← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec, Matrix.dotProduct_mulVec x A,
    ← Matrix.mulVec_transpose]

lemma dotProduct_mulVec_symm {R : Type*} [CommRing R] {n : ℕ} (N : Matrix (Fin n) (Fin n) R)
    (hN : Nᵀ = N) (x y : Fin n → R) : y ⬝ᵥ (N *ᵥ x) = x ⬝ᵥ (N *ᵥ y) := by
  rw [Matrix.dotProduct_mulVec, ← Matrix.mulVec_transpose, hN, dotProduct_comm]

lemma quad_add {n : ℕ} (N : Matrix (Fin n) (Fin n) ℤ) (hN : Nᵀ = N) (x y : Fin n → ℤ) :
    (x + y) ⬝ᵥ (N *ᵥ (x + y)) = x ⬝ᵥ (N *ᵥ x) + 2 * (x ⬝ᵥ (N *ᵥ y)) + y ⬝ᵥ (N *ᵥ y) := by
  have hs := dotProduct_mulVec_symm N hN x y
  rw [Matrix.mulVec_add, add_dotProduct, dotProduct_add, dotProduct_add, hs]
  ring

lemma quad_smul_two {n : ℕ} (N : Matrix (Fin n) (Fin n) ℤ) (x z : Fin n → ℤ) :
    x ⬝ᵥ (N *ᵥ ((2 : ℤ) • z)) = 2 * (x ⬝ᵥ (N *ᵥ z)) := by
  rw [Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul]

lemma quad_two_smul {n : ℕ} (N : Matrix (Fin n) (Fin n) ℤ) (z : Fin n → ℤ) :
    ((2 : ℤ) • z) ⬝ᵥ (N *ᵥ ((2 : ℤ) • z)) = 4 * (z ⬝ᵥ (N *ᵥ z)) := by
  rw [Matrix.mulVec_smul, dotProduct_smul, smul_dotProduct, smul_eq_mul, smul_eq_mul]
  ring

/-- If `w ≡ w' (mod 2)` then the quadratic values agree modulo 4. -/
lemma quad_mod_four {n : ℕ} (N : Matrix (Fin n) (Fin n) ℤ) (hN : Nᵀ = N) (w w' : Fin n → ℤ)
    (h : ∀ i, (w i : ZMod 2) = (w' i : ZMod 2)) :
    4 ∣ w ⬝ᵥ (N *ᵥ w) - w' ⬝ᵥ (N *ᵥ w') := by
  have hz : ∀ i, ∃ z : ℤ, w i = w' i + 2 * z := by
    intro i
    obtain ⟨z, hz⟩ := (ZMod.intCast_eq_intCast_iff_dvd_sub (w' i) (w i) 2).1 (h i).symm
    exact ⟨z, by push_cast at hz; linarith⟩
  choose z hz using hz
  have hw : w = w' + (2 : ℤ) • z := by
    funext i; rw [Pi.add_apply, Pi.smul_apply, smul_eq_mul, hz i]
  rw [hw, quad_add N hN, quad_smul_two, quad_two_smul]
  exact ⟨w' ⬝ᵥ (N *ᵥ z) + z ⬝ᵥ (N *ᵥ z), by ring⟩

/-- A vector over `F₂` is *singular* for `N` if it has an integral lift `w` with
`4 ∣ wᵀ N w`. -/
def QLift {n : ℕ} (N : Matrix (Fin n) (Fin n) ℤ) (x : Fin n → ZMod 2) : Prop :=
  ∃ w : Fin n → ℤ, (∀ i, (w i : ZMod 2) = x i) ∧ 4 ∣ w ⬝ᵥ (N *ᵥ w)

lemma bilin_zero_of_qlift {n : ℕ} (N : Matrix (Fin n) (Fin n) ℤ) (hN : Nᵀ = N)
    (x y : Fin n → ZMod 2) (hx : QLift N x) (hy : QLift N y) (hxy : QLift N (x + y)) :
    x ⬝ᵥ (N.map (Int.cast : ℤ → ZMod 2) *ᵥ y) = 0 := by
  obtain ⟨wx, hwx, h4x⟩ := hx
  obtain ⟨wy, hwy, h4y⟩ := hy
  obtain ⟨wxy, hwxy, h4xy⟩ := hxy
  have hm := quad_mod_four N hN (wx + wy) wxy (fun i => by
    rw [Pi.add_apply, Int.cast_add, hwx, hwy, hwxy, Pi.add_apply])
  rw [quad_add N hN] at hm
  have h2 : (2 : ℤ) ∣ wx ⬝ᵥ (N *ᵥ wy) := by omega
  have ex : x = fun i => (wx i : ZMod 2) := funext fun i => (hwx i).symm
  have ey : y = fun i => (wy i : ZMod 2) := funext fun i => (hwy i).symm
  rw [ex, ey, ← intCast_bilin]
  obtain ⟨k, hk⟩ := h2
  rw [hk, Int.cast_mul]
  have : ((2 : ℤ) : ZMod 2) = 0 := by decide
  rw [this, zero_mul]

/-- The key computation: for an element acting trivially on the lattice, the rational
congruence of item 5 says that the `F₂`-vector `e mod 2` has a singular lift for `adj G = G⁻¹`.
Here `U` is square and unimodular. -/
lemma quad_lift_sq {c : ℕ} (G : Matrix (Fin c) (Fin c) ℤ) (hdet : G.det = 1)
    (U : Matrix (Fin c) (Fin c) ℤ) (hsurj : ∀ x, ∃ y, U *ᵥ y = x) (e : Fin c → ℤ)
    (b : Fin c → ZMod 2) (hb : ∀ j, ((∑ i, e i * U i j : ℤ) : ZMod 2) = b j)
    (hcong : ∃ k : ℤ, ((c : ℚ) - (c : ℚ)) + 2 * shiftNorm G U b = 8 * k) :
    QLift G.adjugate (fun i => (e i : ZMod 2)) := by
  choose y hy using fun k : Fin c => hsurj (Pi.single k 1)
  let V : Matrix (Fin c) (Fin c) ℤ := Matrix.of fun i k => y k i
  have hUV : U * V = 1 := by
    ext i k
    have h1 := congrFun (hy k) i
    simp only [Matrix.mulVec, dotProduct] at h1
    rw [Matrix.mul_apply]
    simp only [V, Matrix.of_apply]
    rw [h1, Matrix.one_apply, Pi.single_apply]
  have hVU : V * U = 1 := mul_eq_one_comm.1 hUV
  set N := G.adjugate with hNdef
  have hGN : G * N = 1 := by rw [hNdef, Matrix.mul_adjugate, hdet, one_smul]
  have hH : (Uᵀ * G * U) * (V * N * Vᵀ) = 1 := by
    calc (Uᵀ * G * U) * (V * N * Vᵀ) = Uᵀ * G * (U * V) * N * Vᵀ := by
          simp only [Matrix.mul_assoc]
      _ = Uᵀ * (G * N) * Vᵀ := by rw [hUV, Matrix.mul_one]; simp only [Matrix.mul_assoc]
      _ = (V * U)ᵀ := by rw [hGN, Matrix.mul_one, Matrix.transpose_mul]
      _ = 1 := by rw [hVU, Matrix.transpose_one]
  have hH' : ((Uᵀ * G * U).map (Int.cast : ℤ → ℚ)) * ((V * N * Vᵀ).map (Int.cast : ℤ → ℚ))
      = 1 := by
    have := congrArg (Int.castRingHom ℚ).mapMatrix hH
    rw [map_mul, map_one] at this
    exact this
  let bZ : Fin c → ℤ := fun j => ((b j).val : ℤ)
  have hbq : (fun j => ((b j).val : ℚ)) = fun j => ((bZ j : ℤ) : ℚ) := by
    funext j; simp only [bZ, Int.cast_natCast]
  obtain ⟨k, hk⟩ := hcong
  rw [shiftNorm, Matrix.inv_eq_right_inv hH', hbq, ← intCast_bilin, dotProduct_conj] at hk
  have h4 : (Vᵀ *ᵥ bZ) ⬝ᵥ (N *ᵥ (Vᵀ *ᵥ bZ)) = 4 * k := by
    have : ((((Vᵀ *ᵥ bZ) ⬝ᵥ (N *ᵥ (Vᵀ *ᵥ bZ)) : ℤ)) : ℚ) = ((4 * k : ℤ) : ℚ) := by
      push_cast; linarith
    exact_mod_cast this
  refine ⟨Vᵀ *ᵥ bZ, ?_, ⟨k, h4⟩⟩
  have hz : ∀ j, ∃ z : ℤ, bZ j = (Uᵀ *ᵥ e) j + 2 * z := by
    intro j
    have e1 : (Uᵀ *ᵥ e) j = ∑ i, e i * U i j := by
      simp only [Matrix.mulVec, dotProduct, Matrix.transpose_apply]
      exact Finset.sum_congr rfl (fun i _ => mul_comm _ _)
    have e2 : (((Uᵀ *ᵥ e) j : ℤ) : ZMod 2) = ((bZ j : ℤ) : ZMod 2) := by
      rw [e1, hb j]; simp only [bZ, Int.cast_natCast, ZMod.natCast_zmod_val]
    obtain ⟨z, hz⟩ := (ZMod.intCast_eq_intCast_iff_dvd_sub _ _ 2).1 e2
    exact ⟨z, by push_cast at hz; linarith⟩
  choose z hz using hz
  have hbZ : bZ = Uᵀ *ᵥ e + (2 : ℤ) • z := by
    funext j; rw [Pi.add_apply, Pi.smul_apply, smul_eq_mul, hz j]
  have hw : Vᵀ *ᵥ bZ = e + (2 : ℤ) • (Vᵀ *ᵥ z) := by
    rw [hbZ, Matrix.mulVec_add, Matrix.mulVec_smul, Matrix.mulVec_mulVec, ← Matrix.transpose_mul,
      hUV, Matrix.transpose_one, Matrix.one_mulVec]
  intro i
  rw [hw, Pi.add_apply, Pi.smul_apply, smul_eq_mul, Int.cast_add, Int.cast_mul]
  have : ((2 : ℤ) : ZMod 2) = 0 := by decide
  rw [this, zero_mul, add_zero]

/-- Rectangular version: a `ℤ`-basis of `ℤ^c` has exactly `c` columns. -/
lemma quad_lift {c d : ℕ} (G : Matrix (Fin c) (Fin c) ℤ) (hdet : G.det = 1)
    (U : Matrix (Fin c) (Fin d) ℤ) (hsurj : ∀ x, ∃ y, U *ᵥ y = x)
    (hinj : Function.Injective U.mulVec) (e : Fin c → ℤ) (b : Fin d → ZMod 2)
    (hb : ∀ j, ((∑ i, e i * U i j : ℤ) : ZMod 2) = b j)
    (hcong : ∃ k : ℤ, ((c : ℚ) - (d : ℚ)) + 2 * shiftNorm G U b = 8 * k) :
    QLift G.adjugate (fun i => (e i : ZMod 2)) := by
  have hdc : d = c := by
    have h := (LinearEquiv.ofBijective (Matrix.mulVecLin U) ⟨hinj, fun x => hsurj x⟩).finrank_eq
    rwa [Module.finrank_fin_fun, Module.finrank_fin_fun] at h
  subst hdc
  exact quad_lift_sq G hdet U hsurj e b hb hcong

end Quad

/-! ### The toral kernel bound and its consequences -/

section Main
variable {c r : ℕ}

/-- The top bit of a `2`-torsion element of `ℤ/2^(r+1)`, as an integer. -/
def topBit (x : ZMod (2 ^ (r + 1))) : ℤ := ((x.val / 2 ^ r : ℕ) : ℤ)

/-- **Toral kernel bound.** For any data satisfying the hypotheses of Statement L, the subgroup
`K = {a | S a = I}` of elements acting trivially on the lattice satisfies `|K|² ≤ 2^c`,
i.e. `dim K ≤ c/2`. -/
theorem toral_kernel_card_sq_le (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) :
    (Nat.card {a // L.S a = 1}) ^ 2 ≤ 2 ^ c := by
  classical
  let : AddCommGroup (ZMod 2) := (ZMod.commRing 2).toAddCommGroup
  set N := Γ.G.adjugate with hNdef
  have hNsymm : Nᵀ = N := by
    have h := Matrix.adjugate_transpose Γ.G
    rw [Γ.symm] at h
    rw [hNdef]
    exact h
  let τ : (Fin r → ZMod 2) → Fin c → ZMod 2 := fun a i => ((topBit (L.t a i) : ℤ) : ZMod 2)
  have ht : ∀ a, L.S a = 1 → ∀ i,
      L.t a i = 2 ^ r * ((topBit (L.t a i) : ℤ) : ZMod (2 ^ (r + 1))) :=
    fun a ha i => two_torsion_eq _ (L.two_mul_t a ha i)
  -- additivity of `τ` on `K`
  have hadd : ∀ a b, L.S a = 1 → L.S b = 1 → τ (a + b) = τ a + τ b := by
    intro a b ha hb
    funext i
    have hab : L.S (a + b) = 1 := by rw [L.S_add, ha, hb, Matrix.one_mul]
    have e2 := congrFun (L.t_add_of_toral a b hb) i
    rw [Pi.add_apply] at e2
    rw [ht (a + b) hab i, ht a ha i, ht b hb i, ← mul_add, ← Int.cast_add] at e2
    have h3 := (half_mul_intCast_eq_iff _ _).1 e2
    show ((topBit (L.t (a + b) i) : ℤ) : ZMod 2) =
      ((topBit (L.t a i) : ℤ) : ZMod 2) + ((topBit (L.t b i) : ℤ) : ZMod 2)
    rw [h3, Int.cast_add]
  -- injectivity of `τ` on `K`
  have hinj : ∀ a b, L.S a = 1 → L.S b = 1 → τ a = τ b → a = b := by
    intro a b ha hb hτ
    have hab : L.S (a + b) = 1 := by rw [L.S_add, ha, hb, Matrix.one_mul]
    have h0 : τ (a + b) = 0 := by rw [hadd a b ha hb, hτ, add_self_fun]
    have ht0 : L.t (a + b) = 0 := by
      funext i
      rw [ht (a + b) hab i, Pi.zero_apply]
      have h1 : ((topBit (L.t (a + b) i) : ℤ) : ZMod 2) = ((0 : ℤ) : ZMod 2) := by
        rw [Int.cast_zero]; exact congrFun h0 i
      have h2 := (half_mul_intCast_eq_iff (r := r) _ _).2 h1
      rw [h2, Int.cast_zero, mul_zero]
    have h := L.faithful (a + b) hab ht0
    calc a = a + (b + b) := by rw [add_self_fun, add_zero]
      _ = (a + b) + b := (add_assoc _ _ _).symm
      _ = b := by rw [h, zero_add]
  -- singularity of `τ a` for `a ∈ K`
  have hlift : ∀ a, L.S a = 1 → QLift N (τ a) := by
    intro a ha
    by_cases ha0 : a = 0
    · refine ⟨0, fun i => ?_, ⟨0, by simp⟩⟩
      subst ha0
      show ((0 : ℤ) : ZMod 2) = ((topBit (L.t 0 i) : ℤ) : ZMod 2)
      rw [L.t_zero, Pi.zero_apply, topBit, ZMod.val_zero, Nat.zero_div]
      rfl
    · refine quad_lift Γ.G Γ.det_one (F.U a) (fun x => F.U_spans a x (by
        rw [ha, sub_self, Matrix.zero_mulVec])) (F.U_indep a) (fun i => topBit (L.t a i))
        (F.b a) (fun j => ?_) (hT a ha0)
      have hs := F.b_spec a j
      rw [ha, Fbit_one, ZMod.val_zero, Nat.cast_zero, mul_zero, add_zero] at hs
      have hsum : ∑ i, L.t a i * ((F.U a i j : ℤ) : ZMod (2 ^ (r + 1))) =
          2 ^ r * (((∑ i, topBit (L.t a i) * F.U a i j : ℤ)) : ZMod (2 ^ (r + 1))) := by
        rw [Int.cast_sum, Finset.mul_sum]
        refine Finset.sum_congr rfl (fun i _ => ?_)
        rw [Int.cast_mul]
        conv_lhs => rw [ht a ha i]
        ring
      have h1 := (half_mul_intCast_eq_iff (r := r) (∑ i, topBit (L.t a i) * F.U a i j)
        (((F.b a j).val : ℕ) : ℤ)).1 (by rw [Int.cast_natCast, ← hsum]; exact hs)
      rw [h1, Int.cast_natCast, ZMod.natCast_zmod_val]
  -- the bilinear form `xᵀ N y` over `F₂`
  let N2 : Matrix (Fin c) (Fin c) (ZMod 2) := N.map (Int.cast : ℤ → ZMod 2)
  have hN2symm : N2ᵀ = N2 := by
    ext i j
    have h := congrFun (congrFun hNsymm i) j
    show ((N j i : ℤ) : ZMod 2) = ((N i j : ℤ) : ZMod 2)
    rw [show N j i = N i j from h]
  let BN : LinearMap.BilinForm (ZMod 2) (Fin c → ZMod 2) := dotB.compl₂ (Matrix.mulVecLin N2)
  have hBN : ∀ x y, BN x y = x ⬝ᵥ (N2 *ᵥ y) := fun x y => rfl
  have hvanish : ∀ a b, L.S a = 1 → L.S b = 1 → BN (τ a) (τ b) = 0 := by
    intro a b ha hb
    have hab : L.S (a + b) = 1 := by rw [L.S_add, ha, hb, Matrix.one_mul]
    rw [hBN]
    exact bilin_zero_of_qlift N hNsymm _ _ (hlift a ha) (hlift b hb)
      (by rw [← hadd a b ha hb]; exact hlift (a + b) hab)
  have hrefl : BN.IsRefl := by
    intro x y h
    rw [hBN] at h ⊢
    rw [dotProduct_mulVec_symm N2 hN2symm]
    exact h
  -- nondegeneracy
  have hGN2 : Γ.G.map (Int.cast : ℤ → ZMod 2) * N2 = 1 := by
    have hGN : Γ.G * N = 1 := by rw [hNdef, Matrix.mul_adjugate, Γ.det_one, one_smul]
    have := congrArg (Int.castRingHom (ZMod 2)).mapMatrix hGN
    rw [map_mul, map_one] at this
    exact this
  have horth : BN.orthogonal ⊤ = ⊥ := by
    rw [eq_bot_iff]
    intro y hy
    rw [LinearMap.BilinForm.mem_orthogonal_iff] at hy
    have hmem : N2 *ᵥ y ∈ dotB.orthogonal ⊤ :=
      (LinearMap.BilinForm.mem_orthogonal_iff).2 (fun x _ => (hy x Submodule.mem_top : BN x y = 0))
    rw [dotB_orthogonal_top, Submodule.mem_bot] at hmem
    rw [Submodule.mem_bot]
    calc y = (Γ.G.map (Int.cast : ℤ → ZMod 2) * N2) *ᵥ y := by rw [hGN2, Matrix.one_mulVec]
      _ = 0 := by rw [← Matrix.mulVec_mulVec, hmem, Matrix.mulVec_zero]
  -- the subspace spanned by `τ (K)` is totally isotropic
  let T : Submodule (ZMod 2) (Fin c → ZMod 2) :=
    Submodule.span (ZMod 2) (τ '' {a | L.S a = 1})
  have hTle : T ≤ BN.orthogonal T := by
    rw [Submodule.span_le]
    rintro _ ⟨a, ha, rfl⟩
    have hker : T ≤ LinearMap.ker (LinearMap.flip BN (τ a)) := by
      rw [Submodule.span_le]
      rintro _ ⟨b, hb, rfl⟩
      exact LinearMap.mem_ker.2 (by rw [LinearMap.flip_apply]; exact hvanish b a hb ha)
    exact (LinearMap.BilinForm.mem_orthogonal_iff).2 (fun n hn =>
      (by have := LinearMap.mem_ker.1 (hker hn); rwa [LinearMap.flip_apply] at this :
        BN n (τ a) = 0))
  have hdimT : 2 * Module.finrank (ZMod 2) T ≤ c := by
    have h3 := LinearMap.BilinForm.finrank_add_finrank_orthogonal hrefl T
    rw [horth, inf_bot_eq, finrank_bot, Module.finrank_fintype_fun_eq_card,
      Fintype.card_fin] at h3
    have h2 := Submodule.finrank_mono hTle
    omega
  -- counting
  have hcard : Nat.card {a // L.S a = 1} ≤ 2 ^ Module.finrank (ZMod 2) T := by
    let f : {a // L.S a = 1} → T := fun a => ⟨τ a.1, Submodule.subset_span ⟨a.1, a.2, rfl⟩⟩
    have hf : Function.Injective f := by
      intro a b hab
      apply Subtype.ext
      exact hinj a.1 b.1 a.2 b.2 (congrArg Subtype.val hab)
    have h1 := Nat.card_le_card_of_injective f hf
    rw [Module.natCard_eq_pow_finrank (K := ZMod 2) (V := T), Nat.card_zmod] at h1
    exact h1
  calc (Nat.card {a // L.S a = 1}) ^ 2 ≤ (2 ^ Module.finrank (ZMod 2) T) ^ 2 :=
        Nat.pow_le_pow_left hcard 2
    _ = 2 ^ (2 * Module.finrank (ZMod 2) T) := by rw [← pow_mul, mul_comm]
    _ ≤ 2 ^ c := Nat.pow_le_pow_right (by norm_num) hdimT

variable {G : Matrix (Fin c) (Fin c) ℤ}

/-- Orbit counting: `|A| = |K| · |image of a ↦ S a|`. -/
theorem card_eq_kernel_mul_image (L : LiftedAction G r) :
    2 ^ r = Nat.card {a // L.S a = 1} * Nat.card (Set.range L.S) := by
  classical
  have h1 : (Finset.univ : Finset (Fin r → ZMod 2)).card = 2 ^ r := by
    rw [Finset.card_univ, Fintype.card_fun, ZMod.card, Fintype.card_fin]
  have hK : Nat.card {a // L.S a = 1} = (Finset.univ.filter (fun a => L.S a = 1)).card := by
    rw [Nat.card_eq_fintype_card, Fintype.card_subtype]
  have hI : Nat.card (Set.range L.S) = (Finset.univ.image L.S).card := by
    rw [Nat.card_eq_card_toFinset, Set.toFinset_range]
  have hfib : ∀ M ∈ Finset.univ.image L.S,
      (Finset.univ.filter (fun a => L.S a = M)).card =
        (Finset.univ.filter (fun a => L.S a = 1)).card := by
    intro M hM
    obtain ⟨a0, _, rfl⟩ := Finset.mem_image.1 hM
    have hsq : L.S a0 * L.S a0 = 1 := by rw [← L.S_add, add_self_fun, L.S_zero]
    apply Finset.card_nbij' (fun a => a0 + a) (fun a => a0 + a)
    · intro a ha
      simp only [Finset.coe_filter, Finset.mem_univ, true_and, Set.mem_setOf_eq] at ha ⊢
      rw [L.S_add, ha, hsq]
    · intro a ha
      simp only [Finset.coe_filter, Finset.mem_univ, true_and, Set.mem_setOf_eq] at ha ⊢
      rw [L.S_add, ha, Matrix.mul_one]
    · intro a _
      show a0 + (a0 + a) = a
      rw [← add_assoc, add_self_fun, zero_add]
    · intro a _
      show a0 + (a0 + a) = a
      rw [← add_assoc, add_self_fun, zero_add]
  rw [← h1, Finset.card_eq_sum_card_image L.S Finset.univ, Finset.sum_congr rfl hfib,
    Finset.sum_const, smul_eq_mul, hK, hI, mul_comm]

/-- **Statement L when the isometry image is small.** If the image of `a ↦ S a` has at most
`2^(c/8)` elements (stated as `|image|^8 ≤ 2^c`), then `8 r ≤ 5 c`. -/
theorem lattice_core_L_of_small_image (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (himg : (Nat.card (Set.range L.S)) ^ 8 ≤ 2 ^ c) : 8 * r ≤ 5 * c := by
  have hK := toral_kernel_card_sq_le Γ L F hT
  have hr := card_eq_kernel_mul_image L
  have key : 2 ^ (8 * r) ≤ 2 ^ (5 * c) := by
    calc 2 ^ (8 * r) = (2 ^ r) ^ 8 := by rw [← pow_mul, mul_comm]
      _ = ((Nat.card {a // L.S a = 1}) ^ 2) ^ 4 * (Nat.card (Set.range L.S)) ^ 8 := by
          rw [hr, mul_pow, ← pow_mul]
      _ ≤ (2 ^ c) ^ 4 * 2 ^ c := Nat.mul_le_mul (Nat.pow_le_pow_left hK 4) himg
      _ = 2 ^ (5 * c) := by rw [← pow_mul, ← pow_add]; congr 1; ring
  exact (Nat.pow_le_pow_iff_right (by norm_num)).1 key

/-- **Statement L for toral (purely phase) actions.** If every `S a` is the identity, then
`2 r ≤ c`; in particular `8 r ≤ 5 c`. -/
theorem lattice_core_L_toral (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (htor : ∀ a, L.S a = 1) : 2 * r ≤ c := by
  have hK := toral_kernel_card_sq_le Γ L F hT
  have hr := card_eq_kernel_mul_image L
  have hI : Nat.card (Set.range L.S) = 1 := by
    have : Set.range L.S = {1} := by
      ext M
      simp only [Set.mem_range, Set.mem_singleton_iff]
      exact ⟨fun ⟨a, ha⟩ => ha ▸ htor a, fun h => ⟨0, h ▸ htor 0⟩⟩
    rw [this, Nat.card_unique]
  rw [hI, mul_one] at hr
  rw [← hr, ← pow_mul, mul_comm] at hK
  exact (Nat.pow_le_pow_iff_right (by norm_num)).1 hK

theorem lattice_core_L_toral' (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (htor : ∀ a, L.S a = 1) : 8 * r ≤ 5 * c := by
  have := lattice_core_L_toral Γ L F hT htor
  omega

end Main

/-! ### Statement L (OPEN) -/

/-- **Statement L** of `COMBINATORIAL_CORE.md` (the lattice matrix-and-phase inequality).
Hypotheses: `c > 0`, `8 ∣ c`, `r ≤ 2c`; an even unimodular positive-definite Gram matrix;
a lifted action `(S, t)` of `F₂^r` satisfying the cocycle equations and faithfulness; saturated
fixed-lattice bases `U a` with bits `b a`; and the rational congruence for every `a ≠ 0`.
Conclusion: `8 r ≤ 5 c`.

This is OPEN: neither it nor its negation is proved here. Proved special cases:
`lattice_core_L_toral'` (all `S a = I`), `lattice_core_L_of_small_image`
(`|image of S|^8 ≤ 2^c`), and (later in this file, following K11) `lattice_core_L_of_maximal_toral`
(`dim K = c/2`), `lattice_core_L_of_image_le` (`dim B ≤ c/8 + 1`),
`lattice_core_L_of_index_le_two` and `lattice_core_L_of_cyclic_glue` (glue index `≤ 2` / cyclic
glue), `lattice_core_L_of_glue`, and (Round 3) `lattice_core_L_of_halfProj` /
`lattice_core_L_of_halfProj_defect` (integral half-projectors on `M`, any `dim K`; then
`8 r ≤ 5 c - 4 δ`) and `lattice_core_L_of_invariant_sublattice`; (Round 4, following K12)
`lattice_core_L_of_zero_bits` (all bits `b_a = 0`), `lattice_core_L_of_weighted_code` /
`lattice_core_L_of_fixed_corank` (triply-even sign code with `|K| ≤ |B|`), and the reduction
`LHoldsAt_of_no_minimal_counterexample` with `minimal_counterexample_structure`.
See `B905L_STATUS.md`. -/
theorem lattice_core_L (c r : ℕ) (hc : 0 < c) (h8 : 8 ∣ c) (hr : r ≤ 2 * c)
    (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) : 8 * r ≤ 5 * c := by
  sorry

/-! ### A sharp example: a toral action of rank 4 on `E₈`

This shows that the hypotheses of Statement L are satisfiable and that the toral bound
`2 r ≤ c` is attained (`c = 8`, `r = 4`). -/

section Example

/-- The Cartan matrix of `E₈` (Bourbaki labelling), a Gram matrix of the `E₈` lattice. -/
def E8 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![2, 0, -1, 0, 0, 0, 0, 0;
     0, 2, 0, -1, 0, 0, 0, 0;
     -1, 0, 2, -1, 0, 0, 0, 0;
     0, -1, -1, 2, -1, 0, 0, 0;
     0, 0, 0, -1, 2, -1, 0, 0;
     0, 0, 0, 0, -1, 2, -1, 0;
     0, 0, 0, 0, 0, -1, 2, -1;
     0, 0, 0, 0, 0, 0, -1, 2]

/-- The inverse of `E8`. -/
def E8inv : Matrix (Fin 8) (Fin 8) ℤ :=
  !![4, 5, 7, 10, 8, 6, 4, 2;
     5, 8, 10, 15, 12, 9, 6, 3;
     7, 10, 14, 20, 16, 12, 8, 4;
     10, 15, 20, 30, 24, 18, 12, 6;
     8, 12, 16, 24, 20, 15, 10, 5;
     6, 9, 12, 18, 15, 12, 8, 4;
     4, 6, 8, 12, 10, 8, 6, 3;
     2, 3, 4, 6, 5, 4, 3, 2]

/-- Laplace expansion along the first row, skipping zero entries (used to evaluate `det E8`). -/
def detLaplace : (n : ℕ) → Matrix (Fin n) (Fin n) ℤ → ℤ
  | 0, _ => 1
  | n + 1, M => ∑ j : Fin (n + 1),
      if M 0 j = 0 then 0 else
        (-1) ^ (j : ℕ) * M 0 j * detLaplace n (M.submatrix Fin.succ j.succAbove)

lemma detLaplace_eq : ∀ (n : ℕ) (M : Matrix (Fin n) (Fin n) ℤ), detLaplace n M = M.det
  | 0, M => by rw [detLaplace, Matrix.det_fin_zero]
  | n + 1, M => by
    rw [detLaplace, Matrix.det_succ_row_zero]
    refine Finset.sum_congr rfl (fun j _ => ?_)
    by_cases h : M 0 j = 0
    · rw [if_pos h, h, mul_zero, zero_mul]
    · rw [if_neg h, detLaplace_eq n]

lemma E8_det : E8.det = 1 := by
  rw [← detLaplace_eq]
  decide

lemma E8_symm : E8ᵀ = E8 := by decide

lemma E8_even : ∀ i, 2 ∣ E8 i i := by decide

lemma E8_mul_inv : E8 * E8inv = 1 := by decide

lemma E8_quad (x : Fin 8 → ℤ) : 4 * (x ⬝ᵥ (E8 *ᵥ x)) =
    (x 0 + 2 * x 1 - 2 * x 2) ^ 2 + (-x 0 + 2 * x 1 + 2 * x 2 - 2 * x 3) ^ 2 +
    (-x 0 + 2 * x 3 - 2 * x 4) ^ 2 + (-x 0 + 2 * x 4 - 2 * x 5) ^ 2 +
    (-x 0 + 2 * x 5 - 2 * x 6) ^ 2 + (-x 0 + 2 * x 6 - 2 * x 7) ^ 2 +
    (-x 0 + 2 * x 7) ^ 2 + (x 0) ^ 2 := by
  simp only [dotProduct, mulVec, Fin.sum_univ_eight, E8]
  simp
  ring

lemma E8_posDef (x : Fin 8 → ℤ) (hx : x ≠ 0) : 0 < x ⬝ᵥ (E8 *ᵥ x) := by
  have key := E8_quad x
  set L0 := x 0 + 2 * x 1 - 2 * x 2 with hL0
  set L1 := -x 0 + 2 * x 1 + 2 * x 2 - 2 * x 3 with hL1
  set L2 := -x 0 + 2 * x 3 - 2 * x 4 with hL2
  set L3 := -x 0 + 2 * x 4 - 2 * x 5 with hL3
  set L4 := -x 0 + 2 * x 5 - 2 * x 6 with hL4
  set L5 := -x 0 + 2 * x 6 - 2 * x 7 with hL5
  set L6 := -x 0 + 2 * x 7 with hL6
  set Q := x ⬝ᵥ (E8 *ᵥ x) with hQ
  by_contra hneg
  have hle : Q ≤ 0 := not_lt.1 hneg
  have z : ∀ y : ℤ, y ^ 2 ≤ 0 → y = 0 := fun y hy =>
    (pow_eq_zero_iff two_ne_zero).1 (le_antisymm hy (sq_nonneg y))
  have s0 := sq_nonneg L0
  have s1 := sq_nonneg L1
  have s2 := sq_nonneg L2
  have s3 := sq_nonneg L3
  have s4 := sq_nonneg L4
  have s5 := sq_nonneg L5
  have s6 := sq_nonneg L6
  have s7 := sq_nonneg (x 0)
  have h0 := z L0 (by linarith)
  have h1 := z L1 (by linarith)
  have h2 := z L2 (by linarith)
  have h3 := z L3 (by linarith)
  have h4 := z L4 (by linarith)
  have h5 := z L5 (by linarith)
  have h6 := z L6 (by linarith)
  have e0 : x 0 = 0 := z (x 0) (by linarith)
  have e7 : x 7 = 0 := by omega
  have e6 : x 6 = 0 := by omega
  have e5 : x 5 = 0 := by omega
  have e4 : x 4 = 0 := by omega
  have e3 : x 3 = 0 := by omega
  have e2 : x 2 = 0 := by omega
  have e1 : x 1 = 0 := by omega
  apply hx
  funext i
  fin_cases i
  exacts [e0, e1, e2, e3, e4, e5, e6, e7]

/-- The `E₈` lattice as Gram data. -/
def E8Data : GramData 8 := ⟨E8, E8_symm, E8_posDef, E8_even, E8_det⟩

/-- The phase vectors of the example: a 4-dimensional totally singular subspace of `E₈/2E₈`. -/
def tauE (a : Fin 4 → ZMod 2) : Fin 8 → ZMod 2 := ![a 1, a 3, a 3, a 2, a 3, a 0, a 3, a 2]

lemma tauE_add (a b : Fin 4 → ZMod 2) (i : Fin 8) : tauE (a + b) i = tauE a i + tauE b i := by
  fin_cases i <;> rfl

lemma tauE_quad : ∀ a : Fin 4 → ZMod 2,
    4 ∣ (fun j => ((tauE a j).val : ℤ)) ⬝ᵥ (E8inv *ᵥ fun j => ((tauE a j).val : ℤ)) := by
  decide

/-- The toral lifted action of `F₂⁴` on `E₈`: `S a = I`, `t a = 16 · tauE a ∈ (ℤ/32)^8`. -/
def toralE8 : LiftedAction E8Data.G 4 where
  S := fun _ => 1
  t := fun a i => 2 ^ 4 * (((tauE a i).val : ℕ) : ZMod (2 ^ (4 + 1)))
  S_zero := rfl
  t_zero := by funext i; fin_cases i <;> rfl
  isometry := fun _ => by rw [Matrix.transpose_one, Matrix.one_mul, Matrix.mul_one]
  S_add := fun _ _ => (Matrix.mul_one 1).symm
  cocycle := by
    intro a b i
    show 2 ^ 4 * (((tauE (a + b) i).val : ℕ) : ZMod (2 ^ (4 + 1))) =
      2 ^ 4 * (((tauE b i).val : ℕ) : ZMod (2 ^ (4 + 1))) +
      ∑ j, 2 ^ 4 * (((tauE a j).val : ℕ) : ZMod (2 ^ (4 + 1))) *
        (((1 : Matrix (Fin 8) (Fin 8) ℤ) j i : ℤ) : ZMod (2 ^ (4 + 1))) +
      2 ^ 4 * (((Fbit E8Data.G 1 (fun k => (1 : Matrix (Fin 8) (Fin 8) ℤ) k i)).val : ℕ) :
        ZMod (2 ^ (4 + 1)))
    rw [Fbit_one, sum_mul_one_col, tauE_add]
    have key : ∀ x y : ZMod 2, (2 ^ 4 : ZMod (2 ^ (4 + 1))) * (((x + y).val : ℕ) : ZMod _) =
        2 ^ 4 * ((y.val : ℕ) : ZMod _) + 2 ^ 4 * ((x.val : ℕ) : ZMod _) +
          2 ^ 4 * (((0 : ZMod 2).val : ℕ) : ZMod _) := by decide
    exact key _ _
  faithful := by
    intro a _ ht
    have key : ∀ x : ZMod 2, (2 ^ 4 : ZMod (2 ^ (4 + 1))) * ((x.val : ℕ) : ZMod _) = 0 →
        x = 0 := by decide
    have hz : ∀ i, tauE a i = 0 := fun i => key _ (congrFun ht i)
    funext k
    fin_cases k
    exacts [hz 5, hz 0, hz 3, hz 1]

/-- Fixed-lattice data for `toralE8`: every `S a` is the identity, so `U a = I`. -/
def toralE8Fixed : FixedData toralE8 where
  d := fun _ => 8
  U := fun _ => 1
  U_fixed := fun _ => by
    show ((1 : Matrix (Fin 8) (Fin 8) ℤ) - 1) * 1 = 0
    rw [sub_self, Matrix.zero_mul]
  U_spans := fun _ x _ => ⟨x, Matrix.one_mulVec x⟩
  U_indep := fun _ x y h => by
    have h' : (1 : Matrix (Fin 8) (Fin 8) ℤ) *ᵥ x = 1 *ᵥ y := h
    rwa [Matrix.one_mulVec, Matrix.one_mulVec] at h'
  b := tauE
  b_spec := by
    intro a j
    show ∑ i, 2 ^ 4 * (((tauE a i).val : ℕ) : ZMod (2 ^ (4 + 1))) *
        (((1 : Matrix (Fin 8) (Fin 8) ℤ) i j : ℤ) : ZMod (2 ^ (4 + 1))) +
      2 ^ 4 * (((Fbit E8Data.G 1 (fun i => (1 : Matrix (Fin 8) (Fin 8) ℤ) i j)).val : ℕ) :
        ZMod (2 ^ (4 + 1))) = 2 ^ 4 * (((tauE a j).val : ℕ) : ZMod (2 ^ (4 + 1)))
    rw [sum_mul_one_col, Fbit_one, ZMod.val_zero, Nat.cast_zero, mul_zero, add_zero]

lemma toralE8_typeZero (a : Fin 4 → ZMod 2) : TypeZero toralE8Fixed a := by
  obtain ⟨k, hk⟩ := tauE_quad a
  refine ⟨k, ?_⟩
  show ((8 : ℕ) : ℚ) - ((8 : ℕ) : ℚ) + 2 * shiftNorm E8 1 (tauE a) = 8 * k
  have hinv : (((1 : Matrix (Fin 8) (Fin 8) ℤ)ᵀ * E8 * 1).map (Int.cast : ℤ → ℚ))⁻¹ =
      E8inv.map (Int.cast : ℤ → ℚ) := by
    apply Matrix.inv_eq_right_inv
    rw [Matrix.transpose_one, Matrix.one_mul, Matrix.mul_one]
    have := congrArg (Int.castRingHom ℚ).mapMatrix E8_mul_inv
    rw [map_mul, map_one] at this
    exact this
  have hbq : (fun j => ((tauE a j).val : ℚ)) = fun j => ((((tauE a j).val : ℤ)) : ℚ) := by
    funext j; rw [Int.cast_natCast]
  rw [shiftNorm, hinv, hbq, ← intCast_bilin, hk]
  push_cast
  ring

/-- **Sharpness of the toral bound and non-vacuity of Statement L's hypotheses.** There is data
satisfying all hypotheses of Statement L with `c = 8`, `r = 4` and all `S a = I`; so the bound
`2 r ≤ c` of `lattice_core_L_toral` is attained. -/
theorem toral_bound_attained :
    ∃ (Γ : GramData 8) (L : LiftedAction Γ.G 4) (F : FixedData L),
      (∀ a, a ≠ 0 → TypeZero F a) ∧ (∀ a, L.S a = 1) :=
  ⟨E8Data, toralE8, toralE8Fixed, fun a _ => toralE8_typeZero a, fun _ => rfl⟩

end Example

end LatticeL

end B905


open Matrix MeasureTheory

namespace B905.LatticeL.K11

/-- reduction `ZMod 4 → ZMod 2`. -/
abbrev red42 : ZMod 4 →+* ZMod 2 := ZMod.castHom (by norm_num : 2 ∣ 4) (ZMod 2)

lemma zmod4_cases : ∀ u : ZMod 4, (u * u = 1 ∧ red42 u = 1) ∨ red42 u = 0 := by decide

lemma zmod4_unit_iff (u : ZMod 4) : IsUnit u ↔ red42 u ≠ 0 := by
  constructor
  · intro h hu
    have := (h.map red42)
    rw [hu] at this
    exact not_isUnit_zero this
  · intro h
    rcases zmod4_cases u with ⟨h1, -⟩ | h0
    · exact isUnit_iff_exists_inv.2 ⟨u, h1⟩
    · exact absurd h0 h

/-- Over a ring of characteristic 2, the quadratic form of a symmetric matrix with zero
diagonal vanishes. -/
lemma quad_alt_zero {ι : Type*} [Fintype ι] (A : Matrix ι ι (ZMod 2)) (hA : Aᵀ = A)
    (hd : ∀ i, A i i = 0) (x : ι → ZMod 2) : x ⬝ᵥ (A *ᵥ x) = 0 := by
  classical
  have : x ⬝ᵥ (A *ᵥ x) = ∑ p : ι × ι, x p.1 * A p.1 p.2 * x p.2 := by
    simp only [dotProduct, mulVec, Finset.mul_sum, Fintype.sum_prod_type]
    refine Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun j _ => by ring))
  rw [this]
  refine Finset.sum_involution (fun p _ => (p.2, p.1)) ?_ ?_ (fun _ _ => Finset.mem_univ _) ?_
  · intro p _
    have h := congrFun (congrFun hA p.1) p.2
    simp only [transpose_apply] at h
    simp only
    rw [h]
    have : ∀ z : ZMod 2, z + z = 0 := by decide
    calc x p.1 * A p.1 p.2 * x p.2 + x p.2 * A p.1 p.2 * x p.1
        = (x p.1 * A p.1 p.2 * x p.2) + (x p.1 * A p.1 p.2 * x p.2) := by ring
      _ = 0 := this _
  · intro p _ hne heq
    apply hne
    have h1 : p.2 = p.1 := (Prod.ext_iff.1 heq).1
    rw [h1, hd, mul_zero, zero_mul]
  · intro p _; simp

/-- The discriminant congruence for even symmetric matrices with unit determinant over `ZMod 4`:
the size is even and `det = (-1)^(n/2)`. -/
theorem det_even_symm_zmod4 : ∀ (n : ℕ) {ι : Type} [Fintype ι] [DecidableEq ι],
    Fintype.card ι = n → ∀ M : Matrix ι ι (ZMod 4), Mᵀ = M → (∀ i, red42 (M i i) = 0) →
    IsUnit M.det → Even n ∧ M.det = (-1) ^ (n / 2) := by
  intro n
  induction n using Nat.strong_induction_on with
  | _ n ih =>
  intro ι _ _ hcard M hsym hdiag hunit
  rcases Nat.eq_zero_or_pos n with hn | hn
  · subst hn
    haveI : IsEmpty ι := Fintype.card_eq_zero_iff.1 hcard
    exact ⟨⟨0, rfl⟩, by rw [Matrix.det_isEmpty]; rfl⟩
  obtain ⟨i⟩ : Nonempty ι := Fintype.card_pos_iff.1 (hcard ▸ hn)
  -- some entry in row `i` is a unit
  have hrow : ∃ j, red42 (M i j) ≠ 0 := by
    by_contra hcon
    push_neg at hcon
    have h1 : (red42.mapMatrix M).det = 0 :=
      Matrix.det_eq_zero_of_row_eq_zero i (fun j => hcon j)
    rw [← RingHom.map_det] at h1
    exact (zmod4_unit_iff _).1 hunit h1
  obtain ⟨j, hj⟩ := hrow
  have hij : i ≠ j := by
    rintro rfl; exact hj (hdiag i)
  let p : ι → Prop := fun x => x = i ∨ x = j
  let f : Fin 2 ≃ {x // p x} :=
    { toFun := fun k => if k = 0 then ⟨i, Or.inl rfl⟩ else ⟨j, Or.inr rfl⟩
      invFun := fun x => if x.1 = i then 0 else 1
      left_inv := by
        intro k; fin_cases k
        · simp
        · simp [Ne.symm hij]
      right_inv := by
        rintro ⟨x, hx | hx⟩
        · subst hx; simp
        · subst hx; simp [Ne.symm hij] }
  let e : Fin 2 ⊕ {x // ¬ p x} ≃ ι := (Equiv.sumCongr f (Equiv.refl _)).trans (Equiv.sumCompl p)
  set M' := M.submatrix e e with hM'def
  have hdet : M'.det = M.det := Matrix.det_submatrix_equiv_self e M
  set A := M'.toBlocks₁₁ with hA
  set B := M'.toBlocks₁₂ with hB
  set C := M'.toBlocks₂₁ with hC
  set D := M'.toBlocks₂₂ with hD
  have hM' : fromBlocks A B C D = M' := fromBlocks_toBlocks M'
  have hA00 : A 0 0 = M i i := by simp [hA, hM'def, toBlocks₁₁, e, f]
  have hA01 : A 0 1 = M i j := by simp [hA, hM'def, toBlocks₁₁, e, f]
  have hA10 : A 1 0 = M j i := by simp [hA, hM'def, toBlocks₁₁, e, f]
  have hA11 : A 1 1 = M j j := by simp [hA, hM'def, toBlocks₁₁, e, f]
  have hMji : M j i = M i j := by
    have := congrFun (congrFun hsym i) j
    simpa using this
  have hsq : M i j * M i j = 1 := by
    rcases zmod4_cases (M i j) with h | h
    · exact h.1
    · exact absurd h hj
  have hprod : ∀ u v : ZMod 4, red42 u = 0 → red42 v = 0 → u * v = 0 := by decide
  have hdetA : A.det = -1 := by
    rw [det_fin_two, hA00, hA01, hA10, hA11, hMji, hprod _ _ (hdiag i) (hdiag j), hsq]
    ring
  haveI : Invertible A.det := ⟨-1, by rw [hdetA]; norm_num, by rw [hdetA]; norm_num⟩
  haveI : Invertible A := Matrix.invertibleOfDetInvertible A
  have hneg : Ring.inverse (-1 : ZMod 4) = -1 := by
    have := Ring.inverse_unit (-1 : (ZMod 4)ˣ)
    simpa using this
  have hinv : ⅟A = !![-(M j j), M i j; M i j, -(M i i)] := by
    rw [Matrix.invOf_eq_nonsing_inv, Matrix.inv_def, hdetA, adjugate_fin_two, hA00, hA01, hA10,
      hA11, hMji, hneg]
    ext a b; fin_cases a <;> fin_cases b <;> simp
  have hdetM : M.det = A.det * (D - C * ⅟A * B).det := by
    rw [← hdet, ← hM', det_fromBlocks₁₁]
  have hM'sym : M'ᵀ = M' := by
    rw [hM'def, Matrix.transpose_submatrix, hsym]
  have hBC : ∀ a b, B a b = C b a := by
    intro a b
    have := congrFun (congrFun hM'sym (Sum.inr b)) (Sum.inl a)
    simpa [hB, hC, toBlocks₁₂, toBlocks₂₁] using this
  have hDsym : ∀ a b, D a b = D b a := by
    intro a b
    have := congrFun (congrFun hM'sym (Sum.inr b)) (Sum.inr a)
    simpa [hD, toBlocks₂₂] using this
  set D' := D - C * ⅟A * B with hD'
  have hD'sym : D'ᵀ = D' := by
    ext a b
    simp only [hD', transpose_apply, Matrix.sub_apply, Matrix.mul_apply, Fin.sum_univ_two, hinv]
    simp [hBC, hDsym a b]
    ring
  have hD'diag : ∀ k, red42 (D' k k) = 0 := by
    let : AddCommGroup (ZMod 2) := (ZMod.commRing 2).toAddCommGroup
    intro k
    have hDk : red42 (D k k) = 0 := by
      have := hdiag (e (Sum.inr k))
      simpa [hD, toBlocks₂₂, hM'def] using this
    have h2 : (2 : ZMod 2) = 0 := rfl
    simp only [hD', Matrix.sub_apply, Matrix.mul_apply, Fin.sum_univ_two, hinv]
    simp only [hBC, of_apply, cons_val', cons_val_zero, cons_val_one, empty_val',
      cons_val_fin_one, red42.map_sub, red42.map_add, red42.map_mul, red42.map_neg, hDk,
      hdiag i, hdiag j]
    linear_combination (-(red42 (C k 0) * red42 (M i j) * red42 (C k 1))) * h2
  have hD'unit : IsUnit D'.det := by
    rw [hdetM, hdetA, neg_one_mul] at hunit
    simpa using hunit.neg
  have hcard2 : Fintype.card {x // p x} = 2 := by
    rw [← Fintype.card_congr f, Fintype.card_fin]
  have hle : 2 ≤ n := by
    rw [← hcard2, ← hcard]; exact Fintype.card_subtype_le p
  have hcard' : Fintype.card {x // ¬ p x} = n - 2 := by
    rw [Fintype.card_subtype_compl, hcard2, hcard]
  obtain ⟨hev, hdD⟩ := ih (n - 2) (by omega) hcard' D' hD'sym hD'diag hD'unit
  refine ⟨by obtain ⟨m, hm⟩ := hev; exact ⟨m + 1, by omega⟩, ?_⟩
  rw [hdetM, hdetA, hdD]
  obtain ⟨m, hm⟩ := hev
  have h1 : n / 2 = (n - 2) / 2 + 1 := by omega
  rw [h1, pow_succ]; ring


/-- An integer matrix that is positive definite on integer vectors is positive semidefinite on
real vectors. -/
lemma int_posDef_real_nonneg {n : ℕ} (G : Matrix (Fin n) (Fin n) ℤ)
    (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (x : Fin n → ℝ) :
    0 ≤ x ⬝ᵥ ((G.map (Int.cast : ℤ → ℝ)) *ᵥ x) := by
  have hF : ∀ y : Fin n → ℝ, y ⬝ᵥ ((G.map (Int.cast : ℤ → ℝ)) *ᵥ y) =
      ∑ i, ∑ j, y i * (G i j : ℝ) * y j := by
    intro y
    simp only [dotProduct, mulVec, map_apply, Finset.mul_sum]
    refine Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun j _ => by ring))
  have hdense : DenseRange (Pi.map (fun (_ : Fin n) (q : ℚ) => (q : ℝ))) :=
    DenseRange.piMap (fun _ => Rat.denseRange_cast)
  refine hdense.induction_on (p := fun y => 0 ≤ y ⬝ᵥ ((G.map (Int.cast : ℤ → ℝ)) *ᵥ y)) x ?_ ?_
  · have hc : Continuous fun y : Fin n → ℝ => ∑ i, ∑ j, y i * (G i j : ℝ) * y j := by
      fun_prop
    have : {y : Fin n → ℝ | 0 ≤ y ⬝ᵥ ((G.map (Int.cast : ℤ → ℝ)) *ᵥ y)} =
        {y | 0 ≤ ∑ i, ∑ j, y i * (G i j : ℝ) * y j} := by
      ext y; simp only [Set.mem_setOf_eq, hF]
    rw [this]
    exact isClosed_le continuous_const hc
  · intro q
    -- clear denominators
    set N : ℕ := ∏ i, (q i).den with hN
    have hNpos : 0 < N := Finset.prod_pos (fun i _ => (q i).pos)
    have hz : ∀ i, ∃ z : ℤ, (q i : ℝ) * N = z := by
      intro i
      refine ⟨(q i).num * ∏ j ∈ Finset.univ.erase i, ((q j).den : ℤ), ?_⟩
      have h1 : (N : ℝ) = (q i).den * ∏ j ∈ Finset.univ.erase i, ((q j).den : ℝ) := by
        rw [hN, Nat.cast_prod]; exact (Finset.mul_prod_erase _ _ (Finset.mem_univ i)).symm
      rw [h1, ← mul_assoc]
      have h2 : (q i : ℝ) * (q i).den = (q i).num := by
        have := Rat.mul_den_eq_num (q i)
        exact_mod_cast this
      rw [h2]; push_cast; ring
    choose z hz using hz
    have hq : ∀ i, (q i : ℝ) = (z i : ℝ) / N := by
      intro i; rw [← hz i]; field_simp
    show 0 ≤ (fun i => (q i : ℝ)) ⬝ᵥ ((G.map (Int.cast : ℤ → ℝ)) *ᵥ (fun i => (q i : ℝ)))
    rw [hF]
    simp only [hq]
    have hzG : (0 : ℝ) ≤ ∑ i, ∑ j, (z i : ℝ) * (G i j : ℝ) * (z j : ℝ) := by
      by_cases h0 : z = 0
      · simp [h0]
      · have := hpos z h0
        have h' : ((z ⬝ᵥ (G *ᵥ z) : ℤ) : ℝ) = ∑ i, ∑ j, (z i : ℝ) * (G i j : ℝ) * (z j : ℝ) := by
          simp only [dotProduct, mulVec, Finset.mul_sum]; push_cast
          refine Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun j _ => by ring))
        rw [← h']; exact_mod_cast this.le
    have : ∑ i, ∑ j, (z i : ℝ) / N * (G i j : ℝ) * ((z j : ℝ) / N) =
        (∑ i, ∑ j, (z i : ℝ) * (G i j : ℝ) * (z j : ℝ)) / ((N : ℝ) * N) := by
      rw [Finset.sum_div]
      refine Finset.sum_congr rfl (fun i _ => ?_)
      rw [Finset.sum_div]
      refine Finset.sum_congr rfl (fun j _ => ?_)
      field_simp
    rw [this]
    positivity

/-- Real positive definiteness of an integer Gram matrix that is positive definite on integer
vectors, symmetric and nonsingular. -/
lemma int_posDef_real_posDef {n : ℕ} (G : Matrix (Fin n) (Fin n) ℤ) (hsym : Gᵀ = G)
    (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (hdet : G.det ≠ 0) :
    (G.map (Int.cast : ℤ → ℝ)).PosDef := by
  set S := G.map (Int.cast : ℤ → ℝ) with hSdef
  have hSsym : Sᵀ = S := by rw [hSdef, ← Matrix.transpose_map, hsym]
  have hherm : S.IsHermitian := by
    rw [Matrix.IsHermitian, Matrix.conjTranspose_eq_transpose_of_trivial, hSsym]
  have hnn := int_posDef_real_nonneg G hpos
  have hdetS : S.det ≠ 0 := by
    rw [hSdef, show G.map (Int.cast : ℤ → ℝ) = (Int.castRingHom ℝ).mapMatrix G from rfl,
      ← RingHom.map_det]
    simpa using hdet
  refine Matrix.PosDef.of_dotProduct_mulVec_pos hherm (fun x hx => ?_)
  rw [star_trivial]
  rcases (hnn x).lt_or_eq with h | h
  · exact h
  exfalso
  -- `x` is in the kernel of `S`
  have hker : ∀ y : Fin n → ℝ, y ⬝ᵥ (S *ᵥ x) = 0 := by
    intro y
    set a := y ⬝ᵥ (S *ᵥ x)
    set b := y ⬝ᵥ (S *ᵥ y)
    have hb : 0 ≤ b := hnn y
    have hexp : ∀ t : ℝ, (x + t • y) ⬝ᵥ (S *ᵥ (x + t • y)) = 2 * t * a + t ^ 2 * b := by
      intro t
      have hsymm : x ⬝ᵥ (S *ᵥ y) = a := by
        rw [Matrix.dotProduct_mulVec, ← Matrix.mulVec_transpose, hSsym, dotProduct_comm]
      rw [Matrix.mulVec_add, Matrix.mulVec_smul, dotProduct_add, add_dotProduct, add_dotProduct,
        dotProduct_smul, smul_dotProduct, smul_dotProduct, dotProduct_smul, ← h, hsymm]
      simp only [smul_eq_mul]; ring
    have h1 := hnn (x + (-a / (b + 1)) • y)
    rw [hexp] at h1
    have hb1 : 0 < b + 1 := by linarith
    have : 2 * (-a / (b + 1)) * a + (-a / (b + 1)) ^ 2 * b = - a ^ 2 * (b + 2) / (b + 1) ^ 2 := by
      field_simp; ring
    rw [this] at h1
    have h2 : 0 ≤ - a ^ 2 * (b + 2) := by
      have := mul_nonneg h1 (sq_nonneg (b + 1))
      rwa [div_mul_cancel₀ _ (by positivity)] at this
    nlinarith [sq_nonneg a]
  have hSx : S *ᵥ x = 0 := by
    funext i
    have := hker (Pi.single i 1)
    rwa [single_dotProduct, one_mul] at this
  apply hx
  have hu : IsUnit S.det := isUnit_iff_ne_zero.2 hdetS
  calc x = (S⁻¹ * S) *ᵥ x := by rw [Matrix.nonsing_inv_mul S hu, Matrix.one_mulVec]
    _ = 0 := by rw [← Matrix.mulVec_mulVec, hSx, Matrix.mulVec_zero]

/-- A real positive definite matrix is of the form `Bᵀ B`. -/
lemma exists_transpose_mul_self {n : ℕ} (S : Matrix (Fin n) (Fin n) ℝ) (hS : S.PosDef) :
    ∃ B : Matrix (Fin n) (Fin n) ℝ, Bᵀ * B = S := by
  have hd : ∀ i, 0 ≤ LDL.diagEntries hS i := by
    intro i
    have h1 : LDL.diag hS i i = LDL.diagEntries hS i := by
      simp [LDL.diag]
    rw [← h1, LDL.diag_eq_lowerInv_conj]
    exact (hS.posSemidef.mul_mul_conjTranspose_same _).diag_nonneg
  refine ⟨Matrix.diagonal (fun i => Real.sqrt (LDL.diagEntries hS i)) * (LDL.lower hS)ᴴ, ?_⟩
  rw [Matrix.transpose_mul, Matrix.diagonal_transpose, Matrix.conjTranspose_eq_transpose_of_trivial,
    Matrix.transpose_transpose, Matrix.mul_assoc, ← Matrix.mul_assoc (Matrix.diagonal _),
    Matrix.diagonal_mul_diagonal]
  have : (fun i => Real.sqrt (LDL.diagEntries hS i) * Real.sqrt (LDL.diagEntries hS i)) =
      LDL.diagEntries hS := by
    funext i; exact Real.mul_self_sqrt (hd i)
  rw [this, ← Matrix.conjTranspose_eq_transpose_of_trivial, ← Matrix.mul_assoc]
  exact LDL.lower_conj_diag hS

/-- `xᵀ G x` is even for a symmetric integer matrix with even diagonal. -/
lemma int_quad_even {n : ℕ} (G : Matrix (Fin n) (Fin n) ℤ) (hsym : Gᵀ = G)
    (heven : ∀ i, 2 ∣ G i i) (z : Fin n → ℤ) : 2 ∣ z ⬝ᵥ (G *ᵥ z) := by
  apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1
  have h := quad_alt_zero ((Int.castRingHom (ZMod 2)).mapMatrix G) ?_ ?_
    (fun i => ((z i : ℤ) : ZMod 2))
  · rw [← h]
    simp only [dotProduct, mulVec, RingHom.mapMatrix_apply, map_apply, Int.coe_castRingHom]
    push_cast; rfl
  · ext i j
    have := congrFun (congrFun hsym i) j
    simp only [transpose_apply] at this
    simp [this]
  · intro i
    simpa using (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).2 (heven i)


lemma volume_E1 : volume {x : Fin 4 → ℝ | ∑ i, |x i| ^ (2 : ℝ) < 1} =
    ENNReal.ofReal (Real.pi ^ 2 / 2) := by
  rw [MeasureTheory.volume_sum_rpow_lt_one (Fin 4) (by norm_num : (1 : ℝ) ≤ 2)]
  congr 1
  have h1 : Real.Gamma (1 / 2 + 1) = Real.sqrt Real.pi / 2 := by
    rw [Real.Gamma_add_one (by norm_num), Real.Gamma_one_half_eq]; ring
  have h2 : Real.Gamma ((Fintype.card (Fin 4) : ℝ) / 2 + 1) = 2 := by
    rw [Fintype.card_fin, show ((4 : ℕ) : ℝ) / 2 + 1 = ((2 : ℕ) : ℝ) + 1 by norm_num,
      Real.Gamma_nat_eq_factorial]
    norm_num [Nat.factorial]
  rw [h1, h2, Fintype.card_fin]
  have : (2 * (Real.sqrt Real.pi / 2)) ^ 4 = Real.pi ^ 2 := by
    rw [show 2 * (Real.sqrt Real.pi / 2) = Real.sqrt Real.pi by ring,
      show (4 : ℕ) = 2 * 2 by rfl, pow_mul, Real.sq_sqrt Real.pi_pos.le]
  rw [this]

/-- There is no positive definite even unimodular lattice of rank 4 (Minkowski's convex body
theorem). -/
theorem no_even_unimodular_rank_four (G : Matrix (Fin 4) (Fin 4) ℤ) (hsym : Gᵀ = G)
    (hpos : ∀ x : Fin 4 → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (heven : ∀ i, 2 ∣ G i i)
    (hdet : G.det = 1) : False := by
  set S := G.map (Int.cast : ℤ → ℝ) with hSdef
  have hS : S.PosDef := int_posDef_real_posDef G hsym hpos (by rw [hdet]; norm_num)
  obtain ⟨B, hB⟩ := exists_transpose_mul_self S hS
  have hdetS : S.det = 1 := by
    rw [hSdef, show G.map (Int.cast : ℤ → ℝ) = (Int.castRingHom ℝ).mapMatrix G from rfl,
      ← RingHom.map_det, hdet, map_one]
  have hdetB : B.det * B.det = 1 := by
    rw [← hdetS, ← hB, Matrix.det_mul, Matrix.det_transpose]
  -- the quadratic form in terms of `B`
  have hQ : ∀ x : Fin 4 → ℝ, x ⬝ᵥ (S *ᵥ x) = ∑ i, (B *ᵥ x) i ^ 2 := by
    intro x
    rw [← hB, ← Matrix.mulVec_mulVec, Matrix.dotProduct_mulVec, Matrix.vecMul_transpose]
    simp only [dotProduct, sq]
  set c : ℝ := 1 / Real.sqrt 2 with hc
  have hc2 : c ^ 2 = 1 / 2 := by
    rw [hc, div_pow, Real.sq_sqrt (by norm_num : (0 : ℝ) ≤ 2), one_pow]
  set f : (Fin 4 → ℝ) →ₗ[ℝ] (Fin 4 → ℝ) := Matrix.toLin' (c • B) with hf
  have hdetf : LinearMap.det f = c ^ 4 * B.det := by
    rw [hf, LinearMap.det_toLin', Matrix.det_smul, Fintype.card_fin]
  set s : Set (Fin 4 → ℝ) := {x | ∑ i, (B *ᵥ x) i ^ 2 < 2} with hs
  have hs_eq : s = f ⁻¹' {y : Fin 4 → ℝ | ∑ i, |y i| ^ (2 : ℝ) < 1} := by
    ext x
    simp only [hs, Set.mem_setOf_eq, Set.mem_preimage, hf, Matrix.toLin'_apply,
      Matrix.smul_mulVec, Pi.smul_apply, smul_eq_mul]
    have : ∑ i, |c * (B *ᵥ x) i| ^ (2 : ℝ) = (∑ i, (B *ᵥ x) i ^ 2) / 2 := by
      rw [Finset.sum_div]
      refine Finset.sum_congr rfl (fun i _ => ?_)
      rw [Real.rpow_two, sq_abs, mul_pow, hc2]; ring
    rw [this]
    constructor <;> intro h <;> linarith
  have hc4 : c ^ 4 = 1 / 4 := by
    rw [show (4 : ℕ) = 2 * 2 by rfl, pow_mul, hc2]; norm_num
  have hdetf_ne : LinearMap.det f ≠ 0 := by
    rw [hdetf, hc4]
    intro h
    have : B.det = 0 := by linarith
    rw [this] at hdetB; norm_num at hdetB
  have habs : |(LinearMap.det f)⁻¹| = 4 := by
    rw [hdetf, hc4, abs_inv, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 4)]
    have : |B.det| = 1 := by
      have h := congrArg abs hdetB
      rw [abs_mul, abs_one] at h
      have := abs_nonneg B.det
      nlinarith
    rw [this]; norm_num
  have hvol : volume s = ENNReal.ofReal (2 * Real.pi ^ 2) := by
    rw [hs_eq, MeasureTheory.Measure.addHaar_preimage_linearMap _ hdetf_ne, volume_E1, habs,
      ← ENNReal.ofReal_mul (by norm_num)]
    congr 1; ring
  -- Minkowski
  let b := Pi.basisFun ℝ (Fin 4)
  have hfund := ZSpan.isAddFundamentalDomain' b (volume : Measure (Fin 4 → ℝ))
  have hF : volume (ZSpan.fundamentalDomain b) = 1 := by
    rw [ZSpan.volume_fundamentalDomain]
    have : Matrix.of (Pi.basisFun ℝ (Fin 4)) = 1 := by
      ext i j; simp [Matrix.one_apply, Pi.single_apply, eq_comm]
    rw [this, Matrix.det_one, abs_one, ENNReal.ofReal_one]
  have hsymm : ∀ x ∈ s, -x ∈ s := by
    intro x hx
    simp only [hs, Set.mem_setOf_eq, Matrix.mulVec_neg, Pi.neg_apply, neg_sq] at hx ⊢
    exact hx
  have hconv : Convex ℝ s := by
    intro x hx y hy a b' ha hb hab
    simp only [hs, Set.mem_setOf_eq] at hx hy ⊢
    have hlin : B *ᵥ (a • x + b' • y) = a • (B *ᵥ x) + b' • (B *ᵥ y) := by
      rw [Matrix.mulVec_add, Matrix.mulVec_smul, Matrix.mulVec_smul]
    rw [hlin]
    have hpt : ∀ i, (a • (B *ᵥ x) + b' • (B *ᵥ y)) i ^ 2 ≤
        a * (B *ᵥ x) i ^ 2 + b' * (B *ᵥ y) i ^ 2 := by
      intro i
      simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]
      have hb' : b' = 1 - a := by linarith
      subst hb'
      nlinarith [sq_nonneg ((B *ᵥ x) i - (B *ᵥ y) i), mul_nonneg ha hb]
    calc ∑ i, (a • (B *ᵥ x) + b' • (B *ᵥ y)) i ^ 2
        ≤ ∑ i, (a * (B *ᵥ x) i ^ 2 + b' * (B *ᵥ y) i ^ 2) := Finset.sum_le_sum (fun i _ => hpt i)
      _ = a * ∑ i, (B *ᵥ x) i ^ 2 + b' * ∑ i, (B *ᵥ y) i ^ 2 := by
          rw [Finset.sum_add_distrib, Finset.mul_sum, Finset.mul_sum]
      _ < 2 := by
          rcases eq_or_lt_of_le ha with ha0 | ha0
          · subst ha0
            have : b' = 1 := by linarith
            subst this; simpa using hy
          · nlinarith [mul_lt_mul_of_pos_left hx ha0, mul_le_mul_of_nonneg_left hy.le hb]
  have hlt : volume (ZSpan.fundamentalDomain b) * 2 ^ Module.finrank ℝ (Fin 4 → ℝ) <
      volume s := by
    rw [hF, hvol, Module.finrank_fintype_fun_eq_card, Fintype.card_fin, one_mul]
    have hpi : (16 : ℝ) < 2 * Real.pi ^ 2 := by nlinarith [Real.pi_gt_three]
    rw [show (2 : ENNReal) ^ 4 = ENNReal.ofReal 16 by norm_num]
    exact (ENNReal.ofReal_lt_ofReal_iff (by positivity)).2 hpi
  haveI : Countable (Submodule.span ℤ (Set.range b)).toAddSubgroup := by
    have hsub : ((Submodule.span ℤ (Set.range b)).toAddSubgroup : Set (Fin 4 → ℝ)) ⊆
        Set.range (fun z : Fin 4 → ℤ => fun i => (z i : ℝ)) := by
      intro y hy
      obtain ⟨z, hz⟩ := (Submodule.mem_span_range_iff_exists_fun ℤ).1 hy
      refine ⟨z, ?_⟩
      rw [← hz]; funext j
      simp [b, Finset.sum_apply, Pi.single_apply]
    exact ((Set.countable_range _).mono hsub).to_subtype
  obtain ⟨x, hx0, hxs⟩ :=
    MeasureTheory.exists_ne_zero_mem_lattice_of_measure_mul_two_pow_lt_measure hfund hsymm
      hconv hlt
  -- `x` is an integer vector
  obtain ⟨z, hz⟩ := (Submodule.mem_span_range_iff_exists_fun ℤ).1 x.2
  have hxz : (x : Fin 4 → ℝ) = fun i => (z i : ℝ) := by
    rw [← hz]; funext j
    simp [b, Finset.sum_apply, Pi.single_apply]
  have hz0 : z ≠ 0 := by
    rintro rfl
    apply hx0
    ext j
    simp [hxz]
  have hval : ((z ⬝ᵥ (G *ᵥ z) : ℤ) : ℝ) = ∑ i, (B *ᵥ (x : Fin 4 → ℝ)) i ^ 2 := by
    rw [← hQ, hxz, hSdef]
    simp only [dotProduct, mulVec, map_apply]; push_cast; rfl
  have h1 := hpos z hz0
  have h2 := int_quad_even G hsym heven z
  have h3 : ((z ⬝ᵥ (G *ᵥ z) : ℤ) : ℝ) < 2 := by rw [hval]; exact hxs
  have h4 : z ⬝ᵥ (G *ᵥ z) < 2 := by exact_mod_cast h3
  omega

/-- An even unimodular integer matrix has size divisible by 4. -/
theorem four_dvd_of_even_unimodular {n : ℕ} (G : Matrix (Fin n) (Fin n) ℤ) (hsym : Gᵀ = G)
    (heven : ∀ i, 2 ∣ G i i) (hdet : G.det = 1) : 4 ∣ n := by
  set M := (Int.castRingHom (ZMod 4)).mapMatrix G with hM
  have hMdet : M.det = 1 := by rw [hM, ← RingHom.map_det, hdet, map_one]
  have hMsym : Mᵀ = M := by
    ext i j
    have := congrFun (congrFun hsym i) j
    simp only [transpose_apply] at this
    simp [hM, this]
  have hMdiag : ∀ i, red42 (M i i) = 0 := by
    intro i
    obtain ⟨k, hk⟩ := heven i
    rw [hM, RingHom.mapMatrix_apply, map_apply, hk, map_mul, map_mul, map_ofNat, map_ofNat]
    exact mul_eq_zero_of_left (by decide) _
  obtain ⟨hev, hdM⟩ := det_even_symm_zmod4 n (Fintype.card_fin n) M hMsym hMdiag
    (by rw [hMdet]; exact isUnit_one)
  rw [hMdet] at hdM
  have hev2 : Even (n / 2) := by
    by_contra hodd
    rw [Nat.not_even_iff_odd] at hodd
    rw [hodd.neg_one_pow] at hdM
    exact absurd hdM (by decide)
  obtain ⟨a, ha⟩ := hev
  obtain ⟨b, hb⟩ := hev2
  exact ⟨b, by omega⟩

/-- **Rank of an even unimodular positive definite lattice.** A positive definite, even,
unimodular integer Gram matrix of positive size `n` has `n ≥ 8`. (The size is divisible by `4`
by the discriminant congruence, and size `4` is excluded by Minkowski's theorem.) -/
theorem even_unimodular_rank_ge_eight {n : ℕ} (G : Matrix (Fin n) (Fin n) ℤ) (hsym : Gᵀ = G)
    (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (heven : ∀ i, 2 ∣ G i i)
    (hdet : G.det = 1) (hn : 0 < n) : 8 ≤ n := by
  obtain ⟨k, hk⟩ := four_dvd_of_even_unimodular G hsym heven hdet
  by_contra hlt
  have hn4 : n = 4 := by omega
  subst hn4
  exact no_even_unimodular_rank_four G hsym hpos heven hdet

end B905.LatticeL.K11


open Matrix

namespace B905.LatticeL

/-- The sign `χ_l(a) = (-1)^{l·a}` of the character `l ∈ F₂^r` of `A = F₂^r` at `a`. -/
def charSign {r : ℕ} (l a : Fin r → ZMod 2) : ℤ := if l ⬝ᵥ a = 0 then 1 else -1

/-- The character sublattice `L_l = {x ∈ ℤ^c | S a x = χ_l(a) x for all a}` of an action
`a ↦ S a` of `F₂^r` on `ℤ^c`. -/
def charLattice {c r : ℕ} (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ)
    (l : Fin r → ZMod 2) : Submodule ℤ (Fin c → ℤ) where
  carrier := {x | ∀ a, S a *ᵥ x = charSign l a • x}
  add_mem' := by
    intro x y hx hy a
    simp only [Set.mem_setOf_eq] at hx hy ⊢
    rw [Matrix.mulVec_add, hx a, hy a, smul_add]
  zero_mem' := by
    intro a
    simp
  smul_mem' := by
    intro k x hx a
    simp only [Set.mem_setOf_eq] at hx ⊢
    rw [Matrix.mulVec_smul, hx a, smul_comm]

/-- The character sum `L' = ∑_l L_l ⊆ ℤ^c` (an orthogonal direct sum for an isometric action). -/
def charSum {c r : ℕ} (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ) :
    Submodule ℤ (Fin c → ℤ) :=
  ⨆ l, charLattice S l

namespace K11

variable {c r : ℕ}

lemma charSign_add (l a b : Fin r → ZMod 2) :
    charSign l (a + b) = charSign l a * charSign l b := by
  unfold charSign
  rw [dotProduct_add]
  have : ∀ u v : ZMod 2, (if u + v = 0 then (1 : ℤ) else -1) =
      (if u = 0 then 1 else -1) * (if v = 0 then 1 else -1) := by decide
  exact this _ _

lemma charSign_mul_self (l a : Fin r → ZMod 2) : charSign l a * charSign l a = 1 := by
  unfold charSign; split_ifs <;> norm_num

lemma charSign_zero (l : Fin r → ZMod 2) : charSign l 0 = 1 := by
  simp [charSign]

lemma charSign_single (l : Fin r → ZMod 2) (i : Fin r) :
    charSign l (Pi.single i 1) = if l i = 0 then 1 else -1 := by
  simp [charSign, dotProduct_single]

/-- Orthogonality of characters of `F₂^r`. -/
lemma sum_charSign (a : Fin r → ZMod 2) :
    ∑ l, charSign l a = if a = 0 then (2 ^ r : ℤ) else 0 := by
  split_ifs with ha
  · subst ha
    simp [charSign_zero, Finset.card_univ, ZMod.card]
  · obtain ⟨i, hi⟩ : ∃ i, a i ≠ 0 := by
      by_contra h; push_neg at h; exact ha (funext h)
    have hflip : ∀ l, charSign (l + Pi.single i 1) a = - charSign l a := by
      intro l
      have h1 : (Pi.single i 1 : Fin r → ZMod 2) ⬝ᵥ a = 1 := by
        rw [single_dotProduct, one_mul]
        have : ∀ u : ZMod 2, u ≠ 0 → u = 1 := by decide
        exact this _ hi
      unfold charSign
      rw [add_dotProduct, h1]
      have : ∀ u : ZMod 2, (if u + 1 = 0 then (1 : ℤ) else -1) = -(if u = 0 then 1 else -1) := by
        decide
      exact this _
    have hsum : ∑ l, charSign l a = ∑ l, charSign (l + Pi.single i 1) a :=
      (Fintype.sum_equiv (Equiv.addRight (Pi.single i 1))
        (fun l => charSign (l + Pi.single i 1) a) (fun l => charSign l a) (fun _ => rfl)).symm
    simp only [hflip, Finset.sum_neg_distrib] at hsum
    linarith

/-- The (unnormalised) character projection `∑_a χ_l(a) S_a x`. -/
def charProj (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ) (l : Fin r → ZMod 2)
    (x : Fin c → ℤ) : Fin c → ℤ :=
  ∑ a, charSign l a • (S a *ᵥ x)

variable (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ)

lemma charProj_mem (hadd : ∀ a b, S (a + b) = S a * S b) (l : Fin r → ZMod 2)
    (x : Fin c → ℤ) : charProj S l x ∈ charLattice S l := by
  intro b
  unfold charProj
  rw [Matrix.mulVec_sum]
  simp only [Matrix.mulVec_smul, Matrix.mulVec_mulVec, ← hadd]
  rw [Finset.smul_sum]
  refine (Fintype.sum_equiv (Equiv.addLeft b) _ _ (fun a => ?_))
  simp only [Equiv.coe_addLeft, smul_smul, charSign_add]
  rw [← mul_assoc, charSign_mul_self, one_mul]

lemma sum_charProj (hS0 : S 0 = 1) (x : Fin c → ℤ) :
    ∑ l, charProj S l x = (2 ^ r : ℤ) • x := by
  unfold charProj
  rw [Finset.sum_comm]
  simp only [← Finset.sum_smul, sum_charSign]
  rw [Finset.sum_eq_single (0 : Fin r → ZMod 2)]
  · rw [if_pos rfl, hS0, Matrix.one_mulVec]
  · intro a _ ha; rw [if_neg ha, zero_smul]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma isometry_dot (G M : Matrix (Fin c) (Fin c) ℤ) (hM : Mᵀ * G * M = G) (x y : Fin c → ℤ) :
    (M *ᵥ x) ⬝ᵥ (G *ᵥ (M *ᵥ y)) = x ⬝ᵥ (G *ᵥ y) := by
  rw [dotProduct_comm, Matrix.dotProduct_mulVec, dotProduct_comm, ← Matrix.mulVec_transpose,
    Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, hM]

lemma charLattice_orth (G : Matrix (Fin c) (Fin c) ℤ) (hiso : ∀ a, (S a)ᵀ * G * S a = G)
    {l m : Fin r → ZMod 2} (hlm : l ≠ m) {x y : Fin c → ℤ} (hx : x ∈ charLattice S l)
    (hy : y ∈ charLattice S m) : x ⬝ᵥ (G *ᵥ y) = 0 := by
  obtain ⟨i, hi⟩ : ∃ i, l i ≠ m i := by
    by_contra h; push_neg at h; exact hlm (funext h)
  set a : Fin r → ZMod 2 := Pi.single i 1
  have hsign : charSign l a * charSign m a = -1 := by
    simp only [a, charSign_single]
    have : ∀ u v : ZMod 2, u ≠ v →
        (if u = 0 then (1 : ℤ) else -1) * (if v = 0 then 1 else -1) = -1 := by decide
    exact this _ _ hi
  have h := isometry_dot G (S a) (hiso a) x y
  rw [hx a, hy a, Matrix.mulVec_smul, smul_dotProduct, dotProduct_smul, smul_eq_mul,
    smul_eq_mul] at h
  have h2 : 2 * (x ⬝ᵥ (G *ᵥ y)) = 0 := by
    linear_combination (-h) + (x ⬝ᵥ (G *ᵥ y)) * hsign
  linarith

lemma S_eq_one_of_support (hS0 : S 0 = 1) (hadd : ∀ a b, S (a + b) = S a * S b)
    (a : Fin r → ZMod 2) (h : ∀ l, charLattice S l ≠ ⊥ → l ⬝ᵥ a = 0) : S a = 1 := by
  have hx : ∀ x : Fin c → ℤ, S a *ᵥ x = x := by
    intro x
    have h2 : (2 ^ r : ℤ) • (S a *ᵥ x) = (2 ^ r : ℤ) • x := by
      rw [← Matrix.mulVec_smul, ← sum_charProj S hS0 x, Matrix.mulVec_sum]
      refine Finset.sum_congr rfl (fun l _ => ?_)
      rw [charProj_mem S hadd l x a]
      by_cases hl : charLattice S l = ⊥
      · have : charProj S l x = 0 := by
          have hm := charProj_mem S hadd l x
          rw [hl] at hm
          exact (Submodule.mem_bot ℤ).1 hm
        rw [this, smul_zero]
      · rw [charSign, if_pos (h l hl), one_smul]
    exact smul_right_injective _ (by positivity : (2 ^ r : ℤ) ≠ 0) h2
  apply Matrix.toLin'.injective
  apply LinearMap.ext
  intro x
  rw [Matrix.toLin'_apply, Matrix.toLin'_apply, hx, Matrix.one_mulVec]

open Classical in
/-- The isometry image has at most `2^h` elements, where `h` is the number of nonzero
character lattices. -/
lemma card_range_le (hS0 : S 0 = 1) (hadd : ∀ a b, S (a + b) = S a * S b) :
    Nat.card (Set.range S) ≤ 2 ^ (Finset.univ.filter (fun l => charLattice S l ≠ ⊥)).card := by
  classical
  set X := Finset.univ.filter (fun l => charLattice S l ≠ ⊥) with hX
  let ψ : (Fin r → ZMod 2) → (X → ZMod 2) := fun a l => (l : Fin r → ZMod 2) ⬝ᵥ a
  have hfib : ∀ a b, ψ a = ψ b → S a = S b := by
    intro a b hab
    have h1 : S (a + b) = 1 := by
      apply S_eq_one_of_support S hS0 hadd
      intro l hl
      have hlX : l ∈ X := by rw [hX, Finset.mem_filter]; exact ⟨Finset.mem_univ _, hl⟩
      have := congrFun hab ⟨l, hlX⟩
      simp only [ψ] at this
      rw [dotProduct_add, this]
      have : ∀ u : ZMod 2, u + u = 0 := by decide
      exact this _
    have h2 : S b * S b = 1 := by rw [← hadd, add_self_fun, hS0]
    calc S a = S a * (S b * S b) := by rw [h2, Matrix.mul_one]
      _ = S (a + b) * S b := by rw [hadd, Matrix.mul_assoc]
      _ = S b := by rw [h1, Matrix.one_mul]
  have hinj : Function.Injective (fun M : Set.range S => ψ (Classical.choose M.2)) := by
    rintro ⟨M, hM⟩ ⟨N, hN⟩ h
    simp only at h
    have := hfib _ _ h
    rw [Classical.choose_spec hM, Classical.choose_spec hN] at this
    exact Subtype.ext this
  calc Nat.card (Set.range S) ≤ Nat.card (X → ZMod 2) := Nat.card_le_card_of_injective _ hinj
    _ = 2 ^ X.card := by
      rw [Nat.card_eq_fintype_card, Fintype.card_fun, ZMod.card, Fintype.card_coe]

/-! ### Bases of the character lattices -/

/-- A basis of the character lattice `L_l`. -/
noncomputable def cBasis (l : Fin r → ZMod 2) : Σ n, Module.Basis (Fin n) ℤ (charLattice S l) :=
  Submodule.basisOfPid (Pi.basisFun ℤ (Fin c)) (charLattice S l)

/-- The rank of `L_l`. -/
noncomputable abbrev cdim (l : Fin r → ZMod 2) : ℕ := (cBasis S l).1

/-- The basis vectors of `L_l` as integer vectors. -/
noncomputable def cvec (l : Fin r → ZMod 2) (j : Fin (cdim S l)) : Fin c → ℤ :=
  ((cBasis S l).2 j : Fin c → ℤ)

lemma cvec_mem (l : Fin r → ZMod 2) (j : Fin (cdim S l)) : cvec S l j ∈ charLattice S l :=
  ((cBasis S l).2 j).2

lemma cvec_indep (l : Fin r → ZMod 2) (y : Fin (cdim S l) → ℤ)
    (hy : ∑ j, y j • cvec S l j = 0) : y = 0 := by
  have hli := (cBasis S l).2.linearIndependent
  rw [Fintype.linearIndependent_iff] at hli
  funext j
  apply hli y _ j
  apply Subtype.ext
  simpa [cvec] using hy

lemma mem_charLattice_iff (l : Fin r → ZMod 2) (x : Fin c → ℤ) :
    x ∈ charLattice S l ↔ ∃ y : Fin (cdim S l) → ℤ, x = ∑ j, y j • cvec S l j := by
  constructor
  · intro hx
    refine ⟨fun j => (cBasis S l).2.repr ⟨x, hx⟩ j, ?_⟩
    have h := (cBasis S l).2.sum_repr ⟨x, hx⟩
    have h2 := congrArg (fun z : charLattice S l => (z : Fin c → ℤ)) h
    simp only [Submodule.coe_sum, Submodule.coe_smul] at h2
    simpa [cvec] using h2.symm
  · rintro ⟨y, rfl⟩
    exact Submodule.sum_mem _ (fun j _ => Submodule.smul_mem _ _ (cvec_mem S l j))

lemma charLattice_eq_bot_iff (l : Fin r → ZMod 2) : charLattice S l = ⊥ ↔ cdim S l = 0 := by
  constructor
  · intro h
    by_contra hne
    have hpos : 0 < cdim S l := Nat.pos_of_ne_zero hne
    have h1 := (cBasis S l).2.ne_zero ⟨0, hpos⟩
    apply h1
    have h2 : ((cBasis S l).2 ⟨0, hpos⟩ : Fin c → ℤ) ∈ (⊥ : Submodule ℤ (Fin c → ℤ)) := by
      rw [← h]; exact ((cBasis S l).2 ⟨0, hpos⟩).2
    exact Subtype.ext ((Submodule.mem_bot ℤ).1 h2)
  · intro h
    rw [eq_bot_iff]
    intro x hx
    obtain ⟨y, rfl⟩ := (mem_charLattice_iff S l x).1 hx
    rw [Submodule.mem_bot]
    apply Finset.sum_eq_zero
    intro j _
    exact absurd j.2 (by omega)

/-- The Gram matrix of the chosen basis of `L_l`. -/
noncomputable def cGram (G : Matrix (Fin c) (Fin c) ℤ) (l : Fin r → ZMod 2) :
    Matrix (Fin (cdim S l)) (Fin (cdim S l)) ℤ :=
  Matrix.of fun j k => cvec S l j ⬝ᵥ (G *ᵥ cvec S l k)

/-- The basis matrix of `L_l` (columns are the basis vectors). -/
noncomputable def cP (l : Fin r → ZMod 2) : Matrix (Fin c) (Fin (cdim S l)) ℤ :=
  Matrix.of fun i j => cvec S l j i

lemma cP_mulVec (l : Fin r → ZMod 2) (y : Fin (cdim S l) → ℤ) :
    cP S l *ᵥ y = ∑ j, y j • cvec S l j := by
  funext i
  simp only [cP, mulVec, dotProduct, of_apply, Finset.sum_apply, Pi.smul_apply, smul_eq_mul]
  exact Finset.sum_congr rfl (fun j _ => mul_comm _ _)

lemma cGram_eq (G : Matrix (Fin c) (Fin c) ℤ) (l : Fin r → ZMod 2) :
    cGram S G l = (cP S l)ᵀ * G * cP S l := by
  ext j k
  simp only [cGram, of_apply, Matrix.mul_apply, transpose_apply, cP, dotProduct, mulVec,
    Finset.sum_mul, Finset.mul_sum]
  rw [Finset.sum_comm]
  exact Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun m _ => by ring))

lemma cGram_quad (G : Matrix (Fin c) (Fin c) ℤ) (l : Fin r → ZMod 2) (y : Fin (cdim S l) → ℤ) :
    y ⬝ᵥ (cGram S G l *ᵥ y) = (cP S l *ᵥ y) ⬝ᵥ (G *ᵥ (cP S l *ᵥ y)) := by
  rw [cGram_eq, ← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec, Matrix.dotProduct_mulVec,
    ← Matrix.mulVec_transpose, transpose_transpose, dotProduct_comm]

/-- An integer matrix that is symmetric and positive definite on integer vectors has positive
determinant. -/
lemma int_posDef_det_pos {n : ℕ} (H : Matrix (Fin n) (Fin n) ℤ) (hsym : Hᵀ = H)
    (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (H *ᵥ x)) : 0 < H.det := by
  have hdet : H.det ≠ 0 := by
    intro h0
    obtain ⟨v, hv, hHv⟩ := Matrix.exists_mulVec_eq_zero_iff.2 h0
    have := hpos v hv
    rw [hHv, dotProduct_zero] at this
    exact lt_irrefl _ this
  have hR := (int_posDef_real_posDef H hsym hpos hdet).det_pos
  rw [show H.map (Int.cast : ℤ → ℝ) = (Int.castRingHom ℝ).mapMatrix H from rfl,
    ← RingHom.map_det] at hR
  have h' : (0 : ℝ) < (H.det : ℝ) := by simpa using hR
  exact_mod_cast h'

/-- Determinant of a matrix on a sigma type that vanishes off the diagonal blocks. -/
lemma det_sigma_blocks {α : Type} [Fintype α] [DecidableEq α] (d : α → ℕ)
    (M : Matrix (Σ l, Fin (d l)) (Σ l, Fin (d l)) ℤ) (hM : ∀ p q, p.1 ≠ q.1 → M p q = 0) :
    M.det = ∏ l, (Matrix.of fun j k => M ⟨l, j⟩ ⟨l, k⟩).det := by
  classical
  set e := Fintype.equivFin α
  let b : (Σ l, Fin (d l)) → Fin (Fintype.card α) := fun p => e p.1
  have hBT : M.BlockTriangular b := by
    intro i j hij
    apply hM
    intro h
    simp only [b, h] at hij
    exact lt_irrefl _ hij
  rw [hBT.det_fintype]
  rw [← (Fintype.prod_equiv e _ _ (fun _ => rfl) :
    ∏ l, (M.toSquareBlock b (e l)).det = ∏ k, (M.toSquareBlock b k).det)]
  refine Finset.prod_congr rfl (fun l _ => ?_)
  let φ : Fin (d l) ≃ {p // b p = e l} :=
    { toFun := fun j => ⟨⟨l, j⟩, rfl⟩
      invFun := fun p => Fin.cast (congrArg d (e.injective p.2)) p.1.2
      left_inv := fun j => by ext; simp
      right_inv := by
        rintro ⟨⟨l', j'⟩, h⟩
        have h' : l' = l := e.injective h
        subst h'
        rfl }
  rw [← Matrix.det_submatrix_equiv_self φ]
  rfl

/-! ### The concatenated basis of the character sum -/

/-- Index type of the concatenated bases of all character lattices. -/
abbrev cIdx := Σ l : Fin r → ZMod 2, Fin (cdim S l)

/-- The matrix whose columns are the chosen bases of all character lattices. -/
noncomputable def cM : Matrix (Fin c) (cIdx S) ℤ := Matrix.of fun i p => cvec S p.1 p.2 i

lemma cM_mulVec (g : cIdx S → ℤ) : cM S *ᵥ g = ∑ p, g p • cvec S p.1 p.2 := by
  funext i
  simp only [cM, mulVec, dotProduct, of_apply, Finset.sum_apply, Pi.smul_apply, smul_eq_mul]
  exact Finset.sum_congr rfl (fun j _ => mul_comm _ _)

lemma cM_gram (G : Matrix (Fin c) (Fin c) ℤ) :
    (cM S)ᵀ * G * cM S = Matrix.of fun p q => cvec S p.1 p.2 ⬝ᵥ (G *ᵥ cvec S q.1 q.2) := by
  ext p q
  simp only [of_apply, Matrix.mul_apply, transpose_apply, cM, dotProduct, mulVec,
    Finset.sum_mul, Finset.mul_sum]
  rw [Finset.sum_comm]
  exact Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun m _ => by ring))

lemma det_cM_gram (G : Matrix (Fin c) (Fin c) ℤ) (hiso : ∀ a, (S a)ᵀ * G * S a = G) :
    ((cM S)ᵀ * G * cM S).det = ∏ l, (cGram S G l).det := by
  rw [cM_gram]
  rw [det_sigma_blocks (cdim S)]
  · rfl
  · intro p q hpq
    simp only [of_apply]
    exact charLattice_orth S G hiso hpq (cvec_mem S _ _) (cvec_mem S _ _)

variable (Γ : GramData c)

lemma cGram_symm (l : Fin r → ZMod 2) : (cGram S Γ.G l)ᵀ = cGram S Γ.G l := by
  rw [cGram_eq, Matrix.transpose_mul, Matrix.transpose_mul, transpose_transpose, Γ.symm,
    Matrix.mul_assoc]

lemma cGram_even (l : Fin r → ZMod 2) (j : Fin (cdim S l)) : 2 ∣ cGram S Γ.G l j j :=
  int_quad_even Γ.G Γ.symm Γ.evenDiag _

lemma cGram_posDef (l : Fin r → ZMod 2) (y : Fin (cdim S l) → ℤ) (hy : y ≠ 0) :
    0 < y ⬝ᵥ (cGram S Γ.G l *ᵥ y) := by
  rw [cGram_quad]
  apply Γ.posDef
  intro h
  apply hy
  apply cvec_indep S l
  rw [← cP_mulVec]; exact h

lemma cGram_det_pos (l : Fin r → ZMod 2) : 0 < (cGram S Γ.G l).det :=
  int_posDef_det_pos _ (cGram_symm S Γ l) (cGram_posDef S Γ l)

lemma cM_injective (hiso : ∀ a, (S a)ᵀ * Γ.G * S a = Γ.G) (g : cIdx S → ℤ)
    (hg : cM S *ᵥ g = 0) : g = 0 := by
  have hdet : ((cM S)ᵀ * Γ.G * cM S).det ≠ 0 := by
    rw [det_cM_gram S Γ.G hiso]
    exact (Finset.prod_pos (fun l _ => cGram_det_pos S Γ l)).ne'
  by_contra hne
  apply hdet
  apply Matrix.exists_mulVec_eq_zero_iff.1
  refine ⟨g, hne, ?_⟩
  rw [← Matrix.mulVec_mulVec, hg, Matrix.mulVec_zero]

lemma charSum_eq_range :
    charSum S = LinearMap.range (cM S).mulVecLin := by
  apply le_antisymm
  · apply iSup_le
    intro l x hx
    obtain ⟨y, rfl⟩ := (mem_charLattice_iff S l x).1 hx
    refine Submodule.sum_mem _ (fun j _ => Submodule.smul_mem _ _ ?_)
    refine ⟨Pi.single ⟨l, j⟩ 1, ?_⟩
    rw [Matrix.mulVecLin_apply, Matrix.mulVec_single_one]
    funext i; rfl
  · rintro x ⟨g, rfl⟩
    rw [Matrix.mulVecLin_apply, cM_mulVec]
    refine Submodule.sum_mem _ (fun p _ => Submodule.smul_mem _ _ ?_)
    exact Submodule.mem_iSup_of_mem p.1 (cvec_mem S _ _)

lemma two_pow_mem_charSum (hS0 : S 0 = 1) (hadd : ∀ a b, S (a + b) = S a * S b)
    (x : Fin c → ℤ) : (2 ^ r : ℤ) • x ∈ charSum S := by
  rw [← sum_charProj S hS0 x]
  exact Submodule.sum_mem _ (fun l _ => Submodule.mem_iSup_of_mem l (charProj_mem S hadd l x))

lemma card_cIdx (hiso : ∀ a, (S a)ᵀ * Γ.G * S a = Γ.G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) : Fintype.card (cIdx S) = c := by
  have hinj : Function.Injective (cM S).mulVecLin := by
    intro g h hgh
    have := cM_injective S Γ hiso (g - h)
    rw [Matrix.mulVec_sub] at this
    exact sub_eq_zero.1 (this (sub_eq_zero.2 hgh))
  apply le_antisymm
  · have := LinearMap.finrank_le_finrank_of_injective hinj
    simpa [Module.finrank_fintype_fun_eq_card] using this
  · let E := LinearEquiv.ofInjective _ hinj
    let f : (Fin c → ℤ) →ₗ[ℤ] LinearMap.range (cM S).mulVecLin :=
      LinearMap.codRestrict _ ((2 ^ r : ℤ) • LinearMap.id) (fun x => by
        rw [← charSum_eq_range S]
        exact two_pow_mem_charSum S hS0 hadd x)
    have hf : Function.Injective (E.symm.toLinearMap ∘ₗ f) := by
      intro x y hxy
      have h1 := E.symm.injective hxy
      have h2 := congrArg Subtype.val h1
      simp only [f, LinearMap.codRestrict_apply, LinearMap.smul_apply, LinearMap.id_apply] at h2
      exact smul_right_injective _ (by positivity : (2 ^ r : ℤ) ≠ 0) h2
    have := LinearMap.finrank_le_finrank_of_injective hf
    simpa [Module.finrank_fintype_fun_eq_card] using this

/-- The glue index `[ℤ^c : L']` is `|det|` of the (reindexed) concatenated basis matrix, and
`∏_l det(Gram L_l) = [ℤ^c : L']²`. -/
lemma prod_det_cGram (hiso : ∀ a, (S a)ᵀ * Γ.G * S a = Γ.G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) :
    ∏ l, (cGram S Γ.G l).det = ((Nat.card ((Fin c → ℤ) ⧸ charSum S) : ℕ) : ℤ) ^ 2 := by
  classical
  have hcard := card_cIdx S Γ hiso hS0 hadd
  let e : cIdx S ≃ Fin c := Fintype.equivFinOfCardEq hcard
  -- linear independence of the columns
  have hli : LinearIndependent ℤ (fun p : cIdx S => cvec S p.1 p.2) := by
    rw [Fintype.linearIndependent_iff]
    intro g hg p
    have := cM_injective S Γ hiso g (by rw [cM_mulVec]; exact hg)
    rw [this]; rfl
  have hspan : Submodule.span ℤ (Set.range (fun p : cIdx S => cvec S p.1 p.2)) = charSum S := by
    rw [charSum_eq_range S, Matrix.range_mulVecLin]
    rfl
  let bN : Module.Basis (cIdx S) ℤ (charSum S) :=
    (Module.Basis.span hli).map (LinearEquiv.ofEq _ _ hspan)
  have hbN : ∀ p, (bN p : Fin c → ℤ) = cvec S p.1 p.2 := by
    intro p
    simp [bN, Module.Basis.span_apply]
  let bE : Module.Basis (cIdx S) ℤ (Fin c → ℤ) := (Pi.basisFun ℤ (Fin c)).reindex e.symm
  have hidx := Submodule.natAbs_det_basis_change bE (charSum S) bN
  set Qm : Matrix (cIdx S) (cIdx S) ℤ := (cM S).submatrix e id with hQm
  have hQ : bE.det ((↑) ∘ bN) = Qm.det := by
    rw [Module.Basis.det_apply]
    congr 1
    ext p q
    simp [Module.Basis.toMatrix_apply, bE, hbN, hQm, cM]
  rw [← hidx, hQ, Int.natCast_natAbs, sq_abs, ← det_cM_gram S Γ.G hiso]
  have hG : (cM S)ᵀ * Γ.G * cM S = Qmᵀ * Γ.G.submatrix e e * Qm := by
    rw [hQm, Matrix.transpose_submatrix, Matrix.submatrix_mul_equiv,
      Matrix.submatrix_mul_equiv, Matrix.submatrix_id_id]
  rw [hG, Matrix.det_mul, Matrix.det_mul, Matrix.det_transpose, Matrix.det_submatrix_equiv_self,
    Γ.det_one]
  ring

open Classical in
/-- Counting form of the glue bound. -/
lemma glue_count (hiso : ∀ a, (S a)ᵀ * Γ.G * S a = Γ.G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) {g : ℕ}
    (hg : Nat.card ((Fin c → ℤ) ⧸ charSum S) = 2 ^ g) :
    8 * (Finset.univ.filter (fun l => charLattice S l ≠ ⊥)).card ≤ c + 14 * g := by
  set D : (Fin r → ZMod 2) → ℤ := fun l => (cGram S Γ.G l).det with hD
  have hDpos : ∀ l, 0 < D l := fun l => cGram_det_pos S Γ l
  have hprod : ∏ l, D l = 2 ^ (2 * g) := by
    rw [hD, prod_det_cGram S Γ hiso hS0 hadd, hg]; push_cast; ring
  set X := Finset.univ.filter (fun l => charLattice S l ≠ ⊥) with hX
  set X1 := Finset.univ.filter (fun l => D l ≠ 1) with hX1
  -- the non-unimodular components are few
  have hX1card : X1.card ≤ 2 * g := by
    have h1 : ∏ l ∈ X1, D l = 2 ^ (2 * g) := by
      rw [← hprod, ← Finset.prod_filter_mul_prod_filter_not Finset.univ (fun l => D l ≠ 1)]
      have : ∏ l ∈ Finset.univ.filter (fun l => ¬ D l ≠ 1), D l = 1 := by
        apply Finset.prod_eq_one
        intro l hl
        simp only [Finset.mem_filter, not_not] at hl
        exact hl.2
      rw [this, mul_one]
    have h2 : ∏ _l ∈ X1, (2 : ℤ) ≤ ∏ l ∈ X1, D l := by
      apply Finset.prod_le_prod₀
      · intro _ _; norm_num
      · intro l hl
        simp only [hX1, Finset.mem_filter] at hl
        have := hDpos l
        omega
    rw [Finset.prod_const, h1] at h2
    exact (pow_le_pow_iff_right₀ (by norm_num : (1 : ℤ) < 2)).1 h2
  -- ranks
  have hrank : ∀ l ∈ X, (if l ∈ X1 then 1 else 8) ≤ cdim S l := by
    intro l hl
    simp only [hX, Finset.mem_filter] at hl
    have hpos : 0 < cdim S l := by
      have := (charLattice_eq_bot_iff S l).not.1 hl.2
      omega
    split_ifs with h1
    · exact hpos
    · simp only [hX1, Finset.mem_filter, not_and, not_not] at h1
      exact even_unimodular_rank_ge_eight (cGram S Γ.G l) (cGram_symm S Γ l)
        (cGram_posDef S Γ l) (cGram_even S Γ l) (h1 (Finset.mem_univ _)) hpos
  have hsum : ∑ l, cdim S l = c := by
    have := card_cIdx S Γ hiso hS0 hadd
    rw [Fintype.card_sigma] at this
    simpa using this
  have hle : ∑ l ∈ X, (if l ∈ X1 then 1 else 8) ≤ c := by
    calc ∑ l ∈ X, (if l ∈ X1 then 1 else 8) ≤ ∑ l ∈ X, cdim S l := Finset.sum_le_sum hrank
      _ ≤ ∑ l, cdim S l := Finset.sum_le_sum_of_subset (Finset.subset_univ _)
      _ = c := hsum
  rw [Finset.sum_ite, Finset.sum_const, Finset.sum_const, smul_eq_mul, smul_eq_mul,
    mul_one] at hle
  have hsplit := Finset.card_filter_add_card_filter_not (s := X) (fun l => l ∈ X1)
  have hsub : (X.filter (fun l => l ∈ X1)).card ≤ X1.card :=
    Finset.card_le_card (fun l hl => (Finset.mem_filter.1 hl).2)
  omega

/-- **Glue bound** (K11, Theorem "glue bound"). Let `a ↦ S a` be an isometric action of `F₂^r`
on a positive definite even unimodular lattice `(ℤ^c, G)` and let `L' = ⊕ L_l` be the sum of its
character lattices, with glue index `[ℤ^c : L'] = 2^g`. Then the isometry image `B` satisfies
`|B|^8 ≤ 2^(c + 14 g)`, i.e. `8 dim B ≤ c + 14 g`. -/
theorem glue_bound (hiso : ∀ a, (S a)ᵀ * Γ.G * S a = Γ.G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) {g : ℕ}
    (hg : Nat.card ((Fin c → ℤ) ⧸ charSum S) = 2 ^ g) :
    Nat.card (Set.range S) ^ 8 ≤ 2 ^ (c + 14 * g) := by
  classical
  have h1 := card_range_le S hS0 hadd
  have h2 := glue_count S Γ hiso hS0 hadd hg
  calc Nat.card (Set.range S) ^ 8
      ≤ (2 ^ (Finset.univ.filter (fun l => charLattice S l ≠ ⊥)).card) ^ 8 :=
        Nat.pow_le_pow_left h1 8
    _ = 2 ^ (8 * (Finset.univ.filter (fun l => charLattice S l ≠ ⊥)).card) := by
        rw [← pow_mul, mul_comm]
    _ ≤ 2 ^ (c + 14 * g) := Nat.pow_le_pow_right (by norm_num) h2

end K11

open K11

section GlueCorollaries
variable {c r : ℕ}

/-- **Glue bound, floor form** (K11): if `8 ∣ c`, `[ℤ^c : L'] = 2^g` and the isometry image has
`2^b` elements, then `b ≤ c/8 + ⌊7g/4⌋`. Only the isometric action is used. -/
theorem glue_bound_floor (Γ : GramData c) (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ)
    (hiso : ∀ a, (S a)ᵀ * Γ.G * S a = Γ.G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) (h8 : 8 ∣ c) {g b : ℕ}
    (hg : Nat.card ((Fin c → ℤ) ⧸ charSum S) = 2 ^ g) (hb : Nat.card (Set.range S) = 2 ^ b) :
    b ≤ c / 8 + 7 * g / 4 := by
  have h := glue_bound S Γ hiso hS0 hadd hg
  rw [hb, ← pow_mul] at h
  have h' := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 h
  omega

/-- **Statement L in the glue range** (K11): with `[ℤ^c : L'] = 2^g` for the character sum of the
isometry part, `|K| = 2^k` for the toral kernel and `δ = c/2 - k ≥ ⌊7g/4⌋`, Statement L holds. -/
theorem lattice_core_L_of_glue (h8 : 8 ∣ c) (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) {g k : ℕ}
    (hg : Nat.card ((Fin c → ℤ) ⧸ charSum L.S) = 2 ^ g)
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hδ : 7 * g / 4 ≤ c / 2 - k) :
    8 * r ≤ 5 * c := by
  have hK := toral_kernel_card_sq_le Γ L F hT
  rw [hk, ← pow_mul] at hK
  have hk2 := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 hK
  have hr := card_eq_kernel_mul_image L
  have hB := glue_bound L.S Γ L.isometry L.S_zero L.S_add hg
  rw [hk] at hr
  have key : 2 ^ (8 * r) ≤ 2 ^ (8 * k + (c + 14 * g)) := by
    calc 2 ^ (8 * r) = (2 ^ r) ^ 8 := by rw [← pow_mul, mul_comm]
      _ = 2 ^ (8 * k) * Nat.card (Set.range L.S) ^ 8 := by
          rw [hr, mul_pow, ← pow_mul, mul_comm k]
      _ ≤ 2 ^ (8 * k) * 2 ^ (c + 14 * g) := Nat.mul_le_mul_left _ hB
      _ = 2 ^ (8 * k + (c + 14 * g)) := by rw [← pow_add]
  have := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 key
  omega

/-- **Statement L when the character sum is the whole lattice** (`g = 0`, K11). -/
theorem lattice_core_L_of_charSum_eq_top (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) (htop : charSum L.S = ⊤) :
    8 * r ≤ 5 * c := by
  have hg : Nat.card ((Fin c → ℤ) ⧸ charSum L.S) = 2 ^ 0 := by
    rw [htop, pow_zero]
    exact Nat.card_unique
  have hK := toral_kernel_card_sq_le Γ L F hT
  have hr := card_eq_kernel_mul_image L
  have hB := glue_bound L.S Γ L.isometry L.S_zero L.S_add hg
  have key : 2 ^ (8 * r) ≤ 2 ^ (5 * c) := by
    calc 2 ^ (8 * r) = (2 ^ r) ^ 8 := by rw [← pow_mul, mul_comm]
      _ = ((Nat.card {a // L.S a = 1}) ^ 2) ^ 4 * Nat.card (Set.range L.S) ^ 8 := by
          rw [hr, mul_pow, ← pow_mul]
      _ ≤ (2 ^ c) ^ 4 * 2 ^ (c + 14 * 0) := Nat.mul_le_mul (Nat.pow_le_pow_left hK 4) hB
      _ = 2 ^ (5 * c) := by rw [← pow_mul, ← pow_add]; congr 1; ring
  exact (Nat.pow_le_pow_iff_right (by norm_num)).1 key

end GlueCorollaries
end B905.LatticeL



open Matrix

namespace B905.LatticeL
namespace K11

variable {c r : ℕ} (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ)

lemma charSign_comm (l a : Fin r → ZMod 2) : charSign l a = charSign a l := by
  unfold charSign; rw [dotProduct_comm]

lemma charSign_mul_left (l m a : Fin r → ZMod 2) :
    charSign l a * charSign m a = charSign (l + m) a := by
  rw [charSign_comm l, charSign_comm m, charSign_comm (l + m), charSign_add]

lemma mem_charLattice_of_smul (l : Fin r → ZMod 2) {z : Fin c → ℤ}
    (h : (2 ^ r : ℤ) • z ∈ charLattice S l) : z ∈ charLattice S l := by
  intro a
  have h1 := h a
  rw [Matrix.mulVec_smul, smul_comm (charSign l a)] at h1
  exact smul_right_injective _ (by positivity : (2 ^ r : ℤ) ≠ 0) h1

lemma charProj_add (l : Fin r → ZMod 2) (x y : Fin c → ℤ) :
    charProj S l (x + y) = charProj S l x + charProj S l y := by
  unfold charProj
  rw [← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl (fun a _ => ?_)
  rw [Matrix.mulVec_add, smul_add]

lemma charProj_smul (l : Fin r → ZMod 2) (t : ℤ) (x : Fin c → ℤ) :
    charProj S l (t • x) = t • charProj S l x := by
  unfold charProj
  rw [Finset.smul_sum]
  refine Finset.sum_congr rfl (fun a _ => ?_)
  rw [Matrix.mulVec_smul, smul_comm]

lemma charProj_sub (l : Fin r → ZMod 2) (x y : Fin c → ℤ) :
    charProj S l (x - y) = charProj S l x - charProj S l y := by
  have h := charProj_add S l (x - y) y
  rw [sub_add_cancel] at h
  rw [h, add_sub_cancel_right]

lemma charProj_of_mem (l m : Fin r → ZMod 2) {y : Fin c → ℤ} (hy : y ∈ charLattice S m) :
    charProj S l y = (if l = m then (2 ^ r : ℤ) else 0) • y := by
  unfold charProj
  have : ∀ a, charSign l a • (S a *ᵥ y) = charSign (l + m) a • y := by
    intro a
    rw [hy a, smul_smul, charSign_mul_left]
  simp only [this, ← Finset.sum_smul]
  congr 1
  have hsum : ∑ a, charSign (l + m) a = ∑ a, charSign a (l + m) :=
    Finset.sum_congr rfl (fun a _ => charSign_comm _ _)
  rw [hsum, sum_charSign]
  have hlm : (l + m = 0) ↔ (l = m) := by
    constructor
    · intro h
      have := congrArg (· + m) h
      simp only [zero_add, add_assoc, add_self_fun, add_zero] at this
      exact this
    · rintro rfl; exact add_self_fun l
  by_cases h : l = m
  · rw [if_pos (hlm.2 h), if_pos h]
  · rw [if_neg (fun h' => h (hlm.1 h')), if_neg h]

lemma charProj_comm (hadd : ∀ a b, S (a + b) = S a * S b) (l a : Fin r → ZMod 2)
    (x : Fin c → ℤ) : charProj S l (S a *ᵥ x) = charSign l a • charProj S l x := by
  rw [← charProj_mem S hadd l x a]
  unfold charProj
  rw [Matrix.mulVec_sum]
  refine Finset.sum_congr rfl (fun b _ => ?_)
  rw [Matrix.mulVec_smul, Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, ← hadd, ← hadd, add_comm]

lemma charProj_of_mem_charSum {x : Fin c → ℤ} (hx : x ∈ charSum S)
    (l : Fin r → ZMod 2) : ∃ y : Fin c → ℤ, charProj S l x = (2 ^ r : ℤ) • y := by
  refine Submodule.iSup_induction (charLattice S)
    (motive := fun x => ∃ y : Fin c → ℤ, charProj S l x = (2 ^ r : ℤ) • y) hx ?_ ?_ ?_
  · intro m y hy
    refine ⟨if l = m then y else 0, ?_⟩
    rw [charProj_of_mem S l m hy]
    split_ifs <;> simp
  · refine ⟨0, ?_⟩
    unfold charProj; simp
  · rintro x y ⟨u, hu⟩ ⟨v, hv⟩
    exact ⟨u + v, by rw [charProj_add, hu, hv, smul_add]⟩

lemma mem_charSum_of_proj (hS0 : S 0 = 1) (hadd : ∀ a b, S (a + b) = S a * S b)
    {x : Fin c → ℤ} (l : Fin r → ZMod 2)
    (h : ∀ m, m ≠ l → ∃ y : Fin c → ℤ, charProj S m x = (2 ^ r : ℤ) • y) : x ∈ charSum S := by
  classical
  let w : (Fin r → ZMod 2) → Fin c → ℤ := fun m =>
    if hm : m = l then 0 else Classical.choose (h m hm)
  have hw : ∀ m, m ≠ l → charProj S m x = (2 ^ r : ℤ) • w m := by
    intro m hm
    simp only [w, dif_neg hm]
    exact Classical.choose_spec (h m hm)
  have hwl : w l = 0 := by simp [w]
  have hwmem : ∀ m, w m ∈ charLattice S m := by
    intro m
    by_cases hm : m = l
    · subst hm; rw [hwl]; exact Submodule.zero_mem _
    · apply mem_charLattice_of_smul S m
      rw [← hw m hm]; exact charProj_mem S hadd m x
  set z := x - ∑ m, w m with hz
  have hz2 : (2 ^ r : ℤ) • z = charProj S l x := by
    have h1 := sum_charProj S hS0 x
    rw [← Finset.add_sum_erase _ _ (Finset.mem_univ l)] at h1
    have h2 : ∑ m ∈ Finset.univ.erase l, charProj S m x = (2 ^ r : ℤ) • ∑ m, w m := by
      rw [Finset.smul_sum, ← Finset.add_sum_erase _ _ (Finset.mem_univ l), hwl, smul_zero,
        zero_add]
      exact Finset.sum_congr rfl (fun m hm => hw m (Finset.ne_of_mem_erase hm))
    rw [hz, smul_sub, ← h1, h2]
    abel
  have hzmem : z ∈ charLattice S l := by
    apply mem_charLattice_of_smul S l
    rw [hz2]; exact charProj_mem S hadd l x
  have hx : x = z + ∑ m, w m := by rw [hz]; abel
  rw [hx]
  refine Submodule.add_mem _ (Submodule.mem_iSup_of_mem l hzmem) ?_
  exact Submodule.sum_mem _ (fun m _ => Submodule.mem_iSup_of_mem m (hwmem m))

/-- Divisibility step: if `2^s v` and `t v` are divisible by `2^r` but `2^(s-1) v` is not, then
`2^s ∣ t`. -/
lemma two_pow_dvd_of_div {v : Fin c → ℤ} {s : ℕ} (hs : 1 ≤ s) {t : ℤ}
    (h1 : ∃ y : Fin c → ℤ, (2 ^ s : ℤ) • v = (2 ^ r : ℤ) • y)
    (h2 : ∃ y : Fin c → ℤ, t • v = (2 ^ r : ℤ) • y)
    (h3 : ¬ ∃ y : Fin c → ℤ, (2 ^ (s - 1) : ℤ) • v = (2 ^ r : ℤ) • y) : (2 ^ s : ℤ) ∣ t := by
  obtain ⟨y1, hy1⟩ := h1
  obtain ⟨y2, hy2⟩ := h2
  set d : ℕ := Int.gcd t (2 ^ s) with hd
  have hdv : ∃ y : Fin c → ℤ, (d : ℤ) • v = (2 ^ r : ℤ) • y := by
    refine ⟨Int.gcdA t (2 ^ s) • y2 + Int.gcdB t (2 ^ s) • y1, ?_⟩
    rw [hd, Int.gcd_eq_gcd_ab, add_smul, mul_comm t, mul_comm (2 ^ s : ℤ), ← smul_smul, ← smul_smul,
      hy1, hy2, smul_add, smul_comm (2 ^ r : ℤ), smul_comm (2 ^ r : ℤ)]
  have hddvd : d ∣ 2 ^ s := by
    have : (d : ℤ) ∣ 2 ^ s := Int.gcd_dvd_right _ _
    exact_mod_cast this
  obtain ⟨j, hj, hdj⟩ := (Nat.dvd_prime_pow Nat.prime_two).1 hddvd
  by_cases hjs : j = s
  · have : (d : ℤ) ∣ t := Int.gcd_dvd_left _ _
    rw [hdj, hjs] at this
    exact_mod_cast this
  · exfalso
    apply h3
    obtain ⟨y, hy⟩ := hdv
    refine ⟨(2 ^ (s - 1 - j) : ℤ) • y, ?_⟩
    have : (2 ^ (s - 1) : ℤ) = 2 ^ (s - 1 - j) * d := by
      rw [hdj]; push_cast; rw [← pow_add]; congr 1; omega
    rw [this, ← smul_smul, hy, smul_comm]

end K11

open K11

/-- **Cyclic character glue has order at most two** (K11, Lemma "cyclic glue"). For an action
`a ↦ S a` of `F₂^r` on `ℤ^c` by integer matrices (a homomorphism), if the glue group
`ℤ^c / L'` (with `L' = ⊕ L_l` the character sum) is cyclic, then `[ℤ^c : L'] ≤ 2`. -/
theorem cyclic_glue_index_le_two {c r : ℕ} (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ)
    (hS0 : S 0 = 1) (hadd : ∀ a b, S (a + b) = S a * S b)
    (hcyc : IsAddCyclic ((Fin c → ℤ) ⧸ charSum S)) :
    Nat.card ((Fin c → ℤ) ⧸ charSum S) ≤ 2 := by
  obtain ⟨q0, hq0⟩ := hcyc.exists_generator
  obtain ⟨x0, rfl⟩ := Submodule.Quotient.mk_surjective (charSum S) q0
  rw [← addOrderOf_eq_card_of_forall_mem_zmultiples hq0]
  set q0 : (Fin c → ℤ) ⧸ charSum S := Submodule.Quotient.mk x0 with hq0def
  have hmemZ : ∀ t : ℤ, t • x0 ∈ charSum S ↔ (addOrderOf q0 : ℤ) ∣ t := by
    intro t
    rw [addOrderOf_dvd_iff_zsmul_eq_zero, hq0def, ← Submodule.Quotient.mk_smul,
      Submodule.Quotient.mk_eq_zero]
  have hdvd : addOrderOf q0 ∣ 2 ^ r := by
    have := (hmemZ (2 ^ r)).1 (two_pow_mem_charSum S hS0 hadd x0)
    exact_mod_cast this
  obtain ⟨s, -, hN⟩ := (Nat.dvd_prime_pow Nat.prime_two).1 hdvd
  rw [hN]
  by_contra hlt
  push_neg at hlt
  have hs2 : 2 ≤ s := by
    by_contra h
    push_neg at h
    interval_cases s <;> norm_num at hlt
  rw [hN] at hmemZ
  push_cast at hmemZ
  -- `2^(s-1) x0 ∉ L'`
  have hM : ¬ ((2 ^ (s - 1) : ℤ) • x0 ∈ charSum S) := by
    rw [hmemZ]
    intro h
    have := Int.le_of_dvd (by positivity) h
    have h2 : (2 : ℤ) ^ (s - 1) < 2 ^ s := pow_lt_pow_right₀ (by norm_num) (by omega)
    linarith
  set Bad : (Fin r → ZMod 2) → Prop := fun l =>
    ¬ ∃ y : Fin c → ℤ, (2 ^ (s - 1) : ℤ) • charProj S l x0 = (2 ^ r : ℤ) • y with hBad
  have hexists : ∀ l, ∃ m, m ≠ l ∧ Bad m := by
    intro l
    by_contra h
    push_neg at h
    apply hM
    apply mem_charSum_of_proj S hS0 hadd l
    intro m hm
    have := h m hm
    simp only [hBad, not_not] at this
    obtain ⟨y, hy⟩ := this
    exact ⟨y, by rw [charProj_smul, hy]⟩
  obtain ⟨l1, -, hl1⟩ := hexists 0
  obtain ⟨l2, hl21, hl2⟩ := hexists l1
  -- the key divisibility for a bad character
  have hkey : ∀ l, Bad l → ∀ a, ∃ u : ℤ, (2 ^ s : ℤ) ∣ (charSign l a - u) ∧
      ∀ l', Bad l' → (2 ^ s : ℤ) ∣ (charSign l' a - u) := by
    intro l _ a
    obtain ⟨u, hu⟩ := AddSubgroup.mem_zmultiples_iff.1 (hq0 (Submodule.Quotient.mk (S a *ᵥ x0)))
    have hdiff : S a *ᵥ x0 - u • x0 ∈ charSum S := by
      rw [← Submodule.Quotient.eq]
      rw [← hu, hq0def, Submodule.Quotient.mk_smul]
    have hfor : ∀ l', Bad l' → (2 ^ s : ℤ) ∣ (charSign l' a - u) := by
      intro l' hl'
      apply two_pow_dvd_of_div (v := charProj S l' x0) (by omega : 1 ≤ s)
      · obtain ⟨y, hy⟩ := charProj_of_mem_charSum S ((hmemZ (2 ^ s)).2 dvd_rfl) l'
        exact ⟨y, by rw [← charProj_smul, hy]⟩
      · obtain ⟨y, hy⟩ := charProj_of_mem_charSum S hdiff l'
        refine ⟨y, ?_⟩
        rw [← hy, charProj_sub, charProj_comm S hadd, charProj_smul, sub_smul]
      · exact hl'
    exact ⟨u, hfor l (by assumption), hfor⟩
  obtain ⟨i, hi⟩ : ∃ i, l1 i ≠ l2 i := by
    by_contra h; push_neg at h; exact hl21 (funext h).symm
  obtain ⟨u, -, hu⟩ := hkey l1 hl1 (Pi.single i 1)
  have h1 := hu l1 hl1
  have h2 := hu l2 hl2
  have h12 : (2 ^ s : ℤ) ∣ charSign l1 (Pi.single i 1) - charSign l2 (Pi.single i 1) := by
    have := dvd_sub h1 h2
    rwa [sub_sub_sub_cancel_right] at this
  have h4 : (4 : ℤ) ∣ 2 ^ s := by
    rw [show (4 : ℤ) = 2 ^ 2 by norm_num]; exact pow_dvd_pow 2 hs2
  have h4' := dvd_trans h4 h12
  rw [charSign_single, charSign_single] at h4'
  have : ∀ u v : ZMod 2, u ≠ v →
      ¬ (4 : ℤ) ∣ ((if u = 0 then 1 else -1) - (if v = 0 then 1 else -1)) := by decide
  exact this _ _ hi h4'

/-- The glue index is finite and positive. -/
theorem glueIndex_pos {c r : ℕ} (Γ : GramData c) (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ)
    (hiso : ∀ a, (S a)ᵀ * Γ.G * S a = Γ.G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) : 0 < Nat.card ((Fin c → ℤ) ⧸ charSum S) := by
  have h := prod_det_cGram S Γ hiso hS0 hadd
  have hpos : 0 < ∏ l, (cGram S Γ.G l).det := Finset.prod_pos (fun l _ => cGram_det_pos S Γ l)
  rw [h] at hpos
  rcases Nat.eq_zero_or_pos (Nat.card ((Fin c → ℤ) ⧸ charSum S)) with h0 | h0
  · rw [h0] at hpos; norm_num at hpos
  · exact h0

/-- **Statement L for glue index at most two with positive toral defect** (K11): if
`[ℤ^c : L'] ≤ 2` and the toral kernel has `|K| = 2^k` with `k < c/2`, then `8 r ≤ 5 c`. -/
theorem lattice_core_L_of_index_le_two_of_defect {c r : ℕ} (h8 : 8 ∣ c) (Γ : GramData c)
    (L : LiftedAction Γ.G r) (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (hidx : Nat.card ((Fin c → ℤ) ⧸ charSum L.S) ≤ 2) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hδ : k < c / 2) : 8 * r ≤ 5 * c := by
  have hpos := glueIndex_pos Γ L.S L.isometry L.S_zero L.S_add
  rcases (show Nat.card ((Fin c → ℤ) ⧸ charSum L.S) = 2 ^ 0 ∨
      Nat.card ((Fin c → ℤ) ⧸ charSum L.S) = 2 ^ 1 by omega) with h | h
  · exact lattice_core_L_of_glue h8 Γ L F hT h hk (by omega)
  · exact lattice_core_L_of_glue h8 Γ L F hT h hk (by omega)

/-- **Statement L for cyclic glue with positive toral defect** (K11). -/
theorem lattice_core_L_of_cyclic_glue_of_defect {c r : ℕ} (h8 : 8 ∣ c) (Γ : GramData c)
    (L : LiftedAction Γ.G r) (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (hcyc : IsAddCyclic ((Fin c → ℤ) ⧸ charSum L.S)) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hδ : k < c / 2) : 8 * r ≤ 5 * c :=
  lattice_core_L_of_index_le_two_of_defect h8 Γ L F hT
    (cyclic_glue_index_le_two L.S L.S_zero L.S_add hcyc) hk hδ

end B905.LatticeL


open Matrix

namespace B905.LatticeL
namespace K11

variable {c r : ℕ} (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ)

/-- Elements of `F₂^r` supported on `s`. -/
def suppSet (s : Finset (Fin r)) : Finset (Fin r → ZMod 2) :=
  Finset.univ.filter (fun a => ∀ i, i ∉ s → a i = 0)

lemma suppSet_empty : suppSet (∅ : Finset (Fin r)) = {0} := by
  ext a
  simp only [suppSet, Finset.mem_filter, Finset.mem_univ, true_and, Finset.notMem_empty,
    not_false_eq_true, forall_const, Finset.mem_singleton]
  exact ⟨fun h => funext h, fun h i => by rw [h]; rfl⟩

lemma suppSet_univ : suppSet (Finset.univ : Finset (Fin r)) = Finset.univ := by
  ext a
  simp [suppSet]

lemma sum_suppSet_insert {M : Type*} [AddCommMonoid M] (s : Finset (Fin r)) (j : Fin r)
    (hj : j ∉ s) (f : (Fin r → ZMod 2) → M) :
    ∑ a ∈ suppSet (insert j s), f a =
      ∑ a ∈ suppSet s, (f a + f (a + Pi.single j 1)) := by
  classical
  have hdisj : Disjoint (suppSet s) ((suppSet s).image (· + Pi.single j 1)) := by
    rw [Finset.disjoint_left]
    intro a ha hab
    obtain ⟨b, hb', rfl⟩ := Finset.mem_image.1 hab
    have h1 := (Finset.mem_filter.1 ha).2 j hj
    have h2 := (Finset.mem_filter.1 hb').2 j hj
    simp only [Pi.add_apply, Pi.single_eq_same, h2, zero_add] at h1
    exact one_ne_zero h1
  have hunion : suppSet (insert j s) =
      suppSet s ∪ (suppSet s).image (· + Pi.single j 1) := by
    ext a
    simp only [suppSet, Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and,
      Finset.mem_insert, not_or, Finset.mem_image]
    constructor
    · intro h
      by_cases haj : a j = 0
      · left
        intro i hi
        by_cases hij : i = j
        · rw [hij]; exact haj
        · exact h i ⟨hij, hi⟩
      · right
        refine ⟨a + Pi.single j 1, fun i hi => ?_, ?_⟩
        · by_cases hij : i = j
          · subst hij
            have : a i = 1 := by
              rcases (show ∀ u : ZMod 2, u = 0 ∨ u = 1 by decide) (a i) with h0 | h0
              · exact absurd h0 haj
              · exact h0
            simp [this]
            decide
          · simp [Pi.single_eq_of_ne hij, h i ⟨hij, hi⟩]
        · rw [add_assoc, add_self_fun, add_zero]
    · rintro (h | ⟨b, hb, rfl⟩)
      · intro i hi; exact h i hi.2
      · intro i hi
        simp [Pi.single_eq_of_ne hi.1, hb i hi.2]
  rw [hunion, Finset.sum_union hdisj, Finset.sum_image (fun a _ b _ h => add_right_cancel h),
    ← Finset.sum_add_distrib]

/-- If the half-projectors `(1 + S a)/2` preserve a sublattice `M`, then every unnormalised
character projection maps `M` into `2^r M`. -/
lemma charProj_mem_smul_of_halfProj (hS0 : S 0 = 1) (hadd : ∀ a b, S (a + b) = S a * S b)
    (M : Submodule ℤ (Fin c → ℤ))
    (hproj : ∀ a, ∀ v ∈ M, ∃ w ∈ M, v + S a *ᵥ v = (2 : ℤ) • w)
    (l : Fin r → ZMod 2) (x : Fin c → ℤ) (hx : x ∈ M) :
    ∃ m ∈ M, charProj S l x = (2 ^ r : ℤ) • m := by
  classical
  suffices h : ∀ s : Finset (Fin r), ∀ x ∈ M, ∃ m ∈ M,
      ∑ a ∈ suppSet s, charSign l a • (S a *ᵥ x) = (2 ^ s.card : ℤ) • m by
    obtain ⟨m, hm, he⟩ := h Finset.univ x hx
    refine ⟨m, hm, ?_⟩
    rw [suppSet_univ, Finset.card_univ, Fintype.card_fin] at he
    exact he
  intro s
  induction s using Finset.induction_on with
  | empty =>
    intro x hx
    refine ⟨x, hx, ?_⟩
    rw [suppSet_empty, Finset.sum_singleton, charSign_zero, hS0, Matrix.one_mulVec,
      Finset.card_empty, pow_zero, one_smul]
  | insert j s hj ih =>
    intro x hx
    obtain ⟨e, he⟩ : ∃ e, e = (Pi.single j 1 : Fin r → ZMod 2) := ⟨_, rfl⟩
    obtain ⟨w, hw, hwe⟩ := hproj e x hx
    -- `x + χ(e) S_e x = 2 w'` with `w' ∈ M`
    obtain ⟨w', hw', hwe'⟩ : ∃ w' ∈ M, x + charSign l e • (S e *ᵥ x) = (2 : ℤ) • w' := by
      by_cases hl : charSign l e = 1
      · exact ⟨w, hw, by rw [hl, one_smul]; exact hwe⟩
      · have hl' : charSign l e = -1 := by
          unfold charSign at hl ⊢; split_ifs at hl ⊢ <;> simp_all
        refine ⟨x - w, M.sub_mem hx hw, ?_⟩
        rw [hl', neg_one_smul, smul_sub, ← hwe]
        abel
    obtain ⟨m, hm, hme⟩ := ih w' hw'
    refine ⟨m, hm, ?_⟩
    rw [sum_suppSet_insert s j hj, Finset.card_insert_of_notMem hj, ← he]
    have : ∀ a, charSign l a • (S a *ᵥ x) + charSign l (a + e) • (S (a + e) *ᵥ x) =
        (2 : ℤ) • (charSign l a • (S a *ᵥ w')) := by
      intro a
      have h := congrArg (fun v => charSign l a • (S a *ᵥ v)) hwe'
      simp only [Matrix.mulVec_add, Matrix.mulVec_smul, smul_add] at h
      rw [charSign_add, hadd, ← Matrix.mulVec_mulVec, ← smul_smul, smul_comm (2 : ℤ)]
      rw [← h, smul_comm (charSign l a) (charSign l e)]
    simp only [this]
    rw [← Finset.smul_sum, hme, smul_smul, pow_succ, mul_comm]


lemma bilin_conj (A G : Matrix (Fin c) (Fin c) ℤ) (x y : Fin c → ℤ) :
    x ⬝ᵥ ((Aᵀ * G * A) *ᵥ y) = (A *ᵥ x) ⬝ᵥ (G *ᵥ (A *ᵥ y)) := by
  rw [← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec, Matrix.dotProduct_mulVec,
    Matrix.vecMul_transpose]

lemma entry_eq_bilin (X : Matrix (Fin c) (Fin c) ℤ) (i j : Fin c) :
    X i j = Pi.single i 1 ⬝ᵥ (X *ᵥ Pi.single j 1) := by
  simp [dotProduct, Pi.single_apply]

lemma exists_basis_fin_of_finite_index (M : Submodule ℤ (Fin c → ℤ))
    (hM : Nat.card ((Fin c → ℤ) ⧸ M) ≠ 0) : Nonempty (Module.Basis (Fin c) ℤ M) := by
  obtain ⟨n, b⟩ := Submodule.basisOfPid (Pi.basisFun ℤ (Fin c)) M
  have hn : n = c := by
    have h1 : Module.finrank ℤ M = n := by rw [Module.finrank_eq_card_basis b, Fintype.card_fin]
    have h2 := Submodule.finrank_le M
    rw [Module.finrank_fintype_fun_eq_card, Fintype.card_fin] at h2
    have h3 : c ≤ Module.finrank ℤ M := by
      have hmem : ∀ x : Fin c → ℤ, ((Nat.card ((Fin c → ℤ) ⧸ M) : ℕ) : ℤ) • x ∈ M := by
        intro x
        rw [← Submodule.Quotient.mk_eq_zero, Submodule.Quotient.mk_smul, natCast_zsmul]
        exact card_nsmul_eq_zero'
      let f : (Fin c → ℤ) →ₗ[ℤ] M := LinearMap.codRestrict M
        (((Nat.card ((Fin c → ℤ) ⧸ M) : ℕ) : ℤ) • LinearMap.id) (fun x => hmem x)
      have hf : Function.Injective f := by
        intro x y hxy
        have h := congrArg Subtype.val hxy
        simp only [f, LinearMap.codRestrict_apply, LinearMap.smul_apply, LinearMap.id_apply] at h
        exact smul_right_injective _ (by exact_mod_cast hM) h
      have := LinearMap.finrank_le_finrank_of_injective hf
      simpa [Module.finrank_fintype_fun_eq_card] using this
    omega
  subst hn
  exact ⟨b⟩

/-- **Integral projector criterion, lattice part** (K11, Theorem "maximal"). Let `a ↦ S a` be an
isometric action of `F₂^r` on an even unimodular lattice `(ℤ^c, G)`. Suppose `M ⊆ ℤ^c` is a
sublattice with `(M, M) ⊆ 2ℤ`, `(v, v) ∈ 4ℤ` on `M`, `[ℤ^c : M]² = 2^c`, and every half-projector
`(1 + S a)/2` maps `M` into `M`. Then `|image of S|^8 ≤ 2^c`. -/
theorem card_range_pow_le_of_halfProj (Γ : GramData c)
    (hiso : ∀ a, (S a)ᵀ * Γ.G * S a = Γ.G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) (M : Submodule ℤ (Fin c → ℤ))
    (hM2 : ∀ v ∈ M, ∀ w ∈ M, (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w))
    (hM4 : ∀ v ∈ M, (4 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ v))
    (hidx : Nat.card ((Fin c → ℤ) ⧸ M) ^ 2 = 2 ^ c)
    (hproj : ∀ a, ∀ v ∈ M, ∃ w ∈ M, v + S a *ᵥ v = (2 : ℤ) • w) :
    Nat.card (Set.range S) ^ 8 ≤ 2 ^ c := by
  classical
  have hcard0 : Nat.card ((Fin c → ℤ) ⧸ M) ≠ 0 := by
    intro h
    rw [h] at hidx
    exact absurd hidx.symm (by positivity)
  obtain ⟨bM⟩ := exists_basis_fin_of_finite_index M hcard0
  let W : Matrix (Fin c) (Fin c) ℤ := Matrix.of fun i j => (bM j : Fin c → ℤ) i
  have hWv : ∀ y, W *ᵥ y = ∑ j, y j • (bM j : Fin c → ℤ) := by
    intro y
    funext i
    simp [W, Matrix.mulVec, dotProduct, Finset.sum_apply, mul_comm]
  have hWmem : ∀ y, W *ᵥ y ∈ M := by
    intro y
    rw [hWv]
    exact Submodule.sum_mem _ (fun j _ => Submodule.smul_mem _ _ (bM j).2)
  have hWrepr : ∀ m (hm : m ∈ M), W *ᵥ (bM.repr ⟨m, hm⟩) = m := by
    intro m hm
    rw [hWv]
    have h2 := congrArg Subtype.val (bM.sum_repr ⟨m, hm⟩)
    rw [Submodule.coe_sum] at h2
    simpa using h2
  have hWinj : Function.Injective W.mulVec := by
    intro y z hyz
    have h : ∑ j, (y - z) j • bM j = 0 := by
      apply Subtype.ext
      rw [Submodule.coe_sum]
      simp only [Submodule.coe_smul, Submodule.coe_zero]
      rw [← hWv, Matrix.mulVec_sub, hyz, sub_self]
    have := Fintype.linearIndependent_iff.1 bM.linearIndependent (y - z) h
    funext j
    exact sub_eq_zero.1 (this j)
  have hdetW : W.det ^ 2 = 2 ^ c := by
    have hidx' := Submodule.natAbs_det_basis_change (Pi.basisFun ℤ (Fin c)) M bM
    have hQ : (Pi.basisFun ℤ (Fin c)).det ((↑) ∘ bM) = W.det := by
      rw [Module.Basis.det_apply]
      exact congrArg Matrix.det (by ext i j; simp [Module.Basis.toMatrix_apply, W])
    rw [hQ] at hidx'
    have h3 : ((W.det.natAbs : ℕ) : ℤ) ^ 2 = ((2 ^ c : ℕ) : ℤ) := by
      rw [hidx', ← Nat.cast_pow, hidx]
    rw [Int.natCast_natAbs, sq_abs] at h3
    rw [h3, Nat.cast_pow, Nat.cast_ofNat]
  have hdet0 : W.det ≠ 0 := by
    intro h
    rw [h] at hdetW
    exact absurd hdetW (by rw [zero_pow two_ne_zero]; exact (by positivity : (0 : ℤ) < 2 ^ c).ne)
  have cancel2 : ∀ X Y : Matrix (Fin c) (Fin c) ℤ, (2 : ℤ) • X = (2 : ℤ) • Y → X = Y :=
    fun X Y h => smul_right_injective _ (two_ne_zero) h
  -- the rescaled Gram matrix
  have hdiv : ∀ i j, (2 : ℤ) ∣ (Wᵀ * Γ.G * W) i j := by
    intro i j
    rw [entry_eq_bilin (Wᵀ * Γ.G * W), bilin_conj]
    exact hM2 _ (hWmem _) _ (hWmem _)
  let GN : Matrix (Fin c) (Fin c) ℤ := Matrix.of fun i j => (Wᵀ * Γ.G * W) i j / 2
  have hGN : (2 : ℤ) • GN = Wᵀ * Γ.G * W := by
    ext i j
    simp only [GN, Matrix.smul_apply, Matrix.of_apply, smul_eq_mul]
    exact Int.mul_ediv_cancel' (hdiv i j)
  have hGNsymm : GNᵀ = GN := by
    apply cancel2
    rw [← Matrix.transpose_smul, hGN, Matrix.transpose_mul, Matrix.transpose_mul,
      Matrix.transpose_transpose, Γ.symm, Matrix.mul_assoc]
  have hGNquad : ∀ x, 2 * (x ⬝ᵥ (GN *ᵥ x)) = (W *ᵥ x) ⬝ᵥ (Γ.G *ᵥ (W *ᵥ x)) := by
    intro x
    rw [← bilin_conj, ← hGN, Matrix.smul_mulVec, dotProduct_smul, smul_eq_mul]
  have hGNpos : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (GN *ᵥ x) := by
    intro x hx
    have hWx : W *ᵥ x ≠ 0 := by
      intro h
      apply hx
      apply hWinj
      rw [h, Matrix.mulVec_zero]
    have := Γ.posDef _ hWx
    rw [← hGNquad] at this
    omega
  have hGNeven : ∀ i, 2 ∣ GN i i := by
    intro i
    have h4 : (4 : ℤ) ∣ (Wᵀ * Γ.G * W) i i := by
      rw [entry_eq_bilin (Wᵀ * Γ.G * W), bilin_conj]
      exact hM4 _ (hWmem _)
    show (2 : ℤ) ∣ (Wᵀ * Γ.G * W) i i / 2
    omega
  have hGNdet : GN.det = 1 := by
    have h1 := congrArg Matrix.det hGN
    rw [Matrix.det_smul, Matrix.det_mul, Matrix.det_mul, Matrix.det_transpose, Γ.det_one,
      Fintype.card_fin, mul_one, ← sq, hdetW] at h1
    have h2 : (2 : ℤ) ^ c ≠ 0 := by positivity
    have := mul_left_cancel₀ h2 (h1.trans (mul_one _).symm)
    exact this
  let ΓN : GramData c := ⟨GN, hGNsymm, hGNpos, hGNeven, hGNdet⟩
  -- the conjugated action
  have hSmem : ∀ a, ∀ v ∈ M, S a *ᵥ v ∈ M := by
    intro a v hv
    obtain ⟨w, hw, hwe⟩ := hproj a v hv
    have : S a *ᵥ v = (2 : ℤ) • w - v := by rw [← hwe]; abel
    rw [this]
    exact M.sub_mem (M.smul_mem _ hw) hv
  let SN : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ := fun a =>
    Matrix.of fun i j => bM.repr ⟨S a *ᵥ (bM j : Fin c → ℤ), hSmem a _ (bM j).2⟩ i
  have hWSN : ∀ a, W * SN a = S a * W := by
    intro a
    ext i j
    have h := congrFun (hWrepr _ (hSmem a _ (bM j).2)) i
    exact h
  have hWcancel : ∀ X Y : Matrix (Fin c) (Fin c) ℤ, W * X = W * Y → X = Y := by
    intro X Y h
    ext i j
    have : W *ᵥ (fun k => X k j) = W *ᵥ (fun k => Y k j) := by
      funext i'
      exact congrFun (congrFun h i') j
    exact congrFun (hWinj this) i
  have hWcancelR : ∀ X Y : Matrix (Fin c) (Fin c) ℤ, X * W = Y * W → X = Y := by
    intro X Y h
    have h2 : X * W * W.adjugate = Y * W * W.adjugate := by rw [h]
    rw [Matrix.mul_assoc, Matrix.mul_assoc, Matrix.mul_adjugate, Matrix.mul_smul,
      Matrix.mul_smul, Matrix.mul_one, Matrix.mul_one] at h2
    exact smul_right_injective _ hdet0 h2
  have hSN0 : SN 0 = 1 := hWcancel _ _ (by rw [hWSN, hS0, Matrix.one_mul, Matrix.mul_one])
  have hSNadd : ∀ a b, SN (a + b) = SN a * SN b := by
    intro a b
    apply hWcancel
    rw [hWSN, hadd, Matrix.mul_assoc, ← hWSN, ← Matrix.mul_assoc, ← hWSN, Matrix.mul_assoc]
  have hSNiso : ∀ a, (SN a)ᵀ * ΓN.G * SN a = ΓN.G := by
    intro a
    show (SN a)ᵀ * GN * SN a = GN
    apply cancel2
    calc (2 : ℤ) • ((SN a)ᵀ * GN * SN a) = (SN a)ᵀ * ((2 : ℤ) • GN) * SN a := by
          rw [Matrix.mul_smul, Matrix.smul_mul]
      _ = (W * SN a)ᵀ * Γ.G * (W * SN a) := by
          rw [hGN, Matrix.transpose_mul]; simp only [Matrix.mul_assoc]
      _ = (S a * W)ᵀ * Γ.G * (S a * W) := by rw [hWSN]
      _ = Wᵀ * ((S a)ᵀ * Γ.G * S a) * W := by
          rw [Matrix.transpose_mul]; simp only [Matrix.mul_assoc]
      _ = (2 : ℤ) • GN := by rw [hiso, hGN]
  have hiff : ∀ a b, SN a = SN b ↔ S a = S b := by
    intro a b
    constructor
    · intro h
      apply hWcancelR
      rw [← hWSN, ← hWSN, h]
    · intro h
      apply hWcancel
      rw [hWSN, hWSN, h]
  have hrange : Nat.card (Set.range S) = Nat.card (Set.range SN) := by
    let f : Set.range S → Set.range SN := fun X => ⟨SN (Classical.choose X.2), _, rfl⟩
    refine Nat.card_congr (Equiv.ofBijective f ⟨?_, ?_⟩)
    · intro X Y hXY
      have h := congrArg Subtype.val hXY
      simp only [f] at h
      rw [hiff, Classical.choose_spec X.2, Classical.choose_spec Y.2] at h
      exact Subtype.ext h
    · rintro ⟨_, a, rfl⟩
      refine ⟨⟨S a, a, rfl⟩, Subtype.ext ?_⟩
      simp only [f]
      rw [hiff]
      exact Classical.choose_spec (⟨a, rfl⟩ : ∃ b, S b = S a)
  have htop : charSum SN = ⊤ := by
    rw [eq_top_iff]
    intro y _
    apply mem_charSum_of_proj SN hSN0 hSNadd (0 : Fin r → ZMod 2)
    intro l _
    obtain ⟨m, hm, hme⟩ := charProj_mem_smul_of_halfProj S hS0 hadd M hproj l (W *ᵥ y)
      (hWmem y)
    refine ⟨bM.repr ⟨m, hm⟩, hWinj ?_⟩
    rw [Matrix.mulVec_smul, hWrepr, ← hme]
    unfold charProj
    rw [Matrix.mulVec_sum]
    refine Finset.sum_congr rfl (fun a _ => ?_)
    rw [Matrix.mulVec_smul, Matrix.mulVec_mulVec, hWSN, ← Matrix.mulVec_mulVec]
  have hg : Nat.card ((Fin c → ℤ) ⧸ charSum SN) = 2 ^ 0 := by
    rw [htop, pow_zero]
    exact Nat.card_unique
  have := glue_bound SN ΓN hSNiso hSN0 hSNadd hg
  rw [← hrange, mul_zero, add_zero] at this
  exact this

end K11
end B905.LatticeL


open Matrix

namespace B905.LatticeL
namespace K11

variable {c r : ℕ}

/-! ### The extended phase function -/

/-- `u ↦ 2^r u` from `ZMod 2` to `ZMod 2^(r+1)`. -/
def emb (r : ℕ) (u : ZMod 2) : ZMod (2 ^ (r + 1)) := 2 ^ r * ((u.val : ℕ) : ZMod (2 ^ (r + 1)))

lemma emb_intCast (n : ℤ) : emb r (n : ZMod 2) = 2 ^ r * (n : ZMod (2 ^ (r + 1))) := by
  unfold emb
  have h := (half_mul_intCast_eq_iff (r := r) (((n : ZMod 2).val : ℕ) : ℤ) n).2
    (by rw [Int.cast_natCast, ZMod.natCast_zmod_val])
  rw [Int.cast_natCast] at h
  exact h

lemma emb_add (u v : ZMod 2) : emb r (u + v) = emb r u + emb r v := by
  have hu : u = (((u.val : ℕ) : ℤ) : ZMod 2) := by rw [Int.cast_natCast, ZMod.natCast_zmod_val]
  have hv : v = (((v.val : ℕ) : ℤ) : ZMod 2) := by rw [Int.cast_natCast, ZMod.natCast_zmod_val]
  rw [hu, hv, ← Int.cast_add, emb_intCast, emb_intCast, emb_intCast]
  push_cast
  ring

lemma emb_zero : emb r 0 = 0 := by simp [emb]

lemma two_pow_mul_two_mul (k : ℤ) :
    (2 ^ r : ZMod (2 ^ (r + 1))) * (((2 * k : ℤ)) : ZMod (2 ^ (r + 1))) = 0 := by
  have h := (half_mul_intCast_eq_iff (r := r) (2 * k) 0).2
    (by rw [Int.cast_mul, Int.cast_zero]; rw [show ((2 : ℤ) : ZMod 2) = 0 by decide, zero_mul])
  rw [Int.cast_zero, mul_zero] at h
  exact h

lemma upper_polar {n : ℕ} (D : Matrix (Fin n) (Fin n) ℤ) (hD : ∀ i j, D j i = -D i j)
    (x y : Fin n → ℤ) :
    (∑ i, ∑ j, if i < j then D i j * (x + y) i * (x + y) j else 0 : ℤ) =
      (∑ i, ∑ j, if i < j then D i j * x i * x j else 0) +
      (∑ i, ∑ j, if i < j then D i j * y i * y j else 0) + x ⬝ᵥ (D *ᵥ y) +
      2 * (∑ i, ∑ j, if i < j then D i j * y i * x j else 0) := by
  have hdiag : ∀ i, D i i = 0 := fun i => by have := hD i i; omega
  have h1 : x ⬝ᵥ (D *ᵥ y) = (∑ i, ∑ j, if i < j then D i j * x i * y j else 0) +
      (∑ i, ∑ j, if j < i then D i j * x i * y j else 0) := by
    simp only [dotProduct, mulVec, Finset.mul_sum, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun j _ => ?_))
    rcases lt_trichotomy i j with h | h | h
    · rw [if_pos h, if_neg (lt_asymm h)]; ring
    · subst h; simp [hdiag]
    · rw [if_neg (lt_asymm h), if_pos h]; ring
  have h2 : (∑ i, ∑ j, if j < i then D i j * x i * y j else 0 : ℤ) =
      ∑ i, ∑ j, if i < j then -(D i j * y i * x j) else 0 := by
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun j _ => ?_))
    split_ifs
    · rw [hD]; ring
    · rfl
  rw [h1, h2]
  simp only [Finset.mul_sum, ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun j _ => ?_))
  split_ifs
  · simp only [Pi.add_apply]; ring
  · ring

lemma lowerC_add_transpose (Γ : GramData c) : lowerC Γ.G + (lowerC Γ.G)ᵀ = Γ.G := by
  ext i j
  have hs : Γ.G j i = Γ.G i j := by
    have := congrFun (congrFun Γ.symm i) j
    simpa only [Matrix.transpose_apply] using this
  simp only [Matrix.add_apply, Matrix.transpose_apply, lowerC, Matrix.of_apply]
  rcases lt_trichotomy i j with h | h | h
  · rw [if_neg (lt_asymm h), if_neg (ne_of_lt h), if_pos h, hs, zero_add]
  · subst h
    rw [if_neg (lt_irrefl _), if_pos rfl]
    obtain ⟨k, hk⟩ := Γ.evenDiag i
    rw [hk]
    omega
  · rw [if_pos h, if_neg (lt_asymm h), if_neg (ne_of_lt h), add_zero]

/-- The matrix `D_S = C - Sᵀ C S` whose strict upper part defines `F_S`. -/
def Dmat (G S : Matrix (Fin c) (Fin c) ℤ) : Matrix (Fin c) (Fin c) ℤ :=
  lowerC G - Sᵀ * lowerC G * S

lemma Dmat_antisymm (Γ : GramData c) (S : Matrix (Fin c) (Fin c) ℤ)
    (hS : Sᵀ * Γ.G * S = Γ.G) (i j : Fin c) : Dmat Γ.G S j i = -Dmat Γ.G S i j := by
  have h : Dmat Γ.G S + (Dmat Γ.G S)ᵀ = 0 := by
    calc Dmat Γ.G S + (Dmat Γ.G S)ᵀ =
        (lowerC Γ.G + (lowerC Γ.G)ᵀ) - Sᵀ * (lowerC Γ.G + (lowerC Γ.G)ᵀ) * S := by
          simp only [Dmat, Matrix.transpose_sub, Matrix.transpose_mul, Matrix.transpose_transpose,
            Matrix.mul_add, Matrix.add_mul, Matrix.mul_assoc]
          abel
      _ = 0 := by rw [lowerC_add_transpose, hS, sub_self]
  have := congrFun (congrFun h j) i
  simp only [Matrix.add_apply, Matrix.transpose_apply, Matrix.zero_apply] at this
  linarith

lemma Fbit_add (Γ : GramData c) (S : Matrix (Fin c) (Fin c) ℤ) (hS : Sᵀ * Γ.G * S = Γ.G)
    (x y : Fin c → ℤ) :
    Fbit Γ.G S (x + y) = Fbit Γ.G S x + Fbit Γ.G S y +
      ((x ⬝ᵥ (Dmat Γ.G S *ᵥ y) : ℤ) : ZMod 2) := by
  unfold Fbit
  have h := upper_polar (Dmat Γ.G S) (Dmat_antisymm Γ S hS) x y
  simp only [Dmat] at h
  rw [h]
  have h2 : ((2 : ℤ) : ZMod 2) = 0 := by decide
  simp only [Int.cast_add, Int.cast_mul, h2, zero_mul, add_zero, Dmat]

/-- The phase `φ_a(x) = t_a · x + 2^r F_{S_a}(x)` of the lift of `a` on the lattice vector `x`. -/
def phase {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (a : Fin r → ZMod 2)
    (x : Fin c → ℤ) : ZMod (2 ^ (r + 1)) :=
  ∑ i, L.t a i * ((x i : ℤ) : ZMod (2 ^ (r + 1))) + emb r (Fbit G (L.S a) x)

lemma phase_add (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (x y : Fin c → ℤ) :
    phase L a (x + y) = phase L a x + phase L a y +
      2 ^ r * (((x ⬝ᵥ (Dmat Γ.G (L.S a) *ᵥ y) : ℤ)) : ZMod (2 ^ (r + 1))) := by
  unfold phase
  rw [Fbit_add Γ _ (L.isometry a), emb_add, emb_add, emb_intCast]
  simp only [Pi.add_apply, Int.cast_add, mul_add, Finset.sum_add_distrib]
  ring

lemma single_eq_one_col (i : Fin c) :
    (Pi.single i 1 : Fin c → ℤ) = fun k => (1 : Matrix (Fin c) (Fin c) ℤ) k i := by
  funext k
  simp [Matrix.one_apply, Pi.single_apply]

lemma phase_single {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (a : Fin r → ZMod 2)
    (i : Fin c) : phase L a (Pi.single i 1) = L.t a i := by
  unfold phase
  rw [single_eq_one_col, Fbit_basis, emb_zero, add_zero]
  exact sum_mul_one_col _ i

lemma phase_zero_elem {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (x : Fin c → ℤ) : phase L 0 x = 0 := by
  unfold phase
  rw [L.t_zero, L.S_zero, Fbit_one, emb_zero]
  simp

/-- Two maps `ℤ^n → A` with the same polarisation and the same values on the standard basis
coincide. -/
lemma eq_of_same_polar {n : ℕ} {A : Type*} [AddCommGroup A] (f g : (Fin n → ℤ) → A)
    (h : ∀ x y, f (x + y) - f x - f y = g (x + y) - g x - g y)
    (hs : ∀ i, f (Pi.single i 1) = g (Pi.single i 1)) : f = g := by
  have h0 : f 0 - g 0 = 0 := by
    have := h 0 0
    rw [add_zero] at this
    calc f 0 - g 0 = -((f 0 - f 0 - f 0) - (g 0 - g 0 - g 0)) := by abel
      _ = 0 := by rw [this, sub_self, neg_zero]
  let φ : (Fin n → ℤ) →+ A :=
    { toFun := fun x => f x - g x
      map_zero' := h0
      map_add' := fun x y => by
        have := h x y
        calc f (x + y) - g (x + y) =
            ((f (x + y) - f x - f y) - (g (x + y) - g x - g y)) + (f x - g x) + (f y - g y) := by
              abel
          _ = f x - g x + (f y - g y) := by rw [this, sub_self, zero_add] }
  have hφ : φ = 0 := by
    apply AddMonoidHom.functions_ext
    intro i k
    have : (Pi.single i k : Fin n → ℤ) = k • Pi.single i 1 := by
      funext j; simp [Pi.single_apply]
    rw [this, map_zsmul, AddMonoidHom.zero_apply]
    show k • (f (Pi.single i 1) - g (Pi.single i 1)) = 0
    rw [hs i, sub_self, smul_zero]
  funext x
  have := congrArg (fun F => F x) hφ
  simp only [AddMonoidHom.zero_apply] at this
  exact sub_eq_zero.1 this

lemma mulVec_single_one_eq {d : ℕ} (M : Matrix (Fin c) (Fin d) ℤ) (i : Fin d) :
    M *ᵥ Pi.single i 1 = fun k => M k i := by
  funext k
  simp [Matrix.mulVec, dotProduct, Pi.single_apply]

lemma Dmat_mul_add (G : Matrix (Fin c) (Fin c) ℤ) (A B : Matrix (Fin c) (Fin c) ℤ) :
    Dmat G (A * B) = Dmat G B + Bᵀ * Dmat G A * B := by
  simp only [Dmat, Matrix.transpose_mul, Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_assoc]
  abel

/-- **Extended cocycle law** `φ_{a+b}(x) = φ_b(x) + φ_a(S_b x)` for all lattice vectors. -/
lemma phase_cocycle (Γ : GramData c) (L : LiftedAction Γ.G r) (a b : Fin r → ZMod 2)
    (x : Fin c → ℤ) : phase L (a + b) x = phase L b x + phase L a (L.S b *ᵥ x) := by
  have := eq_of_same_polar (phase L (a + b)) (fun x => phase L b x + phase L a (L.S b *ᵥ x))
    (fun x y => ?_) (fun i => ?_)
  · exact congrFun this x
  · rw [phase_add Γ L, Matrix.mulVec_add, phase_add Γ L, phase_add Γ L, L.S_add, Dmat_mul_add]
    have e : (L.S b *ᵥ x) ⬝ᵥ (Dmat Γ.G (L.S a) *ᵥ (L.S b *ᵥ y)) =
        x ⬝ᵥ (((L.S b)ᵀ * Dmat Γ.G (L.S a) * L.S b) *ᵥ y) := by
      rw [← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec, Matrix.dotProduct_mulVec x,
        Matrix.vecMul_transpose]
    rw [e, Matrix.add_mulVec, dotProduct_add, Int.cast_add]
    ring
  · rw [phase_single, phase_single, L.cocycle a b i, mulVec_single_one_eq]
    unfold phase
    rw [add_assoc]
    rfl

lemma Dmat_mul_self (G S : Matrix (Fin c) (Fin c) ℤ) (hSS : S * S = 1) :
    Dmat G S * S = lowerC G * S - Sᵀ * lowerC G := by
  rw [Dmat, Matrix.sub_mul, Matrix.mul_assoc, hSS, Matrix.mul_one]

/-- **Square law** `φ_a(x + S_a x) = 2^r (x, S_a x)`. -/
lemma phase_square (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (x : Fin c → ℤ) :
    phase L a (x + L.S a *ᵥ x) =
      2 ^ r * (((x ⬝ᵥ (Γ.G *ᵥ (L.S a *ᵥ x)) : ℤ)) : ZMod (2 ^ (r + 1))) := by
  have h0 := phase_cocycle Γ L a a x
  rw [add_self_fun, phase_zero_elem] at h0
  rw [phase_add Γ L, ← h0, zero_add]
  have hSS : L.S a * L.S a = 1 := by rw [← L.S_add, add_self_fun, L.S_zero]
  have key : x ⬝ᵥ (Dmat Γ.G (L.S a) *ᵥ (L.S a *ᵥ x)) =
      x ⬝ᵥ (Γ.G *ᵥ (L.S a *ᵥ x)) - 2 * (x ⬝ᵥ ((lowerC Γ.G)ᵀ *ᵥ (L.S a *ᵥ x))) := by
    rw [Matrix.mulVec_mulVec, Dmat_mul_self _ _ hSS, Matrix.sub_mulVec, dotProduct_sub,
      show Γ.G *ᵥ (L.S a *ᵥ x) = (lowerC Γ.G + (lowerC Γ.G)ᵀ) *ᵥ (L.S a *ᵥ x) by
        rw [lowerC_add_transpose], Matrix.add_mulVec, dotProduct_add]
    have e : x ⬝ᵥ (((L.S a)ᵀ * lowerC Γ.G) *ᵥ x) = x ⬝ᵥ ((lowerC Γ.G)ᵀ *ᵥ (L.S a *ᵥ x)) := by
      rw [← Matrix.mulVec_mulVec, Matrix.dotProduct_mulVec, Matrix.vecMul_transpose,
        dotProduct_comm, Matrix.dotProduct_mulVec x (lowerC Γ.G)ᵀ (L.S a *ᵥ x),
        Matrix.vecMul_transpose]
    rw [e, ← Matrix.mulVec_mulVec]
    ring
  rw [key, sub_eq_add_neg, show -(2 * (x ⬝ᵥ ((lowerC Γ.G)ᵀ *ᵥ (L.S a *ᵥ x)))) =
    2 * (-(x ⬝ᵥ ((lowerC Γ.G)ᵀ *ᵥ (L.S a *ᵥ x)))) by ring, Int.cast_add, mul_add,
    two_pow_mul_two_mul, add_zero]

/-- Phase of a toral element: `φ_a(x) = 2^r (τ_a · x)` with `τ_a` the top bits of `t_a`. -/
lemma phase_toral {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (a : Fin r → ZMod 2)
    (ha : L.S a = 1) (x : Fin c → ℤ) :
    phase L a x = 2 ^ r * ((((fun i => topBit (L.t a i)) ⬝ᵥ x : ℤ)) : ZMod (2 ^ (r + 1))) := by
  unfold phase
  rw [ha, Fbit_one, emb_zero, add_zero]
  have ht : ∀ i, L.t a i = 2 ^ r * ((topBit (L.t a i) : ℤ) : ZMod (2 ^ (r + 1))) :=
    fun i => two_torsion_eq _ (L.two_mul_t a ha i)
  simp only [dotProduct, Int.cast_sum, Int.cast_mul, Finset.mul_sum]
  refine Finset.sum_congr rfl (fun i _ => ?_)
  have h := ht i
  generalize topBit (L.t a i) = k at h ⊢
  rw [h]
  ring

lemma bilin_fixed_zero (G S : Matrix (Fin c) (Fin c) ℤ) (u u' : Fin c → ℤ)
    (hu : S *ᵥ u = u) (hu' : S *ᵥ u' = u') : u ⬝ᵥ (Dmat G S *ᵥ u') = 0 := by
  have e : u ⬝ᵥ ((Sᵀ * lowerC G * S) *ᵥ u') = u ⬝ᵥ (lowerC G *ᵥ u') := by
    rw [← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec, hu', Matrix.dotProduct_mulVec,
      Matrix.vecMul_transpose, hu]
  rw [Dmat, Matrix.sub_mulVec, dotProduct_sub, e, sub_self]

/-- On the fixed lattice of `S_a`, written in the basis `U_a`, the phase is `2^r (y · b_a)`. -/
lemma phase_U (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) (y : Fin (F.d a) → ℤ) :
    phase L a (F.U a *ᵥ y) =
      2 ^ r * (((y ⬝ᵥ (fun j => ((F.b a j).val : ℤ)) : ℤ)) : ZMod (2 ^ (r + 1))) := by
  have hfix : ∀ y, L.S a *ᵥ (F.U a *ᵥ y) = F.U a *ᵥ y := by
    intro y
    have h := congrArg (fun M => M *ᵥ y) (F.U_fixed a)
    simp only [Matrix.sub_mul, Matrix.one_mul, Matrix.zero_mulVec, Matrix.sub_mulVec] at h
    rw [Matrix.mulVec_mulVec]
    exact sub_eq_zero.1 h
  have := eq_of_same_polar (fun y => phase L a (F.U a *ᵥ y))
    (fun y => 2 ^ r * (((y ⬝ᵥ (fun j => ((F.b a j).val : ℤ)) : ℤ)) : ZMod (2 ^ (r + 1))))
    (fun y y' => ?_) (fun j => ?_)
  · exact congrFun this y
  · rw [Matrix.mulVec_add, phase_add Γ L, bilin_fixed_zero _ _ _ _ (hfix y) (hfix y'),
      add_dotProduct, Int.cast_add]
    ring
  · rw [mulVec_single_one_eq]
    have e : (Pi.single j 1 ⬝ᵥ fun j => ((F.b a j).val : ℤ)) = ((F.b a j).val : ℤ) := by
      simp [dotProduct, Pi.single_apply]
    rw [e, Int.cast_natCast]
    exact F.b_spec a j

end K11
end B905.LatticeL


open Matrix

namespace B905.LatticeL
namespace K11

variable {c r : ℕ}

/-! ### Fixed lattices of involutions -/

lemma eq_one_of_mulVec {d : ℕ} (A : Matrix (Fin d) (Fin d) ℤ) (h : ∀ y, A *ᵥ y = y) : A = 1 := by
  ext i j
  have := congrFun (h (Pi.single j 1)) i
  rw [mulVec_single_one_eq] at this
  simp only [Pi.single_apply] at this
  rw [Matrix.one_apply]
  exact this

lemma fixed_mulVec {d : ℕ} (S : Matrix (Fin c) (Fin c) ℤ) (U : Matrix (Fin c) (Fin d) ℤ)
    (hfix : (S - 1) * U = 0) (y : Fin d → ℤ) : S *ᵥ (U *ᵥ y) = U *ᵥ y := by
  have h := congrArg (fun M => M *ᵥ y) hfix
  simp only [Matrix.sub_mul, Matrix.one_mul, Matrix.zero_mulVec, Matrix.sub_mulVec] at h
  rw [Matrix.mulVec_mulVec]
  exact sub_eq_zero.1 h

lemma fixed_mul {d : ℕ} (S : Matrix (Fin c) (Fin c) ℤ) (U : Matrix (Fin c) (Fin d) ℤ)
    (hfix : (S - 1) * U = 0) : S * U = U := by
  rw [Matrix.sub_mul, Matrix.one_mul, sub_eq_zero] at hfix
  exact hfix

/-- A saturated sublattice given by an injective basis matrix `U` is a direct summand: `U` has
an integral left inverse. -/
lemma exists_left_inverse {d : ℕ} (S : Matrix (Fin c) (Fin c) ℤ) (U : Matrix (Fin c) (Fin d) ℤ)
    (hfix : (S - 1) * U = 0) (hspan : ∀ x, (S - 1) *ᵥ x = 0 → ∃ y, U *ᵥ y = x)
    (hinj : Function.Injective U.mulVec) : ∃ P : Matrix (Fin d) (Fin c) ℤ, P * U = 1 := by
  classical
  let φ : (Fin c → ℤ) →ₗ[ℤ] (Fin c → ℤ) := (S - 1).mulVecLin
  obtain ⟨s, hs⟩ := Module.projective_lifting_property φ.rangeRestrict LinearMap.id
    (LinearMap.surjective_rangeRestrict φ)
  let p : (Fin c → ℤ) →ₗ[ℤ] (Fin c → ℤ) := LinearMap.id - s.comp φ.rangeRestrict
  have hφs : ∀ z, φ (s z) = z := by
    intro z
    have := congrArg Subtype.val (LinearMap.congr_fun hs z)
    simpa using this
  have hp : ∀ x, (S - 1) *ᵥ p x = 0 := by
    intro x
    show φ (x - s (φ.rangeRestrict x)) = 0
    rw [map_sub, hφs]
    simp [φ]
  have hpU : ∀ y, p (U *ᵥ y) = U *ᵥ y := by
    intro y
    have h0 : φ.rangeRestrict (U *ᵥ y) = 0 := by
      apply Subtype.ext
      simp only [LinearMap.codRestrict_apply, ZeroMemClass.coe_zero, φ,
        LinearMap.rangeRestrict, Matrix.mulVecLin_apply]
      rw [Matrix.sub_mulVec, fixed_mulVec S U hfix, Matrix.one_mulVec, sub_self]
    show U *ᵥ y - s (φ.rangeRestrict (U *ᵥ y)) = U *ᵥ y
    rw [h0, map_zero, sub_zero]
  choose Y hY using fun k : Fin c => hspan (p (Pi.single k 1)) (hp _)
  let P : Matrix (Fin d) (Fin c) ℤ := Matrix.of fun j k => Y k j
  have hUP : ∀ x, U *ᵥ (P *ᵥ x) = p x := by
    have := eq_of_same_polar (fun x => U *ᵥ (P *ᵥ x)) (fun x => p x) (fun x y => ?_)
      (fun k => ?_)
    · exact fun x => congrFun this x
    · simp only [Matrix.mulVec_add, map_add]; abel
    · rw [mulVec_single_one_eq]
      exact hY k
  refine ⟨P, eq_one_of_mulVec _ (fun y => hinj ?_)⟩
  rw [← Matrix.mulVec_mulVec, hUP, hpU]

/-- Surjectivity of `x ↦ Uᵀ G x` for a saturated fixed lattice of a unimodular lattice. -/
lemma exists_dual_preimage {d : ℕ} (Γ : GramData c) (S : Matrix (Fin c) (Fin c) ℤ)
    (U : Matrix (Fin c) (Fin d) ℤ) (hfix : (S - 1) * U = 0)
    (hspan : ∀ x, (S - 1) *ᵥ x = 0 → ∃ y, U *ᵥ y = x) (hinj : Function.Injective U.mulVec)
    (z : Fin d → ℤ) : ∃ x, Uᵀ *ᵥ (Γ.G *ᵥ x) = z := by
  obtain ⟨P, hP⟩ := exists_left_inverse S U hfix hspan hinj
  refine ⟨Γ.G.adjugate *ᵥ (Pᵀ *ᵥ z), ?_⟩
  rw [Matrix.mulVec_mulVec (M := Γ.G), Matrix.mul_adjugate, Γ.det_one, one_smul,
    Matrix.one_mulVec, Matrix.mulVec_mulVec (M := Uᵀ), ← Matrix.transpose_mul, hP,
    Matrix.transpose_one, Matrix.one_mulVec]

lemma invol_GS (Γ : GramData c) (S : Matrix (Fin c) (Fin c) ℤ) (hS : Sᵀ * Γ.G * S = Γ.G)
    (hSS : S * S = 1) : Sᵀ * Γ.G = Γ.G * S := by
  calc Sᵀ * Γ.G = Sᵀ * Γ.G * (S * S) := by rw [hSS, Matrix.mul_one]
    _ = Γ.G * S := by rw [← Matrix.mul_assoc, hS]

lemma dot_G_comm (Γ : GramData c) (x y : Fin c → ℤ) :
    x ⬝ᵥ (Γ.G *ᵥ y) = y ⬝ᵥ (Γ.G *ᵥ x) := dotProduct_mulVec_symm Γ.G Γ.symm y x

lemma dot_GS_comm (Γ : GramData c) (S : Matrix (Fin c) (Fin c) ℤ) (hS : Sᵀ * Γ.G * S = Γ.G)
    (hSS : S * S = 1) (x y : Fin c → ℤ) :
    x ⬝ᵥ (Γ.G *ᵥ (S *ᵥ y)) = y ⬝ᵥ (Γ.G *ᵥ (S *ᵥ x)) := by
  rw [Matrix.mulVec_mulVec (M := Γ.G), Matrix.dotProduct_mulVec, ← Matrix.mulVec_transpose,
    Matrix.transpose_mul, Γ.symm, invol_GS Γ S hS hSS, dotProduct_comm, ← Matrix.mulVec_mulVec]

/-- `x + S x` lies in the fixed lattice, with coordinates `y` satisfying `H y = 2 Uᵀ G x`. -/
lemma fixed_coords {d : ℕ} (Γ : GramData c) (S : Matrix (Fin c) (Fin c) ℤ)
    (hS : Sᵀ * Γ.G * S = Γ.G) (hSS : S * S = 1) (U : Matrix (Fin c) (Fin d) ℤ)
    (hfix : (S - 1) * U = 0) (y : Fin d → ℤ) (x : Fin c → ℤ) (hy : U *ᵥ y = x + S *ᵥ x) :
    (Uᵀ * Γ.G * U) *ᵥ y = (2 : ℤ) • (Uᵀ *ᵥ (Γ.G *ᵥ x)) := by
  have e : Uᵀ * Γ.G * S = Uᵀ * Γ.G := by
    rw [Matrix.mul_assoc, ← invol_GS Γ S hS hSS, ← Matrix.mul_assoc, ← Matrix.transpose_mul,
      fixed_mul S U hfix]
  rw [← Matrix.mulVec_mulVec, hy, Matrix.mulVec_add, Matrix.mulVec_mulVec (M := Uᵀ * Γ.G) (N := S),
    e, ← Matrix.mulVec_mulVec, two_smul]

lemma exists_fixed_coords {d : ℕ} (S : Matrix (Fin c) (Fin c) ℤ) (hSS : S * S = 1)
    (U : Matrix (Fin c) (Fin d) ℤ) (hspan : ∀ x, (S - 1) *ᵥ x = 0 → ∃ y, U *ᵥ y = x)
    (x : Fin c → ℤ) : ∃ y, U *ᵥ y = x + S *ᵥ x := by
  apply hspan
  rw [Matrix.sub_mulVec, Matrix.one_mulVec, Matrix.mulVec_add, Matrix.mulVec_mulVec, hSS,
    Matrix.one_mulVec]
  abel

/-! ### The characteristic property of the fixed bits -/

/-- `γ` is characteristic for `H` in the sense needed: for every `z` there is an integral
`y` with `H y = 2 z` and `z·y + γ·y` even. -/
def CharVec {d : ℕ} (H : Matrix (Fin d) (Fin d) ℤ) (γ : Fin d → ℤ) : Prop :=
  ∀ z : Fin d → ℤ, ∃ y : Fin d → ℤ, H *ᵥ y = (2 : ℤ) • z ∧ (2 : ℤ) ∣ z ⬝ᵥ y + γ ⬝ᵥ y

lemma charVec_of_phase {d : ℕ} (Γ : GramData c) (L : LiftedAction Γ.G r) (g : Fin r → ZMod 2)
    (U : Matrix (Fin c) (Fin d) ℤ) (hfix : (L.S g - 1) * U = 0)
    (hspan : ∀ x, (L.S g - 1) *ᵥ x = 0 → ∃ y, U *ᵥ y = x) (hinj : Function.Injective U.mulVec)
    (γ : Fin d → ℤ)
    (hph : ∀ y, phase L g (U *ᵥ y) = 2 ^ r * (((y ⬝ᵥ γ : ℤ)) : ZMod (2 ^ (r + 1)))) :
    CharVec (Uᵀ * Γ.G * U) γ := by
  intro z
  have hSS : L.S g * L.S g = 1 := by rw [← L.S_add, add_self_fun, L.S_zero]
  obtain ⟨x, hx⟩ := exists_dual_preimage Γ (L.S g) U hfix hspan hinj z
  obtain ⟨y, hy⟩ := exists_fixed_coords (L.S g) hSS U hspan x
  refine ⟨y, ?_, ?_⟩
  · rw [fixed_coords Γ (L.S g) (L.isometry g) hSS U hfix y x hy, hx]
  · have h1 := hph y
    rw [hy, phase_square Γ L g x] at h1
    have h2 := (half_mul_intCast_eq_iff (r := r) _ _).1 h1
    have hzy : z ⬝ᵥ y = x ⬝ᵥ (Γ.G *ᵥ x) + x ⬝ᵥ (Γ.G *ᵥ (L.S g *ᵥ x)) := by
      rw [← hx, dotProduct_comm, Matrix.dotProduct_mulVec, Matrix.vecMul_transpose, hy,
        dot_G_comm Γ (x + L.S g *ᵥ x) x, Matrix.mulVec_add, dotProduct_add]
    have hev := int_quad_even Γ.G Γ.symm Γ.evenDiag x
    apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1
    rw [Int.cast_add, hzy, Int.cast_add, dotProduct_comm γ, h2,
      (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).2 hev, zero_add, ← two_mul]
    rw [show (2 : ZMod 2) = 0 by decide, zero_mul]


/-! ### Rational quadratic forms and changes of basis -/

/-- Cast of an integral vector to `ℚ`. -/
abbrev qv {n : ℕ} (v : Fin n → ℤ) : Fin n → ℚ := fun i => (v i : ℚ)

/-- Cast of an integral matrix to `ℚ`. -/
abbrev qm {m n : ℕ} (M : Matrix (Fin m) (Fin n) ℤ) : Matrix (Fin m) (Fin n) ℚ :=
  M.map (Int.cast : ℤ → ℚ)

lemma qv_mulVec {m n : ℕ} (M : Matrix (Fin m) (Fin n) ℤ) (v : Fin n → ℤ) :
    qv (M *ᵥ v) = qm M *ᵥ qv v := by
  funext i
  simp [qv, qm, Matrix.mulVec, dotProduct]

lemma qv_dot {n : ℕ} (v w : Fin n → ℤ) : ((v ⬝ᵥ w : ℤ) : ℚ) = qv v ⬝ᵥ qv w := by
  simp [qv, dotProduct]

lemma qv_add {n : ℕ} (v w : Fin n → ℤ) : qv (v + w) = qv v + qv w := by
  funext i; simp [qv]

lemma qv_smul {n : ℕ} (k : ℤ) (v : Fin n → ℤ) : qv (k • v) = (k : ℚ) • qv v := by
  funext i; simp [qv]

lemma qm_mul {m n o : ℕ} (A : Matrix (Fin m) (Fin n) ℤ) (B : Matrix (Fin n) (Fin o) ℤ) :
    qm (A * B) = qm A * qm B := by
  ext i j
  simp [qm, Matrix.mul_apply]

lemma qm_transpose {m n : ℕ} (A : Matrix (Fin m) (Fin n) ℤ) : qm Aᵀ = (qm A)ᵀ := by
  ext i j; rfl

lemma qm_det {n : ℕ} (A : Matrix (Fin n) (Fin n) ℤ) : (qm A).det = ((A.det : ℤ) : ℚ) := by
  rw [show qm A = (Int.castRingHom ℚ).mapMatrix A from rfl, ← RingHom.map_det]
  rfl

lemma Q_add {d : ℕ} (H : Matrix (Fin d) (Fin d) ℚ) (hH : Hᵀ = H) (hu : IsUnit H.det)
    (γ δ w : Fin d → ℚ) (hw : H *ᵥ w = δ) :
    (γ + δ) ⬝ᵥ (H⁻¹ *ᵥ (γ + δ)) = γ ⬝ᵥ (H⁻¹ *ᵥ γ) + 2 * (γ ⬝ᵥ w) + δ ⬝ᵥ w := by
  have h1 : H⁻¹ *ᵥ δ = w := by
    rw [← hw, Matrix.mulVec_mulVec, Matrix.nonsing_inv_mul _ hu, Matrix.one_mulVec]
  have h2 : δ ⬝ᵥ (H⁻¹ *ᵥ γ) = γ ⬝ᵥ w := by
    rw [← hw, dotProduct_comm, Matrix.dotProduct_mulVec, ← Matrix.mulVec_transpose, hH,
      Matrix.mulVec_mulVec, Matrix.mul_nonsing_inv _ hu, Matrix.one_mulVec]
  rw [Matrix.mulVec_add, h1, dotProduct_add, add_dotProduct, add_dotProduct, h2]
  ring

lemma Q_basis_change {d : ℕ} (H V V' : Matrix (Fin d) (Fin d) ℚ) (hVV : V * V' = 1)
    (hu : IsUnit H.det) (hu' : IsUnit (Vᵀ * H * V).det) (γ : Fin d → ℚ) :
    (Vᵀ *ᵥ γ) ⬝ᵥ ((Vᵀ * H * V)⁻¹ *ᵥ (Vᵀ *ᵥ γ)) = γ ⬝ᵥ (H⁻¹ *ᵥ γ) := by
  have hw : (Vᵀ * H * V) *ᵥ (V' *ᵥ (H⁻¹ *ᵥ γ)) = Vᵀ *ᵥ γ := by
    rw [Matrix.mulVec_mulVec, Matrix.mul_assoc, hVV, Matrix.mul_one, ← Matrix.mulVec_mulVec,
      Matrix.mulVec_mulVec (M := H), Matrix.mul_nonsing_inv _ hu, Matrix.one_mulVec]
  rw [← hw, Matrix.mulVec_mulVec (M := (Vᵀ * H * V)⁻¹), Matrix.nonsing_inv_mul _ hu',
    Matrix.one_mulVec, hw]
  rw [dotProduct_comm, Matrix.dotProduct_mulVec, Matrix.vecMul_transpose, Matrix.mulVec_mulVec,
    hVV, Matrix.one_mulVec, dotProduct_comm]

lemma gram_symm {d : ℕ} (Γ : GramData c) (U : Matrix (Fin c) (Fin d) ℤ) :
    (Uᵀ * Γ.G * U)ᵀ = Uᵀ * Γ.G * U := by
  rw [Matrix.transpose_mul, Matrix.transpose_mul, Matrix.transpose_transpose, Γ.symm,
    Matrix.mul_assoc]

lemma gram_quad {d : ℕ} (G : Matrix (Fin c) (Fin c) ℤ) (U : Matrix (Fin c) (Fin d) ℤ)
    (y y' : Fin d → ℤ) : y ⬝ᵥ ((Uᵀ * G * U) *ᵥ y') = (U *ᵥ y) ⬝ᵥ (G *ᵥ (U *ᵥ y')) := by
  rw [← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec, Matrix.dotProduct_mulVec,
    Matrix.vecMul_transpose]

lemma gram_det_unit {d : ℕ} (Γ : GramData c) (U : Matrix (Fin c) (Fin d) ℤ)
    (hinj : Function.Injective U.mulVec) : IsUnit (qm (Uᵀ * Γ.G * U)).det := by
  rw [isUnit_iff_ne_zero, qm_det]
  have := int_posDef_det_pos (Uᵀ * Γ.G * U) (gram_symm Γ U) (fun y hy => by
    rw [gram_quad]
    exact Γ.posDef _ (fun h => hy (hinj (by rw [h, Matrix.mulVec_zero]))))
  exact_mod_cast this.ne'

lemma mat_eq_of_mulVec {m n : ℕ} (A B : Matrix (Fin m) (Fin n) ℤ) (h : ∀ y, A *ᵥ y = B *ᵥ y) :
    A = B := by
  ext i j
  have := congrFun (h (Pi.single j 1)) i
  rw [mulVec_single_one_eq, mulVec_single_one_eq] at this
  exact this

/-- Two bases of the same fixed lattice differ by an invertible integral matrix. -/
lemma exists_basis_change {d d' : ℕ} (S : Matrix (Fin c) (Fin c) ℤ)
    (U : Matrix (Fin c) (Fin d) ℤ) (U' : Matrix (Fin c) (Fin d') ℤ)
    (hspan : ∀ x, (S - 1) *ᵥ x = 0 → ∃ y, U *ᵥ y = x) (hfix' : (S - 1) * U' = 0) :
    ∃ V : Matrix (Fin d) (Fin d') ℤ, U * V = U' := by
  choose Y hY using fun j : Fin d' => hspan (U' *ᵥ Pi.single j 1) (by
    rw [Matrix.sub_mulVec, fixed_mulVec S U' hfix', Matrix.one_mulVec, sub_self])
  refine ⟨Matrix.of fun i j => Y j i, mat_eq_of_mulVec _ _ (fun y => ?_)⟩
  have := eq_of_same_polar (fun y => (U * Matrix.of fun i j => Y j i) *ᵥ y) (fun y => U' *ᵥ y)
    (fun x y => by simp only [Matrix.mulVec_add]; abel) (fun j => by
      rw [← Matrix.mulVec_mulVec, mulVec_single_one_eq]
      exact hY j)
  exact congrFun this y

/-- **Transfer of the type-zero congruence between bases.** If `U, U'` are two bases of the
same saturated fixed lattice, the bits `β'` (in the basis `U'`) and `γ` (in the basis `U`) come
from the same functional modulo 2, and `γ` is characteristic, then the congruence for `(U', β')`
implies the congruence for `(U, γ)`. -/
lemma typeZero_transfer {d d' : ℕ} (Γ : GramData c) (S : Matrix (Fin c) (Fin c) ℤ)
    (U : Matrix (Fin c) (Fin d) ℤ) (U' : Matrix (Fin c) (Fin d') ℤ)
    (hfix : (S - 1) * U = 0) (hspan : ∀ x, (S - 1) *ᵥ x = 0 → ∃ y, U *ᵥ y = x)
    (hinj : Function.Injective U.mulVec)
    (hfix' : (S - 1) * U' = 0) (hspan' : ∀ x, (S - 1) *ᵥ x = 0 → ∃ y, U' *ᵥ y = x)
    (hinj' : Function.Injective U'.mulVec)
    (γ : Fin d → ℤ) (β' : Fin d' → ZMod 2) (hchar : CharVec (Uᵀ * Γ.G * U) γ)
    (hbits : ∀ y y', U' *ᵥ y' = U *ᵥ y →
      (((y' ⬝ᵥ fun j => ((β' j).val : ℤ)) : ℤ) : ZMod 2) = ((y ⬝ᵥ γ : ℤ) : ZMod 2))
    (k : ℤ) (hT : ((c : ℚ) - (d' : ℚ)) + 2 * shiftNorm Γ.G U' β' = 8 * k) :
    ∃ k' : ℤ, ((c : ℚ) - (d : ℚ)) + 2 * (qv γ ⬝ᵥ ((qm (Uᵀ * Γ.G * U))⁻¹ *ᵥ qv γ)) = 8 * k' := by
  obtain ⟨V, hV⟩ := exists_basis_change S U U' hspan hfix'
  obtain ⟨V', hV'⟩ := exists_basis_change S U' U hspan' hfix
  have hVV : V * V' = 1 := eq_one_of_mulVec _ (fun y => hinj (by
    rw [Matrix.mulVec_mulVec, ← Matrix.mul_assoc, hV, hV']))
  have hV'V : V' * V = 1 := eq_one_of_mulVec _ (fun y => hinj' (by
    rw [Matrix.mulVec_mulVec, ← Matrix.mul_assoc, hV', hV]))
  have hdd : d' = d := by
    have h := (LinearEquiv.ofBijective (Matrix.mulVecLin V)
      ⟨fun y z hyz => by
        have := congrArg (fun w => V' *ᵥ w) hyz
        simpa only [Matrix.mulVecLin_apply, Matrix.mulVec_mulVec, hV'V, Matrix.one_mulVec]
          using this,
       fun w => ⟨V' *ᵥ w, by
        rw [Matrix.mulVecLin_apply, Matrix.mulVec_mulVec, hVV, Matrix.one_mulVec]⟩⟩).finrank_eq
    rwa [Module.finrank_fin_fun, Module.finrank_fin_fun] at h
  subst hdd
  -- the bits
  let βZ : Fin d' → ℤ := fun j => ((β' j).val : ℤ)
  have hb : ∀ j, ∃ e : ℤ, βZ j = (Vᵀ *ᵥ γ) j + 2 * e := by
    intro j
    have h1 := hbits (V *ᵥ Pi.single j 1) (Pi.single j 1)
      (by rw [Matrix.mulVec_mulVec, hV])
    have e1 : (Pi.single j 1 ⬝ᵥ βZ) = βZ j := by simp [dotProduct, Pi.single_apply]
    have e2 : (V *ᵥ Pi.single j 1) ⬝ᵥ γ = (Vᵀ *ᵥ γ) j := by
      rw [mulVec_single_one_eq]
      simp [Matrix.mulVec, dotProduct, mul_comm]
    rw [e1, e2] at h1
    obtain ⟨e, he⟩ := (ZMod.intCast_eq_intCast_iff_dvd_sub _ _ 2).1 h1.symm
    exact ⟨e, by push_cast at he; linarith⟩
  choose e he using hb
  have hβ : βZ = Vᵀ *ᵥ (γ + (2 : ℤ) • (V'ᵀ *ᵥ e)) := by
    rw [Matrix.mulVec_add, Matrix.mulVec_smul, Matrix.mulVec_mulVec, ← Matrix.transpose_mul,
      hV'V, Matrix.transpose_one, Matrix.one_mulVec]
    funext j
    rw [he j, Pi.add_apply, Pi.smul_apply, smul_eq_mul]
  -- the characteristic solution
  obtain ⟨y, hy, hdiv⟩ := hchar (V'ᵀ *ᵥ e)
  obtain ⟨m, hm⟩ := hdiv
  -- rewrite the shift norm
  have hH' : U'ᵀ * Γ.G * U' = Vᵀ * (Uᵀ * Γ.G * U) * V := by
    rw [← hV, Matrix.transpose_mul]
    simp only [Matrix.mul_assoc]
  have hsn : shiftNorm Γ.G U' β' =
      qv (γ + (2 : ℤ) • (V'ᵀ *ᵥ e)) ⬝ᵥ ((qm (Uᵀ * Γ.G * U))⁻¹ *ᵥ
        qv (γ + (2 : ℤ) • (V'ᵀ *ᵥ e))) := by
    have hq : (fun j => ((β' j).val : ℚ)) = qv βZ := by
      funext j; simp [βZ, qv]
    rw [shiftNorm, hq, hβ, qv_mulVec]
    have hqm : (U'ᵀ * Γ.G * U').map (Int.cast : ℤ → ℚ) = (qm V)ᵀ * qm (Uᵀ * Γ.G * U) * qm V := by
      show qm (U'ᵀ * Γ.G * U') = _
      rw [hH', qm_mul, qm_mul, qm_transpose]
    rw [hqm, ← qm_transpose]
    rw [qm_transpose]
    apply Q_basis_change _ _ (qm V') (by rw [← qm_mul, hVV]; ext i j; simp [qm, Matrix.one_apply])
      (gram_det_unit Γ U hinj)
    rw [← qm_transpose, ← qm_mul, ← qm_mul, ← hH']
    exact gram_det_unit Γ U' hinj'
  rw [hsn, qv_add, qv_smul] at hT
  have hQ := Q_add (qm (Uᵀ * Γ.G * U)) (by rw [← qm_transpose, gram_symm]) (gram_det_unit Γ U hinj)
    (qv γ) (((2 : ℤ) : ℚ) • qv (V'ᵀ *ᵥ e)) (qv y) (by rw [← qv_mulVec, hy, qv_smul])
  rw [hQ] at hT
  refine ⟨k - m, ?_⟩
  have hm' : ((V'ᵀ *ᵥ e) ⬝ᵥ y + γ ⬝ᵥ y : ℤ) = 2 * m := hm
  have hm'' : (qv (V'ᵀ *ᵥ e) ⬝ᵥ qv y + qv γ ⬝ᵥ qv y : ℚ) = 2 * m := by
    rw [← qv_dot, ← qv_dot]; exact_mod_cast hm'
  rw [smul_dotProduct, smul_eq_mul] at hT
  push_cast at hT ⊢
  linarith


/-! ### The mixed quadratic condition -/

lemma dot_intCast_zmod2_congr {n : ℕ} (u u' w : Fin n → ℤ)
    (h : ∀ i, ((u i : ℤ) : ZMod 2) = ((u' i : ℤ) : ZMod 2)) :
    (((u ⬝ᵥ w : ℤ)) : ZMod 2) = (((u' ⬝ᵥ w : ℤ)) : ZMod 2) := by
  simp only [dotProduct, Int.cast_sum, Int.cast_mul, h]

/-- **Mixed quadratic condition** (K11, Lemma "mixed proof"). Let `b` act nontrivially on the
lattice, let `a` be toral with top-bit vector `τ_a`, and let `v` satisfy `G v ≡ τ_a (mod 2)`.
If `U_b y = v + S_b v` then `2 (y · b_b) + (v, v + S_b v) ≡ 0 (mod 8)`. -/
lemma mixed_quad (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (b a : Fin r → ZMod 2) (hb : L.S b ≠ 1) (ha : L.S a = 1)
    (v : Fin c → ℤ)
    (hv : ∀ i, (((Γ.G *ᵥ v) i : ℤ) : ZMod 2) = ((topBit (L.t a i) : ℤ) : ZMod 2))
    (y : Fin (F.d b) → ℤ) (hy : F.U b *ᵥ y = v + L.S b *ᵥ v) :
    (8 : ℤ) ∣ 2 * (y ⬝ᵥ fun j => ((F.b b j).val : ℤ)) +
      v ⬝ᵥ (Γ.G *ᵥ (v + L.S b *ᵥ v)) := by
  set U := F.U b with hU
  set βZ : Fin (F.d b) → ℤ := fun j => ((F.b b j).val : ℤ) with hβZ
  have hSba : L.S (b + a) = L.S b := by rw [L.S_add, ha, Matrix.mul_one]
  have hb0 : b ≠ 0 := by rintro rfl; exact hb L.S_zero
  have hba0 : b + a ≠ 0 := by
    intro h
    apply hb
    rw [← hSba, h, L.S_zero]
  have hSS : L.S b * L.S b = 1 := by rw [← L.S_add, add_self_fun, L.S_zero]
  set ν : Fin (F.d b) → ℤ := Uᵀ *ᵥ (Γ.G *ᵥ v) with hν
  have hνdot : ∀ y', (U *ᵥ y') ⬝ᵥ (Γ.G *ᵥ v) = y' ⬝ᵥ ν := by
    intro y'
    rw [hν, Matrix.dotProduct_mulVec y' Uᵀ, Matrix.vecMul_transpose]
  have hph : ∀ y', phase L (b + a) (U *ᵥ y') =
      2 ^ r * (((y' ⬝ᵥ (βZ + ν) : ℤ)) : ZMod (2 ^ (r + 1))) := by
    intro y'
    rw [phase_cocycle Γ L b a, ha, Matrix.one_mulVec, phase_toral L a ha, hU, phase_U Γ L F b]
    have h1 : (2 ^ r : ZMod (2 ^ (r + 1))) *
        ((((fun i => topBit (L.t a i)) ⬝ᵥ (F.U b *ᵥ y') : ℤ)) : ZMod (2 ^ (r + 1))) =
        2 ^ r * (((y' ⬝ᵥ ν : ℤ)) : ZMod (2 ^ (r + 1))) := by
      apply (half_mul_intCast_eq_iff _ _).2
      rw [← hνdot, dotProduct_comm (F.U b *ᵥ y')]
      exact (dot_intCast_zmod2_congr _ _ _ (fun i => (hv i).symm))
    rw [h1, dotProduct_add, Int.cast_add]
    ring
  have hfixba : (L.S (b + a) - 1) * U = 0 := by rw [hSba]; exact F.U_fixed b
  have hspanba : ∀ x, (L.S (b + a) - 1) *ᵥ x = 0 → ∃ y, U *ᵥ y = x := by
    rw [hSba]; exact F.U_spans b
  have hchar := charVec_of_phase Γ L (b + a) U hfixba hspanba (F.U_indep b) (βZ + ν) hph
  have hbits : ∀ y1 y', F.U (b + a) *ᵥ y' = U *ᵥ y1 →
      (((y' ⬝ᵥ fun j => ((F.b (b + a) j).val : ℤ)) : ℤ) : ZMod 2) =
        ((y1 ⬝ᵥ (βZ + ν) : ℤ) : ZMod 2) := by
    intro y1 y' h
    have h1 := phase_U Γ L F (b + a) y'
    rw [h, hph y1] at h1
    exact ((half_mul_intCast_eq_iff _ _).1 h1).symm
  obtain ⟨k, hk⟩ := hT (b + a) hba0
  have hfix'' : (L.S b - 1) * F.U (b + a) = 0 := by rw [← hSba]; exact F.U_fixed (b + a)
  have hspan'' : ∀ x, (L.S b - 1) *ᵥ x = 0 → ∃ y, F.U (b + a) *ᵥ y = x := by
    rw [← hSba]; exact F.U_spans (b + a)
  obtain ⟨k1, hk1⟩ := typeZero_transfer Γ (L.S b) U (F.U (b + a)) (F.U_fixed b) (F.U_spans b)
    (F.U_indep b) hfix'' hspan'' (F.U_indep (b + a)) (βZ + ν) (F.b (b + a)) hchar hbits k hk
  obtain ⟨k2, hk2⟩ := hT b hb0
  have hsn : shiftNorm Γ.G U (F.b b) = qv βZ ⬝ᵥ ((qm (Uᵀ * Γ.G * U))⁻¹ *ᵥ qv βZ) := by
    rw [shiftNorm]
    congr 1
  have hk2' : ((c : ℚ) - (F.d b : ℚ)) + 2 * (qv βZ ⬝ᵥ ((qm (Uᵀ * Γ.G * U))⁻¹ *ᵥ qv βZ)) =
      8 * k2 := by
    rw [← hsn]; exact hk2
  have hHy := fixed_coords Γ (L.S b) (L.isometry b) hSS U (F.U_fixed b) y v hy
  have hQ := Q_add (qm (Uᵀ * Γ.G * U)) (by rw [← qm_transpose, gram_symm])
    (gram_det_unit Γ U (F.U_indep b)) (qv βZ) (qv ν) ((1 / 2 : ℚ) • qv y) (by
      rw [Matrix.mulVec_smul, ← qv_mulVec, hHy, qv_smul, smul_smul,
        show (1 / 2 : ℚ) * ((2 : ℤ) : ℚ) = 1 by norm_num, one_smul])
  rw [qv_add, hQ] at hk1
  have hνy : y ⬝ᵥ ν = v ⬝ᵥ (Γ.G *ᵥ (v + L.S b *ᵥ v)) := by
    rw [← hνdot, hy, dot_G_comm Γ]
  have key : ((2 * (y ⬝ᵥ βZ) + v ⬝ᵥ (Γ.G *ᵥ (v + L.S b *ᵥ v)) : ℤ) : ℚ) = 8 * (k1 - k2) := by
    rw [← hνy]
    push_cast
    rw [qv_dot, qv_dot, dotProduct_smul, dotProduct_smul, smul_eq_mul, smul_eq_mul] at *
    rw [dotProduct_comm (qv y) (qv βZ), dotProduct_comm (qv y) (qv ν)]
    linarith
  refine ⟨k1 - k2, ?_⟩
  exact_mod_cast key

end K11
end B905.LatticeL


open Matrix

namespace B905.LatticeL
namespace K11

variable {c r : ℕ}

/-- The top bits of the phase of a toral element, reduced mod 2. -/
abbrev tau2 {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (a : Fin r → ZMod 2) :
    Fin c → ZMod 2 := fun i => ((topBit (L.t a i) : ℤ) : ZMod 2)

lemma tau2_add {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (a b : Fin r → ZMod 2)
    (ha : L.S a = 1) (hb : L.S b = 1) : tau2 L (a + b) = tau2 L a + tau2 L b := by
  have ht : ∀ a, L.S a = 1 → ∀ i,
      L.t a i = 2 ^ r * ((topBit (L.t a i) : ℤ) : ZMod (2 ^ (r + 1))) :=
    fun a ha i => two_torsion_eq _ (L.two_mul_t a ha i)
  funext i
  have hab : L.S (a + b) = 1 := by rw [L.S_add, ha, hb, Matrix.one_mul]
  have e2 := congrFun (L.t_add_of_toral a b hb) i
  rw [Pi.add_apply] at e2
  rw [ht (a + b) hab i, ht a ha i, ht b hb i, ← mul_add, ← Int.cast_add] at e2
  have h3 := (half_mul_intCast_eq_iff _ _).1 e2
  show ((topBit (L.t (a + b) i) : ℤ) : ZMod 2) =
    ((topBit (L.t a i) : ℤ) : ZMod 2) + ((topBit (L.t b i) : ℤ) : ZMod 2)
  rw [h3, Int.cast_add]

lemma tau2_zero {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) : tau2 L 0 = 0 := by
  funext i
  show ((topBit (L.t 0 i) : ℤ) : ZMod 2) = 0
  rw [L.t_zero, Pi.zero_apply, topBit, ZMod.val_zero, Nat.zero_div]
  rfl

lemma tau2_inj {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (a b : Fin r → ZMod 2)
    (ha : L.S a = 1) (hb : L.S b = 1) (h : tau2 L a = tau2 L b) : a = b := by
  have hab : L.S (a + b) = 1 := by rw [L.S_add, ha, hb, Matrix.one_mul]
  have h0 : tau2 L (a + b) = 0 := by rw [tau2_add L a b ha hb, h, add_self_fun]
  have ht0 : L.t (a + b) = 0 := by
    funext i
    rw [two_torsion_eq _ (L.two_mul_t (a + b) hab i), Pi.zero_apply]
    have h1 : ((topBit (L.t (a + b) i) : ℤ) : ZMod 2) = ((0 : ℤ) : ZMod 2) := by
      rw [Int.cast_zero]; exact congrFun h0 i
    have h2 := (half_mul_intCast_eq_iff (r := r) _ _).2 h1
    rw [Int.cast_zero, mul_zero] at h2
    exact h2
  have h := L.faithful (a + b) hab ht0
  calc a = a + (b + b) := by rw [add_self_fun, add_zero]
    _ = (a + b) + b := (add_assoc _ _ _).symm
    _ = b := by rw [h, zero_add]

lemma tau2_qlift (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (a : Fin r → ZMod 2) (ha : L.S a = 1) :
    QLift Γ.G.adjugate (tau2 L a) := by
  by_cases ha0 : a = 0
  · refine ⟨0, fun i => ?_, ⟨0, by simp⟩⟩
    subst ha0
    rw [tau2_zero]
    rfl
  · have ht : ∀ i, L.t a i = 2 ^ r * ((topBit (L.t a i) : ℤ) : ZMod (2 ^ (r + 1))) :=
      fun i => two_torsion_eq _ (L.two_mul_t a ha i)
    refine quad_lift Γ.G Γ.det_one (F.U a) (fun x => F.U_spans a x (by
      rw [ha, sub_self, Matrix.zero_mulVec])) (F.U_indep a) (fun i => topBit (L.t a i))
      (F.b a) (fun j => ?_) (hT a ha0)
    have hs := F.b_spec a j
    rw [ha, Fbit_one, ZMod.val_zero, Nat.cast_zero, mul_zero, add_zero] at hs
    have hsum : ∑ i, L.t a i * ((F.U a i j : ℤ) : ZMod (2 ^ (r + 1))) =
        2 ^ r * (((∑ i, topBit (L.t a i) * F.U a i j : ℤ)) : ZMod (2 ^ (r + 1))) := by
      rw [Int.cast_sum, Finset.mul_sum]
      refine Finset.sum_congr rfl (fun i _ => ?_)
      rw [Int.cast_mul]
      conv_lhs => rw [ht i]
      ring
    have h1 := (half_mul_intCast_eq_iff (r := r) (∑ i, topBit (L.t a i) * F.U a i j)
      (((F.b a j).val : ℕ) : ℤ)).1 (by rw [Int.cast_natCast, ← hsum]; exact hs)
    rw [h1, Int.cast_natCast, ZMod.natCast_zmod_val]

/-- Commutation of a toral element with any lift: `τ_a · S_b x ≡ τ_a · x (mod 2)`. -/
lemma tau_comm (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2) (ha : L.S a = 1)
    (b : Fin r → ZMod 2) (x : Fin c → ℤ) :
    ((((fun i => topBit (L.t a i)) ⬝ᵥ (L.S b *ᵥ x) : ℤ)) : ZMod 2) =
      ((((fun i => topBit (L.t a i)) ⬝ᵥ x : ℤ)) : ZMod 2) := by
  have h1 := phase_cocycle Γ L a b x
  have h2 := phase_cocycle Γ L b a x
  rw [ha, Matrix.one_mulVec, add_comm b a, h1] at h2
  have h3 : phase L a (L.S b *ᵥ x) = phase L a x := by
    rw [add_comm (phase L a x)] at h2
    exact add_left_cancel h2
  rw [phase_toral L a ha, phase_toral L a ha] at h3
  exact (half_mul_intCast_eq_iff _ _).1 h3

/-- The `F₂`-space `τ(K)` of top-bit vectors of the toral kernel. -/
def toralSub {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) :
    Submodule (ZMod 2) (Fin c → ZMod 2) where
  carrier := {x | ∃ a, L.S a = 1 ∧ tau2 L a = x}
  add_mem' := by
    rintro _ _ ⟨a, ha, rfl⟩ ⟨b, hb, rfl⟩
    exact ⟨a + b, by rw [L.S_add, ha, hb, Matrix.mul_one], tau2_add L a b ha hb⟩
  zero_mem' := ⟨0, L.S_zero, tau2_zero L⟩
  smul_mem' := by
    rintro k _ ⟨a, ha, rfl⟩
    rcases (show ∀ k : ZMod 2, k = 0 ∨ k = 1 by decide) k with rfl | rfl
    · exact ⟨0, L.S_zero, by rw [tau2_zero, zero_smul]⟩
    · exact ⟨a, ha, by rw [one_smul]⟩

lemma card_toralSub {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) :
    Nat.card (toralSub L) = Nat.card {a // L.S a = 1} := by
  symm
  refine Nat.card_congr (Equiv.ofBijective
    (fun a : {a // L.S a = 1} => (⟨tau2 L a.1, a.1, a.2, rfl⟩ : toralSub L)) ⟨?_, ?_⟩)
  · intro a b hab
    exact Subtype.ext (tau2_inj L a.1 b.1 a.2 b.2 (congrArg Subtype.val hab))
  · rintro ⟨_, a, ha, rfl⟩
    exact ⟨⟨a, ha⟩, rfl⟩


/-- **Maximal toral kernel** (K11, Theorem "maximal"): if `|K|² = 2^c` then the isometry image
satisfies `|B|^8 ≤ 2^c`, i.e. `dim B ≤ c/8`. The proof builds `M = {v : G v mod 2 ∈ τ(K)}`,
shows (from the phase law, the cocycle and the exact congruences of Statement L) that every
half-projector `(1 + S_b)/2` preserves `M`, and applies `card_range_pow_le_of_halfProj`. -/
theorem image_card_pow_le_of_maximal_toral (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (hK : Nat.card {a // L.S a = 1} ^ 2 = 2 ^ c) :
    Nat.card (Set.range L.S) ^ 8 ≤ 2 ^ c := by
  classical
  let : AddCommGroup (ZMod 2) := (ZMod.commRing 2).toAddCommGroup
  set N := Γ.G.adjugate with hNdef
  have hNsymm : Nᵀ = N := by
    have h := Matrix.adjugate_transpose Γ.G
    rw [Γ.symm] at h
    rw [hNdef]
    exact h
  have hNG : N * Γ.G = 1 := by rw [hNdef, Matrix.adjugate_mul, Γ.det_one, one_smul]
  have hGN : Γ.G * N = 1 := by rw [hNdef, Matrix.mul_adjugate, Γ.det_one, one_smul]
  set N2 : Matrix (Fin c) (Fin c) (ZMod 2) := N.map (Int.cast : ℤ → ZMod 2) with hN2def
  have hN2symm : N2ᵀ = N2 := by
    ext i j
    have h := congrFun (congrFun hNsymm i) j
    show ((N j i : ℤ) : ZMod 2) = ((N i j : ℤ) : ZMod 2)
    rw [show N j i = N i j from h]
  set BN : LinearMap.BilinForm (ZMod 2) (Fin c → ZMod 2) := Matrix.toLinearMap₂' (ZMod 2) N2
    with hBNdef
  have hBN : ∀ x y, BN x y = x ⬝ᵥ (N2 *ᵥ y) := fun x y => Matrix.toLinearMap₂'_apply' N2 x y
  set T := toralSub L with hTdef
  have hiso : ∀ x ∈ T, ∀ y ∈ T, BN x y = 0 := by
    rintro _ ⟨a, ha, rfl⟩ _ ⟨b, hb, rfl⟩
    rw [hBN]
    exact bilin_zero_of_qlift N hNsymm _ _ (tau2_qlift Γ L F hT a ha) (tau2_qlift Γ L F hT b hb)
      (by
        rw [← tau2_add L a b ha hb]
        exact tau2_qlift Γ L F hT (a + b) (by rw [L.S_add, ha, hb, Matrix.mul_one]))
  have hrefl : BN.IsRefl := by
    intro x y h
    rw [hBN] at h ⊢
    rw [dotProduct_mulVec_symm N2 hN2symm]
    exact h
  have hG2N2 : Γ.G.map (Int.cast : ℤ → ZMod 2) * N2 = 1 := by
    have := congrArg (Int.castRingHom (ZMod 2)).mapMatrix hGN
    rw [map_mul, map_one] at this
    exact this
  have horth : BN.orthogonal ⊤ = ⊥ := by
    rw [eq_bot_iff]
    intro y hy
    rw [LinearMap.BilinForm.mem_orthogonal_iff] at hy
    have hNy : N2 *ᵥ y = 0 := by
      funext i
      have h : BN (Pi.single i 1) y = 0 := hy (Pi.single i 1) Submodule.mem_top
      rw [hBN] at h
      simpa [dotProduct, Pi.single_apply] using h
    rw [Submodule.mem_bot]
    calc y = (Γ.G.map (Int.cast : ℤ → ZMod 2) * N2) *ᵥ y := by rw [hG2N2, Matrix.one_mulVec]
      _ = 0 := by rw [← Matrix.mulVec_mulVec, hNy, Matrix.mulVec_zero]
  have hfT : 2 * Module.finrank (ZMod 2) T = c := by
    have h1 := Module.natCard_eq_pow_finrank (K := ZMod 2) (V := T)
    rw [Nat.card_zmod, hTdef, card_toralSub] at h1
    rw [h1, ← pow_mul, mul_comm] at hK
    exact Nat.pow_right_injective (le_refl 2) hK
  have hTorth : BN.orthogonal T = T := by
    have h3 := LinearMap.BilinForm.finrank_add_finrank_orthogonal hrefl T
    rw [horth, inf_bot_eq, finrank_bot, Module.finrank_fintype_fun_eq_card,
      Fintype.card_fin] at h3
    have hle : T ≤ BN.orthogonal T := fun x hx =>
      (LinearMap.BilinForm.mem_orthogonal_iff).2 (fun y hy => (hiso y hy x hx : BN y x = 0))
    exact (Submodule.eq_of_le_of_finrank_eq hle (by omega)).symm
  -- the sublattice `M`
  let ρ : (Fin c → ℤ) →+ (Fin c → ZMod 2) :=
    { toFun := fun v i => (((Γ.G *ᵥ v) i : ℤ) : ZMod 2)
      map_zero' := by funext i; simp
      map_add' := fun v w => by funext i; simp [Matrix.mulVec_add] }
  have hρ : ∀ v i, ρ v i = (((Γ.G *ᵥ v) i : ℤ) : ZMod 2) := fun _ _ => rfl
  let M : Submodule ℤ (Fin c → ℤ) := (T.toAddSubgroup.comap ρ).toIntSubmodule
  have hmemM : ∀ v, v ∈ M ↔ ρ v ∈ T := fun v => Iff.rfl
  have hdotN : ∀ v w : Fin c → ℤ, (Γ.G *ᵥ v) ⬝ᵥ (N *ᵥ (Γ.G *ᵥ w)) = v ⬝ᵥ (Γ.G *ᵥ w) := by
    intro v w
    rw [Matrix.mulVec_mulVec, hNG, Matrix.one_mulVec, dotProduct_comm, dot_G_comm Γ w v]
  have hcastBN : ∀ v w, (((v ⬝ᵥ (Γ.G *ᵥ w) : ℤ)) : ZMod 2) = BN (ρ v) (ρ w) := by
    intro v w
    rw [← hdotN, intCast_bilin, hBN]
    rfl
  have hM2 : ∀ v ∈ M, ∀ w ∈ M, (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w) := by
    intro v hv w hw
    apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1
    rw [hcastBN]
    exact hiso _ hv _ hw
  have hM4 : ∀ v ∈ M, (4 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ v) := by
    intro v hv
    obtain ⟨a, ha, hav⟩ := (hmemM v).1 hv
    obtain ⟨w0, hw0, h4⟩ := tau2_qlift Γ L F hT a ha
    have hm := quad_mod_four N hNsymm (Γ.G *ᵥ v) w0
      (fun i => ((hw0 i).trans (congrFun hav i)).symm)
    rw [hdotN] at hm
    have h4' : (4 : ℤ) ∣ w0 ⬝ᵥ (N *ᵥ w0) := h4
    omega
  have hρsurj : Function.Surjective ρ := by
    intro w
    refine ⟨N *ᵥ (fun i => ((w i).val : ℤ)), ?_⟩
    funext i
    rw [hρ, Matrix.mulVec_mulVec, hGN, Matrix.one_mulVec]
    simp
  let ψ : (Fin c → ℤ) →+ ((Fin c → ZMod 2) ⧸ T.toAddSubgroup) :=
    (QuotientAddGroup.mk' T.toAddSubgroup).comp ρ
  have hψ : Function.Surjective ψ := (QuotientAddGroup.mk'_surjective _).comp hρsurj
  have hker : ψ.ker = T.toAddSubgroup.comap ρ := by
    ext v
    simp [ψ, AddMonoidHom.mem_ker, QuotientAddGroup.eq_zero_iff]
  have hidx : Nat.card ((Fin c → ℤ) ⧸ M) ^ 2 = 2 ^ c := by
    have e1 : Nat.card ((Fin c → ℤ) ⧸ M) =
        Nat.card ((Fin c → ZMod 2) ⧸ T.toAddSubgroup) := by
      have := Nat.card_congr (QuotientAddGroup.quotientKerEquivOfSurjective ψ hψ).toEquiv
      rw [hker] at this
      exact this
    have e2 := AddSubgroup.card_eq_card_quotient_mul_card_addSubgroup T.toAddSubgroup
    have e3 : Nat.card T.toAddSubgroup = Nat.card {a // L.S a = 1} := card_toralSub L
    have e4 : Nat.card (Fin c → ZMod 2) = 2 ^ c := by
      rw [Nat.card_eq_fintype_card, Fintype.card_fun, ZMod.card, Fintype.card_fin]
    rw [e3, e4, ← hK, sq] at e2
    have hpos : 0 < Nat.card {a // L.S a = 1} := by
      rcases Nat.eq_zero_or_pos (Nat.card {a // L.S a = 1}) with h | h
      · rw [h] at hK; exact absurd hK.symm (by positivity)
      · exact h
    have e5 := Nat.eq_of_mul_eq_mul_right hpos e2
    rw [e1, ← e5]
    exact hK
  have hM5 : ∀ w, (∀ v ∈ M, (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w)) → w ∈ M := by
    intro w hw
    rw [hmemM, ← hTorth]
    refine (LinearMap.BilinForm.mem_orthogonal_iff).2 (fun t ht => ?_)
    obtain ⟨a, ha, rfl⟩ := ht
    have hρv : ρ (N *ᵥ (fun i => topBit (L.t a i))) = tau2 L a := by
      funext i
      rw [hρ, Matrix.mulVec_mulVec, hGN, Matrix.one_mulVec]
    have hv : N *ᵥ (fun i => topBit (L.t a i)) ∈ M := (hmemM _).2 ⟨a, ha, hρv.symm⟩
    show BN (tau2 L a) (ρ w) = 0
    rw [← hρv, ← hcastBN]
    exact (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).2 (hw _ hv)
  have hτ : ∀ (a : Fin r → ZMod 2) (u : Fin c → ℤ), tau2 L a = ρ u →
      ∀ i, (((Γ.G *ᵥ u) i : ℤ) : ZMod 2) = ((topBit (L.t a i) : ℤ) : ZMod 2) :=
    fun a u h i => (congrFun h i).symm
  have hproj : ∀ b, ∀ v ∈ M, ∃ w ∈ M, v + L.S b *ᵥ v = (2 : ℤ) • w := by
    intro b v' hv'
    by_cases hb : L.S b = 1
    · exact ⟨v', hv', by rw [hb, Matrix.one_mulVec, two_smul]⟩
    obtain ⟨a', ha', hav'⟩ := (hmemM v').1 hv'
    have hSS : L.S b * L.S b = 1 := by rw [← L.S_add, add_self_fun, L.S_zero]
    have hz : ∀ i, (2 : ℤ) ∣ (Γ.G *ᵥ (L.S b *ᵥ v' - v')) i := by
      intro i
      apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1
      have h1 := tau_comm Γ L a' ha' b (Pi.single i 1)
      have hτ' : ∀ j, ((topBit (L.t a' j) : ℤ) : ZMod 2) = (((Γ.G *ᵥ v') j : ℤ) : ZMod 2) :=
        fun j => congrFun hav' j
      rw [dot_intCast_zmod2_congr _ _ _ hτ', dot_intCast_zmod2_congr _ _ _ hτ'] at h1
      have e1 : (Γ.G *ᵥ v') ⬝ᵥ (L.S b *ᵥ Pi.single i 1) = (Γ.G *ᵥ (L.S b *ᵥ v')) i := by
        rw [dotProduct_comm, dot_G_comm Γ, dot_GS_comm Γ (L.S b) (L.isometry b) hSS]
        simp [dotProduct, Pi.single_apply]
      have e2 : (Γ.G *ᵥ v') ⬝ᵥ Pi.single i 1 = (Γ.G *ᵥ v') i := by
        simp [dotProduct, Pi.single_apply]
      rw [Matrix.mulVec_sub, Pi.sub_apply, Int.cast_sub, ← e1, ← e2, h1, sub_self]
    choose q hq using hz
    have hz2 : L.S b *ᵥ v' - v' = (2 : ℤ) • (N *ᵥ q) := by
      have h1 : Γ.G *ᵥ (L.S b *ᵥ v' - v') = (2 : ℤ) • q := by
        funext i; rw [hq i, Pi.smul_apply, smul_eq_mul]
      calc L.S b *ᵥ v' - v' = (N * Γ.G) *ᵥ (L.S b *ᵥ v' - v') := by
            rw [hNG, Matrix.one_mulVec]
        _ = (2 : ℤ) • (N *ᵥ q) := by rw [← Matrix.mulVec_mulVec, h1, Matrix.mulVec_smul]
    have hw_eq : v' + L.S b *ᵥ v' = (2 : ℤ) • (v' + N *ᵥ q) := by
      have h1 : L.S b *ᵥ v' = v' + (2 : ℤ) • (N *ᵥ q) := by rw [← hz2]; abel
      rw [h1, smul_add, two_smul]
      abel
    refine ⟨v' + N *ᵥ q, hM5 _ (fun v hv => ?_), hw_eq⟩
    obtain ⟨a, ha, hav⟩ := (hmemM v).1 hv
    obtain ⟨y, hy⟩ := exists_fixed_coords (L.S b) hSS (F.U b) (F.U_spans b) v
    obtain ⟨y', hy'⟩ := exists_fixed_coords (L.S b) hSS (F.U b) (F.U_spans b) v'
    have q1 := mixed_quad Γ L F hT b a hb ha v (hτ a v hav) y hy
    have q2 := mixed_quad Γ L F hT b a' hb ha' v' (hτ a' v' hav') y' hy'
    have hsum : tau2 L (a + a') = ρ (v + v') := by
      rw [tau2_add L a a' ha ha', hav, hav', map_add]
    have q3 := mixed_quad Γ L F hT b (a + a') hb (by rw [L.S_add, ha, ha', Matrix.mul_one])
      (v + v') (hτ _ _ hsum) (y + y') (by rw [Matrix.mulVec_add, hy, hy', Matrix.mulVec_add]; abel)
    have hcross : (v + v') ⬝ᵥ (Γ.G *ᵥ (v + v' + L.S b *ᵥ (v + v'))) =
        v ⬝ᵥ (Γ.G *ᵥ (v + L.S b *ᵥ v)) + v' ⬝ᵥ (Γ.G *ᵥ (v' + L.S b *ᵥ v')) +
          2 * (v ⬝ᵥ (Γ.G *ᵥ (v' + L.S b *ᵥ v'))) := by
      have s1 := dot_G_comm Γ v v'
      have s2 := dot_GS_comm Γ (L.S b) (L.isometry b) hSS v v'
      simp only [Matrix.mulVec_add, dotProduct_add, add_dotProduct]
      linarith
    have hvw : v ⬝ᵥ (Γ.G *ᵥ (v' + L.S b *ᵥ v')) = 2 * (v ⬝ᵥ (Γ.G *ᵥ (v' + N *ᵥ q))) := by
      rw [hw_eq, Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul]
    rw [hcross, hvw, add_dotProduct] at q3
    omega
  exact card_range_pow_le_of_halfProj L.S Γ L.isometry L.S_zero L.S_add M hM2 hM4 hidx hproj

end K11
end B905.LatticeL

namespace B905.LatticeL

open K11

variable {c r : ℕ}

/-- **Statement L when the toral kernel is maximal** (K11, Theorem "maximal"): if `|K|² = 2^c`
(i.e. `dim K = c/2`), then `8 r ≤ 5 c`. -/
theorem lattice_core_L_of_maximal_toral (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (hK : Nat.card {a // L.S a = 1} ^ 2 = 2 ^ c) : 8 * r ≤ 5 * c := by
  have hB := image_card_pow_le_of_maximal_toral Γ L F hT hK
  have hr := card_eq_kernel_mul_image L
  have key : 2 ^ (8 * r) ≤ 2 ^ (5 * c) := by
    calc 2 ^ (8 * r) = (2 ^ r) ^ 8 := by rw [← pow_mul, mul_comm]
      _ = ((Nat.card {a // L.S a = 1}) ^ 2) ^ 4 * Nat.card (Set.range L.S) ^ 8 := by
          rw [hr, mul_pow, ← pow_mul]
      _ ≤ (2 ^ c) ^ 4 * 2 ^ c := by rw [hK]; exact Nat.mul_le_mul_left _ hB
      _ = 2 ^ (5 * c) := by rw [← pow_mul, ← pow_add]; congr 1; ring
  exact (Nat.pow_le_pow_iff_right (by norm_num)).1 key

/-- The toral kernel `K = {a | S a = 1}` has `2^k` elements for some `k ≤ r`. -/
theorem exists_card_toral_eq_two_pow {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) :
    ∃ k ≤ r, Nat.card {a // L.S a = 1} = 2 ^ k := by
  let : AddCommGroup (ZMod 2) := (ZMod.commRing 2).toAddCommGroup
  let H : AddSubgroup (Fin r → ZMod 2) :=
    { carrier := {a | L.S a = 1}
      add_mem' := fun {a b} ha hb => by
        simp only [Set.mem_setOf_eq] at ha hb ⊢
        rw [L.S_add, ha, hb, Matrix.mul_one]
      zero_mem' := L.S_zero
      neg_mem' := fun {a} ha => by
        have : -a = a := by
          funext i
          have key : ∀ x : ZMod 2, -x = x := by decide
          exact key (a i)
        simp only [Set.mem_setOf_eq] at ha ⊢
        rw [this]; exact ha }
  have h := AddSubgroup.card_addSubgroup_dvd_card H
  have hcard : Nat.card (Fin r → ZMod 2) = 2 ^ r := by
    rw [Nat.card_eq_fintype_card, Fintype.card_fun, ZMod.card, Fintype.card_fin]
  rw [hcard] at h
  exact (Nat.dvd_prime_pow Nat.prime_two).1 h

/-- **Statement L for glue index at most two** (K11, Theorem "small glue" together with the
maximal case): if `[ℤ^c : L'] ≤ 2` then `8 r ≤ 5 c`. -/
theorem lattice_core_L_of_index_le_two (h8 : 8 ∣ c) (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (hidx : Nat.card ((Fin c → ℤ) ⧸ charSum L.S) ≤ 2) : 8 * r ≤ 5 * c := by
  obtain ⟨k, -, hk⟩ := exists_card_toral_eq_two_pow L
  by_cases hδ : k < c / 2
  · exact lattice_core_L_of_index_le_two_of_defect h8 Γ L F hT hidx hk hδ
  · have hK := toral_kernel_card_sq_le Γ L F hT
    rw [hk, ← pow_mul] at hK
    have h2 := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 hK
    have hc : k * 2 = c := by omega
    apply lattice_core_L_of_maximal_toral Γ L F hT
    rw [hk, ← pow_mul, hc]

/-- **Statement L for cyclic character glue** (K11, Lemma "cyclic glue"): if `ℤ^c / L'` is
cyclic, then `8 r ≤ 5 c`. -/
theorem lattice_core_L_of_cyclic_glue (h8 : 8 ∣ c) (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (hcyc : IsAddCyclic ((Fin c → ℤ) ⧸ charSum L.S)) : 8 * r ≤ 5 * c :=
  lattice_core_L_of_index_le_two h8 Γ L F hT
    (cyclic_glue_index_le_two L.S L.S_zero L.S_add hcyc)

/-- **Statement L for isometry images of rank at most `c/8 + 1`** (K11, Corollary "defect"):
if `|B| ≤ 2^(c/8 + 1)` then `8 r ≤ 5 c`. Equivalently, a counterexample needs `dim K ≤ c/2 - 1`
and `dim B ≥ c/8 + 2`. -/
theorem lattice_core_L_of_image_le (h8 : 8 ∣ c) (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (hB : Nat.card (Set.range L.S) ≤ 2 ^ (c / 8 + 1)) : 8 * r ≤ 5 * c := by
  obtain ⟨k, -, hk⟩ := exists_card_toral_eq_two_pow L
  have hK := toral_kernel_card_sq_le Γ L F hT
  rw [hk, ← pow_mul] at hK
  have h2 := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 hK
  by_cases hmax : k * 2 = c
  · apply lattice_core_L_of_maximal_toral Γ L F hT
    rw [hk, ← pow_mul, hmax]
  · have hr := card_eq_kernel_mul_image L
    rw [hk] at hr
    have key : 2 ^ r ≤ 2 ^ (k + (c / 8 + 1)) := by
      rw [hr, pow_add]
      exact Nat.mul_le_mul_left _ hB
    have := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 key
    omega

end B905.LatticeL


/-! ## Round 3: Statement L under integral half-projectors, with a toral defect

This section proves K11's Proposition "stable" (without Gauss sums):
if every half-projector `(1 + S_b)/2` preserves `M = {v : G v mod 2 ∈ τ(K)}`, then
`8 r ≤ 5 c - 4 δ`, where `δ = c/2 - dim K` (`lattice_core_L_of_halfProj_defect`). In
particular `8 r ≤ 5 c` (`lattice_core_L_of_halfProj`), without assuming that `K` is maximal.

The ingredients are: the character decomposition of the rescaled lattice `N = M(1/2)`,
`∏ det N_χ = det N = 2^(2δ)`; `det N_χ ≠ 2` (`false_of_det_two`, since the dual of `N` is
`2`-elementary with integral norms); rank `N_χ ≥ 4` when `N_χ` is not unimodular
(`four_le_of_dual_pair`: `A = 2 H⁻¹` is even with `det H · det A = 2^d`, so for `d ≤ 3` it would
have determinant `1` or `2`); and rank `≥ 8` for unimodular summands
(`even_unimodular_rank_ge_eight`). No Gauss sums are needed. -/

open Matrix

namespace B905.LatticeL
namespace K11

/-- The index of `H ℤ^d` in `ℤ^d` is `|det H|`. -/
lemma card_quot_range_mulVec {d : ℕ} (H : Matrix (Fin d) (Fin d) ℤ) (hH : H.det ≠ 0) :
    Nat.card ((Fin d → ℤ) ⧸ LinearMap.range H.mulVecLin) = H.det.natAbs := by
  have hinj : Function.Injective H.mulVecLin := by
    intro x y hxy
    by_contra hne
    apply hH
    apply Matrix.exists_mulVec_eq_zero_iff.1
    refine ⟨x - y, sub_ne_zero.2 hne, ?_⟩
    rw [Matrix.mulVec_sub, sub_eq_zero]
    exact hxy
  let e : (Fin d → ℤ) ≃ₗ[ℤ] LinearMap.range H.mulVecLin := LinearEquiv.ofInjective _ hinj
  rw [← Submodule.natAbs_det_equiv (LinearMap.range H.mulVecLin) e]
  have h : (LinearMap.range H.mulVecLin).subtype ∘ₗ
      (e : (Fin d → ℤ) →+ LinearMap.range H.mulVecLin).toIntLinearMap = Matrix.toLin' H := by
    apply LinearMap.ext
    intro x
    rfl
  rw [h, LinearMap.det_toLin']

/-- An integral symmetric matrix of determinant `2` cannot have an adjugate whose quadratic form
takes only even values. (Lattice form: an integral lattice of determinant `2` has a dual vector of
non-integral norm.) -/
lemma false_of_det_two {d : ℕ} (H : Matrix (Fin d) (Fin d) ℤ) (hsymm : Hᵀ = H)
    (hdet : H.det = 2) (hQ : ∀ x : Fin d → ℤ, (2 : ℤ) ∣ x ⬝ᵥ (H.adjugate *ᵥ x)) : False := by
  set A := H.adjugate with hAdef
  have hAH : A * H = (2 : ℤ) • (1 : Matrix (Fin d) (Fin d) ℤ) := by
    rw [hAdef, Matrix.adjugate_mul, hdet]
  have hAsymm : Aᵀ = A := by
    rw [hAdef, Matrix.adjugate_transpose, hsymm]
  set R := LinearMap.range H.mulVecLin with hR
  have hmem : ∀ x ∈ R, ∀ i, (2 : ℤ) ∣ (A *ᵥ x) i := by
    rintro x ⟨y, rfl⟩ i
    rw [Matrix.mulVecLin_apply, Matrix.mulVec_mulVec, hAH, Matrix.smul_mulVec, Matrix.one_mulVec]
    exact ⟨y i, by simp⟩
  have hcard : Nat.card ((Fin d → ℤ) ⧸ R) = 2 := by
    rw [hR, card_quot_range_mulVec H (by rw [hdet]; norm_num), hdet]
    rfl
  have htri : ∀ u v : (Fin d → ℤ) ⧸ R, u = 0 ∨ v = 0 ∨ u = v := by
    intro u v
    obtain ⟨y, -, hy⟩ := (Nat.card_eq_two_iff' (0 : (Fin d → ℤ) ⧸ R)).1 hcard
    by_cases hu : u = 0
    · exact Or.inl hu
    by_cases hv : v = 0
    · exact Or.inr (Or.inl hv)
    exact Or.inr (Or.inr ((hy u hu).trans (hy v hv).symm))
  have hdiag : ∀ j, (2 : ℤ) ∣ A j j := by
    intro j
    have h := hQ (Pi.single j 1)
    simpa [dotProduct, Matrix.mulVec, Pi.single_apply] using h
  have hcol : ∀ i j, (A *ᵥ Pi.single j 1) i = A i j := by
    intro i j
    simp [Matrix.mulVec, dotProduct, Pi.single_apply]
  have hAeven : ∀ i j, (2 : ℤ) ∣ A i j := by
    intro i j
    rcases htri (Submodule.Quotient.mk (Pi.single j 1)) (Submodule.Quotient.mk (Pi.single i 1))
      with h | h | h
    · have := hmem _ ((Submodule.Quotient.mk_eq_zero R).1 h) i
      rwa [hcol] at this
    · have := hmem _ ((Submodule.Quotient.mk_eq_zero R).1 h) j
      rw [hcol] at this
      have hs : A i j = A j i := by
        have := congrFun (congrFun hAsymm j) i
        rw [Matrix.transpose_apply] at this
        exact this
      rwa [hs]
    · have h2 : Pi.single j 1 - Pi.single i 1 ∈ R :=
        (Submodule.Quotient.eq R).1 h
      have := hmem _ h2 i
      rw [Matrix.mulVec_sub, Pi.sub_apply, hcol, hcol] at this
      have h3 := hdiag i
      have : (2 : ℤ) ∣ A i j - A i i + A i i := dvd_add this h3
      simpa using this
  choose B hB using hAeven
  have hAB : A = (2 : ℤ) • Matrix.of B := by
    ext i j
    simp [hB i j]
  have hd : d ≠ 0 := by
    rintro rfl
    rw [Matrix.det_fin_zero] at hdet
    norm_num at hdet
  have h1 : A.det = 2 ^ (d - 1) := by
    rw [hAdef, Matrix.det_adjugate, hdet, Fintype.card_fin]
  rw [hAB, Matrix.det_smul, Fintype.card_fin] at h1
  have h2 : (2 : ℤ) ^ d ∣ 2 ^ (d - 1) := ⟨_, h1.symm⟩
  have h3 := (Nat.pow_dvd_pow_iff_le_right (by norm_num : 1 < 2)).1
    (by exact_mod_cast h2 : (2 : ℕ) ^ d ∣ 2 ^ (d - 1))
  omega

end K11
end B905.LatticeL

open Matrix

namespace B905.LatticeL
namespace K11

section Gen
variable {c r : ℕ} (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ)

lemma cGram_symm_gen (G : Matrix (Fin c) (Fin c) ℤ) (hsymm : Gᵀ = G) (l : Fin r → ZMod 2) :
    (cGram S G l)ᵀ = cGram S G l := by
  rw [cGram_eq, Matrix.transpose_mul, Matrix.transpose_mul, transpose_transpose, hsymm,
    Matrix.mul_assoc]

lemma cGram_posDef_gen (G : Matrix (Fin c) (Fin c) ℤ)
    (hpos : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (l : Fin r → ZMod 2)
    (y : Fin (cdim S l) → ℤ) (hy : y ≠ 0) : 0 < y ⬝ᵥ (cGram S G l *ᵥ y) := by
  rw [cGram_quad]
  apply hpos
  intro h
  apply hy
  apply cvec_indep S l
  rw [← cP_mulVec]; exact h

lemma cGram_det_pos_gen (G : Matrix (Fin c) (Fin c) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (l : Fin r → ZMod 2) :
    0 < (cGram S G l).det :=
  int_posDef_det_pos _ (cGram_symm_gen S G hsymm l) (cGram_posDef_gen S G hpos l)

lemma cM_injective_gen (G : Matrix (Fin c) (Fin c) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x))
    (hiso : ∀ a, (S a)ᵀ * G * S a = G) (g : cIdx S → ℤ)
    (hg : cM S *ᵥ g = 0) : g = 0 := by
  have hdet : ((cM S)ᵀ * G * cM S).det ≠ 0 := by
    rw [det_cM_gram S G hiso]
    exact (Finset.prod_pos (fun l _ => cGram_det_pos_gen S G hsymm hpos l)).ne'
  by_contra hne
  apply hdet
  apply Matrix.exists_mulVec_eq_zero_iff.1
  refine ⟨g, hne, ?_⟩
  rw [← Matrix.mulVec_mulVec, hg, Matrix.mulVec_zero]

lemma card_cIdx_gen (G : Matrix (Fin c) (Fin c) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x))
    (hiso : ∀ a, (S a)ᵀ * G * S a = G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) : Fintype.card (cIdx S) = c := by
  have hinj : Function.Injective (cM S).mulVecLin := by
    intro g h hgh
    have := cM_injective_gen S G hsymm hpos hiso (g - h)
    rw [Matrix.mulVec_sub] at this
    exact sub_eq_zero.1 (this (sub_eq_zero.2 hgh))
  apply le_antisymm
  · have := LinearMap.finrank_le_finrank_of_injective hinj
    simpa [Module.finrank_fintype_fun_eq_card] using this
  · let E := LinearEquiv.ofInjective _ hinj
    let f : (Fin c → ℤ) →ₗ[ℤ] LinearMap.range (cM S).mulVecLin :=
      LinearMap.codRestrict _ ((2 ^ r : ℤ) • LinearMap.id) (fun x => by
        rw [← charSum_eq_range S]
        exact two_pow_mem_charSum S hS0 hadd x)
    have hf : Function.Injective (E.symm.toLinearMap ∘ₗ f) := by
      intro x y hxy
      have h1 := E.symm.injective hxy
      have h2 := congrArg Subtype.val h1
      simp only [f, LinearMap.codRestrict_apply, LinearMap.smul_apply, LinearMap.id_apply] at h2
      exact smul_right_injective _ (by positivity : (2 ^ r : ℤ) ≠ 0) h2
    have := LinearMap.finrank_le_finrank_of_injective hf
    simpa [Module.finrank_fintype_fun_eq_card] using this

/-- Generalization of `prod_det_cGram` to a non-unimodular Gram matrix:
`∏_l det(Gram L_l) = [ℤ^c : L']² · det G`. -/
lemma prod_det_cGram_gen (G : Matrix (Fin c) (Fin c) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x))
    (hiso : ∀ a, (S a)ᵀ * G * S a = G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) :
    ∏ l, (cGram S G l).det = ((Nat.card ((Fin c → ℤ) ⧸ charSum S) : ℕ) : ℤ) ^ 2 * G.det := by
  classical
  have hcard := card_cIdx_gen S G hsymm hpos hiso hS0 hadd
  let e : cIdx S ≃ Fin c := Fintype.equivFinOfCardEq hcard
  have hli : LinearIndependent ℤ (fun p : cIdx S => cvec S p.1 p.2) := by
    rw [Fintype.linearIndependent_iff]
    intro g hg p
    have := cM_injective_gen S G hsymm hpos hiso g (by rw [cM_mulVec]; exact hg)
    rw [this]; rfl
  have hspan : Submodule.span ℤ (Set.range (fun p : cIdx S => cvec S p.1 p.2)) = charSum S := by
    rw [charSum_eq_range S, Matrix.range_mulVecLin]
    rfl
  let bN : Module.Basis (cIdx S) ℤ (charSum S) :=
    (Module.Basis.span hli).map (LinearEquiv.ofEq _ _ hspan)
  have hbN : ∀ p, (bN p : Fin c → ℤ) = cvec S p.1 p.2 := by
    intro p
    simp [bN, Module.Basis.span_apply]
  let bE : Module.Basis (cIdx S) ℤ (Fin c → ℤ) := (Pi.basisFun ℤ (Fin c)).reindex e.symm
  have hidx := Submodule.natAbs_det_basis_change bE (charSum S) bN
  set Qm : Matrix (cIdx S) (cIdx S) ℤ := (cM S).submatrix e id with hQm
  have hQ : bE.det ((↑) ∘ bN) = Qm.det := by
    rw [Module.Basis.det_apply]
    congr 1
    ext p q
    simp [Module.Basis.toMatrix_apply, bE, hbN, hQm, cM]
  rw [← hidx, hQ, Int.natCast_natAbs, sq_abs, ← det_cM_gram S G hiso]
  have hG : (cM S)ᵀ * G * cM S = Qmᵀ * G.submatrix e e * Qm := by
    rw [hQm, Matrix.transpose_submatrix, Matrix.submatrix_mul_equiv,
      Matrix.submatrix_mul_equiv, Matrix.submatrix_id_id]
  rw [hG, Matrix.det_mul, Matrix.det_mul, Matrix.det_transpose, Matrix.det_submatrix_equiv_self]
  ring

end Gen

end K11
end B905.LatticeL

open Matrix

namespace B905.LatticeL
namespace K11

section Defect
variable {c r : ℕ} (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ)

lemma cGram_mulVec_apply (G : Matrix (Fin c) (Fin c) ℤ) (l : Fin r → ZMod 2)
    (w : Fin (cdim S l) → ℤ) (j : Fin (cdim S l)) :
    (cGram S G l *ᵥ w) j = cvec S l j ⬝ᵥ (G *ᵥ (cP S l *ᵥ w)) := by
  rw [cGram_eq, ← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec]
  simp only [Matrix.mulVec, dotProduct, transpose_apply, cP, of_apply]

lemma cP_mem (l : Fin r → ZMod 2) (w : Fin (cdim S l) → ℤ) : cP S l *ᵥ w ∈ charLattice S l := by
  rw [cP_mulVec]
  exact Submodule.sum_mem _ (fun j _ => Submodule.smul_mem _ _ (cvec_mem S l j))

/-- If the character lattices span, then `G (P_l w)` is divisible by `m` as soon as the
coordinates of `H_l w` are. -/
lemma G_cP_dvd (G : Matrix (Fin c) (Fin c) ℤ) (hiso : ∀ a, (S a)ᵀ * G * S a = G)
    (htop : charSum S = ⊤) (m : ℤ) (l : Fin r → ZMod 2) (w : Fin (cdim S l) → ℤ)
    (hw : ∀ j, m ∣ (cGram S G l *ᵥ w) j) (i : Fin c) : m ∣ (G *ᵥ (cP S l *ᵥ w)) i := by
  have hmem : (Pi.single i 1 : Fin c → ℤ) ∈ charSum S := by rw [htop]; trivial
  rw [charSum_eq_range S] at hmem
  obtain ⟨g, hg⟩ := hmem
  rw [Matrix.mulVecLin_apply] at hg
  have he : (G *ᵥ (cP S l *ᵥ w)) i = (Pi.single i 1 : Fin c → ℤ) ⬝ᵥ (G *ᵥ (cP S l *ᵥ w)) := by
    simp [dotProduct, Pi.single_apply]
  rw [he, ← hg, cM_mulVec, sum_dotProduct]
  apply Finset.dvd_sum
  rintro ⟨l', j⟩ _
  rw [smul_dotProduct, smul_eq_mul]
  apply Dvd.dvd.mul_left
  by_cases hl : l' = l
  · subst hl
    rw [← cGram_mulVec_apply]
    exact hw j
  · rw [charLattice_orth S G hiso hl (cvec_mem S l' j) (cP_mem S l w)]
    exact dvd_zero _

end Defect

end K11
end B905.LatticeL

open Matrix

namespace B905.LatticeL
namespace K11

/-- Cancel an invertible (nonzero determinant) integer matrix on the left. -/
lemma int_mat_cancel_left {d : ℕ} (H X Y : Matrix (Fin d) (Fin d) ℤ) (hH : H.det ≠ 0)
    (h : H * X = H * Y) : X = Y := by
  have h2 : H.adjugate * (H * X) = H.adjugate * (H * Y) := by rw [h]
  rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, Matrix.adjugate_mul, Matrix.smul_mul,
    Matrix.smul_mul, Matrix.one_mul, Matrix.one_mul] at h2
  exact smul_right_injective _ hH h2

/-- Cancel an invertible (nonzero determinant) integer matrix on the right. -/
lemma int_mat_cancel_right {d : ℕ} (H X Y : Matrix (Fin d) (Fin d) ℤ) (hH : H.det ≠ 0)
    (h : X * H = Y * H) : X = Y := by
  have h2 : X * H * H.adjugate = Y * H * H.adjugate := by rw [h]
  rw [Matrix.mul_assoc, Matrix.mul_assoc, Matrix.mul_adjugate, Matrix.mul_smul,
    Matrix.mul_smul, Matrix.mul_one, Matrix.mul_one] at h2
  exact smul_right_injective _ hH h2

/-- **Rank at least four.** Let `H` be even, symmetric, positive definite of size `d > 0` with
`det H ≥ 4`, and suppose `A = 2 H⁻¹` is integral with even diagonal (i.e. the dual lattice is
`2`-elementary and has integral norms). Then `d ≥ 4`. The proof: `det H · det A = 2^d`, so for
`d ≤ 3` the even positive definite matrix `A` has determinant `1` (impossible below rank `8`) or
`2` (impossible since `adj A = H` is even). -/
lemma four_le_of_dual_pair {d : ℕ} (H : Matrix (Fin d) (Fin d) ℤ) (hsymm : Hᵀ = H)
    (hpos : ∀ x : Fin d → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (H *ᵥ x)) (heven : ∀ i, 2 ∣ H i i)
    (hd : 0 < d) (hD : 4 ≤ H.det) (A : Matrix (Fin d) (Fin d) ℤ)
    (hHA : H * A = (2 : ℤ) • (1 : Matrix (Fin d) (Fin d) ℤ)) (hAdiag : ∀ j, 2 ∣ A j j) :
    4 ≤ d := by
  have hH0 : H.det ≠ 0 := by omega
  have hAH : A * H = (2 : ℤ) • (1 : Matrix (Fin d) (Fin d) ℤ) := by
    apply int_mat_cancel_left H _ _ hH0
    rw [← Matrix.mul_assoc, hHA, Matrix.smul_mul, Matrix.mul_smul, Matrix.one_mul,
      Matrix.mul_one]
  have hAsymm : Aᵀ = A := by
    apply int_mat_cancel_right H _ _ hH0
    have h1 : (H * A)ᵀ = ((2 : ℤ) • (1 : Matrix (Fin d) (Fin d) ℤ))ᵀ := by rw [hHA]
    rw [Matrix.transpose_mul, hsymm, Matrix.transpose_smul, Matrix.transpose_one] at h1
    rw [h1, hAH]
  have hApos : ∀ x : Fin d → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (A *ᵥ x) := by
    intro x hx
    have hy : A *ᵥ x ≠ 0 := by
      intro h0
      apply hx
      have : H *ᵥ (A *ᵥ x) = (2 : ℤ) • x := by
        rw [Matrix.mulVec_mulVec, hHA, Matrix.smul_mulVec, Matrix.one_mulVec]
      rw [h0, Matrix.mulVec_zero] at this
      funext i
      have := congrFun this i
      simp at this
      rw [Pi.zero_apply]
      linarith
    have h1 := hpos _ hy
    have h2 : H *ᵥ (A *ᵥ x) = (2 : ℤ) • x := by
      rw [Matrix.mulVec_mulVec, hHA, Matrix.smul_mulVec, Matrix.one_mulVec]
    rw [h2, dotProduct_smul, smul_eq_mul, dotProduct_comm] at h1
    omega
  have hdetA : 0 < A.det := int_posDef_det_pos A hAsymm hApos
  have hprod : H.det * A.det = 2 ^ d := by
    rw [← Matrix.det_mul, hHA, Matrix.det_smul, Matrix.det_one, mul_one, Fintype.card_fin]
  by_contra hlt
  have hA2 : A.det ≤ 2 := by
    have h8 : (2 : ℤ) ^ d ≤ 8 := by
      have : d ≤ 3 := by omega
      calc (2 : ℤ) ^ d ≤ 2 ^ 3 := pow_le_pow_right₀ (by norm_num) this
        _ = 8 := by norm_num
    nlinarith
  rcases (show A.det = 1 ∨ A.det = 2 by omega) with h1 | h2
  · have := even_unimodular_rank_ge_eight A hAsymm hApos hAdiag h1 hd
    omega
  · apply false_of_det_two A hAsymm h2
    have hadj : A.adjugate = H := by
      apply int_mat_cancel_left A _ _ (by omega)
      rw [Matrix.mul_adjugate, h2, ← hAH]
    rw [hadj]
    exact int_quad_even H hsymm heven

end K11
end B905.LatticeL

open Matrix

namespace B905.LatticeL
namespace K11

section Defect
variable {c r : ℕ} (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ)

lemma int_eq_two_pow_of_dvd {x : ℤ} {n : ℕ} (hx : 0 < x) (h : x ∣ 2 ^ n) :
    ∃ e, x = 2 ^ e := by
  have h1 : x.natAbs ∣ 2 ^ n := by
    have := Int.natAbs_dvd_natAbs.2 h
    simpa [Int.natAbs_pow] using this
  obtain ⟨e, -, he⟩ := (Nat.dvd_prime_pow Nat.prime_two).1 h1
  refine ⟨e, ?_⟩
  have : (x.natAbs : ℤ) = x := Int.natAbs_of_nonneg hx.le
  rw [← this, he]
  push_cast
  rfl

open Classical in
/-- **Defect count.** Let `F₂^r` act isometrically on an even positive definite lattice
`(ℤ^c, G)` with `det G = 2^(2δ)`, such that the character lattices span `ℤ^c`, and such that
dual vectors are half-integral (`hPm`) with integral half-norms (`hP`). Then the number `h` of
nonzero character lattices satisfies `8 h ≤ c + 4 δ`: unimodular ones have rank `≥ 8`, the others
have determinant `≥ 4` and rank `≥ 4` (`four_le_of_dual_pair`). -/
lemma defect_count (G : Matrix (Fin c) (Fin c) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (heven : ∀ i, 2 ∣ G i i)
    (hiso : ∀ a, (S a)ᵀ * G * S a = G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) (htop : charSum S = ⊤)
    {δ : ℕ} (hdet : G.det = 2 ^ (2 * δ))
    (hP : ∀ z : Fin c → ℤ, (∀ i, (2 : ℤ) ∣ (G *ᵥ z) i) → (4 : ℤ) ∣ z ⬝ᵥ (G *ᵥ z))
    (hPm : ∀ (m : ℤ) (z : Fin c → ℤ), (∀ i, m ∣ (G *ᵥ z) i) → ∀ i, m ∣ 2 * z i) :
    8 * (Finset.univ.filter (fun l => charLattice S l ≠ ⊥)).card ≤ c + 4 * δ := by
  set D : (Fin r → ZMod 2) → ℤ := fun l => (cGram S G l).det with hD
  have hDpos : ∀ l, 0 < D l := fun l => cGram_det_pos_gen S G hsymm hpos l
  have hprod : ∏ l, D l = 2 ^ (2 * δ) := by
    have h := prod_det_cGram_gen S G hsymm hpos hiso hS0 hadd
    have h1 : Nat.card ((Fin c → ℤ) ⧸ charSum S) = 1 := by
      rw [htop]
      exact Nat.card_unique
    rw [h1, hdet] at h
    rw [hD, h]
    push_cast
    ring
  have hpow : ∀ l, ∃ e, D l = 2 ^ e := by
    intro l
    apply int_eq_two_pow_of_dvd (hDpos l) (n := 2 * δ)
    rw [← hprod]
    exact Finset.dvd_prod_of_mem _ (Finset.mem_univ l)
  -- no character lattice has determinant 2
  have hD2 : ∀ l, D l ≠ 2 := by
    intro l h2
    apply false_of_det_two (cGram S G l) (cGram_symm_gen S G hsymm l) h2
    intro x
    set A := (cGram S G l).adjugate with hA
    have hHA : cGram S G l * A = (2 : ℤ) • (1 : Matrix _ _ ℤ) := by
      rw [hA, Matrix.mul_adjugate]
      exact congrArg (· • (1 : Matrix _ _ ℤ)) h2
    have hHAx : cGram S G l *ᵥ (A *ᵥ x) = (2 : ℤ) • x := by
      rw [Matrix.mulVec_mulVec, hHA, Matrix.smul_mulVec, Matrix.one_mulVec]
    have hz := hP (cP S l *ᵥ (A *ᵥ x)) (G_cP_dvd S G hiso htop 2 l (A *ᵥ x) (fun j => by
      rw [hHAx]; exact ⟨x j, by simp⟩))
    rw [← cGram_quad, hHAx, dotProduct_smul, smul_eq_mul, dotProduct_comm] at hz
    obtain ⟨k, hk⟩ := hz
    exact ⟨k, by linarith⟩
  -- non-unimodular character lattices have determinant divisible by 4
  have hD4 : ∀ l, D l ≠ 1 → 4 ∣ D l := by
    intro l h1
    obtain ⟨e, he⟩ := hpow l
    have he2 : 2 ≤ e := by
      rcases e with _ | _ | e
      · exact absurd he (by simpa using h1)
      · exact absurd he (by simpa using hD2 l)
      · omega
    rw [he]
    obtain ⟨e', rfl⟩ : ∃ e', e = e' + 2 := ⟨e - 2, by omega⟩
    exact ⟨2 ^ e', by ring⟩
  -- non-unimodular character lattices have rank at least 4
  have hrank4 : ∀ l, D l ≠ 1 → 0 < cdim S l → 4 ≤ cdim S l := by
    intro l h1 hpos'
    have h4 := Int.le_of_dvd (hDpos l) (hD4 l h1)
    have hD0 : D l ≠ 0 := (hDpos l).ne'
    set H := cGram S G l with hHdef
    -- `2 adj(H)` is divisible by `det H`: dual vectors are half-integral
    have hcol : ∀ j, ∃ w : Fin (cdim S l) → ℤ,
        (2 : ℤ) • (H.adjugate *ᵥ Pi.single j 1) = D l • w := by
      intro j
      set z := cP S l *ᵥ (H.adjugate *ᵥ Pi.single j 1) with hz
      have hHz : H *ᵥ (H.adjugate *ᵥ Pi.single j 1) = D l • Pi.single j 1 := by
        rw [Matrix.mulVec_mulVec, Matrix.mul_adjugate, Matrix.smul_mulVec, Matrix.one_mulVec]
      have hv := hPm (D l) z (G_cP_dvd S G hiso htop _ l _ (fun j' => by
        rw [hHz, Pi.smul_apply, smul_eq_mul]; exact dvd_mul_right _ _))
      choose u hu using hv
      have hzu : (2 : ℤ) • z = D l • u := by funext i; simp [hu i]
      have humem : u ∈ charLattice S l := by
        intro a
        have h := cP_mem S l (H.adjugate *ᵥ Pi.single j 1) a
        rw [← hz] at h
        have h2 : S a *ᵥ ((2 : ℤ) • z) = charSign l a • ((2 : ℤ) • z) := by
          rw [Matrix.mulVec_smul, h, smul_comm]
        rw [hzu, Matrix.mulVec_smul, smul_comm] at h2
        exact smul_right_injective _ hD0 h2
      obtain ⟨w, hw⟩ := (mem_charLattice_iff S l u).1 humem
      refine ⟨w, ?_⟩
      have hP2 : cP S l *ᵥ ((2 : ℤ) • (H.adjugate *ᵥ Pi.single j 1) - D l • w) = 0 := by
        rw [Matrix.mulVec_sub, Matrix.mulVec_smul, Matrix.mulVec_smul, ← hz, hzu, cP_mulVec,
          ← hw, sub_self]
      have := cvec_indep S l _ (by rw [← cP_mulVec]; exact hP2)
      exact sub_eq_zero.1 this
    choose w hw using hcol
    let A : Matrix (Fin (cdim S l)) (Fin (cdim S l)) ℤ := Matrix.of fun k j => w j k
    have hAcol : ∀ j, A *ᵥ Pi.single j 1 = w j := by
      intro j
      funext k
      simp [A, Matrix.mulVec, dotProduct, Pi.single_apply]
    have hHA : H * A = (2 : ℤ) • (1 : Matrix _ _ ℤ) := by
      apply mat_eq_of_mulVec
      intro y
      apply smul_right_injective _ hD0
      have hAy : D l • (A *ᵥ y) = (2 : ℤ) • (H.adjugate *ᵥ y) := by
        have hy : y = ∑ j, y j • Pi.single j 1 := by
          funext k; simp [Finset.sum_apply, Pi.single_apply]
        conv_lhs => rw [hy]
        conv_rhs => rw [hy]
        simp only [Matrix.mulVec_sum, Matrix.mulVec_smul, Finset.smul_sum, hAcol]
        refine Finset.sum_congr rfl (fun j _ => ?_)
        rw [smul_comm, ← hw j, smul_comm]
      show D l • ((H * A) *ᵥ y) = D l • (((2 : ℤ) • (1 : Matrix _ _ ℤ)) *ᵥ y)
      rw [← Matrix.mulVec_mulVec, ← Matrix.mulVec_smul, hAy, Matrix.mulVec_smul,
        Matrix.mulVec_mulVec, Matrix.mul_adjugate, Matrix.smul_mulVec, Matrix.one_mulVec,
        Matrix.smul_mulVec, Matrix.one_mulVec, smul_smul, smul_smul, mul_comm]
    -- the diagonal of `A` is even: dual vectors have integral norm
    have hAdiag : ∀ j, 2 ∣ A j j := by
      intro j
      have hHAj : H *ᵥ (A *ᵥ Pi.single j 1) = (2 : ℤ) • Pi.single j 1 := by
        rw [Matrix.mulVec_mulVec, hHA, Matrix.smul_mulVec, Matrix.one_mulVec]
      have hz := hP (cP S l *ᵥ (A *ᵥ Pi.single j 1)) (G_cP_dvd S G hiso htop 2 l _ (fun j' => by
        rw [hHAj, Pi.smul_apply, smul_eq_mul]; exact dvd_mul_right _ _))
      rw [← cGram_quad, ← hHdef, hHAj, dotProduct_smul, smul_eq_mul] at hz
      have he : (A *ᵥ Pi.single j 1) ⬝ᵥ Pi.single j 1 = A j j := by
        simp [Matrix.mulVec, dotProduct, Pi.single_apply]
      rw [he] at hz
      obtain ⟨q, hq⟩ := hz
      exact ⟨q, by linarith⟩
    exact four_le_of_dual_pair H (cGram_symm_gen S G hsymm l) (cGram_posDef_gen S G hpos l)
      (fun j => int_quad_even G hsymm heven _) hpos' h4 A hHA hAdiag
  set X := Finset.univ.filter (fun l => charLattice S l ≠ ⊥) with hX
  set X1 := Finset.univ.filter (fun l => D l ≠ 1) with hX1
  have hX1card : X1.card ≤ δ := by
    have h1 : ∏ l ∈ X1, D l = 2 ^ (2 * δ) := by
      rw [← hprod, ← Finset.prod_filter_mul_prod_filter_not Finset.univ (fun l => D l ≠ 1)]
      have : ∏ l ∈ Finset.univ.filter (fun l => ¬ D l ≠ 1), D l = 1 := by
        apply Finset.prod_eq_one
        intro l hl
        simp only [Finset.mem_filter, not_not] at hl
        exact hl.2
      rw [this, mul_one]
    have h2 : ∏ _l ∈ X1, (4 : ℤ) ≤ ∏ l ∈ X1, D l := by
      apply Finset.prod_le_prod₀
      · intro _ _; norm_num
      · intro l hl
        simp only [hX1, Finset.mem_filter] at hl
        exact Int.le_of_dvd (hDpos l) (hD4 l hl.2)
    rw [Finset.prod_const, h1, show (4 : ℤ) = 2 ^ 2 by norm_num, ← pow_mul] at h2
    have := (pow_le_pow_iff_right₀ (by norm_num : (1 : ℤ) < 2)).1 h2
    omega
  have hrank : ∀ l ∈ X, (if l ∈ X1 then 4 else 8) ≤ cdim S l := by
    intro l hl
    simp only [hX, Finset.mem_filter] at hl
    have hpos' : 0 < cdim S l := by
      have := (charLattice_eq_bot_iff S l).not.1 hl.2
      omega
    split_ifs with h1
    · simp only [hX1, Finset.mem_filter] at h1
      exact hrank4 l h1.2 hpos'
    · simp only [hX1, Finset.mem_filter, not_and, not_not] at h1
      exact even_unimodular_rank_ge_eight (cGram S G l) (cGram_symm_gen S G hsymm l)
        (cGram_posDef_gen S G hpos l) (fun j => int_quad_even G hsymm heven _)
        (h1 (Finset.mem_univ _)) hpos'
  have hsum : ∑ l, cdim S l = c := by
    have := card_cIdx_gen S G hsymm hpos hiso hS0 hadd
    rw [Fintype.card_sigma] at this
    simpa using this
  have hle : ∑ l ∈ X, (if l ∈ X1 then 4 else 8) ≤ c := by
    calc ∑ l ∈ X, (if l ∈ X1 then 4 else 8) ≤ ∑ l ∈ X, cdim S l := Finset.sum_le_sum hrank
      _ ≤ ∑ l, cdim S l := Finset.sum_le_sum_of_subset (Finset.subset_univ _)
      _ = c := hsum
  rw [Finset.sum_ite, Finset.sum_const, Finset.sum_const, smul_eq_mul, smul_eq_mul] at hle
  have hsplit := Finset.card_filter_add_card_filter_not (s := X) (fun l => l ∈ X1)
  have hsub : (X.filter (fun l => l ∈ X1)).card ≤ X1.card :=
    Finset.card_le_card (fun l hl => (Finset.mem_filter.1 hl).2)
  omega

end Defect

end K11
end B905.LatticeL

open Matrix

namespace B905.LatticeL
namespace K11

variable {c r : ℕ} (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ)

theorem card_range_pow_le_of_halfProj_defect (Γ : GramData c)
    (hiso : ∀ a, (S a)ᵀ * Γ.G * S a = Γ.G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) (M : Submodule ℤ (Fin c → ℤ))
    (hM2 : ∀ v ∈ M, ∀ w ∈ M, (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w))
    (hM4 : ∀ v ∈ M, (4 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ v))
    (h2M : ∀ x : Fin c → ℤ, (2 : ℤ) • x ∈ M) {δ : ℕ}
    (hidx : Nat.card ((Fin c → ℤ) ⧸ M) ^ 2 = 2 ^ (c + 2 * δ))
    (hproj : ∀ a, ∀ v ∈ M, ∃ w ∈ M, v + S a *ᵥ v = (2 : ℤ) • w) :
    Nat.card (Set.range S) ^ 8 ≤ 2 ^ (c + 4 * δ) := by
  classical
  have hcard0 : Nat.card ((Fin c → ℤ) ⧸ M) ≠ 0 := by
    intro h
    rw [h] at hidx
    exact absurd hidx.symm (by positivity)
  obtain ⟨bM⟩ := exists_basis_fin_of_finite_index M hcard0
  let W : Matrix (Fin c) (Fin c) ℤ := Matrix.of fun i j => (bM j : Fin c → ℤ) i
  have hWv : ∀ y, W *ᵥ y = ∑ j, y j • (bM j : Fin c → ℤ) := by
    intro y
    funext i
    simp [W, Matrix.mulVec, dotProduct, Finset.sum_apply, mul_comm]
  have hWmem : ∀ y, W *ᵥ y ∈ M := by
    intro y
    rw [hWv]
    exact Submodule.sum_mem _ (fun j _ => Submodule.smul_mem _ _ (bM j).2)
  have hWrepr : ∀ m (hm : m ∈ M), W *ᵥ (bM.repr ⟨m, hm⟩) = m := by
    intro m hm
    rw [hWv]
    have h2 := congrArg Subtype.val (bM.sum_repr ⟨m, hm⟩)
    rw [Submodule.coe_sum] at h2
    simpa using h2
  have hWinj : Function.Injective W.mulVec := by
    intro y z hyz
    have h : ∑ j, (y - z) j • bM j = 0 := by
      apply Subtype.ext
      rw [Submodule.coe_sum]
      simp only [Submodule.coe_smul, Submodule.coe_zero]
      rw [← hWv, Matrix.mulVec_sub, hyz, sub_self]
    have := Fintype.linearIndependent_iff.1 bM.linearIndependent (y - z) h
    funext j
    exact sub_eq_zero.1 (this j)
  have hdetW : W.det ^ 2 = 2 ^ (c + 2 * δ) := by
    have hidx' := Submodule.natAbs_det_basis_change (Pi.basisFun ℤ (Fin c)) M bM
    have hQ : (Pi.basisFun ℤ (Fin c)).det ((↑) ∘ bM) = W.det := by
      rw [Module.Basis.det_apply]
      exact congrArg Matrix.det (by ext i j; simp [Module.Basis.toMatrix_apply, W])
    rw [hQ] at hidx'
    have h3 : ((W.det.natAbs : ℕ) : ℤ) ^ 2 = ((2 ^ (c + 2 * δ) : ℕ) : ℤ) := by
      rw [hidx', ← Nat.cast_pow, hidx]
    rw [Int.natCast_natAbs, sq_abs] at h3
    rw [h3, Nat.cast_pow, Nat.cast_ofNat]
  have hdet0 : W.det ≠ 0 := by
    intro h
    rw [h] at hdetW
    exact absurd hdetW (by
      rw [zero_pow two_ne_zero]; exact (by positivity : (0 : ℤ) < 2 ^ (c + 2 * δ)).ne)
  have cancel2 : ∀ X Y : Matrix (Fin c) (Fin c) ℤ, (2 : ℤ) • X = (2 : ℤ) • Y → X = Y :=
    fun X Y h => smul_right_injective _ (two_ne_zero) h
  -- the rescaled Gram matrix
  have hdiv : ∀ i j, (2 : ℤ) ∣ (Wᵀ * Γ.G * W) i j := by
    intro i j
    rw [entry_eq_bilin (Wᵀ * Γ.G * W), bilin_conj]
    exact hM2 _ (hWmem _) _ (hWmem _)
  let GN : Matrix (Fin c) (Fin c) ℤ := Matrix.of fun i j => (Wᵀ * Γ.G * W) i j / 2
  have hGN : (2 : ℤ) • GN = Wᵀ * Γ.G * W := by
    ext i j
    simp only [GN, Matrix.smul_apply, Matrix.of_apply, smul_eq_mul]
    exact Int.mul_ediv_cancel' (hdiv i j)
  have hGNsymm : GNᵀ = GN := by
    apply cancel2
    rw [← Matrix.transpose_smul, hGN, Matrix.transpose_mul, Matrix.transpose_mul,
      Matrix.transpose_transpose, Γ.symm, Matrix.mul_assoc]
  have hGNquad : ∀ x, 2 * (x ⬝ᵥ (GN *ᵥ x)) = (W *ᵥ x) ⬝ᵥ (Γ.G *ᵥ (W *ᵥ x)) := by
    intro x
    rw [← bilin_conj, ← hGN, Matrix.smul_mulVec, dotProduct_smul, smul_eq_mul]
  have hGNpos : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (GN *ᵥ x) := by
    intro x hx
    have hWx : W *ᵥ x ≠ 0 := by
      intro h
      apply hx
      apply hWinj
      rw [h, Matrix.mulVec_zero]
    have := Γ.posDef _ hWx
    rw [← hGNquad] at this
    omega
  have hGNeven : ∀ i, 2 ∣ GN i i := by
    intro i
    have h4 : (4 : ℤ) ∣ (Wᵀ * Γ.G * W) i i := by
      rw [entry_eq_bilin (Wᵀ * Γ.G * W), bilin_conj]
      exact hM4 _ (hWmem _)
    show (2 : ℤ) ∣ (Wᵀ * Γ.G * W) i i / 2
    omega
  have hGNdet : GN.det = 2 ^ (2 * δ) := by
    have h1 := congrArg Matrix.det hGN
    rw [Matrix.det_smul, Matrix.det_mul, Matrix.det_mul, Matrix.det_transpose, Γ.det_one,
      Fintype.card_fin, mul_one, ← sq, hdetW, pow_add] at h1
    have h2 : (2 : ℤ) ^ c ≠ 0 := by positivity
    exact mul_left_cancel₀ h2 h1
  -- dual vectors of `GN` are half-integral and have integral half-norms
  have hm : ∀ i, ∃ m : Fin c → ℤ, W *ᵥ m = (2 : ℤ) • Pi.single i 1 := fun i =>
    ⟨bM.repr ⟨_, h2M (Pi.single i 1)⟩, hWrepr _ _⟩
  choose mv hmv using hm
  have hWdiv : ∀ (m : ℤ) (z : Fin c → ℤ), (∀ i, m ∣ (GN *ᵥ z) i) →
      ∃ u, W *ᵥ z = m • u := by
    intro m z hz
    have hGz : ∀ i, (Γ.G *ᵥ (W *ᵥ z)) i = mv i ⬝ᵥ (GN *ᵥ z) := by
      intro i
      have e1 : (2 : ℤ) * (Γ.G *ᵥ (W *ᵥ z)) i = (W *ᵥ mv i) ⬝ᵥ (Γ.G *ᵥ (W *ᵥ z)) := by
        rw [hmv i, smul_dotProduct, smul_eq_mul]
        simp [dotProduct, Pi.single_apply]
      have e2 : (W *ᵥ mv i) ⬝ᵥ (Γ.G *ᵥ (W *ᵥ z)) = 2 * (mv i ⬝ᵥ (GN *ᵥ z)) := by
        rw [← bilin_conj, ← hGN, Matrix.smul_mulVec, dotProduct_smul, smul_eq_mul]
      have := e1.trans e2
      omega
    have hdv : ∀ i, m ∣ (Γ.G *ᵥ (W *ᵥ z)) i := by
      intro i
      rw [hGz i]
      exact Finset.dvd_sum (fun j _ => Dvd.dvd.mul_left (hz j) _)
    choose g hg using hdv
    refine ⟨Γ.G.adjugate *ᵥ g, ?_⟩
    have h1 : Γ.G *ᵥ (W *ᵥ z) = m • g := by funext i; rw [hg i]; simp
    calc W *ᵥ z = (Γ.G.adjugate * Γ.G) *ᵥ (W *ᵥ z) := by
          rw [Matrix.adjugate_mul, Γ.det_one, one_smul, Matrix.one_mulVec]
      _ = m • (Γ.G.adjugate *ᵥ g) := by rw [← Matrix.mulVec_mulVec, h1, Matrix.mulVec_smul]
  have hPm : ∀ (m : ℤ) (z : Fin c → ℤ), (∀ i, m ∣ (GN *ᵥ z) i) → ∀ i, m ∣ 2 * z i := by
    intro m z hz i
    obtain ⟨u, hu⟩ := hWdiv m z hz
    have h2z : (2 : ℤ) • z = m • ∑ j, u j • mv j := by
      apply hWinj
      rw [Matrix.mulVec_smul, hu, Matrix.mulVec_smul, Matrix.mulVec_sum]
      simp only [Matrix.mulVec_smul, hmv]
      rw [smul_comm]
      congr 1
      funext k
      simp [Finset.sum_apply, Pi.single_apply, mul_comm]
    have := congrFun h2z i
    simp only [Pi.smul_apply, smul_eq_mul] at this
    rw [this]
    exact Dvd.intro _ rfl
  have hP : ∀ z : Fin c → ℤ, (∀ i, (2 : ℤ) ∣ (GN *ᵥ z) i) → (4 : ℤ) ∣ z ⬝ᵥ (GN *ᵥ z) := by
    intro z hz
    obtain ⟨u, hu⟩ := hWdiv 2 z hz
    have h1 := hGNquad z
    rw [hu, Matrix.mulVec_smul, smul_dotProduct, dotProduct_smul, smul_eq_mul,
      smul_eq_mul] at h1
    obtain ⟨k, hk⟩ := int_quad_even Γ.G Γ.symm Γ.evenDiag u
    exact ⟨k, by linarith⟩
  -- the conjugated action
  have hSmem : ∀ a, ∀ v ∈ M, S a *ᵥ v ∈ M := by
    intro a v hv
    obtain ⟨w, hw, hwe⟩ := hproj a v hv
    have : S a *ᵥ v = (2 : ℤ) • w - v := by rw [← hwe]; abel
    rw [this]
    exact M.sub_mem (M.smul_mem _ hw) hv
  let SN : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ := fun a =>
    Matrix.of fun i j => bM.repr ⟨S a *ᵥ (bM j : Fin c → ℤ), hSmem a _ (bM j).2⟩ i
  have hWSN : ∀ a, W * SN a = S a * W := by
    intro a
    ext i j
    have h := congrFun (hWrepr _ (hSmem a _ (bM j).2)) i
    exact h
  have hWcancel : ∀ X Y : Matrix (Fin c) (Fin c) ℤ, W * X = W * Y → X = Y := by
    intro X Y h
    ext i j
    have : W *ᵥ (fun k => X k j) = W *ᵥ (fun k => Y k j) := by
      funext i'
      exact congrFun (congrFun h i') j
    exact congrFun (hWinj this) i
  have hWcancelR : ∀ X Y : Matrix (Fin c) (Fin c) ℤ, X * W = Y * W → X = Y := by
    intro X Y h
    have h2 : X * W * W.adjugate = Y * W * W.adjugate := by rw [h]
    rw [Matrix.mul_assoc, Matrix.mul_assoc, Matrix.mul_adjugate, Matrix.mul_smul,
      Matrix.mul_smul, Matrix.mul_one, Matrix.mul_one] at h2
    exact smul_right_injective _ hdet0 h2
  have hSN0 : SN 0 = 1 := hWcancel _ _ (by rw [hWSN, hS0, Matrix.one_mul, Matrix.mul_one])
  have hSNadd : ∀ a b, SN (a + b) = SN a * SN b := by
    intro a b
    apply hWcancel
    rw [hWSN, hadd, Matrix.mul_assoc, ← hWSN, ← Matrix.mul_assoc, ← hWSN, Matrix.mul_assoc]
  have hSNiso : ∀ a, (SN a)ᵀ * GN * SN a = GN := by
    intro a
    show (SN a)ᵀ * GN * SN a = GN
    apply cancel2
    calc (2 : ℤ) • ((SN a)ᵀ * GN * SN a) = (SN a)ᵀ * ((2 : ℤ) • GN) * SN a := by
          rw [Matrix.mul_smul, Matrix.smul_mul]
      _ = (W * SN a)ᵀ * Γ.G * (W * SN a) := by
          rw [hGN, Matrix.transpose_mul]; simp only [Matrix.mul_assoc]
      _ = (S a * W)ᵀ * Γ.G * (S a * W) := by rw [hWSN]
      _ = Wᵀ * ((S a)ᵀ * Γ.G * S a) * W := by
          rw [Matrix.transpose_mul]; simp only [Matrix.mul_assoc]
      _ = (2 : ℤ) • GN := by rw [hiso, hGN]
  have hiff : ∀ a b, SN a = SN b ↔ S a = S b := by
    intro a b
    constructor
    · intro h
      apply hWcancelR
      rw [← hWSN, ← hWSN, h]
    · intro h
      apply hWcancel
      rw [hWSN, hWSN, h]
  have hrange : Nat.card (Set.range S) = Nat.card (Set.range SN) := by
    let f : Set.range S → Set.range SN := fun X => ⟨SN (Classical.choose X.2), _, rfl⟩
    refine Nat.card_congr (Equiv.ofBijective f ⟨?_, ?_⟩)
    · intro X Y hXY
      have h := congrArg Subtype.val hXY
      simp only [f] at h
      rw [hiff, Classical.choose_spec X.2, Classical.choose_spec Y.2] at h
      exact Subtype.ext h
    · rintro ⟨_, a, rfl⟩
      refine ⟨⟨S a, a, rfl⟩, Subtype.ext ?_⟩
      simp only [f]
      rw [hiff]
      exact Classical.choose_spec (⟨a, rfl⟩ : ∃ b, S b = S a)
  have htop : charSum SN = ⊤ := by
    rw [eq_top_iff]
    intro y _
    apply mem_charSum_of_proj SN hSN0 hSNadd (0 : Fin r → ZMod 2)
    intro l _
    obtain ⟨m, hm, hme⟩ := charProj_mem_smul_of_halfProj S hS0 hadd M hproj l (W *ᵥ y)
      (hWmem y)
    refine ⟨bM.repr ⟨m, hm⟩, hWinj ?_⟩
    rw [Matrix.mulVec_smul, hWrepr, ← hme]
    unfold charProj
    rw [Matrix.mulVec_sum]
    refine Finset.sum_congr rfl (fun a _ => ?_)
    rw [Matrix.mulVec_smul, Matrix.mulVec_mulVec, hWSN, ← Matrix.mulVec_mulVec]
  have hcnt := defect_count SN GN hGNsymm hGNpos hGNeven hSNiso hSN0 hSNadd htop hGNdet hP hPm
  have h1 := card_range_le SN hSN0 hSNadd
  rw [hrange]
  calc Nat.card (Set.range SN) ^ 8
      ≤ (2 ^ (Finset.univ.filter (fun l => charLattice SN l ≠ ⊥)).card) ^ 8 :=
        Nat.pow_le_pow_left h1 8
    _ = 2 ^ (8 * (Finset.univ.filter (fun l => charLattice SN l ≠ ⊥)).card) := by
        rw [← pow_mul, mul_comm]
    _ ≤ 2 ^ (c + 4 * δ) := Nat.pow_le_pow_right (by norm_num) hcnt

end K11
end B905.LatticeL

open Matrix

namespace B905.LatticeL
namespace K11

variable {c r : ℕ}

/-- **Integral half-projectors with a toral defect** (K11, Proposition "stable", in a weaker
form). Let `M = {v : G v mod 2 ∈ τ(K)}` and suppose every half-projector `(1 + S_b)/2` maps `M`
into `M`. If `|K| = 2^k`, then `|B|^8 ≤ 2^(c + 4 δ)` with `δ = c/2 - k`. -/
theorem image_card_pow_le_of_halfProj (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) {k δ : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hδ : c = 2 * k + 2 * δ)
    (hproj : ∀ b (v : Fin c → ℤ), (fun i => (((Γ.G *ᵥ v) i : ℤ) : ZMod 2)) ∈ toralSub L →
      ∃ w : Fin c → ℤ, (fun i => (((Γ.G *ᵥ w) i : ℤ) : ZMod 2)) ∈ toralSub L ∧
        v + L.S b *ᵥ v = (2 : ℤ) • w) :
    Nat.card (Set.range L.S) ^ 8 ≤ 2 ^ (c + 4 * δ) := by
  let : AddCommGroup (ZMod 2) := (ZMod.commRing 2).toAddCommGroup
  classical
  set N := Γ.G.adjugate with hNdef
  have hNsymm : Nᵀ = N := by
    have h := Matrix.adjugate_transpose Γ.G
    rw [Γ.symm] at h
    rw [hNdef]
    exact h
  have hNG : N * Γ.G = 1 := by rw [hNdef, Matrix.adjugate_mul, Γ.det_one, one_smul]
  have hGN : Γ.G * N = 1 := by rw [hNdef, Matrix.mul_adjugate, Γ.det_one, one_smul]
  set N2 : Matrix (Fin c) (Fin c) (ZMod 2) := N.map (Int.cast : ℤ → ZMod 2) with hN2def
  have hN2symm : N2ᵀ = N2 := by
    ext i j
    have h := congrFun (congrFun hNsymm i) j
    show ((N j i : ℤ) : ZMod 2) = ((N i j : ℤ) : ZMod 2)
    rw [show N j i = N i j from h]
  set BN : LinearMap.BilinForm (ZMod 2) (Fin c → ZMod 2) := Matrix.toLinearMap₂' (ZMod 2) N2
    with hBNdef
  have hBN : ∀ x y, BN x y = x ⬝ᵥ (N2 *ᵥ y) := fun x y => Matrix.toLinearMap₂'_apply' N2 x y
  set T := toralSub L with hTdef
  have hiso : ∀ x ∈ T, ∀ y ∈ T, BN x y = 0 := by
    rintro _ ⟨a, ha, rfl⟩ _ ⟨b, hb, rfl⟩
    rw [hBN]
    exact bilin_zero_of_qlift N hNsymm _ _ (tau2_qlift Γ L F hT a ha) (tau2_qlift Γ L F hT b hb)
      (by
        rw [← tau2_add L a b ha hb]
        exact tau2_qlift Γ L F hT (a + b) (by rw [L.S_add, ha, hb, Matrix.mul_one]))
  have hrefl : BN.IsRefl := by
    intro x y h
    rw [hBN] at h ⊢
    rw [dotProduct_mulVec_symm N2 hN2symm]
    exact h
  have hG2N2 : Γ.G.map (Int.cast : ℤ → ZMod 2) * N2 = 1 := by
    have := congrArg (Int.castRingHom (ZMod 2)).mapMatrix hGN
    rw [map_mul, map_one] at this
    exact this
  have horth : BN.orthogonal ⊤ = ⊥ := by
    rw [eq_bot_iff]
    intro y hy
    rw [LinearMap.BilinForm.mem_orthogonal_iff] at hy
    have hNy : N2 *ᵥ y = 0 := by
      funext i
      have h : BN (Pi.single i 1) y = 0 := hy (Pi.single i 1) Submodule.mem_top
      rw [hBN] at h
      simpa [dotProduct, Pi.single_apply] using h
    rw [Submodule.mem_bot]
    calc y = (Γ.G.map (Int.cast : ℤ → ZMod 2) * N2) *ᵥ y := by rw [hG2N2, Matrix.one_mulVec]
      _ = 0 := by rw [← Matrix.mulVec_mulVec, hNy, Matrix.mulVec_zero]
  -- the sublattice `M`
  let ρ : (Fin c → ℤ) →+ (Fin c → ZMod 2) :=
    { toFun := fun v i => (((Γ.G *ᵥ v) i : ℤ) : ZMod 2)
      map_zero' := by funext i; simp
      map_add' := fun v w => by funext i; simp [Matrix.mulVec_add] }
  have hρ : ∀ v i, ρ v i = (((Γ.G *ᵥ v) i : ℤ) : ZMod 2) := fun _ _ => rfl
  let M : Submodule ℤ (Fin c → ℤ) := (T.toAddSubgroup.comap ρ).toIntSubmodule
  have hmemM : ∀ v, v ∈ M ↔ ρ v ∈ T := fun v => Iff.rfl
  have hdotN : ∀ v w : Fin c → ℤ, (Γ.G *ᵥ v) ⬝ᵥ (N *ᵥ (Γ.G *ᵥ w)) = v ⬝ᵥ (Γ.G *ᵥ w) := by
    intro v w
    rw [Matrix.mulVec_mulVec, hNG, Matrix.one_mulVec, dotProduct_comm, dot_G_comm Γ w v]
  have hcastBN : ∀ v w, (((v ⬝ᵥ (Γ.G *ᵥ w) : ℤ)) : ZMod 2) = BN (ρ v) (ρ w) := by
    intro v w
    rw [← hdotN, intCast_bilin, hBN]
    rfl
  have hM2 : ∀ v ∈ M, ∀ w ∈ M, (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w) := by
    intro v hv w hw
    apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1
    rw [hcastBN]
    exact hiso _ hv _ hw
  have hM4 : ∀ v ∈ M, (4 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ v) := by
    intro v hv
    obtain ⟨a, ha, hav⟩ := (hmemM v).1 hv
    obtain ⟨w0, hw0, h4⟩ := tau2_qlift Γ L F hT a ha
    have hm := quad_mod_four N hNsymm (Γ.G *ᵥ v) w0
      (fun i => ((hw0 i).trans (congrFun hav i)).symm)
    rw [hdotN] at hm
    have h4' : (4 : ℤ) ∣ w0 ⬝ᵥ (N *ᵥ w0) := h4
    omega
  have hρsurj : Function.Surjective ρ := by
    intro w
    refine ⟨N *ᵥ (fun i => ((w i).val : ℤ)), ?_⟩
    funext i
    rw [hρ, Matrix.mulVec_mulVec, hGN, Matrix.one_mulVec]
    simp
  let ψ : (Fin c → ℤ) →+ ((Fin c → ZMod 2) ⧸ T.toAddSubgroup) :=
    (QuotientAddGroup.mk' T.toAddSubgroup).comp ρ
  have hψ : Function.Surjective ψ := (QuotientAddGroup.mk'_surjective _).comp hρsurj
  have hker : ψ.ker = T.toAddSubgroup.comap ρ := by
    ext v
    simp [ψ, AddMonoidHom.mem_ker, QuotientAddGroup.eq_zero_iff]
  have hidx : Nat.card ((Fin c → ℤ) ⧸ M) ^ 2 = 2 ^ (c + 2 * δ) := by
    have e1 : Nat.card ((Fin c → ℤ) ⧸ M) =
        Nat.card ((Fin c → ZMod 2) ⧸ T.toAddSubgroup) := by
      have := Nat.card_congr (QuotientAddGroup.quotientKerEquivOfSurjective ψ hψ).toEquiv
      rw [hker] at this
      exact this
    have e2 := AddSubgroup.card_eq_card_quotient_mul_card_addSubgroup T.toAddSubgroup
    have e3 : Nat.card T.toAddSubgroup = Nat.card {a // L.S a = 1} := card_toralSub L
    have e4 : Nat.card (Fin c → ZMod 2) = 2 ^ c := by
      rw [Nat.card_eq_fintype_card, Fintype.card_fun, ZMod.card, Fintype.card_fin]
    rw [e3, e4, hk] at e2
    have e5 : Nat.card ((Fin c → ZMod 2) ⧸ T.toAddSubgroup) = 2 ^ (k + 2 * δ) := by
      have h2 : 2 ^ (k + 2 * δ) * 2 ^ k = 2 ^ c := by rw [← pow_add, hδ]; ring_nf
      have hpos : 0 < 2 ^ k := by positivity
      exact Nat.eq_of_mul_eq_mul_right hpos (e2.symm.trans h2.symm)
    rw [e1, e5, ← pow_mul, hδ]
    ring_nf
  have h2M : ∀ x : Fin c → ℤ, (2 : ℤ) • x ∈ M := by
    intro x
    rw [hmemM]
    have : ρ ((2 : ℤ) • x) = 0 := by
      funext i
      rw [hρ, Matrix.mulVec_smul, Pi.smul_apply, smul_eq_mul, Int.cast_mul]
      have : ((2 : ℤ) : ZMod 2) = 0 := by decide
      rw [this, zero_mul]
      rfl
    rw [this]
    exact T.zero_mem
  have hproj' : ∀ b, ∀ v ∈ M, ∃ w ∈ M, v + L.S b *ᵥ v = (2 : ℤ) • w := by
    intro b v hv
    obtain ⟨w, hw, hwe⟩ := hproj b v hv
    exact ⟨w, hw, hwe⟩
  exact card_range_pow_le_of_halfProj_defect L.S Γ L.isometry L.S_zero L.S_add M hM2 hM4 h2M
    hidx hproj'

end K11
end B905.LatticeL

open Matrix

namespace B905.LatticeL

open K11

variable {c r : ℕ}

/-- **Statement L under integral half-projectors, with a defect gain.** Let `|K| = 2^k` and
`δ = c/2 - k`. If every half-projector `(1 + S_b)/2` maps `M = {v : G v mod 2 ∈ τ(K)}` into
itself, then `8 r ≤ 3 c + 4 k`, i.e. `8 r ≤ 5 c - 4 δ` (K11, Proposition "stable"). -/
theorem lattice_core_L_of_halfProj_defect (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k)
    (hproj : ∀ b (v : Fin c → ℤ), (fun i => (((Γ.G *ᵥ v) i : ℤ) : ZMod 2)) ∈ toralSub L →
      ∃ w : Fin c → ℤ, (fun i => (((Γ.G *ᵥ w) i : ℤ) : ZMod 2)) ∈ toralSub L ∧
        v + L.S b *ᵥ v = (2 : ℤ) • w) :
    8 * r ≤ 3 * c + 4 * k := by
  have hK := toral_kernel_card_sq_le Γ L F hT
  rw [hk, ← pow_mul] at hK
  have h2k := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 hK
  have h4 := four_dvd_of_even_unimodular Γ.G Γ.symm Γ.evenDiag Γ.det_one
  have hδ : c = 2 * k + 2 * (c / 2 - k) := by omega
  have hB := image_card_pow_le_of_halfProj Γ L F hT hk hδ hproj
  have hr := card_eq_kernel_mul_image L
  rw [hk] at hr
  have key : 2 ^ (8 * r) ≤ 2 ^ (8 * k + (c + 4 * (c / 2 - k))) := by
    calc 2 ^ (8 * r) = (2 ^ r) ^ 8 := by rw [← pow_mul, mul_comm]
      _ = (2 ^ k) ^ 8 * Nat.card (Set.range L.S) ^ 8 := by rw [hr, mul_pow]
      _ ≤ (2 ^ k) ^ 8 * 2 ^ (c + 4 * (c / 2 - k)) := Nat.mul_le_mul_left _ hB
      _ = 2 ^ (8 * k + (c + 4 * (c / 2 - k))) := by rw [← pow_mul, ← pow_add, mul_comm k 8]
  have := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 key
  omega

/-- **Statement L under integral half-projectors**: if every half-projector `(1 + S_b)/2` maps
`M = {v : G v mod 2 ∈ τ(K)}` into itself, then `8 r ≤ 5 c` (no maximality of `K` needed). -/
theorem lattice_core_L_of_halfProj (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (hproj : ∀ b (v : Fin c → ℤ), (fun i => (((Γ.G *ᵥ v) i : ℤ) : ZMod 2)) ∈ toralSub L →
      ∃ w : Fin c → ℤ, (fun i => (((Γ.G *ᵥ w) i : ℤ) : ZMod 2)) ∈ toralSub L ∧
        v + L.S b *ᵥ v = (2 : ℤ) • w) :
    8 * r ≤ 5 * c := by
  obtain ⟨k, -, hk⟩ := exists_card_toral_eq_two_pow L
  have h1 := lattice_core_L_of_halfProj_defect Γ L F hT hk hproj
  have hK := toral_kernel_card_sq_le Γ L F hT
  rw [hk, ← pow_mul] at hK
  have h2k := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 hK
  omega

end B905.LatticeL

open Matrix

namespace B905.LatticeL

open K11

variable {c r : ℕ}

/-- **A sufficient criterion for Statement L.** Let `|K| = 2^k`. Suppose some sublattice
`M ⊇ 2ℤ^c` with `(M, M) ⊆ 2ℤ`, norms in `4ℤ` and `[ℤ^c : M]² = 2^(c + 2δ')` is preserved by every
half-projector `(1 + S_a)/2`. If `2k + δ' ≤ c`, then `8 r ≤ 5 c`. (The sublattice need not come
from the toral kernel.) -/
theorem lattice_core_L_of_invariant_sublattice (Γ : GramData c) (L : LiftedAction Γ.G r)
    {k δ' : ℕ} (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (M : Submodule ℤ (Fin c → ℤ))
    (hM2 : ∀ v ∈ M, ∀ w ∈ M, (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w))
    (hM4 : ∀ v ∈ M, (4 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ v))
    (h2M : ∀ x : Fin c → ℤ, (2 : ℤ) • x ∈ M)
    (hidx : Nat.card ((Fin c → ℤ) ⧸ M) ^ 2 = 2 ^ (c + 2 * δ'))
    (hproj : ∀ a, ∀ v ∈ M, ∃ w ∈ M, v + L.S a *ᵥ v = (2 : ℤ) • w)
    (hbal : 2 * k + δ' ≤ c) : 8 * r ≤ 5 * c := by
  have hB := card_range_pow_le_of_halfProj_defect L.S Γ L.isometry L.S_zero L.S_add M hM2 hM4
    h2M hidx hproj
  have hr := card_eq_kernel_mul_image L
  rw [hk] at hr
  have key : 2 ^ (8 * r) ≤ 2 ^ (8 * k + (c + 4 * δ')) := by
    calc 2 ^ (8 * r) = (2 ^ r) ^ 8 := by rw [← pow_mul, mul_comm]
      _ = (2 ^ k) ^ 8 * Nat.card (Set.range L.S) ^ 8 := by rw [hr, mul_pow]
      _ ≤ (2 ^ k) ^ 8 * 2 ^ (c + 4 * δ') := Nat.mul_le_mul_left _ hB
      _ = 2 ^ (8 * k + (c + 4 * δ')) := by rw [← pow_mul, ← pow_add, mul_comm k 8]
  have := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 key
  omega

end B905.LatticeL

/-! ## Round 4: building blocks for a minimal counterexample (K12)

Formalizations of the paper proofs in `K12_minimal_counterexample.tex`:
* the Chevalley–Warning anisotropy bound `N ≤ 2t − ℓ` (pure finite statement);
* enlargement of an action by a commuting toral generator, and hence anisotropy at maximal rank;
* the weighted sign-code branch (`16 b ≤ 5 c`, and L when `k ≤ b`);
* the structure of a charge-minimal, rank-maximal counterexample.
-/

open Finset

namespace B905.LatticeL

/-- A function on `F₂^N` given by a polynomial of degree at most two. -/
def IsQuadFn {N : ℕ} (f : (Fin N → ZMod 2) → ZMod 2) : Prop :=
  ∃ (A : Fin N → Fin N → ZMod 2) (β : Fin N → ZMod 2) (γ : ZMod 2),
    ∀ x, f x = ∑ i, ∑ j, A i j * x i * x j + ∑ i, β i * x i + γ

/-- A function on `F₂^N` given by a polynomial of degree at most one. -/
def IsAffFn {N : ℕ} (f : (Fin N → ZMod 2) → ZMod 2) : Prop :=
  ∃ (β : Fin N → ZMod 2) (γ : ZMod 2), ∀ x, f x = ∑ i, β i * x i + γ

namespace CW

noncomputable def quadPoly {N : ℕ} (A : Fin N → Fin N → ZMod 2) (β : Fin N → ZMod 2)
    (γ : ZMod 2) : MvPolynomial (Fin N) (ZMod 2) :=
  ∑ i, ∑ j, MvPolynomial.C (A i j) * MvPolynomial.X i * MvPolynomial.X j +
    ∑ i, MvPolynomial.C (β i) * MvPolynomial.X i + MvPolynomial.C γ

noncomputable def affPoly {N : ℕ} (β : Fin N → ZMod 2) (γ : ZMod 2) :
    MvPolynomial (Fin N) (ZMod 2) :=
  ∑ i, MvPolynomial.C (β i) * MvPolynomial.X i + MvPolynomial.C γ

lemma eval_quadPoly {N : ℕ} (A : Fin N → Fin N → ZMod 2) (β : Fin N → ZMod 2) (γ : ZMod 2)
    (x : Fin N → ZMod 2) :
    MvPolynomial.eval x (quadPoly A β γ) =
      ∑ i, ∑ j, A i j * x i * x j + ∑ i, β i * x i + γ := by
  simp [quadPoly]

lemma eval_affPoly {N : ℕ} (β : Fin N → ZMod 2) (γ : ZMod 2) (x : Fin N → ZMod 2) :
    MvPolynomial.eval x (affPoly β γ) = ∑ i, β i * x i + γ := by
  simp [affPoly]

lemma totalDegree_affPoly {N : ℕ} (β : Fin N → ZMod 2) (γ : ZMod 2) :
    (affPoly β γ).totalDegree ≤ 1 := by
  unfold affPoly
  refine (MvPolynomial.totalDegree_add _ _).trans (max_le ?_ ?_)
  · refine (MvPolynomial.totalDegree_finset_sum _ _).trans (Finset.sup_le fun i _ => ?_)
    refine (MvPolynomial.totalDegree_mul _ _).trans ?_
    rw [MvPolynomial.totalDegree_C, MvPolynomial.totalDegree_X]
  · rw [MvPolynomial.totalDegree_C]; omega

lemma totalDegree_quadPoly {N : ℕ} (A : Fin N → Fin N → ZMod 2) (β : Fin N → ZMod 2)
    (γ : ZMod 2) : (quadPoly A β γ).totalDegree ≤ 2 := by
  unfold quadPoly
  refine (MvPolynomial.totalDegree_add _ _).trans (max_le ?_ ?_)
  · refine (MvPolynomial.totalDegree_add _ _).trans (max_le ?_ ?_)
    · refine (MvPolynomial.totalDegree_finset_sum _ _).trans (Finset.sup_le fun i _ => ?_)
      refine (MvPolynomial.totalDegree_finset_sum _ _).trans (Finset.sup_le fun j _ => ?_)
      refine (MvPolynomial.totalDegree_mul _ _).trans ?_
      refine (Nat.add_le_add_right (MvPolynomial.totalDegree_mul _ _) _).trans ?_
      rw [MvPolynomial.totalDegree_C, MvPolynomial.totalDegree_X, MvPolynomial.totalDegree_X]
    · refine (MvPolynomial.totalDegree_finset_sum _ _).trans (Finset.sup_le fun i _ => ?_)
      refine (MvPolynomial.totalDegree_mul _ _).trans ?_
      rw [MvPolynomial.totalDegree_C, MvPolynomial.totalDegree_X]; omega
  · rw [MvPolynomial.totalDegree_C]; omega

end CW

/-- **Chevalley–Warning anisotropy bound** (K12, Proposition "simultaneous anisotropy", finite
form). Let `f₁, …, f_t` be functions on `F₂^N` of degree at most two, of which those indexed by
`Lin` (`ℓ = |Lin|` of them) have degree at most one. If their only common zero is `0`, then
`N ≤ 2t − ℓ`. -/
theorem chevalley_warning_anisotropy {N t : ℕ} (f : Fin t → (Fin N → ZMod 2) → ZMod 2)
    (Lin : Finset (Fin t)) (hq : ∀ i, IsQuadFn (f i)) (hl : ∀ i ∈ Lin, IsAffFn (f i))
    (hzero : ∀ x, (∀ i, f i x = 0) ↔ x = 0) :
    N ≤ 2 * t - Lin.card := by
  classical
  -- polynomial representatives
  have hP : ∀ i, ∃ P : MvPolynomial (Fin N) (ZMod 2),
      (∀ x, MvPolynomial.eval x P = f i x) ∧
        P.totalDegree ≤ (if i ∈ Lin then 1 else 2) := by
    intro i
    by_cases hi : i ∈ Lin
    · obtain ⟨β, γ, h⟩ := hl i hi
      refine ⟨CW.affPoly β γ, fun x => by rw [CW.eval_affPoly, h], ?_⟩
      rw [if_pos hi]; exact CW.totalDegree_affPoly β γ
    · obtain ⟨A, β, γ, h⟩ := hq i
      refine ⟨CW.quadPoly A β γ, fun x => by rw [CW.eval_quadPoly, h], ?_⟩
      rw [if_neg hi]; exact CW.totalDegree_quadPoly A β γ
  choose P hPe hPd using hP
  have hsum : ∑ i, (P i).totalDegree ≤ 2 * t - Lin.card := by
    have h1 : ∑ i, (P i).totalDegree ≤ ∑ i : Fin t, (if i ∈ Lin then 1 else 2) :=
      Finset.sum_le_sum fun i _ => hPd i
    have h2 : ∑ i : Fin t, (if i ∈ Lin then 1 else 2) + Lin.card = 2 * t := by
      have h3 : Lin.card = ∑ i : Fin t, (if i ∈ Lin then 1 else 0) := by
        rw [Finset.sum_ite_mem, Finset.univ_inter, Finset.card_eq_sum_ones]
      rw [h3, ← Finset.sum_add_distrib]
      rw [Finset.sum_congr rfl (g := fun _ => 2) (fun i _ => by split_ifs <;> rfl)]
      rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul, mul_comm]
    omega
  by_contra hN
  push_neg at hN
  have hlt : ∑ i, (P i).totalDegree < Fintype.card (Fin N) := by
    rw [Fintype.card_fin]; omega
  have hdvd := char_dvd_card_solutions_of_fintype_sum_lt 2 hlt
  have hu : ∃ y : { x : Fin N → ZMod 2 // ∀ i, MvPolynomial.eval x (P i) = 0 }, ∀ z, z = y := by
    refine ⟨⟨0, fun i => by rw [hPe]; exact (hzero 0).2 rfl i⟩, ?_⟩
    rintro ⟨x, hx⟩
    have : x = 0 := (hzero x).1 fun i => by rw [← hPe]; exact hx i
    subst this; rfl
  rw [Fintype.card_eq_nat_card, Nat.card_eq_one_iff_exists.mpr hu] at hdvd
  omega

end B905.LatticeL

open Finset Matrix

namespace B905.LatticeL
namespace K11

variable {c r : ℕ}

lemma cdim_eq_finrank (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ) (l : Fin r → ZMod 2) :
    cdim S l = Module.finrank ℤ (charLattice S l) := by
  rw [Module.finrank_eq_card_basis (cBasis S l).2, Fintype.card_fin]

lemma card_range_eq_of_fiber {α β γ : Type*} (f : α → β) (g : α → γ)
    (h : ∀ a b, f a = f b ↔ g a = g b) : Nat.card (Set.range f) = Nat.card (Set.range g) := by
  have hk : Setoid.ker f = Setoid.ker g := Setoid.ext (fun a b => h a b)
  rw [← Nat.card_congr (Setoid.quotientKerEquivRange f),
    ← Nat.card_congr (Setoid.quotientKerEquivRange g), hk]

lemma sum_cdim (Γ : GramData c) (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ)
    (hiso : ∀ a, (S a)ᵀ * Γ.G * S a = Γ.G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) : ∑ l, cdim S l = c := by
  have := card_cIdx S Γ hiso hS0 hadd
  rw [Fintype.card_sigma] at this
  simpa using this

/-- If `S a = 1` and `L_l ≠ 0` then `l · a = 0`. -/
lemma dot_eq_zero_of_S_eq_one (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ)
    (l a : Fin r → ZMod 2) (ha : S a = 1) (hl : charLattice S l ≠ ⊥) : l ⬝ᵥ a = 0 := by
  obtain ⟨x, hx, hx0⟩ := Submodule.exists_mem_ne_zero_of_ne_bot hl
  have h1 : S a *ᵥ x = charSign l a • x := hx a
  rw [ha, Matrix.one_mulVec] at h1
  by_contra hne
  rw [charSign, if_neg hne] at h1
  apply hx0
  funext i
  have := congrFun h1 i
  simp only [Pi.smul_apply, smul_eq_mul] at this
  simp only [Pi.zero_apply]
  linarith

/-- **Weighted sign-code bound** (K12, "A precise conditional use of the weighted code
theorem"). Give the character `l` the weight `w_l = rank L_l`. If, for every `a`, the total
weight of the characters with `χ_l(a) = -1` is divisible by 8, then the isometry image `B`
satisfies `|B|^16 ≤ 2^(5c)`, i.e. `16 b ≤ 5 c`. -/
theorem weighted_sign_code_bound (Γ : GramData c)
    (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ)
    (hiso : ∀ a, (S a)ᵀ * Γ.G * S a = Γ.G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b)
    (h8 : ∀ a, 8 ∣ ∑ l, if l ⬝ᵥ a ≠ 0 then Module.finrank ℤ (charLattice S l) else 0) :
    Nat.card (Set.range S) ^ 16 ≤ 2 ^ (5 * c) := by
  let : AddCommGroup (ZMod 2) := (ZMod.commRing 2).toAddCommGroup
  classical
  set X := (univ : Finset (Fin r → ZMod 2)).filter (fun l => cdim S l ≠ 0) with hX
  let e : Fin X.card ≃ X := X.equivFin.symm
  let w : Fin X.card → ℕ := fun j => cdim S (e j : Fin r → ZMod 2)
  let M : Matrix (Fin X.card) (Fin r) (ZMod 2) := Matrix.of fun j i => (e j : Fin r → ZMod 2) i
  have hMv : ∀ a j, (M *ᵥ a) j = (e j : Fin r → ZMod 2) ⬝ᵥ a := fun a j => rfl
  have hw : ∀ j, 0 < w j := fun j => Nat.pos_of_ne_zero (mem_filter.1 (e j).2).2
  have hne : ∀ l, l ∈ X ↔ charLattice S l ≠ ⊥ := by
    intro l
    rw [hX, mem_filter, Ne, Ne, charLattice_eq_bot_iff]
    simp
  have hSS : ∀ b, S b * S b = 1 := by
    intro b; rw [← hadd, show b + b = 0 from by funext i; exact CharTwo.add_self_eq_zero (b i), hS0]
  have hfib : ∀ a b, M *ᵥ a = M *ᵥ b ↔ S a = S b := by
    intro a b
    constructor
    · intro hab
      have h1 : S (a + b) = 1 := by
        apply S_eq_one_of_support S hS0 hadd
        intro l hl
        have hlX : l ∈ X := (hne l).2 hl
        have := congrFun hab (X.equivFin ⟨l, hlX⟩)
        rw [hMv, hMv] at this
        simp only [e, Equiv.symm_apply_apply] at this
        rw [dotProduct_add, this, CharTwo.add_self_eq_zero]
      have h2 : S a = S a * (S b * S b) := by rw [hSS, Matrix.mul_one]
      rw [h2, ← Matrix.mul_assoc, ← hadd, h1, Matrix.one_mul]
    · intro hab
      have h1 : S (a + b) = 1 := by rw [hadd, hab, hSS]
      funext j
      rw [hMv, hMv]
      have := dot_eq_zero_of_S_eq_one S _ _ h1 ((hne _).1 (e j).2)
      rw [dotProduct_add] at this
      have key : ∀ x y : ZMod 2, x + y = 0 → x = y := by decide
      exact key _ _ this
  let D := LinearMap.range M.mulVecLin
  have hcardD : Nat.card D = Nat.card (Set.range S) := by
    have : Nat.card D = Nat.card (Set.range M.mulVecLin) := by
      rw [← LinearMap.coe_range]; rfl
    rw [this]
    exact card_range_eq_of_fiber _ _ (fun a b => hfib a b)
  have hpow : Nat.card D = 2 ^ Module.finrank (ZMod 2) D := by
    haveI : Module.Finite (ZMod 2) D := Module.Finite.of_finite
    rw [Module.natCard_eq_pow_finrank (K := ZMod 2), Nat.card_zmod]
  have hD : ∀ v ∈ D, 8 ∣ ∑ j, (if v j ≠ 0 then w j else 0) := by
    rintro v ⟨a, rfl⟩
    have h := h8 a
    have hre : (∑ j, if (M.mulVecLin a) j ≠ 0 then w j else 0) =
        ∑ l, if l ⬝ᵥ a ≠ 0 then Module.finrank ℤ (charLattice S l) else 0 := by
      have h1 : (∑ j, if (M.mulVecLin a) j ≠ 0 then w j else 0) =
          ∑ l ∈ X, if l ⬝ᵥ a ≠ 0 then cdim S l else 0 := by
        rw [Finset.sum_subtype X (p := fun l => l ∈ X) (fun _ => Iff.rfl)]
        exact Fintype.sum_equiv e _ _ (fun j => rfl)
      rw [h1, Finset.sum_subset (Finset.subset_univ X)]
      · exact Finset.sum_congr rfl (fun l _ => by rw [cdim_eq_finrank])
      · intro l _ hl
        have : cdim S l = 0 := by
          by_contra h0; exact hl (mem_filter.2 ⟨mem_univ _, h0⟩)
        rw [this]; simp
    rw [hre]; exact h
  have hsum : ∑ j, w j = c := by
    have h1 : ∑ j, w j = ∑ l ∈ X, cdim S l := by
      rw [Finset.sum_subtype X (p := fun l => l ∈ X) (fun _ => Iff.rfl)]
      exact Fintype.sum_equiv e _ _ (fun j => rfl)
    rw [h1, Finset.sum_subset (Finset.subset_univ X), sum_cdim Γ S hiso hS0 hadd]
    intro l _ hl
    by_contra h0; exact hl (mem_filter.2 ⟨mem_univ _, h0⟩)
  have hW := weighted_triplyEven X.card w hw D hD
  rw [hsum] at hW
  rw [← hcardD, hpow, ← pow_mul]
  exact Nat.pow_le_pow_right (by norm_num) (by linarith)

end K11

open K11

variable {c r : ℕ}

/-- **Statement L in the triply-even sign-code branch when `k ≤ b`** (K12, "A precise
conditional use of the weighted code theorem"). If every weighted sign weight is divisible
by 8 and the toral kernel is no larger than the isometry image (`|K| ≤ |B|`), then
`8 r ≤ 5 c`. -/
theorem lattice_core_L_of_weighted_code (Γ : GramData c) (L : LiftedAction Γ.G r)
    (h8 : ∀ a, 8 ∣ ∑ l, if l ⬝ᵥ a ≠ 0 then Module.finrank ℤ (charLattice L.S l) else 0)
    (hkb : Nat.card {a // L.S a = 1} ≤ Nat.card (Set.range L.S)) : 8 * r ≤ 5 * c := by
  have hB := weighted_sign_code_bound Γ L.S L.isometry L.S_zero L.S_add h8
  have hr := card_eq_kernel_mul_image L
  have key : 2 ^ (16 * r) ≤ 2 ^ (10 * c) := by
    calc 2 ^ (16 * r) = (2 ^ r) ^ 16 := by rw [← pow_mul, mul_comm]
      _ = (Nat.card {a // L.S a = 1} * Nat.card (Set.range L.S)) ^ 16 := by rw [hr]
      _ ≤ (Nat.card (Set.range L.S) * Nat.card (Set.range L.S)) ^ 16 :=
          Nat.pow_le_pow_left (Nat.mul_le_mul_right _ hkb) _
      _ = (Nat.card (Set.range L.S) ^ 16) ^ 2 := by ring
      _ ≤ (2 ^ (5 * c)) ^ 2 := Nat.pow_le_pow_left hB _
      _ = 2 ^ (10 * c) := by rw [← pow_mul]; ring_nf
  have := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 key
  omega

/-- **Shape of a violation in the triply-even sign-code branch** (K12): with `|K| = 2^k`,
`|B| = 2^b`, if every weighted sign weight is divisible by 8 and `8 r > 5 c`, then `k > b` and
`16 k > 5 c` (i.e. `δ = c/2 − k < 3c/16`). -/
theorem weighted_code_violation_shape (Γ : GramData c) (L : LiftedAction Γ.G r)
    (h8 : ∀ a, 8 ∣ ∑ l, if l ⬝ᵥ a ≠ 0 then Module.finrank ℤ (charLattice L.S l) else 0)
    {k b : ℕ} (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hb : Nat.card (Set.range L.S) = 2 ^ b)
    (hviol : 5 * c < 8 * r) : b < k ∧ 5 * c < 16 * k := by
  have hB := weighted_sign_code_bound Γ L.S L.isometry L.S_zero L.S_add h8
  rw [hb, ← pow_mul] at hB
  have h16 := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 hB
  have hr := card_eq_kernel_mul_image L
  rw [hk, hb, ← pow_add] at hr
  have hrkb : r = k + b := Nat.pow_right_injective (le_refl 2) hr
  omega

end B905.LatticeL

open Finset Matrix

namespace B905.LatticeL
namespace K11

variable {c r : ℕ}

/-! ### Enlarging an action by a commuting toral generator -/

/-- The additive embedding `u ↦ 2^r u` as a homomorphism. -/
def embHom (r : ℕ) : ZMod 2 →+ ZMod (2 ^ (r + 1)) where
  toFun := emb r
  map_zero' := emb_zero
  map_add' := emb_add

lemma emb_mul_intCast (u : ZMod 2) (m : ℤ) :
    emb r u * ((m : ℤ) : ZMod (2 ^ (r + 1))) = emb r (u * (m : ZMod 2)) := by
  have hu : u = (((u.val : ℕ) : ℤ) : ZMod 2) := by rw [Int.cast_natCast, ZMod.natCast_zmod_val]
  conv_rhs => rw [hu, ← Int.cast_mul, emb_intCast]
  conv_lhs => rw [hu, emb_intCast]
  push_cast; ring

lemma emb_self_add (u : ZMod 2) : emb r u + emb r u = 0 := by
  rw [← emb_add, CharTwo.add_self_eq_zero, emb_zero]

/-- The doubling map `ℤ/2^(r+1) → ℤ/2^(r+2)`, `x ↦ 2x`. -/
def dbl (r : ℕ) : ZMod (2 ^ (r + 1)) →+ ZMod (2 ^ (r + 1 + 1)) :=
  ZMod.lift (2 ^ (r + 1))
    ⟨(AddMonoidHom.mulLeft (2 : ZMod (2 ^ (r + 1 + 1)))).comp (Int.castAddHom _), by
      simp only [AddMonoidHom.coe_comp, Function.comp_apply, Int.coe_castAddHom,
        AddMonoidHom.coe_mulLeft]
      have : (2 : ZMod (2 ^ (r + 1 + 1))) * (((2 ^ (r + 1) : ℕ) : ℤ) : ZMod (2 ^ (r + 1 + 1))) =
          ((2 ^ (r + 1 + 1) : ℕ) : ZMod (2 ^ (r + 1 + 1))) := by
        push_cast; ring
      rw [this, ZMod.natCast_self]⟩

lemma dbl_intCast (m : ℤ) : dbl r (m : ZMod (2 ^ (r + 1))) = 2 * (m : ZMod (2 ^ (r + 1 + 1))) := by
  unfold dbl
  rw [ZMod.lift_coe]
  rfl

lemma dbl_mul_intCast (x : ZMod (2 ^ (r + 1))) (m : ℤ) :
    dbl r (x * (m : ZMod (2 ^ (r + 1)))) = dbl r x * (m : ZMod (2 ^ (r + 1 + 1))) := by
  have hx : x = (((x.val : ℕ) : ℤ) : ZMod (2 ^ (r + 1))) := by
    rw [Int.cast_natCast, ZMod.natCast_zmod_val]
  rw [hx, ← Int.cast_mul, dbl_intCast, dbl_intCast]
  push_cast; ring

lemma dbl_emb (u : ZMod 2) : dbl r (emb r u) = emb (r + 1) u := by
  unfold emb
  have h1 : (2 ^ r : ZMod (2 ^ (r + 1))) * ((u.val : ℕ) : ZMod (2 ^ (r + 1))) =
      (((2 ^ r * u.val : ℕ) : ℤ) : ZMod (2 ^ (r + 1))) := by push_cast; ring
  rw [h1, dbl_intCast]
  push_cast; ring

lemma dbl_injective : Function.Injective (dbl r) := by
  rw [injective_iff_map_eq_zero]
  intro x hx
  have hx' : x = (((x.val : ℕ) : ℤ) : ZMod (2 ^ (r + 1))) := by
    rw [Int.cast_natCast, ZMod.natCast_zmod_val]
  rw [hx', dbl_intCast, ← Int.cast_ofNat, ← Int.cast_mul,
    ZMod.intCast_zmod_eq_zero_iff_dvd] at hx
  rw [hx', ZMod.intCast_zmod_eq_zero_iff_dvd]
  push_cast at hx ⊢
  obtain ⟨k, hk⟩ := hx
  refine ⟨k, ?_⟩
  have : (2 : ℤ) * (x.val : ℤ) = 2 * (2 ^ (r + 1) * k) := by rw [hk]; ring
  linarith

lemma emb_sum {ι : Type*} (s : Finset ι) (f : ι → ZMod 2) :
    ∑ j ∈ s, emb r (f j) = emb r (∑ j ∈ s, f j) := by
  have h := map_sum (embHom r) f s
  exact h.symm

lemma init_add (a b : Fin (r + 1) → ZMod 2) : Fin.init (a + b) = Fin.init a + Fin.init b := rfl

lemma init_zero : Fin.init (0 : Fin (r + 1) → ZMod 2) = 0 := rfl

lemma eq_zero_of_init_last (a : Fin (r + 1) → ZMod 2) (h1 : Fin.init a = 0)
    (h2 : a (Fin.last r) = 0) : a = 0 := by
  funext i
  refine Fin.lastCases ?_ (fun j => ?_) i
  · exact h2
  · exact congrFun h1 j

lemma zmod2_cases (x : ZMod 2) : x = 0 ∨ x = 1 := by
  fin_cases x
  · left; rfl
  · right; rfl

/-- **Enlarging the action by a toral generator.** Given phases `τ ∈ F₂^c` fixed by every
`S_aᵀ` (mod 2) and not already realised by a toral element of `L`, the group
`F₂^(r+1) = F₂^r × F₂` acts by `S'(a, e) = S a`, `t'(a, e) = 2 t_a + 2^(r+1) e τ`. -/
def extAction {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (τ : Fin c → ZMod 2)
    (hinv : ∀ a i, ∑ j, τ j * ((L.S a j i : ℤ) : ZMod 2) = τ i)
    (hnot : ∀ a, L.S a = 1 → L.t a ≠ fun i => emb r (τ i)) : LiftedAction G (r + 1) where
  S a := L.S (Fin.init a)
  t a i := dbl r (L.t (Fin.init a) i) + emb (r + 1) (a (Fin.last r) * τ i)
  S_zero := L.S_zero
  t_zero := by
    funext i
    show dbl r (L.t 0 i) + emb (r + 1) (0 * τ i) = 0
    rw [L.t_zero, Pi.zero_apply, map_zero, zero_mul, emb_zero, add_zero]
  isometry a := L.isometry _
  S_add a b := L.S_add _ _
  cocycle a b i := by
    have hc := L.cocycle (Fin.init a) (Fin.init b) i
    change _ = _ + _ + emb r _ at hc
    change dbl r (L.t (Fin.init a + Fin.init b) i) +
        emb (r + 1) ((a (Fin.last r) + b (Fin.last r)) * τ i) =
      (dbl r (L.t (Fin.init b) i) + emb (r + 1) (b (Fin.last r) * τ i)) +
      ∑ j, (dbl r (L.t (Fin.init a) j) + emb (r + 1) (a (Fin.last r) * τ j)) *
        ((L.S (Fin.init b) j i : ℤ) : ZMod (2 ^ (r + 1 + 1))) +
      emb (r + 1) (Fbit G (L.S (Fin.init a)) (fun k => L.S (Fin.init b) k i))
    rw [hc, map_add, map_add, map_sum, dbl_emb]
    simp only [dbl_mul_intCast, add_mul, Finset.sum_add_distrib, emb_mul_intCast]
    rw [emb_sum]
    have h2 : ∑ j, a (Fin.last r) * τ j * ((L.S (Fin.init b) j i : ℤ) : ZMod 2) =
        a (Fin.last r) * τ i := by
      rw [← hinv (Fin.init b) i, Finset.mul_sum]
      exact Finset.sum_congr rfl (fun j _ => by ring)
    rw [h2, emb_add]
    abel
  faithful a hS ht := by
    have hS' : L.S (Fin.init a) = 1 := hS
    have ht' : ∀ i, dbl r (L.t (Fin.init a) i) + emb (r + 1) (a (Fin.last r) * τ i) = 0 :=
      fun i => congrFun ht i
    rcases zmod2_cases (a (Fin.last r)) with h | h
    · apply eq_zero_of_init_last a _ h
      apply L.faithful _ hS'
      funext i
      have := ht' i
      rw [h, zero_mul, emb_zero, add_zero] at this
      apply dbl_injective
      rw [this, Pi.zero_apply, map_zero]
    · exfalso
      apply hnot _ hS'
      funext i
      have := ht' i
      rw [h, one_mul] at this
      apply dbl_injective
      rw [dbl_emb]
      have h3 := emb_self_add (r := r + 1) (τ i)
      rw [eq_neg_of_add_eq_zero_left this, neg_eq_of_add_eq_zero_left h3]

/-- The enlarged fixed-lattice data: the same bases, and bits shifted by `e · U_aᵀ τ`. -/
def extFixed {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r} (F : FixedData L)
    (τ : Fin c → ZMod 2) (hinv : ∀ a i, ∑ j, τ j * ((L.S a j i : ℤ) : ZMod 2) = τ i)
    (hnot : ∀ a, L.S a = 1 → L.t a ≠ fun i => emb r (τ i)) :
    FixedData (extAction L τ hinv hnot) where
  d a := F.d (Fin.init a)
  U a := F.U (Fin.init a)
  U_fixed a := F.U_fixed _
  U_spans a := F.U_spans _
  U_indep a := F.U_indep _
  b a j := F.b (Fin.init a) j +
    a (Fin.last r) * ∑ i, τ i * ((F.U (Fin.init a) i j : ℤ) : ZMod 2)
  b_spec a j := by
    have hb := F.b_spec (Fin.init a) j
    change _ + emb r _ = emb r _ at hb
    change ∑ i, (dbl r (L.t (Fin.init a) i) + emb (r + 1) (a (Fin.last r) * τ i)) *
        ((F.U (Fin.init a) i j : ℤ) : ZMod (2 ^ (r + 1 + 1))) +
      emb (r + 1) (Fbit G (L.S (Fin.init a)) (fun i => F.U (Fin.init a) i j)) =
      emb (r + 1) (F.b (Fin.init a) j +
        a (Fin.last r) * ∑ i, τ i * ((F.U (Fin.init a) i j : ℤ) : ZMod 2))
    have key : dbl r (∑ i, L.t (Fin.init a) i * ((F.U (Fin.init a) i j : ℤ) : ZMod (2 ^ (r + 1)))) +
        emb (r + 1) (Fbit G (L.S (Fin.init a)) (fun i => F.U (Fin.init a) i j)) =
        emb (r + 1) (F.b (Fin.init a) j) := by
      rw [← dbl_emb (Fbit G _ _), ← map_add, hb, dbl_emb]
    simp only [add_mul, Finset.sum_add_distrib, emb_mul_intCast, ← dbl_mul_intCast]
    rw [emb_sum, ← map_sum, emb_add, ← key, Finset.mul_sum]
    have h2 : ∑ i, a (Fin.last r) * τ i * ((F.U (Fin.init a) i j : ℤ) : ZMod 2) =
        ∑ i, a (Fin.last r) * (τ i * ((F.U (Fin.init a) i j : ℤ) : ZMod 2)) :=
      Finset.sum_congr rfl (fun i _ => by ring)
    rw [h2]
    abel

end K11

open K11

/-- The type-zero congruence for the product of `a` with the toral element of phase vector
`τ` (K12's condition `f_σ(v) = 0`): the bits of `a` are shifted by `U_aᵀ τ (mod 2)`. -/
def ShiftTypeZero {c r : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (a : Fin r → ZMod 2) (τ : Fin c → ZMod 2) : Prop :=
  ∃ k : ℤ, ((c : ℚ) - (F.d a : ℚ)) +
    2 * shiftNorm G (F.U a) (fun j => F.b a j + ∑ i, τ i * ((F.U a i j : ℤ) : ZMod 2)) = 8 * k

variable {c r : ℕ}

theorem extFixed_typeZero {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (τ : Fin c → ZMod 2)
    (hinv : ∀ a i, ∑ j, τ j * ((L.S a j i : ℤ) : ZMod 2) = τ i)
    (hnot : ∀ a, L.S a = 1 → L.t a ≠ fun i => emb r (τ i))
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (hshift : ∀ a, ShiftTypeZero F a τ) :
    ∀ a, a ≠ 0 → TypeZero (extFixed F τ hinv hnot) a := by
  intro a ha
  rcases zmod2_cases (a (Fin.last r)) with h | h
  · have ha0 : Fin.init a ≠ 0 := fun h0 => ha (eq_zero_of_init_last a h0 h)
    obtain ⟨k, hk⟩ := hT _ ha0
    refine ⟨k, ?_⟩
    have hb : (extFixed F τ hinv hnot).b a = F.b (Fin.init a) := by
      funext j
      show F.b (Fin.init a) j + a (Fin.last r) * _ = _
      rw [h, zero_mul, add_zero]
    show ((c : ℚ) - (F.d (Fin.init a) : ℚ)) +
      2 * shiftNorm G (F.U (Fin.init a)) ((extFixed F τ hinv hnot).b a) = 8 * k
    rw [hb]; exact hk
  · obtain ⟨k, hk⟩ := hshift (Fin.init a)
    refine ⟨k, ?_⟩
    have hb : (extFixed F τ hinv hnot).b a =
        fun j => F.b (Fin.init a) j + ∑ i, τ i * ((F.U (Fin.init a) i j : ℤ) : ZMod 2) := by
      funext j
      show F.b (Fin.init a) j + a (Fin.last r) * _ = _
      rw [h, one_mul]
    show ((c : ℚ) - (F.d (Fin.init a) : ℚ)) +
      2 * shiftNorm G (F.U (Fin.init a)) ((extFixed F τ hinv hnot).b a) = 8 * k
    rw [hb]; exact hk

/-- **Enlargement by a commuting toral generator** (K12, proof of Proposition "simultaneous
anisotropy", first paragraph). Let `τ ∈ F₂^c` be a phase vector fixed (mod 2) by every
`S_aᵀ`, not equal to the phase vector `τ_u` of any toral element `u ∈ K`, and such that every
product `g_a t_τ` (`a ∈ F₂^r`, including `a = 0` and all translates by `K`) satisfies the
type-zero congruence. Then the action extends to a faithful lifted action of `F₂^(r+1)` with
fixed-lattice data all of whose nonzero elements are of type zero. -/
theorem exists_typeZero_extension (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (τ : Fin c → ZMod 2)
    (hinv : ∀ a i, ∑ j, τ j * ((L.S a j i : ℤ) : ZMod 2) = τ i)
    (hnot : ∀ a, L.S a = 1 → L.t a ≠ fun i => emb r (τ i))
    (hshift : ∀ a, ShiftTypeZero F a τ) :
    ∃ (L' : LiftedAction Γ.G (r + 1)) (F' : FixedData L'),
      (∀ a, L'.S a = L.S (Fin.init a)) ∧ ∀ a, a ≠ 0 → TypeZero F' a :=
  ⟨extAction L τ hinv hnot, extFixed F τ hinv hnot, fun _ => rfl,
    extFixed_typeZero F τ hinv hnot hT hshift⟩

/-- **Anisotropy at maximal rank** (K12, Proposition "simultaneous anisotropy", first part).
If the action admits no type-zero enlargement to rank `r + 1`, then for every phase vector `τ`
fixed by all `S_aᵀ` (mod 2) and not realised by a toral element, some product `g_a t_τ`
fails the type-zero congruence: the functions `f_σ` have no common zero outside `K`. -/
theorem anisotropy_of_rank_maximal (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (hmax : ¬ ∃ (L' : LiftedAction Γ.G (r + 1)) (F' : FixedData L'),
      ∀ a, a ≠ 0 → TypeZero F' a)
    (τ : Fin c → ZMod 2) (hinv : ∀ a i, ∑ j, τ j * ((L.S a j i : ℤ) : ZMod 2) = τ i)
    (hnot : ∀ a, L.S a = 1 → L.t a ≠ fun i => emb r (τ i)) :
    ∃ a, ¬ ShiftTypeZero F a τ := by
  by_contra hcon
  push_neg at hcon
  obtain ⟨L', F', -, hT'⟩ := exists_typeZero_extension Γ L F hT τ hinv hnot hcon
  exact hmax ⟨L', F', hT'⟩

/-- **Anisotropy at a rank-maximal counterexample.** If `(L, F)` violates Statement L
(`5c < 8r`) and there is no counterexample of rank `r + 1` on the same lattice, then (provided
`r + 1 ≤ 2c`, so that rank `r + 1` is still within the scope of L) every invariant phase vector
outside the toral image has some `a` with `g_a t_τ` not of type zero. -/
theorem anisotropy_of_maximal_counterexample (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) (hviol : 5 * c < 8 * r)
    (hr : r + 1 ≤ 2 * c)
    (hmax : ∀ (L' : LiftedAction Γ.G (r + 1)) (F' : FixedData L'),
      (∀ a, a ≠ 0 → TypeZero F' a) → r + 1 ≤ 2 * c → 8 * (r + 1) ≤ 5 * c)
    (τ : Fin c → ZMod 2) (hinv : ∀ a i, ∑ j, τ j * ((L.S a j i : ℤ) : ZMod 2) = τ i)
    (hnot : ∀ a, L.S a = 1 → L.t a ≠ fun i => emb r (τ i)) :
    ∃ a, ¬ ShiftTypeZero F a τ := by
  apply anisotropy_of_rank_maximal Γ L F hT _ τ hinv hnot
  rintro ⟨L', F', hT'⟩
  have := hmax L' F' hT' hr
  omega

end B905.LatticeL

open Finset Matrix

namespace B905.LatticeL
namespace K11

variable {c r : ℕ}

/-- The rank of the fixed lattice of `S a` is the total rank of the characters trivial on `a`. -/
lemma fixed_rank_eq (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) :
    F.d a = ∑ l, if l ⬝ᵥ a = 0 then cdim L.S l else 0 := by
  classical
  set S := L.S
  let I₀ := {p : cIdx S // p.1 ⬝ᵥ a = 0}
  let v : I₀ → (Fin c → ℤ) := fun p => cvec S p.1.1 p.1.2
  let φ := Fintype.linearCombination ℤ v
  have hφ : ∀ g, φ g = ∑ p, g p • v p := fun g => Fintype.linearCombination_apply ℤ v g
  have hinj : Function.Injective φ := by
    rw [injective_iff_map_eq_zero]
    intro g hg
    let g' : cIdx S → ℤ := fun p => if h : p.1 ⬝ᵥ a = 0 then g ⟨p, h⟩ else 0
    have h0 : cM S *ᵥ g' = 0 := by
      rw [cM_mulVec, ← Fintype.sum_subtype_add_sum_subtype (fun p : cIdx S => p.1 ⬝ᵥ a = 0)]
      have h1 : ∑ p : {p : cIdx S // ¬ p.1 ⬝ᵥ a = 0}, g' p • cvec S p.1.1 p.1.2 = 0 :=
        Finset.sum_eq_zero (fun p _ => by simp only [g', dif_neg p.2, zero_smul])
      rw [h1, add_zero, ← hg, hφ]
      exact Finset.sum_congr rfl (fun p _ => by simp only [g', dif_pos p.2]; rfl)
    have := cM_injective S Γ L.isometry g' h0
    funext p
    have h2 := congrFun this p.1
    simp only [g', dif_pos p.2] at h2
    exact h2
  have hcard : Fintype.card I₀ = ∑ l, if l ⬝ᵥ a = 0 then cdim S l else 0 := by
    rw [Fintype.card_subtype, Finset.card_eq_sum_ones, Finset.sum_filter, Fintype.sum_sigma]
    refine Finset.sum_congr rfl (fun l _ => ?_)
    split_ifs <;> simp
  have hdomφ : Module.finrank ℤ (I₀ → ℤ) = Fintype.card I₀ :=
    Module.finrank_fintype_fun_eq_card ℤ
  have hrφ := LinearMap.finrank_range_of_inj hinj
  have hrU := LinearMap.finrank_range_of_inj (f := (F.U a).mulVecLin) (F.U_indep a)
  rw [Module.finrank_fintype_fun_eq_card, Fintype.card_fin] at hrU
  rw [← hcard, ← hdomφ, ← hrφ]
  -- membership facts
  have hfixU : ∀ x, S a *ᵥ x = x → x ∈ LinearMap.range (F.U a).mulVecLin := by
    intro x hx
    obtain ⟨y, hy⟩ := F.U_spans a x (by rw [Matrix.sub_mulVec, hx, Matrix.one_mulVec, sub_self])
    exact ⟨y, hy⟩
  have hUfix : ∀ y, S a *ᵥ (F.U a *ᵥ y) = F.U a *ᵥ y := by
    intro y
    have h := congrArg (fun M => M *ᵥ y) (F.U_fixed a)
    simp only [Matrix.zero_mulVec, ← Matrix.mulVec_mulVec, Matrix.sub_mulVec,
      Matrix.one_mulVec] at h
    exact sub_eq_zero.1 h
  apply le_antisymm
  · -- range U embeds into range φ after multiplying by 2^r
    have hmem : ∀ y, (2 ^ r : ℤ) • (F.U a *ᵥ y) ∈ LinearMap.range φ := by
      intro y
      set x := F.U a *ᵥ y
      rw [← sum_charProj S L.S_zero x]
      refine Submodule.sum_mem _ (fun l _ => ?_)
      by_cases hl : l ⬝ᵥ a = 0
      · obtain ⟨z, hz⟩ := (mem_charLattice_iff S l _).1 (charProj_mem S L.S_add l x)
        rw [hz]
        refine Submodule.sum_mem _ (fun j _ => Submodule.smul_mem _ _ ?_)
        refine ⟨Pi.single ⟨⟨l, j⟩, hl⟩ 1, ?_⟩
        rw [hφ, Finset.sum_eq_single ⟨⟨l, j⟩, hl⟩]
        · rw [Pi.single_eq_same, one_smul]
        · intro p _ hp; rw [Pi.single_eq_of_ne hp, zero_smul]
        · intro h; exact absurd (Finset.mem_univ _) h
      · have h1 := charProj_comm S L.S_add l a x
        rw [hUfix, charSign, if_neg hl, neg_one_smul] at h1
        have h2 : charProj S l x = 0 := by
          have : (2 : ℤ) • charProj S l x = 0 := by
            rw [two_smul]; nth_rewrite 1 [h1]; rw [neg_add_cancel]
          exact (smul_eq_zero.1 this).resolve_left (by norm_num)
        rw [h2]; exact Submodule.zero_mem _
    let ψ : (Fin (F.d a) → ℤ) →ₗ[ℤ] LinearMap.range φ :=
      LinearMap.codRestrict _ ((2 ^ r : ℤ) • (F.U a).mulVecLin) (fun y => hmem y)
    have hψ : Function.Injective ψ := by
      intro y z hyz
      have h1 := congrArg Subtype.val hyz
      simp only [ψ, LinearMap.codRestrict_apply, LinearMap.smul_apply,
        Matrix.mulVecLin_apply] at h1
      exact F.U_indep a (smul_right_injective _ (by positivity : (2 ^ r : ℤ) ≠ 0) h1)
    have := LinearMap.finrank_le_finrank_of_injective hψ
    rw [Module.finrank_fintype_fun_eq_card, Fintype.card_fin] at this
    exact this
  · rw [← hrU]
    apply Submodule.finrank_mono
    rintro x ⟨g, rfl⟩
    apply hfixU
    rw [hφ, Matrix.mulVec_sum]
    refine Finset.sum_congr rfl (fun p _ => ?_)
    rw [Matrix.mulVec_smul]
    congr 1
    have := cvec_mem S p.1.1 p.1.2 a
    rw [this, charSign, if_pos p.2, one_smul]

/-- **Sign weights are fixed-lattice coranks**: `c − d_a` is the total rank of the characters
with `χ_l(a) = −1`. -/
lemma sign_weight_eq (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) :
    (∑ l, if l ⬝ᵥ a ≠ 0 then Module.finrank ℤ (charLattice L.S l) else 0) = c - F.d a := by
  have h1 := fixed_rank_eq Γ L F a
  have h2 := sum_cdim Γ L.S L.isometry L.S_zero L.S_add
  have h3 : ∑ l, cdim L.S l = (∑ l, if l ⬝ᵥ a = 0 then cdim L.S l else 0) +
      ∑ l, if l ⬝ᵥ a ≠ 0 then Module.finrank ℤ (charLattice L.S l) else 0 := by
    rw [← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl (fun l _ => ?_)
    rw [cdim_eq_finrank]
    by_cases h : l ⬝ᵥ a = 0 <;> simp [h]
  omega

lemma fixed_rank_le (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) : F.d a ≤ c := by
  have h := sum_cdim Γ L.S L.isometry L.S_zero L.S_add
  rw [fixed_rank_eq Γ L F a]
  calc _ ≤ ∑ l, cdim L.S l := Finset.sum_le_sum (fun l _ => by split_ifs <;> omega)
    _ = c := h

/-- If all bits vanish, the toral kernel is trivial. -/
lemma toral_trivial_of_zero_bits {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (F : FixedData L) (hb : ∀ a j, F.b a j = 0) (a : Fin r → ZMod 2) (ha : L.S a = 1) :
    a = 0 := by
  apply L.faithful a ha
  have hcol : ∀ j, ∑ i, L.t a i * ((F.U a i j : ℤ) : ZMod (2 ^ (r + 1))) = 0 := by
    intro j
    have h := F.b_spec a j
    change _ + emb r _ = emb r _ at h
    rw [hb, emb_zero, ha, Fbit_one, emb_zero, add_zero] at h
    exact h
  funext i
  obtain ⟨y, hy⟩ := F.U_spans a (Pi.single i 1) (by rw [ha, sub_self, Matrix.zero_mulVec])
  have h1 : L.t a i = ∑ i', L.t a i' * (((Pi.single i (1 : ℤ) : Fin c → ℤ) i' : ℤ) :
      ZMod (2 ^ (r + 1))) := by
    rw [Finset.sum_eq_single i]
    · rw [Pi.single_eq_same, Int.cast_one, mul_one]
    · intro j _ hj; rw [Pi.single_eq_of_ne hj, Int.cast_zero, mul_zero]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [h1, ← hy, Pi.zero_apply]
  simp only [Matrix.mulVec, dotProduct, Int.cast_sum, Int.cast_mul, Finset.mul_sum]
  rw [Finset.sum_comm]
  apply Finset.sum_eq_zero
  intro j _
  have := hcol j
  calc ∑ i', L.t a i' * (((F.U a i' j : ℤ) : ZMod (2 ^ (r + 1))) * ((y j : ℤ) : ZMod _))
      = (∑ i', L.t a i' * ((F.U a i' j : ℤ) : ZMod (2 ^ (r + 1)))) * ((y j : ℤ) : ZMod _) := by
        rw [Finset.sum_mul]; exact Finset.sum_congr rfl (fun _ _ => by ring)
    _ = 0 := by rw [this, zero_mul]

end K11

open K11

variable {c r : ℕ}

/-- **Statement L when every element's fixed-lattice corank is divisible by 8 and `k ≤ b`.**
This is the weighted sign-code branch of K12 stated with the data of Statement L: the sign
weight of `a` is `c − d_a` (`sign_weight_eq`). -/
theorem lattice_core_L_of_fixed_corank (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (h8 : ∀ a, 8 ∣ c - F.d a)
    (hkb : Nat.card {a // L.S a = 1} ≤ Nat.card (Set.range L.S)) : 8 * r ≤ 5 * c := by
  apply lattice_core_L_of_weighted_code Γ L _ hkb
  intro a
  rw [sign_weight_eq Γ L F a]
  exact h8 a

/-- **Statement L when all bits vanish** (a special class): if every `b_a = 0`, then the
type-zero condition reads `8 ∣ c − d_a`, the toral kernel is trivial, and the weighted
triply-even bound gives `8 r ≤ 5 c` (indeed `16 r ≤ 5 c`). -/
theorem lattice_core_L_of_zero_bits (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) (hb : ∀ a j, F.b a j = 0) :
    8 * r ≤ 5 * c := by
  apply lattice_core_L_of_fixed_corank Γ L F
  · intro a
    by_cases ha : a = 0
    · subst ha
      have h := sign_weight_eq Γ L F 0
      simp only [dotProduct_zero, ne_eq, not_true_eq_false, if_false, Finset.sum_const_zero] at h
      rw [← h]; exact dvd_zero 8
    · obtain ⟨k, hk⟩ := hT a ha
      have hsn : shiftNorm Γ.G (F.U a) (F.b a) = 0 := by
        unfold shiftNorm
        have : (fun j => ((F.b a j).val : ℚ)) = 0 := by
          funext j; rw [hb, ZMod.val_zero, Nat.cast_zero, Pi.zero_apply]
        rw [this, zero_dotProduct]
      rw [hsn, mul_zero, add_zero] at hk
      have hle := fixed_rank_le Γ L F a
      have h2 : (((c - F.d a : ℕ) : ℤ) : ℚ) = ((8 * k : ℤ) : ℚ) := by
        push_cast [Nat.cast_sub hle]; exact hk
      have h3 : ((c - F.d a : ℕ) : ℤ) = 8 * k := by exact_mod_cast h2
      have h4 : ((8 : ℕ) : ℤ) ∣ ((c - F.d a : ℕ) : ℤ) := ⟨k, by rw [h3]; norm_num⟩
      exact Int.natCast_dvd_natCast.mp h4
  · have h1 : Nat.card {a // L.S a = 1} = 1 := by
      rw [Nat.card_eq_one_iff_exists]
      refine ⟨⟨0, L.S_zero⟩, fun x => Subtype.ext (toral_trivial_of_zero_bits L F hb x.1 x.2)⟩
    rw [h1, Nat.one_le_iff_ne_zero]
    exact Nat.card_ne_zero.2 ⟨⟨_, Set.mem_range_self 0⟩, inferInstance⟩

end B905.LatticeL

open Finset Matrix

namespace B905.LatticeL

open K11

variable {c r : ℕ}

lemma shiftTypeZero_zero_iff {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (a : Fin r → ZMod 2) : ShiftTypeZero F a 0 ↔ TypeZero F a := by
  have : (fun j => F.b a j + ∑ i, (0 : Fin c → ZMod 2) i * ((F.U a i j : ℤ) : ZMod 2)) = F.b a := by
    funext j; simp
  unfold ShiftTypeZero TypeZero
  rw [this]

lemma bits_zero_elem {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r} (F : FixedData L)
    (j : Fin (F.d 0)) : F.b 0 j = 0 := by
  have h := F.b_spec 0 j
  change _ + emb r _ = emb r _ at h
  rw [L.t_zero, L.S_zero, Fbit_one, emb_zero, add_zero] at h
  simp only [Pi.zero_apply, zero_mul, Finset.sum_const_zero] at h
  have h2 : emb r (F.b 0 j) = emb r 0 := by rw [← h, emb_zero]
  unfold emb at h2
  rcases zmod2_cases (F.b 0 j) with h3 | h3
  · exact h3
  · exfalso
    rw [h3, ZMod.val_one, ZMod.val_zero, Nat.cast_one, Nat.cast_zero, mul_one, mul_zero] at h2
    have h4 : ((2 ^ r : ℕ) : ZMod (2 ^ (r + 1))) = 0 := by exact_mod_cast h2
    rw [ZMod.natCast_eq_zero_iff] at h4
    have h5 := Nat.le_of_dvd (by positivity) h4
    rw [pow_succ] at h5
    have : 0 < 2 ^ r := by positivity
    omega

lemma typeZero_zero (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L) :
    TypeZero F 0 := by
  refine ⟨0, ?_⟩
  have hd : F.d 0 = c := by
    rw [fixed_rank_eq Γ L F 0]
    simp only [dotProduct_zero, if_true]
    exact sum_cdim Γ L.S L.isometry L.S_zero L.S_add
  have hsn : shiftNorm Γ.G (F.U 0) (F.b 0) = 0 := by
    unfold shiftNorm
    have : (fun j => ((F.b 0 j).val : ℚ)) = 0 := by
      funext j; rw [bits_zero_elem F j, ZMod.val_zero, Nat.cast_zero, Pi.zero_apply]
    rw [this, zero_dotProduct]
  rw [hsn, mul_zero, add_zero, hd]; push_cast; ring

/-- **Simultaneous anisotropy bound** (K12, Proposition "simultaneous anisotropy", combined
form). Suppose the action admits no type-zero enlargement to rank `r + 1`. Let
`φ : F₂^N → F₂^c` be a linear parametrisation of phase vectors fixed (mod 2) by every
`S_aᵀ`, whose nonzero values are never toral phase vectors (so `φ` embeds `F₂^N` in `W/K`).
Let `f₁, …, f_t` be functions on `F₂^N` of degree at most two, `ℓ` of them affine, whose common
zeros are exactly the `x` with every product `g_a t_{φ x}` of type zero (this is where K12's
"exact fixed-shift formula" enters: it says the type-zero defects are quadratic). Then
`N ≤ 2t − ℓ`. -/
theorem anisotropy_dimension_bound (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (hmax : ¬ ∃ (L' : LiftedAction Γ.G (r + 1)) (F' : FixedData L'),
      ∀ a, a ≠ 0 → TypeZero F' a)
    {N : ℕ} (φ : (Fin N → ZMod 2) →ₗ[ZMod 2] (Fin c → ZMod 2))
    (hφinv : ∀ x a i, ∑ j, φ x j * ((L.S a j i : ℤ) : ZMod 2) = φ x i)
    (hφK : ∀ x, x ≠ 0 → ∀ a, L.S a = 1 → L.t a ≠ fun i => emb r (φ x i))
    {t : ℕ} (f : Fin t → (Fin N → ZMod 2) → ZMod 2) (Lin : Finset (Fin t))
    (hq : ∀ i, IsQuadFn (f i)) (hl : ∀ i ∈ Lin, IsAffFn (f i))
    (hf : ∀ x, (∀ i, f i x = 0) ↔ ∀ a, ShiftTypeZero F a (φ x)) :
    N ≤ 2 * t - Lin.card := by
  apply chevalley_warning_anisotropy f Lin hq hl
  intro x
  constructor
  · intro hx
    by_contra hne
    obtain ⟨a, ha⟩ := anisotropy_of_rank_maximal Γ L F hT hmax (φ x) (hφinv x) (hφK x hne)
    exact ha ((hf x).1 hx a)
  · rintro rfl
    apply (hf 0).2
    intro a
    rw [map_zero, shiftTypeZero_zero_iff]
    by_cases ha : a = 0
    · subst ha; exact typeZero_zero Γ L F
    · exact hT a ha

end B905.LatticeL

open Finset Matrix

namespace B905.LatticeL

open K11

variable {c r : ℕ}

/-- The isometry image of any lifted action has rank at most `c`. -/
theorem image_card_le_two_pow (Γ : GramData c) (L : LiftedAction Γ.G r) :
    Nat.card (Set.range L.S) ≤ 2 ^ c := by
  classical
  refine (card_range_le L.S L.S_zero L.S_add).trans (Nat.pow_le_pow_right (by norm_num) ?_)
  have hsum := sum_cdim Γ L.S L.isometry L.S_zero L.S_add
  calc (univ.filter (fun l => charLattice L.S l ≠ ⊥)).card
      = ∑ l ∈ univ.filter (fun l => charLattice L.S l ≠ ⊥), 1 := Finset.card_eq_sum_ones _
    _ ≤ ∑ l ∈ univ.filter (fun l => charLattice L.S l ≠ ⊥), cdim L.S l := by
        refine Finset.sum_le_sum (fun l hl => ?_)
        have h := (mem_filter.1 hl).2
        rw [Ne, charLattice_eq_bot_iff] at h
        omega
    _ ≤ ∑ l, cdim L.S l := Finset.sum_le_sum_of_subset (Finset.subset_univ _)
    _ = c := hsum

/-- Under the hypotheses of Statement L, `2 r ≤ 3 c` (so `r < 2c` when `c > 0`). -/
theorem two_mul_rank_le (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) : 2 * r ≤ 3 * c := by
  have hK := toral_kernel_card_sq_le Γ L F hT
  have hB := image_card_le_two_pow Γ L
  have hr := card_eq_kernel_mul_image L
  have key : 2 ^ (2 * r) ≤ 2 ^ (3 * c) := by
    calc 2 ^ (2 * r) = (2 ^ r) ^ 2 := by rw [← pow_mul, mul_comm]
      _ = Nat.card {a // L.S a = 1} ^ 2 * Nat.card (Set.range L.S) ^ 2 := by rw [hr, mul_pow]
      _ ≤ 2 ^ c * (2 ^ c) ^ 2 := Nat.mul_le_mul hK (Nat.pow_le_pow_left hB 2)
      _ = 2 ^ (3 * c) := by rw [← pow_mul, ← pow_add]; ring_nf
  exact (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 key

/-- Statement L for all instances of rank `c` (the conclusion of `lattice_core_L` at fixed `c`). -/
def LHoldsAt (c : ℕ) : Prop :=
  ∀ r : ℕ, 0 < c → 8 ∣ c → r ≤ 2 * c → ∀ (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L), (∀ a, a ≠ 0 → TypeZero F a) → 8 * r ≤ 5 * c

/-- A counterexample to Statement L of rank `c` and group rank `r`. -/
def IsLCounterexample (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L) :
    Prop :=
  0 < c ∧ 8 ∣ c ∧ r ≤ 2 * c ∧ (∀ a, a ≠ 0 → TypeZero F a) ∧ 5 * c < 8 * r

/-- A **charge-minimal, rank-maximal counterexample** (K12): a counterexample with `c` minimal,
and, for this `c`, `r` maximal (over all lattices of rank `c`). -/
def IsMinimalLCounterexample (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) : Prop :=
  IsLCounterexample c r Γ L F ∧ (∀ c' < c, LHoldsAt c') ∧
    ∀ (r' : ℕ) (Γ' : GramData c) (L' : LiftedAction Γ'.G r') (F' : FixedData L'),
      r < r' → ¬ IsLCounterexample c r' Γ' L' F'

/-- **Existence of a minimal counterexample.** If Statement L fails for some `c`, then there is
a charge-minimal, rank-maximal counterexample. -/
theorem exists_minimal_counterexample (h : ¬ ∀ c, LHoldsAt c) :
    ∃ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F := by
  classical
  have hex : ∃ c, ¬ LHoldsAt c := by push_neg at h; exact h
  let c := Nat.find hex
  have hc : ¬ LHoldsAt c := Nat.find_spec hex
  have hmin : ∀ c' < c, LHoldsAt c' := fun c' hc' => by
    by_contra h'; exact Nat.find_min hex hc' h'
  let P : ℕ → Prop := fun r => ∃ (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
    IsLCounterexample c r Γ L F
  have hP : ∃ r, r ≤ 2 * c ∧ P r := by
    unfold LHoldsAt at hc
    push_neg at hc
    obtain ⟨r, hc0, h8, hr, Γ, L, F, hT, hv⟩ := hc
    exact ⟨r, hr, Γ, L, F, hc0, h8, hr, hT, hv⟩
  obtain ⟨r0, hr0, hPr0⟩ := hP
  let r := Nat.findGreatest P (2 * c)
  have hPr : P r := Nat.findGreatest_spec hr0 hPr0
  obtain ⟨Γ, L, F, hce⟩ := hPr
  refine ⟨c, r, Γ, L, F, hce, hmin, ?_⟩
  intro r' Γ' L' F' hrr' hce'
  exact Nat.findGreatest_is_greatest hrr' hce'.2.2.1 ⟨Γ', L', F', hce'⟩

/-- **Structure of a charge-minimal, rank-maximal counterexample.** Collects the constraints
proved in this file. With `|K| = 2^k`, `|B| = 2^b`, `δ = c/2 − k`:
1. `dim K < c/2` (maximal toral case);
2. `b ≥ c/8 + 2` (small-image case);
3. glue index `[ℤ^c : L'] > 2`, and the glue group is not cyclic;
4. the half-projectors are not all integral on `M`;
5. not all bits vanish;
6. if every fixed-lattice corank `c − d_a` is divisible by 8, then `|B| < |K|`;
7. anisotropy: every invariant phase vector outside the toral image gives some `g_a t_τ`
   that is not of type zero;
8. glue range: if `[ℤ^c : L'] = 2^g` then `δ < ⌊7g/4⌋`. -/
theorem minimal_counterexample_structure {c r : ℕ} {Γ : GramData c} {L : LiftedAction Γ.G r}
    {F : FixedData L} (hmin : IsMinimalLCounterexample c r Γ L F) :
    Nat.card {a // L.S a = 1} ^ 2 < 2 ^ c ∧
    2 ^ (c / 8 + 1) < Nat.card (Set.range L.S) ∧
    2 < Nat.card ((Fin c → ℤ) ⧸ charSum L.S) ∧
    ¬ IsAddCyclic ((Fin c → ℤ) ⧸ charSum L.S) ∧
    (¬ ∀ b (v : Fin c → ℤ), (fun i => (((Γ.G *ᵥ v) i : ℤ) : ZMod 2)) ∈ toralSub L →
      ∃ w : Fin c → ℤ, (fun i => (((Γ.G *ᵥ w) i : ℤ) : ZMod 2)) ∈ toralSub L ∧
        v + L.S b *ᵥ v = (2 : ℤ) • w) ∧
    (∃ a j, F.b a j ≠ 0) ∧
    ((∀ a, 8 ∣ c - F.d a) → Nat.card (Set.range L.S) < Nat.card {a // L.S a = 1}) ∧
    (∀ τ : Fin c → ZMod 2, (∀ a i, ∑ j, τ j * ((L.S a j i : ℤ) : ZMod 2) = τ i) →
      (∀ a, L.S a = 1 → L.t a ≠ fun i => emb r (τ i)) → ∃ a, ¬ ShiftTypeZero F a τ) ∧
    (∀ g k : ℕ, Nat.card ((Fin c → ℤ) ⧸ charSum L.S) = 2 ^ g →
      Nat.card {a // L.S a = 1} = 2 ^ k → c / 2 - k < 7 * g / 4) := by
  obtain ⟨⟨hc, h8, hr, hT, hv⟩, -, hmax⟩ := hmin
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · have hK := toral_kernel_card_sq_le Γ L F hT
    rcases lt_or_eq_of_le hK with h | h
    · exact h
    · have := lattice_core_L_of_maximal_toral Γ L F hT h; omega
  · by_contra h; push_neg at h
    have := lattice_core_L_of_image_le h8 Γ L F hT h; omega
  · by_contra h; push_neg at h
    have := lattice_core_L_of_index_le_two h8 Γ L F hT h; omega
  · intro h
    have := lattice_core_L_of_cyclic_glue h8 Γ L F hT h; omega
  · intro h
    have := lattice_core_L_of_halfProj Γ L F hT h; omega
  · by_contra h; push_neg at h
    have := lattice_core_L_of_zero_bits Γ L F hT h; omega
  · intro h8'
    by_contra h; push_neg at h
    have := lattice_core_L_of_fixed_corank Γ L F h8' h; omega
  · intro τ hinv hnot
    have h2 := two_mul_rank_le Γ L F hT
    apply anisotropy_of_rank_maximal Γ L F hT _ τ hinv hnot
    rintro ⟨L', F', hT'⟩
    apply hmax (r + 1) Γ L' F' (Nat.lt_succ_self r)
    exact ⟨hc, h8, by omega, hT', by omega⟩
  · intro g k hg hk
    by_contra h; push_neg at h
    have := lattice_core_L_of_glue h8 Γ L F hT hg hk h; omega

/-- **Reduction of Statement L to excluding minimal counterexamples.** If no charge-minimal,
rank-maximal counterexample exists (for instance, if the constraints of
`minimal_counterexample_structure` are contradictory), then Statement L holds for every `c`. -/
theorem LHoldsAt_of_no_minimal_counterexample
    (h : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      ¬ IsMinimalLCounterexample c r Γ L F) (c : ℕ) : LHoldsAt c := by
  by_contra hc
  obtain ⟨c', r, Γ, L, F, hm⟩ := exists_minimal_counterexample (fun hall => hc (hall c))
  exact h c' r Γ L F hm

end B905.LatticeL

open Finset Matrix

namespace B905.LatticeL
namespace K11

variable {c r : ℕ}

/-- The rational bilinear form `(u, v) = uᵀ G v`. -/
def qbil (G : Matrix (Fin c) (Fin c) ℤ) (u v : Fin c → ℚ) : ℚ := u ⬝ᵥ (qm G *ᵥ v)

lemma qbil_add_left (G : Matrix (Fin c) (Fin c) ℤ) (u u' v : Fin c → ℚ) :
    qbil G (u + u') v = qbil G u v + qbil G u' v := by
  unfold qbil; rw [add_dotProduct]

lemma qbil_add_right (G : Matrix (Fin c) (Fin c) ℤ) (u v v' : Fin c → ℚ) :
    qbil G u (v + v') = qbil G u v + qbil G u v' := by
  unfold qbil; rw [Matrix.mulVec_add, dotProduct_add]

lemma qbil_sub_left (G : Matrix (Fin c) (Fin c) ℤ) (u u' v : Fin c → ℚ) :
    qbil G (u - u') v = qbil G u v - qbil G u' v := by
  unfold qbil; rw [sub_dotProduct]

lemma qbil_sub_right (G : Matrix (Fin c) (Fin c) ℤ) (u v v' : Fin c → ℚ) :
    qbil G u (v - v') = qbil G u v - qbil G u v' := by
  unfold qbil; rw [Matrix.mulVec_sub, dotProduct_sub]

lemma qbil_symm (G : Matrix (Fin c) (Fin c) ℤ) (hG : Gᵀ = G) (u v : Fin c → ℚ) :
    qbil G u v = qbil G v u := by
  unfold qbil
  rw [dotProduct_mulVec, ← Matrix.mulVec_transpose, dotProduct_comm]
  congr 2
  rw [← Matrix.transpose_map, hG]

lemma qbil_int (G : Matrix (Fin c) (Fin c) ℤ) (x y : Fin c → ℤ) :
    qbil G (qv x) (qv y) = ((x ⬝ᵥ (G *ᵥ y) : ℤ) : ℚ) := by
  unfold qbil; rw [qv_dot, qv_mulVec]

/-- A `G`-self-adjoint rational idempotent `e`: `(e u, v) = (u, e v)`. -/
lemma qbil_proj_left (G : Matrix (Fin c) (Fin c) ℤ) (e : Matrix (Fin c) (Fin c) ℚ)
    (hadj : eᵀ * qm G = qm G * e) (u v : Fin c → ℚ) :
    qbil G (e *ᵥ u) v = qbil G u (e *ᵥ v) := by
  unfold qbil
  rw [← Matrix.vecMul_transpose, ← dotProduct_mulVec, Matrix.mulVec_mulVec, hadj,
    ← Matrix.mulVec_mulVec]

lemma qbil_proj_orth (G : Matrix (Fin c) (Fin c) ℤ) (e : Matrix (Fin c) (Fin c) ℚ)
    (he : e * e = e) (hadj : eᵀ * qm G = qm G * e) (u v : Fin c → ℚ) :
    qbil G (e *ᵥ u) (v - e *ᵥ v) = 0 := by
  rw [qbil_proj_left G e hadj, Matrix.mulVec_sub, Matrix.mulVec_mulVec, he, sub_self]
  unfold qbil; rw [Matrix.mulVec_zero, dotProduct_zero]

/-- **Projected evenness gives an even overlattice inside the dual** (K12, first step of the
proof of Lemma "projected cut"). Let `D ⊆ ℤ^c` be a sublattice with even norms, and `e` a
`G`-self-adjoint rational idempotent. If every projection `e x` (`x ∈ D`) has even norm, then for
all `x, y, x₁, x₂, w ∈ D`:
* the complementary projections `x − e x` have even norm;
* `(e x, e y)` and `(x − e x, y − e y)` are integers;
* `J = eD + (1 − e)D` is even (`z = e x₁ + (x₂ − e x₂)` has even norm), and `J ⊆ D^*`
  (`(z, w) ∈ ℤ`). -/
theorem projected_even_overlattice (G : Matrix (Fin c) (Fin c) ℤ) (hG : Gᵀ = G)
    (D : Submodule ℤ (Fin c → ℤ)) (hDeven : ∀ x ∈ D, (2 : ℤ) ∣ x ⬝ᵥ (G *ᵥ x))
    (e : Matrix (Fin c) (Fin c) ℚ) (he : e * e = e) (hadj : eᵀ * qm G = qm G * e)
    (hP : ∀ x ∈ D, ∃ m : ℤ, qbil G (e *ᵥ qv x) (e *ᵥ qv x) = 2 * m) :
    (∀ x ∈ D, ∃ m : ℤ, qbil G (qv x - e *ᵥ qv x) (qv x - e *ᵥ qv x) = 2 * m) ∧
    (∀ x ∈ D, ∀ y ∈ D, ∃ m : ℤ, qbil G (e *ᵥ qv x) (e *ᵥ qv y) = m) ∧
    (∀ x ∈ D, ∀ y ∈ D, ∃ m : ℤ, qbil G (qv x - e *ᵥ qv x) (qv y - e *ᵥ qv y) = m) ∧
    (∀ x₁ ∈ D, ∀ x₂ ∈ D, ∃ m : ℤ,
      qbil G (e *ᵥ qv x₁ + (qv x₂ - e *ᵥ qv x₂)) (e *ᵥ qv x₁ + (qv x₂ - e *ᵥ qv x₂)) = 2 * m) ∧
    (∀ x₁ ∈ D, ∀ x₂ ∈ D, ∀ w ∈ D, ∃ m : ℤ,
      qbil G (e *ᵥ qv x₁ + (qv x₂ - e *ᵥ qv x₂)) (qv w) = m) := by
  -- orthogonality in both orders
  have horth : ∀ u v, qbil G (e *ᵥ u) (v - e *ᵥ v) = 0 := qbil_proj_orth G e he hadj
  have horth' : ∀ u v, qbil G (v - e *ᵥ v) (e *ᵥ u) = 0 := fun u v => by
    rw [qbil_symm G hG]; exact horth u v
  -- splitting of the form
  have hsplit : ∀ u v, qbil G u v = qbil G (e *ᵥ u) (e *ᵥ v) +
      qbil G (u - e *ᵥ u) (v - e *ᵥ v) := by
    intro u v
    have h1 : qbil G u v = qbil G (e *ᵥ u + (u - e *ᵥ u)) (e *ᵥ v + (v - e *ᵥ v)) := by
      congr 1 <;> abel
    rw [h1, qbil_add_left, qbil_add_right, qbil_add_right, horth, horth']
    ring
  have hint : ∀ x y : Fin c → ℤ, ∃ m : ℤ, qbil G (qv x) (qv y) = m :=
    fun x y => ⟨_, qbil_int G x y⟩
  have hev : ∀ x ∈ D, ∃ m : ℤ, qbil G (qv x) (qv x) = 2 * m := by
    intro x hx
    obtain ⟨m, hm⟩ := hDeven x hx
    exact ⟨m, by rw [qbil_int, hm]; push_cast; ring⟩
  have hqv_add : ∀ x y : Fin c → ℤ, qv (x + y) = qv x + qv y := fun x y => by
    funext i; simp [qv]
  -- (ii) integrality of the projected form
  have h2 : ∀ x ∈ D, ∀ y ∈ D, ∃ m : ℤ, qbil G (e *ᵥ qv x) (e *ᵥ qv y) = m := by
    intro x hx y hy
    obtain ⟨m1, hm1⟩ := hP (x + y) (D.add_mem hx hy)
    obtain ⟨m2, hm2⟩ := hP x hx
    obtain ⟨m3, hm3⟩ := hP y hy
    refine ⟨m1 - m2 - m3, ?_⟩
    rw [hqv_add, Matrix.mulVec_add, qbil_add_left, qbil_add_right, qbil_add_right,
      qbil_symm G hG (e *ᵥ qv y) (e *ᵥ qv x)] at hm1
    push_cast
    linarith
  -- (i) complementary norms
  have h1 : ∀ x ∈ D, ∃ m : ℤ, qbil G (qv x - e *ᵥ qv x) (qv x - e *ᵥ qv x) = 2 * m := by
    intro x hx
    obtain ⟨m1, hm1⟩ := hev x hx
    obtain ⟨m2, hm2⟩ := hP x hx
    refine ⟨m1 - m2, ?_⟩
    have := hsplit (qv x) (qv x)
    push_cast
    linarith
  -- (iii)
  have h3 : ∀ x ∈ D, ∀ y ∈ D, ∃ m : ℤ, qbil G (qv x - e *ᵥ qv x) (qv y - e *ᵥ qv y) = m := by
    intro x hx y hy
    obtain ⟨m1, hm1⟩ := hint x y
    obtain ⟨m2, hm2⟩ := h2 x hx y hy
    refine ⟨m1 - m2, ?_⟩
    have := hsplit (qv x) (qv y)
    push_cast
    linarith
  refine ⟨h1, h2, h3, ?_, ?_⟩
  · intro x₁ hx₁ x₂ hx₂
    obtain ⟨m1, hm1⟩ := hP x₁ hx₁
    obtain ⟨m2, hm2⟩ := h1 x₂ hx₂
    refine ⟨m1 + m2, ?_⟩
    rw [qbil_add_left, qbil_add_right, qbil_add_right, horth, horth']
    push_cast
    linarith
  · intro x₁ hx₁ x₂ hx₂ w hw
    obtain ⟨m1, hm1⟩ := h2 x₁ hx₁ w hw
    obtain ⟨m2, hm2⟩ := h3 x₂ hx₂ w hw
    refine ⟨m1 + m2, ?_⟩
    have hw' := hsplit (qv w) (qv w)
    rw [qbil_add_left]
    have e1 : qbil G (e *ᵥ qv x₁) (qv w) = qbil G (e *ᵥ qv x₁) (e *ᵥ qv w) := by
      have h := qbil_proj_left G e hadj (e *ᵥ qv x₁) (qv w)
      rw [Matrix.mulVec_mulVec, he] at h
      exact h
    have e2 : qbil G (qv x₂ - e *ᵥ qv x₂) (qv w) =
        qbil G (qv x₂ - e *ᵥ qv x₂) (qv w - e *ᵥ qv w) := by
      rw [qbil_sub_right G _ (qv w) (e *ᵥ qv w), horth' (qv w) (qv x₂), sub_zero]
    rw [e1, e2]
    push_cast
    linarith

end K11
end B905.LatticeL

open Finset Matrix

namespace B905.LatticeL

open K11

variable {c r : ℕ}

/-- K11/K12's lattice `D = {x ∈ ℤ^c : (x, v) ∈ 2ℤ for all v ∈ M}`, where
`M = {v : G v mod 2 ∈ τ(K)}`. -/
def Dlat (Γ : GramData c) (L : LiftedAction Γ.G r) : Submodule ℤ (Fin c → ℤ) where
  carrier := {x | ∀ v : Fin c → ℤ, (fun i => (((Γ.G *ᵥ v) i : ℤ) : ZMod 2)) ∈ toralSub L →
    (2 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ v)}
  add_mem' := by
    intro x y hx hy v hv
    rw [add_dotProduct]; exact dvd_add (hx v hv) (hy v hv)
  zero_mem' := by intro v _; rw [zero_dotProduct]; exact dvd_zero 2
  smul_mem' := by
    intro k x hx v hv
    rw [smul_dotProduct]; exact Dvd.dvd.mul_left (hx v hv) k

/-- **Lemma "projected cut" of K12, stated precisely (not proved here).** At a charge-minimal,
rank-maximal counterexample, let `e` be a `G`-orthogonal rational projector commuting with every
`S_a`, such that `P = eD` is even, of rank `n = rank e` with `0 < n < c` and `8 ∣ n`. Then the
image of the action on `e(ℚ^c)` has rank at least `n/8 + s`, `s = r − 5c/8`; in exponential form
`2^(n + 8r) ≤ 2^(5c) · |{S_a e}|^8`.
The proof in K12 needs discriminant forms, the signature Gauss-sum formula, the existence of
even unimodular overlattices from maximal singular subspaces, and K11's transport and
strict-slack peeling theorems; none of these is formalized. Its first step is
`K11.projected_even_overlattice`. -/
def ProjectedCutClaim (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L) : Prop :=
  IsMinimalLCounterexample c r Γ L F →
    ∀ e : Matrix (Fin c) (Fin c) ℚ, e * e = e → eᵀ * qm Γ.G = qm Γ.G * e →
      (∀ a, e * qm (L.S a) = qm (L.S a) * e) →
      (∀ x ∈ Dlat Γ L, ∃ m : ℤ, qbil Γ.G (e *ᵥ qv x) (e *ᵥ qv x) = 2 * m) →
      0 < e.rank → e.rank < c → 8 ∣ e.rank →
      2 ^ (e.rank + 8 * r) ≤ 2 ^ (5 * c) * Nat.card (Set.range fun a => qm (L.S a) * e) ^ 8

/-- All character projections of `D` are even: `(e_χ x)² ∈ 2ℤ` for every `x ∈ D`, where
`e_χ = 2^{-r} charProj χ`; equivalently `2^(2r+1) ∣ (charProj χ x)²`. -/
def AllCharProjEven (Γ : GramData c) (L : LiftedAction Γ.G r) : Prop :=
  ∀ l : Fin r → ZMod 2, ∀ x ∈ Dlat Γ L,
    (2 ^ (2 * r + 1) : ℤ) ∣ charProj L.S l x ⬝ᵥ (Γ.G *ᵥ charProj L.S l x)

/-- **Theorem "forced failure of projected evenness" of K12, stated precisely (not proved
here).** At a charge-minimal counterexample some character projection of `D` is not even.
K12's proof uses the Gauss-sum classification of the binary discriminant forms, the uniqueness
of `E₈`, and K11's all-charge theorem for `E₈^{c/8}` (none formalized). -/
def ProjectionFailureClaim (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L) : Prop :=
  IsMinimalLCounterexample c r Γ L F → ¬ AllCharProjEven Γ L

/-- The precise sense in which "all character projections of `D` are even, if forced by strict
violation, would finish Statement L": if `ProjectionFailureClaim` holds and every
charge-minimal, rank-maximal counterexample has all character projections even, then
Statement L holds for every `c`. -/
theorem LHoldsAt_of_projectionFailure
    (hfail : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      ProjectionFailureClaim Γ L F)
    (heven : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → AllCharProjEven Γ L) (c : ℕ) : LHoldsAt c :=
  LHoldsAt_of_no_minimal_counterexample
    (fun c r Γ L F hm => hfail c r Γ L F hm (heven c r Γ L F hm)) c

end B905.LatticeL
