#!/usr/bin/env python3
"""§13.2 — publishable crates must satisfy crates.io manifest metadata limits.

crates.io enforces hard server-side validation on `[package]` metadata and
rejects uploads with HTTP 400 Bad Request when any limit is exceeded:

  - `description`: at most 1000 Unicode characters (`MAX_DESCRIPTION_LEN = 1000`).
  - `keywords`: at most 5 entries (`MAX_KEYWORDS = 5`), each 1..=20 ASCII
    characters starting with an ASCII letter or digit and containing only
    `[A-Za-z0-9_-]` (`MAX_KEYWORD_LEN = 20`).
  - `categories`: at most 5 entries (`MAX_CATEGORIES = 5`).

Rules:
  - Pure Python 3.9+ stdlib (no `tomllib` requirement) so `~/.git-hooks/pre-commit`
    works on macOS system Python 3.9 as well as newer runtimes.
  - A `[workspace.package]` section declaring `description`, `keywords`, or
    `categories` is validated directly.
  - A `[package]` section with `publish = false` or `publish = []` is skipped.
  - Workspace-inherited fields (`<field>.workspace = true` or
    `<field> = { workspace = true }`) resolve the nearest ancestor workspace
    root `Cargo.toml` and validate its `[workspace.package].<field>`.
  - `audit_one(path)` handles `staged_file_gate.py` `.head-baseline.toml`
    snapshots cleanly.

Output contract: one violation per line, followed by a summary line starting
with `=== crates-io-manifest (§13.2):`. Exit 0 = compliant, 1 = violations,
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

MAX_DESCRIPTION_LEN = 1000
MAX_KEYWORDS = 5
MAX_KEYWORD_LEN = 20
MAX_CATEGORIES = 5

KEYWORD_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")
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


def _multiline_basic_closed(raw: str) -> bool:
    """Return True if a raw string starting with `\"\"\"` has a closing `\"\"\"`."""
    if not raw.startswith('"""'):
        return True
    i = 3
    n = len(raw)
    while i < n:
        ch = raw[i]
        if ch == "\\" and i + 1 < n:
            i += 2
            continue
        if raw.startswith('"""', i):
            return True
        i += 1
    return False


def _multiline_literal_closed(raw: str) -> bool:
    """Return True if a raw string starting with `'''` has a closing `'''`."""
    if not raw.startswith("'''"):
        return True
    return raw.find("'''", 3) != -1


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
        m_kv = KEY_VALUE_RE.match(raw_line.lstrip())
        if not m_kv:
            i += 1
            continue
        key = m_kv.group(1).strip()
        raw_rhs = m_kv.group(2).strip()
        start_line = i + 1
        if raw_rhs.startswith('"""'):
            val_parts = [raw_rhs]
            if not _multiline_basic_closed(raw_rhs):
                i += 1
                while i < n:
                    val_parts.append(lines[i])
                    if _multiline_basic_closed("\n".join(val_parts)):
                        break
                    i += 1
            sections[current_section][key] = (start_line, "\n".join(val_parts))
            i += 1
            continue
        if raw_rhs.startswith("'''"):
            val_parts = [raw_rhs]
            if not _multiline_literal_closed(raw_rhs):
                i += 1
                while i < n:
                    val_parts.append(lines[i])
                    if _multiline_literal_closed("\n".join(val_parts)):
                        break
                    i += 1
            sections[current_section][key] = (start_line, "\n".join(val_parts))
            i += 1
            continue
        rhs = _strip_toml_comment(raw_rhs).strip()
        val_parts = [rhs]
        if rhs.startswith("[") and not _brackets_balanced(rhs):
            i += 1
            while i < n:
                nxt = _strip_toml_comment(lines[i]).strip()
                val_parts.append(nxt)
                if _brackets_balanced("\n".join(val_parts)):
                    break
                i += 1
        elif rhs.startswith("{") and not _braces_balanced(rhs):
            i += 1
            while i < n:
                nxt = _strip_toml_comment(lines[i]).strip()
                val_parts.append(nxt)
                if _braces_balanced("\n".join(val_parts)):
                    break
                i += 1
        sections[current_section][key] = (start_line, "\n".join(val_parts))
        i += 1
    return sections


