import B905L_R15_E8Sixteen

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 16 (part 2): toral elements can always be adjoined up to the full fixed space

For a lifted action `L` of rank `r`, write `K = {a | S_a = 1}` (the toral kernel) and
`rowFix L` for the common row-fixed space of the isometries mod 2.  Round 15 proved
`2^r ≤ |rowFix L| · |image|` (`two_pow_le_rowFix_mul_image`).

Here we prove that this bound is **attained** for every image that occurs at all:

* `extendAction`: if `v ∈ rowFix L` is not the toral vector of any toral element, there is a
  lifted action of rank `r + 1` with the same isometries, whose toral vectors are those of `L`
  together with `v`.  The new phases are `t'_{(a,ε)} = 2 t_a + ε 2^{r+1} v` in `ℤ/2^{r+2}`; the
  cocycle equations hold because `v S_g ≡ v (mod 2)`.  No condition on the lifts is involved:
  a toral element commutes with *every* lift of every `S_g` as soon as `v` is fixed mod 2.
* `exists_full_toral`: for every lifted action `L` there is a lifted action `L'` with the same
  image `{S_a}` and `2^{r'} = |rowFix L| · |image|`.
* `E8RankBound_iff`: `E8RankBound` holds iff every lifted action on a rank-8 even unimodular
  lattice satisfies `|rowFix L| · |image| ≤ 2^9`, i.e. `b + dim rowFix ≤ 9`.

Consequently the constraint that has to be proved for images of rank `b ≥ 5` is a constraint on
*which images occur*: an image with `b + dim rowFix ≥ 10` must not be the image of any lifted
action.  It cannot come from toral elements failing to commute with lifts.
-/

open Matrix

namespace B905.LatticeL
namespace R16

open K11 R13 R15

variable {c r : ℕ} {G : Matrix (Fin c) (Fin c) ℤ}

/-! ### The doubling map `ℤ/2^{r+1} → ℤ/2^{r+2}` -/

/-- `k ↦ 2k` on `ℤ`, as an additive map to `ℤ/2^{r+2}`. -/
def dblZ (r : ℕ) : ℤ →+ ZMod (2 ^ (r + 1 + 1)) :=
  AddMonoidHom.mk' (fun k => 2 * (k : ZMod (2 ^ (r + 1 + 1)))) (by intro a b; push_cast; ring)

lemma dblZ_apply (k : ℤ) : dblZ r k = 2 * (k : ZMod (2 ^ (r + 1 + 1))) := rfl

/-- The doubling map `x ↦ 2x`, `ℤ/2^{r+1} → ℤ/2^{r+2}`. -/
def dbl (r : ℕ) : ZMod (2 ^ (r + 1)) →+ ZMod (2 ^ (r + 1 + 1)) :=
  ZMod.lift (2 ^ (r + 1)) ⟨dblZ r, by
    rw [dblZ_apply]
    have h : (2 : ZMod (2 ^ (r + 1 + 1))) * (((2 ^ (r + 1) : ℕ) : ℤ) : ZMod (2 ^ (r + 1 + 1))) =
        ((2 ^ (r + 1 + 1) : ℕ) : ZMod (2 ^ (r + 1 + 1))) := by push_cast; ring
    rw [h, ZMod.natCast_self]⟩

lemma dbl_intCast (k : ℤ) : dbl r (k : ZMod (2 ^ (r + 1))) = 2 * (k : ZMod (2 ^ (r + 1 + 1))) := by
  rw [dbl, ZMod.lift_coe, dblZ_apply]

lemma dbl_mul_intCast (x : ZMod (2 ^ (r + 1))) (k : ℤ) :
    dbl r (x * (k : ZMod (2 ^ (r + 1)))) = dbl r x * (k : ZMod (2 ^ (r + 1 + 1))) := by
  rw [mul_comm, ← zsmul_eq_mul, map_zsmul, zsmul_eq_mul, mul_comm]

