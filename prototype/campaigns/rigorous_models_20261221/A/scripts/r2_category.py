"""Recheck exactly the target categories, without changing the old files."""
import measure
measure.begin()
import json
import os
from pathlib import Path
from autotqft.verification import scalar
from autotqft.evidence import category_contract
def load(filename):
    return json.loads(Path(filename).read_bytes())
fib=load('results/Fib.json')
assert fib==load(Path(os.environ['AUTOTQFT_REPO_ROOT'])/'prototype/fixtures/braided/fibonacci.json')
assert [fib['f_symbols']['tau|tau|tau|tau|'+a+'|'+b] for a in ('1','tau') for b in ('1','tau')]==[
    '1/GoldenRatio','1/sqrt(GoldenRatio)','1/sqrt(GoldenRatio)','-1/GoldenRatio']
assert fib['r_symbols']=={'tau|tau|1':'exp(-4*I*pi/5)','tau|tau|tau':'exp(3*I*pi/5)'}
for name,data in [('Fib',fib),('ZFib',load('results/ZFib.json'))]:
    checks=scalar.check_stages(data)
    assert len(checks)==2 and all(c['outcome']=='PROVED' for c in checks)
    print(name,checks,flush=True)
a4=load('results/D_A4.spec.json')
category_contract.validate_complete_spec_v3(a4,braided=True)
assert len(a4['labels'])==14
assert [row for row in a4['N'] if row[:2]==['T','T']]==[
    ['T','T','1',1],['T','T','q',1],['T','T','qq',1],['T','T','T',2]]
assert sum(r[3]==2 for r in a4['N'])==23
print('D(A4) structural validation and electric multiplicity passed. Independent coherence replay follows.')
