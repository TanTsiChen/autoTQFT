# What the pulse compiler costs

The strongest general constraint here is on the **physical spectral
gap**. Section 6 treats every two-site parent of a fixed family
of encoded subspaces. Sections 3 and 7 allow arbitrary biases with
a removable test. There are also lower bounds on the coefficient
field and on sites with more specific hypotheses.
The [two examples](FLAGSHIP_D3.md) use the compiler of
[Thread D](THEOREM_COMPILER.md) and A's exclusion walk. All energies
below include the common factor \(J>0\).

## 1. D42. A directly visible coefficient

Use either round-three input in its stated gauge. Suppose that in
computational coordinates, on the clean legal subspace, pulling the
physical success effect back along the ordered transport gives exactly
the vacuum disk. Allow complex one-site frames during transport. The
starting embedding, including any encoding of labels or clean product
work, must be defined over the coefficient field under consideration.
This includes the actual computational embeddings in D39–40.

Fix the two external labels at 0 and 1 **positions** to be \(\rho\)
and all other exteriors to be the unit. In walk labels put \(b_0=\rho\)
and \(b_1=\cdots=b_5=h\). Use vertex digit zero everywhere and
\(h=0,\rho\). These are two legal words \(k_h\). At the only vertices
with a potential nontrivial rotation the chart is already the
reference chart. The other four unit legs just propagate a cut unchanged.
Write \(d=d_\rho,\ v=\sqrt d,\ D^2=n+d^2\). The inverse vacuum column
of the two-vertex disk on these words, in units of \(1/D\), is
\[
 d_h\,\overline{F^{h\rho\rho}_{h}[(\rho,0,0),(0,0,0)]}
       =1,\ v
\]
respectively. Hence
\[
 \frac{\langle k_\rho|P|k_0\rangle}{\langle k_0|P|k_0\rangle}=v.
\]
[IX](results/r3/local0_IX.log) and [Klein](results/r3/local0_V4.log)
also verify this directly with the two inserted loop tensors.

If all contact entries lie in a conjugation-closed field \(K\), the
pullback is defined over \(K\). Indeed each transport is a unitary
obtained from its forward hopping coefficient by removing a scalar.
The product and its adjoint occur together. The squared scalar can be
obtained from the norm squared of any column, and lies in \(K\).
Even an unspecified common success normalization cancels in this ratio.
Thus **\(v\in K\)**. The dimension has norm \(-n\) in its real
quadratic field, so is not a square there. In particular
\(X^4-nX^2-n\) is irreducible and \(v\) has a nonreal conjugate.
A real element of a CM field belongs to its totally real part.
This excludes even a finite cyclotomic palette in this fixed readout.
It gives no minimum number of independent tunings and does not obstruct
a different ground-space representation or a model in the same phase.
Compare [A23 §7](../A/FLAGSHIP_A23.md) and
[B63–65](../B/CARDS.md) for related field arguments.

## 2. D43. A site bound for sequential changes of basis

Here are the precise architectural assumptions.

1. Use the physical edge and vertex registers of D39 or D40, one shared
   owner per primitive face, three reservation sites without data hops,
   and one pulse. Transfers are scalar. A later ququart has at most
   two internal data steps. With the four-site windows of the term
   lists, each fifth such ququart can carry at most one.
2. Work in product frames. One elementary data step touches at most
   two sites and has operator Schmidt rank at most two across their
   cut. This includes a one-wire correction and the additive hopping
   labels of compiler §4. Work is in a fixed product state at block
   boundaries. There are two separate vertex guards with single-site
   readouts computing the exact predicates, four separate chart changes,
   then four separately exact unitary merges on **all** admissible columns of
   their local registers. Each block has its own interval of steps.
   Each chart acts correctly for the legal incident triples. Only
   these ten blocks will be charged.
3. In each merge the outside registers \(a,b,c,z\) are logically
   returned unchanged. No step couples two different outside registers.
   With all four fixed at \(\rho\), an incident elementary step preserves
   that outside value and reduces to a local action on its other
   register. Ordinary computational controls have this property.
   The intermediate IX phase swaps on group levels also fix \(\rho\).
   Treat each two-site Klein edge as one register when counting cuts.

