# Agentic category research

[Documentation](../README.md) / [Operation index](../INSTALL_AND_OPERATE.md#operation-index)

Choose a mathematical problem, configure the scientific inputs and inspect the resulting data or methods. Start with [agent setup](agents.md#deepseek-harness-surface).

| Category search | Topics |
| --- | --- |
| **[Start a search](#generated-category-method-research)** | Research question, construction method and first run |
| <a id="selecting-input-files"></a>**[Select the inputs](category-search/inputs.md)** | Original category records, external data and allowed files |
| <a id="execution-permissions-and-resources"></a><a id="worker-requests-and-interruption"></a>**[Run the calculation](category-search/execution.md)** | Resource limits, worker requests and interruption |
| <a id="interpreting-results"></a>**[Interpret the results](category-search/results.md)** | Inspect the evidence and decide how to proceed |
| <a id="category-program-handoff"></a><a id="lattice-research-preference-and-selected-methods"></a>**[Reuse a construction](category-search/handoff.md)** | Transfer results and select methods for lattice research |

## Generated category method research

Use `--program free-exploration` for symmetry constructors and generated
methods under one budget, or `--program method-development` for methods
alone.

The existing
[runtime skill](../../.agents/skills/program-method-development/SKILL.md)
owns the propose/run/validate/feedback/revise loop; its `describe` tool
supplies the actual statement, coordinate conventions and effective limits.
These are the current hosted high-rank/genuine-multiplicity research options,
not the required successor entry or the definition of all theory research.

A person, script or external agent may invoke the same documented headless
entry. It needs no browser or project-internal operator agent. The launcher is
shared across roles, but these two programs expose category research only;
they do not merge lattice/numerical tools or contexts.

**Scope.** The selected question,
allowed inputs and execution grant define the run. The
[host boundary](../design/theory-development-execution-plan.md#theory-research-and-the-dsh-adapter)
separates this operational setup from the independently usable mathematical
tools and products; using the launcher does not make its protocol a core API.
The [later entry design](../design/theory-development-execution-plan.md#research-entry-and-route-choice)
keeps route choice with the human/research agent and leaves domain-local versus
shared placement undecided. These operating commands do not settle that choice.

**Research outputs.** The [product boundary](../ARCHITECTURE.md#research-products-and-maintained-tools)
separates experimental source/results from maintained tools and independent
category proofs. Current method versions and experiments live under the Worker
root's `method-experiments/`, with the existing ledger recording their links.
The [input selectors](category-search/inputs.md) permit inspection and untrusted reuse, not installation in
the core or automatic qualification. Preserve actual generated source and needed
evidence when retiring a run; a summary or Git history cannot replace uncommitted
method bytes. Follow the [work-unit storage lifecycle](execution/export.md#close-completed-work-without-retaining-every-working-copy).

### Choosing a question and starting a run

Choose a specific mathematical question, the complete output profile, selected
inputs, measured/estimated complete-path cost and an ending condition before
launch. Reuse qualified work where it answers that question. A research run
need not produce a new category or solve arbitrary fusion rings; hypotheses,
exact counterexamples and typed nonresults remain useful at their actual scope.
Use the [local route configuration](agents.md#local-codex-login-for-model-tests);
do not put credentials in the question, source or run directory.

From the selected checkout, in the computation's named tmux window:

```sh
source .autotqft/env.local
# Set research_question to the selected mathematical question, not a generic
# instruction to keep searching. Select optional input roots and grants below.
node integrations/dsh/packages/bundle/lib/launch.js --mode run \
  --program free-exploration \
  --run-root "$AUTOTQFT_WORK/dsh-runs/method-$(date +%Y%m%d-%H%M%S)" \
  "${research_question:?Set the selected mathematical question before launch}"
```

The launcher uses the local route/model/effort selection. Known-long work
requires a suitable frozen source and meaningful internal progress under the
[heavy-task rules](execution.md#heavy-computations); an empty/new run root does not
freeze the checkout. `--slots` bounds proposal allocation, not rank or
multiplicity. Every admitted method input, including execution or intake
failure, is accounted even without a total allowance. Omitted `--slots` means
no total count limit; per-call batch bounds do not become total research limits.
The policy's optional `maxValidationRequests` independently limits verification
and comparison. Explicit finite allocations require a total `--slots`.
These settings neither qualify a method nor make the source-blind catalogue
the full theory package. Choose ordinary files/direct tools for research outside
that exposure; supply authorized literature or a literature-capable external
host when it is needed. Do not silently relax a selected blind study.
