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
