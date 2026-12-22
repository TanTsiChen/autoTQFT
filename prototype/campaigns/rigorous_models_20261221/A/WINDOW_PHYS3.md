# A265 and A266 · An explicit small-coupling window

**Round 15 quantitative addendum.** The numbering below refers to [FLAGSHIP_PHYS3.md](FLAGSHIP_PHYS3.md), left unchanged. With its Hamiltonians and the same convention \(4\mid L\), the following intervals suffice for all sufficiently large L at each fixed choice of parameters.
\[
 \boxed{\Lambda=2^{-300000}}
\]
| Card | Certified interval | Gap above state 15 in units of D |
|---|---|---|
| A265 | \(0<\lambda\le\Lambda\) | \(>\lambda^4/8000\) |
| A266 | \(0<\lambda\le\gamma\le\Lambda\) | \(>\lambda^2\gamma^2/8000\) |

At the upper endpoint for A265, or with both parameters at the upper endpoint for A266, the gap exceeds \(2^{-1200013}D\). The bound decreases toward zero with the coupling. This is a very small sufficient value, with no relevance as an engineering tolerance. It does not estimate the phase boundary. No explicit minimum L is claimed. The bandwidth is superpolynomial at fixed ratio as in the original theorem.

[Integer checks](scripts/phys4_bounds.py) · [Log](results/phys4_bounds.log). The script checks the budgets used below. The proof of what each budget covers is analytic. I use the explicit mass, seam, parity, return and purity estimates from §§1–4,8 of the original, in particular \(a_*=2^{-25}\), \(1/1000<\kappa<1/900\), \(c_L\ge1/4\), and a flat bandwidth at most \(24L^2(19/20)^L\) in slow units. The original [referee report](../REF6/REFEREE_A265.md) concerns the existential version only.

## 1. Conventions and budget

Use max distance on the base, cells including their outgoing links and northeast face. Enlarge supports to connected sets, and take
\[
 \|X\|_\eta=\sup_x\sum_{Y\ni x} e^{\eta |Y|}\|X_Y\|,\qquad
       \eta=2^{-32}.
\]
For a family of sources, size u at power q means that per centre the summed norms are at most u and radius-r approximation errors are bounded by \(u(1+r)^{-q}\). One can keep separate sources throughout. Use full radius conditional expectations for linear truncations, losing at most a factor two relative to best approximants. Assign an interaction to one of its cells. For localized commutators it is also convenient to sum the input norms with a factor \(|Y|\), which costs at most \(2^{33}\) when spending half of \(\eta\). Scalar shifts have no role in propagation.

Write \(\delta=\lambda\) for A265 and \(\delta=\gamma\) for A266. The estimates needed for (14)–(20) in the original can be taken as follows. Powers of two are deliberately rounded up.

| Quantity | Sufficient upper bound |
|---|---:|
| Fast correction \(D_f\) in D units, exponential strength and form coefficient against \(H_f\) | \(2^{10000}\lambda\) |
| Path I leading velocity, exponential strength including the factored swap probes | \(2^{10000}\delta^2\) |
| Path I other slow terms T | \(2^{150000}\delta^3\) |
| Path II leakage E | \(2^{150000}\lambda^{118}\) |
| Path I strength of H, path II strength of H | \(2^{40},\ 2^{40}\lambda^{-2}\) |
| Form cost for a size-u source family at radius power 30, either row of (10) | \(2^{10000}u\) plus a vanishing volume error |
| Final losses against \(C_0,n_G\), respectively | \(2^{240000}\delta^2,\ 2^{240000}\delta^3\) |

The fast estimates concern the commuting normal form. Norms of terms in it are taken before any basis change used just to describe passing tests.

## 2. Finite rotation with bounded denominators

Use one exponential \(\exp S\), \(S=\sum_{k=1}^{119}\lambda^k S_k\). This is a convenient quantitative variant of the successive rotations of §5. Omit the exactly commuting explicit Gauss term from this calculation. Each original coefficient of degree 0, 1 or 2 has strength at exponent zero below \(2^{20}\), support diameter at most 8, and can be grouped into individually invariant terms. For instance keep together both transmission ends and both swap channels. For \(H_f\) take the commuting onsite T terms and one group per face, including its four spin fields. Use their actual supports of diameter at most 2. There are fewer than 100 original rows per cell with absolute coefficient below 16 including any shifts, and a ball of radius 8 has 289 cells. Tags distinguishing local terms can be kept throughout. For A266 bound the **sum** of coefficient norms in \(\gamma\) at radius one.

