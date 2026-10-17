import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
c=json.loads((ROOT/'results/conway_cocycles.json').read_text())['representatives']
ea=json.loads((ROOT/'results/mathieu_elementary.json').read_text())['subgroups']
data=[]
for i,r in enumerate(c):
    e=ea[r['elementary_index']]
    invariant=[r['rank'],e['orbit_sizes'],e['cocode_fixed_dimension'],
               len(r['sign_fixed_basis']),r['H1_dimension']]
    data.append([i,invariant,[j+1 for j in r['generator_indices']]])
(ROOT/'results/mathieu_fusion_input.g').write_text('fusion_input := '+str(data)+';;\n')
