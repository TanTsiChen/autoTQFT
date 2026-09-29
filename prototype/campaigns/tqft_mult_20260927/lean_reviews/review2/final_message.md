| Item | Verdict | Evidence |
|---|---|---|
| `FusionRealization` as a witness for ENO categorifiability | OK | Its fields supply the required categorical properties and identify the based Grothendieck ring. [MultiplicityBudget.lean:207]($AUTOTQFT_WORK/multiplicity-budget/lean435/MultiplicityBudget.lean:207). The comparison with ENO is mathematical; no separate equivalence theorem is formalized. |
| Right duals, involution, and universes | OK | Objectwise double-dual isomorphisms hold in every fusion category. The universe restriction permits equivalent models. `MultiplicityBudget.lean:209`, `MultiplicityBudget.lean:225`. |
| Braided witness | OK | It adds Mathlib’s actual braiding structure to the fusion witness. `MultiplicityBudget.lean:1290`. |
| `NearIntegralIndicatorData` as categorical data | issue | It is a numerical interface, without a category, fusion ring, or identification with an actual center. [NearIntegralIndicator.lean:39]($AUTOTQFT_WORK/multiplicity-budget/lean435/NearIntegralIndicator.lean:39). |
| Identification of spherical dimensions with FP dimensions | issue | The comments describe the canonical pseudo-unitary interpretation. The formal equations also accommodate the other quadratic root, but this requires a different interpretation and an unformalized categorical argument. `NearIntegralIndicator.lean:67`, `NearIntegralIndicator.lean:87`. |
| NS Corollary 8.2(ii), Cauchy, and enlargement of the cyclotomic field | OK | The required consequences follow under the stated categorical hypotheses. They remain assumptions of the Lean interface. |
| Joint consistency of the indicator fields | OK | An explicit model over \(\mathbb Q(\zeta_5)\), given below, satisfies every field with \(N=\kappa=1\). |
| Indicator elimination | OK | The assembly follows the paper’s algebraic argument and discharges its nonvanishing requirements. `NearIntegralIndicator.lean:158`, `MultiplicityBudget.lean:1481`. |
| Cyclotomic sign and normalized trace | OK | Both statements have sufficient hypotheses and allow the stated generality of ambient fields. [CyclotomicTwo.lean:53]($AUTOTQFT_WORK/multiplicity-budget/lean435/CyclotomicTwo.lean:53), [CyclotomicTrace.lean:49]($AUTOTQFT_WORK/multiplicity-budget/lean435/CyclotomicTrace.lean:49). |
| Description in §11 | overclaim | Several sentences confuse named assumptions with absence of assumptions, retain obsolete “content-free” language, or overstate the categorical interpretation and certificate status. Corrections are listed below. |

I checked all seven Lean source files directly with `lake env lean`, without running `lake build`. All passed. I reran the 65 declarations in `Axioms.lean` and `Axioms3.lean`, and additionally audited the four indicator-core declarations and `budget_braided_of_gapConjecture`. All 70 reported only `propext`, `Classical.choice`, and `Quot.sound`. I also checked consequences asserting simplicity of the tensor unit and its one-dimensional endomorphism space through Lean stdin. Testing used `instrMCPdev`. No files were modified.

The primary texts actually read were:

| Abbreviation | Primary source and location read |
|---|---|
| NS | Ng–Schauenburg, arXiv:math/0601012, supplied [ns.txt]($AUTOTQFT_WORK/multiplicity-budget/codex/review2/ns.txt:529). Theorem 4.1 and equation (4.3): lines 529 and 547; Remark 4.6: line 642; Theorem 5.5: line 746; Corollary 8.2: line 1426. |
| ENO | Etingof–Nikshych–Ostrik, *On fusion categories*, arXiv:math/0203060v11, local primary-text extraction [math_0203060.txt]($AUTOTQFT_WORK/multiplicity-budget/scratch/lit/math_0203060.txt:28). Definition: lines 28 and 125; Proposition 2.1: line 169; Theorem 2.3: line 194; Corollary 2.10: line 241; Propositions 8.23–8.24: lines 1708 and 1733. |
| BNRW | Bruillard–Ng–Rowell–Wang, *Rank-finiteness for modular categories*, arXiv:1310.7050v3, local primary-text extraction [1310.7050.txt]($AUTOTQFT_WORK/multiplicity-budget/scratch/lit/1310.7050.txt:797). Theorem 3.9 and its proof: line 797. |

