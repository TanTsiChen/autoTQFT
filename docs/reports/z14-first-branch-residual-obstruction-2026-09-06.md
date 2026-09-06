# A residual obstruction for the first Z14 branch

Date: 2026-09-06

The four historical mechanical directions all use
`z14-plus-14-p1-q13-c1`. No complex vector on this fixed branch can make every
one of the 239 original residuals at most `1/10000`. A 29-dimensional quadratic
certificate proves this directly, using rigorous interval arithmetic. This is
an obstruction to the supplied branch, not to Z14 categories or other branches.
It does not depend on a search miss, a numerical eigenvalue, or a presumed
complete list of roots.

The reproducible control is
[`cyclic_near_group_z14_first_branch_obstruction_test.jl`](../../prototype/jl/cyclic_near_group_z14_first_branch_obstruction_test.jl).
It derives the branch with the existing exact constructor and checks the
certificate using the pinned Nemo/Arb runtime. It does not write a category,
negative-result artifact, checkpoint, or database record.

## Fixed subject and equations

Write $n=14$, $d=7+3\sqrt7$, and index every coordinate modulo 14. The exact
branch constructor gives

\[
 P_{xy}=e^{2\pi ixy/14},\qquad
 a_x=(-1)^x e^{-\pi ix^2/14},\qquad c=e^{11\pi i/12}.
\]

For an arbitrary $b\in\mathbb C^{14}$, denote its normalization, Fourier,
conjugation, and autocorrelation residuals by

\[
\begin{aligned}
 r_0&=b_0+1/d,\\
 f_x&=\sum_y\overline{P_{xy}}b_y-\sqrt{14}\,c\overline{b_x},\\
 h_x&=a_xb_{-x}-\overline{b_x},\\
 t_x&=\sum_y b_{y+x}\overline{b_y}-\mathbf1_{x=0}+1/d.
\end{aligned}
\]

These are rows of the unchanged source target, which also includes all 196
cubic residuals from equations (3.3)–(3.4) of
[Evans–Gannon](https://arxiv.org/html/1208.1500v1). An obstruction for these
necessary rows is an obstruction for the complete target; no reduced objective
is being reported as successful full verification.

## Quadratic certificate

For $g=1,\ldots,13$, fix the integer weights

\[
 w=(12,20,17,-8,15,-62,-4,-62,15,-8,17,20,12).
\]

Define the real quadratic polynomial

\[
 Q(b)=\sum_{g=1}^{13}w_g(|b_g|^2-1/14)
       +1000\left(|r_0|^2+\sum_x(|f_x|^2+|h_x|^2)\right).
\]

Let $v=(1,\operatorname{Re}b_0,\operatorname{Im}b_0,\ldots,
\operatorname{Re}b_{13},\operatorname{Im}b_{13})$. The test constructs a real
symmetric matrix $M$ satisfying $Q(b)=v^TMv$, enclosing every coefficient
directly from the exact algebraic branch in 256-bit Arb balls. Interval LDL
elimination gives 29 strictly positive pivots for $M-\tfrac12 I$. Division is
allowed only after the pivot interval is strictly positive; overlap with zero
is an inconclusive certificate failure. Thus

\[
 Q(b)>\tfrac12\|v\|^2\ge\tfrac12
 \quad\text{for every }b\in\mathbb C^{14}.
\]

No normalization or linear equation is assumed in this lower bound. Their
possible violations are explicitly included in the quadratic penalty.

Now suppose all 239 complex residuals have modulus at most
$\varepsilon=1/10000$. From $t_0$,
$\|b\|^2\le1-1/d+\varepsilon<1+\varepsilon$. Fourier transformation of the
autocorrelation sequence gives, for each $g\ne0$,

\[
 \left|\left|\sum_y\overline{P_{gy}}b_y\right|^2-1\right|
 \le14\varepsilon.
\]

Combining this inequality with $|f_g|\le\varepsilon$ and $|c|=1$ yields

\[
 \bigl||b_g|^2-1/14\bigr|
 \le\varepsilon+
       \frac{2\sqrt{1+\varepsilon}\,\varepsilon}{\sqrt{14}}
       +\frac{\varepsilon^2}{14}
 <2\varepsilon.
\]

The last strict inequality follows from the rational checks
$1+\varepsilon<14/9$ and $1+2/3+\varepsilon/14<2$. Since
$\sum_g|w_g|=272$, the same polynomial must satisfy

\[
 Q(b)\le272(2\varepsilon)+1000(29\varepsilon^2)
       =\frac{5469}{100000}<\frac12,
\]

a contradiction. In particular, increasing the iteration budget or changing
the starting direction cannot achieve the requested tolerance on this branch.

## Implementation correction and controls

Commit `05adcc02` separately corrects the numerical proposer's accuracy
metric. Its objective still contains every real and imaginary residual, but
convergence and `maximum_residual` now use the maximum complex modulus.
Previously they used the largest real or imaginary component, which can
understate the equation error by up to $\sqrt2$.

The public Z3 regression constructs an input whose individual components are
below the requested tolerance while one complex modulus is above it. With only
one evaluation available, the corrected proposer returns `EVALUATION_LIMIT`
instead of `CONVERGED`. The existing exactification control passes 136 checks,
including Z3/Z5 exact reconstruction and the Z14 route controls, in 35.2 seconds.
Frozen historical checkpoints remain unchanged and retain their original
componentwise metric and producing implementation.

The obstruction control passes 12 checks in 3.0 seconds after runtime startup.
It checks the exact branch values, full denominator, interval pivots, rational
upper bound, and polynomial assembly against the public residual function at
an arbitrary complex input with deliberately incorrect $b_0$. Both zeroing the
certificate weights and applying this certificate to the known-positive
`p1-q27-c1` branch fail to establish positivity, as required. Those failures
alone assert neither existence nor nonexistence.

The weights were proposed in a disposable numerical diagnostic, then frozen
as integers before interval replay. Neither the optimizing routine's status
nor its approximate eigenvalues enters acceptance. This is one certificate
implementation; repeat execution is not algorithmically independent assurance.
An external Claude review has not supplied evidence for this conclusion.

The exact clean detached commit
`b51fe6968f8eb2c24ef3a6d71765dc83a344d911` replays all 12 obstruction checks
in 5.46 seconds including startup, then passes the complete G0/G1 development
gate in 244.54 seconds with 2,838,478,848 bytes peak RSS and zero swaps. Both
commands exit zero and the frozen tree remains clean. Their transcript SHA-256
values are respectively
`28bed5bcc1f311a77eccf34b8724274b8c3fa89b45eb19fa30233b16071fc93f` and
`b2ca2474e77445d18670a7dfdd1fdfd58659e9a02ae51d7cb7aebf55de30e131`.
This is fixed-claim and development validation, not external review or
algorithmically independent assurance.

## Consequence for the four tests

The old four-slot sample remains immutable history. These directions are valid
failure controls, but they cannot serve as successful precision controls for
the requested threshold. A new positive four-direction experiment must name a
different branch and retain its own inputs and accounting. It cannot replace
the old denominator or be counted as improving those four original slots.
