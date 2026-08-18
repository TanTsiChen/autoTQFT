# Number-Conserving Spinless-Fermion Operator Adapter

For a directed term `J * c_j^dagger * c_i`, require source `i` occupied and
destination `j` empty. In canonical mode order the output coefficient is

\[
J(-1)^{\sum_{\min(i,j)<k<\max(i,j)}n_k}.
\]

This is obtained by applying annihilation and creation separately; merely
flipping two occupation bits is invalid. Density interactions remain diagonal
and carry no exchange sign. Preserve every periodic-image channel before
coefficient aggregation, including boundary-wrapping and complex hoppings.

The smoke gate compares nearest, long-range, boundary-wrapping, and complex
hoppings plus interaction diagonals against an independently assembled dense
second-quantized reference. It also checks particle number and Hermiticity.
The implementation records the canonical-to-row mapping hash used by the
action.
