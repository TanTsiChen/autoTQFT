# D14 · An exact two-body Hamiltonian for \(Z(\mathcal H_3)\)

**Theorem.** For the periodic honeycomb with both periods at least ten,
the following translation-invariant Hamiltonian on the **full tensor
product** has an exactly specified twelve-dimensional zero space,
uniform spectral gap at least \(J/14\,497\,091\), and a uniformly
gapped local path to an oriented \(\mathcal H_3\) string-net with trivial
ancillas. It has 169 sites of dimension at most four and 918 distinct
interacting pairs per primitive cell. All nonconstant terms are on one
or two sites. They form positive groups with a common zero; individual
pair summands need not be positive or separately minimized.
For a **real sum of individually minimized one- and two-site
projectors** at a single strength, see D17 in §8 below.

The idea is to let each face carry a single mobile excitation. Its hops
first exclude conflicting neighbours, then check a vertex, change four
fusion bases and test a digon. A pulse is present in the ground state in
a coherent superposition of locations. This is a static Hamiltonian,
not a schedule of applied gates. Its exclusion, propagation identity
and gap method build on [A23 §§1–5,10](../A/FLAGSHIP_A23.md).
[MODEL.md](MODEL.md) gives the H3 circuit, orientation, and proof of
the local identity. The two machine-readable parts of this specification
are [cell.json](results/cell.json) and [contacts.json](results/contacts.json).

## 1. Unit cell and diagonal charges

Take the triangular lattice of face centres with equal primitive vectors
\(e_1,e_2\) at \(60^\circ\), periodic separately. Use the dual honeycomb,
corners as in [MODEL §1](MODEL.md), and a colour and flag ququart on
each edge (six sites per cell). In the files \(b_j\) is the side from
corner \(j\) to \(j+1\), \(a_j\) the exterior edge at \(j\); suffixes
**c** and **f** mean physical colour and flag. Shared wires are the
same tensor factors. Any reversal in the logical labelling is already
accounted for by the listed circuit.

For every translate of \((0,e_1,e_2)\) add a reservation ququart
\(|{\rm free}\rangle,|0\rangle,|1\rangle,|2\rangle\) with those three
owner roles in the displayed order. Each face participates once per
role; \(o_\ell\) denotes the projector onto its own role on the
corresponding triangle. These triangles cover all six nearest
displacements exactly once per undirected pair. For any data edge, two
faces use it as boundary and two as exterior. The four centres form a
rhombus. Only the two exterior users can be simultaneous non-neighbours.

Each face also has 162 clock sites \(p_j\), \(j=0,\ldots,161\).
Use the **slots** array in cell.json as numbers of occupied levels,
numbered globally in increasing site then level order \(t=0,\ldots,450\).
Ordinary sites have one extra vacant level; separators (array
**separators**) have two, \(L\) (already passed) and \(R\) (not reached).
Equivalently start with three consecutive separators of two occupied
levels each, then repeat four ordinary sites of three occupied levels
and one separator of two. Stop as soon as exactly 286 further
within-site transitions are available, shortening the last ordinary site
if necessary. No spectator levels. Write \(L_j,R_j\) also for the
vacancy projectors at a separator, \(n_j\) for occupancy, \([t]\) for a
one-site occupied projector. At the fictitious right separator 162 take
\(R_{162}=1\). There is no physical site there.

In the formulas sum all face contributions and multiply by **one**
\(J>0\). Write
\[
 C_i=R_0+
 \sum_{(l,r)}\left(1+\sum_{l<j<r} n_j-L_l-R_r\right)^2+
 \sum_{\ell=0}^{2}(o_\ell-D_\ell)^2,\qquad
 D_\ell=L_\ell+[2\ell+1].                                      \tag{6}
\]
Windows \((l,r)\) are consecutive separators, including the last
window to 162. The left endpoint \(R_0\) is essential: otherwise a
completely empty, unreached clock passes. The threshold locations
are \(1,3,5\). On expanding a square \((b+\sum c_j P_j)^2\) take
\(b^2+\sum(2bc_j+c_j^2)P_j+2\sum_{j<k}c_jc_kP_jP_k\) for these
distinct-site projectors, combining constants first. Thus there are
no multi-site density interactions.

At zero window charges the word consists of \(L\)'s at the earlier
separators, \(R\)'s at the later ones and exactly one occupied level,
with ordinary vacancies elsewhere. Indeed after an unreached separator
all further ones must be unreached, with no occupancy between. An
occupied separator forces completed ones before and unreached ones
after. With no occupied separator there is exactly one completed-to-
unreached interval by the endpoint conditions, and its occupation is
one. Empty intervals obey the same rule. Each level \(t\) therefore
specifies exactly one local word. Zero ownership charges fix all
triangle labels and forbid two simultaneous claims.