At degree k compute the coefficient \(X_k\) of \(\exp(\operatorname{ad} S)H\) excluding \([S_k,H_f]\). Set \(S_k=\sum_{\omega\ne0}(X_k)_\omega/\omega\) using each summand's overlapping fast checks. The zero-frequency term remains. This has no skew change of low basis through degree two, since the first two S coefficients have zero P block and \(P S_1^2P\) is Hermitian. Hence the fourth coefficient on P is the symmetric-normalization one (4)–(6) even for a nonscalar second order. Invariance of the fast energy and inputs preserves the charges. All terms can be treated separately within invariant clusters.

**Range and counting.** Expand a coefficient as ordered rooted trees. A node carries an input of degree 0, 1 or 2 and its ordered children are the generators in the nested commutator on that input. The degree-zero nodes have at least two children, because the linear unknown was removed. There are at most k positive nodes and at most \(k-1\) zero nodes. Each nonzero commutator joins intersecting sets. Each frequency map adds at most 4 in diameter. Thus the total diameter is at most \(12(2k)\le2856\). Even with collars the size used in the coefficient estimates is below \(2^{30}\). All shapes and degree choices together cost at most \(2^{7(2k)}\), by the balanced-parenthesis encoding and three labels per node. The inverse factorials cost at most one.

**Frequencies.** With that size bound the overlapping local differences have the form \(a+b\sqrt5+c\sqrt{17}\), with integer coefficients of absolute value below \(2^{48}\). A face contributes four signed fields from \(1,\sqrt5,\sqrt{17}\), and a T check contributes a sign. There are fewer than \(2^{10}\) units of absolute coefficient per touched cell even counting each overlapping face separately. Common energy shifts cancel. Each nonzero difference has absolute value at least \(2^{-156}\) by its nonzero integer field norm and the other three conjugates of absolute value below \(2^{52}\). There are at most \(2^{150}\) different triples. A fixed-frequency compression has norm no larger than the input because its initial energy blocks and final blocks are separately orthogonal. The collar on the output increases the per-cell sum by at most \(2^{10}\). Thus each map, whether inverse or resonant, costs at most \(2^{340}\) at exponent zero. There is no division by a resonant frequency.

A commutator in this finite range costs at most \(4\cdot 2^{30}\) by counting intersections. Combining the node, map, shape and commutator costs gives \(2^{1024k}\) for either \(S_k\) or the resonant coefficient at exponent zero. At \(4\eta\) an extra factor four suffices. On the complex circle of radius \(2^{-1200}\) the norm of S is below \(2^{-170}\). Using the commutator estimate of §5 with total loss \(2\eta\) gives a geometric ratio bounded by \(4e\|S\|_{4\eta}/(2\eta)<1/2\) for the exponential series. The transformed interaction is bounded there by \(2^{26}\) at \(2\eta\). The Cauchy tail after degree 119 at \(\lambda\le\Lambda\) is at most \(2^{144027}\lambda^{120}\), yielding the stated E bound after division by \(\lambda^2\). Counting a commuting Gauss term separately is harmless.

**Low orders.** Through degree four the original tagged-cluster cancellation applies. For the form estimate each difference kills the zero space of the fast checks on its filled, collared box. This follows by extending a flat patch and using commutation with its overlapping fast energy, as in §5 of the original. In grouping a given tag use boxes about a tagged input. Each nonzero word already touches that input. Grouping therefore costs at most the number of centres in a ball of radius 8192 for an overlap bound. The explicit subtractions in (4)–(6) have strength below \(2^{100}\) before this enlargement. For instance \(\|L_e\|\le4\), the two-flip inverses have norm at most one, and for (4) only touching links or direct summands survive. With \(H_f\ge N_f\), even two such box enlargements and summing four degrees cost less than \(2^{200}\) on top of the fourth-degree budget. This gives \(2^{10000}\lambda\) for \(D_f\) and the leading-velocity bound in the table. For A266 the terms of degree four retained in T have at least \(\gamma^2\), since exactly one electric insertion cannot return. The degree-three compression vanishes by the syndrome test in §8. The higher commuting sum is bounded by summing \(4\cdot 2^{1024k}\lambda^{k-2}\) from k = 5 to 119. Together this is below \(2^{150000}\delta^3\), using \(\lambda^2\gamma^2+\lambda^3\le2\delta^3\). The velocity on I is then at most \(2^{11000}\delta^2\). Substitution in (17) and in the restored Hamiltonian gives the two H bounds in the table.

