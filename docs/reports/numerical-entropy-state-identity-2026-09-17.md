# PR #52: retained entropy state identity

The [PR #52 review](https://github.com/TanTsiChen/autoTQFT/pull/52#issuecomment-5724136051)
finds a valid same-state region comparison refused at head `8fc4bbb4`.
Two measurements of one saved sector union request `qs=[1]` and `qs=[2]`,
then each selects `state_index=1`. Their first saved column is identical,
but their prefix coverage records differ. Comparing the entire `state_context`
incorrectly treats those diagnostics as state identity. The original spectra
and entropy values are unaffected.

## Correction

`76a70808` changes only the existing numerical comparison owner and its tests.
It compares the original bound source/sector-union frame and the selected
coefficient column. An untransformed column is its unit-coordinate selection;
exact zero coefficients do not introduce additional state support. Explicit
coefficients remain part of identity even when a contraction was unavailable.
Unselected columns, prefix coverage and precision diagnostics do not change
that identity.

The full original context remains in each comparison point. No saved-state
array, scalar measurement, persisted schema or historical result is changed.
The additional identity value is transient; completed comparison readers keep
the original point representation. Different saved frames, selected columns
and relative complex phases remain distinct. This is retained-source identity,
not a new numerical equivalence test between independently solved or differently
assembled frames.

## Qualification

Two public-interface regressions reproduce the false refusals before repair
and pass afterward. They cover different union prefixes; original coverage,
precision and scalar preservation; a text-only historical continuation;
selected-column equivalence despite other-column changes; and rejection of
different columns, independent source runs, relative complex phases and
unavailable requests with different intended states. Comparison and historical
reopening run with state loading, Hamiltonian compilation and solving forbidden.
Earlier test-fixture allocation setup failures remain separately retained;
the final pre-repair reproduction uses computed measurements.

All 182 affected numerical-program, handoff, observable and finite-size tests
pass in 22.360 seconds with a reported 379,600,896-byte child peak. The focused
run precedes the commit; the two changed files match its recorded source bytes.
The TypeScript build passes on frozen `76a70808` in 0.719 seconds.

An actual completed Hu entropy role reopens all 15 measurements, six comparisons
and 15 selected scalar points on the frozen correction. All 108 original files,
totaling 1,871,383,775 bytes, are unchanged. This takes 3.509 seconds with a
234,946,560-byte child peak. Numerical array/native state loading, Hamiltonian
compilation, eigensolvers and external processes are forbidden. No new solve,
measurement or scientific-agent episode is needed to qualify this deterministic
comparison defect. This receiving is historical compatibility, not independent
physics or a new phase conclusion.

Ordinary G0/G1 passes on the clean, unchanged `76a70808` source in
322.983 seconds with a reported 2,642,214,912-byte child peak. Libraries
receive four threads before import. All qualification workers and their
passive watcher have ended. Shared PR acceptance and any model-driven E2E
remain separate from this deterministic fix qualification.

## Delivery boundary

The isolated correction starts directly from PR #52 head `8fc4bbb4`, so
full-chain receiving can integrate it without the numerical owner's later
correlation/structure-factor and batch-reader increments. The fix and its
qualification report are retained on `fix/numerical-entropy-state-identity`
at `c11c5b5f`; the code correction is independently selectable as `76a70808`.

The later numerical development branch receives the same correction through
merge `9c7edfca`. Its two changed entropy functions match the isolated fix,
and all 188 affected tests pass in 24.930 seconds with a 382,484,480-byte child
peak. The four completed decision-cost roles reopen all 23 measurements and
18 analyses with state loading and recomputation forbidden. All 237 original
files, totaling 55,014,037 bytes, remain unchanged. This compatibility check
takes 0.631 seconds; it is not another agent experiment. PR integration, remote
publication and merger remain full-chain actions and are not claimed complete.

Original failed reproductions, focused qualification, exact source bindings,
ordinary-gate logs and actual-role receiving are retained at
`WORK/numerical-entropy-state-lp1zywif`.