For question 1, `Nonempty (FusionRealization R)` has the intended mathematical meaning, allowing replacement of a category by an equivalent model and choosing representatives of its simple objects. I found no missing ENO hypothesis that permits a non-fusion category to satisfy this structure.

| Requirement or concern | Assessment and Lean evidence |
|---|---|
| Semisimplicity and finitely many simple isomorphism classes | `simple`, `separates`, and `decomp` suffice. The decomposition index \(\Sigma i,\operatorname{Fin}(m_i)\) is finite because `ι` is a `Fintype`. Every simple object must be isomorphic to one listed summand, and `separates` prevents duplicate labels. `MultiplicityBudget.lean:221`, `MultiplicityBudget.lean:223`. |
| Simple unit | `S R.unit` is simple and isomorphic to the tensor unit. No separate field is necessary. `MultiplicityBudget.lean:221`, `MultiplicityBudget.lean:224`. |
| \(\operatorname{End}(\mathbf1)=\mathbb C\) | Finite-dimensional Schur’s lemma over the algebraically closed field \(\mathbb C\) gives this as a \(\mathbb C\)-algebra isomorphism via scalar multiples of the identity. The supplied Schur theorem gives the corresponding Hom dimensions. `MultiplicityBudget.lean:218`, `MultiplicityBudget.lean:239`. |
| Rigidity | `RigidCategory` supplies both left and right duals, with evaluation, coevaluation, and triangle identities. `MultiplicityBudget.lean:217`; Mathlib `CategoryTheory/Monoidal/Rigid/Basic.lean:732`. |
| Linearity of tensor product | `MonoidalPreadditive` and `MonoidalLinear ℂ` impose the relevant additive and scalar compatibility. `MultiplicityBudget.lean:215`. Tensor exactness follows in a semisimple abelian category. |
| Separate `Abelian` and `HasFiniteBiproducts` fields | Redundant but harmless. The latter follows from the former; Mathlib deliberately does not register that implication globally as an instance. Mathlib `CategoryTheory/Abelian/Basic.lean:275`. These fields do not exclude ENO fusion categories. |
| Multiplicity convention | \(\dim_{\mathbb C}\operatorname{Hom}(S_k,S_i\otimes S_j)\) is precisely the multiplicity of \(S_k\). Using Hom in the opposite direction gives the same dimension by semisimplicity and Schur’s lemma. No dual on \(k\) is missing. `MultiplicityBudget.lean:226`. |
| Braided version | `BraidedCategory` supplies the braiding and hexagon laws for the existing monoidal structure. No symmetry, ribbon structure, or nondegeneracy is imposed. `MultiplicityBudget.lean:1290`. |

The choice of right dual is legitimate. Mathlib’s postfix `ᘁ` denotes a dual with coevaluation \(\mathbf1\to X\otimes X^\ast\) and evaluation \(X^\ast\otimes X\to\mathbf1\); NS calls this convention a left dual. This terminology difference has no effect on the based ring.

Compatibility of `dual_iso` with `R.dual_dual` does require the objectwise fact that a simple object is isomorphic to its double dual. That fact holds for every fusion category: ENO Proposition 2.1, read at `math_0203060.txt:169`, proves it by identifying left and right duals through semisimplicity. It extends to all objects by direct sums. It does **not** assert a monoidal natural isomorphism from the identity functor to double duality. Consequently, the structure does not silently assume a pivotal structure or the pivotal-existence conjecture. The relevant fields are `MultiplicityBudget.lean:105` and `MultiplicityBudget.lean:225`.

