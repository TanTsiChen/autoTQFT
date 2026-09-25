---
name: refutation-dossier
description: Investigate a suspected external-database error by binding the actual source assertion, checking our interpretation, and independently replaying an exact contradiction. Use for external-data mismatch investigations or proposed refutations, not ordinary category verification.
---

# Investigating external-data errors

Follow the current [external benchmark design](../../../docs/design/external-database-scientific-benchmark-completeness.md),
especially its source/error boundary. Record provisional mismatches and useful
negative results as unresolved; drafting an investigation does not require
finishing every check. A released external-error claim needs the evidence below
and authorized human review. Do not infer authority from a report label.

## Bind and test one scientific claim

1. Identify the retained source snapshot, source-local record, precise field or
   relation, and what the source actually asserts. State the exact identity or
   theorem that would contradict it, including convention and applicability.
   Absence, parsing failure, failed numerical-to-exact recognition, timeout and
   a bounded search miss are not contradictions. A source Boolean `false` is
   not a nonexistence proof; see [ADR 0045](../../../docs/decisions/0045-source-negative-assertions-and-exact-negative-certificates.md).
2. Investigate our side first: independently parse the selected source, compare
   the data actually consumed, check basis/dual/F/R conventions and gauge, and
   examine exact recognition where applicable. Run the affected checker's
   positive and deliberately invalid controls. The historical FR_7_1_2_11
   false negative illustrates why recognition failure cannot refute a source.
3. Check every interpretation relevant to the stated claim. A discrepancy under
   one unqualified mapping remains unresolved. A convention-robust claim needs
   a justified complete set of admissible mappings; an unambiguous source
   identity need not trigger unrelated corpus-wide enumeration. Preserve exact
   premises when using a theorem to reduce the calculation.
4. Independently recompute the exact contradiction, using a distinct relevant
   parser/translation and checking path. Repeating one implementation in a new
   process is not independent replay. Numerical residuals can diagnose but do
   not alone establish an exact theorem. A data-internal contradiction still
   needs the precise source relation, controls and independent replay.
5. Record the result and unresolved alternatives. A typo or generator diagnosis
   is useful but not a logical prerequisite. Limit a proved contradiction to
   the named snapshot, record and assertion; do not generalize to the whole DB.

## Use existing tools and evidence

For source selection, [source_universe.py](../../../prototype/source_universe.py)
owns the recorded source universe. Its `--check-sources` mode checks all configured
snapshots; do not make that full scan a prerequisite for every local finding.
For supported AnyonWiki records, use
[`AnyonWikiNativeClaimSession.build()` / `build_many()`](../../../prototype/external_record_native_claim_profile_anyonwiki.py)
and [`AnyonWikiNativeClaimReplaySession.replay()`](../../../prototype/external_record_native_claim_profile_anyonwiki_independent.py)
to interpret and independently check the source-native assertions. Reuse a
session for a selected batch. These APIs check source interpretation, not
category existence, source correctness or the mathematical contradiction.
Apply the affected ordinary exact category verifier or a justified exact
obstruction, plus its independently implemented replay, to that latter claim.

Keep the selected source, exact inputs, executable proof/replay, controls and
limitations together in an existing report or work unit. Do not create a new
dossier service, hash lock, schema or release workflow merely to record it.
The former generic dossier validator and schema are retired; there is no current
released external-error admission consumer. Historical dossiers remain readable
with their producing Git revision, not silently upgraded or relabeled by today's
code. Preserve completed original evidence. Scientific review may establish a
scoped finding, but release admission remains a separate unresolved capability;
human confirmation cannot supply a missing proof or implementation.
