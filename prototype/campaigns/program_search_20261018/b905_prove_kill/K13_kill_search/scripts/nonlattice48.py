"""Precise charge-48 non-lattice conclusions and unresolved enhancements."""
from pathlib import Path
import json
from itertools import combinations
from algebra import affine_solve

ROOT = Path(__file__).resolve().parents[1]


def main():
    r = 30
    monomials = [1 << i for i in range(r)]+[(1 << i) | (1 << j) for i, j in combinations(range(r), 2)]
    # f(e_i)=0 and f(e_i+e_j)=0 are all square conditions for an
    # elementary full dual extension. They kill every coefficient of f.
    equations = [(sum(1 << j for j, m in enumerate(monomials) if x & m == m), 0) for x in monomials]
    solution = affine_solve(equations, len(monomials))
    assert solution['consistent'] and solution['dimension'] == 0
    records = [
        {'id': 'moonshine_E8_power3', 'status': 'excluded', 'r_upper': 30,
         'proof': 'Aut is Monster x (E8^3 : S3). Every Monster involution has type zero. The E8^3 projection of an anomaly-free elementary action is therefore anomaly-free and has rank at most 15 by the supplied c<=24 theorem; the Monster projection has rank at most 15.'},
        {'id': 'moonshine_square', 'status': 'excluded', 'r_upper': 30,
         'proof': 'Without factor swap, projections to the two Monster factors have ranks at most 15 each. With a swap image, centralization identifies the kernel with a subgroup of one Monster, so rank is at most 15+1=16. The swap twisted weight is 24/16=3/2.'},
        {'id': 'moonshine_square_swap_canonical_group', 'status': 'excluded', 'r_upper': 16,
         'attained_rank_under_supplied_Monster_witness': 16,
         'proof': 'The commuting diagonal rank-15 Monster group and the swap are anomaly-free: diagonal anomalies double to zero and decorated swaps are conjugate to the swap. Regular orbifold transport gives rank 16 on the swap orbifold.'},
        {'id': 'moonshine_square_swap_groups_containing_dual', 'status': 'excluded', 'r_upper': 30,
         'proof': 'Inverse regular orbifold transport of any anomaly-free elementary group containing the quantum involution gives the same rank on the original tensor square, whose upper bound is 30.'},
        {'id': 'canonical_outside_commuting_extensions', 'status': 'excluded', 'r_upper': 30,
         'proof': 'Write the cross anomaly a(x,t)=t*f(x), deg(f)<=2 and f(0)=0. Lift squares are z_dual^f(x). The saved 465 independent square equations force f=0. A rank-31 elementary anomaly-free full dual extension would already give an excluded rank-31 action before gauging.'},
        {'id': 'moonshine_E8_power3_enhanced_orbifolds', 'status': 'unresolved',
         'missing': 'A full description or bound for new automorphisms outside the transported centralizer. The parent rank bound and the phase solve do not exclude these groups.'},
        {'id': 'moonshine_square_swap_orbifold_groups_omitting_dual', 'status': 'unresolved',
         'missing': 'A full automorphism-group calculation or anomaly bound for elementary groups that omit the quantum involution and cannot be enlarged anomaly-freely by it.'},
    ]
    data = {'c': 48, 'kill_target': 31, 'records': records, 'unresolved_route_families': 2,
            'canonical_extension_phase_system': {'rank': r, 'monomials': monomials,
                'equations': [[str(row), rhs] for row, rhs in equations], 'solution': solution},
            'dependencies': ['Monster ordinary elementary rank 15 and its two type-zero involution classes, as supplied in K9',
                             'Anomaly-free lattice rank bounds through c=24', 'K7 regular cyclic orbifold transport and anomaly cyclic detection']}
    (ROOT/'results/nonlattice48.json').write_text(json.dumps(data, indent=2)+'\n')
    print('Five specified non-lattice mechanisms excluded; two enhanced-automorphism route families unresolved.')


if __name__ == '__main__':
    main()
