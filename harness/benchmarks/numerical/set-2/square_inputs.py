"""Evaluator-side construction of the three square magnetic boson inputs.

Kapit--Mueller, arXiv:1005.3282, Eqs. (1), (2), (9), (10);
Zhu et al., arXiv:1308.3878, Eq. (2) and supplement. The physical JSON
contains no phase names, target degeneracies or numerical study recipe.
"""

import json
import math
from pathlib import Path

from autotqft.lattice.operators import standard_local_space


def model(max_occupation, *, hopping_radius=6):
    """Half-flux Landau gauge, two physical sites per magnetic cell.

    Retain |dx|, |dy| <= hopping_radius, not a minimum-image prescription.
    Periodic interpretation sums all retained images, including self images;
    open boundaries omit only hops whose destination lies outside the sample.
    At radius 6 the omitted absolute one-particle row sum is < 2e-16.
    Decimal amplitudes explicitly approximate the Gaussian in double precision.
    """
    d = max_occupation + 1
    space = standard_local_space('boson', cutoff=max_occupation)
    patterns = []
    for b in range(2):
        for dx in range(hopping_radius + 1):
            for dy in range(-hopping_radius, hopping_radius + 1):
                if dx == 0 and dy <= 0:
                    continue
                # H_{r,r+delta}: symmetric gauge transformed by exp(i*pi*x*y/2).
                amplitude = (-1)**(dx + dy + dx*dy)*math.exp(-math.pi*(dx*dx + dy*dy)/4)
                phase = {'phase_pi': {'rational': [-(2*b + dx)*dy, 2]}}
                patterns.append({
                    'id': f'r{len(patterns)}',
                    'members': {'s0': {'basis': f'b{b}', 'offset': [0, 0]},
                                's1': {'basis': f'b{(b + dx) % 2}',
                                       'offset': [(b + dx)//2, dy]}},
                    'values': {'h': {'multiply': [amplitude, phase]}},
                })
    return {
        'format': 'lattice-model@v2',
        'units': {'energy': 'E0', 'length': 'a0'},
        'lattice': {'vectors': [[2, 0], [0, 1]],
                    'basis': [{'id': f'b{b}', 'position': [b, 0]} for b in range(2)]},
        'local_spaces': {'h0': {'basis': {'states': list(range(d))},
                                'parity': [1]*d,
                                'operators': {
                                    'o0': space['operators']['a'],
                                    'o1': {'expression': {'adjoint': {'operator': 'o0'}}},
                                    'o2': {'matrix': [[i if i == j else 0 for j in range(d)]
                                                      for i in range(d)]}}}},
        'assignment': {'b0': 'h0', 'b1': 'h0'},
        'domains': {'d0': {'members': ['s0', 's1'], 'patterns': patterns}},
        'terms': [{'id': 't0', 'domain': 'd0', 'coefficient': {'value': 'h'},
                   'operators': [['h0', 'o1', 's0'], ['h0', 'o0', 's1']], 'hc': True}],
        'instance': {'shape': [2, 3], 'periodic': [True, True], 'parameters': {}},
    }


def conditions(max_occupation):
    # At half flux there is one lowest-band orbital per two-site magnetic cell.
    return {'charges': [{'sum': {'h0': 'o2'}, 'value': {'multiply': [
        {'rational': [max_occupation, 2]}, {'extent': 0}, {'extent': 1}]}}]}


def write_inputs(directory):
    for case, cutoff in [('case-003', 1), ('case-015', 3), ('case-018', 2)]:
        destination = directory / case
        destination.mkdir(exist_ok=True)
        for name, value in [('model', model(cutoff)), ('physical_conditions', conditions(cutoff))]:
            (destination / (name + '.json')).write_text(json.dumps(value, indent=2) + '\n')


if __name__ == '__main__':
    write_inputs(Path(__file__).resolve().parent)
