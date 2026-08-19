# Honeycomb Hard-Core-Boson Candidate Topology

This file is downstream interpretation context. It must not be read during
Hamiltonian construction, state or sector discovery, subspace selection,
optimizer initialization, vacuum/chirality selection, or raw artifact
generation. Numerical evidence may disagree with the candidates.

## Candidate class

The reference parameter region has a candidate rank-two chiral topological
order of \(SU(2)_1\), or semion type. Its candidate anyons are \(1\) and
\(a\), with

\[
a\times a=1,
\qquad d_1=d_a=1,
\qquad \mathcal D=\sqrt2.
\]

A candidate torus ground-space dimension is two. The candidate Modular-S gauge
class has representative

\[
S=\frac1{\sqrt2}
\begin{pmatrix}
1&1\\
1&-1
\end{pmatrix}.
\]

After a vacuum label is independently identified and a mapping-class
realization is validated, the two conjugate candidate relative spins are
\(\theta_a=+i\) and \(\theta_a=-i\). They correspond to opposite chirality
conventions. Reversing every canonical NNN arrow complex-conjugates the
Hamiltonian and reverses chirality-sensitive signs.

## Evidence boundary

Two-cut Modular-S evidence and an isomorphic rank-two fusion ring do not by
themselves determine the vacuum label or select between conjugate chiralities.
The reviewed `4x4` microscopic rotation is geometry-specific diagnostic
evidence and may still leave multiple admissible Modular-T candidates. A
workflow must report `AMBIGUOUS` when that evidence does not distinguish them.

A single system size and two half-torus entropies do not provide a direct
topological-entanglement-entropy fit. TEE inferred from a validated Modular-S
vacuum entry is a separately labelled derived result, not an independent
entanglement-scaling measurement.

## Reference context

The associated published comparison target is W. Zhu, D. N. Sheng, and
F. D. M. Haldane, *Minimal Entangled States and Modular Matrix for Fractional
Quantum Hall Effect in Topological Flat Bands*, Phys. Rev. B 88, 035122
(2013), <https://arxiv.org/abs/1305.2255>. This citation supplies candidate and
comparison context; the local Hamiltonian and numerical artifacts remain
independent inputs and evidence.
