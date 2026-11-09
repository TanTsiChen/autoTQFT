#!/usr/bin/env python3
"""Recompute small-array summaries from the delivered data; no new physics run."""
import json
from pathlib import Path
import numpy as np

CASE = Path(__file__).resolve().parent


def decode(value):
    if isinstance(value, dict):
        if set(value) == {'real', 'imag'}:
            return complex(value['real'], value['imag'])
        return {key: decode(item) for key, item in value.items()}
    if isinstance(value, list):
        return [decode(item) for item in value]
    return value


def load(name):
    return decode(json.loads((CASE / name).read_text()))


def inspect():
    states = load('evidence/0020/finite_H_results.json')['states']
    zero = sorted((s for s in states if s['M'] == 0), key=lambda s: s['E'])
    magnetic = min(s['E'] for s in states if s['M'] == 1)
    overlap = load('evidence/0021/two_cut_overlap_analysis.json')
    X = np.array(overlap['X21'])
    G1 = np.array(overlap['row_candidate_gram'])
    G2 = np.array(overlap['column_candidate_gram'])
    coefficients = overlap['source_to_candidate_coefficients']
    C1, C2 = np.array(coefficients['row']), np.array(coefficients['column'])
    G = np.array(overlap['source_gram'])
    np.testing.assert_allclose(X, C2.conj().T @ G @ C1, atol=1e-14, rtol=0)
    np.testing.assert_allclose(G1, C1.conj().T @ G @ C1, atol=1e-14, rtol=0)
    np.testing.assert_allclose(G2, C2.conj().T @ G @ C2, atol=1e-14, rtol=0)
    branch = next(b for b in overlap['phase_fixed_branches']
                  if b['anchor_row'] == 0 and b['anchor_column'] == 0)
    fixed = np.array(branch['matrix'])
    phi = (1 + np.sqrt(5)) / 2
    S_fib = np.array([[1, phi], [phi, -1]]) / np.sqrt(1 + phi**2)
    S_semion = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
    return {
        'scope': 'Arithmetic on completed finite data; not a phase classifier.',
        'lowest_energy': zero[0]['E'],
        'pair_width': zero[1]['E'] - zero[0]['E'],
        'next_singlet_minus_upper_pair': zero[2]['E'] - zero[1]['E'],
        'first_magnetic_minus_lowest': magnetic - zero[0]['E'],
        'within_cut_overlap_magnitudes': [float(abs(G1[0, 1])), float(abs(G2[0, 1]))],
        'metric_identity_defect': float(np.linalg.norm(X.conj().T @ np.linalg.solve(G2, X) - G1)),
        'raw_unitarity_defect': float(np.linalg.norm(X.conj().T @ X - np.eye(2))),
        'anchor00_Fibonacci_Frobenius_difference': float(np.linalg.norm(fixed - S_fib)),
        'anchor00_Fibonacci_relative_difference': float(np.linalg.norm(fixed - S_fib) / np.linalg.norm(S_fib)),
        'anchor00_semion_Frobenius_difference': float(np.linalg.norm(fixed - S_semion)),
    }


if __name__ == '__main__':
    print(json.dumps(inspect(), indent=2))
