The route is **coend trace → matching of dual Hopf degrees → pointed Morita reduction when its simplicity criterion holds → full non-pointed pentagon for the survivors**.

This yields an on-paper exclusion of both requested \(\operatorname{Rep}(S_3)\) cases. **A uniform reduction or obstruction for every non-pointed \(K\) remains unproved.** Detailed proofs and 17 formalization targets are in [NONPOINTED_ROUTE.tex]($AUTOTQFT_WORK/multiplicity-budget/codex/budget-route4/NONPOINTED_ROUTE.tex).

The principal lemma list is:

1. **Absorption fiber functor.**  
   \[
   \omega(c)=\operatorname{Hom}(X,cX)
   \]
   is faithful, exact, strong monoidal, and has dimension \(d_c\). Thus \(K\simeq\operatorname{Rep}(H)\), with \(\dim H=N\). The fiber functor matters: for \(K=\operatorname{Rep}(G)\), one cannot automatically identify \(H\) with \(\mathbb CG\).

2. **Coend action and spherical character identity — derived on paper.**  
   Set \(A=H^*\). Absorption maps and their normalized right mates define
   \[
   \Gamma:A\longrightarrow\operatorname{End}_{C}(X^2).
   \]
   The partial trace vanishes on every non-unit coefficient coalgebra. Consequently
   \[
   \operatorname{tr}_{C}\Gamma(a)=d^2\lambda(a),
   \qquad \chi_{\mathrm{reg},A}=N\lambda.
   \]
   With \(W_c=\operatorname{Hom}(c,X^2)\) and \(T=\operatorname{Hom}(X,X^2)\),
   \[
   \boxed{\sum_c d_c\chi_{W_c}+d\chi_T
          =(1+kd)\chi_{\mathrm{reg},A}.}
   \]
   This uses spherical traces and composition-dual bases, without positivity.

3. **Regularity and matching of dual degrees — derived on paper.**  
   Comparing irreducible-character multiplicities gives
   \[
   T\simeq k\,\mathrm{reg}_{H^*},
   \qquad \bigoplus_c d_cW_c\simeq\mathrm{reg}_{H^*}.
   \]
   More strongly, every \(W_c\) is simple, and these exhaust the simples of \(H^*\).

   The elementary formalization target is particularly short. If \(n_j\) are the simple degrees of \(H^*\), and \(M_{cj}=[W_c:S_j]\), then
   \[
   Mn=\mathbf d,\qquad M^T\mathbf d=n.
   \]
   Hence
   \[
   d_c=\sum_{j,e}M_{cj}M_{ej}d_e
       \ge d_c\sum_jM_{cj}^{\,2}.
   \]
   Each row contains exactly one \(1\); distinct rows cannot meet. Thus \(M\) is a permutation matrix and
   \[
   \boxed{\{\text{simple degrees of }H\}
          =\{\text{simple degrees of }H^*\}.}
   \]
   This establishes algebra-level matching, not a Hopf self-duality theorem.

4. **Exact \(\operatorname{Rep}(S_3)\) obstruction.**  
   Its fiber functor is unique: a central-type subgroup must have square order dividing \(6\), hence is trivial. Therefore \(H=\mathbb CS_3\) and \(H^*=\mathbb C^{S_3}\).

   For each primitive idempotent \(\delta_g\), the trace identity becomes
   \[
   r_{1,g}+r_{a,g}+2r_{v,g}+d\,t_g=1+kd.
   \]
   Irrationality forces
   \[
   r_{1,g}+r_{a,g}+2r_{v,g}=1.
   \]
   Thus every \(r_{v,g}=0\), contradicting
   \[
   \sum_g r_{v,g}=\dim\operatorname{Hom}(v,X^2)=2.
   \]

   This excludes both spherical roots, uniformly in \(k\).

   | \(k\) | \(\kappa\) | Positive dimension | \(b^Tb\) | Size of \(F^{XXX}_X\) |
   |---:|---:|---|---:|---:|
   | 3 | 18 | \(9+\sqrt{87}\) | 336 | 330 |
   | 4 | 24 | \(12+5\sqrt6\) | 588 | 582 |

   Independently, the exact induction constraints are
   \[
   U^TU=\begin{pmatrix}4&2&3\\2&4&3\\3&3&9\end{pmatrix},
   \qquad U^Tb=\kappa(1,1,2)^T.
   \]

   Checking all fiber functors also excludes the specified tensor categories
   \(\operatorname{Rep}(D_4)\), \(\operatorname{Rep}(Q_8)\),
   \(\operatorname{Rep}(A_4)\), and \(\operatorname{Rep}(\mathrm{Dic}_3)\).
   Some fiber functors for the dihedral group of order \(12\) pass the degree test. These exclusions do **not** automatically cover entire Morita classes.

