# ADR-0034 science-first boundary audit

**Date:** 2026-07-29
**Scope:** the proposed exact primary-artifact and validator boundary before
human rule-evolution review
**Disposition:** first draft returned for revision; the revised design closed
the identified textual gaps and was accepted prospectively by human decision
on 2026-07-29; proposal-only `N`, local-validity `F`, multiplicity-free
scalar-`F` subject, local-validity `R`, multiplicity-free scalar joint-`F/R`
subject, local-validity pivotal, multiplicity-free scalar pivotal-subject, and
local-validity balanced/Drinfeld-lineage slices now supply implementation
evidence; the nominated multiplicity-free scalar balanced-child identity and
lineage successor also supplies proposal evidence. Compatible unitarity,
global refinement enumeration and quotient, general matrix equivalence,
independent release replay, and immutable rule release remain open
**Authority:** audit and rule-candidate evidence only; no schema, validator,
identity, claim, migration, writer, or product authority

## 1. Scientific question

The audit asked whether proposed
[ADR 0034](../decisions/0034-exact-primary-artifact-envelopes-and-validator-boundaries.md)
can govern the transition from MC-1 through MC-6 proposal mechanisms to
released Atlas artifacts without weakening:

- exact category data at the selected profile;
- local categorical validity;
- candidate and global equivalence obligations;
- solver, quotient, and census completeness evidence;
- refinement-child and compatible-unitarity semantics;
- source-blind product causality and external-source immutability; or
- fail-closed uncertainty and human release authority.

The audit applied the project decision order: scientific correctness, evidence
and replay, data integrity, and coverage all precede performance or
convenience. Runtime, RAM, compression, and materialization were not acceptance
criteria.

## 2. Executive disposition

The first draft had the correct scientific direction:

- `N/F/R` and applicable refinement coordinates remained complete exact
  primary data;
- sparse storage was allowed only as a lossless representation of a complete
  logical function;
- modular data, fingerprints, and external labels could not replace category
  coordinates;
- solver/search evidence remained available without becoming a universal
  category row format; and
- distinct exact presentations and proof histories were retained.

It was nevertheless not acceptable as a released rule. Six gaps could have
changed scientific meaning during implementation:

1. no explicit Stage-I semisimple scope boundary;
2. a circular transition from parseable artifact bytes to category subject
   identity;
3. an under-specified complete matrix `F/R` presentation and algebraic-field
   bridge;
4. a compatible-unitarity shorthand weaker than accepted ADR 0022;
5. an ambiguous use of “full ideal”; and
6. incomplete external-source, legacy-migration, and conflict boundaries.

The revised design records corrections for all six. Human review accepted that
design prospectively on 2026-07-29; this is not an immutable rule release. No
existing proposal registry or validator inherits the corrected semantics.

## 3. Decision-by-decision audit

| First-draft area | Scientific disposition | Required correction now recorded in the revised proposal |
|---|---|---|
| Complete exact primary data | Direction passes | Restrict the rule to the Stage-I finite semisimple complex-linear category Atlas and distinguish it from TQFT and realization claims |
| Artifact/subject binding | Release-blocking | Separate physical blob, decoded logical presentation, profile-validity proposition, and semantic equivalence-class subject; validity must precede semantic subject minting |
| Sparse or compact encoding | Direction passes | Compare canonical decoded logical functions; keep blob provenance separately; represent a derived empty universe without treating missing data as empty |
| `N` presentation | Conditional | Keep the complete integer tensor and declared duality as presentation data while leaving based-ring axioms and canonical based-ring identity to the proposition layer |
| `F/R` presentation | Release-blocking | Bind all block shapes, multiplicity indices, fusion-space bases, matrix directions, unit/duality conventions, gauge semantics, exact scalar embeddings, and complete key universes |
| Pivotal/balanced/unitary refinement | Release-blocking | Preserve ADR 0022's complete Drinfeld lineage and atomic same-ribbon-child metric/dagger/duality/positivity obligations |
| Solver/full-ideal evidence | Conditional | Separate the complete polynomial problem presentation from claim-specific proof artifacts; distinguish the ideal, finite generators, and any computed Groebner basis |
| Validator layering | Conditional | Run direct local axioms separately from claim-specific theorem, equivalence, novelty, census, and genesis obligations; forbid callback-selected verdicts |
| Multiple presentations/conflicts | Direction passes | Treat alternate encodings of one logical presentation separately from alternate mathematical presentations; declare conflict only on the same exact normalized claim key |
| External and legacy material | Release-blocking | Keep raw sources immutable, permit validation-derived/product envelopes only in their own layers, and require adapter-or-disposition accounting rather than universal relabelling |
| Human rule gate | Passes | Record prospective design acceptance separately from immutable rule release; schemas, validators, controls, independent replay, and migration dispositions still require explicit release review |

