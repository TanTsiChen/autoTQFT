**No \(k\ge3\) solution was found.** The searches do not exclude \((5,8)\) or cyclic \((6,4)\).

I ran **1,674 C* random starts**. With
\[
R=\sqrt{\|p4\|_F^2+\|p5\|_F^2},
\]
the principal results were:

| \((N,k)\) | Discrete branches | Starts | Best observed \(R\) |
|---|---:|---:|---:|
| \((5,4)\), already excluded | 234 | 1,128 | 0.451587343636 |
| \((5,8)\) | 9 | 64 | 0.981752948916 |
| \((6,4)\) | 24 | 240 | 0.416970724624 |

The additional \((5,3),(5,6),(3,3),(3,4)\) controls also failed. The conflicts already occur in **orthogonality after imposing Fourier/reflection symmetry**, predominantly in off-diagonal entries. These are local residuals: notably, 63 of 64 initial \((5,8)\) starts reached their iteration limit.

Validation succeeded: the solver recovered \(\mathbb Z/3+6\) and \(k=1\) examples. Independent verification of the explicit \(\mathbb Z/3+6\) solution gave errors below \(1.1\times10^{-71}\) in all ten equations. Complete fusion-tree pentagons also passed for the controls, including a negative-dimension example.

**An exact obstruction emerged for one \((6,4)\) character spectrum:** exponents \((1,5,2,4)\). Integrated Fourier/reflection identities and four diagonal orthogonality equations force
\[
2+\frac1d=0,
\]
contradicting \(d^2=24d+6\). Gröbner elimination gives \([1]\), and an exact projection calculation proves the global bound
\[
\boxed{R\ge\frac{\sqrt5}{3}}
\]
for that character branch, across all compatible rotation phases and FS signs.

The spherical target searches tested **both dimension roots in a restricted holomorphic family** and found no solution. The unrestricted spherical system remains unsearched. No justified identity forcing \(\operatorname{Alt}_3=0\) or \(\dim E\le2\) emerged; the integrated-norm argument still permits all-trivial-character branches.

Scripts include the [Izumi solver]($AUTOTQFT_WORK/multiplicity-budget/codex/budget-route3/izumi_experiment.py), [sparse solver]($AUTOTQFT_WORK/multiplicity-budget/codex/budget-route3/matrix_free_experiment.py), [spherical experiment]($AUTOTQFT_WORK/multiplicity-budget/codex/budget-route3/spherical_experiment.py), and [exact certificates]($AUTOTQFT_WORK/multiplicity-budget/codex/budget-route3/exact_experiment.py). Full coverage, limitations, script inventory, and reproduction commands are in [BUDGET_STATUS.md]($AUTOTQFT_WORK/multiplicity-budget/codex/budget-route3/BUDGET_STATUS.md:1370); numerical records are in [findings.json]($AUTOTQFT_WORK/multiplicity-budget/codex/budget-route3/results/findings.json). All runs used `<local-python-env>`.