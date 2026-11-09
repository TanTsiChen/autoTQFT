#!/usr/bin/env bash

set -u

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
scanner=$script_dir/privacy_scan.sh

# Git hooks export repository-local variables (notably GIT_DIR).  This test
# creates independent synthetic repositories, so none of the caller's local
# Git context may leak into those repositories.
local_git_vars=$(git rev-parse --local-env-vars 2>/dev/null || true)
for local_git_var in $local_git_vars; do
  unset "$local_git_var"
done
# Synthetic repositories own their main base and cache. Never inherit the CI
# event base/source tip or overwrite the caller's retained cache.
unset AUTOTQFT_PRIVACY_FRONTIER AUTOTQFT_PRIVACY_BASE AUTOTQFT_PRIVACY_TIP

tmp=$(mktemp -d "${TMPDIR:-/tmp}/autotqft-privacy-test.XXXXXX") || exit 2
cleanup() { rm -rf "$tmp"; }
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

init_repo() {
  git init -qb main "$1" || exit 2
  git -C "$1" config user.name 'Automation' || exit 2
  git -C "$1" config user.email 'automation@example.invalid' || exit 2
  git -C "$1" commit --allow-empty -qm 'main baseline' || exit 2
  git -C "$1" update-ref refs/remotes/origin/main HEAD || exit 2
}

repo=$tmp/repo
init_repo "$repo"

{
  printf 'API_%s=%s\n' 'KEY' '${API_KEY}'
  printf 'OPENAI_API_%s=%s\n' 'BASE' 'https://example.invalid/v1'
  printf 'PUBLIC_SOURCE_ROOT_%s=%s\n' 'URL' 'https://www.math.ksu.edu/~gerald/voas/'
  printf 'PUBLIC_SOURCE_BASE_%s=%s\n' 'URL' 'https://www.math.ksu.edu/~gerald/voas/mtc/'
  printf 'derived_base_%s=%s\n' 'url' 'query["base_url"]'
  printf '"base_%s": {\n' 'url'
  printf 'api%s=%s\n' 'Token' 'process.env.API_TOKEN'
  printf 'client%s=%s\n' 'Secret' 'os.getenv("CLIENT_SECRET")'
  printf 'contact=%s\n' 'automation@example.invalid'
  printf '"ssh_%s": ["user@login.example.invalid", "user@192.0.2.10"]\n' 'hops'
  printf '{"ssh_%s":["user@login.example.invalid"],"queue":"example"}\n' 'hops'
  printf 'ssh user@login.example.invalid\n'
} >"$repo/safe.txt"
git -C "$repo" add safe.txt || exit 2
git -C "$repo" commit -qm 'add safe fixture' || exit 2

# Immutable source snapshots must be scanned without copying their read-only
# mode onto the reusable content buffer.
chmod a-w "$repo/safe.txt" || exit 2

if ! output=$(cd "$repo" && "$scanner" incremental 2>&1); then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=clean' >&2
  exit 1
fi
chmod u+w "$repo/safe.txt" || exit 2

# A clean main index has no staged delta and must not be rescanned.
git -C "$repo" update-ref refs/remotes/origin/main HEAD || exit 2
output=$(cd "$repo" && "$scanner" staged 2>&1)
if [ $? -ne 0 ] ||
  ! printf '%s' "$output" | grep -q 'privacy_scan=PASS items=0'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=staged_delta_only' >&2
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
cluster_address='10.''123.45.67'
cluster_destination='researcher''@private-compute'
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
  printf 'The compute endpoint is %s.\n' "$cluster_address"
  printf '"ssh_%s": [\n  "%s"\n]\n' 'hops' "$cluster_destination"
  printf 'ssh %s\n' "$cluster_destination"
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
  ! printf '%s' "$output" | grep -q 'rule=private_network_endpoint' ||
  ! printf '%s' "$output" | grep -q 'rule=private_network_address' ||
  ! printf '%s' "$output" | grep -q 'rule=private_ssh_destination'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=rules' >&2
  exit 1
fi
for value in "$secret_value" "$fallback_value" "$process_value" "$json_value" \
  "$path_value" "$mail_value" "$endpoint_value" "$dump_value" "$pkey_value" \
  "$cred_value" "$authz_value" "$netloc_value" "$cluster_address" \
  "$cluster_destination" "$repo"; do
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

# An ignored local profile forced into the index must still be rejected, even
# when its contents happen to use harmless placeholders. A portable example is
# a different filename and remains allowed. CI uses these same scanner modes.
printf '%s\n' 'clusters.local.json' >"$repo/.gitignore"
printf '%s\n' '{}' >"$repo/clusters.local.json"
git -C "$repo" add -f clusters.local.json || exit 2
output=$(cd "$repo" && "$scanner" staged 2>&1)
if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'rule=private_cluster_config'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=forced_cluster_config' >&2
  exit 1
