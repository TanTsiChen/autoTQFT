# Packaging validation

Performed on 9 November 2026, on the example branch based on `8dd2b3382`:

- Compared all 43 exported scientific text/JSON/TSV deliveries with their
  originals after only the documented infrastructure-path substitutions.
  No numerical result, status or scientific assertion changed.
- Confirmed that the actual solved model and the two theory-context files
  are byte-identical to their originals.
- Parsed the shipped JSON and Python source. Checked local documentation
  links, file sizes and the intended outbound content.
- Ran `inspect_results.py`: the low-pair width, exterior singlet separation,
  magnetic separation, candidate Grams and matrix distances reproduce the
  values in the README. Directly reconstructed the cross-cut overlap and
  both Grams from the saved source coefficients.
- Ran `reproduce.py model-check` using the current branch's lattice and
  numerical modules. The actual 3×3 model has 1,026 Cartesian occurrences;
  local ladder/Cartesian difference is 2.78e-17 and local Hermiticity defect
  is zero. Exact occurrence checks preserve Tx, Ty and C4.
- Exercised the portable MES preparation stage with the original spectrum
  metadata and stopped before physical contraction. Its basis, selected
  columns, energies, residuals, Gram and C4 records match the original
  contraction inputs.
- Copied the delivered 0021 small-array JSON into a fresh output directory
  and ran `reproduce.py landscape`, without reading physical state arrays.
  Both cuts reproduced two minima, two saddles and two maxima. The maximum
  absolute overlap-entry difference was 3.23e-14; candidate-Gram differences
  were at most 3.29e-14. These are postprocessing reproduction differences,
  not physical error estimates.
- Generated and visually inspected the spectrum/matrix figure from the
  retained data.

The repository's common development gate is required on the final clean
commit by the native pre-push hook. That gate is distinct from the scoped
scientific checks above and from the original research evidence.

No new complete coordinate construction, ED solve, physical observable
contraction or MES contraction was launched for publication. The portable
heavy-stage wrapper has not been qualified by a fresh full remote run.
The completed numerical evidence belongs to the original producing revision;
the small-array and model checks above are the receiving checks performed
on this branch. No independent new phase identification is claimed.
