# Remote-main scientific integration review

This is a development-checkpoint integration, not a scientific release or
whole-repository refactor completion. The publication route is a separate
branch and PR into main, with no direct main push or automatic merge.

## Preserved inputs

- Remote main: `40c3f749`, including all 18 remote-only commits since
  `7005b21b`, DSH PR 30, pruned canonical layouts and orbit/lattice changes.
- Local scientific/refactor checkpoint: `46f2f586`, including the previously
  accumulated local commits, qualified complete cold Z14 result, bounded R4
  reductions, targeted external FP validation and whole-consumer cuts.
- Merge: `3cefa6ca`; remote main is its first parent and the local checkpoint
  is its second parent. Both histories remain reachable without rewriting.
- Ledger reconciliation: `befaf958` keeps all 1,094 remote events byte-for-byte
  as a prefix and appends all 190 local divergent events through the existing
  writer. Each event body is identical except for its contiguous sequence
  number. No task IDs or divergent task subjects collide; 111 tasks include
  30 open tasks. Original local ledger bytes remain in the local parent.

The protected realization branch/worktree is not integrated or modified.
Canonical databases, external captures and retained results are not reminted.
No credential file, provider configuration, raw model response or machine-local
authentication is included. R4 and Z5 computations are not restarted.

## Semantic conflict resolution

There are 21 overlapping changed paths and 15 textual conflict files.
Both sets of constructor routes are retained: DSH stacking and the local
Z3 x Z3/metaplectic additions. DSH uses the shared closed-object verification
owner and the complete retained-result boundary. Historical v2 reads retain
their original contract; new v3 results retain complete proposal artifacts.

The frozen DSH/standalone S1 request owner and pinned byte-equality control
remain unchanged. Local development retains quota-only fallback and rejection
of observed tool use; release API transport stays a separate, unqualified
release boundary. Both independently numbered ADR 0054 files are preserved
and disambiguated by title/path in the decision index.

The native lattice merge retains both the pinned producer's saturation by
construction and complete validation of supplied bases, including the exact
unit-pivot criterion and Smith fallback. Pruned layouts and deduplicated
orbit evaluation remain, together with local F-only/noncommutative support.

Actual native execution found a conflict that Git had merged silently:
the deduplicated signature builder emitted a support tuple while the shared
serializer expected the local compact support key. Commit `878c0680` joins
those representations and handles rank-one empty coordinate maps. The remote
qualification tests now import `SpecIO`, without restoring the retired owner;
their retained-reference cache uses the same support-key type. No coordinate,
automorphism, equation or zero-support case is sampled away by these changes.

## Qualification and limits

Persistent work key: `publish-main-NhgSVr`. Native qualification uses frozen
`878c0680`; DSH bundle checks use frozen `befaf958` and unchanged DSH sources.
Failed launches/logs remain separate from successful evidence.

Passed checks include:

- lifecycle, gate-entry, gate-policy and current boundary-registry checks;
- S1 byte equality, local transport controls with fake providers, all 12 DSH
  worker tests, yield/allocation tests and complete rank-16 stacking
  construction controls;
- 21 native canonical-layout comparisons with the exhaustive reference and
  automorphism group order, including rank-16 Z2^4;
- three exact orbit-signature/reference comparisons and fixed identity IDs;
- 40 lattice trials, unit-pivot/Smith agreement, saturated pivot-two and
  nonsaturated-basis rejection;
- scalar identity controls and eight complete F-only categories, including
  rank one, relabeling, nontrivial cocycle, zero support and noncommutative
  Vec(S3), with invalid/incomplete-input and lattice mutations;
- a v2 complete pointed result freshly produced by remote `40c3f749`, then
  reopened under integrated `878c0680` with the identical result ID and all
  nine retained files unchanged; the new v3 contract is not imposed on it;
- all 20 DSH TypeScript/keyless composition tests, including real-profile boot,
  deliberate profile drift, worker disposal, firewall and budget behavior;
- privacy self-test and the incremental current-lineage scan; and
- file-target review of all 87 current Markdown documents, with no missing
  linked file. Historical ADR/report content remains historical.

All six native/full-object qualification stages finish successfully in
`qualification-03.log`; the old-result check finishes in `legacy-check.log`.

The ordinary gate now retains 42 G0/G1 entries and 10 claim-scoped selectors:
DSH additions are preserved, without restoring locally retired unrelated
predecessors. Its final exact-tip run is enforced by the unmodified pre-push
hook. The public vertical regression also exercises a complete pointed
category and its rank-four product with the unit through verification,
identity, v3 retention and no-new-process reopen. Final gate outcome belongs
to the actual publication log/PR, not to a predeclared success in this report.

The first native launch used an incorrect environment-source working directory
and did not load Nemo; this was an operational failure, not a mathematical
result. DSH initially lacked `pnpm` on PATH; a task-local Corepack shim fixed
that without changing global settings. No real model or provider call was
made. The full rank-16 retained stacking experiment was not rerun here;
its remote evidence is preserved, not claimed as newly reproduced.

## Remaining work

The combined source inventory is 669 files / 266,790 lines, including the
remote host and its qualification sources. The 300-file / 120,000-line
maintainability ceilings are still unmet. Continue complete matrix
proposal/identity/result assembly and whole-consumer contraction alongside
the next exact R4 unit-lattice map. Generic R4 remains unresolved. The next
model comparison must select a non-exhausted question and a matched strong
deterministic floor; neither this merge nor the completed cold Z14 branch
establishes model advantage or novelty. DSH gauging/orbifold completion is
explicit secondary work, not a replacement for these scientific priorities.
