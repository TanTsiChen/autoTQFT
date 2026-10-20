import B905L_R36_Main

/-!
# Round 37 (part 1): the multi-scalar code bound

The code bounds of Rounds 33/35 (`R33.code_bound`, `R35.code_boundN`) assume that the projective
representation has **at most one** nonzero scalar element, and that `q ≡ 0` if it has one.
Here these two hypotheses are replaced by an explicit `F₂`-rank count.

* `scalarSub hρ`: the subspace of elements `a ∈ radQ` acting by a scalar, `ρ a = c • 1`
  (the "sign kernel" of the representation, restricted to the radical).
* `code_boundK`: with the trace hypotheses of `code_boundN` only,
  `r ≤ 5N/16 + dim scalarSub`.
* `code_boundK_top`: if moreover `radQ = ⊤` (`q ≡ 0` and the commutator pairing vanishes),
  `r + 1 ≤ 5N/16 + dim scalarSub`.
* `code_boundK_le_one`: recovers the Round 35 statement (`r ≤ 5N/16`) from the scalar hypotheses
  of `code_boundN`, now as a corollary of the rank count.

So every scalar dimension costs at most one unit of rank, and Statement L-type bounds
`r ≤ 5N/16` follow as soon as the scalar part is controlled.
-/

open Matrix

namespace B905.LatticeL
namespace R37

open R20 R21 R25 R33 R35

section MultiScalar

variable {n : Type*} [Fintype n] [DecidableEq n] [Nonempty n] {r : ℕ}
  {ρ : (Fin r → ZMod 2) → Matrix n n ℂ} {Δ : (Fin r → ZMod 2) → (Fin r → ZMod 2) → ZMod 2}

omit [Nonempty n] in
lemma rho_add_eq (hρ : IsProjRep ρ Δ) (a b : Fin r → ZMod 2) :
    ρ (a + b) = sgnC (Δ a b) • (ρ a * ρ b) := by
  rw [hρ.mul, smul_smul, sgnC_mul_self, one_smul]

