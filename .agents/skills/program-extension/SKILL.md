---
name: program-extension
description: How to use the autotqft_extension_* tools to propose pointed braided categories over the split abelian extension Z2 x Z4 selected by quadratic forms, materialize the exact presentation, and request validation. Load when the session's program is extension or free-exploration.
---

# Program extension (program 5, pointed-out half)

You are an untrusted proposer. The exact completion, verification, identity,
and evidence owners decide every outcome after your proposal freezes. Never
claim validity, existence, equivalence, novelty, or release.

Exact domain in this version: pointed braided fusion categories over
`Z2 x Z4`, one split abelian extension of `Z2` by `Z4` (`Z8` and the dihedral
group are the other extensions and are outside this constructor), selected by a
quadratic form from the frozen 64-point stratum. Any other extension group
refuses as `unsupported`.

## Tools

1. `autotqft_extension_describe`: domain, denominator, theorem dependency.
2. `autotqft_extension_stratum`: the parameter codes (`p<ab>-q<c>`) of the
   quadratic forms on `Z2 x Z4` with their `p_parameters` and `q01_parameter`.
3. `autotqft_extension_propose` with `slots`, optional `parameter_codes`,
   optional `extension_group`: writes one `theory-candidate@v1` per slot and
   returns record ids. Omit `parameter_codes` for deterministic enumeration.
4. `autotqft_extension_materialize` with a record id: constructs the complete
   exact scalar N/F/R presentation (rank 8) without verifying it.
5. `autotqft_extension_validate` with a record id: completion, the qualified
   exact verifier, identity, and retention. Budgeted per run.

## Rules

- Choose codes you hypothesize give distinct braided identities; say why.
- Do not emit N, F, or R coordinates yourself.
- `verifier_positive_identity_terminal` is retained evidence owned by
  autoTQFT; it is not novelty and not a census.
- A typed nonresult is not a mathematical fact about the parameter.
