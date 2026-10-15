# Ordinary-file research context continuation

Issue [#302](https://github.com/TanTsiChen/autoTQFT/issues/302) follows the ninth
benchmark's repeated unchanged-input reads across eleven waiting invocations.
The original jobs remained intact. The existing file host saved a handoff and
scientific workspace but restarted the model conversation after every pause.

The pinned DSH headless entry always creates an agent. The native agent registry
already supplies creation and resume, so this change uses those public APIs in
a thin ordinary-file invocation adapter. It does not modify DSH, scientific
Workers, numerical algorithms, command ownership or research decisions.

The existing Python host selects the latest same-role native context, carries
its saved review note, and revisits original output. The launcher keeps a fresh
invocation directory, checks the same workspace/read/execution grants, and uses
the original native home. One growing native log holds conversation context;
per-invocation receipts contain identity and event offsets. Scientific products
remain ordinary files. A final delivery is read without starting another turn.
Older invocations without native context still use their original handoff.

Numerical and target-aware comparison contexts are separately selected. A
changed grant set cannot silently import another context. An operator can
start fresh research with explicitly selected files. Historical tool output is
not current job state; original data remain available to reread. No read quota,
new memory service, job registry or mandatory scientific path is introduced.

Initial focused qualification passes 55 Python host/invocation tests, five
TypeScript file-host checks and five native launcher controls. The latter cover
fresh absolute/relative grants, continuation after plain/pause returns,
retained tool context after actual command submission, one original job,
unchanged home/session identity, and refusal after changed read grants. The
first native attempt lacked the local package-manager PATH; the controls passed
after supplying the existing qualified runtime. No project change was made to
compensate for that test-environment error.

Real-agent continuation efficiency and remote-job receiving remain to be
qualified on this implementation. Fewer tool calls alone would not establish
useful continuation, and this host change does not qualify a numerical phase,
method-selection capability or release #136.