The universe choice restricts the presentation, not the mathematical categorifiability question. A fusion category has an equivalent model whose objects are finite multiplicity tuples and whose morphisms are finite matrices over \(\mathbb C\), with transported tensor structure. Such a model fits `C : Type 1` and `Category.{0} C`. A finite basis living in a larger universe can likewise be replaced by `Fin r`. The development has not formalized this general shrinking-and-transport argument. It has formalized a concrete vector-space witness and basis relabelling: [TrivialRealization.lean:61]($AUTOTQFT_WORK/multiplicity-budget/lean435/TrivialRealization.lean:61) and `TrivialRealization.lean:115`.

For question 2, the following table accounts for every field. Here “a” means the stated mathematical data, definition, or hypothesis; “b” means a consequence of the cited mathematics; and “c” identifies an extension or strengthening requiring qualification. Auxiliary choices are not themselves numbered literature theorems.

| Fields | Intended statement and classification | Evidence |
|---|---|---|
| `E`, `field`, `alg` | **b:** choose a characteristic-zero coefficient field containing the required dimensions and twists, conventionally \(\mathbb Q(\zeta_M)\). The formal structure is weaker: it permits any field with a \(\mathbb Q\)-algebra structure. | `NearIntegralIndicator.lean:41`. |
| `M`, `hM` | **b:** an odd common multiple of the twist order and \(s\). Oddness follows from BNRW’s Cauchy theorem and the norm calculation, followed by an odd least common multiple. It is not literally the Cauchy theorem. | `NearIntegralIndicator.lean:45`; BNRW Theorem 3.9, primary text line 797. |
| `ζ`, `hζ` | **a:** a chosen primitive \(M\)-th root in the coefficient field. | `NearIntegralIndicator.lean:48`. |
| `σ`, `hσ` | **b:** cyclotomic Galois theory supplies \(\zeta_M\mapsto\zeta_M^2\) when \(M\) is odd. For an arbitrary larger `E`, existence of an automorphism of `E` extending that action is an additional requirement; containing \(\zeta_M\) alone does not imply it. | `NearIntegralIndicator.lean:51`. |
| `K`, `fintypeK`, `decEqK`, `e` | **b:** choose representatives of the finitely many simples of the integral fusion subcategory and its unit. Decidable equality is a harmless classical choice. Formally, these fields supply only a finite set with a distinguished element. | `NearIntegralIndicator.lean:54`; ENO definition, primary text line 125. |
| `dK`, `dK_unit` | **b:** integral FP dimensions, with unit dimension one. Positivity of nonunit dimensions is not recorded. | `NearIntegralIndicator.lean:58`. |
| `N`, `hN_def` | **a:** \(N=\sum_c d_c^2=\operatorname{FPdim}K\). | `NearIntegralIndicator.lean:61`. |
| `κ`, `hN`, `hκ` | **a:** the nonnegative integer multiplicity parameter and the theorem’s oddness assumptions. These are hypotheses of the obstruction, not consequences valid for arbitrary categories. | `NearIntegralIndicator.lean:63`. |
| `d`, `hd` | **b:** applying a compatible dimension character to \(\rho^2=\sum d_c c+\kappa\rho\) gives \(d^2=N+\kappa d\). The field does not select the positive root or assert that `d` is FP dimension. | `NearIntegralIndicator.lean:67`. |
| `c`, `s`, `hcs`, `hs` | **b:** the squarefree decomposition of the positive integer \(\kappa^2+4N\). This is elementary arithmetic. | `NearIntegralIndicator.lean:70`. |
| `hsM` | **b:** a permissible choice of the enlarged conductor \(M=\operatorname{lcm}(T,s)\). It does not assert a new restriction on the original twist order \(T\). | `NearIntegralIndicator.lean:74`. |
| `Z`, `fintypeZ` | **b:** the center has finitely many simple isomorphism classes. NS uses its modularity in the discussion preceding Theorem 4.1. Formally, `Z` is merely a finite type. | `NearIntegralIndicator.lean:76`; `ns.txt:479`. |
| `θ`, `hθ` | **b:** center twists have finite order, and that order divides the chosen \(M\). NS Theorem 5.5 identifies the twist order with the FS exponent. Individual twists need not be primitive \(M\)-th roots. | `NearIntegralIndicator.lean:79`; `ns.txt:746`. |
| `mK`, `mρ` | **a:** nonnegative integer multiplicities of the forgetful images of center simples. No actual forgetful functor is present in the structure. | `NearIntegralIndicator.lean:82`. |
| `νK`, `νρ` | **a/b:** higher indicators, taking values in the chosen field by the indicator formula. **c:** indexing by all naturals also introduces an index-zero value, which needs a convention. | `NearIntegralIndicator.lean:85`. |
| `nsK`, `nsρ` | **b:** the expanded NS formula after identifying categorical dimensions with the displayed expressions. **c:** the interpretation using FP dimensions is stronger than NS’s general spherical statement; the quantifier also includes zero. | `NearIntegralIndicator.lean:88`; NS Theorem 4.1 and equation (4.3), `ns.txt:529`, `ns.txt:547`. |
| `ν1K`, `ν1ρ` | **a:** \(\nu_1(V)=[V:\mathbf1]\), specialized to simple objects and to \(\rho\ne\mathbf1\). | `NearIntegralIndicator.lean:93`; NS Remark 4.6, equation (4.5), `ns.txt:642`. |
| `ν2K` | **b:** the contrapositive of NS Corollary 8.2(ii), applied to the integral subcategory, together with vanishing on non-self-dual simples and \(\nu_2(\mathbf1)=1\). | `NearIntegralIndicator.lean:97`; `ns.txt:1426`. |
| `ν2ρ` | **b:** the second indicator of a self-dual simple is the trace of an involution on a one-dimensional space, hence is \(1\) or \(-1\). Pseudo-unitarity is unnecessary. | `NearIntegralIndicator.lean:98`; the indicator-operator discussion at `ns.txt:1417`. |

