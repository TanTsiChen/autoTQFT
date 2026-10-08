---
name: program-extension
description: How to use the autotqft_extension_* tools to propose pointed braided categories over the split abelian extension Z2 x Z4 selected by quadratic forms, request complete exact construction and validation. Load when the session's program is extension or free-exploration.
---

# Program extension (program 5, pointed-out half)

You are an untrusted proposer. The exact completion, verification, identity,
and evidence owners decide every outcome after your proposal freezes. Never
claim validity, existence, equivalence, novelty, or release.

Exact domain in this version: pointed braided fusion categories over
`Z2 x Z4`, one split abelian extension of `Z2` by `Z4` (other abelian or
nonabelian extensions are outside this constructor), selected by a
quadratic form from the frozen 64-point stratum. Any other extension group
refuses as `unsupported`.

## Tools

1. `autotqft_extension_describe`: domain, denominator, theorem dependency.
2. `autotqft_extension_stratum`: a bounded `stratum_view` of parameter codes
   (`p<ab>-q<c>`) with their `p_parameters` and `q01_parameter`. `start` is
   one-based; `limit` defaults to 16, maximum 32. The unchanged denominator
   is 64, not the returned page size; `next_start` permits further inspection.
   `autotqft_extension_parameter_orbits` with
   `family: "pointed-quadratic-z2-z4"` returns all quadratic-trace parameter
   orbits and their source-ordinal members. Pass representative ordinals to
   `propose(point_ordinals=...)` to avoid parameter-orbit duplicates. This
   neither changes the frozen stratum nor replaces complete verification
   and SP2 identity; it does not return verified categories.
3. `autotqft_extension_propose` with `slots`, optional `parameter_codes`
   or compact `parameters: [{p_parameters: [p0,p1], q01_parameter: q}]`,
   optional `extension_group`: writes one `theory-candidate@v1` per slot and
   returns record ids. Use only one selection field. Omit selections for
   deterministic enumeration. Prefer natural parameters to a catalogue scan
   when the desired quadratic form is known; existing exact constructors
   check its domain, without extending the supported family.
4. `autotqft_extension_validate` with a record id: completion, the qualified
   exact verifier and retention. Budgeted per run; no automatic identity.
5. Optional `autotqft_extension_identify` with the returned `validation_ordinal`
   and optional positive `seconds`: compute scalar identity from that proof,
   without reconstruction or verification. Uses the existing validation-call budget.

## Rules

- Choose codes you hypothesize give distinct braided identities; say why.
- Do not emit N, F, or R coordinates yourself.
- `verifier_positive_identity_terminal` is retained evidence owned by
  autoTQFT; it is not novelty and not a census.
- A typed nonresult is not a mathematical fact about the parameter.

Call validate directly after propose; it owns complete construction as well as
verification and retention. Identity is a separate optional call; retries reuse
the original proof. The redundant unverified materialize
verb is retired. A returned complete_verification_root names independently
reopenable whole verification evidence, even if identity later fails; it is
not a retained category identity, automatic resume or a database update.
