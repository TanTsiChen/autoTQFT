# AnyonWiki verification

[Overview](README.md) · [Download ZIP](https://github.com/TanTsiChen/autoTQFT/releases/download/manuscript-materials-v1/anyonwiki-verification.zip) · [File checksums](manifests/anyonwiki-verification.sha256) · [Dates and commits](history.md)

The [original audit](https://github.com/TanTsiChen/autoTQFT/blob/86193a3a421e22ea33d8e792b3f38f557b606df0/docs/reports/anyonwiki-current-complete-data-audit-2026-11-05.md) checked 989 downloads. Of these, 965 passed and 24 failed. Grouping byte-identical inputs gives 619 distinct sets of N and F, with R wherever supplied. Among those inputs, 607 passed and 12 failed. Each failed input occurs twice.

| File in the ZIP | Contents |
| --- | --- |
| `presentation-to-input.csv` | Original download identifiers, digests and the corresponding input |
| `distinct-inputs.csv` | Membership and verification result of each group |
| `interval-inputs.json` | Decimal coefficients and fusion channels for the interval checks |

The grouping omits pivotal tables, which the verifier did not use. Different input files may represent equivalent categories.

Run `python3 reproduce.py` from the extracted directory with Python 3.9 or later. To compare the grouping and failed equations with the original files, follow the `--evidence` instructions in `README.md` using the [archived downloads and verification records](https://github.com/TanTsiChen/autoTQFT/tree/86193a3a421e22ea33d8e792b3f38f557b606df0/docs/reports/evidence/anyonwiki-current-2026-11-05).
