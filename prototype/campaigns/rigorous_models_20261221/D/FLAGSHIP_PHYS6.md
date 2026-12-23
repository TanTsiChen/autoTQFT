# D222 · The S₃ double from four superconducting quartets

**Round 13.** A dimer of three active oscillator levels carries a ternary clock. Each of two additional four-level circuits carries two binary signs. A sign chooses whether a bond transfers parallel or opposite ternary shifts. Four shifts can return around a square precisely when the sign product is positive. Losing that resonance supplies the magnetic energy of the binary field. The two clock quadratures use the oscillator's own one- and two-photon matrix elements.

**Result.** For the autonomous finite-level Hamiltonian (1) on even square tori take
\[
 U>0,\qquad t_x=t=\lambda U,\quad t_y=\rho t,\quad
 1/2\le\rho\le 2,\qquad J=t_x^2t_y^2/U^3.
\]
There exists a size-independent \(\lambda_0>0\) uniform on this interval of ρ. At every fixed \(0<\lambda<\lambda_0\), for sufficiently large even L,
\[
 E_8-E_1=O_{\lambda,\rho}(U L^{-\infty}),\qquad
 \boxed{E_9-E_8>J.}
\]
The same conclusion holds under static exponentially local errors of strength at most \(U\lambda^5\) in a fixed interaction norm, after decreasing \(\lambda_0\) if needed. The error statement uses a norm on sums of terms incident to each site. The bound on width means for every inverse power, with its own constant.

