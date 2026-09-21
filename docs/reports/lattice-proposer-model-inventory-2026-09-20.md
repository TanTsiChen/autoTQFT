# Lattice proposer model inventory and construction paradigms

Reviewed: 2026-09-20. Repository baseline: published main `909131bb`.

## Purpose and evidence boundary

This report inventories the lattice models and construction ideas documented
by actual lattice proposer episodes through this baseline. It answers what
was proposed, why it was proposed, how far it progressed, and what the work
demonstrates about autonomous construction research.

The scientific objective remains to develop microscopic candidates whose
low-energy physics realizes a qualified category/TQFT target, then assess them
with inspectable finite-size evidence. A candidate may support the intended
target, suggest another theory, encounter counterevidence, or remain unresolved.
Known categories and known models are useful controls; discovering a new
category, new Hamiltonian, new phase, and new construction framework are
different achievements.

The review reads the retained reports and spot-checks original source formulas,
mechanical models and submission records. In particular, the original kagome,
square-ququart, spin-orbital, decorated O(2), filtered S3 and filtered qubit
records distinguish research drafts from later selected candidates. A source
heading saying "unselected trial" can remain historically correct after the
unchanged bytes are submitted in a later revision; the later selection record
owns that change of disposition.

This is a qualitative inventory of documented construction lineages, not an
exhaustive raw-file census or a proposal-yield estimate. Repeated submissions,
geometry instances, parameter controls and feedback notes are not counted as
independent model discoveries. No new inference, numerical solve, mathematical
qualification or phase assessment was performed for this report.

Three outcomes must remain separate:

- **Research model:** a physical formula or encoded trial exists, but the
  lattice proposer has not necessarily selected it for candidate evaluation.
- **Submitted candidate:** an explicit proposal revision binds the physical
  definition and source. This is not phase acceptance.
- **Physical evidence:** calculations or scoped arguments concern that exact
  Hamiltonian, with their original assumptions, sectors and precision.

These labels describe the records; they introduce no new lifecycle contract.
General boson, fermion and qudit tensor-product models remain eligible.
Neither exact solvability nor an analytic TQFT proof is required for submission.

## Submitted candidates at a glance

The rows group related models by construction lineage. They do not assert
that all members have equal evidence or are in the same phase.

| Lineage | Physical model | Target motivation | Recorded progress |
| --- | --- | --- | --- |
| Toric code and weak-field deformations | Square-edge qubits, four-X stars and four-Z faces, with separate weak-field candidates | Known nonchiral pointed V4 target | Actual recalled-model submissions and finite numerical controls; weak-field splitting remains distinct from an exterior gap. |
| Anisotropic honeycomb spin models | XX/YY/ZZ bonds with a small longitudinal field; another candidate adds XX+YY exchange on strong ZZ bonds | Effective toric-code physics in a dimer regime | Submitted models, source checks and feedback; no complete target identification for the deformations. |
| Mediator constructions | Data and auxiliary qubits with three-body couplings, or two-body interactions plus compensation | Generate effective star/face interactions | Three gadget forms in one six-session cohort; selected local expansions checked, bulk effective control unresolved. |
| Filtered defect dynamics | Square-edge qubits with electric/magnetic defect hopping and positive defect-density interactions | Preserve a known topological vacuum while modifying excitations | Submitted model, scoped kernel and gap arguments; full microscopic excitation-category reconstruction remains separate. |
| Double-semion-type completion | Honeycomb edge qubits, vertex Z constraints and phase-dressed face flips | Pointed target with twists `(1,i,-i,1)` | Submitted model; later reviewed all-size kernel and gap arguments for its declared torus family; microscopic ribbon correspondence unresolved. |
| Square-ququart path models | One four-state factor per square cell, Clifford/Pauli path interactions and flux penalties | Same-chirality semion product and three-fermion targets | Distinct path-length versions submitted; a convention error corrected; physical projection and one finite reduced ED investigated. |
| Two-layer kagome chiral spin model | Two decoupled spin-1/2 layers, Heisenberg exchange and scalar chirality | Two negative-semion layers under a specified orientation | Submitted; source and conditional stacking checked; single-layer phase and handedness unresolved. |
| Decorated O(2) matter-gauge model | Physical fermions, unbounded boson links, link qubits and auxiliary vertex qubits | Inverse-gauging route to the selected six-object metaplectic target | Changed decorated model submitted; numerical study produced no spectrum because the required representation was unavailable. |
| Honeycomb spin-orbital model | Four states per vertex, spin-orbital bond and oriented three-site interactions | A1 level-2 non-Abelian category | Original model selected and studied by ED and DMRG; ground-space and TQFT identification remain unresolved. |
| Positive-filter S3 and Z2 models | Six-state or two-state edge factors, normalized weighted star projectors and flat-flux terms | D(S3) and toric-code-type targets | Both submitted; the recorded S3 study produced no spectrum, while the qubit study obtained limited non-exclusive finite-size support. |

