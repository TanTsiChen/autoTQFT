#!/usr/bin/env bash

# Lightweight deterministic lint for common plaintext privacy leaks.
# XZ streams are decoded under explicit limits; this is not a general archive
# inspector, language parser or DLP system.

set -u
set -o pipefail
shopt -s nocasematch

mode=${1:-incremental}
case "$mode" in
  worktree|staged|incremental) ;;
  file)
    [ "$#" -ge 2 ] || {
      printf '%s\n' 'usage: privacy_scan.sh file <path> [<path> ...]' >&2
      exit 2
    }
    ;;
  *)
    printf '%s\n' 'usage: privacy_scan.sh [worktree|staged|incremental] | file <path> ...' >&2
    exit 2
    ;;
esac

# Resolve the scanner before changing directory; its bytes identify cached rules.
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

# Main is the scope boundary, independently of cache validity. CI supplies the
# PR base or the previous main tip for a main push. Local gates use origin/main.
# Missing history/base is an error, never permission to scan the whole repository.
base_tip=
head_snapshot_tip=$(git rev-parse --verify -q HEAD)
if [ "$mode" != file ]; then
  base_ref=${AUTOTQFT_PRIVACY_BASE:-refs/remotes/origin/main}
  base_tip=$(git rev-parse --verify -q "$base_ref^{commit}") || {
    printf '%s\n' 'privacy_scan=ERROR reason=missing_main_base fetch_main_or_set_AUTOTQFT_PRIVACY_BASE' >&2
    exit 2
  }
  if [ "$(git rev-parse --is-shallow-repository)" = true ]; then
    printf '%s\n' 'privacy_scan=ERROR reason=shallow_history fetch_complete_main_delta' >&2
    exit 2
  fi
fi

