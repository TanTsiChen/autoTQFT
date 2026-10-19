import B905L_R13_Classify
import B905L_R11_Quarter

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 13 (part 6): the trace of one element at an explicit model involution

For an explicit involution `S` of `E8` given with a basis `U` of its fixed lattice, an integral
left inverse `R` (`R U = 1`, `U R x = x` for fixed `x`) and `A = 2 H⁻¹` (`H = Uᵀ E8 U`), we
show (`trc_le_of_model`): if `L.S a = S`, `a ≠ 0` and `a` has type zero, then
`trc L rootE8 a ≤ −4`, provided a finite check (`checkRep`, over all bit vectors) succeeds.

The bits `β` of the phase of `a` on the basis `U` are characteristic for `A`
(`charVec_of_phase`), and the type-zero condition, stated in the arbitrary basis `F.U a`, is
transported to the basis `U` (`typeZero_model`), using that the two bases differ by a unimodular
matrix and that `β` is characteristic.
-/

open Matrix

namespace B905.LatticeL
namespace R13

open K11

/-! ### Lists and matrices -/

/-- The matrix with the given list of rows. -/
def ofRows {m n : ℕ} (l : List (List ℤ)) : Matrix (Fin m) (Fin n) ℤ :=
  Matrix.of fun i j => (l.getD i []).getD j 0

lemma dotL_ofFn_ofFn : ∀ {n : ℕ} (f g : Fin n → ℤ),
    dotL (List.ofFn f) (List.ofFn g) = ∑ i, f i * g i
  | 0, f, g => by simp [dotL]
  | n + 1, f, g => by
    rw [List.ofFn_succ, List.ofFn_succ, dotL, dotL_ofFn_ofFn, Fin.sum_univ_succ]

lemma ofFn_getD {n : ℕ} (l : List ℤ) (hl : l.length = n) :
    List.ofFn (fun j : Fin n => l.getD j 0) = l := by
  apply List.ext_getElem
  · simp [hl]
  · intro k h1 h2
    simp only [List.getElem_ofFn]
    rw [List.getD_eq_getElem?_getD, List.getElem?_eq_getElem h2]
    rfl

lemma ofFn_ofRows_mulVec {m n : ℕ} (l : List (List ℤ)) (hl : l.length = m)
    (hrows : ∀ row ∈ l, row.length = n) (v : Fin n → ℤ) :
    List.ofFn ((ofRows l : Matrix (Fin m) (Fin n) ℤ) *ᵥ v) = l.map (fun row => dotL row (List.ofFn v)) := by
  apply List.ext_getElem
  · simp [hl]
  · intro k h1 h2
    rw [List.length_ofFn] at h1
    simp only [List.getElem_ofFn, List.getElem_map]
    have hrow := hrows l[k] (List.getElem_mem _)
    rw [← ofFn_getD l[k] hrow, dotL_ofFn_ofFn]
    simp only [mulVec, dotProduct, ofRows, of_apply]
    refine Finset.sum_congr rfl (fun j _ => ?_)
    rw [List.getD_eq_getElem?_getD (l := l), List.getElem?_eq_getElem (by omega : k < l.length)]
    rfl

lemma ofRows_apply {m n : ℕ} (l : List (List ℤ)) (i : Fin m) (j : Fin n) :
    (ofRows l : Matrix (Fin m) (Fin n) ℤ) i j = (l.getD i []).getD j 0 := rfl

/-- All `0/1` lists of length `k`. -/
def allBits : ℕ → List (List ℤ)
  | 0 => [[]]
  | k + 1 => (allBits k).flatMap (fun l => [0 :: l, 1 :: l])

lemma mem_allBits : ∀ (l : List ℤ), (∀ v ∈ l, v = 0 ∨ v = 1) → l ∈ allBits l.length
  | [], _ => by simp [allBits]
  | v :: l, h => by
    have ih := mem_allBits l (fun w hw => h w (List.mem_cons_of_mem _ hw))
    simp only [List.length_cons, allBits, List.mem_flatMap]
    refine ⟨l, ih, ?_⟩
    rcases h v List.mem_cons_self with rfl | rfl <;> simp

