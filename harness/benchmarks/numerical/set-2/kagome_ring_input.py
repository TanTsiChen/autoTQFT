"""Write the finite constrained ring-exchange benchmark, without phase data.

Evaluator construction of Eq. (3), Zhu, Gong and Sheng, J. Stat. Mech.
(2014) P08012. The six-spin condition is part of the physical question.
The model goes through the ordinary lattice handoff before blind research.
"""

from copy import deepcopy
import json
from pathlib import Path


def physical_input():
    root = Path(__file__).resolve().parent
    original = json.loads((root/'case-210-B/model.json').read_text())
    model = {key: deepcopy(original[key]) for key in
             ('format', 'units', 'lattice', 'assignment', 'reference_order')}
    spin = deepcopy(original['local_spaces']['spin'])
    spin['operators'] = {key: spin['operators'][key] for key in ('plus', 'minus', 'z')}
    model['local_spaces'] = {'spin': spin}

    def domain(patterns):
        members = [f's{i}' for i in range(len(patterns[0]))]
        return {'members': members, 'patterns': [
            {'id': f'p{j}', 'members': {
                name: {'basis': basis, 'offset': list(offset)}
                for name, (basis, offset) in zip(members, pattern)}}
            for j, pattern in enumerate(patterns)]}

    # One bow tie per kagome site. The central site is unchanged; the four
    # outer spins alternate raising/lowering. The two triangles are opposite.
    model['domains'] = {
        'bowties': domain([
            [('B', (0, 0)), ('C', (0, 0)), ('B', (-1, 0)), ('C', (0, -1))],
            [('A', (0, 0)), ('C', (0, 0)), ('A', (1, 0)), ('C', (1, -1))],
            [('A', (0, 0)), ('B', (0, 0)), ('A', (0, 1)), ('B', (-1, 1))]]),
        'hexagons': domain([[
            ('B', (0, 0)), ('A', (1, 0)), ('C', (1, 0)),
            ('B', (0, 1)), ('A', (0, 1)), ('C', (0, 0))]])}
    model['terms'] = [
        {'id': f'ring{j}', 'domain': 'bowties', 'coefficient': -1,
         'operators': [['spin', op, f's{i}'] for i, op in enumerate(ops)]}
        for j, ops in enumerate([('plus', 'minus', 'plus', 'minus'),
                                 ('minus', 'plus', 'minus', 'plus')])]
    model['instance'] = {'shape': [2, 2], 'periodic': [True, True]}
    conditions = {'charges': [{'domain': 'hexagons',
        'sum': [['spin', 'z', f's{i}'] for i in range(6)], 'value': 0}]}
    return model, conditions


if __name__ == '__main__':
    destination = Path(__file__).resolve().parent/'case-209'
    destination.mkdir(exist_ok=True)
    for name, value in zip(('model.json', 'physical_conditions.json'), physical_input()):
        (destination/name).write_text(json.dumps(value, indent=2)+'\n')
    catalog = destination.parent/'cases.json'
    entries = json.loads(catalog.read_text())
    entry = next(row for row in entries if row['case'] == 'case-209')
    entry.update(model='case-209/model.json', physical_conditions='case-209/physical_conditions.json')
    catalog.write_text(json.dumps(entries, indent=2)+'\n')
