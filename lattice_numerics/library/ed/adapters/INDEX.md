# ED Adapter Index

| Adapter ID | Applicability | Contract |
| --- | --- | --- |
| `hardcore_boson_occupation_v1` | Local states empty/occupied with conserved particle number | `lattice_numerics/library/ed/adapters/local_dof/hardcore_boson.md` |
| `spinless_fermion_occupation_v1` | Canonically ordered empty/occupied fermion modes with conserved particle number | `lattice_numerics/library/ed/adapters/local_dof/spinless_fermion.md` |
| `pauli_string_operator_v1` | Qubit/spin local space with resolved Pauli terms | `lattice_numerics/library/ed/adapters/operators/pauli_string_operator.md` |
| `number_conserving_occupation_operator_v1` | Number-conserving hard-core boson or separately reviewed fermion terms | `lattice_numerics/library/ed/adapters/operators/number_conserving_occupation_operator.md` |
| `number_conserving_fermion_operator_v1` | Number-conserving spinless-fermion terms with canonical hopping parity | `lattice_numerics/library/ed/adapters/operators/number_conserving_fermion_operator.md` |
| `translation_permutation_v1` | Canonical periodic label permutation | `lattice_numerics/library/ed/adapters/symmetries/translation_permutation.md` |
| `fermionic_translation_action_v1` | Canonical site permutation lifted with occupied-orbital permutation parity | `lattice_numerics/library/ed/adapters/symmetries/fermionic_translation_action.md` |

Adapters describe representation differences and never own model parameters or
solver controls.
