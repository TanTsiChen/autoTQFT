import PointedUniform

/-!
# Per-pair certificates for a pointed integral part with a known number of self-dual objects

For a pointed integral part, `t₂` is exactly the number `T` of self-dual `c ≠ X`
(`t_two_eq_card_of_pointed`), i.e. `T = #{g ∈ G : g² = 1}` for `K = Vec_G^ω`. So a per-pair
certificate only has to close the four branches `(ε, ν₂(X)) ∈ {±1}²` at `t₂ = T`
(`no_sphericalRealization_of_pairCertPointedT`).

Instance: `(N, k) = (6, 4)` with `T = 4` (`G = S₃`) is excluded
(`no_sphericalRealization_N6_K24_pointed_T4`). With `T = 2` (`G = ℤ₆`) the branch `ν₂(X) = 1`
is not closed by any two-moment functional (exploratory LP, `scripts/pointed_T_scan.py`).
-/

namespace AutoTQFT

open Finset EvenCert EvenCert.PairCert

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Executable branch check at the single value `t₂ = T`. -/
def EvenCert.PairCert.branchCheckT (N k f s : ℕ) (certs : List Q4) (T : ℤ) : Bool :=
  [(1 : ℤ), -1].all fun ε => [(1 : ℤ), -1].all fun ν =>
    certs.any fun y => decide (massW N k < certVal k f s y ε ν T)

theorem EvenCert.PairCert.branchCheckT_spec {N k f s : ℕ} {certs : List Q4} {T : ℤ}
    (hc : branchCheckT N k f s certs T = true) (ε ν : ℤ) (hε : ε = 1 ∨ ε = -1)
    (hν : ν = 1 ∨ ν = -1) : ∃ y ∈ certs, massW N k < certVal k f s y ε ν T := by
  simp only [branchCheckT, List.all_eq_true, List.mem_cons, List.not_mem_nil, or_false,
    forall_eq_or_imp, forall_eq, List.any_eq_true, decide_eq_true_eq] at hc
  rcases hε with rfl | rfl <;> rcases hν with rfl | rfl
  · exact hc.1.1
  · exact hc.1.2
  · exact hc.2.1
  · exact hc.2.2

/-- **Per-pair certificate exclusion for a pointed integral part with `T` self-dual objects.** -/
theorem no_sphericalRealization_of_pairCertPointedT (E : SphericalRealization R) (F : FPDim R)
    (X : ι) (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) {N k f s e : ℕ}
    (w : TwoPart) (Pg Pe : List ℕ) (certs : List Q4) (T : ℕ)
    (hN : R.rankOneN X = N) (hκ : R.rankOneKappa X = N * k)
    (hdisc : (N * k) ^ 2 + 4 * N = f ^ 2 * s) (hs : Squarefree s)
    (hprime : ∀ p ∈ Pg ++ Pe, p.Prime) (hodd : ∀ p ∈ Pg ++ Pe, p ≠ 2) (hnd : (Pg ++ Pe).Nodup)
    (hsg : w.sq * chi4 Pg.prod * (Pg.prod : ℤ) = s)
    (hcover : N * ((N * k) ^ 2 + 4 * N) ∣ (2 * Pg.prod * Pe.prod) ^ e)
    (hpt : ∀ c, c ≠ X → R.N X X c = 1)
    (hT : ((univ.erase X).filter fun c => R.dual c = c).card = T)
    (hloc : localCheck certs (profL w Pg Pe) = true)
    (hbranch : branchCheckT N k f s certs T = true) : False := by
  have hPg0 : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2 := fun p hp =>
    ⟨hprime p (List.mem_append_left _ hp), hodd p (List.mem_append_left _ hp)⟩
  have hPe : ∀ q ∈ Pe, q.Prime ∧ q ≠ 2 := fun q hq =>
    ⟨hprime q (List.mem_append_right _ hq), hodd q (List.mem_append_right _ hq)⟩
  obtain ⟨D, hDν, -, -⟩ := E.centreDataEven_exists_fs h (E.dimS_not_rational F h hirr)
    (c := f) (s := s) (by rw [hN, hκ]; exact hdisc) hs
  refine false_of_coordBound_pred E F X h hirr D w Pg certs (fun t => t = T) hN hκ hdisc hPg0
    hsg ?_ ?_ ?_
  · intro L _ _ ω K hK hω hCK y hy ξ M hM hξ hcov
    have h16 : 16 ∣ K := (dvd_mul_right 16 _).trans hCK
    have hPg : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2 ∧ p ∣ K := fun p hp =>
      ⟨(hPg0 p hp).1, (hPg0 p hp).2, ((List.dvd_prod hp).trans (dvd_mul_left _ 16)).trans hCK⟩
    have hcov' : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ 2 * Pg.prod * Pe.prod := fun q hq hqM =>
      hq.dvd_of_dvd_pow ((hcov q hq hqM).trans hcover)
    exact localCheck_spec hloc hy (coords_mem_profL hK hω h16 w Pg Pe hPg hPe hnd hM hξ hcov')
  · intro t ht
    rw [E.t_two_eq_card_of_pointed h D hDν hpt, hT] at ht
    exact_mod_cast ht
  · intro ε ν t hε hν _ _ htT
    subst htT
    exact branchCheckT_spec hbranch ε ν hε hν

/-- Certificates for `(N, k) = (6, 4)` at `t₂ = 4`: `κ = 24`, `κ² + 4N = 600 = 10² · 6`,
`w = √-2`, Gauss prime `3`, other Cauchy prime `5`. -/
def EvenCert.PairCert.certsN6K24T4 : List Q4 :=
  [(-3/2, -2/3, -1/2, -2/3), (-3/2, 2/3, -1/2, 2/3)]

/-- **`(6, 4)` with `K = Vec_{S₃}^ω`**: no spherical realization with irrational `d_X` has
`N = 6`, `κ = 24` and a pointed integral part with four self-dual objects. -/
theorem no_sphericalRealization_N6_K24_pointed_T4 (E : SphericalRealization R) (F : FPDim R)
    (X : ι) (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 6) (hκ : R.rankOneKappa X = 24) (hpt : ∀ c, c ≠ X → R.N X X c = 1)
    (hT : ((univ.erase X).filter fun c => R.dual c = c).card = 4) : False :=
  no_sphericalRealization_of_pairCertPointedT E F X h hirr (N := 6) (k := 4) (f := 10) (s := 6)
    (e := 4) .rm2 [3] [5] certsN6K24T4 4 hN (by rw [hκ]) (by norm_num)
    ((Nat.squarefree_mul (by norm_num : Nat.Coprime 2 3)).mpr
      ⟨Nat.prime_two.prime.squarefree, Nat.prime_three.prime.squarefree⟩)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) hpt hT (by decide +kernel) (by decide +kernel)

end AutoTQFT
