#!/usr/bin/env bash
# AI-Generated-Start: Codex 1781771343 codex-stop-ai-audit-hook
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
INIT_HARNESS="${ROOT_DIR}/harness-engineering/scripts/init_harness.py"

fail() {
  printf 'not ok - %s\n' "$*" >&2
  exit 1
}

setup_repo() {
  local repo="$1"

  git -C "$repo" init -q
  git -C "$repo" config user.name "Codex Hook Test"
  git -C "$repo" config user.email "codex-hook-test@example.com"
  printf 'base\n' > "${repo}/README.md"
  git -C "$repo" add README.md
  git -C "$repo" commit -q -m "docs: initial AI:no"
}

run_stop_hook() {
  local repo="$1"

  printf '{"hookEventName":"Stop","cwd":"%s"}\n' "$repo" \
    | (cd "$repo" && python3 .codex/hooks/ai_generated_audit.py)
}

test_init_harness_installs_stop_ai_audit_hook() {
  local tmp
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' RETURN

  setup_repo "$tmp"
  python3 "$INIT_HARNESS" --target "$tmp" >/dev/null

  [[ -f "${tmp}/.codex/hooks.json" ]] || fail "init_harness should create .codex/hooks.json"
  [[ -f "${tmp}/.codex/hooks/ai_generated_audit.py" ]] || fail "init_harness should install Stop hook wrapper"
  [[ -f "${tmp}/.codex/hooks/audit_ai_generated.py" ]] || fail "init_harness should install local audit script"
  grep -q '"Stop"' "${tmp}/.codex/hooks.json" || fail "hooks.json should include Stop event"
  grep -q 'python3 .codex/hooks/ai_generated_audit.py' "${tmp}/.codex/hooks.json" || fail "Stop event should run AI audit hook"
}

test_stop_hook_blocks_missing_ai_generated_tags() {
  local tmp output status
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' RETURN

  setup_repo "$tmp"
  python3 "$INIT_HARNESS" --target "$tmp" >/dev/null

  cat > "${tmp}/feature.ts" <<'TS'
export function feature() {
  return true;
}
TS

  set +e
  output="$(run_stop_hook "$tmp" 2>&1)"
  status=$?
  set -e

  [[ "$status" -ne 0 ]] || fail "Stop hook should block missing AI-Generated tags"
  [[ "$output" == *'"decision": "block"'* ]] || fail "Stop hook should return block decision, got: ${output}"
  [[ "$output" == *"AI-Generated 标签审计失败"* ]] || fail "expected AI tag audit failure, got: ${output}"
}

test_stop_hook_allows_tagged_ai_generated_code() {
  local tmp output status
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' RETURN

  setup_repo "$tmp"
  python3 "$INIT_HARNESS" --target "$tmp" >/dev/null

  cat > "${tmp}/feature.ts" <<'TS'
// AI-Generated-Start: Codex 1781771343 tagged-feature
export function feature() {
  return true;
}
// AI-Generated-End
TS

  set +e
  output="$(run_stop_hook "$tmp" 2>&1)"
  status=$?
  set -e

  [[ "$status" -eq 0 ]] || fail "Stop hook should allow tagged code, got status ${status}: ${output}"
}

test_init_harness_preserves_context_hook_when_requested() {
  local tmp
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' RETURN

  setup_repo "$tmp"
  python3 "$INIT_HARNESS" --target "$tmp" --codex-context-hook >/dev/null

  grep -q '"UserPromptSubmit"' "${tmp}/.codex/hooks.json" || fail "context hook option should keep UserPromptSubmit event"
  grep -q 'python3 .codex/hooks/context_usage.py' "${tmp}/.codex/hooks.json" || fail "context hook command should be installed"
  grep -q '"Stop"' "${tmp}/.codex/hooks.json" || fail "Stop event should still be installed with context hook"
}

test_init_harness_installs_stop_ai_audit_hook
test_stop_hook_blocks_missing_ai_generated_tags
test_stop_hook_allows_tagged_ai_generated_code
test_init_harness_preserves_context_hook_when_requested
printf 'ok - Codex Stop AI-Generated audit hook\n'
# AI-Generated-End