lemma dbl_two_pow_mul (n : ℕ) :
    dbl r ((2 ^ r : ZMod (2 ^ (r + 1))) * (n : ZMod (2 ^ (r + 1)))) =
      (2 ^ (r + 1) : ZMod (2 ^ (r + 1 + 1))) * (n : ZMod (2 ^ (r + 1 + 1))) := by
  have h : (2 ^ r : ZMod (2 ^ (r + 1))) * (n : ZMod (2 ^ (r + 1))) =
      (((2 ^ r * n : ℕ) : ℤ) : ZMod (2 ^ (r + 1))) := by push_cast; ring
  rw [h, dbl_intCast]; push_cast; ring

lemma dbl_injective : Function.Injective (dbl r) := by
  rw [injective_iff_map_eq_zero]
  intro x hx
  have hxv : x = (((x.val : ℕ) : ℤ) : ZMod (2 ^ (r + 1))) := by
    rw [Int.cast_natCast, ZMod.natCast_zmod_val]
  rw [hxv, dbl_intCast] at hx
  have h2 : ((2 * x.val : ℕ) : ZMod (2 ^ (r + 1 + 1))) = 0 := by push_cast at hx ⊢; exact hx
  rw [ZMod.natCast_eq_zero_iff] at h2
  have h3 : 2 ^ (r + 1) ∣ x.val := by
    rw [pow_succ, mul_comm] at h2
    exact Nat.dvd_of_mul_dvd_mul_left (by norm_num) h2
  rw [hxv]
  have : ((x.val : ℕ) : ZMod (2 ^ (r + 1))) = 0 := (ZMod.natCast_eq_zero_iff _ _).2 h3
  rw [Int.cast_natCast, this]

/-- `2^{r+1} m` in `ℤ/2^{r+2}` only depends on `m mod 2`. -/
lemma two_pow_succ_mul_congr (m n : ℤ) (h : (m : ZMod 2) = n) :
    (2 ^ (r + 1) : ZMod (2 ^ (r + 1 + 1))) * (m : ZMod (2 ^ (r + 1 + 1))) =
      2 ^ (r + 1) * (n : ZMod (2 ^ (r + 1 + 1))) :=
  (half_mul_intCast_eq_iff (r := r + 1) m n).2 h

/-! ### The extended action -/

/-- The phases of the extension: `t'_{a'} = 2 t_{init a'} + a'_last · 2^{r+1} v`. -/
def extT (L : LiftedAction G r) (v : Fin c → ZMod 2) (a : Fin (r + 1) → ZMod 2) :
    Fin c → ZMod (2 ^ (r + 1 + 1)) := fun i =>
  dbl r (L.t (Fin.init a) i) +
    2 ^ (r + 1) * ((((a (Fin.last r)).val * (v i).val : ℕ)) : ZMod (2 ^ (r + 1 + 1)))

lemma init_add (a b : Fin (r + 1) → ZMod 2) : Fin.init (a + b) = Fin.init a + Fin.init b := rfl

lemma init_zero : Fin.init (0 : Fin (r + 1) → ZMod 2) = 0 := rfl

lemma zmod2_natCast_val (u : ZMod 2) : ((u.val : ℕ) : ZMod 2) = u := ZMod.natCast_zmod_val u

