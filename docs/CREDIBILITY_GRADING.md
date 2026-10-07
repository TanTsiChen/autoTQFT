# Credibility grading

**Audience:** verifier, knowledge-base and view designers; scientific contributors
**Status:** draft exploratory contract; not released
**Purpose:** define one project-wide `VERIFIED` label whose meaning is fixed per module by a versioned assurance bar

No project-wide E4/Lean assurance bar or uniform `VERIFIED` view described
below is released. Current theory work reports its exact claim-specific profile
and achieved assurance directly. E4 is required only when a released claim
profile selects it; this exploratory document must not make universal
formalization a prerequisite for search. See [Status](../STATUS.md) for the
current implementation boundary.

Scope: how every result — exact-algebraic, exact-finite, numerical-lattice, or
human/LLM judgment — is graded for credibility, and what the single word
"verified" is allowed to mean.

The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** are
design intent in this draft. They are binding only where a committed validator,
hook or gate enforces them. This document **assembles existing primitives** —
the epistemic classes and outcome schemes of [CORE_MODEL.md](CORE_MODEL.md), the
assurance ladder of
[VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md](VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md),
and the numerical evidence axes of
[SCIENTIFIC_CLAIMS_AND_EVIDENCE.md](SCIENTIFIC_CLAIMS_AND_EVIDENCE.md) — into one
credibility view. It defines no parallel claim schema.

## 1. Core rule: one label, per-module bar

The project uses a single status vocabulary across every part of the pipeline.
`VERIFIED` is one derived predicate:

> A result is `VERIFIED` exactly when its asserted outcome satisfies the
> **released assurance bar of the module that owns it**.

The difference between a verified theory result and a verified lattice result is
**not** in the label. It is in each module's assurance bar:

- the **theory** (exact-algebraic) module's bar is a Lean formal-kernel proof
  (`Lean4FormalKernelProfile@v1`);
- the **lattice** (numerical-realization) module's bar is `LatticeNumericalBar@v1`,
  a scoped numerical evidence assessment met at its top outcome
  (`TARGET_SUPPORTED_WITHIN_SCOPE`).

Each module sets its bar at the highest standard achievable for the kind of
proposition it decides. "Verified" is therefore lane-relative by construction
while the vocabulary stays uniform. [PROJECT_CONSTITUTION.md](PROJECT_CONSTITUTION.md)
owns this as a principle; this document owns the mechanism.

The **assurance bar** is a released, versioned binding of a
`MethodAssuranceProfile` (and, for numerical modules, an evidence profile) to a
module. It is distinct from an `AcceptanceRecord`, which governs release and
publication, and from the mathematical `VerificationProfile`, which states what
must hold. The three are bound independently in the canonical claim.

## 2. Two guardrails that keep one label honest

A single uniform `VERIFIED` is safe only under two rules. Without them it
recreates the exact cross-domain confusion the project exists to prevent.

**(a) The label is never authoritative without its bound bar.** Every rendered,
stored-as-view or queried `VERIFIED` MUST carry its `assurance_bar_id` and
version. A bare "Verified" badge is forbidden, consistent with
[SCIENTIFIC_CLAIMS_AND_EVIDENCE.md](SCIENTIFIC_CLAIMS_AND_EVIDENCE.md) §13 and
invariant #1 (§14.1).

**(b) The outcome scheme is not unified.** A theory claim keeps the exact outcome
scheme (`PROVED` — unconditional under its recorded assumptions); a lattice claim
keeps the numerical evidence scheme (scope-bound, defeasible by a new competing
hypothesis). The uniform label is honest only because the outcome scheme beneath
it carries the irreducible difference between "true" and "supported within a
declared scope." **Unify the label; never the outcome scheme.**

## 3. A grade is ⟨lane, rung, scope⟩, not a number

Credibility is not a scalar. An exact theorem and a finite-size numerical
assessment decide different propositions and are not points on one axis. Every
grade names:

- **lane** — the kind of proposition and admissible evidence (Section 4);
- **rung** — the assurance level achieved within that lane; and
- **scope** — the subject/domain scope and quantifier of the claim.

Dominance (stronger/weaker) is defined **only within a lane**. Across lanes there
is no total order: a Lean-proved consistency and a numerically-supported
realization are reported as a **vector of grades**, never collapsed into one
symbol. Putting numerical evidence "below" a proof on a single ladder is the same
category error as identifying a category with a TQFT, and is forbidden for the
same reason.

## 4. The lanes and their rungs

### L1 — Exact algebraic (theory)

