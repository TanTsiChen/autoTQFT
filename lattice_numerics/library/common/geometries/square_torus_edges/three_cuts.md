# Three Cuts for Square-Torus Edge Degrees of Freedom

## Adapter ID and applicability

`square_torus_edges_three_cuts_v1` applies when:

- the geometry is an even square torus with \(L_x=L_y=L\);
- local degrees of freedom live on horizontal and vertical edges; and
- canonical labels are `h[x,y]` and `v[x,y]` with periodic coordinates.

It is reusable by any model satisfying these facts. It is not selected from a
model name.

## Cut formulas

Generate cuts in physical winding order

\[
(1,0),\quad(0,1),\quad(1,1).
\]

The regions are

\[
\begin{aligned}
A_{(1,0)}&=\{h_{x,y},v_{x,y}:0\le y<L/2\},\\
A_{(0,1)}&=\{h_{x,y},v_{x,y}:0\le x<L/2\},\\
h_{x,y}\in A_{(1,1)}
&\Longleftrightarrow (y-x)\bmod L\in\{1,\ldots,L/2\},\\
v_{x,y}\in A_{(1,1)}
&\Longleftrightarrow (y-x)\bmod L\in\{0,\ldots,L/2-1\}.
\end{aligned}
\]

The complement is region \(B\). Record sorted canonical labels and mapped
method indices, `width_fraction = 1/2`, `offset = 0`, generation order,
physical winding, and `paper_winding = (-p,q)`.

For the three-basis Modular-S formula, assign

\[
U_1=U_{(0,1)},\qquad U_2=U_{(1,0)},\qquad U_3=U_{(1,1)}.
\]

## Validation

Require even \(L\), complete and disjoint A/B coverage, legal canonical labels,
mapping round trip, primitive windings, and the exact formula roles above. The
adapter has no purity or tensor-contraction logic.
