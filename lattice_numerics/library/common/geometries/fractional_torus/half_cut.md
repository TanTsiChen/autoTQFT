# Fractional-Torus Half Cut

## Adapter ID and applicability

`fractional_torus_half_cut_v1` applies only when every physical site has an
explicit, reviewed fractional torus embedding `(u,v)` in one orientation
frame. It is not inferred from MPS order.

For primitive winding \(\gamma=(p,q)\), define

\[
\theta_\gamma(u,v)=\operatorname{mod}(qu-pv,1).
\]

Assign a site to region \(A_\gamma\) when

\[
0\le\theta_\gamma<1/2,
\]

with `width_fraction = 1/2` and `offset = 0`; all remaining sites form region
B. Record the embedding identity, physical winding, orientation, and actual
site lists.

If a site lies on an unresolved geometric boundary or the embedding/convention
is incomplete, return `UNRESOLVED` rather than assigning it from an
implementation ordering.
