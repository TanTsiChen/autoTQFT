# Round 7, thread B: manifold invariants

This directory contains a card search about closed oriented 3-manifolds and mapping
class group representations. `inputs/` is read-only. `CARDS.md` is the research
ledger; `FLAGSHIP.tex` will record the qualification decision. Neither a finite
test nor a failed counterexample search establishes a conjecture's novelty.

## Conventions

For a unitary modular category C, D is the positive total quantum dimension
sqrt(sum_i d_i^2). The connected normalization is Z(S^3)=1/D,
Z(S^2 x S^1)=1, and Z(T^3)=rank(C). In particular the first of the background
identities in the brief needs this correction. For C=Z(Vec_G), D=|G| and
Z(M)=|Hom(pi_1(M),G)|/|G|. Set W(M)=D Z(M); in untwisted DW this is the raw
homomorphism count. Anomaly phases are irrelevant only for explicitly absolute
value statements; mapping-torus traces require a fixed compatible lift.

Rep(G) and (Vec_G)^H generally are not modular. Their closed-manifold laboratory
is the Turaev-Viro theory, equivalently the RT theory of their Drinfeld centers.
No RT invariant will be assigned to a bare N-only ring.

## Reproduction

All scripts and validation run in the required environment:

```bash
source ~/miniforge3/etc/profile.d/conda.sh && conda activate instrMCPdev
python scripts/manifold_corpus.py
python scripts/verify_artifacts.py
```

The exact run writes the group corpus, individual counterexamples, high-power
formulas, coverage declarations, and validation status to `results/`. It also
hashes the read-only inputs and extracts the previous cards' complete guess
formulations into a duplicate-screening index. Group records are named
presentations, not an isomorphism-deduplicated census.

For the targeted literature retrieval (requires network access):

```bash
source ~/miniforge3/etc/profile.d/conda.sh && conda activate instrMCPdev
python scripts/literature_check.py
```

No survivor qualified. All 17 card verdicts are exact category-level
refutations. The ledger reports where an all-group positive calculation is
limited to untwisted DW, and where a twisted double or Ising already fails.
The strongest high-power obstruction holds at fixed manifold RP3 and fixed
condensate dimension 2. A second explicit family has positive Seifert TV
invariants tending to zero at fixed SU(2)_2. No comprehensive sporadic/exotic
category audit was performed after these candidates were refuted.

`results/cards.json` binds every verdict to its computed witness.
`results/validation.json` records the mathematical checks;
`results/artifact_validation.json` records artifact consistency, the unchanged
26-file input manifest, and static TeX checks. `FLAGSHIP.tex` has not been
compiled to PDF: the local MiKTeX executable stalled without output and was
interrupted. No PDF rendering or layout verification is claimed.
