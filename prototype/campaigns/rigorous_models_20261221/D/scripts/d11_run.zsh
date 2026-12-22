#!/bin/zsh
# Run from D. Darwin time can fail at kern.clockrate *after* the job returns.
set -eu
. ../theory.env
for entry in "$@"; do
  prefix="results/r11/${entry}"
  /usr/bin/time -l /bin/zsh -fc '"$AUTOTQFT_PYTHON" -B "$1" && print "PASS $1"' d11 "scripts/${entry}.py" > "$prefix.log" 2> "$prefix.time" || {
    grep -q 'sysctl kern.clockrate' "$prefix.time" || { cat "$prefix.time"; exit 1; }
  }
  grep -q '"max_rss":' "$prefix.time" && grep -Fxq "PASS scripts/${entry}.py" "$prefix.log" || {
    cat "$prefix.time"; exit 1
  }
  cat "$prefix.log"
  head -2 "$prefix.time"
done
