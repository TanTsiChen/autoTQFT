/** Credential boundary tests use synthetic, unsigned tokens and no network. */
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { homedir, tmpdir } from 'node:os'
import { join } from 'node:path'
import { Context } from '@deepseek-ai/cordis'
import { credentialKey, credentialRef } from '@deepseek-ai/dsh-credentials'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { CodexHomeCredentials, localCodexHome, readCodexGrant } from '../src/codex-home-auth.js'
import { parse, routes } from '../src/launch.js'

const roots: string[] = []
const CODEX = credentialKey('llm-pi-ai', 'openai-codex')
const REFRESH = 'fixture-refresh-must-stay-private'
const ID = 'fixture-id-must-stay-private'
const API = 'fixture-api-key-must-not-be-used'
const token = (exp = Math.floor(Date.now() / 1000) + 3600) => ['fixture', Buffer.from(JSON.stringify({ exp, 'https://api.openai.com/auth': { chatgpt_account_id: 'fixture-account' } })).toString('base64url'), 'unsigned'].join('.')

function fixture(access = token()) {
  const root = mkdtempSync(join(tmpdir(), 'autotqft-auth-test-'))
  roots.push(root)
  const home = join(root, 'local-home')
  mkdirSync(home)
  const raw = JSON.stringify({ auth_mode: 'chatgpt', OPENAI_API_KEY: API, tokens: { access_token: access, refresh_token: REFRESH, id_token: ID } })
  writeFileSync(join(home, 'auth.json'), raw)
  return { home, raw, access }
}

afterEach(() => { vi.unstubAllEnvs(); for (const root of roots.splice(0)) rmSync(root, { recursive: true, force: true }) })

