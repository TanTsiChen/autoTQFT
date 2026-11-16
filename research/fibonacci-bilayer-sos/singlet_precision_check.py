"""Independent controls for the physical scalar error budget and residual-square endpoints."""
from fractions import Fraction as F
import math
import unittest

import numpy as np
from singlet_precision import frame_errors,precise_mean
from singlet_coordinates import MOMENTA, ZERO, Layer, SmallLayer
from singlet_residual_certificate import raw_action
from singlet_tight_certificate import endpoints


class PrecisionChecks(unittest.TestCase):
    def test_square_against_known_spectra(self):
        vals=[F(-48),F(-239,5),F(-46),F(-41)]
        for eps in (F(0),F(1,10000),F(1,1000000),F(1,100000000)):
            weights=[1-3*eps,eps,eps,eps]
            mu=sum(p*e for p,e in zip(weights,vals))
            z=F.from_float(float(mu))
            variance=sum(p*(e-z)**2 for p,e in zip(weights,vals))
            r=F(math.ceil(math.sqrt(float(variance))*10**14)+1,10**14)
            lo,hi,_,_=endpoints(F(-4801,100),F(-47),vals[1],z,F(1),F(1),
                                float(mu-z),2e-15,r)
            self.assertLessEqual(lo,vals[0])
            self.assertLessEqual(mu,hi)
            self.assertLessEqual(lo,hi)
        with self.assertRaises(ValueError):
            endpoints(F(-48),F(-47),F(-49),F(-48),F(1),F(1),0.,1e-14,F(1,100))

    def test_weighted_centered_action(self):
        # Twelve spin halves on each layer keep every relevant matrix small.
        # Both directions and spin three outputs are exercised by the replay.
        b=SmallLayer(Layer(2)); a=Layer(2)
        gen=np.random.default_rng(8125)
        xx={}
        for s in range(3):
            for k in MOMENTA:
                va=b.u[s,k]
                if not va.shape[1]:continue
                n=b.u[s,((-k[0])%3,(-k[1])%4)].shape[1]
                c=gen.normal(size=(va.shape[1],n))+1j*gen.normal(size=(va.shape[1],n))
                xx[s,k]=va @ c
        scale=math.sqrt(sum(np.vdot(x,x).real for x in xx.values()))
        xx={a:v/scale for a,v in xx.items()}
        c=precise_mean(a,b,xx,-17.)
        direct=raw_action(a,b,xx,-17.)
        self.assertLess(abs(c['computed']-direct['linear_real']),c['raw_mean_error'])
        self.assertLess(c['raw_mean_error'],1e-8)
        self.assertLess(c['A_distance'],1e-10)
        # A nonorthonormal frame must not pass validation.
        b.u[0,ZERO].flat[0]+=.1
        with self.assertRaises(ValueError):frame_errors(b)


if __name__=='__main__':
    unittest.main()
