# External checks and research proofs

[Documentation](../README.md) / [Operation index](../INSTALL_AND_OPERATE.md#operation-index)

Validate an external source or check a specific proof with the corresponding environment.

**On this page**

- [External and formal lanes](#external-and-formal-lanes)
  - [Checking research proofs](#checking-research-proofs)

## External and formal lanes

External-source validation is a benchmark/evidence lane, not a prerequisite
for rapid search development. After configuring all pinned source inputs in a
separate local environment, run:

```sh
"$AUTOTQFT_PYTHON" scripts/check_environment.py external
```

The checker authenticates the configured source snapshots and the derived Kac
artifact. Individual reproductions remain owned by their tests and reports.

For a fresh finite rank-window inspection, set the following three variables
to the prepared `source_universe.json` files. Their mapping artifacts resolve
beside each file; the query reads them without changing the data:

```sh
"$AUTOTQFT_PYTHON" -B prototype/source_universe.py \
  "$ANYONWIKI_UNIVERSE_JSON" "$GHY_UNIVERSE_JSON" "$KAC_UNIVERSE_JSON" \
  --categorical-rank-max-inclusive 6
```

This emits every source-local record and its window status as a plain derived
JSON report. Six is an example, not a project limit. Unknown rank or missing
in-window N remains unresolved and blocks a whole-window multiplicity maximum.
The report grants no category validity, equivalence, source truth or external
census authority. It replaces the retired multiplicity-preflight CLI, not its
immutable historical files. The existing single-universe validation command
remains unchanged when the rank-window option is absent.

### Checking research proofs

Follow the [research-proof boundary](../design/agentic-theory-control-and-proposal-experiments.md#mechanically-checkable-research-claims).
This section supplies optional checks, not a prescribed research workflow.
Do not formalize every intermediate proposition or delay exploration until a
proof tool accepts it. Select consequential claims and an adequate method by
scientific value and total cost, including formalization and mathematical
bridges. Informal and partial findings remain usable with their uncertainty
explicit; they cannot silently become sound exclusions or verifier shortcuts.
Exact category validity
uses the ordinary NF/NFR verifier and does not require Lean. Existing algebraic
certificate replay remains at its mathematical owner; see
[replayable witnesses](../design/replayable-witnesses.md) for the original equations,
coefficient field, nonzero premises and coverage obligations. Do not substitute
an engine's exit status, a numerical fit or a finite sample for those checks.

For exact braid-image and computational-capability checks, see the
[selected rules and input conventions](../design/exact-braid-capability.md#calling-the-tools).
The optional `autotqft.search.braid_capability` CLI proposes witnesses;
`autotqft.verification.braid_capability` independently replays them. The
existing pinned Python requirements suffice. A `proved` local-density or
finite-image claim is not a category-universality verdict. The current generic
joint-control kernel also leaves reachability and register composition explicit.
`autotqft.verification.encoded_braid` derives those controls and checks a fixed
register criterion from N/F/R, rather than accepting compressed matrices. Its
positive status is `proved_conditional` when only the finite coordinate window
is supplied. `autotqft.verification.centre_braid` additionally checks original
compact centre data, using the configured Julia runtime for complete parent NF
and exact Python arithmetic for positive metrics, centre identities and
coordinate transport. Only this joined check can yield `proved` for its declared
encoding. Use an explicit finite-field prime/root and a fresh output file as
documented in the design. Missing data and unsupported criteria cannot yield a
universality verdict.

For ordinary complete `spec@v3` N/F/R, the paired commands are
`autotqft.search.category_braid` and `autotqft.verification.category_braid`.
Both use the configured Julia exact environment. Supply a request listing
`sectors` as `{"anyon": label, "total": label}` and an explicit positive
`max_conductor`. An optional complete `gram` dictionary supplies vertex metrics;
otherwise the identity is proposed and checked, never assumed. The proposer
prints a `certificate` field to pass to the verifier. See the
[complete-category interface](../design/exact-braid-capability.md#ordinary-complete-category-input)
for commands and the exact scope of the global sufficient rules. A missing
metric or unsupported field remains unresolved, even for a named known UMTC.

When Lean is the selected method, inspect propositions in a research project:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.backends.lean \
  "$RESEARCH_PROOF_PROJECT" Research Research.selectedTheorem \
  --lake "$RESEARCH_LAKE" --output "$AUTOTQFT_WORK/selected-proof-check"
```

The output directory must be fresh. Prepare the selected Lake executable and
project's toolchain/dependencies in the authorized environment. The runner adds
no installer or toolchain override; Lake follows the project's configuration,
which can fetch missing dependencies and update its normal build cache. Review
that configuration and use a writable authorized research project.
Do not select a frozen original proof directory. This direct tool is not an
execution sandbox or a new permission grant for confined DSH methods; host
exposure remains a separate consumer responsibility.

The command builds the selected module, runs the toolchain's bundled
`leanchecker --fresh`, then reads the actual target types and transitive axioms
with a repository-owned inspector. Selected statements and their full expression
representations, declaration safety, actual axiom types/origins, step logs and
runtime observation are retained in the output directory. Each step separates
stdout from stderr; warnings remain readable without corrupting the inspector's
JSON. `check.json` describes only those formal statements:

- `checked`: kernel replay succeeded, all selected propositions are in its
  safe/nonpartial domain, and they use only the standard logical axioms (or
  none). The inspector compares actual axiom declarations and loaded origins
  with the installed standard library; familiar names alone are insufficient.
  Explicit hypotheses in the statement
  remain hypotheses; no unconditional category or novelty claim follows.
- `not_accepted`: at least one target is outside the safe/nonpartial proposition
  domain, uses an actual Lean admission, or has extra axioms requiring review.
  Those axioms retain their actual types even when their names resemble
  standard logical axioms. Native-evaluation axioms retain their
  compiler/execution trust obligation; names resembling `native_decide` are
  not automatic approval. Inspect per-target outcomes and original evidence.
- `unresolved`: the selected check could not finish, including unavailable
  tools, missing declarations, malformed inspection, build or kernel-replay failure. This never
  means that the mathematical proposition is false.

Exit codes are respectively 0, 1 and 2. Keep original proof source, necessary
dependencies and these selected check records beside the existing finding;
do not copy the campaign or create a second claim database. No report boolean
confers proof authority. Scientific review must still check the correspondence
between the formal definitions/premises and the intended mathematical claim.
The runner assumes an authorized environment and honest installed tooling;
it does not defend a host against hostile Lake build code or crafted object
files. It does not execute imported project initializers during inspection.

For the narrower optional based-ring Lean prototype:

```sh
"$AUTOTQFT_PYTHON" scripts/check_environment.py formal
```

This builds the generic Lean kernels; it does not check generated candidate
theorems. The [formal-lane guide](../../prototype/lean/README.md#check) supplies the
separate fixture and selected-theorem commands. Formal success applies only
to the encoded theorem surface, not complete category verification or M3
acceptance. Missing Lean leaves this optional capability unavailable.
