#!/usr/bin/env bash
# Optional local daily scheduler starter for hitfyp (zero external dependencies).
# Usage:
#   NICHE="ai-agents" LANG_MODE="zh" ./examples/daily_radar.sh
#   QUERY="mcp-server" LANG_MODE="en" ./examples/daily_radar.sh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
HITFYP="${SCRIPT_DIR}/scripts/hitfyp.py"

NICHE="${NICHE:-ai-agents}"
QUERY="${QUERY:-}"
LANG_MODE="${LANG_MODE:-en}"
MULTIPLIER="${MULTIPLIER:-5}"
MAX_FOLLOWERS="${MAX_FOLLOWERS:-50000}"

STATE_DIR="${STATE_DIR:-${HOME}/.hitfyp}"
OUT_DIR="${OUT_DIR:-${HOME}/hitfyp-reports}"
TODAY="$(date +%Y-%m-%d)"

mkdir -p "${STATE_DIR}" "${OUT_DIR}"

STATE_FILE="${STATE_DIR}/state-${QUERY:-${NICHE}}.json"
HTML_OUT="${OUT_DIR}/latest.html"
BRIEF_OUT="${OUT_DIR}/${TODAY}-brief.md"

if [[ -n "${QUERY}" ]]; then
  CMD=(python3 "${HITFYP}" discover "${QUERY}" --multiplier "${MULTIPLIER}" --max-followers "${MAX_FOLLOWERS}")
else
  CMD=(python3 "${HITFYP}" niche "${NICHE}" --multiplier "${MULTIPLIER}" --max-followers "${MAX_FOLLOWERS}")
fi

CMD+=(--state "${STATE_FILE}" --only-new --brief --lang "${LANG_MODE}" --html "${HTML_OUT}")

BRIEF="$("${CMD[@]}")"
printf '%s\n' "${BRIEF}" > "${BRIEF_OUT}"
printf '%s\n' "${BRIEF}"

# Skip downstream notification when nothing new broke out today
if printf '%s' "${BRIEF}" | grep -q "NO_NEW_OUTLIERS"; then
  exit 0
fi

# --- Optional local delivery hooks (uncomment the one matching your workflow) ---
# 1) macOS native notification banner:
# osascript -e "display notification \"New viral outliers saved to ${HTML_OUT}\" with title \"hitfyp Daily Radar\""

# 2) Pass brief to your own agent CLI or custom webhook script:
# /path/to/your-notify-script.sh "${BRIEF_OUT}" "${HTML_OUT}"
