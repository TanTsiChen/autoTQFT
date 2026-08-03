# Based-ring proposal-v2 LRAT evidence audit — 2026-07-31

## Outcome

The accepted [ADR 0035](../decisions/0035-lrat-evidence-for-scalable-based-ring-canonicalization.md)
has an executable proposal-v2 vertical slice. For every simply connected
positive-chiral A1 member at levels 1--14, the run:

1. constructed the unchanged exact canonical candidate and checked its
   relabeling directly;
2. enumerated and directly checked the complete claimed minimizer list;
3. reconstructed both complete shared-circuit CNFs;
4. generated logical ASCII LRAT through the public DIMACS-file CLI;
5. replayed both ordered RUP chains in Python;
6. independently reconstructed the payload, minimizers, both CNFs, and both
   LRAT chains in Julia; and
7. replayed the same CNF/proof pairs with source-pinned Lrat-Trim.

All members passed.  The same contract was then exercised at the selected A1
level-30 endpoint, durably persisted, and independently replayed from only the
persisted artifacts in fresh Python and Julia processes and with Lrat-Trim.
That endpoint also passed.  This is development qualification evidence, not a
clean snapshot release artifact and not product authority. The exhaustive
product canonicalizer remains unchanged.

<!-- scientific-ref: CruzFilipe_Heule_Hunt_Kaufmann_SchneiderKamp_LRAT@arxiv_1612_02353v1 -->
<!-- scientific-ref: Pollitt_Fleury_Biere_CaDiCaL_LRAT@doi_10.4230_LIPIcs_SAT_2023_21 -->

## Exact evidence sizes

`lex` is the proposition that a strictly smaller admissible relabeling exists.
`complete` is the proposition that an unlisted candidate-realizing minimizer
exists. Each listed LRAT byte/record count is the uncompressed logical ASCII
stream, not a storage wrapper.

| A1 level | rank | `Aut(N)` | lex CNF clauses | lex LRAT bytes | lex LRAT records | complete CNF clauses | complete LRAT bytes | complete LRAT records |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2 | 1 | 19 | 123 | 8 | 15 | 93 | 6 |
| 2 | 3 | 1 | 137 | 1,025 | 47 | 106 | 355 | 19 |
| 3 | 4 | 1 | 553 | 3,506 | 135 | 451 | 1,461 | 68 |
| 4 | 5 | 2 | 1,561 | 16,215 | 268 | 1,325 | 2,273 | 82 |
| 5 | 6 | 1 | 3,555 | 28,029 | 248 | 3,099 | 3,457 | 119 |
| 6 | 7 | 2 | 7,029 | 48,460 | 689 | 6,251 | 6,210 | 191 |
| 7 | 8 | 1 | 12,577 | 290,035 | 1,951 | 11,351 | 7,774 | 226 |
| 8 | 9 | 2 | 20,893 | 448,676 | 622 | 19,077 | 10,634 | 294 |
| 9 | 10 | 1 | 32,771 | 2,576,274 | 3,067 | 30,199 | 13,600 | 363 |
| 10 | 11 | 2 | 49,105 | 3,390,268 | 6,823 | 45,595 | 17,121 | 448 |
| 11 | 12 | 1 | 70,889 | 11,303,856 | 14,069 | 66,235 | 20,255 | 532 |
| 12 | 13 | 2 | 99,217 | 19,045,998 | 6,042 | 93,197 | 25,213 | 634 |
| 13 | 14 | 1 | 135,283 | 115,531,325 | 274,304 | 127,651 | 32,453 | 731 |
| 14 | 15 | 2 | 180,381 | 147,099,436 | 302,667 | 170,875 | 37,666 | 852 |

Proof length is not monotone in rank or CNF size. It depends on the valid
producer derivation. These observations forbid a learned rank/proof-size
threshold from acquiring scientific meaning. They also do not impose a
performance budget: any exact admitted proof remains valid regardless of its
size or runtime.

The level-14 logical bindings are:

