# Scientific references

**Audience:** scientific developers and reviewers
**Status:** active reference index
**Purpose:** resolve stable repository reference ids to inspected scientific
sources, precise locators, and their permitted use

This is a dependency index, not a literature search corpus or a claim of
bibliographic completeness. Its use and review rules are owned by the
[scientific reference policy](SCIENTIFIC_REFERENCE_POLICY.md).

### `Freedman_Larsen_Wang_Fibonacci_density@math_0103200v1`

- **Source:** Michael H. Freedman, Michael J. Larsen and Zhenghan Wang, [*The two-eigenvalue problem and density of Jones representation of braid groups*](https://arxiv.org/pdf/math/0103200v1).
- **Pin:** arXiv:math/0103200v1, inspected 2026-11-09.
- **Locator:** Section 6, equations (5)--(6), Lemma 6.3 and Theorem 6.2, restricted here to genus zero.
- **Repository role:** an exact complete-coordinate match to the positive Fibonacci braided subcategory, or its mirror, gives density on its vacuum multi-anyon spaces. Four vacuum-total anyons encode a qubit; density on the larger vacuum space approximates unitary extensions of logical gates.
- **Applicability:** complete parent N/F/R and positive vertex metrics are checked first. The rule checks closure of the two-object subset, every nonunit F coordinate in an arbitrary scalar vertex gauge, and both exchange phases. It does not infer this theorem from a category name, N alone, local B3 density, or modular data. Preparation and fusion-charge readout are operational assumptions; no exact finite-word leakage-free gate, implemented compiler, or arbitrary-UMTC classification follows.

### `Larsen_Rowell_Wang_eigenvalue_density@math_0506025v3`

- **Source:** Michael J. Larsen, Eric C. Rowell and Zhenghan Wang, [*The N-eigenvalue Problem and Two Applications*](https://arxiv.org/html/math/0506025v3).
- **Pin:** arXiv:math/0506025v3, inspected 2026-11-09.
- **Locator:** Definition (1.1), Lemma 2.1, Propositions 2.3--2.4, and the last assertion of Theorem 3.3.
- **Repository role:** the local braid-density rule uses the no-cycle reduction and the three-eigenvalue criterion for SU(3). Its dimension-two reduction and Galois-trace infinitude argument are given locally in `docs/design/exact-braid-capability.md`.
- **Applicability:** exact unitary B3 matrices, irreducibility, infinite projective image and the stated spectrum tests are checked. Prime dimension prevents tensor decomposition; conjugacy of braid generators supplies the generating conjugacy class. The theorem is not a claim of register universality or a complete density decision procedure.

### `Brylinski_universal_gates@quant-ph_0108062v1`

- **Source:** Jean-Luc Brylinski and Ranee Brylinski, [*Universal quantum gates*](https://arxiv.org/html/quant-ph/0108062v1).
- **Pin:** arXiv:quant-ph/0108062v1, inspected 2026-11-09.
- **Locator:** Theorem 1.3; Section 9, the generation of SU(d^2) by the local subgroup and its conjugate in the proof of Theorem 9.1.
- **Repository role:** dense local gates plus a supplied imprimitive two-site gate certify approximate universality up to global phase for the explicit tensor-local circuit model.
- **Applicability:** the checker verifies positive metrics, unitarity, local density and Schmidt rank greater than one for a product-state witness. Arbitrary-site gate availability and preparation/readout are stated circuit assumptions. Availability by anyon braiding, arbitrary global phases, efficient synthesis and category validity do not follow.

### `Bouchard_SU3_tensor_representations@2026_11_09`

- **Source:** Vincent Bouchard, [*MA PH 464 — Group Theory in Physics*, Section 5.5](https://sites.ualberta.ca/~vbouchar/MAPH464/section-representation-sun-tensors.html), author lecture notes.
- **Pin:** inspected 2026-11-09; mutable author exposition of the SU(3) representation dimension formula.
- **Locator:** Section 5.5.4, Lemma 5.5.3: dim(p,q) = (p+1)(q+1)(p+q+2)/2 for nonnegative integers p,q.
- **Repository role:** dimensions below five have only the trivial, fundamental and contragredient irreducible constituents. The compact-factor isolation argument using these constituents is proved locally in `docs/design/exact-braid-capability.md`.
- **Applicability:** the code first proves a compact connected SU(3) image and checks all other triple-sector dimensions, four-dimensional irreducibility and three-dimensional spectra. No higher-dimensional exclusion is inferred from these small cases.

### `DAlessandro_compact_Lie_generation@quant_ph_0111133v1`

- **Source:** Domenico D'Alessandro, [*Uniform Finite Generation of Compact Lie Groups and universal quantum gates*](https://arxiv.org/abs/quant-ph/0111133v1).
- **Pin:** arXiv:quant-ph/0111133v1, inspected 2026-11-09.
- **Locator:** Theorem 2, generation of a connected compact group by exponentials of Lie-algebra generators.
- **Repository role:** after reachable Hermitian controls and the full joint complexified Lie algebra have been established, compact unitarity gives the corresponding special-unitary gate group. The braid closure and register argument are supplied locally.
- **Applicability:** unitary parent, checked continuous-control reachability, all external sectors and complete joint rank. The result supplies existence of gates to arbitrary accuracy; it is not an efficient braid compiler or a finite-word exact-gate claim.

### `Delmastro_Gaiotto_Gomis_punctured_torus@arxiv_2101_02218v2`

- **Source:** Diego Delmastro, Davide Gaiotto and Jaume Gomis, [*Global Anomalies on the Hilbert Space*](https://arxiv.org/html/2101.02218v2).
- **Pin:** arXiv:2101.02218v2, inspected 2026-11-04.
- **Locator:** Appendix A, (A.10)--(A.11), (A.18), (A.38); Appendix B, (B.9)--(B.10); the SU(2)6 example (4.55), (4.64)--(4.65).
- **Repository role:** fermion-punctured torus states and the transverse Wilson-loop associator. In repository fusion coordinates its matrix element is the trace of `F^(f,b,x)_a` over every `b tensor x -> a` channel, with the remaining two indices equal to one. This is the explicit multiplicity-index version of closing that diagram, not an assumption of multiplicity freedom.
- **Applicability:** a separately qualified unitary modular extension, invertible fermion and fixed simples. The supplied `Hom(b,f tensor b)` splitting bases are retained; no symmetric-gauge or Euclidean-unitarity claim is imported. The [local derivation](reports/theory-punctured-spin-s-2026-11-04.md) fixes orientation and normalization. This is selected genus-one data, not an extension search or physical realization.

### `Babakhani_Bonderson_boundary_MCG@arxiv_2210_14943v2`

- **Source:** Arman Babakhani and Parsa Bonderson, [*G-Crossed Modularity of Symmetry Enriched Topological Phases*](https://arxiv.org/html/2210.14943v2).
- **Pin:** arXiv:2210.14943v2, inspected 2026-11-04.
- **Locator:** Sections III and V, one-boundary torus states and operators; VI.A--E, mapping-class relations; Appendix A, the positively twisted loop identity.
- **Repository role:** the trivial-G specialization supplies the boundary mapping-class relations and positive Kirby-loop normalization. Combining them with the Wilson action gives `S = T^-1 K T^-1`, with `K = sum_x d_x theta_x W_x / D`. Exact checks are `(ST)^3 = xi S^2` and `S^4 = theta_f^-1 I = -I`.
- **Applicability:** unitary modular input and its canonical positive ribbon structure. No G-crossed implementation is introduced. The relations are consistency checks on a formula-derived map, not sufficient premises for inventing a punctured S matrix. Raw fusion-basis changes act by conjugation; absolute framing and higher genus remain outside this operation.

### `You_fermionic_congruence_lift@arxiv_2311_01096v1`

- **Source:** Minyoung You, [*Gapped boundaries of fermionic topological orders and higher central charges*](https://arxiv.org/pdf/2311.01096v1), using Gil Young Cho, Hee-Cheol Kim, Donghae Seo and Minyoung You, [*Classification of Fermionic Topological Orders from Congruence Representations*](https://arxiv.org/pdf/2210.03681v1).
- **Pin:** arXiv:2311.01096v1 and arXiv:2210.03681v1, inspected 2026-12-26.
- **Locator:** You, Sec. II, Eq. (8) and Sec. III.A. Cho et al., Sec. 4.2, Eq. (4.10) and Sec. 4.3.
- **Repository role:** for a super-modular theory with a minimal modular extension, the linear congruence lift sends s to the normalized orbit S and t² to exp(−2πi c/12) times the vacuum-relative squared twists. Its intrinsic c is defined modulo one half.
- **Applicability:** the [local derivation](design/categorical-refinement-profiles.md#intrinsic-fermionic-predictions) eliminates the unknown level and extracts the residue using exact conjugations. This step goes beyond the vanishing test in You. It assumes the spin realization and neither constructs an extension nor fixes an absolute charge.

### `Delmastro_Gaiotto_Gomis_spin_count@arxiv_2101_02218v3`

- **Source:** Diego Delmastro, Davide Gaiotto and Jaume Gomis, [*Global Anomalies on the Hilbert Space*](https://arxiv.org/pdf/2101.02218v3).
- **Pin:** arXiv:2101.02218v3, inspected 2026-12-26.
- **Locator:** Appendix A, Eqs. (A.26), (A.33), (A.35)–(A.37) and (A.40).
- **Repository role:** torus basis, exchange of spin structures and fermion parity. The two periodic-first bases have equal dimension even though the fixed vortices have different parity.
- **Applicability:** unpunctured spin TQFT in the topological limit. The both-periodic parity split and microscopic parity assignment need further input.

### `Bonderson_Knapp_Patel_fermionic_tee@arxiv_1706_09420v2`

- **Source:** Parsa Bonderson, Christina Knapp and Kaushal Patel, [*Anyonic Entanglement and Topological Entanglement Entropy*](https://arxiv.org/pdf/1706.09420v2).
- **Pin:** arXiv:1706.09420v2, inspected 2026-12-26.
- **Locator:** Sec. 6.3, Eqs. (166)–(167).
- **Repository role:** the entropy constant per boundary is minus the natural logarithm of the total quantum dimension computed with one label per local-fermion orbit.
- **Applicability:** the interpreter uses the ordinary vacuum-disk convention, without extra parity projection or symmetry resolution.

### `Bulmash_Barkeshli_spin_torus@arxiv_2109_10922v3`

- **Source:** Daniel Bulmash and Maissam Barkeshli, [*Anomaly cascade in (2+1)D fermionic topological phases*](https://arxiv.org/html/2109.10922v3).
- **Pin:** arXiv:2109.10922v3, inspected 2026-11-04.
- **Locator:** II.A, equations (17)--(20); VI.C discussion following (117); Appendix A, equation (183).
- **Repository role:** exact torus spin-sector bases, parity dimensions and mapping-class projections of a selected modular extension.
- **Applicability:** independently verified unitary modular extension, invertible fermion and checked full-centralizer embedding. The odd RR S block needs punctured-torus data and is not inferred from ordinary S. No higher-genus or absolute-central-charge claim.

### `Kitaev_Preskill_vacuum_disk_entropy@arxiv_hep_th_0510092v2`

- **Source:** Alexei Kitaev and John Preskill, [*Topological entanglement entropy*](https://arxiv.org/pdf/hep-th/0510092v2).
- **Pin:** arXiv:hep-th/0510092v2, inspected 2026-11-04.
- **Locator:** equations (1)--(3), the following odd-denominator Laughlin example, and the large-region assumptions on page 1.
- **Repository role:** conditional vacuum-disk entropy offset gamma=ln(D). The state-sum branch uses D of the Drinfeld center. For the unitary super-modular branch, combining this formula with the local-fermion identification in the Bruillard et al. reference gives D from one representative per fermion orbit; this is a stated physical-sector convention, not a spin-extension construction.
- **Applicability:** ordinary spatial von Neumann entropy of a gapped unitary vacuum, with controlled boundary corrections and region/complement scales larger than the correlation length. No extra fermion-parity projection, symmetry-resolved entropy, finite-size entropy prediction, nonunitary entropy, or phase identification follows.

### `Bruillard_et_al_super_modular@arxiv_1603_09294v3`

- **Source:** Paul Bruillard, Cesar Galindo, Tobias Hagge, Siu-Hung Ng, Julia Yael Plavnik, Eric C. Rowell and Zhenghan Wang, [*Fermionic Modular Categories and the 16-fold Way*](https://arxiv.org/abs/1603.09294v3).
- **Pin:** arXiv:1603.09294v3, inspected 2026-10-07.
- **Locator:** Section 2.4, Proposition 2.5 and Theorem 2.6 (fermion-orbit normalization and fusion data), Section 2.5 (S and squared T); Definition 3.1 and its immediately following nonunitary distinction; Section 3.1, Theorem 3.5 and its proof (super-modular block S/T and free pairing); Section 2 and Sections 3.3–3.4 distinguish spin modular categories, super-modular categories and their modular extensions.
- **Repository role:** the pointed interpretation and general category-level qualification derive reduced S and squared twists while preserving the full ribbon data, original labels and local fermion. The general path checks orbit fusion coefficients without a pointedness or multiplicity restriction. Neither selects a spin extension.
- **Applicability:** complete N/F/R, compatible ribbon and center sVec are upstream prerequisites. Free pairing, opposite twists, equal dimensions, orbit-independent S, exact reduced duality and complete fusion characters are checked. Reduced S is sqrt(2) times the parent-normalized S block; positivity/unitarity remain explicit separate premises. Quotient fusion numbers are not complete category data. No spin-sector state spaces, central charge or invertible-sector choice follows. Conditional entropy uses the separate vacuum-disk reference and explicitly identifies the local fermion with the vacuum.

- **Additional inspected use (2026-11-10):** Remark 2.1 equates fermionic self-exchange with twist -1 for an invertible object; Definition 2.2 gives the quotient morphism space; Proposition 2.5(i) gives the equal dimensions of the fermion-centralizing and defect sectors. `verification.fermion_encoding` checks a nondegenerate unitary ambient category, self-fusion/self-exchange, the full centralizer, its sVec centre and free fermion pairing. The [physical certificate](reports/rank26-physical-capability-certificate-2026-11-10.md) specifies even preparation and inherited braid maps. These premises do not certify a microscopic preparation or a coherent operation between total fermion parities.

### `Aasen_Lake_Walker_super_quotient@arxiv_1709_01941v2`

- **Source:** David Aasen, Ethan Lake and Kevin Walker, [*Fermion condensation and super pivotal categories*](https://arxiv.org/html/1709.01941v2).
- **Pin:** arXiv:1709.01941v2, inspected 2026-11-10.
- **Locator:** Sections 4.1.2, 8.1--8.2 and 8.5--8.8, transparent-fermion condensation, simple-object types, graded fusion spaces and coherence.
- **Repository role:** the transparent fermion centralizer is interpreted using even and odd morphisms. Existing even fusion morphisms and braids retain their maps; signs occur with odd maps. The physical certificate restricts to an even preparation and total-even code.
- **Applicability:** the full admitted super-modular category and its specified modular extension are checked first. Free pairing excludes self-paired simple objects here. No ordinary eight-object UMTC, ungraded fusion rule quotient, or arbitrary microscopic control is inferred.

### `Python_FLINT_certified_balls@0.9.0`

- **Source:** python-flint developers, [Arb ball arithmetic](https://python-flint.readthedocs.io/en/latest/arb.html), [Acb rectangular enclosures and `exp_pi_i`](https://python-flint.readthedocs.io/en/latest/acb.html#flint.acb.exp_pi_i), and [versioned Arb comparison implementation](https://github.com/flintlib/python-flint/blob/0.9.0/src/flint/types/arb.pyx).
- **Pin:** python-flint 0.9.0, the declared project dependency; documentation and installed implementation inspected 2026-09-25.
- **Locator:** `acb` enclosure definition, `acb.exp_pi_i`, exact rational construction, precision contexts, and `arb.__richcmp__`/FLINT strict interval comparisons.
- **Repository role:** the exact scalar codec evaluates rational polynomials of a specified cyclotomic generator in certified balls. Only a strictly signed enclosure of an already algebraically nonzero real or imaginary component decides its sign. Precision increases without a fixed cutoff.
- **Applicability:** a local finite argument, not the ball library, establishes the complete distinct root set, every minimal-polynomial equality, and exact real-part ties. Field coordinates and the generator's cyclotomic polynomial must match. This is exact scalar ordering, not approximate physical numerics, a numerical root selector, category validity or identity. Other fields retain the existing generic exact codec.

### `Mason_Ng_twisted_double@arxiv_math_0002246v1_eq4_12`

- **Source:** Geoffrey Mason and Siu-Hung Ng, [*Group Cohomology and Gauge Equivalence of some Twisted Quantum Doubles*](https://arxiv.org/pdf/math/0002246v1).
- **Pin:** arXiv:math/0002246v1, inspected 2026-09-22.
- **Locator:** Section 2, equations (4)--(12), PDF pages 6--7: multiplication and tensor-action transgressions, inverse-cocycle associator and universal R.
- **Repository role:** `completion.representations` constructs selected cyclic-quotient twists and recouples supplied checked projective graded modules. Tensor phases act on output grades, inverse phases on input grades, and the actual associator is the inverse cocycle. Complete N/F/R materialization and the S3 coboundary control use these conventions; the ordinary verifier remains independent of these construction formulas.
- **Applicability:** the public cyclic inflation is not all cohomology classes, general symmetry gauging or an arbitrary G-crossed extension algorithm. Projective graded modules must not be exported as ordinary group representations or used with a strict splitting certificate. A sufficient graded certificate instead checks its complete ambient cocycle and splitting premises independently. A completed presentation does not establish identity, novelty, compatible unitarity or a physical realization.

### `SLEPc_Hermitian_block_methods@3.25.1`

- **Source:** SLEPc developers, [block LOBPCG](https://slepc.upv.es/release/manualpages/EPS/EPSLOBPCG.html), [generalized Davidson](https://slepc.upv.es/release/manualpages/EPS/EPSGD.html), and the [eigensolver manual](https://slepc.upv.es/release/documentation/manual/eps.html); PETSc developers, [Python installation and multiple architectures](https://petsc.org/release/petsc4py/install.html).
- **Pin:** SLEPc/slepc4py 3.25.1 and PETSc/petsc4py 3.25.4; native and binding sources inspected and run in real-double and complex-double builds on 2026-09-13.
- **Locator:** `src/eps/impls/cg/lobpcg/lobpcg.c`, `src/eps/impls/davidson/`, `src/eps/interface/epsdefault.c`, and the Python EPS/BV bindings. Inspect HEP selection, smallest-real ordering, block/basis sizes, absolute convergence, native partial returns, projected Hermitian solves and evaluated residual prefixes. LOBPCG requires `n >= 5*block_size`; GD requires `nev+block_size <= ncv` and supplies the wider standard recovery path. GD monitors can contain unevaluated error placeholders even at the first unconverged column; its adapter reports only the converged residual prefix.
- **Repository role:** `slepc_solver.py` binds physical double actions, documented native parameters and progress. SLEPc owns iteration, orthogonalization, locking and restart. The ED consumer selects default or robust, checks the original requested frame, and owns physical accuracy, window expansion and coverage evidence.
- **Initial-space reuse:** [EPSSetInitialSpace](https://slepc.upv.es/release/manualpages/EPS/EPSSetInitialSpace.html) supplies a guess for each solve. The pinned LOBPCG initialization and Davidson `dvdinitv.c` consume the supplied block; this capability is method-specific and must not be inferred for every solver exposing that interface. ED expansion supplies retained vectors plus fresh directions; independent comparison calls remain random.
- **Applicability:** finite real symmetric or complex Hermitian ED. A PETSc process has one scalar build; independent Hamiltonian jobs and mixed-scalar qualification cases use separate processes. Native convergence and small residuals alone do not prove lowest-index coverage. Full small-spectrum energy and clustered-subspace comparisons, and separately scoped larger physical checks, qualify the selected calling policy. No project-owned eigensolver or platform optimization is implied.

### `Bruillard_Ortiz_S4_equivariantization@arxiv_1612_08769v2`

- **Source:** Paul Bruillard and Carlos M. Ortiz, [*Classification of Rank 5 Premodular Categories*](https://arxiv.org/pdf/1612.08769v2).
- **Pin:** arXiv:1612.08769v2, inspected 2026-09-12.
- **Locator:** Proposition 3.10 and its three-fermion equivariantization discussion, PDF pages 6--7.
- **Repository role:** motivates the non-symmetric S4-ring construction from a coherent S3 action on the pointed V4 three-fermion category. The explicit cochain and matrix conventions are project-local, checked on their entire finite domains; the paper is not a substitute for complete N/F/R verification.
- **Applicability:** the quoted classification concerns pseudo-unitary premodular categories. No classification, pivotal structure, modularity, census or novelty is inferred for arbitrary inputs. The implementation explicitly checks the size-three nonzero orbit and its order-two stabilizer, rather than inheriting the stabilizer name printed in the proof. Source-informed construction is not a source-blind model trial.

### `FLINT_qqbar_exact_equality@3.6.0`

- **Source:** FLINT developers, [`qqbar_equal_fmpq_poly_val`](https://github.com/flintlib/flint/blob/v3.6.0/src/qqbar/equal_fmpq_poly_val.c) and [`_qqbar_validate_uniqueness`](https://github.com/flintlib/flint/blob/v3.6.0/src/qqbar/validate_enclosure.c).
- **Pin:** FLINT 3.6.0 source, inspected 2026-09-10; the configured native library exposes the matching signatures.
- **Locator:** the exact polynomial-composition check and enclosing-box uniqueness test in the first function; interval-Newton uniqueness and exact/linear cases in the second.
- **Repository role:** the shared coefficient owner extends the equality criterion to relative towers. It checks the expected value's minimal polynomial at the proposed field coordinate exactly, then proves uniqueness in a certified box containing both embedded values. The tower identity argument is local; FLINT supplies the certified uniqueness primitive, not the coordinate proposal.
- **Applicability:** characteristic zero, a checked faithful embedding, exact polynomial remainder zero, and rigorous enclosures of both values. Mere overlap never proves equality. Precision refines until separation or certified uniqueness; failure is not a category verdict. Small explicit-arithmetic, wrong-conjugate, close-root and invalid-embedding controls qualify this boundary.

### `SciPy_low_energy_algorithms@1.18.0`

- **Source:** SciPy developers, SciPy 1.18.0 API manual: [`scipy.sparse.linalg.lobpcg`](https://docs.scipy.org/doc/scipy-1.18.0/reference/generated/scipy.sparse.linalg.lobpcg.html), [`scipy.linalg.eigh`](https://docs.scipy.org/doc/scipy-1.18.0/reference/generated/scipy.linalg.eigh.html), and [`scipy.sparse.linalg.eigsh`](https://docs.scipy.org/doc/scipy-1.18.0/reference/generated/scipy.sparse.linalg.eigsh.html).
- **Pin:** versioned SciPy 1.18.0 manual, inspected 2026-09-09; optional runtime dependency pinned to 1.18.0.
- **Locator:** `lobpcg` Parameters/Returns/Notes for initial blocks, `LinearOperator`/callable block products, smallest-eigenvalue selection, residual history and the `5k > n` dense fallback; `eigh` Parameters/Returns/Notes for ascending indexed subsets, repeated eigenvalues, EVR and the caller's Hermiticity obligation.
- **Repository role:** defines the software contracts used by the low-energy consumer. The sparse route's separate indexed calculation checks missing lowest indices and multiplicities. The matrix-free route supplies local-product block actions and refuses the dense fallback; independent starts and block expansion supply empirical stability diagnostics only. The complete NumPy reference supplies independent small-control spectral qualification.
- **Applicability:** finite unreduced real symmetric or complex Hermitian operators. The consumer verifies exact action Hermiticity before conversion and checks every returned vector. Conversion, residual and roundoff estimates are numerical diagnostics, not rigorous enclosures. Dense indexed coverage has an explicit memory limit; unavailable checks remain unresolved. Small-problem EVR vectors and its EVR guard are not algorithmically independent. Agreement across matrix-free starts and block sizes leaves lowest-index/multiplicity coverage unresolved, including consistent omissions. No sector reduction, bulk gap, topological degeneracy or phase conclusion follows from this reference.
- **Standard-solver audit, inspected 2026-09-10:** `eigsh` Parameters/Notes specify `which='SA'`, `LinearOperator`, `ncv`, relative eigenvalue tolerance and `ArpackNoConvergence`. The real symmetric path uses implicitly restarted Lanczos. Complex Hermitian `eigsh` delegates to general `eigs` and takes real eigenvalue parts; it is not a dedicated complex Hermitian Lanczos kernel. `lobpcg` remains a standard block Hermitian route for real and complex inputs. Library convergence does not establish complete degenerate-space coverage.
- **Native reproducibility audit, inspected 2026-09-12:** `eigsh`'s `rng` parameter, introduced in 1.17.0, controls native randomness separately from `v0`; its default draws operating-system entropy. The optional real-symmetric consumer seeds both and retains native partial counts. `tol=0` requests machine-precision eigenvalue stopping, while `maxiter` counts native updates. Independent physical residual and complete-reference state checks remain necessary; the interface is not a multiplicity certificate.

### `PRIMME_Python_Hermitian_interface@3.2.3`

- **Source:** PRIMME developers, [PRIMME Python 3.2.3 source distribution](https://pypi.org/project/primme/3.2.3/), including `primme.pyx` and the bundled native headers.
- **Pin:** version 3.2.3, inspected 2026-09-10; source archive SHA-256 `adc241c41a01adbf34d9975b2c14f58374de001f8b155a573628e99c11f67b47`. The qualification retains the unmodified source and locally built native binary bindings.
- **Locator:** `primme.pyx`, `eigsh`, lines 284--730: requested `k`, basis `ncv`, `maxiter` mapped to `maxMatvecs`, partial `initSize` returns, custom convergence callback and real/complex native dispatch. `src/primme/include/primme_eigs.h`, `primme_op_datatype` and `primme_preset_method`: explicit double precision and the minimum-time method.
- **Repository role:** defines the optional requested-count library interface and its work-accounting units. It supplies candidate eigenpairs through `dprimme` or `zprimme`; it does not supply scientific coverage authority. Native stopping limits can be crossed by a block iteration; actual counts are retained. The Python wrapper does not expose the native exit code, so array-count completion is not labelled native success.
- **Applicability:** finite real symmetric or complex Hermitian full-space action, checked by the physical compiler. All action, preconditioner, initial/native vectors and outputs use double precision. Partial outputs are neither padded nor promoted to complete windows. Residuals, normalization, independent counts, subspace joins and complement challenges retain their separate checks; no missing-state probability, lowest-index certificate or phase claim is inherited from the library.

### `Halko_Martinsson_Tropp_randomized_norm@arxiv_0909.4061v2`

- **Source:** Nathan Halko, Per-Gunnar Martinsson and Joel A. Tropp, [*Finding structure with randomness: Probabilistic algorithms for constructing approximate matrix decompositions*](https://arxiv.org/abs/0909.4061).
- **Pin:** arXiv:0909.4061v2; inspected 2026-09-10 through the [author manuscript](https://www.math.ucdavis.edu/~strohmer/courses/270/0909.4061.pdf).
- **Locator:** Section 4.3 and Lemma 4.1, a posteriori Gaussian norm estimates.
- **Repository role:** motivates independent random norm probes of a matrix-free polynomial. The repository derives its complex-Gaussian overlap probability and Chebyshev inversion explicitly in the numerical protocol; the real-Gaussian lemma's constants are not copied into the complex calculation.
- **Applicability:** a fixed operator/eigenvector and independent ideal Gaussian draws in exact arithmetic. Adaptive window changes require fresh streams and a union allocation. Floating actions, pseudorandom generation and the repository's sensitivity allowance do not yield a certified actual miss probability or an exact eigenvalue count.

### `vanDorsselaer_Hochstenbach_vanderVorst_extreme_bounds@SIMAX_2000`

- **Source:** J. L. M. van Dorsselaer, M. E. Hochstenbach and H. A. van der Vorst, [*Computing Probabilistic Bounds for Extreme Eigenvalues of Symmetric Matrices with the Lanczos Method*](https://epubs.siam.org/doi/10.1137/S0895479800366859).
- **Pin:** SIAM Journal on Matrix Analysis and Applications 22(3), 837--852 (2000); [retained institutional manuscript](https://pure.tue.nl/ws/portalfiles/portal/4384612/532451.pdf), inspected 2026-09-10.
- **Locator:** Section 5, Chebyshev polynomial bounds, and the discussion of extreme-eigenvalue misconvergence.
- **Repository role:** methodological review of why small Ritz residuals cannot rule out missed extreme eigenvalues and why a separate spectral bound is useful.
- **Applicability:** the repository's block Gaussian norm probe is its own construction, not an implementation of the paper's Lanczos confidence algorithm. First-kind Chebyshev estimates can be conservative; neither this citation nor observed convergence certifies the present floating-point implementation.

### `Li_Hermitian_perturbation@LAWN84_1996`

- **Source:** Ren-Cang Li, [*Relative Perturbation Theory: (I) Eigenvalue and Singular Value Variations*](https://www.netlib.org/lapack/lawnspdf/lawn84.pdf), LAPACK Working Note 84.
- **Pin:** January 1996 revision, inspected 2026-09-09; original note July 1994. The qualification evidence retains the consulted PDF bytes and digest.
- **Locator:** Theorem 4.3 and equation (4.3), printed page 21, especially the spectral-norm specialization for ordered eigenvalues of two Hermitian matrices.
- **Repository role:** supports the independent finite square-edge qualification control and the live commuting-Pauli interval counter. Complete reference eigenvalue multiplicities and an exact rational perturbation-norm bound fix a physical count below a separating threshold. Live adaptive allocation may use that physical count; the earlier qualification control kept it external to the solver. The numerical gap assessment additionally uses the Hermitian additive perturbation inequality after its own polar-frame residual construction; measured floating residuals do not become certified enclosures.
- **Applicability:** the unperturbed model, complete finite Hilbert space, Hermiticity and norm bound must be checked. A nonseparating bound is inconclusive. Numerical returned-subspace residual estimates are separate from the exact count; neither supplies general ordered-index coverage, a bulk gap or a phase conclusion.

### `Gottesman_stabilizer@quant-ph_9705052v1`

- **Source:** Daniel Gottesman, [*Stabilizer Codes and Quantum Error Correction*](https://arxiv.org/abs/quant-ph/9705052).
- **Pin:** arXiv:quant-ph/9705052v1; inspected PDF retained with the D qualification inputs.
- **Locator:** Section 3.2, printed page 18: dimension of the simultaneous eigenspace of an Abelian Pauli stabilizer; Section 3.4 for the binary description.
- **Repository role:** complete character enumeration for independent commuting Hermitian Pauli generators. Every character has multiplicity `2^(n-r)`; exact dependent-product signs remain part of the Hamiltonian.
- **Applicability:** full finite qubit tensor products, exact rational coefficients, and a complete enumeration within the declared sector/workspace budget. Unsupported local factors and incomplete enumeration supply no count. A reference multiplicity alone is not a perturbed ground-state degeneracy.

### `Aaronson_Gottesman_Clifford@quant-ph_0406196v5`

- **Source:** Scott Aaronson and Daniel Gottesman, [*Improved Simulation of Stabilizer Circuits*](https://arxiv.org/abs/quant-ph/0406196v5).
- **Pin:** arXiv:quant-ph/0406196v5, 18 June 2008; inspected 2026-09-10.
- **Locator:** Section III, printed page 4: phase, Hadamard and controlled-NOT updates of binary Pauli rows and their signs.
- **Repository role:** exact Clifford conjugation rules for a complete block decomposition of an optional Pauli reference preconditioner. Independent small dense matrices check every three-qubit Pauli and elementary gate, including signs and tensor order.
- **Applicability:** finite qubit Pauli sums with exact rational coefficients. Every reference block is retained; explicitly bounded omitted weak terms remain in the physical Hamiltonian. Reference diagonalization and positive inverse scaling accelerate the original eigensolver and do not certify physical spectral indices, degeneracy or a gap.

### `SLEPc_block_Rayleigh_Ritz@3.25.1`

- **Source:** SLEPc developers, [Eigenvalue Problem Solver manual](https://slepc.upv.es/release/documentation/manual/eps.html); [STR-10, *Davidson Type Subspace Expansions for the Linear Eigenvalue Problem*](https://slepc.upv.es/release/_downloads/33b50dff48e2dd15691576f9b9d823d9/str10.pdf).
- **Pin:** manual version 3.25.1 and inspected STR-10, retained with the D qualification inputs on 2026-09-09.
- **Locator:** manual “Projection Methods,” equation (4), and “Selecting the Eigensolver”; STR-10 Sections 1 and 4 for residual expansion, bounded search spaces and thick restart.
- **Repository role:** historical mathematical ingredients of the retired NumPy/SciPy block residual search, with optional positive diagonal or complete-reference preconditioning and soft retention of the working Ritz block. That implementation was not an SLEPc backend or a reproduction of its complete solver; current execution uses the standard native kernels above.
- **Applicability:** real symmetric or complex Hermitian operator actions and orthonormal search bases. Explicit basis/iteration limits and independent returned-pair checks remain necessary; convergence does not certify missing eigenvalues. SciPy 1.18.0 selects real or complex BLAS products without tall-basis conjugation copies. A preconditioner shift is an iterative choice, not a lower spectral bound.

### `Higham_floating_summation@1993`

- **Source:** Nicholas J. Higham, [*The Accuracy of Floating Point Summation*](https://nhigham.com/wp-content/uploads/2023/10/high93s.pdf), SIAM Journal on Scientific Computing 14(4), 783–799, [DOI 10.1137/0914050](https://doi.org/10.1137/0914050).
- **Pin:** published 1993 version; inspected 2026-09-25.
- **Locator:** section 2, equations (2.2)–(2.6), especially the order-independent error bound in terms of actual addends and their absolute magnitudes.
- **Repository role:** supports counting actual sparse-assembly contributions rather than all Hamiltonian terms. The orbit norm estimate, multiplication-depth accounting and factor 128 are repository choices, not conclusions of this paper.
- **Applicability:** standard floating arithmetic without overflow or underflow. The production complex projection allowance remains approximate; this reference supplies neither a certified operator enclosure nor spectral-index coverage.

### `Higham_Gershgorin_inertia@2022_11_22`

- **Source:** Nicholas J. Higham's secondary expositions [*What Is Gershgorin's Theorem?*](https://nhigham.com/2022/11/22/what-is-gershgorins-theorem/) and [*What Is the Inertia of a Matrix?*](https://nhigham.com/2022/12/06/what-is-the-inertia-of-a-matrix/); primary inertia source J. J. Sylvester, *A Demonstration of the Theorem that Every Homogeneous Quadratic Polynomial is Reducible by Real Orthogonal Substitutions to the Form of a Sum of Positive and Negative Squares*, Philosophical Magazine IV (1852), 138–142, [collected-paper reprint](https://webhomes.maths.ed.ac.uk/~aar/sylv/inertia.pdf).
- **Pin:** expositions dated 22 November and 6 December 2022, and the retained four-page Sylvester scan, inspected 2026-09-10. The scan's SHA-256 is `61759c31dcb053d5fb8e512c1703c5dfce279baa4348e8796a59e829d0822273`.
- **Locator:** Gershgorin Theorems 1 and 2 and the nonsingularity consequence; inertia Theorem 1 and the concluding complex-Hermitian extension; Sylvester's final paragraph on reprint page 381. The numerical protocol also gives the local nonsingularity and congruence proof used here.
- **Repository role:** strict diagonal dominance excludes a zero eigenvalue throughout removal of the off-diagonal part. An invertible rational congruence therefore gives an exact negative-eigenvalue count from the diagonal signs. The repository verifies invertibility and dominance using integer numerators in every reference block, then applies the separately referenced Weyl perturbation bound.
- **Applicability:** complete finite Hermitian blocks, exact rational entries and strict checked inequalities. Floating coordinates propose a rational basis only. The repository's range-checked binary64 limb products are its own integer-kernel construction, qualified against Python integer products; no ordinary rounded eigensolver result is accepted as an exact count. Failure of an inequality or range check is inconclusive.

### `Pedrocchi_physical_Majorana_parity@arxiv_1105_4573v2`

- **Source:** Fabio L. Pedrocchi, Stefano Chesi and Daniel Loss, [*Physical solutions of the Kitaev honeycomb model*](https://arxiv.org/html/1105.4573v2), Physical Review B 84, 165414 (2011), DOI [10.1103/PhysRevB.84.165414](https://doi.org/10.1103/PhysRevB.84.165414).
- **Pin:** arXiv:1105.4573v2, 24 October 2011; versioned full text inspected 2026-09-10.
- **Locator:** Section II, equations (2)--(5), for the quadratic Majorana convention; Section III, equations (9)--(10), and Appendix A for the occupation-parity change under an orthogonal Majorana transformation and physical projection.
- **Repository role:** motivates the complete gauge/parity reference method and the explicit wrong-parity controls. The repository gives a local bond-algebra proof for connected simple cubic Pauli graphs, and computes the global product sign directly instead of importing the paper's torus-labeling formula.
- **Applicability:** rational two-body Pauli bonds with three distinct axes at every vertex. All gauge characters and their required parity are retained. The repository uses positive eigenvalues of `iA`, half the paper's positive eigenvalues of `2iA`; other physical terms enter a separately justified exact norm bound. Integer Pfaffians, complete spin-spectrum controls and exact interval checks supply the implementation's own qualification. No vortex-free ground-state assumption or physical phase conclusion is inherited.

### `Ostrik_FPdim_d_number@arxiv_0810_3242v2`

- **Source:** Victor Ostrik, [*On formal codegrees of fusion categories*](https://arxiv.org/abs/0810.3242) (2008).
- **Pin:** arXiv:0810.3242v2.
- **Locator:** Theorem 1.2 and Corollary 1.3; Section 2.2, Example 2.4 and Lemma 2.6 for the central based-ring element; Section 2.3, Lemma 2.7 for the equivalent quotient-of-conjugates and minimal-polynomial coefficient-divisibility criteria.
- **Repository role:** `FPdim(C)` is a d-number for every fusion category, so an exact failure is a categorifiability obstruction.
- **Applicability:** the implementation must establish the exact Frobenius--Perron dimension as an algebraic integer and decide a Lemma 2.7 criterion exactly. The current cheap obstruction uses condition (v): for the monic minimal polynomial `x^n + a_1 x^(n-1) + ... + a_n`, every `a_n^i` must divide `a_i^n`. An undecidable algebraic-number operation remains unresolved.
- **Computational reduction:** after full based-ring validation, the primary checker obtains `FPdim(C)` as the Perron root of multiplication by `sum_a a a*`. Its positive dimension vector proves the spectral-radius choice even for reducible group-ring operators. The independent Nemo replay retains per-object roots and their squared sum; neither route infers category existence.

### `Kac_Peterson_affine_modular_S@doi_10.1016_0001-8708_84_90032-X`

- **Source:** Victor G. Kac and Dale H. Peterson, [*Infinite-dimensional Lie algebras, theta functions and modular forms*](https://doi.org/10.1016/0001-8708(84)90032-X), *Advances in Mathematics* 53 (1984), 125--264.
- **Pin:** published version, DOI 10.1016/0001-8708(84)90032-X.
- **Locator:** Sections 4.4--4.5, the modular transformation properties and matrix of affine string functions.
- **Repository role:** source for the affine Weyl alternating-sum modular `S` construction used by the WZW determination station.
- **Applicability:** root lengths, Weyl-vector coordinates, level, dual Coxeter number, integrable-weight condition, phase sign, and normalization are repository-declared conventions and are checked independently; this source alone does not certify a rounded numerical fusion coefficient.

### `Verlinde_fusion_from_modular_S@doi_10.1016_0550-3213_88_90603-7`

- **Source:** Erik Verlinde, [*Fusion rules and modular transformations in 2D conformal field theory*](https://doi.org/10.1016/0550-3213(88)90603-7), *Nuclear Physics B* 300 (1988), 360--376.
- **Pin:** published version, DOI 10.1016/0550-3213(88)90603-7.
- **Locator:** equations (3.11)--(3.13), including the simultaneous diagonalization and fusion-coefficient identification.
- **Repository role:** original modular-`S` fusion formula used by the WZW determination station.
- **Applicability:** the original paper presents equation (3.13) as a conjectural general RCFT identification. Any theorem-level autoTQFT use must additionally bind a proof in the applicable affine-VOA or modular-category setting and check its hypotheses; the current numerical station is validation evidence, not a standalone certificate lane.

### `Bonderson_SU2k_q6j_FR@caltech_thesis_2007`

- **Source:** Parsa H. Bonderson, [*Non-Abelian Anyons and Interferometry*](https://doi.org/10.7907/5NDZ-W890), PhD thesis, California Institute of Technology (2007).
- **Pin:** CaltechTHESIS record 2447, DOI 10.7907/5NDZ-W890.
- **Locator:** Section 5.4, pages 81--82, the displayed `SU(2)_k` fusion, quantum-`6j` `F`, and `R` formulae.
- **Repository role:** explicit convention source for the positive-chiral `A1` WZW `N/F/R` constructor and its independent reconstruction.
- **Applicability:** Bonderson uses half-integer spins and `q_B=exp(2*pi*i/(k+2))`; autoTQFT uses doubled spins and `q=q_B^(1/2)=exp(pi*i/(k+2))`, with `zeta=exp(2*pi*i/(8(k+2)))`. The code records this translation and independently checks every exact pentagon and both hexagons, so the thesis is a formula/convention source rather than verifier authority.

### `Ardonne_Finch_Titsworth_metaplectic_FR@arxiv_1608_03762v2`

- **Source:** Eddy Ardonne, Peter E. Finch, and Matthew Titsworth, [*Classification of Metaplectic Fusion Categories*](https://arxiv.org/abs/1608.03762) (2016; revised 2019).
- **Pin:** arXiv:1608.03762v2.
- **Locator:** Sections 4.1--4.3, especially the displayed `so(2p+1)_2` fusion rules, equations defining `A`--`E` and `J/G/H/H'`, the reduced `F`-matrix table and rotation relation, and the scaling-dimension and sign formulas for `R`.
- **Repository role:** supplies the explicit fusion, associator, and braiding formulas for the fixed odd-metaplectic `so(5)_2` symmetry-constructor feasibility member.
- **Applicability:** the repository specializes only to `(p,r,kappa,lambda)=(2,1,1,1)`, fixes `q=exp(pi*i/5)` by an exact cyclotomic embedding, preserves the source label/channel order, and passes its complete serialized `N/F/R` output to the ordinary exact verifier. A fixed output hash is not a mathematical acceptance condition. That verifier independently proves all 65,946 applicable pentagon predicates and 7,224 hexagon predicates; SP2 separately computes identity. This use neither establishes the paper's whole classification inside autoTQFT nor grants family exhaustion, novelty, external comparison, admission, release, writer, or product authority.

### `Turaev_Vainerman_TY_associator@arxiv_1009_1798v2`

- **Source:** Vladimir Turaev and Leonid Vainerman, [*The Tambara-Yamagami categories and 3-manifold invariants*](https://arxiv.org/abs/1009.1798).
- **Pin:** arXiv:1009.1798v2.
- **Locator:** Section 1.1, the displayed fusion rules and seven normal-basis associativity formulas immediately following the definition of `TY(A,chi,nu)`.
- **Repository role:** supplies the shared complete normal-basis N/F materializer in `completion.tambara_yamagami`, consumed by the V4/E3 braided constructors and the C4 fusion constructor.
- **Applicability:** V4/E3 use nondegenerate symmetric sign bicharacters and `tau=nu/sqrt(|A|)`. C4 uses `chi(a,b)=i^(p*a*b)`, `p=1,3`, and `tau=±1/2`. The all-noninvertible associator uses `tau/chi(e,f)`; inverse and direct characters coincide only in the sign-valued cases. The ordinary verifier checks the complete fusion presentation. The citation grants no verification, identity, braiding, census, novelty or release authority.

### `Braunling_pointed_braided_quadratic_cocycle@arxiv_2005_05243v1`

- **Source:** Oliver Braunling, [*Quinn's formula and abelian 3-cocycles for quadratic forms*](https://arxiv.org/abs/2005.05243) (2020).
- **Pin:** arXiv:2005.05243v1.
- **Locator:** Theorem 2.4 for the Eilenberg--Mac Lane trace isomorphism; Theorem 8.1, especially equations (8.1)--(8.2), for the finite direct-sum parameter ranges and explicit multiplicative associator `h` and braiding `c` representatives.
- **Repository role:** supplies the finite-abelian quadratic-form parameterization and complete pointed braided `F/R` formulas for the bounded `V4=(Z/2)^2` nontrivial-associator symmetry stratum.
- **Applicability:** specialize both cyclic orders to `2`, so `p^(0),p^(1)` each range over `0,1,2,3` and `q^(0,1)` ranges over `0,1`, giving 32 labelled parameter points. Coordinates use representatives `0,1`; the source's multiplicative `h(x,y,z)` is translated to the repository scalar associator `F`, and `c(x,y)` to scalar `R`. The constructor must encode every fourth root exactly and check the specialization locally; the ordinary exact verifier independently checks every pentagon and both hexagon families, and SP2 separately computes category identity/equivalence. The 32-point source parameter cover is not an automorphism quotient, external novelty result, admission, release, family census beyond the declared stratum, or product authority.

### `Siehler_braided_neargroup_formulas@arxiv_math_0011037v1`

- **Source:** Jacob Siehler, [*Braided Near-group Categories*](https://arxiv.org/abs/math/0011037).
- **Pin:** arXiv:math/0011037v1.
- **Locator:** Theorem 1.2 and Sections 2.2--2.3, especially the displayed `sigma_0`, `sigma_1`, `sigma_2`, and `sigma_3` formulas and their equations (1)--(10).
- **Repository role:** supplies the elementary-abelian-2-group braiding criterion, normal-form square-root parameters and braiding formulas for V4/E3. Its necessary direction also supplies the selected N-only obstruction for a TY ring with a non-elementary abelian group.
- **Applicability:** V4/E3 have order `2^2`/`2^3`; every retained `chi` is symmetric and nondegenerate. Generator square roots use `delta` signs and the final square root uses `epsilon`. The `sigma_1=sigma_2` translation, quadratic-refinement and reduced Fourier identities are checked exactly; complete presentations still require the ordinary verifier. The 64/896 labelled parameters are not a category-equivalence quotient or a general census.
  For the necessary-condition consumer over C, both checkers first prove all
  based-ring axioms and recognize the complete abelian group multiplication,
  absorption products and `m*m=sum_g g`. A displayed element with
  `g*g != unit` rules out every braiding by Theorem 1.2(1), independently of
  F coordinates. It never refutes fusion categorification or asserts a
  braiding for a group that passes. Nonabelian or unmatched tensors do not
  acquire this particular theorem-backed obstruction.

### `Thornton_braided_neargroup@arxiv_1102_4640v1`

- **Source:** Josiah Thornton, [*On braided near-group categories*](https://arxiv.org/html/1102.4640v1).
- **Pin:** arXiv:1102.4640v1, inspected 2026-09-12; the source lists no later version.
- **Locator:** Proposition 1.4 and Theorem 1.5, with proofs in Sections 3.3--4.5.
- **Repository role:** supplies the necessary braiding obstruction for a near-group ring with noninvertible multiplicity equal to group order greater than one.
- **Applicability:** fusion categories over the complex numbers. Both checkers first prove the based-ring axioms, then recognize every coefficient of the group law, absorption products and noninvertible square. Python uses sparse products; the independent native control uses dense triples. The obstruction applies only to braided/modular targets, never fusion nonexistence. Other multiplicities, pointed rings and unmatched tensors remain outside this selected criterion; no braiding existence, external-record disposition or release follows.

### `Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1`

- **Source:** David E. Evans and Terry Gannon, [*Near-group fusion categories and their doubles*](https://arxiv.org/abs/1208.1500).
- **Pin:** arXiv:1208.1500v1.
- **Locator:** Theorem 1, equations (2.4)--(2.6), for the Cuntz generators and endomorphism action; Proposition 1 for the reconstruction's sufficient premises; Corollary 5, equations (3.2)--(3.6), for the `n'=n` reduction and exact automorphism equivalence. Its following computational paragraph motivates solving linear source equations before the nonlinear remainder. Proposition 6 and Table 2 supply bounded calibration context, not exact input values. Equation (4.5), the proof of Theorem 5(a) and Section 4.3 specify invertible half-braidings, including their uniqueness for `n'=n`. Section 4.3, equations (4.48)--(4.58), and Section 4.4, Conjecture 2, motivate noninvertible central-lift candidates; the latter's `n+4` pattern is not an exhaustive phase theorem for a stored input.
- **Repository role:** fixes the finite-abelian source convention and normal-gauge F construction. The [complete source-proof boundary](design/multiplicity.md#complete-near-group-source-proof) uses sufficient reconstruction inside ordinary closed-object verification and retention; it is not a separate archive or an unintegrated pilot. The same source convention supports exact branch automorphisms and phase/linear-first proposal research. The [invertible central-lift study](reports/method-development-loop-2026-09-17.md#original-near-group-invertible-central-lifts--2026-09-29) independently checks actual stored-gauge half-braidings; the existence context does not supply those coordinates or a complete center.
- **Applicability:** the explicitly selected proof checks the positive dimension root, nondegenerate symmetric unitary pairing, all source equations, complete N/F domain and every supplied normal-gauge F coordinate, including zeros and multiplicity indices. The qualified full basis-change binding discharges invertibility and pentagons; source validation or formula generation alone does not. Bad auxiliary source/gauge is unresolved without implicit generic fallback; R retains its full ordinary checks. The retained source can support the separately scoped Corollary-5 comparison, not automatic identity, family coverage, novelty or physical qualification. The [qualification](reports/source-question-admission-audit-2026-09-11.md#source-theorem-coherence-qualification) and [unified proof consumer](reports/p1r-release-target-review-2026-09-21.md#one-retained-near-group-proof--2026-09-27) record distinct mathematical and implementation evidence.

### `Ciamprone_Giannone_Pinzari_KLF@arxiv_2101.10016v15`

- **Source:** Sergio Ciamprone, Marco Valerio Giannone, and Claudia Pinzari, [*Weak quasi-Hopf algebras, C*-tensor categories and conformal field theory, and the Kazhdan-Lusztig-Finkelberg theorem*](https://arxiv.org/abs/2101.10016v15).
- **Pin:** arXiv:2101.10016v15, revised 8 June 2026; inspected [version-15 PDF](https://arxiv.org/pdf/2101.10016v15), SHA-256 `9745a0fae2453be2afc907742db7499b80aa06fa1286af47bb5608b8d1553e37`.
- **Locator:** Theorem 2.11(c), specialized to type `A1` and physical levels `k=1,2,3,4`; with `l=k+2`, these use `(l,q)=(3,exp(+pi*i/3)),(4,exp(+pi*i/4)),(5,exp(+pi*i/5)),(6,exp(+pi*i/6))`.
- **Repository role:** retained scientific-review basis for the braided equivalences connecting the unextended affine source subjects `Rep_HL(V_sl2,k)`, for `k=1,2,3,4`, to the corresponding quantum-group fusion categories after each repository exact convention and presentation hypothesis is joined. The unused approval-document producers are retired; this reference alone is not an executable external match.
- **Applicability:** the theorem is used only for the eight exact `A1_k`/`kmA1_k` source occurrences at `k=1,2,3,4` and their validated positive-chiral `N/F/R` handoff endpoints. Although the cited theorem is ribbon braided, the repository grants only braided-category equivalence because these bridge endpoints do not bind the additional ribbon data. It does not authenticate a database occurrence, classify any other Kac or Gannon--Höhn record, join a discovery candidate, or grant UMTC, novelty, admission, release, census, or source-completeness authority.

### `Schellekens_Kac_manual@version_7`

- **Source:** Bert Schellekens, [*Kac Manual*](https://www.nikhef.nl/~t58/KacMan.pdf), linked from the [official Kac program page](https://www.nikhef.nl/~t58/kac.html).
- **Pin:** manual for Kac program version 7.0; inspected PDF SHA-256 `c0d67370aa53d4a71ffe580b86930a4038c7a35f322466575df4768ead29061f`.
- **Locator:** Getting started and Sections 1, 1.3, and 2.1: `Algebra Type [rank r] [level k]` creates the untwisted affine algebra, while `Current` is the separate simple-current extension operation.
- **Repository role:** retained source-coordinate semantics for interpreting the exact Kac commands `Algebra A 1 k`, for `k=1,2,3,4`, as the corresponding unextended affine `A1` subjects in the reviewed braided theorem route. The old approval envelopes are not current comparison consumers.
- **Applicability:** this manual distinguishes each approved base-algebra command from a later `Current` extension. The Kac locator does not encode global form or chirality. The manual does not prove a braided, ribbon, or UMTC equivalence; authenticate a generated record; extend the interpretation beyond the four exact bridge coordinates or to other Kac roles; or grant matching, novelty, admission, release, census, or source-completeness authority.

### `EGNO_braiding_hexagons@tensor_categories_2015_def_8_1_1`

- **Source:** Pavel Etingof, Shlomo Gelaki, Dmitri Nikshych, and Victor Ostrik, [*Tensor Categories*](https://math.mit.edu/~etingof/egnobookfinal.pdf), Mathematical Surveys and Monographs 205, AMS (2015).
- **Pin:** published first edition, DOI 10.1090/surv/205; author-final AMS-version PDF used for locator replay.
- **Locator:** Definition 8.1.1 and equations (8.1)--(8.2); Exercise 8.1.6 for the unit-braiding identities.
- **Repository role:** supplies the categorical braiding definition, its two hexagon identities, and the strict-unit braiding identities used by the exact R local-validity slice.
- **Applicability:** the repository's ordered `Hom(c,a tensor b)` source rows, `Hom(c,b tensor a)` target columns, matrix multiplication direction, strict-unit reconstruction, and vertex-gauge formula are an explicit local coordinate translation and are checked independently. The source does not validate that translation, prove completeness of an incoming table, compute joint F/R equivalence, or imply ribbon, modular, unitary, novelty, census, admission, or product claims.

### `EGNO_modular_S_twist_projective_data@tensor_categories_2015_sections_8_13_8_17`

- **Source:** Pavel Etingof, Shlomo Gelaki, Dmitri Nikshych, and Victor Ostrik, [*Tensor Categories*](https://doi.org/10.1090/surv/205), Mathematical Surveys and Monographs 205, AMS (2015), MR3242743.
- **Pin:** published first edition, DOI 10.1090/surv/205; inspected [author-final PDF](https://math.mit.edu/~etingof/egnobookfinal.pdf), 3,067,397 bytes, SHA-256 `a40d076197b666d8b3b231ac59748a95f9b311d49ce57f4024c0da8308796db3`.
- **Locator:** Definitions 8.13.1--8.13.4 and Proposition 8.13.8, printed pages 224--225; Theorem 8.16.1 and Remarks 8.16.2--8.16.4, printed page 231; Definitions 8.17.1 and 8.17.3 plus Proposition 8.17.2, printed page 232.
- **Repository role:** fixes the categorical `S` trace and balancing conventions, the twist scalar, the inverse-twist diagonal modular-group generator, the projective normalization boundary, and the distinction between a modular datum and its categorical realization.
- **Applicability:** the repository must first verify the exact premodular/modular child and its spherical/ribbon hypotheses, translate its stored `F/R` convention to the cited trace and balancing equations, and then apply the separately accepted AnyonWiki translation `theta=exp(2*pi*i*h)` and `S_AW(a,b)=s_EGNO(dual(a),b)/D`. It must serialize the complete label-indexed standard and source-facing exact results and replay that derivation independently. The citation does not define AnyonWiki's otherwise blank global twist-factor page, authenticate an external value, prove categorifiability of a ring-level datum, make modular data a complete category invariant, or grant source-correctness, mapping, external-error, disposition, release, writer, product, novelty, census, or union authority.

### `EGNO_modular_Galois_normalization@tensor_categories_2015_sections_8_14_8_15`

- **Source:** Pavel Etingof, Shlomo Gelaki, Dmitri Nikshych, and Victor Ostrik, [*Tensor Categories*](https://doi.org/10.1090/surv/205), AMS (2015); [author-final PDF](https://math.mit.edu/~etingof/egnobookfinal.pdf).
- **Pin:** published first edition, DOI 10.1090/surv/205; author-final PDF identity recorded in the adjacent EGNO entries.
- **Locator:** proof of Theorem 8.14.7, Definition 8.15.1, Equations (8.57) and (8.60), printed pages 228--230.
- **Repository role:** bounds modular Galois transformation laws and central-charge normalization.
- **Applicability:** transport ribbon data and record the output normalization; the signed-permutation description of normalized S does not supply an identical permutation law for every datum or preserve a unitary profile.

### `EGNO_braided_implies_commutative_grothendieck_ring@tensor_categories_2015_remark_4_14_9`

- **Source:** Pavel Etingof, Shlomo Gelaki, Dmitri Nikshych, and Victor Ostrik, [*Tensor Categories*](https://doi.org/10.1090/surv/205), Mathematical Surveys and Monographs 205, AMS (2015), MR3242743.
- **Pin:** published first edition, DOI 10.1090/surv/205; inspected [author-final PDF](https://math.mit.edu/~etingof/egnobookfinal.pdf), 3,067,397 bytes, SHA-256 `a40d076197b666d8b3b231ac59748a95f9b311d49ce57f4024c0da8308796db3`.
- **Locator:** Remark 4.14.9, printed page 85, in Section 4.14.
- **Repository role:** supplies the exact-negative route premise that a braided tensor category has commutative Grothendieck ring.
- **Applicability:** for a complete exact fusion tensor of a proposed complex braided fusion category, the local checker expands `[a][b]` and `[b][a]` in the simple-class `Z`-basis and mechanically compares every coefficient, deriving the required equations `N_ab^c = N_ba^c`; one exact violation is an existence obstruction for that tensor. The citation does not authenticate an external source Boolean, prove that source data are correct, establish source or union completeness, choose an external-error disposition, or grant release, admission, writer, or product authority.

### `EGNO_frobenius_perron_dimension@tensor_categories_2015_section_3_3`

- **Source:** Pavel Etingof, Shlomo Gelaki, Dmitri Nikshych, and Victor Ostrik, [*Tensor Categories*](https://doi.org/10.1090/surv/205), Mathematical Surveys and Monographs 205, AMS (2015), MR3242743.
- **Pin:** published first edition, DOI 10.1090/surv/205; inspected [author-final PDF](https://math.mit.edu/~etingof/egnobookfinal.pdf), 3,067,397 bytes, SHA-256 `a40d076197b666d8b3b231ac59748a95f9b311d49ce57f4024c0da8308796db3`.
- **Locator:** Section 3.3, Definition 3.3.3, Proposition 3.3.6, and Definition 3.3.12, printed pages 53--55.
- **Repository role:** supplies the exact definition of the Frobenius--Perron value of a basis element as the largest nonnegative eigenvalue of its nonnegative multiplication matrix, the unique positive ring character theorem, and the total fusion-ring dimension `sum_X FPdim(X)^2`.
- **Applicability:** both implementations first prove that the complete labelled nonnegative-integer tensor is a unital based ring. They then reconstruct every integer multiplication matrix and its exact Perron root; the independent Julia path also works directly in `QQBar`. Page symbolic expressions are parsed under a closed source grammar and compared as exact algebraic numbers. Finite decimals are checked only as unique-nearest approximations in strict half-last-place intervals and are never promoted to exact values. The citation does not authenticate AnyonWiki, validate a source formula by itself, turn a mismatch into an external-error verdict, or grant record-disposition, reproduction, release, writer, product, novelty, or census authority.

### `EGNO_invertible_objects@tensor_categories_2015_section_2_11`

- **Source:** Pavel Etingof, Shlomo Gelaki, Dmitri Nikshych, and Victor Ostrik, [*Tensor Categories*](https://doi.org/10.1090/surv/205), AMS (2015).
- **Pin:** published first edition; inspected [author-final PDF](https://math.mit.edu/~etingof/egnobookfinal.pdf).
- **Locator:** Section 2.11, Definition 2.11.1, Example 2.11.2 and Proposition 2.11.3, printed pages 43–44.
- **Repository role:** identifies invertible simple objects by two-sided tensor inverse and their closure under tensor product and duality. The N-only structural query extracts their complete labelled multiplication and inverse tables for full-subcategory selection; in Rep(G) these are the one-dimensional representations, not generally G itself.
- **Applicability:** the category interpretation requires a separately verified fusion category. The query checks exact nonnegative integer N, both inverse products without extra summands, and the full extracted group table, including unit and associativity. Abelianity is computed, not assumed from a family label. F/R, the validity of the ambient category, group-isomorphism canonicalization, grading and physical symmetry actions are not established here. Ordinary completion and verification still owns every selected complete child.

### `EGNO_center_tensor_product@tensor_categories_2015_equation_7_42`

- **Source:** Pavel Etingof, Shlomo Gelaki, Dmitri Nikshych and Victor Ostrik, [*Tensor Categories*](https://doi.org/10.1090/surv/205), AMS (2015); [author-final PDF](https://math.mit.edu/~etingof/egnobookfinal.pdf).
- **Pin:** published first edition (2015), DOI 10.1090/surv/205; inspected author-final text.
- **Locator:** Section 7.13, Definition 7.13.1, equation (7.42) and Exercise 7.13.2, printed page 162.
- **Repository role:** supplies closure of half-braidings under tensor product for the original-gauge rho search reduction. The finite study separately checks every coordinate of the tensor transports and their invertible action.
- **Applicability:** the parent is a complete proved fusion category and the tensoring objects have separately qualified full half-braidings and tensor closure. The book uses `gamma_X: X tensor Z -> Z tensor X`; the study uses its inverse, expands the inverse of (7.42), and checks the actual source-row F convention. Tensoring reconstructs symmetry-related center objects, not gauge-equivalent half-braidings or tensor autoequivalences of the parent. The theorem supplies no missing rho solution, full center data, category identity, novelty or physical interpretation.

### `EGNO_centralizer@tensor_categories_2015_section_8_20`

- **Source:** Pavel Etingof, Shlomo Gelaki, Dmitri Nikshych, and Victor Ostrik, [*Tensor Categories*](https://doi.org/10.1090/surv/205), AMS (2015).
- **Pin:** published first edition; inspected [author-final PDF](https://math.mit.edu/~etingof/egnobookfinal.pdf).
- **Locator:** Section 8.20, Definition 8.20.1, equation (8.73) and the centralizer paragraph on printed page 239; Corollary 8.20.10 on printed page 243.
- **Repository role:** supplies double braiding as the centralizing condition and the centralizer of a full fusion subcategory. The shared scalar/matrix query intersects its complete pair relation to select centralizers; a selected subcategory's own center is its intersection with that centralizer. The existing full-subcategory consumer accepts complete scalar or matrix parents under their explicit NF/NFR profiles. Selection remains conditional on parent validity, and each constructed child receives ordinary complete verification; the query alone neither constructs nor proves a category.
- **Applicability:** a separately verified complete braided fusion category in the declared strict-unit convention. Scalar multiplication permits an unordered pair check; matrices compare every entry of both ordered products with the identity, retaining original-basis counterexamples. Complete N/R coordinate accounting and commutative fusion multiplicities are checked before matrix arithmetic, without rescanning F; complete category validity remains a separate premise. Sparse multiplication omits zero terms, not predicates. Independent dense multiplication controls share the existing exact input codec; they are not independent category-verifier evidence. Unsupported selected-field arithmetic remains uncomputed. The query is conditional structure, not validity, ribbon/modular/physical-symmetry qualification or ambient coverage.

### `EGNO_full_fusion_subcategory@tensor_categories_2015_section_4_11`

- **Source:** Pavel Etingof, Shlomo Gelaki, Dmitri Nikshych and Victor Ostrik, [*Tensor Categories*, author-final edition](https://math.mit.edu/~etingof/egnobookfinal.pdf).
- **Pin:** AMS first edition (2015), DOI [10.1090/surv/205](https://doi.org/10.1090/surv/205).
- **Locator:** Definition 4.11.1 and Corollary 4.11.4, printed page 80.
- **Repository role:** motivates full subcategory selection by a set of simples containing the unit, duals and every tensor-product summand, with inherited associator and braiding.
- **Applicability:** complete scalar or matrix N/F and N/F/R parents; the constructor explicitly checks the selected set and every child coordinate. The ordinary verifier still checks the complete child; no parent validity, physical symmetry action, ambient coverage or novelty follows from the citation. Unit/dual/product closure is locally extensive, monotone and idempotent; enumeration of its closed sets uses the separately bound Next-Closure algorithm and exhaustive-subset controls.

### `Borchmann_NextClosure@arxiv_1111_3975v2_theorem_1`

- **Source:** Daniel Borchmann, [*A Generalized Next-Closure Algorithm — Enumerating Semilattice Elements from a Generating Set*](https://arxiv.org/pdf/1111.3975v2).
- **Pin:** arXiv:1111.3975v2.
- **Locator:** Section 2, Theorem 1 and the closure-of-empty starting condition, pages 2–3. This section restates Ganter's original finite closure algorithm; the later semilattice generalization is not used.
- **Repository role:** enumerate every unit/dual/tensor-closed simple set once in lectic parent-basis order, retaining only the current set and trial closure. Agent selection can stop after a requested page; complete structural-evidence consumers sort the same complete iterator in their established rank/basis order.
- **Applicability:** a finite labelled based ring, separately verified as a category when interpreted as fusion subcategories. The local closure includes the unit and both tensor-product orientations and is extensive, monotone and idempotent. Exhaustive independent controls check the whole closure lattice, including noncommutative support and multiplicity. A page does not give total count before exhaustion, category validity, a category-equivalence quotient or novelty. Enumeration still has output-dependent total cost; no polynomial total-census bound is claimed.

### `EGNO_graded_group_double@tensor_categories_2015_examples_8_5_4_8_5_6`

- **Source:** Pavel Etingof, Shlomo Gelaki, Dmitri Nikshych and Victor Ostrik, [*Tensor Categories*, author-final edition](https://math.mit.edu/~etingof/egnobookfinal.pdf).
- **Pin:** AMS first edition (2015), DOI [10.1090/surv/205](https://doi.org/10.1090/surv/205).
- **Locator:** Examples 8.5.4 and 8.5.6, printed pages 207--208; equation (8.17).
- **Repository role:** selected untwisted finite-group double constructions use conjugation-equivariant graded modules, conjugacy-class/centralizer representations, and braiding sending a homogeneous tensor to the grade action followed by exchange.
- **Applicability:** selected finite-group inputs over characteristic zero, including S4. Full group laws, grade covariance, character orthogonality, dimension sums, tensor splitting and all F/R coordinates are checked locally. The ordinary complete verifier remains mandatory. Construction lineage does not prove identity, novelty, a physical symmetry or a ribbon/TQFT interpretation. Matrix fusion metrics use the separately derived local inverse-transpose Gram identity, not a convention inferred from this source.

### `EGNO_graded_associator@tensor_categories_2015_example_2_3_8`

- **Source:** Pavel Etingof, Shlomo Gelaki, Dmitri Nikshych and Victor Ostrik, [*Tensor Categories*, author-final edition](https://math.mit.edu/~etingof/egnobookfinal.pdf).
- **Pin:** AMS first edition (2015), DOI [10.1090/surv/205](https://doi.org/10.1090/surv/205); inspected 2026-09-25.
- **Locator:** Example 2.3.8 and Exercise 2.3.9, printed page 28, equations (2.18)--(2.21).
- **Repository role:** the optional graded splitting-basis proof realizes complete F in finite-group graded vector spaces with the supplied ambient associator. The exact group laws, complete normalized nonzero 3-cocycle, grade-preserving binary splittings and every triple-tree equality are checked, not inherited from a constructor or a family name.
- **Applicability:** values describe the actual left-to-right ambient associator, not its inverse. The local injective-tree argument transfers its checked pentagon to all category coefficients; original complete-input, rigidity, F invertibility and requested R checks remain mandatory. This sufficient certificate supplies no representation, identity, unitarity, physical interpretation or novelty claim.

### `EGNO_based_ring_adjoint_universal_grading@tensor_categories_2015_section_3_6`

- **Source:** Pavel Etingof, Shlomo Gelaki, Dmitri Nikshych, and Victor Ostrik, [*Tensor Categories*](https://doi.org/10.1090/surv/205), Mathematical Surveys and Monographs 205, AMS (2015), MR3242743.
- **Pin:** published first edition, DOI 10.1090/surv/205; inspected [author-final PDF](https://math.mit.edu/~etingof/egnobookfinal.pdf), 3,067,397 bytes, SHA-256 `a40d076197b666d8b3b231ac59748a95f9b311d49ce57f4024c0da8308796db3`.
- **Locator:** Definition 3.6.1, Proposition 3.6.2, Lemma 3.6.3, Theorem 3.6.4, and Definitions 3.6.5--3.6.7, printed pages 60--61, in Section 3.6.
- **Repository role:** supplies the adjoint based-subring construction, its indecomposable based-bimodule decomposition, the induced canonical universal-grading group law, and the upper central series of a finite based ring.
- **Applicability:** the external primary and independent profiles first prove that their complete labelled tensor is a unital based ring with exact duality. The primary adjoint/connected-component/group algorithm is shared with the live retained-category query, whose category interpretation requires separately verified input validity. This N-only query checks shape, unit, duals and the complete induced group, without running the unrelated full subring census or reading F/R. The independent algorithm uses exhaustive subsets and the `xy*` relation. A grading group is not the invertible-object group, and a nonneutral component need not be a fusion subcategory. Upper-series and full-census claims still run their complete algorithms. The source does not authenticate an external page, prove a category exists, or grant physical-symmetry, reproduction, release, writer, product or novelty authority.

### `Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1`

- **Source:** Orit Davidovich, Tobias Hagge, and Zhenghan Wang, [*On Arithmetic Modular Categories*](https://arxiv.org/abs/1305.2229) (2013).
- **Pin:** arXiv:1305.2229v1.
- **Locator:** Section 3, equations (24)--(26), and Section 4.1, printed pages 46--48: displayed gauge and based-ring relabelling actions and the orbit/equivalence correspondence. The separate stabilizer paragraph is not a full-stabilizer dependency of the implementation.
- **Repository role:** supplies fusion-coordinate conventions for independent pentagon transcription and the simultaneous `F/R` gauge and finite relabelling actions. Exact pair decisions check those equations directly; they need neither a global quotient nor identification of the full stabilizer.
- **Applicability:** translate `R` indices to `R_target = U_ab R_source U_ba^-1` and check the complete conventions. Scalar coboundaries fix F/R by local cancellation, but they need not exhaust the fusion stabilizer: the native V4 two-cocycle control verifies a nonsymmetric F-fixing gauge, excluding every coboundary on that abelian group. Infinitesimal rigidity must not erase finite stabilizer components. The stable reference id retains its historical spelling; it does not authorize the former stronger claim. Scalar character-lattice saturation, complete Aut(N), validity and any global coverage remain separate obligations.

### `Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1`

- **Source:** Tobias Hagge and Matthew Titsworth, [*Geometric Invariants for Fusion Categories*](https://arxiv.org/abs/1509.03275) (2015).
- **Pin:** arXiv:1509.03275v1.
- **Locator:** Theorems 1.2--1.3, Corollary 1.4, Definitions 3.1 and 3.8, and Theorem 1.5.
- **Repository role:** supplies the multiplicity-free `F`-system monomial classifier: zero support together with a complete character-lattice invariant set separates gauge orbits, and the based-ring automorphism action upgrades this to monoidal-equivalence testing; Theorem 1.5 supplies the broader geometric-quotient interpretation.
- **Applicability:** the scalar-F subject component first checks a complete valid multiplicity-free skeletal fusion system over the complex numbers, works in the lossless strict-unit slice (the unit-associator equations and an F-trivial scalar coboundary normalize every unit-adjacent gauge parameter), uses the saturated full integer character kernel on each support, and exhausts `Aut(N)`. The paper remarks that braided and pivotal structures can be carried through this framework, but does not supply the detailed joint-`F/R` character-lattice proof used here. The scalar joint component therefore binds the simultaneous action to Davidovich--Hagge--Wang and separately records the diagonal-torus/saturated-kernel argument for the concatenated nonzero `F/R` coordinates. At genuine multiplicity, the matrix pair and witness/replay owners import the general fixed-fusion gauge-orbit semantics and finite based-ring relabelling upgrade. Their [scoped pair decisions](design/equivalence-v2-candidate-pair-decision.md) require their own complete equations and checked positive witness or negative certificate; the geometric-quotient theorem is not an executable decision algorithm. Neither source proves local validity, global solution enumeration, the repository implementation, a computed matrix quotient, or immutable identity-profile release; those remain separate obligations.

### `ENO_Ocneanu_rigidity_fixed_fusion_rules@arxiv_math_0203060v11`

- **Source:** Pavel Etingof, Dmitri Nikshych, and Viktor Ostrik, [*On fusion categories*](https://arxiv.org/abs/math/0203060) (2005).
- **Pin:** arXiv:math/0203060v11.
- **Locator:** Theorem 2.28.
- **Repository role:** fixed fusion rules admit only finitely many equivalence classes.
- **Applicability:** rigidity establishes finite orbit support under its hypotheses; it neither constructs the quotient nor proves that a repository enumeration is exhaustive.

### `ENO_algebraic_number_field_model@arxiv_math_0203060v11`

- **Source:** Pavel Etingof, Dmitri Nikshych, and Viktor Ostrik, [*On fusion categories*](https://arxiv.org/abs/math/0203060) (2005).
- **Pin:** arXiv:math/0203060v11.
- **Locator:** Theorem 2.30 and the sentence immediately following it.
- **Repository role:** establishes that every complex multi-fusion category, hence every Stage-I complex fusion category, admits a model over an algebraic number field.
- **Applicability:** the result supports existence of at least one algebraic presentation of the fusion category under its characteristic-zero semisimple hypotheses. It does not make every incoming gauge algebraic, choose a canonical number field or basis, construct `F/R` coordinates, or by itself close the algebraic-presentation bridge for a selected braiding or refinement child.

### `EGO_corollary_7_4_n3@arxiv_math_0304194v2`

- **Source:** Pavel Etingof, Shlomo Gelaki, and Viktor Ostrik, [*Classification of fusion categories of dimension pq*](https://arxiv.org/abs/math/0304194) (2003).
- **Pin:** arXiv:math/0304194v2.
- **Locator:** Corollary 7.4, specialized to `n=3`.
- **Repository role:** supplies the upper bound of two complex monoidal classes for the named `Rep(A4)` near-group fusion ring after its hypotheses are mechanically checked.
- **Applicability:** this is a ring-specific classification route, not a general product-`GL` quotient theorem or a matrix-category solver.

### `ENO_pseudo_unitary_canonical_pivotal@arxiv_math_0203060v11`

- **Source:** Pavel Etingof, Dmitri Nikshych, and Viktor Ostrik, [*On fusion categories*](https://arxiv.org/abs/math/0203060) (2005).
- **Pin:** arXiv:math/0203060v11.
- **Locator:** Definition 2.2 and Remark 2.5; section 8.4 immediately before Proposition 8.23; Proposition 8.23.
- **Repository role:** supplies intrinsic global dimension, its Galois transport, the necessary equality `dim(C)=FPdim(C)` for unitarizability, and the unique canonical positive pivotal/spherical structure on a verified pseudo-unitary fusion category.
- **Applicability:** complete fusion-category hypotheses and the relevant exact dimensions must be established first. Unequal dimensions exclude a compatible unitary structure; equality alone does not prove unitarizability. The canonical pivotal/spherical child requires pseudo-unitarity and does not erase other children. Galois transport requires one consistent field embedding, not unrelated choices of coefficient roots.

### `GHR_pointed_unitarizability@arxiv_1105_5048v1`

- **Source:** César Galindo, Seung-Moon Hong and Eric C. Rowell, [*Generalized and quasi-localizations of braid group representations*](https://arxiv.org/abs/1105.5048v1).
- **Pin:** arXiv:1105.5048v1.
- **Locator:** Remark 5.14, Proposition 5.15, and the proof of Corollary 5.25 for the braided case.
- **Repository role:** a complete pointed complex fusion category is intrinsically unitarizable, including a presentation in a nonorthonormal vertex basis; a given braiding is compatible with a transported unitary structure.
- **Applicability:** independent complete NF/NFR verification and exact pointedness precede the theorem application. This is existence of a positive structure, not a claim that the displayed basis has identity Gram matrices or that every ribbon choice is positive.

### `TV_center_TQFT@arxiv_1006_3501v5`

- **Source:** Vladimir Turaev and Alexis Virelizier, [*On two approaches to 3-dimensional TQFTs*](https://arxiv.org/abs/1006.3501v5).
- **Pin:** arXiv:1006.3501v5.
- **Locator:** Theorem 10.3, Theorems 11.1–11.2 and Corollary 11.6.
- **Repository role:** an exactly established spherical fusion category over C with nonzero dimension defines a state-sum TQFT with bulk Z(C); its bulk total quantum dimension is dim(C). A positive unitary input structure makes this TQFT unitary.
- **Applicability:** this branch concerns the center, not the input anyon labels or a chosen input braiding. It neither computes all center simples/S/T nor establishes a microscopic realization. Nonunitary mathematical state sums remain allowed.

### `Bartlett_pivotal_indicator_and_operator_formula@arxiv_1502_02882v2`

- **Source:** Bruce Bartlett, [*Fusion categories via string diagrams*](https://arxiv.org/abs/1502.02882) (2015).
- **Pin:** arXiv:1502.02882v2.
- **Locator:** Definitions 3.1–3.2; section 4.2, Corollary 4.7; the remaining section 4 pivotal-indicator/operator formulae; Theorem 5.4 for the pivotal-structure equations.
- **Repository role:** binds positive paired fusion dimensions (not in general Frobenius–Perron dimensions), inverse dual-bubble products for intrinsic squared norms, the fair-duality/pairing convention used to reconstruct pivotal blocks, and the self-dual indicator separating the two `Rep(A4)` lifts. Theorem 5.4 also makes spherical existence on a fixed verified NF a finite sign-equation problem, reduced to F2 linear algebra without enumerating all solutions.
- **Applicability:** the implementation must translate its `F` convention to Bartlett's pairing convention and independently replay every exact block; a source citation does not establish that translation.

### `Ng_Schauenburg_pseudo_unitary_FS_invariance@arxiv_math_0503167v2`

- **Source:** Siu-Hung Ng and Peter Schauenburg, [*Higher Frobenius-Schur Indicators for Pivotal Categories*](https://arxiv.org/abs/math/0503167) (2005).
- **Pin:** arXiv:math/0503167v2.
- **Locator:** Section 5, canonical pivotal structures and Frobenius--Schur indicators under monoidal equivalence.
- **Repository role:** makes the opposite canonical self-dual indicators a separator of the two pseudo-unitary `Rep(A4)` monoidal classes.
- **Applicability:** the canonical pivotal structures and indicator values must be reconstructed exactly; this does not supply the classification upper bound.

### `EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30`

- **Source:** Pavel Etingof, Shlomo Gelaki, Dmitri Nikshych, and Victor Ostrik, [*Tensor Categories*](https://doi.org/10.1090/surv/205), Mathematical Surveys and Monographs 205, AMS (2015).
- **Pin:** published first edition, DOI 10.1090/surv/205; author-final PDF used for locator replay.
- **Locator:** equation (8.30).
- **Repository role:** fixes the Drinfeld-isomorphism convention used to derive a pivotal child from a balanced braided parent.
- **Applicability:** associator, evaluation/coevaluation, braiding orientation, and fair-duality basis must all be translated into the repository's stored `F/R` convention before applying the equation.

### `EGNO_reverse_braiding_deligne_product@tensor_categories_2015`

- **Source:** Pavel Etingof, Shlomo Gelaki, Dmitri Nikshych, and Victor Ostrik, [*Tensor Categories*](https://doi.org/10.1090/surv/205), Mathematical Surveys and Monographs 205, AMS (2015).
- **Pin:** published first edition, DOI 10.1090/surv/205; author-final PDF used for locator replay.
- **Locator:** Definition 1.11.1; Proposition 4.6.1 and Corollary 4.6.2; Definition 8.1.4 and equation (8.3); Definition 8.10.1 and equation (8.32).
- **Repository role:** fixes the Deligne-product, reverse-braiding, and ribbon-structure conventions used to name the first construction/relation edge profiles. Proposition 4.6.1 and Corollary 4.6.2 also support the complete tensor-product fusion proof in `docs/design/multiplicity.md`, after exact coordinate factorization and complete factor verification.
- **Applicability:** these definitions do not establish any product edge, reverse edge, or ribbon child in autoTQFT; the implementation must translate the conventions to complete exact `N/F/R` and refinement coordinates and recheck every applicable axiom and equivalence.

### `Muger_modular_centralizer_factorization@arxiv_math_0201017v1`

- **Source:** Michael Mueger, [*On the Structure of Modular Categories*](https://arxiv.org/abs/math/0201017), *Proceedings of the London Mathematical Society* 87 (2003), 291--308.
- **Pin:** arXiv:math/0201017v1; published bibliographic identity recorded on the pinned arXiv page.
- **Locator:** Theorem 4.2; Definition 4.4; Theorem 4.5; Remark 4.6(1).
- **Repository role:** supplies the modular-subcategory/centralizer ribbon-factorization theorem, the corresponding definition of a prime modular category, finite prime-factor existence, and the warning that such factorizations need not be unique.
- **Applicability:** a repository factorization claim must still identify and verify the exact full modular subcategory, its centralizer or another complete product-equivalence witness, and the claimed ribbon equivalence; the theorem does not turn absence of a stored factor edge into a primeness proof.

### `Lu_Vishwanath_E8_invertible_response@arxiv_1205_3156v1`

- **Source:** Yuan-Ming Lu and Ashvin Vishwanath, [*Theory and classification of interacting 'integer' topological phases in two dimensions: A Chern-Simons approach*](https://arxiv.org/abs/1205.3156v1).
- **Pin:** arXiv:1205.3156v1.
- **Locator:** Section II.2.2, Equation (20) and following paragraphs.
- **Repository role:** illustrates why anyon content does not fix an invertible response or a real chiral-central-charge lift.
- **Applicability:** the bosonic Abelian E8 example; this use neither classifies all invertible phases nor qualifies a lattice realization or numerical estimator.

### `Williamson_Dua_Cheng_spurious_TEE@arxiv_1808_05221v1`

- **Source:** Dominic J. Williamson, Arpit Dua, and Meng Cheng, [*Spurious topological entanglement entropy from subsystem symmetries*](https://arxiv.org/abs/1808.05221v1).
- **Pin:** arXiv:1808.05221v1.
- **Locator:** Abstract and the section "An example with spurious TEE," including the cluster-state construction and its entropy values.
- **Repository role:** supplies a counterexample to treating a nonzero extracted entropy constant as universal proof of intrinsic topological order.
- **Applicability:** the stated regions and subsystem-symmetry setting; the counterexample motivates checking an estimator's assumptions and does not invalidate every entropy protocol.

### `Mignard_Schauenburg_modular_data_incomplete@arxiv_1708_02796v2`

- **Source:** Michaël Mignard and Peter Schauenburg, [*Modular categories are not determined by their modular data*](https://arxiv.org/abs/1708.02796) (2017; revised 2021).
- **Pin:** arXiv:1708.02796v2.
- **Locator:** Lemma 3.1 and Corollary 4.2, especially the pairwise braided-inequivalent centers sharing the same modular data.
- **Repository role:** forbids promoting equality of `S/T` modular data, twists, or a derived modular fingerprint to braided-category identity or an exact external-record mapping.
- **Applicability:** the counterexamples show that modular data are not a complete invariant; they do not make modular data scientifically irrelevant, and exact `S/T` agreement remains admissible non-identifying validation evidence.

### `Zhang_Grover_Vishwanath_MES_interferometry@arxiv_1412_0677v2`

- **Source:** Yi Zhang, Tarun Grover, and Ashvin Vishwanath, [*General procedure for determining braiding and statistics of anyons using entanglement interferometry*](https://arxiv.org/abs/1412.0677v2), *Physical Review B* 91, 035127 (2015).
- **Pin:** arXiv:1412.0677v2; DOI 10.1103/PhysRevB.91.035127.
- **Locator:** Sections II--V; the toric-code example in Section V.A.
- **Repository role:** constrains MES extraction through the three-cut symmetry-independent construction and its phase and quasiparticle-label ambiguities; the realization design must not infer a unique vacuum from overlap magnitudes alone or assume that S determines a unique T.
- **Applicability:** the entanglement-interferometry construction requires its stated bipartition and ground-space information. It does not qualify finite-size numerics or make the method mandatory for every ED study.

### `Tu_Zhang_Qi_momentum_polarization@arxiv_1212_6951v1`

- **Source:** Hong-Hao Tu, Yi Zhang, and Xiao-Liang Qi, [*Momentum polarization: an entanglement measure of topological spin and chiral central charge*](https://arxiv.org/abs/1212.6951v1), *Physical Review B* 88, 195412 (2013).
- **Pin:** arXiv:1212.6951v1; DOI 10.1103/PhysRevB.88.195412.
- **Locator:** Eqs. (1) and (11), including the one-site partial translation and finite-size corrections.
- **Repository role:** fixes the circumference normalization and correction obligations when reviewing a candidate momentum-polarization extractor.
- **Applicability:** the analytic derivation uses the stated edge-CFT assumptions and cylinder geometry. Its formula is not a universal finite-cluster identity, and sector ratios require declared conventions and correction control.

### `You_Cheng_lattice_shear_modular_matrices@arxiv_1502_03192v1`

- **Source:** Yi-Zhuang You and Meng Cheng, [*Measuring Modular Matrices by Shearing Lattices*](https://arxiv.org/abs/1502.03192v1).
- **Pin:** arXiv:1502.03192v1.
- **Locator:** Eq. (4), gap discussion following Eq. (5), and finite-size phase separation in Eq. (1).
- **Repository role:** distinguishes adiabatic modular transport from static index permutations and identifies path, gap, and phase-control obligations.
- **Applicability:** the demonstrated model and path do not supply a universal extractor. Each candidate requires its own boundary, subspace, and deformation checks; the paper does not qualify repository numerics or establish category identification from S/T alone.

### `Niu_Thouless_Wu_boundary_phase_response@doi_10.1103_PhysRevB.31.3372`

- **Source:** Qian Niu, D. J. Thouless, and Yong-Shi Wu, [*Quantized Hall conductance as a topological invariant*](https://doi.org/10.1103/PhysRevB.31.3372), *Physical Review B* 31, 3372--3377 (1985).
- **Pin:** published DOI 10.1103/PhysRevB.31.3372.
- **Locator:** Section II, pages 3373--3375, boundary conditions (2.4b--e), Equation (2.8), and the subsequent gap and boundary-phase averaging discussion.
- **Repository role:** motivates boundary-phase, charge, and isolation inputs for a prospective many-body response consumer.
- **Applicability:** this binding uses the nondegenerate gapped setting in Section II; it supplies no generic degenerate-bundle algorithm or finite-size qualification.

### `Kitaev_toric_code@arxiv_quant_ph_9707021v1`

- **Source:** A. Yu. Kitaev, [*Fault-tolerant quantum computation by anyons*](https://arxiv.org/abs/quant-ph/9707021v1), *Annals of Physics* 303 (2003), 2–30.
- **Pin:** arXiv:quant-ph/9707021v1; DOI 10.1016/S0003-4916(02)00018-0.
- **Locator:** Section 1, Eqs. (1)–(2), the two stabilizer-product relations, and the noncontractible-loop discussion.
- **Repository role:** supplies construction context for the toric-code calibration candidate and its stabilizer/loop conventions.
- **Applicability:** the review separately checks the specified finite cellulation and numerical transcription. A reference-model reproduction does not establish automated proposal performance or identify a general candidate phase.

### `Kitaev_cyclic_double_construction@arxiv_quant_ph_9707021v1`

- **Source:** A. Yu. Kitaev, [*Fault-tolerant quantum computation by anyons*](https://arxiv.org/abs/quant-ph/9707021v1).
- **Pin:** arXiv:quant-ph/9707021v1; DOI 10.1016/S0003-4916(02)00018-0.
- **Locator:** Section 4, Eqs. (9)--(14), for the group basis, oriented local action, gauge average, zero-flux projector and Hamiltonian; Sections 5.1 and 6 for charge/flux sectors and braiding.
- **Repository role:** supplies the known cyclic-double construction behind the proposed order-two/order-three sample. For abelian cyclic input, the chosen categorical gauge has `F=1` and `R(a,b)=chi_charge_b(flux_a)`; the supplied coordinate witness is checked against every stored N/F/R value.
- **Applicability:** finite cyclic input with trivial associator, a conventional edge tensor product and the stated orientation. Reversing the vertex group generator permutes its full average; the discrete Fourier sum is checked against the zero-flux indicator independently. The sample uses `-sum(P)-sum(Q)`, differing from Eq. (13) by the explicit constant `-(number_of_vertices+number_of_faces)`. The reference theorem, finite transcription checks and future numerical measurements are distinct. No general center-decomposition or gauge-equivalence algorithm is supplied.

### `Bravyi_Hastings_Michalakis_local_TQO@arxiv_1001_0344v1`

- **Source:** Sergey Bravyi, Matthew Hastings, and Spyridon Michalakis, [*Topological quantum order: stability under local perturbations*](https://arxiv.org/abs/1001.0344v1), *Journal of Mathematical Physics* 51, 093512 (2010).
- **Pin:** arXiv:1001.0344v1; DOI 10.1063/1.3490195.
- **Locator:** Section 2.2, condition TQO-1; Theorem 1 and Section 2.4 delimit the stronger stability claim.
- **Repository role:** identifies the scalar ground-space projection condition used to review local-indistinguishability diagnostics, including the allowed zero scalar.
- **Applicability:** a finite set of numerical projections does not establish the theorem's local-domain, TQO-2, or perturbation hypotheses. The review's normalization counterexample is a separate elementary calculation.

### `Levin_Wen_string_net_construction@arxiv_cond_mat_0404617v2`

- **Source:** Michael A. Levin and Xiao-Gang Wen, [*String-net condensation: A physical mechanism for topological phases*](https://arxiv.org/abs/cond-mat/0404617v2).
- **Pin:** arXiv:cond-mat/0404617v2.
- **Locator:** Section IV.2, Eqs. (10)--(14) and the subsequent fixed-point coefficient discussion.
- **Repository role:** motivates controlled lattice constructors, exact reference claims, and deformation anchors.
- **Applicability:** check the selected construction's categorical data, unitarity, coefficients, finite geometry, and actual output. This source does not establish an arbitrary target's membership in the construction domain or qualify repository numerics.

### `Christian_et_al_string_net_center@arxiv_2303_04711v1`

- **Source:** Jessica Christian, David Green, Peter Huston, and David Penneys, [*A lattice model for condensation in Levin-Wen systems*](https://arxiv.org/abs/2303.04711v1).
- **Pin:** arXiv:2303.04711v1.
- **Locator:** Abstract, statement identifying localized excitations with the Drinfeld center of the unitary fusion input.
- **Repository role:** distinguishes a string-net construction's fusion-category input from its anyon-theory output in the capability map.
- **Applicability:** a descriptive route boundary only; a particular input, center computation, target equivalence, or condensation construction still requires its own premises and checks. Abstract-level inspection does not qualify a theorem implementation.

### `Walker_Wang_bulk_construction_scope@arxiv_1104_2632v2`

- **Source:** Kevin Walker and Zhenghan Wang, [*(3+1)-TQFTs and Topological Insulators*](https://arxiv.org/abs/1104.2632v2).
- **Pin:** arXiv:1104.2632v2.
- **Locator:** Abstract, unitary braided input and (3+1)-dimensional construction scope.
- **Repository role:** preserves a distinct bulk-construction route and prevents its dimensional claim from being silently identified with a standalone lower-dimensional model.
- **Applicability:** this binding covers input and dimensional scope only. It does not certify a chosen boundary, universal realization coverage, finite-slab reduction, or repository implementation.

### `Teo_Kane_coupled_wire_construction@arxiv_1111_2617v1`

- **Source:** Jeffrey C. Y. Teo and C. L. Kane, [*From Luttinger liquid to non-Abelian quantum Hall states*](https://arxiv.org/abs/1111.2617v1).
- **Pin:** arXiv:1111.2617v1.
- **Locator:** Abstract, coupled interacting wires and the anisotropic-lattice/FCI starting-point discussion.
- **Repository role:** motivates wire construction, anchor, and comparison studies as concrete complementary uses.
- **Applicability:** this descriptive binding does not qualify a compiler grammar, an arbitrary coupling's relevance, an isotropic continuation, or a numerical phase claim. Those require a selected construction and independent evidence.

### `DMNO_Lagrangian_algebra_center@arxiv_1009_2117v2`

- **Source:** Alexei Davydov, Michael Mueger, Dmitri Nikshych, and Victor Ostrik, [*The Witt group of non-degenerate braided fusion categories*](https://arxiv.org/abs/1009.2117v2).
- **Pin:** arXiv:1009.2117v2.
- **Locator:** Section 2.4, Definition 3.1, Definition 4.6, and Corollary 4.1.
- **Repository role:** identifies the algebraic hypotheses missing from a construction-coverage scan based solely on modular data.
- **Applicability:** requires the connected etale algebra in the stated non-degenerate braided setting. A dimension filter or proposed scan does not supply that witness or qualify a repository implementation.

### `Kapustin_Fidkowski_commuting_projector_Hall@arxiv_1810_07756v1`

- **Source:** Anton Kapustin and Lukasz Fidkowski, [*Local Commuting Projector Hamiltonians and the Quantum Hall Effect*](https://arxiv.org/abs/1810.07756v1).
- **Pin:** arXiv:1810.07756v1.
- **Locator:** Section 1, theorem on the ground-state bundle over holonomies, and its following thermodynamic interpretation.
- **Repository role:** corrects the historical attribution of an electric Hall obstruction as a general chirality or solvability obstruction.
- **Applicability:** local commuting projectors, on-site `U(1)`, and the stated torus/range conditions; the thermodynamic interpretation has additional assumptions. No generic-model no-go checker is qualified here.

### `Kapustin_Spodyneiko_commuting_projector_thermal_Hall@arxiv_1905_06488v2`

- **Source:** Anton Kapustin and Lev Spodyneiko, [*Thermal Hall conductance and a relative topological invariant of gapped two-dimensional systems*](https://arxiv.org/abs/1905.06488v2).
- **Pin:** arXiv:1905.06488v2.
- **Locator:** commuting-projector discussion immediately before Eq. (74).
- **Repository role:** supplies the thermal Hall and edge chiral-central-charge argument when reviewing the old construction restrictions.
- **Applicability:** retain locality, commuting-projector, reference-state, and limiting assumptions. This does not prohibit general interacting or other exactly solvable Hamiltonians.

### `Chapman_Flammia_injective_free_fermion_mapping@arxiv_2003_05465v2`

- **Source:** Adrian Chapman and Steven T. Flammia, [*Characterization of solvable spin models via graph invariants*](https://arxiv.org/abs/2003.05465v2).
- **Pin:** arXiv:2003.05465v2.
- **Locator:** Section 3, Theorem 1 and Eqs. (20)--(25); qualifications in Section 1.1.
- **Repository role:** bounds a proposed solvability recognizer to the specified injective free-fermion mapping.
- **Applicability:** the theorem concerns the declared Pauli-term mapping and frustration graph. Failure does not exclude other solution methods, and the citation does not qualify a repository recognizer.

### `Gong_Zhu_Sheng_spontaneous_chiral_spin_liquid@arxiv_1312_4519v1`

- **Source:** Shou-Shu Gong, Wei Zhu, and D. N. Sheng, [*Emergent Chiral Spin Liquid: Fractional Quantum Hall Effect in a Kagome Heisenberg Model*](https://arxiv.org/abs/1312.4519v1).
- **Pin:** arXiv:1312.4519v1.
- **Locator:** abstract, reported chiral order and spontaneous time-reversal breaking in a time-reversal-invariant model.
- **Repository role:** motivates retaining spontaneous symmetry breaking when reviewing a proposed automatic chirality rejection.
- **Applicability:** this is a reported numerical example, not an exact proof or a qualified repository control. A concrete symmetry-based obstruction must state its own hypotheses.

### `Yamagami_unitary_F_basis_criterion@doi_10.2969_jmsj_1191593955`

- **Source:** Shigeru Yamagami, [*Polygonal presentations of semisimple tensor categories*](https://doi.org/10.2969/jmsj/1191593955), *Journal of the Mathematical Society of Japan* 54 (2002), 61--88.
- **Pin:** published version, DOI 10.2969/jmsj/1191593955.
- **Locator:** Section 4, “Positivity”, printed pp. 83--84: Hilbert triangular spaces, unit vectors for unit constraints, unitary associators and reconstruction of the C*-tensor category. This reconstruction precedes Definition 4.1; it is not that definition.
- **Repository role:** primary source for the basis-independent positive-Gram witness formulation of compatible unitarity.
- **Applicability:** a separately verified complete fusion parent supplies coherence and rigidity. The checker verifies a supplied complete positive Hermitian metric, normalized unit channels and exact `F` isometries; it does not establish the parent predicates or solve metric existence. Rejection of one metric is not non-unitarizability.

### `Galindo_unitary_braiding_and_ribbon@arxiv_1209_2022v3`

- **Source:** César Galindo, [*On braided and ribbon unitary fusion categories*](https://arxiv.org/abs/1209.2022) (2012; revised 2024).
- **Pin:** arXiv:1209.2022v3.
- **Locator:** Remark 2.2(ii), Theorem 3.2, Proposition 3.4, and Theorem 3.5 in the [pinned v3 text](https://arxiv.org/html/1209.2022v3). Remark 3.1 distinguishes equivalence of the unitary and ordinary centers from equality; the revised proof does not require equality.
- **Repository role:** records the unitary-`F` basis criterion, automatic unitarity of a braiding on a unitary fusion category, the ribbon torsor, and uniqueness of the unitary ribbon structure.
- **Applicability:** the complete parent, positive metric and braiding are premises. For a specific ribbon child, exact lineage and positive simple quantum dimensions identify the unitary child via the sign torsor; parent unitarity alone does not qualify every child. None of these results supplies an arbitrary metric or proves nondegeneracy.

### `Gelaki_Naidu_Nikshych_relative_center@arxiv_0905_3117v1`

- **Source:** Shlomo Gelaki, Deepak Naidu and Dmitri Nikshych, [*Centers of graded fusion categories*](https://arxiv.org/pdf/0905.3117v1).
- **Pin:** arXiv:0905.3117v1, 19 May 2009.
- **Locator:** Section 2.4 for categorical group actions; Definition 2.10, equation (13), Theorems 3.3 and 3.5, Section 3.4 for relative centers.
- **Repository role:** supplies the relative-center crossed extension and its equivariantization. The implemented case uses Vec(S4) graded by parity, with neutral Vec(A4), at zero or the selected power-one cocycle inflated through S4/V4=S3; not arbitrary symmetry gauging. Definition 2.10 diagrams (10)--(12) fix the crossed-braiding convention; the code uses the inverse tensor structure J:T(XY)->T(X)T(Y).
- **Applicability:** the local exact module construction checks the split section, relative fusion, conjugation tensorator, crossed phase and actual group-word identities, and all output equivariant structures. The nonzero neutral component binds the original cyclic D(A4) gauge through complete module intertwiners; its full F/R gauge transport is separately qualified. The associator is the inverse DPR cocycle. Final complete N/F/R still needs canonical exact verification; the theorem does not certify a supplied cochain, standalone crossed tensor artifact, identity, novelty, physical qualification or obstruction-vanishing for other inputs.

### `CruzFilipe_Heule_Hunt_Kaufmann_SchneiderKamp_LRAT@arxiv_1612_02353v1`

- **Source:** Luís Cruz-Filipe, Marijn J. H. Heule, Warren A. Hunt, Jr., Matt Kaufmann, and Peter Schneider-Kamp, [*Efficient Certified RAT Verification*](https://arxiv.org/abs/1612.02353), CADE-26, LNCS 10395 (2017), 220--236.
- **Pin:** arXiv:1612.02353v1; published DOI 10.1007/978-3-319-63046-5_14.
- **Locator:** Section 3, especially the LRAT clause-ID, deletion, and ordered antecedent format; Section 4 and its certified checker algorithms.
- **Repository role:** defines the logical LRAT evidence language used by the proposal-v2 based-ring minimality and complete-minimizer refutations. The admitted subset is ASCII LRAT with positive RUP antecedents only; negative RAT antecedents are rejected.
- **Applicability:** the LRAT trace has meaning only relative to the complete independently reconstructed CNF and exact original clause-ID order. A producer return code, source identity, executable digest, malformed trace, missing trace, or resource failure has no verdict authority.

### `Evans_Gannon_electric_local_modules@arxiv_1804_11145v1`

- **Source:** David E. Evans and Terry Gannon, [*Reconstruction and Local Extensions for Twisted Group Doubles, and Permutation Orbifolds*](https://arxiv.org/pdf/1804.11145v1).
- **Pin:** arXiv:1804.11145v1, 30 April 2018.
- **Locator:** Section 4.1, pp. 23–24, the electric function algebra on G/K and the local-module identification; section 4.4 restates this case.
- **Repository role:** supplies the subgroup-restriction interpretation for the selected noninvertible electric algebra in the two cyclic-twisted D(A4) research parents.
- **Applicability:** the selected subgroup is C3, with electric algebra Ind(C3 to A4, 1)=1+3 and restricted cocycle. Recorded original-gauge algebra/module computations and complete ordinary N/F/R verification remain independent obligations. This is not a novelty, unrestricted condensation, literature-gauge witness or physical-qualification claim.

### `Pollitt_Fleury_Biere_CaDiCaL_LRAT@doi_10.4230_LIPIcs_SAT_2023_21`

- **Source:** Florian Pollitt, Mathias Fleury, and Armin Biere, [*Faster LRAT Checking Than Solving with CaDiCaL*](https://doi.org/10.4230/LIPIcs.SAT.2023.21), SAT 2023, LIPIcs 271, Article 21, 1--12.
- **Pin:** published SAT 2023 version, DOI 10.4230/LIPIcs.SAT.2023.21.
- **Locator:** Sections 1--3, especially the clause-ID/antecedent explanation, native CaDiCaL LRAT construction, and Lrat-Trim checker/trimmer architecture.
- **Repository role:** supports the replaceable native-LRAT producer/reference-checker architecture. The default machine-local tool provenance is separately pinned to CaDiCaL `rel-1.9.5` commit `146207318796f094dcded87349a64f0c6927309e` and Lrat-Trim `rel-0.2.0` commit `80f22c57fb2d74cb72210f5b334a1ffe2160a628`.
- **Applicability:** both third-party programs are untrusted evidence tools. Lrat-Trim supplies a development reference replay, not sole authority; only the final exact trace replayed against the independently reconstructed autoTQFT proposition can contribute to the required assurance level.

### `Davydov_center_tensorator_transport@arxiv_1312_7466v3`

- **Source:** Alexei Davydov, [*Bogomolov multiplier, double class-preserving automorphisms and modular invariants for orbifolds*](https://arxiv.org/pdf/1312.7466v3).
- **Pin:** arXiv:1312.7466v3.
- **Locator:** Section 2.2 and Section 2.4, pp. 7–9, particularly the center-transport diagram preceding (8) and the commuting-pair characters in Remark 2.11.
- **Repository role:** motivates cocycle-induced braided autoequivalence witnesses from exact graded modules and original fusion bases.
- **Applicability:** the local sign-valued two-cocycle and conjugated-grade group action are checked on every finite input. The transported full F/R witness, not the paper or character matching, supplies acceptance. A commuting-pair character formula is not used as an unchecked action on noncommuting grades. No general symmetry classification or gauging is supplied.

### `Nikshych_Riepel_A4_symmetry_context@arxiv_1309_5026v1`

- **Source:** Dmitri Nikshych and Brianna Riepel, [*Categorical Lagrangian Grassmannians and Brauer-Picard groups of pointed fusion categories*](https://arxiv.org/pdf/1309.5026v1).
- **Pin:** arXiv:1309.5026v1.
- **Locator:** Corollary 6.9, p. 10; Section 8.3, pp. 14–15, including (37); the center interpretation is (1).
- **Repository role:** identifies A4 cocycle symmetries as known mathematical context, not a newly discovered category or classification.
- **Applicability:** the local studies do not implement the full classified group. The class-level Klein-four stabilizer is context, not a certificate of compatible composition maps in a chosen gauge. Noncoboundary, object-action and joint-action assertions have separate finite exact checks; complete original-gauge tensorators still require the existing F/R verifier.

### `EGNO_monoidal_group_action@tensor_categories_2015_definitions_2_4_8_2_7_1`

- **Source:** Pavel Etingof, Shlomo Gelaki, Dmitri Nikshych and Victor Ostrik, [*Tensor Categories*](https://doi.org/10.1090/surv/205), AMS (2015); [author-final PDF](https://math.mit.edu/~etingof/egnobookfinal.pdf). The explicit pointed-source convention is also in their [2009 course notes](https://math.mit.edu/~etingof/tenscat.pdf).
- **Pin:** published first edition, DOI 10.1090/surv/205; author-final definitions inspected 2026-09-29. Spring-2009 notes, printed pp. 14–16, inspected 2026-09-30.
- **Locator:** Definition 2.4.8, diagram (2.28), Remark 2.4.9 and Definition 2.7.1; 2009 notes section 1.7, equations (1.7.1)–(1.7.3), Proposition 1.7.1 and Remark 1.7.2 for Vec(G, omega).
- **Repository role:** fixes monoidal naturality, normalized units and the composition coherence required in addition to individual tensor autoequivalences; the essential-A4 source study specializes these diagrams to exact cochain phases.
- **Applicability:** the finite studies use C-linear semisimple functors, exact scalar components on every simple and, where claimed, every fusion-space matrix. Existing complete parent/functor proofs are separate premises. The pointed-source study binds the actual original graded associator and checks all cochain/action diagrams, not an original-gauge center matrix witness. The diagrams do not prove gauging, all actions, physical realization or a new category.

### `BJLP_equivariant_algebra@arxiv_1811_00434v2`

- **Source:** Marcel Bischoff, Corey Jones, Yuan-Ming Lu and David Penneys, [*Spontaneous symmetry breaking from anyon condensation*](https://arxiv.org/pdf/1811.00434v2).
- **Pin:** arXiv:1811.00434v2, 2 March 2019.
- **Locator:** Notation 2.7 and Definition 2.8, equations (2)--(4), p. 8; algebra compatibility in Section 1, pp. 3--4. Section 4.2 distinguishes the induced action from a crossed extension.
- **Repository role:** fixes the algebra-map and group-coherence conditions for the selected original-gauge C2 equivariant algebra study.
- **Applicability:** a supplied C-linear categorical action and an independently checked algebra are separate premises. The local study checks every multiplication/section coordinate, unit and normalized C2 relation; object-label stability is insufficient. It does not construct a crossed extension, prove absence of a gauging anomaly, supply induced local-module coordinates or assert physical symmetry preservation.

### `Hu_Wan_partial_Fourier@arxiv_2007_15636v2`

- **Source:** Yuting Hu and Yidun Wan, [*Electric-Magnetic duality in twisted quantum double model of topological orders*](https://arxiv.org/pdf/2007.15636v2).
- **Pin:** arXiv:2007.15636v2, 11 August 2020.
- **Locator:** Section 4, equations (4.7), (4.14), (4.15), pp. 8–9; Section 8, equation (8.1).
- **Repository role:** motivates the partial Fourier action/projector transform for the original untwisted D(A4) research method.
- **Applicability:** the local case is split A4 = V4 semidirect C3 with trivial cocycles and a checked invariant pairing. The adapted tensorator has independent finite group-word checks and complete original-gauge F/R verification. An algebra isomorphism alone does not certify that tensorator, a coherent group action, gauging or novelty.

### `Galindo_unitary_centre_equivalence@1209_2022v3`

- **Source:** César Galindo, [*On braided and ribbon unitary fusion categories*](https://arxiv.org/pdf/1209.2022v3).
- **Pin:** arXiv:1209.2022v3, 6 December 2024, including the correction to the published Proposition 3.1. The original equivalence is also stated and proved in [Müger, *From subfactors to categories and topology II*, Theorem 6.4](https://doi.org/10.1016/S0022-4049%2802%2900248-7).
- **Locator:** Remark 2.2(2), Section 3.1 and Remark 3.1, pp. 3–4.
- **Repository role:** supplies the equivalence between the centre of a unitary fusion category and its unitary centre. A checked tensor-closed collection of simple centre objects therefore inherits a unitary braided structure up to equivalence.
- **Applicability:** complete parent fusion coherence, positive fusion-space metrics, all half-braiding identities, simplicity, distinctness and complete tensor decompositions are separate mechanical premises. Equivalence does not mean that arbitrary supplied half-braidings are Euclidean-unitary, or unitary for the parent's unchanged metric. The compact verifier does not infer modularity, primeness or novelty from this theorem.
