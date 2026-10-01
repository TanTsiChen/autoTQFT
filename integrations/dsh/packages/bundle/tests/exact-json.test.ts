import { describe, expect, it } from 'vitest'
import { realpathSync } from 'node:fs'
import { createRequire } from 'node:module'
import { pathToFileURL } from 'node:url'
import { snapshotJsonValue } from '@deepseek-ai/dsh-util-values'
import { decodeToolArguments, parseExactJson } from '../src/exact-json.js'

describe('our exact JSON boundary (no DSH dependency modifications)', () => {
  it.each(['9007199254740993', '-9007199254740993', '59604644775390625', '1' + '0'.repeat(400)])(
    'keeps the Python integer token %s through render, snapshot and history JSON', token => {
      const original = `{"nested":[{"n":${token}}],"count":2}`
      const value = parseExactJson(original)
      expect(JSON.stringify(value)).toBe(original)
      // DSH stores text content, not the raw-number implementation objects.
      const blocks = [{ type: 'text', text: JSON.stringify(value) }]
      expect(JSON.parse(JSON.stringify(snapshotJsonValue(blocks)))).toEqual(blocks)
    })

  it.each([0, 42, 9007199254740991, -9007199254740991, 0.25])('keeps safe controls numeric (%s)', number => {
    expect(parseExactJson(JSON.stringify({ number }))).toEqual({ number })
  })

  it('decodes only numeric leaves, preserving array/object shape, strings and native worker JSON', () => {
    const input = { slots: 2, parameters: [
      { n: { $integer: '9007199254740993' }, label: '9007199254740993' },
      { n: { $integer: '-59604644775390625' }, nested: [{ $integer: '2' }] },
    ] }
    const original = JSON.stringify(input)
    const decoded = decodeToolArguments(input) as typeof input
    expect(Array.isArray(decoded.parameters)).toBe(true)
    expect(decoded.slots).toBe(2)
    expect(JSON.stringify(decoded)).toBe('{"slots":2,"parameters":[{"n":9007199254740993,"label":"9007199254740993"},{"n":-59604644775390625,"nested":[2]}]}')
    expect(JSON.stringify(input)).toBe(original)
  })

  it('has an unambiguous escape for literal marker objects, without decoding them twice', () => {
    const input = { parameters: [
      { $literal: { $integer: 'not a number' } },
      { $literal: { $literal: { $integer: '9007199254740993' } } },
      { $integer: 'literal with another property', extra: true },
    ] }
    expect(JSON.stringify(decodeToolArguments(input))).toBe('{"parameters":[{"$integer":"not a number"},{"$literal":9007199254740993},{"$integer":"literal with another property","extra":true}]}')
  })

  it.each(['', '+1', '01', '-0', '1.5', '1e3', 'NaN', 'Infinity', '1\n', 3, null])('refuses malformed integer text %s', bad => {
    expect(() => decodeToolArguments({ parameters: [{ $integer: bad }] })).toThrow('invalid_request')
  })

  it.each([null, [], 'text', 4])('refuses malformed literal escape %s', bad => {
    expect(() => decodeToolArguments({ $literal: bad })).toThrow('invalid_request')
  })

  it.each([9007199254740992, -9007199254740992, Infinity, NaN])('refuses already rounded/unsupported bare numeric input %s', bad => {
    expect(() => decodeToolArguments({ parameters: [{ nested: [bad] }] })).toThrow('unsafe bare JSON number')
  })

  it('keeps prototype-looking keys as data', () => {
    const decoded = decodeToolArguments(JSON.parse('{"__proto__":{"n":{"$integer":"9007199254740993"}}}'))
    expect(JSON.stringify(decoded)).toBe('{"__proto__":{"n":9007199254740993}}')
    expect(({} as { n?: unknown }).n).toBeUndefined()
  })
})

it.each(['configured', 'resolved'])('carries exact data through the installed provider and both history routes (%s CLI path)', async spelling => {
  const bin = process.env.AUTOTQFT_DSH_BIN
  if (!bin) throw new Error('provider transport control requires the configured AUTOTQFT_DSH_BIN')
  const executable = spelling === 'resolved' ? realpathSync(bin) : bin
  const moduleUrl = pathToFileURL(createRequire(realpathSync(executable)).resolve('@deepseek-ai/dsh-llm-pi-ai')).href
  const { PiAiAdapter } = await import(/* @vite-ignore */ moduleUrl)
  const raw = '{"slots":2,"parameters":[{"n":{"$integer":"9007199254740993"}},{"n":{"$integer":"59604644775390625"}}]}'
  const resultText = '{"constant":59604644775390625,"received":9007199254740993}'
  const tool = { type: 'toolCall', id: 'exact-call', name: 'exact-method', arguments: JSON.parse(raw) }
  const message = { role: 'assistant', api: 'openai-responses', provider: 'fixture', model: 'fixture',
    content: [tool], stopReason: 'toolUse', timestamp: 0,
    usage: { input: 1, output: 1, totalTokens: 2, cacheRead: 0, cacheWrite: 0,
      cost: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0, total: 0 } } }
  const profiles = new Map([['fixture', { streamIdleTimeoutMs: 1000 }]])
  let context: any
  const degraded: string[] = []
  const adapter = new PiAiAdapter({ profiles: () => profiles, resolveApiKey: async () => undefined,
    onReplayDegrade: ({ reason }: { reason: string }) => degraded.push(reason) })
  // Substitute only the external event source, not any conversion under test.
  adapter.snapshot = { profiles, models: {
    getModel: () => ({ id: 'fixture', provider: 'fixture', input: ['text'], contextWindow: 10000 }),
    streamSimple: async function* (_model: unknown, request: unknown) {
      context = request
      yield { type: 'toolcall_start', contentIndex: 0, partial: message }
      for (const delta of [raw.slice(0, 65), raw.slice(65)])
        yield { type: 'toolcall_delta', contentIndex: 0, delta }
      yield { type: 'toolcall_end', contentIndex: 0, toolCall: tool }
      yield { type: 'done', message }
    },
  } }
  const options = { provider: 'fixture', model: 'fixture', messages: [] }
  const chunks: any[] = []
  for await (const chunk of adapter.stream(options)) chunks.push(chunk)
  expect(chunks.filter(c => c.type === 'tool-call-delta').map(c => c.argumentsDelta).join('')).toBe(raw)
  const block = chunks.find(c => c.type === 'block-end').block
  expect(block.arguments).toBe(raw)
  for (const replayState of [undefined, chunks.find(c => c.type === 'finish').replayState]) {
    const history = [
      { role: 'assistant', source: { kind: 'model', provider: 'fixture', model: 'fixture',
        ...(replayState === undefined ? {} : { replayState }) }, content: [block] },
      { role: 'user', content: [{ type: 'tool-result', toolCallId: 'exact-call', content: [{ type: 'text', text: resultText }] }] },
    ]
    for await (const _ of adapter.stream({ ...options, messages: JSON.parse(JSON.stringify(history)) })) {}
    expect(JSON.stringify(context.messages[0].content[0].arguments)).toBe(raw)
    expect(context.messages[1].content[0].text).toBe(resultText)
  }
  expect(degraded).toEqual([])
})
