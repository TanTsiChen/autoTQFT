# Publication validation

Validation date: 2026-11-11. Packaging base: main commit
`a3d2642507cfde5e434fa7e999ab46348e41eebc`.

The publication checks address the exported result package and its lightweight
readers. They do not rerun the original many-body studies.

- Verify all 243 exported original file hashes and byte counts against the
  publication manifest; separately compare every original/exported JSON
  numeric, Boolean and null leaf in order and by type.
- Confirm `model.json` and `physical_conditions.json` match the original
  scientific input bytes.
- Recreate the derived spectral/cut tables from retained source JSON.
- Replay all 40 original and compact 24-site three-cut branches, including the
  compact narrow-cut alternatives, through the published `inspect_results.py`
  command using the current ordinary modular helper.
  Check the retained complex matrices with absolute tolerance 1e-12, without
  fitting or orthogonalization.
- Three public-command regression controls cover all 40 branches, preserve
  the displayed principal matrices, and reject missing/altered narrow-cut
  records without creating or overwriting derived output. This corrects the
  initial publication's 32-branch public scope; its separate local validator
  already checked all 40, and the original numerical records are unchanged.
- Check the spin-ladder/Cartesian-XY/DM identity directly, and compare the
  archived literal 2x2 N=2 Hamiltonian action with the current public
  interpreter and numerical action. This is a 36-dimensional action control,
  not a new phase calculation.
- The measured maximum action difference is 2.22e-16; the spin/DM identity
  difference is 1.14e-16. The two principal 16-branch replay sets differ from
  their stored matrices by at most 6.60e-16.
- Parse the exported JSON and Python source. Confirm that formatting Python
  matrix products preserves the parsed syntax tree after location sanitation.
- Check reader-facing document links and regenerate/visually inspect the
  figure from `results.json`.
- Run the repository source-lifecycle and main-delta privacy checks and the
  ordinary common development-push gate on the final publication commit.

The original scientific reports retain their actual solver qualifications and
limitations. A successful publication check does not convert early incomplete
MPS observations into converged results, establish a measured T, or create
new corroboration. External expert numerical results are outside this export.