## 2. Kinetics, tests and contact coefficients

Use all transitions \(t-1\to t\) in order with \(r_t=1/3\) for
\(1\le t\le4\), \(r_t=1\) thereafter. For the indicated source and
destination clock states \(u,v\) (joint states if indicated) use
\[
 h_t=r_t^2|u\rangle\langle u|+|v\rangle\langle v|
   -r_t\left(|v\rangle\langle u|\otimes V_t+
             |u\rangle\langle v|\otimes V_t^\dagger\right).       \tag{7}
\]
Use zero on the orthogonal clock complement; all unspecified factors
are identities.

* **reserve**, \(t=1,3,5\): use the occupied clock levels jointly
  with the free and role-\((t-1)/2\) states of the appropriate triangle,
  respectively. \(V_t=1\). No diagonal potential from this hop acts
  on a source blocked by another owner.
* **transfer** whenever the clock site changes: use the old level
  and a vacant next site, then a vacant previous site and the new
  level. For the next site the vacancy is \(R\) if a separator, for
  the previous one \(L\) if a separator. \(V_t=1\).
* **controlled** otherwise: \(u,v\) are levels of one clock site.
  In [contacts.json](results/contacts.json) each record is
  \([t,\text{wire},\text{kind},M]\).
  For each such transition take \(V_t=M_{\rm control}+M_{\rm target}\),
  with each matrix on its indicated single data site. Use **both**
  contacts with the minus sign and the Hermitian reverse, and the two
  diagonal terms in (7) only once. Each occurrence of **failure** adds
  \([t]\otimes M\) on the occupied clock site and that one data site.
  This completes \(H=J\sum_i(C_i+\sum_t h_t+\sum_{\rm tests}[t]M)\).

Every matrix above is \(4\times4\), output by input. Each entry has
16 rational strings: eight real coordinates followed by eight
imaginary coordinates. The coordinate with mask \(m=0,\ldots,7\)
multiplies \((\sqrt{13})^{m_0}v^{m_1}w^{m_2}\), bit 0 least
significant, with radicals from MODEL §1.

Here is an equivalent rule generating the matrices from the symbolic
path in cell.json. Start one local frame \(W_j=I\) per data wire.
Read entries in order. **block** names are annotations. A **frame**
permutation \(S\) costs no transition: update \(W_j\gets W_j S^\dagger\)
to interpret the same physical amplitude with logical coordinates
changed by \(S\). At a controlled gate let \(P\) select the stated
digits on the control \(c\) and \(B\) be the stated involution on
target \(k\), defined in MODEL §2. With \(q=(1-i)/2\), take
\[
 M_c=q W_c(I-2P)W_c^\dagger,\quad M_k=iq W_k B W_k^\dagger,
\qquad W_c\gets W_c(I-P+iP),\quad W_k\gets W_k q(I+iB).
\]
Here \(i\) in coefficients is the imaginary unit. A test of \(Q\)
on \(k\) uses \(M=W_k(I-Q)W_k^\dagger\); digit sets are success,
**uniform** and **dim** are the last two lines of MODEL §3. The path
orders any relabelling and readout at the same position. There are
12 tests at 5 (anchor), one at 25 (first corner) and six at 450 (tip).

The sum of the two quadratures is unitary since the Hermitian
involutions commute and \(2|q|^2=1\). In the old frame,
\[
 q(I-2P+iB)=(I-P+iP)\,q(I+iB)(I-P+PB)
\]
by the two values of \(P\). Thus the transported logical gate is
exactly the advertised controlled involution. The frame convention
is A44's phase choice; it introduces no new real radical. Equation
(7) has form \(\|\psi_v-r_t V_t\psi_u\|^2\). Its positive group
may involve a clock and two data sites, but its expansion has only
one-clock–one-data off-diagonal contacts. Likewise (6) is positive
as grouped. No restriction to a physical occupation subspace is made.

## 3. Ground space and the data inequality

All window charges **before** squaring, \(R_0\), particle numbers,
and signed ownership differences commute with the Hamiltonian. A
transfer off a separator increases its \(L\) and the next window
occupation together; a transfer onto one decreases \(R\) and the
preceding window occupation together. For consecutive separators
the two vacancy changes cancel. None touches the initial \(R_0\).
An arrival at a threshold site has not claimed yet, a departure keeps
the claim, and the reservation hop changes owner and claim together.
Other users see the same indicator for their own role. All of this
holds with arbitrary other occupancies. Thus **every wrong sector
costs at least \(J\)** by integer charges and positivity.

