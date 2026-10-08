# Harness architecture and the project boundary

This is a navigation aid for the pinned `dsh-v0.1.2-rc.1`, not a catalogue
of enabled autoTQFT capabilities. Consult the pinned
[upstream architecture](https://github.com/deepseek-ai/deepseek-harness/blob/a66e4702047846cdaa10c66c9d3df3951f5ea70d/docs/architecture.md)
when changing a harness integration. The project owns its
[integration](../../../../integrations/dsh/README.md) and
[scientific stages](../../../../docs/ARCHITECTURE.md#2-live-owners), not another
harness or a matching stack of research-agent services.

## Composition facts needed here

A profile selects ordered bundles; each bundle supplies plugin configuration.
Composition applies bundle layers, profile overrides, home overrides and then
command-line patches. A replacement config must retain every setting still
needed by that row. Plugins provide services and reversible registrations;
dependent plugins wait for their required services. See the pinned
[boot contract](https://github.com/deepseek-ai/deepseek-harness/blob/a66e4702047846cdaa10c66c9d3df3951f5ea70d/packages/boot/app-boot/README.md)
for exact layer and reload behavior.

The upstream CLI owns application launch. The project launcher prepares the
selected profile and invokes that CLI; a Python scientific worker is not a
second harness launcher. Upstream SDK, subagent, workflow, memory or job
services do not thereby become project tools or release requirements.

## Trace the actual category consumer

1. [`launch.ts`](../../../../integrations/dsh/packages/bundle/src/launch.ts)
   selects the profile, model configuration, scratch roots and allowed skills.
2. The project bundle's [worker bridge](../../../../integrations/dsh/packages/bundle/src/worker.ts)
   connects the Python worker; [tools](../../../../integrations/dsh/packages/bundle/src/tools.ts)
   expose program verbs and [policy](../../../../integrations/dsh/packages/bundle/src/policy.ts)
   controls their availability and execution.
3. [`dshworker.py`](../../../../prototype/autotqft/dshworker.py) dispatches the
   selected program. Theory completion, exact verification, scoped identity
   and evidence remain with their existing scientific owners.
4. [Accounting](../../../../integrations/dsh/packages/bundle/src/accounting.ts)
   records the run; it does not turn model text, tool success or session
   completion into a positive category proof.

The project disables general base tools. Method development uses the worker's
explicitly granted confined execution, not an upstream shell or subagent
service. Other research roles retain separate prepared inputs and tools;
see the [developer guide](../../../../integrations/dsh/docs/DEVELOPER_GUIDE.md)
before changing shared composition.

## Context and evidence

The trace above describes the implemented adapter, not required successor API
shapes. Theory's [research/host boundary](../../../../docs/design/theory-development-execution-plan.md#theory-research-and-the-dsh-adapter)
and the [shared editing rule](../../../../docs/FULLCHAIN_PARALLEL_WORK.md#shared-host-adapter-changes)
govern bounded reconstruction. They neither change current tool permissions nor
require another harness, universal context or domain-specific Worker fork.

Upstream model context is reconstructed from durable session events; live
plugin events are a different interface. Read the pinned
[event map](https://github.com/deepseek-ai/deepseek-harness/blob/a66e4702047846cdaa10c66c9d3df3951f5ea70d/docs/event-producer-consumer.md)
before adding interception or context. Preserve the run's actual input and
output history. That history supports research accounting, not mathematical
validity, independent verification or physical qualification.