# Cache only successful scans, scoped by BOTH the main base and scanner bytes.
# A PR stores its durable source head, not the disposable synthetic merge tip.
# Its merge resolution remains part of every PR check. An absent/corrupt cache
# or a changed base/ruleset merely rechecks base..HEAD; it never expands scope.
git_common_dir=$(git rev-parse --git-common-dir) || exit 2
case "$git_common_dir" in
  /*) ;;
  *) git_common_dir=$root/$git_common_dir ;;
esac
frontier_file=${AUTOTQFT_PRIVACY_FRONTIER:-$git_common_dir/autotqft/privacy_frontier}
frontier_state=cold
ruleset=$(git hash-object "$script_self") || exit 2
old_tip=
cache_tip=${AUTOTQFT_PRIVACY_TIP:-$head_snapshot_tip}
if [ "$mode" = incremental ] && [ -n "$cache_tip" ]; then
  cache_tip=$(git rev-parse --verify -q "$cache_tip^{commit}") &&
    git merge-base --is-ancestor "$cache_tip" "$head_snapshot_tip" || {
      printf '%s\n' 'privacy_scan=ERROR reason=cache_tip_outside_checked_history' >&2
      exit 2
    }
fi

read_frontier() {
  [ -f "$frontier_file" ] || return 1
  local kind val cached_rules= cached_base= cached_tip=
  while IFS=' ' read -r kind val; do
    case "$kind" in
      ruleset) cached_rules=$val ;;
      base) cached_base=$val ;;
      tip) cached_tip=$val ;;
      *) return 1 ;;
    esac
  done <"$frontier_file"
  [ "$cached_rules" = "$ruleset" ] && [ "$cached_base" = "$base_tip" ] || return 1
  [ -n "$cached_tip" ] && git cat-file -e "$cached_tip^{commit}" 2>/dev/null || return 1
  old_tip=$cached_tip
}

write_frontier() {
  [ -n "$cache_tip" ] || return 0
  mkdir -p "$(dirname "$frontier_file")" 2>/dev/null || return 0
  {
    printf 'ruleset %s\n' "$ruleset"
    printf 'base %s\n' "$base_tip"
    printf 'tip %s\n' "$cache_tip"
  } >"$frontier_file.tmp" 2>/dev/null && mv "$frontier_file.tmp" "$frontier_file"
}

items=0
findings=0
errors=0
mkdir "$tmp/seen_blobs" || exit 2

# Inspect the represented content of scientific XZ payloads, rather than random
# compressed bytes. Reject incomplete/trailing data and resource-limit failures;
# no partially decoded file can pass. The limits apply per Git blob.
cat >"$tmp/decode_xz.py" <<'PY'
import lzma
import sys

CHUNK = 1024 * 1024
MEMORY_LIMIT = 128 * CHUNK
OUTPUT_LIMIT = 256 * CHUNK
MAGIC = b'\xfd7zXZ\x00'


def decode(path):
    total = 0
    with open(path, 'rb') as source:
        pending = source.read(CHUNK)
        while True:
            while len(pending) < len(MAGIC):
                more = source.read(CHUNK)
                if not more:
                    break
                pending += more
            if not pending.startswith(MAGIC):
                raise ValueError('invalid stream header')
            decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ,
                                           memlimit=MEMORY_LIMIT)
            while not decoder.eof:
                decoded = decoder.decompress(pending, max_length=CHUNK)
                pending = b''
                total += len(decoded)
                if total > OUTPUT_LIMIT:
                    raise ValueError('decoded size limit')
                sys.stdout.buffer.write(decoded)
                if decoder.eof:
                    pending = decoder.unused_data
                elif decoder.needs_input:
                    pending = source.read(CHUNK)
                    if not pending:
                        raise ValueError('truncated stream')
            # XZ allows concatenated streams and padding in multiples of four.
            # All other trailing bytes are rejected, not silently ignored.
            padding = 0
            while True:
                if not pending:
                    pending = source.read(CHUNK)
                stripped = pending.lstrip(b'\x00')
                padding += len(pending) - len(stripped)
                pending = stripped
                if pending or not source.peek(1):
                    break
            if padding % 4:
                raise ValueError('invalid stream padding')
            if not pending:
                return


try:
    decode(sys.argv[1])
except (OSError, EOFError, ValueError, lzma.LZMAError):
    sys.stderr.write('privacy_decode=ERROR reason=invalid_or_over_limit_xz\n')
    sys.exit(2)
PY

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
  my ($raw, $source_assignment) = @_;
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
  # A local scalar name followed by another keyword argument is source syntax.
  # Standalone settings, exports, YAML/JSON and quoted values remain literals.
  return 1 if $source_assignment &&
    $raw =~ /^[A-Za-z_][A-Za-z0-9_]*\s*,\s*[A-Za-z_][A-Za-z0-9_]*\s*=/;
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
    while ($line =~ /(?:^\s*(?:export\s+)?|[{,]\s*(?=["']))(["']?)(ssh_host|ssh_user|login_host|jump_host|cluster_host|compute_host|pbs_server|job_owner|exec_host|execution_host|exec_vnode|PBS_O_HOST)\1\s*([:=])\s*/ig) {
      my $setting = substr($line, pos($line));
      my $source_assignment = $1 eq '' && $3 eq '=' && $line !~ /^\s*export\s+/i;
      $finding->($line_number, 'private_cluster_setting') unless safe_cluster_setting($setting, $source_assignment);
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

sub scan_file {
  my ($path, $scope, $ordinal, $decoder) = @_;
  open my $blob, '<', $path or exit 2;
  binmode $blob;
  my $prefix = q{};
  defined(read($blob, $prefix, 6)) or exit 2;
  seek($blob, 0, 0) or exit 2;
  if ($prefix eq "\xfd7zXZ\x00") {
    close $blob or exit 2;
    open my $decoded, '-|', 'python3', '-I', '-S', $decoder, $path or exit 2;
    binmode $decoded;
    my $found = scan_handle($decoded, $scope, $ordinal);
    close $decoded or exit 2;
    return $found;
  }
  my $found = scan_handle($blob, $scope, $ordinal);
  close $blob or exit 2;
  return $found;
}

my $mode = shift @ARGV // q{};
if ($mode eq 'single') {
  my ($scope, $ordinal, $path, $decoder) = @ARGV;
  exit(scan_file($path, $scope, $ordinal, $decoder) ? 1 : 0);
} elsif ($mode eq 'batch') {
  my ($scope, $first_ordinal, $summary_path, $spool_path, $decoder) = @ARGV;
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
    $found_blobs++ if scan_file($spool_path, $scope, $ordinal, $decoder);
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

  perl "$tmp/scan_engine.pl" single "$scope" "$ordinal" \
    "$tmp/blob" "$tmp/decode_xz.py" || status=$?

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
  # The standalone mode checks the main-relative tree delta. Incremental mode
  # checks only uncommitted versions here; committed versions belong to history.
  local compare_tip=${1:-$base_tip}
  (
    git diff --name-only --no-renames -z "$compare_tip" -- || exit 9
    git ls-files --others --exclude-standard -z || exit 9
  ) >"$tmp/wt_raw" || { errors=$((errors + 1)); return; }
  sort -zu <"$tmp/wt_raw" >"$tmp/wt_paths"
  while IFS= read -r -d '' path; do
    if [ -L "$path" ]; then
      items=$((items + 1))
      scan_name worktree "$path" "$items"
      readlink "$path" >"$tmp/blob" 2>/dev/null || {
        errors=$((errors + 1)); continue;
      }
      scan_blob_file_cached worktree "$items"
    elif [ -f "$path" ]; then
      items=$((items + 1))
      scan_name worktree "$path" "$items"
      cat "./$path" >"$tmp/blob" 2>/dev/null || {
        errors=$((errors + 1)); continue;
      }
      scan_blob_file_cached worktree "$items"
    fi
  done <"$tmp/wt_paths"
}

scan_staged() {
  # Include a staged version hidden by a subsequent clean worktree edit.
  local compare_tip=${1:-$base_tip}
  git diff --cached --name-only --no-renames --diff-filter=d -z "$compare_tip" -- >"$tmp/index_paths" || {
    errors=$((errors + 1)); return;
  }
  while IFS= read -r -d '' path; do
    items=$((items + 1))
    scan_name staged "$path" "$items"
    if git show ":$path" >"$tmp/blob" 2>/dev/null; then
      scan_blob_file_cached staged "$items"
    else
      errors=$((errors + 1))
    fi
  done <"$tmp/index_paths"
}

scan_history() {
  # The caller always excludes main; a valid cache can further reduce this set.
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
        "$tmp/batch_summary" "$tmp/batch_blob" "$tmp/decode_xz.py"; then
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

scan_commit_messages() {
  git log "$@" --format='%B' >"$tmp/blob" || { errors=$((errors + 1)); return; }
  [ -s "$tmp/blob" ] || return 0
  items=$((items + 1))
  scan_blob commits "$items" <"$tmp/blob"
}

scan_incremental() {
  scan_worktree "${head_snapshot_tip:-$base_tip}"
  scan_staged "${head_snapshot_tip:-$base_tip}"
  [ -n "$head_snapshot_tip" ] || return 0
  # A merge can add/rename a sensitive filename without adding any new blob.
  # Check names in the final main delta even when source content is cached.
  git diff --name-only --no-renames --diff-filter=d -z "$base_tip" "$head_snapshot_tip" -- >"$tmp/delta_names" || {
    errors=$((errors + 1)); return;
  }
  while IFS= read -r -d '' path; do
    items=$((items + 1))
    scan_name history "$path" "$items"
  done <"$tmp/delta_names"
  if read_frontier; then
    frontier_state=warm
    scan_history "$head_snapshot_tip" --not "$base_tip" "$old_tip"
    scan_commit_messages "$head_snapshot_tip" --not "$base_tip" "$old_tip"
  else
    scan_history "$head_snapshot_tip" --not "$base_tip"
    scan_commit_messages "$head_snapshot_tip" --not "$base_tip"
  fi
}

case "$mode" in
  worktree) scan_worktree ;;
  staged) scan_staged ;;
  file) shift; scan_file_paths "$@" ;;
  incremental) scan_incremental ;;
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
[ "$mode" = incremental ] && write_frontier
printf 'privacy_scan=PASS items=%d%s\n' "$items" "$suffix"
