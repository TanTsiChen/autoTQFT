"""Map the three remaining parent-58 images into the complete old cover."""
from pathlib import Path
import ast
import hashlib
import json
import os
import subprocess

from algebra import affine_solve, echelon, nullspace, pack, parity, rank
from round10_d9_mixed import Engine, ROOT, peak_bytes
from round11_d9_image import multiply
from round11_d9_normalizer import Normalizer, inverse


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    names = ['results/round12_d9_parent58_extensions.json', 'results/round9_d9_full_images.json',
             'results/round9_d9_sections.json', 'results/round8_d9_frame.json', 'results/round6_bw40_d9.json']
    extensions, full, sections, frame, _ = [json.loads((ROOT/n).read_text()) for n in names]
    candidates = [r for r in extensions['records'] if r['status'].endswith('LIFT_SURVIVOR')]
    labels = frame['coordinate_labels_F2_5']; places = {labels[i]: i for i in range(32)}
    def point_permutation(p):
        return [labels[p[places[i]]]+1 for i in range(32)]
    def group_expression(permutations):
        return 'Group(['+','.join('PermList('+str(point_permutation(p))+')' for p in permutations)+'])'
    lines = ['SizeScreen([1000000,1000000]);;',
             'G:=Group(PermList('+str([(((x << 1) & 31) | (x >> 4))+1 for x in range(32)])+'),'+
             'PermList('+str([(x ^ (((x >> 1) & 1) << 0))+1 for x in range(32)])+'));;', 'targets:=[];;']
    for rec in sections['records']:
        perms = rec['permutations'] or [list(range(40))]
        lines.append('Add(targets,'+group_expression(perms)+');;')
    lines.append('out:=[];;')
    for candidate in candidates:
        perms = [g['permutation'] for g in candidate['generators'] if g['permutation'] != list(range(40))]
        lines += ['H:='+group_expression(perms)+';;', 'for j in [1..Length(targets)] do',
                  'if Size(H)=Size(targets[j]) and IsConjugate(G,H,targets[j]) then',
                  'g:=RepresentativeAction(G,H,targets[j]);;',
                  'Add(out,[j-1,List([1..32],i->i^g-1)]); break; fi; od;']
    lines += ['Print(out,"\\n");', 'QUIT;']
    script = ROOT/'results/round12_d9_conjugacy.g'; script.write_text('\n'.join(lines)+'\n')
    env = dict(os.environ); prefix = os.environ['CONDA_PREFIX']
    env['DYLD_LIBRARY_PATH'] = prefix+'/lib:'+prefix+'/lib/python3.11/site-packages/symengine.dylibs'
    gap = ROOT.parent/'K1/gap'; raw = ROOT/'results/round12_d9_conjugacy.gapdata'
    with raw.open('w') as stream:
        subprocess.run([str(gap/'bin/gap'), '-A', '-l', str(gap/'share/gap'), '-q', '-K', '3g', str(script)],
                       check=True, stdout=stream, env=env)
    quotient_maps = ast.literal_eval(raw.read_text()); assert len(quotient_maps) == len(candidates)
    e = Engine(); sign_basis = echelon(frame['sign_kernel_basis'])
    sign_parent = next(r for r in full['records'] if r['class_index'] == 0)
    sign_normalizer = Normalizer(e, sign_parent); records = []
    for candidate, (ci, mapping) in zip(candidates, quotient_maps):
        # Try both conventions; every accepted map is checked on actual generators.
        found = None
        p = [places[mapping[labels[i]]] if i < 32 else i for i in range(40)]
        signed = sign_normalizer.lift(p)['isometry']
        for conjugator in (signed, inverse(signed)):
            moved = [multiply(multiply(inverse(conjugator), g), conjugator) for g in candidate['generators']]
            for parent in full['records']:
                if parent['class_index'] != ci:
                    continue
                norm = Normalizer(e, parent); equations = []
                if any(tuple(g['permutation']) not in norm.sections for g in moved):
                    continue
                for g in moved:
                    p0 = g['permutation']; target, _ = norm.sections[tuple(p0)]
                    constant = multiply(g, target)['sign_mask']
                    differences = [s ^ pack((s >> p0[i]) & 1 for i in range(40)) for s in sign_basis]
                    for row in norm.ann:
                        equations.append((pack(parity(row & d) for d in differences), parity(row & constant)))
                sol = affine_solve(equations, 24)
                if not sol['consistent']:
                    continue
                mask = 0
                for i, s in enumerate(sign_basis):
                    if sol['particular'] >> i & 1:
                        mask ^= s
                d = dict(sign_mask=mask, permutation=list(range(40)))
                total = multiply(conjugator, d)
                actual = [multiply(multiply(inverse(total), g), total) for g in candidate['generators']]
                try:
                    words = [norm.coordinates(g) for g in actual]
                except (KeyError, AssertionError):
                    continue
                found = dict(extension_index=candidate['orbit_index'], containing_class=ci,
                             containing_section=parent['section_index'], containing_image_rank=parent['lattice_image_rank'],
                             conjugator=total, image_generator_words=words)
                break
            if found:
                break
        assert found is not None
        records.append(found); print(found, flush=True)
    out = dict(status='EXPLICIT_CONJUGATE_CONTAINMENTS', records=records, full_branch_closed=False,
               maximum_resident_set_bytes=peak_bytes(),
               source_sha256={n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names})
    (ROOT/'results/round12_d9_conjugacy.json').write_text(json.dumps(out, indent=2)+'\n')


if __name__ == '__main__':
    main()
