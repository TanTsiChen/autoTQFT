import B905L_R27_Code

/-!
# Round 26 (part 1): the combinatorics of the square classes on `F₂⁵`

Let `q : F₂⁵ → F₂` be a quadratic map with polar form `ε` (`QData`), and put
`U = {a | a 3 = a 4 = 0}`.  Suppose that every `a ∉ U` with `q a = 0` is in the radical of `ε`,
and that the three characters trivial on `U` annihilate the weight `gq q`
(`gq q 0 = 8`, `gq q u = -q u` on `U ∖ 0`, `gq q a = q a` off `U`).  Then (`comb2`) either
* `q` vanishes on `U`, `U` is orthogonal to `e₃, e₄`, `q e₃ = q e₄ = 1` and `ε(e₃, e₄) = 1`; or
* there are `h₀, …, h₃` such that `q` vanishes on their span `H`, `H ∩ U = ⟨h₀, h₁⟩`, and the
  `h i` are linearly independent.

`comb1` is the analogous (easier) selection when one nonzero `a₀ ∈ U` is to be avoided.
-/

open Matrix

namespace B905.LatticeL
namespace R26

open R20 R25

/-- The group `F₂⁵`. -/
abbrev V5 := Fin 5 → ZMod 2

/-- Coset representatives of `U` in `F₂⁵`, as the last two coordinates. -/
def wv : Fin 4 → ZMod 2 × ZMod 2 := ![(0, 0), (1, 0), (0, 1), (1, 1)]

/-- `(c, k) ↦ (c₀, c₁, c₂, wv k)`. -/
def emb5 (c : Fin 3 → ZMod 2) (k : Fin 4) : V5 := ![c 0, c 1, c 2, (wv k).1, (wv k).2]

/-- The first three coordinates. -/
def proj3 (z : V5) : Fin 3 → ZMod 2 := ![z 0, z 1, z 2]

/-- The coset index. -/
def keyOf (z : V5) : Fin 4 :=
  if z 3 = 0 then (if z 4 = 0 then 0 else 2) else (if z 4 = 0 then 1 else 3)

lemma emb5_proj : ∀ z : V5, emb5 (proj3 z) (keyOf z) = z := by decide

lemma keyOf_eq_zero : ∀ z : V5, keyOf z = 0 ↔ (z 3 = 0 ∧ z 4 = 0) := by decide

lemma emb5_bij : Function.Bijective (fun p : (Fin 3 → ZMod 2) × Fin 4 => emb5 p.1 p.2) := by
  constructor
  · rintro ⟨c, k⟩ ⟨c', k'⟩ h
    have h' : emb5 c k = emb5 c' k' := h
    revert c c' k k'
    decide
  · intro z
    exact ⟨(proj3 z, keyOf z), emb5_proj z⟩

lemma sum_V5 (f : V5 → ℤ) : ∑ a, f a = ∑ k : Fin 4, ∑ c : Fin 3 → ZMod 2, f (emb5 c k) := by
  rw [← (Equiv.ofBijective _ emb5_bij).sum_comp, Fintype.sum_prod_type, Finset.sum_comm]
  rfl

lemma emb5_transl : ∀ (c p : Fin 3 → ZMod 2) (k : Fin 4), emb5 (c + p) 0 + emb5 p k = emb5 c k := by
  decide

lemma emb5_zero_zero : emb5 0 0 = 0 := by decide

lemma emb5_ne_zero : ∀ (c : Fin 3 → ZMod 2) (k : Fin 4), emb5 c k = 0 → c = 0 ∧ k = 0 := by
  decide

lemma emb5_inU : ∀ (c : Fin 3 → ZMod 2) (k : Fin 4),
    ((emb5 c k) 3 = 0 ∧ (emb5 c k) 4 = 0) ↔ k = 0 := by decide

/-- The three nonzero characters trivial on `U`. -/
def l3v : V5 := ![0, 0, 0, 1, 0]
def l4v : V5 := ![0, 0, 0, 0, 1]
def l34v : V5 := ![0, 0, 0, 1, 1]

