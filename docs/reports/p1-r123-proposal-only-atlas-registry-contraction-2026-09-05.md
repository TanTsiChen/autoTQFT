# P1-R123 proposal-only Atlas registry contraction

Date: 2026-09-05

## Outcome

P1-R123 retires the closed proposal-only Atlas MC1--MC4 registry cluster at
exact code candidate `ceb0c73ff04cece70407fd6f2e441c10abe4b575`. The cut
removes eight claim-scoped Python executables containing 3,196 physical source
lines and eight directly owned proposal/schema files containing 2,269 lines.
The two current-facing design sections are contracted to the actual boundary;
the complete candidate is 5,526 physical lines smaller overall.

The lifecycle inventory is now 66 `live-core` plus 586 `claim-scoped`
executables: 652 sources and 270,267 physical source lines. The checkout
remains above the P1-R ceilings of 300 executables and 120,000 lines.

No replacement registry, compatibility adapter, schema successor, component
resolver, release layer, or product framework is added. The current
proposal/completion/verifier/identity/evidence vertical, identity-domain
successor, theory-boundary gate, and direct complete R4 path remain current.

## Removed closed consumer

The removed executable sources and their pre-cut SHA-256 digests are:

- `prototype/atlas_profile_registry.py`,
  `1583e6912d8c26a36b8a144d212c3c8b191b61b644987a3a9cb591e1a1115654`;
- `prototype/atlas_profile_registry_test.py`,
  `1506608b136f1e695744f37ae918a79a7deb099ec18f87f75636ec6d7d86ab7f`;
- `prototype/atlas_subject_artifact_registry.py`,
  `8af0be0d57dc7f26800223d262a8aae005076a31bf4fad4c495301d73ce6ff9a`;
- `prototype/atlas_subject_artifact_registry_test.py`,
  `5417cfba6acc78b82500632595c3c0221d3da0373762fbd6fc8cc6f3a46a0f98`;
- `prototype/atlas_claim_contract_registry.py`,
  `7e82bd2ad6d704a3ff1e67839aaec9f6ee718218adfe8586dff979f2674ebbab`;
- `prototype/atlas_claim_contract_registry_test.py`,
  `c1ae163baf245339d3165ede56ecb0158effaa406df8ee3fd2404615f6e26ea4`;
- `prototype/atlas_validator_component_registry.py`,
  `948e047726f5a6ddf1278d67bdc5d44afb252115654b9b99493b073db7dc9818`;
  and
- `prototype/atlas_validator_component_registry_test.py`,
  `49a56795246658afba761c6ff5accfefcb25fb42920fe9a1890a95f7ab26d2c3`.

The directly owned profile, subject/artifact, claim-contract, and component
proposal JSON/schema pairs have respective SHA-256 digests
`b29f999e127283daaa4de2cf832817b27834f1da4fa0bec0db24190c1c745a2a` /
`b8a7049ed623562f4dccec49c7af6d2b4840d91a303fa9523a25763c8b87de41`,
`e88fca3da662337b13d604a405366f4d13aa26037b7998df3c38beadc6959ad1` /
`de01075a1ac57e54c4eeaf16c0e635660386b3fe696b5b95d614563b53a5350c`,
`65b35879e1a91ce57ab8c0388bbe2b97192cb546c5f8743bd9527e65224aca99` /
`4cc145f09b43eea9ea190c4b710bcfa401477a68328f05ee00a4f41e9302c0fc`,
and
`949d9d7e9c64df3d7d168579ec4032d14bab47c88c14a5150db921b83c92520e` /
`ea4e52d54a42df49838475dac7428d93b44094bc20f43e3fb39eee2ba69a9541`.

Static import, literal-path, gate, process, retained-result, and writer review
found no consumer outside this cluster. The validator component registry
dynamically resolved only the other three removed registries and the retained
identity-domain successor. The successor remains independently controlled.

## Scientific and artifact boundary

The retired registries encoded proposed profile, parent, artifact-role,
same-child, ribbon-lineage, claim-contract, and component-resolution rules.
They explicitly issued no category verdict, claim admission, writer action, or
product authority, and were never a released validator. Those requirements
remain design constraints in accepted ADRs and dated reports; removing their
unused proposal implementation changes no category equation or acceptance
predicate.

Later frozen Atlas component/runtime snapshots remain unchanged historical
observations. Some bind paths and hashes from this retired implementation;
their exact producing Git revisions retain those bytes. They are not current
APIs, replay roots, immutable databases, released evidence, or permission to
restore the proposal framework. No existing database or external work byte is
rewritten.

## Controls

At exact pre-cut task boundary
`13eab59406930093e65b6791e6e897a0146442b0`, all four removed-registry
controls and the retained identity-domain-successor control passed. The same
run then passed the complete seven-family symmetry vertical and the direct
complete R4 control: exact `N/F/R=30/335/23`, byte replay without Julia,
ordinary verifier `PROVED`, independent C6 `PROVED`, and exact SP2 identity.
It took 107.20 seconds, reached 1,103,314,944 bytes peak RSS, and used zero
swaps. Its transcript SHA-256 is
`91edb613a7dfcde60116a696523ab77131fc97811dd5f4f43468fff250b54964`.

An excluded first invocation passed the five registry/identity controls and
then failed closed before a real finite-symmetry verifier result because the
safe-copy command omitted `JULIA_BIN` and `JULIA_VERIFY_PROJECT`. No code or
scientific candidate failed. The preserved diagnostic transcript SHA-256 is
`c5cad7ba4166acb63a14472cf344b42e0d548bfb9576fe095c3b21171a770ecf`.

At post-cut candidate `ceb0c73f`, the retained identity-domain,
theory-boundary, and closed-artifact controls passed, followed by the same
complete seven-family symmetry and direct complete R4 results. The run took
96.42 seconds, reached 1,098,285,056 bytes peak RSS, used zero swaps, and has
transcript SHA-256
`f04a43ae2f0583adef9b9b7c7324faf569758f1bb3d9ae9377c52effdbeb5126`.

The complete frozen-safe-copy development gate then passed in 216.65 seconds,
with 2,911,240,192 bytes peak RSS and zero swaps. It covered the ordinary
G0/G1 entries, complete seven-family symmetry vertical, exact verifier and
identity paths, matrix equivalence, R6_026, Ising, and the fixed
Julia/Singular kernels. Its transcript SHA-256 is
`9427385d153a53d17e65cdb6628d414056050f83d97f624ffc153c8e965cc41c`.

## Nonclaims and next work

No category datum, equation, exact normalization, verifier rule, identity,
database, released artifact, current evidence root, historical observation,
scientific authority, resume rule, writer, product scope, or release state
changes. This cut does not implement the future product contract or establish
that all historical Atlas concepts are unnecessary.

P1-A continues with the isolated direct-Z14-coordinate diagnostic. P1-R
continues only after this candidate passes the full development gate; the next
unit again requires a fresh whole-consumer or fixed-workload audit.
