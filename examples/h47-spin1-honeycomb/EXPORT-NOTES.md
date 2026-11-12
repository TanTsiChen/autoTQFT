# Export scope and provenance

## Included sources

The export contains 243 retained scientific text/code records (about 14.9 MB)
from four project-generated numerical deliveries, plus the original model,
physical conditions and newly written reading/inspection material.
`provenance.json` lists every exported original by study and relative path,
its original and exported SHA256, byte count and transformation status.
It is a file-provenance index, not scientific validation.

All spectra, complex matrices, local observations, cut definitions, convergence
diagnostics and reported numeric values are preserved. Numeric, Boolean and
null leaves of every exported JSON record were compared against the original
in order and by type. No rounding, quantization, desired-matrix fitting or
replacement of failed observations was performed during export.

Of these records, 197 are byte-identical to the original. Forty-six receive
publication-only changes: neutral operational locations, ordinary mathematical
angle brackets, or whitespace around Python matrix-product operators.
The latter avoids mistaking compact expressions for email addresses; parsed
Python syntax trees were checked unchanged after location replacement.
Those copies are explicitly export derivatives; their originals remain intact.
Private path replacements are labels, not claims that the corresponding
wavefunctions or deployment trees are included.

## Excluded material

- External expert independent results: spectra, PES, figures, reconstructed or
  orthogonalized presentation matrices and any expert numerical corroboration.
- Full-chain/user conversation history and researcher runtime credentials,
  account configuration, scheduler records and operational transport logs.
- Ten task/context or redundant operational-binding files listed in the
  provenance index. Original scientific reports and their numeric qualifications
  remain included.
- External papers or repositories. Bibliographic links supply method context.
- Large `.npy`, `.npz` and MPS `.h5` arrays. The array-reference index lists
  their mentions in the retained records, without claiming a new remote
  availability check or silently representing them as packaged payloads.
- The separate stopped 72-site exploratory branch. It did not yield a
  qualified low-energy space and supplies no positive result in this package.

The model and physical-condition files are byte-identical to their original
scientific inputs. H47/M129 is the stable candidate identifier. File labels
such as `torus32` in study 01 mean **3x2 cells**, not 32 sites; the 32-site
results are studies 03-04 and use 4x4 cells. This historical filename convention
is retained rather than silently renaming source records.

## Historical method source and report status

Python files inside `evidence/` are the methods delivered with those studies.
They are preserved for inspection, classified as claim-scoped source, and may
refer to original working-directory layout, unbundled arrays or helper files.
Sanitized location strings do not turn them into portable launchers. Some
full original solver drivers were not attached to the delivered reports.
This package therefore does **not** advertise a one-command heavy replay.

The maintained lightweight entrypoints are `inspect_results.py` and
`plot_results.py`. Their actual replay scope is documented in `REPRODUCE.md`.
The original reports' older recommendations and unresolved statuses remain
historical text. `README.md` and `RESULTS.md` explain the later evidence that
addresses them; the export does not rewrite historical conclusions in place.
