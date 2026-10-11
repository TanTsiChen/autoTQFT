# Native MPS MES and modular observations on main

This unit builds on native finite-MPS operations `f09c5e877` and supplies the
qualified measurement implementation from `c308939fa`. It prepares entropy
objectives from selected MPS candidates, searches their supplied span, and
computes overlap/projection evidence for explicit physical operations. It does
not choose a ground-state subspace or assert that a permutation represents T.

The assembly passes 38 controls in `numerical.mps_mes_test` and
`numerical.mps_s_test`. The preceding native-MPS unit also exercised the MES
preparation controls in `mes_test`. These cover actual native-MPS and ED
comparisons, nonorthogonal and rank-deficient inputs, flat entropy objectives,
fermionic rearrangements, truncation refinement, saved states and projected
operations. State preparation and measurement approximation remain distinguishable
from physical interpretation; a default numerical threshold does not establish
topological order or prohibit research using finite evidence.

Algorithms and defaults remain unchanged from the qualified source. No Study,
Worker, execution receipt or compatibility adapter enters the measurement API.
This is focused composition qualification, not a new autonomous model campaign.
Exact commands and logs remain in the split-delivery record; test fixtures clean
temporary arrays and original scientific evidence is retained.
