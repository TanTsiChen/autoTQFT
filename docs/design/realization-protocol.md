# Realization-side protocol architecture (Stage I, Track R — design owner)

**Audience:** realization-lane builders and reviewers
**Status:** design-level; Track-R IMPLEMENTATION is frozen until the Track-T DONE
gate (ROADMAP §Track R). The lead approved the THINKING (2026-07-23) and ruled every
concrete detail PROVISIONAL: each clause below must be re-verified one by one during
implementation — the S/T extraction protocol above all — against literature anchors and
exactly-known control cases (toric-code ED first, where MES/overlaps/momentum
polarization are analytically computable, then LW Fibonacci). Implementation-time
findings supersede this document clause by clause.
**Relations:** [lattice-verifiables.md](lattice-verifiables.md) owns the data inventory
and the modular-data-level bar; THIS document owns the verification architecture,
measurement protocol, proposal pipeline and search engine. The lane/role frame is
[agent-harness.md](agent-harness.md); the loop that runs it is
[agent-system.md](agent-system.md).

The Track-T [symmetry-coordinate proposal lane](symmetry-native-proposal-lane.md)
may preserve typed realization seeds together with an exact construction
lineage before Track R opens. Those seeds are a prioritized proposal source,
not realization evidence: construction/affine symmetry, categorical symmetry,
and microscopic lattice symmetry remain separate fields; the seed cannot
affect theory admission; and only this Track-R protocol may upgrade it to a
model-to-theory realization claim.

## 1. The construction-tier map (what backs a model)

| tier | families | backing | role |
|---|---|---|---|
| exact, commuting-projector | Levin-Wen / string-net from compatible unitary spherical data; (twisted) quantum double D^w(G) = Z(Vec_G^w), an LW special case | theorem: realizes Z(C), c = 0 | covers the **unitary Witt-trivial** entries (= physical Drinfeld-center inputs — the LW-reachable part of the non-chiral unitary world; corrected 2026-07-24: c = 0 alone is NOT sufficient, see the theorem line below); ZERO search content |
| exact, quadratic | free-Majorana family (Kitaev-honeycomb type) | solvable: quadratic fermions + static gauge structure (mechanically certifiable) | the 16-fold way: Ising/abelian families at c = nu/2 and stackings |
| WW-boundary | Walker-Wang bulk from the entry's certified compatible-unitary braided/ribbon F/R data, boundary Hamiltonian chosen | two-segment: Hermitian bulk exactly solvable (theorem) + boundary identification measured (anomaly-pinned) | every realization-eligible unitary entry; non-unitary entries remain theory-only in the current scope; by the admission ruling never merged with standalone realization (§1b) |
| argument-only | coupled-wire, parton + gauge fluctuations, FCI / model wavefunctions, perturbative gadgets | heuristic argument, NO theorem; the model itself is adjudicated numerically | everything else — the search lane's actual territory |

**The physical LW/QD boundary is a THEOREM line (recorded 2026-07-24,
unitary input scope made explicit 2026-07-26):** QD is an LW special case
(D^w(G) = Z(Vec_G^w)); within the compatible-unitary modular scope,
LW-reachable = Drinfeld centers = Witt-trivial = has a Lagrangian
algebra = admits a gapped boundary (Davydov-Muger-Nikshych-Ostrik). `c = 0` is necessary
but NOT sufficient (the Witt-group central-charge homomorphism has nontrivial kernel:
c = 0 Witt-nontrivial phases have protected edges without chirality). The tier-1 test is
therefore machine-checkable: a per-entry LAGRANGIAN-ALGEBRA SCAN over the catalogue
(etale-algebra search from S/T/N data; doubles as R5 characterization content) — a
theory-side deliverable feeding this map.

**The lead's ruling (2026-07-23): exactly-solvable models are CALIBRATION OBJECTS, never
search targets** *[refined 2026-07-24, see the three-tier stance below: the "never" binds
NEW-framework searches; SINGLE exactly-solvable models are an active bounded search lane,
with serendipity flags on every model]*. They are the perfect full-chain test objects (exactly known answers);
searching for NEW exactly-solvable models without a genuinely new structural idea is
unrealistic (measure-zero, brittle) and belongs to a later stage. The Track-R deliverable
is the numerically adjudicated GENERIC realization: phase established by measurement, not
theorem. Real search dimensions: (a) the chiral-interacting frontier; (b) economization —
few-body / small-local-dim realizations of factory-covered orders (the honeycomb-A-phase
2-body toric code is the paradigm); (c) independent second realizations via a different
construction family.

