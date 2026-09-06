# Authoring a dsh plugin or bundle (condensed from `docs/user/develop/basic/publish.md`, `docs/cordis-tutorial/01-first-plugin.md`, `07-into-the-harness.md`, `docs/cookbook/adding-a-package.md`, `docs/cookbook/adding-a-tool.md` at `dsh-v0.1.2-rc.1`)

autoTQFT authors **out-of-tree bundles** (installed into a profile), not
in-repo `packages/*` workspaces. The in-repo invariants are listed last for
completeness only.

## Out-of-tree bundle

```
autotqft-dsh-bundle/
├── package.json        # declares dsh.bundle
├── cordis.patch.yml    # the layer applied when a profile lists this bundle
└── index.js            # plugin modules the patch rows reference (ESM)
```

`package.json`:

```json
{
  "name": "autotqft-dsh-bundle",
  "version": "0.1.0",
  "type": "module",
  "main": "index.js",
  "files": ["index.js", "cordis.patch.yml"],
  "dsh": { "bundle": { "patch": "./cordis.patch.yml" } },
  "peerDependencies": { "@deepseek-ai/cordis": "*" }
}
```

`cordis.patch.yml` rows reference the package by name so Node resolution
finds the installed code; a bundle may also override base rows by `id`
(restating the whole `config`):

```yaml
- insert:
    - id: mcp-autotqft
      name: '@deepseek-ai/dsh-mcp-client'
      config: { serverName: autotqft, transport: stdio, command: python, args: ['-m', 'autotqft_dsh.mcp_server'] }
    - id: autotqft-policy
      name: autotqft-dsh-bundle
- id: system-prompt
  config:
    persona: >-
      You are an untrusted proposer inside autoTQFT. ...
```

Install and verify:

```sh
dsh plugin --profile autotqft add ./autotqft-dsh-bundle    # first use initializes the profile with @deepseek-ai/dsh-base
dsh --profile autotqft --dump-config                         # shows a "# == autotqft-dsh-bundle" layer
dsh --profile autotqft "task"                                # if the bundle mounts headless rows
dsh plugin --profile autotqft remove autotqft-dsh-bundle
```

A package without `dsh.bundle` installs as a plain library and activates
no layer. Profiles are never hand-written; `dsh plugin` maintains them.

## Minimal plugin module

```js
export const name = 'autotqft-policy'
export const inject = ['tools']

export function apply(ctx) {
  ctx.on('tools/pre-execute', async (exec, next) => {
    if (exec.name.startsWith('mcp__autotqft__') && !allowed(exec)) {
      return { kind: 'deny', reason: 'Denied by autoTQFT firewall.' }
    }
    return next()
  })
}
```

Rules: named exports only for function plugins (no default export);
`inject` names required services, `ctx.get(name)` reads optional ones; every
registration through `ctx.on`/`ctx.effect`/registry `register()` returns a
disposer; waterfall listeners call `next()` unless they own the decision;
deployment-varying values are validated `Config` fields (schemastery), not
constants; misconfiguration fails loud at load.

## Tool definition contract (`defineTool`)

```ts
ctx.tools.register(defineTool({
  name: 'read_file',
  description: 'Read a file from disk.',
  parameters: { path: { type: 'string', required: true, description: 'Absolute path' }, limit: { type: 'number' } },
  output: { schema: { type: 'string' }, render: (_args, value) => [{ type: 'text', text: value }] },
  async execute(args, exec) { return readFile(args.path, { encoding: 'utf8', signal: exec.signal }) },
}))
```

Args are validated before `execute`; return exactly the canonical value;
throw for infrastructure failures; honor `exec.signal`; keep presenters pure;
background work goes through `ctx.jobs.start()`. For a package shipped in
the dsh repository, also register it in `scripts/gen-tool-catalog.ts`.

## Loading a local plugin without packaging

```yaml
# extra.patch.yml
- insert:
    - id: greet
      name: ./greet-tool.ts
```

`dsh --profile web --patch ./extra.patch.yml`; relative names resolve beside
the patch file. From a source checkout the Cordis tutorial launcher is
`node --import tsx ../../vendor/cordis/bin.js` over a `cordis.yml`.

## In-repo workspace package invariants (only if contributing upstream)

`packages/<group>/<pkg>/` with `package.json` (`private: true`, root version,
`type: module`, `main: lib/index.js`, `types: lib/types/index.d.ts`,
`exports["."]` types/default into `lib`, `@deepseek-ai/cordis` in both
peer and dev dependencies, dsh peers mirrored in dev,
`@deepseek-ai/schemastery` in dependencies when Config is used, `files`
exactly the emitted artifacts), `tsconfig.json` extending
`../../../tsconfig.base.json`, `src/index.ts`, bilingual README triplet.
Register in exactly one of `tsconfig.host.json` or `tsconfig.client.json`.
Every non-trivial change needs an Agent Note under `.agents/notes/`.
Verification: `pnpm run doc-sync`, `constraints`, `typecheck`, `lint`,
`build`, `hygiene`; tests by surface (`test`, `test:coverage` per-file 100%,
`test:e2e` with `DEEPSEEK_API_KEY`, `test:snapshot`, `test:web`).
