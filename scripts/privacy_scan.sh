#!/usr/bin/env bash

# Lightweight deterministic lint for common plaintext privacy leaks.
# This is intentionally not a language parser, archive inspector or DLP system.

set -u
set -o pipefail
shopt -s nocasematch

mode=${1:-all}
case "$mode" in
  worktree|staged|history|all|incremental) ;;
  file)
    [ "$#" -ge 2 ] || {
      printf '%s\n' 'usage: privacy_scan.sh file <path> [<path> ...]' >&2
      exit 2
    }
    ;;
  *)
    printf '%s\n' 'usage: privacy_scan.sh [worktree|staged|history|all|incremental] | file <path> ...' >&2
    exit 2
    ;;
esac

# Absolute path to this script BEFORE any cd -- the incremental mode's ruleset hash is the
# content hash of the scanner itself (rules + engine as one versioned unit).
script_self=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)/$(basename -- "$0")

root=$(git rev-parse --show-toplevel 2>/dev/null) || {
  printf '%s\n' 'privacy_scan=ERROR reason=not_a_git_repository' >&2
  exit 2
}
cd "$root" || exit 2

tmp=$(mktemp -d "${TMPDIR:-/tmp}/autotqft-privacy.XXXXXX") || exit 2
cleanup() { rm -rf "$tmp"; }
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

