# ADR-0042 assurance-qualification implementation audit

Date: 2026-08-07

Status: additive release-candidate implementation; focused exact-byte and
complete current-byte scalar/A1 gates pass; immutable activation and every
downstream authority remain absent.

> **Current-byte remint annotation (2026-08-07):** the digest values in the
> original execution record below describe the bytes reviewed by that run and
> are retained as historical evidence. A later full-chain no-algebra control
> exposed downstream replay of already-admitted N mathematics. The corrected
> exact-envelope validator and its source-bound successor remint changed the
> current component-v25, effective-v25, and Runtime-v12 semantic SHA-256 values
> to `54ce1fa70787e61a5b04c12fe0212f5936392444beeaa02729a1b62d5dca26b5`,
> `fb816364f2b7f9ff71680ebe5256c875bf42e35e739d2548698c305a24d3c19e`,
> and `3e43e289a7963256e219899b098b5123dcb37c910ddfe599364a7eaf6e7c7a2a`.
> The qualification proposition, 83-profile registry identity, fail-closed
> semantics, and zero-authority boundary are unchanged. The remint and its
> fresh-process controls are recorded in the
> [whole-chain audit](solver-verifier-chain-and-plan-pre-full-validation-audit-2026-08-07.md).

## Scientific question

[ADR-0042](../decisions/0042-released-scalar-a1-category-identity-membership-and-assurance.md)
requires pair and selected-scope partition claims to remain normalized,
evidence-independent mathematical claims. A consumer that eventually treats
those claims as released must separately prove that:

1. every exact membership named by a pair has at least one matching complete
   release assurance;
2. every exact membership in the selected scope has at least one matching
   assurance;
3. every retained partition pair proof has its own qualification; and
4. missing, duplicate, crossed, or unrelated support fails closed.

The implementation must not change membership, pair, selected-scope, or
partition identity merely to attach evidence. It must not rerun category
algebra in this downstream support layer.

## Implemented boundary

The implementation is additive:

- `identity_domain_registry_artifact_v18.py` keeps the complete v17 registry
  unchanged and adds only `RPQ` and `RSQ` evidence-bearing identity domains.
  Its semantic SHA-256 is
  `4acec59ca3b33c22dbb394c59fdf0e9db909625841e9eed3c49bb5ad21575d70`.
- `solver_verifier_category_v2_release_qualification_candidate.py` mints
  separate pair- and partition-qualification records. Multiple distinct
  assurances for one membership are retained rather than coalesced. A
  singleton partition is valid with membership support and zero pair proofs.
- `solver_verifier_category_v2_release_qualification_profile_registry.py`
  preserves all 80 scalar/A1 release profiles byte-for-byte and adds exactly
  one typed Runtime profile plus the two qualification profiles. The
  resulting 83-profile registry is
  `closed-artifact-profile-registry-sha256-e010c45b75950516bcf3a5fbcb02670f5668c3f6022e8db4b217fb9553844bc8`.
- component v25 and effective v25 bind only the new qualification compiler and
  scope. Their semantic SHA-256 values are respectively
  `4a823587220f7e36473610b1d7bae991ebfd5dc8af82e4ced99321d60e4d3957`
  and
  `75d6c7fbbdce16459abe08fc5c02afd62f5d3ffe3b8b860ea5e12eb6100718d9`.
  Effective v25 removes exactly the implementation blocker
  `assurance_qualified_pair_and_partition_qualification`; it retains every
  other activation and deferred requirement.
- Runtime-v12 binds the exact Runtime-v11 predecessor, effective v25,
  identity registry v18, the 83-profile registry, all selected implementation
  sources, and the fixed adapter. Its semantic SHA-256 is
  `545917ce7478fd79c898ef4080fac2bdc9eb09f1816a7ae39966ee91266ef7b8`.
  Its capability is process-local, immutable, noncopyable, and
  nonserializable.
- `solver_verifier_category_v2_release_qualification_adapter.py` accepts no
  caller-selected component, identity, profile, Runtime root, or callback. It
  selects exact assurances for each retained pair, builds every pair
  qualification and the final partition qualification, makes that partition
  qualification the sole scientific closure root, freshly resolves the
  closure, and then revalidates the exact Runtime through the fixed
  Runtime-v12 loader.