fi
git -C "$repo" rm --cached -q clusters.local.json || exit 2
rm "$repo/clusters.local.json" "$repo/.gitignore" || exit 2

# SSH and private-network rules are site-independent. The documentation ranges,
# environment references and ordinary software versions remain usable.
for address in '172.''20.30.40' '192.''168.40.50'; do
  printf 'connect to %s.\n' "$address" >"$repo/cluster-probe.txt"
  output=$(cd "$repo" && "$scanner" file cluster-probe.txt 2>&1)
  if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'rule=private_network_address' ||
    printf '%s' "$output" | grep -Fq "$address"; then
    printf '%s\n' 'privacy_scan_selftest=FAIL case=cluster_address_ranges' >&2
    exit 1
  fi
done
for field in 'pbs_server' 'compute_host'; do
  printf '"%s": "private-compute"\n' "$field" >"$repo/cluster-probe.txt"
  output=$(cd "$repo" && "$scanner" file cluster-probe.txt 2>&1)
  if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'rule=private_cluster_setting'; then
    printf '%s\n' 'privacy_scan_selftest=FAIL case=cluster_setting' >&2
    exit 1
  fi
done

# Formatting and literal context must not change host-field qualification.
# Every fixture is synthetic; diagnostics must never echo the candidate value.
cluster_cases=0
expect_cluster_finding() {
  local rule=$1 text=$2
  printf '%s\n' "$text" >"$repo/cluster-probe.txt"
  output=$(cd "$repo" && "$scanner" file cluster-probe.txt 2>&1)
  if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q "rule=$rule" ||
    printf '%s' "$output" | grep -Fq 'synthetic-private-node'; then
    printf '%s\n' 'privacy_scan_selftest=FAIL case=cluster_literal_context' >&2
    exit 1
  fi
  cluster_cases=$((cluster_cases + 1))
}
expect_cluster_safe() {
  printf '%s\n' "$1" >"$repo/cluster-probe.txt"
  if ! output=$(cd "$repo" && "$scanner" file cluster-probe.txt 2>&1); then
    printf '%s\n' 'privacy_scan_selftest=FAIL case=cluster_safe_scalar' >&2
    exit 1
  fi
  cluster_cases=$((cluster_cases + 1))
}
host_field=compute_'host'
login_field=login_'hosts'
server_field=PBS_'SERVER'
probe_host=synthetic-private-node.lab.invalid
expect_cluster_safe "$host_field=selected, $login_field=[\"login.example.invalid\"],"
expect_cluster_safe "$host_field=selected, queue=\"example\","
expect_cluster_finding private_cluster_setting "$host_field=selected"
expect_cluster_finding private_cluster_setting "$host_field=\"selected\", queue=\"example\","
expect_cluster_finding private_cluster_setting "$host_field: selected, queue=\"example\","
expect_cluster_finding private_cluster_setting "export $host_field=selected, queue=\"example\","
expect_cluster_finding private_cluster_setting "{\"$host_field\":\"selected\",\"queue\":\"example\"}"
expect_cluster_finding private_cluster_setting "{\"$host_field\":\"$probe_host\"}"
expect_cluster_finding private_cluster_setting "{\"label\":\"example\",\"$host_field\":\"$probe_host\"}"
expect_cluster_finding private_cluster_setting "{\"$host_field\":\"compute.example.invalid\",\"$server_field\":\"$probe_host\"}"
expect_cluster_finding private_cluster_setting "{\"request\":{\"$host_field\":\"$probe_host\"}}"
expect_cluster_finding private_cluster_setting "$server_field=$probe_host"
expect_cluster_finding private_cluster_setting "export $server_field=$probe_host"
expect_cluster_finding private_cluster_setting "$host_field: $probe_host"
expect_cluster_finding private_cluster_setting "\"$host_field\": \"$probe_host\""
expect_cluster_finding private_ssh_destination "{\"login_hosts\":[\"$probe_host\"]}"
expect_cluster_finding private_ssh_destination "{\"ssh_hops\":[\"$probe_host\"]}"
expect_cluster_finding private_ssh_destination "{\"compute_hosts\":[\"$probe_host\"]}"
expect_cluster_finding private_ssh_destination "{\"login_hosts\":[],\"compute_hosts\":[\"$probe_host\"]}"
expect_cluster_finding private_ssh_destination "ssh://$probe_host"
probe_host=process.env.synthetic_private_node
expect_cluster_finding private_ssh_destination "{\"login_hosts\":[\"$probe_host\"]}"
expect_cluster_finding private_ssh_destination "ssh://$probe_host"
probe_host=synthetic-private-node.lab.invalid
expect_cluster_finding private_cluster_setting "$server_field=record.get(\"host\", \"$probe_host\")"
expect_cluster_finding private_ssh_destination "{\"ssh_hops\":[],\"login_hosts\":[\"$probe_host\"]}"
expect_cluster_finding private_ssh_destination "{\"login_hosts\":[\"login.example.invalid\"],\"ssh_hops\":[\"$probe_host\"]}"
expect_cluster_finding private_ssh_destination "{\"clusters\":{\"a\":{\"login_hosts\":[\"login.example.invalid\"]},\"b\":{\"login_hosts\":[\"$probe_host\"]}}}"
expect_cluster_finding private_ssh_destination "$(printf '{\"ssh_hops\":[\n\"login.example.invalid\"\n],\"login_hosts\":[\"%s\"]}' "$probe_host")"
expect_cluster_finding private_ssh_destination "$(printf '{\"ssh_hops\":[],\n\"login_hosts\":[\n\"%s\"\n]}' "$probe_host")"
expect_cluster_finding private_ssh_destination "{\"login_hosts\":[\"login.example.invalid\"],\"ssh_hops\":[\"process.env.synthetic_private_node\"]}"
expect_cluster_finding private_cluster_setting "$host_field=os.getenv(\"COMPUTE_HOST\", \"$probe_host\")"
expect_cluster_finding private_cluster_setting "$host_field=process.env.COMPUTE_HOST || \"$probe_host\""
expect_cluster_finding private_cluster_setting "$host_field='os.getenv(\"COMPUTE_HOST\")'"
expect_cluster_finding private_cluster_setting "$host_field=\"process.env.COMPUTE_HOST\""
for expression in 'os.getenv("CLUSTER_HOST")' 'os.environ["COMPUTE_HOST"]' 'process.env.COMPUTE_HOST'; do
  for ending in '' ';' ', "label": "example"}'; do
    printf '%s=%s%s\n' "$host_field" "$expression" "$ending" >"$repo/cluster-probe.txt"
    if ! output=$(cd "$repo" && "$scanner" file cluster-probe.txt 2>&1); then
      printf '%s\n' 'privacy_scan_selftest=FAIL case=cluster_environment_reference' >&2
      exit 1
    fi
    cluster_cases=$((cluster_cases + 1))
  done
