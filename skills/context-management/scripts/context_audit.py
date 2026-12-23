#!/usr/bin/env python3
"""Zero-dependency context bloat and token cost auditor.

Scans a project or customization directory for:
1. Always-on rule files (GEMINI.md, AGENTS.md, CLAUDE.md, .cursorrules, .agents/rules/*)
2. Agent skills (**/skills/*/SKILL.md and root SKILL.md)
3. Oversized non-binary text/log/data files that should be filtered before reading

Uses ASCII-only output for safe rendering on Windows cp1252 and POSIX terminals.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

SKIP_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "dist",
    "build",
    "__pycache__",
    ".next",
    "target",
    ".idea",
    ".vscode",
}

RULE_FILENAMES = {
    "GEMINI.md",
    "AGENTS.md",
    "CLAUDE.md",
    ".cursorrules",
}

PER_FILE_RULE_BYTE_LIMIT = 24_000
AGGREGATE_RULE_TOKEN_BUDGET = 20_000
LEAN_RULE_TOKEN_TARGET = 1_500
SKILL_LINE_LIMIT = 200


def estimate_tokens(text: str) -> int:
    """Rough chars/4 heuristic for English prose and code."""
    return math.ceil(len(text) / 4) if text else 0


def is_binary_file(path: Path) -> bool:
    """Detect binary files using a NUL-byte check in the first 4096 bytes."""
    try:
        with path.open("rb") as fh:
            chunk = fh.read(4096)
        return b"\x00" in chunk
    except OSError:
        return True


def read_text_stats(path: Path) -> tuple[int, int, int] | None:
    """Return (bytes, lines, estimated_tokens) for a text file, or None on error."""
    try:
        byte_size = path.stat().st_size
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    line_count = len(text.splitlines())
    return byte_size, line_count, estimate_tokens(text)


def is_rule_file(rel_path: Path) -> bool:
    parts = rel_path.parts
    name = rel_path.name
    if name in RULE_FILENAMES:
        return True
    if len(parts) >= 2 and parts[-2] == ".agent" and name == "agent.md":
        return True
    if len(parts) >= 3 and parts[-3] in {".agents", ".agent", "_agents", "_agent"} and parts[-2] == "rules" and name.endswith(".md"):
        return True
    return False


def is_skill_file(rel_path: Path) -> bool:
    if rel_path.name != "SKILL.md":
        return False
    parts = rel_path.parts
    if len(parts) == 1:
        return True
    return len(parts) >= 3 and parts[-3] == "skills"


def suggest_filter(path: Path) -> str:
    ext = path.suffix.lower()
    if ext == ".json":
        return "jq (inspect keys/slices first)"
    if ext in {".log", ".txt", ".out"}:
        return "rg / tail -n 50"
    if ext in {".csv", ".tsv"}:
        return "head -n 20 / Python csv summary"
    return "rg -n or targeted line range"


def format_bytes(num_bytes: int) -> str:
    if num_bytes < 1024:
        return f"{num_bytes} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes / (1024 * 1024):.2f} MB"


def scan_directory(root: Path, large_kb: float, top_n: int) -> dict:
    large_byte_threshold = int(large_kb * 1024)
    rules: list[dict] = []
    skills: list[dict] = []
    large_files: list[dict] = []
    warnings: list[str] = []

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for filename in sorted(filenames):
            full_path = Path(dirpath) / filename
            try:
                rel_path = full_path.relative_to(root)
            except ValueError:
                rel_path = full_path
            rel_posix = rel_path.as_posix()

            if is_rule_file(rel_path):
                stats = read_text_stats(full_path)
                if stats is not None:
                    byte_size, line_count, tokens = stats
                    flags = []
                    if byte_size > PER_FILE_RULE_BYTE_LIMIT:
                        flags.append(f"OVER {PER_FILE_RULE_BYTE_LIMIT} B cap")
                        warnings.append(
                            f"Rule '{rel_posix}' is {format_bytes(byte_size)} (exceeds 24 KB per-file cap)."
                        )
                    rules.append(
                        {
                            "path": rel_posix,
                            "bytes": byte_size,
                            "lines": line_count,
                            "est_tokens": tokens,
                            "flags": flags,
                        }
                    )
                continue

            if is_skill_file(rel_path):
                stats = read_text_stats(full_path)
                if stats is not None:
                    byte_size, line_count, tokens = stats
                    flags = []
                    if line_count > SKILL_LINE_LIMIT:
                        flags.append(f"OVER {SKILL_LINE_LIMIT} lines")
                        warnings.append(
                            f"Skill '{rel_posix}' is {line_count} lines (target <= {SKILL_LINE_LIMIT} lines; move detail to references/)."
                        )
                    skills.append(
                        {
                            "path": rel_posix,
                            "bytes": byte_size,
                            "lines": line_count,
                            "est_tokens": tokens,
                            "flags": flags,
                        }
                    )
                continue

            try:
                file_size = full_path.stat().st_size
            except OSError:
                continue

            if file_size >= large_byte_threshold and not is_binary_file(full_path):
                stats = read_text_stats(full_path)
                if stats is not None:
                    byte_size, line_count, tokens = stats
                    large_files.append(
                        {
                            "path": rel_posix,
                            "bytes": byte_size,
                            "lines": line_count,
                            "est_tokens": tokens,
                            "filter_hint": suggest_filter(full_path),
                        }
                    )

    total_rule_tokens = sum(item["est_tokens"] for item in rules)
    if total_rule_tokens > AGGREGATE_RULE_TOKEN_BUDGET:
        warnings.append(
            f"Aggregate always-on rules total ~{total_rule_tokens} tokens (exceeds {AGGREGATE_RULE_TOKEN_BUDGET} token budget)."
        )
    elif total_rule_tokens > LEAN_RULE_TOKEN_TARGET:
        warnings.append(
            f"Aggregate always-on rules total ~{total_rule_tokens} tokens (above lean target of ~{LEAN_RULE_TOKEN_TARGET} tokens)."
        )

    large_files.sort(key=lambda item: item["est_tokens"], reverse=True)
    shown_large_files = large_files[:top_n]

    if large_files:
        warnings.append(
            f"Found {len(large_files)} text file(s) >= {large_kb:g} KB; filter them before reading raw."
        )

    return {
        "root": str(root.resolve()),
        "summary": {
            "rule_count": len(rules),
            "total_rule_tokens": total_rule_tokens,
            "skill_count": len(skills),
            "large_file_count": len(large_files),
            "large_kb_threshold": large_kb,
            "warning_count": len(warnings),
        },
        "rules": rules,
        "skills": skills,
        "large_files": shown_large_files,
        "warnings": warnings,
    }


def print_report(data: dict) -> None:
    s = data["summary"]
    print("=== Context Audit Report ===")
    print(f"Target: {data['root']}")
    print(
        f"Rules: {s['rule_count']} (~{s['total_rule_tokens']} est. tokens) | "
        f"Skills: {s['skill_count']} | "
        f"Large text files (>={s['large_kb_threshold']:g} KB): {s['large_file_count']}"
    )
    print()

    print("[Always-On Rules]")
    if not data["rules"]:
        print("  (none found)")
    else:
        for item in data["rules"]:
            flag_str = f"  [{', '.join(item['flags'])}]" if item["flags"] else ""
            print(
                f"  - {item['path']}: {item['lines']} lines, "
                f"{format_bytes(item['bytes'])}, ~{item['est_tokens']} tokens{flag_str}"
            )
    print()

    print("[Skills (SKILL.md)]")
    if not data["skills"]:
        print("  (none found)")
    else:
        for item in data["skills"]:
            flag_str = f"  [{', '.join(item['flags'])}]" if item["flags"] else "  [OK]"
            print(
                f"  - {item['path']}: {item['lines']} lines, "
                f"{format_bytes(item['bytes'])}, ~{item['est_tokens']} tokens{flag_str}"
            )
    print()

    print(f"[Largest Text Files >= {s['large_kb_threshold']:g} KB]")
    if not data["large_files"]:
        print("  (none found)")
    else:
        for item in data["large_files"]:
            print(
                f"  - {item['path']}: {item['lines']} lines, "
                f"{format_bytes(item['bytes'])}, ~{item['est_tokens']} raw tokens "
                f"-> use {item['filter_hint']}"
            )
    print()

    print("[Recommendations]")
    if not data["warnings"]:
        print("  [OK] Workspace looks lean and well-scoped.")
    else:
        for note in data["warnings"]:
            print(f"  - {note}")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit rules, skills, and oversized text files for AI context bloat."
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Target directory to audit (default: current directory).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print report as JSON instead of formatted text.",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=10,
        help="Maximum number of large text files to display (default: 10).",
    )
    parser.add_argument(
        "--large-kb",
        type=float,
        default=50.0,
        help="Size threshold in KB for flagging large text files (default: 50).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    target = Path(args.path)
    if not target.exists():
        print(f"Error: path does not exist: {target}", file=sys.stderr)
        return 1
    if not target.is_dir():
        print(f"Error: path is not a directory: {target}", file=sys.stderr)
        return 1
    if args.top < 1:
        print("Error: --top must be at least 1", file=sys.stderr)
        return 1
    if args.large_kb <= 0:
        print("Error: --large-kb must be greater than 0", file=sys.stderr)
        return 1

    report = scan_directory(target, large_kb=args.large_kb, top_n=args.top)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_report(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
