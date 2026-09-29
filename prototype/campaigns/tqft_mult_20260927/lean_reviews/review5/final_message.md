| Item | Verdict | Evidence |
|---|---|---|
| `CentreDataEven` inputs | OK, with attribution issues | The inputs are literature statements, consequences, or choices; none assumes the square-moment conclusion. [EvenBridge.lean:29]($AUTOTQFT_WORK/multiplicity-budget/lean435/EvenBridge.lean:29) |
| Integer dimensions and the same modulus for \(Z(K)\) | OK | Absorption makes the inherited dimensions on \(K\) positive integers. NS’s indicator formula and twist-order characterization justify using the ambient modulus. [RankOneSpherical.lean:19]($AUTOTQFT_WORK/multiplicity-budget/lean435/RankOneSpherical.lean:19), [ns.txt:594]($AUTOTQFT_WORK/multiplicity-budget/codex/review5/ns.txt:594), [ns.txt:746]($AUTOTQFT_WORK/multiplicity-budget/codex/review5/ns.txt:746) |
| `multV` and its attribution | issue | The stated decomposition follows from Ostrik’s theorem, irrationality, adjunction, and positivity on \(K\). It is not the literal statement of Ostrik’s theorem. [EvenBridge.lean:43]($AUTOTQFT_WORK/multiplicity-budget/lean435/EvenBridge.lean:43), [1309.4822.txt:276]($AUTOTQFT_WORK/multiplicity-budget/scratch/lit/1309.4822.txt:276) |
| `ν0` and numerical consistency | OK | The zero-index NS equation is NS Proposition 4.5, equation (4.4); the unit normalization is compatible. No trivial numerical inconsistency was found. [SphericalBridge.lean:63]($AUTOTQFT_WORK/multiplicity-budget/lean435/SphericalBridge.lean:63), [ns.txt:594]($AUTOTQFT_WORK/multiplicity-budget/codex/review5/ns.txt:594) |
| `moments`, `mass`, `moments_at` | OK | These prove the claimed \(P_m\) and \(W\), conditional on supplied data, rank-one structure, positive \(N\), and irrational dimension. [EvenBridge.lean:92]($AUTOTQFT_WORK/multiplicity-budget/lean435/EvenBridge.lean:92), [EvenBridge.lean:229]($AUTOTQFT_WORK/multiplicity-budget/lean435/EvenBridge.lean:229), [EvenBridge.lean:249]($AUTOTQFT_WORK/multiplicity-budget/lean435/EvenBridge.lean:249) |
| First-moment bound and emptiness theorem | OK | The norm argument is valid. The exclusion theorem concludes `IsEmpty (CentreDataEven E X)` for a fixed realization, not nonexistence of that realization. [MomentBound.lean:91]($AUTOTQFT_WORK/multiplicity-budget/lean435/MomentBound.lean:91), [MomentBound.lean:105]($AUTOTQFT_WORK/multiplicity-budget/lean435/MomentBound.lean:105) |
| Rank-2 numerical remark | OK | The positive-root value is \(2+2\sqrt2>2\); the negative-root value is \(2\sqrt2-2\le2\). [report-draft-round9.md:1340]($AUTOTQFT_WORK/multiplicity-budget/report-draft-round9.md:1340) |
| `SquareMoment` and `GaloisExchange` | OK; report qualification needed | The algebraic moment theorem is stated at \(uj\), with explicit coefficient-invariance assumptions. The Galois existence statements match their documentation. [SquareMoment.lean:102]($AUTOTQFT_WORK/multiplicity-budget/lean435/SquareMoment.lean:102), [GaloisExchange.lean:58]($AUTOTQFT_WORK/multiplicity-budget/lean435/GaloisExchange.lean:58) |
| Report’s categorical-completion language | overclaim | Construction of `CentreDataEven` remains unformalized. Item 17’s “categorical reduction … in Lean” and its remaining-work list obscure that boundary. [report-draft-round9.md:1406]($AUTOTQFT_WORK/multiplicity-budget/report-draft-round9.md:1406) |