| Artifact | variables | clauses/records | bytes | SHA-256 |
|---|---:|---:|---:|---|
| `lex-minimality.cnf` | 13,946 | 180,381 | 3,065,572 | `adf94b9223683b4d82694b3bffb9a9d0f51347243ff3e97085feee26f44ac0f8` |
| `lex-minimality.lrat` | — | 302,667 | 147,099,436 | `a4ef82d67ff11e30a70785bb1fd24adbf2fa724d05c46850ed6b651b662cee9b` |
| `minimizer-completeness.cnf` | 8,457 | 170,875 | 2,890,948 | `335802687938a19aec7850d219867b43dfc43062e608b287912e972b4d7cd213` |
| `minimizer-completeness.lrat` | — | 852 | 37,666 | `e705d81167c4461faceabffbff23c8eea63cbe72e1ccc7f3b6b9c2dfd45453ba` |

The level-14 canonical payload SHA-256 is
`db7c2aafe82a84a8304c75004defaaa0e8c1be6766a99aa3662244e5c6778d06`.
The final LRAT empty-clause IDs are 406,310 and 171,523 respectively.

## Selected level-30 durable replay

The frozen A1 level-30 point has category rank 31 and exact
`Aut(N)` order 2.  Its certificate SHA-256 is
`2913df471b4a7f7baef80c06bca0da69bc31141288993dcbfd10b468eed22c31`;
the unchanged canonical-payload SHA-256 is
`e54a570004ecd9d89be40666c4eca443c963c804a45e917c6767d5fe721c3efe`.
The complete logical artifact bindings are:

| Artifact | variables | clauses/records | bytes | SHA-256 |
|---|---:|---:|---:|---|
| `lex-minimality.cnf` | 135,962 | 3,573,805 | 69,394,325 | `3c852451b1578422aff756a1a9d54bdf74d3142589d6ee588b98dfcee206476b` |
| `lex-minimality.lrat` | — | 2,360,288 | 17,118,333,268 | `451e94796d7bb70a2a29640dd3f3ea28724b13690fcf054b6bbb65a9b0203f00` |
| `minimizer-completeness.cnf` | 81,961 | 3,482,075 | 67,479,909 | `342742c38a662ac62fde1e5499217f434394a2bcd29d7cbfad2533c2fe167217` |
| `minimizer-completeness.lrat` | — | 3,748 | 215,823 | `a184e8cd3fd2f4ec357e0c607512eebf2a208a53d746ae6c13f8e405959e7072` |

The lex proof contains 1,823,107 additions and 537,181 deletion lines,
ending at clause ID 5,396,912.  The minimizer-completeness proof contains
2,832 additions and 916 deletion lines, ending at clause ID 3,484,907.
These counts describe the accepted logical streams; they are not proof-size or
runtime thresholds.

The initial generation process performed complete Python reconstruction and
replay, an independent Julia reconstruction and replay, and reference replay
of both claims.  After file and directory `fsync`, all four blob bindings, the
certificate, and every bound source-file hash were rechecked.  A fresh Python
process then replayed both claims with an import hook that would reject any
`pysat` import and with both native-tool variables removed; a fresh Julia process
independently replayed the same certificate; and a new Lrat-Trim process
accepted both logical proofs.  The Python duration was 1950.504 seconds and is
diagnostic only.

The portable development report SHA-256 is
`fcb655f65d05f170cd05abf961d1c1b658d3118602b0858406d4fb71b09c96e0`.
The post-`fsync` fresh-process report is 3,353 bytes with SHA-256
`b7e101191c09c92be24b50a0112279b86be9360c0262afc756be3c926883fb79`.
Both reports and the evidence blobs live in the external scientific-data
workspace and use logical relative names; no committed record depends on a
machine path.

This closes the selected level-30 two-claim E3 evidence gate.  It proves
minimality and complete minimizers for this exact based ring only.  It does
not assert a general high-rank census, categorifiability from `N`, any
level-30 `F/R` value or coherence result, rule release, or product authority.

## Tool and authority audit

The development defaults were built from:

- CaDiCaL `rel-1.9.5`, commit
  `146207318796f094dcded87349a64f0c6927309e`; and
- Lrat-Trim `rel-0.2.0`, commit
  `80f22c57fb2d74cb72210f5b334a1ffe2160a628`.

The exact releases and local executable digests are recorded by a
machine-local ignored receipt. No absolute path, third-party source, native
binary, or host identity is committed.

The pins do not prove the SAT claims. CaDiCaL is an untrusted producer;
Lrat-Trim is a development reference checker without sole authority. Python
and Julia accept only the final logical proof against their complete exact CNF
reconstruction. A solver return, internal proof check, source identity, or
binary digest cannot replace that replay.

