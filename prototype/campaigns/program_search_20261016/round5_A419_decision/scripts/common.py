"""Exact comparisons shared by the independent A419 computations."""
from fractions import Fraction
from pathlib import Path
import json
import math

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results'
OUT.mkdir(exist_ok=True)
C = (5 + math.sqrt(5)) / 2
LOGC = math.log(C)


def save(name, data):
    (OUT / name).write_text(json.dumps(data, indent=2, sort_keys=True) + '\n')


def covers(exponent, target):
    """Prove target <= c^exponent using integer arithmetic in Q(sqrt(5))."""
    target = Fraction(target)
    if exponent < 0:
        raise ValueError(exponent)
    # Short circuit huge exponents with the smaller integral base 3.
    v, i = 1, 0
    while v < target:
        v *= 3
        i += 1
    if exponent >= i:
        return True
    a, b = 1, 0
    for _ in range(exponent):
        a, b = 5 * a + 5 * b, a + 5 * b
    x = target.numerator * 2**exponent - a * target.denominator
    return x <= 0 or x*x <= 5*b*b*target.denominator**2


def group_row(name, order, classes, evidence, **extra):
    return dict(name=name, order=int(order), classes=int(classes),
                log_ratio=math.log(order)/(classes-1) if classes>1 else None,
                candidate_pass=covers(classes-1, order),
                evidence=evidence, **extra)
