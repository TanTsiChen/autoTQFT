/** Read fixture bytes for assertions; scientific validation stays in Python.
 * This helper does not grant evidence authority to a local locator.
 */
import * as fs from 'node:fs'
import { basename, dirname, join, resolve } from 'node:path'

export function fixtureFile(path: string): string {
  const index = join(dirname(path), '.materials.json')
  if (fs.existsSync(index)) {
    const ref = JSON.parse(fs.readFileSync(index, 'utf8'))[basename(path)]
    if (ref !== undefined) return resolve(dirname(path), ref.file)
  }
  return path
}

export const readFileSync: typeof fs.readFileSync = ((path: fs.PathOrFileDescriptor, options?: unknown) => {
  if (typeof path === 'string') path = fixtureFile(path)
  return fs.readFileSync(path, options as Parameters<typeof fs.readFileSync>[1])
}) as typeof fs.readFileSync
