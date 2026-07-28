#!/usr/bin/env bash

set -u

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
scanner=$script_dir/privacy_scan.sh
tmp=$(mktemp -d "${TMPDIR:-/tmp}/autotqft-privacy-test.XXXXXX") || exit 2
trap 'rm -rf "$tmp"' EXIT HUP INT TERM

repo=$tmp/repo
git init -q "$repo" || exit 2
git -C "$repo" config user.name 'Automation' || exit 2
git -C "$repo" config user.email 'automation@example.invalid' || exit 2

{
  printf 'API_%s=%s\n' 'KEY' '${API_KEY}'
  printf 'OPENAI_API_%s=%s\n' 'BASE' 'https://example.invalid/v1'
  printf 'PUBLIC_SOURCE_BASE_%s=%s\n' 'URL' 'https://www.math.ksu.edu/~gerald/voas/mtc/'
  printf 'derived_base_%s=%s\n' 'url' 'query["base_url"]'
  printf '"base_%s": {\n' 'url'
  printf 'api%s=%s\n' 'Token' 'process.env.API_TOKEN'
  printf 'client%s=%s\n' 'Secret' 'os.getenv("CLIENT_SECRET")'
  printf 'contact=%s\n' 'automation@example.invalid'
} >"$repo/safe.txt"
git -C "$repo" add safe.txt || exit 2
git -C "$repo" commit -qm 'add safe fixture' || exit 2

if ! output=$(cd "$repo" && "$scanner" all 2>&1); then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=clean' >&2
  exit 1
fi

# Leak fixtures. Each value that matches a scanner rule is written to a TEMP repo
# at runtime and must trip that rule there. In THIS source file the same values
# are split (e.g. "AK""IA"...) only so the test's own fixtures do not make the
# test file itself a finding. The scanner still scans this file: a real secret
# pasted normally (contiguous) IS caught. Deliberately splitting a secret evades
# this lightweight lint by design; never place a real secret here — synthetic only.
secret_value='unsafe-literal-value'
fallback_value='${API_TOKEN:-fallback-literal}'
process_value='process.env.CLIENT_SECRET || fallback-literal'
json_value='json-literal-value'
path_value='/Us''ers/private-user/project'
mail_value='person''@private-domain.invalid'
endpoint_value='https://service''.internal/v1'
dump_value='dumped-literal-value'
pkey_value="-----BEGIN ""PRIVATE KEY-----"
cred_value="AK""IA""FAKEFAKEFAKEFAKEFAKE"
authz_value="Authoriz""ation: Bearer faketoken0987654321"
netloc_value="http://""localhost:9999/x"
{
  printf 'api%s=%s\n' 'Key' "$secret_value"
  printf 'api%s=%s\n' 'Token' "$fallback_value"
  printf 'client%s=%s\n' 'Secret' "$process_value"
  printf '"api_%s": "%s",\n' 'key' "$json_value"
  printf 'workspace=%s\n' "$path_value"
  printf 'contact=%s\n' "$mail_value"
  printf 'OPENAI_API_%s=%s\n' 'BASE' "$endpoint_value"
  printf 'raw_%s=%s\n' 'env' "$dump_value"
  printf '%s\n' "$pkey_value"
  printf 'aws_%s=%s\n' 'key' "$cred_value"
  printf '%s\n' "$authz_value"
  printf 'endpoint=%s\n' "$netloc_value"
} >"$repo/leak.txt"
git -C "$repo" add leak.txt || exit 2

output=$(cd "$repo" && "$scanner" staged 2>&1)
status=$?
credential_count=$(printf '%s' "$output" | grep -c 'rule=credential_literal')
if [ "$status" -ne 1 ] || [ "$credential_count" -lt 4 ] ||
  ! printf '%s' "$output" | grep -q 'rule=credential_literal' ||
  ! printf '%s' "$output" | grep -q 'rule=local_absolute_path' ||
  ! printf '%s' "$output" | grep -q 'rule=personal_email' ||
  ! printf '%s' "$output" | grep -q 'rule=private_api_or_endpoint' ||
  ! printf '%s' "$output" | grep -q 'rule=operational_dump' ||
  ! printf '%s' "$output" | grep -q 'rule=private_key_material' ||
  ! printf '%s' "$output" | grep -q 'rule=known_credential_format' ||
  ! printf '%s' "$output" | grep -q 'rule=authorization_material' ||
  ! printf '%s' "$output" | grep -q 'rule=private_network_endpoint'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=rules' >&2
  exit 1
fi
for value in "$secret_value" "$fallback_value" "$process_value" "$json_value" \
  "$path_value" "$mail_value" "$endpoint_value" "$dump_value" "$pkey_value" \
  "$cred_value" "$authz_value" "$netloc_value" "$repo"; do
  if printf '%s' "$output" | grep -Fq -e "$value"; then
    printf '%s\n' 'privacy_scan_selftest=FAIL case=diagnostic_disclosure' >&2
    exit 1
  fi
done

