#!/usr/bin/env python3
"""§13.2 — publishable crates must exclude non-code AI/CI/build files from crates.io.

Every publishable crate (`[package]` with `publish != false` and `publish != []`)
must exclude non-code governance, agent, hook, CI, and build artifacts so they
are never packaged into crates.io tarballs:

    REQUIRED_EXCLUDES = (
        "AGENTS.md",
        "CLAUDE.md",
        ".agents",
        ".claude",
        ".codex",
        ".cursor",
        ".githooks",
        ".github",
        "target",
    )

Rules:
  - Pure Python 3.9+ stdlib (no `tomllib` requirement) so `~/.git-hooks/pre-commit`
    works on macOS system Python 3.9 as well as newer runtimes.
  - A `[workspace.package]` section that declares `exclude = [...]` is validated
    directly.
  - A `[package]` section with `publish = false` or `publish = []` is skipped.
  - A `[package]` section using `include = [...]` (without `exclude`) is checked
    to ensure none of the forbidden non-code paths are explicitly included.
  - A `[package]` section using `exclude.workspace = true` (or
    `exclude = { workspace = true }`) resolves the nearest ancestor workspace
    root `Cargo.toml` and validates its `[workspace.package].exclude`.
  - `audit_one(path)` handles `staged_file_gate.py` `.head-baseline.toml`
    snapshots cleanly.

Output contract: one violation per line, followed by a summary line starting
with `=== package-exclude (§13.2):`. Exit 0 = compliant, 1 = violations,
2 = usage error.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

BASELINE_SUFFIX = ".head-baseline.toml"
SKIP_PARTS = {"target", ".git", "node_modules", ".cargo"}

REQUIRED_EXCLUDES: Tuple[str, ...] = (
    "AGENTS.md",
    "CLAUDE.md",
    ".agents",
    ".claude",
    ".codex",
    ".cursor",
    ".githooks",
    ".github",
    "target",
)

SECTION_RE = re.compile(r"^\s*\[([^\[\]]+)\]\s*$")
ARRAY_SECTION_RE = re.compile(r"^\s*\[\[([^\[\]]+)\]\]\s*$")
KEY_VALUE_RE = re.compile(r"^([A-Za-z0-9_.-]+)\s*=\s*(.*)$")


def _strip_toml_comment(line: str) -> str:
    in_basic = False
    in_literal = False
    escaped = False
    for idx, ch in enumerate(line):
        if in_basic:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_basic = False
        elif in_literal:
            if ch == "'":
                in_literal = False
        else:
            if ch == '"':
                in_basic = True
            elif ch == "'":
                in_literal = True
            elif ch == "#":
                return line[:idx]
    return line


def _extract_string_array(raw_value: str) -> Optional[List[str]]:
    trimmed = raw_value.strip()
    if not trimmed.startswith("["):
        return None
    items: List[str] = []
    i = 1
    n = len(trimmed)
    while i < n:
        ch = trimmed[i]
        if ch in " \t\r\n,":
            i += 1
            continue
        if ch == "]":
            return items
        if ch == '"':
            i += 1
            buf: List[str] = []
            while i < n:
                c = trimmed[i]
                if c == "\\" and i + 1 < n:
                    buf.append(trimmed[i + 1])
                    i += 2
                    continue
                if c == '"':
                    i += 1
                    break
                buf.append(c)
                i += 1
            items.append("".join(buf))
            continue
        if ch == "'":
            i += 1
            start = i
            while i < n and trimmed[i] != "'":
                i += 1
            items.append(trimmed[start:i])
            i += 1
            continue
        i += 1
    return items


def _parse_sections(text: str) -> Dict[str, Dict[str, Tuple[int, str]]]:
    """Parse top-level TOML key/value pairs grouped by `[section]` name."""
    sections: Dict[str, Dict[str, Tuple[int, str]]] = {}
    current_section: Optional[str] = None
    lines = text.splitlines()
    i = 0
    n = len(lines)
    while i < n:
        raw_line = lines[i]
        cleaned = _strip_toml_comment(raw_line).strip()
        if not cleaned:
            i += 1
            continue
        if ARRAY_SECTION_RE.match(cleaned):
            current_section = None
            i += 1
            continue
        m_sec = SECTION_RE.match(cleaned)
        if m_sec:
            current_section = m_sec.group(1).strip()
            sections.setdefault(current_section, {})
            i += 1
            continue
        if current_section is None:
            i += 1
            continue
        m_kv = KEY_VALUE_RE.match(cleaned)
        if not m_kv:
            i += 1
            continue
        key = m_kv.group(1).strip()
        val_parts = [m_kv.group(2).strip()]
        start_line = i + 1
        # Collect multi-line arrays / inline tables / multiline strings.
        if val_parts[0].startswith("[") and not _brackets_balanced(val_parts[0]):
            i += 1
            while i < n:
                nxt = _strip_toml_comment(lines[i]).strip()
                val_parts.append(nxt)
                if _brackets_balanced("\n".join(val_parts)):
                    break
                i += 1
        elif val_parts[0].startswith("{") and not _braces_balanced(val_parts[0]):
            i += 1
            while i < n:
                nxt = _strip_toml_comment(lines[i]).strip()
                val_parts.append(nxt)
                if _braces_balanced("\n".join(val_parts)):
                    break
                i += 1
        elif val_parts[0].startswith('"""') and val_parts[0].count('"""') < 2:
            i += 1
            while i < n:
                val_parts.append(lines[i])
                if '"""' in lines[i]:
                    break
                i += 1
        sections[current_section][key] = (start_line, "\n".join(val_parts))
        i += 1
    return sections


