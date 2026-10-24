STATUS: REDUCED (unrestricted positive integral problem open; all 409 support-subspace classes cataloged, 297 exactly excluded, 112 open; support span dimension at least 18 and alternating rank at least 16)

# K21: the genus-one route to B905

**B905 is still open.** No above-bound positive integral character vector,
and no VOA counterexample, is constructed here. The new result is the exact
charge-24 normal form in Theorem 3: one integer function on the nonsingular
labels determines all nonconstant coefficients, leaving an explicit invariant
lattice condition for the constants. For hypothetical ranks 16 through 21,
that function now has the sharper bound `0 <= p(a) <= 38-r`, namely 22
at rank 16 and 17 at rank 21 (Section 4.7). Proposition 4
gives an exact integer exclusion of the rank-16 `(5,5,6)` product
orthogonal symmetry class, without using coefficient positivity. The
current round constructs **signed** integral rank-16 and rank-21 vectors
satisfying every modular equation (Section 4.4). Contraction supplies the
intermediate ranks. Consequently the positivity-free exclusion cannot
extend to arbitrary integral data anywhere in ranks 16–21. These vectors
have negative multiplicities and are not positive character countermodels.
Section 4.6 now also excludes every positive integral vector invariant
under independent order-three rotations of sixteen anisotropic planes,
without a support cutoff. This is a strictly scoped new symmetry result;
its integer incidence argument does not survive naive averaging.

The latest continuation uses the **full** label-space automorphism group
without imposing invariance on the character vector. Sections 4.9–4.11
give complete frame and support-subspace catalogs. Section 4.12 adds independently
checked rational Farkas certificates, bringing the exact exclusions to
297 of the 409 support-subspace classes. Every positive solution must
have support span of dimension at least 18 and alternating rank at least 16;
112 subspace classes remain open. The uniform Fourier cone additionally
gives `p<=8`, and all three dimension-17 support classes are excluded.
This is not a complete enumeration of
integer functions on those subspaces and does not decide unrestricted
feasibility. No new numerical solver status is used as an exclusion.

The uniform polynomial reduction and the bound `r <= c - 3` below are
**reused from K3**, with complete proofs included so this report stands alone.
The all-order obstruction to the real coefficient relaxation is reused from
K2/K3 and checked again. It does **not** obstruct an argument using individual
integer multiplicities, Virasoro representation theory, or intertwining
operators. The new restricted integer searches do not decide that problem.

## 1. Hypotheses and corrected normalization

Use a strongly rational holomorphic VOA of CFT type, of positive central
charge `c = 8k`, with a faithful action of `E = F_2^r` whose **full** anomaly
vanishes. Use the standard rational orbifold/extension framework. In addition,
assume the positivity property for `U = V^E`: every nonvacuum simple
`U`-module has strictly positive conformal weight. This is an explicit
hypothesis of the analytic results here, not a conclusion from modularity.

Put `N = 2^r`. In a compatible trivialization of the anomaly,

\[
 Z(g,h;\tau)=\operatorname{tr}_{V(g)}h\,q^{L_0-c/24},\qquad
 f_{g,\chi}=\frac1N\sum_{h\in E}(-1)^{\chi(h)}Z(g,h).
 \tag{1}
\]

The projected characters have nonnegative **integer** coefficients. Their
labels form the split quadratic space

