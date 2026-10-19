import B905L_R13_Trace

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 13 (part 3): the 240 roots of `E8`

`rootE8` is the explicit set of the 240 roots of the Cartan matrix `E8` (vectors `x ∈ ℤ⁸` with
`xᵀ E8 x = 2`), stored in packed form (`R0P`, eight base-16 digits with offset 8 per root).
`mem_rootE8` proves that this list is complete: in the frame coordinates `m = e8Tableᵀ x` of
Round 12 a root has `m·m = 4`, so `m = ±2eₙ` or `m ∈ {−1,0,1}⁸`, and `2x = T₂ m` for the
explicit integral matrix `T₂ = 2 (e8Tableᵀ)⁻¹`; the finitely many candidates are checked by
`decide`.
-/

open Matrix

namespace B905.LatticeL
namespace R13

/-- Decode `k` base-16 digits (offset `8`). -/
def unpack : ℕ → ℕ → List ℤ
  | 0, _ => []
  | k + 1, n => (((n % 16 : ℕ) : ℤ) - 8) :: unpack k (n / 16)

/-- The 240 roots of `E8` in the basis of simple roots, packed. -/
def R0P : List ℕ := [
  1698899030, 1967334486, 1984111702, 1985160278, 1985225814, 1985229910, 1985230166, 1985229926,
  1985230182, 1985234278, 1985299814, 1986348390, 2003125606, 2271561062, 1985230167, 1985230183,
  1985234279, 1985299815, 1986348391, 2003125607, 2271561063, 1985234535, 1985300071, 1986348647,
  2003125863, 2271561319, 1985304167, 1986352743, 2003129959, 2271565415, 1986418279, 2003195495,
  2271630951, 2004244071, 2272679527, 2289456743, 1985304183, 1986352759, 2003129975, 2271565431,
  1986418295, 2003195511, 2271630967, 2004244087, 2272679543, 2289456759, 1986422391, 2003199607,
  2271635063, 2004248183, 2272683639, 2289460855, 2004313719, 2272749175, 2289526391, 2290574967,
  1986422647, 2003199863, 2271635319, 2004248439, 2272683895, 2289461111, 2004313975, 2272749431,
  2289526647, 2290575223, 2004318071, 2272753527, 2289530743, 2290579319, 2290644855, 2004318087,
  2272753543, 2289530759, 2290579335, 2290644871, 2290648967, 2290649223, 1986422648, 2003199864,
  2271635320, 2004248440, 2272683896, 2289461112, 2004313976, 2272749432, 2289526648, 2290575224,
  2004318072, 2272753528, 2289530744, 2290579320, 2290644856, 2004318328, 2272753784, 2289531000,
  2290579576, 2290645112, 2290649208, 2004318088, 2272753544, 2289530760, 2290579336, 2290644872,
  2290648968, 2004318344, 2272753800, 2289531016, 2290579592, 2290645128, 2004322440, 2272757896,
  2289535112, 2290583688, 2004387976, 2272823432, 2289600648, 2005436552, 2273872008, 2022213768,
  2559084680, 2307426440, 2575861896, 2291697800, 2308475016, 2576910472, 2290714760, 2291763336,
  2308540552, 2576976008, 2290653320, 2290718856, 2291767432, 2308544648, 2576980104, 2290649480,
  2290653576, 2290719112, 2291767688, 2308544904, 2576980360, 2290649240, 2290653336, 2290718872,
  2291767448, 2308544664, 2576980120, 2290653592, 2290719128, 2291767704, 2308544920, 2576980376,
  2290723224, 2291771800, 2308549016, 2576984472, 2291837336, 2308614552, 2577050008, 2309663128,
  2578098584, 2594875800, 2290649225, 2290649481, 2290653577, 2290719113, 2291767689, 2308544905,
  2576980361, 2290653593, 2290719129, 2291767705, 2308544921, 2576980377, 2290723225, 2291771801,
  2308549017, 2576984473, 2291837337, 2308614553, 2577050009, 2309663129, 2578098585, 2594875801,
  2290723481, 2291772057, 2308549273, 2576984729, 2291837593, 2308614809, 2577050265, 2309663385,
  2578098841, 2594876057, 2291841689, 2308618905, 2577054361, 2309667481, 2578102937, 2594880153,
  2309733017, 2578168473, 2594945689, 2595994265, 2291841705, 2308618921, 2577054377, 2309667497,
  2578102953, 2594880169, 2309733033, 2578168489, 2594945705, 2595994281, 2309737129, 2578172585,
  2594949801, 2595998377, 2596063913, 2309737385, 2578172841, 2594950057, 2595998633, 2596064169,
  2596068265, 2596068281, 2309737386, 2578172842, 2594950058, 2595998634, 2596064170, 2596068266,
  2596068522, 2596068282, 2596068538, 2596072634, 2596138170, 2597186746, 2613963962, 2882399418]

/-- A list as a vector of length 8. -/
def vec8 (l : List ℤ) : Fin 8 → ℤ := fun i => l.getD i 0

/-- **The roots of `E8`.** -/
def rootE8 : Finset (Fin 8 → ℤ) := (R0P.map (fun n => vec8 (unpack 8 n))).toFinset

