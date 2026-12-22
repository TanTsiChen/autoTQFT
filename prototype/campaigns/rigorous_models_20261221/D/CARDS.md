# D · Haagerup, first round

Every proposal below targets the same $Z(\mathcal H_3)$ vacuum on a periodic
honeycomb. A clock step can use one controlled one-site reflection via
A23 (2). Each negative verdict concerns just the indicated ansatz.
Digits 0,1,2 denote invertibles, 3,4,5 noninvertibles, in B's order.

**D01 · A grading bit — DEAD.** Try a toric-code parity check on
noninvertible edges followed by an F clock. On one vertex $3\,3\to3$
is allowed, so the check removes part of the input category. Even the
colour is not a grading: $3\,3\to4$ is allowed too.

**D02 · Fixed flag through recoupling — DEAD.** Try to keep the
intermediate flag classical and mix only the three colours. Already
$F^{333}_3[0,3]=1/\sqrt d$; this is an off-flag amplitude.

**D03 · A single qutrit channel register — DEAD.** At $3333$ both
parenthesizations have four orthogonal channels. The isometry needs
rank four even before accounting for dirty values. See results/probe.log.

**D04 · Ignore the outside colours — DEAD.** Use the $3333$ channel mixer
at every all-noninvertible quadruple. At $3334$ only three channels
survive, and e.g. the $33$ entry changes from $x$ to $y_1$
(notation of MODEL.md). Padding with a fixed point does not repair this.

**D05 · Bitwise identity on scalar blocks — DEAD.** For $0033$ the
unique move is $0\to3$, so the unit scalar is not an identity on the
physical label. The probe also gives $3331:4\to5$, a colour reversal.

**D06 · Commutative spectator shifts — DEAD.** Treat all labels as if
$g$ were central when stripping exterior colours. At $3\,1\to5$ the
correct colour is $-1$, not $+1$. An orientation-sensitive signed shift
is necessary for this encoding.

**D07 · Normalized channel clock — ALIVE as a component.** Strip colours
on the three consecutive legs by changing frames at the four endpoints.
The one-move test is the 16 flag patterns and three holonomies of
results/probe.log: at most two dense involutions are required, a
four-channel reflection and a translated three-channel reflection.
See MODEL.md for the normalization and the exact full-table test.

**D08 · Use the same three-channel matrix at both nonzero holonomies
without translating — DEAD.** The $33$ entries at $3334$ and $3335$
are respectively $y_1$ and $y_2$, with difference
$-\sqrt{6(1+\sqrt{13})}/6$. Translation before the reflection fixes it.

**D09 · Uniform tadpole — DEAD.** Even with all exterior legs the unit,
the image of an empty disk under the regular loop sum has relative
amplitude $d:1$ on a constant 3 ring vs a constant 0 ring (all six
associators are 1). Equal six-state amplitudes fail.

**D10 · Flag-only weighted tadpole — DEAD.** Keep the ratio $d:1$ but
ignore the surviving colour. Already at unit tail the projector would
have rank three, whereas summing the inserted strings gives
$d_h d_H/(3+3d^2)$, rank one; see results/identity0.log.

**D11 · Tail test without a guard — DEAD.** Even on a digon, fixing the
new tail to 0 and the loop to its precise vacuum state accepts a vector
for *every* pair $b,c$ after arbitrary unitary extension. If $b=0,c=1$,
there is no allowed $bc\to0$. The true projector is zero by the
one-sided loop test. This disproves unguarded local equality, not a
possible global inference.

**D12 · Compressed digon clock — ALIVE.** Fix $b=c^*$, shift the last
edge $x$ to its residual colour and read a four-channel column controlled
by the two surviving flags. On one digon the amplitudes are
$\sqrt{d_h d_x/d_c}$ for $x\subset h b$. Their squared norm at fixed $h$
is $d_h^2$; the normalized column is deterministic or column 0 of
$F^{333}_3$. Thus one uniform colour and one $(1,d)$ flag test finish
the readout. See MODEL.md and the independent digon check.

**D13 · Same direction on both sides of a shared edge — DEAD.** With
incoming $x=0$, spectators $b=1,c=0$, middle $y=1$ and outgoing $z=1$,
the opposite first triple must be $c\,z^*\to y^*$, i.e. $0\,2\to2$.
Keeping $y$ instead gives $0\,2\to1$. Orientation is necessary even
on the pointed sector.

**D14 · Oriented exclusion clock — ALIVE, flagship.** Combine D07,
D12 and a check of the first corner, on one straight clock with three
triangle reservations. The digon inverse enforces the other sublattice.
The first possible conflict is two adjacent faces; the opposite
open strip is $(c,z^*,y^*,x,b^*)$. Composing both insertions in either
order passes 1,605,015 output comparisons in results/identity0.log.
The full-space extension and gap are in FLAGSHIP_D.md. The targeted
comparison for D07, D12, D14 is in NOVELTY.md; these are components
of one model, not three independent priority claims.

**D15 · Skip a ternary shift by hiding zero — DEAD.** The shorter clock
tries to swap a forced zero into level 3 before adding a colour and swap
it back afterwards. On invalid inputs a *nonzero* digit can become zero
in between and spill into 3. See results/check0.log; results/build.log
is the rejected count. D14 uses a reflection echo instead
(results/build-final.log, results/check1.log).

**D16 · Sparse pulse counter — ALIVE as part of D14.** Give a few
vacancies a direction. Between consecutive separators impose
$N=L_l+R_r-1$. Two inward vacancies (completed left,
unreached right) force exactly one pulse there, either single vacancy
forces none, and no vacancy is impossible. The last window forces the
path to stop. See FLAGSHIP_D.md and the clock checker. This reduces
clock contacts and uses no weak chemical potential.

**D17 · A real pair-projector parent — ALIVE, second realization.**
Use A32/A64/A70's two-row fork instead of quadrature. On a colour pair
the controlled 3-cycle and its inverse for source 1 and 2 respectively
replace three controlled reflections and a coordinate change, including
both spare digits. All 40 replacements pass. [Projector program and
tree test](results/projectors.log) and [FLAGSHIP_D §8](FLAGSHIP_D.md)
give the 746-site cost and full gap at one projector strength. See
[prior art](NOVELTY.md); the fork and flag construction itself is A's.

## Round 2 · Exact local reductions

These cards share the honeycomb geometry of D14. The tests below
are exact. [The second search](NOVELTY.md) covers the surviving
components and distinguishes them from the priority claim for the
combination. D22 and D28 are the main results.

**D18 · First failed guard — ALIVE.** Try allowing arbitrary
unitary completions on illegal channels when reading a net disk.
On a digon, after fixing the past tree the zero tail either admits
the entire loop register or is absent. Hence the terminal success
maps the legal image into itself. Testing the first failed vertex
on the input side gives orthogonal subprojections of the actual
failures, with sum bounded by one per face. This solves D11's
problem without requiring any specific behavior off the code.
See [compiler §§1,5](THEOREM_COMPILER.md).

**D19 · Bare reflections suffice — DEAD.** Attempt to implement
any \(F\) block on exactly its channel space by Hermitian unitaries.
Already the one-dimensional block \(i\) cannot be a product of
signs. In any dimension such a product has determinant \(\pm1\).
This objection concerns an unpadded exact matrix, including its
relative phase against other controlled sectors.

**D20 · Dilated two-level gates — ALIVE as a component.** Add a
high half to one bit and multiply a half exchange by an off-diagonal
involution containing \(U,U^\dagger\). The low action is any \(U(2)\).
The scalar \(i\) now works even with a displaced target word.
[Exact replay](results/r2/check_compiler.log) includes a six-channel
complex block and changed label lists. See compiler §3.

**D21 · Ignore chart phases — DEAD.** Use identity chart changes
for all multiplicity-free categories. For the \(\mathbb Z_2\)
carry cocycle, \(F^{111}_1[0,0]=-1\). Moving the first leg of
the invariant triple \((1,1,0)\) has coefficient \(-1\) in the
specified cup convention. Even scalar rotations can matter.
[check_compiler.py](scripts/check_compiler.py) tests all cyclic
charts for five pointed examples.

**D22 · General unitary net clock — ALIVE, theorem.** Use the
three reservations, early guards, chart rotations, five changes of
tree and a dimension-line readout. The non-neighbour overlap test
is one edge, whose only simultaneous users are diagonal controls.
A23 (9) applies with \(a_0=W=1\) and attenuated prefix. This gives
an explicit pair Hamiltonian on arbitrary-rank nets including
multiplicities. See [THEOREM_COMPILER.md](THEOREM_COMPILER.md)
and its [independent checks](results/r2/check_compiler.log).

**D23 · Fixed prefix for every rank — DEAD as a gap certificate.**
Give all longer programs D14's four factors \(1/3\). At \(M=2000\),
already \(2\sum_\ell T_\ell\ge 6(2000-5)/6561\) while
\(1+\rho=1+(729+81+9+1996)/6561\). The comparison denominator
is negative. This says nothing against the true gap. Compiler §6
chooses the attenuation length as a function of \(M\).

**D24 · Universal termwise projectors — ALIVE.** Try the D17 wall
and A32 fork for complex controlled gates. On one fork the two
rows have squared operator row norm two and their residuals dominate
one third of the unnormalized tree form, by contractivity of
\((1-U)/2\). [Compiler §7](THEOREM_COMPILER.md) gives the full
sector proof. The triple census is in [the checker](scripts/check_compiler.py).

**D25 · One ququart per ternary adder — ALIVE.** Replace each
three-reflection addition of D14 by a Fourier-basis fork with a
control phase carried forward. On all nine sectors the two residual
rows have squared determinant modulus one on the unknown amplitudes.
[MODEL §7](MODEL.md) and [the certificate](results/r2/check_shrink.log)
give 150 sites with 774 pairs or 168 sites with 649 pairs.

**D26 · Use an ordinary rank-two fork for addition — DEAD.**
On a single ternary Fourier pair the two rows
\(x=A_i a,\ b=C_j a+D_jx\) give a rank-at-most-two table in the
scalar eigenvalue sectors. The target \(3\times3\) Fourier table
has orthogonal rows. D25 changes the row architecture.

**D27 · Scalar vertex storage for half E6 — DEAD.** Storing only
the intermediate simple in \(xxx\to x\) gives three words.
This fusion tree has six orthogonal channels, including four
with both input vertex slots nontrivial. See [the exact lists](results/r2/probe.log).
The loss occurs before the clock is introduced.

**D28 · The half E6 centre — ALIVE, flagship.** Use a qutrit per
edge, a ququart per vertex, three work sites and complex controlled
involutions. The smallest dense case \(2222\) factors into a
two-channel reflection between \(G_p,W_{p0}\), with separate
four-channel transforms. [The physical replay](results/r2/check_e_terms5.log)
and [all exterior entries](results/r2/check_e_all.log) certify
the final program. [FLAGSHIP_D2.md](FLAGSHIP_D2.md) proves the
299-site result and category identification.

