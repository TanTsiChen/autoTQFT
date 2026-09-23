#!/bin/zsh
# Active memory watchdog for the tqft-search campaign (2026-09-20, user request: "prevent the leakage").
# Rules, checked every 30 s:
#  1. A single codex process above CODEX_KILL_GB RSS is a leak: SIGTERM, then SIGKILL after 15 s. Logged.
#  2. Host free+inactive below PRESSURE_GB: stop the newest proposer (dsh) session, never the verifier. Logged.
#  3. A status line every 10 minutes; the verifier (julia) is only reported, never touched.
LOG=$HOME/autoTQFT-data/work/tqft-search/memwatch.log
CODEX_KILL_GB=8.0
PRESSURE_GB=1.5
n=0
while true; do
  avail=$(vm_stat | awk '/Pages free/{f=$3} /Pages inactive/{i=$3} END{printf "%.2f",(f+i)*16384/1e9}')
  line=$(ps -eo pid,rss,command | grep -i "[c]odex" | sort -k2 -rn | head -1)
  cpid=$(echo "$line" | awk '{print $1}'); crss=$(echo "$line" | awk '{printf "%.2f", $2/1048576}')
  jrss=$(ps -eo rss,comm | grep -i "[j]ulia" | awk '{s+=$1} END{printf "%.2f",s/1048576}')
  ts=$(date +%FT%T)
  if [ -n "$cpid" ] && [ "$(echo "$crss > $CODEX_KILL_GB" | bc)" = 1 ]; then
    echo "$ts KILL codex pid=$cpid rss=${crss}GB > ${CODEX_KILL_GB}GB: $(echo "$line" | cut -c1-120)" >> "$LOG"
    kill -TERM "$cpid" 2>/dev/null; sleep 15; kill -KILL "$cpid" 2>/dev/null
  fi
  if [ "$(echo "$avail < $PRESSURE_GB" | bc)" = 1 ]; then
    ypid=""
    for tag in "Session tqft-search-29" "Session tqft-search-28" "Session tqft-search-23" "Session tqft-search-2"; do
      ypid=$(pgrep -f "dsh --profile autotqft-run $tag" | sort -n | tail -1); [ -n "$ypid" ] && break
    done
    echo "$ts PRESSURE free+inactive=${avail}GB codex_max=${crss}GB julia=${jrss}GB; stopping newest proposer session pid=${ypid:-none}" >> "$LOG"
    [ -n "$ypid" ] && kill -TERM "$ypid" 2>/dev/null
    sleep 60
  fi
  if [ $((n % 20)) -eq 0 ]; then echo "$ts ok free+inactive=${avail}GB codex_max=${crss:-0}GB julia=${jrss}GB sessions=$(pgrep -f 'dsh --profile autotqft-run Session' | wc -l | tr -d ' ')" >> "$LOG"; fi
  n=$((n+1)); sleep 30
done
