# Optional upstream Python SDK

The SDK is an upstream alternative client, not the current autoTQFT category
launcher or Python scientific worker. The maintained project entrypoint is
[`launch.ts`](../../../../integrations/dsh/packages/bundle/src/launch.ts);
its worker implements project program dispatch, not the SDK session protocol.
Do not add another runner or migrate the research chain merely because this
API exists.

## When an SDK integration is actually needed

Read the selected version's [SDK guide](https://github.com/deepseek-ai/deepseek-harness/blob/a66e4702047846cdaa10c66c9d3df3951f5ea70d/python/sdk/README.md)
and [API implementation](https://github.com/deepseek-ai/deepseek-harness/blob/a66e4702047846cdaa10c66c9d3df3951f5ea70d/python/sdk/src/deepseek_harness/api.py).
[pin.json](pin.json) owns package versions and prerequisites. The SDK launches
the same-version `dsh` subprocess with a selected profile and ordered patches;
it is not an in-process replacement for the harness.

Relevant boundaries of that API:

- `DeepSeekHarness` takes a configuration object or keyword options, not both.
  `dsh_home` or an explicit child `DSH_HOME` is required.
- `cwd` selects the agent workspace; `runtime_cwd` can select the subprocess
  directory. Neither choice establishes scientific input isolation.
- Use the context manager or `close()` to release the owned runtime.
  Reusing a session identifier continues that session's conversation.
- `RunResult` carries response text, the finish reason, root-session events
  and observed notifications. A completed turn is not a verified category.
- The default request timeout is unset. A timeout, process failure or incomplete
  turn is a research nonresult, not a mathematical rejection.

A prospective client must preserve the project profile, scoped tools, allowed
inputs, actual history, accounting and complete-result consumer. Qualify that
whole consumer before cutover. This reference neither implements such a client
nor requires it for the first theory-framework release. The current
[operator guide](../../../../integrations/dsh/docs/OPERATOR_GUIDE.md) remains
the source of project run commands.
