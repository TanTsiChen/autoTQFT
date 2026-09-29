| Item | Verdict | Evidence |
|---|---|---|
| 1(a): `hDS` faithfully represents the needed consequence of DS Lemma 4.3 | OK | [SharpForm.lean:156]($AUTOTQFT_WORK/multiplicity-budget/lean435/SharpForm.lean:156); [2407.15955.txt:861]($AUTOTQFT_WORK/multiplicity-budget/scratch/lit/2407.15955.txt:861) |
| 1(a): `Categorifiable` and rank-one extension match the categorical setting | OK | [MultiplicityBudget.lean:207]($AUTOTQFT_WORK/multiplicity-budget/lean435/MultiplicityBudget.lean:207); [RankOneAbsorption.lean:100]($AUTOTQFT_WORK/multiplicity-budget/lean435/RankOneAbsorption.lean:100) |
| 1(b): sharp right-hand side matches T3.19 | OK, as an equivalent restricted formulation | [SharpForm.lean:159]($AUTOTQFT_WORK/multiplicity-budget/lean435/SharpForm.lean:159); [report-draft-round10.md:480]($AUTOTQFT_WORK/multiplicity-budget/report-draft-round10.md:480) |
| 1(c): `conjecture_of_sharp` needs no divisibility | OK | [SharpForm.lean:174]($AUTOTQFT_WORK/multiplicity-budget/lean435/SharpForm.lean:174) |
| 2: threshold equivalences and the unit argument | OK | [SharpForm.lean:36]($AUTOTQFT_WORK/multiplicity-budget/lean435/SharpForm.lean:36), [74]($AUTOTQFT_WORK/multiplicity-budget/lean435/SharpForm.lean:74), [105]($AUTOTQFT_WORK/multiplicity-budget/lean435/SharpForm.lean:105) |
| 3: spherical irrationality transfer | OK | [SharpForm.lean:130]($AUTOTQFT_WORK/multiplicity-budget/lean435/SharpForm.lean:130); [EvenBridge.lean:255]($AUTOTQFT_WORK/multiplicity-budget/lean435/EvenBridge.lean:255) |
| 4: both EvenBudget compositions | OK | [EvenBudget.lean:27]($AUTOTQFT_WORK/multiplicity-budget/lean435/EvenBudget.lean:27), [49]($AUTOTQFT_WORK/multiplicity-budget/lean435/EvenBudget.lean:49) |
| 4–5: “in any spherical realization” wording | issue: ambiguous realization scope | [EvenBudget.lean:46]($AUTOTQFT_WORK/multiplicity-budget/lean435/EvenBudget.lean:46); [report-draft-round10.md:1343]($AUTOTQFT_WORK/multiplicity-budget/report-draft-round10.md:1343) |
| 5: conditional T3.19 and unformalized-input status | OK | [report-draft-round10.md:113]($AUTOTQFT_WORK/multiplicity-budget/report-draft-round10.md:113), [1410]($AUTOTQFT_WORK/multiplicity-budget/report-draft-round10.md:1410); [campaign-draft-round10.md:1770]($AUTOTQFT_WORK/multiplicity-budget/campaign-draft-round10.md:1770) |

1(a). `hDS` is an honest reformulation of the required divisibility consequence, although its irrationality premise is not DS’s literal premise. For a rank-one extension,
\[
\operatorname{FPdim}\mathcal C=N+d_X^2=2N+\kappa d_X.
\]
The quadratic and identification of \(N\) are established at [SharpForm.lean:61]($AUTOTQFT_WORK/multiplicity-budget/lean435/SharpForm.lean:61) and [SphericalBudget.lean:135]($AUTOTQFT_WORK/multiplicity-budget/lean435/SphericalBudget.lean:135). When \(\kappa>0\), irrationality of the global FP dimension is equivalent to irrationality of \(d_X\). When \(\kappa=0\), the global dimension is \(2N\), while \(d_X=\sqrt N\) can be irrational; nevertheless \(N\mid0\) is automatic. Thus DS Lemma 4.3 plus this zero case supplies exactly the hypothesis used by Lean. The discrepancy does not strengthen the required categorical input.

DS defines near-integral rings through a fusion subring whose complement is one basis element ([2407.15955.txt:602]($AUTOTQFT_WORK/multiplicity-budget/scratch/lit/2407.15955.txt:602)). Lean’s absorption condition produces that fusion subring, including its unit and dual closure, at `RankOneAbsorption.lean:100`. Its absorption coefficients equal the FP dimensions at [SphericalBudget.lean:124]($AUTOTQFT_WORK/multiplicity-budget/lean435/SphericalBudget.lean:124).

`Categorifiable R` is genuinely `Nonempty (FusionRealization R)` ([MultiplicityBudget.lean:235]($AUTOTQFT_WORK/multiplicity-budget/lean435/MultiplicityBudget.lean:235)). The realization supplies a finite semisimple, rigid, complex-linear monoidal category, finite-dimensional Hom spaces, a simple unit, and simple-object labels matching the fusion coefficients. This matches categorification in DS’s sense ([2407.15955.txt:252]($AUTOTQFT_WORK/multiplicity-budget/scratch/lit/2407.15955.txt:252)); it does not silently assume sphericality or pseudo-unitarity.