5. **Correct Heisenberg compression.**  
   \[
   H^*\#H\simeq M_N(\mathbb C).
   \]
   Its simple Schrödinger module has dimension \(N\); its regular module has dimension \(N^2\). The dimensionally correct conclusion is
   \[
   T\simeq S^{\oplus k}\simeq H^*\otimes E,\qquad \dim E=k.
   \]
   Regularity supplies a **transported, noncanonical** Heisenberg action. Identifying this action with intrinsic categorical absorption operators remains unproved. Neither action nor regularity alone bounds \(k\).

6. **Exact pointed Morita reduction criterion.**  
   For a connected separable algebra \(B\in K\), define
   \[
   J_B=\operatorname{End}_{B-B}(BXB).
   \]
   The dual category is a pointed rank-one extension precisely when
   \[
   {}_BK_B\text{ is pointed},\qquad J_B\text{ is simple}.
   \]
   Here \(\dim J_B=(\operatorname{FPdim}B)^2\). When successful,
   \[
   \boxed{N'=N,\qquad \kappa'=\kappa,\qquad k'=k.}
   \]
   Group-theoreticity supplies a pointed dual, but does not supply the required simplicity. Non-group-theoretical \(K\) cannot use this criterion to reach a pointed dual.

7. **Central Tannakian quotient parameters.**  
   A compatible embedding \(\operatorname{Rep}(G)\subset Z(C)\) is required. Merely finding \(\operatorname{Rep}(G)\subset K\) is insufficient.

   Put \(q=|G|\). If the quotient has \(r\) complementary simples, then
   \[
   q=re^2,\qquad F(X)=e\bigoplus_{i=1}^{r}Y_i,\qquad
   \operatorname{FPdim}Y_i=\frac{\operatorname{FPdim}X}{re},
   \qquad qr\mid N.
   \]
   Thus \(qr=(re)^2\) is a square divisor of \(N\). In particular, squarefree \(N\) forbids any nontrivial compatible lift.

   Rank one survives exactly when \(r=1\). Then
   \[
   \boxed{N'=N/q,\qquad \kappa'=\kappa/e,\qquad k'=ek.}
   \]
   The parity condition is preserved. The supplied Izumi paper contains an irrational example with \(r=2\), so preserving rank one cannot be assumed.

8. **Budget compatibility.**  
   If \(s=|\operatorname{Irr}K|\), \(x=\operatorname{FPdim}X\), and \(k\ge3\), the largest fusion coefficient is \(\kappa\), and the budget defect is
   \[
   \mathcal B
   =\kappa-2N+s-1-\frac{\kappa N}{x}
   >\kappa-3N+s-1\ge0.
   \]
   A successful pointed Morita reduction increases this defect by \(N-s\). A rank-one Tannakian quotient remains in the violating range because \(k'=ek\ge3\). The existing `SphericalOfRankOne` theorem supplies spherical realizations after these reductions; spherical Morita invariance need not be assumed.

9. **General recoupling lemma and the unresolved obstruction.**  
   The integral channels still have total dimension \(N\), but each \(c\) contributes \(d_c^2\) channels. The all-\(X\) pentagon contains the correction
   \[
   \sum_{c}\sum_{a,b,h=1}^{d_c}
      Q_{c;ab;ij}\,U^c_{hw;b\ell}\,R_{uv;c;ah},
   \]
   replacing the pointed \(\sum_gQ_gU(g)R_g\).

   The remaining theorem must either produce a pointed Morita reduction for every survivor or exclude solutions of this full, duality-compatible system for \(k\ge3\). **Neither theorem is proved here.**

My ranking is: **coend degree obstruction first; pointed Morita simplicity tests second; full mixed/cubic pentagons third; Tannakian quotients only when an actual central lift is available.**

The [exact checks]($AUTOTQFT_WORK/multiplicity-budget/codex/budget-route4/nonpointed_checks.py) passed in `<local-python-env>`. `TODO.md` and `BUDGET_STATUS.md` were updated. No new Lean verification is claimed.