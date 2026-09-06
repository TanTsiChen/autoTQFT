# Audit of the number-sector reduction proposal

This dated method audit follows the [bounded hierarchy trials](2026-09-06-sos-hierarchy-increment.md)
at source `6a282ad2`. It examines a suggested explanation for certificate
repair loss, not a new SOS solve or lower bound. The scientific owner remains
the [SDP evidence contract](../design/sdp-ground-energy-evidence-candidate.md).
The four-model comparison still has two unmet targets.

An authorized external Claude Code request using model
`claude-fable-5-1[1m]`, with tools and hooks disabled, returned successfully in
127.522 seconds. Its bounded mathematical prompt contained the fixed model
parameters, recorded numerical outcomes and method constraints. Prompt and
response SHA-256 values are, respectively,
`f8bb86693d6e7111387d7f495a16e1350c6a9793614e8e9ce62094f882c72047` and
`77b8739d3be3ac6787cc8a35cf5c93ccb5bff3f2519319abed8f8ed8059682b2`.
The response is an untrusted proposal. It supplies no independent exact
verification or additional assurance for the retained certificates.

## Mathematical corrections

The useful proposal is to investigate the moment-matrix face forced by the
fixed-number constraint before paying for another large hierarchy. Several
statements in the proposed implementation require correction:

- Write C=Nhat-N0. For a state in the selected sector, **w C** annihilates
  the state for any w. **C w** need not do so for a charged w. For example,
  on one site at N0=0, with creation operator a-dagger,
  a C a-dagger = 1-n, whose value in the selected sector is one. Thus
  arbitrary expressions u-dagger C w are not sector-annihilating localizers.
  The order matters; commuting density words are a valid special case.
- A face reduction of a moment matrix does not automatically authorize
  imposing the same null space on the SOS Gram matrix. A compressed dual
  must lift its polynomial identity through sufficient declared annihilating
  localizers, including the cross terms that its lift introduces. Restricting
  the old Gram cone without that proof can weaken the relaxation. Adding
  physically valid localizers also requires distinguishing a stronger
  truncated relaxation from a proved equivalent representation.
- The twelve-site density increment adds 220 ZZZ words, not 66. The count 66
  refers to new pair-density multiples of C, in addition to the 13 lower
  degree multiples.
- The earlier Heisenberg numerical objective and incumbent certificate come
  from different trials. Their difference is not a measured repair loss.
  The plaquette run entered the general solver call before its CPU limit;
  the buffered log does not resolve which native phase exhausted the budget.
- Numerical objective monotonicity and an order-of-magnitude repair gain
  cannot be promised for finite, incompletely converged solver runs. The
  review's runtime and gain predictions have not been established.

## Exact density relations

For a counted n-site hard-core system put c=2C=(n-2N0)I-sum_i Z_i.
For a subset S let Z_S be the product of its distinct-site Z operators.
Each c Z_S is an exact polynomial in the density basis whenever all its
words are present. Since Z_S is a commuting Hermitian unitary,
(c Z_S)-dagger(c Z_S)=c^2. The existing C and C Z_i constraints express
C^2 exactly. Accordingly, in the ordinary neutral moment block, every
available c Z_S has zero quadratic form; positivity forces its entire
moment column to vanish. This conclusion does not use sector-state
enumeration, a numerical eigenvector, or an ED energy.

Sparse Gaussian elimination over rational numbers on the complete selected
rows gives the following ranks. Rows are indexed by all subsets with
|S|<d and have coefficient n-2N0 at S and coefficient -1 at every S xor {i}.
No row sampling or numerical rank threshold is used for these counts.

| n / N0 / density degree d | Rows | Exact rank |
|---|---:|---:|
| 12 / 3 / 2 | 13 | 13 |
| 12 / 3 / 3 | 79 | 79 |
| 9 / 4 / 2 | 10 | 10 |

The bounded exact control checks every selected polynomial product and every
square identity through the generic Pauli algebra, all three rational ranks,
and the one-site charged-order counterexample. All checks pass. Its script
and log SHA-256 values are
`1139e88295b2ffb6ac6dd3f712eb786b0177c6a9014d988d7309546002cb2805` and
`b92864365738bb6b2f02273a6c657cd5045ed8c6fa7dfe30764199e3e2182428`.

The 431-dimensional neutral block of the completed honeycomb certificate
therefore contains the 79-dimensional density-number subspace K. This is
not a classification of every charged relation or of the complete minimal
face. Nor does it prove that these directions dominate numerical repair.

## Retained-certificate diagnostic

The diagnostic reopens and hashes the exact 851-word problem, certificate
and receipt listed in the hierarchy report. It reconstructs the same
Hamiltonian and number sector. It converts the retained Gram matrices to
floating point, constructs the density relations from the declared basis,
and computes an orthonormal complement P to K using a numerical SVD.
The numerical null-space dimension agrees with the independent rational
rank above. These eigenvalue computations are diagnostics, not exact PSD
acceptance checks; the complete certificate already passed exact replay.

For the neutral block G, the least eigenvalues are:

| Matrix | Numerical least eigenvalue |
|---|---:|
| G | 0.00006755651728137686 |
| P-dagger G P | 0.00006755676189322475 |

Their difference is approximately `2.4461e-10`. The squared projection of
the least eigenvector onto K is approximately `5.93e-11`. No pure-density
number relations occur in the four charged blocks selected by this probe.
This does not exclude other charged or mixed relations.

The retained repair added a scalar diagonal shift within each charge block,
which preserves its eigenspaces. Thus this comparison also locates the
neutral block's least eigenspace before that shift. It does **not** inspect
the original numerical proposal before affine correction, which was not
retained. Nor is it the review's proposed total-negative-eigenvalue-mass
diagnostic. The measured near-equality directly tests whether changing
only the density-null directions can materially raise the smallest
eigenvalue of the already corrected neutral Gram block: it does not here.
Eliminating these 79 directions alone therefore has no demonstrated large
repair benefit for this certificate. A newly solved reduced problem could
still behave differently and would require a separate controlled experiment.

The final diagnostic script and log SHA-256 values are
`6621e9e62ac69b6fb00df1d876f4d2a8b6db6242cf15c5015f60aaed65de1edd` and
`082aa9107c64141c5c4ec2016647b99a7686ec660edb71c8eff35a38e9eab307`.
No cone or equation has been removed from the maintained solver on the
basis of this review, and no expensive solver repetition was launched.
The review payload, response, final audit scripts and final logs are retained
under the persistent diagnostic basename
`sos-number-null-audit-6a282ad2-20260906`, with a byte/hash manifest.
