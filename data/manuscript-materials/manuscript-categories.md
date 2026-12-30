# Category construction and braiding

[Overview](README.md) · [Download ZIP](https://github.com/TanTsiChen/autoTQFT/releases/download/manuscript-materials-v1/manuscript-categories.zip) · [File checksums](manifests/manuscript-categories.sha256) · [Dates and commits](history.md)

[Read the timeline from the first pentagon solutions to universal gates](category-timeline.md).

Fig. 2 and SI C–E follow the construction of a rank-six fusion category, the resulting topological orders and the qutrit gates.

| Question | Guide in the ZIP | Selected files |
| --- | --- | --- |
| How were the pentagon equations solved? | `C.md` | `tables/permutations.tsv` and `construction/member-09/data/rprime4-c5-nf-v1.json` |
| How were the centre and anyon theories obtained? | `D.md` | `tables/centre-restrictions.tsv` and `coordinates/source-data/rank26-centre-all26-20261108.json` |
| How do the gates act across the 12 fusion outcomes? | `E.md` | `checks/joint-control.json` and `tables/grouped-encoding.tsv` |

From the extracted directory, install `requirements.txt` in a Python 3.12 environment and run `python -B replay.py` for the default checks. Supply `C`, `D` or `E` for an individual calculation, or `all` for the full sequence. Stage C also requires the pinned Julia project described in `README.md`.

`research-path.json` identifies the selected calculation records. `PROVENANCE.md` explains how to compare them with the [separate joint verification certificate](https://github.com/TanTsiChen/autoTQFT/blob/0c3d60e72c5892f3bd931dbaf9a04165577d292b/docs/reports/evidence/rank26-physics-2026-11-10/rank26-bosonic-fermionic-physics-certificate-20261111.zip).
