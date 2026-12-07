#!/usr/bin/env bash
# Emergency switch for the practice board (/play and every /battle/* route).
#
#   sudo bash /opt/opcg/app/deploy/optcgassistant/battle_switch.sh off     # close battle
#   sudo bash /opt/opcg/app/deploy/optcgassistant/battle_switch.sh on      # reopen battle
#   sudo bash /opt/opcg/app/deploy/optcgassistant/battle_switch.sh status  # show current value
#
# It sets BATTLE_ENABLED in the API .env and restarts opcg-api. With it off,
# battle/routes.py mounts the paused routes: /battle/* answers 404, the socket
# is refused, and /play shows the "unavailable" notice. Search, deck builder,
# prices and the forum keep working. Nothing else in .env is changed.
set -euo pipefail

ENV_FILE="${OPCG_ENV_FILE:-/opt/opcg/app/.env}"
RESTART_CMD="${OPCG_RESTART_CMD:-systemctl restart opcg-api}"
ACTION="${1:-status}"

current() {
  if [[ -f "$ENV_FILE" ]]; then
    grep -E '^BATTLE_ENABLED=' "$ENV_FILE" | tail -n 1 | cut -d= -f2- | tr -d '"'"'" || true
  fi
}

set_value() {
  local value="$1"
  touch "$ENV_FILE"
  local tmp
  tmp="$(mktemp "${ENV_FILE}.XXXXXX")"
  grep -vE '^BATTLE_ENABLED=' "$ENV_FILE" > "$tmp" || true
  printf 'BATTLE_ENABLED=%s\n' "$value" >> "$tmp"
  chmod --reference="$ENV_FILE" "$tmp" 2>/dev/null || true
  mv "$tmp" "$ENV_FILE"
}

case "$ACTION" in
  off)
    set_value 0
    $RESTART_CMD
    echo "Battle is OFF (BATTLE_ENABLED=0). The API was restarted."
    ;;
  on)
    set_value 1
    $RESTART_CMD
    echo "Battle is ON (BATTLE_ENABLED=1). The API was restarted."
    ;;
  status)
    value="$(current)"
    case "$(printf '%s' "$value" | tr '[:upper:]' '[:lower:]')" in
      1|true|yes|on) echo "Battle is ON (BATTLE_ENABLED=${value})." ;;
      *) echo "Battle is OFF (BATTLE_ENABLED=${value:-unset})." ;;
    esac
    ;;
  *)
    echo "Usage: $0 off|on|status" >&2
    exit 2
    ;;
esac
