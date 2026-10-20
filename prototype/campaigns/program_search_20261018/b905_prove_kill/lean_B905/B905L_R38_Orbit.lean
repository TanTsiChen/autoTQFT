import B905L_R38_Sharp

/-!
# Round 38 (part 2): frame preservation by orbit counting

* `exists_fixed_of_odd`: an action of the elementary abelian 2-group `F₂^r` on a finite set of
  **odd** cardinality has a fixed point (orbit counting: every orbit has size a power of 2).
* `IsNormFrame G N m F`: `F` is a frame of `2N` lattice vectors `±f_k` of norm `2m`
  (closed under negation, pairwise orthogonal unless equal or opposite).
* `isNormFrame_image`: isometries map frames to frames.
* `frame_fixed_of_odd`: if the frames of a given type form a finite set of odd size, every
  lifted action (more generally every `F₂^r`-family of isometries `S` with `S 0 = 1`,
  `S (a + b) = S a * S b`) fixes one of them, i.e. all `S a` permute `±f_k` among themselves.
* `frame_fixed_unique`: if there is exactly one frame (e.g. the 48 roots of `A1²⁴`), it is fixed.
-/

open Matrix

namespace B905.LatticeL
namespace R38

section Orbit

variable {r : ℕ} {α : Type*} [Finite α]

