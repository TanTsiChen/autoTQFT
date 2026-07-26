# Categorical refinement profiles — accepted release scope

**Audience:** theory-track builders and rule-evolution reviewers
**Status:** accepted scope 2026-07-25 under ADR 0018; implementation pending
**Owner:** `T-UNIT-RIB`
**Authority:** ADR 0017 fixes the semantic separations; ADR 0018 accepts the
release quantifiers. This document owns their implementation design.

## Scientific proposition

Bare `(N,F)` data define a fusion-category parent after rigidity is verified. Bare
`(N,F,R)` data define a braided-category parent after the hexagons are verified. Neither
parent silently contains a pivotal, spherical, ribbon, or compatible unitary structure.
Those structures are additional mathematical data and can change dimensions, twists,
modular data, and the resulting TQFT.

The proposed catalogue hierarchy is:

| Parent or child | Supplied or constructed data | Exact admission obligation |
|---|---|---|
| fusion parent | `(N,F)` plus rigidity | pentagon, invertible associator blocks, duality bubbles |
| pivotal child | monoidal natural isomorphism `j: Id -> **` | pivotal coherence |
| spherical child | a pivotal child | equality of left and right traces on all simples |
| braided parent | fusion parent plus `R` | both hexagons and exact Müger-center computation |
| balanced child | braided parent plus compatible pivotal/twist data | balancing coherence |
| ribbon child | balanced child | dual compatibility; equivalently the admitted spherical compatibility in the braided setting |
| modular child | ribbon child | nondegenerate braiding / invertible exact S |
| compatible-unitary witness | positive Hermitian forms compatible with tensor, duality, F, and R data | exact positivity and isometry equations in the supplied presentation |

Parent records remain valid even when no refinement has yet been found. Conversely, “no
refinement exists” is a quantified negative claim: it requires an exhaustive exact
refinement solver and certificate, not a failed search.

## Accepted completeness quantifiers

For every fusion-category parent in the declared ring/F window:

1. enumerate every pivotal-structure orbit under parent equivalence;
2. classify every pivotal child as spherical or non-spherical; and
3. preserve a certified zero-child result when the relevant refinement ideal is empty.

For every braided parent in the declared F/R window:

1. propagate its pivotal children to the corresponding balanced structures;
2. enumerate and verify every ribbon-structure orbit;
3. classify every ribbon child by its exact Müger center and modularity; and
4. retain balanced non-ribbon children rather than dropping them from the classifier.

This scope intentionally applies to pseudo-unitary parents as well. The canonical
positive spherical structure of a pseudo-unitary fusion category is a distinguished,
theorem-backed child and a useful exact fast path. It does not prove that other
pivotal/spherical orbits should be deleted from a catalogue whose objects include those
refinements.

Existence of a pivotal structure on an arbitrary fusion category is not assumed. The
pipeline must be capable of returning either a complete finite child set or an honest
`UNRESOLVED`; a general existence conjecture cannot be used as an implementation shortcut.

## Compatible unitarity is a separate axis

Pseudo-unitarity is the intrinsic global-dimension equality fixed by ADR 0017. It does
not prove that compatible positive Hermitian forms exist. A unitary claim therefore
requires an explicit metric/dagger witness or an exact existential construction.

If such a structure exists, uniqueness theorems reduce category-level duplication; they
do not supply existence. In the braided unitary case, the braiding and unitary ribbon
structure have strong uniqueness results, but the pipeline must first prove that the
parent is unitarizable. The profile key therefore records the proved structure and its
witness/equivalence class without treating an arbitrary presentation's ordinary singular
values as invariants.

## Equivalence and storage

- Every child key includes the parent equivalence orbit and the refinement orbit.
- Fusion-ring automorphisms, vertex-basis gauge, and monoidal natural isomorphisms act
  jointly; quotienting them in separate, order-dependent hashes is insufficient.
- The same spherical/ribbon object reached through two construction paths is stored once,
  with multiple provenance edges.
- Canonical pseudo-unitary and unitary children carry theorem/construction provenance, not
  a special identity rule that suppresses other children.
- Historical `UMTC` and `MTC_nonunitary` labels remain evidence assertions and do not
  populate current children until the new checker and key validate them.

The input schema, refinement equivalence, child key, and completeness witness need one
versioned release. Existing `spec@v1` and `spec@v2` are embedded only as parent data; they
are not reinterpreted as carrying an omitted refinement.

## Implementation order inside theory step 5

1. Specify exact pivotal, spherical, balancing/ribbon, and positive-metric tensors,
   including basis-change laws and typed completeness semantics.
2. Land checkers before solvers, with positive, negative, gauge-transformed, and
   non-spherical controls.
3. Prove the refinement-equivalence key on a nontrivial mini-trial.
4. Enumerate all pivotal/spherical children of fusion parents in the declared window.
5. Enumerate all balanced/ribbon children of braided parents and derive exact S, T, Gauss
   phase, and central charge only on admitted ribbon children.
6. Construct/check compatible-unitary witnesses and attach the resulting axis.
7. Replay historical profile rows, retaining every unresolved existence or completeness
   obligation explicitly.

## Accepted rule-evolution decision

The accepted release scope is the full hierarchy above over whatever finite parent
windows are declared: fusion parents with all pivotal/spherical children, braided parents
with all balanced/ribbon children, and compatible unitarity as an independent proved
axis. ADR 0018 accepts this quantified scope; it does not pre-approve a particular
solver, certificate format, or generated verdict.

Primary theorem guardrails:

- Etingof, Nikshych, and Ostrik,
  [On fusion categories](https://arxiv.org/abs/math/0203060): the canonical positive
  spherical structure on a pseudo-unitary fusion category.
- Drinfeld, Gelaki, Nikshych, and Ostrik,
  [On braided fusion categories I](https://arxiv.org/abs/0906.0620): braided,
  spherical, and modular structure relations.
- Galindo,
  [On braided and ribbon unitary fusion categories](https://arxiv.org/abs/1209.2022):
  unitarity of braidings and the unitary ribbon result in the unitary setting.
- Reutter,
  [Uniqueness of unitary structure for unitarizable fusion categories](https://arxiv.org/abs/1906.09710):
  uniqueness conditional on unitarizability, not existence.
