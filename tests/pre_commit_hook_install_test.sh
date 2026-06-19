#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
INIT_HARNESS="${ROOT_DIR}/harness-engineering/scripts/init_harness.py"

# AI-Generated-Start: Codex 1781508657 install-local-git-hooks
fail() {
  printf 'not ok - %s\n' "$*" >&2
  exit 1
}

setup_repo() {
  local repo="$1"

  git -C "$repo" init -q
  git -C "$repo" config user.name "Hook Test"
  git -C "$repo" config user.email "hook-test@example.com"
}

run_init_harness() {
  local repo="$1"

  python3 "$INIT_HARNESS" --target "$repo" >/dev/null
}

commit_file() {
  local repo="$1"
  local subject="$2"
  local file_name="$3"

  printf '%s\n' "$subject" > "${repo}/${file_name}"
  git -C "$repo" add "$file_name"
  git -C "$repo" commit -q -m "$subject"
}

test_init_harness_installs_executable_pre_commit_hook() {
  local tmp hook
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' RETURN

  setup_repo "$tmp"
  run_init_harness "$tmp"
  hook="${tmp}/.git/hooks/pre-commit"

  [[ -f "$hook" ]] || fail "init_harness should create .git/hooks/pre-commit"
  [[ -x "$hook" ]] || fail ".git/hooks/pre-commit should be executable"
  grep -q "<type>: \\[<ID>\\] <描述>" "$hook" || fail "pre-commit hook should explain the commit message format"
  [[ -f "${tmp}/.git/hooks/commit-msg" ]] || fail "init_harness should create .git/hooks/commit-msg for commit message validation"
  [[ -x "${tmp}/.git/hooks/commit-msg" ]] || fail ".git/hooks/commit-msg should be executable"
}

test_pre_commit_blocks_invalid_commit_message_before_commit_is_created() {
  local tmp output status
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' RETURN

  setup_repo "$tmp"
  run_init_harness "$tmp"

  set +e
  output="$(commit_file "$tmp" "bad commit message" "bad.txt" 2>&1)"
  status=$?
  set -e

  [[ "$status" -ne 0 ]] || fail "invalid commit message should be blocked by pre-commit"
  [[ "$output" == *"提交信息格式不正确"* ]] || fail "expected Chinese commit message error, got: ${output}"
  [[ "$output" == *"<type>: [<ID>] <描述>"* ]] || fail "expected commit message format hint, got: ${output}"
  [[ -z "$(git -C "$tmp" rev-list --all)" ]] || fail "blocked commit should not create a commit"
}

test_pre_commit_accepts_valid_commit_message() {
  local tmp output status
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' RETURN

  setup_repo "$tmp"
  run_init_harness "$tmp"

  set +e
  output="$(commit_file "$tmp" "feat: [7000816258] 新增统计功能 AI:yes" "good.txt" 2>&1)"
  status=$?
  set -e

  [[ "$status" -eq 0 ]] || fail "valid commit message should pass, got status ${status}: ${output}"
}

test_pre_commit_accepts_valid_commit_message_without_ai_marker() {
  local tmp output status
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' RETURN

  setup_repo "$tmp"
  run_init_harness "$tmp"

  set +e
  output="$(commit_file "$tmp" "feat: [7000816258] 新增统计功能" "good-without-ai.txt" 2>&1)"
  status=$?
  set -e

  [[ "$status" -eq 0 ]] || fail "valid commit message without AI marker should pass, got status ${status}: ${output}"
}

test_pre_commit_requires_id_for_feat_and_fix() {
  local tmp output status
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' RETURN

  setup_repo "$tmp"
  run_init_harness "$tmp"

  set +e
  output="$(commit_file "$tmp" "fix: 修复统计错误 AI:no" "fix.txt" 2>&1)"
  status=$?
  set -e

  [[ "$status" -ne 0 ]] || fail "fix commit without id should fail"
  [[ "$output" == *"feat/fix 提交必须包含 ID"* ]] || fail "expected missing ID error, got: ${output}"
}

test_pre_commit_accepts_optional_id_for_non_feat_fix_types() {
  local tmp output status
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' RETURN

  setup_repo "$tmp"
  run_init_harness "$tmp"

  set +e
  output="$(commit_file "$tmp" "docs: 补充安装说明 AI:no" "docs.txt" 2>&1)"
  status=$?
  set -e

  [[ "$status" -eq 0 ]] || fail "docs commit without id should pass, got status ${status}: ${output}"
}

