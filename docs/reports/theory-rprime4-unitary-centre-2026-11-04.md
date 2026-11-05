# A unitary categorification of Rprime(4) and its topological descendants

Dated research report, 4 November 2026. Repository import base:
`38ff80aa6`. This report preserves author-directed manuscript research and its
standalone exact certificate. It does not adopt a new maintained verifier,
admit database objects, or claim independent specialist review.

## Result and relation to the earlier construction

The earlier [rank-twelve research packet](theory-rank12-extension-2026-10-16.txt)
already contains complete rank-six fusion-category data for the known ring
$R'(4)$, also named `R6_4_155`. Its original embedding is nonunitarizable.
The present construction takes the Galois conjugate $w\mapsto w^5$ over
$\mathbb Q(w)$, $w=\exp(\pi i/12)$, and supplies compatible positive Gram
matrices for all fusion spaces. Complete coherence, duality and positive
metric checks establish a **unitary fusion category $\mathcal C_+$** with
this fusion ring. Galois conjugation alone would not establish unitarity.

The [full certificate](evidence/rprime4-topological-2026-11-04/certificate.md)
then constructs and characterizes its centre and distinguished sectors:

| Object | Rank | Certified result |
|---|---:|---|
| $\mathcal C_+$ | 6 | Complete unitary fusion category, with maximum fusion multiplicity 4 |
| $Z(\mathcal C_+)$ | 52 | UMTC, with FP dimension $9792+6912\sqrt2$ |
| $\mathcal B$ | 26 | Prime UMTC in $Z(\mathcal C_+)\simeq\mathrm{Semion}\boxtimes\mathcal B$ |
| $\mathcal F=\langle h\rangle'_{\mathcal B}$ | 16 | Non-split unitary super-modular category, with specified minimal modular extension $\mathcal B$ |

Here $h$ is the explicitly identified order-two invertible object with twist
$-1$. The fermionic result retains the actual inclusion
$\mathcal F\subset\mathcal B$ and the spin modular pair $(\mathcal B,h)$.
The rank-six category itself admits no braiding; its centre supplies the
braided theory. The parent proof, the no-braiding argument and the hypotheses
of each centre/centralizer theorem are given in the certificate.

The [later October receiving correction](theory-rprime4-receiving-2026-10-21.txt)
concerns another complete presentation of the same ring. This work does not
identify that presentation with the original parent by a gauge transformation
or settle their tensor equivalence. It extends the specifically bound original
parent rather than counting the known fusion ring again as a new discovery.

## Exact evidence and replay

The imported [manifest](evidence/rprime4-topological-2026-11-04/manifest.json)
and every file it binds are unchanged from the completed manuscript certificate.
The manifest SHA-256 is
`7dfe8e437dc86fb19f78b5c919a0dec44870eb1bc11e6a651f04a1572eec8623`.
The uncompressed complete unitary category payload has SHA-256
`2abe16a8a182645005751102a91cf821dc026bb687b1f9da86bc2003edea4abc`.
The [provenance](evidence/rprime4-topological-2026-11-04/provenance.json)
retains the original research paths as historical identifiers; they are not
runtime dependencies.

The standalone Python implementation checks:

- all 2,738,304 pentagon coordinates, complete fusion and associator domains,
  twelve snake identities, and 400 associator isometries against positive forms;
- four central invertible lifts, the tube-algebra centre kernel and a
  complementary rank minor, followed by all 52 primitive centre objects;
- restrictions, dimensions, twists, the full 52-by-52 modular $S$ matrix,
  140,608 fusion coefficients and the forgetful multiplication identities;
- the complete four-element fusion-subcategory lattice of $\mathcal B$,
  centralizers, primeness and non-splitness; and
- comparison with the pinned external rank-26 candidate, only after the
  centre calculation has passed.

Sixteen adverse controls cover the parent and derived witnesses. A saved
positive receipt is never an input to acceptance. The categorical theorems
listed with their hypotheses in certificate Section 9 remain mathematical
dependencies; this is not Lean formalization. The Python and earlier Julia
implementations share FLINT, so their arithmetic backends are not independent.

From the repository root, using Python 3.12 or later with the pinned
`python-flint==0.9.0` dependency installed:

```sh
python -O docs/reports/evidence/rprime4-topological-2026-11-04/verify.py \
  --negative-controls --output /tmp/rprime4-replay.json
```

The [original replay](evidence/rprime4-topological-2026-11-04/verification.json)
and [original extraction check](evidence/rprime4-topological-2026-11-04/original-portability.json)
are preserved. The [branch replay](evidence/rprime4-topological-2026-11-04/branch-replay.json)
records a fresh execution from this imported location, with optimization
enabled and all adverse controls. Its scientific fields agree with the
original receipt. Timing and memory measurements are observations, not
acceptance thresholds. This replay took 98.327 seconds with a largest measured
process resident set of 189,939,712 bytes. Only the frozen certificate, its inputs and
python-flint are needed; the draft workspace, Julia and network are not.

## Prior results and claim boundary

The [separate comparison report](theory-rprime4-palcoux-comparison-2026-11-04.md)
documents the relationship with the `grothendieck-ring-classification`
repository at `d3fd129542428bd174d39f02b4b0862b396851ff`. That repository
already reconstructs the same candidate rank-26 modular data and records
the subcategory ranks $1,2,16,26$, conditionally on categorification.
Our contribution is the actual unitary categorification and realization
of these data and structures. This is not priority for the ring, modular
table or conditional subcategory list. Equality of $S,T,N$ also does not
establish uniqueness or braided equivalence of categorifications.

The full derived $F,R$ tables for the centre and its sectors have not been
exported. Their existence follows from the checked UFC and applicable
construction theorems; these are not complete-NFR database admissions through
the maintained category interface. No spin-surface state-space implementation,
microscopic Hamiltonian or numerical phase realization is delivered here.
The closed-three-manifold spin refinement invoked in certificate Section 7
is not presented as a proof of a full spin-cobordism TQFT functor.

These calculations are author-directed follow-up research. They should not
be attributed retrospectively to the earlier agent campaign. Broad novelty,
uniqueness, Morita comparisons and specialist review retain the boundaries
stated in the certificate and comparison report. The imported programs are
claim-scoped research replay code, not replacements for the maintained core.