\[
 A=E\oplus E^*,\quad Q(g,\chi)=\chi(g),\quad
 B((g,\chi),(g',\chi'))=\chi(g')+\chi'(g).
\]

For `a in A`, `h_a = Q(a)/2 mod Z`. The modular laws are

\[
 f_a(-1/\tau)=\frac1N\sum_b(-1)^{B(a,b)}f_b(\tau),\qquad
 f_a(\tau+1)=e^{-2\pi i c/24}(-1)^{Q(a)}f_a(\tau).
 \tag{2}
\]

Equivalently, `S` permutes `(g,h)` as `(h,g)`, while `T` sends it to
`(g,h+g)` **with the common multiplier** `exp(-2 pi i c/24)`.
Anomaly freedom removes the group-dependent phases; it does not remove this
central-charge multiplier. Literal phase-free weight-zero covariance holds
when `24 | c`. Multiplication by `eta^c`, interpreted with weight `c/2`,
removes it for every `c = 8k`.

The normalization of the orbifold sum is

\[
 \operatorname{ch}(V//E)=\frac1N\sum_{g,h}Z(g,h)
                      =\sum_g f_{g,0}.
 \tag{3}
\]

Also `ch(V) = sum_chi f_(0,chi)`. More generally the sum on any maximal
totally singular subspace of `A` is a scalar character with one vacuum.
For `c = 24m` it is a polynomial in `j` with leading term `j^m`.
For other `c = 8k`, `eta^c ch(V)` is a scalar modular form of weight `4k`;
one should not treat a fractional power of `j` as an ordinary polynomial.

There are `N^2` projected sectors, not `N` independent copies of a scalar
character. Integrality of a Lagrangian sum does not imply integrality of its
summands.

## 2. Uniform exact reduction and its present bound

Write `t = q^(1/2)` and introduce

\[
 C=\frac{\theta_3^4+\theta_4^4}{2}
    =2E_2(2\tau)-E_2(\tau),\qquad x=\frac{\theta_2^4}{16}.
\]

Both have integral `t`-series, with `C = 1 + 24t^2 + ...` and
`x = t + 4t^3 + ...`. Their weight-two transformations are

\[
 C|S=-C/2-12x,\quad x|S=x/2-C/16,\qquad C|T=C,\quad x|T=-x.
 \tag{4}
\]

Set `d = c/4 = 2k` and let `F` denote the **unnormalized** symplectic
Fourier transform, `Fv(a) = sum_b (-1)^B(a,b) v(b)`. Thus `F^2 = N^2 I`.

**Theorem 1 (uniform integral polynomial reduction; K3).** The modular
character conditions, integral coefficients, a unique weight-zero vacuum,
and positive nonvacuum lowest weights are equivalent to the following data,
with coefficientwise positivity imposed on the indicated functions:

\[
 \eta^c f_a=\sum_{j=0}^d b_j(a)x^jC^{d-j},\quad b_j(a)\in\mathbb Z,
 \quad b_0=e_0,\quad b_j(a)=0\text{ if }j\not\equiv Q(a)\pmod2,
 \tag{5}
\]

\[
 \frac1N F b_i=\sum_{j=0}^d P_{ij}b_j,\quad
 P_{ij}=[x^iC^{d-i}](x/2-C/16)^j(-12x-C/2)^{d-j},
 \tag{6}
\]

and every coefficient of `f_a = eta^(-c) sum_j b_j(a)x^j C^(d-j)` is
nonnegative. Equations (5)–(6) are finite and exact. Positivity is an
all-order condition; an arbitrary finite Fourier cutoff is not asserted to
be equivalent to it.

*Proof.* The functions `g_a = eta^c f_a` are holomorphic at every cusp of
`Gamma(2)`: at infinity this follows from nonnegative conformal weights,
and at the other cusps it follows from (2). They have weight `4k`.
The ring of even-weight forms on `Gamma(2)` is the polynomial ring in the
two independent weight-two theta forms. Consequently the `d+1` monomials
in (5) are a basis in weight `2d`. Equivalently, the `Gamma(2)` valence
bound gives dimension at most `d+1`, and their distinct leading terms
`t^j` establish independence and equality. These leading terms also make
the coefficient conversion unitriangular over the integers. Since
`eta^c = q^(c/24) prod_m (1-q^m)^c`, integrality of character coefficients
is equivalent to integrality of the `b_j(a)`. The `T` law gives parity;
the vacuum and positivity hypothesis give `b_0=e_0`; (4) gives (6).
Conversely these formulas give the entire `S,T` law, integral series, and
the correct constant vector. The `S`-cusp constant is `1/N` in every
component, so no component is zero. With coefficientwise nonnegativity,
every nonzero component other than the vacuum starts at positive weight.
This proves both directions for formal character data. It does not prove
existence of a VOA from such data. QED.

In particular, the constant coefficient of (6) gives the useful uniform
congruence

\[
 \sum_{j\equiv Q(a)\ (2)}8^{d-j}b_j(a)=2^{c-r}\quad(a\in A).
 \tag{7}
\]

**Corollary 1 (K3).** Under these hypotheses, `r <= c - 3` for `r >= 1`.

*Proof.* Choose any nonsingular label. Only odd `j <= d-1` occur. The
constant of its `S` transform is
`1/N = sum_(j odd) b_j(a) / 2^(d+3j)`.
The common denominator divides `2^(d+3(d-1)) = 2^(c-3)`.
Thus the positive number `2^(c-3-r)` is an integer. QED.

This proves `r <= 5` at `c = 8` and is exactly attained there. At
`c = 16,24,32,40` it gives `13,21,29,37`, respectively. It is not the
desired slope and tensor powers do not convert the fixed saving of three
into a proportional saving.

## 3. The precise obstruction to a real linear program

**Theorem 2 (K2/K3, checked again).** With real or rational multiplicities,
modularity, coefficientwise nonnegativity in **every** projected sector,
the vacuum condition, and half-integral weights admit all-order solutions
at fixed charge 16 and arbitrarily large rank. At `(c,r)=(24,16)` one can
also make the original and the chosen orbifold character both exactly `j`.
This does not hold with individual integral multiplicities by the construction
below, and says nothing about additional Virasoro or operator-product tests.

*Proof.* The orthogonal group of `(A,Q)` commutes with (2). Its three
orbits have sizes

\[
 1,\quad s=(N-1)(N+2)/2,\quad a=N(N-1)/2.
\]

On vectors constant on these orbits the unnormalized Fourier matrix is

\[
 K=\begin{pmatrix}
 1&s&a\\1&N/2-1&-N/2\\1&-N/2-1&N/2
 \end{pmatrix}. \tag{8}
\]

An orthogonal average preserves every real coefficient inequality in the
stated relaxation. Conversely, repeating the three orbit values gives a
full `N^2`-component solution. This reasoning cannot be used with integers.

Let

\[
 U=\frac{C^2-56x^2}{\eta^8}=\operatorname{ch}V_{\sqrt2E_8}^+,
 \quad X=E_4/\eta^8,\quad P_{16}=x^4/\eta^{16}
                          =\eta(2\tau)^{32}/\eta(\tau)^{32}.
\]

Theta/eta identities give `U^2 = X(2tau) + 64 P_16`. For every `ell >= 10`
use the vacuum function

\[
 F_\ell=X(2\tau)+2^{16-\ell}P_{16}
 =\frac{C^4-112C^2x^2+(3072+2^{16-\ell})x^4}{\eta^{16}}.
 \tag{9}
\]

Let `E_tau` and `O_tau` mean even and odd parts in the normalized `t`-series,
and remove the common `T` phase when taking them. With `N=2^ell`, define
the total nonzero singular and nonsingular characters by

\[
 B_\ell=N E_\tau(F_\ell|S)-F_\ell,\qquad
 A_\ell=N O_\tau(F_\ell|S).
 \tag{10}
\]

The per-label characters are `(F_ell, B_ell/s, A_ell/a)`. Substitution
in (8), or in all five coefficient equations (6), proves modularity.
The constant vector and cusp constants are `e_0` and `1/N`.

For all-order positivity, put `H = q^(2/3) X(tau/2)` and let `H_e,H_o`
be its even and odd parts. These have nonnegative integer coefficients.
The eta transformation in (9) gives

\[
 q^{2/3}(B_\ell-B_{10})
   =(2^\ell-1024)H_e+(64-2^{16-\ell})q^{2/3}P_{16},
\]
\[
 q^{2/3}(A_\ell-A_{10})=(2^\ell-1024)H_o. \tag{11}
\]

At `ell=10` the data are the orthogonal average of the genuine seed
square, and hence positive at every order. All coefficients on the
right of (11) are nonnegative. The vacuum in (9) is positive directly
from its two eta/character terms. This proves all-order positivity.

The Lagrangian sum is always

\[
 F_\ell+(N-1)B_\ell/s=X^2.
 \tag{12}
\]

For `ell=11`, the first coefficient in **each individual nonsingular
character** is

\[
 \frac{2048-32}{2048\cdot2047/2}=\frac{63}{65504}. \tag{13}
\]

Tensor this vector with the genuine charge-eight rank-five seed. It gives
`c=24,r=16` and, for product electric and magnetic Lagrangians, both scalar
characters are `X^3=j`. Equation (13) remains an individual multiplicity.
This is an explicit rational formal countermodel to the real relaxation,
not an integral solution and not a VOA. Tensoring with additional seeds
gives corresponding examples at charges 32, 40, and higher. QED.

Thus neither the full real sector LP nor an integral scalar orbifold
partition function can establish B905. A successful genus-one argument
must exploit constraints lost by this relaxation. Individual integrality
is one such constraint; it has not been eliminated as a route.

## 4. New exact normal form at charge 24

This section retains **all** sector labels and individual integrality.
It does not impose any symmetry on them. Write `I_0,I_1` for the
indicators of `Q=0,1` (zero is included in `I_0`), and `e=e_0`.
Define the weight-four form `D=C^2-64x^2`. The eta identities are

\[
 D=\eta(\tau)^{16}/\eta(2\tau)^8,\qquad
 xD=\eta(\tau)^{12},\qquad x^2D^2=\eta(\tau)^{24}.
\]

Introduce six weight-zero functions, using `L` for the first one to avoid
confusion with the modular generator `T`:

\[
 L=D/x^2=(\eta(\tau)/\eta(2\tau))^{24},\quad
 P=x^2/D=1/L,\quad W=P^2,
\]
\[
 R=C/x,\qquad S_1=RP,\qquad S_2=RP^2. \tag{14}
\]

Their first coefficients are

\[
 \begin{aligned}
 L&=q^{-1}-24+276q-2048q^2+11202q^3+\cdots,\\
 P&=q+24q^2+300q^3+\cdots,\qquad W=q^2+48q^3+\cdots,\\
 R&=q^{-1/2}+20q^{1/2}-62q^{3/2}+216q^{5/2}+\cdots,\\
 S_1&=q^{1/2}+44q^{3/2}+718q^{5/2}+\cdots,\\
 S_2&=q^{3/2}+68q^{5/2}+\cdots.
 \end{aligned} \tag{15}
\]

`P,W,S_1,S_2` have nonnegative integer coefficients at every order.
For example, `P=q prod(1+q^m)^24` and
`S_1=q^(1/2) C prod(1+q^m)^16/(1-q^m)^4`.

**Theorem 3 (new).** Fix `1 <= r <= 21`, `N=2^r`,
`w=2^24/N`, and `w_o=2^21/N`. All formal integral modular character
vectors of charge 24 with the prescribed vacuum and nonnegative
conformal weights have precisely the following form, before imposing
coefficientwise positivity:

1. Choose an integer function `p` supported on `Q=1`.
2. Define, on their indicated supports,

\[
 v=\frac{4096}{N}I_0(Fp+48),\qquad
 z=\frac{512}{N}I_1(Fp+16). \tag{16}
\]

Both must be integer functions.
3. Choose an integer function `u` supported on `Q=0` such that

\[
 F\left(u-\frac{v}{256}-360e\right)
       =N\left(u-\frac{v}{256}-360e\right). \tag{17}
\]

Then the characters are exactly

\[
 f_a=\begin{cases}
 e(a)(L+24)+u(a)+v(a)P+wW,&Q(a)=0,\\
 p(a)R+z(a)S_1+w_oS_2,&Q(a)=1.
 \end{cases} \tag{18}
\]

To get the positive character problem, impose positivity of these explicit
series. Equivalently, require `p >= 0`, `u >= 0`, `v(a) >= 0` for nonzero
singular `a`, and positivity of the two remaining kinds of series:

\[
 L+24+v(0)P+wW,\qquad p(a)R+z(a)S_1+w_oS_2. \tag{19}
\]

The first condition includes all positive powers; its constant is zero and
the separate constant term is `u(0)`. This is an equivalence for the formal
modular conditions, not a VOA reconstruction theorem.

*Proof.* For `d=6`, rewrite the numerator in the basis given by (14).
The seven polynomial coefficient vectors are

\[
 \begin{array}{ll}
 b_0=e,&b_1=p,\\
 b_2=u-168e,&b_3=z-128p,\\
 b_4=v-128u+9216e,&
 b_5=w_oI_1-64z+4096p,\\
 b_6=wI_0-64v+4096u-163840e.&
 \end{array} \tag{20}
\]

The cusp equation forces the displayed constants `w,w_o`; the factors
containing `D` have zero cusp constant except the last monomial of each
parity. The first nonconstant row of (6) becomes

\[
 Fp=Nv/4096+Nz/512-48I_0-16I_1, \tag{21}
\]

which is exactly (16). To verify sufficiency, use

\[
 Fe=I_0+I_1,\quad FI_0=(N^2e+N(I_0-I_1))/2,\quad
 FI_1=(N^2e-N(I_0-I_1))/2,
\]

and `F diag((-1)^Q) F = N diag((-1)^Q) F diag((-1)^Q)`.
Since `p` is nonsingular-supported, these identities and (16) imply

\[
 Fv=98304Ne+2048Np-Nv/2+4Nz+196608I_0-131072I_1,
\]
\[
 Fz=4096Ne+256Np+Nv/16-Nz/2-16384I_0+8192I_1. \tag{22}
\]

The row with index two in (6) is

\[
 Fu=Nu+24Ne+8Np-3Nv/512+Nz/64+1128I_0-152I_1. \tag{23}
\]

Substituting (22) into (23) gives exactly (17). Substitution of
(21)–(23) into the remaining rows proves all seven rows of (6), with
no extra equations. The script checks these identities symbolically,
including `F^2=N^2` on all the displayed vectors.

The basis change (20) is integral and triangular once `w,w_o` are
integers. Conversely, in a character vector, `p` is the coefficient at
weight `1/2`; `u` is the coefficient at weight 1; `v` is the coefficient
at weight 2, subtracting `276e`; and `z` is the coefficient at weight
`3/2`, subtracting `20p`. Thus integrality is equivalent in both
directions. The constant vector is `e`. The positivity statements follow
from (15), and from the all-order positivity of `P,W,S_1,S_2`.
For singular nonzero labels, the first two coefficients are exactly
`u(a),v(a)` and the remaining summand is positive. QED.

### 4.1 An explicit bounded integer problem above the target

For `16 <= r <= 21`, any positive solution of Theorem 3 necessarily has

\[
0\le p(a)\le32,\quad 0\le z(a)\le24575,\quad
 0\le v(a)\le196608,\quad \sum_a p(a)\le48(N-1). \tag{24}
\]

*Proof.* Here `1 <= w_o <= 32`. If `p(a)=0`, the first odd coefficient
forces `z(a)>=0`. If `p(a)>=1`, the coefficient at weight `5/2` gives
`44z(a)+w_o >= 62p(a)`, so again `z(a)>=0`. Put `m=sum p`.
Summing (16) over nonzero singular labels, using `FI_0` above, gives

\[
 \sum_{a\ne0,Q(a)=0}v(a)
   =\frac{2048(N+2)}N\,[48(N-1)-m]. \tag{25}
\]

Hence the bound on `m`. Since `Fp(a)<=m`, (16) gives
`z(a) <= 24576-16384/N < 24576` and `v(a)<=196608`.
The earlier coefficient estimate gave only `p(a)<=17440`. The following
positive-definiteness argument sharpens it to 32, without symmetry.
Put `sigma=(-1)^Q` and

\[
g=p+32e+\frac{16}{N}\sigma.
\]

Since `F sigma=N sigma`, equations (16) give

\[
Fg=Fp+48I_0+16I_1=\frac N{4096}v+\frac N{512}z\ge0.
\]

Thus `g` is a positive-definite function on the finite additive group `A`.
The two-point Gram inequality gives `|g(a)|<=g(0)=32+16/N`.
For nonsingular `a`, this implies `p(a)<=32+32/N<33`. Integrality gives
the claimed bound 32. QED.

At rank 16 the particularly concrete congruences are

\[
 Fp(a)\equiv0\pmod {16}\quad(Q(a)=0),\qquad
 Fp(a)\equiv112\pmod {128}\quad(Q(a)=1). \tag{26}
\]

The invariant correction (17) is a finite integer linear problem. In
the **character-only** relaxation, existence of any integral `u` satisfying
it allows a nonnegative one: add a sufficiently large multiple of the
positive invariant vector `Ne+2I_0`, whose Fourier transform is itself
times `N`. This operation changes only constant coefficients.

For actual VOA characters it is useful to retain further necessary
conditions instead of doing that freely. Injectivity of `L_-1` on positive
weight spaces gives, in particular,

\[
 u(a)\le v(a)\ (a\ne0,Q(a)=0),\qquad
 u(0)\le276+v(0). \tag{27}
\]

Thus the low-weight VOA necessary problem has bounded integer `u` as
well. Positivity of Virasoro primary multiplicities and OPE constraints
are additional tests, not consequences claimed for (18).

Equations (16)–(19), with (24) and optionally (27), are the charge-24
reduction. No symmetry averaging is used in this theorem. Section 4.2
now proves that, for ranks 16–21, the remaining all-order positivity in
(19) is equivalent to two explicit low-coefficient inequalities.

### 4.2 Useful all-order positive region and exact extremal check

Two identities give a convenient sufficient region for (19):

\[
 L+24+128P=X(2\tau)U(\tau),\qquad
 R+16S_1=\frac{C E_4(2\tau)}{\eta^{12}}. \tag{28}
\]

Both right sides have nonnegative coefficients. There is also the sharper
positive identity

\[
R+8S_1=\frac{C}{\eta^4}U,
\]

since `D+8x^2=C^2-56x^2`. Consequently
`v(0)>=128` and `z(a)>=8p(a)>=0`, together with the other stated
nonnegativities, imply positivity at **every** order. These inequalities
are sufficient conditions, not purported necessary inequalities for all
VOAs.

The current round sharpens both parts further:

* For `v,w>=0`, the vacuum series `L+24+vP+wP^2` is nonnegative at every
  positive power **if and only if** `24v+w>=2048`.
* `R+2S_1` is nonnegative at every order. Thus `z>=2p>=0` is sufficient
  for every odd series in (19), with arbitrary `w_o>=0`.

These statements are all-order product identities, not an inference from
a coefficient cutoff. At ranks 16–21 the resulting minimum vacuum values
and masses are:

| Rank | `w` | Minimum `v(0)` | Minimum `sum p` |
|---:|---:|---:|---:|
| 16 | 256 | 75 | 1152 |
| 17 | 128 | 80 | 2512 |
| 18 | 64 | 83 | 5264 |
| 19 | 32 | 84 | 10704 |
| 20 | 16 | 85 | 21712 |
| 21 | 8 | 85 | 43472 |

*Vacuum proof.* Put `B(q)=prod_(n>=1)(1+q^n)^24` and
`A(q)=prod_(n odd)(1+q^n)^24`. Euler's product identity gives
`qL(q)=A(-q)` and `P=qB`. Jacobi's identity
`theta_3^12-theta_4^12=48 eta^12+theta_2^12` gives

\[
\frac{A(q)-A(-q)}2=24q+2048qP(q^2).
\]

Thus the only negative positive-power coefficients of `L` are
`[q^(2k)]L=-2048 [q^k]P`, for `k>=1`. Write `P_k=[q^k]P`.
Since `B(q)=A(q)B(q^2)` and `A_1=24`, one has
`P_(2k)>=24P_k`. Also `[q^(2k)]P^2>=P_k^2>=P_k`.
These two inequalities prove sufficiency of `24v+w>=2048` at every
even power; the odd powers are nonnegative directly. The coefficient
of `q^2` is exactly `-2048+24v+w`, proving necessity.

*Odd-series proof.* Here theta functions are written in their nome:
`theta_3(y)=sum_(n in Z) y^(n^2)`. Set `y=q^2`,
`d=theta_3(y)`, `f=theta_2(y)`, and `E=prod_(n>=1)(1-y^n)`. Define

\[
\mathcal A=d^6/E^6,\qquad
\mathcal F=\prod_{n\ge1}(1+y^{2n})^4
              \prod_{n\text{ odd}}(1-y^n)^{-10},
\]
\[
\mathcal T=\frac{\theta_2(y)^4}{\theta_4(y)^4}
 =16y\prod_{n\ge1}(1+y^{2n})^8
       \prod_{n\text{ odd}}(1-y^n)^{-8}.
\]

All three series have nonnegative coefficients. Put
`H(q)=q^(1/2)R` and `G(q)=q^(-1/2)S_1`. Taking even and odd parts in
`q`, the product and duplication identities give

\[
H_{\rm even}=\mathcal A-80y\mathcal F,\quad
G_{\rm odd}=4q\mathcal F
 (11+108\mathcal T+224\mathcal T^2+128\mathcal T^3),
\]
\[
H_{\rm odd}=\frac{f^2}{E^6}(5d^4-f^4).
\]

For an algebraic derivation, write `a=theta_3(q)`, `b=theta_4(q)`.
Then `C=2a^4-b^4`, `H=C b^2/E^6`, and `G=C E^6/b^10`.
Apply `a^2+b^2=2d^2`, `a^2-b^2=2f^2`, and
`ab=theta_4(y)^2`; expanding the symmetric numerator of the odd part
of `G` gives the displayed polynomial with coefficients `11,108,224,128`.
The four-square formulas show `5d^4-f^4>=0` coefficientwise: at odd
positive powers of `y` the coefficient is `24 sigma_1(n)`, and at even
powers the subtracted `f^4` coefficient is zero. Hence `H_odd>=0`.
Finally,

\[
H_{\rm even}+2qG_{\rm odd}
 =\mathcal A+8y\mathcal F
 (1+108\mathcal T+224\mathcal T^2+128\mathcal T^3)\ge0.
\]

The other parity part is `H_odd+2qG_even>=0`, since `G>=0` was already
proved by its Euler product. This proves positivity of `R+2S_1`.
The integer multiplier 2 is optimal for this two-function statement:
`R+S_1` has coefficient `-18` at `q^(3/2)`. The separate `w_o S_2`
term can permit smaller `z`, so `z>=2p` is still only a sufficient
condition for the full odd series. Exact identity checks are saved in
`results/positivity_verification.json`.

**Exact finite positivity criterion.** For arbitrary real `p,z,w_o>=0`,

\[
pR+zS_1+w_oS_2\text{ is nonnegative at every order}
\quad\Longleftrightarrow\quad 44z+w_o\ge62p.
\]

Here is an all-order proof of the remaining direction. Put
`J(q)=q^(-3/2)S_2`. The same duplication calculation gives
`J_even=F Q(T)`, where

\[
Q(T)=1+129T+2128T^2+12304T^3+33088T^4
       +45312T^5+30720T^6+8192T^7.
\]

For example, with `A=a^2`, `B=b^2`, the numerator before duplication is
`2(A^13+B^13)-A^2B^2(A^9+B^9)`. Divide by `A+B`, use
`(A+B)^2=4d^4`, `AB=theta_4(y)^4`, and `d^4=theta_4(y)^4+f^4`;
this yields the displayed polynomial, using
`E^24=f^4 d^4 theta_4(y)^16/(16y)` to simplify the eta factor.
The verifier checks this polynomial
identity independently of the Fourier expansions.

Write `F(y)=sum F_n y^n`. Its Euler product counts partitions with ten
colors of unrestricted odd parts and four colors of distinct even parts.
There is an injection from the partitions of `n` into fourteen tagged
copies of the partitions of `n-1`: if there is a part 1, remove one and
record its color (ten tags); otherwise decrease a smallest even part by
one, retaining its color among the first four odd colors (one tag); or
decrease a smallest odd part by one, recording its ten possible colors
in four even colors and three tags. In the latter two cases the new
smallest part is unique, so the operation is reversible. Hence
`F_n<=14F_(n-1)` for every `n>=1`.

The even part of the normalized odd character is

\[
p\mathcal A+y\mathcal F
\left(C_0+C_1\mathcal T+C_2\mathcal T^2+\cdots\right),
\]

where `C_0=-80p+44z+w_o`, `C_1=432z+129w_o`, and all subsequent
`C_i` are nonnegative. The assumed inequality implies
`C_0>=-18p` and `C_1>=62p`. The coefficient of `y` is exactly
`-62p+44z+w_o`, because `A_1=18`. For every degree `n>=2`, use
`T>=16y` coefficientwise to bound the potentially negative contribution by

\[
-18p F_{n-1}+16C_1 F_{n-2}
\ge(-252p+16C_1)F_{n-2}\ge0.
\]

The constant coefficient is `p`. The other parity part is nonnegative
because `H_odd`, `G`, and `J` are nonnegative. Necessity follows from
the single coefficient `-62p+44z+w_o`. This completes the proof.

Consequently, at ranks 16–21 the full positive normal form is a **finite
integer feasibility problem**, with no unresolved infinite coefficient
test: require (16)–(17), `p,u,v,z>=0` on their indicated supports,
`24v(0)+w>=2048`, and `44z(a)+w_o>=62p(a)` for every nonsingular `a`.
The bound `p<=32` and the mass bounds above then follow. This finite
equivalence itself does not settle integer feasibility.

For the exact extremal example `U^3`, decompose `A=H^5 + H^5 + H^5`.
The local characters on zero, nonzero singular, and nonsingular labels are

\[
 (C^2-56x^2)/\eta^8,\quad 8x^2/\eta^8,\quad Cx/\eta^8. \tag{29}
\]

Their three-fold products give the full vector. Here `p` is one on the
three nonsingular coordinate axes and zero elsewhere, so `sum p=3*496=1488`.
The normal form gives `u(0)=0`, `v(0)=192`, `w=512`, `w_o=64`.
It satisfies `z>=16p`, with equality on the support of `p`.
All 27 product orbits, representing **all `2^30` labels**, were checked
exactly against (16)–(18) through conformal weight 32. The polynomial
identities and the product description prove the equalities and positivity
at all orders. Orbit compression is valid for this known invariant example;
it is not an assumption in Theorem 3.

### 4.3 Exact exclusion of the `(5,5,6)` symmetry class

**Proposition 4 (new).** At `c=24,r=16`, there is no integral modular
character vector invariant under `O(H^5) x O(H^5) x O(H^6)`.
This holds even without coefficient positivity.

*Proof.* Write local orbit types as `0,s,a`, and suppose `p` in Theorem 3
is constant on their 27 product orbits. Evaluate its Fourier transform
at two label types `(a,s,s)` and `(s,a,s)`, all components nonzero.
For `H^5`, the Fourier rows at `s` and `a` are

\[
 s_5=(1,15,-16),\qquad a_5=(1,-17,16),
\]

and the row at `s` in `H^6` is `s_6=(1,31,-32)`.
The sum of the two Fourier rows on a column `(i,j,l)` is

\[
 (a_5(i)s_5(j)+s_5(i)a_5(j))s_6(l). \tag{32}
\]

Only columns of odd total quadratic type contribute, since `p` has
nonsingular support. If `l=a`, then `i,j` have the same parity; the
parenthesized expression is even and `s_6(a)=-32`. If `l` is even,
exactly one of `i,j` is odd; the parentheses are either zero or 512.
Thus every contributing coefficient in (32) is divisible by 64.
For integer orbit values of `p`, the sum of these two Fourier values
must be divisible by 64. Both row labels are nonsingular, so (26)
requires each Fourier value to be `-16 mod 128`. Their sum is therefore
`32 mod 64`, a contradiction. QED.

The verifier enumerates the 13 nonsingular column types and obtains
gcd exactly 64. The assumption of orbit-constant **integers** is essential;
averaging an arbitrary integral solution can introduce fractions. This
proposition supplies an exact certificate for one restricted search,
not for the unrestricted charge-24 problem.

### 4.4 Odd-order projection and an unrestricted signed integral vector

The attempted extension of Proposition 4 encounters an exact obstruction
to the proof strategy: **signed integral modular data do exist at rank 16**.
This does not settle the positive problem. It proves that no contradiction
using only integrality, the modular equations, and the prescribed vacuum
can exclude this rank.

Here is a finite specification and a reproducible construction. Decompose
the split space as `H^7 + H^9`. Identify each `H^n` with
`F_(2^n) + F_(2^n)`, with `Q(g,h)=Tr(gh)`. The odd-order group

\[
G_n=\mathbb F_{2^n}^{\times}\rtimes\operatorname{Gal}(\mathbb F_{2^n}/\mathbb F_2)
\]

acts by `(g,h)->(tg,t^(-1)h)` and simultaneous squaring. Use the field
polynomials `X^7+X+1` and `X^9+X^4+1`. Its orbits are zero, the two
nonzero axes, and the Frobenius orbits of the nonzero product `gh`.
Number them in that order, taking each remaining representative to be
the smallest positive binary polynomial integer not already used.
There are 22 and 62 local orbits, all of odd size. Product orbit `(i,j)`
has index `62i+j`. The group order is `889*4599=4088511`, also odd.

Averaging over this group preserves `Z_(2)`, so necessary congruences
modulo powers of two survive this averaging for an arbitrary integral
vector. However, they are feasible. Exact elimination modulo `2^20`,
including the invariant correction, gives the following integer `p`:

```
orbit: 3     5  7  9  11  13  15 17 19 21 25 186 251 375 499 623 871
p:    -164  50 84 16 190 278 86 30 14 88 60 304  36 104  32  16  16
```

All other values are zero. Define `v,z` by (16). They are integers.
The file `results/signed_integral_r16.json` specifies an integer `u`
on every product orbit and verifies (17). An explicit way to clear the
denominators in its construction is useful. If `u_0` is an integer
solution of the correction equation modulo `N`, put
`h=u_0-v/256-360e` and let

\[
\Pi h=\frac13\left(h+\frac2N I_0 Fh\right).
\]

This is the projection onto the `S,T` invariant subspace for
singular-supported `h`. Its corrected constant vector
`u_*=Pi h+v/256+360e` has denominator dividing 3 in this computation.
The other particular constant solution `u_p=v/256+360e` has denominator
dividing 256. Thus `u=256u_p-255u_*` is integral and still satisfies
(17). The script checks the invariant equation in exact integer arithmetic.

There are two checks: the explicit normal-form equations (16)–(17),
and direct substitution into all seven original equations (6) using (20).
All `4^16` labels are covered by the exact orbit identities, without a
floating-point feasibility claim. The data have `min p=-164`,
`sum p=96564464`, `min v=-459814`, and `min z=-63233`. They fail the
positive bounds (24), and **are not** a nonnegative integral character
vector or a VOA counterexample. Positivity is essential to any remaining
unrestricted exclusion at this rank.

Reproduce in `instrMCPdev` with:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/odd_projection.py --partition 7 9 --full-bits 20
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/verify_signed.py
```

The same reconstruction also succeeds at rank 21, with partition
`(3,-9,-9)`. Each minus-nine factor is the odd-order cyclic wreath group
on nine anisotropic planes described in `odd_projection.py`. There are
3456 product orbits; the group order is 53,379,182,394,909. Starting with
`results/odd_projection_full25_3_-9_-9.json`, the reconstructed vector in
`results/signed_integral_r21.json` satisfies (16)–(17) and independently
all seven original polynomial equations. It has nonnegative `p`, but
`max p=28061`, `sum p=1083656144`, `min v=-135295`, and `min z=-27330`.
Thus even nonnegative integral `p` does not ensure positive characters.
The verification used less than 601 MB peak RSS. Reproduce with:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/verify_signed.py --record results/odd_projection_full25_3_-9_-9.json
```

### 4.5 Restriction in rank and the charge-32 limitation

Let `I` be a totally singular subspace of dimension `t` and let
`A'=I^perp/I`, of split rank `r-t`. From any formal character vector
define

\[
f'_{a+I}=\sum_{i\in I}f_{a+i}\qquad(a\in I^\perp).
\]

Summing the Fourier law over `I` kills labels outside `I^perp`; the
remaining normalization is `|I|/N=1/2^(r-t)`. The quadratic type is
constant on each coset, so the `T` law also descends. Integrality,
nonnegativity, and the single vacuum are preserved. The polynomial
version has `b'_0=e_0`, so it retains precisely the hypotheses used here.
Consequently a positive exclusion at rank 16 would automatically exclude
all ranks 17–21 at charge 24. Applying the same operation to the signed
rank-21 construction proves existence of signed integral modular vectors
at every rank 16–21. Hence a congruence argument that ignores positivity
cannot exclude any of these ranks. This does not decide positive feasibility.

Tensoring the signed rank-16 vector of Section 4.4 with the genuine
charge-eight rank-five seed gives signed integral data at `c=32,r=21`.
The negative `p` coefficient remains negative after tensoring with the
seed vacuum. This also prevents a positivity-free unrestricted congruence
exclusion at charge 32. It is not a positive vector at that charge.

### 4.6 A bounded nonnegative p example, and a weaker-symmetry exclusion

Decompose the split rank-16 space into sixteen anisotropic planes. Let
`i` count the nonzero plane coordinates and put `p=9` for `i=1`, `p=3`
for `i=3`, and zero otherwise. Then

\[
Fp(i)=-16(2i^3-69i^2+778i-2862).
\]

This example has `0<=p<=9`, mass 45792, integral `v,z`, and an integral
constant correction `u`. Both the normal form and all seven original
polynomial equations pass exactly. Nevertheless `min v=-111` and
`min z=-4`, so it is signed character data. It shows that even bounded
nonnegative `p` together with every integrality condition is insufficient.
The 17-entry data and checks are in `results/sparse_plane_certificate.json`.

There is also an exact exclusion allowing **independent** integer values
on all 576 one-plane and three-plane orbits of the individual plane
rotations `C3^16`, without coordinate permutation symmetry. Let `A` be
the sum of the sixteen one-plane values and `B` the sum of the 560
three-plane values. Their mass is `m=3A+27B`. The Fourier value at an
all-nonzero representative is `-(A+B)`, so positivity gives `T=A+B<=48`.
Vacuum positivity gives `m>=1152`. Therefore

\[
43\le3A+B\le60:
\quad T\ge\lceil1152/27\rceil=43,\qquad
m=39T-12(3A+B)\ge1152.
\]

Sum the Fourier values at the sixteen representatives with exactly one
zero plane coordinate. A one-plane column contributes `-12`, and a
three-plane column contributes `-4`. Each representative is nonsingular,
so each Fourier value is `112 mod 128`. Thus
`-4(3A+B)=0 mod 128`, contradicting the displayed interval. This proves
infeasibility of this entire support-restricted construction, with no
numerical solver premise. The script `verify_sparse_plane_certificate.py`
checks the column identities, integer bounds, and the separate signed
example exactly. This result still imposes plane-rotation invariance and
a support restriction; it does not settle the unrestricted problem.

There is a further exact reduction for **all** integral `C3^16`-invariant
positive `p`, without restricting its support weights. Write `p_J` for
the value on nonzero-plane set `J` (only odd-sized `J` occur), and define
`T=sum_J p_J`, `d_i=sum_(J containing i) p_J`, and similarly `d_ij,d_ijk`.
The corner Fourier values, followed by one and two coordinate changes,
are `-T`, `-T+4d_i`, and `-T+4(d_i+d_j)-16d_ij`. Positivity gives
`T<=48`; their congruences force `T=0 mod 16` and
`d_i=T/4-4 mod 32`.

The vacuum excludes `T=0`; `T=16` forces all `d_i=0` and is impossible.
At `T=32`, every `d_i=4` and pair positivity gives `d_ij<=3`. A triple
congruence then gives exactly
`d_ij+d_ik+d_jk-4d_ijk=2`, since this expression lies in `[-3,9]` and
is `2 mod 8`. Sum over the 560 triples. A support of odd weight `k`
contributes
`f(k)=14 binom(k,2)-4 binom(k,3)`.
For odd `k>=3`, `f(k)/(k-1)=k(25-2k)/3<=77/3`. But
`sum_J (|J|-1)p_J=sum_i d_i-T=32`, so the triple sum is at most
`2464/3<1120`, whereas the triple equations require 1120. This excludes
`T=32`.

Therefore `T=48`, and each `d_i` is 8 or 40. Two degrees 40 would have
intersection at least 32, contradicting the pair inequality
`d_ij<=(d_i+d_j)/4=20`. Thus the only incidence profiles are sixteen
eights, or fifteen eights and one forty. This represents any such `p`
as a multiset of exactly 48 odd subsets of sixteen coordinates. It is
a compact construction problem, still restricted to `C3^16` invariance.
The exact verifier checks these numerical inequalities as well.

**The all-eight profile is impossible, without a support cutoff.** Treat
the 48 multiset rows as an incidence matrix and let `c_i` be its sixteen
binary columns, each of weight eight. Write `d_S` for a column intersection
size. Pair positivity gives `d_ij<=4`, and the triple congruence and
positivity imply

\[
d_{ij}+d_{ik}+d_{jk}-4d_{ijk}\in\{4,-4\}.
\]

Modulo four, the triangle equations imply that all pair intersections
are even and that the coordinates divide into two classes: intersections
are 0 or 4 within a class and 2 across classes. For completeness, put
`x_i=d_(1i) mod 4`. The other triangle equations give
`2(x_i+x_j+x_k)=0 mod 4`, hence every `x_i` is even, and
`d_ij=-x_i-x_j mod 4`. This gives the claimed two-class description.

For four columns, the Fourier inequality is

\[
80-16\sum d_{ij}+64\sum d_{ijk}-256d_{1234}\ge-48.
\]

Together with the preceding pair and triple conditions and nonnegative
incidence counts, it has these consequences: an occupied fourfold
intersection cannot have two columns from each class; if it has a
three/one split, the majority triple has intersection four; and a
fourfold intersection of size four is impossible. These implications
can also be checked by exhaustive enumeration of the six pair and four
triple intersection sizes: `verify_plane_code_obstruction.py` checks all
45 feasible four-coordinate configurations exactly, of which five have
an occupied fourfold intersection.

These local implications also have a short algebraic check. In an
occupied two/two quadruple, within-class pair intersections are four,
cross intersections are two, and all four triple intersections are one.
Its Fourier value is `80-256d_1234<-48`. For an occupied three/one
quadruple, the three mixed triples have intersection one, and the
majority triple has intersection two or four. Its Fourier value is
`-16+64d_majority-256d_1234`, forcing `d_majority=4` and `d_1234=1`.
In a same-class occupied quadruple, all pairs have intersection four
and every triple has intersection two or four. If `e` triples have
intersection four, its Fourier value is `208+128e-256d_1234`.
One such triple forces `d_1234>=2`; two force `d_1234=4` and `e=4`.
Both alternatives violate the inequality. Hence `e=0` and `d_1234=1`.

No multiset row of odd weight at least five can meet both classes. A
split with at least two in each class contains a forbidden two/two
quadruple. A split with at least four in one class and one in the other
forces all majority triples to have intersection four; their shared
pair intersections then force a forbidden fourfold intersection of
size four. Thus every mixed row has weight three. If both classes are
nonempty, a column in either class meets each opposite-class column
twice. Its eight incident rows each contain at most two opposite-class
coordinates, so each class has size at most eight. Both would therefore
have size eight. Counting cross intersections would require 64 mixed
rows, more than the total 48. Hence only one class occurs.

All column weights are now divisible by eight, all pair intersections
by four, and all triple intersections by two. The elementary weight
polarization criterion (Betsumiya–Munemasa, Lemma 1) makes their binary
span triply even. The sixteen columns are independent: a nonempty XOR
relation would make every row meet its support evenly. Since the
columns are nonzero, at least one such intersection has size at least
two, giving corner Fourier value
`-sum_J p_J (-3)^(|J intersection support|)<-48`, a contradiction.
This would be a triply even length-48 code of dimension 16, excluded by
Betsumiya–Munemasa, Theorem 29 and Table 2 (maximum dimension 15).
That published classification is an explicit external input, read from
K20's saved source and hashed in `results/plane_code_obstruction.json`.

**The one-forty profile is also impossible.** Apply the preceding pair,
triple, and four-column analysis to the fifteen weight-eight columns.
If they form one class, their independent span is a triply even
length-48 code of dimension 15. The dimension bound forces this code
to contain the all-one word: adjoining that word preserves triply
evenness. Every incidence row is odd, so the sixteenth column equals
the all-one word plus the sum of the fifteen others, contradicting
the independence proved above.

Suppose instead there are two classes of these fifteen columns. Call a
same-class triple whose intersection has size four a core. Its pair
intersections all have size four. The exact four-column conditions
show that every outside column in the same class is disjoint from the
core, while every opposite-class column occurs in exactly one of the
four core rows. A core row can contain at most one opposite-class
column, so the opposite class has size at most four.

If there is no core, every mixed row on the fifteen columns has size
at most three. Each class then has at most eight columns, by the same
cross-incidence count as above. The class sizes must be seven and eight,
requiring at least 56 mixed rows, again impossible. Thus a core exists;
one class is small, of size at most four, and the other has size at least
eleven. No core can lie in the small class. A small-class column meets
at most three large-class columns in each of its eight rows, so the
large class has size at most twelve. The only splits are `(3,12)` and
`(4,11)`.

Two small-class columns have intersection zero or four. If it were
four, each of their four shared rows would contain at most one
large-class column, since a two/two row is forbidden. In all eight
rows, either small column would then have at most `4*1+4*3=16`
large-class incidences. But it must have at least `2*11=22`.
Consequently all small-class pairs are disjoint. Three of those columns
contradict the triple equation, whose left side would be zero. This
excludes the second profile.

Therefore **no positive integral rank-16 character vector invariant
under the sixteen independent anisotropic-plane rotations exists**.
This proof has no support cutoff and uses the published length-48 code
bound explicitly. The exact script also checks the core implications
and both class-size counting contradictions. The unrestricted problem
without plane-rotation invariance remains open: odd-order averaging
preserves two-adic integrality, but not integer orbit values. No code of
length 48 is inferred here from an arbitrary integral character vector.

The isotropic contraction of Section 4.5 extends this restricted
exclusion to ranks 17–21 whenever the vector is invariant under these
rotations on a split rank-16 summand. It does not add such a symmetry
to an arbitrary vector.

**Even integer sums on every odd-order orbit do not repair the gap.**
There is an explicit positive rational vector whose sums on each
individual `C3^16` orbit are integral at every character coefficient.
On an orbit with exactly `k` nonzero planes, of size `3^k`, prescribe
the `p` sum

\[
P_1=1,\qquad P_3=2,\qquad P_{15}=15,
\qquad P_k=0\text{ otherwise}.
\]

The per-label values are `P_k/3^k`, so the first one is `1/3`.
The mass is `16+560*2+16*15=1376`, and `v(0)=89`.
Let `K` be the sixteen-plane Hamming Fourier matrix and
`D=diag(3^k)`. The matrix `D K D^-1` is integral and gives the Fourier
transform of these sums on each separate plane-support orbit (there
are `binom(16,k)` such orbits at weight `k`). The script
`verify_plane_orbit_sums.py` constructs nonnegative integer `u,v,z`
sums, verifies the vacuum and odd positivity inequalities, and checks
all seven polynomial equations over Python arbitrary-precision integers.
It also independently checks the rational per-label equations using
`K` and exact SymPy rationals. The complete data are in
`results/positive_C3_orbit_sums.json`.

Thus the new positive symmetry exclusion also fails as a naive
integer-orbit-sum projection argument, even for this odd-order group.
This example is not an individual-label integral vector and is not a
B905 counterexample. Its possible lift to individual integer values is
not established.

### 4.7 A completely bounded unrestricted ILP and exact integer cuts

Here is a bounded finite ILP equivalent to the unrestricted positive
**character-only** problem. It includes the constant correction; no symmetry,
VOA reconstruction condition, or finite coefficient cutoff is substituted for
the problem. At rank 16 put `N=65536`. Index all variables by the actual
`N^2=4294967296` labels, and extend supported variables by zero. Choose integers

```
0 <= p(a) <= 22        on Q(a)=1,
0 <= z(a) <= 24575     on Q(a)=1,
0 <= v(a) <= 196608    on Q(a)=0,
0 <= c(a) <= 65535     on Q(a)=0,
-N^2 <= k(a) <= N^2    on all labels.
```

Here `c(a)` is an auxiliary residue variable, unrelated to central charge.
The equations and inequalities are

\[
Fp=16v+128z-48I_0-16I_1,\qquad v(0)\ge75,
\]
\[
44z(a)+32\ge62p(a)\quad(Q(a)=1),
\]
\[
Fc-(8I_1-24I_0)Fp+24\mathbf1=Nk.
\tag{33}
\]

The optional bound `1152 <= sum p <= 3145680` is redundant and useful.
All entries of the Fourier matrix are the exact integers `(-1)^B(a,b)`.
For ranks 17–21 replace the coefficients of `v,z` by `N/4096,N/512`,
the residue bound by `N-1`, the `p` bound by `38-r`, and use
`24v(0)+2^(24-r)>=2048` and `44z+2^(21-r)>=62p`.
The same bounds on `v,z,k` remain valid.
The machine-readable, implicit specification is
`results/exact/unrestricted_rank16_ilp.json`. It is explicitly labelled
unsolved; it is not a materialized solver instance or a certificate.

To prove equivalence for the constants, eliminating `v,z` from (23) gives

\[
Fu-Nu=24Ne+8Np+(8I_1-24I_0)Fp-24\mathbf1=:R_p.
\]

Any integral solution `u` supplies (33) by reducing each singular component
modulo `N`. Conversely suppose (33) holds. Let
`H=256(c-360e)-v` and `D=FH-NH`. The displayed equation implies
`D=256(Fc-Nc-R_p)`, so every component of `D` is divisible by `256N`.
Set

\[
t=3c+\frac{2}{256N}I_0D,\qquad
u=v+92160e-85t.
\]

The Reynolds projection in Section 4.4 shows that `t/3` is a particular
constant correction. The other particular solution is `v/256+360e`;
the affine combination above has coefficients `256` and `-255`, whose sum
is one. Therefore `u` is integral, singular-supported, and satisfies (17).
Adding a sufficiently large integer multiple of `Ne+2I0` makes every
component nonnegative. This changes no other coefficients.

The bound on the auxiliary quotient loses no solutions. The absolute
value of `Fc` is at most `N(N+1)(N-1)/2`; the other numerator in (33)
has absolute value at most `24m+24`. Hence
`|k| <= (N^2-1)/2+1152 < N^2` for the ranks under consideration.
The reconstruction and divisibilities were checked independently on the
saved signed rank-16 data, including construction of a new nonnegative
`u`. Positivity of their other coefficients is still false.

There is also an unrestricted family of valid cuts:

\[
\sum_{b\in x+L}p(b)\le48
\quad\text{for every maximal totally singular }L\text{ and every }x.
\tag{34}
\]

Indeed, character orthogonality gives `sum_(a in L) Fp(a)=N sum_(b in L)p(b)=0`.
The nonnegative numbers `Fp(a)+48`, for `a in L`, thus sum to `48N`.
For `x` outside `L`, their signed Fourier sum is exactly
`N sum_(b in x+L)p(b)` and is at most `48N`. For `x in L` the left side
of (34) is zero. This argument applies to actual individual values, with
no averaging or integrality assumption. Summing (34) over the nontrivial
cosets recovers the old mass bound. It also bounds the total `p` on any
pairwise symplectically orthogonal set of nonsingular labels, because its
differences span a totally singular subspace contained in such an `L`.

**An integral positive-definiteness lemma.** Let `h` be an integer function
on a finite elementary abelian 2-group, with `h(0)=d>=0`. If its restriction
to every subspace of dimension at most `d+1` is positive definite, then `h`
is positive definite on the whole group.

Proof is by induction on `d`. For `d=0`, the two-point restrictions give
`h(a)=0` for all `a`. Otherwise suppose a Fourier coefficient is negative;
multiply `h` by the corresponding character, preserving all hypotheses,
so that `sum h<0`. There is an `a` with `h(a)<0`. The two-point condition
gives `-d<=h(a)<=-1`. Put `j(x)=h(x)+h(x+a)`, so
`0<=j(0)<d`. On any subspace `U` of dimension at most `d`, the function
`j` is the restriction of a positive-definite function on `U+<a>`:
translation-summing multiplies its Fourier spectrum by `1+chi(a)>=0`.
The induction hypothesis therefore makes `j` globally positive definite.
But `sum j=2 sum h<0`, a contradiction. This is a finite constructive
argument, not an appeal to a numerical semidefinite solver.

**Sharper unrestricted multiplicity bound.** At ranks 16–21,

\[
0\le p(a)\le38-r.
\tag{35}
\]

To prove this, write `f=p+32e`, `epsilon=16/N`, and
`g=f+epsilon sigma`, where `sigma=(-1)^Q`. Section 4.1 proves `g` is
positive definite. Fix a nonsingular `a` and put
`h(x)=f(x)-f(x+a)` and `d=h(0)=32-p(a)`.
The function `h+epsilon(sigma-sigma(.+a))=g-g(.+a)` is positive definite,
since its Fourier multiplier is `1-(-1)^B(a,.)>=0`.
On a subspace of dimension at most `r-6`, the perturbation of any
unnormalized Fourier coefficient has absolute value at most
`(32/N)*2^(r-6)=1/2`. The unperturbed coefficients are integers, so all
are nonnegative. If `p(a)>=39-r`, then `d<=r-7`, and the lemma makes
`h` globally positive definite.

Let `Omega={x:Q(x)=1, B(a,x)=1}`. On this set,
`Fh(x)=2(Fp(x)+32)>=32`. Subtracting `32 I_Omega` from this nonnegative
spectrum leaves a nonnegative spectrum. Its inverse Fourier transform is

\[
k+\frac8N(\sigma-\sigma(\cdot+a)),\qquad
k=h-8(e-e_a),\quad k(0)=d-8.
\]

Here we used `FI1=(N^2 e-N sigma)/2`; all constants and signs are exact.
If `d<8`, the value at zero of this positive-definite function is
`d-8+16/N<0`, already impossible. Otherwise its perturbation has absolute
Fourier size at most `1/2` on subspaces of dimension at most `r-5`.
Consequently the integer function `k` is positive definite there. Since
`k(0)+1=d-7<=r-5`, the lemma makes `k` globally positive definite.

For every `x` with `B(a,x)=1` this gives `Fp(x)>=-24`. At singular labels
`Fp(x)` is a multiple of 16, by integral `v` at these ranks, so actually
`Fp(x)>=-16`; the same bound at nonsingular labels follows from `z>=0`.
Thus `Fk(x)=2(Fp(x)+24)>=16` on exactly half of all labels, and is
nonnegative elsewhere. Fourier inversion at zero forces `k(0)>=8`, or
`d>=16`. This contradicts `d<=r-7<=14`. Hence (35) follows. No symmetry
of `p` is assumed at any step. The bounds at ranks 16 through 21 are
respectively `22,21,20,19,18,17`.

The verification script implements the induction as a small-subspace
certificate extractor. It exhaustively checks all norm-one integer
functions on `F2^3`, checks seeded higher-norm examples, and checks every
large-`p` branch excluded by the exact rational inequalities above.

**Contraction cuts.** Isotropic contraction preserves nonnegativity of
`p,v,z` individually, including when the contracted rank is below 16.
For this inherited cone, the preceding argument gives `p<=38-s` at ranks
`7<=s<=15` as well. At `s<=14`, its forbidden branches have `d<8` and
already contradict the residual value at zero. At `s=15`, the only
remaining case is `d=8`: the integral function `k` is globally positive
definite with `k(0)=0`, while its Fourier transform is positive on `Omega`,
again impossible. For ranks `1<=s<=6`, the original two-point bound gives
`p<=floor(32+32/2^s)`. Nonnegative `z` is an inherited premise here, and
is **not** asserted for all arbitrary low-rank positive character vectors.

Consequently, if `D` is totally singular of dimension `k` and `a` is a
nonsingular point of `D^perp`, the rank-16 sum on `a+D` is bounded by
the following list, indexed by `k=0,...,15`:

```
22,23,24,25,26,27,28,29,30,31,32,33,34,36,40,48.
```

In particular, distinct nonsingular orthogonal labels satisfy
`p(a)+p(b)<=23`. Thus any two labels with `p>=12` have `B(a,b)=1`.
There can be at most 32 such labels: 33 of them would have Gram matrix
`J+I`, of rank 32 over `F2` and with kernel generated by the all-ones
vector. They would span the whole label space and have sum zero. But
the quadratic value of that sum is
`33+binom(33,2)=1 mod 2`, a contradiction. This uses the full label
space and individual integrality, with no orbit assumption.
The construction driver therefore caps `p` at 11 on imposed orbits of
size greater than 32, and limits the total orbit size of values at least
12 to 32. The exact Gram-rank and quadratic calculation is recorded
by the verifier.

Individual integrality also yields exact lower facets for the rank-16
`(p,z)` constraint. The previously valid five cuts for `0<=p<=32` were

```
z - p >= 0,
3z - 4p >= -1,
5z - 7p >= -3,
17z - 24p >= -13,
z - 2p >= -19.
```

These were the lower convex hull of
`(p, max(0,ceil((62p-32)/44)))` for all 33 possible integer values of `p`.
Its vertices are `(0,0),(1,1),(4,5),(14,19),(31,43),(32,45)`.
The driver now computes the stronger hull after imposing (35).
At rank 16 its vertices are `(0,0),(1,1),(4,5),(14,19),(21,29),(22,31)`;
the last two facets become `7z-10p>=-7` and `z-2p>=-13`.
Both hulls and the analogous cuts at ranks 17–21 are obtained with exact
integer cross-products, not floating-point convex-hull software.
`scripts/verify_unrestricted_ilp.py` records the bounds, the reconstruction,
and 640 direct coset-identity checks in `results/exact/unrestricted_ilp_checks.json`.
These checks establish valid reductions and cuts, **not infeasibility** of
(33). The billions of individual variables have not been exhaustively solved.

### 4.8 Rooted necessary projections and further individual-label discovery

The latest continuation replays `verify_unrestricted_ilp.py` successfully.
It does **not** supply an unrestricted decision. Two further approaches now
have executable implementations and explicitly scoped evidence.

`scripts/search_rooted_projection.py` uses a legitimate initial symmetry
choice: since the vacuum inequality forces nonzero `p`, an isometry in
`O^+(32,2)` moves a label of maximum multiplicity to a prescribed nonsingular
anchor. Fix a nondegenerate split subspace `U=H^d` containing that anchor.
The pointwise stabilizer acts as the full orthogonal group of `U^perp`.
There are `3*4^d` orbits: each label of `U` is an individual singleton, and
the remaining orbits have nonzero singular or nonsingular complement.

For the orbit-value Fourier matrix `K`, orbit sums transform by `K^T`.
The implementation retains integer sums of `p,v,z` and the integral
constant correction, with the orbit size in every constant term. It also
retains the exact integer hull of the odd inequality, an integer maximum
`1<=k<=22` attained at the anchor, the orthogonal-pair cut against that
anchor and between singleton labels, and the bound on the number of labels
with `p>=12`. Thus every unrestricted solution has a projection satisfying
this model; integer orbit values are never inferred by averaging.

The `d=1` and `d=2` projections are feasible. Their saved witnesses have
respectively `(k,sum p)=(1,1540080)` and `(8,131344)`. The verifier checks
the normal form and reconstructs nonnegative integral constant **sums**
with arbitrary-precision integers. Separately, it divides by orbit sizes
and checks the rational individual-value equations using `K`. Both
rational vectors are positive at every order by Section 4.2. They have
fractional individual coefficients outside `U` and are **not** integral
character vectors. The records are
`results/exact/rooted_projection_d1.json` and
`results/exact/rooted_projection_d2.json`.

All 22 choices `k=1,...,22` are feasible in the `d=1` projection, and
`d=2,k=1` is feasible as well. The independent program
`scripts/verify_rooted_projection.py` checks all 25 saved positive rational
witnesses using the seven original polynomial modular equations. It builds
their slash matrix directly by binomial expansion and also checks the orbit
Fourier geometry by enumerating all 64 labels of a smaller test space. Its
record is `results/exact/rooted_projection_verification.json`. The `d=3`
necessary projection, retaining 64 individual labels, reached a 300-second
time limit; this supplies neither a feasible projection nor an exclusion.

`scripts/search_full_c12_projection.py` supplies a second discovery method
for the individual-label minus-type charge-12 factor. If `K=I1 F I1` on
nonsingular labels, then `(K-N)(K+N/2)=0`, so
`E=I/3+2K/(3N)` projects onto its `+N` eigenspace. The affine factor
equation has orthogonal projection

```
A(p) = I1*(p/3 + 2*Fp/(3N) + 16/N).
```

The search alternates this projection with a bounded integer array of
mass `8*(N+1)` using relaxed reflect-reflect iteration. Floating-point
arithmetic is used only for discovery. A putative solution must pass the
existing butterfly and dense-integer Fourier checks and all four original
polynomial equations before it can be saved as a verified factor. The
known rank-six factor calibrates the affine projection and the exact
verifier. Two 300-second rank-eight runs, with bounds `p<=1` and `p<=8`,
completed 99,518 and 83,619 iterations without a verified point; each used
under 191 MB peak RSS. Their residuals and discovery arrays are explicitly
not certificates or positive solutions. Their records are
`results/exact/projection_c12_r8_upper1_seed905.json` and
`results/exact/projection_c12_r8_upper8_seed906.json`.

The longer individual-label factor ILP run, with CP-SAT linearization level
one, reached its 1,800-second limit without a point or certificate. Its
peak RSS was 1,346,879,488 bytes. See
`results/exact/full_c12_r8_compressed_lin1.json`.

The additional driver `scripts/search_permuted_c12_factor.py` permutes
hyperbolic coordinates while distinguishing their individual nonzero
symbols. Its known rank-six calibration expands the orbit data to all
4,096 labels and passes both exact Fourier methods and all four polynomial
equations. Rank-eight models permuting seven or six hyperbolic coordinates
have 480 and 1,344 orbits. Neither supplied a positive point; their numerical
infeasibility/time-limit messages remain uncertified and scoped to the
imposed construction symmetries.

There is now one additional **exact restricted exclusion**. Impose independent
order-three rotations and all coordinate permutations on fifteen anisotropic
planes, leaving the sixteenth plane individually labelled. This has 64 orbits;
the mass bound leaves only 12 potentially nonzero integer `p` orbit values.
The original Fourier congruences, `Fp>=-48` on singular labels,
`Fp>=-16` on nonsingular labels, the vacuum mass lower bound, the odd
positivity inequality, and the proved individual upper bounds already
contradict each other. No constant-correction elimination or numerical
solver status is needed for this exclusion.

`scripts/certify_rotated_planes.py` proves it in a seven-node exhaustive
binary branch tree. Every leaf closes by an integer linear upper bound or
an impossible residue. Each domain deletion records its original constraint;
the independent replay computes ordinary sets of reachable residues, while
the search uses cyclic integer bitsets. At every branch, replay checks that
the two child domains are disjoint and cover the parent's remaining domain.
The complete model and tree are saved in
`results/exact/rotated_planes_free1_exact_propagation.json`. This is a
certificate for the stated 64-orbit symmetry class, **not** an unrestricted
rank-16 certificate. It does not establish invariance of an arbitrary vector.

The final branch model also uses the affine-flat bounds of Section 4.7
directly. In an orbit with `k>=1` nonzero rotated plane coordinates, choose
two nonzero symbols in each coordinate. Varying their choices with even
total parity gives a nonsingular affine flat of dimension `k-1`, entirely
inside that orbit. Consequently its integer orbit value is at most
`floor(B_(k-1)/2^(k-1))`, where `B_j` is the affine-flat mass bound in
Section 4.7. For `k=1,...,6` these caps are `22,11,6,3,1,0`, and they
remain zero for larger `k`. These are restrictions on invariant orbit
values, not new pointwise bounds on arbitrary vectors.

There are mixed cuts as well. Let `a+D` be a constant-quadratic-value
affine flat in the individually labelled free coordinates, of dimension
`l`. Its direction space is symplectically isotropic, although `Q|D`
may be nonzero. The `k` varying bits in the rotated coordinates can be
constrained to have parity `Q(d)` for `d in D`. The resulting total
direction space is totally singular, orthogonal to its base point, and
has dimension `k-1+l`. This yields
`sum_(x in a+D) p(k,x) <= floor(B_(k-1+l)/2^(k-1))` for `k>=1`.
When `k=0`, only the original nonsingular affine flats with totally
singular direction are used.

`scripts/verify_rotated_plane_certificate.py` is a standalone replay with
no search-code imports and no numerical solver. It reconstructs the
Fourier coefficients from binomial character sums, independently enumerates
the free-coordinate affine flats and verifies their totally singular
embeddings, compares the complete constraint model,
and checks every domain deletion and branch using Python integers and
finite residue sets. Its record is
`results/exact/rotated_planes_free1_certificate_verification.json`.

With two free planes, the strengthened exact branch search reached 1,346
nodes in 120 seconds and left branches open. Its saved tree in
`results/exact/rotated_planes_free2_exact_propagation.json` is explicitly
incomplete and is not a certificate. The unrestricted rank-16 decision,
and hence the positive decision for ranks 17–21, remains unresolved.

### 4.9 Complete full-group frame classes, with individual coefficients retained

The next search now starts from a complete set of **frame** orbits under
`O^+(32,2)`, rather than requiring invariance under a construction subgroup.
This does not yet enumerate complete character vectors or decide (33).

Every positive solution has support span of dimension at least seven.
A binary quadratic form on a space of dimension at most six has at most
48 nonsingular points: if its alternating rank is `2s>0` and it vanishes
on the radical, the number is `2^(d-1) +/- 2^(d-s-1)`; if its restriction
to the radical is nonzero, it is `2^(d-1)`. The maximum for `d<=6` is 48.
Thus a support span of dimension at most six would give
`sum p <= 22*48 = 1056`, contradicting `sum p >= 1152`.
One can therefore choose seven independent nonsingular labels with
positive multiplicity, and can require their span-generating frame to
include a maximum-p label.

An ordered independent nonsingular frame is determined up to a full-group
isometry by its alternating Gram matrix: its diagonal quadratic values
are all one, and Witt extension extends a subspace isometry to the ambient
space. Permuting the frame vectors identifies the Gram matrices precisely
when the corresponding simple graphs are isomorphic. Every graph on
`k<=16` vertices is realized in the split rank-16 space by

```
u_i = e_i + f_i + sum_(j<i) B(u_j,u_i) f_j.
```

There are exactly **1,044** unordered seven-frame classes. The producer
`scripts/frame_orbits.py` computes canonical graph codes and independently
evaluates Burnside's formula over all `7!` permutations. The second program,
`scripts/verify_frame_orbits.py`, instead tests pairwise graph isomorphism
within degree classes and evaluates the cycle-index formula over integer
partitions of seven. The candidates from NetworkX's atlas are not taken
as a completeness premise: distinctness and the independently computed
orbit count establish coverage. The catalog is saved in
`results/exact/frame_gram_catalog_k7.json`. A complete eight-frame catalog
has also been generated by adjoining every possible eighth vertex to
every seven-frame representative, then removing graph-isomorphic
duplicates. It contains **12,346** classes, equal to the independently
computed Burnside count, and is saved in
`results/exact/frame_gram_catalog_k8.json`. Section 4.10 proves that every
possible solution also contains a positive eight-frame.

The pointwise stabilizer of a frame has a useful exact orbit partition.
Let `U` be its `k`-dimensional span, and write `u_t` for the point with
binary coordinates `t`. Every point of `U` is a singleton orbit. Outside
`U`, an orbit is specified by the pairing vector
`s=(B(a,u_1),...,B(a,u_k))` and `Q(a)`. Indeed two such points give
isometric extensions of the identity on `U`; Witt extension applies again.
Only nonempty orbits are retained. Define

```
G(s) = sum_t (-1)^(Q(u_t)+s.t).
```

The number of labels with pairing vector `s` and quadratic value `q` is
`(N^2 + (-1)^q N G(s))/2^(k+1)`. Subtract the points already in `U`
to obtain the outside orbit size. For a row representative `a`, the
Fourier sum over that outside orbit is

```
[N^2 1_(a in U) (-1)^(s.t_a)
 + (-1)^(q+Q(a)) N G(s+s_a)] / 2^(k+1)
 - sum_(u in U, pairing(u)=s, Q(u)=q) (-1)^B(a,u).
```

These are exact integers. At `k=7,r=16` there are 384 orbits, including
all 128 individual labels of `U`. The code checks the Fourier involution,
detailed balance with orbit sizes, and the quadratic Gauss identity.
The independent group audit enumerates **all 40,320 isometries** of
`O^+(6,2)` by the images of a hyperbolic basis. For every frame class of
dimensions one, two, and three, its actual pointwise-stabilizer orbits
agree with the formula, and direct individual-label Fourier sums agree
with the generated matrix. No assumption that a proposed generating set
is the full group is used in this audit.

`scripts/search_frame_projection.py` builds the necessary integer-sum
ILP for each frame class. It requires positive integral coefficients at
the frame points, retains integral coefficients at all other singleton
points, and requires a maximum coefficient to occur somewhere in the
frame. It includes the Fourier congruences, vacuum and odd inequalities,
the exact odd integer hull, constant-correction congruence, orthogonal
pair cuts against the frame and between singleton points, and the bound
on the number of coefficients at least 12. The frame maximum is not
assigned to a particular vertex, so uncolored graph classes suffice.
Every unrestricted solution belongs to at least one of these 1,044
necessary classes. **No integer orbit values are inferred from sums.**

The empty-Gram seven-frame projection is feasible, with maximum one and
mass 674256. Its constants are reconstructed exactly, and the second
program independently checks all seven original polynomial equations.
Its exterior individual coefficients are fractional. Therefore this
point is a positive rational projection, not the requested integral
character vector; it leaves an integral lifting problem even within this
frame class. The complete catalog and verified Fourier partition are
steps toward a covering branch search, not an unrestricted certificate.

Reproduce the catalog, a necessary search, and the independent audit with:

```bash
source ~/miniforge3/etc/profile.d/conda.sh
conda activate instrMCPdev
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/frame_orbits.py --catalog 7
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/search_frame_projection.py --frame 7 --class-index 0 --seconds 180
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/verify_frame_orbits.py
```

The initial search used 226,590,720 bytes peak RSS and the independent
audit used 65,945,600 bytes. Every new process starts the existing RSS
guard before model construction. Results remain explicitly marked
`unrestricted_feasibility_resolved: false`.

### 4.10 The Fourier support-span bound and exact auxiliary searches

Let `U=span_F2(supp p)` and `d=dim U`. The first step gives the bound

```
dim span(supp p) >= 14.
```

Section 4.11 strengthens this to **16** and closes all dimension-14 and
dimension-15 cases. The intermediate bound and searches below are retained
with their precise scope; the exact exclusions supersede those searches.

Here is a nonnegative Fourier row-combination proof. If `d<=15`, the
alternating rank on `U^perp` is at least `32-2d>0`. The quadratic form on
every coset of `U^perp` is therefore nonconstant. Every such coset contains
a nonsingular label, and `Fp` is constant on it because `p` is supported
in `U`. It follows that **every** character of the additive group `U`
has `Fp>=-16` and `Fp=-16 mod 128`.

Quotient `U` by the kernel of `Q` on its bilinear radical, summing `p`
on each coset. This preserves mass, nonnegativity, the quadratic support,
and the Fourier lower bound. Put `2s=rank(B|U)` and `n=2^s`. There are
two cases after this quotient.

If the remaining radical is zero, write `sigma=(-1)^Q` on the
`n^2`-element nondegenerate quotient, and `H` for its additive Fourier
transform. The function `f=p+16e` has `Hf>=0`. All weights
`lambda=Hsigma+n` are nonnegative, since `Hsigma` has values `+/-n`.
The exact weighted sum is

```
sum_chi lambda(chi) Hf(chi) = n^2 [16(n+1)-m] >= 0.
```

Indeed `p sigma=-p`, `p(0)=0`, and Fourier orthogonality gives the
displayed equality. Thus `m<=16(n+1)` for either Arf type.

If a nonsingular radical line remains, write its generator as `a` and
write the quotient as `V + <a>`, with `V` nondegenerate of dimension
`2s`. The only allowed point above `v in V` is `(v,1+Q(v))`; denote its
multiplicity by `P(v)`. For characters nontrivial on `a`, the Fourier
inequalities are `16-H(sigma P)>=0`. Select just those inequalities
where `Hsigma` is positive. Their nonnegative row sum is exactly

```
(n/2) [16(n+1)-m-n P(0)] >= 0.
```

This uses
`H(1_(Hsigma>0))(v)=(n^2 e(v)+n sigma(v))/2`. It again implies
`m<=16(n+1)`. This argument is a positive integer/rational row
combination; it does not average integer multiplicities over a group.

For `d<=13`, one has `s<=6`, and the bound is at most 1040, whereas
vacuum positivity requires `m>=1152`. This excludes all those support
dimensions. The program `scripts/verify_support_span.py` constructs
both sets of nonnegative row weights and checks every allowed coefficient
in the resulting row combinations for both Arf types through `s=7`.
It records each excluded dimension and the exact contradiction in
`results/exact/support_span_certificate.json`.

If `d=14` or `15`, the alternating rank must consequently be 14.
The mass obeys `m<=2064` and `m=-16 mod 128`, hence its only possibilities
are

```
1264, 1392, 1520, 1648, 1776, 1904, 2032.
```

Furthermore `Fp<=m<=2032`, so `z<=16`, and the exact odd inequality
gives `p<=floor((44*16+32)/62)=11` in these support-span branches.
These are conditional sharper bounds, not replacements for the
unrestricted `p<=22` bound when the support span is larger.

For dimension 14 there are exactly two full-group subspace classes,
the two Arf types of a nondegenerate subspace. The prime-two test in
`scripts/certify_support_subspace.py` averages only over explicitly
odd-order stabilizer subgroups. Such averaging preserves `Z_(2)` and
support, so a modular obstruction would apply to every integral vector
in the relevant subspace class. Both constant-correction modular tests
are feasible; their saved residue solutions are not positive solutions.

`scripts/search_full_support14.py` retains all **16,384 individual labels**
on either support subspace. It represents their Fourier transform by
an integer butterfly circuit, with the preceding bounds, all Fourier
congruences, and every nonconstant positivity inequality. It has about
229,000 bounded integer variables, rather than a dense Fourier matrix.
This search imposes no orbit invariance on `p`. Its present stage searches
necessary nonconstant data: an integral constant correction remains an
explicit mandatory check before any found `p` could be a full character
vector. A candidate is first checked by a second, dense two-axis integer
Walsh multiplication, independent of the butterfly circuit. Neither a
time limit nor an uncertified solver infeasibility status settles even
these support branches. Both 300-second runs ended without a candidate,
using peaks of 1,926,512,640 and 1,834,827,776 bytes. The subsequent exact
proofs in Section 4.11 close both branches independently of these statuses.

Reproduce the exact new cut and the two modular checks with:

```bash
source ~/miniforge3/etc/profile.d/conda.sh
conda activate instrMCPdev
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/verify_support_span.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/certify_support_subspace.py --type plus
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/certify_support_subspace.py --type minus
```

### 4.11 Complete support-subspace classes and exact closures

The complete support-subspace catalog is
`results/exact/support_subspace_catalog.json`. It contains **409** classes
under the full group `O^+(32,2)`, with no imposed invariance on `p`.
Parameterize a subspace by the alternating rank `2s`, radical dimension
`t`, and `c=16-s-t>=0`. If `Q` is zero on the radical, its nondegenerate
quotient has plus type (including the zero-dimensional case), or minus
type when both `s,c>0`. If `Q` is nonzero on the radical, there is one
parabolic type for `t>=1`: changing the nondegenerate complement by the
radical removes the choice of Arf invariant. Witt extension makes these
invariants complete for the full-group subspace orbits. The counts are
153 plus/zero types, 120 minus types, and 136 parabolic types, totaling 409.

The generator constructs an actual independent ambient basis for every
class. A second program checks its alternating rank and quadratic Gauss
sum by polynomial elimination, independently of the generator's
Gram-Schmidt computation. As a separate exhaustive finite audit,
all **2,825 subspaces** of the split six-dimensional space are enumerated.
Explicit nonsingular transvections connect precisely the 19 classes
predicted by the formula. Connectivity proves transitivity within each
class without needing to assume that those transvections generate the
full orthogonal group; the invariants prevent larger-group mergers.

This catalog now gives a concrete **finite integer branch cover of the
full problem**, saved in `results/exact/full_group_branch_ilp.json`.
Every branch retains all variables and constraints of the exact bounded
ILP (33), including the original integral constant correction. For its
representative basis, let `u_t` be the XOR of basis vectors indexed by
the set bits of `t`. Add the integer linear constraints

```
p(a)=0                                           (a outside U),
sum_(t: y.t=1) p(u_t) >= 1                      (every nonzero y in U*).
```

The second family says that the positive support spans exactly `U`.
Every unrestricted solution belongs to one of the 409 branches after
a full-group label permutation, applied to **all** its variables.
Conversely, any branch solution satisfies the original unrestricted ILP.
Thus their disjunction is exactly equivalent to the original problem;
no averaged integer coefficients or omitted constants are involved.
The verifier checks all branch representatives and attached exact
closures against the catalog, the base-ILP file hash, and the finite
linear characterization of exact support span. There are 268 closed
leaves and 141 open leaves. The potentially huge coefficient systems
inside the open leaves have not been exhaustively solved.

Here are the additional exact closures. All use the necessary integer
inequality `z>=p` at rank 16. Let `K` be the Fourier matrix on the
nonsingular points of a nondegenerate `2s`-dimensional quadratic space,
let `n=2^s`, and let `epsilon` be its Arf sign. Direct character
orthogonality and the quadratic Gauss sum give

```
K^2 = (n^2/2) I - (epsilon*n/2) K,
K 1 = (epsilon*n/2) 1.
```

For plus type the first identity gives the exact sum of squares

```
||(K-n/2 I)P||^2 = (3n/2) [(n/2)||P||^2 - <P,KP>] >= 0.
```

**Dimension 14, nondegenerate.** Here `n=128`. In plus type,
`KP>=128P-16`, hence, writing `S=sum P^2`, `T=<P,KP>`, and `m=sum P`,
the SOS gives `0<=64S-T<=-64S+16m<=-48m<0`. This uses individual
integrality through `S>=m`. In minus type, summing the same inequality
gives `192m<=16*8256`, or `m<=688<1152`.

**Dimension 15, singular radical.** Write `p0,p1` for the two fibres
over the nonsingular points of the dimension-14 quotient, and put
`P=p0+p1`, `h=p0-p1`, `H=sum h^2`. Their common odd coefficient satisfies
`Z>=max(p0,p1)`. In minus type, summing gives `128m<=16*8256`, hence
`m<=1032`. In plus type,

```
<P,KP> >= 128 sum P max(p0,p1)-16m
          >=64(sum P^2+sum P|h|)-16m.
```

The SOS bounds its left side by `64 sum P^2`, giving
`H<=sum P|h|<=m/4<=508`. On the other hand all Fourier coefficients
of `h` are `-16 mod 128`, and `h(0)=0`. The integer inequality
`(x+16)(x-112)>=0` for `x=-16 mod 128`, summed over its Fourier
coefficients and using Parseval, gives `H>=1792`. This is impossible.

**Dimension 15, nonsingular radical.** Choose a hyperbolic partner to
its radical line, so that the dimension-14 complement `V` is split.
Write `p(v,t)=P(v)` at the unique permitted `t=1+Q(v)`, and let
`t0=P(0)`, `m=sum P`. With `F` the symplectic Fourier transform of `V`,
put `Z=(FP+16)/128`. It is a nonnegative integer function and `Z>=P`,
since actual nonsingular support labels evaluate this transform.
Let `k=Z(0)=(m+16)/128`, so `10<=k<=16`. The positive Gauss-row
certificate in Section 4.10 gives `k+t0<=16`.

Put `D=Z-P>=0`. Fourier orthogonality and Parseval give exactly

```
sum D = 128(t0+16)-m,
sum (Z^2-P^2) = 32t0+256,
D(0) = k-t0.
```

On the other hand, individual integrality gives

```
sum (Z^2-P^2)
 = sum (D^2+2PD)
 >= (k-t0)^2+2t0(k-t0)+sum D-(k-t0).
```

All **28** pairs `10<=k<=16`, `0<=t0<=16-k` are checked exactly.
There are 27 strict contradictions. Equality is possible only at
`(k,t0)=(16,0)`, where `D=16e` and
`FP=128P+2048e-16*1`. Let `sigma=(-1)^Q` and `H=F(sigma P)`.
The exact Weil identity `F sigma F=128 sigma F sigma` implies
`H=-16` at every nonsingular label. But characters nontrivial on the
radical have Fourier value `-H`, and their required congruence implies
`H=16 mod 128`, a contradiction. This closes the last branch.

These proofs establish the unrestricted bound

```
dim span(supp p) >= 16.
```

They are implemented in `scripts/verify_support_span.py` and replayed
by `scripts/check_support_span_certificate.py`, which imports no producer
code. The replay uses dense two-axis integer Fourier multiplication,
direct restricted Fourier matrices in smaller dimensions, symbolic
integer/rational identities for the general dimension, and a separately
enumerated list of all 28 moment branches. The record is
`results/exact/support_span_certificate_verification.json`.

**Further subspace closures.** If `c>0`, the alternating rank on
`U^perp` is `2c`, so the `Fp>=-16` argument holds at any support
dimension. It excludes all types with `s<=6`. If `c=0` and the radical
is singular, isotropic contraction gives `m<=48(2^s-1)`. If `c=0` and
the radical is nonsingular, contract its singular kernel and choose a
hyperbolic partner to the remaining radical line. The positive Gauss
rows now have bound 48 in place of 16, giving `m<=48(2^s+1)`.
These close every `c=0,s<=4` type. They also cover the totally singular
and maximal isotropic boundary cases without assuming a nondegenerate
complement where none exists.

There is an additional exact closure at **dimension 16, nondegenerate
plus type**. Here `n=256`, `K1=128*1`, `K^2=32768I-128K`, and
`Z=(KP+16)/128>=P` is integral. Put `D=Z-P`. Then

```
sum D = 4080,
KD+256D = 48*1,
sum D^2 + 3<P,D> = 3m/8+510.
```

The final identity follows by expanding `||KP-128P+16||^2/128^2`
and applying the quadratic equation for `K`. Section 4.10 gives
`m<=16(256+1)=4112`, so its right side is at most 2052. Its left side
is at least `sum D=4080`, since `P,D` are nonnegative integers.
This contradiction is independently checked by rational polynomial
coefficient comparison in the replay script.

**Dimension 16, nondegenerate minus type.** This class is now excluded
as well. Use `n=256`, `K^2=32768I+128K`, `K1=-128*1`, and
`Z=(FP+16)/128` on all quotient labels, extending `P` by zero on `Q=0`.
On nonsingular labels set `D=Z-P>=0`, and extend `D` by zero elsewhere.
It is an integer function. If `m=sum P`, the exact identities are

```
sum D = 4112-2m,
FD = 256P-16                         on Q=1,
FD = 4096e+48-256Z                  on Q=0.
```

The mass bound `sum D>=0` gives `m<=2056`; hence
`m=128k-16` for `10<=k<=16`. Put `h=16-k`, so
`sum D=48+256h`. The bound `FD<=sum D` first gives `P<=h`.

Equality `P(a)=h>=1` would give `FD(a)=sum D-64`. Thus the multiset
specified by `D` has exactly 32 entries in `B(a,b)=1`, counted with
multiplicity. For `x in a^perp`, the Fourier sum of this 32-entry multiset
is `(FD(x)-FD(x+a))/2`. The congruences above make this `32 mod 128`
if `Q(x)=0`, and `-32 mod 128` if `Q(x)=1`. Its absolute value is at
most 32, so it is exactly `32(-1)^Q(x)`. Choose singular `x,y in a^perp`
with `B(x,y)=1`, possible by a full-group isometry sending `a` into an
anisotropic plane and choosing a hyperbolic plane in its complement.
The multiset's Fourier sums at `x,y,x+y` would then be `32,32,-32`.
The first two force every entry to pair trivially with both `x` and `y`,
contradicting the third. Equivalently, for its four nonnegative pairing
bin counts, adding the three zero constraints gives
`0=2*32+4*bin_11>=64`. Therefore `P<=h-1` whenever `h>=1`.

Write `S=sum P^2`, `J=sum P D`. Applying the quadratic equation for `K`
and Parseval to the integral function `Z` gives

```
sum_(Q=0) Z(Z-1) = S-J-3570-5m/8 >= 0.
```

The odd inequality gives
`D(a)>=max(0,ceil((18P(a)-32)/44))`. Consequently
`S-J<=m max_(0<=j<=h-1)[j-max(0,ceil((18j-32)/44))]`.
For `h=6,5,4,3,2`, these maxima are `3,3,2,1,1`; their respective
mass branches are `1264,1392,1520,1648,1776`, and every upper bound
is strictly below `3570+5m/8`. For `h=1,0`, the preceding Fourier
bound forces `P=0`, contradicting positive mass. Thus all seven mass
branches close. The independent replay derives the moment identity
coefficient by coefficient, verifies the residual Fourier identity on
individual labels, exhausts the four-bin short-word contradiction, and
checks all seven exact rational inequalities.

**Dimension 16, singular radical and minus quotient.** Write the four
radical fibres over the minus dimension-14 quotient as `p_0,...,p_3`,
and put `P=sum p_i`, `Z=(FP+16)/128`. Summing on nonsingular quotient
labels gives `sum Z=1032-m/2`. Since every `p_i<=Z`,
`m<=4 sum Z`, so `m<=1376`. Only the congruent mass **1264** remains,
and `sum Z=400`. Also `Z<=10`, and the odd inequality gives `p_i<=7`.

At each nonsingular quotient label the following exact local inequality
holds:

```
4 sum_i p_i^2 - (sum_i p_i)^2 <= 8(4Z-sum_i p_i).
```

The certificate exhausts all 1,077 sorted local patterns with
`0<=p_i<=7`, `0<=Z<=10`, and `44Z+32>=62p_i`; the independent replay
instead exhausts all **11,814 ordered** permitted patterns. Summing
gives an upper bound `8(1600-1264)=2688`.
On the other hand, the three nontrivial Fourier slices `h` on the radical
have `h(0)=0`, since the quotient origin lifts only to singular labels.
Every Fourier value of each slice is `-16 mod128`. Applying
`(x+16)(x-112)>=0` and Parseval gives `sum h^2>=1792` for each slice.
Their total is exactly the left side of the displayed local inequality,
by the four-point Walsh identity, and is therefore at least 5376.
This contradiction closes this class without a solver status.

In total these proofs close **268 of the 409** support-subspace classes.
The remaining **141** classes start with two dimension-16 types:
a two-dimensional singular radical with plus quotient, and
a radical on which `Q` is nonzero. Both have mass
at most 2064 (with the seven congruent possibilities at most 2032) and
`p<=11`, by Section 4.10.

The calibrated driver `scripts/search_minimal_support16.py` retains all
**65,536 individual labels** of each of these two remaining types,
and retains the superseded minus-type models for provenance. A shared
radix-16 Fourier circuit reduces the model size, with exact integer
auxiliary variables. Its calibration fixes 256 nonsymmetric inputs
and independently checks every output by dense integer multiplication.
The search still needs a separately checked constant correction before
any discovered nonconstant data could become a full character vector.
The full original problem, with the constant correction included, remains
the bounded ILP in Section 4.7. The catalog and cuts have not solved the
141 open classes, and no unrestricted decision is claimed. The first
nondegenerate-minus attempt was stopped by the RSS guard at 2.70 GB.
With solver preprocessing disabled, the same 326,016-variable model
ran for 180 seconds and ended without a candidate at 2.09 GB peak RSS.
The exact proof above, not either solver run, closes that class.

There is a further cut valid in **every** class with `c>0`. The binary
code whose generator columns are the multiset given by `p` has all weights
divisible by 64, since `Fp=-16 mod128` and `m=-16 mod128`. It has no
word of weight 64. To prove this, restrict its generator columns to such
a word's 64 positions. Every restricted word has weight 0,32, or64:
the intersection of two original words has weight divisible by32.
Thus the normalized Fourier transform of the restricted multiset has
values `0,+1,-1` and value one at zero. An integer norm-one positive
definite function is a character on a subgroup, extended by zero:
equality in the two-point Gram inequality makes its nonzero positions a
subgroup and forces multiplicativity there. Fourier inversion therefore
makes the restricted multiset uniform on an affine flat.

Its integral positive multiplicities and mass64 give affine dimension
at most 6. The quadratic form is constant one on the flat. If its
direction is totally singular, the inherited affine-flat bound is at
most 28. Otherwise `Q` is a nonzero linear function on its isotropic
direction; splitting along its kernel gives two nonsingular affine
flats of dimension at most 5 and mass 32 each, exceeding the bound 27.
Both cases are impossible. This second case is necessary: a constant-Q
affine flat need not have totally singular direction.

Consequently every nontrivial character of the support span has
`Fp<=m-256`, or `Z(chi)<=Z(0)-2`. The exact verifier checks all 13
possible affine dimension/direction cases. Its independent replay also
exhausts all 51 positive definite integer norm-one functions on `F2^3`
and checks their subgroup/affine-Fourier structure. The cut is included
in the next individual-label runs, whose filenames end in `_gap.json`.
The two earlier open dimension-16 runs ended at their 180-second limits
without candidates, using peaks 2.45 GB and 2.44 GB; those statuses are
not exclusions. The next runs with explicit gap constraints were stopped
by the RSS guard at 3,026,059,264 and 2,815,262,720 bytes, still below
4 GB. Their records explicitly identify memory stops rather than a
feasibility decision.

The gap now strengthens to **three**, also for all classes with `c>0`.
First, the same character-orthogonality proof as (34), using
`Fp>=-16` everywhere in these classes, gives mass at most 16 on every
nonsingular affine flat with totally singular direction. In dimensions
at most 4 the bound is strictly 15. For if such a flat had mass 16,
contracting its direction would give `p'(a)=16` at rank `r'>=12`,
while `p'+16e` remains positive definite. Equality at `a` forces this
function to be invariant under translation by `a`. On `B(a,x)=1`
its Fourier transform is zero, hence `Fp'(x)=-16`; for nonsingular
`x` this gives `z'(x)=0`, and the inherited inequality `z'>=p'`
forces `p'(x)=0`. Translation invariance and the quadratic support
force `p'` to vanish everywhere else except at `a`. Thus `p'=16e_a`.
But its odd coefficient at `a` would be

```
44*2^(14-r') + 2^(21-r') - 62*16
  = 172*2^(14-r')-992 < 0                  (r'>=12),
```

contradicting positivity. This checks all five possible contraction ranks
by exact rational arithmetic, including cases with nonintegral forced z.

A codeword of weight 128 would induce a 32-divisible restriction code
of length 128. If that restriction had a word of weight 32 (or its
complement of weight 96), restriction again would give a 16-divisible
code of length 32: triple intersections of a 64-divisible code have
weights divisible by 16, by the exact polarization identity.
The norm-one Fourier argument then makes those 32 columns uniform on
an affine flat of dimension at most 5. A singular direction contradicts
the mass 16 bound directly; a nonsingular direction splits into two
mass 16 flats of dimension at most 4, contradicting the strict bound 15.
Thus weights 32 and 96 are absent. The remaining restriction weights
are 0,64,128, so the original weight 128 multiset is itself uniform on
an affine flat. Its mass 128, or the masses 64 of its two halves, again
contradict the mass 16 bound. Hence weight 128 is impossible as well.

Every nonzero codeword therefore has weight at least 192, giving
`Fp<=m-384` and `Z(chi)<=Z(0)-3` on nontrivial support characters.
The independent verifier checks the contraction values, both polarization
identities, and all affine-flat direction cases. The search driver can
fix `--mass-index k`, `10<=k<=16`, meaning `m=128k-16`, and impose
the gap directly in the variable domains. This avoids the additional
65,535 gap constraints in each fixed-mass run. Such branches together
cover the seven mass values; a single branch is not an unrestricted
search. New records use `_gap3_k{k}.json` and capture the source hash
at process startup, so later edits cannot change the recorded code hash.

All seven mass branches for each of the two smallest open types have now
been attempted by `scripts/run_support_mass_sweep.py`. The fourteen
fixed-mass models supplied no candidate; their time limits are **not**
exclusions. Their largest peaks were 1,855,995,904 bytes for the
singular-radical plus type and 1,851,293,696 bytes for the nonsingular
radical type. The sweep uses fresh processes, preserving the per-process
memory ceiling and recording every branch separately.

`scripts/audit_full_group_round.py` checks the complete branch cover,
certificate and base-ILP hashes, the independent verification records,
all fourteen saved mass-branch outcomes, and their memory records.
Its report is `results/exact/full_group_round_audit.json`. The final
state is still **268 exact closures, 141 open branches, no unrestricted
certificate and no positive integral character vector**. In particular,
the two smallest radical types remain open despite the completed
discovery sweeps; the other 139 open subspace types also require work.
Ranks 17–21 are not decided, although a rank-16 positive exclusion would
propagate to them by the existing isotropic-contraction theorem.

Reproduce the full-group catalog and independent certificate replay with:

```bash
source ~/miniforge3/etc/profile.d/conda.sh
conda activate instrMCPdev
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/verify_support_span.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/support_subspace_catalog.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/check_support_span_certificate.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/search_minimal_support16.py --calibration
```

### 4.12 Exact moment certificates close the remaining dimension-16 types

The two radical types left open in Section 4.11 are now excluded. This
closes **270 of 409** full-group branches and proves
`dim span(supp p) >= 17`. The other **139** classes remain open. These
exclusions apply to every individual-label function in the stated support
classes, with no symmetry imposed on its coefficients. They contradict
necessary nonconstant constraints, so hold irrespective of the constant
correction; that correction remains in every branch of the full ILP.

Here is the exact necessary moment formulation. On the split
14-dimensional quotient put `n=128`, let `F` be the symplectic Fourier
matrix, and write `sigma=(-1)^Q`. In both cases the mass is
`m=128k-16`, `10<=k<=16`, and all nontrivial support characters have
Fourier coefficient at most `m-384`, by Section 4.11. Thus every normalized
Fourier value away from the trivial character is an integer between zero
and `k-3`. The small-flat cut bounds each radical-fibre sum by 15.

**Singular radical, plus quotient.** Write the four individual fibre
values at a nonsingular quotient point as `p_0,...,p_3`, and put
`P=sum p_i`, `A=sum p_i^2`, `Z=(FP+16)/128`. At each such point,

```
0 <= Z <= k-3,  p_i >=0 integral,  P<=15,
44Z+32 >=62p_i.
```

There are 8128 nonsingular quotient points and 8255 nonzero singular
points. At the latter points only the integer `0<=Z<=k-3` is needed;
the origin has `Z(0)=k`. Fourier orthogonality, the quadratic equation
for the restricted Fourier matrix, and Parseval give the following
linear equations in the counts of the finitely many local patterns:

```
sum_odd P = m,
sum_odd Z = m/2+1016,
sum_odd (2Z^2-P^2+PZ) = 3m/8+254,
sum_even_nonzero Z = 1032-m/2-k,
2 sum_even_nonzero Z^2 - sum_odd(P^2+PZ) = -3m/8+258-2k^2.
```

The three nontrivial radical Fourier slices vanish at the quotient
origin and have all Fourier values `-16 mod128`. The integer inequality
`(x+16)(x-112)>=0` therefore gives the additional inequality

```
sum_odd (4A-P^2) >=3*1792=5376.
```

For each of the seven values of `k`, an exact rational combination of
these equations, the pattern count equations, and this last inequality
has nonnegative coefficient on every pattern variable but a strictly
negative right-hand side. The full multipliers are in
`results/exact/support_moments_radical_plus.json`. Pattern-count
integrality is not needed for these contradictions; integrality of
each original `p_i,Z` is retained by exhaustive enumeration of the
allowed local patterns.

**Nonsingular radical.** Split its two-dimensional radical into one
nonsingular and one singular direction. Over each quotient point `v`,
only the nonsingular-radical coordinate `1+Q(v)` is allowed. Denote
the two remaining individual fibre values by `p_0(v),p_1(v)`, and put

```
P=p_0+p_1, h=p_0-p_1,
Z=(FP+16)/128, W=(16-F(sigma P))/128,
tau=P(0), ell=W(0), Z(0)=k.
```

The Gauss-row bound gives `0<=tau<=16-k`, and the Fourier gap gives
`0<=ell<=k-3`. These are **280** exhaustive `(k,tau,ell)` branches.
Away from zero, `P<=15`, `0<=Z,W<=k-3`, and
`44Z+32>=62p_i`, with all four local entries integral and nonnegative.
Let `M=sum sigma P=16-128ell`. Direct Fourier identities give

```
sum Z =128(tau+16),       sum sigma Z = M+16,
sum W =128(16-tau),       sum sigma W =16-m,
sum (Z^2-P^2) =32tau+256,
sum (W^2-P^2) =-32tau+256,
sum (sigma P^2+ZW) =256,
sum sigma(Z^2+PW) =3M/8+2,
sum (sigma W^2-PZ) =2-3m/8.
```

Separate the even and odd point counts and masses, and remove the
origin contributions `(P,Z,W)=(tau,k,ell)`. These become 13 exact
histogram equations. The two remaining Fourier slices, `Fh` and
`-F(sigma h)`, have values `-16 mod128`. Applying the same integer
Parseval inequality to each gives
`sum h^2>=1792+96|h(0)|`. Since `h(0)` has parity `tau` and absolute
value at most `tau<=6`, removing the origin yields the fourteenth row:

```
sum_(v!=0) (p_0-p_1)^2 >=1792+96epsilon-epsilon^2,
epsilon=tau mod2.
```

Every one of the 280 branches has an exact rational Farkas certificate
in `results/exact/support_moments_radical_nonsingular.json`.

`scripts/search_support_moments.py` uses numerical linear optimization
only to propose dual multipliers. It then converts them to rational
numbers and checks every coefficient and the negative constant exactly.
`scripts/check_support_moments.py` imports no model-generation code:
it independently rebuilds the equations, enumerates **ordered** local
fibres instead of sorted patterns, clears all denominators, and checks
the Farkas inequalities using integer arithmetic. It also checks 117
Fourier identities by dense integer Walsh multiplication, including on
all 16384 quotient labels. The independent replay passes for all 287
branches, using less than 42 MB peak RSS in `instrMCPdev`.

The catalog and full-group branch cover now attach these certificates
to both previously open dimension-16 types. Reproduce with:

```bash
source ~/miniforge3/etc/profile.d/conda.sh
conda activate instrMCPdev
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/search_support_moments.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/search_support_moments.py --type radical_nonsingular
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/check_support_moments.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/support_subspace_catalog.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/check_support_span_certificate.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/audit_full_group_round.py
```

**Extension to all radical sizes and the coisotropic boundary.** The
moment argument now closes every support class with alternating rank 14,
and two further pairs of coisotropic classes. The current complete catalog
therefore has **294 exact closures and 115 open classes**. Every remaining
support has alternating rank at least 16. The dimension bound stays 17.

First, the Fourier cone used above also holds when the complement rank
is zero and the radical dimension `t` is at least seven. In that case
`U^perp=rad(U)`. For any fixed character on a nondegenerate complement
inside `U`, all radical characters except `Q|rad(U)` have nonsingular
ambient representatives. Their Fourier values are `-16 mod128`.
Summing over all `2^t` radical characters gives `2^t` times an integer
Fourier sum on a single radical fibre. Since `128|2^t`, the one missing
value is also `-16 mod128`. Its original singular positivity bound is
`Fp>=-48`, which the new residue strengthens to `Fp>=-16`.
Thus **every** Fourier value is at least -16 and is -16 modulo 128,
whenever `c>0` or `t>=7`.

All the mass, flat, and codeword-gap arguments from Section 4.11 use
only this Fourier cone, individual integrality, and the original odd
positivity inequality; their conclusions therefore extend to these
coisotropic classes. In particular the Gauss-row mass bound excludes
the `c=0,s=5,6` types. The remaining alternating-rank-14 classes have
the same seven possible masses and gap `Z(chi)<=k-3` as before.

For a singular radical of arbitrary size, put `P=sum_i p_i` and
`A=sum_i p_i^2`. The fibre mass bound is `P<=16`. Directly applying
`(Fp+16)(Fp-112)>=0` on the whole support and Parseval at `p(0)=0`
gives the necessary norm inequality `sum A>=1792`, independently of
the radical dimension. Use this in place of the four-fibre variance
row. All other plus/minus quotient moments are unchanged, with the
Arf sign included in the restricted Fourier quadratic equation.
There are exact Farkas certificates for all seven masses in both signs.

For a nonsingular radical, let its singular kernel have `R` elements.
For each of its characters `eta`, the fibre transform `h_eta` has
`|h_eta(0)|<=tau<=6`. The paired Fourier-slice argument gives
`sum_(v!=0) h_eta(v)^2>=1792`, since
`96|h_eta(0)|-h_eta(0)^2>=0`. Summing over `eta` and using the
`R`-point Parseval identity gives `sum_(v!=0,i) p_i(v)^2>=1792`.
Use this dimension-independent row in the 14-row system above and
relax every fibre mass to 16. All 280 origin/mass cases still have
exact rational Farkas certificates.

Only a tiny local check is needed even with many radical fibres. If
each `p_i<=b=floor((44Z+32)/62)` and `sum p_i=P<=16`, then

```
sum p_i^2 <= floor(P/b)*b^2+(P mod b)^2
```

(with `P=0` when `b=0`). Moving mass between two nonextremal entries
proves this bound. Each Farkas multiplier on the norm row is nonpositive,
so checking this largest square sum certifies every individual local
pattern, regardless of how many zero entries or fibres it has.
The independent checker derives the same maxima by dynamic programming
over ordered slots and checks all integer-scaled dual columns.

The certificates are the three
`results/exact/general_support_moments_s7_t8_*_unbounded.json` files.
The `t8` filename is the discovery driver's parameter; the checked
inequalities do not impose a radical-size bound. Independent verification
is in `results/exact/general_support_moment_verification.json`, produced
by `scripts/check_general_support_moments.py`. It checks 294 exhaustive
dual branches (7 plus, 7 minus, 280 nonsingular), the local square-norm
bounds, and the large-radical congruence completion. The largest completed
universal discovery run used 400 MB, and the replay used less than 20 MB.
An earlier uncompressed nonsingular sweep stopped at its 1 GB guard;
its partial log is provenance, superseded by these complete certificates.

Reproduce the universal checks and update the catalog with:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/search_general_support_moments.py --s 7 --t 8 --unbounded-fibres
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/search_general_support_moments.py --s 7 --t 8 --minus --unbounded-fibres
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/search_general_support_moments.py --s 7 --t 8 --nonsingular --unbounded-fibres
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/check_general_support_moments.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/support_subspace_catalog.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/check_support_span_certificate.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/audit_full_group_round.py
```

**Stronger small-flat cuts in the uniform Fourier cone.** For all classes
with `c>0` or `t>=7`, the nonsingular affine-flat mass bounds in dimensions
zero through five now sharpen to

```
11, 12, 13, 14, 15, 16.
```

Here a flat has totally singular direction and lies in its direction's
orthogonal complement, as in Section 4.7. To prove the new step, suppose
a flat of dimension `k<=3` had mass 15 and contract its direction. The
integer positive-definite function `f=p'+16e` gives
`h=f-f(.+a)` positive definite with `h(0)=1` and `h(a)=-1`.
The norm-one lemma from Section 4.11 gives `h=chi*1_H` for a subgroup
`H` and one of its characters. Set `K=H intersect a^perp`; it contains
`a`. For `x in K` other than `0,a`, quadratic support and nonnegative
`p'` force `h(x)=-(-1)^Q(x)`. Consequently the quadratic sign
`(-1)^Q chi` descends to `K/<a>`, equals one at zero, and equals minus
one everywhere else. Such a quadratic space has dimension at most two:
three independent vectors of quadratic value one, with their pair sums
also of value one, have a triple sum of value zero by polarization.
Thus `dim K<=3`, `dim H<=4`, and a nonzero Fourier coefficient of `h`
is at most 16. But inherited Fourier congruences make each such coefficient
divisible by `256/2^k>16`. This excludes mass 15 in dimensions at most
three, sharpening their bounds to 14.

A short two-row congruence gives the remaining improvements. Suppose
the mass bound in dimension `k+1` is `B<16`, and a dimension-`k` flat
attains `B`. After contraction, all other nonsingular labels orthogonal
to `a` have zero multiplicity, since their pair with `a` has mass at
most `B`. Therefore `h=f-f(.+a)` restricts on `a^perp` to
`(16-B)(e-e_a)`. For `B(a,x)=1`, Fourier orthogonality gives

```
Fh(x)+Fh(x+a)=4(16-B).
```

Each summand is divisible by `256/2^k`. This is impossible for
`B=14,k<=2`, then `B=13,k<=1`, then `B=12,k=0`. Applying the cuts
in this order proves the displayed list. No float optimization enters
this argument. `scripts/verify_norm_one_flat_cut.py` exhausts the 51
norm-one functions on `F2^3`, checks all 64 three-variable quadratic
polynomials, and checks each exact divisibility contradiction. Its record
is `results/exact/norm_one_flat_cut.json`.

The current dimension-17 discovery models use these new bounds and,
in the singular-radical minus type, the nonnegative residual `D=2Z-P`.
There `sum D=8224-3m`, and exact Fourier identities give
`FD=512P+128Z-48` on nonsingular points and
`FD=8192e+80-384Z` on singular points. Comparing with `|FD|<=sum D`
adds `4P+Z<=65-3k` on nonsingular points and `Z<=21-k` on nonzero
singular points. The joint driver `scripts/search_two_fibre_moments.py`
also retains both fibre values and the Fourier cross moments of their
sum and difference. Some mass cases are separated, but these systems
still have unclosed cases. They have not changed the catalog's current
294/115 counts or supplied a positive integral character vector.

The independent partial replay `scripts/check_dimension17_moments.py`
checks **227** exact dual certificates and verifies the residual identities
on all 65536 quotient labels. With `m=128k-16`, the certified mass
restrictions within dimension 17 are:

| Support type | Exactly excluded mass indices in the audited models | Scope still open |
|---|---|---|
| Singular radical, plus quotient | Every `k=10,...,32` | None: this full support class is exactly excluded |
| Singular radical, minus quotient | Every `k=10,...,32` | None: this full support class is exactly excluded |
| Nonsingular radical | Every `k=10,...,32` | None: this full support class is exactly excluded |

The original partial records are in
`results/exact/dimension17_partial_moment_verification.json`; the subsequent
complete cover is in `results/exact/dimension17_complete_mass_verification.json`.
No partial mass closure is counted as a complete support-class exclusion. The joint
sum/difference moment lattice is feasible modulo 65536 in ten tested
surviving cases, with exact sparse modular witnesses in
`results/exact/joint_moment_congruences.json`. These witnesses need not
be nonnegative histogram counts or admit any individual-label lift.

The construction driver `scripts/search_support17_orbits.py` imposes an
odd-order torus/Frobenius group on a rank-seven summand, or on rank-three
and rank-five summands, while retaining the radical coordinates. Six
small models (the three support types for each construction) gave no
candidate. Their numerical solver statuses are not certificates for the
unrestricted problem. Every candidate from this driver would still need
individual-label expansion and the original integral constant correction.
The full exact 409-branch cover retains that correction throughout.

**Geometry beyond the moment histograms.** The necessary joint-moment
systems actually admit nonnegative **integer** histograms at `k=10,
ell=0` in both singular-radical signs. Their binary weight enumerators
have all **1265** dual MacWilliams coefficients nonnegative and integral.
`scripts/check_joint_moment_histograms.py` independently reconstructs the
moment rows and computes the full transform by a recurrence different
from the search driver's binomial formula. These histograms have no
individual-label lift or constant correction, and are not character
vectors. They show that those moments and ordinary weight-enumerator
tests alone cannot close the remaining case.

An additional geometric cut does close **plus type, `k=10`**, updating
the mass table above. The aggregate fibre function `P` on the plus
16-dimensional quotient obeys `P(v)+P(w)<=13` for orthogonal distinct
nonsingular points. Therefore the points with `P>=8` form a clique
of pairwise nonorthogonal vectors, with size `h<=16`; every point
with `P=6` or 7 is nonorthogonal to all of them. For an independent
such clique the number of common nonsingular nonorthogonal points is

```
C_h = 256/2^(h+1) * [256 - sum_(j=0)^h binom(h,j) (-1)^(j(j-1)/2)].
```

This follows by expanding the character indicators `B(v,a_i)=1`
and applying the quadratic Gauss sum. A dependent clique necessarily
has odd size, its sum is zero, and it has no common nonorthogonal
point; thus the same nonnegative `C_h` remains an upper bound.
The values for `h=0,...,16` are

```
32640,16256,8128,4096,2080,1056,528,256,120,56,28,16,10,6,3,1,0.
```

Branch on the exact count `h` and impose `#{v:P(v)=6 or7}<=C_h`.
All `8*17=136` `(ell,h)` branches at `k=10` have exact rational
Farkas contradictions. `scripts/check_joint_heavy_certificate.py`
independently enumerates all subset signs for the Gauss count, handles
the dependent-clique cases, checks every ordered local fibre column,
and checks the polarized Fourier identities on all 65536 quotient
points. The verification is
`results/exact/dimension17_plus_k10_heavy_verification.json`.

Tests of the same strengthened system at `k=11,16,28` retain surviving
`ell=0,h=0` projections. The three necessary integer orbit-sum models
on dimension-17 supports also reached their 60-second limits without
a point; their timeouts decide nothing. The catalog remains at
**294 closed classes and 115 open classes**. All completed processes
remain below 4 GB, with guards on every new discovery/replay program.

**Latest strengthening: `p<=9` in the uniform Fourier cone.** The
initial norm-one argument above can use the inherited inequality
`z'>=p'` to exclude mass 15 on every nonsingular flat of dimension
`k<=5`, without relying on its last Fourier-divisibility step. Indeed
the subgroup `K=H intersect a^perp` has dimension at most three.
Its quadratic form is linear in the nonsingular radical direction `a`,
so exactly half its points have `Q=1`. Apart from `a`, each such point
has multiplicity one; nonsingular points of `a^perp` outside `K` have
zero multiplicity. Thus

```
sum_(x in a^perp) p'(x) <=15+(8/2-1)=18,
Fp'(a)<=18,
z'(a)=2^(k-7)*(Fp'(a)+16)<=34*2^(k-7)<15  (k<=5).
```

This contradicts `z'(a)>=p'(a)=15`. The value 16 was already excluded
through dimension four; at dimension five it is excluded by the same
equality argument from Section 4.11 with `z'>=p'`: equality would force
`p'=16e_a` and hence `z'(a)=8<16`. Therefore all dimensions zero
through five have mass at most 14. The two-row congruence recursion
then gives the final current bounds

```
flat dimension: 0   1   2   3   4   5   6
mass upper:    9  10  11  12  13  14  16.
```

For the recursion, the largest initial step is `B=14,k=4`, whose row
sum is 8 but whose required divisor is 16. Subsequent levels are
`B=13,k<=3`, `B=12,k<=2`, `B=11,k<=1`, and `B=10,k=0`; every row
sum is positive and smaller than its required divisor. The verifier
`scripts/verify_norm_one_flat_cut.py` now records all these exact cuts
and the six rational upper bounds on `z'(a)`.

For dimension-17 singular radical supports, the new bounds give
`P<=10`, `P(v)+P(w)<=11` for orthogonal nonsingular points, and at
most 16 points with `P>=6`. The joint Fourier moments then give exact
contradictions for **all** radical-origin values at plus masses
`k=11,12,13`, in 9, 10, and 11 branches respectively. These 30 further
dual certificates are independently replayed, with every ordered local
fibre checked, by `scripts/check_joint_heavy_certificate.py`; its
existing verification file now covers `k=10,11,12,13`. The remaining
plus masses are `k=14,...,28`. This supersedes the earlier surviving
`k=11` histogram projection. All three dimension-17 support types
still have open mass branches, so the catalog remains **294/115**.

Three additional difference-map discovery runs retained all **131072
individual labels**, with no imposed coefficient invariance, for plus
`k=11`, minus `k=10`, and nonsingular `k=16`. They ran for 120 seconds
each without an exact point and used peaks below 169 MB. Their float
iterates are never certificates or character candidates; the driver
checks any proposed point with integer Fourier arithmetic and would
still require independent replay and the integral constant correction.
The plus `k=11` attempt is superseded by the exact exclusion just proved.

**Polar-graph cuts and exact finite branch certificates.** With the
stronger flat bounds, the quotient points with `P>=5` contain no three
pairwise orthogonal points: their total mass would be at least 15 on a
flat whose mass is at most 12. Similarly `P>=4` contains no four
pairwise orthogonal points. In the graph with edges `B(x,y)=0`, these
are forbidden triangles and forbidden four-cliques respectively.
Exact graph identities give initial plus-type bounds 284 and 559.

For an independent clique of `h` pairwise nonorthogonal points,
let `T_h` bound a triangle-free subset of its common nonorthogonal
neighborhood. A regular selected vertex has at most
`D_h=15-2 floor(h/2)` selected orthogonal neighbors: those neighbors
are pairwise nonorthogonal in the perpendicular of
`<v,a_2+a_1,...,a_h+a_1>`, whose alternating rank is `D_h-1`.
Its selected nonorthogonal neighbors are bounded by `T_(h+1)`.
The only dependent extension is `v=sum a_i`, possible for `h=2 mod4`;
this vertex is universal in the orthogonality graph. A set containing
it has at most `18-h` elements. Hence

```
T_h <= min(C_h, spectral_bound_h,
           max(min(C_h,18-h) if h=2 mod4 else 0, 1+D_h+T_(h+1))).
```

An already dependent original clique has empty common neighborhood.
This gives `T_0=116`. The integer graph, Gauss, and Gram checks are in
`scripts/verify_polar_cap_cuts.py` and `results/exact/polar_cap_cuts.json`.
The earlier common-neighbor cuts already exclude **plus mass `k=14`**;
`scripts/check_common_cap_mass_certificates.py` independently checks
the associated rational dual inequalities. Thus the plus type requires
`15<=k<=28`, superseding the preceding range beginning at 14.

There are now stronger independently verified finite graph certificates:

| High-point clique size `h` | Earlier common triangle-free bound | New bound |
|---|---:|---:|
| 8 | 26 | 22 |
| 9 | 24 | 18 |
| 10 | 18 | 17 |

After fixing the first eight clique points, their nondegenerate span is
plus type, as is its eight-dimensional complement. Their sum has
quadratic value zero. Translation by that sum identifies the common
graph with the 120 nonsingular points of the complement. One or two
additional clique points give the 56- and 28-point graphs; the latter
has one universal vertex, handled separately.

The generator `scripts/certify_small_polar_graphs.py` fixes a regular
vertex by an actual full-group isometry and enumerates its possible
selected neighbor cliques. Their Gram matrices are fixed. Every linear
relation has equal coefficients on all clique vectors, so their sum
and the fixed-prefix span determine the entire relation space. Witt
extension then identifies configurations with the same relations.
This gives 14 stabilizer orbits representing **13,120** actual neighbor
cliques. It does not impose coefficient invariance on a solution.

Each orbit emits an explicit exhaustive branch tree with coloring bounds
for the remaining points. The separate program
`scripts/check_small_polar_graphs.py` reconstructs the quadratic form
by coordinate polarization, enumerates the cliques in a different order,
and checks all **1,279** branch nodes using direct triangle tests.
Every coloring is checked as a partition into incompatible sets.
The spectral degree inequalities are separately verified by exact
rational positive-semidefinite Schur elimination, not a numerical
eigenvalue calculation. Combining them with the finite degree cases
proves the three bounds above. The proof and replay are
`results/exact/small_polar_graph_certificates.json` and
`results/exact/small_polar_graph_verification.json`.

Branching also on the numbers of points with `P>=8,9,10` closes
**plus mass `k=15`** in 537 exhaustive leaves. A point of mass at least
`j` forces every other point of mass at least `12-j` into its common
nonorthogonal neighborhood. Each new branch therefore has both an exact
threshold count and a corresponding Gauss-count inequality. The separate
common-cap checker verifies the entire nested cover and every rational
dual column. Its current mass exclusions are `k=14,15`; the plus type
now requires `16<=k<=28`. The 409-class catalog remains **294/115**.

**A norm-two root-lattice cut.** There is a further exact strengthening
of the uniform-cone flat bounds to

```
flat dimension: 0  1   2   3   4   5   6
mass upper:    8  9  10  11  12  13  16.
```

The new ingredient is the following finite-group lemma. If an integer
positive-definite function `h` on an elementary abelian two-group has
`h(0)=2`, and a quadratic form `q` satisfies
`h(x)=-(-1)^q(x)|h(x)|` for every nonzero `x`, then
`sum_(x!=0)|h(x)|<=20`. The proof uses the standard ADE classification
of integral root lattices; it is not a float solver inference.

Restrict first to the span of the nonzero values of `h`. Its translation
Gram matrix realizes a connected orbit of norm-two vectors in an even
integral lattice. The generated root lattice is irreducible of type
`A,D,E`, and the translations induce commuting orthogonal involutions.
In type A or D their action can be taken monomial. For D4 this follows
because its monomial automorphism subgroup has odd index three.
For a root `e_i +/- e_j`, if the two coordinates lie in different
permutation orbits, its matrix coefficient is the sum of two integer
norm-one positive-definite functions. If they lie in the same orbit,
commutativity makes it twice one such function. Thus `h=g_1+g_2`,
where `g_i` is a character on a subgroup `H_i`, extended by zero.

Put `K=H_1 intersect H_2`. If the two characters agree on K, each
quadratic sign is negative at every nonzero point of its subgroup,
forcing `dim H_i<=2`. Otherwise their ratio is a nontrivial character
`psi` on K. Its kernel has dimension at most two, so `dim K<=3`.
On each `H_i`, every nonzero zero of the quadratic form obtained by
adding the character of `g_i` lies in the affine half `psi=-1` of K.
A four-variable quadratic form has at least four zeros; if it has at
most five, its zero set is a two-dimensional subspace. The three
nonzero points of that subspace cannot all have `psi=-1`. Restricting
to any four-dimensional subspace therefore proves `dim H_i<=3`.
Consequently the A/D contribution has off-origin absolute sum at most
`8+8-2=14`.

For the E types, extend the action to E8 (E7 embeds by its perpendicular
root, and `Aut(E6)=W(E6) x {+1,-1}` extends by the ambient minus identity).
The even signed-permutation subgroup of `W(E8)` has order `2^7*8!`
and odd index **135**. An action of a two-group on these 135 cosets has
a fixed coset, so conjugation makes the action monomial. An integral
E8 root is already covered by the preceding argument. For a half-integral
root, change even coordinate signs to make it `(1/2,...,1/2)`.
On each coordinate orbit, commuting monomial involutions become a
regular elementary-abelian permutation action times a character.
If that orbit has size n, its Fourier coefficients are
`Walsh(epsilon)^2/(4n)`, for a sign vector epsilon of length
`n in {1,2,4,8}`.

Exhausting those sign vectors gives two possibilities. Either all
coefficients are multiples of `1/4`, so h is the sum of eight
characters divided by four, or there is one eight-coordinate orbit
with coefficients `(9,1,1,1,1,1,1,1)/8`. In the latter case, integrality
makes the character-value code doubly even, hence self-orthogonal of
dimension at most four. If `h(x)=2` only at zero, its off-origin
absolute sum is at most 16. In the first case the character-value code
is an even binary code of length eight. When `h(x)=2` only at zero,
the group identifies with that code. The quadratic sign must be one
at codeword weight two and zero at weights six and eight. All **29,212**
even binary codes of length eight have been exhausted: every code with
off-origin absolute sum above **10** has an explicit inconsistent
quadratic linear system, certified by a binary row combination `0=1`.

It remains to handle the kernel `K_0={x:h(x)=2}` in the E case.
On this kernel q is one at every nonzero point, so `dim K_0<=2`.
If the dimension is two, a nonzero value outside K_0 would force
`q|K_0` to be linear; hence none exists and the absolute sum is six.
If the dimension is one, with generator b, all nonzero values outside
K_0 lie on `B(b,x)=1`. The descended function on `G/K_0` therefore
has Fourier coefficients between zero and four. Its Gram rank is at
most eight, so `|G/K_0|<=16`. There are at most eight potentially
nonzero outside cosets, at most one of value -2; all others have
absolute value at most one. The resulting bound is
`2+2*(8+1)=20`, as asserted.

Now suppose a contracted nonsingular flat of dimension `k<=5` had
mass 14 at a. Set `f=16e+p'` and `h=f-f(.+a)`, which is integer
positive definite with `h(0)=2`. Restrict h to a linear complement
of `<a>` in `a^perp`. Quadratic support gives exactly the lemma's
sign condition. Its off-origin absolute sum is the p'-mass in
`a^perp` away from a. Thus

```
mass_(a^perp) p' <=14+20=34,
z'(a) <=(34+16)*2^(k-7) <=25/2 <14.
```

This contradicts inherited `z'>=p'`. Masses 15 and 16 were excluded
previously, so the bounds through dimension five are all at most 13.
The existing exact two-Fourier-row recursion gives the displayed list.

`scripts/verify_norm_two_flat_cut.py` emits the finite certificates;
`scripts/check_norm_two_flat_cut.py` independently enumerates all
subspaces by successive coset extension, instead of reduced row-echelon
bases. It verifies all **2,760** high-mass code contradictions, all 1,024
four-variable quadratic tables, all 278 sign tables on coordinate
orbits, and the rational flat contradictions. The proof files are
`results/exact/norm_two_flat_certificate.json` and
`results/exact/norm_two_flat_verification.json`. The ADE classification
and the usual root-reflection stabilizer theorem are explicitly stated
dependencies of this mathematical reduction. With these bounds,
dimension-17 plus fibre sums satisfy `P<=9`; three mutually orthogonal
points of mass at least four would exceed the dimension-three flat
bound 11. Thus `#{P>=4}<=116`. Applying this stronger geometric row
closes **all** plus mass branches `k=16,17,18`, in 14, 15, and 96
leaves respectively. The common-cap checker independently replays
these 125 further dual certificates. The plus type now requires
`19<=k<=28`. The catalog remains **294 closed / 115 open** support
classes; no partial mass closure is counted as a class closure.

**The dimension-17 nonsingular-radical class is closed.** The current
full-group audit has **295 closed classes and 114 open classes**.
The support dimension remains at least 17 and its alternating rank at
least 16; only the two singular-radical types remain in dimension 17.
This closure covers all **2,230** exhaustive `(k,tau,ell)` branches,
with `10<=k<=32`, the Gauss-row bound on tau, and `0<=ell<=k-3`.
It uses the following additional exact reductions.

First, the radical Fourier origin can be chosen by a full-group isometry.
For a singular radical, the shear `(v,r)->(v,r+B(t,v))` multiplies
the difference fibre h by a character and translates its Fourier values,
so `Y(0)` may be chosen as `max Y`. For a nonsingular radical, choose
`Q(t)=0`, put `M_t(v)=v+B(v,t)t`, and use

```
(v,r) -> (M_t(v), r+B(v,t)),
P_new(v)=P(M_t(v)),
Z_new(v)=Z(M_t(v)),
W_new(v)=W(M_t(v)+t).
```

This preserves the support quadratic form. The affine map
`v->M_t(v)+t` preserves Q and maps zero to t. Thus one may choose
`ell=W(0)=max_(Q(v)=0) W(v)` and impose `W(v)<=ell` at every even
quotient point. Witt extension gives an ambient isometry, including
permutation of the constant-correction variables. This is legitimate
symmetry breaking, with no averaged coefficients. Exact small-space
checks are in `results/exact/radical_origin_normalization.json`.

Second, let `P_even=I0 P` and `delta=k-ell`. Its mass is `64 delta`
and its Fourier transform is exactly `64(Z-W)`. This is the multiset
selected by the radical codeword in the original 64-divisible support
code. Therefore it contains an all-one word and is 32-divisible.
An intersection of two original words cannot have mass 32: restriction
to such an intersection would be 16-divisible by triple polarization,
and its normalized Fourier values would lie in `{0,+1,-1}`. The
norm-one lemma would make those 32 columns uniform on an affine flat.
A totally singular direction contradicts the flat bound 16; the other
quadratic direction splits into two mass-16 flats of dimension at most
four, contradicting the previous strict bound 15. Hence the restriction
has neither weight 32 nor weight `64 delta-32`. The local necessary cut is

```
|Z-W| <= delta,                 |Z-W| != delta-1.
```

`results/exact/restriction_weight32_cut.json` records the exact
polarization and affine-flat cases. Together with the origin
normalization and the norm-two flat bounds, this leaves just twelve
moment branches in masses `k=16,...,20`.

The final missing equation comes from the quadratic Gauss transform of
the even restriction. For the split quotient, `F sigma F=256 sigma F sigma`
and `sigma P_even=P_even`. Consequently

```
sum sigma*(Z-W)^2 = 4 sum_even P*(Z-W).
```

After removing the origin, this is a linear histogram row with right
side `-delta^2+4 tau delta`. It involves the signed cross moment `ZW`,
which was absent from the earlier projection. Every remaining branch
now has a rational Farkas contradiction. The nonsingular high-mass
geometry used here has `#{P>=5}<=17` and `#{P>=4}<=134`; the latter
is an exact triangle-free bound in the 16-dimensional symplectic
orthogonality graph. Its recurrence and integer spectral identity are
checked by `scripts/verify_symplectic_triangle_caps.py`.

The independent checker `scripts/check_dimension17_moments.py` checks
the new Fourier identity by a separate dense integer transform on all
65,536 quotient labels, independently rebuilds each local-pattern
column, clears rational denominators, and verifies all negative
right-hand sides and nonnegative column coefficients. Its
`nonsingular_dimension17_mass_cover` in
`results/exact/dimension17_partial_moment_verification.json` selects a
complete set of certificates for every mass. The support catalog,
409-branch ILP, independent support audit, and full-round audit attach
this closure and pass with the updated **295/114** counts.

A new 60-second search on all 131,072 labels of a plus `k=19` support,
using `p<=8`, found no candidate and used less than 140 MB. Its timeout
does not exclude that remaining class. The unrestricted decision and
the original integral constant correction remain pending.

**Remaining projection checks.** The new identity has also been applied
to a nonsingular radical of dimension two. Its strengthened moment
projection still has 466 surviving origin/mass cases, so no extension of
the preceding class closure is claimed. Nondegenerate alternating ranks
18 and 20, and alternating rank 18 with singular radical dimension one,
also retain surviving necessary projections with the norm-two bounds.

Two previously surviving singular-radical cases have exact
nonnegative integer histograms after the new flat, origin, and
restriction cuts: plus `k=19,ell=1` and minus `k=10,ell=1`. These also
obey the independent self-adjointness identity
`sum(PY-hZ)=16(k-ell)`. The separate checker
`scripts/check_current_joint_histograms.py` reconstructs each ordered
local fibre and every integer row, then evaluates the entire binary
MacWilliams transform by an integer recurrence. All **2,417** plus
and **1,265** minus dual coefficients are nonnegative integers. The
record `results/exact/current_joint_histogram_verification.json`
explicitly identifies both as histograms without a label lift.
The later rooted-hyperplane certificates below exclude the plus `k=19`
histogram's entire mass branch, while all its previously tested moment
and MacWilliams rows remain valid necessary conditions.

The additional driver `scripts/search_support_constant_projection.py`
retains the original integral constant correction in necessary integer
orbit-sum projections for these support classes. A full-group isometry
moves a maximum-p label into an individually labelled hyperbolic block.
For block ranks one and two, both types have feasible projections with
144 and 576 ambient orbits, respectively. Their constant congruences
are reconstructed to nonnegative integer sector sums. Independent
tensor Fourier transforms and binomial polynomial expansion verify all
seven original modular equations in
`scripts/check_support_constant_projection.py`; the first fractional
individual coefficient is recorded for each point. None is an integral
character vector. Block-rank-three projections have 2,304 orbits and
184 support sums; their first 120-second runs reached time limits,
using less than 819 MB per process. Exact modular echelon reduction
shrinks the 2,303 correction congruences to 127 independent rows for
the subsequent searches, without changing their necessary scope. It
then finds a rank-three minus projection with maximum p equal to one;
the corresponding plus search still times out. The minus point still
has fractional individual coefficients and no label lift.

Two further coefficient-invariant construction attempts used 1,280
plus-type and 640 minus-type orbits, with `p<=8` and a maximal Fourier
origin. Neither gave a candidate; their solver outcomes are provenance
only. Separately, exact norm-three positive-definite sign examples in
dimension six have off-origin absolute mass **27**. Two integer Fourier
methods verify them in `results/exact/norm3_sign_example_verification.json`.
Thus the hypothetical uniform bound of 22 needed to repeat the last
flat argument through dimension five is false. These auxiliary
functions are not character vectors and do not decide rank 16.

Reproduce the new complete support-class closure and audit with:

```bash
source ~/miniforge3/etc/profile.d/conda.sh
conda activate instrMCPdev
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/check_norm_two_flat_cut.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/check_dimension17_moments.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/support_subspace_catalog.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/check_support_span_certificate.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/check_common_cap_mass_certificates.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/audit_full_group_round.py
```

**Rooted hyperplane moments exclude plus mass `k=19`.** Choose a
quotient point a where `P(a)=H` is maximal, and use a full orthogonal
isometry to fix it. This is a choice of root, without averaging any
coefficient. Put `h(a)=h_a`, `Z(a)=z_a`, `Y(a)=y_a`, and let
`chi_a(v)=(-1)^B(a,v)`. With Arf sign epsilon and quotient size 65536,
Fourier inversion and the quadratic Gauss identity give

```
sum chi_a P = 128 z_a-16,
sum chi_a h = 128 y_a-16,
sum_(Q=1) chi_a Z = 256 H-epsilon*128 z_a+epsilon*32,
sum_(Q=0) chi_a Z = 256 H+epsilon*128 z_a-epsilon*32.
```

The last two equations also hold with `(P,Z,H,z_a)` replaced by
`(h,Y,h_a,y_a)`. Split every ordered local fibre pattern by `B(a,v)`.
Remove the known origin and root contributions exactly. All remaining
fibres satisfy `P<=H`; those orthogonal to a satisfy `P+H<=10`.
Moreover, among these orthogonal points, the points with
`P>=floor((11-H)/2)+1` are pairwise nonorthogonal. Otherwise they and
a violate the dimension-three flat bound 11. Their Gram matrix is
`J+I` over F2 in an alternating space of rank 14, so there are at most
15 of them. These give finite linear constraints on the histogram
without losing any individual integral solution.

`scripts/search_anchored_fibre_moments.py` finds exact rational Farkas
certificates for every root at plus `k=19`, origins `ell=1,...,6`:
**13,685** dual leaves. The other eleven origins `ell=0,7,...,16`
have unrooted exact duals. `scripts/search_anchored_mass_cover.py`
records this exhaustive origin cover. The separate checker
`scripts/check_anchored_fibre_moments.py` reconstructs all ordered local
patterns without importing either search model, clears all rational
denominators, and checks each nonnegative column combination and its
strictly negative right-hand side. It also checks the new Fourier rows
by independent dense integer transforms on all 65,536 quotient labels,
for both Arf signs and signed difference fibres. The resulting
`results/exact/anchored_fibre_moment_verification.json` certifies the
whole mass exclusion. The plus dimension-17 range is now `20<=k<=28`.
No complete new support class is closed: the full cover remains
**295 excluded / 114 open**.

**A second-neighborhood geometric cut.** If a triangle-free graph has
n vertices and degrees d_i, and every nonadjacent pair has at most C
common nonneighbors, counting two-step paths gives

```
3 sum d_i^2 + (C-3n+3) sum d_i - n(n-1)(C-n+2) <= 0.
```

Indeed a nonadjacent pair i,j has at most `C-n+2+d_i+d_j` common
neighbors. Sum this over nonadjacent pairs and use triangle-freeness
to count all `sum binom(d_i,2)` two-step paths. Apply the inequality
inside the common nonorthogonal neighborhood of an independent
nonsingular h-clique. Away from its possible universal point, degrees
are at most `15-2 floor(h/2)`, and the next two common-neighborhood
bounds supply the lower degree and C. The universal point occurs only
for `h=2 mod 4` and has the previously proved separate bound `18-h`.
In minus type, the only completion of an independent fourteen-clique
is its sum, forming a dependent fifteen-clique with empty common
neighborhood. Thus the recursion has an exact finite endpoint there
as well.

`scripts/verify_triangle_free_second_moments.py` emits the integer
recursion certificate. `scripts/check_triangle_free_second_moments.py`
independently enumerates the 65,536-point quadratic models and checks
the two-step identity on every triangle-free graph through six vertices.
The resulting bounds on `#{P>=4}` (and `#{P>=5}`) are **109** in plus
type and **125** in minus type. Their one-root common-neighborhood
bounds are 96 and 111. Initial applications still leave rooted
projections at plus `k=20,ell=1` and minus `k=10,ell=1`; these are not
integral character vectors or exclusions of the remaining classes.

The rooted calculation now also excludes **plus mass `k=20`**. Choose
the root lexicographically by `(P,Z,abs(h))`; this only selects a point
in the same individual solution. Every other point with the same
maximal P must have a lexicographically smaller or equal `(Z,abs(h))`.
With the second-neighborhood caps, all **23,432** root branches at
`ell=1,...,8` have independently replayed rational Farkas certificates.
The other ten origins have exact unrooted duals. The same independent
verification record contains both complete mass covers, so the current
plus range is **`21<=k<=28`**. The support-class count remains 295/114.

**Translated-pair moments exclude minus mass `k=10`.** Pair each
quotient label v with `v+a`, using the same nonsingular root a. If
`B(a,v)=0`, the pair has opposite quadratic parities; if `B(a,v)=1`,
its parities agree. The model retains both ordered fibre values, Z and
Y at each endpoint, together with the root and origin contributions.
Write `chi=chi_a`, `sigma=(-1)^Q`, `H=P(a)`, `h_a=h(a)`, and
`z_a=Z(a), y_a=Y(a)`. Sixteen exact additional identities follow from
Fourier inversion, Parseval and the quadratic Gauss identity. For
example, with `m=sum P=128k-16`,

```
sum Z(v) Z(v+a) - 4 sum chi(v) P(v)^2 = 1024,
sum sigma(v) Z(v) Z(v+a) - 2 epsilon sum chi(v) P(v) Z(v)
    = epsilon*(12-m/4-64 z_a),
sum chi(v) Z(v)^2 - 4 sum P(v) P(v+a) = 128 H,
sum sigma(v) chi(v) Z(v)^2
    + 2 epsilon sum chi(v) P(v) Z(v+a) = epsilon*(96 z_a-16).
```

The corresponding h/Y and mixed P/h, Z/Y equations are retained as
well. These constraints concern actual translated pairs in every
solution; there is no invariance assumption. The independent checker
`scripts/check_paired_fibre_moments.py` derives the pair columns from
the independent ordered-pattern enumerator, checks the rational duals
on every pair, and verifies all sixteen identities by dense integer
transforms on both 65,536-point Arf models. Its record
`results/exact/paired_fibre_moment_verification.json` verifies all
**2,588** roots at minus `k=10`, origins `ell=1,...,7`; 32 of these
require the new pair equations. The remaining origin `ell=0` has an
unrooted dual. `results/exact/paired_fibre_mass_cover_minus_k10.json`
records the complete mass cover. The remaining minus range is now
**`11<=k<=15`**. This still closes no additional entire support class.
In addition, `scripts/verify_pair_identity_algebra.py` checks the
universal coefficient proof: character orthogonality and the quadratic
Gauss formula reduce the two weighted bilinear templates to all eight
possibilities for `B(a,x),B(a,y),B(x,y)`. Exact symbolic expansion then
checks all sixteen normalized identities, before removing the origin
and root. Thus their justification does not depend on random test vectors.

The dense dual solver initially hit an imported helper's 1 GB guard
on three larger pair models, at peaks at most 1,052,934,144 bytes.
These stops are recorded without exclusions. The replacement dual
column exchange solves selected constraint subsets, then checks every
original integer column against the proposed rational multipliers.
It only accepts a certificate after that full check. Subsequent
completed runs use substantially less memory; all processes remain
below 4 GB. Plus `k=21` and minus `k=11` origin sweeps are ongoing.

The continuation also groups roots with fixed `(P,h,Z)` while allowing
every possible integer Y, and first attempts a coarser cover at fixed P.
A common dual must give a strictly negative right-hand side for **each**
root in its group. If it does not, the driver splits the roots and
checks them individually. `scripts/check_grouped_fibre_moments.py`
independently reconstructs these covers; no averaging of an actual
character vector is used. `scripts/run_grouped_mass_sweep.py` reuses
completed certificates and records remaining resource stops or surviving
relaxations without exclusions.

For large translated-pair tables, `scripts/integer_columns.py` now
buffers exact integer rows in an immediately unlinked temporary file
created under K21. Discovery and independent verification scan bounded
chunks instead of retaining a large matrix in memory. Before using
64-bit integer multiplication, both check a rigorous absolute bound
below `2^62`; otherwise they use arbitrary-precision integers. The
buffer was checked by exact row roundtrips and by replaying an existing
128,277-column certificate through the independent reconstruction.
Affected processes use the explicit setting
`K21_PROCESS_RSS_LIMIT_BYTES=2500000000`; the guard refuses overrides
above 2.8 GB. This preserves the user's strict 4 GB per-process ceiling.

The independent grouped replay and the translated-pair mass-cover replay
now certify **plus masses `k=21,22,23` and minus mass `k=11`**. Every
origin `0<=ell<=k-3` is covered by an independently checked unrooted,
individual-root, or common-root dual. The full-group round audit passes
with these exclusions attached. The remaining dimension-17 singular-radical
ranges are therefore **plus `24<=k<=28` and minus `12<=k<=15`**,
where `m=128k-16`. This is still **295 excluded / 114 open support
classes**, with unrestricted positive integral feasibility unresolved.

A further necessary translated-pair cut is being tested. For the three
independent support characters consisting of the radical character, the
chosen quotient root, and another quotient point, write their seven
normalized Fourier values as
`X=(k,ell,z_a,y_a,Z(v),Y(v),Z(v+a),Y(v+a))`. Exact Walsh inversion gives
the eight nonnegative integer code-cell masses

```
cell_i = 16*(sum_j (-1)^(i.j) X_j - delta_(i,0)).
```

Every intersection of two nonzero codewords has mass
`32*(k-X_a-X_b+X_(a+b))`; the previously verified restriction-code
argument excludes mass 32. These tests can discard paired local patterns.
Allowing a different admissible `y_a` at each pair is a necessary relaxation,
so a common dual may still cover all root Y-values without averaging a
solution. `scripts/verify_translated_code_cells.py` checks the coefficient
identities on all eight Fourier basis vectors and compares the discovery
filter with independent code-cell enumeration in 8,400 cases. Its record
is `results/exact/translated_code_cell_verification.json`. No new mass or
support-class exclusion was claimed before its independent replay.

**All dimension-17 support classes are now excluded.** The selected
grouped replay checks **645,124 individual root choices** in **140**
complete mass/origin covers, with 738 groups using the translated-pair
identities. It independently reconstructs every allowed pair, including
the code-cell filter, and checks the rational Farkas multipliers after
clearing denominators. Its peak RSS is 827,047,936 bytes. The paired
replay additionally verifies the 2,588 individual roots at minus `k=10`
and every unrooted origin dual. Together with the previously checked
lower and upper masses, these cover all **23 possible masses**
`m=128k-16`, `10<=k<=32`, in each of the plus and minus singular-radical
types. The third, nonsingular-radical type was already excluded.

`scripts/check_dimension17_complete_cover.py` checks the exhaustive mass
ranges, the independent verification receipts, and their certificate hashes.
The resulting `results/exact/dimension17_complete_mass_verification.json`
is attached to both full-group branches. Regenerating the catalog and
running `check_support_span_certificate.py` and `audit_full_group_round.py`
passes at **297 exactly excluded / 112 open classes**, with
**support span dimension at least 18**. The original bounded ILP and its
constant correction remain in every branch. These exclusions contradict
necessary nonconstant conditions, so they do not require a separate choice
of constant correction. The unrestricted rank-16 decision remains open.

Reproduce this final assembly with the existing certificate files:

```bash
python scripts/check_grouped_fibre_moments.py --mass-covers-only
python scripts/check_paired_fibre_moments.py --mass-covers-only
python scripts/check_dimension17_complete_cover.py
python scripts/support_subspace_catalog.py
python scripts/check_support_span_certificate.py
python scripts/audit_full_group_round.py
```

Use `instrMCPdev` and the environment settings above. Discovery may use
numerical optimization, but every attached exclusion is independently
checked with exact integer arithmetic.

**Two-dimensional singular radicals.** The next necessary model groups
the four original fibre values into two sums `p_0+p_1` and `p_2+p_3`.
Their sum P and difference h obey the same Fourier moment identities
as above. Write `A=sum_i p_i^2`. The two omitted nontrivial radical
characters have squared norms at least 1792 each, so radical Parseval gives

```
sum (4A-P^2-h^2) >= 3584.
```

For a fixed half sum and `0<=p_i<=min(8,floor((44Z+32)/62))`, enumerate
the largest possible A. Replacing A by that maximum only relaxes this
lower-bound inequality. The fibre, two-fibre and three-fibre flat bounds
are now 10, 11 and 12. Thus `P>=6` points form a nonorthogonal clique,
and `P>=5` points form the previously bounded triangle-free polar graph.
The nonnegative residual `D=I_(Q=1)*(4Z-P)` gives further local cuts from
`|FD|<=sum D`, where

```
sum D = (4 epsilon-1)m +4*(32768-128 epsilon)/8,
FD = 1024P-128(4 epsilon+1)Z+16+128 epsilon  on Q=1,
FD = 128(4 epsilon-1)Z+16-128 epsilon       on Q=0, v!=0.
```

`scripts/check_radical_joint_moments.py` independently enumerates ordered
two-entry half-fibres, reconstructs all moment and translated-pair columns,
and replays the rational duals. It verifies the residual transform on both
65,536-point quotient models and the four-fibre Parseval identity. The first
complete new exclusion is **plus dimension-18 mass `k=10`**: all seven
nonzero-origin branches and the unrooted zero-origin branch are covered.
The larger-radical support class remains open; the first minus projection
also survives these constraints. These are necessary projections, with no
positive integral character vector or constant-correction lift obtained.

The independent two-dimensional-radical replay also certifies the unrooted
upper mass exclusions **plus `k=29,...,32` and minus `k=18,...,32`**.
The completed translated-pair cover now independently excludes **plus
`k=24`** as well; every origin in its frozen mass cover has been checked.
The subsequent exact quadratic scan in `scripts/check_radical_fast_roots.py`
also verifies all frozen plus covers at **`k=25,...,28`**, comparing its
correlation columns with the independent materialized checker and bounding
every integer matrix-product intermediate. Its receipt is
`results/exact/radical_fast_root_verification.json`. The complete mass
exclusions for this type are now **plus `k=10,24,...,32`** and **minus
`k=18,...,32`**. The remaining ranges are plus `11,...,23` and minus
`10,...,17`.
Selecting the largest normalized Fourier value across all nontrivial
radical slices gives another necessary bound: if this maximum is ell,
each omitted slice has `sum Y=8192`, `Y^2<=ell*Y`, and hence
`sum h^2<=2048ell-256`. The two omitted slices therefore contribute
at most `4096ell-512`. The checker enumerates all four individual fibre
values when both variance bounds are used; it does not substitute a
square maximum into an upper-bound constraint. These stronger projections
still have surviving cases. `search_four_radical_slices.py` additionally
retains all four fibre transforms and their quadratic cross moments in
small-global-maximum construction relaxations; no surviving projection
is an individual-label solution.

**Nondegenerate dimension-18 supports.** A separate rooted necessary
model on the 262,144 quotient labels now excludes **plus masses
`k=56,...,64` and minus masses `k=38,...,64`**. The remaining ranges
are plus `10<=k<=55` and minus `10<=k<=37`. It uses maximum-p roots,
the flat bounds 8, 9, 10, and translated-pair moments with the correct
512-point Fourier normalization. For example,

```
sum Z(v)Z(v+a) -16 sum chi_a(v)p(v)^2 =4096,
sum sigma(v)Z(v)Z(v+a) -4 epsilon sum chi_a(v)p(v)Z(v)
    =epsilon*(24-m/2-128Z(a)).
```

The elementary graph cuts here use clique bound 19 in alternating rank
18 and bound 17 inside a root's perpendicular subspace. For the points
with `p>=4`, the orthogonality graph is triangle-free; its maximum degree
and independence number are at most 19, giving the initial safe bound 380
by greedy coloring. `scripts/verify_symplectic18_cap.py` then extends
the exact two-vertex recurrence from `T(16)=134` to
`T(18)<=36+max(134,18)=170`, checking the translated common-neighborhood
bilinear form separately. The stronger 170-bound searches and their
independent replay pass, but do not improve the mass ranges above.

`scripts/check_nondegenerate18_moments.py` independently reconstructs
every root and pair pattern, checks all integer-scaled duals, verifies
the five normalized translated identities symbolically, and checks the
rooted Fourier equations on both complete 262,144-point quadratic models.
Its record is `results/exact/nondegenerate18_moment_verification.json`
and the combined replay has peak RSS below 185 MB. These mass exclusions close no
additional full support class: the catalog remains **297 / 112**.

Selecting a quotient point with lexicographically largest `(Z,p)` gives
a stronger complete root cover. Its quadratic type can be either zero
or one, and its p-value can be zero. Every other nonzero point has
`Z<=Z(a)`, with `p<=p(a)` when equality holds. For the three fields
`p,Z,sigma Z`, the exact Fourier laws are

```
Fp =128Z-16,
FZ =2048p+32768e0,
F(sigma Z)=epsilon*sigma*(128-512Z).
```

All six translated quadratic correlations of these fields are retained,
together with the two-character code-cell cuts. Independent reconstruction
and exact rational dual replay now exclude **plus `k=42,...,55` and
minus `k=34,...,37`**, extending the previous exclusions to **plus
`k>=42` and minus `k>=34`**. The remaining nondegenerate dimension-18
mass ranges are plus `10,...,41` and minus `10,...,33`.
`scripts/check_nondegenerate18_maxz.py` verifies the six correlation
identities on both full 262,144-point models and every dual column;
its receipt is `results/exact/nondegenerate18_maxz_verification.json`.
The lower-mass projections that survive remain explicitly undecided.

**Dimension-18 nonsingular radical.** Independent replay now excludes every
origin branch at masses **`k=28,...,32`**. Lower masses remain open. The
model uses the self-adjoint identity
`sum P(W+sigma Z)=16(k-ell)`, removes the origin contribution
`tau*(k+ell)`, and retains the three two-character code cells
`k-ell-Z+W`, `k-ell+Z-W`, and `k+ell-Z-W`. These are nonnegative and
cannot equal one. The origin flat cuts give `P<=10-tau`; choosing a
largest nonzero-quotient P adds eight exact character equations and the
orthogonal-neighbor clique bound 15. No coefficients are averaged.

`scripts/check_parabolic18_moments.py` independently enumerates ordered
two-entry fibres, reconstructs every rooted column and verifies the
rational duals with integer arithmetic. Its receipt is
`results/exact/parabolic18_moment_verification.json`, with peak RSS
544,899,072 bytes. An earlier accumulated discovery run stopped at
2,570,616,832 bytes under its 2.5 GB guard; fresh processes for each
remaining mass completed the sweep. That stop is recorded in
`results/exact/parabolic18_memory_stop.json` and is not an exclusion.

The nondegenerate dimension-18 integer pair-histogram experiment found
six nonnegative integral projections in eight tests. Each saved histogram
satisfies its integer equations exactly; the other two tests timed out.
These histograms have no individual-label lift and are not character
vectors. They are recorded in
`results/exact/nondegenerate18_integer_pair_histograms.json`.

The parabolic continuation additionally retains all 21 translated
quadratic identities among `P,sigma P,Z,sigma Z,W,sigma W`. Their Fourier
images are respectively
`128Z-16`, `16-128W`, `512P+8192e0`,
`sigma*(64-256W)`, `-512sigma P+8192e0`, and
`sigma*(64-256Z)`. Independent algebra and dense integer transforms
check 168 correlations on all 65,536 quotient points in
`results/exact/parabolic18_pair_identity_verification.json`.
The two implementations of the eight-cell filter also agree with 9,000
direct enumerations, including root W-values larger than ell, in
`results/exact/parabolic18_code_cell_verification.json`.
Exact root covers are independently replayed by
`scripts/check_parabolic18_root_covers.py`; partial root or mass covers
do not exclude an entire support class.

The complete root covers at parabolic masses **`k=26,27`** have now
passed independent replay. `scripts/check_parabolic18_complete_masses.py`
checks their exhaustive origin ranges against both independent receipts,
extending this type's complete exclusion to **`k=26,...,32`**. Its exact
assembly is `results/exact/parabolic18_complete_mass_verification.json`.
The subsequent exact quadratic scans also certify **`k=10,11,24,25`**.
Thus the currently excluded parabolic masses are **`k=10,11` and
`k=21,...,32`**; masses `k=12,...,20` and the full support class remain
open. `scripts/check_parabolic18_fast_roots.py` screens every compatible
ordered pair with integer matrix products and checks the independent
code-cell condition on every negative dual coefficient. It bounds every
integer intermediate before using fixed-width arithmetic and falls back
to the materialized checker when necessary. Its replay is recorded in
`results/exact/parabolic18_fast_root_verification.json`.

The next independent replay closes every origin at **`k=21`** and the
mass-refinement checker retains precisely `k=12,...,20` for this type.
The full-group class count is unchanged at 297 excluded and 112 open.

The first surviving parabolic `k=12,tau=0,ell=7` projection has root
`(Q,P,Z,W)=(1,4,3,1)`. A stronger model retains the two ordered fibres
through their difference h and both remaining Fourier slices
`Y=(Fh+16)/128`, `V=(16-F(sigma h))/128`. Singular-radical shears
translate Y and V together, and adding the nonsingular radical coordinate
interchanges them, while preserving P,Z,W. Thus Y(0) may attain the largest
value of Y and V. The twelve fields formed by these six functions and their
sigma multiples give 78 Parseval and 78 translated correlation equations.
The sixteen code cells and all two-word intersection cuts are retained.

`scripts/verify_parabolic18_four_slice_identities.py` independently checks
all twelve transforms, 312 exact correlations, 32 radical normalizations,
and 1,680 intersection coefficients. The implicit pair-discovery oracle
is calibrated against 265,593 independently materialized columns in
`results/exact/fourier_pair_oracle_calibration.json`. Two frozen leaves at
`Y(0)=1,V(0)=0` have independently verified exact Farkas certificates,
checking over nine million ordered pairs each, in
`results/exact/parabolic18_four_slice_leaf_verification.json`. This is a
partial root cover, not a complete mass or support-class exclusion.

The next four-slice leaf, with root `(h,Y,V)=(0,1,0)`, survives this
necessary system. Its saved admissible-column subset has a checked signed
solution modulo 65536; a 60-second integer search found no histogram and
gives no exclusion. A further valid local cut is
`tau+P(a)+P(v)+P(v+a)<=11` when `B(a,v)=0`: the eight original labels
form a nonsingular affine three-flat. This geometry is checked on 1,890
orthogonal pairs in `results/exact/parabolic18_pair_flat_verification.json`.
The same surviving leaf persists after this cut. All these projection
outcomes remain without an individual-label lift or constant correction.

**Stronger neighbor counts.** The preceding four-slice leaf is now
excluded by a further independently checked geometric cut. Let `C_h(d)`
bound a triangle-free subset of the common nonorthogonal neighborhood
of an independent, pairwise nonorthogonal h-tuple in an alternating
space of dimension d. For a regular chosen point, its selected
orthogonal neighbors lie in an alternating space of rank
`d-2-2 floor(h/2)`, giving degree at most `d-1-2 floor(h/2)`.
The only dependent extension is the sum of the prefix, for even h;
it is a universal orthogonal neighbor and bounds that case by `d+2-h`.
For positive even h, translation by the prefix sum identifies the
common graph with the full alternating space of dimension `d-h`,
including its universal zero point.

The exact degree-moment inequality

```
3 sum d_i^2 +(C-3n+3) sum d_i -n(n-1)(C-n+2) <= 0
```

uses the common-nonneighbor bound `C=C_(h+2)(d)`. It follows by summing
the common-neighbor counts over nonedges of a triangle-free graph.
Combining this inequality with the exact even-prefix reduction and the
previous rational spectral bound gives triangle-free bounds **96, 126,
160** in alternating dimensions 14, 16, 18. The same bounds hold when
a radical line is added: doubled projections are isolated vertices in
the projected orthogonality graph and form a nonorthogonal clique.
For h such projections the bound is `2h+C_h(d)`; all cases, including
dependent cliques and the radical point, are enumerated.

`scripts/check_symplectic_neighbor_caps.py` independently replays every
integer degree interval, checks 672 explicit prefix geometries and
7,945 triangle-free graphs, and records the result in
`results/exact/symplectic_neighbor_cap_verification.json`.
For a parabolic root of mass H, three mutually orthogonal neighboring
fibres of mass at least T would lie with the root in a nonsingular
affine four-flat. Thus `H+3T>12` bounds their number by **96**.
Including the origin gives the additional sufficient condition
`tau+H+3T>13`. At the first surviving root H=4, this applies at T=3.

The new neighbor count and the global bound 126 exclude the previously
surviving leaf `(h(0),Y(0),V(0);h(a),Y(a),V(a))=(0,1,0;0,1,0)`.
The separate ordered-fibre checker screens all **9,028,033** compatible
ordered pairs with bounded integer arithmetic and obtains the strict
dual value `-25736093929/268435456`. It also checks 4,725 four-fibre
flat configurations. The receipt is
`results/exact/parabolic18_neighbor_leaf_verification.json`.
This remains a partial root cover, and closes no full support class.
The next leaf `(0,1,0;0,1,1)` passes the same independent replay,
with strict dual value `-17019014517/134217728`.

Choosing instead a maximum-p root in the nondegenerate plus support
closes **both masses `k=10,11`** with these neighbor counts. Four
pairwise orthogonal nonsingular points lie in an affine three-flat;
therefore a root of mass H permits at most 126 orthogonal points of
mass at least T whenever `H+3T>11`. The independent checker
`scripts/check_nondegenerate18_neighbor_caps.py` reconstructs all
20 and 26 exhaustive root branches, respectively, and verifies 2,917
exact dual columns. The receipt is
`results/exact/nondegenerate18_neighbor_verification.json`.
The nondegenerate plus range is now **`12<=k<=41`**; the minus range
remains `10<=k<=33`. These remain mass exclusions within open classes.

**Exact small symplectic graphs sharpen the neighbor bounds further.**
The orthogonality graphs on all 63 and 255 nonzero vectors in dimensions
six and eight have exact maximum triangle-free set sizes **17 and 25**.
The search fixes a vertex using symplectic transitivity. Its selected
neighbors are pairwise nonorthogonal, hence number at most `d-1`.
Any linear relation among the fixed root and those neighbors has equal
coefficients on all neighbors. Thus their total is either zero, the root,
or independent of the root; even neighbor counts have no relation.
At the largest odd count the independent case cannot embed, by its
alternating rank. These possibilities give six stabilizer orbits at the
three largest degrees. Witt extension justifies the orbit reduction;
no coefficient invariance is imposed.

For each orbit, explicit coloring and exhaustive branch certificates
bound the remaining selected points. Independent set-based replay checks
**67,256 branch nodes**, all matching witnesses, and all 1,312 neighbor
cliques in the six-dimensional calibration. The spectral step is checked
as the integer matrix identity `S^2=N(high-low)S`, so
`S=S^T S/[N(high-low)]` is a rational sum-of-squares certificate.
The receipt is `results/exact/small_symplectic_graph_verification.json`.

Propagating these finite bounds through the independently replayed
degree-moment recurrence gives the stronger full symplectic bounds
`17,25,42,63,88,117,150` in dimensions `6,8,10,12,14,16,18`.
In dimensions 14, 16, 18 the radical-line bounds are also **88,117,150**.
These arithmetic certificates are checked separately in
`results/exact/refined_symplectic_cap_verification.json`. Initial
nondegenerate searches with these stronger counts still leave the
currently reported mass ranges open.

The maximum-degree continuation improves the dimension-ten bound to
**40**. Choose a vertex of maximum induced degree D. Its orthogonal
neighbors form a nonorthogonal clique; pairing a linear relation with
its members shows that all their coefficients agree. The only stabilizer
cases have neighbor sum zero, sum equal to the root, or independent sum.
The alternating Gram rank rules out the independent odd case at D=9.
Witt extension justifies these orbit representatives without imposing
invariance on a selected set. The branch certificate retains the maximum
degree restriction at every selected point as well as every triangle
constraint, and uses exact coloring bounds on the remaining candidates.

For a hypothetical 41-point set in dimension ten, the common-nonneighbor
cap is 25: for a nonorthogonal pair u,v, translation by u+v identifies
that graph with the full dimension-eight alternating space, with a
universal zero vertex. The degree-moment inequality forces D>=8 because
its residual is positive at every degree from zero through seven.
Thus only two D=9 cases and one D=8 case are needed. Independent
set-based replay verifies all **137,644 branch nodes**, **522,753
coordinate adjacency pairs**, and the rational spectral Gram identity.
The smaller dimension-eight calibration independently replays 6,392
nodes and recovers the known bound 25. The receipt is
`symplectic_degree_d10_upper40_degree_moment_verification.json`; its
checked tree inputs are frozen by content hash.

The separately implemented recurrence now gives **61,86,115,148** in
dimensions 12,14,16,18, also for the respective radical-line bounds.
These proofs are in `degree_refined_symplectic_cap_d10_40_verification.json`;
the historical bound receipts remain unchanged. The first two aggregate
tests used the intermediate dimension-ten bound 41 and remained undecided.
No additional root or support class is inferred from those tests; stronger
aggregate discovery uses its own `parabolic18_degree_feedback_*` files.

The next saved proof improves the dimension-ten bound to **39**. Its
independent receipt replays **195,624 nodes** in the same three
maximum-degree cases and all 522,753 adjacency pairs. The separate
recurrence gives **60,85,114,147** in dimensions 12,14,16,18, including
the radical-line versions. The immutable premises are recorded in
`symplectic_degree_d10_upper39_degree_moment_verification.json` and
`degree_refined_symplectic_cap_d10_39_verification.json`. The first
aggregate projections using these counts remain undecided.

The bound-38 continuation retained three completed trees with **283,876
nodes** before the discovery process reached its 1.5 GB guard. That
partial result alone supplied no bound of 38.
`certify_symplectic_degree_stream.py` now writes each tree as a compressed
preorder stream of color partitions. The independent
`check_symplectic_degree_stream.py` reconstructs every candidate set,
checks each coloring, recomputes every degree and triangle restriction,
and requires exact end-of-file after the exhaustive traversal. This
avoids retaining an entire branch tree in memory. The original three
trees were converted without repeating their search; conversion alone
does not verify them. A complete dimension-six calibration independently
replays 20 nodes and proves the known bound 17, with peak RSS below
22 MB. Incomplete streams and memory stops never supply exclusions.

All six required cases have now passed independent replay, proving
**T(10)<=38** over **657,820 branch nodes** and all **522,753 adjacency
pairs**, with peak RSS **76,447,744 bytes**. A useful additional cutoff
is exact: if a 39-point triangle-free set has maximum degree D, a
nonneighbor x of a chosen degree-D root has t common neighbors with
that root, and
`39-2-D-degree(x)+t<=25`. Thus `t<=2D-12`; when D=7 only candidates
meeting at most two fixed root neighbors survive. The checked
dimension-eight common-nonneighbor bound supplies the premise. This
reduces the degree-seven zero-sum case to one coloring node; the
root-sum case uses 66,651 nodes. The earlier independent-sum tree is
retained and independently replayed in full.

The complete proof is in
`symplectic_degree_stream_d10_upper38_verification.json`. Separate
integer recurrence generation and independent replay now give
**59,84,113,146** in dimensions **12,14,16,18**, including their
radical-line versions, in
`stream_symplectic_cap_d10_38_verification.json`. Historical proof inputs
remain unchanged. These are auxiliary graph bounds; applying them to a
necessary projection is not by itself an exclusion of a support class.

`search_parabolic18_stream_degree_slices.py` applies these bounds to the
fine fibre model, including its individual heavy-component count. Its
separately named independent checker reconstructs all **12,665 columns**
of the first calibration, matches the complete column-multiset hash and
the exact right-hand side, and records the projection as undecided.
The graph-count bounds in this model are now **113,84,84**, replacing
117,88,88. These files do not alter historical certificate domains or
their hashes. The first calibration is at mass index 14, radical origin
9, root `(1,3,4,2)`, slice origin `(0,2,2)`, and root slice `(-3,0,0)`;
it makes no new exclusion claim.

The subsequent paired run at root slice **`(3,2,2)`** has an independently
checked Farkas certificate. The checker reconstructs **13,191 columns**,
matches their multiset hash, screens **32,620,585 ordered pairs**, and
obtains the exact negative right-hand side
`-32209904297/268435456`. Its maximum fixed-width integer intermediate
is rigorously bounded by 19,336,015,610,994. This closes the last slice
at origin `(0,2,2)` for root `(1,3,4,2)`, not that whole root.
`check_parabolic18_stream_degree_root_cover.py` independently re-enumerates
the normalized domain and merges this leaf with frozen historical proof
inputs. Its separate cover records **2,770/3,092 cases** and **41/47
origins**. A probe omitting the pair restrictions failed, so the stronger
certificate domain is retained and no broader exclusion is inferred.

The next complete streamed graph proof also establishes **T(10)<=37**:
seven cases, **611,814 nodes**, and all 522,753 adjacency pairs, with
peak RSS 97,452,032 bytes. Its independent recurrence gives
**58,83,112,145** in dimensions 12,14,16,18. The corresponding receipts
are `symplectic_degree_stream_d10_upper37_verification.json` and
`stream_symplectic_cap_d10_37_verification.json`.

The formerly incomplete bound-36 root case has now been completed and
independently replayed. All seven cases give **T(10)<=36** over
**3,238,743 nodes**, with peak RSS **103,989,248 bytes**. The separate
recurrence checks **57,82,111,144** in dimensions **12,14,16,18**;
the dimension-ten radical-line bound remains 37. These results are in
`symplectic_degree_stream_d10_upper36_verification.json` and
`stream_symplectic_cap_d10_36_verification.json`. No character-class
exclusion follows from the graph bound alone.

The refined four-slice search also shares one exact dual across all
compatible root values `(h,Y,V)` at a fixed origin. Independent replay
certifies the complete origin slices `(0,2,1)` and `(0,3,0)` for the
selected parabolic root `(Q,P,Z,W)=(1,4,3,1)` at `k=12,tau=0,ell=7`.
Splitting the root choices before attempting translated pairs gives
unpaired rational duals at every origin with `Y(0)>=2`. Together with
the separately checked `Y(0)=1` leaves, independent replay and
`scripts/check_parabolic18_selected_root_cover.py` now cover **all 579**
admissible root-extra choices over **all 37** origins. This exactly
excludes the selected root. The complete assembly is in
`results/exact/parabolic18_selected_root_cover_k12_tau0_ell7_root1_4_3_1.json`.
Content-addressed copies of its independent receipts preserve the proof
when later searches add certificates. The other roots for this
mass/origin have subsequently passed independent replay as well: all
**695** roots at `ell=7` and all roots at `ell=8` are excluded by the
refined neighbor cover in `scripts/check_parabolic18_neighbor_roots.py`.
The complete origin assembly therefore exactly excludes **parabolic
mass `k=12`**, leaving **`k=13,...,20`**. The refreshed mass refinement
and full audit pass. The full-group count remains **297 excluded / 112
open** because the other masses of this support class remain open.

The same refined root cover subsequently closes all remaining origins at
**`k=13`**, with independent exact replay and complete mass assembly.
The currently open parabolic range is therefore **`k=14,...,20`**.
The first surviving `k=14,tau=0,ell=7` root was `(Q,P,Z,W)=(0,3,4,6)`.
The mass-64 incidence cut below now excludes this entire root. The next
surviving root is `(0,3,4,7)`.

Independent four-slice replay has closed **40 of 58 origins**, comprising
**4,752 of 6,228 root-extra choices**, for that selected mass-14 root.
Its first origin `(0,1,0)` now has all sixteen dual leaves independently
checked, screening 195,512,400 ordered pairs. The separate assembly is
`results/exact/parabolic18_selected_root_cover_k14_tau0_ell7_root0_3_4_6.json`;
it explicitly records `root_exactly_excluded=false` because that particular
four-slice cover remains incomplete. The later, smaller-model proof below
supersedes the need to complete those remaining slices. Neither proof
closes a mass or full support class.

The sixteen-cell discovery filter now precomputes its integer tests on
distinct spectra, with a permanent-table limit of 150 MB. Exhaustive
comparison with independent direct character sums passes all **215,048**
ordered spectral pairs in two cases. Its receipt is
`results/exact/sixteen_cell_filter_verification.json`. An optional bounded
dual proposer rounds numerical suggestions to dyadic rational numbers,
repairs count rows, and checks every selected coefficient and constant
with integers. Every vectorized multiplication has a checked absolute
bound; larger arithmetic falls back to Python integers. The new proposer
and the implicit-pair oracle pass the independent **265,593-column**
calibration at a peak below 311 MB. Neither accelerator supplies an
unrestricted solver status or replaces independent final-certificate
replay. Four-slice search checkpoints preserve exact selected columns
and completed leaves across continuation runs.

**A mass-64 intersection has multiplicity one.** There is a new necessary
cut for every uniform-cone support code: if two codewords intersect in
mass 64, every label in their intersection has original multiplicity one.
This does **not** exclude all mass-64 intersections. The proof uses the
same ADE and monomial two-group reduction as the norm-two flat lemma.

Let `r` be the restricted multiset. Triple polarization of the original
64-divisible code makes this restriction 16-divisible. Thus
`h=Fr/32` is an integer positive-definite function with `h(0)=2`.
Restrict to the subgroup generated by its nonzero values. Its connected
translation Gram lattice is an irreducible ADE root lattice. The earlier
monomial reduction gives three possible spectral descriptions, extended
uniformly along an annihilator subspace in the full label group.

In types A/D (including integral E8 roots), `r` is the sum of two
nonnegative uniform affine-flat distributions of mass 32. If their
supports coincide, mass 64 exceeds the universal constant-Q flat bound
32. Otherwise the larger flat has a point outside the smaller, so its
coefficient `32/2^d` is integral and both dimensions are at most five.
A constant-Q affine flat has alternating-isotropic direction. When its
direction is totally singular, mass 32 exceeds the bound 16. Otherwise
it splits into two mass-16 flats with totally singular directions and
dimension at most four, exceeding the bound 12. This excludes A/D.

For half-integral E8 roots, the finite sign spectra are either eight
characters divided by four, or `(9,1,1,1,1,1,1,1)/8`. The latter puts
mass at least 36 on one constant-Q affine flat, exceeding 32. In the
former case, write the distinct spectral cosets as `a_i+T`, with
repetitions `r_i` summing to eight. Each coset has mass `8r_i`, and
integrality requires `2^dim(T)` to divide `8r_i`.

If `Q|T=0`, the flat bounds force all repetitions to be one and
`dim(T)<=3`. An orthogonal pair of representatives would give mass 16
on a flat of dimension at most four, so all eight representatives are
pairwise nonorthogonal. Sixteen-divisibility, tested on characters
trivial on T, gives `sum a_i in T`. Pairing this sum with any `a_i`
gives `7=1 mod2`, contradicting `a_i perpendicular T`.

If `Q|T` is nonzero, put `T0=ker(Q|T)`. Each coset splits into two
mass-`4r_i` flats with direction T0. The flat and integrality bounds
allow only `r_i=1,dim(T)<=3` or `r_i=2,dim(T)<=4`. A repeated coset
has another occupied coset. Choose one half from each to make their
representatives orthogonal. If the other repetition is one, their
mass 12 lies on a flat of dimension at most three; if it is two, mass
16 lies on a flat of dimension at most four. Both are impossible.
Hence all eight repetitions are one.

Choose `u in T` with `Q(u)=1`; every representative has `B(a_i,u)=1`.
Switch representatives by u until `a_0` is orthogonal to the other
seven. If no orthogonal triple exists, those seven are pairwise
nonorthogonal. But `sum a_i in T` and its pairing with `a_0` is zero,
so its quadratic value is zero, whereas polarization gives
`binom(7,2)=1 mod2`. There is therefore an orthogonal triple of half
cosets. Their mass 12 lies in a flat of dimension at most `dim(T)+1`,
which rules out `dim(T)<=2`. Thus `dim(T)=3`, and every original point
has multiplicity `8/8=1`, as claimed.

`scripts/verify_restriction_weight64_cut.py` and its separate checker
replay all 278 sign spectra and enumerate the integral repetition
partitions and flat contradictions independently. The receipt is
`results/exact/restriction_weight64_verification.json`. With normalized
Fourier values Z, the usable anchored cut is: if
`k-Z(a)-Z(b)+Z(a+b)=2` and both characters are one on x, then `p(x)<=1`.
This is an additional exact necessary inequality, not a mass or support
class closure.

The new rule has been applied to both individually retained fibres and
their necessary aggregate models. Separate replay checks three four-slice
leaves using 33,051,708 ordered pairs, with direct inverse Fourier cell
calculations for the heavy-point incidences. The accelerated incidence
table separately passes all 158,404 distinct ordered spectral pairs,
including 16,632,420 direct intersection sums. In the smaller aggregate
model, a mass-64 intersection contains at most two points of a parabolic
quotient fibre, so any included fibre with `P>=3` is forbidden. This closes
the entire formerly surviving root `(0,3,4,6)` at `k=14,tau=0,ell=7`.
The independent neighbor-root receipt verifies 157 roots in that origin,
including this one; `(0,3,4,7)` still survives. The receipt is
`results/exact/parabolic18_neighbor_root_verification.json`, and the new
source cover is
`results/exact/parabolic18_intersection64_root_cover_k14_tau0_ell7_refined_splitfirst.json`.
The full-group counts and certified mass ranges are unchanged.

The same cut also closes the complete origin `k=16,tau=0,ell=9`:
all **1,577** maximum-P roots pass independent replay in 406 dual leaves,
screening **199,689,769** ordered pairs. Other origins at mass 16 survive,
so this is an origin exclusion only. Initial nondegenerate and
singular-radical applications retain their previously reported mass
ranges; numerical survivors are not character candidates.

For the next mass-14 root `(0,3,4,7)`, the combined ordered-fibre
assembly currently checks **3,931 of 5,268 cases**, with 41 of 58 origins
closed. Its first origin `(0,1,0)` is completely replayed. The receipt
`results/exact/parabolic18_selected_root_cover_k14_tau0_ell7_root0_3_4_7_combined.json`
retains the missing cases explicitly. A further necessary neighbor row
uses the largest individual coefficient at the root, `R=(H+abs(h))/2`:
quotient neighbors whose largest individual coefficient is at least T
form a triangle-free set whenever `R+3T>11`. Indeed their selected
individual lifts and the root would otherwise be four mutually
orthogonal nonsingular points, of mass exceeding 11 on an affine
three-flat. The checked radical-line bound 88 therefore applies. Its
discovery option retains independent ordered-fibre replay and makes no
claim from an unfinished search.

**A further canonical origin and a slice involution.** Write the support
quadratic form as `Q(v,r,s)=Q(v)+r`. The invertible linear isometry
`(v,r,s) -> (v,r,s+B(t,v)+alpha*r)` fixes every quotient label and hence
P,Z,W and the selected root. It sends `(Y(v),V(v))` to the translated
pair at `v+t`, optionally interchanged. We may therefore choose
`(Y(0),V(0))=(L,M)` lexicographically largest among all ordered pairs and
their swaps. In this further normalization,

```
max(Y(v),V(v)) <= L,
max(Y(v),V(v)) = L  implies  min(Y(v),V(v)) <= M.
```

This is a choice of origin under the full group, not an inequality for
every previously loosely normalized origin. The canonical root assembly
must cover all such canonical origins. At the selected mass-14 root it
has **4,868 cases**, rather than 5,268; its separate receipt is
`parabolic18_selected_root_cover_k14_tau0_ell7_root0_3_4_7_canonical_combined.json`.
The first new canonical leaf `(d,L,M;h,Y,V)=(0,2,0;-3,2,0)` has an
independently checked unpaired rational Farkas certificate. The entire
canonical origin `(0,2,0)` subsequently passes independent replay of
all **24 cases**. The canonical assembly now covers **4,451 of 4,868
cases** and **51 of 58 origins**, retaining every missing case explicitly.
Origin `(0,2,2)` is also fully excluded: eighteen independently replayed
representatives and the slice involution cover all **36 cases**. The
32 cases at origin `(0,2,1)` are independently excluded as well. The
refreshed full-group audit passes with 297 excluded / 112 open support classes
and the 4,451-case canonical assembly. The updated checker has completed
its full replay; additional live discoveries are undergoing incremental replay.

When `L=M`, the special shear `t=0,alpha=1` keeps the old normalization
and sends the origin `(d,L,L)` to `(-d,L,L)` and the root extra
`(h,Y,V)` to `((2Q(a)-1)h,V,Y)`. Thus checked cases also exclude their
images. This closes all sixteen cases at origin `(0,1,1)` of the selected
mass-14 root. `scripts/check_parabolic18_slice_symmetry.py` checks the
linear isometries on 131,072 binary pairs, the affine Fourier laws on
544 zero/basis cases, and the root involution. The slice action is valid
on individual coefficients and preserves the constant correction.
`scripts/check_parabolic18_canonical_slices.py` independently reconstructs
every newly filtered column and replays the duals; the unrestricted
problem and the selected root remain open.

**Minimum-mass code cells are uniform affine flats.** A further elementary
necessary condition applies without ADE classification. In the original
64-divisible support code, restrict the columns to any prescribed values
of t codewords, with `t<=4`. Every weight in the restricted code is
divisible by `2^(6-t)`: inclusion-exclusion expresses it as intersections
of at most t+1 original words, and polarization gives those intersections
divisibility `2^(7-j)` for j words. This argument includes zero-valued
cells, because the additional codeword is always selected positively.

If such a restricted multiset r has mass `M=2^(7-t)`, then `Fr/M` is
integer positive definite with value one at zero. The norm-one lemma
makes it a character on a subgroup, extended by zero. Fourier inversion
therefore makes r uniform on an affine flat. Its point multiplicity is
`M/2^d`; integrality and `p<=8` leave only 1, 2, 4, 8. In particular,
three-word cells of mass 16 and four-word cells of mass 8 have equal,
power-of-two multiplicities at every point they contain.

Known points in such a cell force their entire affine hull, with the
same multiplicity. Its direction must be alternating-isotropic. If its
quadratic restriction is nonzero, take its singular kernel; otherwise
use the whole direction. The existing totally singular-direction flat
bounds apply to the resulting uniform subflat. These tests can reject
partial local patterns without enumerating the other support labels.
The four-word filter also checks every three-word restriction, obtained
by merging cells along each of the fifteen nonzero evaluation directions.

`scripts/check_small_cell_flats.py` separately verifies all 51 norm-one
functions on the three-dimensional calibration group, 680 polarization
basis identities, 7,561 direct cell masks, and 120,000 independent
affine-hull comparisons. The receipt is
`results/exact/small_cell_flat_verification.json`. For an aggregate
parabolic fibre wholly contained in a mass-16 cell, its one or two
occupied labels give a power-of-two fibre sum. Discovery uses these
additional local exclusions; each final dual still requires independent
reconstruction and rational replay.

The forced affine hull also respects coefficients already known to be
zero: three equal positive corners in a minimum cell cannot force a
fourth corner whose original coefficient is zero. The discovery routine
generates an affine hull by successive translations; the separate checker
enumerates odd subsets of the known points. They agree on **80,000**
patterns in `results/exact/small_cell_zero_hull_verification.json`.
This refinement is kept as a separate optional cut, so older certificates
continue to be checked against their original column domains.
Independent replay now includes the first minimum-cell and known-zero
dual leaves, as well as additional unpaired leaves at the larger slice
origins. The canonical assembly's 4,451 checked cases include seventy-eight
additional images under the slice involution. Neither the selected root
nor a new full mass or support class is excluded.

**An orthogonal anchor excludes a minimum mass-16 cell.** Suppose a
three-word cell of mass 16 contains an occupied label x, and the character
`B(x,.)` is in the span of the three defining codewords. It has value zero
at x, hence throughout this cell. By the preceding lemma the restricted
multiset is uniform on an affine flat `x+T`, and integrality gives
`dim T<=4`. Every point of the flat is nonsingular and orthogonal to x,
so `Q(t)=B(x,t)=0` for all t in T. This is a nonsingular affine flat with
totally singular direction, whose mass is at most 12. The required mass
16 is impossible. Radical components of x do not change its codeword.

In the aggregate translated-pair model, all four retained quotient
fibres have their own character in the three-word span. In the four-slice
model, each three-word subspace of the four retained words is checked
separately; an anchor is used only if its own character belongs to that
subspace. `scripts/check_minimum_cell_orthogonality.py` checks 8,192
quadratic polarization cases and 960 restricted-character identities.
The independent dense-character and mask implementations additionally
agree in 1,600 spectral-pair cases in
`results/exact/anchored_cell_pattern_verification.json`. The first
aggregate test still leaves root `(0,3,4,7)` open; stronger four-slice
tests are pending independent certificate replay.

**A mass-32 cell has multiplicity one at an orthogonal anchor.** In the
same uniform-cone scope, let r be a three-word cell of mass 32. If r
contains x and is contained in `x^perp`, every occupied label in r has
multiplicity one. This supplements
the mass-16 exclusion; it does not exclude all mass-32 cells.

The cell is 8-divisible, so `h=Fr/16` is integer positive definite and
`h(0)=2`. Apply the same ADE spectral reduction used in the mass-64
intersection proof. In the A/D case, r is a sum of two uniform affine
distributions of mass 16. If the flats differ, the larger has an
exclusive point, so integrality bounds both dimensions by four. Any
flat containing x lies in `x^perp` and has totally singular direction.
Its mass 16 exceeds the dimension-at-most-four flat bound 12. Coincident
flats have mass 32 and dimension at most five, contradicting the bound
13. The exceptional E8 spectrum has coset masses `18,2,...,2`.
Integrality of a mass-2 coset bounds the common direction dimension by
one; the mass-18 coset violates the point bound 8 or its two-point
constant-Q consequence 16.

It remains to consider eight mass-4 character terms, extended along a
common subspace T. Write their distinct coset repetitions as `r_i`,
with `sum r_i=8`. The coset containing x forces `Q|T=0`, because it is
constant-Q and lies in `x^perp`. Integrality and the singular-direction
flat bounds leave only `r_i=1,dim T<=2` or `r_i=2,dim T<=3`.
Every other coset is orthogonal to the anchor coset. A repeated coset
and the anchor therefore have mass at least 12 on a singular-direction
flat of dimension at most three if a repetition-one coset occurs;
if all repetitions are two, their mass is 16 in dimension at most
four. Both contradict the flat bounds. All eight repetitions are one.

Eight-divisibility on characters trivial on T now gives `sum a_i in T`
for the eight coset representatives. Choose `a_0=x`. If the other seven
representatives were pairwise nonorthogonal, polarization would give
`Q(sum a_i)=binom(7,2)=1`, although `Q|T=0`. Thus x and two other
representatives form an orthogonal triple. Their three cosets put mass
12 on a singular-direction flat of dimension at most `dim T+2`.
The bounds exclude `dim T=0,1`, so `dim T=2` and every original point
in these cosets has multiplicity `4/4=1`.

`scripts/check_anchored_mass32_lemma.py` independently enumerates 278
coordinate sign spectra, 74 integral repetition cases, and 128 Boolean
polarization cases for this proof. The discovery and dense-character
implementations agree on 8,000 spectral pairs and 8,000 local rows in
`results/exact/anchored_mass32_pattern_verification.json`. The new
`--anchored-mass32` option retains separate certificate domains in both
the aggregate and canonical four-slice searches. A final exclusion still
requires independent replay of every rational dual.
The mass-32 argument has a further consequence: **all occupied labels
whose own character is in the three-word defining span lie in one affine
two-flat**, with multiplicities one. In the remaining ADE case the cell
is eight distinct mass-four cosets of a totally singular two-space T,
and the sum of their representatives belongs to T. An orthogonal anchor
coset is perpendicular to all eight cosets. If two distinct such cosets
existed, the other six representatives would have to be pairwise
nonorthogonal: otherwise four orthogonal cosets put mass 16 in a
singular-direction flat of dimension at most five, exceeding its bound
13. But each of the six would then pair nontrivially with five others,
contradicting the representative-sum relation. Hence all anchors lie in
one coset of T.

In the aggregate pair model all retained fibres have their own character
in the defining span. Their occupied points in a mass-32 cell must
therefore intersect the retained label space in an affine flat of at most
four points. Its projected occupied fibres form an affine subset, have
equal aggregate multiplicities, and have total multiplicity at most four.
`scripts/check_anchored_mass32_hulls.py` checks all **32,768** graphs on
the six residual representatives, the **1,024** even-degree cases, and
**16,384** comparisons against independent ordered-fibre and odd-subset
hull enumeration. The separate discovery and replay scripts
`search_parabolic18_anchor_hulls.py` and
`check_parabolic18_anchor_hulls.py` retain the earlier certificate domains
unchanged. All **77** tested aggregate survivors at masses 14, 15, 19,
and 20 remain open. A separately labelled checker calibration replays the
already proved origin-7 second-root certificate over **225,549 ordered
pairs**; it is not counted again. The lemma and these tests add no root,
mass, or support-class exclusion.
The aggregate anchored-cell sweep over the remaining `tau=0` origins
at parabolic mass indices `k=14,...,20` has finished without closing
another full origin. Every survivor is retained; the finer canonical
four-slice searches continue, and the new aggregate partial certificates
are undergoing independent replay.

The implicit-pair oracle now compresses only exactly zero, equal, or
opposite field columns within a fixed quadratic-type group. It checks
the full integer factorization, and uses the original expansion's
absolute bound for compressed intermediate arithmetic. Calibration
checks 4,290 compressed products and independently replays all 265,593
original columns in `results/exact/fourier_pair_oracle_calibration.json`.
The canonical replay can reuse a prior checked file only when its
contents, checker sources, and proof dependencies all have matching
hashes. These changes accelerate discovery and replay without adding
any uncertified branch exclusions.

Pair pricing now inspects the most negative coefficients in successively
larger batches. It expands to all negative coefficients whenever the
initial batches contain no admissible column, so certification still
uses a complete exact scan. The updated oracle passes the same full
265,593-column calibration at a peak below 194 MB. Optional saved columns
from a nearby leaf can seed discovery; they may enlarge the necessary
model, so a failed warm attempt is retried on the actual current domain.
Every accepted dual is still checked against all current original
columns and then by the independent checker. `--only-missing` uses a
prior root assembly solely to prioritize discovery, retaining the full
domain and all unproved cases in the output.
The optional `K21_PAIR_CHAIN_WARM=1` passes each completed leaf's saved
columns to the next leaf. It retains the enlarged-model fallback and the
complete exact pricing pass; it transfers discovery columns, not a proof.
The guarded sequential runner `scripts/run_parabolic18_anchor32_remaining.py`
applies these searches to explicitly selected remaining origins, with one
child at a time and the 2.5 GB guard in every child. It treats a nonzero
exit as a problem to investigate and never as an exclusion.
Per-origin file locks serialize overlapping discovery requests. The
completed direct replay includes 271 elementary fixed-anchor duals;
they contribute only to the incomplete selected-root cover.
The optional `K21_PAIR_BLAS_HINTS=1` route proposes violating columns
using floating BLAS during discovery. Every proposed violation is checked
with Python integers, and acceptance always requires a complete separate
**integer** pricing pass. Independent certificate replay also remains
integer. The enabled route passes the 265,593-column calibration with
`final_full_integer_pricing=true` and a peak below 191 MB.

The canonical pair checker now uses its own explicit six-field formula
`f[2i+1]=(-1)^Q f[2i]`, verified against 12,800 direct integer products.
It imports no discovery compression routine. All older frozen checkers
remain unchanged. Fixed-anchor leaves can be checked directly by their
eight exact Fourier cells and six slack columns, and duplicate leaves
can be reused only under matching source, input, and dependency hashes.
The updated checker has replayed all affected certificates and supports
the 4,451-case assembled count; later completed leaves are replayed incrementally.

**A further root tie-break has a separate certificate domain.**
When `tau=d=0`, after maximizing the origin pair `(Y(0),V(0))=(L,M)`,
one may also maximize the root triple `(h(a),Y(a),V(a))` among the
remaining shear images. The shear with parameters `(t,alpha)` changes
these quantities to

```
origin: (Y(t),V(t))                 if alpha=0, reversed if alpha=1;
root:   ((-1)^(B(t,a)+alpha*(1-Q(a))) h(a),
         Y(a+t),V(a+t))             with the last pair reversed if alpha=1.
```

Whenever the new origin equals `(L,M)`, the new root triple cannot
exceed the chosen one lexicographically. These are local restrictions
on the translated pair at t and `t+a`. They use a permutation of actual
labels, preserving the original constant correction. They require a
**further normalized complete cover**; they are not universal inequalities
on the older canonical-origin domains and have not been added to those
certificates. `scripts/check_parabolic18_root_tiebreak.py` checks 960
individual-label basis shears, 360 full small-orbit normalizations, and
15,760 independent pair comparisons. Its receipt is
`results/exact/parabolic18_root_tiebreak_verification.json`.

The new `--root-tiebreak` discovery option and
`scripts/check_parabolic18_tiebreak_slices.py` retain this scope explicitly.
The further normalized domain for the selected mass-14 root has **4,372
cases across 58 origins**, obtained from the 4,868-case canonical domain
by the fixed-root comparisons. The new assembly script
`scripts/check_parabolic18_tiebreak_root_cover.py` intersects older checked
domains with this new domain and applies its own independently stated
root-triple condition. New leaves never enlarge an older-domain exclusion.
Its first leaf, at origin `(0,5,4)` and root triple `(-3,0,1)`, passes
independent exact replay of **428,512,640 ordered pairs**, with rational
right-hand-side combination `-101363329/262144`. The record is
`results/exact/parabolic18_tiebreak_slice_verification.json`. The new assembly
verifies **4,033 of 4,372 cases and 51 of 58 origins** in
`results/exact/parabolic18_selected_root_cover_k14_tau0_ell7_root0_3_4_7_tiebreak_combined.json`.
The full-group audit passes with both separate assemblies. The selected root,
mass, support class, and unrestricted problem all remain open.

Root selection can be refined simultaneously: among labels with the same
aggregate `(Q,P,Z,W)` as the selected root, maximize `(h,Y,V)` after
maximizing the slice origin. Shears leave all aggregate root data unchanged,
so a maximum over the finite set of shear images and tied roots satisfies
both this condition and the preceding shear tie-break. Thus every local
row with the same aggregate root data must have `(h,Y,V)` at most the
selected triple. This is used only by the new `--root-orbit-tiebreak`
option, on the further normalized domain. It is not imposed on arbitrary
roots or on the old canonical domains.
`scripts/check_parabolic18_root_orbit_tiebreak.py` verifies 36 complete
small-orbit normalizations, including 26 nontrivial tied-root classes,
158 local comparisons, and 576 retained shear comparisons. The receipt is
`results/exact/parabolic18_root_orbit_tiebreak_verification.json`.
The first certificate using this extra local restriction, at origin
`(0,5,4)` and root triple `(-3,0,0)`, passes independent replay of
361,799,089 ordered pairs with rational contradiction
`-367808391/1048576`. The remaining explicitly listed cases of this origin
are being searched with both root normalizations and the anchored-cell cuts.

The same simultaneous maximum also compares every known tied root after
every known origin-preserving shear. In a translated pair, the four
positions `0,a,v,a+v` are closed under addition. For each shear based at
one of them, and each tied root among the other three positions, the
transformed triple must still be at most the selected root triple.
`--root-orbit-pairs` keeps these stronger local and paired restrictions in
separate certificate files. The independent checker explicitly applies
the shears to actual individual-label functions in 6,750 pair tests,
and checks 6,750 local patterns; its receipt is
`results/exact/parabolic18_tied_root_pattern_verification.json`.
Discovery alone adds no exclusion; the new duals are undergoing independent
replay with this checked domain reconstruction.

The complete aggregate-root discovery at `k=14,tau=0,ell=7` has now been
independently replayed: **1,138 of 1,140 roots** are excluded by 428 rational
duals, with 156,839,387 ordered-pair checks. Exactly two roots remain in
this origin: `(0,3,4,7)` and `(1,3,4,3)`. The checked finite root assembly
is `results/exact/parabolic18_combined_origin_cover_k14_tau0_ell7.json`.
It can combine independently checked aggregate roots with complete
further-normalized selected-root covers while leaving the older frozen
checkers unchanged. The first root's finer cover remains incomplete;
the second root is undergoing the same anchored-cell and root-normalization
screening. The other four open mass-14 origins, `tau=0,ell=8,...,11`,
have now been independently replayed over their entire aggregate-root
domains. Across all five open mass-14 origins, **4,761 of 4,781 roots**
are exactly excluded by **1,798 rational duals**, with **457,585,842**
ordered-pair checks. The remaining counts for `ell=7,8,9,10,11` are
respectively **2,8,7,2,1**. Each complete finite origin domain is retained
in `results/exact/parabolic18_combined_origin_cover_k14_tau0_ell*.json`.
The full-group audit passes with these five partial assemblies; mass 14
and all 112 open support classes remain unresolved. The corresponding
full-root discovery sweep at mass 15 has finished; its five origins have
`tau=0,ell=8,...,12`, and independent replay is in progress.

**Certified aggregate exclusions also give full-group implication cuts.**
Write a parabolic support label as `(v,r,s)`, with quadratic form
`Q(v)+r`. For a singular quotient vector t, the map

```
T_t(v,r,s) = (v+B(t,v)t, r+B(t,v), s)
```

is an invertible quadratic isometry: it is the restriction of the ambient
orthogonal transvection in the nonsingular vector t plus the radical
generator with quadratic value one. It preserves every individual
multiplicity and the original modular constant correction. If
`g_t(v)=v+B(t,v)t`, the transformed aggregate fields satisfy

```
P'(g_t a)=P(a),  Z'(g_t a)=Z(a),  W'(g_t a)=W(a+t),
Q(g_t a)=Q(a)+B(t,a).
```

The maximum of W over singular quotient labels is invariant under this
map. Consequently `W(t)=ell` preserves the normalized origin. Suppose
the independently checked aggregate domain leaves only roots having
`(P,Z)=(H,z)`, and let w be their largest W. Every transformed point
with `(P,Z)=(H,z)` must have `W<=w`; at equality its quadratic type
must occur among those remaining top roots. Otherwise the maximal root
of the transformed data is one already excluded. This is a consequence
of earlier exclusions, without any additional normalization or averaging.
The four retained positions `0,a,v,a+v` make this a local pair test.

`scripts/check_parabolic18_root_transvections.py` checks the formulas on
320 individual-label basis transformations, 48 normalized transforms,
and 12,000 independently implemented pair patterns. The new discovery
and replay scripts are `search_parabolic18_certified_root_caps.py` and
`check_parabolic18_certified_root_caps.py`. The replay reconstructs the
cap from a frozen aggregate receipt and uses Python arbitrary-precision
integers to price every ordered pair. Earlier root implications may be
fed back only through frozen receipts; every premise is replayed again,
and the checker verifies that the dependency graph is acyclic.

This excludes **eight additional mass-14 roots**, by eight independently
checked rational duals and **1,311,877 ordered-pair checks**. The last root
at `tau=0,ell=11` is excluded, completing that origin's cover. The
remaining root counts at `ell=7,8,9,10,11` are now **2,4,4,2,0**:

| ell | Remaining `(Q,P,Z,W)` |
|---|---|
| 7 | `(0,3,4,7)`, `(1,3,4,3)` |
| 8 | `(0,3,4,6)`; `(1,3,4,W)` for `W=2,3,4` |
| 9 | `(1,3,4,W)` for `W=2,3,4,5` |
| 10 | `(0,3,4,4)`, `(1,3,4,4)` |

The receipt is `results/exact/parabolic18_certified_root_cap_verification.json`.
A subsequent sweep using the stronger surviving-root caps closes no
additional aggregate roots. These twelve roots, mass 14, and all 112
open support classes remain unresolved.

The mass-15 aggregate replay is complete: **5,535 of 5,564 roots** are
excluded by **1,771 independently checked rational duals**, with
**523,039,443 ordered-pair checks**. Applying the certified-root
implications excludes a further **fourteen roots**, with **3,430,138**
additional ordered-pair checks, and completes the `tau=0,ell=8` origin.
For a fixed selected maximum `(P,Z)`, only surviving roots with that
same pair enter its implication cap, because the transformation preserves
the maximum pair. This also handles `ell=10`, where the initial survivor
set contained two different Z-values.

The remaining mass-15 root counts at `ell=8,9,10,11,12` are
**0,4,4,6,1**. The fifteen roots are `(1,3,4,W)` for `W=1,...,4`
at ell 9; `(1,3,4,W)` for `W=2,...,5` at ell 10;
`(0,3,4,4)`, `(0,3,4,5)`, and `(1,3,4,W)` for `W=2,...,5`
at ell 11; and `(1,3,4,4)` at ell 12. Their exact combined-origin
assemblies are under `results/exact/parabolic18_combined_origin_cover_k15_tau0_ell*.json`.
No full mass or support class is closed by these partial root exclusions.

The implication model additionally rejects a local point tied with the
selected maximum `(P,Z,W)` if its quadratic type was independently
excluded at that same maximum. Such a point could itself have been
selected as the root. This optional restriction has separately named
`_tiedtypes` outputs; it never strengthens an older certificate domain.
The finer four-slice application likewise uses separate `parabolic18_cap_slices`
files and its own independent checker.

**The first mass-14 origin is now completely excluded.** The final 47
missing leaves for root `(0,3,4,7)` at `tau=0,ell=7` pass independent
priority replay, including **19,575,298,647 ordered-pair checks**.
The complete further-normalized cover has **4,372 of 4,372 cases across
all 58 origins**. Its frozen receipt dependencies are retained in
`results/exact/parabolic18_selected_root_cover_k14_tau0_ell7_root0_3_4_7_tiebreak_combined.json`.
That completed file is immutable: later additions to live receipts must
not replace its dependencies.

Only `(1,3,4,3)` then remains in this aggregate origin. Feeding the
completed first-root proof into the transvection implication excludes
the second root with a separately replayed rational dual: **225,549
ordered pairs**, contradiction `-88278459/524288`. Thus the combined
origin assembly verifies all **1,140 of 1,140 aggregate roots** at
`k=14,tau=0,ell=7`. The unfinished second-root fine search has been
stopped because the aggregate certificate settles its entire domain.
The full-group audit passes after this closure at **297 excluded / 112
open support classes**; mass 14 now has ten aggregate roots left, all
at `ell=8,9,10`.

The tied-type refinement also independently excludes mass-15 roots
`(1,3,4,1)` at ell 9 and `(1,3,4,2)` at ell 11. Mass 15 has **thirteen**
aggregate roots remaining, with counts **0,3,4,5,1** at `ell=8,...,12`.
Its sixteen implication duals check **3,835,590 ordered pairs** in total.

Common unpaired four-slice duals now have a separate independent replay
in `scripts/check_parabolic18_grouped_tiebreak_slices.py`. It prices the
same rational dual once on an independently reconstructed base-column
superset, then checks every negative column against every leaf's declared
local restrictions. Nonnegative columns require no repeated filtering.
Every root right-hand side is still checked separately in exact arithmetic.
This accelerates the verification of common duals while leaving the older
frozen checker and certificate domains unchanged.

The next mass-14 root, `(0,3,4,6)` at `tau=0,ell=8`, now has a separate
4,156-case finer domain across 54 origins. Independent paired and common
dual replay initially covers **594 cases across eight origins**, including
all ten cases at `(0,1,0)` and all eight at `(0,1,1)`. The assembly is
`results/exact/parabolic18_selected_root_cover_k14_tau0_ell8_root0_3_4_6_cap_combined.json`.
It is incomplete. The cap-slice checker retains individual leaf replay;
`check_parabolic18_grouped_cap_slices.py` handles completed common-dual
groups using independent base-column supersets. The new assembler has a
separate source so the completed origin-7 root remains unchanged.
Discovery precomputes the already declared fixed-anchor impossibilities;
2,468 direct filter comparisons confirm this acceleration, and independent
replay still reconstructs the original domain.

The next independent replay extends this finer cover to **1,569 of
4,156 cases across 21 of 54 origins**, including the complete `(0,2,0)`,
`(0,2,1)`, `(0,2,2)`, and `(0,3,0)` origins. The current cap receipt
records **2,160,936,174 ordered-pair checks**; its peak RSS is
440,680,448 bytes. The full-group audit passes with the same 297 excluded
and 112 open support classes. The discovery runner now supports
`--only-missing` and `--exhaust-unpaired`: the checked assembly guides
which cases to attempt, while every certificate still declares its full
domain and requires independent replay. These scheduling options add no
mathematical restriction.

After replay of the completed initial sweep and later individual leaves,
the same origin-8 cover reaches **3,918 of 4,156 cases across 50 of 54
origins**. Its 238 missing cases are explicitly retained; it is still
incomplete. The refreshed full-group audit
passes at 297 excluded / 112 open support classes.

The mass-14 `ell=10` root `(0,3,4,4)` is now exactly excluded by its
complete fine cover: **2,458 of 2,458 cases across all 40 origins**.
The completed assembly is frozen before entering certified-root feedback.
That independently replayed feedback leaves `(1,3,4,4)` as the only
remaining root at this origin; it does not close the full origin or mass.
The next fine root, at mass 14 and `ell=9`, has **2,027 of 3,656 cases**
verified across 25 of 47 origins. These partial and complete root results
leave the full support-class count at **297 excluded / 112 open**.

The completed origin-10 proof exposed a mutable nested receipt dependency:
later grouped replay had overwritten the historical grouped receipt. Its
original bytes were recovered from the frozen individual receipt, accepting
them only after matching the entire recorded SHA256
`d622c44057c494374f7d4c5de627d21c51173e43ee4f4ac12513c5fc3f0b777b`.
The recovered receipt has 9,149 records and is now pinned read-only; the
newer version is also archived. No completed proof or expected hash was
rewritten. New grouped discoveries are content-addressed raw snapshots
and must pass the unchanged individual checker. The repaired dependency
chain, complete mass assemblies, dimension-18 cover, and full-group audit
all pass again. `recover_parabolic18_grouped_receipt.py` and
`snapshot_parabolic18_grouped_leaves.py` implement this archival repair
and the subsequent immutable workflow.

An optional `K21_PAIR_CHAIN_DUAL=1` discovery hint also tries a neighboring
leaf's rational dual. It checks the new right-hand side and selected
columns exactly before the usual complete integer pricing pass. The
independent materialized calibration checks **265,593 columns** for
ordinary discovery, valid-dual reuse, and recovery from an invalid dual
hint separately. Final certificate replay is still independent.

The mass-15 `ell=12` root `(1,3,4,4)` has a separately reconstructed
fine cover of **1,580 of 1,584 cases**, closing **32 of 34 origins**.
The four missing cases are `(h,Y,V)=(1,1,1)` at origin `(0,1,1)` and
`(1,0,0),(1,1,1),(1,2,2)` at origin `(0,2,2)`. They remain open after
two further, separately named cell tests. The first checks the affine
hull of all known orthogonal anchors in each of the fifteen three-word
restrictions. The second observes that their differences lie in the
common singular two-space T, hence translate the entire mass-32 cell
to itself; known occupied points cannot translate to known zero labels.
The second statement follows directly from the eight uniform T-cosets
in the anchored ADE proof.

Independent direct character sums and actual-label enumeration check
**4,000 fine-hull patterns** and **16,000 period patterns**; 510 period
patterns are rejected beyond the hull condition alone. Each new leaf
checker is calibrated on an existing exact leaf over **2,997,228
ordered pairs**, without recounting that leaf as a new exclusion.
The new fine-hull and fine-period receipts each record **zero new
exclusions**. A necessary integer projection on 6,271 saved columns
has feasible congruences modulo 65,536, but its 90-second integer search
returns no histogram; its peak RSS is 725,893,120 bytes. Neither that
time limit nor the surviving real projections decide the four leaves.

The forced periods also constrain the finer cell totals: an anchor
difference exchanging the two halves of a mass-32 three-word cell forces
both halves to have mass 16. Independent shifted-character sums agree
with the cell-mass implementation on **16,000 patterns**, rejecting 307
additional patterns beyond the known-label period test. The separate
checker calibrates on **2,518,845 ordered pairs** of an existing proof.
All four mass-15 leaves and the first mass-14 origin-9 leaf remain open
in the new searches; the completed new receipt records **zero exclusions**.
These results are in `parabolic18_anchor_period_spectrum_verification.json`
and `parabolic18_period_spectrum_slice_verification.json`.

**An orthogonal anchor excludes a mass-64 two-word cell.** The earlier
weight-64 ADE classification gives more than multiplicity one: its only
surviving pattern is eight uniform cosets of a common three-space T on
which Q is nonzero. If such a cell contains an occupied label x and lies
in `x^perp`, it contains `x+T`. Constant quadratic value one then gives
`Q(t)=B(x,t)=0` for every t in T, a contradiction. Thus an occupied
label's own character cannot lie in the two-word defining span of a
mass-64 cell containing that label. The zero evaluation cell is not used;
every other two-word cell is an intersection after changing its word basis.

`check_anchored_mass64_cells.py` independently checks 512 polarization
cases, 8,000 four-word spectral pairs and 8,000 local rows. Its direct
character sums agree with the separately implemented mask filter. There
are 2,999 additional rejected test patterns beyond the earlier period
filter; these are validation patterns, not excluded ILP branches. The
aggregate implementation has another independent 8,000 pair and 8,000
local-row comparisons. Separate `parabolic18_anchor64_*` files preserve
the previous proof domains. The fine checker is calibrated on an existing
exact leaf over 2,518,845 ordered pairs, without counting it as a new
exclusion. The aggregate checker separately calibrates on 222,421 pairs.
The first full aggregate sweep now has **15 independently replayed root
exclusions**, checking **3,326,087 ordered pairs** and one five-column
unpaired model. They exclude two roots at mass 15, twelve at mass 18 and
one at mass 19. The respective remaining aggregate root counts are
**11,37,37**. The full-group audit passes with these new exact receipts;
all six remaining parabolic masses and all 112 support classes are still
open. A separate content-addressed implication mechanism uses these
receipts only as frozen acyclic premises, preserving all earlier cap
proofs and their checker hashes. The first feedback sweep leaves all
remaining projections open. All four mass-15 fine leaves and the first
mass-14 `ell=9` fine leaf also remain open under the new cut.

The cut is separately applied to the other dimension-18 types. Independent
ordered-fibre reconstruction checks all **27,380 columns** of the two
singular-radical test models, including full sorted-column hashes and
**36,030** direct variance comparisons. Both original surviving roots
remain open, with zero new root exclusions. The nondegenerate checker
replays 164 prefix-root certificates over **37,429 columns** at plus
`k=12,41` and minus `k=10,33`, while explicitly retaining the missing
roots. These are partial covers; no additional complete mass or support
class is excluded by these applications.

**Occupied labels balance mass-64 restrictions.** The same ADE pattern
gives more than the orthogonal-anchor exclusion. Write the restricted
multiset as eight uniform cosets of the common three-space T. For every
occupied x, constant quadratic value on `x+T` gives
`B(x,t)=Q(t)` for t in T. Since `Q|T` is nonzero, its character sum on
T vanishes. Consequently the restricted Fourier coefficient at x is
zero: exactly 32 of the 64 points are orthogonal to x. More generally,
choose t in T with Q(t)=1. Its evaluations on any retained character
space give a common period of the finer cell masses, pairing to one
with every known occupied label's own character. The new filter checks
that such an evaluation direction exists.

`check_mass64_anchor_periods.py` checks 112 coset cancellations and
independently compares direct shifted Fourier sums with the period
implementation on **8,000 aggregate pairs, 8,000 local rows, and 8,000
fine pairs**. These add 775 aggregate and 1,119 fine test rejections
beyond the orthogonal-anchor rule. Separate aggregate and fine checkers
calibrate on 222,421 and 2,518,845 ordered pairs, respectively. The
first aggregate sweep independently verifies **six root exclusions**,
two each at masses 18, 19 and 20, over **1,116,486 ordered pairs**.
Its receipt is `parabolic18_mass64_periods_verification.json`.

**Retained occupied points consume cell mass.** Walsh inversion gives
each cell mass exactly as
`128/2^j * sum_w (-1)^(t.w) Z(w) - 16 delta(t,0)` for j retained words.
The sum of all already known distinct occupied labels in that cell
cannot exceed this mass. Aggregate fibres may be subtracted together
when all their labels have the same retained evaluations. This includes
the elementary exclusion of an occupied label in a zero-mass cell,
which was absent from the earlier necessary projections.

The direct-spectrum checker verifies 3,000 inversion cases, 8,000
aggregate patterns, 8,000 local rows and 8,000 fine patterns. Actual
labelled measures independently check both coordinate encodings on
840 examples with 32 original labels each. A further calibration uses
7,422 aggregate and 13,430 fine model columns. The first aggregate
replay rejected a discovery caller that supplied type-split fields
to the unsplit-value helper; those unaccepted outputs are archived as
invalidated discovery only. The corrected caller is checked against
the independent model. All accepted exclusions require the full exact
column replay, including its declared column count.

The corrected full aggregate sweep now independently excludes **74
roots** with **15,112,181 ordered-pair checks**: 6 at mass 14, 6 at
mass 15, all 6 remaining at mass 16, 21 at mass 18, 22 at mass 19,
and 13 at mass 20. Consequently **parabolic mass index 16 is completely
excluded**. The complete mass assembly and full-group audit pass.
The remaining parabolic masses are **14,15,18,19,20**, with respectively
**3,5,16,15,3** aggregate roots before the next implication sweep.
These are mass refinements inside one support class; the full-group
count remains **297 excluded / 112 open**, and unrestricted rank-16
positive feasibility remains unresolved.

This complete aggregate replay also excludes the selected mass-14 roots
at `ell=8` and `ell=9`, the remaining `ell=10` root, and the selected
mass-15 `ell=12` root. Their earlier unfinished fine covers are therefore
superseded by stronger aggregate proofs, without promoting unverified
fine leaves. Independently, the fine cell-mass checker has replayed all
four formerly surviving mass-15 leaves and the first mass-14 origin-9
leaf, checking **30,364,441 ordered pairs** in total. Frozen acyclic
cell-mass receipts are now available as implication premises; the
first feedback sweep is in progress.

The first cell-mass implication sweep now adds **nine independently
replayed roots**, bringing this receipt to **83 distinct exclusions**.
It closes the last three roots of **parabolic mass index 20**, as well
as the last mass-14 origin-8 root and the last mass-15 origin-11 root.
The mass assemblies and full-group audit pass. The remaining parabolic
mass indices are now **14,15,18,19**, with **2,4,14,13** aggregate roots,
respectively. The two mass-14 roots are `(1,3,4,2)` and `(1,3,4,3)` at
`ell=9`; the four mass-15 roots are those same tuples at `ell=9,10`.
All 112 full support classes remain open.

The second acyclic cell-mass implication sweep produced **zero new exact
separations**. Fine refinement now independently excludes the mass-14
`ell=9` root `(1,3,4,2)` at `(d,L,M;h,Y,V)=(0,1,1;1,1,1)`, checking
**7,358,836 ordered pairs**. The analogous tested leaves for root
`(1,3,4,3)` at mass 14 and mass 15 `ell=10` remain undecided.
The updated fine receipt replays six leaves over **37,723,277 pairs**.
A separately implemented grouped checker also verifies the twelve cases
of mass-14 root `(1,3,4,2)` at origin `(0,1,0)`, pricing one rational
dual on 6,402 base columns and independently rejecting every negative
column in each case. Complete fine inputs are frozen by content hash;
completed proofs never depend on mutable discovery files.
`check_parabolic18_cellmass_root_cover.py` enumerates the normalized
root domains independently and combines these fine and grouped receipts.
Its new leaves receive no extra slice-involution images, since those
proofs require the normalized root domain. Both mass-14 root sweeps
remain incomplete, so no new aggregate root or mass is claimed here.

The next fine replay verifies **37 leaves over 300,043,855 ordered
pairs**, and the grouped receipt verifies **2,704 leaves**. Both smallest
nontrivial origins `(0,1,1)` and `(0,2,0)` for mass-14 root `(1,3,4,2)`
are complete, with respectively 12 and 20 cases. The independent root
assemblies cover **1,492 of 3,092 cases across 22 of 47 origins** for
`(1,3,4,2)`, and **1,244 of 3,664 cases across 16 of 47 origins** for
`(1,3,4,3)`. These counts include only replayed leaves. Completed leaves
may now be replayed while other cases in their origin are still running:
the checker freezes the exact input bytes it read, and cache reuse is
limited to leaves actually listed in the prior receipt. The new assemblies
use the `parabolic18_cellmass_root_cover_*` prefix and are accepted by
the combined-origin checker and full-group audit without changing frozen
historical proofs. Both roots and the full mass remain open.

**Multiplicity three balances a mass-32 restriction.** If a three-word
cell of mass 32 contains a label of multiplicity three, the restricted
Fourier coefficient at that label vanishes: both character halves have
mass 16. In the norm-two ADE classification, the A/D case is a sum of
two mass-16 affine distributions; multiplicity three is an overlap of
coefficients one and two, forcing nonzero quadratic restriction on both
directions and cancellation of both character sums. In the regular E8
case the same nonzero quadratic restriction makes every coset cancel.
The exceptional E8 pattern has masses `(18,2,...,2)` and would require
multiplicity at least nine, contradicting the independently proved
`p<=8` bound. `check_mass32_heavy_balance.py` checks the finite arithmetic,
26 cancellations, and 12,000 independently implemented patterns. Its
separately scoped discovery and replay files use `parabolic18_heavy32_*`.
The tested mass-14 root `(1,3,4,3)` at `(0,1,1;1,1,1)` remains open.
A 90-second integer probe on 8,329 saved columns has feasible signed
congruences modulo 65,536 and returns `UNKNOWN`; it supplies no exclusion
or positive candidate.

**Transvections and radical shears can be normalized jointly.** When the
selected root attains the independently certified `maximum_W`, a singular
quotient label t with `W(t)=ell` gives transformed fields, at the transformed
quotient position, `(P,Z,W,h,Y,V)'=(P(x),Z(x),W(x+t),h(x),Y(x),V(x+t))`.
Compose these full-group transvections with the radical shears and maximize
`(L,M,h,Y,V)` with the aggregate origin and maximal-root tuple fixed. The
certified W cap and a retained root at that cap guarantee that this really
preserves the maximal-root condition. Independent verification checks 320
actual-label basis transformations, 12 complete small-orbit normalizations,
and 16,000 pair patterns, including an explicit stronger rejection. The
separate fine checker calibrates on 7,816,180 pairs of a previously checked
root with certified W cap five. Its current receipt has zero new exclusions;
the same difficult mass-14 leaf remains open. Such further-normalized leaves
receive no unsupported slice-involution images in root assembly.

Discovery can now use `--fast-unpaired`, grouped root-triple partitions,
and `--only-missing` scheduling against the checked cell-mass assemblies.
Optional incremental dual discovery and bounded batches of 160 columns
(40 per tile) completed all twenty cases at origin `(0,2,0)`; every
accepted dual still receives full integer pricing and independent replay.
These search options impose no additional mathematical restriction.

**A secondary heavy anchor closes the difficult origin-1 leaf.** For
mass 14, `ell=9`, and maximal slice origin `(d,L,M)=(0,1,1)`, the
previously surviving root `(1,3,4,3)` with `(h,Y,V)=(1,1,1)` is now
exactly excluded. Split into the cases that some individual coefficient
equals three, or all are at most two. In the latter case an independently
reconstructed 6,270-column model has the rational Farkas constant
`-14840159453/1048576` and nonnegative coefficients on every column.

For the first case, the certified aggregate bound gives `P<=3`, and
`P=3` implies `Z<=4`. Positivity at a point of multiplicity three forces
`Z>=4`, hence its fibre has `P=abs(h)=3,Z=4`. Its secondary W may be
smaller than the maximal aggregate W: the new model retains the global
cap three and never incorrectly imposes maximality on this arbitrary
heavy anchor. Among heavy fibres choose maximal `(Z,W,Q)`, then maximal
`(h,Y,V)` over origin-preserving shears. A further full-group
normalization compares `(Z,W,Q,h,Y,V)` after origin-preserving
transvections and shears, still allowing other aggregate roots at larger
W than the chosen secondary anchor. Since all Y and V are binary and
the origin is `(1,1)`, these comparisons retain its maximal-origin
condition. The existing perpendicular heavy-component bound 88 is
retained for the selected coefficient-three point.

`check_parabolic18_heavy_anchor.py` checks 48 small complete shear
orbits, 16,720 pair patterns and 16,000 local patterns. The further
transvection checker verifies 1,136 actual-label compositions, including
16 with nonzero transvections, and 16,000 pair patterns. Independent
enumeration leaves **26 secondary-anchor cases**, and all 26 now have
independently replayed exact certificates. The immutable assembly is
`parabolic18_heavy_branch_cover_verification.json`. Combining it with
the conditional `p<=2` certificate closes the original difficult leaf;
the separate transvection/shear fine receipt closes its other eleven
normalized cases. Thus all **12 cases at origin `(0,1,1)`** for root
`(1,3,4,3)` are excluded. This is a complete fine-origin exclusion, not
a complete aggregate root, mass, or support-class exclusion.

The new integer-cut experiment also retains the complete 6,350-column
unpaired histogram for this leaf. `search_parabolic18_integer_cuts.py`
uses a numerical basis only to propose rational row combinations, then
inverts the basis exactly and forms Gomory cuts. If `Ax=b`, `x>=0`
is integral, then `sum floor(y A_j) x_j <= floor(y b)`; the alternative
residue form introduces a nonnegative integer slack from the equivalent
modular identity. Every resulting coefficient is computed with integers.
The first run adds 240 floor cuts without reaching an exclusion or an
integer histogram; its solver status is not a certificate. A separate
checker reconstructs all ordered local fibres and replays every cut.
The complete heavy-anchor argument above supplies the actual new leaf
exclusion independently of this inconclusive integer-cut experiment.
The cut replay now passes all **240 cuts and 1,552,680 coefficient
checks**, retaining both the projection and unrestricted problem as open.

After the completed grouped sweeps and subsequent fine replay, the two
mass-14 root assemblies cover **2,742 of 3,092 cases across 40 of 47
origins**, and **3,220 of 3,664 cases across 38 of 47 origins**,
respectively. The grouped receipt contains 5,880 exact leaves; the ordinary
fine receipt contains 75 leaves over 1,185,686,270 ordered-pair checks.
The secondary-heavy receipt separately checks 128,965,870 pairs and
43,562 materialized columns, while the eleven transvection/shear leaves
check 79,950,704 pairs. The full-group audit passes with **297 excluded
and 112 open support classes**. Partial root assemblies now freeze their
receipt inputs too, so later independent replays do not invalidate an
earlier assembly snapshot. The mass-32 heavy-balance calibration has also
been refreshed against the current checker over 7,358,836 pairs.

Both remaining roots have all their `L=1` origins excluded. This yields
the independently checked strict norm gap `sum h^2>=1794`. Indeed
`sum Y=sum V=8192` and Parseval gives
`sum h^2=sum Y^2/4-256=sum V^2/4-256`. Equality at the previous lower
bound 1792 would force all Y and V to be binary, and hence a surviving
`L=1` origin. Furthermore `h^2=P mod2` at every fibre, and the total
mass 1776 is even, so the next possible norm is 1794. Its receipt is
`parabolic18_variance_gap_verification.json`, with frozen origin-cover
premises. Both aggregate searches using this stricter norm remain
undecided; no additional root exclusion is inferred.

The common-paired-dual continuation independently verifies both first
three-case groups at origin `(0,4,3)` for root `(1,3,4,2)`. Each discovery
uses a union of complete local pair domains; each emitted leaf is then
reconstructed and priced separately by the existing exact checker. The
ordinary fine receipt now contains **102 leaves over 2,640,821,244
ordered pairs**. The transvection/shear receipt contains **40 leaves over
553,516,401 pairs**, completing all 24 cases at origin `(0,2,0)` for
root `(1,3,4,3)`. The current frozen root assemblies cover **2,769 of
3,092 cases across 40 of 47 origins**, and **3,249 of 3,664 cases across
39 of 47 origins**, respectively. Both aggregate roots remain open.

`search_parabolic18_grouped_pairs.py` can reuse a neighboring group's
selected columns and proposed dual. Old columns only enlarge the discovery
model; every accepted dual still passes complete integer pricing and
independent replay, and failed warm starts fall back to a fresh model.
The first warm-started three-case search used four pricing iterations,
versus 70 for its predecessor, with peak RSS 2,074,214,400 bytes. Its
new leaves remain discoveries until replayed. The bounded sequential
runner skips raw completed duals only for scheduling, never for proof
assembly. The full-group count remains **297 excluded / 112 open**.

The resumed replay now verifies **223 ordinary fine leaves over
16,437,459,084 ordered pairs**, and **105 transvection/shear leaves over
6,495,663,533 pairs**. Both use less than 761 MB peak RSS. The refreshed
root assemblies cover **2,890/3,092** cases for `(1,3,4,2)` and
**3,314/3,664** for `(1,3,4,3)`. The former has **41/47** origins
complete. This replay also recovers an earlier, previously unchecked
certificate for its last `(0,2,2)` slice, independently of the new
streamed-degree proof above; that slice is counted only once. The
separate streamed-degree assembly freezes both routes and preserves
the same 2,890-case count. The full-group audit passes again at
**297 excluded / 112 open**, with both aggregate roots still open.

The next ordinary replay verifies the remaining discoveries at origins
`(0,4,3)` and `(0,4,4)`. Its receipt now contains **244 leaves over
19,275,890,375 ordered pairs**, and the `(1,3,4,2)` root cover reaches
**2,911/3,092 cases across 43/47 complete origins**. The four remaining
origins are `(0,3,1)`, `(0,3,2)`, `(0,3,3)`, and `(0,4,2)`, with
33,56,40,52 missing cases respectively. These are still partial root
and mass covers; unchecked neighboring discoveries are not counted.

The subsequent ordinary replay reaches **326 leaves over 23,483,223,819
ordered pairs**, with peak RSS **527,220,736 bytes**. Its frozen assembly
now covers **2,993/3,092 cases across 44/47 origins**, completing origin
`(0,3,1)`. The three remaining origins are `(0,3,2)`, `(0,3,3)` and
`(0,4,2)`, with 7,40,52 unchecked cases in this snapshot. The latest
assembled transvection/shear receipt contains **165 leaves over
14,231,580,859 pairs**, covering **3,374/3,664 cases**. Both roots and
the full mass remain open. The grouped discovery runner now supports
unions of up to eight leaves and serializes concurrent jobs at each
origin with a file lock; the default remains three leaves. The unchanged
independent checkers still reconstruct every leaf's complete domain.

The cell-mass constraint also has separate implementations for the other
dimension-18 types. The singular-radical checker reconstructs **26,954
columns** and checks **35,542** ordered-fibre variance calculations,
excluding the first plus root `(k,ell;P,h,Z,Y)=(11,1;4,-4,3,0)`.
The tested minus root remains open; this is no full mass exclusion.
The nondegenerate checker replays 159 prefix roots over **36,060
columns** at plus `k=12,41` and minus `k=10,33`. All four full mass
domains retain unexcluded roots.

The full aggregate scan at mass 20 has also passed independent replay:
**8,350 of 8,371 roots** are excluded by **1,184 rational duals** and
**384,791,042 ordered-pair checks**. Its four remaining origins have
`tau=0,ell=13,14,15,16`, with respectively **4,5,7,5** surviving roots.
The certified-root implication sweep is testing these 21 roots. The
corresponding full aggregate discovery continues at masses 19 through 16;
unverified discoveries add no exclusions.

The first mass-20 implication sweep independently excludes **five** more
roots with **1,180,798 ordered-pair checks**, leaving four roots at each
of its four open origins. A further sweep using those exclusions as frozen
premises closes no additional root. The mass and support-class counts are
unchanged. `scripts/refresh_parabolic18_assemblies.py` refreshes live
assemblies and their dependent audits while explicitly preserving every
completed selected-root file and checking its frozen dependency hashes.

The mass-19 aggregate replay now verifies **12,455 of 12,508 roots** at
`tau=0,ell=10,...,15`, using **2,195 duals** and **945,963,605 ordered-pair
checks**. Fifteen additional certified-root implication duals pass
independent replay over **5,593,021 ordered pairs**, completing the
`ell=10` origin. The remaining root counts at `ell=11,...,15` are
**5,11,10,8,4**, respectively. A second implication round adds no
exclusion. Mass 19 and its entire support class remain open.

At mass 18 all six aggregate scans, `ell=9,...,14`, independently exclude
**11,172 of 11,237 roots** with **2,555 duals** and **1,055,050,731
ordered-pair checks**. Sixteen further implication duals pass independent
replay over **4,455,407 pairs**, together with one 807-column materialized
check. The remaining root counts at `ell=9,...,14` are **0,6,13,14,11,5**,
or **49 roots** in total. The combined `ell=9` assembly covers all
**2,174 roots**. A second implication round adds no exclusion; mass 18
and its full support class remain open.

**Parabolic mass index 17 is now completely excluded.** Independent
aggregate replay at its last two origins, `tau=0,ell=11,12`, covers
**3,164 of 3,168 roots**, using **622 duals** and **228,689,976 ordered-pair
checks**. Four certified-root implication duals then exclude all four
remaining roots, with **1,391,545 additional pair checks**. The combined
origin assemblies and `parabolic18_complete_mass_verification.json`
cover **all 120 origins**. This excludes mass `p=128*17-16=2160` in
the dimension-18 parabolic support type. The remaining mass indices of
that type are **14,15,16,18,19,20**; the support class itself remains open.

At mass 16 the four remaining aggregate origins independently exclude
**4,762 of 4,779 roots** using **1,237 duals** and **324,706,630 ordered-pair
checks**. Eleven further implication duals check **3,047,449 pairs** and
complete the `ell=10` and `ell=13` origins. Its six surviving roots are
`(1,3,4,W)` with `W=2,3,4,5` at ell 11 and `W=3,4` at ell 12. The
mass assembly covers 124 of 126 origins; no full mass-16 exclusion is
claimed.

The singular-radical neighbor model now retains 21 translated correlations
among `P,h,Z,sigma Z,Y,sigma Y` and the bound 88 on orthogonal fibres
with `H+3T>13`. Independent dense transforms check all twelve Fourier
identities across both quotient Arf types and all 42 correlations in
`results/exact/radical18_neighbor_root_verification.json`. Separate ordered
fibre replay certifies 136 roots at plus `k=11,ell=1` and 72 roots at
minus `k=10,ell=1`. Surviving roots remain in both origins; these partial
certificates add no mass or support-class exclusion.
The new mass-16 and mass-32 orthogonal-cell tests also apply here: each
of the two retained half-fibres contains at most two original labels,
so an anchored mass-32 cell bounds that half-fibre by two. Initial
tests at these same two origins still leave the first paired survivor
open. The independent checker replays the unchanged unpaired
certificates and makes no claim from the surviving paired models.

The mass-32 affine-hull condition now also has a separately checked
two-dimensional-singular-radical form. Its retained half-fibres each
contain two actual labels. Occupied half-fibres in one anchored mass-32
cell have equal size, at most two, total size at most four, and affine
projected support. Independent enumeration checks **550 hull patterns**
and **46,521 ordered-fibre norm patterns**, including 580 strict norm
improvements. A weight-64 intersection, or an anchored mass-32 cell,
forces the original coefficients in a flagged half to be at most one;
its square sum is therefore the half's mass. This tightens the omitted
radical-slice variance, rather than just bounding the half's mass.

`search_radical18_cell_norm.py` applies these norm caps to materialized
translated pairs. With `--global-slices`, it enumerates the original
four-entry square sums and uses the same exact variance in both its
lower and upper rows. The independent checker reconstructs **46,821
columns** across the ordinary and global-slice models at plus
`(k,ell,root)=(11,1,(4,-4,3,0))` and minus
`(10,1,(3,-3,4,0))`, and checks **74,340** discovery norm calculations
against ordered original coefficients. All these projections remain
undecided: `radical18_cell_norm_verification.json` records **zero new
root exclusions**. No histogram or numerical status is promoted to a
solution or certificate.

The five open dimension-18 support classes now have an explicit exact
mass refinement in `results/exact/dimension18_mass_branch_cover.json`.
It retains the original ILP and constant correction in each disjunct,
enumerates `m=128k-16` with `k=10,...,32` for the radical types and
`k=10,...,64` for the nondegenerate types, and attaches only independently
checked mass closures. `scripts/check_dimension18_mass_cover.py` verifies
every receipt and hash. It closes no full support class.

Restricted construction searches in `scripts/search_support18_orbits.py`
retain integer coefficients on odd-order quotient orbits and all radical
coordinates. Completed tests have no candidate; uncertified infeasibility
messages and time limits remain search provenance. Models with one fully
labelled anisotropic plane relax the imposed symmetry further. A future
nonconstant candidate would still require full expansion, the constant
correction, and two independent complete verifications.

## 5. Ground energies and why the proposed averaging shortcut fails

For a standard lattice involution with moved Heisenberg dimension `d_-`,
the oscillator contribution is `d_-/16`. The actual lowest weight is
that number plus a minimum momentum norm contribution in the appropriate
shifted fixed-lattice coset. A congruence for one momentum representative
does not compute that minimum. In particular:

* For standard fixed-point-free lattice inversion, `h_g=c/16` and the
  twisted ground space has dimension `2^(c/2)`.
* For general VOA automorphisms, there is no finite quantity called
  `dim V^g-fixed` that may simply replace the fixed Heisenberg dimension
  in this formula. The fixed VOA is infinite-dimensional; using `V_1^g`
  instead changes the statement and is not justified by modularity.
* Tensor spectators immediately disprove a universal lower bound
  `h_g>=c/16` for **every** nonidentity type-zero involution. In
  `V_E8^t`, an involution supported on one factor has `h_g=1/2`, however
  large `t` is. The BW32/E8 base has the same spectator test at charge 40.

For the rank-five `E8` seed every nonidentity element has `h_g=1/2`
and ground multiplicity 16. This follows directly by summing the 16
nonsingular projected characters in its row in (29). Thus in the rank
`5t` tensor example, an element supported on `m` factors has

\[
 h_g=m/2,\quad D_g=16^m,\quad
 \#\{g:\text{support size }m\}=\binom tm31^m. \tag{30}
\]

The ground multiplicity sum, including the identity, is therefore
`sum_g D_g=497^t`, while `|E|=32^t`. These are different exponential
quantities. They are not related by a scalar vacuum degeneracy identity.
The weighted identity `sum_g D_g 2^(-8h_g)=32^t` holds in this seed family;
no assertion of it for arbitrary actions is made.

In general the rigorous counting identity is only

\[
 [q^{h-c/24}]Z(g,0)=\sum_\chi[q^{h-c/24}]f_{g,\chi},
 \tag{31}
\]

with the appropriate lowest `h` for that row. The orbifold in (3) keeps
only the trivial charge projection in each row, not all its ground
states. Summing all unprojected ground degeneracies and equating it with
the orbifold vacuum or with `|E|` is invalid.

The modular equations and positive multiplicities alone also do not supply
a binary code of length `2c`. In a framed construction that length comes
from an actual Ising frame; triply even code bounds then explain `5/8`.
The sector label space `(A,Q)` has no such coordinate length attached to it.

## 6. Checks against the campaign's extremal examples

| Example | `c` | Attained `r` | Check made here |
|---|---:|---:|---|
| `E8^t` | `8t` | `5t` | Exact seed characters, tensor counts (30), and `t=1,...,8` arithmetic |
| Charge-24 seed cube | 24 | 15 | All 27 orbit values of the new normal form; exact polynomial covariance |
| Leech lattice inversion | 24 | cyclic subgroup | `h=3/2`, ground dimension 4096 from the standard inversion character |
| Leech-type rank-15 benchmark | 24 | 15 | Compatible with the uniform necessary bounds; no full new sector table computed |
| Rootless BW32 witness (K9) | 32 | 20 | Replayed all 16 projected-Gram anomaly conditions and checked saved rank data |
| BW32/E8 base (K18) | 40 | 25 | Read and hashed saved two-method, all-involution rank-25 verification |

The BW32 sign-image moved dimensions have counts `1,4,6,4,1` at
`0,8,16,24,32`. Their average is 16, not 32: most group elements are
not fixed-point-free on the Heisenberg space. The complete shifted
ground-energy histogram is not inferred from these anomaly certificates.
For pure full inversion on BW32 and the charge-40 base, the exact weights
are 2 and `5/2`, with ground dimensions `2^16` and `2^20` respectively.

All attaining parameters satisfy `8r=5c`. Corollary 1 is deliberately
reported as a weaker, generally slack bound. No non-tight candidate has
been promoted to a proof of the sharp inequality. No claimed necessary
new inequality is contradicted by an extremal example in these checks.

The latest earlier files are not completely synchronized: for example,
K20's RESULT.md contains later closures than its final_message.md. This
does not affect any proof here; none of those family exclusions is used
to infer a general modular theorem.

## 7. Integer searches and their limitations

`scripts/bootstrap_search.py` searches the exact polynomial modular
equations after imposing product orthogonal symmetry, including pairs
of minus-type summands, or product `GL(n,2)` symmetry on
`F_2^n + (F_2^n)^*`. It uses actual early character coefficients as
integer variables, nonnegativity through weight 12, and an exploratory
upper bound of `10^7` on those coefficients. It is not a proof of
unrestricted integer infeasibility.

The modular equations are row-reduced **over the rationals** before
passing them to HiGHS. This matters: the first unreduced numerical
formulation incorrectly reported the known seed cube infeasible because
of scaling. That formulation was corrected, and its results were replaced.
The corrected cube search returns a point satisfying every original
equation in exact arithmetic. Finite positivity checks do not alone
certify all-order positivity of an arbitrary solver point.

Corrected searches produced no candidate at `c=24,r=16` in the tested
orthogonal partitions `(5,5,6)`, `(4,6,6)`, `(4,4,4,4)`, `(1,5,5,5)`,
`(-8,-8)`, `(-5,-5,6)`, `(-6,-5,5)`, `(-4,-4,4,4)`, nor in the tested
GL partitions `(16)`, `(8,8)`, `(5,5,6)`. Minus signs mean minus-type
quadratic spaces, not negative dimensions. The tested charge-32 rank-21
partitions also produced no candidate. Except for Proposition 4, numerical
infeasibility has not been converted to exact certificates and is not used
in the theorems.

The unresolved sharp question is now concrete: does (5)–(6), with
individual integrality and the necessary positivity/VOA constraints,
force `r<=5c/8`? At charge 24, Theorem 3 gives its explicit Fourier
version. The listed symmetry searches do not decide it, and averaging
does not preserve integrality. A proof for all charges or a full positive
integral countermodel remains missing.

The current-round script `scripts/search_positive.py` first eliminates
the Fourier congruences exactly modulo a power of two, then searches the
remaining positive inequalities with HiGHS. It can also eliminate the
integer constant correction before optimization. The odd-order `(5,5,5)`
calibration recovers the genuine seed cube, with mass 1488, and checks its
equations exactly. Restricted rank-16 searches in the odd-order `(7,9)`,
`(-1,-5,-5,-5)`, and `(1,5,5,5)` orbit models have not supplied a positive
character vector. Solver infeasibility and time limits remain scoped to
their stated models; they are not unrestricted certificates.

`verify_search_calibration.py` now checks the known seed cube directly
against the current reduced congruences and every positive search
inequality, including an explicit integral constant correction. Its
record is `results/positive_search_calibration.json`. A short 15-second
rediscovery run timed out, so calibration is not inferred from an
optimizer returning a point on every run.

There is a separate necessary projection which retains integer **orbit
sums**, not integer orbit values. If `P_i=sum_(a in O_i) p(a)`, symmetry
of the full Fourier transform gives `sum_(a in O_i) Fp(a)=(K^T P)_i`.
Use the orbit sizes in every constant term. In the `(7,9)` model,
`P_3=8, P_81=24, P_187=16` and all other `P_i=0` satisfy the projected
integrality, nonnegativity of `p,v,z`, mass, and first negative **odd**
coefficient conditions exactly. They fail the vacuum positivity condition:
their `v(0)=6` is smaller than the necessary value 75. These sums do not
construct individual-label data, and the search has now been strengthened
to include the vacuum inequality. The precise earlier record is
`results/positive_p_sums_7_9_sufficient0.json`.

A stronger test now supplies a positive rational vector with **integral
orbit sums at every order**, in the original 27-orbit `(5,5,6)` orthogonal
model itself. Its integer `p` sums, ordered lexicographically by local
orbit types `0, singular nonzero, nonsingular`, are

```
[0,0,0,0,0,130,0,126,0,0,0,130,0,0,68348,32,66338,0,
 0,126,0,32,66338,0,0,0,60544]
```

Their mass is 262144 and `v(0)=16387`. The nonnegative integral `u,v,z`
sums are saved in `results/positive_integral_orbit_sums.json`; they obey
`z_sum>=2p_sum` and the vacuum inequality. The exact script
`verify_orbit_sum.py` checks both the `K^T` equations for sums and,
independently, the `K` equations for rational individual orbit values.
Thus all coefficients are nonnegative at every order and all orbit sums
are integers. An individual leading coefficient is `65/531216`, so this
is **not** an integral individual-label vector. It proves that retaining
only these integer orbit sums cannot rescue the original obstruction.

`scripts/search_c16.py` tests a second route: a positive charge-16,
rank-11 factor would tensor with the genuine seed to answer the rank-16
question here. Its calibrated rank-10 run reproduces the positive seed
square, with all five polynomial equations checked exactly. HiGHS
presolve incorrectly rejected that known point in an initial formulation;
presolve is disabled in both new search scripts, and corrected charge-16
runs replaced those initial records. No above-bound positive factor has
been found. A process RSS watchdog aborts new searches at 3.2 GB, leaving
headroom below the required 4 GB ceiling.

`scripts/search_c12.py` also tests minus-type charge-12 factors. At rank
eight their characters would be `R+2S1` at zero, `2S1` at nonzero singular
labels, and `p+16P` at nonsingular labels, where
`Fp=256p+2048e+8I0-24I1` and `p` is a nonnegative integer function.
The all-order positivity proof above would make the square an integral
positive charge-24 rank-16 vector. The known rank-six `(5,-1)` calibration
passes all four original polynomial equations. No rank-eight candidate
was found in the tested `(5,-3)`, `(3,-5)`, `(7,-1)`, or `(1,1,5,-1)`
models, nor in the 512-orbit model of seven independent anisotropic
planes and one hyperbolic plane, or the 256-orbit minus-eight norm torus.
The charge-24 `(-8,-8)` norm-torus model with full Frobenius symmetry
(1296 orbits) also gave no candidate. Full Frobenius here has even order
and is used only as a construction ansatz. These numerical searches do
not constitute unrestricted exclusions.

The incidence searches in `search_sparse_planes.py`,
`search_cyclic_planes.py`, and `search_plane_incidence.py` motivated the
exact proof in Section 4.6 and are now superseded by it within their
stated `C3^16` scope. Their time limits and infeasibility messages are
retained as search provenance, not proof certificates. The largest of
these runs used 2.85 GB peak RSS. Current construction tests break the
rotation symmetry of at least one anisotropic plane, using the
`--free-minus-planes` option of `search_positive.py`.
The tested one-free-plane models `(-9,-3,-3)` and `(7,-8)` reached their
time limits without a candidate; the latter used 3.04 GB peak RSS.
No infeasibility claim is made from these time limits.

The continuation adds `scripts/exact_positive_search.py`. Its new construction
models include `S16` acting by permutation of sixteen **individually oriented**
anisotropic planes (969 orbits), and products of symmetric groups on the even
subsets of 33 coordinates, with quadratic form `Q(S)=|S|/2 mod 2`. The latter
is a split 32-dimensional space. These are imposed symmetries, not reductions
valid for every solution. The driver eliminates the constant correction modulo
`N`, searches bounded integer `p`, and reconstructs a nonnegative integral `u`
if a candidate is found. It then checks the normal form and all seven original
equations with Python integers and rational numbers; its polynomial `S` matrix
is independently obtained by binomial expansion. The known rank-15 seed cube
passes this checker, including reconstruction of its constant correction.

SCIP 10.0.2 is installed locally under `K21/pydeps`. Its distributed wheel was
compiled **without exact solving support**; `enableExactSolving(True)` explicitly
fails. It is therefore used only for candidate discovery. Saved infeasibility
statuses under `results/exact/` are not proof certificates, and time limits are
not exclusions. The optional Z3 backend uses integer arithmetic, but its `unsat`
status also is not promoted to an independently checked certificate. Only a
congruence obstruction whose integer row combination is checked, or a candidate
passing the full exact verifier, is labelled exact by the driver.

`scripts/search_full_c12_factor.py` takes a separate construction route without
imposing an orbit symmetry on its factor. It retains all 65,536 labels of the
minus-type rank-8 charge-12 problem. Write its labels as `(g,h)` with
`Q(g,h)=g.h+g_0+h_0`, let `P(g,h)=p(g,h)`, and let `H` be the ordinary
`N`-point Walsh matrix. The factor equation is
`H P^T H = N P + 8N e + 8 I0 - 24 I1`. With `T=P H`, it is exactly

```
T(h,g)-T(g,h) = 8 delta(g,0)-8 delta(h,0)
                +16 (-1)^g_0 delta(h,g+e_0).
```

The script implements each row transform on its actual parity hyperplane,
using `N/2` inputs except for `g=e_0`, where all `N` inputs are allowed.
This reduces the rank-8 model to 263,424 bounded integer variables and about
264,451 linear constraints. These are individual-label Fourier auxiliary
variables, not orbit values.

There is legitimate symmetry breaking here: a symplectic Lagrangian has
`N/2` nonsingular points in the minus space, and the total `p` mass is
`8(N+1)`. Transitivity and double counting give average mass 8 on such
Lagrangians. One may therefore choose the row-zero Lagrangian to have mass
at most 8. Its stabilizer induces `AGL(r-1,2)` on the nonsingular affine
hyperplane, allowing successive maxima at a chosen affine basis. No
averaged multiplicity is assumed integral. Optional flags fixing that row
mass or imposing `p<=1` are **additional construction restrictions**.

The known rank-6 factor is fixed as a calibration point and satisfies every
constraint of the new model. Its full table passes both a butterfly Fourier
transform and independent dense integer Walsh multiplication, together with
all four original polynomial modular equations. The rank-8 runs have so far
timed out, including the compressed model (peak RSS below 1 GB in the
300-second runs). They are not infeasibility certificates. A positive rank-8
factor, if found, would give the requested rank-16 vector by tensor square;
excluding this factor alone would not settle unrestricted charge 24.

## 8. Reproduction and sources

All writes for this work are in K21. No GAP invocation was needed. Earlier
scripts and certificates are read-only inputs; Python bytecode writes are
disabled. Use exactly the requested environment:

```bash
source ~/miniforge3/etc/profile.d/conda.sh
conda activate instrMCPdev
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/verify_reduction.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/verify_uniform.py
```

The continuation's exact reduction checks and independent factor calibration are:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/verify_unrestricted_ilp.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/search_full_c12_factor.py --rank 6 --seconds 30 --calibration
```

The latest exact restricted certificate and the independent rooted-projection
checks can be replayed with:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/verify_rotated_plane_certificate.py --free 1
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/verify_rooted_projection.py
```

To regenerate the restricted certificate or repeat a necessary projection:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/certify_rotated_planes.py --free 1 --seconds 60
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/search_rooted_projection.py --subspace-rank 2 --maximum 1 --seconds 120
```

A bounded individual-label factor search, and a restricted construction search,
can be reproduced with:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/search_full_c12_factor.py --rank 8 --seconds 300
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/exact_positive_search.py --model tori --partition -9 -3 -3 --free-minus-planes 1 --seconds 300 --backend cp-sat
```

Both search scripts load the local solver packages from `K21/pydeps` and start
RSS guards before constructing their models. The continuation's largest recorded
peak is 2,022,359,040 bytes. All completed rank-16 construction runs and rank-8
factor searches remain without a verified candidate. Their time limits and
uncertified infeasibility messages have not been used to assert a decision.

An optional reproduction of the calibrated numerical search is:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/bootstrap_search.py --k 3 --partition 5 5 5 --seconds 30
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python scripts/bootstrap_search.py --k 3 --partition 5 5 6 --seconds 30
```

Exact outputs are in `results/reduction_verification.json` and
`results/uniform_verification.json`. They record imported-file hashes,
scope, Fourier cutoffs, and process peak RSS. The verification runs used
under 90 MB each; the final calibrated numerical searches used under
140 MB each. The charge-24 converse was also checked by direct Fourier
sums on 64 individually labelled sectors with a function that is not
orbit-constant. All-order claims are supported by the proofs and
identities above, not by extrapolating a finite coefficient test.

Sources read/reused:

* `../K2/K2_REPORT.tex`, modular constraints and rational eta-product obstruction.
* `../K3/K3_REPORT.tex`, the integral basis, `r<=c-3`, and charge-16 Fourier criterion;
  `../K3/scripts/series.py` and `full_sector.py` for read-only exact series helpers.
* K1–K20 final messages, available RESULT.md files, and the supplied Lean
  `B905L_STATUS.md` through Round 68, for campaign scope only.
* C. H. Lam and H. Shimakura, *Quadratic spaces and holomorphic framed
  vertex operator algebras of central charge 24*,
  [arXiv:1010.5303](https://arxiv.org/abs/1010.5303), especially Section 3.1,
  read from K3's saved source: the charge-eight seed and its three character types.
* J. van Ekeren, S. Möller and N. R. Scheithauer,
  *Construction and classification of holomorphic vertex operator algebras*,
  [arXiv:1507.08142](https://arxiv.org/abs/1507.08142), for the standard
  orbifold framework as already used by the campaign. No new literature
  claim or unseen theorem is used to close the open integral problem.
* K. Betsumiya and A. Munemasa, *On triply even binary codes*,
  [arXiv:1012.4134](https://arxiv.org/abs/1012.4134), Lemma 1, Theorem 29,
  and Table 2, read from `../K20/inputs/betsumiya_munemasa_triply_even.txt`.
  The maximum dimension 15 at length 48 is used only in the explicit
  `C3^16` incidence-code exclusion of Section 4.6.
* K9's saved rank-20 witness and K18's saved rank-25 verification, with
  the limited local replay scopes stated above.
