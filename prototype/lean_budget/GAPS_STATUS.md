# Status of `Gaps.lean` (current)

* `centreData_exists`: proved (`CentreDataExists.lean`).
* `centreDataEven_exists`: proved (`CentreDataEvenBuild.lean`, `centreDataEven_nonempty`),
  using `OstrikAlgebra.lean`, `CentreCharacters.lean`, `OstrikSummand.lean`,
  `OstrikConsequences.lean`, `SubIndicator.lean` and `IntegralPartCentre.lean`.
* The five `no_centreDataEven_N*_K*`: proved.
* `ds_lemma_4_3`: still `sorry`. Its version for spherical realizations is proved
  (`SphericalRealization.ds_lemma_4_3_spherical`). The stated version assumes only
  `Categorifiable R`, i.e. a `FusionRealization` with no pivotal structure. It additionally needs
  either a spherical structure on an arbitrary fusion category realizing `R`, or the centre and
  induction theory without a pivotal structure. Both rest on the Etingof–Nikshych–Ostrik results
  (pseudo-unitarity, the pivotalization, the tensor isomorphism `id ≅ (−)****`), which are not
  in the project or in Mathlib.

The text below is the earlier status report, kept for reference.

# Status of the three remaining `sorry`s in `Gaps.lean`

The open statements are `ds_lemma_4_3`, `centreData_exists` and `centreDataEven_exists`.
This session did not change any Lean file. These three remain `sorry`; every other
declaration in the project is proved.

## 1. Are the statements false as formalized? No counterexample route was found

Every definition they depend on was re-read and checked against the intended
mathematical notion:

* `FusionRealization` gives a genuine fusion category over `ℂ`. It is abelian and
  `ℂ`-linear, with bilinear composition and tensor product (`Linear`, `MonoidalLinear`)
  and finite-dimensional Hom spaces. It is rigid. It is semisimple with finitely many
  simples (`decomp`, `separates`) and has a simple unit (`unit_iso`). Its fusion rules
  are given by `mult`.
* `SphericalStructure` is a genuine pivotal structure. It is natural and compatible
  with the tensor product and the unit, and its left and right traces agree on all
  endomorphisms.
* `IsRankOneExtension`, `rankOneN` and `rankOneKappa` describe the intended rings.
  Closure of `K`, self-duality of `X` and absorption are proved consequences.
* Every field of `CentreData` and `CentreDataEven` holds for the real Drinfeld-centre
  data of an actual spherical fusion category, by the cited results:
  * the Ng–Schauenburg formula, `ν₀ = dim`, `ν₁ = δ`, and `ν₂ ∈ {±1}` (self-dual) or `0`;
  * Ng–Schauenburg Cor. 8.2 for the integral part `K` of odd dimension `N`;
  * the BNRW Cauchy theorem applied to `Z(C)`, where `dim Z(C) = (dim C)²` and the norm
    of `dim C = 2N + κ·dimS X` is `N(κ²+4N)`;
  * `√s ∈ ℚ(ζ_M)` for a suitable `M`. This needs `4 ∣ M` only when `s ≢ 1 (mod 4)`,
    and in that case `κ²+4N` is even, so the condition in `hM_cauchy` still holds;
  * Ostrik's induced unit for the one-dimensional character `(d_c, κ − d)`. It gives
    `dim V = (2+kd)/(2+kd') = 1 + kd`, hence `F(V) = 𝟙 + kX` when `d` is irrational.

So no field is stronger than the mathematics it stands for. A disproof would require an
actual fusion category that violates a published theorem.

## 2. Why the data cannot be built from cheap "fake" values

`CentreData` asks only for *some* finite set `Z` with twists, multiplicities and
indicators satisfying the listed identities. It does not ask for the real centre.
However, the project already proves (`CentreData.kappa_eq_N`, `SphericalBridge.lean`)
that any such data forces `κ = N` whenever `N` and `κ` are both odd. Likewise,
`CentreDataEven` forces the five exclusions proved last session.

So any construction of the data, fake or real, would itself prove those results for
every spherical fusion category. According to `NOTES_section4_4.md`, Corollary 4.5 and
the even-parity exclusions are new. Their only known proofs use:

1. the Ng–Schauenburg indicator formula through the Drinfeld centre;
2. the parity of the twist order, i.e. the `p = 2` case of the BNRW Cauchy theorem, so
   that the Galois automorphism `σ₂` exists.

There is no elementary shortcut through the interface.

## 3. What a complete proof needs, none of which is in Mathlib

Mathlib provides the monoidal and braided category `CategoryTheory.Center`. It does not
provide the following, each a substantial formalization project:

1. **The centre of a spherical fusion category is a fusion category.** It must be shown
   linear, abelian and semisimple with finitely many simples. Semisimplicity needs
   `dim C ≠ 0` and the separability of the induction monad `I`. Rigidity of the centre
   is also needed.
2. **The induction `I ⊣ F`**, `I(V) = ⊕ S_i^* ⊗ V ⊗ S_i`, with its half-braiding, and
   the ribbon structure on `Z(C)` induced by the spherical structure.
3. **Müger's theorem** that `Z(C)` is modular (non-degenerate S-matrix), then the
   Verlinde formula and the projective `SL(2,ℤ)` representation.
4. **Vafa / Anderson–Moore**: the twists are roots of unity.
5. **Ng–Schauenburg**: generalized Frobenius–Schur indicators, Theorem 4.1 (the
   formula), Theorem 5.5 (cyclotomicity) and Corollary 8.2.
6. **The BNRW Cauchy theorem.** It needs Galois symmetry of modular data (Coste–Gannon,
   Dong–Lin–Ng) on top of 3–5.
7. **Ostrik's induced-unit theorems** (arXiv:1309.4822, Thms 2.5 and 2.13), i.e. formal
   codegrees.
8. **Dong–Schopieray Lemma 4.3** and the canonical-spherical-structure input
   (Dong–Chen–Wang Thm 4.5). These rest on 7. The ring-level analogue of `N ∣ κ` is
   false (near-group rings), so categorical input is unavoidable.

Each layer is a large body of mathematics that has not been formalized in any proof
assistant. Together they amount to formalizing a substantial part of the modern theory
of modular tensor categories.

## 4. What is proved in the project

* Every module except `Gaps.lean` is `sorry`-free.
* The five even-parity exclusions `no_centreDataEven_N*_K*` are proved. The proof
  uses `native_decide` for the finite checks.
* The three statements above stay `sorry`. They are true as far as can be determined
  (Sections 1–2), but proving them requires the theory listed in Section 3.
