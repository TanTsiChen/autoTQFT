# Original rank-one complete result

These four JSON files are the unmodified output/input bytes of the native
one-ring producer at `afceaaed`, for `R1_STRICT_REPLAY`. The producer ran once
with global F coverage, F completeness and braided completeness requested,
the full-ideal-atlas route selected and NOCAT early-stop disabled. Its exact
rank-one theorem has no nontrivial polynomial coordinates or witness files.

The obsolete native result replayer and its exclusive test are available at
pre-retirement revision `eed34033`, not current main. That test copies these bytes
into a disposable directory and checks adverse parent and quotient controls.
It does not reconstruct the result or rewrite these files. Fresh rank-one F/R
validity, coverage and both quotients remain covered by the current
`autotqft/verification/scalar_coverage_test.py`; supplied-data refusal belongs to
`autotqft/completion/scalar_test.py`. These current checks do not assert that this
historical result protocol has been replayed by current main.

Generation took 25.22 seconds and 1,919,877,120 bytes peak RSS, zero swaps.
The full generating source and operational log remain in the local qualification
work `WORK/theory-native-retirement-9SQEZ3uR`; they are not required by the
historical portable reader test. No fixture field was hand-authored or normalized.