All four requested modules were checked with `lake env lean <file>` in `instrMCPdev`; all exited successfully without warnings. Their printed axiom reports contain only `propext`, `Classical.choice`, and `Quot.sound`. Additional stdin checks verified \(N>0\) from the rank-one hypotheses and the rank-2 inequalities. No files were modified, and `lake build` was not run.

The field classifications below concern actual categorical data in the intended rank-one setting. They do not assert that Lean constructs such data. Here (a) means a literature statement, (b) a consequence, (c) a stronger unsupported requirement, and (d) an auxiliary choice or convention.

| New field | Classification | Reason and evidence |
|---|---|---|
| `k` | (d) | Choice of the natural-number quotient; divisibility is expressed by `hk`. `EvenBridge.lean:30–34`. |
| `hk` | (a)/(b) | DS Lemma 4.3 explicitly supplies \(N\mid\kappa\) when \(\operatorname{FPdim}\mathcal C\) is irrational. In the precise Lean scope, irrational \(d=\dim X\) also allows \(\kappa=0\), where divisibility is trivial. For \(\kappa>0\), the two irrationality formulations agree here. [2407.15955.txt:861]($AUTOTQFT_WORK/multiplicity-budget/scratch/lit/2407.15955.txt:861). |
| `ν0` | (d) | Extension of the indicator sequence to zero by dimension, consistent with NS Proposition 4.5. `EvenBridge.lean:35–36`; `ns.txt:594–624`. |
| `z₁` | (d) | Choice of the label representing the centre’s tensor unit. `EvenBridge.lean:37–38`. |
| `hθ₁`, `mult₁` | (a) | The ribbon unit has twist one, and the forgetful tensor functor preserves the unit. `EvenBridge.lean:39–42`. |
| `zV` | (b), with a label choice (d) | The required summand exists by applying Ostrik’s induced-unit theorem to the other dimension character. `EvenBridge.lean:43–44`; `1309.4822.txt:276–281`. |
| `hzV` | (b) | The two dimension characters are distinct; Ostrik’s assignment is injective. `EvenBridge.lean:45–46`; `1309.4822.txt:276–278`. |
| `hθV` | (b) from (a) | Apply Ostrik Theorem 2.5, \(\theta_{I(\mathbf1)}=\mathrm{id}\), to this summand. [1309.4822.txt:165]($AUTOTQFT_WORK/multiplicity-budget/scratch/lit/1309.4822.txt:165). |
| `multV` | (b) | Requires the dimension calculation, irrationality, unit multiplicity one, and positive dimensions on \(K\); it is not quoted verbatim from Ostrik. `EvenBridge.lean:49–50`; DS’s proof explicitly obtains the decomposition at `2407.15955.txt:863–865`. |
| `ZK`, `θK` | (d) | Choices of centre-simple labels and their complex twist scalars. `EvenBridge.lean:51–56`. |
| `fintypeZK` | (a) | Finiteness of the centre’s simple objects, part of the categorical setting used by NS. `EvenBridge.lean:53–54`; `ns.txt:481–492`. |
| `hθK` | (b) | The ambient twist modulus also annihilates the subcategory-centre twists, as explained below. `EvenBridge.lean:57–58`; `ns.txt:764–791`. |
| `dimK` | (b), with encoding choice (d) | The inherited dimensions on \(K\) are positive integers; the pivotal forgetful functor expresses every centre dimension as a nonnegative integral combination of them. `EvenBridge.lean:59–60`; `RankOneSpherical.lean:19–23`; [RankOneAbsorption.lean:111]($AUTOTQFT_WORK/multiplicity-budget/lean435/RankOneAbsorption.lean:111). |
| `hK` | (b) | The dimension-weighted sum of NS Theorem 4.1 for \(K\). NS explicitly performs this aggregation in equation (5.1). At zero, use the chosen convention and Proposition 4.5. `EvenBridge.lean:61–65`; [ns.txt:751]($AUTOTQFT_WORK/multiplicity-budget/codex/review5/ns.txt:751). |

