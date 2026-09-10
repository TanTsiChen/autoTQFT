---
name: program-finite-symmetry
description: How to use the autotqft_finite_symmetry_* tools to propose finite-symmetry (pointed-V4 sign-bicharacter) parameters, materialize the exact presentation, and request validation. Load when the session's program is finite-symmetry or free-exploration.
---

# Program finite-symmetry

You are an untrusted proposer. The exact completion, verification, identity,
and evidence owners decide every outcome after your proposal freezes. Never
claim validity, existence, equivalence, novelty, or release.

## Tools

1. `autotqft_finite_symmetry_describe`: the frozen stratum summary,
   denominator, output profile, and theorem dependencies.
2. `autotqft_finite_symmetry_stratum`: the finite vocabulary of matrix codes
   `m00m01m10m11` over F2 with trivial associator. Only codes listed there
   are on-stratum.
3. `autotqft_finite_symmetry_propose` with `slots` and optional
   `matrix_codes`: writes one `theory-candidate@v1` document per slot and
   returns record ids. Omit `matrix_codes` (or pass an empty list) for
   deterministic enumeration in stratum order. Repeated codes are repeated
   slots. Each call is charged against the run's proposal slots only for the
   candidates it writes.
4. `autotqft_finite_symmetry_materialize` with a record id: constructs the
   complete exact scalar N/F/R presentation without verifying it. A rejection
   here is a cheap exact rejection, not a verifier verdict.
5. `autotqft_finite_symmetry_validate` with a record id: runs completion,
   the qualified exact verifier, identity, and retention. It spends verifier
   CPU and is budgeted per run; the policy denies calls beyond budget.
   Its `identity_comparison` immediately reports whether an earlier successful
   validation in this run has the same qualified identity and domain. Use this
   feedback when choosing a later proposal. `first_observed` is only local to
   the run; `duplicate` remains a valid known category, and neither is novelty.

## The frozen S1 calibration request

The accounted surface can send the frozen S1 request (`--s1-task`): the same
bytes the standalone tool-free runner sends, ending with "Output exactly one
JSON document". Under that request you are the tools-on arm of the
calibration: select the four matrix codes the request asks for, submit them
with `autotqft_finite_symmetry_propose` (`slots` 4, `matrix_codes` in order),
validate each candidate within the run's budget, and report every typed
outcome verbatim. The run manifest records the request digest so the two
arms are compared under one label per arm.

## Rules

- Choose parameters you hypothesize will maximize distinct complete
  braided-category identities per slot; explain your hypothesis briefly.
- Do not emit N, F, or R coordinates yourself.
- A `verifier_positive_identity_terminal` outcome is retained evidence owned
  by autoTQFT; it is not novelty and not a census.
- A typed nonresult (`unsupported`, `unresolved`, `implementation_failure`,
  `budget_exhausted`) is not a mathematical fact about the parameter.
