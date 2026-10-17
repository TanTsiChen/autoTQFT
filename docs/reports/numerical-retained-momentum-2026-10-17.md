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

## Remaining receiving

A general-role retained-state research control on the changed notes is still
needed before claiming improved agent use. It must make its own applicability,
label and further-calculation decisions without expected momenta or target rank.
Independent receiving of that new result and affected downstream use remain
separate from the passing deterministic controls. Issue #339 stays open until
the scoped receiving is complete; #328/#340 and release #136 are unaffected.
