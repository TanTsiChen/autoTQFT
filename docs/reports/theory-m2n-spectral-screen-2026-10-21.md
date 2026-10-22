# Exact spectral screens before multiplicity-doubled near-group fitting

This bounded method qualification starts from local `1965ef84a`, receiving
main `78df19cad`. It answers a concrete gap in the retained C5+10 study:
which branches can be excluded before nonlinear fitting, and which numerical
failures must remain nonresults? It does not start a new search campaign.

## Result and its limit

All 18 original configurations and their 36 failed numerical fits are read
without modification. Their rotation-eigenspace dimensions agree with exact
arithmetic. The selected real C*-conjugation charts are distinct from the
producer's separate complexified experiment; the latter is **not** screened.

For the two retained C5 bicharacter representatives, the published boundary
alternatives give 96 reduced sign cases. Continuous parameters remain within
these cases; they are not 96 categories or equally expensive search regions.
Of these cases, 58 violate a necessary condition and 38 remain unresolved:

| Published case | Pairing exponent | Excluded | Not excluded |
| --- | ---: | ---: | ---: |
| I | 1 | 22 | 14 |
| I | 2 | 18 | 18 |
| II | 1 | 10 | 2 |
| II | 2 | 8 | 4 |

The reasons are 20 eigenspace-dimension failures, eight zero-evaluation-kernel
dimension failures, and 30 additional evaluation-norm failures. Four whole
configurations can be omitted: phases `(2,2)` for pairing 1 and `(0,0)` for
pairing 2, in each of Cases I and II. These four already fail the published
dimension conditions; the new norm calculation narrows subbranches of the
remaining configurations rather than excluding another whole chart.

This is a practical mathematical precondition, not a new classification
theorem. Passing it means only **not excluded**. The nonlinear Gram and cubic
equations remain unsolved for these C5+10 candidates. There is no new N/F or
N/F/R table, new-category result, unitarity proof for a new object, or claim
that C5+10 is an open or previously unclassified fusion rule. Nor is the
58/96 count an end-to-end speedup measurement.

## Mathematical basis

The assumptions and boundary alternatives are those of
[Izumi, Sections 10.2–10.3, Lemmas 10.4–10.12 and Remarks 10.6/10.13](https://arxiv.org/abs/1512.04288):
`m=2|G|`, trivial multiplicity characters and the specified C* conjugation.
Set `n=|G|`, `d=n+sqrt(n*n+n)` and `w=exp(2*pi*i/3)`. With

```
chi(g,h) = exp(2*pi*i*pairing*g*h/n),
a(g) = exp(2*pi*i*(-inverse(2)*pairing*g*g)/n),
R f(g) = conjugate(c*a(g))/sqrt(n) * sum_h chi(g,h)*f(h),
P_j = (I + w^(-j)*R + w^(-2j)*R^2)/3,
```

choose `c` so that `c^3*sum(a)/sqrt(n)=1`. The exact C5 choices here are
`c=exp(-pi*i/3)` for pairing 1 and `c=1` for pairing 2. Their spectra have
dimensions `(2,2,1)` and `(1,2,2)`. The exact evaluation weights are respectively

```
P_j(0,0) = ((1+1/sqrt(5))/3, (1+1/sqrt(5))/3, (1-2/sqrt(5))/3),
P_j(0,0) = ((1+2/sqrt(5))/3, (1-1/sqrt(5))/3, (1-1/sqrt(5))/3).
```

For an orthogonal projection, Cauchy–Schwarz gives
`|f(0)|^2 <= P_j(0,0)*||f||^2` for `f` in its range. A zero weight forces
zero evaluation. For Case I with phases `(p,q)`, the published Gram relations
give `sum_(j != -p-q) ||mu_j||^2 = 1/3`. For Case II with phase `p`, they give
`sum_(j != p) ||mu_j||^2 = 1/3-2/(3*d)`. Fourier inversion of the published
values of `mu(0), Rmu(0), R^2mu(0)` fixes the evaluations of these two components
independently of the free continuous boundary amplitude. Summing their
evaluation lower bounds therefore tests the entire indicated sign case,
not sampled amplitudes. The source checks these inversions and norm
coefficients symbolically for every phase pair.

All rotations, adjoints, projectors and ranks are checked over an exact
cyclotomic field. The chosen complex embedding is fixed explicitly, including
the positive square roots used for norms. Every nonzero inequality sign is
certified by rational intervals for radicals, using integer square bounds.
No floating-point residual, tolerance or numerical sign decides an exclusion;
failure to separate an interval from zero stops the audit without a result.
Equality is allowed, as the positive control requires.

## Positive, adverse and original-input controls

The [audit program](evidence/m2n-spectral-2026-10-21/audit.py) reconstructs the
known C3+6 representative of Izumi's Lemma 10.20 with `y=0` and
`x^2=sqrt(3)/24`. In its degree-eight exact field, all four boundary entries,
96 entries of the two Gram products, 192 selected original linear identities and
576 instances of the original cubic (8.24) pass. The spectral screen preserves
this solution at equality, including its absent third eigenspace. This is a
positive control of the method, not a fresh full-category export. The corrected
value `xi(0)=-(sqrt(3)-1)/2` follows the lemma's proof and is checked by these
equations; the displayed lemma contains a misplaced radical.

Four adverse controls reject a wrong rotation sector, a changed boundary
sign, nonzero evaluation in a zero-evaluation space, and an insufficient norm
budget. The 144 boundary/budget identity checks distinguish phase relabelling
from a mathematical exclusion. Original-input receiving checks the selected
assumptions, phases, dimensions and failed-fit results; it does not infer
nonexistence from those residuals or require rebuilding the old probes.

Run with the configured Python environment, which already contains SymPy:

```
python -B docs/reports/evidence/m2n-spectral-2026-10-21/audit.py
```

Optionally add `--original-results <retained-research-results>` to receive the
18 selected producer records. The standalone mathematical audit does not
depend on private paths or import the experimental producer. The complete
local call including original-record receiving took 4.48 s wall time and
81,395,712 bytes peak RSS. Its compact receipt is 38,911 bytes; source is
retained in Git and original receipts remain in owner work storage.
The final source shares one component-evaluation formula between its symbolic
derivation controls and the screen, rather than maintaining two copies. A fresh
replay agrees with the earlier qualification on every mathematical result and
original-record comparison; elapsed time is not an identity check.

## Closeout and next decision

This closes the finite screen qualification. A future experiment on these
charts should use the exact preconditions before a fit, with any retained
branches still subject to all original equations. It should first name the
incremental mathematical or method question and compare its expected value
with other constructive approaches; another seed sweep is not automatic.
No core interface, verifier, shared scheduler, agent goal or downstream
consumer was changed. This unit does not require a full-chain cutover.

The source remains claim-scoped, not an unconditional trusted pruning rule.
There is no new environment, copied checkout, expanded category table or
parallel agent. Superseded task-local outputs are removed; original scientific
materials are untouched. The common development gate, source lifecycle and
diff checks pass. This unit does not claim a full release gate or live-agent test.
