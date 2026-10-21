import B905L_R43

/-!
# Round 44: the type function of the diagonal model is cubic

In the diagonal model `Q₈ⁿ` an element is a pair `g = (x, m)` with `x : Fin n → V4` (the image in
`Q₈ⁿ / {±1}ⁿ = V4ⁿ`, via the section `(p, q) ↦ i^p j^q`) and a sign vector `m : Fin n → 𝔽₂`; the
product is `(x, m) · (y, m') = (x + y, m + m' + betV x y)`.

The *type* of `g` modulo `8` is `T g = Σᵢ t(gᵢ)` with `t(1) = 0`, `t(-1) = 4` and `t(q) = 1` for
`q` of order `4`.  When `4 ∣ |supp x|` this is `4 · typN x m` (`TM_eq_cast4_typN`), so `T g = 0`
is exactly the type-zero condition of Rounds 40–43.

Main results.
* `alt4_tq` (per coordinate, kernel-checked on all `8⁴` quadruples): for `q₁, …, q₄ ∈ Q₈` the
  alternating sum of `t` over the `16` ordered sub-products equals `4 · dt(u₁,u₃) dt(u₂,u₄)`.
* `alt4_TM`: in `Q₈ⁿ` the alternating sum of `T` over the `16` ordered sub-products of
  `g₁, …, g₄` equals `4 · ⟨om x₁ x₃, om x₂ x₄⟩`.  Hence it vanishes as soon as the polar vectors
  are mutually orthogonal (e.g. all lie in a self-dual code): **the type is a cubic function**.
* `TM_eq_zero_of_le_three` (the three-generator reduction): for a list of generators whose polar
  vectors are mutually orthogonal, if `T` vanishes on every ordered product of at most three
  generators (sub-lists of length `≤ 3`), then `T` vanishes on every ordered product of
  generators.  `typN_eq_zero_of_le_three` is the same statement for `typN` (assuming the support
  weights are divisible by `4`).
* `type_not_quadratic` (Round 43) shows that "at most two" would not suffice.
-/

open Finset
open B905.R40 B905.R43

namespace B905.R44

/-! ## Part 1: one coordinate -/

/-- An element of `Q₈`, encoded as `(u, s)` with `u ∈ V4` and a sign bit (`i^p j^q (-1)^s`). -/
abbrev Q8c := V4 × ZMod 2

/-- The product of `Q₈` in this encoding. -/
def qm (g h : Q8c) : Q8c := (g.1 + h.1, g.2 + h.2 + bet g.1 h.1)

/-- The type contribution of one coordinate, modulo `8`: `0` for `1`, `4` for `-1`, `1` for an
element of order `4`. -/
def tq (u : V4) (s : ZMod 2) : ZMod 8 := if u = 0 then (if s = 0 then 0 else 4) else 1

/-- The additive map `𝔽₂ → ℤ/8`, `a ↦ 4a`. -/
def cast4 : ZMod 2 →+ ZMod 8 where
  toFun a := if a = 0 then 0 else 4
  map_zero' := rfl
  map_add' := by decide

lemma cast4_apply (a : ZMod 2) : cast4 a = if a = 0 then 0 else 4 := rfl

lemma cast4_eq_zero_iff (a : ZMod 2) : cast4 a = 0 ↔ a = 0 := by revert a; decide

lemma cast4_natCast (k : ℕ) : cast4 (k : ZMod 2) = 4 * (k : ZMod 8) := by
  obtain ⟨q, rfl | rfl⟩ : ∃ q, k = 2 * q ∨ k = 2 * q + 1 := ⟨k / 2, by omega⟩
  · rw [show ((2 * q : ℕ) : ZMod 2) = 0 by
      rw [Nat.cast_mul]; rw [show ((2 : ℕ) : ZMod 2) = 0 from rfl, zero_mul]]
    rw [map_zero]; push_cast
    rw [show (4 : ZMod 8) * (2 * q) = 8 * q by ring, show (8 : ZMod 8) = 0 from rfl, zero_mul]
  · rw [show ((2 * q + 1 : ℕ) : ZMod 2) = 1 by
      push_cast; rw [show (2 : ZMod 2) = 0 from rfl, zero_mul, zero_add]]
    rw [cast4_apply, if_neg (by decide)]; push_cast
    rw [show (4 : ZMod 8) * (2 * q + 1) = 8 * q + 4 by ring, show (8 : ZMod 8) = 0 from rfl,
      zero_mul, zero_add]

