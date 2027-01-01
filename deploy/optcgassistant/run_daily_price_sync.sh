#!/usr/bin/env bash
# VPS job. cron fires every 2 hours, but the script itself does at most one pass
# a day: about 72 set pages from yuyu-tei, 5 s apart (sync_yuyutei_catalog.py).
# Official cardlist + images are a separate cron (run_daily_official_sync.sh).
#
# The old per-card sweep sent thousands of searches a day and yuyu-tei answered
# this server with 403 from 2026-12-24. On 403/429 the pass stops at the first
# refusal, keeps every stored price, and waits 20 hours before asking again.
set -uo pipefail

APP_ROOT=/opt/opcg/app
LOG_DIR=/opt/opcg/logs
LOCK=/opt/opcg/logs/daily_price_sync.lock
PY="$APP_ROOT/.venv/bin/python"
TS=$(date -u +%Y%m%dT%H%M%SZ)
LOG="$LOG_DIR/daily_price_${TS}.log"

mkdir -p "$LOG_DIR"
ln -sfn "$LOG" "$LOG_DIR/daily_price_latest.log"

exec 9>"$LOCK"
if ! flock -n 9; then
  echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] skip: another daily price sync is running" | tee -a "$LOG_DIR/daily_price_skip.log"
  exit 0
fi

cd "$APP_ROOT"
export PYTHONUNBUFFERED=1

{
  echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] ======== DAILY PRICE SYNC START ========"
  timeout --kill-after=60 30m "$PY" -u sync_yuyutei_catalog.py --request-sleep 5
  rc=$?
  echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] STEP1 rc=$rc"

  "$PY" - <<'PY'
import json
from pathlib import Path
from collections import Counter
obj = json.loads(Path("meta/market_prices.json").read_text(encoding="utf-8"))
cards = obj.get("cards") or {}
priced = sum(1 for v in cards.values() if isinstance(v, dict) and int(v.get("current_price") or 0) > 0)
st = Counter(str((v or {}).get("status") or "none") for v in cards.values() if isinstance(v, dict))
print(f"price_updated_at={obj.get('updated_at')}")
print(f"price_entries={len(cards)} priced={priced}")
print("status=" + json.dumps(dict(st.most_common()), ensure_ascii=False))
PY

  echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] ======== DAILY PRICE SYNC END rc=$rc ========"
  exit $rc
} >>"$LOG" 2>&1