done
# A trailing comment is not part of a scalar value. Quotes and escaped hashes
# remain data; a hash attached to an unquoted shell word is not a comment.
for expression in '${CLUSTER_LOGIN}' '$CLUSTER_LOGIN' '"${CLUSTER_LOGIN}"' \
  'os.getenv("CLUSTER_HOST")' 'os.environ["COMPUTE_HOST"]' \
  'record.get("exec_host")' 'login.example.invalid' \
  '"login.example.invalid"' "'login.example.invalid'" 'null'; do
  expect_cluster_safe "$host_field=$expression # operator supplied"
  expect_cluster_safe "$(printf '%s=%s\t# comment with unmatched quotes: \"\047\n' "$host_field" "$expression")"
done
expect_cluster_safe "export $host_field=login.example.invalid; # example"
expect_cluster_safe "{\"label\":\"quoted # data\",\"$host_field\":\"login.example.invalid\"} # example"
expect_cluster_finding private_cluster_setting "$host_field=$probe_host # operator supplied"
expect_cluster_finding private_cluster_setting "$host_field=\"$probe_host\" # operator supplied"
expect_cluster_finding private_cluster_setting "$host_field='login.example.invalid # $probe_host' # outside"
expect_cluster_finding private_cluster_setting "$host_field=\"login.example.invalid # $probe_host\" # outside"
expect_cluster_finding private_cluster_setting "$host_field=\"login.example.invalid\\\" # $probe_host\" # outside"
expect_cluster_finding private_cluster_setting "$host_field=login.example.invalid#$probe_host"
expect_cluster_finding private_cluster_setting "$host_field=login.example.invalid\\#$probe_host # outside"
expect_cluster_finding private_cluster_setting "$host_field='login.example.invalid # unterminated"
expect_cluster_finding private_cluster_setting "$host_field=os.getenv(\"COMPUTE_HOST\", \"$probe_host\") # fallback"
expect_cluster_finding private_cluster_setting "$host_field='os.getenv(\"COMPUTE_HOST\")' # literal"
expect_cluster_finding private_cluster_setting "{\"$host_field\":\"login.example.invalid\",\"label\":\"# data\",\"$server_field\":\"$probe_host\"} # outside"

