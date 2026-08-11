# Expanded-envelope A1 oracle freeze — 2026-08-02

## Status and scope

The pre-CR-1 complete-envelope A1 level-1 differential completed with exit
status 0.  This freezes the old expanded-envelope implementation as a
differential oracle before its RuntimeContract or component bindings are
reminted.  It is evidence for this fixture, dependency graph, and control
surface only.  It is not a claim of category-census completeness, database
completeness, released admission, writer authority, or product authority.

The terminal result reported that the native A1 F/R support, fresh direct
assurance, exact mixed v1/v2 dependency closure, fully bound single-transaction
E3 reuse, absence of transitive E3 duplication, successor N/F/R claim chain,
typed exact dependency admission, baseline all-record state, conflict-
preserving common assembly, complete-envelope DAG roundtrip, no-global and
no-authority controls, and complete-closure path-leak audit all passed.  The
test did not take its toolchain-unavailable non-verdict branch.

After the long run exited, the unchanged old binding was reread independently:

- `atlas_runtime_contract_v1_test.py` passed its exact registries, nine scoped
  components, v1/v2 support, v3 claim/admission, common engines, physical DAG,
  state/assembly, disjoint-adapter, identity-roundtrip, and no-authority
  controls.
- `atlas_validator_component_effective_v13_test.py` passed its exact root-v13
  closure, unique role/scope, old/new resolution, collision/chain, and
  no-global/no-authority controls.

These follow-up checks validate the recorded binding; they do not replace or
rerun the A1 scientific differential.

## Frozen contract roots

The repository-relative filenames below are logical names, not machine
locations.  File SHA-256 values cover the complete serialized file bytes,
including any final newline.

| Root | Frozen identifier |
|---|---|
| A1 differential entrypoint | SHA-256 `626f615eed24ea60ad417f587f1764808e6ec91f1eedeb74e5564e20e8ae601d` |
| RuntimeContract implementation | SHA-256 `c1676a12aa3a6bf37f59ea512d6a05251fa9982741ef72ddd725e67317dc7ca8` |
| RuntimeContract candidate JSON | SHA-256 `f1e32a8adda2100b056502717f3aa6b6df7643d7b9f1a43eed8635314b07bee2` |
| RuntimeContract candidate schema | SHA-256 `fe04dcbc76d825e5136d5be4ff642ad8efb6737fd61dca598a09e0eb9e782df9` |
| RuntimeContract semantic digest | `1ff1621f12b98d8e0e37fe3bc9055115d670358b8d1acb74e763918325342b70` |
| RuntimeContract identity | `RC2-sha256-ed10267b9b5def10d16658147a161d224bb90d0beb87c20e047439bdc44af5ce` |
| Effective component implementation | SHA-256 `2005162d9ab749edf8620f14c40443285163f4abfd21477f49dd0ebd41530de2` |
| Effective component candidate JSON | SHA-256 `bce83783bcdfb65be153fa7fb421aed6ffcb80a6fb4cfaa87cadb35f41f32faf` |
| Effective component candidate schema | SHA-256 `0fa80808e081be414de1ae9541468833345297ee4fee5062a9c0cf9c947b1806` |
| Effective component semantic digest | `bd10f3220378eeb229cddb9e84aac8e3d9bfe4dcb5764dfe37696d7c96459454` |

The validated RuntimeContract candidate binds its selected registries,
schemas, validators, engines, codec, and component identities by
repository-relative name and content digest.  For additional auditability,
the direct local Python imports of the differential are anchored below; the
RuntimeContract/component documents remain the transitive implementation
selection authority.

| Repository-relative source | SHA-256 |
|---|---|
| `prototype/atlas_claim_bundle.py` | `881a4f97d23354555012299f23a8403dff3b41f9c2e25cc5776904818c34dabb` |
| `prototype/atlas_fr_context_subject.py` | `6de85cf2d21a1ef27541bbf457923937225375385f7f9ec980ec0d961128900c` |
| `prototype/atlas_fr_context_subject_test.py` | `fab8ea6881cf11d29855770be283b268ec8b51222bb660e46a24d1ac59e6f66a` |
| `prototype/atlas_record_engine.py` | `dd16fc6153c09646201e503d384b85d38d91fbf41a9c2f25b9bd4b78bfbeb484` |
| `prototype/atlas_successor_admission_v1.py` | `6839a77a4f81708421e2c1af1eed6d00abbc0b082675c3a0d45082cf26cbe6bc` |
| `prototype/atlas_successor_admission_v2.py` | `d51417fce9dbe52c034df45518851d6fd6d0a08e6f66dab49d7bdc29dd121c7f` |
| `prototype/atlas_successor_admission_v3.py` | `6a4be759ed3e6edc05153f3c957e95c4190e4a3382922ff45c99291ac4b16b33` |
| `prototype/atlas_successor_assembly_v1.py` | `429af95de0c5442ac89277494ab0994efda18b1380c1657ab4c8056b0e94064e` |
| `prototype/atlas_successor_claim_v1.py` | `f08aee9b27e6caf4da2f3348e42cbc06e87cc1b837585993273361b40f78a5b5` |
| `prototype/atlas_successor_state_v1.py` | `611211244894da52c9a9b63c69d8423344256e30b46a86f8c22222e5f3cf270a` |
| `prototype/atlas_support_record_v1.py` | `a16ce1c16d9c329707b1f1eb023114334180bd2575d7f9ca7edb3fc4ee3825cf` |
| `prototype/atlas_support_record_v2.py` | `6c3d8d284257197d99b4fe6f2f3f293012f77e0a474b8dfa79c6922b2d1cae65` |
| `prototype/atlas_validation_session.py` | `1a22c38da7befc2e2188b6b772c3a13895d480a4fae1ba9f7a3d03da9093e03d` |
| `prototype/canonical_identity.py` | `643d20545c96903b1fcf196bf9382e89654f17b71c3a5c55b6f50f81a7fb4100` |