**D29 · Single radical for the six-channel block — DEAD.** Read
the two different entries as both having magnitude \(1/\sqrt{2d}\).
Row three would have squared norm \(2/d+1/2\ne1\). See
[the rejected transcription](results/r2/hong0.log).
Using \(1/(\sqrt2\,d)\) in the lower-right block gives the
[verified presentation](results/r2/package_e0.log).

**D30 · Bounded-overlap projector reduction — ALIVE.** For each
local failure projector use a reversible bit test with its own
clock. At one overlap a three-level owner forbids simultaneous
operations, even for noncommuting projectors. The known gap
of the common-kernel problem supplies \(a_0\), and clearing
at most \(d\) neighbours gives \(h=(1+\rho)^d\).
[Compiler §10](THEOREM_COMPILER.md) states the hypotheses and proof.

**D31 · Reuse control levels in D28 — ALIVE as a component.**
Split the vertex test into three sequential rejections of digit 1
of the \(x\)-count. The exact test covers all 54 words per vertex,
12 legal. This frees a work ququart. Reuse the active selector's
spare level for phases and cancel adjacent identical involutions.
The corrected initial circuit had 793 gates, the final one 517.
See [the final local check](results/r2/check_e_face5.log) and
[FLAGSHIP_D2 §3](FLAGSHIP_D2.md).

**D32 · Keep the signed output cup — ALIVE.** Test whether the
chart phase for an outgoing negative leg is needed in addition
to the cyclic rotation. On a rephased pointed \(\mathbb Z_5\)
input the rotation alone fails 9,600 of 18,750 adjacent strip
comparisons. Replacing the named cup by the signed dual cup,
hence multiplying coordinates by \(\bar\lambda_L\), gives zero
failures, also on all 750 gauge-law comparisons. See
[compiler §§1,9](THEOREM_COMPILER.md) and [the adverse check](results/r2/orientation.log).
The published pivotal calculus is prior art. This convention
fixes the compiler on the full stated class.

# D · Near-groups, round 3

The target is a static grouped frustration-free parent of the centre. Each
negative verdict concerns the stated shortcut. All new inputs are in
[results/r3](results/r3).

