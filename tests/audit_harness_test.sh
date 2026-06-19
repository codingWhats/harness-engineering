#!/usr/bin/env bash
# AI-Generated-Start: Codex 1781776120 audit-harness-codex-hook-health
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
INIT_HARNESS="${ROOT_DIR}/harness-engineering/scripts/init_harness.py"
AUDIT_HARNESS="${ROOT_DIR}/harness-engineering/scripts/audit_harness.py"

fail() {
  printf 'not ok - %s\n' "$*" >&2
  exit 1
}

test_audit_warns_when_codex_stop_ai_audit_hook_is_missing() {
  local tmp output
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' RETURN

  python3 "$INIT_HARNESS" --target "$tmp" >/dev/null
  rm -rf "${tmp}/.codex"

  output="$(python3 "$AUDIT_HARNESS" --target "$tmp")"

  [[ "$output" == *"缺少 Codex Stop AI 标签审计 hook"* ]] || fail "expected missing Codex Stop hook warning, got: ${output}"
  [[ "$output" == *"init_harness.py --target"* ]] || fail "expected init_harness recommendation, got: ${output}"
}

test_audit_accepts_installed_codex_stop_ai_audit_hook() {
  local tmp output
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' RETURN

  python3 "$INIT_HARNESS" --target "$tmp" >/dev/null

  output="$(python3 "$AUDIT_HARNESS" --target "$tmp")"

  [[ "$output" != *"缺少 Codex Stop AI 标签审计 hook"* ]] || fail "installed Codex Stop hook should not warn, got: ${output}"
}

test_audit_warns_when_codex_stop_command_is_missing() {
  local tmp output
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' RETURN

  python3 "$INIT_HARNESS" --target "$tmp" >/dev/null
  cat > "${tmp}/.codex/hooks.json" <<'JSON'
{
  "hooks": {}
}
JSON

  output="$(python3 "$AUDIT_HARNESS" --target "$tmp")"

  [[ "$output" == *"缺少 Codex Stop AI 标签审计 hook"* ]] || fail "expected missing Codex Stop hook command warning, got: ${output}"
}

test_audit_warns_when_codex_stop_ai_audit_hook_is_missing
test_audit_accepts_installed_codex_stop_ai_audit_hook
test_audit_warns_when_codex_stop_command_is_missing
printf 'ok - Harness audit Codex hook health\n'
# AI-Generated-End