No function in the qualification core or adapter calls a solver, ideal
engine, pentagon or hexagon implementation, C6, C7, or an equivalence search.
This layer checks exact support relations over results already produced by the
scientific chain.

## Active-profile-registry meta-boundary

The closed-artifact protocol reserves the active compiled profile registry as
manifest metadata and deliberately forbids treating that same artifact as an
ordinary record-dependency edge. The first Runtime-profile draft violated
that rule.

The corrected design retains a typed profile-registry reference in
Runtime-v12 and also places the byte-identical canonical registry document in
the Runtime source closure under a read-only JSON-source alias. The Runtime
record mechanically requires exactly one such alias and equality of SHA-256,
byte count, and media type with the typed binding. The closure builder still
injects and independently validates the active compiled registry. This
provides transitive exact-byte source binding without weakening or globally
changing the closure protocol.

## Focused evidence

The following focused controls pass on the final hashes above:

- exact v17-to-v18 identity lineage and no authority;
- unchanged 80-profile base plus exactly three support profiles;
- multiple assurances for one membership;
- singleton zero-pair qualification;
- missing, duplicate, crossed, unrelated, and substituted-Runtime rejection;
- pure membership, pair, selected-scope, and partition bytes unchanged;
- exact component/effective predecessor continuity and one-blocker removal;
- typed Runtime/source-alias equality, complete transitive source closure, and
  fresh resolver replay;
- fixed noncopyable Runtime capability and qualification session; and
- every release, current-view, writer, product, census, genesis, admission,
  equivalence, and scientific authority flag false.

The fresh-process aggregate gate ran all twelve ADR-0042 predecessor and
successor controls in dependency order and exited zero in 1,565.63 seconds.
Maximum RSS was 194,953,216 bytes and recorded swaps were zero. These resource
measurements are diagnostics, not acceptance limits.

The complete real scalar/A1 current-byte vertical also exited zero. Both
scientific routes completed their exact validity, independent C6, native
N/context, admission, SP2 membership, independent C7, common category-v2, and
release-basis paths. The two distinct exact-presentation memberships and their
two route assurances retain one common mathematical category identity, one
terminal `EQUIVALENT` pair, and one two-member class. The final sole Runtime-
v12-bound partition-qualification root covers both exact membership assurances
and the retained pair proof under the 83-profile registry. Category algebra
remained fatal in downstream joins, cross-route evidence substitutions were
rejected, and the pure membership, pair, selected-scope, and partition bytes
were unchanged. The run took 18,727.87 seconds, used at most 1,138,475,008
bytes of resident memory, and recorded zero swaps. These are measurements, not
scientific cutoffs or resource constraints.

The repository privacy scan and scientific-reference dependency check also
pass. This work implements an internal evidence contract and introduces no
new paper-derived mathematical assertion.

## Performance observation

One-second read-only samples of the fresh focused gate and full vertical
during cold control-plane initialization were dominated by nested source-
registry traversal and file `stat`, `lstat`, and `open` operations, not by a
solver, category algebra, or result-file logging. Resident memory remained
well below the project's soft pressure-test scale at that point. These are
diagnostics, not limits and not permission to skip source validation. A later
performance audit may remove repeated same-process traversal only if exact
source bytes, dependency occurrences, collision behavior, fixed Runtime
semantics, and genuinely fresh closure replay remain identical.

The complete vertical is substantially slower than the preceding 7,534.18-
second 80-profile baseline even though its peak resident memory is comparable.
The observed control-plane traversal is therefore a concrete follow-up audit,
not a reason to weaken validation or a basis for any scientific nonclaim.

## Nonclaims and remaining gates

This candidate does not establish fresh *released* assurance, immutable
identity/profile/component/runtime activation, an authenticated release
package, current-scope closure, identical-presentation multi-origin release
qualification, a guarded writer, external-union reproduction, or genesis.
The Runtime therefore keeps the corresponding blockers, including
`current_byte_scalar_a1_release_vertical_qualification`. The complete external
execution record now exists, but Runtime-v12 is an immutable candidate and the
blocker cannot be flipped in place; it is removed only by a separately
reviewed successor during authenticated activation. General matrix identity
and pair authority remain a distinct deferred lane.