def _brackets_balanced(text: str) -> bool:
    depth = 0
    in_basic = False
    in_literal = False
    escaped = False
    for ch in text:
        if in_basic:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_basic = False
        elif in_literal:
            if ch == "'":
                in_literal = False
        else:
            if ch == '"':
                in_basic = True
            elif ch == "'":
                in_literal = True
            elif ch == "[":
                depth += 1
            elif ch == "]":
                depth -= 1
    return depth <= 0


def _braces_balanced(text: str) -> bool:
    depth = 0
    in_basic = False
    in_literal = False
    escaped = False
    for ch in text:
        if in_basic:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_basic = False
        elif in_literal:
            if ch == "'":
                in_literal = False
        else:
            if ch == '"':
                in_basic = True
            elif ch == "'":
                in_literal = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
    return depth <= 0


def _is_publish_disabled(package_table: Dict[str, Tuple[int, str]]) -> bool:
    entry = package_table.get("publish")
    if entry is None:
        return False
    val = entry[1].strip()
    if val == "false":
        return True
    arr = _extract_string_array(val)
    if arr is not None and len(arr) == 0:
        return True
    return False


def _is_workspace_inherited_exclude(package_table: Dict[str, Tuple[int, str]]) -> bool:
    if "exclude.workspace" in package_table:
        return package_table["exclude.workspace"][1].strip() == "true"
    entry = package_table.get("exclude")
    if entry is not None:
        val = entry[1].strip()
        if val.startswith("{") and re.search(r"\bworkspace\s*=\s*true\b", val):
            return True
    return False


def _pattern_covers(pattern: str, required: str) -> bool:
    norm = pattern.strip().lstrip("/")
    if norm.endswith("/**"):
        norm = norm[:-3]
    elif norm.endswith("/*"):
        norm = norm[:-2]
    norm = norm.rstrip("/")
    if norm == required:
        return True
    if norm == f"**/{required}":
        return True
    return False


def _missing_excludes(exclude_items: Sequence[str]) -> List[str]:
    missing: List[str] = []
    for req in REQUIRED_EXCLUDES:
        if not any(_pattern_covers(item, req) for item in exclude_items):
            missing.append(req)
    return missing


