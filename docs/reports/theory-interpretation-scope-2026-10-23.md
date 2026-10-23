# Explicit interpretation scope and theory receiving handoff

Theory working base: `8df802d8587fa94af7ba3b992714e2b940aed08a`.
The affected producer/task files agree with the full-chain audit's
`5552b437` / main `c30a1e3be` before this change. This is a finite response to
[#336](https://github.com/TanTsiChen/autoTQFT/issues/336) and
[#495](https://github.com/TanTsiChen/autoTQFT/issues/495), not a restart of the
whole reconstruction or a claim that those full-chain obligations are complete.

## Responsibility and bounded change

The theory framework remains open research plus independently checked complete
FC/BFC data. High rank and genuine multiplicity are not restricted to UMTCs.
Identity, novelty, compatible unitary/ribbon structure, modularity and physical
realization are separate questions. Methods and proofs can also be research
products; a new category is not the only useful result.

An actual verified semion is outside the old implicit strict-V4 profile but
inside the already supported general pointed profile. Self-dual interpretation
also had an implicit narrower positive-cup scope. The four direct mathematical
and retained-category APIs now require an explicit `profile`. Their algorithms,
supported profiles and output encodings have not changed.

The category-run task entry had the same narrow default. It also silently
ignored an explicitly selected profile when a supplied interpretation existed.
It now forwards to the existing task writer without either behavior:

- Omit interpretation: export the complete category with no physical prediction.
- Select a profile: compute that extra structure once, retaining its scoped result.
- Supply an existing interpretation: check its original subject and reuse its bytes.
- Supply both: report the task writer's existing input error.

No automatic profile selector, trial-all-profiles loop, new eligibility gate,
data migration or second verification layer is introduced. Existing prepared
tasks remain unchanged. A caller wanting the former narrow behavior supplies
the same named profile explicitly. Missing or failed interpretation does not
refute the parent category. Requested nonpredictions can still be carried by
the existing `allow_uninterpreted` path.

## Original scientific inputs, not another completion campaign

The current public reader and task writer consumed these existing products:

| Original product | Selected extra structure | Current result |
| --- | --- | --- |
| Semion, rank 2 | General pointed unitary ribbon | `interpreted`, bosonic modular |
| C6, rank 6 | Pointed unitary super-modular | `interpreted`, fermion orbits / reduced S / squared twists |
| Transparent-boson C2, rank 2 | General pointed modular profile | `inapplicable`; complete category remains usable |
| A2, rank 7, maximum multiplicity 2 | Original exact Gram forms and twists | `interpreted`, bosonic modular |
| Affine, rank 11, maximum multiplicity 9 | Original weighted metric and supplied trivial twists | `inapplicable`; no modular prediction |

Each also reaches task input with interpretation omitted and with the computed
interpretation supplied, without recomputing it. All **66 selected original
files (4,137,056 bytes)** remain unchanged. Parent coherence is not rerun.
The two additional native metric/ribbon checks take 18.133 s and 14.664 s,
including public reading and two temporary task consumers; these are local
observations, not isolated performance benchmarks. Temporary tasks are removed.
The small probe and log remain in work unit
`theory-interpretation-scope-20261023-pUjgL3y4`, without another source checkout,
environment or permanent category copy.

The prior [matrix receiving](fullchain-matrix-interpretation-2026-10-01.md)
and [pointed fermionic receiving](pointed-fermionic-interpretation-2026-10-07.md)
retain their original qualifications. This new probe is not a new live-agent
study, numerical phase test or proof of autonomous construction selection.

## Theory contribution to the pointed-fermionic comparison

This is the mathematical handoff for #495; it does not change the comparer.
For the supported pointed unitary category with transparent center exactly
`{1,f}` and `theta(f)=-1`, write `B(a,b)=R(a,b)R(b,a)` and `q=rank/2`.
The existing checked output gives

```
S_reduced([a],[b]) = conjugate(B(a,b)) / sqrt(q)
t2([a])           = theta(a)^2
```

Transparency makes B constant on fermion orbits; balancing gives
`theta(f*a)=-theta(a)`. Thus these two quantities descend, but an unsquared
twist does not. The orbit quotient is data, not another verified category.
This uses the transparent-fermion and double-twist relations in
[Bruillard et al., Proposition 2.3, Section 2.5 and Section 3.1](https://arxiv.org/html/1603.09294v3).

For the producer's declared orientation, the full degenerate-category
normalization would be `conjugate(B)/sqrt(2*q)`: its representative submatrix
must be multiplied by `sqrt(2)` to obtain this reduced S. This relation is to
the super-modular parent, not to a separately supplied modular extension.
Reversing braiding conjugates reduced S and inverts t2. The exact C6 control
detects both the wrong normalization (representative-row squared norm 1/2)
and the wrong direction. Existing controls cover sVec, semion-times-sVec,
mirror C6, nontrivial F, changed representatives, gauges and Unicode labels.

For a physical observation, the consumer must justify the particular map it
uses: which measured subspace and anyon/orbit labels correspond, which cycles
and orientation were implemented, and which normalization or framing phases
the protocol retains. Spin/parity information is needed to the extent required
by that operation. These are scientific premises, not a mandatory bundle of
observables or a demand for complete spin-TQFT reconstruction.

For example, **conditional on** independently establishing a diagonal physical
twist action `u_a=exp(i*phi)*theta(a)` with an identified vacuum, the algebraic
ratio `(u_a/u_0)^2` removes that common framing phase and equals t2. This is a
conditional calculation, not permission to treat any raw overlap as a twist.
If one twist changes the spin sector, the maps between sectors must first be
identified; squaring a same-sized numerical matrix is not that identification.
No direction, phase, representative or normalization may be fitted to improve
agreement. Preserve unresolved correspondences and the original observations.

Matching reduced data is not a unique physical-phase certificate. The C6
control and its bosonic C3 factor share reduced S and squared twists; this is
not a pair of proved-distinct fermionic phases. The current bosonic comparer
still returns `prediction_unavailable` for fermionic scope, even with matching
numbers. Full spin state spaces, GSD/TEE predictions, charge response, modular
extensions and absolute chiral central charge remain outside this delivery.

## Acceptance and next owner

The pre-fix controls reproduce implicit interpretation at both API/CLI task
entries and silent loss of an explicit profile. Qualification of the correction:

- Three affected Python modules: 184 tests, 180 passed and 4 optional tests
  skipped, 70.602 s. This is not a full release-suite run.
- Explicit-scope and fermionic controls: 12 passed, 8.030 s, including the new
  exact normalization/direction negative control. These overlap the selection
  above and are not 12 additional distinct tests.
- Two configured native interpretation controls and nine operator controls
  pass. The ordinary NF/NFR matrix-method test initially fails two subcases at
  an unchanged macOS path assertion (`/var` versus `/private/var`), before the
  selected-profile check. The shared test now compares the resolved expected
  path, not lexical spelling. Its complete rerun passes in 74.444 s, including
  complete genuine-multiplicity proofs, adverse coherence and actual receiving.
  This fixes the test, not production path or proof validation.
- Bounded common development checks, source lifecycle (371 claim-scoped,
  240 live-core, one historical source) and 83 scientific-reference checks pass.
  No native kernel, interpretation formula or interpreted-data encoding changed.

The test totals are separate selections, not an additive coverage claim. Logs
and the small original-product probe are retained in the work unit named above;
ordinary temporary test/task outputs are disposed.

Theory delivers the explicit-scope code, exact producer/negative controls,
original-product receiving and these mathematical conventions. Full-chain owns
actual research selection and construction consequences (#336), the scoped
comparison implementation and real observation/report/proposer receiving (#495).
Numerical owns the independently reported measurement protocol and accuracy;
no numerical solver or target-informed planning change is requested here.

Before accepting this increment, run the actual category/task callers with
omitted, explicit and supplied interpretation. Existing archived tasks need no
migration. Compare only justified observables and keep category validity,
extra-structure applicability, physical compatibility and novelty separate.
Joint release and those issues' actual research acceptance remain open.
The [#336 implementation/receiving note](https://github.com/TanTsiChen/autoTQFT/issues/336#issuecomment-6358942028)
and [#495 mathematical handoff](https://github.com/TanTsiChen/autoTQFT/issues/495#issuecomment-6358942410)
record the sender's original local delivery boundary. Both issues remain open.

### Full-chain receiving and isolated publication candidate

Full-chain received only this delivered increment onto published main
`c30a1e3bec2db54be0fd08d19eeb62b4eb9bc44d`. The three production files and
four affected test files match the theory handoff exactly. The long-lived
theory branch, its unrelated work and original scientific products are unchanged.
The operating guide receives only its two relevant hunks; status, roadmap and
task records describe this candidate's scope.

On this publication candidate, the three affected interpretation/category/study
modules, the operator module and the complete matrix coefficient-splitting
method test run **195 tests: 193 pass and two optional MPS-dependency controls
skip**, in 420.064 s. Both configured native interpretation tests and the full
NF/NFR method/receiving test pass. The earlier six focused receiving controls
are included, not an additional coverage total. Static inspection of ten Python
files finds 77 named interpretation calls, all selecting or forwarding `profile`.

A temporary composition with [PR #498](https://github.com/TanTsiChen/autoTQFT/pull/498)
head `0349dc7affb87dfe50ad720ff59f30d34e84a20a`, including its #496 dependency,
passes 16 scoped controls: eleven fermion-comparison controls and five
explicit-profile/category-task controls. The latter overlap the main-based
selection. This verifies the affected connection without importing the separate
comparison/numerical delivery into the theory PR. The old bosonic comparer
retains its original nonprediction; #498 provides a separate physically scoped
consumer of supplied fermionic predictions.

These checks qualify the finite producer/task integration. Independent review
of the proposed publication head remains required before main merge. No new
live-agent study, numerical measurement, general category classification or
physical-phase acceptance follows from this receiving. #336 and #495 retain
their actual research, comparison and proposer-use obligations.
