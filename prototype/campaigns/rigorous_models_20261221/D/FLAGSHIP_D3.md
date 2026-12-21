# D40 and D39 · Two-body parents for two Izumi near-group centres

**Main result.** On the honeycomb torus of [compiler §1](THEOREM_COMPILER.md)
with both periods at least ten, take the primitive translates of the
one-cell list below. Each model has one overall scale \(J>0\),
one-site and two-site terms only, an exact ground space and a full
gap bounded independently of volume. Frustration freeness is for
positive groups of terms. No perturbation expansion is used.

| | D40 · Klein four plus four | D39 · Izumi–Xu |
|---|---:|---:|
| Authoritative terms | [V4_terms.json](results/r3/V4_terms.json) | [IX_terms.json](results/r3/IX_terms.json) |
| Complete \(N,F\) | [V4.json](results/r3/V4.json) | [IX.json](results/r3/IX.json) |
| Primitive cell | 563 ququarts, 3 qubits | 657 ququarts |
| Total sites per face | 566 | 657 |
| Addressed pairs | 3,153 | 3,549 |
| Input multiplicity | 4 | 3 |
| Torus ground dimension | 28 | 18 |
| Lower bound \(\Delta/J\) | \(1/98\,472\,251\) | \(1/137\,904\,641\) |
| Upper bound \(\Delta/J\) | \(1/24\,110\,025\) | \(1/28\,235\,025\) |
| Data matrices outside \(\mathbb Q(i)\) | 21 of 1,996 | 215 of 2,240 |

The categories are the Drinfeld centres of the specified **unitary
associators**. Both centres have fusion coefficients at least two.
D40 is the requested L4 near-group example with the precise
non-WZW result in §1. D39 is L3 if one insists on excluding
ordinary quantum-group products. The distinction matters here.
R0 refers to the exact ground space, logical order and proved gap.
The energies above the gap are not solved. Neither cell meets an
unqualified small-cell or naturally protected coupling requirement.

## 1. Exact input and category level

Write \(G=\mathbb Z_2^2\) or \(\mathbb Z_3,\ n=|G|\), and \(r=\rho\)
for label \(n\). The unit is 0. Klein integers use low bit first,
addition is XOR. The fusion ring and dimensions are
\[
 g h=g+h,\quad g r=r g=r,\quad r^2=\sum_g g+n r,\qquad
 d=d_r=(n+\sqrt{n^2+4n})/2,\quad v=\sqrt d,\quad D^2=n+d^2=n(d+2).
\]
All group labels have dimension one. Duality is group negation and
\(r^*=r\). The global dimension of the centre is \(n^2(d+2)^2\),
irrational in both cases.

