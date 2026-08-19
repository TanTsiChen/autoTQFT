# Number-Conserving Occupation Operator Adapter

Act directly on fixed-charge occupation configurations. Density terms are
diagonal; hopping terms test source occupation and destination vacancy, create
the mapped configuration, and accumulate the resolved complex coefficient.
Preserve periodic-channel multiplicity before aggregation.

For bosons no fermionic sign is inserted. A fermionic specialization must
declare and test its canonical mode order and parity convention separately.
Validate particle-number preservation, Hermiticity, and agreement with a small
independent dense reference.