describe('read-only local Codex authentication', () => {
  it('rejects the retired calibration flag instead of treating it as a new task', () => {
    expect(() => parse(['--s1-task'], {})).toThrow('--s1-task is retired')
    expect(parse(['A new explicit question'], {})).toMatchObject({ task: 'A new explicit question' })
  })

  it.each(['finite-symmetry', 'free-exploration', 'lattice-proposal', 'proposal-check', 'numerical-study', 'target-comparison'])('shares overridable project model defaults with %s', (program) => {
    expect(parse(['--program', program], {})).toMatchObject({ program, model: 'gpt-6-astra', effort: 'max' })
    const env = { AUTOTQFT_DSH_MODEL: 'local-model', AUTOTQFT_DSH_EFFORT: 'local-effort', AUTOTQFT_DSH_ROUTE: 'local-provider' }
    expect(parse(['--program', program], env)).toMatchObject({ model: 'local-model', effort: 'local-effort', route: 'local-provider' })
    expect(parse(['--program', program, '--model', 'selected-model', '--effort', 'selected-effort', '--route', 'selected-provider'], env))
      .toMatchObject({ model: 'selected-model', effort: 'selected-effort', route: 'selected-provider' })
    // An explicit empty effort opts into the selected provider's default;
    // the launcher must not silently choose that behavior when it is omitted.
    expect(parse(['--effort', ''], {})).toMatchObject({ model: 'gpt-6-astra', effort: '' })
  })

  it.each([false, true])('preserves selected relay effort whether its model was seeded (%s)', (seeded) => {
    vi.stubEnv('AUTOTQFT_CODEX_BASE_URL', 'https://relay.invalid')
    vi.stubEnv('AUTOTQFT_CODEX_MODEL', seeded ? 'gpt-6-astra' : 'another-model')
    const provider = routes('relay-openai', 'gpt-6-astra', 'max')['relay-openai']
    expect(provider.models.find(m => m.id === 'gpt-6-astra')).toMatchObject({ reasoningEfforts: { max: 'max' } })
    expect(routes('relay-openai', 'replacement-model', 'operator-level')['relay-openai'].models.find(m => m.id === 'replacement-model'))
      .toMatchObject({ reasoningEfforts: { 'operator-level': 'operator-level' } })
  })

  it('selects transport locally without changing model, reasoning effort or provider defaults', () => {
    expect(parse([], {})).toMatchObject({ transport: '', model: 'gpt-6-astra', effort: 'max' })
    for (const transport of ['', 'auto', 'sse', 'websocket', 'websocket-cached']) {
      const env = { AUTOTQFT_DSH_TRANSPORT: transport }
      expect(parse([], env)).toMatchObject({ transport, model: 'gpt-6-astra', effort: 'max' })
      expect(parse(['--transport', 'sse'], env)).toMatchObject({ transport: 'sse', task: '' })
      expect(parse(['--transport', ''], env).transport).toBe('')
    }
    expect(() => parse([], { AUTOTQFT_DSH_TRANSPORT: 'unsupported' })).toThrow('must be empty')
    expect(() => parse(['--transport', 'unsupported'], {})).toThrow('must be empty')
    expect(() => parse(['--transport'], {})).toThrow('missing value')
    expect(parse(['--transport', 'sse'], { AUTOTQFT_DSH_TRANSPORT: 'unsupported' }).transport).toBe('sse')
  })

  it('passes transport only to the selected provider while preserving native authentication', () => {
    vi.stubEnv('ANTHROPIC_BASE_URL', 'https://anthropic.invalid')
    vi.stubEnv('AUTOTQFT_ANTHROPIC_MODEL', 'ambient-model')
    vi.stubEnv('AUTOTQFT_CODEX_BASE_URL', 'https://relay.invalid')
    vi.stubEnv('OPENAI_API_KEY', API)
    expect(routes('openai-codex', 'gpt-6-astra', 'max', 'sse')).toEqual({
      'openai-codex': { transport: 'sse', models: [{ id: 'gpt-6-astra', input: ['text', 'image'], reasoningEfforts: { max: 'max' } }] },
    })
    const selected = routes('relay-openai', 'gpt-6-astra', 'max', 'sse')
    expect(selected['relay-openai']).toMatchObject({ transport: 'sse', api: 'openai-responses' })
    expect(selected['relay-anthropic']).not.toHaveProperty('transport')
    expect(routes('openai-codex', 'gpt-6-astra')['openai-codex']).not.toHaveProperty('transport')
  })

  it('declares image input for the project model and keeps other model capabilities explicitly selectable', () => {
    expect(parse([], {})).toMatchObject({ inputModalities: 'auto' })
    const env = { AUTOTQFT_DSH_INPUT_MODALITIES: 'text' }
    expect(parse([], env).inputModalities).toBe('text')
    expect(parse(['--input-modalities', 'text,image'], env)).toMatchObject({ inputModalities: 'text,image', task: '' })
    expect(() => parse(['--input-modalities', 'video'], {})).toThrow('must be auto')
    expect(() => parse([], { AUTOTQFT_DSH_INPUT_MODALITIES: 'image' })).toThrow('must be auto')
    expect(() => parse(['--input-modalities'], {})).toThrow('missing value')
    expect(routes('openai-codex', 'gpt-6-astra', 'max')['openai-codex'].models[0].input).toEqual(['text', 'image'])
    expect(routes('openai-codex', 'gpt-6-astra', 'max', '', 'text')['openai-codex'].models[0].input).toEqual(['text'])
    expect(routes('openai-codex', 'another-model')['openai-codex'].models[0]).not.toHaveProperty('input')
    expect(routes('openai-codex', 'another-model', '', '', 'text,image')['openai-codex'].models[0].input).toEqual(['text', 'image'])
    vi.stubEnv('AUTOTQFT_CODEX_BASE_URL', 'https://relay.invalid')
    vi.stubEnv('AUTOTQFT_CODEX_MODEL', 'seeded-model')
    vi.stubEnv('ANTHROPIC_BASE_URL', 'https://anthropic.invalid')
    vi.stubEnv('AUTOTQFT_ANTHROPIC_MODEL', 'ambient-model')
    const selected = routes('relay-openai', 'gpt-6-astra', 'max')
    expect(selected['relay-openai'].models.find(m => m.id === 'gpt-6-astra')?.input).toEqual(['text', 'image'])
    expect(selected['relay-openai'].models.find(m => m.id === 'seeded-model')).not.toHaveProperty('input')
    expect(selected['relay-anthropic'].models[0]).not.toHaveProperty('input')
    vi.stubEnv('AUTOTQFT_CODEX_MODEL', 'gpt-6-astra')
    expect(routes('relay-openai', 'gpt-6-astra')['relay-openai'].models[0].input).toEqual(['text', 'image'])
  })

  it('uses an explicit home, then CODEX_HOME, then the standard local home', () => {
    expect(localCodexHome({ AUTOTQFT_CODEX_HOME: '/fixture/selected', CODEX_HOME: '/fixture/current' })).toBe('/fixture/selected')
    expect(localCodexHome({ CODEX_HOME: '/fixture/current' })).toBe('/fixture/current')
    expect(localCodexHome({})).toBe(join(homedir(), '.codex'))
    expect(localCodexHome({ AUTOTQFT_CODEX_HOME: '~/fixture' })).toBe(join(homedir(), 'fixture'))
  })

  it('provides only a short-lived access grant to the native Codex provider, reopening after renewal', async () => {
    const { home, raw, access } = fixture()
    const ctx = new Context()
    const service = new CodexHomeCredentials(ctx, home)
    try {
      const grant = await ctx.credentials.readRecord(CODEX)
      expect(grant).toMatchObject({ kind: 'grant', payload: { type: 'oauth', access, refresh: '' } })
      expect(JSON.stringify(grant)).not.toMatch(new RegExp(`${REFRESH}|${ID}|${API}|${home}`))
      expect(readFileSync(join(home, 'auth.json'), 'utf8')).toBe(raw)
      const renewed = token(Math.floor(Date.now() / 1000) + 7200)
      writeFileSync(join(home, 'auth.json'), JSON.stringify({ auth_mode: 'chatgpt', tokens: { access_token: renewed } }))
      expect(await service.readRecord(CODEX)).toMatchObject({ payload: { access: renewed } })
      expect(await service.readRecord(credentialKey('llm-pi-ai', 'openai'))).toBeUndefined()
      vi.stubEnv('OPENAI_API_KEY', API)
      expect(await service.resolve(credentialRef('OPENAI_API_KEY'))).toBeUndefined()
      const metadata = JSON.stringify([await service.describeRecord(CODEX), await service.listRecords()])
      expect(metadata).not.toContain(access)
      expect(metadata).not.toContain(home)
    } finally { await ctx.fiber.dispose() }
  })

  it('refuses renewal, write and logout without executing a refresh callback or changing the login', async () => {
    const { home, raw } = fixture()
    const ctx = new Context()
    const service = new CodexHomeCredentials(ctx, home)
    const mutate = vi.fn()
    try {
      for (const operation of [
        service.modifyRecord(CODEX, mutate), service.deleteRecord(CODEX),
        service.set(credentialRef('OPENAI_API_KEY'), API), service.unset(credentialRef('OPENAI_API_KEY')),
      ]) await expect(operation).rejects.toMatchObject({ code: 'CODEX_AUTH_READ_ONLY' })
      expect(mutate).not.toHaveBeenCalled()
      expect(readFileSync(join(home, 'auth.json'), 'utf8')).toBe(raw)
    } finally { await ctx.fiber.dispose() }
  })

  it('redacts unavailable and malformed input diagnostics, and never falls back to an API key', async () => {
    const { home } = fixture()
    const invalid = [REFRESH, '{}', 'null', JSON.stringify({ auth_mode: 'api_key', OPENAI_API_KEY: API }), JSON.stringify({ auth_mode: 'chatgpt', tokens: { access_token: REFRESH } }), JSON.stringify({ auth_mode: 'chatgpt', tokens: { access_token: ['fixture', Buffer.from('{"exp":"bad"}').toString('base64url'), 'unsigned'].join('.') } })]
    for (const raw of invalid) {
      writeFileSync(join(home, 'auth.json'), raw)
      await expect(readCodexGrant(home)).rejects.toMatchObject({ code: 'CODEX_AUTH_INVALID' })
      const error = await readCodexGrant(home).catch(e => e as Error)
      expect(String(error)).not.toMatch(new RegExp(`${REFRESH}|${API}|${home}`))
    }
    rmSync(join(home, 'auth.json'))
    await expect(readCodexGrant(home)).rejects.toMatchObject({ code: 'CODEX_AUTH_UNAVAILABLE' })
  })

  it('fails before network refresh when the access token is expired or about to expire', async () => {
    for (const delta of [-60, 60, 300]) {
      const { home, raw } = fixture(token(Math.floor(Date.now() / 1000) + delta))
      await expect(readCodexGrant(home)).rejects.toMatchObject({ code: 'CODEX_AUTH_EXPIRED' })
      expect(readFileSync(join(home, 'auth.json'), 'utf8')).toBe(raw)
    }
  })

  it('uses the native Codex route without copying ambient relay endpoints or credentials into settings', () => {
    vi.stubEnv('ANTHROPIC_BASE_URL', 'https://relay.invalid')
    vi.stubEnv('AUTOTQFT_CODEX_BASE_URL', 'https://relay.invalid')
    vi.stubEnv('OPENAI_API_KEY', API)
    vi.stubEnv('AUTOTQFT_CODEX_HOME', '/fixture/private-home')
    const codex = routes('openai-codex', 'operator-selected-model', 'max')
    expect(codex).toEqual({ 'openai-codex': { models: [{ id: 'operator-selected-model', reasoningEfforts: { max: 'max' } }] } })
    expect(routes('relay-openai', 'relay-model')['relay-openai']).toMatchObject({ apiKeyEnv: 'OPENAI_API_KEY', baseURL: 'https://relay.invalid' })
  })
})
