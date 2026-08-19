# Checkerboard Hard-Core-Boson Candidate Topology

This file must not be read during Hamiltonian construction, sector discovery,
ground-space selection, MES initialization, or raw artifact generation.
Numerical evidence may disagree with these candidates.

## Candidate class

The reference region has candidate bosonic Laughlin `nu = 1/4`, or
\(U(1)_4\), Abelian order. It has four candidate anyon sectors, all
\(d_a=1\), total quantum dimension \(\mathcal D=2\), and fusion group
\(\mathbb Z_4\). A candidate torus ground-space dimension is four.

A candidate Modular-S representative is

\[
S_{nn'}=\frac12e^{-i2\pi nn'/4},\qquad n,n'\in\{0,1,2,3\}.
\]

## Evidence boundary

The candidate Fourier matrix is not the finite-size paper oracle. It cannot
select four ground states, their momenta, MES coefficients, a vacuum label, or
an arrow branch. No Modular-T or self-statistics matrix is supplied by this
two-cut benchmark.

## Reference context

The candidate interpretation and finite-size comparison are discussed in the
supplement to W. Zhu, D. N. Sheng, and F. D. M. Haldane,
arXiv:1305.2255v1, especially Eq. (9). The real-space model convention is
independently fixed in `model.md` from the primary checkerboard sources.
