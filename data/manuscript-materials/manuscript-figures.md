# Figure sources and data

[Overview](README.md) · [Download ZIP](https://github.com/TanTsiChen/autoTQFT/releases/download/manuscript-materials-v1/manuscript-figures.zip) · [File checksums](manifests/manuscript-figures.sha256) · [Dates and commits](history.md)

The ZIP contains editable TeX sources for the main and supplementary figures, the plotting data and a Python build script.

| Figure | File in the ZIP |
| --- | --- |
| Fig. 1b | `source-data/fibonacci/spectrum.csv` |
| Fig. 4 | `source-data/development/activity.csv` |
| Both data plots in SI H3 | `source-data/fibonacci/coupling-scan.csv` |

The two Fibonacci tables match the files in the [bilayer data package](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-model-data-v1/data/manuscript-models/fibonacci-bilayer-v1.md). Fig. 4 counts commits affecting each module in the history of [`07aa35e2ad1e`](https://github.com/TanTsiChen/autoTQFT/commit/07aa35e2ad1ea04f434b16cc990511195e95647c). A commit can affect multiple modules. `source-data/development/activity.metadata.json` gives the date range and classification rules.

Run `python3 build_figures.py --list` from the extracted directory to list the figures, then `python3 build_figures.py` to build them. Use Python 3.9 or later and the TeX packages listed in `README.md`. `submission-version.json` identifies the corresponding manuscript source and figure PDFs by checksum.
