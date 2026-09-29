| Item | Verdict | Evidence |
|---|---|---|
| 1. Support and `Categorifiable.sub` | OK | [SubringRealization.lean:31]($AUTOTQFT_WORK/multiplicity-budget/lean435/SubringRealization.lean:31), lines 35–56, 313–349 |
| 2. Based-ring isomorphism and transport | OK | [BasedRingIso.lean:21]($AUTOTQFT_WORK/multiplicity-budget/lean435/BasedRingIso.lean:21), lines 70–102 |
| 3. Remaining `CentreData` fields | OK in the intended rank-one setting; index zero needs an auxiliary convention | [SphericalBridge.lean:65]($AUTOTQFT_WORK/multiplicity-budget/lean435/SphericalBridge.lean:65), lines 65–81 |
| 3. NS Cor. 8.2(ii) applied to \(K\) | OK | [ns.txt:1426]($AUTOTQFT_WORK/multiplicity-budget/codex/review4/ns.txt:1426); `RankOneSpherical.lean:21–29` |
| 3. `kappa_eq_N` versus Corollary 4.5 | Issue of scope: conditional final equality, rather than the entire categorical corollary | `SphericalBridge.lean:228–240`; `report-draft.md:668` |
| 4(i). Violation reduction and \(2N+1\le\kappa\) | OK | [SphericalBudget.lean:36]($AUTOTQFT_WORK/multiplicity-budget/lean435/SphericalBudget.lean:36), lines 39–76 |
| 4(ii). Conditional budget and `hD` | OK; categorical existence of the data remains unformalized | `SphericalBudget.lean:88–109` |
| 5. Report descriptions | Overclaim and documentation issues | [report-draft.md:113]($AUTOTQFT_WORK/multiplicity-budget/report-draft.md:113), lines 1318, 1330–1331, 1390, 1394–1395 |

Lean filenames below refer to `lean435/`. NS citations refer to the supplied `codex/review4/ns.txt`.

For question 1, the support predicate is faithful. `Supp` uses vanishing **finite-dimensional** Hom spaces: finite-dimensionality is part of `FusionRealization` (`MultiplicityBudget.lean:218`). Consequently, `finrank = 0` really means Hom vanishing; it cannot hide an infinite-dimensional Hom space. `supp_iff_decomp` identifies this condition with zero excluded multiplicities, and `supp_iff_hom_out` verifies the opposite Hom direction (`SubringRealization.lean:35–56`).

`FusionRealization.sub` constructs the supported full subcategory with its abelian, linear, monoidal and rigid structures and the required simple decompositions (`SubringRealization.lean:313–340`). `Categorifiable.sub` has exactly the required fusion-subring hypothesis (`FusionSubring.lean:20–23`). Its `DecidablePred P` requirement is an implementation condition available classically, not a substantive mathematical restriction. It needs neither pivotality nor sphericality. Its conclusion matches §11.5 item 8.

For question 2, `IsIso` is the appropriate notion: a basis bijection preserves every ordered structure constant, the unit and duality (`BasedRingIso.lean:21–26`). It extends linearly to a unital based-ring isomorphism, including for noncommutative fusion rings. Preservation of duality is redundant once multiplication, the unit and the pairing axiom are preserved, but harmless.

`reindex_eq` identifies the separately presented target with the reindexed source, and `iff_of_isIso` transports categorifiability in both directions (`BasedRingIso.lean:70–102`). This is exactly the transport claim in `report-draft.md:1388`.

The requested field classification is:

| Field | Classification | Source and justification |
|---|---|---|
| `ν_unit` | **(b) consequence**, with **(d) auxiliary** convention at \(j=0\) | `SphericalBridge.lean:65–66`. For positive indices, the indicator is the trace of the rotation on \(\operatorname{Hom}(1,1^{\otimes j})\), hence 1. NS recalls this definition at `ns.txt:59–64`. Index zero is discussed below. |
| `ν1` | **(a) literature statement** | `SphericalBridge.lean:67–68`; NS Remark 4.6, equation (4.5), explicitly states \(\nu_1(X_i)=\delta_{i,0}\): `ns.txt:642–649`. |
| `ν2_selfdual` | **(b) consequence** | `SphericalBridge.lean:69–70`. The rotation is an involution on the one-dimensional space \(\operatorname{Hom}(1,V^{\otimes2})\), so its trace is \(\pm1\). See the indicator definition at `ns.txt:59–64` and the order-\(p\) rotation fact in §8, proof of Proposition 8.1, `ns.txt:1417–1421`. |
| `ν2_not_selfdual` | **(b) consequence** | `SphericalBridge.lean:71–72`. The same Hom space is zero for a non-self-dual simple, so the trace is zero. Same NS references. |
| `no_nontrivial_selfdual` | **(b) consequence**, under `IsRankOneExtension X` | `SphericalBridge.lean:73–75`; NS Cor. 8.2(ii), `ns.txt:1426–1442`, applied to the spherical subcategory on \(K\), whose dimension field is \(\mathbb Q\). |
| `mem_θ` | **(b) consequence**, mathematically redundant | `SphericalBridge.lean:76–77`. From `hθ` and the primitive root `hζ`, every complex \(M\)-th root is a power of \(\zeta\). NS Theorem 5.5 supplies the finite twist-order setting (`ns.txt:746–748`); the membership itself is elementary cyclotomic algebra. |
| `mem_d` | **(b) consequence** | `SphericalBridge.lean:78–79`. For \(M\) divisible by the twist order, \(\dim V=\nu_M(V)\), by NS Proposition 4.5 (`ns.txt:594–605`) or Theorem 5.5. Indicators of degree \(M\) lie in \(\mathbb Q(\zeta_M)\), as recalled at the beginning of §8 (`ns.txt:1382–1389`). |
| `mem_ν` | **(b) consequence**, with **(d)** extension at zero | `SphericalBridge.lean:80–81`. NS §8 gives membership in \(F(\zeta_m)\), where \(F\) is the dimension field (`ns.txt:1382–1389`). The preceding dimension-membership argument places \(F\) inside the chosen cyclotomic field. The Lean field asserts membership, not algebraic integrality. |

