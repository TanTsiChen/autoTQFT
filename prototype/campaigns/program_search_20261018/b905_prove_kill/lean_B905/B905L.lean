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
`lattice_core_L_toral'` (all `S a = I`) and `lattice_core_L_of_small_image`
(`|image of S|^8 ≤ 2^c`). See `B905L_STATUS.md`. -/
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
