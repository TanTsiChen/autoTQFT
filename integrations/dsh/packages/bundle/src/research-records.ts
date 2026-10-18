/** Publish host records completely, preserving exclusive creation or updates.
 * Native conversation persistence and scientific-file validity have other owners.
 */
import { closeSync, fsyncSync, linkSync, mkdtempSync, openSync, renameSync, rmSync, writeFileSync } from 'node:fs'
import { basename, dirname, join } from 'node:path'

export function writeRecord(path: string, text: string, exclusive = false): void {
  const staging = mkdtempSync(join(dirname(path), `.${basename(path)}-`))
  const temporary = join(staging, basename(path))
  try {
    const descriptor = openSync(temporary, 'wx')
    try {
      writeFileSync(descriptor, text)
      fsyncSync(descriptor)
    } finally { closeSync(descriptor) }
    if (exclusive) linkSync(temporary, path)
    else renameSync(temporary, path)
  } finally {
    // Publication is the commitment. Cleanup cannot revoke it or replace the
    // original write/flush/publication error when no commitment was made.
    try { rmSync(staging, { recursive: true, force: true }) }
    catch (error) {
      console.warn('Research record staging cleanup failed (%s).', (error as NodeJS.ErrnoException).code ?? 'unknown')
    }
  }
}
