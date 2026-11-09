# Fibonacci candidate: a plaquette-coupled spin bilayer

**Scientific snapshot: 9 November 2026.** This package contains the complete
microscopic definition, completed finite numerical evidence, independent
interpretations, and reproduction methods for the promising square-lattice
spin-(3/2, 1/2) bilayer. The historical lineage identifier is **R1105-50**;
the plaquette model was solved in inquiry **0020**, and its saved states were
used for the two-cut entanglement study **0021**. These are two studies of one
Hamiltonian, not two models. Earlier mixed-chirality members of the lineage
are different Hamiltonians.

The result merits further research: an isolated low singlet pair and two
independently optimized entropy minima per cut give a nonuniform overlap
matrix closer to the Fibonacci reference than to the semion reference in the
recorded comparison convention. This is positive finite evidence, rather
than only an unexplained `undetermined` label. It does **not yet uniquely
identify a pure Fibonacci phase**. The finite overlaps, their nonorthogonality,
and their interpretation are provided separately so readers can judge the
evidence without accepting a binary verdict.

![Returned M=0 energy levels and the conditional two-cut overlap comparison](figures/finite-results.png)

| Read first | Contents |
|---|---|
| [Hamiltonian and geometry](#hamiltonian-and-geometry) | Complete physical definition, normalization and boundary conventions |
| [Construction and target](#construction-and-target) | How the coupling was selected; theoretical data and novelty scope |
| [Spectrum](#finite-spectrum) | Energies, spin/momentum labels, coverage and accuracy |
| [Entanglement](#two-cut-entanglement-and-overlaps) | Actual cuts, entropy minima, raw complex matrix and comparison |
| [Spectrum delivery](evidence/0020/report.md) | Original numerical report with component energies and correlations |
| [Entanglement delivery](evidence/0021/report.md) | Original numerical report with all conventions and limitations |
| [Independent comparison](evidence/comparison-0021/report.md) | Target-aware interpretation, separate from blind numerical work |
| [Reproduction](REPRODUCE.md) | Lightweight inspection and explicit remote computation stages |
| [Export scope](EXPORT-NOTES.md) | Included files, omitted large arrays, original locators and code adaptations |
| [Continuation](CONTINUATION.md) | Nearby-point study 0023, outside the completed evidence snapshot |

## Hamiltonian and geometry

Let each square-lattice cell (rung) carry an independent spin-3/2 operator
\(\mathbf S_r\) in layer A and spin-1/2 operator \(\mathbf s_r\) in layer B.
Set \(\hbar=1\). Each rung retains all \(4\times2=8\) states. The positive
energy unit is \(J_{\mathrm{ref}}\); it is not the ground-state energy.
For either species define the ordered scalar chirality
\(\chi_{ijk}(\mathbf J)=\mathbf J_i\cdot(\mathbf J_j\times\mathbf J_k)\).

\[
\begin{aligned}
H(\lambda)/J_{\mathrm{ref}}={}&
\sum_{\langle ij\rangle}\mathbf S_i\cdot\mathbf S_j
+\frac12\sum_{\langle\!\langle ij\rangle\!\rangle}\mathbf S_i\cdot\mathbf S_j
+\frac3{20}\sum_{(ijk)\in\mathcal T}\chi_{ijk}(\mathbf S)\\
&+\sum_{\langle ij\rangle}\mathbf s_i\cdot\mathbf s_j
+\sum_{(ijk)\in\mathcal T}\chi_{ijk}(\mathbf s)
+\lambda V,\\
V={}&\frac1{16}\sum_p
\left(\sum_{i\in p}\mathbf S_i\right)\cdot
\left(\sum_{j\in p}\mathbf s_j\right).
\end{aligned}
\]

The completed computation uses **\(\lambda=1\)**. NN bonds are the positive
horizontal and vertical edges at every anchor, each counted once. NNN bonds
are both square diagonals, counted once. For the lifted square
\(a=r, b=r+e_x, c=r+e_x+e_y, d=r+e_y\), its four clockwise triangles are
\((a,c,b),(a,d,c),(a,d,b),(b,d,c)\). Reversing their orientation changes the
chirality sign. Every interlayer plaquette contains all **16** A/B corner
pairs, including pairs on the same rung; no extra Hermitian-conjugate or
reverse-pair factor is added.

The actual geometry is an identity-periodic **3×3 torus**, with periods
\((3,0),(0,3)\). Retain every lifted occurrence after wrapping. There are
18 NN bonds per layer, 18 A-layer NNN bonds, 36 ordered triangles per layer
and nine interlayer squares. The model has zero field and physical conditions
[`{"charges": []}`](physical_conditions.json). There is no rung, layer-spin,
singlet or parent-low-space projection. There are 18 microscopic spins and a
full Hilbert dimension \(8^9=134,217,728\).

[`model.json`](model.json) is the actual solved `lattice-model@v2` instance,
not the earlier 4×4 reference instance. Tensor factors are ordered by y, x,
then A, B, with descending local magnetic quantum number and bosonic parity.
The finite implementation and local-operator checks are retained in
[definition_audit.json](evidence/0020/definition_audit.json).

For periodic bulk geometry the same interlayer operator can be written

\[
V=\sum_r\left[\frac14\mathbf S_r\cdot\mathbf s_r
+\frac18\sum_{\delta=\pm e_x,\pm e_y}\mathbf S_r\cdot\mathbf s_{r+\delta}
+\frac1{16}\sum_{\delta=\pm e_x\pm e_y}\mathbf S_r\cdot\mathbf s_{r+\delta}\right].
\]

With \(\mathbf S(q)=\sum_r e^{-iq\cdot r}\mathbf S_r\), its transfer kernel is
\(V=N^{-1}\sum_q F(q)\mathbf S(q)\cdot\mathbf s(-q)\), where
\(F(q)=\cos^2(q_x/2)\cos^2(q_y/2)\) and \(N\) is the number of rungs.
This is a direct Fourier identity for the stated couplings. The internal
transfer \(q\) is **not** a many-body state's total momentum. The 3×3 grid has
no \(\pi\) momentum, so this computation does not test the kernel's exact
\(\pi\)-line zeros. For open boundaries the plaquette definition, rather than
constant bulk weights at an edge, specifies the interaction.

## Construction and target

The A mother is the known square spin-3/2 model of Luo, Huang, Sheng and Zhu:
the chosen \(J_2/J_1=0.5\), \(J_\chi/J_1=0.15\) are their studied values,
not newly discovered mother parameters. See
[arXiv:2212.14223v1, model equation and phase-diagram discussion](https://arxiv.org/html/2212.14223v1).
The B mother is a known square spin-1/2 chiral model. In
[Nielsen, Sierra and Cirac, arXiv:1304.0717v2, Eq. (2)](https://arxiv.org/html/1304.0717v2),
\((J_2,J'_2,J_3)=(1,0,1/2)\), division by two, and conversion from
counterclockwise to clockwise triangles give NN=1 and chirality=+1.
Published mother-phase evidence does not automatically establish either
mother phase on this odd-rung torus or the coupled phase.

The target-aware construction motivation is
\(SU(2)_3\simeq\mathrm{Fib}_+\boxtimes\overline{\mathrm{Sem}}\).
For this chosen handedness the auxiliary is the **+i semion**, cancelling the
mother's −i Abelian factor. The composite Abelian object has twist one and
motivates condensation; reversing the entire convention reverses these signs.
This categorical argument selects a research direction. It does not show
that microscopic exchange has condensed that object.

Earlier inquiries examined rung and mixed-chirality transfers. Their finite
responses did not establish the desired coupled order. Inquiry 0019 changed
the spatial support to the plaquette-summed bilinear above, rather than
retuning another old mixed-chirality coefficient. The factor 1/16 averages
the four corners in each layer; \(\lambda=1\) was the first accepted full-H
point. Neither was selected by fitting an observed S matrix. Full-H relaxation
in 0020 reversed the old restricted-product-frame ordering and lowered the
energy beyond its estimate; 0021 then measured the actual saved low pair.

Exchange, geometrical frustration and Abelian-factor cancellation are known
ideas. For example,
[Stapmanns et al., arXiv:1805.11017v2, Eqs. (1)–(2)](https://arxiv.org/html/1805.11017v2)
study the equal-spin frustrated bilayer and its special conserved-rung limit.
The unequal spins, unmatched chiral mothers and plaquette cross bonds here
do not satisfy that particular identity. A focused primary-model comparison
found no verified identical full Hamiltonian, but does not prove firstness.
The potential contribution is this concrete coupled realization and its
physical behavior, not invention of generic bilayer exchange or condensation.

The selected **theoretical** target is positive-chirality Fibonacci / \(G_{2,1}\),
with objects \(1,\tau\) and \(\tau\times\tau=1+\tau\). Define
\(\varphi=(1+\sqrt5)/2\) and \(\mathcal D=\sqrt{1+\varphi^2}\). The reference data are

\[
S_{\mathrm{Fib}}=\frac1{\mathcal D}
\begin{pmatrix}1&\varphi\\\varphi&-1\end{pmatrix},\qquad
T_{\mathrm{top}}=\operatorname{diag}(1,e^{4\pi i/5}).
\]

The closed vacuum torus dimension is two, \(c_-=14/5\pmod8\), and
\(\gamma=\ln\mathcal D\simeq0.642965\). `T_top` omits the common framing
phase. These are target predictions, **not measured outputs**. The supplied
interpretation and its exact-source association are described in
[the completed comparison, section 3](evidence/comparison-0021/report.md).
Its opposite chirality has the same S, so the overlaps below cannot determine
chirality. No target matrix or anyon labels were given to the blind numerical
role.

The original [complete N/F/R target](theory/category.json) and
[derived interpretation](theory/interpretation.json) are included unchanged.
They define the theoretical comparison and are not a certificate that this
lattice Hamiltonian realizes that category.

## Finite spectrum

Matrix-free generalized-Davidson ED used complex128/float64 arithmetic.
Conserved \(M=S^z_{\mathrm{tot}}\) and translation sectors are computational
blocks, not restrictions on the physical ensemble. Every integer-total-spin
multiplet has an M=0 component. Exact C4 symmetry relates each four-member
axis or diagonal momentum star, so K=(0,0),(1,0),(1,1) cover the nine momenta.
Active translation eigenvalues are \(e^{2\pi i k_\mu/3}\).

| Block | K=00 dimension | K=10 dimension | K=11 dimension | Requested / returned roots |
|---|---:|---:|---:|---|
| M=0 | 1,596,620 | 1,596,528 | 1,596,528 | 6 each / 5, 4, 4 |
| M=1 | 1,541,580 | 1,541,580 | 1,541,580 | 2 each / 2, 2, 2 |

The selected lowest levels are:

| Momentum star | Energy / J_ref | Energy above lowest / J_ref | Total spin | Active C4 |
|---|---:|---:|---:|---|
| 00 | −29.449753241745466 | 0 | 0 | +i |
| 00 | −29.431262229652411 | 0.018491012093 | 0 | −i |
| axis | −29.335990918 | 0.113762324 | 0 | rotates star |
| axis | −29.321212394 | 0.128540848 | 0 | rotates star |
| diagonal | −29.307291262 | 0.142461980 | 0 | rotates star |
| 00 | −29.244700483 | 0.205052758366 | 1 | −1 |

The low pair's width is **0.018491012093**, and the separation from its upper
member to the next singlet is **0.095271311612**. The first triplet is
**0.205052758366** above the lowest singlet. These are different quantities.
The first two H residual norms are \(9.31\times10^{-9}\) and
\(9.78\times10^{-9}\) in J_ref units. The complete returned table, including
higher and partially covered levels, is
[finite_H_results.tsv](evidence/0020/finite_H_results.tsv).

Independent cold M=1 solves check the magnetic competitors. The complete
block dimensions, all momentum stars, converged exterior roots and spin
measurements support ordinary numerical lowest-level identification; a small
residual alone would not provide that coverage. No universal splitting/gap
cutoff or exact finite degeneracy is imposed. The 14 singlet rays below the
first triplet, after momentum multiplicities, are **not a 14-fold GSD**.

The ground state has \(\langle V\rangle\simeq-0.324104527\), with nonuniform
transfer contribution −0.238244358. Both local rung spins J=1 and J=2
participate. Layer-energy fluctuations, scalar correlations and structure
factors are retained in the six `*_measurements.json` files and
[physical_comparison.json](evidence/0020/physical_comparison.json).
Nonzero local correlations neither prove nor exclude intrinsic order; the
present data still permit conventional collective-singlet explanations.

## Two-cut entanglement and overlaps

The row y=0 and column x=0 each contain three complete rungs. Each is a
noncontractible cylinder with a six-rung cylindrical complement and two
length-three interfaces. Their chosen oriented cycles have intersection +1;
the regions share one rung. See [cut_geometry.json](evidence/0021/cut_geometry.json).

In the two saved singlets, minimize
\(\mathcal S_2=-\ln\operatorname{Tr}\rho_A^2\) over **all complex rays**.
There were 20 starts per cut and an independent complete two-state purity
landscape analysis. Each cut has two isolated minima, two saddles and two
maxima. The second minimum was not forced orthogonal to the first.

| Cut / minimum | Renyi-2 entropy (nats) | von Neumann entropy at that ray | Starts in basin |
|---|---:|---:|---:|
| row 0 | 4.299054540631 | 4.940452545934 | 14/20 |
| row 1 | 4.376780954094 | 4.947333886077 | 6/20 |
| column 0 | 4.299054540732 | 4.940452546067 | 17/20 |
| column 1 | 4.376780954276 | 4.947333886162 | 3/20 |

S1 was evaluated at S2 minima, not separately optimized. The two candidates
in one cut have overlap magnitude **0.02541969**. The ordinary source-span
QR did not orthogonalize or repair these physical entropy candidates.

Rows of \(X_{21}\) are column-cut bras and columns are row-cut kets; each ray
initially has its first source coefficient positive real:

\[
X_{21}\simeq
\begin{pmatrix}
-0.564613588630+3.9901\,10^{-9}i&0.810736374521+0.8891\,10^{-9}i\\
0.810736376192-2.2779\,10^{-9}i&0.605830918814-0.3081\,10^{-9}i
\end{pmatrix}.
\]

Using only the recorded (0,0) phase anchor, without polar decomposition,
candidate orthogonalization or a target fit, gives

\[
X_{00}\simeq\begin{pmatrix}
0.564613588630&0.810736374521\\
0.810736376192&-0.605830918814+3.5516\,10^{-9}i
\end{pmatrix},\quad
S_{\mathrm{Fib}}\simeq\begin{pmatrix}
0.525731112119&0.850650808352\\
0.850650808352&-0.525731112119
\end{pmatrix}.
\]

| Descriptive comparison | Value |
|---|---:|
| Frobenius distance to Fibonacci S | 0.1054236688 |
| Relative Frobenius distance | 7.4546% |
| Same-convention distance to semion S | 0.2281212305 |
| Raw unitarity defect, ‖X†X−I‖F | 0.058284362 |
| Raw singular values | 1.0204979373, 0.9792806071 |
| Metric identity defect, ‖X†G_column⁻¹X−G_row‖F | about 3.00×10⁻¹⁶ |

The distances are not phase probabilities or physical error bars. All four
phase anchors are retained; the microscopic vacuum/anyon assignment is
unresolved. The two cuts are related by C4 and are not independent size
replications. Their Grams explain the raw nonunitarity within the same span;
it is not a second measurement of leakage. The active rotation eigenvalues
±i are not topological spins.

The MES interpretation follows the conditional ground-space method of
[Zhang et al., arXiv:1111.2342v2, sections on minimally entangled states and modular matrices](https://arxiv.org/abs/1111.2342v2).
Here the isolated pair and nonuniform, stable entropy-overlap pattern are
useful positive evidence. Ground-space completeness as a topological manifold,
finite-size corrections and flux-sector interpretation remain physical
questions. **No T, chiral central charge or topological entanglement entropy
has been measured.** These absences do not erase the finite result or require
a full modular-data campaign before deciding the next useful experiment.

## What this package makes available

The machine-readable scalar data preserve all returned roots and search
attempts, including optimizer stops and unresolved interpretations. Independent
comparison means independent interpretation of the numerical delivery, not a
second solver replication. Original numerical reports retain their scoped
wording; this README provides the current investment assessment.

The figure shows one representative of each momentum star and all returned
M=0 levels, including levels beyond the common coverage frontier. Its center
panel is the real part of the finite phase-anchored overlap, not an already
identified modular S. Regenerate it with `plot_results.py` (NumPy and
Matplotlib); the plotted data are the included records.

Run `inspect_results.py` to recalculate the principal spectral and matrix
summaries without loading a wavefunction or running an eigensolver. The
[reproduction guide](REPRODUCE.md) separates that check from the expensive
coordinate, ED, observable and MES stages. The package is a research example;
it does not modify the framework, release a new category, or claim a confirmed
pure-Fibonacci lattice realization.