NS Corollary 8.2(ii) says: for a spherical fusion category over \(\mathbb C\), with dimension field \(F=\mathbb Q\), existence of a nontrivial self-dual simple forces its categorical global dimension to be even. It does not require an independent assumption that its exponent is odd.

“An integral fusion subcategory of odd dimension” is a valid application, rather than the literal statement. ENO Propositions 8.23–8.24 give the integral subcategory its canonical spherical structure with dimensions \(d_c\in\mathbb Z\). Its dimension field is then \(\mathbb Q\) and its global dimension is \(N\). Odd \(N\) excludes nontrivial self-dual simples. Self-duality is independent of the spherical structure, so the required indicator vanishing also holds for the structure inherited from the ambient category. This application is to \(K\), not to the generally nonintegral ambient category.

The dimension issue requires distinguishing the comments from the actual Lean type. NS Theorem 4.1 uses **categorical** dimensions:
\[
\dim(\mathcal C)\nu_j(V)
 =\sum_Z\theta_Z^j\dim(Z)[F(Z):V].
\]
The documented substitution \(\dim Z=\operatorname{FPdim}F(Z)\) is justified for the canonical spherical structure of a pseudo-unitary category. It is not a consequence of sphericality alone.

Nevertheless, the existing numerical structure can accommodate arbitrary spherical rank-one extensions. Put \(x=\dim(\rho)\). A simple object has nonzero spherical dimension, by ENO Theorem 2.3 and Corollary 2.10, read at the locations above. The absorption rule gives
\[
\dim(c)x=d_cx,\qquad\text{hence}\qquad \dim(c)=d_c.
\]
Therefore
\[
x^2=N+\kappa x,\qquad
\dim\mathcal C=N+x^2,\qquad
\dim Z=\sum_c d_c[F(Z):c]+x[F(Z):\rho].
\]
Taking the Lean field `d` to be \(x\) gives exactly its equations, including when \(x\) is the negative quadratic root.

