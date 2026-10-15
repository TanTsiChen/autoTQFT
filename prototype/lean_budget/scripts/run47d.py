import sys, time
sys.path.insert(0,'.')
import integral_program as ip
from metric_groups import metric_groups
N,k=4,7
n=int(sys.argv[1]); ans = sys.argv[2]=='1'
for A in [(4,),(2,2)]:
  for tw in metric_groups(A):
    ZK=[(1,r) for r in tw]
    for eps in [1,-1]:
      for nu2 in [1,-1]:
        res=ip.csearch(N,k,ZK,n,eps,nu2,want=1,ansatz=ans)
        out = res[1] if res[0]!='feasible' else {e:int(v) for e,v in enumerate(res[1][0][1]) if v}
        print(A, sorted(set(str(t) for t in tw)), eps, nu2, res[0], out, flush=True)
