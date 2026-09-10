# Theory review of category construction input

This is a design and implementation audit, not a delivered exporter extension
or new category qualification. It reviews `docs/design/category-proposal-input.md`
at full-chain commit `bceddf4995e3e0ea9be178ffe96ef37d451b1991` against theory
baseline `bea16c7ba523bfe3628137a757f71eca42635d66`. The full-chain worktree was
read only. Current implementation facts belong to [Status](../../STATUS.md);
delivery order belongs to the [roadmap](../ROADMAP.md#parallel-category-to-lattice-development).

## Conclusion

Accept the draft's scientific direction, with the refinements below before
implementation acceptance. Preserve complete original N/F or N/F/R, exact
conventions, identity/proof scope and multiple construction lineages. Keep
construction context separate from physical interpretation and blind numerical
input. Existing categories suffice; no R4 census or new-category discovery is
needed to qualify this interface.

Use the existing artifact references, public evidence owners and task resources.
One optional construction-context index is sufficient; do not add a second
category schema, generic structure registry, receipt hierarchy or prediction
engine. Do not duplicate full F/R in the index or require every optional
structure before a lattice proposal can be investigated.

## Necessary refinements

### Pure reading has a storage-format boundary

The draft supports retained v2/v3 but also requires reads never to construct.
These promises are not equivalent in the current code:

- `finite_symmetry._validate_core` reads recorded proposal closure for v3.
- Historical v2 calls `_source_replay`, which invokes completion through
  `_resolve`; it lacks the recorded construction sidecars.
- `inspect_retained_result` currently returns source/spec/result bytes and
  bindings, not a public general construction-artifact reader.

The first no-construction delivery should cover v3. Preserve the existing v2
category reader and disclose its historical replay behavior. Missing v2
construction bytes are unavailable, not a corrupt category and not permission
to regenerate provenance or rewrite completed evidence. Do not promise a pure
v2 construction archive that does not exist.

### Readable dependencies and provenance are different

V3 retains construction, stratum, ruleset and origin artifacts. However, ruleset
`components` can reference implementation source bytes not included in the
retained proposal inventory. `_closed_proposal` reads the stratum and ruleset,
not every implementation reference nested inside them.

The proposed reader/index must distinguish supplied readable data from
provenance-only references. Every dependency advertised as readable by the
prepared task must resolve to the original bytes; an unavailable required
artifact is a handoff error. Do not turn every historical code reference into
a new source archive or current-code lock. Preserve provenance-only references
with explicit availability, without pretending they are model-readable files.

### A group needs a mathematical role, not just a name

| Role | Necessary meaning and boundary |
| --- | --- |
| Construction group | The group used by a specific construction, with its operation, parameters and map to that construction's labels. It is not automatically a symmetry group of the output. |
| Invertible-object group | Isomorphism classes of tensor-invertible simples, their product and embedding into the actual presentation. All labels belong only when the category is pointed. |
| Categorical symmetry or grading | Its own action/degree maps and applicable coherence data. A fusion-table permutation alone does not establish a tensor or braided action. |
| Microscopic symmetry | A property of the proposed physical model, supplied and checked at the lattice boundary; never imposed by the construction name. |

For example, invertibles in `Rep(G)` are one-dimensional representations, not
generally the elements of G. Tensoring by an invertible object permutes simple
labels but need not be a tensor autoequivalence: it does not generally preserve
the tensor unit. These distinctions follow from
[EGNO, Sections 2.4 and 2.11](https://math.mit.edu/~etingof/egnobookfinal.pdf).
Do not add generic action/coherence machinery for the first V4 delivery.

The proposed V4 `finite_abelian_group` / `fusion_labels` entry is appropriate.
The group is componentwise addition modulo `cyclic_orders`, with unit zero.
Check the coordinate map against the actual complete N, including omitted
zero coefficients, not against a family name. Preserve the presentation label
order separately from generator order. A coordinate choice is not a canonical
category identity or automatically the constructor's original generator choice.

TY's V4 group covers four invertible labels, not its fifth simple object m.
Its group structure therefore needs an invertible-subcategory role rather than
the all-label role. Stacking preserves both factor lineages; a fixed metaplectic
formula or Lie-algebra label does not supply a microscopic group action.

### Fusion-group data does not fix F/R

Keep the exact original p/q or bicharacter parameters and the existing complete
F/R. If exposing a cochain or formula later, state its domain, exact values,
normalization, stored F direction and map to this presentation. Do not call R
a bicharacter for an arbitrary nontrivial-associator gauge, or replace an actual
cocycle representative by an unsupported cohomology-class label. The pointed
constructor uses the explicit associator/braiding setting of
[Braunling's abelian 3-cocycle formulas](https://arxiv.org/abs/2005.05243).

Separate recorded reads from new mathematical enrichment. Reopening checks
recorded joins; a new group-to-N check establishes only that relation. Its
subject must include the exact presentation and exact supplied group/map data,
not the index that subsequently lists the check. Missing or failed optional
witnesses do not refute the category; consumers must not silently use them as
premises. A required premise can block that construction, not all research.

### Matrix data is a subsequent, separately scoped delivery

The scalar exporter does not yet accept matrix or fusion-only categories.
Theory has complete fusion-only evidence and a selected fresh source/parent
metric check, but that is not an implemented no-computation lattice handoff.
`verification.cyclic_near_group.replay_source_parent` reconstructs the entire
source/F correspondence and checks identity Gram matrices. Do not call it on
export or treat its `compatible_unitarity` Boolean as a portable metric witness.

A later supplement can specify the exact recipe `G_ab^c = I_(N_ab^c)` for the
qualified basis and retain the original check/premises. It must distinguish
associator isometry from braiding, rigidity, pivotal and ribbon checks. It
supplies neither R nor a center equivalence. Extend the actual matrix evidence
owner when selected; do not force it through finite-symmetry parameters.

## Bounded observations and acceptance controls

A sub-second in-memory inspection used existing constructors only. No new
pentagon/hexagon verification or retained result was produced:

| Selected construction | N / F / R entries | Invertible labels | Stored nonidentity F |
| --- | --- | --- | --- |
| First strict V4 parameter | 16 / 27 / 9 | All four | 0 |
| Quadratic V4, p=[1,3], q=1 | 16 / 27 / 9 | All four | 14 |
| First braided TY V4 parameter | 28 / 106 / 19 | Four of five | 28 |

For both pointed examples, all six unit-fixed permutations of the nonunit
coordinates preserve every one of the 64 fusion coefficients. Thus a V4
nonunit relabelling is not an adverse group-map control. Accept valid relabelled
presentations; reject a wrong unit, duplicate/out-of-range coordinates, wrong
group law or wrong-subject check. Preserve nontrivial F and exact root choices.

For a proposed abelian all-label map, a bijection to the group plus exact sparse
N accounting can establish the predicate without allocating a dense rank-cubed
tensor: require every ordered pair's unique coefficient-one output to equal
the group sum, and exclude extra nonzero rows. No pentagon replay is needed.

Acceptance also requires original-byte preservation, corrupted/missing
advertised-file controls, unsupported optional-data handling, no constructor or
native process during v3 reads, scoped wrong-map outcomes, and full-chain
resource/indirect-access denial for numerical roles. Delivery, receiving-consumer
integration and publication remain separate. This review implements none of
those new runtime interfaces and leaves existing source and scientific results
unchanged.
