# Physical-parent research: projected interactions and the action on excitations

This dated G/B result connects an explicit physical Hamiltonian to its
strong-field effective interactions and tests the proposed symmetry action.
The enlarged local representation admits the desired block swap, but the
selected projection makes that swap identity on the entire retained color
space. Under the stated dressing/band premise, it therefore cannot implement
the proposed nontrivial anyon inversion there. This stops one construction
argument. It neither excludes the target TQFT nor identifies the trial's phase.

The [prospective protocol](physical-parent-research-protocol-2026-09-11.md)
continues the [microscopic construction result](microscopic-construction-results-2026-09-11.md).
The unchanged complete input is the fixed metaplectic member
`(p,r,kappa,lambda)=(2,1,1,1)` with `so(5)_2` fusion rules: 58 N, 725 F and 47 R
coordinates and its separate positive physical interpretation. Prior checked
condensation gives the Z5 parent metric `q(n)=exp(2 pi i 3 n^2/5)` and effective
inversion. The lattice proposer chooses the enlarged-space route; it was not
the only eligible construction. Scientific artifacts use work key
`lattice-physical-parent-vp9rhlfi`, with clean persistent source `ea637c94`.
Numerical receiving and numerical code are outside this episode.

## A physical trial and its effective operator

The trial uses the previous triangular geometry, periodic identity boundaries
with `Lx,Ly>=3`, and one ungraded ten-state qudit `5 direct-sum conjugate(5)`
per site. The local basis is `(f0,...,f4,bar0,...,bar4)`. Let `U=tau_x`,
`Z=tau_z`, and `Nminus=(I-U)/2`, each tensored with the five-color identity.
For the stated complete weighted Hermitian SU(5) basis `t_alpha`, define

```text
Q_alpha = diag(t_alpha, -transpose(t_alpha))
B_ij = sum_alpha w_alpha Q_alpha(i) Q_alpha(j)
chi_ijk = 4 i [B_ij, B_jk]
H10/J0 = Delta sum_i Nminus(i) + 2 J sum_bonds B_ij
         + kappa sum_CCW_triangles chi_ijk
```

With `E_ab=|a><b|`, the off-diagonal generators are
`S_ab=E_ab+E_ba` and `A_ab=-i(E_ab-E_ba)`, `a<b`, each with weight `1/4`.
The diagonal generator `D_m=diag(1 repeated m,-m,0 repeated 4-m)` has weight
`1/[2m(m+1)]`, `m=1,...,4`.
The actual 138,470-byte lattice document has 26 explicit local matrices and
601 term templates, including complete ordered chiral products and adjoints.
Its definition instance is `3 by 3, Delta=10, J=1, kappa=1/5`; these values are
not a demonstrated topological or controlled perturbative regime. Uniformity
belongs to this trial, not the general contract.

Write `P` for color permutation and `Omega=|omega><omega|`, with
`|omega>=sum_a |a,a>` unnormalized. Independent completeness calculation gives

```text
L = (P-Omega)/4
M = (P+Omega)/4 - I/10
B_ij = L_ij + Z_i Z_j M_ij
```

Projection to `(f_a+bar_a)/sqrt(2)` gives bond `L` and triangle
`4i[L_12,L_23]`. The chirality survives, but the effective Hamiltonian differs
from the original permutation/chirality parent. This difference alone is not
a phase obstruction; the change of microscopic symmetry does not by itself
determine this trial's low-energy TQFT. Multiplying projected factors is not
generally valid: the same-bond product retains `M^2` through intermediate states.

For `kappa=0` and distinct bond supports, the exchange-only second-order term is

```text
H_eff^(2)/J0 = -(2 J^2/Delta) sum_bonds M_ij^2
M^2 = 29 I/400 - P/20 + 31 Omega/80
```

Two orbital defects cost `2 Delta`. Mixed and squared chirality corrections
are uncomputed. A formal cancellation at `J/Delta=-20/31` is outside control
of the small-ratio truncation and is not a proposed established tuning point.
Other quotient geometries would need to preserve parallel bond occurrences.

## Why the selected inversion argument stops