A mechanical **realization-coverage map** partitions the compatible-unitary,
realization-eligible catalogue EXHAUSTIVELY (corrected
2026-07-24 — the earlier three-way split left c = 0 Witt-nontrivial entries in no
class): center/Witt-trivial (factory-automatic) | 16-fold-way-reachable (Majorana
template) | **c = 0 Witt-nontrivial** (protected edges without chirality; genuine-2d
standalone realization belongs to the search lane, with the WW boundary available as
scaffolding) | chiral-interacting (search target + WW scaffolding). The four classes
cover that catalogue; non-unitary entries remain an explicit theory-only
partition under ADR 0013. Class membership is assigned MECHANICALLY by the T-WITT
Lagrangian scan, never read off the central charge alone. The search target list is
read off this artifact.

## 1b. The final goal (the lead's rulings, 2026-07-24)

**Generic models are the scientific CORE of Track R, not a fallback**: beyond the Witt
line, exact solvability in strict 2d is dead (Kapustin-Fidkowski for c != 0; conjectured
for the class), generic models are what makes the closed loop non-circular, and they are
what materials and quantum simulators ARE. **Final goal = REALIZATION COMPLETENESS
relative to the compatible-unitary realization-eligible catalogue**: per eligible entry,
deliver (a) a certified realization at some tier
(LW/QD | Majorana | Walker-Wang-boundary | generic), or (b) generic-model RV evidence
PLUS a theorem-backed obstruction certificate (impossibility statements are catalogue
content, like the NOCAT theorems), or (c) an honest NAMED-DEFERRED. Caveat on record:
"every bosonic MTC has a few-body generic realization" is belief-grade, not a theorem.

**Walker-Wang-boundary tier — ADMITTED as a distinct named tier (lead ruling,
2026-07-24), never merged with standalone realization.** Certificate semantics are
two-segment: bulk exactly solvable (the 3+1d Hermitian WW Hamiltonian is
ALGORITHMIC from the entry's certified compatible-unitary braided/ribbon F/R
data — our own catalogue feeds the construction) + boundary
identification measured (boundary Hamiltonian choice and its phase diagram live in the
measured lane; anomaly matching pins WHERE the target order lives, not that a given
boundary term realizes it).  **Half-certificate semantics (lead ruling, 2026-07-24):
the certified-REALIZATION column requires the FULL two-segment certificate — a
bulk-only state is NOT a realization.** The bulk segment gets its own name as the
true thing it certifies: `WW-bulk-constructed` — "entry E's WW bulk is constructed
and exactly solvable" is a certifiable CONSTRUCTION fact (algorithmic from certified
F/R data, commutation machine-checkable; effectively a theory-side claim). On the
completeness map it appears as a SCAFFOLDING annotation on a still-named-deferred
entry, never as tier certification; `WW-boundary-realized` is claimable only with
the boundary identification measured.  Why admitted: (1) it is theorem-grade
realization-relevant knowledge the classifier discipline must record — every
compatible-unitary chiral entry gains the certified-construction scaffold
`WW-bulk-constructed` (the
certified-REALIZATION column itself stays empty until boundaries are measured);
(2) it completes the GRADED
CHIRAL-CONTROL LIST (corrected 2026-07-24 — two earlier "only" claims, here and in
§7, were both overclaims): (i) the free-Majorana family — exactly solvable, covers
the 16-fold way at c = nu/2; (ii) FQH pseudopotential parent Hamiltonians —
quasi-exact (exact zero-mode ground states, numerical gap), covers the
Laughlin-boson -> SU(2)_2 -> SU(2)_3 ladder; (iii) the WW thick-slab top boundary —
bulk-exact with the boundary pinned by anomaly matching, covers EVERY
compatible-unitary chiral entry
(algorithmic from our certified F/R data) but more weakly than (i)/(ii) (the
boundary Hamiltonian still needs choosing; anomaly matching pins where the order
lives, not the ground state itself). Calibration consumes them strong-first:
family controls (i)/(ii) calibrate the extractors, the WW control extends
coverage across the compatible-unitary catalogue; (3) one bulk gives lattice
access to boundary realizations across the entire Witt
class of the entry (fix the bulk, deform only the boundary), meshing with the T-WITT
campaign map.  Permanent honesty clause: a finite-thickness slab is a genuine 2d
system with net c = 0 (top and bottom chiral central charges cancel), so for c != 0
entries there is NO slab upgrade to standalone realization — the tier gap is
theorem-grade, which is exactly why the tier stays separately named forever.

