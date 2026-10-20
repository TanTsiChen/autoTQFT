import B905L_R34_Blichfeldt
import B905L_R12_Frame
import B905L_R12_E8Unique


/-!
# Round 34 (part 2): orthogonal frames of roots in rank 16

* `frame_driver`: the orthogonal-root iteration of Round 12 for unimodular lattices of any rank
  (`N`), with an arbitrary root oracle. Along the iteration the complement of the roots found so
  far is `2`-elementary (`two_elem`), of determinant `≤ 2^k`, and we remember a parity witness
  for the last root whenever the determinant doubled.
* `unimodular_eight_even`: a unimodular lattice of rank `8` without vectors of norm `1` is even
  (orthogonal frame of norm-`2` vectors + its binary code, which is self-dual without words of
  weight `2`, hence doubly even).
* `exists_frame16`: every `GramData 16` contains `16` mutually orthogonal roots. The roots come
  from Blichfeldt's bound, except for a complement of rank `8` and determinant `2⁸`, which is
  handled with `unimodular_eight_even` and the parity witness.
-/

open Matrix

namespace B905.LatticeL.R34

open R12

/-! ### Generic complement facts -/

/-- The complement of a set of mutually orthogonal norm-`2` vectors of a unimodular lattice is
`2`-elementary: `H A = 2·1` for an integral `A`. -/
theorem two_elem {N : ℕ} (G : Matrix (Fin N) (Fin N) ℤ) (hdet : G.det = 1)
    (S : Finset (Fin N → ℤ))
    (hroots : ∀ s ∈ S, s ⬝ᵥ (G *ᵥ s) = 2)
    (horth : ∀ s ∈ S, ∀ t ∈ S, s ≠ t → s ⬝ᵥ (G *ᵥ t) = 0)
    {n : ℕ} (W : Matrix (Fin N) (Fin n) ℤ)
    (hperp : ∀ z, ∀ s ∈ S, (W *ᵥ z) ⬝ᵥ (G *ᵥ s) = 0)
    (hspan : ∀ x, (∀ s ∈ S, x ⬝ᵥ (G *ᵥ s) = 0) → ∃ z, W *ᵥ z = x)
    (hsurj : ∀ c : Fin n → ℤ, ∃ x, Wᵀ *ᵥ x = c) :
    ∃ A : Matrix (Fin n) (Fin n) ℤ, (Wᵀ * G * W) * A = (2 : ℤ) • (1 : Matrix (Fin n) (Fin n) ℤ) := by
  classical
  set H := Wᵀ * G * W with hH
  have hWGs : ∀ s ∈ S, Wᵀ *ᵥ (G *ᵥ s) = 0 := by
    intro s hs
    funext j
    have := hperp (Pi.single j 1) s hs
    simpa [mulVec, dotProduct, transpose_apply, Pi.single_apply] using this
  have hsolve : ∀ c : Fin n → ℤ, ∃ z, H *ᵥ z = (2 : ℤ) • c := by
    intro c
    obtain ⟨w, hw⟩ := hsurj c
    set x := G.adjugate *ᵥ w with hx
    have hGx : G *ᵥ x = w := by
      rw [hx, mulVec_mulVec, mul_adjugate, hdet, one_smul, one_mulVec]
    set y := (2 : ℤ) • x - ∑ s ∈ S, (x ⬝ᵥ (G *ᵥ s)) • s with hy
    have hyperp : ∀ t ∈ S, y ⬝ᵥ (G *ᵥ t) = 0 := by
      intro t ht
      rw [hy, sub_dotProduct, smul_dotProduct, sum_smul_dotProduct,
        Finset.sum_eq_single t (fun s hs hst => by rw [horth s hs t ht hst, mul_zero])
          (fun h => absurd ht h), hroots t ht, smul_eq_mul]
      ring
    obtain ⟨z, hz⟩ := hspan y hyperp
    refine ⟨z, ?_⟩
    have hGy : G *ᵥ y = (2 : ℤ) • w - ∑ s ∈ S, (x ⬝ᵥ (G *ᵥ s)) • (G *ᵥ s) := by
      rw [hy, mulVec_sub, mulVec_smul, hGx, mulVec_sum]
      simp only [mulVec_smul]
    rw [hH, ← mulVec_mulVec, ← mulVec_mulVec, hz, hGy, mulVec_sub, mulVec_smul, hw, mulVec_sum]
    rw [Finset.sum_eq_zero (fun s hs => by rw [mulVec_smul, hWGs s hs, smul_zero]), sub_zero]
  choose f hf using hsolve
  let A : Matrix (Fin n) (Fin n) ℤ := Matrix.of fun i j => f (Pi.single j 1) i
  refine ⟨A, ?_⟩
  ext i j
  have := congrFun (hf (Pi.single j 1)) i
  simp only [mulVec, dotProduct, Pi.smul_apply] at this
  simp [mul_apply, A, this, one_apply, Pi.single_apply]

/-- From `H A = 2·1`: `det H ∣ 2ⁿ`. -/
lemma det_dvd_of_two_elem {n : ℕ} (H A : Matrix (Fin n) (Fin n) ℤ)
    (hHA : H * A = (2 : ℤ) • (1 : Matrix (Fin n) (Fin n) ℤ)) : H.det ∣ 2 ^ n := by
  have hd := congrArg Matrix.det hHA
  rw [det_mul, det_smul, det_one, mul_one, Fintype.card_fin] at hd
  exact ⟨A.det, hd.symm⟩

/-- **Rescaling.** If `H A = 2·1` and `det H = 2ⁿ`, then `H = 2 H'` with `H'` integral and
unimodular. -/
lemma rescale_of_two_elem {n : ℕ} (H A : Matrix (Fin n) (Fin n) ℤ)
    (hHA : H * A = (2 : ℤ) • (1 : Matrix (Fin n) (Fin n) ℤ)) (hdet : H.det = 2 ^ n) :
    H = (2 : ℤ) • A.adjugate ∧ A.adjugate.det = 1 := by
  have hd := congrArg Matrix.det hHA
  rw [det_mul, det_smul, det_one, mul_one, Fintype.card_fin, hdet] at hd
  have hA : A.det = 1 := by
    have h2 : (2 : ℤ) ^ n ≠ 0 := pow_ne_zero _ (by norm_num)
    have : (2 : ℤ) ^ n * A.det = 2 ^ n * 1 := by rw [hd, mul_one]
    exact mul_left_cancel₀ h2 this
  have hH : H = (2 : ℤ) • A.adjugate := by
    have h1 : H * A * A.adjugate = (2 : ℤ) • A.adjugate := by
      rw [hHA, Matrix.smul_mul, Matrix.one_mul]
    rw [Matrix.mul_assoc, mul_adjugate, hA, one_smul, Matrix.mul_one] at h1
    exact h1
  refine ⟨hH, ?_⟩
  have h3 := congrArg Matrix.det hH
  rw [det_smul, Fintype.card_fin, hdet] at h3
  have h2 : (2 : ℤ) ^ n ≠ 0 := pow_ne_zero _ (by norm_num)
  have : (2 : ℤ) ^ n * A.adjugate.det = 2 ^ n * 1 := by rw [← h3, mul_one]
  exact mul_left_cancel₀ h2 this