lemma R0P_roots : ∀ n ∈ R0P, vec8 (unpack 8 n) ⬝ᵥ (E8 *ᵥ vec8 (unpack 8 n)) = 2 := by
  decide +kernel

lemma rootE8_card : rootE8.card = 240 := by decide +kernel

/-! ### Completeness -/

/-- `T₂ = 2 (e8Tableᵀ)⁻¹`. -/
def e8T2 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, -1, 2, 0, 1, 0, 1;
     0, 1, -2, 3, 0, 1, 0, 1;
     0, 0, -2, 4, 0, 2, 0, 2;
     0, 0, -4, 6, 0, 2, 0, 2;
     0, 0, -3, 5, 0, 2, -1, 1;
     0, 0, -2, 4, 0, 2, 0, 0;
     0, 0, -1, 3, -1, 1, 0, 0;
     0, 0, 0, 2, 0, 0, 0, 0]

lemma e8T2_mul : e8T2 * (R12.e8Table)ᵀ = (2 : ℤ) • 1 := by decide +kernel

lemma e8Table_mul_transpose : R12.e8Table * (R12.e8Table)ᵀ = (2 : ℤ) • E8 := by
  ext i k
  rw [mul_apply, Matrix.smul_apply, smul_eq_mul]
  simp only [transpose_apply]
  exact R12.e8Table_gram i k

/-- Frame coordinates `m = e8Tableᵀ x`. -/
def fc (x : Fin 8 → ℤ) : Fin 8 → ℤ := (R12.e8Table)ᵀ *ᵥ x

lemma fc_norm (x : Fin 8 → ℤ) : fc x ⬝ᵥ fc x = 2 * (x ⬝ᵥ (E8 *ᵥ x)) := by
  unfold fc
  rw [dotProduct_mulVec, vecMul_transpose, mulVec_mulVec,
    e8Table_mul_transpose, smul_mulVec, dotProduct_comm, dotProduct_smul, smul_eq_mul]

lemma e8T2_fc (x : Fin 8 → ℤ) : e8T2 *ᵥ fc x = (2 : ℤ) • x := by
  unfold fc
  rw [mulVec_mulVec, e8T2_mul, smul_mulVec, one_mulVec]

def dotL : List ℤ → List ℤ → ℤ
  | x :: xs, y :: ys => x * y + dotL xs ys
  | _, _ => 0

def T2L : List (List ℤ) :=
  [[1, 0, -1, 2, 0, 1, 0, 1], [0, 1, -2, 3, 0, 1, 0, 1], [0, 0, -2, 4, 0, 2, 0, 2],
   [0, 0, -4, 6, 0, 2, 0, 2], [0, 0, -3, 5, 0, 2, -1, 1], [0, 0, -2, 4, 0, 2, 0, 0],
   [0, 0, -1, 3, -1, 1, 0, 0], [0, 0, 0, 2, 0, 0, 0, 0]]

def okM (m : List ℤ) : Bool :=
  !(dotL m m == 4) || !((T2L.map (fun row => dotL row m)).all (fun v => v % 2 == 0)) ||
    R0P.any (fun n => unpack 8 n == (T2L.map (fun row => dotL row m)).map (· / 2))

def allM : ℕ → List (List ℤ)
  | 0 => [[]]
  | k + 1 => (allM k).flatMap (fun l => [(-1 : ℤ) :: l, 0 :: l, 1 :: l])

lemma complete_core : (allM 8).all okM = true := by decide +kernel

lemma mem_allM : ∀ (l : List ℤ), (∀ v ∈ l, v = -1 ∨ v = 0 ∨ v = 1) → l ∈ allM l.length
  | [], _ => by simp [allM]
  | v :: l, h => by
    have ih := mem_allM l (fun w hw => h w (List.mem_cons_of_mem _ hw))
    simp only [List.length_cons, allM, List.mem_flatMap]
    refine ⟨l, ih, ?_⟩
    rcases h v List.mem_cons_self with rfl | rfl | rfl <;> simp

lemma dotL_ofFn (m : Fin 8 → ℤ) : dotL (List.ofFn m) (List.ofFn m) = ∑ n, m n * m n := by
  simp [List.ofFn_succ, dotL, Fin.sum_univ_eight]
  ring

lemma T2L_ofFn (m : Fin 8 → ℤ) :
    T2L.map (fun row => dotL row (List.ofFn m)) = List.ofFn (e8T2 *ᵥ m) := by
  simp [T2L, List.ofFn_succ, dotL, dotProduct, Fin.sum_univ_eight, e8T2] <;>
    (try and_intros) <;> ring

lemma vec8_ofFn (f : Fin 8 → ℤ) : vec8 (List.ofFn f) = f := by
  funext i
  fin_cases i <;> rfl

lemma mem_rootE8_of_list (n : ℕ) (hn : n ∈ R0P) : vec8 (unpack 8 n) ∈ rootE8 := by
  unfold rootE8
  rw [List.mem_toFinset]
  exact List.mem_map.2 ⟨n, hn, rfl⟩