lemma chi_l3 : ∀ (c : Fin 3 → ZMod 2) (k : Fin 4), chi l3v (emb5 c k) = ![1, -1, 1, -1] k := by
  decide
lemma chi_l4 : ∀ (c : Fin 3 → ZMod 2) (k : Fin 4), chi l4v (emb5 c k) = ![1, 1, -1, -1] k := by
  decide
lemma chi_l34 : ∀ (c : Fin 3 → ZMod 2) (k : Fin 4), chi l34v (emb5 c k) = ![1, -1, -1, 1] k := by
  decide

/-- The weight attached to the square classes. -/
def gq (q : V5 → ZMod 2) (a : V5) : ℤ :=
  if a = 0 then 8 else if a 3 = 0 ∧ a 4 = 0 then -((q a).val : ℤ) else ((q a).val : ℤ)

/-- A quadratic map with its polar form. -/
structure QData (q : V5 → ZMod 2) (ε : V5 → V5 → ZMod 2) : Prop where
  q0 : q 0 = 0
  qa : ∀ a b, q (a + b) = q a + q b + ε a b
  el : ∀ a b c, ε (a + b) c = ε a c + ε b c
  ec : ∀ a b, ε a b = ε b a

/-- `∑ i, x i • h i` for `Fin 4`. -/
lemma lc_four (h : Fin 4 → V5) (x : Fin 4 → ZMod 2) :
    lc h x = x 0 • h 0 + x 1 • h 1 + x 2 • h 2 + x 3 • h 3 := by
  unfold lc; rw [Fin.sum_univ_four]

lemma lc_three (h : Fin 3 → V5) (x : Fin 3 → ZMod 2) :
    lc h x = x 0 • h 0 + x 1 • h 1 + x 2 • h 2 := by
  unfold lc; rw [Fin.sum_univ_three]

lemma zmod2_cases' (u : ZMod 2) : u = 0 ∨ u = 1 := by fin_cases u <;> simp

section
variable {q : V5 → ZMod 2} {ε : V5 → V5 → ZMod 2} (hQ : QData q ε)
include hQ

lemma QData.eps_zero (b : V5) : ε 0 b = 0 := by
  have h := hQ.el 0 0 b
  rw [add_zero] at h
  revert h; generalize ε 0 b = y; revert y; decide

/-- Elements of the radical on which `q` vanishes. -/
def Good (q : V5 → ZMod 2) (ε : V5 → V5 → ZMod 2) (a : V5) : Prop := q a = 0 ∧ ∀ b, ε a b = 0

lemma QData.good_zero : Good q ε 0 := ⟨hQ.q0, hQ.eps_zero⟩

lemma QData.good_add {a b : V5} (ha : Good q ε a) (hb : Good q ε b) : Good q ε (a + b) := by
  refine ⟨?_, fun c => ?_⟩
  · rw [hQ.qa, ha.1, hb.1, ha.2]; simp
  · rw [hQ.el, ha.2, hb.2, add_zero]

lemma QData.good_smul {a : V5} (ha : Good q ε a) (x : ZMod 2) : Good q ε (x • a) := by
  rcases zmod2_cases' x with rfl | rfl
  · rw [zero_smul]; exact hQ.good_zero
  · rw [one_smul]; exact ha

lemma QData.good_lc {s : ℕ} (h : Fin s → V5) (hh : ∀ i, Good q ε (h i)) (x : Fin s → ZMod 2) :
    Good q ε (lc h x) := by
  unfold lc
  exact Finset.sum_induction _ (Good q ε) (fun a b ha hb => hQ.good_add ha hb) hQ.good_zero
    (fun i _ => hQ.good_smul (hh i) (x i))

end

/-- The selection when the `F₂`-span of `h` misses one given nonzero `a₀ ∈ U`. -/
def hOf (a0 : V5) : Fin 4 → V5 :=
  if a0 2 ≠ 0 then ![Pi.single 0 1, Pi.single 1 1, Pi.single 3 1, Pi.single 4 1]
  else if a0 1 ≠ 0 then ![Pi.single 0 1, Pi.single 2 1, Pi.single 3 1, Pi.single 4 1]
  else ![Pi.single 1 1, Pi.single 2 1, Pi.single 3 1, Pi.single 4 1]