**The cold-atom flagship**: the MAIN target within generic models is the
cold-atom-realizable subclass (bosonic v1 scope matches bosonic platforms; the first
chiral targets — semion = bosonic nu=1/2 Laughlin — are the field's live experimental
frontier; this feeds the experimental-intake producer lane). Structural form:
platform-realizability is a versioned `platform-constraint` profile in the model-profile
registry (interaction menu contact/dipolar/vdW, <=2-body dominant, Floquet synthetic
gauge, real geometries), NEVER hard-coded into the goal. Two deliverable grades coexist:
RV-certified generic realization = the completeness bar; platform-realizable = the
flagship grade. Registered future load: a platform-NATIVE extraction variant (snapshots,
randomized measurements, interferometry, braiding via pinning — no MES on cold atoms);
the error-model architecture carries over, the observable set changes.

**The effective-theory track — PARALLEL to the lattice model, never an intermediate
layer (the lead's correction, 2026-07-24):** `effective-theory@v1` is a typed COMPANION
artifact, optional per proposal, recording derivation hops with grades (exact /
perturbative-to-order-k with cluster-PT mechanical verification / mean-field /
conjectural — the last two advisory, never evidence). The topology is two parallel
arrows from a lattice model to topological data: the ADJUDICATION path (measurement ->
RV identification; mechanical, authoritative, never consults the effective theory —
this is also a bias-architecture requirement: ET predictions are expected-fingerprint
material, firewalled from extraction) and the ARGUMENT path (model <-> effective theory
-> predicted entry; guides search, supplies expectations and falsifiers, explains).
They meet only at the comparison point: prediction-vs-measurement disagreement is a
finding about the ARGUMENT, never about the identification. Proposals do NOT require an
effective theory first — the searcher may emit models from typed moves/analogies/the
platform menu directly. The cold-atom two-hop derivations (platform Hamiltonian ->
superexchange model; model -> continuum/CS limit) are likewise advisory companions.
P2 mechanism dossiers are the artifact's lightweight precursor; the CS-level end
connects to the theory side's presentation layer (effective field theory =
presentation, lattice model = realization).

The coupling is PORT-LEVEL precise (2026-07-24): four coupling ports — (1) ANCHOR
SUPPLY: controlled limits (wire limit, strong-coupling superexchange, mean-field
corners) are where anchor-and-deform anchors COME FROM; anchors carry grades (exact
solvable > ET-controlled > none) that drive budget ordering, and since the interesting
regime is usually OUTSIDE the controlled window, the ET's continuation claim is itself
OPERATIONALIZED by the deformation-path measurement (gap tracked along the path — the
ET supplies the anchor, the measurement supplies the continuation proof); (2)
expectation/falsifier supply into P2 dossiers (fingerprint, xi/gap estimates feeding
the tractability pre-score; firewalled from extraction); (3) the comparison point with
PER-HOP postmortems on disagreement (exact hops cannot fail; perturbative hops fail by
higher order, re-checkable; mean-field/conjectural fail freely); (4) presentation
annotation on correspondence edges.  Five mandatory decouplings — adjudication
independence; existence independence; VERDICT-VOCABULARY independence (the ET's death
and the model's death are separate fields: a successful identification with a dead
argument is a success, recorded as such); trust independence (no ET grade feeds a
certificate); schedule independence (post-hoc ET arrival is legitimate, labeled).
Plus one REVERSE flow: measurements accumulate an ET VALIDITY MAP (which approximation
holds to where, measured) — a secondary science output of direct value to platform
experiment design.