The global block swap is exactly identity on the **whole** projected color
Hilbert space. Equivariant dressing preserves this statement. Alternatively,
an isolated finite band continuously connected to that space cannot acquire
a `U=-1` subspace without losing the stated band premise. The finite-volume
sufficient condition `Delta>2||V||` is not a uniform thermodynamic bound and
is not certified for the definition instance.

Consequently, excitations and Wilson operators within that dressed band cannot
carry the proposed nontrivial inversion through this symmetry. This argument
uses the entire band, not just symmetry eigenvalues of ground states. Other
bands, parameter regimes, projections, local representations, microscopic
actions and direct target constructions remain open. H10 remains research
material; its phase is unassessed. Neither exact solvability nor a prior phase
proof is a requirement for retaining or submitting a candidate.

The formula-level gauged trial adds a physical link qubit and replaces the
bond by `B^g_ij=L_ij+Z_i Z_link Z_j M_ij`. It has the declared endpoint gauge
covariance, star, flux, electric and energetic Gauss terms in an ordinary
tensor-product space. Its first-order projection and exchange-only second
order lose link dependence. This does not prove finite-Delta decoupling:
higher loops and the omitted chirality corrections remain open. This gauged
formula has no new v2 transcription or full-source qualification in this run.

A separate `Hflat` control separates color exactly from orbital/link dynamics;
its stated gauge control sets the electric coupling to zero with positive
penalties. **Conditional** on its color sector realizing the pointed Z5
parent and its Z2 gauge sector being deconfined and untwisted, the product has
twenty Abelian sectors, whereas the target has six. Both have `D^2=20`, the
same conditional TEE and the same chiral central charge modulo eight. Those
quantities alone cannot identify the target. This is a conditional competing
theory, not numerical evidence for the phase of Hflat, H10 or the gauged trial.

## Independent checks and actual source

The reviewer first reads the frozen physical question and reconstructs the
algebra before opening current author code/results. The question contains
suggested identities; this is independent reconstruction of a selected
question, not source-blind discovery. Later source comparisons are separate.

- Exact checks verify the identities for all 24 weighted generators and contract the physical
  triangle through all original intermediate orbital states for every one of
  its 125 retained inputs. All 47 subsequently read author residual matrices,
  including seven nonzero matrices, match independent calculations.
- Reviewer controls distinguish same-bond projection from an incorrectly
  inserted intermediate projector, distinguish the chirality from one quarter
  of the old term, and check all ten SO(5) antisymmetric generators. A separate
  full 100-state one-bond spectrum in double precision matches the exact block
  formulas to `2.85e-14`. This is not a bulk-gap or finite-size study.
- The full 200-state gauged bond satisfies endpoint covariance; omitting its
  link dressing gives commutator norm squared 112. Independent binary ranks on
  three triangular tori give two gauge logical qubits. Product modular data
  support only the conditional comparison stated above.
- The public interpreter matches independently assembled complete formal
  Hamiltonians on `(Lx,Ly,Delta,J,kappa)=(3,3,10,1,1/5)`, `(3,3,0,-2,-3/7)`
  and `(3,4,7,1,1/5)`, plus two complete source columns. No full lattice matrix
  is built. The largest reviewer local operator has dimension 200; the author
  uses sparse intermediate action in a 1,000-state triangle space.
- Two erroneous documents remain mechanically valid and fail physical source
  comparison: doubling the penalty changes a product-state expectation by 45;
  dropping one chiral adjoint yields a nonzero matrix element and Hermiticity
  residual. Definition validity is separate from source fidelity.

The first reviewer source-comparison attempt incorrectly requires zero winding
under identity periodic boundaries. It is preserved. A fresh corrected source
allows winding while checking identity transport, and all three interpretation
cases pass. This was a reviewer assumption, not a model or interpreter defect.

## Actual research, feedback and continuation

Both actual sessions use `gpt-6-astra` with `max` effort, no token cap or weaker
fallback, through the existing local-login route. Credentials and runtime
configuration stay outside Git. The initial research completes in 1,401.688
seconds with eight retained research records, four successful calculations,
one exact-document definition check and seven claims. It revises the preceding
local-representation result with this physical mechanism test. It makes no
physical target submission. The original 97,110-byte readable definition
contains all 601 template identifiers; definition validity retains its
explicit source-fidelity and physical-constraint non-verdicts.

