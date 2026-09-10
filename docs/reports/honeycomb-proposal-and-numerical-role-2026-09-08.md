# Honeycomb proposal review and independent numerical role

This dated report follows the [first actual authoring pilot](local-codex-auth-lattice-pilot-2026-09-08.md).
It qualifies selected formula/action and effective-model subclaims and a
separate numerical planning/execution/initial-analysis role. It establishes
no topological phase, thermodynamic limit, novelty or scientific admission.
The original proposal and authoring records remain immutable.

## Physical definition and independent review

The retained formula uses ordinary qubits A and B in each honeycomb reference
cell, Pauli matrices X, Y, Z, primitive vectors
`a1=(sqrt(3)/2,3/2)`, `a2=(-sqrt(3)/2,3/2)`, and basis positions A=(0,0), B=(0,1).
For cell-coordinate shifts `u=(1,0)`, `v=(0,1)`, its Hamiltonian is

\[
H/E_0=-\sum_n\left[J_z Z_{nA}Z_{nB}
 +J_x X_{nA}X_{(n-u)B}+J_y Y_{nA}Y_{(n-v)B}
 +h_z(Z_{nA}+Z_{nB})\right].
\]

The submitted point is `Jz=1`, `Jx=Jy=1/4`, `hz=1/262144`. The original
specimen is a periodic 2-by-2 array of reference cells; the retained extension
allows extents at least two and omits outside bonds on open axes. All local
states have even parity; no fermionic ordering or JW string is required for
this particular spin model. The local matrices are Pauli matrices, not spin
operators divided by two.

The claim-scoped [checker](../../prototype/autotqft/realization/honeycomb_proposal_check.py)
binds the retained source and model bytes. Its independent transcription
enumerates the displayed physical sums and applies bit flips and the phase
`Y|b> = i*(-1)^b |1-b>` without using interpreter coupling domains. It compares
every product-basis column, not sampled matrix entries, for shapes 2-by-2,
3-by-2 and 2-by-3 under all four combinations of open/periodic axes:

- Twelve instances and 33,792 columns agree exactly; dimensions are 256 or
  4,096. Geometry, factor order, local matrices and exact Hermiticity pass.
- Seven mechanically valid altered definitions are detected: XX sign,
  spin normalization, extra Hermitian conjugate, Y replaced by X, omitted
  field, wrong neighbor and shifted basis position.
- Five exact dimer-projection identities pass. With aligned ZZ dimers as
  effective qubits, both physical Z operators project to tau-z, so the
  projected field is `-2*hz*tau-z`.

This is an independent review of a particular transcription, not a general
LLM-formula parser or proof over all model parameters and sizes. The complete
selected check took approximately 13.67 seconds without diagonalization.

## Effective-model subclaims