/-- **The scalar subspace** (sign kernel): elements of `radQ` acting by a scalar. -/
def scalarSub (hρ : IsProjRep ρ Δ) : Submodule (ZMod 2) (Fin r → ZMod 2) where
  carrier := {a | a ∈ radQ hρ ∧ ∃ c : ℂ, ρ a = c • 1}
  add_mem' := by
    rintro a b ⟨ha, c, hc⟩ ⟨hb, c', hc'⟩
    refine ⟨(radQ hρ).add_mem ha hb, sgnC (Δ a b) * (c * c'), ?_⟩
    rw [rho_add_eq hρ, hc, hc', smul_mul_smul_comm, Matrix.one_mul, smul_smul]
  zero_mem' := ⟨(radQ hρ).zero_mem, 1, by rw [hρ.zero, one_smul]⟩
  smul_mem' := by
    rintro c a ha
    rcases zmod2_eq_zero_or_one c with h | h
    · rw [h, zero_smul]; exact ⟨(radQ hρ).zero_mem, 1, by rw [hρ.zero, one_smul]⟩
    · rw [h, one_smul]; exact ha

lemma mem_scalarSub (hρ : IsProjRep ρ Δ) {a : Fin r → ZMod 2} :
    a ∈ scalarSub hρ ↔ a ∈ radQ hρ ∧ ∃ c : ℂ, ρ a = c • 1 := Iff.rfl

/-- `lc (hvec hρ)` as a linear map on pairs, forgetting the second coordinate. -/
noncomputable def lcFst (hρ : IsProjRep ρ Δ) :
    ((Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) × ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2) where
  toFun v := lc (hvec hρ) v.1
  map_add' v w := by
    simp only [lc, Prod.fst_add, Pi.add_apply, add_smul, Finset.sum_add_distrib]
  map_smul' c v := by
    simp only [lc, Prod.smul_fst, Pi.smul_apply, smul_eq_mul, RingHom.id_apply, Finset.smul_sum,
      smul_smul]

variable (hρ : IsProjRep ρ Δ)
include hρ

/-- A kernel vector of the code map yields a scalar element of the radical. -/
lemma ker_scalar (x : Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) (c : ZMod 2)
    (hk : ∀ l, (projL (piR hρ) l).rank ≠ 0 → l ⬝ᵥ x + c = 0) :
    (x = 0 → c = 0) ∧ lc (hvec hρ) x ∈ scalarSub hρ := by
  have hp := piR_scalar_of_ker hρ x c hk
  refine ⟨fun hx => ?_, lc_mem hρ x, ?_⟩
  · subst hx
    rw [piR_zero] at hp
    exact smul_one_inj (n := n) (u := c) (v := 0) (by rw [← hp, sgnC_zero, one_smul])
  · obtain ⟨c0, hc0⟩ := rho_eq_sign hρ x
    exact ⟨sgnC c0 * sgnC c, by rw [hc0, hp, smul_smul]⟩

/-- The kernel of a code map `Φ` (with the kernel property of `code_existsN`) has dimension at most
`dim scalarSub`. -/
lemma finrank_ker_le {m : ℕ}
    (Φ : ((Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) × ZMod 2) →ₗ[ZMod 2]
      (Fin m → ZMod 2))
    (hker : ∀ v, Φ v = 0 → ∀ l, (projL (piR hρ) l).rank ≠ 0 → l ⬝ᵥ v.1 + v.2 = 0) :
    Module.finrank (ZMod 2) (LinearMap.ker Φ) ≤ Module.finrank (ZMod 2) (scalarSub hρ) := by
  classical
  let g : LinearMap.ker Φ →ₗ[ZMod 2] scalarSub hρ :=
    LinearMap.codRestrict (scalarSub hρ) ((lcFst hρ).comp (LinearMap.ker Φ).subtype)
      (fun v => (ker_scalar hρ v.1.1 v.1.2 (hker _ v.2)).2)
  apply LinearMap.finrank_le_finrank_of_injective (f := g)
  rw [← LinearMap.ker_eq_bot, Submodule.eq_bot_iff]
  rintro ⟨⟨x, c⟩, hv⟩ hg
  have h0 : lc (hvec hρ) x = 0 := by
    have := congrArg Subtype.val hg
    simp [g, lcFst] at this
    exact this
  have hx : x = 0 := lc_inj hρ (h0.trans (lc_zero hρ).symm)
  have hc := (ker_scalar hρ x c (hker _ hv)).1 hx
  subst hx; subst hc
  rfl

/-- **The multi-scalar code bound** (`32 ≤ N`, `16 ∣ N`).  A projective representation of `F₂^r`
on an `N`-dimensional space which preserves a symmetric form `G` and has traces divisible by 16
on nonzero elements with `q = 0` satisfies `r ≤ 5N/16 + dim K`, where `K = scalarSub hρ` is the
subspace of scalar elements of the radical.  No hypothesis on the number of scalars is needed. -/
theorem code_boundK {Nn : ℕ} (hn : Fintype.card n = Nn) (h32 : 32 ≤ Nn) (h16 : 16 ∣ Nn)
    (G : Matrix n n ℂ) (hG2 : G * G = 1) (hiso : ∀ a, (ρ a)ᵀ * G * ρ a = G)
    (htr : ∀ a, a ≠ 0 → Δ a a = 0 → ∃ t : ℤ, (ρ a).trace = t ∧ 16 ∣ t) :
    r ≤ 5 * Nn / 16 + Module.finrank (ZMod 2) (scalarSub hρ) := by
  classical
  set M := Module.finrank (ZMod 2) (radQ hρ) with hMdef
  have hsum := sum_rank_natN hρ hn
  have hMr := finrank_radQ_le hρ
  have hdom : Module.finrank (ZMod 2) ((Fin M → ZMod 2) × ZMod 2) = M + 1 := by
    rw [Module.finrank_prod, Module.finrank_fin_fun, Module.finrank_self]
  set u := r - M with hu
  set d := 2 ^ (u / 2 + u % 2) with hd
  have hdN : ∀ l, d ∣ (projL (piR hρ) l).rank := fun l =>
    two_pow_dvd_of_sq (rank_dvd hρ G hG2 hiso l)
  have hd0 : 0 < d := by rw [hd]; positivity
  clear_value d
  have hdNn : d ∣ Nn := by
    rw [← hsum]; exact Finset.dvd_sum (fun l _ => hdN l)
  obtain ⟨Φ, hΦ, hker⟩ := code_existsN (fun l => (projL (piR hρ) l).rank) hd0 hdN hsum
  have hk := finrank_ker_le hρ Φ hker
  have hrn := LinearMap.finrank_range_add_finrank_ker Φ
  rw [hdom] at hrn
  have hD : ∀ v : Fin (Nn / d) → ZMod 2, v ∈ LinearMap.range Φ →
      (8 / Nat.gcd 8 d) ∣ B905.weight v := by
    rintro v ⟨w, rfl⟩
    exact div_gcd_dvd_ofN hd (eight_dvd_weightN hρ hn h16 htr hΦ w)
  have hb := B905.semispin_bound Nn (u / 2) (u % 2) d h32 h16
    (Nat.le_of_lt_succ (Nat.mod_lt _ (by norm_num))) hd hdNn (LinearMap.range Φ) hD
  omega

/-- **The multi-scalar code bound when `radQ = ⊤`** (all `q(a) = 0` and the commutator pairing
vanishes, e.g. when some scalar forces `q ≡ 0`): `r + 1 ≤ 5N/16 + dim K`. -/
theorem code_boundK_top {Nn : ℕ} (hn : Fintype.card n = Nn) (h16 : 16 ∣ Nn)
    (htr : ∀ a, a ≠ 0 → Δ a a = 0 → ∃ t : ℤ, (ρ a).trace = t ∧ 16 ∣ t)
    (htop : radQ hρ = ⊤) :
    r + 1 ≤ 5 * Nn / 16 + Module.finrank (ZMod 2) (scalarSub hρ) := by
  classical
  set M := Module.finrank (ZMod 2) (radQ hρ) with hMdef
  have hsum := sum_rank_natN hρ hn
  have hdom : Module.finrank (ZMod 2) ((Fin M → ZMod 2) × ZMod 2) = M + 1 := by
    rw [Module.finrank_prod, Module.finrank_fin_fun, Module.finrank_self]
  have hM : M = r := by
    rw [hMdef, htop, finrank_top, Module.finrank_fin_fun]
  obtain ⟨Φ, hΦ, hker⟩ := code_existsN (fun l => (projL (piR hρ) l).rank) (d := 1)
    (by norm_num) (fun l => one_dvd _) hsum
  have hTE : TriplyEven (LinearMap.range Φ) := by
    rintro v ⟨w, rfl⟩
    simpa using eight_dvd_weightN hρ hn h16 htr hΦ w
  have hliu := liu_bound (LinearMap.range Φ) hTE
  have hrn := LinearMap.finrank_range_add_finrank_ker Φ
  rw [hdom] at hrn
  have hk := finrank_ker_le hρ Φ hker
  have h5 : 16 * (Module.finrank (ZMod 2) (LinearMap.range Φ)) ≤ 5 * Nn := by
    simpa using hliu
  omega

/-- If every nonzero scalar element of the radical is unique, `dim K ≤ 1`. -/
lemma finrank_scalarSub_le_one
    (hscal : ∀ a b (c c' : ℂ), a ≠ 0 → b ≠ 0 → ρ a = c • 1 → ρ b = c' • 1 → a = b) :
    Module.finrank (ZMod 2) (scalarSub hρ) ≤ 1 := by
  classical
  by_cases hbot : scalarSub hρ = ⊥
  · rw [hbot, finrank_bot]; omega
  obtain ⟨z, hz, hz0⟩ := Submodule.exists_mem_ne_zero_of_ne_bot hbot
  have hle : scalarSub hρ ≤ Submodule.span (ZMod 2) {z} := by
    intro w hw
    by_cases hw0 : w = 0
    · rw [hw0]; exact Submodule.zero_mem _
    obtain ⟨-, c, hc⟩ := hw
    obtain ⟨-, c', hc'⟩ := hz
    rw [hscal w z c c' hw0 hz0 hc hc']
    exact Submodule.subset_span rfl
  have := Submodule.finrank_mono hle
  have h2 := finrank_span_singleton (K := ZMod 2) hz0
  omega

/-- **Round 35's code bound as a corollary of the rank count.**  Under the scalar hypotheses of
`R35.code_boundN` (at most one nonzero scalar, and `q ≡ 0` if there is one), `r ≤ 5N/16`. -/
theorem code_boundK_le_one {Nn : ℕ} (hn : Fintype.card n = Nn) (h32 : 32 ≤ Nn) (h16 : 16 ∣ Nn)
    (G : Matrix n n ℂ) (hG2 : G * G = 1) (hiso : ∀ a, (ρ a)ᵀ * G * ρ a = G)
    (htr : ∀ a, a ≠ 0 → Δ a a = 0 → ∃ t : ℤ, (ρ a).trace = t ∧ 16 ∣ t)
    (hscal : ∀ a b (c c' : ℂ), a ≠ 0 → b ≠ 0 → ρ a = c • 1 → ρ b = c' • 1 → a = b)
    (hz : ∀ z (c : ℂ), z ≠ 0 → ρ z = c • 1 → ∀ a, Δ a a = 0) : r ≤ 5 * Nn / 16 := by
  classical
  have h1 := finrank_scalarSub_le_one hρ hscal
  by_cases hS : scalarSub hρ = ⊥
  · have := code_boundK hρ hn h32 h16 G hG2 hiso htr
    rw [hS, finrank_bot] at this
    omega
  · obtain ⟨z, ⟨-, c, hc⟩, hz0⟩ := Submodule.exists_mem_ne_zero_of_ne_bot hS
    have hq0 := hz z c hz0 hc
    have htop : radQ hρ = ⊤ := by
      rw [Submodule.eq_top_iff']
      intro a
      refine ⟨hq0 a, fun b => ?_⟩
      have := hρ.q_add a b
      rw [hq0, hq0, hq0, zero_add, zero_add] at this
      exact this.symm
    have := code_boundK_top hρ hn h16 htr htop
    omega

/-- **Pair form of the multi-scalar bound.**  If some nonzero scalar element forces `q ≡ 0`
(the Round 35 pairing hypothesis `hz`, without any bound on the number of scalars), then
`r + 1 ≤ 5N/16 + max (dim K) 1`; i.e. `r ≤ 5N/16` when `dim K ≤ 1` and `r ≤ 5N/16 + dim K − 1`
in general. -/
theorem code_boundK_pair {Nn : ℕ} (hn : Fintype.card n = Nn) (h32 : 32 ≤ Nn) (h16 : 16 ∣ Nn)
    (G : Matrix n n ℂ) (hG2 : G * G = 1) (hiso : ∀ a, (ρ a)ᵀ * G * ρ a = G)
    (htr : ∀ a, a ≠ 0 → Δ a a = 0 → ∃ t : ℤ, (ρ a).trace = t ∧ 16 ∣ t)
    (hz : ∀ z (c : ℂ), z ≠ 0 → ρ z = c • 1 → ∀ a, Δ a a = 0) :
    r + 1 ≤ 5 * Nn / 16 + max (Module.finrank (ZMod 2) (scalarSub hρ)) 1 := by
  classical
  by_cases hS : scalarSub hρ = ⊥
  · have := code_boundK hρ hn h32 h16 G hG2 hiso htr
    rw [hS, finrank_bot] at this
    rw [hS, finrank_bot]
    omega
  · obtain ⟨z, ⟨-, c, hc⟩, hz0⟩ := Submodule.exists_mem_ne_zero_of_ne_bot hS
    have hq0 := hz z c hz0 hc
    have htop : radQ hρ = ⊤ := by
      rw [Submodule.eq_top_iff']
      intro a
      refine ⟨hq0 a, fun b => ?_⟩
      have := hρ.q_add a b
      rw [hq0, hq0, hq0, zero_add, zero_add] at this
      exact this.symm
    have := code_boundK_top hρ hn h16 htr htop
    omega

end MultiScalar

end R37
end B905.LatticeL
