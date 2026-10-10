# ED action, solve and measurement follow-through

This increment publishes the independently qualified ED changes from numerical
source `462eb7b83`, preserving ordinary physical inputs and retained vectors.
It is separate from finite-DMRG, execution-host and PBS delivery.

- Large binary charge/momentum blocks use compiled row actions when available,
  without constructing a dense Hamiltonian or changing the represented terms.
  The generic action remains available. Independent matrix elements and complex
  fermionic signs are compared at small sizes.
- Default and robust SLEPc requests retain their explicit method and state
  count. Selected-workspace accounting does not reserve a hypothetical next
  method or larger window. Existing columns can initialize an explicitly
  selected block solve without asserting convergence or lowest-k correctness.
- ED MES can cache the physical purity contraction in its already orthonormal
  frame. Every candidate retains a direct contraction check and raw overlap.
  Direct contraction remains selectable; no physical acceptance gate is added.
- Modular help distinguishes a physical action from its adjoint cross-frame
  overlap. Label, orientation and framing choices remain explicit.
- Physical factor lookup uses the actual retained basis order.

Focused publication checks passed: 81 controls in the real PETSc process and
22 in the separate complex process, including independent dense references,
matrix-free actions, explicit solver requests, MES and modular conventions.
The original qualified six-model ED evidence remains applicable to unchanged
scientific operations; publishing these changes does not qualify an arbitrary
phase or complete the ongoing finite-DMRG campaign.

The MPO construction cutover belongs to the next native-MPS increment. This
increment preserves its existing public entry until that complete caller/test
cutover, rather than adding a compatibility adapter. Exact source selection,
commands and logs remain in `WORK/numerical-split-delivery-20261010-K9fMU0`.
