# CR-1 independent fixed-profile and route replay — 2026-08-03

## Result

The standalone Julia CR-1 implementation now validates every profile in the
fixed 30-profile registry.  Fresh processes independently replayed the frozen
current-A1 and representative ordinary-scalar Runtime archives, including
exact embedded-reference binding, independently extracted dependency graphs,
and route-specific cross-document semantics.  Both runs published canonical,
content-bound receipts:

- current A1:
  `cr1-independent-archive-replay-sha256-2cb8d39be4945dd268fa275f3ebbffeed037297ce484f73a73286b7f4aa2c98c`;
- representative scalar:
  `cr1-independent-archive-replay-sha256-5063cfc2ba4dfd8af72b5e5151884ed69a7c6ee76f70195a8a44e5a94a928568`.

This closes the candidate independent-evidence obligation for the fixed CR-1
profile and scalar/A1 route boundary.  It does not recompute category algebra
and establishes no scientific verdict, category identity, equivalence,
admission, release, writer, or product authority.

## Exact implementation boundary

`prototype/jl/src/CompleteEnvelopeIndependentReplay.jl` now owns built-in,
fail-closed validation for:

- 22 exact-JSON profiles;
- five exact opaque-source profiles;
- the fixed RuntimeContract profile; and
- the two complete-envelope bridge profiles.

The exact-JSON path validates each complete field set and content address,
uses zero-based canonical compact-reference occurrence paths, extracts every
registered dependency, and checks every embedded compact reference against
the exact manifest assignment.  It then replays cross-document request,
bundle, origin, proposal, implementation, parent-receipt, component-closure,
receipt, state, assembly, scalar `N -> F -> R`, and A1
parameter/ruleset/primary/receipt relations.  Exact algebraic-number fields
require canonical rationals or primitive, positive-leading, irreducible
integer polynomials with valid root and multiplicity indices.  No degree,
height, rank, multiplicity, time, or memory bound truncates these checks.

The state/assembly replay is not an isolated shape check.  It requires the
assembly's state and root references to equal the validated state and
runtime-bound root, the runtime-bound root to select the validated legacy
route root, and the assembly to be the sole manifest root.  Each state role
must select the exact receipt chosen by that route root; each row's outcome
and parent IDs must equal the resolved receipt; typed dependency edges are
reconstructed exactly from those parents; and all assembly counts must equal
the validated state.  Swapped roles, substitute receipts, altered outcomes or
parents, altered edges, altered counts, and a substitute manifest root are
mechanically rejected.

The source-bound executable
`prototype/jl/cr1_independent_archive_replay.jl` accepts only a compiled target
name, an archive directory, and a new output path.  The target manifest,
roots, RuntimeContract, profile registry, artifact/dependency counts, route
root, and complete observed profile distribution are compiled into the
executable.  A caller cannot provide a profile handler, expected result,
scientific callback, or route override.  The reader and canonical-identity
source are loaded from private exact-byte copies after their compiled hashes
pass and are remeasured after replay.  Receipt source rows contain logical
repo-relative names and content measurements, never machine paths.

The two final receipts bind the same four-member implementation bundle,
SHA-256
`13fe128fdd7d505055ce9d872897b486a84c5f0bd697fda63f1f968ae25483d8`:

- driver, 53,112 bytes, SHA-256
  `0305bad5e757f2f6703795fe64f8ef296226a20dba8b1ffb1e3bd8ad195941f0`;
- independent reader, 202,178 bytes, SHA-256
  `6c07c1689cf4c0414766a1a468188aabdbd3df3cac03ed0c8ae265e88d19d16c`;
- canonical identity, 15,666 bytes, SHA-256
  `d259957cf6b11e0d356529f605ecb05e6732b703b3d3437d54d4f9aa00e72e7d`;
- receipt schema, 15,127 bytes, SHA-256
  `f09c9554495aaaaf4a590fbb487072b63614e8d9db820dc340411c50410ae082`.

Both receipts additionally bind the exact `Project.toml`, `Manifest.toml`,
Julia 1.12.6 executable and sysimage bytes, kernel, architecture, word size,
and observed Julia thread count.  Valid executions require both compiled
modules and package images to be disabled.  Before module loading and again
after replay, the executable measures the exact nine package source trees
actually loaded by the Nemo/FLINT route; their common source-bundle SHA-256 is
`f95c0edddc8ea99e96180d95955862e8bd2f4effccd992e958b42ef2b883026f`.
It also records and remeasures the six loaded FLINT/GMP/MPFR/OpenBLAS native
libraries.  No executable, sysimage, library, depot, user, host, or filesystem
path is persisted in either receipt.

## Frozen targets and accounting