In the common zero sector let \(\eta_i\) denote the position of face
\(i\). A configuration is legal iff at most one participant claims
each triangle. Every clock may retreat, since a released triangle is
its own, so the graph is connected. With the others fixed the allowed
path is a prefix. Set
\[
 w_t=\prod_{j=1}^t r_j,\quad z_t=w_t^2,\qquad
 |\Omega\rangle=\mathcal Z^{-1/2}
 \sum_{\eta\ {\rm legal}}\left(\prod_i w_{\eta_i}\right)
 |\eta,{\rm owners}(\eta)\rangle,\qquad
 \mathcal Z=\sum_{\eta\ {\rm legal}}\prod_i z_{\eta_i}.
\]
Let \(\mathcal U\) apply at each location the ordered product of the
physical \(V_t\)'s through that location, later factors on the left.
Only fully reserved faces act. Simultaneous actions commute even
on overlapping exterior wires, since all their controls and induced
exterior frames are diagonal. The same holds for readouts. A hop
entering or leaving reservation territory is scalar on the data.
Consequently in this sector
\[
 \mathcal U^\dagger H\mathcal U/J=\mathscr K+\sum_i Y_i,
\]
where \(\mathscr K\) has the same paths with \(V=1\), and \(Y_i\)
consists of location projectors times the pulled-back data failures.
This unitary extends to the entire tensor product: condition each
product on that face having a legal local clock word and all three
own incidences matched, otherwise do nothing. Use any fixed colouring
of the bounded overlap graph. This has bounded depth and range
independent of the periods. There is no assumption of flat transport
on a colliding sector.

Write \(K_i,R_i,Q_i,P_i\) for the clean, terminal, six-corner, and
guarded successes of [MODEL (3)](MODEL.md). Define the following
data **failure projections**, indexed by their readout positions:
\[
 L_{i,5}=1-K_i,\quad L_{i,25}=K_i(1-Q_{i0}),\quad
 L_{i,450}=K_i(1-R_i).
\]
Each is dominated at its position by the sum of the actual transported
failures. For the last two, the transported success reduces the clean
space. At a multi-test location use \(1-\prod Q\le\sum(1-Q)\) for
commuting individual tests there. The anchor and tip failures are
orthogonal, so \(\|\sum_t L_{i,t}^\dagger L_{i,t}\|\le W=2\).

Let \(P_{\rm data}=\prod_i P_i\). For the sharper comparison we have
\[
 1-P_{\rm data}\ \le\ \sum_{i,t} L_{i,t}^\dagger L_{i,t}.            \tag{8}
\]
Indeed all the terms on the right reduce the decomposition by **each**
edge's cleanliness: with a boundary failure the two clean-supported
terms vanish and exterior digits are controls. Any dirty sector pays
an anchor. On globally clean data, \(R_i Q_i=P_i=Q_i R_i\) and
\(R_i\le Q_{i5}\). Hence
\(1-R_i\ge Q_i-P_i+1-Q_{i5}\) by orthogonal subspaces.
The other failure supplies \(1-Q_{i0}\). Corners 0 and 5 cover the
two sublattices once each as the centre varies. Summing now dominates
a commuting sum of guarded flux and vertex violations with precisely
the desired zero space and integer spectrum. This proves (8) with
\(a_0=1\), without assuming mutual commutation of the transported
tests. For the extensive A23 §4 hypothesis, on all sectors
\[
 1-P_i\le 1-K_i R_i+\sum_{v\in i}(1-Q_v).
\]
Each of \(1-Q_{i0},1-Q_{i5}\) is bounded by the anchor plus its
corresponding failure; each occurs with multiplicity three in the
face sum. Thus \(E=\sum_i(1-P_i)\le7\sum_i S_i\) with \(S_i\)
the sum of all actual pulled-back failures, \(\|S_i\|,\|Y_i\|\le19\).
Conversely every such failure kills \(P_i\) by (3), hence
\(S_i\le19(1-P_i)\).

