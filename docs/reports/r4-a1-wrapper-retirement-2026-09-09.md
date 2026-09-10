# R4 A1-even wrapper retirement

Date: 2026-09-09. Predecessor: `5d74a623`.

## Scientific and implementation boundary

The selected object is the full even fusion subcategory of the source-blind
A1 level-7 construction, transported to the frozen labelled `R4_005` tensor.
The general subcategory owner enumerates all four parent fusion subrings,
finds one rank-four subring and one exact target isomorphism, and materializes
all 30 N, 335 F and 23 R coordinates. The map remains
`0 -> 1, 2 -> 4, 4 -> 3, 6 -> 2`.

`category_l0_rank4_a1_level7_even_proposal.py` only wrapped the existing A1
constructor, subcategory enumerator, cohort, proposal bundles and verifier.
It had no independent mathematical implementation. Static imports, dynamic
names, CLI/gate paths and serialized source/path/digest bindings identify no
current caller except its focused test. The original R4-specific downstream
archive producers were already retired in
[P1-R118](p1-r118-r4-positive-execution-contraction-2026-09-04.md).
No protected worker consumes this main-checkout source.

The entire 406-line wrapper is removed without a successor; the focused test
adds 12 lines, leaving a net cut of one executable source and 394 lines. The
retained test calls the general owners directly and still checks:

- the complete parent and frozen N-only target, every subring and exact map;
- complete transported N/F/R and no proposal validity authority;
- pure replay of the general derivation, missing-R and changed-map rejection;
- ordinary complete pentagon and two-orientation hexagon verification;
- independent C6 fusion and braided verification; and
- the same complete fusion and braided SP2 identities.

General arbitrary-input, malformed-parent, complete-key-universe and exact
isomorphism-fibre controls remain. No mathematical kernel, generic R4 solver,
cohort, whole-ring resume, schema, released data or completed result changes.
The new test's subject reference is control-local; it does not remint an old
result or assert equality of old and new provenance receipts.

The old fixed-route proposal-closure/reconstruction API is intentionally
retired. Its experimental archives remain unchanged and replayable using the
predecessor source. They are not a current retained-database API. The current
test replays the complete generic derivation, not that retired archive. This
is the same scoped historical boundary used for the prior wrapper retirement,
not an expansion of resume or a current-code lock on completed data.

## Qualification

Work key: `r4-a1-route-cut-RckO8fzK`. One persistent frozen test copy is reused
only after its preceding worker exits. Its sole watcher is read-only; the two
Z13 science copies remain immutable.

Pre-cut complete construction, proposal closure replay, ordinary verification,
independent C6 and both fixed SP2 identities pass in 71.27 seconds, maximum
reported RSS 1,814,462,464 bytes, zero swaps. General subcategory controls and
complete based-ring-fibre controls also pass.

The external differential captures the entire parent, target and subcategory
output, including every map, accounting field and exact N/F/R value. Post-cut
qualification compares those complete bytes while rejecting any import of
the retired wrapper. The full comparison and scientific control pass in
75.94 seconds, maximum RSS 1,831,370,752 bytes, zero swaps. All 16,886
pentagons and 1,968 two-orientation hexagons pass the ordinary verifier;
independent C6 and both SP2 identities pass. General subcategory and full
isomorphism-fibre controls pass in 0.19 and 0.90 seconds respectively.
These single-run costs do not establish a speedup. Frozen G0/G1 passes in
298.83 seconds, maximum RSS 3,101,949,952 bytes, zero swaps, on index-tree
`aa0d1816bd4df0c5df24956305304e561e750031` over the predecessor. All 710
executables and the Julia Project/Manifest match the tested bytes. The worker
and its sole watcher have ended; the logs and complete differential remain.
No fixed-route downstream replay or retired proposal bundle is newly claimed.

This is a maintainability cut with the same complete selected braided witness,
not a new category, novel identity, complete R4 census, braiding classification,
external match or release. The separate generic `R4_005` three-class F-family
proof retains its own coverage and quotient obligations.
