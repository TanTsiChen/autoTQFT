# P1-R124 historical positive-strata launcher contraction

Date: 2026-09-05

## Outcome

P1-R124 retires the closed historical positive-strata launch cluster at exact
code candidate `7612664857f20c8398607ce7bed57b10c60fda20`. The cut removes
five claim-scoped executable sources and 2,227 lines: the Python campaign
launcher and validator, their two focused controls, and the sole Julia driver
they invoked. Small retained-reference edits make the commit 2,295 lines
smaller overall.

The lifecycle inventory is now 66 `live-core` plus 581 `claim-scoped`
executables: 647 sources and 268,826 physical source lines. The checkout
remains above the P1-R ceilings of 300 executables and 120,000 lines.

No replacement launcher, compatibility wrapper, campaign framework, or
language migration is added.

## Retired boundary

The retired pre-cut files and SHA-256 digests are:

- `prototype/positive_strata.py`,
  `225240951df14797f72d965ee02b996d06ad434714d79beae19ff3a5c0954c51`;
- `prototype/positive_strata_test.py`,
  `82891ee13ec4ecf4c10523d946d61929ac546cce8e0d983a9259df096517f7a3`;
- `prototype/s2_campaign.py`,
  `e167b882e8603faf1fc3914d817bc0fe5a1afb35a6db4598540da79261cdd041`;
- `prototype/s2_campaign_test.py`,
  `78d15b9b39888366b3f0b9b7eceaebcb9a0823e1a5cb69e17d05eb23e6e49886`;
  and
- `prototype/jl/s2_certify.jl`,
  `f982d2f75cc5185cf2efeafbf6cd510bf8af31abdd976f83fb31730224ca0bbb`.

Static imports, literal paths, command examples, gate entries, running
processes, retained results, writers, and current product consumers were
reviewed. The Julia driver was called only by the removed Python launcher;
the Python validator and launcher were otherwise consumed only by their own
controls and one cross-cutting resource-policy test.

## Preserved science and evidence

The historical 23-target AnyonWiki-local subcampaign remains fixed by its
manifest and result fixture. Their unchanged SHA-256 digests are respectively
`9e7c283e39a9ca1fcc1fd125f277adcad0b24adc7e811c4409f6299d8fe221ba`
and
`49b420d0ab81a93bd080772e7d879073701fd37b48b9feb97d4d6b405ec3c139`.
The fixture retains 21 witness-bearing target rows and the manifest retains
five explicit nonterminal targets. Dated reports, append-only ledger events,
and producing revision `ddaf40d5e393a5d6c0d6cae6dd3bbc8371c3c6ca` are not
rewritten. The shared exact pentagon-stratification and hexagon kernels remain
in `Solve.jl`, whose bytes are unchanged at SHA-256
`f4e5e293ef184e9f35a82119d811e05fce9fd242c382c84f53bfdcd288f7a6b9`.
The theory-boundary registry still records the historical proposer parameters
and the rule that a surviving chart is an explicit residual; only retired
environment and CLI surfaces were removed.

The current LLM/symmetry proposal, complete N/F/R construction, qualified
verifier, independent C6, SP2 identity, retained-result path, direct complete
R4 control, and external-source comparison owners are unchanged.

## Controls

At pre-cut checkpoint `e58c9a21d7b2f955845ec8cbc978320ff5ee6f84`, the two
retired focused controls and the cross-cutting resource-semantics control
passed. Transcript SHA-256 is
`41704331e8499eb8a641a7feb42a83e7a70092948ebeb3d862a319822e27322c`.

At candidate `76126648`, retained theory-boundary, resource, closed-artifact,
seven-family finite-symmetry, and direct complete R4 controls passed. The
R4 result remained exact `N/F/R=30/335/23`, ordinary verifier `PROVED`,
independent C6 `PROVED`, and SP2 identity positive. Transcript SHA-256 is
`2c9b1d68488d1ec92d2b861a9fd2066ce008f8e625a2a3bb3647a3a7e4d36c3f`.

The complete frozen-safe-copy development gate then passed in 225.80 seconds,
with 2,900,492,288 bytes maximum RSS and zero swaps. Transcript SHA-256 is
`253a275f2ba93a3b1f11b926fbdda81681b6781c287fa60155e266799544b571`.
An excluded first safe-copy invocation used a depot path evaluated relative to
the nested worktree and therefore failed runtime attestation before producing
a candidate verdict. It is an environment diagnostic, not a scientific
failure or gate pass.

## Nonclaims

This cut changes no category datum, equation, exact normalization, verifier
predicate, identity, historical result, external-source disposition,
database, resume rule, release, writer, product, or scientific authority. It
does not close global positive-dimensional enumeration or the complete
three-source external validation program. Reopening that historical campaign
requires an explicitly reviewed current launcher rather than restoring the
retired framework.
