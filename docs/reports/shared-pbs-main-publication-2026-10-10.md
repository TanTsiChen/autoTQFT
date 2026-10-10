# Optional PBS command execution on main

This unit builds on the independent local-command foundation `6783e1b07` and
assembles the qualified PBS implementation from `2a9d6b236` without requiring
closed #159/#160. C consumes a command and explicit resources; it does not
select research, estimate numerical work or interpret scheduler outcomes as
scientific conclusions. Local execution remains available without cluster setup.

PBS profiles are private runtime configuration. Login hosts are not compute
destinations; remote theory and numerical host selections cannot overlap.
The operation preserves scheduler identity, explicit walltime, command exit
facts and original output locations through interrupted submission and reconnect.
The caller chooses work and releases completed or explicitly stopped allocations.

The main assembly passes 72 local/PBS controls and all 28 privacy self-tests.
It preserves main's two newer privacy controls while adding six cluster-profile
controls. Environment checks and operating guidance distinguish the selected
host's shared scientific environment and native library threading from job-wide
CPU enforcement. No concrete endpoint, account or machine capacity is published.

The retained [theory/PBS qualification](shared-pbs-theory-qualification-2026-10-08.md)
is earlier real-cluster evidence, not a new cluster run on this assembly. Current
tests cover native-command construction, scheduler state, lost responses, result
reuse, explicit stop and refusal without scientific misclassification. Exact
commands and logs remain in the existing split-delivery work record; fixtures
remove their temporary artifacts and original scientific evidence is retained.