This is a source-and-contract oracle binding, not a claim that a mutable
checkout is a closed portable artifact store.  CR-1 must close that remaining
gap by carrying the exact assigned bytes in its manifest.

## Post-freeze successor boundary — 2026-08-10

The historical source generation above remains immutable evidence for the
executed 2026-08-02 oracle.  Later candidate development intentionally changed
nine of its repository paths: the A1 vertical test, RuntimeContract-v1 source
and candidate, effective-v13 source and candidate, admission v1/v2/v3, and the
validation session.  Those changes harden deterministic rejection order,
collision-safe reuse, and process ownership and remint the corresponding
candidate bindings.  They do not rewrite this report or redefine the old
capture as if it had run under the new bytes.

Consequently, `complete_envelope_a1_oracle_capture.py` still rejects the
current checkout when asked to produce the historical capture.  Its focused
test accepts only either the complete historical hash set or the exact
reviewed nine-file successor hash set; an additional or unequal drift fails.
The latter case leaves the historical driver inactive while retaining the
generic exactly-once, no-overwrite, and exact-bridge controls.  This follows
the same evidence rule as the independently bound Julia replay driver: a
historical executable remains evidence at its bound source generation and is
not silently reminted whenever its successor evolves.

Current scientific regression is a separate proposition.  It consumes the
exact retained same-implementation legacy replay evidence derived from the
historical capture and archive in the scoped old-projection/current-path
differential.  That legacy receipt itself retains
`independent_implementation = false` and `independent_evidence = false`; a
separate recorded Julia receipt independently replays the underlying archive
and stream at its narrower closure/round-trip scope.  No independence flag is
transferred between the two records.  The current regression separately runs
the native A1 N/F/R admission/session vertical.  Passing either current check
does not claim that the old program was rerun, and source-byte compatibility
alone cannot replace either mathematical check.

The successor differential executed on 2026-08-10.  Before using the retained
legacy evidence, it reloaded the canonical historical differential, required
its recorded SHA-256
`cf9ce4ef709cde7736b518973aa4cf050dba8303e3ab3daffe00d038b3debd60`
and result ID
`complete-envelope-a1-differential-sha256-048826618488a2fbd708238f102d44bd576d4cf9fe5804e1baf0588f118d5961`,
and validated that document against the unchanged capture summary.  It then
ran the current A1 proposer, verifier, Runtime closure, fresh-process replay,
and archive before performing the exact crosswalk.  The new result is

`complete-envelope-a1-differential-sha256-2b856658ffe98933d5b2a647e296269b3c03209a3f61719aed25e89d337725cf`

with exact result-file SHA-256
`f094f059abeaf6b30bc91d16f83f9dde46f517b1650c3c62193d8f88274fd10c`.
It records `EXACT_COMMON_PROPOSITION_AGREEMENT` only for
`a1-level-1-exact-nfr-and-local-coherence-only`, binds current closure manifest
`closed-artifact-closure-manifest-sha256-04a4616cbae02e8dec1a8fd60c0ad173065797c6177713047226f3345137c52e`
and verification receipt
`verification-receipt-sha256-b9299b0512d0f9388ce997bc2e140c10004186fffe0f5970ff02e183abbbadec`,
and retains all 93 current closure artifacts.  Total equivalence, census
completeness, implementation independence, scientific/category/equivalence
authority, admission, writer, and product authority remain false.

The run took 409.66 seconds and reached 1,018,740,736-byte maximum resident
size with zero swap.  These are diagnostics, not limits.  It deliberately did
not reread the complete old stream or rerun the old oracle in this execution:
those historical facts were consumed through their exact prior evidence, not
reasserted as fresh work.

## Diagnostic resource trace

The captured `/usr/bin/time -l` result was:

| Measurement | Observed value |
|---|---:|
| wall time | 47,118.08 s (13.088356 h) |
| user CPU time | 46,983.84 s |
| system CPU time | 234.04 s |
| maximum resident set size | 1,811,152,896 bytes (1.686768 GiB) |
| peak memory footprint | 1,753,876,160 bytes (1.633424 GiB) |
| page faults | 34 |
| swaps | 0 |

These values diagnose this execution; none is a scientific budget, timeout,
rank bound, truncation, admission criterion, or future test threshold.  The
long post-algebra wall time remains consistent with repeated canonical
expansion in the old envelope representation.  That is an engineering
inference, not a new theorem or a reason to weaken any exact closure check.

## Consequence for CR-1

The old oracle is now frozen.  Candidate RuntimeContract/component remint may
proceed, but it must preserve the same scientific propositions, exact logical
content, dependency occurrences, collision behavior, and unchanged receipt
bytes where the versioned contract requires them.  Any post-remint mismatch
must be investigated; this report does not authorize normalizing it away.

The next comparison must use a fresh process and must keep algebra entrypoints
fatal during closure-only state/assembly projection.  Release, archive/writer
activation, and immutable-rule decisions remain separate later gates.