The private PySAT LRAT attachment experiment is excluded. It did not reserve
the complete original DIMACS clause-ID interval under incremental clause
loading, and an external checker rejected its trace. The public file CLI read
the exact header and emitted the accepted trace.

PySAT is retained only as a replaceable candidate/minimizer proposer and for
development generation tests.  Its exact package pins and direct compatibility
dependency live in `requirements-sat-evidence.txt`, separate from the trusted
core `requirements.txt`.  Replayers lazily avoid the proposer package and
derive no authority from it.  The audit initially exposed that adding these
packages to the core pin set would mechanically remint every validator
component despite changing no validator semantics; that broad dependency and
trust expansion was removed.  The core requirement bytes and existing
validator-component registries remain unchanged, while the theory environment
checks the separate proposer pins explicitly.

## Adversarial boundary

The implemented tests fail closed on:

- non-ASCII, non-LF-terminated, empty, malformed, or trailing records;
- nonincreasing addition IDs, backward deletion IDs, missing/deleted
  antecedents, and records after the final empty clause;
- duplicate or tautological derived clauses;
- negative RAT antecedents and ordered chains that do not derive conflict;
- source, canonical payload, primary mapping, complete minimizer list, CNF,
  proof, digest, count, assurance, and authority mutations; and
- attempted product-authority or assurance-level downgrades.

Original DIMACS duplicate literals preserve their clause IDs and are
semantically normalized only for propagation. An original tautological clause
also preserves its ID but cannot serve as a unit/conflicting RUP antecedent.
Already satisfied antecedents are rejected rather than accepted as no-op
hints. The rank-one original-empty-clause case is retained as an explicit
regression: an empty producer file is not evidence, so the untrusted adapter
materializes one replayed LRAT empty-clause addition citing the exact original
clause ID.

## Strict-profile and generality rerun

After the checker audit narrowed the local ordered-RUP profile to reject
already satisfied antecedents, all A1 levels 1--14 were freshly regenerated
and replayed again with Python, Julia, and Lrat-Trim. Every proof passed and
the record counts in the table above remained unchanged; no earlier green
result was inherited across the semantic change.

The proposal-v2 route itself, rather than only its proposal-v1 differential
oracle, also passed fresh native three-way replay for:

- rank one, including explicit original-empty-clause completion;
- the Z3 based ring with a genuine dual pair and the source unit away from
  input slot zero;
- the noncommutative Vec(S3) multiplication table; and
- an exact fusion coefficient equal to `2^100`.

These controls establish the exercised generality propositions only. They do
not convert the finite regression set into a rank, coefficient, commutativity,
or family boundary, and they grant no product authority.

## Complete released-ring differential

The proposal-v2 route was then freshly exercised on every one of the 115
released based rings at ranks 1--7.  For each ring, both exact CNFs and both
logical LRAT proofs were regenerated, Python reconstructed and replayed the
bundle, independent Julia reconstructed and replayed it, and source-pinned
Lrat-Trim accepted the same two CNF/proof pairs.  Every canonical payload was
byte-equivalent to the existing exhaustive canonicalizer's payload, including
the complete minimizer count.  The result was 115/115 passed.

This is the complete current released corpus, not a permanent rank window or
a completeness theorem for unseen inputs.  It is a differential against the
existing product implementation over the finite corpus on which both exact
routes are feasible.

## Remaining gate

This audit closes the evidence-format decision, the A1 levels 1--14
development regression, the generality controls listed above, the full
115-ring released-corpus differential, and the selected level-30 durable
three-route replay.  The complete affected pre-push suite subsequently passed
with the native producer/reference tools configured; its LRAT test therefore
executed the native three-route integration rather than reporting that
subroute unavailable.  The suite also replayed every existing N/F/R,
refinement, claim, assembly, source-universe, category/symmetry cross-path, and
agent-system regression selected by the repository gate.

This does not close proposal-v2 product activation. Remaining work is:

1. complete human review of the separately audited `SYM-CAN-I1` integration
   policy;
2. if that policy is accepted, implement and differentially qualify its
   separated validity/canonicalization/subject-join interface; and
3. conduct a later immutable-rule release review before any product entrypoint
   change.

Any missing tool, interruption, generation/check failure, or resource outcome
before those gates close is `UNRESOLVED`/`RESOURCE_LIMIT`, never a scientific
refutation and never permission to mint an identity.
