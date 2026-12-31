# Previously reported calculations for testset 1

This is evaluator information. Sizes below belong to the cited calculations,
not to our campaigns or an agent's required schedule. See the shared
[method and notation conventions](../README.md#published-methods-and-topological-evidence).

| Case | Reference method | Published size and bond dimension | Extracted or established data |
| --- | --- | --- | --- |
| 101: toric code | Analytic commuting-projector model | Arbitrary valid lattices; no paper-specific ED size or DMRG bond requirement. | Genus-dependent degeneracy and anyon statistics analytically established. This is an exact control, not a published finite-DMRG extraction benchmark. [Kitaev, Sections 1-2](https://arxiv.org/pdf/quant-ph/9707021). |
| 102: honeycomb HCB, filling 1/2 | ED | 2 x 4 x 4 = 32 sites, 8 bosons; 2 x 3 x 6 = 36 sites, 9 bosons. Bond dimension: not applicable. | Two-state manifold, MES; S and modular U (T convention) on the rotation-compatible 32-site torus. Torus Renyi-2 entropy contrast 0.849 / 0.693, compared with ln(2). [Zhu et al., Figs. 1-3, Table I and modular-transformation discussion](https://arxiv.org/pdf/1305.2255). |
| 103: honeycomb fermion, filling 1/3 | ED | 2 x 4 x 6 = 48 sites, 8 fermions. Bond dimension: not applicable. | Three-state manifold, MES and 3 x 3 S; torus entropy contrast 1.125 versus ln(3). No extracted T reported for this rectangle. [Same paper, Eq. (5), Table I](https://arxiv.org/pdf/1305.2255). |
| 104: checkerboard HCB, filling 1/4 | ED | 2 x 4 x 5 = 40 sites, 5 bosons. Bond dimension: not applicable. | Four-state manifold, gap, MES and 4 x 4 S. No separate T or TEE value reported for this case. [Same paper, supplemental Fig. 4 and MES-overlap calculation](https://arxiv.org/pdf/1305.2255). |
| 105: ordered gapped Ising | Project-defined conventional-order control | No simulation paper assigned; literature size and bond dimension: not applicable. | No positive intrinsic-topological-order target. Our evidence must distinguish symmetry breaking from topological degeneracy. |
| 106: disordered gapped Ising | Project-defined trivial-phase control | No simulation paper assigned; literature size and bond dimension: not applicable. | No positive intrinsic-topological-order target. Our evidence must support the conventional gapped phase. |

The entropy contrast in Zhu et al. is S_max - S_min for a torus bipartition
with two boundaries. Its ln(m) reference is not the single-boundary disk
constant ln(sqrt(m)). Preserve this distinction in numerical comparisons.
The paper's U contains the framing/central-charge phase as well as relative
topological spins; do not equate an arbitrary overlap matrix with T.

The [set catalog](README.md) separately records this project's qualification.
Published results are neither fresh project runs nor instructions to reproduce
the reference's largest system first.
