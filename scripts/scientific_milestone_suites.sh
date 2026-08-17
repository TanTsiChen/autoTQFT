#!/bin/sh
# Explicit G5 owner for the finite fresh scalar/A1 milestone candidate.
#
# This command consumes one already-published self-contained current package
# and writes one previously absent independent-replay receipt.  It deliberately
# does not run the development suite, implementation tests, historical
# compatibility replays, G6 activation, or a second copy of the same Julia
# replay.  A pass is evidence for only the finite returned-batch propositions
# encoded by that receipt; it grants no immutable release, external-union,
# genesis, admission, writer, or product authority.
set -eu
cd "$(dirname "$0")/.."

usage() {
    echo "usage: $0 --archive-directory PATH --package-id ID --output ABSENT_PATH" >&2
    echo "G5 requires one explicit archived package and one absent receipt target" >&2
    exit 2
}

archive_directory=
package_id=
output_path=
while [ "$#" -gt 0 ]; do
    case "$1" in
        --archive-directory)
            [ "$#" -ge 2 ] && [ -z "$archive_directory" ] || usage
            archive_directory=$2
            shift 2
            ;;
        --package-id)
            [ "$#" -ge 2 ] && [ -z "$package_id" ] || usage
            package_id=$2
            shift 2
            ;;
        --output)
            [ "$#" -ge 2 ] && [ -z "$output_path" ] || usage
            output_path=$2
            shift 2
            ;;
        --help|-h)
            [ "$#" -eq 1 ] || usage
            echo "usage: $0 --archive-directory PATH --package-id ID --output ABSENT_PATH"
            exit 0
            ;;
        *)
            usage
            ;;
    esac
done

[ -n "$archive_directory" ] && [ -n "$package_id" ] && \
    [ -n "$output_path" ] || usage

[ -f .autotqft/env.local ] && . .autotqft/env.local
PY="${AUTOTQFT_PYTHON:-python3}"

exec "$PY" prototype/run_scalar_a1_fresh_current_milestone_independent_replay.py \
    --archive-directory "$archive_directory" \
    --package-id "$package_id" \
    --output "$output_path"