# The older generic assignment reader must use the same comment boundary.
token_field=API_'TOKEN'
expect_cluster_safe "$token_field=\${API_TOKEN} # operator supplied"
expect_cluster_safe "$token_field=os.getenv(\"API_TOKEN\") # operator supplied"
expect_cluster_finding credential_literal "$token_field=\${API_TOKEN}#literal-suffix"
expect_cluster_finding credential_literal "$token_field=\"\${API_TOKEN} # literal-suffix\" # outside"
expect_cluster_finding credential_literal "$token_field=\${API_TOKEN}\\#literal-suffix # outside"
printf '"login_%s": ["private-login"]\n' 'hosts' >"$repo/cluster-probe.txt"
output=$(cd "$repo" && "$scanner" file cluster-probe.txt 2>&1)
if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'rule=private_ssh_destination'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=login_host_list' >&2
  exit 1
fi
printf '%s\n' '192.0.2.20 198.51.100.4 203.0.113.9 version 10.2.3' \
  'ssh_host=${CLUSTER_LOGIN}' 'execution_host=record.get("exec_host"))' \
  'compute_host=cluster.compute_host)' \
  'compute_host=self.hostname, login_hosts=["login.example.invalid"],' \
  '"pbs_server": null' \
  '{"compute_host":"compute.example.invalid","pbs_server":null}' \
  '{"login_hosts":["login.example.invalid"]}' \
  'ssh://login.example.invalid' >"$repo/cluster-probe.txt"
if ! output=$(cd "$repo" && "$scanner" file cluster-probe.txt 2>&1); then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=cluster_safe_examples' >&2
  exit 1
fi
rm "$repo/cluster-probe.txt" || exit 2

git -C "$repo" commit -qm 'seed historical fixture' || exit 2
git -C "$repo" rm -q leak.txt || exit 2
git -C "$repo" commit -qm 'remove tip copy' || exit 2

output=$(cd "$repo" && "$scanner" incremental 2>&1)
status=$?
if [ "$status" -ne 1 ] || ! printf '%s' "$output" | grep -q 'scope=history'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=history' >&2
  exit 1
fi
if printf '%s' "$output" | grep -Fq "$secret_value"; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=history_disclosure' >&2
  exit 1
fi

# Cache reuse stays inside the main delta, including fresh PR merge checkouts.
repo2=$tmp/repo2
init_repo "$repo2"
printf 'contact=%s\n' 'automation@example.invalid' >"$repo2/safe.txt"
git -C "$repo2" add safe.txt || exit 2
git -C "$repo2" commit -qm 'safe delta' || exit 2

output=$(cd "$repo2" && "$scanner" incremental 2>&1)
if [ $? -ne 0 ] || ! printf '%s' "$output" | grep -q 'frontier=cold'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=delta_cold' >&2
  exit 1
fi
cold_items=$(printf '%s' "$output" | sed -n 's/.*items=\([0-9]*\).*/\1/p')
output=$(cd "$repo2" && "$scanner" incremental 2>&1)
if [ $? -ne 0 ] || ! printf '%s' "$output" | grep -q 'frontier=warm' ||
  [ "$(printf '%s' "$output" | sed -n 's/.*items=\([0-9]*\).*/\1/p')" -ge "$cold_items" ]; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=delta_warm' >&2
  exit 1
fi
repo2_linked=$tmp/repo2-linked
git -C "$repo2" worktree add -q --detach "$repo2_linked" HEAD || exit 2
output=$(cd "$repo2_linked" && "$scanner" incremental 2>&1)
if [ $? -ne 0 ] || ! printf '%s' "$output" | grep -q 'frontier=warm'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=delta_linked_worktree' >&2
  exit 1
fi
git -C "$repo2" worktree remove "$repo2_linked" || exit 2