The phase is **R1, K = 4, L1**, the ordinary nonchiral quantum double \(Z(\mathrm{Vec}_{S_3})\), rank 8, global FP dimension 36. Section 4 gives a local conversion of ground spaces including nontrivial torus holonomy. There is an exact microscopic conserved loop as well. I have no diagonalization within every loop sector. The [arithmetic result](#the-arithmetic-limit) explains the limitation encountered for Fibonacci. **No L2 or unconditional Pauli no-go** is claimed.

**Physical scope.** Four sites, dimensions 4,4,4,4. Seven pair products and three instances of one four-port Josephson interaction per primitive cell. Three signed strengths at ρ = 1, at most four throughout the interval. The physical assumption is that a fixed small perturbative ratio is permitted. I do not certify a moderate numerical ratio. This counts Hamiltonian strengths on the retained levels. The proposed analog simulator needs separately calibrated current pickups, gains and drive frequencies. It has 50 real AC entries on 36 distinct frequency values. A four-control limit on all raw electrical settings would exclude this implementation. The theorem concerns the ideal resonant Hamiltonian. It does not bound lab-frame heating, leakage or passive loading.

[Contact data](results/r13/cell.json) · [Tones](results/r13/tones.json) · [All returns](results/r13/paths.json) · [Independent check](results/r13/check.log) · [Local map](results/r13/map.log) · [Frozen category check](results/r13/verify.log) · [Prior art](NOVELTY_PHYS.md#round-13--non-pauli-superconducting-circuits)

## 1. Circuit Hamiltonian

![One cell, oscillator levels and the oriented face of the double](results/r13/cell.png)

The [vector drawing](results/r13/cell.svg) shows endpoint incidence. The lines depict coupled modes. A circuit schematic would additionally require the passive components described in §2.

At each site v of the square lattice put two Kerr oscillator quartets \(A_v,B_v\) in energy order 0,1,2,3 and two fluxonium quartets \(O_v,I_v\). The positive x and y bonds out of v run from \(A_v\) to \(B_{v+\hat\mu}\). O holds the two outgoing binary half-links. I holds the two incoming half-links. All four physical species have their own spectrum, repeated with the same translations. The same-cell AB pair and the two intercell AB pairs form a brick-wall honeycomb.

For the matter quartets write \(E_{ab}=|a\rangle\langle b|\), \(P_a=E_{aa}\), \(P_{01}=P_0+P_1\), \(L_{01}=E_{01}+E_{10}\), \(D=P_0-P_1\) and \(R=(-1)^n\). Take \(\omega=e^{2\pi i/3}\), \(d_x=1,d_y=\omega\), \(\eta_x=1,\eta_y=-1\). The two axes are
\[
 C_\mu=D+\sqrt2(d_\mu E_{20}+\bar d_\mu E_{02}),\qquad
 S_\mu=i\eta_\mu(\sqrt2 d_\mu E_{21}-E_{01})+\mathrm{h.c.}
\]
They vanish on 3. On levels 0,1,2 the first x axis is \(D+a^{\dagger 2}+a^2\) and the second is \(i(a^\dagger-a)\) with the projected oscillator ladder. Rephase level 2 and reverse the odd axis to get y. The relative phase is a primitive third root fixed by the ternary Weyl relation below. It is a drive phase. The two \(\sqrt2\)'s are the matrix elements \(\langle 2|a^\dagger|1\rangle\) and \(\langle2|a^{\dagger 2}|0\rangle\), with no independent irrational interaction ratio.

On a switch quartet write \(n=2b_x+b_y\). Use \(Z_\mu=(-1)^{b_\mu}\), \(F_\mu:b_\mu\mapsto b_\mu+1\pmod 2\), \(F=F_x F_y\). Thus R and \(Z_y\) have the same level profile. Define
\[
\begin{split}
 P_v&=P_{2,A_v}P_{2,B_v}
 +\tfrac12(P_{01,A_v}P_{01,B_v}+L_{01,A_v}L_{01,B_v}),\\
 G_v&=R_{A_v}R_{B_v}F_{O_v}F_{I_v},\\
 z_e&=Z_{O_v,\mu}Z_{I_w,\mu},\qquad
 M_e=F_{O_v,\mu}F_{I_w,\mu},\qquad e=(v,\mu,w=v+\hat\mu).
\end{split}
\]
The full Hamiltonian is
\[
\boxed{
\begin{aligned}
 H={}&U\sum_v(1-P_v)+U\sum_v(1-G_v)+U\sum_e(1-M_e)\\
     &-\sum_{e=(v,\mu,w)}\frac{t_\mu}{2}
       (C_{\mu,A_v} C_{\mu,B_w}+z_e S_{\mu,A_v} S_{\mu,B_w}).
\end{aligned}}\tag{1}
\]
There is a scalar \(4U\) per cell. A wrong dimer costs U even when both sites are on level 3. A wrong electric or midpoint eigenvalue costs 2U at zero hopping. The fourth level on matter makes parity a balanced four-level observable and is retained in all estimates. Its occupation commutes with (1). There is no preload of an entangled state or hard projection.

| Connection | Product strengths and ports | Physical source |
|---|---|---|
| A to B in cell | \(-U P_2P_2, -U P_{01}P_{01}/2, -U L_{01}L_{01}/2\) | Resolved level densities and a transverse 01 pair including the pair-creation sideband |
| O to I across each edge | \(-U F_\mu F_\mu\) | Two-transition exchange on each link end with the sum and difference tones |
| A to B across each edge | \(-t_\mu C_\mu C_\mu/2\) | Even current with a number shift and a two-photon transition |
| Four circuits in cell | \(-U R R F F\) | Two parity reads and two transition currents |
| Four circuits across each edge | \(-t_\mu Z_\mu Z_\mu S_\mu S_\mu/2\) | Two parity reads and two transition currents |

The last two rows are the same type even upon resolving a transition current into lines. Each has two balanced 2+2 diagonal ports and two off-diagonal ports, each the sum of two transition quadratures. There are four products of elementary transition quadratures per support, twelve per cell. No three-site interaction or constant terminal is needed. In particular the inversion in the electric term is traceless. This addresses the distinction in NOV 33. A literal three-level inversion has trace one and the traceless part fails D220. The sign-sensitive hopping has a kernel and the electric operator is invertible. They are different collected matrices, built from the same elementary parity-parity-transition-transition contacts. The ring criterion here counts this physical contact type.

All \(G_v,M_e\) commute with each other and with H. Indeed R preserves C, negates S, and negates \(L_{01}\). A single G reverses each incident z and flips both signs in the dimer exchange. A midpoint changes both ends of just one z. Each \(B_p=\prod_{e\in\partial p}z_e\) is also conserved. The local binary symmetries are exact. The non-Abelian order is an emergent statement.

## 2. How to drive the contacts

This section specifies a resonant analog circuit proposal. Take local transmon-like oscillators with the usual Kerr detunings for A and B, and anharmonic fluxonium-like oscillators for O and I. A weakly anharmonic circuit with a phase port also works for the switches. Use a separate spectrum for each of the four species. Work in the interaction picture of those spectra. Require the relevant signed sums of transitions to be distinct except for reversal or an unchanged diagonal factor. In the Kerr idealization a nonzero transition determines both its change of n and its change of n(n−1)/2, hence the ordered levels. No product in (1) uses two sites of the same species. Generic choices of the four pairs of oscillator and Kerr frequencies suffice for the finite resonance test. Additional resonances into discarded levels must be suppressed.

**Transverse and even axes.** Use a charge or inductive quadrature on each matter port. Keep 01 for the dimer flip, and 01 and 12 for the odd exchange axes, omitting 23. A quarter-period phase shift selects the momentum quadrature. For the even pair use the diagonal D and a two-photon 02 drive. The number-dependent Stark shifts and density couplings can be produced by a longitudinal Josephson current as described below. On the switches \(F_x\) uses 02 and 13, \(F_y\) uses 01 and 23, and F uses 03 and 12. The even and odd parts of a flux-biased junction give these even and odd transitions respectively. For example \(\cos(a+a^\dagger)\) has nonzero 02 and 13, and \(\sin(a+a^\dagger)\) has nonzero 01, 23, 03 and 12 before projection. A capacitive dipole alone misses 03 in the harmonic limit. Equalize the resolved switch gains. The carrier phases set the signs and the cube roots. The proposal requires no time ordering of simulated gates.

**Longitudinal currents.** Neither a bare \(n_i n_j\) nor a single undriven linear dipole gives a projector on an arbitrary level. Here is one ideal current synthesis with finitely many local pickups. For the untruncated oscillator phase \(q=a+a^\dagger\) put
\[
 f_j=e^{j/2}\cos(\sqrt j\,q),\qquad j=0,1,2,3.
\]
The projection is taken *after* evaluating the oscillator matrix elements. The diagonal of \(f_j\) on n is the Laguerre value \(L_n(j)=\sum_p \binom np(-j)^p/p!\), by normal ordering. The four columns have determinant one. A static bias gives column zero. Three distinct phase participations on weak Josephson pickups and a linear sum of the resulting currents give the others. A junction with a quarter-flux phase offset reads cosine through its sine current. The factor \(e^{j/2}\) is a calibration of its ground-state response. The following table gives the weights in these calibrated units.

| Diagonal | bias | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| \(P_2\) | −1 | 4 | −5 | 2 |
| \(P_{01}\) | 1 | −1 | 2 | −1 |
| D | −2/3 | 3 | −3 | 5/3 |
| \(Z_x\) | 1 | −2 | 4 | −2 |
| \(Z_y=R\) | −8/3 | 10 | −11 | 14/3 |

Other distinct positive sample arguments work with the corresponding inverse matrix. Thus no special irrational phase participation is required. At the oscillator point \(\langle 2|f_j|0\rangle=-j/\sqrt2\). The D pickup consequently supplies the 02 matrix element \(-\sqrt2\) automatically. Reverse its sign in the AC component. This ties the pair's two-photon normalization to its DC number profile. For a nonideal spectrum one needs a nonsingular measured diagonal map and nonvanishing, resolved transitions. Anharmonic changes to oscillator weights have to be compensated or bounded in the error norm. There is no claim that real fluxonium matrix elements obey the harmonic recursion exactly.

**Mixers.** Use linear pickup sums before the coupler. In units of phase, write the n terminal signals as \(u_j\) on distinct sites. A sign-balanced interferometer with n = 2 or 4 gives
\[
 \sum_{s_1=1,\,s_{j>1}=\pm1}
   \left(\prod_j s_j\right)\cos\left(\sum_j s_j u_j\right)
   =(-1)^{n/2}2^{n-1}\prod_j\sin u_j .
\]
Use opposite windings or a π offset and a common modulated Josephson energy. At small participation the leading term is the product of currents. The relative higher-power error is quadratic in participation for bounded compressed moments. The identity eliminates lower-support pieces in the mixer variables. Two diagonal and two transition inputs give the same four-current contact on each of the three supports. Pair products can also use tunable mutual inductance. The sign-balanced ideal layout would use 24 cosine branches for these three mixers, 14 for seven pair couplers if all are balanced, and up to three local cosine samples per circuit plus transverse ports, bias and gain lines. Those counts assume reusable isolated current sums. They do not include all components of a fabricated coupler. The seven rows with four or more AC tones use concurrent tones on a support.

**Comb prescription.** For each row of [cell.json](results/r13/cell.json) choose either its full diagonal part or an ordered transition at each site. Use a complex Fourier coefficient at the negative of the signed sum of the selected energy differences. Its product with the corresponding port responses must be the row coefficient times the indicated matrix elements. Include the conjugate for the reverse word. At DC count the coefficient once. A zero-frequency terminal reads its entire diagonal in one operation. There are no separately selectable diagonal entries at the same frequency. All required joint diagonals factor as in the row. The [frequency list](results/r13/tones.json) labels each real AC component by one representative of the reversal pair. Each conditional hopping and each G or M needs eight AC tones, each even hopping needs four plus DC, the dimer has two AC tones and two density products at DC. Thus 50 AC entries and four DC entries across the ten contacts. The 01-pair frequencies already occur in the conditional rows. There are 12 distinct AB and 24 distinct OI frequencies. At \(\rho\ne1\) multiply the two y hopping rows in the file by ρ.

**Calibrations of the same Hamiltonian.** [gains.json](results/r13/gains.json) gives every Fourier coefficient after removing the common mixer conversion factor. Multiply by the corresponding U or \(t_\mu\). An entry lists \((s,a,b)\) for every changing species. Use the displayed complex coefficient at minus the sum of \(E_{s,a}-E_{s,b}\) and its conjugate at the reverse frequency. For this table the L and S source is q, the even switch source is \(e^{1/2}\cos q\), the odd switch source is \(e^{1/2}\sin q\), and the other sources are the cosine sums above. Some bare switch drive gains contain \(\sqrt3\) from dividing out oscillator responses. What fixes equality of the resulting transition amplitudes is the switch translation algebra. A weighted flip of one bit has to square to one and act identically for both values of the other bit. The joint flip is the product of these translations.

**Shared drives.** All 50 AC entries factor into real waveforms on the individual species. With time \(\tau\), define \(p_{ab}=\exp[-i(E_a-E_b)\tau]\) at the indicated site and \(h(z)=z+\bar z\). Set \(r=-i(\omega-\bar\omega)=\sqrt3\). This signal can be obtained by subtracting two equal-gain copies with the two ternary phases and applying a quadrature rotation. The phases already enter the Weyl axes. No independently chosen irrational voltage ratio is needed in this prescription.

| Selected port | Real waveform |
|---|---|
| Purely diagonal | \(1\) |
| \(L_{01}\) | \(h(p_{10})\) |
| \(C_\mu\) | \(1-h(d_\mu p_{20})\) |
| \(S_\mu\) | \(h(i\eta_\mu(p_{10}+d_\mu p_{21}))\) |
| \(F_x\) | \(h(p_{20}+r p_{31}/2)\) |
| \(F_y\) | \(h(p_{10}+2r p_{32})\) |
| \(F\) | \(h(p_{21}-r p_{30})\) |

For each row multiply the waveforms, then multiply by the signed row strength in §1. Double this gain for \(G\) and \(M_x\). Indeed the two \(F\) ports each have a common inverse response \(\sqrt2\) and the two \(F_x\) ports each have \(-\sqrt2\). For example the two bare \(F_x\) entries at 20 and 31 are \(-1/\sqrt2,-2/\sqrt6\). All phase products use 18 single-site transition frequencies generated from ten adjacent gaps, two each on A,B and three each on O,I. In the ideal Kerr spectrum eight frequency parameters generate them. The 36 distinct sum and difference frequencies are still present at the mixers. Equal gains, phase coherence and the longitudinal response calibrations still matter.

**Identical transverse pickups on the three rings.** The [common sine prescription](results/r13/common.json) replaces q in the two conditional rings by the very same \(e^{1/2}\sin q\) used on both switch ports in G. The 10 and 21 matrix elements of this sine are \(1,1/\sqrt2\). Double the \(p_{21}\) coefficient in the \(S_\mu\) waveform and keep all other entries unchanged. This uses two longitudinal and two identical transverse pickup laws on every ring. Different pairs of lines are selected on matter and on switches. At the level of an individual transition product, all three contacts then have two balanced signs and two selected sine transitions. The [oscillator calculation](scripts/d13_pumps.py) checks 3,241 signed frequency vectors in this version, including the extra unwanted transitions. The [independent check](results/r13/check.log) expands the waveform products and matches all AC and DC coefficients in both tables. This comparison is made before summing different transitions into one Hermitian matrix.

[balanced.json](results/r13/balanced.json) instead sets those equalities at the pickup. The oscillator formulas for the signed ratios of the two real amplitudes, at squared participation u, are
\[
 \frac{c_{13}}{c_{02}}=\frac{3-u}{\sqrt3},\qquad
 \frac{s_{03}}{s_{12}}=-\frac{u}{\sqrt3(2-u)},\qquad
 \frac{s_{23}}{s_{01}}=\frac{3-3u+u^2/2}{\sqrt3}.
\]
Here c and s are the cosine and sine currents. Use \(u=3-\sqrt3\) for the first two and \(u=3-\sqrt{3+2\sqrt3}\) for the third. These solve the equal-magnitude equations for the same binary translations. The ratios are \(1,-1,1\). Normalize by the denominator response at each port and reverse the phase for 03. Then the magnitude of every Fourier coefficient in the table is the magnitude of its Hamiltonian row, in calibrated units. Both options require physical balancing. No symmetry of an arbitrary bare junction supplies this balancing. The [pump calculation](scripts/d13_pumps.py) derives the matrix elements by normal ordering and tests 2,541 signed frequency vectors including unwanted transitions on the retained levels. It assumes no accidental equality of independent species frequencies. In particular neither the diagonal R nor the C profile is assigned four different drive amplitudes at frequency zero.

**Boundary of the circuit claim.** This construction assumes resolved spectra, coherent linear readout of the local currents with negligible back-action, and an isolated flux-dependent mixer for each indicated product. These are substantial requirements. Simultaneous noncommuting pickups on one oscillator cannot in general be replaced by independent classical readings. Here the signals are operator ports of a Hamiltonian, used once per site in each product. A physical implementation needs small loading, compensation of local shifts, and an energy scale small compared with leakage, coupler-mode and unwanted sideband detunings. For example the sum of second-order off-resonant shifts, relative participation corrections times the row energies and residual static couplings incident on a site should lie within the local tolerance in §5. Resolution, coherence over times of order \(1/J\) and correction of time-dependent errors require a separate device calculation. A generic static transmon array does not give (1). The stability estimate is for a time-independent four-level model.

## 3. The square calculation

Use the following columns in physical energy order on A,
\[
 |0_c\rangle=|2\rangle,\qquad
 |1_c\rangle=(|0\rangle+|1\rangle)/\sqrt2,\qquad
 |2_c\rangle=(|0\rangle-|1\rangle)/\sqrt2 .
\]
On B interchange the last two clock columns. The unused column is level 3 up to phase. On active levels R is inversion, and on 3 it is −1. Now \(P_v\) is the projector onto \(|a,-a\rangle\), \(a\in\mathbb F_3\). In clock notation define
\[
 Z|j\rangle=\omega^j|j\rangle,\quad X|j\rangle=|j+1\rangle,\quad
 Y=\omega^2 X^{-1}Z^{-1},\qquad U_x=X,\quad U_y=Y .
\]
Here and below the operators X,Y,Z on matter in a bond are extended by zero on 3. In the A frame \(C_\mu=U_\mu+U_\mu^\dagger\), \(S_\mu=(U_\mu-U_\mu^\dagger)/i\). In the B frame S has the opposite sign. Inversion sends either U to its adjoint. This explains the centering phase on Y, which fixes D219. For \(s_e=z_e=\pm1\) the entire bond becomes
\[
 -t_\mu(T_e+T_e^\dagger),\qquad
 T_e=U_{\mu,A_v}\,U_{\mu,B_w}^{s_e}.                         \tag{2}
\]
A negative power here means adjoint on the active space, zero on the unused level. The untwisted bond preserves neither dimer separately. In the original levels it is the sum of the pair and ring in (1).

The electric terms commute with the full exchange on each edge, including its two parts together. One may expand first against \(Q_d=\sum(1-P_v)\), at fixed signs, and restore the commuting electric energies without changing any denominators. Equivalently use \(Q=Q_d+\sum(1-G_v)+\sum(1-M_e)\) in units U. From an electric vacuum a nonzero matrix element of a complete bond stays in that vacuum. Diagonal sign data are representatives for calculating the covariant matrix, not a simultaneous eigenbasis with G.

Number the corners of a square counterclockwise from the southwest as 0,1,2,3. Its bonds run \(0\to1,1\to2,3\to2,0\to3\) in order. Let \(b_p=(1+B_p)/2\). If \(b_p=1\) choose \(g_i=\pm1\) with \(s_{ij}=g_i g_j\) on its four sides. On the low trits labelled by a at each dimer put
\[
 W_p(g)=(Z_0^{-1})^{g_0}Y_1^{g_1}Z_2^{g_2}(Y_3^{-1})^{g_3}.
\]
The other choice gives its adjoint. Define \(L_p=b_p(W_p+W_p^\dagger)\) by zero on the other half of the switch words. This operator commutes with all G and M. Its orientation sum is essential.

**Return rules.** The defect coordinate is the sum of the two labels on each dimer mod 3. A forward x hop changes the two sums by \((1,s_e)\), a forward y hop by \((-1,-s_e)\). A reverse hop negates these. An uncompensated edge at a leaf cannot return. Thus a tree return through degree four is a repeated edge, or two cancelling pairs. A repeated edge at degree three can wind three times. A cycle first fits at length four. Propagating the nonzero sign of its first shift around the cycle requires \(k=B_pk\) mod 3. At \(B_p=-1\) there is no return. At \(B_p=+1\) invert both clocks at every negative frame to remove all four signs. This tree argument includes both straight continuations that an isolated square omits.

In units U, put \(R_0=Q_d^+\), P the aligned projector, and V the signed hopping perturbation with its factors of \(t_\mu/U\). The first order is zero. The next terms are
\[
 -PVR_0VP,\quad PVR_0VR_0VP,\quad
 -PVR_0VR_0VR_0VP+
 \tfrac12\{PVR_0^2VP,PVR_0VP\}.
\]
Here \(PVR_0VP\) and \(PVR_0^2VP\) are scalar on P. Thus there is no gauge ambiguity of a near-identity change of the low basis through degree four. Every ordered pair of edge labels adds \(+1/2\) in the fold after stripping the two squared couplings. For the other paths multiply the three inverse costs and take a minus sign. Each intermediate cost is the count of nonzero defect coordinates. The following coefficients include the fold, with the hop strengths and inverse powers of U removed.

| History | Degree | Coefficient | Count per cell |
|---|---:|---:|---:|
| One edge | 2 | −1 | 2 |
| One edge | 3 | −1/2 | 2 |
| One edge | 4 | 1/4 | 2 |
| Two edges touching the same physical clock | 4 | 7/12 | 2 |
| Two edges on different clocks of a common dimer | 4 | −2/3 | 4 |
| Disjoint edges | 4 | 0 | disconnected |
| Four distinct sides | 4 | \(-L_p\) | 1 |

For a reproducible scalar calculation let \((x,z,r)\) stand for \(\omega^r X^x Z^z\) at a site. Prepending \((u,v,w)\) adds \((u,v,w+vx)\). Use \((h,0,0)\) on x and \((-h,-h,2)\) on y, with \(h=\pm1\) and the target h multiplied by the switch sign. Keep an intermediate word only if the defect count is positive. At the last step keep only defect count zero and substitute \(x=x_A,\ z=z_A-z_B\). Sum the resulting phases modulo \(1+\omega+\omega^2\). This recursion gives the table in [d13_square.py](scripts/d13_square.py). For example two different edges give the fold 1. For cancelling directions on distinct ends, the 16 nonfolded words have cost 2 on the first and third visits. Both external leaves are excited in the middle. Eight words cost 2 there and eight cost 3, giving \(1-8/8-8/12=-2/3\). On the same end the crossed orders carry \(\omega,\bar\omega\), leaving \(1-(8/8+8/12)/4=7/12\).

For the oriented all-positive circulation on input \((a,b,c,d)\) the output is \((a,b-1,c,d+1)\), with W phase \(\omega^{1-a-b+c+d}\). Relative to W the 24 phases sum to 6. The eight paths that take opposite sides first sum to −4. The first and last costs are 2. The middle cost is 4 for those eight and 2 otherwise. The coefficient is \(-10/8+4/16=-1\). Reversing the circulation gives the adjoint.

**Smallest cluster.** For four open sides, writing \(x=t_x,y=t_y\), the aligned block through degree four, before adding the commuting electric terms, is
\[
 -\frac{2(x^2+y^2)}U-\frac{x^3+y^3}{U^2}
 +\frac{(x^4+y^4)/2-x^2y^2/6}{U^3}-J L_p.                  \tag{3}
\]
Thus at x = y = t the scalar at fourth order is \(5t^4/(6U^3)\). The nonzero matrix elements, including phases on negative switches, are encoded as \(\mathbb Q[\omega]\) monomials in [paths.json](results/r13/paths.json). The [independent reader](scripts/check_d13.py) starts with the physical ports, changes the columns and iterates the Bloch wave operator \(\Omega_0=P\),
\[
 K_n=PV\Omega_{n-1},\qquad
 \Omega_n=-R_0(V\Omega_{n-1}-\sum_{i=1}^{n-1}\Omega_{n-i} K_i).
\]
It does not read the path data. At each of \(y/x=0,1,-1,2,-2\) it checks all \(16\cdot81\) input columns. Every coefficient at order n is homogeneous of degree n in x,y, so the five exact evaluations determine each polynomial through degree four. The 216 straight columns also include the fold. At equal hops the fourth-order scalar on a straight two-edge cluster is \(1/2-2/3=-1/6\).

**Bulk.** With \(N=L^2\), before projection onto electric charges zero, the full dimer compression is
\[
\begin{aligned}
 H_{\rm eff}^{[4]}={}&U\sum_v(1-G_v)+U\sum_e(1-M_e)+N c-J\sum_p L_p,\\
 c={}&-\frac{x^2+y^2}{U}-\frac{x^3+y^3}{2U^2}
       -\frac{5(x^4+y^4)+2x^2y^2}{12U^3}.                       \tag{4}
\end{aligned}
\]
At equal hops the three scalar densities are \(-2t^2/U,-t^3/U^2,-t^4/U^3\). These are local expansion identities. Their use for the entire lattice requires the stability argument.

### A microscopic loop

There is an exact integral before the expansion. On an active flat square in its positive frame use
\[
 \widetilde W_p=
 Z_{A0}^{-1}
 (X_{A1}^{-1}Y_{B1}^{-1})
 Z_{B2}^{-1}
 (Y_{A3}^{-1}X_{B3}^{-1}).
\]
Transport by g on each dimer as above. Multiply \(\widetilde W_p(g)+\widetilde W_p(g)^\dagger\) by \(b_p\) and the eight active-level projectors. This entire Hermitian operator commutes with (1). At each dimer the two shift exponents sum to zero. At an external bond the common axes commute. On an internal bond the two commutation exponents cancel. In the positive frame, two neighboring squares sharing an edge also have cancelling exponents and diagonally touching squares have zero total exponent on the common dimer. A frame exists on their union whenever both are flat. An inversion of the starting frame replaces the word by its adjoint. The guards commute with all bonds, so these statements also give pairwise commuting conserved observables on the full space. The [local pairing test](results/r13/map.log) checks the exterior bonds with either sign, all compatible neighboring frames and the compression, which is \(L_p\). The conserved loop detects a charge up to inversion. It gives no free-particle solution of the remaining clock dynamics.

## 4. A local equivalence to the untwisted double

Use the following **reference** on the original full tensor product. In (4) shift the minimum of each square to zero. With \(D_p=\prod_{v\in p}P_v\), set
\[
 K=\sum_p D_p\left[2(1-b_p)+3 b_p
 \left(1-\frac{1+W_p+W_p^\dagger}{3}\right)\right],
 \qquad \mathcal C=2Q+K.                                      \tag{5}
\]
In the second term evaluate W only on aligned, binary-flat squares. A bracket multiplied by a failed guard is zero. The bracket is \(2-L_p\) on an aligned square. The eigenvalues are 0 and 3 for a closing square and 2 for a nonclosing one. No flux penalty has been added to (1). One can equivalently use the compression of the microscopic integral. All summands of (5) are commuting positive integer multiples of projectors by the frame argument and \(W^3=1\). The local and global gaps of this reference are at least 2 whenever a positive eigenvalue exists.

### From two half-links to one connection

Impose the dimer, midpoint and flatness tests locally. Decoding the two signs on a link by XOR retains their product and puts the other bit in the equal superposition because \(M_e=1\). Each \(G_v\) now inverts its trit and flips the four incident signs. The extra midpoint flip at one end acts trivially on that superposition. The dimer decoding is local since the aligned states are three orthogonal columns. Extra levels may be retained as unused states. The following isometries on the constrained space extend to bounded-depth unitaries with product ancillas.

Color the squares by the parity of the lower left corner. Their odd centers form the vertices of a rotated square graph. The original dimer locations are its edges. An even square gives a face. On each logical trit take
\[
 (Z^{-1},Y)\ \longmapsto\
 \begin{cases}
  (Z,X)&\text{at an even dimer},\\
  (X^{-1},Z)&\text{at an odd dimer}.
 \end{cases}
\]
Each pair has the same Weyl commutator \(\omega\) and cube identity. Its irreducible representation is unique by diagonalizing the first generator and cycling its three eigenspaces. The image of inversion agrees with the new inversion up to a scalar by irreducibility. Trace one fixes the scalar. Thus on a positive patch W is the oriented Z product with powers \(+,+,-,-\) at even faces and the oriented X product with powers \(-,+,+,-\) at odd centers. Orient a rotated edge out of the center that assigns it a positive X power. Counterclockwise face traversal agrees with the first two orientations and opposes the last two. Negative signs insert the factors \(g_j\) in these powers.

### From medial signs to S₃ links

Each sign belongs to exactly one odd square. For the four edge sites e surrounding an odd center o write
\[
 s_{ee'}=\ell_{o,e}\ell_{o,e'},\qquad \ell_{o,e}\in\{+1,-1\}
\]
on consecutive edges. This is possible iff their product around o is positive. There are two choices, related by the simultaneous change of all four signs. Add a product \(|+\rangle\) at each o to supply that choice, use the first three links and the new bit as four coordinates for the spokes, and save the product as a fixed bit. The fourth equation follows by flatness. The new local invariance flips all four spokes at o. All such blocks on the sign qubits are disjoint.

On an edge \(e:o\to o'\) put \(r=\ell_{o,e}\), \(h=\ell_{o',e}\) and let a denote the trit in the new computational basis. Make the reversible change
\[
 (a,r,h)\ \longmapsto\ (u_e,r),\qquad
 u_e=(r a,rh)\in\mathbb F_3\rtimes\{\pm1\},\qquad
 (m,b)(n,c)=(m+bn,bc).                                       \tag{6}
\]
This is a coordinate description of a six-element group on one trit and one bit in the proof. No six-level microscopic circuit is used. The transformed checks on the flat manifold have the following actions.

* \(G_e\) at the original dimer simultaneously negates a,r,h. It flips only the spare r, which is therefore in \(|+\rangle\).
* The new spoke flip at o acts by left multiplication by \((0,-1)\) at outgoing links and right multiplication by its inverse at incoming links, up to spare flips. The choice of g in the odd-square word can be the spokes at o. This word shifts outgoing a by r and incoming a by \(-h\). It is precisely left multiplication by \((1,+1)\) and right multiplication by its inverse respectively. Either orientation gives the same invariant space. The two generators impose invariance under all of \(S_3\).
* The even binary face equation is \(\prod b_e=+1\) for \(u_e=(m_e,b_e)\). Traverse the four oriented links, inverting group elements on reversed edges. The translation component is the signed sum of the four a's with the signs transported along the face, up to a common sign. Indeed a forward contribution is r times a times the preceding binary product. A backwards contribution is \(-h\) times a times that product. Passing between successive sectors of the face multiplies the frame by the product of the two meeting spokes, exactly the old sign. Thus the even W condition sets this translation component to zero. The two equations together say the ordered product is the identity.

These are permutation changes, linear Fourier changes on individual trits and equal superpositions, with no location-dependent orbit phase. They are reversible on every allowed configuration including nontrivial periods. The result is the entire common kernel of the untwisted Kitaev double projectors with product ancillas. A change of coordinates on a locally constrained subspace can be implemented by computing the new coordinates in fresh registers and erasing the old by the inverse formulas. Each formula here has bounded range and bounded overlap. A finite coloring suffices. After extension, both positive reference parents have the same kernel and size-independent lower bounds on its orthogonal complement. Their convex interpolation is uniformly gapped. This proves phase equivalence without inferring a twist from torus counts.

The [independent map test](scripts/check_d13_map.py) checks both endpoint actions, oriented incidence, all 20,736 edge-and-spoke inputs on a face and every holonomy. There are 3,456 per group element. There are eight simultaneous conjugacy orbits of commuting pairs on the torus. Equivalently the identity, transposition and nonidentity rotation classes have centralizers \(S_3,C_2,C_3\) giving dimensions \((1,1,2),(3,3),(2,2,2)\). Their squares sum to 36. The braided category follows from the local equivalence and [Kitaev's ribbon construction](../NOV/refs/quant-ph_9707021.txt). I replayed the frozen verifier on [C225's full data](../C/results/r14/ds3.spec.json) constructed from the ordinary center [in the graded basis](../C/scripts/r14_double.py). [PROVED, NFR](results/r13/verify.log) covers 116 fusion triples, 2,623 supplied F coefficients and 101 supplied R coefficients. This is a consistency check on a known presentation. It is separate from the physical derivation.

### Disks and the stability hypotheses

Let \(P_B\) enforce all reference terms supported in a box B, \(\Pi\) the global kernel projector. If O has support in a disk inside B, with a collar and room to fill its contractible loops, then
\[
 P_B O P_B=c_O P_B,\qquad \|O P_B\|=\|O\Pi\|.                  \tag{7}
\]
A constant enlargement of boxes suffices up to a small fixed fraction of L. Indeed on the interior, all guards needed in (5) hold. The preceding local circuits turn the local vacuum into a state satisfying every interior double and product test, with a constant collar lost. This uses only local equations. In particular one need not solve the exterior holonomy to do the conversion.

For the double, evaluate between flat edge configurations. A matrix element of a disk operator fixes every edge outside the disk. Two flat configurations there differing only inside are related by a unique interior change of vertex frames after fixing the exterior frame. To see this, integrate both configurations on a larger simply connected patch from the same exterior basepoint. Their potentials agree on the connected exterior collar. Expand the surviving matrix elements as interior gauge translations times diagonal functions of local labels, grouping by the unique change. Flatness and equal outside links make this decomposition independent of the far exterior. The translations drop out between invariant states. Average the remaining diagonal functions over independent changes of all frames in their support, including a boundary layer. This gives a constant since every local flat pattern is a gradient. The argument applies to arbitrary local vacuum states, including entanglement with the exterior. Since a global vacuum exists the scalar agrees with global compression. Apply it to \(O^\dagger O\) for the norm identity. This proves the local indistinguishability and local-to-global support properties used in the stability estimate.

## 5. Stability on the full tensor product

Here are the details of the scale argument. I use local Schrieffer–Wolff rotations as in [Bravyi–DiVincenzo–Loss](https://arxiv.org/abs/1105.0675) and the commuting-projector stability method of [Bravyi–Hastings–Michalakis](https://arxiv.org/abs/1001.0344), in the [short-proof](https://arxiv.org/abs/1001.4363) spectral-flow form. This is the two-scale argument in [D144 §5](FLAGSHIP_PHYS.md#5-uniform-stability-at-small-fixed-ratio) with fourth-order scale, full electric energy and the preceding disk proof. A direct application with t divided by J would not be small. I give the estimates to specify where uniformity in size enters.

Divide by U. Write \(\delta=J/U=\rho^2\lambda^4\). Use a fixed positive exponent in the interaction norm
\[
 \|V\|_\kappa=\sup_i\sum_{S\ni i}e^{\kappa |S|}\|V_S\|,
\]
with S connected enlargements of supports on the finite-degree lattice of cells. The error statement in the opening uses any one fixed such norm, with a threshold \(\lambda_0\) allowed to depend on its exponent. Constants below are independent of volume and uniform on the stated compact ρ interval. The unperturbed Q is a sum of commuting nonnegative bounded local integer spectra. Finite local dimension, bounded range, bounded incidence and the two-dimensional ball growth bounds hold uniformly.

**Local return expansion.** Decompose a term V into \(V_m\) by Fourier expansion of \(e^{i\theta Q} V e^{-i\theta Q}\) with modes \(e^{im\theta}\). Define \({\cal D}V=V_0\) and \({\cal I}V=\sum_{m\ne0}V_m/m\). These are bounded termwise maps with one fixed collar because the terms of Q commute and the second Fourier kernel is a bounded sawtooth. For Hermitian V the latter generator is anti-Hermitian, with \([{\cal I}V,Q]={\cal D}V-V\). Successively rotate away the nonconserving coefficient at degrees one through four. This gives, up to the scalar in (4) shifted by \(-2NJ\) in physical units,
\[
 Q+\delta K+W+R_5,\qquad [W,Q]=0,\quad
 \pm W\le b\lambda Q,\qquad \|R_5\|_{\kappa'}=O(\lambda^5).    \tag{8}
\]

For the relative bound, use independent formal strengths per **complete** bond, with the even pair and its odd ring tied together. Each commutes with every electric term and midpoint. Consequently the Fourier steps on it use only \(Q_d\) and preserve each electric symmetry. The same holds inductively for their commutators. A coefficient grouped by a connected multiset of at most four bonds has support on a bounded patch. In the local dimer vacuum of that patch its compression is precisely the corresponding multivariate coefficient of §3. One can set all other couplings to zero and do the finite patch expansion. Low-space rotation freedom cannot change the scalar lower orders. Subtract the local scalars and the contribution of the guarded K there. Each difference still commutes with the dimer count of the patch, so vanishing compression implies annihilation on both sides of its dimer vacuum. Bound its absolute form by its norm times the sum of the patch dimer defects. Bounded overlap gives the bound in (8). This argument avoids any assumption of a uniform separation between the *entire* unperturbed code band and all states with an excited dimer once the system is large.

For locality of the remainder, collars cost fixed factors in the exponent. Commutators cost at most \(4/(\kappa-\kappa')\) times the two norms at \(\kappa>\kappa'\), by summing at an intersection site. Splitting an exponent loss evenly among n nested commutators costs \(n^n\) times an exponential, absorbed by the Lie series factorial for small generator. Fixed-order Taylor subtraction in a smaller exponent gives (8). A static perturbation of initial norm at most \(\lambda^5\) stays of this order under these near-identity rotations and is included in \(R_5\), without any symmetry assumption.

**Separate the error.** For any fixed \(p>5\), a further bounded number of small rotations gives
\[
 Q+\delta K+W+T+E,\qquad [Q,T]=0,\quad
 \|T\|_{\rm loc}=O(\lambda^5),\quad \|E\|_{\rm loc}=O(\lambda^p). \tag{9}
\]
Here and below the norm uses a possibly smaller strictly positive exponent. Indeed in \(Q+D'+B\) with D' conserving, strength \(O(\lambda)\), and B of strength \(\eta=O(\lambda^5)\), conjugate by \(\exp({\cal I}B)\). Add \({\cal D}B\) to D'. The next error has strength at most \(c\eta(\lambda+\eta)\), using the first commutator identity before bounding higher commutators. Iterate for the fixed p. This is a bound on an arbitrary weak remainder. No interaction is generated for the design above degree four. We use \(p=256\) only in this bound.

**Two comparisons.** First add \(Y=T/\delta\), of strength \(O(\lambda)\), to \(\mathcal C=2Q+K\). By (7), the commuting reference has local topological order on boxes up to a fixed fraction of L. All its projector strengths are bounded integers, with a uniform local gap. The spectral-flow estimate below gives a unitary \(U_1\) commuting with Q that puts the exact band back on \(\Pi\), with
\[
 U_1^\dagger(\mathcal C+Y)U_1
  =\mathcal C+cI+B_1+E_1,\qquad
 \pm B_1\le O(\lambda)\mathcal C,\quad \|E_1\|=O(\lambda L^{-20}).
\]
All terms of the flow generator can be taken to preserve the global charge Q in sum since both Hamiltonian and source commute with Q. Now add, in the original frame,
\[
 (\delta^{-1}-2)Q+W/\delta\ \ge\
 \big[(1-b\lambda)/\delta-2\big]Q\ \ge 0 .                    \tag{10}
\]
It annihilates the entire \(Q=0\) sector. Therefore it can be turned on linearly without lowering the complement or changing the band. The new Hamiltonian is (9) divided by δ with only \(E/\delta\) missing. Finally turn on that last term by the second spectral flow. In its initial frame use \(U_1\) to return to the \(\Pi\) frame. Keep (10) as a positive term that kills \(\Pi\).

**Flow estimate and gap bootstrap.** For either varying Hamiltonian \(H_s=H_*+sV\) in normalized units, start on the interval with gap at least one to the selected band. Use a real even smooth frequency filter f equal to one near zero, supported in \((-1,1)\). With \(A_s={\rm ad}_{H_s}\), use
\[
 U'_s=-i[(1-f(A_s))/(i A_s)](V)\,U_s,\qquad
 (U_s^\dagger H_s U_s)'=U_s^\dagger f(A_s)(V)U_s .
\]
The quotient at zero is zero. In an eigenbasis these identities and transport of the spectral subspace follow by taking matrix elements. The time kernels have all absolute moments finite, using the primitive of the delta minus the smooth filter kernel for the generator. Each individually filtered local source has no matrix elements between the band and its complement.

Here are sufficient bounds, also for the fast path. If the interaction strengths of \(H_s,V\) are bounded by \(M\ge1,j\), respectively, the Lieb–Robinson velocity is at most \(cM\). Group V by centers. Either filter on one center can be approximated in radius r with error at most
\[
 c_{48}j(1+M)^{48}(1+r)^{-48}.
\]
Truncate the source at \(r/4\), use the exponential light-cone bound and conditional expectation inside the ball up to times \(r/(c'M)\), then the 48th time moment. The support-size factors at short times are absorbed by exponential decay. Write \(\epsilon=c'_{48}j(1+M)^{48}\). Shells of the generator have a two-site interaction bound \(O(\epsilon)(1+d)^{-44}\) by counting centers and summing radii. This power is summable and convolution stable in two dimensions by the triangle inequality. The power-law Lieb–Robinson bound for unit flow time therefore preserves approximability with error \(O(\epsilon)(1+r)^{-30}\) for \(\epsilon\le1\), including the earlier conjugation by \(U_1\). In detail the outside-site sum costs two powers and the initial ball volume at most another two per conjugation.

In the transported \(\Pi\) frame each filtered center X commutes with \(\Pi\). Truncate at a fixed small fraction of L. By (7) its compression is scalar up to \(O(\epsilon L^{-30})\). Subtract that scalar. For any smaller centered truncation \(X_r\), including the subtraction, (7) gives
\[
 \|X_r P_{B(r)}\|=\|X_r\Pi\|\le O(\epsilon)(1+r)^{-30}.
\]
Replace \(X_r\) by \((1-P_{B(r)})X_r(1-P_{B(r)})\) with the same order error. Telescope these approximants on nested boxes. The differences kill the larger local vacuum. Bound their absolute quadratic forms by their norms times the sum of reference terms in that box. Overlap at each range costs \(O((1+r)^2)\). Summing and integrating gives a form bounded by \(O(\epsilon)\mathcal C\), plus scalar and full norm tail \(O(\epsilon L^{-20})\). On the first path \(M=O(1), j=O(\lambda)\). On the last, \(M=O(\lambda^{-4}), j=O(\lambda^{252})\), giving \(\epsilon=O(\lambda^{60})\). Thus the normalized gap along both paths stays at least \(2-O(\lambda)-O(\lambda L^{-20})>1\) for sufficiently small fixed λ and large L. Continuity closes the temporary gap assumption. At fixed λ arbitrary higher moments work for tails, using the already bounded generator strength at the lower moment and finite constants for higher moments. Equivalently propagate with the higher power-law bound for finite time at this fixed λ. This gives the stated superpolynomial width.

Undoing the quasi-local rotations along their unitary paths preserves spectra. Restoring units gives \(U\delta=J\) in the bound. This proves a path from the physical Hamiltonian to the reference without extrapolating a finite-volume perturbation radius. In the ideal model the band has \(G_v=M_e=B_p=+1\) everywhere. One can retain these symmetries in all rotations and paths for the ideal case, since the conserved signs commute with Q, K and the complete exchange. Their discrete band multiplicities cannot change along a gapped symmetric path.

## The arithmetic limit

**D216.** This section records what can be concluded about the suggested Pauli barrier. The scope is a finite, exact measurement of a topological sector. The general implication and the real-embedding constraint already appear internally in [A301, Theorem F](../A/BARRIER.md#f-exact-charge-measurements-and-the-coefficient-field-a301-round-17). I give the signed-permutation proof and spell out the optimal coefficient-field degree for this necessary test. The support and finite-order arguments also use B63–65 and B85. See the [preliminary literature screen](NOVELTY_PHYS.md#before-the-general-arithmetic-test), particularly [Yang §4.6 and Appendix D](../NOV/refs/2601.06821.txt). The use of an order-four coefficient in the question does not require an order-four bound in this argument.

**Hypotheses.**

1. Work on a sufficiently large finite tensor product, including the physical parity sector if needed, with a bosonic unitary modular category \(\mathcal M\) of sectors. Write \(m=\sum_a d_a^2\). In a fixed physical basis the microscopic Hermitian terms are over \(k(i)\), with k a real number field. This includes rational Pauli or Majorana coefficients after choosing a finite representation, the oscillator ladder through four levels, Kerr polynomials with rational coefficients and phases of rational multiples of π. An arbitrary cosine at an algebraically related setting needs its own field check. Independent variable parameters are discussed below.
2. Obtain the vacuum projector by spectral projections of finite Hermitian Hamiltonians or successive Hermitian splittings at fixed finite perturbative orders, retaining the orthogonal physical embedding. This includes a Pauli stabilizer starting space with a canonical SW coefficient. Do not allow a further unrestricted nonlocal encoding in the definition of the physical measurements.
3. Require exact vacuum-channel tests for the **Galois orbit of the tensor unit**. For each x in that orbit there are two orthogonal projectors A,B obtainable by the same field operations and Hermitian spectral operations as the physical projectors, with \(d_x^{-2}\) an eigenvalue of ABA. Here orthogonal means self-adjoint idempotent, with no requirement that AB vanish. The next paragraph gives a geometric sufficient condition that only uses the unpunctured physical vacuum.

On a disk with four separated charges \(x,x^*,x,x^*\) and total unit, take annuli around 12 and 23. For a strip T use \(A_T=\operatorname{supp}(\operatorname{Tr}_{T^c}\Pi)\otimes I\). This projects onto the span of operations on the complement applied to physical vacua, by Schmidt decomposition. Suppose disjoint vacuum pairs can be made by ribbons outside each corresponding strip and a Hermitian loop in its interior collar distinguishes the unit total from all nonunit channels exactly, acting as identity on unpunctured vacua. Then the vacuum pairing belongs to this support. All nonunit pair channels are orthogonal to it since the loop commutes with complement operations. Restrict to the common four-particle disk space with the same exterior. The two support tests act as the two rank-one vacuum projections on its fusion factor. Closing the two normalized cup pairings gives one loop divided by two loop factors, with overlap magnitude \(1/d_x\) by rigidity. This gives hypothesis 3. Thickening the strips permits an unknown bounded-range finite-depth unitary dressing of such an exact model. No field condition on that dressing is needed. An exact gap alone does not supply these hypotheses.

**Field conclusion.** For every automorphism σ of the algebraic closure of the rationals that sends k into the reals,
\[
                              \sigma(m)=m .                       \tag{11}
\]
In particular \(F=\mathbb Q(m)\subseteq k\), and **every real embedding of k fixes F pointwise**. For totally real k the order is weakly integral. If \(m\notin\mathbb Z\), then necessarily
\[
                   [k:\mathbb Q]\ \ge\ 2[F:\mathbb Q] .
\]
Thus even adjoining the golden ratio to the ladder entries cannot produce an exact Fibonacci vacuum of this kind. The bound concerns the actual real input field, before diagonalization.

*Proof.* On \(k(i)\) any such σ commutes with the physical adjoint. Eigenvalues adjoined at a Hermitian splitting remain real under that embedding because the conjugated matrix is Hermitian. Interpolation gives the orthogonal projections even at repeated eigenvalues. A nonzero minor remains nonzero. Reduced inverses, products, commutators, partial traces, and the range projector \(J(J^\dagger J)^{-1}J^\dagger\) for independent columns therefore retain the adjoint property. The canonical perturbative series, including metric normalization about the identity, uses rational operations at each finite order. This proves closure inductively, including splittings with the preceding support as their unit. Conjugating the characteristic equation for ABA now gives
\[
                    0\le \sigma(d_x^{-2})\le 1.
\]
Use the normalized modular S, \(S_{a0}=d_a/\sqrt m\). By [Dong–Lin–Ng, Theorem II](../NOV/refs/1201.6644.txt), σ acts on its rows by a signed permutation \(\pi\). Accordingly
\[
 \sigma(m)=m/d_{\pi(0)}^2,\qquad
 \sigma(d_{\pi^{-1}(0)}^{-2})=d_{\pi(0)}^2 .
\]
Only the test at \(\pi^{-1}(0)\) is needed for this σ. Unitarity gives \(d_{\pi(0)}\ge1\), so equality holds, proving (11). All automorphisms fixing k are allowed, hence \(F\subseteq k\). Every real embedding extends to the algebraic closure. For totally real k we get \(m\in\mathbb Q\), and m is an algebraic integer by fusion. Otherwise F itself is totally real by the first modular identity. If \(F\ne\mathbb Q\), a nonidentity embedding of F can have only nonreal extensions to k, in conjugate pairs, so \([k:F]\ge2\). This proves the degree bound.

The degree bound is sharp **as a field test**. Every distinct conjugate of m is smaller by the same S identity. Choose a rational r between m and the largest other conjugate. Then \(F(\sqrt{m-r})\) has degree two over F, and every real embedding fixes F. This is no existence theorem for Hamiltonians. For Fibonacci and its double \(F=\mathbb Q(\sqrt5)\). Put \(q=\varphi^{-1}\). The real quartic \(u=\sqrt q\) has irreducible polynomial \(u^4+u^2-1\). It suffices algebraically for the orthogonal two-channel matrix
\[
                        \begin{pmatrix}q&u\\u&-q\end{pmatrix}.
\]
Its first column gives the required test probability \(q^2\). A single independent transition ratio u would remove this arithmetic obstruction at minimal real input degree in the rational setting. Its nonreal conjugates preclude generating it by the finite Hermitian operations on totally real data above. No native symmetry forcing that setting was found. It would fail the tuning criterion as a freely adjusted knob. Independent real transcendental controls over a totally real base also leave the obstruction intact, by acting on algebraic constants with the controls fixed and extending the real embedding to the required spectra. Correlated controls and thermodynamic limits need separate treatment.

**Limits of the proposed alternative.** If the effective checks themselves are commuting Pauli stabilizers with the local topological, prime-dimensional and translation hypotheses of [Haah](../NOV/refs/1812.11193.txt), the abelian conclusion is already known. A stabilizer starting projector only restricts the syndrome paths. For instance append a pinned qubit \((1-Z_b)/2\) to a free spin and perturb by \(X_b+X_b X+X_b Z\). The second-order compression is \(-3I-2X-2Z\). It need not even have a Pauli eigenbasis. Allowing arbitrary coefficients and unrestricted supports, every qubit Hamiltonian expands into Pauli products, including the Fibonacci commuting-projector Hamiltonian acting at first order beside a pinned spectator. That observation is outside P. Neither it nor the single-spin example decides the unrestricted physical question. No particular non-Pauli coupling is necessary merely to leave the commuting-stabilizer class. The number field and strict annular readout are additional assumptions. Generic gapped continuations with tails, free-band solutions with asymptotic charges and R2 screening arguments need other inputs.

## Assessment and reproducibility

[D210–D221](CARDS.md#round-13--non-pauli-circuits) record the local failures and narrower results. The two-photon and virtual dipole tests keep the exact ladder factors. In D211 the two-photon Kerr dimer does produce \(\sqrt5\), but its channel probabilities \((1\pm1/\sqrt5)/2\) differ from \(1/\varphi^2\). The sampled Hall route would require more than a gap claim for the nearest-neighbor circuit tested here. I have neither an exact parent in that cell nor a transport theorem from which the Fibonacci order follows with one remaining standard conjecture. No R2 identification is made. A290's three-sheet star also does not fit the attempted independent-link coupler. D222 uses the allowed non-Abelian-double alternative.

The smallest unresolved engineering question for D222 is simultaneous gain and detuning control of the two parity and two transition pickups in a single cell, including spurious terms small on the fourth-order scale. An analytic or experimental moderate working interval remains open. The exact loop does not promote R1 to R0. The target, its gauging graph, the ungauged dimer expansion and the circuit principle have antecedents. See [Round 13 prior work](NOVELTY_PHYS.md#round-13--non-pauli-superconducting-circuits) for the limited claim.

Run `/bin/zsh scripts/d13_replay.zsh` in D. The [serial runner](scripts/d13_replay.zsh) uses the frozen environment, the system time utility and the existing process budget module. The only imported category artifact is the local C225 file with its pinned digest. [Results and timing files](results/r13/) accompany the physical contact table and all switch-dependent paths.

All eight [replay jobs](results/r13/replay.log) passed. In this Darwin sandbox `/usr/bin/time -l` reports wall time, then access to `kern.clockrate` is denied. The runner records each Python exit status separately in a matching `.exit` file and also checks its PASS line. [budget.py](scripts/budget.py) records elapsed time and the process's peak RSS in bytes. Every Python job in the replay used under 120 MB and three seconds. These bounds describe this run.
