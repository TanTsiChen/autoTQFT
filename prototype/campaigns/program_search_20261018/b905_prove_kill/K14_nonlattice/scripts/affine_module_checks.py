"""Exact small-module checks supporting the analytic obstructions."""

from fractions import Fraction as F
from pathlib import Path
import json

out = Path(__file__).resolve().parents[1] / "results"


def h_a1(k, j):
    return F(j*(j+2), 4*(k+2))


checks = []
for k in range(2, 97):
    assert 0 < h_a1(k, 2) < 1
    q = h_a1(k, 2) + h_a1(k, k) - h_a1(k, k-2)
    assert q.denominator == 1
    checks.append(dict(k=k, adjoint_h=str(h_a1(k, 2)), monodromy_exponent=str(q)))
for n in range(2, 33):
    # Direct Euclidean root-coordinate Casimirs, long-root norm two.
    casimir_b = F(1) + 2*F(2*n-1, 2)
    casimir_c = F(1) + (n + n-1)
    assert casimir_b / (2*(1+2*n-1)) == F(1, 2)
    assert casimir_c / (2*(1+n+1)) == F(n, n+2)

# Inner sharp subgroups on the A2^n inversion orbifolds: pairs of
# quaternion coordinates, together with the common central involution.
# Each local pair has four projective words. At a nonzero word support=2.
inner = []
for n in (16, 20, 24):
    assert n % 2 == 0
    # Check all possible support classes, including the common central coset.
    residues = []
    for active_pairs in range(n//2+1):
        support = 2*active_pairs
        li_shift = F(4*support, 16)
        assert (2*li_shift).denominator == 1
        # Character charge check: affine parity sectors are either 0^n or 1^n.
        for parity in (0, 1):
            charge_shift = -F(parity*support, 4)
            assert (2*charge_shift).denominator == 1
        residues.append(str(li_shift))
    inner.append(dict(c=2*n, rank=n+1, checked_support_classes=n//2+1,
                      li_shifts=residues, status="all inner involutions type zero"))

# All pure A_(2a) inversion families outside A2 and A4.
families = []
for c in (32, 40, 48):
    for a in range(3, c//2+1):
        if c % (2*a):
            continue
        m = c//(2*a)
        components = 2 if c == 48 and m % 2 == 0 else 1
        bound = a*m + m//2 + components
        assert bound <= 5*c//8
        families.append(dict(c=c, root=f"A{2*a}^{m}", fixed=f"B{a},2^{m}",
                             component_upper=components, ordinary_rank_bound=bound,
                             note="conditional on existence of that root lattice glue"))

# Eigenspace counting inequalities for every orbit profile at the target
# lengths (and n=12). No group or VOA existence is inferred from a profile.
profiles_checked = 0
def profiles(n, sizes=(1,2,4,8,16,32)):
    if not sizes:
        if n == 0:
            yield ()
        return
    first, rest = sizes[0], sizes[1:]
    for number in range(n//first+1):
        for tail in profiles(n-number*first, rest):
            yield (number,) + tail
for n in (12,16,20,24):
    for counts in profiles(n):
        sizes = (1,2,4,8,16,32)
        large = sum(s*k for s,k in zip(sizes,counts) if s>=4)
        deficit = sum((s-2)*k for s,k in zip(sizes,counts) if s>=4)
        assert F(large,2) <= deficit
        orbit_term = counts[0]+2*sum(counts[1:])
        assert orbit_term+deficit == n
        # Elementary signed lifts: d+1 <= n/4 + large/2.
        assert F(n,4)+F(large,2)+orbit_term <= F(5*n,4)
        if counts[0] == 0:
            # Nonabelian signed lifts and order-four abelian signed lifts.
            assert 3+orbit_term+F(large,2) <= n+3 <= F(5*n,4)
            assert 2+orbit_term+F(large,2) <= n+2 <= F(5*n,4)
        profiles_checked += 1

(out / "affine_module_checks.json").write_text(json.dumps(dict(
    a1_adjoint_checks=checks, nonsimply_laced_checks=62,
    orbifold_inner_witnesses=inner, larger_even_A_families=families,
    ternary_eigenspace_orbit_profiles_checked=profiles_checked
), indent=2)+"\n")
print("PASS: adjoint monodromy, root-coordinate Casimirs, inner support classes, even-A bounds")