**D33 · Threefold vertex — KNOWN input.** Try the negative-real branch
of the Cuntz solution for the Izumi–Xu net. At the four-simple ring the
full 263-entry nonunit input [passes](results/r3/package_ix.log).
[Independent check](results/r3/input0_IX.log). See Evans–Gannon,
[1208.1500](https://arxiv.org/abs/1208.1500) §3.5 and the frozen
CyclicNearGroupCuntzCategory.jl.

**D34 · Exoticity by multiplicity alone — DEAD.** Try to certify strict
L4 for the D33 double by its threefold vertex. Ostrik, Appendix A.4 in
[1004.0665](https://arxiv.org/abs/1004.0665), realizes it by the
affine pair G2 at 3 and A2 at 1, up to the chirality choice.
Multiplicity survives as a useful microscopic target.

**D35 · Fourfold vertex — KNOWN input.** Try the Klein-four Cuntz
solution of Evans–Gannon Table 2. Its complete 698-entry nonunit
presentation [passes](results/r3/package_v4.log), including the
20-channel block. [Independent check](results/r3/input0_V4.log).

**D36 · Fourier reduction — ALIVE as a component.** Try one reflection
per largest near-group associator, surrounded by changes of basis and
phases. At 12 and 20 channels the circulant on multiplicity labels has
one deficient Fourier mode. It pairs with the group summand at each
momentum. [FLAGSHIP_D3 §3](FLAGSHIP_D3.md) gives the formula and the
full physical recoupling test.

**D37 · Erase the target frame — ALIVE as a component.** Insert a
one-wire inverse frame after a run of irrational target involutions.
Each reset is unitary and implements logical identity. In D40 this
leaves 21 matrix occurrences outside the Gaussian rationals. With
the very same logical order and no corrections the count is 267.
See the [matched calculation](results/r3/resets_V4.log),
[contact census](results/r3/contacts_V4.log) and [physical
test](results/r3/terms0_V4.log).

**D38 · Suppress pivotal rotations — DEAD.** Keep the same loop
tensor in all physical bases. On the two-vertex overlap, omitting
the rotations gives 20,574 disagreements for [IX](results/r3/overlap0_IX.log)
and 88,520 for [V4](results/r3/overlap0_V4.log). All cups have
positive scalar here.

**D39 · Izumi–Xu pulse parent — ALIVE.** A ququart suffices for the
four edge names. Use another for each threefold vertex, four auxiliary
ququarts and a weighted pulse per face. The entire guarded disk agrees
with loop insertion for all 4,096 exterior words. [Terms](results/r3/IX_terms.json),
[open identities](results/r3/local0_IX.log) and [proof](FLAGSHIP_D3.md).

**D40 · Klein-four pulse parent — ALIVE.** Use a flag qubit with a
colour ququart per edge, and a full ququart per vertex. Include the
unused-colour test. The same proof covers 15,625 words with all four
multiplicity indices. [Terms](results/r3/V4_terms.json), [open
identities](results/r3/local0_V4.log) and [proof](FLAGSHIP_D3.md).
This is the main round-three model.

**D41 · Use the D34 WZW shortcut for D40 — DEAD in this class.**
Try an ordinary product of full positive-integral-level affine
categories with either braiding. The invertible sector is symmetric
and the dimension range prevents two nonpointed factors. No simple
affine category with Klein-four invertibles has rank 28.
[Argument](FLAGSHIP_D3.md), [finite counts](results/r3/econ0_V4.log).
No exclusion of general condensations or subquotients follows.

**D42 · Wholly cyclotomic programming — DEAD for the fixed readout.**
Try to synthesize the exact disk in these coordinates with only
cyclotomic contacts. Two matrix entries at exterior rr0000 have
quotient the positive square root of the noninvertible dimension.
Its real embedding has nonreal conjugates. [ECONOMY §1](ECONOMY.md).
This is sensitive to the encoding and the requested exact equality.

**D43 · Count communication across channels — ALIVE as a lower bound.**
For sequential recouplings with the stated control restrictions,
realign the all-rho block across one vertex. Ranks 9 and 16 plus
the outside-label witnesses require at least 48 and 53 sites with
the four-site windows. [IX](results/r3/rank1_IX.log), [V4](results/r3/rank1_V4.log),
[ECONOMY §2](ECONOMY.md).

**D44 · Exclusion versus bias — ALIVE as an upper bound.** Put one
unfilled face on the torus. A linear profile to the first flux test
pays only in the fully reserved region. Triangle packing gives
a gap at most J/(2L²) for arbitrary positive path weights.
[ECONOMY §3](ECONOMY.md) gives hypotheses including the meaning of L.

**D45 · Many punctures — ALIVE as a level count.** Assign a product
of clock profiles to an exact set of failed fluxes. At two fixed
locations the logical ranks are 297 and 756. The variational subspaces
are orthogonal and the energy form has vanishing cross terms.
[ECONOMY §4](ECONOMY.md), [IX](results/r3/econ0_IX.log) and
[V4](results/r3/econ0_V4.log).

**D46 · Count steps after the last test — DEAD.** Add an arbitrarily
long attenuated identity tail to a fixed parent. The geometric
convolution estimate in [ECONOMY §5](ECONOMY.md) leaves a positive
uniform gap. Counting such padding as distance to a necessary test
would invalidate D44.

The [round-three search](NOVELTY.md) covers each surviving proposal.

## Round 4 · Ends, interfaces and general pair parents

The two models share the clock comparison in [FLAGSHIP_D4 §6](FLAGSHIP_D4.md).
The [search](NOVELTY.md) distinguishes the known logical constructions
from the proposed microscopic additions. ALIVE means the stated test
passed. It carries no presumption of priority.

**D47 · Use the small Haagerup algebra to change H3 to H2 — DEAD.**
Start with \(1+\rho\) in B's complex H2. Its bimodule category
has four simples and is H1. The six-object H3 dual is obtained with
\(1+g+g^2\). See [B's identification](../B/FLAGSHIP_H3.md) and
[Grossman–Snyder](https://arxiv.org/abs/1102.2631), Lemmas 3.13,
3.14 and 3.18, Definition 3.19. This changes the algebra in D51.

**D48 · Transparent Morita transmission — KNOWN.** Glue the proposed
wall to its opposite. For the module of a connected separable algebra
the balanced product is the regular bimodule. Thus this wall is
invertible by [Kitaev–Kong §5](https://arxiv.org/abs/1104.5047).
A non-invertible example needs a different construction, tested at D53.

**D49 · Use two doubled Fibonacci rims — DEAD as a distinction.**
Try the unit and \(1+\tau\). The latter is the internal end of
\(\tau\) in the regular module since \(\tau^*\tau=1+\tau\).
It gives an equivalent boundary. See [Hu et al.](https://arxiv.org/abs/1706.03329)
near (98). Switch to the Haagerup pair.

**D50 · Match the second corner without changing colour — DEAD.**
Fourier resolve the pointed stabilizer and give the resulting
simple its B colour directly. Already entry 333435 has the wrong
sign on the imaginary radical. There are 162 such discrepancies
in [the full comparison](results/r4/replay/d4_make.log).

**D51 · Build the two-colour input from free orbits — ALIVE.**
Split one balanced tensor product at a time in H3 and negate the
second corner's colours when comparing with B. Both 1,431-entry
diagonals agree. The mixed triangles have multiplicity up to three.
[Independent verification](results/r4/replay/check_d4.log) includes
all 2,508 unitary blocks, cups and 1,461,888 pentagon coordinates.
[Table](results/r4/link.json) and [derivation §3](FLAGSHIP_D4.md).

**D52 · Omit the cyclic chart phases — DEAD.** Use the same
multiplicity digit when walking the adjacent face in reverse.
The [open two-vertex check](results/r4/replay/adjacent.log)
fails already on the input tuple \((0,6,6,8,1,0,0)\) in the
[checker's order](scripts/check_d4.py). All 6,171,984 two-line
cuts agree with the rotations restored.

**D53 · Share one dynamical group row — ALIVE.** Join two H3
half faces on the same pair of group stubs. Subtract their common
reference colour and test it on the uniform line. Each allowed
orbit on a hexagon has length three. The [46,656 exterior words](results/r4/words.json)
give rank sum 11,907. The [24-site realization](results/r4/row3.json)
uses 98 pairs. Its entire cylinder has gap at least \(J/14\,497\,091\).
The labelled wall has rank five and \(W^2=2W\) at the level of
multiplicities. See [§§5–7](FLAGSHIP_D4.md).

**D54 · Terminate on one arm — ALIVE.** Use the unit or full group
on a half face. The 216 words for each have rank sums 63 and 189.
The [four physical versions](results/r4/replay/check_d4_row.log)
use 9–18 sites per repeat with the same bulk gap certificate as
D53. A cylinder without walls has six vacua for two equal ends
and two for unlike ends, proving a physical distinction.

**D55 · Compile both actions on a bimodule — ALIVE.** Use the
Kitaev–Kong projectors with D30. In the H3–H2 case resolve every
mixed vertex digit. Each facing orientation has 5,184 exterior
words with rank sum 43,173. [Compact contact prescription](results/r4/program.json),
[separate decoder](results/r4/replay/check_d4_plan.log) and
[proof §§1–6](FLAGSHIP_D4.md) give a uniform gap at least
\(J/5\,193\,753\,052\,299\). The 148,125-site bound is costly.

**D56 · Resolve the pointed channels by holonomy — KNOWN.**
Fix all stubs but one and decompose its stabilizer. The resulting
branching \(R\) agrees with [Bottini–Schäfer-Nameki (S56)](https://arxiv.org/abs/2410.19040)
after folding. Independently, on each colour pair the two actions
on a cut cylinder give all 81 ranks of \(R^t T_{ij}R\) directly
from the tensors. [Check](results/r4/replay/check_d4_annulus.log).

**D57 · Infer a labelled wall from annulus totals — DEAD.** The
two vacuum columns vanish on every \(\mu\). Swapping just two
\(\mu\) labels in a candidate transmission leaves all their
cap-to-cap counts unchanged, even though their twists differ.
This is a failure of that inference. The extra twist and tube
input used in [§7](FLAGSHIP_D4.md) resolves the ambiguity.

**D58 · Match native central labels across the Morita wall — KNOWN.**
Test the twist-preserving equivalence on unit tails. The mixed
tube has dimension two, while the identity in the two native
tables would give six. This forces the exchange of \(\pi_2\)
and \(\sigma_1\). [All 144 tail counts](results/r4/replay/check_d4_annulus.log)
agree. This is a consequence of known centre and Morita theory,
with conventions fixed in [channels.json](results/r4/channels.json).

**D59 · Allow every two-site parent of a fixed clock code — ALIVE.**
Compare two occupied-site words separated by one separator. They
differ in at least three factors, so their transition block vanishes
in every pair Hamiltonian. The resulting variational bound gives
\(J_*/\Delta\ge707,11570,8578,8230062572\) for D14, D39, D40
and padded D55 respectively, including Hamiltonians with no charge
conservation. [ECONOMY §6](ECONOMY.md), [fractions](results/r4/economy.json).

**D60 · Replace the flat clock by a puncture — ALIVE.** Open the
last readout of one face, retaining an orthogonal zero vector
sector by sector. A linear profile across windows then costs at
most \(J_*/\ell^2\) for the stated packing bound and any biases.
For D39 and D40 the inverse gap in those units is at least 16,129
and 11,881 within this class. [Proof §7](ECONOMY.md),
[check](results/r4/replay/check_d4_economy.log).

**D61 · Invert one bank of D53 — ALIVE.** Keep one group variable
and let the upper arm read its inverse. Four row control matrices
and the neighbouring upper exterior controls change. All 46,656
exteriors pass [the full orbit test](results/r4/twist_words.json).
For the marked word \(g,1,1,g,1,1\) the projected rank changes
from zero to one. The [same 24 sites and 98 pairs](results/r4/row3_inverse.json)
suffice, with the same gap. See [FLAGSHIP_D4 §7.5](FLAGSHIP_D4.md).

**D62 · Distinguish the walls intrinsically — ALIVE.** On a cut
interval identify simples \(m\) such that both \(\rho m\) and
\(m\rho\) are simple. This picks three orbits in each bimodule.
The action \(g m g\) fixes none in D53 and all three in D61.
The walls are inequivalent with the given actions, although
simultaneous charge and flux reversal fixes \(R\) and hence \(W\).
[Action tables](results/r4/walls.json) and [proof §7.5](FLAGSHIP_D4.md).

**D63 · Resolve the product of the two rows — ALIVE.** Test the
middle cut flag for a single H3 strip between two seams. The two
orbits of the pointed bimodule give the identity and inversion on
the nine pointed channels. Balancing gives \(M_+\oplus M_-\)
for **each** ordered product of two signs. The [checker](scripts/check_d4_twist.py)
verifies 24 classes and 7,776 outside actions per product.
[§7.5](FLAGSHIP_D4.md) proves the coherence statement separately
from the matrix calculation. See [prior art](NOVELTY.md).

# Round 5 · A Haagerup strip

**D64 · Put the six lines on site — DEAD.** The image of an invertible
object under a unitary fibre functor has Hilbert dimension one. Already
the `rho × rho` vertex then needs a positive integer $n$ satisfying
$n^2=1+3n$. This rules out this ansatz at every finite site dimension.
The stronger quasi-local statement has additional hypotheses [below](NOVELTY.md).

**D65 · Three physical ends — KNOWN.** Cut a strip with one regular
end. Its simple through-lines are the simples of the other module.
Grossman–Snyder [1102.2631](https://arxiv.org/abs/1102.2631),
Theorem 3.25, give three modules. The ranks 6, 2, 4 and the three
anyon-chain fixed points are already in [2410.19040](https://arxiv.org/abs/2410.19040),
(S74)–(S83).

**D66 · A tensor-product Haagerup sandwich — KNOWN.** Test the
single-rung Hilbert space in [Jia](https://arxiv.org/abs/2412.19657),
(25)–(34). It already has independent spins on the edges. The weak
unit issue is explicit after (38). This does not supply the required
small spins and pair costs.

**D67 · Reuse just the two D54 algebras — DEAD.** At the regular
symmetry end the vacuum column of [the annulus](results/r4/channels.json)
gives 6 or 2. Neither gives 4. A third end is necessary.

**D68 · The proposed four-vacuum permutation block — DEAD in H3.**
With a three-cycle and one fixed vacuum, the block in (S41) of
2410.19040 gives internal end $1+\rho$ at the first cyclic vacuum.
Associativity on three copies of $\rho$ already fails for this
algebra in the real H3 gauge. See [§2](FLAGSHIP_D5.md).
The phase count survives. This is a distinction the fusion ring misses.

**D69 · Put the non-pointed algebra on the dual side — ALIVE.**
Act by \(1+\rho\) in H2 on the rank-two D54 module. One induced
object is simple and the second contains it plus three new ones.
A single right-action vector and its cyclic rotations suffice.
[The tensors](results/r5/lines.json) pass the opposite-cut test in
[check_lines.log](results/r5/check_lines.log). The graph itself was
known to Lootens et al., §III.H.

**D70 · Three-spin height chain — ALIVE.** Give the physical end a
choice of three boundary conditions and the two induction/forgetful
junction pairs. One bond needs 12 equal-height pairs and 22 directed
changes. The binary constraints in [spins.json](results/r5/spins.json)
realize exactly these 34 pairs. At fixed type the identity junction
forces the two heights to coincide.

**D71 · Two-register hard constraints — DEAD.** Put all 12 heights
into distinct words on two ququarts. The 7-leaf star has 42 exact
placements after fixing its centre. None admits even the next
vertex at distance two. This applies to zero-cost pair guards on
the tree. [Exhaustion](results/r5/packing.log).

**D72 · Compensate the charge at a junction — ALIVE.** One qutrit
and one ququart fit all 12 heights. The bare colour mismatch
distinguishes the central-to-singleton and central-to-triple edges.
Two crossed pair terms and a rung bias compensate exactly. Opening
the regular-colour edges gives 46 ordered pairs. Antisymmetric
exchange acts on two different nonzero colours. [Terms](results/r5/spins.json).

**D73 · Invertible periodic dualities — DEAD.** Already the kernels
on a three-cell ring have dimensions 6, 2 and 4. A unitary conjugacy
or a bijective spectral intertwiner on the full periodic systems
would preserve the dimensions. This leaves twisted or partial maps.

**D74 · Shift one run — ALIVE.** For the central and one outer type,
contract each maximal run to a letter, shift the letters by one,
and re-expand on the original runs. On a two-run circle this reverses
a single edge. Cyclicity of the line trace gives the intertwiner on
every mixed word. On uniform words use the incidence matrix.

**D75 · Switch the two arms — ALIVE.** For a central–outer–central
excursion, take its unit-channel component and reinsert the unit
of the other algebra. Norm one follows from the free-basis Gram
test. Uniform words use the rank-four evaluation map in
[check_lines.log](results/r5/check_lines.log). Both maps are partial.

**D76 · Protect the exchanging chain — ALIVE.** Split the regular
and four-object colours on two separate legs. A third ququart
records the flag. Every adjacent pair guard now sees enough
information, even when the exchange is active. A single failed
guard costs \(6J\). A one-cell type island costs \(5J\).
[Specification](results/r5/spins.json).

**D77 · Two-register constraints after opening the R colours — DEAD.**
Allow a triangle among the seven neighbours of \(b_1\). Out of
225,225 choices, 378 pass the first projection test, and all 12,096
extensions fail. [Exact search](results/r5/flex.log),
[§6.1](FLAGSHIP_D5.md). The result concerns a fixed basis word code.

**D78 · Reuse the vertical channel on an entire regular interval — ALIVE.**
The three shifted R letters share one transfer row. On the
noninvertible line this leaves 23 virtual axes. Every ordered pair
of the five B axes can communicate via a C mask. The Schur
complement has nonzero determinant. [§7](FLAGSHIP_D5.md) and
[bond test](results/r5/bond.log) give sharp trace MPO costs.

**D79 · Split the vacuum with a local symmetric perturbation — DEAD
below the support threshold.** Compare two constant words on
one differing leg. Their count differs by \(L\), conserved by the
unperturbed Hamiltonian. Fewer than \(\lceil L/l\rceil\) insertions
on \(l\) rungs each give a diagonal compression. Commutation and
connectivity force it scalar. [§8](FLAGSHIP_D5.md) gives the
finite-total-norm consequence. This is not a uniform stability theorem.

**D80 · Isolate the exchange pairs — ALIVE.** Keep the off-diagonal
exchange on one bond out of three, with every mismatch cost unchanged.
On three rungs the two orientations see the same separator. Six rungs
already give a difference of 2 in their costs. For all exterior
colours the traceless part of twice the local correction squares to
\((1+\delta^2)I\). [Exact local check](results/r5/replay/check_d5_spins.log)
and [§1.4](FLAGSHIP_D5.md) give the full spectrum, including the
later D81 specialization.

**D81 · Protect a spectral window with two ququarts — ALIVE.**
Split \(*\) and \(c_j\) on the flag leg. A zero-cost transition
\(R_{1j}\) to \(c_j\) is unavoidable in this table, but its rung
fields sum to at least 6 by the triangle inequality on R–B–C.
A three-rung circle already hosts every kind of one-site island.
For each target the shortest return check on all 210 forbidden
pairs costs at least \(6J\). Thus the \(5J\) level is entirely
legal. [Terms and proof](FLAGSHIP_D5.md#d81),
[spin check](results/r5/replay/check_d5_spins.log) and
[mobile-sector test](results/r5/replay/check_d5_ring.log).

**D82 · Two pair supports for the D81 family — DEAD.** Six
constant R vacua force couplings within both registers. At B,
seven different replacements of one \(b_1\) must cost the gap.
Without a mixed pair at most six can cost less than twice the gap.
[§6.2](FLAGSHIP_D5.md) proves the sharp bound in a basis-word
encoding, already on a three-rung circle.

## Round 6 · D83–102

The [priority audit](NOVELTY.md) is in the Round 6 section. The section numbers below refer to [FLAGSHIP_D6](FLAGSHIP_D6.md). Each test is local, algebraic, or a cited classification. ALIVE means the test passed, with no implication of priority or of a small cell.

**D83 · Relabel the old H3 net to permute anyons — DEAD.**
An invertible self-wall has a BrPic class. Already the class set
for one cut has size one by Grossman–Snyder 1102.2631 §§3,5.
In particular a permutation of the input basis is insufficient.

**D84 · Odd cyclic enlargement — KNOWN.** Try the five-colour
Izumi Q-system. Its transparent associators have precedent in
2007.00670. The automorphism and module test at the end of §7 of
2609.25185 gives trivial BrPic in the indicated unitary case.
No extrapolation to every solution of the ring.

**D85 · Identify the raw even-group net with AH — DEAD.** For a
GH group of size n its input mass is n(1+d²), with d²=1+nd.
For n=8 this is twice the AH mass. For n=4 even the quadratic
field differs. The masses of their centres are the squares. See §1.

**D86 · Divide by the second factor — KNOWN.** The two arrows
indexed by t and t+(0,1) now end in one simple. This is the
multiplicity-two AH4 quotient of GIS 1501.07324 §4. Its four
invertibles and BrPic of order four are different invariants.

**D87 · Gauge the order-three colour cycle — KNOWN.** On the
Klein group the Izumi signs and A commute with the cycle. The
crossed product and the rank-48 double of 4442 are already in
Grossman–Izumi 1501.07679 §7.

**D88 · Extract the Klein-four splitting bases for a pair model — ALIVE.**
One three-X block has order five, the other orders are one and four.
[Complete data](results/r6/K.spec.json),
[positive-root verification](results/r6/packageK4.log), §1.

**D89 · Keep both AH4 arrows and their phases — ALIVE.**
A three-X block has up to 17 paths. [Cuntz reduction](scripts/d6_data.py)
and [field and signs](scripts/d6_ah.py) give
[71,255 explicit entries](results/r6/AH.spec.json). The separate
[checker](scripts/check_d6.py) recovers the Izumi matrices from F
and checks all 8⁵ cubic identities. See §§1 and 8 for the package verdict in D100.

**D90 · Use the dual quotient charge as the AH wall — DEAD.**
The sign on digit i is exactly the effect of conjugation by the
invertible of colour 2 on one splitting vertex. This wall is inner.
See GI Thm 5.4, with the product factor removed.

**D91 · Shift only X using the order-eight lift — ALIVE.** Use
the p=(1,0), positive-sign solution of GIS 2201.11901 §4.2.
Testing one associator with all its free labels gives 48,960
positive and 23,232 negative covariance signs, including zeros.
[Checker](scripts/check_d6.py), §§1–2.

**D92 · Make this lift an on-site involution — DEAD as specified.**
On one X edge its square adds 2 modulo 4. Its square acts by an
inner tensor functor. The induced permutation of bulk anyons does
have order two. This test excludes only the literal edge lift.

**D93 · Sew the two bases together — ALIVE.** Store the edge in
its even endpoint frame. A three-X test needs the sign in the
reference basis when decoding before rotation. [Chart and physical
preimage tests](scripts/check_d6_pairs.py), §§2,4–5. Inverse
seams cancel by a local change of basis on a strip.

**D94 · Induce through the odd component — ALIVE.** One odd
pointed tube corner is the group algebra of Z4. The two opposite
pairs give eight rows. Removing their Gram matrices leaves the
constant 34 in the Y block. [Exact test](scripts/check_d6_center.py),
§3.

**D95 · Resolve the remaining defect dimensions — ALIVE.** A
charge-paired odd row of the gauged modular S has one quarter of
its squared norm on one lift per fixed neutral. Hence 68/m² is
integral for a 4md defect. The ten residual rows give two m=1
and eight m=2. [Table](results/r6/AH.center.json), §3.

**D96 · Factor a 17-channel recoupling — ALIVE.** The xor of the
two multiplicity digits is conserved across the core. Across all
four normalized output colours this needs one 9 and seven 8
blocks. The [arm test](scripts/check_d6.py) contracts even the
zero entries, including the digon where outer wires coincide. §5.

**D97 · Split by amplitudes without testing branches — DEAD.**
With two identity arms and both endpoints empty, opposite nonzero
amplitudes on the arms solve both endpoint equations and all
internal steps. This gives spurious localized zero modes.

**D98 · Test arms by separate one-wire failures — ALIVE.**
The same two-arm example now has unique routing. The scatter
resets just the selected digits and applies the original F entries
by pair hopping. The [physical layouts](scripts/d6_pairs.py) and
§§5–7 give a uniform gap, at a severe cell cost.

**D99 · Implement triality in the smaller cell — ALIVE.** One
crossing requires pulling back pointed colours as well as X.
The [layout checks](scripts/check_d6_pairs.py) and
[K centre](results/r6/K.center.json) give four fixed simples
and twelve triples. The triality and its gauging are D87 prior art.

**D100 · Reduce the field by a unitary change of splittings — ALIVE.**
An A rectangle has an odd number of T letters with both address
components odd precisely on the radical coset containing f and g.
Use \((\mathrm i-v)/\sqrt{d+1}\) there and \(\mathrm i\) on S.
The [quartic table](results/r6/AHq.spec.json) and
[reverse check](scripts/check_d6_quartic.py) verify all entries.
[§8](FLAGSHIP_D6.md) gives the degree-four witness in this basis.

**D101 · Label the equal-dimension twists by rotation — ALIVE.**
At \(Y_1\) use the identity coefficient after 34 double rotations.
Newton's identities separate eight negative seventeenth roots from
a double minus one. The \(J_4\) loop has opposite signs on that
last all-Y pair. [Cuntz moments](results/r6/spins3.log) and
[neutral-basis check](results/r6/tubesAH3.log), §8.

**D102 · Remove redundant occupation contacts — ALIVE.**
Already for two active sites with disjoint allowed digit sets at
least one must pay a wire penalty. All passing sites form a clique.
The exact word bound in §8 is \((1-m+a)^2+(5-2m)b\) for a passing
and b failing occupations. [Independent test](scripts/check_d6_sparse.py)
tracks the digit images and checks the retained supports. This
reduction needs no further spins.

## Round 7 · economy of exotic disks

The [priority check](NOVELTY.md#round-7--economy-of-an-exact-exotic-disk)
precedes the detailed results. ALIVE includes useful components and
bounds. The hypotheses on a history are part of each cost claim.

**D103 · Two compact synchronized cogs for D14 — DEAD.** In the
two-cog example of Caha–Landau–Nagaj §4.6 the carry simultaneously
moves two particles between disjoint pairs of sites. These two clock
words differ at four sites. Every two-site matrix element between them
is zero. Sublinear clock space in that example cannot simply be imported.

**D104 · Remove the clock with the sharp A193 exchange — DEAD.**
On the torus a single sharp assignment has a toric factor by
[A196](../A/FLAGSHIP_GAP.md) under its factorization and intrinsic
stacking hypotheses. Divisibility by four alone permits twelve.
An invertible in the centre forgets to \(I_a\), whose commutation
with \(X_0\) forces \(2a=0\) modulo three. A half-braiding on the
unit gives a multiplicative phase on simples. The \(X_0^2\) rule
forces phase one on every X and hence on all invertibles. Thus
the H3 centre cannot contain the four invertibles of a toric
factor. This only tests the sharp-sign mechanism.

**D105 · Literal finite rational row for the H3 disk — DEAD.**
On an all-unit exterior the vacuum column of the all-unit boundary
has relative coefficient d=(3+√13)/2 for a constant X loop.
Equation (5) of [B141](../B/FLAGSHIP_ROW3.md) at finite length gives
rational readings. The exact kernel at zero of a finite rational
matrix has a rational basis by elimination. Every rational linear
extraction onto a line therefore gives rational ratios. This
excludes the displayed column only for an unshifted rational
kernel with rational extraction. The thermodynamic band construction
and an irrational ground-energy shift have different hypotheses.

**D106 · Three simultaneous data wires on a single unitary clock hop
— DEAD.** On three traceless components of an additive label,
two-body unitarity would require three pairwise perpendicular nonzero
real phase vectors in dimension two. The two-wire case is binary on
each side. See the local proof in FLAGSHIP_D7.md.

**D107 · Two binary questions for all three H3 colours — DEAD.**
For each pair one can hold the other legs fixed with three channels
in both contexts. The relative unitary is a three-cycle. Two questions
would need three binary words of length two and distance two.
See [minors](results/r7/witness.json).

**D108 · Allow the colour register to change basis mid-merge — ALIVE
as a bound.** A cut between the two putative crossings has two
isometries on each side. For a relative unitary with at least three
eigenvalues, each tested colour must belong to just one branch at each
crossing. This recovers D107 without classical controls. The two
contexts have to use the same internal input and output spaces.

**D109 · Carry the relative-action test to AH — ALIVE.** For every
pair and axis there are two 16-channel contexts with three independent
powers of their quotient. The [finite-field test](scripts/d7_witness.py)
also certifies internal realignment ranks at least 8,4,4.
See [output](results/r7/witness.log).

**D110 · Forget the gate list, keep the disk — ALIVE.** At the
all-unit exterior the vacuum column connects every boundary wire.
At two nonunit exterior positions the digon connects all remaining
wires, including the AH multiplicities. This gives 11, 23 and 29
entangling steps even with a fused test and arbitrary completions
outside admissible inputs. [Exact support check](scripts/check_d7_bound.py).

**D111 · Fit the read-only H3 program on 40 sites — DEAD.**
Each isolated F needs at least sixteen exterior questions and one
internal interaction. The inverse digon needs three more. At two
entangling hops per occupied ququart this costs at least 42 sites
with the shared edges. [Counts](results/r7/bounds.json).

**D112 · Saturate 40 using coherent exterior scratch — DEAD in the
specified pulse class.** With 67 entangling steps the 34 clocks
have room for only one free position if there is no other hardware.
Two mutually compatible blockers force a direct activation
matrix element to vanish by additivity. See FLAGSHIP_D7.md.

**D113 · Pay the gap cost in data hops only — ALIVE.**
Give all scalar edges length zero. On one puncture the distance
profile from unreserved words to the flux readouts gives an inverse
gap at least four times the squared entangling distance in
absolute row units. No positivity of individual hopping terms is
needed in the transported scalar block. See FLAGSHIP_D7.md.

**D114 · Count restored vertex guards too — ALIVE.**
In the legal-triple support every proper flattening fails the
Cartesian-product test, costing 2, 5, 6 hops for Fib, H3, AH4
each way. Two separate read-and-return guards raise the read-only
site counts to 16, 52, 63. [Characteristic-zero and support
certificate](results/r7/bound1.log).

**D115 · Reopen D15 with a signed residual — ALIVE.** Store
\(-\sigma_a E\). Hide a forced zero in colour 3 during the first
addition on even triple parity and during the second on B=0. The
all-pointed invalid column with e=1 still spills. On legal columns
there are 1,431 exact coefficients per merge. The shorter internal
marker and the packed digon avoid a second flag movement.
[Direct test](scripts/check_d7_disk.py), [log](results/r7/audit-20261222-151043/main-disk.log).

**D116 · Test only the inverse strip required for soundness — ALIVE.**
With arbitrary colour and flag on both b2 and a4 the 16,128 distinct
inverse columns give 29,952 terms, all with the correct b4 and h. Earlier gates leave
b4 and the low h label alone. This gives the terminal projection
inequality without assuming preservation of the full clean sector.
See D115's checker and FLAGSHIP_D7.md.

**D117 · Replace a window clique by endpoint pins — ALIVE.** At
two particles fix one as a missing position of the other. Telescoping
from it bounds the total tagged norm by s(s+1)/2 times the energy for
s occupied levels. At zero particles the signed counter itself
supplies the vacancy penalty. See the full charge proof in FLAGSHIP_D7.md.

**D118 · Compile the shorter H3 walk — ALIVE.** Combine D115–117,
D25 ternary forks and ownerless triangle exclusions. [Logical file](results/r7/model.json)
and [actual matrices](results/r7/terms.json). The cell uses 120
ququarts and 425 pairs. The physical targets are missed.

**D119 · Does the weak lower certificate hide a gap above the
target? — DEAD for D118.** Flatten both arms of each ternary fork
and decrease the trial profile along just 258 other hops. For
each face the 33 single-failure vectors give an upper bound
\(J/619\,458\) in the actual Hamiltonian. [Proof](FLAGSHIP_D7.md#9-exact-reduction-and-both-sides-of-the-gap),
[constants](results/r7/gap.json). The proof does not use the
smaller comparison operator for the upper bound.

**D120 · Use all vacant marker levels in the short program — ALIVE
as a variant.** Promote every two-position site to a separator.
The longest interval has 135 occupied levels. Its worst-case
distance sum is bounded by 9,180, allowing a chemical potential
of \(J/16\,384\). The [116-ququart file](results/r7/v116/terms.json)
uses 405 pairs at maximum degree 64. [Independent term check](results/r7/audit-20261222-151043/v116-terms.log),
[gap certificate](results/r7/v116/gap.json).

**D121 · Clear the colour frame around the dense gates — ALIVE
as a variant.** For a single merge explicit inverse frames before
and after the dense reflections cancel on the logical data.
Apply this eight-hop correction to the four moves. The
[120-ququart file](results/r7/vm/terms.json) has 414 pairs and
129 distinct pair matrices. Exact field comparison reduces the
signed real or imaginary components from 1,124 to 210.
[Term check](results/r7/audit-20261222-151043/vm-terms.log),
[gap certificate](results/r7/vm/gap.json).

**D122 · Repair the gap by changing the clock weights — DEAD under
the opening and hopping assumptions.** At one opened face a
hyperbolic trial charges only height-changing blocks. The
[physical support check](scripts/check_d7_distance.py) gives
distances 258, 254, 266. Even the shortest requires
\(J_s/\Delta>1\,032\,256/7\) with the hypotheses of
[§5](FLAGSHIP_D7.md#5-gap-cost-of-the-same-operations).
[Exact distances](results/r7/audit-20261222-151043/distance.log).

**D123 · Raise the chemical potential to the existing reservation
scale \(J/49\) — ALIVE as an option.** Mark the centre of each
three-site block. A second particle within a block supplies a
zero for the first. Across two singly occupied blocks the central
pair suffices for every fork shape. All 105 rational linear
systems have positive solutions. [Checker](scripts/check_d7_marks.py),
[log](results/r7/audit-20261222-151043/marks.log). Equation (17)
gives [690 pairs on 116 sites](results/r7/m116/terms.json) or
[736 on 120](results/r7/m120/terms.json). Both keep degree 64
and their previous gap bounds.

**D124 · Charge all compatible blockers — ALIVE as a bound.**
Activate any subset of three alternating neighbours. The product
of the centre's transition matrices up to first activation is a
nonzero multiple of the empty-set indicator on that cube. Its
degree requires three within-site steps. Varying each neighbour
alone requires three translated clock pairs. Under [§4](FLAGSHIP_D7.md#4-the-last-idle-position)
the read-only site floors become 13, 43, 52 for Fib, H3 and AH4.
[Ring test and totals](results/r7/exclusion.log).

## Round 8 · superconducting circuits

D124 is the last number above. The [stopping point](MODEL.md#round-7-stop-record-2026-12-22-at-1550) closes Round 7. This round starts with the physical test on each guess. Counts refer to retained modes per primitive translation, with any repeating colour relabelling stated. For circuit meanings and the comparison papers see [NOVELTY_PHYS.md](NOVELTY_PHYS.md). A dead mechanism does not exclude other phases of that circuit.

**D125 — KNOWN.** P first, two flux or charge doublets per honeycomb cell and three axis-selective pair couplings from driven inductive/capacitive links. Guess a larger gauge group by changing drive axes. On one bond writing σ^a = i b^a c gives a link i b_i^a b_j^a with square one. Orthogonal frame changes just relabel the three b's. This is the Kitaev / Sameti–Hartmann route with one binary gauge field.

**D126 — DEAD.** P first, two second-harmonic charge doublets per square cell with onsite charging, pair-of-pairs hopping and density coupling. Guess a noncommutative phase-slip algebra. Already on one island [(-1)^n,exp(2iφ)]=0. In an isolated doublet with one state per parity and no parity-changing term the entire many-site Hamiltonian is diagonal. A noncommuting emergent gauge algebra does not follow from those local parities.

**D127 — KNOWN.** P first, two protected doublets per cell and one transverse four-wave plaquette interaction with the two toric orientations. Guess intrinsic Ising flux by exchanging terminations. The crossing of an electric and a magnetic string contains one XZ = −ZX. An open string has one definite partner at either end, and strings fuse by addition mod two. A termination exchanging the two species is a defect. See Sameti et al., Bombín and Andersen et al.

**D128 — DEAD on P.** A direct copy of the Douçot–Ioffe–Vidal permutation link as a single circuit mode has six low states, already too many for the S3 guess.

**D129 — DEAD.** P first, a ternary charge multiplet and a binary parity per link on honeycomb, six modes, charge shift, parity flip and diagonal density terms. Guess S3 by splitting the link. On one link T|m,p⟩=|m+1,p⟩ and F|m,p⟩=|m,p+1⟩ give FTF=T ≠ T⁻¹. Independent elementary shifts give a cyclic group. This test does not address a conditional inversion.

**D130 — DEAD on P.** The quaternion combinatorial gauge construction with four spins per honeycomb link needs twelve qubits before the matter spins. Green–Chamon.

**D131 — DEAD on P.** Directly driving the Yoshida / Iqbal D4 star needs a twelve-qubit decorated flip. It is outside the single natural ring allowance.

**D132 — DEAD.** P first, three charge doublets per triangular cell, onsite fields and pair cross-Kerr. Guess to enforce every flat binary triangle as exactly the minimizing strings. On one triangle the four even rows and four odd rows have equal one- and two-site marginals. Their average energies agree, even at arbitrary pair strengths.

**D133 — DEAD.** P first, one four-level flux circuit midway on each of the two square directions, one field and a four-wave ring, with a proposed non-Abelian link algebra from signed shifts. On one four-cycle XZ=i⁻¹ZX in the clock basis Z|j⟩=i^j|j⟩. All monomial commutators of X and Z are scalar. A commuting Pauli ring code of this kind has no matrix-valued flux commutator from its strings. No assertion about adding other interactions.

**D134 — DEAD.** P first, two ququarts per triangular cell, pairwise parity matching and unadorned transverse pair flips. Guess the frustration of the matching constraints alone twists the three layers. On one triangle the allowed edge words 000,011,101,110 are a binary vector space. The three translations are commuting. Every closed flip history has spectator-independent sign, while the D4 target has a negative sign for two independent binary differences. See D136 for the test.

**D135 — DEAD.** P as in D134 with transverse pair exchanges of either sign. Guess independent spectator phases on the two neighbouring triangles suffice. At one star the desired sign on y∈{0,10}, z∈{0,01} has matrix [[1,1],[1,−1]] of determinant −2. A product of independent signs has determinant zero.

**D136 — ALIVE as a local test.** P first, two triangle ququarts per fine cell with matched parity, pair flips and one type of four-wave exchange. At a star let F(y)=1 for y=0 and −1 otherwise in the even three-bit words. F(y)F(z)F(y+z)=(-1)^(y·z) has the required alternating pairing. F=(Σ Z_i−1)/2. A single Z_i can be replaced on matching words by the two copies of its complementary bits on *different* triangles. Thus each flip uses three ring products and a pair. See [derivation](FLAGSHIP_PHYS.md).

**D137 — ALIVE for the cubic term.** Same physical test as D136. Partition the six triangles around a vertex into adjacent pairs along up triangles of the fine lattice. Only that vertex can change the three alternating seam mismatches it owns. The first closed, non-repeated path has length three. Its two intermediate costs are both 2U, where U is the cost of one mismatch, and six orders give −3g³/(2U²) times the decorated star. See [derivation and limitations](FLAGSHIP_PHYS.md).

**D138 — DEAD for the exact independent-cluster interpretation.** Same two-ququart test. On all-zero data the order of the t=0 move and the t=1 move one step east changes the two-step amplitude from −2 to 0 in units of g². Their mismatches are disjoint, their signs are coupled. [Independent check](results/r8/check_d8_cluster.log).

**D139 — ALIVE as a circuit layout for D137.** Same Hamiltonian scales and ring. Use one local and one remote complementary parity in each of the first two ring sets. The six carrier labels ((x−y) mod 3, orientation) are all different inside each contact. A local change of basis turns all six axes into transverse double transitions. See [actual contacts](results/r8/terms.json) and [audit](results/r8/check_d8_cluster.log). The count refers to qudits. The number of drive tones is appreciably larger.

**D140 — ALIVE.** P first, same two-ququart cell and six spectra, one four-wave ring type, signed coefficients \(-U/2,-g,-g/2,+g/2\). Factor the alternating pairing into two binary controlled signs. The third move is a bare link. [Six-ring contact list](results/r8/six.json), [full path and frame audit](results/r8/check_d8_six.log), [carrier check](results/r8/check_d8_tones.log). Same cubic amplitude, R1/L1 for sufficiently small fixed \(g/U\). The numerical extent of this regime is open.

**D141 — DEAD for five rings in the specified class.** Same P test, trying to remove one more term. A product of three real amplitudes needs all 16 Walsh coefficients. Five extra reads leave supports at best 2×2×4 (a zero) or 2×3×3 (at most 14 frequencies). [Proof](FLAGSHIP_PHYS.md#6-six-rings-suffice-and-five-cannot-give-this-cubic-star), [exhaustion](results/r8/check_d8_limits.log).

**D142 — KNOWN at the symmetric point, ALIVE as an all-positive-ratio exclusion.** Two ququarts, matching and three positive bare compass exchanges. One vertex reduces to a tetrahedron with one product sign and its Fourier dual is a cube. The sign and positivity tests select precisely three toric codes at every fixed positive ratio, ruling out the proposed non-Abelian order with the rings removed. [All-ratio proof](FLAGSHIP_PHYS.md#7-a-precise-all-ratio-exclusion-with-the-rings-removed), [algebra](results/r8/check_d8_limits.log). Credit Chulliparambil et al. and the A191 physical-spin reduction for the uniform limit on each layer.

**D143 — ALIVE, compact mixer.** P first, D140 ququarts and the same four signed couplings. Reverse one complementary read. All products now sit in an upward triangle of six distinct spectra, with only five distinct four-port supports. [Layout test](results/r8/check_d8_ports.log), [contact and independent cubic check](results/r8/check_d8_triangle.log), [schematic](results/r8/mixer.svg). One proposed nonlinear mixer per triangle, but 816 real Fourier lines. [Limits](FLAGSHIP_PHYS.md#8-compact-circuit-on-one-upward-triangle).

**D144 — ALIVE, fewer frequencies.** P first, five doublets including one pinned sign, same signed scales as D140, links, field and one four-current interaction with different taps. The first two moves use one data control per colour and the third flips four spins. [Physical products](results/r8/doublets.json) and [independent audit](results/r8/check_d8_doublets.log) give the same cubic signed star, twelve distinct AC frequencies and 24 uses. The balanced implementation has up to 78 passive branches. [Model and assumptions](FLAGSHIP_PHYS.md#10-five-doublets-with-twelve-shared-drive-frequencies).

## Round 9 · static contacts first

The [literature screen](NOVELTY_PHYS.md#round-9--static-circuits) precedes development. P counts physical finite-level sites. Junctions, ports and fast passive modes are counted separately in [the model](FLAGSHIP_PHYS2.md). The tests below reject specific mechanisms only.

**D145 · DEAD on P.** Copying the fourth-order square Brell construction literally for D4 requires eight dimension-eight systems per cell.

**D146 · KNOWN.** P first, a single 0–π doublet with one second harmonic per cell, hoping for a dihedral coordinate from a crossed current mirror. Identifying terminals 1 with 3 and 2 with 4 gives the single angle 2(φ₁−φ₂) in Kitaev (1), hence just a binary minimum label in the one-minimum-per-period case. [Current mirror](https://arxiv.org/abs/cond-mat/0609441).

**D147 · DEAD.** P first, two offset-charge doublets per honeycomb cell with static Josephson hopping on each of three bond types. Try to select an XX compass axis for a bilayer. Project a single difference cosine at half charge. Its only matrix pair exchanges 01 and 10, giving (XX+YY)/4. A flux changes the hopping phase but the 00 to 11 matrix element stays zero. No isolated XX by this prescription.

**D148 · DEAD.** P first, four half-charge boxes per square cell and one alternating phase ring for a putative D4 flip. Its direct projection connects only the two alternating words, annihilating 0000. The desired four-axis involution has full rank. A current mirror alone fails this test.

**D149 · DEAD.** P first, four spin doublets and the pin of D144 with only two-site Ising and transverse compass terms, attempting to replace its sign by a static bias. The signed exchange amplitude in a product Z basis would have mixed difference 1−1−1−1 = −2 on the two controls. A sum of two-body terms flipping both targets is independent of both controls.

**D150 · DEAD.** P first, five split-junction doublets with static pair and four-current contacts at the D144 strengths. Try simply removing the modulation. The bare data splittings add local Z fields. In the matched manifold one such Z changes sign on changing one endpoint potential, so its compression is nonscalar already at order zero. Generic equal positive splittings also prefer the all-zero word. This does not test compensated degeneracies.

**D151 · DEAD.** P first, two hexons and three link tetrons on honeycomb with pair exchange and only total island parity reads for the permutation control. One four-Majorana island has fixed total parity ±1 in its charge valley. That read is scalar. It cannot route a spin between layers. Compare the joint-parity effect of Schrade–Fu.

**D152 · DEAD.** P first, same five islands with signed compass pairs and a four-current product on the three links and one matter bilinear. Try representing the matter swap by a single parity tap. Every two-Majorana parity on a hexon anticommutes with another even parity and has trace zero. SWAP has trace two. A change of local basis cannot fix that.

**D153 · DEAD.** P first, two hexons and four tetrons including a field pin, trying to use just the difference current in the controlled compass ring to route a bond. The two possible layer matrices would be negatives of each other and each has rank one. The required identity and transposition both have rank two. A static sum-current exchange is needed for this factorization.

**D154 · DEAD.** P first, six islands as in D153, now with the exchange but allowing only a traceless diagonal matter port in the four-current Gauss term. Using Σσ₀ᵅσ₁ᵅ = 2 SWAP − I gives eigenvalues 1 and −3. The extra bare link flip fails to commute with the difference ring since XZ = −ZX on one edge. This trial loses the exact gauge solution.

**D155 · DEAD.** P first, same six islands with an unbiassed sum of three odd flux pickups as the missing swap tap. Independent parity reflections imply that a sine of this sum contains single and triple parity products. The triple is −I, but for weak equal participation the identity starts cubically and the traceless components linearly. They cannot be equal throughout a neighbourhood of zero. The offset matters.

**D156 · ALIVE.** P first, two charge-fixed six-Majorana boxes and four charge-fixed four-Majorana boxes, a field, compass exchange and two distinct ring operators (Round 10 P failure). On one bond the sum and difference currents with the link and pin give respectively straight or exchanged transport. A biased matter tap gives the exact swap. The four-link test and the gap theorem are in [FLAGSHIP_PHYS2.md](FLAGSHIP_PHYS2.md). C04 and C44 supply the direct mathematical ancestry.

**D157 · ALIVE as a quantitative certificate for D144.** P first, the same five doublets and four signed exchange strengths as [D144](FLAGSHIP_PHYS.md#10-five-doublets-with-twelve-shared-drive-frequencies). This is a bound on the existing autonomous spin model, with no new hardware claim at the small ratio. The [independent test](results/r9/check_d9_d144.log) recovers all cubic amplitudes and checks the numerical majorants. A sufficient interval is \(0<g/U\le10^{-100}\), on the large tori specified in [§8](FLAGSHIP_PHYS2.md#8-a-numerical-stability-certificate-for-d144). The gap is at least \(3g^3/(2U^2)\). It gives no moderate operating point or infinite-time Floquet theorem.

**D158 · ALIVE as a static layout of D156.** P first, same six fixed-charge islands, field, compass pair and two four-current operator patterns (Round 10 P failure), with the same four signed strengths. Let the pin supply the direct parity path on the three routing rings and the z link supply it on both Gauss rings. On a single ring four signed sine paths project to the product of that parity with the three other currents. [Exact arm test](results/r9/check_d9_bridge.log) and [calibration](FLAGSHIP_PHYS2.md#d158--one-parity-directly-in-each-ring). This changes the proposed hardware, leaving the R0/L1 Hamiltonian and gap unchanged.

## Round 10 · One ring operator

See the [prior-art screen](NOVELTY_PHYS.md#round-10--operator-types-and-charged-boxes). Count physical terms before reducing constraints. Every retained site below is a charge-fixed Majorana doublet or quartet unless specified. REF5 and the main check supersede the P description of D156 and D158. The proofs of the spin model survive.

**D159 · DEAD on P.** Removing the pin from D156 still leaves a three-island DDZ and a four-island WXXX, two distinct ring operators.

**D160 · DEAD.** Five boxes on the same honeycomb, only compass pairs and a WXXX ring. Try trading the layer control for a sum of edge-to-matter pairs. On one z bond in a configuration with opposite spins on both ends the routing energy has a nonzero third finite difference in the two orderings and the link bit. A sum of diagonal matrix elements of pairs has zero third difference. This tests direct substitution only.

**D161 · DEAD.** Try pairs for Gauss and one DDZZ routing pattern, with the same two hexons and a reversible linear rearrangement of the three link bits per cell among dimension-four islands. For each star its link flip must be supported in a single box to pair with W. On a connected torus the binary incidence columns for the stars have just one relation, their total sum. Invertible rearrangement preserves it. Grouping by disjoint boxes would give a relation per occupied box, so all columns would have to fit in one box of rank at most two.

**D162 · DEAD.** Try to transmit two Ising axes through a bivalent ququart to obtain a switch with only pairs and reserve the WXXX ring for Gauss. Straight or swapped output from two classical ± inputs gives six joint input/output words. Four simultaneous eigenstates cannot realize all six. The bound assumes four commuting reads on that one mediator.

**D163 · DEAD.** Split every link into endpoint signs with one four-state link box per vertex, pairing the vertex swap with its local reversal. Use DDZZ and only pairwise redundant-sign flips. Each of three local binary signals must reverse under the same X. For linear encoding two distinct signals are possible. On the graph of signal slots the kernel of edge products consists of constant flips on components. A repeated signal makes a component touching at least three vertex boxes. It has no generator on one or two boxes. In the all-positive frame-charge sector its residual binary label cannot be removed by the proposed kernel flips. This test assumes independent commuting slot signs and no other dynamics.

**D164 · DEAD.** One physical hexon, two axial compass pairs and a field. Try identical matter planes on both axes to save a tunnel path. Both directions then use the directed matrix with sole entry (1,2). The flat Bloch vector lies in a plane, with zero degree whenever gapped. The chiral mechanism needs a second orientation.

**D165 · ALIVE as a pair-only implementation.** One charge-fixed hexon per integer site, two directed compass pairs and one field. Steps (2,0),(0,1) give two components and two parity tests. At unit mass the three positive-pole contributions are −1,+1,+1 per sheet. The explicit [interval test](results/r10/check_d10_window.log) and [design](FLAGSHIP_PHYS3.md) give a rank-nine chiral Ising product. The spin precedent is A234 with the index-two idea of A237.

**D166 · DEAD.** Add one two-spin hexon to D165, using only the X star of a square toric code as a multiplier of the mass, a four-parity ring on a staggered packing. The vertex incidence rank on N cells is N−1. At least N+1 freely variable qubits remain even with all X signs fixed.

**D167 · DEAD on P.** Putting neighboring code spins in horizontal pairs with no staggering leaves alternate Wen checks on four different islands, so their coupling to a mass would need five islands.

**D168 · ALIVE.** Two hexons. Couple both staggered toric checks to the chiral mass with one parity product per ring. One star also enters the opposite sheet. Every incorrect check makes a mass nonsaturated, with at least two affected sites in a nonempty physical syndrome. The [exact test](results/r10/check_d10_window.log) and [proof](FLAGSHIP_PHYS3.md) give a rank-36 chiral product, R0/L1 at the Kitaev standard. No bare toric-code energy.

**D169 · ALIVE as an arm reduction.** Same P as D165/D168. Two different odd pickups in a single sine source on the y bond carry two separate Pauli characters. The product of both characters is forbidden by reflection. The [port proof](FLAGSHIP_PHYS3.md) allows independent calibration even with the other probes present. Two y paths replace four.

### Parafermions

**D170 · DEAD on P.** The literal two-domain ν=1/3 Laughlin box of [Snizhko et al.](https://arxiv.org/abs/1704.03241), with all charge partitions retained, has dimension six.

**D171 · DEAD.** One fixed-charge ternary box per square site. Try single fractional-charge transfer as a first-order pair interaction. Its compression vanishes in a charge valley. Two charge paths on the same bond can return with a nontrivial neutral bilinear on each end. See [§7](FLAGSHIP_PHYS3.md#7-parafermion-boxes).

**D172 · KNOWN mechanism, DEAD for Fibonacci at fourth order.** Use one tunnelling path per nearest-neighbor bond of D171 with four cyclic ports. The first circulating words are the 24 orderings around one square. The corner Weyl labels force a commuting ternary plaquette. The [phase check](results/r10/d10_para.log) and the 40 mod 3 argument in §7 rule out suppressing it by scalar cube-root reordering phases at the specified charging energies. Compare [Burrello et al.](https://arxiv.org/abs/1302.4560) for the even-order-mode tile analogue.

**D173 · KNOWN limit, DEAD for Fibonacci through order four.** Two fixed-charge ternary boxes per honeycomb cell, three neutral pair axes with two strengths. On four dimers the first nonscalar term is −(t⁴/U³)(ωW + h.c.) in the conventions of §7. All 81 columns and straight-through paths [checked independently](results/r10/check_d10_para.log). The [anisotropic Abelian mechanism](https://arxiv.org/abs/1405.1780) was already known.

**D174 · DEAD for the specified local channel tests.** Same two qutrits per cell and cyclotomic tunnelling, allowing regrouping and exact degenerate splittings. [B85](../B/FLAGSHIP_SYMMETRIC.md#finite-cluster-obstruction) excludes the eigenvalue φ⁻² of overlapping vacuum projections. Its other conjugate is greater than one. This applies also to the dimension-φ spin-half of SU(2)₃.

**D175 · DEAD for an exact two-region vacuum encoding.** Same physical input as D174. The squared Schmidt weight of the 222 triple on a duplicated three-edge cut is φ/5 for Fibonacci and φ/20 for SU(2)₃. Both have negative conjugates. [Exact fusion sum](results/r10/check_d10_para.log), [scope](FLAGSHIP_PHYS3.md#7-parafermion-boxes). This is a small diagnostic of a target state, with no new lattice of auxiliary registers.

## Round 11 · Gauging the translation-related sheets

[Prior-art screen](NOVELTY_PHYS.md#round-11--chiral-layer-exchange-on-majorana-islands) · [Hamiltonian, charge basis and prices](FLAGSHIP_PHYS4.md). Use charge-fixed nanowire hexons. The admissible ring here is exactly a product of four individual two-end parities on distinct islands. Count one contact per actual set of taps, including different taps on the same islands. The distinction from a bound on *sums* on a support is quantified in D189. Unless stated, the test geometry uses D187's four boxes, quartet compass terms and the same ring with at most four signed coefficients. The smallest tests use one site, one edge, or one square torus as specified below.

**D176 · DEAD.** Keep the two D165 islands and try an internal swap and pair parities for frame change. Conjugation by a product of on-box unitaries preserves each full matrix algebra separately. It cannot exchange the noncentral port on one island with that on another, already on the x bond.

**D177 · DEAD on P.** Use two matter hexons, two unsplit edge tetrons and the direct A252 reference on the square. The switch-controlled bonds have three sites and the quartet-swap star reaches six.

**D178 · DEAD on P.** Repack the two spins separately by their position in the quartet and put four endpoint bits in two gauge hexons. The literal product of two local swaps with the two double flips expands with weights 2, 3 and 4.

**D179 · DEAD.** Keep one tetron per link and only switched triple compass terms, pairs and a field. With zero electric term the straight and every pure-gradient sheet assignment give orthogonal isospectral blocks by relabelling at vertices. There are at least 2^(N−1) copies of each vacuum on N vertices, despite exact Gauss symmetry.

**D180 · DEAD.** Try a pair of double flips without the matter exchange as the soluble electric term. On one x edge it changes the sign of an odd-odd port product. It still commutes with the full generator. It does not commute with the diagonal-in-link matter Hamiltonian.

**D181 · DEAD.** Keep D187's stars but omit the midpoint energies. After the two-bit edge change of basis of §3 the midpoint eigenvalues enter only in the product of all generators for a fixed charge projection. Even midpoint patterns alone produce 2^(2N−1) copies in the positive vacuum.

**D182 · DEAD.** Attempt to remove that degeneracy with a field on one half of every link. It anticommutes with the Z product of that link. It preserves the local gauge symmetry but mixes the signed-cover flux sectors on its two neighboring squares.

**D183 · DEAD.** Keep just the 15 nonidentity products of the interchange with the two double flips. The removed identity part is 1/4 of D180's bare pair. Its nonzero transport commutator prevents the commuting electric reduction. This failure makes no claim against alternative solutions.

**D184 · DEAD.** In place of the full quartet swap try exchanging only one pair of spins. In straightened sheet coordinates the two terms of a mixed port like iγ₁γ₅ have a spectator spin index. Reversing only one pair sends the port to a product on two matter boxes, outside the desired single-box image. One such term suffices. The candidate uses only the identity and three parity products in its spin swap.

**D185 · DEAD.** Try an unmodified SU(4) permutation on the mirrored wiring. The first leg needs the image of 15 on the second box to be 24. The bare transposition sends it to 15. Hence the star fails even on a single x link.

**D186 · DEAD.** Try a single uncompensated sine bridge for a four-parity contact with small harmonic pickups. Projecting sin(u+v+w) gives three pair terms with coefficients of first order in the gains. Nonzero cosine vacuum overlaps and the three independent parity characters preclude a pure ring for that path.

**D187 · ALIVE.** Four hexons. Put two independent ends on each directed link, with a midpoint flip pair. Use a mirrored interchange built from the two native W's and SU(4) pair exchange. Its scalar times the electric pair costs just one pair contact. All 47 rings in the [literal list](results/r11/d187.json) have the same strength J/4 up to winding sign and four two-end parities. One edge decodes exactly into a switch and a charged midpoint. The [local test](results/r11/check_d11_cell.log), [flux certificate](results/r11/check_d11_prices.log), [projection](results/r11/check_d11_sectors.log) and §§2–6 give the prime rank-15 exchange gauging, R0/L1 at the Kitaev standard.

**D188 · ALIVE as a static implementation proposal.** Same four finite-level sites and literal operators. For each four-parity path give the two gauge probes a compensated cosine overlap of zero. Then the only surviving product is minus the three sine factors times a direct parity. [Port test](results/r11/check_d11_device.log) and §7. The spectral window is for the projected Hamiltonian.

**D189 · DEAD as a further compression.** Within D187's two distinct undressed quartet islands and a fixed pair of electric parity outputs, try fewer than fifteen individual four-parity products for the exact exchange on a single star. The component traceless on both matter boxes has flattening rank 15. Each simple product contributes rank at most one. A single uniform *collected tensor per set of islands* would also fail since a transported bond there has rank one. Section 2 extends the obstruction for collected operators to nonlinear classical switch encodings, with assumptions explicit.

## Round 12 · Physical exchange, D190 onward

[Prior art](NOVELTY_PHYS.md#round-12--twisting-exchange-and-reducing-contacts). I count only charge-fixed ququart hexons, unless another physical degree of freedom is named. The ring type is a product of four parity axes on distinct islands, including rotated simple bivectors only with a specified coupler. A failure on P stops that proposal. The first probes concern twisted exchange unless another target is indicated.

**D190 · DEAD on P.** A two-domain ν = 1/3 Laughlin parafermion box as the ternary link for the C98 cover retains six states at fixed charge [Snizhko et al. after (4)](litcache/r10/box.txt).

**D191 · DEAD on P.** Three matter hexons and two true qutrit links per square for C98 with literal cyclic averaging require a seven-site generator on one vertex, including all four incident links.

**D192 · DEAD on P.** Combine three outgoing and three incoming ternary states by packing even just the two independent outgoing ternary half-links of the square into one site for an interchanged triple. The simultaneous eigenstates need dimension nine.

**D193 · DEAD on P.** For three sheets and a non-Abelian S₃ switch use a permutation basis on one superconducting island per edge. A faithful classical routing label requires six orthogonal states.

**D194 · DEAD on P.** Multiply the full quartet interchange by A278's three electric pair moves directly on the six-ion geometry with hexons for matter and for the two binary registers. Already one vertex hits two matter and six switch islands.

**D195 · DEAD for a twist.** Reorder whole fixed-parity hexons to generate a sign. Interchanging the two six-mode lists uses 36 transpositions. On the local even subspaces the fermionic exchange is ordinary, and the parity operators on different boxes commute. The graded convention alone supplies no cubic cocycle.

**D196 · DEAD for a twist.** Reverse all electric stars in the D187 ring model. On even tori the product of switch Z along an x perfect matching conjugates precisely those signs, including their scalar pairs. It preserves the midpoint and all transport. This is also the matching mechanism in [A261](../A/CARDS.md).

**D197 · DEAD for a twist.** Give each double flip on the outgoing box a phase equal to the product of the two Z signs there. This is still one parity up to sign. On a horizontal midpoint the modified star anticommutes with the original midpoint. Dressing the midpoints by the same on-box diagonal conjugation restores ordinary exchange. For bits a,b the exponent ab+a has flip difference a+b.

**D198 · DEAD on P.** Use the unreduced square four-state dyon code of [Ellison et al. §II](../NOV/refs/2112.11394.txt). The product of an incident star with its northeast clock circulation reaches six link sites even before adding both matter sites.

**D199 · DEAD on P.** Use two unrotated matter lists with a field but now build the mixed-direction ring by two different microscopic patterns, one with a two-end tap and one with a nonunitary raw sum of commuting, distinct spin currents. The latter can have a kernel. They cannot be one uniform parity contact type.

**D200 · DEAD as a contact shortcut.** A parity path with only one compensated cosine and two ordinary small sine probes on distinct islands leaves the contribution containing the compensated sine and both ordinary cosines. This unwanted pair has a nonzero coefficient even on one arm.

**D201 · DEAD as a contact shortcut.** In the unrotated D187 frame, try a single coordinate bivector per port for both directions on one hexon. The outgoing x and y axes have one common matter direction with overlap 1/√2 in absolute value. Their commutator divided by 2 has normalized Hilbert–Schmidt norm squared 1/2. Coordinate bivectors give 0 or 1. One common local unitary cannot implement it.

**D202 · ALIVE, R0/L1.** Straighten the B frame and use single pairs on x. Collect the rotated y axes with summed pickup phases. At J/2 ring magnitude the full star equals twice the D187 star, in the new basis. [List](results/r12/d202.json), [Clifford columns and routed bonds](results/r12/check_d12_cell.log). The four-hexon cell needs 23 rings, 11 pairs and two fields. See [FLAGSHIP_PHYS5.md](FLAGSHIP_PHYS5.md).

**D203 · ALIVE as an ideal implementation.** Use one parity source on the outgoing y gauge box, one compensated receiving gauge pickup and two ordinary compound matter pickups. A single residual pair contribution from each arm cancels across the four sheet choices when the sine to cosine ratios agree. The [device test](results/r12/check_d12_device.log) gives 68 weak links, or 72 with cancellation within each two-arm y bridge. The spectral theorem concerns the box Hamiltonian.

**D204 · ALIVE for an exact twisted band, incomplete for full R0.** Put switches on the incidences between corners and centers of squares. A horizontal owner and a vertical owner alternate, so a primitive tile has eight hexons. This is needed for the unique ownership rule giving every face flip exactly four terminals. The corner CZX signs and the center phases come from ordered products of anticommuting box parities with a fixed winding table. [Literal list](results/r12/d204.json), [independent columns, commutators, periods and cone](results/r12/check_d12_radial.log). The 15-state band and finite-energy sectors admit an exact solution. At extensive curvature a noncommuting sign algebra remains. See [FLAGSHIP_PHYS5.md](FLAGSHIP_PHYS5.md).

**D205 · DEAD on P.** Project D204's face flips onto vanishing incident curvatures to get a commuting full-spectrum reference. One curvature uses the opposite, absent box at the nonowner. Conditioning on it requires more than four sites. The projected reference remains useful for identifying the band.

**D206 · DEAD as a binary free hopping reduction.** Represent each D204 electric involution by a single Majorana bilinear in every curvature sector. At all switched incidence curvatures, a face has four pairwise commuting corner neighbors that anticommute with it. A bilinear has only two ends. Three anticommuting neighbors of that bilinear must use a shared end, making a commuting triple of distinct monomials impossible. This excludes only this termwise reduction.

**D207 · DEAD as a local repair.** Try replacing the signed D204 amplitudes by arbitrary functions of the same four boxes, preserving every flat matrix element, to suppress flips at curved quadrilaterals. The face support reads a tree of eight rays. Every input extends to a flat gradient. The same holds for the four rays of a vertex. [Exact ranks](results/r12/check_d12_defects.log) and [§5](FLAGSHIP_PHYS5.md#two-defect-spectrum-and-the-dense-limit) give the hypotheses, including the specified bare vertex support.

**D208 · ALIVE as an exact local symmetry of D204.** Keep every physical term unchanged. Dress each generator by the opposite side of each defective triangle. It then commutes with all microscopic energy families. Two dressed generators can still anticommute, giving an exact degeneracy bound at finite curvature. [All-word tests](results/r12/check_d12_radial.log), [proof in §5](FLAGSHIP_PHYS5.md#d208--an-exact-local-symmetry).

**D209 · DEAD as a correction using different unit phases.** Keep the same incidence masks, vertex swap and four-terminal supports. Even permitting arbitrary unit-modulus inputs and changing the flat amplitudes, the involutions commuting on flat connections reduce by on-box phases and constant signs to ordinary flips or D204. This excludes a commuting twisted choice in that class alone. [Classification in §5](FLAGSHIP_PHYS5.md#d209--classification-with-the-same-four-box-flips).

## Round 13 · Non-Pauli circuits

The redirect closes D204 and D208 on P, superseding their Round 12 dispositions for model selection. The twelve initial screens and the follow-ups below start with physical support. Use resolved levels of superconducting artificial atoms, capacitive exchange, number shifts, detunings and Josephson quadratures. All perturbative ratios are fixed independently of volume. See the [literature check](NOVELTY_PHYS.md#round-13--non-pauli-superconducting-circuits), [local screen](scripts/d13_draw.py) and [exact output](results/r13/draw.log).

**D210 · DEAD for the bare column.** One four-level transmon per site. Try to supply the two Fibonacci associator weights from a single parametric two-photon quadrature. The two nonzero forward matrix elements are √2 and √6. Their squared ratio 3 differs from φ and its inverse. This grants a perfect oscillator truncation.

**D211 · DEAD for the proposed projector.** Two transmons per dimer. Use positive Kerr in the rotating frame and capacitive hopping with the common coefficient t on each n(n−1) and on the hopping plus its adjoint. With two photons the symmetric block on 11 and (20+02)/√2 is t times [[0,2],[2,2]]. Its gap is 2√5 t. Its two low-line probabilities are (1±1/√5)/2. Neither is φ⁻².

**D212 · DEAD at first order.** Use one transmon doublet per site in parallel rows with nearest cross-Kerr blockade, detuning and transverse drive. Try a golden-chain vacuum projector on three sites. Mark the trivial intermediate label by occupation. At center occupation zero the projector diagonal for the two outer occupations 00,10,01,11 is φ⁻¹,0,0,1. Its mixed difference is φ. The projected drive and on-site shifts give zero. See [Lesanovsky–Katsura](../NOV/refs/1204.0903.txt) for the missing next-neighbor coupling.

**D213 · DEAD for the star projector.** Four superconducting sites, a detuned doublet and three transmon transitions j−1 ↔ j at j=1,2,3. Use the indicated doublet of each ladder, the same bare exchange and a bus detuning D. Assume ideal number-resolved selection with oscillator dipoles. In the one-excess-excitation subspace of the three leaves, the second-order return through the empty bus's excitation is −t² vvᵀ/D with v=(1,√2,√3). The normalized bare diagonal is (1,2,3)/6. No binary coarse graining gives the Fibonacci cup weight.

**D214 · DEAD for the exact flat-band mechanism.** Four-level transmons, three sites in a magnetic cell, nearest capacitive hopping with a uniform third of a flux quantum and one chemical potential. Try the hard four-particle cutoff as a Read–Rezayi parent. In units of the hop the one-particle characteristic polynomial is E³−6E−z−1/z−w³−1/w³. A shift cannot make any band exactly flat. No exclusion of an interacting Hall liquid.

**D215 · DEAD on P.** The literal sampled Gaussian [B189](../B/CARDS.md) implemented with a separately weighted Josephson exchange for each displacement has infinitely many unequal magnitudes.

**D216 · KNOWN internally as a conditional obstruction, with a degree corollary.** See [A301 Theorem F](../A/BARRIER.md#f-exact-charge-measurements-and-the-coefficient-field-a301-round-17). Try to evade these bare-basis failures with an unknown finite-depth encoding, allowing all the above cells and any qualifying Pauli model. Apply exact vacuum-pair measurements just on the modular Galois orbit of the vacuum. One noninvertible image forces a conjugate eigenvalue above one. [Theorem and assumptions](FLAGSHIP_PHYS6.md#the-arithmetic-limit). The field bound is sharp for one Fibonacci column. This is a corollary of previous selector and modular results, with no claim about every gapped representative.

**D217 · DEAD on P.** Put the three A290 matter quartets and a regular switch on each outgoing square link in fluxonium levels. A bare three-cycle times the four incident trit phases in one term reaches seven sites.

**D218 · KNOWN obstruction.** Five four-level circuits as in D217, using level-selective pair exchange instead. On one link store characters (a,−a) and a single virtual (r,s). A source then target contact has to start at −s and end at r. Including the reverse gives at most one unordered pair of three. [A290 §1](../A/FLAGSHIP_PHYS5.md) already gives this test.

**D219 · DEAD for the raw y axis.** Two qutrits on a honeycomb dimer, two two-bit fluxonium switches per square cell. Try the ternary compass bonds and pure sign routing of §1 below with Y₀=X⁻¹Z⁻¹. The inversion R obeys RY₀R=ω²Y₀†, so a local switch does not reverse this hopping without a phase. Centering the axis corrects it.

**D220 · DEAD for the pure-current star on three levels.** Same cell. Replace each inversion in the candidate Gauss ring by its traceless part. Its square on level zero is 4/9. No rescaling makes both eigenspace magnitudes one. This tests a single unbiased traceless terminal, with no extra lower-arity term.

**D221 · DEAD for unconditional ternary plaquettes.** Four four-level circuits as in D222. Try to retain the ternary loop on an odd binary flux. Following the returning hop signs around a square requires k=−k in ℤ₃, impossible for a single traversal. This lost resonance supplies the binary flux energy in D222.

**D222 · ALIVE, R1/L1.** Two oscillator quartets on a dimer and two fluxonium quartets for binary signs. Use one common four-port Josephson product with two parity reads and two transition currents. On four dimers the exact square term in units of t⁴/U³ is 5/6 minus the oriented ternary loop and its inverse if the signs close, just 5/6 otherwise. The complete reference is the untwisted S₃ double. [Physical rows](results/r13/cell.json), [histories](results/r13/paths.json), [independent energy-level reconstruction](results/r13/check.log), [gap proof and limitations](FLAGSHIP_PHYS6.md).
