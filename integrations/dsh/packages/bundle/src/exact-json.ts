/** Exact integers at our JS boundary; never pass raw-number objects to DSH snapshots. */
const nativeJSON = JSON as typeof JSON & {
  rawJSON(text: string): object
}
const INTEGER = /^-?(?:0|[1-9][0-9]*)$/

/** Keep Python integer tokens outside binary64's safe range for subsequent JSON.stringify. */
export function parseExactJson(text: string): unknown {
  return JSON.parse(text, (_key, value, context?: { source?: string }) => {
    if (typeof value === 'number' && !Number.isSafeInteger(value) &&
      context?.source !== undefined && INTEGER.test(context.source)) return nativeJSON.rawJSON(context.source)
    return value
  })
}

export const EXACT_INPUT_GUIDANCE = 'autoTQFT transport: keep parameter arrays and objects structured. '
  + 'For an integer outside [-9007199254740991,9007199254740991], use {"$integer":"decimal digits"} '
  + 'at that value inside an object payload (for example parameters). Bare unsafe integers are refused. '
  + 'Use ordinary small numbers for slots, versions and other numeric controls. '
  + 'To pass a literal singleton object whose key is $integer or $literal, wrap it as {"$literal":<that object>}. '
  + 'Tool text contains exact JSON; encode large integers when copying values into a tool call. '
  + 'Prefer the existing retained-result/report input_files interfaces for large scientific data.'

/** Decode only the model-facing transport. Native worker arguments/results keep their ordinary JSON contract. */
export function decodeToolArguments(value: unknown): unknown {
  if (typeof value === 'number' && (!Number.isFinite(value) ||
    (Number.isInteger(value) && !Number.isSafeInteger(value)))) {
    throw new Error('invalid_request: unsafe bare JSON number; use {"$integer":"decimal digits"} for an exact integer or an existing file/reference input')
  }
  if (Array.isArray(value)) return value.map(decodeToolArguments)
  if (value === null || typeof value !== 'object') return value
  const object = value as Record<string, unknown>
  if (Object.keys(object).length === 1 && '$integer' in object) {
    if (typeof object.$integer !== 'string' || !INTEGER.test(object.$integer) || object.$integer === '-0')
      throw new Error('invalid_request: $integer must be canonical decimal integer text')
    return nativeJSON.rawJSON(object.$integer)
  }
  let fields = object
  if (Object.keys(object).length === 1 && '$literal' in object) {
    if (object.$literal === null || typeof object.$literal !== 'object' || Array.isArray(object.$literal))
      throw new Error('invalid_request: $literal must wrap an object')
    fields = object.$literal as Record<string, unknown>
  }
  return Object.fromEntries(Object.entries(fields).map(([key, item]) => [key, decodeToolArguments(item)]))
}
