import CoendSymm
import RepFiberSymm
import BudgetCoend

/-!
# Exclusion of `K ≃ Rep(G)` for nonabelian `G` of order six (`G = S₃`)

Let `E` be a spherical realization of a rank-one extension `X` with irrational `d_X`, and suppose
its integral part `K` is `ℂ`-linearly tensor equivalent to `Rep(G)` (`IntegralRepEquiv`).

* `fiber_symm` : if every fiber functor on `Rep(G)` has a Galois character (e.g. `|G| = 6`, since
  `6` is not a sum of squares `≥ 4`), **every** fiber functor on `K` is symmetric for the braiding
  of `Rep(G)` transported to `K` (`RepFiber.symm_of_char`);
* `coend_comm` : hence both absorption functors are symmetric for the same braiding, and the coend
  algebra `𝒜` is commutative (`coend_comm_of_symm`);
* `finrank_F_KS` : `dim F(S c) = N_{XX}^c` (from `dim ω(V) = dim V`, `RepFiber.finrank_T`);
* `exists_ne_one` : if `G` is nonabelian some `N_{XX}^c ≠ 1` (otherwise `Rep(G)` would split into
  one-dimensional representations and `G` would act commutatively on its regular representation);
* `no_integralRepEquiv_of_galChar`, `no_integralRepEquiv_of_card_six`, `no_integralRepEquiv_S3` :
  **the exclusion** (via `budget_core_of_coend_comm`).
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory Module RegAlg

/-- Two endomorphisms of a one-dimensional space commute. -/
theorem comm_of_finrank_one {V : Type*} [AddCommGroup V] [Module ℂ V] (hV : finrank ℂ V = 1)
    (f g : V →ₗ[ℂ] V) (y : V) : f (g y) = g (f y) := by
  obtain ⟨v, -, hv⟩ := finrank_eq_one_iff'.1 hV
  obtain ⟨a, ha⟩ := hv (f v)
  obtain ⟨b, hb⟩ := hv (g v)
  obtain ⟨c, rfl⟩ := hv y
  simp only [map_smul, ← ha, ← hb, smul_smul]
  rw [mul_right_comm]

