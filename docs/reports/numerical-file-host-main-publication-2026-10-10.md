# Ordinary-file research host on main

This unit builds on local-command foundation `6783e1b07` and assembles the
qualified file/continuation implementation from `eb4c30aab`. It preserves main's
shared Worker lifetime and lattice research changes. Only the optional profile
selection and caller lock cross the shared launcher; scientific functions and
results have no inference-session dependency.

The dedicated `research_host` CLI invokes the existing lattice decision loop
with a numerical study callback. It does not replace the existing `research_loop`
CLI. Two inherited CLI controls now call the entrypoint delivered by this unit;
no legacy command adapter or historical numerical protocol is added.

The assembly passes 29 host/invocation controls, eight ordinary-file controls
and five actual native DSH continuation controls. Native controls use scripted
model responses but real inference-host processes, detached C commands,
return/re-entry and lattice feedback. They cover explicit pause, normal return,
transient failure, account unavailability and interruption without resubmitting
science. They are operational qualifications, not autonomous physics evidence.

TypeScript compilation and the four file-adapter controls pass. The existing
39-test shared Worker suite passes unchanged on repeat. Its initial combined
run had one interpreter-startup timeout; the isolated control and complete
Worker rerun both pass, and the failed log is retained with the successful runs.

Scientific reports and selected source records remain readable independently
of invocation and execution lifetimes. Pending jobs retain their operational
dependencies. Local runtime grants and authentication are not published.
Exact commands and logs remain in the existing split-delivery work record;
test fixtures clean temporary state and the original scientific studies remain
with their existing owners.