| Target | Manifest | Manifest root | Artifacts | Dependency occurrences | Observed artifact schemas |
|---|---|---|---:|---:|---:|
| current A1 | `closed-artifact-closure-manifest-sha256-c7401a40acfee82a239fc048f015d1b164154c43f3fcea05522a0f36cee47a94` | `closed-artifact-receipt-assembly-sha256-03cc06e6f5fcd520d6ea1996247c4e3a1971032f94701e98f89acf199b969d87` | 93 | 120 | 22 |
| representative scalar | `closed-artifact-closure-manifest-sha256-c033915c41d4376eb517c40f060e256cae791a383b036197beac971f4cd1061b` | `closed-artifact-receipt-assembly-sha256-c1beea9de2f09cb0af0eeb41e8ee27432579f8d71c1419c24336fa8a4b6cf250` | 118 | 173 | 24 |

The fixed profile registry is
`closed-artifact-profile-registry-sha256-2c82ab2b55a7d0b10eddfe43ee8172cec0694d31fbde0fce116a9e607d75e262`,
and both closures resolve RuntimeContract
`atlas-runtime-contract-v2-sha256-6a5798d0e20f76019ecec14a0c97846897bce7b25c850b4e5ca91b221c906a55`.

The current-A1 receipt is 9,405 bytes with file SHA-256
`08e02576a93e1f912bc462ae478e5bcd9f63ec17b8e50318266ac3b9f04f5ca2`.
The scalar receipt is 9,615 bytes with file SHA-256
`81fd01d00ee3ddf4f7e633a4e653f9b064b6913070417b107d31e6eeebfc0edd`.
Both passed Draft 2020-12 schema validation, strict canonical-byte
round-trip, independent receipt-ID recomputation, and a machine-path check.

## Fixed-registry coverage proof

The current-A1 and scalar closures jointly contain 29 distinct artifact
schemas.  One is the profile-registry control artifact itself, which is not a
member of its own descriptor list.  The other 28 are registered profiles.
The only fixed registered profiles absent from those two Runtime closures are:

- `complete-envelope-identity-node@v1-candidate`;
- `complete-envelope-logical-root@v1-candidate`.

The historical old-A1 archive contains 58 identity-node artifacts and one
logical-root artifact.  Its standalone historical receipt
`complete-envelope-a1-independent-replay-sha256-76df79cf5608ff11c5b337b772d7acf9028d064d76192b81d7175602c8e89784`
independently resolved all 121 artifacts and 586 dependency occurrences and
exactly matched the complete 6,942,387,135-byte logical stream.  Therefore:

`28 current/scalar registered profiles + 2 historical bridge profiles = 30`

with no missing fixed descriptor.  The focused Julia regression reconstructs
both sides of this equality from the compiled fixed profile sets and rejects
any mismatch.  This is fixed-registry implementation and execution coverage;
it is not evidence that every future registry extension, matrix-family route,
or scientific category proposition has been covered.

## Mechanical tests

`prototype/jl/complete_envelope_independent_replay_test.jl` passes 183 checks.
They cover strict parsing/canonicalization, archive-address domain separation,
exact compact-reference extraction, all fixed Runtime/source profiles,
bridge reconstruction, manifest/reference/graph/file corruption, oracle
mutations, historical-driver immutability, fixed target accounting, receipt
source/environment binding, authority denial, the 30-profile union identity,
eight focused state/assembly projection controls, and adversarial package-tree,
native-library, and package-cache binding mutations.  The scientific route
implementation was also exercised on both real closures rather than only on
synthetic documents.

The repository's complete focused pre-push suite subsequently passed on the
same runtime sources.  It includes privacy and scientific-reference gates,
the full solver/verifier and RuntimeContract cascade, category and symmetry
lanes, all three external-source universes, exact positive/negative controls,
the 183-check Julia replay suite, and the agent-system boundary tests.  The
long old-A1 oracle traversal and open-ended scientific campaigns are separate
evidence-producing executions and are not silently repeated by this gate.

## Diagnostic resource observations

The final current-A1 replay took 26.07 seconds real time and reported maximum
resident set size 836,059,136 bytes.  The final scalar replay took 25.80 seconds
and reported 846,938,112 bytes.  Both used one Julia thread and reported zero
swaps.  These are observations of one machine and execution, not time or
memory limits, optimization targets, or scientific admission conditions.

## Remaining gates

The following remain open and are not implied by this report:

1. review and release the effective CR-1 profile/component and runtime-
   environment contracts through the immutable human rule gate;
2. consume the now-tested no-authority receipt-to-presentation-evidence
   adapter through canonical based-ring and claim-selected C7 support, then
   close normalized successor claim assurance, admission, state, and assembly
   without category algebra or semantic rewriting;
3. supply claim-selected exact equivalence and category-canon membership;
4. integrate the single common guarded writer only after the complete
   admitted current view and independently replayed release scope close; and
5. retain separate claim-required set/equivalence profiles for matrix-family,
   census, genesis, and product exactly-once propositions.

The historical old-A1 receipt remains bound to its original committed reader
bytes.  Its compiled hash was not changed to follow the successor reader.