1(b). The report quantifies over **all** near-integral categories; Lean’s right-hand side quantifies over those with irrational \(d_X\). These formulations have the same mathematical force. If \(d_X\) is rational, the monic integral quadratic makes it an integer \(n\). Then
\[
N=n(n-\kappa)>0,\qquad n-\kappa\ge1,
\]
so \(N\ge n>\kappa\). Those omitted cases automatically satisfy the sharp bound. DS records the integer-root implication at [2407.15955.txt:624]($AUTOTQFT_WORK/multiplicity-budget/scratch/lit/2407.15955.txt:624), and the report explicitly disposes of the remaining cases at [report-draft-round10.md:486]($AUTOTQFT_WORK/multiplicity-budget/report-draft-round10.md:486).

Consequently, `conjecture_iff_sharp` is a faithful formalization of the nontrivial reduction. It is not literally the displayed all-near-integral statement or the alternative \(\kappa/N\in\{1,2\}\) statement. `SharpForm.lean` does not separately package those equivalences.

1(c). `conjecture_of_sharp` contains no divisibility premise or divisibility step. A presumed violation supplies irrational \(d_X\) and \(\kappa\ge2N+1\); `hsharp` supplies \(\kappa\le2N\), giving the contradiction. “Unconditional half” means independent of `hDS`; it still assumes `hsharp`.

2. Both arithmetic equivalences are correct. Writing \(r=\operatorname{rank}K\), the relevant inequalities are
\[
1\le r\le N,\qquad 2N+1\le3N-r+1\le3N.
\]
Thus \(k\le2\) lies below the violation threshold, while \(k\ge3\) reaches it. Positivity of \(N\) also justifies passing between \(k\le2\) and \(Nk\le2N\).

The proof of \(r\ge1\) explicitly exhibits `R.unit` in `univ.erase X`, using `h.ne_unit.symm` ([SharpForm.lean:44]($AUTOTQFT_WORK/multiplicity-budget/lean435/SharpForm.lean:44)). There is no empty-complement or natural-subtraction error. The report’s “because \(r_{\mathcal D}\le N\)” at [report-draft-round10.md:484]($AUTOTQFT_WORK/multiplicity-budget/report-draft-round10.md:484) abbreviates the justification: the converse also uses \(r_{\mathcal D}\ge1\). Replacing it with “because \(1\le r_{\mathcal D}\le N\)” would make the explanation complete.

The changed `violation_isRankOneExtension` correctly preserves the irrationality already returned by `violation_structure`; it introduces no new irrationality assumption ([SphericalBudget.lean:42]($AUTOTQFT_WORK/multiplicity-budget/lean435/SphericalBudget.lean:42), [MultiplicityBudget.lean:873]($AUTOTQFT_WORK/multiplicity-budget/lean435/MultiplicityBudget.lean:873)).

3. The irrationality-transfer argument is complete. Assuming `E.dimS X = q` for rational \(q\), it transports the complex quadratic to a real quadratic for \(q\), then proves
\[
(d_X-q)(d_X-(\kappa-q))=0.
\]
Both alternatives contradict irrationality of \(d_X\), since both \(q\) and \(\kappa-q\) are rational. No identification of spherical dimension with the positive FP root is assumed.

The conclusion is exactly `E.dimS X ∉ Set.range (algebraMap ℚ ℂ)`, the premise of `CentreDataEven.moments_at`; there is no mismatch between real irrationality and the required complex nonrationality.

4. `even_moments_of_violation` faithfully composes the classification, irrationality transfer, positivity of \(N\), and the three supplied-interface theorems. Its conclusions quantify over `D : CentreDataEven E X`; they do not produce such a `D`.

`no_centreDataEven_of_violation` likewise faithfully applies [MomentBound.lean:105]($AUTOTQFT_WORK/multiplicity-budget/lean435/MomentBound.lean:105). Its precise conclusion is: for the supplied realization \(E\), the selected maximizer \(X\), and any natural \(k\) satisfying \(\kappa=Nk\), strict failure of the bound evaluated at `E.dimS X` implies `IsEmpty (CentreDataEven E X)`. Neither bound failure nor interface existence is proved.

5. The only wording with an overbroad literal reading is the realization-scope sentence below.

| Location | Wording | Correction |
|---|---|---|
| `EvenBudget.lean:46` and the matching clause in `report-draft-round10.md:1343` | A violator whose maximizer fails the first-moment bound “admits no `CentreDataEven` in any spherical realization.” | “For a supplied spherical realization \(E\), if \(\kappa=Nk\) and the selected maximizer fails the first-moment bound evaluated at `E.dimS X`, then `CentreDataEven E X` is empty.” |

“In any realization” is valid if understood as “in every realization **in which the bound fails**.” It does not justify transferring failure from one realization to another. The expression depends on the spherical root: its two possible values involve
\[
\left|\sqrt{\kappa^2+4N}+k\right|
\quad\text{and}\quad
\left|-\sqrt{\kappa^2+4N}+k\right|.
\]
The abbreviated emptiness descriptions in item 18 and the campaign bullet should carry this same realization-specific interpretation.

No further overclaim was found in the specified passages. In particular:

- “Theorem 3.19 as a conditional Lean theorem” is defensible as the equivalent irrational-\(d_X\) reduction explained above. More exact wording would be “the irrational-\(d_X\) formulation of Theorem 3.19, conditional on `hDS`.”
- The descriptions of `hDS` accurately identify an assumed divisibility statement. Item 18 explicitly says Lemma 4.3 itself is not formalized.
- The selected EvenBudget descriptions concern supplied interfaces and their emptiness. They do not establish a categorical exclusion or construct centre data.

Read-only checks of all three source files passed in `instrMCPdev`. The targeted axiom checks reported only `propext`, `Classical.choice`, and `Quot.sound`. These checks do not discharge `hDS` or establish interface existence. No files were modified.