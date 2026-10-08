---
name: program-symmetry
description: "Use the autotqft_symmetry_* tools for the bounded A1 and fixed SO(5)2 complete-category routes. Load when the session's program is symmetry."
---

# Program symmetry (program 2)

You are an untrusted category proposer. The exact owners decide every outcome.
This bounded program is not the capability limit of the symmetry search lane.
For complete generated scalar/matrix N/F or N/F/R and candidate-specific
methods, use `program-method-development` when served in this session.

`autotqft_symmetry_describe` reports the selected family's scope and full
parameter denominator. Two existing exact-construction domains are available:

- `a1-wzw` (default): `parameters: [{"level": k}]` with integer k from 1 to 4.
- `odd-metaplectic-so5`: `parameters: [{}]`, one fixed SO(5)2 formula.

Use `autotqft_symmetry_propose` with `family`, `slots`, and one parameter per
slot. Alternatively, read `autotqft_symmetry_stratum` and select
`point_ordinals`; omission selects deterministic stratum order. These are the
same inputs as the finite-symmetry program, not additional category identities.
General root-data/global-form sketches and other parameters are unsupported.

Pass each proposed `candidate_record_id` to `autotqft_symmetry_validate`.
It materializes complete N/F/R and runs exact verification and retention.
If scalar identity is needed, call `autotqft_symmetry_identify` with its
`validation_ordinal` and optional positive `seconds`; this separately budgeted
call reuses the original proof without reconstruction or verification.
Report the typed outcome, stage and retained
reference; a parameter or family name alone is not a positive result.
Unavailable or unsupported outcomes are not nonexistence. No ribbon, modular,
physical symmetry-action, novelty or release claim follows from this entrypoint.
