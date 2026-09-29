# The multiplicity budget conjecture for fusion categories

*Draft, 2026-09-28, revised the same day after two referee passes and updated with campaign sessions 33–35 and the completed Lean proof. autoTQFT multiplicity campaign. The conjecture itself is open. This document separates proved ring-level results, results that depend on cited published theorems, computer evidence, and heuristics. "Proved" without qualification means a complete written proof in this report; whether it is also machine-checked in Lean is stated separately (§1.6, §11). The "Status of each claim" table is §1.6.*

---

## 1. Statement

### 1.1 Fusion rings

A **fusion ring** $R$ of rank $r$ has a $\mathbb Z$-basis $\{x_0=1,x_1,\dots,x_{r-1}\}$ with structure constants $x_ax_b=\sum_c N_{ab}^c x_c$, $N_{ab}^c\in\mathbb Z_{\ge0}$, satisfying the following.

- **Associativity.** $\sum_e N_{ab}^eN_{ec}^d=\sum_e N_{bc}^eN_{ae}^d$.
- **Unit.** $N_{0a}^b=N_{a0}^b=\delta_{ab}$.
- **Duality.** An involution $a\mapsto a^*$ on indices with $0^*=0$ and $N_{ab}^0=\delta_{b,a^*}$.
- **Frobenius reciprocity.** (F1) $N_{ab}^c=N_{a^*c}^b$ and (F2) $N_{ab}^c=N_{cb^*}^a$.

Commutativity is not assumed. From these, $N_{ab}^c=N_{b^*a^*}^{c^*}$ (Lemma 3.1).

The **Frobenius–Perron (FP) dimension** $d:R\to\mathbb R$ is the unique ring homomorphism that is positive on the basis. Existence is Perron–Frobenius (EGNO Prop. 3.3.6); uniqueness is proved in Lemma 3.1. Write $d_a=d(x_a)$; then $d_a=d_{a^*}\ge1$. A basis element is **invertible** (group-like) if $x_ax_{a^*}=1$, equivalently $d_a=1$. This is not the ring-theoretic notion: in the Fibonacci ring $\tau^{-1}=\tau-1$.

### 1.2 Invariants

$$r=\operatorname{rank}R,\qquad D:=\mathrm{FPdim}(R)=\sum_i d_i^2\ \ (\text{the global FP dimension, not its square root}),\qquad M:=\max_{a,b,c}N_{ab}^c .$$

Since $N_{00}^0=1$ we have $M\ge1$. Two derived quantities are used throughout:

- the **non-abelian excess** $E:=D-r=\sum_i(d_i^2-1)$, where $a$ and $a^*$ are counted separately;
- the **slack** $\sigma(R):=D-r+2-M^2-M$.

### 1.3 The conjecture

> **Multiplicity budget conjecture (MB).** For every fusion category $\mathcal C$ over $\mathbb C$, with Grothendieck ring $R=K_0(\mathcal C)$,
> $$M^2+M\;\le\;D-r+2,$$
> equivalently
> $$\sum_i\bigl(d_i^2-1\bigr)\;\ge\;(M-1)(M+2),$$
> equivalently $\sigma(R)\ge0$.

The two forms are equivalent because $M^2+M-2=(M-1)(M+2)$. An integer-valued restatement is $M\le\bigl\lfloor(\sqrt{4(D-r)+9}-1)/2\bigr\rfloor$.

### 1.4 Scope

1. **Ring level versus categorified.** MB is **false for fusion rings**: the rank-2 ring $X^2=1+3X$ has $\sigma=(3\sqrt{13}-11)/2<0$. MB is therefore a statement about categorifiability. It says that certain fusion rings admit no fusion category. Theorem 3.9 below identifies exactly which rings MB forbids.
2. **FP dimensions, not categorical dimensions.** $D$ is always $\mathrm{FPdim}(\mathcal C)=\sum_i\mathrm{FPdim}(X_i)^2$. It is **not** the categorical (Müger) global dimension $\dim\mathcal C=\sum_i|X_i|^2$. The Lean name `globalDim` (§11.2) also means $\mathrm{FPdim}$. Replacing $D$ by the categorical global dimension gives a false statement. For Yang–Lee (a Galois conjugate of Fibonacci), $\dim-r+2-M^2-M=(1-\sqrt5)/2<0$. For the Galois conjugate of $\mathbb Z_3{+}6$ (global dimension $24-12\sqrt3$) the value is $-20-12\sqrt3$. In the pseudo-unitary case the two notions coincide.
3. **Morita non-invariance.** $D$ is a Morita invariant, but $r$ and $M$ are not. For example $\mathrm{Vec}_G$ has $\sigma=0$, while $\mathrm{Rep}(G)$ has $\sigma>0$ for non-abelian $G$.
4. **Ground field.** MB is claimed only for fusion categories over $\mathbb C$ (equivalently, over an algebraically closed field of characteristic $0$). We make no claim in positive characteristic and did not examine it. Gannon–Schopieray–Yadav (arXiv:2609.25185, §1.4 and App. B) construct Haagerup–Izumi and near-group categories over algebraically closed fields of arbitrary characteristic. Their Remark 6.4 notes that the multiplicity "need not be invertible in $k$".

### 1.5 Summary of the main results

