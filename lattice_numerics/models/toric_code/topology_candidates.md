# Toric-Code Candidate Topology

This file contains downstream interpretation candidates. Nothing here may be
read during Hamiltonian construction, candidate-state discovery, ground-space
selection, optimizer initialization, workflow routing, or raw result
generation. A finite-system result may disagree with every candidate.

## Candidate order

The standard candidate is the nonchiral \(\mathbb Z_2\) topological order with
anyon labels

\[
1,\quad e,\quad m,\quad \epsilon=e\times m.
\]

The candidate fusion rules include \(e^2=m^2=\epsilon^2=1\) and
\(e\times m=\epsilon\). All candidate quantum dimensions equal one, so the
candidate total quantum dimension is two.

## Candidate torus data

The candidate torus ground-space dimension is four. In the displayed anyon
order, a candidate Modular-S representative is

\[
S=\frac12
\begin{pmatrix}
1&1&1&1\\
1&1&-1&-1\\
1&-1&1&-1\\
1&-1&-1&1
\end{pmatrix}.
\]

Up to the framing-dependent common phase, a candidate Modular-T representative
has relative topological spins

\[
\operatorname{diag}(1,1,1,-1).
\]

These matrices and the dimension are candidates and benchmark-oracle material,
not numerical stopping criteria. In particular, a low-energy search must not
stop merely because four states were found.

## Interpretation boundary

A numerical topology claim requires validated low-energy coverage, finite-size
and method limitations, independently defined cuts or mapping-class actions,
raw matrix-quality evidence, and explicit gauge/convention handling. Agreement
with this candidate is downstream evidence only and cannot repair an invalid or
ambiguous raw artifact.
