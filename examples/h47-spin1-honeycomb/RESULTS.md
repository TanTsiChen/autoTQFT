# Numerical results and scientific interpretation

All evidence in this document is project-generated. No external expert data
are used. The retained reports are the detailed sources; `results.json` is a
small derived view, not a replacement for them.

## Low-energy spectrum and unrestricted charge competition

Let delta=E1-E0 be the low-pair splitting. Let Delta_n be the lowest neutral
energy outside that pair minus E1, and Delta_all the lowest energy outside
the pair over all physical charges minus E1. These are different quantities.

| Geometry | N | E0 | delta | Delta_n | Delta_all |
|---|---:|---:|---:|---:|---:|
| 4x3 cells | 6 | -0.552199503342 | 0.001399515 | 0.229824159 | 0.061076314 |
| Compact 12 cells | 6 | -0.561783387720 | 0.002103444 | 0.241799975 | 0.066395130 |
| 4x4 cells | 8 | -0.756737752784 | 0.006176307 | 0.236892255 | 0.063456507 |

Sources: [initial windows](evidence/01-initial/final_evidence_tables.json),
[initial charge selection](evidence/01-initial/torus43_global_field.json),
[compact spectrum](evidence/02-compact24/compact12_spectral_assessment.json),
[final 32-site charge table](evidence/03-charge32/charge_coverage_final_conditional.json).
The compact row above uses the directly measured competitor; its separate
allowance-adjusted lower estimate is 0.066395029992. The 32-site conditional
lower exterior estimate is 0.063456306630. Do not mix these with the raw gaps.

The 32-site lowest pair lies at momentum (0,0). The closest different-charge
state is in N=7, at energy -0.687104938780, with momenta (0,2),(2,0),(2,2).
All 16 momenta were covered through four symmetry classes. Independent starts
and enlarged critical windows support the selected low spectrum, with physical
residuals below 1e-8. The original report documents which higher-charge minima
are directly computed and which are excluded by bounds. The largest directly
treated N=10 basis has 743,063,056 configurations; translation blocks reduce
the largest represented problem to 46,443,940 dimensions.

This is an isolated quasi-degenerate low pair, not exactly equal finite-torus
energies. Its persistence across these geometries is positive evidence.
The splitting increases rather than decreases along the displayed sequence;
the two shapes and sizes are not a controlled extrapolation demonstrating
exponentially vanishing splitting. This qualification does not erase the
finite isolated-pair result.

## MES and the 24-site S estimate