## 3. Cutoffs and disk cost

Use the step obtained by integrating the normalized bump \(b(x)=\exp[-1/(x(1-x))]\) on \((0,1)\), zero outside. Use the step on \([1/4,1/2]\) for g in §4.1. For the frequency filter h use one on \(|\omega|\le a_*/8\), decreasing to zero by \(a_*/4\). For either \(g(3\cos t)\) or h the derivative of order k has norm at most
\[
                  2^{80(k+1)}(k!)^2 .                              \tag{A}
\]
Indeed on the circle of radius \(d/2\), \(d=\min(x,1-x)\), the bump has modulus at most \(\exp[-1/(6d)]\), by the real parts of \(1/z\) and \(1/(1-z)\). Cauchy's estimate gives \(k!(2/d)^k e^{-1/(6d)}\le12^k(k!)^2\). The normalizing integral exceeds \(2^{-20}\) by its middle third. The rescaling costs at most \(2^{28k}\). In composition with the cosine expand the order-k Taylor coefficient using ordered positive compositions of k. There are at most \(2^k\), each product of inner Taylor coefficients is bounded by \(3^k\), and the outer \(j\)th derivative divided by \(j!\) loses at most one factorial. This gives (A). Integration by parts \(q+4\) times bounds the absolute moments with weight \((1+|t|)^q\), \(q\le128\), of **both** filter kernels by \(2^{20000}\). For the inverse kernel integrate the tail of the h kernel on each half-line, with its jump fixed by \(h(0)=1\). For \(|t|\le1\) one may bound that primitive directly by the absolute integral. The elementary upper budget for the moments is \(2^{80(q+5)+q+12}((q+4)!)^2\).

Here are explicit large-radius bounds for (11)–(13) in the original. With degree l at least \(2^{120}\), Chebyshev truncation has error at most \(2^{-2^{-46}\sqrt l}\). Sum the Fourier coefficient estimate from (A) with \(k=\lfloor 2^{-45}\sqrt l\rfloor\). The error is at most \(2^{83} l(2^{80} k^2/l)^k\), and the parenthesis is at most \(2^{-10}\). Propagation then bounds columns across distance d and flat-versus-curved column differences, when the fields agree to distance d, by \(2^{-2^{-48}\sqrt d}\) for \(d\ge 2^{200}\), taking degree \(\lfloor d/2\rfloor\). All these are operator or column norm estimates.

For the nested residual singular spaces the amplification on representing a unit vector is at most the product of \(1+2s^{100}\) over dyadic \(s\le r\). For \(d\ge\max(4r,2^{200})\) even multiplying the column tail by \(2^{110(2+\lfloor\log_2 d\rfloor)^2}\) leaves at most \(d^{-200}\). This follows already at dyadic exponents 200 and 201 and improves every two steps. Outside that ball sum the convolution, inside use the norm in the ball. Squaring and summing, the bound on the full sum of test failures, including the fixed number of pin, face and charge checks in radius \(10r\), is at most
\[
                    2^{500}(1+r)^2 C_i .
\]
For example the inner max-radius ball contributes at most twice its number of cells, and the tail has scalar row sum less than one after accounting for four real coordinates per cell.