def _decode_basic_escapes(body: str, multiline: bool) -> str:
    simple = {
        '"': '"',
        "\\": "\\",
        "b": "\b",
        "f": "\f",
        "n": "\n",
        "r": "\r",
        "t": "\t",
    }
    out: List[str] = []
    i = 0
    n = len(body)
    while i < n:
        ch = body[i]
        if ch != "\\":
            out.append(ch)
            i += 1
            continue
        i += 1
        if i >= n:
            break
        esc = body[i]
        if multiline and esc in (" ", "\t", "\r", "\n"):
            j = i
            saw_newline = False
            while j < n and body[j] in (" ", "\t", "\r", "\n"):
                if body[j] == "\n":
                    saw_newline = True
                j += 1
            if saw_newline:
                i = j
                continue
        if esc in simple:
            out.append(simple[esc])
            i += 1
        elif esc == "u" and i + 5 <= n:
            try:
                out.append(chr(int(body[i + 1 : i + 5], 16)))
                i += 5
            except ValueError:
                out.append(esc)
                i += 1
        elif esc == "U" and i + 9 <= n:
            try:
                out.append(chr(int(body[i + 1 : i + 9], 16)))
                i += 9
            except ValueError:
                out.append(esc)
                i += 1
        else:
            out.append(esc)
            i += 1
    return "".join(out)


def _extract_toml_string(raw_value: str) -> Optional[str]:
    trimmed = raw_value.strip()
    if trimmed.startswith('"""'):
        # Find closing """ allowing up to two extra quotes immediately before it.
        i = 3
        n = len(trimmed)
        end_idx = -1
        while i < n:
            if trimmed[i] == "\\" and i + 1 < n:
                i += 2
                continue
            if trimmed.startswith('"""', i):
                end_idx = i
                # Consume any 1-2 extra quotes belonging to content right before closing """.
                run = i
                while run < n and trimmed[run] == '"':
                    run += 1
                if run - i > 3:
                    end_idx = run - 3
                break
            i += 1
        if end_idx == -1:
            return None
        body = trimmed[3:end_idx]
        if body.startswith("\r\n"):
            body = body[2:]
        elif body.startswith("\n"):
            body = body[1:]
        return _decode_basic_escapes(body, multiline=True)
    if trimmed.startswith("'''"):
        end_idx = trimmed.find("'''", 3)
        if end_idx == -1:
            return None
        run = end_idx
        n = len(trimmed)
        while run < n and trimmed[run] == "'":
            run += 1
        if run - end_idx > 3:
            end_idx = run - 3
        body = trimmed[3:end_idx]
        if body.startswith("\r\n"):
            body = body[2:]
        elif body.startswith("\n"):
            body = body[1:]
        return body
    if trimmed.startswith('"'):
        i = 1
        n = len(trimmed)
        while i < n:
            if trimmed[i] == "\\" and i + 1 < n:
                i += 2
                continue
            if trimmed[i] == '"':
                return _decode_basic_escapes(trimmed[1:i], multiline=False)
            i += 1
        return None
    if trimmed.startswith("'"):
        end_idx = trimmed.find("'", 1)
        if end_idx == -1:
            return None
        return trimmed[1:end_idx]
    return None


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
            start = i
            i += 1
            while i < n:
                if trimmed[i] == "\\" and i + 1 < n:
                    i += 2
                    continue
                if trimmed[i] == '"':
                    i += 1
                    break
                i += 1
            decoded = _extract_toml_string(trimmed[start:i])
            if decoded is not None:
                items.append(decoded)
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


def _is_workspace_inherited(table: Dict[str, Tuple[int, str]], field: str) -> bool:
    dotted = f"{field}.workspace"
    if dotted in table:
        return table[dotted][1].strip() == "true"
    entry = table.get(field)
    if entry is not None:
        val = entry[1].strip()
        if val.startswith("{") and re.search(r"\bworkspace\s*=\s*true\b", val):
            return True
    return False


def _find_workspace_package_field(
    cargo_toml: Path, field: str
) -> Optional[Tuple[Path, Optional[Tuple[int, str]]]]:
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
            return candidate, ws_pkg.get(field)
    return None


