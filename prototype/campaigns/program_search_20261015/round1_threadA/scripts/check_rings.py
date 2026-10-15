"""Independent N-only checks; deliberately does not assign categorifications."""
from pathlib import Path
from itertools import product
from hashlib import sha256
import json

records=[]
for r in range(1,8):
    path=Path(f'inputs/rings/rings_rank{r}.json')
    blob=path.read_bytes();data=json.loads(blob)
    for index,ring in enumerate(data['replay']['rings']):
        N=[[[0]*r for _ in range(r)] for _ in range(r)]
        for a,b,c,v in ring['N']:N[int(a)-1][int(b)-1][int(c)-1]=v
        dual=[d-1 for d in ring['dual']]
        for i,j in product(range(r),repeat=2):
            assert N[0][i][j]==int(i==j)==N[i][0][j]
            assert N[i][j][0]==int(dual[i]==j)
        for i,j,k,l in product(range(r),repeat=4):
            assert sum(N[i][j][a]*N[a][k][l] for a in range(r))==sum(N[j][k][a]*N[i][a][l] for a in range(r))
            assert N[i][j][k]==N[dual[i]][k][j]
        pointed=all(sum(N[i][dual[i]])==1 for i in range(r))
        closed=[]
        for mask in range(1<<r):
            if not mask&1:continue
            H=[i for i in range(r) if mask>>i&1]
            if any(dual[i] not in H for i in H):continue
            if all(not N[i][j][k] or k in H for i in H for j in H for k in range(r)):
                closed.append([i+1 for i in H])
        records.append(dict(id=f'R{r}.{index+1}',rank=r,source_sha256=sha256(blob).hexdigest(),
             checks=dict(unit=True,duality=True,associativity=True,Frobenius_reciprocity=True),
             pointed=pointed,commutative=all(N[i][j]==N[j][i] for i in range(r) for j in range(r)),
             closed_supports=closed,evidence='N-only ring; no associator, braiding, twist, or algebra structure',
             observation='For a pointed ring these supports are subgroups, not certificates that omega restricts trivially.'))
Path('results/ring_checks.json').write_text(json.dumps(records,indent=2)+'\n')
print('Independently checked',len(records),'N-only rings;',sum(x['pointed'] for x in records),'pointed.')