lemma hOf_spec : ∀ a0 : V5, a0 3 = 0 → a0 4 = 0 → a0 ≠ 0 → ∀ x : Fin 4 → ZMod 2,
    let y := x 0 • hOf a0 0 + x 1 • hOf a0 1 + x 2 • hOf a0 2 + x 3 • hOf a0 3
    y ≠ a0 ∧ ((y 3 = 0 ∧ y 4 = 0) ↔ (x 2 = 0 ∧ x 3 = 0)) ∧ (y = 0 → x = 0) := by
  decide

/-- **`comb1`.** -/
theorem comb1 (a0 : V5) (h3 : a0 3 = 0) (h4 : a0 4 = 0) (h0 : a0 ≠ 0) :
    ∃ h : Fin 4 → V5, (∀ x, lc h x ≠ a0) ∧
      (∀ x, ((lc h x) 3 = 0 ∧ (lc h x) 4 = 0) ↔ (x 2 = 0 ∧ x 3 = 0)) ∧
      (∀ x, lc h x = 0 → x = 0) := by
  refine ⟨hOf a0, fun x => ?_, fun x => ?_, fun x => ?_⟩ <;> rw [lc_four]
  · exact (hOf_spec a0 h3 h4 h0 x).1
  · exact (hOf_spec a0 h3 h4 h0 x).2.1
  · exact (hOf_spec a0 h3 h4 h0 x).2.2

/-! ### `comb2` -/

lemma k2_spec : ∀ kz : Fin 4, kz ≠ 0 →
    (if kz = 1 then (2 : Fin 4) else 1) ≠ 0 ∧ (if kz = 1 then (2 : Fin 4) else 1) ≠ kz := by
  decide

lemma coord_spec : ∀ kz k2 : Fin 4, kz ≠ 0 → k2 ≠ 0 → k2 ≠ kz → ∀ x2 x3 : ZMod 2,
    (x2 * (wv kz).1 + x3 * (wv k2).1 = 0 ∧ x2 * (wv kz).2 + x3 * (wv k2).2 = 0) ↔
      (x2 = 0 ∧ x3 = 0) := by
  decide

lemma pair_spec : ∀ c0 c1 : Fin 3 → ZMod 2, c0 ≠ 0 → c1 ≠ 0 → c1 ≠ c0 → ∀ x0 x1 : ZMod 2,
    x0 • c0 + x1 • c1 = 0 → x0 = 0 ∧ x1 = 0 := by
  decide

lemma emb5_smul_add : ∀ (c0 c1 : Fin 3 → ZMod 2) (x0 x1 : ZMod 2),
    x0 • emb5 c0 0 + x1 • emb5 c1 0 = emb5 (x0 • c0 + x1 • c1) 0 := by
  decide

lemma fin4_ext (x : Fin 4 → ZMod 2) (h0 : x 0 = 0) (h1 : x 1 = 0) (h2 : x 2 = 0) (h3 : x 3 = 0) :
    x = 0 := by
  funext i; fin_cases i <;> assumption

lemma val_cases (u : ZMod 2) : ((u.val : ℤ) = 0 ∧ u = 0) ∨ ((u.val : ℤ) = 1 ∧ u = 1) := by
  fin_cases u
  · left; exact ⟨rfl, rfl⟩
  · right; exact ⟨rfl, rfl⟩

section
variable {q : V5 → ZMod 2} {ε : V5 → V5 → ZMod 2}