For positive Jz and zero field, the checker sums all 24 orderings of four
distinct weak bonds around one bulk loop on all sixteen aligned four-dimer
states. The connected local contribution is
`-Jx^2*Jy^2/(16*Jz^3) * Q`, with `Q=Z0 Y1 Z2 Y3` in the explicit effective
basis. This agrees with the fourth-order scale in
[Kitaev's honeycomb construction, section 5.1, equation 37](https://arxiv.org/pdf/cond-mat/0506438v3).
The code checks the local operator and sign independently of that citation.

There is also a second-order two-bond winding process when the corresponding
periodic extent equals two. The exact local path sum gives
`-Jx^2/(2*Jz) * tau-x(0)*tau-x(1)` per unordered pair. At the selected point
this coefficient has magnitude 1/32, whereas the bulk fourth-order scale is
1/4096. Applying only the bulk plaquette term to the tiny torus would therefore
omit a much larger allowed finite-geometry contribution.

These checks do not construct the complete finite effective Hamiltonian:
other terms, energy shifts, higher orders, finite winding and field-dependent
corrections remain outside the checked proposition. There is no remainder
bound or stability proof for the submitted nonzero-field model. The local
mechanism checks must not be converted into a phase verdict.

## Separate numerical execution

The new [numerical role](../design/numerical-input.md#separate-numerical-session)
uses the existing dense reference through five verbs: describe, read, plan,
run and analyze. It receives only the anonymous physical model and numeric
resource/quality policy. Source formula, target category, expected degeneracy,
proposer mechanism and this review stay outside its catalogue. Its fixed task
asks for an independently planned finite study and frozen initial analysis.

The [previous hu-worker review](lattice-ed-input-conformance-2026-09-07.md)
qualified a particular uniform intracell density example, not an XX/YY bond
solver. This study therefore uses the existing finite reference consumer; it
does not broaden that hu-worker qualification or replace the numerical
implementation workstream. No lattice-contract fields or new general ED
algorithm were added. Further registered numerical capabilities can enter
through the numerical owner when their supported inputs and quality are
qualified.

The actual model planned all three instances before executing any of them.
It retained the supplied couplings and used the complete unreduced product
basis. All runs returned `computed` and passed full-eigenbasis diagnostics.
The one-session policy allowed at most three runs, six cells and dimension
4,096, with quality tolerance `1e-8`. Those numbers are this test's selected
budget; they are neither production defaults nor physical phase thresholds.

| Instance | Dimension | Matrix assembly / diagonalization / quality (seconds) | Observed low-energy structure |
| --- | --- | --- | --- |
| 2-by-2, periodic both axes | 256 | 0.086 / 0.012 / 0.002 | Resolved unique lowest level; the first two levels span 0.00657271 with following gap 0.10541934 |
| 2-by-3, periodic both axes | 4,096 | 2.009 / 37.790 / 4.688 | Lowest three levels are unresolved within diagnostics; their following gap is 0.00243200; the broader four-level prefix is split |
| 2-by-2, periodic axis 0 / open axis 1 | 256 | 0.073 / 0.012 / 0.002 | A very narrow quartet spans about 7.51e-9 with following gap 0.06063565; its lowest level is nevertheless resolved |

All energies and differences are in E0. The maximum eigenpair residuals are
approximately `7.1e-15`, `6.5e-14` and `8.0e-15`. Complete-basis diagnostics
estimate ordered-energy errors near `3.2e-13`, `5.3e-12` and `3.1e-13`;
these are floating-point diagnostics, not rigorous interval enclosures.

Every spectral prefix, including competing wider bands and the terminal
prefix with no exterior level, is retained. The initial analysis distinguishes
internal splitting from exterior isolation and does not select a desired
multiplicity. In particular, the quartet width being below `1e-8` does not
make it exactly degenerate: that tolerance controls numerical quality, not a
physical classification. Hamiltonians, eigenvalues, eigenvectors, costs and
quality remain bound to the frozen plans. The large array archive is about
537 MB; archive size is not peak working memory.

Only one extent changes in the two-size comparison. Aspect ratio and parity
also change, and the other extent stays two. These data support no controlled
two-dimensional finite-size extrapolation or geometry-independent ground
manifold count. The agent explicitly leaves short loops, symmetry, dimer and
boundary effects unresolved. No local-indistinguishability, correlation,
entropy, modular or dynamical observable was computed. The frozen analysis
neither establishes nor rules out topological order.

## Runtime isolation and controls

Inspection of the pinned DSH loader found that empty scratch alone still
permits automatic user/project skills and ancestor instruction files. The
scientific bundle now disables those ambient loaders and exposes only the
explicitly copied program skills. Shell, general files, web, delegation and
other scientific roles remain unavailable to the numerical session.

The actual-CLI composition test places synthetic target data in source
metadata, an outside file, ancestor AGENTS instructions, and user/bundled skill
roots. None enters the corrected exported session. It also exercises denied
cross-role tools, traversal, indirect references and unregistered skills,
executes a real small matrix, and freezes analysis. An intentionally unsafe
overlay re-enables the native ambient loaders and exposes the same marker.
This positive control demonstrates that the exclusion test detects this ingress.

The three-run model pilot above was frozen before the ambient-loader repair.
Its exported context lists only the numerical program skill, and its numerical
resources contain no target input; it qualifies the observed study, not the
corrected loader configuration. A second actual model session used the
corrected profile with synthetic target instructions and skills outside its
catalogue. It completed one 256-dimensional baseline, read the complete
physical inputs, spectrum and every prefix, and froze analysis. The external
marker and skill name are absent from its full exported session. It finished
in approximately 250 seconds with twenty recorded tool calls, including the
policy canary, and no numerical execution failure. A one-run policy was
sufficient for this context qualification; the larger calculation was not
repeated.

The first pilot's oversized spectrum read triggered the host's 50,000-byte
spill preview. The transcript shows its retained head/tail plus subsequent
catalogue reads covering the missing interval; its claimed complete spectrum
inspection is supported, whereas only selected prefix ranges were inspected.
The current reader additionally bounds each page to 8,000 characters and
returns the actual continuation offset. This transport change was qualified
after the model sessions by escaped-text pagination and actual-CLI controls;
it does not truncate stored scientific arrays or restrict total readable data.

These controls qualify the stated model-facing capability boundary with
trusted host code. They are not an OS sandbox for malicious plugins or
arbitrary generated programs, which are disabled. Recognizing physics from a
Hamiltonian remains possible.

The role preserves `unavailable`, physical-check failure, numerical-quality
failure and implementation failure separately from a computed result. Its
analysis freezes all attempted runs, including failures. Freezing prevents
subsequent plan/execution/replacement in that session; a later target-informed
study needs its own context and records. No universal numerical acceptance
score or DB admission rule is introduced.

Fifty-four focused Python cases passed across the physical exporter,
reference consumer, lattice/numerical roles and worker, including the final
ten numerical-role cases. Thirty-one TypeScript cases and the build passed;
the numerical actual-CLI control passed again after the page-bound change.
Lifecycle, development-entry and validation-policy checks passed. The privacy
scanner's twenty self-tests, scoped changed-file scan and local Markdown
target checks passed. These are focused development checks, not a new full
scientific gate or production ED qualification.

## Retained evidence and remaining boundary

Runs use fresh external roots and frozen source copies from branch
`integration/category-realization-loop`, based on
`dc2f13e35ae19b98032b5b710fbae3b2b04922a4` plus captured changes. The three-run
pilot and the corrected-context pilot each captured 7,531 source/build files,
rechecked unchanged. Their complete numerical bindings also pass: nineteen
and seven resource references, respectively, plus both input bindings per
session. Exact credential-value/account-path scans of the 39 and 27 retained
runtime files found no matches or credential-file copies. The three-run
pilot's initial launch
failed locally before inference because the pinned package manager was not on
PATH; that attempt was retained, and a fresh launch corrected the environment.
No backup account was needed. Local authentication and deployment settings
remain outside the repository.

| Artifact | SHA-256 |
| --- | --- |
| Original physical model | `71c0e964415e746cd7d68f139e2d3abd38d6c2724fdd98b33b08cfb5fe86340a` |
| Original source formula | `3dabe04c963ab4e0365c5ec2b5aab0e2b55f743e8dfd51c0595437d806aa9a8d` |
| Independent conformance result | `0ec6241ce310df2c8bcb2a567b8dc8ffaaa54a192a9e5cac5f0c8881b2f1a078` |
| Anonymous numerical model | `34c5e38a7ad5373dd12a02ad232d73982b65aee21b93138bf7221e70d600792b` |
| Three-run source/build inventory | `23252f02c50b5e457e15cd238cfe1184522f2b6e0e1a7393b4b1fc154852738c` |
| Three-run host manifest | `93b28aac0294bed9a42ce305c28463b0d82b0f3748dd7ee4b7ecc859ddeec4bd` |
| Frozen initial analysis | `35028eab545990a6fd5430adb460a0cce7db72ae1f203e2a320a0530ca223907` |
| Corrected-context source/build inventory | `57951c9e01d9230e6169a2170ed0fded2713aaf200c0228d144e25a739b9445a` |
| Corrected-context host manifest | `8bec1ea8a50e879e4389d63bd52850f30a7ce1464f115960d7defb89a4e3d262` |
| Corrected-context frozen analysis | `091fce15154de56df025d5cd75d7d55fc5948157571626a2b9989f2f275de5c5` |

Bindings identify retained evidence; they do not prove its scientific claims.
The next integration boundary is separate target-aware comparison of these
unchanged observations, followed by a retained lattice-proposer response.
The category proposal/completion/verification feedback connection also remains
part of the first complete episode; neither a new category nor exhaustive
rank/ring enumeration is required. See the [roadmap](../ROADMAP.md).
