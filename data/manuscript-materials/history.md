# Research records and release dates

[Overview](README.md) · [From the rank-six category to universal gates](category-timeline.md) · [Catalogue](catalog.json)

## Model studies

The [lattice study guides](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-model-data-v1/data/manuscript-models/README.md) report the first and last retained start events in each study. The dates bound those events only. They cannot establish when a model was conceived or how long a calculation ran.

| Study | Recorded starts (UTC) | Earlier evidence in the repository |
| --- | --- | --- |
| [SI H · Fibonacci bilayer](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-model-data-v1/data/manuscript-models/fibonacci-bilayer-v1.md) | 2026-09-15 to 2026-11-11 | [`e588827a3817`](https://github.com/TanTsiChen/autoTQFT/commit/e588827a38176f6d071f2a6263d869b7b1fc9237) · 2026-11-09 contains an early example. The full coupling scan is in the model release. |
| [SI I · Spin-1 honeycomb model](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-model-data-v1/data/manuscript-models/spin1-honeycomb-semion-v1.md) | 2026-10-28 to 2026-11-03 | [`4d903fe04a7a`](https://github.com/TanTsiChen/autoTQFT/commit/4d903fe04a7ab9ea396d03989208f3c4b85b543a) · 2026-11-11 contains the model and results. [`cadff7a92502`](https://github.com/TanTsiChen/autoTQFT/commit/cadff7a925022efd4ce2fc4f236123acd8b91694) adds a reader for all retained choices of three-cut ordering. |
| [SI J · Two-species bosons](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-model-data-v1/data/manuscript-models/two-species-boson-v1.md) | 2026-12-18 | The model release contains the study. The older commit cited in the guide supplies only a shared modular-data program. |

## Benchmarks and figures

- The [AnyonWiki audit](https://github.com/TanTsiChen/autoTQFT/blob/86193a3a421e22ea33d8e792b3f38f557b606df0/docs/reports/anyonwiki-current-complete-data-audit-2026-11-05.md) recorded the 989 outcomes in [`5a839f52b231`](https://github.com/TanTsiChen/autoTQFT/commit/5a839f52b231446844ac64fd024d1cdad8975c85) on 2026-11-05. The [verification package](anyonwiki-verification.md) adds the correspondence to 619 distinct inputs and the interval checks.
- For [Table S2 and the Ising controls](numerical-benchmark-v2.md), the earlier tag points to [`0965f62f51c8`](https://github.com/TanTsiChen/autoTQFT/commit/0965f62f51c8785817983a91525571bbd7dc573f), the software version used for cases 105, 106 and 209. The original Table S2 archive was attached in December.
- The [Fig. 4 data](manuscript-figures.md) cover 14 July to 30 November 2026, using the history of [`07aa35e2ad1e`](https://github.com/TanTsiChen/autoTQFT/commit/07aa35e2ad1ea04f434b16cc990511195e95647c). The data for Fig. 1b and SI H3 also appear in the bilayer archive.

## GitHub releases

| Archive | ZIP created (UTC) | Release published (UTC) |
| --- | --- | --- |
| [Table S2, first edition](https://github.com/TanTsiChen/autoTQFT/releases/tag/table-s2-benchmark-data-v1) | 2026-12-29 18:06:14 | 2026-12-29 18:06:16 |
| [SI H, I and J, three model archives](https://github.com/TanTsiChen/autoTQFT/releases/tag/manuscript-model-data-v1) | 2026-12-30 06:54:15 | 2026-12-30 06:55:06 |

The times come from GitHub’s `created_at` for the retained ZIP assets and `published_at` for the releases. The [four current archives](https://github.com/TanTsiChen/autoTQFT/releases/tag/manuscript-materials-v1) have their own GitHub timestamps. A repository release date is independent of when the repository becomes publicly accessible.
