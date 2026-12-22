# Referee report on A144 and A146

I use the equations and line numbers in ../A/FLAGSHIP_DIM.md unless another source is named. Energies below are in units of J. The pair inventory and degree count in ../tools/CHECKS.md are taken as given. The relevant notion of frustration freeness is positivity of each specified group with a common kernel.

## 1. Unrestricted positivity and body order — SOUND

**Equations (1)–(5), lines 21–75.** For a matrix on positions with spectator coefficients, evaluate it on the column \(S\psi=(s_x\psi)_x\). This is exactly the form of \(S^\dagger H S\) at any particle number. At fixed partner occupations, write a diamond diagonal as \((u',a',b',v')\). For the four matrices I get
\[
 \left(v'-(1/a'+1/b')/16\right)_{y=0}^3=
 (1127/9984,\ 6216679/37834368,\ 213689/6035328,\ 3/16)
\]
in table order. Thus the last three coordinates give a positive definite block. For the proposed null column \((1,x,y,t')\), I get \(u'=x+y,\ a'x=1+t'/4,\ b'y=1-t'/4,\ v't'=(x-y)/4\). These certify all four rank-three PSD matrices. If \(p\ge1\), use any one prefix bit to select the matrix. Every extra bit costs at worst the sum of negative diagonal changes since \(0\le n_x\le1\) separately. I obtain the three losses on line 75, each below \(1/2\). The compensation \(p(p-1)\) suffices even with every moving spin occupied. The \(p=0\) matrix is \(M_3\). Equation (4) is \((p_i+p_j-1)(p_i+p_j-2)/2\), nonnegative for every integer sum. In the one-particle sectors it detects exactly two holders.

**A138–A139, (6)–(10), lines 77–163.** At fixed controls the scalar elimination subtracts \(\sum_z w_{k,|z|}/(1+2\,{\rm dist}(s,z))\) from \(e_k\). Grouping the sum by overlap with the ones in \(s\) gives residuals \((0,1,0)\) and \((0,1,0,0)\) in increasing input weight. All scalar weights exceed one.

Here is an independent check of the radicals. The inverse of the binary convolution \(K\) has first row
\[
 b_z=2^{-k}\sum_u\frac{(-1)^{u\cdot z}}
 {\sum_q(-1)^{u\cdot q}/[(3/2+2|q|)^2-1]} .
\]
The denominators are positive by the integral in §3. Summing these small rational rows gives the following bounds on \(\sqrt{g_z}\) by the reverse and ordinary triangle inequalities, since every \(V_s\) has unit Pauli vector.

| \(k\) | \(b_0-\sum_{z\ne0}\lvert b_z\rvert\) | \(\sum_z\lvert b_z\rvert\) |
|---|---:|---:|
| 2 | \(585/592\) | \(104325/66304\) |
| 4 | \(69615/100544\) | \(5067628422129/2630861651968\) |

In particular \(0<\sqrt{g_z}<2\). For each \(z\), \(L_\theta=pI-\theta R_z\ge I/2\). The sums of \(wL_\theta^{-1}\) and \(\sigma wL_\theta^{-1}\) over the four signs are \(4pK_{sz}I\) and \(K_{sz}M(z)\). Adding one to the first scalar sum over words gives \(1763/195\) and \(249059/13923\) for \(k=2,4\). The second sums to \(V_s\). Completing the squares leaves the **minus** cross term of \(\|\psi_v-V_s\psi_u\|^2\), with both diagonal coefficients one. The bound \(wL_\theta\ge I/8\) has slack.

For norms the weights must be omitted. In \(Y^\dagger Y\) the \(\sigma\) sum kills the off-diagonal blocks and the \(\theta\) sum cancels \(2p\theta R_z\) in \(L_\theta^{-2}\). This gives precisely the two masses of §5 even for rejected words. The data checks at (8) are PSD. Applying the column argument above to (9)–(10) proves full-space positivity. Only the proof uses inverses, multiple controls and products of data operators. The physical potentials are additive, each multiplied by a single clock density. The common off-diagonals in (3) and all hops in (6)–(7) are scalars. Prefix and number polynomials have degree at most two, including constants. This accounts for the body order without re-auditing the pair file.

**Sparse replacement (16), lines 305–322.** This is a substantive qualification on the grouping. With just positions 0 and 24 occupied, (16) alone is \(-1/1024\). For the combined group, stacking the intermediate equations gives
\[
 G_i\ge\tfrac18(s_L-Ys_A)^\dagger(s_L-Ys_A),\qquad
 \|Y^\dagger Y\|=\max(6\nu_3+\mu_4,2\mu_4,\mu_4+\mu_2,\nu_2+\mu_2)
 =21745263104/969249645<23 ,
\]
where \(\nu,\mu\) denote check and move masses and the first inequality is a form inequality. Thus \(N_L\le16G_i+46N_A\). For each annihilator row \(D\) of a factorization of \(G_i\), \([D,s_x]=0\), including \(x\) in that row, and \(D\) lowers number by one. Hence \(\sum_x\|Ds_x\psi_m\|^2=(m-1)\|D\psi_m\|^2\). Restricting the sum to \(A\) can only decrease it. Applying \(N\le47N_A+16G_i\) to these two sets of lowered vectors yields the two inequalities on lines 318–319. Substitution for \(m\ge2\) gives
\[
 m\le 2209N_A(N_A-1)/(m-1)+768G_i.
\]
The combined group is at least \(1/1024\) for \(m\ge2\), exactly \(1/1024\) at zero and \(G_i\) at one. A144 has the unit floor from (2). These are local statements with arbitrary entangled spectators.


## 2. Disk, adjacent clocks and entire zero space — SOUND

**Local identity, §6 (11)–(12), A23 §3.** For the first four moves the two channels occur only on 1111. The channel flips precisely when each of \((a,c),(b,z)\) contains one 1. The remaining two-one cases and all three-one cases have channel 1 on both sides, so the scalar is \(+1\) from \(-Z\). The all-zero case uses \(+Z\). A single external one is inadmissible. These are unitary recouplings between the admissible subspaces. The four successive targets expose the digon with exterior \(b_3,a_5\). By invariance of loop insertion under the recouplings (König–Reichardt–Vidal, Lemma 1), it suffices to evaluate the two remaining corners of (11).

For unequal exterior labels the only admissible digon is 11 and \(X=-1/d\). For equal labels 0, \(I+dX\) on \(00,11\) is the outer product of \((1,d)\). For equal labels 1, on \(01,10,11\) it is the outer product of \((1,1,td)\). Both squared lengths are \(D\). The last controlled reflection takes these to the required \(b_4=0\) and loop vector, since \(F(1,td)^t=(d,0)^t\). Thus the terminal projector maps admissible inputs into the admissible subspace after pullback. Hermiticity gives the reverse order in (12). Extending this statement to \(R_i\) alone on bad inputs would be wrong. The code in r8_check.py explicitly keeps both guard orders.

Every changed vertex belongs to the guarded face. Consequently all vertex indicators commute with each \(P_i\), including the zero extension on invalid sectors. The corner tensors are those of the normalized Fibonacci loop in A23 (3), with adjacent loops interchangeable by associativity, or by the shared-edge sum in r8_check.py, functions strip and pair. Nonadjacent faces can only share exterior controls. It follows that \(1-Q_i,Q_i-P_i\) are commuting projections across all cells. This last assertion concerns the reduced penalties, without assuming that all the original readouts commute.

**Signed diamond A141, §7 (13).** Rotating the pair \((A,B)\) gives \((h,h)\) with unchanged mass \(1/2\). In the joint list take the product profile before rotation with the double exit removed. In a slice with partner at \(u,a,b,v\), the resulting moving column is respectively the four columns (5) times \(1,A,B,r\). In the last case the two exit contributions cancel as \(-h/4+h/4=0\). In the middle cases the exit amplitudes are both \(rh\). Replacing their two partner matrices by the entrance matrix would break this check. Other constraints either exclude the whole list or do not affect it, since each other bond status is constant on the list. Each rotation on a different bond reads a constant status on this list and mixes two positions in a single class for this bond. It therefore commutes with the comparison.

I also tested the form domination needed to rule out additional zeros. An independent small rational certificate uses **physical** arrays \(T\) on the two lists. Restrict to \(T^t=\pm T\) by exchange symmetry. Undo \(O\) on entries 1,2 of the last row and last column to get \(S\). Polarize
\[
 2\sum_{j=0}^3 (T_{j,:}M_jT_{j,:}^t-S_{j,:}B_jS_{j,:}^t)
\]
in the upper-triangular entries, omitting the diagonal in the minus case. Here \(B_j\) is the right side of (13) at fixed partner class. Rational Schur elimination (a zero pivot requires a zero residual row) gave the following positive pivot counts. All remaining pivots were zero.

| Leaf and crossing rates | Outside free / 4 | Outside holding / 4 | Symmetric / 10 | Antisymmetric / 6 |
|---|---:|---:|---:|---:|
| \(1/2,1/16\) | 3 | 3 | 9 | 6 |
| \(1/9,21/200\) | 3 | 3 | 9 | 6 |

The outside cases compare \(M_0\) directly and \(M_3\) after the two-position rotation. This includes the double exit in the operator inequality. Only **after** comparison do collision indicators reduce the dynamics. A forbidden crossing is absent in the lower form and (4) charges its collision sector at least one.

**Transport and rank, §§8,10, A23 §§3,5.** The scalar Gram identities permit a unitary completion within each intermediate family, blockwise on the exterior controls. In the collision-free subspace an active cell holds every bond. Its neighbors cannot perform data operations. More distant actions overlap only on unchanged controls. The decoder fixes the stem, and endpoint transport is identity through \(c_0\). The discarded directions are isolated with floor \(1/8\) in the lower form. The count is \(1+18+5+7+10=41\). Retreat to the common root fixes every surviving amplitude to the product of the edge ratios times a single data vector. With all other sites at root both checks of each site can be reached, forcing that vector into \(\operatorname{ran}\prod_i P_i\). Conversely the rotated profile and the intermediate equations annihilate every original group, including at shared endpoints. Thus (14) is onto as well as injective.

The torus count uses a topological theorem. In the spherical unitary Fibonacci gauge the vertex space is the string-net space with the dual vertices removed. Dimension-weighted loop projection fills them (Kirillov, arXiv:1106.6033, Lemma 5.3 and Theorem 3.9). The closed space is the Turaev–Viro space, equivalently the Reshetikhin–Turaev space of the center. The nontrivial simple is nontransparent by the displayed squared exchanges, so modular factorization gives two simples times two for the center. Torus cutting gives one endomorphism line per simple. The stated periods avoid any local identifications used in this reasoning. I find exactly four ground states.


## 3. Full gap and variational upper bound — SOUND

**Base comparison, §9, A23 §§4,10 (A56–A57).** No descendant-mass monotonicity of the original A23 tree can be assumed for the large leaves here. In the variables \(\psi=\Omega f\) the edge conductance is \(\kappa_e z_{\rm child}\) divided by the conditional mass. Subtract \(f(0)\) for an upper bound on variance. Path Cauchy–Schwarz with reciprocal conductances then costs at most \(c=\sum_x z_x\mathfrak r(x,0)\), since the conditional normalization cancels and deleted suffixes remove nonnegative terms. A cutoff with earlier mass \(p_b=Z_1-t_b\) and currently allowed mass \(q>p_b\) changes the law by total variation distance \(1-p_b/q\le t_b/Z_1\). Conditional laws exist even on mixed neighbor lists because root always survives. Thus telescoping input discrepancies and coupling at rate one gives Hamming drift at most \(-(1-\beta)\) times distance. The finite reversible heat bath has gap at least \(1-\beta\) by applying contraction to an eigenfunction. Its Dirichlet form sums the conditional variances, so the inverse kinetic gap is at most \(G\). This holds for any fixed compatible exterior.

Clearing blockers to root has preimage mass at most \(H_f\) times image mass. On the free event \(A_i\), append a grounded edge of conductance \(z_v\) at the test. The same path inequality gives \(d_v\). The orthogonal failure projections split the kinetic energy and sum to \(1-P_i\), so the maximum test cost suffices and \(a_0=W=1\). For ring vacuum \(\Pi\), in each fixed block \(p\Pi b=\Pi A_i b-\Pi A_i(1-\Pi)b\). The norms of these maps are \(\sqrt p,\sqrt{p(1-p)}\), giving the stated projection estimate. Summing the estimates in direct-sum norm counts each kinetic group six times. With \(\xi=\langle\Omega|\psi\rangle\) orthogonal to the data vacuum, \(E\ge1-P_*\) controls \(\|\xi\|^2\) by \((\sqrt X+\sqrt Y)^2\) times the energy. The remaining squared norm costs at most \(G\) times that energy. I recover (15), including the ceiling 1,511,320. The score argument A55 for the old readouts is unnecessary.

**Sharp comparison, §13 and scripts/r8_sharp.py.** The two endpoint penalties dominate \(1-Q_i\) and \(Q_i-P_i\) separately. After this reduction the common data eigenspaces reduce the lower Hamiltonian. In a failure sector retain just one test. Then
\[
 \|\psi\|^2\le
 (\sqrt{H_R d_v E_i}+\sqrt{(H_R-1)B_R E_R})^2+B_R E_R
 \le H_R(d_v+B_R)(E_i+E_R).
\]
Here the center kinetics and ring kinetics are disjoint summands, even though their controls overlap. In the success sector only \(G\) is needed off the vacuum.

I checked the following arithmetic independently with rational sums on the single tree and six-site ring.

* At depths along the spine \(j=0,\ldots,11\) write \(w_j^{(2)}=r^{2\min(j,6)}\), and \(u_j\) for this mass including attached leaves. The multipliers are \(3/2\) for \(j<6\) and one plus the six Gram diagonals in item 1 thereafter. To compute \(c,d_{c_0},d_{c_5}\), charge each spine resistance the total \(u\) on the side away from the chosen pin. Add \(12/\kappa_{\rm leaf}+80+7\) for all leaves and, for a test, \(Z_1/r^{12}\). At the sharp rates the ceilings for \(c,G,B_R,d_{c_0},d_{c_5}\) are \(2334,13586,3382,28266,37496\).
* From receiver \(j\pm1\) the changed site \(j\) is seen along \(D_{j\mp1}\). With the stated weights I get the column sums maximized at \(98509130254693943808/318678828065893031411<31/100\) and unconditioned lattice bound \(\beta=263951358493470144816/318678828065893031411\). Thus \(B_R=100c/69\) works with a frozen center.
* For availability I checked the script's trace orientation. With inward direction \(k\), the previous and next neighbors are seen in \(k+1,k-1\) mod 6. The two row caps and outgoing split on lines 370–374 follow. As a separate check, let a site hold the first \(h\in\{0,\ldots,6\}\) directions, with weights \(u_0,\ldots,u_5,\sum_{j\ge6}u_j\). For each subset of the six ring edges impose a collision on those edges. At each endpoint take the largest incident required direction plus one as the lower limit on \(h\), or zero if none. Multiply the six interval masses up to the prescribed cutoffs and sum with sign \((-1)^{\#\text{edges selected}}\). This gives the partition function by inclusion-exclusion. Divide by the same function with caps clipped to the inward directions. A cap above its inward direction can be increased to 6 without decreasing the ratio, as the denominator stays fixed. This leaves \(2\cdot3\cdots7=5040\) cases. The maximum is at all caps 6 and agrees with h in results/r8_sharp.json.

In particular \(\lfloor10^6 H_R\rfloor=2376580\) and \(\lfloor1000 H_R(d_*+B_R)\rfloor=97146264\). The unrounded ratio matters. The loose \(2377/1000\) alone need not give the advertised integer. Taking the maximum with \(G\) and inverse floors \(1024,1,8\) from the wrong-number, collision and unused-position comparisons gives **\(\Delta\ge J/97147\)** on the full Hilbert space.

**Physical upper bound, §14 (19), A23 A69.** Leaving one plaquette unfilled on vertex-admissible data gives the punctured string-net space by the same filling theorem, now on a surface already missing the chosen point. The one-vertex presentation has dimension \(\sum_{a,b}\dim\operatorname{Hom}(1,aba^*b^*)=1+1+1+2=5\). The last projection has rank four there, leaving a single failure vector \(\zeta_i\). Allowing an unfilled point is essential to this count.

In the trial state the two leaves of each decoded move receive their respective endpoint factors. This keeps \(y=Y\) exactly, even for unequal factors. The final readout has zero endpoint amplitude, the vertex checks pass, and all groups moving another center still vanish. For each physical diamond the unscaled profile is null. Subtracting the entrance multiple of this null vector leaves just the exit with coefficient \(f_k-f_{k-1}\). The exit energy vanishes when the partner holds the bond. At the exit the two partner intermediates have equal physical amplitudes and identical cutoffs, so the exit diagonal averages to \(420/2704<35/208\). Their total mass is unchanged. Grouping by these statuses before conditioning gives the claimed cost bound, without reversing a comparison inequality.

Writing \(S=\sum R_j\), I get \(S=191197263509/16777216\). Through spine index \(m=k\) for \(k<6\), or \(m=11\) for \(k=6\), the cost bound is \(\sum_{j=1}^m R_j/S^2\) and the norm squared is \(\sum_{j=0}^m u_j f_j^2\). At \(k=0\) the cost vanishes. The other six inverse quotient floors are \(14187941,3769712,1165896,374182,121434,25325\). Different punctures yield orthogonal trials. For each positive group at least one vector in every distinct pair of trials is in its kernel, so the mixed energy vanishes. Min–max gives the stronger count \(\lambda_{4+L_xL_y}\le J/25325\).


## 4. Gapped phase path — SOUND

**§10, lines 286–301.** Extend each controlled unitary locally and schedule overlapping gates by a finite coloring. Each gate can be connected to identity by a bounded local logarithm. Conjugation preserves the gap and enlarges supports by a bounded amount. On the full space the auxiliary Hamiltonian can assign a separate local defect flag to each wrong number and unused position, zero holding status to these flags, and enable crossings only against a nonholder. Its legal block reduces it, and each bad block costs at least one. Its kernel is exactly the conjugated kernel. If two positive endpoints with common kernel projector \(P\) dominate \(g_a(1-P),g_b(1-P)\), their convex interpolation dominates \(\min(g_a,g_b)(1-P)\) without any commutativity assumption.

For \(\lambda>0\) a node at depth \(h\) gains mass factor \(\lambda^{2h}\). Each term of the root resistance sum is a descendant mass divided by its ancestor edge's child mass and rate, so cannot increase as \(\lambda\) decreases. Every suffix depth is at least every depth outside that suffix, including the two equal-depth leaves at a threshold. Thus \(\beta\) cannot increase either. At zero every legal nonroot has an enabled incoming diagonal penalty and all bad sectors retain their floors. A further common-kernel interpolation can turn this diagonal clock into on-site product penalties. The guarded Levin–Wen and separate vertex/flux presentations have the same kernel and unit lower gap by commuting projections. This proves the usual phase equivalence with trivial ancillas and the center identification in item 2. The path can use higher body order and does not establish robustness to arbitrary perturbations.

## 5. Side theorems — SOUND

**A147, §12 (17), lines 326–346 — SOUND.** Assume finite sites, a state whose support equals the entire ground space, and both entropy inequalities on every edge of a connected spanning graph with a vertex of degree at least three. Purifying as stated gives \(I(i:T\mid j)=S(i\mid j)+S(i\mid k)=0\) by strong subadditivity and the two upper bounds. The quantum Markov decomposition (Hayden–Jozsa–Petz–Winter, Corollary 7) makes \(iT\), hence \(il\), separable. Both conditional entropies on this edge must be zero by concavity. In a labeled pure-product decomposition the label-conditioned entropies vanish too. Equality recovery from \(B\) to \(BA\) preserves each labeled component. With pure-state overlap magnitudes \(a,b\), monotonicity gives \(b\le ab\) and, reversing roles, \(a\le ab\). Thus distinct ray pairs are orthogonal at both ends.

Support on matched pairs forces a single endpoint to be classical jointly with all remaining systems once its partner is traced out. Each outward edge therefore has a separable marginal. Conditioning on a new matched partner yields a pure projector diagonal in the inherited basis, so no degeneracy permits a basis change. Propagation leaves one shared label across all sites. At least one orthogonal site is traced out of any pair, hence dephasing that label preserves the two-body energy. Each positive-weight word must reach the minimum separately. Faithfulness rules out missing ground directions. For the qutrit corollary the graph bounds are on **allowed** dimensions, with maximally mixed one-site states and frustration-free support. Full one-site rank in this case forces exactly three matched product words, whose linear span also contains superpositions.

**A152, §15, lines 458–466 — SOUND.** Take a termwise frustration-free parent on the same physical sites and shift individual minima to zero. Any term touching two spins of a clock kills their double vacancy by resolving a third possible excitation. For a term meeting that clock just at \(p\), resolving any \(q\ne p\) kills the vacancy at \(p\) tensored with that exterior slice. Terms disjoint from the clock kill each slice separately. The first three positions have identical external statuses. With the free and held pieces denoted by \(u,v\), the slices are \(u+v,Au+hv,Bu+hv\). In particular the last two recover the first since \(h(A-B)\ne0\). The root slice is in every sum excluding one position in (20), even if a piece vanishes. This proves deletion.

Root contractions on other cells are linear operations on the exterior of the current clock, so the relations persist. Projecting all further cells to root verifies nonvanishing since the three amplitudes are proportional to \(1,A,B\) times the input datum. Thus each deletion subset gives an injective map on the four-dimensional vacuum, and distinct subsets are orthogonal by number patterns. This proves the \(4\cdot2^{L_xL_y}\) **ground-space dimension** lower bound. A signed grouped parent need not satisfy the termwise annihilation premise.

## Overall verdict — SOUND

For the specified grouping and \(L_x,L_y\ge10\), I find no gap in the four-dimensional kernel, the two-sided \(J/97147\le\Delta\le J/25325\) bound or the phase identification with \(Z(\mathrm{Fib})\). The sparse chemical term alone has negative sectors. The grouping in §11 cures exactly that issue. The conclusions about termwise parents have the stated extra hypotheses. A152 excludes a termwise frustration-free pair Hamiltonian with only this four-state vacuum. The full excitation spectrum remains unsolved.

