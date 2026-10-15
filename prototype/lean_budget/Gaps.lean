import SharpForm
import EvenBudget
import MomentDuality
import EvenCertN4K12
import EvenCertN4K16
import EvenCertN5K20
import EvenCertN6K18
import EvenCertN7K28
import CentreDataExists
import CentreDataEvenBuild
import DSGeneral

/-!
# Open inputs of the multiplicity-budget formalization

Every other module of this project is `sorry`-free. The statements below are the inputs
that the proved theorems carry as named hypotheses or structure interfaces. Each is
stated exactly as it is consumed; a proof (or a counterexample showing that a statement
is false as formalized) is wanted.

1. `ds_lemma_4_3` — Dong–Schopieray Lemma 4.3: for a categorifiable rank-one extension
   with irrational FP dimension of `X`, `N ∣ κ`. It is the hypothesis `hDS` of
   `conjecture_iff_sharp`.
2. `centreData_exists`, `centreDataEven_exists` — the Drinfeld-centre inputs
   (`CentreData`, `CentreDataEven`; each field's docstring names its literature source:
   Ng–Schauenburg Thm 4.1/5.5, Cor 8.2, Bruillard–Ng–Rowell–Wang Cauchy theorem,
   Ostrik's induced unit) exist for every spherical realization of a rank-one extension.
3. `no_centreDataEven_N4_K12`, ... — the even-parity square-moment exclusions: for the
   listed `(N, κ)` no `CentreDataEven` exists. On paper: weak duality (`weak_duality`,
   `exists_branch` in `MomentDuality.lean`) against rational certificate functionals in
   the Galois-averaged coordinates of roots of unity over `ℚ(√s)` (`GaloisAverage.lean`),
   bounded by `1` on every root of unity, with dual value exceeding the mass
   `W = 2N + (N² - 1) k² / 2`.

   Status: the five statements of item 3 are proved, kernel-checked (no `native_decide`).
   The general per-pair certificate theorem is `isEmpty_centreDataEven_of_pairCert`
   (`PairExclusion.lean`, closed-form coordinates in `PairCertificate.lean`); the five
   instances, with their certificates, are in `EvenCertN4K12.lean`, `EvenCertN4K16.lean`,
   `EvenCertN5K20.lean`, `EvenCertN6K18.lean` and `EvenCertN7K28.lean`.

   Item 2 is proved: `centreData_exists` in `CentreDataExists.lean` and
   `centreDataEven_exists` in `CentreDataEvenBuild.lean` (`centreDataEven_nonempty`). Item 1 is
   proved for spherical realizations (`SphericalRealization.ds_lemma_4_3_spherical`); the
   statement below, for a bare `FusionRealization`, remains open (`sorry`): it additionally
   needs a spherical structure on an arbitrary fusion category realizing `R`.
-/

namespace AutoTQFT

open Finset

/-! ### 1. Dong–Schopieray Lemma 4.3 -/

/-- **Dong–Schopieray Lemma 4.3**: `N ∣ κ` for a categorifiable rank-one extension with
irrational `d_X`. -/
theorem ds_lemma_4_3 : ∀ (ι : Type) [Fintype ι] [DecidableEq ι] (R : FusionRingData ι)
    (F : FPDim R) (X : ι), Categorifiable R → R.IsRankOneExtension X →
      Irrational (F.d X) → R.rankOneN X ∣ R.rankOneKappa X := by
  intro ι _ _ R F X hcat h hirr
  obtain ⟨E⟩ := hcat
  exact E.rankOneN_dvd_kappa F h hirr

/-- Theorem 3.19 unconditionally (follows from `ds_lemma_4_3` and `conjecture_iff_sharp`). -/
theorem conjecture_iff_sharp' :
    Conjecture ↔
      ∀ (ι : Type) [Fintype ι] [DecidableEq ι] (R : FusionRingData ι) (F : FPDim R) (X : ι),
        Categorifiable R → R.IsRankOneExtension X → Irrational (F.d X) →
          R.rankOneKappa X ≤ 2 * R.rankOneN X :=
  conjecture_iff_sharp ds_lemma_4_3

/-! ### 2. Existence of the Drinfeld-centre interfaces -/

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- The centre data of Corollary 4.5 exist for every spherical realization of a rank-one
extension. -/
theorem centreData_exists (E : SphericalRealization R) (X : ι)
    (h : R.IsRankOneExtension X) : Nonempty (CentreData E X) :=
  E.centreData_nonempty h

/-- The even-parity centre data exist for every spherical realization of a rank-one
extension with irrational FP dimension of `X`. -/
theorem centreDataEven_exists (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) :
    Nonempty (CentreDataEven E X) :=
  E.centreDataEven_nonempty h (E.dimS_not_rational F h hirr)

/-! ### 3. Even-parity square-moment exclusions

`R(C₄,12)` and `R(C₂×C₂,12)` have `(N, κ) = (4, 12)`; `R(C₄,16)` has `(4, 16)`;
`R(C₅,20)` has `(5, 20)`; `R(C₆,18)` and `R(Rep S₃,18)` have `(6, 18)`; `R(C₇,28)` has
`(7, 28)`. -/

theorem no_centreDataEven_N4_K12 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 4) (hκ : R.rankOneKappa X = 12) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_N4_K12 E F X h hirr hN hκ

theorem no_centreDataEven_N4_K16 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 4) (hκ : R.rankOneKappa X = 16) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_N4_K16 E F X h hirr hN hκ

theorem no_centreDataEven_N5_K20 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 5) (hκ : R.rankOneKappa X = 20) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_N5_K20 E F X h hirr hN hκ

theorem no_centreDataEven_N6_K18 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 6) (hκ : R.rankOneKappa X = 18) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_N6_K18 E F X h hirr hN hκ

theorem no_centreDataEven_N7_K28 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 7) (hκ : R.rankOneKappa X = 28) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_N7_K28 E F X h hirr hN hκ

end AutoTQFT