/-- **Adjoining a fixed vector as a new toral element.** -/
def extendAction (L : LiftedAction G r) (v : Fin c → ZMod 2) (hv : v ∈ rowFix L)
    (hnew : ∀ a, L.S a = 1 → toralVec L a ≠ v) : LiftedAction G (r + 1) where
  S := fun a => L.S (Fin.init a)
  t := extT L v
  S_zero := by rw [init_zero, L.S_zero]
  t_zero := by
    funext i
    simp only [extT, init_zero, L.t_zero, Pi.zero_apply, map_zero, ZMod.val_zero, zero_mul,
      Nat.cast_zero, mul_zero, add_zero]
  isometry := fun a => L.isometry _
  S_add := fun a b => by rw [init_add, L.S_add]
  cocycle := by
    intro a b i
    have hfix := (mem_rowFix L v).1 hv (Fin.init b)
    have hvi : ∑ j, v j * ((L.S (Fin.init b) j i : ℤ) : ZMod 2) = v i := by
      have := congrFun hfix i
      simpa [vecMul, dotProduct, redZ2] using this
    simp only [extT]
    rw [init_add, L.cocycle, map_add, map_add, map_sum, dbl_two_pow_mul]
    simp only [dbl_mul_intCast]
    -- the toral bookkeeping
    have key : (2 ^ (r + 1) : ZMod (2 ^ (r + 1 + 1))) *
        ((((a + b) (Fin.last r)).val * (v i).val : ℕ) : ZMod (2 ^ (r + 1 + 1))) =
      2 ^ (r + 1) * ((((b (Fin.last r)).val * (v i).val : ℕ) +
        ∑ j, (((a (Fin.last r)).val * (v j).val : ℕ) : ℤ) * L.S (Fin.init b) j i : ℤ) :
          ZMod (2 ^ (r + 1 + 1))) := by
      have e := two_pow_succ_mul_congr (r := r)
        ((((a + b) (Fin.last r)).val * (v i).val : ℕ) : ℤ)
        ((((b (Fin.last r)).val * (v i).val : ℕ) : ℤ) +
          ∑ j, (((a (Fin.last r)).val * (v j).val : ℕ) : ℤ) * L.S (Fin.init b) j i) (by
          push_cast
          simp only [zmod2_natCast_val, Pi.add_apply]
          have hs : ∑ j, a (Fin.last r) * v j * ((L.S (Fin.init b) j i : ℤ) : ZMod 2) =
              a (Fin.last r) * v i := by
            rw [← hvi, Finset.mul_sum]
            exact Finset.sum_congr rfl (fun j _ => by ring)
          rw [hs]; ring)
      rw [← e]; push_cast; rfl
    rw [key]
    push_cast
    have hs : ∑ x, (dbl r (L.t (Fin.init a) x) + 2 ^ (r + 1) *
        ((((a (Fin.last r)).val : ℕ) : ZMod (2 ^ (r + 1 + 1))) *
          (((v x).val : ℕ) : ZMod (2 ^ (r + 1 + 1))))) *
        ((L.S (Fin.init b) x i : ℤ) : ZMod (2 ^ (r + 1 + 1))) =
        ∑ x, dbl r (L.t (Fin.init a) x) * ((L.S (Fin.init b) x i : ℤ) : ZMod (2 ^ (r + 1 + 1))) +
        2 ^ (r + 1) * ∑ x, (((a (Fin.last r)).val : ℕ) : ZMod (2 ^ (r + 1 + 1))) *
          (((v x).val : ℕ) : ZMod (2 ^ (r + 1 + 1))) *
          ((L.S (Fin.init b) x i : ℤ) : ZMod (2 ^ (r + 1 + 1))) := by
      rw [Finset.mul_sum, ← Finset.sum_add_distrib]
      exact Finset.sum_congr rfl (fun x _ => by ring)
    rw [hs]
    ring
  faithful := by
    intro a hS ht
    have hS' : L.S (Fin.init a) = 1 := hS
    have hrecon : a = Fin.snoc (Fin.init a) (a (Fin.last r)) := (Fin.snoc_init_self a).symm
    rcases R15.zmod2_cases (a (Fin.last r)) with h0 | h1
    · have hti : L.t (Fin.init a) = 0 := by
        funext i
        have := congrFun ht i
        simp only [extT, h0, ZMod.val_zero, zero_mul, Nat.cast_zero, mul_zero, add_zero,
          Pi.zero_apply] at this
        exact dbl_injective (by rw [this, Pi.zero_apply, map_zero])
      have hinit := L.faithful _ hS' hti
      rw [hrecon, hinit, h0]
      funext k
      refine Fin.lastCases ?_ (fun j => ?_) k
      · simp
      · simp
    · exfalso
      apply hnew _ hS'
      funext j
      have := congrFun ht j
      simp only [extT, h1, Pi.zero_apply] at this
      rw [t_eq_toral L _ hS' j] at this
      set n := (L.t (Fin.init a) j).val / 2 ^ r with hn
      have e1 : (2 ^ r : ZMod (2 ^ (r + 1))) * (((n : ℕ) : ℤ) : ZMod (2 ^ (r + 1))) =
          2 ^ r * ((n : ℕ) : ZMod (2 ^ (r + 1))) := by push_cast; ring
      rw [e1, dbl_two_pow_mul] at this
      have e2 : (2 ^ (r + 1) : ZMod (2 ^ (r + 1 + 1))) * ((n : ℕ) : ZMod (2 ^ (r + 1 + 1))) +
          2 ^ (r + 1) * (((1 : ZMod 2).val * (v j).val : ℕ) : ZMod (2 ^ (r + 1 + 1))) =
          2 ^ (r + 1) * (((n + (v j).val : ℕ) : ℤ) : ZMod (2 ^ (r + 1 + 1))) := by
        rw [ZMod.val_one, one_mul]; push_cast; ring
      rw [e2] at this
      have e3 := (half_mul_intCast_eq_iff (r := r + 1) (((n + (v j).val : ℕ) : ℤ)) 0).1
        (by rw [this, Int.cast_zero, mul_zero])
      push_cast at e3
      rw [zmod2_natCast_val] at e3
      show (((n : ℕ) : ℤ) : ZMod 2) = v j
      rw [Int.cast_natCast]
      have h2 : (2 : ZMod 2) = 0 := by decide
      linear_combination e3 - v j * h2

lemma extendAction_S (L : LiftedAction G r) (v : Fin c → ZMod 2) (hv : v ∈ rowFix L)
    (hnew : ∀ a, L.S a = 1 → toralVec L a ≠ v) (a : Fin (r + 1) → ZMod 2) :
    (extendAction L v hv hnew).S a = L.S (Fin.init a) := rfl

lemma extendAction_range (L : LiftedAction G r) (v : Fin c → ZMod 2) (hv : v ∈ rowFix L)
    (hnew : ∀ a, L.S a = 1 → toralVec L a ≠ v) :
    Set.range (extendAction L v hv hnew).S = Set.range L.S := by
  ext M
  constructor
  · rintro ⟨a, rfl⟩; exact ⟨Fin.init a, rfl⟩
  · rintro ⟨a, rfl⟩
    exact ⟨Fin.snoc a 0, by rw [extendAction_S, Fin.init_snoc]⟩

lemma rowFix_eq_of_range {r' : ℕ} (L : LiftedAction G r) (L' : LiftedAction G r')
    (h : Set.range L'.S = Set.range L.S) : rowFix L' = rowFix L := by
  ext v
  rw [mem_rowFix, mem_rowFix]
  constructor
  · intro hv g
    obtain ⟨g', hg'⟩ : L.S g ∈ Set.range L'.S := h ▸ ⟨g, rfl⟩
    rw [← hg']; exact hv g'
  · intro hv g'
    obtain ⟨g, hg⟩ : L'.S g' ∈ Set.range L.S := h ▸ ⟨g', rfl⟩
    rw [← hg]; exact hv g

lemma card_kernel_pos (L : LiftedAction G r) : 0 < Nat.card {a // L.S a = 1} :=
  Nat.card_pos_iff.2 ⟨⟨⟨0, L.S_zero⟩⟩, inferInstance⟩

lemma card_range_pos (L : LiftedAction G r) : 0 < Nat.card (Set.range L.S) :=
  Nat.card_pos_iff.2 ⟨⟨⟨L.S 0, 0, rfl⟩⟩, Set.finite_range _ |>.to_subtype⟩

/-- If the toral kernel is smaller than the fixed space, some fixed vector is new. -/
lemma exists_new_vec (L : LiftedAction G r)
    (hlt : Nat.card {a // L.S a = 1} < Nat.card (rowFix L)) :
    ∃ v ∈ rowFix L, ∀ a, L.S a = 1 → toralVec L a ≠ v := by
  by_contra hcon
  push_neg at hcon
  apply absurd hlt
  apply not_lt.2
  refine Nat.card_le_card_of_surjective
    (fun a => ⟨toralVec L a.1, (mem_rowFix L _).2 (fun g => toralVec_fixed L a.1 g a.2)⟩) ?_
  intro w
  obtain ⟨a, ha, hav⟩ := hcon w.1 w.2
  exact ⟨⟨a, ha⟩, Subtype.ext hav⟩

/-- **The bound `2^r ≤ |rowFix| · |image|` is attained for every image.** -/
theorem exists_full_toral (L : LiftedAction G r) :
    ∃ (r' : ℕ) (L' : LiftedAction G r'), Set.range L'.S = Set.range L.S ∧
      2 ^ r' = Nat.card (rowFix L) * Nat.card (Set.range L.S) := by
  suffices h : ∀ (n r : ℕ) (L : LiftedAction G r),
      Nat.card (rowFix L) - Nat.card {a // L.S a = 1} = n →
      ∃ (r' : ℕ) (L' : LiftedAction G r'), Set.range L'.S = Set.range L.S ∧
        2 ^ r' = Nat.card (rowFix L) * Nat.card (Set.range L.S) from h _ r L rfl
  intro n
  induction n using Nat.strong_induction_on with
  | _ n ih =>
    intro r L hn
    have hle := toral_card_le_rowFix L
    rcases hle.lt_or_eq with hlt | heq
    · obtain ⟨v, hv, hnew⟩ := exists_new_vec L hlt
      set L' := extendAction L v hv hnew
      have hrange := extendAction_range L v hv hnew
      have hrow := rowFix_eq_of_range L L' hrange
      have hk : Nat.card {a // L'.S a = 1} = 2 * Nat.card {a // L.S a = 1} := by
        have h1 := card_eq_kernel_mul_image L
        have h2 := card_eq_kernel_mul_image L'
        rw [hrange] at h2
        have hpos := card_range_pos L
        rw [pow_succ] at h2
        rw [h1] at h2
        have : Nat.card {a // L'.S a = 1} * Nat.card (Set.range L.S) =
            (2 * Nat.card {a // L.S a = 1}) * Nat.card (Set.range L.S) := by rw [← h2]; ring
        exact Nat.eq_of_mul_eq_mul_right hpos this
      have hpos := card_kernel_pos L
      have hlt' : Nat.card (rowFix L') - Nat.card {a // L'.S a = 1} < n := by
        rw [hrow, hk, ← hn]; omega
      obtain ⟨r'', L'', h1, h2⟩ := ih _ hlt' (r + 1) L' rfl
      refine ⟨r'', L'', h1.trans hrange, ?_⟩
      rw [h2, hrow, hrange]
    · refine ⟨r, L, rfl, ?_⟩
      rw [card_eq_kernel_mul_image L, heq]

/-- **`E8RankBound` is a statement about which images occur.**  It is equivalent to
`|rowFix L| · |image| ≤ 2^9`, i.e. `b + dim rowFix ≤ 9`, for every lifted action on a rank-8
even unimodular lattice. -/
theorem E8RankBound_iff : R14.E8RankBound ↔ ∀ (r : ℕ) (Γ : GramData 8) (L : LiftedAction Γ.G r),
    Nat.card (rowFix L) * Nat.card (Set.range L.S) ≤ 2 ^ 9 := by
  constructor
  · intro hB r Γ L
    obtain ⟨r', L', -, h⟩ := exists_full_toral L
    have := hB r' Γ ⟨L'⟩
    rw [← h]
    exact Nat.pow_le_pow_right (by norm_num) this
  · intro h r Γ ⟨L⟩
    have h1 := two_pow_le_rowFix_mul_image L
    have h2 := h r Γ L
    exact (Nat.pow_le_pow_iff_right (by norm_num)).1 (h1.trans h2)

/-- The same equivalence restricted to the open case, images with more than 16 elements. -/
theorem E8RankBound_of_large_image_fix
    (h : ∀ (r : ℕ) (Γ : GramData 8) (L : LiftedAction Γ.G r), 16 < Nat.card (Set.range L.S) →
      Nat.card (rowFix L) * Nat.card (Set.range L.S) ≤ 2 ^ 9) : R14.E8RankBound := by
  apply E8RankBound_of_large_image
  intro r Γ L hL
  have h1 := two_pow_le_rowFix_mul_image L
  exact (Nat.pow_le_pow_iff_right (by norm_num)).1 (h1.trans (h r Γ L hL))

end R16
end B905.LatticeL
