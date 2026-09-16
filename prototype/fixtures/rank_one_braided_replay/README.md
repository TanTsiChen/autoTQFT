# Original rank-one complete result

These four JSON files are the unmodified output/input bytes of the native
one-ring producer at `afceaaed`, for `R1_STRICT_REPLAY`. The producer ran once
with global F coverage, F completeness and braided completeness requested,
the full-ideal-atlas route selected and NOCAT early-stop disabled. Its exact
rank-one theorem has no nontrivial polynomial coordinates or witness files.

`rank_one_braided_replay_test.py` copies these bytes into a disposable directory
and invokes the retained independent native result replayer, including adverse
parent and quotient controls. It does not reconstruct the result with current
code or rewrite these files. Fresh rank-one causal F/R proposals and both C8
quotients remain covered by their current complete tests.

Generation took 25.22 seconds and 1,919,877,120 bytes peak RSS, zero swaps.
The full generating source and operational log remain in the local qualification
work `WORK/theory-native-retirement-9SQEZ3uR`; they are not required by this
portable reader test. No fixture field was hand-authored or normalized.