## 4. Identity ordering is the central correction

The first draft allowed the primary-artifact validator to establish an “exact
subject” while deferring the categorical proposition. This is unsafe for an
invalid `N`, `F`, `R`, or refinement proposal: a complete coordinate table is
a mathematical presentation, but it is not yet a based ring, fusion category,
braided category, or refinement child.

The corrected order is:

```text
blob bytes
  -> canonical decoded coordinate presentation
  -> exact category-profile proposition
  -> claim-required exact equivalence
  -> semantic category/refinement subject
  -> admission
```

This ordering also resolves the sparse/dense identity question. Two lossless
encodings of the same canonical logical presentation retain separate byte and
provenance records but do not manufacture two mathematical presentations.
Gauge- or basis-distinct presentations remain separate logical artifacts and
may meet only through released exact equivalence.

The currently proposed subject/artifact registry does not express these layers
strongly enough. It requires a successor version; changing the prose while
keeping the old identity profile would not close the defect.

## 5. Exact coordinate closure

For `N`, complete closure means the finite simple-object index set, unit,
declared duality, and every ordered-triple integer coefficient. A complete but
invalid tensor may support a refutation but cannot mint a based-ring subject.

For `F` and `R`, “every key” is not meaningful until the block universe and
bases are fixed. The release rule must reconstruct the universe from the exact
parents and bind multiplicity indices, source/target block orders, associator
and braiding directions, strict-unit or unitor reconstruction, duality data,
and the exact scalar semantics. A missing key can be a reconstructed zero only
under that released decoder.

The accepted `spec@v3` algebraic-root syntax is an exact value language, not by
itself a proof that the scientific scope is complete. ENO Theorem 2.30 supplies
the algebraic-number-field model for the fusion-category scope, with its
semisimple characteristic-zero hypotheses. The selected braiding and
refinement bridges still require explicit theorem or local algebraic closure;
the implementation cannot turn its current `QQBar` reach into an unstated
field boundary.
<!-- scientific-ref: ENO_algebraic_number_field_model@arxiv_math_0203060v11 -->

## 6. Refinement and compatible unitarity

The first draft's “positive Gram-block/isometry witness” was not a safe summary
of ADR 0022. A parent metric establishes at most parent unitarizability. A
positive child-compatible claim also binds standard duality, exact braiding or
the checked automatic-unitarity theorem, induced pivotal data, twist, ribbon
predicate, positivity, and the same exact ribbon child.

The revised text explicitly preserves the Drinfeld-induced pivotal lineage and
the Yamagami/Galindo theorem hypotheses. Rejection of one metric or bounded
ansatz remains unresolved rather than a non-unitarizability proof.
<!-- scientific-ref: EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30 -->
<!-- scientific-ref: Bartlett_pivotal_indicator_and_operator_formula@arxiv_1502_02882v2 -->
<!-- scientific-ref: Yamagami_unitary_F_basis_criterion@doi_10.2969_jmsj_1191593955 -->
<!-- scientific-ref: Galindo_unitary_braiding_and_ribbon@arxiv_1209_2022v3 -->

## 7. Full-ideal semantics

The audit preserves, rather than weakens, the project's full-ideal principle.
For any solver-backed enumeration, nonexistence, quotient, or census claim, the
complete defining problem and every claim-bearing certificate remain immutable
and replayable. A solution table cannot replace them.