/-- The alternating sum of `f` over the `16` ordered sub-products of `a, b, c, d`
(the fourth finite difference). -/
def alt4 {M : Type*} (mul : M → M → M) (one : M) (f : M → ZMod 8) (a b c d : M) : ZMod 8 :=
  f one - f a - f b - f c - f d + f (mul a b) + f (mul a c) + f (mul a d) + f (mul b c)
  + f (mul b d) + f (mul c d) - f (mul (mul a b) c) - f (mul (mul a b) d)
  - f (mul (mul a c) d) - f (mul (mul b c) d) + f (mul (mul (mul a b) c) d)

set_option maxRecDepth 100000 in
/-- **Per-coordinate identity** (all `8⁴` quadruples, kernel-checked): the fourth finite
difference of `t` on `Q₈` is `4 · dt(u₁,u₃) · dt(u₂,u₄)`. -/
theorem alt4_tq (a b c d : Q8c) :
    alt4 qm (0, 0) (fun g => tq g.1 g.2) a b c d = cast4 (dt a.1 c.1 * dt b.1 d.1) := by
  revert a b c d; decide +kernel

/-! ## Part 2: the model `Q₈ⁿ` -/

variable {n : ℕ}

/-- Elements of the diagonal model `Q₈ⁿ`. -/
abbrev Model (n : ℕ) := (Fin n → V4) × (Fin n → ZMod 2)

/-- The product of the model. -/
def mulM (g h : Model n) : Model n := (g.1 + h.1, g.2 + h.2 + betV g.1 h.1)

/-- The identity of the model. -/
def oneM : Model n := (0, 0)

/-- The type modulo `8`. -/
def TM (g : Model n) : ZMod 8 := ∑ i, tq (g.1 i) (g.2 i)

lemma mulM_apply (g h : Model n) (i : Fin n) :
    ((mulM g h).1 i, (mulM g h).2 i) = qm (g.1 i, g.2 i) (h.1 i, h.2 i) := rfl

lemma oneM_mulM (g : Model n) : mulM oneM g = g := by
  have hb : betV (0 : Fin n → V4) g.1 = 0 := by
    funext i; simp [betV, bet]
  simp only [mulM, oneM, zero_add, hb, add_zero]

/-- **The model identity**: the fourth finite difference of the type is
`4 · ⟨om x₁ x₃, om x₂ x₄⟩`. -/
theorem alt4_TM (a b c d : Model n) :
    alt4 mulM oneM TM a b c d = cast4 (om a.1 c.1 ⬝ᵥ om b.1 d.1) := by
  have key : alt4 mulM oneM TM a b c d =
      ∑ i, alt4 qm (0, 0) (fun g => tq g.1 g.2) (a.1 i, a.2 i) (b.1 i, b.2 i) (c.1 i, c.2 i)
        (d.1 i, d.2 i) := by
    simp only [alt4, TM, Finset.sum_add_distrib, Finset.sum_sub_distrib]
    rfl
  rw [key]
  simp only [alt4_tq, dotProduct, map_sum]
  rfl

/-- If the polar vectors are orthogonal, the fourth finite difference of the type vanishes:
**the type is a cubic function**. -/
theorem alt4_TM_eq_zero (a b c d : Model n) (h : om a.1 c.1 ⬝ᵥ om b.1 d.1 = 0) :
    alt4 mulM oneM TM a b c d = 0 := by
  rw [alt4_TM, h, map_zero]

/-! ## Part 3: the three-generator reduction -/

/-- The ordered product of a list of model elements. -/
def prodL (l : List (Model n)) : Model n := l.foldl mulM oneM