/-- Decode `k` digits in base `4096` (offset `2048`). -/
def unpackB : ℕ → ℕ → List ℤ
  | 0, _ => []
  | k + 1, n => (((n % 4096 : ℕ) : ℤ) - 2048) :: unpackB k (n / 4096)

/-- The finite check at a model: for every bit vector `b` which is characteristic for `A`, has
type zero and is nontrivial, the trace is at most `−4`. -/
def checkRep (d : ℕ) (Al : List (List ℤ)) (ys : List ℕ) (tr : ℤ) (isId : Bool) : Bool :=
  (allBits d).all fun b =>
    !((List.range d).all fun i => ((Al.getD i []).getD i 0 + dotL (Al.getD i []) b) % 2 == 0) ||
    !(((8 : ℤ) - d + dotL b (Al.map (fun row => dotL row b))) % 8 == 0) ||
    (isId && b.all (· == 0)) ||
    decide (tr + (ys.map (fun p => if dotL (unpackB d p) b % 2 == 0 then (1 : ℤ) else -1)).sum
      ≤ -4)

/-! ### Phases on a fixed basis -/

variable {c r : ℕ}

/-- The bit of a two-torsion phase. -/
def bitOf (z : ZMod (2 ^ (r + 1))) : ℤ := if z = 0 then 0 else 1

lemma bitOf_cases (z : ZMod (2 ^ (r + 1))) : bitOf z = 0 ∨ bitOf z = 1 := by
  unfold bitOf; split_ifs <;> simp

lemma two_pow_mul_bitOf (z : ZMod (2 ^ (r + 1))) (hz : z = 0 ∨ z = 2 ^ r) :
    (2 ^ r : ZMod (2 ^ (r + 1))) * ((bitOf z : ℤ) : ZMod (2 ^ (r + 1))) = z := by
  unfold bitOf
  rcases hz with rfl | rfl
  · simp
  · rw [if_neg two_pow_ne_zero]; simp

lemma two_pow_mul_eq_zero_iff (m : ℤ) :
    (2 ^ r : ZMod (2 ^ (r + 1))) * ((m : ℤ) : ZMod (2 ^ (r + 1))) = 0 ↔ m % 2 = 0 := by
  have h := half_mul_intCast_eq_iff (r := r) m 0
  rw [Int.cast_zero, mul_zero, Int.cast_zero] at h
  rw [h, ZMod.intCast_zmod_eq_zero_iff_dvd]
  omega

lemma bitOf_two_pow_mul (m : ℤ) :
    bitOf ((2 ^ r : ZMod (2 ^ (r + 1))) * ((m : ℤ) : ZMod (2 ^ (r + 1)))) = if m % 2 = 0 then 0 else 1 := by
  unfold bitOf
  by_cases h : m % 2 = 0
  · rw [if_pos ((two_pow_mul_eq_zero_iff m).2 h), if_pos h]
  · rw [if_neg (fun h' => h ((two_pow_mul_eq_zero_iff m).1 h')), if_neg h]

lemma sgnZ_two_pow_mul (m : ℤ) :
    sgnZ ((2 ^ r : ZMod (2 ^ (r + 1))) * ((m : ℤ) : ZMod (2 ^ (r + 1)))) =
      if m % 2 = 0 then 1 else -1 := by
  unfold sgnZ
  by_cases h : m % 2 = 0
  · rw [if_pos ((two_pow_mul_eq_zero_iff m).2 h), if_pos h]
  · rw [if_neg (fun h' => h ((two_pow_mul_eq_zero_iff m).1 h')), if_neg h]

