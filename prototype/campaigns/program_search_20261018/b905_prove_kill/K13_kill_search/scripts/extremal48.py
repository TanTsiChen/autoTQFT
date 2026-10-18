"""Archive and check catalogue P48 matrices and their 2-group obstruction.

The catalogue's identification of the FULL automorphism group is an
explicit mathematical dependency; matrix checks alone do not prove it.
"""
from pathlib import Path
import json
import re
import subprocess
import os
import sympy as sp
from lattices import Lattice

ROOT = Path(__file__).resolve().parents[1]


def section(text, name):
    value = re.search(r'<a NAME="'+name+r'".*?(?=<p><li>|</ul>)', text, re.S).group(0)
    return re.sub('<[^>]+>', ' ', value).split(name, 1)[1]


def parse(filename):
    html = (ROOT/'results/sources'/filename).read_text()
    values = list(map(int, re.findall(r'-?\d+', section(html, 'GRAM'))))
    n = values.pop(0)
    assert n == 48
    if len(values) == n*n+1:
        assert values.pop(0) == n
    if len(values) == n*(n+1)//2+1:
        assert values.pop(0) == 0
    if len(values) == n*n:
        G = sp.Matrix(n, n, values)
    else:
        assert len(values) == n*(n+1)//2
        G, pos = sp.zeros(n), 0
        for i in range(n):
            for j in range(i+1):
                G[i, j] = G[j, i] = values[pos]
                pos += 1
    values = list(map(int, re.findall(r'-?\d+', section(html, 'GROUP_GENERATORS'))))
    count = values.pop(0)
    matrices = []
    for _ in range(count):
        assert values[:2] == [n, n]
        del values[:2]
        M = sp.Matrix(n, n, values[:n*n])
        del values[:n*n]
        if M*G*M.T != G:
            assert M.T*G*M == G
            M = M.T
        matrices.append(M)
    assert not values
    assert G == G.T and all(G[i, i] % 2 == 0 for i in range(n)) and G.det() == 1
    _, D = G.LDLdecomposition(hermitian=False)
    assert all(D[i, i] > 0 for i in range(n))
    return G, matrices


def gram_model(name, G):
    # Only the Gram-coordinate methods are used; no fictitious ambient basis.
    L = object.__new__(Lattice)
    L.name, L.n, L.G = name, G.rows, G
    L.C = sp.Matrix(L.n, L.n, lambda i, j: G[i, j] if i > j else G[i, i]/2 if i == j else 0)
    L._cocycle_cache, L._fixed_cache, L._sign_cache = {}, {}, {}
    return L


def main():
    records = []
    lines = ['out:=OutputTextFile("results/extremal48_gap.json",false);;', 'SetPrintFormattingStatus(out,false);;', 'PrintTo(out,"[");;']
    for idx, (name, source) in enumerate([('P48p', 'P48p.html'), ('P48q', 'P48q.html'), ('P48n', 'CQ48a.html')]):
        G, matrices = parse(source)
        records.append({'name': name, 'source': source, 'G': [list(map(int, row)) for row in G.tolist()],
                        'generators': [[list(map(int, row)) for row in M.tolist()] for M in matrices],
                        'positive_LDL': True, 'even_unimodular': True})
        gap_mats = json.dumps(records[-1]['generators'], separators=(',', ':'))
        lines += [f'mats:={gap_mats};;', 'g:=Group(List(mats,m->m*One(GF(3))));;',
                  'p:=SylowSubgroup(g,2);;', 'cc:=ConjugacyClassesSubgroups(p);;',
                  'pc:=Image(IsomorphismPcGroup(p));; els:=Elements(pc);;',
                  'tab:=List(els,x->List(els,y->Position(els,x*y)));;',
                  'ee:=Filtered(List(cc,Representative),IsElementaryAbelian);;',
                  'mx:=Maximum(List(ee,Size));;', 'e:=First(ee,h->Size(h)=mx);;',
                  'f:=FreeGroup(Length(mats));;', 'hom:=GroupHomomorphismByImages(f,g,GeneratorsOfGroup(f),List(mats,m->m*One(GF(3))));;',
                  'words:=List(GeneratorsOfGroup(e),x->ExtRepOfObj(PreImagesRepresentative(hom,x)));;',
                  f'PrintTo(out,"{"," if idx else ""}{{\\"name\\":\\"{name}\\",\\"order\\":",Size(g),",\\"sylow_order\\":",Size(p),",\\"elementary_rank\\":",LogInt(mx,2),",\\"elementary_classes_in_sylow\\":",Length(ee),",\\"generator_words\\":",words,",\\"sylow_table\\":",tab,"}}");;',
                  f'Print("{name} ",Size(g)," ",Size(p)," ",LogInt(mx,2),"\\n");;']
    lines += ['PrintTo(out,"]\\n");;', 'CloseStream(out);;', 'QUIT;']
    (ROOT/'results/extremal48_gap.g').write_text('\n'.join(lines)+'\n')
    (ROOT/'results/extremal48_matrices.json').write_text(json.dumps(records, indent=2)+'\n')
    env = os.environ.copy()
    env['DYLD_LIBRARY_PATH'] = os.environ['CONDA_PREFIX']+'/lib:'+os.environ['CONDA_PREFIX']+'/lib/python3.11/site-packages/symengine.dylibs'
    with (ROOT/'results/extremal48_gap.log').open('w') as log:
        subprocess.run([str(ROOT.parent/'K1/gap/bin/gap'), '-A', '-l', str(ROOT.parent/'K1/gap/share/gap'), '-q', str(ROOT/'results/extremal48_gap.g')],
                       cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
    group_data = json.loads((ROOT/'results/extremal48_gap.json').read_text())
    for rec, group in zip(records, group_data):
        G = sp.Matrix(rec['G'])
        matrices = [sp.Matrix(m) for m in rec['generators']]
        lifts = []
        for word in group['generator_words']:
            M = sp.eye(48)
            for i in range(0, len(word), 2):
                M = M*matrices[word[i]-1]**word[i+1]
            assert M*M == sp.eye(48) and M*G*M.T == G
            lifts.append(M)
        assert all(S*T == T*S for S in lifts for T in lifts)
        # Include -I; all maximal elementary subgroups contain the scalar center.
        assert any(__import__('functools').reduce(lambda A, i: A*lifts[i],
                   [i for i in range(len(lifts)) if word >> i & 1], sp.eye(48)) == -sp.eye(48)
                   for word in range(1 << len(lifts)))
        basis = [-sp.eye(48)]
        closure = [sp.eye(48), -sp.eye(48)]
        for M in lifts:
            if M not in closure:
                basis.append(M)
                closure += [S*M for S in list(closure)]
        phase = gram_model(rec['name'], G).phase_system(basis[1:], certificate_data=True)
        rec.update({'group': group, 'selected_image': [[list(map(int, row)) for row in M.tolist()] for M in basis],
                    'selected_full_phase_system': phase, 'r_upper': 24+group['elementary_rank'],
                    'status': 'excluded', 'scope': 'All images and phases, conditional on the catalogued full isometry group'})
        assert rec['r_upper'] <= 30
        print(rec['name'], 'image rank <=', group['elementary_rank'], 'r <=', rec['r_upper'], flush=True)
    (ROOT/'results/extremal48.json').write_text(json.dumps(records, indent=2)+'\n')


if __name__ == '__main__':
    main()