**Provenance.** Use [Evans–Gannon, 1208.1500](https://arxiv.org/abs/1208.1500),
Corollary 5 and Table 2, building on Izumi, *The structure of sectors
associated with Longo–Rehren inclusions II*, §§5–6. The normal gauge
and exact branch data were available in the frozen checkout, in
prototype/jl/src/CyclicNearGroupCuntzCategory.jl (functions
**visit_normal_gauge_F** and **z3_plus_3_invariants**) and
prototype/jl/cyclic_near_group_invariant_artifact_test.jl
(**v4_invariants**). [v4_data.py](scripts/v4_data.py) and
[ix_data.py](scripts/ix_data.py) transcribe the formulas. These
are known categories and known associator constructions.

Take \(i^2=-1\) and the following bicharacter \(\chi\), quadratic
function \(A\), vector \(B\) and scalar \(c_0\).

* **Klein.** Put \(\chi(g,h)=(-1)^{g\cdot h}\) with the binary dot
  product, \(c_0=1,\ A=(1,-i,i,1)\) and
  \(B=(-1/d,(-1-i)/(2\sqrt2),(-1+i)/(2\sqrt2),1/2)\).
* **IX.** Put \(\omega=(-1+i\sqrt3)/2\),
  \(\chi(g,h)=\omega^{gh},\ c_0=(\sqrt3-i)/2,\ A=(1,\omega,\omega)\)
  and
  \[
    B=\left(-1/d,\frac{\omega}{2}(1/d+iv/\sqrt3),
                       \frac{\omega}{2}(1/d-iv/\sqrt3)\right).
  \]
  The quadratic for the last two entries has sum \(\omega/d\)
  and product \(\omega^2/3\). Its discriminant is
  \(-\omega^2d/3\), since \(1/d^2=(4-d)/3\). The first root
  has negative real part. No approximate phase fits enter.

**All entries.** Use source rows as in compiler (2). In
\(F^{abc}_z\) the row \((e,u,w)\) indexes \(ab\to e,ec\to z\)
and the column \((f,p,q)\) indexes \(bc\to f,af\to z\).
Only legal slots occur, numbered from zero. Kets transform by
\(F^t\). The following cases are in order, with \(a,b,c,z\) in
\(G\) when written as group variables. Unspecified one-channel
entries in the first three cases are one.

1. First leg \(a\in G\). With \(b\in G\) use one. With middle
   \(r\) and last \(c\in G\) use \(\chi(a,c)\). At \(a r r\to r\)
   use \([p=w]\overline{\chi(a,w)}\).
2. For \(r b r\) use \(\chi(b,z)\) for group output and
   \([q=w-b]\) for output \(r\). With group last leg use one.
3. For \(r r c\to r\) use
   \([u=q+c]\overline{A(c)}\chi(c,q)\).
4. For \(r r r\to z\in G\) use
   \(c_0 A(p)\overline{\chi(u,z+p)}/\sqrt n\).
5. At \(r r r\to r\), denote \((g,0,0)\) by \(G_g\) and
   \((r,u,w)\) by \(W_{uw}\). The rows are
\[
\begin{aligned}
 F[G_g,G_f]&=\overline{\chi(f,g)}/d,\\
 F[G_g,W_{pq}]&=\overline{c_0\chi(p,q)}\chi(q,g)/(\sqrt n\,v),\\
 F[W_{uw},G_f]&=[f=-u-w]\,\overline{A(w)}/v,\\
 F[W_{uw},W_{pq}]&=[q=u+w]\,
           \overline{B(p-w)A(w)\chi(p,q)}.
\end{aligned}                                                        \tag{1}
\]
Even a scalar entry one can move the physical label.

**Serialization.** Four successive label digits name each block.
**left**, **right**, **source_rows** have the order above. A scalar
is a list of rational strings. Klein uses \(v^j i^b\) at index
\(j+4b\). IX uses \(v^j(\sqrt3)^a i^b\) at \(j+4a+8b\), with
\(0\le j<4,\ a,b\in\{0,1\}\). Use the positive real roots.
Klein has \(\sqrt2=(d-2)/2\). Irreducibility of the quartic follows
from the negative norm of \(d\). In IX, adjoining \(\sqrt3\)
doubles the degree since otherwise the real quartic would be the
totally real biquadratic field generated by \(\sqrt3,\sqrt{21}\),
contrary to its nonreal embeddings. Adjoining \(i\) doubles each
real field. The degree 8 and 16 power-basis generators are
\(v+i\) and \(v+\sqrt3+i\). The conversion scripts check invertibility
over the rationals. The intended root has maximal real part and
positive imaginary part, last in real-imaginary lexicographic order.
The other \(v\)-roots are negative or purely imaginary.

**Verification.** The unmodified frozen **category.verify** with
**braided=False** returned **PROVED** on both multiplicity inputs.
The spec uses one-based slots and implicit strict units. A separate
read-only check evaluates its coefficients back in the displayed
basis, checks every fusion dimension and block unitary, recovers
the source invariants and tests (3.2)–(3.4) of Evans–Gannon. It also
checks every pentagon including strict units using the package
equation enumerator and independent field arithmetic. All
\(d_a F^{a a^* a}_a[0,0]\) equal one, supplying the standard
dual cups of compiler §1.

| Input | Explicit nonunit coordinates | All blocks | All entries | Pentagon components | Signed monomials |
|---|---:|---:|---:|---:|---:|
| [Klein spec](results/r3/V4.spec.json) | 698 | 177 | 816 | 20,672 | 738,576 |
| [IX spec](results/r3/IX.spec.json) | 263 | 94 | 333 | 5,346 | 83,871 |

**The centre.** The exact category claim is \(Z(\mathcal C)\)
for the above input, via the gapped path of §5. No braiding on
the input is required. For the following derived invariants use
the half-braiding calculation in Evans–Gannon §4.3, (4.49)–(4.57),
rather than any conjectural identification of modular data in §4.4.
The forgetful images are \(g,\ g+r,\ g+h+r\) with \(g\ne h\)
unordered, and \(r\), with counts \(n,n,\binom n2,n(n+3)/2\).
Thus the centre rank is \(n(n+3)\). Let \(C_{gh}\) be the third
type. The vacuum multiplicity is two in
\[
 C_{01} C_{02} C_{03}\quad\text{(Klein)},\qquad
 C_{12} C_{12} C_{12}\quad\text{(IX)} .
\]
For reproduction, in unnormalized \(S\) (multiply by \(D^2\)),
row \(C_{gh}\) on either of the first two types at \(k\) is
\((d+2)\chi(g+h,k)\) up to joint conjugation. On \(C_{kl}\) use
\((d+2)(\chi(g,k)\chi(h,l)+\chi(g,l)\chi(h,k))\). On the last type
it vanishes. The three-row product summed over columns divided by
the corresponding dimension is exactly \(2D^4\). The
[exact check](scripts/check_ng_economy.py) performs this Verlinde
sum. This verifies centre multiplicity without using the unknown
last block or equating categories by their modular data.

**Level distinction.** Ostrik, [Appendix A.4](https://arxiv.org/abs/1004.0665),
constructs the IX ring by an algebra in the affine category
\(G_{2,3}\) and gives the centre \(G_{2,3}\boxtimes A_{2,1}\).
That appendix left uniqueness open. The unitary classification in
Evans–Gannon Proposition 6, Table 2 and the discussion on p. 33
identifies the two solutions up to conjugation. Thus the example
has this quantum-group origin up to the conjugate choice. We do
not fix the matching chirality by inference from the ring.

For D40 one can **exclude every Deligne product of full WZW
categories** of simple Lie algebras at positive integer levels,
allowing reversals and pointed modular factors. The invertibles form
\(V_4\) by the unique half-braidings on the group labels, and
their monodromy is \(\chi^2=1\). A nontrivial modular pointed
factor is therefore impossible. Two nonpointed factors are impossible
since the product would have a simple of dimension at least
\(d^2>d+2\), the largest available. By the affine simple-current
lists in [Gannon, math/0002044](https://arxiv.org/abs/math/0002044)
§§2–3, including the exceptional \(E_8\) level 2, only \(D_\ell\)
with even \(\ell\ge4\) has Klein-four simple currents. Its rank is
the coefficient of \(t^k\) in
\((1-t)^{-4}(1-t^2)^{-(\ell-3)}\) by §3.4. At level one it is
pointed, at two the rank \(\ell+7\) is odd, at three \(4\ell+8\)
cannot be 28 for even \(\ell\), and at four or higher the minimum
is 46. This proves the stated separation. Ordinary finite-group
origins via weak-integrality-preserving operations are excluded by
dimension. There is **no** assertion excluding all extensions,
subcategories, condensations or other constructions from quantum
groups. The L4 designation uses the program's Izumi near-group
class with that limitation.

## 2. Physical sites and Hamiltonian

Use the geometry and reference charts of [compiler §§1–2](THEOREM_COMPILER.md).
The triangular lattice of face centres has basis \(e_1,e_2\) at
60 degrees. The corner of face 0 on the triangle \((0,e_1,e_2)\)
is corner 0. Number corners counterclockwise. The \(b_j\) are
edges from corner \(j\) to \(j+1\) in the walk and \(a_j\) are
the incoming exterior legs. Physical arrows run odd to even.
Use the dual of the stored label on even \(b_j\) and odd \(a_j\).
The local fusion rule is \(b_{j-1}a_j\to b_j\). Digit \(m_j\)
lives at the vertex in the chart of its incident face with
corner 0 or 1. Each physical edge or vertex is shared, regardless
of its local names in different face lists.

* **Klein** stores each label in a colour ququart \(x\) and flag
  qubit \(fx\). Group labels have flag 0. The only legal flag-1
  label has colour 0 and means \(r\). A vertex is one ququart.
* **IX** has one edge ququart per label, and one vertex ququart
  with digit 3 spare. Before the guards invert the group names on
  the three even sides. Odd exterior controls address the inverse
  label by their masks. Exterior sites are never targeted.
* Each face has four private work ququarts \(s,t,u,v\) and the
  listed pulse sites \(p_j\). The work wire \(v\) is unrelated
  to \(\sqrt d\). Each translate of the upward triangle has
  **one** owner ququart with states free, 0, 1, 2. Local names
  \(o_\ell\) indicate the three triangles in which this face has
  role \(\ell\) in the displayed order of **owner**.

In either terms file **wires** gives the local data dimensions.
**slots** lists the number of occupied pulse letters starting at
zero. A **separator** has two vacancy letters \(L,R\). Ordinary
vacancy and free owner are written as a dash. For a local word
\(a\) write \([a]=|a\rangle\langle a|\), also summing over a
specified set of digits when appropriate. Sum the following
one-cell records over all translates and multiply by \(J\).

1. Each **charges** record \([b,[[c_j,x_j,A_j],\ldots]]\) is
   \((b+\sum_j c_j[A_j]_{x_j})^2\). Use the constant \(b^2\),
   singles \((2bc_j+c_j^2)[A_j]\) and pairs
   \(2c_jc_k[A_j][A_k]\) for \(j<k\).
2. Each **hops** record \([t,\mathrm{kind},r_t,a,b,\mathrm{data}]\)
   specifies local endpoint words as site-digit lists. Use
   \[
     r_t^2[a]+[b]-r_t\big(|b\rangle\langle a|\otimes V_t+
                       |a\rangle\langle b|\otimes V_t^\dagger\big).   \tag{2}
   \]
   A null list means identity, on a two-clock transfer or a
   clock-owner reservation. Off these endpoints that group is
   zero, including a blocked reservation. Otherwise the endpoint
   is on one clock site and \(V_t=\sum_w M_w\), the literal
   one-site matrices of the data list with spectator identities.
   There are two matrices for **data** and one for **reset**.
   Each endpoint diagonal occurs just once.
3. A **tests** record \([t,[p,l],w,M]\) is the failure
   \([l]_p\otimes M_w\) in the physical basis. The array **pairs**
   is for auditing only. No other penalties or pulses are required.

This specifies all matrix elements on every occupation sector.
The cost of the wrong sectors is at least \(J\). In detail,
the first three pulse sites are separators with two active levels,
forbid \(R_0\), and equate each role projector with the projector
onto \(\{L,1\}\) at its separator. From then on use four ordinary
sites per separator, with a possibly truncated last window.
For consecutive separators \(l,h\) set
\(1+\sum_{l<j<h}n_j-[L]_l-[R]_h=0\) with \(n_j\) the occupied
projector, using final fictitious \([R]_h=1\). These are precisely
the remaining signed charges. A waiting separator forces further
waiting with no occupancy. An occupied separator forces completed
separators before it and waiting ones afterwards. With no occupied
separator the unique completed-to-waiting interval has one pulse.
There is one legal word per location, with matched owners precisely
when the triangle exclusions allow it. The endpoint changes in (2)
preserve every charge even on multiply occupied inputs. For example
a transfer out of a separator increases both the succeeding window
occupancy and its left vacancy indicator. Transfers between consecutive
separators change the two vacancy indicators oppositely.
All nonzero charges are integral and all the remaining groups positive.

| Counts per translate | Klein | IX |
|---|---:|---:|
| Clock sites / positions | 553 / 1,546 | 647 / 1,810 |
| Reservations / transfers | 3 / 552 | 3 / 646 |
| Logical controlled steps / frame corrections | 980 / 10 | 1,057 / 103 |
| Tests | 26 | 23 |
| Clock-clock / clock-owner pairs | 1,652 / 3 | 1,932 / 3 |
| Clock-data pairs including work | 1,498 | 1,614 |

The target platform is programmable trapped-ion or superconducting
multilevel systems with individually addressed two-site matrices.
Bonds may be long within a decorated cell. Their range in primitive
lattice units is bounded. This is a specification for such control,
without a device-level construction or protection mechanism.

## 3. The logical program and where the irrational entries occur

[The Klein list](results/r3/V4_logic.json) and
[the IX list](results/r3/IX_logic.json) are explanations of the
terms. Every logical record starts with its attained position.
A gate then gives **gate**, control, accepted digits, target and
a Hermitian involution on that target, matrix entries output by
input. A test gives **test**, wire and accepted digits or **dim**
for the line specified below. Block markers name intervals.
[build_ng.py](scripts/build_ng.py) constructs the circuits directly
from the invariant tuples, without reading either associator file.

**From terms to gates.** In running one-site frames \(W\) starting
at identity, undo the current frame on each stored matrix.
For a data step the results are \(\eta(1-2P)\) on the control
and \(i\eta H\) on the target, where \(\eta=(1-i)/2\).
The sum is a unitary and factors as
\[
  \eta(1-2P+iH)=(1-P+iP)\,\eta(1+iH)\,(1-P+PH).
\]
This follows separately at \(P=0,1\) since \(H^2=1\).
Right-multiply the respective frames by the first two factors.
Every failure is stored conjugated by the then current frame.
Thus (2) is the positive square of a residual, although expanding
it into pairs need not preserve positivity term by term.

**D37.** After a consecutive run of target involutions with entries
outside \(\mathbb Q(i)\) on one site, add a hop with the **physical**
single matrix \(W^\dagger\) of that target. The new frame is
identity, so the correction has no logical action. Control frame
updates are Gaussian rational. This prevents the irrational target
basis from spreading to later controls and tests. All steps still
have unitary transport. The [independent physical
replay](scripts/check_ng_terms.py) recovers the false branch as
the target frame increment, uses the phase-corrected true branch
to extract the gate, and checks the resets and failures. Exterior
uses remain diagonal throughout.

For a matched comparison, [check_ng_resets.py](scripts/check_ng_resets.py)
keeps the exact logical gate and test order fixed. It recomputes
every matrix twice, first verifying equality to the physical file,
then simply carrying each target frame forward without corrections.
With ten correction hops the [Klein count](results/r3/resets_V4.log)
outside \(\mathbb Q(i)\) falls from **267 to 21**, including
65 to 10 matrices with odd powers of \(v\). For
[IX](results/r3/resets_IX.log) 103 corrections lower the same
counts from **784 to 215** and 413 to 30. These are changes to the
contact alphabet in the stated basis. Only the corrected lists
are used for the Hamiltonians and energy bounds.

**Anchor, guards, charts.** Test the four work wires zero at
position 5. For IX also test the six vertex digits below 3 and
then orient the three sides. Guard corners 0 and 1. Their translates
cover each vertex once. Klein first tests every incident edge
for illegal nonzero colour with flag one, by a clean work digit
raised to 1 on the flag and from 1 to 2 on nonzero colour.
Reject 2 and undo. For either category let \(k\) count \(r\)'s
in the triple and add group colours of the two inputs minus the
output into a second work digit, using colour zero on \(r\).
Reject \(k=1\). Exchange 0 and 1 on the counter for nonzero sum
and reject 1 again. For nonzero vertex digit exchange 0 and 1,
reject 1, then exchange 2 and 1 and reject 1. Undo the whole
computation. Among survivors \(k=0\) requires a zero sum, \(k=0,2\)
require digit zero, and \(k=3\) permits any valid digit. The tests
are definite on computational inputs. The work returns clean even
on the rejected columns in the anchored domain.

The local invariant at a legal triple is the normalized splitting
tensor with its output cup. The only nonscalar rotation is on
\(rrr\), with matrix
\[
     R_{pu}=c_0 A(p)\overline{\chi(u,p)}/\sqrt n .
\]
Indeed the general rotation is \(F^{l a b^*}_0\) with the two cup
digits fixed at zero and \(\lambda_l=1\). Scalar rotations here
are one. At corners 2,3 apply \(R\), at 4,5 apply \(R^2=R^\dagger\)
on the all-\(r\) predicate. This expresses the stored digit in
the current walk chart. Even when every cup scalar is positive
these rotations cannot be discarded.

**Four merges.** At step \(j=0,1,2,3\) use
\[
 a=b_5,\quad b=\begin{cases}a_0&j=0\\b_{j-1}&j>0,\end{cases}
 \quad c=a_{j+1},\quad z=b_{j+1},\quad e=b_j .
\]
Apply the left-to-right change of tree on \(e,m_j,m_{j+1}\),
writing \(f,p,q\) there. The branch \(bc\to f\) becomes part
of the past tree. The running channel is \(af\to z\). The
program first handles displaced labels. It swaps the vertex
digits when \(a,c\) differ in group versus \(r\) type. In IX
translate a group \(e\) by \(-a+c\), dropping any \(r\)
contribution. When the types differ, exchange \(r\) with each
group-valued member of \(b,z\) then repeat the translation on
group outputs. In Klein let \(U\) denote the same difference of
types. Toggle the flag when \(U\) and exactly one of \(b,z\) is
a group element. Add the XOR of \(b,z\) colours if \(U\), and
the XOR of \(a,c\) colours unless \(b=z=r\). Direct substitution
at zero, two, three, four occurrences of \(r\) gives the required
edge for the first four cases of §1 and the identity on the
all-\(r\) block. The remaining phases, shifts and Fourier
rotation are exactly those cases in §1. In particular a first
output digit can be nonzero with a group \(a\) or \(z\) only in
a three-\(r\) case, permitting two unmasked character operations.

**D36. The 12- and 20-channel blocks.** The following factorization
avoids generic elimination and its extra square roots. Use the
Fourier transform \(H_{kt}=\chi(k,t)/\sqrt n\). Group input
\(G_g\) is packed into the first digit with the intermediate
edge reset to 0. \(W_{uw}\) is held at edge \(r\). The edge
is now a two-valued selector.

1. Apply \(H\) to the group digit, obtaining momentum \(s\).
   On \(W\) apply \(\overline{A(w)}\), replace \(u\) by
   \(s=u+w\), and Fourier transform \(w\) to \(k\).
2. At fixed \(s\) only the constant mode \(k=0\) couples to the
   group state. Act on the edge selector by
   \[
       \begin{pmatrix}\sqrt n/d&\sqrt n/v\\
                       \sqrt n/v&-\sqrt n/d\end{pmatrix}.
   \]
   This is one involution because \(d^2=nd+n\).
3. On \(W\) use phase \(\overline{c_0}\) at \(k=0\), and
   \(\lambda_k=\sum_t\overline{B(t)}\chi(k,t)\) otherwise.
   Apply \(H^\dagger\) to obtain \(p\), multiply by
   \(\overline{\chi(s,p)}\), and output the digits \(p,s\).
   Group output is labelled \(-s\). Unpack.

The convolution \(C_{pw}=\overline{B(p-w)}\) is
\(H^\dagger\operatorname{diag}(\lambda_k)H\). The Fourier and
autocorrelation equations imply \(\lambda_0=-\sqrt n\,
\overline{c_0}/d\) and \(|\lambda_k|=1\) otherwise. Thus the
\(W\)-to-\(W\) block has precisely the missing constant singular
value after step 2. The group Fourier column contributes
\(\chi(s,g)/\sqrt n\), and either constant-mode overlap contributes
\(1/\sqrt n\). This gives all four lines of (1) including signs.
The physical two-level reflection acts simultaneously at all \(s\).

**Elementary realizations.** XOR translations and the binary
Fourier transform on Klein colour are involutions. A ternary
translation by nonzero \(g\) uses swaps \((12),(0g)\), in time
order. A pair of conjugate phases uses a swap followed by a
phased swap. An unpaired IX phase on an occupied digit can be
paired with the spare fourth level. For the ternary Fourier gate
extend its odd eigenvalue \(\pm i\) by the opposite eigenvalue
on the spare. Exchanging the normalized odd vector
\((1+i)(|1\rangle-|2\rangle)/2\) with the spare by an involution
\(J_0\) gives two involutions \(J_0,H_{\rm ext}J_0\) for the
selected transform. The chart \(R\) similarly has one eigenvalue
\(\omega^2\) and two ones. Extend by \(\omega\), exchanging the
spare with \(\sqrt3(R-I)|0\rangle/(\omega^2-1)\). For \(R^\dagger\)
use the adjoint extension. The two-involution identities are
checked by exact matrix products in the logical and physical
replays. Conjunctions of up to three predicates raise a clean
counter through levels 1,2,3. Longer ones continue on another
wire. Use the next unused level of a live selector where possible.
Reverse the staging and cancel adjacent identical involutions,
keeping every test and block boundary.

**Digon.** The remaining exterior pair is \(b=b_3,c=a_5\) and
the edge labels are \(e=b_4,h=b_5\). If \(h=b=r\) use (1) again.
Otherwise, on matching exteriors \(b=c^*\), the intermediate label
is unique, with no multiplicity and unit amplitude in the vacuum
column. Undo that label by subtracting group colours at group
\(e\) and toggling the \(r\) indicator for each \(r\) in \(h,b\).
At \(h=b=r\) the two toggles cancel. Reduce \(b=c^*\) to a zero
test on \(b\) using \(c\) as a control. Test the resulting \(b,e\)
and both remaining digits in zero. For IX test \(h\) on the line
\((1,1,1,d)/D\). For Klein apply the colour Fourier transform
at group \(h\), require colour zero and project its flag onto
\((2,d)/D\). The inverse unnormalized success column for fixed
\(c\), on clean work, is
\[
   \sum_{h,e,u,w}d_h\,
       \overline{F^{h c^* c}_{h}[(e,u,w),(0,0,0)]}
                   |c^*,e,h,u,w\rangle .                            \tag{3}
\]
Its squared norm is \(D^2\). The clean-work output condition here
is for the inverse-column check. Work does not need another
Hamiltonian test at the tip. On admissible matching columns the
large block and its cleanup preserve clean work. On mismatched
columns the \(b\) test alone fails.

| Logical steps | Klein | IX |
|---|---:|---:|
| Orient, two guards | \(0+2(40)\) | \(3+2(34)\) |
| Four chart changes | \(4(9)\) | \(4(8)\) |
| Four merges | \(4(194)\) | \(4(216)\) |
| Digon | 88 | 90 |

## 4. The local identity for all exterior words

Fix an oriented exterior word \(a_0,\ldots,a_5\). Let \(Q\)
require all six admissible corners, with their digits. In the
rotated walk basis put
\[
 (P_i)_{B,\mu';b,\mu}
 =D^{-2}\sum_s d_s\sum_{\gamma_0,\ldots,\gamma_5}
 \prod_{j=0}^5
 \overline{F^{s\,b_{j-1}\,a_j}_{B_j}
     [(B_{j-1},\gamma_{j-1},\mu'_j),(b_j,\mu_j,\gamma_j)]}.          \tag{4}
\]
The cut at \(j\) has \(0\le\gamma_j<N_{s b_j}^{B_j}\).
Conjugate back by the chart maps and extend by zero off \(Q\).
Let \(K_i\) be the anchor projector in original coordinates,
\(U_i\) the complete logical program without tests, and \(S_i\)
the product of terminal successes in the final frame. The claim is
\[
                    S_i U_i K_i Q=U_i K_i P_i .                      \tag{5}
\]
This is a one-sided identity on the full padded space.

**Proof by open identities.** For the path
\((x,b,y,c,z,i,j)\) insert a line \(s\) with open end channels
\(s x\to X\) of digit \(l\) and \(s z\to Z\) of digit \(t\).
After insertion the internal edge is \(Y\), with digits \(u,w\).
For fixed merged branch \(g,p\) and final digit \(v'\), the two
sides of the required elementary identity are
\[
\begin{split}
 &\sum_{Y,u,w,k}
 \overline{F^{s x b}_{Y}[(X,l,u),(y,i,k)]
             F^{s y c}_{Z}[(Y,k,w),(z,j,t)]}\,
 F^{X b c}_{Z}[(Y,u,w),(g,p,v')]\\
 &\hspace{6mm}=\sum_q F^{x b c}_{z}[(y,i,j),(g,p,q)]
            \overline{F^{s x g}_{Z}[(X,l,v'),(z,q,t)]}.
\end{split}                                                         \tag{6}
\]
It is the pentagon in unitary coordinates, also tested directly
with both cuts free by [check_ng_local.py](scripts/check_ng_local.py).
All entries with no allowed term are zero. No external labels
are identified during this comparison. Contract with the four
other corners of (4). The left is merge after insertion. The
right is insertion on a shorter annulus after merge, with the
same branch and its **full** multiplicity. Apply this identity
four times. The untouched past labels and digits carry identities.
For every remaining exterior pair, direct contraction of the two
loop tensors gives exactly the outer product of (3) divided by
\(D^2\), with zero on a mismatched pair. The gate check in
[check_ng_face.py](scripts/check_ng_face.py) tests every legal
merge column, inverse digon including the work and every closed
digon entry. The vacuum column only has admissible terms. Thus
the terminal projector maps the recoupled admissible subspace
into itself and gives (5), including the vector outside any
individual input branch. The same argument works when the
physical program is expressed in the original frames.

This gives operator equality without a diagonal-only inference
or a sampling step. A separate direct trace test multiplies six
closed transfer matrices for **every** word and compares to
independent fusion recursion for the vacuum rank. Edge labels
outside the alphabet fail the corresponding vertex constraint.
In the table, matrix positions count the scope of the proof by
(6), **not** a run of that many individual arithmetic comparisons.

| Certificate | Klein | IX |
|---|---:|---:|
| Legal / illegal inputs per tested vertex after anchor | 32 / 2,016 | 21 / 171 |
| Merge columns / matrix entries per move | 244 / 816 | 129 / 333 |
| Open inputs to (6) | 6,176 | 2,151 |
| Direct digon entries | 816 | 333 |
| External words / zero vacuum rank | 15,625 / 9,216 | 4,096 / 1,944 |
| Sum of legal dimensions / ranks | 474,496 / 17,552 | 98,226 / 5,679 |
| Matrix positions covered by (6) | 415,248,384 | 27,506,628 |
| All-\(r\) dimension / rank | 12,672 / 464 | 2,970 / 171 |
| Open adjacent inputs / nonzero outputs | 166,400 / 236,224 | 37,044 / 45,765 |
| Failures when rotations omitted | 88,520 | 20,574 |

For the adjacent-face check the opposite chart of the two-vertex
strip has labels \((c,z^*,y^*,x,b^*)\). Rotate the second old
invariant once and the first twice, interchanging their order.
This turn squares to identity. Keep both end channels of both
insertions open and compare both orders, summing over every
intermediate digit. [Klein log](results/r3/overlap0_V4.log),
[IX log](results/r3/overlap0_IX.log). Replacing both rotations
by identity while retaining the duals gives the last row above.
The diagrams also prove commutation by disjoint small loops,
as in compiler §§1–2. The zero extension commutes on all
padded sectors since each modified boundary edge has both
endpoints among the six guarded vertices and the loop preserves
their admissibility. An exterior use never changes the edge.

## 5. Exact ground space and gap

These are applications of [compiler §§4–6,8](THEOREM_COMPILER.md)
with the signed windows, the D28 first-failure comparison and the
shorter data registers above. A clock claims its three triangles
at positions \(1,3,5\). Labels before the anchor are scalar,
and \(r_t=1/5\) through \(t=3\), then 1. With matched charges
a clock at fixed neighbours can occupy precisely a prefix of the
local path. Any legal configuration can retreat to the roots.
The normalized scalar zero vector is
\[
 \Omega(\sigma)=Z^{-1/2}\prod_i5^{-\min(t_i,3)}
\]
on these configurations, with the unique compatible owners.
Write \(\mathcal U\) for the controlled product, at each face
position, of the actual physical \(V_t\)'s along its path.
Active neighbours exclude one another. Two concurrent users of
a shared edge can only both use it as a diagonal exterior control.
This holds during correction hops too. Thus \(\mathcal U\) gives
a finite-depth local unitary as in compiler §5, and transports
every unblocked kinetic group to its scalar form.

Here is the data comparison explicitly. Split each vertex guard
into its ordered first failures. For the whole face take
\(1-K_i\), then each guard failure restricted to \(K_i\) and
all earlier guard successes, then \(K_i(Q-P_i)\). The split
terms of a single guard sum on earlier successes to its full
vertex violation, since all its tests are computational predicates
after pullback. The last term is orthogonal to all the others
and is dominated by the sum of pulled-back tip failures by (5).
Each earlier failure is dominated by its own physical test in
the transported frame. The anchor failures and the full vertex
and flux projectors commute globally. The **sum** of the
comparison projections at one face is
\[
           1-K_i Q_{v_0}Q_{v_1}+K_i(Q-P_i).
\]
It has norm at most one. The individual intermediate tests need
not commute with neighbouring fluxes. Over all translates the
sum has integer spectrum and its zeros require all clean work,
all vertices, then every vacuum flux. Every actual failure
annihilates these data. This proves compiler (11) with both
comparison constants one and resolves all spare and padding
sectors. In particular the full kernel is
\[
 \mathcal U\left(|\Omega\rangle\otimes
       \mathrm{enc}\,\mathcal G_{\rm LW}(\mathcal C)
                         \otimes|0_{\rm work}\rangle\right).          \tag{7}
\]

For the quantitative estimate take the masses \(z_t=25^{-\min(t,3)}\)
at positions \(0\) through \(M-1\). Write \(\rho_c=\sum_{t>0}z_t\)
and \(T_\ell=\sum_{t\ge2\ell+1}z_t\), \(\ell=0,1,2\).
Use compiler (12) with chain resistances
\(R_j=\sum_{0<t\le j}1/z_t\). In particular
\(c=\sum_tz_tR_t\) and
\(d_j=\sum_t z_t(|R_t-R_j|+1/z_j)\).
The following numbers determine the entire computation.

| Quantity | Klein | IX |
|---|---:|---:|
| \(M\) | 1,546 | 1,810 |
| \(15625(T_0,T_1,T_2)\) | (2193,1543,1541) | (2457,1807,1805) |
| \(\beta=2\sum T_\ell/(1+\rho_c)\) | 5277/8909 | 6069/9041 |
| \(625c\) | 744538893 | 1021003257 |
| \(D_0=\max_{\rm tests}d_j\) | 26320471 | 31059403 |
| \(\lceil\sqrt{XY}\rceil\) | 19609611 | 28798291 |
| \(\lceil\Lambda\rceil\) | 98472251 | 137904641 |

Both \(\beta<1\) and \(2\rho_c/(1+\rho_c)<1\). Thus the global
and six-neighbour conditional heat baths in compiler §6 contract.
Clearing the three pairs of neighbours costs the stated
\(h=\prod_\ell(1+\sum_{k\ne\ell}T_k)\). With
\(G_c=c/(1-\beta), B_c=c(1+\rho_c)/(1-\rho_c)\),
\(X=hD_0,\ Y=6(h-1)B_c\), the comparison gives
\(\Delta\ge J/\lceil G_c+X+Y+2\lceil\sqrt{XY}\rceil\rceil\).
This is below the wrong-sector cost. The upper bounds at the
top use [ECONOMY (15)](ECONOMY.md). The principal economy
results there include the necessary distance dependence even
with arbitrary clock biases, and site bounds with extra
architectural assumptions. Increasing the chronological length
after the final readout is a different operation.

For phase identification use compiler §8. Undo the finite-depth
dressing by a local unitary path. Add the unconditional data
energy of the clean net by common-kernel comparison with the
scalar kinetic Hamiltonian plus those data constraints. The
wrong-sector charges are kept throughout. Scaling scalar ratios
to zero decreases the normalized tail probabilities and the
root comparison constant, leaving the root product. Pin the
auxiliaries and decode the valid degrees of freedom by local
unitaries or a common-kernel comparison on padded registers.
The reference order is \(Z(\mathcal C)\) by the spherical
string-net/Turaev–Viro equivalence and circle category of
[Kirillov](https://arxiv.org/abs/1106.6033), Thms. 5.1, 6.4
and 7.3. This identifies the bulk through a uniformly gapped
local path, which need not itself use only pairs.

## 6. Reproduction and scope

From D run **zsh scripts/replay_ng.zsh** for the independent
file audit. **zsh scripts/replay_ng.zsh rebuild** first regenerates
each input, calls the frozen NF verifier with its one-thread
low-compilation Julia launcher and sampled combined RSS guard,
and regenerates the two physical files per input. Both modes
verify [checksums](results/r3/published.sha256). The independent
checkers import no circuit, input generator or gap builder.
They share arithmetic on the specified fields and the read-only
input checker. The optional matched comparison uses
**scripts/check_ng_resets.py** with argument **V4** or **IX**.
To run just one check use, for example,

~~~sh
. ../theory.env && /usr/bin/time -l "$AUTOTQFT_PYTHON" -B scripts/check_ng_terms.py V4
~~~

The desktop denies the time utility's final clockrate sysctl,
which can return status 1 after success. The driver separately
requires a zero Python exit, script RSS and wall time. Scripts
run one at a time with bytecode writes disabled. The largest
job was the package verification at about 721 MB combined sampled
RSS in the first runs. No many-body diagonalization or numerical
phase evidence is used.

| Independent evidence | Klein | IX |
|---|---|---|
| Frozen verify | [NF](results/r3/package_v4.log) | [NF](results/r3/package_ix.log) |
| [Unitarity, cups, embedding, pentagons](scripts/check_ng_input.py) | [log](results/r3/input0_V4.log) | [log](results/r3/input0_IX.log) |
| [Charges, frames, counts, rerooted gap](scripts/check_ng_terms.py) | [log](results/r3/terms0_V4.log) | [log](results/r3/terms0_IX.log) |
| [Guard, chart, F and digon columns](scripts/check_ng_face.py) | [log](results/r3/replay/check_ng_face_V4.log) | [log](results/r3/replay/check_ng_face_IX.log) |
| [Open identities, traces and two-entry obstruction](scripts/check_ng_local.py) | [log](results/r3/local0_V4.log) | [log](results/r3/local0_IX.log) |
| Same checker with **overlap** argument | [log](results/r3/overlap0_V4.log) | [log](results/r3/overlap0_IX.log) |
| [Cut ranks](scripts/check_ng_rank.py) | [log](results/r3/rank1_V4.log) | [log](results/r3/rank1_IX.log) |
| [Centre multiplicity, puncture dimensions, direct gap](scripts/check_ng_economy.py) | [log](results/r3/econ0_V4.log) | [log](results/r3/econ0_IX.log) |
| [Matrix census](scripts/contacts_ng.py) | [log](results/r3/contacts_V4.log) | [log](results/r3/contacts_IX.log) |

The [replay folder](results/r3/replay) binds the final regenerations.
The [final audit](scripts/audit_r3.py) checks all eight JSON
digests, 24 replay jobs, counts and local references.
Its [log](results/r3/audit_final.log) includes peak sampled RSS.
The initial and mid directories preserve development versions.
Only the two named **terms** files in results/r3 itself are the
models claimed here. The matrix census counts occurrences, including
one per failure and both components of each additive hop. The
Klein list contains 421 distinct matrices, 15 outside the Gaussian
rationals, with ten occurrences using odd powers of \(v\). IX
has 454 distinct matrices, 48 outside the Gaussian rationals and
30 occurrences with odd powers. The initial comparisons changed
both the program and the frame policy. These are basis-dependent
counts, not independent dial counts.

**Status.** The rigorous mechanism is the prior string-net plus
the exact local clock transport. The contributions proposed for
review are the explicit category-specific pair parents, Fourier
synthesis and economy bounds. [NOVELTY.md](NOVELTY.md) gives
the limits of the search. Neither a new fusion category nor a
general priority claim for history-state compilation is intended.
The smallest outstanding physical step for D40 is a local
interaction or symmetry enforcing the reflection of §3 together
with the matching dimension line. Their shared algebraic input
does not establish such protection. Even with it, the large cell,
many addresses and small energy scale would remain. No specified
noise tolerance, native material, full-spectrum solvability or
torus-size-independent speed of state preparation is claimed.