None of these additions needs classification (c) in the intended categorical setting. Their provenance should nevertheless distinguish literal literature statements from their consequences.

For `hK`, write \(\mathcal K\) for the integral fusion subcategory. Absorption gives
\[
\dim c=N_{XX}^{c}=d_c>0\qquad(c\in\mathcal K).
\]
Consequently, for every simple \(Y\in Z(\mathcal K)\),
\[
\dim Y=\dim F_{\mathcal K}(Y)
      =\sum_{c\in\mathcal K}[F_{\mathcal K}(Y):c]\,d_c
      \in\mathbb Z_{>0}.
\]
This uses the inherited spherical structure, whose dimensions on \(\mathcal K\) are positive. Integrality alone, without identifying that spherical structure, would not justify describing arbitrary pivotal dimensions as natural numbers.

Indicators of objects of a full pivotal fusion subcategory agree with their indicators in the ambient category. Applying NS inside \(\mathcal K\) and summing with coefficients \(d_c\) therefore gives
\[
N t_j
=\sum_{Y\in\operatorname{Irr}Z(\mathcal K)}
  (\dim Y)^2\theta_Y^j.
\]
This is exactly the aggregation in NS equation (5.1), `ns.txt:751–760`, specialized to \(\mathcal K\). It is not a Galois-equivariance assertion for individual indicators.

The same \(M\) is justified without introducing a separate modulus. Since the ambient centre twists satisfy \(\theta^M=1\), NS Proposition 4.5 gives \(\nu_M(c)=\dim c\). These equalities restrict to \(\mathcal K\). The proof of NS Theorem 5.5 shows that equality of all indicators with dimensions at this particular index forces every centre twist to satisfy \(\theta_Y^M=1\): see `ns.txt:764–791`. Equivalently, its equation (5.2) reaches equality in the triangle inequality with positive weights \((\dim Y)^2\).

Thus every legitimate ambient modulus works for \(Z(\mathcal K)\); enlargement is unnecessary. Lean still assumes `hθK`, because it does not construct the categories or prove this restriction argument. A separate modulus would be an optional interface generalization, not a repair of an unjustified assumption.