The correction is terminological and logical. An ideal is not the finite list
of all of its elements, and a Groebner basis is one derived representation or
proof tool. The complete problem therefore binds the coefficient domain,
variables, complete generator system or exact reconstruction, equations,
inequations, localizations, saturation, gauge, and chart cover. The complete
problem and each proof artifact have separate content identities: every
certificate binds the exact problem or chart it proves, while the selected
claim binds all evidence on which its result depends. A subideal contradiction
can prove global emptiness only through an exact membership argument bound to
that full problem. Positive enumeration still requires every chart problem,
exact emptiness evidence for empty charts, and the solutions, exact checks,
point counts, and quotient evidence for nonempty charts.

This distinction is not a memory optimization. It prevents both loss of
completeness evidence and an incorrect requirement that every exact
construction manufacture one solver-specific data structure.

## 8. Stage-I and external-union alignment

The corrected boundary preserves ADR 0024's claim-calibrated lanes. One-object
existence does not acquire solution-family or global-quotient exhaustion, but
novelty, finite census, and product genesis retain their respective exact
identity and completeness obligations.

It also preserves ADR 0031's provenance separation. Raw AnyonWiki,
Gannon--Hoehn--Yamauchi, and Kac rows remain immutable source records even when
they expose incomplete category data. A complete blind-product subject or a
separately labelled validation-derived reconstruction supplies the exact
coordinates used for reproduction. Neither layer completes an external source
in place.

## 9. Required evidence after the human design decision

The prospective design acceptance does not release a rule. Immutable release
still requires:

1. successor blob, logical-presentation, validity, and semantic-subject schemas;
2. fixed content-bound decoders and profile-specific coordinate-universe
   reconstructors;
3. vertical `N`, `F`, `R`, refinement, and compatible-unitarity controls,
   including scalar, genuine-multiplicity, empty-universe, gauge, malformed,
   incomplete, and wrong-child mutations;
4. direct ordinary exact proposition replay;
5. claim-calibrated equivalence and completeness evidence;
6. independent component/dependency/runtime replay;
7. adapter-or-disposition accounting for every in-scope current and legacy
   artifact type; and
8. explicit human release review before any remint, migration, admission, or
   writer activation.

Implementation should proceed as vertical scientific slices after the common
identity/envelope primitives: `N`, then `F`, then `R`, then refinement and
compatible unitarity, and only then assembled admission. This exposes each
artifact/proposition boundary before dependent layers harden around it.

No full pre-push or product campaign is evidence for this proposed rule by
itself, and no performance result can waive an item above.

### Evidence status after the `N/F/R` and scalar subject candidates

Items 1--4 have proposal evidence for `N`. The candidate
separates physical, logical, validity, and semantic identities; reconstructs
the complete rank-cubed tensor from explicit dense or sparse semantics; and
requires agreement between the ordinary exact checker and an independently
written dense left-regular replay before minting a based-ring subject. The
controls include invalid complete tensors, noncommutative data, arbitrary-size
coefficients, identity tampering, encoding mutations, and an exhaustive small
rank-two differential fixture.

The F candidate adds proposal evidence for the physical, logical, and local-
validity portions of items 1--4. It reconstructs the complete associator
matrix function from its exact logical `N` parent, preserving every fusion-
space basis index, path order, convention, and exact scalar. Dense and strict-
unit-compact encodings agree only after full logical reconstruction. The F
proposition requires the exact positive `N` proposition and agreement between
the ordinary matrix verifier and a separately written exact matrix replay.
Controls exercise scalar, indexed non-rational, gauge-related, rank-one, and
genuine-multiplicity `Rep(A4)` presentations as well as incomplete, malformed,
singular, and pentagon-breaking mutations.

