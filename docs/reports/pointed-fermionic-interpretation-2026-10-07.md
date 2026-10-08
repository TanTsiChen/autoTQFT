# Bounded pointed fermionic interpretation and receiving supplement

Producer qualification: 2026-10-07. Receiver qualification: 2026-10-08, recorded
below. The extension is a separate change based on PR #157 at `308a2eb30`;
independent PR review remains pending. This is not a replacement of the already fixed
[reconstruction delivery](theory-p1r-owner-handoff-2026-09-30.md#receiver-probe-recheck-and-fixed-source-tail--2026-10-07).

## Decision and scientific boundary

The cross-session fermionic-gap review identifies a real physical-interpretation
gap, not a failure to verify ordinary nonmodular categories. Before this change,
complete sVec and pointed Z6 N/F/R already proved and reopened through the
ordinary category record/public reader. The bosonic interpreter correctly
declined their nontrivial transparent centers. Removing that check would be
wrong; adding a scoped optional mathematical operation is sufficient here.

The research package is not limited to UMTCs. Complete ordinary NF/NFR,
conditional physical interpretation and numerical realization are distinct.
This increment covers **pointed unitary super-modular categories in the
supplied scalar gauge**. It does not qualify genuine graded-morphism
superfusion coherence, arbitrary nonpointed fermionic interpretations or a
complete spin TQFT. Existing high-rank/genuine-multiplicity category verification
is unchanged. A known-case mathematical control is not a new category or a
successful unknown-phase research campaign.

Two qualifications to the independent review are important:

- sVec is a useful positive mathematical control, not evidence by itself of
  nontrivial fractionalized topological order in a lattice.
- The specified strict Z6 presentation splits as sVec times the specified
  Z3 braided category: `label(x,e)=2*x+3*e mod 6` preserves fusion and R,
  and both associators are strict. Its reduced S **and squared twists** equal
  the Z3 control's corresponding data. The tests check these equalities
  exactly. Do not advertise T-squared as separating these particular controls
  or infer an invertible/spin sector, absolute central charge or charge response.

The full cross-session observation/candidate/comparison loop remains valuable,
but its ownership and qualification are separate. Its numerical evidence is
not made conclusive merely by accepting a new theoretical output type.

## Implementation and inputs

Production changes are confined to
[`verification/tqft.py`](../../prototype/autotqft/verification/tqft.py):
`FERMIONIC_POINTED_PROFILE = "pointed-unitary-super-modular@v1"`.
The existing `derive_pointed` owner shares the complete representation,
finite-abelian fusion, exact scalar conversion, identity-metric unitarity,
positive pointed ribbon, balancing, dual-twist and full-center checks.
Only the subsequent fermion-orbit derivation is new. No second verifier,
record format, construction menu, service, hash lock or DSH dependency is added.

Direct mathematics takes complete coherent N/F/R, with category verification
an explicit prerequisite; it does not prove coherence again. The existing
`interpret_retained_category` / `interpret_category_input` consumer joins
the operation to a checked original proof. The existing prepared-task path
forwards the same exact output. Neither this operation nor a successful
consumer binding grants validity to an arbitrary unverified input dictionary.

Required extra premises: all simple objects are invertible; the supplied
F/R coefficients are exactly unitary; the whole transparent center contains
exactly the unit and a fermion `f`; `f*f=1` and `theta(f)=-1`.
The free pairing and opposite twists are checked. Unsupported representation,
failed profile premises and operational noncompletion retain separate
nonprediction meanings, without rewriting the category proof.

## Output and consumer obligations

The scope is `fermionic_super_modular`, with `spin_TQFT: not_specified`.
Full labels, duals, dimensions, twists, center, local fermion and pairs remain
explicit. Representatives follow input order with the vacuum pair first;
they are not a new canonical labeling or a claim of category equivalence.

For `q=rank/2`, the separate `derived_data.reduced` block gives quotient
fusion/duals, normalization `sqrt(q)`, reduced
`S([a],[b])=conjugate(R(a,b)R(b,a))/sqrt(q)` and
`twist_squares([a])=theta(a)^2`. Exact checks establish representative
independence, S unitarity and S-squared charge conjugation. The descended
bicharacter and orthogonality prove all quotient Verlinde coefficients in
cubic work; tests independently contract the full quartic sums. These are
orbit data, not a separately verified quotient category. Full and reduced
dimensions must not silently become an entropy prediction.

The source/convention bridge is recorded at
[Bruillard et al.](../SCIENTIFIC_REFERENCES.md#bruillard_et_al_super_modulararxiv_1603_09294v3)
and at its code use. No modular extension or additional spin sectors are assumed.
The output deliberately contains no bosonic topological-T, ground-space,
TEE or central-charge prediction. The existing comparison returns
`prediction_unavailable`, rather than pretending its bosonic formula applies.

Full-chain receiving should:

1. Read an actual original complete category and forward the derived output,
   preserving exact values, full-object/orbit correspondence and nonpredictions.
2. Keep the fermionic scope separate from bosonic modular predictions.
   Implement a comparison only for observations whose cycles, normalization,
   orientation, framing and spin/parity conventions are independently established.
3. Preserve all compatible candidates and the equal-S/equal-squared-twist
   control; a match is not unique phase identity or lattice realization.
4. Record the actual accepting source and consumer scope. Sender tests are not
   receiver acceptance. Numerical methods owns measurements and convention
   qualification; this packet requests no ED rerun or target exposure to a blind role.

## Producer qualification (2026-10-07)

The dedicated seven-test group passes on sVec, Z6 and its conjugate, and a
nontrivial-associator semion-times-sVec control. Each positive presentation is
also submitted to complete N/F/R verification. Adverse controls include a
transparent boson, a larger center, a modular category with no local fermion,
a toric-code fermionic excitation that is not transparent, nonunitary R,
missing coordinates and exact-arithmetic operational failure.

Metamorphic controls change gauge, label order and Unicode labels, move the
unit, and add explicit zero fusion rows. Independent contractions check every
quotient fusion coefficient and all representative choices. Observer failure
does not change the result. A cold child imports/uses the mathematics while
research, DSH and consumer modules are forbidden.

The actual proof-retention/public-read/prepared-task control retains exact
category and interpretation values, reopens the original proof unchanged and
forbids backend launches during receiving. Existing modular/GSD/TEE comparisons
return nonpredictions for this profile.

All **46 interpretation tests passed in 108.999 s**, including existing scalar,
non-self-dual, genuine-multiplicity native, deadline and witness-intake controls.
The later extra split-factor assertions change tests only; their rerun and
the broader consumer qualification are recorded below.

The first wider consumer run had **105 passes and one failure** in 51.854 s:
an old directory-content assertion omitted the existing optional
`CATEGORY.json.id` lookup hint. The same failure reproduces in 1.661 s with
the pre-increment mathematical module loaded in isolation. It is not a
fermionic-mathematics regression. The test now recognizes the optional hint
and additionally exports a cold standalone original proof with neither hint
nor construction supplement. No production reader, proof requirement or hash
mechanism is changed. This test correction is distinct from the new profile.

After that correction and the split-factor assertions, all **113 tests passed
in 55.599 s**: the seven fermionic tests plus all 106 category-input, handoff
and reference-study tests. Together with the interpretation run this covers
**152 distinct tests**; seven occur in both runs. Scientific-reference and
diff-format checks pass. This does not replace independent scientific review.
The final observation-only adjustment closes the existing ribbon/modular stage
with explicit fermion-orbit counts instead of an unmatched new stage name;
all seven affected tests pass again in 4.545 s, including paired progress
events and failed-observer invariance. It changes no mathematical output.

Reproduce in the configured theory environment:

```sh
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -B -m unittest -q \
  autotqft.realization.tqft_interpretation_test \
  autotqft.realization.category_input_test \
  autotqft.realization.category_handoff_test \
  autotqft.realization.reference_study_test
python3 scripts/scientific_reference_check.py
git diff --check
```

The producer qualification did not run the ordinary full gate or claim
independent review, a live-model study, remote publication or complete
fermionic-classification qualification. The previous full gate remains
evidence for its previous fixed source only.
Tests use disposable temporary records and the existing environment; no new
frozen checkout, persistent category DB or running research task is created.

## Original source and handoff boundary (2026-10-07)

The producer delivered this optional change from the theory owner working tree, based at
`f741ec12c` with existing reconstruction changes; HEAD alone does not identify
that working source. The executable change is `verification/tqft.py`, qualified
by `realization/tqft_interpretation_test.py`; the separate old-fixture correction
is in `realization/category_input_test.py`. Scope/reference/status documents
and this receiving supplement accompany them. The consumer adapter itself,
full-chain comparison and numerical implementation are unchanged.

The previously frozen reconstruction source and its receiving tail remain
unchanged. The extension was not part of that delivery. Its separate receiver
source and qualification follow.

## Receiver qualification and separate publication (2026-10-08)

The isolated branch `feature/pointed-fermionic-interpretation-20261008` starts
from PR #157's published `308a2eb30`. Its production change is confined to
`verification/tqft.py`, with the interpretation tests, scientific reference,
input-contract explanation and this report. The old consumer-fixture correction
is already in the base and is not resubmitted. Later research, historical
disposition planning and unrelated reconstruction changes are excluded.

All **152 interpretation and consumer tests passed in 174.522 s** with native
category verification enabled. This includes the actual retained-proof to
prepared lattice task and unavailable bosonic-prediction controls described
above; no numerical solve or live LLM was required for this mathematical change.

An additional independently constructed C10 presentation passed complete N/F/R
verification and public retained-category interpretation with reversed labels
and the vacuum last. Exact Fourier calculations agreed with all **25 reduced
S entries, five squared twists and 125 quotient Verlinde coefficients**.
The original retained proof bytes were unchanged and the result explicitly
left spin TQFT unspecified. Six existing V4/C4 interpretations across the
original profiles were also compared with the unmodified PR #157 module;
all outputs were unchanged. This is an independent mathematical control run
by the receiver, not an independent PR review or an additional phase claim.

This PR depends on the category core in #157 but has separate review and merge
decisions. Accepting the extension does not complete general fermionic
classification, physical observation matching or full-chain reconstruction.
