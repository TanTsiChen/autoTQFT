import sys
sys.path.insert(0,'.')
import integral_program as ip
from metric_groups import metric_groups
from fractions import Fraction as Fr
N,k=4,7
tw=metric_groups((4,))[2]
ZK=[(1,r) for r in tw]
orig=ip.verify
def v2(P,m,al):
    r=orig(P,m,al); print('   verify:',r); return r
ip.verify=v2
res=ip.run(N,k,ZK,16,1,1,verbose=True)
print(res[:2] if res[0]!='feasible' else 'feasible')
al=ip.alpha_list(N,28,20); print(al)