test_pre_commit_accepts_optional_id_for_non_feat_fix_types_without_ai_marker() {
  local tmp output status
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' RETURN

  setup_repo "$tmp"
  run_init_harness "$tmp"

  set +e
  output="$(commit_file "$tmp" "docs: 补充安装说明" "docs-without-ai.txt" 2>&1)"
  status=$?
  set -e

  [[ "$status" -eq 0 ]] || fail "docs commit without id and without AI marker should pass, got status ${status}: ${output}"
}

test_init_harness_chains_existing_pre_commit_hook() {
  local tmp hook local_hook output status
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' RETURN

  setup_repo "$tmp"
  hook="${tmp}/.git/hooks/pre-commit"
  local_hook="${tmp}/.git/hooks/pre-commit.local"
  printf '#!/usr/bin/env bash\nprintf old-pre-commit > old-pre-commit-ran\n' > "$hook"
  chmod +x "$hook"

  output="$(python3 "$INIT_HARNESS" --target "$tmp")"

  [[ -f "$local_hook" ]] || fail "existing pre-commit should be moved to pre-commit.local"
  grep -q "old-pre-commit-ran" "$local_hook" || fail "pre-commit.local should contain the previous hook"
  grep -q "pre-commit.local" "$hook" || fail "new pre-commit should call pre-commit.local"
  [[ "$output" == *"已串联已有 hook"*".git/hooks/pre-commit"* ]] || fail "expected chained hook message, got: ${output}"

  set +e
  output="$(commit_file "$tmp" "docs: 补充安装说明 AI:no" "docs.txt" 2>&1)"
  status=$?
  set -e

  [[ "$status" -eq 0 ]] || fail "valid commit should still pass with existing pre-commit, got status ${status}: ${output}"
  [[ "$(cat "${tmp}/old-pre-commit-ran")" == "old-pre-commit" ]] || fail "existing pre-commit hook should run through dispatcher"
}

test_init_harness_chains_existing_commit_msg_hook() {
  local tmp hook local_hook output status
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' RETURN

  setup_repo "$tmp"
  hook="${tmp}/.git/hooks/commit-msg"
  local_hook="${tmp}/.git/hooks/commit-msg.local"
  printf '#!/usr/bin/env bash\nprintf "old-commit-msg:$1" > old-commit-msg-ran\n' > "$hook"
  chmod +x "$hook"

  output="$(python3 "$INIT_HARNESS" --target "$tmp")"

  [[ -f "$local_hook" ]] || fail "existing commit-msg should be moved to commit-msg.local"
  grep -q "old-commit-msg-ran" "$local_hook" || fail "commit-msg.local should contain the previous hook"
  grep -q "commit-msg.local" "$hook" || fail "new commit-msg should call commit-msg.local"
  [[ "$output" == *"已串联已有 hook"*".git/hooks/commit-msg"* ]] || fail "expected chained hook message, got: ${output}"

  set +e
  output="$(commit_file "$tmp" "bad commit message" "bad.txt" 2>&1)"
  status=$?
  set -e

  [[ "$status" -ne 0 ]] || fail "new commit message validation should still block invalid commit"
  [[ "$output" == *"提交信息格式不正确"* ]] || fail "expected new commit message validation error, got: ${output}"
  [[ "$(cat "${tmp}/old-commit-msg-ran")" == old-commit-msg:* ]] || fail "existing commit-msg hook should run before validation"
}

test_init_harness_installs_executable_pre_commit_hook
test_pre_commit_blocks_invalid_commit_message_before_commit_is_created
test_pre_commit_accepts_valid_commit_message
test_pre_commit_accepts_valid_commit_message_without_ai_marker
test_pre_commit_requires_id_for_feat_and_fix
test_pre_commit_accepts_optional_id_for_non_feat_fix_types
test_pre_commit_accepts_optional_id_for_non_feat_fix_types_without_ai_marker
test_init_harness_chains_existing_pre_commit_hook
test_init_harness_chains_existing_commit_msg_hook
printf 'ok - pre-commit hook installation and commit message validation\n'
# AI-Generated-End
