# Summary of changes for run 486a2d2f-6202-4a81-abef-e6b6f95f8d1d
Part I is fully proved. Part II is still open: neither `a13_modular_branching` nor `not_a13_modular_branching` is proved, and those two `sorry`s are the only ones left in `A13.lean`. I proved several partial results for Part II as new theorems. No existing statement or definition was changed, and every proved result uses only `propext`, `Classical.choice` and `Quot.sound` (checked with `#print axioms`). `A13_STATUS.md` has the details.

**Build note:** `lake build` of `A13` succeeds under Lean v4.28.0, the toolchain the pinned Mathlib commit is built for. The file's toolchain line names Lean v4.35.0-rc3, which is not installed here and could not be downloaded. Because of that, the automatic final build check could not run, so I am not listing a build target. I did not edit `lean-toolchain`. The file names a different toolchain from the one the pinned Mathlib commit uses, and you may want to change it to v4.28.0.

**Part I (proved):**
- `cross_eq_sum`, `mom_logconvex`, `cross_nonneg_of_separated`, `cross_nonneg_of_const_child`
- `cross_eventually_pos`: \(\Delta_t/M^t\) tends to a positive limit.
- `cross_nonneg_iff_ratio`, `cross_nonneg_prod`, `cross_nonneg_trans`
- `metaplectic_a13`: the oddness hypothesis turned out to be unnecessary; it stays in the statement and causes an unused-variable warning.
- `bookkeeping_counterexample`
- Two small helper lemmas: `mom_pos`, `mom_prod`.

**Part II: proved partial results (new theorems):**
- **Vacuum row** (`Branching.vacuum_row`): \(S^D_{0\alpha}=\sum_i b_{i\alpha}S^C_{0i}\). Also `Branching.col_zero`, which is column 0 of the intertwining.
- **Support inequality** (`Branching.spec_le_of_ne_zero`): \(b_{i\alpha}\neq0\Rightarrow y_\alpha\le x_i\). Also `Branching.spec_zero_le`: \(\dim D\le\dim C\).
- **The case \(a=1\)** (`Branching.cross_eq_zero_of_dim_eq`): if \(\dim C=\dim D\), then \(b\) is a permutation matrix, the spectra coincide, and \(\Delta_t=0\) for all \(t\).
- **Eventual A13** (`a13_modular_branching_eventually`): every modular branching datum satisfies \(\Delta_t\ge0\) for all large \(t\).
- **All \(d_i\le a\)** (`a13_modular_branching_of_dim_le_a`): then A13 holds at every genus.
- **Hypotheses can be met** (`UModData.trivial`, `Branching.refl`, `branching_data_exist`): so `a13_modular_branching` is not vacuously true.

**Is Part II mis-formalized?** I found no problem. The axioms in `UModData` are the standard unitary modular-data axioms, every genuine condensation gives a `Branching`, and the normalization \(x_i=1/S_{0i}^2=\dim C/d_i^2\) matches the paper. The hypotheses are consistent and do not make the claim easy.

**What I learned about Part II:**
- Every result above uses only two pieces of the intertwining (the vacuum row and column 0), together with \(b\ge0\) and \(d_i\ge1\).
- The twist-matching hypothesis is never used.
- The open part comes down to bounding the "confined" parent simples: those whose row of \(b\) is zero and whose \(d_i>a\). For a pointed child, A13 is equivalent to \(a^2\,\mathrm{mean}_i\,d_i^{-2}\ge1\).
- \(\Delta_t\) is a trace over all \(n\times m\) matrices, but \(S_Cb=bS_D\) only constrains the image of \(b\). A proof needs a positivity statement on the rest, and I could not derive one.

I found no counterexample and did not construct or check one.

The Properties table lists all of these results with their current status.