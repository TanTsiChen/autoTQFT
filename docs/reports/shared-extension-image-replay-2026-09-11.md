# Shared exact equality for genuine extension coordinates

This follow-up to `e43f073d` removes a duplicate arithmetic path from the
invariant-artifact-to-Cuntz bridge. It does not change the shared field
predicate, category equations, source codec, public API or verifier. Work key
`theory-rho-phase-products-79qziGvW` retains the comparisons and fixed copies.
Complete-consumer qualification passes. No whole-Z17 speedup or new category
endpoint follows from the single-coefficient observations below.

## One exact predicate

The bridge previously used shared exact equality for base-field coordinates
but reconstructed genuine extension images by QQBar Horner evaluation before
comparing them with existing exact values. The common coefficient-field owner
already supports those relative embeddings. The bridge now supplies that
existing predicate with the selected base or tower embedding, retaining its
field-parent check. This removes ten net live-core lines without a new owner,
wrapper, cache or persisted state.

Field irreducibility, selected-root/embedding checks, every source and derived
image, conjugates, support and occurrence counts remain. The shared predicate
uses exact polynomial identities and certified root uniqueness where needed;
overlapping intervals alone never prove equality. The bridge's earlier
factorization and source checks are not bypassed. Complete category verification
and identity remain separate downstream obligations.

## Actual-coefficient comparison

Both diagnostics use the unchanged selected Z17 source-coordinate document,
its exact degree-128 base and degree-two Cuntz extension. The second also reads
the actual source phase and pairing parameter. At T-family coordinate
`(z,h,x)=(1,0,1)`, the coefficient is
`c * zeta17 / (sqrt(17) * sqrt(delta))`.

| Exact coefficient | Former reconstruction, seconds | Shared equality, seconds |
| --- | ---: | ---: |
| `1 / sqrt(delta)` | 1.357601 | 0.004400 |
| Actual T first-family coefficient above | 190.562739 | 0.590218 |

The complete diagnostic processes take 25.32 and 218.38 seconds, with peak
RSS 1,495,220,224 and 1,977,565,184 B respectively. Each first passes thirteen
small base, pure-extension and mixed-coordinate controls. Actual correct
values pass; false signs and shifted coordinates reject, and source/input
bytes remain unchanged. Timings are consecutive comparisons in shared-host
processes, not isolated whole-constructor estimates. Diagnostic outputs
explicitly deny category verification and whole-rho completion.

## Qualification boundary

The fixed `qualification-06` copy contains `e43f073d` plus only the bridge
change. Its selected sequence is:

1. existing exact-verifier progress and shared-field controls;
2. complete small invariant-artifact/bridge controls, including supplied bad
   embeddings, wrong coordinates, complete CLI outputs and broken observers;
3. complete selected Z2 x Z8 construction, comparing all four source,
   coordinate, generation and complete-spec files with the prior result;
4. whole public cyclic/noncyclic consumer; and
5. ordinary G0/G1.

The first two stages pass: 788 shared-field/verifier controls in 39.69 seconds,
peak RSS 2,006,843,392 B; and 974 named small bridge controls in 173.53 seconds,
peak RSS 2,483,208,192 B. These include the complete trivial/Z3/conjugate and
V4 outputs and the adverse input/observer boundaries. Complete Z2 x Z8
construction then passes in 200.79 seconds, peak RSS 4,994,252,800 B. All four
source, coordinate, generation and full-N/F files equal the prior completed
output byte for byte. Its earlier 204.41-second observation and current time
do not establish a low-degree speedup. The whole public cyclic/noncyclic
consumer passes in 559.53 seconds, peak RSS 2,340,749,312 B. Ordinary G0/G1
passes in 266.55 seconds, peak RSS 2,911,485,952 B, with exit zero. The worker
and its passive watcher have ended. Current-main bridge source equals the
qualified copy exactly.

Current-main public reads of the retained V4, Z4 x Z4 and Z15 endpoints also
pass with process execution forbidden, all 30/31/31 original files unchanged,
the same complete summaries and isolated returned data. These are historical
read checks, not new mathematical verification or reminted evidence.

The separate Z13/Z15 source-solver testsets are not rerun by this bridge-only
selection. Their algebraic algorithms are unchanged; this is not a claim that
the entire source-solver corpus was requalified. The actual full Z2 x Z8
pentagon verifier continues on its original fixed input and source, without
hot-patching or another verifier launch. Its retained endpoint remains pending.

The original complete Z17 constructor remains unchanged. The superseded bounded
rho experiment is stopped after all 34 images and 317 of 391 derived checks:
4,656.83 seconds, peak RSS 9,019,834,368 B, exit 130. No completed rho artifact
or literal-term comparison follows from it. Logs remain unchanged and its
worker/watcher ended. A fresh fixed-copy run now checks the full 34 images,
every derived image and all 14,739 literal T occurrences with both improvements.
It uses no partial rho state as a resume unit.

## Complete-denominator cost check

A read-only check matches every stored N row of both selected noncyclic outputs
to its complete group/near-group law, including implicit zeros. For group
order n=16, rho^4 has multiplicity n(n+1)=272 at each group object and
n^2(n+2)=4,608 at rho. The independent integer count therefore agrees with the
general verifier's complete denominator:

| Number of rho inputs among the four tensor factors | Pentagon entries |
| --- | ---: |
| 0 | 65,536 |
| 1 | 16,384 |
| 2 | 417,792 |
| 3 | 4,997,120 |
| 4 | 22,417,408 |
| Total | 27,914,240 |

The largest single output block accounts for 4,608 squared, or 21,233,664
entries. Both inputs have 18,290 nonzero F coordinates in total; their complete
272-by-272 rho associator has 8,704 nonzeros and 32 per column. These matching
counts do not prove identical support positions or intermediate cancellations.
They do rule out a larger declared equation denominator or total input support
as the explanation for this cost difference. Field presentation, coefficient
arithmetic and intermediate cancellations are the next measured boundary;
predicate count is not an elapsed-time percentage or ETA.

The new matched model question remains open, bounded 1B remains complete, and
this ten-line cut does not close whole-repository P1-R.
