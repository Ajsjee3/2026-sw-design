#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/backend"
bash ./gradlew --no-daemon bootJar
JAR="$(find build/libs -maxdepth 1 -name '*.jar' ! -name '*plain.jar' -print -quit)"
test -n "$JAR"
cd "$ROOT"
mkdir -p qa/results
PORT="${QA_PORT:-8081}"
SPRING_PROFILES_ACTIVE=qa QA_PORT="$PORT" java -jar "$ROOT/backend/$JAR" > qa/results/backend.log 2>&1 &
PID=$!
trap 'kill "$PID" 2>/dev/null || true; wait "$PID" 2>/dev/null || true' EXIT
ready=0
for _ in {1..90}; do
  if ! kill -0 "$PID" 2>/dev/null; then tail -60 qa/results/backend.log >&2; exit 1; fi
  if grep -q 'Started EasyTradeApplication' qa/results/backend.log &&
    [[ "$(curl --noproxy '*' --silent --max-time 1 -o /dev/null -w '%{http_code}' "http://127.0.0.1:$PORT/api/auth/me" || true)" == "401" ]]; then
    ready=1
    break
  fi
  sleep 1
done
if [[ "$ready" != 1 ]]; then tail -60 qa/results/backend.log >&2; exit 1; fi
python3 qa/api_qa.py --base-url "http://127.0.0.1:$PORT"