At \(r\ge 2^{250}\) the disk compression error for a norm-one probe of radius \(r/2\) can be taken below \(r^{-90}\). The local gauge and dimer reductions of §4.2 are contractive, with collars of less than \(r/4\). There are fewer than \(2^{10}r^2\) coordinates in the enlarged disk. The joint-vacuum rotation in §4.3 uses annihilator errors at most \(2r^{-100}\) per column. Its angle costs less than 2, with two terms per column. The inner-column errors for the real frame are below \(r^{-150}\) from the flat projection tails. For the polar correction two frames differing by norm \(\epsilon\le1/16\) give an input matrix within \(3\epsilon\) of identity. Its polar factor is within \(6\epsilon\) by the singular-value bound. The skew log has norm at most twice this and rank at most twice the number of inner columns. Its Fock lift costs at most its trace norm. Thus even comparing both the tested and reference vectors the sum of errors is bounded by \(2^{30} r^4 r^{-100}<r^{-90}\). Fixed microscopic collars can equivalently be accommodated by first truncating to \(r/4\).

For a size-u family at power 30, centre first and use a fixed fractional disk, of dyadic radius between \(L/2048\) and \(L/1024\), on the exact kernel. Commutation with the indicated kernel gives norm on it at most \(2^{500}u L^{-30}\) by truncation. For a smaller dyadic r down to \(2^{250}\), a truncation to \(r/4\) can be symmetrized where needed with a bounded extra collar and norm error at most \(2^{100}u r^{-30}\). Apply the disk estimate to its squared norm operator. Taking the square root and adding the truncation errors gives norm on the passing subspace at most \(2^{510}u r^{-30}\). Start the telescope of §4.4 at \(2^{250}\), using the trivial \(2u\) on its initial complement. The increments have norm at most \(2^{515}u r^{-30}\), supported on the next test failure on both sides. The last residual is at most \(2^{900}u L^{-28}\) after summing the centres. With the preceding failure bound this costs less than \(2^{10000}u\) against \(C_i\) and a vanishing volume error. Multiplication by a charge in row zero is isometric and commutes with the tests. This establishes the disk entry of the table without tracking higher powers needed only for asymptotic width.

## 4. Locality budgets for the two flows

I spell out estimates for (15)–(18) to keep the small number independent of implicit Lieb–Robinson constants. For \(\|H\|_\eta\le2^{40}m,\ m\ge1\), the sum per site of \(|Y|e^{\eta\,\mathrm{diam}(Y)/2}\|H_Y\|\) is at most \(2^{74}m\). With H here or along a bounded time-dependent path, the commutator iteration for a source supported on X gives the bound against a norm-one observable at site y
\[
 2\|O\|\sum_{x\in X}\exp[-\eta d(x,y)/2+2^{76}m |t|].
\]
Indeed a chain of overlapping terms of length k gives a factor \((2|t|)^k/k!\), with a site of intersection summed at each step. Inserting the exponential distance factor costs at most the displayed weighted site sum per step. Taking successive Haar expectations on exterior sites bounds the localization error by the sum of the commutator bounds. For \(X\subset B(r/4)\) this costs at most \(2^{100}|X|\|O\|\exp[-2^{-34}r+2^{76}m|t|]\), by the geometric series on the square lattice.

For an input interaction with \(\|V\|_\eta\le u\) group by a site of support. Either filter has power-q size
\[
                      W=2^{50000}u m^q,\quad q=48,\ 96.              \tag{B}
\]
To see this, first discard inputs of radius greater than \(r/4\), costing \(u e^{-\eta r/4}\) before filtering. Up to time \(r/(2^{120}m)\) use the last exponential bound and sum the extra \(|X|\) at cost \(2^{33}\). Replacing \(e^{-2^{-36}r}\) by its power-q majorant costs at most \(2^{5000}\), by \(2^q 2^{36q}q!\) for \(r\ge1\). Beyond this time use the absolute moment bound from §3 multiplied by \(2^{121q}m^q\) for radius power q. Small radii use the absolute integral. This proves (B).

**Conjugation by the spectral flow.** Suppose W for the generator in (B) is at most \(2^{-5000}\). Telescope into integer-radius shells of norm bounded per centre by \(2^{q+2}W(1+r)^{-q}\). The simultaneous interaction sum on two sites at distance d is bounded by
\[
  2^{1000} W(1+d)^{-(q-4)}.
\]
Indeed the radius is at least \(d/2\), and at most \(9(1+r)^2\) choices of centre occur per radius. For the power \(q-4\) the convolution constant is at most \(2^{110}\), since one distance is at least half the total and the unrestricted sum of the other weight is below 32. The same chain estimate, now retaining the first interaction and summing the exponential series of rate at most \(2^{1111}W\), gives a bound \(2^{1100}W\) times that distance weight per input site for propagation to a disjoint site at time at most one. Truncating the probe to \(r/2\), paying at most \(9(1+r)^2\) input sites and summing outside r loses at most four further powers. Including the input truncation, a power-b probe with \(30\le b\le96\) comes out with power \(\min(b,q-8)\) and size increased by at most \(2^{2000}\). This also works for each of two successive flows. For later use, conjugating a power-96 family of size v changes it in **norm** by at most \(2^{2000}v W\) per centre. Integrate the commutator with the original probe, summing \(|X|\) over its telescoping shells against the one-site generator sum. This needs no estimate on the norm of a global extensive unitary minus the identity.