def _check_description(
    path: Path, line_no: int, section_label: str, raw_value: str
) -> List[str]:
    text = _extract_toml_string(raw_value)
    if text is None:
        return []
    length = len(text)
    if length > MAX_DESCRIPTION_LEN:
        return [
            f"{path}:{line_no}: {section_label}.description is {length} chars "
            f"(crates.io hard limit is {MAX_DESCRIPTION_LEN} chars) (§13.2)"
        ]
    return []


def _check_keywords(
    path: Path, line_no: int, section_label: str, raw_value: str
) -> List[str]:
    items = _extract_string_array(raw_value)
    if items is None:
        return []
    violations: List[str] = []
    if len(items) > MAX_KEYWORDS:
        violations.append(
            f"{path}:{line_no}: {section_label}.keywords has {len(items)} entries "
            f"(crates.io hard limit is {MAX_KEYWORDS}) (§13.2)"
        )
    for kw in items:
        if len(kw) == 0 or len(kw) > MAX_KEYWORD_LEN:
            violations.append(
                f"{path}:{line_no}: {section_label}.keywords entry {kw!r} is {len(kw)} chars "
                f"(crates.io allows 1..={MAX_KEYWORD_LEN} ASCII chars) (§13.2)"
            )
        elif not KEYWORD_RE.match(kw):
            violations.append(
                f"{path}:{line_no}: {section_label}.keywords entry {kw!r} contains invalid "
                f"characters (crates.io requires ASCII [A-Za-z0-9][A-Za-z0-9_-]*) (§13.2)"
            )
    return violations


def _check_categories(
    path: Path, line_no: int, section_label: str, raw_value: str
) -> List[str]:
    items = _extract_string_array(raw_value)
    if items is None:
        return []
    if len(items) > MAX_CATEGORIES:
        return [
            f"{path}:{line_no}: {section_label}.categories has {len(items)} entries "
            f"(crates.io hard limit is {MAX_CATEGORIES}) (§13.2)"
        ]
    return []


def _validate_field(
    path: Path, line_no: int, section_label: str, field: str, raw_value: str
) -> List[str]:
    if field == "description":
        return _check_description(path, line_no, section_label, raw_value)
    if field == "keywords":
        return _check_keywords(path, line_no, section_label, raw_value)
    if field == "categories":
        return _check_categories(path, line_no, section_label, raw_value)
    return []


def _logical_name(path: Path) -> str:
    name = path.name
    if name.endswith(BASELINE_SUFFIX):
        stem = name[: -len(BASELINE_SUFFIX)]
        return f"{stem}.toml"
    return name


def audit_one(path: Path) -> List[str]:
    """Audit a single Cargo.toml file for crates.io metadata limits."""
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
        for field in ("description", "keywords", "categories"):
            entry = ws_pkg.get(field)
            if entry is not None:
                violations.extend(
                    _validate_field(path, entry[0], "[workspace.package]", field, entry[1])
                )

    pkg = sections.get("package")
    if pkg is None or _is_publish_disabled(pkg):
        return violations

    for field in ("description", "keywords", "categories"):
        if _is_workspace_inherited(pkg, field):
            # Already checked directly if [workspace.package] is in this same manifest.
            if ws_pkg is not None and field in ws_pkg:
                continue
            resolved = _find_workspace_package_field(path, field)
            if resolved is None:
                continue
            ws_path, ws_entry = resolved
            if ws_entry is None:
                continue
            line_no = pkg.get(f"{field}.workspace", pkg.get(field, (1, "")))[0]
            violations.extend(
                _validate_field(
                    path,
                    line_no,
                    f"inherited [workspace.package] ({ws_path})",
                    field,
                    ws_entry[1],
                )
            )
            continue
        entry = pkg.get(field)
        if entry is not None:
            violations.extend(_validate_field(path, entry[0], "[package]", field, entry[1]))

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
        print("usage: verify_crates_io_manifest.py <repo_root_or_cargo_toml>", file=sys.stderr)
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
        f"=== crates-io-manifest (§13.2): {total_hits} violation(s) in {bad_files} file(s) "
        f"({len(manifests)} checked) ==="
    )
    return 1 if total_hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