NS uses positive indicator indices. The Lean interface quantifies over all natural numbers (`SphericalBridge.lean:61–66,80–81`). This is satisfiable by setting
\[
\nu_0(S_i)=\dim(S_i).
\]
NS Proposition 4.5, equation (4.4), gives the required zero-power centre formula, and \(\dim 1=1\) gives `ν_unit 0` (`ns.txt:594–602`). Thus this is an auxiliary extension, not an additional categorical obstruction. Only indices 1 and 2 enter the exclusion.

The application of Cor. 8.2(ii) is correct. Its actual premise is that the **categorical dimension field** is \(\mathbb Q\), not merely that FP dimension is an odd integer. Here absorption supplies \(\dim c=N_{XX}^c\) on \(K\) (`RankOneSpherical.lean:21–23`), so that premise holds and \(\dim K=N=\operatorname{FPdim}K\). A nonunit self-dual simple would force \(N\) even. The report’s alternative appeal to pseudo-unitarity is also valid: ENO Propositions 8.23–8.24 give the canonical positive spherical structure (`scratch/lit/math_0203060.txt:1708–1710,1733–1735`).

This justification requires the rank-one hypothesis. `CentreData E X` itself does not contain that hypothesis; the bridge takes it separately. For arbitrary distinguished \(X\), `rankOneN X` need not be the dimension of a complementary fusion subcategory, and `no_nontrivial_selfdual` is not a universal categorical fact.

No field presupposes \(\kappa=N\). The squarefree decomposition and modulus are auxiliary choices: take \(M\) to be a common multiple of the actual twist order and \(s\). The accepted Cauchy consequence controls its prime divisors. Together with the indicator facts, these inputs imply the conclusion through the formalized argument.

The scope of `CentreData.kappa_eq_N` is precisely:
\[
E:\mathrm{SphericalRealization}(R),\quad
\mathrm{IsRankOneExtension}(X),\quad
\operatorname{Odd}N,\quad\operatorname{Odd}\kappa,\quad
D:\mathrm{CentreData}(E,X)
\;\Longrightarrow\; \kappa=N.
\]
See `SphericalBridge.lean:228–232`. The ring condition matches the report’s \(R(K,\kappa)\); it introduces no commutativity, pseudo-unitarity or divisibility assumption \(N\mid\kappa\). Either spherical dimension root is allowed.

It is nevertheless not literally the whole Corollary 4.5: existence of `D` is an additional unproved Lean premise, and this declaration does not conclude the corollary’s indicator identity \(\nu_2(X)=\kappa/N\). The general algebraic identity \(N\nu=\kappa\) is separately proved in `MultiplicityBudget.lean:1481–1489`. `CentreData.k_eq_one` also applies to arbitrary integral \(K\) when \(\kappa=Nk\), making it more general than the near-group specialization (`SphericalBridge.lean:234–240`).

For question 4(i), no extra hypothesis has entered the violation reduction. `violation_structure` supplies the absorption equations, coefficient dimensions and threshold (`MultiplicityBudget.lean:873–881`). The new proof obtains \(X\ne1\) from maximality and \(M\ge3\), constructs `IsRankOneExtension`, and identifies `rankOneN` with the complementary FP dimension (`SphericalBudget.lean:39–54`). Since every complementary FP dimension is at least 1,
\[
\operatorname{rank}K\le N,\qquad
\kappa=M\ge3N-\operatorname{rank}K+1\ge2N+1.
\]
The Lean argument implements exactly this deduction (`SphericalBudget.lean:55–76`).

For question 4(ii), both theorem statements and their docstrings accurately describe conditional results:

- `no_centreData_of_violation` produces a distinguished rank-one maximizer and, when its two parameters are odd, proves `IsEmpty (CentreData E X)` (`SphericalBudget.lean:84–96`).
- `budget_of_centreData_odd` assumes data availability and oddness for **every qualifying rank-one maximizer**, then proves MB (`SphericalBudget.lean:98–109`).

The guarded `hD` is an honest availability assumption. Mathematically, genuine spherical categories supply it through the cited facts and auxiliary choices, including the zero-index extension. It neither assumes odd twist order nor assumes \(\kappa=N\). Its universal quantification is stronger than the proof’s need for data at the particular violating maximizer, but introduces no false categorical requirement. Constructing this supplier in Lean remains unfinished. The docstrings explicitly disclose that gap (`SphericalBudget.lean:19–21`).

The report sentences requiring correction or qualification are the following.

| Report location and wording | Correction and evidence |
|---|---|
| `report-draft.md:110`: the status-row description of `cyclotomic_two_neg` lists squarefreeness, the congruence and \(s\mid M\), but omits the modulus and automorphism hypotheses. | Include `Odd M`, a primitive \(M\)-th root, and an automorphism sending that root to its square. These are explicit hypotheses at `CyclotomicTwo.lean:53–57`. |
| `report-draft.md:113`: “conditional only on … `CentreData`” and “all ring-side inputs derived from the realization”; similar wording at `1331` and `1395`. | State that the rank-one condition and oddness of \(N,\kappa\) are assumed separately. The coefficients and dimension identities are derived under that condition. Squarefree and modulus data are supplied in `CentreData`. See `SphericalBridge.lean:44–53,137–139,175–187,229–236`. |
| `report-draft.md:1318,1390`: “the literal Cauchy statement”. | Replace with “the numerical norm-divisibility consequence of BNRW’s Cauchy theorem.” That is how `SphericalBridge.lean:40–43` correctly describes it. |
| `report-draft.md:1330,1395`: `CentreData` contains twists of order dividing an **odd** \(M\). | The interface contains a nonzero \(M\), `hθ`, and `hM_cauchy`. Oddness follows after supplying odd \(N,\kappa\); see `SphericalBridge.lean:32–43,56–57` and `NearIntegralCyclotomic.lean:91–103`. |
| `report-draft.md:1390`: the general interface uses “\(\dim Z=\operatorname{FPdim}F(Z)\)” and lists pseudo-unitarity among its literature inputs. | For arbitrary spherical structures, write \(\dim Z=\dim F(Z)\), using the chosen spherical dimensions. FP dimension is appropriate for the canonical pseudo-unitary specialization. The bridge uses `E.dimS` throughout (`SphericalBridge.lean:62–64,105–121`). |
| `report-draft.md:1394`: the remaining inputs are centre simples, twists, forgetful multiplicities and the indicator formula; item 15 isolates “exactly these”. | The list is incomplete. Include indicator normalizations and second-indicator values, the restriction from NS Cor. 8.2(ii), Cauchy divisibility, cyclotomic membership, and auxiliary squarefree/modulus choices (`SphericalBridge.lean:32–81`). |
| `report-draft.md:1395`: “The Lean statement of the exclusion therefore starts from a spherical fusion category and assumes only the listed centre facts.” | Say explicitly: “For a spherical realization satisfying the rank-one and parity hypotheses, supplied `CentreData` force \(\kappa=N\). Their existence is not formalized.” The new MB result additionally exposes availability as `hD` (`SphericalBudget.lean:101–109`). |
| `report-draft.md:664`: “every input is a field … and nothing else is assumed.” | This is literal for `NearIntegralIndicatorData.kappa_eq_N`. Its `nearGroup_k_eq_one` specialization also takes the explicit relation `hk : κ = N * k` (`NearIntegralIndicator.lean:262`). The fields themselves already include parity and the numerical setup (`NearIntegralIndicator.lean:39–98`). |

“Conditional only on `CentreData`” is defensible shorthand **after** the corollary’s rank-one and parity hypotheses have been fixed. “Starts from a spherical fusion category” is also literally true: the bridge has an actual `SphericalRealization` parameter. Neither phrase establishes that Lean constructs centre data from that category. The fully qualified bold sentence in `report-draft.md:1395` accurately states the conditional equality.

The phrase “no theorem here starts from a spherical category” at `report-draft.md:1317` is accurate if “here” means `NearIntegralIndicator.lean`; it should be scoped explicitly to that module.

Two further documentation statements are stale rather than overclaims. Positivity **is** now packaged as `one_le_coeff`, contrary to `report-draft.md:1394` (`RankOneAbsorption.lean:111–132`). The file inventory and eighteen-module coverage at `report-draft.md:1241,1251–1252` also omit the new `SphericalBudget.lean`; the current Lake roots contain nineteen modules (`lakefile.toml:19`).

The principal signatures and axiom dependencies were checked in `instrMCPdev`. `SphericalBudget.lean` also passed a direct source check. The checked dependencies are only `propext`, `Classical.choice` and `Quot.sound`. No `lake build` was run and no files were modified.