# Two successive synthetic merges and a retry, each in a fresh checkout. The
# preceding merge object is deliberately absent; the durable source tip exists.
pr_origin=$tmp/pr-origin
git clone --no-local -q "$repo2" "$pr_origin" || exit 2
git -C "$pr_origin" config user.name 'Automation' || exit 2
git -C "$pr_origin" config user.email 'automation@example.invalid' || exit 2
pr_base=$(git -C "$pr_origin" rev-parse HEAD) || exit 2
git -C "$pr_origin" checkout -qb feature || exit 2
for iteration in 1 2 3; do
  if [ "$iteration" -ne 3 ]; then
    git -C "$pr_origin" checkout -q feature || exit 2
    printf 'revision %s\n' "$iteration" >"$pr_origin/revision.txt"
    git -C "$pr_origin" add revision.txt || exit 2
    git -C "$pr_origin" commit -qm 'advance PR source' || exit 2
    pr_source=$(git -C "$pr_origin" rev-parse HEAD) || exit 2
    git -C "$pr_origin" checkout -qB main "$pr_base" || exit 2
    git -C "$pr_origin" merge -q --no-ff feature -m 'temporary merge' || exit 2
  fi
  pr_checkout=$tmp/pr-checkout-$iteration
  git init -q "$pr_checkout" || exit 2
  git -C "$pr_checkout" fetch -q --no-tags "$pr_origin" main || exit 2
  git -C "$pr_checkout" checkout -q --detach FETCH_HEAD || exit 2
  if [ "$iteration" -eq 2 ] && git -C "$pr_checkout" cat-file -e "$previous_merge^{commit}" 2>/dev/null; then
    printf '%s\n' 'privacy_scan_selftest=FAIL case=fixture_retained_old_merge' >&2
    exit 1
  fi
  output=$(cd "$pr_checkout" && AUTOTQFT_PRIVACY_BASE="$pr_base" \
    AUTOTQFT_PRIVACY_TIP="$pr_source" AUTOTQFT_PRIVACY_FRONTIER="$tmp/pr-cache" \
    "$scanner" incremental 2>&1)
  status=$?
  expected=warm
  [ "$iteration" -eq 1 ] && expected=cold
  if [ "$status" -ne 0 ] || ! printf '%s' "$output" | grep -q "privacy_scan=PASS.*frontier=$expected" ||
    ! grep -q "^tip $pr_source$" "$tmp/pr-cache"; then
    printf '%s\n' 'privacy_scan_selftest=FAIL case=fresh_pr_cache' >&2
    exit 1
  fi
  previous_merge=$(git -C "$pr_checkout" rev-parse HEAD) || exit 2
done
# Merge-only bytes are not covered by a cached PR source head.
cp "$tmp/pr-cache" "$tmp/pr-cache-before-failure" || exit 2
git -C "$pr_origin" checkout -q main || exit 2
printf 'workspace=%s\n' "$path_value" >"$pr_origin/merge-only.txt"
git -C "$pr_origin" add merge-only.txt || exit 2
git -C "$pr_origin" commit -qm 'merge resolution fixture' || exit 2
git -C "$pr_checkout" fetch -q --no-tags "$pr_origin" main || exit 2
git -C "$pr_checkout" checkout -q --detach FETCH_HEAD || exit 2
output=$(cd "$pr_checkout" && AUTOTQFT_PRIVACY_BASE="$pr_base" \
  AUTOTQFT_PRIVACY_TIP="$pr_source" AUTOTQFT_PRIVACY_FRONTIER="$tmp/pr-cache" \
  "$scanner" incremental 2>&1)
if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'rule=local_absolute_path' ||
  ! cmp -s "$tmp/pr-cache" "$tmp/pr-cache-before-failure"; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=merge_resolution_delta' >&2
  exit 1
fi

# A merge-only rename can use a blob already on main and must still trip the
# filename rule. There are no new content blobs for the history reader to scan.
git -C "$pr_origin" checkout -qB main "$pr_base" || exit 2
git -C "$pr_origin" merge -q --no-ff --no-commit feature >/dev/null 2>&1 || exit 2
git -C "$pr_origin" mv safe.txt credentials.env || exit 2
git -C "$pr_origin" commit -qm 'merge filename fixture' || exit 2
git -C "$pr_checkout" fetch -q --no-tags "$pr_origin" main || exit 2
git -C "$pr_checkout" checkout -q --detach FETCH_HEAD || exit 2
output=$(cd "$pr_checkout" && AUTOTQFT_PRIVACY_BASE="$pr_base" \
  AUTOTQFT_PRIVACY_TIP="$pr_source" AUTOTQFT_PRIVACY_FRONTIER="$tmp/pr-cache" \
  "$scanner" incremental 2>&1)
if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'rule=sensitive_filename'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=merge_filename_delta' >&2
  exit 1
fi

# Matrix expressions can resemble email, including in prose and commit messages.
# Keep the exception at the matched token, never at the line or file boundary.
email_cases=0
check_email_case() {
  local expected=$1 name=$2 value=$3 output status
  printf '%s\n' "$value" >"$tmp/email-case.txt"
  output=$(cd "$repo2" && "$scanner" file "$tmp/email-case.txt" 2>&1)
  status=$?
  if [ "$status" -ne "$expected" ] ||
    { [ "$expected" -eq 1 ] && ! printf '%s' "$output" | grep -q 'rule=personal_email'; }; then
    printf 'privacy_scan_selftest=FAIL case=email_%s\n' "$name" >&2
    exit 1
  fi
  email_cases=$((email_cases + 1))
}
check_email_case 0 residual 'A@A-np.eye(n)'
check_email_case 0 attributes 'self.A@self.A-np.eye(n)'
check_email_case 0 different_operand 'D@D-np.eye(3)'
check_email_case 0 constructor 'A@np.array([[1, 0], [0, 1]])'
check_email_case 0 numpy_alias 'A@numpy.eye(n)'
check_email_case 0 identity 'A@A-numpy.identity(n)'
check_email_case 0 whitespace 'A@np.zeros ( (2, 2) )'
check_email_case 0 ones 'A@np.ones((2, 2))'
check_email_case 0 diagonal 'A@np.diag(values)'
check_email_case 0 prose 'The expression `A@A-np.eye(n)` is a residual.'
check_email_case 0 shell_literal "printf '%s\\n' 'A@A-np.eye(n)'"
check_email_case 1 ordinary "$mail_value"
check_email_case 1 parenthesized_note "$mail_value(maintainer)"
check_email_case 1 spaced_note "$mail_value (maintainer)"
check_email_case 1 quoted "contact=\"$mail_value\""
check_email_case 1 adjacent_to_math "A@A-np.eye(n); contact=$mail_value"
check_email_case 1 email_then_math "$mail_value; A@A-np.eye(n)"
check_email_case 1 noncall "contact=reader@np."'eye'
check_email_case 1 other_call "$mail_value()"

