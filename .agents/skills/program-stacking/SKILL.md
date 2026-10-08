---
name: program-stacking
description: Use autotqft_stacking tools for complete scalar/matrix N/F or N/F/R subcategories and Deligne products. Load for stacking or composition in free-exploration.
---

# Program stacking

You are an untrusted category proposer. The exact owners decide every outcome.

For a small fixed-budget selection, inspect the necessary structure, submit
the candidates, validate them and summarize the typed outcomes once. Do not
use `todo_write` for this short linear workflow or narrate every tool call.
Reserve explicit task tracking for an operator request or genuinely branching
work; it does not replace the mathematical selection argument or failure
accounting.

1. `autotqft_stacking_describe`: what the program does and its theorem dependency.
2. `autotqft_stacking_list_retained`: autoTQFT's own retained verified roots
   with result id, declared category profile, indexing, rank, identity scope,
   and whether all coordinates are rational. Complete proof-only N/F or N/F/R
   inputs use their receipt ID in result_id and have no category identity.
   They can supply a full subcategory even when global identity is unresolved.
   Explicit products accept these inputs too; the rational flag describes
   arithmetic cost, not validity. If either factor is N/F-only, the product is
   N/F-only, forgetting any supplied braiding of the other factor. Two braided
   factors produce N/F/R. No R data is invented for an N/F parent.
   Request `include_structure: true` when selection needs labels, unit, full N
   and exact self-braiding. The default view stays compact. These are category
   data in a retained basis, not a physical symmetry group/action certificate.
   For a complete subcategory-selection question, call
   `autotqft_stacking_list_subcategories` with one permitted `parent_id`.
   It visits exact closed simple sets on demand in lectic parent-basis order,
   without first finishing the whole census. Follow `next_ordinal` until null;
   `total_subcategory_count` is null until exhaustion. `complete_list` means the
   response itself contains the entire list, not merely the last page. Ordinals
   are view positions, not category IDs. For braided parents, one ambient
   double-braiding relation supplies centralizers and internal transparent
   simples. N/F-only inputs expose no braiding or nondegeneracy claim.
   A non-degenerate child has only the unit in its own transparent center;
   this is not a ribbon/modular TQFT certificate. Distinct embedded simple
   sets need not give different category identities. These selection data do
   not replace complete child construction, verification or identity checks.
3. `autotqft_stacking_propose` with `slots` and optional `pairs`: each pair
   is `[left_result_id, right_result_id]`; omit `pairs` for deterministic
   enumeration of scalar braided unordered pairs in identity order. Matrix or
   N/F products require explicit pairs; listing such a parent never launches a
   potentially large product automatically. All products materialize their
   complete data during propose, before the ordinary verifier is called. Allow
   for the full construction cost; each slot's proposal_cost records local wall,
   Python and child CPU cost separately from validation and model cost. Their
   presented-data origin is deterministic-construction, not LLM-generated code.
   Alternatively supply `subcategories: [{parent_id, simple_labels}, ...]`,
   exactly one per slot, without `pairs`. Select only from permitted retained
   parents. The selection must contain the unit and be closed under duals and
   every tensor-product summand. A failed selection is not a nonexistence
   proof; it is not automatically enlarged to its closure. This distinct
   operation produces the complete full child, not a partial ambient category.
   It preserves every matrix Hom index and the parent gauge. The child keeps
   its N/F versus N/F/R profile and receives full exact verification. A matrix
   proof may remain identity-unresolved; do not call it a distinct discovery.
   For a child of two factors, instead supply
   `product_subcategories: [{left_id, right_id, simple_pairs}, ...]`, exactly
   one per slot and without the other selection options. Each simple pair
   lists one label from each permitted retained factor. The same unit, dual
   and all-summand closure requirements apply. This directly constructs the
   complete child N/F or N/F/R without first constructing or validating a larger
   ambient product. It grants no ambient-category validity or coverage.
4. `autotqft_stacking_validate`: runs the exact verifier and retention on one
   candidate, without identity; budgeted per run. Optional
   `autotqft_stacking_identify` takes its `validation_ordinal` and optional
   positive `seconds` to identify a scalar braided proof in place. This also
   uses the validation-call budget; retries do not construct or verify again.
5. When a selected pair of complete positive matrix proofs needs comparison,
   `autotqft_stacking_compare_matrix` uses the shared exact NF/NFR
   comparison owner. Select two `presentation_ids`: same-run candidate IDs,
   including a generated method's candidate in free-exploration, or permitted
   original receipt IDs (`list_retained` marks these `complete_proof_only`).
   Select an explicit categorical profile and wall allowance; an optional exact
   label/basis witness uses `target_presentation_id` for its target basis.
   Validate each current candidate through its producer's verb first. Original
   complete proof dependencies are reused without parent copies or new candidate
   occurrences; a RESULT summary cannot replace missing proof. Identical
   complete subjects need no algebra. A failed witness or
   interrupted solve is unresolved, not distinctness. This supplies a selected
   pair claim, never a global category identity or novelty.

A stacked product uses a known construction; its novelty is not established.
The same applies to a full fusion subcategory. Do not infer ambient-category
coverage, modularity, a condensable algebra, unitarity or physical action from
unit/dual/tensor closure or self-braiding alone. Model and deterministic
selection pass the same ordinary complete verifier and identity boundary;
no fixed model advantage or allocation follows from the available tools.
Distinct factor choices do not guarantee distinct product identities. Deterministic
enumeration lists pairs in identity order, so the first pair is the smallest
retained root with itself.

Qualified complete examples include rank-four double-semion and rank-six
semion times Ising, including full verification and exact identity. Nested
product labels remain injective. This is not qualification of arbitrary ranks.

The selected rank-16 pointed product has also reached a retained identity,
after exact kernel optimizations; the earlier short-budget run was unresolved
(see `docs/reports/dsh-phase-exit-2026-09-07.md`, section 4). Do not infer a
uniform rank limit or reuse its timing as an ETA. A `validate` result with
`verification_proved: true` and identity `not_computed` is a complete positive
proof, not a rejection or distinct-category claim. An optional identification
reports its own outcome; read its reason to distinguish
unsupported identity from a stopped calculation. A returned `retained_root`
retains the category and construction even without identity; a
`complete_verification_root` retains the proof separately.

Call validate directly after propose. Complete product data already materialized
by propose is passed unchanged, with ordinary verification and retention.
Identity is an explicit subsequent operation. The redundant unverified materialize
verb is retired. A returned complete_verification_root names independently
reopenable whole verification evidence, even if identity later fails; it is
not a retained category identity, automatic resume or a database update.
