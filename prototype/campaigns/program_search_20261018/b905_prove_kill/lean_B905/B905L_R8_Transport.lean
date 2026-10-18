import B905L_R8_Peel

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 8 (continued): toral transport — the lattice-level facts
-/

open Matrix

namespace B905.LatticeL
namespace R8

open K11

variable {c r : ℕ}

/-- Reduction of `G v` modulo 2. -/
def rho2 (G : Matrix (Fin c) (Fin c) ℤ) (v : Fin c → ℤ) : Fin c → ZMod 2 :=
  fun i => (((G *ᵥ v) i : ℤ) : ZMod 2)

/-- `v ∈ M = {v : G v mod 2 ∈ τ(K)}` (the same `M` as in `Dlat`). -/
def InM (Γ : GramData c) (L : LiftedAction Γ.G r) (v : Fin c → ℤ) : Prop :=
  rho2 Γ.G v ∈ toralSub L

lemma rho2_add (G : Matrix (Fin c) (Fin c) ℤ) (v w : Fin c → ℤ) :
    rho2 G (v + w) = rho2 G v + rho2 G w := by
  funext i; simp [rho2, Matrix.mulVec_add]

lemma InM.add {Γ : GramData c} {L : LiftedAction Γ.G r} {v w : Fin c → ℤ} (hv : InM Γ L v)
    (hw : InM Γ L w) : InM Γ L (v + w) := by
  unfold InM; rw [rho2_add]; exact (toralSub L).add_mem hv hw

lemma mem_Dlat_iff (Γ : GramData c) (L : LiftedAction Γ.G r) (x : Fin c → ℤ) :
    x ∈ Dlat Γ L ↔ ∀ v, InM Γ L v → (2 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ v) := Iff.rfl

/-- `(M, M) ⊆ 2ℤ`. -/
lemma M_pair_even (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) {v w : Fin c → ℤ} (hv : InM Γ L v) (hw : InM Γ L w) :
    (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w) := by
  obtain ⟨a, ha, hav⟩ := hv
  obtain ⟨b, hb, hbw⟩ := hw
  set N := Γ.G.adjugate with hNdef
  have hNsymm : Nᵀ = N := by
    have h := Matrix.adjugate_transpose Γ.G
    rw [Γ.symm] at h
    rw [hNdef]; exact h
  have hNG : N * Γ.G = 1 := by rw [hNdef, Matrix.adjugate_mul, Γ.det_one, one_smul]
  have hdotN : (Γ.G *ᵥ v) ⬝ᵥ (N *ᵥ (Γ.G *ᵥ w)) = v ⬝ᵥ (Γ.G *ᵥ w) := by
    rw [Matrix.mulVec_mulVec, hNG, Matrix.one_mulVec, dotProduct_comm, dot_G_comm Γ w v]
  apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1
  rw [← hdotN, intCast_bilin]
  have e1 : (fun i => (((Γ.G *ᵥ v) i : ℤ) : ZMod 2)) = tau2 L a := hav.symm
  have e2 : (fun i => (((Γ.G *ᵥ w) i : ℤ) : ZMod 2)) = tau2 L b := hbw.symm
  rw [e1, e2]
  exact bilin_zero_of_qlift N hNsymm _ _ (tau2_qlift Γ L F hT a ha) (tau2_qlift Γ L F hT b hb)
    (by
      rw [← tau2_add L a b ha hb]
      exact tau2_qlift Γ L F hT (a + b) (by rw [L.S_add, ha, hb, Matrix.mul_one]))

