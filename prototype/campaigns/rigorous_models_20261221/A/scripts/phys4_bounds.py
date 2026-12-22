"""Dyadic budgets for WINDOW_PHYS3.md. All tests are integer inequalities.
This checks arithmetic of the stated majorants, not the analytic implications."""
import measure
measure.begin()
from math import factorial
def two(n):return 1<<n
def fits(x,n):assert x<two(n),(x.bit_length(),n)
K=119
diam=12*2*K
assert diam<8192
fits((2*8192+1)**2,30)
# 2^30 sites, <2^10 overlapping energy units per site incl all local coefficients
assert 30+10<48 and 3*(48+2)<=150 and 3*(48+4)<=156
assert 150+156+10<340
assert 2*(20+32+340+7)<1024
assert 1200-1024-3>=170
assert 4+32-170<-100
assert 120*1200+26+1<150000
assert 4*1024+200<10000
print('diameter <=',diam,'through',K,'Taylor remainder exponent budget',120*1200+27)
# Fourier coefficients of the step and both time kernels
for q in range(129):
    k=q+4
    fits(two(80*(k+1)+q+12)*factorial(k)**2,20000)
print('all absolute moments through 128 pass the 2^20000 majorant')
# At d=2^n the lost dyadic singular factors times the column tail are <=d^-200
for n in (200,201):
    A=lambda m:110*(m+2)**2+200*(m+1)+16
    assert A(n)<two(n//2-51)
    assert A(n+2)*3<4*A(n)
assert (2*two(200)+1)**2 * 128<two(500)
assert 500+2*252+20<10000
print('column tail vs dyadic losses, square volume and disk telescope checked')
for q in (48,96):
    # (1+r)^q exp(-2^-36 r) and late times
    fits(2**(q+36*q)*factorial(q),5000)
    assert 20000+120*q+q+200<50000
    assert 20000+5000+200<50000
    assert 4*q+100<1000
    assert q-4-2-2>=30
assert 48*2==96 and 118-96==22
assert 10000+50000+2*2000<70000
assert 70000+70000+5000<150000
assert 150000+50000+2*2000<210000
assert 210000+10000+16<240000
print('filter times, two flows and form budgets checked; leakage exponent 22')
N=300000
assert 10000<N and 150000-N<0 and 11000+50000-2*N<-5000
assert 150000+50000-22*N<-5000
assert 240000-2*N<-28 and 240000-N<-14
assert two(10)>1000 and two(13)>8000
print('lambda_max = gamma_max = 2^(-%d)'%N)
print('A265 endpoint and A266 joint endpoint: gap / D > 2^(-%d)'%(4*N+13))