/-- **`comb2`.** -/
theorem comb2 (hQ : QData q ε)
    (hrad : ∀ a, ¬ (a 3 = 0 ∧ a 4 = 0) → q a = 0 → ∀ b, ε a b = 0)
    (hs3 : ∑ a, chi l3v a * gq q a = 0) (hs4 : ∑ a, chi l4v a * gq q a = 0)
    (hs34 : ∑ a, chi l34v a * gq q a = 0) :
    ((∀ u : V5, u 3 = 0 → u 4 = 0 → q u = 0 ∧ ε (Pi.single 3 1) u = 0 ∧ ε (Pi.single 4 1) u = 0) ∧
      q (Pi.single 3 1) = 1 ∧ q (Pi.single 4 1) = 1 ∧ ε (Pi.single 3 1) (Pi.single 4 1) = 1) ∨
    ∃ h : Fin 4 → V5, (∀ x, q (lc h x) = 0) ∧
      (∀ x, ((lc h x) 3 = 0 ∧ (lc h x) 4 = 0) ↔ (x 2 = 0 ∧ x 3 = 0)) ∧
      (∀ x, lc h x = 0 → x = 0) := by
  classical
  set e3 : V5 := Pi.single 3 1
  set e4 : V5 := Pi.single 4 1
  by_cases hα : ∀ a : V5, ¬ (a 3 = 0 ∧ a 4 = 0) → q a = 1
  · -- every element off `U` has `q = 1`
    left
    have hn3 : ∀ u : V5, u 3 = 0 → u 4 = 0 → ¬ ((u + e3) 3 = 0 ∧ (u + e3) 4 = 0) := by
      intro u h3 h4 h; simp [e3, h3] at h
    have hn4 : ∀ u : V5, u 3 = 0 → u 4 = 0 → ¬ ((u + e4) 3 = 0 ∧ (u + e4) 4 = 0) := by
      intro u h3 h4 h; simp [e4, h3, h4] at h
    have hn34 : ∀ u : V5, u 3 = 0 → u 4 = 0 →
        ¬ ((u + (e3 + e4)) 3 = 0 ∧ (u + (e3 + e4)) 4 = 0) := by
      intro u h3 h4 h; simp [e3, e4, h3, h4] at h
    have q3 : q e3 = 1 := by
      have := hn3 0 rfl rfl; rw [zero_add] at this; exact hα _ this
    have q4 : q e4 = 1 := by
      have := hn4 0 rfl rfl; rw [zero_add] at this; exact hα _ this
    have q34 : q (e3 + e4) = 1 := by
      have := hn34 0 rfl rfl; rw [zero_add] at this; exact hα _ this
    have key : ∀ u : V5, u 3 = 0 → u 4 = 0 → q u = 0 ∧ ε e3 u = 0 ∧ ε e4 u = 0 := by
      intro u h3 h4
      have a3 := hQ.qa u e3
      have a4 := hQ.qa u e4
      have a34 := hQ.qa u (e3 + e4)
      rw [hα _ (hn3 u h3 h4), q3] at a3
      rw [hα _ (hn4 u h3 h4), q4] at a4
      rw [hα _ (hn34 u h3 h4), q34] at a34
      have hsplit : ε u (e3 + e4) = ε u e3 + ε u e4 := by
        rw [hQ.ec, hQ.el, hQ.ec e3, hQ.ec e4]
      rw [hsplit] at a34
      rw [hQ.ec e3, hQ.ec e4]
      revert a3 a4 a34
      generalize q u = x; generalize ε u e3 = y; generalize ε u e4 = w
      revert x y w; decide
    refine ⟨key, q3, q4, ?_⟩
    have := hQ.qa e3 e4
    rw [q3, q4, q34] at this
    revert this; generalize ε e3 e4 = y; revert y; decide
  · -- some `z ∉ U` has `q z = 0`
    right
    obtain ⟨z, hz'⟩ := not_forall.1 hα
    obtain ⟨hzU, hz1⟩ := Classical.not_imp.1 hz'
    have hz : q z = 0 := by rcases zmod2_cases' (q z) with h | h; exact h; exact absurd h hz1
    have hzr := hrad z hzU hz
    set kz := keyOf z with hkz
    set pz := proj3 z with hpz
    have hkz0 : kz ≠ 0 := fun h => hzU ((keyOf_eq_zero z).1 h)
    have hzE : emb5 pz kz = z := emb5_proj z
    -- the coset sums
    set s : Fin 4 → ℤ := fun k => ∑ c : Fin 3 → ZMod 2, gq q (emb5 c k) with hs
    have hsum : ∀ (l : V5) (w : Fin 4 → ℤ), (∀ c k, chi l (emb5 c k) = w k) →
        ∑ a, chi l a * gq q a = w 0 * s 0 + w 1 * s 1 + w 2 * s 2 + w 3 * s 3 := by
      intro l w hw
      rw [sum_V5, Fin.sum_univ_four]
      simp only [hw, ← Finset.mul_sum, hs]
    have e3' := hsum l3v _ chi_l3
    have e4' := hsum l4v _ chi_l4
    have e34' := hsum l34v _ chi_l34
    rw [hs3] at e3'; rw [hs4] at e4'; rw [hs34] at e34'
    simp only [show (![1, -1, 1, -1] : Fin 4 → ℤ) 0 = 1 from rfl,
      show (![1, -1, 1, -1] : Fin 4 → ℤ) 1 = -1 from rfl,
      show (![1, -1, 1, -1] : Fin 4 → ℤ) 2 = 1 from rfl,
      show (![1, -1, 1, -1] : Fin 4 → ℤ) 3 = -1 from rfl,
      show (![1, 1, -1, -1] : Fin 4 → ℤ) 0 = 1 from rfl,
      show (![1, 1, -1, -1] : Fin 4 → ℤ) 1 = 1 from rfl,
      show (![1, 1, -1, -1] : Fin 4 → ℤ) 2 = -1 from rfl,
      show (![1, 1, -1, -1] : Fin 4 → ℤ) 3 = -1 from rfl,
      show (![1, -1, -1, 1] : Fin 4 → ℤ) 0 = 1 from rfl,
      show (![1, -1, -1, 1] : Fin 4 → ℤ) 1 = -1 from rfl,
      show (![1, -1, -1, 1] : Fin 4 → ℤ) 2 = -1 from rfl,
      show (![1, -1, -1, 1] : Fin 4 → ℤ) 3 = 1 from rfl] at e3' e4' e34'
    have hsk : ∀ k, s k = s 0 := by
      intro k; fin_cases k
      · rfl
      · show s 1 = s 0; linarith
      · show s 2 = s 0; linarith
      · show s 3 = s 0; linarith
    -- the value `s 0 = 8 - P`
    set P : ℤ := ∑ c : Fin 3 → ZMod 2, ((q (emb5 c 0)).val : ℤ) with hP
    have hs0 : s 0 = 8 - P := by
      have : ∀ c : Fin 3 → ZMod 2, gq q (emb5 c 0) =
          (if c = 0 then 8 else 0) - ((q (emb5 c 0)).val : ℤ) := by
        intro c
        by_cases hc : c = 0
        · subst hc; rw [emb5_zero_zero, hQ.q0]; simp [gq]
        · have hne : emb5 c 0 ≠ 0 := fun h => hc (emb5_ne_zero c 0 h).1
          have hU : (emb5 c 0) 3 = 0 ∧ (emb5 c 0) 4 = 0 := (emb5_inU c 0).2 rfl
          simp [gq, hne, hU, hc]
      simp only [hs, this, Finset.sum_sub_distrib, Finset.sum_ite_eq', Finset.mem_univ, if_true]
      rw [hP]
    have hsk' : ∀ k, k ≠ 0 → s k = ∑ c : Fin 3 → ZMod 2, ((q (emb5 c k)).val : ℤ) := by
      intro k hk
      refine Finset.sum_congr rfl (fun c _ => ?_)
      have hne : emb5 c k ≠ 0 := fun h => hk (emb5_ne_zero c k h).2
      have hU : ¬ ((emb5 c k) 3 = 0 ∧ (emb5 c k) 4 = 0) := fun h => hk ((emb5_inU c k).1 h)
      simp [gq, hne, hU]
    -- translation by `z`
    have hqz : ∀ x, q (x + z) = q x := by
      intro x; rw [hQ.qa, hz, hQ.ec, hzr]; simp
    have hskz : s kz = P := by
      rw [hsk' kz hkz0]
      have : ∀ c : Fin 3 → ZMod 2, q (emb5 c kz) = q (emb5 (c + pz) 0) := by
        intro c
        rw [← emb5_transl c pz kz, hzE, hqz]
      simp only [this]
      exact Equiv.sum_comp (Equiv.addRight pz) (fun c => ((q (emb5 c 0)).val : ℤ))
    have hP4 : P = 4 := by have := hsk kz; rw [hskz, hs0] at this; linarith
    -- a second element with `q = 0` in another coset
    set k2 : Fin 4 := if kz = 1 then 2 else 1 with hk2
    obtain ⟨hk20, hk2z⟩ := k2_spec kz hkz0
    have hsk2 : ∑ c : Fin 3 → ZMod 2, ((q (emb5 c k2)).val : ℤ) = 4 := by
      rw [← hsk' k2 hk20, hsk k2, hs0, hP4]; norm_num
    obtain ⟨c2, hc2⟩ : ∃ c2, q (emb5 c2 k2) = 0 := by
      by_contra hcon
      push_neg at hcon
      have : ∀ c : Fin 3 → ZMod 2, ((q (emb5 c k2)).val : ℤ) = 1 := by
        intro c
        rcases val_cases (q (emb5 c k2)) with h | h
        · exact absurd h.2 (hcon c)
        · exact h.1
      simp only [this, Finset.sum_const, Finset.card_univ] at hsk2
      norm_num at hsk2
    set z2 := emb5 c2 k2 with hz2
    have hz2U : ¬ ((z2 3 = 0) ∧ z2 4 = 0) := fun h => hk20 ((emb5_inU c2 k2).1 h)
    have hgz : Good q ε z := ⟨hz, hzr⟩
    have hgz2 : Good q ε z2 := ⟨hc2, hrad z2 hz2U hc2⟩
    -- the zero set of `q` on `U`
    set T := Finset.univ.filter (fun c : Fin 3 → ZMod 2 => q (emb5 c 0) = 0) with hT
    have hcardT : T.card = 4 := by
      have h1 : P = ((Finset.univ.filter (fun c : Fin 3 → ZMod 2 => ¬ q (emb5 c 0) = 0)).card : ℤ) := by
        rw [Finset.card_filter, hP]
        push_cast
        refine Finset.sum_congr rfl (fun c _ => ?_)
        rcases val_cases (q (emb5 c 0)) with h | h
        · rw [h.1, h.2]; simp
        · rw [h.1, h.2]; simp
      have h2 : T.card + (Finset.univ.filter (fun c : Fin 3 → ZMod 2 => ¬ q (emb5 c 0) = 0)).card
          = 8 := by
        rw [hT, Finset.card_filter_add_card_filter_not, Finset.card_univ]
        simp [ZMod.card]
      rw [hP4] at h1
      have h1' : (Finset.univ.filter (fun c : Fin 3 → ZMod 2 => ¬ q (emb5 c 0) = 0)).card = 4 := by
        exact_mod_cast h1.symm
      omega
    have h0T : (0 : Fin 3 → ZMod 2) ∈ T := by
      simp [hT, emb5_zero_zero, hQ.q0]
    have hgT : ∀ c ∈ T, Good q ε (emb5 c 0) := by
      intro c hc
      have hc' : q (emb5 c 0) = 0 := (Finset.mem_filter.1 hc).2
      refine ⟨hc', fun b => ?_⟩
      have hnU : ¬ ((z + emb5 c 0) 3 = 0 ∧ (z + emb5 c 0) 4 = 0) := by
        have hu := (emb5_inU c 0).2 rfl
        intro h
        apply hzU
        simpa [hu.1, hu.2] using h
      have hq0 : q (z + emb5 c 0) = 0 := by rw [hQ.qa, hz, hc', hzr]; simp
      have := hrad _ hnU hq0 b
      rw [hQ.el, hzr, zero_add] at this
      exact this
    have hc1 : (T.erase 0).card = 3 := by rw [Finset.card_erase_of_mem h0T, hcardT]
    obtain ⟨c0, hc0⟩ : (T.erase 0).Nonempty := by
      rw [← Finset.card_pos, hc1]; norm_num
    have hc2' : ((T.erase 0).erase c0).card = 2 := by rw [Finset.card_erase_of_mem hc0, hc1]
    obtain ⟨c1, hc1m⟩ : ((T.erase 0).erase c0).Nonempty := by
      rw [← Finset.card_pos, hc2']; norm_num
    have hc1ne : c1 ≠ c0 := (Finset.mem_erase.1 hc1m).1
    have hc1T : c1 ∈ T.erase 0 := (Finset.mem_erase.1 hc1m).2
    have hc1z : c1 ≠ 0 := (Finset.mem_erase.1 hc1T).1
    have hc0z : c0 ≠ 0 := (Finset.mem_erase.1 hc0).1
    have hg0 := hgT c0 (Finset.mem_erase.1 hc0).2
    have hg1 := hgT c1 (Finset.mem_erase.1 hc1T).2
    set hv : Fin 4 → V5 := ![emb5 c0 0, emb5 c1 0, z, z2] with hhv
    have hv0 : hv 0 = emb5 c0 0 := rfl
    have hv1 : hv 1 = emb5 c1 0 := rfl
    have hv2 : hv 2 = z := rfl
    have hv3 : hv 3 = z2 := rfl
    refine ⟨hv, fun x => ?_, fun x => ?_, fun x hx => ?_⟩
    · refine (hQ.good_lc _ (fun i => ?_) x).1
      fin_cases i
      · exact hg0
      · exact hg1
      · exact hgz
      · exact hgz2
    · have hc3 : ∀ c : Fin 3 → ZMod 2, (emb5 c 0) 3 = 0 := fun c => ((emb5_inU c 0).2 rfl).1
      have hc4 : ∀ c : Fin 3 → ZMod 2, (emb5 c 0) 4 = 0 := fun c => ((emb5_inU c 0).2 rfl).2
      have hz3 : z 3 = (wv kz).1 := by rw [← hzE]; rfl
      have hz4 : z 4 = (wv kz).2 := by rw [← hzE]; rfl
      have h23 : z2 3 = (wv k2).1 := rfl
      have h24 : z2 4 = (wv k2).2 := rfl
      rw [lc_four, hv0, hv1, hv2, hv3]
      simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul,
        hc3, hc4, hz3, hz4, h23, h24, mul_zero, zero_add]
      exact coord_spec kz k2 hkz0 hk20 hk2z (x 2) (x 3)
    · have hx' := hx
      rw [lc_four, hv0, hv1, hv2, hv3] at hx'
      have hc3 : ∀ c : Fin 3 → ZMod 2, (emb5 c 0) 3 = 0 := fun c => ((emb5_inU c 0).2 rfl).1
      have hc4 : ∀ c : Fin 3 → ZMod 2, (emb5 c 0) 4 = 0 := fun c => ((emb5_inU c 0).2 rfl).2
      have hz3 : z 3 = (wv kz).1 := by rw [← hzE]; rfl
      have hz4 : z 4 = (wv kz).2 := by rw [← hzE]; rfl
      have h23 : z2 3 = (wv k2).1 := rfl
      have h24 : z2 4 = (wv k2).2 := rfl
      have e3x := congrFun hx' 3
      have e4x := congrFun hx' 4
      simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul,
        hc3, hc4, hz3, hz4, h23, h24, mul_zero, zero_add, Pi.zero_apply] at e3x e4x
      obtain ⟨hx2, hx3⟩ := (coord_spec kz k2 hkz0 hk20 hk2z (x 2) (x 3)).1 ⟨e3x, e4x⟩
      simp only [hx2, hx3, zero_smul, add_zero, emb5_smul_add] at hx'
      obtain ⟨hx0, hx1⟩ := pair_spec c0 c1 hc0z hc1z hc1ne (x 0) (x 1)
        (emb5_ne_zero _ 0 hx').1
      exact fin4_ext x hx0 hx1 hx2 hx3

end

end R26
end B905.LatticeL