Propositions: based-ring and fusion consistency, F/R coherence, rigidity,
braided/ribbon/modular structure, exact topological data, categorification
existence or obstruction. The checker records the gauge-invariant
pseudo-unitarity predicate
$\sum_a|a|^2=\sum_a\operatorname{FPdim}(a)^2$, where
$|a|^2=1/(\mathrm{bubble}(a)\mathrm{bubble}(a^*))$. A positive,
nondegenerate braided result may use the canonical spherical structure and is
tagged `MTC_pseudounitary`; compatible full unitarizability is a separate
existential claim. A negative pseudo-unitarity result obstructs
unitarizability, but `(N,F,R)` alone does not prove a non-unitary ribbon/MTC
profile, so the implemented terminal tag remains at the braided/Müger-center
rung pending an explicit pivotal/spherical/ribbon witness. The rungs are
**method-agnostic** and keyed on the independence of the re-check, not on who
produced the witness:

| Rung | Name | Achieved when |
|---|---|---|
| E0 | `PROPOSED` | asserted with no independent replay — a human/literature/LLM assertion, or an engine reporting "UNSAT/no solution found" with no re-checkable certificate |
| E1 | `SELF_REPLAYED` | the producing engine rechecks its own serialized result from persisted inputs |
| E2 | `EXACT_CERTIFIED` | a checker independent of the synthesis re-verifies a re-checkable certificate (`SeparatedExactCertificateCheckerProfile@v1`, assurance level 2) |
| E3 | `EXACT_CROSS_CHECKED` | A qualified independent representation/implementation confirms the declared result under `IndependentExactCrossCheckProfile@v1`. The evidence names the subject, complete checked proposition, distinct algorithms and shared components; language, engine name or process separation alone assigns no rung. |
| **E4** | **`VERIFIED` (theory)** | `Lean4FormalKernelProfile@v1` (level 4): kernel proof plus fresh and independent replay, bound to the canonical input |

These rungs describe the evidence achieved by a result; they do not require
every ordinary production claim to target E3 or E4. Under
[ADR 0046](decisions/0046-qualified-canonical-verifier-and-claim-scoped-independent-evidence.md),
a versioned canonical verifier is first qualified for its exact domain, then
runs once per ordinary in-domain candidate. A result reaches E3 or E4 only
when its selected assurance profile actually executes and binds that
per-result evidence. Qualification evidence is not silently copied onto a
candidate, and a fresh same-implementation replay does not raise the result to
E3.

Independence is component- and proposition-specific. The current
[ordinary category record](../prototype/autotqft/evidence/category_record.py)
retains the actual complete checks, source and runtime without claiming an
independent second verification.
[Reopening](../prototype/autotqft/evidence/category.py) validates the original
evidence, not another mathematical computation or assurance rung. Needed older
receipt proofs keep their original reader and recorded scope.
The [Python/Julia based-ring differential](../prototype/rung0_differential.py)
checks its finite fixture set, not all ranks or a universal encoding theorem.
[Witness replay](design/replayable-witnesses.md) removes the Groebner search
engine from its certificate's trust base through separate sparse arithmetic,
but shares mathematical generator builders and some field/encoding components.
Those common dependencies need their own review and cannot be counted as
independently checked merely because the certificate replay succeeds.

Thus neither all SymPy work nor all `replayed` witnesses automatically receive
E3, much less formal-kernel assurance. Preserve the exact claim's qualified
independence requirements, including any stricter parser, arithmetic or
runtime separation. A scoped independent algorithm can be useful in the same
language; using two languages cannot repair a shared wrong equation compiler.
Original qualification and campaign reports retain their then-declared
evidence; this guide does not relabel stored results. Actual completeness
proof premises belong to the [enumeration/witness owners](design/ring-pipeline.md),
not a blanket grade attached to a package name.

The proposed theory formal-view bar is **E4**. E2–E3 are first-class, citable results
labelled "exact, pending formal verification"; they are **not** `VERIFIED` and
are **not** worthless — for the foreseeable future most hard results (e.g. a
categorifiability obstruction resting on a Gröbner/Nullstellensatz certificate
over a number field) will sit at E2/E3 until a Lean checker for that predicate
exists. E0 is near the bottom: an engine's bare "no solution" is close to
failure-to-find, not evidence.

### L2 — Exact finite

Propositions: exact statements about explicitly finite instances — small-system
exact spectra, Hermiticity, symmetry commutators, compiler conformance over an
enumerated size/geometry set. Rungs: self-check → independent-backend
differential → optional Lean over the finite instance. L2 is distinct from L1 (a
finite instance, not the infinite structure) and from L3 (not a
thermodynamic-limit inference). Its top supplies L3's implementation-conformance
facet and uses `IMPLEMENTATION_CONFORMANCE_OUTCOME`.