/-- **Orbit counting for `F₂^r`.**  An action of `F₂^r` on a finite set of odd cardinality has a
fixed point. -/
theorem exists_fixed_of_odd (act : (Fin r → ZMod 2) → α → α) (h0 : ∀ x, act 0 x = x)
    (hadd : ∀ a b x, act (a + b) x = act a (act b x)) (hodd : Odd (Nat.card α)) :
    ∃ x, ∀ a, act a x = x := by
  classical
  letI : MulAction (Multiplicative (Fin r → ZMod 2)) α :=
    { smul := fun g x => act (Multiplicative.toAdd g) x
      one_smul := fun x => h0 x
      mul_smul := fun g h x => hadd (Multiplicative.toAdd g) (Multiplicative.toAdd h) x }
  haveI : Fact (Nat.Prime 2) := ⟨Nat.prime_two⟩
  have hP : IsPGroup 2 (Multiplicative (Fin r → ZMod 2)) := by
    apply IsPGroup.of_card (n := r)
    rw [Nat.card_eq_fintype_card]
    simp
  have hmod := hP.card_modEq_card_fixedPoints α
  have hne : Nat.card (MulAction.fixedPoints (Multiplicative (Fin r → ZMod 2)) α) ≠ 0 := by
    intro h0'
    rw [h0'] at hmod
    have := Nat.odd_iff.mp hodd
    unfold Nat.ModEq at hmod
    omega
  haveI : Nonempty (MulAction.fixedPoints (Multiplicative (Fin r → ZMod 2)) α) := by
    haveI : Finite (MulAction.fixedPoints (Multiplicative (Fin r → ZMod 2)) α) := inferInstance
    exact (Nat.card_ne_zero.mp hne).1
  obtain ⟨⟨x, hx⟩⟩ := this
  exact ⟨x, fun a => hx (Multiplicative.ofAdd a)⟩

end Orbit

section Frames

variable {c : ℕ}

/-- A **frame** of type `(N, m)` in the lattice with Gram matrix `G`: a set `F` of `2N` vectors,
closed under negation, all of norm `2m`, pairwise orthogonal unless equal or opposite. -/
def IsNormFrame (G : Matrix (Fin c) (Fin c) ℤ) (N m : ℕ) (F : Finset (Fin c → ℤ)) : Prop :=
  F.card = 2 * N ∧ (∀ x ∈ F, -x ∈ F) ∧ (∀ x ∈ F, x ⬝ᵥ (G *ᵥ x) = 2 * m) ∧
    ∀ x ∈ F, ∀ y ∈ F, y ≠ x → y ≠ -x → x ⬝ᵥ (G *ᵥ y) = 0

lemma isometry_dot {G S : Matrix (Fin c) (Fin c) ℤ} (hS : Sᵀ * G * S = G) (x y : Fin c → ℤ) :
    (S *ᵥ x) ⬝ᵥ (G *ᵥ (S *ᵥ y)) = x ⬝ᵥ (G *ᵥ y) := by
  rw [Matrix.mulVec_mulVec, Matrix.dotProduct_mulVec, Matrix.vecMul_mulVec, ← Matrix.dotProduct_mulVec,
    ← Matrix.mul_assoc, hS]

/-- Image of a vector set under a matrix. -/
def imgF (S : Matrix (Fin c) (Fin c) ℤ) (F : Finset (Fin c → ℤ)) : Finset (Fin c → ℤ) :=
  F.image (fun x => S *ᵥ x)

lemma imgF_one (F : Finset (Fin c → ℤ)) : imgF 1 F = F := by
  simp [imgF]

lemma imgF_mul (S T : Matrix (Fin c) (Fin c) ℤ) (F : Finset (Fin c → ℤ)) :
    imgF (S * T) F = imgF S (imgF T F) := by
  simp [imgF, Finset.image_image, Function.comp_def, Matrix.mulVec_mulVec]

/-- Isometries with a left inverse map frames to frames. -/
lemma isNormFrame_image {G S Sinv : Matrix (Fin c) (Fin c) ℤ} (hS : Sᵀ * G * S = G)
    (hinv : Sinv * S = 1) {N m : ℕ} {F : Finset (Fin c → ℤ)} (hF : IsNormFrame G N m F) :
    IsNormFrame G N m (imgF S F) := by
  obtain ⟨hc, hneg, hnorm, horth⟩ := hF
  have hinj : Function.Injective (fun x : Fin c → ℤ => S *ᵥ x) := by
    intro x y h
    have := congrArg (fun v => Sinv *ᵥ v) h
    simpa [Matrix.mulVec_mulVec, hinv] using this
  refine ⟨?_, ?_, ?_, ?_⟩
  · rw [imgF, Finset.card_image_of_injective _ hinj, hc]
  · intro y hy
    obtain ⟨x, hx, rfl⟩ := Finset.mem_image.mp hy
    exact Finset.mem_image.mpr ⟨-x, hneg x hx, by simp [Matrix.mulVec_neg]⟩
  · intro y hy
    obtain ⟨x, hx, rfl⟩ := Finset.mem_image.mp hy
    rw [isometry_dot hS]; exact hnorm x hx
  · intro y hy y' hy' h1 h2
    obtain ⟨x, hx, rfl⟩ := Finset.mem_image.mp hy
    obtain ⟨x', hx', rfl⟩ := Finset.mem_image.mp hy'
    rw [isometry_dot hS]
    refine horth x hx x' hx' (fun e => h1 (by rw [e])) (fun e => h2 ?_)
    rw [e, Matrix.mulVec_neg]

variable {r : ℕ}

/-- **Frame preservation.**  Let `S : F₂^r → GL(ℤ^c)` be a homomorphism into the isometry group
of `G` (e.g. the matrix part of a lifted action).  If the frames of type `(N, m)` are exactly the
members of a finite set `𝓕` of **odd** cardinality, then some frame `F ∈ 𝓕` is fixed by every
`S a`: each `S a` permutes the vectors `±f_k` of `F`. -/
theorem frame_fixed_of_odd (G : Matrix (Fin c) (Fin c) ℤ) (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ)
    (S_zero : S 0 = 1) (S_add : ∀ a b, S (a + b) = S a * S b)
    (hiso : ∀ a, (S a)ᵀ * G * S a = G) (N m : ℕ) (𝓕 : Finset (Finset (Fin c → ℤ)))
    (h𝓕 : ∀ F, F ∈ 𝓕 ↔ IsNormFrame G N m F) (hodd : Odd 𝓕.card) :
    ∃ F ∈ 𝓕, ∀ a, imgF (S a) F = F := by
  classical
  have hinv : ∀ a, S a * S a = 1 := fun a => by
    have haa : a + a = 0 := by funext i; exact CharTwo.add_self_eq_zero (a i)
    rw [← S_add, haa, S_zero]
  have hmem : ∀ a, ∀ F ∈ 𝓕, imgF (S a) F ∈ 𝓕 := fun a F hF =>
    (h𝓕 _).mpr (isNormFrame_image (hiso a) (hinv a) ((h𝓕 F).mp hF))
  let act : (Fin r → ZMod 2) → 𝓕 → 𝓕 := fun a F => ⟨imgF (S a) F.1, hmem a F.1 F.2⟩
  have h0 : ∀ F, act 0 F = F := fun F => Subtype.ext (by simp [act, S_zero, imgF_one])
  have hadd : ∀ a b F, act (a + b) F = act a (act b F) := fun a b F =>
    Subtype.ext (by simp [act, S_add, imgF_mul])
  have hcard : Odd (Nat.card 𝓕) := by
    rw [Nat.card_eq_fintype_card, Fintype.card_coe]; exact hodd
  obtain ⟨⟨F, hF⟩, hfix⟩ := exists_fixed_of_odd act h0 hadd hcard
  exact ⟨F, hF, fun a => congrArg Subtype.val (hfix a)⟩

/-- **Frame preservation for lifted actions.** -/
theorem frame_fixed_of_odd_lifted {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (N m : ℕ)
    (𝓕 : Finset (Finset (Fin c → ℤ))) (h𝓕 : ∀ F, F ∈ 𝓕 ↔ IsNormFrame G N m F)
    (hodd : Odd 𝓕.card) : ∃ F ∈ 𝓕, ∀ a, imgF (L.S a) F = F :=
  frame_fixed_of_odd G L.S L.S_zero L.S_add L.isometry N m 𝓕 h𝓕 hodd

/-- If the frame of type `(N, m)` is unique (e.g. the root system of `A1²⁴` is a single frame of
48 roots), then every lifted action preserves it. -/
theorem frame_fixed_unique {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (N m : ℕ)
    (F₀ : Finset (Fin c → ℤ)) (huniq : ∀ F, IsNormFrame G N m F ↔ F = F₀) :
    ∀ a, imgF (L.S a) F₀ = F₀ := by
  obtain ⟨F, hF, hfix⟩ := frame_fixed_of_odd_lifted L N m {F₀}
    (fun F => by rw [Finset.mem_singleton, huniq]) (by simp)
  rw [Finset.mem_singleton] at hF
  subst hF
  exact hfix

end Frames

end R38
end B905.LatticeL