**ET trust discipline (the lead's point, 2026-07-24): ET proposing/solving is
LLM-adjacent and its mathematics is NOT Lean-verified — so ET content lives in the
untrusted-advisory lane PERMANENTLY (formalizing RG/continuum limits is beyond the
global formalization frontier; this is priced in, not pending).** Four mechanisms make
that operational: (1) hop grades are EARNED, never self-declared — a verifier assigns
them (cluster-PT symbolic check, algebraic-identity check, null-vector/central-charge
arithmetic, quadratic-solve certificates, mean-field SELF-CONSISTENCY as distinct from
validity; categorical/CFT-data claims adjudicated exactly by the theory side); whatever
no verifier reaches is `conjectural` regardless of who produced it. (2) The solve step
is mechanized wherever algorithmic — the LLM stays in the proposal seat (effective-
Hamiltonian forms, derivation sketches); committed solvers compute properties. (3)
Anchors pass an EMPIRICAL gate before any deformation expedition (an F1 probe at the
anchor point confirms the claimed gap/degeneracy shape) — a wrong ET costs a probe,
never an expedition. (4) Long-run trust IS the measured track record: per-ET-family
hit rates and validity windows from the comparison point — epistemically the ET is a
calibrated instrument like the numerical proxies, never a truth source.

**ET non-uniqueness (the lead's second point, 2026-07-24): for one lattice model there
are MANY constructions** — parton decompositions carry gauge redundancy (Abrikosov
fermions vs Schwinger bosons give different mean-field theories of the same spin
model), dualities mean several mutually dissimilar continuum descriptions are
simultaneously correct, and different regimes admit different controlled limits — so
"THE correct ET of model M" is not a mathematical object.  The only well-posed notion
is ADEQUACY: (construction, claimed window, observable class) -> predictions match
measurement there.  This makes the Lean barrier PRINCIPLED, not merely practical:
"E is correct for M" is not a proposition until window/observables are fixed, and even
then a Lean lane could only prove conditional WITHIN-construction implications — the
adequacy claim itself is empirical permanently.  Advisory registration is therefore
the ET's FINAL status, not a placeholder awaiting formalization; the comparison point
is the only possible court in principle, not merely the best available one.
Consequences: (a) plurality is first-class — an ET artifact is keyed by (construction,
window, observable class); several companions per model are legal and expected (dual
pairs especially); the layer is a many-to-many annotation between models and continuum
theories, mirroring the theory side's presentation multiplicity (level-rank duality:
one MTC, many CS/coset presentations).  (b) Two ETs of one model disagreeing is not a
contradiction: duality (both hit), window partition (each hits its own), or one wrong
— discriminated mechanically at the comparison point.  (c) Postmortems and track
records are PER-CONSTRUCTION: a hit confers adequacy-in-window, never canonicity; a
miss kills that construction only, sibling constructions stay live.  (d) The validity
map is naturally compatible: it records each construction's measured competence
domain, never "which ET is true".

**ET design CONVERGED (co-design with the lead, closed 2026-07-24).**  The master
invariant, the lead's fixed point: **ET existence, absence, or quality NEVER affects
whether a lattice model is verified, nor the confidence tier of the verification** —
everything in this track operates strictly outside the adjudication chain.  ET is
BIDIRECTIONAL: descent artifacts (topo data -> ET -> lattice; generative) and ascent
artifacts (lattice -> ET; explanatory support and transfer) are distinct roles of the
same artifact type.

Six misleading channels, each with a named defense: (1) reading bias -> blinding
(extraction never sees ET predictions); (2) diagnostic-coverage bias -> the RV battery
is a FIXED model-independent protocol and identification is classification against the
WHOLE catalogue, never "is it the predicted entry" — ET never narrows the hypothesis
space (the mirror of verifier-as-classifier); (3) scaling-form contamination ->
extrapolation forms belong to the versioned theory-free protocol, never per-model ET
input; (4) excuse supply -> NO RETROACTIVE IMMUNIZATION: predictions pre-register in
the P2 dossier; a post-miss reconciliation enters only as a NEW conjecture with its
own falsifier and the miss stands on the record; measurement-side invalidation (by
instrument-INTERNAL diagnostics only) voids the comparison instead — ETs never take
the blame for instrument failures and never escape their own; (5) identity slippage ->
MODEL PASSPORT SEPARATION: a model's passport holds measured facts only (provenance to
measurement artifacts); ET-attributed properties live in the ET artifact under
hop-grade labels; every report claim carries a provenance class, lintable; mixed
inferences are ET-attributed by weakest-link contamination; (6) learned-prior
selection bias -> an ET-guided proposal history makes the measured corpus
ET-conditioned, and priors learned from it inherit the coverage bias invisibly:
defenses are the EXPLORATION FLOOR (the direct/blind lane keeps a guaranteed budget
share) and mandatory training-corpus composition labels on any learned prior.  The
PRE-HOC/POST-HOC asymmetry binds throughout: ET estimates may pre-register into
measurement PLANNING (tractability, whether/where/what size); a completed
measurement's validity is judged ONLY by instrument-internal diagnostics — ET
agreement never enters; pre-hoc warnings stay on file for humans, never in verdicts.

