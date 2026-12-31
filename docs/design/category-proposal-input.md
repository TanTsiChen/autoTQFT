# Category input for realization proposals

A lattice proposer can use a verified presentation without access to the
original search session. The category export binds the data to their proof.
A physical interpretation can then supply predictions for a specified
question. Keep these inputs separate when preparing a task.

<details>
<summary><strong>Contents</strong></summary>

- [Supported input and public boundary](#supported-input-and-public-boundary)
- [Construction information through existing owners](#construction-information-through-existing-owners)
- [Additional construction inputs and scoped relations](#additional-construction-inputs-and-scoped-relations)
  - [Explicit original property evidence](#explicit-original-property-evidence)
- [Category evidence is not yet a physical target](#category-evidence-is-not-yet-a-physical-target)
  - [First-release interpretation boundary](#first-release-interpretation-boundary)
  - [Implemented scalar interpretation profiles](#implemented-scalar-interpretation-profiles)
  - [Supplied matrix unitary/ribbon interpretation](#supplied-matrix-unitaryribbon-interpretation)
- [Category-program output to a proposal task](#category-program-output-to-a-proposal-task)
- [Proposal and assembly consumer](#proposal-and-assembly-consumer)

</details>

- Use the [pointed example](examples/pointed-target-study.md) to trace a
  concrete choice of target through an early study.
- Use [category-level qualification](categorical-refinement-profiles.md#category-level-topological-qualification)
  to interpret an original proof, or the [profile interface](#first-release-interpretation-boundary)
  when its assumptions apply.
- For independently specified theories, keep the source, conventions and
  assumptions with the target. The [comparison role](realization-protocol.md#agent-roles-and-information-boundaries)
  can reason from these inputs without a prior category search.

This document describes the category export and its consumers. The
[operating guide](../guides/lattice-models.md#category-input-for-realization-proposals)
gives the commands.

## Supported input and public boundary

`autotqft.realization.category_input.export_category_input(retained_root)` uses
the shared `autotqft.evidence.category` reader. A declared `CATEGORY.json`
selects the independent complete record; otherwise `RECEIPT.json` and then
`RESULT.json` select their necessary original readers. A damaged selected
product cannot fall back to another format or summary. The proof must
cover the whole exact scalar/matrix N/F or N/F/R presentation. A negative,
partial or unresolved verification cannot supply a category input. No category
name, proposal method or selected-record allowlist determines acceptance.
Complete proofs may be one-pass or a checked R child with its entire proved
N/F parent. The latter retains the original child scope and every required
parent artifact; it is not relabelled or re-verified to fit storage.
`evidence.category.read` checks the selected complete positive product.
`evidence.category_record.reopen` also reads current negative or operational
records; `evidence.category.reopen_receipt_archive` is the explicit historical
receipt reader. Descriptive names are optional mathematical
input metadata; original subject bytes still remain bound to the proof.

New single-construction executions use the independent complete-proof format
and optional original construction information. The
[retention contract](single-construction-retention-review.md) records the current
boundary and separate receiving cutoffs. The v4 compact archive is read-only;
its original source-mode and construction joins remain checked. Current code
does not read v2/v3. Needed older data use their producing revision or a scoped
conversion with complete scientific-value and consumer checks. A compact
receipt/kernel does not supply missing runtime/implementation proof bytes.
Original results and prepared tasks remain unchanged on their original reader;
current tasks for converted data are prepared explicitly, never reminted on read.

The call checks recorded complete-presentation and proof joins, and the scoped
identity where the original archive contains one. It
does not execute a fresh category verifier. Missing or changed evidence
causes the read to fail; it never produces a negative category verdict or a
partial successful export. The original retained root is read-only; the CLI
rejects output inside it, including through a directory symlink.
Construction reads use recorded bytes only. Unsupported historical storage
neither changes the original category data nor refutes it. Do not manufacture
missing evidence from hashes or rerun today's constructor to fill a proof gap.
The original eight-slot S2 and its then-current v3 reproduction remain documented
in the [qualification](../reports/complete-theory-input-qualification-2026-09-10.md#historical-s2-and-current-scientific-reproduction).

A complete proof remains useful when category identity is unresolved.
Its export references the original proof, reports `identity_status=not_computed`
and supplies no invented source candidate, construction provenance, distinctness
or novelty. Current structured Worker products may additionally retain
`CONSTRUCTION.json`: useful group/module/basis coordinates and an original
parameter reference, tied to the complete subject without another N/F/R copy.
These optional bytes are untrusted construction information, not representation
laws or proof authority. Research-source joins and any separately computed
identity are read from the run, not required to open the category product.
Complete fusion N/F is a construction input, not a braided target
or an identification of its center. Validity, identity and physical
interpretation remain separate; none requires reminting the original archive.

The category-search worker can now derive a complete full fusion subcategory
from a retained scalar or matrix N/F or N/F/R proof. Its complete child result
uses the independent complete proof and public category reader. The run handoff binds the recorded selection, complete
child proof and all retained parent coordinates. This checks provenance without
constructing a category or treating the parent as the child's proof. The child
is independently fully verified. Multiplicity indices, exact zeroes and gauge
are preserved, with identity uncomputed unless separately established.
Fusion-only input acquires no R, and construction-group metadata does not
identify the child with the entire representation category of that group.
Local receiving controls do not replace the full-chain owner's acceptance.

The exported JSON contains:

| Field | Content and purpose |
| --- | --- |
| `retained_result_reference` | Path-free binding to the entire original category record, or the original archive's result/root receipt bytes. |
| `retained_result` | For `CATEGORY.json`, a compact format/scope/outcome view, not replacement evidence. For original formats, the original result document or root receipt. Identity and construction data remain present only where originally recorded. |
| `source_candidate` | Full original candidate, preserving method labels and origin; `null` for a bare proof that does not retain this provenance. |
| `source_parameter` | Full exact construction parameter; `null` when not recorded, never an inferred family name. |
| `source_mode` | The recorded provenance mode in the current result, not an independent source-blindness proof. Conversion preserves the original mode rather than inferring it from a proposer label. |
| `complete_presentation` | All original N/F or N/F/R data and presentation metadata, including every multiplicity index and exact algebraic-root choice. |
| `presentation_summary` | Complete N/F versus N/F/R type, rank, ordered labels, unit and stored coordinate counts. Counts include stored coordinates, not omitted strict-unit entries. |
| `presentation_conventions` | Meanings of the stored coordinates and their normalization; construction coordinates do not impose microscopic symmetry. |
| `construction_context` | A subject-bound index: the N-derived invertible-object group, adjoint subcategory and universal grading, optional checked abelian all-label coordinates, and original construction references. No duplicate F/R or physical interpretation. |
| `physical_interpretation` | Explicitly unassessed by this exporter; the checks required for the selected study belong to the target interpretation. |

The JSON view embeds the available original category input documents losslessly. The
Markdown view includes a concise summary and the same complete JSON, so its
readable claims can be checked against the actual input. Original references
bind original bytes, not Markdown or newly pretty-printed JSON. Keep the
retained root to resolve the proof, identity and construction artifacts: the
export is not a standalone evidence archive. Larger data may later need an
indexed, reference-based view when an actual consumer demonstrates that need.

## Construction information through existing owners

For direct and Worker products, `category_input.read_category_input` reads the
original complete proof plus optional `evidence.construction` information in
one call. It can run without the Worker, search schemas, constructors or a
backend. Its returned artifact bytes include the advertised construction
reference, and task preparation transfers those exact bytes. Missing optional
information means not recorded; a damaged record is an input error, not a
refutation of the separately readable category proof. The selected product,
not every file in its directory, owns the proof closure. Structured/raw CLI,
research Worker and known-reference `CATEGORY.json` products are read without the old executor, receipt or research
modules. Its exported `retained_result` is a compact format/scope/outcome view;
`retained_result_reference` binds the entire original record, including source,
witnesses and any complete NF parent. The view is not a replacement proof and
does not duplicate that source bundle. Bounded scalar/batch execution retains
its separate original-proof handling until its actual cutover; it does not
impose that protocol on the independent category product.

For the original read-only structured-archive protocol,
`finite_symmetry.inspect_retained_result` includes `construction_artifacts`
with the recorded construction reference and no synthetic stratum/ruleset or
generic origin attachments. Unsupported historical storage fails explicitly
without reconstruction or migration. The same inspection returns
`construction_data`, containing the construction already read and bound in
that operation. The exporter
uses those values directly; it does not reopen the closure for metadata. They
are detached caller data, not a cache or a new archive format. Parameter byte
references do not rerun today's family parameter validator; complete proof,
profile, presented-data and selected-subcategory joins remain required.

`finite_symmetry.read_retained_artifact(retained_root, reference)` reads an
original recorded member by its existing scientific-artifact reference. It supports
the terminal record, its named artifacts and recorded proposal sidecars; caller
references never supply filesystem paths. Membership, exact bytes and schema
are checked without a constructor or native process. Reopen/inspect still owns
qualification of the complete result: the byte reader alone proves no category
or construction theorem. Unretained references fail without a current-source
fallback. This is not a recursive archive of every reference nested in a proof
or ruleset, and completed evidence is never changed.

`read_retained_artifacts(retained_root, references)` performs the same member
checks for an ordered batch, sharing one fresh terminal and directory check.
Repeated references retain their occurrences; any unavailable or changed
member rejects the call. There is no retained cache or new evidence format.
Separate task assembly uses
`category_input.read_category_artifacts`, which selects this reader or the
complete-proof reader and checks exact membership of each requested reference
in the full closure, including required parent evidence. For a complete proof,
the task stages the original complete presentation and its proof product
(record or original receipt), indexed through the same `construction-context.json`.
It does not invent construction artifacts or claim every nested reference is
staged. Original bytes and separate proof/identity qualification are unchanged.

The exporter adds one small `construction_context` index to the development
view. Its `subject` is the existing complete-presentation reference;
`recorded_construction` is the inspector's catalogue. `relations` remains empty:
source materialization is not a center, equivalence or lattice-realization
proof. The existing N algorithms in `autotqft.identity.spine` supply two
structures for every supported complete category:

| Kind / role | Exact data and scope |
| --- | --- |
| `finite_group` / `invertible_objects` | Simple labels with two-sided tensor inverses, their multiplication and inverse tables, and checked group laws. This is a labelled group, not a canonical group-isomorphism identifier or construction-group identification. |
| `fusion_grading` / `adjoint_and_universal_grading` | Adjoint full-subcategory labels, every universal-grading component, the label-to-degree map and complete grading-group table. The neutral component is adjoint; nonneutral components need not be fusion subcategories. |

Both are derived from complete N conditional on the already reopened category
proof, without F/R arithmetic, a native process or a new coherence check.
Their sources and inline check scope name the original complete presentation.
The invertible-object and grading groups are not interchangeable: a TY category
on four invertible labels has invertible-group order four, but universal-grading
order two and an adjoint component of rank four. Neither group is a microscopic
symmetry or a categorical action.

An optional `double_braiding` structure comes from
`identity.spine.braiding_transparency`. Its kind is `scalar_braiding` or
`matrix_braiding`, matching the supplied indexing. It records every simple
object's centralizing labels, transparent simples, exact nontransparency
witnesses and complete channel counts. The inline check is respectively
`complete_N_R_scalar_double_braiding` or
`complete_N_R_matrix_double_braiding`, conditional on the retained complete
category proof.

For matrices, the supplied source-row/target-column convention gives
`R(a,b;c) * R(b,a;c)` on the original `a,b` fusion-space basis. Every entry is
compared with the Kronecker identity; trace, determinant and eigenvalues are
not substitutes. One nonidentity entry is retained per nontransparent simple,
in its offending ordered channel's basis, with 1-based source/target indices,
`double_braiding_entry` and `identity_entry`; the reverse witness is not copied.
The full nonunit entry count is retained. Matrix input checks cover every
admissible N/R coordinate, not the unrelated F table: the query is conditional
on the complete category proof already required at public intake. Strict-unit
R identities may be implicit or explicitly recorded; their correctness belongs
to the complete category proof, and they do not replace any required nonunit
entry. No basis change or new F/R verification is performed. The scalar
query retains its complete scalar-input check.

The read-only exporter permits scalar rational/48th-root products and matrix
contractions using rational arithmetic or the existing selected small-field
alphabets, without a native process. The latter selection is sufficient, not
complete field-membership recognition: even an unselected literal lying in
a small field leaves the optional diagnostic uncomputed. If any required
arithmetic is unsupported, the whole structure is absent, not partial, false
or evidence for trivial braiding. Other errors remain visible. Old category
views may omit this structure; claimed data must match the qualified view.
Neither a trivial center nor a nontrivial one supplies a ribbon, modular,
bosonic/spin, action or microscopic-realization qualification.

Another optional structure has kind `finite_abelian_group`, role
`fusion_labels`, and data `cyclic_orders` plus `label_coordinates`.

For a retained construction, recorded `group_decomposition` factors of the form `Z/n` and
`label_coordinates` propose an all-label group map. The exporter does not trust
the construction's assertion or dispatch on a family name: it calls
`verification.scalar_spec.check_finite_abelian_fusion_labels` on the complete
presentation. Without supported recorded coordinates, rank-four V4 retains its
presentation-order coordinate choice. A successful recorded-map entry names
both the original presentation and construction as sources.
The checker requires a unit-preserving bijection to the componentwise modular
group and exactly its complete N, including omitted or explicitly stored zeros.
The category-contract owner checks every supplied N row, then exposes its
positive support for mathematical comparisons; malformed or duplicate zero
rows are not discarded before validation. Original presentation bytes and
evidence references remain unchanged. This omission convention is specific to
N: required zero-valued F/R coordinates remain required data. Sparse accounting
examines every product without allocating a dense rank-cubed tensor. The inline
development check records its predicate, actual presentation reference, exact
group/map data, outcome and product count; it is not a newly registered receipt.
Consumers may rerun this cheap predicate but must not treat an arbitrary
supplied `passed` field as qualified evidence.

Recorded coordinates retain their construction provenance; the V4 fallback
does not assert a match to constructor generators. Neither is a canonical
category identity. Original parameters and complete F/R stay intact;
the same fusion group may have a nontrivial associator. A group-map failure
leaves only this optional coordinate enrichment absent, not the category
invalid; the two complete-N structures remain available. Older exports may
have no structures without asserting that their category has none. TY's
noninvertible object is not forced into an all-label group, and no
tensor-auto-equivalence or microscopic action follows.

`prepare_lattice_task` automatically stages the original terminal, its
named artifacts and the recorded construction members through that public
reader. `read_category_input` returns the checked view, its `retained_members`
role-to-reference map and original bytes from one evidence-owner read. Task
assembly uses that map, not a receipt-schema switch, stages those bytes and calls
the pure `interpret_category_input` on that same view. Independent later reads
recheck the original archive; there is no cross-call cache or reconstruction.
Each staged member is an ordinary bound reference resource. A small optional
`construction-context.json` maps their roles and original references to actual
flat task resource names. It points to `category.json` for the typed structures
and mathematical checks; it does not duplicate those data or create another
scientific schema. Existing paginated reads expose every staged byte. Other
nested references, including implementation provenance, remain explicitly
outside this readable-resource index. There is no recursive filesystem or
current-source fallback. Missing advertised bytes or resource-name collisions
fail before the task is written.

New v4 tasks have no `retained-solver_request.json`,
`retained-proposal_bundle.json` or `retained-origin.json`. The retained
construction, complete proof and optional identity remain available, including
for matrix data with unknown identity. Original v3 tasks keep their original
resources on their producing reader; current code does not migrate them.

Within the supported format, prepared tasks reopen through `check_category_input`:
complete N/F or N/F/R, original evidence/source bindings, machine-declared
conventions and category/interpretation status must match the freshly qualified
public export, with exact JSON types. Reader names and explanatory rendering
are not category identity; the caller still binds the original task bytes.
Separately supplied physical claims retain their own evidence and consumer.
Tasks preceding enrichment may omit its added annotations. Later
construction descriptions, additional entries or a different valid coordinate
choice do not rewrite the original task or invalidate its unchanged category.
Present construction subjects and recorded source catalogues must still match.
Historical all-label group maps absent from the current export are rechecked
against complete N through the existing public predicate, with their original
sources and check result. Available structures require matching scientific
fields and bindings, independently of generated `scope` prose. Relations remain
exact. If a historical double-braiding diagnostic cannot be recomputed in the
current local arithmetic, the complete category can still reopen: the checker
returns that bound diagnostic as `uncomputed`, without requalifying its recorded
value. Proposal reopening and comparison handoffs expose
`uncomputed_category_diagnostics`; a fresh loop task also makes this information
readable as the bound reference named by its route's
`category_diagnostic_resource`. This is neither a negative result nor a
construction equivalence or physical symmetry claim. Original
category/model/source bytes and task bindings remain unchanged.

No construction information belongs in the physical-only or blind numerical
input, including through indirect references. Complete matrix N/F and recorded
basis/metric inputs already cross this public boundary. Their availability does
not establish metric compatibility, a categorical action, a construction
relation or a physical interpretation; each additional claim needs its own
qualified premises and consumer.

## Additional construction inputs and scoped relations

These requirements apply to complete scalar and matrix input. Export available
structures faithfully; do not infer missing metrics or construction relations.
Theory owns mathematical witnesses and public readers; full-chain owns task
assembly. The category proposer and lattice proposer remain separate roles.

| Information | Required delivery when available | Consumer purpose |
| --- | --- | --- |
| Exact object and proof scope | The complete original presentation, its reference and verifier profile/outcome; distinguish fusion N/F from braided N/F/R. Preserve the original identity domain. | Establish which mathematical object is actually available. The full-chain task separately assigns its role as a target or construction input. |
| Basis and arithmetic conventions | Fusion-space dimensions and ordered bases, F/R input/output ordering, unit/dual conventions, exact coefficient embedding and conjugation, and any supplied basis/gauge maps. | Assemble expressions without guessing label order, treating a nonorthonormal basis as orthonormal, or changing algebraic roots. Reuse existing presentation metadata and exact-value encodings. |
| Construction data | Original parameters, group definitions and their mathematical roles, label maps, applicable cocycles/bicharacters/representations/gradings, and recorded source/construction artifacts. | Expose usable algebraic structure rather than only a family name. Do not require a structure the producing route did not construct. |
| Physical-structure witnesses | Available positive fusion-space metrics, compatible F/R isometry checks, supplied duality/pivotal/ribbon structure and exact mappings to this presentation. | Supply premises to the separately owned physical interpretation. A positive pentagon result does not automatically check a metric or a chosen ribbon structure. |
| Construction relations | Existing exact data and scoped checks for a center, extension, stacking, gauging, condensation, or equivalence relation, including its actual input and output objects. | Let the lattice proposer investigate a construction with explicit premises. A source-to-N/F materialization record is not a target-to-lattice realization theorem. |

Extend the handoff by exporting available information faithfully and reporting
its scope. It does not require finding a metric, center, cocycle,
condensable algebra or equivalence for every category. Absence means no such
data was supplied; a failed supplied witness does not prove that another
witness cannot exist. Speculative construction ideas remain research notes
with their sources, separate from checked mathematical relations.

Fresh public dihedral-representation, ordinary S4-representation and selected untwisted S3/A4-double construction
records now supply `representation_data`. The existing exporter carries it
as `construction_group_and_modules`, bound to the original construction
record and the complete presentation:

- Dihedral data fixes the convention **group order 2n**, generators, relations,
  element normal form and multiplication. Every simple label has its original
  vector-space dimension, exact rotation-charge recipe and reflection matrix.
  The primitive-root embedding is `exp(2*pi*i/n)`; no decimal root choice is used.
- S3-double data gives all six permutations and their composition table, all
  eight simple-module labels, basis gradings and every group-action matrix.
  Matrix entries use the existing exact-value codec. Its underlying group has
  order six; the sum of squared simple-module dimensions is 36, not six.
- A4-double data gives all twelve permutations, the full multiplication table,
  and fourteen simple modules with exact actions and grades. Its complete
  N/F/R has maximum fusion multiplicity two. Group order twelve, category rank
  fourteen and squared-dimension sum 144 are different quantities. This is a
  fixed known untwisted double, not a new-category or classification claim.
- Ordinary S4 data gives all 24 permutations, their complete multiplication
  table and all five simple modules with exact group-action matrices. It has
  no grading field. The coherent three-fermion construction shares its fusion
  ring but not this ordinary tensor action, so it supplies no such record.

`recorded_construction_data_binding` checks the retained-byte link only. It is
not an independent representation/group-identification certificate. The
producing recipes have complete finite group-law, module, character and
category controls; ordinary category verification still checks the entire
N/F/R presentation separately. S3-double controls also solve the full graded
intertwiner equations independently of the character and Reynolds algorithms:
all 64 simple-module pairs and all 512 fusion coefficients agree. Repeating G
as H is rejected despite preserving group laws, grading covariance and squared
dimensions. These are producer controls, not a new exported certificate.
The module bases belong to underlying vector spaces, not fusion spaces; in
particular S3 module C is not orthonormal in its recorded basis. Fresh
dihedral and selected graded-double constructions additionally retain `representation_data.fusion_basis`, using
the already-computed intertwiners rather than reconstructing the category:

- Every admissible scalar channel, including units, supplies its exact
  injection `J_ab^c: V_c -> V_a tensor V_b`. The tensor index order and the
  relation of the two tree bases to the stored F matrix are explicit.
- A `multiplicity@v2` basis instead supplies all ordered `injections` and a
  matrix `coordinate_metric` for every channel, including multiplicity-one
  and unit channels. Their lengths and shapes use the full original N table,
  before any selected subcategory restriction.
- `object_gram_matrices` supplies the module inner products. If
  `J^dagger (H_a tensor H_b) J = lambda H_c`, the compatible fusion-coordinate
  metric in the stored convention is **G = 1/lambda**, not lambda. All values
  retain the existing exact encoding and belong to the supplied F/R basis.
- In the matrix convention, define `Lambda_ij` by
  `J_i^dagger (H_a tensor H_b) J_j = Lambda_ij H_c`. The coordinate metric is
  **G = (Lambda inverse) transpose**. The transpose matters for complex
  nonorthogonal fusion bases; it is not generally `Lambda inverse`. Complete
  independent tree/braiding reconstruction and complex-gauge controls check
  this convention, with positive module and coordinate metrics. The A4-double
  producer preserves its full nonorthogonal matrix basis; it does not claim
  the scalar normalized physical profile.
- These are supplied witness candidates, not a verdict. Complete F/R isometry
  checks are separate. Qualification against the existing independent native
  checker covers Rep(D_n), n=3..12, and the full untwisted S3 double. A missing,
  indefinite or incompatible supplied metric is rejected; it is not a proof
  that the category admits no other metric.

The fixed public S3-double constructor now chooses normalized scalar fusion
bases: with positive u = sqrt(G), it supplies J' = u J and G' = 1, and changes
every F/R coordinate by the corresponding exact basis factors. Object/module
bases and their Grams are unchanged. Its shared low-level
`quantum_double(group="S3")` API retains
the original basis by default and selects normalization with
`orthonormal=True`. This is a presentation choice for the same category, not
a new family parameter or a new identity. Completed results are never regauged
while reading. Subcategory construction restricts whichever basis was actually
retained by its parent.

Receiving those coordinates does not itself qualify a physical interpretation.
The existing self-dual positive-cup profile independently checks all its
premises and now accepts the fully verified normalized fixed S3 double.
Original nonorthonormal records retain their original interpretation status.
No new physical profile, categorical/physical action or microscopic realization
is introduced.
The S4 constructor uses projection intertwiners, not this injection convention.
Its group/module export does not invent a `fusion_basis` or metric by relabeling
those projections. Complete category verification and scoped identity remain
unchanged. The optional S4 information and its actual task/worker consumers
were received at `c5d8bdcf`; the [current acceptance summary](../../STATUS.md#category-to-lattice-delivery)
keeps this scope separate from subsequent matrix and gauging deliveries.

Reading never regenerates these records with today's constructor. Historical
absence stays absence. An optional record outside the supported group/module
shape does not create a typed structure, but the complete category still
exports and the original construction bytes remain readable in the task.
This is distinct from missing or corrupted advertised evidence, which is an
integrity failure and still prevents the handoff.
Subcategory proposals preserve supplied parent metadata in the parameter and
construct complete child N/F(/R) independently. A module/basis restriction that
fails its input checks yields `representation_data_unavailable` in the
construction record, without a typed child witness. Missing unselected channels
are still detected; they are never silently promoted to a valid child basis.
The child category requires ordinary complete verification in either case.
The existing lattice task and resource reader transport the exact records;
the [full-chain receiving](../reports/representation-construction-input-receiving-2026-09-15.md)
records group/module acceptance at `78dc9353` and original public results
through the actual lattice worker. The later
[fusion-basis delivery](../reports/theory-representation-basis-delivery-2026-09-15.md)
adds exact splitting and metric candidates, accepted at `fa732519` and published
in PR #43; scientific
use remains separate from producer and consumer qualification. No new schema/version, routine native
execution, model allocation or
completed-data migration is required for this optional enrichment.

New full-subcategory proposals also retain this information when their original
parent supplies it. Selection restricts the original simple modules, object
Gram matrices and every admissible channel, including units. Complete parent
labels, channel counts and matrix shapes are checked before restriction,
including unselected coordinates. These checks do not certify representation
laws or metric compatibility. No intertwiner is reconstructed, no N/F/R gauge
is changed and no absent field is inferred. The original construction group
remains provenance, not an identification of the child with all representations
of that group. The [child receiving](../reports/subcategory-construction-receiving-2026-09-16.md)
records the separate public-consumer acceptance and unchanged older records.

For a matrix presentation, a metric witness must expose the actual matrices or
an exact, mechanically defined recipe for every fusion space. For example,
identity matrices with dimensions fixed by every nonzero N entry are a
checkable recipe. A standalone `compatible_unitarity: true` is insufficient.
Bind the witness and its original check to the exact presentation, including
its basis. Reusing a scoped result requires its recorded premises; exporting
it must not launch a fresh source replay or silently upgrade its authority.

A construction group, a fusion-label group, a subgroup of invertible objects,
a grading and a categorical action are different roles, with different maps
and predicates. None implicitly specifies a microscopic symmetry. Keep each
available construction lineage and its exact parameters; where its labels or
gauge differ from the current presentation, supply the intervening map when
known. Additional structures from category-lane search or external imports
use the same handoff, without selecting lineages by a desired physical outcome.

For the implemented all-label group role, the exact condition is
`N[a,b,c] = 1` when the coordinate of c is the componentwise modular sum of
those of a and b, and zero otherwise. It applies to every coefficient and
requires a unit-preserving bijection. A subgroup or grading cannot inherit
this predicate. Additional relation kinds need a concrete scientific use and
qualification; there is no universal registry or implicit passed status.

A fusion-only input uses its qualified public archive reader or the complete
primary-proof route and is assigned a construction-input role. A unitary fusion category A can
inform a string-net construction with bulk excitations Z(A); equivalence to a
specified target braided category is a separate obligation. See
[Hu, Geer and Wu](https://arxiv.org/abs/1502.03433). Do not fabricate braiding or
finite-symmetry parameters to fit a different archive profile.

Physical-structure witnesses supply premises to `verification.tqft`, which
owns conditional predictions. `realization.tqft_interpretation` binds these
mathematical results to the checked consumer view; the mathematics imports no
category-input or research-host module. Fusion-space metrics do not specify microscopic
onsite Hilbert spaces. New supplements preserve their exact subjects and remain
separate from immutable completed category evidence. Generated programs retain
the existing execution and adoption boundary. No supplement dictates an exact
parent, a lattice geometry, a numerical allocation or a physical outcome.

### Explicit original property evidence

The optional `category-properties@v1` record is selected independently of the
complete NF/NFR parent. `category_input` and `lattice_task` accept
`--category-properties`; Python category consumers accept an original
`PropertyRecord`. With no selection, ordinary category input is unchanged.
Unknown, unsupported, nonunitary or nonmodular results do not prevent general
construction research. A malformed or mismatched selected record is a receiving
error, not a refutation of the independently readable parent.

The category view exposes a derived `mathematical_properties` summary and its
original reference. The task retains the exact check/witness bytes as
`retained-category_properties.json`, indexed with the existing readable
resources. Candidate selection, inherited context and cold reopening preserve
that original. Reopening checks its proof, presentation, braiding scope and
derived view. A display tag or edited inspection dictionary cannot substitute
for this record. The binding establishes association, not authentication of an
arbitrary producer.

Recorded complete transparency supplies the center without repeating
double-braiding contractions. It need not supply every pairwise centralizer or
monodromy entry; the exported `transparent_objects` structure says exactly what
was received. Scalar interpretation can reuse a positive metric predicate only
when its original Gram is the profile's identity metric on every fusion
space. A nonorthonormal positive Gram does not meet that premise. Scalar
profiles still derive their own positive structure and check their remaining
profile-specific equations.

For the explicitly selected matrix interpretation, the original record can
supply its exact Gram and twists. Reuse of its positive unitary-ribbon child
requires the same complete presentation and exactly those selected witnesses.
Another supplied twist or Gram takes the ordinary structure-check path.
The mathematical owner derives S/T from the checked child using the existing
formulas and still checks modular relations, complete Verlinde consequences
and the stated surface predictions. Unknown structure predicates take the
ordinary interpretation path; no missing structure is searched. Consumers
select a profile explicitly and never traverse all profiles to read a category.

This bridge changes neither mathematical category admission nor the first
release's scientific scope. In particular, super-modular properties do not
supply a spin TQFT or modular extension, and mathematical predictions do not
establish lattice realization, an absolute central charge or a numerical phase.
Full-chain owns receiving and task exposure; changes to predicate reuse and
the mathematical interface require theory semantic co-review before integration.

## Category evidence is not yet a physical target

Coherent N/F/R and a scoped braided identity are useful proposal input. They
do not alone select a unitary ribbon interpretation, a bosonic or spin TQFT,
an absolute chiral response, or a microscopic realization. The generic export
does not derive S/T, dimensions, entropy constants or ground-space counts.
Its unassessed status is not a claim that the required structures do not
exist or that no realization is possible.

### First-release interpretation boundary

For the [first matrix research release](../ROADMAP.md#first-matrix-research-release),
preserve and qualify the supported conditional interpretation paths,
including supplied matrix witnesses. The bounded pointed super-modular
extension below is separately received and optional; it does not condition
acceptance of the complete-category core. The research package is not restricted to UMTCs: complete
ordinary NF/NFR validity does not require modularity or physical unitarity.
It is not a promise to interpret every
verified category, discover missing unitary/ribbon structure or infer a complete
category from numerical observations. Complete NF remains useful without R;
complete NFR remains useful without a successful physical interpretation.

Theory owns the mathematical derivation and checks on the original presentation
and required extra structure. The result preserves exact values, label/dual
order, normalization, gauge/orientation conventions, assumptions and original
subject/witness association. Supported bosonic modular profiles supply dimensions,
normalized S, twists/topological T, Gauss anomaly and central charge modulo eight, with
conditional closed-surface dimensions and TEE. They do not supply absolute
central charge, finite-lattice degeneracy, a gap or realization evidence.
Unavailable structure, failed supplied premises and operational failure retain
different meanings; none invalidates the original complete category proof.

The pointed fermionic profile instead supplies its exact sVec center, local
fermion and orbit data with reduced S and squared twists. It supplies no
spin-TQFT state spaces, modular extension, invertible-sector choice, central
charge, ground-space count or entropy prediction. This finite mathematical
extension is not a universal unknown-phase classifier or a new numerical
campaign. Super-modular ordinary categories and categories with genuinely
graded morphism spaces (superfusion categories) are different inputs; the
ordinary NF/NFR verifier does not acquire super-pentagon verification by naming
a fermion.

The [general qualification operation](categorical-refinement-profiles.md#category-level-topological-qualification)
can derive fermion orbits for nonpointed inputs as well. Its original-object
S and twists differ from orbit S and squared twists. Conditional disk
entropy uses one sector per local-fermion orbit. A
[selected spin refinement](categorical-refinement-profiles.md#selected-fermionic-torus-refinement)
can additionally compute parity dimensions and maps between spin sectors
for the chosen extension. These are separate inputs and conclusions.
See [consumer coverage](../../STATUS.md#topological-qualification) for
the current limits on downstream use.

Full-chain owns target exposure, actual consumer preparation, comparison with
observations and feedback; numerics owns measurements and their uncertainty,
convergence and applicability. Numerical methods co-reviews changed physical
conventions, but this theory output does not impose a new numerical campaign
or expose target answers to the blind role. Preserve the existing F-R2 split.

Select the mathematical inputs/results before reusing code. The implemented
profile names and category-input/task envelopes below are not successor API
requirements. Direct mathematics must not require a research session or lattice
task; the consumer boundary supplies the necessary original-proof association.
Retain a scoped derived supplement, not another copy of N/F/R or a rewritten DB.
Reconstruction may change packaging with affected consumer qualification; it
neither reopens already received unchanged mathematics nor mandates a new service.

The [modular-data/R-symbol inquiry](theory-development-execution-plan.md#modular-data-and-r-symbol-literature-inquiry)
supports conventions and possible later mathematical constraints. Its bounded
study is not a production R-recovery tool, a modular-data catalogue importer or
a new first-release gate. A future operation on partial S/T should take those
actual inputs without inventing a category proof; approximate observations do
not become exact category data by passing through a formula.

### Implemented scalar interpretation profiles

The live [`tqft_interpretation`](../../prototype/autotqft/realization/tqft_interpretation.py)
consumer supplies explicitly bounded profiles through `interpret_retained_category`.
It delegates mathematics to [`verification.tqft`](../../prototype/autotqft/verification/tqft.py);
direct mathematical callers do not need a downstream task or category-input envelope.
`strict-pointed-v4-positive-ribbon@v1` retains its F=1/sign-braiding scope and
historical output. `pointed-v4-fourth-root-positive-ribbon@v1` also accepts
nontrivial associators when every supplied F/R coefficient is an exact fourth
root of unity. Both infer V4 fusion from the complete tensor, preserve the
supplied gauge and label order, check positive ribbon applicability,
transparent objects and exact modular consistency, and select no construction
by category name or parameter code.

Coherent N/F/R remains the category verifier's prerequisite. The interpreter
does not add a second pentagon/hexagon verifier. For the extended pointed
profile, unit-modulus scalar F/R gives the orthonormal unitary structure; the
canonical positive spherical structure has dimensions one and twist R(a,a).
Nontrivial associators require compatible rigidity phases, so evaluation and
coevaluation cannot all be asserted to equal one. R itself need not be a
bicharacter; its monodromy is the pairing used for S. These facts use
[EGNO, Sections 8.4, 8.15 and Proposition 9.5.1](https://math.mit.edu/~etingof/egnobookfinal.pdf).

The separate interpretation preserves the supplied label order and derives
dimensions, fusion and duals, normalized S, twists and topological T, the Gauss
sum, central charge modulo eight, closed-surface ground-space predictions,
the conditional entropy constant and Lagrangian subgroups in this profile.
Absolute central charge remains unset. The T matrix omits an absolute framing
phase. Surface counts do not assert exact finite-lattice degeneracy, and the
entropy constant retains state, region and scale requirements. None of these
data chooses a microscopic Hamiltonian or a numerical state-count allocation.

The opt-in `pointed-unitary-positive-ribbon@v1` profile uses the same owner for
general finite abelian pointed fusion, including non-self-dual objects. It
infers the group and duals from complete N, requires identity-metric unitary
F/R in the supplied exact scalar gauge, and uses the canonical positive
ribbon structure. It does not search for a different metric or complete missing
data. Nonpointed and matrix presentations remain outside this profile.

With `B(a,b)=R(a,b)R(b,a)`, it declares `S=conjugate(B)/sqrt(rank)` and
`T=diag(theta)`, where `theta(a)=R(a,a)`. Exact checks include
`theta(dual(a))=theta(a)` (not its complex conjugate), balancing, nondegeneracy,
unitarity, `S^2=C` and `(ST)^3=xi*C`. Bicharacter multiplication and S unitarity
prove every complex Verlinde coefficient through character orthogonality;
the complete check is cubic rather than a quartic direct contraction. Tests
compare the latter independently on finite controls. Nontrivial F still needs
associator-compatible rigidity, not all-one cups/caps. See
[EGNO, Sections 8.4 and 8.13--8.16](https://math.mit.edu/~etingof/egnobookfinal.pdf)
and [Galindo, Remark 2.2 and Theorem 3.5](https://arxiv.org/abs/1209.2022v3).

Its outputs use the existing canonical exact scalar encoding. Unlike the V4
profiles it makes no Lagrangian-subgroup classification. Callers explicitly
select a profile; each profile and archived interpretation retains its domain
and output convention. Numerical
cycle/action orientation must be stated independently of the target; do not
conjugate or invert observed matrices merely to improve a match. All vacuum
candidates and finite numerical uncertainty remain visible. The
[pointed receiving report](../reports/pointed-interpretation-handoff-2026-09-22.md)
records local qualification and the separate receiving-owner boundary.

The opt-in `pointed-unitary-super-modular@v1` uses the same finite-abelian fusion,
exact unitary F/R, positive ribbon and monodromy checks, but requires the full
transparent center to be exactly the unit and an order-two object `f` with
`theta(f)=-1`. It retains all original labels, duals and twists; the free
pairs `{a,f*a}` and their chosen representatives are explicit. A transparent
boson, a larger center or a nontransparent fermionic excitation does not meet
this scope. Failure of these extra premises is not rejection of the category.

For `q=rank/2`, the separate `derived_data.reduced` block contains
`S([a],[b])=conjugate(B(a,b))/sqrt(q)` and `twist_squares([a])=theta(a)^2`,
along with quotient fusion and duals. Both are independent of the representative;
an unsquared twist is not. Exact checks establish reduced S unitarity and
`S^2=C`; character orthogonality proves the quotient Verlinde coefficients.
The quotient is mathematical data, not another complete category or a spin TQFT.
Its normalization and the full-category total dimension are named separately;
neither is automatically a TEE or finite-size prediction. See
[Bruillard et al., Sections 2.5 and 3.1](https://arxiv.org/abs/1603.09294v3).

Equal reduced S and squared twists do not identify a physical phase: the
qualified Z6 control and its Z3 bosonic factor have these same data. The
existing bosonic comparison deliberately returns `prediction_unavailable`
for the fermionic scope. Full-chain must separately receive the output and
preserve that nonprediction. If a physical comparison is introduced, it needs
qualification against independently stated cycles, framing and spin/parity
conventions before it is advertised. The producer does not require introducing
such a comparer to receive the fixed reconstruction or its exact output.
The [theory comparison handoff](../reports/theory-interpretation-scope-2026-10-23.md#theory-contribution-to-the-pointed-fermionic-comparison)
states the reduced normalization, orientation and conditional twist-ratio
mapping; #495 records the adopted finite comparison. Remaining physical
comparison and original-proposer consequences retain their scope under #464/#462.
No adjustment of numerical data to the target or new numerical implementation
is implied. The
[fermionic receiving supplement](../reports/pointed-fermionic-interpretation-2026-10-07.md)
records the producer's finite tests and the remaining consumer boundary.

The fourth-root V4 profile preserves imaginary phases as the original exact
indexed roots of x²+1. Gauges outside that profile return `unsupported`; this
does not test whether a suitable equivalent unitary gauge exists. Failure of a checked
modularity premise returns `inapplicable`. Neither changes retained category
validity or proves that no realization exists. The selected category program
already restricts its eight matrix points to nondegenerate braiding; transparent
presentations are mathematical boundary controls, not outputs of that stratum.
The broader quadratic constructor can also produce coherent presentations
with transparent objects; their complete verification does not make them modular.
Broader interpretation needs a concrete profile and qualification. Target
predictions, study settings and assessments remain outside `lattice-model@v2`
and outside blind numerical input.

`self-dual-scalar-positive-cups@v1` extends the same owner to multiplicity-free
presentations with all simples self-dual, identity fusion-vertex metrics and
positive vacuum F entries. It derives dimensions from those entries, checks
every full ordered F block, R isometry and fusion-dimension product, then
derives the positive trace twists and monodromy S. Exact modular/Verlinde
checks precede conditional genus and TEE output. Scalar outputs use canonical
`spec@v3` rationals and indexed algebraic roots, through the shared exact
algebraic backend. A selected real coefficient is allowed even when other
roots of its minimal polynomial are complex. Reduced field coordinates are
preserved for scalar encoding. A different cup gauge or
unsupported arithmetic remains an unavailable interpretation, not a category
negative. The [qualification report](../reports/self-dual-interpretation-results-2026-09-13.md)
records the initial selected nonpointed controls and their then-open receiving
scope. This profile does not add Lagrangian-subgroup
search or change the two existing pointed outputs. The
[public algebraic-input receiving](../reports/lattice-research-navigation-2026-09-15.md#public-algebraic-inputs-for-the-next-construction-inquiry)
records the later mixed-conjugate input, scalar failure controls, actual
six-object receiving and connected TEE comparison. These are conditional predictions; accepting their number
representation does not qualify a new physical interpretation profile.

The explicit `self-dual-scalar-positive-ribbon@v1` option also admits negative
normalized self-dual Frobenius--Schur indicators. It requires an already
verified complete scalar category, strict normalized units, self-dual simples
and identity-metric F/R unitarity. For the real nonzero vacuum entry `u_a`,
it derives `d_a=1/abs(u_a)` and retains `kappa_a=d_a*u_a` in
`frobenius_schur_indicators`. The two oriented conjugate vectors have
coefficients `sqrt(d_a)` and `kappa_a*sqrt(d_a)`; the original F data stays
unchanged. The positive trace twist must also satisfy
`R_aa^1*theta_a=kappa_a`, every balancing channel and the existing complete
modular/Verlinde checks. The duality-equation counts follow by construction;
they do not replay the upstream coherence proof. The
[receiving report](../reports/self-dual-ribbon-receiving-2026-09-16.md)
records the theory co-review, counterexample and public consumers. The
positive-cup profile and historical outputs remain unchanged. Neither profile
selects a numerical study or turns a conditional prediction into a measurement.

### Supplied matrix unitary/ribbon interpretation

The opt-in `matrix-supplied-unitary-ribbon@v1` producer accepts complete
`multiplicity@v2` N/F/R, including genuine multiplicities and non-self-duals.
`interpret_retained_category` first uses the ordinary public evidence reader;
`interpret_category_input` accepts that already checked call-local view.
An arbitrary dictionary does not acquire category-verification authority.
Supply `witness` with exactly `complete_presentation_reference`, `gram` and
`twists`. The reference must equal the selected original presentation, not
another gauge with the same ring. `gram` maps each positive `a|b|c` channel,
including units, to its complete square Hermitian matrix; `twists` maps every
simple label to its exact scalar. Values use `spec@v3` exact encoding. The
producer checks these values rather than trusting an earlier witness report.

The caller supplies a positive finite `seconds` budget for the additional
native operation, including command resolution. One shared process owner
drains results and live progress together and terminates the process group on
expiry. Original proof reading is separate from this native-operation budget.
No generic metric/twist solver, second proof store, current-source hash lock or
parent coherence rerun is involved.

The composite native call checks complete matrix balancing, dual-compatible
twists, induced pivotal lineage/positive dimensions and every metric/F/R
isometry once. Only then can channel scalars determine transparency: the
complete matrix balancing predicate has already proved that each monodromy
block is that scalar times the identity. A trace alone is insufficient.
With a trivial transparent sector, the producer derives dual-first
`S[a,b]=sum_c N[dual(a),b;c] d[c] theta[c]/(theta[a]theta[b]D)` and
`T=diag(theta)`. Exact S symmetry/unitarity, `S^2=C`, `(ST)^3=xi*C`, positive
vacuum row, Gauss anomaly and all fusion-character equations must pass.
Fusion-character equations plus S unitarity establish every Verlinde
coefficient without a second quartic contraction. The character relation is
checked, not assumed from a family label.

The output shares the scalar profiles' prediction fields: complete S/twists,
positive dimensions, charge modulo eight, conditional closed-surface dimensions
and TEE. It retains the supplied witness and original proof/subject references.
It does not predict a finite lattice, select numerical parameters, give an
absolute central charge or certify realization. Missing/invalid witnesses,
degenerate braiding and operational failures have distinct scoped nonresults;
a failed metric is not proof of nonunitarizability. All leave the original
complete category available.

The theory-owned producer is called by the existing task writer. Select
`interpretation_profile=MATRIX_PROFILE`, an `interpretation_witness` JSON file
or bytes, and positive finite `interpretation_seconds`. The category-run task,
research loop and operator preparation forward these same inputs to that one
owner. Selecting the profile alone does not infer extra structure. Supplied
interpretation output remains an alternative to invoking a profile; witness
and native-operation time accompany only this matrix profile.

The task exposes native progress and retains the bound interpretation. Positive
output already contains the supplied witness; a nonresult keeps that input as
an ordinary reference so construction research can inspect it. With
`allow_uninterpreted=True`, failed or unavailable physical interpretation does
not discard the proved category. An invalid invocation or unreadable witness
file remains an input error. Prepared-task reuse reads the recorded result
without rerunning the native interpretation. Blind numerical tasks receive
neither category data nor the witness; target comparison uses the separate
interpretation after numerical evidence is frozen.

See the [producer packet](../reports/theory-p1r-owner-handoff-2026-09-30.md) and
[full-chain qualification](../reports/fullchain-matrix-interpretation-2026-10-01.md).
Accepting the shape of an independently supplied output is still not
mathematical qualification of that output.

Complete finite-abelian near-group N/F uses the same independent category
proof and category exporter as other complete inputs. The proof already binds
the original exact source, complete N/F, conventions and verification evidence;
there is no separate generation receipt or near-group archive to receive.
`identity.cyclic_near_group.inspect_source_parent(parent)` consumes the result
of `evidence.category.read(root, include_construction=False)` and returns the
original theorem-bound mathematical source, its scoped finite orbit and an
`invertible_objects` coordinate map checked against every N coefficient when
available. The noninvertible object is outside that map. This read-only view
does not add a physical symmetry, positive metric or global identity claim.
Its `parent_proof` references the original product; the source's five mathematical
fields do not manufacture a new proof or retain the old source envelope.
An ordinary positive pentagon proof without the source theorem is insufficient
for this view, but remains a usable complete category input.

Old source-orbit archives remain unchanged: pass their `verification` child
to these ordinary readers. Their retired outer protocol remains recoverable
at its producing revision, not through a compatibility dispatcher. The general
exporter keeps identity `not_computed`; using the separate source view or a
finite source partition in a downstream task requires explicit receiving.
External-native records likewise need their qualified provenance-aware read
boundary. Do not coerce them into finite-symmetry parameters. In particular,
external field validation alone must not become complete N/F/R qualification,
and an imported record must retain its external provenance. These interfaces
can be added independently of high-rank category production; no new discovery
or full external-database census is required for development targets.

## Category-program output to a proposal task

[`category_handoff.inspect_category_run`](../../prototype/autotqft/realization/category_handoff.py)
by default reads the existing category worker ledger and reopens every recorded positive
through the public exporter. It checks proposal bytes, candidate ID, validation
ordinal, retained result and qualified identity against each other. The view
preserves malformed proposal slots, all recorded validation outcomes and tool
errors without tracebacks. A supplied DSH manifest adds policy-denied requests.
The worker ledger remains an operational snapshot, not category validity or a
guarantee that a still-running producer has finished.

Current structured constructions and supplied/generated complete presentations
retain the same independent proof in `verification/<ordinal>`. Optional original
construction information stays beside that proof without another N/F/R copy;
identity evidence is separate. A complete positive proof with identity uncomputed
has outcome `verifier_positive` and `identity_comparison=not_computed`, including
after a later identity failure. It appears in `complete_category_input_ordinals`;
`positive_validation_ordinals` counts only existing identity terminals. Neither
an identity failure nor an unrelated research failure negates retained validity.

Selecting a validation uses that same reader with only the selected proof join
enabled. Other ledger outcomes remain visible with `evidence_checked=false`,
without readiness or checked identity-comparison claims. The two ordinal lists
then contain only checked results, not every recorded positive. Optional DSH
accounting and other products are not opened; whole-run inspection remains
available when its complete evidence/accounting assessment is wanted.

Each positive occurrence binds its original proposal/input to its proof,
including the NF/NFR profile and any supplied reduction witnesses. It does not
run today's constructor or parameter validator. Original compact results under
`validations/<ordinal>` retain their scoped source/result checks; that layout
is not a requirement for new output. A ledger flag alone establishes neither
category validity nor the proposal/proof join.

The independent proof is also usable by explicit retained-root selection,
without a worker ledger or fabricated proposal provenance. This remains true
after producer interruption. A nonpositive receipt is never a category input.
Whole-run inspection checks all recorded outcomes for its own purpose; its
unrelated results and host accounting are not scientific prerequisites for
using one selected product. The [consumer co-review](../reports/theory-p1r-owner-handoff-2026-09-30.md#consumer-scientific-bindings-and-release-gap-disposition--2026-10-04)
records the outstanding caller cutover and receiving boundary.

The category `validate` tool also returns `identity_comparison` immediately:
`first_observed`, `duplicate` or `not_computed`, with earlier matching validation
ordinals and the explicit same-run/domain scope. The category proposer can act
on this feedback before its session ends. Identity equality is read from existing
qualified identities; there is no new equivalence algorithm or novelty claim.

`prepare_category_run_task` requires an explicit validation ordinal and uses
the existing lattice-task writer. With no `profile` or supplied `interpretation`,
it exports complete category input without physical predictions. An explicit
profile requests that extra mathematical check; an existing subject-bound
interpretation can instead be reused without recomputation. Supplying both is
an input error, not a silent choice of one. Direct `derive_pointed`,
`derive_self_dual`, `interpret_category_input` and `interpret_retained_category`
calls require the `profile` keyword: none implicitly classify a general BFC or
try successive profiles. This changes fresh invocation, not retained products.

The existing multiplicity-free physical profiles also accept explicit
`multiplicity@v2` coordinates when complete N has no multiplicity above one.
The public evidence owner first checks the original complete coordinates.
For interpretation only, the redundant indices equal to one are omitted;
intermediate channels, all F/R entries, bases and the original proof binding
remain unchanged. This is a coordinate view, not a new physical profile or a
projection of genuinely higher-multiplicity data onto scalar coordinates.

| Result | Consequence |
| --- | --- |
| `proposal_input_ready` | A fresh task contains the complete category, research brief, selected-occurrence feedback and existing lattice authoring references; it includes an interpretation only when explicitly requested or supplied. |
| `category_not_ready` | No complete retained category is bound to the selected validation; preserve the rejection/nonresult and create no task. Any saved complete proof remains separately readable through explicit retained-root selection. |
| `interpretation_unavailable` | The selected category remains verified, but this profile cannot supply the requested physical interpretation; retain the separate reason and create no task. |
| Inconsistent or missing source/evidence | Reject the handoff as an integrity/input failure, without a category nonexistence conclusion. |

A duplicate category can still supply a valid known target. No first-positive
or favorable-category selection is implicit. Outputs must be outside the
source run; handoff and input preparation launch no verifier process, LLM or
eigensolver. The same `lattice_task` API also accepts an explicit
`interpretation_profile` for direct retained-root use; a supplied interpretation
file and automatic profile cannot be selected together. See the
[operating commands](../guides/category-search.md#category-program-handoff).

The existing automatic profiles require scalar N/F/R (including the lossless
all-indices-one matrix view). The separate matrix producer above additionally
requires a supplied bound witness; this is not automatic witness discovery.
Fusion-only input cannot acquire braided/modular predictions through it.
Explicit `allow_uninterpreted=True` permits construction research with that
nonprediction retained; separately supplied interpretations must bind the same
complete subject and state their own scientific scope. Matrix `category_data`
navigation preserves ordered fusion bases, all exact entries including zeros,
and strict-unit Kronecker blocks; asking for R of N/F reports that no braiding
was supplied. Operator inventory and target comparisons preserve this same
validity/identity/interpretation separation. Sender tests do not substitute for
the full-chain owner's accepting commit.

Complete scalar/matrix accounting accepts implicit unit identities and explicit
admissible unit coordinates. Only nonunit coordinates count toward the required
full F/R universe; supplied unit entries cannot compensate for missing nonunit
entries. Their exact values remain the category verifier's responsibility.
Consumers preserve recorded coordinates and proof bindings instead of
normalizing or deleting them on read. N/F-only input still cannot supply R.

## Proposal and assembly consumer

The [LLM-driven lattice proposer design draft](lattice-proposer.md) describes
research, model generation, checks and feedback on top of this handoff, including the
reviewed DSH capability gaps. It does not change this export or freeze a
proposal schema.

`autotqft.realization.proposal.prepare_proposal` implements a small reviewable
view of the existing `HamiltonianProposal` and `HamiltonianAssemblySpec`
responsibilities. It takes a lattice-model file, a source formula/definition
file, a declared method and assembly notes. An optional retained category is
read through the public exporter; an optional construction relation remains
explicitly unverified. The result binds both input files, preserves the source
text, renders the interpreted model, and records the finite instance and the
remaining checks. Retain the bound physical file alongside this view; source
prose and notes never add Hamiltonian semantics. A model can be prepared and
computed without a target.

Successful interpretation means that the structured model has mechanical
meaning. It does not prove fidelity to an arbitrary source formula, Hermiticity,
an imposed symmetry, an effective-model approximation, or a realization claim.
Those require separate checks. The view does not implement automatic formula
translation and does not introduce new physical-model fields or a registered
proposal schema.

This view contains target data and proposal context. It belongs to the lattice
proposer and target-aware comparison roles, never the numerical agent. The
[agent boundary](realization-protocol.md#agent-roles-and-information-boundaries)
uses the [physical input exporter](numerical-input.md) for the model definition,
with separate access controls for metadata and indirect references.
Numerical planning and initial analysis use
that physical view and a numerical policy, without access to this export.

The [executed reference study](../reports/full-chain-reference-study-2026-09-08.md)
is a bounded second consumer: it reuses the existing positive pointed
interpretation, chooses a construction by its actual complete N/F/R output,
instantiates the existing edge-qubit definition and compares all columns with
an independent coordinate/Pauli formula. Failure to match the construction
does not imply nonrealizability. Reference, perturbation and product-control
roles are preserved; their finite numerical outcomes cannot extend the
reference construction's theorem to a parameter region.

The blind numerical agent binds the physical candidate to a capable consumer
and a cost-staged study: physical-definition checks first, low-lying spectrum and ground-space
splitting/isolation across feasible sizes and geometries next, followed by
selected discriminating measurements. S/T applicability, entropy region/state
requirements and alternative TQFT hypotheses retain their existing owners in
the [consumer requirements](lattice-contract-consumer-requirements.md).
Failure, unavailable capability and inconclusive evidence remain distinct
from a physical refutation. Complete spectra and scoped feedback now execute
in that reference study; general model proposal, normalization, numerical
adaptation and effective-model analysis remain incremental work.

Commands and focused validation are in
[Install and operate](../guides/lattice-models.md#category-input-for-realization-proposals).