Thus the Lean assembly proves a numerical implication covering both roots. Its documented FP-dimensional interpretation covers the canonical pseudo-unitary case. An arbitrary spherical interpretation is also mathematically available after the preceding argument, but neither categorical construction has been formalized. The report’s spherical extension is not refuted by the code; its explanation omits this step and its comments use the wrong dimension terminology for that extension.

The norm calculation is correct. With \(x'=\kappa-x\),
\[
D=N+x^2=2N+\kappa x,\qquad
DD'=N(\kappa^2+4N).
\]
For odd \(N,\kappa\), the discriminant is \(5\bmod8\), so it is nonsquare. This is the actual norm from the quadratic dimension field. The absolute norm from a larger coefficient number field is a power of this integer, and remains odd.

BNRW Theorem 3.9 equates the prime-ideal divisors of the global dimension and the FS exponent in the relevant cyclotomic integer ring. An odd quadratic norm excludes primes over \(2\), hence excludes an even exponent. BNRW uses the notation \(D^2\) for global dimension; that notation must not be confused with the report’s \(D\). Applying the theorem to the center instead squares the relevant dimension and does not change the parity conclusion. The integral-only Cauchy statement in NS Theorem 8.4 would not suffice for this ambient category; the cited BNRW theorem does.

Taking \(M=\operatorname{lcm}(T,s)\) is legitimate. Both inputs are odd. Since \(T\mid M\), every twist still satisfies \(\theta^M=1\). The automorphism of \(\mathbb Q(\zeta_M)\) sending every \(M\)-th root to its square restricts to the corresponding automorphism of \(\mathbb Q(\zeta_T)\). It simultaneously has the required action on the quadratic subfield. Only minimality of \(M\) is lost, and the proof never uses minimality.

The index-zero quantifier is a minor specification issue, not an inconsistency. NS states the higher-indicator results for positive indices. One can extend the sequence periodically, setting \(\nu_0(V)=\dim(V)\); NS Proposition 4.5, equation (4.4), read at `ns.txt:594`, supplies the required zero-power sum. The Lean proof uses only indices one and two.

For question 3, an explicit model proves that the fields are jointly satisfiable mathematically. Let
\[
E=\mathbb Q(\zeta),\quad \zeta^5=1,\quad \zeta\ne1,\quad
d=1+\zeta+\zeta^4,\quad D=2+d.
\]
Then \(d^2=d+1\), and the automorphism \(\sigma(\zeta)=\zeta^2\) satisfies \(\sigma(d)=1-d\). Set
\[
K=\{e\},\quad d_K(e)=1,\quad N=\kappa=c=1,\quad s=M=5.
\]
Take four elements of `Z` with the following data:

| Center label | \(m_K(z,e)\) | \(m_\rho(z)\) | \(\theta_z\) | \(m_K(z,e)+m_\rho(z)d\) |
|---|---:|---:|---|---|
| \(z_0\) | 1 | 0 | \(1\) | \(1\) |
| \(z_1\) | 0 | 1 | \(\zeta^2\) | \(d\) |
| \(z_2\) | 0 | 1 | \(\zeta^3\) | \(d\) |
| \(z_3\) | 1 | 1 | \(1\) | \(1+d=d^2\) |

Define
\[
\nu_K(j,e)=1,\qquad
\nu_\rho(j)=\frac{d(\zeta^{2j}+\zeta^{3j})+d^2}{D}.
\]
Both NS fields then hold for every natural \(j\). The second sequence, indexed by residues modulo five, is
\[
(d,\;0,\;1,\;1,\;0).
\]
Thus all first- and second-indicator fields hold, as do the squarefree, primitive-root, automorphism, and divisibility fields. I checked these identities by exact polynomial reduction modulo
\(\Phi_5(z)=z^4+z^3+z^2+z+1\), including all five residues. This is a mathematical inhabitant of the interface; no Lean instance was added during this review.

There is no hidden algebraic omission in the proof of `kappa_eq_N`:

| Paper step | Lean implementation |
|---|---|
| Discriminant arithmetic and distinct roots | `s_mod_eight`, `discriminant_ne_zero`, and the local proof `hne`. `NearIntegralIndicator.lean:109`, `NearIntegralIndicator.lean:125`, `NearIntegralIndicator.lean:241`. |
| Galois exchange of dimension roots | `sigma_d`, applying `cyclotomic_two_neg` to \((2d-\kappa)/c\). `NearIntegralIndicator.lean:133`. |
| Squaring all twists | `sigma_theta`, using the primitive root to express every twist as a power. `NearIntegralIndicator.lean:152`. |
| Weighted NS equations | Moment definitions and the proofs `hK`, `hρ`. `NearIntegralIndicator.lean:163`, `NearIntegralIndicator.lean:169`, `NearIntegralIndicator.lean:198`. |
| First and second indicator substitutions | The four equations `e1`, `e2`, `f1`, `f2`. `NearIntegralIndicator.lean:207`. |
| Galois action on moments | Integer coefficients are fixed and twists are squared. `NearIntegralIndicator.lean:217`. |
| Legitimate cancellations | Nonzero \(N,d,D\) and distinct roots are established explicitly; the displayed norm identity supplies \(D\ne0\). `NearIntegralIndicator.lean:235`, `NearIntegralIndicator.lean:246`. |
| Elimination and \(\kappa=N\) | Invocation of the general algebraic core. `NearIntegralIndicator.lean:256`; `MultiplicityBudget.lean:1481`, `MultiplicityBudget.lean:1510`. |
| Near-group conclusion | Cancellation in \(\kappa=Nk\), using \(N>0\). `NearIntegralIndicator.lean:262`. |

The missing material is the categorical derivation of the fields, not another algebraic premise needed by this proof. In particular, self-duality is represented through `ν2ρ`; Cauchy through `hM`; and the categorical indicator identities through `nsK` and `nsρ`.

Conversely, the interface omits many conditions satisfied by genuine categorical data. It has no multiplication on `K`, no positivity requirement on `dK`, no actual center, and no forgetful functor. One can extend the displayed model by adding a nonunit label to `K` with dimension zero, all its multiplicities zero, and all its indicators zero. Every structure field still holds, although this label cannot represent a simple object of a fusion category. Zero-multiplicity extra labels can similarly be added to `Z`.

These omissions weaken the hypotheses and do not invalidate the conditional obstruction. They do prevent describing this structure as a faithful characterization of categorical indicator data. Also, `hN_def` is not used in the proof body of `kappa_eq_N`; the proof requires the numerical \(N\) in the quadratic and indicator equations, rather than reconstructing it from a fusion ring.

For question 4, `cyclotomic_two_neg` is correctly stated. It assumes a characteristic-zero field through `Algebra ℚ E`, a primitive \(M\)-th root, the specified automorphism, odd \(M\), squarefree \(s\equiv5\bmod8\), \(s\mid M\), and an element \(r\) with \(r^2=s\). It does **not** assume `E = ℚ(ζ_M)` or even that `E` is a number field. See `CyclotomicTwo.lean:53`.

That generality is sound. The proof constructs a product \(g\) of prime Gauss sums inside the field generated by the primitive root, proves \(g^2=s\) and \(\sigma(g)=-g\), and then uses \(r=\pm g\). Its action on elements outside the cyclotomic subfield is irrelevant. The construction and final comparison occur at `CyclotomicTwo.lean:60`, `CyclotomicTwo.lean:77`, and `CyclotomicTwo.lean:100`.

For positive squarefree \(s\equiv1\bmod4\),
\[
\sqrt{s}\in\mathbb Q(\zeta_M)\quad\Longleftrightarrow\quad s\mid M.
\]
For \(s>1\), necessity follows because each prime dividing the quadratic discriminant \(s\) ramifies in \(\mathbb Q(\sqrt{s})\), whereas only primes dividing \(M\) can ramify in the cyclotomic field. Sufficiency follows from the quadratic Gauss-sum construction. The case \(s=1\) is immediate.

This equivalence concerns the cyclotomic field, not an arbitrary ambient `E`. In an arbitrary extension, \(\sqrt{s}\) might exist without \(s\mid M\). The divisor assumption cannot simply be dropped from the Lean theorem: take
\[
E=\mathbb Q(\zeta_3,\sqrt5)
\]
and complex conjugation. It squares \(\zeta_3\) but fixes \(\sqrt5\), contradicting the proposed sign conclusion without that assumption.

`trace_primitiveRoot_div_finrank` is also correctly stated. It requires a number field `E`, positive \(n\), and a primitive \(n\)-th root \(\xi\in E\). Neither \(E=\mathbb Q(\xi)\) nor normality of \(E/\mathbb Q\) is required. The proof uses
\[
\operatorname{Tr}_{E/\mathbb Q}(\xi)
 =[E:\mathbb Q(\xi)]\mu(n),\qquad
[E:\mathbb Q]=[E:\mathbb Q(\xi)]\varphi(n).
\]
The extra degree cancels. The hypotheses include \(n=1\) and \(n=2\) correctly and exclude \(n=0\). See `CyclotomicTrace.lean:49` and the degree calculation at `CyclotomicTrace.lean:60`.

For question 5, the following wording in [report-draft.md]($AUTOTQFT_WORK/multiplicity-budget/report-draft.md:1214) requires correction or qualification.

| Location and wording | Correction |
|---|---|
| §11.1, line 1224: “The only warnings are Mathlib deprecation notices … and one style lint.” | Stale for the reviewed source. Fresh checking produced `haveILetI` warnings at `MultiplicityBudget.lean:562` and `MultiplicityBudget.lean:581`, plus `unnecessarySeqFocus` at `MultiplicityBudget.lean:1217`. |
| §11.1, line 1226: “The project’s own warnings are `unnecessarySeqFocus` lints.” | Incomplete for the same reason. Distinguish warnings from the current source from warnings recorded in an earlier build log. |
| §11.1, lines 1224 and 1226: the two current build descriptions give 8,970 and 8,974 jobs. | Identify these as different historical runs or retain one dated build record. This review checked the sources directly and did not reproduce either `lake build` job count. |
| §11.1, line 1237: the old opaque declarations were “uninterpreted constants” and “nothing about them could be proved or refuted.” | Use “opaque definitions with default bodies, from which no intended categorical facts had been established.” The paragraph’s parenthetical about default bodies is the necessary qualification. A stdin check confirmed that a bodyless opaque predicate stores a `default` body and is not unfolded by `#reduce`. |
| §11.1, line 1237: “`Conjecture`, … are ring-level lemmas repackaged under this hypothesis.” | `Conjecture` is a proposition definition, not a proved lemma. Its listed consequences are conditional theorems. `MultiplicityBudget.lean:270`, `MultiplicityBudget.lean:1269`. |
| §11.1, line 1237: “no external theorem (indicator formulas, the Cauchy theorem, Ostrik’s results) is assumed anywhere in the development.” | False when “assumed” includes named hypotheses. Say: “No external categorical theorem is introduced as a global Lean axiom. The indicator assembly assumes numerical consequences of NS and Cauchy as structure fields.” `NearIntegralIndicator.lean:46`, `NearIntegralIndicator.lean:88`, `NearIntegralIndicator.lean:97`. |
| §11.1, line 1237, and §11.5, line 1348: “invariance under based-ring isomorphisms … beyond relabelling.” | A based-ring isomorphism is determined by a bijection of its distinguished bases. The remaining API task is transport to a separately presented ring whose coefficients agree under that bijection. It is not a separate mathematical class of based-ring isomorphisms beyond basis relabelling. `TrivialRealization.lean:91`, `TrivialRealization.lean:144`. |
| §11.3, line 1304: “content-free … until `BraidedCategorifiable` is defined.” | Stale. It is now defined by existence of a braided fusion realization. The theorem is a conditional implication from `BraidedGapConjecture`. `MultiplicityBudget.lean:1298`, `MultiplicityBudget.lean:1315`. |
| §11.3, line 1305: the conjecture consequences are “proved, but content-free.” | Replace with “proved conditional consequences of the unproved multiplicity-budget conjecture, using ring-level results.” The categorical predicate now has the intended content. |
| §11.3, line 1291: `NearIntegralIndicatorData` and its theorems share the status “proved.” | Separate the structure definition from the proved numerical implications. The assembled conclusion is \(\kappa=N\), followed by \(k=1\) under \(\kappa=Nk\); no theorem here starts with a spherical category. `NearIntegralIndicator.lean:39`, `NearIntegralIndicator.lean:158`, `NearIntegralIndicator.lean:262`. |
| §11.4, line 1321: the missing example “needs either an `FPDim` witness … or the integer trace certificate.” | Qualify the remaining gap. FP dimension existence is already proved. The example still needs an identification or computation sufficient to establish the budget; transporting the existing near-group theorem is another route. Existence alone does not compute the inequality. `FPDimExists.lean:90`, `MultiplicityBudget.lean:1230`. |
| §11.4, line 1325: integration “requires a Mathlib compatible with `v4.32.0`.” | That is one option, not a requirement. Moving the core-only project to the existing `v4.35.0-rc3` toolchain is another option. |
| §11.5, line 1343: the proposed rational bounds “make per-ring budget and violation checks decidable over \(\mathbb Q\).” | The stated inequalities yield decidable verification of rational certificates. They do not alone provide a terminating decision procedure for every input, including boundary cases. State the additional refinement, termination, or exact algebraic-comparison argument needed. |
| §11.5, line 1350: the fields are “exactly the inputs” from the literature, including “\(\dim Z=\operatorname{FPdim}F(Z)\).” | Describe a numerical interface obtained from those inputs. Some fields are auxiliary choices or consequences; the families include index zero; categorical identifications are absent. The FP-dimensional reading is the canonical pseudo-unitary one. For arbitrary spherical categories use `d = dim ρ` and supply the absorption argument above. |
| §11.5, line 1350: “Mathlib has no spherical structure, centre simples, twists or indicators.” | Make the missing center theory precise. Mathlib already defines `Center` and its braiding, and has a generic notion of `Simple`. What is absent here is the developed spherical fusion-center theory needed to construct the finite simple data and indicator interface. Mathlib `CategoryTheory/Monoidal/Center.lean:73`, `CategoryTheory/Monoidal/Center.lean:363`, `CategoryTheory/Simple.lean:54`. |

The same dimension qualification should accompany §4.4’s assembly description at line 662 and Corollary 4.5’s proof at line 670. For the latter, explicitly insert \(\dim(c)=d_c\), proved by cancellation against \(\dim(\rho)\). The near-group spherical remark at line 659 already explains the corresponding pointed case.

The central positive status claims that survive this audit are the compilation claims for the supplied sources, the recorded axiom ledger, FP-dimension existence, the categorical witness definitions, the vector-space witness, relabelling preservation, the conditional indicator elimination, and the two number-theory statements. Historical delegation claims, timings, and comparisons with a separate repository checkout were not independently reproduced here.

For question 6, the main remaining boundary is that `FusionRealization` contains neither a spherical structure nor pseudo-unitarity. Consequently, even constructing indicator data from a **spherical** realization would not by itself prove an exclusion under bare `Categorifiable`. Such a theorem must retain its spherical hypotheses or establish the required additional structure. See `MultiplicityBudget.lean:207` and `NearIntegralIndicator.lean:39`.

The supplied nonvacuity theorem for `Categorifiable` constructs \(\mathrm{Vec}_{\mathbb C}\), not a nontrivial near-group category. The numerical model above establishes consistency of the indicator interface; it supplies no associators or categorical realization. These are different consistency checks.

Finally, the axiom audit certifies the conditional Lean implications. It does not certify the interpretation of their fields as literature statements, or produce categorical instances of those fields. In this development, the arithmetic conclusions are checked, the witness for an ordinary fusion category is mathematically faithful, and the construction connecting a spherical category to the indicator interface remains outside the formal proof.