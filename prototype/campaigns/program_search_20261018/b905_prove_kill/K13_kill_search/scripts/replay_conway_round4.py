"""Replay the complete K4 covering, with a second quadratic-form algorithm.

K4's model and enumeration coverage remain explicit read-only dependencies.
This script writes only inside K13. The second evaluator counts every value
of each restricted quadratic form, instead of symplectic Gram--Schmidt.
"""
from pathlib import Path
import csv
import hashlib
import json
import os
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT.parent/'K4'
OUTPUT = ROOT/'results/round4_conway'

DIRECT = r'''Profile witt(Vec work,const Quadratic &q) {
  const int n=work.size();
  std::vector<U> polar(n), lower(n);
  U diagonal=0;
  for(int i=0;i<n;++i) {
    diagonal|=U(q.q(work[i]))<<i;
    for(int j=0;j<n;++j)if(q.b(work[i],work[j])) {
      polar[i]|=1u<<j;
      if(j<i)lower[i]|=1u<<j;
    }
  }
  // Row rank of the complete polar matrix, with low rather than high pivots.
  std::vector<U> piv(n);int rank=0;
  for(U row:polar)while(row) {
    int k=__builtin_ctz(row);
    if(piv[k])row^=piv[k];else{piv[k]=row;++rank;break;}
  }
  // Enumerate the Boolean quadratic by its defining coefficients.
  std::vector<uint8_t> values(1u<<n);
  int64_t gauss=1;
  for(U x=1;x<(1u<<n);++x) {
    int k=top(x);U rest=x^(1u<<k);
    values[x]=values[rest]^((diagonal>>k)&1)^parity(rest&lower[k]);
    gauss+=values[x]?-1:1;
  }
  int rad=n-rank,defect=(gauss==0),arf=(gauss<0);
  assert(rank%2==0);
  if(!defect)assert((gauss<0?-gauss:gauss)==(int64_t(1)<<((n+rad)/2)));
  return {n,rank/2,rad,defect,arf,(n+rad)/2-(defect?1:arf)};
}
'''


def profiles(path):
    with path.open() as stream:
        rows = [{k: int(v) for k, v in row.items()} for row in csv.DictReader(stream)]
    # Arf on a defective complement is not an invariant and is not compared.
    out = {}
    for row in rows:
        if row['radical_nonsingular']:
            row['arf'] = 0
        count = row.pop('count')
        key = tuple(sorted(row.items()))
        out[key] = out.get(key, 0)+count
    return out


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    OUTPUT.mkdir(parents=True, exist_ok=True)
    source_text = (SOURCE/'scripts/evaluate.cpp').read_text()
    begin = source_text.index('Profile witt(')
    end = source_text.index('void add_equations(', begin)
    implementations = {'symplectic': source_text,
                       'direct_values': source_text[:begin]+DIRECT+source_text[end:]}
    manifest = []
    for name in ('scripts/evaluate.cpp', 'scripts/pure_signs.cpp', 'K4_AUDIT.tex',
                 'results/model.txt', 'results/parameters.txt', 'results/octad_signs.txt',
                 'results/signs_verified.json', 'results/mixed_profiles.csv',
                 'results/pure_octad_profiles.csv', 'results/reproduction.json'):
        path = SOURCE/name
        data = path.read_bytes()
        manifest.append({'path': str(path), 'bytes': len(data),
                         'sha256': hashlib.sha256(data).hexdigest()})
    for name, implementation in implementations.items():
        folder = OUTPUT/name
        result = folder/'results'
        result.mkdir(parents=True, exist_ok=True)
        for filename in ('model.txt', 'parameters.txt', 'octad_signs.txt'):
            link = result/filename
            if not link.exists():
                link.symlink_to(SOURCE/'results'/filename)
        (folder/'evaluate.cpp').write_text(implementation)
        shutil.copyfile(SOURCE/'scripts/pure_signs.cpp', folder/'pure_signs.cpp')
        for program in ('evaluate', 'pure_signs'):
            subprocess.run(['c++', '-O3', '-std=c++17', str(folder/f'{program}.cpp'),
                            '-o', str(folder/program)], check=True, cwd=ROOT)
            with (folder/f'{program}.log').open('w') as stream:
                subprocess.run([str(folder/program)], cwd=folder, check=True,
                               stdout=stream, stderr=subprocess.STDOUT)
        print(f'{name}: complete mixed and pure-octad scans replayed', flush=True)
    for name in ('mixed_profiles.csv', 'pure_octad_profiles.csv'):
        expected = profiles(SOURCE/'results'/name)
        for implementation in implementations:
            assert profiles(OUTPUT/implementation/'results'/name) == expected
        shutil.copyfile(OUTPUT/'direct_values/results'/name, OUTPUT/name)
    data = profiles(OUTPUT/'mixed_profiles.csv')
    rows = [dict(key, count=count) for key, count in data.items()]
    assert sum(r['count'] for r in rows) == 2040404
    assert all(r['radical_nonsingular'] or r['arf'] == 0 for r in rows)
    assert max(r['rank']+r['w'] for r in rows if not r['radical_nonsingular']) == 14
    assert max(r['rank']+r['w'] for r in rows if r['radical_nonsingular']) == 12
    pure = [dict(key, count=count) for key, count in profiles(OUTPUT/'pure_octad_profiles.csv').items()]
    assert all(r['arf'] == r['radical_nonsingular'] == 0 for r in pure)
    assert max(r['rank']+r['w'] for r in pure) == 14
    signs = json.loads((SOURCE/'results/signs_verified.json').read_text())
    assert signs['sign_orbits'] == [759, 1288]
    assert signs['plane_checks'][1]['single']['dimension'] == 12
    assert all(r['dimension'] == r['w'] == 10 for r in signs['plane_checks'][1]['plane_profiles'])
    out = {'status': 'PASS', 'mixed_parameters': 2040404,
           'pure_octad_subspaces': sum(r['count'] for r in pure),
           'plus_max_image_rank_plus_witt': 14,
           'defective_mixed_max_image_rank_plus_witt': 12,
           'dodecad_line_rank_plus_dimension': 13,
           'dodecad_higher_rank_plus_dimension': 12,
           'leech_product_increment_bound': 15,
           'methods': ['Symplectic elimination', 'Complete quadratic-value enumeration'],
           'scope': 'Both replay the complete K4 image covering; K4 supplies its coverage and sign-plane theorem.',
           'source_manifest': manifest}
    (OUTPUT/'verification.json').write_text(json.dumps(out, indent=2)+'\n')
    print(json.dumps({k: v for k, v in out.items() if k != 'source_manifest'}, indent=2))


if __name__ == '__main__':
    main()