- **The reduction (headline).** A ring-level violator is a *near-integral* fusion ring in the sense of Dong–Schopieray (arXiv:2407.15955, §3.1): an integral fusion ring $K$ extended by one self-dual $X$. Combining Theorem 3.9 with Dong–Schopieray Lemma 4.3 gives the following. MB is equivalent to the statement that every near-integral fusion category $\mathcal C(\mathcal D,\kappa)$ with irrational $\mathrm{FPdim}\,\mathcal C$ has $\kappa\in\{N,2N\}$, where $N=\mathrm{FPdim}\,\mathcal D$. The sharp form of the conjecture is therefore $\kappa\le2\,\mathrm{FPdim}(\mathcal D)$ (T3.19). This equivalence depends on Theorem 3.9, which is proved on paper and Lean-checked (`violation_structure`, §11.1), and on the cited Lemma 4.3.
- **Classification of ring-level violators (Theorem 3.9; proved on paper and Lean-checked).** A fusion ring violates MB iff it is isomorphic to $R(K,M)$. Here $R(K,M)$ is the rank-one extension of an integral fusion ring $K$ by one self-dual $X$ with $Xc=cX=d_cX$ and $X^2=\sum_{c\in K}d_c\,c+MX$, and $M\ge3\,\mathrm{FPdim}(K)-\operatorname{rank}(K)+1$. MB is therefore equivalent to: *no fusion category categorifies such an $R(K,M)$.* A violator has exactly one simple object of non-integral dimension.
- **Unconditional consequences.** MB holds for every fusion ring with $M\le2$. It holds for every ring whose maximum is attained at a triple that is not a self-dual $(X,X,X)$, and for every self-dual maximizer $X$ with $d_X\in\mathbb Z$. It holds for every integral and weakly integral fusion category. The following consequences go through T3.9: MB holds for every ring with $\mathrm{FPdim}(R)\in\mathbb Q$; for every tensor product of two fusion rings of rank $\ge2$ (so every Deligne product $\mathcal C\boxtimes\mathcal C'$ of two non-trivial categories); and for every fusion category with a non-trivial faithful grading (C3.10). The slack is $0$ exactly for pointed rings (P3.15).
- **Odd-order near-groups (§4.4).** For $|G|$ odd and $k\ge3$ odd, no pseudo-unitary (indeed spherical) fusion category has the ring $R(G,k|G|)$ (Theorem 4.4, a short Frobenius–Schur/Galois argument; not refereed). Only even $k$ and even $|G|$ remain for near-groups. The same argument excludes every spherical categorification of an MB violator $R(K,M)$ with $\mathrm{FPdim}\,K$ and $M$ both odd (Corollary 4.5).
- **Companion conjecture BG (§5, open).** BG conjectures that in a braided fusion category every self-dual $X\ne\mathbf 1$ with $N_{XX}^X=m\ge2$ has $d_X\ge m+1$. It holds for weakly integral categories and for equal-dimension braided categories, with equality on every braided near-group with $m\ge2$. For pseudo-unitary braided categories it holds whenever $m$ is even (Proposition 5.3, a braid-trace bound; checked in-house, not refereed). The ring-level implication "gap $\Rightarrow$ MB" (T5.1) is proved on paper and in Lean without `sorry`, so BG implies MB for braided categories (C5.2, on paper).
- **Near-groups (proved at ring level).** $R(G,m)$ satisfies MB iff $m\le2|G|$, for every finite group $G$ and every $m\ge0$.
- **Conditional on T3.9 and cited published theorems** (hypotheses of each cited theorem in §3.8 and §4.2). MB holds for all braided fusion categories, for all fusion categories with $M\le11$ or $M\in\{13,14\}$, and for all fusion categories of rank $\le4$ except possibly categorifications of $R(\mathrm{Rep}\,S_3,6j)$ with $j\ge3$. For $M\le15$, MB is equivalent to the non-categorifiability of $R(\mathbb Z_4,12)$ and $R(\mathbb Z_5,15)$; both are excluded for spherical categories (Theorem 4.4 and the square-moment certificates, §4.4, 2026-09-29), so MB holds for all spherical fusion categories with $M\le15$, subject to a human referee of §4.4's categorical reduction.
- **Evidence, and its limits.** Four independent hunts, plus the parallel session tqft-mult-30, found no categorified violation. They covered near-group/quadratic families, quantum-group categories and their module categories, the AnyonWiki and Vercleyen–Slingerland ring databases, and exhaustive small-rank enumeration. By the ring-level theorems, almost every checked known construction passes *automatically* (§6.0). The substantive evidence is narrower: the violating families at small $|G|$ are excluded by published classifications, and no construction with $\kappa\ge3N$ is known. The tightest known non-pointed categorified case is $\mathbb Z_3{+}6$, with $\sigma=12\sqrt3-20\approx0.785$.

### 1.6 Status of each claim

| Claim | Status | Where |
|---|---|---|
| MB for all fusion categories over $\mathbb C$ | **conjectured (open)** | §1.3 |
| MB as a statement about all fusion rings | **refuted** ($X^2=1+3X$) | §1.4 |
| Basic lemmas; multiplicity forces dimension ($X\neq1$ in the self-dual part) | proved; Lean-checked | L3.1, L3.2 |
| MB for rings with $M\le2$; for rings where some maximizing triple is not a self-dual $(X,X,X)$ | proved; Lean-checked | T3.3, T3.4 |
| MB when the self-dual maximizer has $d_X\in\mathbb Z$ (in particular for integral rings) | proved; Lean-checked (`excess_ge_of_integral_selfdual`, `budget_of_integral`) | T3.6 |
| MB for weakly integral rings | proved on paper via P3.5 (independent of T3.9); Lean-checked through `violation_structure` (`budget_of_weaklyIntegral`) | P3.5, T3.6 |
| MB for rings with $D\in\mathbb Q$; for tensor products of rings of rank $\ge2$; for non-trivially graded categories | proved on paper via T3.9; the $D\in\mathbb Q$ case is Lean-checked (`budget_of_globalDim_rational`); the other two are not formalized | C3.10 |
| Exact slack identity in the self-dual case | proved; Lean-checked | T3.7 |
| $R(K,M)$ is a fusion ring; threshold $N_{XX}^X\le3\kappa-r_K$ | proved; Lean-checked for the threshold (`rankOneExtension_budget_iff`) | L3.8 |
| Classification of all ring-level violators | proved on paper (referee-checked); Lean-checked (`violation_structure`: the forward coefficientwise classification; `rankOneExtension_budget_iff`: the converse threshold); float pre-screen of 24,465 enumerated rings finds no exception (§3.4) | T3.9 |
| $\sigma=0$ iff the ring is pointed (every fusion ring) | proved on paper (uses the structure argument of T3.9); not formalized | P3.15(b) |
| Integral rank-3 rings are $\mathbb Z[\mathbb Z_3]$, $K(\mathrm{Rep}\,S_3)$; complete violator list at rank $\le4$ | proved | L3.11, C3.12 |
| Every violator with $M\le15$ is a near-group $R(G,M)$ with $M\ge2\lvert G\rvert +1$ | proved | P3.13 |
| Near-group threshold $m\le2\lvert G\rvert $ (ring level) | proved | T4.1 |
| No pseudo-unitary (indeed spherical) categorification of $R(G,kn)$ for $\lvert G\rvert=n$ odd and $k\ge3$ odd | proved on paper (session 39; checked line by line in-house; not refereed) | T4.4 |
| No spherical categorification of a rank-one extension $R(K,\kappa)$ with $N=\mathrm{FPdim}\,K$ and $\kappa$ both odd and $\kappa\ne N$; in particular, no spherical categorification of an MB violator with $N$ and $M$ odd | proved on paper (main workflow; uses NS Cor. 8.2(ii); algebraic core Lean-checked; not refereed) | C4.5 |
| No spherical categorification of $R(C_4,12)$, $R(C_4,16)$, $R(C_5,20)$, $R(C_6,18)$, $R(C_7,28)$, $R(\mathrm{Rep}\,S_3,18)$, $R(C_2\times C_2,12)$ | proved by the square-moment obstruction: exact rational dual certificates checked on all orbits of order $\le12{,}000$ in the main workflow and a tail bound with explicit cutoff $N_0\le4872$ (gpt-6-astra referee, 2026-09-29; constants re-derived in-house); categorical reduction checked in-house and by the referee, not yet by a human specialist; not formalized in Lean | §4.4 |
| Braided dimension gap BG: $d_X\ge N_{XX}^X+1$ for self-dual $X\ne\mathbf 1$ with $N_{XX}^X\ge2$ in braided categories | **conjectured (open)** | §5.1 |
| BG for fusion categories without braiding | **refuted** ($\mathbb Z_3{+}6$) | §5.1 |
| BG for weakly integral categories; for equal-dimension braided categories; equality on every braided near-group with $m\ge2$ | proved from cited theorems (Gelaki–Nikshych Thm 3.10; Schopieray 2208.07319 L2.6 and 2212.14009 Thm 1; Thornton Prop. 1.4, Thm 1.5) | §5.2 |
| BG for pseudo-unitary braided categories when $m$ is even, or more generally when the self-channel braid signature has $\lvert s\rvert\ne1$ | proved on paper (session 34; proof checked in-house, not refereed) | P5.3 |
| Galois form of P5.3: the parity bound holds for $X$ whenever some Galois conjugate of its categorical dimension has modulus $d_X$ | proved on paper (session 36; checked in-house, not refereed) | §5.2 |
| BG for generated rank $\le6$ and $m\le5$ | 27 candidate rings, all excluded as braided using cited theorems; proposer-level calculation | §5.3 |
| No BG failure: 136 self-channels (session 31) and an independent referee scan of quantum-group categories, their condensations and the Haagerup–Izumi centres | checked on examples | §5.3 |
| Gap condition $\Rightarrow$ MB (ring level) | proved (paper and Lean, `sorry`-free) | T5.1 |
| BG $\Rightarrow$ MB for braided categories | proved on paper (T5.1 applied to $K_0(\mathcal C)$); its Lean form `budget_braided_of_gapConjecture` is stated over `BraidedCategorifiable` (existence of a braided `FusionRealization`, §11.1) | C5.2 |
| Operator's polynomial form of the near-group threshold | proved for integer $k\ge1$; **refuted at $k=0$** | §4.1 |
| Non-pointed sharpening "$\sigma>3/4$" is equivalent to MB on subring-closed classes | proved | T3.16 |
| In a categorification of $R(K,M)$, $K$ spans $\mathrm{Rep}(H)$ | proved modulo cited standard theorems | P3.18 |
| MB $\iff$ $\kappa\le2\,\mathrm{FPdim}(\mathcal D)$ for near-integral categories | proved, conditional on Dong–Schopieray Lemma 4.3 (T3.9 is Lean-checked) | T3.19 |
| MB for braided fusion categories | proved, conditional on Dong–Schopieray Lemma 4.1, Prop 3.3, Prop 4.10 (T3.9 is Lean-checked) | T3.20(a) |
| MB for $M\le11$ and $M\in\{13,14\}$ | proved, conditional on Ostrik, Larson, Nikshych–Ostrik and Galois bridges | T3.20(b) |
| MB for rank $\le4$ | **not established**: open for $R(\mathrm{Rep}\,S_3,6j)$, $j\ge3$ | T3.20(d) |
| No categorified violation in the four hunts and in tqft-mult-30 | checked on examples; most checked cases pass automatically by the ring-level theorems | §6.0, §6 |
| Session-28 audit: "no counterexample on 24 rows" | true, but every row passes by a ring-level theorem; at most 19 distinct rings; only 3 rows are actual $N$ of PROVED presentations | §6.1 |
| $\mathbb Z_3{+}6$ is the tightest known categorified non-pointed ring | checked on examples (literature-scoped) | §6.3 |
| Near-group corollaries (finiteness per $G$, Schopieray comparison, Izumi 12.17) | implications proved, **conditional on MB** | §4.2 |
| Status of every $(G,k\ge3)$ with $\lvert G\rvert \le8$ | literature-scoped table | §4.3 |
| "Irrational $d$ $\Rightarrow m\in\{\lvert G\rvert ,2\lvert G\rvert \}$" without $m\ge1$ | **refuted** (Tambara–Yamagami) | §4.2 |
| "MB predicts $C_7$ levels $\{0,6,7\}$" | **refuted as stated**; corrected to $\subseteq\{0,6,7,14\}$ (the level $14$ is not excluded by Schopieray's printed Prop. 4.5; see §4.2) | §4.2 |
| Slack formula for $R(K,M)$ when $N_{XX}^X$ is not the global maximum | **refuted** (counterexample) | L3.8 |
| Lemma G ("iff") for real $t$ | **refuted**; true for integer $t\ge1$ | §4.1 |
| Sharpenings "$\sigma\ge1$", "$d_X\ge M+\tfrac12$", "$m\le\lvert G\rvert $", "$N_{XX}^X\le2\#\text{invertibles}$" | **refuted** ($\mathbb Z_3{+}6$; $PSU(3)_7$) | §10.3 |
| Sharper conjectures RE and S2 | conjectured (open) | §10.3 |
| Physical "budget" interpretation | heuristic | §9 |
| Lean: all ring-level declarations, including `violation_structure` | proved (Lean 4 + Mathlib, compiled, no `sorry`); `#print axioms` output recorded | §11.1 |
| Lean: existence of the FP dimension for every fusion ring | proved (`FusionRingData.exists_fpDim`, via vendored Perron–Frobenius) | §11.5 |
| Lean: the number-theoretic step of Theorem 4.4 ($\sigma_2$ negates $\sqrt s$ for squarefree $s\equiv5\pmod 8$ with $s\mid M$, $M$ odd, given a primitive $M$-th root $\zeta$ and an automorphism with $\sigma(\zeta)=\zeta^2$) | proved (`cyclotomic_two_neg`) | §11.3 |
| Lean: `Categorifiable` has a witness ($\mathrm{Vec}_{\mathbb C}$ realizes the rank-one ring) and is relabelling-invariant | proved (`trivialRing_categorifiable`, `Categorifiable.reindex`) | §11.1 |
| Lean: pivotal and spherical structures on rigid categories, traces and dimensions, $\dim$ multiplicative under the spherical axiom; the dimension character of a spherical realization ($\dim_{\mathbf 1}=1$, $\dim_i\dim_j=\sum_kN_{ij}^k\dim_k$, $\dim_{i^*}=\dim_i$); dimensions of simples nonzero; absorption for rank-one extensions ($\dim c=d_c$, $d^2=N+\kappa d$); fusion subrings and closure of `Categorifiable` under them | proved (`Pivotal.lean`, `SphericalRealization.lean`, `DimNeZero.lean`, `RankOneAbsorption.lean`, `RankOneSpherical.lean`, `FusionSubring.lean`, `SubringRealization.lean`) | §11.5 |
| Lean: **Theorem 3.19 in its irrational-$d_X$ formulation**, conditional on Dong–Schopieray Lemma 4.3 as the named hypothesis `hDS`: `Conjecture` iff $\kappa\le2N$ for every categorifiable rank-one extension with irrational $d_X$ (the rational-$d_X$ rings satisfy the bound automatically, $N=n(n-\kappa)>\kappa$); the sharp form at ring level (with $N\mid\kappa$, budget iff $\kappa\le2N$); irrationality transfer to the spherical dimension | proved (`conjecture_iff_sharp`, `conjecture_of_sharp`, `rankOne_budget_iff_kappa_le`, `dimS_not_rational`, §11.5 item 18) | §11.5 |
| Lean: **the even-parity square-moment problem**: for a spherical realization of a rank-one extension with irrational $\dim X$ (and $N>0$, explicit in Lean), a supplied `CentreDataEven` (centre data plus $\kappa=Nk$, $\nu_0=\dim$, the induced unit, NS for the integral part) gives weights $(b_Z-ka_Z/2)^2$ on the centre labels other than $\mathbf 1$ and the induced-unit summand $V$ (the remaining labels) with mass $W=2N+(N^2-1)k^2/2$ and moments $P_m$; the exchanging automorphism constructed, the equivariance and the mass derived | proved (`CentreDataEven.moments_at`, `CentreDataEven.mass`, §11.5 item 17); the first-moment triangle certificate is in Lean (`MomentBound.lean`); the Galois-averaged per-ring certificates, the tail bound and the construction of the interface from a realization are not | §11.5 |
| Lean: **MB for spherical realizations with odd parameters**, conditional on `CentreData`: a spherical realization of a violator with odd $N,\kappa$ admits no centre data; Theorem 3.9 repackaged as `IsRankOneExtension` with $2N+1\le\kappa$ | proved (`SphericalBudget.lean`: `violation_isRankOneExtension`, `no_centreData_of_violation`, `budget_of_centreData_odd`, §11.5 item 16) | §11.5 |
| Lean: Corollary 4.5 and Theorem 4.4 **for a spherical fusion realization**, for a rank-one extension with odd $N,\kappa$ (assumed), conditional on the explicit Drinfeld-centre interface `CentreData` (twists of finite order, the Ng–Schauenburg formula, indicator values, NS Cor. 8.2(ii), Cauchy divisibility, cyclotomic membership, the squarefree decomposition and modulus), whose existence is not formalized; the ring-side coefficients and $d^2=N+\kappa d$ derived from the realization | proved (`CentreData.kappa_eq_N`, `CentreData.k_eq_one`, §11.5 item 15) | §11.5 |
| Lean: Corollary 4.5 and Theorem 4.4 assembled from the named categorical inputs (Ng–Schauenburg formula, odd twist order, NS Cor. 8.2(ii), $\nu_2(\rho)=\pm1$, $s\mid M$) | proved (`NearIntegralIndicatorData.kappa_eq_N`, `nearGroup_k_eq_one`); the inputs themselves are not formalized | §11.5 |
| Lean: `Conjecture` and its consequences | implications about `Categorifiable R := Nonempty (FusionRealization R)`, the existence of a fusion category over $\mathbb C$ on Mathlib's categorical API whose labelled simples match $R$ (since 2026-09-29; an opaque predicate before); the consequences are still ring-level lemmas repackaged under this hypothesis | §11.1–11.2 |

---

## 2. Origin

The inequality came out of the autoTQFT multiplicity campaign. Campaign session **tqft-mult-28** (run root `tqft-mult-28-20260928-162533`) was a *card-drawing* session: deck D, "islands and laws". In it a `gpt-6-astra` agent is asked to propose new ways to find or construct TQFTs, together with candidate laws. The quadratic multiplicity budget was the only candidate law still standing at the end of that session. The session's own conclusion ranked it "as the sole provisional survivor, not a proved or literature-new law".

The session-28 final audit is `method-experiments/budget-campaign-audit`. It evaluated **24 audit rows** in exact arithmetic. The rows carry different authority, and the audit labels each group:

- **13 first-pass rows**, labelled "untrusted generated ring report, not upgraded by being read", each with scope "exact ring/dimension audit; category premise separate". They are: $C_1{+}1$ (Fibonacci), $C_2{+}2$, $C_3{+}3$, $C_4{+}4$, $V_4{+}4$, $\mathrm{TY}(C_2)$, $\mathrm{TY}(C_3)$, $\mathrm{TY}(C_4)$, the Ising ring, $\mathrm{Rep}(H_{27})$ (the Heisenberg group of order 27), the affine near-groups $\mathbb Z_2{+}1$ and $\mathbb Z_3{+}2$, and the toric-code/double-semion ring.
- **11 new rows.**
  - Five regenerated exact twisted Drinfeld-double rings, scoped "regenerated exact DPR ring; not a fresh NFR proof". They are $D^{\omega}(S_3)$ for the two cocycle classes inflated from $S_3\to C_2$, and $D^\omega(A_4)$ for the three classes inflated from $A_4\to C_3$.
  - Three fixed-point-resolved local categories of $SU(2)_4$, $SU(2)_8$ and $SU(2)_{16}$, scoped "exact regenerated modular/fusion data; not a fresh NFR proof". $SU(2)_{16}$ exhibits multiplicity 2 on the free orbit $\{6,10\}$.
  - Only **three** rows are "actual N of a selected complete proved presentation of this run": a pointed graft and two Galois-conjugate $\mathbb Z_3{+}3$ presentations. The two $\mathbb Z_3{+}3$ presentations share one fusion ring. The companion experiment `budget-near-group-controls` gave both PROVED verification receipts and found them DISTINCT as fusion categories.

A separate $\mathbb Z_3{+}6$ check was also run. No row violated the inequality (§6.1). The audit also recorded the near-group reformulation $m\le2|G|$ and marked the literature checks as pending. This report carries them out in §8.

The audit states its own coverage limits. Its report says: "This is not an audit of every verified seed in sessions 01..27." Its conclusion says: "this is not the requested all-campaign verified-seed audit; unavailable permutation-gauging and other descendants remain gaps." Section 6.1 shows that every row passes by a ring-level theorem, so the rows do not test MB beyond those theorems.

**This is a conjecture.** Nothing below proves MB for all fusion categories. The parallel session **tqft-mult-30** (run root `tqft-mult-30-20260928-170255`) has since reported. Its experiments `budget-final-audit`, `budget-group-rings`, `budget-quantum-rings`, `budget-near-obstructions`, `budget-centre-reductions` and `budget-root-moments` are summarized in §6.4 and §7. Their own labels are "untrusted research report" and "overlaps are not distinct categories". Their results are used here only as corroborating computation.

---

## 3. Unconditional results (with full proofs)

Throughout, $R$ is a fusion ring as in §1.1 and $E=D-r$. Every result in this section is **ring-level** unless it is marked as categorical. The operator's facts (1)–(5) are re-derived and corrected along the way:

- (1) is Lemma 3.2.
- (2) is Theorems 3.3–3.4, with two corrections. The hypothesis is that *some* maximizing triple has two distinct entries or is $(X,X,X)$ with $X\ne X^*$. The self-dual case needs $X\neq1$, which is automatic when $M\ge2$ (Lean hypothesis `hXu`). The operator's "all other maxima of that shape" is too weak: in a violator the maximizing triple is *unique* (T3.4). A second self-dual $Y\ne X$ with $N_{YY}^Y=M$ would trigger the pair bound. A violator also needs $d_X\notin\mathbb Z$.
- (3) is Theorem 3.6. Its proof needs only $d_X\in\mathbb Z$ for the self-dual maximizer, not integrality of the whole ring (Lean `excess_ge_of_integral_selfdual`).
- (4) is Theorem 4.1. The polynomial form holds only for integer $k\ge1$, while "budget $\iff m\le2|G|$" holds for every $m\ge0$.
- (5) is the rank-2 case of Theorem 3.9.

### 3.1 Basic lemmas

**Lemma 3.1.**
(i) $N_{b^*a^*}^{c^*}=N_{ab}^c$, so $x\mapsto x^*$ is an anti-automorphism.
(ii) A ring homomorphism $R\to\mathbb R$ that is positive on the basis is unique, and $d_{a^*}=d_a$.
(iii) $d_a\ge1$, with $d_a=1$ iff $x_ax_{a^*}=1$. If $x_a$ is not invertible, then $d_a^2\ge2$.
(iv) If $x_g$ is invertible, then $x_gx_{g^*}=x_{g^*}x_g=1$, and $x_ax_g$ and $x_gx_a$ are basis elements of dimension $d_a$.
(v) $N_{ab}^c\,d_c\le d_ad_b$.

*Proof.*
(i) Apply F1, then F2, then F1:
$$N_{b^*a^*}^{c^*}=N_{bc^*}^{a^*}=N_{a^*c}^{b}=N_{ab}^c.$$

(ii) Let $Z=\sum_ix_i$ and $(L_Z)_{kj}=\sum_iN_{ij}^k$. By F2, $(L_Z)_{kj}$ is the sum of the coefficients of $x_kx_{j^*}$. This sum is $\ge1$: $x_kx_{j^*}x_j$ contains $x_k$, and since all coefficients are nonnegative nothing cancels. So $L_Z$ is entrywise positive. A positive character $\chi$ gives a positive eigenvector $(\chi(x_k))_k$ of $L_Z^T$. By Perron's theorem such vectors form a single ray, and $\chi(1)=1$ fixes the scale. Finally, $a\mapsto d_{a^*}$ is again a positive character by (i), so it equals $d$.

(iii) We have $d_a^2=d_ad_{a^*}=\sum_cN_{aa^*}^cd_c=1+\sum_{c\ne0}N_{aa^*}^cd_c$. This is $\ge1$, with equality iff $x_ax_{a^*}=1$. Otherwise some $c\neq0$ occurs, and $d_a^2\ge1+d_c\ge2$.

(iv) $x_{g^*}x_g$ contains $1$ exactly once and has dimension $d_g^2=1$, so $x_{g^*}x_g=1$. Applying the same argument to $g^*$ (note $d_{g^*}=1$) gives $x_gx_{g^*}=1$. Now let $y=x_ax_g=\sum c_ix_i$. The coefficient of $1$ in $yy^*=x_ax_gx_{g^*}x_{a^*}=x_ax_{a^*}$ is both $\sum c_i^2$ and $1$. So $y$ is a single basis element.

(v) $d_ad_b=\sum_eN_{ab}^ed_e\ge N_{ab}^cd_c$. ∎

**Lemma 3.2 (multiplicity forces dimension).** If $N_{ab}^c=m\ge1$, then $d_a,d_b,d_c\ge m$. Consequently every element of a maximizing triple has dimension $\ge M$, and for $M\ge2$ none of them is $x_0$.

*Self-dual refinement.* Suppose $X=X^*$, $X\neq x_0$ (automatic when $m\ge2$), and $N_{XX}^X=m\ge1$. Write $X^2=1+mX+S$ with $S\ge0$ supported off $\{1,X\}$, and set $s=d(S)$. Then
$$d_X=\frac{m+\sqrt{m^2+4+4s}}{2}>m,\qquad d_X-m=\frac{1+s}{d_X}.$$

*Proof.*
- By L3.1(v), $d_ad_b\ge md_c$.
- F1 gives $N_{a^*c}^b=m$, so $d_ad_c\ge md_b$.
- F2 gives $N_{cb^*}^a=m$, so $d_cd_b\ge md_a$.

Multiplying these inequalities in pairs gives the three bounds. In the self-dual case, $N_{XX}^0=1$ and $X\neq x_0$ keep the $1$ and $X$ terms distinct. Applying $d$ to $X^2=1+mX+S$ gives $d^2=1+md+s$.

The hypothesis $X\ne x_0$ is necessary. For $X=x_0$ we have $m=1$ and $x_0^2=x_0$, which cannot be written as $1+X+S$ with $S\ge0$. ∎

### 3.2 The easy cases

**Theorem 3.3 (A).** Every fusion ring with $M\le2$ satisfies MB.

*Proof.* Each term $d_a^2-1$ of $E$ is $\ge0$.

- If $M=1$, the right-hand side is $0$.
- If $M=2$ and a maximizing triple contains two distinct basis elements, or is $(X,X,X)$ with $X\neq X^*$ (use $X$ and $X^*$), then two distinct terms are each $\ge3$, so $E\ge6>4$.
- Otherwise $X=X^*$ and $d^2\ge1+2d$, so $d\ge1+\sqrt2$ and $E\ge d^2-1\ge2+2\sqrt2>4$. ∎

**Theorem 3.4 (B).** Suppose some maximizing triple involves two distinct basis elements, or equals $(X,X,X)$ with $X\neq X^*$. Then
$$E\ge2(M^2-1)=(M-1)(M+2)+M(M-1).$$
Hence a violation requires $M\ge3$, and every maximizing triple must be $(X,X,X)$ for one self-dual $X$. In particular the maximizer is unique.

*Proof.* Take distinct $u\neq v$ in the triple, or $u=X$ and $v=X^*$. By L3.2 both have $d\ge M$, so $E\ge2(M^2-1)$. If two different self-dual elements $X\neq Y$ both attained $M$, then $X,Y$ would be such a pair, so the maximizer is unique. ∎

**Proposition 3.5 (W: weakly integral self-multiplicity).** Suppose all $d_i^2\in\mathbb Z$. If $N_{XX}^X\ge1$ for some basis element $X$ (self-dual or not), then $d_X\in\mathbb Z$.

*Proof.* Let $F=\mathbb Q(\sqrt{d_0^2},\dots,\sqrt{d_{r-1}^2})$. It is Galois over $\mathbb Q$. Suppose $q=d_X^2$ is not a square. Then some $\sigma\in\mathrm{Gal}(F/\mathbb Q)$ has $\sigma(d_X)=-d_X$. The map $\chi=\sigma\circ d$ is a ring homomorphism with $|\chi(x_i)|=d_i$.

Write $X^2=\varepsilon\cdot1+mX+S'$, where $\varepsilon=N_{XX}^0$ and $S'$ is supported off $\{1,X\}$ (for $X\neq x_0$). Applying $d$ and $\chi$ to this equation:
- $\chi(S')=d^2-\varepsilon+md$;
- $|\chi(S')|\le d(S')=d^2-\varepsilon-md$.

Together these give $2md\le0$, a contradiction. ∎

**Theorem 3.6 (C/D: integral and weakly integral rings).** If all $d_i^2\in\mathbb Z$, and in particular if all $d_i\in\mathbb Z$, then MB holds. Corollary 3.10(1) below generalises this to $D\in\mathbb Q$.

*Proof.* By Theorems A and B we may assume $M\ge3$ with the maximum at a self-dual $(X,X,X)$. By P3.5, $d_X\in\mathbb Z$. By L3.2, $d_X>M$, so $d_X\ge M+1$. Then
$$E\ge d_X^2-1\ge M^2+2M=(M-1)(M+2)+(M+2).\ ∎$$

*Remark (only $d_X$ needs to be integral).* After P3.5 has produced $d_X\in\mathbb Z$, the proof uses nothing else about the other dimensions. So MB holds whenever the self-dual maximizer $X\neq1$ has $d_X\in\mathbb Z$, whatever the other dimensions are. This is exactly the Lean lemma `excess_ge_of_integral_selfdual`, and it is the correct form of the operator's fact (3).

Theorem 3.6 covers Rep of semisimple Hopf algebras, group-theoretical categories, Drinfeld doubles of groups, and every fusion category with $\mathrm{FPdim}(\mathcal C)\in\mathbb Z$. For categories, "weakly integral" means $\mathrm{FPdim}\in\mathbb Z$, which by ENO is equivalent to $d_i^2\in\mathbb Z$. At ring level, C3.10(1) covers $D\in\mathbb Q$ directly. A second route for categories goes through the Gelaki–Nikshych grading (Thm 3.10 of arXiv:math/0610726): $N_{XX}^X\ge1$ puts $X$ in degree $0$, so $d_X\in\mathbb Z$.

### 3.3 The exact slack identity

**Theorem 3.7 (G).** Let $X=X^*\neq x_0$ with $N_{XX}^X=m\ge1$. Write $X^2=1+mX+S$, $s=d(S)$, $d=d_X$, and $T=\sum_{a\notin\{0,X\}}(d_a^2-1)$. Then
$$E-(m-1)(m+2)\;=\;s+T+m(d-m)-(m-2)\;=\;2s+T+3-m-(d-m)^2,\qquad d-m=\frac{1+s}{d}\in(0,\infty).$$
Consequently:

- **(i)** If $m\le2s+T+2$, then $E>(m-1)(m+2)$.
- **(ii)** If $m\ge2s+T+3$, then $E<(m-1)(m+2)$.
- **(iii)** In between, the sign is decided by $((1+s)/d)^2\le2s+T+3-m$.

When $m=M$ is the global maximum, this decides MB exactly. A violation needs $M\ge3$, $2s+T<M-2$, and
$$\frac{M+\sqrt{M^2+4}}{2}\le d_X<\sqrt{M^2+M-1}.$$
This window is non-empty iff $M\ge3$. At $M=3$ it is $[3.3028,\,3.3166)$, which contains $d=(3+\sqrt{13})/2$ of $X^2=1+3X$.

*Proof.* We have $E=(d^2-1)+T$ and $d^2=1+s+md$, which gives the first form. Next, $m(d-m)=d(d-m)-(d-m)^2=1+s-(d-m)^2$, which gives the second.

For (i): if $d\ge m+1$, then $E\ge d^2-1\ge m^2+2m$. Otherwise $0<d-m<1$ and the slack exceeds $2s+T+2-m\ge0$.

For (ii): the slack is at most $-(d-m)^2<0$.

For the window: $d^2-1\le E<M^2+M-2$ gives $d<\sqrt{M^2+M-1}$. Note that $\sqrt{M^2+M-1}<M+1$, so the bound $d<M+1$ is redundant. Also $s\ge0$ gives the lower bound. The window is non-empty iff $M\sqrt{M^2+4}<M^2+2M-4$, i.e. $M^3-2M^2-4M+4>0$. This fails at $M=1$ (right side negative) and at $M=2$. At $M=3+t$ the cubic is $t^3+7t^2+11t+1>0$. ∎

### 3.4 Rank-one extensions and the classification of violators

**Lemma 3.8 (K: the rings $R(K,M)$).** Let $K$ be an integral fusion ring. Write $\kappa=\mathrm{FPdim}K$, $r_K=\operatorname{rank}K$, and $e_K=\kappa-r_K=\sum_{c\in K}(d_c^2-1)$. For $M\in\mathbb Z_{\ge0}$, define $R(K,M)=\mathbb ZK\oplus\mathbb ZX$ by:

- the product of $K$ is kept;
- $Xc=cX=d_cX$ for $c\in K$;
- $X^2=\sum_{c\in K}d_c\,c+MX$ and $X^*=X$.

Then:

1. $R(K,M)$ is a fusion ring of rank $r_K+1$. Its FP dimension extends $d|_K$ by $d_X=(M+\sqrt{M^2+4\kappa})/2$.
2. Every structure constant other than $N_{XX}^X$ is $\le\kappa$. More precisely, it is at most $\max_{c\in K}d_c\le\sqrt\kappa$.
3. For every $M\ge0$,
$$D-r+2-M^2-M\;=\;(3\kappa-r_K+1-M)-\kappa^2/d_X^2 .$$
This equals the slack $\sigma$ exactly when $N_{XX}^X=M$ is the global maximum. That happens iff $M\ge\max_{c}d_c$, in particular whenever $M>\kappa$ or $K$ is pointed.
4. In all cases, $R(K,M)$ satisfies MB iff $M\le3\kappa-r_K$.

For $K=\mathbb Z[G]$ ($G$ any finite group) this is the near-group ring $R(G,M)$. For $K=\mathbb Z$ it is the rank-2 ring $X^2=1+MX$.

*Proof.* Let $R_K=\sum_cd_cc$. Reciprocity in $K$ gives $R_Ka=aR_K=d_aR_K$, and $R_KX=XR_K=\kappa X$. Associativity on basis triples:

- $K^3$: inherited from $K$.
- Triples with one $X$: both sides equal $d_ad_bX$.
- $(a,X,X)$: $(aX)X=d_aX^2=a(X^2)$, because $aR_K=d_aR_K$. The cases $(X,X,a)$ and $(X,a,X)$ are symmetric.
- $(X,X,X)$: $X^2\cdot X=\kappa X+MX^2=X\cdot X^2$.

The nonzero constants involving $X$ are $N_{Xc}^X=N_{cX}^X=N_{XX}^c=d_c$ and $N_{XX}^X=M$. This set is carried to itself, with equal values, by the involutions $(a,b,c)\mapsto(a^*,c,b)$ and $(a,b,c)\mapsto(c,b^*,a)$. So F1 and F2 hold, and $N_{XX}^0=1=\delta_{X,X^*}$. The map $c\mapsto d_c$, $X\mapsto\delta$ is multiplicative when $\delta^2=\kappa+M\delta$ and is positive, so it is FPdim by L3.1(ii). The bound in (2) follows from L3.2 and from $N_{XX}^c=d_c$.

For (3), substitute $d^2=\kappa+Md$: then $E=(d^2-1)+e_K$, and $\kappa-M\kappa/d=\kappa^2/d^2$. This substitution is valid for $M=0$ as well.

For (4) with $M=M(R)$: if $M\le3\kappa-r_K$, the slack is positive. Indeed, if $d\ge\kappa$ then the slack is $\ge1-\kappa^2/d^2\ge0$, with equality impossible. If $d<\kappa$ then $\kappa^2/d^2<\kappa$ and the slack exceeds $e_K+\kappa+1-M>0$. If instead $M\ge3\kappa-r_K+1\ge2\kappa+1$, then $d>M>\kappa$, so $\kappa^2/d^2\in(0,1)$ and the slack is $<0$.

If $M<M(R)$, the global maximum is some $d_c$, attained at the two-distinct triple $(X,c,X)$ or inside the integral ring $K$. So MB holds by T3.4/T3.6, and $M<\sqrt\kappa\le3\kappa-r_K$. ∎

*Referee correction (counterexample to the unrestricted slack formula).* Take $K=K(\mathrm{Rep}\,S_3)=\{1,s,\rho\}$ and $X^2=1+s+2\rho+X$, so $d_X=3$. Associativity and reciprocity were checked exhaustively. Here $M(R)=N_{X\rho}^X=2$, so the true slack is $15-4+2-6=7$, whereas the formula of (3) with $M=1$ gives $11$. The equivalence in (4) is unaffected. The Lean theorem `rankOneExtension_budget_iff` states (4) in this general form.

**Theorem 3.9 (H: classification of violators).** A fusion ring violates MB iff it is isomorphic to $R(K,M)$ for an integral fusion ring $K$ and some $M\ge3\kappa-r_K+1$. In a violator:

- $M\ge2\kappa+1\ge3$, and $X$ is the unique maximizer, via $(X,X,X)$;
- $X$ is the only basis element of non-integral dimension, and $d_X=(M+\sqrt{M^2+4\kappa})/2$ is a quadratic irrational;
- $D=2\kappa+Md_X$ is irrational;
- $X$ absorbs $K$ ($Xc=cX=d_cX$), and $X^2=\sum_{c\in K}d_cc+MX$.

*Status.* This is a complete written proof, re-derived independently by the referees, and it is **machine-checked**. The forward direction is `FPDim.violation_structure`; its Lean proof follows the steps below (helpers `violation_step0`, `violation_step1`, `violation_step2_zero`, `violation_step2_dim`, `irrational_of_quadratic`). The backward direction is Lemma 3.8(4), Lean-checked as `rankOneExtension_budget_iff`. `#print axioms` for both, and for the dependants `budget_of_globalDim_rational` and `budget_of_weaklyIntegral`, gives `[propext, Classical.choice, Quot.sound]` (§11.1).

*Relation to near-integral rings.* The rings $R(K,M)$ are exactly the *near-integral fusion rings* $R(S,\kappa)$ of Dong–Schopieray (arXiv:2407.15955, §3.1). Those are fusion rings with a proper fusion subring $S$ of rank $r-1$. DS show that the extra element $\rho$ is self-dual and absorbs $S$ ($c_{\rho x}^{\rho}=\mathrm{FPdim}(x)$), that $S$ is integral, and that the only free parameter is $\kappa=c_{\rho\rho}^{\rho}$. Theorem 3.9 therefore says: *a violator is a near-integral ring with $\kappa\ge3N-\operatorname{rank}S+1$, where $N=\mathrm{FPdim}\,S$.*

*Strengthening.* Any fusion ring containing a self-dual $X\neq1$ with $T<N_{XX}^X-2$ is already of the form $R(K,N_{XX}^X)$. Here $T$ is as in T3.7. The global maximum is not assumed.

*Proof.*
($\Leftarrow$) This is Lemma 3.8(4).

($\Rightarrow$) Suppose $R$ violates MB. By T3.3–3.4, $M\ge3$ and there is a unique self-dual maximizer $X\ne1$ with $N_{XX}^X=M$. Write $d=d_X$, so $d>M$ by L3.2. Let $B$ be the basis and $K:=B\setminus\{X\}$.

- *Step 0.* By T3.7, $s+T+M(d-M)<M-2$. Hence
$$T<M-2-s-M(d-M)<M-2<d-1 .$$
Steps 1–3 use only $T<M-2$ and $d>M$, which gives the strengthening.
- *Step 1 ($K$ is closed).* $K$ is closed under $*$ because $X=X^*$. Suppose $N_{ab}^X\ge1$ with $a,b\in K$. Then $a,b\neq1$, since otherwise $x_ax_b\in K$. By L3.1(v), $d_ad_b\ge d$.
  - If $a=b$, then $T\ge d_a^2-1\ge d-1$.
  - If $a\ne b$, then $T\ge d_a^2+d_b^2-2\ge2d_ad_b-2\ge2d-2\ge d-1$ by AM–GM.

  Either way this contradicts Step 0. So $K$ is closed under products and is a fusion subring.
- *Step 2 ($X$ absorbs $K$).* For $c,e\in K$, F2 gives $N_{Xc}^e=N_{ec^*}^X=0$ by Step 1. Hence $Xc=N_{Xc}^X\,X$. By F1, $N_{Xc}^X=N_{X^*X}^c=N_{XX}^c$. Applying $d$ gives $d\,d_c=N_{XX}^c\,d$, so $d_c=N_{XX}^c\in\mathbb Z_{\ge1}$. Then $cX=(Xc^*)^*=d_cX$ by L3.1(i).
- *Step 3 (structure).* $K$ is an integral fusion subring, and $X^2=\sum_{c\in K}N_{XX}^c\,c+MX=\sum_{c\in K}d_c\,c+MX$. So $R=R(K,M)$ as defined in L3.8.
- *Step 4 (threshold).* Now $s=\kappa-1$ and $T=\kappa-r_K$ are integers. By T3.7(i), $M\le2s+T+2=3\kappa-r_K$ would give MB. Hence $M\ge3\kappa-r_K+1\ge2\kappa+1$, using $r_K\le\kappa$. Equivalently, apply Lemma G with $t=\kappa$ and $u=2\kappa-r_K$.

*Irrationality.* If $d\in\mathbb Z$, then $d(d-M)=\kappa$ with $d-M\ge1$, so $d\le\kappa<M$, a contradiction. So $d$ is a root of $x^2-Mx-\kappa$ that is not an integer, hence irrational. Therefore $D=\kappa+d^2=2\kappa+Md$ is irrational. ∎

The campaign digest's original route (TH Steps 1–5) splits $B\setminus\{X\}$ into invertibles and non-invertibles and reaches the same structure. The route above, suggested by a referee, is shorter and is the one formalized in Lean (§11.1).

*Finite checks (float pre-screens and exact re-verification).* Two independent finite checks support Theorem 3.9. Neither replaces the proof.

- **Referee pre-screen** (`referee-report/thmH_test.py`). It covers 24,465 rings in the exhaustive small-rank files `r3sd_L30`, `r3p_L30`, `r4sd_L17`, `r4pair_L20`, `r5sd_L4`, `r5p1_L4` and `r5p2_L5`. These are ranks 3–5, each with its stated multiplicity bound $L$ and duality pattern. Float FP dimensions were used. The check found 83 rings with slack $\le10^{-7}$. Five of them have $M=1$ and slack exactly $0$ (pointed). The other 78 are strict violators, and all 78 have the rank-one-extension shape of Theorem 3.9.
- **Hunter exact re-verification** (`hunter-cx/enum_exact.json`; scope in `hunter-cx/log_r234.txt` and `hunter-cx/log_r5.txt`). The enumerator imposes only unit, reciprocity and associativity. It covers ranks 2–4 for $M=3..16$ and rank 5 for $M=3..8$, all with $N_{XX}^X=M$ for a self-dual $X$. It printed 47 distinct rings below its float cut. Each was re-verified exactly: axioms, certified FP dimensions, and the exact sign of the slack. Of these, **37 are exact violators**: 14 at rank 2, 12 at rank 3 and 11 at rank 4. The other **10 are non-violating near misses**. All 47 are near-integral. There is no rank-5 violator for $M\le8$, in agreement with C3.12.

**Corollary 3.10.** MB holds for every fusion ring such that one of the following holds:

1. $\mathrm{FPdim}(R)\in\mathbb Q$ (for instance all $d_i^2\in\mathbb Z$);
2. the number of basis elements of non-integral dimension is not $1$;
3. no basis element $X$ satisfies $Xc=cX=d_cX$ for all $c\neq X$;
4. $R\cong R_1\otimes R_2$ is a tensor product of two fusion rings of rank $\ge2$. Categorically, MB holds for every Deligne product $\mathcal C_1\boxtimes\mathcal C_2$ of two fusion categories of rank $\ge2$;
5. *(categorical)* $R=K_0(\mathcal C)$ for a fusion category $\mathcal C$ with a faithful grading by a group of order $\ge2$.

In particular MB holds for every single-orbit "quadratic" ring with orbit size $\ge2$. It holds for every $m$-fold Haagerup–Izumi ring over a group of order $\ge2$ with $m\ge1$, already by T3.4, since the maximum is attained at a triple with two distinct entries. It holds for every fusion category that is a non-trivial graded extension of another.

*Proof.* (1)–(3) restate T3.9: a violator has irrational $D$, exactly one non-integral basis element, and an absorbing $X$.

(4) Suppose $R_1\otimes R_2$ violates MB. By T3.9 exactly one basis element $x\otimes y$ has non-integral dimension $d_xd_y$. Recall that a basis dimension is an algebraic integer, so it is non-integral iff it is irrational.

- If $x\neq1$ and $y\neq1$, then $x\otimes1$ and $1\otimes y$ are other basis elements. They must have integral dimensions $d_x$ and $d_y$, and then $d_xd_y\in\mathbb Z$, a contradiction.
- If $y=1$, then $d_x\notin\mathbb Q$. Pick a basis element $y'\neq1$ of $R_2$, which exists because $\operatorname{rank}R_2\ge2$. If $d_{y'}\notin\mathbb Q$, then $1\otimes y'$ is a second non-integral element. If $d_{y'}\in\mathbb Z$, then $d_xd_{y'}\notin\mathbb Q$ and $x\otimes y'$ is a second non-integral element. Either way uniqueness fails.
- The case $x=1$ is symmetric.

(5) In a faithful $G$-grading all components have the same FP dimension, $\mathrm{FPdim}(\mathcal C_g)=\mathrm{FPdim}(\mathcal C)/|G|$ (EGNO Prop. 4.14.6; number not re-verified). If $\mathrm{FPdim}(\mathcal C)$ is rational, use (1). Otherwise every component has irrational FP dimension and so contains a simple object of non-integral dimension. That gives at least $|G|\ge2$ non-integral simples, and (2) applies. ∎

*Consequence.* A counterexample to MB has exactly one non-integral simple object and trivial universal grading group. It is not a Deligne product of two non-trivial factors, and it is not a non-trivial graded extension. Deligne products and graded extensions with several non-integral simples cannot violate MB.

*Remark (Morita duals of $\mathbb Z_3{+}6$).* Every fusion ring with $D=24+12\sqrt3$ satisfies MB. This covers every Morita dual of $\mathbb Z_3{+}6$, published or not, since $D$ is Morita invariant.

*Proof of the remark.* A violator has $D=2\kappa+\tfrac{M^2}{2}+\tfrac M2\sqrt{M^2+4\kappa}$ with $\sqrt{M^2+4\kappa}\notin\mathbb Q$. Matching $D=24+12\sqrt3$ requires $M$ even, $M\le6$, and $M^2(M^2+4\kappa)=1728$.

- $M=6$ gives $\kappa=3$, but that is $\mathbb Z_3{+}6$ itself, which is below the threshold $7$.
- $M=4$ gives $\kappa=23$ and rational part $54\neq24$.
- $M=2$ gives $\kappa=107$ and rational part $216\neq24$; in any case $M\le2$ never violates.

So no violator has this $D$.

**Lemma 3.11 (integral rings of rank 3).** The integral fusion rings of rank $3$ are exactly $\mathbb Z[\mathbb Z_3]$ and $K(\mathrm{Rep}\,S_3)$, where $K(\mathrm{Rep}\,S_3)$ has $Y^2=1+g+Y$. The only integral ring of rank $2$ is $\mathbb Z[\mathbb Z_2]$.

*Proof.* **Rank 2.** $X^2=1+lX$ with $d\in\mathbb Z$ forces $d\mid1$, so $l=0$.

**Rank 3**, with basis $\{1,a,b\}$. Split by the number of nontrivial invertibles.

- *Two nontrivial invertibles.* The ring is $\mathbb Z_3$.
- *Exactly one, $g$.* Then $g^*=g$, the other element $Y$ is self-dual, and $gY=Y$. Also $N_{YY}^g=N_{Yg}^Y=1$. So $d^2=2+ld$, which forces $d\mid2$, hence $d=2$, $l=1$, and the ring is $K(\mathrm{Rep}\,S_3)$.
- *None, with $Y^*=Z$.* $YY^*=1+p(Y+Z)$ is self-dual, so $d^2=1+2pd$ and $d\mid1$, which is impossible.
- *None, with $Y,Z$ self-dual* of integral dimensions $y,z\ge2$. Write $Y^2=1+aY+bZ$, $YZ=bY+cZ$, $Z^2=1+cY+eZ$.
  - $y^2=1+ay+bz$ gives $\gcd(y,z)=1$.
  - $yz=by+cz$ gives $y\mid c$ and $z\mid b$.
  - $b=0$ forces $y\mid1$, and $c=0$ forces $z\mid1$.
  - Otherwise $yz\ge2yz$.

  Every sub-case is contradictory. ∎

**Corollary 3.12 (complete violator lists at small rank).** The fusion rings of rank $\le4$ that violate MB are exactly:

| rank | violators |
|---|---|
| 2 | $R(1,l)$, $l\ge3$ |
| 3 | $R(\mathbb Z_2,m)$, $m\ge5$ |
| 4 | $R(\mathbb Z_3,m)$, $m\ge7$; and $R(\mathrm{Rep}\,S_3,m)$, $m\ge16$ |

The $\mathrm{Rep}\,S_3$ family has $X^2=1+s+2\rho+mX$, $sX=X$, $\rho X=2X$. At rank 5 every violator has $M\ge9$, because $3\kappa-r_K+1\ge2r_K+1=9$.

**Proposition 3.13 (small $M$).** A non-pointed integral fusion ring $A$ has $\mathrm{FPdim}A\ge6$ and $3\,\mathrm{FPdim}A-\operatorname{rank}A\ge15$, with equality iff $A=K(\mathrm{Rep}\,S_3)$. Consequently every violating ring with $M\le15$ is a near-group $R(G,M)$ with $M\ge2|G|+1$. For each $M$ the violators with maximum $M$ are $R(A,M)$ with $A$ integral and $3\,\mathrm{FPdim}A-\operatorname{rank}A\le M-1$. There are finitely many such $A$, because $\operatorname{rank}A\le\mathrm{FPdim}A$ and every multiplicity is $\le\sqrt{\mathrm{FPdim}A}$.

*Proof.* Take $Y\in A$ with $d_Y=e\ge2$.

- If $e\ge3$, then $\mathrm{FPdim}\ge10$.
- If $e=2$ and $Y\ne Y^*$, then $\mathrm{FPdim}\ge9$.
- If $e=2$ and $Y=Y^*$, then $Y^2=1+(\text{dimension }3)$. The dimension-3 part is either a single element of dimension 3 ($\mathrm{FPdim}\ge14$) or contains an invertible $g\neq1$ ($\mathrm{FPdim}\ge6$).

Equality forces $\{1,g,Y\}$ with $Y^2=1+g+Y$. Finally, $3N-r=2N+(N-r)\ge12+3$. ∎

### 3.5 Near-equality structure

**Lemma 3.14 (A0: non-scalar constituents are expensive).** Let $X=X^*$ with $N_{XX}^X=M$, $d=d_X$, and let $Y\neq X$ be a non-invertible basis element with $N_{XX}^Y\ge1$ and $XY\neq d_YX$. Then $E\ge d^2+d-2$, and
$$\sigma\ge(d-M)(d+M+1)=F\bigl(1+\tfrac{M+1}{d}\bigr)>F\ge1+\sqrt2,\qquad F:=d^2-Md.$$

*Proof.* Let $y=d_Y$. By reciprocity $N_{XY}^X=N_{XX}^Y$. Since $XY\neq yX$, some $W\neq X$ has $N_{XY}^W\ge1$. By F2, $N_{XY}^W=N_{WY^*}^X$, so $d_Wy\ge d$. Also $W\neq1$, because $Y\neq X^*$.

- If $W\ne Y$: $E\ge(d^2-1)+(y^2-1)+(d^2/y^2-1)\ge d^2+2d-3$ by AM–GM. This also covers invertible $W$, since then $y\ge d$.
- If $W=Y$: $y^2\ge d$ and $E\ge d^2+d-2$.

Finally $F=d(d-M)=d(X^2-MX)\ge1+y\ge1+\sqrt2$. ∎

**Proposition 3.15 (the $M=1$ floor; equality).**
(a) A non-pointed ring has $\sigma\ge1$ when $M=1$, with equality iff $R$ is the Ising fusion ring. Every pointed ring has $\sigma=0$.
(b) For every fusion ring, $\sigma(R)=0$ iff $R$ is pointed. Equivalently, the budget is attained with equality exactly when $M=1$ and $D=r$. This holds unconditionally, with no categorification assumed.

*Proof.* (a) When $M=1$, $\sigma=E$, and each non-invertible element contributes $d^2-1\ge1$ (L3.1(iii)). Equality means there is a single non-invertible $X$ with $d^2=2$. Every invertible $g$ fixes $X$, so $|G|\le d^2=2$, and $XX^*=1+g$. That is the Ising ring.

(b) Let $R$ be non-pointed. We show $\sigma\neq0$.

- If $M=1$, then $\sigma\ge1$ by (a).
- If $M\ge2$ and some maximizing triple has two distinct entries or is $(X,X,X)$ with $X\ne X^*$, then $\sigma\ge M^2-M\ge2$ (T3.4).
- If $M=2$ at a self-dual $(X,X,X)$, then $\sigma=E-4>0$ (T3.3).

Otherwise $M\ge3$ at a self-dual $X\ne1$. Suppose $\sigma=0$. By T3.7, $s+T+M(d-M)=M-2$, so $T<M-2$. The strengthening of T3.9 then gives $R=R(K,M)$ with $N_{XX}^X=M$ the global maximum, and Lemma 3.8(3) gives $\sigma=j-(d-M)^2$ with $j=3\kappa-r_K+1-M\in\mathbb Z$.

- If $d\notin\mathbb Z$, then $d$ is irrational and $(d-M)^2=\kappa+M^2-Md$ is irrational. So $\sigma\neq0$.
- If $d\in\mathbb Z$, put $t=d-M\ge1$, so $\kappa=dt$. Since $r_K\le\kappa$,
$$j\ge2\kappa+1-M=2tM+2t^2+1-M\ge M+2t^2+1,$$
so $\sigma=j-t^2\ge M+t^2+1>0$.

Either way $\sigma\ne0$. ∎

*Check.* In the referee pre-screen of 24,465 enumerated rings (§3.4), the only rings with slack within $10^{-7}$ of $0$ are five pointed rings with slack exactly $0$.

**Theorem 3.16 (gap equivalence).** Let $\mathcal P$ be a class of fusion rings closed under fusion subrings, for example the categorifiable rings. Then MB holds on $\mathcal P$ iff every non-pointed ring in $\mathcal P$ has $\sigma>3/4$. The constant $3/4$ is optimal for the hereditary ring class. The rings $R(\mathbb Z_n,2n)$ have proper subrings that are group rings, and their slack
$$\sigma=2n\sqrt{n^2+n}-2n^2-n+1=1-\frac{1}{(1+\sqrt{1+1/n})^2}$$
decreases strictly to $3/4$. The first values are $2\sqrt2-2,\ 4\sqrt6-9,\ 12\sqrt3-20,\ 16\sqrt5-35,\ 10\sqrt{30}-54,\ 12\sqrt{42}-77,\ 28\sqrt{14}-104,\dots$

*Proof.* Pointed rings have $\sigma=0$. For a non-pointed ring there are four cases.

- $M=1$: then $\sigma\ge1$.
- Two-distinct maximizer: $\sigma\ge M^2-M\ge2$.
- A non-scalar constituent: $\sigma>1+\sqrt2$ by L3.14.
- Otherwise $R$ contains $S=K\cup\{X\}$ with $M(S)=M(R)$ and $\sigma(R)\ge\sigma(S)$. Since $S\in\mathcal P$ satisfies MB, $\sigma(S)=j-(\kappa/d)^2$ with $j=3\kappa-r_K+1-M\ge1$.
  - If $j\ge2$: $\sigma>1$ when $d\ge\kappa$, and $\sigma>2$ when $d<\kappa$.
  - If $j=1$: $M\ge2\kappa$, $d>2\kappa$, and $\sigma\in(3/4,1)$. ∎

So the only non-pointed rings in a hereditary MB-class with $\sigma<1$ are the extremal extensions $M=3\kappa-r_K$. For pointed $K$ these are $R(G,2|G|)$.

*Calibration and sharpness of the quadratic.* The following facts summarize §3.5 and §3.8.

1. **Equality** holds exactly on pointed rings (P3.15(b)), for instance the toric-code row of §6.1, whose gap is $0$.
2. **Non-pointed infimum.** In any subring-closed class satisfying MB, a non-pointed ring has $\sigma>3/4$ (T3.16). The bound $3/4$ is the limit of the $k=2$ near-group slack $1-1/(1+\sqrt{1+1/n})^2\in(3/4,1)$ and is never attained. At $M=2$ the ring-level minimum is $2\sqrt2-2$, at $R(1,2)$. Over *categorifiable* rings the infimum is unknown. If MB holds, it lies in $[3/4,\,12\sqrt3-20]$. Assuming MB and Dong–Schopieray Lemma 4.3, a non-pointed categorifiable ring with $\sigma<1$ is a $k=2$ near-group ring $R(G,2|G|)$: a non-pointed $\mathcal D$ with $\kappa=2N$ has $j=N-\operatorname{rank}\mathcal D+1\ge2$. So the infimum equals $3/4$ iff $k=2$ near-group categories exist for arbitrarily large $|G|$.
3. **The quadratic is not sharp for non-pointed $K$.** At ring level the threshold is $\kappa\le3N-\operatorname{rank}K$. For non-pointed $K$ this exceeds $2N$. Dong–Schopieray Lemma 4.3 forces $N\mid\kappa$ in every irrational categorification, and then $\kappa\le3N-\operatorname{rank}K$ is equivalent to $\kappa\le2N$ (T3.19). So the ring-level window $2N<\kappa\le3N-\operatorname{rank}K$ is never realized, and the sharp categorical statement is **$\kappa\le2\,\mathrm{FPdim}(\mathcal D)$**.
4. **Origin of the constants.** The quadratic was proposed by card drawing in session 28 and kept because it survived the audit rows. We have no record of a derivation, and we make no uniqueness claim. In hindsight it has two properties. On near-group rings it reproduces the threshold $m\le2|G|$ exactly, for every $m\ge0$ (T4.1). It holds with equality exactly on pointed rings (P3.15(b)).

### 3.6 Equivalent forms

**Proposition 3.17.** MB is equivalent to each of the following.

- **(F1)** $\sum_i(d_i^2-1)\ge(M-1)(M+2)$.
- **(F3)** $(2M+1)^2\le4(D-r)+9$.
- **(F4)** $\sum_{i\text{ non-invertible}}(d_i^2-1)\ge(M-1)(M+2)$. Invertibles contribute $0$, so $D-r=0$ iff $R$ is pointed.
- **(F5)** $N_{ab}^c(N_{ab}^c+1)\le D-r+2$ for all $a,b,c$. This form is convenient for formalization, since no maximum is needed.
- **(F6, trace form)** $D-r=\sum_{c\neq1}d_c\operatorname{tr}(N_c)$, where $\operatorname{tr}(N_c)=\sum_iN_{ci}^i$. Consequently the purely integer certificate $\sum_{c\ne1}\operatorname{tr}(N_c)\ge M^2+M-2$ implies MB.
- **(F7, Drinfeld centre; categorical)** Let $L=I(\mathbf1)=\bigoplus_Yn_YY\in\mathcal Z(\mathcal C)$. Then $D=\mathrm{FPdim}L=\sqrt{\mathrm{FPdim}\,\mathcal Z(\mathcal C)}$ and $r=\sum_Yn_Y^2$, so
$$D-r=\sum_Yn_Y(d_Y-n_Y)\ge0,$$
and MB reads $\sum_Yn_Y(d_Y-n_Y)\ge(M-1)(M+2)$.
- **(F8, Morita form; categorical)** MB holds for every category Morita equivalent to $\mathcal C$ iff, for every Lagrangian algebra $L'\subset\mathcal Z(\mathcal C)$,
$$M(\mathcal Z(\mathcal C)_{L'})^2+M(\mathcal Z(\mathcal C)_{L'})+\dim\mathrm{End}(L')\le\sqrt{\mathrm{FPdim}\,\mathcal Z(\mathcal C)}+2 .$$
- **(F9, modular $\mathcal C$)** $D=Z_{RT}(S^3)^{-2}$ and $r=\dim V(T^2)$, so MB reads $M^2+M-2\le Z_{RT}(S^3)^{-2}-\dim V(T^2)$.

Every fusion ring satisfies $D-r\ge M^2-1$, i.e. $M^2\le D-r+1$ (by L3.2). This ring-level bound is implicit in Liu–Palcoux–Wu Prop. 8.1(iii); we did not find it stated. MB asks for exactly $M-1$ more units of excess. The ring $X^2=1+3X$ shows that this extra requirement needs categorical input.

*Proof.*
- F1, F3, F4 and F5 are algebra.
- F6: $d_i^2-1=\sum_{c\neq1}N_{ii^*}^cd_c$, and $N_{ii^*}^c=N_{ci}^i$ by F2.
- F7: $F(I(\mathbf1))=\bigoplus_iX_iX_i^*$ (ENO 2005 Prop. 5.4, as quoted in Schopieray eq. (19)), together with $\mathrm{FPdim}\,\mathcal Z(\mathcal C)=\mathrm{FPdim}(\mathcal C)^2$ (EGNO Thm 7.16.6) and adjunction.
- F8: indecomposable module categories correspond to Lagrangian algebras (Davydov–Müger–Nikshych–Ostrik).
- F9: the Reshetikhin–Turaev normalization $Z(S^3)=D^{-1/2}$. ∎

### 3.7 Categorical remark

**Proposition 3.18.** Suppose a fusion category $\mathcal C$ over $\mathbb C$ has $K_0(\mathcal C)=R(K,M)$ for some $M\ge0$. Then the fusion subcategory $\mathcal K$ spanned by $K$ admits a fiber functor, so $\mathcal K\simeq\mathrm{Rep}(H)$ for a semisimple Hopf algebra $H$ with $\dim H=\kappa$. For $K=\mathbb Z[G]$ the associator of $\mathrm{Vec}_G^\omega$ is cohomologically trivial. This includes the Tambara–Yamagami case $M=0$.

*Proof.* The multiples of $X$ form a left $\mathcal K$-module category with one simple object, because $V\otimes X\cong X^{\oplus\dim V}$. A rank-one module category is a tensor functor $\mathcal K\to\mathrm{End}(\mathrm{Vec})=\mathrm{Vec}$, i.e. a fiber functor. Hopf-algebra reconstruction then applies (EGNO Thm 5.3.12; the theorem number was not re-verified by the referees). The proof relies only on these two cited standard facts. ∎

### 3.8 Categorical consequences (conditional on cited theorems)

Let $\mathcal C(\mathcal D,\kappa)$ denote a **near-integral** fusion category in the sense of Dong–Schopieray (arXiv:2407.15955). This is the same as the MR categories of Dong–Chen–Wang (arXiv:2109.08787). Such a category has a fusion subcategory $\mathcal D$ of rank $\operatorname{rank}\mathcal C-1$. By §3.4 its ring is $R(K,\kappa)$ with $K=K_0(\mathcal D)$ integral.

**Theorem 3.19 (reduction to near-integral categories).** Assume Theorem 3.9 (paper proof; Lean-checked) and Dong–Schopieray Lemma 4.3: if $\mathrm{FPdim}\,\mathcal C$ is irrational, then $\mathrm{FPdim}\,\mathcal D\mid\kappa$. DS prove Lemma 4.3 for every near-integral fusion category; its proof uses the canonical spherical structure of DS Lemma 4.1, which rests on Dong–Chen–Wang Thm 4.5. Then MB for all fusion categories over $\mathbb C$ is equivalent to
$$\kappa\le2\,\mathrm{FPdim}(\mathcal D)\quad\text{for every near-integral fusion category }\mathcal C(\mathcal D,\kappa).$$
Equivalently: whenever $\mathrm{FPdim}\,\mathcal C$ is irrational, $\kappa/\mathrm{FPdim}\,\mathcal D\in\{1,2\}$.

*Proof.* A violator is near-integral with irrational $D$ (T3.9), so DS 4.3 gives $\kappa=kN$ with $N=\mathrm{FPdim}\,\mathcal D$. Now $kN\ge3N-r_{\mathcal D}+1$ iff $k\ge3$, because $1\le r_{\mathcal D}\le N$.

The remaining cases never violate. Integral near-integral categories have $\kappa<N$. The case $\kappa=0$ with $d_X=\sqrt N$, which has $\mathrm{FPdim}=2N$ rational and includes Ising, has $\kappa\le2N$. ∎

**Theorem 3.20 (conditional theorems).** Each item is stated with its inputs.

- **(a) Braided categories.** *Inputs:* T3.9; DS Lemma 4.1 (near-integral categories are spherical and Galois conjugate to pseudo-unitary ones); DS Prop 3.3; DS Prop 4.10: "Let $\mathcal C$ be a braided near-integral fusion category. If $\dim(\mathcal C)\notin\mathbb Z$, then $\mathcal C\simeq\mathcal C(A_1,5,q)_{\mathrm{ad}}$", the Fibonacci/Yang–Lee type with $M=1$. *Conclusion:* every braided fusion category satisfies MB. *Proof:* a braided violator is near-integral with $\dim(\mathcal C)=2N+\kappa d_\pm\notin\mathbb Z$, so it is $\mathcal C(A_1,5,q)_{\mathrm{ad}}$, which has $\kappa=1<3N$. *Consequence for the evidence:* checks of braided categories, for example quantum-group categories $\mathcal C(\mathfrak g,k)$, their fusion subcategories and modular data, carry no evidential weight for MB beyond this conditional theorem (§6.0).
- **(b) $M\le11$ or $M\in\{13,14\}$.** *Inputs:*
  - (T1) Ostrik 2003: $R(1,l)$ is categorifiable iff $l\le1$.
  - (T2) Ostrik, arXiv:1309.4822, Thm 4.1: "Assume that the based ring $K(1,0,m,0)$ is categorifiable. Then $m\le2$." This is $R(\mathbb Z_2,m)$. The theorem has **no pivotal hypothesis**; only the paper's main Theorem 1.1 assumes a pivotal structure. Its proof passes to a pseudo-unitary Galois conjugate using Thornton's theorem that every near-group category is Galois conjugate to a pseudo-unitary one ([T, Thm 1.3] in Ostrik; Thornton's thesis, Thm III.2.6).
  - (T3) Larson, arXiv:1401.1879, Thm 4.11: "Assume the based ring $K_1(e)$ is categorifiable. Then $e=0,2,3,6$." This is $R(\mathbb Z_3,e)$. The statement concerns any categorification. Its §4 identifies $\dim$ with $\mathrm{FPdim}$, i.e. it works with a pseudo-unitary categorification, which is justified by the same Galois bridge (Thornton; DS Lemma 4.1). Larson's Thm 1.1, the rank-4 non-self-dual classification, covers **pseudo-unitary** categories only. It is not used here and must not be cited as an unconditional classification.
  - (T4) Nikshych–Ostrik (appendix to arXiv:1309.4822) Thm A.6: "Assume that the ring $K(G,n)$ is categorifiable and $\dim(X)=d_+$ is irrational. Then (i) $n$ is divisible by $|G|$; (ii) the group $G$ is abelian." This holds with no C\* hypothesis; see also Schopieray Prop 3.3 and DS Lemma 4.3. The C\* versions are Izumi Thm 1.1 and Evans–Gannon Thm 2(a); the latter also assumes $H^2(G;\mathbb T)=1$. For $0<m<|G|$ see NO Thm A.14.

  *Proof:* by P3.13 a violator with $M\le15$ is a near-group $R(G,M)$ with $M\ge2n+1$. Then $n\mid M$ and $n\le M/3$.
  - $M\le11$ gives $n\le3$, excluded by T1–T3.
  - $M=13$ gives $n=1$.
  - $M=14$ gives $n\in\{1,2\}$.

  *Reading note.* As printed, Schopieray Lemma 3.1 concludes "$\mathcal C$ is pseudounitary". Its proof cites Thornton's theorem, which gives pseudo-unitarity only up to Galois conjugation. Yang–Lee, a categorification of $R(1,1)$ that is not pseudo-unitary, shows that the literal reading needs this qualification. We use only the Galois-conjugate form, which is Thornton's and DS Lemma 4.1. This is a reading note, not an external-error claim. Ring-level categorifiability is invariant under Galois conjugation.
- **(c) $M\le15$.** Under the same inputs, MB holds for all fusion categories with $M\le15$ iff neither $R(\mathbb Z_4,12)$ nor $R(\mathbb Z_5,15)$ is categorifiable. Theorem 4.4 (§4.4) excludes spherical categorifications of $R(\mathbb Z_5,15)$, so among spherical (e.g. pseudo-unitary) categories only $R(\mathbb Z_4,12)$ remains. Session 40's exclusion of that ring is now proved with exact certificates for all orders (§4.4). $R(\mathbb Z_2^2,12)$ is excluded by Schopieray Thm 1.1, and $R(\mathbb Z_3,12)$ and $R(\mathbb Z_3,15)$ by Larson. Hence MB holds for all **spherical** fusion categories with $M\le15$ (2026-09-29), subject to a human specialist's reading of §4.4's categorical reduction; for non-spherical categorifications of $R(\mathbb Z_4,12)$ and $R(\mathbb Z_5,15)$ the question is open.
- **(d) Rank $\le4$ (only partly established).** By C3.12, the rank-$\le4$ violators are $R(1,l\ge3)$, $R(\mathbb Z_2,m\ge5)$, $R(\mathbb Z_3,m\ge7)$ and $R(\mathrm{Rep}\,S_3,\kappa\ge16)$. The first three are excluded by T1–T3.
  - Rank $2$ uses Ostrik's rank-2 classification.
  - Rank $3$ uses T2 alone, since the only rank-3 violators are $R(\mathbb Z_2,m\ge5)$. No pivotal hypothesis is needed, and Ostrik's pivotal rank-3 classification (Thm 1.1) is not used.
  - At rank $4$, $R(\mathbb Z_3,m\ge7)$ is excluded by Larson Thm 4.11.

  For the fourth family, $R(\mathrm{Rep}\,S_3,\kappa\ge16)$, DS Lemma 4.3 forces $6\mid\kappa$, leaving $\kappa=6j$ with $j\ge3$. The first case is $R(\mathrm{Rep}\,S_3,18)$, with $\sigma=18\sqrt{87}-170<0$.

  Dong–Chen–Wang Lemma 6.1 states that this ring is not categorifiable for any $\kappa$. However, a referee and, independently, one hunter could not reproduce one step of its printed irrational-case argument. At eq. (6.5), recomputation gives the coefficient $12b_1$ where the PDF shows $2b_1$. With $12b_1$ the counting system has the nonnegative solution $F(A_-)=1+jZ$, $F(B)=1+X+Y+2jZ$, $F(E)=1+2X+Y+3jZ$ for every $\kappa=6j$ (script `scratch/referee-ng/dcw61.py`).

  Following our refutation discipline this is recorded as an **unresolved discrepancy**. An our-side reading error is not excluded, the published journal version was not checked, and no external-error claim is made. The hunter also derived a "local pseudo-unitary induction test" (`scratch/hunter-cx/lpit.py`) that would exclude every irrational $R(\mathrm{Rep}\,S_3,\kappa)$. That derivation is **unreviewed**.

  *Status:* MB holds for all fusion categories of rank $\le4$, except possibly categorifications of $R(\mathrm{Rep}\,S_3,6j)$ with $j\ge3$.
- **(e) Weakly integral categories.** Every fusion category with $\mathrm{FPdim}\,\mathcal C\in\mathbb Z$ satisfies MB. This is unconditional. By ENO all $d_i^2\in\mathbb Z$, and then T3.6 applies via P3.5, independently of T3.9. C3.10(1) gives it again via T3.9.

---

## 4. Near-groups

### 4.1 The exact threshold

The near-group ring $R(G,m)$ has basis $G\sqcup\{X\}$, with $gX=Xg=X$ and $X^2=\sum_gg+mX$. Here $n=|G|$, $r=n+1$, $M=\max(1,m)$, $d=(m+\sqrt{m^2+4n})/2$ and $D=2n+md$.

**Theorem 4.1.** For every finite group $G$ (abelian or not) and every integer $m\ge0$,
$$R(G,m)\text{ satisfies MB}\iff m\le2|G| .$$
For $m\ge1$ the exact slack is
$$\sigma=n+1-m+\frac{mn}{d}=2n+1-m-\Bigl(\frac nd\Bigr)^2=2n+1-m-d'^2,\qquad d'=\frac{m-\sqrt{m^2+4n}}2=-\frac nd .$$
For $m=0$ (Tambara–Yamagami) we have $M=1$ and $\sigma=n-1$. The slack falls into these ranges:

| range of $m$ | slack $\sigma$ |
|---|---|
| $1\le m\le n$ | $\sigma>n+1-m\ge1$ |
| $n<m\le2n$ | $\sigma\in(2n-m,\,2n+1-m)$ |
| $m=kn$, $k=1$ | $\sigma\in(n,n+1)$ |
| $m=2n$ | $\sigma=1-1/(1+\sqrt{1+1/n})^2\in(3/4,\,2\sqrt2-2]$ |
| $m\ge2n+1$ | $\sigma<2n+1-m\le0$ |

*Proof.* This is Lemma 3.8 with $K=\mathbb Z[G]$ and $\kappa=r_K=n$, so the threshold is $3n-n=2n$. The slack forms follow from $d-m=n/d$. The Lean theorem `nearGroupRing_budget_iff` proves the theorem for an arbitrary finite group. ∎

The equivalence holds for **every** $m\ge1$, not only for multiples $m=kn$. It is also Lemma G below with $N=m$ and $t=u=n$: the budget reads $m^2+m-1-n\le md$. The referee script `referee-report/indep_check.py` confirms it by exact signs (minimal polynomial plus root isolation) for all $1\le n\le30$ and $2\le m\le3n+2$, with no mismatch.

*Real $m$.* The budget $m^2+m\le n+md+1$ holds exactly on $[0,m^*(n)]$. Here $m^*(n)\in(2n,2n+1)$ is the largest root of
$$P_n(m)=m^3-2nm^2-2(n+1)m+(n+1)^2=m^2(m-2n-1)+(m-n-1)^2,$$
and $m^*(n)=2n+\tfrac34+O(1/n)$. Also, $n\ge m^2+m-1-m\sqrt{m^2+m-1}$ is an equivalent closed form for $m\ge1$.

*The operator's polynomial form (correction to fact (4)).* For $m=kn$, the inequality
$$4k^2n^3(k-2)\le8kn^2+8kn-4n^2-8n-4=4(n+1)\bigl((2k-1)n-1\bigr)$$
is identically the squared form $(m^2+2m-2n-2)^2\le m^2(m^2+4n)$. The squaring is an equivalence only where $m^2+2m-2n-2\ge0$, or more generally for real $m\ge\rho_n$, the middle root of $P_n$, with $0<\rho_n<(n+1)/2$. Hence:

- for **integer $k\ge1$** the polynomial form is equivalent to MB and to $k\le2$ (Lean: `nearGroup_poly_iff`);
- at **$k=0$** (Tambara–Yamagami) we have $M=\max(m,1)=1\neq m$. The polynomial form reads $0\le-4(n+1)^2$, which is false, while MB holds with slack $n-1$ (Lean: `nearGroup_poly_false_k0`). So the operator's "EXACTLY $k\le2$ for every $n\ge1$" needs the hypothesis $k\ge1$.

*Sign before squaring.* Unsquared, the budget reads $m\sqrt{m^2+4n}\ge m^2+2m-2n-2$. With $m=kn$ the right side is $k^2n^2+2kn-2n-2$. For integers $k,n\ge1$ this is negative only at $(k,n)=(1,1)$: for $k=1$ it is $n^2-2\ge2$ when $n\ge2$, and for $k\ge2$ it is $\ge4n^2+2n-2>0$. At $(1,1)$ both forms hold. The budget slack there is $\varphi=(1+\sqrt5)/2$, and the polynomial form reads $-4\le0$. The polynomial identity
$$(m^2+2m-2n-2)^2-m^2(m^2+4n)\Big|_{m=kn}=4k^2n^3(k-2)-\bigl(8kn^2+8kn-4n^2-8n-4\bigr)$$
was verified symbolically (`referee-report/indep_check.py`). The sign facts are checked in `report-revise/revision_checks.py`.

*Lemma G (used for general $K$).* Let $t\ge1$ be an **integer**, $u\ge0$ and $N\ge1$ integers, and $d=(N+\sqrt{N^2+4t})/2$. Then $N^2+N-1-u\le Nd\iff N\le t+u$ (Lean: `lemmaG`).

The integrality of $t$ is necessary. For $(t,u,N)=(3/2,0,2)$ the left inequality holds with margin $\sqrt{10}-3>0$, although $N>t+u$.

### 4.2 Corollaries, conditional on MB

Assume MB. Then:

1. **Level bound.** Every near-group category has $m\le2|G|$. With Nikshych–Ostrik Thm A.6 / DS Lemma 4.3 (Izumi Thm 1.1 in the C\* case), a near-group category with $m\ge1$ and irrational $d$ has $G$ abelian and $m\in\{|G|,2|G|\}$. Irrational $d$ with $m\ge1$ is the same as irrational $\mathrm{FPdim}\,\mathcal C$. Integral $d$ forces $m<d\le n$, since $n=d(d-m)$.

   The case $m=0$ (Tambara–Yamagami, $d=\sqrt n$) is unrestricted. The original draft's statement "irrational $d\Rightarrow m\in\{|G|,2|G|\}$" is **false** without $m\ge1$: Ising is a counterexample. The allowed levels are therefore $\subseteq\{0,\dots,n-1\}\cup\{n,2n\}$.
2. **Finiteness per group.** For fixed $G$ at most $n+2$ near-group rings are categorifiable. By Ocneanu rigidity there are then finitely many near-group categories with invertibles $G$. The primary statement that this is open is Schopieray (arXiv:2208.07319, §1): "one must also demonstrate that for a fixed finite abelian group $G$, there exists an upper bound on the levels $\ell$ such that $R(G,\ell)$ is categorifiable". The same section says the level question "has been completely answered only for" $C_1,C_2,C_3$, and his Thm 1.1 adds $C_2^m$. The finiteness is also expected in Evans–Gannon (§3.3: "until we can bound $n'$ given a $G$, it seems to be nontrivial to classify…"; §4.3: "It is certainly expected that only finitely many $n'$ will work for a given $n$"). It is expected in Ng–Rowell–Wen App. A, and Edie-Michell–Izumi–Penneys describe it as "not known" for $G$-quadratic categories. Ostrik's SLMath lecture notes say "it's open whether there are a finite number of examples for a fixed $n$ as a function of $\#G$". Those notes are a note-taker's transcription, and the same paragraph misstates Evans–Gannon, omitting the extra-special case and the C\*/$H^2$ hypotheses. We therefore cite them only as secondary.
3. **Comparison with Schopieray Conj. 4.7**: "If the near-group fusion ring $R(C_p,\ell)$ is categorifiable, then $\ell<p^2$". The conjecture concerns only cyclic groups of **prime** order. MB gives $\ell\le2p$, and $2p<p^2$ iff $p\ge3$. So, literally, MB is stronger for every prime $p\ge3$ and **weaker** at $p=2$, where it allows $\ell=4$ while Conj. 4.7 forbids it. The $p=2$ case is moot because $C_2$ is classified (Ostrik: $\ell\le2$). Now combine both with the known restrictions for $m\ge1$: $\ell\in\{p-1\}\cup p\mathbb Z_{\ge1}$ (NO Thm A.6 and A.14). At $p=3$ both then give $\{0,2,3,6\}$, which is Larson's theorem. MB is strictly stronger exactly for $p\ge5$: for example $p=5$ gives $\{0,4,5,10\}$ against $\{0,4,5,10,15,20\}$.
4. **$C_7$.** MB excludes every level $7k$ with $k\ge3$. Schopieray's Prop. 4.4 already excludes odd $k\ge3$ for $p\equiv3\bmod4$. His Ex. 4.6 says of $k=1,6,10,96,1530,7030,24384,388614$: "these eight are the only possible levels with $k<2\cdot10^6$". The bound is on $k$, not on the level $m=7k$, and the list is exactly these eight. The level $k=1$ is realized: Evans–Gannon Prop. 6 gives 2 C\* systems for $\mathbb Z_7$, verifying their Conjecture 1 for $n\le13$. So seven of the eight are undecided by the paper, and MB excludes all seven.

   MB allows $k=2$, i.e. $R(C_7,14)$ with $\sigma=28\sqrt{14}-104\approx0.766$. Ex. 4.6 omits $k=2$ via the assertion "$2,3,5,13\nmid x$". But for $k=2m$ with $m$ odd, $7m^2+1\equiv0\bmod8$. At $k=2$ ($m=1$) we get $7k^2+4=32$, whose square-free part is $x=2$. Then $\varphi(2)^2/2=1/2\le128/9$, so the printed Prop. 4.5 inequality holds. Our exact re-evaluation of the printed bound (`scratch/referee-logic-forms/c7.py`; `scratch/schop_ex46_check.py`; `scratch/report-revise/revision_checks.py`, item 6) leaves the even levels $k\in\{2,6,10,62,78,96,1530,1858,7030,24384\}$ below $4\times10^4$. The four levels $k=2,62,78,1858$ have $2\mid x$ and are not excluded by the printed argument. This is **flagged for human review**. It is our recomputation of the paper's displayed bound, not an external-error claim.

   The MB prediction for $C_7$ is therefore: levels $\subseteq\{0,6,7,14\}$, all realized except possibly $14$. Here $6=|G|-1$ is realized by $\mathrm{Rep}\,\mathrm{AGL}(1,8)$ and $7$ by Evans–Gannon. It is **not** $\{0,6,7\}$. A referee proposed $\{0,6,7\}$ from the eight-value list, but that list inherits the "$2\nmid x$" step. The level $14$ is Grossman–Izumi's $\Gamma=\mathbb Z_7$ candidate (item 8).
5. **Izumi Thm 12.17 (twisted de-equivariantization).** *Input:* a C\* near-group for $G$ with $m=|G|$, a subgroup $H\cong\mathbb Z_2^{2s}$ on which the bicharacter restricts non-degenerately, and a 2-cocycle $\omega$ with $\omega(h,k)\omega(k,h)=\langle h,k\rangle$. *Output:* a C\* near-group for $G/H$ with $m=2^s|G/H|$. Under MB, **these hypotheses are never satisfied with $s\ge2$**: $s=2$ would give $k=4$. The case $s=1$ produces $\mathbb Z_3{+}6$ from $\mathbb Z_2^2\times\mathbb Z_3{+}12$ (Ex. 12.18), exactly at the boundary $k=2$. Pure $\mathbb Z_2^4$ is already excluded by Schopieray Thm 1.1. Izumi notes that the argument "makes sense for the case of $m>|G|$ under a mild assumption". MB predicts that no such extension reaches ratio $\ge3$.
6. **Stretched Haagerup–Izumi categories.** By Izumi Thm 12.9 and Gannon–Schopieray–Yadav Remark 6.4 (under that section's field and group hypotheses), a stretched HI category with $\rho^2\cong1\oplus r\bigoplus_g\alpha_g\rho$ yields a near-group of type $(E,r|E|)$. GSY add that this "does not assert that an arbitrary near-group category of type $(E,r|E|)$ admits such a de-equivariantization". MB predicts that no stretched HI category exists with $r\ge3$. This is a genuinely categorical prediction. The stretched HI *ring* satisfies MB for every $r$, by T3.4: its maximum $r$ is attained at the two-distinct triple $(\rho,\rho,\alpha_g\rho)$ with $g\neq e$.
7. **Consistency with the known classifications, with their hypotheses.**
   - $C_1$: $\{0,1\}$. Ostrik 2003; any categorification.
   - $C_2$: $\{0,1,2\}$. Ostrik, arXiv:1309.4822 Thm 4.1; any categorification.
   - $C_3$: $\{0,2,3,6\}$. Larson Thm 4.11, via the Galois bridge; any categorification.
   - Elementary abelian 2-groups (Schopieray Thm 1.1; any categorification): $0$; $C_2$ with $1$ or $2$; $C_2^2$ with $4$.
   - Non-abelian $G$: $m<|G|$ (NO Thm A.6; any categorification). For unitary categorifications only extra-special 2-groups with $m=2^a$ occur (Izumi Thm 1.1(2); Schopieray §1 citing [18, Thm 6.1]).
   - Izumi's exclusions: Thm 10.22 ($\mathbb Z_4{+}8$) and Thm 10.24 ($\mathbb Z_2^2{+}8$), both **C\* only**. Izumi Thm 10.19 (exactly two C\* categories $\mathbb Z_3{+}6$) is also C\* only. Evans–Gannon's results are C\*, and Thm 2 also assumes $H^2(G;\mathbb T)=1$.
   - Every construction with $m\ge|G|$ has $k=m/|G|\in\{1,2\}$. Examples: Evans–Gannon $|G|\le13$, Izumi Ex. 12.15/12.18, Yu–Zhang $\mathbb Z_4\times\mathbb Z_4{+}16$, Gannon–Schopieray–Yadav $(\mathbb Z/N)^2{+}N^2$ for odd $N$, and the unique known $k=2$ example $\mathbb Z_3{+}6$.

   *What these exclusions do and do not show.* The exclusions of $\mathbb Z_2{+}4$ (Ostrik), $\mathbb Z_4{+}8$ (Izumi, C\*) and $\mathbb Z_2^2{+}8$ (Izumi, C\*; Schopieray in general) are all at $k=2$. MB **allows** them, with slacks $4\sqrt6-9$, $16\sqrt5-35$ and $16\sqrt5-35$, all $>0$. They neither confirm nor test MB. They show that $k\le2$ is not sufficient for existence. Only the $k\ge3$ exclusions (for $C_1,C_2,C_3,C_2^m$ and $C_p$ with $p\equiv3\bmod4$ at odd $k$) are consistent *predictions* of MB, and each was proved independently of it.

   *Extending the unitary-only results.* DS Lemma 4.1 makes every near-integral category Galois conjugate to a **pseudo-unitary** one. This extends pseudo-unitary results, such as Larson's, to all categories. It does **not** extend C\*-only results, such as Izumi's Theorems 10.19, 10.22 and 10.24 and Evans–Gannon, unless pseudo-unitary categorifications of these rings are known to be unitarizable. We do not know such a result for near-groups, so the non-unitary cases of $\mathbb Z_4{+}8$ remain open (§6.5).
8. **Grossman–Izumi Conj. 7.6.** It states: "The modular data of the Drinfeld center of a near-group category with a finite abelian group $A$ with multiplicity $2|A|$ is given by $(S^{(\Gamma,q_2)}\otimes S',T^{(\Gamma,q_2)}\otimes T')$ with $\Gamma=A$." Their introduction adds: "We conjecture that examples of this family can be realized by Drinfeld centers of near-group categories with multiplicity twice the order of the group." Their §8.1 lists admissible $\Gamma$, among them $\mathbb Z_3$ (realized by $\mathbb Z_3{+}6$), $\mathbb Z_7$, $\mathbb Z_{11}$, $\mathbb Z_{15}$, $\mathbb Z_{19}$, $\mathbb Z_{27}$, $\mathbb Z_{47}$, $\mathbb Z_{111}$; all have $|\Gamma|\equiv3\bmod4$. Realizations would sit exactly on the MB boundary, with $\sigma\in(3/4,1)$. They are allowed by MB. This is a conjecture about specific examples, not an existence claim for every $A$.

*Literature corrections to the operator's notes (verified against the local arXiv text extracts in `scratch/lit/`):*

- "Thm 10.24 excludes $\mathbb Z_2{+}4$, $\mathbb Z_4{+}8$, $\mathbb Z_2\times\mathbb Z_2{+}8$" is a wrong citation. Izumi Thm 10.24 excludes only C\* $\mathbb Z_2\times\mathbb Z_2{+}8$. $\mathbb Z_4{+}8$ is Thm 10.22 (C\*). $\mathbb Z_2{+}4$ is Ostrik's theorem (arXiv:1309.4822 Thm 4.1, $m\le2$, no pivotal hypothesis); Izumi §11.5 gives an illustrative proof of this special case. The non-unitary $\mathbb Z_2\times\mathbb Z_2{+}8$ case is covered by Schopieray Thm 1.1. All three are $k=2$ cases allowed by MB (item 7).
- Izumi Thm 1.1 is stated for **C\*** near-group categories with $m\neq0$. It has a second rational case: $G$ an extra-special 2-group of order $2^{2a+1}$ with $m=2^a$, with exactly three C\* categories for each such group. The local text extraction prints this as "$m = 2a$" because the superscript is lost. $m=2^a$ is forced: $d$ must be rational, and $m^2+2^{2a+3}$ is a square for $m=2^a$ but not for $m=2a$ when $a\ge3$ (`report-revise/revision_checks.py`, item 1). The smallest case, $D_8{+}2$, is group-theoretical, coming from $S_4$ (Nikshych–Ostrik Ex. A.1(iv)). All these rings satisfy MB, with $\sigma=3\cdot4^a-2^a+1$.
- Evans–Gannon Thm 2(a) assumes C\* and $H^2(G;\mathbb T)=1$. The general, non-C\* irrational statement ($|G|\mid m$ and $G$ abelian) is Nikshych–Ostrik Thm A.6, in the appendix of arXiv:1309.4822; see also Schopieray Prop 3.3 and DS Lemma 4.3. The case $0<m<|G|$ is Nikshych–Ostrik Thm A.14.
- Evans–Gannon Conjecture 1 asserts "at least 2 inequivalent subfactors with principal graph $2^n1$ whose principal even sectors satisfy the near-group fusions of type $G+n$" for $G=\mathbb Z_n$. It *implies* "$R(C_n,n)$ categorifiable" but is stronger than it. It is verified for $n\le13$.
- Larson Thm 4.11 is the "only if" direction. The "iff" uses the known constructions.
- For $C_7$, Schopieray's Ex. 4.6 bound is $k<2\cdot10^6$; the list has exactly eight values and no "…"; $k=1$ is realized (item 4).

### 4.3 Status of $(G,k\ge3)$ for $|G|\le8$

Under MB, no near-group category $R(G,kn)$ with $k\ge3$ exists. Suppose $m\ge n$ and $m\ge1$. Then $d$ is irrational, since $d\in\mathbb Z$ forces $m<d\le n$ (DS Lemma 3.2). NO Thm A.6 then requires $G$ abelian and $n\mid m$. So these are the only cases to decide. Each entry below is a statement about **all** fusion categories over $\mathbb C$ unless a hypothesis is named. Slacks for $k=3$ are in `report-revise/revision_checks.py`, item 2, and all are negative.

| $\lvert G\rvert $ | $G$ | $k\ge3$ status | reason |
|---|---|---|---|
| 1 | $C_1$ | excluded | Ostrik rank 2 ($l\le1$). The PU inequality also fails for every $k\ge3$ (tqft-mult-30). |
| 2 | $C_2$ | excluded | Ostrik arXiv:1309.4822 Thm 4.1 ($m\le2$) |
| 3 | $C_3$ | excluded | Larson Thm 4.11 ($e\in\{0,2,3,6\}$), via the Galois bridge |
| 4 | $C_4$ | **open** for every $k\ge3$: $R(C_4,12)$, $\sigma=24\sqrt{10}-79$; $R(C_4,16)$; … | no known obstruction. Izumi Thm 10.22 covers only $k=2$, C\*. Schopieray Prop 4.4–4.5 need prime order $p\equiv3\bmod4$. |
| 4 | $C_2^2$ | excluded | Schopieray Thm 1.1 (only $\ell\in\{0,4\}$) |
| 5 | $C_5$ | odd $k\ge3$ **excluded** for pseudo-unitary (indeed spherical) categories (Theorem 4.4, not refereed); even $k\ge4$ **open**: $R(C_5,20)$, … | Theorem 4.4. $5\equiv1\bmod4$, so Schopieray Prop 4.4–4.5 do not apply. |
| 6 | $C_6$ | **open** for every $k\ge3$: $R(C_6,18)$, $\sigma=18\sqrt{87}-173$; … | none known |
| 6 | $S_3$ | excluded | non-abelian: NO Thm A.6 |
| 7 | $C_7$ | odd $k\ge3$ excluded; even $k$ **open** on a sparse infinite set | Odd $k$: Schopieray Prop 4.4. Even $k$: Prop 4.5 excludes all except those with $\varphi(x)/\sqrt x$ small, e.g. $k\in\{6,10,62,78,96,1530,1858,7030,24384\}$ below $4\cdot10^4$ (our recomputation; Schopieray lists $6,10,96,1530,7030,24384,388614$ below $2\cdot10^6$). The admissible $x$ lie in a finite set, and each $x$ recurs along Pell-type families, so the open set is infinite. |
| 8 | $C_8$ | **open** | none known |
| 8 | $C_4\times C_2$ | **open** | none known |
| 8 | $C_2^3$ | excluded | Schopieray Thm 1.1 (only $\ell=0$) |
| 8 | $D_8$, $Q_8$ | excluded | non-abelian: NO Thm A.6 |

*A proposed pseudo-unitary exclusion of $R(C_5,15)$* (campaign sessions 33 and 35; not accepted). Session 33 argued that no pseudo-unitary fusion category has the ring $R(C_5,15)$. Here $d=(15+7\sqrt5)/2$ and $\operatorname{Norm}(D)=1225=5^2\cdot7^2$. The argument has four steps:

1. Induction to the centre, Galois symmetry and integrality force five central invertibles.
2. A symmetric (hence Tannakian) central $C_5$ would descend to a simple of dimension $d/5$, of norm $-1/5$.
3. Otherwise the nondegenerate $C_5$ factors off, leaving 20 twists. The first two Frobenius–Schur indicator identities force the rational moments $(R_1,R_2)\in\{(-15,13),(-15,-1),(6,-22),(6,-8)\}$.
4. By the spherical Cauchy theorem the twist orders involve only the primes 5 and 7. Such roots of unity have normalized trace $\mu(e)/\varphi(e)\ge-1/4$, so each moment is $\ge-5$, a contradiction.

Session 35 audited the argument adversarially. The same chain, run on categorified controls ($R(C_3,6)$, $R(C_5,5)$, $R(C_4,4)$, $R(C_3,3)$, $R(C_2,2)$ and Tambara–Yamagami), excludes none of them. Every step was re-derived with exact arithmetic, and no failing step was found. The cited theorems were later checked against primary texts (premise audit, below). Theorem 4.4 (§4.4) then gave a much shorter proof that needs no inventory. So the table lists $R(C_5,15)$ as excluded for pseudo-unitary categories, resting on Theorem 4.4 rather than on this chain. If the argument is confirmed, it would be the first exclusion of a $k=3$ near-group for a prime $p\equiv1\bmod4$, in the pseudo-unitary case. Evidence: session 33, `method-experiments/obstruction-adversarial-replay/v0001/experiments/0003`; session 35, `method-experiments/c5-adversarial-audit/v0001/experiments/0001`.

*A proposed family exclusion for odd $k$* (campaign session 37; conditional on the same unverified premises). For a near-group $R(C_p,kp)$ one has $\operatorname{Norm}(D)=p^2(pk^2+4)$. The session proposed the following:

> Let $p$ be an odd prime and $k$ odd. If a pseudo-unitary fusion category with ring $R(C_p,kp)$ has all $p$ invertibles lifting to its Drinfeld centre, then $k=1$.

The argument runs as follows. When $p$ and $k$ are odd, $\operatorname{Norm}(D)$ is odd. By the Cauchy theorem the twist exponent of the centre is then odd, so squaring is a Galois automorphism. That relates the second Frobenius–Schur moment of $\rho$ to the first, and comparing the radical parts gives $\nu_2(\rho)=k$. But $\nu_2(\rho)=\pm1$ because $\rho$ is self-dual. A restriction/adjunction lemma and a finite type computation force the lifting hypothesis for every odd prime $p\le47$ and odd $k\in\{3,\dots,11\}$. The chain excludes none of the 30 prime controls at $k=1,2$. For $k=2$ the odd-exponent step is unavailable, as it must be, since $R(C_3,6)$ exists. The same session gave a conditional exclusion of $R(C_4,12)$: $\operatorname{Norm}(D)=640$, and the forced moments need at least 64 roots of unity while only 62 are available. It also pruned $R(C_6,18)$ to 42 central-fermion inventories. *Premise audit* (main workflow, 2026-09-29). The cited theorems were checked against primary texts and say what the arguments use:

- the induced unit: for spherical $\mathcal C$, the summands of $I(\mathbf 1)$ are the objects $A_E$, one for each $E\in\mathrm{Irr}(K(\mathcal C))$, with $[I(\mathbf 1):A_E]=\dim E$ and $\dim A_E=\dim\mathcal C/f_E$ (Ostrik, arXiv:1309.4822, Thm 2.13);
- indicators: $\nu_n(V)=(\dim\mathcal C)^{-1}\operatorname{ptr}(\theta^n_{K(V)})$ for spherical $\mathcal C$ (Ng–Schauenburg, arXiv:math/0601012, Thm 4.1 and eq. (4.3)); the FS exponent equals the order of the twist of $Z(\mathcal C)$ (their Thm 5.5);
- the Galois action on twists: $\theta_{\hat\sigma(i)}/\sigma^2(\theta_i)=\zeta/\sigma^2(\zeta)$, where $\zeta$ is a sixth root of the anomaly (Dong–Lin–Ng, arXiv:1201.6644, Prop. 4.7). The centre has anomaly $1$, so $\sigma^2(\theta_i)=\theta_{\hat\sigma(i)}$;
- the Cauchy theorem: the primes dividing $\dim Z(\mathcal C)$ and $\operatorname{ord}(T)$ coincide (Bruillard–Ng–Rowell–Wang, arXiv:1310.7050, as stated in its abstract).

What remains unrefereed is the derivations built on these theorems: the central inventories, the moment formulas and the lifting lemma. Sessions 33, 35 and 37 replayed them with independent exact implementations. The chain excludes none of the categorified controls, but no specialist has reviewed it. For odd $k$ this chain is superseded by Theorem 4.4, which needs no lifting or inventory. The exclusion of $R(C_4,12)$ remains conditional on the unrefereed inventory derivation, so $C_4$ stays **open** in the table. Evidence: session 37, `method-experiments/odd-prime-galois-closure/v0001/experiments/0001`.

The tqft-mult-30 ledger (`budget-near-obstructions`) reaches the same list of remaining groups for $|G|\le8$: $C_4,C_5,C_2\times C_3,C_7,C_8,C_4\times C_2$. Beyond these near-groups, the non-pointed $\mathcal D$ with $\kappa=3N$ are also open predictions. The first are $R(\mathrm{Rep}\,S_3,18)$ (T3.20(d)), $R(K(\mathrm{Rep}\,D_4),24)$, which is shared by $\mathrm{Rep}\,D_4$, $\mathrm{Rep}\,Q_8$ and Kac–Paljutkin, and $R(K(\mathrm{Rep}\,D_5),30)$ (§7).

---

### 4.4 Odd-order groups with odd $k$

> **Theorem 4.4** (campaign session 39; proof checked line by line in the main workflow; algebraic core Lean-checked; not externally refereed). Let $G$ be a finite group of odd order $n$ and let $k\ge3$ be odd. No pseudo-unitary fusion category over $\mathbb C$ has the near-group fusion ring $R(G,kn)$.

*Proof.* Use the canonical spherical structure. Put $d=\mathrm{FPdim}\,\rho$, a root of $x^2=n+nk\,x$; its conjugate is $d'=nk-d=-n/d$. The global dimension is $D=n+d^2=2n+nkd$, with $DD'=n^2(nk^2+4)$. For a simple object $Z$ of the modular category $Z(\mathcal C)$, write $F(Z)=\sum_g u_{Z,g}\,g+b_Z\,\rho$, put $a_Z=\sum_gu_{Z,g}$ (so $\dim Z=a_Z+b_Zd$), and put
$$A_j=\sum_Za_Z^2\theta_Z^j,\qquad B_j=\sum_Za_Zb_Z\theta_Z^j,\qquad C_j=\sum_Zb_Z^2\theta_Z^j .$$

1. **Indicator equations.** By the Ng–Schauenburg formula $\nu_j(V)=D^{-1}\sum_Z\theta_Z^j\dim Z\,[F(Z):V]$ (arXiv:math/0601012, Thm 4.1 and (4.3)),
$$A_j+dB_j=D\sum_g\nu_j(g),\qquad B_j+dC_j=D\,\nu_j(\rho).$$
2. **Invertibles.** $\nu_1(V)=\dim\mathrm{Hom}(\mathbf 1,V)$. Since $n$ is odd, $\mathbf 1$ is the only self-dual invertible, so $\sum_g\nu_1(g)=\sum_g\nu_2(g)=1$. Also $\nu_1(\rho)=0$.
3. **Odd exponent.** $DD'$ is odd, so no prime above $2$ divides $D$. By the Cauchy theorem (Bruillard–Ng–Rowell–Wang, arXiv:1310.7050), the twist exponent $N$ of $Z(\mathcal C)$ is odd.
4. **The Galois automorphism $\sigma_2$.** Write $n(nk^2+4)=c^2s$ with $s$ squarefree. Since $n$ and $k$ are odd, $n(nk^2+4)\equiv5\pmod8$, hence $s\equiv5\pmod8$. Let $M=\mathrm{lcm}(N,|s|)$, which is odd. The automorphism $\sigma_2:\zeta_M\mapsto\zeta_M^2$ squares every twist. On $\mathbb Q(\sqrt s)$ it acts as the Frobenius at $2$, which is non-trivial because $2$ is inert there. So $\sigma_2(d)=d'$ and $\sigma_2(D)=D'$. Because $a_Z,b_Z\in\mathbb Z$, $\sigma_2$ maps $(A_1,B_1,C_1)$ to $(A_2,B_2,C_2)$.
5. **Elimination.** Apply $\sigma_2$ to $A_1+dB_1=D$ to get $A_2+d'B_2=D'$. Subtract this from $A_2+dB_2=D$: $(d-d')B_2=D-D'=nk(d-d')$, so $B_2=nk$, and then $B_1=\sigma_2^{-1}(nk)=nk$. From $B_1+dC_1=0$, $C_1=-nk/d=kd'$, so $C_2=\sigma_2(C_1)=kd$.
6. **Conclusion.** $D\,\nu_2(\rho)=B_2+dC_2=nk+kd^2=kD$, so $\nu_2(\rho)=k$. But $\rho$ is self-dual, so $\nu_2(\rho)=\pm1$. Hence $k=1$. $\square$

*Remarks.*
- **Scope.** The proof uses neither cyclicity nor primality, nor any central-lifting or inventory computation. It therefore replaces the finite-grid arguments of sessions 33, 35 and 37 for odd $k$. It also extends beyond pseudo-unitary categories, to any spherical structure; this extension was checked in-house. In a spherical structure $\dim g=\pm1$ and $\dim(g)^n=1$ with $n$ odd, so $\dim g=1$. Then $\dim\rho\in\{d,d'\}$, and the argument is symmetric in $d\leftrightarrow d'$.
- **Consistency with known cases.** $k=1$ gives $\nu_2(\rho)=1$ (the $m=n$ families exist). $n=1$ recovers Ostrik's rank-2 exclusion of $X^2=\mathbf 1+kX$ for odd $k\ge3$. $G=C_3$, $k=3$ agrees with Larson, and $G=C_7$, odd $k$ agrees with Schopieray Prop 4.4. The known $\mathbb Z_3{+}6$ has $k=2$ and is untouched: for even $k$ the norm $n^2(nk^2+4)$ is even and step 3 fails.
- **New cases.** It settles every odd $k$ for odd-order groups, e.g. $R(C_5,15)$, $R(C_5,25)$ and $R(C_3\times C_3,27)$, for pseudo-unitary (indeed spherical) categories.
- **Lean.** Steps 5–6, the elimination from the indicator equations to $k=1$, are machine-checked as `nearGroup_indicator_core` and `nearGroup_k_eq_one_of_indicator`, with steps 1–4 as hypotheses (§11.3). Step 4, the number theory ($\sigma_2(\sqrt s)=-\sqrt s$ for squarefree $s\equiv5\pmod 8$ with $s\mid M$, $M$ odd, $\sigma_2(\zeta_M)=\zeta_M^2$), is machine-checked as `cyclotomic_two_neg` (2026-09-29, by prime Gauss sums). The assembly of the whole argument from the Ng–Schauenburg formula and the other categorical inputs, carried as named hypotheses, is `NearIntegralIndicatorData.kappa_eq_N` and `nearGroup_k_eq_one` in `NearIntegralIndicator.lean` (§11.5, item 10): every input is a field of `NearIntegralIndicatorData` (the fields include the parity and numerical setup) and, for `nearGroup_k_eq_one`, the relation $\kappa=Nk$. Since 2026-09-29 (late) the statement also exists **for a spherical fusion realization**: `CentreData.kappa_eq_N` and `CentreData.k_eq_one` (`SphericalBridge.lean`, §11.5 item 15) start from a `SphericalRealization`, assume the rank-one and parity hypotheses, derive the ring-side quantities from the category (dimension character, non-vanishing, absorption), and take the Drinfeld-centre inputs collected in `CentreData` as supplied data whose existence is not formalized. The fields are a numerical interface to those inputs (some are the literature statements, some their numerical consequences, some auxiliary choices; see §11.5 item 10). With `d` read as $\mathrm{FPdim}\,\rho$ they cover the pseudo-unitary case; with `d=\dim\rho$ and $\dim c=d_c$ (from $c\rho=d_c\rho$ and $\dim\rho\neq0$) they cover every spherical structure, for either root $d$.
- **Validation.** On the real centres of $C_3{+}3$ and $C_5{+}5$, computed from Izumi's Cuntz data, session 38 found $\nu_2(\rho)=1=k$, as the elimination predicts. For $C_3{+}6$ it found $\nu_2(\rho)=1\ne k=2$, consistent with that centre's even twist exponent 12.
- **Novelty.** Our literature scan (§8) did not find this argument, but it is short and uses standard tools; specialists may know it.

**Corollary 4.5 (rank-one extensions; main-workflow generalization of Theorem 4.4; Lean-checked from the named inputs of §11.5 item 10; not refereed).** Let $\mathcal C$ be a spherical fusion category whose Grothendieck ring is a rank-one extension $R(K,\kappa)$ (§3). Here $K$ is an integral fusion ring with $N=\mathrm{FPdim}\,K$, $c\rho=\rho c=d_c\rho$ and $\rho^2=\sum_{c\in K}d_c\,c+\kappa\rho$. If $N$ and $\kappa$ are both odd, then $\nu_2(\rho)=\kappa/N$, and hence $\kappa=N$.

The simples of $K$ span an integral fusion subcategory of odd dimension $N$. By Ng–Schauenburg (arXiv:math/0601012, Cor. 8.2(ii)), an integral spherical fusion category with a nontrivial self-dual simple has even dimension. So $\mathbf 1$ is the only self-dual simple in $K$, and $\sum_{c\in K}d_c\,\nu_2(c)=1$. Integral fusion categories are pseudo-unitary, and self-duality depends only on the ring, so this holds for any spherical structure on $\mathcal C$.

*Proof.* Repeat the proof of Theorem 4.4 with $n$ replaced by $N$, $nk$ by $\kappa$ and $a_Z$ by $\sum_{c\in K}d_c[F(Z):c]$. For a general spherical structure write $x=\dim\rho\neq0$; then $c\rho=d_c\rho$ gives $\dim(c)\,x=d_c\,x$, so $\dim c=d_c$, $x^2=N+\kappa x$ and $\dim Z=\sum_cd_c[F(Z):c]+x[F(Z):\rho]$, and the argument below is unchanged with $d=x$ (either root). Summing the Ng–Schauenburg formula with weights $d_c$ gives $A_j+dB_j=D\sum_cd_c\nu_j(c)$. The norm $DD'=N(4N+\kappa^2)$ is odd, and $\kappa^2+4N\equiv5\pmod8$. Elimination gives $B_1=B_2=\kappa$, $NC_1=\kappa d'$ and $NC_2=\kappa d$, so $N\nu_2(\rho)=\kappa$. $\square$

The corollary does not use the Dong–Schopieray divisibility $N\mid\kappa$. For near-groups with $n$ odd it gives $m=n$ for every odd $m$, in agreement with Nikshych–Ostrik Thm A.6 (irrational near-groups have $n\mid m$). For the conjecture, it shows that **no spherical fusion category categorifies a violator $R(K,M)$ with $\mathrm{FPdim}\,K$ and $M$ both odd**, because a violator has $M\ge3N-\operatorname{rank}K+1>N$. What remains for rank-one extensions is even $N$, or even $\kappa$. The algebraic core is Lean-checked as `nearIntegral_indicator_core` and `nearIntegral_kappa_eq_of_indicator`.

*The even-parity case: square moments* (session 40; identities checked in-house; certificates proved exactly for all orders and refereed on 2026-09-29, see *Tail bound and exact certificates* below). Let $\mathcal C$ be spherical with ring $R(K,\kappa)$ and $\Delta=\kappa^2+4N$ not a square. Put $x=\dim\rho$, $x'=\kappa-x$ and $t_j=\sum_{c\in K}d_c\nu_j(c)$.

Choose a Galois automorphism $\sigma_u$ ($\zeta\mapsto\zeta^u$) that exchanges $x$ and $x'$. Apply it to the aggregate equation at index $j$ and subtract the equation at index $uj$, using $\sigma_u(t_j)=t_{uj}$, which holds by the Galois symmetry of the integral subcategory. This gives, for every $j$ and with no parity assumption,
$$B_j=\kappa\,t_j,\qquad A_j=2N\,t_j .$$
The induced unit contains $V$ with $F(V)=\mathbf 1+k\rho$, where $k=\kappa/N\in\mathbb Z$. Complete the square with weights $w_Z=(b_Z-ka_Z/2)^2\ge0$ and remove the two twist-one summands $\mathbf 1,V$ of $I(\mathbf 1)$. Then
$$P_j:=\sum_{Z\ne\mathbf 1,V}w_Z\theta_Z^j=(x-x')\bigl(\nu_j(\rho)-kt_j/2\bigr)-k^2/2,\qquad \sum_{Z\ne\mathbf 1,V}w_Z=W=2N+\tfrac{(N^2-1)k^2}{2}.$$
In the odd case ($t_1=t_2=1$) this reproduces $\nu_2(\rho)=k$. In general it is a moment problem: nonnegative rational weights of total mass $W$ on roots of unity must realize the forced $P_1,P_2$.

Session 40 found exact dual certificates, trace bounds valid for roots of unity of every conductor. Each shows that the mass needed exceeds $W$ for:
- $R(C_5,20)$: $203>202$;
- $R(C_7,28)$: $680>398$;
- $R(C_4,12)$: $251/2>151/2$;
- $R(C_4,16)$: $192>128$;
- $R(C_6,18)$ and $R(\mathrm{Rep}\,S_3,18)$: $345/2>339/2$;
- $R(C_2\times C_2,12)$: $443/2>151/2$.

The controls $R(C_3,6)$ ($16\le22$), $R(C_2,2)$, Fibonacci and $R(C_n,n)$ for $n\le7$ survive. The known exclusions $R(C_3,12)$, $R(C_1,2)$ and $R(C_1,4)$ are recovered. The main workflow re-derived $B_j$, $A_j$, $P_j$ and $W$.

*Independent checks of the certificates.*
- **Session 42 (adversarial referee).** Confirmed steps 1–4. Found that the $\mathbb Q(\sqrt{10})$ functional behind the $R(C_4,12)$ and $R(C_2\times C_2,12)$ bounds exceeds 1 at a primitive cube root of unity ($3/2$; checked by hand in-house). Repaired it, and re-derived every other certificate for all conductors.
- **Main workflow (third implementation).** After averaging over $\mathbb Q(\sqrt s)$-Galois orbits, the moment problem for $j=1,2$ becomes an exact four-row linear program over orbits of roots of unity. It was solved over all orders $\le3400$, for both roots $x$, both signs of $\nu_2(\rho)$ and every admissible $t_2$. The dual functionals were then checked to be $\le1$ on every orbit of order $\le5000$ (script `lp_all_main_workflow_check.py` in the campaign scratch directory).

| Ring | min mass (LP; dual value) | $W$ |
|---|---|---|
| $R(C_4,12)$, $R(C_2\times C_2,12)$ | $89$ | $151/2$ |
| $R(C_4,16)$ | $134$ | $128$ |
| $R(C_5,20)$ | $203$ | $202$ |
| $R(C_6,18)$, $R(\mathrm{Rep}\,S_3,18)$ | $575/2$ | $339/2$ |
| $R(C_7,28)$ | $1022$ | $398$ |
| $R(C_3,12)$ (Larson) | $158$ | $70$ |
| $R(C_1,2)$ (Ostrik) | $8$ | $2$ |
| controls: Fibonacci, $R(C_3,3)$, $R(C_5,5)$, $R(C_3,6)$, $R(C_2,2)$ | $2,8,7,16,4$ | $2,10,22,22,11/2$ (all survive) |

For $R(C_4,12)$ the weakest branch ($t_2=0$) needs 89. Session 42's figure of 121 is the $t_2=2$ branch. For Fibonacci the minimum equals $W$ exactly, as the real centre data require. A first run of the main-workflow LP had a bug: squaring moves an odd-order orbit by the character value at 2. That run "excluded" Fibonacci and $R(C_3,3)$; the controls caught it before anything was recorded.

*Tail bound and exact certificates (2026-09-29; gpt-6-astra referee, constants and certificates re-derived and checked exactly in the main workflow).* Fix $F=\mathbb Q(\sqrt s)\subset\mathbb R$ with $\sqrt s>0$, $\delta=\operatorname{disc}F$ ($=s$ if $s\equiv1\pmod 4$, else $4s$), $h=\sqrt{\delta/s}\in\{1,2\}$, $H=\varphi(\delta)$, and let $\chi_\delta$ be the primitive quadratic character of conductor $\delta$. The weights $w_\xi$ are rational, so the moment equations may be averaged over $\mathrm{Gal}(L/F)$ for one cyclotomic field $L\supset F$ containing all supported roots; a root $\xi=\zeta_m^u$ of order $m$ averages to $a(\xi)+b(\xi)\sqrt s$ with
$$a(\xi)=\frac{\mu(m)}{\varphi(m)},\qquad b(\xi)=\begin{cases}0,&\delta\nmid m,\\ \dfrac{h\,\chi_\delta(u)\,\mu(q)\,\chi_\delta(q)}{\varphi(m)},& m=\delta q,\end{cases}$$
by the induced Gauss-sum evaluation $\sum_{(a,m)=1}\chi_\delta(a)\zeta_m^a=\mu(q)\chi_\delta(q)\sqrt\delta$. For $\xi^2$ the order is $m/\gcd(m,2)$ and, for odd $m$, the label $\chi_\delta(u)$ becomes $\chi_\delta(2u)$ (the sign rule that the first LP run missed). Hence $|a|\le1/\varphi(m)$, $|b|\le h/\varphi(m)$, and a nonzero $b$ requires $m=\delta q$ with $q$ squarefree and coprime to $\delta$, so $|b|=h/(H\varphi(q))$. A dual certificate $y\in\mathbb Q^4$ with $f_y(\xi)=y\cdot(a_1,b_1,a_2,b_2)\le1$ for every root of unity and $y\cdot(P_1,P_2)>W$ refutes the moment problem by weak duality (no strong duality or rationality of $y$ is needed).

*Tail.* With $S\ge\|y\|_1$, the elementary bound $\varphi(m)\ge8(m/30)^{7/8}$ (the factor $p^{a/8}(1-1/p)$ is $\ge1$ for $p\ge7$; the product of the three exceptional factors at $p=2,3,5$ is $8/30^{7/8}$; checked for $m\le12{,}000$ in-house) gives $\varphi(m)\ge S$ for $m\ge M_S:=\lceil30(S/8)^{8/7}\rceil$. Let $\mathcal Q=\{q\ \text{squarefree},\ (q,\delta)=1,\ \varphi(q)<hS/H\}$ (here always $\subseteq\{1,2,3\}$). Then for every $\xi$ of order $n>N_0:=\max(2M_S,\,2\delta\max\mathcal Q)$ each coordinate has absolute value $\le1/S$, so $|f_y(\xi)|\le1$. The cutoffs are

| ring(s) | $(s,\delta,H,h)$ | $S$ | $M_S$ | $\mathcal Q$ | $N_0$ |
|---|---|---|---|---|---|
| $R(C_4,12)$, $R(C_2^2,12)$ | $(10,40,16,2)$ | $18$ | $76$ | $\{1,3\}$ | $240$ |
| $R(C_4,16)$ | $(17,17,16,1)$ | $19$ | $81$ | $\{1,2\}$ | $162$ |
| $R(C_5,20)$ | $(105,105,48,1)$ | $51$ | $250$ | $\{1,2\}$ | $500$ |
| $R(C_6,18)$, $R(\mathrm{Rep}\,S_3,18)$ | $(87,348,112,2)$ | $227/2$ | $622$ | $\{1\}$ | $1244$ |
| $R(C_7,28)$ | $(203,812,336,2)$ | $675/2$ | $2161$ | $\{1,3\}$ | $4872$ |
| $R(C_3,12)$, $R(C_1,2)$ | $(39,156,48,2)$, $(2,8,4,2)$ | $99/2$, $6$ | $241$, $22$ | $\{1\}$, $\{1,3\}$ | $482$, $48$ |

Every $N_0\le4872$, so the finite check below covers all remaining orders.

*Certificates.* Write $\kappa=Nk$, $\Delta=c^2s$, $x-x'=\eta c\sqrt s$ ($\eta=\pm1$), $\nu=\nu_2(\rho)=\pm1$, $t=t_2$, $v=\nu-kt/2$; then $(P_1,P_2)$ has coordinates $p=(-k^2/2,\,-\eta ck/2,\,-k^2/2,\,\eta cv)$. For $\eta=-1$ negate the second and fourth entries of $y$. With $e_\delta=1$ if $\delta\equiv4\pmod 8$ and $0$ if $8\mid\delta$, the certificates are
$$E_\delta^{\sigma}=\bigl(-\tfrac32,\,-\tfrac{H-e_\delta}2,\,-\tfrac12,\,\tfrac{\sigma H}2\bigr),\quad A_\delta=\bigl(-\tfrac32,\,-H+\tfrac12,\,-\tfrac12,\,\tfrac32\bigr),\quad B_\delta=\bigl(-\tfrac32,\,\tfrac32,\,-\tfrac12,\,-H+\tfrac12\bigr),\quad Z_\delta=(0,0,0,-H),$$
used as $E^{\sigma(v)}_\delta$ ($\sigma(v)v=|v|$) for $R(C_4,12)$, $R(C_2^2,12)$, $R(C_6,18)$, $R(\mathrm{Rep}\,S_3,18)$; $E^{-1}_\delta$ for $R(C_7,28)$, $R(C_3,12)$, $R(C_1,2)$; $A_{17}$ ($t=0$) and $Z_{17}$ ($t=2$) for $R(C_4,16)$; $A_{105}$ ($\nu=1$) and $B_{105}$ ($\nu=-1$) for $R(C_5,20)$. The referee proved $f\le1$ at every order for each of these by hand (the rational part is $\le1$ always; a nonzero quadratic part occurs only at $m\in\{\delta r,2\delta r,4\delta r\}$ with $r$ odd squarefree coprime to $\delta$, where the bound is explicit), and their least dual values over all branches $(\eta,\nu,t)$ are the "min mass" column of the table above: $89,134,203,575/2,1022$ against $W=151/2,128,202,339/2,398$ ($158>70$ and $8>2$ for the known exclusions). The main workflow re-checked all of this with exact rational arithmetic (`exact_certificates_check.py` in the campaign scratch directory, 2026-09-29): for every certificate vector used, $f_y(\xi)\le1$ on every orbit of order $n\le12{,}000$ (maximum exactly $1$); every dual value exceeds $W$; every $N_0\le12{,}000$; and the $\varphi$ bound holds for $m\le12{,}000$. The controls get no refutation from this family, as required (for Fibonacci the family is not even dual-feasible). The earlier floating-point LP checker is superseded for the certificate check; its "min mass" values are the same dual values, and the referee reconstructed matching exact primal solutions.

*Categorical reduction, made explicit by the referee.* (i) $\dim c=d_c$ for $c\in K$ from $c\rho=d_c\rho$ and $\dim\rho\ne0$, so $\dim\mathcal C=2N+\kappa x$. (ii) The equivariance $\sigma_u(t_j)=t_{uj}$ follows from the indicator formula of the integral subcategory itself, $t_j=\frac1N\sum_{Y\in\mathrm{Irr}\,Z(\mathcal D)}(\dim Y)^2\theta_Y^j$ with integer $\dim Y$; it is not a Galois rule for individual indicators. (iii) $V\subset I(\mathbf 1)$ with $F(V)=\mathbf 1+k\rho$, $k=\kappa/N\in\mathbb Z$, comes from Ostrik's induced-unit theorem, irrationality of $x$ and positivity; $\mathbf 1$ and $V$ have twist one. (iv) $(A_0,B_0,C_0)=(2N^2,N\kappa,2N+\kappa^2)$ from $FI(R)=2NR+N\kappa\rho$, $FI(\rho)=\kappa R+(2N+\kappa^2)\rho$ with $R=\sum_cd_cc$. (v) The branch sets $t_2\in\{0,2\}$ ($C_4,C_6,C_2$), $\{-2,0,2,4\}$ ($C_2^2$, $\mathrm{Rep}\,S_3$), $\{1\}$ ($C_1,C_3,C_5,C_7$) cover every assignment of $\nu_2\in\{0,\pm1\}$ to the simples of $K$.

**Status.** With the tail bound and the exact certificates, the exclusions of $R(C_4,12)$, $R(C_2\times C_2,12)$, $R(C_4,16)$, $R(C_5,20)$, $R(C_6,18)$, $R(\mathrm{Rep}\,S_3,18)$ and $R(C_7,28)$ as spherical fusion categories are proved, and **MB holds for all spherical fusion categories with $M\le15$ (T3.20(c))**, subject to a human specialist's reading of the categorical reduction (i)–(v), which has been checked in-house and by the gpt-6-astra referee but not by a human. The certificates are not formalized in Lean (§11.5, item 11). Evidence: session 40, `method-experiments/square-moment-independent-audit/v0002/experiments/0002`; the referee report and `exact_certificates_check.out` in the campaign scratch directory.

*Even $k$ and even $|G|$* (session 39, proposer-level, not checked in-house). A coupled quadratic-trace bound over all conductors gives proposed contradictions in every retained inventory branch for $R(C_3,12)$ (Larson-excluded, a consistency check), $R(C_5,20)$ (weighted root mass $203>202$), $R(C_7,28)$, $R(C_4,16)$ and $R(C_6,18)$ (both the full-$C_6$ and the 42 central-fermion branches). $R(C_3,6)$ survives, as it must, and $R(C_5,10)$ is unresolved. These rest on the inventory computations, which are not refereed. Evidence: session 39, `method-experiments/independent-moment-proof-audit/v0001/experiments/0003`.

## 5. Companion conjecture: the braided dimension gap

### 5.1 Statement

> **Braided dimension gap conjecture (BG).** Let $\mathcal C$ be a braided fusion category over $\mathbb C$ and let $X\ne\mathbf 1$ be a self-dual simple object with self-multiplicity $m:=N_{XX}^X\ge2$. Then
> $$d_X\;\ge\;m+1 .$$

At ring level only $d_X>m$ holds: $d_X^2\ge1+m\,d_X$ because $X^2\ni\mathbf 1$ once and $X$ with multiplicity $m$ (compare $N_{ab}^c\le\min(d_a,d_b,d_c)$, Liu–Palcoux–Wu Prop. 8.1(3) and Etingof–Nikshych–Ostrik arXiv:2102.13239 Prop. 2.1(iii)). BG was drawn as a card in campaign session 31 (deck E, "laws"). It is open.

Both hypotheses are needed.

- **Braiding.** The near-group $\mathbb Z_3{+}6$ is a fusion category with $m=6$ and $d_X=3+2\sqrt3<7$. It admits no braiding: by Thornton (arXiv:1102.4640, Prop. 1.4 and Thm 1.5), a braided near-group with $|G|\ge2$ has $m\le|G|-1$.
- **$m\ge2$.** Fibonacci and Yang–Lee have $m=1$ and $d=(1+\sqrt5)/2<2$.

As with MB, $d_X$ is the FP dimension, so Galois conjugates share the statement.

**Equivalent local form.** Write $X^2=\sum_{u\in H}u+mX+\sum_Y n_YY$, where $H$ is the set of invertible constituents (each of multiplicity one, since $N_{XX}^u=N_{Xu}^X$ and $Xu$ is simple), $h=|H|\ge1$, and $R_X:=\sum_Yn_Yd_Y$ runs over the non-invertible constituents $Y\ne X$. Then $d_X^2=m\,d_X+h+R_X$. The function $t\mapsto t^2-mt$ is increasing on $(m/2,\infty)$, which contains $d_X$ and $m+1$, and equals $m+1$ at $t=m+1$. Hence
$$d_X\ge m+1\iff h+R_X\ge m+1 .$$
A violation needs a non-integral $d_X\in(m,m+1)$ with few and small other constituents: $h\le m$ and $R_X<m+1-h$.

### 5.2 Known cases

1. **Weakly integral categories (braided or not).** By Gelaki–Nikshych (arXiv:math/0610726, Thm 3.10) a based ring with $\mathrm{FPdim}\in\mathbb Z$ has a faithful grading by an elementary abelian 2-group whose trivial component $R(1)$ has integer dimensions, and its proof shows $R_{\mathrm{ad}}\subset R(1)$. Since $X\subset X\otimes X$, $X$ lies in $R(1)$, so $d_X\in\mathbb Z$, and $d_X>m$ gives $d_X\ge m+1$.
2. **Braided near-groups: equality.** Thornton (arXiv:1102.4640, Prop. 1.4 and Thm 1.5; thesis Prop. III.3.5 and Thm III.4.6) classifies braided near-group categories with $m\ge1$; Siehler (arXiv:math/0011037, Thm 1.2) treats $m=0$. Every braided near-group with $m\ge2$ has $m=|G|-1$ and $d_X=|G|=m+1$. These are the unique non-symmetric category with fusion rule $(\mathbb Z/3,2)$ ($m=2$, $d=3$, the fusion rules of $\mathrm{Rep}(A_4)$) and the symmetric $\mathrm{Rep}(\mathbb F_q\rtimes\mathbb F_q^\times)$ for prime powers $q\ge4$ ($m=q-2$, $d=q-1$). BG holds with equality on every braided near-group with $m\ge2$.
3. **Equal dimensions.** Suppose all non-invertible simples have one dimension $d$. If $d\in\mathbb Z$ or $d^2\in\mathbb Z$ the category is weakly integral (case 1). Otherwise Schopieray (arXiv:2208.07319, Lemma 2.6, a ring-level result) shows it is a generalized near-group with $\mathrm{FPdim}\notin\mathbb Z$. Schopieray, *Irrational braided generalized near-groups* (Canad. Math. Bull. 2023, arXiv:2212.14009, Thm 1), then gives $\mathcal C\simeq\mathcal C_{\mathrm{ad}}\boxtimes\mathcal P$ with $\mathcal P$ braided pointed and $\mathcal C_{\mathrm{ad}}$ of type $\mathcal C(\mathfrak{sl}_2,5,q)_{\mathrm{ad}}$ (Fibonacci/Yang–Lee) or $\mathcal C(\mathfrak{sl}_2,8,q)_{\mathrm{ad}}$ ($SU(2)_6$ even part, $d=1+\sqrt2$). There every self-dual simple has $N_{XX}^X\le1$, and $X\boxtimes g$ lies in its own square only for $g=\mathbf 1$. So BG holds vacuously. The session-31 report reached the same reduction and is now only corroboration.
4. **Small rank.** Ostrik's rank-2 theorem (arXiv:math/0203255, Lemma 2.3 and Thm 2.1) excludes $X^2=\mathbf 1+nX$ for $n\ge2$ in every fusion category. Its proof uses the braid-eigenvalue method of §5.6, and it settles BG's extreme configuration $h=1$, $R_X=0$. Ostrik's pre-modular rank-3 classification (arXiv:math/0503564, Thm 3.5) shows every rank-3 ribbon category has $N_{XX}^X\le1$; the Remark there notes that the $\mathbb Z_2{+}2$ category ($m=2$, $d=1+\sqrt3<3$) admits no ribbon structure. Bruillard's rank-4 premodular analysis (arXiv:1204.4836, Prop. 4.5 and Thm 4.11) contains a case with Müger centre $\mathrm{Rep}(\mathbb Z/3)$ forcing $N_{33}^3=2$ and $d_3=3$, again equality.

5. **Pseudo-unitary braided categories with even $m$** (campaign session 34, run `tqft-mult-34-20260928-224720`; the proof below was checked in the main workflow but has not been refereed).

> **Proposition 5.3 (braid-trace bound).** Let $\mathcal C$ be a braided fusion category with a ribbon structure whose categorical dimensions equal the FP dimensions, for example the canonical ribbon structure of a pseudo-unitary braided category. Let $X\ne\mathbf 1$ be self-dual with $m=N_{XX}^X\ge2$. On $\mathrm{Hom}(X,X\otimes X)$ the braiding $c_{X,X}$ has eigenvalues $\pm\rho$ with $\rho^2=\theta_X^{-1}$, of multiplicities $m_\pm$. Put $s=m_+-m_-$. Then
> $$d_X\;\ge\;m+\bigl|\,|s|-1\,\bigr| .$$

*Proof.* On each channel $\mathrm{Hom}(Z,X\otimes X)$ balancing gives $c_{X,X}^2=\theta_Z\theta_X^{-2}$, so $c_{X,X}$ is diagonalizable there with eigenvalues $\pm\theta_Z^{1/2}\theta_X^{-1}$. These have modulus $1$, because the twists of a ribbon fusion category are roots of unity. Take the categorical trace of $c_{X,X}$ over $X\otimes X$ channel by channel:
$$\theta_X\,d_X=\operatorname{tr}(c_{X,X})=\sum_Z d_Z\operatorname{Tr}\bigl(c_{X,X}|_{\mathrm{Hom}(Z,X\otimes X)}\bigr)=s\rho\,d_X+E,\qquad |E|\le\sum_{Z\ne X}N_{XX}^Z d_Z=d_X(d_X-m).$$
The bound on $E$ uses $d_Z>0$. Dividing by $d_X$ gives $d_X-m\ge|\theta_X-s\rho|\ge\bigl||s|-1\bigr|$. $\square$

*Consequences* (same hypotheses):
- if $m$ is even then $s$ is even, so BG holds;
- a scalar self-channel braid ($m_-=0$ or $m_+=0$) gives $d_X\ge2m-1$;
- $|s|\ge3$ gives $d_X\ge m+2$, which is the side question of §5.3 in that sector;
- for $|s|=1$, $|\theta_X-s\rho|=|w\mp1|$ with $w^2=\theta_X^3$, so BG also holds when $\theta_X^3=-1$ or $\theta_X^3$ is a primitive cube root of unity.

A pseudo-unitary counterexample therefore needs odd $m\ge3$ and $|s|=1$. The bound is attained by $\mathrm{Rep}(A_4)$: $m=2$, $s=0$ (one copy of $X$ in $\mathrm{Sym}^2X$, one in $\Lambda^2X$), $d_X=3$. The positivity hypothesis is essential to the proof. The session's Fibonacci/Galois control shows that the trace identity with categorical dimensions does not survive substituting FP dimensions. Non-pseudo-unitary braided categories, and braided categories without a pivotal structure, are not covered. By the proof of T5.1, which uses only the maximizer, MB follows for pseudo-unitary braided categories whose maximal multiplicity $M$ is even. This is weaker than T3.20(a) but does not use Dong–Schopieray.

*The remaining sector is not empty* (session 36). $\mathrm{Rep}(\mathbb F_q\rtimes\mathbb F_q^\times)$ for odd $q$ has $m=q-2$, $s=1$ and $d_X=q-1=m+1$, so odd $m$ with $|s|=1$ contains categories attaining BG with equality. Session 36 also gave a proposer-level argument, not re-derived here, that $m=3$ and $\theta_X=1$ force $d_X\ge4$. Session 41 extended this for $m=3$ (proposer-level). $d_X\ge4$ holds whenever $[\mathbb Q(d_X):\mathbb Q]\le2$, or the generated rank is $\le6$, or $\theta_X^3=1$. A violation with $m=3$ would need the shape $X^2=\mathbf 1+3X+Y$ with $Y$ self-dual and $\varphi\le d_Y<3$, a dimension field of degree $\ge3$, generated rank $\ge7$ and $\theta_X^3\ne1$.

*Galois form* (session 36; checked in-house). The positivity hypothesis can be weakened. For any ribbon fusion category and any field automorphism $\sigma$, applying $\sigma$ to the trace identity gives
$$d_X(d_X-m)\ \ge\ |\sigma(q_X)|\,\bigl|\sigma(\theta_X)-s\,\sigma(\rho)\bigr| .$$
Here $q_X$ is the categorical dimension. The proof uses two facts: conjugated dimensions are characters of the fusion ring, so $|\sigma(q_Z)|\le d_Z$, and conjugated twists are roots of unity. So if some conjugate of $q_X$ has modulus $d_X$, the conclusion of Proposition 5.3 holds for that $X$, even if the category is not pseudo-unitary.

The open content of BG is therefore **braided categories that are not weakly integral and not generalized near-groups; for ribbon categories, of rank at least 4; for pseudo-unitary braided categories, odd $m\ge3$ with $|s|=1$**.

### 5.3 Evidence

Session 31 (run `tqft-mult-31-20260928-174926`) scanned 136 self-channels with $N_{XX}^X\ge2$, 119 of them non-integral, and found no failure. An independent referee then ran its own Freudenthal/Kac–Walton implementation, cross-checked against the hunt data, over:

- standard $\mathcal C(\mathfrak g,k)$: $A_1$ to $k=40$, $A_2$ to 21, $A_3$ to 12, $A_4$ to 7, $A_5$ to 5, $A_6$ to 4, $A_7,A_8$ to 3; $B_3$ to 7, $B_4$ to 4, $B_5,B_6$ to 3, $B_7$ to 2; $C_2$ to 12, $C_3$ to 7, $C_4$ to 4, $C_5$ to 3, $C_6$ to 2; $D_4$ to 6, $D_5$ to 5, $D_6,D_7$ to 3, $D_8$ to 2; $G_2$ to 14; $F_4$ to 5; $E_6$ to 4; $E_7,E_8$ to 3;
- non-unitary short-root categories $\mathcal C(\mathfrak g,l)$ with lacing $\nmid l$, using FP dimensions ($B_2$ to $l=35$, $B_3,C_3,F_4$ to 21, $B_4$ to 17, $C_4$ to 15, $G_2$ to 29), minimum slack $2.411$;
- de-equivariantizations by every bosonic simple-current subgroup with at most three generators, with every low-slack fixed point resolved individually;
- the centre of the Haagerup–Izumi categories from the Evans–Gannon $S$-matrix ($\nu=3,5,7,9$, all $\omega$). Its four self-dual simples with $m=2$ have $d=(13+3\sqrt{13})/2$ and slack $(7+3\sqrt{13})/2\approx8.908$.

No failure was found. These are research checks, not a census.

*Small-rank census (session 34).* For generated rank $\le6$ and $m=2,\dots,5$, two independently organized exact integer enumerations agree on 78 necessary generator graphs. Completing them gives 27 marked commutative based-ring cases in the failure region $h+R_X<m+1$. All 27 are excluded as braided, using cited theorems: 16 near-groups by Thornton; seven by a non-abelian FP splitting field (five $D_4$, two $S_5$); and four by a central $C_2$ de-equivariantization to a near-group that Thornton forbids. Formal-codegree tests give overlapping exclusions. One rank-6 ring has $m=3$ and $h+R_X=(5+\sqrt5)/2$; its FP field is not cyclotomic. These are proposer-level calculations, not owner-certified proofs, and nothing is claimed for $m\ge6$ or generated rank $\ge7$. Evidence: session 34, `method-experiments/braided-gap-final-proof-audit/v0001/experiments/0001`.

| case | $m$ | $d_X$ | slack $d_X-(m+1)$ |
|---|---|---|---|
| $\mathrm{Rep}(A_4)$; $SU(3)_3$ adjoint; dimension-3 labels in the $A_4$ torsor doubles | 2 | 3 | 0 |
| $SU(3)_4$ adjoint $=PSU(3)_4$; $SU(4)_3$ adjoint; local $[4]$ of $SU(2)_{12}/\mathbb Z_2$ | 2 | $\sin(5\pi/14)/\sin(\pi/14)\approx4.049$ | $\delta\approx1.0489$ (smallest positive) |
| $SU(3)_5$ adjoint | 2 | $2+2\sqrt2$ | $2\sqrt2-1$ |
| centre of Haagerup, $x_6$ | 2 | $(13+3\sqrt{13})/2$ | $(7+3\sqrt{13})/2$ |

Here $\delta$ is the unique positive root of $x^3+6x^2+5x-13$ (Sturm-isolated in $(1.04,1.05)$), and $d=[2]_7[4]_7$ is the largest root of $x^3-3x^2-4x-1$. Slack 0 occurs only at integral $d=3$. On this corpus the sharper side statement "non-integral $d_X\Rightarrow d_X\ge m+2$" also survives, with minimum slack $\delta-1\approx0.049$. It is recorded as a question, not a conjecture.

### 5.4 Relation to MB

> **Theorem 5.1 (ring level; proved on paper and in Lean, `FPDim.budget_of_dimensionGap`, `sorry`-free, axioms `[propext, Classical.choice, Quot.sound]`).** If a fusion ring satisfies the dimension-gap condition for every self-dual $X\ne\mathbf 1$ with $N_{XX}^X\ge2$, it satisfies MB.

*Proof.* Suppose MB fails. By Theorems A–C (`violation_selfdual_maximizer`) the maximum $M\ge3$ is attained only at $(X,X,X)$ for one self-dual $X\ne\mathbf 1$. The gap gives $d_X\ge M+1$, so $E\ge d_X^2-1\ge(M+1)^2-1=M^2+2M>(M-1)(M+2)$, which contradicts the violation. $\square$

**Corollary 5.2 (proved on paper: T5.1 applied to $K_0(\mathcal C)$).** BG implies MB for every braided fusion category. Its Lean form `budget_braided_of_gapConjecture` is `sorry`-free and is stated over `BraidedCategorifiable` (existence of a braided `FusionRealization`, §11.1); it remains a ring-level implication, since its hypothesis `BraidedGapConjecture` is BG itself.

MB for braided categories is also obtained in Theorem 3.20(a), conditional on T3.9 and Dong–Schopieray. BG is a different and stronger kind of statement: it is local, constraining every self-dual $X$ with $m\ge2$ and not only a dominant one. The fusion category $\mathbb Z_3{+}6$ satisfies MB ($\sigma=12\sqrt3-20>0$) but fails the gap condition, so the gap condition is strictly stronger than MB at ring level. Whether it is strictly stronger among *braided* categories is open.

### 5.5 Literature and novelty

Searches on 2026-09-28 by several independent agents found no statement of BG or an equivalent inequality. The closest published results are:

- the ring-level bound $N_{ab}^c\le\min(d_a,d_b,d_c)$ (Liu–Palcoux–Wu; Etingof–Nikshych–Ostrik);
- Ostrik's rank-2 theorem and its braid-eigenvalue method, and Ostrik's pre-modular rank-3 classification;
- Bruillard's rank-4 premodular analysis;
- Thornton's braided near-group classification (Siehler for $m=0$);
- Schopieray's generalized near-group results (arXiv:2208.07319 Lemma 2.6; arXiv:2212.14009 Thm 1) and Dong–Schopieray (arXiv:2407.15955, Prop. 4.10);
- Barter–Jones–Tucker (arXiv:1611.00071, §4.3), whose table shows that for $x_6$ in the centre of Haagerup both copies of $x_6\subset x_6\otimes x_6$ lie in one braid eigenspace, with multiplicities $(2,0)$.

The searches were not exhaustive. Specialists should be consulted before any priority claim. Proposition 5.3 was not searched for separately. It is an elementary use of the braid-eigenvalue method of Ostrik's Lemma 2.3 and may be known to specialists.

### 5.6 Proof strategies and tests

- **Braid eigenvalues (ribbon case).** In a ribbon category, balancing gives that precomposition with $(c_{X,X})^2$ acts on $\mathrm{Hom}(X\otimes X,X)$ by $\theta_X^{-1}$. So $c_{X,X}$ is diagonalizable there, with eigenvalues $\pm\theta_X^{-1/2}$, and the $m$-dimensional space splits into at most two eigenspaces; one may be zero (Barter–Jones–Tucker, above). Ostrik's rank-2 argument (Lemma 2.3) is this method. Proposition 5.3 carries this out for the trace of $c_{X,X}$ with positive dimensions. What remains in the pseudo-unitary case is odd $m$ with $|s|=1$; mixed-channel hexagons, pivotal rotation (indicator) constraints and Galois symmetry are the next tools. Galois conjugates, where some dimensions are negative, need a separate argument. Braided fusion categories with no known pivotal structure need a separate argument.
- **Modular categories.** Use the Verlinde formula and Galois symmetry of $S$ to constrain configurations with $h+R_X\le m$.
- **Remaining tests.** The non-homogeneous rank $\ge4$ regime with $d_X\in(m,m+1)$, and the centres of extended Haagerup and Asaeda–Haagerup, which were not computed.

## 6. Evidence

*Reproducibility.* Every slack value in this section was recomputed in exact arithmetic. The methods are:

- `scratch/report-check/slack_table.py` covers all 49 quoted rows. Signs of $p+q\sqrt c$ are decided by comparing $p^2$ with $q^2c$. Cubic and quartic cases use sympy exact real-root isolation (`real_roots`). The script reports 49 of 49 rows matching, the $k=2$ family closed form for $n\le12$, and the cubic/quartic roots.
- `scratch/referee-report/indep_check.py` is an independent referee re-check. It decides signs from minimal polynomials with exact root isolation. For example: $12\sqrt3-20$ has minimal polynomial $x^2+40x-32$; $2\sqrt3-1$ has $x^2+2x-11$; $(3\sqrt{21}-7)/2$ has $x^2+7x-35$; $(3\sqrt{13}-11)/2$ has $x^2+11x+1$.
- `scratch/hunter-cx/exactlib.py` (used by `process_enum.py` and `criteria.py`) and `scratch/nearquad/audit.py` use exact quadratic-field arithmetic and Sturm counts. For the cubic field of extended Haagerup they use rational interval arithmetic.
- `scratch/report-revise/revision_checks.py` checks the values introduced in this revision.

Outputs of the re-runs made for this revision are in `scratch/report-revise/*_output.txt`.

### 6.0 What the evidence can and cannot show

By the ring-level theorems, a categorified ring can refute MB only if it is a near-integral ring $R(K,M)$ with $M\ge3\kappa-r_K+1$ (T3.9). With DS Lemma 4.3 this means $\kappa=kN$ with $k\ge3$. Every other checked case passes **automatically**, and its "no violation" carries no evidential weight beyond the theorems. That covers every ring with $M\le2$ (T3.3), with a two-distinct maximizer (T3.4), with an integral self-dual maximizer (T3.6), with several non-integral simples or rational $D$ (C3.10), and every near-group with $m\le2|G|$ (T4.1). The same holds, conditionally on DS Prop 4.10, for every braided category (T3.20(a)). In particular:

- Quantum-group categories $\mathcal C(\mathfrak g,k)$ and their fusion subcategories are braided. This covers the Lie-type hunt's 156 (type, level) pairs and 624 subcategories, and tqft-mult-30's 108 WZW levels. Among the Lie-type data only the 69 module categories $\mathcal C_A$, which are in general not braided, can carry weight, and only through their near-integral subcategories. One of these is the $\mathbb Z_3{+}6$ inside $\mathcal C_A$ for $SU(3)_9\subset(E_6)_1$.
- The following are all automatic: $\mathrm{Rep}(G)$, twisted doubles and Tambara–Yamagami rings (tqft-mult-30: 153, 11 and 25 cases), and generalized near-groups with $\ge2$ non-invertibles (tqft-mult-30: 90 tensor-generalized and 144 $G$-quadratic based rings).
- Every row of the session-28 audit is automatic (§6.1).

The substantive evidence is therefore:

1. the published classifications that exclude the violating near-integral families at small $|G|$ (§4.2 item 7, §4.3, §7); and
2. the absence of any known construction with $\kappa\ge3N$. All known constructions with $m\ge|G|$ have $k\in\{1,2\}$.

Both are literature-scoped.

### 6.1 The session-28 audit rows

Provenance codes:

- **G** means "untrusted generated ring report" (first pass, not upgraded by being read).
- **R** means regenerated exact ring or modular data from a standard construction, not a fresh N/F proof.
- **P** means actual $N$ of a complete presentation with a PROVED verification receipt in session 28.

The column "passes by" names the ring-level theorem that makes the row automatic.

| # | seed | prov. | $r$ | $M$ | $D$ | $\sigma$ (exact) | passes by |
|---|---|---|---|---|---|---|---|
| 1 | $C_1{+}1$ (Fibonacci) | G | 2 | 1 | $\tfrac{5+\sqrt5}2$ | $\tfrac{1+\sqrt5}2$ | T3.3 ($M=1$) |
| 2 | $C_2{+}2$ | G | 3 | 2 | $6+2\sqrt3$ | $2\sqrt3-1$ | T3.3 ($M=2$) |
| 3 | $C_3{+}3$ | G | 4 | 3 | $\tfrac{21+3\sqrt{21}}2$ | $\tfrac{3\sqrt{21}-7}2$ | T4.1 ($m=n\le2n$) |
| 4, 5 | $C_4{+}4$, $V_4{+}4$ | G | 5 | 4 | $16+8\sqrt2$ | $8\sqrt2-7$ | T4.1 |
| 6–8 | $\mathrm{TY}(C_2),\mathrm{TY}(C_3),\mathrm{TY}(C_4)$ | G | 3, 4, 5 | 1 | 4, 6, 8 | 1, 2, 3 | T3.3 |
| 9 | Ising ring (same ring as row 6) | G | 3 | 1 | 4 | 1 | T3.3 |
| 10 | $\mathrm{Rep}(H_{27})$ | G | 11 | 3 | 27 | 6 | T3.4 (maximum at $(X,X,X^*)$, $X\ne X^*$) and T3.6 |
| 11, 12 | affine $\mathbb Z_2{+}1$, $\mathbb Z_3{+}2$ | G | 3, 4 | 1, 2 | 6, 12 | 3, 4 | T3.3 |
| 13 | toric code / double semion ring | G | 4 | 1 | 4 | 0 | T3.3 (pointed) |
| 14, 15 | $D^{\omega}(S_3)$, two classes (same ring) | R | 8 | 1 | 36 | 28 | T3.3 |
| 16–18 | $D^{\omega}(A_4)$, three classes (rows 17, 18 same ring) | R | 14 | 2 | 144 | 126 | T3.3 |
| 19 | $SU(2)_4$ local ($\cong$ pointed $\mathbb Z_3$) | R | 3 | 1 | 3 | 0 | T3.3 |
| 20 | $SU(2)_8$ local | R | 4 | 1 | $10/(8\sin^2\tfrac\pi{10})$, certified $\ge5$ | $\ge1$ (certified) | T3.3 |
| 21 | $SU(2)_{16}$ local | R | 6 | 2 | $18/(8\sin^2\tfrac\pi{18})$, certified $\ge18+9\sqrt3$ | $>0$ (certified; threshold 10) | T3.3 |
| 22 | pointed graft | P | 4 | 1 | 4 | 0 | T3.3 (pointed) |
| 23, 24 | $\mathbb Z_3{+}3$ and its Galois conjugate (same ring as row 3) | P | 4 | 3 | $\tfrac{21+3\sqrt{21}}2$ | $\tfrac{3\sqrt{21}-7}2$ | T4.1 |

*Stratification.*

- **Automatic by the ring-level theorems.** All 24 rows. Eighteen pass by T3.3 ($M\le2$), one by T3.4/T3.6 (row 10), and five by T4.1 (rows 3–5, 23, 24).
- **Beyond the operator's facts (1)–(3).** Only the five T4.1 rows go beyond them. They are three distinct rings, $C_3{+}3$ ($M=3$), $C_4{+}4$ and $V_4{+}4$ ($M=4$), and all are near-groups with $k=1$.
- **Near-integral with irrational FP dimension.** Seven rows, five distinct rings: $C_1{+}1$, $C_2{+}2$, $C_3{+}3$, $C_4{+}4$, $V_4{+}4$. All have $k\le2$ and so lie below the MB threshold at ring level.
- **Actual $N$ of PROVED presentations.** Three rows: the pointed graft and the two $\mathbb Z_3{+}3$ presentations, which share one ring.

*Duplicates.* There are at most **19 distinct rings** among the 24 rows, and 18 if the pointed graft is $\mathbb Z_2^2$. The graft's input file is not retained in the run root, so its group is not recorded here. The duplicates are:

- TY($C_2$) and the Ising ring;
- $D^0(S_3)$ and $D^1(S_3)$;
- $D^1(A_4)$ and $D^2(A_4)$;
- the three $\mathbb Z_3{+}3$ rows.

We verified these by regenerating the double rings with the session's own code and testing ring isomorphism exhaustively (`scratch/report-revise/dup_check.py`). $D^0(A_4)$ is **not** isomorphic to $D^1(A_4)$ as a fusion ring. Their multisets of fusion-matrix characteristic polynomials differ: $\omega\neq0$ has eigenvalue factor $x^6+x^3+1$, i.e. primitive 9th roots of unity (`dup_check3.py`). A referee's count of "at most 18" assumed that all three $A_4$ rows coincide, which is incorrect.

*What the audit claims.* The session-28 audit found no counterexample on 24 rows. That is true, but it is not evidence beyond the ring-level theorems. In the audit's own words it is "not an audit of every verified seed in sessions 01..27" and "not the requested all-campaign verified-seed audit". Its gaps are permutation-gauging descendants and the incomplete complete-presentation manifest.

### 6.2 Exact slacks of categorified families

Here "categorified" means a construction exists in the cited literature. Source codes:

- **S**: a standard construction whose fusion rules were recomputed by campaign code, via Verlinde/Kac–Walton or character tables.
- **L**: existence and fusion rules checked in this revision against the local text extract of the cited paper. For near-groups the ring is determined by $(G,m)$.
- **H**: fusion rules re-encoded by a hunt from the cited paper's tables and not re-checked against the extract in this revision.
- **P**: actual $N$ of a PROVED in-campaign presentation.

No row other than $\mathbb Z_3{+}3$ comes from a PROVED N/F receipt.

| category / family | $r$ | $M$ | $D$ | $\sigma$ exact | $\approx$ | source |
|---|---|---|---|---|---|---|
| any pointed $\mathrm{Vec}_G^\omega$ | $\lvert G\rvert $ | 1 | $\lvert G\rvert $ | $0$ | 0 | S |
| $\mathbb Z_3{+}6$ (Izumi Thm 10.19; Liu–Snyder) | 4 | 6 | $24+12\sqrt3$ | $12\sqrt3-20$ | 0.7846 | L: Izumi Thm 10.19 (C\*) |
| Ising / $\mathrm{TY}(\mathbb Z_2)$ / $SU(2)_2$ | 3 | 1 | 4 | $1$ | 1 | S |
| $\mathrm{TY}(A)$, $\lvert A\rvert =n$ | $n+1$ | 1 | $2n$ | $n-1$ | | S |
| Fibonacci / Yang–Lee ring | 2 | 1 | $\tfrac{5+\sqrt5}2$ | $\tfrac{1+\sqrt5}2$ | 1.618 | S |
| half-$E_6$ $=\mathbb Z_2{+}2$ | 3 | 2 | $6+2\sqrt3$ | $2\sqrt3-1$ | 2.464 | S |
| $\mathrm{Rep}(S_3)=\mathbb Z_2{+}1$ | 3 | 1 | 6 | $3$ | | S |
| $\mathbb Z_3{+}3$ (Izumi; Evans–Gannon; in-campaign PROVED) | 4 | 3 | $\tfrac{21+3\sqrt{21}}2$ | $\tfrac{3\sqrt{21}-7}2$ | 3.374 | P + L (EG Prop 6) |
| $\mathrm{Rep}(A_4)=\mathbb Z_3{+}2$ | 4 | 2 | 12 | $4$ | | S |
| $\mathbb Z_4{+}4$, $\mathbb Z_2^2{+}4$ | 5 | 4 | $16+8\sqrt2$ | $8\sqrt2-7$ | 4.314 | L: EG Prop 6 (C\*) |
| $\mathbb Z_5{+}5$ | 6 | 5 | $\tfrac{45+15\sqrt5}2$ | $\tfrac{15\sqrt5-23}2$ | 5.271 | L: EG Prop 6 |
| $\mathbb Z_7{+}7$ | 8 | 7 | $\tfrac{77+7\sqrt{77}}2$ | $\tfrac{7\sqrt{77}-47}2$ | 7.212 | L: EG Prop 6 |
| $\mathbb Z_n{+}n$ (general) | $n+1$ | $n$ | | $1+\tfrac{n\sqrt{n^2+4n}-n^2}{2}$ | | formula; existence L for $n\le13$ (EG), otherwise per the cited constructions |
| $\mathbb Z_2^2\times\mathbb Z_3{+}12$ (Izumi Ex. 12.18) | 13 | 12 | $96+48\sqrt3$ | $48\sqrt3-71$ | 12.14 | L: Izumi Ex. 12.18 (C\*) |
| $\mathrm{Rep}\,\mathrm{AGL}(1,q)=R(\mathbb F_q^\times,q-2)$ | $q$ | $q-2$ | $q(q-1)$ | $q$ | | S (NO Ex. A.1(i)) |
| extra-special $2^{1+2a}{+}2^a$ (Izumi Thm 1.1(2)) | $2^{2a+1}+1$ | $2^a$ | $3\cdot2^{2a+1}$ | $3\cdot4^a-2^a+1$ | ($a{=}1$: $D=24$, $\sigma=11$) | L: Izumi Thm 1.1(2) (C\*) |
| $SU(2)_3$, $SU(2)_4$, $SU(2)_6$ | 4, 5, 7 | 1 | $5+\sqrt5$, 12, $16+8\sqrt2$ | $1+\sqrt5$, $7$, $9+8\sqrt2$ | | S (Verlinde) |
| Haagerup $\mathcal H_1$ / $\mathcal H_3$ | 4 / 6 | 2 / 1 | $\tfrac{39+9\sqrt{13}}2$ | $\tfrac{23+9\sqrt{13}}2$ / $\tfrac{27+9\sqrt{13}}2$ | | H: GS 1102.2631 |
| Asaeda–Haagerup $AH_1$ | 6 | 6 | $136+32\sqrt{17}$ | $90+32\sqrt{17}$ | | H: GIS tables |
| extended Haagerup $EH_3$ | 8 | 7 | $125t^2-450t+145$ | $125t^2-450t+83$ | 508.25 | H: EH1 re-encoded; EH3's $M$ read from GMPPS tables |
| $SU(3)_3$ | 10 | 2 | 36 | 22 | | S (Kac–Walton) |
| $SU(3)_4$ / $PSU(3)_4$ | | 2 | | root of $x^3-69x^2-1500x-5993$ / $x^3-15x^2-268x-811$ | 87.03 / 26.34 | S (Kac–Walton) |
| $SU(3)_5$ / $PSU(3)_5$ | 21 / 7 | 2 | $144+96\sqrt2$ / $48+32\sqrt2$ | $119+96\sqrt2$ / $37+32\sqrt2$ | | S (Kac–Walton) |
| $SU(3)_6$ | | 3 | | root of $x^3-615x^2-11706x-33337$ | 633.56 | S (Kac–Walton) |
| $PSU(3)_7$ | 12 | 3 | $250+110\sqrt5$ | $228+110\sqrt5$ | | S (Kac–Walton) |
| $E_8$ quantum subgroup of $SU(2)_{28}$, even part | 4 | 3 | root of $x^4-45x^3+375x^2-1125x+1125$ | $D-14$ | 21.24 | H: Kirillov–Ostrik |
| Yu's $\mathbb Z_2$-extension of $\mathbb Z_3{+}6$ | 8 | 6 | $48+24\sqrt3$ | $24\sqrt3$ | | L: Yu 2312.12195 Thm 3.8 |
| $\mathbb Z_3$-graded extension of $\mathbb Z_3{+}6$ (Yu; $C_A$ for $SU(3)_9\subset(E_6)_1$) | 12 | 6 | $72+36\sqrt3$ | $20+36\sqrt3$ | | L: Yu Thm 3.10 (rank); $M=6$ from the $\mathbb Z_3{+}6$ part |
| $\mathcal Z(\mathbb Z_3{+}6)$ | 27 | 5 | $1008+576\sqrt3$ | $953+576\sqrt3$ | | L: Yu Thm 3.6, Lemma 3.1, Prop 3.2 |
| $\mathrm{Rep}(3^{1+2})$ | 11 | 3 | 27 | 6 (attains $M^2-M$ of T3.4) | | S |
| $\mathrm{Rep}(A_5)$ | 5 | 2 | 60 | 51 | | S |
| $K(\mathrm{Rep}\,PSU(3,2))=R(K(\mathrm{Rep}\,Q_8),7)$ | 6 | 7 | 72 | 12 (integral) | | S |
| $\mathrm{Vec}(\mathbb Z_2)\boxtimes$ half-$E_6$ | 6 | 2 | $12+4\sqrt3$ | $2+4\sqrt3$ | | S |

For $EH_3$, $t$ is the largest root of $t^3-8t^2+17t-5$. The sign was certified by rational interval arithmetic in `scratch/nearquad/audit.py`. `slack_table.py` prints only a float for this row.

*Sources for the $\mathbb Z_3{+}6$ extension and centre rows* (checked in `scratch/lit/2312.12195.txt`):

- **$\mathbb Z_2$-extension.** Yu's Thm 3.8 gives a faithful $\mathbb Z_2$-extension of rank $8$ with $X\otimes X=I\oplus g\oplus g^2\oplus6X$, so $M=6$. Its $\mathrm{FPdim}$ is $2(24+12\sqrt3)$.
- **Centre.** Yu identifies $\mathcal Z(\mathbb Z_3{+}6)\simeq\mathcal C(\mathbb Z_3,\eta)\boxtimes\mathcal C(\mathfrak{sl}_3,9)^0_{\mathbb Z_3}$. The second factor has $9$ simple objects (Lemma 3.1), so the rank is $27$. Prop. 3.2 gives $Y_4\otimes Y_4=I\oplus2f_1\oplus5f_2\oplus2f_3$ with $f_2=Y_4\oplus Y_5$, so $M=5$. The centre's slack is robust: with $r=27$ it stays $\ge0$ for every $M\le44$ and first turns negative at $M=45$ (`report-revise/revision_checks.py`, item 3).

Scope notes on the table:

- Near-groups with $m=n-1$ are categorified only for $G=\mathbb F_q^\times$ (Izumi Thm 1.1(1); Etingof–Gelaki–Ostrik Cor. 7.4, as quoted by Izumi). For example, $R(C_5,4)$ is not categorifiable. The value $n+1$ is correct as ring arithmetic.
- The Galois-conjugate *categorical* dimensions give negative values (§1.4) and are not counterexamples.

### 6.3 Tightest cases

In order of increasing slack:

1. **Pointed categories ($\sigma=0$).** Equality holds for every pointed ring and only for pointed rings (P3.15(b)). This is structural.
2. **$\mathbb Z_3{+}6$ ($\sigma=12\sqrt3-20$).** This is the only known categorified non-pointed ring with $\sigma<1$ and the only known $k=2$ near-group category. By C3.10, all its Morita duals also satisfy MB.
3. **Ising ($1$), Fibonacci ($1.618$), $\mathrm{TY}(\mathbb Z_3)$ ($2$), half-$E_6$ ($2.464$), $\mathrm{Rep}\,S_3$ ($3$), $\mathbb Z_3{+}3$ ($3.374$).** This last is the smallest value at $M=3$.

The $M=2$ ring-level minimum is $2\sqrt2-2$, at $R(1,2)$, which is not categorifiable (Ostrik). Every categorifiable ring with $M=2$ has $\sigma\ge2$. This follows from the case analysis in the proof of T3.16 together with Ostrik's exclusion of $R(1,2)$, which is also excluded as a fusion subring. For example, half-$E_6$ has $\sigma=2\sqrt3-1\approx2.464$.

### 6.4 Coverage of the hunts

Four independent hunts in this campaign searched for a categorified violation, and so did the parallel session tqft-mult-30. All reported **no violation**. §6.0 explains which of these checks carry evidential weight. Overlapping cases across rows are not distinct categories.

| hunt | what was covered | method | result |
|---|---|---|---|
| near-group / quadratic | every published categorification in: TY; $m=n-1$ (including EGO exotic); $m=n$ (Evans–Gannon $\lvert G\rvert \le13$, Izumi, Yu–Zhang, GSY, Budinski $\mathbb Z_N$, $N\le30$); $m=2n$ ($\mathbb Z_3{+}6$); extra-special; EMIP $\mathbb Z_2$-quadratic; Meng–Yu $\mathbb Z_2^2$-quadratic rank 6; Haagerup–Izumi and generalized Haagerup and their duals; $2^G_l1$ subfactor even parts; $EH_1$–$EH_4$; $AH_1$–$AH_6$; graded extensions and equivariantizations of $\mathbb Z_3{+}6$; generalized near-groups (Thornton, Yu, Schopieray braided irrational) | 53 rings re-encoded with exact associativity, reciprocity and FP checks; rational interval arithmetic | 0 violations; tightest $\mathbb Z_3{+}6$ |
| Lie type | $C(\mathfrak g,k)$ for 156 (type, level) pairs: $\mathfrak{sl}_2$ $k\le60$, $\mathfrak{sl}_3$ $k\le21$, $\mathfrak{sl}_4$ $k\le8$, $\mathfrak{sp}_4$ $k\le12$, $\mathfrak g_2$ $k\le10$, plus other types at low level; all 624 fusion subcategories; 69 connected étale algebras (every bosonic simple-current subgroup plus 19 conformal embeddings) with the module categories $C_A$ | Kac–Walton fusion; exact PF bounds by integer Rayleigh/Collatz–Wielandt quotients and Sturm counts | 0 violations; tightest $\mathbb Z_3{+}6$ as the triality-zero part of $C_A$ for $SU(3)_9\subset(E_6)_1$ (consistent with Liu's $E_9$ remark, arXiv:1507.06030). The braided part is automatic given T3.20(a). |
| rank databases | AnyonWiki fusion-ring database (25,332 rings, rank $\le10$); raw Vercleyen–Slingerland list (28,451 entries); ~46 published near-groups; EMIP, Meng–Yu, Larson, Ostrik lists; Alekseyev–Bruns–Palcoux–Petrov integral modular data; Schopieray greedy rings; multiplicity-free categorified flags | float pre-screen, then exact Perron-root sign decisions (Sturm counts) for every row with float slack $<3$ | 53 distinct violating **rings**, all of the form predicted by T3.9; 51 excluded by published theorems, 2 open ($R(\mathbb Z_4,12)$, $R(\mathbb Z_4,16)$); no categorified violator |
| extremal self-multiplicity | independent C enumerator imposing only unit, reciprocity and associativity: ranks 2–4 for $M=3..16$, rank 5 for $M=3..8$ (all duality patterns with $X$ self-dual; about $1.4\times10^{10}$ nodes at $M=8$) | floats only as a pre-screen at $\sigma<2$; every candidate re-verified exactly | 47 rings below the float cut, all re-verified exactly and all near-integral; 37 exact violators, namely $R(1,3..16)$, $R(\mathbb Z_2,5..16)$, $R(\mathbb Z_3,7..16)$ and $R(\mathrm{Rep}\,S_3,16)$, all non-categorifiable by published theorems (Ostrik rank 2; Ostrik Thm 4.1; Larson Thm 4.11; DS Lemma 4.3 for $R(\mathrm{Rep}\,S_3,16)$, since $6\nmid16$); no rank-5 violator for $M\le8$ (`hunter-cx/enum_exact.json`) |
| tqft-mult-30 (parallel session; untrusted research reports) | 302 overlapping known-construction cases (108 WZW levels: 60 of $A_1$, 20 of $A_2$, 8 of $A_3$, 10 of $C_2$, 10 of $G_2$; 153 $\mathrm{Rep}(G)$ parameter cases including $SL_2/PSL_2(q)$, $q\le7$; 11 doubles; 25 TY rings; near-group controls); 234 generalized based rings (144 $G$-quadratic, 90 tensor-generalized); a 3,780-ring near-group sweep over 30 groups, $3\le k\le128$; five $C_7$ targets $k\in\{6,10,96,1530,7030\}$ | exact generated-ring checks; symbolic all-$k$ criteria; independent 116,544-triple Fourier/Casimir replay | no negative slack on known constructions; minimum slack $0$ (pointed), $1$ for $C_2$ levels, $\varphi$ for $G_2$; the weak criteria leave every $n\ge2$, $k\ge3$ open (§7) |

The ring-level proofs were also checked by exhaustive exact enumerations with **0 classification mismatches**:

- rank 2 with multiplicities $\le40$;
- rank 3 with multiplicities $\le30$ (self-dual) and $\le16$ (independent referee code);
- rank 4 with $B\le11$ (1,036 rings), self-dual with $\le17$ (18,823 rings), and one dual pair with $\le20$;
- rank 5 in small windows;
- the $(\kappa,r_K,M)$ integer grid (459,000 cases), plus 108 concrete $R(K,M)$ rings.

*Caveats.*

- In the Lie-type hunt, the fixed-point block-factorization decisions used double-precision midpoints of rational enclosures (width $<10^{-9}$, tolerance $10^{-6}$). They are not exact certificates.
- Morita duals of $\mathbb Z_n{+}n$ for $n\ge9$ are not classified. The near-group hunt's "dimension-class" argument, which excludes violators at a given $D$, is unreviewed and leaves residual windows there.
- Several 2026 sources (GSY arXiv:2609.25185, Huang arXiv:2609.15986, Radchenko–Wheeler arXiv:2609.21892, Meng–Yu arXiv:2608.06064) are unrefereed preprints. Budinski's $\mathbb Z_N{+}N$ list is a numerical MSc thesis. None of these affects the conclusion, since every $m=|G|$ near-group has $\sigma>0$.
- Type-II module categories, Morita-dual bimodule categories, non-unitary Galois conjugates of quantum groups, and higher levels are not covered by the Lie-type hunt.

### 6.5 Near misses

**Non-violating but not categorified or open.** These are the near misses on the positive side:

| ring | $\sigma$ | status |
|---|---|---|
| $R(C_7,14)$ | $28\sqrt{14}-104\approx0.7664$ | open (see §4.2); below $\mathbb Z_3{+}6$ |
| $R(C_5,10)$ | $10\sqrt{30}-54\approx0.7723$ | open |
| $R(C_4,8)$ | $16\sqrt5-35\approx0.7771$ | no C\* categorification (Izumi Thm 10.22); non-unitary not excluded |
| $R(C_2^2,8)$ | $16\sqrt5-35$ | excluded (Schopieray Thm 1.1) |
| $R(C_2,4)$ | $4\sqrt6-9\approx0.798$ | excluded (Ostrik) |
| $R(1,2)$ | $2\sqrt2-2\approx0.828$ | excluded (Ostrik) |
| $R(\mathrm{Rep}\,S_3,15)$ | $\tfrac{15\sqrt{249}-235}2\approx0.848$ | excluded ($6\nmid15$, DS 4.3) |

**Violators closest to zero.** None is categorifiable:

| ring | $\sigma$ | excluded by |
|---|---|---|
| $R(1,3)$ | $\tfrac{3\sqrt{13}-11}2\approx-0.092$ | Ostrik |
| $R(\mathrm{Rep}\,S_3,16)$ | $16\sqrt{70}-134\approx-0.134$ | $6\nmid16$ |
| $R(\mathbb Z_2,5)$ | $\tfrac{5\sqrt{33}-29}2\approx-0.139$ | Ostrik |
| $R(\mathbb Z_3,7)$ | $\tfrac{7\sqrt{61}-55}2\approx-0.164$ | Larson |
| $R(\mathbb Z_4,9)$ | $\tfrac{9\sqrt{97}-89}2\approx-0.180$ | $4\nmid9$ |

**Conclusion of §6: no categorified violation was found.** In every family searched, the conjecture survives. The margin at $\mathbb Z_3{+}6$ is $12\sqrt3-20$.

---

## 7. Violating rings: predictions, and which known criteria exclude them

By Theorem 3.9, the MB-violating rings are exactly the $R(K,M)$ with $M\ge3\kappa-r_K+1$. MB predicts that none of them is categorifiable.

| violating family | excluded by | status |
|---|---|---|
| $R(1,l)$, $l\ge3$ | Ostrik 2003 (rank 2) | excluded |
| $R(\mathbb Z_2,m)$, $m\ge5$ | Ostrik arXiv:1309.4822 Thm 4.1 (no pivotal hypothesis; proof uses Thornton's Galois bridge) | excluded |
| $R(\mathbb Z_3,m)$, $m\ge7$ | Larson Thm 4.11 (+ DS 4.1) | excluded |
| $R(\mathbb Z_2^r,l)$, $l\ge2^{r+1}+1$ | Schopieray Thm 1.1 | excluded |
| $R(G,m)$, $G$ non-abelian, $m\ge2n+1$ | Nikshych–Ostrik A.6 (irrational $\Rightarrow$ abelian); integral $d$ forces $m<n$ | excluded |
| $R(G,m)$ or $R(K,\kappa)$ with $\mathrm{FPdim}K\nmid\kappa$ | Nikshych–Ostrik A.6 / Schopieray Prop 3.3 / DS Lemma 4.3 | excluded |
| $R(C_p,kp)$, $p\equiv3\bmod4$, $k\neq1$ odd (e.g. $R(C_3,9)$, $R(C_7,21)$) | Schopieray Prop 4.4 | excluded |
| $R(C_7,7k)$, $k$ even, outside the Prop. 4.5 survivors | Schopieray Prop 4.5 / Ex. 4.6 | excluded per the paper (but see §4.2: $k=2,62,78,1858$ also pass the printed bound; $k=2$ is allowed by MB anyway) |
| $R(\mathrm{Rep}\,S_3,6j)$, $j\ge3$ | DCW Lemma 6.1 as stated | **printed argument questioned** (§3.8(d)); hunter's unreviewed local test would exclude |
| $R(\mathrm{Rep}\,D_5,\kappa\ge27)$, $R(\mathrm{Rep}\,A_4,\kappa\ge33)$ (rank 5) | $N\mid\kappa$ plus the unreviewed local test | not established by published results |
| $R(\mathbb Z_4,4k)$, $k\ge3$: $R(\mathbb Z_4,12)$ ($\sigma=24\sqrt{10}-79$), $R(\mathbb Z_4,16)$ ($32\sqrt{17}-139$), … | nothing found | **open: prediction** (the only open family at rank $\le5$ modulo the above) |
| $R(\mathbb Z_5,5k)$, $k\ge3$: $R(\mathbb Z_5,15)$ ($\tfrac{105\sqrt5-243}2$) | nothing found (Prop 4.4 needs $p\equiv3\bmod4$) | **open: prediction** |
| $R(\mathbb Z_6,6k)$, $R(K(\mathrm{Rep}\,D_4),8k)$ (shared by $\mathrm{Rep}\,D_4$, $\mathrm{Rep}\,Q_8$, Kac–Paljutkin), $R(K(\mathrm{Rep}\,\mathrm{AGL}(1,5)),20k)$, $k\ge3$ | nothing found | **open: predictions** |
| Izumi Thm 12.17 outputs with $s\ge2$; stretched HI with $r\ge3$ | nothing found | **predicted non-existent** |

**How MB relates to general categorification criteria.** These were tested on the violating families.

- **Ostrik's pseudo-unitary inequality** (arXiv:1804.08761 Thm 3.1.1; Ostrik rank 3 Thm 2.21) is *logically independent* of MB on rings. $R(C_2,6)$, $R(C_3,9)$, $R(C_4,12)$ and $R(C_3,12)$ satisfy it but violate MB. $R(1,2)$ fails it but satisfies MB (`scratch/litcheck/exact_sign.py`). On near-groups with $m=kn$ it fails for $n=1$ and every $k\ge3$, so it excludes $R(1,l\ge3)$. For $n\ge2$ it never excludes any $k$: the left side is below $1/n\le1/2$ and the right side is above $1/2$ (tqft-mult-30, `budget-near-obstructions`, symbolic).
- **The formal-codegree test** is, in the irrational near-integral case, equivalent to $N\mid\kappa^2$ (hunter computation). It excludes $R(\mathbb Z_2,\text{odd})$, $R(\mathbb Z_3,7)$, $R(\mathbb Z_3,8)$ and $R(\mathbb Z_4,\text{odd})$, but no case with $N\mid\kappa$.
- **The Liu–Palcoux–Wu Schur product criterion** never excludes $R(S,\kappa)$ when $S$ passes it. For near-groups the only nontrivial triple gives $n-d_-^4/n\ge0$. It passes every rank-2 ring $X^2=1+lX$.
- **Lim's Minkowski criterion** (arXiv:2601.13490) excludes 0 of 17 rank-2 rings, so it does not recover Ostrik's rank-2 theorem.
- **Integer certificate.** The trace form (F6) gives an integer-only sufficient certificate for MB. Every $SU(3)_k$ and $PSU(3)_k$ with $k\le21$ passes it.

**Summary table of weak criteria on the violating near-groups $R(G,kn)$, $k\ge3$.** Sources: `scratch/hunter-cx/criteria.json`, 46 exact rows with $n\le13$, and tqft-mult-30 `budget-near-obstructions`. The latter consists of a 3,780-ring sweep over 30 groups with $3\le k\le128$, symbolic all-$k$ formulas, and an independent 116,544-triple Fourier/Casimir replay.

| criterion | source | verdict on $R(G,kn)$, $G$ abelian, $k\ge3$ |
|---|---|---|
| $n\mid m$ and $G$ abelian (irrational case) | NO Thm A.6 | passes by construction; excludes all $m\not\equiv0\bmod n$ |
| formal codegree / $d$-number ($n\mid m^2$) | Ostrik | passes |
| Schur product positivity (unitary) | LPW 1910.12059 | passes for every $n\ge1$ and every $m\ge0$ |
| pseudo-unitary inequality | Ostrik 1804.08761; 1309.4822 Thm 2.21 | fails for $n=1$; passes for all $n\ge2$ |
| FS prime/conductor shadow | tqft-mult-30 | passes for $n\ge2$ |
| local PU induction test at $\rho$ (hunter; **unreviewed**) | `hunter-cx/lpit.py` | fails for $n=1$; passes for $n\ge2$ with $G$ pointed |

In tqft-mult-30's words: "For every $n\ge2$ and every integer $k\ge3$, formal integrality, d-number, PU inequality, Schur positivity and the stated FS-prime shadow pass. This does not mean all known categorification obstructions pass." Actual Frobenius–Schur exponents, higher indicators, the full centre induction with compatible twists, and Schopieray's number theory for all cyclic prime levels were **not** reproduced.

**What existing theorems already exclude, for $k\ge3$:**

- $n=1$: Ostrik rank 2; also the PU inequality.
- $C_2$, $C_3$ and $C_2^m$: the classifications of Ostrik, Larson and Schopieray.
- Every non-abelian $G$: NO Thm A.6.
- Odd $k>1$ for $C_p$ with $p\equiv3\bmod4$: Schopieray Prop 4.4.
- Even $k$ for $C_p$ with $p\equiv3\bmod4$, outside the Prop. 4.5 survivors.

For $|G|\le8$ the remaining open groups are $C_4$, $C_5$, $C_6$, $C_7$ (a sparse set), $C_8$ and $C_4\times C_2$ (§4.3).

So MB is not a consequence of any general criterion we tested. On the violating families, its content matches the family-specific classifications: Ostrik, Larson, Schopieray, and Izumi in the C\* case.

---

## 8. Relation to the literature and novelty

**Prior multiplicity bounds are ring-level or family-specific.** The relevant statements, quoted from the sources:

- **Liu–Palcoux–Wu** (arXiv:1910.12059, Prop. 8.1): "(3) $N_{j,k}^l\le\min\{d(x_j),d(x_k),d(x_l)\}$". This holds for every fusion ring and is the operator's fact (1). It implies $M^2\le D-r+1$ (our derivation).
- **Etingof–Nikshych–Ostrik** (arXiv:2102.13239, Prop. 2.1): "(iii) $N_{ij}^m\le\min(d_i,d_j,d_m)$".
- **Bruillard–Ng–Rowell–Wang** (arXiv:1310.7050, Lemma 3.14): "$\|N_a\|_{\max}\le\mathrm{FPdim}(V_a)\le n\|N_a\|_{\max}$".
- **Ostrik** (arXiv:math/0203255): "the fusion rings $K_n$, $n\ge2$ admit no categorification". In rank 2 this implies MB.
- **Ostrik** (arXiv:1309.4822): Thm 1.1 (rank 3 **with a pivotal structure**, all with $M\le2$); Thm 4.1, with no pivotal hypothesis: "Assume that the based ring $K(1,0,m,0)$ is categorifiable. Then $m\le2$." Thm 5.8: a non-spherical rank-3 categorification needs $k>100{,}000$. Appendix with Nikshych: Thm A.6 (irrational $\Rightarrow$ $|G|\mid m$ and $G$ abelian) and Thm A.14 ($0<m<|G|-1$ $\Rightarrow$ $G$ non-abelian; $m=|G|-1$ $\Rightarrow$ $G$ cyclic).
- **Larson** (arXiv:1401.1879, Thm 4.11): "Assume the based ring $K_1(e)$ is categorifiable. Then $e=0,2,3,6$." Her Thm 1.1, the rank-4 classification, is for pseudo-unitary categories only.
- **Schopieray** (arXiv:2208.07319): Thm 1.1 (elementary abelian 2-groups). Conj. 4.7, for **prime** $p$: "If the near-group fusion ring $R(C_p,\ell)$ is categorifiable, then $\ell<p^2$." A second conjecture in §1, the "$M_A$ conjecture": "for each finite abelian group $A$, there exists $M_A\in\mathbb Z_{\ge1}$ such that $R(A^m,\ell)$ is categorifiable if and only if $\ell=0$ for all $m\ge M_A$". MB does **not** imply the $M_A$ conjecture: it bounds $\ell\le2|A|^m$ but does not force $\ell=0$. §1 also states the finiteness-per-$G$ problem (§4.2 item 2).
- **Evans–Gannon** (arXiv:1208.1500):
  - "We do not yet feel confident speculating on systems with $n'>n$".
  - "until we can bound $n'$ given a $G$, it seems to be nontrivial to classify all near-group C\*-categories whose group-like objects form a given group $G$" (§3.3).
  - "It is certainly expected that only finitely many $n'$ will work for a given $n$" (§4.3).
- **Izumi** (arXiv:1512.04288, §11): "The author's experience tells that there are only finitely many solutions for Eq(8.15)–(8.23)" (the $m=2n$ equations). Thm 10.19: "There exist exactly two C\* near-group categories for $\mathbb Z_3$ with $m=6$".
- **Grossman–Izumi** (arXiv:1906.07397): "We conjecture that examples of this family can be realized by Drinfeld centers of near-group categories with multiplicity twice the order of the group" (introduction). Their Conj. 7.6 gives the form of the centre's modular data for any near-group $A{+}2|A|$. This is a family of conjectural $k=2$ examples, for admissible $A$ listed in their §8.1, not a claim for every $A$.
- **Ng–Rowell–Wen** (arXiv:2308.09670, App. A): "there should be no near-group categories of type $G+m$ for $m$ above some bound".
- **Edie-Michell–Izumi–Penneys** (arXiv:2108.01564): "for a fixed group $G$ beyond the trivial group, rank-finiteness is not known for $G$-quadratic fusion categories".
- **Ostrik**, SLMath lecture notes (note-taker's text; secondary): "for $n=2\#G$, there's a single example with $G=\mathbb Z/3$. In general, it's open whether there are a finite number of examples for a fixed $n$ as a function of $\#G$". The wording is ambiguous. The same paragraph omits the extra-special case of Evans–Gannon/Izumi, and "a single example" counts two complex-conjugate categories as one (Izumi Thm 10.19). The primary source for the open problem is Schopieray §1.
- **Meng–Yu** (arXiv:2608.06064, Aug 2026 preprint) and **Gannon–Schopieray–Yadav** (arXiv:2609.25185, Sep 2026 preprint). Meng–Yu classify the rank-6 $\mathbb Z_2^2$-quadratic fusion rings with multiplicity parameters $m+n<38$. In their Remark 1.2 they say they "believe that the Grothendieck ring of any $\mathbb Z/2\mathbb Z\times\mathbb Z/2\mathbb Z$-quadratic fusion category of rank 6 must be one of the above 9 fusion rings". Those rings have two non-invertible simples of equal dimension, so MB holds for them automatically: by C3.10(2) if the dimension is non-integral, and by T3.6 otherwise. GSY construct HI categories for every odd $N$ and near-groups $((\mathbb Z/N)^2,N^2)$, which have $k=1$, and relate stretched HI and near-group rules (Remark 6.4). Neither states a bound of MB's type.
- **Dong–Schopieray** (arXiv:2407.15955) and **Dong–Chen–Wang** (arXiv:2109.08787) study near-integral/MR categories. They prove sphericality (DCW Thm 4.5), $N\mid\kappa$ in the irrational case (DS Lemma 4.3), and the braided classification (DS Prop 4.10). As far as we read, **neither states any bound on $\kappa/\mathrm{FPdim}(\mathcal D)$**.

**Novelty assessment. Conclusion: to our search depth, MB is new.** Where we searched:

- the papers above;
- Ostrik's global-dimension paper, the ENO note on LPW, HLPW (abstract only), Gelaki–Nikshych;
- the 2025–2026 preprints listed in §12, the AIM problem list, and the Palcoux fusion-ring pages;
- targeted web and MathOverflow searches.

*Search record.* The earlier agents' web queries and dates were not logged, so they cannot be reproduced exactly. For this revision we ran the following searches on **2026-09-28**, with a US web-search tool:

1. "Budinski thesis near-group fusion categories Z_N + N 2021"
2. "Thornton thesis "generalized near-group categories" University of Oregon 2012"
3. "near-group fusion category upper bound multiplicity m in terms of |G| "near-group" level bound categorifiable"
4. ""Exotic fusion categories and their modular data" Budinski University of Alberta ERA"
5. "fusion category maximal fusion multiplicity bounded by Frobenius-Perron dimension minus rank inequality "N_{ij}^k" categorification criterion"

None returned a statement of MB, of $m\le2|G|$ as a theorem or conjecture, or of a multiplicity bound in terms of $D-r$ needing categorical input.

- **Thornton's 2012 PhD thesis** (University of Oregon, Scholars' Bank) was obtained and text-extracted to `scratch/lit/thornton_thesis_2012.txt`. A keyword search for "bound", "multiplicit" and "finitely many" found no level bound. Its Thm III.2.6 states that "Any near-group category is spherical, moreover it is $\phi$-pseudounitary for a suitable choice of $\phi$". This is the Galois bridge used in T3.20.
- **Budinski's 2021 MSc thesis** (University of Alberta, "Exotic Fusion Categories and Their Modular Data") was **not obtained**. The searches found only citations: Yu–Zhang 2412.20763, Ng–Rowell–Wen 2308.09670 and Schopieray 2208.07319, where Schopieray lists it as a PhD thesis. It remains unchecked.
- The searches surfaced three items that were **not read**: arXiv:2509.06320 (Casimir number and formal codegrees of HI rings), arXiv:2507.07023 (integral Grothendieck rings up to rank 5) and arXiv:2609.23559 (strictly weakly integral rank 6). The last two concern integral or weakly integral rings, where MB is a theorem (T3.6).

We found **no prior statement** of $M^2+M\le D-r+2$, of $\sum(d_i^2-1)\ge(M-1)(M+2)$, or of any bound on the maximal multiplicity in terms of $D-r$ that needs categorical input.

What MB does, relative to that literature:

1. It sharpens the ring-level consequence $M^2\le D-r+1$ of LPW Prop. 8.1(iii) by $M-1$.
2. On near-groups it is equivalent to $m\le2|G|$, for every $m\ge0$. Literally it is stronger than Schopieray's Conjecture 4.7 ($\ell<p^2$, prime cyclic groups only) for $p\ge3$ and weaker at $p=2$. After the known restriction $\ell\in\{0,p-1\}\cup p\mathbb Z$ it is strictly stronger exactly for $p\ge5$, and it coincides with the known answer at $p=3$ (§4.2 item 3). It covers all finite groups, not only prime cyclic ones. It answers, conjecturally, the bound Evans–Gannon left open. It is tight at $\mathbb Z_3{+}6$ and at Grossman–Izumi's conjectured $A{+}2|A|$ examples. It does not imply Schopieray's $M_A$ conjecture.
3. Via T3.19, it is equivalent to $\kappa\le2\,\mathrm{FPdim}\,\mathcal D$ for near-integral categories. That class, and $N\mid\kappa$, are due to Dong–Chen–Wang and Dong–Schopieray. The bound is not in their papers.

The ring-level classification (T3.9) was found independently by three agents. Its constituent tools are elementary, and a close relative may exist in the literature on near-integral rings that we did not find. We claim novelty only as "not found".

What is **not** new:

- the family-specific classifications that imply MB on their families: rank 2; $\mathbb Z_2$ (Ostrik Thm 4.1, no pivotal hypothesis); $\mathbb Z_3$; elementary abelian 2-groups; non-abelian near-groups; pseudo-unitary $\mathbb Z_2$-quadratic;
- the weakly integral case, which also follows from Gelaki–Nikshych Thm 3.10;
- the realization of $\mathbb Z_3{+}6$ inside $SU(3)_9$ (Liu arXiv:1507.06030; Yu arXiv:2312.12195).

*Literature access.* Most citations were checked against local text extracts of the arXiv versions (`scratch/*.txt`, `scratch/lit/`). Ostrik's and Larson's theorems were read by the literature agent. Some other agents used them as quoted by Schopieray. EGNO theorem numbers were not re-verified.

---

## 9. Physical interpretation (heuristic)

> **This section is heuristic.** No physical principle is known to imply MB, and the rewriting below is not an explanation.

For a pseudo-unitary $\mathcal C$ (FP dimension = quantum dimension) we have the following dictionary.

- $N_{ab}^c=\dim V_{ab}^c$ is a fusion-vertex degeneracy. For modular $\mathcal C$ it is the ground-state degeneracy of the Reshetikhin–Turaev TQFT on a sphere with punctures $a,b,c^*$. For spherical $\mathcal C$ it is the string-net vertex degeneracy, equivalently the degeneracy of excitations on the canonical gapped boundary of the Levin–Wen model with topological order $\mathcal Z(\mathcal C)$.
- $D=\sum d_i^2$ is the total quantum dimension of the doubled phase $\mathcal Z(\mathcal C)$. Its topological entanglement entropy is $\gamma_{\mathcal Z}=\log D$. For a chiral modular $\mathcal C$ read as its own anyon theory, $\gamma_{\mathcal C}=\log\sqrt D$.
- $r$ is the number of anyon types when $\mathcal C$ is modular. In general $r=\dim\mathrm{End}\,I(\mathbf1)$, the ground-state degeneracy of an annulus with two canonical boundaries.
- $D-r=\sum(d_i^2-1)$ vanishes iff every simple object of $\mathcal C$ is invertible. When $\mathcal C$ is modular, that means iff every anyon of $\mathcal C$ is abelian. For non-modular $\mathcal C$ this is not a statement about $\mathcal Z(\mathcal C)$: $\mathrm{Vec}_{S_3}$ has $D-r=0$, while $\mathcal Z(\mathrm{Vec}_{S_3})$ has non-abelian anyons.

In these terms MB reads
$$M^2+M+r-2\le e^{\gamma_{\mathcal Z}}\qquad\bigl(=e^{2\gamma_{\mathcal C}}\text{ for chiral modular }\mathcal C\bigr).$$

*The budget picture.* A fusion channel of degeneracy $N$ has to be "paid for" in quantum dimension: every participant has $d\ge N$, and this part is proved. If two distinct anyons share the payment, the quadratic budget is automatically met (T3.4). The only dangerous configuration (T3.9) is a self-conjugate anyon $X$ with an $M$-fold self-channel $X\times X\to X$ that absorbs an entire sub-theory $\mathcal K$: $Z\times X=d_ZX$ and $X\times X=(\text{regular object of }\mathcal K)+MX$. For such an $X$, MB says $M\le3\dim\mathcal K-\operatorname{rank}\mathcal K$, which is $M\le2|\mathcal K|$ for abelian $\mathcal K$. Informally, *a highly degenerate self-fusion must be backed by a large absorbed sub-theory.*

$\mathbb Z_3{+}6$ saturates the sharper local form RE/S2 (§10.3), where the non-$X$ part of $X\otimes X$ has dimension $3=M/2$. For near-groups the slack $2n+1-m-d'^2$ is controlled by the dimension $d'=-n/d$ of $X$ in the Galois-conjugate, non-unitary theory.

*Caveats.*

1. MB concerns fusion rules only, and braiding plays no role. Violating fusion rings exist, so any proof must use the pentagon equations or deeper structure.
2. MB is false with categorical dimensions for non-unitary conjugates (§1.4).
3. The evidence is finite (§6).
4. MB is not Morita invariant: $\mathrm{Vec}_G$ sits at equality while $\mathrm{Rep}(G)$ for non-abelian $G$ has positive slack, for the same bulk $\mathcal Z(\mathcal C)$. The Morita-invariant version is the Lagrangian-algebra form F8.

---

## 10. Open problems and proof strategies

### 10.1 Concrete decision targets

**Explicit ways MB could be falsified.** Any one of the following would refute MB. By T3.9 and DS 4.3 these are the only kinds of counterexample.

- A near-integral fusion category $\mathcal C(\mathcal D,kN)$ with $k\ge3$. The smallest open instances are:
  - $R(C_4,12)$, $R(C_5,15)$, $R(C_6,18)$, $R(C_4,16)$;
  - $R(\mathrm{Rep}\,S_3,18)$, where $\mathcal D=\mathrm{Rep}\,S_3$ and $\kappa=3N$;
  - $R(C_8,24)$ and $R(C_4\times C_2,24)$;
  - $R(C_7,42)$ and $R(C_7,70)$, the smallest $C_7$ levels left by Schopieray's Prop. 4.5, i.e. tqft-mult-30's "open $C_7{+}42$ target".

  The full table for $|G|\le8$ is in §4.3.
- A C\* near-group for $G$ with $m=|G|$ satisfying the hypotheses of Izumi Thm 12.17 with $s\ge2$. This would yield ratio $2^s\ge4$.
- A stretched Haagerup–Izumi category with multiplicity $r\ge3$. Via Izumi Thm 12.9 and GSY Remark 6.4 it would yield a near-group of type $(E,r|E|)$.
- A solution, for $m=k|G|$ with $k\ge3$, of Izumi's Cuntz-algebra data classifying C\* near-groups with irrational $d$. These are the conditions of his Lemma 7.4 and Eq. (8.5)–(8.14) (Thm 8.6). §9 of his paper shows (8.14) is equivalent to (8.24).

1. **$R(\mathbb Z_4,12)$ and $R(\mathbb Z_5,15)$.** Excluding both would prove MB for all $M\le15$ (T3.20(c)). $R(\mathbb Z_5,15)$ is excluded for spherical categories by Theorem 4.4 (assembled in Lean from named inputs, §11.5 item 10; not refereed by a human). $R(\mathbb Z_4,12)$ is excluded for spherical categories by the square-moment obstruction (§4.4: exact certificates for all orders and a tail bound, 2026-09-29; the categorical reduction awaits a human specialist), and so are $R(\mathbb Z_4,16)$, $R(\mathbb Z_6,18)$, $R(\mathbb Z_5,20)$, $R(\mathbb Z_7,28)$ and $R(\mathrm{Rep}\,S_3,18)$. The remaining even-parity cases (for instance the $|G|=8$ near-groups at $M=24$) are open; the square-moment LP applies to them unchanged. Also needed is a review of DCW Lemma 6.1 for $\kappa=6j$, which settles $R(\mathrm{Rep}\,S_3,18)$, the first non-pointed case, and rank $\le4$.
2. **$R(C_7,14)$** (the Grossman–Izumi $\Gamma=\mathbb Z_7$ candidate). MB allows it, and its slack $28\sqrt{14}-104$ would be the smallest known. Either construct it or exclude it. This requires resolving the $k=2$ step in Schopieray's Ex. 4.6.
3. **Izumi's machinery at ratio 3.** Show that the Cuntz-algebra equations for $m=3|G|$ have no solutions, or that the Thm 12.17 hypotheses fail for $s\ge2$. A solution of either would refute MB.
4. **Infimum of $\sigma$ over non-pointed categorifiable rings.** The candidates include $12\sqrt3-20$ and the slack of any categorified extremal extension (e.g. $10\sqrt{30}-54$, $28\sqrt{14}-104$, or values tending to $3/4$). The infimum is $12\sqrt3-20$ iff no extremal extension with $(\kappa/d)^2>21-12\sqrt3$ is categorifiable.
5. **Other open near-group groups at $|G|\le8$** (§4.3): $C_6$, $C_8$, $C_4\times C_2$, and the sparse even-$k$ set for $C_7$. MB says nothing new about non-pivotal rank-3 categories (Ostrik Thm 5.8). By C3.12 every rank-3 ring other than $R(\mathbb Z_2,m\ge5)$ satisfies MB at ring level, and $R(\mathbb Z_2,m\ge5)$ is already excluded by Ostrik Thm 4.1.

### 10.2 Proof strategies

1. **Reduce to near-integral categories.** This is done on paper: T3.9 and T3.19. T3.9 is also Lean-checked (§11.1). What remains is $k=\kappa/N\le2$, given $N\mid\kappa$.
2. **Centre and induction.** For $\mathcal C(\mathcal D,kN)$ with irrational $d$, Ostrik's Thm 2.13 forces $F(A_-)=1+kX$. The local inequalities from the proof of Ostrik's Thm 2.21 constrain the $P_\phi$ parts. The hunter's local test (`scratch/hunter-cx/lpit_general.py`) turns this into an exclusion criterion for many non-pointed $\mathcal D$, but it is inconclusive for pointed $\mathcal D$. **This test needs expert review** before any use.
3. **Modular-data route.** Grossman–Izumi constructed potential modular data for near-group centres at ratio 2, with integrality conditions (their Thm 7.4). A classification of admissible potential modular data at ratio $k\ge3$ would be strong evidence. It would be a proof only if combined with a theorem that the centre must lie in such a family.
4. **Galois/number theory.** Schopieray's Prop 4.4–4.5 exclude most levels for $p\equiv3\bmod4$. Extending them to $p\equiv1\bmod4$ and to composite $|G|$ would attack the $\mathbb Z_4$ and $\mathbb Z_5$ cases.
5. **Lagrangian form (F7/F8).** Prove $\sum_Yn_Y(d_Y-n_Y)\ge(M-1)(M+2)$ directly in $\mathcal Z(\mathcal C)$, using the decomposition of $I(\mathbf1)$ and the fact that $X$ absorbs $\mathcal K$.

### 10.3 Sharper conjectures and refuted sharpenings

**Candidate sharpenings (open).**

- **(RE)** If $X^2=MX+\mathrm{reg}(K)$ with $X$ absorbing $K$, then $M\le2\,\mathrm{FPdim}(K)$. For pointed $K$ this coincides with MB. For non-pointed $K$ it is strictly stronger.
- **(S2, local)** For every non-invertible simple $X$, write $M_X=N_{XX^*}^X$ and $R_X=XX^*-M_XX$. Then $M_X\le2\,\mathrm{FPdim}(R_X)$.

We have S2 $\Rightarrow$ RE $\Rightarrow$ MB. Known cases:

- S2 holds in every ring with $M_X\le2$, in every integral ring, and in every fusion category with $M_X\le4$ (by Ostrik).
- S2 is certified for all $SU(3)_k$ and $PSU(3)_k$ with $k\le21$.
- $\mathbb Z_3{+}6$ attains equality in both RE and S2.
- The first open S2 cases are $X=X^*$ with $R_X=1+Y$, where $d_Y=\sqrt2$ ($M_X=5$) or $d_Y=2\cos(\pi/q)\in(1,2)$ ($M_X=6$). The shapes $R_X=1+g$ are closed by Ostrik's rank-3 theorem.

**Refuted sharpenings.**

- "$N_{XX}^X\le2\cdot\#\text{invertibles}$" is refuted by $PSU(3)_7$, which has $N_{(2,2)(2,2)}^{(2,2)}=3$ and one invertible. The stabilizer version is refuted by both $SU(3)_7$ and $PSU(3)_7$.
- "$d_X\ge M+\tfrac12$" for a non-invertible maximizer is refuted by $\mathbb Z_3{+}6$: $d-M=2\sqrt3-3<\tfrac12$.
- "$\sigma\ge1$ for non-pointed categorified" is refuted by $\mathbb Z_3{+}6$.
- "$m\le|G|$ for near-groups" is refuted by $\mathbb Z_3{+}6$.

---

## 11. Lean formalization plan

**Files:** `prototype/lean_budget/MultiplicityBudget.lean` (1,530 lines), `FPDimExists.lean` (existence of the FP dimension), `PerronFrobenius.lean` (vendored, see below), `CyclotomicTwo.lean` (the Galois sign $\sigma_2(\sqrt s)=-\sqrt s$), `CyclotomicTrace.lean` (normalized traces of roots of unity) `TrivialRealization.lean` (the $\mathrm{Vec}_{\mathbb C}$ witness and relabelling invariance), `NearIntegralIndicator.lean` and `NearIntegralCyclotomic.lean` (Corollary 4.5 from named inputs), `FibonacciIndicator.lean` (the Fibonacci data inhabit the interface), `Pivotal.lean` (pivotal and spherical structures, traces, dimensions), `SphericalRealization.lean` (the dimension character of a spherical realization), `DimNeZero.lean` (dimensions of simples are nonzero), `RankOneAbsorption.lean` and `RankOneSpherical.lean` (the absorption theorem for rank-one extensions) `FusionSubring.lean`, `SubringRealization.lean` (fusion subrings and closure of categorifiability under them), `BasedRingIso.lean` (transport along based-ring isomorphisms), `SphericalBridge.lean` (Corollary 4.5 for a spherical realization from the explicit centre interface `CentreData`) `SphericalBudget.lean` (the ring-level classification of violators joined to the bridge: MB for spherical realizations with odd parameters, conditional on `CentreData`) `SquareMoment.lean` (the algebraic core of the even-parity square-moment reduction) `GaloisExchange.lean` (a Galois automorphism exchanging the two roots of the dimension quadratic, with its exponent on a primitive root) `EvenBridge.lean` (the even-parity bridge: from `CentreDataEven` to the square-moment problem) `MomentBound.lean` (the first-moment triangle bound) `SharpForm.lean` (Theorem 3.19: the sharp form $\kappa\le2N$, conditional on Dong–Schopieray Lemma 4.3 as a named hypothesis) `EvenBudget.lean` (the even-parity chain for violators) `MomentDuality.lean` (weak duality for the square-moment problem) and `GaloisAverage.lean` (the Galois average over an intermediate field and the rational coordinate $\mu(m)/\varphi(m)$ of the average of a root of unity) in the repository. The programs and records cited as `scratch/...` or as living in the campaign scratch directory anywhere in this report (check scripts, the axiom audit drivers `Axioms.lean` and `AxiomsAll16.lean`, and the gpt-6-astra delegation and review prompts and final messages) are copied as inert claim-scoped records under `prototype/campaigns/tqft_mult_20260927/` (see its `README.md`); outputs, caches and literature texts stay machine-local.
**Project:** `prototype/lean_budget/` (Lake project `multiplicity_budget`, with `lakefile.toml`, `lean-toolchain` and the pinned `lake-manifest.json`; build with `lake exe cache get && lake build`). It is separate from the Lean-core project `prototype/lean/`, which uses no Mathlib and pins a different toolchain. The scratch evidence cited below stays in the campaign's machine-local data directory `<data>/work/multiplicity-budget/`.
**Toolchain:** `leanprover/lean4:v4.35.0-rc3` with Mathlib tag `v4.35.0-rc3` (commit `c55e6e786f49471c72fbddbec5415808896aec1e`), bumped on 2026-09-29 from `v4.24.0`; the only change the bump required was one `simp only` that had become a no-op. The project also requires LionSR/QICLean at `af43b1c6f147a4a717583c9e6f4049a1306ea34e` (the revision LionSR/TNLean pins), which brings its Brouwer dependency (LionSR/Brouwer, `Gametheory`).

**Vendored code.** `PerronFrobenius.lean` is LionSR/TNLean's `TNLean/Algebra/NonnegativeMatrixSpectralRadius.lean` (Apache License 2.0, author Sirui Lu), unchanged apart from a provenance note; its licence is `PerronFrobenius.LICENSE`. It provides the weak Perron–Frobenius theorem `Matrix.exists_nonneg_mulVec_eq_spectralRadius_smul` and the uniqueness lemma `Matrix.exists_eq_smul_of_pos_of_mulVec_eq`, on top of QICLean's compact-convex fixed-point theorem.

### 11.1 Build status and axiom ledger

The project **compiles** on v4.35.0-rc3 (the dated build record is the build-check bullet below). Mathlib artifacts come from `lake exe cache get`; the QICLean fixed-point modules and their Brouwer dependency compile from source. The build notes for v4.24.0 are historical.

- **Build check.** Last run 2026-09-29 (late) on v4.35.0-rc3 with all twenty-seven modules: `lake build` gives "Build completed successfully (8994 jobs)" in about 80 s (Mathlib-cached). The project's own diagnostics are one `unnecessarySeqFocus` lint (in `nearGroupRing_maxMult`); the deprecated `push_neg`, `if_pos`, `if_neg`, `if_true` and `haveI` uses were updated for this toolchain; there is no `declaration uses 'sorry'` warning. The remaining deprecation warnings come from the vendored dependencies LionSR/Brouwer and QICLean (`stdSimplex`), not from this project.
- **Axiom audit.** Re-run on 2026-09-29 with `lake env lean ../scratch/lean/Axioms.lean` (the 54 declarations audited on 2026-09-28) and, at the end of the day, `AxiomsAll16.lean`, which issues `#print axioms` for 305 declarations (302 report the three standard axioms; the two auxiliary `DimNeZero.lean` lemmas `coevaluation_ne_zero_of_id_ne_zero` and `evaluation_ne_zero_of_id_ne_zero` report `propext` only; the definition `squareMomentWeight` reports `propext, Quot.sound`): the 54 above plus the explicitly listed declarations added on 2026-09-29 (not every auxiliary definition or derived theorem has its own entry, for instance `FusionRingData.fpDim`, the pivotal trace and dimension definitions and `NearIntegralCyclotomicData.nearGroup_k_eq_one`; the audit's import closure covers all 27 roots) (`exists_fpDim`, the `FusionRealization` lemmas, `trivialRing_categorifiable`, `Categorifiable.reindex`, `cyclotomic_two_neg`, the two cyclotomic-trace theorems, `NearIntegralIndicatorData.kappa_eq_N` and `nearGroup_k_eq_one`, the `NearIntegralCyclotomicData` theorems, `fibonacciIndicatorData`, the sixteen `Pivotal.lean` declarations, the eight `FusionSubring.lean` declarations, the 35 `SphericalRealization.lean` declarations, the `DimNeZero.lean`, `RankOneAbsorption.lean` and `RankOneSpherical.lean` declarations, the 40 `SubringRealization.lean` declarations, the 8 `BasedRingIso.lean` declarations, the 33 `SphericalBridge.lean` declarations, `IsRankOneExtension.isSubring_compl` and `one_le_coeff`, the seven `SphericalBudget.lean` theorems, the 13 `SquareMoment.lean` declarations, the four `GaloisExchange.lean` theorems, the eight `EvenBridge.lean` declarations, the nine `MomentBound.lean` theorems, the eleven `SharpForm.lean` theorems, the two `EvenBudget.lean` theorems, the ten `MomentDuality.lean` declarations and the seven `GaloisAverage.lean` declarations). Summary:

| axioms reported by `#print axioms` | declarations |
|---|---|
| `[propext]` | `coevaluation_ne_zero_of_id_ne_zero`, `evaluation_ne_zero_of_id_ne_zero` (auxiliary lemmas in `DimNeZero.lean`) |
| `[propext, Quot.sound]` | `squareMomentWeight` (definition, `SquareMoment.lean`) |
| `[propext, Classical.choice, Quot.sound]` | the other 302 of the 305 audited declarations (`AxiomsAll16.lean`; on v4.24 `FusionRingData.dual_anti_mult` reported only `[propext, Quot.sound]`), including `violation_structure`, `budget_of_globalDim_rational`, `budget_of_weaklyIntegral`, `budget_of_integral`, `selfdual_slack_identity`, `violation_selfdual_maximizer`, `rankOneExtension_budget_iff`, `lemmaG`, `nearGroupRing_budget_iff`, `rank2Ring_three_violates`, the bridge declarations, and the three `Conjecture` consequences |

The file contains no `sorry` and no `axiom` declarations. C3.10(1) and Theorem D are therefore machine-checked as well.

*How the last `sorry` was removed.* Two independent provers each wrote a complete proof of `violation_structure` in a separate file against the unchanged library, and two reviewers checked each file: compilation, `#print axioms`, statement identity (declaration types compared with `Expr` equality, plus `example : @violation_structure = @violation_structure_proof := rfl`) and a search for forbidden tokens. Both proofs passed. The shorter one (209 lines, including its helper lemmas) was spliced into the library below `rankOneExtension_budget_iff`, which it uses; the helpers were renamed with a `violation_` prefix. The library was then rebuilt and the axiom audit re-run.

*What the axiom audit does not show.* Until 2026-09-29 `Categorifiable` and `BraidedCategorifiable` were declared `opaque`: opaque definitions with default bodies (normalizing to `True`, but kept out of reach of kernel reduction by opacity), not axioms, so `#print axioms` did not flag them, and no intended categorical fact about them had been established. Since 2026-09-29 both are ordinary definitions: `Categorifiable R := Nonempty (FusionRealization R)`, where `FusionRealization R` (§11.2) is a fusion category over $\mathbb C$ built on Mathlib's `Abelian`, `Linear ℂ`, `MonoidalCategory`, `MonoidalPreadditive`, `MonoidalLinear ℂ` and `RigidCategory` classes, with finite-dimensional Hom spaces and a labelling `S : ι → C` of pairwise non-isomorphic simple objects such that every object is a finite biproduct of them, `S unit ≅ 𝟙`, `S (dual i) ≅ (S i)ᘁ` and `N_{ij}^k = dim Hom(S k, S i ⊗ S j)`; `BraidedCategorifiable` adds a `BraidedCategory` instance. The predicate now has categorical content, and two consequences of the definition are proved (`FusionRealization.finrank_hom`, Schur's `dim Hom(S i, S j) = δ_{ij}`; `FusionRealization.N_unit_left`, `N_{1j}^k = δ_{jk}` from `mult` and `unit_iso` alone). What remains true is that `Conjecture` is a definition (MB over this predicate) and that `nearGroup_le_of_conjecture`, `rank2Ring_three_not_categorifiable` and `not_conjecture_of_nearGroup` are conditional theorems obtained from ring-level results: no property of fusion categories beyond the definition is used. No external categorical theorem is introduced as a global Lean `axiom` anywhere; the indicator assembly of §11.5 item 10 assumes numerical consequences of the Ng–Schauenburg and Cauchy theorems as structure fields. Proved from the definition: relabelling invariance along any bijection of the basis (`Categorifiable.reindex`) and non-vacuity (`trivialRing_categorifiable`: `FGModuleCat ℂ` realizes the rank-one ring `trivialRing`; `TrivialRealization.lean`). Also proved: closure under fusion subrings (`Categorifiable.sub`, `SubringRealization.lean`: the full subcategory of objects supported on a fusion-closed set of simples is an abelian rigid monoidal full subcategory realizing the subring). Also proved: transport along a based-ring isomorphism to a separately presented ring (`FusionRingData.IsIso`, `Categorifiable.iff_of_isIso`, `BasedRingIso.lean`). The witness API of §11.5 item 8 is therefore complete. `ConjectureFor` quantifies over all `F : FPDim R`. Since 2026-09-29 this quantifier is not vacuous: `FusionRingData.exists_fpDim` proves `Nonempty (FPDim R)` for every fusion ring (§11.5, item 2), and `FPDim.d_eq_of_unique` shows the type has exactly one `d`.

### 11.2 Definitions

| Lean (`MultiplicityBudget.lean`) | meaning | kernel `prototype/lean/BasedRing.lean` |
|---|---|---|
| `FusionRingData ι`: `N`, `unit`, `dual` | structure constants $N_{ab}^c\in\mathbb N$, unit, duality on a `Fintype` basis `ι` | `Presentation n` on `Fin n` |
| `unit_left`, `unit_right` | $N_{1a}^b=N_{a1}^b=\delta_{ab}$ | `UnitAxiom` |
| `dual_unit`, `dual_dual` | $1^*=1$, $a^{**}=a$ | `DualInvolution` |
| `pairing` | $N_{ab}^1=\delta_{b,a^*}$ | `Pairing` |
| `assoc` (with `∑`) | associativity | `Associativity` (with `sumBasis`, a fold; `BasedRingMirror.sumBasis_eq_sum` relates them) |
| `frob_left`, `frob_right` | F1 $N_{ab}^c=N_{a^*c}^b$, F2 $N_{ab}^c=N_{cb^*}^a$ | `Frobenius` |
| theorem `dual_anti_mult` | $N_{ab}^c=N_{b^*a^*}^{c^*}$, derived | `DualAntiMult`, an axiom field there |
| `FPDim R`: `d`, `d_unit`, `pos`, `mul`, `d_dual` | FP dimension: a positive character. Existence is proved (`FusionRingData.exists_fpDim`) and so is uniqueness (`d_eq_of_unique`) | none |
| `FusionRingData.rank` | $r=\lvert \iota\rvert $ | none |
| `FusionRingData.maxMult` | $M=\max_{a,b,c}N_{ab}^c$ over **all** triples, including the unit, so $M\ge1$ (`one_le_maxMult`) | none |
| `FPDim.globalDim` | $\sum_id_i^2=\mathrm{FPdim}(R)$. **Not** the categorical (Müger) global dimension; a rename to `fpDim` or `globalFPDim` is recommended | none |
| `FPDim.excess` | $E=\sum_i(d_i^2-1)=D-r$ | none |
| `MultiplicityBudget R F` | `(maxMult:ℝ)^2 + maxMult ≤ globalDim − rank + 2` | none |
| `FusionRealization R`, `Categorifiable` | a fusion category over $\mathbb C$ realizing $R$ (structure on Mathlib's categorical API, §11.1); `Categorifiable R := Nonempty (FusionRealization R)` | none |
| `ConjectureFor Cat`, `Conjecture` | "every `Cat`-ring satisfies the budget for every `F : FPDim R`" | none |

`FusionRingData` does not assume commutativity. The field correspondence is also documented in the Lean file's docstring.

### 11.3 Declarations

| declaration | content | status |
|---|---|---|
| `FusionRingData.dual_anti_mult` | $N_{ab}^c=N_{b^*a^*}^{c^*}$ | proved |
| `exists_maxMult`, `le_maxMult`, `one_le_maxMult` | basic facts about $M$ | proved |
| `FPDim.one_le_dim`, `N_mul_le`, `mult_le_dim`, `maxMult_le_dim` | L3.1(iii),(v); L3.2 | proved |
| `FPDim.d_eq_of_unique` | uniqueness of FP dimension | proved |
| `budget_iff_excess`, `excess_ge_of_pair`, `budget_of_pair` | F1 form; pair bound | proved |
| `budget_of_distinct_triple` | Theorem B | proved |
| `selfdual_sq_ge`, `budget_of_selfdual_case` | self-dual reduction (hypothesis `hXu : X ≠ unit`) | proved |
| `budget_of_maxMult_le_two` | Theorem A | proved |
| `excess_ge_of_integral_selfdual` | operator fact (3), needing only $d_X\in\mathbb Z$ | proved |
| `budget_of_integral` | Theorem C | proved |
| `selfdual_slack_identity` | Theorem G identity | proved |
| `rowSum_mul`, `rowSum_pos` | Perron ingredients | proved |
| `lemmaG` | Lemma G (integer $t$) | proved |
| `violation_selfdual_maximizer` | proved part of Theorem H: unique self-dual maximizer, $M\ge3$, $d_X\notin\mathbb Z$ | proved |
| `rankOneExtension_budget_iff` | budget $\iff N_{XX}^X\le3\kappa-r_K$ (no maximality or absorption assumed) | proved |
| `violation_T_single`, `violation_T_pair`, `violation_step0`, `violation_step1`, `dual_ne_of_ne`, `violation_step2_zero`, `violation_step2_dim`, `rat_den_eq_one_of_quadratic`, `irrational_of_quadratic` | Steps 0–2 of T3.9; a rational root of a monic integer quadratic is an integer | proved |
| `violation_structure` | Theorem H forward direction (full $R(K,M)$ structure, threshold, irrationality of $d_X$ and $D$) | proved |
| `budget_of_globalDim_rational`, `budget_of_weaklyIntegral` | C3.10(1), Theorem D | proved (from `violation_structure`) |
| `nearGroup_indicator_core`, `nearGroup_k_eq_one_of_indicator` | algebraic core of Theorem 4.4 (steps 5–6); the indicator equations, the Galois automorphism and $\nu_2=\pm1$ are hypotheses | proved |
| `nearIntegral_indicator_core`, `nearIntegral_kappa_eq_of_indicator` | algebraic core of Corollary 4.5: $N\nu_2(\rho)=\kappa$, hence $\kappa=N$ | proved |
| `FusionRealization`, `Categorifiable`, `BraidedFusionRealization`, `BraidedCategorifiable` | the categorical witness (§11.1) | definitions |
| `FusionRealization.finrank_hom`, `FusionRealization.N_unit_left`, `BraidedCategorifiable.categorifiable` | Schur for the labelled simples; $N_{\mathbf 1 j}^k=\delta_{jk}$ from `mult` and `unit_iso`; braided $\Rightarrow$ categorifiable | proved |
| `trivialRing`, `trivialRealization`, `trivialRing_categorifiable` (`TrivialRealization.lean`) | $\mathrm{Vec}_{\mathbb C}$ realizes the rank-one ring | proved |
| `FusionRingData.reindex`, `FusionRealization.reindex`, `Categorifiable.reindex` | relabelling invariance | proved |
| `cyclotomic_two_neg` (`CyclotomicTwo.lean`) | $\sigma(r)=-r$ when $r^2=s$, $s$ squarefree, $s\equiv5\pmod 8$, $s\mid M$, $M$ odd and $\sigma(\zeta_M)=\zeta_M^2$: step 4 of Theorem 4.4 | proved (prime Gauss sums: `gaussSum_sq`, `quadraticChar_two`, `ZMod.χ₈`) |
| `sum_primitiveRoots_eq_moebius`, `trace_primitiveRoot_div_finrank` (`CyclotomicTrace.lean`) | $\sum_{\xi\text{ primitive}}\xi=\mu(n)$; $\operatorname{Tr}_{E/\mathbb Q}(\xi)/[E:\mathbb Q]=\mu(n)/\varphi(n)$: first lemma of the certificate plan (§11.5, item 11) | proved |
| `NearIntegralIndicatorData` (`NearIntegralIndicator.lean`) | the numerical indicator interface: its fields are the literature inputs of §4.4 or their numerical consequences (§11.5, item 10) | definition |
| `NearIntegralIndicatorData.kappa_eq_N`, `nearGroup_k_eq_one` | $\kappa=N$, and $k=1$ when $\kappa=Nk$, from the interface (Corollary 4.5, Theorem 4.4); no theorem in `NearIntegralIndicator.lean` starts from a spherical category (the spherical form is `CentreData.kappa_eq_N`) | proved |
| `NearIntegralCyclotomicData`, `.odd_M`, `.toIndicatorData`, `.kappa_eq_N` (`NearIntegralCyclotomic.lean`) | the same interface with $E=\mathbb Q(\zeta_M)$ (`IsCyclotomicExtension`) and the numerical norm-divisibility consequence of the BNRW Cauchy theorem (every prime dividing $M$ divides $N(\kappa^2+4N)$) in place of `Odd M`, `σ`, `hσ`, which are derived (Mathlib's `autEquivPow`) | proved |
| `fibonacciIndicatorData`, `fibonacci_kappa_eq_N` (`FibonacciIndicator.lean`) | the Fibonacci centre's data ($E=\mathbb Q(\zeta_5)$, $d=1+\zeta+\zeta^4$, four centre simples, $\nu_j(\tau)$ as a closed formula) inhabit the interface: joint satisfiability | proved |
| `PivotalStructure`, `trR`, `trL`, `dimR`, `dimL`, `SphericalStructure`, `dim` (`Pivotal.lean`) | pivotal structure on a Mathlib `RigidCategory` (natural $X\cong X^{**}$ with explicit unit and tensor comparisons from `rightDualTensorIso` and adjoint mates), the two pivotal traces and dimensions, spherical = traces agree | definitions |
| `trR_comp`, `trR_conj`, `dimR_congr`, `dimR_unit`, `trR_add`, `trR_smul`, `dimR_eq_dimL`, `dim_tensor` | cyclicity and conjugation invariance of the trace, $\dim$ invariant under isomorphism, $\dim\mathbf 1=1$, additivity and $\mathbb C$-linearity of the trace, and (spherical) $\dim(X\otimes Y)=\dim X\cdot\dim Y$; the purely pivotal multiplicativity of `dimR` was not closed | proved |
| `FusionRingData.IsSubring`, `FusionRingData.sub`, `sub_N`, `sub_unit`, `sub_dual`, `isSubring_univ`, `isSubring_unit` (`FusionSubring.lean`) | fusion subrings (unit, dual-closed, fusion-closed subsets of the basis) are fusion rings | proved |
| `SphericalRealization`, `SphericalCategorifiable`, `FusionRealization.sc`, `scalarLinearEquiv`, `SphericalRealization.dimS` (`SphericalRealization.lean`) | a `FusionRealization` with a `SphericalStructure`; the scalar of an endomorphism of $\mathbf 1$ (Schur: $\mathrm{End}\,\mathbf 1\cong\mathbb C$); the complex dimension of a labelled simple | definitions |
| `dim_biproduct`, `FusionRealization.multiplicity_eq_finrank`, `dim_rightDual`, `SphericalRealization.dimS_unit`, `dimS_mul`, `dimS_dual` | $\dim$ is additive over finite biproducts; the multiplicity of $S_k$ in any decomposition of $X$ is $\dim\mathrm{Hom}(S_k,X)$; $\dim X^*=\dim X$ (spherical); **the dimension character**: $\dim_{\mathbf 1}=1$, $\dim_i\dim_j=\sum_kN_{ij}^k\dim_k$, $\dim_{i^*}=\dim_i$ | proved |
| `SphericalRealization.dim_S_ne_zero`, `dimS_ne_zero` (`DimNeZero.lean`) | dimensions of the labelled simples are nonzero (the elementary argument preceding ENO Thm 2.3, in the semisimple pivotal setting: the coevaluation and the pivotal evaluation are nonzero elements of the one-dimensional spaces $\mathrm{Hom}(\mathbf 1,X\otimes X^*)$, $\mathrm{Hom}(X\otimes X^*,\mathbf 1)$, whose composition pairing is nonzero) | proved |
| `FusionRingData.IsRankOneExtension`, `rankOneKappa`, `rankOneN`, `IsRankOneExtension.self_dual`, `absorb_left`, `absorb_right`, `isSubring_compl`, `one_le_coeff` (`RankOneAbsorption.lean`) | a rank-one extension $R(K,\kappa)$ as a ring with a distinguished $X$: $X\ne\mathbf 1$ and $N_{cX}^e=0$ for $c,e\ne X$ (self-duality of $X$ and the absorption coefficients $N_{cX}^X=N_{XX}^c=N_{Xc}^X$ are proved from the axioms) | definitions, proved |
| `SphericalRealization.dimS_eq_of_absorb`, `dimS_X_sq`; `dimS_eq_coeff`, `dimS_X_quadratic` (`RankOneSpherical.lean`) | **absorption**: in every spherical realization of a rank-one extension, $\dim c=N_{XX}^c$ for $c\ne X$ and $d=\dim X$ satisfies $d^2=N+\kappa d$ (first with the hypothesis $\dim X\ne0$, then unconditionally via `dimS_ne_zero`) | proved |
| `FusionRealization.Supp`, `supp_iff_decomp`, `supp_of_mono`, `supp_of_epi`, `supp_of_isLimit`, `supp_tensor`, `supp_rightDual`, `supp_leftDual`, `suppAbelian`, `suppRigidCategory`, `FusionRealization.sub`, `Categorifiable.sub` (`SubringRealization.lean`) | the objects supported on a fusion subring form an abelian rigid monoidal full subcategory realizing the subring; **categorifiability is closed under fusion subrings** | proved |
| `FusionRingData.IsIso`, `ext_of_data`, `IsIso.refl/symm/trans`, `IsIso.reindex_eq`, `Categorifiable.of_isIso`, `Categorifiable.iff_of_isIso` (`BasedRingIso.lean`) | based-ring isomorphisms (basis bijection with agreeing coefficients, unit, duality) and **transport of categorifiability along them** | proved |
| `CentreData` (`SphericalBridge.lean`) | the Drinfeld-centre interface for a spherical realization of a rank-one extension, in $\mathbb C$: centre labels, twists of order dividing an $M$ with $s\mid M$ whose prime divisors divide $N(\kappa^2+4N)$ (so $M$ is odd once $N$ and $\kappa$ are; oddness is derived, not assumed), forgetful multiplicities, indicators, the Ng–Schauenburg formula with $\dim Z=\dim F(Z)$ and $\dim\mathcal C=\sum\dim(S_k)^2$, $\nu_j(\mathbf 1)=1$, $\nu_1(V)=0$ for $V\ne\mathbf 1$, $\nu_2\in\{\pm1\}$ on self-dual and $0$ on non-self-dual simples, NS Cor. 8.2(ii), BNRW Cauchy divisibility, cyclotomic membership of twists, $\dim X$ and indicators; each field's docstring names its source | definition |
| `CentreData.cyclotomic`, `toCyclotomicData`, `CentreData.kappa_eq_N`, `CentreData.k_eq_one` | $\mathbb Q(\zeta)\subset\mathbb C$ is a cyclotomic extension; the centre data of a spherical realization of $R(K,\kappa)$ give a `NearIntegralCyclotomicData` (all ring-side fields derived: $d_c=N_{XX}^c$, $N$, $\kappa$, $d=\dim X$, $d^2=N+\kappa d$); **Corollary 4.5 and Theorem 4.4 for spherical fusion realizations of a rank-one extension with odd $N,\kappa$, conditional on supplied `CentreData`** | proved |
| `FPDim.violation_isRankOneExtension` (`SphericalBudget.lean`) | Theorem 3.9 repackaged: a violator has a maximizer $X$ with `IsRankOneExtension`, $2N+1\le\kappa$ (from the threshold $M\ge3\,\mathrm{FPdim}K-\operatorname{rank}K+1$ and $\operatorname{rank}K\le\mathrm{FPdim}K$) and irrational $d_X$ | proved |
| `SphericalRealization.no_centreData_of_violation`, `budget_of_centreData_odd` (`SphericalBudget.lean`) | **the odd-parity budget for spherical realizations**: a spherical realization of a violator whose maximizer has odd $N,\kappa$ admits no `CentreData` (Corollary 4.5 would force $\kappa=N<2N+1\le\kappa$); hence MB holds for every spherical realization whose rank-one maximizers have odd parameters and centre data | proved |
| `FPDim.d_eq_coeff`, `sum_sq_erase_eq_rankOneN`, `rankOne_budget_iff`, `rankOne_not_budget_iff` (`SphericalBudget.lean`) | for a rank-one extension the FP dimensions of $K$ are the absorption coefficients ($d_c\,d_X=N_{XX}^c\,d_X$), and **Theorem 3.9 in the rank-one vocabulary, both directions**: MB holds iff $\kappa\le3N-\operatorname{rank}K$ (equivalently, a violation iff $3N-\operatorname{rank}K+1\le\kappa$) | proved |
| `squareMomentA/B/C`, `squareMomentWeight`, `squareMoment_map_A/B`, `squareMoment_expand`, `squareMoment_B`, `squareMoment_A`, `squareMoment_P`, `squareMoment_W`, `squareMoment_P_rest`, `squareMoment_W_rest` (`SquareMoment.lean`) | **algebraic core of the even-parity reduction** (§4.4, *square moments*), in any field of characteristic zero with an automorphism $\sigma$ exchanging the roots $d,d'$ ($d+d'=Nk$, $dd'=-N$, $N>0$), acting on twists by $\theta\mapsto\theta^u$ and fixing the coefficients $a_Z,b_Z$: from the indicator equations $A_i+dB_i=D\,t_i$, $B_i+dC_i=D\,\nu_i$ and the equivariance $\sigma(t_j)=t_{uj}$, $B_{uj}=\kappa t_{uj}$ and $A_{uj}=2Nt_{uj}$; with $w_Z=(b_Z-ka_Z/2)^2$, $\sum_Zw_Z\theta_Z^{uj}=(d-d')(\nu_{uj}-kt_{uj}/2)$ at the indices $uj$ (arbitrary indices are supplied by `EvenBridge.moments_at`) and, assuming the index-zero values $(A_0,B_0,C_0)=(2N^2,N\kappa,2N+\kappa^2)$, $\sum_Zw_Z=2N+N^2k^2/2$; removing two distinct summands with $(a,b)=(1,0)$ and $(1,k)$ gives $P_{uj}$ and $W=2N+(N^2-1)k^2/2$ as in §4.4 | proved (delegated to gpt-6-astra, re-verified) |
| `exists_aut_ne_of_not_mem_bot`, `aut_root_eq_other_root`, `exists_aut_exchange_roots`, `exists_aut_exchange_roots_cyclotomic` (`GaloisExchange.lean`) | in a finite Galois extension of $\mathbb Q$ a non-rational element is moved by some automorphism (fixed field of the full group is $\mathbb Q$); an automorphism moving a root $d$ of $d^2=N+\kappa d$ sends it to $\kappa-d$; hence for irrational $d$ there is $\sigma$ exchanging the two roots, and in $\mathbb Q(\zeta_M)$ it acts on $\zeta$ by $\zeta\mapsto\zeta^u$ with $(u,M)=1$: the automorphism $\sigma_u$ that the even-parity reduction needs, now constructed rather than assumed | proved (delegated to gpt-6-astra, re-verified) |
| `CentreDataEven`, `CentreDataEven.a/b/t/w`, `CentreDataEven.moments`, `mass`, `moments_at` (`EvenBridge.lean`) | `CentreDataEven` extends `CentreData` by the even-parity inputs: $k$ with $\kappa=Nk$ (DS Lemma 4.3, a literature input), the convention $\nu_0=\dim$, the centre's unit (twist one, $F(\mathbf 1)=\mathbf 1$) and the induced-unit summand $V$ with $F(V)=\mathbf 1+kX$ and twist one (consequences of Ostrik's induced-unit theorem under absorption and irrationality, and of Ostrik Thm 2.5), and NS Thm 4.1 aggregated over the integral part ($Nt_j=\sum_Y(\dim Y)^2\theta_Y^j$; integer $\dim Y$ and the shared modulus are consequences of absorption and of the proof of NS Thm 5.5); **given such data `D`, for a spherical realization $E$ of a rank-one extension with irrational $\dim X$, the completed-square weights $w_Z=(b_Z-ka_Z/2)^2$ on the centre labels other than $\mathbf 1,V$ satisfy $\sum w_Z\theta_Z^m=(2d-\kappa)(\nu_m(X)-kt_m/2)-k^2/2$ for every $m$ and $\sum w_Z=2N+(N^2-1)k^2/2$**: the moment problem of §4.4, with the exchanging automorphism from `GaloisExchange.lean`, the equivariance $\sigma(t_j)=t_{uj}$ derived from the integral-part formula, the mass derived from the index-zero moment with $\nu_0=\dim$ and the dimension quadratic, and the Galois index removed by a modular inverse and the $M$-periodicity of the indicators; no centre object is constructed | proved (delegated to gpt-6-astra, re-verified) |
| `CentreDataEven.w_eq_int_sq`, `w_eq_norm`, `norm_θ`, `norm_moment_le`, `t_one`, `first_moment`, `sum_norm_w`, `first_moment_bound`; `no_centreDataEven_of_first_moment` (`MomentBound.lean`) | the weights are quarter squares of integers, the twists have modulus one, so every moment is bounded by the mass; $t_1=1$ and $\nu_1(X)=0$ give $P_1=-(k/2)(2d-\kappa+k)$; hence **under the bridge hypotheses every supplied `CentreDataEven E X` satisfies $(k/2)\,\lvert2d-\kappa+k\rvert\le W$**, and a strict violation for that $E,X$ gives `IsEmpty (CentreDataEven E X)` (emptiness of the interface for the fixed realization, not the nonexistence of $E$) (the triangle-inequality certificate, the weakest of §4.4; for the positive root $d=1+\sqrt2$ of the rank-2 ring $X^2=\mathbf 1+2X$ it gives $2+2\sqrt2>2=W$, recovering Ostrik's exclusion numerically in the pseudo-unitary case, while the negative root $1-\sqrt2$ is not excluded by this bound) | proved (main workflow) |
| `IsRankOneExtension.rank_sub_one_le_rankOneN`, `one_le_rank_sub_one`, `FPDim.d_X_quadratic`, `rankOne_not_budget_iff_three_le`, `rankOne_budget_iff_le_two`, `rankOne_budget_iff_kappa_le`, `SphericalRealization.dimS_not_rational`, `conjecture_iff_sharp`, `conjecture_of_sharp` (`SharpForm.lean`) | $1\le\operatorname{rank}K\le N$; $d_X^2=N+\kappa d_X$ for the FP dimension; **the sharp form**: for a rank-one extension with $\kappa=Nk$ the budget fails iff $k\ge3$, and with $N\mid\kappa$ the budget holds iff $\kappa\le2N$; irrationality of $d_X$ transfers to the spherical dimension $\dim X$ (the hypothesis of the even-parity bridge); **Theorem 3.19**: with Dong–Schopieray Lemma 4.3 as the named hypothesis `hDS` ($N\mid\kappa$ for every categorifiable rank-one extension with irrational $d_X$), `Conjecture` is equivalent to $\kappa\le2N$ for every such ring, and the implication from the sharp bound to `Conjecture` needs no divisibility | proved (main workflow) |
| `SphericalRealization.even_moments_of_violation`, `no_centreDataEven_of_violation` (`EvenBudget.lean`) | **the even-parity chain for violators**: a violator's maximizer $X$ has irrational spherical dimension in every spherical realization $E$, and every `D : CentreDataEven E X` satisfies the moment identities $P_m$, the mass $W$ and the first-moment bound; for a supplied spherical realization $E$ of a violator, if $\kappa=Nk$ and the maximizer fails the first-moment bound evaluated at $\dim_EX$ (the bound depends on the spherical root), then `CentreDataEven E X` is empty | proved (main workflow) |
| `CentreDataEven.wq`, `wq_nonneg`, `coe_wq`, `mem_θ_pow`, `P`, `P_eq_sum`, `coe_P`, `weak_duality`, `coe_P_one`, `exists_branch` (`MomentDuality.lean`) | the weights are nonnegative rationals $w_Z=(2b_Z-ka_Z)^2/4$; the moment sums $P_m=\sum_Zw_Z\theta_Z^m$ are elements of the cyclotomic subfield $\mathbb Q(\zeta)\subset\mathbb C$; **weak duality**: for any $\mathbb Q$-linear functionals $\Lambda_1,\Lambda_2:\mathbb Q(\zeta)\to\mathbb Q$ with $\Lambda_1(\xi)+\Lambda_2(\xi^2)\le1$ on every $M$-th root of unity $\xi$, $\Lambda_1(P_1)+\Lambda_2(P_2)\le W$; $P_1=-(k/2)(2d-\kappa+k)$ and $P_2=(2d-\kappa)(\nu-kt/2)-k^2/2$ for some $\nu=\pm1$ ($\nu_2(X)$) and an integer $t$ with $\lvert t\rvert\le N$ ($t=\sum_{c\ne X}d_c\nu_2(c)$, the branch structure of §4.4) | proved (delegated to gpt-6-astra, re-verified) |
| `galoisAverage`, `galoisAverage_apply`, `galoisAverage_algebraMap`, `trace_galoisAverage`, `trace_galoisAverage_primitiveRoot`, `rational_coordinate_galoisAverage`, `galoisAverage_smul_ratCast` (`GaloisAverage.lean`) | for a number field $L$ and an intermediate field $F$, the Galois average $\operatorname{avg}_F(x)=\mathrm{Tr}_{L/F}(x)/[L:F]$ is $F$-linear, fixes $F$, and satisfies $\mathrm{Tr}_{F/\mathbb Q}(\operatorname{avg}_Fx)/[F:\mathbb Q]=\mathrm{Tr}_{L/\mathbb Q}(x)/[L:\mathbb Q]$; for a primitive $m$-th root of unity this is $\mu(m)/\varphi(m)$, and **for a quadratic $F$ with a trace-zero basis element $\theta$ (e.g. $\sqrt s$) the rational coordinate of $\operatorname{avg}_F(\xi)=a+b\theta$ is $a=\mu(m)/\varphi(m)$**, the rational part of the coordinate formula of §4.4 (*Tail bound and exact certificates*), independent of $F$ | proved (delegated to gpt-6-astra, re-verified) |
| `nearGroupDim`, `nearGroupGlobalDim`, `nearGroupDim_sq`, `nearGroupDim_pos` | near-group arithmetic | proved |
| `nearGroup_core_iff`, `nearGroup_budget_iff`, `nearGroup_budget_iff_k` | $m\le2n$ (all $m\ge0$); $k\le2$ | proved |
| `nearGroup_poly_iff`, `nearGroup_poly_false_k0` | operator's polynomial: equivalent for $k\ge1$, false at $k=0$ | proved |
| `rank2_budget_iff`, `slack_Z3_plus_6` | $l\le2$; $\sigma(\mathbb Z_3{+}6)=12\sqrt3-20>0$ | proved |
| `nearGroupRing G m`, `nearGroupFP` | $R(G,m)$ for any finite group as `FusionRingData`, all axioms proved; its FP dimension | proved |
| `nearGroupRing_rank`, `nearGroupRing_maxMult`, `nearGroupFP_globalDim` | $r=n+1$, $M=\max(1,m)$, $D$ | proved |
| `nearGroupRing_budget_iff` | budget $\iff m\le2\lvert G\rvert $ | proved |
| `rank2Ring_budget_iff`, `rank2Ring_three_violates` | $R(1,l)$: $\iff l\le2$; $l=3$ violates | proved |
| `nearGroupRing_Z3_6_budget`, `nearGroupRing_C4_12_violates` | concrete instances | proved |
| `FPDim.DimensionGap` | ring-level gap predicate: $d_X\ge N_{XX}^X+1$ for self-dual $X\ne\mathbf 1$ with $N_{XX}^X\ge2$ | definition |
| `FPDim.budget_of_dimensionGap` | Theorem 5.1: gap condition $\Rightarrow$ MB | proved |
| `BraidedFusionRealization R`, `BraidedCategorifiable`, `BraidedGapConjecture` | a `FusionRealization` with a braiding; `Nonempty` of it; the conjecture BG | definitions; `BraidedCategorifiable.categorifiable` proved |
| `budget_braided_of_gapConjecture` | Corollary 5.2: BG $\Rightarrow$ MB for braided categories | proved (a conditional implication from `BraidedGapConjecture`) |
| `nearGroup_le_of_conjecture`, `rank2Ring_three_not_categorifiable`, `not_conjecture_of_nearGroup` | consequences of `Conjecture` | proved conditional consequences of the unproved conjecture MB, from ring-level results |
| `FusionRingData.ofPresentation`, `toPresentation`, `isBasedRing_toPresentation`, `ofPresentation_toPresentation`, `BasedRingMirror.sumBasis_eq_sum` | bridge to the repository kernel | proved |

### 11.4 Bridge to `prototype/lean/BasedRing.lean`

The repository kernel `BasedRing.lean` is Lean `v4.32.0`, core-only with no Mathlib. It defines `Presentation n` together with the Props `UnitAxiom`, `DualInvolution`, `Pairing`, `Associativity` (via `sumBasis`), `DualAntiMult`, `Frobenius`, `Axioms` and `IsBasedRing`. A decision procedure `checkAll_iff` makes generated `by decide` certificates imply `IsBasedRing`.

The Lean file contains a namespace `BasedRingMirror`, a copy of those definitions. For this revision we compared the definition bodies against the kernel file as it stands at its last commit touching it (`dff3fc87`). They are textually identical, including `sumBasis := (List.ofFn f).foldl (· + ·) 0`; only doc comments differ. The bridge consists of:

- `ofPresentation : IsBasedRing P → FusionRingData (Fin n)`;
- `isBasedRing_toPresentation`, which shows every `FusionRingData (Fin n)` satisfies `IsBasedRing`, including the derived `DualAntiMult`;
- a definitional round trip (`rfl`).

**Scope and gaps.**

- The bridge covers only index types `Fin n`. General `Fintype ι` rings need an explicit equivalence `ι ≃ Fin n`.
- **No end-to-end example exists yet.** The missing chain is $\texttt{checkAll }P=\texttt{true}\Rightarrow\texttt{ofPresentation}\Rightarrow$ a budget certificate for one store ring, for example $\mathbb Z_3{+}3$. Existence of the FP dimension is proved (`exists_fpDim`) but does not compute the inequality; the example still needs an exact identification of $d$ (in $\mathbb Q(\sqrt{21})$), the integer trace certificate of §11.5 item 4, or transport of `nearGroupRing_budget_iff`.
- The copy can drift. Until the files share a Lake project, either unify toolchains, or add a check (script or CI) that the `BasedRingMirror` bodies still equal `prototype/lean/BasedRing.lean`.
- **Location.** The file lives in its own Lake project, `prototype/lean_budget/`, next to `prototype/lean/`. Whether to merge the two projects is a decision for the repository owners.

**Integration step.** Put both files in one Lake project on a common toolchain. Either move the Mathlib-free core to this project's `v4.35.0-rc3` toolchain or find a Mathlib compatible with `v4.32.0`; small lemma renames may be needed. Then delete `BasedRingMirror` and `import BasedRing`.

### 11.5 Ordered lemma plan

1. **Done: split Theorem H into named step lemmas and prove `violation_structure`.** The proof follows the short proof of §3.4:
   - (H0) a violation gives $T<M-2$ (from `selfdual_slack_identity`);
   - (H1) $K=B\setminus\{X\}$ is closed: $N_{ab}^X\ge1$ with $a,b\in K$ forces $T\ge d-1$;
   - (H2) $Xc=N_{XX}^c\,X$ and $cX=N_{XX}^c\,X$ for $c\in K$ (reciprocity);
   - (H3) $d_c=N_{XX}^c\in\mathbb N$, so $K$ is integral;
   - (H4) the threshold via `rankOneExtension_budget_iff`/`lemmaG`;
   - (H5) irrationality of $d_X$ and $D$, via Mathlib's `Irrational` API: a non-integral root of a monic integer quadratic is irrational.

   L3.14 (THM-A (A0): a non-scalar $Y\subset X^2$ gives $D-r\ge d^2+d-2$) is not formalized; the short proof does not need it. This step removed the last `sorryAx`.
2. **Done (2026-09-29): `Nonempty (FPDim R)`.** Mathlib (even v4.35.0-rc3) has no Perron–Frobenius theorem, so the weak theorem and the positive-matrix uniqueness lemma were vendored from LionSR/TNLean. `FPDimExists.lean` then proves `FusionRingData.exists_fpDim` in four steps. First, $A_{ce}=\sum_bN_{cb}^e$ is entrywise positive (associativity with pairing and unit). Second, weak PF gives an eigenvector $v\ge0$, $v\ne0$, and it is positive. Third, left multiplication commutes with $A$ (`fpMatrix_comm`), so uniqueness makes $v$ a common eigenvector, and normalizing at the unit gives multiplicativity. Fourth, duality invariance is uniqueness applied to $a\mapsto d_{a^*}$. `#print axioms` gives `[propext, Classical.choice, Quot.sound]`, including the whole vendored chain.
3. **Collatz–Wielandt certificate lemmas.** Let $A=(N_{ab}^c)_{c,b}$ for fixed $a$. By reciprocity, $d$ is both a right eigenvector, $\sum_bN_{ab}^cd_b=d_ad_c$, and a left eigenvector, $\sum_cd_cN_{ab}^c=d_ad_b$, with eigenvalue $d_a$. Hence for any rational $v>0$:
   - $Av\ge\lambda v$ implies $d_a\ge\lambda$, by pairing with the positive left eigenvector $d$;
   - $Av\le\mu v$ implies $d_a\le\mu$.

   This needs no irreducibility and gives decidable verification of rational certificates for per-ring budget and violation checks (a terminating decision procedure for every ring, including boundary cases, would need an additional exact algebraic comparison).
4. **`budget_of_trace_certificate` (F6).** $\sum_{c\neq1}\operatorname{tr}N_c\ge M^2+M-2\Rightarrow$ MB. With the kernel bridge this gives `by decide` budget checks for kernel-certified presentations, with no FP data.
5. **A near-integral ring API** mirroring Dong–Schopieray Prop 3.3/3.4 (the two characters $\chi_\pm$; induced representations) and Thm 3.6. Include C3.10(2)–(4) (one non-integral element; tensor products).
6. **A direct Galois proof of P3.5 (PW)**, via multiquadratic fields in Mathlib. This gives `budget_of_weaklyIntegral` independently of item 1.
7. **Small-rank lists.** L3.11, C3.12, L3.14, P3.15(b), T3.16.
8. **Replace `opaque Categorifiable`** — *done 2026-09-29*, as `Nonempty (FusionRealization R)` on Mathlib's categorical API (§11.1) rather than as F-symbol data (the F-symbol form, matching the autoTQFT N/F verifier, would be a second, equivalent witness). Also done: relabelling invariance (`Categorifiable.reindex`) and the $\mathrm{Vec}_{\mathbb C}$ witness (`trivialRing_categorifiable`), both delegated to gpt-6-astra and re-verified in the main workflow. Fusion subrings are formalized at ring level (`FusionRingData.sub`, `FusionSubring.lean`) and categorifiability is closed under them (`Categorifiable.sub`, `SubringRealization.lean`, second attempt: the support predicate is defined by Hom-vanishing, $\mathrm{Hom}(S_k,X)=0$ for $k\notin P$; closure under subobjects, quotients, limits, biproducts, tensor products and both duals is proved from the multiplicity lemmas and the pairing axiom, Mathlib's abelian full-subcategory instance and `ExactPairing.ofFullyFaithful` supply the structure, and the labelled simples, decompositions and multiplicities transfer along the fully faithful inclusion). Transport along a based-ring isomorphism to a separately presented ring is proved as well (`FusionRingData.IsIso` = basis bijection with agreeing coefficients, unit and duality; `IsIso.reindex_eq`, `Categorifiable.iff_of_isIso`, `BasedRingIso.lean`). Nothing in this item remains open. A pivotal/spherical layer now exists (item 12); Mathlib itself has none yet (the mckoen pull requests and the TauCeti roadmap are the upstream candidates).
9. **Done (2026-09-29): the number theory of Theorem 4.4.** `cyclotomic_two_neg` proves $\sigma_2(\sqrt s)=-\sqrt s$ by the prime Gauss-sum route: for each prime $p\mid s$ the quadratic Gauss sum $g_p$ over $\mathbb F_p$ satisfies $g_p^2=\chi_4(p)\,p$ and $\sigma_2(g_p)=\chi_8(p)\,g_p$ (Mathlib's `gaussSum_sq`, `quadraticChar_neg_one`, `quadraticChar_two`); the product over $p\mid s$ has square $s$ and is negated by $\sigma_2$ since $\chi_8(s)=-1$; any $r$ with $r^2=s$ is $\pm$ that product. The hypothesis $s\mid M$ is what makes $\sqrt s\in\mathbb Q(\zeta_M)$; in the application $M$ is a common multiple of the twist order and $s$.
10. **Done (2026-09-29): assembly of Corollary 4.5 from named categorical inputs.** `NearIntegralIndicator.lean` defines `NearIntegralIndicatorData`, whose fields are a numerical interface to the inputs of the proof in §4.4 (some fields are the literature statements, others their numerical consequences or auxiliary choices; the indicator families are indexed by all $j\in\mathbb N$, only $j=1,2$ being used): a field with a primitive $M$-th root of unity, $M$ odd (Cauchy), and an automorphism $\sigma$ with $\sigma(\zeta_M)=\zeta_M^2$; an integral part $K$ with $N=\sum d_c^2$, $\kappa$, both odd; $d$ with $d^2=N+\kappa d$; the decomposition $\kappa^2+4N=c^2s$, $s$ squarefree, $s\mid M$; centre simples with twists $\theta_Z^M=1$ and multiplicities $[F(Z):c]$, $[F(Z):\rho]$; the Ng–Schauenburg formula with $\dim Z=\dim F(Z)$ in the chosen spherical dimensions (read with $\mathrm{FPdim}$ in the pseudo-unitary case); $\nu_1(V)=[V:\mathbf 1]$; $\nu_2(c)=\delta_{c,\mathbf 1}$ on $K$ (NS Cor. 8.2(ii)); $\nu_2(\rho)=\pm1$. The theorems `kappa_eq_N : κ = N` and `nearGroup_k_eq_one` are proved (helper lemmas `s_mod_eight`, `discriminant_ne_zero`, `sigma_d` via `cyclotomic_two_neg`, `sigma_theta`; then the sums $A_j,B_j,C_j$ from the indicator formula and `nearIntegral_kappa_eq_of_indicator`); the proof was delegated to gpt-6-astra with the statement region frozen and was re-verified in the main workflow. What is **not** formalized is the derivation of these fields from a spherical fusion category: Mathlib has `Center` and `Simple`, but no spherical structure and no developed theory of the finite simple data, twists and indicators of the centre of a fusion category, so the fields are the interface to the literature (Ng–Schauenburg Thm 4.1 and Cor. 8.2(ii), the BNRW Cauchy theorem, the chosen spherical dimensions with $\dim Z=\dim F(Z)$, which is pseudo-unitarity $\dim=\mathrm{FPdim}$ only in the canonical specialization, and the Galois theory of $\mathbb Q(\zeta_M)$ for $\sigma_2$). With `d` read as $\mathrm{FPdim}\,\rho$ the interface covers the pseudo-unitary case; with `d=\dim\rho$ and $\dim c=d_c$ (from $c\rho=d_c\rho$, $\dim\rho\ne0$) it covers every spherical structure, either root. The interface is weaker than genuine categorical data (no multiplication on `K`, no positivity of `dK`, no actual centre or forgetful functor), which only weakens the hypotheses of the conditional theorem. `NearIntegralCyclotomic.lean` replaces `Odd M`, `σ`, `hσ` by $E=\mathbb Q(\zeta_M)$ and the numerical consequence of the Cauchy theorem (the prime divisors of $M$ divide $N(\kappa^2+4N)$) and derives the rest (Mathlib's `autEquivPow`); `FibonacciIndicator.lean` inhabits the interface with the Fibonacci centre's data (joint satisfiability), a model the gpt-6-astra reviewer verified independently by reduction modulo $\Phi_5$.
11. **Square-moment certificates (plan).** (a) `RealizesMoments W P₁ P₂`: nonnegative rational weights on roots of unity with total mass $W$ and first two power moments $P_1,P_2$; the duality lemma (a rational-linear functional $L$ with $L(\xi,\xi^2)\le1$ on all roots of unity and $L(P_1,P_2)>W$ refutes realizability) is finite-sum linearity. (b) The quadratic-subfield coordinates of the averaged roots: the rational coordinate is $\mu(n)/\varphi(n)$ (`trace_primitiveRoot_div_finrank`, done), the $\sqrt s$ coordinate is an induced quadratic Gauss sum, with the repaired sign rule for odd $n$. (c) A conductor-uniform bound $|f(\xi)|\le C/\varphi(n)$ and an explicit cutoff, so that the check over all orders becomes finite. (d) Per-ring exact certificates ($C_4{+}12$ first), with Fibonacci and $C_3{+}6$ as regression controls. Status: (a) is in Lean (`MomentDuality.lean`, `CentreDataEven.weak_duality`: for a supplied `CentreDataEven`, any $\mathbb Q$-linear certificate functionals on $\mathbb Q(\zeta_M)$ bounded by $1$ on the $M$-th roots of unity give $\Lambda_1(P_1)+\Lambda_2(P_2)\le W$, with the branch form of $P_2$); the reduction identities of §4.4 ($B_j=\kappa t_j$, $A_j=2Nt_j$, $P_j$, $W$; steps (i)–(iv) of the categorical reduction in algebraic form, with the equivariance, the induced unit $V$ and the index-zero moments as hypotheses) are in Lean (`SquareMoment.lean`, 2026-09-29); (b)'s rational coordinate is in Lean in general (`rational_coordinate_galoisAverage`: the Galois average over any quadratic subfield has rational part $\mu(m)/\varphi(m)$, from `trace_primitiveRoot_div_finrank` and the tower law of traces, `GaloisAverage.lean`); (b)'s quadratic coordinate, (c) and (d) are proved on paper with explicit constants (§4.4, *Tail bound and exact certificates*) and checked by exact rational arithmetic in Python, not in Lean. The automorphism exchanging the roots is constructed in `GaloisExchange.lean` (`exists_aut_exchange_roots_cyclotomic`: for irrational $d$ in $\mathbb Q(\zeta_M)$, some $\sigma$ has $\sigma(d)=\kappa-d$ and $\sigma(\zeta)=\zeta^u$, $(u,M)=1$). The passage from the centre inputs to the square-moment problem is in Lean as well (`EvenBridge.lean`, item 17: `CentreDataEven.moments_at` and `mass`). Not yet in Lean: the $\sqrt s$-coordinate of the Galois average (the induced quadratic Gauss sum and its bound $\lvert b\rvert\le h/\varphi(m)$), the certificate functionals as coordinate maps uniform in $M$, the tail bound and the per-ring certificate checks.
12. **Done (2026-09-29): pivotal and spherical structures** (`Pivotal.lean`, standalone on Mathlib's `RigidCategory`; delegated to gpt-6-astra and re-verified). `PivotalStructure` is a natural isomorphism $X\cong X^{**}$ with explicit unit and tensor comparisons (built from Mathlib's `rightDualTensorIso`, `rightDualIso` and adjoint mates; the rigid structure's right-dual instance is given raised priority, globally since the 2026-09-29 review found that importing files would otherwise elaborate $(\mathbf 1)^*$ with Mathlib's unit instance and mismatch `piv`), and the traces are the two pivotal traces of Ng–Schauenburg §2 in Mathlib's `ExactPairing` conventions; `trR`/`trL` are the two pivotal traces in Mathlib's `ExactPairing` conventions, `SphericalStructure` asks that they agree. Proved: cyclicity, conjugation invariance, isomorphism invariance of $\dim$, $\dim\mathbf 1=1$, additivity and $\mathbb C$-linearity of the trace, and $\dim(X\otimes Y)=\dim X\cdot\dim Y$ under the spherical axiom (the purely pivotal statement for `dimR` was attempted and not closed). This is the first step of the categorical bridge to item 10; item 13 is the second.
13. **Done (2026-09-29): the dimension character of a spherical realization** (`SphericalRealization.lean`; delegated to gpt-6-astra and re-verified). `SphericalRealization R` is a `FusionRealization` with a `SphericalStructure`. Since the unit is simple, $\mathrm{End}\,\mathbf 1$ is one-dimensional (Schur), which gives a multiplicative $\mathbb C$-linear scalar map `sc`, and `dimS i := sc (dim (S i))`. Proved: $\dim$ is additive over finite biproducts; the multiplicity of $S_k$ in any decomposition of $X$ equals $\dim\mathrm{Hom}(S_k,X)$; $\dim X^*=\dim X$ (from the pivotal unit and tensor compatibilities); and the character laws `dimS_unit`, `dimS_mul` ($\dim_i\dim_j=\sum_kN_{ij}^k\dim_k$) and `dimS_dual`. So every spherical realization of $R$ carries a ring character $\dim:K_0(R)\to\mathbb C$ with $\dim_{\mathbf 1}=1$; for a rank-one extension $R(K,\kappa)$ the absorption identity $c\rho=d_c\rho$ gives $\dim c\cdot\dim\rho=d_c\dim\rho$, hence $\dim c=d_c$ once $\dim\rho\neq0$. Item 14 supplies the non-vanishing and the absorption identities, and item 15 assembles the bridge; what remains categorical is exactly the content of `CentreData`.
14. **Done (2026-09-29): non-vanishing of dimensions and the absorption theorem** (`DimNeZero.lean`, `RankOneAbsorption.lean`, `RankOneSpherical.lean`; delegated to gpt-6-astra and re-verified). `dimS_ne_zero`: in a spherical realization every labelled simple has nonzero dimension (the elementary argument that precedes ENO Thm 2.3, which itself concerns squared norms and the global dimension: $\mathrm{Hom}(\mathbf 1,X\otimes X^*)$ and $\mathrm{Hom}(X\otimes X^*,\mathbf 1)$ are one-dimensional by `mult` and the pairing axiom, the coevaluation and the pivotal evaluation are nonzero by the zigzag identities, and the unit summand of $X\otimes X^*$ shows the composition pairing is nonzero). `IsRankOneExtension R X` records a rank-one extension by two conditions ($X\ne\mathbf 1$; $N_{cX}^e=0$ for $c,e\ne X$), from which self-duality of $X$, the absorption coefficients and the fact that $K=B\setminus\{X\}$ is a fusion subring (`isSubring_compl`) and positivity $d_c\ge1$ of the absorption coefficients (`one_le_coeff`, from associativity of $(cX)X=c(XX)$ at the coefficient of $c$) follow; the last two were added after the 2026-09-29 review. `dimS_eq_coeff` and `dimS_X_quadratic` then give, for every spherical realization of $R(K,\kappa)$, $\dim c=d_c$ for $c\in K$ and $d^2=N+\kappa d$ for $d=\dim X$: exactly the fields `dK`, `N`, `κ`, `d`, `hd` of the indicator interface (item 10), now derived from a spherical realization rather than assumed. What the interface still assumes and Mathlib cannot yet supply: the Drinfeld centre's finite list of simples with their twists, the forgetful multiplicities, the Ng–Schauenburg indicator formula, the indicator normalizations and second-indicator values, the NS Cor. 8.2(ii) restriction on $K$, the Cauchy divisibility, cyclotomic membership, and the auxiliary squarefree and modulus choices; item 15 collects these as `CentreData`.
15. **Done (2026-09-29): the spherical bridge** (`SphericalBridge.lean`; delegated to gpt-6-astra and re-verified). `CentreData E X`, for a spherical realization `E` of a ring with distinguished `X`, collects in $\mathbb C$ the inputs about $Z(\mathcal C)$ that Mathlib cannot yet construct: the finite set of centre labels, twists of order dividing a common multiple $M$ of the twist order and $s$ whose prime divisors divide $N(\kappa^2+4N)$ (the BNRW Cauchy consequence; $M$ is therefore odd when $N$ and $\kappa$ are, which is derived rather than assumed; with a primitive root $\zeta\in\mathbb C$), the forgetful multiplicities, the indicators with the Ng–Schauenburg formula ($\dim Z=\dim F(Z)$, $\dim\mathcal C=\sum_k\dim(S_k)^2$), $\nu_j(\mathbf 1)=1$, $\nu_1(V)=0$ for $V\neq\mathbf 1$, $\nu_2=\pm1$ on self-dual and $0$ on non-self-dual simples, NS Cor. 8.2(ii) for the odd-dimensional integral part, the BNRW Cauchy divisibility, and membership of twists, $\dim X$ and indicators in $\mathbb Q(\zeta)$. `CentreData.toCyclotomicData` builds a `NearIntegralCyclotomicData` over $\mathbb Q(\zeta)\subset\mathbb C$ (proved to be a cyclotomic extension from the primitive root), with every ring-side field derived from the realization by items 13–14 ($d_c=N_{XX}^c$, $N=\sum d_c^2$, $\kappa=N_{XX}^X$, $d=\dim X$, $d^2=N+\kappa d$, the unit coefficient, the sum splittings). Hence `CentreData.kappa_eq_N`: **for every spherical realization of a rank-one extension with odd $N$ and $\kappa$, and every `CentreData`, $\kappa=N$** (Corollary 4.5), and `CentreData.k_eq_one` (Theorem 4.4). The Lean statement takes an actual `SphericalRealization` parameter, assumes the rank-one and parity hypotheses, and takes the listed centre facts as supplied data whose existence is not formalized (the 2026-09-29 gpt-6-astra review classified each field as a literature statement, a consequence, or an auxiliary convention, the index-zero indicators being the auxiliary extension $\nu_0=\dim$); for such data $\kappa=N$ is forced; the mathematical content that remains unformalized is the construction of `CentreData` from the realization (the theory of $Z(\mathcal C)$, its ribbon structure and the indicator formula). Item 16 joins this to the ring-level classification. Carry external theorems as **named hypotheses** (structure fields or explicit arguments), not as `axiom`: Ostrik rank 2, Ostrik arXiv:1309.4822 Thm 4.1, Larson Thm 4.11, Nikshych–Ostrik Thm A.6, Dong–Schopieray Lemmas 4.1 and 4.3 and Prop 4.10, and Izumi (C\* only). Then derive T3.19 and T3.20 as conditional theorems.
16. **Done (2026-09-29): the budget for spherical realizations with odd parameters** (`SphericalBudget.lean`, main workflow). `FPDim.violation_isRankOneExtension` repackages Theorem 3.9 (`violation_structure`): a violator has a maximizer $X$ with `R.IsRankOneExtension X`, $N_{XX}^X=M$ and $2N+1\le\kappa$, where $N=\mathrm{FPdim}K$ and $\kappa=M$ (the threshold $M\ge3N-\operatorname{rank}K+1$ together with $\operatorname{rank}K\le N$). `no_centreData_of_violation`: for a spherical realization $E$ of a violator, that $X$ has $N<\kappa$, and if $N$ and $\kappa$ are odd then `CentreData E X` is empty, because Corollary 4.5 (`CentreData.kappa_eq_N`) would give $\kappa=N$. `budget_of_centreData_odd`: if every rank-one maximizer of $R$ has odd $N,\kappa$ and centre data for $E$, then $R$ satisfies MB. This is the Lean form of the odd/odd half of Theorem 4.4's consequence for MB (§4.4), stated for spherical fusion realizations and conditional on the Drinfeld-centre inputs; the even-parity exclusions (square-moment certificates) and the construction of `CentreData` remain outside Lean. The converse is `FPDim.rankOne_budget_iff`: for a rank-one extension, MB holds iff $\kappa\le3N-\operatorname{rank}K$, with the integrality and coefficient hypotheses of `rankOneExtension_budget_iff` discharged by absorption (`d_eq_coeff`); so Theorem 3.9 is available in both directions in the vocabulary of the bridge.
17. **Done (2026-09-29): the even-parity bridge** (`SquareMoment.lean`, `GaloisExchange.lean`, `EvenBridge.lean`; delegated to gpt-6-astra in three packages and re-verified). `SquareMoment.lean` is the algebraic core of §4.4's *square moments* in any field of characteristic zero: from the indicator equations and the equivariance $\sigma(t_j)=t_{uj}$ of an automorphism exchanging the roots $d,d'$ and fixing the coefficients $a_Z,b_Z$, $B_{uj}=\kappa t_{uj}$, $A_{uj}=2Nt_{uj}$, and with $w_Z=(b_Z-ka_Z/2)^2$ the completed-square identity for $P_{uj}$ and, assuming the index-zero moments $(A_0,B_0,C_0)$, the mass $W$ (two summands with $(a,b)=(1,0),(1,k)$ removed). `GaloisExchange.lean` constructs the automorphism: in a finite Galois extension of $\mathbb Q$ an irrational root of $d^2=N+\kappa d$ is moved by some automorphism, which must send it to $\kappa-d$; in $\mathbb Q(\zeta_M)$ that automorphism acts on $\zeta$ by $\zeta\mapsto\zeta^u$ with $(u,M)=1$. `EvenBridge.lean` defines `CentreDataEven` (the centre interface plus $\kappa=Nk$, $\nu_0=\dim$, the centre's unit, Ostrik's induced-unit summand $V$ with $F(V)=\mathbf 1+kX$, and NS Thm 4.1 for the integral part with integer centre dimensions; each field's docstring says whether it is a literature input, a consequence, or a convention) and proves `moments_at` and `mass`: given `D : CentreDataEven E X`, for a spherical realization $E$ of a rank-one extension with $\dim X\notin\mathbb Q$, the weights $w_Z$ on the centre labels other than $\mathbf 1,V$ have total mass $W=2N+(N^2-1)k^2/2$ and moments $\sum_Zw_Z\theta_Z^m=(2d-\kappa)(\nu_m(X)-kt_m/2)-k^2/2$ for every $m$. This formalizes the numerical consequences of steps (i)–(iv) of §4.4's categorical reduction, conditional on `CentreDataEven`: absorption and the equivariance are derived (the latter from the integral-part formula), and the mass from $\nu_0=\dim$ and the dimension quadratic; the centre inputs and the induced-unit summand remain supplied hypotheses, and no centre object is constructed. What remains for a Lean-checked conditional exclusion (emptiness of `CentreDataEven E X`): the weak-duality lemma, the Galois-averaged coordinates of roots of unity in $\mathbb Q(\sqrt s)$, the tail bound, and the per-ring certificate checks (§4.4, *Tail bound and exact certificates*), all currently on paper and checked by exact rational arithmetic in Python; a categorical exclusion would in addition require constructing `CentreDataEven E X` from the realization.
18. **Done (2026-09-29): Theorem 3.19 in its irrational-$d_X$ formulation, as a conditional Lean theorem** (`SharpForm.lean`, main workflow; reviewed read-only by gpt-6-astra, no Lean issues). From `rankOne_budget_iff` and $1\le\operatorname{rank}K\le N$ (the unit lies in $K$, every $d_c\ge1$): for a rank-one extension with $\kappa=Nk$ the budget fails iff $k\ge3$ (`rankOne_not_budget_iff_three_le`), and with $N\mid\kappa$ the budget holds iff $\kappa\le2N$ (`rankOne_budget_iff_kappa_le`). `conjecture_iff_sharp` states Theorem 3.19 with Dong–Schopieray Lemma 4.3 carried as the named hypothesis `hDS` (for every categorifiable rank-one extension with irrational $d_X$, $N\mid\kappa$): `Conjecture` is equivalent to the sharp bound $\kappa\le2N$ for every such ring (the report's statement over all near-integral categories is equivalent, since a rational $d_X$ is an integer $n$ with $N=n(n-\kappa)>\kappa$; when $\kappa=0$ the divisibility $N\mid0$ is automatic, so `hDS` asks no more than Lemma 4.3); `conjecture_of_sharp` is the half that needs no divisibility (the sharp bound implies the conjecture, because a violator is a rank-one extension with irrational $d_X$ and $\kappa\ge2N+1$ by `violation_isRankOneExtension`, which now also returns the irrationality). `dimS_not_rational` transfers irrationality from the FP dimension to the spherical dimension of $X$ (both are roots of $x^2=N+\kappa x$; a rational spherical root would make $d_X\in\{q,\kappa-q\}$ rational), so the hypothesis of the even-parity bridge is available for every spherical realization of a violator. Not formalized: Lemma 4.3 itself (its proof uses the canonical spherical structure of DS Lemma 4.1 and Dong–Chen–Wang Thm 4.5). `EvenBudget.lean` composes the chain: `even_moments_of_violation` (a violator's maximizer has irrational spherical dimension in every spherical realization, and every `CentreDataEven` for it satisfies $P_m$, $W$ and the first-moment bound) and `no_centreDataEven_of_violation` (for a supplied spherical realization $E$, if $\kappa=Nk$ and the maximizer fails the first-moment bound evaluated at $\dim_EX$, then `CentreDataEven E X` is empty; the bound depends on the spherical root and nothing transfers between realizations), the even-parity analogue of `no_centreData_of_violation` for the weakest certificate. The weakest certificate, the triangle inequality on the first moment, is in Lean (`MomentBound.lean`): the weights are quarter squares of integers and the twists have modulus one, so, under the rank-one and irrationality hypotheses, $(k/2)\lvert2d-\kappa+k\rvert\le W$ is necessary for `CentreDataEven E X`, and `no_centreDataEven_of_first_moment` turns a strict failure of this bound into `IsEmpty (CentreDataEven E X)`.

---

## 12. References

URLs are given as supplied in the source material. Entries marked "no URL" were cited in that material without a link.

1. P. Etingof, D. Nikshych, V. Ostrik, *On fusion categories*, Ann. of Math. 162 (2005) 581–642. https://arxiv.org/abs/math/0203060
2. P. Etingof, S. Gelaki, D. Nikshych, V. Ostrik, *Tensor categories* (EGNO), AMS. Cited: Prop. 3.3.6, Prop. 4.14.6 (components of a faithful grading have equal FP dimension), Thm 5.3.12, Thm 7.16.6, Thm 9.1.4. No URL; theorem numbers not re-verified.
3. V. Ostrik, *Fusion categories of rank 2*, Math. Res. Lett. 10 (2003) 177–183. https://arxiv.org/abs/math/0203255
4. V. Ostrik, *Pivotal fusion categories of rank 3*, with Appendix by D. Nikshych and V. Ostrik, Mosc. Math. J. 15 (2015) 373–396. https://arxiv.org/abs/1309.4822
5. V. Ostrik, *Remarks on global dimensions of fusion categories*. https://arxiv.org/abs/1804.08761
6. V. Ostrik, *Introduction to fusion categories, II*, SLMath workshop lecture notes (note-taker's transcription). https://legacy.slmath.org/workshops/906/schedules/27876/documents/50401/assets/88332 Secondary source only (§4.2 item 2); the primary statement of the finiteness problem is ref. 8, §1.
7. H. K. Larson, *Pseudo-unitary non-self-dual fusion categories of rank 4*, J. Algebra 415 (2014) 184–213. https://arxiv.org/abs/1401.1879
8. A. Schopieray, *Categorification of integral group rings extended by one dimension*, J. London Math. Soc. 108 (2023) 1617–1641. https://arxiv.org/abs/2208.07319
9. Z. Dong, A. Schopieray, *near-integral fusion categories* (Lemmas 3.2, 4.1, 4.3; Props 3.3, 4.4, 4.10). https://arxiv.org/abs/2407.15955
10. J. Dong, H. Chen, Z. Wang (Dong–Chen–Wang), MR fusion categories (Thm 4.5, Lemma 6.1, Thm 6.3), J. Algebra 604 (2022). https://arxiv.org/abs/2109.08787
11. D. E. Evans, T. Gannon, *Near-group fusion categories and their doubles*, Adv. Math. 255 (2014) 586–640. https://arxiv.org/abs/1208.1500
12. M. Izumi, *A Cuntz algebra approach to the classification of near-group categories*, Proc. Centre Math. Appl. ANU 46 (2017) 222–343. https://arxiv.org/abs/1512.04288
13. Z. Liu, S. Palcoux, J. Wu, *Fusion bialgebras and Fourier analysis*, Adv. Math. 390 (2021) 107905. https://arxiv.org/abs/1910.12059
14. P. Etingof, D. Nikshych, V. Ostrik, *On a necessary condition for unitary categorification of fusion rings*. https://arxiv.org/abs/2102.13239
15. P. Bruillard, S.-H. Ng, E. Rowell, Z. Wang, *Rank-finiteness for modular categories*, J. Amer. Math. Soc. 29 (2016) 857–881. https://arxiv.org/abs/1310.7050
16. S. Gelaki, D. Nikshych, *Nilpotent fusion categories*. https://arxiv.org/abs/math/0610726
17. C. Edie-Michell, M. Izumi, D. Penneys, *Classification of $\mathbb Z/2\mathbb Z$-quadratic unitary fusion categories*, Quantum Topol. 16 (2025) 493–568. https://arxiv.org/abs/2108.01564
18. Y. Meng, Z. Yu, *Classification of some $\mathbb Z/2\mathbb Z\times\mathbb Z/2\mathbb Z$-quadratic fusion categories of rank 6* (Aug 2026 preprint). https://arxiv.org/abs/2608.06064
19. P. Grossman, M. Izumi, *Infinite families of potential modular data related to quadratic categories*, Comm. Math. Phys. 380 (2020) 1091. https://arxiv.org/abs/1906.07397
20. S.-H. Ng, E. C. Rowell, X.-G. Wen, *Classification of modular data up to rank 12*. https://arxiv.org/abs/2308.09670
21. Z. Liu, *Yang–Baxter relation planar algebras*. https://arxiv.org/abs/1507.06030
22. Z. Yu, *On the center of near-group fusion category of type $\mathbb Z_3+6$*. https://arxiv.org/abs/2312.12195
23. T. Gannon, A. Schopieray, H. Yadav, *On Haagerup–Izumi fusion categories* (Sep 2026 preprint). https://arxiv.org/abs/2609.25185
24. Z. Yu, Q. Zhang, *Realizing modular data from centers of near-group categories*. https://arxiv.org/abs/2412.20763
25. J. Lim, *Noncommutative Minkowski integral inequality and a unitary categorification criterion for fusion rings* (Jan 2026). https://arxiv.org/abs/2601.13490
26. G. Vercleyen, J. K. Slingerland, fusion-ring enumeration. https://arxiv.org/abs/2205.15637
27. AnyonWiki fusion-ring database. https://github.com/anyonwiki/AnyonWikiDatabase
28. AIM problem list "Classifying fusion categories". http://aimpl.org/fusioncat/2/
29. P. Grossman, N. Snyder, Haagerup Morita class and Asaeda–Haagerup. https://arxiv.org/abs/1102.2631 and https://arxiv.org/abs/1202.4396
30. P. Grossman, M. Izumi, N. Snyder, Asaeda–Haagerup Morita class. https://arxiv.org/abs/1501.07324
31. P. Grossman, S. Morrison, D. Penneys, E. Peters, N. Snyder, extended Haagerup Morita class. https://arxiv.org/abs/1810.06076
32. P. Grossman, M. Izumi. https://arxiv.org/abs/1501.07679
33. M. Izumi, H. Tucker (extra-special near-groups). https://arxiv.org/abs/1908.01655
34. Huang (odd-$N$ Haagerup–Izumi, Sep 2026 preprint). https://arxiv.org/abs/2609.15986
35. Radchenko, Wheeler (non-unitary $\mathbb Z/n\times\mathbb Z/m$ near-groups, Sep 2026 preprint). https://arxiv.org/abs/2609.21892
36. A. Schopieray, *Irrational braided generalized near-groups*, Canad. Math. Bull. (2023), doi:10.4153/S0008439523000334. https://arxiv.org/abs/2212.14009
37. A. Schopieray, greedy fusion rings. https://arxiv.org/abs/2607.13126
38. Z. Yu, generalized near-groups. https://arxiv.org/abs/2004.08735
39. Alekseyev, Bruns, Palcoux, Petrov, integral modular data up to rank 13. https://arxiv.org/abs/2302.01613
40. Liu, Palcoux, Ren, multiplicity-free fusion rings of rank $\le6$. https://arxiv.org/abs/2010.10264
41. A. Kirillov Jr., V. Ostrik, ADE quantum subgroups. https://arxiv.org/abs/math/0101219
42. Drinfeld, Gelaki, Nikshych, Ostrik (DGNO), braided fusion categories. https://arxiv.org/abs/0906.0620
43. Davydov, Müger, Nikshych, Ostrik (DMNO), Witt group / étale algebras. https://arxiv.org/abs/1009.2117
44. Huang, Kirillov, Lepowsky, conformal-embedding algebras. https://arxiv.org/abs/1406.3420
45. D. Tambara, S. Yamagami (1998); P. Etingof, S. Gelaki, V. Ostrik (fusion categories of dimension $pq$, Cor. 7.4); J. Siehler; A. Masuoka (semisimple Hopf algebras of dimension 8); M. Izumi (Longo–Rehren II, 2001); M. Asaeda, U. Haagerup (1999). No URLs.
46. J. E. Thornton, *Generalized near-group categories*, PhD thesis, University of Oregon (2012); Thm III.2.6 (near-group categories are spherical and $\phi$-pseudounitary), Thm IV.3.6 (generalized near-groups). https://scholarsbank.uoregon.edu/xmlui/bitstream/handle/1794/12450/Thornton_oregon_0171A_10446.pdf (read 2026-09-28; extract `scratch/lit/thornton_thesis_2012.txt`).
47. P. G. Budinski, *Exotic fusion categories and their modular data*, MSc thesis, University of Alberta (2021). **Not obtained**; cited via Yu–Zhang, Ng–Rowell–Wen and Schopieray.
48. Found by the 2026-09-28 searches but **not read**: arXiv:2509.06320 (Casimir number and formal codegree of Haagerup–Izumi fusion rings); arXiv:2507.07023 (integral Grothendieck rings up to rank 5); arXiv:2609.23559 (strictly weakly integral fusion categories of rank 6).
49. Parallel campaign session tqft-mult-30 (untrusted research reports): experiments `budget-final-audit`, `budget-group-rings`, `budget-quantum-rings`, `budget-near-obstructions`, `budget-centre-reductions`, `budget-root-moments`.
50. J. Siehler, *Braided near-group categories*. https://arxiv.org/abs/math/0011037
51. J. E. Thornton, *On braided near-group categories*. https://arxiv.org/abs/1102.4640 (Prop. 1.4, Thm 1.5).
52. D. Barter, C. Jones, H. Tucker, *Eigenvalues of rotations and braids in spherical fusion categories*, J. Algebra (2018), doi:10.1016/j.jalgebra.2018.08.011. https://arxiv.org/abs/1611.00071
53. Campaign session tqft-mult-31 (untrusted research report): experiment `braided-gap-escalation` v0001/0001, run `tqft-mult-31-20260928-174926`; the source of the braided dimension gap conjecture (§5).
54. V. Ostrik, *Pre-modular categories of rank 3*. https://arxiv.org/abs/math/0503564 (Thm 3.5 and the Remark after it).
55. P. Bruillard, *Rank 4 premodular categories*. https://arxiv.org/abs/1204.4836 (Prop. 4.5, Thm 4.11).

*Local artifacts.* All paths are under `<data>/work/multiplicity-budget/scratch/` unless stated otherwise. Here `<data>` is the campaign's machine-local data directory.

- Exact re-check of every slack in this report: `report-check/slack_table.py`. Independent referee re-check: `referee-report/indep_check.py`. Theorem H pre-screen: `referee-report/thmH_test.py`.
- This revision: `report-revise/revision_checks.py` (new numbers), `report-revise/dup_check.py`, `dup_check2.py`, `dup_check3.py` (distinctness of the session-28 double rings, using `dpr_regen.py`, a copy of the session-28 method code that returns $N$), and the recorded outputs `report-revise/*_output.txt`: the axiom audit, `lake build`, `indep_check`, `slack_table` and `revision_checks`.
- Ring-core proofs and enumerations: `lemmas.py`, `fring.py`, `enum_rings.py`, `check_rkm.py`, `near_group_grid.py`, `weakly_integral_check.py`, `structure_check.py`.
- Near-group proofs: `ng_exact.py`, `enum.c`, `ng-rank-agent/`.
- Equivalent forms and physics: `equiv-forms/`.
- Referee scripts: `referee_ringcore/`, `referee-ringcore/`, `referee-ng/`, `referee-logic-ng/`, `referee-logic-forms/`, `referee-forms-physics/`, `referee-forms-physics-v2/`.
- Hunts: `nearquad/`, `lie.py` with `qg_out/` and `ca_out/`, `aw_*.py`/`vs_*` outputs, `hunter-cx/`.
- Literature extracts: `*.txt`, `lit/`, `litcheck/`.
- Session-28 audit: `<data>/work/dsh-runs/tqft-mult-28-20260928-162533/method-experiments/budget-campaign-audit` and `.../budget-near-group-controls`. The session-30 experiments are under `<data>/work/dsh-runs/tqft-mult-30-20260928-170255/method-experiments/`.