# CLI and configuration: upstream versus autoTQFT

Use the [project operator guide](../../../../integrations/dsh/docs/OPERATOR_GUIDE.md)
for an autoTQFT run and [`launch.ts`](../../../../integrations/dsh/packages/bundle/src/launch.ts)
for its actual arguments. The launcher prepares an isolated home/profile,
selects role inputs and invokes the pinned CLI. Launching an upstream
`headless`, `sdk` or `sdk-minimal` profile is not an equivalent category
research run and does not supply project tools, policy or accounting.

## Inspect the selected runtime

The version and dependency coordinates live in [pin.json](pin.json), not a
second list here. With the machine-local executable configured:

```sh
"$AUTOTQFT_DSH_BIN" -V
"$AUTOTQFT_DSH_BIN" --help
```

For an already prepared project home, the upstream
`--profile <name> --dump-config` command inspects the composed tree without
booting it. Treat the output as local configuration: do not publish credential
values or private routes.

The pinned [CLI contract](https://github.com/deepseek-ai/deepseek-harness/blob/a66e4702047846cdaa10c66c9d3df3951f5ea70d/apps/cli/README.md)
owns these distinctions:

- `dsh --profile <name>` starts a profile; `dsh web` selects the web profile.
- `dsh plugin --profile <name> <pnpm args>` manages that profile's packages.
  Installing a package is an environment change, not a required inspection.
- Launcher arguments precede application arguments. Dumping defaults and
  dumping the final composition are different operations.
- Source launch requires the upstream build; a package demo or direct plugin
  mount is not the supported application entrypoint.

Do not install a fresh runtime or float the pin merely to read documentation.

## Configuration and permission boundary

Profiles combine bundle patches with profile, home and launch overrides.
Later config replacement must retain needed keys. Shipped one-shot/stdio
profiles apply configuration at startup; web supports live patch reload.
The pinned [boot documentation](https://github.com/deepseek-ai/deepseek-harness/blob/a66e4702047846cdaa10c66c9d3df3951f5ea70d/packages/boot/app-boot/README.md)
owns the exact rules.

For project runs, the launcher sets telemetry off, copies only selected
skills, constructs role-specific settings and passes the declared overlay.
Credentials and provider/account choices remain machine-local. Consult the
[operating instructions](../../../../docs/INSTALL_AND_OPERATE.md#local-codex-login-for-model-tests);
do not infer the project's model selection from upstream defaults.

The active profile and execution backend determine permissions. An upstream
sandbox description does not establish project input isolation or authorize
additional tools. Inspect the actual project patch and policy before changing
them; source visibility, tool grants and mathematical acceptance are separate.