lemma prodL_append (l l' : List (Model n)) :
    prodL (l ++ l') = l'.foldl mulM (prodL l) := by
  simp [prodL, List.foldl_append]

lemma prodL_singleton (g : Model n) : prodL [g] = g := by
  simp [prodL, oneM_mulM]

/-- **Three-generator reduction.**  Let `gens` be a list of model elements whose polar vectors
are mutually orthogonal (`om` of any two ordered sub-products is orthogonal to `om` of any two
others).  If the type vanishes on every ordered product of at most three generators, it vanishes
on every ordered product of generators. -/
theorem TM_eq_zero_of_le_three (gens : List (Model n))
    (horth : ∀ l₁ l₂ l₃ l₄ : List (Model n), l₁.Sublist gens → l₂.Sublist gens →
      l₃.Sublist gens → l₄.Sublist gens →
      om (prodL l₁).1 (prodL l₃).1 ⬝ᵥ om (prodL l₂).1 (prodL l₄).1 = 0)
    (h3 : ∀ l : List (Model n), l.Sublist gens → l.length ≤ 3 → TM (prodL l) = 0) :
    ∀ l : List (Model n), l.Sublist gens → TM (prodL l) = 0 := by
  intro l
  induction hlen : l.length using Nat.strong_induction_on generalizing l with
  | _ N ih =>
    intro hl
    by_cases hN : N ≤ 3
    · exact h3 l hl (hlen ▸ hN)
    · -- split off the last three generators
      obtain ⟨l', b, c, d, rfl⟩ : ∃ l' b c d, l = l' ++ [b, c, d] := by
        have h3' : 3 ≤ l.length := by omega
        refine ⟨l.take (l.length - 3), l[l.length - 3], l[l.length - 2], l[l.length - 1], ?_⟩
        apply List.ext_getElem
        · simp; omega
        · intro i h1 h2
          simp only [List.length_append, List.length_take, List.length_cons, List.length_nil]
            at h2
          by_cases hi : i < l.length - 3
          · rw [List.getElem_append_left (by simp; omega)]
            simp
          · rw [List.getElem_append_right (by simp; omega)]
            simp only [List.length_take]
            have : i - min (l.length - 3) l.length = 0 ∨ i - min (l.length - 3) l.length = 1 ∨
                i - min (l.length - 3) l.length = 2 := by omega
            rcases this with h | h | h <;> simp only [h] <;> simp <;> congr 1 <;> omega
      have hl'len : l'.length + 3 = N := by simp at hlen; omega
      -- the sub-lists used below
      have sub : ∀ (u : List (Model n)), u.Sublist [b, c, d] → (l' ++ u).Sublist gens :=
        fun u hu => (List.Sublist.append (List.Sublist.refl l') hu).trans hl
      have sub0 : ∀ (u : List (Model n)), u.Sublist [b, c, d] → u.Sublist gens :=
        fun u hu => (hu.trans (List.sublist_append_right l' _)).trans hl
      have IH1 : ∀ u : List (Model n), u.Sublist [b, c, d] → u.length < 3 →
          TM (prodL (l' ++ u)) = 0 := by
        intro u hu hlt
        exact ih _ (by rw [← hl'len]; simp; omega) _ rfl (sub u hu)
      have IH0 : ∀ u : List (Model n), u.Sublist [b, c, d] → TM (prodL u) = 0 := by
        intro u hu
        exact ih _ (by have := hu.length_le; simp at this; omega) _ rfl (sub0 u hu)
      -- the fourth difference with `h₁ = prodL l'`, `b`, `c`, `d`
      have hzero := alt4_TM_eq_zero (prodL l') b c d (by
        have := horth l' [b] [c] [d] (List.sublist_append_left l' _ |>.trans hl)
          (sub0 [b] (by simp)) (sub0 [c] (by simp)) (sub0 [d] (by simp))
        simpa [prodL_singleton] using this)
      have e1 : ∀ x : Model n, prodL (l' ++ [x]) = mulM (prodL l') x := fun x => by
        rw [prodL_append]; rfl
      have e2 : ∀ x y : Model n, prodL (l' ++ [x, y]) = mulM (mulM (prodL l') x) y :=
        fun x y => by rw [prodL_append]; rfl
      have e3 : prodL (l' ++ [b, c, d]) = mulM (mulM (mulM (prodL l') b) c) d := by
        rw [prodL_append]; rfl
      have f1 : ∀ x : Model n, prodL [x] = x := prodL_singleton
      have f2 : ∀ x y : Model n, prodL [x, y] = mulM x y := fun x y => by
        simp [prodL, oneM_mulM]
      have f3 : prodL [b, c, d] = mulM (mulM b c) d := by simp [prodL, oneM_mulM]
      simp only [alt4] at hzero
      have t0 : TM (oneM : Model n) = 0 := by simpa [prodL] using IH0 [] (by simp)
      have tb := IH0 [b] (by simp); have tc := IH0 [c] (by simp); have td := IH0 [d] (by simp)
      have tbc := IH0 [b, c] (by simp); have tbd := IH0 [b, d] (by simp)
      have tcd := IH0 [c, d] (by simp); have tbcd := IH0 [b, c, d] (by simp)
      have ta := IH1 [] (by simp) (by simp)
      have tab := IH1 [b] (by simp) (by simp); have tac := IH1 [c] (by simp) (by simp)
      have tad := IH1 [d] (by simp) (by simp)
      have tabc := IH1 [b, c] (by simp) (by simp); have tabd := IH1 [b, d] (by simp) (by simp)
      have tacd := IH1 [c, d] (by simp) (by simp)
      rw [List.append_nil] at ta
      rw [e1] at tab tac tad
      rw [e2] at tabc tabd tacd
      rw [f1] at tb tc td
      rw [f2] at tbc tbd tcd
      rw [f3] at tbcd
      rw [e3]
      rw [t0, ta, tb, tc, td, tab, tac, tad, tbc, tbd, tcd, tabc, tabd, tacd, tbcd] at hzero
      linear_combination hzero

/-! ## Part 4: the link with `typN` -/

lemma tq_eq (u : V4) (s : ZMod 2) :
    tq u s = (if u = 0 then 0 else 1) + cast4 ((1 + qv u) * s) := by
  revert u s; decide

lemma wt_sv_eq (x : Fin n → V4) : wt (sv x) = (univ.filter (fun i => x i ≠ 0)).card := by
  unfold wt
  congr 1
  ext i
  simp only [mem_filter, mem_univ, true_and, ne_eq]
  exact not_congr (sv_apply_eq_zero_iff x i)

/-- When `4 ∣ |supp x|`, the type modulo `8` is `4 · typN`. -/
theorem TM_eq_cast4_typN (g : Model n) (h4 : 4 ∣ wt (sv g.1)) :
    TM g = cast4 (typN g.1 g.2) := by
  unfold TM typN
  simp only [tq_eq, Finset.sum_add_distrib, map_add, map_sum]
  congr 1
  · rw [cast4_natCast]
    obtain ⟨k, hk⟩ := h4
    rw [hk, Nat.mul_div_cancel_left _ (by norm_num)]
    rw [show (∑ i, (if g.1 i = 0 then (0 : ZMod 8) else 1)) =
        ((univ.filter (fun i => g.1 i ≠ 0)).card : ZMod 8) by
      rw [Finset.card_filter]; push_cast
      exact Finset.sum_congr rfl fun i _ => by by_cases h : g.1 i = 0 <;> simp [h]]
    rw [← wt_sv_eq, hk]; push_cast; ring

/-- **Three-generator reduction for `typN`.**  If all ordered products of generators have support
weight divisible by `4` and mutually orthogonal polar vectors, then `typN` vanishes on all of them
as soon as it vanishes on those of at most three generators. -/
theorem typN_eq_zero_of_le_three (gens : List (Model n))
    (h4 : ∀ l : List (Model n), l.Sublist gens → 4 ∣ wt (sv (prodL l).1))
    (horth : ∀ l₁ l₂ l₃ l₄ : List (Model n), l₁.Sublist gens → l₂.Sublist gens →
      l₃.Sublist gens → l₄.Sublist gens →
      om (prodL l₁).1 (prodL l₃).1 ⬝ᵥ om (prodL l₂).1 (prodL l₄).1 = 0)
    (h3 : ∀ l : List (Model n), l.Sublist gens → l.length ≤ 3 →
      typN (prodL l).1 (prodL l).2 = 0) :
    ∀ l : List (Model n), l.Sublist gens → typN (prodL l).1 (prodL l).2 = 0 := by
  intro l hl
  have := TM_eq_zero_of_le_three gens horth (fun l' hl' hlen => by
    rw [TM_eq_cast4_typN _ (h4 l' hl'), h3 l' hl' hlen, map_zero]) l hl
  rwa [TM_eq_cast4_typN _ (h4 l hl), cast4_eq_zero_iff] at this

end B905.R44
