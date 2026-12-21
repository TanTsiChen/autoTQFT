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
