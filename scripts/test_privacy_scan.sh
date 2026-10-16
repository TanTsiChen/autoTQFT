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
# Synthetic repositories own their own frontier. A caller override must not
# change cold/warm assertions or let these tests overwrite its real cache.
unset AUTOTQFT_PRIVACY_FRONTIER

tmp=$(mktemp -d "${TMPDIR:-/tmp}/autotqft-privacy-test.XXXXXX") || exit 2
cleanup() { rm -rf "$tmp"; }
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

repo=$tmp/repo
git init -q "$repo" || exit 2
git -C "$repo" config user.name 'Automation' || exit 2
git -C "$repo" config user.email 'automation@example.invalid' || exit 2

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

if ! output=$(cd "$repo" && "$scanner" all 2>&1); then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=clean' >&2
  exit 1
fi
chmod u+w "$repo/safe.txt" || exit 2

# A clean existing repository has no staged delta.  `staged` must not rescan
# every unchanged index blob; those bytes belong to history/frontier scopes.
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
server_field=PBS_'SERVER'
probe_host=synthetic-private-node.lab.invalid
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
status=$?
repo2_common=$(git -C "$repo2" rev-parse --git-common-dir) || exit 2
case "$repo2_common" in
  /*) ;;
  *) repo2_common=$repo2/$repo2_common ;;
esac
if [ "$status" -ne 0 ] || ! printf '%s' "$output" | grep -q 'frontier=cold' ||
  [ ! -f "$repo2_common/autotqft/privacy_frontier" ]; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=frontier_cold' >&2
  exit 1
fi
output=$(cd "$repo2" && "$scanner" incremental 2>&1)
if [ $? -ne 0 ] || ! printf '%s' "$output" | grep -q 'frontier=warm'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=frontier_warm' >&2
  exit 1
fi
# A clean linked worktree at the same exact tip must reuse the clone-wide
# content-addressed frontier instead of scanning all history again.
repo2_linked=$tmp/repo2-linked
git -C "$repo2" worktree add -q --detach "$repo2_linked" HEAD || exit 2
output=$(cd "$repo2_linked" && "$scanner" incremental 2>&1)
if [ $? -ne 0 ] || ! printf '%s' "$output" | grep -q 'frontier=warm'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=frontier_linked_worktree' >&2
  exit 1
fi
git -C "$repo2" worktree remove "$repo2_linked" || exit 2
# CI uses an explicit cache path. It must be written and reused without
# replacing the clone's default frontier or requiring a second scanner.
printf '.autotqft/\n' >>"$repo2/.git/info/exclude"
cp "$repo2_common/autotqft/privacy_frontier" "$tmp/default-frontier-before" || exit 2
output=$(cd "$repo2" && AUTOTQFT_PRIVACY_FRONTIER=.autotqft/privacy_frontier "$scanner" incremental 2>&1)
if [ $? -ne 0 ] || ! printf '%s' "$output" | grep -q 'frontier=cold' ||
  [ ! -f "$repo2/.autotqft/privacy_frontier" ]; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=frontier_explicit_cold' >&2
  exit 1
fi
output=$(cd "$repo2" && AUTOTQFT_PRIVACY_FRONTIER=.autotqft/privacy_frontier "$scanner" incremental 2>&1)
if [ $? -ne 0 ] || ! printf '%s' "$output" | grep -q 'frontier=warm' ||
  ! cmp -s "$repo2_common/autotqft/privacy_frontier" "$tmp/default-frontier-before"; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=frontier_explicit_warm' >&2
  exit 1
fi
# CI checks successive synthetic merge commits in fresh clones. Reuse the
# verified base frontier, not the previous temporary merge object. No fixture
# assumes that knowing the base SHA establishes a clean scan.
pr_origin=$tmp/pr-origin
git clone --no-local -q "$repo2" "$pr_origin" || exit 2
git -C "$pr_origin" config user.name 'Automation' || exit 2
git -C "$pr_origin" config user.email 'automation@example.invalid' || exit 2
pr_base=$(git -C "$pr_origin" rev-parse HEAD) || exit 2
git -C "$pr_origin" checkout -qb feature || exit 2
for revision in 1 2; do
  printf 'safe revision %s\n' "$revision" >"$pr_origin/feature.txt"
  git -C "$pr_origin" add feature.txt || exit 2
  git -C "$pr_origin" commit -qm "feature $revision" || exit 2
  pr_head=$(git -C "$pr_origin" rev-parse HEAD) || exit 2
  pr_tree=$(git -C "$pr_origin" rev-parse 'HEAD^{tree}') || exit 2
  pr_merge=$(git -C "$pr_origin" commit-tree "$pr_tree" -p "$pr_base" -p "$pr_head" \
    -m "synthetic merge $revision") || exit 2
  git -C "$pr_origin" update-ref refs/heads/pr-merge "$pr_merge" || exit 2
  pr_checkout=$tmp/pr-checkout-$revision
  git clone --no-local -q --branch pr-merge "$pr_origin" "$pr_checkout" || exit 2
  if [ "$revision" -eq 2 ]; then
    if git -C "$pr_checkout" cat-file -e "$previous_merge^{commit}" 2>/dev/null; then
      printf '%s\n' 'privacy_scan_selftest=FAIL case=pr_fixture_retained_old_merge' >&2
      exit 1
    fi
    cp "$tmp/previous-merge-frontier" "$tmp/pr-restored-frontier" || exit 2
    output=$(cd "$pr_checkout" && AUTOTQFT_PRIVACY_FRONTIER="$tmp/pr-restored-frontier" "$scanner" incremental 2>&1)
    if [ $? -ne 0 ] || ! printf '%s' "$output" | grep -q 'frontier=cold'; then
      printf '%s\n' 'privacy_scan_selftest=FAIL case=pr_missing_merge_proof' >&2
      exit 1
    fi
  fi
  cp "$tmp/default-frontier-before" "$tmp/pr-restored-frontier" || exit 2
  output=$(cd "$pr_checkout" && AUTOTQFT_PRIVACY_FRONTIER="$tmp/pr-restored-frontier" "$scanner" incremental 2>&1)
  if [ $? -ne 0 ] || ! printf '%s' "$output" | grep -q 'frontier=warm'; then
    printf '%s\n' 'privacy_scan_selftest=FAIL case=pr_verified_base_reuse' >&2
    exit 1
  fi
  cp "$tmp/pr-restored-frontier" "$tmp/previous-merge-frontier" || exit 2
  previous_merge=$pr_merge
done
# New committed content remains checked even though the base is already proved.
git -C "$pr_checkout" config user.name 'Automation' || exit 2
git -C "$pr_checkout" config user.email 'automation@example.invalid' || exit 2
printf 'workspace=%s\n' "$path_value" >"$pr_checkout/new-content.txt"
git -C "$pr_checkout" add new-content.txt || exit 2
git -C "$pr_checkout" commit -qm 'new private configuration fixture' || exit 2
cp "$tmp/default-frontier-before" "$tmp/pr-restored-frontier" || exit 2
output=$(cd "$pr_checkout" && AUTOTQFT_PRIVACY_FRONTIER="$tmp/pr-restored-frontier" "$scanner" incremental 2>&1)
if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'frontier=warm' ||
  ! printf '%s' "$output" | grep -q 'scope=history.*rule=local_absolute_path'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=pr_new_content' >&2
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
git init -q "$math_repo" || exit 2
git -C "$math_repo" config user.name 'Automation' || exit 2
git -C "$math_repo" config user.email 'automation@example.invalid' || exit 2
printf '%s\n' 'A@A-np.eye(n)' >"$math_repo/expression.py.txt"
git -C "$math_repo" add expression.py.txt || exit 2
git -C "$math_repo" commit -qm 'Explain A@A-np.eye(n)' || exit 2
output=$(cd "$math_repo" && "$scanner" all 2>&1)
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
# a byte-different scanner = a different ruleset: the frontier must invalidate (cold rescan)
cp "$scanner" "$tmp/scanner_v2.sh" || exit 2
chmod u+w "$tmp/scanner_v2.sh" || exit 2
printf '# ruleset drift\n' >>"$tmp/scanner_v2.sh" || exit 2
chmod +x "$tmp/scanner_v2.sh" || exit 2
output=$(cd "$repo2" && "$tmp/scanner_v2.sh" incremental 2>&1)
if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'frontier=cold'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=frontier_ruleset' >&2
  exit 1
fi

# --- branch operation versus repository audit.  A push/PR gate proves current HEAD and
# must not inherit a finding from an unrelated fetched branch.  Explicit `all` still audits
# every ref, and the affected branch's own incremental gate must fail.
repo3=$tmp/repo3
git init -q "$repo3" || exit 2
git -C "$repo3" config user.name 'Automation' || exit 2
git -C "$repo3" config user.email 'automation@example.invalid' || exit 2
printf 'clean\n' >"$repo3/main.txt"
git -C "$repo3" add main.txt || exit 2
git -C "$repo3" commit -qm 'clean main' || exit 2
base_branch=$(git -C "$repo3" symbolic-ref --short HEAD) || exit 2
git -C "$repo3" checkout -qb side || exit 2
printf 'note=%s\n' "$cjk_value" >"$repo3/side.txt"
git -C "$repo3" add side.txt || exit 2
git -C "$repo3" commit -qm 'side fixture' || exit 2
git -C "$repo3" checkout -q "$base_branch" || exit 2

output=$(cd "$repo3" && "$scanner" incremental 2>&1)
if [ $? -ne 0 ] || ! printf '%s' "$output" | grep -q 'frontier=cold'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=current_head_scope' >&2
  exit 1
fi
output=$(cd "$repo3" && "$scanner" all 2>&1)
if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'scope=history' ||
  ! printf '%s' "$output" | grep -q 'rule=conversation_bleed'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=all_ref_audit' >&2
  exit 1
fi
git -C "$repo3" checkout -q side || exit 2
output=$(cd "$repo3" && "$scanner" incremental 2>&1)
if [ $? -ne 1 ] || ! printf '%s' "$output" | grep -q 'scope=history' ||
  ! printf '%s' "$output" | grep -q 'rule=conversation_bleed'; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=affected_branch' >&2
  exit 1
fi

# `all` must scan each distinct content blob once even when two worktree paths and
# committed history all expose the same bytes. Path-name checks remain per path.
repo4=$tmp/repo4
git init -q "$repo4" || exit 2
git -C "$repo4" config user.name 'Automation' || exit 2
git -C "$repo4" config user.email 'automation@example.invalid' || exit 2
printf 'workspace=%s\n' "$path_value" >"$repo4/first.txt"
cp "$repo4/first.txt" "$repo4/second.txt" || exit 2
git -C "$repo4" add first.txt second.txt || exit 2
git -C "$repo4" commit -qm 'duplicate content fixture' || exit 2
output=$(cd "$repo4" && "$scanner" all 2>&1)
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
    "$scanner" history 2>&1
)
status=$?
batch_calls=$(grep -c '^cat-file --batch$' "$trace" || true)
per_blob_calls=$(grep -c '^cat-file blob ' "$trace" || true)
if [ "$status" -ne 1 ] || [ "$batch_calls" -ne 1 ] ||
  [ "$per_blob_calls" -ne 0 ]; then
  printf '%s\n' 'privacy_scan_selftest=FAIL case=history_batch_transport' >&2
  exit 1
fi

printf 'privacy_scan_selftest=PASS cases=%d\n' "$((32 + cluster_cases + email_cases))"