For a bipartition, expansion into sums of product matrices bounds
the rank of the product by the product of the ranks. Restriction
to a product input subspace and projection to a product output
subspace cannot increase it. This is the operator Schmidt rank
method of [Nielsen et al.](https://arxiv.org/abs/quant-ph/0208077),
§III. It applies even with arbitrary completions on invalid words.

**External labels.** Vary just one outside label over the \(n\)
invertibles while setting the others to \(\rho\). The middle edge
is \(\rho\). With first and second multiplicities \(i,j\), take
the following unnormalized inputs independent of the varying label.

| Variable | Input on the two digits | Why the output vectors are independent |
|---|---|---|
| \(a\) | \(\sum_j|0,j\rangle\) | the character rows on the first output |
| \(b\) | \(|0,0\rangle\) | distinct shifts of the second output |
| \(c\) | \(|0,0\rangle\) | distinct shifts times phases |
| \(z\) | \(\sum_i|i,0\rangle\) | Fourier orthogonality selects \(p=-z\) |

Putting the variable into equal superposition produces Schmidt rank
\(n\) across its cut from a product across that cut. Each such cut
requires at least \(\lceil\log_2 n\rceil=2\) crossing steps. By item
3 these cost at least eight separate steps and, at four \(\rho\)'s,
none contribute to the following internal ranks.

**Internal labels.** For the two vertex cuts restrict the middle
edge on input and output to \(\rho\). Realign the resulting
operator with rows \((i,p)\) and columns \((j,q)\). This is
\[
  A_{ip,jq}=[q=i+j]\,\overline{a(j)b(p-j)\chi(p,q)}.
\]
It has full rank \(9,16\) respectively. For the other vertex use
the transpose. With only the input edge fixed at \(\rho\), take
the output edge as row and \((i,j,p,q)\) as column, including zeros
for invalid outputs. This rank is \(n+1\). The \(n\) group rows
are supported at \(p=q=0,\ i+j=-f\) with disjoint nonempty support.
The last row has other nonzero positions. Exact field elimination
of all these small matrices and the exterior witnesses is in
[check_ng_rank.py](scripts/check_ng_rank.py), with
[IX](results/r3/rank1_IX.log) and [Klein](results/r3/rank1_V4.log)
outputs. The same checker tests the outside-step hypotheses in
the recovered logical file. Resets are logical identities.

Each vertex needs at least four internal incidences, the middle
edge at least \(\lceil\log_2(n+1)\rceil\). An internal step counts
at most twice. Each merge therefore costs at least 13 or 14 steps.

**Guards and charts.** Each must connect its three label registers
and its vertex digit in its interaction graph, even through work.
For a disconnected guard, the accepted computational words would
factor over components since every success is a separate one-site
condition. Splice the all-unit, zero-digit success and the all-\(\rho\),
digit-one success. If the labels split across components, one splice
has exactly one \(\rho\). If just the digit separates, one splice
assigns digit one to three units. Both contradict the guard.
For a chart, changing any one incident \(\rho\) to a group element
with the other two fixed and input digit zero changes the output
digit state. The three-\(\rho\) column has a nonzero off-diagonal
component for either rotation power, while the mixed triple has
only digit zero. Each label must be connected to the digit.
Thus every one of these six blocks costs at least three steps.

In total \(g\ge4(13)+18=70\) or \(g\ge4(14)+18=74\).
For \(s\) post-reservation sites require \(2s\ge g\), or
\(2s-\lfloor s/5\rfloor\ge g\) with the stated windows.
Adding the shared registers, one owner and the three reservation
sites costs 9 for IX and 12 for Klein, even before work.

| Bound in sites per primitive cell | IX | Klein |
|---|---:|---:|
| At most two data steps per post-reservation site | 44 | 49 |
| With the actual four-site windows | **48** | **53** |

These bounds leave a substantial interval for optimization. Fusing
blocks, using different encodings, interacting outside controls, and
more general clock graphs can evade the hypotheses.

## 3. D44. Arbitrary positive biases cannot save a long flux path

Let \(N\) now denote the number of faces. On the torus take a
translation-invariant exact compiler with the following properties.

* In the transported legal sector its kinetic form is scalar on data,
  with normalized positive vacuum \(\Omega\). A transition changes
  one face clock, including any forced owner updates. Its edge group
  in units of \(J\) is \(\kappa_e\|\psi_y-r_e\psi_x\|^2\),
  \(0<\kappa_e\le1,\ r_e>0\), with \(\Omega_y=r_e\Omega_x\).
  A face follows an oriented path or rooted tree, so a child
  configuration has at most one incoming edge for that face.
  Reservations are acquired along an initial stem, then held.
  Holding all three triangles excludes nearest neighbours from
  doing so simultaneously.
* The actual kernel is the scalar vacuum times the clean string-net
  vacuum after transport. On **any** clean vertex-legal datum all tests
  other than the flux readouts vanish. At a face its flux readouts
  vanish on all such data with vacuum flux there. All flux readouts
  are at graph distance at least \(L\ge1\) from the set where that
  face has fewer than three reservations. These statements concern
  pulled-back positive tests individually.
* The input is nonpointed. In particular non-weakly-integral inputs
  qualify. No bound on clock-vacuum endpoint probabilities or on
  neighbouring correlations is needed.

Order energies from \(E_1=0\), with multiplicity. Write \(r\) for
the rank of the centre. Put
\[
 M_{xy}=\sum_a\dim\operatorname{Hom}(x,a y a^*),\qquad
 q_1=\operatorname{tr}M-r .
\]
Then
\[
 \boxed{\quad 0<\Delta=E_{r+1}\ \le E_{r+Nq_1}\ \le J/(2L^2).\quad}       \tag{13}
\]

**Puncture space.** On clean vertex-legal data impose all plaquette
projections except at \(k\) chosen faces. This is the torus with
those \(k\) punctures unfilled by
[Kirillov](https://arxiv.org/abs/1106.6033) Thm. 3.9, (4.1),
(5.2) and Lemma 5.3, the same identification used by A69.
For \(k\ge1\) choose a periodic strip of \(k\) rectangles, one row
high. It has \(k\) vertices at the punctures. The opposite horizontal
edges of each rectangle are identified, as allowed in §4 there.
With vertical labels \(x,y\), summing the horizontal label gives
\(\sum_a\dim\operatorname{Hom}(1,x^* a y a^*)=M_{xy}\).
Gluing gives \(\operatorname{tr}M^k\). At zero punctures the answer
is \(r\). In particular requiring a **failed** flux at just the one
omitted face has dimension \(q_1\).

To see strict positivity, let \(U\) be the matrix of the forgetful
functor from the centre, columns indexed by simple central objects.
Kirillov Thm. 8.2 gives \(M=UU^t\) by adjunction. Each column has
squared length at least one. Equality throughout would mean every
central simple forgets to one simple, making \(M\) diagonal. Yet its
unit column represents \(\bigoplus_a a a^*\), which contains a
nonunit simple for a nonpointed input. Thus \(q_1>0\).

**Profile.** At face \(i\) let \(u_i\) be the distance of its local
position from insufficient reservations, capped at \(L\), and set
\(f_i=1-u_i/L\). Write \(A_i\) for full reservation. A translate
of the owner triangle contains at most one fully reserved face.
By translation invariance the probability \(p=\Pr_{\Omega^2}(A_i)\)
is at most \(1/3\). For any unit vector \(\zeta_i\) of the fixed
single-failure space take \(\psi_\sigma=\Omega_\sigma f_i(\sigma)
\zeta_i\). Its squared norm is at least \(1-p\). It kills every
readout. Only steps of face \(i\) cost energy. On a contributing
edge the child is fully reserved, since reservations are acquired
on a stem and retained on the subsequent tree. Equivalently the
insufficient positions form an ancestor-closed prefix, an assumption
of the reservation rule here. The edge energy is at most
\(J\Omega_y^2/L^2\). Sum once over each such child. The quotient is
at most \(Jp/((1-p)L^2)\). Different failure sets give orthogonal
data, hence zero kinetic cross terms. Tests annihilate the trials
and the actual ground space. Min–max proves (13).

In the window implementations \(L\) is the number of transitions
from position 5 to the tip, a conservative distance since 5
already holds every reservation. This is at least the number of
data hops after the stem. Arbitrarily raising the weight of the tip
cannot avoid (13). For general kinetic normalizations replace \(J\)
by the largest incoming diagonal strength. The theorem does not
cover clocks with flux shortcuts or non-scalar dynamics in the
transported sector.

## 4. D45. Many low-lying levels

For a **fixed** set \(S\) of \(k\) failed plaquettes, all others
satisfied, commuting inclusion-exclusion gives the data dimension
\[
 q_k=(-1)^k r+\sum_{\ell=1}^k(-1)^{k-\ell}
              {k\choose\ell}\operatorname{tr} M^\ell .
\]
Logical fluxon counting is known, see
[Ritz-Zwilling et al.](https://arxiv.org/abs/2309.00343), Eq. (17).
Its use here is variational on the **microscopic** Hamiltonian.
For these near-groups \(M\) has group block \(nI+\mathbf1\mathbf1^t\),
mixed column \(n\mathbf1\), and bottom entry \(n(n+2)\).
Hence the two sequences start with \(9,297\) and \(16,756\).

Multiply the profiles for \(i\in S\). Each test vanishes and the
kinetic cost is a sum over the selected clocks with all other
profile squares retained. For \(k=2\) the squared norm is at
least \(1-2/3\) and the numerator at most \(2J/(3L^2)\). Thus
\[
 E_{r+Nq_1+{N\choose2}q_2}\le 2J/L^2 .
\]
There is also an arbitrary-bias count for growing \(k\).
Write \(a=\lfloor N/3\rfloor,\ b=N-a\), since summing triangle
occupancies bounds the number fully active by \(a\). For
\(1\le k\le b\) at least \(\lceil {b\choose k}/2\rceil q_k\)
orthogonal trial dimensions, in addition to the kernel, have a
common Rayleigh bound
\[
                    \frac{2akJ}{(b-k+1)L^2}.                         \tag{14}
\]
Indeed set \(t_i=f_i^2\). At least \(b\) of these numbers equal one.
The sum of trial squared norms over sets for one unit datum each
is the mean of the elementary symmetric polynomial \(e_k(t)\),
at least \({b\choose k}\). Counting children as in (13), the sum
of kinetic numerators is at most \(Ja\,\mathbb E e_{k-1}/L^2\).
Each product of \(k-1\) variables extends by at least \(b-k+1\)
ones, so \(ke_k\ge(b-k+1)e_{k-1}\). At least half the total
squared norm has quotient at most twice the weighted average.
Each norm squared is at most one. All \(q_k\) orthogonal choices
for each qualifying set have the same quotient, and cross terms
vanish as before. This proves (14) without clock independence.

**At the listed couplings** a stronger estimate uses the resistance
profile of [A67–69](../A/FLAGSHIP_A23.md) §14. With root mass one,
single-clock unnormalized masses \(z_j\), and unit incoming diagonals,
put \(R_t=\sum_{j=1}^t1/z_j,\ R=R_{\rm tip}\) and replace \(f_i\)
by \(1-R_t/R\). In a slice with other clocks fixed, admissible
positions are a prefix, the squared mass at \(t\) is the root
mass times \(z_t\). The energy for that clock is at most its
slice root contribution to the trial squared norm times
\(J\sum_t z_t(1/(z_tR))^2=J/R\). The other factors are constant
in that slice, even at zero. Summing over slices and clocks gives
\[
               E_{\sum_{\ell=0}^k{N\choose\ell}q_\ell}\le kJ/R,
               \qquad q_0=r.                                       \tag{15}
\]
This counts levels. The trials need not be eigenstates and the
physical spectrum need not conserve the logical punctures.

| Instance | \(R\) | \(L\) used | Index at \(J/R\) on \(10\times10\) | Index at \(2J/R\) |
|---|---:|---:|---:|---:|
| IX | 28,235,025 | 1,804 | 918 | 1,471,068 |
| Klein | 24,110,025 | 1,540 | 1,628 | 3,743,828 |

[Independent arithmetic](scripts/check_ng_economy.py) uses only
the inputs and physical lists. [IX](results/r3/econ0_IX.log),
[Klein](results/r3/econ0_V4.log). The nine-face weight checks
exercise the inequality. Its general proof is the counting above.

## 5. D46. Why the distance matters

For a counterexample to a bound using total padded length, append
arbitrarily many identity hops of ratio \(s=1/2\) **after** the
last readouts of either example, retaining all reservations.
Use the same signed windows, keeping the readouts at the original
positions. The added tail mass is at most \(z_{\rm tip}/3\), so the
two heat-bath contraction constants still have uniform slack.
Here is a replacement for the crude root telescoping estimate
in compiler §6.

For a fixed prefix ending at the old tip \(T\) set
\(b_j=s^j(f_{T+j}-f_T)\). Then \(b_0=0\) and
\(b_j-s b_{j-1}=s^j(f_{T+j}-f_{T+j-1})\). The geometric convolution
has \(\ell^2\) norm at most \(1/(1-s)\), by the triangle inequality
for the shifted sequences. Thus
\[
 \sum_{j\ge1} z_{T+j}\|f_{T+j}-f_T\|^2
 \le (1-s)^{-2}\sum_{j\ge1} z_{T+j}\|f_{T+j}-f_{T+j-1}\|^2 .
\]
Truncate both sums at the same last position. For distance to root
or to a readout, split each tail difference at \(T\) using
\(\|u+v\|^2\le2\|u\|^2+2\|v\|^2\). The extra tip contribution
is at most \(2/3\) of its old term. The old comparison constants
\(c,d_v\) may thus be replaced by \(2c+8,2d_v+8\) respectively
for these power-of-two tails. For prefixes ending before the tip
nothing changes in the root estimate. The readout estimate only
uses cleared faces. The rest of compiler §6 gives a uniform
positive gap independent of padding. This example explains the
hypothesis on essential test distance in (13).

## 6. D59. An inverse gap bound for every pair parent of a fixed clock code

Here the **interaction terms are unrestricted** within the class below.
Arbitrary regroupings, data-dependent hopping, long-range pairs,
nonconserving terms and any diagonal energy scales are allowed. There
need not be any positive groups. The restriction is on the encoded
subspace. The result extends D44 to arbitrary parents and bounds
the inverse gap in hopping units. It gives no lower bound on sites
for a different encoding.

Choose one cell. Its clock has \(s\) sites, one occupied site
\(j\), possibly several occupied levels there. Every other site is in
a fixed vacancy state, except marked separators with orthogonal left
and right vacancies determined by which side of the occupation they
are on. All occupied levels are orthogonal to vacancies. Let \(P_j\)
select this whole word space with the other systems unrestricted.

* \(H\) is any sum of one- and two-site Hermitian terms. Its exact
  ground projector \(\Pi\) is supported in \(\sum_j P_j\).
* \(\Pi P_j\Pi=p_j\Pi\). This allows arbitrary entanglement with
  the other cells, owners and data. In the displayed models it
  follows from the state-independent clock amplitudes and controlled
  unitaries.
* For each pair \(j,k\), let \(J_*\) bound the norm of the **combined
  transition block** between occupancy of \(j\) with the corresponding
  vacancy at \(k\), and the reverse. A uniform bound on the combined
  pair interactions suffices. Splitting coefficients among many
  summands has no effect on this normalization.

Join \(j<k\) iff no separator is strictly between them. Call this
graph \(E\). For every real \(f\) of nonzero variance,
\[
 \boxed{\qquad
 \frac{\Delta}{J_*}\le
 \frac{\sum_{jk\in E}\sqrt{p_jp_k}(f_j-f_k)^2}
      {\sum_j p_j f_j^2-(\sum_j p_j f_j)^2}.
 \qquad}                                                         \tag{16}
\]
Count unordered edges. Different occupied sites give two orthogonal
local factors. An intervening separator gives a third. Thus
\(P_j H P_k=0\) off the graph for \(j\ne k\). On a graph edge only
the physical pair \(jk\) can contribute, and
\(\|P_j H P_k\|\le J_*\), even between superpositions of levels.

Subtract \(E_0\) from \(H\). For a ground vector \(v\) write
\(v_j=P_j v\) and \(F=\sum f_jP_j\). The row and column sums of
\(\langle v_j,Hv_k\rangle\) vanish. Expanding the square gives
\[
 \langle Fv,H Fv\rangle
   =-\tfrac12\sum_{j,k}(f_j-f_k)^2\langle v_j,Hv_k\rangle .
\]
Subtracting \((\sum_jp_j f_j)v\) from \(Fv\) gives a vector orthogonal
to the **whole** kernel, with squared norm equal to the variance times
\(\|v\|^2\). Taking absolute values proves (16) and even bounds the
first \({\rm rank}\,\Pi\) levels above the kernel by min–max. Coupling
to illegal configurations poses no problem in this expectation.

**A useful class.** Take bounded windows, a tail with \(p_j=C m_j\)
where \(1\le m_j\le 3\), and a bounded number of initial sites.
No lower bound on \(C>0\) is needed. Set \(n=(j-j_0)_+\) with \(j_0\)
past every neighbour of the initial sites. Use
\(f_j=n(n-b)\), \(b=\sum m_j n^2/\sum m_j n\), summing over the tail.
The mean is zero and \(C\) cancels. The denominator divided by \(C\)
is at least \(\min_b\sum_{n=1}^K n^2(n-b)^2\) for \(K=s-1-j_0\).
This equals \(\sum n^4-(\sum n^3)^2/\sum n^2=\Theta(K^5)\).
There are \(O(K)\) edges of bounded length and the maximum difference
is \(O(K)\). Thus **\(J_*/\Delta=\Omega(K^2)\)**. This applies to
any parent with these clock statistics even if it redesigns the entire
interaction graph. The length here is the flat part, consistent with D46.

For constants in exact arithmetic a second profile is stronger.
In D14/39/40 all sites \(j\ge3\) have the same claims and all their
internal positions have equal mass, so \(m_j\) counts those levels.
Use \(j_0=7\) above. Define \(g=0\) through separator 7, increase by
one per complete window to the last separator, put each interior site
at the midpoint and keep the last value \(\ell\) on any trailing
fragment. Use \(f=g(2\ell-g)\) and subtract the actual mean.
No gradient touches a non-tail site. Bound
\(\sqrt{m_jm_k}\le(m_j+m_k)/2\) and the variance below by
\((1-\beta)C\sum m_j f_j^2\) by Cauchy–Schwarz. One can use
\(\beta=z_5\sum_{j\ge3}m_j\) since replacing that cell by root at
fixed other cells bounds its total tail probability by this number.
For the [padded two-colour program](FLAGSHIP_D4.md) every clock site
is a separator. Use the tail from site 4, \(g=(j-4)_+\), \(m_j=2\)
there, \(\beta=2(s-4)9^{-7}\). In all cases the known kernel suffices.

| Exact code | Clock sites | Pairs allowed by word distance | Certified \(J_*/\Delta\) for **any** parent |
|---|---:|---:|---:|
| D14 | 162 | 477 | \(\ge707\) |
| D39 | 647 | 1,932 | \(\ge11,570\) |
| D40 | 553 | 1,652 | \(\ge8,578\) |
| D55 padded full face | 148,104 | 148,103 | \(\ge8,230,062,572\) |

For the displayed parents \(J_*\le J\) since intersite transfers
are single unit-norm partial isometries with coefficient at most \(J\).
The D55 figure concerns the specified **padded** code. It gives an
upper as well as a lower bound on that model's gap. The original D44
and resistance estimates can be sharper where their extra hypotheses
apply.

## 7. D60. Arbitrary bias with one removable readout

There is a version with no flat part. Opening the last test must give
a two-site Hamiltonian \(H_-\) with a normalized eigenvector \(v\)
at the original ground energy \(E_0\), so \(H_-v=E_0v\). Require
\[
 v=\sum_j P_jv,\qquad \Pi P_jv=0,\qquad
 P_j(H-H_-)P_k=0 \quad (j,k\text{ both outside the tip sites}).
\]
Use the same two-body transition bound for \(H_-\). No other
constraint on its other eigenstates, matrix elements or zero-sector dynamics
is needed. In D39/40 remove the terminal failure contacts at just one
face. The exact once-punctured failure data of §3 dressed with the same
clock have these properties. All other readouts vanish. Each clock
projection commutes with the dressing, proving the required
orthogonality. This proof works at arbitrary compatible positive
biases with the same triangular packing symmetry. The assumption here
concerns a pair of open and closed models. The single-code assertion
in §6 required no open model.

Use (16) with weights \(\|P_j v\|^2\), without mean subtraction and
with second moment instead of variance. Indeed the trial \(Fv\) with
\(f=0\) on the tip pays exactly its \(H_-\) expectation and is
orthogonal to the closed ground space. Take \(f=1-g/\ell\) with \(g\)
as in §6 and the only tip at the final site. Every nonzero edge
difference has both ends after site 2. Let \(p\) be the mass after
site 2, at most \(1/3\) by full reservation and the translate triangle
bound. The sum of squared \(g\)-differences at a separator is at most
\(2(1+4/4)=4\) and at an interior site at most \(1/2\). The arithmetic
mean bound on each geometric mean gives
\[
 \Delta\le \frac{2p}{1-p}\frac{J_*}{\ell^2}\le \frac{J_*}{\ell^2}.
\]
Thus the inverse gap in hopping units is at least 16,129 for D39 and
11,881 for D40 even allowing arbitrary positive biases and arbitrary
pair parents in this removable-test class with \(p\le1/3\). These
constants are weaker than the original D44 values for a specified path.
In exchange every possible extra physical pair shortcut and arbitrary
within-site dynamics have been allowed. With no packing one can retain
\(2p/(1-p)\) for \(p<1\).

[Checker](scripts/check_d4_economy.py), [exact log](results/r4/econcheck.log)
and [fractions](results/r4/economy.json). The window graphs are
recomputed by local word distance. The plain path uses direct polynomial
sums. See [the literature comparison](NOVELTY.md) for the variational
precedents.