### L3 — Empirical numerical (lattice)

Proposition: a scoped phase-realization inference. Finite numerical evidence
is not a mathematical proof of the thermodynamic-limit phase. The assessment
keeps two requirements separate:

- implementation conformance: evidence that the computation implements the
  declared Hamiltonian and finite problem, at the assurance actually checked;
- numerical inference: the registered axes `direction`, `discrimination`,
  `robustness`, and `data_adequacy`, evaluated for the declared protocol.

`LatticeNumericalBar@v1` names the intended lattice assurance bar.
Meeting it requires established conformance and adequate, robust,
discriminating evidence supporting the target within the stated scope.
The summary `TARGET_SUPPORTED_WITHIN_SCOPE` must display its hypothesis set,
analysis family, data, and protocol. A label alone does not qualify a method
or supply a missing criterion. Concrete ED profiles are confirmed and
qualified incrementally under
[ADR 0055](decisions/0055-category-to-lattice-research-and-incremental-ed-design.md).

Finite-observable compatibility, evidence for a nonzero thermodynamic gap,
intrinsic topological order, target discrimination, and parameter-region
stability are different claims. Inconclusive or unidentified outcomes are
valid. Numerical agreement never becomes an exact category-identity proof.
ED does not require DMRG to supply a scoped assessment; stronger conclusions
may need additional data.

Effective-theory or mechanism companions retain their own propositions,
premises, and evidence:

| Companion annotation | Meaning and limit |
|---|---|
| `EFT_CORROBORATED` | Declared predictions agree with observations in a stated domain; data reuse and independence are explicit |
| `EFT_DERIVED` | The named derivation steps have the recorded checks; unverified assumptions and the link to the microscopic IR remain visible |

Neither annotation substitutes for numerical-quality evidence or changes
the four measured axes merely by being present. Independently checked exact
subclaims keep their own L1/L2 evidence. Controlled approximations must state
their domain and error obligations; empirical adequacy is a separate claim.
A combined argument exposes the dependencies and cannot count the same
observation or conditional theorem twice.

An exact lattice-construction theorem is a separate exact claim with checked
premises and an explicit relation between construction input, actual output,
and target. A valid mechanism is not required before studying a model, and
failure of a mechanism does not by itself refute its phase. The
[realization design](design/realization-protocol.md) owns the corresponding
scientific boundaries and method-review questions.

### L4 — Judgment

Human mathematical argument, literature assertion, LLM-assisted analysis, and
curation. Rungs by review independence. Properties:

- a judgment result graduates **into** L1/L2 only by an admitted replay run that
  produces machine evidence; the argument itself is not the machine claim;
- it is **capped below `VERIFIED`** — no human or LLM analysis can confer
  `VERIFIED` on any lane;
- it is **explicitly non-replayable** — an LLM re-run is not a scientific replay
  ([SCIENTIFIC_CLAIMS_AND_EVIDENCE.md](SCIENTIFIC_CLAIMS_AND_EVIDENCE.md) §8.3);
- it is a **lower bound** on a subject's credibility, never an upper bound;
- **LLM judgment is graded at or below human-expert judgment**, because it is
  non-replayable and carries hallucination risk; an LLM "review passed" and a
  reviewed human sign-off are distinct records.

## 5. The unified `VERIFIED` label, derived

`VERIFIED` is never stored as a boolean. It is derived under the rule in
[CORE_MODEL.md](CORE_MODEL.md) §7 and resolved with its inputs exposed:

```text
VERIFIED(subject, proposition)
  = the claim's asserted outcome meets the owning module's released assurance bar
  rendered as:  VERIFIED @ <assurance_bar_id@version> [outcome_scheme, scope]
```

A subject with claims in several lanes accumulates several grades and is
presented as a vector, for example:

```text
Consistency (FusionCategoryProfile@v1):  VERIFIED @ Lean4FormalKernelProfile@v1
                                          [EXACT, GROUND, CONCRETE_PRESENTATION]
Lattice realization (target T@v1):        VERIFIED @ LatticeNumericalBar@v1
                                          [NUMERICAL, within hypothesis-set H@v1,
                                           analysis-family F@v1, sizes ≤ L]
```

Because the assurance bar is the single point that turns a result into
`VERIFIED`, a bar is a released, versioned policy; changing it creates a new
version and never retroactively relabels existing claims. Whoever can weaken a
bar can manufacture `VERIFIED`, so bar changes follow the ordinary release and
review controls.