**Change of dynamics on I.** For H and \(H+\Delta H\) along I, \(m=1\). For an input interaction of strength u the difference of the two filtered families has norm per centre at most
\[
                    2^{40000}u\|\Delta H\|_\eta .
\]
In the Duhamel integral sum interactions touching the distance \(2^{120}(1+|t|)\) neighborhood of X by the trivial commutator estimate. For the rest sum the exponential single-chain estimate over sites in each interaction. The commutator sum is at most \(2^{300}|X|\|O\| \|\Delta H\|_\eta (1+|t|)^2\) on a local input. Integrate in time, use the third absolute moment and the input cardinality sum. This gives the stated bound. Neither dynamics is required to maintain the neutral separation for this comparison of kernels.

## 5. Substitution and gap

Apply these budgets on any bootstrap interval with all-positive separation at least \(a_*/2\). The filters transport the band and the pulled-back velocity sources preserve the initial positive band as in (15). The starting charge term commutes with the probes. For the leading part one can take out the charge factors as in (18), so the disk bound against \(C_0\) applies **after** subtracting the swap purity. With \(q=96\), the I generator has \(W\le2^{61000}\delta^2\). The unperturbed filtered leading part has size at most \(2^{60000}\delta^2\) with the factored terms counted separately. The other slow sources have filtered, pulled-back size below \(2^{210000}\delta^3\).

The difference between the pulled-back filtered leading part and its initial filtered value is bounded in norm by \(2^{150000}\delta^4\), by the change of dynamics and conjugation estimates. Separately its power-88 size is below \(2^{70000}\delta^2\). Conditional expectation gives a truncation difference bounded by twice the norm bound and by twice the radius bound. Taking their geometric mean gives power at least 30 with size below \(2^{120000}\delta^3\). The difference commutes with \(\Pi_+\) source by source. Thus its form cost and that of T use row +. This step protects the leading \(\delta^2\) electric coefficient even if the neutral form constant is much larger than \(\kappa\).

After restoring the fast terms the added form is nonnegative by \(2^{10000}\lambda+\lambda^2<1\). On II take \(m=\lambda^{-2}\) and q = 48. By (B) its generator and filtered sources have size at most \(2^{200000}\lambda^{118-96}=2^{200000}\lambda^{22}\). Both generators satisfy \(W<2^{-5000}\). After the two pullbacks the size at power 30 is below \(2^{210000}\lambda^{22}\), eligible for row +. Integrating over each unit interval and including §3 gives the last line of the table, with more than \(2^{10000}\) of slack as a multiplicative factor. All statements about sizes exclude only scalar shifts and terms vanishing as \(L\to\infty\) at fixed ratio.

Finally \(2^{240000}\delta^2<a_*/4\) and \(2^{240000}\delta^3<\kappa\delta^2/8\). The first inequality closes both neutral bootstraps after taking L large, using the upper and lower form bounds on the initial band. At the end of I the bare coefficient of \(n_G\), including the explicit charge penalty, is at least \(\kappa\delta^2/2\) by (20) or its half-mass counterpart in §8. The losses leave at least \(3\kappa\delta^2/8\) in the full problem, before vanishing tails. Also \(\kappa\delta^2<a_*\). Min-max on the complement and on the band leaves separation \(>\kappa\delta^2/8\) in slow units for all sufficiently large L. The constants are uniform along the original comparison paths. At each fixed ratio the same smooth kernels and tests admit arbitrarily high tail powers, which is only needed for the asymptotic width. Restoring \(D\lambda^2\) proves the displayed windows.
