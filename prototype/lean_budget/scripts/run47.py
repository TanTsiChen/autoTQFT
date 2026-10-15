import sys
sys.path.insert(0,'.')
from integral_program import *
from metric_groups import metric_groups
from fractions import Fraction as Fr
N,k=4,7
for A in [(4,),(2,2)]:
    for tw in metric_groups(A):
        ZK=[(1,r) for r in tw]
        for n in [16]:
            for eps in [1,-1]:
                for nu2 in [1,-1]:
                    res=run(N,k,ZK,n,eps,nu2,verbose=False)
                    print(A, sorted(set(tw)), n, eps, nu2, res[0], res[1] if res[0]!='feasible' else len(res[1]))
                    if res[0]=='feasible':
                        ch,m=res[1][0]; print('   m=',[int(v) for v in m],' L=',res[2])