### 5.1 These are display labels, not a parallel enum

The lane rungs and the `VERIFIED`/`EXACT_CERTIFIED` names in this document are
**derived display labels owned here**; they map onto existing registry concepts
and MUST NOT be stored as a second authoritative enum
([KNOWLEDGE_BASE_AND_GOVERNANCE.md](KNOWLEDGE_BASE_AND_GOVERNANCE.md) §6.1):

- the authoritative machine outcome remains
  `PROFILE_PROVED(profile_id, version)` of
  [KNOWLEDGE_BASE_AND_GOVERNANCE.md](KNOWLEDGE_BASE_AND_GOVERNANCE.md) §6.1 — the
  mathematical-profile axis;
- `VERIFIED` composes that with the assurance axis:
  `VERIFIED(P) = PROFILE_PROVED(P) ∧ achieved assurance meets the module's bar`;
- the exact rungs `E1…E4` are the assurance **levels 1–4** of
  [VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md](VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md) §5;
- `EXACT_CERTIFIED`/`EXACT_CROSS_CHECKED` (E2/E3) is the **strict machine-exact
  view** and `VERIFIED` (theory, E4) is the **Lean-formal view** of
  [CORE_MODEL.md](CORE_MODEL.md) §2.1.

The lane labels `L1`–`L4` are names, not ranks. The assurance levels 1–4 are a
separate within-lane scale; rung `En` achieves assurance level `n`. A grade cites
its lane and its rung, never a lane number as if it were an assurance level.

## 6. Higher assurance and the remaining gap

Report the assurance actually achieved and what remains missing for a selected
stronger claim. A missing Lean checker, incomplete independent coverage and an
unavailable artifact are different gaps, not mathematical counterexamples.
In the proposed product view they may become structured linked records; this
does not require another blocker registry in the current research loop.

Higher assurance is selected by the scientific claim, risk and expected value.
Do not launch every available checker on every ordinary category or make
automatic ascent to E4 a first matrix research-release requirement. A stronger
profile already selected by a claim keeps every required check.

A later qualified checker may enable a selected reassessment. Promotion still
requires the new statement-bound evidence to complete; the checker's existence
does not auto-promote old results or rewrite original DBs. The future
[dependency-view design](KNOWLEDGE_BASE_AND_GOVERNANCE.md#10-dependency-graph-revalidation-and-invalidation)
does not authorize an unrequested all-database campaign. Mathematical support,
practical computational cost, completed evidence and product admission remain
separate.

## 7. The encoding common-mode: a permanent, lane-general audit gate

This is the **irreducible trust floor no tool removes**, and it is a **standing
per-profile gate independent of the rung achieved** — not merely a residual at the
Lean apex. Every method — a single checker, N independent backends, or a Lean kernel
— consumes the same *encoding* of the intended mathematics into checked predicates;
feed them all a faithful-looking but wrong encoding and they agree on the wrong
answer. So while N-version cross-check (the E3 rung) is retirable development-stage
scaffolding, the encoding audit is **permanent** and applies across all lanes and
rungs ([ADR 0008](decisions/0008-layered-search-tooling-assurance.md) §6).

`VERIFIED` at E4 is a mechanical proof under recorded definitions; it does not by
itself prove that those definitions faithfully encode the intended mathematics.
That faithfulness rests on a **reviewed semantic crosswalk**
([VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md](VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md)
§5.1), which is an L4 judgment artifact. So even the theory apex inherits one
irreducible L4 dependency. This residual is **amortized per profile**, reviewed
once and reused for every candidate under that profile — never re-incurred per
result. A subject's honest credibility is bounded by the weakest link in its
grade vector, including that crosswalk.

## 8. Ownership and build discipline

- `CORE` owns this cross-cutting taxonomy, the `VERIFIED` derivation, and the
  `assurance_bar` binding (to be registered in the `CORE_MODEL` registry),
  alongside the epistemic classes, outcome schemes and
  the §7 derivation rule it assembles.
- `TYPE` owns the theory module's assurance bar; the realization owner owns the
  lattice module's bar. Each bar is a released, versioned policy.
- The **judgment lane, ceiling and blocker** are first-class fields on the claim
  or its linked records, not prose.

These are ownership requirements for the proposed uniform product view, not
new runtime modules or a current construction sequence. Implement only the
assurance and consumer selected by the [current release scope](ROADMAP.md#first-matrix-research-release),
using existing scientific owners. The [early verifier report](reports/verifier-validation-report.md)
retains its bounded historical evidence; it neither qualifies every present
matrix domain nor establishes a released uniform `VERIFIED` view.
