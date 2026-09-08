# Category input for realization proposals

This increment makes complete retained category data available to a human or
model proposer without depending on the two selected records in the
[pointed target walkthrough](examples/pointed-target-study.md). It implements
the first handoff in the [realization design](realization-protocol.md), using
the existing theory evidence owner. The output layout is a development view,
not a newly registered scientific contract or an admission record.

## Supported input and public boundary

`autotqft.realization.category_input.export_category_input(retained_root)`
calls `autotqft.evidence.finite_symmetry.reopen` and then
`inspect_retained_result`. It accepts the complete scalar braided results
supported by that reader, including its v2 and v3 storage formats. No category
name, selected target, proposal method or two-record allowlist is used by the
exporter. The reader's existing domain restrictions still apply.

The call checks recorded complete-presentation, proof and identity joins. It
does not execute a new independent verifier. Missing or changed evidence
causes the read to fail; it never produces a negative category verdict or a
partial successful export. The original retained root is read-only; the CLI
rejects output inside it, including through a directory symlink.

The exported JSON contains:

| Field | Content and purpose |
| --- | --- |
| `retained_result_reference` | Existing path-free binding to the original terminal bytes. |
| `retained_result` | Full original result document, including the scoped braided identity, constructor route, proof references and recorded artifact inventory. |
| `source_candidate` | Full original candidate, preserving method labels and declared origin. |
| `source_parameter` | Full exact construction parameter; no reduction to a family name. |
| `complete_presentation` | All original N/F/R data and presentation metadata, including exact algebraic-root choices. |
| `presentation_summary` | Rank, ordered labels, unit and stored coordinate counts for quick inspection. Counts include stored coordinates, not omitted strict-unit entries. |
| `presentation_conventions` | Meanings of the stored coordinates and their normalization; construction coordinates do not impose microscopic symmetry. |
| `physical_interpretation` | Explicitly unassessed by this exporter; the checks required for the selected study belong to the target interpretation. |

The JSON view embeds the three category input documents losslessly. The
Markdown view includes a concise summary and the same complete JSON, so its
readable claims can be checked against the actual input. Original references
bind original bytes, not Markdown or newly pretty-printed JSON. Keep the
retained root to resolve the proof, identity and construction artifacts: the
export is not a standalone evidence archive. Larger data may later need an
indexed, reference-based view when an actual consumer demonstrates that need.

## Category evidence is not yet a physical target

Coherent N/F/R and a scoped braided identity are useful proposal input. They
do not alone select a unitary ribbon interpretation, a bosonic or spin TQFT,
an absolute chiral response, or a microscopic realization. The generic export
does not derive S/T, dimensions, entropy constants or ground-space counts.
Its unassessed status is not a claim that the required structures do not
exist or that no realization is possible.

The existing pointed example supplies additional checked positive ribbon
structure before deriving its discriminators and conditional entropy
prediction. That bounded interpretation remains available; broadening it
requires a concrete mathematical profile and tests, not merely accepting more
family names. Target predictions, study settings, observables and assessment
remain outside `lattice-model@v2`.

Complete matrix presentations, F-only categories and external-native records
need their own compatible public read boundaries. Do not coerce them into
finite-symmetry parameters to make this exporter accept them. In particular,
external field validation alone must not become complete N/F/R qualification,
and an imported record must retain its external provenance. These interfaces
can be added independently of high-rank category production; no new discovery
or full external-database census is required for development targets.

## Next consumer

Use this input with a qualified target interpretation and the existing
`HamiltonianProposal` responsibilities: an explicit proposed formula or model,
construction input/output relation, applicability assumptions and competing
explanations. Keep formula-to-contract normalization reviewable against the
original proposal. The released lattice interpreter checks mechanical model
meaning; separate checks must assess Hermiticity, imposed constraints and any
effective-model approximation.

Then bind the candidate to an existing numerical consumer and a cost-staged
study: physical-definition checks first, low-lying spectrum and ground-space
splitting/isolation across feasible sizes and geometries next, followed by
selected discriminating measurements. S/T applicability, entropy region/state
requirements and alternative TQFT hypotheses retain their existing owners in
the [consumer requirements](lattice-contract-consumer-requirements.md).
Failure, unavailable capability and inconclusive evidence remain distinct
from a physical refutation. This increment implements the category input;
automated model proposal, normalization and numerical feedback remain open.

Commands and focused validation are in
[Install and operate](../INSTALL_AND_OPERATE.md#category-input-for-realization-proposals).