math_repo=$tmp/math-history
init_repo "$math_repo"
printf '%s\n' 'A@A-np.eye(n)' >"$math_repo/expression.py.txt"
git -C "$math_repo" add expression.py.txt || exit 2
git -C "$math_repo" commit -qm 'Explain A@A-np.eye(n)' || exit 2
output=$(cd "$math_repo" && "$scanner" incremental 2>&1)
if [ $? -ne 0 ]; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=email_arithmetic_history' >&2
  exit 1
fi
email_cases=$((email_cases + 1))
git -C "$math_repo" commit --allow-empty -qm "Contact $mail_value(maintainer); A@A-np.eye(n)" || exit 2
output=$(cd "$math_repo" && "$scanner" incremental 2>&1)
if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'scope=commits.*rule=personal_email'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=email_message_next_to_arithmetic' >&2
  exit 1
fi
email_cases=$((email_cases + 1))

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

# A binary payload may contain newline-delimited byte runs that happen to decode as CJK.
# The conversation tripwire is an English-plaintext convention and must not reinterpret
# opaque numerical data as prose. Other byte rules continue to scan binary payloads.
{
  printf '\000HDF'
  printf '%s\n' "$cjk_value"
} >"$repo2/binary.dat"
output=$(cd "$repo2" && "$scanner" file binary.dat 2>&1)
if [ $? -ne 0 ] || printf '%s' "$output" | grep -q 'rule=conversation_bleed'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=binary_cjk_noise' >&2
  exit 1
fi
printf '\000workspace=%s\n' "$path_value" >"$repo2/binary-path.dat"
output=$(cd "$repo2" && "$scanner" file binary-path.dat 2>&1)
if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'rule=local_absolute_path' ||
  printf '%s' "$output" | grep -q 'rule=conversation_bleed'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=binary_byte_rules' >&2
  exit 1
fi
rm "$repo2/binary.dat" || exit 2
rm "$repo2/binary-path.dat" || exit 2

# XZ is a representation of the content, not opaque text. A genuine email
# inside compression must still be found, regardless of extension or whether
# it occurs in a later concatenated stream. Malformed streams cannot pass.
xz_cases=0
python3 - "$tmp" "$mail_value" <<'PY' || exit 2
import lzma
from pathlib import Path
import sys

root = Path(sys.argv[1])
safe = lzma.compress(b'{"coordinate": [1, 0, -1]}\n' * 200)
leak = lzma.compress(('contact=' + sys.argv[2] + '\n').encode() * 200)
for name, data in {
        'safe.xz': safe,
        'leak.xz': leak,
        'renamed.dat': leak,
        'concatenated.xz': safe + leak,
        'padded.xz': safe + b'\x00' * 4 + leak,
        'safe-padded.xz': safe + b'\x00' * 8,
        'truncated.xz': safe[:-10],
        'trailing.xz': safe + b'invalid trailing bytes',
        'bad-padding.xz': safe + b'\x00',
}.items():
    (root / name).write_bytes(data)
PY
check_xz_case() {
  local expected=$1 name=$2
  output=$(cd "$repo2" && "$scanner" file "$tmp/$name" 2>&1)
  status=$?
  if [ "$status" -ne "$expected" ] ||
    { [ "$expected" -eq 1 ] && ! printf '%s' "$output" | grep -q 'rule=personal_email'; } ||
    { [ "$expected" -eq 2 ] && ! printf '%s' "$output" | grep -q 'privacy_scan=ERROR'; } ||
    printf '%s' "$output" | grep -Fq -e "$mail_value" -e "$tmp"; then
    printf 'privacy_scan_selftest=FAIL case=xz_%s\n' "$name" >&2
    exit 1
  fi
  xz_cases=$((xz_cases + 1))
}
check_xz_case 0 safe.xz
check_xz_case 1 leak.xz
check_xz_case 1 renamed.dat
check_xz_case 1 concatenated.xz
check_xz_case 1 padded.xz
check_xz_case 0 safe-padded.xz
check_xz_case 2 truncated.xz
check_xz_case 2 trailing.xz
check_xz_case 2 bad-padding.xz

