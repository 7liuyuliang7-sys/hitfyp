#!/usr/bin/env python3
"""hitfyp zero-dependency stdio MCP server (JSON-RPC 2.0, Python stdlib only).

Exposes hitfyp's deterministic white-box outlier engine as MCP tools for
Claude Desktop, Claude Code, Cursor, Codex, Antigravity, and other MCP clients.

Run:
    python3 mcp/server.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
CLI = ROOT / "scripts" / "hitfyp.py"
VERSION = "1.1.0"
MAX_OUTPUT = 120_000
MAX_MESSAGE = 1_000_000


def _clamp_int(val: Any, lo: int, hi: int, default: int) -> int:
    try:
        return max(lo, min(hi, int(val)))
    except (TypeError, ValueError):
        return default


def _clamp_float(val: Any, lo: float, hi: float, default: float) -> float:
    try:
        return max(lo, min(hi, float(val)))
    except (TypeError, ValueError):
        return default


def _str(val: Any) -> str:
    return val.strip() if isinstance(val, str) else ""


def _common_args(a: dict[str, Any]) -> list[str]:
    argv = [
        "--multiplier", str(_clamp_float(a.get("multiplier"), 1.5, 100.0, 10.0)),
        "--min-samples", str(_clamp_int(a.get("min_samples"), 2, 100, 5)),
        "--max-followers", str(_clamp_float(a.get("max_followers"), 0.0, 100_000_000.0, 20000.0)),
    ]
    metric = _str(a.get("metric"))
    if metric in {"auto", "views", "likes", "engagement"}:
        argv += ["--metric", metric]
    recent = _clamp_int(a.get("recent_days"), 0, 3650, 0)
    if recent > 0:
        argv += ["--recent-days", str(recent)]
    sort_by = _str(a.get("sort"))
    if sort_by in {"score", "ratio", "velocity", "quality", "date"}:
        argv += ["--sort", sort_by]
    top_n = _clamp_int(a.get("top"), 0, 200, 0)
    if top_n > 0:
        argv += ["--top", str(top_n)]
    lang = _str(a.get("lang"))
    if lang in {"en", "zh"}:
        argv += ["--lang", lang]
    html_out = _str(a.get("html_path"))
    if html_out:
        argv += ["--html", html_out]
    if a.get("json") is True:
        argv.append("--json")
    return argv


TOOLS: dict[str, tuple[str, dict[str, Any], list[str], Any, int]] = {
    "hitfyp_discover": (
        "Auto-discover active niche X builders via public GitHub Builder Graph (no login, no anti-bot bypass), "
        "fetch public X timelines, and build a ranked Viral Outlier Leaderboard.",
        {
            "query": {"type": "string", "description": "Niche keyword, e.g. 'claude-code', 'mcp-server', 'design-system'"},
            "max_creators": {"type": "integer", "description": "Max discovered builders to scan (default 10)"},
            "count": {"type": "integer", "description": "Organic X posts per creator (default 15)"},
            "multiplier": {"type": "number", "description": "Outlier threshold multiple (default 5.0)"},
            "max_followers": {"type": "number", "description": "Follower cap (default 50000)"},
            "sort": {"type": "string", "enum": ["score", "ratio", "velocity", "quality", "date"]},
            "top": {"type": "integer", "description": "Limit leaderboard to top N hits"},
            "html_path": {"type": "string", "description": "Optional output path for standalone EN/ZH HTML war-room"},
            "lang": {"type": "string", "enum": ["en", "zh"]},
            "json": {"type": "boolean"},
        },
        ["query"],
        lambda a: (
            ["discover", _str(a.get("query")),
             "--max-creators", str(_clamp_int(a.get("max_creators"), 1, 25, 10)),
             "--count", str(_clamp_int(a.get("count"), 5, 40, 15))]
            + _common_args({**{"multiplier": 5.0, "max_followers": 50000.0}, **a})
        ),
        300,
    ),
    "hitfyp_niche": (
        "Run a built-in curated niche leaderboard (e.g. 'ai-agents', 'mcp-ecosystem', 'ui-design', 'indie-saas') "
        "or list presets when preset is omitted.",
        {
            "preset": {"type": "string", "description": "Preset niche ID; omit to list available niches"},
            "expand": {"type": "boolean", "description": "Expand preset seed handles via GitHub Builder Graph"},
            "max_creators": {"type": "integer", "description": "Max creators to scan (default 10)"},
            "count": {"type": "integer", "description": "Organic X posts per creator (default 15)"},
            "multiplier": {"type": "number", "description": "Outlier threshold multiple (default 5.0)"},
            "max_followers": {"type": "number", "description": "Follower cap (default 50000)"},
            "sort": {"type": "string", "enum": ["score", "ratio", "velocity", "quality", "date"]},
            "top": {"type": "integer"},
            "html_path": {"type": "string"},
            "lang": {"type": "string", "enum": ["en", "zh"]},
            "json": {"type": "boolean"},
        },
        [],
        lambda a: (
            (["niche", "--list"] + (["--json"] if a.get("json") else []))
            if not _str(a.get("preset"))
            else (
                ["niche", _str(a.get("preset")),
                 "--max-creators", str(_clamp_int(a.get("max_creators"), 1, 25, 10)),
                 "--count", str(_clamp_int(a.get("count"), 5, 40, 15))]
                + (["--expand"] if a.get("expand") else [])
                + _common_args({**{"multiplier": 5.0, "max_followers": 50000.0}, **a})
            )
        ),
        300,
    ),
    "hitfyp_analyze_x": (
        "Fetch public X account timelines (no login) and compute white-box small-account outliers, "
        "MAD Modified Z-scores, velocity ratios, quality tags, and Winner vs. Flop control pairs.",
        {
            "handles": {"type": "array", "items": {"type": "string"}, "description": "List of X handles without @"},
            "count": {"type": "integer", "description": "Organic posts to fetch per handle (default 20, max 50)"},
            "multiplier": {"type": "number", "description": "Outlier multiplier threshold (default 10.0)"},
            "min_samples": {"type": "integer", "description": "Minimum organic posts per creator (default 5)"},
            "max_followers": {"type": "number", "description": "Small-account follower cap (0 = unlimited, default 20000)"},
            "recent_days": {"type": "integer", "description": "Only surface outliers from last N days (0 = all)"},
            "html_path": {"type": "string", "description": "Optional output path for standalone EN/ZH HTML war-room"},
            "lang": {"type": "string", "enum": ["en", "zh"], "description": "Initial HTML language"},
            "json": {"type": "boolean", "description": "Return structured JSON instead of Markdown"},
        },
        ["handles"],
        lambda a: (
            ["x", "--handles", ",".join(_str(h).lstrip("@") for h in (a.get("handles") or []) if _str(h)),
             "--count", str(_clamp_int(a.get("count"), 5, 50, 20))]
            + _common_args(a)
        ),
        240,
    ),
    "hitfyp_analyze_table": (
        "Analyze a local CSV / JSON / JSONL export from TikTok, Instagram Reels, YouTube Shorts, "
        "Douyin, Xiaohongshu, Bilibili, or X using white-box small-account outlier detection.",
        {
            "input_path": {"type": "string", "description": "Path to local .csv, .json, or .jsonl file"},
            "multiplier": {"type": "number", "description": "Outlier multiplier threshold (default 10.0)"},
            "min_samples": {"type": "integer", "description": "Minimum organic posts per creator (default 5)"},
            "max_followers": {"type": "number", "description": "Small-account follower cap (0 = unlimited, default 20000)"},
            "metric": {"type": "string", "enum": ["auto", "views", "likes", "engagement"]},
            "recent_days": {"type": "integer", "description": "Only surface outliers from last N days (0 = all)"},
            "html_path": {"type": "string", "description": "Optional output path for standalone EN/ZH HTML war-room"},
            "lang": {"type": "string", "enum": ["en", "zh"], "description": "Initial HTML language"},
            "json": {"type": "boolean", "description": "Return structured JSON instead of Markdown"},
        },
        ["input_path"],
        lambda a: ["table", "--input", _str(a.get("input_path"))] + _common_args(a),
        60,
    ),
    "hitfyp_demo": (
        "Run hitfyp offline on the curated bilingual multi-platform demo dataset and optionally export an HTML war-room.",
        {
            "multiplier": {"type": "number", "description": "Outlier multiplier threshold (default 10.0)"},
            "max_followers": {"type": "number", "description": "Small-account follower cap (default 20000)"},
            "html_path": {"type": "string", "description": "Optional output path for standalone EN/ZH HTML war-room"},
            "lang": {"type": "string", "enum": ["en", "zh"], "description": "Initial HTML language"},
            "json": {"type": "boolean", "description": "Return structured JSON instead of Markdown"},
        },
        [],
        lambda a: ["demo"] + _common_args(a),
        30,
    ),
}


def tool_list() -> list[dict[str, Any]]:
    return [
        {
            "name": name,
            "description": desc,
            "inputSchema": {"type": "object", "properties": props, "required": req},
        }
        for name, (desc, props, req, _builder, _tmo) in TOOLS.items()
    ]


def call_tool(name: str, args: dict[str, Any]) -> tuple[str, bool]:
    spec = TOOLS.get(name)
    if spec is None:
        return f"unknown tool: {name}", True
    if not isinstance(args, dict):
        args = {}
    _desc, _props, required, builder, timeout = spec
    for field in required:
        if not args.get(field):
            return f"missing required argument: {field}", True
    try:
        argv = builder(args)
    except Exception as e:
        return f"invalid arguments: {e}", True
    try:
        env = dict(os.environ)
        env.setdefault("XKIT_STARTPAGE", "0")
        env.setdefault("XKIT_SEARXNG_AUTOSTART", "0")
        proc = subprocess.run(
            [sys.executable, "-I", str(CLI)] + argv,
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
        )
    except subprocess.TimeoutExpired:
        return f"hitfyp timed out after {timeout}s", True
    except Exception as e:
        return f"failed to invoke hitfyp: {e}", True

    out = proc.stdout or ""
    if proc.returncode != 0 and proc.stderr:
        out += ("\n" if out else "") + "[stderr]\n" + proc.stderr
    if len(out) > MAX_OUTPUT:
        if proc.returncode == 0 and args.get("json"):
            return f"JSON exceeded {MAX_OUTPUT} chars; narrow handles or export to file", True
        out = out[:MAX_OUTPUT] + "\n[output truncated]"
    return out.strip() or f"(no output, exit {proc.returncode})", proc.returncode != 0


def handle(msg: Any) -> dict[str, Any] | None:
    if not isinstance(msg, dict):
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "invalid request"}}
    method = msg.get("method", "")
    mid = msg.get("id")
    params = msg.get("params") or {}
    if mid is None:
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": mid,
            "result": {
                "protocolVersion": params.get("protocolVersion") or "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "hitfyp", "version": VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": tool_list()}}
    if method == "tools/call":
        args = params.get("arguments") or {}
        text, is_error = call_tool(params.get("name", ""), args)
        result: dict[str, Any] = {"content": [{"type": "text", "text": text}], "isError": is_error}
        if not is_error and isinstance(args, dict) and args.get("json") is True:
            try:
                parsed = json.loads(text)
                if isinstance(parsed, dict):
                    result["structuredContent"] = parsed
            except ValueError:
                result["isError"] = True
                result["content"] = [{"type": "text", "text": "hitfyp returned invalid JSON"}]
        return {"jsonrpc": "2.0", "id": mid, "result": result}
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"method not found: {method}"}}


def read_message(stream) -> bytes | None:
    while True:
        line = stream.readline()
        if not line:
            return None
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.lower().startswith(b"content-length:"):
            raw_len = stripped.split(b":", 1)[1].strip()
            while True:
                hdr = stream.readline()
                if not hdr or hdr in (b"\r\n", b"\n"):
                    break
            try:
                length = int(raw_len)
            except ValueError:
                return b""
            if length < 0 or length > MAX_MESSAGE:
                return b""
            return stream.read(length)
        return stripped


def main() -> None:
    stream = sys.stdin.buffer
    while True:
        raw = read_message(stream)
        if raw is None:
            break
        try:
            msg = json.loads(raw.decode("utf-8", "replace"))
        except Exception:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
            continue
        resp = handle(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