The fresh lattice proposer receives all ten independent findings with their
readable evidence and exact predecessor binding. It completes in 701.571
seconds and retains the seven claim IDs, updating every claim's evidence
wording. Its only calculation is 0.093-second documentary ingestion with the
unchanged decoder; the output equals the prior result exactly. There is no new
physical calculation, repeated model check, model rewrite or submission.
Both runs have zero transport retries and worker errors. Their workers are
disposed before cleanup of idle hosts; that cleanup is not a failed episode.

Independent receiving review reads the entire 24,772-byte response and all
seven formal claim objects. It confirms the conditional band premise, distinct
perturbative orders, formula-level gauging, competing-control assumptions and
correct attribution of reviewer additions. No new mechanism claim appears.
Original delivery inspection confirms the complete input catalogue and recall
listing, and selected full evidence reads; it does not certify understanding.

The existing public handoff reopens 31 principle versions and 1,060 resources,
including four historically unchecked versions. Each prior check remains on
its original subject; the new response receives a separate scoped check.
All 1,028 initial and 1,049 feedback files remain unchanged. Reopening takes
38.043 seconds with inference/native launches prohibited. This closes
`T-FULLCHAIN-PHYSICAL-PARENT`; it retains a checked research experience without
installing a new tool or assigning phase/admission authority to that record.

## Validation and next physical question

No live code, tool, contract or schema change was needed. The initial four
confined calculations complete in 0.123, 1.237, 6.100 and 1.241 seconds. The
independent local checks take 1.357 seconds; the corrected complete formal
source comparison takes 106.609 seconds. Actual input preparation and complete
worker pagination checks pass, preserving 977 prior files and all 29 earlier
principles, including four historically unchecked versions. Read delivery is
not a claim of model understanding. Ordinary G0/G1 had already passed on the
unchanged live implementation `06dd03cb` in the preceding episode; it is not
reported as a new gate run here.

The next construction should advance a physical parent/action or a direct
interacting route using the scoped obstruction, with concrete excitation
content and assumptions. Neither repeating local representation feasibility
nor calculating more target data without a physical question supplies that
increment. This episode establishes no new general construction framework,
improved discovery rate, generated-tool adoption or scientific admission.
The closing theory checkpoint `6bc08cfd` records a selected Z17 source-artifact
qualification, not complete F data, category validity or coverage. Separate
public completion/coefficient work is active. The committed change is reports
and coordination state; this episode keeps its complete frozen input and
imports none of the ongoing theory work. Numerical receiving continues to
await its owner's architecture review.

## Retained evidence

Under the work key above:

- `retrieval-01-attempt1/lattice/research/0001/projection-question.md` and
  `retrieval-01-attempt1/lattice/research/0007/strong-field-derivation.md`
  retain the question and full physical derivation.
  `retrieval-01-attempt1/lattice/research/0003/output-h10-model.json`
  is the unchanged model, SHA-256
  `7aa87f061b736b146e26e3a110366808623f217d610c950b0e5e5b46d6c574a5`.
- `independent-derivation.md`, `independent_check.py` and
  `independent-before-author-result.json` retain the independent reconstruction.
  `compare_author.py`, its failed log, `comparison-correction.json`,
  `compare_author_v2.py` and `author-comparison-result.json` retain the separate
  actual-source comparison and its corrected reviewer assumption.
- `current-review.md` and `current-principle-check.json` retain the ten findings
  on the initial 22,290-byte principle `611e01147d5b4b0fb0d338ddc03aead0c2ef4dff2e42b6dd372bd5c7beec61e2`.
- `researchfeedback-01-attempt1/lattice/research/0003/record.json` is the
  retained 25,734-byte successor, SHA-256
  `82ccc680edd466f6d0e738dbce4b62a85ba51fe45396b5e39c1d2b1d1931ad76`.
  `final-review.md`, `response-scope-check.json` and `reviewed-feedback.json`
  provide the receiving review and public continuation result.
- `reviewed-continuation-task` reopens the next research input. Exact launch,
  original transcripts, frozen inventories, exposure/inspection results and
  `attempt-summary.json` retain execution and documentary scope separately.

Bindings identify the evidence; mathematical derivations and discriminating
controls support its scientific scope. Retention is not admission or release.
