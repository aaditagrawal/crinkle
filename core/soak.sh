#!/bin/bash
# Runs core/soak.blood against mock, many side by side, each with a mock, folders and a seed of its own.
#   core/soak.sh OUT NAME:FAULTS:SEED...      one run each; FAULTS as SOAK_FAULTS, `+` between kinds, or @TRIAL
# Settings: SOAK_SECONDS (45), SOAK_LIVES (0: how often a run is killed with -9 and started again first), SOAK_HANDS,
# SOAK (the built core.soak.main), MOCK (the built mock.main), MOCK_FLAGS, SOAK_USER, SOAK_PASSWORD, SOAK_TYPED (`PORT` in it
# is the mock's). Exit code 1 when anything was wrong.
set -u
out=$1; shift
soak=${SOAK:-/tmp/soak} mock=${MOCK:-/tmp/mock} port=${PORT:-4700}
mkdir -p "$out"
one() {
  local name=$1 faults=${2//+/,} seed=$3 port=$4 dir last= rc life
  dir=$(mktemp -d "$out/$name.XXXX")
  local begun; begun=$(date +%s%3N)
  serve() { exec $mock --port "$port" --logins 0 ${MOCK_LIBRARY:---short --songs 800} --now "$begun" --user "${SOAK_USER:-demo}" --password "${SOAK_PASSWORD:-demo}" ${MOCK_FLAGS:-} 2>>"$dir/mock.log"; }
  serve & local m=$!
  for _ in $(seq 100); do curl -s "127.0.0.1:$port/_mock/info" >/dev/null && break; sleep 0.05; done
  export SOAK_URL="http://127.0.0.1:$port" SOAK_DIR="$dir/home" SOAK_FAULTS="$faults"
  [ -n "${SOAK_TYPED:-}" ] && export SOAK_TYPED=${SOAK_TYPED/PORT/$port}
  : >"$dir/all"
  [ "${faults:0:1}" = @ ] && export SOAK_TRIAL=${faults:1}
  for life in $(seq "${SOAK_LIVES:-0}"); do
    SOAK_SEED=$((seed * 100 + life)) SOAK_SECONDS=600 SOAK_LAST=$last timeout --foreground -s KILL "$((2 + (seed * 31 + life * 7) % 9)).$((seed * 7 % 10))" "$soak" >"$dir/life$life" 2>&1
    cat "$dir/life$life" >>"$dir/all"
    # What was heard in any life counts, so the next one looks at all of them.
    last=$dir/all
  done
  # This one trial needs a server whose process ends, not one that answers badly.
  if [ "$faults" = @down ]; then
    kill $m; wait $m 2>/dev/null
    ( trap 'kill $n 2>/dev/null; exit' TERM; while :; do serve & n=$!; sleep 9 & wait $!; kill $n; wait $n 2>/dev/null; sleep 3 & wait $!; done ) & m=$!
    sleep 1
  fi
  SOAK_SEED=$seed SOAK_SECONDS=${SOAK_SECONDS:-45} SOAK_LAST=$last timeout -s ABRT "$((${SOAK_SECONDS:-45} + 300))" "$soak" >"$dir/last" 2>&1
  rc=$?
  cat "$dir/last" >>"$dir/all"
  kill $m 2>/dev/null; wait $m 2>/dev/null
  echo "$name $faults seed $seed exit $rc $(grep -a RESULT "$dir/last") $(grep -a LOAD "$dir/last")"
  grep -a "WRONG\|trap\|panic\|failure" "$dir/all" | head -8 | sed "s/^/    $name /"
  [ $rc = 0 ] && ! grep -qa WRONG "$dir/all"
}
bad=0 pids=()
for spec in "$@"; do
  IFS=: read -r name faults seed <<<"$spec"
  one "$name" "$faults" "$seed" "$port" & pids+=($!)
  port=$((port + 1))
done
for p in "${pids[@]}"; do wait "$p" || bad=1; done
exit $bad