/-- Gram matrices of sublattices are symmetric and positive definite (no parity). -/
lemma gram_sub' {n m : ℕ} (G : Matrix (Fin n) (Fin n) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x))
    (U : Matrix (Fin n) (Fin m) ℤ) (hU : Function.Injective U.mulVec) :
    (Uᵀ * G * U)ᵀ = Uᵀ * G * U ∧
      (∀ z : Fin m → ℤ, z ≠ 0 → 0 < z ⬝ᵥ ((Uᵀ * G * U) *ᵥ z)) := by
  refine ⟨?_, ?_⟩
  · rw [transpose_mul, transpose_mul, transpose_transpose, hsymm, Matrix.mul_assoc]
  · intro z hz
    rw [← gram_bil]
    apply hpos
    intro h0
    apply hz
    apply hU
    rw [h0, mulVec_zero]

/-- **Complement of a root, with a parity witness.** As `R12.root_complement`, and moreover if
the index `g` is `1`, some vector has odd product with the root. -/
theorem root_complement_w {m : ℕ} (G : Matrix (Fin (m + 1)) (Fin (m + 1)) ℤ) (hsymm : Gᵀ = G)
    (v : Fin (m + 1) → ℤ) (hv : v ⬝ᵥ (G *ᵥ v) = 2) :
    ∃ U : Matrix (Fin (m + 1)) (Fin m) ℤ,
      (∀ z, (U *ᵥ z) ⬝ᵥ (G *ᵥ v) = 0) ∧ (∀ x, x ⬝ᵥ (G *ᵥ v) = 0 → ∃ z, U *ᵥ z = x) ∧
      Function.Injective U.mulVec ∧ (∀ c : Fin m → ℤ, ∃ x, Uᵀ *ᵥ x = c) ∧
      ∃ g : ℤ, (g = 1 ∨ g = 2) ∧ g ^ 2 * (Uᵀ * G * U).det = 2 * G.det ∧
        (g = 1 → ∃ y, ¬ 2 ∣ y ⬝ᵥ (G *ᵥ v)) := by
  classical
  have hGsym : ∀ x y : Fin (m + 1) → ℤ, x ⬝ᵥ (G *ᵥ y) = y ⬝ᵥ (G *ᵥ x) := by
    intro x y
    rw [dotProduct_mulVec, ← vecMul_transpose, hsymm, dotProduct_comm]
  have hadj : (G *ᵥ v) ⬝ᵥ (G.adjugate *ᵥ (G *ᵥ v)) = 2 * G.det := by
    rw [dotProduct_comm, hGsym, mulVec_mulVec, mul_adjugate, smul_mulVec, one_mulVec,
      dotProduct_smul, smul_eq_mul, hv]
    ring
  set u : Fin (m + 1) → ℤ := G *ᵥ v with hu
  set I : Submodule ℤ ℤ := LinearMap.range (dotL u) with hI
  obtain ⟨g0, hg0⟩ := (IsPrincipalIdealRing.principal I).principal
  have hg0mem : g0 ∈ I := by rw [hg0]; exact Submodule.mem_span_singleton_self g0
  obtain ⟨y0, hy0⟩ := LinearMap.mem_range.1 hg0mem
  rw [dotL_apply] at hy0
  have hdvd : ∀ i, g0 ∣ u i := by
    intro i
    have : u i ∈ I := ⟨Pi.single i 1, by simp [dotProduct, Pi.single_apply]⟩
    rw [hg0, Submodule.mem_span_singleton] at this
    obtain ⟨a, ha⟩ := this
    exact ⟨a, by rw [← ha, smul_eq_mul, mul_comm]⟩
  have huv : u ⬝ᵥ v = 2 := by rw [dotProduct_comm, hu]; exact hv
  have hg02 : g0 ∣ 2 := by
    rw [← huv]
    exact Finset.dvd_sum (fun i _ => (hdvd i).mul_right _)
  have hg0ne : g0 ≠ 0 := by
    rintro rfl
    simp at hg02
  set w : Fin (m + 1) → ℤ := fun i => u i / g0 with hw
  have huw : u = g0 • w := by
    funext i
    simp only [hw, Pi.smul_apply, smul_eq_mul]
    exact (Int.mul_ediv_cancel' (hdvd i)).symm
  have hwy : w ⬝ᵥ y0 = 1 := by
    have : g0 * (w ⬝ᵥ y0) = g0 * 1 := by
      rw [mul_one, ← smul_eq_mul, ← smul_dotProduct, ← huw, hy0]
    exact mul_left_cancel₀ hg0ne this
  have hy0' : y0 ⬝ᵥ (G *ᵥ v) = g0 := by rw [dotProduct_comm, ← hu, hy0]
  obtain ⟨U, hUker, hUspan, hUinj, hUsurj, hdet⟩ := complement_basis G w y0 hwy
  refine ⟨U, ?_, ?_, hUinj, hUsurj, ?_⟩
  · intro z
    rw [dotProduct_comm, huw, smul_dotProduct, hUker, smul_zero]
  · intro x hx
    apply hUspan
    rw [dotProduct_comm, huw, smul_dotProduct, smul_eq_mul] at hx
    exact (mul_eq_zero.1 hx).resolve_left hg0ne
  · have hkey : g0 ^ 2 * (Uᵀ * G * U).det = 2 * G.det := by
      rw [hdet]
      have h1 : g0 ^ 2 * (w ⬝ᵥ (G.adjugate *ᵥ w)) = u ⬝ᵥ (G.adjugate *ᵥ u) := by
        rw [huw, mulVec_smul, dotProduct_smul, smul_dotProduct, smul_eq_mul, smul_eq_mul]
        ring
      rw [h1]
      exact hadj
    have hcases : g0 = 1 ∨ g0 = -1 ∨ g0 = 2 ∨ g0 = -2 := by
      have hle := Int.le_of_dvd (by norm_num) hg02
      have hle' : -g0 ≤ 2 := Int.le_of_dvd (by norm_num) ((neg_dvd).2 hg02)
      have : g0 ≠ 0 := hg0ne
      omega
    rcases hcases with h | h | h | h
    · exact ⟨1, Or.inl rfl, by rw [← hkey, h], fun _ => ⟨y0, by rw [hy0', h]; decide⟩⟩
    · exact ⟨1, Or.inl rfl, by rw [← hkey, h]; norm_num, fun _ => ⟨y0, by rw [hy0', h]; decide⟩⟩
    · exact ⟨2, Or.inr rfl, by rw [← hkey, h], fun h => absurd h (by norm_num)⟩
    · exact ⟨2, Or.inr rfl, by rw [← hkey, h]; norm_num, fun h => absurd h (by norm_num)⟩


/-! ### The orthogonal-root iteration in any rank -/

/-- The state of the iteration: `S` mutually orthogonal norm-`2` vectors, `W` a basis of their
(primitive) complement, of determinant `≤ 2^|S|`; if the determinant did not drop at the last
step, a parity witness for one root. -/
def FSat {N : ℕ} (G : Matrix (Fin N) (Fin N) ℤ) (n : ℕ) (S : Finset (Fin N → ℤ))
    (W : Matrix (Fin N) (Fin n) ℤ) : Prop :=
  S.card + n = N ∧ (∀ s ∈ S, s ⬝ᵥ (G *ᵥ s) = 2) ∧
    (∀ s ∈ S, ∀ t ∈ S, s ≠ t → s ⬝ᵥ (G *ᵥ t) = 0) ∧
    (∀ z, ∀ s ∈ S, (W *ᵥ z) ⬝ᵥ (G *ᵥ s) = 0) ∧
    (∀ x, (∀ s ∈ S, x ⬝ᵥ (G *ᵥ s) = 0) → ∃ z, W *ᵥ z = x) ∧
    Function.Injective W.mulVec ∧ (∀ c : Fin n → ℤ, ∃ x, Wᵀ *ᵥ x = c) ∧
    (Wᵀ * G * W).det ≤ 2 ^ S.card ∧
    (S.card = 0 ∨ 2 * (Wᵀ * G * W).det ≤ 2 ^ S.card ∨
      ∃ s ∈ S, ∃ x : Fin N → ℤ, (∀ t ∈ S, t ≠ s → x ⬝ᵥ (G *ᵥ t) = 0) ∧ ¬ 2 ∣ x ⬝ᵥ (G *ᵥ s))

theorem fsat_init {N : ℕ} (G : Matrix (Fin N) (Fin N) ℤ) (hdet : G.det = 1) :
    FSat G N ∅ 1 := by
  refine ⟨by simp, by simp, by simp, by simp, fun x _ => ⟨x, one_mulVec x⟩,
    fun x y h => by simpa using h, fun c => ⟨c, by simp⟩, ?_, Or.inl (by simp)⟩
  simp [hdet]

theorem fsat_step {N : ℕ} (G : Matrix (Fin N) (Fin N) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin N → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) {n : ℕ} {S : Finset (Fin N → ℤ)}
    {W : Matrix (Fin N) (Fin (n + 1)) ℤ} (h : FSat G (n + 1) S W)
    (r : Fin (n + 1) → ℤ) (hr : r ⬝ᵥ ((Wᵀ * G * W) *ᵥ r) = 2) :
    ∃ (S' : Finset (Fin N → ℤ)) (W' : Matrix (Fin N) (Fin n) ℤ), FSat G n S' W' := by
  classical
  obtain ⟨hcard, hroots, horth, hperp, hspan, hinj, hsurj, hdetle, hext⟩ := h
  obtain ⟨hHs, hHp⟩ := gram_sub' G hsymm hpos W hinj
  set H := Wᵀ * G * W with hH
  obtain ⟨U, hUorth, hUspan, hUinj, hUsurj, g, hg, hgdet, hgw⟩ := root_complement_w H hHs r hr
  have hHpos := det_pos_of_posDef H hHs hHp
  obtain ⟨hUs, hUp⟩ := gram_sub' H hHs hHp U hUinj
  have hUpos := det_pos_of_posDef _ hUs hUp
  have hWr : (W *ᵥ r) ⬝ᵥ (G *ᵥ (W *ᵥ r)) = 2 := by rw [gram_bil]; exact hr
  have hnot : W *ᵥ r ∉ S := by
    intro hmem
    have := hperp r (W *ᵥ r) hmem
    rw [hWr] at this
    norm_num at this
  have e : (W * U)ᵀ * G * (W * U) = Uᵀ * H * U := by
    rw [hH, transpose_mul]
    simp only [Matrix.mul_assoc]
  refine ⟨insert (W *ᵥ r) S, W * U, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · rw [Finset.card_insert_of_notMem hnot]
    omega
  · intro s hs
    rcases Finset.mem_insert.1 hs with rfl | hs
    · exact hWr
    · exact hroots s hs
  · intro s hs t ht hst
    rcases Finset.mem_insert.1 hs with rfl | hs <;> rcases Finset.mem_insert.1 ht with rfl | ht
    · exact absurd rfl hst
    · exact hperp r t ht
    · rw [sym_dot G hsymm]
      exact hperp r s hs
    · exact horth s hs t ht hst
  · intro z s hs
    rw [← mulVec_mulVec]
    rcases Finset.mem_insert.1 hs with rfl | hs
    · rw [gram_bil]
      exact hUorth z
    · exact hperp _ s hs
  · intro x hx
    obtain ⟨a, ha⟩ := hspan x (fun s hs => hx s (Finset.mem_insert_of_mem hs))
    have h0 := hx (W *ᵥ r) (Finset.mem_insert_self _ _)
    rw [← ha, gram_bil] at h0
    obtain ⟨z, hz⟩ := hUspan a h0
    exact ⟨z, by rw [← mulVec_mulVec, hz, ha]⟩
  · intro z z' hzz
    rw [← mulVec_mulVec, ← mulVec_mulVec] at hzz
    exact hUinj (hinj hzz)
  · intro c
    obtain ⟨a, ha⟩ := hUsurj c
    obtain ⟨x, hx⟩ := hsurj a
    exact ⟨x, by rw [transpose_mul, ← mulVec_mulVec, hx, ha]⟩
  · rw [e, Finset.card_insert_of_notMem hnot, pow_succ]
    rcases hg with rfl | rfl <;> nlinarith
  · right
    rw [e, Finset.card_insert_of_notMem hnot, pow_succ]
    rcases hg with rfl | rfl
    · right
      obtain ⟨y, hy⟩ := hgw rfl
      refine ⟨W *ᵥ r, Finset.mem_insert_self _ _, W *ᵥ y, ?_, ?_⟩
      · intro t ht htne
        rcases Finset.mem_insert.1 ht with rfl | ht
        · exact absurd rfl htne
        · exact hperp y t ht
      · rw [gram_bil]; exact hy
    · left
      nlinarith

/-- **The orthogonal-root iteration.** Given a root oracle for all intermediate states, a
unimodular lattice of rank `N` contains `N` mutually orthogonal norm-`2` vectors. -/
theorem frame_driver {N : ℕ} (G : Matrix (Fin N) (Fin N) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin N → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (hdet : G.det = 1)
    (oracle : ∀ (n : ℕ) (S : Finset (Fin N → ℤ)) (W : Matrix (Fin N) (Fin (n + 1)) ℤ),
      FSat G (n + 1) S W → ∃ r : Fin (n + 1) → ℤ, r ⬝ᵥ ((Wᵀ * G * W) *ᵥ r) = 2) :
    ∃ S : Finset (Fin N → ℤ), S.card = N ∧ (∀ s ∈ S, s ⬝ᵥ (G *ᵥ s) = 2) ∧
      (∀ s ∈ S, ∀ t ∈ S, s ≠ t → s ⬝ᵥ (G *ᵥ t) = 0) := by
  have key : ∀ k, k ≤ N → ∃ S W, FSat G (N - k) S W := by
    intro k
    induction k with
    | zero => intro _; exact ⟨_, _, fsat_init G hdet⟩
    | succ k ih =>
      intro hk
      have e : N - k = (N - (k + 1)) + 1 := by omega
      obtain ⟨S, W, h⟩ : ∃ S W, FSat G (N - (k + 1) + 1) S W := by
        rw [← e]; exact ih (by omega)
      obtain ⟨r, hr⟩ := oracle _ S W h
      exact fsat_step G hsymm hpos h r hr
  obtain ⟨S, W, hcard, hroots, horth, -⟩ := key N le_rfl
  exact ⟨S, by simpa using hcard, hroots, horth⟩

/-- **Frame matrix.** `N` mutually orthogonal norm-`2` vectors of a lattice of rank `N` give an
integral `V` with `Vᵀ G V = 2·1` and `V Vᵀ G = 2·1`. -/
theorem frame_matrix_of {N : ℕ} (G : Matrix (Fin N) (Fin N) ℤ) (S : Finset (Fin N → ℤ))
    (hcard : S.card = N) (hroots : ∀ s ∈ S, s ⬝ᵥ (G *ᵥ s) = 2)
    (horth : ∀ s ∈ S, ∀ t ∈ S, s ≠ t → s ⬝ᵥ (G *ᵥ t) = 0) :
    ∃ V : Matrix (Fin N) (Fin N) ℤ, Vᵀ * G * V = (2 : ℤ) • (1 : Matrix (Fin N) (Fin N) ℤ) ∧
      V * Vᵀ * G = (2 : ℤ) • (1 : Matrix (Fin N) (Fin N) ℤ) := by
  classical
  let e : Fin N ≃ S := (S.equivFinOfCardEq hcard).symm
  let V : Matrix (Fin N) (Fin N) ℤ := Matrix.of fun i j => (e j : Fin N → ℤ) i
  have hcol : ∀ j k, ((Vᵀ * G * V) j k) = (e j : Fin N → ℤ) ⬝ᵥ (G *ᵥ (e k : Fin N → ℤ)) := by
    intro j k
    simp only [mul_apply, transpose_apply, V, of_apply, dotProduct, mulVec, Finset.mul_sum,
      Finset.sum_mul]
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro a _
    apply Finset.sum_congr rfl
    intro b _
    ring
  have h1 : Vᵀ * G * V = (2 : ℤ) • (1 : Matrix (Fin N) (Fin N) ℤ) := by
    ext j k
    rw [hcol, Matrix.smul_apply, one_apply, smul_eq_mul]
    by_cases hjk : j = k
    · subst hjk
      rw [if_pos rfl, hroots _ (e j).2]
      norm_num
    · rw [if_neg hjk, mul_zero]
      apply horth _ (e j).2 _ (e k).2
      intro h
      exact hjk (e.injective (Subtype.ext h))
  refine ⟨V, h1, ?_⟩
  let φ : Matrix (Fin N) (Fin N) ℤ →+* Matrix (Fin N) (Fin N) ℚ := (Int.castRingHom ℚ).mapMatrix
  have h1q : φ (Vᵀ * G) * φ V = (2 : ℚ) • (1 : Matrix (Fin N) (Fin N) ℚ) := by
    rw [← map_mul, h1]
    ext i j
    simp only [φ, RingHom.mapMatrix_apply, map_apply, Matrix.smul_apply, one_apply, smul_eq_mul,
      Int.coe_castRingHom]
    split_ifs <;> simp
  have hq : ((1 / 2 : ℚ) • φ (Vᵀ * G)) * φ V = 1 := by
    rw [Matrix.smul_mul, h1q, smul_smul]
    norm_num
  have hq' : φ V * ((1 / 2 : ℚ) • φ (Vᵀ * G)) = 1 := mul_eq_one_comm.mp hq
  rw [Matrix.mul_smul, ← map_mul] at hq'
  have h2 : φ (V * (Vᵀ * G)) = (2 : ℚ) • (1 : Matrix (Fin N) (Fin N) ℚ) := by
    have := congrArg (fun M => (2 : ℚ) • M) hq'
    try simp only at this
    rw [smul_smul, show (2 : ℚ) * (1 / 2) = 1 by norm_num, one_smul] at this
    exact this
  ext i j
  have h3 := congrFun (congrFun h2 i) j
  simp only [φ, RingHom.mapMatrix_apply, map_apply, Int.coe_castRingHom, Matrix.smul_apply,
    one_apply, smul_eq_mul] at h3
  rw [Matrix.mul_assoc, Matrix.smul_apply, one_apply, smul_eq_mul]
  split_ifs at h3 ⊢ <;> exact_mod_cast h3


/-! ### Frame coordinates in any rank -/

section FrameN

variable {N : ℕ} {G V : Matrix (Fin N) (Fin N) ℤ}

/-- In frame coordinates `m(y) = Vᵀ G y` the form becomes `m(y)·m(z) = 2 (y·Gz)`. -/
lemma frameN_inner (hsymm : Gᵀ = G)
    (hVV : V * Vᵀ * G = (2 : ℤ) • (1 : Matrix (Fin N) (Fin N) ℤ)) (y z : Fin N → ℤ) :
    ((Vᵀ * G) *ᵥ y) ⬝ᵥ ((Vᵀ * G) *ᵥ z) = 2 * (y ⬝ᵥ (G *ᵥ z)) := by
  have hAA : (Vᵀ * G)ᵀ * (Vᵀ * G) = (2 : ℤ) • G := by
    rw [transpose_mul, transpose_transpose, hsymm]
    rw [show G * V * (Vᵀ * G) = G * (V * Vᵀ * G) by simp only [Matrix.mul_assoc]]
    rw [hVV, Matrix.mul_smul, Matrix.mul_one]
  rw [← vecMul_transpose, ← dotProduct_mulVec, mulVec_mulVec, hAA, smul_mulVec, dotProduct_smul,
    smul_eq_mul]

lemma frameN_coord_V (hVGV : Vᵀ * G * V = (2 : ℤ) • (1 : Matrix (Fin N) (Fin N) ℤ))
    (t : Fin N → ℤ) : (Vᵀ * G) *ᵥ (V *ᵥ t) = (2 : ℤ) • t := by
  rw [mulVec_mulVec, hVGV, smul_mulVec, one_mulVec]

/-- Parity closure of the frame image. -/
lemma frameN_lift (hVGV : Vᵀ * G * V = (2 : ℤ) • (1 : Matrix (Fin N) (Fin N) ℤ))
    (y : Fin N → ℤ) (D : Fin N → ℤ) (hD : ∀ i, 2 ∣ D i - ((Vᵀ * G) *ᵥ y) i) :
    ∃ y' : Fin N → ℤ, (Vᵀ * G) *ᵥ y' = D := by
  choose t ht using hD
  refine ⟨y + V *ᵥ t, ?_⟩
  rw [mulVec_add, frameN_coord_V hVGV]
  funext i
  simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]
  linarith [ht i]

/-- Self-duality of the frame image. -/
lemma frameN_selfdual (hsymm : Gᵀ = G) (hdet : G.det = 1)
    (hVGV : Vᵀ * G * V = (2 : ℤ) • (1 : Matrix (Fin N) (Fin N) ℤ))
    (D : Fin N → ℤ) (hD : ∀ y, 2 ∣ D ⬝ᵥ ((Vᵀ * G) *ᵥ y)) :
    ∃ y : Fin N → ℤ, (Vᵀ * G) *ᵥ y = D := by
  have hw : ∀ i, 2 ∣ (G *ᵥ (V *ᵥ D)) i := by
    intro i
    have hsym : ∀ a b, G a b = G b a := fun a b => by
      have := congrFun (congrFun hsymm b) a
      simpa [transpose_apply] using this
    have h := hD (Pi.single i 1)
    have e : (G *ᵥ (V *ᵥ D)) i = D ⬝ᵥ ((Vᵀ * G) *ᵥ Pi.single i 1) := by
      simp only [mulVec, dotProduct, mul_apply, transpose_apply, Pi.single_apply, mul_ite,
        mul_one, mul_zero, Finset.sum_ite_eq', Finset.mem_univ, if_true, Finset.mul_sum]
      rw [Finset.sum_comm]
      apply Finset.sum_congr rfl
      intro k _
      apply Finset.sum_congr rfl
      intro l _
      rw [hsym]
      ring
    rw [e]
    exact h
  choose w hw using hw
  have hadj : G.adjugate * G = 1 := by
    rw [adjugate_mul, hdet, one_smul]
  refine ⟨G.adjugate *ᵥ w, ?_⟩
  have hVD : V *ᵥ D = (2 : ℤ) • (G.adjugate *ᵥ w) := by
    have : G *ᵥ (V *ᵥ D) = (2 : ℤ) • w := funext fun i => by simp [hw i]
    calc V *ᵥ D = G.adjugate *ᵥ (G *ᵥ (V *ᵥ D)) := by
          rw [mulVec_mulVec (V *ᵥ D) G.adjugate G, hadj, one_mulVec]
      _ = G.adjugate *ᵥ ((2 : ℤ) • w) := by rw [this]
      _ = (2 : ℤ) • (G.adjugate *ᵥ w) := mulVec_smul _ _ _
  have h3 : (2 : ℤ) • ((Vᵀ * G) *ᵥ (G.adjugate *ᵥ w)) = (2 : ℤ) • D := by
    rw [← mulVec_smul, ← hVD, mulVec_mulVec, hVGV, smul_mulVec, one_mulVec]
  funext i
  have := congrFun h3 i
  simp only [Pi.smul_apply, smul_eq_mul] at this
  omega

end FrameN

/-- The set of odd coordinates. -/
def oddSet {N : ℕ} (D : Fin N → ℤ) : Finset (Fin N) := Finset.univ.filter (fun j => ¬ 2 ∣ D j)

/-- `D·D ≡ #(odd coordinates) (mod 4)`. -/
lemma dot_self_mod_four {N : ℕ} (D : Fin N → ℤ) : 4 ∣ D ⬝ᵥ D - ((oddSet D).card : ℤ) := by
  classical
  have hc : ((oddSet D).card : ℤ) = ∑ j, (if ¬ 2 ∣ D j then (1 : ℤ) else 0) := by
    rw [oddSet, Finset.card_filter]; push_cast; rfl
  rw [hc, dotProduct, ← Finset.sum_sub_distrib]
  apply Finset.dvd_sum
  intro j _
  rcases Int.emod_two_eq_zero_or_one (D j) with h | h
  · have h2 : 2 ∣ D j := Int.dvd_of_emod_eq_zero h
    rw [if_neg (not_not.2 h2)]
    obtain ⟨t, ht⟩ := h2
    exact ⟨t * t, by rw [ht]; ring⟩
  · have h2 : ¬ 2 ∣ D j := by omega
    rw [if_pos h2]
    obtain ⟨t, ht⟩ : ∃ t, D j = 2 * t + 1 := ⟨D j / 2, by omega⟩
    exact ⟨t * t + t, by rw [ht]; ring⟩

/-! ### Unimodular lattices of rank 8 without norm-one vectors are even -/

/-- Powers of two dividing `2ᵐ`. -/
lemma pow_two_of_dvd {m : ℕ} (d : ℤ) (hd : 0 < d) (h : d ∣ 2 ^ m) : ∃ j ≤ m, d = 2 ^ j := by
  have h' : d.natAbs ∣ 2 ^ m := by
    have := Int.natAbs_dvd_natAbs.2 h
    simpa [Int.natAbs_pow] using this
  obtain ⟨j, hj, hjd⟩ := (Nat.dvd_prime_pow Nat.prime_two).1 h'
  refine ⟨j, hj, ?_⟩
  have : (d.natAbs : ℤ) = d := Int.natAbs_of_nonneg hd.le
  rw [← this, hjd]
  push_cast; rfl

/-- `num_check` with a determinant bound. -/
lemma num_le (m a : ℕ) (c : ℚ) (hc : 0 < c)
    (h : gsq m * 2 ^ a < (3141592 / 1000000 : ℚ) ^ (m - m % 2) * c ^ m) (D : ℝ)
    (hD : D ≤ 2 ^ a) : Real.Gamma ((m : ℝ) / 2 + 2) ^ 2 * D < (Real.pi * c) ^ m :=
  lt_of_le_of_lt (mul_le_mul_of_nonneg_left hD (sq_nonneg _)) (num_check m a c hc h)

/-- The root oracle for the odd frame iteration in rank `8`: the complement (rank `m`,
`2`-elementary, determinant `≤ 2^(8-m)`, no vector of norm `1`) has a vector of norm `2`. -/
theorem oracle_odd8 (m : ℕ) (hm1 : 1 ≤ m) (hm8 : m ≤ 8) (H : Matrix (Fin m) (Fin m) ℤ)
    (hs : Hᵀ = H) (hp : ∀ x : Fin m → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (H *ᵥ x))
    (hno1 : ∀ u, u ⬝ᵥ (H *ᵥ u) ≠ 1) (hdle : H.det ≤ 2 ^ (8 - m))
    (A : Matrix (Fin m) (Fin m) ℤ) (hHA : H * A = (2 : ℤ) • (1 : Matrix (Fin m) (Fin m) ℤ)) :
    ∃ r, r ⬝ᵥ (H *ᵥ r) = 2 := by
  have hpos := det_pos_of_posDef H hs hp
  obtain ⟨j, hj, hjd⟩ := pow_two_of_dvd H.det hpos (det_dvd_of_two_elem H A hHA)
  have hj8 : 2 ^ j ≤ (2 : ℤ) ^ (8 - m) := hjd ▸ hdle
  have hj8' : j ≤ 8 - m := by
    by_contra hc
    have : (2 : ℤ) ^ (8 - m) < 2 ^ j := pow_lt_pow_right₀ (by norm_num) (by omega)
    linarith
  by_cases h44 : m = 4 ∧ j = 4
  · obtain ⟨rfl, rfl⟩ := h44
    obtain ⟨hH, hA1⟩ := rescale_of_two_elem H A hHA (by rw [hjd])
    set K := A.adjugate
    have hKs : Kᵀ = K := by
      ext a b
      have := congrFun (congrFun hs a) b
      rw [hH] at this
      simp only [transpose_apply, Matrix.smul_apply, smul_eq_mul] at this
      simp only [transpose_apply]
      omega
    have hq : ∀ u, u ⬝ᵥ (H *ᵥ u) = 2 * (u ⬝ᵥ (K *ᵥ u)) := by
      intro u; rw [hH, smul_mulVec, dotProduct_smul, smul_eq_mul]
    have hKp : ∀ x : Fin 4 → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (K *ᵥ x) := by
      intro x hx; have := hp x hx; rw [hq] at this; omega
    obtain ⟨u, hu⟩ := exists_one_blichfeldt (by norm_num) K hKs hKp (by
      rw [hA1]; push_cast
      have := num_check 4 0 1 (by norm_num) (by norm_num [gsq])
      simpa using this)
    exact ⟨u, by rw [hq, hu]; norm_num⟩
  · have hdet : (H.det : ℝ) ≤ 2 ^ (if m = 4 then 3 else min m (8 - m)) := by
      have hjle : j ≤ (if m = 4 then 3 else min m (8 - m)) := by
        split_ifs with h4
        · subst h4; omega
        · omega
      rw [hjd]; push_cast
      exact pow_le_pow_right₀ (by norm_num) hjle
    obtain ⟨x, hx0, hx⟩ := exists_le_two_blichfeldt (by omega) H hs hp (by
      interval_cases m
      · have h := num_le 1 1 (3/2) (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
        push_cast at h ⊢; exact h
      · have h := num_le 2 2 (3/2) (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
        push_cast at h ⊢; exact h
      · have h := num_le 3 3 (3/2) (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
        push_cast at h ⊢; exact h
      · have h := num_le 4 3 (3/2) (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
        push_cast at h ⊢; exact h
      · have h := num_le 5 3 (3/2) (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
        push_cast at h ⊢; exact h
      · have h := num_le 6 2 (3/2) (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
        push_cast at h ⊢; exact h
      · have h := num_le 7 1 (3/2) (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
        push_cast at h ⊢; exact h
      · have h := num_le 8 0 (3/2) (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
        push_cast at h ⊢; exact h)
    exact ⟨x, by have := hp x hx0; have := hno1 x; omega⟩


/-- Adding the all-ones vector complements the odd set. -/
lemma oddSet_add_one {N : ℕ} (D : Fin N → ℤ) :
    (oddSet (D + fun _ => 1)).card = N - (oddSet D).card := by
  classical
  have : oddSet (D + fun _ => 1) = Finset.univ \ oddSet D := by
    ext j
    simp only [oddSet, Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_sdiff,
      Pi.add_apply]
    omega
  rw [this, Finset.card_sdiff_of_subset (Finset.subset_univ _), Finset.card_univ, Fintype.card_fin]

/-- A frame coordinate vector with exactly two odd coordinates gives a vector of norm `1`. -/
lemma norm_one_of_oddSet_two {N : ℕ} {G V : Matrix (Fin N) (Fin N) ℤ} (hsymm : Gᵀ = G)
    (hVGV : Vᵀ * G * V = (2 : ℤ) • (1 : Matrix (Fin N) (Fin N) ℤ))
    (hVV : V * Vᵀ * G = (2 : ℤ) • (1 : Matrix (Fin N) (Fin N) ℤ)) (y : Fin N → ℤ)
    (h2 : (oddSet ((Vᵀ * G) *ᵥ y)).card = 2) : ∃ y', y' ⬝ᵥ (G *ᵥ y') = 1 := by
  classical
  obtain ⟨j, k, hjk, hjkset⟩ := Finset.card_eq_two.1 h2
  set D : Fin N → ℤ := Pi.single j 1 + Pi.single k 1 with hD
  obtain ⟨y', hy'⟩ := frameN_lift hVGV y D (by
    intro i
    have hi : i ∈ oddSet ((Vᵀ * G) *ᵥ y) ↔ i = j ∨ i = k := by
      rw [hjkset]; simp
    simp only [oddSet, Finset.mem_filter, Finset.mem_univ, true_and] at hi
    rcases eq_or_ne i j with rfl | hij
    · have := hi.2 (Or.inl rfl)
      simp only [hD, Pi.add_apply, Pi.single_eq_same, Pi.single_eq_of_ne hjk]
      omega
    · rcases eq_or_ne i k with rfl | hik
      · have := hi.2 (Or.inr rfl)
        simp only [hD, Pi.add_apply, Pi.single_eq_same, Pi.single_eq_of_ne hij]
        omega
      · have : 2 ∣ ((Vᵀ * G) *ᵥ y) i := by
          by_contra hc; rcases hi.1 hc with h | h <;> contradiction
        simp only [hD, Pi.add_apply, Pi.single_eq_of_ne hij, Pi.single_eq_of_ne hik]
        omega)
  refine ⟨y', ?_⟩
  have h := frameN_inner hsymm hVV y' y'
  rw [hy'] at h
  have hDD : D ⬝ᵥ D = 2 := by
    rw [hD, add_dotProduct, dotProduct_add, dotProduct_add]
    simp [dotProduct, Pi.single_apply, hjk, Ne.symm hjk]
  omega

/-- **A unimodular lattice of rank `8` without vectors of norm `1` is even.** -/
theorem unimodular_eight_even (K : Matrix (Fin 8) (Fin 8) ℤ) (hs : Kᵀ = K)
    (hp : ∀ x : Fin 8 → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (K *ᵥ x)) (hdet : K.det = 1)
    (hno1 : ∀ u, u ⬝ᵥ (K *ᵥ u) ≠ 1) : ∀ y, 2 ∣ y ⬝ᵥ (K *ᵥ y) := by
  classical
  obtain ⟨S, hcard, hroots, horth⟩ := frame_driver K hs hp hdet (by
    intro n S W h
    obtain ⟨hcard, hroots, horth, hperp, hspan, hinj, hsurj, hdetle, -⟩ := h
    obtain ⟨hHs, hHp⟩ := gram_sub' K hs hp W hinj
    obtain ⟨A, hA⟩ := two_elem K hdet S hroots horth W hperp hspan hsurj
    exact oracle_odd8 (n + 1) (by omega) (by omega) _ hHs hHp
      (fun u => by rw [← gram_bil]; exact hno1 _)
      (by rw [show 8 - (n + 1) = S.card by omega]; exact hdetle) A hA)
  obtain ⟨V, hVGV, hVV⟩ := frame_matrix_of K S hcard hroots horth
  -- the all-ones frame coordinate vector
  obtain ⟨y1, hy1⟩ := frameN_selfdual hs hdet hVGV (fun _ => 1) (by
    intro z
    have h4 := dot_self_mod_four ((Vᵀ * K) *ᵥ z)
    have hin := frameN_inner hs hVV z z
    have hpar : 2 ∣ (fun _ => (1 : ℤ)) ⬝ᵥ ((Vᵀ * K) *ᵥ z) -
        ((Vᵀ * K) *ᵥ z) ⬝ᵥ ((Vᵀ * K) *ᵥ z) := by
      simp only [dotProduct, one_mul, ← Finset.sum_sub_distrib]
      apply Finset.dvd_sum
      intro j _
      obtain ⟨t, ht⟩ : ∃ t, ((Vᵀ * K) *ᵥ z) j = 2 * t ∨ ((Vᵀ * K) *ᵥ z) j = 2 * t + 1 :=
        ⟨((Vᵀ * K) *ᵥ z) j / 2, by omega⟩
      rcases ht with ht | ht <;> rw [ht]
      · exact ⟨t - 2 * t * t, by ring⟩
      · exact ⟨-t - 2 * t * t, by ring⟩
    omega)
  intro y
  by_contra hodd
  set m := (Vᵀ * K) *ᵥ y with hm
  have hin := frameN_inner hs hVV y y
  rw [← hm] at hin
  have h4 := dot_self_mod_four m
  have hle : (oddSet m).card ≤ 8 := by
    simpa using Finset.card_le_univ (oddSet m)
  have hcases : (oddSet m).card = 2 ∨ (oddSet m).card = 6 := by omega
  rcases hcases with h2 | h6
  · obtain ⟨y', hy'⟩ := norm_one_of_oddSet_two hs hVGV hVV y h2
    exact hno1 y' hy'
  · have h2 : (oddSet ((Vᵀ * K) *ᵥ (y + y1))).card = 2 := by
      rw [mulVec_add, ← hm, hy1, oddSet_add_one, h6]
    obtain ⟨y', hy'⟩ := norm_one_of_oddSet_two hs hVGV hVV _ h2
    exact hno1 y' hy'


/-! ### Orthogonal frames of roots in even unimodular lattices of rank 16 -/

/-- The Blichfeldt part of the root oracle in rank `16`. -/
theorem oracle_even16 (m : ℕ) (hm1 : 1 ≤ m) (hm16 : m ≤ 16) (H : Matrix (Fin m) (Fin m) ℤ)
    (hs : Hᵀ = H) (hp : ∀ x : Fin m → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (H *ᵥ x)) (heven : ∀ i, 2 ∣ H i i)
    (j : ℕ) (hjd : H.det = 2 ^ j) (hj : j ≤ m) (hj' : j ≤ 16 - m) (hnot : ¬ (m = 8 ∧ j = 8)) :
    ∃ r, r ⬝ᵥ (H *ᵥ r) = 2 := by
  have hdet : (H.det : ℝ) ≤ 2 ^ (if m = 8 then 7 else min m (16 - m)) := by
    have hjle : j ≤ (if m = 8 then 7 else min m (16 - m)) := by
      split_ifs with h8
      · subst h8; omega
      · omega
    rw [hjd]; push_cast
    exact pow_le_pow_right₀ (by norm_num) hjle
  apply exists_root_blichfeldt (by omega) H hs hp heven
  interval_cases m
  · have h := num_le 1 1 2 (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
    push_cast at h ⊢; exact h
  · have h := num_le 2 2 2 (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
    push_cast at h ⊢; exact h
  · have h := num_le 3 3 2 (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
    push_cast at h ⊢; exact h
  · have h := num_le 4 4 2 (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
    push_cast at h ⊢; exact h
  · have h := num_le 5 5 2 (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
    push_cast at h ⊢; exact h
  · have h := num_le 6 6 2 (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
    push_cast at h ⊢; exact h
  · have h := num_le 7 7 2 (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
    push_cast at h ⊢; exact h
  · have h := num_le 8 7 2 (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
    push_cast at h ⊢; exact h
  · have h := num_le 9 7 2 (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
    push_cast at h ⊢; exact h
  · have h := num_le 10 6 2 (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
    push_cast at h ⊢; exact h
  · have h := num_le 11 5 2 (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
    push_cast at h ⊢; exact h
  · have h := num_le 12 4 2 (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
    push_cast at h ⊢; exact h
  · have h := num_le 13 3 2 (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
    push_cast at h ⊢; exact h
  · have h := num_le 14 2 2 (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
    push_cast at h ⊢; exact h
  · have h := num_le 15 1 2 (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
    push_cast at h ⊢; exact h
  · have h := num_le 16 0 2 (by norm_num) (by norm_num [gsq]) _ (le_trans hdet (by norm_num))
    push_cast at h ⊢; exact h

/-- **Every even unimodular lattice of rank 16 contains 16 mutually orthogonal roots.** -/
theorem exists_root_frame16 (G : Matrix (Fin 16) (Fin 16) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin 16 → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (heven : ∀ i, 2 ∣ G i i)
    (hdet : G.det = 1) :
    ∃ S : Finset (Fin 16 → ℤ), S.card = 16 ∧ (∀ s ∈ S, s ⬝ᵥ (G *ᵥ s) = 2) ∧
      (∀ s ∈ S, ∀ t ∈ S, s ≠ t → s ⬝ᵥ (G *ᵥ t) = 0) := by
  classical
  apply frame_driver G hsymm hpos hdet
  intro n S W h
  obtain ⟨hcard, hroots, horth, hperp, hspan, hinj, hsurj, hdetle, hext⟩ := h
  obtain ⟨hHs, hHp, hHe⟩ := gram_sub G hsymm hpos heven W hinj
  obtain ⟨A, hA⟩ := two_elem G hdet S hroots horth W hperp hspan hsurj
  set H := Wᵀ * G * W with hH
  have hHpos := det_pos_of_posDef H hHs hHp
  obtain ⟨j, hj, hjd⟩ := pow_two_of_dvd H.det hHpos (det_dvd_of_two_elem H A hA)
  have hcard' : S.card = 16 - (n + 1) := by omega
  have hj' : j ≤ 16 - (n + 1) := by
    by_contra hc
    have : (2 : ℤ) ^ S.card < 2 ^ j := pow_lt_pow_right₀ (by norm_num) (by omega)
    rw [← hjd] at this
    linarith
  by_cases h88 : n + 1 = 8 ∧ j = 8
  · obtain ⟨hn8, hj8⟩ := h88
    have hn : n = 7 := by omega
    subst hn
    subst hj8
    have hc8 : S.card = 8 := by omega
    -- the parity witness
    obtain ⟨s, hsS, x, hx0, hxodd⟩ : ∃ s ∈ S, ∃ x : Fin 16 → ℤ,
        (∀ t ∈ S, t ≠ s → x ⬝ᵥ (G *ᵥ t) = 0) ∧ ¬ 2 ∣ x ⬝ᵥ (G *ᵥ s) := by
      rcases hext with h0 | h2 | hw
      · omega
      · rw [hjd, hc8] at h2; norm_num at h2
      · exact hw
    obtain ⟨hHK, hK1⟩ := rescale_of_two_elem H A hA (by rw [hjd])
    set K := A.adjugate with hK
    have hKs : Kᵀ = K := by
      ext a b
      have := congrFun (congrFun hHs a) b
      rw [hHK] at this
      simp only [transpose_apply, Matrix.smul_apply, smul_eq_mul] at this
      simp only [transpose_apply]
      omega
    have hq : ∀ u, u ⬝ᵥ (H *ᵥ u) = 2 * (u ⬝ᵥ (K *ᵥ u)) := by
      intro u; rw [hHK, smul_mulVec, dotProduct_smul, smul_eq_mul]
    have hKp : ∀ u : Fin 8 → ℤ, u ≠ 0 → 0 < u ⬝ᵥ (K *ᵥ u) := by
      intro u hu; have := hHp u hu; rw [hq] at this; omega
    by_cases hone : ∃ u, u ⬝ᵥ (K *ᵥ u) = 1
    · obtain ⟨u, hu⟩ := hone
      exact ⟨u, by rw [hq, hu]; norm_num⟩
    · push_neg at hone
      have hKe := unimodular_eight_even K hKs hKp hK1 hone
      exfalso
      set c := x ⬝ᵥ (G *ᵥ s) with hc
      set z := (2 : ℤ) • x - c • s with hz
      have hzperp : ∀ t ∈ S, z ⬝ᵥ (G *ᵥ t) = 0 := by
        intro t ht
        rw [hz, sub_dotProduct, smul_dotProduct, smul_dotProduct, smul_eq_mul, smul_eq_mul]
        by_cases hts : t = s
        · subst hts; rw [hroots t ht, ← hc]; ring
        · rw [hx0 t ht hts, horth s hsS t ht (Ne.symm hts)]; ring
      obtain ⟨u, hu⟩ := hspan z hzperp
      have hzz : z ⬝ᵥ (G *ᵥ z) = 2 * (u ⬝ᵥ (K *ᵥ u)) := by
        rw [← hu, gram_bil, hq]
      have hsx : s ⬝ᵥ (G *ᵥ x) = c := by rw [sym_dot G hsymm]
      have hzz' : z ⬝ᵥ (G *ᵥ z) = 4 * (x ⬝ᵥ (G *ᵥ x)) - 2 * c * c := by
        rw [hz]
        simp only [mulVec_sub, mulVec_smul, sub_dotProduct, dotProduct_sub, smul_dotProduct,
          dotProduct_smul, smul_eq_mul, hsx, hroots s hsS, ← hc]
        ring
      obtain ⟨k, hk⟩ := hKe u
      have : 2 ∣ c * c := ⟨x ⬝ᵥ (G *ᵥ x) - k, by linarith⟩
      exact hxodd (Int.Prime.dvd_mul' (by norm_num) this |>.elim id id)
  · exact oracle_even16 (n + 1) (by omega) (by omega) H hHs hHp hHe j hjd hj hj' h88

end B905.LatticeL.R34
