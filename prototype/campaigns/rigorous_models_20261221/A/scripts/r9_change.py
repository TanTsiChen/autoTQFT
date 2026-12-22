"""Exact candidate suffix weights for the exclusion walk before fixing coefficients."""
import measure
measure.begin()
from fractions import Fraction as Q
from math import ceil
for n in [Q(4,7),Q(3,5),Q(5,8),Q(12,19),Q(16,25),Q(9,14),Q(13,20),Q(2,3)]:
    z=[Q(3,2)*n**(2*i) for i in range(6)]+[Q(109,4)*n**12]
    tot=sum(z)
    beta=sum(i*t for i,t in enumerate(z))/tot
    print(n,'activity * 1000',ceil(1000*tot),'influence * 1000',ceil(1000*beta),'terminal inverse',ceil(n**-12))