# The batched Git-history reader must decode the original object even after
# the tip deletes it; checking only current files is insufficient.
xz_repo=$tmp/xz-repo
init_repo "$xz_repo"
cp "$tmp/leak.xz" "$xz_repo/evidence.xz" || exit 2
git -C "$xz_repo" add evidence.xz || exit 2
output=$(cd "$xz_repo" && "$scanner" staged 2>&1)
if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'scope=staged.*rule=personal_email'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=xz_staged' >&2
  exit 1
fi
git -C "$xz_repo" commit -qm 'compressed synthetic fixture' || exit 2
git -C "$xz_repo" rm -q evidence.xz || exit 2
git -C "$xz_repo" commit -qm 'remove compressed tip copy' || exit 2
output=$(cd "$xz_repo" && "$scanner" incremental 2>&1)
if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'scope=history.*rule=personal_email'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=xz_history' >&2
  exit 1
fi
xz_cases=$((xz_cases + 2))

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
chmod a-w "$repo2/scratch.txt" || exit 2
output=$(cd "$repo2" && "$scanner" incremental 2>&1)
if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'frontier=warm' ||
  ! printf '%s' "$output" | grep -q 'scope=worktree'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=frontier_worktree' >&2
  exit 1
fi
chmod u+w "$repo2/scratch.txt" || exit 2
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
# Changed rules invalidate the cache, but still check only the main delta.
cp "$scanner" "$tmp/scanner_v2.sh" || exit 2
chmod u+w "$tmp/scanner_v2.sh" || exit 2
printf '# ruleset drift\n' >>"$tmp/scanner_v2.sh" || exit 2
chmod +x "$tmp/scanner_v2.sh" || exit 2
output=$(cd "$repo2" && "$tmp/scanner_v2.sh" incremental 2>&1)
if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'frontier=cold'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=frontier_ruleset' >&2
  exit 1
fi

# Main history can contain a pre-existing finding; no cache miss, corruption or
# ruleset change may pull that history back into a development scan. This also
# checks that unrelated fetched branches never become part of the delta.
repo3=$tmp/repo3
init_repo "$repo3"
printf 'workspace=%s\n' "$path_value" >"$repo3/main-only.txt"
git -C "$repo3" add main-only.txt || exit 2
git -C "$repo3" commit -qm 'pre-existing baseline fixture' || exit 2
git -C "$repo3" update-ref refs/remotes/origin/main HEAD || exit 2
main_base=$(git -C "$repo3" rev-parse HEAD) || exit 2
git -C "$repo3" checkout -qb side || exit 2
printf 'note=%s\n' "$cjk_value" >"$repo3/side.txt"
git -C "$repo3" add side.txt || exit 2
git -C "$repo3" commit -qm 'unrelated branch fixture' || exit 2
git -C "$repo3" checkout -q main || exit 2
for cache_state in absent corrupt wrong_rules missing_tip; do
  rm -f "$repo3/.git/autotqft/privacy_frontier"
  mkdir -p "$repo3/.git/autotqft"
  case "$cache_state" in
    corrupt) printf 'invalid\n' >"$repo3/.git/autotqft/privacy_frontier" ;;
    wrong_rules|missing_tip)
      rule_hash=$(git hash-object "$scanner")
      proof_tip=$main_base
      [ "$cache_state" = wrong_rules ] && rule_hash=changed
      [ "$cache_state" = missing_tip ] && proof_tip=1111111111111111111111111111111111111111
      printf 'ruleset %s\nbase %s\ntip %s\n' "$rule_hash" "$main_base" "$proof_tip" >"$repo3/.git/autotqft/privacy_frontier"
      ;;
  esac
  output=$(cd "$repo3" && "$scanner" incremental 2>&1)
  if [ $? -ne 0 ] || ! printf '%s' "$output" | grep -q 'privacy_scan=PASS items=0 frontier=cold'; then
    printf 'privacy_scan_selftest=FAIL case=main_bound_%s\n' "$cache_state" >&2
    exit 1
  fi
done
output=$(cd "$repo3" && "$tmp/scanner_v2.sh" incremental 2>&1)
if [ $? -ne 0 ] || ! printf '%s' "$output" | grep -q 'privacy_scan=PASS items=0 frontier=cold'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=changed_rules_main_bound' >&2
  exit 1
