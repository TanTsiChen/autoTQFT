import B905L_R68_Cubic


/-!
# Round 70, front A: the same-class triple cannot occur

Setting: a type-zero lifted action (`∀ a ≠ 0, TypeZero F a`), toral lattice
`M = {x : redHom Γ x ∈ R39.toralSub L}`. Two vectors are *in the same class* when their sum lies
in `M`.

* **`no_congruent_negators`** (the core): let `x` be an odd vector (`⟨x, x⟩ ≢ 0 mod 4`) fixed by
  `S_b` and `S_c`, and let `n, n'` be congruent to `x` modulo `M` with `S_b n = −n`, `S_c n = n`,
  `S_c n' = −n'`. This is impossible. Proof: the R65 bit lemma gives `b_b(x) = 1` (pair `x, n`),
  `b_c(x) = 1` (pair `x, n'`) and `b_{b+c}(x) = 1` (pair `x, n`, since `S_{b+c} n = −n`), which
  contradicts the additivity `b_{b+c}(x) ≡ b_b(x) + b_c(x) (mod 2)` (R64 `bit_add`).
* **`triple_same_class_false`**: three elements `a, b, c` with pairwise disjoint moved pieces
  (`TrivOnMinus`) and vectors `n_a, n_b, n_c` negated by `a`, `b`, `c` respectively, `n_a` odd,
  `n_a + n_b ∈ M`, `n_a + n_c ∈ M`: impossible, at **every** deficiency. In particular three
  elements acting as `−1` on disjoint rank-2 frame pieces (`S_a = s_{r₁} s_{r₂}`, ...) whose roots
  lie in one odd class do not exist (`triple_frame_same_class_false`), and the requested
  "`δ ≥ 3`" form (`triple_same_class_defect`) holds because its hypotheses are contradictory.
* `bit_eq_zero_of_congruent_fixed`, `bit_eq_one_of_congruent_neg`: the bit of an odd vector `x`
  of a class with respect to an element fixing `x` is the character of any congruent eigenvector
  `x'` (provided some element fixing `x` negates `x'`).
-/

open Matrix

namespace B905.LatticeL
namespace R70

open K11 R61 R63 R64 R65

variable {c r : ℕ}

section Core

variable (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)

lemma S_add_apply (a b : Fin r → ZMod 2) (x : Fin c → ℤ) :
    L.S (a + b) *ᵥ x = L.S a *ᵥ (L.S b *ᵥ x) := by
  rw [L.S_add, ← mulVec_mulVec]

