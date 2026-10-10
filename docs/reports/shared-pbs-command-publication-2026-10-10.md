# Optional shared PBS command execution

This increment delivers ordinary PBS command submission, inspection and stop
alongside the local command runner. It does not change numerical algorithms,
research decisions or the scientific product format. Theory and numerical
callers share the implementation; private deployment configuration keeps their
remote physical compute hosts separate. That separation does not apply to the
local development machine.

Local execution remains the default. A caller explicitly chooses an authorized
remote destination and supplies its command, environment and resource needs.
PBS owns remote scheduling; no local occupancy pool is layered over it. Login
hosts are never compute destinations. The caller checks actual permitted host
observations because an empty scheduler queue need not mean an idle host.

C consumes the declared complete command requirement unchanged. It does not
estimate a Hamiltonian, add memory margins, shrink a request from RSS, choose a
method or make a scientific decision. Per-job library thread settings are
distinct from CPU occupation and enforced OS/scheduler limits. Runtime setup
qualifies actual library linkage; it prefers compatible shared binary installs
and does not reinstall an environment for each node or inference session.

The PBS guide documents lifecycle, reconnectable job records, walltime handling,
private configuration and node-local state/scratch versus shared small records.
Remote computation survives a controller disconnect. Transport failure remains
an operational observation, not job completion or a scientific result.

All 72 local/PBS command controls passed. The 26 privacy-scanner controls also
passed, including forced private configuration, private addresses, configured
SSH destinations, harmless examples and non-disclosing diagnostics. CI exercises
the PBS boundary without real cluster credentials. Publication checks and exact
commands are retained in `WORK/numerical-split-delivery-20261010-K9fMU0`.

These mocked scheduler controls complement the retained actual cluster command
evidence; they do not establish six completed DMRG studies or a numerical release.
No private site configuration, account choice, raw scheduler output or remote
runtime path is part of this publication.