Equation (7) and connectedness give the unique scalar vacuum
\(\Omega\). Every readout can be reached with its neighbours at root.
Positivity, (8), and the converse inclusion just proved give the
**entire** zero space
\[
 \boxed{\displaystyle\mathcal U
   \big(|\Omega\rangle\otimes
   \operatorname{enc}\mathcal G_{\rm LW}(\mathcal H_3)\big)} .
\]
Here enc is the product of the two-site clean edge embeddings; there is
no ancillary degeneracy. The model has an exact ground-space solution,
not a perturbative effective Hamiltonian.

## 4. Uniform spectral gap

Here is the application of [A23 (9)](../A/FLAGSHIP_A23.md), with the
comparison argument included to specify exactly which hypotheses are
used. Positions form a path of length \(M-1=450\), with \(w_t\)
equal to \(1,1/3,1/9,1/27\), then \(1/81\) throughout. Use
\[
 \rho=\sum_{t>0}z_t=\frac{422}{2187},\quad
 T_\ell=\sum_{t\ge2\ell+1}z_t,\quad
 (T_0,T_1,T_2)=\frac{(1266,456,446)}{6561}.
\]
The largest closed neighbourhood is seven. The cruder condition
\(6\rho<1\) does **not** hold, but the direct-jump condition of
§4 is \(\delta=\rho+2\sum T_\ell=5602/6561<1\).
We use the sharper threshold coupling below. Write
\[
 R(x,y)=\sum_{\min(x,y)<t\le\max(x,y)}1/z_t,\quad
 c=\sum_x z_x R(x,0),\quad
 \beta=\frac{2\sum T_\ell}{1+\rho},\quad
 G=\frac c{1-\beta},\quad B=\frac c{1-2\rho/(1+\rho)} .
\]
Here \(c=24345449/243\), \(\beta=4336/7827<1\),
\(G=63517276441/282771\), \(B=63517276441/428895\).

**Scalar comparison.** In variables \(\psi_\eta=\Omega_\eta f_\eta\),
possibly data-vector valued, the path Dirichlet form at fixed other
positions uses mass \(z_t\) and conductance \(z_t\) on the edge ending
at \(t\), divided by the same prefix normalization. Conditional
variance is at most the mean square difference from the root, at most
\(c\) times this form by weighted Cauchy–Schwarz. Truncation only
removes nonnegative contributions to \(c\).

For rate-one conditional resampling, use a maximal coupling when a
cell updates. A single changed neighbour can only shorten the allowed
prefix at the common triangle. If there is any loss, all earlier
levels are present, so the variation distance is at most
\(T_\ell/(1+\rho)\) for the affected role; a longer unblocked tail
maximizes the lost fraction. With several changed neighbours use
the sum of the bounds (or the earliest new obstruction). For one
changed clock each other role occurs twice in the three triangles.
Thus the derivative of expected Hamming distance is bounded by
\(-(1-\beta)\) times this distance. Finite-volume eigenfunction
oscillation then gives resampling gap at least \(1-\beta\):
couple two starting configurations where a nonconstant eigenfunction
differs and let time tend to infinity. The resampling form is the sum
of conditional variances. Hence \(\mathscr K\) has inverse gap at most
\(G\). With the centre and exterior fixed the six neighbours induce
a six-cycle, giving column sum at most \(2\rho/(1+\rho)<1\) and
inverse gap at most \(B\) for just those six kinetic groups. Retreat
is possible in each such conditional space. Freezing owners can only
truncate prefixes.

**Reaching readouts.** Let \(A_i\) indicate that no neighbour holds
one of the centre's triangles. At fixed centre and outside of its ring
this event has conditional probability at least \(1/h_*\), where
\[
 h_*=\prod_\ell(1+\sum_{k\ne\ell}T_k)
 =170468002639/94143178827 .
\]
Send each blocker to root. Each of the three disjoint pairs contains
at most one blocker; the displayed product overcounts the preimage
weight relative to the cleared configuration. On this event the entire
centre path is available. Define
\[
 d_v=\sum_x z_x(R(x,v)+1/z_v),\quad
 (d_5,d_{25},d_{450})=(122741,261861,3407286).
\]
Project \(f_x\) by \(L_{i,v}\), telescope to \(v\), and finish with
the projected readout value there. Weighted Cauchy–Schwarz with
conductances on that path and final mass \(z_v\), followed by summing
over starts, gives cost \(d_v\) for the projected kinetic and test
forms. Orthogonality of anchor and tip splits the kinetic cost; the
corner may use it once more. Thus
\[
 \sum_v\|A_i L_{i,v}\psi\|^2
 \le D_0\langle\mathscr K_i+Y_i\rangle,\qquad
 D_0=\max(d_5,d_{450})+d_{25}=3669147 .
\]

