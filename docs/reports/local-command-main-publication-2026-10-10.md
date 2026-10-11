# Independent local commands on main

This publication supplies the complete local-command implementation on main
`e0a501f2a`, selected from the qualified `2a9d6b236` source. It replaces the
unmerged foundation dependency of the earlier PBS review; neither closed PR
#159 nor #160 is merged. Their original sources and validation remain retained.

The caller owns science, dependency order and concurrency. C owns one named
command, declared occupation, process lifetime, inspection and explicit stop.
Temporary occupation leaves a request waiting; exceeding the configured pool
requires review rather than scientific rejection. No inference, estimator,
workflow scheduler, automatic resubmission or wall-time kill is added.

All 48 local process controls pass on this assembly. They cover simultaneous
submissions, startup races, waiting and withdrawal, allocation changes, child
processes, driver/client loss, termination, reconnecting and retained costs.
The scientific command and state formats are unchanged. PBS and the ordinary-
file research adapter are separate consumers and separate publications.

Run the controls with the qualified Python environment:

```sh
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -B -m unittest -v autotqft.execution.local_test
```

Existing environments are reused with independent disposable test roots.
The source and results are retained in the existing numerical split-delivery
work record. Private runtime configuration and active scientific jobs are not
changed. This publication is not numerical release or full-chain acceptance.
