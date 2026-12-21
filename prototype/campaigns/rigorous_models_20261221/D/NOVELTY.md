# Prior-art audit · Thread D, round 1 · 21 December 2026

**Claim submitted for independent review.** I did not find an earlier
explicit two-site Hamiltonian on a tensor product of sites of dimension
at most four for \(Z(\mathcal H_3)\) with both its full finite-coupling
ground space and a proven volume-independent microscopic gap. The
candidate contribution is this conjunction and the particular H3
implementation in [D14](FLAGSHIP_D.md). It has 169 sites per cell.
The D14 positive decomposition groups some signed pair interactions.
D17 gives a separate 746-site construction with individually minimized
pair and site projectors of one strength.
This audit is a targeted search, not a priority theorem.

## What is inherited, and what was checked

**D07: relative-colour associators.** The rank-six category and
transparent gauge are known. Huang–Lin
[2007.00670](https://arxiv.org/abs/2007.00670), especially §§5.2.1–2,
already reduce the number of independent symbols by invertible-object
actions and give the two Haagerup solutions. See also Osborne–Stiegemann–
Wolf [1906.01322](https://arxiv.org/abs/1906.01322), and for the centre
Mäurer–Thiel–Vercleyen [2601.20012](https://arxiv.org/abs/2601.20012).
I use [B's full real presentation](../B/results/r2/h3.json). The
specific addition is the two-ququart implementation, including the
translation into **two** dense involutions, reversible signed additions
and the extension to invalid inputs. I found no matching compiled list.
Search strength: explicit H3 data and lattice titles plus the closest
digital-circuit results; weak for unpublished compilers. No independent
novelty is claimed for a change of colour coordinates.

**D12: digon.** Loop removal is standard. Levin–Wen
[cond-mat/0404617](https://arxiv.org/abs/cond-mat/0404617) and
König–Reichardt–Vidal [0806.4583](https://arxiv.org/abs/0806.4583),
Lemmas 1–2, precede the F-move and tadpole argument. Liu–Shtengel–
Smith–Pollmann [2110.02020](https://arxiv.org/abs/2110.02020)
give digital preparation and string circuits. The vector in MODEL (2)
is the standard vacuum column pulled back one move. The narrower
finding is that this column for H3 needs only a controlled F4 and
separate terminal tests in the residual coordinates, and enforces
one of the two vertex sublattices even without the earlier vertex
conditions. Search strength: direct recoupling/digital precedents;
no claim of a new identity in fusion category theory.

**D14: Haagerup as a two-dimensional bulk.** The string-net, including
its Haagerup instance, is prior art. See Hahn–Wolf
[2004.07045](https://arxiv.org/abs/2004.07045), Wolf
[2101.04154](https://arxiv.org/abs/2101.04154), and Ritz-Zwilling et al.
[2309.00343](https://arxiv.org/abs/2309.00343), §VI C. These provide
the generalized framework and/or study the noncommutative category,
not a reduction to ququart pairs. Vanhove et al.
[2110.03532](https://arxiv.org/abs/2110.03532) already start with H3
and use a strange correlator for a *classical critical* lattice model.
Haagerup chains and symmetry models include
[2410.16356](https://arxiv.org/abs/2410.16356),
[2410.19040](https://arxiv.org/abs/2410.19040) and Jia's tensor-product
weak-Hopf cluster model [2412.19657](https://arxiv.org/abs/2412.19657).
A 1+1 dimensional Haagerup symmetry or a boundary model is different
from a gapped two-dimensional realization of the centre. Compare also
[B's later Haagerup construction](../B/FLAGSHIP_H3.md): B58 now
reaches **equal** couplings and B61–62 give a stronger gap bound,
with up to four-site terms on 42 sites per cell. D14 trades size
and gap for two-site support and a direct clock solution. I do not claim
priority for a Haagerup Hamiltonian, for a gapped fixed point, or for
an exact use of these category data.

**D14: exact two-body parents.** The closest conceptual precedent is
Ocko–Yoshida [1107.2697](https://arxiv.org/abs/1107.2697), including
their finite-group appendix. Nonperturbative mobile gadget particles,
an exact ground-space correspondence and a constant gap for the toric
code are precedents. Their explicit scope is toric code and quantum
doubles of groups. König [0901.1333](https://arxiv.org/abs/0901.1333)
already uses counters in perturbative product gadgets; Brell–Flammia–
Bartlett–Doherty [1011.1942](https://arxiv.org/abs/1011.1942) obtain
group doubles perturbatively. Brell–Bartlett–Doherty
[1407.4829](https://arxiv.org/abs/1407.4829), Thms. 6–8, address
two-body parents for a broad class of PEPS including string-net
applications. Their conclusions about finite-order effective parents
and higher-order phases are particularly relevant. They do not supply
the finite-strength microscopic kernel or the all-sector bound here.
The two-body colour-code hits in the searches cover different orders.
Search strength: direct keyword queries and two forward-citation
searches, plus comparison to the program's existing audits; weaker
for a generic encoding never mentioning topological order in its
abstract.

**D16: counter and gap.** Nagaj
[1002.0420](https://arxiv.org/abs/1002.0420) already achieves
two-local Hamiltonian computation without strong penalties in an
initialized sector. Bausch–Crosson
[1609.08571](https://arxiv.org/abs/1609.08571) analyse weighted
history states; Caha–Landau–Nagaj
[1712.07395](https://arxiv.org/abs/1712.07395) include a two-local
single-pulse selection result. See also the asynchronous clocks of
Breuckmann–Terhal [1311.6101](https://arxiv.org/abs/1311.6101) and
the domain-wall gadgets of Headley–Chancellor
[2506.05323](https://arxiv.org/abs/2506.05323).
Pulse and domain-wall clocks, charge penalties and position-biased
walks are not new. The bounded windows here interpolate between a
vacancy pulse and a wall by a signed local number identity. This gives
the original walk **exactly** on the intended sector, with integer
charges also on all other occupations. I found no direct match in a
modest clock search. I am not claiming priority for this counter by
itself. In particular [A23](../A/FLAGSHIP_A23.md) already supplies
the exclusion geometry, phase choice, neighbourhood comparison,
readout technique and Eq. (9); none of those is a D innovation.

**D17: real pair projectors.** Two-site positive propagation in small
dimensions already occurs in Rudolph–Gharibian–Nagaj
[2401.02368](https://arxiv.org/abs/2401.02368). QSAT hardness and
soundness bounds for a single computational history do not imply a
gapped topological parent on an interacting array. The specific fork
is [A32](../A/MODEL.md), the wall and equal-strength normalization
are [A64/A70](../A/FLAGSHIP_A23.md). The D result uses the more
general controlled-unitary fork to replace 40 ternary shifts with
shorter pairs of cycles, obtaining an H3 instance with only ten
irrational terms. I found no such H3 parent in the general and
frustration-free searches. This is a second implementation of the
same contribution, not a new QSAT primitive or a second exotic order.

## Search record

All queries are in [scripts/search.py](scripts/search.py), which
invokes the CLI of [lit.py](../tools/lit.py) in process, preserving
its cache, delays and backoff. Reproduce one batch at a time using
the environment and timing command from FLAGSHIP_D §6 with
`scripts/search.py N` for \(N=0,\ldots,9\). I retained the pre-interruption
searches 0–4 and added 5–9. Logs include the exact strings; counts
are hits before deduplication, not unique papers read in full.

| Logs | Scope and outcome |
|---|---|
| [0](results/search0.log), [2](results/search2.log) | INSPIRE Haagerup titles (24), narrow abstract queries (empty), three Crossref keyword sets (50 each, mostly noisy) |
| [1](results/search1.log), [5](results/search5.log), [8](results/search8.log) | Ten arXiv keyword searches with Haagerup/lattice, string-net and string net, two-body/two-local, nonperturbative gadgets, parent Hamiltonians, circuit-to-Hamiltonian, history states, pulse and wall clocks; 23 hits including repeats |
| [3](results/search3.log) | Forward citations of 1107.2697 and 1407.4829 from Semantic Scholar and INSPIRE (22 and 7). The lists are manifestly limited in coverage. |
| [4](results/search4.log), [6](results/search6.log), [7](results/search7.log) | 15 arXiv abstract lookups: mobile counters, PEPS parents, QSAT, H3 lattice and category work, preparation circuits and clocks |
| [9](results/search9.log) | Two more arXiv queries on frustration-free topological pairs and low-dimensional QSAT (2 hits each), plus two abstracts including pulse tuning. The quantum Hall and circuit-depth hits do not give this ququart H3 construction. |

I also consulted the internal [A comparison](../A/NOVELTY_A23.md)
and [B comparison](../B/NOVELTY.md) for pinpoint references. These
are related program work, not independent confirmation. The present
search is primarily by titles, abstracts and citation trails, not
an exhaustive full-text audit. Empty, rejected or failed searches
give no evidence of absence. An earlier universal construction
implying this result under another description would narrow the
priority claim even if it never explicitly named Haagerup.

## Round 2 · Locality reduction and half E6

**Scope of the candidate contribution.** I found no earlier result
in this search giving the following conjunction for every unitary
fusion category. It would have to give a finite-range, static
Hamiltonian with term support at most two and site dimension at
most four, an exact ground space related by bounded-depth local
dressing with a fixed clock state, and a positive microscopic gap
bound independent of the number of faces. [D22](THEOREM_COMPILER.md)
provides the grouped theorem, D24 the individual-projector variant.
[D30](THEOREM_COMPILER.md) §10 isolates the wider bounded-overlap
frustration-free projector reduction, even for noncommuting checks.
The gap scale depends on the fixed local program, the overlap
bound and the source gap. It can be very small. These claims are
subject to independent review. A general theorem under another
description remains the principal priority risk.

### General results checked against D18, D20, D22, D24 and D30

* [Ocko–Yoshida, 1107.2697](https://arxiv.org/abs/1107.2697)
  is the closest exact topological construction I found. It
  precedes us on mobile particles, a local unitary ground-state
  correspondence, a volume-independent toric-code gap and
  two-body topological gadgets. Its stated scope is toric code
  and group quantum doubles, with the latter in the supplement.
  It uses specially matched interactions cancelling conflicts.
  Its localized excitation results are stronger in another
  direction. D30 needs only a bounded intersection graph and
  a prior projector gap, and does not aim to localize excitations.
* [König, 0901.1333](https://arxiv.org/abs/0901.1333), Thm. 1,
  the several-clock discussion and §§5.1–5.2, gives hopping
  products and overlapping clocks for quantum doubles. The
  interaction emerges in perturbation theory. Clock exclusion
  and the ordered product idea are precedents.
  [Brell–Bartlett–Doherty, 1407.4829](https://arxiv.org/abs/1407.4829),
  Thms. 6–8, is especially close in breadth. Its isometric
  quasi-injective PEPS construction gives a gapped effective
  parent at finite order and a phase result to higher orders
  under further hypotheses. The finite-coupling microscopic
  kernel and wrong-sector gap of D22 are additional requirements.
* [Caha–Landau–Nagaj, 1712.07395](https://arxiv.org/abs/1712.07395),
  Thms. 2,4, supplies idling and a two-local pulse-selection
  analysis. [Bausch–Crosson, 1609.08571](https://arxiv.org/abs/1609.08571)
  treats weighted circuit histories. [Nagaj, 0908.4219](https://arxiv.org/abs/0908.4219)
  already has constant-norm pair-projector Hamiltonian computation
  using railroad switches. [Rudolph–Gharibian–Nagaj, 2401.02368](https://arxiv.org/abs/2401.02368)
  Thms. 1.1–1.4 give low-dimensional QSAT, including \((3,4)\)
  and an inverse-circuit-length-squared soundness estimate for the
  direct construction. Their black-box reduction accesses an
  encoded line from either side, with the large local dimension
  discussed after Thm. 1.4. D24 cannot claim the first exact
  history-state propagation, small-site QSAT, or positive pair
  gadget. The issue here is compatibility of **many** overlapping
  local tests and a gap independent of their number.
* [Cubitt–Montanaro–Piddock, 1701.05182](https://arxiv.org/abs/1701.05182)
  distinguishes perfect simulation of a full encoded Hamiltonian
  below a cutoff (Def. 20) from the error-parameter simulation
  of Def. 23 used for universality (Def. 26 and §§8–9).
  Universality at arbitrary requested accuracy does not imply
  exact equality of kernels at fixed strength. Conversely our
  kernel theorem supplies no equality of the encoded excited
  Hamiltonian as required by Def. 20. The clock can be correlated
  and the local dressing substantial.
* [Aharonov–Zhou, 1804.11084](https://arxiv.org/abs/1804.11084)
  is a particularly relevant forward-citation hit. It explicitly
  studies simulation of the ground space and gap. Thm. 1 rules
  out general constant-strength degree reduction under its
  coherence/faithfulness hypotheses. Thms. 2–3 use size- and
  accuracy-dependent resources, including phase estimation and
  history encoding. D30 starts with **bounded degree**, reduces
  support and local dimension, and accepts a fixed depth local
  dressing with a definite auxiliary state. It affords no degree
  reduction from arbitrary incidence. Likewise [Harley et al.,
  2306.13739](https://arxiv.org/abs/2306.13739), Defs. 14–15 and
  Thm. 26, address a gadget approximating a target interaction
  and composable with extra interactions, with an energy cost
  diverging as an allowed dressing tends to identity. D30 assumes
  a common zero and a known gap for the chosen input list, with
  no claim about additive spectator Hamiltonians or a near-identity
  embedding.
* [Biamonte, 0801.3800](https://arxiv.org/abs/0801.3800), found
  through König, has a nonperturbative conversion for spin
  interactions sharing a basis, in particular Ising terms.
  Commutation of net projectors does not give local spin axes
  diagonalizing all of them. D30 even allows noncommutation.
  [2310.07054](https://arxiv.org/abs/2310.07054) addresses
  dynamical equivalence in the same Hilbert space.
  [2308.13277](https://arxiv.org/abs/2308.13277) treats approximate
  2D LDPC Hamiltonian simulation using polynomial penalties.
  [1811.00277](https://arxiv.org/abs/1811.00277) obtains approximate
  codes with 10-local spacetime projectors.
  [1810.06528](https://arxiv.org/abs/1810.06528) concerns critical
  sequences in general computation-to-history constructions.
  The present local programs have fixed length as the volume
  grows. There is no uniform-gap claim for lengthening computations.

**Attribution and search strength.** These comparisons use relevant
full-text sections of the six requested works and the two simulation
bounds, plus title/abstract and forward-citation screening. The
[internal A23](../A/FLAGSHIP_A23.md) contribution includes the
reservation scheme, frame quadrature, conditional variance method,
Eq. (9), fork and wall. D18 uses ordered orthogonal subfailures
within a face so that the terminal test need only act correctly on
the legal image. D20 uses standard two-level rotations, dilation
and reversible control. No priority is asserted for those elementary
ingredients. The substantive claim for D18/D20/D22/D24 is their use
in the arbitrary-category construction. For D30 the substantive
point is an explicit gap and dressing theorem for a network of
bounded-overlap projector tests. Coverage is moderate for published
Hamiltonian reductions and limited for complexity work with different
terminology.

### Instance and shorter programs

**D28 and D31.** The fusion data are [Hagge–Hong,
0704.0208](https://arxiv.org/abs/0704.0208) and the explicit unitary
normalization of [Hong, 0907.2204](https://arxiv.org/abs/0907.2204)
§4.3. Hong §5 gives the honeycomb model for unitary spherical
categories with the stated pivotal convention, including multiplicity
labels at vertices. [Hong–Rowell–Wang, 0710.5761](https://arxiv.org/abs/0710.5761)
§2.1 already computes the centre. The original net and the
category are prior art. [Kirillov, 1106.6033](https://arxiv.org/abs/1106.6033)
provides the disk and centre identifications. [1004.1737](https://arxiv.org/abs/1004.1737)
warns about naive isotropic conventions and unimodality.
[Hahn–Wolf, 2004.07045](https://arxiv.org/abs/2004.07045) handles
generalized oriented nets without tetrahedral symmetry. Our proof
specifies the pivotal rotations on ordered vertex spaces and tests
a nontrivial matrix rotation in a concrete circuit.

[Green et al., 2305.14068](https://arxiv.org/abs/2305.14068) §2
and [Bols–Kjær, 2511.21521](https://arxiv.org/abs/2511.21521)
§2 give very close **exact** square-lattice precedents for an
arbitrary unitary category. Their four-leg vertex space
\(\bigoplus_{a,b,c,d}{\rm Hom}(a b,c d)\) has dimension
\(\sum_e(\sum_{a,b}N_{ab}^e)^2\), hence \(3^2+3^2+6^2=54\)
for \(\mathcal E\) and 783 for H3. The elementary plaquette
acts around a square. [Liu–Zhao, 2608.21109](https://arxiv.org/abs/2608.21109)
§2 similarly starts with direct sums of invariant spaces. These
precedents strongly limit novelty for a general categorical
Hamiltonian or sector classification. D28's narrower claim is the
explicit pair implementation at site dimension at most four,
including the exact physical readout and all-sector bound. D31's
three successive guard predicates and phase storage are optimizations
of the same instance. Search strength is good for identifying the
categorical sources, moderate for string-net papers, weaker for
unpublished circuit optimizations.

**D25.** The rank-three two-row approach and control-dependent
fork are due to [A73](../A/FLAGSHIP_A23.md). The particular
Fourier table, the simultaneous unitary arms and the resulting
H3 packing are the addition here. [Headley–Chancellor,
2506.05323](https://arxiv.org/abs/2506.05323) uses topological
defect sectors to mediate nonperturbative flips. The railroad-switch,
pulse and pair-projector works above also predate D25. I found no
direct H3 implementation matching [MODEL §7](MODEL.md). This is
a limited application-specific audit, weak as a search for abstract
ternary gate identities. I make no independent priority claim for
the two-row form.

### Round-two search record

All four scripts execute the supplied **../tools/lit.py** CLI in
process to share its limiter and disk cache. Run from D using
the environment and timing command in FLAGSHIP_D2 §4 with the
script and one numbered argument where indicated. Each log contains
the queries. Counts refer to returned records, including repeats,
and are not counts of works read in full.

| Driver | Logs and coverage |
|---|---|
| [lit_round2.py](scripts/lit_round2.py) 0–2 | [Category sources](results/r2/lit0.log), [six requested abstracts](results/r2/lit1.log), [arXiv circuit, code, string-net and simulator terms](results/r2/lit2.log) with 0, 4, 9, 0 records |
| Same, 3–5 | [Forward citations](results/r2/lit3.log) of 2401.02368, 1712.07395, 0901.1333 with 10, 50, 15 records. [1701.05182 and a keyword search](results/r2/lit4.log) yielded 171 and 3. [History gaps, reductions and exact pairs](results/r2/lit5.log) yielded 5, 1, 17. Round-one [search3](results/search3.log) covers 1107.2697 and 1407.4829. |
| [lit_more.py](scripts/lit_more.py) 0–2 | [Nine abstract checks](results/r2/follow0.log), [arXiv](results/r2/follow1.log) including the gap-simulation terminology and **two failed queries**, [citations](results/r2/follow2.log) of 1804.11084, 0907.2204 and 2506.05323 with 22, 24, 5 records |
| [lit_final.py](scripts/lit_final.py) 0–3 | [Five follow-ups](results/r2/last0.log), [INSPIRE](results/r2/last1.log) with four empty responses, [frustration-free gadget searches](results/r2/last2.log), [Levin–Wen and multiplicities](results/r2/last3.log) with six hits in the successful focused search |
| [lit_extra.py](scripts/lit_extra.py) | [Conversion, simulation and history terms with abstracts](results/r2/extra.log), 2, 1, 2, 1 records |

The two arXiv failures in follow1 received no evidentiary weight.
A revised Levin–Wen query did succeed. Empty results and irrelevant
hits, including an unrelated arXiv ID in lit0, carry no negative
evidence. The early more0–2 logs are a corrected driver syntax
error. Full texts used here are in litcache/r2 or in A's read-only
reference folder. Search coverage and the independent priority
decision remain distinct.

**D32 orientation follow-up.** Kirillov §1, eqs. (1.2)–(1.6),
and §2, the unimodality warning in 1004.1737, and the oriented
string-net work above already explain the importance of duals,
pivotal rotations and vertex conventions. D32 is an explicit
implementation and adverse test for this compiler. The audit here
is by directly relevant categorical sources, with no priority
claim for the signed cup identity or for a nontrivial pivotal
correction in string-nets generally.

## Round 3 · Izumi near-groups and costs of the exclusion walk

**Scope of priority.** D39 and D40 are candidate **explicit microscopic
implementations** of known centres. Their mechanism uses A23 and D22.
Priority for the compiler itself remains a separate question. The
strongest specific results for comparison are the 20-channel reduction,
the physical Klein list with 21 data matrix occurrences outside
\(\mathbb Q(i)\), the site bounds under fixed architectural assumptions,
and the actual gap and level-count upper bounds for arbitrarily biased
exclusion clocks. I found no matching combination in the sources
checked. The literature search is targeted and incomplete.

### Category and circuit

**D33–35, D38 and D41.** [Evans–Gannon, 1208.1500](https://arxiv.org/abs/1208.1500)
Corollary 5, Proposition 6, Table 2, §§4.3–4.4,
and Izumi's *Structure of sectors II* as cited there supply the
category and half-braiding precedents. The frozen checkout already
has exact source choices for both groups, the full normal-gauge
Cuntz formulas and verifier tests. These inputs are known.
[Ostrik, Appendix A.4 of 1004.0665](https://arxiv.org/abs/1004.0665)
and the subsequent classification in Evans–Gannon force the
qualification for IX. [Gannon, math/0002044](https://arxiv.org/abs/math/0002044)
§§2–3 supplies the affine simple-current lists and level counts
for D41. Excluding full affine products in the Klein case is a
short application of these data. It says nothing about arbitrary
quantum subgroups. Recent category results found through Crossref
include [Rowell–Solomon–Zhang](https://doi.org/10.1090/conm/813/16286)
on modifications of near-group centres and
[Yu–Zhang](https://doi.org/10.1007/s10468-025-10370-5) on modular
data. I checked the former's abstract and the latter's bibliographic
record. No claim of priority for identifying a centre, classifying
exotic categories or correcting pivotal charts is made.

**D36–37.** Character orthogonality and the special convolution
are already present in the source equations. Fourier diagonalization
of a group convolution, two-state dilations, swaps of paired
eigenspaces and local frame changes are standard. The proposed
specialization is (1) of [FLAGSHIP_D3](FLAGSHIP_D3.md) realized
by one shared group-to-constant-mode reflection with explicit
packing and unpacking, and an inverse physical frame on just the
irrational target after the relevant step. Compare the frame
choices of [A44](../A/FLAGSHIP_A23.md) and D28, and the older
tadpole circuits of [König–Reichardt–Vidal](https://arxiv.org/abs/0806.4583).
The search for identical individual gate optimizations was weak.
There is no general optimality claim for the factorization or for
the number 21.

**D39–40.** The generalized nets of
[Hong](https://arxiv.org/abs/0907.2204),
[Hahn–Wolf](https://arxiv.org/abs/2004.07045),
[Green et al.](https://arxiv.org/abs/2305.14068) and the
references in the round-two audit already apply to broad category
classes. A generic four-valent invariant vertex in the convention
discussed above has dimension \(n(n+1)^2+(3n)^2\) for these
near-groups, 129 and 244 respectively. Exact logical net
realisations are therefore not the novelty issue. The closest
locality comparisons identified in rounds one and two are
[Ocko–Yoshida](https://arxiv.org/abs/1107.2697) on nonperturbative
gadgets, [Brell–Bartlett–Doherty](https://arxiv.org/abs/1407.4829)
on PEPS parents and the circuit and QSAT papers audited for D22.
A23's independent pulse method and D22 already predict existence
once the unitary inputs are supplied. The check here asks for
literal pairs at dimension at most four, complete multiplicity
transport and an all-sector gap for each list. The comparison
is moderate for known general mechanisms and limited for recent
category-specific hardware papers.

### Cost bounds

**D42–43.** Compare the field exclusion in A23 §7 and the
ground-space and Schrieffer–Wolff arguments of [B63–65](../B/CARDS.md).
D42 is only a local two-entry test in the specified coordinates.
The method of multiplying operator Schmidt rank bounds appears in
[Nielsen et al., quant-ph/0208077](https://arxiv.org/abs/quant-ph/0208077),
§III. [A72](../A/FLAGSHIP_A23.md) already proves a different
restricted gate-count minimum by enumeration. D43 adds an
admissible-submatrix argument and the actual rank and site counts
for these two sequential programs. Lower bounds outside this
restricted architecture were not established. Comparison is
strong for the basic method, weak for exhaustive circuit
synthesis literature.

**D44–46.** [Kirillov](https://arxiv.org/abs/1106.6033) gives the
punctured string-net space and adjunction used here.
[Ritz-Zwilling, Fuchs, Simon and Vidal, 2309.00343](https://arxiv.org/abs/2309.00343),
§IV, especially (17), already count logical fluxon degeneracies,
including internal multiplicities. [A67 and A69](../A/FLAGSHIP_A23.md)
already use resistance profiles with one or two clocks and a
one-puncture torus to upper bound the microscopic gap for Fibonacci.
These are direct precursors of (15). [Bausch–Crosson, 1609.08571](https://arxiv.org/abs/1609.08571)
Thm. 8 bounds the product of a tridiagonal gap and the smaller
endpoint probability. [González-Guillén–Cubitt, 1810.06528](https://arxiv.org/abs/1810.06528)
Thm. 7 obtains families of circuits with a closing gap under their
normalization and history-amplitude assumptions, and also considers
large low-energy subspaces. [Caha–Landau–Nagaj](https://arxiv.org/abs/1712.07395)
already analyze bias and idling. Inverse-square scaling and the
general use of a slowly varying clock trial are established ideas.

The narrower distinction in [ECONOMY §§3–5](ECONOMY.md) is a
per-instance ceiling on the **actual** gap using the packing
inequality of overlapping face clocks. This requires no lower
endpoint probability and holds for arbitrary positive compatible
biases with bounded incoming diagonals. The many-face extension
uses simultaneous exact failure spaces and an elementary symmetric
polynomial estimate, giving level counts indexed by the logical
multiplicities. The padded-tail example limits the definition of
distance. No priority is asserted for geometric convolution or
for an unqualified obstruction to clock simulations. The search
is reasonably strong on the cited clock results and logical fluxon
counts and limited on related Markov-chain bounds.

### Search record and failures

* [Crossref driver](scripts/cross_r3.py) with arguments 0 through
  6 returned 32 title and DOI entries per search, including many
  repeats and unrelated results. [Log](results/r3/cross.log).
  Keywords include both near-group papers and quantum groups,
  string-net Hamiltonians, multiplicity recoupling, history-state
  gaps and two-body gadgets.
* [INSPIRE driver](scripts/inspire_r3.py) with arguments 0 through
  5 returned 3, 0, 0, 12, 0 and 3 records, respectively.
  [Log](results/r3/inspire.log). These title and abstract searches
  recovered the logical degeneracy and history-state references.
* The direct [arXiv query driver](scripts/lit_r3.py) met HTTP 429
  on all nine queries in [batch 0](results/r3/lit0.log) and
  [batches 1–2](results/r3/lit12.log). The unauthenticated OpenAlex
  quota was also exhausted. Neither failures nor empty results
  support a negative priority inference. I used the successful
  databases above, the earlier [clock and pair search](results/r2/lit5.log),
  and direct arXiv PDF retrieval. Round-three cached texts include
  [Evans–Gannon](litcache/r3/EG.pdf), [Ostrik appendix](litcache/r3/CMS.pdf),
  [Gannon](litcache/r3/gannon.pdf), [Nielsen et al.](litcache/r3/strength.pdf),
  [fluxons](litcache/r3/flux.pdf), [Bausch–Crosson](litcache/r3/1609.08571.pdf)
  and [history-state criticality](litcache/r3/1810.06528.pdf).
  Coverage of these papers was by the relevant sections. I did not
  read all metadata hits in full. The independent novelty audit
  remains separate.

## Round 4 · Gapped ends and walls

**Priority assessment.** The strongest candidate is the specific
[D53, D54 and D61 array](FLAGSHIP_D4.md) on the D14 bulk. It uses one shared
\(\mathbb Z_3\) row with 24 sites and 98 addressed pairs per repeat,
or 9–18 sites at an end. The added matrices have Gaussian rational
entries. The claim includes exact sector-resolved transmission,
a full tensor product with site dimension at most four, and a gap
bound independent of circumference, height and the number of
well-separated rows. I did not find these features together in
the papers screened. Two choices with identical transmission give
inequivalent bimodules whose four products split the same way.
The group restriction, the condensates and the transmission
matrix itself have direct precedents. D55 is primarily a generality and
verification result. Its cost makes it a poor candidate for an
experimental proposal. Independent priority review is open.

### Boundary and wall Hamiltonians

* [Kitaev–Kong](https://arxiv.org/abs/1104.5047) §§4–5, especially
  (15)–(16) and (31)–(32), already furnish the module and bimodule
  prescription, folding, and central actions. [Hu–Luo–Pankovich–Wan–Wu](https://arxiv.org/abs/1706.03329)
  give Frobenius-algebra boundaries, cylinders and excitations.
  Around (95)–(100) they explicitly identify the two Fibonacci
  presentations. See also [1706.00650](https://arxiv.org/abs/1706.00650)
  and [2201.04072](https://arxiv.org/abs/2201.04072) for boundary
  and junction Hamiltonians. D48–49 use these facts. D54 supplies
  physical pair terms for two *inequivalent* Haagerup rims.
* [Chen–Wang–Zhao–Hu–Wan](https://arxiv.org/abs/2502.07664)
  §3.2, (3.15) and (3.18), is a particularly close antecedent to
  D53/D55. They glue tailed string-nets by paired algebras and
  write the vertex and plaquette projections on the wall, including
  the simultaneous actions from both banks. [Zhao et al.](https://arxiv.org/abs/2209.12750)
  already solve a doubled-Ising/toric-code interface. The generic
  construction of [Christian–Green–Huston–Penneys](https://arxiv.org/abs/2303.04711)
  explicitly allows a spatially varying condensation parameter.
  See also [Lin–Burnell](https://arxiv.org/abs/2303.07291) and
  [Zhao–Wan](https://arxiv.org/abs/2409.05852). These works
  substantially cover the logical physics of a condensation
  interface. Their plaquette or extended-net interactions do not
  supply the small-spin pair terms and full gap estimate claimed
  here. There is no claim to the first shared action or exact wall.
* [Lootens et al.](https://arxiv.org/abs/2008.11187) give coupled
  associativity identities for domain-wall tensor networks and
  matrix product operator intertwiners. [2112.12757](https://arxiv.org/abs/2112.12757)
  gives a constant-depth unitary between Morita-equivalent string-net
  states, including a depth-three honeycomb circuit near (40).
  [2112.09091](https://arxiv.org/abs/2112.09091) §III.H applies
  the module-graph method to Haagerup chains. A logical circuit
  mapping ground states does not directly specify a static two-body
  Hamiltonian in its own physical spins.
* For non-invertible **lattice** defects, [Hofmeier–Pimenta–Cao](https://arxiv.org/abs/2605.12601)
  explicitly realize gauging interfaces and their motion on a
  common unconstrained Hilbert space for \(\mathbb Z_2\) examples in
  \(2+1\) and \(3+1\) dimensions. [Mana et al.](https://arxiv.org/abs/2402.09520)
  treat Kennedy–Tasaki transformations beyond one dimension.
  [Bhardwaj et al.](https://arxiv.org/abs/2405.05964) give lattice
  phases and transitions with non-invertible symmetries, including
  anyonic chains. Compare [Liu](https://arxiv.org/abs/2604.27363)
  on layered gauging. D53 is a stationary transmitting row in a
  non-weakly-integral doubled order. We have no interface movement
  operator on physical spins.

Coverage for D53–55 is strongest for these logical constructions and
their explicit Hamiltonian terms. It is more limited for all possible
defect realizations in spin systems and for searches using other names
for a locality reduction.

### Haagerup data, transmission and annuli

**D47, D50–51, D58.** [Grossman–Snyder](https://arxiv.org/abs/1102.2631),
Lemmas 3.13, 3.14 and 3.18, Definition 3.19, settle which algebra to
use. [Huang–Lin](https://arxiv.org/abs/2007.00670) §5.2 give the
transparent symbols. Their [Haagerup TFT](https://arxiv.org/abs/2102.05664)
§8 explicitly gives the \(\mathbb Z_3\) gauging exchange of H2 and H3.
See also [B's identification](../B/FLAGSHIP_H3.md). The Morita
equivalence, the subgroups and the two diagonal inputs are known.
D51 contributes a reproducible basis and a checked mixed table with
all multiplicities, including its precise match with B. I checked
the relevant orbit and algebra results and searched for explicit
mixed tensors. I have not made an exhaustive comparison of gauges
in subfactor data repositories. No priority is asserted for the
existence of these associators.

**D53–54, D56–58.** A direct match is [Bottini–Schäfer-Nameki](https://arxiv.org/abs/2410.19040)
(6), Supplement (S56), (S58)–(S59) and (S84)–(S98). In particular
(S56) gives the entire folded \(Z(\mathcal H_3)\) to
\(Z({\rm Vec}_{\mathbb Z_3})\) algebra. Reversing the pointed twist
on unfolding gives exactly our \(R\), including the two dyon
pairs. They also find a doubled electric boundary and the two-
and six-vacuum phases of a restricted chain. This rules out a
priority claim for those channels. [Evans–Gannon](https://arxiv.org/abs/1006.1326)
§2.2 (2.4) already exhibit the exact rank-five \(R R^t\) as
a Haagerup modular invariant via an intermediate subgroup subfactor.
Its quadratic relation and the powers of two follow by elementary
composition. D53 derives that particular gluing from one dynamical
row in the pair model. Direct character projections on all four
mixed cylinders check the identification independently of the
factorization.

[Lan–Wang–Wen](https://arxiv.org/abs/1408.6514) (1)–(3) and the
ground-state degeneracy rules already employ transmission matrices
and contraction. [Huston–Burnell–Jones–Penneys](https://arxiv.org/abs/2208.14018)
Theorem III.22 treats summands of parallel walls with the required
algebra data. [Kawahigashi](https://arxiv.org/abs/1504.01088)
explains why modular matrix tests alone are insufficient. We derive
the channel spaces, distinguish bare counts from labelled matrices
and make no claim that \(W^2=2W\) proves an equivalence of defect
categories. [Kirillov](https://arxiv.org/abs/1106.6033) supplies
the spine and induction arguments. [Gannon–Schopieray–Yadav](https://arxiv.org/abs/2609.25185)
§5.1 and Theorem 5.1 give the restriction and modular data.
Compare [Ritz-Zwilling et al.](https://arxiv.org/abs/2309.00343)
(43) and [Mäurer–Thiel–Vercleyen](https://arxiv.org/abs/2601.20012)
for the centre. The native transposition is forced by these data
and the mixed bimodule. Coverage is strong for the particular
branching claim because (S56) exhibits it explicitly.

**D61–63.** The general phenomenon of inequivalent walls with one
transmission matrix is known. [Lan–Wang–Wen](https://arxiv.org/abs/1408.6514)
p. 2 explicitly warn of it, citing [Davydov](https://arxiv.org/abs/1312.7466).
[Kawahigashi](https://arxiv.org/abs/1504.01088) at the end of §3
separates this issue from nonexistence of an algebra for a proposed
matrix. [Barter–Bridgeman–Jones](https://arxiv.org/abs/1806.01279)
Propositions 10–11 and the \({\rm Vec}_{\mathbb Z/p}\) examples give
the relative tensor product method and the pointed walls inserted
here. [Huston et al.](https://arxiv.org/abs/2208.14018) give the
general decomposition theory. A particularly useful comparison is
[Xu–Yang](https://arxiv.org/abs/2403.19779) §4 and Remark 4.9.
They discuss the intermediate \(Z({\rm Vec}_{\mathbb Z_3})\) inside
the \(S_3\) double, where two different inner gluings can induce
the very same wall. One cannot conclude distinctness simply by
inserting the inversion. In H3 the two-sided action on the three
simples selected by \(\rho\) separates the walls, and restriction of
the regular bimodule to the pointed category proves the two different
summands in the square. This also explains how the same multiplicity
formula (2.4) can coexist with different gluings.

The narrow priority candidate is the explicit pair of H3 spin
rows with this distinction, the four-coefficient change inside a
row together with the upper-bank control change, a marked-word
test and a common gap certificate. The relative product rule is a
short consequence of known methods once the bimodules are identified.
I checked these comparative examples and the Haagerup classification
papers, and specifically searched for Brauer–Picard rings, Haagerup
modular invariants, and defect composition. Coverage is good for
the stated antecedents and limited for all computations of
non-invertible bimodules in subfactor or conformal-field-theory
literature. No priority claim for the abstract distinction is needed.

### Pair locality and cost

**D53–55.** I adopt the round-two independent audit's narrower
interpretation of D30. [Ocko–Yoshida](https://arxiv.org/abs/1107.2697)
App. C includes group doubles. [Rudolph–Gharibian–Nagaj](https://arxiv.org/abs/2401.02368)
Lemma 6.3 preserves a nullspace for an already pair-local line
with a norm-dependent bound. [Bafna et al.](https://arxiv.org/abs/2610.04952)
Theorem 1.2 permits nonzero ground energy. [Green et al.](https://arxiv.org/abs/2305.14068)
§2.2 give four-site plaquettes, including half E6 with 54-state
vertices. D28 is known under that broad few-body criterion. An
additional Crossref hit on [non-perturbative topological gadgets](https://doi.org/10.1088/2058-9565/ae6fe2)
uses defect parity in spin chains for many-body coupling, according
to the abstract. It does not establish the result here.

The D30 contribution retained for this comparison is preservation
of the exact kernel with a volume-independent gap for bounded-overlap
local tests. Applying it to the known module projectors is a short
corollary. The main additional work is the economical shared row,
the six checked contact templates, the full mixed input, and the
gap argument with different path lengths and missing incidences.
[A23](../A/FLAGSHIP_A23.md) supplies the exclusion and quadrature
method. These are grouped positive terms. The signed pair pieces
need not be individually frustration-free. Search strength here
includes the earlier pair-locality audit and the fresh targeted
search, with limited coverage of other exact simulation methods.

**D59–60.** The variational double commutator and inverse-square
scaling have substantial precedents. Compare the earlier D44–46
discussion, [Bausch–Crosson](https://arxiv.org/abs/1609.08571)
Theorem 8 on tridiagonal histories and endpoint probabilities,
[González-Guillén–Cubitt](https://arxiv.org/abs/1810.06528)
Theorem 7 on sequences of history-state Hamiltonians, and the
clock analyses [1712.07395](https://arxiv.org/abs/1712.07395),
[1910.01481](https://arxiv.org/abs/1910.01481) and
[2602.14379](https://arxiv.org/abs/2602.14379).
The claim to test is the word-distance restriction on **every**
pair parent of the specified code and the explicit constants,
including arbitrary-bias extensions when a terminal test can be
opened. The normalization is on the combined transition block.
The bounds allow illegal-sector coupling and arbitrary regrouping.
They do not bound the site cost of other encodings. Coverage is
targeted for history clocks and limited for general variational
inequalities and Markov-chain comparison.

### Round-four search record

I ran the prescribed python ../tools/lit.py under the project
interpreter. The [URL cache](litcache/index.tsv) and
[logs](results/r4/) retain the results. Query 0 used INSPIRE
titles for string-net or Levin–Wen with boundary, boundaries,
domain wall or defect. The remaining queries are reproduced in
[1–10](scripts/lit_d4.zsh), [11–21](scripts/lit_more_d4.zsh),
[22–31](scripts/lit_deep_d4.zsh), [32–38](scripts/lit_topics_d4.zsh)
and [39–45](scripts/lit_walls_d4.zsh).
The 41 successful responses returned 843 records counting repeats,
334 from INSPIRE and 509 from Crossref. Several INSPIRE abstract
searches returned zero. Four OpenAlex requests and one arXiv API
request exhausted retries. Empty responses and failures carry no
evidentiary weight.

I screened titles and selected abstracts and consulted relevant
sections of the closest papers. [Direct retrieval](scripts/papers_d4.py)
cached [42 PDFs and extracted texts](litcache/r4/) in addition
to earlier rounds' files. See [batch 1](results/r4/papers.log),
[2](results/r4/papers2.log), [3](results/r4/papers3.log) and
[4](results/r4/papers4.log). Retrieval of 2408.17311 failed.
This is a targeted prior-art check. The record count includes
unrelated hits and does not count papers read in full.
