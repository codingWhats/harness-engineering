#!/usr/bin/env python3
"""Codex hook：显示当前 Context 使用率，并在超过阈值时警告。"""

from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any


WARNING_THRESHOLD = 80.0
MAX_SESSION_SCAN = 80


@dataclass(frozen=True)
class ContextStats:
    used_tokens: int
    context_window: int
    source: str

    @property
    def used_percent(self) -> float:
        return (self.used_tokens / self.context_window) * 100

    @property
    def remaining_percent(self) -> float:
        return max(0.0, 100.0 - self.used_percent)


def as_number(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            return None
    return None


def nested_get(data: dict[str, Any], path: tuple[str, ...]) -> Any:
    current: Any = data
    for key in path:
        if not isinstance(current, dict) or key not in current:
            return None
        current = current[key]
    return current


def first_number(data: dict[str, Any], paths: list[tuple[str, ...]]) -> float | None:
    for path in paths:
        value = as_number(nested_get(data, path))
        if value is not None:
            return value
    return None


def stats_from_token_info(info: dict[str, Any], source: str) -> ContextStats | None:
    context_window = first_number(
        info,
        [
            ("model_context_window",),
            ("context_window",),
            ("model", "context_window"),
        ],
    )
    used_tokens = first_number(
        info,
        [
            ("last_token_usage", "input_tokens"),
            ("last_token_usage", "total_tokens"),
            ("usage", "input_tokens"),
            ("usage", "total_tokens"),
            ("total_token_usage", "input_tokens"),
        ],
    )
    if context_window is None or used_tokens is None or context_window <= 0:
        return None
    return ContextStats(int(used_tokens), int(context_window), source)


def stats_from_hook_input(data: dict[str, Any]) -> ContextStats | None:
    info = data.get("info")
    if isinstance(info, dict):
        stats = stats_from_token_info(info, "hook input")
        if stats is not None:
            return stats

    payload = data.get("payload")
    if isinstance(payload, dict) and isinstance(payload.get("info"), dict):
        stats = stats_from_token_info(payload["info"], "hook input")
        if stats is not None:
            return stats

    context_window = first_number(
        data,
        [
            ("model_context_window",),
            ("context_window",),
            ("context", "window_tokens"),
            ("context_usage", "window_tokens"),
            ("context_usage", "context_window"),
        ],
    )
    used_tokens = first_number(
        data,
        [
            ("context_usage", "used_tokens"),
            ("context_usage", "used"),
            ("context", "used_tokens"),
            ("usage", "input_tokens"),
            ("usage", "total_tokens"),
            ("last_token_usage", "input_tokens"),
            ("token_usage", "input_tokens"),
        ],
    )
    if context_window is None or used_tokens is None or context_window <= 0:
        return None
    return ContextStats(int(used_tokens), int(context_window), "hook input")


def stats_from_jsonl(path: Path) -> ContextStats | None:
    if not path.is_file():
        return None

    latest: ContextStats | None = None
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return None

    for line in lines:
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        payload = event.get("payload")
        if not isinstance(payload, dict) or payload.get("type") != "token_count":
            continue
        info = payload.get("info")
        if isinstance(info, dict):
            latest = stats_from_token_info(info, str(path))
    return latest


def path_from_hook_input(data: dict[str, Any]) -> Path | None:
    for key in ("transcript_path", "transcriptPath", "session_path", "sessionPath"):
        value = data.get(key)
        if isinstance(value, str) and value:
            return Path(value)
    return None


def session_matches_cwd(path: Path, cwd: str | None) -> bool:
    if not cwd:
        return True
    try:
        for line in path.read_text(encoding="utf-8").splitlines()[:8]:
            if not line.strip():
                continue
            event = json.loads(line)
            if event.get("type") != "session_meta":
                continue
            payload = event.get("payload")
            if isinstance(payload, dict) and payload.get("cwd") == cwd:
                return True
    except (OSError, json.JSONDecodeError):
        return False
    return False


def find_latest_codex_session(data: dict[str, Any]) -> Path | None:
    codex_home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    sessions = codex_home / "sessions"
    if not sessions.is_dir():
        return None

    session_id = data.get("session_id") or data.get("sessionId")
    cwd = data.get("cwd") if isinstance(data.get("cwd"), str) else None
    def session_mtime(path: Path) -> float:
        try:
            return path.stat().st_mtime
        except OSError:
            return 0.0

    candidates = sorted(
        sessions.glob("**/*.jsonl"),
        key=session_mtime,
        reverse=True,
    )[:MAX_SESSION_SCAN]

    if isinstance(session_id, str) and session_id:
        for candidate in candidates:
            if session_id in candidate.name:
                return candidate

    for candidate in candidates:
        if session_matches_cwd(candidate, cwd):
            return candidate
    return candidates[0] if candidates else None


def resolve_stats(data: dict[str, Any]) -> ContextStats | None:
    stats = stats_from_hook_input(data)
    if stats is not None:
        return stats

    explicit_path = path_from_hook_input(data)
    if explicit_path is not None:
        stats = stats_from_jsonl(explicit_path)
        if stats is not None:
            return stats

    latest_path = find_latest_codex_session(data)
    if latest_path is None:
        return None
    return stats_from_jsonl(latest_path)


def format_percent(value: float) -> str:
    return f"{value:.1f}%"


def build_context(stats: ContextStats | None) -> str:
    if stats is None:
        return (
            "<context-usage>\n"
            "Context 使用：暂无可用 token_count 数据。\n"
            "提示：Codex 需要产生至少一次 token_count 事件后才能计算百分比。\n"
            "</context-usage>"
        )

    lines = [
        "<context-usage>",
        f"Context 使用：{format_percent(stats.used_percent)}",
        f"Context 剩余：{format_percent(stats.remaining_percent)}",
        f"Token：{stats.used_tokens}/{stats.context_window}",
    ]
    if stats.used_percent > WARNING_THRESHOLD:
        lines.extend(
            [
                "",
                "!!! 明显警告：当前 AI 请求 Context 使用已超过 80%。",
                "请优先总结状态、减少继续读取大文件，并考虑 Context Reset 或 handoff。",
            ]
        )
    lines.append("</context-usage>")
    return "\n".join(lines)


def build_system_message(stats: ContextStats | None) -> str:
    if stats is None:
        return "Context 使用：暂无 token_count 数据"
    prefix = "明显警告：" if stats.used_percent > WARNING_THRESHOLD else ""
    return (
        f"{prefix}Context 使用 {format_percent(stats.used_percent)}，"
        f"剩余 {format_percent(stats.remaining_percent)}"
    )


def main() -> int:
    try:
        data = json.loads(sys.stdin.read() or "{}")
        if not isinstance(data, dict):
            data = {}
    except json.JSONDecodeError:
        data = {}

    stats = resolve_stats(data)
    output = {
        "systemMessage": build_system_message(stats),
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": build_context(stats),
        },
    }
    print(json.dumps(output, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