The scalar successor now supplies proposal evidence for the claim-required
multiplicity-free part of item 4. It consumes only a replayed positive F
proposition, reconstructs the complete scalar coordinate function, rechecks
the `N`-derived universe and fusion axioms in Julia, computes the canonical
`Aut(N)`-by-saturated-character-lattice orbit signature, and mints the existing
full `SP2` identity. Python separately remints that exact identity envelope
and its based-ring parent. Gauge, relabel/order, inequivalent-cocycle, empty-
coordinate, real zero-support rank-six, and adversarial receipt/registry
controls pass. The component is scope-limited and rejects matrix and R use.
The apparently omitted unit-adjacent scalar gauges are not a completeness
loss: strict-unit associator preservation makes them one common scalar, and a
scalar coboundary in the F-action kernel normalizes that scalar to one. The
remaining non-unit-input vertices are exactly the complete character-matrix
columns. This closes the scalar `equivalence@v1` normalization only; it does
not discharge the separate general matrix `equivalence@v2` bridge.

The R successor adds proposal evidence for the physical, logical, and local-
validity portions of items 1--4. It reconstructs the complete ordered
braiding-matrix function from one exact F parent, binds source-row and target-
column Hom-space conventions, and permits omission only of mechanically fixed
strict-unit identity blocks. Its adapter rederives the complete F logical
parent before accepting R. The ordinary matrix verifier and an independent
entrywise multiplicity-contraction replay must agree on block invertibility
and both hexagons. Exact-root semion, rank-one, invalid complete R tables,
asymmetric scalar gauge, noncommutative `Vec(S3)`, and non-diagonal
GL(2)-gauged `Rep(A4)` controls pass. The candidate computes no semantic
identity, modularity, ribbon child, global braiding enumeration, or quotient.
<!-- scientific-ref: EGNO_braiding_hexagons@tensor_categories_2015_def_8_1_1 -->

The scope-limited scalar joint successor now consumes that unchanged positive
R proposition and identifies the exact `Aut(N)`-by-joint-gauge orbit of its
single complete multiplicity-free presentation. It uses the simultaneous
`F/R` action from Davidovich--Hagge--Wang and the complete concatenated
character matrix. On each fixed support, equality of every saturated integer-
left-kernel monomial is necessary and sufficient because Smith reduction over
the complex torus makes every nonzero power equation solvable. The exhaustive
based-ring automorphism minimum then closes the registered scalar semantic
identity. The strict-unit reduction loses no scalar gauge orbit: the F-trivial
scalar coboundary used to normalize unit-adjacent gauges also has trivial
relative action on R. Python independently reconstructs both character
matrices and canonical saturated kernels and remints the full exact R subject
and F parent. Semion/anti-semion separation, asymmetric simultaneous gauge,
relabel/order, rank-one empty-universe, genuine-multiplicity fail-closure, and
receipt/registry/global-claim mutations pass.
<!-- scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1 -->
<!-- scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1 -->

This still closes no item globally. The new component proves neither global
braiding enumeration nor solution-family exhaustion or exhaustive joint
quotienting, and general matrix equivalence remains open. The Python envelope
and lattice replay is stronger than an address check but is not a fully
independent mathematical implementation of the orbit theorem. Parser, primary-artifact,
proposition, and scalar subject callables remain partial candidates rather
than released claim-runtime adapters. Fresh independent identity replay,
cross-language registry release replay, refinement, global
equivalence/completeness, runtime attestation, real legacy disposition, human
release, admission, and product evidence remain open. All affected suite roles
therefore remain globally open.

### Evidence status after the pivotal single-child successor

The pivotal primary slice now has a distinct scope-limited semantic successor.
It accepts only a complete proved-valid multiplicity-free pivotal proposition,
reconstructs and rechecks the exact F parent and local pivotal child, and mints
the existing child profile from the complete coordinate orbit under the exact
F-parent-signature minimizers. It neither invokes nor weakens the stronger
Smith-enumerated global refinement bundle.

Rank-one, `Z2`, non-real `Z3`, and matrix `Rep(A4)` controls close the empty-
universe, distinct-child, nonspherical-retention, parent-stabilizer action, and
matrix fail-closure boundaries. The decisive nontrivial `V4` cocycle control
has based-ring automorphism order six but yields four input characters in
three semantic classes with sizes `[1,1,2]`; the `[1,3]` partition from using
all of `Aut(N)` is therefore mechanically excluded. Registry, parent,
coordinate-universe, child-orbit, global-claim, scope, and release mutations
also fail closed.
<!-- scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1 -->
<!-- scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1 -->

