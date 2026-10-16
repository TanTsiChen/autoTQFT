# A13 — status of `A13.lean`

All statements and definitions that were already in the file are unchanged. The
file builds. The only remaining `sorry`s are the two Part II alternatives
(`a13_modular_branching` and `not_a13_modular_branching`). Every proved declaration
depends only on `propext`, `Classical.choice` and `Quot.sound`, as checked with
`#print axioms`.

## Part I — fully proved

| Lean name | Content |
|---|---|
| `cross_eq_sum` | \(\Delta_t=\sum_{i,\alpha}(x_i-y_\alpha)(x_iy_\alpha)^t\) |
| `mom_logconvex` | \(P(t+1)^2\le P(t)P(t+2)\); proved through \(2(P_tP_{t+2}-P_{t+1}^2)=\sum_{i,j}(x_ix_j)^t(x_i-x_j)^2\) |
| `cross_nonneg_of_separated` | \(\min x\ge\max y\Rightarrow\Delta_t\ge0\) for every \(t\) |
| `cross_nonneg_of_const_child` | constant child: \(\Delta_0\ge0\Rightarrow\Delta_t\ge0\) for every \(t\) |
| `cross_eventually_pos` | eventual positivity. \(\Delta_t/M^t\) converges to a positive limit, where \(M=x_{i_0}\max y\) |
| `cross_nonneg_iff_ratio` | the ratio form |
| `cross_nonneg_prod` | closure under Deligne products |
| `cross_nonneg_trans` | closure under composition |
| `metaplectic_a13` | the \(SO(N)_2\to\mathrm{Vec}_{\mathbb Z_N}\) family. The hypothesis `hodd` is not used: the inequality holds for every \(N\ge3\) |
| `bookkeeping_counterexample` | \(\Delta_0=-7056\) |

Two small helper lemmas were added: `mom_pos` and `mom_prod`.

## Part II — still open. Partial results proved as new theorems

New definitions and theorems, all proved. They are placed before the two open
statements and do not use them.

* `UModData.s0_pos`, `s0_eq`, `S_symm`, `spec_pos`, `spec_le_spec_zero`: basic facts.
  In particular \(x_i\le x_0=\dim C\).
* `Branching.vacuum_row`: \(S^D_{0\alpha}=\sum_i b_{i\alpha}S^C_{0i}\), which is \(b^Td=a\,e\).
* `Branching.col_zero`: column \(0\) of \(S_Cb=bS_D\), which is \(S_CA=b\,S^D_{0\cdot}\).
* `Branching.spec_le_of_ne_zero`: **support inequality**. If \(b_{i\alpha}\neq0\) then
  \(y_\alpha\le x_i\).
* `Branching.spec_zero_le`: \(\dim D\le\dim C\), that is, \(a\ge1\).
* `Branching.cross_eq_zero_of_dim_eq`: **rigidity at \(a=1\)**. If \(\dim C=\dim D\), then
  \(b\) is a permutation matrix that matches the first rows. So the two spectra
  coincide and \(\Delta_t=0\) for every \(t\).
* `a13_modular_branching_eventually`: **eventual A13 for modular branching data.**
  For every \((C,D,b)\) there is \(T\) with \(\Delta_t\ge0\) for all \(t\ge T\).
* `a13_modular_branching_of_dim_le_a`: if every \(d_i\le a\), meaning
  \(S^C_{0i}\le S^D_{00}\), then A13 holds at every genus.
* `UModData.trivial`, `Branching.refl`, `branching_data_exist`: the hypotheses of
  Part II can be satisfied, so `a13_modular_branching` is not vacuous.

### Is Part II mis-formalized?

I found no problem. The structure `UModData` contains the standard axioms of unitary
(pseudo-unitary) modular data. `Branching` is exactly the type-I branching datum, and
every genuine condensation produces one, with \(b_{i\alpha}=[\mathrm{Res}\,\alpha:i]\).
The normalization \(x_i=1/S_{0i}^2=\dim C/d_i^2\) matches the paper. The hypotheses
are consistent, because `branching_data_exist` exhibits an instance. They are also
not strong enough to make the claim easy: the intertwining does not imply
\(be\le d\), and it does not imply any closed form for \(Z_g(D)\) in terms of \(C\).

### Insight: what the hypotheses actually give

1. **Only two rows of the intertwining are used** in everything proved so far: the
   vacuum row (\(b^Td=ae\)) and column \(0\) (\(S_CA=bS^D_{0\cdot}\)). Combined with
   \(b\ge0\) and \(d_i\ge1\), they give \(a\ge1\), the support inequality,
   \(a=1\Rightarrow\) permutation, and eventual positivity. The twist hypothesis
   `intertwine_T` is **not used anywhere**. The full \(S\)-intertwining enters only
   through these two rows.
2. **What the remaining inequality needs.** By `cross_nonneg_of_const_child` and the
   ratio form, the case of a pointed child is equivalent to the genus-1 inequality
   \(a^2\cdot\mathrm{mean}_i\,d_i^{-2}\ge1\). The support inequality only controls rows
   with \(b_{i\cdot}\neq0\), where \(d_i\le a\). The deficit therefore comes entirely
   from *confined* parent simples (zero rows of \(b\)) with \(d_i>a\). A proof has to
   bound the number and the dimensions of confined simples from the full intertwining.
   Here is the categorical model of such a bound. For a \(\mathbb Z_2\) simple-current
   condensation, the number of twisted-sector simples equals the number of fixed
   points of the \(\mathbb Z_2\) action on \(D\). With that count, the genus-1
   inequality holds with a margin of \(4h+8h^2/g\) in the pointed case. This was
   checked by hand, not formally. The bookkeeping counterexample breaks exactly this
   count: it has 31 dimension-2 rows that each restrict to two *distinct* invertibles.
3. **Useful operator identities.** \(G=b^Tb\) commutes with \(S_D,T_D\), and
   \(Z=bb^T\) commutes with \(S_C,T_C\), with \(Z_{00}=1\). Also
   \(H_Cb-bH_D=S_CKS_D^{*}\), where \(K_{i\alpha}=b_{i\alpha}(x_i-y_\alpha)\ge0\)
   entrywise. This is the operator form of the support inequality. But \(\Delta_t\) is
   a trace over the *whole* space \(\mathbb C^{n\times m}\), and the intertwining only
   constrains the image of \(b\). Closing the gap needs a positivity statement for the
   complement of that image, and I could not derive one.
4. **No counterexample was found or built.** A counterexample at the level of modular
   data would have to violate the confined-sector count above while still satisfying
   the intertwining of the \(SL_2(\mathbb Z)\) representations. I know of no such data.
   Checking a candidate formally would also mean verifying exactly, in Lean, unitarity,
   \((ST)^3=pS^2\) and Verlinde integrality for algebraic matrices. That has not been
   attempted.

## What remains

* `a13_modular_branching`: open (`sorry`).
* `not_a13_modular_branching`: open (`sorry`). At most one of the two can be proved.