printf '%s\n' 'API_KEY=${API_KEY}' >"$repo/.env.private-fixture"
output=$(cd "$repo" && "$scanner" worktree 2>&1)
status=$?
if [ "$status" -ne 1 ] ||
  ! printf '%s' "$output" | grep -q 'scope=worktree' ||
  ! printf '%s' "$output" | grep -q 'rule=sensitive_filename' ||
  printf '%s' "$output" | grep -Fq "$repo"; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=worktree' >&2
  exit 1
fi
rm "$repo/.env.private-fixture" || exit 2

git -C "$repo" commit -qm 'seed historical fixture' || exit 2
git -C "$repo" rm -q leak.txt || exit 2
git -C "$repo" commit -qm 'remove tip copy' || exit 2

output=$(cd "$repo" && "$scanner" history 2>&1)
status=$?
if [ "$status" -ne 1 ] || ! printf '%s' "$output" | grep -q 'scope=history'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=history' >&2
  exit 1
fi
if printf '%s' "$output" | grep -Fq "$secret_value"; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=history_disclosure' >&2
  exit 1
fi

# --- verified-frontier (incremental) cases: cold start, warm rerun, history-delta
# --- detection, ruleset-change invalidation.  Fresh clean repo: frontier advances on PASS only.
repo2=$tmp/repo2
git init -q "$repo2" || exit 2
git -C "$repo2" config user.name 'Automation' || exit 2
git -C "$repo2" config user.email 'automation@example.invalid' || exit 2
printf 'contact=%s\n' 'automation@example.invalid' >"$repo2/safe.txt"
git -C "$repo2" add safe.txt || exit 2
git -C "$repo2" commit -qm 'safe' || exit 2

output=$(cd "$repo2" && "$scanner" incremental 2>&1)
if [ $? -ne 0 ] || ! printf '%s' "$output" | grep -q 'frontier=cold' ||
  [ ! -f "$repo2/.autotqft/privacy_frontier" ]; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=frontier_cold' >&2
  exit 1
fi
output=$(cd "$repo2" && "$scanner" incremental 2>&1)
if [ $? -ne 0 ] || ! printf '%s' "$output" | grep -q 'frontier=warm'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=frontier_warm' >&2
  exit 1
fi
# conversation-bleed tripwire: CJK in committed-content bytes (constructed from hex escapes
# here -- a literal would make this test file a finding) and in COMMIT MESSAGES (the former
# commit-object blind spot) must both be caught on the warm incremental path
cjk_value=$'\xe8\xae\xbe\xe8\xae\xa1'
printf 'note=%s\n' "$cjk_value" >"$repo2/bleed.txt"
output=$(cd "$repo2" && "$scanner" incremental 2>&1)
if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'rule=conversation_bleed' ||
  ! printf '%s' "$output" | grep -q 'scope=worktree'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=cjk_content' >&2
  exit 1
fi
rm "$repo2/bleed.txt" || exit 2
printf 'clean\n' >"$repo2/note.txt"
git -C "$repo2" add note.txt || exit 2
git -C "$repo2" commit -qm "note: $cjk_value marker" || exit 2
output=$(cd "$repo2" && "$scanner" incremental 2>&1)
if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'rule=conversation_bleed' ||
  ! printf '%s' "$output" | grep -q 'scope=commits'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=cjk_commit_message' >&2
  exit 1
fi

# incremental content-scans only paths differing from the committed state; an untracked
# leak is exactly such a path and must be caught on the warm fast path
printf 'contact=%s\n' "$mail_value" >"$repo2/scratch.txt"
output=$(cd "$repo2" && "$scanner" incremental 2>&1)
if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'frontier=warm' ||
  ! printf '%s' "$output" | grep -q 'scope=worktree'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=frontier_worktree' >&2
  exit 1
fi
rm "$repo2/scratch.txt" || exit 2

# a leak committed then deleted at tip lives ONLY in the history delta; the warm
# incremental pass must still find it (delta covers new blobs, not just the tip tree)
printf 'workspace=%s\n' "$path_value" >"$repo2/leak.txt"
git -C "$repo2" add leak.txt || exit 2
git -C "$repo2" commit -qm 'seed historical fixture' || exit 2
git -C "$repo2" rm -q leak.txt || exit 2
git -C "$repo2" commit -qm 'remove tip copy' || exit 2
output=$(cd "$repo2" && "$scanner" incremental 2>&1)
if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'frontier=warm' ||
  ! printf '%s' "$output" | grep -q 'scope=history'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=frontier_delta' >&2
  exit 1
fi
# a byte-different scanner = a different ruleset: the frontier must invalidate (cold rescan)
cp "$scanner" "$tmp/scanner_v2.sh" || exit 2
printf '# ruleset drift\n' >>"$tmp/scanner_v2.sh" || exit 2
chmod +x "$tmp/scanner_v2.sh" || exit 2
output=$(cd "$repo2" && "$tmp/scanner_v2.sh" incremental 2>&1)
if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'frontier=cold'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=frontier_ruleset' >&2
  exit 1
fi

printf '%s\n' 'privacy_scan_selftest=PASS cases=11'