/-- The bits of the phase of `a` on the columns of `U`. -/
def betaOf {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (a : Fin r → ZMod 2) {d : ℕ}
    (U : Matrix (Fin c) (Fin d) ℤ) : Fin d → ℤ :=
  fun j => bitOf (phase L a (U *ᵥ Pi.single j 1))

lemma betaOf_cases {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (a : Fin r → ZMod 2)
    {d : ℕ} (U : Matrix (Fin c) (Fin d) ℤ) (j : Fin d) :
    betaOf L a U j = 0 ∨ betaOf L a U j = 1 := bitOf_cases _

/-- On a family of fixed vectors the phase is `2^r (y · β)`. -/
theorem phase_fixedBasis (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2) {d : ℕ}
    (U : Matrix (Fin c) (Fin d) ℤ) (hfix : L.S a * U = U) (y : Fin d → ℤ) :
    phase L a (U *ᵥ y) =
      2 ^ r * (((y ⬝ᵥ betaOf L a U : ℤ)) : ZMod (2 ^ (r + 1))) := by
  have hfv : ∀ y, L.S a *ᵥ (U *ᵥ y) = U *ᵥ y := by
    intro y; rw [mulVec_mulVec, hfix]
  have := eq_of_same_polar (fun y => phase L a (U *ᵥ y))
    (fun y => 2 ^ r * (((y ⬝ᵥ betaOf L a U : ℤ)) : ZMod (2 ^ (r + 1))))
    (fun y y' => ?_) (fun j => ?_)
  · exact congrFun this y
  · try simp only
    rw [mulVec_add, phase_add Γ L, bilin_fixed_zero _ _ _ _ (hfv y) (hfv y'), add_dotProduct,
      Int.cast_add]
    ring
  · try simp only
    have e : (Pi.single j 1 ⬝ᵥ betaOf L a U) = betaOf L a U j := by
      simp [dotProduct, Pi.single_apply]
    rw [e]
    exact (two_pow_mul_bitOf _ (phase_fixed_cases Γ L a _ (hfv _))).symm

/-! ### The type-zero condition in the model basis -/

lemma mat_inj_of_left {m n : ℕ} (A : Matrix (Fin m) (Fin n) ℤ) (B : Matrix (Fin n) (Fin m) ℤ)
    (h : B * A = 1) : Function.Injective A.mulVec := by
  intro y y' hy
  have := congrArg (fun v => B *ᵥ v) hy
  simpa only [mulVec_mulVec, h, one_mulVec] using this

/-- **Type zero in the model basis.** -/
theorem typeZero_model (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) {d : ℕ} (U : Matrix (Fin c) (Fin d) ℤ) (R : Matrix (Fin d) (Fin c) ℤ)
    (A : Matrix (Fin d) (Fin d) ℤ) (hfix : L.S a * U = U) (hRU : R * U = 1)
    (hspan : ∀ x, L.S a *ᵥ x = x → U *ᵥ (R *ᵥ x) = x)
    (hHA : (Uᵀ * Γ.G * U) * A = (2 : ℤ) • 1) (hAH : A * (Uᵀ * Γ.G * U) = (2 : ℤ) • 1)
    (hAs : Aᵀ = A) (hTZ : TypeZero F a) :
    (8 : ℤ) ∣ ((c : ℤ) - d) + betaOf L a U ⬝ᵥ (A *ᵥ betaOf L a U) ∧
      ∀ z, (2 : ℤ) ∣ z ⬝ᵥ (A *ᵥ z) + betaOf L a U ⬝ᵥ (A *ᵥ z) := by
  set β := betaOf L a U with hβ
  set H := Uᵀ * Γ.G * U with hH
  have hUinj : Function.Injective U.mulVec := mat_inj_of_left U R hRU
  have hfixx : ∀ x, L.S a *ᵥ x = x ↔ (L.S a - 1) *ᵥ x = 0 := by
    intro x; rw [sub_mulVec, one_mulVec, sub_eq_zero]
  -- the characteristic property
  have hchar : ∀ z, (2 : ℤ) ∣ z ⬝ᵥ (A *ᵥ z) + β ⬝ᵥ (A *ᵥ z) := by
    have hcv := charVec_of_phase Γ L a U (by rw [Matrix.sub_mul, Matrix.one_mul, hfix, sub_self])
      (fun x hx => ⟨R *ᵥ x, hspan x ((hfixx x).2 hx)⟩) hUinj β
      (phase_fixedBasis Γ L a U hfix)
    intro z
    obtain ⟨y, hy, hdiv⟩ := hcv z
    have hy' : H *ᵥ y = (2 : ℤ) • z := hy
    have hyA : y = A *ᵥ z := by
      have h1 := congrArg (fun v => A *ᵥ v) hy'
      simp only [mulVec_mulVec, hAH, mulVec_smul, smul_mulVec, one_mulVec] at h1
      funext i
      have := congrFun h1 i
      simp only [Pi.smul_apply, smul_eq_mul] at this
      linarith
    rw [← hyA]
    exact hdiv
  refine ⟨?_, hchar⟩
  -- change of basis
  set d' := F.d a
  set U' := F.U a with hU'
  have hU'fix : ∀ y, L.S a *ᵥ (U' *ᵥ y) = U' *ᵥ y := by
    intro y
    have h := congrArg (fun M => M *ᵥ y) (F.U_fixed a)
    simp only [Matrix.sub_mul, Matrix.one_mul, Matrix.zero_mulVec, Matrix.sub_mulVec] at h
    rw [mulVec_mulVec]
    exact sub_eq_zero.1 h
  set W : Matrix (Fin d) (Fin d') ℤ := R * U' with hW
  have hUW : U * W = U' := by
    apply mat_eq_of_mulVec
    intro y
    rw [hW, ← mulVec_mulVec, ← mulVec_mulVec, hspan _ (hU'fix y)]
  have hcol : ∀ k : Fin d, ∃ y : Fin d' → ℤ, U' *ᵥ y = U *ᵥ Pi.single k 1 := by
    intro k
    apply F.U_spans a
    rw [← hfixx, mulVec_mulVec, hfix]
  choose yv hyv using hcol
  set V : Matrix (Fin d') (Fin d) ℤ := Matrix.of fun j k => yv k j with hV
  have hU'V : U' * V = U := by
    apply mat_eq_of_mulVec
    intro z
    have : V *ᵥ z = ∑ k, z k • yv k := by
      funext j; simp [hV, mulVec, dotProduct, Finset.sum_apply, mul_comm]
    rw [← mulVec_mulVec, this, mulVec_sum]
    have hz : z = ∑ k, z k • (Pi.single k 1 : Fin d → ℤ) := by
      funext j; simp [Finset.sum_apply, Pi.single_apply]
    conv_rhs => rw [hz, mulVec_sum]
    refine Finset.sum_congr rfl (fun k _ => ?_)
    rw [mulVec_smul, hyv k, mulVec_smul]
  have hWV : W * V = 1 := by
    rw [hW, Matrix.mul_assoc, hU'V, hRU]
  have hVW : V * W = 1 := by
    have h1 : U' * (V * W) = U' := by rw [← Matrix.mul_assoc, hU'V, hUW]
    apply mat_eq_of_mulVec
    intro y
    apply F.U_indep a
    show U' *ᵥ ((V * W) *ᵥ y) = U' *ᵥ ((1 : Matrix (Fin d') (Fin d') ℤ) *ᵥ y)
    rw [one_mulVec, mulVec_mulVec, h1]
  have hdd : d' = d := by
    have h1 := injective_le V (mat_inj_of_left V W hWV)
    have h2 := injective_le W (mat_inj_of_left W V hVW)
    omega
  -- the transported `A`
  set A' : Matrix (Fin d') (Fin d') ℤ := V * A * Vᵀ with hA'
  have hH' : R11.Hfix F a = Wᵀ * H * W := by
    show U'ᵀ * Γ.G * U' = _
    rw [← hUW, hH, transpose_mul]
    simp only [Matrix.mul_assoc]
  have hHA' : R11.Hfix F a * A' = (2 : ℤ) • 1 := by
    rw [hH', hA']
    calc Wᵀ * H * W * (V * A * Vᵀ) = Wᵀ * (H * ((W * V) * A)) * Vᵀ := by
          simp only [Matrix.mul_assoc]
      _ = (2 : ℤ) • (Wᵀ * Vᵀ) := by
          rw [hWV, Matrix.one_mul, hHA, Matrix.mul_smul, Matrix.mul_one, Matrix.smul_mul]
      _ = (2 : ℤ) • 1 := by rw [← transpose_mul, hVW, transpose_one]
  have htz := (R11.typeZero_iff_int Γ F a A' hHA').1 hTZ
  -- the bits in the two bases
  set b' := R11.bZ F a with hb'
  have hVb : ∀ k, β k = if (Vᵀ *ᵥ b') k % 2 = 0 then 0 else 1 := by
    intro k
    have e1 : U *ᵥ Pi.single k 1 = U' *ᵥ yv k := (hyv k).symm
    have e2 := phase_U Γ L F a (yv k)
    have e3 : (Vᵀ *ᵥ b') k = yv k ⬝ᵥ b' := by
      simp [hV, mulVec, dotProduct, transpose_apply, of_apply]
    show bitOf (phase L a (U *ᵥ Pi.single k 1)) = _
    rw [e1, e2, e3]
    exact bitOf_two_pow_mul _
  set m : Fin d → ℤ := fun k => ((Vᵀ *ᵥ b') k - β k) / 2 with hm
  have hVbm : Vᵀ *ᵥ b' = β + (2 : ℤ) • m := by
    funext k
    simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul, hm]
    have := hVb k
    split_ifs at this with h <;> omega
  have hquad : b' ⬝ᵥ (A' *ᵥ b') = (Vᵀ *ᵥ b') ⬝ᵥ (A *ᵥ (Vᵀ *ᵥ b')) := by
    rw [hA', ← mulVec_mulVec, ← mulVec_mulVec, dotProduct_mulVec, ← mulVec_transpose]
  have hsym : ∀ u v, u ⬝ᵥ (A *ᵥ v) = v ⬝ᵥ (A *ᵥ u) := by
    intro u v
    rw [dotProduct_mulVec, ← mulVec_transpose, hAs, dotProduct_comm]
  have hexp : (β + (2 : ℤ) • m) ⬝ᵥ (A *ᵥ (β + (2 : ℤ) • m)) =
      β ⬝ᵥ (A *ᵥ β) + 4 * (m ⬝ᵥ (A *ᵥ m) + β ⬝ᵥ (A *ᵥ m)) := by
    simp only [mulVec_add, mulVec_smul, add_dotProduct, dotProduct_add, smul_dotProduct,
      dotProduct_smul, smul_eq_mul]
    rw [hsym m β]
    ring
  obtain ⟨q, hq⟩ := hchar m
  rw [hquad, hVbm, hexp, hq] at htz
  have hcd : ((c : ℤ) - (d' : ℤ)) = (c : ℤ) - d := by rw [hdd]
  rw [hcd] at htz
  obtain ⟨k, hk⟩ := htz
  exact ⟨k - q, by linarith⟩

/-! ### The model data and the trace bound -/

/-- An explicit model involution with its fixed-lattice data, all given by lists of rows. -/
structure Model where
  d : ℕ
  Sl : List (List ℤ)
  Ul : List (List ℤ)
  Rl : List (List ℤ)
  Al : List (List ℤ)
  ys : List ℕ
  tr : ℤ
  isId : Bool

namespace Model

variable (M : Model)

def Smat : Matrix (Fin 8) (Fin 8) ℤ := ofRows M.Sl
def Umat : Matrix (Fin 8) (Fin M.d) ℤ := ofRows M.Ul
def Rmat : Matrix (Fin M.d) (Fin 8) ℤ := ofRows M.Rl
def Amat : Matrix (Fin M.d) (Fin M.d) ℤ := ofRows M.Al

/-- The fixed roots, as `R`-coordinates. -/
def fixedCoords : List (List ℤ) :=
  (R0P.filter (fun n => M.Sl.map (fun row => dotL row (unpack 8 n)) == unpack 8 n)).map
    (fun n => M.Rl.map (fun row => dotL row (unpack 8 n)))

/-- The (decidable) validity of a model. -/
def Valid : Prop :=
  M.Smat * M.Umat = M.Umat ∧ M.Rmat * M.Umat = 1 ∧
  M.Umat * M.Rmat * (1 + M.Smat) = 1 + M.Smat ∧
  (M.Umatᵀ * E8 * M.Umat) * M.Amat = (2 : ℤ) • 1 ∧
  M.Amat * (M.Umatᵀ * E8 * M.Umat) = (2 : ℤ) • 1 ∧ M.Amatᵀ = M.Amat ∧
  M.Smat.trace = M.tr ∧ (M.isId = true → M.Smat = 1) ∧
  M.Sl.length = 8 ∧ (∀ row ∈ M.Sl, row.length = 8) ∧ M.Rl.length = M.d ∧
  (∀ row ∈ M.Rl, row.length = 8) ∧ M.Al.length = M.d ∧ (∀ row ∈ M.Al, row.length = M.d) ∧
  M.fixedCoords = M.ys.map (unpackB M.d) ∧ checkRep M.d M.Al M.ys M.tr M.isId = true

end Model

lemma row_dot {n : ℕ} (row : List ℤ) (hrow : row.length = n) (f : Fin n → ℤ) :
    ∑ j : Fin n, row.getD (j : ℕ) 0 * f j = dotL row (List.ofFn f) := by
  conv_rhs => rw [← ofFn_getD row hrow]
  rw [dotL_ofFn_ofFn]

lemma sum_filter_map (l : List ℕ) (p : ℕ → Bool) (h : ℕ → ℤ) :
    (l.map (fun n => if p n = true then h n else 0)).sum = ((l.filter p).map h).sum := by
  induction l with
  | nil => rfl
  | cons n l ih =>
    by_cases hp : p n = true
    · simp [hp, ih]
    · simp [hp, ih]

lemma R0P_map_nodup : (R0P.map (fun n => vec8 (unpack 8 n))).Nodup := by
  have hc : (R0P.map (fun n => vec8 (unpack 8 n))).toFinset.card = 240 := rootE8_card
  rw [List.card_toFinset] at hc
  have hlen : (R0P.map (fun n => vec8 (unpack 8 n))).length = 240 := by
    rw [List.length_map]; rfl
  have heq := (List.dedup_sublist (R0P.map (fun n => vec8 (unpack 8 n)))).eq_of_length
    (by rw [hc, hlen])
  rw [← heq]
  exact List.nodup_dedup _

/-- **The trace bound at a model.** -/
theorem trc_le_of_model (M : Model) (hM : M.Valid) (L : LiftedAction E8Data.G r)
    (F : FixedData L) (a : Fin r → ZMod 2) (ha : a ≠ 0) (hTZ : TypeZero F a)
    (hS : L.S a = M.Smat) : trc L rootE8 a ≤ -4 := by
  obtain ⟨hSU, hRU, hURS, hHA, hAH, hAs, htr, hId, hSl, hSrows, hRl, hRrows, hAl, hArows,
    hys, hchk⟩ := hM
  set U := M.Umat
  set R := M.Rmat
  set A := M.Amat
  have hfix : L.S a * U = U := by rw [hS]; exact hSU
  have hspan : ∀ x, L.S a *ᵥ x = x → U *ᵥ (R *ᵥ x) = x := by
    intro x hx
    have h1 := congrArg (fun Mx => Mx *ᵥ x) hURS
    simp only [← mulVec_mulVec, add_mulVec, one_mulVec] at h1
    rw [← hS, hx] at h1
    have h2 : U *ᵥ (R *ᵥ ((2 : ℤ) • x)) = (2 : ℤ) • x := by
      rw [two_smul]; exact h1
    rw [mulVec_smul, mulVec_smul] at h2
    exact smul_right_injective _ (by norm_num) h2
  obtain ⟨htz, hchar⟩ := typeZero_model E8Data L F a U R A hfix hRU hspan hHA hAH hAs hTZ
  set β := betaOf L a U with hβ
  set b := List.ofFn β with hb
  have hbits : b ∈ allBits M.d := by
    have := mem_allBits b (by
      intro v hv
      obtain ⟨j, rfl⟩ := (List.mem_ofFn' _ _).1 hv
      exact betaOf_cases L a U j)
    rwa [hb, List.length_ofFn] at this
  have hc := List.all_eq_true.1 hchk b hbits
  -- the characteristic condition holds
  have hAβ : List.ofFn (A *ᵥ β) = M.Al.map (fun row => dotL row b) :=
    ofFn_ofRows_mulVec M.Al hAl hArows β
  have hrowi : ∀ i : Fin M.d, (M.Al.getD i []).length = M.d := by
    intro i
    rw [List.getD_eq_getElem _ _ (by rw [hAl]; exact i.2)]
    exact hArows _ (List.getElem_mem _)
  have hcharL : ((List.range M.d).all fun i =>
      ((M.Al.getD i []).getD i 0 + dotL (M.Al.getD i []) b) % 2 == 0) = true := by
    rw [List.all_eq_true]
    intro i hi
    rw [List.mem_range] at hi
    have h2 := hchar (Pi.single ⟨i, hi⟩ 1)
    have e1 : Pi.single (⟨i, hi⟩ : Fin M.d) 1 ⬝ᵥ (A *ᵥ Pi.single ⟨i, hi⟩ 1) =
        (M.Al.getD i []).getD i 0 := by
      simp [A, Model.Amat, ofRows, mulVec, dotProduct, Pi.single_apply]
    have e2 : β ⬝ᵥ (A *ᵥ Pi.single ⟨i, hi⟩ 1) = dotL (M.Al.getD i []) b := by
      have : β ⬝ᵥ (A *ᵥ Pi.single ⟨i, hi⟩ 1) = (A *ᵥ β) ⟨i, hi⟩ := by
        rw [dotProduct_mulVec, ← mulVec_transpose, hAs]
        simp [mulVec, dotProduct, Pi.single_apply]
      rw [this]
      simp only [A, Model.Amat, mulVec, dotProduct, ofRows, of_apply]
      exact row_dot _ (hrowi ⟨i, hi⟩) β
    rw [e1, e2] at h2
    rw [beq_iff_eq]
    omega
  have hquad : dotL b (M.Al.map (fun row => dotL row b)) = β ⬝ᵥ (A *ᵥ β) := by
    rw [← hAβ, hb, dotL_ofFn_ofFn]
    rfl
  have htzL : (((8 : ℤ) - M.d + dotL b (M.Al.map (fun row => dotL row b))) % 8 == 0) = true := by
    rw [hquad, beq_iff_eq]
    have : ((8 : ℕ) : ℤ) = 8 := rfl
    rw [this] at htz
    omega
  -- nontriviality
  have hnt : (M.isId && b.all (· == 0)) = false := by
    by_contra hcon
    rw [Bool.not_eq_false, Bool.and_eq_true] at hcon
    obtain ⟨h1, h2⟩ := hcon
    have hS1 : L.S a = 1 := by rw [hS]; exact hId h1
    have hβ0 : β = 0 := by
      funext j
      have := List.all_eq_true.1 h2 (β j) (List.mem_ofFn' _ _ |>.2 ⟨j, rfl⟩)
      simpa using this
    apply ha
    apply L.faithful a hS1
    funext i
    have hx : L.S a *ᵥ Pi.single i 1 = Pi.single i 1 := by rw [hS1, one_mulVec]
    have := phase_fixedBasis E8Data L a U hfix (R *ᵥ Pi.single i 1)
    rw [hspan _ hx, phase_single, ← hβ, hβ0, dotProduct_zero, Int.cast_zero, mul_zero] at this
    exact this
  rw [show (!((List.range M.d).all fun i =>
      ((M.Al.getD i []).getD i 0 + dotL (M.Al.getD i []) b) % 2 == 0)) = false by
      rw [hcharL]; rfl, htzL, hnt] at hc
  simp only [Bool.not_true, Bool.false_or, decide_eq_true_eq] at hc
  -- the trace as a list sum
  have htrc : trc L rootE8 a = M.tr +
      (M.ys.map (fun p => if dotL (unpackB M.d p) b % 2 == 0 then (1 : ℤ) else -1)).sum := by
    unfold trc
    rw [hS, htr]
    refine congrArg (M.tr + ·) ?_
    unfold rootE8
    rw [List.sum_toFinset _ R0P_map_nodup, List.map_map]
    have hpt : ∀ n, (M.Smat *ᵥ vec8 (unpack 8 n) = vec8 (unpack 8 n)) ↔
        (M.Sl.map (fun row => dotL row (unpack 8 n)) == unpack 8 n) = true := by
      intro n
      have key : M.Sl.map (fun row => dotL row (unpack 8 n)) =
          List.ofFn (M.Smat *ᵥ vec8 (unpack 8 n)) := by
        conv_lhs => rw [← ofFn_vec8_unpack n]
        exact (ofFn_ofRows_mulVec M.Sl hSl hSrows _).symm
      rw [beq_iff_eq]
      constructor
      · intro h; rw [key, h, ofFn_vec8_unpack]
      · intro h
        have h2 : List.ofFn (M.Smat *ᵥ vec8 (unpack 8 n)) = List.ofFn (vec8 (unpack 8 n)) := by
          rw [← key, h, ofFn_vec8_unpack]
        exact List.ofFn_injective h2
    have hval : ∀ n, M.Smat *ᵥ vec8 (unpack 8 n) = vec8 (unpack 8 n) →
        sgnZ (phase L a (vec8 (unpack 8 n))) =
          if dotL (M.Rl.map (fun row => dotL row (unpack 8 n))) b % 2 == 0 then 1 else -1 := by
      intro n hn
      have hx : L.S a *ᵥ vec8 (unpack 8 n) = vec8 (unpack 8 n) := by rw [hS]; exact hn
      rw [← hspan _ hx, phase_fixedBasis E8Data L a U hfix, sgnZ_two_pow_mul]
      have e : (R *ᵥ vec8 (unpack 8 n)) ⬝ᵥ β =
          dotL (M.Rl.map (fun row => dotL row (unpack 8 n))) b := by
        have key : M.Rl.map (fun row => dotL row (unpack 8 n)) =
            List.ofFn (R *ᵥ vec8 (unpack 8 n)) := by
          conv_lhs => rw [← ofFn_vec8_unpack n]
          exact (ofFn_ofRows_mulVec M.Rl hRl hRrows _).symm
        rw [key, hb, dotL_ofFn_ofFn]
        rfl
      rw [e]
      by_cases h : dotL (M.Rl.map (fun row => dotL row (unpack 8 n))) b % 2 = 0
      · rw [if_pos h, if_pos (by rw [beq_iff_eq]; exact h)]
      · rw [if_neg h, if_neg (by rw [beq_iff_eq]; exact h)]
    have hfun : (fun n => (fun x => if M.Smat *ᵥ x = x then sgnZ (phase L a x) else 0)
        (vec8 (unpack 8 n))) = fun n =>
        if (M.Sl.map (fun row => dotL row (unpack 8 n)) == unpack 8 n) = true then
          (if dotL (M.Rl.map (fun row => dotL row (unpack 8 n))) b % 2 == 0 then (1 : ℤ) else -1)
        else 0 := by
      funext n
      simp only
      by_cases h : M.Smat *ᵥ vec8 (unpack 8 n) = vec8 (unpack 8 n)
      · rw [if_pos h, if_pos ((hpt n).1 h), hval n h]
      · rw [if_neg h, if_neg (fun h' => h ((hpt n).2 h'))]
    rw [show ((fun x => if M.Smat *ᵥ x = x then sgnZ (phase L a x) else 0) ∘
        fun n => vec8 (unpack 8 n)) = _ from hfun]
    rw [sum_filter_map]
    have : ((R0P.filter (fun n => M.Sl.map (fun row => dotL row (unpack 8 n)) == unpack 8 n)).map
        (fun n => if dotL (M.Rl.map (fun row => dotL row (unpack 8 n))) b % 2 == 0 then (1 : ℤ)
          else -1)) =
        M.fixedCoords.map (fun y => if dotL y b % 2 == 0 then (1 : ℤ) else -1) := by
      rw [Model.fixedCoords, List.map_map]
      rfl
    rw [this, hys, List.map_map]
    rfl
  rw [htrc]
  exact hc

end R13
end B905.LatticeL
