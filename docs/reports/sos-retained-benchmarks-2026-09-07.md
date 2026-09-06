# Retained finite-model SOS benchmarks

This dated evidence summary replaces the unretained initial float table in the
[candidate contract](../design/sdp-ground-energy-evidence-candidate.md). It covers
the thirteen original model/size pairs with their original exact Hamiltonians
and scopes. On 2026-09-07, the retained result summaries supplied 74 certified
entries; selecting the largest bound per pair gives the rows below. All three
payload hashes for every selected row were reopened and checked, including the
`CERTIFIED_LOWER_BOUND` receipt status. This audit reopens qualified evidence;
it does not claim a fresh independent exact replay of every historical trial.

The reference column uses same-operator numerical ED comparisons, except for
the toric-code analytical energy. Floating references are not certified upper
bounds. Gap is absolute **total-energy** difference. Seconds measure the SOS
entry (construction through its first exact replay), not full CLI startup,
export or an ED/DMRG run. These are measured single-run costs, not estimates
for other sizes. All non-toric rows meet the `1e-4` comparison target.

| Model, size (sites), scope | Retained method | Certified lower bound | Reference | Gap | SOS seconds | Run |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Toric code 2x2 (8), global | `termwise` | -8.000000000000 | -8.000000000000 | 0 | 0.019 | R1 |
| Toric code 3x3 (18), global | `termwise` | -18.000000000000 | -18.000000000000 | 0 | 0.082 | R2 |
| TFIM 2x2 (4), global | `sdp-z2-x-parity-weight-2` | -2.135779363320 | -2.135779205070 | 1.5825e-07 | 1.296 | R3 |
| TFIM 2x3 (6), global | `sdp-z2-x-parity-weight-2` | -3.246964340694 | -3.246963597273 | 7.4342e-07 | 14.348 | R4 |
| TFIM 3x3 (9), global | `sdp-z2-x-parity-weight-2` | -4.948564436938 | -4.948534083726 | 3.0353e-05 | 722.482 | R5 |
| Heisenberg 2x2 (4), N=2 | `sdp-u1-localized-weight-2` | -1.715261884000 | -1.715250437022 | 1.1447e-05 | 2.304 | R6 |
| Heisenberg 2x3 (6), N=3 | `sdp-u1-localized-weight-2` | -2.655031412644 | -2.655030826670 | 5.8597e-07 | 11.008 | R7 |
| Heisenberg 3x3 (9), N=4 | `sdp-krylov-sos-multiplier` | -3.326233426730 | -3.326233142218 | 2.8451e-07 | 2.441 | R8 |
| Honeycomb hard-core boson 2x2 (8), N=2 | `sdp-u1-particle-degree-2` | -4.743283452400 | -4.743282525818 | 9.2658e-07 | 391.831 | R9 |
| Honeycomb hard-core boson 3x2 (12), N=3 | `sdp-complete-particle-sos` | -7.163806468292 | -7.163805363423 | 1.1049e-06 | 3.857 | R10 |
| Checkerboard hard-core boson 2x2 (8), N=1 | `sdp-u1-occupation-pairs` | -2.000000363269 | -2.000000000000 | 3.6327e-07 | 2.258 | R11 |
| Checkerboard hard-core boson 4x2 (16), N=2 | `sdp-u1-particle-degree-2` | -4.090232500588 | -4.090177876380 | 5.4624e-05 | 1321.294 | R12 |
| Honeycomb spinless fermion 3x2 (12), N=2 | `sdp-u1-car-degree-2` | -4.780593095405 | -4.780578463714 | 1.4632e-05 | 576.494 | R13 |

## Evidence locations

Paths below are relative to persistent run storage. Each result summary lists
its exact problem, certificate and receipt paths and full SHA256 hashes under
its sibling `exact/` directory. Run names retain the frozen source prefix;
source histories remain reachable from the integration merge.

| Run | Result summary |
| --- | --- |
| R1 | `symmetry-sos-small-84faae48-20260905/sos_dmrg_comparison_results.json` |
| R2 | `symmetry-sos-small-84faae48-20260905/sos_dmrg_comparison_results.json` |
| R3 | `sos-precision-80548195-20260905/tfim/sos_dmrg_comparison_results.json` |
| R4 | `sos-precision-80548195-20260905/tfim/sos_dmrg_comparison_results.json` |
| R5 | `sos-precision-80548195-20260905/tfim/sos_dmrg_comparison_results.json` |
| R6 | `sos-model-relations-7114f70d-20260905/sos_dmrg_comparison_results.json` |
| R7 | `sos-precision-controls-80548195-20260905/heisenberg/sos_dmrg_comparison_results.json` |
| R8 | `sos-spin-krylov-72ee1680-20260906/result/sos_dmrg_comparison_results.json` |
| R9 | `sos-particle-dqg-9c1e53fe-20260905/honeycomb/sos_dmrg_comparison_results.json` |
| R10 | `sos-honey-particle-5e114e79-20260906/result/sos_dmrg_comparison_results.json` |
| R11 | `sos-precision-controls-80548195-20260905/checkerboard/sos_dmrg_comparison_results.json` |
| R12 | `sos-sector-repair-c453ac38-20260905/checkerboard/sos_dmrg_comparison_results.json` |
| R13 | `sos-sparse-particle-4d93fa4f-20260905/fermion-dqg/sos_dmrg_comparison_results.json` |

The [four-model precision report](sos-four-model-precision-2026-09-06.md)
records the difficult targets and proof boundaries. The degree-47 Heisenberg
proof is global and applies to the requested N=4 sector; the complete-particle
honeycomb proof uses the entire N=3 space. Neither is evidence of scalable
local-hierarchy convergence at fixed filling.

The [common-run integration measurements](sos-common-run-integration-2026-09-07.md)
separately exercise the newer structural defaults. In particular, the complete
120-dimensional checkerboard route was much faster in a disposable integration
control. That control does not replace the retained historical quadratic
certificate in this table. Today's defaults are selected from complete
structure and resource dimensions, not by copying the historical method column.
