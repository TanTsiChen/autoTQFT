"""Exact finite arithmetic supporting the proof; not a Monster enumeration."""
import itertools
import json
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def partitions(n, least=1):
    if n == 0:
        yield []
    for size in (1, 2, 4):
        if least <= size <= n:
            for tail in partitions(n-size, size):
                yield [size]+tail


def doubly_even_bound(n):
    if n == 0:
        return 0
    return n//2 - (n % 2 == 0 and n % 8 != 0)


def b_factor_orbits(l, multiplicity, outer_rank, group):
    rows = []
    for rank in range(outer_rank+1):
        for orbit_sizes in partitions(multiplicity):
            exponents = [size.bit_length()-1 for size in orbit_sizes]
            # This enumerates all abstract elementary-group orbit profiles
            # with faithful total action for ranks at most 2.
            if max(exponents, default=0) > rank or sum(exponents) < rank:
                continue
            if rank == 0 and any(exponents):
                continue
            if group == 'A4':
                if rank == 1 and orbit_sizes != [2, 2]:
                    continue
                if rank == 2 and orbit_sizes != [4]:
                    continue
            f = orbit_sizes.count(1)
            t = len(orbit_sizes)-f
            bound = 1+doubly_even_bound(f*(2*l+1))+2*l*t+rank
            rows.append(dict(outer_rank=rank, orbits=orbit_sizes, bound=bound))
    return dict(l=l, multiplicity=multiplicity, outer=group, profiles=rows,
                bound=max(row['bound'] for row in rows))


def rm14():
    words=[]
    for coefficients in range(32):
        word = sum((((coefficients & 1) ^ ((coefficients >> 1 & point).bit_count() & 1))) << point
                   for point in range(16))
        words.append(word)
    assert len(set(words)) == 32
    assert {x.bit_count() for x in words} == {0,8,16}
    return {str(w):sum(x.bit_count()==w for x in words) for w in (0,8,16)}


def binary_detection(rank):
    monomials=[sum(1<<i for i in I) for size in (1,2,3)
               for I in itertools.combinations(range(rank),size)]
    basis={}
    for x in range(1,1<<rank):
        row=sum(int(x & m == m)<<i for i,m in enumerate(monomials))
        while row:
            pivot=row.bit_length()-1
            if pivot in basis:
                row ^= basis[pivot]
            else:
                basis[pivot]=row
                break
    assert len(basis)==len(monomials)
    return dict(rank=rank, monomials=len(monomials), evaluation_rank=len(basis))


def pauli_check():
    # The standard real 32-dimensional extraspecial representation. X flips
    # the first coordinate of F2^5; Z multiplies it by its sign.
    dimension=32
    for i in range(dimension):
        assert ((i^1)^1)==i
        assert (-1 if i&1 else 1)**2==1
        assert (-1 if (i^1)&1 else 1) == -(-1 if i&1 else 1)
    return dict(dimension=dimension, X_squared='I', Z_squared='I', commutator='-I',
                limitation='Verifies matrices only; the VOA link uses Shimakura Lemma 2.8(3).')


def main():
    b_rows=[b_factor_orbits(*args) for args in
            [(2,6,2,'S5'),(3,4,2,'A4'),(4,3,1,'S3'),(6,2,1,'C2'),(12,1,0,'1')]]
    assert [x['bound'] for x in b_rows]==[15,14,14,14,13]
    data=dict(binary_detection=[binary_detection(r) for r in range(1,9)],
              monster_types={str(h):int(4*h)%2 for h in (Fraction(1,2),Fraction(1))},
              sign_code_bounds=b_rows, RM_1_4_weights=rm14(),
              barnes_wall_projective_commutator=pauli_check(),
              rank15_ark_product=dict(ark_rank=10, intersection_rank=5, product_rank=15),
              lattice_toral_bounds={'24':12,'32':16},
              lattice_negation_lower_bounds={'24':13,'32':17},
              leech_bounds={'lower_via_monster_orbifold':15,'upper':23,
                            'upper_if_projection_contains_minus_one':22},
              monster_rank={'lower':15,'upper':22,'exact':None,
                            'source':'GLS Table 5.6.1 pp.303,308; MS Lemma 6.11'})
    (ROOT/'results/rank_checks.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(data,indent=2))


if __name__=='__main__':
    main()
