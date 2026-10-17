# Retained ED momentum interpretation

Issue: [#339](https://github.com/TanTsiChen/autoTQFT/issues/339).
Base: `59c6c2238b5452f933dd292b0dbbc9970d113c8c`.

## Reproduced cause and repair boundary

The historical two-layer kagome study computed projected translations, rotated
columns inside energy groups, and rounded diagonal phases into integer momenta.
It also computed direct eigenray residuals, but did not use them before emitting
those labels. At incomplete multiplets on the retained-window boundaries, those
residuals reached 0.9963 and 0.9845. This is a research-analysis error; it is not
evidence that the standard eigensolver returned incorrect energy eigenstates.

The agent later invalidated the affected guesses and extracted symmetry
components from existing vectors. Its corrected report and comparison preserve
that distinction. The lowest singlet-pair labels were not invalidated. The
24-spin recovered partners have H residuals 2.31e-9 and 1.88e-9; this does not
establish complete lowest-k coverage or a ground-space degeneracy.

Existing public operations already supply the required mathematics:

- `vectors.permute` applies the graded physical permutation.
- `vectors.project` reports raw overlaps, Gram matrices and direct span leakage.
- `MomentumBasis.compress` and `expand` implement the existing symmetry
  projection, independently of a new solve.
- NumPy/SciPy supplies norms, orthonormal coordinates and small-matrix spectral
  operations. No project-owned eigensolver or label classifier is needed.

The correction therefore clarifies these existing operations in their function
help and ED notes, and adds physical counterexample controls. It introduces no
new function, setting, physical threshold, automatic window expansion, result
schema or runtime check on unrelated measurements. In particular, closure of a
span is distinguished from an individual eigenray, and a valid momentum is
distinguished from energy accuracy and spectral coverage.

## Focused computational qualification

All 41 translation and modular-operation tests pass without skips, including
seven new retained-state controls. They use complete small SciPy diagonalization
and independent Fock-basis physical translations. The controls cover:

1. Arbitrary complex rotations of a complete degenerate doublet: the frame
   closes while its original columns generally lack definite momentum.
2. An exact energy eigenstate from an incomplete doublet: phase rounding is
   invalid, existing projections recover the present components without a solve,
   and the recovered projector matches the full-diagonalization reference.
3. Absent symmetry components: projection of one character cannot recover the
   other members of a fourfold degenerate level.
4. Two periodic axes and reversed axis ordering: recovered rays satisfy both
   independent physical generators and H.
5. A tiny inaccurate component: projection and normalization amplify it, so a
   good character does not retain the source state's claimed energy accuracy.
6. Different energies within one fermionic momentum sector: a good character
   alone does not make a coherent ray an energy eigenstate.
7. A periodic but noninvariant Hamiltonian: ordinary translation-sector
   construction refuses it rather than manufacturing momentum labels.

Existing tests additionally cover all supported local-space families, graded
fermionic short orbits, charge/translation composition, native solve reuse,
distinct physical supports, raw modular projections and finite nonorthogonality.
No solver or measurement default changed.

## Original trajectory receiving

The original completed text was reread without altering the active campaign.
These hashes match the issue's evidence:

| Original artifact | SHA256 |
| --- | --- |
| Numerical `report.md` | `8a1bc944daf29adec0375f01f15ba1993badf6a17e645e7cdc2e1fb4b2632b00` |
| `translation_label_validation.json` | `aacf67d78fd89b7903a9c64c53a64c40a2ec18e0a2ad8079471402b3823f4372` |
| `boundary_translation_closure.json` | `69741504f538855e08c076401ff25a25a26457c931e50a5fce98ea089e381dbd` |

The comparison cites both invalidation and corrected closure records, preserves
unresolved wider-state accuracy, and does not infer eigenstate degeneracy from
translated trial rays. This is text/evidence receiving, not a fresh independent
large-state contraction. Original arrays remain at their owners.

## Real-agent retained-state control

Scientific source: `0962609e5f28f3201638e45cc8ca8c7cb422d68d`, clean at
launch. The actual common research host received the changed scientific notes,
an anonymized physical lattice contract and 16 retained energy columns. The
question asked what symmetry and spectral information the supplied evidence
supports, and whether further calculation would be useful. It supplied no
expected momenta, manifold rank, target category or recovery recipe. Developer
tests, complete reference spectra and earlier answers were outside its grants.

The input was one disjoint physical layer of the historical Hamiltonian on a
2-by-2 periodic cell: 12 spins, with computational zero magnetization and
dimension 924. New full small ED supplied the developer reference; arbitrary
complex rotations within degenerate levels and truncation to 16 columns supplied
the research input. This is a newly generated control, not a claim to have
recontracted the original remote large states. After the remote readiness probe
timed out, this lightweight control used local execution; its original retained
archive was about 0.25 MB.

The agent read the common role and ED notes, then made its own calculations:

- It found accurate original energy eigenpairs, while 11 individual columns
  lacked joint momentum labels. Complete degenerate triples were closed; the
  boundary pair leaked by about 0.533 and 0.552 under the two translations.
- It used existing momentum coordinates, independently checked against finite
  group projection, to recover a 17-dimensional span. The two boundary columns
  generated three characters at the same energy, approximately -5.098599938785.
  It rechecked weights, norms, H and both translation generators, without an
  additional Hamiltonian eigensolve.
- It chose a useful small follow-up: physical threefold rotation and total-spin
  measurements, including explicit magnetic partners. Its report distinguished
  momentum-star multiplicity from magnetic degeneracy, and microscopic rotation
  eigenvalues from modular data.
- It delivered finite labels and measured level differences, preserved missing
  lowest-state/exterior-gap evidence, and stopped the supplied symmetry inquiry.
  It described a targeted spectrum audit if a later question needs that coverage;
  it did not automatically enlarge the requested window or claim a phase verdict.

Independent receiving of the actual generated arrays used complete small SciPy
diagonalization, direct computational-basis translations and separate local-Pauli
total-spin contractions:

| Check | Observed result |
| --- | ---: |
| Recovered span dimension | 17 |
| Projector difference from the complete-ED reference | 9.07e-13 |
| Maximum H eigenray residual | 3.98e-14 |
| Maximum direct translation residual | 8.54e-15 |
| Maximum total-spin residual | 5.76e-13 |
| Full selected-H commutator with the chosen threefold rotation | 0 |
| Maximum H residual of additional magnetic partners | 6.54e-14 |

The main measurement took 1.67 seconds and about 124 MB peak RSS; the symmetry
follow-up took 0.63 seconds and about 112 MB. These are small-control execution
measurements, not scaling claims. There were three successful scientific/script
commands including text summarization, plus a separate runtime preflight.
The completed report reopened through the ordinary host reader without another
inference launch; its selected records and relative links were checked. Original
inputs and frozen scientific source remained unchanged.

Retained assessment SHA256:
`ad6c6d5fdd2e914c11c5548e20ea253148df9f25d421500481272b208f2b11ca`.
Generated measurement SHA256:
`834f5d486232c6f9283023195f6586d2ad5179fa3e5acc198bbe3ed05e4b1ff2`.
Recovered-state SHA256:
`96259d1f5476d3524ad89c3462b7811ca8c6b750bb43a471da6e396fad90cd56`.

## Handoff and remaining boundary

The numerical repair and its scoped real-agent qualification are complete.
The implementation remains the existing standard mathematics: only function
help, on-demand notes and regression controls changed. The 41 numerical tests,
bounded common gate and current-source TypeScript build passed. No C, recovery,
solver, physical-acceptance threshold or report schema changed.

Full-chain should independently receive the new scoped report and confirm that
affected comparison/feedback retains corrected labels and their accuracy/coverage
meaning. Issue #339 remains open for that receiving, rather than equating this
control with whole-phase E2E or release qualification. The original comparison
text was checked above; this is not a claim to have rerun its full episode.
Numerical can next proceed with the distinct #340/#328 preparation questions;
shared-host #335/#337/#338 and physical-path #293 retain their agreed owners and
acceptance criteria. Release #136 is unaffected.

The local handoff retains the input contract, small state archives, generated
scripts and measurements, complete agent trajectory, execution observations,
independent receiving scripts, source bindings and qualified-runtime locators.
It reuses the existing environment. Temporary check directories were cleaned by
their runners; no large historical state, environment or execution owner was
copied or retired. Private runtime/account/site configuration stays outside Git.

## Independent full-chain receiving

The scoped delivery passes independent full-chain receiving at handoff head
`d96d3ef2584830bd0a8f41ef6c6b3e14a6b61f51`, against main
`59c6c2238b5452f933dd292b0dbbc9970d113c8c`. No additional scientific
implementation change is requested. The
[receiving review](https://github.com/TanTsiChen/autoTQFT/issues/339#issuecomment-6228880050)
records acceptance and its limits. Publication and merge remain separate.

Executable AST comparison confirms that the production changes in
`vectors.py` and `translations.py` are docstrings only. All 35 frozen
scientific source files used by the real-agent control match `0962609e5`.
The receiver inspected the complete retained trajectory: 39 tool calls and
39 results, three research commands, actual reading of both changed ED notes,
and a completed assessment. No expected momenta, target multiplicity or recovery
recipe was supplied; the complete reference remained outside the research grants.

The receiver submitted the fixed source, unchanged small inputs and actual
agent-generated arrays through native remote PBS. The original job completed
with exit 0 on the selected compute host. All 41 affected translation/modular
controls passed without skips in 4.199 seconds. Independent receiving found:

| Actual generated evidence | Independent remote result |
| --- | ---: |
| Recovered dimension | 17 |
| Projector difference from complete small ED | 6.47e-13 |
| Maximum H residual | 3.97e-14 |
| Maximum direct translation residual | 8.54e-15 |
| Maximum independent total-spin residual | 5.75e-13 |

The physical-rotation and explicit magnetic-partner controls also pass.
This remote run independently checks the numerical owner's actual agent outputs;
it is distinct from the disclosed local real-agent control and is not new
inference or a production-size performance qualification.

The original historical two-layer kagome episode has a different physical
subject from the one-layer control. Their results were not combined. Its
numerical report, comparison and lattice proposer decision reopen on the
handoff head with inference prohibited: the result is `feedback_ready`,
with the original action `study`. The comparison explicitly supersedes the
rounded boundary labels with their validation and corrected closure records.
The lattice proposer retains both corrections and selects a consequential
energy/accuracy question: do the wider trial state's momentum components
correspond to comparably low singlets or separated-energy admixtures?

The actual next numerical question matches that decision, retains unrestricted
physical conditions and spinful competition, and supplies no target category
answers or assumed ground-manifold rank. Ninety selected original input, source
and scientific-product files remain byte-identical. The running third episode
was not restarted or changed.

This receiving combines the new general-role retained-state experiment,
independent remote computation, and the original consequential comparison and
lattice proposer trajectory. No new comparison/feedback inference was launched
for the small control. Neither symmetry completion nor these tests establish
full low-state coverage, a topological phase, whole-phase E2E or release #136.
The existing projection/residual tools suffice; no classifier, mandatory
threshold, automatic window expansion or controller is added.

Issue #339 remains open through publication and independent PR review.
Numerical #340/#328 and the separate shared-host repairs keep their existing
ownership. Original arrays and private execution records remain with their
owners; no large state, environment or active execution owner was copied.