**Full comparison.** Let \(\Pi_i\) project onto the conditional vacuum
of the six neighbours, at fixed centre and exterior. In a block of
event probability \(p\), \(\Pi_i A_i\Pi_i=p\Pi_i\) and
\(\|\Pi_i A_i(1-\Pi_i)\|\le\sqrt{p(1-p)}\). Splitting
\(\Pi_i A_i b\) at \(\Pi_i\) and summing block norms gives
\[
 \|\Pi_i b\|\le\sqrt{h_*}\|A_i b\|+
                  \sqrt{h_*-1}\|(1-\Pi_i)b\| .
\]
The full clock vacuum lies in each of these ranges. Apply the estimate
to \(b=L_{i,v}\psi\); take the direct-sum norm over \(i,v\). The
conditional gap applies to the second term since the data operators
commute with scalar kinetics. Each kinetic group occurs in six rings
and the data norm bound is \(W=2\). For
\(u=\langle\Omega|\psi\rangle\), \(H'=\mathscr K+\sum_iY_i\), this gives
\[
 \left(\sum_{i,v}\|L_{i,v}u\|^2\right)^{1/2}
 \le(\sqrt X+\sqrt Y)\langle H'\rangle^{1/2},
 \quad X=h_* D_0,\quad Y=6(h_*-1)WB .
\]
For \(\psi\) perpendicular to the kernel, \(P_{\rm data}u=0\).
Use (8) for \(\|u\|^2\) and the scalar bound for
\(\|\psi\|^2-\|u\|^2\). This proves the inverse-gap estimate
\[
 G+a_0(X+Y+2\lceil\sqrt{XY}\rceil)
 =\frac{681160234724873785656622148}{46985995847458174005}
 \le14\,497\,091 .                                                \tag{9}
\]
Here \(a_0=1\) and the ceiling inside the formula is 3,093,921.
The other sectors cost at least one. [Independent rational calculation
and clock-word verification](results/clock-final.log) give the asserted
uniform **full** gap in units of \(J\). It is a certified bound, not
an estimate of the actual lightest excitation.

## 5. Phase and level of identification

Conjugation by \(\mathcal U\) can be joined to the identity layer by
layer by local unitary paths. After undoing the transport compare to
the Hamiltonian with the same charges, **scalar** versions of all (7)
on the full space, and unconditional data energy \(E=\sum_i(1-P_i)\)
in place of the readouts. This operator has the same kernel: the wrong
sectors still cost one, the other factors separate, the commuting
data spectrum is integral and the scalar bound applies. The straight
segment stays gapped because each endpoint dominates a positive
constant times the common ground-space complement. The interpolation
uses no nonlocal sector projector as a term.

Now reduce every scalar ratio by a common factor \(\lambda\) from 1
to 0. For \(0<\lambda\le1\), masses acquire \(\lambda^{2t}\), so
each normalized suffix probability only decreases by monotone
likelihood ratio. Every summand \(z_x/z_t\), \(t\le x\), in \(c\)
also decreases or stays fixed. Thus the scalar bound remains uniform.
At zero every legal nonroot has its incoming diagonal penalty, even
at a held reservation; the unique clock vacuum is a product at the
root with free triangles. The auxiliary charges and hops may then
be replaced by product pinning by the same common-kernel argument.

The data Hamiltonian is the clean encoding of the string-net fixed
point up to another such straight segment. Explicitly, pin bad edge
pairs, impose the vertex projectors and the positive guarded flux
penalties \(Q_i-P_i\). These commute with the pinning and one another
and have the same kernel. Equivalently after blocking an edge, take
an onsite unitary sending its six clean states to a six-level system
times a fixed ancilla in \(\mathbb C^{16}\) (leave unused levels
penalized). If a literal tensor factor is desired, adjoin a six-level
product system per edge, swap the encoded labels to it by an isometry
extended to a unitary, and pin the original sites; the common-kernel
comparison now gives the ordinary net plus product sites. These
phase paths have bounded range and uniform gap; they need not have
two-body support or local dimension four along the comparison.

For a **unitary spherical** input on the oriented trivalent lattice
with the positive loop and orthonormal vertex convention of MODEL §1,
the punctured state space imposes the fusion rules and filling disks
imposes the weighted loop idempotents. This is the string-net/Turaev–
Viro identification of [Kirillov, 1106.6033](https://arxiv.org/abs/1106.6033),
§§4–7, in particular Lemma 5.3 and Thms. 6.4 and 7.3. Bulk particles
carry half-braidings, giving \(Z(\mathcal H_3)\); see also
[Kitaev–Kong, 1104.5047](https://arxiv.org/abs/1104.5047), §§3,5.
All hypotheses here use the full positive unitary H3 associator,
including its pentagon and duality checks. No choice between H2 and
H3 is inferred from the fusion ring. The torus dimension equals the
number of central simples, 12; for the explicit centre see
[Mäurer–Thiel–Vercleyen, 2601.20012](https://arxiv.org/abs/2601.20012),
§3.3. Its global dimension \((3+3d^2)^2\) is irrational.
This is **category-level L4**, not just agreement of dimensions or
modular data. We did not recompute the centre's full \(F,R\) tables.

## 6. Resource audit and replay

| Per translate | Count |
|---|---:|
| Clock sites | 162 (161 ququarts, one qutrit) |
| Data sites, triangle sites | 6, 1 |
| Clock positions | 451 |
| Transfers, reservations, data hops | 161, 3, 286 |
| Data hops by stage | 17; 70, 62, 63, 62; 12 |
| Clock–clock pairs (including transfers) | 477 |
| Clock–reservation pairs | 3 |
| Clock–boundary, clock–exterior pairs | 370, 68 |
| Distinct interacting pairs | 918 |
| Data matrix occurrences | 572 hopping and 19 tests |

The 48 frame permutations are coordinate conventions. Of 591 data
matrices, 229 are distinct and 99 occurrences are outside the Gaussian
rationals in this choice of frames. Only nine logical mixers (four
F3's, five F4's) and the dimension-line measurement need nonrational
input: frames spread those entries into later contacts. There is one
free energy scale. Individual hops have norm at most \(2J\), tests
at most \(J\), and the density expansion has small integer coefficients
independent of volume. The clock's small terminal probability is a
real cost even though no coupling tends to infinity or zero.

In D, source the supplied environment; run each job separately, e.g.

~~~sh
. ../theory.env && /usr/bin/time -l "$AUTOTQFT_PYTHON" -B scripts/check.py
~~~

In that command substitute the following filenames in order. The
independent verifiers also run directly on the supplied files.

| Job | Output and role |
|---|---|
| [build.py](scripts/build.py) | [cell](results/cell.json), [counts](results/build-final.log) |
| [contacts.py](scripts/contacts.py) | [matrix list](results/contacts.json), [log](results/contacts.log) |
| [verify_contacts.py](scripts/verify_contacts.py) | [strip physical frames](results/verify_contacts.log); recover the target frame from the false branch, verify the other branch including its phase |
| [check.py](scripts/check.py) | [replay the recovered logic](results/check1.log); vertex, legal and invalid channels, inverse terminal success |
| [identity.py](scripts/identity.py) | [open tensors and adjacent faces](results/identity0.log) |
| [exterior.py](scripts/exterior.py) | [all-exterior contraction and trace](results/exterior.log) |
| [clock.py](scripts/clock.py) | [word count, transfers, incidences, pairs, exact bound](results/clock-final.log) |
| [projectors.py](scripts/projectors.py) | [D17 program](results/projectors.json), [wall checks and bound](results/projectors.log) |
| [verify_projectors.py](scripts/verify_projectors.py) | [D17 program and tree verification](results/verify_projectors.log) |

The verifiers import no constructor. They share exact scalar or small
matrix arithmetic where applicable. On this host the time utility's
post-job \(\texttt{sysctl kern.clockrate}\) is denied and its wrapper
returns status 1 even for a successful script. The logs retain that
diagnostic; [budget.py](scripts/budget.py) additionally records elapsed
time and Darwin peak RSS in bytes using getrusage and sets an 835 s
alarm. Successful checks finished in under 40 seconds each at less
than 90 MB RSS. Earlier **build.log**, **check0.log** are the rejected
D15 shortcut. **clock.log** exposed the omitted left boundary charge;
**clock1.log** and **clock-final.log** check (6). The final cell
includes the boundary and reservation metadata explicitly.

## 7. Scope

This is exact and nonperturbative: **R0 for the ground space and
gap**, not a free-particle solution. The extensive conserved
syndromes isolate the physical problem and give an exact reduction
of the zero-energy equations, not all excited levels. The mechanism
escapes the proposed integrality barrier by using interacting
constrained clocks and a nonintegral associator directly. It does
not contradict any closure theorem for weakly integral categories.

One can name individually addressable trapped-ion qudits or
superconducting multilevel circuits as possible settings for the
programmed two-site matrices. No native implementation, symmetry
forcing these exact amplitudes, quantified robustness to programming
errors, pairwise frustration freeness, or small materials cell is
claimed. The exact-point L4 target is met; the more demanding physical
preference for simplicity remains open. The most immediate improvement
would be a shorter implementation of the signed ternary shifts and
their guards preserving the entire clean space. The scoped prior-art
claim is in [NOVELTY.md](NOVELTY.md).

## 8. D17: every individual term is a real projector

This option has 746 ququarts per cell, 1,496 different pairs, and
\(\Delta\ge J/1\,056\,190\,866\). There are just **ten** irrational
term occurrences per cell. This uses the fork, flag wall and normalization
of [A32](../A/MODEL.md) and [A64/A70](../A/FLAGSHIP_A23.md), with a
different program, stem weights and proof constants. The physical
Hamiltonian in this section replaces (6) and (7).

**Data program.** Use the same edge and triangle sites and the same
orientation. Use [projectors.json](results/projectors.json) in order:
**gate** gives index, control, accepted digits, target and an orthogonal
\(U\) (array of images of \(0,1,2,3\), or F3 or F4). **frame** and
**test** give the number of gates already passed, then the wire and the
action or success. Only frame permutations change the coordinates,
by the frame rule of §2. Conjugate subsequent predicates, target matrices
and tests by these permutation frames. There is **no** quadrature or
complex frame in D17. A ternary addition now takes only two gates:
apply the cyclic shift and its inverse for source 1 and 2 respectively,
fixing digit 3 and reversing these shifts for subtraction. Source 0 or
3 acts trivially. On all 16 digit pairs these are exactly the previous
free negation followed by three controlled reflections. There are
40 such substitutions. The remaining eight frame changes are just
relabelings. Thus \(n=246\) gates have the very same readouts after
0, 11 and 246 gates, including on invalid words.

**Clock and projectors.** Use three stem sites \(m_0,m_1,m_2\)
with alphabet \(L,R,u,v\), then \(n-1\) triples \(p_i,q_i,s_i\)
with alphabets \(LRUF,LRUF,0axb\), then \(s_n\) with alphabet
\(0axb\). These are independent four-level sites. Include one unit
diagonal projector onto the forbidden space for each of the following
one-site or pair conditions. For each hop below use (7) on the displayed
pair with identity label **divided by \(1+r^2\)**, where \(r=1/3\)
on the first five stem hops and \(r=1\) otherwise. All projectors
in this section have coefficient \(J\).

* Forbid \(R\) at \(m_0\). Between successive stem sites allow
  \(LL,Lu,Lv,uR,vR,RR\), hopping \(vR\to Lu\).
  At each stem require equality of the \(L\)-or-\(v\) predicate
  and the corresponding ownership indicator. Hop
  \((u,{\rm free})\to(v,{\rm owner})\). The five stem hops in path
  order are three reservations alternating with two transfers.
* Between \(m_2,p_1\) allow \(LL,LU,LF,uR,vR,RR\); hop \(vR\to LU\).
  On \(p_i,q_i\) allow \(RR,UR,LR,FF,LU,LL\); hop \(LR\to FF\).
  If \(s_i\ne0\) require \(p_i\in\{L,F\}, q_i\in\{R,F\}\).
  If \(s_i=0\) forbid \(F\) at either. These are **two pair rules**.
  Hop \(U0\to La\) on \(p_i,s_i\) and \(Rb\to U0\) on \(q_i,s_i\).
* Between \(q_i,p_{i+1}\), \(i<n-1\), allow \(RR,FR,UR,LU,LL,LF\);
  hop \(UR\to LU\). Require \(q_{n-1}=L\) iff \(s_n\ne0\).
  Hop \(U0\to La\) on \(q_{n-1},s_n\).
* For each \(s_i\), including \(s_n\), denote vector amplitudes in
  its occupied levels by \(a,x,b\). Write \(A=I-2P\) for the control
  sign, \(C=(I+U)/2,\ D=(I-U)/2\) for the target matrices of that gate.
  Add two separate pair terms with quadratic forms
  \[
       \tfrac12\|x-Aa\|^2,\qquad \tfrac12\|b-Ca-Dx\|^2 .
  \]
  Both are projectors: each unscaled row factor has product with
  its adjoint \(2I\), since \(CC^\dagger+DD^\dagger=I\) even for
  a 3-cycle. Tests are individual failures on the stated data wires
  conditioned on \(m_2=v\), \(q_{11}=U\), or \(s_n=b\), respectively.
  The only irrational projectors are the nine mixer target terms
  and the dimension-line test.

**Proof and constants.** Temporarily undo each positive normalization
(the unnormalized Hamiltonian is at most twice the actual one).
The local diagonal rules on a triple leave \(RR0,LL0\), eight active
words
\[
 UR0,\ LRa,\ LRx,\ LRb,\ FFa,\ FFx,\ FFb,\ LU0
\]
and one spurious \(LR0\). The flag hop links this last word to \(FF0\),
which pays at least one. The matrix with diagonal \(1,2\) and
off-diagonal \(-1\) is at least \(I/3\) by principal minors. Other
forbidden words pay their diagonal penalty; the flag block at nonempty
\(s_i\) is positive. Thus the local rule sum including the flag hop
dominates one third the diagonal complement of the ten intended words.
Summing these inequalities and the remaining diagonal restrictions
costs at least \(1/3\) on every invalid clock or mismatched reservation.

The allowed boundaries force a single active position: the stem
before it is passed, afterwards waiting, with the same ordering for
triples. Between triples a passed one can be followed by an active
or passed one, but never a waiting one. Only a passed triple can
precede an active one and all triples after an active one wait.
The stem and final pair conditions close the two ends. All hops
preserve this span: entry into a triple uses \(UR0\leftrightarrow LRa\)
and exit \(LRb\leftrightarrow LU0\); a flagged copy can do neither.
Thus the legal space reduces the Hamiltonian.

In this space compare each unnormalized fork with the two tree
edges \(a\to x\) labelled \(A\), and \(a\to b\) labelled
\(C+DA=1-P+PU\). If their errors are \(r,s'\), the actual sum is
\(\|r\|^2+\|s'-Dr\|^2\ge(\|r\|^2+\|s'\|^2)/3\), since
\(\|D\|\le1\). Keep only the flag edge at \(a\) between the two
copies. The other two flag edges vanish on every tree zero state
because both copies have identical transports. This comparison
therefore gives the same kernel, with an overall lower factor
\(1/6\) including normalization. Each original projector separately
kills that kernel.

Use the eight words above in the displayed order. Relative to the
first index of each triple the parent indices are
\((-1,0,1,1,1,4,4,3)\); for the final \(a,x,b\) they are
\((-1,0,0)\). The first six positions are the stem path. The kernel
formula of §3 uses these new legal words, root-to-position transports
on this tree, and \(w_t=3^{-\min(t,5)}\). The copied exterior actions
are still diagonal. All hypotheses of §4 hold with allowed prefixes
replaced by ancestor-closed subtrees truncated only at the stem
thresholds. Replace \(R(x,y)\) by the sum of inverse child masses
on the unique tree path. The centre readout inequality, data
comparison \(a_0=1,W=2\), and ring argument are unchanged. Here
\[
 \begin{gathered}
 M=1969,\quad \rho=9344/59049,\quad
 T=(9344,2054,1964)/59049,\quad \beta=26724/68393,\\
 c=6347890991/6561,\qquad
 h_*=312587774928793/205891132094649,\\
 (d_5,d_{93},d_{1968})=(1108425,3948801,66342683),\qquad
 D_0=70291484 .
 \end{gathered}
\]
In (9) the inner ceiling is 29,723,587; multiply the whole answer by
six and round up for the stated bound. The invalid-space cost
\(1/6\) is higher. The [exact computation](scripts/projectors.py)
produced [these constants](results/projectors.log).
[verify_projectors.py](scripts/verify_projectors.py) compares digit
maps between the literal mixers and tests to D14 and reconstructs
the tree [independently](results/verify_projectors.log).

For the phase path, undo the position transports by finite-depth
control on the local legal word. Compare by the common-kernel segment
to scalar tree hops with diagonal penalties for words outside the
intended local lists and the other diagonal rules, plus \(E\).
Hops in this auxiliary model are restricted to their local tree words
(for a flag just \(LRa\leftrightarrow FFa\)); equivalently each face
uses its bounded cell of clock sites and the involved reservation
to select legal endpoints. Invalid words cost at least one and legal
words are invariant. As in §5 reduce **all** scalar tree ratios
together so that every nonroot at
zero pays its incoming diagonal. The excess normalized suffix masses
decrease with the common multiplier since all competing earlier
positions are shallower. In \(c\), every descendant-to-ancestor
mass ratio decreases. This gives exactly the same uniform-gap
argument to the same \(Z(\mathcal H_3)\) fixed point.
