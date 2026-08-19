# Testing Contract

Before production, test the selected vertical slice at four levels:

1. unit tests for canonical maps, local operator actions, formula helpers, and
   serialization;
2. property tests for Hermiticity, symmetry actions, normalization,
   orthogonality, phase/gauge covariance, and round-trip mappings;
3. a smallest legal smoke run that exercises the real source, environment,
   artifact writers, and validators; and
4. production readback tests over every required payload and cross-file field.

Where feasible, a small dense reference validates a matrix-free operator or
contraction. Dense validation is a test-only fallback and does not authorize a
dense production representation. Every negative path preserves the exact
failure status; tests must not turn an unsupported or resource-limited path
into a pass.