For `multV`, let \(d'=\kappa-d\). The two dimension characters have formal codegrees \(N+d^2\) and \(N+d'^2\); DS records these in [2407.15955.txt:630]($AUTOTQFT_WORK/multiplicity-budget/scratch/lit/2407.15955.txt:630) and lines 665–667. Ostrik Theorem 2.13 gives the summand associated with the other character, with
\[
[I(\mathbf1):V]=1,\qquad
\dim V=\frac{N+d^2}{N+d'^2}
      =\frac{d^2}{N}
      =1+\frac{\kappa}{N}d.
\]
Write \(\dim F(V)=a+bd\), where
\(a=\sum_{c\ne X}[F(V):c]d_c\) and \(b=[F(V):X]\).
Irrationality gives \(a=1\) and \(b=\kappa/N\). Adjunction gives unit multiplicity one, and positivity of every other \(d_c\) eliminates all other \(K\)-summands. Hence \(F(V)=\mathbf1+kX\).

This argument works for either root \(d\); it does not assume \(d>0\). The twist-one assertion comes separately from Ostrik Theorem 2.5. The `multV` docstring should therefore say “consequence of Ostrik’s induced-unit theorem under rank-one absorption and irrationality.” The report’s step (iii), which already mentions irrationality and positivity, is substantively correct: [report-draft-round9.md:734]($AUTOTQFT_WORK/multiplicity-budget/report-draft-round9.md:734).

The zero-index convention causes no conflict. Substituting `ν0` into `CentreData.ns` at zero produces
\[
\dim(\mathcal C)\dim(S_i)
=\sum_Z\dim(F(Z))[F(Z):S_i],
\]
which is NS Proposition 4.5, equation (4.4). For the unit, `ν_unit 0 = 1` agrees with \(\dim\mathbf1=1\). The first- and second-indicator normalizations concern different indices. In particular, `hK` involves only the integral complement and does not require \(\nu_0(X)=d\) to be rational.

There is also an explicit numerical consistency check. For Fibonacci, take \(N=\kappa=k=1\), \(d=(1+\sqrt5)/2\), \(M=5\), and a primitive fifth root \(\zeta\). The four centre labels can have the following data:

| Label | Forgetful image | Twist |
|---|---|---|
| \(\mathbf1\) | \(\mathbf1\) | \(1\) |
| \(V\) | \(\mathbf1+X\) | \(1\) |
| \(Z_+\) | \(X\) | \(\zeta^2\) |
| \(Z_-\) | \(X\) | \(\zeta^{-2}\) |

Set
\[
\nu_j(\mathbf1)=1,\qquad
\nu_j(X)=\frac{1+d+d(\zeta^{2j}+\zeta^{-2j})}{d+2}.
\]
Then \(\nu_0(X)=d\), \(\nu_1(X)=0\), and \(\nu_2(X)=1\). The integral subcategory is \(\mathrm{Vec}\), so its centre has one label of dimension and twist one. The remaining weights are \(1,1\), with mass \(2\). Exact arithmetic in \(\mathbb Q[\zeta]/(\Phi_5)\) verified these identities and all five residue classes of the moment formula. This checks numerical compatibility; it is not a Lean construction of a `SphericalRealization` or an inhabitant of `CentreDataEven`.

Nothing in the new fields assumes \(P_m\), \(W\), the first-moment bound, or a bound on \(k\). The record does assume divisibility and the distinguished summand, and assumes the aggregate NS formula from which equivariance follows. Those are substantive external inputs, not formalized categorical consequences in this module.

The three bridge statements match the report’s formulas. The definitions at `EvenBridge.lean:75–88` use
\[
a_Z=\sum_{c\ne X}d_c[F(Z):c],\qquad
b_Z=[F(Z):X],\qquad
w_Z=(b_Z-ka_Z/2)^2.
\]
Identification of the coefficients with \(d_c=\dim c\) comes from `RankOneSpherical.dimS_eq_coeff`. The two erased labels have \((a,b)=(1,0)\) and \((1,k)\), so each contributes \(k^2/4\). Their removal subtracts \(k^2/2\) from every moment.

`moments` proves the identity at \(uj\), with one \(u\) coprime to \(M\). Its proof constructs the exchanging automorphism at lines 118–119 and derives the integral aggregate’s equivariance at lines 184–202. `moments_at` then proves the identity for every natural index \(m\), including zero. It proves the required nonvanishing of the global dimension and uses NS periodicity and a modular inverse at lines 263–281.

`mass` derives \(t_0=N\), specializes the moment identity to zero, and uses the dimension quadratic at lines 234–245. In ordinary notation,
\[
P_0=(2d-\kappa)(d-\kappa/2)-k^2/2
   =2N+\frac{(N^2-1)k^2}{2}.
\]
It does not assume the three index-zero moments used by the generic `SquareMoment_W` theorem.

The explicit assumptions are `D : CentreDataEven E X`, `IsRankOneExtension X`, \(N>0\), and \(d\notin\mathbb Q\). Positivity of \(N\) is redundant mathematically: the unit contributes \(1\) to its defining sum. Irrationality matches the report’s nonsquare-discriminant condition through `dimS_X_quadratic`. There is no parity hypothesis and no positive-root hypothesis. The supplied record also includes all inherited `CentreData` fields, including several unused by these proofs; their existence is not discharged by the bridge.

The first-moment derivation is correct:

| Step | Lean evidence |
|---|---|
| \(w_Z=n_Z^2/4\), \(n_Z\in\mathbb Z\) | `MomentBound.lean:27–33` |
| The complex weight is the inclusion of a nonnegative real number | `MomentBound.lean:35–40` |
| \(\|\theta_Z\|=1\), using \(M\ne0\) | `MomentBound.lean:42–45` |
| Triangle inequality for any finite supported moment | `MomentBound.lean:47–54` |
| \(t_1=1\), using the unit coefficient and first-indicator normalization | `MomentBound.lean:56–65` |
| \(P_1=-(k/2)(2d-\kappa+k)\) | `MomentBound.lean:67–75` |
| Remaining real mass equals \(W\) | `MomentBound.lean:77–87` |
| \((k/2)\|2d-\kappa+k\|\le W\) | `MomentBound.lean:89–98` |

`no_centreDataEven_of_first_moment` explicitly takes the realization \(E\), rank-one and irrationality hypotheses, an external \(k\), its divisibility equation, and a strict violation. It identifies that \(k\) with any prospective record’s `D.k` before deriving the contradiction, `MomentBound.lean:105–119`. Its conclusion is unambiguously interface emptiness. It proves neither `¬ Categorifiable R` nor nonexistence of `E`.

For \(N=1,\kappa=k=2\), \(W=2\), and the left side is \(2|d|\). Thus
\[
d=1+\sqrt2:\quad 2+2\sqrt2>2,
\qquad
d=1-\sqrt2:\quad 2\sqrt2-2\le2.
\]
The report’s numerical parenthesis is correct. No rank-2 specialization or categorical exclusion is declared in these four modules.

`SquareMoment.lean` is an algebraic layer. Its coefficients are arbitrary field elements, with explicit hypotheses that the automorphism fixes them: lines 70–75, 104–112, and 158–166. It does not itself establish rationality, nonnegativity, or finite twist order. Its moment conclusions are stated at \(uj\); the exported arbitrary-index bridge is `EvenBridge.moments_at`. Its mass lemmas explicitly assume the three zero-index values, and removal requires the specified coefficient values as well as distinct labels: `SquareMoment.lean:135–139`, `155–171`, and `180–187`. The module docstrings accurately describe this algebraic scope.

`GaloisExchange.lean` proves exactly the stated existence results. The cyclotomic theorem assumes a nonzero modulus, a cyclotomic extension, a specified primitive root, and an irrational quadratic root; it returns an automorphism exchanging the roots and an exponent coprime to the modulus, lines 58–70. It does not construct the categorical dimension’s cyclotomic membership; that is supplied through `CentreData.mem_d`. “Constructed rather than assumed” is accurate for the existence of the automorphism under these hypotheses.

The report wording requiring correction is listed below. Quotations identify the affected sentences or clauses; all item-17 sentences occur on line 1406.

| Location and wording | Problem | Correction |
|---|---|---|
| [Status row, line 113]($AUTOTQFT_WORK/multiplicity-budget/report-draft-round9.md:113): “the even-parity square-moment problem for spherical realizations, conditional on `CentreDataEven`” | Omits the rank-one and irrational-dimension hypotheses. | “For a spherical realization of a rank-one extension with irrational \(\dim X\), supplied `CentreDataEven` implies the stated moments and mass.” Mention that \(N>0\) is explicit in Lean and follows from rank-one structure. |
| Same row: “certificates and tail bound not in Lean” | Overbroad after adding `MomentBound`. | “The first-moment triangle certificate is in Lean; the Galois-averaged per-ring certificates and tail bound are not.” |
| [§11.3, line 1337]($AUTOTQFT_WORK/multiplicity-budget/report-draft-round9.md:1337): the sentence beginning “algebraic core … in any field of characteristic zero,” ending “gives \(P_j\) and \(W\) … exactly as in §4.4” | Suppresses coefficient invariance and the exact removed-term assumptions; the exported moment identity is at \(uj\). | State that \(\sigma\) fixes \(a_Z,b_Z\), that the required root relations and \(N>0\) are supplied, and that removal uses \((a,b)=(1,0),(1,k)\). Say \(P_{uj}\); arbitrary \(m\) is supplied by `EvenBridge.moments_at`. Retain the explicit zero-index assumptions for \(W\). |
| [§11.3, line 1340]($AUTOTQFT_WORK/multiplicity-budget/report-draft-round9.md:1340): “`CentreDataEven` forces … and a ring violating this bound has no `CentreDataEven`” | The theorem concerns a fixed realization and its chosen spherical dimension, under rank-one and irrationality hypotheses. | “Under the bridge hypotheses, every supplied `CentreDataEven E X` satisfies the bound; a strict violation for that \(E,X\) implies `IsEmpty (CentreDataEven E X)`.” The rank-2 numerical parenthesis can remain. |
| [§11.5 item 17, line 1406]($AUTOTQFT_WORK/multiplicity-budget/report-draft-round9.md:1406): “`SquareMoment.lean` is the algebraic core … from the indicator equations and the equivariance … the completed-square identities for \(P_j\) and \(W\)” | Unlike the §11.3 row, this sentence omits the additional zero-index assumptions for mass; it also suppresses coefficient invariance, removed-term values, and the \(uj\) index. | Apply the preceding `SquareMoment` correction and explicitly say that the mass theorem assumes \(A_0,B_0,C_0\). |
| Same item: “`EvenBridge.lean` defines `CentreDataEven` … and proves … for a spherical realization …” | The conclusion needs a supplied inhabitant of the interface; the sentence can be read as obtaining one from the realization. | Insert “given `D : CentreDataEven E X`” before the conclusion. Replace “each field’s docstring names its source” with wording distinguishing literature inputs, consequences, and conventions. |
| Same item: “This is the categorical reduction (i)–(iv) of §4.4 in Lean” | Steps (ii) and (iii) still enter through assumed numerical centre inputs. No centre or induced-unit object is constructed. | “This formalizes the numerical consequences of steps (i)–(iv), conditional on `CentreDataEven`; absorption is derived, while the centre inputs and induced-unit summand remain supplied hypotheses.” |
| Same item: “What remains for a Lean-checked even-parity exclusion: the weak-duality lemma, … tail bound, and … certificate checks” | The list omits constructing the interface from an actual realization. | Distinguish a conditional exclusion of `CentreDataEven` from a categorical exclusion. The latter additionally requires a construction of `CentreDataEven E X` under the stated categorical hypotheses. |
| Same item’s final sentence: “the bound … is necessary for `CentreDataEven`” | Correct within the preceding rank-one, irrational scope, but incomplete as a standalone description. | “Under the rank-one and irrationality hypotheses, the bound is necessary for `CentreDataEven E X`.” Keep the explicit interface-emptiness conclusion. |

The §11.3 `GaloisExchange` row at line 1338 and the corresponding item-17 Galois sentence have no substantive overclaim. The bold conditional formulas in the `EvenBridge` row at line 1339 are also accurate. That row’s source description should identify integer centre dimensions and the shared modulus as consequences, and `multV` as the derived induced-unit decomposition. “Index-zero moments derived” is defensible as a mathematical description, although the exported theorem is the mass identity; the file does not export separate \(A_0,B_0,C_0\) theorems or construct the \(FI\) identities in report step (iv).

The external campaign text located for this review is the “Eighth round” bullet in [tqft-multiplicity-campaign-2026-09-27.md:1718]($AUTOTQFT_WORK/checkouts/tqft-mult-search-dev/docs/reports/tqft-multiplicity-campaign-2026-09-27.md:1718). No separate proposed replacement bullet was supplied.

| Campaign sentence | Correction |
|---|---|
| Lines 1728–1732: “`SquareMoment.lean` … proves … \(B_j=\kappa t_j\), \(A_j=2Nt_j\) from Galois equivariance, the completed-square moment \(P_j\) and the total mass \(W\) with the two twist-one summands removed.” | Describe the exported identities at \(uj\), with fixed coefficients, the specified removed-term values, and the separate zero-index hypotheses for mass. Attribute the arbitrary-index conditional result to `EvenBridge.moments_at`. |
| Lines 1732–1734: “`GaloisExchange.lean` … constructs the automorphism of a cyclotomic field exchanging the two roots of the dimension quadratic, with its exponent on the primitive root.” | Add “for an irrational root lying in the supplied cyclotomic field, with nonzero modulus and a specified primitive root.” Rational roots are not covered. |

The campaign statement that categorical even-parity exclusions and construction of centre data remain outside Lean, lines 1736–1737, remains accurate for the four reviewed modules.