The original analysis minimizes Renyi-2 entropy over the complex low-pair
span for physical winding cuts. It retains nonorthogonal minimum rays,
complex overlaps, alternate labels and conditional relative-spin branches.
The three-cut construction follows the oriented-cycle and phase assumptions
in [Zhang, Grover and Vishwanath, arXiv:1412.0677v2, Secs. III-IV](https://arxiv.org/html/1412.0677v2).
The repository calls the diagonal topological-twist matrix T; the cited paper
uses U for that generator. This is method context, not a measured T result.

For the original 4x3 torus, the first retained branch gives

```math
S_{24}=\begin{pmatrix}
0.717095406-0.008021952i & 0.693933370+0.007965913i\\
0.701942372+0.008057851i & -0.715089046-0.008001565i
\end{pmatrix}.
```

Compare with the theoretical semion benchmark
```math
S_{\mathrm{semion}}=\frac1{\sqrt2}
\begin{pmatrix}1&1\\1&-1\end{pmatrix}.
```
For this unchanged branch, the relative Frobenius distance from that benchmark
is 1.7613%, and the raw unitarity defect is 0.0199913.
The complex deviations and raw nonunitarity are retained. This package does
not replace S24 by an orthogonalized or fitted matrix. The original unflipped
branch is shown for readability; **all** retained branches and their raw
overlaps remain in [the original JSON](evidence/01-initial/entropy32_43/three_cut_branches.json).
`inspect_results.py` replays every branch directly from the three measured
overlap matrices, without wavefunctions or target fitting.

On the compact 24-site torus, the corresponding first branch is

```math
S_{24,\mathrm{compact}}\simeq\begin{pmatrix}
0.692572+0.045348i&0.707845-0.045240i\\
0.710733-0.044016i&-0.707652+0.088625i
\end{pmatrix}.
```

Its raw unitarity defect is about 0.05437, worse than the original 4x3 value
of about 0.02. The compact same-cut minimum-ray overlap is about 0.022021.
Thus the second geometry contributes useful robustness information, not
uniformly improved modular accuracy. Its
[raw branches](evidence/02-compact24/compact12_entropy/three_cut_branches.json)
and [narrow-cut alternatives](evidence/02-compact24/compact12_entropy/thin_three_cut_branches.json)
are retained.

The real semion S is shared by the opposite chirality. Neither S alone nor
conditional relative-spin branches near either sign of i settle chirality.
No full measured Dehn-twist T, common framing phase, thermal Hall response
or independent disk topological-entanglement constant is supplied here.

## Five physical cuts on 32 sites

The later fixed-size study uses the qualified 32-site ED pair, not the early
MPS approximations. It independently contracts five regions and repeats the
diagonal cut with an independently prepared pair. Entropies are in nats;
overlaps are magnitudes, not squared fidelities.

| Cut | Region sites | Winding | Global minimum S2 | Second local minimum S2 | Minimum-ray overlap |
|---|---:|---|---:|---:|---:|
| strip16 | 16 | (1,0) | 2.07462313 | 2.42555890 | 0.00424737 |
| strip8 | 8 | (1,0) | 2.04401331 | 2.38539705 | 0.00390075 |
| termination16 | 16 | (1,0) | 3.31454178 | 3.32192436 | 0.00795618 |
| diagonal16 | 16 | (1,1) | 4.75160403 | 4.77941525 | 0.10947663 |
| rotated16 | 16 | (-1,1) | 2.07462313 | 2.42555890 | 0.00424737 |

Sources: [literal cuts](evidence/04-cuts32/cut_definitions.json),
[entropy table](evidence/04-cuts32/cut_summary.tsv),
[complex cross-cut comparisons](evidence/04-cuts32/cross_cut_comparisons.json).

Changing strip width preserves the preferred rays with overlaps above 0.99999.
Changing microscopic termination nearly preserves their unordered pair but
reverses which is the global entropy minimum. The C3-rotated cut is a symmetry
control, not an independent width test. The raw strip16/diagonal16 overlap
magnitudes are approximately

```math
\begin{pmatrix}0.751719&0.716185\\0.657559&0.700091\end{pmatrix}.
```

These are informative finite cross-cut observations, not a completed modular
S matrix. The diagonal minimum rays have visible nonorthogonality; local
boundary effects are also measurable. Different winding cuts selecting
different bases is expected to be possible and is not itself a refutation.
Production used complex128 over all 49,721,892 N=8 configurations with no
Schmidt truncation. The independent diagonal repeat changes minimum S2 by
at most 7.65e-10; no new eigensolve was required for that study.

## Local diagnostics and less favorable results

The local tests include coherent projected density, bond and current matrices,
pair/density correlations and nematic responses. Nearly scalar density alone
was not taken as sufficient. From the original to compact 24-site geometry,
maximum bond/current scalar defects fall from 0.011705/0.013456 to
0.008842/0.008176. They remain finite. At 32 sites, density is nearly scalar
while projected bond defects of order 0.009 and coherent nematic amplitudes
of order 0.011 remain. These finite observables provide no clear conventional
ordered explanation of the entire evidence; they do not prove that all such
explanations are absent in the thermodynamic limit.

Early 32-site MPS preparations up to chi=1024 did not meet native sweep
stability. For example, the N=8 chi=1024 energy was -0.755743850 and variance
0.003750765. Those observations are retained in study 02, including their
preparation dependence. The later ED pair, charge coverage and measurements
in studies 03-04 supply the main 32-site result. The initial 18-site nine-state
band and altered-parameter controls likewise remain available as contextual
results, without being called topological ground spaces.

## Current assessment

GSD-like low-pair isolation, 24-site semion-like S, coherent local diagnostics
and the 32-site cut study together provide strong finite-size support for an
intrinsically topologically ordered regime compatible with Abelian U(1)2.
They support consuming H47 as a finite-size showcase. They do not support
claiming the original rank-three non-Abelian SU(2)2 target was realized.
The conclusion does not depend on external expert corroboration and does not
require starting another size-growth campaign.