# VERIFIED FRONTIER (incremental mode).  The operation being judged is the current HEAD,
# not every other branch fetched into the same clone.  Invariant preserved: every blob
# reachable from current HEAD is either (a) judged clean under the CURRENT ruleset at a
# recorded frontier, or (b) in the delta scanned now -- exactly-once coverage, never
# truncation.  Blobs are content-addressed and immutable, so a clean verdict for (ruleset,
# blob) is permanent; re-scanning verified blobs every push is recomputing a pure function.
# A frontier from another branch is still safe: current-HEAD MINUS reachable-from-old-tips
# scans every byte not proved at that frontier.  Full rescan triggers (fail CLOSED to
# completeness): ruleset hash mismatch; frontier missing/corrupt; a recorded tip object no
# longer present.  History REWRITES need no trigger because replacement commits are new
# objects.  Only a PASS advances the frontier.  `all` deliberately snapshots every ref and
# advances a repository-wide frontier; weekly/manual CI re-runs it as an independent audit.
# Linked worktrees in one clone share immutable Git objects and therefore share
# the same verified (ruleset, blob) facts.  Keep the default frontier under the
# common Git directory so an isolated exact-tip gate does not cold-rescan the
# entire reachable history merely because its worktree has a different root.
# An explicit override remains available for CI or deliberately isolated scans.
git_common_dir=$(git rev-parse --git-common-dir 2>/dev/null) || exit 2
case "$git_common_dir" in
  /*) ;;
  *) git_common_dir=$root/$git_common_dir ;;
esac
frontier_file=${AUTOTQFT_PRIVACY_FRONTIER:-$git_common_dir/autotqft/privacy_frontier}
frontier_state=cold
ruleset=$(git hash-object "$script_self") || exit 2
old_tips=

# Tip snapshot at scan START: a PASS records THESE tips as the new frontier, never the
# end-of-scan refs -- a commit landing mid-scan must fall in the NEXT delta, not be claimed
# verified unscanned.  Per-push/PR incremental scans bind current HEAD only.  Explicit `all`
# scans bind every ref.  For `all`, --all enumeration at T>snapshot covers the snapshot's
# reachable set provided no ref is deleted mid-scan; local pushes are serialized and CI
# scans immutable checkouts.
head_snapshot_tip=$(git rev-parse --verify -q HEAD)
all_snapshot_tips=$({ git for-each-ref --format='%(objectname)'
                       git rev-parse --verify -q HEAD; } | sort -u)
case "$mode" in
  all) snapshot_tips=$all_snapshot_tips ;;
  *) snapshot_tips=$head_snapshot_tip ;;
esac

read_frontier() {
  [ -f "$frontier_file" ] || return 1
  grep -q "^ruleset $ruleset\$" "$frontier_file" || return 1
  local kind val tips=
  while IFS=' ' read -r kind val; do
    case "$kind" in
      ruleset) [ "$val" = "$ruleset" ] || return 1 ;;
      tip)
        git cat-file -e "$val^{commit}" 2>/dev/null || return 1
        tips="$tips $val"
        ;;
      *) return 1 ;;
    esac
  done <"$frontier_file"
  old_tips=$tips
  return 0
}

write_frontier() {
  [ -n "$snapshot_tips" ] || return 0
  mkdir -p "$(dirname "$frontier_file")" 2>/dev/null || return 0
  {
    printf 'ruleset %s\n' "$ruleset"
    # shellcheck disable=SC2086 -- deliberate word-splitting of the sha snapshot
    printf 'tip %s\n' $snapshot_tips
  } >"$frontier_file.tmp" 2>/dev/null && mv "$frontier_file.tmp" "$frontier_file"
}

items=0
findings=0
errors=0
mkdir "$tmp/seen_blobs" || exit 2

scan_name() {
  local scope=$1
  local logical_name=$2
  local ordinal=$3

  if [[ "$logical_name" =~ (^|/)(\.env(\.|$)|\.netrc$|id_rsa$|credentials?(\.|$)|secrets?(\.|$)) ]]; then
    printf 'privacy_finding scope=%s file_ordinal=%d line=0 rule=sensitive_filename\n' \
      "$scope" "$ordinal" >&2
    findings=$((findings + 1))
  fi
  if [[ "$logical_name" =~ (^|/)clusters\.local\.(json|toml|ya?ml)$ ]]; then
    printf 'privacy_finding scope=%s file_ordinal=%d line=0 rule=private_cluster_config\n' \
      "$scope" "$ordinal" >&2
    findings=$((findings + 1))
  fi
}

cat >"$tmp/scan_engine.pl" <<'PERL'
use strict;
use warnings;

my $environment_lookup = qr{(?:
  process\.env\.[A-Za-z_][A-Za-z0-9_]*
  | os\.getenv\(\s*['"][A-Za-z_][A-Za-z0-9_]*['"]\s*\)
  | os\.environ\[\s*['"][A-Za-z_][A-Za-z0-9_]*['"]\s*\]
)}x;

sub without_inline_comment {
  my ($raw) = @_;
  my ($quote, $escaped) = (q{}, 0);
  for my $i (0 .. length($raw) - 1) {
    my $char = substr($raw, $i, 1);
    if ($escaped) { $escaped = 0; next; }
    if ($char eq "\\") { $escaped = 1; next; }
    if ($quote ne q{}) { $quote = q{} if $char eq $quote; next; }
    if ($char eq q{'} || $char eq q{"}) { $quote = $char; next; }
    # Whitespace separates a comment from a value. An attached or escaped hash
    # may be literal shell data, and hashes inside quotes always remain data.
    return substr($raw, 0, $i)
      if $char eq '#' && ($i == 0 || substr($raw, $i - 1, 1) =~ /\s/);
  }
  return $raw;
}

sub value {
  my ($raw) = @_;
  $raw =~ s/^\s+|\s+$//g;
  $raw =~ s/[;,]\s*$//;
  $raw = $1 if $raw =~ /^['"]([^'"\r\n]*)['"]$/;
  return $raw;
}

sub safe_value {
  my ($raw, $literal) = @_;
  my $v = value($raw);
  return 1 if $v eq q{} || $v =~ /^(?:REDACTED|PLACEHOLDER|DUMMY|TEST_ONLY|NOT_A_SECRET)$/i;
  return 1 if $v =~ /^\$(?:[A-Za-z_][A-Za-z0-9_]*|\{[A-Za-z_][A-Za-z0-9_]*\})$/;
  return 1 if $v =~ /^\$\{\{\s*(?:secrets|env|vars)\.[A-Za-z_][A-Za-z0-9_]*\s*\}\}$/;
  return 0 if $literal;
  return 1 if $v =~ /^$environment_lookup$/;
  return 0;
}

sub safe_endpoint {
  my ($raw) = @_;
  my $v = value($raw);
  return 1 if safe_value($v);
  return 1 if $v =~ m{^https?://(?:[^/]+\.)?example\.(?:invalid|test|com|net|org)(?::\d+)?(?:/.*)?$}i;
  return 1 if $v =~ m{^(?:https?://)?(?:192\.0\.2|198\.51\.100|203\.0\.113)\.\d{1,3}(?::\d+)?(?:/.*)?$}i;
  # This exact public scientific endpoint is a versioned external-source
  # identity, not an internal service address. Keep the allowlist narrow:
  # other real endpoints still require review.
  return 1 if $v =~ m{^https://www\.math\.ksu\.edu/~gerald/voas/(?:mtc/)?$}i;
  return 1 if $v eq '{';  # JSON-Schema property declaration, not a value.
  # A field reference contains no endpoint literal. The scanner remains a
  # plaintext lint and judges the referenced literal where it is declared.
  return 1 if $v =~ /^(?:[A-Za-z_][A-Za-z0-9_]*)(?:(?:\.[A-Za-z_][A-Za-z0-9_]*)|(?:\[['"][A-Za-z_][A-Za-z0-9_]*['"]\]))+$/;
  return 0;
}

sub safe_ssh_destination {
  my ($raw) = @_;
  my $v = value($raw);
  return 1 if safe_value($v, 1);
  return 1 if $v =~ /^(?:null|None)$/;
  return 1 if $v =~ /^(?:[A-Za-z0-9_.-]+\@)?(?:[A-Za-z0-9.-]+\.)?example\.(?:invalid|test|com|net|org)$/i;
  return 1 if $v =~ /^(?:[A-Za-z0-9_.-]+\@)?(?:192\.0\.2|198\.51\.100|203\.0\.113)\.\d{1,3}$/;
  return 0;
}

sub safe_cluster_setting {
  my ($raw) = @_;
  $raw = without_inline_comment($raw);
  return 1 if safe_ssh_destination($raw);
  # Runtime expressions are permitted only as unquoted scalar source values.
  # Lists, URI authorities and quoted scalars remain literal destinations.
  return 1 if $raw =~ /^$environment_lookup\s*(?:[,;}\])]|$)/;
  # Only scalar source syntax may be a field reference. Bare dotted values
  # are also DNS names; list members and URI authorities are always literals.
  # An explicit call delimiter or following keyword argument disambiguates
  # an attribute lookup. Plain .get(key) is allowed without a literal fallback.
  return 1 if $raw =~ /^[A-Za-z_][A-Za-z0-9_.]*\.get\(['"][A-Za-z_][A-Za-z0-9_]*['"]\)[)]*\s*(?:[,}]|$)/;
  return 1 if $raw =~ /^[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)+\s*(?:\)+\s*(?:[,}]|$)|,\s*[A-Za-z_][A-Za-z0-9_]*\s*=)/;
  return 1 if $raw =~ /^[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)+\s*,\s*['"][A-Za-z_][A-Za-z0-9_]*['"]\s*:.*[}\]]\)+\s*$/;
  # Read one scalar, preserving quotes and leaving later fields to the caller.
  if ($raw =~ /^((['"])(?:\\.|(?!\2).)*?\2)\s*(?:[,}\])]|$)/) { $raw = $1; }
  elsif ($raw =~ /^([^,}\r\n]+)/) { $raw = $1; }
  return safe_ssh_destination($raw);
}

sub scan_handle {
  my ($blob, $scope, $ordinal) = @_;
  my %seen;
  my $found = 0;
  my $is_plaintext = 1;
  my @conversation_bleed_lines;
  my $ssh_hops = 0;
  my $finding = sub {
    my ($line, $rule) = @_;
    return if $seen{"$line:$rule"}++;
    print STDERR "privacy_finding scope=$scope file_ordinal=$ordinal line=$line rule=$rule\n";
    $found = 1;
  };

  my $line_number = 0;
  while (my $line = <$blob>) {
    $line_number++;

    if ($line =~ /^\s*(?:export\s+)?['"]?([A-Za-z_][A-Za-z0-9_.-]*)['"]?\s*[:=]\s*([^\r\n]*)/) {
      my ($key, $raw) = ($1, $2);
      $raw = without_inline_comment($raw);
      $key =~ s/([a-z0-9])([A-Z])/$1_$2/g;
      $key = lc($key);
      $key =~ s/[^a-z0-9]+/_/g;
      $finding->($line_number, 'credential_literal')
        if $key =~ /(?:^|_)(?:api_key|api_token|access_token|auth_token|session_token|client_secret|private_key|password|passwd|secret|credentials?)$/
          && $key ne 'persist_credentials' && !safe_value($raw);
      $finding->($line_number, 'private_api_or_endpoint')
        if $key =~ /(?:^|_)(?:api_base|api_base_url|base_url|api_endpoint|service_endpoint|private_endpoint|internal_endpoint|database_url|remote_url)$/
          && !safe_endpoint($raw);
      $finding->($line_number, 'operational_dump')
        if $key =~ /^(?:raw_env|raw_environment|environment_dump|argv_dump|command_line_dump|stack_trace|traceback)$/
          && !safe_value($raw);
    }

    $finding->($line_number, 'private_key_material')
      if $line =~ /-----BEGIN\s+(?:[A-Z0-9]+\s+)?PRIVATE\s+KEY-----/i;
    $finding->($line_number, 'known_credential_format')
      if $line =~ /(?:AKIA|ASIA)[A-Z0-9]{16}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk[-_](?:proj[-_])?[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{10,}/;
    $finding->($line_number, 'authorization_material')
      if $line =~ /Authorization\s*[:=]\s*(?:Basic|Bearer|Token|ApiKey)\s+(?!REDACTED|PLACEHOLDER|DUMMY|\$)[^\s"',;]+/i;
    $finding->($line_number, 'local_absolute_path')
      if $line =~ m{/(?:Users|home)/[A-Za-z0-9._-]{2,}(?:/|$)}
        || $line =~ m{[A-Za-z]:\\Users\\[A-Za-z0-9._ -]{2,}(?:\\|$)};
    $finding->($line_number, 'private_network_endpoint')
      if $line =~ m{https?://(?:localhost|127\.0\.0\.1|10\.[0-9.]+|192\.168\.[0-9.]+|172\.(?:1[6-9]|2[0-9]|3[01])\.[0-9.]+|[A-Za-z0-9.-]+\.(?:internal|local|lan|corp))(?::\d+)?(?:/|\b)}i;

    # Cluster endpoints often occur without an HTTP scheme, in SSH commands,
    # JSON, logs or prose. Check RFC1918 literals independent of a known site.
    while ($line =~ /(?<![\w.])((?:10|192\.168|172\.(?:1[6-9]|2[0-9]|3[01]))(?:\.\d{1,3}){2,3})(?!\w|\.\d)/g) {
      my @octets = split /\./, $1;
      $finding->($line_number, 'private_network_address')
        if @octets == 4 && !grep { $_ > 255 } @octets;
    }
    while ($line =~ /(?:^\s*(?:export\s+)?|[{,]\s*(?=["']))(["']?)(ssh_host|ssh_user|login_host|jump_host|cluster_host|compute_host|pbs_server|job_owner|exec_host|execution_host|exec_vnode|PBS_O_HOST)\1\s*[:=]\s*/ig) {
      my $setting = substr($line, pos($line));
      $finding->($line_number, 'private_cluster_setting') unless safe_cluster_setting($setting);
    }
    my $hop_text = $line;
    while (1) {
      if (!$ssh_hops) {
        last unless $hop_text =~ /["']?(?:ssh_hops|login_hosts|compute_hosts)["']?\s*[:=]\s*\[/g;
        $ssh_hops = 1;
      }
      last unless $hop_text =~ /(["'])((?:\\.|(?!\1).)*?)\1|(\])/g;
      if (defined $3) { $ssh_hops = 0; next; }
      $finding->($line_number, 'private_ssh_destination') unless safe_ssh_destination($2);
    }
    while ($line =~ m{\bssh://([^\s/"'<>]+)}g) {
      $finding->($line_number, 'private_ssh_destination') unless safe_ssh_destination($1);
    }
    if ($line =~ /\b(?:ssh|scp|rsync)\s/) {
      while ($line =~ /\b([A-Za-z_][A-Za-z0-9_.-]*\@[A-Za-z0-9_.-]+)/g) {
        $finding->($line_number, 'private_ssh_destination') unless safe_ssh_destination($1);
      }
    }

    # Conversation-bleed is a whole-blob plaintext convention, not a binary parser. A
    # UTF-8 sequence cannot cross an ASCII newline, so per-line decoding plus a NUL check
    # decides the complete blob in one streaming pass. Hold only candidate line numbers
    # until EOF: any later binary evidence invalidates every candidate without retaining
    # content.
    $is_plaintext = 0 if index($line, "\0") >= 0;
    my $decoded = $line;
    if (!utf8::decode($decoded)) {
      $is_plaintext = 0;
    } elsif ($decoded =~ /[\x{3000}-\x{303F}\x{3040}-\x{30FF}\x{3400}-\x{4DBF}\x{4E00}-\x{9FFF}\x{AC00}-\x{D7AF}\x{FF00}-\x{FFEF}]/) {
      push @conversation_bleed_lines, $line_number;
    }

    while ($line =~ /([A-Z0-9._%+-]+\@[A-Z0-9.-]+\.[A-Z]{2,})/ig) {
      my $mail = $1;
      # A matrix product followed by a NumPy constructor is an expression
      # token. Parentheses alone do not excuse an address: ordinary mailboxes
      # followed by a parenthesized note must still be reported.
      next if substr($line, pos($line)) =~ /^\s*\(/
        && $mail =~ /\A[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*\@
                     (?:[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*[+-])?
                     (?:np|numpy)\.(?:array|eye|identity|zeros|ones|diag)\z/x;
      $finding->($line_number, 'personal_email')
        unless $mail =~ /\@(?:[A-Za-z0-9-]+\.)*example\.(?:invalid|test|com|net|org)$/i
          || $mail =~ /^noreply\@anthropic\.com$|\@users\.noreply\.github\.com$/i;
    }
  }

  if ($is_plaintext) {
    $finding->($_, 'conversation_bleed') for @conversation_bleed_lines;
  }
  return $found;
}

my $mode = shift @ARGV // q{};
if ($mode eq 'single') {
  my ($scope, $ordinal) = @ARGV;
  exit(scan_handle(*STDIN, $scope, $ordinal) ? 1 : 0);
} elsif ($mode eq 'batch') {
  my ($scope, $first_ordinal, $summary_path, $spool_path) = @ARGV;
  my $ordinal = $first_ordinal;
  my $blobs = 0;
  my $found_blobs = 0;
  binmode STDIN;
  while (my $header = <STDIN>) {
    chomp $header;
    $header =~ /^([0-9a-f]{40,64}) blob ([0-9]+)$/ or exit 2;
    my $remaining = 0 + $2;
    open my $out, '>', $spool_path or exit 2;
    binmode $out;
    while ($remaining > 0) {
      my $want = $remaining > 1048576 ? 1048576 : $remaining;
      my $buffer = q{};
      my $read = read(STDIN, $buffer, $want);
      defined($read) && $read > 0 or exit 2;
      print {$out} $buffer or exit 2;
      $remaining -= $read;
    }
    close $out or exit 2;
    my $separator = q{};
    read(STDIN, $separator, 1) == 1 && $separator eq "\n" or exit 2;
    open my $blob, '<', $spool_path or exit 2;
    binmode $blob;
    $found_blobs++ if scan_handle($blob, $scope, $ordinal);
    close $blob or exit 2;
    unlink $spool_path or exit 2;
    $blobs++;
    $ordinal++;
  }
  open my $summary, '>', $summary_path or exit 2;
  print {$summary} "$blobs $found_blobs\n" or exit 2;
  close $summary or exit 2;
  exit 0;
}
exit 2;
PERL

scan_blob() {
  local scope=$1
  local ordinal=$2
  local status=0

  perl "$tmp/scan_engine.pl" single "$scope" "$ordinal" || status=$?

  case "$status" in
    0) ;;
    1) findings=$((findings + 1)) ;;
    *)
      errors=$((errors + 1))
      printf 'privacy_scan_error scope=%s file_ordinal=%d\n' "$scope" "$ordinal" >&2
      ;;
  esac
}

scan_blob_cached() {
  local scope=$1
  local ordinal=$2
  local object_id=$3
  if [ -n "$object_id" ] && [ -e "$tmp/seen_blobs/$object_id" ]; then
    return 0
  fi
  scan_blob "$scope" "$ordinal"
  if [ -n "$object_id" ]; then
    : >"$tmp/seen_blobs/$object_id" || errors=$((errors + 1))
  fi
}

scan_blob_file_cached() {
  local scope=$1
  local ordinal=$2
  local object_id
  object_id=$(git hash-object "$tmp/blob" 2>/dev/null) || object_id=
  scan_blob_cached "$scope" "$ordinal" "$object_id" <"$tmp/blob"
}

scan_worktree() {
  git ls-files -co --exclude-standard -z >"$tmp/list" || {
    errors=$((errors + 1)); return;
  }
  while IFS= read -r -d '' path; do
    items=$((items + 1))
    scan_name worktree "$path" "$items"
    if [ -L "$path" ]; then
      readlink "$path" >"$tmp/blob" 2>/dev/null || {
        errors=$((errors + 1)); continue;
      }
      scan_blob_file_cached worktree "$items"
    elif [ -f "$path" ]; then
      cat "./$path" >"$tmp/blob" 2>/dev/null || {
        errors=$((errors + 1)); continue;
      }
      scan_blob_file_cached worktree "$items"
    fi
  done <"$tmp/list"
}

scan_worktree_names() {
  git ls-files -co --exclude-standard -z >"$tmp/wt_names" || {
    errors=$((errors + 1)); return;
  }
  while IFS= read -r -d '' path; do
    items=$((items + 1))
    scan_name worktree "$path" "$items"
  done <"$tmp/wt_names"
}

scan_changed_worktree_content() {
  # Only bytes that differ from the index plus untracked bytes belong to the
  # worktree content delta. Clean tracked bytes are immutable history blobs and
  # are scanned there once; staged bytes are scanned by scan_staged.
  (
    git diff --name-only -z || exit 9
    git ls-files --others --exclude-standard -z || exit 9
  ) >"$tmp/worktree_changed_raw" || {
    errors=$((errors + 1)); return;
  }
  sort -zu <"$tmp/worktree_changed_raw" >"$tmp/worktree_changed"
  while IFS= read -r -d '' path; do
    if [ -L "$path" ]; then
      items=$((items + 1))
      readlink "$path" >"$tmp/blob" 2>/dev/null || {
        errors=$((errors + 1)); continue;
      }
      scan_blob_file_cached worktree "$items"
    elif [ -f "$path" ]; then
      items=$((items + 1))
      cat "./$path" >"$tmp/blob" 2>/dev/null || {
        errors=$((errors + 1)); continue;
      }
      scan_blob_file_cached worktree "$items"
    fi
  done <"$tmp/worktree_changed"
}

scan_staged() {
  # `staged` judges the bytes that this commit would change, not every
  # unchanged blob already present in the index.  Committed blobs are covered
  # by the incremental verified-frontier/history proof; rescanning the entire
  # index here is duplicate work and grows with repository size rather than
  # with the outbound change.  An unborn repository has no predecessor tree,
  # so its complete index is the staged delta.
  if git rev-parse --verify -q HEAD >/dev/null; then
    git diff --cached --name-only --diff-filter=d -z >"$tmp/list" || {
      errors=$((errors + 1)); return;
    }
  else
    git ls-files --cached -z >"$tmp/list" || {
      errors=$((errors + 1)); return;
    }
  fi
  while IFS= read -r -d '' path; do
    items=$((items + 1))
    scan_name staged "$path" "$items"
    if git show ":$path" >"$tmp/blob" 2>/dev/null; then
      scan_blob_file_cached staged "$items"
    else
      errors=$((errors + 1))
    fi
  done <"$tmp/list"
}

scan_history() {
  # Args = the revision set to enumerate: `--all` for the full audit, or the snapshot tips
  # (optionally `--not <old tips>`) for the incremental delta.
  git log "$@" --format= --name-only -z >"$tmp/history_paths" || {
    errors=$((errors + 1)); return;
  }
  while IFS= read -r -d '' path; do
    [ -n "$path" ] || continue
    items=$((items + 1))
    scan_name history "$path" "$items"
  done <"$tmp/history_paths"

  git rev-list --objects "$@" >"$tmp/objects" || {
    errors=$((errors + 1)); return;
  }
  while IFS=' ' read -r object_id _; do
    printf '%s\n' "$object_id"
  done <"$tmp/objects" | sort -u >"$tmp/object_ids"
  git cat-file --batch-check='%(objectname) %(objecttype)' \
    <"$tmp/object_ids" >"$tmp/object_types" || {
      errors=$((errors + 1)); return;
    }
  : >"$tmp/blob_ids"
  while IFS=' ' read -r object_id object_type; do
    [ "$object_type" = blob ] || continue
    case " $BLOB_DEBT_OBJECTS " in
      *" $object_id "*) continue ;;                # named historical debt, content-addressed
    esac
    [ -e "$tmp/seen_blobs/$object_id" ] && continue
    printf '%s\n' "$object_id" >>"$tmp/blob_ids"
  done <"$tmp/object_types"
  local blob_count first_ordinal batch_count batch_findings
  blob_count=$(wc -l <"$tmp/blob_ids" | tr -d ' ')
  [ "$blob_count" -gt 0 ] || return 0
  first_ordinal=$((items + 1))
  items=$((items + blob_count))
  : >"$tmp/batch_summary"
  if ! git cat-file --batch <"$tmp/blob_ids" |
      perl "$tmp/scan_engine.pl" batch history "$first_ordinal" \
        "$tmp/batch_summary" "$tmp/batch_blob"; then
    errors=$((errors + 1))
    return
  fi
  if ! IFS=' ' read -r batch_count batch_findings <"$tmp/batch_summary" ||
      ! [[ "$batch_count" =~ ^[0-9]+$ ]] ||
      ! [[ "$batch_findings" =~ ^[0-9]+$ ]] ||
      [ "$batch_count" -ne "$blob_count" ]; then
    errors=$((errors + 1))
    return
  fi
  findings=$((findings + batch_findings))
  while IFS= read -r object_id; do
    : >"$tmp/seen_blobs/$object_id" || errors=$((errors + 1))
  done <"$tmp/blob_ids"
}

scan_file_paths() {
  # Same rules as the tree scopes, applied to explicitly named files (fast per-file
  # lint for edit-time hooks; the tree and history scopes remain the complete scan).
  local path rel
  for path in "$@"; do
    case "$path" in
      "$root"/*) rel=${path#"$root"/} ;;
      *) rel=$path ;;
    esac
    items=$((items + 1))
    scan_name file "$rel" "$items"
    if [ -L "$path" ] || [ -L "$rel" ]; then
      readlink "$path" >"$tmp/blob" 2>/dev/null || readlink "$rel" >"$tmp/blob" 2>/dev/null || {
        errors=$((errors + 1)); continue;
      }
      scan_blob_file_cached file "$items"
    elif [ -f "$path" ]; then
      cat "$path" >"$tmp/blob" 2>/dev/null || { errors=$((errors + 1)); continue; }
      scan_blob_file_cached file "$items"
    elif [ -f "$rel" ]; then
      cat "./$rel" >"$tmp/blob" 2>/dev/null || { errors=$((errors + 1)); continue; }
      scan_blob_file_cached file "$items"
    else
      errors=$((errors + 1))
      printf 'privacy_scan_error scope=file file_ordinal=%d reason=unreadable\n' "$items" >&2
    fi
  done
}

# NAMED historical debt (audit 2026-07-22): five pre-tripwire commits quote lead rulings in
# Chinese in their message bodies, and six historical BLOB versions of two prototype files
# carried the same quotes (forward-fixed at HEAD; the old objects persist in history).
# Both are immutable without a history rewrite, which governance reserves for hard-PII
# remediation; they are accepted, NAMED (content-addressed), and to be scrubbed if such a
# rewrite ever happens for stronger reasons.  New commits and new blobs get no exemption.
MESSAGE_DEBT_COMMITS='82d95e03fcf969ffb11ed7881883c612e3f3cc5e 18f61afebab3578b2a77c3fd3238b3be2777edc4 f54a067619054b1da3d1c11975d296d6e12ff8e5 73140250b39ec543400a9a751fbee1f37d0277f4 dcad48eed9399cc26d86cd07c980929164a42ce4'
BLOB_DEBT_OBJECTS='78de7b8477804bbc7369ea8bc3959c590d778724 7b7e1b11e4e20fb21a8ab4ae5cd742c05b6861ac 17981a22f58ea9ffe0a5d77b36627b68ca7d9467 57c38419367cf237201696e6215ef291002de877 a437dc27720042df5a662fd0587b4415af96dfc9 501bbf3cf77e7d2cda7479827068ba5b0d2980ce'

scan_commit_messages() {
  # Commit OBJECTS were a scan blind spot: emails/paths/CJK in a message sailed past a
  # blob-only scan.  Args = the revision set (--all, or snapshot --not old-tips for the
  # incremental delta).  One pseudo-blob per call: findings report scope=commits; locate
  # the offender by grepping `git log --format='%h %B'` for the finding's content class.
  items=$((items + 1))
  git log "$@" --format='commit %H%n%B' >"$tmp/msgs_raw" || { errors=$((errors + 1)); return; }
  awk -v debt="$MESSAGE_DEBT_COMMITS" '
    BEGIN { n = split(debt, a, " "); for (i = 1; i <= n; i++) skiplist[a[i]] = 1 }
    /^commit [0-9a-f]{40}$/ { skip = ($2 in skiplist); next }
    !skip { print }
  ' <"$tmp/msgs_raw" >"$tmp/blob"
  scan_blob commits "$items" <"$tmp/blob"
}

scan_incremental() {
  # NAMES: full sweep (pure-bash check, no subprocess -- cheap at any tree size).
  # CONTENT: only paths differing from the committed state (unstaged diff, staged diff,
  # untracked) -- an unmodified tracked file's bytes ARE its committed blob, covered by
  # frontier-or-delta below.  Same pure-function argument as the history frontier.
  scan_worktree_names
  (
    git diff --name-only -z || exit 9
    if git rev-parse --verify -q HEAD >/dev/null; then
      git diff --cached --name-only -z || exit 9
    else
      git ls-files --cached -z || exit 9               # unborn HEAD: all of the index is new
    fi
    git ls-files --others --exclude-standard -z || exit 9
  ) >"$tmp/changed_raw" || { errors=$((errors + 1)); return; }
  sort -zu <"$tmp/changed_raw" >"$tmp/changed"
  while IFS= read -r -d '' path; do
    if [ -L "$path" ]; then
      items=$((items + 1))
      readlink "$path" >"$tmp/blob" 2>/dev/null || { errors=$((errors + 1)); continue; }
      scan_blob_file_cached worktree "$items"
    elif [ -f "$path" ]; then
      items=$((items + 1))
      cat "./$path" >"$tmp/blob" 2>/dev/null || { errors=$((errors + 1)); continue; }
      scan_blob_file_cached worktree "$items"
    fi
    if git show ":$path" >"$tmp/blob" 2>/dev/null; then  # the STAGED version may differ from
      items=$((items + 1))                               # the worktree bytes; judge it too
      scan_blob_file_cached staged "$items"
    fi
  done <"$tmp/changed"                                   # deletions land here and skip: legit
  [ -n "$snapshot_tips" ] || return 0                    # unborn repo: no committed history yet
  if read_frontier && [ -n "$old_tips" ]; then
    frontier_state=warm
    # shellcheck disable=SC2086 -- deliberate word-splitting of validated commit shas
    scan_history $snapshot_tips --not $old_tips
    # shellcheck disable=SC2086
    scan_commit_messages $snapshot_tips --not $old_tips
  else
    frontier_state=cold
    # shellcheck disable=SC2086
    scan_history $snapshot_tips
    # shellcheck disable=SC2086
    scan_commit_messages $snapshot_tips
  fi
}

case "$mode" in
  worktree) scan_worktree ;;
  staged) scan_staged ;;
  history) scan_history --all; scan_commit_messages --all ;;
  file) shift; scan_file_paths "$@" ;;
  incremental) scan_incremental ;;
  all)
    scan_worktree_names
    scan_changed_worktree_content
    scan_staged
    scan_history --all
    scan_commit_messages --all
    ;;
esac

suffix=
[ "$mode" = incremental ] && suffix=" frontier=$frontier_state"
if [ "$errors" -ne 0 ]; then
  printf 'privacy_scan=ERROR items=%d errors=%d%s\n' "$items" "$errors" "$suffix" >&2
  exit 2
fi
if [ "$findings" -ne 0 ]; then
  printf 'privacy_scan=FINDING items=%d findings=%d%s\n' "$items" "$findings" "$suffix" >&2
  exit 1
fi
case "$mode" in
  incremental|all) write_frontier ;;
esac
printf 'privacy_scan=PASS items=%d%s\n' "$items" "$suffix"