**The lane experiment — ET's generative value is not settled a priori; it is made
MEASURABLE (the closure ruling).**  The historical dominance of ET-guided
construction carries survivorship bias AND an evaluation-cost bias: in the literature
era, evaluating one lattice model cost a thesis, so ET navigation was mandatory; the
mechanical RV pipeline collapses that price, so history over-weights ET.  Design: TWO
proposal lanes — ET-guided and direct/blind — each with a guaranteed budget floor
(the exploration floor doubles as the control arm); pre-registered per-class metrics
(hits per unit compute, time-to-first-hit, split by target class: Abelian /
non-Abelian, Witt-trivial / beyond); a budget controller follows measured track
records with the floor as guardrail.  "Descent through ET is the better route to good
lattice models" — and its sharper form, "ET is the only entry-specific prior source
in the beyond region" — are HYPOTHESES this experiment adjudicates, never design
premises.  Both failure modes the lead named (dying at the ET construction; a crude
ET misleading proposals into regions that look good in ET and measure badly) are
exactly what per-lane scoring detects and prices, continuously.

**Exact solvability, the three-tier stance (refined 2026-07-24)**: (i) NEW solvable
FRAMEWORKS beyond LW/QD are not a search target — that would demand human heuristic
input beyond the current research frontier and a Lean/E4 line for framework-level
theorems; (ii) SINGLE exactly-solvable models ARE an active bounded search lane —
per-candidate solvability is a DECIDABLE acceptance predicate at E2 (symbolic
commutation; the Chapman-Flammia frustration-graph criterion for free-fermionizability),
so commuting-ansatz search and graph-criterion-guided search run on a small quota; a
hit yields an E2 solvability certificate, a new calibration object, and possibly a
publishable result; (iii) passive serendipity flags run on EVERY model in the pipeline
(unclaimed commuting-projector probe, graph criterion, Poisson-vs-Wigner-Dyson level
statistics piggybacked on P3 screens, bounded-support conserved-quantity counts).
A pattern across single-model hits goes to the rule-evolution human gate — the
institutional entry point for the human heuristic input a new framework would need;
framework-level claims await the Lean lane.

## 2. Proposal pipeline (P-ladder) and the search engine

A strong proposal = **family + coupling REGION** (a robust plateau claim, never a
fine-tuned point) + mechanism argument + numerical-tractability pre-score (estimated
correlation length vs reachable cylinder widths, entanglement budget — a proposal doomed
to NOT_CONVERGED at accessible sizes is worthless) + falsifier battery (no falsifier, no
entry into the queue).

```
P0 contract-valid            (lattice-model validator)
P1 well-defined physics      (operator DSL: instantiable, Hermitian, geometry-consistent,
                              locality class declared and consistent)
P2 mechanism dossier         (mechanism class; target + expected fingerprint — recorded,
                              never fed forward to extraction; solvability certificate IF
                              applicable, as an opportunistic flag; no-go screening;
                              tractability pre-score; executable falsifiers)
P3 cheap screen              (minutes-grade small ED battery over the proposed region)
-> RV ladder                 (production numerics, section 4)
```

