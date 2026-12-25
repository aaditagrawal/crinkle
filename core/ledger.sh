#!/bin/bash
# What the caches cost and save, run by run: core/ledger.sh OUT LEDGER MOCK [errand...]
# LEDGER is a built core.ledger.main, MOCK a built mock.main. Every errand runs in the same folders after the ones before
# it, so an errand named twice shows what the second time costs. MOCK_FLAGS adds to the mock's, `PORT` is its port.
set -eu
out=$1 ledger=$2 mock=$3; shift 3
port=${PORT:-4680} url=http://127.0.0.1:${PORT:-4680}
mkdir -p "$out"
dir=$(mktemp -d "$out/ledger.XXXX")
"$mock" --port "$port" --logins 0 --latency 20 ${MOCK_FLAGS:-} 2>"$dir/mock.log" & m=$!
trap 'kill $m 2>/dev/null || true; wait $m 2>/dev/null || true; rm -rf "$dir"' EXIT
for _ in $(seq 200); do curl -sf "$url/_mock/info" >/dev/null && break; sleep 0.1; done
[ $# -gt 0 ] || set -- start start scroll scroll album album
for errand in "$@"; do
  curl -sf "$url/_mock/log?clear=1" >/dev/null
  before=$(curl -sf "$url/_mock/stats")
  said=$(LEDGER_URL=$url LEDGER_DIR=$dir/home LEDGER_DO=$errand "$ledger" 2>&1)
  after=$(curl -sf "$url/_mock/stats")
  n() { echo "$1" | sed "s/.*\"$2\":\([0-9]*\).*/\1/"; }
  echo "$errand: $(($(n "$after" requests) - $(n "$before" requests))) requests, $((($(n "$after" bytes) - $(n "$before" bytes)) / 1024)) KB"
  echo "$said" | sed 's/^/    /'
  [ -z "${LEDGER_LOG:-}" ] || curl -sf "$url/_mock/log" | tr '{' '\n' | sed -n 's/.*"target":"\([^"?]*\)[?]\{0,1\}\([^"]*\)".*"code":\([0-9]*\),"bytes":\([0-9]*\).*/      \3 \4 \1 \2/p' | cut -c1-150 | sort | uniq -c | sort -rn | head -${LEDGER_LOG}
done