fi
# An unavailable main base and shallow history fail explicitly, never rescan.
output=$(cd "$repo3" && AUTOTQFT_PRIVACY_BASE=refs/remotes/origin/missing "$scanner" incremental 2>&1)
if [ $? -ne 2 ] || ! printf '%s' "$output" | grep -q 'reason=missing_main_base'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=missing_main_base' >&2
  exit 1
fi
shallow=$tmp/shallow
git clone -q --depth 1 "file://$repo3" "$shallow" || exit 2
output=$(cd "$shallow" && "$scanner" incremental 2>&1)
if [ $? -ne 2 ] || ! printf '%s' "$output" | grep -q 'reason=shallow_history'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=shallow_main_delta' >&2
  exit 1
fi
# Worktree and staged modes also exclude unchanged main files.
for mode in worktree staged; do
  output=$(cd "$repo3" && "$scanner" "$mode" 2>&1)
  if [ $? -ne 0 ] || ! printf '%s' "$output" | grep -q 'privacy_scan=PASS items=0'; then
    printf 'privacy_scan_selftest=FAIL case=main_bound_%s\n' "$mode" >&2
    exit 1
  fi
done
# Changing the base invalidates a delta proof. A main push must check before..HEAD,
# not compare the new main HEAD against itself and silently skip its new bytes.
git -C "$repo3" checkout -q side || exit 2
output=$(cd "$repo3" && AUTOTQFT_PRIVACY_BASE="$main_base" "$scanner" incremental 2>&1)
if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'rule=conversation_bleed'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=main_push_delta' >&2
  exit 1
fi
# Moving the main base changes the meaning of a cached delta. A cache from
# the newer base cannot skip the side commit when the earlier base is selected.
output=$(cd "$repo3" && AUTOTQFT_PRIVACY_BASE=HEAD "$scanner" incremental 2>&1)
if [ $? -ne 0 ] || ! printf '%s' "$output" | grep -q 'privacy_scan=PASS items=0 frontier=cold'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=updated_main_base' >&2
  exit 1
fi
output=$(cd "$repo3" && AUTOTQFT_PRIVACY_BASE="$main_base" "$scanner" incremental 2>&1)
if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'frontier=cold'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=incompatible_base_cache' >&2
  exit 1
fi
# Removed whole-repository modes cannot accidentally launch historical work.
for mode in all history; do
  output=$(cd "$repo3" && "$scanner" "$mode" 2>&1)
  if [ $? -ne 2 ]; then
    printf 'privacy_scan_selftest=FAIL case=retired_%s_mode\n' "$mode" >&2
    exit 1
  fi
done

# A delta scan reads each distinct content blob once even when worktree paths and
# committed history all expose the same bytes. Path-name checks remain per path.
repo4=$tmp/repo4
init_repo "$repo4"
printf 'workspace=%s\n' "$path_value" >"$repo4/first.txt"
cp "$repo4/first.txt" "$repo4/second.txt" || exit 2
git -C "$repo4" add first.txt second.txt || exit 2
git -C "$repo4" commit -qm 'duplicate content fixture' || exit 2
output=$(cd "$repo4" && "$scanner" incremental 2>&1)
status=$?
duplicate_findings=$(printf '%s' "$output" | grep -c 'rule=local_absolute_path')
if [ "$status" -ne 1 ] || [ "$duplicate_findings" -ne 1 ]; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=content_deduplication' >&2
  exit 1
fi

# History retrieval must use one streaming cat-file batch, never one Git process
# per blob. The wrapper records argument names only; it never records content.
real_git=$(command -v git) || exit 2
git_wrapper=$tmp/git-wrapper
mkdir "$git_wrapper" || exit 2
cat >"$git_wrapper/git" <<'SH'
#!/bin/sh
printf '%s\n' "$*" >>"$AUTOTQFT_PRIVACY_GIT_TRACE"
exec "$AUTOTQFT_PRIVACY_REAL_GIT" "$@"
SH
chmod +x "$git_wrapper/git" || exit 2
trace=$tmp/git-trace
output=$(
  cd "$repo4" &&
  PATH="$git_wrapper:$PATH" \
  AUTOTQFT_PRIVACY_REAL_GIT="$real_git" \
  AUTOTQFT_PRIVACY_GIT_TRACE="$trace" \
    "$scanner" incremental 2>&1
)
status=$?
batch_calls=$(grep -c '^cat-file --batch$' "$trace" || true)
per_blob_calls=$(grep -c '^cat-file blob ' "$trace" || true)
if [ "$status" -ne 1 ] || [ "$batch_calls" -ne 1 ] ||
  [ "$per_blob_calls" -ne 0 ]; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=history_batch_transport' >&2
  exit 1
fi

printf 'privacy_scan_selftest=PASS cluster_cases=%d email_cases=%d xz_cases=%d delta_controls=PASS\n' "$cluster_cases" "$email_cases" "$xz_cases"