/-- **Two congruent negators are impossible.** If `x` is odd and fixed by `S_b`, `S_c`, and
`n, n'` are congruent to `x` modulo `M` with `S_b n = −n`, `S_c n = n`, `S_c n' = −n'`, then
`False`. -/
theorem no_congruent_negators (hT : ∀ a, a ≠ 0 → TypeZero F a) (b c' : Fin r → ZMod 2)
    (x n n' : Fin c → ℤ) (hx4 : ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x))
    (hxb : L.S b *ᵥ x = x) (hxc : L.S c' *ᵥ x = x)
    (hn : redHom Γ (x + n) ∈ R39.toralSub L) (hn' : redHom Γ (x + n') ∈ R39.toralSub L)
    (hnb : L.S b *ᵥ n = -n) (hnc : L.S c' *ᵥ n = n) (hn'c : L.S c' *ᵥ n' = -n') : False := by
  have h1 := bit_one_of_congruent_pair Γ L F hT b x n hn hx4 hxb hnb
  have h2 := bit_one_of_congruent_pair Γ L F hT c' x n' hn' hx4 hxc hn'c
  have hxbc : L.S (b + c') *ᵥ x = x := by rw [S_add_apply, hxc, hxb]
  have hnbc : L.S (b + c') *ᵥ n = -n := by rw [S_add_apply, hnc, hnb]
  have h3 := bit_one_of_congruent_pair Γ L F hT (b + c') x n hn hx4 hxbc hnbc
  obtain ⟨j, hj⟩ := bit_add Γ L b c' x hxb hxc
  rw [h1, h2, h3] at hj
  omega

/-- **The same-class triple is impossible.** Let `a, b, c` have pairwise disjoint moved pieces
and let `n_a, n_b, n_c` be vectors negated by `S_a`, `S_b`, `S_c`, with `n_a` odd and
`n_a + n_b`, `n_a + n_c ∈ M` (the three pieces meet one class). Then `False`, at every
deficiency. -/
theorem triple_same_class_false (hT : ∀ a, a ≠ 0 → TypeZero F a) (a b c' : Fin r → ZMod 2)
    (hab : TrivOnMinus L a b) (hac : TrivOnMinus L a c') (hbc : TrivOnMinus L b c')
    (na nb nc : Fin c → ℤ) (hna : L.S a *ᵥ na = -na) (hnb : L.S b *ᵥ nb = -nb)
    (hnc : L.S c' *ᵥ nc = -nc) (hodd : ¬ (4 : ℤ) ∣ na ⬝ᵥ (Γ.G *ᵥ na))
    (hmab : redHom Γ (na + nb) ∈ R39.toralSub L) (hmac : redHom Γ (na + nc) ∈ R39.toralSub L) :
    False :=
  no_congruent_negators Γ L F hT b c' na nb nc hodd (hab na hna) (hac na hna) hmab hmac hnb
    (hbc nb hnb) hnc

/-- The **frame reflection product** `x ↦ x − ⟨x, r₁⟩ r₁ − ⟨x, r₂⟩ r₂` (the isometry `s_{r₁} s_{r₂}`
for orthogonal roots `r₁, r₂`): `−1` on the rank-2 piece `ℤ r₁ + ℤ r₂`, `+1` on its orthogonal
complement. -/
def frameRefl (r1 r2 x : Fin c → ℤ) : Fin c → ℤ :=
  x - (x ⬝ᵥ (Γ.G *ᵥ r1)) • r1 - (x ⬝ᵥ (Γ.G *ᵥ r2)) • r2

/-- **Three elements acting as `−1` on disjoint rank-2 frame pieces of one odd class do not
exist.** Six pairwise orthogonal roots `r₁, …, r₆` (`rt 0, …, rt 5`), pieces `{r₁, r₂}`,
`{r₃, r₄}`, `{r₅, r₆}`; `S_b = s_{r₃} s_{r₄}`, `S_c = s_{r₅} s_{r₆}`; the roots `r₁, r₃, r₅` (one
from each piece) in one class modulo `M`. Then `False`. (The element `a` with
`S_a = s_{r₁} s_{r₂}` is not needed: the contradiction only uses `b`, `c` and the odd root `r₁`
of the first piece.) -/
theorem triple_frame_same_class_false (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (b c' : Fin r → ZMod 2) (rt : Fin 6 → Fin c → ℤ)
    (hnorm : ∀ i, rt i ⬝ᵥ (Γ.G *ᵥ rt i) = 2)
    (horth : ∀ i j, i ≠ j → rt i ⬝ᵥ (Γ.G *ᵥ rt j) = 0)
    (hSb : ∀ x, L.S b *ᵥ x = frameRefl Γ (rt 2) (rt 3) x)
    (hSc : ∀ x, L.S c' *ᵥ x = frameRefl Γ (rt 4) (rt 5) x)
    (h13 : redHom Γ (rt 0 + rt 2) ∈ R39.toralSub L)
    (h15 : redHom Γ (rt 0 + rt 4) ∈ R39.toralSub L) : False := by
  have fix : ∀ i p q : Fin 6, i ≠ p → i ≠ q → frameRefl Γ (rt p) (rt q) (rt i) = rt i := by
    intro i p q hp hq
    simp [frameRefl, horth i p hp, horth i q hq]
  have neg1 : ∀ p q : Fin 6, p ≠ q → frameRefl Γ (rt p) (rt q) (rt p) = -rt p := by
    intro p q hpq
    simp only [frameRefl, hnorm p, horth p q hpq, zero_smul, sub_zero]
    rw [two_smul]; abel
  refine no_congruent_negators Γ L F hT b c' (rt 0) (rt 2) (rt 4) ?_ ?_ ?_ h13 h15 ?_ ?_ ?_
  · rw [hnorm 0]; norm_num
  · rw [hSb]; exact fix 0 2 3 (by decide) (by decide)
  · rw [hSc]; exact fix 0 4 5 (by decide) (by decide)
  · rw [hSb]; exact neg1 2 3 (by decide)
  · rw [hSc]; exact fix 2 4 5 (by decide) (by decide)
  · rw [hSc]; exact neg1 4 5 (by decide)

/-- **The requested `δ ≥ 3` form.** Three elements acting as `−1` on disjoint rank-2 frame
pieces whose roots lie in one odd class force `c/2 − k ≥ 3` (`|K| = 2^k`). This holds
because the configuration does not exist at all (`triple_frame_same_class_false`); the
conclusion is obtained from the contradiction. -/
theorem triple_same_class_defect (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (b c' : Fin r → ZMod 2) (rt : Fin 6 → Fin c → ℤ)
    (hnorm : ∀ i, rt i ⬝ᵥ (Γ.G *ᵥ rt i) = 2)
    (horth : ∀ i j, i ≠ j → rt i ⬝ᵥ (Γ.G *ᵥ rt j) = 0)
    (hSb : ∀ x, L.S b *ᵥ x = frameRefl Γ (rt 2) (rt 3) x)
    (hSc : ∀ x, L.S c' *ᵥ x = frameRefl Γ (rt 4) (rt 5) x)
    (h13 : redHom Γ (rt 0 + rt 2) ∈ R39.toralSub L)
    (h15 : redHom Γ (rt 0 + rt 4) ∈ R39.toralSub L) :
    ∀ k : ℕ, Nat.card {a // L.S a = 1} = 2 ^ k → 3 ≤ c / 2 - k := fun _ _ =>
  (triple_frame_same_class_false Γ L F hT b c' rt hnorm horth hSb hSc h13 h15).elim

/-! ### The bit of a class vector is the character of a congruent eigenvector -/

/-- If `x` (odd) and `x'` are congruent modulo `M`, `a` fixes both and some `a'` fixes `x` and
negates `x'`, then `b_a(x) = 0`. -/
theorem bit_eq_zero_of_congruent_fixed (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (a a' : Fin r → ZMod 2) (x x' : Fin c → ℤ) (hx4 : ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x))
    (hxx' : redHom Γ (x + x') ∈ R39.toralSub L)
    (hax : L.S a *ᵥ x = x) (hax' : L.S a *ᵥ x' = x')
    (ha'x : L.S a' *ᵥ x = x) (ha'x' : L.S a' *ᵥ x' = -x') :
    R13.bitOf (phase L a x) = 0 := by
  have h1 := bit_one_of_congruent_pair Γ L F hT a' x x' hxx' hx4 ha'x ha'x'
  have hs : L.S (a + a') *ᵥ x = x := by rw [S_add_apply, ha'x, hax]
  have hs' : L.S (a + a') *ᵥ x' = -x' := by rw [S_add_apply, ha'x', mulVec_neg, hax']
  have h2 := bit_one_of_congruent_pair Γ L F hT (a + a') x x' hxx' hx4 hs hs'
  obtain ⟨j, hj⟩ := bit_add Γ L a a' x hax ha'x
  rw [h1, h2] at hj
  rcases bitOf_cases' (phase L a x) with h | h
  · exact h
  · rw [h] at hj; omega

/-- If `x` (odd) and `x'` are congruent modulo `M`, `S_a x = x` and `S_a x' = −x'`, then
`b_a(x) = 1` (R65 `bit_one_of_congruent_pair`, restated). -/
theorem bit_eq_one_of_congruent_neg (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (a : Fin r → ZMod 2) (x x' : Fin c → ℤ) (hx4 : ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x))
    (hxx' : redHom Γ (x + x') ∈ R39.toralSub L)
    (hax : L.S a *ᵥ x = x) (hax' : L.S a *ᵥ x' = -x') :
    R13.bitOf (phase L a x) = 1 :=
  bit_one_of_congruent_pair Γ L F hT a x x' hxx' hx4 hax hax'

end Core

end R70
end B905.LatticeL
