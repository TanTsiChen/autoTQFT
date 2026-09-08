# P1-R117 superseded A1 S0 contraction

Date: 2026-09-04

## Outcome

P1-R117 removes the unconsumed proposal-only A1 S0 implementation, its
independent replay and focused test, and its private schema and pilot
manifest. The exact code candidate is
`3dac6d8dcba920505ab58e6c4145c990cc7d29ae`.

The cut removes five files containing 2,601 physical lines. Three were
executable sources containing 1,903 lines. Seventeen lines move the exact A1
fusion rule into the retained complete S1 owner, so the repository contracts
by three executables and a net 1,886 executable lines. The current lifecycle
inventory is 66 `live-core` plus 622 `claim-scoped` executables: 688 sources
and 284,007 physical source lines. This remains far above the P1-R ceilings of
300 sources and 120,000 lines.

## Selected boundary

The removed files and their pre-cut SHA-256 digests are:

- `prototype/symmetry_a1_s0.py`,
  `697d8d0e6ccdd5e50c770d9ade25d3e40d9206104c2e95b76a86ea1dc9e6adb4`;
- `prototype/symmetry_a1_s0_test.py`,
  `c23b107b3a4246bbeafa71ef09a8e0232574540a59eb08693cb0dae29a4f8769`;
- `prototype/jl/symmetry_a1_s0_replay.jl`,
  `b0408774a27781e842c15fa53a3348705d837daf1c7f655e7d9d0844fcf7292e`;
- `prototype/schemas/symmetry_a1_s0_artifact_proposal_v1.schema.json`,
  `f0aa2f09c462ece9e157a77e20df6c7a941f100517239185a3cbe8fb5024bc44`;
  and
- `prototype/campaigns/symmetry_a1_s0_pilot_v1.json`,
  `4ae4cd7bc875e598c88fbdb3415ea0f1f3bf0d210a434f231daf69ab991cdfed`.

Repository-wide import, path, campaign, task, artifact, and process review
found no current runtime consumer. Three SAT/LRAT controls borrowed only the
private `_fusion_rows` helper. The same pure exact rule is now public as
`symmetry_a1_s1.fusion_rows`; every S1 primary output is checked against it,
and those three controls call the retained owner. No wrapper, compatibility
module, schema, framework, or second A1 implementation was added.

S0 produced exact proposal-only `N`, unnormalised `S`, dimensions, twists,
and anomaly data for levels one through four, but deliberately stopped before
`F/R`. S1 covers the same finite levels with complete exact `N/F/R`. Its
independent replay reconstructs the q-6j and ribbon formulas, checks fusion
dimensions and monodromy, reconstructs the canonical twist from `R`, proves
pentagon and both hexagons with the general verifier, and recovers the expected
modular class. This is the retained complete-category proposition.

## Non-weakening evidence

At exact pre-cut commit
`727f5e055ba24a1d02520a6d9359b675858d4684`, the complete S0 focused control
passed in 8.54 seconds with 641,302,528 bytes peak RSS and zero swaps. Its
943-byte transcript has SHA-256
`44100d322f3319a36098e9e6426cba19c57af1b0fa2bc0c9fcf851b797ac0fa5`.

A separate pre-cut differential regenerated S0 and complete S1 at levels one
through four and proved exact equality of every nonzero fusion row. The
canonical row digests were:

- level 1: `903c23cdfccaad34028fd944bb6b6b0ea9a596ad36117bfa18ca5a7fd8573243`;
- level 2: `edac864959419cff4d4e3a13997f08cd7215437017b7ed251376915115def415`;
- level 3: `3cbe500123400b8ccd356f01f24d6d66b84473f84ae86bc6445e35b349b0f0d0`;
  and
- level 4: `bf5b6014be1d3c98e9a4ba1b528355caec31699ca4d6146581ea5613bb3094af`.

That differential took 15.06 seconds with 734,953,472 bytes peak RSS and zero
swaps. Its 1,175-byte transcript has SHA-256
`efafc6db53e0010ccb9dbe3bc7679719923dd6b3c3ab64700c30e0fd74c7343e`.

After the cut, all three migrated SAT/LRAT controls passed. The complete A1
S1 release control then passed from the frozen exact candidate in 171.87
seconds with 1,155,678,208 bytes peak RSS and zero swaps. It covered levels
one through four, the level-five capability control, complete exact `N/F/R`,
independent formula reconstruction, pentagon, both hexagons, modular
classification, mutation rejection, exact family cover, released-L0 matches,
ordinary SP2 identities, exact persistence, and fresh dual-origin replay. Its
1,110-byte transcript has SHA-256
`ddabd84405315f9db321ee488e48dc935fd47213c6424874d9b146ec4c5d3018`.

Finally, the complete clean-safe-copy development gate passed from the same
candidate in 219.95 seconds with 2,803,171,328 bytes peak RSS and zero swaps.
Its 233,362-byte transcript has SHA-256
`0c943a7ee7dcc680fd7ff3e4cf862e3ea2948393ee8401abfcec6059d0778f74`.
It covered all 37 ordinary G0/G1 entries, lifecycle and scientific-reference
boundaries, the seven-family complete finite-symmetry vertical, exact
identity/evidence controls, and the fixed Julia/Singular kernels.

## Scientific boundary and next work

The old S0 artifact format and producer API are intentionally not retained or
claimed byte-identical. Their exact historical outputs, report evidence, and
implementation remain recoverable from Git. No immutable database or released
artifact was rewritten or subjected to attempt-resume rules.

The cut changes no retained complete `N/F/R`, verifier predicate, SP2
identity, complete category, or authority. It creates no family exhaustion,
novelty, LLM allocation, admission, release, writer, product, campaign, or
resume claim.

P1-A now returns to the primary scientific question: select a broader
structured symmetry proposal coordinate for which a matched deterministic
information floor does not already exhaust identity yield. P1-R continues
between bounded science nodes, but the next cut again requires a whole
consumer or artifact cluster and proposition-sized evidence; the size gap is
not permission for bulk or chronological deletion.
