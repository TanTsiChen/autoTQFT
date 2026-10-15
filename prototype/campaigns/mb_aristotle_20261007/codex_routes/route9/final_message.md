**\((6,4)\) remains open. No genuine candidate was found.**

The [complete paired-branch table]($AUTOTQFT_WORK/multiplicity-budget/codex/budget-route9/results/associator_6_4/branch_table.csv) contains 2,808 rows, explicitly covering both dimension roots.

| Paired character multisets | Phase branches | Exact result |
|---|---:|---|
| \(0015,1155,1245,2244,2334\) | 384 | Excluded by integrated equalities |
| Remaining patterns | 1,020 | Linear and integrated systems pass; nonlinear equations remain unresolved |

Every exclusion forces \(t+2=0\), where \(t=1/d\), with certificate
\[
6(t+2)^2-(6t^2+24t-1)=25.
\]
Only Fourier symmetry, one reflection, character selection, and diagonal orthogonality are needed—no positivity.

All 1,404 paired phase branches pass the exact linear equations over \(\mathbb Q(\zeta_{72})\). Selected quadratic and cubic calculations produced moment witnesses, **not associators**.

A new uniform conditional lemma excludes balanced support consisting of \(m\) copies each of \(\chi,\chi^{-1}\), with \(\chi^4\ne1\): it forces \(t=-m\), contradicting
\[
N(t+m)^2-(Nt^2+2mNt-1)=Nm^2+1.
\]

**The spherical normalization bridge remains unproved**, so these are exclusions within the paired presentation. The broader rotation inventory contains 11,970 multisets.

[Proofs, precise limitations, and Lean-ready lemmas]($AUTOTQFT_WORK/multiplicity-budget/codex/budget-route9/ASSOCIATOR_6_4.tex) are saved. Exact \(\mathbb Z/3+6\) calibration and full control pentagons passed, including negative-dimension \(k=1\). Documentation and `TODO.md` are updated; no new Lean verification is claimed.

The unfinished cubic process **PID 68683** did not respond to interrupts; sandbox permissions blocked termination.