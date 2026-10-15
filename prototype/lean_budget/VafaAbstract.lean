import Mathlib

/-!
# The arithmetic part of Vafa's theorem

Abstract fusion data `N` with positive multiplicative weights `w`, and nonzero complex numbers
`θ` satisfying the "lantern" relations
`∏ₘ θₘ^{2 N_{is}^m N_{ms}^W + N_{ss}^m N_{im}^W} = (θ_W θ_i θ_s²)^{∑ₘ N_{is}^m N_{ms}^W}`
force every `θ s` to be a root of unity.

Proof: the additive version `∑ₘ aₘ yₘ = d (y_W + y_i + 2 y_s)` summed against the weights
`w_W` gives, for `G p = Y(e_s^{p+1}) / w_s^{p+1}` (`Y(x) = ∑ xₘ wₘ yₘ`), a constant second
difference; `G` is bounded by `∑ |y|`, so it is constant and `y_s = 0`. Hence `e_s` lies in the
`ℚ`-span of the relation vectors; clearing denominators gives `θ_s^D = 1`.
-/

open Finset

namespace VafaAbstract

variable {κ : Type*} [Fintype κ]

theorem affine_bounded {a b B : ℝ} (h : ∀ p : ℕ, |a + p * b| ≤ B) : b = 0 := by
  by_contra hb
  have hb' : 0 < |b| := abs_pos.mpr hb
  obtain ⟨p, hp⟩ := exists_nat_gt ((B + |a|) / |b|)
  have h1 := h p
  have h3 : B + |a| < p * |b| := by rwa [div_lt_iff₀ hb'] at hp
  have h2 : |(p : ℝ) * b| ≤ |a + p * b| + |a| := by
    calc |(p : ℝ) * b| = |(a + p * b) - a| := by ring_nf
      _ ≤ |a + p * b| + |a| := abs_sub _ _
  rw [abs_mul, abs_of_nonneg (Nat.cast_nonneg p)] at h2
  linarith

/-- Right multiplication by `e_s` on coefficient vectors. -/
def mulS (N : κ → κ → κ → ℕ) (s : κ) (x : κ → ℝ) : κ → ℝ := fun c => ∑ b, x b * (N b s c : ℝ)

/-- Weighted sum. -/
def Wv (w : κ → ℝ) (x : κ → ℝ) : ℝ := ∑ c, x c * w c

/-- Weighted sum against `y`. -/
def Yv (w y : κ → ℝ) (x : κ → ℝ) : ℝ := ∑ c, x c * w c * y c

theorem Wv_mulS (N : κ → κ → κ → ℕ) (w : κ → ℝ)
    (hmul : ∀ a b, w a * w b = ∑ c, (N a b c : ℝ) * w c) (s : κ) (x : κ → ℝ) :
    Wv w (mulS N s x) = w s * Wv w x := by
  simp only [Wv, mulS, sum_mul, mul_sum]
  rw [sum_comm]
  refine sum_congr rfl fun b _ => ?_
  have := hmul b s
  calc ∑ c, x b * (N b s c : ℝ) * w c = x b * ∑ c, (N b s c : ℝ) * w c := by
        rw [mul_sum]; exact sum_congr rfl fun c _ => by ring
    _ = _ := by rw [← this]; ring

theorem mulS_nonneg (N : κ → κ → κ → ℕ) (s : κ) {x : κ → ℝ} (hx : ∀ c, 0 ≤ x c) (c : κ) :
    0 ≤ mulS N s x c :=
  sum_nonneg fun b _ => mul_nonneg (hx b) (Nat.cast_nonneg _)

theorem abs_Yv_le (w y : κ → ℝ) (hw : ∀ a, 0 < w a) {x : κ → ℝ} (hx : ∀ c, 0 ≤ x c) :
    |Yv w y x| ≤ (∑ c, |y c|) * Wv w x := by
  simp only [Yv, Wv, mul_sum]
  refine (abs_sum_le_sum_abs _ _).trans (sum_le_sum fun c _ => ?_)
  rw [abs_mul, abs_of_nonneg (mul_nonneg (hx c) (hw c).le)]
  have : |y c| ≤ ∑ c, |y c| := single_le_sum (f := fun c => |y c|) (fun _ _ => abs_nonneg _)
    (mem_univ c)
  nlinarith [mul_nonneg (hx c) (hw c).le]

/-- The summed lantern relation. -/
theorem summed_relation [DecidableEq κ] (N : κ → κ → κ → ℕ) (w : κ → ℝ)
    (hmul : ∀ a b, w a * w b = ∑ c, (N a b c : ℝ) * w c) (y : κ → ℝ)
    (hrel : ∀ i s W, ∑ m, ((2 * (N i s m * N m s W) + N s s m * N i m W : ℕ) : ℝ) * y m =
      ((∑ m, N i s m * N m s W : ℕ) : ℝ) * (y W + y i + 2 * y s)) (s : κ) (x : κ → ℝ) :
    2 * w s * Yv w y (mulS N s x) + Wv w x * Yv w y (mulS N s (Pi.single s 1)) =
      Yv w y (mulS N s (mulS N s x)) + w s ^ 2 * (Yv w y x + 2 * y s * Wv w x) := by
  have hL : ∀ i, ∑ W, w W * ∑ m, ((2 * (N i s m * N m s W) + N s s m * N i m W : ℕ) : ℝ) * y m
      = 2 * w s * ∑ m, (N i s m : ℝ) * w m * y m + w i * ∑ m, (N s s m : ℝ) * w m * y m := by
    intro i
    simp only [mul_sum]
    rw [sum_comm, ← sum_add_distrib]
    refine sum_congr rfl fun m _ => ?_
    have e1 := hmul m s
    have e2 := hmul i m
    calc ∑ W, w W * (((2 * (N i s m * N m s W) + N s s m * N i m W : ℕ) : ℝ) * y m)
        = 2 * N i s m * y m * (∑ W, (N m s W : ℝ) * w W) +
            N s s m * y m * (∑ W, (N i m W : ℝ) * w W) := by
          rw [mul_sum, mul_sum, ← sum_add_distrib]
          refine sum_congr rfl fun W _ => ?_
          push_cast; ring
      _ = _ := by rw [← e1, ← e2]; ring
  have hR : ∀ i, ∑ W, w W * (((∑ m, N i s m * N m s W : ℕ) : ℝ) * (y W + y i + 2 * y s)) =
      ∑ W, (∑ m, (N i s m : ℝ) * N m s W) * w W * y W + (y i + 2 * y s) * w i * w s ^ 2 := by
    intro i
    have e : ∑ W, w W * ((∑ m, (N i s m : ℝ) * N m s W)) = w i * w s ^ 2 := by
      simp only [mul_sum]
      rw [sum_comm]
      calc ∑ m, ∑ W, w W * ((N i s m : ℝ) * N m s W)
          = ∑ m, (N i s m : ℝ) * (∑ W, (N m s W : ℝ) * w W) := by
            refine sum_congr rfl fun m _ => ?_
            rw [mul_sum]; exact sum_congr rfl fun W _ => by ring
        _ = ∑ m, (N i s m : ℝ) * w m * w s := by
            refine sum_congr rfl fun m _ => ?_
            rw [← hmul m s]; ring
        _ = w i * w s ^ 2 := by
            rw [← sum_mul, pow_two, ← mul_assoc, hmul i s]
    push_cast
    calc ∑ W, w W * ((∑ m, (N i s m : ℝ) * N m s W) * (y W + y i + 2 * y s))
        = ∑ W, (∑ m, (N i s m : ℝ) * N m s W) * w W * y W +
            (y i + 2 * y s) * ∑ W, w W * ((∑ m, (N i s m : ℝ) * N m s W)) := by
          rw [mul_sum, ← sum_add_distrib]
          exact sum_congr rfl fun W _ => by ring
      _ = _ := by rw [e]; ring
  have hYm : ∀ z : κ → ℝ, Yv w y (mulS N s z) = ∑ i, z i * ∑ m, (N i s m : ℝ) * w m * y m := by
    intro z
    simp only [Yv, mulS, sum_mul, mul_sum]
    rw [sum_comm]
    exact sum_congr rfl fun i _ => sum_congr rfl fun m _ => by ring
  have hes : Yv w y (mulS N s (Pi.single s 1)) = ∑ m, (N s s m : ℝ) * w m * y m := by
    rw [hYm]
    simp [Pi.single_apply]
  have hYmm : Yv w y (mulS N s (mulS N s x)) =
      ∑ i, x i * ∑ W, (∑ m, (N i s m : ℝ) * N m s W) * w W * y W := by
    calc Yv w y (mulS N s (mulS N s x))
        = ∑ W, ∑ m, ∑ i, x i * N i s m * N m s W * w W * y W := by
          simp only [Yv, mulS, sum_mul]
      _ = ∑ W, ∑ i, ∑ m, x i * N i s m * N m s W * w W * y W :=
          sum_congr rfl fun W _ => sum_comm
      _ = ∑ i, ∑ W, ∑ m, x i * N i s m * N m s W * w W * y W := sum_comm
      _ = _ := by
          refine sum_congr rfl fun i _ => ?_
          rw [mul_sum]
          refine sum_congr rfl fun W _ => ?_
          rw [sum_mul, sum_mul, mul_sum]
          exact sum_congr rfl fun m _ => by ring
  rw [hYm, hes, hYmm]
  simp only [Wv, Yv]
  have : ∀ i, x i * (2 * w s * ∑ m, (N i s m : ℝ) * w m * y m +
      w i * ∑ m, (N s s m : ℝ) * w m * y m) = x i *
      (∑ W, (∑ m, (N i s m : ℝ) * N m s W) * w W * y W + (y i + 2 * y s) * w i * w s ^ 2) :=
    fun i => by rw [← hL i, ← hR i]; congr 1; exact sum_congr rfl fun W _ => by rw [hrel i s W]
  calc 2 * w s * ∑ i, x i * ∑ m, (N i s m : ℝ) * w m * y m +
        (∑ c, x c * w c) * ∑ m, (N s s m : ℝ) * w m * y m
      = ∑ i, x i * (2 * w s * ∑ m, (N i s m : ℝ) * w m * y m +
          w i * ∑ m, (N s s m : ℝ) * w m * y m) := by
        rw [mul_sum, sum_mul, ← sum_add_distrib]
        exact sum_congr rfl fun i _ => by ring
    _ = ∑ i, x i * (∑ W, (∑ m, (N i s m : ℝ) * N m s W) * w W * y W +
          (y i + 2 * y s) * w i * w s ^ 2) := sum_congr rfl fun i _ => this i
    _ = _ := by
        rw [mul_add, show w s ^ 2 * ∑ c, x c * w c * y c + w s ^ 2 * (2 * y s * ∑ c, x c * w c)
            = ∑ c, (w s ^ 2 * (x c * w c * y c) + w s ^ 2 * (2 * y s * (x c * w c))) by
            rw [sum_add_distrib, mul_sum, mul_sum, mul_sum], ← sum_add_distrib]
        exact sum_congr rfl fun i _ => by ring

/-- **Additive Vafa**: a real solution of the additive lantern relations vanishes. -/
theorem additive_vanish [DecidableEq κ] (N : κ → κ → κ → ℕ) (w : κ → ℝ) (hw : ∀ a, 0 < w a)
    (hmul : ∀ a b, w a * w b = ∑ c, (N a b c : ℝ) * w c) (y : κ → ℝ)
    (hrel : ∀ i s W, ∑ m, ((2 * (N i s m * N m s W) + N s s m * N i m W : ℕ) : ℝ) * y m =
      ((∑ m, N i s m * N m s W : ℕ) : ℝ) * (y W + y i + 2 * y s)) (s : κ) : y s = 0 := by
  set t := w s with ht
  have htp : 0 < t := hw s
  let pw : ℕ → κ → ℝ := fun p => (mulS N s)^[p] (Pi.single s 1)
  have pw_succ : ∀ p, pw (p + 1) = mulS N s (pw p) := fun p =>
    Function.iterate_succ_apply' _ _ _
  have pw_nonneg : ∀ p c, 0 ≤ pw p c := by
    intro p
    induction p with
    | zero => intro c; simp only [pw, Function.iterate_zero, id]; by_cases h : c = s <;>
        simp [h]
    | succ p ih => intro c; rw [pw_succ]; exact mulS_nonneg N s ih c
  have pw_W : ∀ p, Wv w (pw p) = t ^ (p + 1) := by
    intro p
    induction p with
    | zero => simp [pw, Wv, Pi.single_apply, ht]
    | succ p ih => rw [pw_succ, Wv_mulS N w hmul, ih]; ring
  let G : ℕ → ℝ := fun p => Yv w y (pw p) / t ^ (p + 1)
  have hY : ∀ p, Yv w y (pw p) = G p * t ^ (p + 1) := fun p => by
    simp only [G]; field_simp
  have hG0 : G 0 = y s := by
    simp only [G, pw, Function.iterate_zero, id, Yv, Pi.single_apply]
    simp [ht]; exact mul_div_cancel_left₀ _ (hw s).ne'
  set B := ∑ c, |y c|
  have hGb : ∀ p, |G p| ≤ B := by
    intro p
    simp only [G]
    rw [abs_div, abs_of_pos (pow_pos htp _), div_le_iff₀ (pow_pos htp _), ← pw_W p]
    exact abs_Yv_le w y hw (pw_nonneg p)
  have hrec : ∀ p, G (p + 2) = 2 * G (p + 1) + G 1 - G p - 2 * y s := by
    intro p
    have h := summed_relation N w hmul y hrel s (pw p)
    rw [← pw_succ, ← pw_succ, pw_W, hY, hY, hY,
      show mulS N s (Pi.single s 1) = pw 1 from (pw_succ 0).symm, hY] at h
    have h2 : t ^ (p + 3) * (G (p + 2) - (2 * G (p + 1) + G 1 - G p - 2 * y s)) = 0 := by
      rw [← ht] at h; linear_combination (-1 : ℝ) * h
    rcases mul_eq_zero.mp h2 with h3 | h3
    · exact absurd h3 (pow_pos htp _).ne'
    · linarith
  set k := G 1 - 2 * y s
  have hD : ∀ p : ℕ, G (p + 1) - G p = (G 1 - G 0) + p * k := by
    intro p
    induction p with
    | zero => simp
    | succ p ih => rw [hrec]; push_cast; linarith
  have hk : k = 0 := by
    refine affine_bounded (a := G 1 - G 0) (B := 2 * B) fun p => ?_
    rw [← hD]
    have := hGb (p + 1); have := hGb p
    rw [abs_le] at *; constructor <;> linarith
  have hG : ∀ p : ℕ, G p = G 0 + p * (G 1 - G 0) := by
    intro p
    induction p with
    | zero => simp
    | succ p ih => have := hD p; rw [hk] at this; push_cast; linarith
  have hd : G 1 - G 0 = 0 := affine_bounded (a := G 0) (B := B) fun p => by rw [← hG]; exact hGb p
  have : k = - y s := by simp only [k]; linarith
  linarith

/-- The integer relation vector of the lantern relation at `(i, s, W)`. -/
def relVec [DecidableEq κ] (N : κ → κ → κ → ℕ) (j : κ × κ × κ) : κ → ℤ := fun m =>
  ((2 * (N j.1 j.2.1 m * N m j.2.1 j.2.2) + N j.2.1 j.2.1 m * N j.1 m j.2.2 : ℕ) : ℤ) -
    ((∑ m', N j.1 j.2.1 m' * N m' j.2.1 j.2.2 : ℕ) : ℤ) *
      ((if m = j.2.2 then 1 else 0) + (if m = j.1 then 1 else 0) +
        2 * (if m = j.2.1 then 1 else 0))

theorem single_mem_span [DecidableEq κ] (N : κ → κ → κ → ℕ) (w : κ → ℝ) (hw : ∀ a, 0 < w a)
    (hmul : ∀ a b, w a * w b = ∑ c, (N a b c : ℝ) * w c) (s : κ) :
    (Pi.single s 1 : κ → ℚ) ∈
      Submodule.span ℚ (Set.range fun j => fun m => (relVec N j m : ℚ)) := by
  by_contra hx
  obtain ⟨f, hf, hmap⟩ := Submodule.exists_dual_map_eq_bot_of_notMem hx inferInstance
  let y : κ → ℝ := fun m => (f (Pi.single m 1) : ℝ)
  have hf_apply : ∀ v : κ → ℚ, f v = ∑ m, v m * f (Pi.single m 1) := by
    intro v
    conv_lhs => rw [← Finset.univ_sum_single v]
    rw [map_sum]
    refine sum_congr rfl fun m _ => ?_
    rw [show Pi.single m (v m) = v m • (Pi.single m 1 : κ → ℚ) by
      ext k; by_cases h : k = m <;> simp [Pi.single_apply, h], map_smul, smul_eq_mul]
  have hzero : ∀ j, f (fun m => (relVec N j m : ℚ)) = 0 := by
    intro j
    have hmem : f (fun m => (relVec N j m : ℚ)) ∈ (Submodule.span ℚ
        (Set.range fun j => fun m => (relVec N j m : ℚ))).map f :=
      Submodule.mem_map_of_mem (Submodule.subset_span ⟨j, rfl⟩)
    rw [hmap] at hmem
    exact hmem
  have hrel : ∀ i s W, ∑ m, ((2 * (N i s m * N m s W) + N s s m * N i m W : ℕ) : ℝ) * y m =
      ((∑ m, N i s m * N m s W : ℕ) : ℝ) * (y W + y i + 2 * y s) := by
    intro i s W
    have h := hzero (i, s, W)
    rw [hf_apply] at h
    have h' := congrArg (fun q : ℚ => (q : ℝ)) h
    simp only [relVec, Rat.cast_sum, Rat.cast_mul, Rat.cast_zero] at h'
    simp only [y]
    have e : ∀ m, (((((2 * (N i s m * N m s W) + N s s m * N i m W : ℕ) : ℤ) -
        ((∑ m', N i s m' * N m' s W : ℕ) : ℤ) * ((if m = W then 1 else 0) +
          (if m = i then 1 else 0) + 2 * (if m = s then 1 else 0)) : ℤ) : ℚ) : ℝ) *
        ((f (Pi.single m 1) : ℚ) : ℝ) =
        ((2 * (N i s m * N m s W) + N s s m * N i m W : ℕ) : ℝ) * ((f (Pi.single m 1) : ℚ) : ℝ) -
        ((∑ m', N i s m' * N m' s W : ℕ) : ℝ) *
          ((if m = W then ((f (Pi.single m 1) : ℚ) : ℝ) else 0) +
            (if m = i then ((f (Pi.single m 1) : ℚ) : ℝ) else 0) +
            2 * (if m = s then ((f (Pi.single m 1) : ℚ) : ℝ) else 0)) := by
      intro m
      split_ifs <;> push_cast <;> ring
    rw [sum_congr rfl fun m _ => e m, sum_sub_distrib, ← mul_sum, sum_add_distrib,
      sum_add_distrib, ← mul_sum, sum_ite_eq', sum_ite_eq', sum_ite_eq'] at h'
    simp only [mem_univ, ite_true] at h'
    linarith
  have := additive_vanish N w hw hmul y hrel s
  simp only [y, Rat.cast_eq_zero] at this
  exact hf this

theorem zpow_sum_eq_prod {G : Type*} [CommGroup G] {J : Type*} (g : G) (t : Finset J)
    (f : J → ℤ) : g ^ (∑ j ∈ t, f j) = ∏ j ∈ t, g ^ f j := by
  classical
  induction t using Finset.induction_on with
  | empty => simp
  | @insert a t ha ih => rw [sum_insert ha, prod_insert ha, zpow_add, ih]

end VafaAbstract

open Finset VafaAbstract in
/-- **Arithmetic Vafa**: the lantern relations with positive multiplicative weights force
every `θ s` to be a root of unity. -/
theorem vafa_abstract {κ : Type*} [Fintype κ] [DecidableEq κ] (N : κ → κ → κ → ℕ)
    (w : κ → ℝ) (hw : ∀ a, 0 < w a) (hmul : ∀ a b, w a * w b = ∑ c, (N a b c : ℝ) * w c)
    (θ : κ → ℂ) (hθ0 : ∀ a, θ a ≠ 0)
    (hrel : ∀ i s W, (∏ m, θ m ^ (2 * (N i s m * N m s W) + N s s m * N i m W)) =
      (θ W * θ i * θ s ^ 2) ^ (∑ m, N i s m * N m s W)) :
    ∀ s, ∃ M : ℕ, M ≠ 0 ∧ θ s ^ M = 1 := by
  intro s
  obtain ⟨c, hc⟩ := (Submodule.mem_span_range_iff_exists_fun ℚ).mp
    (single_mem_span N w hw hmul s)
  let D : ℕ := ∏ j, (c j).den
  have hD : D ≠ 0 := prod_ne_zero_iff.mpr fun j _ => (c j).den_nz
  let z : κ × κ × κ → ℤ := fun j => (c j).num * ((D / (c j).den : ℕ) : ℤ)
  have hz : ∀ j, (z j : ℚ) = c j * D := by
    intro j
    have hdvd : (c j).den ∣ D := dvd_prod_of_mem _ (mem_univ j)
    simp only [z, Int.cast_mul, Int.cast_natCast]
    rw [Nat.cast_div hdvd (by exact_mod_cast (c j).den_nz)]
    conv_rhs => rw [← Rat.num_div_den (c j)]
    field_simp
  have hcomb : ∀ m, (D : ℤ) * (if m = s then 1 else 0) = ∑ j, z j * relVec N j m := by
    intro m
    have h1 := congrFun hc m
    simp only [Finset.sum_apply, Pi.smul_apply, smul_eq_mul] at h1
    have : ((D : ℤ) * (if m = s then 1 else 0) : ℚ) = ((∑ j, z j * relVec N j m : ℤ) : ℚ) := by
      push_cast
      simp only [hz]
      rw [Pi.single_apply] at h1
      rw [← h1, mul_sum]
      exact sum_congr rfl fun j _ => by ring
    exact_mod_cast this
  let u : κ → ℂˣ := fun m => Units.mk0 (θ m) (hθ0 m)
  have hrelU : ∀ j, ∏ m, u m ^ relVec N j m = 1 := by
    rintro ⟨i, s', W⟩
    have h := hrel i s' W
    set d := ∑ m, N i s' m * N m s' W
    have hU : ∏ m, u m ^ (2 * (N i s' m * N m s' W) + N s' s' m * N i m W) =
        (u W * u i * u s' ^ 2) ^ d := by
      ext; push_cast [u]; exact h
    simp only [relVec]
    have e : ∀ m, u m ^ ((((2 * (N i s' m * N m s' W) + N s' s' m * N i m W : ℕ) : ℤ)) -
        (d : ℤ) * ((if m = W then 1 else 0) + (if m = i then 1 else 0) +
          2 * (if m = s' then 1 else 0))) =
        u m ^ (2 * (N i s' m * N m s' W) + N s' s' m * N i m W) *
          (((if m = W then u m else 1) * (if m = i then u m else 1) *
            (if m = s' then u m else 1) ^ 2) ^ d)⁻¹ := by
      intro m
      rw [zpow_sub, zpow_natCast, mul_comm (d : ℤ), zpow_mul, zpow_natCast]
      congr 2
      have hite : ∀ (p : Prop) [Decidable p], u m ^ (if p then (1 : ℤ) else 0) =
          if p then u m else 1 := by
        intro p _; split_ifs <;> simp
      rw [zpow_add, zpow_add, mul_comm (2 : ℤ), zpow_mul, hite, hite, hite, zpow_two, pow_two]
    rw [prod_congr rfl fun m _ => e m, prod_mul_distrib, prod_inv_distrib, hU, prod_pow,
      prod_mul_distrib, prod_mul_distrib, prod_pow, prod_ite_eq', prod_ite_eq', prod_ite_eq']
    simp
  refine ⟨D, hD, ?_⟩
  have key : u s ^ (D : ℤ) = 1 := by
    calc u s ^ (D : ℤ) = ∏ m, u m ^ ((D : ℤ) * (if m = s then 1 else 0)) := by
          rw [prod_eq_single s (fun b _ hb => by simp [hb]) (by simp)]
          simp
      _ = ∏ m, ∏ j, (u m ^ relVec N j m) ^ z j := by
          refine prod_congr rfl fun m _ => ?_
          rw [hcomb, zpow_sum_eq_prod]
          exact prod_congr rfl fun j _ => by rw [← zpow_mul, mul_comm]
      _ = ∏ j, (∏ m, u m ^ relVec N j m) ^ z j := by
          rw [prod_comm]
          exact prod_congr rfl fun j _ => prod_zpow _ _ _
      _ = 1 := by simp [hrelU]
  have := congrArg (fun v : ℂˣ => (v : ℂ)) key
  simpa [u] using this