def _find_workspace_package_exclude(cargo_toml: Path) -> Optional[Tuple[Path, Optional[List[str]]]]:
    parent = cargo_toml.resolve().parent.parent
    for directory in (parent, *parent.parents):
        candidate = directory / "Cargo.toml"
        if not candidate.is_file():
            continue
        try:
            sections = _parse_sections(candidate.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            continue
        if "workspace" in sections or "workspace.package" in sections:
            ws_pkg = sections.get("workspace.package", {})
            entry = ws_pkg.get("exclude")
            if entry is None:
                return candidate, None
            return candidate, _extract_string_array(entry[1])
    return None


def _logical_name(path: Path) -> str:
    name = path.name
    if name.endswith(BASELINE_SUFFIX):
        stem = name[: -len(BASELINE_SUFFIX)]
        return f"{stem}.toml"
    return name


def audit_one(path: Path) -> List[str]:
    """Audit a single Cargo.toml file. Returns list of human-readable violation strings."""
    if _logical_name(path) != "Cargo.toml":
        return []
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []

    sections = _parse_sections(text)
    violations: List[str] = []

    ws_pkg = sections.get("workspace.package")
    if ws_pkg is not None:
        ws_exclude = ws_pkg.get("exclude")
        if ws_exclude is not None:
            line_no, raw_val = ws_exclude
            items = _extract_string_array(raw_val)
            if items is None:
                violations.append(
                    f"{path}:{line_no}: [workspace.package].exclude must be an array of strings (§13.2)"
                )
            else:
                missing = _missing_excludes(items)
                for req in missing:
                    violations.append(
                        f"{path}:{line_no}: [workspace.package].exclude missing crates.io non-code ignore `{req}` (§13.2)"
                    )

    pkg = sections.get("package")
    if pkg is None or _is_publish_disabled(pkg):
        return violations

    if "include" in pkg and "exclude" not in pkg and "exclude.workspace" not in pkg:
        line_no, raw_val = pkg["include"]
        inc_items = _extract_string_array(raw_val) or []
        bad = [req for req in REQUIRED_EXCLUDES if any(_pattern_covers(item, req) for item in inc_items)]
        if bad:
            violations.append(
                f"{path}:{line_no}: [package].include must not package non-code files: {', '.join(bad)} (§13.2)"
            )
        return violations

    if _is_workspace_inherited_exclude(pkg):
        # If this file itself defines [workspace.package].exclude, it was already checked above.
        if ws_pkg is not None and "exclude" in ws_pkg:
            return violations
        if ws_pkg is not None and "exclude" not in ws_pkg:
            violations.append(
                f"{path}:1: [package] inherits exclude.workspace = true, but [workspace.package].exclude is missing (§13.2)"
            )
            return violations
        resolved = _find_workspace_package_exclude(path)
        if resolved is None:
            violations.append(
                f"{path}:1: [package] inherits exclude.workspace = true, but workspace root [workspace.package].exclude was not found (§13.2)"
            )
            return violations
        ws_path, ws_items = resolved
        if ws_items is None:
            violations.append(
                f"{path}:1: inherited [workspace.package].exclude is missing in {ws_path} (§13.2)"
            )
            return violations
        missing = _missing_excludes(ws_items)
        for req in missing:
            violations.append(
                f"{path}:1: inherited [workspace.package].exclude in {ws_path} missing crates.io non-code ignore `{req}` (§13.2)"
            )
        return violations

    pkg_exclude = pkg.get("exclude")
    if pkg_exclude is None:
        for req in REQUIRED_EXCLUDES:
            violations.append(
                f"{path}:1: publishable [package] missing `exclude` entry `{req}` for crates.io non-code ignores (§13.2)"
            )
        return violations

    line_no, raw_val = pkg_exclude
    items = _extract_string_array(raw_val)
    if items is None:
        violations.append(
            f"{path}:{line_no}: [package].exclude must be an array of strings (§13.2)"
        )
        return violations

    missing = _missing_excludes(items)
    for req in missing:
        violations.append(
            f"{path}:{line_no}: [package].exclude missing crates.io non-code ignore `{req}` (§13.2)"
        )
    return violations


def _drop_git_ignored(repo: Path, paths: List[Path]) -> List[Path]:
    if not paths:
        return paths
    rel_map: Dict[str, Path] = {}
    for p in paths:
        try:
            rel = str(p.relative_to(repo))
        except ValueError:
            continue
        rel_map[rel] = p
    if not rel_map:
        return paths
    proc = subprocess.run(
        ["git", "-C", str(repo), "check-ignore", "--stdin"],
        input="\n".join(rel_map.keys()),
        capture_output=True,
        text=True,
    )
    if proc.returncode not in (0, 1):
        return paths
    ignored = {line.strip() for line in proc.stdout.splitlines() if line.strip()}
    return [p for rel, p in rel_map.items() if rel not in ignored]


def _collect_manifests(root: Path) -> List[Path]:
    manifests: List[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in sorted(dirnames) if d not in SKIP_PARTS]
        if "Cargo.toml" in filenames:
            manifests.append(Path(dirpath) / "Cargo.toml")
    return _drop_git_ignored(root, manifests)


def main(argv: Sequence[str]) -> int:
    if len(argv) < 2:
        print("usage: verify_package_exclude.py <repo_root_or_cargo_toml>", file=sys.stderr)
        return 2
    target = Path(argv[1]).resolve()
    if not target.exists():
        print(f"error: path does not exist: {target}", file=sys.stderr)
        return 2
    if target.is_file():
        manifests = [target]
    else:
        manifests = _collect_manifests(target)

    total_hits = 0
    bad_files = 0
    for manifest in manifests:
        hits = audit_one(manifest)
        if hits:
            bad_files += 1
            total_hits += len(hits)
            for hit in hits:
                print(hit)

    print(
        f"=== package-exclude (§13.2): {total_hits} violation(s) in {bad_files} file(s) "
        f"({len(manifests)} checked) ==="
    )
    return 1 if total_hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