**Search engine = a committed loop harness; the LLM sits only in the generative seat.**
Inverse-design framing (the lead's three structural points): verification is slow, so
funnel economics rule; parameters are continuous with no coverage guarantee (a scan can
skip the topological sliver; the whole ansatz family may be incapable); the search is
legitimately MORE heuristic than theory-side search — safe because nothing downstream
trusts the proposer.

- **Multi-fidelity funnel** F0 symbolic -> F1 tiny ED -> F2 low-bond-dimension DMRG probe
  -> F3 full RV protocol; budget shaped ~1000:100:10:1; promotion criteria
  pre-registered. Failed production runs MUST emit a diagnosis artifact (what phase it
  IS) — informative negatives are the only way slow verification pays.
- **Anchor-and-deform is the first-priority move**: start INSIDE the phase at a
  solvable/analytically controlled anchor (LW point, wire limit) and deform (toward
  few-body, isotropy, realism) while tracking gap and fingerprint — mapping the phase
  boundary instead of hoping to land inside it.
- **Proxy-guided adaptive navigation** for de-novo regions: small-size gap/GSD/
  entanglement/structure-factor proxies as the guidance field, with proxy instruments
  CALIBRATED on the control library (measured false-positive/negative rates; an
  uncalibrated screen may not block anything).
- **Typed moves**: instantiate(family, target, params) | mutate | hybridize |
  invent-family. Search trail = recorded move sequence with rationales.
- **Results ledger**: every proposal's full lifecycle recorded; dedup (canonical form,
  best-effort, honestly labeled); failure analysis is a formal loop step — the same
  death is not died twice.