/-- If `W` splits into one-dimensional representations, the action of `G` on `W` is
commutative. -/
theorem rho_comm_of_split {G : Type} [Group G] {W : FDRep ℂ G} {J : Type} [Fintype J]
    (L : J → FDRep ℂ G) (hL : ∀ j, finrank ℂ (L j) = 1) (r : ∀ j, W ⟶ L j) (s : ∀ j, L j ⟶ W)
    (htot : ∑ j, r j ≫ s j = 𝟙 W) (g g' : G) (x : W) :
    W.ρ g (W.ρ g' x) = W.ρ g' (W.ρ g x) := by
  have hx : ∀ y : W, y = ∑ j, lin (s j) (lin (r j) y) := by
    intro y
    conv_lhs => rw [← lin_id_apply y, ← htot, lin_sum, LinearMap.sum_apply]
    rfl
  rw [hx x]
  simp only [map_sum, ← lin_comm]
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [lin_comm (r j), lin_comm (r j), lin_comm (r j), lin_comm (r j),
    comm_of_finrank_one (hL j) ((L j).ρ g) ((L j).ρ g')]

/-- In the regular representation, commuting actions force `G` to be abelian. -/
theorem comm_of_regular {G : Type} [Group G] [Fintype G] [DecidableEq G] (g g' : G)
    (hc : ∀ x : (A G : FDRep ℂ G), (A G).ρ g ((A G).ρ g' x) = (A G).ρ g' ((A G).ρ g x)) :
    g * g' = g' * g := by
  have := congrFun (hc (Pi.single 1 1)) (g' * g)⁻¹
  change (Pi.single 1 1 : G → ℂ) ((g' * g)⁻¹ * g * g') =
    (Pi.single 1 1 : G → ℂ) ((g' * g)⁻¹ * g' * g) at this
  rw [mul_assoc _ g' g, inv_mul_cancel, Pi.single_eq_same] at this
  by_contra hne
  rw [Pi.single_eq_of_ne] at this
  · exact zero_ne_one this
  · intro h1
    apply hne
    rw [mul_assoc, inv_mul_eq_one] at h1
    exact h1.symm

namespace SphericalRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
  {E : SphericalRealization R} {X : ι}

/-- The decomposition of an object of `K` into simple objects of `K`. -/
theorem decomp_K (Y : E.IntPart X) :
    ∑ p, (ObjectProperty.homMk (E.fp Y.obj p) : Y ⟶ KS p.1 (fst_ne_of_K Y p)) ≫
      (ObjectProperty.homMk (E.fι Y.obj p) : KS p.1 (fst_ne_of_K Y p) ⟶ Y) = 𝟙 Y := by
  apply ObjectProperty.hom_ext
  change (E.Supp _).ι.map _ = _
  rw [Functor.map_sum]
  exact E.f_total Y.obj

end SphericalRealization

namespace IntegralRepEquiv

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
  {E : SphericalRealization R} {X : ι} [Fact (R.IsSubring (fun c => c ≠ X))]
  {G : Type} [Group G] (R' : IntegralRepEquiv E X G)

/-- The equivalence `K ≌ Rep(G)`. -/
def eqv : E.IntPart X ≌ FDRep ℂ G :=
  @Functor.asEquivalence _ _ _ _ R'.F R'.isEquivalence

instance : R'.eqv.functor.Monoidal := R'.monoidal

instance : R'.eqv.functor.Linear ℂ := R'.linear

instance : R'.eqv.inverse.Additive := Functor.additive_of_preserves_binary_products _

instance : R'.eqv.functor.Additive :=
  haveI : R'.eqv.symm.functor.Additive := (inferInstance : R'.eqv.inverse.Additive)
  Equivalence.inverse_additive R'.eqv.symm

instance : R'.F.Additive := (inferInstance : R'.eqv.functor.Additive)

attribute [local instance] Equivalence.inverseMonoidal

variable [Fintype G] [DecidableEq G]

/-- **Every fiber functor on `K ≃ Rep(G)`, `|G| = 6`, is symmetric** for the braiding of `Rep(G)`
transported to `K`. -/
theorem fiber_symm (hchar : ∀ Ψ : RepFiber G, Nonempty Ψ.GalChar) (Φ : CatFiber (E.IntPart X))
    (A B : E.IntPart X) (a : Φ.T A) (b : Φ.T B) :
    Φ.map (CatFiber.transBraid R'.eqv A B) (Φ.mu A B a b) = Φ.mu B A b a := by
  refine CatFiber.symm_transport Φ R'.eqv (fun V W a b => ?_) A B a b
  obtain ⟨χ⟩ := hchar (Φ.pullback R'.eqv.inverse).toRepFiber
  exact RepFiber.symm_of_char χ V W a b

include R' in
/-- **The coend algebra is commutative** when `K ≃ Rep(G)` with `|G| = 6`. -/
theorem coend_comm (h : R.IsRankOneExtension X) (hchar : ∀ Ψ : RepFiber G, Nonempty Ψ.GalChar)
    (a b : E.coendSub X h) : a * b = b * a :=
  SphericalRealization.coend_comm_of_symm h (CatFiber.transBraid R'.eqv)
    (R'.fiber_symm hchar _) (R'.fiber_symm hchar _) a b

/-- `dim F(S c) = N_{XX}^c`, from `dim ω(V) = dim V` for the absorption fiber functor. -/
theorem finrank_F_KS (h : R.IsRankOneExtension X) (hchar : ∀ Ψ : RepFiber G, Nonempty Ψ.GalChar)
    (c : ι) (hc : c ≠ X) :
    finrank ℂ (R'.F.obj (SphericalRealization.KS c hc)) = R.N X X c := by
  let Φ := SphericalRealization.absL (E := E) h
  obtain ⟨χ⟩ := hchar (Φ.pullback R'.eqv.inverse).toRepFiber
  have h1 := RepFiber.finrank_T χ (R'.F.obj (SphericalRealization.KS c hc))
  rw [← h1]
  exact (Φ.mapIso (R'.eqv.unitIso.app (SphericalRealization.KS c hc))).finrank_eq.symm.trans
    (E.finrank_omega_S X h c hc)

/-- If every `N_{XX}^c = 1`, then `G` acts commutatively on every `F(Y)`. -/
theorem rho_comm_of_all_one (h : R.IsRankOneExtension X)
    (hchar : ∀ Ψ : RepFiber G, Nonempty Ψ.GalChar)
    (hall : ∀ c, c ≠ X → R.N X X c = 1) (Y : E.IntPart X) (g g' : G) (x : R'.F.obj Y) :
    (R'.F.obj Y).ρ g ((R'.F.obj Y).ρ g' x) = (R'.F.obj Y).ρ g' ((R'.F.obj Y).ρ g x) := by
  refine rho_comm_of_split (fun p => R'.F.obj (SphericalRealization.KS p.1
    (SphericalRealization.fst_ne_of_K Y p)))
    (fun p => (R'.finrank_F_KS h hchar p.1 (SphericalRealization.fst_ne_of_K Y p)).trans
      (hall p.1 (SphericalRealization.fst_ne_of_K Y p)))
    (fun p => R'.F.map (ObjectProperty.homMk (E.fp Y.obj p) :
      Y ⟶ SphericalRealization.KS p.1 (SphericalRealization.fst_ne_of_K Y p)))
    (fun p => R'.F.map (ObjectProperty.homMk (E.fι Y.obj p) :
      SphericalRealization.KS p.1 (SphericalRealization.fst_ne_of_K Y p) ⟶ Y)) ?_ g g' x
  simp only [← Functor.map_comp]
  rw [← Functor.map_sum, SphericalRealization.decomp_K, CategoryTheory.Functor.map_id]

include R' in
/-- **No `K ≃ Rep(G)` for nonabelian `G` of order six**: some `N_{XX}^c ≠ 1`. -/
theorem exists_ne_one (h : R.IsRankOneExtension X) (hchar : ∀ Ψ : RepFiber G, Nonempty Ψ.GalChar)
    (hna : ∃ g g' : G, g * g' ≠ g' * g) : ∃ c, c ≠ X ∧ R.N X X c ≠ 1 := by
  by_contra hcon
  simp only [not_exists, not_and, not_not] at hcon
  obtain ⟨g, g', hne⟩ := hna
  apply hne
  apply comm_of_regular
  intro x
  let i := R'.eqv.counitIso.app (A G)
  obtain ⟨y, rfl⟩ : ∃ y, lin i.hom y = x :=
    ⟨lin i.inv x, by rw [← lin_comp_apply, i.inv_hom_id, lin_id_apply]⟩
  rw [← lin_comm, ← lin_comm, ← lin_comm, ← lin_comm]
  exact congrArg (lin i.hom) (R'.rho_comm_of_all_one h hchar hcon (R'.eqv.inverse.obj (A G)) g g' y)

end IntegralRepEquiv

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- **The `Rep(G)` exclusion for nonabelian `G` all of whose fiber functors have a Galois
character**: a spherical realization of a rank-one extension with irrational `d_X` cannot have
integral part `K` tensor equivalent to `Rep(G)`. -/
theorem no_integralRepEquiv_of_galChar (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    [Fact (R.IsSubring (fun c => c ≠ X))] {G : Type} [Group G] [Fintype G] [DecidableEq G]
    (hchar : ∀ Ψ : RepFiber G, Nonempty Ψ.GalChar) (hna : ∃ g g' : G, g * g' ≠ g' * g)
    (R' : IntegralRepEquiv E X G) : False := by
  obtain ⟨c, hc, hne⟩ := R'.exists_ne_one h hchar hna
  exact budget_core_of_coend_comm E F X h hirr (R'.coend_comm h hchar) c hc hne

/-- **The `Rep(G)` exclusion, `|G| = 6` nonabelian (i.e. `G ≅ S₃`).** -/
theorem no_integralRepEquiv_of_card_six (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    [Fact (R.IsSubring (fun c => c ≠ X))] {G : Type} [Group G] [Fintype G] [DecidableEq G]
    (h6 : Fintype.card G = 6) (hna : ∃ g g' : G, g * g' ≠ g' * g)
    (R' : IntegralRepEquiv E X G) : False :=
  no_integralRepEquiv_of_galChar E F X h hirr (fun Ψ => Ψ.exists_galChar_of_card_six h6) hna R'

/-- **`K ≃ Rep(S₃)` is impossible.** -/
theorem no_integralRepEquiv_S3 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    [Fact (R.IsSubring (fun c => c ≠ X))]
    (R' : IntegralRepEquiv E X (Equiv.Perm (Fin 3))) : False := by
  refine no_integralRepEquiv_of_card_six E F X h hirr (by decide) ?_ R'
  refine ⟨Equiv.swap 0 1, Equiv.swap 1 2, ?_⟩
  decide

end AutoTQFT
