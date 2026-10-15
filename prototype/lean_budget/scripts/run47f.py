import sys
sys.path.insert(0,'.')
import integral_program as ip
from metric_groups import metric_groups
N,k=4,7
for A in [(4,),(2,2)]:
  for tw in metric_groups(A):
    ZK=[(1,r) for r in tw]
    for eps in [1,-1]:
      for nu2 in [1,-1]:
        res=ip.csearch(N,k,ZK,80,eps,nu2,want=50)
        if res[0]!='feasible':
            print(A, sorted(set(str(t) for t in tw)), eps, nu2, res[0]); continue
        nok=0
        for lam,m in res[1]:
            g,info=ip.structure_search(res[3],m)
            if g: nok+=1; ex=g[0]
        print(A, sorted(set(str(t) for t in tw)), eps, nu2, 'm-feasible', len(res[1]), 'full-feasible', nok, ex if nok else '', flush=True)