This evidence closes only the identity of a nominated scalar child. The
Python side independently rebinds the exact envelope but does not supply a
second mathematical derivation of the stabilizer computation. Independent
mathematical replay, complete child enumeration and quotient, general matrix
equivalence, later refinement profiles, immutable release, admission, writer,
and product authority remain open. The integration run also confirms that
scientific development continuously exercises the whole vertical chain:
contract loading, repeated parent replay, local verification, and equivalence
must be timed separately. Resource measurements are diagnostic only and
cannot waive or truncate any proposition.

The follow-up call audit classified those executions by proposition rather
than by cost. In the two-child `Z2` chain, five `F` replays represented one
unchanged exact parent, four pivotal replays represented two exact children,
and both scalar identity kernels represented two distinct child obligations.
The accepted private transaction-local path therefore executes `1 / 2 / 2`,
binds complete canonical identity bytes rather than a digest alone, and leaves
the registered full-replay component unchanged. Wrong-kind, changed-byte, and
serialization controls fail; full-path and reuse-path resolution bytes agree.
No independent replay, enumeration, equivalence, completeness, admission, or
release obligation was removed. The dedicated
[science-first execution audit](pivotal-transaction-validation-reuse-audit-2026-07-29.md)
owns the detailed boundary and diagnostic measurements.

### Evidence status after the balanced local-validity successor

The balanced primary slice now accepts one dense complete exact twist
presentation under one replayed positive R proposition. It checks every full
double-braiding block, retains a valid balanced non-ribbon child, derives the
pivotal presentation from the fixed Drinfeld convention rather than accepting
producer-supplied coordinates, replays every pivotal block, and requires
ribbon duality to agree with sphericality of that exact derived presentation.
Semion, non-ribbon pointed `Z3`, and genuine-multiplicity `Rep(A4)` controls
exercise the sign-sensitive, retained-negative-classification, and matrix
paths respectively. Invalid, incomplete, wrong-parent, reminted, and
authority mutations fail closed.
<!-- scientific-ref: EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30 -->
<!-- scientific-ref: Bartlett_pivotal_indicator_and_operator_formula@arxiv_1502_02882v2 -->

This is local proposition evidence only. It mints no balanced, ribbon, or
induced-pivotal semantic subject and proves no all-child enumeration,
quotient completeness, general matrix equivalence, compatible unitarity,
release, admission, or product claim. The exact scope and controls are
recorded in the
[balanced local-validity audit](balanced-local-validity-and-registry-loading-audit-2026-07-29.md).

### Evidence status after the scalar balanced-child successor

The scalar successor now closes the exact semantic identity of one nominated
proved-valid multiplicity-free balanced child. It exhausts the complete
fusion- and braided-parent stabilizers, identifies the balanced child under
the latter and the verifier-derived pivotal child under the former, and
replays the Drinfeld action square for every braided-parent action. Applicable
spherical and ribbon-v2 wrappers are bound only to those exact endpoints.

This was differentially checked against the persisted all-child pointed-`Z3`
bundle: ribbon and non-ribbon local inputs reproduce byte-identical child and
lineage identities, with wrappers present exactly in the ribbon case. The
strict `V4` control separates six fusion stabilizers from two braided
stabilizers and a size-two balanced orbit from a size-three pivotal orbit.
These controls protect equivalence accuracy without converting the local path
into an all-child completeness claim.
<!-- scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1 -->
<!-- scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1 -->
<!-- scientific-ref: EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30 -->

The component overlay registers only the scope-limited balanced subject role.
An internal proposition-to-lineage bundle is not the claim runtime's
additional-artifact endpoint-connection verdict; that differently shaped role
remains fail-closed. Independent mathematical replay, global refinement
enumeration and quotient, general matrix equivalence, compatible unitarity,
release, admission, writer, and product authority also remain open. The exact
boundary is recorded in the
[balanced scalar subject and lineage audit](balanced-scalar-subject-and-lineage-audit-2026-07-29.md).
