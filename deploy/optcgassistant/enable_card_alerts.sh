#!/usr/bin/env bash
# Turns on card email alerts once. deploy.yml runs it on every deploy, before opcg-api restarts.
# An existing CARD_ALERTS_ENABLED line in .env (also CARD_ALERTS_ENABLED=0) is left alone,
# so turning alerts off by hand survives later deploys.
set -euo pipefail

ENV_FILE="${OPCG_ENV_FILE:-/opt/opcg/app/.env}"
JOB="10 12 * * * bash /opt/opcg/app/deploy/optcgassistant/run_daily_card_alerts.sh >> /opt/opcg/logs/daily_card_alerts_cron.log 2>&1"

if [ ! -f "$ENV_FILE" ]; then
  echo "card alerts: no $ENV_FILE, nothing changed"
  exit 0
fi
if ! grep -q '^CARD_ALERTS_ENABLED=' "$ENV_FILE"; then
  printf '\nCARD_ALERTS_ENABLED=1\n' >> "$ENV_FILE"
  echo "card alerts: turned on in .env"
fi

# The other daily jobs are in the same crontab. If it cannot be read, or comes back empty,
# do not write it: that would delete them.
if ! current="$(crontab -l 2>/dev/null)" || [ -z "$current" ]; then
  echo "::warning title=card alerts cron::could not read the crontab; add this line by hand: $JOB"
  exit 0
fi
if printf '%s\n' "$current" | grep -v '^[[:space:]]*#' | grep -q 'run_daily_card_alerts\.sh'; then
  echo "card alerts: cron line already there"
elif printf '%s\n%s\n' "$current" "$JOB" | crontab -; then
  echo "card alerts: cron line added (12:10 UTC daily)"
else
  echo "::warning title=card alerts cron::could not write the crontab; add this line by hand: $JOB"
fi
