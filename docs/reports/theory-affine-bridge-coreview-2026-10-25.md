# Fixed affine category bridge: theory co-review

Scope: the concrete B1/B2 request in [issue #336](https://github.com/TanTsiChen/autoTQFT/issues/336#issuecomment-6386818719).
The existing complete check and original construction inquiry are described in
[the original delivery](https://github.com/TanTsiChen/autoTQFT/issues/336#issuecomment-6362504170).
This is a scientific receiving report, not a new production identity tool,
category construction, physical interpretation default or release verdict.

## Conclusion

Accept the fixed-presentation bridge, with the stated complex embedding and
supplied positive weighted structure:

\[
\mathcal C\simeq_{\text{unitary symmetric tensor}}
\operatorname{Rep}(\mathbb F_{11}\rtimes C_{10}),
\]

where the generator of the second factor acts by multiplication by two.
The complete finite witness and its categorical sufficiency argument support
this conclusion. No actionable mathematical defect was found in that scope.
The earlier 162-F/91-R author diagnostic alone was insufficient; this review
qualifies the later complete check, not that smaller diagnostic retroactively.

Consequently the specified electric inclusion and the braided equivalence
\(Z(\mathcal C_{\mathrm{fus}})\simeq\operatorname{Rep}(D(G))\) may be used with
these premises. Neither identifies the original symmetric category with its
modular double. No lattice Hamiltonian, field deformation, spectral gap or
physical phase is qualified here. Full-chain receiving and the effect on the
original inquiry remain with the full-chain owner; #336 stays open.

## Exact subject and original evidence

| Material | Original SHA-256 | Scope |
| --- | --- | --- |
| Complete presentation | `919b4a21d9f894ee5ee5e1a18efa46eb336e601efc234f5ef2d0ad4fc886b5c5` | Rank 11, maximum multiplicity 9; 131 nonzero N rows, 12,520 stored F and 190 stored R coordinates |
| Weighted metric | `9a125a93e2d76dbf09d7595a93f071d10c744a4832bc12998e7052c21be84114` | All 131 fusion-space Gram blocks |
| Bridge author note | `7afe5ccc8bd11688de0a76dcbba0aa9a404cead7ed7394a0c7c7a6efdc0cc264` | Explicit modules, splitting maps, B1/B2 and conditional electric/center relation |
| Complete check report | `b80e98de37cd7e5a10b2aa90ff06e455d133d7b5cabc2afd20379127215a5604` | Generated check qualified by this co-review only for this subject |
| Direct contraction checker | `dd151964e29417b0124a42803e2db2b195a1ffb2ea36625fdcf7cee2f948a174` | Original `calculations/0002/code.txt`; reviewed in full and rerun |

The current public reader reopened the original complete category proof and
matched its exported presentation byte-for-byte to the check subject. The
original report reader reopened all 54 selected resources. Existing category
coherence and weighted metric-isometry evidence were reused, not recomputed.
The original proof, metric, report, and export fields remain unchanged. In
particular, the historical `identity_status=not_computed` is not rewritten;
this separately bound co-review is the new scientific conclusion.

## Programmatic receiving

The reviewed checker uses sparse projections and splittings over one exact
cyclotomic field. It enumerates every admitted coordinate, retains all output
columns and off-diagonal entries, and distinguishes missing nonunit coordinates
from zeros. Review found no sampling, multiplicity truncation, source-program
execution or identity inference from the fusion ring.

Fresh replay reproduced the retained comparisons and coverage exactly:

- 12,520 stored F coordinates and 601 implicit-unit coordinates, over 1,641
  blocks; 112,220 full input columns / 1,103,210 matrix entries.
- 190 stored R coordinates and 21 implicit-unit coordinates, over 131 blocks;
  1,120 full input columns / 10,210 matrix entries.
- All generator covariance tests, 2,200 projection-splitting columns,
  400 completeness columns and 40 strict-unit columns passed.
- The separate closed-form calculation matched all its 9,182 selected F/R
  entries. This diversifies the calculation; it is not an independent general
  verifier or a replacement for the complete contraction.
- All ten internal controls had their recorded expected outcomes, including
  deliberate failures; the missing-coordinate diagnostic stayed unresolved.
  A separately mutated actual input, changing one originally zero F coordinate
  outside the earlier author's selected blocks to one, produced exactly the
  intended B1 mismatch.

Additional co-review calculations used SymPy's exact algebraic field, not the
checker's field multiplication: all 16 power-basis products agreed; exact
radical sign comparisons established the indexed-root order for all four
occurring polynomials. Independently constructed splitting columns matched
the displayed maps. Their 12,100 Hilbert-Gram entries and 12,100 projection/
adjoint entries passed, covering all 400 columns and all nine multiplicity
channels. No floating tolerance is used.

The finite replay and supplemental calculations took 4.411 seconds after
original-product receiving. This is a local observation, not a speedup claim
or an admission budget. Disposable input staging and expanded replay outputs
were removed automatically. The receiving script and compact receipt are
retained outside the source checkout; the local handoff identifies them.
No frozen source checkout, native proof rerun or maintained core change was
needed. Receiving used development source `2eb98b4d6`; original producing
source and records keep their original identities.

The common development gate, lifecycle inventory, task ledger and diff checks
also pass. An initial gate attempt selected an incomplete local Python
environment without SciPy; rerunning in the existing qualified environment
passed without a dependency or source change. These repository checks are
separate from the mathematical receiving above.

## Mathematical sufficiency

**Modules and coverage.** The order-ten orbit of two in \(\mathbb F_{11}^*\)
gives the stated semidirect product. The ten one-dimensional characters are
distinct. On the ten-dimensional module, the translation generator has
distinct eigenlines and the other generator permutes them transitively;
therefore the module is irreducible. The squared dimensions sum to 110, the
group order, so this is the complete irreducible list over \(\mathbb C\).
This supplies full faithfulness and essential surjectivity after extending
the simple-object assignment linearly to direct sums.

**Tensor and braiding compatibility.** Covariant complete splittings give
invertible tensorators, with the inverse selected according to tensorator
direction. The checked equalities \(P_LS_R=F_{\rm stored}\) and
\(P_{ab}\,\mathrm{flip}\,S_{ba}=R_{\rm stored}\), including units, are precisely
the monoidal and braided compatibility equations in the supplied convention.
They hold on full representation spaces, not sampled matrix elements. Their
extension to arbitrary sums and morphisms is by linearity and naturality.

**Unitary structure.** In every character channel of \(\rho\otimes\rho\),
the splitting has squared norm \(1/10\); all ratio-channel splittings have norm
one and orthogonal support. These are the supplied Gram factors. For tree maps
\(S_L,S_R\), completeness gives \(S_L F_{\rm stored}=S_R\). With
\(U_L=S_LG_L^{-1/2}\) and \(U_R=S_RG_R^{-1/2}\),

\[
U_L^\dagger U_R=G_L^{1/2}F_{\rm stored}G_R^{-1/2}.
\]

The analogous R identity has the same ordering. Thus B2 has the correct
normalization direction. Raw F is not an ordinary Euclidean-unitary matrix;
normalizing the splitting basis does not edit the original presentation.
This qualifies the fixed compatible unitary structure, not an unspecified
previous ribbon/pivotal convention.

These are the ordinary monoidal/braided equivalence requirements, not a new
criterion: see Etingof--Gelaki--Nikshych--Ostrik, *Tensor Categories*,
[Definitions 2.4.1/2.4.5 and 8.1.7](https://math.mit.edu/~etingof/egnobookfinal.pdf).
The exact supplied-coordinate checks above are specific to this co-review.

## Electric and center consequences; receiving boundary

The Hopf quotient \(D(G)\to\mathbb CG\),
\(\delta_g h\mapsto\delta_{g,e}h\), gives the fully faithful tensor inflation
into identity-flux representations. The quantum-double braiding restricts there to
the ordinary symmetric representation braiding; transparency inside that
subcategory does not imply transparency to other flux sectors.

Transport of half-braidings along the established tensor equivalence gives
the center relation. The finite-group double theorem used here is standard;
see [EGNO, Proposition 7.14.6, Proposition 8.3.8 and Example 8.5.6](https://math.mit.edu/~etingof/egnobookfinal.pdf).
Use one consistent half-braiding/double convention when instantiating that
relation. No center was enumerated, and no equality
\(Z(\mathcal C_{\mathrm{fus}})=\mathcal C\boxtimes\mathcal C^{\rm rev}\)
is asserted. The respective global dimensions are 110 and 12,100; those are
category dimensions, not entropy or phase predictions.

Theory's selected B1/B2 co-review is complete. Full-chain should receive this
new scoped finding with the original bound materials, reconcile the formerly
conditional bridge in the original research context, and decide whether it
changes the next construction question. No automatic study dispatch, model
retargeting, general identity admission, new category or release completion
follows. Subsequent field/gap/realization questions remain separate.
