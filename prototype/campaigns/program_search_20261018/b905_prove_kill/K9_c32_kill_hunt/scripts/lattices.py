"""Integral lattice models in rational Euclidean coordinates (row bases)."""
import numpy as np
import sympy as sp

def integer_matrix(matrix):
    assert all(x.q == 1 for x in matrix), 'nonintegral lattice matrix'
    return np.array(matrix.tolist(), dtype=np.int64)

def dplus(n):
    assert n % 8 == 0
    # Replace e1-e2 in the D_n simple-root basis by the spinor vector.
    # Its coefficient on e1-e2 is 1/2, hence the new determinant is 1.
    rows = [[sp.Rational(1,2)]*n]
    for i in range(1,n-1):
        row=[0]*n; row[i]=1; row[i+1]=-1; rows.append(row)
    row=[0]*n; row[n-2]=row[n-1]=1; rows.append(row)
    B=sp.Matrix(rows)
    assert abs(B.det()) == 1
    return B, sp.Integer(1)

def block_lattice(sizes):
    return sp.diag(*(dplus(n)[0] for n in sizes)), sp.Integer(1)

def barnes_wall(m=5):
    n=1<<m
    B=sp.Matrix([[2**((m-i.bit_count()+1)//2) if j&i==j else 0
                  for j in range(n)] for i in range(n)])
    return B, sp.Rational(1, 2**((m+1)//2))

class Lattice:
    def __init__(self, name, basis, scale=1):
        self.name=name
        self.basis=basis
        self.scale=scale
        self.inverse=basis.inv()
        self.gram=integer_matrix(scale*basis*basis.T)
        self.n=basis.rows
        assert np.all(np.diag(self.gram)%2==0)
        assert sp.Matrix(self.gram).det()==1
        self.den=sp.ilcm(*[x.q for x in basis]+[x.q for x in self.inverse])
        self.ibasis=integer_matrix(basis*self.den)
        self.iinverse=integer_matrix(self.inverse*self.den)
        self.den=int(self.den)

    def sign(self, word):
        signs=np.array([1-2*((word>>i)&1) for i in range(self.n)],dtype=np.int64)
        numerator=(self.ibasis*signs) @ self.iinverse
        if np.any(numerator % (self.den**2)):
            raise ValueError('sign does not preserve the lattice')
        S=numerator//(self.den**2)
        assert np.array_equal(S @ self.gram @ S.T,self.gram)
        return S

    def coordinates(self, vector):
        return integer_matrix(sp.Matrix([vector])*self.inverse)[0]

    def record(self):
        return {'name':self.name,'rank':self.n,'determinant':1,
                'basis':[[str(x) for x in row] for row in self.basis.tolist()],
                'coordinate_scale':str(self.scale),'gram':self.gram.tolist()}