- **Family playbooks** (committed, versioned; the vendor-neutral knowledge carrier):
  first batch = coupled-wire + FCI + parton, written together (the lead's ruling).
  Proposals cite playbooks, not remembered literature.
- **Wire-compiler — design seat authorized as INFRASTRUCTURE, not the flagship (lead
  ruling, 2026-07-24)**: mechanize the settled coupled-wire grammar (Abelian
  K-matrices; non-Abelian via conformal-embedding/coset data — classical, tabulated,
  computable with the local Kac machinery; entries without a known CFT presentation
  have no wire seed, mapped by T-WITT/the presentation layer).  The compiler produces
  no new physics itself; its role is to SUPPLY the main goal — proposing genuinely NEW
  lattice models — with (a) beyond-region anchors, (b) systematic wire-prediction vs
  RV-identification collision campaigns (the field has only hand-built spot checks;
  this is the meaningful verification, and the first measured points of the ET
  validity map), and (c) the wire-to-isotropy crossover numerical territory, where the
  relevance argument is weakest and genuinely new findings live.  Gapping-claim grade:
  null-vector conditions are earned-exact; relevance arguments stay advisory;
  authority stays with measurement.  Implementation frozen behind the Track-T DONE
  gate like the rest of Track R.
- **Critic session — must-respond soft-hard gate (ruling)**: after P2, before P3; an
  independent adversarial session tries to break the mechanism argument and name the
  cheapest killer; a CHALLENGED verdict (deliberately NOT the REFUTED-* vocabulary,
  which stays reserved for the corpus-refutation dossier grades) returns the proposal
  for ONE revision that must answer point by point; unanswered = dead. Critique +
  response enter the dossier.
- **invent-family quota (ruling)**: 1 per 10 standard proposal sessions, extra critic
  scrutiny; a new family passing P3 twice graduates to playbook status.
- **Family-level stop-loss**: pre-registered abandonment criteria per family x target;
  portfolio diversification across families; budget allocation by measured bandit
  statistics, never by proposer enthusiasm.
- **Verdict discipline**: search negatives are ALWAYS operational ("not found under this
  budget at this resolution") — capability impossibility is a theorem-class claim that
  enters only through the no-go registry (human gate).

## 3. Pre-numerics validation, typed by epistemic weight

**EXACT (auto-rejects; zero false positives):** symbolic Hermiticity/instantiability;
energy-hierarchy arithmetic (a perturbative mechanism's small parameter must be small);
nominated-symmetry verification PLUS a symmetry-DISCOVERY battery (standard candidate
generators checked mechanically — UNREPORTED symmetries are the dangerous direction: a
missed antiunitary symmetry forbids a chiral target); constraint-registry firings, each
theorem carrying its locality hypothesis (chirality obstruction, LSM-type — which also
works FOR us: fractional filling + gap + no local order FORCES topological order, the
strongest cheap positive inference); mechanism-internal exact algebra — wire null-vector
criterion and central-charge arithmetic (integer linear algebra), parton band Chern
numbers/PSG bookkeeping, and categorical mechanism claims adjudicated EXACTLY by our own
theory-side verifier (the unique cross-side asset); anchor certification; quadratic
models receive FULL verdicts at screen cost.

**CALIBRATED (gates only via pre-registered thresholds with error rates measured on the
control library):** tiny-ED battery — gap trend, torus quasi-degeneracy count,
momentum-resolved tower spectroscopy, flux/twisted-boundary spectral-flow response,
robustness micro-perturbation (topological quasi-degeneracy splits exponentially,
accidental degeneracy linearly), local-order-parameter scan, trial-wavefunction overlap
with the tiny-ED ground state, a screen-scale run of the proposal's own falsifiers,
perturbative effective-model emergence on small clusters.

**ADVISORY (never gates, only ranks):** small-size entanglement-spectrum hints, analogy
strength, novelty.

## 4. The RV verification ladder (measurement adjudication)

Ordering principle: cheapest falsifiers first; each rung narrows the candidate set
(rank -> D -> S,T -> entry); every number carries an error model.

```
RV0 structural: contract-valid; [H,S]=0 confirmations; factory models additionally
    carry construction certificates (factory code + round-trip conversion equality).
RV1 gap + ground-space structure: gapless (converged) refutes "realizes a TQFT at this
    point" — a verdict about the MODEL at the point, never about the theory entry.
    GSD > 1 must pass symmetry-breaking discriminators (local order parameters;
    splitting scaling; topology-dependence of the degeneracy). GSD = 1 does NOT prove
    trivial — invertible phases need c (RV4).
RV2 entanglement: TEE gamma = log D (pre-registered region configurations; cross-
    configuration consistency is a gate, not an average). gamma > 0 established =
    numerically-scoped long-range entanglement.
RV3 modular fingerprint: MES construction; S from cross-cut overlaps; T via momentum
    polarization; Verlinde-integrality gate (section 5).
RV4 identification: closed-loop match against exact theory values (section 5);
    IDENTIFIED or IDENTIFIED-UP-TO-AMBIGUITY (the MS table); c splits GSD=1 cases.
```

The `verified` bit per rung requires ALL of: pre-registered analysis (post-hoc analyses
carry a post-hoc tag and never headline), control-library pass, two independent
implementations, two independent analyst sessions in agreement. Operational states
(NOT_CONVERGED, OUT_OF_BUDGET, ...) never collapse into verdicts.

## 5. S/T extraction: gauge and finite size (the heaviest verification burden)

**Gauge elimination is THEORY-FREE and mechanical; exact theory values enter only at the
downstream matcher.** Raw MES overlaps give M ~ D1 P1 S P2 D2 (+ finite-size error):
per-state phases, permutation, conjugation ambiguities. Protocol: identify the vacuum
row from |M| (the (1, d_2, ..)/D structure; |S_ab| is gauge-invariant); fix the
canonical gauge by making first row and column real positive (exactly consumes the 2N-1
phase freedoms — computable from M alone, no theory input); T via momentum polarization
(an expectation value — phase-gauge free). Theory-free self-gates BEFORE any candidate
comparison: unitarity residual, Verlinde integrality (envelope < 1/2 required for
rounding to be legal, else UNRESOLVED), S^2 = charge conjugation, (ST)^3 ~ S^2. Then the
mechanical matcher: canonical-gauge measured (S,T) vs candidate exact values, searching
ONLY the residual discrete ambiguity (permutation x conjugation), residuals weighted by
per-entry error envelopes; entry automorphisms are matched up to and recorded; MS
fingerprint collisions yield IDENTIFIED-UP-TO-AMBIGUITY, honestly.

**Finite-size effects are SYSTEMATIC deformations, not noise:**
- the finite-size ground manifold is tunneling-split and rotated (energy eigenstates are
  NOT the MES; entropy selection vs tunneling selection compete — mid-size
  non-monotonicity is a known hazard the control library must cover);
- **error envelopes are MEASURED, not assumed**: per-sector correlation lengths read
  from the MPS transfer-matrix spectrum feed per-entry envelopes ~exp(-Ly/xi_a);
- **mandatory quality metric**: Ly/xi_max above a pre-registered threshold, else
  everything downstream is NOT_CONVERGED regardless of how consistent it looks —
  single-size consistency is not evidence;
- **sector-difference trick**: phase(lambda_a / lambda_0) = 2 pi h_a cancels the
  non-universal Ly^2 momentum-polarization term exactly, per size, no fitting;
- **c is graded weakest**: c mod 8 from the Gauss sum once Verlinde passes (algebraic
  identity); full c (Ly^2 unwrapped fits, entanglement-spectrum towers) stays advisory
  until cross-validated;
- multi-size monotone convergence required; ED-torus vs DMRG-cylinder agreement is the
  designated systematic-error probe (different finite-size profiles);
- long-range models: interaction-tail truncation is a third pre-registered systematic
  error source (with chi truncation and finite size).

## 6. Bias architecture (three channels, three defenses)

*(Scope note: these are the MEASUREMENT-INSTRUMENT bias channels of the numerical
side. The SIX misleading channels in the ET CONVERGED block of §1b are the
effective-theory-specific taxonomy; blinding appears in both because the
instrument firewall is one of the ET defenses. Neither list subsumes the other.)*

1. **Target leakage** — killed by blinding: extraction sessions never see the
   correspondence target or the proposer's expected fingerprint; auditable, not
   promised — the recorded prompt hash (agent-run@v1) proves what the analyst saw.
   Session isolation: proposer and analyst are never the same session on one artifact
   chain.
2. **AI prior knowledge** — NOT killable by blinding (a model that recognizes toric
   code needs no telling). Defenses: judgments land as pre-declared code-evaluable
   criteria (the AI designs the convergence test; the test asserts), and the control
   library includes DISTORTED controls (lattice effects mimicking topology) scoring
   the false-positive rate.
3. **Forking paths** — pre-registration in numerics-plan@v1 (fit forms, windows,
   region configurations, convergence criteria, stopping rules) BEFORE production
   runs; deviations are recorded amendments; the headline result is always the
   pre-registered analysis.

## 7. Control library and calibration axes

- **LW factory pillar** (c = 0): exactly known Z(C) answers calibrate the achiral
  half of the chain. Blind protocol even here: measure, then match.
- **Bosonic FQH pillar (chiral)**: pseudopotential parent Hamiltonians with exact
  zero-mode ground states — one of the three graded chiral control sources (the
  quasi-exact family rung; see the graded chiral-control list in §1b's WW-boundary
  block). Ladder: bosonic nu=1/2 Laughlin -> semion (simplest chiral control);
  bosonic Moore-Read -> SU(2)_2; bosonic RR_3 -> SU(2)_3 (contains Fibonacci). Stays
  inside the bosonic v1 scope; FERMIONIC FQH is registered as the demand-driver for the
  fermionic extension, not Track-R scope. Orbital-basis note: orbital-cut vs real-space
  entanglement subtleties are a flagged implementation-time verification item.
- **Distorted controls**: engineered lattice effects that mimic topological signatures
  (accidental degeneracies, near-critical long correlation lengths) — the pipeline is
  scored on THEIR rejection, not only on recognizing textbook models.
- **FCI bridge**: the same entry identified via a continuum parent and via a lattice
  FCI descendant — the strongest form of the independent-second-realization test.
- **Exploration axis (registered, not deliverable-blocking)**: geometric response
  (shift, Hall viscosity) as fingerprint EXTENSION — does the mechanically enumerated
  MS-ambiguity table shrink when geometric data is added?

## 8. Contracts plan and governance

- **Model-profile registry (ruling)**: a statistics-agnostic shared envelope
  (provenance, locality class, symmetries_nominated, boundary, mechanism dossier) +
  per-profile operator semantics and validators: `qudit@v2` (named generators +
  fusion-admissibility projectors + exact number-field matrix literals as the universal
  escape hatch + distance-coefficient profiles for declared long range) and
  `orbital@v1` (the FQH pseudopotential control family as a NARROW parametrized
  profile — geometry/flux/pseudopotential coefficients/filling; not a general
  second-quantization language). A fermionic profile is designed TOGETHER with the
  fermionic theory extension (spin-MTC), never before it. Locality is a typed declared
  field (strictly-local / finite-range / quasi-local / power-law(alpha) /
  all-to-all-named-rejected); every registry theorem fires only when its locality
  hypothesis is met.
- numerics-plan@v1 (pre-registration + amendments + control requirements),
  extraction@v1 (blind flag + prompt-hash audit + gauge-fixing record + criterion
  evidence bundles), correspondence@v1 (the discrete matcher + closed-loop residuals)
  complete the four-contract set; each contract ships as schema + authoritative code
  validator + reference example + mutation-rejection test.
- **Rule-gate granularity (ruling)**: semantics-bearing protocol/contract changes (RV
  rung definitions, verdict vocabulary, threshold FORMS, protocol clauses) pass human
  gate 1; threshold VALUES recalibrated under an already-gated calibration procedure
  update mechanically; non-semantic engineering takes the normal flow.