/-- Every isometry fixes `M` modulo `2Γ`: `S_a v = v + 2 w'`. -/
lemma S_sub_two (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    {v : Fin c → ℤ} (hv : InM Γ L v) : ∃ w', L.S a *ᵥ v = v + (2 : ℤ) • w' := by
  obtain ⟨u, hu, huv⟩ := hv
  have hSS : L.S a * L.S a = 1 := by rw [← L.S_add, add_self_fun, L.S_zero]
  have hGS := invol_GS Γ (L.S a) (L.isometry a) hSS
  -- `G (S v - v) ≡ 0 (mod 2)`
  have hev : ∀ i, (2 : ℤ) ∣ (Γ.G *ᵥ (L.S a *ᵥ v - v)) i := by
    intro i
    apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1
    have h1 : Γ.G *ᵥ (L.S a *ᵥ v - v) = (L.S a)ᵀ *ᵥ (Γ.G *ᵥ v) - Γ.G *ᵥ v := by
      rw [Matrix.mulVec_sub, Matrix.mulVec_mulVec, ← hGS, ← Matrix.mulVec_mulVec]
    rw [h1]
    have htc := tau_comm Γ L u hu a (Pi.single i 1)
    rw [mulVec_single_one_eq] at htc
    have hcongr : ∀ j, (((Γ.G *ᵥ v) j : ℤ) : ZMod 2) = ((topBit (L.t u j) : ℤ) : ZMod 2) :=
      fun j => (congrFun huv j).symm
    have e1 : ((((L.S a)ᵀ *ᵥ (Γ.G *ᵥ v)) i : ℤ) : ZMod 2) =
        ((((fun j => topBit (L.t u j)) ⬝ᵥ fun k => L.S a k i) : ℤ) : ZMod 2) := by
      rw [Matrix.mulVec_transpose]
      simp only [Matrix.vecMul, dotProduct, Int.cast_sum, Int.cast_mul]
      refine Finset.sum_congr rfl (fun j _ => ?_)
      rw [hcongr j]
    have e2 : (((Γ.G *ᵥ v) i : ℤ) : ZMod 2) =
        ((((fun j => topBit (L.t u j)) ⬝ᵥ Pi.single i 1) : ℤ) : ZMod 2) := by
      rw [hcongr i]; simp [dotProduct, Pi.single_apply]
    rw [Pi.sub_apply, Int.cast_sub, e1, e2, htc, sub_self]
  choose z hz using hev
  refine ⟨Γ.G.adjugate *ᵥ z, ?_⟩
  have hNG : Γ.G.adjugate * Γ.G = 1 := by rw [Matrix.adjugate_mul, Γ.det_one, one_smul]
  have h2 : L.S a *ᵥ v - v = (2 : ℤ) • (Γ.G.adjugate *ᵥ z) := by
    have : Γ.G *ᵥ (L.S a *ᵥ v - v) = (2 : ℤ) • z := funext hz
    calc L.S a *ᵥ v - v = Γ.G.adjugate *ᵥ (Γ.G *ᵥ (L.S a *ᵥ v - v)) := by
          rw [Matrix.mulVec_mulVec, hNG, Matrix.one_mulVec]
      _ = (2 : ℤ) • (Γ.G.adjugate *ᵥ z) := by rw [this, Matrix.mulVec_smul]
  rw [← h2]; abel

/-- **The isometry image acts trivially on `D^*/D` (half of it).** For `v ∈ M`,
`S_a v = v + 2 w` with `w ∈ D`. This uses K11's mixed quadratic condition, polarized. -/
theorem S_two_mem_D (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (b : Fin r → ZMod 2) {v : Fin c → ℤ} (hv : InM Γ L v) :
    ∃ w ∈ Dlat Γ L, L.S b *ᵥ v = v + (2 : ℤ) • w := by
  obtain ⟨w, hw⟩ := S_sub_two Γ L b hv
  refine ⟨w, ?_, hw⟩
  by_cases hb : L.S b = 1
  · have : (2 : ℤ) • w = 0 := by
      rw [hb, Matrix.one_mulVec] at hw
      have := congrArg (fun x => x - v) hw
      simp only [sub_self, add_sub_cancel_left] at this
      exact this.symm
    have hw0 : w = 0 := by
      funext i
      have := congrFun this i
      simp only [Pi.smul_apply, smul_eq_mul, Pi.zero_apply] at this
      simp only [Pi.zero_apply]; omega
    rw [hw0]; exact (Dlat Γ L).zero_mem
  · intro v'' hv''
    have hSS : L.S b * L.S b = 1 := by rw [← L.S_add, add_self_fun, L.S_zero]
    -- mixed condition for `u ∈ M`
    have hmix : ∀ u, InM Γ L u → ∃ y, F.U b *ᵥ y = u + L.S b *ᵥ u ∧
        (8 : ℤ) ∣ 2 * (y ⬝ᵥ fun j => ((F.b b j).val : ℤ)) + u ⬝ᵥ (Γ.G *ᵥ (u + L.S b *ᵥ u)) := by
      intro u hu
      obtain ⟨a, ha, hau⟩ := hu
      obtain ⟨y, hy⟩ := exists_fixed_coords (L.S b) hSS (F.U b) (F.U_spans b) u
      exact ⟨y, hy, mixed_quad Γ L F hT b a hb ha u (fun i => (congrFun hau i).symm) y hy⟩
    obtain ⟨y1, hy1, h1⟩ := hmix v hv
    obtain ⟨y2, hy2, h2⟩ := hmix v'' hv''
    obtain ⟨y3, hy3, h3⟩ := hmix (v + v'') (hv.add hv'')
    have hy123 : y3 = y1 + y2 := by
      apply F.U_indep b
      show F.U b *ᵥ y3 = F.U b *ᵥ (y1 + y2)
      rw [Matrix.mulVec_add, hy1, hy2, hy3, Matrix.mulVec_add]; abel
    rw [hy123, add_dotProduct] at h3
    have hsym := dot_GS_comm Γ (L.S b) (L.isometry b) hSS v v''
    have hsym2 := dot_G_comm Γ v v''
    have hsw := dot_G_comm Γ w v''
    have hP' : v'' ⬝ᵥ (Γ.G *ᵥ (L.S b *ᵥ v)) = v'' ⬝ᵥ (Γ.G *ᵥ v) + 2 * (v'' ⬝ᵥ (Γ.G *ᵥ w)) := by
      rw [hw, Matrix.mulVec_add, Matrix.mulVec_smul, dotProduct_add, dotProduct_smul, smul_eq_mul]
    have ebig : (v + v'') ⬝ᵥ (Γ.G *ᵥ (v + v'' + L.S b *ᵥ (v + v''))) =
        v ⬝ᵥ (Γ.G *ᵥ v) + v ⬝ᵥ (Γ.G *ᵥ v'') + v'' ⬝ᵥ (Γ.G *ᵥ v) + v'' ⬝ᵥ (Γ.G *ᵥ v'') +
        v ⬝ᵥ (Γ.G *ᵥ (L.S b *ᵥ v)) + v ⬝ᵥ (Γ.G *ᵥ (L.S b *ᵥ v'')) +
        v'' ⬝ᵥ (Γ.G *ᵥ (L.S b *ᵥ v)) + v'' ⬝ᵥ (Γ.G *ᵥ (L.S b *ᵥ v'')) := by
      simp only [Matrix.mulVec_add, dotProduct_add, add_dotProduct]; ring
    have ev : v ⬝ᵥ (Γ.G *ᵥ (v + L.S b *ᵥ v)) =
        v ⬝ᵥ (Γ.G *ᵥ v) + v ⬝ᵥ (Γ.G *ᵥ (L.S b *ᵥ v)) := by
      rw [Matrix.mulVec_add, dotProduct_add]
    have ev'' : v'' ⬝ᵥ (Γ.G *ᵥ (v'' + L.S b *ᵥ v'')) =
        v'' ⬝ᵥ (Γ.G *ᵥ v'') + v'' ⬝ᵥ (Γ.G *ᵥ (L.S b *ᵥ v'')) := by
      rw [Matrix.mulVec_add, dotProduct_add]
    -- polarization
    have hpol : (8 : ℤ) ∣ 4 * (v ⬝ᵥ (Γ.G *ᵥ v'') + w ⬝ᵥ (Γ.G *ᵥ v'')) := by
      have e : 4 * (v ⬝ᵥ (Γ.G *ᵥ v'') + w ⬝ᵥ (Γ.G *ᵥ v'')) =
          (2 * (y1 ⬝ᵥ (fun j => ((F.b b j).val : ℤ)) + y2 ⬝ᵥ (fun j => ((F.b b j).val : ℤ))) +
            (v + v'') ⬝ᵥ (Γ.G *ᵥ (v + v'' + L.S b *ᵥ (v + v'')))) -
          (2 * (y1 ⬝ᵥ fun j => ((F.b b j).val : ℤ)) + v ⬝ᵥ (Γ.G *ᵥ (v + L.S b *ᵥ v))) -
          (2 * (y2 ⬝ᵥ fun j => ((F.b b j).val : ℤ)) + v'' ⬝ᵥ (Γ.G *ᵥ (v'' + L.S b *ᵥ v''))) := by
        rw [ebig, ev, ev'']
        linarith
      rw [e]
      exact dvd_sub (dvd_sub h3 h1) h2
    have hvv := M_pair_even Γ L F hT hv hv''
    have h4 : (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ v'') + w ⬝ᵥ (Γ.G *ᵥ v'') := by
      obtain ⟨k, hk⟩ := hpol
      exact ⟨k, by linarith⟩
    exact (dvd_add_right hvv).1 h4

/-- **The isometry image acts trivially on `D^*/D` (other half).** `S_a x − x ∈ D` for all
`x ∈ ℤ^c`. -/
theorem S_sub_mem_D (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (x : Fin c → ℤ) : L.S a *ᵥ x - x ∈ Dlat Γ L := by
  intro v hv
  obtain ⟨w, hw⟩ := S_sub_two Γ L a hv
  have hSS : L.S a * L.S a = 1 := by rw [← L.S_add, add_self_fun, L.S_zero]
  have h1 := dot_GS_comm Γ (L.S a) (L.isometry a) hSS x v
  have h2 := dot_G_comm Γ (L.S a *ᵥ x) v
  have e : (L.S a *ᵥ x - x) ⬝ᵥ (Γ.G *ᵥ v) = 2 * (x ⬝ᵥ (Γ.G *ᵥ w)) := by
    rw [sub_dotProduct, h2, ← h1, hw, Matrix.mulVec_add, Matrix.mulVec_smul, dotProduct_add,
      dotProduct_smul, smul_eq_mul]
    ring
  rw [e]; exact dvd_mul_right 2 _

/-- **Every overlattice of `D` inside `½M` (= `D^*`, K11) is invariant under all `S_a`.**
The overlattice is any additive subgroup `J ⊆ ℚ^c` with `D ⊆ J ⊆ ½M`. In particular the
invariance hypothesis in the toral transport claim is automatic. -/
theorem overlattice_invariant (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (J : AddSubgroup (Fin c → ℚ))
    (hDJ : ∀ x ∈ Dlat Γ L, qv x ∈ J) (hJM : ∀ y ∈ J, ∃ v, InM Γ L v ∧ (2 : ℚ) • y = qv v)
    (a : Fin r → ZMod 2) : ∀ y ∈ J, qm (L.S a) *ᵥ y ∈ J := by
  intro y hy
  obtain ⟨v, hv, hyv⟩ := hJM y hy
  obtain ⟨w, hwD, hw⟩ := S_two_mem_D Γ L F hT a hv
  have hy' : y = (1 / 2 : ℚ) • qv v := by
    rw [← hyv, smul_smul]; norm_num
  have : qm (L.S a) *ᵥ y = y + qv w := by
    rw [hy', Matrix.mulVec_smul, ← qv_mulVec, hw, qv_add, qv_smul, smul_add, smul_smul]
    norm_num
  rw [this]
  exact J.add_mem hy (hDJ w hwD)

end R8
end B905.LatticeL