lemma frame_roots_mem : ∀ n : Fin 8, (fun i => e8T2 i n) ∈ rootE8 ∧
    (fun i => -e8T2 i n) ∈ rootE8 := by decide +kernel

lemma sq_cases (v : ℤ) (h : v * v ≤ 4) : v * v = 4 ∨ v = -1 ∨ v = 0 ∨ v = 1 := by
  have h1 : -2 ≤ v := by nlinarith
  have h2 : v ≤ 2 := by nlinarith
  interval_cases v <;> simp

/-- **Completeness of the root list.** -/
theorem mem_rootE8 (x : Fin 8 → ℤ) : x ∈ rootE8 ↔ x ⬝ᵥ (E8 *ᵥ x) = 2 := by
  constructor
  · intro hx
    unfold rootE8 at hx
    rw [List.mem_toFinset] at hx
    obtain ⟨n, hn, rfl⟩ := List.mem_map.1 hx
    exact R0P_roots n hn
  · intro hx
    set m := fc x with hm
    have hnorm : ∑ n, m n * m n = 4 := by
      have := fc_norm x
      rw [hx] at this
      simpa [dotProduct] using this
    have h2x := e8T2_fc x
    rw [← hm] at h2x
    have hle : ∀ n, m n * m n ≤ 4 := by
      intro n
      rw [← hnorm]
      exact Finset.single_le_sum (f := fun k => m k * m k) (fun k _ => mul_self_nonneg (m k))
        (Finset.mem_univ n)
    by_cases hbig : ∃ n, m n * m n = 4
    · obtain ⟨n, hn⟩ := hbig
      have hzero : ∀ k, k ≠ n → m k = 0 := by
        intro k hk
        have hsplit := Finset.add_sum_erase Finset.univ (fun k => m k * m k) (Finset.mem_univ n)
        try simp only at hsplit
        rw [hnorm, hn] at hsplit
        have h0 : ∑ j ∈ Finset.univ.erase n, m j * m j = 0 := by linarith
        have := (Finset.sum_eq_zero_iff_of_nonneg (fun j _ => mul_self_nonneg (m j))).1 h0 k
          (Finset.mem_erase.2 ⟨hk, Finset.mem_univ k⟩)
        exact zero_eq_mul_self.1 this.symm
      have hmn : m n = 2 ∨ m n = -2 := by
        have h1 : (m n - 2) * (m n + 2) = 0 := by ring_nf; linarith
        rcases mul_eq_zero.1 h1 with h | h
        · left; linarith
        · right; linarith
      have hmform : m = m n • (fun k => if k = n then 1 else 0) := by
        funext k
        by_cases hk : k = n
        · subst hk; simp
        · simp [hk, hzero k hk]
      have hcol : e8T2 *ᵥ (fun k => if k = n then (1 : ℤ) else 0) = fun i => e8T2 i n := by
        funext i
        simp [mulVec, dotProduct]
      rcases hmn with h | h
      · have : x = fun i => e8T2 i n := by
          funext i
          have := congrFun h2x i
          rw [hmform, mulVec_smul, hcol, h] at this
          simp only [Pi.smul_apply, smul_eq_mul] at this
          linarith
        rw [this]; exact (frame_roots_mem n).1
      · have : x = fun i => -e8T2 i n := by
          funext i
          have := congrFun h2x i
          rw [hmform, mulVec_smul, hcol, h] at this
          simp only [Pi.smul_apply, smul_eq_mul] at this
          linarith
        rw [this]; exact (frame_roots_mem n).2
    · push_neg at hbig
      have hsmall : ∀ v ∈ List.ofFn m, v = -1 ∨ v = 0 ∨ v = 1 := by
        intro v hv
        obtain ⟨n, rfl⟩ := (List.mem_ofFn' _ _).1 hv
        rcases sq_cases (m n) (hle n) with h | h
        · exact absurd h (hbig n)
        · exact h
      have hmem := mem_allM (List.ofFn m) hsmall
      rw [List.length_ofFn] at hmem
      have hok := List.all_eq_true.1 complete_core _ hmem
      unfold okM at hok
      rw [dotL_ofFn, hnorm, T2L_ofFn] at hok
      have heven : (List.ofFn (e8T2 *ᵥ m)).all (fun v => v % 2 == 0) = true := by
        rw [List.all_eq_true]
        intro v hv
        obtain ⟨i, rfl⟩ := (List.mem_ofFn' _ _).1 hv
        rw [h2x]
        simp
      rw [heven] at hok
      simp only [beq_self_eq_true, Bool.not_true, Bool.false_or] at hok
      obtain ⟨n, hn, heq⟩ := List.any_eq_true.1 hok
      have heq' : unpack 8 n = List.ofFn (fun i => x i) := by
        rw [beq_iff_eq] at heq
        rw [heq, List.map_ofFn]
        congr 1
        funext i
        simp only [Function.comp, h2x, Pi.smul_apply, smul_eq_mul]
        omega
      have := mem_rootE8_of_list n hn
      rw [heq', vec8_ofFn] at this
      exact this

end R13
end B905.LatticeL