## Construction mechanisms and actual findings

### 1. Toric code and weak-field deformations

The actual lattice proposer has authored the familiar source

```text
H = -J_A sum_v A_v - J_B sum_p B_p,
A_v = product of four incident X operators,
B_p = product of four boundary Z operators.
```

These episodes supplied category input without a candidate Hamiltonian. The
lattice proposer disclosed recalled toric-code knowledge; this is a genuine
runtime proposal, but not independent invention of the framework. A separate
candidate-focused allocation submitted a weak-field version.

The [received-chain calibration](fullchain-e2e-results-2026-09-11.md) measured
four lowest states and an exterior gap near four at unit couplings on 2x2,
2x3 and 3x2 tori, with a separate coupling control. These are finite known-model
checks. The [candidate-focused allocation](autonomous-construction-screening-results-2026-09-13.md)
and its retained weak-field follow-ups keep internal splitting, exterior gap,
local observations and incomplete two-dimensional scaling distinct.

The later [PR #53 E2E](numerical-resource-semantics-handoff-2026-09-19.md)
also selected a familiar toric-code Hamiltonian. It was a targeted constrained
integration regression, not a measurement of general autonomous phase discovery.

### 2. Honeycomb spins and a perturbative low-energy route

The [first actual authoring pilot](local-codex-auth-lattice-pilot-2026-09-08.md)
used ordinary spin factors, anisotropic XX/YY/ZZ bonds and a weak longitudinal
field. The later checked candidate retained `Jz=1`, `Jx=Jy=1/4` and
`hz=1/262144`. Its motivation was a strongly coupled dimer manifold and the
effective interactions inherited from the known honeycomb construction.

A different [open-session candidate](proposer-algebra-ablation-results-2026-09-09.md)
added `K(XX+YY)` to the strong ZZ dimers. A fixed-K argument generated unwanted
logical pair interactions at second order. The lattice proposer abandoned that
particular cancellation argument, then retained a trial with
`J=lambda Delta`, `K=eta lambda^2 Delta`, `lambda=1/10`, `eta=1/2`.

The [integrated study](integrated-research-episode-2026-09-09.md) and
[feedback continuation](lattice-feedback-loop-results-2026-09-11.md) supply
actual numerical and comparison records for the weak-field lineage. Their
small tori, changed-coupling controls and historical solver nonresults do not
establish its thermodynamic TQFT. A failed bare conserved operator is not a
phase refutation; noncommutation alone is not proof of nonintegrability.

### 3. Mediator gadgets and compensation

The [six-session algebra-tool cohort](proposer-algebra-ablation-results-2026-09-09.md)
contained five gadget selections and one honeycomb deformation. After the two
duplicate gadget pairs are merged, the gadget choices are:

- Opposite-pair three-body subdivision of star and face interactions.
- Corner-pair three-body subdivision with changed overlap corrections.
- One mediator per star/face using engineered two-body compensation.

A representative mechanism is

```text
H0 = Delta sum_c n_c,
V  = -g sum_c X_c (P_c + Q_c),
H_eff^(2) contains -(2 g^2/Delta) P_c Q_c,
```

when P_c and Q_c are commuting Hermitian involutions in the stated
empty-mediator expansion.
Overlapping gadgets produce additional terms; isolated-gadget calculations
cannot establish exact composition. The two-body version used a supplied
linear operator span to solve for compensation. This checked that finite
coefficient equation, not the complete microscopic effective Hamiltonian.

An additional [unsubmitted shielding trial](open-lattice-research-and-scoped-stop-2026-09-09.md)
added occupation couplings between mediators. Its desired fourth-order
cancellation required `eta=-3`, whereas its assumed empty-mediator ground
sector required `eta>-1/2`. The selected mechanism therefore failed. Later
[compensation research](research-retrieval-and-evidence-loop-2026-09-10.md)
derived conditional general operator statements without producing another
complete lattice candidate. These are useful retained distinctions, not
multiple newly discovered topological models.

### 4. Exact vacuum with interacting defects

The [connected construction episode](connected-construction-research-2026-09-10.md)
started from recalled Z2 gauge physics and developed

```text
P_C = I - product_(s in C)(I-Q_s),
V_C = P_C K_C P_C.
```

Here Q_s are commuting defect projectors. The sandwich annihilates the common
vacuum, while norm bounds relative to defect penalties can protect the gap.
The submitted square-edge model contains filtered electric/magnetic hopping
and positive defect-density interactions. Its declared torus argument gives
a gap lower bound of one in the selected units; this is analytic source-family
evidence, not measured finite-size scaling.

The construction changes excited-state dynamics while preserving the exact
ground space. It therefore explores a useful extension of a known anchor,
without constructing a new ground-state topological order. A later qutrit
extension tests the method on order-three transitions, but its product vacuum
is explicitly not a candidate for the nontrivial target. An unfiltered X/Z
extension was retained as research without inheriting the exact-vacuum claim.

### 5. Double-semion-type positive completion

For the changed pointed input, the lattice proposer recalled double-semion
and string-net constructions and submitted

```text
H/E0 = Delta sum_v (I-A_v)/2
       + K sum_p [I + (W_p + W_p^dagger)/2].
```

A_v is a three-Z vertex word. W_p contains six boundary X flips and six
external-leg `diag(1,i)` factors, with fully specified incidence and ordering.
The physical space remains the full edge-qubit tensor product.

The [initial applicability study](construction-applicability-results-2026-09-10.md)
used positivity to extend a restricted construction to the full Hilbert space.
The full-space face terms need not commute. Subsequent
[autonomous research](research-autonomy-results-2026-09-10.md) supplied a reviewed
global-word and orbit argument giving four ground directions and
`gap >= E0 min(2 Delta,4 K)` on the declared torus family. This is stronger
than merely passing a finite matrix check, but it still does not independently
extract the complete microscopic ribbon/F/R correspondence.

The [matched experience study](matched-construction-experience-2026-09-14.md)
developed local-support and grouping arguments around this same model. It did
not select another candidate or demonstrate benefit from the additional
supplied experience.

### 6. Square-ququart Clifford paths and auxiliary band topology

These models have one ordinary four-state bosonic factor per square cell.
Their physical operators are explicit signed Pauli tensor words. A separate
six-Majorana description organizes path couplings, link variables, matter
bands and physical projection; its auxiliary degrees of freedom are not the
microscopic Hilbert space.

The [two-candidate cohort](lattice-candidate-cohort-results-2026-09-10.md)
submitted a length-two path version aimed at a same-positive-semion product.
Its assumed uniform-background Bloch map has degree four. Independent review
found that the band integer had been inserted into an anyon formula with the
opposite sign convention. The lattice proposer withdrew that target rationale
for the unchanged model; this was not a calculation of the actual phase.

The [three-fermion episode](three-fermion-lattice-research-results-2026-09-10.md)
resubmitted a historical length-four/length-two path model. Its conditional
degree-eight assignment survives that particular sign correction. The later
[physical-projection study](lattice-physical-projection-results-2026-09-11.md)
derived parity and holonomy constraints: some auxiliary vacua vanish after
projection, depending on the finite geometry.

The [5x3 numerical experiment](numerical-invariant-ququart-band-2026-09-11.md)
then isolated a complete 65,536-dimensional invariant band from the physical
dimension `4^15`, solved its low end and compared it with an independent
complete band spectrum. Its first physical gap was about 0.080545. Neither
that finite gap nor the much larger gap outside the invariant band establishes
thermodynamic topological degeneracy or the target phase.

### 7. Kagome stacking and its microscopic Hubbard bridge

The submitted [two-layer kagome model](lattice-candidate-cohort-results-2026-09-10.md)
has ordinary spin-1/2 factors and

```text
H = sum_layers [J sum_<ij> S_i dot S_j
               + kappa sum_CCW_(ijk) S_i dot (S_j cross S_k)],
J=1, kappa=-1/2, with zero interlayer coupling.
```

If each layer has the specified negative-semion phase, exact decoupling gives
the target product with twists `(1,-i,-i,-1)`. This is different from the
opposite-chirality double-semion target. Abstract stacking is straightforward;
establishing the single-layer phase and the source-to-ribbon handedness is not.
Independent review exposed an unresolved orientation transfer, and the lattice
proposer paused that parameter point without silently flipping its coupling.

The later [Hubbard research trial](construction-informed-lattice-research-results-2026-09-10.md)
used two kagome layers of spinful fermions, Peierls hopping and repulsion.
It checked second- and third-order spin interactions in finite half-filled
clusters, including the chirality convention. No model revision was submitted:
finite-coupling errors, the spin phase and the full fermionic low-energy sectors
remained unresolved. It is an additional microscopic research route, not a
confirmed realization of the earlier spin hypothesis.

### 8. Metaplectic parent, inverse gauging and the decorated O(2) candidate

For the selected complete six-object category with so(5)_2 fusion rules, the
lattice proposer used its actual F/R data to study the algebra `1+epsilon`.
The [checked effective-parent result](nonpointed-lattice-research-results-2026-09-11.md)
identified a pointed Z5 local-module theory with
`q(n)=exp(2 pi i 3 n^2/5)` and a compatible even `K=-A4`.
This K matrix is an effective description, not a lattice Hamiltonian.

Several subsequent physical trials tried to realize the parent and its
nontrivial inversion. Their different failures are retained in the next
section. The [O(2) route](excitation-construction-results-2026-09-11.md) uses
physical fermion orbital pairs, links carrying integer electric fields and
reflection bits, gauge-covariant hopping/pairing, electric and plaquette terms,
and energetic constraints. A polynomial-penalty successor was
[mechanically encoded](automatic-nonpointed-construction-results-2026-09-11.md)
without replacing the full physical space by a Gauss sector.

The [formally submitted successor](physical-mechanism-continuation-results-2026-09-12.md)
adds a vertex qubit, modifies the reflection penalty and introduces a ring
flip weighted by transported domain-wall signs. Its motivation is to change
the discrete gauging choice through an SPT-style decoration. The microscopic
cocycle, bosonic interpretation, deconfinement and full target correspondence
are not established merely by that motivation.

The submitted 3x3 definition has 90 factors, an already enormous finite-factor
dimension, and unbounded bosonic factors. Its numerical study returned
`infinite_local_space_requires_projection`, with no solve or spectrum.
That historical representation limitation is not evidence against the phase.

### 9. Spin-orbital honeycomb construction and departures from its anchor

The lattice proposer recalled the Yao-Lee construction for an A1 level-2
input, then wrote an explicit physical model with
`C^2_spin tensor C^2_orbital` at each vertex. With
`M^(a,alpha)=sigma^a tau^alpha`, its interactions are bond products of M and
oriented three-site products `M_i^(a,alpha) tau_j^gamma M_k^(a,beta)`.
The [construction study](lattice-microscopic-followthrough-2026-09-16.md)
examined local Clifford representation, physical projection and flat-sector
vacuum parity.

The [selected candidate](lattice-hypothesis-selection-2026-09-16.md) retains
`Jx=Jy=Jz=1`, `kappa=-1/10`. Its unrestricted 3x3 physical space has dimension
`4^18`; the proposal does not impose flat flux. The standard positive-cup
interpreter was inapplicable to the supplied category presentation, so the
conditional construction claims did not become a new qualified prediction.

ED in a selected saturated-spin sector and a separate variational argument
showed that its returned quartet could not be the full ground manifold.
The later [ED-to-DMRG continuation](fullchain-ed-dmrg-receiving-2026-09-16.md)
computed unrestricted 3x3 variational states at bond caps 32 and 64, with
energies about -39.0971 and -39.9606. These were not converged, index-qualified
ground-space evidence or a TQFT identification.

Separate [research variants](lattice-flux-penalty-research-2026-09-16.md)
add `(K/2) sum_f (I-W_f)` and then small orbital fields. The latter break old
flux conservation and generate interacting effective terms. Conditional
finite-volume cluster bounds remain distinct from exact degeneracy and a
uniform physical gap. These changed models were not selected as numerical
candidates in that allocation.

### 10. Positive filtering, explicit compilers and changed-category use

The [S3 construction](lattice-positive-filter-research-2026-09-16.md) starts
from the known quantum-double ground states, applies positive local amplitude
weights and defines normalized star projections on gauge orbits:

```text
H(t) = J_e sum_v (I-P_v(t)) + J_m sum_p (I-B_p),
d_t(g) = t^(delta_(g,e)/2), t=3/2 at the selected endpoint.
```

The physical edge space is the complete C^6 tensor product. Adjacent star
terms generally do not commute away from the unfiltered anchor. Conditional
heat-bath and influence arguments address the gap; they are not numerical
measurements or independent derivations of all excitation data.

The [method-evolution episode](lattice-method-evolution-2026-09-17.md)
produced an explicit product-operator expansion for the S3 model and submitted
it. Its later numerical allocation encountered representation/resource
refusals and produced no spectrum. Subsequent compiler improvements do not
retroactively replace that original nonresult.

On a changed Z2 input, the lattice proposer executed the retained coefficient
program and kept its group-order-two refusal. It then derived a different
binary projector and its Pauli expansion. If x is a four-bit star state,
k is its number of zeros, and bar(x) flips all four bits,

```text
P_v(t)|x> = [t^k |x> + t^2 |bar(x)>] / [t^k + t^(4-k)].
```

At `t=3/2`, the submitted Hamiltonian has nineteen translated terms. This is
actual use and revision of a retained method, not simply recalling its name.
The qubit numerical study reported:

| Subject | Recorded finite evidence | Important qualification |
| --- | --- | --- |
| 3x3 flux-free block | Complete dimension 1,024; four near-zero states; exterior gap about 0.794146 | Complete numerical ordering is within that sector. |
| 3x4 flux-free block | Dimension 8,192; four stable near-zero states; conditional exterior gap about 0.730426 | Lowest-index certification remained unavailable; one circumference stayed fixed. |
| 3x3 selected two-defect block | Four states at energy 2, consistent with a separately stated prediction | Excited-sector evidence, not another ground-state count. |
| Local and MES probes | Detectable finite local distinctions; nonorthogonal MES directions | These prevent an exact finite fixed-point identification or an invented modular matrix. |

The numerical role supplied a separate positivity/orbit argument concerning
the unrestricted 3x3 gap. The saved union still did not cover all sectors.
The independent comparison recorded limited target support, compatibility
with multiple hypotheses and insufficient data. Final lattice feedback
proposed a local-algebra decay argument for further checking; no phase was
admitted.

## Other concrete research models that were not selected candidates

These models are more than names or category labels. They have physical
formulas, and several have mechanical encodings. Their absence from the
submitted-candidate table does not erase their scientific content.

| Trial | Construction and microscopic definition | Outcome and source |
| --- | --- | --- |
| Triangular five-state qudit | SU(5)-type permutation exchange plus `i kappa (P_ij P_jk - h.c.)` on oriented triangles | The selected complex-linear onsite color conjugation cannot act on the unchanged fundamental space. This refutes that symmetry implementation, not the target or the trial's phase. [Microscopic study](microscopic-construction-results-2026-09-11.md). |
| Triangular ten-state qudit | Local `5 direct-sum conjugate(5)`, block-swap penalty, exchange and chiral commutator interactions; also a formula-level gauged variant | The selected low-energy projection makes the swap identity on the entire retained color space and changes the parent interactions. That mechanism cannot supply its intended inversion under the stated premises. [Physical-parent study](physical-parent-research-results-2026-09-11.md). |
| Paired five-state qudits with Z2 links | Two N-state factors per vertex, N=5 for the target; singlet penalty, adjoint-generator exchange, chiral commutators, gauge stars, flux and electric terms | A sufficient variational/compression argument excludes unwanted singlet-containing sectors. The active block's gap and phase remain unknown; no mechanical candidate was selected. [Paired-qudit study](paired-qudit-construction-results-2026-09-13.md). |
| Four-species hard-core bosons | Square lattice, magnetic hopping at flux one fifth and centered density interactions, motivated by a charged Halperin/A4 parent | Fractional-charge and unitary particle-hole requirements obstruct the selected inversion mechanism. The actual many-body phase remains unassessed. [Microscopic followthrough](lattice-microscopic-followthrough-2026-09-15.md). |
| Two canonical boson species for a Fibonacci route | Magnetic hopping, onsite conversion and `U4 binomial(n_a,4) + U2 binomial(n_b,2) + V n_a n_b`; motivated by Read-Rezayi clustering and semion-assisted condensation | Projection onto a mixed mode leaks into the other mode. A density-only exact repair preserving the unequal pure-layer interactions fails under the stated all-occupation criterion; approximate or different constructions remain open. [Changed-input followthrough](lattice-microscopic-followthrough-2026-09-15.md). |

The unsubmitted Hubbard bridge, mediator shielding trial and later spin-orbital
variants are described above. The original unencoded Haar-projector O(2)
formula and encoded polynomial-penalty trial also remain distinct from the
subsequently submitted decorated Hamiltonian.

Further work includes exact local-unitary conjugations, reduced-support
projector lemmas, qutrit product-vacuum examples and general compensation
programs. Their [construction-screening](autonomous-construction-screening-results-2026-09-13.md)
and [learned-program](learned-construction-program-results-2026-09-10.md)
records concern reusable reasoning or controls. They are not automatically
additional target-realizing lattice models.

## What the construction paradigms actually use

| Paradigm | Category information that can motivate it | Essential microscopic obligation |
| --- | --- | --- |
| Known fixed point and deformation | Group/double construction, fusion, twists and a separately justified anchor correspondence | Define the deformation and test stability, physical sectors and observables. |
| Effective-Hamiltonian engineering | A useful parent interaction or phase hypothesis | Retain intermediate states, control unwanted terms and justify the relevant finite-coupling regime. |
| Auxiliary representation and gauging | Desired statistics/chirality, proposed gauge structure and conditional band-to-anyon correspondence | Check physical projection, flux selection, signs, extra sectors and the interacting gap. |
| Stacking, condensation and inverse gauging | Product structure; actual algebra, module, F/R and possible symmetry-action data | Construct a physical parent, realize the needed symmetry and identify the gauging/condensation choice. |
| Continuum-inspired lattice interactions | K matrices, charge assignments, clustering and conditional topological order | Establish that the lattice interaction and parameter regime support the proposed continuum physics. |
| Positive filtering and parent-Hamiltonian construction | A justified anchor state or orbit structure | Preserve the stated kernel, qualify any gap/path argument and test the resulting finite physical evidence. |

These are observed research choices, not a mandatory menu or model-selection
policy. Optional group, representation and construction data can be useful,
but their availability neither makes them physically relevant nor supplies
microscopic symmetry. The lattice contract remains the physical definition;
category hypotheses and study instructions remain separate.

## Model relationships and novelty

Using an established construction paradigm is a legitimate research choice.
A new microscopic Hamiltonian, a useful realization improvement, a reusable
construction method and a new framework are different possible contributions.
Neither the use of a known paradigm nor realization of the same target TQFT
settles whether two microscopic models are equivalent.

For a candidate under further study, retain its nearest identified precedents,
the explicit relation that has actually been checked, meaningful interaction or
implementation differences, and unresolved comparisons. Distinguish relabelling,
normalization and local basis changes from an encoding, duality or effective
low-energy correspondence with additional assumptions. A claim about a shared
phase is separate from exact Hamiltonian equivalence. Missing literature or an
unproved equivalence does not establish novelty.

This comparison uses the existing research and independent-check interfaces.
It is not a new novelty classifier or a prerequisite for numerical eligibility.
Known-model reproductions remain useful calibration; their contribution must
be distinguished from autonomous method development or a new framework.

## Capability assessment

**Demonstrated within recorded episodes:** actual lattice proposers author
conventional microscopic models across spin, qudit, fermion and boson spaces;
develop explicit effective or representation arguments; respond to real
counterexamples; and sometimes revise or transfer a retained method. The
filtered S3-to-Z2 adaptation and numerical-feedback-driven local-algebra
question are concrete examples. Failed symmetry, sign, compensation and
projection arguments are scientifically useful retained outputs.

**Not established:** independent discovery beyond quantum double or Levin-Wen;
a novel microscopic TQFT realization supported by adequate numerical evidence; broad
cross-input construction success; or a causal improvement in scientific yield
from retained experience. Several tasks disclosed prior models, literature
or pretrained construction knowledge. Reproduction with new coefficients or
an unfamiliar formula is not by itself a novelty result.

The samples are also concentrated. Five of six open sessions in one experiment
chose mediator routes to the same target; a matched experience study did not
use the newly supplied methods. Many later investigations developed scoped
arguments but did not select a numerical candidate. These observations do not
prove a global bias or an implementation gate, but they matter when evaluating
the usefulness of the autonomous research system. The
[selection audit](lattice-hypothesis-selection-2026-09-16.md) distinguishes
actual research choices from nonexistent proof-based submission refusals.

The strongest numerical evidence in this inventory has different meanings:
known toric-code calculations calibrate the chain; the filtered qubit model
has limited finite-size support with unresolved classification; the ququart
calculation qualifies a finite invariant band; and the spin-orbital work
improves physical-sector reasoning without identifying its phase. These must
not be combined into a count of successful TQFT discoveries.

The resulting development emphasis is to improve consequential construction
and method use, followed by discriminating independent and numerical checks.
More proposals, larger history collections, passed algebra checks or familiar
model calibrations alone do not complete that objective. Current execution
priority remains owned by the [roadmap](../ROADMAP.md), not this dated inventory.

## Exclusions and maintenance

- Developer-provided toric-code/Z3 quantum-double examples, supplied numerical
  benchmarks, square-fermion authoring fixtures and transverse-field-Ising
  counterexamples are not counted as autonomous lattice proposer discoveries.
  An actual lattice proposer can separately choose the same known model; its
  own proposal has the lineage and scope described above.
- Local diagnostic clusters, effective K matrices and category operations are
  not complete lattice candidates unless a physical definition is supplied.
- Hamiltonians at changed couplings, different constraints or different
  boundary prescriptions retain their own subjects. Numerical evidence does
  not transfer merely because two records share a model-family name.
- Historical unavailable computations retain their original meaning after
  solver or compiler improvements. This inventory does not re-execute them.
- This report adds no constructor registry, prescribed research sequence,
  numerical requirement or candidate-admission rule. Original reports and
  immutable artifacts remain the evidence for each claim.
