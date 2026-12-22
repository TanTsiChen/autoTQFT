import budget
import sympy as s
a,b,t,w,k,z,x,y=s.symbols('a b t w k z x y',nonzero=True)
C=s.Matrix([[0,1,-1],[-1,0,1],[1,-1,0]])
def symbol(x,y):
    A=s.diag(w,a,a)-t*C
    return A.row_join(-s.diag(k,b*x,b*y)).col_join(s.diag(k,b/x,b/y).row_join(A))
M=symbol(x,y)
print('flat det:',s.collect(s.expand(M.det(method='berkowitz')),[x,1/x,y,1/y]))
N=symbol(z,1).subs(k,0)
print('strip')
for i,j in [(0,0),(0,3),(3,0),(3,3)]:
    A=N.minor_submatrix(j,i)
    print(i,j,s.collect(s.expand((-1)**(i+j)*A.det(method='berkowitz')),[z,1/z]))
print('den',s.collect(s.expand(N.det(method='berkowitz')),[z,1/z]))
